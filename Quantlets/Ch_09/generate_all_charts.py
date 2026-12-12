"""
generate_all_charts.py -- charts and numbers of Chapter 9 (AITS): linear and mixer models and the long-horizon
benchmark debate
=================================================================================================================
The networks are trained by ch9_nets.py (one cache file per task in Quantlets/Ch_09/cache); the Chapter 7 and 8 caches
give the reference rows (N-BEATS, N-HiTS, TiDE, PatchTST, iTransformer, Autoformer) on the same splits and test
windows. This script reads the caches, scores the forecasts and draws the charts. A step whose caches are missing is
skipped (its numbers keep their previous values in ch9_numbers.json, or stay absent).
  * worked    -- a DLinear decomposition by hand, the parameter counts of the linear and mixer models, the windows
                 dropped by a test loader with drop_last, the periods of a TimesNet fold;
  * ett_data  -- ETTh1 and ETTm2 with the 12/4/4-month splits and the level of the oil temperature in each split;
  * debate    -- DLinear, Repeat and the Autoformer of Chapter 8 on ETTm2 (the comparison of Zeng et al. 2023);
  * decomp    -- the trend and remainder of one DLinear window and the two parts of its forecast;
  * linear    -- Linear, NLinear and DLinear (five seeds) against Table 2 of Zeng et al. (2023); the weights of
                 DLinear; the closed-form least-squares map (Toner and Darlow 2024); RLinear (RevIN);
  * tsmixer   -- TSMixer (three seeds) against Table 3 of Chen et al. (2023), with and without RevIN;
  * timesnet  -- the FFT periods of one window and its 2D fold; TimesNet against Table 13 of Wu et al. (2023);
                 the dependence of its forecasts on the test batch;
  * lookback  -- DLinear and NLinear against the look-back window L; DLinear at L = 96 against the DLinear column
                 of Table 13 of Wu et al. (2023);
  * droplast  -- test MSE when the last incomplete test batch is dropped, against the batch size (the design of
                 Table 2 of Qiu et al. 2024);
  * compare   -- all models of Chapters 7, 8 and 9 on ETTh1 and ETTm2; Diebold-Mariano tests against the
                 least-squares map; seed spread; size and training time; an example forecast.
Output: charts/aits_ch9_*.pdf/.png, Quantlets/Ch_09/ch9_numbers.json
Run:  python3 Quantlets/Ch_09/generate_all_charts.py [step ...]
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402
import matplotlib.dates                                            # noqa: E402
import matplotlib.ticker                                           # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import aits_style as st                                            # noqa: E402
from aits_data import DATA_DIR                                     # noqa: E402
from scipy import stats                                            # noqa: E402

warnings.filterwarnings('ignore')
CACHES = {n: os.path.join(HERE, '..', f'Ch_{n:02d}', 'cache') for n in (7, 8, 9)}   # trained networks by chapter
NUMBERS = os.path.join(HERE, 'ch9_numbers.json')

# --- settings of the trained networks (ch9_nets.py) -----------------------------------------------------------------
ETT_H = [96, 192, 336, 720]
DATASETS = ['ETTh1', 'ETTm2']
ROWS = {'ETTh1': (8640, 11520, 14400), 'ETTm2': (34560, 46080, 57600)}
STEP = {'ETTh1': 'hours', 'ETTm2': 'quarter-hours'}
LIN_MODELS = ['linear', 'nlinear', 'dlinear', 'rlinear']
LIN_SEEDS = [2021, 2022, 2023, 2024, 2025]
TSM_SEEDS = [2021, 2022, 2023]
LOOKBACK_L = [24, 48, 96, 192, 336, 504, 720]
LOOKBACK = {'dlinear': [96, 192, 336, 720], 'nlinear': [96, 720]}
BATCHES = [1, 32, 64, 128, 256, 512]

# --- published results (MSE, MAE), from the cited tables -------------------------------------------------------------
PUB = {   # Zeng et al. (2023), Table 2 (L = 336; Repeat: the last value); Chen et al. (2023), Table 3 (L = 512);
          # Wu et al. (2023), Table 13 (L = 96), TimesNet and the DLinear column of that table
    'linear_ETTh1': {96: (0.375, 0.397), 192: (0.418, 0.429), 336: (0.479, 0.476), 720: (0.624, 0.592)},
    'linear_ETTm2': {96: (0.168, 0.262), 192: (0.232, 0.308), 336: (0.320, 0.373), 720: (0.413, 0.435)},
    'nlinear_ETTh1': {96: (0.374, 0.394), 192: (0.408, 0.415), 336: (0.429, 0.427), 720: (0.440, 0.453)},
    'nlinear_ETTm2': {96: (0.167, 0.255), 192: (0.221, 0.293), 336: (0.274, 0.327), 720: (0.368, 0.384)},
    'dlinear_ETTh1': {96: (0.375, 0.399), 192: (0.405, 0.416), 336: (0.439, 0.443), 720: (0.472, 0.490)},
    'dlinear_ETTm2': {96: (0.167, 0.260), 192: (0.224, 0.303), 336: (0.281, 0.342), 720: (0.397, 0.421)},
    'repeat_ETTh1': {96: (1.295, 0.713), 192: (1.325, 0.733), 336: (1.323, 0.744), 720: (1.339, 0.756)},
    'repeat_ETTm2': {96: (0.266, 0.328), 192: (0.340, 0.371), 336: (0.412, 0.410), 720: (0.521, 0.465)},
    'tsmixer_ETTh1': {96: (0.361, 0.392), 192: (0.404, 0.418), 336: (0.420, 0.431), 720: (0.463, 0.472)},
    'tsmixer_ETTm2': {96: (0.163, 0.252), 192: (0.216, 0.290), 336: (0.268, 0.324), 720: (0.420, 0.422)},
    'timesnet_ETTh1': {96: (0.384, 0.402), 192: (0.436, 0.429), 336: (0.491, 0.469), 720: (0.521, 0.500)},
    'timesnet_ETTm2': {96: (0.187, 0.267), 192: (0.249, 0.309), 336: (0.321, 0.351), 720: (0.408, 0.403)},
    'dlinear96_ETTh1': {96: (0.386, 0.400), 192: (0.437, 0.432), 336: (0.481, 0.459), 720: (0.519, 0.516)},
    'dlinear96_ETTm2': {96: (0.193, 0.292), 192: (0.284, 0.362), 336: (0.369, 0.427), 720: (0.554, 0.522)},
    'dlinear_Weather': {96: (0.176, 0.237), 192: (0.220, 0.282), 336: (0.265, 0.319), 720: (0.323, 0.362)},
    'repeat_Weather': {96: (0.259, 0.254), 192: (0.309, 0.292), 336: (0.377, 0.338), 720: (0.465, 0.394)},
}
# Qiu et al. (2024), Table 2: test MSE on ETTh2 (L = 512, H = 336) with the last incomplete test batch dropped
PUB_TFB = {'batch': [1, 32, 64, 128, 256, 512], 'PatchTST': [0.4203, 0.4138, 0.3999, 0.3750, 0.3561, 0.3483],
           'DLinear': [0.4874, 0.4831, 0.4726, 0.4539, 0.4360, 0.4251],
           'FEDformer': [0.4120, 0.4084, 0.4022, 0.3921, 0.3825, 0.3736]}
TSM_HP = {'ETTh1': {96: (1e-4, 6, 0.9, 512), 192: (1e-3, 4, 0.9, 256), 336: (1e-3, 4, 0.9, 256),
                    720: (1e-3, 2, 0.9, 64)},
          'ETTm2': {96: (1e-3, 8, 0.9, 256), 192: (1e-4, 1, 0.9, 256), 336: (1e-4, 8, 0.9, 512),
                    720: (1e-4, 8, 0.1, 256)}}

COL = {'dlinear': st.IDAred, 'nlinear': st.MainBlue, 'linear': st.Forest, 'rlinear': st.Teal, 'ols': st.DarkText,
       'olsn': st.Amber,
       'tsmixer': st.Purple, 'timesnet': st.Orange, 'patchtst': st.Crimson, 'itrans': '#7EA6E0',
       'autoformer': st.Forest, 'nhits': st.Amber, 'nbeats': st.Teal, 'tide': st.Amber, 'repeat': st.Amber,
       'snaive': st.Teal}
NAMES = {'linear': 'Linear', 'nlinear': 'NLinear', 'dlinear': 'DLinear', 'rlinear': 'RLinear (RevIN)',
         'ols': 'Least squares', 'olsn': 'Least squares, last value removed', 'tsmixer': 'TSMixer', 'timesnet': 'TimesNet', 'patchtst': 'PatchTST (Ch. 8)',
         'itrans': 'iTransformer (Ch. 8)', 'autoformer': 'Autoformer (Ch. 8)', 'nhits': 'N-HiTS (Ch. 7)',
         'nbeats': 'N-BEATS (Ch. 7)', 'tide': 'TiDE (Ch. 7)', 'repeat': 'Repeat', 'snaive': 'Seasonal naive'}


def save(name, save_it=True):
    st.check_no_grey(plt.gcf())
    if save_it:
        st.save_fig(name)
    else:
        plt.show()
        plt.close()


def have(*names, ch=9):
    """The cached results of the trained networks of chapter ch (Quantlets/Ch_0ch/cache)."""
    return all(os.path.exists(os.path.join(CACHES[ch], n + '.npz')) for n in names)


def cache(name, ch=9):
    if not have(name, ch=ch):
        return None
    z = np.load(os.path.join(CACHES[ch], name + '.npz'), allow_pickle=False)
    return {k: z[k] for k in z.files}


class Missing(Exception):
    pass


def need(*names, ch=9):
    miss = [n for n in names if not have(n, ch=ch)]
    if miss:
        raise Missing(', '.join(miss[:3]) + (f' and {len(miss) - 3} more' if len(miss) > 3 else ''))


def key(d, m, h, L=None, s=None):
    """Cache name of a model: Chapter 9 (lin, tsm, tnet), Chapter 8 (patchtst, itrans, autoformer) or Chapter 7."""
    if m in LIN_MODELS:
        return f'ch9_lin_{d}_{m}_{h}_L{L or 336}_s{s or LIN_SEEDS[0]}'
    if m == 'tsmixer':
        return f'ch9_tsm_{d}_{h}_s{s or TSM_SEEDS[0]}'
    if m == 'tsmixer_norev':
        return f'ch9_tsm_{d}_{h}_s{TSM_SEEDS[0]}_norev'
    if m == 'timesnet':
        return f'ch9_tnet_{d}_{h}_s2021'
    if m in ('patchtst', 'itrans', 'autoformer'):
        return f'ch8_ett_{d}_{m}_{h}'
    return f'ch7_ett_{d}_{m}_{h}'


CH = {'patchtst': 8, 'itrans': 8, 'autoformer': 8, 'nhits': 7, 'nbeats': 7, 'tide': 7}


def get(d, m, h, L=None, s=None):
    return cache(key(d, m, h, L, s), ch=CH.get(m, 9))


def seeds_of(m):
    return LIN_SEEDS if m in LIN_MODELS else TSM_SEEDS if m == 'tsmixer' else [None]


def seed_runs(d, m, h, L=None):
    """The cached runs of every seed of a model (only those that exist)."""
    rs = [get(d, m, h, L, s) for s in seeds_of(m)]
    return [r for r in rs if r is not None]


def mse_of(d, m, h, what='test_mse'):
    """Test MSE (or MAE) of a model: the mean over the cached seeds (Chapter 7 TiDE: over its three seeds)."""
    if m in ('repeat', 'snaive', 'ols', 'olsn'):
        b = cache(f'ch9_base_{d}')
        return None if b is None else float(b[f'{m}_{h}_{"mse" if what == "test_mse" else "mae"}'])
    rs = seed_runs(d, m, h)
    return float(np.mean([np.mean(r[what]) for r in rs])) if rs else None


def dm_test(d, h=1):
    """Diebold-Mariano test of E[d] = 0 for the loss differential d: HAC variance with h - 1 lags (rectangular kernel,
    Bartlett if negative), Harvey-Leybourne-Newbold correction, t(T - 1) reference. Two-sided p-value."""
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    T = len(d)
    dc = d - d.mean()

    def hac(q, bartlett):
        v = dc @ dc / T
        for k in range(1, q + 1):
            w = 1 - k / (q + 1) if bartlett else 1.0
            v += 2 * w * (dc[k:] @ dc[:-k]) / T
        return v
    v = hac(h - 1, False)
    if v <= 0:
        v = hac(max(h - 1, 1), True)
    dm = d.mean() / np.sqrt(v / T)
    hln = np.sqrt((T + 1 - 2 * h + h * (h - 1) / T) / T) * dm
    return {'T': T, 'dbar': float(d.mean()), 'hln': float(hln), 'p': float(2 * stats.t.sf(abs(hln), T - 1))}


def drop_last(se_w, B):
    """Test MSE when a sequential test loader with batch size B drops its last incomplete batch: the mean of the
    window MSEs of the first B * floor(N / B) windows."""
    n = len(se_w) // B * B
    return float(np.mean(se_w[:n]))


def xlog(ax, xs, label):
    ax.set_xscale('log')
    ax.set_xticks(xs)
    ax.set_xticklabels([str(x) for x in xs])
    ax.minorticks_off()
    ax.set_xlabel(label)


def ett_frame(name):
    df = pd.read_csv(os.path.join(DATA_DIR, 'ett', name + '.csv'), parse_dates=['date'])
    return df.iloc[:ROWS[name][2]].reset_index(drop=True)


def standardised(name):
    """The 7 channels (rows) standardised with the mean and standard deviation of the training split."""
    df = ett_frame(name)
    Y = df.iloc[:, 1:].values.astype(float).T
    a = ROWS[name][0]
    return (Y - Y[:, :a].mean(1, keepdims=True)) / Y[:, :a].std(1, keepdims=True), df


def ma_np(x, k=25):
    """Centred moving average with the ends padded by repetition (the decomposition of DLinear)."""
    p = (k - 1) // 2
    z = np.concatenate([np.repeat(x[:1], p), x, np.repeat(x[-1:], p)])
    return np.convolve(z, np.ones(k) / k, mode='valid')


# =============================================================================
# 1. WORKED EXAMPLES
# =============================================================================
def worked():
    out = {}
    # DLinear by hand: a window of 7 values, moving average of 3 steps with the ends repeated
    x = np.array([2.0, 4.0, 3.0, 5.0, 4.0, 6.0, 8.0])
    t = ma_np(x, 3)
    out['dec'] = {'x': x.tolist(), 'trend': t.round(3).tolist(), 'rem': (x - t).round(3).tolist(),
                  'nlin_in': (x - x[-1]).tolist()}
    # parameters of the models for L = 336, H = 96 (shared by the 7 channels)
    L, H, C = 336, 96, 7
    out['npar'] = {'linear': L * H + H, 'dlinear': 2 * (L * H + H), 'rlinear': L * H + H + 2 * C}
    # TSMixer: one block = 2 (L C) batch-norm scales and shifts x 2 + time dense L^2 + L + feature MLP
    def tsm(L, H, nb, ff, C=7):
        block = 2 * 2 * L * C + (L * L + L) + (C * ff + ff) + (ff * C + C)
        return nb * block + L * H + H + 2 * C
    out['npar']['tsmixer_ETTh1_96'] = tsm(512, 96, 6, 512)
    out['npar']['tsmixer_ETTm2_720'] = tsm(512, 720, 8, 256)
    # windows dropped by a sequential test loader (ETTh1, test split of 2,880 hours, H = 336)
    N = 2880 - 336 + 1
    out['drop'] = {'N': N, 'rows': [{'B': B, 'full': N // B, 'dropped': N % B, 'share': 100 * (N % B) / N}
                                    for B in (32, 64, 128, 256, 512)]}
    # TimesNet periods for the sequence of L + H steps (L = 96, H = 96): T // f for the frequencies f = 1..5
    T = 192
    out['tnet'] = {'T': T, 'periods': {f: T // f for f in (1, 2, 3, 4, 8)}}
    return out


# =============================================================================
# 2. THE DATA AND THE DEBATE
# =============================================================================
def fig_ett_data(save_it=True):
    """Daily mean of the oil temperature with the splits and the mean of each split."""
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.2))
    out = {}
    for ax, name in zip(axs, DATASETS):
        df = ett_frame(name)
        per = 24 if name == 'ETTh1' else 96
        ot = df['OT'].values
        n = len(ot) // per * per
        xs = df['date'].values[:n:per]
        ax.plot(xs, ot[:n].reshape(-1, per).mean(1), color=st.MainBlue, lw=0.9, label='Oil temperature, daily mean')
        a, b, c = ROWS[name]
        means = [ot[:a].mean(), ot[a:b].mean(), ot[b:c].mean()]
        for (lo, hi), m_, lab in zip(((0, a), (a, b), (b, c)), means,
                                     ('Mean of training split', 'Mean of validation split', 'Mean of test split')):
            ax.hlines(m_, df['date'].iloc[lo], df['date'].iloc[hi - 1],
                      color={'Mean of training split': st.Forest, 'Mean of validation split': st.Amber,
                             'Mean of test split': st.IDAred}[lab], lw=2.2, label=lab)
        ax.axvline(df['date'].iloc[a], color=st.DarkText, ls=':', lw=1)
        ax.axvline(df['date'].iloc[b], color=st.DarkText, ls=':', lw=1)
        ax.set_title(f'{name} ({"hourly" if name == "ETTh1" else "15 minutes"})')
        ax.set_ylabel('Degrees Celsius')
        ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=(1, 7)))
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b %Y'))
        Z, _ = standardised(name)
        out[name] = {'n': c, 'first': str(df['date'].iloc[0].date()), 'last': str(df['date'].iloc[c - 1].date()),
                     'end_train': str(df['date'].iloc[a - 1].date()), 'end_val': str(df['date'].iloc[b - 1].date()),
                     'n_tr': a, 'n_va': b - a, 'n_te': c - b, 'ot_mean_tr': float(means[0]),
                     'ot_mean_va': float(means[1]), 'ot_mean_te': float(means[2]),
                     'ot_sd_tr': float(ot[:a].std()), 'z_mean_te': float(Z[-1, b:c].mean()),
                     'z_sd_te': float(Z[-1, b:c].std()), 'z_mean_te_all': float(Z[:, b:c].mean()),
                     'n_windows_te': {str(h): c - b - h + 1 for h in ETT_H}}
    st.fig_legend_bottom(fig, ncol=4, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch9_ett_data', save_it)
    return out


def fig_debate(save_it=True):
    """ETTm2: DLinear (mean of five seeds), the Autoformer of Chapter 8, Repeat; reported values dashed."""
    need(*[key('ETTm2', 'dlinear', h) for h in ETT_H], 'ch9_base_ETTm2')
    need(*[key('ETTm2', 'autoformer', h) for h in ETT_H], ch=8)
    out = {}
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for m, pubk in (('dlinear', 'dlinear_ETTm2'), ('autoformer', None), ('repeat', 'repeat_ETTm2')):
        v = [mse_of('ETTm2', m, h) for h in ETT_H]
        out[m] = dict(zip(map(str, ETT_H), v))
        ax.plot(ETT_H, v, 'o-', color=COL[m], lw=1.8, ms=5, label=f'{NAMES[m].replace(" (Ch. 8)", "")} (this course)')
        if pubk:
            ax.plot(ETT_H, [PUB[pubk][h][0] for h in ETT_H], 's--', color=COL[m], mfc='none', lw=1.1, ms=5,
                    label=f'{NAMES[m]}, Table 2')
    xlog(ax, ETT_H, 'Horizon $H$ (quarter-hours)')
    ax.set_ylabel('Test MSE (standardised)')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch9_debate', save_it)
    out['gain'] = {str(h): 100 * (1 - out['dlinear'][str(h)] / out['autoformer'][str(h)]) for h in ETT_H}
    return out


def fig_decomp(save_it=True):
    """One ETTh1 test window of the oil temperature (L = 336): trend and remainder of DLinear; the two parts of the
    forecast of the seed-2021 DLinear for H = 96, rebuilt from its cached weights."""
    r = get('ETTh1', 'dlinear', 96)
    if r is None or 'W_s' not in r:
        raise Missing('DLinear weights')
    Z, df = standardised('ETTh1')
    s0 = int(r['ex_start'])
    L, H = 336, 96
    x = Z[-1, s0 - L:s0]
    t = ma_np(x, 25)
    s = x - t
    # biases are not cached: the forecast parts without the two bias vectors, the total from the cached forecast
    fs, ft = r['W_s'] @ s, r['W_t'] @ t
    f = r['ex'][-1]
    y = Z[-1, s0:s0 + H]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    tt = np.arange(-L, 0)
    axs[0].plot(tt, x, color=st.MainBlue, lw=1.0, label='Window $x$')
    axs[0].plot(tt, t, color=st.IDAred, lw=1.8, label='Trend: moving average of 25 hours')
    axs[0].plot(tt, s, color=st.Forest, lw=0.9, label='Remainder $x - $ trend')
    axs[0].set_xlabel('Hours before the forecast origin')
    axs[0].set_ylabel('Standardised OT')
    axs[0].set_title('Decomposition of the input')
    th = np.arange(1, H + 1)
    axs[1].plot(th, y, color=st.MainBlue, lw=1.0, label='Observed')
    axs[1].plot(th, f, color=st.IDAred, lw=1.8, label='DLinear forecast')
    axs[1].plot(th, ft, color=st.Amber, lw=1.3, ls='--', label='Trend part $W_t\\,$trend')
    axs[1].plot(th, fs, color=st.Forest, lw=1.3, ls='--', label='Remainder part $W_s\\,$remainder')
    axs[1].set_xlabel('Hours after the forecast origin')
    axs[1].set_title('Forecast and its two parts')
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.16, 1, 1))
    save('aits_ch9_decomp', save_it)
    return {'start': str(df['date'].iloc[s0]), 'mae': float(np.abs(f - y).mean()),
            'trend_range': float(t.max() - t.min()), 'rem_sd': float(s.std()),
            'part_s_sd': float(fs.std()), 'part_t_mean': float(ft.mean())}


# =============================================================================
# 3. LTSF-LINEAR, LEAST SQUARES AND RevIN
# =============================================================================
def lin_table():
    """Seed statistics of Linear, NLinear, DLinear and RLinear at L = 336 against Table 2; the published score is
    also set against the test MSE with the last incomplete batch of 32 dropped (the loader of the original code)."""
    out = {}
    for m in LIN_MODELS:
        for d in DATASETS:
            for h in ETT_H:
                rs = seed_runs(d, m, h)
                if not rs:
                    continue
                v = np.array([float(r['test_mse']) for r in rs])
                a = np.array([float(r['test_mae']) for r in rs])
                dl = np.array([drop_last(r['se_w'], 32) for r in rs])
                row = {'mse': float(v.mean()), 'mae': float(a.mean()), 'sd': float(v.std(ddof=1)) if len(v) > 1 else 0.0,
                       'min': float(v.min()), 'max': float(v.max()), 'n': len(v), 'mse_seeds': v.tolist(),
                       'mse_drop32': float(dl.mean()), 'epochs': float(np.mean([int(r['epochs']) for r in rs])),
                       'npar': int(rs[0]['npar']), 'secs': float(np.mean([float(r['secs']) for r in rs]))}
                if f'{m}_{d}' in PUB:
                    pm, pa = PUB[f'{m}_{d}'][h]
                    row.update(pub_mse=pm, pub_mae=pa, gap=100 * (row['mse'] / pm - 1),
                               in_range=bool(v.min() <= pm <= v.max()))
                out[f'{m}_{d}_{h}'] = row
    return out


def fig_linear(save_it=True):
    need(*[key(d, m, h) for m in ('linear', 'nlinear', 'dlinear') for d in DATASETS for h in ETT_H])
    T = lin_table()
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for ax, d in zip(axs, DATASETS):
        for j, m in enumerate(('linear', 'nlinear', 'dlinear')):
            xs = np.array(ETT_H) * (1 + 0.04 * (j - 1))
            mu = [T[f'{m}_{d}_{h}']['mse'] for h in ETT_H]
            lo = [T[f'{m}_{d}_{h}']['mse'] - T[f'{m}_{d}_{h}']['min'] for h in ETT_H]
            hi = [T[f'{m}_{d}_{h}']['max'] - T[f'{m}_{d}_{h}']['mse'] for h in ETT_H]
            ax.errorbar(xs, mu, yerr=[lo, hi], fmt='o-', color=COL[m], lw=1.6, ms=4, capsize=3,
                        label=f'{NAMES[m]}: five seeds, mean and range')
            ax.plot(xs, [PUB[f'{m}_{d}'][h][0] for h in ETT_H], 's--', color=COL[m], mfc='none', lw=1.0, ms=5,
                    label=f'{NAMES[m]}, Table 2')
        xlog(ax, ETT_H, f'Horizon $H$ ({STEP[d]})')
        ax.set_ylabel('Test MSE (standardised)')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.16, 1, 1))
    save('aits_ch9_lin_scores', save_it)
    return T


def fig_weights(save_it=True):
    """The two weight matrices of DLinear (ETTh1, H = 96, seed 2021): rows = forecast steps, columns = input lags."""
    r = get('ETTh1', 'dlinear', 96)
    if r is None or 'W_s' not in r:
        raise Missing('DLinear weights')
    Ws, Wt = r['W_s'], r['W_t']
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    for ax, W, tt in ((axs[0], Ws, 'Remainder weights $W_s$'), (axs[1], Wt, 'Trend weights $W_t$')):
        v = np.abs(W).max()
        im = ax.imshow(W, aspect='auto', cmap='RdBu_r', vmin=-v, vmax=v, extent=(-336, 0, 96, 1))
        ax.set_xlabel('Input step (hours before the origin)')
        ax.set_ylabel('Forecast step $h$')
        ax.set_title(tt)
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
    plt.tight_layout()
    save('aits_ch9_weights', save_it)
    # lags with the largest mean absolute remainder weight (lag 1 = the last input)
    prof = np.abs(Ws).mean(0)[::-1]
    top = (np.argsort(prof)[::-1][:6] + 1).tolist()
    # weight of the remainder at lag 24 k - h + 1 ... : mean of W_s[h, L - 24 + h] (same hour one day back)
    same_hour = float(np.mean([Ws[h, 336 - 24 + h] for h in range(24)]))
    return {'top_lags': top, 'prof24': float(prof[23]), 'prof_mean': float(prof.mean()),
            'same_hour': same_hour, 'trend_sum': float(Wt.sum(1).mean()), 'rem_sum': float(Ws.sum(1).mean())}


def ols_table():
    """The closed-form least-squares linear map (L = 336, shared by the channels) against the trained models."""
    out = {}
    for d in DATASETS:
        b = cache(f'ch9_base_{d}')
        if b is None:
            continue
        for h in ETT_H:
            out[f'{d}_{h}'] = {k: float(b[f'{k}_{h}_mse']) for k in ('ols', 'olsn', 'repeat', 'snaive')}
            out[f'{d}_{h}'].update({f'{k}_mae': float(b[f'{k}_{h}_mae']) for k in ('ols', 'olsn', 'repeat', 'snaive')})
            for m in ('linear', 'nlinear', 'dlinear', 'rlinear'):
                v = mse_of(d, m, h)
                if v is not None:
                    out[f'{d}_{h}'][m] = v
    return out


def fig_ols(save_it=True):
    need('ch9_base_ETTh1', 'ch9_base_ETTm2', *[key(d, m, h) for m in ('linear', 'nlinear', 'dlinear')
                                               for d in DATASETS for h in ETT_H])
    T = ols_table()
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    for ax, d in zip(axs, DATASETS):
        for m in ('ols', 'olsn', 'linear', 'nlinear', 'dlinear'):
            v = [T[f'{d}_{h}'][m] for h in ETT_H]
            cf = m in ('ols', 'olsn')
            ax.plot(ETT_H, v, 'D-' if cf else 'o--', color=COL[m], lw=2.2 if cf else 1.3, ms=5 if cf else 4,
                    label=NAMES[m] + (' (closed form)' if cf else ' (Adam, five seeds)'))
        xlog(ax, ETT_H, f'Horizon $H$ ({STEP[d]})')
        ax.set_ylabel('Test MSE (standardised)')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.14, 1, 1))
    save('aits_ch9_ols', save_it)
    return T


def fig_revin(save_it=True):
    need(*[key(d, m, h) for m in ('linear', 'nlinear', 'rlinear') for d in DATASETS for h in ETT_H])
    out = {}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    for ax, d in zip(axs, DATASETS):
        for m in ('linear', 'nlinear', 'rlinear'):
            v = [mse_of(d, m, h) for h in ETT_H]
            out[f'{m}_{d}'] = dict(zip(map(str, ETT_H), v))
            ax.plot(ETT_H, v, 'o-', color=COL[m], lw=1.8, ms=5, label=NAMES[m])
        xlog(ax, ETT_H, f'Horizon $H$ ({STEP[d]})')
        ax.set_ylabel('Test MSE (standardised)')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch9_revin', save_it)
    out['gain'] = {f'{d}_{h}': 100 * (1 - out[f'rlinear_{d}'][str(h)] / out[f'linear_{d}'][str(h)])
                   for d in DATASETS for h in ETT_H}
    return out


# =============================================================================
# 4. TSMIXER
# =============================================================================
def fig_tsmixer(save_it=True):
    need(*[key(d, 'tsmixer', h) for d in DATASETS for h in ETT_H])
    out = {'m': {}}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for ax, d in zip(axs, DATASETS):
        mu, lo, hi = [], [], []
        for h in ETT_H:
            rs = seed_runs(d, 'tsmixer', h)
            v = np.array([float(r['test_mse']) for r in rs])
            a = np.array([float(r['test_mae']) for r in rs])
            pm, pa = PUB[f'tsmixer_{d}'][h]
            nr = get(d, 'tsmixer_norev', h)
            out['m'][f'{d}_{h}'] = {'mse': float(v.mean()), 'mae': float(a.mean()), 'min': float(v.min()),
                                    'max': float(v.max()), 'n': len(v), 'pub_mse': pm, 'pub_mae': pa,
                                    'gap': 100 * (v.mean() / pm - 1),
                                    'epochs': float(np.mean([int(r['epochs']) for r in rs])),
                                    'best_epoch': float(np.mean([int(r['best_epoch']) for r in rs])),
                                    'npar': int(rs[0]['npar']), 'secs': float(np.mean([float(r['secs']) for r in rs])),
                                    'hp': list(TSM_HP[d][h]),
                                    'norev': None if nr is None else float(nr['test_mse'])}
            mu.append(v.mean())
            lo.append(v.mean() - v.min())
            hi.append(v.max() - v.mean())
        ax.errorbar(ETT_H, mu, yerr=[lo, hi], fmt='o-', color=COL['tsmixer'], lw=1.8, ms=5, capsize=3,
                    label='TSMixer: seeds, mean and range')
        ax.plot(ETT_H, [PUB[f'tsmixer_{d}'][h][0] for h in ETT_H], 's--', color=COL['tsmixer'], mfc='none', lw=1.1,
                ms=5, label='TSMixer, Table 3')
        ax.plot(ETT_H, [mse_of(d, 'dlinear', h) for h in ETT_H], 'o-', color=COL['dlinear'], lw=1.2, ms=4,
                label='DLinear (five seeds)')
        xlog(ax, ETT_H, f'Horizon $H$ ({STEP[d]})')
        ax.set_ylabel('Test MSE (standardised)')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch9_tsm_scores', save_it)
    for d in DATASETS:
        out[f'avg_gap_{d}'] = float(np.mean([out['m'][f'{d}_{h}']['gap'] for h in ETT_H]))
    return out


# =============================================================================
# 5. TIMESNET
# =============================================================================
def fig_fft(save_it=True):
    """The amplitude spectrum of one 96-hour window of ETTh1 (all channels averaged, as in TimesNet) and the 2D fold
    of the oil temperature at the period of the largest amplitude."""
    Z, df = standardised('ETTh1')
    b = ROWS['ETTh1'][1]
    s0 = b + 24 * 30                                            # a window one month into the test split
    x = Z[:, s0 - 96:s0].T                                      # (96, 7)
    amp = np.abs(np.fft.rfft(x, axis=0)).mean(1)
    amp[0] = 0
    top = np.argsort(amp)[::-1][:5]
    per = (96 // top).tolist()
    p = per[0]
    fold = Z[-1, s0 - 96:s0].reshape(96 // p, p)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.2))
    f = np.arange(len(amp))
    axs[0].bar(f[1:], amp[1:], color=st.MainBlue, width=0.8, label='Amplitude, mean of the 7 channels')
    axs[0].bar(top, amp[top], color=st.IDAred, width=0.8, label='Top 5 frequencies')
    axs[0].set_xlabel('Frequency $f$ (cycles per 96 hours)')
    axs[0].set_ylabel('Amplitude')
    axs[0].set_title('Spectrum of one window')
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    im = axs[1].imshow(fold, aspect='auto', cmap='RdBu_r', extent=(-0.5, p - 0.5, fold.shape[0] + 0.5, 0.5))
    axs[1].set_xlabel(f'Hour within the period of {p} hours')
    axs[1].set_ylabel('Cycle')
    axs[1].set_yticks(range(1, fold.shape[0] + 1))
    axs[1].set_title('Oil temperature folded into 2D')
    plt.colorbar(im, ax=axs[1], fraction=0.046, pad=0.02)
    plt.tight_layout()
    save('aits_ch9_fft', save_it)
    return {'start': str(df['date'].iloc[s0 - 96]), 'end': str(df['date'].iloc[s0 - 1]), 'top_f': top.tolist(),
            'periods': per, 'amp': amp[top].round(3).tolist(), 'rows': int(fold.shape[0]), 'p': int(p)}


def fig_timesnet(save_it=True):
    need(*[key(d, 'timesnet', h) for d in DATASETS for h in ETT_H])
    out = {'m': {}}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for ax, d in zip(axs, DATASETS):
        v = []
        for h in ETT_H:
            r = get(d, 'timesnet', h)
            pm, pa = PUB[f'timesnet_{d}'][h]
            per = r['periods']
            vals, cnt = np.unique(per, return_counts=True)
            out['m'][f'{d}_{h}'] = {'mse': float(r['test_mse']), 'mae': float(r['test_mae']), 'pub_mse': pm,
                                    'pub_mae': pa, 'gap': 100 * (float(r['test_mse']) / pm - 1),
                                    'mse_b1': float(r['test_mse_b1']), 'mse_b32': float(r['test_mse_b32']),
                                    'epochs': int(r['epochs']), 'best_epoch': int(r['best_epoch']),
                                    'npar': int(r['npar']), 'secs': float(r['secs']),
                                    'top_period': int(vals[np.argmax(cnt)]),
                                    'n_distinct_first': int(len(np.unique(per[:, 0])))}
            v.append(float(r['test_mse']))
        ax.plot(ETT_H, v, 'o-', color=COL['timesnet'], lw=1.8, ms=5, label='TimesNet (this course)')
        ax.plot(ETT_H, [PUB[f'timesnet_{d}'][h][0] for h in ETT_H], 's--', color=COL['timesnet'], mfc='none',
                lw=1.1, ms=5, label='TimesNet, Table 13')
        ax.plot(ETT_H, [PUB[f'dlinear96_{d}'][h][0] for h in ETT_H], 'd--', color=COL['dlinear'], mfc='none',
                lw=1.1, ms=5, label='DLinear ($L = 96$), Table 13')
        ax.plot(ETT_H, [mse_of(d, 'dlinear', h) for h in ETT_H], 'o-', color=COL['dlinear'], lw=1.2, ms=4,
                label='DLinear ($L = 336$), this course')
        xlog(ax, ETT_H, f'Horizon $H$ ({STEP[d]})')
        ax.set_ylabel('Test MSE (standardised)')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=2, y=0.0)
    plt.tight_layout(rect=(0, 0.16, 1, 1))
    save('aits_ch9_tnet_scores', save_it)
    for d in DATASETS:
        out[f'avg_gap_{d}'] = float(np.mean([out['m'][f'{d}_{h}']['gap'] for h in ETT_H]))
    return out


# =============================================================================
# 6. LOOK-BACK AND DROP-LAST
# =============================================================================
def fig_lookback(save_it=True):
    keys = [key(d, m, h, L) for m, hs in LOOKBACK.items() for d in DATASETS for h in hs for L in LOOKBACK_L]
    need(*keys)
    out = {}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for ax, d in zip(axs, DATASETS):
        for m, h, ls in (('dlinear', 96, '-'), ('nlinear', 96, '--'), ('dlinear', 720, '-'), ('nlinear', 720, '--')):
            v = [float(get(d, m, h, L)['test_mse']) for L in LOOKBACK_L]
            out[f'{m}_{d}_{h}'] = dict(zip(map(str, LOOKBACK_L), v))
            ax.plot(LOOKBACK_L, v, 'o' + ls, color=COL['dlinear' if h == 96 else 'nlinear'] if m == 'dlinear'
                    else (st.Amber if h == 96 else st.Teal), lw=1.6, ms=4, label=f'{NAMES[m]}, $H = {h}$')
        xlog(ax, LOOKBACK_L, f'Look-back window $L$ ({STEP[d]})')
        ax.set_ylabel('Test MSE (standardised)')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=4, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch9_lookback', save_it)
    # DLinear at L = 96 for every horizon (seed 2021) against the DLinear column of Table 13 of Wu et al. (2023)
    out['L96'] = {}
    for d in DATASETS:
        for h in ETT_H:
            r96, r336 = get(d, 'dlinear', h, 96), get(d, 'dlinear', h, 336)
            out['L96'][f'{d}_{h}'] = {'mse96': float(r96['test_mse']), 'mae96': float(r96['test_mae']),
                                      'pub96': PUB[f'dlinear96_{d}'][h][0], 'mse336': float(r336['test_mse']),
                                      'pub336': PUB[f'dlinear_{d}'][h][0]}
    return out


def fig_droplast(save_it=True):
    """Test MSE on ETTh1 at H = 336 when the last incomplete test batch is dropped, against the batch size."""
    ms = [('dlinear', 9), ('nlinear', 9), ('tsmixer', 9), ('timesnet', 9), ('patchtst', 8), ('itrans', 8)]
    need(*[key('ETTh1', m, 336) for m, c in ms if c == 9])
    need(*[key('ETTh1', m, 336) for m, c in ms if c == 8], ch=8)
    out = {'models': {}}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for m, c in ms:
        r = get('ETTh1', m, 336)
        se = r['se_w']
        v = [drop_last(se, B) for B in BATCHES]
        out['models'][m] = {'all': float(se.mean()), 'drop': dict(zip(map(str, BATCHES), v)), 'N': int(len(se))}
        axs[0].plot(BATCHES[1:], v[1:], 'o-', color=COL[m], lw=1.6, ms=4, label=NAMES[m])
        axs[0].plot([BATCHES[1]], [float(se.mean())], marker='_', color=COL[m], ms=12)
    for k in ('PatchTST', 'DLinear', 'FEDformer'):
        axs[1].plot(PUB_TFB['batch'][1:], PUB_TFB[k][1:], 's--', mfc='none', lw=1.3, ms=5,
                    color={'PatchTST': COL['patchtst'], 'DLinear': COL['dlinear'], 'FEDformer': st.Forest}[k],
                    label=f'{k}, Qiu et al. (2024), Table 2')
    for ax, tt in ((axs[0], 'ETTh1, $H = 336$, this course'), (axs[1], 'ETTh2, $H = 336$, published')):
        xlog(ax, BATCHES[1:], 'Test batch size $B$')
        ax.set_ylabel('Test MSE, last batch dropped')
        ax.set_title(tt)
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    axs[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=1, frameon=False)
    plt.tight_layout()
    save('aits_ch9_droplast', save_it)
    # every model, data set and horizon: change of the test MSE with B = 32 and B = 512; rank changes at B = 512
    allm = ['dlinear', 'nlinear', 'linear', 'tsmixer', 'timesnet', 'patchtst', 'itrans']
    cells = {}
    for d in DATASETS:
        for h in ETT_H:
            row = {}
            for m in allm:
                r = get(d, m, h)
                if r is not None:
                    se = r['se_w']
                    row[m] = {'all': float(se.mean()), 'b32': drop_last(se, 32), 'b512': drop_last(se, 512),
                              'N': int(len(se))}
            cells[f'{d}_{h}'] = row
    out['cells'] = cells
    ch = [100 * (v['b32'] / v['all'] - 1) for c in cells.values() for v in c.values()]
    out['max_change32'] = float(max(np.abs(ch)))
    flips = 0
    pairs = 0
    for c in cells.values():
        ks = list(c)
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = c[ks[i]], c[ks[j]]
                pairs += 1
                flips += (a['all'] < b['all']) != (a['b512'] < b['b512'])
    out['flips512'] = int(flips)
    out['pairs'] = int(pairs)
    return out


def fig_weather(save_it=True):
    """The Weather benchmark from its source: the CO2 record with its -9999 codes; test MSE of DLinear, the
    least-squares map and Repeat with the codes kept (as in the benchmark file) and replaced by interpolation."""
    need('ch9_base_Weather', 'ch9_base_WeatherClean', *[key(d, 'dlinear', h) for d in ('Weather', 'WeatherClean')
                                                        for h in ETT_H])
    df = pd.read_csv(os.path.join(DATA_DIR, 'weather', 'mpi_roof_2020.csv.gz'))
    t = pd.to_datetime(df['Date Time'], format='%d.%m.%Y %H:%M:%S')
    X = df.iloc[:, 1:]
    codes = {c: int((X[c] <= -9998).sum()) for c in X.columns if (X[c] <= -9998).any()}
    co2 = [c for c in X.columns if c.startswith('CO2')][0]
    N = len(df)
    n_tr = int(0.7 * N)
    raw = X[co2].values
    clean = X[co2].mask(X[co2] <= -9998).interpolate(limit_direction='both').values
    b, bc = cache('ch9_base_Weather'), cache('ch9_base_WeatherClean')
    j = list(X.columns).index(co2)
    out = {'N': N, 'n_tr': n_tr, 'n_te': int(0.2 * N), 'first': str(t.iloc[0]), 'last': str(t.iloc[-1]),
           'codes': codes, 'n_codes': int(sum(codes.values())), 'n_vars': int(X.shape[1]),
           'co2_sd_raw': float(raw[:n_tr].std()), 'co2_sd_clean': float(clean[:n_tr].std()),
           'co2_mean_raw': float(raw[:n_tr].mean()), 'co2_mean_clean': float(clean[:n_tr].mean()),
           'codes_in_train': int((X.iloc[:n_tr] <= -9998).values.sum()), 'm': {}}
    for h in ETT_H:
        row = {}
        for v, bb in (('raw', b), ('clean', bc)):
            dn = 'Weather' if v == 'raw' else 'WeatherClean'
            r = get(dn, 'dlinear', h)
            row[v] = {'dlinear': float(r['test_mse']), 'dlinear_mae': float(r['test_mae']),
                      'ols': float(bb[f'ols_{h}_mse']), 'repeat': float(bb[f'repeat_{h}_mse']),
                      'olsn': float(bb[f'olsn_{h}_mse']), 'snaive': float(bb[f'snaive_{h}_mse']),
                      'ols_co2': float(bb[f'ols_{h}_mse_c'][j]), 'dlinear_co2': float(r['mse_c'][j])}
        row['pub_dlinear'], row['pub_repeat'] = PUB['dlinear_Weather'][h][0], PUB['repeat_Weather'][h][0]
        out['m'][str(h)] = row
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    axs[0].plot(t, clean, color=st.MainBlue, lw=0.6, label='CO$_2$, codes interpolated')
    bad = raw <= -9998
    lo, hi = np.nanmin(clean), np.nanmax(clean)
    axs[0].plot(t[bad], np.full(bad.sum(), lo - 0.04 * (hi - lo)), 'v', color=st.IDAred, ms=4,
                label=f'Code $-9999$ ({int(bad.sum())} records), at the lower edge')
    axs[0].set_ylim(lo - 0.08 * (hi - lo), hi + 0.04 * (hi - lo))
    axs[0].set_ylabel('CO$_2$ (ppm)')
    axs[0].set_title('CO$_2$ at the Jena roof station, 2020')
    axs[0].xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=(1, 4, 7, 10)))
    axs[0].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b %Y'))
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=1, frameon=False)
    for v, ls in (('raw', '-'), ('clean', '--')):
        lab = 'codes kept' if v == 'raw' else 'codes interpolated'
        axs[1].plot(ETT_H, [out['m'][str(h)][v]['dlinear'] for h in ETT_H], 'o' + ls, color=COL['dlinear'], lw=1.6,
                    ms=4, label=f'DLinear, {lab}')
        axs[1].plot(ETT_H, [out['m'][str(h)][v]['ols'] for h in ETT_H], 'D' + ls, color=COL['ols'], lw=1.4, ms=4,
                    label=f'Least squares, {lab}')
    axs[1].plot(ETT_H, [PUB['dlinear_Weather'][h][0] for h in ETT_H], 's:', color=COL['dlinear'], mfc='none',
                lw=1.0, ms=5, label='DLinear, Table 2')
    xlog(axs[1], ETT_H, 'Horizon $H$ (10-minute steps)')
    axs[1].set_ylabel('Test MSE (standardised)')
    axs[1].set_title('Test MSE on Weather')
    axs[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    plt.tight_layout()
    save('aits_ch9_weather', save_it)
    return out


# =============================================================================
# 7. THE COMPARISON OF CHAPTERS 7, 8 AND 9
# =============================================================================
ALL = ['olsn', 'nlinear', 'dlinear', 'tsmixer', 'timesnet', 'patchtst', 'itrans', 'autoformer', 'nhits', 'nbeats',
       'tide', 'repeat']


def fig_compare(save_it=True):
    need(*[key(d, m, h) for d in DATASETS for m in ('dlinear', 'nlinear', 'tsmixer', 'timesnet') for h in ETT_H])
    out = {'mse': {}, 'mae': {}, 'dm': {}, 'cost': {}}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, d in zip(axs, DATASETS):
        for m in ALL:
            v = [mse_of(d, m, h) for h in ETT_H]
            a = [mse_of(d, m, h, 'test_mae') for h in ETT_H]
            if any(x is None for x in v):
                continue
            out['mse'][f'{m}_{d}'] = dict(zip(map(str, ETT_H), v))
            out['mae'][f'{m}_{d}'] = dict(zip(map(str, ETT_H), a))
            if m == 'repeat':
                continue
            ch9 = m in ('olsn', 'nlinear', 'dlinear', 'tsmixer', 'timesnet')
            ax.plot(ETT_H, v, ('o-' if ch9 else 's--'), color=COL[m], lw=2.0 if ch9 else 1.1, ms=4,
                    mfc=None if ch9 else 'none', label=NAMES[m])
        xlog(ax, ETT_H, f'Horizon $H$ ({STEP[d]})')
        ax.set_ylabel('Test MSE (standardised)')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=5, y=0.0)
    plt.tight_layout(rect=(0, 0.17, 1, 1))
    save('aits_ch9_ett_all', save_it)
    # rank of each model in each cell, best model per cell
    for d in DATASETS:
        for h in ETT_H:
            row = {m: out['mse'][f'{m}_{d}'][str(h)] for m in ALL if f'{m}_{d}' in out['mse']}
            out.setdefault('best', {})[f'{d}_{h}'] = min(row, key=row.get)
            out.setdefault('n_models', {})[f'{d}_{h}'] = len(row)
    # Diebold-Mariano: every model with window losses against the least-squares map on windows minus their last
    # value (deterministic, no seed)
    for d in DATASETS:
        b = cache(f'ch9_base_{d}')
        for h in ETT_H:
            base = b[f'olsn_{h}_se_w']
            for m in ('dlinear', 'nlinear', 'tsmixer', 'timesnet', 'patchtst', 'itrans', 'autoformer'):
                rs = seed_runs(d, m, h)
                if not rs:
                    continue
                se = np.mean([r['se_w'] for r in rs], 0)                 # the mean window loss over the seeds
                out['dm'][f'{m}_{d}_{h}'] = dm_test(se - base, h=h)
    # cost: weights and minutes at H = 96 and 720
    for d in DATASETS:
        for m in ('dlinear', 'nlinear', 'tsmixer', 'timesnet', 'patchtst', 'itrans', 'autoformer', 'nhits', 'tide'):
            for h in (96, 720):
                rs = seed_runs(d, m, h)
                if rs:
                    r = rs[0]
                    out['cost'][f'{m}_{d}_{h}'] = {'npar': int(np.asarray(r['npar']).ravel()[0]),
                                                   'secs': float(np.mean([np.mean(q['secs']) for q in rs]))}
    return out


def fig_seeds(save_it=True):
    """Seed spread of DLinear (five seeds) and TSMixer (three seeds) against the gap between them."""
    need(*[key(d, m, h, s=s) for d in DATASETS for h in ETT_H for m, ss in (('dlinear', LIN_SEEDS),
                                                                            ('nlinear', LIN_SEEDS)) for s in ss])
    out = {}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    for ax, d in zip(axs, DATASETS):
        for j, m in enumerate(('nlinear', 'dlinear', 'tsmixer')):
            for i, h in enumerate(ETT_H):
                rs = seed_runs(d, m, h)
                v = [float(r['test_mse']) for r in rs]
                if not v:
                    continue
                out[f'{m}_{d}_{h}'] = {'min': min(v), 'max': max(v), 'range': max(v) - min(v)}
                ax.scatter(np.full(len(v), i + 0.22 * (j - 1)), v, s=16, color=COL[m],
                           label=NAMES[m] + ' (one dot per seed)' if i == 0 else None)
        ax.set_xticks(range(len(ETT_H)))
        ax.set_xticklabels([str(h) for h in ETT_H])
        ax.set_xlabel(f'Horizon $H$ ({STEP[d]})')
        ax.set_ylabel('Test MSE (standardised)')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch9_seeds', save_it)
    return out


def fig_example(save_it=True):
    """ETTm2, H = 336: the oil temperature of the middle test window and the forecasts of four models."""
    ms = [('dlinear', 9), ('tsmixer', 9), ('timesnet', 9), ('patchtst', 8)]
    need(*[key('ETTm2', m, 336) for m, c in ms if c == 9])
    need(key('ETTm2', 'patchtst', 336), ch=8)
    Z, df = standardised('ETTm2')
    r0 = get('ETTm2', 'dlinear', 336)
    s0 = int(r0['ex_start'])
    oi = 6
    mu, sd = ett_frame('ETTm2')['OT'].values[:ROWS['ETTm2'][0]].mean(), ett_frame('ETTm2')['OT'].values[:ROWS['ETTm2'][0]].std()
    fig, ax = plt.subplots(figsize=(10, 3.3))
    t = df['date'].values
    ax.plot(t[s0 - 192:s0 + 336], mu + sd * Z[oi, s0 - 192:s0 + 336], color=st.MainBlue, lw=1.0, label='Observed OT')
    out = {'start': str(df['date'].iloc[s0])}
    for m, c in ms:
        r = get('ETTm2', m, 336)
        assert int(r['ex_start']) == s0
        f = mu + sd * r['ex'][oi]
        ax.plot(t[s0:s0 + 336], f, color=COL[m], lw=1.5, label=NAMES[m])
        out[m] = float(np.abs(f - (mu + sd * Z[oi, s0:s0 + 336])).mean())
    ax.axvline(t[s0], color=st.DarkText, ls=':', lw=1)
    ax.set_ylabel('Degrees Celsius')
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b %Y'))
    st.legend_outside_bottom(ax, ncol=5)
    plt.tight_layout()
    save('aits_ch9_example', save_it)
    return out


# =============================================================================
# MAIN
# =============================================================================
STEPS = [('ett_data', fig_ett_data), ('debate', fig_debate), ('decomp', fig_decomp), ('linear', fig_linear),
         ('weights', fig_weights), ('ols', fig_ols), ('revin', fig_revin), ('tsmixer', fig_tsmixer),
         ('fft', fig_fft), ('timesnet', fig_timesnet), ('lookback', fig_lookback), ('droplast', fig_droplast), ('weather', fig_weather),
         ('compare', fig_compare), ('seeds', fig_seeds), ('example', fig_example)]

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
    N['pub_tfb'] = PUB_TFB
    with open(NUMBERS, 'w') as fh:
        json.dump(N, fh, indent=1, default=float)
    print('saved', NUMBERS)
