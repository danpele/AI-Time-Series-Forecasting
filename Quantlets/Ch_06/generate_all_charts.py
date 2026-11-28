"""
generate_all_charts.py -- charts and numbers of Chapter 6 (AITS): neural networks for sequences (RNN, LSTM, GRU, TCN,
encoder-decoder, DeepAR)
====================================================================================================================
Course data (aits_data.py), the day-ahead protocol and the pooled LightGBM of Chapters 3 and 4, scoring and inference
of fm_core.py, chart style (aits_style.py). Every number on the slides comes from here (Quantlets/Ch_06/ch6_numbers.json).
  * load      -- day-ahead forecasts of the Romanian hourly load on the rolling origins of Chapters 3 and 4 (issue at
                 12:00 of d-1, the 24 hours of d, sliding 364-day window, refit every 28 days): a multilayer perceptron,
                 a recurrent network (RNN), LSTM, GRU, a temporal convolutional network (TCN), an encoder-decoder LSTM
                 and DeepAR, against the seasonal naive and the pooled LightGBM; MAE, RMSE, MASE, MAE by hour,
                 Diebold-Mariano tests with the Bonferroni correction, the spread across random seeds; CRPS, coverage and PIT
                 of DeepAR against LightGBM with past errors (Chapter 4);
  * bptt      -- norms of the gradient of the loss with respect to the hidden state k steps back (backpropagation
                 through time) for the RNN, the LSTM and the GRU, at initialisation and after training; worked numbers of
                 the scalar recursion;
  * context   -- validation error of the RNN, LSTM and GRU against the length of the input window;
  * tcn       -- receptive field of causal convolutions with and without dilation;
  * adding    -- the adding problem (Hochreiter and Schmidhuber 1997) with the settings of Bai, Kolter and Koltun (2018,
                 Section 5.2 and Tables 2-3 of the supplement), T = 200: TCN, LSTM, GRU and RNN of about 70,000 weights;
  * elec      -- replication of the electricity experiment of Salinas, Flunkert, Gasthaus and Januschowski (2020):
                 370 customers, training range 1 January to 31 August 2014, seven rolling day-ahead windows, three LSTM
                 layers of 40 cells, Gaussian likelihood, scaling by the mean, weighted sampling, 200 sample paths; ND,
                 NRMSE and rho-risks against the seasonal naive, a global LightGBM and DeepAR without scale handling;
  * m5        -- DeepAR with the negative binomial likelihood on the M5 sales of Chapter 3 (CA_1, FOODS_3, 823 products,
                 28 days) against the global LightGBM (Tweedie) of Chapter 3: WRMSSE and the scaled pinball loss.
The networks are trained in separate processes (python3 generate_all_charts.py --nets <task> ...), which never load
LightGBM; their forecasts are cached in Quantlets/Ch_06/cache.
Output: charts/aits_ch6_*.pdf/.png, Quantlets/Ch_06/ch6_numbers.json
Run:  python3 Quantlets/Ch_06/generate_all_charts.py [name ...]
AI for Time Series Forecasting - Daniel Traian PELE
"""

import importlib.util
import json
import os
import subprocess
import sys
import time
import warnings

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402
from scipy import stats                                            # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
if '--nets' not in sys.argv and 'torch' not in sys.modules:
    # PyTorch only in the processes of the networks (its OpenMP runtime clashes with LightGBM's on macOS): an empty
    # module named torch, so that fm_core skips its deep parts and scipy's array checks still work
    import types as _types
    _torch = _types.ModuleType('torch')
    _torch.Tensor = type('Tensor', (), {})
    sys.modules['torch'] = _torch
import aits_style as st                                            # noqa: E402
import fm_core as fm                                               # noqa: E402
from aits_data import DATA_DIR, DATA_RAW                           # noqa: E402

# the chart modules of Chapters 3 and 4 (load features, day-ahead protocol, point backtest, M5 data)
_spec = importlib.util.spec_from_file_location('aits_ch4_charts', os.path.join(HERE, '..', 'Ch_04', 'generate_all_charts.py'))
g4 = importlib.util.module_from_spec(_spec)
sys.modules['aits_ch4_charts'] = g4
_spec.loader.exec_module(g4)
g3 = g4.g3

warnings.filterwarnings('ignore')
SEED = 2026
CACHE6 = os.path.join(HERE, 'cache')

# --- the day-ahead protocol of Chapters 1, 3 and 4 -------------------------------------------------------------------
ISSUE_GAP = g3.ISSUE_GAP               # issue at 12:00 of d-1; targets: horizons 13-36
TRAIN_DAYS = g3.TRAIN_DAYS             # sliding estimation window (364 days)
REFIT_DAYS = g3.REFIT_DAYS             # refit every 28 days
TAUS = np.round(np.arange(0.05, 0.96, 0.05), 2)          # the 19 quantile levels of Chapter 4
H_OUT = 36                             # steps from the last observation (11:00 of d-1) to 23:00 of d
H_EVAL = slice(12, 36)                 # the 24 target hours of day d
FAN_DAY = '2026-10-05'                 # first day (a Monday) of the example week (as in Chapter 4)

# --- the networks of the load backtest -------------------------------------------------------------------------------
NET = dict(L=168, hidden=64, epochs=30, patience=4, batch=128, lr=2e-3, val_days=28, threads=2, clip=1.0)
TCN = dict(k=3, levels=6, channels=32)                   # receptive field 1 + 2 (k - 1)(2^levels - 1) = 253 hours
DEEPAR = dict(hidden=40, layers=3, emb=20, samples=200)  # Salinas et al. (2020), supplement
DEEPAR_LOAD = dict(lr=1e-3, epochs_first=80, epochs_refit=20, patience=5)   # training of DeepAR on the load
KINDS = ['mlp', 'rnn', 'lstm', 'gru', 'tcn', 'seq2seq', 'deepar']
NAMES = {'mlp': 'MLP', 'rnn': 'RNN', 'lstm': 'LSTM', 'gru': 'GRU', 'tcn': 'TCN', 'seq2seq': 'Encoder-decoder LSTM',
         'deepar': 'DeepAR', 'lgb': 'LightGBM (Chapter 3)', 'snaive': 'Seasonal naive (168)'}
SEEDS = [2026, 2027, 2028, 2029, 2030] # random seeds of the repeated runs of the RNN, the LSTM and the TCN
SEED_KINDS = ['rnn', 'lstm', 'tcn']
CONTEXTS = [24, 48, 96, 168, 336]      # input lengths of the context experiment

# --- the adding problem (Bai, Kolter and Koltun 2018) ----------------------------------------------------------------
ADD = dict(T=200, n_train=50000, n_test=1000, batch=32, iters=7000, every=100)
ADD_MODELS = {   # name: (kind, settings); TCN and LSTM as in Tables 2 and 3 of the supplement, T = 200
    'TCN': ('tcn', dict(k=6, levels=7, channels=27, opt='adam', lr=2e-3, clip=None)),
    'LSTM': ('lstm', dict(hidden=77, layers=2, opt='sgd', lr=1e-3, clip=50.0, forget_bias=5.0)),
    'LSTM (Adam)': ('lstm', dict(hidden=77, layers=2, opt='adam', lr=2e-3, clip=50.0, forget_bias=5.0)),
    'GRU': ('gru', dict(hidden=87, layers=2, opt='adam', lr=2e-3, clip=50.0)),
    'RNN': ('rnn', dict(hidden=152, layers=2, opt='adam', lr=2e-3, clip=50.0)),
}

# --- the electricity experiment of Salinas et al. (2020) -------------------------------------------------------------
ELEC = dict(train_end='2014-09-01', days=7, L=168, H=24, n_examples=500000, batch=64, lr=1e-3, epochs=6, patience=2,
            val_share=0.1)
ELEC_VARIANTS = {'deepar': dict(scale=True, weighted=True), 'noscale': dict(scale=False, weighted=False)}

# --- M5 (store CA_1, department FOODS_3; Chapters 3 and 4) -----------------------------------------------------------
M5 = dict(L=56, H=28, n_examples=300000, batch=128, lr=1e-3, epochs=8, patience=2, val_share=0.1, hidden=40, layers=3)
M5_LEVELS = g4.M5_LEVELS

COL = {'snaive': st.Amber, 'lgb': st.MainBlue, 'mlp': st.Teal, 'rnn': st.Orange, 'lstm': st.IDAred, 'gru': st.Purple,
       'tcn': st.Forest, 'seq2seq': st.Crimson, 'deepar': st.DarkText}


def save(name, save_it=True):
    st.check_no_grey(plt.gcf())
    if save_it:
        st.save_fig(name)
    else:
        plt.show()
        plt.close()


def day_str(ts):
    return str(pd.Timestamp(ts).date())


def cache_path(name):
    os.makedirs(CACHE6, exist_ok=True)
    return os.path.join(CACHE6, name + '.npz')


def _npz6(name, fn):
    """Cached dictionary of arrays (Quantlets/Ch_06/cache/<name>.npz)."""
    p = cache_path(name)
    if os.path.exists(p):
        z = np.load(p, allow_pickle=False)
        return {k: z[k] for k in z.files}
    r = fn()
    np.savez_compressed(p, **r)
    return r


def nets(name, *args):
    """The cached result of a network task; if it is missing, the task runs in its own process (without LightGBM)."""
    p = cache_path(name)
    if not os.path.exists(p):
        subprocess.run([sys.executable, os.path.abspath(__file__), '--nets'] + [str(a) for a in args], check=True)
    z = np.load(p, allow_pickle=False)
    return {k: z[k] for k in z.files}


# =============================================================================
# 1. NETWORKS FOR SEQUENCES (PyTorch)
# =============================================================================
def covariates(cal, n):
    """Covariates known in advance for every hour: hour of the day (sine, cosine), weekday (one-hot), public holiday,
    two annual Fourier pairs (the calendar information of the LightGBM of Chapter 3)."""
    idx = np.arange(n)
    a = 2 * np.pi * cal.hour[idx] / 24
    return np.column_stack([np.sin(a), np.cos(a), np.eye(7)[cal.dow[idx]], cal.hol[idx], cal.fourier(idx)]).astype(np.float32)


def seq_data(ys, C, e_idx, L, H=H_OUT):
    """Windows ending at the last observed hours e_idx: context (n, L, 1 + p) with the scaled series and its covariates,
    covariates of the H future hours (n, H, p), scaled targets (n, H)."""
    ci = e_idx[:, None] + np.arange(-L + 1, 1)[None, :]
    fi = e_idx[:, None] + np.arange(1, H + 1)[None, :]
    ctx = np.concatenate([ys[ci][..., None], C[ci]], axis=-1).astype(np.float32)
    return ctx, C[fi], ys[fi].astype(np.float32)


def tcn_stack(c_in, channels, k, levels, init_std=None):
    """Temporal convolutional network (Bai, Kolter and Koltun 2018): `levels` residual blocks, each with two causal
    convolutions of kernel k and dilation 2^i (weight normalisation, ReLU), a 1x1 convolution on the skip path when the
    widths differ. Input and output: (batch, channels, time)."""
    import torch
    from torch import nn
    from torch.nn.utils.parametrizations import weight_norm

    class Block(nn.Module):
        def __init__(self, a, b, d):
            super().__init__()
            self.pad = (k - 1) * d
            self.c1 = weight_norm(nn.Conv1d(a, b, k, padding=self.pad, dilation=d))
            self.c2 = weight_norm(nn.Conv1d(b, b, k, padding=self.pad, dilation=d))
            self.down = nn.Conv1d(a, b, 1) if a != b else None
            if init_std:
                for m in (self.c1, self.c2, self.down):
                    if m is not None:
                        m.weight.data.normal_(0, init_std)

        def forward(self, x):
            o = torch.relu(self.c1(x)[:, :, :-self.pad])          # drop the right padding: the filter sees the past only
            o = torch.relu(self.c2(o)[:, :, :-self.pad])
            return torch.relu(o + (x if self.down is None else self.down(x)))

    return nn.Sequential(*[Block(c_in if i == 0 else channels, channels, 2 ** i) for i in range(levels)])


def seq_net(kind, p, L, hidden=64):
    """Point forecasters of the load: input = the last L hours (scaled load and covariates) and the covariates of the
    36 future hours; output = the 24 target hours (steps 13-36), or the 36 steps for the encoder-decoder.
    kind: 'mlp', 'rnn', 'lstm', 'gru', 'tcn' (encoder + direct output layer) or 'seq2seq' (LSTM encoder-decoder)."""
    import torch
    from torch import nn

    class Direct(nn.Module):
        def __init__(self):
            super().__init__()
            if kind == 'mlp':
                self.enc = nn.Sequential(nn.Linear(L * (1 + p), hidden), nn.ReLU())
            elif kind == 'tcn':
                self.enc = tcn_stack(1 + p, TCN['channels'], TCN['k'], TCN['levels'])
            else:
                rnn = {'rnn': nn.RNN, 'lstm': nn.LSTM, 'gru': nn.GRU}[kind]
                self.enc = rnn(1 + p, hidden, batch_first=True)
            width = TCN['channels'] if kind == 'tcn' else hidden
            self.head = nn.Sequential(nn.Linear(width + 24 * p, hidden), nn.ReLU(), nn.Linear(hidden, 24))

        def forward(self, ctx, fut, ytf=None):
            if kind == 'mlp':
                h = self.enc(ctx.flatten(1))
            elif kind == 'tcn':
                h = self.enc(ctx.transpose(1, 2))[:, :, -1]
            else:
                h = self.enc(ctx)[0][:, -1]
            return self.head(torch.cat([h, fut[:, 12:].flatten(1)], dim=1))

    class Seq2Seq(nn.Module):
        def __init__(self):
            super().__init__()
            self.enc = nn.LSTM(1 + p, hidden, batch_first=True)
            self.dec = nn.LSTM(1 + p, hidden, batch_first=True)
            self.out = nn.Linear(hidden, 1)

        def forward(self, ctx, fut, ytf=None):
            _, state = self.enc(ctx)
            prev = ctx[:, -1:, :1]                                # the last observed value
            if ytf is not None:                                   # teacher forcing: the true previous values
                inp = torch.cat([torch.cat([prev, ytf[:, :-1, None]], dim=1), fut], dim=-1)
                return self.out(self.dec(inp, state)[0])[..., 0]
            outs = []
            for j in range(fut.shape[1]):                         # free running: the forecast is fed back
                o, state = self.dec(torch.cat([prev, fut[:, j:j + 1]], dim=-1), state)
                prev = self.out(o)
                outs.append(prev[:, 0, 0])
            return torch.stack(outs, dim=1)

    return Seq2Seq() if kind == 'seq2seq' else Direct()


def n_params(net):
    return int(sum(q.numel() for q in net.parameters()))


def split_windows(end, size, L, val_days, H=H_OUT):
    """Last observed hours of the training and validation windows inside y[end - size : end]: validation = windows whose
    targets fall in the last val_days days; training windows end before the first validation target."""
    lo = end - size
    e_all = np.arange(lo + L - 1, end - H)
    val = e_all[e_all >= end - H - 24 * val_days]
    tr = e_all[e_all + H <= val[0]]
    return tr, val


def fit_seq(kind, y, C, end, seed, L=None, cfg=None, size=24 * TRAIN_DAYS, device='cpu'):
    """Train a point forecaster on the window y[end - size : end] (all hours as forecast origins), squared error on the
    standardised load, Adam, early stopping on the windows of the last cfg['val_days'] days of the training window.
    Returns (network, mean, s.d., validation history)."""
    import torch
    cfg = cfg or NET
    L = L or cfg['L']
    torch.manual_seed(seed)
    np.random.seed(seed)
    torch.set_num_threads(cfg['threads'])
    lo = end - size
    my, sy = float(y[lo:end].mean()), float(y[lo:end].std())
    ys = (y[:end] - my) / sy
    tr, val = split_windows(end, size, L, cfg['val_days'])
    Xc, Xf, Y = (torch.tensor(a).to(device) for a in seq_data(ys, C, tr, L))
    Vc, Vf, VY = (torch.tensor(a).to(device) for a in seq_data(ys, C, val, L))
    net = seq_net(kind, C.shape[1], L, cfg['hidden']).to(device)
    opt = torch.optim.Adam(net.parameters(), lr=cfg['lr'])
    best, state, wait, hist = np.inf, None, 0, []
    for ep in range(cfg['epochs']):
        net.train()
        perm = torch.randperm(len(Y)).to(device)
        for i in range(0, len(Y), cfg['batch']):
            b = perm[i:i + cfg['batch']]
            if kind == 'seq2seq':
                loss = ((net(Xc[b], Xf[b], Y[b]) - Y[b]) ** 2).mean()
            else:
                loss = ((net(Xc[b], Xf[b]) - Y[b][:, H_EVAL]) ** 2).mean()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), cfg['clip'])
            opt.step()
        net.eval()
        with torch.no_grad():
            pv = net(Vc, Vf)
            pv = pv[:, H_EVAL] if kind == 'seq2seq' else pv
            v = float((pv - VY[:, H_EVAL]).abs().mean()) * sy
        hist.append(v)
        if v < best - 1e-6:
            best, state, wait = v, {k: t.detach().cpu().clone() for k, t in net.state_dict().items()}, 0
        else:
            wait += 1
            if wait >= cfg['patience']:
                break
    net.to('cpu')
    net.load_state_dict(state)
    net.eval()
    return net, my, sy, hist


def predict_seq(net, kind, y, C, e, my, sy, L):
    """Forecast of the 24 target hours e+13 ... e+36 from the last observed hour e."""
    import torch
    ys = (y[:e + 1] - my) / sy
    ctx, fut, _ = seq_data(np.r_[ys, np.zeros(H_OUT)], C, np.array([e]), L)
    with torch.no_grad():
        f = net(torch.tensor(ctx), torch.tensor(fut)).numpy()[0]
    return my + sy * (f[H_EVAL] if kind == 'seq2seq' else f)


# =============================================================================
# 2. DeepAR (Salinas, Flunkert, Gasthaus and Januschowski 2020)
# =============================================================================
def deepar_net(n_cov, n_items=0, emb=20, hidden=40, layers=3, lik='gaussian', scale=True):
    """DeepAR: an autoregressive LSTM h_t = h(h_{t-1}, z_{t-1}, x_t) whose output gives the parameters of the law of
    z_t. Gaussian: mu = nu * o1, sigma = nu * softplus(o2); negative binomial: mu = nu * softplus(o1),
    alpha = softplus(o2) / sqrt(nu), with nu the scale of the series (Section 3.3); item embedding of size emb."""
    import torch
    from torch import nn

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.lik, self.scale = lik, scale
            self.emb = nn.Embedding(n_items, emb) if n_items else None
            self.rnn = nn.LSTM(1 + n_cov + (emb if n_items else 0), hidden, layers, batch_first=True)
            for name, b in self.rnn.named_parameters():           # forget-gate bias 1.0
                if name.startswith('bias'):
                    b.data.zero_()
                    if name.startswith('bias_ih'):
                        b.data[hidden:2 * hidden] = 1.0
            self.out = nn.Linear(hidden, 2)

        def step(self, zprev, x, item, nu, state=None):
            """zprev (B, T), x (B, T, n_cov), item (B,), nu (B,): parameters of the law of z_t for the T steps."""
            s = nu[:, None] if self.scale else torch.ones_like(nu)[:, None]
            inp = [(zprev / s)[..., None], x]
            if self.emb is not None:
                inp.append(self.emb(item)[:, None, :].expand(-1, x.shape[1], -1))
            h, state = self.rnn(torch.cat(inp, dim=-1), state)
            o = self.out(h)
            if self.lik == 'gaussian':
                return s * o[..., 0], s * (nn.functional.softplus(o[..., 1]) + 1e-4), state
            return (s * nn.functional.softplus(o[..., 0]) + 1e-6, nn.functional.softplus(o[..., 1]) / s.sqrt() + 1e-6,
                    state)

        def nll(self, z, a, b):
            """Negative log-likelihood of z under the law with parameters (a, b)."""
            if self.lik == 'gaussian':
                return 0.5 * np.log(2 * np.pi) + torch.log(b) + (z - a) ** 2 / (2 * b ** 2)
            r = 1.0 / b
            return -(torch.lgamma(z + r) - torch.lgamma(z + 1) - torch.lgamma(r) - r * torch.log1p(b * a)
                     + z * (torch.log(b * a) - torch.log1p(b * a)))

        def sample(self, a, b):
            if self.lik == 'gaussian':
                return a + b * torch.randn_like(a)
            lam = torch.distributions.Gamma(1.0 / b, 1.0 / (b * a)).sample()
            return torch.poisson(lam)

    return Net()


def deepar_fit(net, Z, X, item, nu, t0, cfg, seed, device='cpu', log=None):
    """Maximum likelihood on the training windows Z (n, T) with covariates X (n, T, p): the likelihood terms of all T
    steps (t0 = 0 in the notation of Section 3.2), Adam, early stopping on the last cfg['val_share'] of the windows
    (drawn at random when the windows are a random sample; the last ones in time otherwise)."""
    import torch
    torch.manual_seed(seed)
    if device == 'cpu':
        torch.set_num_threads(1 if NET['threads'] == 1 else 4)
    n = len(Z)
    nv = max(1, int(cfg['val_share'] * n))
    Zt, Xt, It, Nt = (torch.as_tensor(a) for a in (Z, X, item, nu))
    tr, va = np.arange(n - nv), np.arange(n - nv, n)
    net.to(device)
    opt = torch.optim.Adam(net.parameters(), lr=cfg['lr'])

    def loss_of(idx):
        z = Zt[idx].to(device)
        zprev = torch.cat([torch.zeros_like(z[:, :1]), z[:, :-1]], dim=1)
        a, b, _ = net.step(zprev, Xt[idx].to(device), It[idx].to(device), Nt[idx].to(device))
        return net.nll(z, a, b).mean()

    best, state, wait, hist = np.inf, None, 0, []
    for ep in range(cfg['epochs']):
        net.train()
        perm = np.random.default_rng(seed + ep).permutation(tr)
        for i in range(0, len(perm), cfg['batch']):
            loss = loss_of(perm[i:i + cfg['batch']])
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 10.0)
            opt.step()
        net.eval()
        with torch.no_grad():
            v = float(np.mean([float(loss_of(va[i:i + 1024])) for i in range(0, len(va), 1024)]))
        hist.append(v)
        if log:
            print(f'   {log}: epoch {ep + 1}, validation NLL {v:.4f}', flush=True)
        if v < best - 1e-5:
            best, state, wait = v, {k: t.detach().cpu().clone() for k, t in net.state_dict().items()}, 0
        else:
            wait += 1
            if wait >= cfg['patience']:
                break
    net.load_state_dict(state)
    net.to('cpu')
    net.eval()
    return net, hist


def deepar_sample(net, zc, xc, xf, item, nu, M=200, seed=0):
    """Ancestral sampling: condition on zc (B, L) with covariates xc, then draw M paths over the future covariates xf
    (B, H, p), feeding each draw back as the next input. Returns (M, B, H)."""
    import torch
    torch.manual_seed(seed)
    zc, xc, xf, item, nu = (torch.as_tensor(a) for a in (zc, xc, xf, item, nu))
    B, H = xf.shape[0], xf.shape[1]
    with torch.no_grad():
        zprev = torch.cat([torch.zeros_like(zc[:, :1]), zc[:, :-1]], dim=1)
        _, _, state = net.step(zprev, xc, item, nu)
        state = tuple(s.repeat_interleave(M, dim=1) for s in state)       # every path starts from the same state
        prev = zc[:, -1].repeat_interleave(M)
        it, nn_ = item.repeat_interleave(M), nu.repeat_interleave(M)
        xfm = xf.repeat_interleave(M, dim=0)
        out = []
        for j in range(H):
            a, b, state = net.step(prev[:, None], xfm[:, j:j + 1], it, nn_, state)
            prev = net.sample(a[:, 0], b[:, 0])
            out.append(prev)
    return torch.stack(out, dim=1).reshape(B, M, H).transpose(0, 1).numpy()


def fit_deepar_load(y, X, end, seed, cfg=None, size=24 * TRAIN_DAYS, device='cpu', net=None):
    """DeepAR on the training window of the load: windows of L + 36 hours starting at every hour, scale nu = 1 + mean of
    the conditioning range, Gaussian likelihood, the covariates of the other networks; validation on the windows of the
    last 28 days. First fit (net is None): DEEPAR_LOAD['epochs_first'] passes; later refits continue from the weights
    of the previous refit (warm start) for at most DEEPAR_LOAD['epochs_refit'] passes with early stopping."""
    cfg = cfg or NET
    L = cfg['L']
    tr, val = split_windows(end, size, L, cfg['val_days'])
    e = np.r_[tr, val]
    idx = e[:, None] + np.arange(-L + 1, H_OUT + 1)[None, :]
    Z = y[idx].astype(np.float32)
    nu = (1.0 + Z[:, :L].mean(1)).astype(np.float32)
    first = net is None
    if first:
        net = deepar_net(X.shape[1], hidden=DEEPAR['hidden'], layers=DEEPAR['layers'])
    ep = DEEPAR_LOAD['epochs_first'] if first else DEEPAR_LOAD['epochs_refit']
    c = dict(cfg, val_share=len(val) / len(e), lr=DEEPAR_LOAD['lr'], epochs=ep,
             patience=ep if first else DEEPAR_LOAD['patience'])
    return deepar_fit(net, Z, X[idx], np.zeros(len(e), dtype=np.int64), nu, L, c, seed, device)


def predict_deepar_load(net, y, X, e, L, M, seed):
    """M sample paths of the 36 hours after the last observed hour e; returns (M, 36)."""
    ci = np.arange(e - L + 1, e + 1)
    fi = np.arange(e + 1, e + H_OUT + 1)
    zc = y[ci][None].astype(np.float32)
    nu = (1.0 + zc.mean(1)).astype(np.float32)
    return deepar_sample(net, zc, X[ci][None], X[fi][None], np.zeros(1, dtype=np.int64), nu, M, seed)[:, 0]


# =============================================================================
# 3. THE LOAD BACKTEST OF THE NETWORKS (processes --nets load <kind> <seed>)
# =============================================================================
def load_setup():
    """The load, its calendar and the rolling origins of Chapters 3 and 4 (first forecast day 1 January 2025)."""
    df, cal, y, org_all, org = g4.load_setup()
    return df, cal, y, org


def run_load_net(kind, seed=SEED, device='cpu'):
    """Rolling-origin day-ahead forecasts of one network: refit every 28 days on the last 364 days before the issue;
    point forecasts (days, 24); for DeepAR also the 19 quantiles and the sample paths of the example week."""
    df, cal, y, org = load_setup()
    C = covariates(cal, len(y))
    L = NET['L']
    F = np.zeros((len(org), 24))
    Q = np.zeros((len(org), 24, len(TAUS)))
    days = [day_str(df.index[t + 1]) for t in org]
    paths, secs, epochs, npar, net = {}, [], [], 0, None
    t0 = time.time()
    for k, t in enumerate(org):
        end = t + 1 - ISSUE_GAP
        e = end - 1
        if k % REFIT_DAYS == 0:
            t1 = time.time()
            if kind == 'deepar':
                net, hist = fit_deepar_load(y, C, end, seed + k, device=device, net=net)
            else:
                net, my, sy, hist = fit_seq(kind, y, C, end, seed + k, device=device)
            secs.append(time.time() - t1)
            epochs.append(len(hist))
            npar = n_params(net)
            print(f'   {kind} (seed {seed}): origin {k}/{len(org)}, {len(hist)} epochs, {time.time() - t0:.0f} s', flush=True)
        if kind == 'deepar':
            S = predict_deepar_load(net, np.r_[y[:end], np.zeros(H_OUT)], C, e, L, DEEPAR['samples'], seed + k)[:, H_EVAL]
            Q[k] = np.quantile(S, TAUS, axis=0).T
            F[k] = np.median(S, axis=0)
            if FAN_DAY <= days[k] <= day_str(pd.Timestamp(FAN_DAY) + pd.Timedelta(days=6)):
                paths[days[k]] = S[:30]
        else:
            F[k] = predict_seq(net, kind, y, C, e, my, sy, L)
    out = {'F': F, 'org': np.asarray(org), 'secs': np.array(secs), 'epochs': np.array(epochs), 'npar': np.array(npar)}
    if kind == 'deepar':
        out['Q'] = Q
        out['paths'] = np.array([paths[d] for d in sorted(paths)])
    return out


def load_net(kind, seed=SEED):
    return nets(f'ch6_load_{kind}_s{seed}', 'load', kind, seed)


# =============================================================================
# 4. BACKPROPAGATION THROUGH TIME: GRADIENT NORMS (process --nets bptt)
# =============================================================================
def unrolled_grads(kind, rnn, head, ctx, fut, target):
    """Norm of the gradient of the loss with respect to the hidden state h_t (for the LSTM: h_t and the cell state c_t)
    at every step of the context, from an explicit unrolling of the recursion with the weights of `rnn`."""
    import torch
    W, U = rnn.weight_ih_l0, rnn.weight_hh_l0
    b = rnn.bias_ih_l0 + rnn.bias_hh_l0
    n = U.shape[1]
    h = torch.zeros(ctx.shape[0], n)
    c = torch.zeros(ctx.shape[0], n)
    keep = []
    for t in range(ctx.shape[1]):
        x = ctx[:, t]
        if kind == 'rnn':
            h = torch.tanh(x @ W.T + h @ U.T + b)
            node = h
        elif kind == 'lstm':
            g = x @ W.T + h @ U.T + b
            i, f, gg, o = torch.sigmoid(g[:, :n]), torch.sigmoid(g[:, n:2 * n]), torch.tanh(g[:, 2 * n:3 * n]), torch.sigmoid(g[:, 3 * n:])
            c = f * c + i * gg
            h = o * torch.tanh(c)
            node = torch.cat([h, c], dim=1)
            node.retain_grad()
            keep.append(node)
            h, c = node[:, :n], node[:, n:]
            continue
        else:
            gi = x @ W.T + rnn.bias_ih_l0
            gh = h @ U.T + rnn.bias_hh_l0
            r, z = torch.sigmoid(gi[:, :n] + gh[:, :n]), torch.sigmoid(gi[:, n:2 * n] + gh[:, n:2 * n])
            cand = torch.tanh(gi[:, 2 * n:] + r * gh[:, 2 * n:])
            h = (1 - z) * cand + z * h
            node = h
        node.retain_grad()
        keep.append(node)
        h = node
    pred = head(torch.cat([h, fut[:, 12:].flatten(1)], dim=1))
    loss = ((pred - target[:, H_EVAL]) ** 2).mean()
    loss.backward()
    return np.array([float(k.grad.norm(dim=1).mean()) for k in keep])


def run_bptt():
    """Gradient norms by lag for the RNN, the LSTM and the GRU of the load backtest, on the first training window:
    at initialisation and after training; 256 validation windows."""
    import torch
    df, cal, y, org = load_setup()
    C = covariates(cal, len(y))
    end = org[0] + 1 - ISSUE_GAP
    L = NET['L']
    out = {}
    for kind in ('rnn', 'lstm', 'gru'):
        net, my, sy, hist = fit_seq(kind, y, C, end, SEED)
        ys = (y[:end] - my) / sy
        _, val = split_windows(end, 24 * TRAIN_DAYS, L, NET['val_days'])
        ctx, fut, Y = (torch.tensor(a) for a in seq_data(ys, C, val[::2][:256], L))
        torch.manual_seed(SEED)
        fresh = seq_net(kind, C.shape[1], L, NET['hidden'])
        for tag, m in (('init', fresh), ('trained', net)):
            m.zero_grad()
            out[f'{kind}_{tag}'] = unrolled_grads(kind, m.enc, m.head, ctx, fut, Y)
        # largest singular value of the recurrent matrix (RNN): the bound of the Jacobian norm
        if kind == 'rnn':
            out['rnn_sv_init'] = np.array(float(torch.linalg.svdvals(fresh.enc.weight_hh_l0)[0]))
            out['rnn_sv_trained'] = np.array(float(torch.linalg.svdvals(net.enc.weight_hh_l0)[0]))
    return out


# =============================================================================
# 5. THE CONTEXT LENGTH (process --nets context)
# =============================================================================
def run_context():
    """Validation MAE (MW) of the RNN, LSTM and GRU against the input length, first training window: fitted on the
    first 308 days, validated on the last 56 days before the first forecast origin; three seeds."""
    df, cal, y, org = load_setup()
    C = covariates(cal, len(y))
    end = org[0] + 1 - ISSUE_GAP
    cfg = dict(NET, val_days=56)
    out = {}
    for kind in ('rnn', 'lstm', 'gru'):
        res = np.zeros((3, len(CONTEXTS)))
        for j, L in enumerate(CONTEXTS):
            for s in range(3):
                # the same training targets for every L: the window is extended backwards by L hours
                res[s, j] = min(fit_seq(kind, y, C, end, SEED + s, L=L, cfg=cfg, size=24 * TRAIN_DAYS + L - 168)[3]) * 1000
            print(f'   context {kind} L={L}: {res[:, j].round(0)}', flush=True)
        out[kind] = res
    return out


# =============================================================================
# 6. THE ADDING PROBLEM (process --nets adding)
# =============================================================================
def adding_data(n, T, seed):
    """The adding problem (Hochreiter and Schmidhuber 1997; Bai, Kolter and Koltun 2018, Section 4): inputs of depth 2,
    random values in [0, 1] and a marker that is 1 at two positions (one in each half); target = sum of the two marked
    values."""
    rng = np.random.default_rng(seed)
    v = rng.random((n, T))
    m = np.zeros((n, T))
    i1 = rng.integers(0, T // 2, n)
    i2 = rng.integers(T // 2, T, n)
    m[np.arange(n), i1] = 1
    m[np.arange(n), i2] = 1
    return np.stack([v, m], axis=-1).astype(np.float32), (v[np.arange(n), i1] + v[np.arange(n), i2]).astype(np.float32)


def adding_net(kind, s):
    """Networks of the adding problem: input (batch, T, 2), output the sum (batch,)."""
    import torch
    from torch import nn

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            if kind == 'tcn':
                self.enc = tcn_stack(2, s['channels'], s['k'], s['levels'], init_std=0.01)
                width = s['channels']
            else:
                rnn = {'rnn': nn.RNN, 'lstm': nn.LSTM, 'gru': nn.GRU}[kind]
                self.enc = rnn(2, s['hidden'], s['layers'], batch_first=True)
                width = s['hidden']
                if kind == 'lstm' and s.get('forget_bias') is not None:
                    for name, b in self.enc.named_parameters():
                        if name.startswith('bias_ih'):
                            b.data[width:2 * width] = s['forget_bias']
                        elif name.startswith('bias_hh'):
                            b.data[width:2 * width] = 0.0
            self.out = nn.Linear(width, 1)
            if kind == 'tcn':
                self.out.weight.data.normal_(0, 0.01)

        def forward(self, x):
            h = self.enc(x.transpose(1, 2))[:, :, -1] if kind == 'tcn' else self.enc(x)[0][:, -1]
            return self.out(h)[:, 0]

    return Net()


def run_adding(name):
    """Test MSE against the training iteration for one network of ADD_MODELS (batches of 32, 7,000 iterations, test
    set of 1,000 sequences evaluated every 100 iterations)."""
    import torch
    torch.set_num_threads(NET['threads'])
    T = ADD['T']
    Xtr, Ytr = (torch.tensor(a) for a in adding_data(ADD['n_train'], T, SEED))
    Xte, Yte = (torch.tensor(a) for a in adding_data(ADD['n_test'], T, SEED + 1))
    kind, s = ADD_MODELS[name]
    torch.manual_seed(SEED)
    net = adding_net(kind, s)
    opt = (torch.optim.Adam if s['opt'] == 'adam' else torch.optim.SGD)(net.parameters(), lr=s['lr'])
    curve = []
    perm = torch.randperm(len(Xtr))
    pos = 0
    t0 = time.time()
    for it in range(ADD['iters'] + 1):
        if it % ADD['every'] == 0:
            net.eval()
            with torch.no_grad():
                curve.append(float(((net(Xte) - Yte) ** 2).mean()))
            net.train()
        if pos + ADD['batch'] > len(Xtr):
            perm, pos = torch.randperm(len(Xtr)), 0
        b = perm[pos:pos + ADD['batch']]
        pos += ADD['batch']
        loss = ((net(Xtr[b]) - Ytr[b]) ** 2).mean()
        opt.zero_grad()
        loss.backward()
        if s.get('clip'):
            torch.nn.utils.clip_grad_norm_(net.parameters(), s['clip'])
        opt.step()
    print(f'   adding {name}: {n_params(net)} weights, final test MSE {curve[-1]:.5f}, {time.time() - t0:.0f} s', flush=True)
    return {'iters': np.arange(0, ADD['iters'] + 1, ADD['every']), 'mse': np.array(curve), 'npar': np.array(n_params(net)),
            'baseline': np.array(float(((Yte - 1.0) ** 2).mean())), 'secs': np.array(time.time() - t0)}


def adding_key(name):
    return 'ch6_adding_' + name.lower().replace(' ', '_').replace('(', '').replace(')', '')


# =============================================================================
# 7. ELECTRICITY: DATA, DeepAR (process --nets elec <variant>) AND THE BENCHMARKS
# =============================================================================
def elec_data():
    """Hourly load (kW) of the 370 customers of the UCI electricity data, 1 January to 7 September 2014."""
    name = 'electricity/uci_electricity_hourly_2014.csv.gz'
    p = os.path.join(DATA_DIR, name)
    df = pd.read_csv(p if os.path.exists(p) else DATA_RAW + name, index_col='time', parse_dates=True)
    return df


def elec_setup():
    """The data (customers x hours), the first test hour T0, and the covariates of Section 3.4 for hourly data on an
    index extended by L hours before the first observation (windows may start there): hour of the day and day of the
    week as numeric values (T + L, 2), the age of each series in hours since its first non-zero observation
    (n, T + L); all standardised with the moments of the training range."""
    df = elec_data()
    Z = df.values.T.astype(np.float32)                                  # (370, T)
    L = ELEC['L']
    T0 = int(np.searchsorted(df.index, pd.Timestamp(ELEC['train_end'])))  # first test hour
    hours = pd.date_range(df.index[0] - pd.Timedelta(hours=L), periods=Z.shape[1] + L, freq='h')
    X = np.column_stack([hours.hour, hours.dayofweek]).astype(float)
    X = ((X - X[L:L + T0].mean(0)) / X[L:L + T0].std(0)).astype(np.float32)
    first = np.array([np.nonzero(z)[0][0] if np.any(z) else 0 for z in Z])
    age = np.arange(-L, Z.shape[1])[None, :] - first[:, None]
    age = ((age - age[:, L:L + T0].mean()) / age[:, L:L + T0].std()).astype(np.float32)
    return df, Z, T0, X, age


def run_elec(variant='deepar', device='cpu'):
    """DeepAR on the electricity data with the settings of the paper: conditioning range 168 hours, prediction range 24,
    three LSTM layers of 40 cells, embedding of the customer (20), Gaussian likelihood, Adam with learning rate 0.001,
    batches of 64, 500,000 training windows drawn with probability proportional to the scale of the customer; one model
    for the seven rolling windows; 200 sample paths. variant 'noscale': no scale handling and uniform sampling."""
    v = ELEC_VARIANTS[variant]
    df, Z, T0, Xp, agep = elec_setup()
    n, L, H = len(Z), ELEC['L'], ELEC['H']
    T = L + H
    rng = np.random.default_rng(SEED)
    w = Z[:, :T0].mean(1)
    pr = w / w.sum() if v['weighted'] else np.full(n, 1 / n)
    item = rng.choice(n, ELEC['n_examples'], p=pr)
    # the window may start before the first hour of the training range (zeros there); its last hour is before T0
    start = rng.integers(-L + 1, T0 - T + 1, ELEC['n_examples'])
    Zp = np.concatenate([np.zeros((n, L), np.float32), Z], axis=1)       # index shifted by L

    def cov(it, ix):
        return np.concatenate([Xp[ix], agep[it[:, None], ix][..., None]], axis=-1).astype(np.float32)
    idx = start[:, None] + np.arange(T)[None, :] + L
    Zw = Zp[item[:, None], idx]
    nu = (1.0 + Zw[:, :L].mean(1)).astype(np.float32)
    net = deepar_net(3, n_items=n, emb=DEEPAR['emb'], hidden=DEEPAR['hidden'], layers=DEEPAR['layers'], scale=v['scale'])
    t0 = time.time()
    net, hist = deepar_fit(net, Zw, cov(item, idx), item.astype(np.int64), nu, L, ELEC, SEED, device,
                           log=f'electricity {variant}')
    secs = time.time() - t0
    # seven rolling windows of 24 hours, one model
    S = np.zeros((ELEC['days'], DEEPAR['samples'], n, H), np.float32)
    it = np.arange(n)
    for d in range(ELEC['days']):
        a = T0 + 24 * d + L
        ci, fi = np.broadcast_to(np.arange(a - L, a), (n, L)), np.broadcast_to(np.arange(a, a + H), (n, H))
        zc = Zp[:, a - L:a]
        S[d] = deepar_sample(net, zc, cov(it, ci), cov(it, fi), it, (1.0 + zc.mean(1)).astype(np.float32),
                             DEEPAR['samples'], SEED + d)
    q = np.quantile(S, [0.1, 0.5, 0.9], axis=1)                        # (3, days, n, H)
    # rho-quantiles of the daily sums (span L = 0, S = 24), from the summed paths
    qs = np.quantile(S.sum(-1), [0.5, 0.9], axis=1)                    # (2, days, n)
    grid = np.round(np.arange(0.05, 0.96, 0.05), 2)
    cov = np.array([np.mean(np.quantile(S, g, axis=1) > Z[:, T0:T0 + 24 * ELEC['days']].reshape(n, ELEC['days'], H).transpose(1, 0, 2))
                    for g in grid])
    return {'q10': q[0], 'q50': q[1], 'q90': q[2], 'mean': S.mean(1), 'qsum50': qs[0], 'qsum90': qs[1], 'coverage': cov,
            'grid': grid, 'hist': np.array(hist), 'secs': np.array(secs), 'npar': np.array(n_params(net)),
            'paths': S[0, :30, :, :][:, np.argsort(w)[[n // 2, -5]], :]}


def elec_net(variant):
    return nets(f'ch6_elec_{variant}', 'elec', variant)


def elec_lgb_feats(Zs, t_issue, items, hours_idx, dow_idx):
    """Rows (customer, issue, horizon 1-24) of the global LightGBM on the scaled series Zs (n, T): the last 24 scaled
    values, the value a week before the target, the mean of the last 24 and 168 hours, hour, weekday, horizon, customer."""
    rows = []
    for a in t_issue:                                                # a = first forecast hour; last observation a - 1
        last = Zs[:, a - 24:a][:, ::-1]                              # y(a-1), ..., y(a-24)
        m24, m168 = Zs[:, a - 24:a].mean(1), Zs[:, a - 168:a].mean(1)
        for h in range(24):
            rows.append(np.column_stack([last, Zs[:, a + h - 168], m24, m168, np.full(len(Zs), hours_idx[a + h]),
                                         np.full(len(Zs), dow_idx[a + h]), np.full(len(Zs), h), items]))
    return np.vstack(rows)


def run_elec_lgb():
    """Global LightGBM on the electricity data: one model for the 370 customers and the 24 horizons, each series divided
    by its mean over the training range, issues at 00:00 of every training day; one model for the seven test windows."""
    def run():
        df, Z, T0, _, _ = elec_setup()
        n = len(Z)
        sc = 1.0 + Z[:, :T0].mean(1)
        Zs = Z / sc[:, None]
        hours, dow = df.index.hour.values, df.index.dayofweek.values
        tr = np.arange(168, T0 - 24 + 1, 24)
        X = elec_lgb_feats(Zs, tr, np.arange(n), hours, dow)
        Y = np.concatenate([Zs[:, a + h] for a in tr for h in range(24)])
        m = g3.lgbm(n_estimators=600, learning_rate=0.05, num_leaves=63, min_child_samples=50)
        m.fit(X, Y, categorical_feature=[X.shape[1] - 1])
        te = T0 + 24 * np.arange(ELEC['days'])
        Zpad = np.concatenate([Zs, np.zeros((n, 24), np.float32)], axis=1)
        F = m.predict(elec_lgb_feats(Zpad, te, np.arange(n), np.r_[hours, hours[:24]], np.r_[dow, dow[:24]]))
        F = F.reshape(ELEC['days'], 24, n).transpose(0, 2, 1) * sc[None, :, None]
        return {'F': F, 'n_rows': np.array(len(Y))}
    return _npz6('ch6_elec_lgb', run)


# =============================================================================
# 8. M5: DeepAR WITH THE NEGATIVE BINOMIAL LIKELIHOOD (process --nets m5)
# =============================================================================
def m5_cov(cal, price):
    """Covariates of DeepAR on M5, known in advance: weekday, month, day of the month, SNAP day, event day (calendar);
    relative price of the product; age is added per product. Returns calendar (T, 5) and price (n, T), standardised."""
    ev = cal['event_name_1'].notna().astype(float).values
    X = np.column_stack([cal['wday'].values, cal['month'].values, pd.to_datetime(cal['date']).dt.day.values,
                         cal['snap_CA'].values, ev]).astype(float)
    X = (X - X.mean(0)) / X.std(0)
    pm = np.nanmax(price, axis=1, keepdims=True)
    P = np.nan_to_num(price / pm, nan=1.0)
    return X.astype(np.float32), ((P - P.mean()) / P.std()).astype(np.float32)


def run_m5(device='cpu'):
    """DeepAR on the M5 sales of store CA_1, department FOODS_3: conditioning range 56 days, prediction range 28, three
    LSTM layers of 40 cells, product embedding (20), negative binomial likelihood, scale nu = 1 + mean of the
    conditioning range, windows drawn with probability proportional to the scale; 200 sample paths of the 28 test
    days."""
    sales, cal, prices = g3.m5_data()
    Y, cal, price = g3.m5_long(sales, cal, prices)
    Y = Y.astype(np.float32)
    n, LT, L, H = Y.shape[0], g3.M5_TRAIN_END, M5['L'], M5['H']
    T = L + H
    Xc, P = m5_cov(cal, price)
    first = np.array([np.nonzero(z[:LT])[0][0] if np.any(z[:LT]) else 0 for z in Y])
    age = np.arange(Y.shape[1])[None, :] - first[:, None]
    age = ((age - age[:, :LT].mean()) / age[:, :LT].std()).astype(np.float32)
    rng = np.random.default_rng(SEED)
    w = 1.0 + Y[:, LT - 364:LT].mean(1)
    item = rng.choice(n, M5['n_examples'], p=w / w.sum())
    lo = np.maximum(first[item] - L + 1, 0)                             # windows start at most L - 1 days before the first sale
    start = (lo + rng.random(M5['n_examples']) * (LT - T + 1 - lo)).astype(int)
    idx = start[:, None] + np.arange(T)[None, :]
    Zw = Y[item[:, None], idx]

    def cov(it, ix):
        return np.concatenate([Xc[ix], P[it[:, None], ix][..., None], age[it[:, None], ix][..., None]], axis=-1).astype(np.float32)
    nu = (1.0 + Zw[:, :L].mean(1)).astype(np.float32)
    net = deepar_net(Xc.shape[1] + 2, n_items=n, emb=DEEPAR['emb'], hidden=M5['hidden'], layers=M5['layers'], lik='negbin')
    t0 = time.time()
    net, hist = deepar_fit(net, Zw, cov(item, idx), item.astype(np.int64), nu, L, M5, SEED, device, log='M5')
    secs = time.time() - t0
    it = np.arange(n)
    ci, fi = np.arange(LT - L, LT), np.arange(LT, LT + H)
    zc = Y[:, ci]
    S = deepar_sample(net, zc, cov(it, np.broadcast_to(ci, (n, L))), cov(it, np.broadcast_to(fi, (n, H))), it,
                      (1.0 + zc.mean(1)).astype(np.float32), DEEPAR['samples'], SEED)          # (M, n, 28)
    rngp = np.random.default_rng(SEED)
    below = (S < Y[None, :, LT:LT + H]).mean(0)
    equal = (S == Y[None, :, LT:LT + H]).mean(0)
    pit = below + rngp.random(below.shape) * equal                                              # randomised PIT
    return {'mean': S.mean(0), 'Q': np.quantile(S, M5_LEVELS, axis=0).transpose(1, 2, 0), 'pit': pit,
            'hist': np.array(hist), 'secs': np.array(secs), 'npar': np.array(n_params(net)),
            'paths': S[:30][:, np.argsort(w)[[-1, n // 2]], :]}


# =============================================================================
# 9. MAIN OF THE NETWORK PROCESSES
# =============================================================================
def nets_main(args):
    task = args[0]
    dev = os.environ.get('AITS_DEVICE', 'cpu')
    if task == 'load':
        kind, seed = args[1], int(args[2])
        r = run_load_net(kind, seed, device=dev if kind in ('deepar', 'tcn') else 'cpu')
        np.savez_compressed(cache_path(f'ch6_load_{kind}_s{seed}'), **r)
    elif task == 'bptt':
        np.savez_compressed(cache_path('ch6_bptt'), **run_bptt())
    elif task == 'context':
        np.savez_compressed(cache_path('ch6_context'), **run_context())
    elif task == 'adding':
        np.savez_compressed(cache_path(adding_key(args[1])), **run_adding(args[1]))
    elif task == 'elec':
        np.savez_compressed(cache_path(f'ch6_elec_{args[1]}'), **run_elec(args[1], device=dev))
    elif task == 'm5':
        np.savez_compressed(cache_path('ch6_m5'), **run_m5(device=dev))
    else:
        raise SystemExit(f'unknown task {task}')


if __name__ == '__main__' and '--nets' in sys.argv:
    nets_main(sys.argv[sys.argv.index('--nets') + 1:])
    sys.exit(0)


# =============================================================================
# 10. THE LOAD: FORECASTS OF ALL METHODS AND THEIR EVALUATION
# =============================================================================
def load_forecasts():
    """Observations and point forecasts (days, 24) of every method on the rolling origins of Chapters 3 and 4: the
    seasonal naive (lag 168) and the pooled LightGBM from the point backtest of Chapter 4, the networks from their
    cached backtests."""
    df, cal, y, org_all, org = g4.load_setup()
    P = _npz6('ch6_load_point', lambda: g4.run_point(y, cal, org_all))
    sel = np.isin(P['org'], org)
    F = {'snaive': P['S'][sel], 'lgb': P['F'][sel]}
    for k in KINDS:
        F[k] = load_net(k)['F']
    return df, y, org, org_all, P['Y'][sel], F, P


def mase_scales(y, org):
    """Scale of MASE at each origin: in-sample MAE of the seasonal naive forecast (m = 24) on the 364 days before the
    issue (Chapters 1 and 3)."""
    out = []
    for t in org:
        w = y[t + 1 - ISSUE_GAP - 24 * TRAIN_DAYS:t + 1 - ISSUE_GAP]
        out.append(np.mean(np.abs(w[24:] - w[:-24])))
    return np.array(out)


def load_eval():
    df, y, org, org_all, Y, F, P = load_forecasts()
    sc = mase_scales(y, org)
    order = ['snaive', 'lgb'] + KINDS
    out = {'n_days': int(len(org)), 'first': day_str(df.index[org[0] + 1]), 'last': day_str(df.index[org[-1] + 1]),
           'order': order, 'm': {}}
    dmae = {k: np.abs(Y - F[k]).mean(1) * 1000 for k in order}                # daily MAE (MW)
    for k in order:
        e = Y - F[k]
        out['m'][k] = {'mae': float(np.abs(e).mean() * 1000), 'rmse': float(np.sqrt((e ** 2).mean()) * 1000),
                       'mase': float(np.mean(np.abs(e).mean(1) / sc)), 'bias': float(e.mean() * 1000),
                       'mae_hour': (np.abs(e).mean(0) * 1000).tolist()}
        if k in KINDS:
            r = load_net(k)
            out['m'][k].update(npar=int(r['npar']), secs=float(r['secs'].mean()), epochs=float(r['epochs'].mean()))
    # Diebold-Mariano tests on the daily MAE (HAC with 6 lags, as in Chapter 4), each network against LightGBM and
    # against the seasonal naive; Bonferroni correction over the networks
    dmse = {k: ((Y - F[k]) ** 2).mean(1) * 1e6 for k in order}                # daily mean squared error (MW^2)
    out['dm_lgb'] = {k: fm.dm_test(dmae[k] - dmae['lgb'], h=7) for k in KINDS}
    out['dm_lgb_mse'] = {k: fm.dm_test(dmse[k] - dmse['lgb'], h=7) for k in KINDS}
    out['dm_snaive'] = {k: fm.dm_test(dmae[k] - dmae['snaive'], h=7) for k in KINDS + ['lgb']}
    for k in KINDS:
        out['dm_lgb'][k]['p_bonf'] = float(min(1.0, len(KINDS) * out['dm_lgb'][k]['p']))
        out['dm_lgb_mse'][k]['p_bonf'] = float(min(1.0, len(KINDS) * out['dm_lgb_mse'][k]['p']))
    out['best_net'] = min(KINDS, key=lambda k: out['m'][k]['mae'])
    out['n_refits'] = int(len(load_net('lstm')['secs']))
    # holidays and ordinary days (the target day)
    days = pd.DatetimeIndex([df.index[t + 1] for t in org]).normalize()
    hol = df['hol'].values[org + 1].astype(bool)
    out['n_hol'] = int(hol.sum())
    out['mae_hol'] = {k: float(dmae[k][hol].mean()) for k in order}
    out['mae_ord'] = {k: float(dmae[k][~hol].mean()) for k in order}
    return out, (df, y, org, org_all, Y, F, P, dmae, days)


def fig_load(save_it=True):
    out, (df, y, org, org_all, Y, F, P, dmae, days) = load_eval()
    M = out['m']
    order = out['order']
    yy = np.arange(len(order))[::-1]
    cols = [COL[k] for k in order]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for ax, key, lab in [(axs[0], 'mae', 'MAE (MW)'), (axs[1], 'rmse', 'RMSE (MW)')]:
        v = [M[k][key] for k in order]
        ax.barh(yy, v, color=cols)
        for yi, vi in zip(yy, v):
            ax.text(vi + 0.01 * max(v), yi, f'{vi:.0f}', va='center', fontsize=9.5)
        ax.set_xlim(0, 1.15 * max(v))
        ax.set_xlabel(lab)
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels([NAMES[k] for k in order])
    plt.tight_layout()
    save('aits_ch6_load_scores', save_it)
    # MAE by hour of the forecast day
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for k in ['snaive', 'lgb', 'lstm', 'tcn', 'seq2seq', 'deepar']:
        ax.plot(np.arange(24), M[k]['mae_hour'], color=COL[k], marker='o', ms=3, lw=1.4, label=NAMES[k])
    ax.set_xlabel('Hour of the forecast day (forecast issued at 12:00 of the previous day)')
    ax.set_ylabel('MAE (MW)')
    ax.set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 23])
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch6_hour', save_it)
    return out


def fig_week(save_it=True):
    """One week of day-ahead forecasts: observed load, LightGBM, LSTM, TCN and the median of DeepAR."""
    df, y, org, org_all, Y, F, P = load_forecasts()
    days = pd.DatetimeIndex([df.index[t + 1] for t in org]).normalize()
    j0 = int(np.where(days == pd.Timestamp(FAN_DAY))[0][0])
    sl = slice(j0, j0 + 7)
    x = pd.date_range(FAN_DAY, periods=7 * 24, freq='h')
    fig, ax = plt.subplots(figsize=(10, 3.5))
    ax.plot(x, Y[sl].ravel() * 1000, color=st.DarkText, lw=1.8, label='Observed load')
    for k in ['lgb', 'lstm', 'tcn']:
        ax.plot(x, F[k][sl].ravel() * 1000, color=COL[k], lw=1.2, label=NAMES[k])
    ax.plot(x, F['deepar'][sl].ravel() * 1000, color=st.Amber, lw=1.2, label='DeepAR (median)')
    ax.set_ylabel('Load (MW)')
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b %Y'))
    st.legend_outside_bottom(ax, ncol=5)
    plt.tight_layout()
    save('aits_ch6_week', save_it)
    return {'first': FAN_DAY, 'last': day_str(pd.Timestamp(FAN_DAY) + pd.Timedelta(days=6)),
            'mae': {k: float(np.abs(Y[sl] - F[k][sl]).mean() * 1000) for k in ['snaive', 'lgb', 'lstm', 'tcn', 'deepar']},
            'peak': float(Y[sl].max() * 1000), 'trough': float(Y[sl].min() * 1000)}


def fig_seeds(save_it=True):
    """The spread of the backtest MAE across random seeds and the forecast averaged over the seeds (ensemble)."""
    df, y, org, org_all, Y, F, P = load_forecasts()
    lgb_d = np.abs(Y - F['lgb']).mean(1) * 1000
    out = {'seeds': SEEDS, 'lgb': float(lgb_d.mean()), 'k': {}}
    fig, ax = plt.subplots(figsize=(10, 3.2))
    for i, k in enumerate(SEED_KINDS):
        runs = np.array([load_net(k, s)['F'] for s in SEEDS])
        mae = np.abs(Y[None] - runs).mean((1, 2)) * 1000
        ens = runs.mean(0)
        ens_d = np.abs(Y - ens).mean(1) * 1000
        ax.plot(mae, np.full(len(mae), i), 'o', color=COL[k], ms=7, alpha=0.8,
                label='single seed' if i == 0 else None)
        ax.plot([ens_d.mean()], [i], 'D', color=st.DarkText, ms=8, label='average of the 5 seeds' if i == 0 else None)
        dm = fm.dm_test(ens_d - lgb_d, h=7)
        out['k'][k] = {'mae': mae.tolist(), 'min': float(mae.min()), 'max': float(mae.max()), 'sd': float(mae.std(ddof=1)),
                       'mean': float(mae.mean()), 'ens': float(ens_d.mean()), 'dm': dm,
                       'pair_dm': fm.dm_test(np.abs(Y - runs[0]).mean(1) * 1000 - np.abs(Y - runs[1]).mean(1) * 1000, h=7)}
    ax.axvline(out['lgb'], color=COL['lgb'], ls='--', lw=1.4, label='LightGBM (Chapter 3)')
    ax.set_yticks(range(len(SEED_KINDS)))
    ax.set_yticklabels([NAMES[k] for k in SEED_KINDS])
    ax.set_ylim(-0.6, len(SEED_KINDS) - 0.4)
    ax.invert_yaxis()
    ax.set_xlabel('MAE over the forecast days (MW)')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch6_seeds', save_it)
    return out


def deepar_prob():
    """Quantile forecasts of DeepAR and of the two past-error methods of Chapter 4 on the same days."""
    df, y, org, org_all, Y, F, P = load_forecasts()
    Q = {'DeepAR': np.sort(load_net('deepar')['Q'], axis=-1),
         'LightGBM + past errors': np.sort(g4.empirical(P['F'], P['Y'], org_all, org), axis=-1),
         'Seasonal naive + past errors': np.sort(g4.empirical(P['S'], P['Y'], org_all, org), axis=-1)}
    return df, org, Y, Q


def fig_deepar(save_it=True):
    df, org, Y, Q = deepar_prob()
    MW = 1000.0
    names = ['Seasonal naive + past errors', 'LightGBM + past errors', 'DeepAR']
    cc = {'Seasonal naive + past errors': st.Amber, 'LightGBM + past errors': st.MainBlue, 'DeepAR': st.IDAred}
    crps = {k: fm.crps_q(Y, Q[k], TAUS) * MW for k in names}
    out = {'m': {}}
    for k in names:
        q = Q[k]
        b = (Y[..., None] > q).sum(-1)
        pit = np.bincount(b.ravel(), minlength=20) / b.size * 20
        out['m'][k] = {'crps': float(crps[k].mean()), 'cover90': float(np.mean((Y >= q[..., 0]) & (Y <= q[..., 18]))),
                       'cover50': float(np.mean((Y >= q[..., 4]) & (Y <= q[..., 14]))),
                       'width90': float(np.mean(q[..., 18] - q[..., 0]) * MW),
                       'is90': float(fm.interval_score(Y, q[..., 0], q[..., 18], 0.1).mean() * MW),
                       'mae': float(np.abs(Y - q[..., 9]).mean() * MW), 'pit': pit.tolist(),
                       'pit_tails': float((pit[0] + pit[-1]) / 20), 'crps_hour': crps[k].mean(0).tolist()}
    out['dm'] = fm.dm_test(crps['DeepAR'].mean(1) - crps['LightGBM + past errors'].mean(1), h=7)
    out['dm_sn'] = fm.dm_test(crps['DeepAR'].mean(1) - crps['Seasonal naive + past errors'].mean(1), h=7)
    # chart 1: the example week, quantile fan of DeepAR and thirty sample paths of the first day
    days = pd.DatetimeIndex([df.index[t + 1] for t in org]).normalize()
    j0 = int(np.where(days == pd.Timestamp(FAN_DAY))[0][0])
    sl = slice(j0, j0 + 7)
    q = Q['DeepAR'][sl].reshape(-1, len(TAUS)) * MW
    obs = Y[sl].ravel() * MW
    x = pd.date_range(FAN_DAY, periods=7 * 24, freq='h')
    paths = load_net('deepar')['paths']
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.5), gridspec_kw={'width_ratios': [1.7, 1]})
    for (a, b), alpha in [((0, 18), 0.30), ((2, 16), 0.45), ((4, 14), 0.65)]:
        axs[0].fill_between(x, q[:, a], q[:, b], color=st.IDAred, alpha=alpha, lw=0,
                            label=f'{int(round(100 * (TAUS[b] - TAUS[a])))}% interval')
    axs[0].plot(x, q[:, 9], color=st.IDAred, lw=1.2, label='Median')
    axs[0].plot(x, obs, color=st.MainBlue, lw=1.2, label='Observed load')
    axs[0].set_ylabel('Load (MW)')
    axs[0].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b\n%Y'))
    axs[0].xaxis.set_major_locator(matplotlib.dates.DayLocator(interval=2))
    for i in range(paths.shape[1]):
        axs[1].plot(np.arange(24), paths[0, i] * MW, color=st.Purple, lw=0.6, alpha=0.6)
    axs[1].plot(np.arange(24), Y[j0] * MW, color=st.MainBlue, lw=1.8)
    axs[1].set_xlabel('Hour of the first day')
    axs[1].set_xticks([0, 6, 12, 18, 23])
    axs[1].set_title('30 sample paths', fontsize=11)
    st.fig_legend_bottom(fig, ncol=5, y=0.02)
    plt.tight_layout()
    save('aits_ch6_deepar_fan', save_it)
    inside = (obs >= q[:, 0]) & (obs <= q[:, 18])
    out['fan'] = {'inside90': float(inside.mean()), 'width90_mean': float(np.mean(q[:, 18] - q[:, 0])),
                  'width90_h0': float(np.mean(Q['DeepAR'][..., 0, 18] - Q['DeepAR'][..., 0, 0]) * MW),
                  'width90_h23': float(np.mean(Q['DeepAR'][..., 23, 18] - Q['DeepAR'][..., 23, 0]) * MW),
                  'width90_h12': float(np.mean(Q['DeepAR'][..., 12, 18] - Q['DeepAR'][..., 12, 0]) * MW)}
    # chart 2: CRPS, coverage of the 90% interval, PIT of DeepAR
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.2))
    yy = np.arange(3)[::-1]
    lab = ['Seasonal naive\n+ past errors', 'LightGBM\n+ past errors', 'DeepAR']
    v = [out['m'][k]['crps'] for k in names]
    axs[0].barh(yy, v, color=[cc[k] for k in names])
    for yi, vi in zip(yy, v):
        axs[0].text(vi + 3, yi, f'{vi:.0f}', va='center', fontsize=9.5)
    axs[0].set_xlim(0, 1.22 * max(v))
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels(lab)
    axs[0].set_xlabel('Mean CRPS (MW)')
    c = [100 * out['m'][k]['cover90'] for k in names]
    axs[1].barh(yy, c, color=[cc[k] for k in names])
    axs[1].axvline(90, color=st.DarkText, ls='--', lw=1.1)
    for yi, ci in zip(yy, c):
        axs[1].text(ci + 0.6 if ci < 85 else 91.0, yi, f'{ci:.1f}%', va='center', fontsize=9.5)
    axs[1].set_xlim(50, 100)
    axs[1].set_yticks(yy)
    axs[1].set_yticklabels([])
    axs[1].set_xlabel('Coverage of the 90% interval (%)')
    axs[2].bar(np.arange(20) * 0.05 + 0.025, out['m']['DeepAR']['pit'], width=0.05, color=st.IDAred)
    axs[2].axhline(1.0, color=st.DarkText, ls='--', lw=1)
    axs[2].set_xlabel('PIT of DeepAR')
    axs[2].set_ylabel('Density')
    plt.tight_layout()
    save('aits_ch6_load_prob', save_it)
    return out


# =============================================================================
# 11. BACKPROPAGATION THROUGH TIME, CONTEXT LENGTH, RECEPTIVE FIELD
# =============================================================================
def fig_bptt(save_it=True):
    R = nets('ch6_bptt', 'bptt')
    L = NET['L']
    lag = np.arange(L)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    out = {}
    for ax, tag, ttl in [(axs[0], 'init', 'At initialisation'), (axs[1], 'trained', 'After training')]:
        for k in ('rnn', 'lstm', 'gru'):
            g = R[f'{k}_{tag}'][::-1]                               # g[j]: j steps before the last hidden state
            ax.plot(lag, g / g[0], color=COL[k], lw=1.6, label=NAMES[k])
            out[f'{k}_{tag}'] = {'r24': float(g[24] / g[0]), 'r167': float(g[167] / g[0]),
                                 'half': int(np.argmax(g / g[0] < 0.5)) if np.any(g / g[0] < 0.5) else L}
        ax.set_yscale('log')
        ax.set_ylim(1e-12, 5)
        ax.set_title(ttl, fontsize=11)
        ax.set_xlabel('Steps back from the last hidden state')
        ax.set_xticks([0, 24, 48, 72, 96, 120, 144, 167])
    axs[0].set_ylabel('Relative gradient norm')
    st.fig_legend_bottom(fig, ncol=3, y=0.02)
    plt.tight_layout()
    save('aits_ch6_bptt', save_it)
    out['sv_init'], out['sv_trained'] = float(R['rnn_sv_init']), float(R['rnn_sv_trained'])
    # worked example: the scalar recursion h_t = w h_{t-1}; the gradient over k steps is w^k
    out['scalar'] = {f'{w}': {str(k): float(w ** k) for k in (24, 168)} for w in (0.9, 1.0, 1.1)}
    return out


def fig_context(save_it=True):
    R = nets('ch6_context', 'context')
    fig, ax = plt.subplots(figsize=(10, 3.3))
    out = {'L': CONTEXTS}
    for k in ('rnn', 'lstm', 'gru'):
        v = R[k]
        m = v.mean(0)
        ax.errorbar(np.arange(len(CONTEXTS)), m, yerr=[m - v.min(0), v.max(0) - m], color=COL[k], marker='o', ms=5,
                    lw=1.5, capsize=3, label=NAMES[k])
        out[k] = {'mean': m.tolist(), 'min': v.min(0).tolist(), 'max': v.max(0).tolist(),
                  'best': int(CONTEXTS[int(np.argmin(m))])}
    ax.set_xticks(np.arange(len(CONTEXTS)))
    ax.set_xticklabels([str(c) for c in CONTEXTS])
    ax.set_xlabel('Length of the input window (hours)')
    ax.set_ylabel('Validation MAE (MW)')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch6_context', save_it)
    return out


def receptive_field(k, n, dilated=True):
    """Receptive field of n residual blocks with two causal convolutions of kernel k each: dilation 2^i in block i
    (1 + 2 (k - 1)(2^n - 1)) or no dilation (1 + 2 (k - 1) n)."""
    return 1 + 2 * (k - 1) * ((2 ** n - 1) if dilated else n)


def fig_tcn(save_it=True):
    n = np.arange(1, 11)
    fig, ax = plt.subplots(figsize=(10, 3.3))
    for k, c in [(3, st.Forest), (7, st.Purple)]:
        ax.plot(n, [receptive_field(k, i) for i in n], color=c, marker='o', ms=4, lw=1.6, label=f'dilated, k = {k}')
        ax.plot(n, [receptive_field(k, i, False) for i in n], color=c, marker='s', ms=4, lw=1.4, ls='--',
                label=f'not dilated, k = {k}')
    for v, t in [(24, 'one day (24 h)'), (168, 'one week (168 h)'), (8760, 'one year (8760 h)')]:
        ax.axhline(v, color=st.Amber, ls=':', lw=1.1)
        ax.text(10.15, v * 1.12, t, va='bottom', fontsize=9, color=st.DarkText)
    ax.set_yscale('log')
    ax.set_xlim(0.8, 12.2)
    ax.set_xticks(n)
    ax.set_xlabel('Number of residual blocks')
    ax.set_ylabel('Receptive field (time steps)')
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch6_tcn', save_it)
    out = {'load': receptive_field(TCN['k'], TCN['levels']), 'load_plain': receptive_field(TCN['k'], TCN['levels'], False),
           'adding': receptive_field(6, 7), 'k3n5': receptive_field(3, 5), 'k3n6': receptive_field(3, 6),
           'k3n12': receptive_field(3, 12), 'plain_week': int(np.ceil((168 - 1) / (2 * (3 - 1)))),
           'plain_year': int(np.ceil((8760 - 1) / (2 * (3 - 1)))),
           'dil_year': int(np.ceil(np.log2((8760 - 1) / (2 * (3 - 1)) + 1)))}
    return out


# =============================================================================
# 12. THE ADDING PROBLEM
# =============================================================================
def fig_adding(save_it=True):
    cols = {'TCN': st.Forest, 'LSTM': st.IDAred, 'LSTM (Adam)': st.Crimson, 'GRU': st.Purple, 'RNN': st.Orange}
    lab = {'TCN': 'TCN', 'LSTM': 'LSTM (SGD)', 'LSTM (Adam)': 'LSTM (Adam)', 'GRU': 'GRU', 'RNN': 'RNN'}
    fig, ax = plt.subplots(figsize=(10, 3.5))
    out = {'T': ADD['T'], 'm': {}}
    for name in ADD_MODELS:
        R = nets(adding_key(name), 'adding', name)
        it, v = R['iters'], R['mse']
        ax.plot(it, v, color=cols[name], lw=1.6, ls='--' if name == 'LSTM (Adam)' else '-', label=lab[name])
        below = np.where(v < 0.01)[0]
        out['m'][name] = {'final': float(v[-1]), 'min': float(v.min()), 'npar': int(R['npar']),
                          'solved_at': int(it[below[0]]) if len(below) else -1, 'at1000': float(v[10]),
                          'at3000': float(v[30])}
        out['baseline'] = float(R['baseline'])
    ax.axhline(out['baseline'], color=st.Amber, ls=':', lw=1.3, label='always predicting 1')
    ax.set_xlabel('Training iteration (batches of 32)')
    ax.set_ylabel('Test MSE')
    ax.set_ylim(0, 0.25)
    st.legend_outside_bottom(ax, ncol=6)
    plt.tight_layout()
    save('aits_ch6_adding', save_it)
    out['paper'] = {'TCN': 5.8e-5, 'GRU': 5.3e-5, 'LSTM': 0.164, 'RNN': 0.177}       # Table 1, T = 600
    return out


# =============================================================================
# 13. ELECTRICITY: THE EXPERIMENT OF SALINAS ET AL. (2020)
# =============================================================================
def rho_risk(Z, Zq, rho):
    """rho-risk of Salinas et al. (2020, supplement): summed quantile losses 2 (Zq - Z)(rho 1{Zq > Z} - (1 - rho)
    1{Zq <= Z}) divided by the summed targets."""
    d = Zq - Z
    return float(np.sum(2 * d * (rho * (d > 0) - (1 - rho) * (d <= 0))) / np.sum(Z))


def elec_eval():
    df, Z, T0, _, _ = elec_setup()
    n, D, H = len(Z), ELEC['days'], ELEC['H']
    Y = Z[:, T0:T0 + 24 * D].reshape(n, D, H).transpose(1, 0, 2)          # (days, customers, 24)
    R = {k: elec_net(k) for k in ELEC_VARIANTS}
    lgb = run_elec_lgb()
    idx = T0 + 24 * np.arange(D)[:, None] + np.arange(H)[None, :]
    F = {'Seasonal naive (168)': Z[:, idx - 168].transpose(1, 0, 2), 'Global LightGBM': lgb['F'],
         'DeepAR': R['deepar']['q50'], 'DeepAR without scale handling': R['noscale']['q50']}
    out = {'n': int(n), 'T0': int(T0), 'first': day_str(df.index[0]), 'train_last': day_str(df.index[T0 - 1]),
           'test_first': day_str(df.index[T0]), 'test_last': day_str(df.index[T0 + 24 * D - 1]), 'm': {}}
    tot = np.abs(Y).sum()
    for k, f in F.items():
        e = Y - f
        out['m'][k] = {'nd': float(np.abs(e).sum() / tot), 'nrmse': float(np.sqrt((e ** 2).mean()) / np.abs(Y).mean()),
                       'rho50': rho_risk(Y, f, 0.5)}
    for k, r in (('DeepAR', R['deepar']), ('DeepAR without scale handling', R['noscale'])):
        out['m'][k].update(rho90=rho_risk(Y, r['q90'], 0.9), rho50_day=rho_risk(Y.sum(-1), r['qsum50'], 0.5),
                           rho90_day=rho_risk(Y.sum(-1), r['qsum90'], 0.9),
                           cover80=float(np.mean((Y >= r['q10']) & (Y <= r['q90']))), coverage=r['coverage'].tolist(),
                           epochs=int(len(r['hist'])), secs=float(r['secs']), npar=int(r['npar']),
                           nll=float(r['hist'].min()))
    # Diebold-Mariano tests on the 168 hourly sums of absolute errors (in units of ND), HAC with 23 lags
    a = {k: np.abs(Y - f).sum(1).ravel() / (tot / (D * H)) for k, f in F.items()}
    out['dm'] = {k: fm.dm_test(a['DeepAR'] - a[k], h=24) for k in F if k != 'DeepAR'}
    # accuracy by size of the customer: ND of the smallest and the largest third
    size = Z[:, :T0].mean(1)
    o = np.argsort(size)
    third = n // 3
    for k, f in F.items():
        e = np.abs(Y - f)
        out['m'][k]['nd_small'] = float(e[:, o[:third]].sum() / np.abs(Y[:, o[:third]]).sum())
        out['m'][k]['nd_large'] = float(e[:, o[-third:]].sum() / np.abs(Y[:, o[-third:]]).sum())
    out['size'] = {'min': float(size[size > 0].min()), 'median': float(np.median(size)), 'max': float(size.max()),
                   'n_zero': int((size == 0).sum()), 'top10_share': float(np.sort(size)[-10:].sum() / size.sum())}
    out['paper'] = {'DeepAR': {'nd': 0.07, 'nrmse': 1.00}, 'MatFact': {'nd': 0.16, 'nrmse': 1.15}}
    out['lgb_rows'] = int(lgb['n_rows'])
    return out, (df, Z, T0, Y, F, R)


def fig_elec(save_it=True):
    out, (df, Z, T0, Y, F, R) = elec_eval()
    size = Z[:, :T0].mean(1)
    # chart 1: the scales of the customers and one week of two customers
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    axs[0].hist(np.log10(size[size > 0]), bins=30, color=st.MainBlue)
    axs[0].set_xlabel('Mean hourly load of the customer (kW, log scale)')
    axs[0].set_ylabel('Number of customers')
    axs[0].set_xticks([0, 1, 2, 3, 4])
    axs[0].set_xticklabels(['1', '10', '100', '1,000', '10,000'])
    o = np.argsort(size)
    pick = [int(o[len(o) // 2]), int(o[-5])]
    x = df.index[T0 - 168:T0]
    for i, c in zip(pick, [st.IDAred, st.Forest]):
        axs[1].plot(x, Z[i, T0 - 168:T0] / size[i], color=c, lw=1.1, label=f'{df.columns[i]} (mean {size[i]:,.0f} kW)')
    axs[1].set_ylabel('Load / mean load')
    axs[1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b\n%Y'))
    axs[1].xaxis.set_major_locator(matplotlib.dates.DayLocator(interval=2))
    st.legend_outside_bottom(axs[1], ncol=2, y=-0.32)
    plt.tight_layout()
    save('aits_ch6_elec_data', save_it)
    # chart 2: ND and NRMSE of the four methods
    names = list(F)
    cols = [st.Amber, st.MainBlue, st.IDAred, st.Purple]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.2), sharey=True)
    yy = np.arange(len(names))[::-1]
    for ax, key, lab in [(axs[0], 'nd', 'ND'), (axs[1], 'nrmse', 'NRMSE')]:
        v = [out['m'][k][key] for k in names]
        ax.barh(yy, v, color=cols)
        for yi, vi in zip(yy, v):
            ax.text(vi * 1.06, yi, f'{vi:.3f}', va='center', fontsize=9.5)
        ax.axvline(out['paper']['DeepAR'][key], color=st.DarkText, ls='--', lw=1.2, label='DeepAR in the paper')
        ax.set_xscale('log')
        ax.set_xlim(0.5 * min(v), 2.2 * max(v))
        ax.set_xlabel(lab + ' (log scale)')
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels(['Seasonal naive (168)', 'Global LightGBM', 'DeepAR', 'DeepAR without\nscale handling'])
    st.legend_outside_bottom(axs[1], ncol=1)
    plt.tight_layout()
    save('aits_ch6_elec_scores', save_it)
    # chart 3: calibration (coverage of each quantile) and the seven days of one customer
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), gridspec_kw={'width_ratios': [1, 1.6]})
    grid = R['deepar']['grid']
    axs[0].plot([0, 1], [0, 1], color=st.DarkText, ls='--', lw=1)
    axs[0].plot(grid, R['deepar']['coverage'], color=st.IDAred, marker='o', ms=3, lw=1.4, label='DeepAR')
    axs[0].plot(grid, R['noscale']['coverage'], color=st.Purple, marker='o', ms=3, lw=1.4, label='without scale handling')
    axs[0].set_xlabel('Quantile level')
    axs[0].set_ylabel('Share of observations below')
    i = pick[1]
    xt = df.index[T0:T0 + 168]
    axs[1].fill_between(xt, R['deepar']['q10'][:, i].ravel(), R['deepar']['q90'][:, i].ravel(), color=st.IDAred, alpha=0.35,
                        lw=0, label='80% interval')
    axs[1].plot(xt, R['deepar']['q50'][:, i].ravel(), color=st.IDAred, lw=1.2, label='Median')
    axs[1].plot(xt, Y[:, i].ravel(), color=st.MainBlue, lw=1.2, label='Observed')
    axs[1].set_ylabel(f'Load of {df.columns[i]} (kW)')
    axs[1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b\n%Y'))
    axs[1].xaxis.set_major_locator(matplotlib.dates.DayLocator(interval=2))
    st.fig_legend_bottom(fig, ncol=5, y=0.02)
    plt.tight_layout()
    save('aits_ch6_elec_calib', save_it)
    out['example'] = df.columns[i]
    return out


# =============================================================================
# 14. M5: DeepAR AGAINST THE GLOBAL LIGHTGBM OF CHAPTER 3
# =============================================================================
def fig_m5(save_it=True):
    sales, cal, prices = g3.m5_data()
    Y, cal, price = g3.m5_long(sales, cal, prices)
    n = Y.shape[0]
    LT = g3.M5_TRAIN_END
    test = Y[:, LT:LT + 28]
    R = nets('ch6_m5', 'm5')
    Lg = _npz6('ch6_m5_lgb', lambda: dict(zip(('mu', 'ma'), g4.m5_means(Y, cal, price, LT))))
    mu, ma = Lg['mu'], Lg['ma']                                  # global LightGBM (Tweedie, Chapter 3) and the 28-day mean
    rev = np.nansum(Y[:, LT - 28:LT] * np.nan_to_num(price[:, LT - 28:LT]), axis=1)
    w = rev / rev.sum()
    r = g4.nb_dispersion(Y, LT)
    P = {'Seasonal naive (7)': np.tile(Y[:, LT - 7:LT], 4), 'Moving average (28 days)': ma,
         'Global LightGBM (Tweedie)': mu, 'DeepAR (negative binomial)': R['mean']}
    sc = {k: g3.rmsse_m5(Y, v, LT) for k, v in P.items()}
    wr = {k: float(np.sum(w * sc[k])) for k in P}
    tot = {k: float(np.sqrt(np.mean((test.sum(0) - v.sum(0)) ** 2) / np.mean(np.diff(Y[:, :LT].sum(0)) ** 2))) for k, v in P.items()}
    Q = {'Empirical quantiles, last 28 days': np.repeat(np.quantile(Y[:, LT - 28:LT], M5_LEVELS, axis=1).T[:, None, :], 28, 1),
         'Negative binomial around the 28-day mean': g4.count_quantiles(ma, r, M5_LEVELS),
         'Negative binomial around LightGBM': g4.count_quantiles(mu, r, M5_LEVELS),
         'DeepAR (negative binomial)': R['Q']}
    S = {k: g4.spl_m5(Y, v, LT) for k, v in Q.items()}
    wspl = {k: float(np.sum(w[:, None] * S[k]) / len(M5_LEVELS)) for k in Q}
    by_level = {k: (w[:, None] * S[k]).sum(0).tolist() for k in Q}
    cover = {k: float(np.mean((test >= v[..., 1]) & (test <= v[..., 7]))) for k, v in Q.items()}
    # paired comparison across the 823 products: RMSSE and mean SPL of DeepAR minus the LightGBM-based forecast
    d1 = sc['DeepAR (negative binomial)'] - sc['Global LightGBM (Tweedie)']
    d2 = S['DeepAR (negative binomial)'].mean(1) - S['Negative binomial around LightGBM'].mean(1)
    rng = np.random.default_rng(SEED)
    bi = rng.integers(0, n, (2000, n))

    def boot(d):
        b = (w[bi] * d[bi]).sum(1) / w[bi].sum(1)
        return [float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))]
    pair = {'rmsse': {'mean': float(d1.mean()), 't': float(d1.mean() / (d1.std(ddof=1) / np.sqrt(n))),
                      'share_better': float(np.mean(d1 < 0)), 'wdiff': float(np.sum(w * d1)), 'ci': boot(d1)},
            'spl': {'mean': float(d2.mean()), 't': float(d2.mean() / (d2.std(ddof=1) / np.sqrt(n))),
                    'share_better': float(np.mean(d2 < 0)), 'wdiff': float(np.sum(w * d2)), 'ci': boot(d2)}}
    # chart 1: WRMSSE of the point forecasts and WSPL of the quantile forecasts
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    for ax, vals, lab, cols in [(axs[0], wr, 'WRMSSE, 823 products (revenue weights)', [st.Amber, st.Teal, st.MainBlue, st.IDAred]),
                                (axs[1], wspl, 'WSPL, nine quantile levels', [st.Amber, st.Teal, st.MainBlue, st.IDAred])]:
        names = list(vals)
        yy = np.arange(len(names))[::-1]
        v = [vals[k] for k in names]
        ax.barh(yy, v, color=cols)
        for yi, vi in zip(yy, v):
            ax.text(vi + 0.01 * max(v), yi, f'{vi:.3f}', va='center', fontsize=9.5)
        ax.set_xlim(0, 1.2 * max(v))
        ax.set_yticks(yy)
        ax.set_yticklabels([s.replace(' around ', '\naround ').replace(', last', ',\nlast').replace(' (negative', '\n(negative')
                            .replace(' (Tweedie', '\n(Tweedie').replace(' (28', '\n(28') for s in names], fontsize=9)
        ax.set_xlabel(lab)
    plt.tight_layout()
    save('aits_ch6_m5_scores', save_it)
    # chart 2: randomised PIT of DeepAR and of the negative binomial law around LightGBM (Chapter 4)
    rng = np.random.default_rng(SEED)
    m_ = np.maximum(mu, 1e-6)
    RR = np.broadcast_to(r[:, None], m_.shape)
    pp = np.where(np.isinf(RR), 1 - 1e-9, RR / (RR + m_))
    RR = np.where(np.isinf(RR), 1e9, RR)
    Fy, Fy1 = stats.nbinom.cdf(test, RR, pp), stats.nbinom.cdf(test - 1, RR, pp)
    u_l = Fy1 + rng.random(test.shape) * (Fy - Fy1)
    pits = {'Negative binomial around LightGBM': np.histogram(u_l, bins=10, range=(0, 1))[0] / u_l.size * 10,
            'DeepAR (negative binomial)': np.histogram(R['pit'], bins=10, range=(0, 1))[0] / R['pit'].size * 10}
    fig, axs = plt.subplots(1, 2, figsize=(10, 2.9), sharey=True)
    for ax, (k, h), c in zip(axs, pits.items(), [st.MainBlue, st.IDAred]):
        ax.bar(np.arange(10) * 0.1 + 0.05, h, width=0.1, color=c)
        ax.axhline(1.0, color=st.DarkText, ls='--', lw=1)
        ax.set_title(k, fontsize=10)
        ax.set_xlabel('Randomised PIT')
    axs[0].set_ylabel('Density')
    plt.tight_layout()
    save('aits_ch6_m5_pit', save_it)
    vol = Y[:, LT - 364:LT].mean(1)
    o = np.argsort(vol)
    half = n // 2
    return {'n_items': int(n), 'wrmsse': wr, 'total_rmsse': tot, 'wspl': wspl, 'by_level': by_level, 'cover95': cover,
            'pit': {k: v.tolist() for k, v in pits.items()}, 'pair': pair,
            'mrmsse': {k: float(np.mean(v)) for k, v in sc.items()},
            'rmsse_slow': {k: float(np.mean(v[o[:half]])) for k, v in sc.items()},
            'rmsse_fast': {k: float(np.mean(v[o[half:]])) for k, v in sc.items()},
            'epochs': int(len(R['hist'])), 'secs': float(R['secs']), 'npar': int(R['npar']),
            'first_test': str(cal['date'][LT]), 'last_test': str(cal['date'][LT + 27])}


# =============================================================================
# 15. WORKED NUMBERS
# =============================================================================
def worked():
    """Small numbers used in worked examples: parameter counts and the scale of DeepAR."""
    p = 15                                                 # inputs per step of the load networks: the load and 14 covariates
    n = NET['hidden']
    df, cal, y, org = load_setup()
    end = org[0] + 1 - ISSUE_GAP
    zc = y[end - NET['L']:end]
    tr, val = split_windows(end, 24 * TRAIN_DAYS, NET['L'], NET['val_days'])
    return {'p': p, 'n': n, 'rnn': n * (n + p) + n, 'lstm': 4 * (n * (n + p) + n), 'gru': 3 * (n * (n + p) + n),
            'head': (n + 24 * 14) * n + n + n * 24 + 24, 'nu_load': float(1 + zc.mean()),
            'n_train': int(len(tr)), 'n_val': int(len(val)), 'mean_first': float(zc.mean() * 1000),
            'sigmoid': {'f': float(1 / (1 + np.exp(-2.0))), 'f168': float((1 / (1 + np.exp(-2.0))) ** 168),
                        'f5': float(1 / (1 + np.exp(-5.0))), 'f5_168': float((1 / (1 + np.exp(-5.0))) ** 168)}}


# =============================================================================
# 16. MAIN
# =============================================================================
STEPS = [('load', fig_load), ('week', fig_week), ('seeds', fig_seeds), ('deepar', fig_deepar), ('bptt', fig_bptt),
         ('context', fig_context), ('tcn', fig_tcn), ('adding', fig_adding), ('elec', fig_elec), ('m5', fig_m5)]

if __name__ == '__main__':
    st.apply()
    only = sys.argv[1:]
    path = os.path.join(HERE, 'ch6_numbers.json')
    N = json.load(open(path)) if os.path.exists(path) else {}
    for k, f in STEPS:
        if only and k not in only:
            continue
        print('==', k, flush=True)
        N[k] = f()
    N['worked'] = worked()
    with open(path, 'w') as fh:
        json.dump(N, fh, indent=1, default=float)
    print('saved', path)
