"""
generate_all_charts.py -- charts and numbers of Chapter 4 (AITS): probabilistic forecasting, quantiles, distributions
and proper scoring rules
====================================================================================================================
Course data (aits_data.py), the day-ahead load models of Chapter 3 (pooled direct features), scoring and inference of
fm_core.py, chart style (aits_style.py). Every number on the slides comes from here (Quantlets/Ch_04/ch4_numbers.json).
  * pinball    -- the pinball loss for three levels and its expected value under a skewed law (minimum at the quantile);
  * proper     -- expected log score, CRPS and linear score of Gaussian forecasts N(0, s^2) when Y ~ N(0, 1):
                  the two proper scores are minimised at s = 1, the improper linear score rewards s -> 0;
  * gbr        -- replication of the simulation of Gneiting, Balabdaoui and Raftery (2007, Section 2.4): the ideal,
                  climatological, unfocused and Hamill's forecasters; PIT histograms and scores (10,000 cases);
  * load       -- probabilistic day-ahead forecasts of the Romanian hourly load (issue at 12:00 of d-1, the 24 hours of
                  d, 19 quantile levels): seasonal naive and pooled LightGBM with the empirical quantiles of their past
                  errors, linear quantile regression, quantile LightGBM, and neural networks with a Gaussian and a
                  Student-t output (likelihood training); CRPS, pinball by level, coverage, interval score, PIT,
                  reliability, crossing, Diebold-Mariano tests on the daily CRPS;
  * fan        -- a fan chart of the quantile LightGBM for one week;
  * paths      -- sample paths of the 24 hours: independent hours against whole-day error paths; energy score,
                  variogram score and the coverage of the daily energy;
  * m5         -- count heads on the M5 data of Chapter 3 (CA_1, FOODS_3, 823 products, 28 days): Poisson and negative
                  binomial laws around the global LightGBM (Tweedie) mean, empirical quantiles of the last 28 days;
                  the scaled pinball loss of the M5 uncertainty competition (Makridakis et al. 2022); randomised PIT.
Output: charts/aits_ch4_*.pdf/.png, Quantlets/Ch_04/ch4_numbers.json
Run:  python3 Quantlets/Ch_04/generate_all_charts.py [name ...]
AI for Time Series Forecasting - Daniel Traian PELE
"""

import importlib.util
import json
import os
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
    # PyTorch only in the process of the networks (its OpenMP runtime clashes with LightGBM's on macOS): an empty module
    # named torch, so that fm_core skips its deep parts and scipy's array checks still work
    import types as _types
    _torch = _types.ModuleType('torch')
    _torch.Tensor = type('Tensor', (), {})
    sys.modules['torch'] = _torch
import aits_style as st                                            # noqa: E402
import aits_backtest as bt                                         # noqa: E402
import fm_core as fm                                               # noqa: E402
from aits_data import DATA_DIR                                     # noqa: E402

# the chart module of Chapter 3 (load features, pooled LightGBM, M5 data), loaded under its own name
_spec = importlib.util.spec_from_file_location('aits_ch3_charts', os.path.join(HERE, '..', 'Ch_03', 'generate_all_charts.py'))
g3 = importlib.util.module_from_spec(_spec)
sys.modules['aits_ch3_charts'] = g3           # registered, so that inspect finds the source of its classes
_spec.loader.exec_module(g3)

warnings.filterwarnings('ignore')
SEED = 2026
CACHE = os.path.join(DATA_DIR, 'm4', '_cache')

# --- the day-ahead protocol of Chapters 1 and 3 ----------------------------------------------------------------------
LOAD_EVAL = g3.LOAD_EVAL               # first forecast day: 1 January 2025
ERR_FIRST = '2024-01-10'               # first day of the point backtests whose errors feed the empirical quantiles
ISSUE_GAP = g3.ISSUE_GAP               # issue at 12:00 of d-1; horizons 13-36
TRAIN_DAYS = g3.TRAIN_DAYS             # sliding estimation window (364 days)
REFIT_DAYS = g3.REFIT_DAYS             # refit every 28 days
ERR_DAYS = 364                         # past errors used by the empirical quantiles (target days up to d-2)
TAUS = np.round(np.arange(0.05, 0.96, 0.05), 2)          # 19 quantile levels
I90 = (0, 18)                          # 0.05 and 0.95: the central 90% interval
I50 = (4, 14)                          # 0.25 and 0.75: the central 50% interval
QLGB = dict(n_estimators=500, learning_rate=0.05, num_leaves=31, min_child_samples=20, subsample=0.8,
            subsample_freq=1, colsample_bytree=0.8)
NET = dict(hidden=64, epochs=60, batch=256, lr=1e-3, threads=4)   # the neural networks with a distributional output
# threads=1 when torch and LightGBM share one process (notebooks): on macOS their two OpenMP runtimes otherwise hang
N_PATHS = 200                          # sample paths per forecast day
KEEP7 = {}                             # sampled paths of the fan week (interactive page)
FAN_DAY = '2026-10-05'                 # first day (a Monday) of the week on the fan chart

# --- M5 (store CA_1, department FOODS_3; Chapter 3) -----------------------------------------------------------------
M5_LEVELS = np.array([0.005, 0.025, 0.165, 0.25, 0.5, 0.75, 0.835, 0.975, 0.995])   # the nine levels of M5 Uncertainty

METHODS = ['Seasonal naive + past errors', 'LightGBM + past errors', 'Linear quantile regression',
           'Quantile LightGBM', 'Network, Gaussian output', 'Network, Student-t output']
SHORT = {'Seasonal naive + past errors': 'Seasonal naive\n+ past errors', 'LightGBM + past errors': 'LightGBM\n+ past errors',
         'Linear quantile regression': 'Linear quantile\nregression', 'Quantile LightGBM': 'Quantile\nLightGBM',
         'Network, Gaussian output': 'Network,\nGaussian', 'Network, Student-t output': 'Network,\nStudent-t'}
COL = {'Seasonal naive + past errors': st.Amber, 'LightGBM + past errors': st.MainBlue,
       'Linear quantile regression': st.Forest, 'Quantile LightGBM': st.IDAred, 'Network, Gaussian output': st.Purple,
       'Network, Student-t output': st.Orange}


def save(name, save_it=True):
    st.check_no_grey(plt.gcf())
    if save_it:
        st.save_fig(name)
    else:
        plt.show()
        plt.close()


def day_str(ts):
    return str(pd.Timestamp(ts).date())


def _npz(name, fn):
    """Cached dictionary of arrays (data/m4/_cache/<name>.npz)."""
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name + '.npz')
    if os.path.exists(p):
        z = np.load(p, allow_pickle=False)
        return {k: z[k] for k in z.files}
    r = fn()
    np.savez_compressed(p, **r)
    return r


# =============================================================================
# 1. THE PINBALL LOSS
# =============================================================================
def fig_pinball(save_it=True):
    u = np.linspace(-3, 3, 301)
    law = stats.gamma(a=2.0, scale=1.0)                       # a right-skewed law for the expected loss
    q = np.linspace(0.0, 7.0, 701)
    xs = np.linspace(0, 25, 20001)
    dx = xs[1] - xs[0]
    pdf = law.pdf(xs)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.5))
    out = {}
    for tau, c in [(0.1, st.MainBlue), (0.5, st.Forest), (0.9, st.IDAred)]:
        axs[0].plot(u, np.maximum(tau * u, (tau - 1) * u), color=c, lw=1.8, label=f'level {tau}')
        el = np.array([np.sum(fm.pinball(xs, qq, tau) * pdf) * dx for qq in q])
        axs[1].plot(q, el, color=c, lw=1.8, label=f'level {tau}')
        qs = float(law.ppf(tau))
        axs[1].axvline(qs, color=c, ls=':', lw=1.1)
        out[str(tau)] = {'quantile': qs, 'argmin': float(q[np.argmin(el)]), 'min': float(el.min())}
    axs[0].set_xlabel('Error u = y - q')
    axs[0].set_ylabel('Pinball loss')
    axs[1].set_xlabel('Forecast q')
    axs[1].set_ylabel('Expected pinball loss')
    axs[1].set_ylim(0, 2.0)
    for ax in axs:
        st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch4_pinball', save_it)
    # worked example: five observations, level 0.9
    yy = np.array([3.0, 5.0, 4.0, 8.0, 6.0])
    ex = {'y': yy.tolist(), 'q': 7.0, 'tau': 0.9, 'loss': fm.pinball(yy, 7.0, 0.9).tolist(),
          'mean': float(fm.pinball(yy, 7.0, 0.9).mean()), 'mean_q5': float(fm.pinball(yy, 5.0, 0.9).mean())}
    return {'law': 'gamma(2, 1)', 'levels': out, 'mean': float(law.mean()), 'example': ex}


# =============================================================================
# 2. PROPER AND IMPROPER SCORES
# =============================================================================
def crps_normal(y, mu, s):
    """Closed-form CRPS of N(mu, s^2) at y (Gneiting and Raftery 2007, eq. 22 with the normal law)."""
    z = (np.asarray(y, float) - mu) / s
    return s * (z * (2 * stats.norm.cdf(z) - 1) + 2 * stats.norm.pdf(z) - 1 / np.sqrt(np.pi))


def fig_proper(save_it=True):
    s = np.linspace(0.2, 3.0, 281)
    logs = 0.5 * np.log(2 * np.pi * s ** 2) + 1 / (2 * s ** 2)                 # E[-log f(Y)], Y ~ N(0, 1)
    crps = np.sqrt(2 * (1 + s ** 2)) / np.sqrt(np.pi) - s / np.sqrt(np.pi)     # E CRPS(N(0, s^2), Y)
    lin = -1 / np.sqrt(2 * np.pi * (1 + s ** 2))                               # E[-f(Y)]: linear score
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.1))
    for ax, v, c, t in [(axs[0], logs, st.MainBlue, 'Log score'), (axs[1], crps, st.Forest, 'CRPS'),
                        (axs[2], lin, st.IDAred, 'Linear score (improper)')]:
        ax.plot(s, v, color=c, lw=1.8)
        k = int(np.argmin(v))
        ax.plot([s[k]], [v[k]], 'o', color=c, ms=5)
        ax.axvline(1.0, color=st.Amber, ls='--', lw=1.1)
        ax.set_title(t, fontsize=11)
        ax.set_xlabel('Forecast standard deviation s')
    axs[0].set_ylabel('Expected score (lower is better)')
    plt.tight_layout()
    save('aits_ch4_proper', save_it)
    return {'logs_at1': float(logs[np.argmin(np.abs(s - 1))]), 'crps_at1': float(crps[np.argmin(np.abs(s - 1))]),
            'crps_at2': float(crps[np.argmin(np.abs(s - 2))]), 'logs_at2': float(logs[np.argmin(np.abs(s - 2))]),
            'lin_at1': float(lin[np.argmin(np.abs(s - 1))]), 'lin_at02': float(lin[0]),
            'crps_g1': float(1 / np.sqrt(np.pi) * (np.sqrt(2) - 1))}


def worked_crps():
    """CRPS of N(0, 1) at y = 1: closed form and the quantile approximation with the 19 levels of the chapter."""
    exact = float(crps_normal(1.0, 0.0, 1.0))
    Q = stats.norm.ppf(TAUS)
    approx = float(fm.crps_q(1.0, Q, TAUS))
    fine = np.arange(1, 1000) / 1000
    approx999 = float(fm.crps_q(1.0, stats.norm.ppf(fine), fine))
    return {'exact': exact, 'q19': approx, 'q999': approx999, 'z': 1.0,
            'cdf': float(stats.norm.cdf(1.0)), 'pdf': float(stats.norm.pdf(1.0))}


# =============================================================================
# 3. GNEITING, BALABDAOUI AND RAFTERY (2007): CALIBRATION AND SHARPNESS
# =============================================================================
GBR_N = 10000


def gbr_sim(n=GBR_N, seed=SEED):
    """Section 2.4 of Gneiting, Balabdaoui and Raftery (2007): nature G_t = N(mu_t, 1), mu_t ~ N(0, 1).
    Returns the observations and, for each forecaster, the CDF and density at y and the CDF function."""
    rng = np.random.default_rng(seed)
    mu = rng.standard_normal(n)
    y = mu + rng.standard_normal(n)
    tau = rng.choice([-1.0, 1.0], n)
    k = rng.integers(0, 3, n)
    delta = np.array([0.5, -0.5, 0.0])[k]
    sig = np.sqrt(np.array([1.0, 1.0, 1.69])[k])
    F = {
        'Ideal': lambda x: stats.norm.cdf(x, mu, 1),
        'Climatological': lambda x: stats.norm.cdf(x, 0, np.sqrt(2)),
        'Unfocused': lambda x: 0.5 * (stats.norm.cdf(x, mu, 1) + stats.norm.cdf(x, mu + tau, 1)),
        "Hamill's": lambda x: stats.norm.cdf(x, mu + delta, sig),
    }
    f = {
        'Ideal': lambda x: stats.norm.pdf(x, mu, 1),
        'Climatological': lambda x: stats.norm.pdf(x, 0, np.sqrt(2)),
        'Unfocused': lambda x: 0.5 * (stats.norm.pdf(x, mu, 1) + stats.norm.pdf(x, mu + tau, 1)),
        "Hamill's": lambda x: stats.norm.pdf(x, mu + delta, sig),
    }
    return y, F, f, (mu, tau, delta, sig)


def _crps_num(y, F, lo=-12.0, hi=12.0, m=2401):
    """CRPS by numerical integration of (F(x) - 1{y <= x})^2 on a grid (each case has its own CDF)."""
    xs = np.linspace(lo, hi, m)
    dx = xs[1] - xs[0]
    tot = np.zeros_like(y)
    for x in xs:
        tot += (F(x) - (y <= x)) ** 2
    return tot * dx


def _quantile_num(F, p, lo=-15.0, hi=15.0, it=60):
    """Quantile of each case's CDF by bisection (vectorised)."""
    a = np.full_like(F(0.0), lo)
    b = np.full_like(a, hi)
    for _ in range(it):
        c = 0.5 * (a + b)
        left = F(c) < p
        a = np.where(left, c, a)
        b = np.where(left, b, c)
    return 0.5 * (a + b)


def fig_gbr(save_it=True):
    y, F, f, _ = gbr_sim()
    names = list(F)
    out = {}
    fig, axs = plt.subplots(1, 4, figsize=(10, 2.7), sharey=True)
    cols = [st.MainBlue, st.Forest, st.Purple, st.IDAred]
    for ax, nm, c in zip(axs, names, cols):
        pit = F[nm](y)
        ax.hist(pit, bins=10, range=(0, 1), color=c, density=True)
        ax.axhline(1.0, color=st.Amber, ls='--', lw=1.1)
        ax.set_title(f'{nm} forecaster', fontsize=10)
        ax.set_xlabel('PIT')
        ax.set_ylim(0, 1.6)
        h, _ = np.histogram(pit, bins=10, range=(0, 1))
        lo, hi = _quantile_num(F[nm], 0.05), _quantile_num(F[nm], 0.95)
        l5, h5 = _quantile_num(F[nm], 0.25), _quantile_num(F[nm], 0.75)
        out[nm] = {'crps': float(_crps_num(y, F[nm]).mean()), 'logs': float(-np.log(f[nm](y)).mean()),
                   'width90': float(np.mean(hi - lo)), 'cover90': float(np.mean((y >= lo) & (y <= hi))),
                   'width50': float(np.mean(h5 - l5)), 'cover50': float(np.mean((y >= l5) & (y <= h5))),
                   'pit_min': float(h.min() / len(y) * 10), 'pit_max': float(h.max() / len(y) * 10),
                   'pit_chi2_p': float(stats.chisquare(h).pvalue)}
    axs[0].set_ylabel('Density')
    plt.tight_layout()
    save('aits_ch4_gbr_pit', save_it)
    # the scores: CRPS and the mean width of the 90% interval
    fig, axs = plt.subplots(1, 2, figsize=(10, 2.9))
    yy = np.arange(4)[::-1]
    for ax, key, lab in [(axs[0], 'crps', 'Mean CRPS'), (axs[1], 'width90', 'Mean width of the 90% interval')]:
        v = [out[n][key] for n in names]
        ax.barh(yy, v, color=cols)
        for yi, vi in zip(yy, v):
            ax.text(vi + 0.01 * max(v), yi, f'{vi:.3f}', va='center', fontsize=9.5)
        ax.set_xlim(0, 1.25 * max(v))
        ax.set_xlabel(lab)
        ax.set_yticks(yy)
        ax.set_yticklabels([f'{n} forecaster' for n in names])
    axs[1].set_yticklabels([])
    plt.tight_layout()
    save('aits_ch4_gbr_scores', save_it)
    paper = {'cover50': [51.2, 51.3, 50.1, 50.9], 'cover90': [90.0, 90.7, 90.1, 89.5],        # Table 3
             'width50': [1.35, 1.91, 1.52, 1.49], 'width90': [3.29, 4.65, 3.68, 3.62],        # Table 4
             'logs': [1.41, 1.75, 1.53, 1.52], 'crps': [0.56, 0.78, 0.63, 0.61]}              # Table 5
    return {'n': GBR_N, 'f': out, 'paper': {k: dict(zip(names, v)) for k, v in paper.items()}}


# =============================================================================
# 4. PROBABILISTIC DAY-AHEAD FORECASTS OF THE LOAD
# =============================================================================
def load_setup():
    df = g3.load_frame()
    cal = g3.Cal(df)
    y = df['y'].values
    org_all = g3.day_ahead_origins(df, first=ERR_FIRST)
    org = org_all[org_all >= g3.day_ahead_origins(df)[0]]
    return df, cal, y, org_all, org


def linear_design(y, cal, ee, tt):
    """Design of the linear quantile regression: the lags and rolling means of Chapter 3, one-hot hour and weekday,
    holidays, annual Fourier terms and an intercept."""
    X, names = g3.direct_feats(y, cal, ee, tt)
    keep = [i for i, n in enumerate(names) if n not in ('hour', 'weekday')]
    H = np.eye(24)[cal.hour[tt]][:, 1:]
    W = np.eye(7)[cal.dow[tt]][:, 1:]
    return np.column_stack([np.ones(len(tt)), X[:, keep], H, W])


def _windows(y, t):
    """Training issues and targets of the origin t (index of 23:00 of d-1, last observation 11:00 of d-1)."""
    end = t + 1 - ISSUE_GAP
    E = g3.train_issues(end, 24 * TRAIN_DAYS)
    E = E[E - 168 - 48 >= 0]
    ee = np.repeat(E, 24)
    tt = ee + np.tile(np.arange(13, 37), len(E))
    e = end - 1
    return end, ee, tt, e, e + np.arange(13, 37)


def run_point(y, cal, org_all):
    """Point backtests from ERR_FIRST: pooled LightGBM (Chapter 3) and the seasonal naive (lag 168)."""
    def run():
        F = np.zeros((len(org_all), 24))
        S = np.zeros((len(org_all), 24))
        Y = np.zeros((len(org_all), 24))
        m = None
        for k, t in enumerate(org_all):
            end, ee, tt, e, te = _windows(y, t)
            if k % REFIT_DAYS == 0:
                X, _ = g3.direct_feats(y[:end], cal, ee, tt)
                m = g3.lgbm().fit(X, y[tt])
            yy = np.r_[y[:end], np.zeros(40)]
            Xp, _ = g3.direct_feats(yy, cal, np.repeat(e, 24), te)
            F[k] = m.predict(Xp)
            S[k] = y[te - 168]
            Y[k] = y[te]
        return {'F': F, 'S': S, 'Y': Y, 'org': np.asarray(org_all)}
    return _npz('ch4_point', run)


def empirical(P, Y, org_all, org):
    """Quantiles = point forecast + empirical quantiles of the past errors of the same target hour; the errors of the
    target days d-2 back to d-1-ERR_DAYS (day d-1 is not complete at the issue). Also the error matrices used by the
    sample paths."""
    E = Y - P
    pos = {int(t): k for k, t in enumerate(org_all)}
    Q = np.zeros((len(org), 24, len(TAUS)))
    for j, t in enumerate(org):
        k = pos[int(t)]
        lo = max(0, k - 1 - ERR_DAYS)
        past = E[lo:k - 1]                               # target days up to d-2
        Q[j] = P[k][:, None] + np.quantile(past, TAUS, axis=0).T
    return Q


def run_quantile_models(y, cal, org):
    """Linear quantile regression and quantile LightGBM, 19 levels, refit every 28 days."""
    from sklearn.linear_model import QuantileRegressor

    def run():
        QL = np.zeros((len(org), 24, len(TAUS)))
        QG = np.zeros_like(QL)
        ml, mg = None, None
        t0 = time.time()
        for k, t in enumerate(org):
            end, ee, tt, e, te = _windows(y, t)
            if k % REFIT_DAYS == 0:
                X, _ = g3.direct_feats(y[:end], cal, ee, tt)
                Z = linear_design(y[:end], cal, ee, tt)
                mg = [g3.lgbm(objective='quantile', alpha=float(a), **QLGB).fit(X, y[tt]) for a in TAUS]
                ml = [QuantileRegressor(quantile=float(a), alpha=0.0, fit_intercept=False, solver='highs').fit(Z, y[tt])
                      for a in TAUS]
                print(f'   quantile models: origin {k}/{len(org)}, {time.time() - t0:.0f} s', flush=True)
            yy = np.r_[y[:end], np.zeros(40)]
            Xp, _ = g3.direct_feats(yy, cal, np.repeat(e, 24), te)
            Zp = linear_design(yy, cal, np.repeat(e, 24), te)
            QG[k] = np.column_stack([m.predict(Xp) for m in mg])
            QL[k] = np.column_stack([m.predict(Zp) for m in ml])
        return {'QL': QL, 'QG': QG}
    return _npz('ch4_quantile_models', run)


def _net_fit(X, yv, dist, seed):
    """A network with two hidden layers and a distributional output (mean, scale and, for Student-t, the degrees of
    freedom), trained by maximum likelihood on standardised data."""
    import torch
    from torch import nn
    torch.manual_seed(seed)
    np.random.seed(seed)
    torch.set_num_threads(NET.get('threads', 4))
    k = 3 if dist == 't' else 2
    net = nn.Sequential(nn.Linear(X.shape[1], NET['hidden']), nn.ReLU(), nn.Linear(NET['hidden'], NET['hidden']),
                        nn.ReLU(), nn.Linear(NET['hidden'], k))
    opt = torch.optim.Adam(net.parameters(), lr=NET['lr'])
    Xt = torch.tensor(X, dtype=torch.float32)
    Yt = torch.tensor(yv, dtype=torch.float32)
    n = len(Xt)
    for ep in range(NET['epochs']):
        perm = torch.randperm(n)
        for i in range(0, n, NET['batch']):
            b = perm[i:i + NET['batch']]
            o = net(Xt[b])
            mu, sc = o[:, 0], nn.functional.softplus(o[:, 1]) + 1e-3
            if dist == 't':
                nu = 2.0 + nn.functional.softplus(o[:, 2])
                nll = -torch.distributions.StudentT(nu, mu, sc).log_prob(Yt[b]).mean()
            else:
                nll = -torch.distributions.Normal(mu, sc).log_prob(Yt[b]).mean()
            opt.zero_grad()
            nll.backward()
            opt.step()
    net.eval()
    return net


def _net_params(net, X, dist):
    import torch
    from torch import nn
    with torch.no_grad():
        o = net(torch.tensor(X, dtype=torch.float32))
        mu = o[:, 0].numpy()
        sc = (nn.functional.softplus(o[:, 1]) + 1e-3).numpy()
        nu = (2.0 + nn.functional.softplus(o[:, 2])).numpy() if dist == 't' else np.full_like(mu, np.inf)
    return mu, sc, nu


def run_nets(y, cal, org):
    """Gaussian and Student-t outputs; the parameters of the predictive law for every origin and target hour.
    PyTorch and LightGBM ship different OpenMP runtimes, so the networks are trained in a separate process that never
    loads LightGBM."""
    p = os.path.join(CACHE, 'ch4_nets.npz')
    if not os.path.exists(p) and 'lightgbm' in sys.modules:
        import subprocess
        subprocess.run([sys.executable, os.path.abspath(__file__), '--nets'], check=True)
    return _run_nets(y, cal, org)


def _run_nets(y, cal, org):
    def run():
        out = {}
        for dist in ('normal', 't'):
            MU = np.zeros((len(org), 24))
            SC = np.zeros_like(MU)
            NU = np.zeros_like(MU)
            t0 = time.time()
            for k, t in enumerate(org):
                end, ee, tt, e, te = _windows(y, t)
                if k % REFIT_DAYS == 0:
                    X, _ = g3.direct_feats(y[:end], cal, ee, tt)
                    mx, sx = X.mean(0), X.std(0) + 1e-9
                    my, sy = y[tt].mean(), y[tt].std()
                    net = _net_fit((X - mx) / sx, (y[tt] - my) / sy, dist, SEED + k)
                    print(f'   network ({dist}): origin {k}/{len(org)}, {time.time() - t0:.0f} s', flush=True)
                yy = np.r_[y[:end], np.zeros(40)]
                Xp, _ = g3.direct_feats(yy, cal, np.repeat(e, 24), te)
                mu, sc, nu = _net_params(net, (Xp - mx) / sx, dist)
                MU[k], SC[k], NU[k] = my + sy * mu, sy * sc, nu
            out[f'{dist}_mu'], out[f'{dist}_sc'], out[f'{dist}_nu'] = MU, SC, NU
        return out
    return _npz('ch4_nets', run)


def load_forecasts():
    """Every method as a (days, 24, 19) array of quantiles, the observations and the parametric laws."""
    df, cal, y, org_all, org = load_setup()
    P = run_point(y, cal, org_all)
    sel = np.isin(P['org'], org)
    Yall = P['Y']
    Q = {'Seasonal naive + past errors': empirical(P['S'], Yall, org_all, org),
         'LightGBM + past errors': empirical(P['F'], Yall, org_all, org)}
    qm = run_quantile_models(y, cal, org)
    Q['Linear quantile regression'] = qm['QL']
    Q['Quantile LightGBM'] = qm['QG']
    nets = run_nets(y, cal, org)
    law = {'Network, Gaussian output': stats.norm(nets['normal_mu'][..., None], nets['normal_sc'][..., None]),
           'Network, Student-t output': stats.t(nets['t_nu'][..., None], nets['t_mu'][..., None], nets['t_sc'][..., None])}
    for k, L in law.items():
        Q[k] = L.ppf(TAUS)
    Y = Yall[sel]
    return df, y, org, Q, Y, P, nets, org_all


# =============================================================================
# 5. EVALUATION OF THE LOAD FORECASTS
# =============================================================================
def _pit_bins(Y, Qs):
    """Bin of each observation in the quantile grid: 0 below the 0.05 quantile, ..., 19 above the 0.95 quantile."""
    return (Y[..., None] > Qs).sum(-1)


def load_eval():
    df, y, org, Q, Y, P, nets, org_all = load_forecasts()
    out = {'n_days': int(len(org)), 'first': day_str(df.index[org[0] + 1]), 'last': day_str(df.index[org[-1] + 1]),
           'taus': TAUS.tolist(), 'm': {}}
    MW = 1000.0
    Qs = {k: np.sort(v, axis=-1) for k, v in Q.items()}
    cross = {k: float(np.mean(np.any(np.diff(Q[k], axis=-1) < 0, axis=-1))) for k in Q}
    crps = {k: fm.crps_q(Y, Qs[k], TAUS) * MW for k in METHODS}                 # (days, 24), MW
    for k in METHODS:
        q = Qs[k]
        lo, hi = q[..., I90[0]], q[..., I90[1]]
        l5, h5 = q[..., I50[0]], q[..., I50[1]]
        out['m'][k] = {
            'crps': float(crps[k].mean()),
            'pinball': [float(fm.pinball(Y, q[..., j], a).mean() * MW) for j, a in enumerate(TAUS)],
            'cover90': float(np.mean((Y >= lo) & (Y <= hi))), 'cover50': float(np.mean((Y >= l5) & (Y <= h5))),
            'width90': float(np.mean(hi - lo) * MW), 'width50': float(np.mean(h5 - l5) * MW),
            'is90': float(fm.interval_score(Y, lo, hi, 0.1).mean() * MW),
            'median_mae': float(np.mean(np.abs(Y - q[..., 9])) * MW),
            'reliab': [float(np.mean(Y <= q[..., j])) for j in range(len(TAUS))],
            'crps_hour': (crps[k].mean(0)).tolist(), 'crossing': cross[k],
        }
    # PIT: exact for the two networks, bins of the quantile grid otherwise (20 bins of width 0.05)
    pit = {}
    for k in METHODS:
        if k.startswith('Network'):
            d = 'normal' if 'Gaussian' in k else 't'
            L = stats.norm(nets[f'{d}_mu'], nets[f'{d}_sc']) if d == 'normal' else stats.t(nets['t_nu'], nets['t_mu'], nets['t_sc'])
            u = L.cdf(Y)
            pit[k] = np.histogram(u, bins=20, range=(0, 1))[0] / u.size * 20
            out['m'][k]['logs'] = float(-L.logpdf(Y).mean() + np.log(MW))            # log score with y in MW
            if d == 't':
                out['nu_median'] = float(np.median(nets['t_nu']))
        else:
            b = _pit_bins(Y, Qs[k])
            pit[k] = np.bincount(b.ravel(), minlength=20) / b.size * 20
        out['m'][k]['pit'] = pit[k].tolist()
        out['m'][k]['pit_tails'] = float((pit[k][0] + pit[k][-1]) / 20)              # share outside the 90% interval
    # Diebold-Mariano on the daily mean CRPS, quantile LightGBM against each other method (HAC with 6 lags)
    ref = crps['Quantile LightGBM'].mean(1)
    out['dm'] = {k: fm.dm_test(crps[k].mean(1) - ref, h=7) for k in METHODS if k != 'Quantile LightGBM'}
    out['dm_net'] = fm.dm_test(crps['Network, Gaussian output'].mean(1) - crps['Network, Student-t output'].mean(1), h=7)
    out['best'] = min(METHODS, key=lambda k: out['m'][k]['crps'])
    return out, (df, y, org, Qs, Y, P, nets, org_all, crps)


def insample_check():
    """In-sample against out-of-sample coverage of the 0.05-0.95 quantile LightGBM interval, first training window."""
    df, cal, y, org_all, org = load_setup()
    end, ee, tt, e, te = _windows(y, org[0])
    X, _ = g3.direct_feats(y[:end], cal, ee, tt)
    lo = g3.lgbm(objective='quantile', alpha=0.05, **QLGB).fit(X, y[tt])
    hi = g3.lgbm(objective='quantile', alpha=0.95, **QLGB).fit(X, y[tt])
    pt = g3.lgbm().fit(X, y[tt])
    ins = float(np.mean((y[tt] >= lo.predict(X)) & (y[tt] <= hi.predict(X))))
    P = run_point(y, cal, org_all)
    sel = np.isin(P['org'], org[:REFIT_DAYS])
    return {'cover_in': ins, 'width_in': float(np.mean(hi.predict(X) - lo.predict(X)) * 1000),
            'mae_in': float(np.mean(np.abs(y[tt] - pt.predict(X))) * 1000),
            'mae_out': float(np.mean(np.abs(P['Y'][sel] - P['F'][sel])) * 1000), 'n_rows': int(len(tt))}


def fig_load(save_it=True):
    out, (df, y, org, Qs, Y, P, nets, org_all, crps) = load_eval()
    out['insample'] = insample_check()
    M = out['m']
    yy = np.arange(len(METHODS))[::-1]
    cols = [COL[k] for k in METHODS]
    # chart 1: CRPS and coverage of the 90% interval
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    v = [M[k]['crps'] for k in METHODS]
    axs[0].barh(yy, v, color=cols)
    for yi, vi in zip(yy, v):
        axs[0].text(vi + 2, yi, f'{vi:.0f}', va='center', fontsize=9.5)
    axs[0].set_xlim(0, 1.2 * max(v))
    axs[0].set_xlabel('Mean CRPS (MW)')
    c = [100 * M[k]['cover90'] for k in METHODS]
    axs[1].barh(yy, c, color=cols)
    axs[1].axvline(90, color=st.DarkText, ls='--', lw=1.1)
    for yi, ci in zip(yy, c):
        axs[1].text(min(ci, 86) + 0.6, yi + 0.28, f'{ci:.1f}%', va='center', fontsize=9.5)
    axs[1].set_xlim(50, 100)
    axs[1].set_xlabel('Coverage of the central 90% interval (%)')
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels(METHODS)
    plt.tight_layout()
    save('aits_ch4_load_scores', save_it)
    # chart 2: pinball loss by level, relative to quantile LightGBM
    fig, ax = plt.subplots(figsize=(10, 3.4))
    base = np.array(M['Quantile LightGBM']['pinball'])
    for k in METHODS:
        ax.plot(TAUS, np.array(M[k]['pinball']) / base, color=COL[k], marker='o', ms=3, lw=1.5, label=k)
    ax.axhline(1.0, color=st.DarkText, ls=':', lw=1)
    ax.set_xlabel('Quantile level')
    ax.set_ylabel('Relative pinball loss')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch4_load_pinball', save_it)
    # chart 3: PIT histograms
    fig, axs = plt.subplots(2, 3, figsize=(10, 4.6), sharey=True)
    for ax, k in zip(axs.ravel(), METHODS):
        ax.bar(np.arange(20) * 0.05 + 0.025, M[k]['pit'], width=0.05, color=COL[k])
        ax.axhline(1.0, color=st.DarkText, ls='--', lw=1)
        ax.set_title(k, fontsize=10)
        ax.set_ylim(0, 4.0)
    for ax in axs[1]:
        ax.set_xlabel('PIT')
    for ax in axs[:, 0]:
        ax.set_ylabel('Density')
    plt.tight_layout()
    save('aits_ch4_load_pit', save_it)
    # chart 4: reliability of the quantiles
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.plot([0, 1], [0, 1], color=st.DarkText, ls='--', lw=1)
    for k in METHODS:
        ax.plot(TAUS, M[k]['reliab'], color=COL[k], marker='o', ms=3, lw=1.4, label=k)
    ax.set_xlabel('Nominal level of the quantile')
    ax.set_ylabel('Share below the quantile')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch4_load_reliability', save_it)
    # chart 5: CRPS by hour of the forecast day
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for k in METHODS:
        ax.plot(np.arange(24), M[k]['crps_hour'], color=COL[k], marker='o', ms=3, lw=1.4, label=k)
    ax.set_xlabel('Hour of the forecast day (forecast issued at 12:00 of the previous day)')
    ax.set_ylabel('Mean CRPS (MW)')
    ax.set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 23])
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch4_load_hour', save_it)
    out['hour_peak'] = {k: int(np.argmax(M[k]['crps_hour'])) for k in METHODS}
    return out


def fig_fan(save_it=True):
    out, (df, y, org, Qs, Y, P, nets, org_all, crps) = load_eval()
    days = pd.DatetimeIndex([df.index[t + 1] for t in org]).normalize()
    j0 = int(np.where(days == pd.Timestamp(FAN_DAY))[0][0])
    sl = slice(j0, j0 + 7)
    q = Qs['Quantile LightGBM'][sl].reshape(-1, len(TAUS)) * 1000
    obs = Y[sl].ravel() * 1000
    x = pd.date_range(FAN_DAY, periods=7 * 24, freq='h')
    fig, ax = plt.subplots(figsize=(10, 3.5))
    for (a, b), alpha in [((0, 18), 0.30), ((2, 16), 0.45), ((4, 14), 0.65)]:
        ax.fill_between(x, q[:, a], q[:, b], color=st.IDAred, alpha=alpha, lw=0,
                        label=f'{int(round(100 * (TAUS[b] - TAUS[a])))}% interval')
    ax.plot(x, q[:, 9], color=st.IDAred, lw=1.2, label='Median')
    ax.plot(x, obs, color=st.MainBlue, lw=1.2, label='Observed load')
    ax.set_ylabel('Load (MW)')
    st.legend_outside_bottom(ax, ncol=5)
    plt.tight_layout()
    save('aits_ch4_fan', save_it)
    inside = (obs >= q[:, 0]) & (obs <= q[:, 18])
    return {'first': FAN_DAY, 'last': day_str(pd.Timestamp(FAN_DAY) + pd.Timedelta(days=6)),
            'inside90': float(inside.mean()), 'width90_mean': float(np.mean(q[:, 18] - q[:, 0])),
            'width90_min': float(np.min(q[:, 18] - q[:, 0])), 'width90_max': float(np.max(q[:, 18] - q[:, 0]))}


def fig_crossing(save_it=True):
    out, (df, y, org, Qs, Y, P, nets, org_all, crps) = load_eval()
    _, _, _, Q, _, _, _, _ = load_forecasts()
    fig, ax = plt.subplots(figsize=(10, 3.2))
    res = {}
    for k in ['Linear quantile regression', 'Quantile LightGBM']:
        c = np.any(np.diff(Q[k], axis=-1) < 0, axis=-1)                  # (days, 24)
        ax.plot(np.arange(24), 100 * c.mean(0), color=COL[k], marker='o', ms=3, lw=1.5, label=k)
        d = np.diff(Q[k], axis=-1)
        res[k] = {'share': float(c.mean()), 'pairs': float(np.mean(d < 0)),
                  'size_mw': float(-d[d < 0].mean() * 1000) if np.any(d < 0) else 0.0,
                  'crps_unsorted': float(fm.crps_q(Y, Q[k], TAUS).mean() * 1000),
                  'crps_sorted': float(fm.crps_q(Y, np.sort(Q[k], -1), TAUS).mean() * 1000)}
    ax.set_xlabel('Hour of the forecast day')
    ax.set_ylabel('Crossing forecasts (%)')
    ax.set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 23])
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch4_crossing', save_it)
    return res


# =============================================================================
# 6. SAMPLE PATHS: INDEPENDENT HOURS AGAINST WHOLE-DAY ERROR PATHS
# =============================================================================
def energy_score(X, y):
    """Energy score of the sample X (M x d) at y (d): E||X - y|| - 0.5 E||X - X'|| (Gneiting and Raftery 2007)."""
    a = np.linalg.norm(X - y, axis=1).mean()
    D = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=-1)
    return a - 0.5 * D.mean()


def variogram_score(X, y, p=0.5):
    """Variogram score of order p with unit weights (Scheuerer and Hamill 2015)."""
    vy = np.abs(y[:, None] - y[None, :]) ** p
    vx = (np.abs(X[:, :, None] - X[:, None, :]) ** p).mean(0)
    iu = np.triu_indices(len(y), 1)
    return float(((vy - vx)[iu] ** 2).sum())


def fig_paths(save_it=True):
    out, keep = _paths_run()
    _paths_charts(out, keep, save_it)
    return {k: v for k, v in out.items() if k not in ('per_day', 'days')}


def _paths_run():
    """Energy and variogram scores, daily-energy coverage of the two kinds of paths for every forecast day."""
    df, cal, y, org_all, org = load_setup()
    P = run_point(y, cal, org_all)
    E = P['Y'] - P['F']
    pos = {int(t): k for k, t in enumerate(org_all)}
    rng = np.random.default_rng(SEED)
    res = {'ind': [], 'day': []}
    tot = {'ind': [], 'day': []}
    corr_e = []
    keep = None
    for j, t in enumerate(org):
        k = pos[int(t)]
        past = E[max(0, k - 1 - ERR_DAYS):k - 1]
        n = len(past)
        f, yy = P['F'][k], P['Y'][k]
        ind = f + past[rng.integers(0, n, (N_PATHS, 24)), np.arange(24)]          # each hour drawn on its own
        day = f + past[rng.integers(0, n, N_PATHS)]                               # whole past days of errors
        for nm, X in (('ind', ind), ('day', day)):
            res[nm].append((energy_score(X * 1000, yy * 1000), variogram_score(X, yy)))
            s = X.sum(1)
            lo, hi = np.quantile(s, [0.05, 0.95])
            tot[nm].append((lo <= yy.sum() <= hi, hi - lo))
        if j == 0:
            corr_e = np.corrcoef(past.T)
        ds = day_str(df.index[t + 1])
        if ds == FAN_DAY:
            keep = (f, yy, ind[:30], day[:30])
        if FAN_DAY <= ds <= day_str(pd.Timestamp(FAN_DAY) + pd.Timedelta(days=6)):
            KEEP7[ds] = (f, yy, ind[:30], day[:30])
    R = {nm: np.array(v) for nm, v in res.items()}
    T = {nm: np.array(v, dtype=float) for nm, v in tot.items()}
    out = {'es': {nm: float(R[nm][:, 0].mean()) for nm in R}, 'vs': {nm: float(R[nm][:, 1].mean()) for nm in R},
           'cover_total': {nm: float(T[nm][:, 0].mean()) for nm in T},
           'width_total': {nm: float(T[nm][:, 1].mean() * 1000) for nm in T},
           'dm_es': fm.dm_test(R['ind'][:, 0] - R['day'][:, 0], h=7),
           'dm_vs': fm.dm_test(R['ind'][:, 1] - R['day'][:, 1], h=7),
           'corr_adjacent': float(np.mean([corr_e[h, h + 1] for h in range(23)])),
           'corr_0_23': float(corr_e[0, 23]), 'n_paths': N_PATHS,
           'per_day': {nm: np.c_[R[nm], T[nm]] for nm in R}, 'days': [day_str(df.index[t + 1]) for t in org]}
    return out, keep


def _paths_charts(out, keep, save_it=True):
    # chart 1: thirty paths of each kind on the first day of the fan chart
    f, yy, ind, day = keep
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3), sharey=True)
    for ax, X, c, t in [(axs[0], ind, st.Purple, 'Independent hours'), (axs[1], day, st.Forest, 'Whole-day error paths')]:
        for i in range(len(X)):
            ax.plot(np.arange(24), X[i] * 1000, color=c, lw=0.6, alpha=0.6)
        ax.plot(np.arange(24), yy * 1000, color=st.MainBlue, lw=1.8, label='Observed load')
        ax.set_title(t, fontsize=11)
        ax.set_xlabel('Hour of the day')
        ax.set_xticks([0, 6, 12, 18, 23])
    axs[0].set_ylabel('Load (MW)')
    st.legend_outside_bottom(axs[0], ncol=1)
    plt.tight_layout()
    save('aits_ch4_paths_example', save_it)
    # chart 2: the scores
    fig, axs = plt.subplots(1, 3, figsize=(10, 2.9))
    lab = ['Independent\nhours', 'Whole-day\npaths']
    cc = [st.Purple, st.Forest]
    for ax, vals, t, fmt in [(axs[0], [out['es']['ind'], out['es']['day']], 'Energy score (MW)', '{:.0f}'),
                             (axs[1], [out['vs']['ind'], out['vs']['day']], 'Variogram score (p = 0.5)', '{:.3f}'),
                             (axs[2], [100 * out['cover_total']['ind'], 100 * out['cover_total']['day']],
                              'Coverage of the daily energy,\n90% interval (%)', '{:.1f}')]:
        ax.bar([0, 1], vals, color=cc, width=0.6)
        for xi, vi in zip([0, 1], vals):
            ax.text(xi, vi * 1.01, fmt.format(vi), ha='center', va='bottom', fontsize=9.5)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(lab)
        ax.set_title(t, fontsize=10)
        ax.set_ylim(0, 1.18 * max(vals))
    axs[2].axhline(90, color=st.DarkText, ls='--', lw=1)
    plt.tight_layout()
    save('aits_ch4_paths_scores', save_it)


# =============================================================================
# 7. COUNT HEADS ON M5
# =============================================================================
def spl_m5(Y, Q, LT, levels=M5_LEVELS):
    """Scaled pinball loss of M5 Uncertainty: pinball of each level averaged over the 28 days, divided by the in-sample
    mean absolute first difference (from the first non-zero sale). Returns (items, levels)."""
    n = Y.shape[0]
    out = np.zeros((n, len(levels)))
    for i in range(n):
        z = Y[i, :LT]
        nz = np.nonzero(z)[0]
        z = z[nz[0]:] if len(nz) else z
        s = np.mean(np.abs(np.diff(z)))
        for j, u in enumerate(levels):
            out[i, j] = fm.pinball(Y[i, LT:LT + 28], Q[i, :, j], u).mean() / s
    return out


def nb_dispersion(Y, LT, win=364):
    """Negative binomial size r of each product from the training sales: Var = m + m^2 / r around the trailing 28-day
    mean m (method of moments); r = inf (Poisson) when the sales are not overdispersed."""
    r = np.full(Y.shape[0], np.inf)
    cs = np.c_[np.zeros(Y.shape[0]), np.cumsum(Y, axis=1)]
    days = np.arange(LT - win, LT)
    m = (cs[:, days] - cs[:, days - 28]) / 28                    # mean of the 28 days before each day
    z = Y[:, days]
    for i in range(Y.shape[0]):
        ok = m[i] > 0
        if ok.sum() < 30:
            continue
        ex = np.mean((z[i, ok] - m[i, ok]) ** 2) - np.mean(m[i, ok])
        if ex > 0:
            r[i] = np.mean(m[i, ok] ** 2) / ex
    return r


def count_quantiles(mu, r, levels):
    """Quantiles of Poisson (r = inf) or negative binomial laws with mean mu and size r."""
    mu = np.maximum(mu, 1e-6)
    Q = np.zeros(mu.shape + (len(levels),))
    for j, u in enumerate(levels):
        qp = stats.poisson.ppf(u, mu)
        rr = np.broadcast_to(r[:, None], mu.shape) if np.ndim(r) else r
        p = rr / (rr + mu)
        qn = stats.nbinom.ppf(u, np.where(np.isinf(rr), 1e9, rr), np.where(np.isinf(rr), 1 - 1e-9, p))
        Q[..., j] = np.where(np.isinf(rr), qp, qn)
    return Q


def m5_means(Y, cal, price, LT):
    """The two mean forecasts of Chapter 3 used here: the 28-day moving average and the global LightGBM with the
    Tweedie loss (read from the Chapter 3 cache, computed with the Chapter 3 specification if it is missing)."""
    p = os.path.join(CACHE, 'ch3_m5.json')
    if os.path.exists(p):
        with open(p) as fh:
            R = json.load(fh)['F']
        return np.array(R['Global LightGBM, Tweedie loss']), np.array(R['Moving average (28 days)'])
    n = Y.shape[0]
    days = np.arange(400, LT)
    X, names, it, dd = g3.m5_features(Y, cal, price, days)
    ok = ~np.isnan(X[:, names.index('price')])
    Xt, _, _, _ = g3.m5_features(Y, cal, price, np.arange(LT, LT + g3.M5_H))
    m = g3.lgbm(objective='tweedie', n_estimators=1200, learning_rate=0.03, num_leaves=127, min_child_samples=100,
                tweedie_variance_power=1.1)
    m.fit(X[ok], Y[it[ok], dd[ok]], categorical_feature=[names.index('item')])
    mu = np.clip(m.predict(Xt).reshape(n, g3.M5_H), 0, None)
    return mu, np.repeat(Y[:, LT - 28:LT].mean(axis=1, keepdims=True), g3.M5_H, axis=1)


def fig_m5(save_it=True):
    sales, cal, prices = g3.m5_data()
    Y, cal, price = g3.m5_long(sales, cal, prices)
    n, T = Y.shape
    LT = g3.M5_TRAIN_END
    test = Y[:, LT:LT + 28]
    mu, ma = m5_means(Y, cal, price, LT)
    rev = np.nansum(Y[:, LT - 28:LT] * np.nan_to_num(price[:, LT - 28:LT]), axis=1)
    w = rev / rev.sum()
    r = nb_dispersion(Y, LT)
    inf = np.full(n, np.inf)
    Q = {'Empirical quantiles, last 28 days': np.repeat(np.quantile(Y[:, LT - 28:LT], M5_LEVELS, axis=1).T[:, None, :], 28, 1),
         'Poisson around the 28-day mean': count_quantiles(ma, inf, M5_LEVELS),
         'Negative binomial around the 28-day mean': count_quantiles(ma, r, M5_LEVELS),
         'Poisson around LightGBM (Tweedie)': count_quantiles(mu, inf, M5_LEVELS),
         'Negative binomial around LightGBM (Tweedie)': count_quantiles(mu, r, M5_LEVELS)}
    names = list(Q)
    S = {k: spl_m5(Y, v, LT) for k, v in Q.items()}
    wspl = {k: float(np.sum(w[:, None] * S[k]) / len(M5_LEVELS)) for k in names}
    by_level = {k: (w[:, None] * S[k]).sum(0).tolist() for k in names}
    cover = {k: float(np.mean((test >= Q[k][..., 1]) & (test <= Q[k][..., 7]))) for k in names}   # 0.025-0.975
    cols = [st.Amber, st.Teal, st.Forest, st.Purple, st.IDAred]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    yy = np.arange(len(names))[::-1]
    v = [wspl[k] for k in names]
    axs[0].barh(yy, v, color=cols)
    for yi, vi in zip(yy, v):
        axs[0].text(vi + 0.002, yi, f'{vi:.4f}', va='center', fontsize=9)
    axs[0].set_xlim(0, 1.3 * max(v))
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels(names, fontsize=9)
    axs[0].set_xlabel('WSPL, 823 products (revenue weights)')
    for k, c in zip(names, cols):
        axs[1].plot(np.arange(len(M5_LEVELS)), by_level[k], color=c, marker='o', ms=3, lw=1.4)
    axs[1].set_xticks(np.arange(len(M5_LEVELS)))
    axs[1].set_xticklabels([f'{u:g}' for u in M5_LEVELS], fontsize=8)
    axs[1].set_xlabel('Quantile level')
    axs[1].set_ylabel('Weighted SPL')
    plt.tight_layout()
    save('aits_ch4_m5_spl', save_it)
    # randomised PIT (Czado, Gneiting and Held 2009) of the two heads around the LightGBM mean
    rng = np.random.default_rng(SEED)
    fig, axs = plt.subplots(1, 2, figsize=(10, 2.9), sharey=True)
    pits = {}
    for ax, (k, rr), c in zip(axs, [('Poisson around LightGBM (Tweedie)', inf), ('Negative binomial around LightGBM (Tweedie)', r)],
                              [st.Purple, st.IDAred]):
        m_ = np.maximum(mu, 1e-6)
        if np.all(np.isinf(rr)):
            Fy, Fy1 = stats.poisson.cdf(test, m_), stats.poisson.cdf(test - 1, m_)
        else:
            RR = np.broadcast_to(rr[:, None], m_.shape)
            pp = np.where(np.isinf(RR), 1 - 1e-9, RR / (RR + m_))
            RR = np.where(np.isinf(RR), 1e9, RR)
            Fy, Fy1 = stats.nbinom.cdf(test, RR, pp), stats.nbinom.cdf(test - 1, RR, pp)
        u = Fy1 + rng.random(test.shape) * (Fy - Fy1)
        h = np.histogram(u, bins=10, range=(0, 1))[0] / u.size * 10
        pits[k] = h.tolist()
        ax.bar(np.arange(10) * 0.1 + 0.05, h, width=0.1, color=c)
        ax.axhline(1.0, color=st.DarkText, ls='--', lw=1)
        ax.set_title(k, fontsize=10)
        ax.set_xlabel('Randomised PIT')
    axs[0].set_ylabel('Density')
    plt.tight_layout()
    save('aits_ch4_m5_pit', save_it)
    return {'wspl': wspl, 'by_level': by_level, 'cover95': cover, 'pit': pits, 'n_items': int(n),
            'share_overdispersed': float(np.mean(np.isfinite(r))), 'r_median': float(np.median(r[np.isfinite(r)])),
            'first_test': str(cal['date'][LT]), 'last_test': str(cal['date'][LT + 27]), 'levels': M5_LEVELS.tolist()}


# =============================================================================
# 8. MAIN
# =============================================================================
STEPS = [('pinball', fig_pinball), ('proper', fig_proper), ('gbr', fig_gbr), ('load', fig_load), ('fan', fig_fan),
         ('crossing', fig_crossing), ('paths', fig_paths), ('m5', fig_m5)]

if __name__ == '__main__':
    if sys.argv[1:] == ['--nets']:                        # the networks alone (see run_nets)
        _df, _cal, _y, _oa, _org = load_setup()
        _run_nets(_y, _cal, _org)
        sys.exit(0)
    st.apply()
    only = sys.argv[1:]
    path = os.path.join(HERE, 'ch4_numbers.json')
    N = json.load(open(path)) if os.path.exists(path) else {}
    for k, f in STEPS:
        if only and k not in only:
            continue
        print('==', k, flush=True)
        N[k] = f()
    N['worked_crps'] = worked_crps()
    with open(path, 'w') as fh:
        json.dump(N, fh, indent=1, default=float)
    print('saved', path)
