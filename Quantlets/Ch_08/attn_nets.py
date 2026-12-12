"""
attn_nets.py -- attention-based forecasters in PyTorch (Chapter 8, AITS)
=======================================================================
Written from the papers and the authors' public code, with the published defaults:
  * PatchTST (Nie, Nguyen, Sinthong and Kalagnanam 2023): reversible instance normalisation, patches of length P with
    stride S (end padding by S), a linear patch embedding with a learnable position matrix, a Transformer encoder with
    BatchNorm and residual attention, shared by all channels (channel independence), and a flatten-linear head.
    Options for the ablation of Table 7 of the paper: patching on/off, channel independence on/off.
  * iTransformer (Liu, Hu, Zhang, Wu, Wang, Ma and Long 2024): every variate (and every time feature) is one token,
    embedded by a linear map of its whole look-back window; full attention across the tokens; a linear projection to
    the horizon; normalisation of each series by its own mean and standard deviation.
  * Autoformer (Wu, Xu, Wang and Long 2021): series decomposition by a moving average inside every layer,
    auto-correlation (FFT) with time-delay aggregation of the top k = c log L lags instead of dot-product attention,
    an encoder-decoder in which the decoder accumulates the trend.
  * TFT, the Temporal Fusion Transformer (Lim, Arik, Loeff and Pfister 2021): gated residual networks, variable
    selection networks for static, past and known-future inputs, static covariate encoders, an LSTM encoder-decoder,
    static enrichment, interpretable multi-head attention (shared values, heads averaged) with a causal mask and a
    quantile output (0.1, 0.5, 0.9).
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
# 1. PatchTST
# =============================================================================
class RevIN(nn.Module):
    """Reversible instance normalisation without the affine part (PatchTST default affine = 0): each series of the
    window is centred by its mean and divided by sqrt(var + eps); the forecast is mapped back."""

    def __init__(self, eps=1e-5):
        super().__init__()
        self.eps = eps

    def norm(self, x):                                   # x: (B, C, L)
        self.mu = x.mean(-1, keepdim=True).detach()
        self.sd = torch.sqrt(x.var(-1, keepdim=True, unbiased=False) + self.eps).detach()
        return (x - self.mu) / self.sd

    def denorm(self, y):
        return y * self.sd + self.mu


class BN(nn.Module):
    """BatchNorm over the model dimension of a (batch, tokens, d) tensor."""

    def __init__(self, d):
        super().__init__()
        self.bn = nn.BatchNorm1d(d)

    def forward(self, x):
        return self.bn(x.transpose(1, 2)).transpose(1, 2)


class TSTLayer(nn.Module):
    """Post-norm encoder layer of PatchTST: residual attention (the scores of the previous layer are added before the
    softmax), BatchNorm, a feed-forward network with GELU."""

    def __init__(self, d, heads, d_ff, dropout, attn_dropout=0.0):
        super().__init__()
        self.h, self.dk = heads, d // heads
        self.WQ, self.WK, self.WV = nn.Linear(d, d), nn.Linear(d, d), nn.Linear(d, d)
        self.out = nn.Sequential(nn.Linear(d, d), nn.Dropout(dropout))
        self.adrop = nn.Dropout(attn_dropout)
        self.drop1, self.drop2 = nn.Dropout(dropout), nn.Dropout(dropout)
        self.n1, self.n2 = BN(d), BN(d)
        self.ff = nn.Sequential(nn.Linear(d, d_ff), nn.GELU(), nn.Dropout(dropout), nn.Linear(d_ff, d))
        self.scale = self.dk ** -0.5

    def forward(self, x, prev=None):
        B, T, _ = x.shape
        q = self.WQ(x).view(B, T, self.h, self.dk).transpose(1, 2)
        k = self.WK(x).view(B, T, self.h, self.dk).transpose(1, 2)
        v = self.WV(x).view(B, T, self.h, self.dk).transpose(1, 2)
        s = q @ k.transpose(-1, -2) * self.scale
        if prev is not None:
            s = s + prev
        a = self.adrop(torch.softmax(s, -1))
        o = (a @ v).transpose(1, 2).reshape(B, T, -1)
        x = self.n1(x + self.drop1(self.out(o)))
        x = self.n2(x + self.drop2(self.ff(x)))
        return x, s, a


class PatchTST(nn.Module):
    """x: (B, C, L) -> (B, C, H). patch=False: tokens are single time steps (P = S = 1, no end padding);
    ci=False: channel mixing, one token holds the patches of all C channels and the head outputs all C forecasts."""

    def __init__(self, C, L, H, P=16, S=8, layers=3, d=128, heads=16, d_ff=256, dropout=0.2, head_dropout=0.0,
                 patch=True, ci=True):
        super().__init__()
        self.C, self.H, self.ci = C, H, ci
        self.P, self.S, self.pad = (P, S, True) if patch else (1, 1, False)
        self.n = (L - self.P) // self.S + 1 + (1 if self.pad else 0)
        d_in = self.P if ci else self.P * C
        self.rev = RevIN()
        self.WP = nn.Linear(d_in, d)
        self.Wpos = nn.Parameter(torch.empty(self.n, d).uniform_(-0.02, 0.02))
        self.drop = nn.Dropout(dropout)
        self.layers = nn.ModuleList([TSTLayer(d, heads, d_ff, dropout) for _ in range(layers)])
        self.head = nn.Linear(d * self.n, H if ci else H * C)
        self.hdrop = nn.Dropout(head_dropout)

    def tokens(self, z):
        if self.pad:
            z = torch.cat([z, z[..., -1:].expand(*z.shape[:-1], self.S)], -1)      # ReplicationPad1d((0, S))
        return z.unfold(-1, self.P, self.S)                                       # (B, C, n, P)

    def forward(self, x, attn=False):
        B = x.shape[0]
        z = self.tokens(self.rev.norm(x))
        u = z.reshape(B * self.C, self.n, self.P) if self.ci else z.permute(0, 2, 1, 3).reshape(B, self.n, -1)
        u = self.drop(self.WP(u) + self.Wpos)
        s = a = None
        for lay in self.layers:
            u, s, a = lay(u, s)
        y = self.hdrop(self.head(u.reshape(u.shape[0], -1)))
        y = y.view(B, self.C, self.H)
        y = self.rev.denorm(y)
        return (y, a) if attn else y


# =============================================================================
# 2. iTransformer
# =============================================================================
class ITransformer(nn.Module):
    """x: (B, C, L), marks: (B, L, m) time features of the look-back window -> (B, C, H). Tokens: the C variates and
    the m time features (DataEmbedding_inverted); post-norm encoder layers with LayerNorm and 1x1 convolutions; final
    LayerNorm; projection d -> H; only the C variate tokens are returned."""

    def __init__(self, C, L, H, d=512, heads=8, layers=2, d_ff=2048, dropout=0.1):
        super().__init__()
        self.C = C
        self.emb = nn.Linear(L, d)
        self.drop = nn.Dropout(dropout)
        self.layers = nn.ModuleList([nn.ModuleDict(dict(
            att=nn.MultiheadAttention(d, heads, dropout=dropout, batch_first=True),
            ff1=nn.Linear(d, d_ff), ff2=nn.Linear(d_ff, d), n1=nn.LayerNorm(d), n2=nn.LayerNorm(d)))
            for _ in range(layers)])
        self.dp = nn.Dropout(dropout)
        self.norm = nn.LayerNorm(d)
        self.proj = nn.Linear(d, H)

    def forward(self, x, marks=None, attn=False):
        mu = x.mean(-1, keepdim=True).detach()
        sd = torch.sqrt(x.var(-1, keepdim=True, unbiased=False) + 1e-5).detach()
        z = (x - mu) / sd
        if marks is not None:
            z = torch.cat([z, marks.transpose(1, 2)], 1)                          # (B, C + m, L)
        u = self.drop(self.emb(z))
        a = None
        for lay in self.layers:
            o, a = lay['att'](u, u, u, need_weights=attn, average_attn_weights=True)
            u = lay['n1'](u + self.dp(o))
            y = self.dp(lay['ff2'](self.dp(F.gelu(lay['ff1'](u)))))
            u = lay['n2'](u + y)
        y = self.proj(self.norm(u))[:, :self.C] * sd + mu
        return (y, a) if attn else y


# =============================================================================
# 3. Autoformer
# =============================================================================
class MovingAvg(nn.Module):
    def __init__(self, k):
        super().__init__()
        self.k = k

    def forward(self, x):                                # x: (B, T, D); replicate padding at both ends
        p = (self.k - 1) // 2
        x = torch.cat([x[:, :1].expand(-1, p, -1), x, x[:, -1:].expand(-1, p, -1)], 1)
        return F.avg_pool1d(x.transpose(1, 2), self.k, 1).transpose(1, 2)


class Decomp(nn.Module):
    def __init__(self, k):
        super().__init__()
        self.ma = MovingAvg(k)

    def forward(self, x):
        t = self.ma(x)
        return x - t, t


class SeasonalNorm(nn.Module):
    """my_Layernorm of the Autoformer code: LayerNorm, then the mean over time is removed."""

    def __init__(self, d):
        super().__init__()
        self.ln = nn.LayerNorm(d)

    def forward(self, x):
        x = self.ln(x)
        return x - x.mean(1, keepdim=True)


class AutoCorrelation(nn.Module):
    """Auto-correlation of queries and keys by FFT (Wiener-Khinchin), the top k = int(c log L) delays, softmax of their
    correlations, and the aggregation of the values rolled by each delay. Training: the delays are chosen on the batch
    mean (time_delay_agg_training); evaluation: per series (time_delay_agg_inference)."""

    def __init__(self, d, heads, factor=1, dropout=0.05):
        super().__init__()
        self.h, self.factor = heads, factor
        self.q, self.k, self.v, self.o = (nn.Linear(d, d) for _ in range(4))

    def forward(self, xq, xkv):
        B, L, _ = xq.shape
        S = xkv.shape[1]
        q = self.q(xq).view(B, L, self.h, -1)
        k = self.k(xkv).view(B, S, self.h, -1)
        v = self.v(xkv).view(B, S, self.h, -1)
        if L > S:
            z = torch.zeros(B, L - S, self.h, q.shape[-1], device=q.device)
            k, v = torch.cat([k, z], 1), torch.cat([v, z], 1)
        else:
            k, v = k[:, :L], v[:, :L]
        qf = torch.fft.rfft(q.permute(0, 2, 3, 1).contiguous(), dim=-1)
        kf = torch.fft.rfft(k.permute(0, 2, 3, 1).contiguous(), dim=-1)
        corr = torch.fft.irfft(qf * torch.conj(kf), n=L, dim=-1)              # (B, h, e, L)
        vals = v.permute(0, 2, 3, 1).contiguous()                             # (B, h, e, L)
        top = int(self.factor * math.log(L))
        mv = corr.mean(1).mean(1)                                             # (B, L)
        agg = torch.zeros_like(vals)
        if self.training:
            idx = torch.topk(mv.mean(0), top, -1)[1]
            w = torch.softmax(torch.stack([mv[:, idx[i]] for i in range(top)], -1), -1)
            for i in range(top):
                agg = agg + torch.roll(vals, -int(idx[i]), -1) * w[:, i].view(B, 1, 1, 1)
        else:
            wts, dly = torch.topk(mv, top, -1)
            w = torch.softmax(wts, -1)
            vv = vals.repeat(1, 1, 1, 2)
            base = torch.arange(L, device=vals.device).view(1, 1, 1, L)
            for i in range(top):
                ix = (base + dly[:, i].view(B, 1, 1, 1)).expand(B, self.h, vals.shape[2], L)
                agg = agg + torch.gather(vv, -1, ix) * w[:, i].view(B, 1, 1, 1)
        return self.o(agg.permute(0, 3, 1, 2).reshape(B, L, -1))


class AFEncoderLayer(nn.Module):
    def __init__(self, d, heads, d_ff, k, factor, dropout):
        super().__init__()
        self.att = AutoCorrelation(d, heads, factor)
        self.c1, self.c2 = nn.Linear(d, d_ff, bias=False), nn.Linear(d_ff, d, bias=False)
        self.d1, self.d2 = Decomp(k), Decomp(k)
        self.dp = nn.Dropout(dropout)

    def forward(self, x):
        x, _ = self.d1(x + self.dp(self.att(x, x)))
        y = self.dp(self.c2(self.dp(F.gelu(self.c1(x)))))
        return self.d2(x + y)[0]


class AFDecoderLayer(nn.Module):
    def __init__(self, d, heads, d_ff, k, factor, dropout, c_out):
        super().__init__()
        self.sa, self.ca = AutoCorrelation(d, heads, factor), AutoCorrelation(d, heads, factor)
        self.c1, self.c2 = nn.Linear(d, d_ff, bias=False), nn.Linear(d_ff, d, bias=False)
        self.d1, self.d2, self.d3 = Decomp(k), Decomp(k), Decomp(k)
        self.dp = nn.Dropout(dropout)
        self.proj = nn.Conv1d(d, c_out, 3, padding=1, padding_mode='circular', bias=False)

    def forward(self, x, cross):
        x, t1 = self.d1(x + self.dp(self.sa(x, x)))
        x, t2 = self.d2(x + self.dp(self.ca(x, cross)))
        y = self.dp(self.c2(self.dp(F.gelu(self.c1(x)))))
        x, t3 = self.d3(x + y)
        return x, self.proj((t1 + t2 + t3).transpose(1, 2)).transpose(1, 2)


class Embed(nn.Module):
    """DataEmbedding_wo_pos: a circular convolution of kernel 3 on the values plus a linear map of the time features."""

    def __init__(self, c_in, m, d, dropout):
        super().__init__()
        self.tok = nn.Conv1d(c_in, d, 3, padding=1, padding_mode='circular', bias=False)
        nn.init.kaiming_normal_(self.tok.weight, mode='fan_in', nonlinearity='leaky_relu')
        self.tf = nn.Linear(m, d, bias=False)
        self.dp = nn.Dropout(dropout)

    def forward(self, x, mk):
        return self.dp(self.tok(x.transpose(1, 2)).transpose(1, 2) + self.tf(mk))


class Autoformer(nn.Module):
    """x: (B, C, L); mk_enc: (B, L, m); mk_dec: (B, label + H, m) -> (B, C, H)."""

    def __init__(self, C, L, H, m, label=48, d=512, heads=8, e_layers=2, d_layers=1, d_ff=2048, k=25, factor=1,
                 dropout=0.05):
        super().__init__()
        self.H, self.label = H, label
        self.dec0 = Decomp(k)
        self.e_emb, self.d_emb = Embed(C, m, d, dropout), Embed(C, m, d, dropout)
        self.enc = nn.ModuleList([AFEncoderLayer(d, heads, d_ff, k, factor, dropout) for _ in range(e_layers)])
        self.enorm = SeasonalNorm(d)
        self.dec = nn.ModuleList([AFDecoderLayer(d, heads, d_ff, k, factor, dropout, C) for _ in range(d_layers)])
        self.dnorm = SeasonalNorm(d)
        self.out = nn.Linear(d, C)

    def forward(self, x, mk_enc, mk_dec):
        x = x.transpose(1, 2)                                                  # (B, L, C)
        B, _, C = x.shape
        mean = x.mean(1, keepdim=True).expand(B, self.H, C)
        seas, trend = self.dec0(x)
        trend = torch.cat([trend[:, -self.label:], mean], 1)
        seas = torch.cat([seas[:, -self.label:], torch.zeros(B, self.H, C, device=x.device)], 1)
        e = self.e_emb(x, mk_enc)
        for lay in self.enc:
            e = lay(e)
        e = self.enorm(e)
        s = self.d_emb(seas, mk_dec)
        for lay in self.dec:
            s, rt = lay(s, e)
            trend = trend + rt
        s = self.out(self.dnorm(s))
        return (trend + s)[:, -self.H:].transpose(1, 2)


# =============================================================================
# 4. TEMPORAL FUSION TRANSFORMER
# =============================================================================
class GLU(nn.Module):
    """Dropout, then GLU(x) = (W4 x + b4) * sigmoid(W5 x + b5)."""

    def __init__(self, d_in, d_out, dropout=None):
        super().__init__()
        self.dp = nn.Dropout(dropout) if dropout else nn.Identity()
        self.a, self.g = nn.Linear(d_in, d_out), nn.Linear(d_in, d_out)

    def forward(self, x):
        x = self.dp(x)
        return self.a(x) * torch.sigmoid(self.g(x))


class GRN(nn.Module):
    """Gated residual network, equations (2)-(4) of Lim et al. (2021):
    eta2 = ELU(W2 a + W3 c + b2), eta1 = W1 eta2 + b1, GRN(a, c) = LayerNorm(a + GLU(eta1))."""

    def __init__(self, d_in, d_hid, d_out=None, dropout=None, d_ctx=None):
        super().__init__()
        d_out = d_out or d_in
        self.skip = nn.Linear(d_in, d_out) if d_out != d_in else nn.Identity()
        self.W2 = nn.Linear(d_in, d_hid)
        self.W3 = nn.Linear(d_ctx, d_hid, bias=False) if d_ctx else None
        self.W1 = nn.Linear(d_hid, d_hid)
        self.glu = GLU(d_hid, d_out, dropout)
        self.ln = nn.LayerNorm(d_out)

    def forward(self, a, c=None):
        h = self.W2(a)
        if c is not None:
            h = h + self.W3(c)
        return self.ln(self.skip(a) + self.glu(self.W1(F.elu(h))))


class MultiLinear(nn.Module):
    """n separate linear maps applied in one batched product: (..., n, d_in) -> (..., n, d_out)."""

    def __init__(self, n, d_in, d_out, bias=True):
        super().__init__()
        self.W = nn.Parameter(torch.empty(n, d_in, d_out))
        self.b = nn.Parameter(torch.zeros(n, d_out)) if bias else None
        for i in range(n):
            nn.init.xavier_uniform_(self.W.data[i].T)

    def forward(self, x):
        y = torch.einsum('...ni,nio->...no', x, self.W)
        return y + self.b if self.b is not None else y


class MultiGRN(nn.Module):
    """n separate GRNs without context (one per input variable), computed together."""

    def __init__(self, n, d, dropout):
        super().__init__()
        self.W2, self.W1 = MultiLinear(n, d, d), MultiLinear(n, d, d)
        self.dp = nn.Dropout(dropout) if dropout else nn.Identity()
        self.a, self.g = MultiLinear(n, d, d), MultiLinear(n, d, d)
        self.gamma, self.beta = nn.Parameter(torch.ones(n, d)), nn.Parameter(torch.zeros(n, d))
        self.d = d

    def forward(self, x):
        h = self.dp(self.W1(F.elu(self.W2(x))))
        z = F.layer_norm(x + self.a(h) * torch.sigmoid(self.g(h)), (self.d,))
        return z * self.gamma + self.beta                             # one LayerNorm per variable


class VSN(nn.Module):
    """Variable selection network, equations (6)-(8): v = Softmax(GRN_v(Xi, c_s)), xi_tilde_j = GRN_j(xi_j),
    output sum_j v_j xi_tilde_j. Inputs (..., n_vars, d)."""

    def __init__(self, n, d, dropout, d_ctx=None):
        super().__init__()
        self.flat = GRN(n * d, d, n, dropout, d_ctx)
        self.vars = MultiGRN(n, d, dropout)

    def forward(self, xi, c=None):
        w = torch.softmax(self.flat(xi.flatten(-2), c), -1)                    # (..., n)
        t = self.vars(xi)
        return (w.unsqueeze(-1) * t).sum(-2), w


class InterpretableMHA(nn.Module):
    """Equations (13)-(15): heads with their own W_Q, W_K and one shared W_V; the head outputs are averaged; the
    attention weights of the heads are averaged for interpretation."""

    def __init__(self, d, heads, dropout):
        super().__init__()
        self.h, self.dk = heads, d // heads
        self.Q = nn.ModuleList([nn.Linear(d, self.dk, bias=False) for _ in range(heads)])
        self.K = nn.ModuleList([nn.Linear(d, self.dk, bias=False) for _ in range(heads)])
        self.V = nn.Linear(d, self.dk, bias=False)
        self.o = nn.Linear(self.dk, d, bias=False)
        self.hdrop, self.odrop = nn.Dropout(dropout), nn.Dropout(dropout)

    def forward(self, x, mask):
        v = self.V(x)
        heads, atts = [], []
        for i in range(self.h):
            s = self.Q[i](x) @ self.K[i](x).transpose(1, 2) / math.sqrt(self.dk)
            a = torch.softmax(s.masked_fill(~mask, -1e9), -1)
            heads.append(self.hdrop(a @ v))
            atts.append(a)
        out = self.odrop(self.o(torch.stack(heads).mean(0)))
        return out, torch.stack(atts).mean(0)


class TFT(nn.Module):
    """Inputs: static categorical ids (B, n_s); observed past reals (B, T_enc, n_o); known reals (B, T, n_k) over the
    encoder and decoder steps T = T_enc + T_dec. Output: quantiles (B, T_dec, n_q); optional interpretation:
    static, past and future selection weights and the decoder attention (B, T_dec, T)."""

    def __init__(self, cards, n_obs, n_known, T_enc, T_dec, d=160, heads=4, dropout=0.1, quantiles=(0.1, 0.5, 0.9)):
        super().__init__()
        self.T_enc, self.T_dec, self.d = T_enc, T_dec, d
        self.emb = nn.ModuleList([nn.Embedding(c, d) for c in cards])
        self.obs = MultiLinear(n_obs, 1, d)                                    # one linear map per real input
        self.known = MultiLinear(n_known, 1, d)
        ns = len(cards)
        self.svsn = VSN(ns, d, dropout)
        self.cs, self.ce, self.ch, self.cc = (GRN(d, d, None, dropout) for _ in range(4))
        self.hvsn = VSN(n_known + n_obs, d, dropout, d_ctx=d)
        self.fvsn = VSN(n_known, d, dropout, d_ctx=d)
        self.enc = nn.LSTM(d, d, batch_first=True)
        self.dec = nn.LSTM(d, d, batch_first=True)
        self.g1 = GLU(d, d, dropout)
        self.n1 = nn.LayerNorm(d)
        self.enrich = GRN(d, d, None, dropout, d_ctx=d)
        self.att = InterpretableMHA(d, heads, dropout)
        self.g2 = GLU(d, d, dropout)
        self.n2 = nn.LayerNorm(d)
        self.pos = GRN(d, d, None, dropout)
        self.g3 = GLU(d, d, None)
        self.n3 = nn.LayerNorm(d)
        self.out = nn.Linear(d, len(quantiles))
        T = T_enc + T_dec
        self.register_buffer('mask', torch.tril(torch.ones(T, T, dtype=torch.bool)))
        self.keras_init()

    def keras_init(self):
        """The initialisation of the Keras layers of the authors' code: Glorot-uniform kernels and zero biases, LSTM
        recurrent kernels orthogonal, forget-gate bias 1; embeddings uniform on [-0.05, 0.05]."""
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.xavier_uniform_(m.weight)
                if m.bias is not None:
                    nn.init.zeros_(m.bias)
            elif isinstance(m, nn.Embedding):
                nn.init.uniform_(m.weight, -0.05, 0.05)
            elif isinstance(m, nn.LSTM):
                d = m.hidden_size
                for name, p in m.named_parameters():
                    if 'weight_ih' in name:
                        for i in range(4):
                            nn.init.xavier_uniform_(p.data[i * d:(i + 1) * d])
                    elif 'weight_hh' in name:
                        for i in range(4):
                            nn.init.orthogonal_(p.data[i * d:(i + 1) * d])
                    elif 'bias_ih' in name:
                        p.data.zero_()
                        p.data[d:2 * d] = 1.0
                    else:
                        p.data.zero_()

    def forward(self, s_cat, x_obs, x_known, interp=False):
        se = torch.stack([e(s_cat[:, i]) for i, e in enumerate(self.emb)], 1)          # (B, n_s, d)
        s_vec, w_s = self.svsn(se)
        c_s, c_e, c_h, c_c = self.cs(s_vec), self.ce(s_vec), self.ch(s_vec), self.cc(s_vec)
        kn = self.known(x_known.unsqueeze(-1))                                 # (B, T, n_k, d)
        ob = self.obs(x_obs.unsqueeze(-1))                                     # (B, T_enc, n_o, d)
        hist = torch.cat([kn[:, :self.T_enc], ob], -2)
        fut = kn[:, self.T_enc:]
        xh, w_h = self.hvsn(hist, c_s[:, None].expand(-1, self.T_enc, -1))
        xf, w_f = self.fvsn(fut, c_s[:, None].expand(-1, self.T_dec, -1))
        he, (h, c) = self.enc(xh, (c_h[None].contiguous(), c_c[None].contiguous()))
        hd, _ = self.dec(xf, (h, c))
        phi = self.n1(self.g1(torch.cat([he, hd], 1)) + torch.cat([xh, xf], 1))
        th = self.enrich(phi, c_e[:, None].expand(-1, phi.shape[1], -1))
        a_out, att = self.att(th, self.mask)
        dl = self.n2(self.g2(a_out) + th)
        psi = self.pos(dl)
        y = self.n3(self.g3(psi) + phi)
        q = self.out(y[:, self.T_enc:])
        if interp:
            return q, dict(w_s=w_s, w_h=w_h, w_f=w_f, att=att[:, self.T_enc:])
        return q


def quantile_loss(y, q, taus):
    """Training loss of the TFT code: the sum over the quantiles of the pinball loss, averaged over the elements."""
    e = y.unsqueeze(-1) - q
    t = torch.as_tensor(taus, device=q.device, dtype=q.dtype)
    return torch.maximum(t * e, (t - 1) * e).sum(-1).mean()


def clip_per_tensor(net, max_norm):
    """Keras clipnorm (TF 1 optimisers): every gradient tensor is rescaled to norm at most max_norm on its own."""
    gs = [p.grad for p in net.parameters() if p.grad is not None]
    norms = torch._foreach_norm(gs)
    torch._foreach_mul_(gs, [torch.clamp(max_norm / (n + 1e-6), max=1.0) for n in norms])
