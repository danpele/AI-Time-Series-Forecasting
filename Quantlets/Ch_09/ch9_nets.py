"""
ch9_nets.py -- the trained linear, mixer and TimesNet models of Chapter 9 (AITS)
===============================================================================
Long-horizon benchmark on ETTh1 / ETTm2 with the protocol of Chapters 7 and 8 (first 14,400 / 57,600 rows, 12/4/4
months, standardised with the training mean and standard deviation, every rolling window of the test split, MSE and MAE
over the 7 channels). Every task caches its result in Quantlets/Ch_09/cache (one file per task), so that a stopped run
resumes; generate_all_charts.py only reads the caches.
  * lin <data> <model> <H> <L> <seed> -- Linear, NLinear, DLinear (Zeng et al. 2023, scripts of the authors'
        repository): shared by the channels, batch 32, Adam, MSE, learning rate 0.005 (ETTh1) or 0.001 (ETTm2, H = 96,
        192) or 0.01 (ETTm2, H = 336, 720), halved every epoch, 10 epochs, patience 3 on the validation MSE; RLinear
        (the same Linear inside RevIN, Kim et al. 2022) with the same settings.
  * tsm <data> <H> <seed> [norev]     -- TSMixer (Chen et al. 2023, Table 8): L = 512, RevIN, batch normalisation,
        ReLU, the tuned learning rate, number of blocks, dropout and hidden size of each data set and horizon; batch 32,
        Adam with a constant learning rate, MSE, at most 100 epochs, patience 5 on the validation MSE.
  * tnet <data> <H> <seed>            -- TimesNet (Wu et al. 2023, Table 7): L = 96, k = 5, 2 layers, d_model = 32
        (min{max{2^ceil(log C), 32}, 512} for C = 7), d_ff = 32, 6 Inception kernels, dropout 0.1, 4 time features,
        batch 32, Adam with learning rate 1e-4 halved every epoch, MSE, 10 epochs, patience 3.
  * base <data>                       -- Repeat (the last value), the seasonal naive forecast (one day) and the
        closed-form least-squares linear map (Toner and Darlow 2024) for L = 336 and every horizon.
  Weather (data/weather: the 2020 records of the Jena roof station, the source of the Weather benchmark): splits
        70/10/20 of the 52,696 rows as in the benchmark loaders; "Weather" keeps the -9999 codes of the original files
        (as the benchmark file does), "WeatherClean" replaces them by linear interpolation; DLinear with the
        settings of the authors' weather.sh (batch 16, learning rate 1e-4) and the baselines.
  * all [kind ...]                    -- every task whose cache is missing (optionally of the named kinds only).
Run:  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_09/ch9_nets.py all
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys
import time

os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np                                                  # noqa: E402
import torch                                                        # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_08'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_07'))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import mix_nets as mn                                               # noqa: E402
from ch7_nets import ett_data, ett_starts                           # noqa: E402  (the protocol of Chapter 7)
from ch8_nets import ROWS, time_marks                               # noqa: E402  (the same rows, the timeF marks)

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(HERE, 'cache')
torch.set_num_threads(int(os.environ.get('OMP_NUM_THREADS', '4')))
GPU = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
DEVICES = {'lin': os.environ.get('AITS_DEVICE_LIN', 'cpu'), 'tsm': os.environ.get('AITS_DEVICE_TSM', GPU),
           'tnet': os.environ.get('AITS_DEVICE_TNET', GPU)}

DATA = ['ETTh1', 'ETTm2']
ETT_H = [96, 192, 336, 720]
EXAMPLE = 'OT'
SEASON = {'ETTh1': 24, 'ETTm2': 96, 'Weather': 144, 'WeatherClean': 144}
WEATHER = ['Weather', 'WeatherClean']

# --- LTSF-Linear: scripts/EXP-LongForecasting/Linear/etth1.sh and ettm2.sh; run_longExp.py defaults ----------------
LIN = dict(L=336, batch=32, epochs=10, patience=3, lradj='type1', k=25)
LIN_LR = {'ETTh1': {96: 0.005, 192: 0.005, 336: 0.005, 720: 0.005},
          'ETTm2': {96: 0.001, 192: 0.001, 336: 0.01, 720: 0.01},
          'Weather': {h: 1e-4 for h in (96, 192, 336, 720)}, 'WeatherClean': {h: 1e-4 for h in (96, 192, 336, 720)}}
LIN_BATCH = {'Weather': 16, 'WeatherClean': 16}
LIN_MODELS = ['linear', 'nlinear', 'dlinear', 'rlinear']
LIN_SEEDS = [2021, 2022, 2023, 2024, 2025]
LOOKBACK_L = [24, 48, 96, 192, 336, 504, 720]
LOOKBACK = {'dlinear': ETT_H, 'nlinear': [96, 720]}

# --- TSMixer: Table 8 of the paper (learning rate, blocks, dropout, hidden size); run.py defaults --------------------
TSM = dict(L=512, batch=32, epochs=100, patience=5)
TSM_HP = {'ETTh1': {96: (1e-4, 6, 0.9, 512), 192: (1e-3, 4, 0.9, 256), 336: (1e-3, 4, 0.9, 256),
                    720: (1e-3, 2, 0.9, 64)},
          'ETTm2': {96: (1e-3, 8, 0.9, 256), 192: (1e-4, 1, 0.9, 256), 336: (1e-4, 8, 0.9, 512),
                    720: (1e-4, 8, 0.1, 256)}}
TSM_SEEDS = [2021, 2022, 2023]

# --- TimesNet: Table 7 of the paper; Time-Series-Library run.py defaults ----------------------------------------------
TNET = dict(L=96, d=32, d_ff=32, layers=2, k=5, K=6, dropout=0.1, batch=32, lr=1e-4, epochs=10, patience=3,
            lradj='type1')
TNET_SEEDS = [2021]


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


def sync(dev):
    if dev == 'mps':
        torch.mps.synchronize()
    elif dev == 'cuda':
        torch.cuda.synchronize()


def state_of(net):
    return {k: v.detach().to('cpu').clone() for k, v in net.state_dict().items()}


def weather_data(name):
    """The 21 variables of the Jena roof station, 2020 (10 minutes); splits 70/10/20 (Dataset_Custom of the benchmark
    code: int(0.7 N) training rows, int(0.2 N) test rows, the rest validation); standardised with the training mean
    and standard deviation. WeatherClean: the -9999 codes replaced by linear interpolation first."""
    import pandas as pd
    df = pd.read_csv(os.path.join(ROOT, 'data', 'weather', 'mpi_roof_2020.csv.gz'))
    X = df.iloc[:, 1:].astype(float)
    if name == 'WeatherClean':
        X = X.mask(X <= -9998).interpolate(limit_direction='both')
    Y = X.values.astype(np.float64).T
    N = Y.shape[1]
    n_tr, n_te = int(N * 0.7), int(N * 0.2)
    n_va = N - n_tr - n_te
    mu, sd = Y[:, :n_tr].mean(1, keepdims=True), Y[:, :n_tr].std(1, keepdims=True)
    Z = ((Y - mu) / sd).astype(np.float32)
    dates = pd.to_datetime(df['Date Time'], format='%d.%m.%Y %H:%M:%S')
    return dict(Z=Z, n_tr=n_tr, n_va=n_va, n_te=n_te, N=N, cols=list(df.columns[1:]), dates=dates.values,
                mu=mu.ravel(), sd=sd.ravel())


def get_data(name):
    return weather_data(name) if name in WEATHER else ett_data(name, ROWS[name])


class Win:
    """Multivariate windows on the device: x = Z[:, s-L:s] (B, C, L), y = Z[:, s:s+H] (B, C, H) and, if asked, the
    four timeF marks (hour, day of week, day of month, day of year) of the look-back steps."""

    def __init__(self, D, L, H, dev, marks=False):
        self.Z = torch.tensor(D['Z'], device=dev)
        self.L, self.H, self.dev = L, H, dev
        self.M = torch.tensor(time_marks(D['dates'], 'h'), device=dev) if marks else None
        self.ai, self.ao = torch.arange(-L, 0, device=dev), torch.arange(0, H, device=dev)

    def get(self, s):
        s = torch.as_tensor(np.asarray(s), device=self.dev)[:, None]
        x = self.Z[:, s + self.ai].permute(1, 0, 2)
        y = self.Z[:, s + self.ao].permute(1, 0, 2)
        return x, y, (self.M[s + self.ai] if self.M is not None else None)


def fwd(net, b):
    x, _, m = b
    return net(x, m) if m is not None else net(x)


def evaluate(net, W, starts, batch=256, keep=None, periods=False):
    """MSE and MAE over channels, steps and windows; MSE by step and by channel; squared and absolute error of every
    window (for the Diebold-Mariano tests and the drop-last study); the forecast of window `keep`."""
    net.eval()
    dev = W.dev
    se_h = torch.zeros(W.H, device=dev)
    se_c = torch.zeros(W.Z.shape[0], device=dev)
    ae, n, ex, se_w, ae_w, per = 0.0, 0, None, [], [], []
    with torch.no_grad():
        for i in range(0, len(starts), batch):
            s = starts[i:i + batch]
            b = W.get(s)
            f = fwd(net, b)
            e = f - b[1]
            se_h += (e ** 2).sum((0, 1))
            se_c += (e ** 2).sum((0, 2))
            se_w.append((e ** 2).mean((1, 2)).cpu().numpy())
            ae_w.append(e.abs().mean((1, 2)).cpu().numpy())
            ae += float(e.abs().sum())
            n += e.numel()
            if periods:
                per.append(np.asarray(net.blocks[0].last_periods))
            if keep is not None and s[0] <= keep <= s[-1]:
                ex = f[keep - s[0]].cpu().numpy()
    net.train()
    nw, C = len(starts), W.Z.shape[0]
    out = dict(mse=float(se_h.sum()) / n, mae=ae / n, mse_h=(se_h / (nw * C)).cpu().numpy(),
               mse_c=(se_c / (nw * W.H)).cpu().numpy(), ex=ex, se_w=np.concatenate(se_w).astype(np.float32),
               ae_w=np.concatenate(ae_w).astype(np.float32))
    if periods:
        out['periods'] = np.stack(per)
    return out


def train(net, W, tr, va, hp, seed, log):
    """Mini-batch Adam on the MSE; shuffled training windows (`drop_last` as in the authors' loaders); validation MSE
    after every epoch; the best epoch is kept; early stopping after `patience` epochs without improvement."""
    opt = torch.optim.Adam(net.parameters(), lr=hp['lr'], eps=hp.get('eps', 1e-8))
    rng = np.random.default_rng(seed)
    bs = hp['batch']
    steps = len(tr) // bs if hp.get('drop_last', True) else -(-len(tr) // bs)
    best, state, wait, hist, best_ep, t0 = np.inf, None, 0, [], 0, time.time()
    for ep in range(1, hp['epochs'] + 1):
        perm = rng.permutation(tr)
        for i in range(steps):
            b = W.get(perm[i * bs:(i + 1) * bs])
            lo = ((fwd(net, b) - b[1]) ** 2).mean()
            opt.zero_grad()
            lo.backward()
            opt.step()
        v = evaluate(net, W, va)['mse']
        hist.append(v)
        if v < best:
            best, state, wait, best_ep = v, state_of(net), 0, ep
        else:
            wait += 1
            if wait >= hp['patience']:
                break
        if hp.get('lradj') == 'type1':                  # adjust_learning_rate(opt, epoch + 1): lr 0.5^(ep - 1)
            for g in opt.param_groups:
                g['lr'] = hp['lr'] * 0.5 ** (ep - 1)
        if log:
            print(f'      {log} epoch {ep}: val MSE {v:.4f} ({time.time() - t0:.0f} s)', flush=True)
    sync(W.dev)
    net.load_state_dict(state)
    return dict(val_mse=best, hist=np.array(hist), best_epoch=best_ep, epochs=len(hist), secs=time.time() - t0,
                steps_per_epoch=steps)


def finish(net, W, D, te, fit, L, H, extra=None, periods=False):
    keep = int(te[len(te) // 2])
    r = evaluate(net, W, te, keep=keep, periods=periods)
    out = dict(test_mse=r['mse'], test_mae=r['mae'], mse_h=r['mse_h'], mse_c=r['mse_c'], ex=r['ex'], ex_start=keep,
               se_w=r['se_w'], ae_w=r['ae_w'], test_first=int(te[0]), npar=mn.n_params(net), L=L, H=H, **fit)
    if periods:
        out['periods'] = r['periods']
    out.update(extra or {})
    return out


# =============================================================================
# 1. LTSF-Linear and RLinear
# =============================================================================
def build_lin(model, C, L, H):
    return {'linear': lambda: mn.Linear(L, H), 'nlinear': lambda: mn.NLinear(L, H),
            'dlinear': lambda: mn.DLinear(L, H, LIN['k']), 'rlinear': lambda: mn.RLinear(C, L, H)}[model]()


def run_lin(name, model, H, L, seed):
    dev = DEVICES['lin']
    D = get_data(name)
    W = Win(D, L, H, dev)
    tr, va, te = (ett_starts(D, p, L, H) for p in ('train', 'val', 'test'))
    seed_all(seed)
    net = build_lin(model, D['Z'].shape[0], L, H).to(dev)
    hp = dict(LIN, lr=LIN_LR[name][H], batch=LIN_BATCH.get(name, LIN['batch']))
    fit = train(net, W, tr, va, hp, seed, None)
    extra = {}
    if seed == LIN_SEEDS[0] and L == LIN['L']:                       # the weight matrices of the first seed
        if model == 'dlinear':
            extra = dict(W_s=net.lin_s.weight.detach().cpu().numpy(), W_t=net.lin_t.weight.detach().cpu().numpy())
        else:
            extra = dict(W=net.lin.weight.detach().cpu().numpy())
    out = finish(net, W, D, te, fit, L, H, extra)
    print(f'   {name} {model} H={H} L={L} seed {seed}: test MSE {out["test_mse"]:.4f} MAE {out["test_mae"]:.4f}, '
          f'{fit["epochs"]} epochs, {fit["secs"]:.0f} s', flush=True)
    return out


# =============================================================================
# 2. TSMixer
# =============================================================================
def run_tsm(name, H, seed, revin=True):
    dev = DEVICES['tsm']
    L = TSM['L']
    lr, nb, dp, ff = TSM_HP[name][H]
    D = ett_data(name, ROWS[name])
    W = Win(D, L, H, dev)
    tr, va, te = (ett_starts(D, p, L, H) for p in ('train', 'val', 'test'))
    seed_all(seed)
    net = mn.TSMixer(D['Z'].shape[0], L, H, nb, ff, dp, revin).to(dev)
    hp = dict(TSM, lr=lr, eps=1e-7, drop_last=False, lradj=None)
    fit = train(net, W, tr, va, hp, seed, f'{name} tsmixer H={H} seed {seed}{"" if revin else " no RevIN"}')
    out = finish(net, W, D, te, fit, L, H, dict(lr=lr, n_block=nb, dropout=dp, ff=ff))
    print(f'   {name} tsmixer H={H} seed {seed} revin={revin}: test MSE {out["test_mse"]:.4f} '
          f'MAE {out["test_mae"]:.4f}, {fit["epochs"]} epochs (best {fit["best_epoch"]}), {fit["secs"]:.0f} s',
          flush=True)
    return out


# =============================================================================
# 3. TimesNet
# =============================================================================
def run_tnet(name, H, seed):
    dev = DEVICES['tnet']
    L = TNET['L']
    D = ett_data(name, ROWS[name])
    W = Win(D, L, H, dev, marks=True)
    tr, va, te = (ett_starts(D, p, L, H) for p in ('train', 'val', 'test'))
    seed_all(seed)
    net = mn.TimesNet(D['Z'].shape[0], L, H, 4, TNET['d'], TNET['d_ff'], TNET['layers'], TNET['k'], TNET['K'],
                      TNET['dropout']).to(dev)
    hp = dict(TNET, drop_last=False)
    fit = train(net, W, tr, va, hp, seed, f'{name} timesnet H={H}')
    out = finish(net, W, D, te, fit, L, H, periods=True)
    # the forecast of a window depends on the other windows of its batch (the periods are chosen on the batch mean):
    # test scores with sequential test batches of 1 and 32 windows
    for b in (1, 32):
        r = evaluate(net, W, te, batch=b)
        out[f'test_mse_b{b}'], out[f'test_mae_b{b}'] = r['mse'], r['mae']
    print(f'   {name} timesnet H={H} seed {seed}: test MSE {out["test_mse"]:.4f} MAE {out["test_mae"]:.4f} '
          f'(batch 1: {out["test_mse_b1"]:.4f}, batch 32: {out["test_mse_b32"]:.4f}), {fit["epochs"]} epochs, '
          f'{fit["secs"]:.0f} s', flush=True)
    return out


# =============================================================================
# 4. BASELINES: REPEAT, SEASONAL NAIVE, CLOSED-FORM LEAST SQUARES
# =============================================================================
def windows_np(Z, starts, L, H):
    ai, ao = np.arange(-L, 0), np.arange(H)
    return Z[:, starts[:, None] + ai].transpose(1, 0, 2), Z[:, starts[:, None] + ao].transpose(1, 0, 2)


def scores_np(F, Y):
    e = F - Y
    return dict(mse=float((e ** 2).mean()), mae=float(np.abs(e).mean()), se_w=(e ** 2).mean((1, 2)).astype(np.float32),
                ae_w=np.abs(e).mean((1, 2)).astype(np.float32), mse_h=(e ** 2).mean((0, 1)), mse_c=(e ** 2).mean((0, 2)))


def run_base(name):
    D = get_data(name)
    Z = D['Z'].astype(np.float64)
    L, m = LIN['L'], SEASON[name]
    out = {}
    if 'sd' in D:
        out['mu'], out['sd'] = D['mu'], D['sd']
    for H in ETT_H:
        tr, te = ett_starts(D, 'train', L, H), ett_starts(D, 'test', L, H)
        X, Y = windows_np(Z, te, L, H)
        rep = np.repeat(X[..., -1:], H, -1)
        sn = X[..., -m:][..., np.arange(H) % m]
        # least squares on every training window of every channel: y = W x + b (shared by the channels); the normal
        # equations are accumulated channel by channel. 'olsn': the same on windows minus their last value (the
        # normalisation of NLinear), the last value added back to the forecast.
        fits = {}
        for kind in ('ols', 'olsn'):
            G, R = np.zeros((L + 1, L + 1)), np.zeros((L + 1, H))
            for c in range(Z.shape[0]):
                Xt, Yt = windows_np(Z[c:c + 1], tr, L, H)
                Xt, Yt = Xt[:, 0], Yt[:, 0]
                if kind == 'olsn':
                    Yt = Yt - Xt[:, -1:]
                    Xt = Xt - Xt[:, -1:]
                A = np.concatenate([Xt, np.ones((len(tr), 1))], 1)
                G += A.T @ A
                R += A.T @ Yt
            coef = np.linalg.solve(G + 1e-8 * np.trace(G) / len(G) * np.eye(len(G)), R)
            Xe = X.reshape(-1, L)
            last = Xe[:, -1:] if kind == 'olsn' else 0.0
            F = (np.concatenate([Xe - last, np.ones((len(Xe), 1))], 1) @ coef + last).reshape(Y.shape)
            fits[kind] = (F, coef)
        ols, coef = fits['ols']
        for k, F in (('repeat', rep), ('snaive', sn), ('ols', ols), ('olsn', fits['olsn'][0])):
            s = scores_np(F, Y)
            for q, v in s.items():
                out[f'{k}_{H}_{q}'] = v
        out[f'ols_{H}_W'] = coef[:-1].T.astype(np.float32)
        print(f'   {name} H={H}: repeat {out[f"repeat_{H}_mse"]:.4f}, snaive {out[f"snaive_{H}_mse"]:.4f}, '
              f'OLS {out[f"ols_{H}_mse"]:.4f}, OLS-N {out[f"olsn_{H}_mse"]:.4f}', flush=True)
    return out


# =============================================================================
# 5. MAIN
# =============================================================================
def tasks():
    t = [('base', d) for d in DATA]
    t += [('lin', d, m, h, LIN['L'], s) for s in LIN_SEEDS for d in DATA for m in LIN_MODELS for h in ETT_H]
    t += [('lin', d, m, h, L, LIN_SEEDS[0]) for m, hs in LOOKBACK.items() for d in DATA for h in hs
          for L in LOOKBACK_L if L != LIN['L']]
    t += [('tsm', d, h, TSM_SEEDS[0]) for d in DATA for h in ETT_H]
    t += [('tnet', d, h, s) for s in TNET_SEEDS for d in DATA for h in ETT_H]
    t += [('tsm', d, h, TSM_SEEDS[0], 'norev') for d in DATA for h in ETT_H]
    t += [('tsm', d, h, s) for s in TSM_SEEDS[1:] for d in DATA for h in ETT_H]
    t += [('base', d) for d in WEATHER]
    t += [('lin', d, 'dlinear', h, LIN['L'], LIN_SEEDS[0]) for d in WEATHER for h in ETT_H]
    return t


def key(task):
    if task[0] == 'base':
        return f'ch9_base_{task[1]}'
    if task[0] == 'lin':
        return f'ch9_lin_{task[1]}_{task[2]}_{task[3]}_L{task[4]}_s{task[5]}'
    if task[0] == 'tsm':
        return f'ch9_tsm_{task[1]}_{task[2]}_s{task[3]}' + ('_norev' if len(task) > 4 else '')
    return f'ch9_tnet_{task[1]}_{task[2]}_s{task[3]}'


def run(task):
    if os.path.exists(cpath(key(task))):
        return
    t0 = time.time()
    if task[0] == 'base':
        r = run_base(task[1])
    elif task[0] == 'lin':
        r = run_lin(task[1], task[2], int(task[3]), int(task[4]), int(task[5]))
    elif task[0] == 'tsm':
        r = run_tsm(task[1], int(task[2]), int(task[3]), revin=len(task) < 5)
    else:
        r = run_tnet(task[1], int(task[2]), int(task[3]))
    save(key(task), **r)
    print(f'done {key(task)} in {time.time() - t0:.0f} s ({time.strftime("%H:%M")})', flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    print(f'devices {DEVICES}, start {time.strftime("%Y-%m-%d %H:%M")}', flush=True)
    if a and a[0] == 'all':                       # 'all' or 'all <kind> ...': the tasks of the named kinds only
        for tk in tasks():
            if len(a) == 1 or tk[0] in a[1:]:
                run(tk)
    else:
        run(tuple(a))
    print(f'end {time.strftime("%Y-%m-%d %H:%M")}', flush=True)
