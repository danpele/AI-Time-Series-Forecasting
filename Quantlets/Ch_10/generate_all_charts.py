"""
generate_all_charts.py -- charts and numbers of Chapter 10 (AITS): time series foundation models I, pretraining,
tokenisation and zero-shot forecasting
================================================================================================================
The zero-shot forecasts are computed by ch10_fm.py (one cache file per model and task in Quantlets/Ch_10/cache); the
Chapter 9 caches and numbers give the reference rows of the trained models on ETT. This script reads the caches,
scores the forecasts and draws the charts. A step whose caches are missing is skipped.
  * tokens    -- the Chronos tokeniser (mean scaling, 4094 uniform bins on [-15, 15]) on four weeks of the Romanian load;
  * synth     -- KernelSynth (Gaussian-process kernels combined by + and x) and TSMixup (Dirichlet mixtures of
                 mean-scaled series), our own implementations of Algorithms 1 and 2 of Ansari et al. (2024);
  * bench2    -- Chronos Benchmark II: our WQL and MASE of Chronos-T5 small, Chronos-Bolt small and base and the
                 seasonal naive forecast against Tables 9 and 10 of Ansari et al. (2024) and the result files of the
                 Chronos repository;
  * series    -- the seven series and their evaluation periods;
  * scores    -- zero-shot Chronos-Bolt, TimesFM 2.5 and Moirai 2.0 against the statistical benchmarks of Chapter 2
                 (seasonal naive, AutoETS, AutoTheta, AutoARIMA and their combination): MASE, WQL, relative scores,
                 geometric means, Diebold-Mariano tests, an example forecast, the four Chronos-Bolt sizes;
  * context   -- the context-length study (64 to 2048 values);
  * ett       -- ETTh1 and ETTm2: zero-shot models against the trained models of Chapters 7-9 on the same test
                 windows; the pretraining overlap declared by each model;
  * worked    -- small worked examples of the slides (tokens, patches, mixture weights).
Output: charts/aits_ch10_*.pdf/.png, Quantlets/Ch_10/ch10_numbers.json
Run:  python3 Quantlets/Ch_10/generate_all_charts.py [step ...]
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
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker                                    # noqa: E402
import matplotlib.dates                                            # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import aits_style as st                                            # noqa: E402
from fm_core import dm_test, gmean                                 # noqa: E402
from ch10_fm import (SERIES, load_series, origins, TAUS, MODELS, CTX_MAX, CTX_L, ETT_ROWS, ETT_H, ETT_L,   # noqa: E402
                     ETT_STRIDE, B2)
from scipy import stats                                            # noqa: E402

warnings.filterwarnings('ignore')
CACHES = {n: os.path.join(HERE, '..', f'Ch_{n:02d}', 'cache') for n in (9, 10)}
NUMBERS = os.path.join(HERE, 'ch10_numbers.json')
CH9_NUMBERS = os.path.join(HERE, '..', 'Ch_09', 'ch9_numbers.json')
SEED = 2026

STATS = ['snaive', 'ets', 'theta', 'arima', 'comb']
FMS = ['bolt_base', 'timesfm25', 'moirai2']
BOLTS = ['bolt_tiny', 'bolt_mini', 'bolt_small', 'bolt_base']
NAMES = {'snaive': 'Seasonal naive', 'ets': 'AutoETS', 'theta': 'AutoTheta', 'arima': 'AutoARIMA',
         'comb': 'Combination (ETS, Theta, ARIMA)', 'bolt_tiny': 'Chronos-Bolt tiny', 'bolt_mini': 'Chronos-Bolt mini',
         'bolt_small': 'Chronos-Bolt small', 'bolt_base': 'Chronos-Bolt base', 'timesfm25': 'TimesFM 2.5',
         'moirai2': 'Moirai 2.0 small', 't5_small': 'Chronos-T5 small'}
COL = {'snaive': st.Amber, 'ets': st.Forest, 'theta': st.Amber, 'arima': st.Purple, 'comb': st.Orange,
       'bolt_base': st.IDAred, 'timesfm25': st.MainBlue, 'moirai2': st.Teal, 'bolt_tiny': st.Amber,
       'bolt_mini': st.Orange, 'bolt_small': st.Purple, 't5_small': st.Forest}
SHORT = {'ro_load': 'Romanian load', 'de_price': 'German price', 'ett_ot': 'ETTh1 OT', 'uci_elec': 'UCI electricity',
         'jena_temp': 'Jena temperature', 'm5_foods': 'M5 FOODS_3', 'indpro': 'US industrial production'}
PARAMS = {'bolt_tiny': 9, 'bolt_mini': 21, 'bolt_small': 48, 'bolt_base': 205, 'timesfm25': 200, 'moirai2': 11.4}

# --- published numbers, from the cited tables ------------------------------------------------------------------------
# Ansari et al. (2024), Appendix E: Table 9 (WQL) and Table 10 (MASE), Chronos-T5 (Small) and Seasonal Naive,
# Benchmark II; the Chronos-Bolt rows are the result files of the Chronos repository (scripts/evaluation/results).
PUB_T5 = {   # dataset: (WQL small, WQL seasonal naive, MASE small, MASE seasonal naive)
    'monash_australian_electricity': (0.074, 0.084, 1.399, 1.253), 'monash_car_parts': (1.029, 1.600, 0.887, 1.201),
    'monash_cif_2016': (0.015, 0.015, 0.989, 1.289), 'monash_covid_deaths': (0.059, 0.133, 42.670, 46.912),
    'ercot': (0.018, 0.037, 0.573, 0.761), 'exchange_rate': (0.013, 0.013, 2.252, 1.740),
    'monash_fred_md': (0.017, 0.122, 0.496, 1.101), 'monash_hospital': (0.057, 0.073, 0.815, 0.921),
    'monash_m1_monthly': (0.139, 0.191, 1.169, 1.314), 'monash_m1_quarterly': (0.103, 0.150, 1.764, 2.078),
    'monash_m1_yearly': (0.172, 0.209, 4.659, 4.894), 'monash_m3_monthly': (0.100, 0.149, 0.885, 1.146),
    'monash_m3_quarterly': (0.079, 0.101, 1.256, 1.425), 'monash_m3_yearly': (0.155, 0.167, 3.276, 3.172),
    'nn5': (0.169, 0.425, 0.615, 1.292), 'monash_nn5_weekly': (0.090, 0.123, 0.944, 1.063),
    'monash_tourism_monthly': (0.113, 0.104, 1.900, 1.631), 'monash_tourism_quarterly': (0.069, 0.119, 1.730, 1.699),
    'monash_tourism_yearly': (0.200, 0.209, 3.901, 3.552), 'monash_weather': (0.143, 0.217, 0.836, 1.004),
}
PUB_T5_AGG = {'small': (0.667, 0.841), 'base': (0.662, 0.832), 'large': (0.645, 0.823)}   # Figure 5: WQL, MASE
PUB_BOLT = os.path.join(HERE, 'pub_chronos_results.csv')     # the result files of the Chronos repository
# Woo et al. (2024), Table 6: zero-shot Moirai on the long-horizon benchmark (mean over H = 96 ... 720), MSE and MAE
PUB_MOIRAI = {'ETTh1': {'small': (0.400, 0.424), 'base': (0.434, 0.438), 'large': (0.510, 0.469)},
              'ETTm2': {'small': (0.300, 0.341), 'base': (0.272, 0.321), 'large': (0.276, 0.320)}}

# --- pretraining overlap of the seven series, as declared by the authors ----------------------------------------------
# Chronos: Ansari et al. (2024), Table 3 (Electricity in Benchmark I = training; ETT, M5, FRED-MD in Benchmark II);
# TimesFM 2.5 and Moirai 2.0: the tasks flagged trained_on_this_dataset in the fev-bench result files
# (data/benchmarks/fev_bench); Moirai 2.0 also trains on the train splits of the GIFT-Eval data sets (Liu et al. 2025,
# Section 4), among them electricity, ett1/ett2 and jena_weather.
LEAK = {'ro_load': ('no', 'no', 'no'), 'de_price': ('no', 'no', 'no'), 'ett_ot': ('no', 'no', 'yes'),
        'uci_elec': ('yes', 'no', 'yes'), 'jena_temp': ('no', 'no', 'yes'), 'm5_foods': ('no', 'yes', 'yes'),
        'indpro': ('no', 'yes', 'yes')}


def save(name, save_it=True):
    st.check_no_grey(plt.gcf())
    if save_it:
        st.save_fig(name)
    else:
        plt.show()
        plt.close()


class Missing(Exception):
    pass


def have(*names, ch=10):
    return all(os.path.exists(os.path.join(CACHES[ch], n + '.npz')) for n in names)


def need(*names, ch=10):
    miss = [n for n in names if not have(n, ch=ch)]
    if miss:
        raise Missing(', '.join(miss[:3]) + (f' and {len(miss) - 3} more' if len(miss) > 3 else ''))


def cache(name, ch=10):
    need(name, ch=ch)
    z = np.load(os.path.join(CACHES[ch], name + '.npz'), allow_pickle=False)
    return {k: z[k] for k in z.files}


def date_str(ts):
    ts = pd.Timestamp(ts)
    return f'{ts.day} {ts:%B %Y}'


# =============================================================================
# SCORES
# =============================================================================
def pinball_sum(Y, Q):
    """Summed pinball loss over origins and steps, for each level (shape: levels)."""
    taus = np.asarray(TAUS)
    u = Y[..., None] - Q
    return np.maximum(taus * u, (taus - 1) * u).sum(axis=tuple(range(Y.ndim)))


def wql(Y, Q):
    """Weighted quantile loss: mean over the 9 levels of 2 x summed pinball loss / summed |y| (Ansari et al. 2024)."""
    return float(np.mean(2 * pinball_sum(Y, Q) / np.abs(Y).sum()))


def mase_scales(y, pos, m):
    """Scale of MASE at each origin: in-sample MAE of the seasonal naive forecast (lag m) over the context."""
    out = []
    for p in pos:
        x = y[max(0, p - CTX_MAX):p]
        out.append(np.mean(np.abs(x[m:] - x[:-m])))
    return np.array(out)


def series_forecasts(s):
    """Realised values, MASE scales and the quantile forecasts of every model at the origins of series s."""
    y = load_series(s)
    pos = origins(s, y)
    H, m = SERIES[s][3], SERIES[s][4]
    Y = np.stack([y.values[p:p + H] for p in pos])
    F = {}
    S = cache(f'stat_{s}')
    for k in STATS[:-1]:
        F[k] = S[k]
    F['comb'] = np.sort((S['ets'] + S['theta'] + S['arima']) / 3, axis=-1)
    for k in BOLTS + ['timesfm25', 'moirai2']:
        if have(f'ser_{k}_{s}'):
            F[k] = cache(f'ser_{k}_{s}')['Q']
    return y, pos, Y, mase_scales(y.values, pos, m), F


def score_one(Y, Q, scale):
    e = np.abs(Y - Q[..., 4]).mean(axis=1) / scale                     # MASE of each origin
    return {'mase': float(e.mean()), 'wql': float(wql(Y, Q)), 'mase_o': e,
            'cov80': float(np.mean((Y >= Q[..., 0]) & (Y <= Q[..., 8])))}


def overlap_lags(s):
    """Lags for the HAC variance of the DM test: the number of origins whose target windows overlap."""
    H, step = SERIES[s][3], SERIES[s][8]
    n, unit = int(step[:-1] if step[-1] == 'D' else step[:-2]), step[-1] if step[-1] == 'D' else 'MS'
    per = 24 * n if SERIES[s][2] == 'hourly' else n
    return int(np.ceil(H / per))


def fig_series(save_it=True):
    fig, axs = plt.subplots(2, 4, figsize=(9, 3.6))
    out = {}
    for ax, s in zip(axs.ravel(), SERIES):
        y = load_series(s)
        pos = origins(s, y)
        H = SERIES[s][3]
        a, b = y.index[pos[0]], y.index[pos[-1] + H - 1]
        span = {'hourly': pd.Timedelta(days=150), 'daily': pd.Timedelta(days=900), 'monthly': pd.Timedelta(days=365 * 20)}
        lo = max(y.index[0], a - span[SERIES[s][2]])
        w = y[(y.index >= lo) & (y.index <= b)]
        if SERIES[s][2] == 'hourly':
            w = w.resample('D').mean()
        ax.plot(w.index, w.values, color=st.MainBlue, lw=0.9, label='Series (hourly series: daily means)')
        ax.axvspan(a, b, color=st.Amber, alpha=0.3, lw=0, label='Evaluation period (rolling origins)')
        ax.set_title(f'{SHORT[s]} ({SERIES[s][1]})', fontsize=9)
        ax.xaxis.set_major_locator(matplotlib.dates.YearLocator(10 if SERIES[s][2] == 'monthly' else 1))
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(3))
        ax.tick_params(labelsize=8)
        out[s] = {'n': int(len(y)), 'first': str(y.index[0])[:10], 'last': str(y.index[-1])[:10],
                  'n_orig': int(len(pos)), 'a': str(a)[:10], 'b': str(y.index[pos[-1]])[:10], 'H': H,
                  'm': SERIES[s][4], 'ctx_min': int(min(CTX_MAX, pos[0])), 'unit': SERIES[s][1],
                  'freq': SERIES[s][2], 'name': SERIES[s][0], 'step': SERIES[s][8]}
    axs.ravel()[-1].axis('off')
    st.fig_legend_bottom(fig, ncol=2, y=0.0)
    plt.tight_layout(rect=(0, 0.07, 1, 1))
    save('aits_ch10_series', save_it)
    return out


def fig_scores(save_it=True):
    for s in SERIES:
        need(f'stat_{s}', *[f'ser_{k}_{s}' for k in BOLTS + ['timesfm25', 'moirai2']])
    R, DM, FAN = {}, {}, {}
    for s in SERIES:
        y, pos, Y, sc, F = series_forecasts(s)
        R[s] = {k: score_one(Y, Q, sc) for k, Q in F.items()}
        best = min(STATS, key=lambda k: R[s][k]['mase'])
        DM[s] = {'best': best}
        for k in FMS:
            d = R[s][k]['mase_o'] - R[s][best]['mase_o']
            DM[s][k] = dm_test(d, h=overlap_lags(s))
    models = STATS + FMS
    rel = {k: {s: {'mase': R[s][k]['mase'] / R[s]['snaive']['mase'], 'wql': R[s][k]['wql'] / R[s]['snaive']['wql']}
               for s in SERIES} for k in STATS + BOLTS + ['timesfm25', 'moirai2']}
    agg = {k: {'mase': gmean([rel[k][s]['mase'] for s in SERIES]), 'wql': gmean([rel[k][s]['wql'] for s in SERIES])}
           for k in rel}
    # chart 1: relative MASE by series (dot plot)
    for metric, name, lab in (('mase', 'aits_ch10_ser_mase', 'MASE relative to the seasonal naive forecast'),
                              ('wql', 'aits_ch10_ser_wql', 'WQL relative to the seasonal naive forecast')):
        fig, ax = plt.subplots(figsize=(10, 4.6))
        ss = list(SERIES)
        for j, k in enumerate(models[1:]):
            v = [rel[k][s][metric] for s in ss]
            ax.scatter(v, np.arange(len(ss)) + 0.1 * (j - 3), s=34 if k in FMS else 22, color=COL[k],
                       marker='o' if k in FMS else 's', label=NAMES[k], zorder=3)
        ax.axvline(1, color=st.DarkText, ls='--', lw=1)
        ax.set_yticks(range(len(ss)))
        ax.set_yticklabels([SHORT[s] for s in ss])
        ax.invert_yaxis()
        ax.set_xlabel(lab + ' (1 = seasonal naive)')
        st.legend_outside_bottom(ax, ncol=4, y=-0.2)
        plt.tight_layout()
        save(name, save_it)
    # chart 2: the opening chart, geometric means over the seven series
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    order = ['ets', 'theta', 'arima', 'comb'] + FMS
    for ax, metric, ttl in zip(axs, ('mase', 'wql'), ('MASE', 'WQL')):
        v = [agg[k][metric] for k in order]
        ax.barh(np.arange(len(order)), v, color=[COL[k] for k in order])
        for i, x in enumerate(v):
            ax.text(x + 0.01, i, f'{x:.3f}', va='center', fontsize=10)
        ax.axvline(1, color=st.DarkText, ls='--', lw=1)
        ax.set_yticks(range(len(order)))
        ax.set_yticklabels([NAMES[k] for k in order])
        ax.invert_yaxis()
        ax.set_xlabel(f'Relative {ttl}, geometric mean over 7 series')
        ax.set_xlim(0, max(v) * 1.18)
    plt.tight_layout()
    save('aits_ch10_opening', save_it)
    # chart 3: the four sizes of Chronos-Bolt
    fig, ax = plt.subplots(figsize=(9, 3.8))
    for metric, mk, ls in (('wql', 'o', '-'), ('mase', 's', '--')):
        x = [PARAMS[k] for k in BOLTS]
        ax.plot(x, [agg[k][metric] for k in BOLTS], ls, marker=mk, color=st.IDAred,
                label=f'Chronos-Bolt, relative {metric.upper()}')
        for k, c in (('timesfm25', COL['timesfm25']), ('moirai2', COL['moirai2'])):
            ax.scatter([PARAMS[k]], [agg[k][metric]], marker=mk, s=45, color=c, zorder=3,
                       label=f'{NAMES[k]}, relative {metric.upper()}')
    ax.set_xscale('log')
    ax.set_xticks([9, 21, 48, 100, 205])
    ax.set_xticklabels(['9', '21', '48', '100', '205'])
    ax.set_xlabel('Parameters (millions, log scale)')
    ax.set_ylabel('Geometric mean over 7 series')
    st.legend_outside_bottom(ax, ncol=3, y=-0.24)
    plt.tight_layout()
    save('aits_ch10_sizes', save_it)
    # chart 4: example forecasts on the Romanian load
    s = 'ro_load'
    y, pos, Y, sc, F = series_forecasts(s)
    j = len(pos) - 1
    p = pos[j]
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
    hist = y.iloc[p - 72:p]
    t = y.index[p:p + 24]
    for ax, k in zip(axs, FMS):
        Q = F[k][j]
        ax.plot(hist.index, hist.values, color=st.MainBlue, lw=1.1, label='Load before the origin')
        ax.fill_between(t, Q[:, 0], Q[:, 8], color=COL[k], alpha=0.3, lw=0, label='10%-90% band of the model')
        ax.plot(t, Q[:, 4], color=COL[k], lw=1.6, label='Median of the model')
        ax.plot(t, Y[j], color=st.Forest, lw=1.4, label='Actual load')
        ax.plot(t, F['ets'][j][:, 4], color=st.Purple, lw=1.1, ls='--', label='AutoETS (Chapter 2)')
        ax.set_title(NAMES[k], fontsize=11)
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b %Y'))
        ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(interval=2))
        ax.tick_params(labelsize=8)
        FAN[k] = {'mae': float(np.abs(Y[j] - Q[:, 4]).mean()),
                  'cov': float(np.mean((Y[j] >= Q[:, 0]) & (Y[j] <= Q[:, 8])))}
    FAN['ets'] = {'mae': float(np.abs(Y[j] - F['ets'][j][:, 4]).mean())}
    FAN['day'] = date_str(t[0])
    axs[0].set_ylabel('Load (MW)')
    hs, ls_ = [], []
    for ax in axs:
        for h, l in zip(*ax.get_legend_handles_labels()):
            if l not in ls_:
                hs.append(h)
                ls_.append(l)
    st.fig_legend_bottom(fig, hs, ls_, ncol=3, y=0.02)
    plt.tight_layout(rect=(0, 0.14, 1, 1))
    save('aits_ch10_fan', save_it)
    out = {'R': {s: {k: {kk: v for kk, v in r.items() if kk != 'mase_o'} for k, r in R[s].items()} for s in R},
           'rel': rel, 'agg': agg, 'dm': DM, 'fan': FAN, 'leak': LEAK}
    # how often each model has the lowest MASE / WQL among the eight
    for metric in ('mase', 'wql'):
        wins = {k: 0 for k in models}
        for s in SERIES:
            wins[min(models, key=lambda k: R[s][k][metric])] += 1
        out[f'wins_{metric}'] = wins
    out['n_sig_better'] = {k: sum(1 for s in SERIES if DM[s][k]['p'] < 0.05 and DM[s][k]['dbar'] < 0) for k in FMS}
    out['n_sig_worse'] = {k: sum(1 for s in SERIES if DM[s][k]['p'] < 0.05 and DM[s][k]['dbar'] > 0) for k in FMS}
    # relative scores on the series a model did not see (declared overlap)
    for i, k in enumerate(FMS):
        clean = [s for s in SERIES if LEAK[s][i] == 'no']
        out.setdefault('agg_clean', {})[k] = {'n': len(clean), 'mase': gmean([rel[k][s]['mase'] for s in clean]),
                                               'wql': gmean([rel[k][s]['wql'] for s in clean]),
                                               'comb_mase': gmean([rel['comb'][s]['mase'] for s in clean])}
    S = {s: {k: float(cache(f'stat_{s}')[k + '_secs']) for k in ('snaive', 'ets', 'theta', 'arima')} for s in SERIES}
    out['stat_secs'] = S
    return out


def fig_context(save_it=True):
    FM = FMS
    for s in SERIES:
        need(*[f'ctx_{k}_{s}' for k in FM], f'stat_{s}')
    rel = {k: {L: [] for L in CTX_L} for k in FM}
    ro = {k: {} for k in FM}
    for s in SERIES:
        y, pos, Y, sc, F = series_forecasts(s)
        base = score_one(Y, F['snaive'], sc)['mase']
        for k in FM:
            C = cache(f'ctx_{k}_{s}')
            for L in CTX_L:
                r = score_one(Y, C[f'Q_{L}'], sc)['mase']
                rel[k][L].append(r / base)
                if s == 'ro_load':
                    ro[k][L] = r
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    out = {'gm': {}, 'ro': ro}
    for k in FM:
        g_ = [gmean(rel[k][L]) for L in CTX_L]
        out['gm'][k] = dict(zip(map(str, CTX_L), g_))
        axs[0].plot(CTX_L, g_, 'o-', color=COL[k], label=NAMES[k])
        axs[1].plot(CTX_L, [ro[k][L] for L in CTX_L], 'o-', color=COL[k])
    for ax in axs:
        ax.set_xscale('log', base=2)
        ax.set_xticks(CTX_L)
        ax.set_xticklabels([str(L) for L in CTX_L])
        ax.set_xlabel('Context length $L$ (values before the origin)')
    axs[0].set_ylabel('Relative MASE, geometric mean')
    axs[0].set_title('Seven series')
    axs[1].set_ylabel('MASE')
    axs[1].set_title('Romanian load')
    axs[0].axhline(1, color=st.DarkText, ls='--', lw=1)
    st.fig_legend_bottom(fig, ncol=3, y=0.02)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch10_ctx', save_it)
    out['ro'] = {k: {str(L): v for L, v in d.items()} for k, d in ro.items()}
    out['best_L'] = {k: int(min(CTX_L, key=lambda L: out['gm'][k][str(L)])) for k in FM}
    return out


# =============================================================================
# ETT: ZERO-SHOT AGAINST THE TRAINED MODELS OF CHAPTERS 7-9
# =============================================================================
ETT_FM = ['bolt_small', 'bolt_base', 'timesfm25', 'moirai2']
REF = [('olsn', 'OLS-N (Ch. 9)'), ('tsmixer', 'TSMixer (Ch. 9)'), ('patchtst', 'PatchTST (Ch. 8)'),
       ('tide', 'TiDE (Ch. 7)'), ('dlinear', 'DLinear (Ch. 9)'), ('repeat', 'Repeat')]


def fig_ett(save_it=True):
    need(*[f'ett_{k}_{d}' for k in ETT_FM for d in ETT_ROWS])
    need(*[f'ch9_base_{d}' for d in ETT_ROWS], ch=9)
    N9 = json.load(open(CH9_NUMBERS))['compare']['mse']
    out = {'fm': {}, 'ref': {}, 'olsn_sub': {}, 'dm': {}, 'n_win': {}}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.9))
    for ax, d in zip(axs, ETT_ROWS):
        b = cache(f'ch9_base_{d}', ch=9)
        for k in ETT_FM:
            r = cache(f'ett_{k}_{d}')
            idx = r['idx']
            v = {}
            for H in ETT_H:
                se = r[f'se_w_{H}']
                v[str(H)] = {'mse': float(se.mean()), 'mae': float(r[f'ae_w_{H}'].mean())}
                base = b[f'olsn_{H}_se_w'][idx[:len(se)]]
                out['dm'][f'{k}_{d}_{H}'] = dm_test(se - base, h=max(1, H // ETT_STRIDE[d]))
                out['olsn_sub'][f'{d}_{H}'] = float(base.mean())
                out['n_win'][f'{d}_{H}'] = int(len(se))
            v['avg'] = {'mse': float(np.mean([v[str(H)]['mse'] for H in ETT_H])),
                        'mae': float(np.mean([v[str(H)]['mae'] for H in ETT_H]))}
            out['fm'][f'{k}_{d}'] = v
            ax.plot(ETT_H, [v[str(H)]['mse'] for H in ETT_H], 'o-', color=COL[k], lw=2, ms=4,
                    label=NAMES[k] + ' (zero-shot)')
        for m, nm in REF:
            if f'{m}_{d}' not in N9:
                continue
            vv = [N9[f'{m}_{d}'][str(H)] for H in ETT_H]
            out['ref'][f'{m}_{d}'] = dict(zip(map(str, ETT_H), vv))
            if m == 'repeat':
                continue
            c = {'olsn': st.Amber, 'tsmixer': st.Forest, 'patchtst': '#7EA6E0', 'tide': st.Orange, 'dlinear': st.Crimson}[m]
            ax.plot(ETT_H, vv, 's--', color=c, lw=1.1, ms=4, mfc='none', label=nm + ', trained')
        ax.set_xscale('log')
        ax.set_xticks(ETT_H)
        ax.set_xticklabels([str(h) for h in ETT_H])
        ax.minorticks_off()
        ax.set_xlabel('Horizon $H$ (' + ('hours' if d == 'ETTh1' else 'quarter-hours') + ')')
        ax.set_ylabel('Test MSE')
        ax.set_title(d)
    st.fig_legend_bottom(fig, ncol=3, y=0.02)
    plt.tight_layout(rect=(0, 0.2, 1, 1))
    save('aits_ch10_ett', save_it)
    for d in ETT_ROWS:
        b = cache(f'ch9_base_{d}', ch=9)
        out['olsn_full'] = out.get('olsn_full', {})
        for H in ETT_H:
            out['olsn_full'][f'{d}_{H}'] = float(b[f'olsn_{H}_se_w'].mean())
    best = {}
    for d in ETT_ROWS:
        for H in ETT_H:
            row = {k: out['fm'][f'{k}_{d}'][str(H)]['mse'] for k in ETT_FM}
            best[f'{d}_{H}'] = min(row, key=row.get)
    out['best_fm'] = best
    out['stride'] = ETT_STRIDE
    out['L'] = ETT_L
    out['pub_moirai'] = PUB_MOIRAI
    return out


# =============================================================================
# CHRONOS BENCHMARK II
# =============================================================================
def fig_bench2(save_it=True):
    pub = pd.read_csv(PUB_BOLT)
    ks = ['snaive', 'bolt_small', 'bolt_base', 't5_small']
    need(*[f'b2_{k}_{n}' for k in ks for n in B2])
    ours = {k: {n: cache(f'b2_{k}_{n}') for n in B2} for k in ks}
    repo = {'bolt_small': 'amazon/chronos-bolt-small', 'bolt_base': 'amazon/chronos-bolt-base',
            't5_small': 'amazon/chronos-t5-small', 'snaive': 'seasonal-naive'}
    rows, out = [], {'ours': {}, 'pub': {}, 'n_series': {}, 'secs': {}}
    for n in B2:
        out['n_series'][n] = int(ours['bolt_small'][n]['n'])
        for k in ks:
            q = pub[(pub['dataset'] == n) & (pub['model'] == repo[k])]
            pw, pm = (float(q['WQL'].iloc[0]), float(q['MASE'].iloc[0])) if len(q) else (np.nan, np.nan)
            ow, om = float(ours[k][n]['wql']), float(ours[k][n]['mase'])
            out['ours'][f'{k}_{n}'] = {'wql': ow, 'mase': om}
            out['pub'][f'{k}_{n}'] = {'wql': pw, 'mase': pm}
            if k == 't5_small':
                out['pub'][f'paper_{n}'] = dict(zip(('wql', 'mase', 'wql_sn', 'mase_sn'), PUB_T5[n]))
            out['secs'][f'{k}_{n}'] = float(ours[k][n]['secs'])
            rows.append((k, n, ow, pw, om, pm))
    # aggregated relative scores (geometric mean of ratios to the seasonal naive) on the 20 data sets; the
    # denominators are the published seasonal naive scores (its quantiles are built differently here, see maxreldiff),
    # 'ownsn' uses our own seasonal naive instead
    for k in ks[1:]:
        for metric in ('wql', 'mase'):
            agg = out.setdefault('agg', {})
            agg[f'ours_{k}_{metric}'] = gmean([out['ours'][f'{k}_{n}'][metric] / out['pub'][f'snaive_{n}'][metric] for n in B2])
            agg[f'pub_{k}_{metric}'] = gmean([out['pub'][f'{k}_{n}'][metric] / out['pub'][f'snaive_{n}'][metric] for n in B2])
            agg[f'ownsn_{k}_{metric}'] = gmean([out['ours'][f'{k}_{n}'][metric] / out['ours'][f'snaive_{n}'][metric] for n in B2])
        for metric, j, jsn in (('wql', 0, 1), ('mase', 2, 3)):
            out['agg'][f'paper_{k}_{metric}'] = gmean([PUB_T5[n][j] / PUB_T5[n][jsn] for n in B2]) if k == 't5_small' else None
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, metric, i in ((axs[0], 'WQL', 0), (axs[1], 'MASE', 1)):
        for k, mk in (('bolt_small', 'o'), ('bolt_base', 's'), ('t5_small', '^'), ('snaive', 'D')):
            x = [out['pub'][f'{k}_{n}'][metric.lower()] for n in B2]
            yv = [out['ours'][f'{k}_{n}'][metric.lower()] for n in B2]
            ax.scatter(x, yv, s=22, marker=mk, color={'bolt_small': st.Purple, 'bolt_base': st.IDAred,
                                                      't5_small': st.Forest, 'snaive': st.Teal}[k],
                       label=NAMES.get(k, 'Seasonal naive'), zorder=3)
        lim = [min(ax.get_xlim()[0], ax.get_ylim()[0]), max(ax.get_xlim()[1], ax.get_ylim()[1])]
        ax.plot(lim, lim, color=st.DarkText, ls='--', lw=1)
        ax.set_xscale('log')
        ax.set_yscale('log')
        for a in (ax.xaxis, ax.yaxis):
            a.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{v:g}'))
            a.set_minor_formatter(mticker.NullFormatter())
        ax.set_xlabel(f'Published {metric} (Chronos repository)')
        ax.set_ylabel(f'Our {metric}')
    st.fig_legend_bottom(fig, ncol=4, y=0.02)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch10_bench2', save_it)
    diffs = {k: {m: float(np.max([abs(out['ours'][f'{k}_{n}'][m] / out['pub'][f'{k}_{n}'][m] - 1) for n in B2]))
                 for m in ('wql', 'mase')} for k in ks}
    out['maxreldiff'] = diffs
    out['n_data'] = len(B2)
    return out


# =============================================================================
# TOKENS, KERNELSYNTH, TSMIXUP
# =============================================================================
def chronos_tokens(x, n_bins=4094, low=-15.0, high=15.0):
    """Mean scaling s = mean|x| over the context, then n_bins uniform bins on [low, high]: the token ids, the
    dequantised values s * c_j and the scale (Ansari et al. 2024, Section 3.1)."""
    x = np.asarray(x, float)
    s = float(np.mean(np.abs(x))) or 1.0
    centres = np.linspace(low, high, n_bins)
    edges = (centres[1:] + centres[:-1]) / 2
    ids = np.searchsorted(edges, x / s, side='right')
    return ids, s * centres[ids], s, centres


def fig_tokens(save_it=True):
    y = load_series('ro_load')
    x = y.loc['2026-10-15':'2026-11-11 23:00'].values
    ids, xq, s, c = chronos_tokens(x)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.7))
    t = np.arange(len(x)) / 24
    axs[0].plot(t, x / s, color=st.MainBlue, lw=0.9, label='Scaled load $x_t / s$')
    axs[0].set_xlabel('Days of the context (from 15 October 2026)')
    axs[0].set_ylabel('Scaled value')
    lo, hi = ids.min(), ids.max()
    axs[0].axhline(c[lo], color=st.IDAred, ls=':', lw=1, label='Centre of the lowest and highest bin used')
    axs[0].axhline(c[hi], color=st.IDAred, ls=':', lw=1)
    axs[1].plot(t[:72], ids[:72], drawstyle='steps-mid', color=st.IDAred, lw=1.2, label='Token id (first three days)')
    axs[1].set_xlabel('Days of the context')
    axs[1].set_ylabel('Token id (0 to 4093)')
    st.fig_legend_bottom(fig, ncol=3, y=0.02)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch10_tokens', save_it)
    width = c[1] - c[0]
    return {'s': s, 'n': int(len(x)), 'ids_used': int(len(np.unique(ids))), 'id_min': int(lo), 'id_max': int(hi),
            'width': float(width), 'width_mw': float(width * s), 'maxerr': float(np.max(np.abs(x - xq))),
            'meanerr': float(np.mean(np.abs(x - xq))), 'xmin': float(x.min()), 'xmax': float(x.max()),
            'zmin': float(x.min() / s), 'zmax': float(x.max() / s), 'first': [round(float(v), 2) for v in x[:4]],
            'first_ids': [int(v) for v in ids[:4]], 'first_q': [round(float(v), 2) for v in xq[:4]]}


def kernel_bank(t):
    """The kernel families of KernelSynth (Ansari et al. 2024, Table 2), on a time grid t in [0, 1]."""
    d = t[:, None] - t[None, :]
    bank = {}
    bank['Constant'] = lambda: np.ones_like(d)
    bank['White noise'] = lambda: 0.1 * np.eye(len(t))
    bank['Linear'] = lambda: (t[:, None] - 0.5) * (t[None, :] - 0.5) * 4
    for ls in (0.1, 1.0):
        bank[f'RBF ({ls})'] = (lambda ls=ls: np.exp(-d ** 2 / (2 * ls ** 2)))
    bank['Rational quadratic'] = lambda: (1 + d ** 2 / (2 * 1.0 * 0.1 ** 2)) ** -1.0
    for p in (24, 168):
        bank[f'Periodic ({p})'] = (lambda p=p: np.exp(-2 * np.sin(np.pi * np.abs(d) * len(t) / p) ** 2))
    return bank


def kernelsynth(n=1024, J=5, seed=SEED):
    """One KernelSynth series: j ~ U{1, J} kernels drawn from the bank, combined by random + or x, then one draw
    from the Gaussian process GP(0, kappa) on n points."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 1, n)
    bank = kernel_bank(t)
    names = list(bank)
    j = rng.integers(1, J + 1)
    pick = rng.choice(names, size=j, replace=True)
    K = bank[pick[0]]()
    label = pick[0]
    for nm in pick[1:]:
        op = rng.choice(['+', 'x'])
        K = K + bank[nm]() if op == '+' else K * bank[nm]()
        label = f'({label}) {op} {nm}' if op == 'x' else f'{label} + {nm}'
    K = K + 1e-6 * np.eye(n)
    L = np.linalg.cholesky(K + 1e-4 * np.eye(n) * np.trace(K) / n)
    return L @ rng.standard_normal(n), label, int(j)


def fig_synth(save_it=True):
    fig, axs = plt.subplots(2, 2, figsize=(10, 4.6))
    labels = []
    for i, ax in enumerate(axs.ravel()):
        x, lab, j = kernelsynth(seed=SEED + i)
        ax.plot(np.arange(len(x)), x, color=st.PALETTE[i], lw=1.0, label=f'Series {i + 1}')
        ax.set_title(f'Series {i + 1}: {j} kernel' + ('s' if j > 1 else ''), fontsize=10)
        ax.tick_params(labelsize=8)
        labels.append(lab)
    for ax in axs[1]:
        ax.set_xlabel('Time step')
    plt.tight_layout()
    save('aits_ch10_kernelsynth', save_it)
    # TSMixup on three of the seven series (mean-scaled windows of 512 values, Dirichlet(1.5) weights, k = 3)
    rng = np.random.default_rng(SEED)
    parts = []
    for s in ('ro_load', 'jena_temp', 'de_price'):
        y = load_series(s).values
        a = rng.integers(0, len(y) - 512)
        w = y[a:a + 512]
        parts.append((s, w / np.mean(np.abs(w))))
    lam = rng.dirichlet([1.5] * 3)
    mix = sum(l_ * p for l_, (_, p) in zip(lam, parts))
    fig, ax = plt.subplots(figsize=(10, 3.6))
    for (s, p), c, l_ in zip(parts, (st.MainBlue, st.Forest, st.Amber), lam):
        ax.plot(p, color=c, lw=0.8, alpha=0.9, label=f'{SHORT[s]}, scaled (weight {l_:.2f})')
    ax.plot(mix, color=st.IDAred, lw=1.6, label='TSMixup series')
    ax.set_xlabel('Time step (hours)')
    ax.set_ylabel('Mean-scaled value')
    st.legend_outside_bottom(ax, ncol=2, y=-0.2)
    plt.tight_layout()
    save('aits_ch10_tsmixup', save_it)
    return {'labels': labels, 'lam': [float(v) for v in lam], 'parts': [p[0] for p in parts]}


# =============================================================================
# WORKED EXAMPLES
# =============================================================================
def worked():
    out = {}
    x = np.array([4.0, 7.0, 5.0, 8.0])                                # tokenisation by hand, 11 bins on [-2, 2]
    s = np.mean(np.abs(x))
    c = np.linspace(-2, 2, 11)
    e = (c[1:] + c[:-1]) / 2
    ids = np.searchsorted(e, x / s, side='right')
    out['tok'] = {'x': x.tolist(), 's': float(s), 'z': (x / s).round(3).tolist(), 'ids': ids.tolist(),
                  'q': (s * c[ids]).round(3).tolist(), 'width': float(c[1] - c[0])}
    # patches: number of tokens for TimesFM (p = 32) and Chronos-Bolt (p = 16) with L = 2048, output steps for H = 720
    out['patch'] = {'tfm_in': 2048 // 32, 'bolt_in': 2048 // 16, 'tfm_out_steps': int(np.ceil(720 / 128)),
                    'bolt_out_steps': int(np.ceil(720 / 64)), 'moirai_in': 2048 // 16, 'chronos_t5_tokens': 512}
    # Dirichlet weights of TSMixup with alpha = 1.5, k = 3: mean and probability that one weight exceeds 0.8
    rng = np.random.default_rng(SEED)
    lam = rng.dirichlet([1.5] * 3, size=100000)
    out['dir'] = {'mean': float(lam[:, 0].mean()), 'p80': float((lam.max(1) > 0.8).mean())}
    # MASE and WQL by hand: three steps, one quantile pair
    out['playground'] = json.load(open(os.path.join(HERE, 'playground_numbers.json')))
    out['playground'].pop('quantiles', None)
    out['playground'].pop('actual', None)
    out['models'] = {k: {'name': v[0], 'repo': v[2], 'rev': v[3][:7], 'licence': v[4]} for k, v in MODELS.items()}
    return out


# =============================================================================
# MAIN
# =============================================================================
STEPS = [('tokens', fig_tokens), ('synth', fig_synth), ('bench2', fig_bench2), ('series', fig_series),
         ('scores', fig_scores), ('context', fig_context), ('ett', fig_ett)]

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
    with open(NUMBERS, 'w') as fh:
        json.dump(N, fh, indent=1, default=float)
    print('saved', NUMBERS)
