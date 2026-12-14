"""
generate_all_charts.py -- Chapter 12 (AITS): large language models for time series
==================================================================================
Charts and numbers of the lecture, from the cached results of ch12_llm.py (LLMTime with Qwen3 base models, Chronos-2
with the same history), ch12_ofa.py (One Fits All and the ablations of Tan et al. 2024 on ETTh1), ch12_context.py
(Romanian load with calendar text: Chronos-2 with the calendar as a covariate, an LLM planner, direct LLM forecasts)
and ch12_agent.py (a tool-calling agent that chooses a forecaster), together with the caches of Chapters 10 and 11
(statistical benchmarks, Chronos-2 with 2,048 values of context).
Components:
  * lt      LLMTime on the seven series of Chapter 10: MASE, WQL, NLL per dimension, time per forecast; DM tests
            against Chronos-2 with the same history; one example origin; the worked example of the encoding.
  * ofa     OFA and its ablations on ETTh1 (four horizons, three seeds): MSE, MAE, parameters and training time,
            against the published table of Tan et al. (2024) and the models of Chapters 8-9 on the same protocol.
  * ctx     the calendar-text study: MAE and MASE by group of days (public holidays, observances, ordinary days),
            planner decisions with and without reasoning, DM tests, one example day.
  * agent   the agent's choices, the number of backtests it ran, the test MASE of its choices against fixed rules.
Output: charts/aits_ch12_*.pdf/.png, Quantlets/Ch_12/ch12_numbers.json
Run:  python3 Quantlets/Ch_12/generate_all_charts.py [component ...]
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
import matplotlib.dates
import matplotlib.ticker                                            # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_10'))
sys.path.insert(0, HERE)
import aits_style as st                                            # noqa: E402
from fm_core import dm_test, gmean                                 # noqa: E402
from ch10_fm import SERIES, load_series, origins, TAUS             # noqa: E402

warnings.filterwarnings('ignore')
CACHE = os.path.join(HERE, 'cache')
CACHE10 = os.path.join(HERE, '..', 'Ch_10', 'cache')
CACHE11 = os.path.join(HERE, '..', 'Ch_11', 'cache')
NUMBERS = os.path.join(HERE, 'ch12_numbers.json')
CTX = 2048
LLM = {'q17': ('Qwen3-1.7B-Base', 1.72), 'q4': ('Qwen3-4B-Base', 4.02), 'q8': ('Qwen3-8B-Base', 8.19)}
NAME = {'snaive': 'Seasonal naive', 'ets': 'AutoETS', 'theta': 'AutoTheta', 'arima': 'AutoARIMA',
        'comb': 'Combination', 'c2': 'Chronos-2, same history', 'chronos2': 'Chronos-2, 2,048 values',
        'q17': 'LLMTime, Qwen3-1.7B', 'q4': 'LLMTime, Qwen3-4B', 'q8': 'LLMTime, Qwen3-8B'}
SHORT = {'ro_load': 'Romanian load', 'de_price': 'German price', 'ett_ot': 'ETTh1 OT', 'uci_elec': 'UCI electricity',
         'jena_temp': 'Jena temperature', 'm5_foods': 'M5 FOODS_3', 'indpro': 'INDPRO'}
STATS = ['snaive', 'ets', 'theta', 'arima', 'comb']
COL = {'snaive': st.Amber, 'ets': st.Forest, 'theta': st.Teal, 'arima': st.Purple, 'comb': st.Orange,
       'c2': st.MainBlue, 'chronos2': st.LightBlue, 'q17': st.Crimson, 'q4': st.IDAred, 'q8': '#7A0000'}


def save(name):
    st.check_no_grey(plt.gcf())
    st.save_fig(name)


def have(name, d=CACHE):
    return os.path.exists(os.path.join(d, name + '.npz'))


def cache(name, d=CACHE):
    z = np.load(os.path.join(d, name + '.npz'), allow_pickle=False)
    return {k: z[k] for k in z.files}


def date_str(ts):
    ts = pd.Timestamp(ts)
    return f'{ts.day} {ts:%B %Y}'


def pub(d):
    return {k: v for k, v in d.items() if not isinstance(v, np.ndarray)}


# =============================================================================
# SCORES (the definitions of Chapter 10)
# =============================================================================
def wql(Y, Q):
    taus = np.asarray(TAUS)
    u = Y[..., None] - Q
    pin = np.maximum(taus * u, (taus - 1) * u).sum(axis=tuple(range(Y.ndim)))
    return float(np.mean(2 * pin / np.abs(Y).sum()))


def score(Y, Q, scale):
    e = np.abs(Y - Q[..., 4]).mean(axis=1) / scale
    return {'mase': float(e.mean()), 'wql': wql(Y, Q), 'mase_o': e,
            'cov80': float(np.mean((Y >= Q[..., 0]) & (Y <= Q[..., 8])))}


def scales(y, pos, m):
    return np.array([np.mean(np.abs(y[max(0, p - CTX):p][m:] - y[max(0, p - CTX):p][:-m])) for p in pos])


def overlap_lags(s):
    H, step, fr = SERIES[s][3], SERIES[s][8], SERIES[s][2]
    n = int(step[:-1]) if step.endswith('D') else int(step[:-2])
    per = 24 * n if fr == 'hourly' else n
    return int(np.ceil(H / per))


# =============================================================================
# 1. LLMTIME ON THE SEVEN SERIES
# =============================================================================
def lt_forecasts(s):
    y = load_series(s)
    pos = origins(s, y)
    H, m = SERIES[s][3], SERIES[s][4]
    Y = np.stack([y.values[p:p + H] for p in pos])
    F, extra = {}, {}
    S = cache(f'stat_{s}', CACHE10)
    for k in STATS[:-1]:
        F[k] = S[k]
        extra[k] = {'secs': float(S[k + '_secs']) / len(pos)}
    F['comb'] = np.sort((S['ets'] + S['theta'] + S['arima']) / 3, axis=-1)
    if have(f'ser_chronos2_{s}', CACHE11):
        z = cache(f'ser_chronos2_{s}', CACHE11)
        F['chronos2'] = z['Q']
        extra['chronos2'] = {'secs': float(z['secs_pred']) / len(pos)}
    if have(f'c2_{s}'):
        z = cache(f'c2_{s}')
        F['c2'] = z['Q']
        extra['c2'] = {'secs': float(z['secs_pred']) / len(pos)}
    for k in LLM:
        if have(f'lt_{k}_{s}'):
            z = cache(f'lt_{k}_{s}')
            F[k] = z['Q']
            extra[k] = {'secs': float(np.mean(z['secs'])), 'nll': float(np.nanmean(z['nll'])),
                        'n_ctx': float(np.mean(z['n_ctx'])), 'n_tok': float(np.mean(z['n_tok'])),
                        'padded': float(np.mean(z['padded']))}
    return y, pos, Y, scales(y.values, pos, m), F, extra


def comp_lt(N):
    R, X, rel = {}, {}, {}
    for s in SERIES:
        y, pos, Y, sc, F, extra = lt_forecasts(s)
        R[s] = {k: score(Y, Q, sc) for k, Q in F.items()}
        X[s] = extra
    models = [k for k in STATS + ['chronos2', 'c2', 'q17', 'q4', 'q8'] if all(k in R[s] for s in SERIES)]
    for k in models:
        rel[k] = {s: {'mase': R[s][k]['mase'] / R[s]['snaive']['mase'], 'wql': R[s][k]['wql'] / R[s]['snaive']['wql']}
                  for s in SERIES}
    agg = {k: {'mase': gmean([rel[k][s]['mase'] for s in SERIES]), 'wql': gmean([rel[k][s]['wql'] for s in SERIES])}
           for k in models}
    out = {'agg': agg, 'models': models, 'rel': rel, 'R': {s: {k: pub(v) for k, v in R[s].items()} for s in SERIES}}
    out['secs'] = {k: float(np.mean([X[s][k]['secs'] for s in SERIES])) for k in models if all(k in X[s] for s in SERIES)}
    out['nll'] = {k: {s: X[s][k]['nll'] for s in SERIES} for k in LLM if k in models}
    out['ctx'] = {s: {f: X[s]['q8'][f] for f in ('n_ctx', 'n_tok', 'padded')} for s in SERIES if 'q8' in X[s]}
    # DM tests on origin-level MASE: LLMTime 8B against Chronos-2 with the same history and against AutoETS
    dm = {}
    for s in SERIES:
        for a, b in (('q8', 'c2'), ('q8', 'ets'), ('q8', 'snaive'), ('c2', 'ets')):
            if a in R[s] and b in R[s]:
                dm[f'{s}|{a}|{b}'] = dm_test(R[s][a]['mase_o'] - R[s][b]['mase_o'], overlap_lags(s))
    out['dm'] = dm
    if 'q8' in models:
        out['n_q8_better_c2'] = int(sum(R[s]['q8']['mase'] < R[s]['c2']['mase'] for s in SERIES))
        out['n_q8_sig_worse_c2'] = int(sum(dm[f'{s}|q8|c2']['p'] < 0.05 and dm[f'{s}|q8|c2']['hln'] > 0 for s in SERIES))
        out['n_q8_sig_better_c2'] = int(sum(dm[f'{s}|q8|c2']['p'] < 0.05 and dm[f'{s}|q8|c2']['hln'] < 0 for s in SERIES))
        out['n_q8_better_ets'] = int(sum(R[s]['q8']['mase'] < R[s]['ets']['mase'] for s in SERIES))
        out['n_q8_better_snaive'] = int(sum(R[s]['q8']['mase'] < R[s]['snaive']['mase'] for s in SERIES))
    if 'q17' in models and 'q8' in models:
        x = np.log10([LLM[k][1] for k in ('q17', 'q4', 'q8') if k in models])
        for met in ('wql', 'mase'):
            yv = np.log10([agg[k][met] for k in ('q17', 'q4', 'q8') if k in models])
            b = np.polyfit(x, yv, 1)[0]
            out[f'slope_{met}'] = {'b': float(b), 'factor10': float(10 ** b)}
    N['lt'] = out
    # chart 1: relative MASE and WQL (geometric means)
    show = [k for k in ['comb', 'ets', 'chronos2', 'c2', 'q17', 'q4', 'q8'] if k in agg]
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, met in zip(axs, ('mase', 'wql')):
        v = [agg[k][met] for k in show]
        ax.barh(range(len(show)), v, color=[COL[k] for k in show])
        for i, x in enumerate(v):
            ax.text(x - 0.015, i, f'{x:.3f}', va='center', ha='right', fontsize=10, color='white')
        ax.axvline(1, color=st.DarkText, ls='--', lw=1)
        ax.text(1.01, len(show) - 0.45, 'seasonal\nnaive = 1', fontsize=9, va='bottom', color=st.DarkText)
        ax.set_yticks(range(len(show)))
        ax.set_yticklabels([NAME[k] for k in show])
        ax.invert_yaxis()
        ax.set_xlabel(f'Relative {met.upper()}, geometric mean over 7 series')
        ax.set_xlim(0, max(v) * 1.22)
    plt.tight_layout()
    save('aits_ch12_lt_scores')
    # chart 2: size of the language model, relative WQL and NLL
    ks = [k for k in ('q17', 'q4', 'q8') if k in agg]
    if len(ks) >= 2:
        fig, axs = plt.subplots(1, 2, figsize=(10, 4.0))
        axs[0].plot([LLM[k][1] for k in ks], [agg[k]['wql'] for k in ks], '-o', color=st.IDAred, label='LLMTime (Qwen3 base)')
        axs[0].axhline(agg['c2']['wql'], color=st.MainBlue, ls='--', lw=1.4, label='Chronos-2, same history')
        axs[0].axhline(agg['ets']['wql'], color=st.Forest, ls=':', lw=1.4, label='AutoETS')
        axs[0].set_xscale('log')
        axs[0].set_xticks([LLM[k][1] for k in ks])
        axs[0].set_xticklabels([f'{LLM[k][1]:.1f}' for k in ks])
        axs[0].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        axs[0].set_xlabel('Parameters of the language model (billions, log scale)')
        axs[0].set_ylabel('Relative WQL (geometric mean)')
        for s in SERIES:
            axs[1].plot([LLM[k][1] for k in ks], [out['nll'][k][s] - out['nll']['q17'][s] for k in ks], '-o', lw=1,
                        ms=3, label=SHORT[s])
        axs[1].axhline(0, color=st.DarkText, lw=0.8)
        axs[1].set_xscale('log')
        axs[1].set_xticks([LLM[k][1] for k in ks])
        axs[1].set_xticklabels([f'{LLM[k][1]:.1f}' for k in ks])
        axs[1].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        axs[1].set_xlabel('Parameters of the language model (billions, log scale)')
        axs[1].set_ylabel('NLL per value minus NLL of 1.7B')
        h0, l0 = axs[0].get_legend_handles_labels()
        h1, l1 = axs[1].get_legend_handles_labels()
        st.fig_legend_bottom(fig, handles=h0 + h1, labels=l0 + l1, ncol=5, y=0.0)
        plt.tight_layout(rect=(0, 0.14, 1, 1))
        save('aits_ch12_lt_size')
    # chart 3: time per forecast against relative WQL
    ks = [k for k in ('snaive', 'ets', 'theta', 'arima', 'c2', 'q17', 'q4', 'q8') if k in out['secs']]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for k in ks:
        ax.scatter(out['secs'][k], agg[k]['wql'], s=60, color=COL[k], label=NAME[k], zorder=3)
    ax.set_xscale('log')
    ax.set_xlabel('Seconds per forecast (one laptop, log scale)')
    ax.set_ylabel('Relative WQL (geometric mean)')
    st.legend_outside_bottom(ax, ncol=4, y=-0.22)
    plt.tight_layout()
    save('aits_ch12_lt_cost')
    # chart 4: one origin of the Romanian load
    s = 'ro_load'
    y, pos, Y, sc, F, _ = lt_forecasts(s)
    if 'q8' in F:
        z = cache(f'lt_q8_{s}')
        i = int(np.argmin(np.abs(R[s]['q8']['mase_o'] - np.median(R[s]['q8']['mase_o']))))
        p = pos[i]
        t = y.index[p - 72:p + 24]
        fig, ax = plt.subplots(figsize=(10, 4.0))
        ax.plot(t[:72], y.values[p - 72:p], color=st.MainBlue, lw=1.4, label='History (last 72 hours shown)')
        ax.plot(t[72:], Y[i], color=st.DarkText, lw=1.8, label='Realised load')
        for j in range(5):
            ax.plot(t[72:], z['S'][i, j], color=st.Orange, lw=0.8, alpha=0.9, label='LLMTime samples (5 of 20)' if j == 0 else None)
        ax.fill_between(t[72:], F['q8'][i, :, 0], F['q8'][i, :, 8], color=st.IDAred, alpha=0.3, lw=0, label='LLMTime 10%-90%')
        ax.plot(t[72:], F['q8'][i, :, 4], color=st.IDAred, lw=1.8, label='LLMTime median (Qwen3-8B)')
        ax.plot(t[72:], F['c2'][i, :, 4], color=st.Forest, lw=1.6, ls='--', label='Chronos-2 median, same history')
        ax.set_ylabel('MW')
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b %Y'))
        ax.xaxis.set_major_locator(matplotlib.dates.DayLocator())
        st.legend_outside_bottom(ax, ncol=3, y=-0.22)
        plt.tight_layout()
        save('aits_ch12_lt_example')
        N['lt']['example'] = {'date': str(y.index[p])[:10], 'mase_q8': float(R[s]['q8']['mase_o'][i]),
                              'mase_c2': float(R[s]['c2']['mase_o'][i]), 'n_ctx': int(z['n_ctx'][i]),
                              'n_tok': int(z['n_tok'][i])}
        # worked example of the encoding at this origin
        sys.path.insert(0, HERE)
        import llm_core as lc
        ctx = y.values[max(0, p - CTX):p]
        b, a = lc.scaler(ctx)
        x = y.values[p - 4:p]
        zz = (x - b) / a
        N['lt']['worked'] = {'b': float(b), 'a': float(a), 'x': [float(v) for v in x], 'z': [float(v) for v in zz],
                             'str': lc.serialize(zz), 'min': float(ctx.min()), 'max': float(ctx.max()),
                             'q99': float(np.quantile(ctx - b, 0.99))}


# =============================================================================
# 2. ONE FITS ALL AND THE ABLATIONS OF TAN ET AL. (2024) ON ETTh1
# =============================================================================
OFA_M = ['ori', 'removeLLM', 'llm2attn', 'llm2trsf']
OFA_NAME = {'ori': 'OFA (frozen GPT-2)', 'removeLLM': 'Without the LLM', 'llm2attn': 'LLM replaced by attention',
            'llm2trsf': 'LLM replaced by a Transformer block'}
OFA_COL = {'ori': st.IDAred, 'removeLLM': st.Forest, 'llm2attn': st.MainBlue, 'llm2trsf': st.Purple}
OFA_H = [96, 192, 336, 720]
# Tan et al. (2024), Tables 13 (MAE) and 14 (MSE): OneFitsAll and its ablations on ETTh1 per horizon; 'paper': the
# numbers of Zhou et al. (2023), Table 14, as quoted by Tan et al.
PUB_TAN = {
    'ori': {'96': {'mse': 0.37, 'mae': 0.389}, '192': {'mse': 0.412, 'mae': 0.413}, '336': {'mse': 0.448, 'mae': 0.431}, '720': {'mse': 0.441, 'mae': 0.449}},
    'removeLLM': {'96': {'mse': 0.371, 'mae': 0.39}, '192': {'mse': 0.416, 'mae': 0.416}, '336': {'mse': 0.441, 'mae': 0.43}, '720': {'mse': 0.442, 'mae': 0.454}},
    'llm2attn': {'96': {'mse': 0.403, 'mae': 0.406}, '192': {'mse': 0.454, 'mae': 0.441}, '336': {'mse': 0.483, 'mae': 0.461}, '720': {'mse': 0.522, 'mae': 0.501}},
    'llm2trsf': {'96': {'mse': 0.397, 'mae': 0.412}, '192': {'mse': 0.482, 'mae': 0.455}, '336': {'mse': 0.48, 'mae': 0.46}, '720': {'mse': 0.743, 'mae': 0.57}},
    'paper': {'96': {'mse': 0.376, 'mae': 0.397}, '192': {'mse': 0.416, 'mae': 0.418}, '336': {'mse': 0.442, 'mae': 0.433}, '720': {'mse': 0.477, 'mae': 0.456}},
}
REF9 = [('dlinear', 'DLinear (Chapter 9)'), ('patchtst', 'PatchTST (Chapter 8)'), ('olsn', 'OLS-N (Chapter 9)')]


def comp_ofa(N):
    import glob
    R = {}
    for m in OFA_M:
        for H in OFA_H:
            fs = sorted(glob.glob(os.path.join(CACHE, f'ofa_{m}_{H}_*.npz')))
            if not fs:
                continue
            zs = [dict(np.load(f)) for f in fs]
            R[f'{m}_{H}'] = {'mse': float(np.mean([z['test_mse'] for z in zs])),
                             'mae': float(np.mean([z['test_mae'] for z in zs])),
                             'mse_sd': float(np.std([z['test_mse'] for z in zs], ddof=1)) if len(zs) > 1 else 0.0,
                             'mse_seeds': [float(z['test_mse']) for z in zs],
                             'n_seeds': len(zs), 'n_params': int(zs[0]['n_params']), 'n_train': int(zs[0]['n_train']),
                             'secs_epoch': float(np.mean([z['secs_epoch'] for z in zs])),
                             'secs': float(np.mean([z['secs'] for z in zs])),
                             'epochs': float(np.mean([z['epochs'] for z in zs])),
                             'se_w': np.mean([z['se_w'] for z in zs], axis=0)}
    if not R:
        return
    out = {'R': {k: pub(v) for k, v in R.items()}}
    # paired tests over the test windows (seed-mean squared errors): each ablation against OFA
    dm = {}
    for H in OFA_H:
        if f'ori_{H}' not in R:
            continue
        for m in OFA_M[1:]:
            if f'{m}_{H}' in R:
                dm[f'{m}_{H}'] = dm_test(R[f'{m}_{H}']['se_w'] - R[f'ori_{H}']['se_w'], H)
    out['dm'] = dm
    done = [H for H in OFA_H if all(f'{m}_{H}' in R for m in OFA_M)]
    out['done'] = done
    if done:
        out['avg'] = {m: {'mse': float(np.mean([R[f'{m}_{H}']['mse'] for H in done])),
                          'mae': float(np.mean([R[f'{m}_{H}']['mae'] for H in done]))} for m in OFA_M}
        out['n_abl_better'] = int(sum(R[f'{m}_{H}']['mse'] < R[f'ori_{H}']['mse'] for H in done for m in OFA_M[1:]))
        out['n_abl'] = 3 * len(done)
        out['n_abl_sig_better'] = int(sum(dm[f'{m}_{H}']['p'] < 0.05 and dm[f'{m}_{H}']['hln'] < 0
                                          for H in done for m in OFA_M[1:]))
        out['n_abl_sig_worse'] = int(sum(dm[f'{m}_{H}']['p'] < 0.05 and dm[f'{m}_{H}']['hln'] > 0
                                         for H in done for m in OFA_M[1:]))
    out['pub'] = PUB_TAN
    c9 = json.load(open(os.path.join(HERE, '..', 'Ch_09', 'ch9_numbers.json')))['compare']['mse']
    out['ref'] = {k: {str(H): c9[f'{k}_ETTh1'][str(H)] for H in OFA_H} for k, _ in REF9}
    N['ofa'] = out
    # chart 1: test MSE by horizon
    fig, ax = plt.subplots(figsize=(10, 4.2))
    w = 0.2
    for j, m in enumerate(OFA_M):
        hs = [i for i, H in enumerate(OFA_H) if f'{m}_{H}' in R]
        ax.bar([i + (j - 1.5) * w for i in hs], [R[f'{m}_{OFA_H[i]}']['mse'] for i in hs], w,
               yerr=[R[f'{m}_{OFA_H[i]}']['mse_sd'] for i in hs], color=OFA_COL[m], label=OFA_NAME[m],
               error_kw=dict(ecolor=st.DarkText, lw=0.8, capsize=2))
    ax.plot(range(len(OFA_H)), [out['ref']['dlinear'][str(H)] for H in OFA_H], 'D', color=st.Amber, ms=7,
            label='DLinear (Chapter 9)')
    ax.plot(range(len(OFA_H)), [out['ref']['patchtst'][str(H)] for H in OFA_H], 's', color=st.Teal, ms=7,
            label='PatchTST (Chapter 8)')
    ax.set_xticks(range(len(OFA_H)))
    ax.set_xticklabels([f'H = {H}' for H in OFA_H])
    ax.set_ylabel('Test MSE (standardised data)')
    lo = min(min(v['mse'] for v in R.values()), min(out['ref']['patchtst'].values()))
    ax.set_ylim(lo * 0.9, None)
    st.legend_outside_bottom(ax, ncol=3, y=-0.16)
    plt.tight_layout()
    save('aits_ch12_ofa_mse')
    # chart 2: trainable parameters and training time per epoch
    H = 96 if 'ori_96' in R else OFA_H[0]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    ks = [m for m in OFA_M if f'{m}_{H}' in R]
    axs[0].barh(range(len(ks)), [R[f'{m}_{H}']['n_params'] / 1e6 for m in ks], color=[OFA_COL[m] for m in ks],
                alpha=0.35, label='All parameters')
    axs[0].barh(range(len(ks)), [R[f'{m}_{H}']['n_train'] / 1e6 for m in ks], color=[OFA_COL[m] for m in ks],
                label='Trained parameters')
    axs[0].set_yticks(range(len(ks)))
    axs[0].set_yticklabels([OFA_NAME[m] for m in ks])
    axs[0].invert_yaxis()
    axs[0].set_xlabel('Millions of parameters')
    axs[1].barh(range(len(ks)), [R[f'{m}_{H}']['secs_epoch'] for m in ks], color=[OFA_COL[m] for m in ks])
    axs[1].set_yticks(range(len(ks)))
    axs[1].set_yticklabels([])
    axs[1].invert_yaxis()
    axs[1].set_xlabel('Seconds per training epoch (H = 96)')
    from matplotlib.patches import Patch
    hs = [Patch(color=OFA_COL['ori'], alpha=0.35, label='All parameters (light)'),
          Patch(color=OFA_COL['ori'], label='Trained parameters (dark)')]
    st.fig_legend_bottom(fig, handles=hs, labels=[h.get_label() for h in hs], ncol=2, y=0.0)
    plt.tight_layout(rect=(0, 0.08, 1, 1))
    save('aits_ch12_ofa_cost')


# =============================================================================
# 3. CALENDAR TEXT, A PLANNER AND DIRECT LLM FORECASTS ON THE ROMANIAN LOAD
# =============================================================================
CTX_M = ['snaive', 'U8', 'F8', 'P8', 'R8', 'C3U', 'C3T', 'notext', 'text']
CTX_NAME = {'snaive': 'Seasonal naive', 'U2': 'Chronos-2 (2,048 h)', 'U8': 'Chronos-2',
            'F2': 'Chronos-2 + flag (2,048 h)', 'F8': 'Chronos-2 + calendar flag', 'P8': 'Chronos-2 + planner flag',
            'R8': 'Chronos-2 + planner flag, reasoning', 'notext': 'Qwen3-8B direct',
            'text': 'Qwen3-8B direct + text', 'C3U': 'Chronos-3', 'C3T': 'Chronos-3 + text'}
CTX_COL = {'snaive': st.Amber, 'U2': st.LightBlue, 'U8': st.MainBlue, 'F2': st.Teal, 'F8': st.Forest,
           'P8': st.Purple, 'R8': st.Orange, 'notext': st.Crimson, 'text': st.IDAred,
           'C3U': st.LightBlue, 'C3T': st.Teal}
GROUPS = {'H': 'Public holidays', 'O': 'Observances (working days)', 'N': 'Ordinary days'}


def ctx_forecasts():
    import ch12_context as cx
    y, flag, T, pos = cx.frame()
    Y = np.stack([y.values[p:p + 24] for p in pos])
    sc = scales(y.values, pos, 24)
    F = {'snaive': np.repeat(np.stack([y.values[p - 24:p] for p in pos])[..., None], 9, axis=-1)}
    for v in ('U2', 'U8', 'F2', 'F8', 'P8', 'R8'):
        if have(f'ctx_c2_{v}'):
            F[v] = cache(f'ctx_c2_{v}')['Q']
    for v in ('notext', 'text'):
        if have(f'direct_{v}'):
            F[v] = cache(f'direct_{v}')['Q']
    for v, k in (('notext', 'C3U'), ('text', 'C3T')):
        if have(f'ctx_c3_{v}'):
            F[k] = cache(f'ctx_c3_{v}')['Q']
    return y, T, pos, Y, sc, F


def comp_ctx(N):
    import ch12_context as cx
    y, T, pos, Y, sc, F = ctx_forecasts()
    g = T['group'].values
    out = {'n': {k: int((g == k).sum()) for k in GROUPS}, 'first': str(T['date'].min())[:10],
           'last': str(T['date'].max())[:10]}
    R = {}
    for k, Q in F.items():
        ae = np.abs(Y - Q[..., 4]).mean(1)
        R[k] = {grp: {'mae': float(ae[g == grp].mean()), 'mase': float((ae / sc)[g == grp].mean())} for grp in GROUPS}
        R[k]['ae'] = ae
    out['R'] = {k: {grp: v[grp] for grp in GROUPS} for k, v in R.items()}
    dm = {}
    pairs = [('F8', 'U8'), ('F2', 'U2'), ('F8', 'F2'), ('P8', 'F8'), ('R8', 'F8'), ('text', 'notext'), ('text', 'F8'),
             ('text', 'U8'), ('notext', 'U8'), ('U8', 'snaive'), ('P8', 'U8'), ('R8', 'U8'), ('C3T', 'C3U'),
             ('C3T', 'F8'), ('C3U', 'U8')]
    for a, b in pairs:
        if a in R and b in R:
            for grp in GROUPS:
                d = (R[a]['ae'] - R[b]['ae'])[g == grp] / sc[g == grp]
                dm[f'{a}|{b}|{grp}'] = dm_test(d, 1)
    out['dm'] = dm
    truth = (g == 'H').astype(int)                     # target days that are public holidays (non-working days)
    P = {}
    for mode in ('nothink', 'think'):
        if have(f'plan_{mode}'):
            z = cache(f'plan_{mode}')
            f = z['flag']
            P[mode] = {grp: {'acc': float(np.mean(f[g == grp] == truth[g == grp])),
                             'n_wrong': int(np.sum(f[g == grp] != truth[g == grp])),
                             'n_fail': int(np.sum(f[g == grp] < 0))} for grp in GROUPS}
            P[mode]['secs'] = float(np.mean(z['secs']))
            P[mode]['ntok'] = float(np.mean(z['ntok']))
            P[mode]['wrong'] = [{'text': str(t), 'flag': int(fl)} for t, fl, tr in zip(z['text'], f, truth) if fl != tr]
    out['plan'] = P
    if 'text' in F and have('direct_text'):
        out['direct_secs'] = float(np.mean(cache('direct_text')['secs']))
    if have('ctx_c3_text'):
        z = cache('ctx_c3_text')
        st_ = json.loads(str(z['stmts']))
        out['c3'] = {'n_fail': int(z['n_fail']), 'n_items': int(z['n_items']), 'n_calls': int(z['n_calls']),
                     'secs_trans': float(z['secs_trans']) / int(z['n_items']), 'n_in': float(z['n_in']),
                     'n_out': float(z['n_out']),
                     'n_stmt': {grp: int(sum(len(st_.get(str(d.date()), [])) > 0 for d, gg in zip(T['date'], g)
                                             if gg == grp)) for grp in GROUPS},
                     'types': {t: int(sum(s_[0] == t for v in st_.values() for s_ in v))
                               for t in sorted({s_[0] for v in st_.values() for s_ in v})},
                     'examples': {str(d.date()): st_.get(str(d.date()), []) for d in T['date'][:0]}}
        hol = [str(d.date()) for d, gg in zip(T['date'], g) if gg == 'H']
        out['c3']['example_H'] = next(([k, st_[k]] for k in hol if st_.get(k)), None)
    if have('ctx_c2_F8'):
        out['c2_secs'] = float(cache('ctx_c2_F8')['secs_pred']) / len(pos)
    N['ctx'] = out
    # chart 1: MAE by group of days
    ks = [k for k in CTX_M if k in R]
    fig, ax = plt.subplots(figsize=(10, 4.4))
    w = 0.8 / len(ks)
    for j, k in enumerate(ks):
        ax.bar([i + (j - (len(ks) - 1) / 2) * w for i in range(3)], [R[k][grp]['mae'] for grp in GROUPS], w,
               color=CTX_COL[k], label=CTX_NAME[k])
    ax.set_xticks(range(3))
    ax.set_xticklabels([f'{GROUPS[grp]}\n{out["n"][grp]} days' for grp in GROUPS])
    ax.set_ylabel('MAE (MW)')
    st.legend_outside_bottom(ax, ncol=3, y=-0.22)
    plt.tight_layout()
    save('aits_ch12_ctx_mae')
    # chart 2: one public holiday
    ih = np.where(g == 'H')[0]
    if len(ih) and 'F8' in F:
        gain = R['U8']['ae'][ih] - R['F8']['ae'][ih]
        i = int(ih[np.argsort(gain)[len(gain) // 2]])                  # the median gain among the holidays
        p = pos[i]
        t = y.index[p - 48:p + 24]
        fig, ax = plt.subplots(figsize=(10, 4.0))
        ax.plot(t[:48], y.values[p - 48:p], color=st.MainBlue, lw=1.4, label='History (last 48 hours shown)')
        ax.plot(t[48:], Y[i], color=st.DarkText, lw=2, label='Realised load')
        for k, ls in (('U8', '--'), ('F8', '-'), ('text', '-.'), ('notext', ':')):
            if k in F:
                ax.plot(t[48:], F[k][i, :, 4], color=CTX_COL[k], lw=1.6, ls=ls, label=CTX_NAME[k])
        ax.set_ylabel('MW')
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b %Y'))
        ax.xaxis.set_major_locator(matplotlib.dates.DayLocator())
        st.legend_outside_bottom(ax, ncol=2, y=-0.22)
        plt.tight_layout()
        save('aits_ch12_ctx_day')
        out['example'] = {'date': str(T['date'][i])[:10], 'text': T['text'][i],
                          **{f'mae_{k}': float(R[k]['ae'][i]) for k in F}}
    # chart 3: planner decisions
    if P:
        fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
        modes = [m for m in ('nothink', 'think') if m in P]
        lab = {'nothink': 'Planner without reasoning', 'think': 'Planner with reasoning'}
        cm = {'nothink': st.Purple, 'think': st.Orange}
        for j, mode in enumerate(modes):
            axs[0].bar([i + (j - 0.5) * 0.38 for i in range(3)], [100 * P[mode][grp]['acc'] for grp in GROUPS], 0.38,
                       color=cm[mode], label=lab[mode])
        axs[0].set_xticks(range(3))
        axs[0].set_xticklabels([GROUPS[grp].split(' (')[0] for grp in GROUPS])
        axs[0].set_ylabel('Correct non-working flag (%)')
        axs[0].set_ylim(0, 105)
        axs[1].bar(range(len(modes)), [P[m]['secs'] for m in modes], color=[cm[m] for m in modes])
        axs[1].set_xticks(range(len(modes)))
        axs[1].set_xticklabels([lab[m].replace('Planner ', '') for m in modes])
        axs[1].set_ylabel('Seconds per decision')
        h, l = axs[0].get_legend_handles_labels()
        st.fig_legend_bottom(fig, handles=h, labels=l, ncol=2, y=0.0)
        plt.tight_layout(rect=(0, 0.08, 1, 1))
        save('aits_ch12_plan')


# =============================================================================
# 4. THE AGENT
# =============================================================================
AG_M = ['snaive', 'ets', 'theta', 'chronos2']
AG_NAME = {'snaive': 'Seasonal naive', 'ets': 'AutoETS', 'theta': 'AutoTheta', 'chronos2': 'Chronos-2'}
AG_TOOL = {'seasonal_naive': 'snaive', 'auto_ets': 'ets', 'auto_theta': 'theta', 'chronos2': 'chronos2'}


def comp_agent(N):
    out = {'series': {}}
    test = {}
    for s in SERIES:
        y, pos, Y, sc, F, _ = lt_forecasts(s)
        test[s] = {k: score(Y, F[k], sc)['mase'] for k in AG_M}
        v = cache(f'val_{s}')
        val = {k: float(np.mean(v[k])) for k in AG_M}
        out['series'][s] = {'test': test[s], 'val': val, 'val_best': min(val, key=val.get),
                            'test_best': min(test[s], key=test[s].get)}
    for mode in ('nothink', 'think'):
        if not have(f'agent_{mode}'):
            continue
        z = cache(f'agent_{mode}')
        for s in SERIES:
            c = AG_TOOL.get(str(z[f'choice_{s}']))
            out['series'][s][f'agent_{mode}'] = c
            out['series'][s][f'nbt_{mode}'] = int(z[f'nbt_{s}'])
            out['series'][s][f'secs_{mode}'] = float(z[f'secs_{s}'])
            out['series'][s][f'ntok_{mode}'] = int(z[f'ntok_{s}'])
            out['series'][s][f'trace_{mode}'] = json.loads(str(z[f'trace_{s}']))
    rules = {'chronos2': lambda s: 'chronos2', 'val_best': lambda s: out['series'][s]['val_best'],
             'test_best': lambda s: out['series'][s]['test_best']}
    for mode in ('nothink', 'think'):
        if all(f'agent_{mode}' in out['series'][s] for s in SERIES):
            rules[f'agent_{mode}'] = (lambda m: lambda s: out['series'][s][f'agent_{m}'] or 'snaive')(mode)
    out['gm'] = {r: gmean([test[s][f(s)] / test[s]['snaive'] for s in SERIES]) for r, f in rules.items()}
    N['agent'] = out
    fig, ax = plt.subplots(figsize=(10, 4.2))
    w = 0.2
    ss = list(SERIES)
    for j, k in enumerate(AG_M):
        ax.bar([i + (j - 1.5) * w for i in range(len(ss))], [test[s][k] / test[s]['snaive'] for s in ss], w,
               color={'snaive': st.Amber, 'ets': st.Forest, 'theta': st.Teal, 'chronos2': st.MainBlue}[k],
               label=AG_NAME[k])
    for mode, mk in (('nothink', 'v'), ('think', '*')):
        if f'agent_{mode}' in rules:
            for i, s in enumerate(ss):
                c = out['series'][s][f'agent_{mode}'] or 'snaive'
                j = AG_M.index(c)
                ax.plot(i + (j - 1.5) * w, test[s][c] / test[s]['snaive'] + 0.06, mk, color=st.IDAred, ms=9,
                        label=('Agent choice' if mode == 'nothink' else 'Agent choice with reasoning') if i == 0 else None)
    ax.axhline(1, color=st.DarkText, ls='--', lw=1)
    ax.set_xticks(range(len(ss)))
    ax.set_xticklabels([SHORT[s].replace(' ', '\n', 1) for s in ss], fontsize=10, rotation=0)
    ax.set_ylabel('Test MASE / seasonal naive')
    st.legend_outside_bottom(ax, ncol=3, y=-0.18)
    plt.tight_layout()
    save('aits_ch12_agent')


STEPS = [('lt', comp_lt), ('ofa', comp_ofa), ('ctx', comp_ctx), ('agent', comp_agent)]


def main(which):
    st.apply()
    N = json.load(open(NUMBERS)) if os.path.exists(NUMBERS) else {}
    for name, fn in STEPS:
        if which and name not in which:
            continue
        print('==', name, flush=True)
        try:
            fn(N)
        except FileNotFoundError as e:
            print('   skipped (missing cache):', e)
    json.dump(N, open(NUMBERS, 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))


if __name__ == '__main__':
    main(sys.argv[1:])
