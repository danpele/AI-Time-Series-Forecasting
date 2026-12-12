"""
generate_all_charts.py -- charts and numbers of Chapter 7 (AITS): neural basis expansion and MLP forecasters
(N-BEATS, N-HiTS and TiDE)
============================================================================================================
The networks are trained by ch7_nets.py (one cache file per task in Quantlets/Ch_07/cache); this script only reads
the caches, scores the forecasts and draws the charts. A step whose caches are missing is skipped (its numbers keep
their previous values in ch7_numbers.json, or stay absent).
  * bases     -- the trend (polynomial) and seasonality (Fourier) bases of the interpretable N-BEATS, H = 48;
  * m4        -- the N-BEATS ensemble on the 414 hourly series of M4 (Oreshkin et al. 2020): sMAPE, MASE and OWA of
                 the 36 members and of the median ensembles (generic, interpretable, both) against the statistical
                 benchmarks of Chapter 2, the global LightGBM of Chapter 3 and the published M4 results; the example
                 series H344; the stack outputs of the generic and the interpretable networks; ensemble size;
  * ett       -- ETTm2 (Zhou et al. 2021): the data and its splits; multi-rate sampling and hierarchical interpolation
                 on a real input window; N-HiTS against N-BEATS at the horizons 96, 192, 336 and 720 (Challu et al.
                 2023); the stack outputs of N-HiTS; the configuration search on the validation split; cost;
  * tide      -- TiDE (Das et al. 2023) on ETTm2 and ETTh1 at the same horizons (three seeds), against N-HiTS and the
                 published results;
  * load      -- N-BEATS-I, N-HiTS and TiDE on the day-ahead protocol of Chapters 3-6 for the Romanian hourly load,
                 against the seasonal naive, the pooled LightGBM of Chapter 3 and the networks of Chapter 6; DM tests;
                 the trend and seasonality stacks of N-BEATS-I on the load.
Output: charts/aits_ch7_*.pdf/.png, Quantlets/Ch_07/ch7_numbers.json
Run:  python3 Quantlets/Ch_07/generate_all_charts.py [step ...]
AI for Time Series Forecasting - Daniel Traian PELE
"""

import importlib.util
import json
import math
import os
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
if 'torch' not in sys.modules:
    # no PyTorch in this process (the networks are trained by ch7_nets.py): an empty module named torch, so that
    # fm_core skips its deep parts (as in Chapter 6)
    import types as _types
    _torch = _types.ModuleType('torch')
    _torch.Tensor = type('Tensor', (), {})
    sys.modules['torch'] = _torch
import aits_style as st                                            # noqa: E402
import fm_core as fm                                               # noqa: E402
from aits_data import DATA_DIR                                     # noqa: E402

warnings.filterwarnings('ignore')
CACHE = os.path.join(HERE, 'cache')
NUMBERS = os.path.join(HERE, 'ch7_numbers.json')

# --- settings of the trained networks (ch7_nets.py) -----------------------------------------------------------------
M4_H, M4_M = 48, 24
M4_LOSSES = ['smape', 'mape', 'mase']
M4_MULTS = [2, 3, 4, 5, 6, 7]
M4_EXAMPLE = 'H344'                    # the series of Figure 2 of Oreshkin et al. (2020)
ETT_H = [96, 192, 336, 720]
NHITS_KERNELS = [(2, 2, 2), (4, 4, 4), (8, 8, 8), (8, 4, 1), (16, 8, 1)]
NHITS_RATIOS = [(168, 24, 1), (24, 12, 1), (180, 60, 1), (40, 20, 1), (64, 8, 1)]
# the long-horizon protocol (Zhou et al. 2021; Challu et al. 2023; Das et al. 2023): ETTm2 is cut to its first 20
# months (57,600 rows) and split 12 / 4 / 4 months; ETTh1 likewise (14,400 rows)
SPLITS = {'nhits': {'ETTm2': ('rows', 34560, 46080, 57600)},
          'tide': {'ETTm2': ('rows', 34560, 46080, 57600), 'ETTh1': ('rows', 8640, 11520, 14400)}}
TIDE_L = 720
LOAD_MODELS = ['nbeats_i', 'nhits', 'tide']

# --- published results -----------------------------------------------------------------------------------------------
# M4 Hourly, official results (sheet "Point Forecasts-Frequency" of the M4 repository; Chapter 2): sMAPE, MASE, OWA
# (Chapter 2, PUBLISHED and PUB_TOP); only the OWA of the winner is used
M4_PUB = {'Smyl (ES-RNN), M4 winner': (None, None, 0.440), 'Naive2': (18.383, 2.395, 1.000)}
NAIVE2 = (18.383, 2.395)
# long-horizon tables of the papers (MSE, MAE), filled from the cited tables
PUB = {   # Challu et al. (2023), Table 1 (multivariate setting); Das et al. (2023), Table 2
    'nhits_nhits': {96: (0.176, 0.255), 192: (0.245, 0.305), 336: (0.295, 0.346), 720: (0.401, 0.413)},
    'nhits_nbeats': {96: (0.184, 0.263), 192: (0.273, 0.337), 336: (0.309, 0.355), 720: (0.411, 0.425)},
    'tide_tide_ETTh1': {96: (0.375, 0.398), 192: (0.412, 0.422), 336: (0.435, 0.433), 720: (0.454, 0.465)},
    'tide_nhits_ETTh1': {96: (0.378, 0.393), 192: (0.427, 0.436), 336: (0.458, 0.484), 720: (0.472, 0.561)},
    'tide_tide_ETTm2': {96: (0.161, 0.251), 192: (0.215, 0.289), 336: (0.267, 0.326), 720: (0.352, 0.383)},
    'tide_nhits_ETTm2': {96: (0.176, 0.255), 192: (0.245, 0.305), 336: (0.295, 0.346), 720: (0.401, 0.413)},
    'tide_dlinear_ETTm2': {96: (0.167, 0.260), 192: (0.224, 0.303), 336: (0.281, 0.342), 720: (0.397, 0.421)},
    'tide_dlinear_ETTh1': {96: (0.375, 0.399), 192: (0.412, 0.420), 336: (0.439, 0.443), 720: (0.501, 0.490)},
}

COL = {'G': st.MainBlue, 'I': st.IDAred, 'GI': st.Forest, 'nhits': st.IDAred, 'nbeats': st.MainBlue,
       'tide': st.Forest, 'snaive': st.Amber, 'lgb': st.Purple, 'rnn': st.Orange, 'tcn': st.Teal,
       'nbeats_i': st.MainBlue, 'pub': st.DarkText}
NAMES = {'nbeats_i': 'N-BEATS-I', 'nhits': 'N-HiTS', 'tide': 'TiDE', 'snaive': 'Seasonal naive (168)',
         'lgb': 'LightGBM (Chapter 3)', 'rnn': 'RNN (Chapter 6)', 'gru': 'GRU (Chapter 6)', 'tcn': 'TCN (Chapter 6)',
         'lstm': 'LSTM (Chapter 6)', 'deepar': 'DeepAR (Chapter 6)', 'mlp': 'MLP (Chapter 6)'}


def save(name, save_it=True):
    st.check_no_grey(plt.gcf())
    if save_it:
        st.save_fig(name)
    else:
        plt.show()
        plt.close()


def cache(name):
    p = os.path.join(CACHE, name + '.npz')
    if not os.path.exists(p):
        return None
    z = np.load(p, allow_pickle=False)
    return {k: z[k] for k in z.files}


def have(*names):
    return all(os.path.exists(os.path.join(CACHE, n + '.npz')) for n in names)


class Missing(Exception):
    pass


def need(*names):
    miss = [n for n in names if not have(n)]
    if miss:
        raise Missing(', '.join(miss[:3]) + (' ...' if len(miss) > 3 else ''))


def boot_mean_ci(d, B=5000, seed=2026):
    """Mean of d over series and a percentile bootstrap interval (series resampled)."""
    rng = np.random.default_rng(seed)
    d = np.asarray(d, float)
    m = d[rng.integers(0, len(d), (B, len(d)))].mean(1)
    return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


# =============================================================================
# 1. THE BASES OF THE INTERPRETABLE N-BEATS
# =============================================================================
def trend_basis(n, H, p):
    t = np.arange(n) / H
    return np.stack([t ** i for i in range(p + 1)])


def season_basis(n, H):
    t = np.arange(n) / H
    K = int(math.floor(H / 2 - 1))
    return np.stack([np.ones(n)] + [np.cos(2 * np.pi * i * t) for i in range(1, K + 1)] +
                    [np.sin(2 * np.pi * i * t) for i in range(1, K + 1)])


def fig_bases(save_it=True):
    H = M4_H
    T, S = trend_basis(H, H, 2), season_basis(H, H)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    for i, c in zip(range(3), [st.MainBlue, st.IDAred, st.Forest]):
        axs[0].plot(np.arange(1, H + 1), T[i], color=c, lw=1.8, label=f'$t^{i}$')
    axs[0].set_xlabel('Forecast step $h$ (hours)')
    axs[0].set_title('Trend basis, $t = (h-1)/H$, degree 2')
    for i, c in zip([1, 2, 24], [st.MainBlue, st.IDAred, st.Purple]):
        k = i if i <= 23 else i - 23
        lab = f'$\\cos(2\\pi {k} t)$' if i <= 23 else f'$\\sin(2\\pi {k} t)$'
        axs[1].plot(np.arange(1, H + 1), S[i], color=c, lw=1.6, label=lab)
    axs[1].set_xlabel('Forecast step $h$ (hours)')
    axs[1].set_title('Seasonality basis (three of its rows)')
    for ax in axs:
        ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=3, frameon=False)
    plt.tight_layout()
    save('aits_ch7_bases', save_it)
    return {'H': H, 'p': 2, 'n_trend': int(T.shape[0]), 'n_season': int(S.shape[0]), 'K': int((S.shape[0] - 1) // 2)}


# =============================================================================
# 2. M4 HOURLY: THE N-BEATS ENSEMBLE
# =============================================================================
def m4_data():
    tr = pd.read_csv(os.path.join(DATA_DIR, 'm4', 'Hourly-train.csv'))
    te = pd.read_csv(os.path.join(DATA_DIR, 'm4', 'Hourly-test.csv'))
    ids = tr.iloc[:, 0].tolist()
    series = [r[~np.isnan(r)] for r in tr.iloc[:, 1:].values.astype(float)]
    return ids, series, te.iloc[:, 1:].values.astype(float)


def m4_member_keys():
    return [(k, l, m) for k in ('G', 'I') for l in M4_LOSSES for m in M4_MULTS]


def m4_scores(series, test, F):
    sc = np.array([np.mean(np.abs(s[M4_M:] - s[:-M4_M])) for s in series])[:, None]
    sm = 200 * np.abs(test - F) / (np.abs(test) + np.abs(F))
    ms = np.abs(test - F) / sc
    return sm, ms


def summary(sm, ms):
    a, b = float(sm.mean()), float(ms.mean())
    return {'sMAPE': a, 'MASE': b, 'OWA': 0.5 * (a / NAIVE2[0] + b / NAIVE2[1])}


def m4_benchmarks():
    """Forecasts of the statistical benchmarks (Chapter 2) and of the global LightGBM with MASE scaling (Chapter 3),
    kept in cache/ch7_m4_benchmarks.npz (made once from the caches of Chapters 2 and 3 in data/m4/_cache)."""
    p = os.path.join(CACHE, 'ch7_m4_benchmarks.npz')
    names = ['Naive2', 'sNaive', 'Theta', 'ETS', 'ARIMA', 'LightGBM (Chapter 3)']
    if not have('ch7_m4_benchmarks'):
        c = os.path.join(DATA_DIR, 'm4', '_cache')
        R = json.load(open(os.path.join(c, 'm4_hourly_forecasts.json')))
        F = {k: np.array([r['f'][k] for r in R]) for k in ('Naive2', 'sNaive', 'Theta')}
        F['ETS'] = np.array([r['ETS'] for r in R])
        F['ARIMA'] = np.array([r['ARIMA'] for r in R])
        F['LightGBM (Chapter 3)'] = np.array(json.load(open(os.path.join(c, 'ch3_m4_lgb_MASE_scale.json'))))
        np.savez_compressed(p, **{f'b{i}': F[k] for i, k in enumerate(names)})
    z = cache('ch7_m4_benchmarks')
    return {k: z[f'b{i}'].astype(float) for i, k in enumerate(names)}


def fig_m4(save_it=True):
    keys = m4_member_keys()
    need(*[f'ch7_m4_{k}_{l}_{m}' for k, l, m in keys])
    ids, series, test = m4_data()
    Z = {kk: cache(f'ch7_m4_{kk[0]}_{kk[1]}_{kk[2]}') for kk in keys}
    F = {kk: z['F'].astype(float) for kk, z in Z.items()}
    ens = {'G': np.median([F[k] for k in keys if k[0] == 'G'], 0),
           'I': np.median([F[k] for k in keys if k[0] == 'I'], 0),
           'GI': np.median([F[k] for k in keys], 0)}
    B = m4_benchmarks()
    out = {'n': len(series), 'members': {}, 'ens': {}, 'bench': {}, 'pub': {}}
    for kk in keys:
        out['members']['_'.join(map(str, kk))] = summary(*m4_scores(series, test, F[kk]))
    for k, f in ens.items():
        out['ens'][k] = summary(*m4_scores(series, test, f))
    for k, f in B.items():
        out['bench'][k] = summary(*m4_scores(series, test, f))
    for k, v in M4_PUB.items():
        out['pub'][k] = dict(zip(('sMAPE', 'MASE', 'OWA'), v))
    mem = pd.DataFrame(out['members']).T
    out['mem_stats'] = {k: {'min': float(mem.loc[[i for i in mem.index if i[0] == k], 'OWA'].min()),
                            'max': float(mem.loc[[i for i in mem.index if i[0] == k], 'OWA'].max()),
                            'median': float(mem.loc[[i for i in mem.index if i[0] == k], 'OWA'].median())}
                        for k in 'GI'}
    out['by_loss'] = {k: {l: float(np.mean([out['members'][f'{k}_{l}_{m}']['OWA'] for m in M4_MULTS]))
                          for l in M4_LOSSES} for k in 'GI'}
    out['by_mult'] = {k: [float(np.mean([out['members'][f'{k}_{l}_{m}']['OWA'] for l in M4_LOSSES]))
                          for m in M4_MULTS] for k in 'GI'}
    # paired comparisons over the series: sMAPE of the G+I ensemble against ARIMA and LightGBM
    smE, msE = m4_scores(series, test, ens['GI'])
    out['pair'] = {}
    for k in ('ARIMA', 'LightGBM (Chapter 3)', 'ETS'):
        smB, msB = m4_scores(series, test, B[k])
        d = smE.mean(1) - smB.mean(1)
        dm = msE.mean(1) - msB.mean(1)
        out['pair'][k] = {'smape': boot_mean_ci(d), 'mase': boot_mean_ci(dm),
                          'share_better': float(np.mean(d < 0))}
    # ensemble size: OWA of the median of k members drawn at random (both kinds), 200 draws per size
    rng = np.random.default_rng(2026)
    sizes = [1, 2, 3, 6, 9, 12, 18, 24, 36]
    allF = np.stack([F[k] for k in keys])
    curve = []
    for s in sizes:
        v = []
        for _ in range(200 if s < 36 else 1):
            idx = rng.choice(len(keys), s, replace=False)
            v.append(summary(*m4_scores(series, test, np.median(allF[idx], 0)))['OWA'])
        curve.append((s, float(np.mean(v)), float(np.percentile(v, 5)), float(np.percentile(v, 95))))
    out['size_curve'] = curve
    out['npar'] = {k: int(Z[(k, 'smape', 7)]['npar']) for k in 'GI'}
    out['npar_G2'] = int(Z[('G', 'smape', 2)]['npar'])
    out['secs'] = {k: float(np.mean([Z[kk]['secs'] for kk in keys if kk[0] == k])) for k in 'GI'}

    # --- chart: OWA of the ensembles, the members and the benchmarks
    fig, ax = plt.subplots(figsize=(10, 3.9))
    rows = [('N-BEATS-G+I, median of 36', out['ens']['GI']['OWA'], COL['GI']),
            ('N-BEATS-G, median of 18', out['ens']['G']['OWA'], COL['G']),
            ('N-BEATS-I, median of 18', out['ens']['I']['OWA'], COL['I']),
            ('Smyl (ES-RNN), M4 winner', M4_PUB['Smyl (ES-RNN), M4 winner'][2], st.DarkText),
            ('LightGBM (Chapter 3)', out['bench']['LightGBM (Chapter 3)']['OWA'], st.Purple),
            ('ARIMA', out['bench']['ARIMA']['OWA'], st.Teal),
            ('sNaive', out['bench']['sNaive']['OWA'], st.Amber),
            ('ETS', out['bench']['ETS']['OWA'], st.Orange),
            ('Theta', out['bench']['Theta']['OWA'], st.Crimson)]
    yy = np.arange(len(rows))[::-1]
    ax.barh(yy, [r[1] for r in rows], color=[r[2] for r in rows], height=0.62)
    for yi, r in zip(yy, rows):
        ax.text(r[1] + 0.01, yi, f'{r[1]:.3f}', va='center', fontsize=10)
    ax.axvline(1.0, color=st.DarkText, ls='--', lw=1.0, label='Naive2 = 1')
    ax.set_yticks(yy)
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlim(0, 1.12)
    ax.set_xlabel('OWA on the 414 hourly series of M4 (Naive2 = 1; lower is better)')
    st.legend_outside_bottom(ax, ncol=2, y=-0.2)
    plt.tight_layout()
    save('aits_ch7_m4_scores', save_it)

    # --- chart: the example series with the forecasts of the ensembles
    j = ids.index(M4_EXAMPLE)
    s = series[j]
    nh = 7 * 24
    fig, ax = plt.subplots(figsize=(10, 3.4))
    x0 = np.arange(len(s) - nh, len(s))
    x1 = np.arange(len(s), len(s) + M4_H)
    ax.plot(x0, s[-nh:], color=st.DarkText, lw=1.4, label='Training data (last 7 days)')
    ax.plot(x1, test[j], color=st.DarkText, lw=1.4, ls=':', label='Test data')
    ax.plot(x1, ens['G'][j], color=COL['G'], lw=1.6, label='N-BEATS-G (median of 18)')
    ax.plot(x1, ens['I'][j], color=COL['I'], lw=1.6, label='N-BEATS-I (median of 18)')
    ax.plot(x1, B['Naive2'][j], color=st.Amber, lw=1.3, ls='--', label='Naive2')
    ax.axvline(len(s) - 0.5, color=st.MainBlue, ls='--', lw=0.8)
    ax.set_xlabel(f'Hour of series {M4_EXAMPLE} (M4 Hourly)')
    ax.set_ylabel('Value')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch7_m4_example', save_it)
    out['example'] = {'id': M4_EXAMPLE, 'n': int(len(s)),
                      'smape': {k: float(np.mean(200 * np.abs(test[j] - f[j]) / (np.abs(test[j]) + np.abs(f[j]))))
                                for k, f in (('G', ens['G']), ('I', ens['I']), ('Naive2', B['Naive2']))}}

    # --- chart: interpretable decomposition of the example (median over the 18 members of each part)
    PI = np.stack([Z[k]['parts'][j] for k in keys if k[0] == 'I'])          # (18, 3, H): level, trend, seasonality
    lev, tr_, se_ = np.median(PI[:, 0], 0), np.median(PI[:, 1], 0), np.median(PI[:, 2], 0)
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.0))
    h = np.arange(1, M4_H + 1)
    axs[0].plot(h, test[j], color=st.DarkText, lw=1.2, ls=':', label='Test data')
    axs[0].plot(h, ens['I'][j], color=COL['I'], lw=1.6, label='Forecast')
    axs[0].set_title('Forecast')
    axs[1].plot(h, lev + tr_, color=st.MainBlue, lw=1.8, label='Level + trend stack')
    axs[1].set_title('Level + trend stack')
    axs[2].plot(h, se_, color=st.Forest, lw=1.6, label='Seasonality stack')
    axs[2].axhline(0, color=st.DarkText, lw=0.6, ls='--')
    axs[2].set_title('Seasonality stack')
    for ax in axs:
        ax.set_xlabel('Forecast step $h$ (hours)')
    st.fig_legend_bottom(fig, ncol=4, y=0.0)
    plt.tight_layout(rect=(0, 0.08, 1, 1))
    save('aits_ch7_m4_decomp', save_it)
    # share of the variance of the forecast carried by the seasonality stack, over all series (median member)
    PIall = np.median(np.stack([Z[k]['parts'] for k in keys if k[0] == 'I']), 0)   # (n, 3, H)
    var_s = PIall[:, 2].var(1)
    var_f = (PIall.sum(1)).var(1)
    out['decomp'] = {'trend_range': float(np.ptp(lev + tr_)), 'season_range': float(np.ptp(se_)),
                     'level': float(lev[0]), 'share_season_median': float(np.median(var_s / np.maximum(var_f, 1e-9)))}

    # --- chart: partial sums of the generic stacks for the example (doubly residual stacking)
    # parts_ex: the example series of ch7_nets.py (H344 first); (31, H): level, then the 30 stacks
    PG = np.median(np.stack([Z[k]['parts_ex'][0] for k in keys if k[0] == 'G']), 0)
    cum = np.cumsum(PG, 0)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.2))
    for i, c in zip([0, 1, 5, 30], [st.Amber, st.Purple, st.MainBlue, st.IDAred]):
        lab = 'Last observed value' if i == 0 else f'After {i} stack' + ('s' if i > 1 else '')
        axs[0].plot(h, cum[i], color=c, lw=1.5, label=lab)
    axs[0].plot(h, test[j], color=st.DarkText, lw=1.2, ls=':', label='Test data')
    axs[0].set_xlabel('Forecast step $h$ (hours)')
    axs[0].set_title('Partial forecasts')
    contrib = np.abs(PG[1:]).mean(1)
    axs[1].bar(np.arange(1, 31), contrib, color=st.MainBlue)
    axs[1].set_xlabel('Stack $s$ of N-BEATS-G')
    axs[1].set_title('Mean absolute stack forecast')
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=3, frameon=False)
    plt.tight_layout()
    save('aits_ch7_m4_stacks', save_it)
    out['stacks'] = {'top5_share': float(np.sort(contrib)[::-1][:5].sum() / contrib.sum()),
                     'first': float(contrib[0]), 'last': float(contrib[-1])}

    # --- chart: OWA against the size of the ensemble; OWA by loss and by look-back
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    c = np.array(curve)
    axs[0].fill_between(c[:, 0], c[:, 2], c[:, 3], color=st.MainBlue, alpha=0.3, label='5% to 95% of the draws')
    axs[0].plot(c[:, 0], c[:, 1], 'o-', color=st.MainBlue, lw=1.6, ms=4, label='mean over 200 draws')
    axs[0].set_xlabel('Members in the median ensemble')
    axs[0].set_ylabel('OWA')
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    for k in 'GI':
        axs[1].plot([m * M4_H for m in M4_MULTS], out['by_mult'][k], 'o-', color=COL[k], lw=1.6, ms=4,
                    label=f'N-BEATS-{k}, mean over the 3 losses')
    axs[1].set_xlabel('Look-back $L$ (hours)')
    axs[1].set_ylabel('OWA of a single member')
    axs[1].set_xticks([m * M4_H for m in M4_MULTS])
    axs[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=1, frameon=False)
    plt.tight_layout()
    save('aits_ch7_m4_ensemble', save_it)
    return out


# =============================================================================
# 3. ETT: DATA, MULTI-RATE SAMPLING, N-HiTS AGAINST N-BEATS
# =============================================================================
def ett_frame(name):
    return pd.read_csv(os.path.join(DATA_DIR, 'ett', name + '.csv'), parse_dates=['date'])


def ett_split(name, splits):
    """Rows of the training, validation and test parts and the standardisation of every channel (training part)."""
    df = ett_frame(name)
    Y = df.iloc[:, 1:].values.astype(float).T
    N = Y.shape[1]
    if splits[0] == 'rows':
        n_tr, n_va, n_te = splits[1], splits[2] - splits[1], splits[3] - splits[2]
        N = splits[3]
    else:
        n_tr, n_te = int(N * splits[0]), int(N * splits[2])
        n_va = N - n_tr - n_te
    mu, sd = Y[:, :n_tr].mean(1), Y[:, :n_tr].std(1)
    return dict(df=df, Y=Y, n_tr=n_tr, n_va=n_va, n_te=n_te, N=N, mu=mu, sd=sd, cols=list(df.columns[1:]))


def fig_ett_data(save_it=True):
    D = ett_split('ETTm2', SPLITS['nhits']['ETTm2'])
    df = D['df'].iloc[:D['N']]                               # the first 20 months: the rows of the protocol
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ot = df['OT'].values
    w = 96                                                   # daily means for the chart
    xs = df['date'].values[::w][:len(ot) // w]
    ys = ot[:len(ot) // w * w].reshape(-1, w).mean(1)
    ax.plot(xs, ys, color=st.MainBlue, lw=1.0, label='Oil temperature (OT), daily mean')
    b1, b2 = df['date'].iloc[D['n_tr']], df['date'].iloc[D['n_tr'] + D['n_va']]
    ax.axvline(b1, color=st.IDAred, ls='--', lw=1.2, label='End of training (12 months)')
    ax.axvline(b2, color=st.Forest, ls='--', lw=1.2, label='End of validation (4 months)')
    ax.set_ylabel('Degrees Celsius')
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b %Y'))
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch7_ett_data', save_it)
    T = ett_split('ETTh1', SPLITS['tide']['ETTh1'])
    return {'n': int(len(df)), 'n_file': int(len(D['df'])), 'first': str(df['date'].iloc[0].date()), 'last': str(df['date'].iloc[-1].date()),
            'n_tr': D['n_tr'], 'n_va': D['n_va'], 'n_te': D['n_te'], 'channels': D['cols'],
            'end_train': str(b1.date()), 'end_val': str(b2.date()),
            'ot_min': float(ot.min()), 'ot_max': float(ot.max()),
            'h1_n': int(len(T['df'])), 'h1_used': int(T['N']), 'h1_end': str(T['df']['date'].iloc[T['N'] - 1].date()),
            'h1_first': str(T['df']['date'].iloc[0].date()),
            'h1_last': str(T['df']['date'].iloc[-1].date())}


def fig_pool(save_it=True):
    """Multi-rate sampling and hierarchical interpolation on a real input window of ETTm2 (no training): the window
    of L = 5H = 480 points before a test origin, max-pooled with kernels 8 and 2; a forecast of H = 96 steps
    represented by H / r knots (r = 24 and 12), interpolated linearly."""
    D = ett_split('ETTm2', SPLITS['nhits']['ETTm2'])
    z = (D['Y'][D['cols'].index('OT')] - D['mu'][-1]) / D['sd'][-1]
    H, L = 96, 480
    s = D['n_tr'] + D['n_va'] + 2000
    x, y = z[s - L:s], z[s:s + H]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    t = np.arange(-L, 0)
    axs[0].plot(t, x, color=st.DarkText, lw=0.9, label='Input, $L = 480$')
    for k, c in ((8, st.IDAred), (32, st.MainBlue)):
        xp = x.reshape(-1, k).max(1)
        axs[0].step(t[::k] + k, xp, where='pre', color=c, lw=1.4, label=f'MaxPool, kernel $k = {k}$')
    axs[0].set_xlabel('Step before the forecast origin (15 minutes)')
    axs[0].set_title('Multi-rate sampling')
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=3, frameon=False)
    hh = np.arange(H)
    axs[1].plot(hh, y, color=st.DarkText, lw=1.0, label='Target, $H = 96$')
    for r, c in ((24, st.IDAred), (8, st.MainBlue)):
        kn = np.linspace(0, H - 1, H // r)
        val = np.interp(kn, hh, y)
        axs[1].plot(hh, np.interp(hh, kn, val), color=c, lw=1.5, label=f'{H // r} knots, $r = {r}$')
        axs[1].plot(kn, val, 'o', color=c, ms=3.5)
    axs[1].set_xlabel('Forecast step $h$ (15 minutes)')
    axs[1].set_title('Hierarchical interpolation')
    axs[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=3, frameon=False)
    for ax in axs:
        ax.set_ylabel('OT, standardised')
    plt.tight_layout()
    save('aits_ch7_pool', save_it)
    # approximation error of the knots alone (linear interpolation through the true values)
    err = {}
    for r in (24, 12, 8, 4, 1):
        kn = np.linspace(0, H - 1, max(H // r, 2))
        err[r] = float(np.abs(np.interp(hh, kn, np.interp(kn, hh, y)) - y).mean())
    return {'H': H, 'L': L, 'interp_mae': err}


def ett_results():
    need(*[f'ch7_ett_ETTm2_{m}_{h}' for m in ('nhits', 'nbeats') for h in ETT_H])
    return {(m, h): cache(f'ch7_ett_ETTm2_{m}_{h}') for m in ('nhits', 'nbeats') for h in ETT_H}


def fig_ett(save_it=True):
    R = ett_results()
    out = {'h': ETT_H, 'm': {}}
    for (m, h), r in R.items():
        out['m'][f'{m}_{h}'] = {'mse': float(r['test_mse']), 'mae': float(r['test_mae']), 'val_mae': float(r['val_mae']),
                                'npar': int(r['npar']), 'secs': float(r['secs']), 'kernels': r['kernels'].tolist(),
                                'ratios': r['ratios'].tolist(), 'seed': int(r['seed']), 'best': int(r['best']),
                                'trials_mse_min': float(r['trials_test_mse'].min()),
                                'trials_mse_max': float(r['trials_test_mse'].max()),
                                'n_trials': int(len(r['trials_val'])),
                                'rank_val_test': float(pd.Series(r['trials_val']).corr(pd.Series(r['trials_test_mse']),
                                                                                       method='spearman'))}
    for h in ETT_H:
        a, b = out['m'][f'nhits_{h}'], out['m'][f'nbeats_{h}']
        out['m'][f'gain_{h}'] = {'mse': 100 * (1 - a['mse'] / b['mse']), 'mae': 100 * (1 - a['mae'] / b['mae']),
                                 'npar': 100 * (1 - a['npar'] / b['npar'])}
    out['avg_gain_mse'] = float(np.mean([out['m'][f'gain_{h}']['mse'] for h in ETT_H]))
    # --- chart: test MSE and MAE by horizon, with the published values
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    for ax, k in zip(axs, ('mse', 'mae')):
        for m in ('nhits', 'nbeats'):
            ax.plot(ETT_H, [out['m'][f'{m}_{h}'][k] for h in ETT_H], 'o-', color=COL[m], lw=1.7, ms=5,
                    label={'nhits': 'N-HiTS', 'nbeats': 'N-BEATS'}[m] + ' (this chapter)')
            pk = f'nhits_{m}'
            if pk in PUB:
                ax.plot(ETT_H, [PUB[pk][h][0 if k == 'mse' else 1] for h in ETT_H], 's--', color=COL[m], lw=1.2,
                        ms=4, mfc='none', label={'nhits': 'N-HiTS', 'nbeats': 'N-BEATS'}[m] + ', reported')
        ax.set_xscale('log')
        ax.set_xticks(ETT_H)
        ax.set_xticklabels([str(h) for h in ETT_H])
        ax.minorticks_off()
        ax.set_xlabel('Horizon $H$ (steps of 15 minutes)')
        ax.set_ylabel(f'Test {k.upper()} (standardised)')
    st.fig_legend_bottom(fig, ncol=2, y=0.0)
    plt.tight_layout(rect=(0, 0.13, 1, 1))
    save('aits_ch7_ett_scores', save_it)

    # --- chart: the stack outputs of N-HiTS and the forecast of N-BEATS, H = 720
    D = ett_split('ETTm2', SPLITS['nhits']['ETTm2'])
    io = D['cols'].index('OT')
    mu, sd = D['mu'][io], D['sd'][io]
    h = 720
    rn, rb = R[('nhits', h)], R[('nbeats', h)]
    s0 = int(rn['ex_start'])
    yobs = D['Y'][io, s0 - 2 * h:s0 + h]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3), gridspec_kw={'width_ratios': [1.25, 1]})
    t = np.arange(-2 * h, h) / 96
    axs[0].plot(t, yobs, color=st.DarkText, lw=0.8, label='Observed OT')
    axs[0].plot(np.arange(h) / 96, mu + sd * rn['ex'], color=COL['nhits'], lw=1.4, label='N-HiTS')
    axs[0].plot(np.arange(h) / 96, mu + sd * rb['ex'], color=st.Teal, lw=1.2, label='N-BEATS')
    axs[0].axvline(0, color=st.MainBlue, ls='--', lw=0.8)
    axs[0].set_xlabel('Days from the forecast origin')
    axs[0].set_ylabel('Degrees Celsius')
    axs[0].set_title('Forecast of 720 steps (7.5 days)')
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=3, frameon=False)
    P = rn['parts']
    labs = [f'Stack {i + 1} ($k = {k}$, $r = {r}$)' for i, (k, r) in enumerate(zip(rn['kernels'], rn['ratios']))]
    for i, c in enumerate([st.MainBlue, st.Forest, st.IDAred]):
        axs[1].plot(np.arange(h) / 96, sd * P[i], color=c, lw=1.3, label=labs[i])
    axs[1].axhline(0, color=st.DarkText, lw=0.5, ls='--')
    axs[1].set_xlabel('Days from the forecast origin')
    axs[1].set_ylabel('Degrees Celsius')
    axs[1].set_title('Stack outputs of N-HiTS')
    axs[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    plt.tight_layout()
    save('aits_ch7_nhits_stacks', save_it)
    out['example'] = {'start': str(D['df']['date'].iloc[s0]), 'range': [float(sd * np.ptp(P[i])) for i in range(3)],
                      'knots': [int(max(h // r, 1)) for r in rn['ratios']], 'kernels': rn['kernels'].tolist(),
                      'ratios': rn['ratios'].tolist()}

    # --- chart: the configuration search (validation MAE against test MSE of each draw)
    fig, axs = plt.subplots(1, 4, figsize=(10, 2.9))
    for ax, h in zip(axs, ETT_H):
        r = R[('nhits', h)]
        ax.scatter(r['trials_val'], r['trials_test_mse'], s=14, color=st.MainBlue, label='N-HiTS draw')
        b = int(r['best'])
        ax.scatter([r['trials_val'][b]], [r['trials_test_mse'][b]], s=50, marker='*', color=st.IDAred,
                   label='chosen on validation', zorder=3)
        rb_ = R[('nbeats', h)]
        ax.scatter(rb_['trials_val'], rb_['trials_test_mse'], s=12, marker='x', color=st.Forest, label='N-BEATS seed')
        ax.set_title(f'$H = {h}$')
        ax.set_xlabel('Validation MAE')
        ax.locator_params(axis='x', nbins=3)
    axs[0].set_ylabel('Test MSE')
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.12, 1, 1))
    save('aits_ch7_ett_search', save_it)

    # --- chart: size and training time by horizon
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.1))
    for m in ('nhits', 'nbeats'):
        axs[0].plot(ETT_H, [out['m'][f'{m}_{h}']['npar'] / 1e6 for h in ETT_H], 'o-', color=COL[m], lw=1.6,
                    label={'nhits': 'N-HiTS', 'nbeats': 'N-BEATS'}[m])
        axs[1].plot(ETT_H, [out['m'][f'{m}_{h}']['secs'] for h in ETT_H], 'o-', color=COL[m], lw=1.6,
                    label={'nhits': 'N-HiTS', 'nbeats': 'N-BEATS'}[m])
    axs[0].set_ylabel('Weights (millions)')
    axs[1].set_ylabel('Training time (seconds)')
    for ax in axs:
        ax.set_xlabel('Horizon $H$')
        ax.set_xticks(ETT_H)
    st.fig_legend_bottom(fig, ncol=2, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch7_ett_cost', save_it)
    return out


# =============================================================================
# 4. TiDE ON ETTm2 AND ETTh1
# =============================================================================
def fig_tide(save_it=True):
    need(*[f'ch7_ett_{d}_tide_{h}' for d in ('ETTm2', 'ETTh1') for h in ETT_H])
    out = {'m': {}}
    for d in ('ETTm2', 'ETTh1'):
        for h in ETT_H:
            r = cache(f'ch7_ett_{d}_tide_{h}')
            out['m'][f'{d}_{h}'] = {'mse': float(r['test_mse'].mean()), 'mae': float(r['test_mae'].mean()),
                                    'mse_min': float(r['test_mse'].min()), 'mse_max': float(r['test_mse'].max()),
                                    'mae_min': float(r['test_mae'].min()), 'mae_max': float(r['test_mae'].max()),
                                    'epochs': float(r['epochs'].mean()), 'secs': float(r['secs'].mean()),
                                    'npar': int(r['npar'])}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    for ax, d in zip(axs, ('ETTh1', 'ETTm2')):
        m = [out['m'][f'{d}_{h}']['mse'] for h in ETT_H]
        lo = [out['m'][f'{d}_{h}']['mse_min'] for h in ETT_H]
        hi = [out['m'][f'{d}_{h}']['mse_max'] for h in ETT_H]
        ax.errorbar(ETT_H, m, yerr=[np.subtract(m, lo), np.subtract(hi, m)], fmt='o-', color=COL['tide'], lw=1.7,
                    ms=5, capsize=3, label='TiDE, mean of 3 seeds (this chapter)')
        if f'tide_tide_{d}' in PUB:
            ax.plot(ETT_H, [PUB[f'tide_tide_{d}'][h][0] for h in ETT_H], 's--', color=COL['tide'], mfc='none',
                    lw=1.2, ms=4, label='TiDE, reported')
        if f'tide_nhits_{d}' in PUB:
            ax.plot(ETT_H, [PUB[f'tide_nhits_{d}'][h][0] for h in ETT_H], 'd--', color=COL['nhits'], mfc='none',
                    lw=1.2, ms=4, label='N-HiTS, reported by Das et al.')
        if d == 'ETTm2' and have('ch7_ett_ETTm2_nhits_96'):
            ax.plot(ETT_H, [float(cache(f'ch7_ett_ETTm2_nhits_{h}')['test_mse']) for h in ETT_H], 'o-',
                    color=COL['nhits'], lw=1.3, ms=4, label='N-HiTS (this chapter)')
        ax.set_xscale('log')
        ax.set_xticks(ETT_H)
        ax.set_xticklabels([str(h) for h in ETT_H])
        ax.minorticks_off()
        ax.set_title(d)
        ax.set_xlabel('Horizon $H$')
        ax.set_ylabel('Test MSE (standardised)')
    st.fig_legend_bottom(fig, ncol=2, y=0.0)
    plt.tight_layout(rect=(0, 0.17, 1, 1))
    save('aits_ch7_tide_scores', save_it)
    # example forecast of TiDE, ETTm2, H = 720
    D = ett_split('ETTm2', SPLITS['tide']['ETTm2'])
    io = D['cols'].index('OT')
    r = cache('ch7_ett_ETTm2_tide_720')
    s0, h = int(r['ex_start']), 720
    fig, ax = plt.subplots(figsize=(10, 3.2))
    t = np.arange(-TIDE_L, h) / 96
    ax.plot(t, D['Y'][io, s0 - TIDE_L:s0 + h], color=st.DarkText, lw=0.8, label='Observed OT')
    for i, c in enumerate([st.Forest, st.MainBlue, st.IDAred]):
        ax.plot(np.arange(h) / 96, D['mu'][io] + D['sd'][io] * r['ex'][i], color=c, lw=1.1,
                label=f'TiDE, seed {i + 1}')
    ax.axvline(0, color=st.MainBlue, ls='--', lw=0.8)
    ax.set_xlabel('Days from the forecast origin (look-back $L = 720$, horizon $H = 720$)')
    ax.set_ylabel('Degrees Celsius')
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch7_tide_example', save_it)
    out['example_start'] = str(D['df']['date'].iloc[s0])
    return out


# =============================================================================
# 5. THE ROMANIAN LOAD
# =============================================================================
def g6_module():
    spec = importlib.util.spec_from_file_location('aits_ch6_charts', os.path.join(HERE, '..', 'Ch_06',
                                                                                    'generate_all_charts.py'))
    g6 = importlib.util.module_from_spec(spec)
    sys.modules['aits_ch6_charts'] = g6
    spec.loader.exec_module(g6)
    return g6


LOAD_BENCH = ['snaive', 'lgb', 'rnn', 'tcn', 'deepar']


def load_bench():
    """The day-ahead origins, the observed load (GW), the MASE scales and the forecasts of the benchmarks of Chapters
    3 and 6 on the same origins, kept in cache/ch7_load_bench.npz (made once from the Chapter 6 backtest)."""
    if not have('ch7_load_bench'):
        g6 = g6_module()
        df, y, org, org_all, Y, F, P = g6.load_forecasts()
        days = pd.DatetimeIndex([df.index[t + 1] for t in org]).normalize()
        np.savez_compressed(os.path.join(CACHE, 'ch7_load_bench.npz'), org=org, Y=Y, sc=g6.mase_scales(y, org),
                            days=np.array([str(d.date()) for d in days]), **{f'F_{k}': F[k] for k in LOAD_BENCH})
    z = cache('ch7_load_bench')
    return z['org'], z['Y'], z['sc'], pd.DatetimeIndex(z['days']), {k: z[f'F_{k}'] for k in LOAD_BENCH}


def fig_load(save_it=True):
    need(*[f'ch7_load_{m}' for m in LOAD_MODELS])
    org, Y, sc, days, F = load_bench()
    for m in LOAD_MODELS:
        r = cache(f'ch7_load_{m}')
        assert np.array_equal(r['org'], org)
        F[m] = r['F']
    order = LOAD_BENCH + LOAD_MODELS
    dmae = {k: np.abs(Y - F[k]).mean(1) * 1000 for k in order}
    out = {'n_days': int(len(org)), 'first': str(days[0].date()), 'last': str(days[-1].date()),
           'order': order, 'm': {}, 'dm_lgb': {}, 'dm_snaive': {}, 'dm_rnn': {}}
    for k in order:
        e = Y - F[k]
        out['m'][k] = {'mae': float(np.abs(e).mean() * 1000), 'rmse': float(np.sqrt((e ** 2).mean()) * 1000),
                       'mase': float(np.mean(np.abs(e).mean(1) / sc)), 'mae_hour': (np.abs(e).mean(0) * 1000).tolist()}
    for k in LOAD_MODELS:
        r = cache(f'ch7_load_{k}')
        out['m'][k].update(npar=int(r['npar']), secs=float(r['secs'].mean()), steps=float(r['steps'].mean()),
                           n_refits=int(len(r['secs'])))
        out['dm_lgb'][k] = fm.dm_test(dmae[k] - dmae['lgb'], h=7)
        out['dm_lgb'][k]['p_bonf'] = float(min(1.0, 3 * out['dm_lgb'][k]['p']))
        out['dm_snaive'][k] = fm.dm_test(dmae[k] - dmae['snaive'], h=7)
        out['dm_rnn'][k] = fm.dm_test(dmae[k] - dmae['rnn'], h=7)
    ens = np.mean([F[k] for k in LOAD_MODELS], 0)
    ed = np.abs(Y - ens).mean(1) * 1000
    out['ens'] = {'mae': float(ed.mean()), 'dm_lgb': fm.dm_test(ed - dmae['lgb'], h=7)}
    # chart: MAE and RMSE of every method
    yy = np.arange(len(order))[::-1]
    cols = [COL.get(k, st.MainBlue) for k in order]
    cols = [st.Amber, st.Purple, st.Orange, st.Teal, st.Crimson, st.MainBlue, st.IDAred, st.Forest]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    for ax, key, lab in [(axs[0], 'mae', 'MAE (MW)'), (axs[1], 'rmse', 'RMSE (MW)')]:
        v = [out['m'][k][key] for k in order]
        ax.barh(yy, v, color=cols)
        for yi, vi in zip(yy, v):
            ax.text(vi + 0.01 * max(v), yi, f'{vi:.0f}', va='center', fontsize=9.5)
        ax.set_xlim(0, 1.15 * max(v))
        ax.set_xlabel(lab)
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels([NAMES[k] for k in order])
    plt.tight_layout()
    save('aits_ch7_load_scores', save_it)
    # chart: the N-BEATS-I stacks on the load, averaged by hour of the target day, and one example day
    PI = cache('ch7_load_nbeats_i')['parts'][:, :, 12:36] * 1000           # (days, 3, 24) MW: level, trend, season
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    hrs = np.arange(24)
    axs[0].plot(hrs, PI[:, 2].mean(0), color=st.Forest, lw=1.8, label='Seasonality stack, mean')
    axs[0].fill_between(hrs, np.percentile(PI[:, 2], 10, 0), np.percentile(PI[:, 2], 90, 0), color=st.Forest,
                        alpha=0.3, label='10% to 90% of the days')
    axs[0].plot(hrs, PI[:, 1].mean(0), color=st.MainBlue, lw=1.8, label='Trend stack, mean')
    axs[0].fill_between(hrs, np.percentile(PI[:, 1], 10, 0), np.percentile(PI[:, 1], 90, 0), color=st.MainBlue,
                        alpha=0.3)
    axs[0].axhline(0, color=st.DarkText, lw=0.5, ls='--')
    axs[0].set_xlabel('Hour of the forecast day')
    axs[0].set_ylabel('Contribution (MW)')
    axs[0].set_title('Stack outputs over all forecast days')
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    j0 = int(np.where(days == pd.Timestamp('2026-10-05'))[0][0]) if (days == pd.Timestamp('2026-10-05')).any() else len(days) // 2
    sl = slice(j0, j0 + 7)
    x = np.arange(7 * 24) / 24
    axs[1].plot(x, Y[sl].ravel() * 1000, color=st.DarkText, lw=1.4, label='Observed load')
    axs[1].plot(x, F['nbeats_i'][sl].ravel() * 1000, color=st.MainBlue, lw=1.2, label='N-BEATS-I')
    axs[1].plot(x, F['nhits'][sl].ravel() * 1000, color=st.IDAred, lw=1.2, label='N-HiTS')
    axs[1].plot(x, F['tide'][sl].ravel() * 1000, color=st.Forest, lw=1.2, label='TiDE')
    axs[1].set_xlabel(f'Days from {days[j0].strftime("%d %B %Y").lstrip("0")}')
    axs[1].set_ylabel('Load (MW)')
    axs[1].set_title('A week of day-ahead forecasts')
    axs[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    plt.tight_layout()
    save('aits_ch7_load_stacks', save_it)
    out['week'] = {'first': str(days[j0].date()), 'mae': {k: float(np.abs(Y[sl] - F[k][sl]).mean() * 1000)
                                                          for k in ['lgb'] + LOAD_MODELS}}
    out['stacks'] = {'season_range': float(np.ptp(PI[:, 2].mean(0))), 'trend_range': float(np.ptp(PI[:, 1].mean(0))),
                     'trend_sd': float(PI[:, 1].mean(1).std()), 'season_peak_hour': int(np.argmax(PI[:, 2].mean(0))),
                     'season_trough_hour': int(np.argmin(PI[:, 2].mean(0)))}
    return out


# =============================================================================
# 6. WORKED NUMBERS (no data)
# =============================================================================
def worked():
    """Weight counts of one generic N-BEATS block and of the N-HiTS blocks (formula of the slides)."""
    def block(n_in, width, layers, n_b, n_f):
        return n_in * width + width + (layers - 1) * (width * width + width) + width * n_b + n_b + width * n_f + n_f
    L, H = 7 * 48, 48
    g = block(L, 512, 4, L, H)
    L2, H2 = 3600, 720
    nb = block(L2, 512, 2, L2, H2)
    z = cache('ch7_ett_ETTm2_nhits_720')                         # the configuration chosen on validation at 720
    kr = list(zip(z['kernels'], z['ratios'])) if z is not None else [(8, 180), (4, 60), (1, 1)]
    nh = [block(math.ceil(L2 / int(k)), 512, 2, L2, max(H2 // int(r), 1)) for k, r in kr]
    return {'g_block': g, 'g_net': 30 * g, 'L': L, 'H': H, 'nb720_block': nb, 'nh720_blocks': nh,
            'nh720_total': int(sum(nh)), 'nb720_total': 3 * nb}


# =============================================================================
# MAIN
# =============================================================================
STEPS = [('bases', fig_bases), ('m4', fig_m4), ('ett_data', fig_ett_data), ('pool', fig_pool), ('ett', fig_ett),
         ('tide', fig_tide), ('load', fig_load)]

if __name__ == '__main__':
    st.apply()
    only = sys.argv[1:]
    N = json.load(open(NUMBERS)) if os.path.exists(NUMBERS) else {}
    for k, f in STEPS:
        if only and k not in only:
            continue
        print('==', k, flush=True)
        try:
            N[k] = f()
        except Missing as e:
            plt.close('all')
            print(f'   skipped {k}: cache missing ({e})')
    N['worked'] = worked()
    N['pub'] = {k: {str(h): list(v) for h, v in d.items()} for k, d in PUB.items()}
    with open(NUMBERS, 'w') as fh:
        json.dump(N, fh, indent=1, default=float)
    print('saved', NUMBERS)
