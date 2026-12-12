"""
generate_all_charts.py -- charts and numbers of Chapter 8 (AITS): attention and Transformers for forecasting
============================================================================================================
The networks are trained by ch8_nets.py (one cache file per task in Quantlets/Ch_08/cache); this script reads the
caches, scores the forecasts and draws the charts. A step whose caches are missing is skipped (its numbers keep their
previous values in ch8_numbers.json, or stay absent).
  * worked    -- scaled dot-product attention on three tokens; numbers of tokens and attention scores of the designs;
  * ett_data  -- ETTh1 and ETTm2 with the 12/4/4-month splits of the long-horizon protocol (Chapter 7);
  * cost      -- number of attention scores per layer against the look-back for time-step tokens, patches, variate
                 tokens and the ProbSparse attention of Informer;
  * autocorr  -- series decomposition and auto-correlation of a 96-hour window of the ETTh1 oil temperature
                 (the mechanism of Autoformer);
  * patch     -- PatchTST (Nie et al. 2023) on ETTh1 and ETTm2 against Table 3 of the paper; the attention map; an
                 example forecast; the look-back study; the patching and channel-independence ablation;
  * itrans    -- iTransformer (Liu et al. 2024) against Table 10 of the paper; the attention across variates;
  * autoformer-- Autoformer (Wu et al. 2021) on ETTm2 against Table 1 of the paper (Informer as reported there);
  * compare   -- all models on the ETT benchmark with N-HiTS and TiDE of Chapter 7; Diebold-Mariano tests; cost;
  * epf       -- the day-ahead prices of France and Belgium (Lago et al. 2021) and TFT with the French generation and
                 load forecasts against LEAR and the naive benchmark; intervals; variable selection; attention;
  * elec      -- TFT (Lim et al. 2021) on the UCI electricity data against Table 2 of the paper and the DeepAR,
                 LightGBM and seasonal naive forecasts of Chapter 6.
Output: charts/aits_ch8_*.pdf/.png, Quantlets/Ch_08/ch8_numbers.json
Run:  python3 Quantlets/Ch_08/generate_all_charts.py [step ...]
AI for Time Series Forecasting - Daniel Traian PELE
"""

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
import matplotlib.ticker                                           # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import aits_style as st                                            # noqa: E402
from aits_data import DATA_DIR                                     # noqa: E402
from scipy import stats                                            # noqa: E402

warnings.filterwarnings('ignore')
CACHES = {n: os.path.join(HERE, '..', f'Ch_{n:02d}', 'cache') for n in (6, 7, 8)}   # trained networks by chapter
NUMBERS = os.path.join(HERE, 'ch8_numbers.json')

# --- settings of the trained networks (ch8_nets.py) -----------------------------------------------------------------
ETT_H = [96, 192, 336, 720]
ROWS = {'ETTh1': (8640, 11520, 14400), 'ETTm2': (34560, 46080, 57600)}
LOOKBACK = {'patchtst': [96, 192, 336, 720], 'itrans': [96, 192, 336, 720]}
DEFAULT_L = {'patchtst': 336, 'itrans': 96, 'autoformer': 96}
ABL = ['pci', 'nopatch', 'mix', 'none']
QUANT = (0.1, 0.5, 0.9)
EPF_YEARS = (2015, 2016)
MARKETS = ['FR', 'BE']
KNOWN = {'c': 'Generation forecast', 'e': 'Load forecast', 'hour': 'Hour of day', 'dow': 'Day of week',
         'hol': 'Public holiday'}

# --- published results (MSE, MAE), from the cited tables -------------------------------------------------------------
PUB = {   # Nie et al. (2023), Table 3, PatchTST/42 (L = 336); Liu et al. (2024), Table 10 (L = 96);
          # Wu et al. (2021), Table 1 (ETTm2, L = 96): Autoformer and Informer
    'patchtst_ETTh1': {96: (0.375, 0.399), 192: (0.414, 0.421), 336: (0.431, 0.436), 720: (0.449, 0.466)},
    'patchtst_ETTm2': {96: (0.165, 0.255), 192: (0.220, 0.292), 336: (0.278, 0.329), 720: (0.367, 0.385)},
    'itrans_ETTh1': {96: (0.386, 0.405), 192: (0.441, 0.436), 336: (0.487, 0.458), 720: (0.503, 0.491)},
    'itrans_ETTm2': {96: (0.180, 0.264), 192: (0.250, 0.309), 336: (0.311, 0.348), 720: (0.412, 0.407)},
    'autoformer_ETTm2': {96: (0.255, 0.339), 192: (0.281, 0.340), 336: (0.339, 0.372), 720: (0.422, 0.419)},
    'informer_ETTm2': {96: (0.365, 0.453), 192: (0.533, 0.563), 336: (1.363, 0.887), 720: (3.379, 1.388)},
}
PUB_TFT = {'TFT': (0.055, 0.027), 'DeepAR': (0.075, 0.040)}
PUB_ABL = {'pci': (0.375, 0.399), 'nopatch': (0.365, 0.395), 'mix': (0.416, 0.438), 'none': (0.455, 0.459)}
# Nie et al. (2023), Table 10 (full version of Table 7): ETTh1, H = 96, L = 336; P+CI, CI only, P only, original TST       # Lim et al. (2021), Table 2: P50 and P90 q-Risk

COL = {'patchtst': st.IDAred, 'itrans': st.MainBlue, 'autoformer': st.Forest, 'informer': st.Amber,
       'nhits': st.Purple, 'tide': st.Teal, 'nbeats': st.Orange, 'tft': st.IDAred, 'lear': st.MainBlue, 'snaive': st.Amber,
       'deepar': st.Forest, 'lgb': st.Purple}
NAMES = {'patchtst': 'PatchTST', 'itrans': 'iTransformer', 'autoformer': 'Autoformer', 'informer': 'Informer',
         'nhits': 'N-HiTS (Chapter 7)', 'tide': 'TiDE (Chapter 7)',
         'nbeats': 'N-BEATS (Chapter 7)'}


def save(name, save_it=True):
    st.check_no_grey(plt.gcf())
    if save_it:
        st.save_fig(name)
    else:
        plt.show()
        plt.close()


def have(*names, ch=8):
    """The cached results of the trained networks of chapter ch (Quantlets/Ch_0ch/cache)."""
    return all(os.path.exists(os.path.join(CACHES[ch], n + '.npz')) for n in names)


def cache(name, ch=8):
    if not have(name, ch=ch):
        return None
    z = np.load(os.path.join(CACHES[ch], name + '.npz'), allow_pickle=False)
    return {k: z[k] for k in z.files}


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


class Missing(Exception):
    pass


def need(*names):
    miss = [n for n in names if not have(n)]
    if miss:
        raise Missing(', '.join(miss))


def kept_epoch(hist, min_delta=1e-4):
    """Epoch whose weights the TFT keeps: the last one that beat the best loss by more than min_delta (ch8_nets.py)."""
    best, kept = np.inf, 0
    for i, v in enumerate(hist, 1):
        if v < best - min_delta:
            best, kept = v, i
    return kept


def ett_key(d, m, h, L=None):
    return f'ch8_ett_{d}_{m}_{h}' + (f'_L{L}' if L and L != DEFAULT_L[m] else '')


def xlog(ax, xs, label):
    ax.set_xscale('log')
    ax.set_xticks(xs)
    ax.set_xticklabels([str(x) for x in xs])
    ax.minorticks_off()
    ax.set_xlabel(label)


# =============================================================================
# 1. WORKED EXAMPLES AND COSTS
# =============================================================================
def softmax(z, axis=-1):
    z = z - z.max(axis, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis, keepdims=True)


def worked():
    """Scaled dot-product attention by hand: three tokens with two-dimensional queries, keys and values; the causal
    version; numbers of tokens and of attention scores of the designs of the chapter; the quantile loss."""
    Q = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    K = np.array([[1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
    Vv = np.array([[2.0, 0.0], [0.0, 2.0], [4.0, 4.0]])
    S = Q @ K.T / math.sqrt(2)
    A = softmax(S)
    O = A @ Vv
    M = np.tril(np.ones((3, 3), bool))
    Ac = softmax(np.where(M, S, -np.inf))
    out = {'S': S.round(3).tolist(), 'A': A.round(3).tolist(), 'O': O.round(3).tolist(),
           'Ac': Ac.round(3).tolist(), 'Oc': (Ac @ Vv).round(3).tolist()}
    # tokens and attention scores per layer and head
    L, P, S_ = 336, 16, 8
    n = (L - P) // S_ + 2
    out['patch'] = {'L': L, 'P': P, 'S': S_, 'N': n, 'scores_point': L * L, 'scores_patch': n * n,
                    'ratio': L * L / (n * n)}
    out['itrans'] = {'tokens_h1': 7 + 4, 'scores_h1': 11 ** 2}
    out['informer'] = {'L': 96, 'u': int(5 * math.ceil(math.log(96))), 'c': 5}
    out['autocorr'] = {'L': 96, 'k': int(1 * math.log(96)), 'k144': int(math.log(144))}
    # quantile loss of one forecast
    y, qs = 50.0, {0.1: 42.0, 0.5: 47.0, 0.9: 58.0}
    out['ql'] = {str(q): float(max(q * (y - v), (q - 1) * (y - v))) for q, v in qs.items()}
    out['ql_sum'] = float(sum(out['ql'].values()))
    return out


def fig_cost(save_it=True):
    """Number of attention scores per layer and head against the look-back L: time-step tokens L^2, patches of length
    16 with stride 8, variate tokens (7 channels and 4 time features of ETTh1), ProbSparse of Informer
    (u = 5 ln L active queries times L keys)."""
    Ls = np.array([96, 192, 336, 512, 720, 1440])
    point = Ls ** 2
    n = (Ls - 16) // 8 + 2
    patch = n ** 2
    var = np.full(len(Ls), 11 ** 2)
    prob = 5 * np.ceil(np.log(Ls)) * Ls
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for y, c, lab in ((point, st.Amber, 'Time-step tokens ($L^2$)'),
                      (prob, st.Forest, 'ProbSparse, Informer ($5 \\lceil \\ln L \\rceil L$)'),
                      (patch, st.IDAred, 'Patches, PatchTST ($N^2$, $P = 16$, $S = 8$)'),
                      (var, st.MainBlue, 'Variate tokens, iTransformer ($11^2$ on ETTh1)')):
        ax.plot(Ls, y, 'o-', color=c, lw=1.7, ms=5, label=lab)
    ax.set_yscale('log')
    ax.yaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, numticks=12))
    xlog(ax, Ls.tolist(), 'Look-back window $L$ (time steps)')
    ax.set_ylabel('Scores')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch8_cost', save_it)
    return {'L': Ls.tolist(), 'point': point.tolist(), 'patch': patch.tolist(), 'prob': prob.tolist(),
            'n': n.tolist()}


# =============================================================================
# 2. ETT DATA AND THE AUTO-CORRELATION OF AUTOFORMER
# =============================================================================
def ett_frame(name):
    df = pd.read_csv(os.path.join(DATA_DIR, 'ett', name + '.csv'), parse_dates=['date'])
    return df.iloc[:ROWS[name][2]].reset_index(drop=True)


def fig_ett_data(save_it=True):
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.2))
    out = {}
    for ax, name in zip(axs, ('ETTh1', 'ETTm2')):
        df = ett_frame(name)
        per = 24 if name == 'ETTh1' else 96
        ot = df['OT'].values
        xs = df['date'].values[::per][:len(ot) // per]
        ax.plot(xs, ot[:len(ot) // per * per].reshape(-1, per).mean(1), color=st.MainBlue, lw=0.9,
                label='Oil temperature (OT), daily mean')
        a, b, c = ROWS[name]
        ax.axvline(df['date'].iloc[a], color=st.IDAred, ls='--', lw=1.2, label='End of training (12 months)')
        ax.axvline(df['date'].iloc[b], color=st.Forest, ls='--', lw=1.2, label='End of validation (16 months)')
        ax.set_title(f'{name} ({"hourly" if name == "ETTh1" else "15 minutes"})')
        ax.set_ylabel('Degrees Celsius')
        ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=(1, 7)))
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b %Y'))
        out[name] = {'n': c, 'first': str(df['date'].iloc[0].date()), 'last': str(df['date'].iloc[-1].date()),
                     'end_train': str(df['date'].iloc[a - 1].date()), 'end_val': str(df['date'].iloc[b - 1].date()),
                     'n_tr': a, 'n_va': b - a, 'n_te': c - b, 'ot_min': float(ot.min()), 'ot_max': float(ot.max()),
                     'ot_mean_tr': float(ot[:a].mean()), 'ot_mean_te': float(ot[b:].mean()),
                     'channels': list(df.columns[1:])}
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch8_ett_data', save_it)
    return out


def fig_autocorr(save_it=True):
    """A 96-hour input window of the ETTh1 oil temperature (standardised with the training moments), its moving
    average of 25 steps (trend) and the remainder (seasonal part), and the circular auto-correlation of the seasonal
    part computed by FFT, R(tau) = IFFT(F conj(F)) / R(0), with the top k = floor(ln 96) lags chosen as in the
    Autoformer code (lag 0 included; R(tau) = R(96 - tau) for a circular correlation)."""
    df = ett_frame('ETTh1')
    a, b, _ = ROWS['ETTh1']
    ot = df['OT'].values
    z = (ot - ot[:a].mean()) / ot[:a].std()
    s0 = b + 1500
    x = z[s0 - 96:s0]
    p = 12
    xp = np.r_[np.full(p, x[0]), x, np.full(p, x[-1])]
    trend = np.convolve(xp, np.ones(25) / 25, mode='valid')
    seas = x - trend
    F = np.fft.rfft(seas)
    R = np.fft.irfft(F * np.conj(F), n=96)
    R = R / R[0]
    k = int(math.log(96))
    top = np.argsort(R)[::-1][:k]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    t = np.arange(-96, 0)
    axs[0].plot(t, x, color=st.DarkText, lw=1.0, label='Input window')
    axs[0].plot(t, trend, color=st.IDAred, lw=1.6, label='Trend (moving average, 25 steps)')
    axs[0].plot(t, seas, color=st.Teal, lw=1.2, label='Seasonal part')
    axs[0].set_xlabel('Hours before the forecast origin')
    axs[0].set_ylabel('OT, standardised')
    axs[0].set_title('Series decomposition')
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    axs[1].bar(np.arange(96), R, width=0.8, color=st.MainBlue, label='$R(\\tau)$ of the seasonal part')
    axs[1].bar(top, R[top], width=0.8, color=st.IDAred, label=f'Top $k = {k}$ lags')
    axs[1].set_xlabel('Lag $\\tau$ (hours)')
    axs[1].set_ylabel('Auto-correlation')
    axs[1].set_title('Auto-correlation by FFT')
    axs[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    plt.tight_layout()
    save('aits_ch8_autocorr', save_it)
    w = softmax(R[top])
    return {'start': str(df['date'].iloc[s0]), 'k': k, 'top_lags': sorted(top.tolist()), 'top_R': R[top].round(3).tolist(),
            'weights': w.round(3).tolist(), 'R24': float(R[24]), 'R12': float(R[12]),
            'trend_range': float(np.ptp(trend)), 'seas_range': float(np.ptp(seas))}


# =============================================================================
# 3. PatchTST, iTransformer, Autoformer ON ETT
# =============================================================================
def ett_row(r):
    return {'mse': float(r['test_mse']), 'mae': float(r['test_mae']), 'val': float(r['val_mse']),
            'epochs': int(r['epochs']), 'best_epoch': int(r['best_epoch']), 'secs': float(r['secs']),
            'npar': int(r['npar'])}


def model_table(model, datasets):
    out = {}
    for d in datasets:
        for h in ETT_H:
            r = cache(ett_key(d, model, h))
            if r is not None:
                out[f'{d}_{h}'] = ett_row(r)
                pk = f'{model}_{d}'
                if pk in PUB:
                    pm, pa = PUB[pk][h]
                    out[f'{d}_{h}'].update(pub_mse=pm, pub_mae=pa, gap_mse=100 * (out[f'{d}_{h}']['mse'] / pm - 1))
    return out


def scores_chart(model, datasets, name, extra=()):
    fig, axs = plt.subplots(1, len(datasets), figsize=(10 if len(datasets) == 2 else 6, 3.3), squeeze=False)
    for ax, d in zip(axs[0], datasets):
        rs = [cache(ett_key(d, model, h)) for h in ETT_H]
        ax.plot(ETT_H, [float(r['test_mse']) for r in rs], 'o-', color=COL[model], lw=1.8, ms=5,
                label=f'{NAMES[model]} (this chapter)')
        ax.plot(ETT_H, [PUB[f'{model}_{d}'][h][0] for h in ETT_H], 's--', color=COL[model], mfc='none', lw=1.2,
                ms=5, label=f'{NAMES[model]}, reported')
        for m in extra:
            if f'{m}_{d}' in PUB:
                ax.plot(ETT_H, [PUB[f'{m}_{d}'][h][0] for h in ETT_H], 'd--', color=COL[m], mfc='none', lw=1.2,
                        ms=5, label=f'{NAMES[m]}, reported')
        xlog(ax, ETT_H, 'Horizon $H$')
        if extra:                                                    # Informer reaches 3.4: log scale
            ax.set_yscale('log')
            ax.yaxis.set_major_locator(matplotlib.ticker.FixedLocator([0.2, 0.5, 1, 2]))
            ax.yaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter('%g'))
            ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
            ax.set_ylabel('Test MSE (log scale)')
        else:
            ax.set_ylabel('Test MSE (standardised)')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.13, 1, 1))
    save(name, True)


def fig_patch(save_it=True):
    need(*[ett_key(d, 'patchtst', h) for d in ('ETTh1', 'ETTm2') for h in ETT_H])
    out = {'m': model_table('patchtst', ('ETTh1', 'ETTm2'))}
    out['avg_gap'] = {d: float(np.mean([out['m'][f'{d}_{h}']['gap_mse'] for h in ETT_H])) for d in ('ETTh1', 'ETTm2')}
    scores_chart('patchtst', ('ETTh1', 'ETTm2'), 'aits_ch8_patch_scores')
    # attention map (mean over 512 test windows, OT channel, last layer, heads averaged), ETTh1, H = 96
    r = cache(ett_key('ETTh1', 'patchtst', 96))
    A = r['attn_mean']
    df = ett_frame('ETTh1')
    s0 = int(r['ex_start'])
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={'width_ratios': [1.35, 1]})
    L = 336
    x = df['OT'].values[s0 - L:s0 + 96]
    t = np.arange(-L, 96) / 24
    axs[0].plot(t, x, color=st.DarkText, lw=0.9, label='Observed OT')
    mu, sd = df['OT'].values[:ROWS['ETTh1'][0]].mean(), df['OT'].values[:ROWS['ETTh1'][0]].std()
    io = list(df.columns[1:]).index('OT')
    axs[0].plot(np.arange(96) / 24, mu + sd * r['ex'][io], color=COL['patchtst'], lw=1.6, label='PatchTST, $H = 96$')
    for j in range(0, L + 1, 8 * 6):
        axs[0].axvline((j - L) / 24, color=st.MainBlue, lw=0.5, alpha=0.25)
    axs[0].axvline(0, color=st.MainBlue, ls='--', lw=0.9)
    axs[0].set_xlabel('Days from the forecast origin (patch starts every 2 days marked)')
    axs[0].set_ylabel('Degrees Celsius')
    axs[0].set_title('Input of 336 hours: 42 patches of 16 hours')
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    im = axs[1].imshow(A, cmap='Blues', aspect='auto', origin='upper')
    axs[1].set_xlabel('Key patch')
    axs[1].set_ylabel('Query patch')
    axs[1].set_title('Mean attention, last layer')
    plt.colorbar(im, ax=axs[1], fraction=0.046)
    plt.tight_layout()
    save('aits_ch8_attn_map', save_it)
    col = A.mean(0)
    out['attn'] = {'last_patch_share': float(col[-1]), 'first_patch_share': float(col[0]), 'max_cell': float(A.max()), 'top_keys': np.argsort(col)[::-1][:5].tolist(),
                   'diag_mean': float(np.mean(np.diag(A))), 'uniform': 1 / A.shape[0], 'n': int(A.shape[0]),
                   'start': str(df['date'].iloc[s0]), 'max_col': float(col.max())}
    # lag profile: mean attention by the distance (in patches) between query and key
    n = A.shape[0]
    prof = np.array([np.mean(np.diag(A, -k)) for k in range(n)])
    out['attn']['lag_profile'] = prof.round(4).tolist()
    out['attn']['lag3'] = float(prof[3])                         # 3 patches = 24 hours
    # example forecast, ETTm2, H = 336
    r = cache(ett_key('ETTm2', 'patchtst', 336))
    df2 = ett_frame('ETTm2')
    s0 = int(r['ex_start'])
    a = ROWS['ETTm2'][0]
    mu2, sd2 = df2['OT'].values[:a].mean(), df2['OT'].values[:a].std()
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.plot(np.arange(-336, 336) / 96, df2['OT'].values[s0 - 336:s0 + 336], color=st.DarkText, lw=0.9,
            label='Observed OT')
    ax.plot(np.arange(336) / 96, mu2 + sd2 * r['ex'][io], color=COL['patchtst'], lw=1.6, label='PatchTST')
    ri = cache(ett_key('ETTm2', 'itrans', 336))
    if ri is not None and int(ri['ex_start']) == s0:
        ax.plot(np.arange(336) / 96, mu2 + sd2 * ri['ex'][io], color=COL['itrans'], lw=1.4, label='iTransformer')
    ax.axvline(0, color=st.MainBlue, ls='--', lw=0.9)
    ax.set_xlabel('Days from the forecast origin (ETTm2, 15-minute steps, $H = 336$)')
    ax.set_ylabel('Degrees Celsius')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch8_patch_example', save_it)
    out['example'] = {'start': str(df2['date'].iloc[s0]),
                      'mae_patch': float(np.abs(mu2 + sd2 * r['ex'][io] - df2['OT'].values[s0:s0 + 336]).mean())}
    # MSE by forecast step (ETTm2, H = 720) and by channel (ETTh1, H = 96)
    r7 = cache(ett_key('ETTm2', 'patchtst', 720))
    out['mse_h_720'] = {'first': float(r7['mse_h'][:96].mean()), 'last': float(r7['mse_h'][-96:].mean())}
    rc = cache(ett_key('ETTh1', 'patchtst', 96))
    out['mse_c'] = dict(zip(list(df.columns[1:]), [float(v) for v in rc['mse_c']]))
    return out


def fig_lookback(save_it=True):
    keys = [ett_key('ETTh1', m, 96, L) for m in ('patchtst', 'itrans') for L in LOOKBACK[m]]
    need(*keys)
    out = {}
    fig, ax = plt.subplots(figsize=(10, 3.3))
    for m in ('patchtst', 'itrans'):
        v = [float(cache(ett_key('ETTh1', m, 96, L))['test_mse']) for L in LOOKBACK[m]]
        out[m] = dict(zip([str(L) for L in LOOKBACK[m]], v))
        ax.plot(LOOKBACK[m], v, 'o-', color=COL[m], lw=1.8, ms=5, label=NAMES[m])
    xlog(ax, LOOKBACK['patchtst'], 'Look-back window $L$ (hours)')
    ax.set_ylabel('Test MSE')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch8_lookback', save_it)
    return out


def ablation():
    need('ch8_abl_nopatch', 'ch8_abl_mix', 'ch8_abl_none', ett_key('ETTh1', 'patchtst', 96))
    out = {}
    for k, name in (('pci', ett_key('ETTh1', 'patchtst', 96)), ('nopatch', 'ch8_abl_nopatch'), ('mix', 'ch8_abl_mix'),
                    ('none', 'ch8_abl_none')):
        out[k] = ett_row(cache(name))
        out[k]['pub_mse'], out[k]['pub_mae'] = PUB_ABL[k]
    return out


def fig_itrans(save_it=True):
    need(*[ett_key(d, 'itrans', h) for d in ('ETTh1', 'ETTm2') for h in ETT_H])
    out = {'m': model_table('itrans', ('ETTh1', 'ETTm2'))}
    out['avg_gap'] = {d: float(np.mean([out['m'][f'{d}_{h}']['gap_mse'] for h in ETT_H])) for d in ('ETTh1', 'ETTm2')}
    scores_chart('itrans', ('ETTh1', 'ETTm2'), 'aits_ch8_itrans_scores')
    r = cache(ett_key('ETTh1', 'itrans', 96))
    A = r['attn']
    labs = ett_frame('ETTh1').columns[1:].tolist() + ['hour', 'weekday', 'day', 'day of year']
    fig, ax = plt.subplots(figsize=(10, 4.6))
    im = ax.imshow(A, cmap='Blues', aspect='auto')
    ax.set_xticks(range(len(labs)))
    ax.set_xticklabels(labs, rotation=35, ha='right')
    ax.set_yticks(range(len(labs)))
    ax.set_yticklabels(labs)
    ax.set_xlabel('Key token')
    ax.set_ylabel('Query token')
    plt.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    plt.tight_layout()
    save('aits_ch8_itrans_attn', save_it)
    io = labs.index('OT')
    row = A[io]
    other = np.where(np.arange(len(labs)) == io, -1.0, row)
    out['attn'] = {'labels': labs, 'OT_row': row.round(3).tolist(), 'OT_top': labs[int(np.argmax(row))],
                   'OT_next': labs[int(np.argmax(other))], 'OT_next_w': float(other.max()),
                   'OT_self': float(row[io]), 'time_share': float(A[:7, 7:].sum(1).mean()),
                   'start': str(ett_frame('ETTh1')['date'].iloc[int(r['ex_start'])])}
    return out


def fig_autoformer(save_it=True):
    need(*[ett_key('ETTm2', 'autoformer', h) for h in ETT_H])
    out = {'m': model_table('autoformer', ('ETTm2',))}
    scores_chart('autoformer', ('ETTm2',), 'aits_ch8_autoformer', extra=('informer',))
    return out


def dm_pairs():
    """Diebold-Mariano tests on the window-level squared errors (mean over channels and steps) of every test window,
    HAC variance with H - 1 lags (the windows overlap), HLN correction."""
    out = {}
    for d in ('ETTh1', 'ETTm2'):
        for h in ETT_H:
            a, b = cache(ett_key(d, 'patchtst', h)), cache(ett_key(d, 'itrans', h))
            if a is None or b is None:
                continue
            out[f'{d}_{h}'] = dm_test(a['se_w'] - b['se_w'], h=h)
    return out


def fig_compare(save_it=True):
    need(*[ett_key(d, m, h) for d in ('ETTh1', 'ETTm2') for m in ('patchtst', 'itrans') for h in ETT_H])
    out = {'dm': dm_pairs(), 'ch7': {}}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for ax, d in zip(axs, ('ETTh1', 'ETTm2')):
        for m in ('patchtst', 'itrans', 'autoformer'):
            rs = [cache(ett_key(d, m, h)) for h in ETT_H]
            if all(r is not None for r in rs):
                ax.plot(ETT_H, [float(r['test_mse']) for r in rs], 'o-', color=COL[m], lw=1.8, ms=5, label=NAMES[m])
        for m in ('nbeats', 'nhits'):
            ks = [f'ch7_ett_{d}_{m}_{h}' for h in ETT_H]
            if have(*ks, ch=7):
                v = [float(np.mean(cache(k, ch=7)['test_mse'])) for k in ks]
                out['ch7'][f'{m}_{d}'] = dict(zip(map(str, ETT_H), v))
                ax.plot(ETT_H, v, 's--', color=COL[m], lw=1.3, ms=5, mfc='none', label=NAMES[m])
        xlog(ax, ETT_H, 'Horizon $H$')
        ax.set_ylabel('Test MSE (standardised)')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.14, 1, 1))
    save('aits_ch8_ett_all', save_it)
    # cost: weights and training time at H = 96 and 720
    cost = {}
    for d in ('ETTh1', 'ETTm2'):
        for m in ('patchtst', 'itrans', 'autoformer'):
            for h in (96, 720):
                r = cache(ett_key(d, m, h))
                if r is not None:
                    cost[f'{m}_{d}_{h}'] = {'npar': int(r['npar']), 'secs': float(r['secs']),
                                            'epochs': int(r['epochs'])}
    out['cost'] = cost
    return out


# =============================================================================
# 4. TFT ON THE DAY-AHEAD PRICES (EPF benchmark)
# =============================================================================
def epf_prices():
    d = os.path.join(DATA_DIR, 'electricity', 'epf_lago')
    fr = pd.read_csv(os.path.join(d, 'FR.csv'), parse_dates=[0], index_col=0)
    be = pd.read_csv(os.path.join(d, 'BE.csv'), parse_dates=[0], index_col=0)
    return pd.DataFrame({'FR': fr.iloc[:, 0].values, 'BE': be.iloc[:, 0].values, 'c': fr.iloc[:, 1].values,
                         'e': fr.iloc[:, 2].values}, index=fr.index)


def fig_epf_data(save_it=True):
    df = epf_prices()
    dm = df[['FR', 'BE']].resample('D').mean()
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.plot(dm.index, dm['FR'], color=st.MainBlue, lw=0.8, label='France, daily mean')
    ax.plot(dm.index, dm['BE'], color=st.IDAred, lw=0.8, label='Belgium, daily mean')
    ax.axvspan(pd.Timestamp('2015-01-01'), pd.Timestamp('2016-12-31'), color=st.MainBlue, alpha=0.12,
               label='Test years 2015 and 2016')
    ax.set_ylabel('EUR/MWh')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch8_epf_data', save_it)
    hp = df[['FR', 'BE']]
    return {'first': str(df.index[0].date()), 'last': str(df.index[-1].date()), 'n_hours': int(len(df)),
            'max': {m: float(hp[m].max()) for m in MARKETS}, 'min': {m: float(hp[m].min()) for m in MARKETS},
            'mean_test': {m: float(hp[m]['2015':'2016'].mean()) for m in MARKETS},
            'corr_c_FR': float(np.corrcoef(df['c'], df['FR'])[0, 1]),
            'corr_e_FR': float(np.corrcoef(df['e'], df['FR'])[0, 1]),
            'corr_FR_BE': float(np.corrcoef(df['FR'], df['BE'])[0, 1]),
            'max_day_BE': str(hp['BE'].idxmax().date())}


def epf_forecasts():
    need(*[f'ch8_tft_epf_{y}' for y in EPF_YEARS])
    fdir = os.path.join(DATA_DIR, 'electricity', 'epf_lago', 'forecasts')
    lear = np.load(os.path.join(fdir, 'LEAR_sep.npz'), allow_pickle=True)
    sn = np.load(os.path.join(fdir, 'SNaive_sep.npz'), allow_pickle=True)
    days = pd.DatetimeIndex(lear['days'].astype(str))
    Q = np.concatenate([cache(f'ch8_tft_epf_{y}')['Q'] for y in EPF_YEARS])          # (731, 2, 24, 3)
    tdays = pd.DatetimeIndex(np.concatenate([cache(f'ch8_tft_epf_{y}')['days'] for y in EPF_YEARS]))
    assert (tdays == days).all()
    df = epf_prices()
    Y = np.stack([df[m].values.reshape(-1, 24) for m in MARKETS], 1)                   # (days, 2, 24)
    alld = pd.DatetimeIndex(df.index[::24].normalize())
    Y = Y[np.searchsorted(alld, days)]
    return days, Y, Q, lear['F'], sn['F']


def fig_tft_epf(save_it=True):
    days, Y, Q, FL, FS = epf_forecasts()
    out = {'n_days': len(days), 'm': {}, 'dm': {}, 'year': {}}
    F = {'TFT (median)': Q[..., 1], 'LEAR': FL, 'Naive': FS}
    for j, m in enumerate(MARKETS):
        for k, f in F.items():
            out['m'][f'{m}|{k}'] = float(np.abs(Y[:, j] - f[:, j]).mean())
            for y in EPF_YEARS:
                s = days.year == y
                out['year'][f'{m}|{k}|{y}'] = float(np.abs(Y[s, j] - f[s, j]).mean())
        # DM test of Lago et al. (2021): daily L1 norm of the 24 errors
        e_t = np.abs(Y[:, j] - Q[:, j, :, 1]).sum(1)
        for k in ('LEAR', 'Naive'):
            out['dm'][f'{m}|{k}'] = dm_test(e_t - np.abs(Y[:, j] - F[k][:, j]).sum(1), h=1)
        inside = (Y[:, j] >= Q[:, j, :, 0]) & (Y[:, j] <= Q[:, j, :, 2])
        out['m'][f'{m}|cover80'] = float(inside.mean())
        out['m'][f'{m}|width80'] = float((Q[:, j, :, 2] - Q[:, j, :, 0]).mean())
        out['m'][f'{m}|cover_hour'] = inside.mean(0).round(3).tolist()
        for qi, q in enumerate(QUANT):
            out['m'][f'{m}|below{q}'] = float((Y[:, j] <= Q[:, j, :, qi]).mean())
        # q-risk of the TFT quantiles (equation 26 of Lim et al.)
        for qi, q in ((1, 0.5), (2, 0.9)):
            d_ = Y[:, j] - Q[:, j, :, qi]
            out['m'][f'{m}|qrisk{q}'] = float(2 * np.sum(np.maximum(q * d_, (q - 1) * d_)) / np.abs(Y[:, j]).sum())
    # chart 1: MAE by market and year
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.2))
    w = 0.26
    for ax, m in zip(axs, MARKETS):
        for i, (k, c) in enumerate((('Naive', COL['snaive']), ('LEAR', COL['lear']), ('TFT (median)', COL['tft']))):
            ax.bar(np.arange(2) + (i - 1) * w, [out['year'][f'{m}|{k}|{y}'] for y in EPF_YEARS], w, color=c, label=k)
        ax.set_xticks(range(2))
        ax.set_xticklabels([str(y) for y in EPF_YEARS])
        ax.set_ylabel('MAE (EUR/MWh)')
        ax.set_title({'FR': 'France', 'BE': 'Belgium'}[m])
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch8_tft_epf_scores', save_it)
    # chart 2: one week of 2016, Belgium: interval, median, LEAR, observed
    j = MARKETS.index('BE')
    d0 = int(np.searchsorted(days, pd.Timestamp('2016-11-14')))
    sl = slice(d0, d0 + 7)
    t = pd.date_range(days[d0], periods=7 * 24, freq='h')
    fig, ax = plt.subplots(figsize=(10, 3.3))
    ax.fill_between(t, Q[sl, j, :, 0].ravel(), Q[sl, j, :, 2].ravel(), color=st.IDAred, alpha=0.3,
                    label='TFT 0.1 to 0.9 quantiles')
    ax.plot(t, Q[sl, j, :, 1].ravel(), color=st.IDAred, lw=1.4, label='TFT median')
    ax.plot(t, FL[sl, j].ravel(), color=st.MainBlue, lw=1.2, ls='--', label='LEAR')
    ax.plot(t, Y[sl, j].ravel(), color=st.DarkText, lw=1.1, label='Observed price')
    ax.set_ylabel('EUR/MWh')
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%a %d %b %Y'))
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch8_tft_fan', save_it)
    out['week'] = {'first': str(days[d0].date()), 'last': str(days[d0 + 6].date()),
                   'cover': float(((Y[sl, j] >= Q[sl, j, :, 0]) & (Y[sl, j] <= Q[sl, j, :, 2])).mean()),
                   'mae_tft': float(np.abs(Y[sl, j] - Q[sl, j, :, 1]).mean()),
                   'mae_lear': float(np.abs(Y[sl, j] - FL[sl, j]).mean())}
    # training facts
    for y in EPF_YEARS:
        r = cache(f'ch8_tft_epf_{y}')
        out[f'fit{y}'] = {'epochs': int(len(r['hist'])), 'best': kept_epoch(r['hist']),
                          'secs': float(r['secs']), 'npar': int(r['npar']), 'n_train': int(r['n_train']),
                          'n_valid': int(r['n_valid'])}
    return out


def tft_interp_epf():
    """Variable selection weights (mean over the test windows and time steps) and the attention of the decoder steps
    by distance to the key, averaged over both fits."""
    rs = [cache(f'ch8_tft_epf_{y}') for y in EPF_YEARS]
    known = [str(k) for k in rs[0]['known']]
    wh = np.mean([r['w_h'] for r in rs], 0)          # past: known inputs, then the price
    wf = np.mean([r['w_f'] for r in rs], 0)
    att = np.mean([r['att'] for r in rs], 0)         # (24, 192)
    past = dict(zip([KNOWN[k] for k in known] + ['Price'], wh.tolist()))
    fut = dict(zip([KNOWN[k] for k in known], wf.tolist()))
    by_fit = {y: dict(zip([KNOWN[k] for k in known] + ['Price'], r['w_h'].tolist())) for y, r in zip(EPF_YEARS, rs)}
    return past, fut, att, by_fit


def lag_profile(att, T_enc=168):
    """Mean attention of the decoder steps on the encoder positions, by lag = query position - key position."""
    n_dec, T = att.shape
    prof = np.zeros(T)
    cnt = np.zeros(T)
    for i in range(n_dec):
        q = T_enc + i
        for kpos in range(q + 1):
            prof[q - kpos] += att[i, kpos]
            cnt[q - kpos] += 1
    return prof / np.maximum(cnt, 1)


def fig_tft_interp(save_it=True):
    need(*[f'ch8_tft_epf_{y}' for y in EPF_YEARS])
    past, fut, att, by_fit = tft_interp_epf()
    out = {'epf_past': past, 'epf_future': fut, 'epf_by_fit': {str(k): v for k, v in by_fit.items()}}
    have_el = have('ch8_tft_elec')
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    ks = list(past)
    axs[0].barh(np.arange(len(ks)) + 0.2, [past[k] for k in ks], 0.4, color=st.MainBlue, label='Past inputs')
    axs[0].barh([i - 0.2 for i, k in enumerate(ks) if k in fut], [fut[k] for k in ks if k in fut], 0.4,
                color=st.IDAred, label='Known future inputs')
    axs[0].set_yticks(range(len(ks)))
    axs[0].set_yticklabels(ks)
    axs[0].invert_yaxis()
    axs[0].set_xlabel('Mean selection weight')
    axs[0].set_title('Variable selection, prices')
    axs[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    prof = lag_profile(att)
    lags = np.arange(1, 169)
    axs[1].plot(lags, prof[1:169], color=st.IDAred, lw=1.4, label='Prices (France and Belgium)')
    out['epf_lag'] = {'24': float(prof[24]), '168': float(prof[168]), 'mean': float(prof[1:169].mean()),
                      'top': (np.argsort(prof[1:169])[::-1][:5] + 1).tolist()}
    if have_el:
        r = cache('ch8_tft_elec')
        pe = lag_profile(r['att'])
        axs[1].plot(lags, pe[1:169], color=st.MainBlue, lw=1.4, label='Electricity customers')
        out['elec_lag'] = {'24': float(pe[24]), '168': float(pe[168]), 'mean': float(pe[1:169].mean()),
                           'top': (np.argsort(pe[1:169])[::-1][:5] + 1).tolist()}
        names = ['Hour of day', 'Day of week', 'Time index']
        out['elec_past'] = dict(zip(names + ['Power usage'], r['w_h'].tolist()))
        out['elec_future'] = dict(zip(names, r['w_f'].tolist()))
    for k in range(24, 169, 24):
        axs[1].axvline(k, color=st.MainBlue, lw=0.5, alpha=0.25)
    axs[1].set_xlabel('Lag between query and key (hours)')
    axs[1].set_ylabel('Weight')
    axs[1].set_title('Attention by lag')
    axs[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    plt.tight_layout()
    save('aits_ch8_tft_interp', save_it)
    return out


# =============================================================================
# 5. TFT ON THE UCI ELECTRICITY DATA (Lim et al. 2021)
# =============================================================================
def qrisk(Y, F, q):
    d = Y - F
    return float(2 * np.sum(np.maximum(q * d, (q - 1) * d)) / np.sum(np.abs(Y)))


def fig_tft_elec(save_it=True):
    need('ch8_tft_elec')
    r = cache('ch8_tft_elec')
    Q, Y = r['Q'], r['Y']
    out = {'n_ids': int(len(np.unique(r['ids']))), 'n_windows': int(len(Y)), 'p50': qrisk(Y, Q[..., 1], 0.5),
           'p90': qrisk(Y, Q[..., 2], 0.9), 'p10': qrisk(Y, Q[..., 0], 0.1),
           'cover80': float(((Y >= Q[..., 0]) & (Y <= Q[..., 2])).mean()),
           'epochs': int(len(r['hist'])), 'best': kept_epoch(r['hist']), 'secs': float(r['secs']),
           'npar': int(r['npar']), 'n_train': int(r['n_train']), 'n_valid': int(r['n_valid'])}
    out['pub'] = {k: list(v) for k, v in PUB_TFT.items()}
    t0 = pd.Timestamp('2011-01-01')                                 # day counts of the authors' code (ch8_nets.ELEC)
    out['dates'] = {'valid_first': str((t0 + pd.Timedelta(days=1315)).date()),
                    'test_first': str((t0 + pd.Timedelta(days=1339)).date()),
                    'test_last': str((t0 + pd.Timedelta(days=1345)).date())}
    # daily origins at 00:00 (the 7 forecasts of the DeepAR protocol of Chapter 6)
    hrs = r['t_first'] % 24
    sel = hrs == 0
    ids = r['ids'][sel]
    Yd, Qd = Y[sel], Q[sel]
    day = (r['t_first'][sel] - r['t_first'][sel].min()) // 24
    out['daily'] = {'TFT': {'p50': qrisk(Yd, Qd[..., 1], 0.5), 'p90': qrisk(Yd, Qd[..., 2], 0.9)}}
    dp = cache('ch6_elec_deepar', ch=6)
    lg = cache('ch6_elec_lgb', ch=6)
    if dp is not None:
        el = pd.read_csv(os.path.join(DATA_DIR, 'electricity', 'uci_electricity_hourly_2014.csv.gz'),
                         index_col='time', parse_dates=True)
        Z = el.values.T
        T0 = int(np.searchsorted(el.index, pd.Timestamp('2014-09-01')))
        idx = T0 + 24 * day[:, None] + np.arange(24)[None, :]
        Y6 = Z[ids[:, None], idx]
        out['daily']['DeepAR (Chapter 6)'] = {'p50': qrisk(Y6, dp['q50'][day, ids], 0.5),
                                              'p90': qrisk(Y6, dp['q90'][day, ids], 0.9)}
        if lg is not None:
            out['daily']['LightGBM (Chapter 6)'] = {'p50': qrisk(Y6, lg['F'][day, ids], 0.5)}
        out['daily']['Seasonal naive (168)'] = {'p50': qrisk(Y6, Z[ids[:, None], idx - 168], 0.5)}
        out['daily_check'] = float(np.abs(Y6 - Yd).max())
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    labs = ['TFT (this chapter)', 'TFT, reported', 'DeepAR, reported']
    v50 = [out['p50'], PUB_TFT['TFT'][0], PUB_TFT['DeepAR'][0]]
    v90 = [out['p90'], PUB_TFT['TFT'][1], PUB_TFT['DeepAR'][1]]
    cs = [st.IDAred, st.Amber, st.Forest]
    for ax, v, tt in ((axs[0], v50, 'P50 q-Risk'), (axs[1], v90, 'P90 q-Risk')):
        ax.bar(range(3), v, color=cs)
        ax.set_xticks(range(3))
        ax.set_xticklabels(labs, rotation=12)
        ax.set_title(tt)
        for i, x in enumerate(v):
            ax.text(i, x, f'{x:.3f}', ha='center', va='bottom', fontsize=11)
    axs[0].set_ylabel('q-Risk')
    plt.tight_layout()
    save('aits_ch8_tft_elec', save_it)
    return out


# =============================================================================
# MAIN
# =============================================================================
STEPS = [('ett_data', fig_ett_data), ('cost', fig_cost), ('autocorr', fig_autocorr), ('epf_data', fig_epf_data),
         ('patch', fig_patch), ('lookback', fig_lookback), ('ablation', ablation), ('itrans', fig_itrans),
         ('autoformer', fig_autoformer), ('compare', fig_compare), ('tft_epf', fig_tft_epf),
         ('tft_interp', fig_tft_interp), ('tft_elec', fig_tft_elec)]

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
    N['pub_tft'] = {k: list(v) for k, v in PUB_TFT.items()}
    with open(NUMBERS, 'w') as fh:
        json.dump(N, fh, indent=1, default=float)
    print('saved', NUMBERS)
