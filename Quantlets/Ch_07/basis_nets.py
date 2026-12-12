"""
basis_nets.py -- N-BEATS, N-HiTS and TiDE in PyTorch (Chapter 7, AITS)
======================================================================
  * N-BEATS (Oreshkin, Carpov, Chapados and Bengio 2020): stacks of fully connected blocks with a backcast and a
    forecast branch, doubly residual stacking; generic blocks (identity basis) or the interpretable stacks with a
    polynomial trend basis of degree p and a Fourier seasonality basis, weights shared inside a stack.
  * N-HiTS (Challu, Olivares, Oreshkin, Garza, Mergenthaler-Canseco and Dubrawski 2023): the N-BEATS block with
    max-pooling of the input (multi-rate sampling) and a forecast of H / r points interpolated linearly to H
    (hierarchical interpolation).
  * TiDE (Das, Kong, Leach, Mathur, Sen and Yu 2023): dense encoder and decoder of residual blocks, projection of the
    covariates per time step, temporal decoder per forecast step, linear skip from the look-back to the horizon,
    reversible instance normalisation (RevIN).
Shapes: look-back x (batch, L); covariates c (batch, L + H, r); forecast (batch, H).
AI for Time Series Forecasting - Daniel Traian PELE
"""

import math

import numpy as np
import torch
from torch import nn
import torch.nn.functional as F


def fc_stack(n_in, width, layers):
    """`layers` fully connected layers of `width` units with ReLU."""
    mods, d = [], n_in
    for _ in range(layers):
        mods += [nn.Linear(d, width), nn.ReLU()]
        d = width
    return nn.Sequential(*mods)


# =============================================================================
# N-BEATS
# =============================================================================
def trend_basis(n, H, p, past=False):
    """Rows t^0 ... t^p of the polynomial basis on the grid t = j / H (forecast: j = 0 ... H-1; backcast: the n points
    before the forecast origin, j = -n ... -1), equation (2) of Oreshkin et al. (2020)."""
    t = (np.arange(n) - n) / H if past else np.arange(n) / H
    return np.stack([t ** i for i in range(p + 1)])


def season_basis(n, H, past=False):
    """Rows 1, cos(2 pi i t), sin(2 pi i t), i = 1 ... floor(H/2 - 1), on the same grid: equation (3); a period of H / i
    steps for the i-th harmonic."""
    t = (np.arange(n) - n) / H if past else np.arange(n) / H
    K = int(math.floor(H / 2 - 1))
    rows = [np.ones(n)] + [np.cos(2 * np.pi * i * t) for i in range(1, K + 1)] + \
           [np.sin(2 * np.pi * i * t) for i in range(1, K + 1)]
    return np.stack(rows)


class NBeatsBlock(nn.Module):
    """h = FC_4(x); theta^b = W^b h, theta^f = W^f h; backcast = theta^b V^b, forecast = theta^f V^f.
    basis 'generic' (V = identity: theta^b has L entries, theta^f has H), 'trend' (degree p) or 'season'."""

    def __init__(self, L, H, width, layers, basis='generic', p=2):
        super().__init__()
        self.basis = basis
        self.fc = fc_stack(L, width, layers)
        if basis == 'generic':
            self.tb, self.tf = nn.Linear(width, L), nn.Linear(width, H)
        else:
            Vb = trend_basis(L, H, p, past=True) if basis == 'trend' else season_basis(L, H, past=True)
            Vf = trend_basis(H, H, p) if basis == 'trend' else season_basis(H, H)
            self.register_buffer('Vb', torch.tensor(Vb, dtype=torch.float32))
            self.register_buffer('Vf', torch.tensor(Vf, dtype=torch.float32))
            self.tb = nn.Linear(width, Vb.shape[0], bias=False)
            self.tf = nn.Linear(width, Vf.shape[0], bias=False)

    def forward(self, x):
        h = self.fc(x)
        if self.basis == 'generic':
            return self.tb(h), self.tf(h)
        return self.tb(h) @ self.Vb, self.tf(h) @ self.Vf


class NBeats(nn.Module):
    """kind 'G': 30 stacks of one generic block (4 layers of 512 units), no sharing.
    kind 'I': a trend stack (3 blocks, 4 layers of 256 units, degree 2) and a seasonality stack (3 blocks, 4 layers of
    2048 units), the weights shared inside each stack (Table 18 of Oreshkin et al. 2020).
    The forecast starts from the last observed value, as in the authors' code; the backcast of each block is
    subtracted from the input of the next one (padded points of the input stay masked)."""

    def __init__(self, L, H, kind='G', cfg=None):
        super().__init__()
        c = dict(G=dict(stacks=30, blocks=1, width=512, layers=4),
                 I=dict(t_width=256, t_blocks=3, s_width=2048, s_blocks=3, layers=4, degree=2))[kind]
        c.update(cfg or {})
        self.kind, self.H = kind, H
        if kind == 'G':
            self.stacks = nn.ModuleList([nn.ModuleList([NBeatsBlock(L, H, c['width'], c['layers'])
                                                        for _ in range(c['blocks'])]) for _ in range(c['stacks'])])
            self.repeat = [1] * c['stacks']
        else:                       # one block per stack, applied t_blocks / s_blocks times (shared weights)
            self.stacks = nn.ModuleList([
                nn.ModuleList([NBeatsBlock(L, H, c['t_width'], c['layers'], 'trend', c['degree'])]),
                nn.ModuleList([NBeatsBlock(L, H, c['s_width'], c['layers'], 'season')])])
            self.repeat = [c['t_blocks'], c['s_blocks']]

    def forward(self, x, mask=None, parts=False):
        res = x
        f = x[:, -1:].expand(-1, self.H).clone()
        out = [f.clone()] if parts else None
        for stack, rep in zip(self.stacks, self.repeat):
            sf = 0
            for _ in range(rep):
                for blk in stack:
                    b, fc = blk(res)
                    res = res - b if mask is None else (res - b) * mask
                    sf = sf + fc
            f = f + sf
            if parts:
                out.append(sf.detach())
        return (f, out) if parts else f


# =============================================================================
# N-HiTS
# =============================================================================
class NHitsBlock(nn.Module):
    """Max-pooling of the input with kernel k (multi-rate sampling), MLP, backcast of L points, forecast of
    max(H // r, 1) points interpolated linearly to the H steps (hierarchical interpolation)."""

    def __init__(self, L, H, k, r, width, layers, p_exog=0):
        super().__init__()
        self.H, self.k = H, k
        self.n_f = max(H // r, 1)
        n_in = math.ceil(L / k) + p_exog
        self.fc = fc_stack(n_in, width, layers)
        self.tb, self.tf = nn.Linear(width, L), nn.Linear(width, self.n_f)

    def forward(self, x, z=None):
        xp = F.max_pool1d(x[:, None], self.k, self.k, ceil_mode=True)[:, 0] if self.k > 1 else x
        h = self.fc(xp if z is None else torch.cat([xp, z], 1))
        knots = self.tf(h)
        fc = knots if self.n_f == self.H else F.interpolate(knots[:, None], size=self.H, mode='linear')[:, 0]
        return self.tb(h), fc


class NHits(nn.Module):
    """Stacks of blocks with pooling kernels `kernels` and expressiveness ratios `ratios` (one block per stack in the
    long-horizon experiments of Challu et al. 2023, Table A3); kernels = ratios = (1, 1, 1) gives a generic N-BEATS.
    Optional covariates z (batch, p_exog) are appended to the pooled input of every block."""

    def __init__(self, L, H, kernels=(2, 2, 2), ratios=(24, 12, 1), width=512, layers=2, blocks=1, p_exog=0):
        super().__init__()
        self.blocks = nn.ModuleList([NHitsBlock(L, H, k, r, width, layers, p_exog)
                                     for k, r in zip(kernels, ratios) for _ in range(blocks)])

    def forward(self, x, z=None, parts=False):
        res, f, out = x, 0, []
        for blk in self.blocks:
            b, fc = blk(res, z)
            res = res - b
            f = f + fc
            if parts:
                out.append(fc.detach())
        return (f, out) if parts else f


# =============================================================================
# TiDE
# =============================================================================
class ResBlock(nn.Module):
    """Dense(ReLU) -> Dense -> dropout, plus a linear skip of the input, then layer normalisation (Figure 1 of Das et
    al. 2023)."""

    def __init__(self, n_in, hidden, n_out, dropout=0.0, layer_norm=True):
        super().__init__()
        self.d1, self.d2, self.skip = nn.Linear(n_in, hidden), nn.Linear(hidden, n_out), nn.Linear(n_in, n_out)
        self.drop = nn.Dropout(dropout)
        self.ln = nn.LayerNorm(n_out) if layer_norm else nn.Identity()

    def forward(self, x):
        return self.ln(self.drop(self.d2(F.relu(self.d1(x)))) + self.skip(x))


class TiDE(nn.Module):
    """Encoder: [look-back, projected covariates of the L + H steps (flattened), static attributes] -> e;
    decoder: e -> g, reshaped to (H, p); temporal decoder per step t: [g_t, projected covariates of step L + t] -> y_t;
    plus a linear map of the look-back to the horizon. RevIN: the look-back is standardised by its own mean and
    standard deviation (with a learnable scale and shift) and the forecast is mapped back."""

    def __init__(self, L, H, r, hidden=256, enc_layers=2, dec_layers=2, dec_out=8, temporal_width=4,
                 temporal_hidden=128, dropout=0.3, layer_norm=True, revin=True, n_static=0):
        super().__init__()
        self.L, self.H, self.p, self.revin = L, H, dec_out, revin
        self.proj = ResBlock(r, hidden, temporal_width, dropout, layer_norm) if r else None
        tw = temporal_width if r else 0
        n_in = L + (L + H) * tw + n_static
        enc = [ResBlock(n_in, hidden, hidden, dropout, layer_norm)] + \
              [ResBlock(hidden, hidden, hidden, dropout, layer_norm) for _ in range(enc_layers - 1)]
        dec = [ResBlock(hidden, hidden, hidden, dropout, layer_norm) for _ in range(dec_layers - 1)] + \
              [ResBlock(hidden, hidden, dec_out * H, dropout, layer_norm)]
        self.enc, self.dec = nn.Sequential(*enc), nn.Sequential(*dec)
        self.tdec = ResBlock(dec_out + tw, temporal_hidden, 1, dropout, layer_norm)
        self.lin = nn.Linear(L, H)
        if revin:
            self.aw, self.ab = nn.Parameter(torch.ones(1)), nn.Parameter(torch.zeros(1))

    def forward(self, x, c=None, s=None):
        if self.revin:
            mu = x.mean(1, keepdim=True)
            sd = torch.sqrt(x.var(1, keepdim=True, unbiased=False) + 1e-5)
            x = (x - mu) / sd * self.aw + self.ab
        parts = [x]
        if self.proj is not None:
            cp = self.proj(c)                                   # (batch, L + H, temporal_width)
            parts.append(cp.flatten(1))
        if s is not None:
            parts.append(s)
        g = self.dec(self.enc(torch.cat(parts, 1))).view(-1, self.H, self.p)
        if self.proj is not None:
            g = torch.cat([g, cp[:, self.L:]], -1)
        y = self.tdec(g)[..., 0] + self.lin(x)
        if self.revin:
            y = (y - self.ab) / (self.aw + 1e-10) * sd + mu
        return y


def n_params(net):
    return int(sum(q.numel() for q in net.parameters()))


# =============================================================================
# LOSSES OF THE M4 EXPERIMENT (the authors' code: denominators without gradient, 0/0 = 0)
# =============================================================================
def _div(a, b):
    r = a / b
    return torch.where(torch.isfinite(r), r, torch.zeros_like(r))


def loss_smape(x, f, y, m, season=24):
    return 200 * torch.mean(_div(torch.abs(f - y), (torch.abs(f.detach()) + torch.abs(y))) * m)


def loss_mape(x, f, y, m, season=24):
    return 100 * torch.mean(torch.abs((f - y) * _div(m, y)))


def loss_mase(x, f, y, m, season=24):
    """Scale: mean absolute seasonal difference (m = 24) of the input window."""
    scale = torch.mean(torch.abs(x[:, season:] - x[:, :-season]), 1)
    return torch.mean(torch.abs(f - y) * _div(m, scale[:, None]))


LOSSES = {'smape': loss_smape, 'mape': loss_mape, 'mase': loss_mase}
