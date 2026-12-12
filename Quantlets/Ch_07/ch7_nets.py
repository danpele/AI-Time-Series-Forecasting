"""
ch7_nets.py -- the trained networks of Chapter 7 (AITS): N-BEATS, N-HiTS and TiDE
=================================================================================
Each task caches its result in Quantlets/Ch_07/cache; generate_all_charts.py only reads the caches.
  * m4 <G|I> <loss> <mult>  -- one member of the N-BEATS ensemble on the 414 hourly series of M4 (Oreshkin et al. 2020,
                               Table 18: L_H = 10, 5,000 batches of 1,024, Adam with learning rate 0.001, loss sMAPE,
                               MAPE or MASE, look-back mult x 48); forecasts of the 48 test hours.
  * ett <data> <model> <H>  -- long-horizon benchmark on ETTm2 / ETTh1, univariate per channel, standardised with the
                               training mean and standard deviation, rolling windows of the test split:
                               nhits  -- Challu et al. (2023), Table A3: L = 5H, 3 stacks of 1 block, 2 layers of 512,
                                         1,000 steps, batch 256, MAE, learning rate 0.001 halved 3 times; kernels,
                                         ratios and seed chosen on the validation MAE over 20 random draws;
                                         splits 60/20/20 of the first 57,600 rows (ETTm2, as in the
                                         benchmark code: 11,520 validation and 11,520 test rows);
                               nbeats -- the same network without pooling and interpolation (kernels and ratios 1),
                                         seed chosen on the validation MAE over 10 draws;
                               tide   -- Das et al. (2023), Table 8: L = 720, batch 512, MSE, cosine decay, RevIN,
                                         time features; splits 70/10/20; 3 seeds.
  * load <model>            -- the Romanian hourly load on the day-ahead protocol of Chapters 3-6 (issue 12:00 of
                               d-1, hours 13-36, 364-day window, refit every 28 days), H = 48 steps from the last
                               observation: nbeats_i, nhits, tide.
  * all                     -- every task whose cache is missing, in the order above.
Run:  nice -n 15 python3 Quantlets/Ch_07/ch7_nets.py all     (AITS_DEVICE=mps by default when available)
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import math
import os
import sys
import time

os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np                                                  # noqa: E402
import pandas as pd                                                 # noqa: E402
import torch                                                        # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import basis_nets as bn                                             # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(HERE, 'cache')
DEV = os.environ.get('AITS_DEVICE', 'cuda' if torch.cuda.is_available() else
                     'mps' if torch.backends.mps.is_available() else 'cpu')
torch.set_num_threads(4)

# --- M4 hourly (Oreshkin et al. 2020, Table 18) ----------------------------------------------------------------------
M4 = dict(H=48, LH=10, steps=5000, batch=1024, lr=1e-3, clip=1.0, every=100)
M4_LOSSES = ['smape', 'mape', 'mase']
M4_MULTS = [2, 3, 4, 5, 6, 7]
M4_EXAMPLES = ['H344', 'H1', 'H100', 'H200']        # H344: the series of Figure 2 of the paper

# --- ETT (Challu et al. 2023, Table A3; Das et al. 2023, Table 8) ----------------------------------------------------
ETT_H = [96, 192, 336, 720]
NHITS = dict(steps=1000, batch=256, lr=1e-3, decays=3, width=512, layers=2, mult=5, trials=20)
NHITS_KERNELS = [(2, 2, 2), (4, 4, 4), (8, 8, 8), (8, 4, 1), (16, 8, 1)]
NHITS_RATIOS = [(168, 24, 1), (24, 12, 1), (180, 60, 1), (40, 20, 1), (64, 8, 1)]
NBEATS_TRIALS = 10
TIDE = {'ETTm2': dict(hidden=512, enc_layers=2, dec_layers=2, dec_out=16, temporal_hidden=128, dropout=0.0,
                      layer_norm=True, lr=2.52e-4, revin=True),
        'ETTh1': dict(hidden=256, enc_layers=2, dec_layers=2, dec_out=8, temporal_hidden=128, dropout=0.3,
                      layer_norm=True, lr=3.82e-5, revin=True)}
# the authors' code (train.py): 100 epochs at most, patience 40 on the validation RMSE, cosine decay over 30 x (number
# of training rows) steps; here at most 40 epochs and patience 10 on ETTm2 (four times more windows per epoch)
TIDE_RUN = dict(L=720, batch=512, epochs={'ETTm2': 40, 'ETTh1': 100}, patience={'ETTm2': 10, 'ETTh1': 40},
                temporal_width=4, seeds=[1, 2, 3])
# fractions of the whole file (N-HiTS, Appendix: 60/20/20 for ETTm2) or the row boundaries of the TiDE code (12/4/4
# months of 30 days: ETTh1 8,640 / 11,520 / 14,400 rows, ETTm2 34,560 / 46,080 / 57,600 rows)
SPLITS = {'nhits': {'ETTm2': ('rows', 34560, 46080, 57600)}, 'nbeats': {'ETTm2': ('rows', 34560, 46080, 57600)},
          'tide': {'ETTm2': ('rows', 34560, 46080, 57600), 'ETTh1': ('rows', 8640, 11520, 14400)}}
ETT_EXAMPLE = 'OT'                                    # channel of the example forecasts (oil temperature)

# --- the Romanian load (protocol of Chapters 3-6) --------------------------------------------------------------------
LOAD = dict(L=168, H=48, batch=256, lr=1e-3, max_steps=3000, every=100, patience=5, val_days=28, clip=1.0)
LOAD_NHITS = dict(kernels=(8, 4, 1), ratios=(24, 12, 1))
LOAD_TIDE = dict(hidden=256, enc_layers=2, dec_layers=2, dec_out=8, temporal_hidden=64, dropout=0.3,
                 layer_norm=True, revin=True, temporal_width=4)
LOAD_MODELS = ['nbeats_i', 'nhits', 'tide']


def cpath(name):
    os.makedirs(CACHE, exist_ok=True)
    return os.path.join(CACHE, name + '.npz')


def save(name, **arrs):
    tmp = cpath(name)[:-4] + '.tmp.npz'
    np.savez_compressed(tmp, **arrs)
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
# 1. M4 HOURLY: ONE MEMBER OF THE N-BEATS ENSEMBLE
# =============================================================================
def m4_data():
    tr = pd.read_csv(os.path.join(ROOT, 'data', 'm4', 'Hourly-train.csv'))
    te = pd.read_csv(os.path.join(ROOT, 'data', 'm4', 'Hourly-test.csv'))
    ids = tr.iloc[:, 0].tolist()
    series = [r[~np.isnan(r)] for r in tr.iloc[:, 1:].values.astype(float)]
    return ids, series, te.iloc[:, 1:].values.astype(float)


def m4_key(kind, loss, mult):
    return f'ch7_m4_{kind}_{loss}_{mult}'


def run_m4(kind, loss, mult):
    """Sampling of Section 3 of the paper: 1,024 series drawn with replacement; for each a cut point among the last
    L_H * H points of its training part; input = the mult * H points before the cut (zero-padded and masked where the
    series is shorter), target = the H points from the cut (masked beyond the end)."""
    H, L = M4['H'], mult * M4['H']
    ids, series, _ = m4_data()
    n, pad = len(series), 7 * H
    lens = np.array([len(s) for s in series])
    W = pad + lens.max() + H
    P, Mk = np.zeros((n, W), np.float32), np.zeros((n, W), np.float32)
    for i, s in enumerate(series):
        P[i, pad:pad + len(s)] = s
        Mk[i, pad:pad + len(s)] = 1
    Pt, Mt = torch.tensor(P, device=DEV), torch.tensor(Mk, device=DEV)
    seed = 1000 * ['G', 'I'].index(kind) + 100 * M4_LOSSES.index(loss) + mult
    seed_all(seed)
    rng = np.random.default_rng(seed)
    net = bn.NBeats(L, H, kind).to(DEV)
    opt = torch.optim.Adam(net.parameters(), lr=M4['lr'])
    lossf = bn.LOSSES[loss]
    ar_in, ar_out = torch.arange(L, device=DEV), torch.arange(H, device=DEV)
    hist, t0 = [], time.time()
    for step in range(M4['steps']):
        b = rng.integers(0, n, M4['batch'])
        cut = rng.integers(np.maximum(1, lens[b] - M4['LH'] * H), lens[b])
        bi = torch.tensor(b, device=DEV)[:, None]
        c = torch.tensor(pad + cut, device=DEV)[:, None]
        ii, oo = c - L + ar_in, c + ar_out
        x, xm, y, ym = Pt[bi, ii], Mt[bi, ii], Pt[bi, oo], Mt[bi, oo]
        f = net(x, xm)
        lo = lossf(x, f, y, ym)
        opt.zero_grad()
        lo.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), M4['clip'])
        opt.step()
        if step % M4['every'] == 0:
            hist.append(lo.item())
    sync()
    secs = time.time() - t0
    net.eval()
    X = torch.tensor(np.stack([s[-L:] for s in series]).astype(np.float32), device=DEV)
    with torch.no_grad():
        Fc, parts = net(X, parts=True)
    Fc = Fc.cpu().numpy()
    out = dict(F=Fc, hist=np.array(hist), secs=np.array(secs), npar=np.array(bn.n_params(net)), L=np.array(L))
    ex = [ids.index(s) for s in M4_EXAMPLES]
    P_ = np.stack([p.cpu().numpy() for p in parts], 1)              # (n, 1 + stacks, H): level, then each stack
    if kind == 'I':
        out['parts'] = P_
    else:
        out['parts_ex'] = P_[ex]
    print(f'   m4 {kind} {loss} {mult}H: {secs:.0f} s, last loss {hist[-1]:.3f}', flush=True)
    return out


# =============================================================================
# 2. ETT: DATA, WINDOWS, TRAINING, ROLLING EVALUATION
# =============================================================================
def ett_data(name, splits):
    df = pd.read_csv(os.path.join(ROOT, 'data', 'ett', name + '.csv'), parse_dates=['date'])
    Y = df.iloc[:, 1:].values.astype(np.float32).T                 # (7 channels, N)
    N = Y.shape[1]
    if splits[0] == 'rows':
        n_tr, n_va, n_te = splits[1], splits[2] - splits[1], splits[3] - splits[2]
        N = splits[3]                                           # rows after the test split are not used
    else:
        n_tr, n_te = int(N * splits[0]), int(N * splits[2])
        n_va = N - n_tr - n_te
    mu, sd = Y[:, :n_tr].mean(1, keepdims=True), Y[:, :n_tr].std(1, keepdims=True)
    Z = (Y - mu) / sd
    d = df['date']
    feats = [d.dt.minute / 59.0, d.dt.hour / 23.0, d.dt.dayofweek / 6.0, (d.dt.day - 1) / 30.0,
             (d.dt.dayofyear - 1) / 364.0, (d.dt.month - 1) / 11.0, (d.dt.isocalendar().week.astype(int) - 1) / 52.0]
    C = np.column_stack([f.values for f in feats]).astype(np.float32) - 0.5
    C = C[:, C.std(0) > 0]                                          # hourly data: no minute feature
    return dict(Z=Z, C=C, n_tr=n_tr, n_va=n_va, n_te=n_te, N=N, cols=list(df.columns[1:]), dates=d.values)


def ett_starts(D, part, L, H):
    """First target index of every rolling window whose target lies in the split (the input may reach back into the
    previous split, as in the benchmark code)."""
    a = {'train': (L, D['n_tr'] - H), 'val': (D['n_tr'], D['n_tr'] + D['n_va'] - H),
         'test': (D['n_tr'] + D['n_va'], D['N'] - H)}[part]
    return np.arange(a[0], a[1] + 1)


class Windows:
    """Windows (channel, start) gathered on the device: x = Z[ch, s-L:s], y = Z[ch, s:s+H], c = C[s-L:s+H]."""

    def __init__(self, D, L, H):
        self.Z, self.C = torch.tensor(D['Z'], device=DEV), torch.tensor(D['C'], device=DEV)
        self.L, self.H = L, H
        self.ai, self.ao = torch.arange(-L, 0, device=DEV), torch.arange(0, H, device=DEV)

    def get(self, ch, s, cov=False):
        ch, s = torch.as_tensor(ch, device=DEV)[:, None], torch.as_tensor(s, device=DEV)[:, None]
        x, y = self.Z[ch, s + self.ai], self.Z[ch, s + self.ao]
        c = self.C[torch.cat([s + self.ai, s + self.ao], 1)] if cov else None
        return x, y, c


def ett_eval(net, Wd, starts, n_ch, cov=False, batch=2048, keep=None):
    """MSE and MAE over all channels and windows; `keep` = (channel, start) of a window whose forecast is returned."""
    se = ae = cnt = 0.0
    ex = None
    net.eval()
    with torch.no_grad():
        for ch in range(n_ch):
            for i in range(0, len(starts), batch):
                s = starts[i:i + batch]
                x, y, c = Wd.get(np.full(len(s), ch), s, cov)
                f = net(x, c) if cov else net(x)
                se += float(((f - y) ** 2).sum())
                ae += float((f - y).abs().sum())
                cnt += y.numel()
                if keep is not None and keep[0] == ch and s[0] <= keep[1] <= s[-1]:
                    ex = f[keep[1] - s[0]].cpu().numpy()
    net.train()
    return se / cnt, ae / cnt, ex


def nhits_trials(model):
    """The random draws of the configuration (fixed generator): kernels, ratios and seed for N-HiTS; seed only for the
    N-BEATS variant."""
    rng = np.random.default_rng(7)
    if model == 'nhits':
        return [(int(rng.integers(5)), int(rng.integers(5)), int(rng.integers(1, 11))) for _ in range(NHITS['trials'])]
    return [(None, None, s) for s in range(1, NBEATS_TRIALS + 1)]


def run_ett_trial(D, model, H, trial):
    ki, ri, seed = trial
    L = NHITS['mult'] * H
    kernels, ratios = (NHITS_KERNELS[ki], NHITS_RATIOS[ri]) if model == 'nhits' else ((1, 1, 1), (1, 1, 1))
    seed_all(seed)
    net = bn.NHits(L, H, kernels, ratios, NHITS['width'], NHITS['layers']).to(DEV)
    opt = torch.optim.Adam(net.parameters(), lr=NHITS['lr'])
    sch = torch.optim.lr_scheduler.StepLR(opt, step_size=NHITS['steps'] // NHITS['decays'], gamma=0.5)
    Wd = Windows(D, L, H)
    tr = ett_starts(D, 'train', L, H)
    n_ch = D['Z'].shape[0]
    rng = np.random.default_rng(seed)
    t0 = time.time()
    for step in range(NHITS['steps']):
        x, y, _ = Wd.get(rng.integers(0, n_ch, NHITS['batch']), rng.choice(tr, NHITS['batch']))
        lo = (net(x) - y).abs().mean()
        opt.zero_grad()
        lo.backward()
        opt.step()
        sch.step()
    sync()
    secs = time.time() - t0
    ex_ch = D['cols'].index(ETT_EXAMPLE)
    te = ett_starts(D, 'test', L, H)
    keep = (ex_ch, int(te[len(te) // 2]))
    v_mse, v_mae, _ = ett_eval(net, Wd, ett_starts(D, 'val', L, H), n_ch)
    t_mse, t_mae, ex = ett_eval(net, Wd, te, n_ch, keep=keep)
    with torch.no_grad():
        x, _, _ = Wd.get([keep[0]], [keep[1]])
        _, parts = net(x, parts=True)
    return dict(val_mae=v_mae, val_mse=v_mse, test_mse=t_mse, test_mae=t_mae, ex=ex, ex_start=keep[1],
                parts=np.stack([p.cpu().numpy()[0] for p in parts]), secs=secs, npar=bn.n_params(net),
                kernels=np.array(kernels), ratios=np.array(ratios), seed=seed)


def run_ett_search(name, model, H):
    """Every trial cached on its own (cache/ett/...), so that a stopped run resumes; then the best on validation."""
    D = ett_data(name, SPLITS[model][name])
    res = []
    for i, tr in enumerate(nhits_trials(model)):
        p = os.path.join(CACHE, 'ett', f'{name}_{model}_{H}_t{i:02d}.npz')
        if not os.path.exists(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            r = run_ett_trial(D, model, H, tr)
            np.savez_compressed(p[:-4] + '.tmp.npz', **{k: np.asarray(v) for k, v in r.items()})
            os.replace(p[:-4] + '.tmp.npz', p)
            print(f'   {name} {model} H={H} trial {i}: val MAE {r["val_mae"]:.4f}, test MSE {r["test_mse"]:.4f}, '
                  f'{r["secs"]:.0f} s', flush=True)
        z = np.load(p)
        res.append({k: z[k] for k in z.files})
    best = int(np.argmin([r['val_mae'] for r in res]))
    out = {k: v for k, v in res[best].items()}
    out.update(best=np.array(best), trials_val=np.array([r['val_mae'] for r in res]),
               trials_test_mse=np.array([r['test_mse'] for r in res]),
               trials_test_mae=np.array([r['test_mae'] for r in res]),
               trials_kernels=np.array([r['kernels'] for r in res]), trials_ratios=np.array([r['ratios'] for r in res]))
    return out


def run_tide_ett(name, H):
    D = ett_data(name, SPLITS['tide'][name])
    hp, L = TIDE[name], TIDE_RUN['L']
    Wd = Windows(D, L, H)
    n_ch, r = D['Z'].shape[0], D['C'].shape[1]
    tr, va, te = (ett_starts(D, p, L, H) for p in ('train', 'val', 'test'))
    pairs = np.array([(c, s) for c in range(n_ch) for s in tr])
    steps_ep = math.ceil(len(pairs) / TIDE_RUN['batch'])
    ex_ch = D['cols'].index(ETT_EXAMPLE)
    keep = (ex_ch, int(te[len(te) // 2]))
    runs = []
    for seed in TIDE_RUN['seeds']:
        seed_all(seed)
        net = bn.TiDE(L, H, r, hp['hidden'], hp['enc_layers'], hp['dec_layers'], hp['dec_out'],
                      TIDE_RUN['temporal_width'], hp['temporal_hidden'], hp['dropout'], hp['layer_norm'],
                      hp['revin']).to(DEV)
        opt = torch.optim.Adam(net.parameters(), lr=hp['lr'])
        sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=30 * D['n_tr'])
        rng = np.random.default_rng(seed)
        best, state, wait, hist, t0 = np.inf, None, 0, [], time.time()
        for ep in range(TIDE_RUN['epochs'][name]):
            perm = rng.permutation(len(pairs))
            for i in range(steps_ep):
                b = pairs[perm[i * TIDE_RUN['batch']:(i + 1) * TIDE_RUN['batch']]]
                x, y, c = Wd.get(b[:, 0], b[:, 1], cov=True)
                lo = ((net(x, c) - y) ** 2).mean()
                opt.zero_grad()
                lo.backward()
                opt.step()
                sch.step()
            v = ett_eval(net, Wd, va, n_ch, cov=True)[0]
            hist.append(v)
            if v < best - 1e-6:
                best, state, wait = v, state_of(net), 0
            else:
                wait += 1
                if wait >= TIDE_RUN['patience'][name]:
                    break
        sync()
        net.load_state_dict(state)
        t_mse, t_mae, ex = ett_eval(net, Wd, te, n_ch, cov=True, keep=keep)
        runs.append(dict(test_mse=t_mse, test_mae=t_mae, val_mse=best, ex=ex, epochs=len(hist),
                         secs=time.time() - t0))
        print(f'   {name} tide H={H} seed {seed}: test MSE {t_mse:.4f} MAE {t_mae:.4f}, {len(hist)} epochs, '
              f'{time.time() - t0:.0f} s', flush=True)
    return dict(test_mse=np.array([q['test_mse'] for q in runs]), test_mae=np.array([q['test_mae'] for q in runs]),
                val_mse=np.array([q['val_mse'] for q in runs]), ex=np.stack([q['ex'] for q in runs]),
                epochs=np.array([q['epochs'] for q in runs]), secs=np.array([q['secs'] for q in runs]),
                ex_start=np.array(keep[1]), npar=np.array(bn.n_params(net)))


# =============================================================================
# 3. THE ROMANIAN LOAD ON THE DAY-AHEAD PROTOCOL OF CHAPTERS 3-6
# =============================================================================
def load_modules():
    import importlib.util
    spec = importlib.util.spec_from_file_location('aits_ch6_charts', os.path.join(HERE, '..', 'Ch_06',
                                                                                    'generate_all_charts.py'))
    g6 = importlib.util.module_from_spec(spec)
    sys.modules['aits_ch6_charts'] = g6
    spec.loader.exec_module(g6)
    return g6


def load_net(model, L, H, p):
    if model == 'nbeats_i':
        return bn.NBeats(L, H, 'I')
    if model == 'nhits':
        return bn.NHits(L, H, LOAD_NHITS['kernels'], LOAD_NHITS['ratios'], 512, 2)
    t = LOAD_TIDE
    return bn.TiDE(L, H, p, t['hidden'], t['enc_layers'], t['dec_layers'], t['dec_out'], t['temporal_width'],
                   t['temporal_hidden'], t['dropout'], t['layer_norm'], t['revin'])


def fit_load(model, ys, C, tr, val, seed):
    """Batches of 256 windows (last observed hour e: input ys[e-L+1 .. e], target ys[e+1 .. e+H]); MAE for N-BEATS and
    N-HiTS, MSE for TiDE (the losses of the papers); validation MAE of the hours 13-36 every 100 steps, early stopping
    after 5 evaluations without improvement."""
    L, H = LOAD['L'], LOAD['H']
    seed_all(seed)
    net = load_net(model, L, H, C.shape[1]).to(DEV)
    opt = torch.optim.Adam(net.parameters(), lr=LOAD['lr'])
    Yt, Ct = torch.tensor(ys, device=DEV), torch.tensor(C, device=DEV)
    ai, ao = torch.arange(-L + 1, 1, device=DEV), torch.arange(1, H + 1, device=DEV)

    def batch(e):
        e = torch.as_tensor(e, device=DEV)[:, None]
        x, y = Yt[e + ai], Yt[e + ao]
        c = Ct[torch.cat([e + ai, e + ao], 1)] if model == 'tide' else None
        return x, y, c

    def fwd(x, c):
        return net(x, c) if model == 'tide' else net(x)

    Vx, Vy, Vc = batch(val)
    rng = np.random.default_rng(seed)
    best, state, wait, n_eval = np.inf, None, 0, 0
    for step in range(1, LOAD['max_steps'] + 1):
        x, y, c = batch(rng.choice(tr, LOAD['batch']))
        d = fwd(x, c) - y
        lo = (d ** 2).mean() if model == 'tide' else d.abs().mean()
        opt.zero_grad()
        lo.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), LOAD['clip'])
        opt.step()
        if step % LOAD['every'] == 0:
            net.eval()
            with torch.no_grad():
                v = float((fwd(Vx, Vc) - Vy)[:, 12:36].abs().mean())
            net.train()
            n_eval += 1
            if v < best - 1e-6:
                best, state, wait = v, state_of(net), 0
            else:
                wait += 1
                if wait >= LOAD['patience']:
                    break
    net.load_state_dict(state)
    net.eval()
    return net, step, best


def run_load(model):
    g6 = load_modules()
    df, cal, y, org = g6.load_setup()
    C = g6.covariates(cal, len(y))
    L, H = LOAD['L'], LOAD['H']
    # steps 37-48 of the last origins fall after the data: the calendar of the same hour one week earlier (these steps
    # are not scored; the hours 13-36 always have their own calendar)
    C = np.concatenate([C, C[len(C) - 168:len(C) - 168 + H]])
    size = 24 * g6.TRAIN_DAYS
    Fo = np.zeros((len(org), 24))
    parts_all, secs, steps, npar, net = [], [], [], 0, None
    t0 = time.time()
    for k, t in enumerate(org):
        end = t + 1 - g6.ISSUE_GAP
        e = end - 1
        if k % g6.REFIT_DAYS == 0:
            t1 = time.time()
            lo = end - size
            my, sy = float(y[lo:end].mean()), float(y[lo:end].std())
            ys = ((np.r_[y[:end], np.zeros(H)] - my) / sy).astype(np.float32)
            tr, val = g6.split_windows(end, size, L, LOAD['val_days'], H=H)
            net, n_st, _ = fit_load(model, ys, C, tr, val, 2026 + k)
            sync()
            secs.append(time.time() - t1)
            steps.append(n_st)
            npar = bn.n_params(net)
            print(f'   load {model}: origin {k}/{len(org)}, {n_st} steps, {time.time() - t0:.0f} s', flush=True)
        ys_e = ((y[e - L + 1:e + 1] - my) / sy).astype(np.float32)
        x = torch.tensor(ys_e[None], device=DEV)
        with torch.no_grad():
            if model == 'tide':
                c = torch.tensor(C[e - L + 1:e + H + 1][None], device=DEV)
                f = net(x, c)
                parts = None
            else:
                f, parts = net(x, parts=True)
        Fo[k] = my + sy * f.cpu().numpy()[0, 12:36]
        if parts is not None:
            parts_all.append(np.stack([sy * p.cpu().numpy()[0] for p in parts]))   # in GW (the level part without my)
    out = dict(F=Fo, org=np.asarray(org), secs=np.array(secs), steps=np.array(steps), npar=np.array(npar))
    if parts_all:
        out['parts'] = np.stack(parts_all)
    return out


# =============================================================================
# 4. MAIN
# =============================================================================
def tasks():
    t = [('m4', k, l, m) for k in ('G', 'I') for l in M4_LOSSES for m in M4_MULTS]
    t += [('ett', 'ETTm2', mo, h) for mo in ('nhits', 'nbeats') for h in ETT_H]
    t += [('ett', d, 'tide', h) for d in ('ETTm2', 'ETTh1') for h in ETT_H]
    t += [('load', m) for m in LOAD_MODELS]
    return t


def key(task):
    if task[0] == 'm4':
        return m4_key(*task[1:])
    if task[0] == 'ett':
        return f'ch7_ett_{task[1]}_{task[2]}_{task[3]}'
    return f'ch7_load_{task[1]}'


def run(task):
    if os.path.exists(cpath(key(task))):
        return
    t0 = time.time()
    if task[0] == 'm4':
        r = run_m4(task[1], task[2], int(task[3]))
    elif task[0] == 'ett':
        r = run_tide_ett(task[1], int(task[3])) if task[2] == 'tide' else run_ett_search(task[1], task[2], int(task[3]))
    else:
        r = run_load(task[1])
    save(key(task), **{k: np.asarray(v) for k, v in r.items()})
    print(f'done {key(task)} in {time.time() - t0:.0f} s ({time.strftime("%H:%M")})', flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    print(f'device {DEV}, start {time.strftime("%Y-%m-%d %H:%M")}', flush=True)
    if a and a[0] == 'all':
        only = a[1:]
        for tk in tasks():
            if not only or tk[0] in only:
                run(tk)
    else:
        run(tuple(a))
    print(f'end {time.strftime("%Y-%m-%d %H:%M")}', flush=True)
