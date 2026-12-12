"""
ch8_nets.py -- the trained attention models of Chapter 8 (AITS): PatchTST, iTransformer, Autoformer and TFT
==========================================================================================================
Every task caches its result in Quantlets/Ch_08/cache (one file per task); generate_all_charts.py only reads the caches.
  * ett <data> <model> <H> [L]  -- long-horizon benchmark on ETTh1 / ETTm2 with the protocol of Chapter 7 (first 14,400 /
        57,600 rows, 12/4/4 months, standardised with the training mean and standard deviation, every rolling window of
        the test split, MSE and MAE over the 7 channels), with the hyper-parameters of the authors' scripts:
        patchtst   -- Nie et al. (2023): L = 336, P = 16, S = 8, 3 layers; ETTh1 d = 16, 4 heads, d_ff = 128, dropout
                      0.3, learning rate 1e-4 (constant 3 epochs, then x 0.9 per epoch), 100 epochs, best validation
                      epoch; ETTm2 d = 128, 16 heads, d_ff = 256, dropout 0.2, one-cycle learning rate (peak 1e-4,
                      40% warm-up), 100 epochs, patience 20; batch 128, MSE, seed 2021;
        itrans     -- Liu et al. (2024): L = 96, 2 layers, 8 heads, d = d_ff = 256 (ETTh1) or 128 (ETTm2), dropout 0.1,
                      the 4 time features as tokens, batch 32, learning rate 1e-4 halved every epoch, 10 epochs,
                      patience 3, seed 2023;
        autoformer -- Wu et al. (2021), ETTm2 only: L = 96, label 48, d = 512, 8 heads, 2 encoder and 1 decoder layers,
                      d_ff = 2048, moving average 25, c = 1, dropout 0.05, 5 time features, batch 32, learning rate
                      1e-4 halved every epoch, 10 epochs, patience 3, seed 2021.
        Optional L: the look-back study (ETTh1, H = 96).
  * abl <variant>               -- the patching / channel-independence ablation of PatchTST (design of Table 7 of
        Nie et al. 2023) on ETTh1, H = 96, L = 336: nopatch (CI, tokens = time steps), mix (patches, channel mixing),
        none (neither).
  * tft elec                    -- Lim et al. (2021) on the UCI electricity data: 370 customers, hourly, 1 January to 7
        September 2014, encoder 168 h, decoder 24 h, train before 8 August, validation 8-31 August, test 1-7
        September 2014 (every sliding window); d = 160, 4 heads, dropout 0.1, learning rate 1e-3, batch 64, gradient
        norm 0.01, 450,000 / 50,000 sampled windows, patience 5.
  * tft epf <year>              -- TFT on the day-ahead prices of France and Belgium (EPF benchmark of Lago et al. 2021)
        with the French generation and load forecasts as known inputs; one fit per test year (2015, 2016) on the data
        before it (last 91 days for validation); forecasts of the 24 hours of every day of the year.
  * all                         -- every task whose cache is missing, in the order of tasks().
Run:  OMP_NUM_THREADS=3 nice -n 15 python3 Quantlets/Ch_08/ch8_nets.py all     (AITS_DEVICE=mps by default)
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import math
import os
import sys
import time

os.environ.setdefault('OMP_NUM_THREADS', '3')
import numpy as np                                                  # noqa: E402
import pandas as pd                                                 # noqa: E402
import torch                                                        # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_07'))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import attn_nets as an                                              # noqa: E402
from ch7_nets import ett_data, ett_starts                           # noqa: E402  (the protocol of Chapter 7)

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(HERE, 'cache')
DEV = os.environ.get('AITS_DEVICE', 'cuda' if torch.cuda.is_available() else
                     'mps' if torch.backends.mps.is_available() else 'cpu')
torch.set_num_threads(int(os.environ.get('OMP_NUM_THREADS', '3')))

# --- ETT: row boundaries of 12/4/4 months (30-day months), as in Chapter 7 --------------------------------------------
ROWS = {'ETTh1': ('rows', 8640, 11520, 14400), 'ETTm2': ('rows', 34560, 46080, 57600)}
ETT_H = [96, 192, 336, 720]
EXAMPLE = 'OT'
PATCH = {'ETTh1': dict(L=336, P=16, S=8, layers=3, d=16, heads=4, d_ff=128, dropout=0.3, batch=128, lr=1e-4,
                       epochs=100, patience=100, lradj='type3', seed=2021),
         'ETTm2': dict(L=336, P=16, S=8, layers=3, d=128, heads=16, d_ff=256, dropout=0.2, batch=128, lr=1e-4,
                       epochs=20, patience=20, lradj='TST', pct=0.4, seed=2021)}
# laptop budget: the one-cycle schedule of ETTm2 is compressed from 100 to 20 epochs (same shape, 40% warm-up)
ITRANS = {'ETTh1': dict(L=96, d=256, d_ff=256, heads=8, layers=2, dropout=0.1, batch=32, lr=1e-4, epochs=10,
                        patience=3, lradj='type1', seed=2023),
          'ETTm2': dict(L=96, d=128, d_ff=128, heads=8, layers=2, dropout=0.1, batch=32, lr=1e-4, epochs=10,
                        patience=3, lradj='type1', seed=2023)}
AUTO = {'ETTm2': dict(L=96, label=48, d=512, heads=8, e_layers=2, d_layers=1, d_ff=2048, k=25, factor=1,
                      dropout=0.05, batch=32, lr=1e-4, epochs=10, patience=3, lradj='type1', seed=2021)}
LOOKBACK = {'patchtst': [96, 192, 720], 'itrans': [192, 336, 720]}     # plus the default L of each model
ABL = {'nopatch': dict(patch=False, ci=True), 'mix': dict(patch=True, ci=False), 'none': dict(patch=False, ci=False)}

# --- TFT (Lim et al. 2021; the electricity settings of the authors' code) --------------------------------------------
# laptop budget: at most 8 epochs of the 450,000 sampled windows on the electricity data (the authors' code: 100,
# with patience 5) and 20 epochs per fit on the prices; early stopping with patience 5 as in the code
TFT = dict(d=160, heads=4, dropout=0.1, lr=1e-3, batch=64, clip=0.01, T_enc=168, T_dec=24, patience=5,
           min_delta=1e-4, quantiles=(0.1, 0.5, 0.9))
ELEC = dict(epochs=8, n_train=450000, n_valid=50000, origin='2011-01-01', valid_day=1315, test_day=1339, seed=42)
EPF = dict(epochs=20, val_days=91, years=(2015, 2016), seed=42)


def cpath(name):
    os.makedirs(CACHE, exist_ok=True)
    return os.path.join(CACHE, name + '.npz')


def save(name, **arrs):
    tmp = cpath(name)[:-4] + '.tmp.npz'
    np.savez_compressed(tmp, **{k: np.asarray(v) for k, v in arrs.items()})
    os.replace(tmp, cpath(name))


def seed_all(s):
    torch.manual_seed(s)
    np.random.seed(s)


def sync():
    if DEV == 'mps':
        torch.mps.synchronize()
    elif DEV == 'cuda':
        torch.cuda.synchronize()


def state_of(net):
    return {k: v.detach().to('cpu').clone() for k, v in net.state_dict().items()}


# =============================================================================
# 1. ETT
# =============================================================================
def time_marks(dates, freq):
    """timeF features of the authors' data loaders, each in [-0.5, 0.5]: (minute,) hour, day of week, day of month,
    day of year."""
    d = pd.DatetimeIndex(dates)
    f = [d.hour / 23.0 - 0.5, d.dayofweek / 6.0 - 0.5, (d.day - 1) / 30.0 - 0.5, (d.dayofyear - 1) / 365.0 - 0.5]
    if freq == 't':
        f = [d.minute / 59.0 - 0.5] + f
    return np.column_stack(f).astype(np.float32)


class MWindows:
    """Multivariate windows on the device: x = Z[:, s-L:s] (B, C, L), y = Z[:, s:s+H] (B, C, H), marks of the
    input (B, L, m) and of the decoder span (label + H)."""

    def __init__(self, D, L, H, freq=None, label=0):
        self.Z = torch.tensor(D['Z'], device=DEV)
        self.L, self.H, self.label = L, H, label
        self.M = torch.tensor(time_marks(D['dates'], freq), device=DEV) if freq else None
        self.ai, self.ao = torch.arange(-L, 0, device=DEV), torch.arange(0, H, device=DEV)
        self.ad = torch.arange(-label, H, device=DEV)

    def get(self, s):
        s = torch.as_tensor(s, device=DEV)[:, None]
        x = self.Z[:, s + self.ai].permute(1, 0, 2)
        y = self.Z[:, s + self.ao].permute(1, 0, 2)
        if self.M is None:
            return x, y, None, None
        return x, y, self.M[s + self.ai], self.M[s + self.ad]


def build(model, D, L, H, hp, variant=None):
    C = D['Z'].shape[0]
    if model == 'patchtst':
        kw = ABL[variant] if variant else {}
        return an.PatchTST(C, L, H, hp['P'], hp['S'], hp['layers'], hp['d'], hp['heads'], hp['d_ff'],
                           hp['dropout'], 0.0, **kw)
    if model == 'itrans':
        return an.ITransformer(C, L, H, hp['d'], hp['heads'], hp['layers'], hp['d_ff'], hp['dropout'])
    return an.Autoformer(C, L, H, 5, hp['label'], hp['d'], hp['heads'], hp['e_layers'], hp['d_layers'], hp['d_ff'],
                         hp['k'], hp['factor'], hp['dropout'])


def fwd(net, model, b, attn=False):
    x, y, mi, md = b
    if model == 'patchtst':
        return net(x, attn=attn) if attn else net(x)
    if model == 'itrans':
        return net(x, mi, attn=attn) if attn else net(x, mi)
    return net(x, mi, md)


def evaluate(net, model, W, starts, batch=256, keep=None):
    """MSE and MAE over channels, steps and windows; the MSE by forecast step and by channel; the forecast of the
    window `keep` (start index)."""
    net.eval()
    se_h = torch.zeros(W.H, device=DEV)
    se_c = torch.zeros(W.Z.shape[0], device=DEV)
    ae, n, ex, se_w, ae_w = 0.0, 0, None, [], []
    with torch.no_grad():
        for i in range(0, len(starts), batch):
            s = starts[i:i + batch]
            b = W.get(s)
            f = fwd(net, model, b)
            e = f - b[1]
            se_h += (e ** 2).sum((0, 1))
            se_c += (e ** 2).sum((0, 2))
            se_w.append((e ** 2).mean((1, 2)).cpu().numpy())
            ae_w.append(e.abs().mean((1, 2)).cpu().numpy())
            ae += float(e.abs().sum())
            n += e.numel()
            if keep is not None and s[0] <= keep <= s[-1]:
                ex = f[keep - s[0]].cpu().numpy()
    net.train()
    nw = len(starts)
    C = W.Z.shape[0]
    return dict(mse=float(se_h.sum()) / n, mae=ae / n, mse_h=(se_h / (nw * C)).cpu().numpy(),
                mse_c=(se_c / (nw * W.H)).cpu().numpy(), ex=ex, se_w=np.concatenate(se_w).astype(np.float32),
                ae_w=np.concatenate(ae_w).astype(np.float32))


def lr_at(hp, epoch):
    """Learning rate of epoch `epoch` (1, 2, ...) for the epoch-level schedules of the authors' code."""
    if hp['lradj'] == 'type1':
        return hp['lr'] * 0.5 ** (epoch - 1)
    if hp['lradj'] == 'type3':
        return hp['lr'] if epoch < 3 else hp['lr'] * 0.9 ** (epoch - 3)
    return hp['lr']


def run_ett(name, model, H, L=None, variant=None):
    hp = dict({'patchtst': PATCH, 'itrans': ITRANS, 'autoformer': AUTO}[model][name])
    L = L or hp['L']
    D = ett_data(name, ROWS[name])
    freq = {'patchtst': None, 'itrans': 'h', 'autoformer': 't'}[model]
    W = MWindows(D, L, H, freq, hp.get('label', 0))
    tr, va, te = (ett_starts(D, p, L, H) for p in ('train', 'val', 'test'))
    keep = int(te[len(te) // 2])
    seed_all(hp['seed'])
    net = build(model, D, L, H, hp, variant).to(DEV)
    opt = torch.optim.Adam(net.parameters(), lr=hp['lr'])
    steps = len(tr) // hp['batch']                                      # drop_last = True
    sched = None
    if hp['lradj'] == 'TST':
        sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=hp['lr'], steps_per_epoch=steps,
                                                    epochs=hp['epochs'], pct_start=hp['pct'])
    rng = np.random.default_rng(hp['seed'])
    best, state, wait, hist, t0 = np.inf, None, 0, [], time.time()
    for ep in range(1, hp['epochs'] + 1):
        perm = rng.permutation(tr)
        tl = 0.0
        for i in range(steps):
            b = W.get(perm[i * hp['batch']:(i + 1) * hp['batch']])
            lo = ((fwd(net, model, b) - b[1]) ** 2).mean()
            opt.zero_grad()
            lo.backward()
            opt.step()
            if sched is not None:
                sched.step()
            tl += float(lo) if i % 50 == 0 else 0.0
        v = evaluate(net, model, W, va)['mse']
        hist.append(v)
        if v < best:
            best, state, wait, best_ep = v, state_of(net), 0, ep
        else:
            wait += 1
            if wait >= hp['patience']:
                break
        if sched is None:
            for g in opt.param_groups:
                g['lr'] = lr_at(hp, ep + 1)
        if ep % 10 == 0 or model != 'patchtst':
            print(f'      {name} {model} H={H} L={L} {variant or ""} epoch {ep}: val MSE {v:.4f} '
                  f'({time.time() - t0:.0f} s)', flush=True)
    sync()
    secs = time.time() - t0
    net.load_state_dict(state)
    r = evaluate(net, model, W, te, keep=keep)
    out = dict(test_mse=r['mse'], test_mae=r['mae'], mse_h=r['mse_h'], mse_c=r['mse_c'], ex=r['ex'], ex_start=keep,
               se_w=r['se_w'], ae_w=r['ae_w'], test_first=int(te[0]),
               val_mse=best, hist=np.array(hist), best_epoch=best_ep, epochs=len(hist), secs=secs,
               npar=an.n_params(net), L=L, H=H, steps_per_epoch=steps)
    if model in ('patchtst', 'itrans'):                              # attention of the last layer on the example window
        net.eval()
        with torch.no_grad():
            _, a = fwd(net, model, W.get([keep]), attn=True)
            out['attn'] = a.cpu().numpy()[:D['Z'].shape[0]] if model == 'patchtst' else a.cpu().numpy()[0]
            if model == 'patchtst':                                   # mean attention over 512 test windows, OT channel
                ss = te[np.linspace(0, len(te) - 1, 512).astype(int)]
                acc = 0
                for i in range(0, len(ss), 128):
                    _, a = fwd(net, model, W.get(ss[i:i + 128]), attn=True)
                    C = D['Z'].shape[0]
                    if a.shape[0] == len(ss[i:i + 128]) * C:
                        a = a.view(-1, C, *a.shape[1:])[:, D['cols'].index(EXAMPLE)]
                    acc = acc + a.mean(1).sum(0)
                out['attn_mean'] = (acc / len(ss)).cpu().numpy()
    print(f'   {name} {model} H={H} L={L} {variant or ""}: test MSE {r["mse"]:.4f} MAE {r["mae"]:.4f}, '
          f'{len(hist)} epochs (best {best_ep}), {secs:.0f} s', flush=True)
    return out


# =============================================================================
# 2. TFT ON THE UCI ELECTRICITY DATA (Lim et al. 2021)
# =============================================================================
def elec_frame():
    """Long table of the TFT electricity experiment: each customer from its first to its last non-zero hour of 2014
    (zeros inside kept), hours and days counted from 1 January 2011 00:00."""
    p = os.path.join(ROOT, 'data', 'electricity', 'uci_electricity_hourly_2014.csv.gz')
    df = pd.read_csv(p, index_col='time', parse_dates=True)
    t0 = pd.Timestamp(ELEC['origin'])
    rows = []
    for j, c in enumerate(df.columns):
        v = df[c].values.astype(np.float64)
        nz = np.nonzero(v)[0]
        if len(nz) == 0:
            continue
        idx = df.index[nz[0]:nz[-1] + 1]
        hrs = ((idx - t0) / pd.Timedelta(hours=1)).values.astype(np.float64)
        rows.append(pd.DataFrame({'id': j, 'y': v[nz[0]:nz[-1] + 1], 'hour': idx.hour.values.astype(float),
                                  'dow': idx.dayofweek.values.astype(float), 'hfs': hrs,
                                  'dfs': ((idx - t0).days).values, 'time': idx}))
    return pd.concat(rows, ignore_index=True), list(df.columns)


def elec_setup():
    """Per entity: target and known inputs scaled with the mean and standard deviation of its training part (the
    per-entity z-scores of the authors' electricity formatter)."""
    fr, names = elec_frame()
    vb, tb = ELEC['valid_day'], ELEC['test_day']
    tr = fr[fr.dfs < vb]
    sc = {}
    for i, g in tr.groupby('id'):
        m = g[['y', 'hour', 'dow', 'hfs']].mean().values
        s = g[['y', 'hour', 'dow', 'hfs']].std(ddof=0).values
        s[s == 0] = 1.0
        sc[i] = (m, s)
    ser = {}
    for i, g in fr.groupby('id'):
        if i not in sc:
            continue
        m, s = sc[i]
        X = (g[['y', 'hour', 'dow', 'hfs']].values - m) / s
        ser[i] = dict(X=X.astype(np.float32), dfs=g.dfs.values, time=g.time.values, y=g.y.values)
    return ser, sc, names


def locations(ser, lo_day, hi_day, T):
    """(id, start) of every window of T hours lying inside [lo_day, hi_day) of each entity."""
    loc = []
    for i, s in ser.items():
        ok = np.nonzero((s['dfs'] >= lo_day) & (s['dfs'] < hi_day))[0]
        if len(ok) >= T:
            a, b = ok[0], ok[-1] + 1
            loc += [(i, k) for k in range(a, b - T + 1)]
    return np.array(loc)


class TFTBatcher:
    """Windows of T_enc + T_dec steps from per-entity arrays X (time, [target, known...]) on the device."""

    def __init__(self, ser, T, n_known, statics):
        self.ids = sorted(ser)
        self.pos = {i: k for k, i in enumerate(self.ids)}
        lens = [len(ser[i]['X']) for i in self.ids]
        self.off = np.r_[0, np.cumsum(lens)[:-1]]
        self.X = torch.tensor(np.concatenate([ser[i]['X'] for i in self.ids]), device=DEV)
        self.T, self.nk = T, n_known
        self.st = torch.tensor(np.array([statics[i] for i in self.ids]), device=DEV)
        self.ar = torch.arange(T, device=DEV)

    def get(self, loc):
        p = np.array([self.pos[i] for i in loc[:, 0]])
        g = torch.tensor(self.off[p] + loc[:, 1], device=DEV)[:, None] + self.ar
        w = self.X[g]                                                   # (B, T, 1 + n_known)
        return self.st[torch.tensor(p, device=DEV)], w[:, :TFT['T_enc'], :1], w[..., 1:], w[:, TFT['T_enc']:, 0]


def tft_fit(Btr, loc_tr, Bva, loc_va, cards, n_known, epochs, seed, log):
    seed_all(seed)
    net = an.TFT(cards, 1, n_known, TFT['T_enc'], TFT['T_dec'], TFT['d'], TFT['heads'], TFT['dropout'],
                 TFT['quantiles']).to(DEV)
    opt = torch.optim.Adam(net.parameters(), lr=TFT['lr'], eps=1e-7, foreach=True)
    rng = np.random.default_rng(seed)
    best, state, wait, hist, t0 = np.inf, None, 0, [], time.time()
    bs = TFT['batch']
    for ep in range(1, epochs + 1):
        perm = rng.permutation(len(loc_tr))
        for i in range(0, len(perm), bs):
            s, xo, xk, y = Btr.get(loc_tr[perm[i:i + bs]])
            lo = an.quantile_loss(y, net(s, xo, xk), TFT['quantiles'])
            opt.zero_grad()
            lo.backward()
            an.clip_per_tensor(net, TFT['clip'])
            opt.step()
        net.eval()
        tot, n = 0.0, 0
        with torch.no_grad():
            for i in range(0, len(loc_va), 1024):
                s, xo, xk, y = Bva.get(loc_va[i:i + 1024])
                tot += float(an.quantile_loss(y, net(s, xo, xk), TFT['quantiles'])) * len(y)
                n += len(y)
        net.train()
        v = tot / n
        hist.append(v)
        print(f'      {log} epoch {ep}: validation loss {v:.4f} ({time.time() - t0:.0f} s)', flush=True)
        if v < best - TFT['min_delta']:
            best, state, wait = v, state_of(net), 0
        else:
            wait += 1
            if wait >= TFT['patience']:
                break
    sync()
    net.load_state_dict(state)
    net.eval()
    return net, np.array(hist), time.time() - t0


def tft_predict(net, B, loc, batch=512):
    Q, WH, WF, AT = [], 0, 0, 0
    with torch.no_grad():
        for i in range(0, len(loc), batch):
            s, xo, xk, _ = B.get(loc[i:i + batch])
            q, it = net(s, xo, xk, interp=True)
            Q.append(q.cpu().numpy())
            WH = WH + it['w_h'].sum((0, 1))
            WF = WF + it['w_f'].sum((0, 1))
            AT = AT + it['att'].sum(0)
    n = len(loc)
    return np.concatenate(Q), dict(w_h=(WH / (n * TFT['T_enc'])).cpu().numpy(),
                                   w_f=(WF / (n * TFT['T_dec'])).cpu().numpy(), att=(AT / n).cpu().numpy())


def run_tft_elec(epochs=None):
    ser, sc, names = elec_setup()
    T = TFT['T_enc'] + TFT['T_dec']
    vb, tb = ELEC['valid_day'], ELEC['test_day']
    rng = np.random.default_rng(ELEC['seed'])
    loc_tr = locations(ser, -10 ** 9, vb, T)
    loc_va = locations(ser, vb - 7, tb, T)
    loc_te = locations(ser, tb - 7, 10 ** 9, T)
    loc_tr = loc_tr[rng.choice(len(loc_tr), min(ELEC['n_train'], len(loc_tr)), replace=False)]
    loc_va = loc_va[rng.choice(len(loc_va), min(ELEC['n_valid'], len(loc_va)), replace=False)]
    statics = {i: [k] for k, i in enumerate(sorted(ser))}
    B = TFTBatcher(ser, T, 3, statics)
    net, hist, secs = tft_fit(B, loc_tr, B, loc_va, [len(ser)], 3, epochs or ELEC['epochs'], ELEC['seed'],
                              'tft electricity')
    Q, it = tft_predict(net, B, loc_te)
    # back to kW with the per-entity target moments; targets of the decoder steps
    ids = loc_te[:, 0]
    mu = np.array([sc[i][0][0] for i in ids])[:, None, None]
    sd = np.array([sc[i][1][0] for i in ids])[:, None, None]
    Qk = Q * sd + mu
    Y = np.stack([ser[i]['y'][k + TFT['T_enc']:k + T] for i, k in loc_te])
    t_first = np.array([ser[i]['time'][k + TFT['T_enc']] for i, k in loc_te]).astype('datetime64[h]').astype(np.int64)
    return dict(Q=Qk.astype(np.float32), Y=Y.astype(np.float32), ids=ids, t_first=t_first, hist=hist, secs=secs,
                npar=an.n_params(net), n_train=len(loc_tr), n_valid=len(loc_va), n_test=len(loc_te),
                w_h=it['w_h'], w_f=it['w_f'], att=it['att'], w_s=np.ones(1))


# =============================================================================
# 3. TFT ON THE DAY-AHEAD PRICES OF FRANCE AND BELGIUM (EPF benchmark, Lago et al. 2021)
# =============================================================================
def epf_frame():
    """Hourly frame: prices of France and Belgium (EUR/MWh), French generation forecast c and load forecast e (MW),
    French public holidays; 9 January 2011 to 31 December 2016."""
    d = os.path.join(ROOT, 'data', 'electricity', 'epf_lago')
    fr = pd.read_csv(os.path.join(d, 'FR.csv'), parse_dates=[0], index_col=0)
    be = pd.read_csv(os.path.join(d, 'BE.csv'), parse_dates=[0], index_col=0)
    df = pd.DataFrame({'FR': fr.iloc[:, 0].values, 'BE': be.iloc[:, 0].values, 'c': fr.iloc[:, 1].values,
                       'e': fr.iloc[:, 2].values}, index=fr.index)
    import holidays
    hol = holidays.France(years=range(2011, 2017))
    df['hol'] = np.array([x in hol for x in df.index.date], float)
    df['hour'] = df.index.hour.astype(float)
    df['dow'] = df.index.dayofweek.astype(float)
    return df


EPF_KNOWN = ['c', 'e', 'hour', 'dow', 'hol']
EPF_MARKETS = ['FR', 'BE']


def run_tft_epf(year, epochs=None):
    df = epf_frame()
    T = TFT['T_enc'] + TFT['T_dec']
    start = pd.Timestamp(f'{year}-01-01')
    vstart = start - pd.Timedelta(days=EPF['val_days'])
    n_te = int(np.searchsorted(df.index, pd.Timestamp(f'{year + 1}-01-01')))
    i_v = int(np.searchsorted(df.index, vstart))
    i_t = int(np.searchsorted(df.index, start))
    ser, sc = {}, {}
    for k, m in enumerate(EPF_MARKETS):
        A = df[[m] + EPF_KNOWN].values[:n_te].astype(np.float64)
        mu, sd = A[:i_v].mean(0), A[:i_v].std(0)
        sd[sd == 0] = 1.0
        sc[k] = (mu, sd)
        ser[k] = dict(X=((A - mu) / sd).astype(np.float32), y=A[:, 0])
    loc_tr = np.array([(k, s) for k in ser for s in range(0, i_v - T + 1)])
    loc_va = np.array([(k, s) for k in ser for s in range(i_v - TFT['T_enc'], i_t - T + 1)])
    days = pd.date_range(start, f'{year}-12-31', freq='D')
    loc_te = np.array([(k, i_t + 24 * j - TFT['T_enc']) for j in range(len(days)) for k in ser])
    B = TFTBatcher(ser, T, len(EPF_KNOWN), {k: [k] for k in ser})
    net, hist, secs = tft_fit(B, loc_tr, B, loc_va, [len(ser)], len(EPF_KNOWN), epochs or EPF['epochs'],
                              EPF['seed'] + year, f'tft epf {year}')
    Q, it = tft_predict(net, B, loc_te)
    mk = loc_te[:, 0]
    mu = np.array([sc[k][0][0] for k in mk])[:, None, None]
    sd = np.array([sc[k][1][0] for k in mk])[:, None, None]
    Qp = (Q * sd + mu).reshape(len(days), len(ser), TFT['T_dec'], -1)
    return dict(Q=Qp.astype(np.float32), days=np.array([str(d.date()) for d in days]), hist=hist, secs=secs,
                npar=an.n_params(net), n_train=len(loc_tr), n_valid=len(loc_va), known=np.array(EPF_KNOWN),
                w_h=it['w_h'], w_f=it['w_f'], att=it['att'])


# =============================================================================
# 4. MAIN
# =============================================================================
def tasks():
    t = [('ett', 'ETTh1', 'patchtst', h) for h in ETT_H]
    t += [('ett', d, 'itrans', h) for d in ('ETTh1', 'ETTm2') for h in ETT_H]
    t += [('tft', 'epf', y) for y in EPF['years']]
    t += [('ett', 'ETTm2', 'patchtst', h) for h in ETT_H]
    t += [('tft', 'elec')]
    t += [('ett', 'ETTh1', m, 96, L) for m in ('patchtst', 'itrans') for L in LOOKBACK[m]]
    t += [('abl', v) for v in ABL]
    t += [('ett', 'ETTm2', 'autoformer', h) for h in ETT_H]
    return t


def key(task):
    if task[0] == 'ett':
        return f'ch8_ett_{task[1]}_{task[2]}_{task[3]}' + (f'_L{task[4]}' if len(task) > 4 else '')
    if task[0] == 'abl':
        return f'ch8_abl_{task[1]}'
    return 'ch8_tft_' + '_'.join(str(x) for x in task[1:])


def run(task):
    if os.path.exists(cpath(key(task))):
        return
    t0 = time.time()
    if task[0] == 'ett':
        r = run_ett(task[1], task[2], int(task[3]), int(task[4]) if len(task) > 4 else None)
    elif task[0] == 'abl':
        r = run_ett('ETTh1', 'patchtst', 96, variant=task[1])
    elif task[1] == 'elec':
        r = run_tft_elec()
    else:
        r = run_tft_epf(int(task[2]))
    save(key(task), **r)
    print(f'done {key(task)} in {time.time() - t0:.0f} s ({time.strftime("%H:%M")})', flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    print(f'device {DEV}, start {time.strftime("%Y-%m-%d %H:%M")}', flush=True)
    if a and a[0] == 'all':                       # 'all' or 'all <model> ...': the tasks of the named models only
        for tk in tasks():
            if len(a) == 1 or (tk[0] == 'ett' and tk[2] in a[1:]) or tk[0] in a[1:]:
                run(tk)
    else:
        run(tuple(a))
    print(f'end {time.strftime("%Y-%m-%d %H:%M")}', flush=True)
