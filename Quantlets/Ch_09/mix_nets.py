"""
mix_nets.py -- linear, mixer and 2D-variation forecasters in PyTorch (Chapter 9, AITS)
=====================================================================================
Written from the papers and the authors' public code, with the published defaults. Every model maps a window
x of shape (B, C, L) (C channels, look-back L) to a forecast of shape (B, C, H).
  * Linear, NLinear, DLinear (Zeng, Chen, Zhang and Xu 2023): one linear map from the L past values to the H future
    values, shared by all channels; NLinear subtracts the last value of the window and adds it back; DLinear splits
    the window into a trend (moving average of 25 steps, the ends padded by repetition) and a remainder and applies one
    linear map to each.
  * RLinear: the Linear model inside reversible instance normalisation (Kim et al. 2022, with the affine part).
  * TSMixer (Chen, Li, Arik, Yoder and Pfister 2023): reversible instance normalisation, blocks of time mixing (a
    dense layer across the L steps, shared by the channels) and feature mixing (a two-layer MLP across the C channels,
    shared by the steps), each with batch normalisation, ReLU, dropout and a residual connection; a dense temporal
    projection L -> H.
  * TimesNet (Wu, Hu, Liu, Zhou, Wang and Long 2023): series stationarisation, a value + position + time-feature
    embedding, a linear map of the time axis L -> L + H, TimesBlocks (the top-k periods of the FFT amplitude, each
    period folds the 1D sequence into a 2D table, a parameter-efficient Inception block of 2D convolutions, the k results
    weighted by the softmax of their amplitudes, a residual connection), a projection to the C channels.
AI for Time Series Forecasting - Daniel Traian PELE
"""

import math

import numpy as np
import torch
from torch import nn
import torch.nn.functional as F


def n_params(net):
    return int(sum(p.numel() for p in net.parameters() if p.requires_grad))


# =============================================================================
# 1. LTSF-Linear (Zeng et al. 2023)
# =============================================================================
class Linear(nn.Module):
    def __init__(self, L, H):
        super().__init__()
        self.lin = nn.Linear(L, H)

    def forward(self, x):
        return self.lin(x)


class NLinear(nn.Module):
    def __init__(self, L, H):
        super().__init__()
        self.lin = nn.Linear(L, H)

    def forward(self, x):
        last = x[..., -1:].detach()
        return self.lin(x - last) + last


def moving_average(x, k=25):
    """Centred moving average of x (B, C, L) with the two ends padded by repeating the first and last values."""
    p = (k - 1) // 2
    z = torch.cat([x[..., :1].expand(*x.shape[:-1], p), x, x[..., -1:].expand(*x.shape[:-1], p)], -1)
    return F.avg_pool1d(z.reshape(-1, 1, z.shape[-1]), k, stride=1).reshape(*x.shape[:-1], -1)


class DLinear(nn.Module):
    def __init__(self, L, H, k=25):
        super().__init__()
        self.k = k
        self.lin_s, self.lin_t = nn.Linear(L, H), nn.Linear(L, H)

    def forward(self, x, parts=False):
        t = moving_average(x, self.k)
        s = x - t
        ys, yt = self.lin_s(s), self.lin_t(t)
        return (ys + yt, ys, yt) if parts else ys + yt


class RevIN(nn.Module):
    """Reversible instance normalisation (Kim et al. 2022): z = gamma (x - mean) / sqrt(var + eps) + beta per channel
    and window; the output is mapped back with the same statistics."""

    def __init__(self, C, eps=1e-5, affine=True):
        super().__init__()
        self.eps, self.affine = eps, affine
        if affine:
            self.gamma = nn.Parameter(torch.ones(C, 1))
            self.beta = nn.Parameter(torch.zeros(C, 1))

    def norm(self, x):                                       # x: (B, C, L)
        self.mu = x.mean(-1, keepdim=True).detach()
        self.sd = torch.sqrt(x.var(-1, keepdim=True, unbiased=False) + self.eps).detach()
        z = (x - self.mu) / self.sd
        return z * self.gamma + self.beta if self.affine else z

    def denorm(self, y):
        if self.affine:
            y = (y - self.beta) / self.gamma
        return y * self.sd + self.mu


class RLinear(nn.Module):
    def __init__(self, C, L, H):
        super().__init__()
        self.rev = RevIN(C)
        self.lin = nn.Linear(L, H)

    def forward(self, x):
        return self.rev.denorm(self.lin(self.rev.norm(x)))


# =============================================================================
# 2. TSMixer (Chen et al. 2023)
# =============================================================================
class FlatBN(nn.Module):
    """Keras BatchNormalization(axis=[-2, -1]): one mean, variance, scale and shift per (step, channel) cell,
    statistics over the batch (Keras momentum 0.99, epsilon 0.001). Written out so that a last training batch of
    one window is normalised as in Keras (variance zero) instead of raising an error."""

    def __init__(self, L, C, eps=1e-3, momentum=0.01):
        super().__init__()
        self.eps, self.momentum = eps, momentum
        self.weight = nn.Parameter(torch.ones(C, L))
        self.bias = nn.Parameter(torch.zeros(C, L))
        self.register_buffer('running_mean', torch.zeros(C, L))
        self.register_buffer('running_var', torch.ones(C, L))

    def forward(self, x):                                    # x: (B, C, L)
        if self.training:
            mu = x.mean(0)
            var = x.var(0, unbiased=False)
            with torch.no_grad():
                self.running_mean.mul_(1 - self.momentum).add_(self.momentum * mu)
                self.running_var.mul_(1 - self.momentum).add_(self.momentum * var)
        else:
            mu, var = self.running_mean, self.running_var
        return (x - mu) / torch.sqrt(var + self.eps) * self.weight + self.bias


def dense(n_in, n_out):
    """Keras Dense default: Glorot-uniform weights, zero bias."""
    m = nn.Linear(n_in, n_out)
    nn.init.xavier_uniform_(m.weight)
    nn.init.zeros_(m.bias)
    return m


class MixerBlock(nn.Module):
    def __init__(self, C, L, ff, dropout):
        super().__init__()
        self.n1, self.n2 = FlatBN(L, C), FlatBN(L, C)
        self.time = dense(L, L)
        self.f1, self.f2 = dense(C, ff), dense(ff, C)
        self.d1, self.d2, self.d3 = nn.Dropout(dropout), nn.Dropout(dropout), nn.Dropout(dropout)

    def forward(self, x):                                    # x: (B, C, L)
        u = self.d1(F.relu(self.time(self.n1(x))))          # time mixing: across the L steps of each channel
        r = x + u
        v = self.n2(r).transpose(1, 2)                       # (B, L, C)
        v = self.d3(self.f2(self.d2(F.relu(self.f1(v)))))    # feature mixing: across the C channels of each step
        return r + v.transpose(1, 2)


class TSMixer(nn.Module):
    def __init__(self, C, L, H, n_block=2, ff=64, dropout=0.9, revin=True):
        super().__init__()
        self.revin = revin
        self.rev = RevIN(C)
        self.blocks = nn.ModuleList([MixerBlock(C, L, ff, dropout) for _ in range(n_block)])
        self.head = dense(L, H)

    def forward(self, x):
        z = self.rev.norm(x) if self.revin else x
        for b in self.blocks:
            z = b(z)
        y = self.head(z)
        return self.rev.denorm(y) if self.revin else y


# =============================================================================
# 3. TimesNet (Wu et al. 2023)
# =============================================================================
class Inception(nn.Module):
    """Inception_Block_V1: the mean of 2D convolutions with square kernels 1, 3, ..., 2K-1 (same padding)."""

    def __init__(self, c_in, c_out, K=6):
        super().__init__()
        self.convs = nn.ModuleList([nn.Conv2d(c_in, c_out, 2 * i + 1, padding=i) for i in range(K)])
        for m in self.convs:
            nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
            nn.init.zeros_(m.bias)

    def forward(self, x):
        return torch.stack([c(x) for c in self.convs], -1).mean(-1)


def fft_periods(x, k):
    """x: (B, T, N). The k frequencies with the largest amplitude (averaged over batch and features, the zero frequency
    excluded), their periods T // f and the amplitude of each window at those frequencies."""
    xf = torch.fft.rfft(x, dim=1)
    amp = xf.abs()
    fl = amp.mean(0).mean(-1)
    fl[0] = 0
    _, top = torch.topk(fl, k)
    top = top.detach().cpu().numpy()
    return x.shape[1] // top, amp.mean(-1)[:, top], top


class TimesBlock(nn.Module):
    def __init__(self, T, d, d_ff, k=5, K=6):
        super().__init__()
        self.T, self.k = T, k
        self.conv = nn.Sequential(Inception(d, d_ff, K), nn.GELU(), Inception(d_ff, d, K))
        self.last_periods = None

    def forward(self, x):                                    # x: (B, T, N)
        B, T, N = x.shape
        periods, w, _ = fft_periods(x, self.k)
        self.last_periods = periods
        res = []
        for p in periods:
            p = int(p)
            n = math.ceil(T / p) * p
            z = torch.cat([x, x.new_zeros(B, n - T, N)], 1) if n > T else x
            z = z.reshape(B, n // p, p, N).permute(0, 3, 1, 2)   # 1D -> 2D: rows = cycles, columns = phase
            z = self.conv(z)
            res.append(z.permute(0, 2, 3, 1).reshape(B, -1, N)[:, :T])
        res = torch.stack(res, -1)
        w = torch.softmax(w, 1)[:, None, None, :]
        return (res * w).sum(-1) + x


def sinusoid(T, d):
    pe = torch.zeros(T, d)
    pos = torch.arange(T).float()[:, None]
    div = torch.exp(torch.arange(0, d, 2).float() * -(math.log(10000.0) / d))
    pe[:, 0::2] = torch.sin(pos * div)
    pe[:, 1::2] = torch.cos(pos * div)
    return pe


class DataEmbedding(nn.Module):
    """Value embedding (circular convolution of kernel 3) + sinusoidal position + linear time features; dropout."""

    def __init__(self, C, m, d, dropout, T):
        super().__init__()
        self.tok = nn.Conv1d(C, d, 3, padding=1, padding_mode='circular', bias=False)
        nn.init.kaiming_normal_(self.tok.weight, mode='fan_in', nonlinearity='leaky_relu')
        self.tf = nn.Linear(m, d, bias=False)
        self.register_buffer('pe', sinusoid(T, d))
        self.dp = nn.Dropout(dropout)

    def forward(self, x, mk):                                # x: (B, L, C), mk: (B, L, m)
        return self.dp(self.tok(x.transpose(1, 2)).transpose(1, 2) + self.pe[:x.shape[1]] + self.tf(mk))


class TimesNet(nn.Module):
    """x: (B, C, L), mk: (B, L, m) time features of the window -> (B, C, H)."""

    def __init__(self, C, L, H, m=4, d=32, d_ff=32, layers=2, k=5, K=6, dropout=0.1):
        super().__init__()
        self.L, self.H = L, H
        self.emb = DataEmbedding(C, m, d, dropout, L)
        self.predict = nn.Linear(L, L + H)
        self.blocks = nn.ModuleList([TimesBlock(L + H, d, d_ff, k, K) for _ in range(layers)])
        self.ln = nn.LayerNorm(d)
        self.proj = nn.Linear(d, C)

    def forward(self, x, mk):
        x = x.transpose(1, 2)                                # (B, L, C)
        mu = x.mean(1, keepdim=True).detach()
        sd = torch.sqrt(x.var(1, keepdim=True, unbiased=False) + 1e-5).detach()
        z = (x - mu) / sd
        e = self.emb(z, mk)
        e = self.predict(e.transpose(1, 2)).transpose(1, 2)  # (B, L + H, d)
        for b in self.blocks:
            e = self.ln(b(e))
        y = self.proj(e) * sd + mu
        return y[:, -self.H:].transpose(1, 2)
