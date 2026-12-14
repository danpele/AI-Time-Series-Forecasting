"""
ch13_compare.py -- Chapter 13 (AITS): statistical comparison of the forecasters of Chapters 10-12
==================================================================================================
Reads the saved forecasts of Chapters 10, 11 and 12 (no model is re-run): the seven series of Chapter 10, the same
rolling origins, nine quantile levels 0.1, ..., 0.9, univariate, context of 2,048 values (LLMTime: the history that
fits in 4,096 tokens).
  * statistical benchmarks (Chapter 10, statsforecast): seasonal naive, AutoETS, AutoTheta, AutoARIMA;
  * foundation models of 2024-2025 (Chapters 10 and 11): Chronos-Bolt base, TimesFM 2.5, Moirai 2.0 small, Chronos-2;
  * foundation models of 2026 (Chapter 11): TimesFM-3, TiRex-2, t0-gamma, Chronos-3 base, Timestral 209M,
    Toto 2.0 1B;
  * a language model (Chapter 12): LLMTime with Qwen3-8B Base, 20 sampled paths.
Components:
  * board   -- MASE and SQL (scaled quantile loss) per series, relative to the seasonal naive, geometric means over
               the seven series, series bootstrap of the rank of every model;
  * dm      -- per series: Diebold-Mariano test (HLN correction, lags for overlapping windows) of the per-origin SQL of
               the best model against every other model, Holm adjustment within the series;
  * mcs     -- per series: model confidence set at 10% (T_max statistic, moving-block bootstrap) on the per-origin SQL;
  * calib   -- coverage of each quantile level, pooled over series, origins and steps;
  * latency -- seconds per forecast on one laptop and the accuracy of each model;
  * runs    -- run-to-run variation of LLMTime: the 20 sampled paths split at random into two runs of 10 paths.
Output: charts/aits_ch13_cmp_*.pdf/.png, Quantlets/Ch_13/ch13_numbers.json (key 'cmp')
Run:  python3 Quantlets/Ch_13/ch13_compare.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
QL = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(QL, 'common'))
sys.path.insert(0, os.path.join(QL, 'Ch_10'))
import aits_style as st                                            # noqa: E402
from fm_core import dm_test, mcs, holm, gmean                      # noqa: E402
from ch10_fm import SERIES, load_series, origins, CTX_MAX, TAUS    # noqa: E402

OUT = os.path.join(HERE, 'ch13_numbers.json')
SEED = 2026
NBOOT = 2000
SER = list(SERIES)
SHORT = {'ro_load': 'Romanian load', 'de_price': 'German price', 'ett_ot': 'ETTh1 OT', 'uci_elec': 'UCI electricity',
         'jena_temp': 'Jena temperature', 'm5_foods': 'M5 FOODS_3', 'indpro': 'INDPRO'}
# key: (display name, group, cache file pattern)
MODELS = {
    'snaive': ('Seasonal naive', 'stat', ('10', 'stat_{s}', 'snaive')),
    'ets': ('AutoETS', 'stat', ('10', 'stat_{s}', 'ets')),
    'theta': ('AutoTheta', 'stat', ('10', 'stat_{s}', 'theta')),
    'arima': ('AutoARIMA', 'stat', ('10', 'stat_{s}', 'arima')),
    'bolt': ('Chronos-Bolt base', 'fm25', ('10', 'ser_bolt_base_{s}', 'Q')),
    'timesfm25': ('TimesFM 2.5', 'fm25', ('10', 'ser_timesfm25_{s}', 'Q')),
    'moirai2': ('Moirai 2.0 small', 'fm25', ('10', 'ser_moirai2_{s}', 'Q')),
    'chronos2': ('Chronos-2', 'fm25', ('11', 'ser_chronos2_{s}', 'Q')),
    'timesfm3': ('TimesFM-3', 'fm26', ('11', 'ser_timesfm3_{s}', 'Q')),
    'tirex2': ('TiRex-2', 'fm26', ('11', 'ser_tirex2_{s}', 'Q')),
    't0gamma': ('t0-gamma', 'fm26', ('11', 'ser_t0gamma_{s}', 'Q')),
    'c3_base': ('Chronos-3 base', 'fm26', ('11', 'ser_c3_base_{s}', 'Q')),
    'ts_209m': ('Timestral 209M', 'fm26', ('11', 'ser_ts_209m_{s}', 'Q')),
    'toto_1b': ('Toto 2.0 1B', 'fm26', ('11', 'ser_toto_1b_{s}', 'Q')),
    'llmtime': ('LLMTime (Qwen3-8B)', 'llm', ('12', 'lt_q8_{s}', 'Q')),
}
GCOL = {'stat': st.IDAred, 'fm25': st.MainBlue, 'fm26': st.Forest, 'llm': st.Purple}
GLAB = {'stat': 'Statistical benchmarks', 'fm25': 'Foundation models, 2024-2025', 'fm26': 'Foundation models, 2026',
        'llm': 'Language model (LLMTime)'}
SHORTM = {'snaive': 'Seasonal naive', 'ets': 'AutoETS', 'theta': 'AutoTheta', 'arima': 'AutoARIMA',
          'bolt': 'Chronos-Bolt', 'timesfm25': 'TimesFM 2.5', 'moirai2': 'Moirai 2.0', 'chronos2': 'Chronos-2',
          'timesfm3': 'TimesFM-3', 'tirex2': 'TiRex-2', 't0gamma': 't0-gamma', 'c3_base': 'Chronos-3 base',
          'ts_209m': 'Timestral 209M', 'toto_1b': 'Toto 2.0 1B', 'llmtime': 'LLMTime'}
CLAIMANTS = ['timesfm3', 't0gamma', 'c3_base', 'ts_209m']


def cache(ch, name):
    return np.load(os.path.join(QL, f'Ch_{ch}', 'cache', name + '.npz'), allow_pickle=True)


def mase_scales(y, pos, m):
    """Scale of MASE at each origin: in-sample MAE of the seasonal naive forecast (lag m) over the context."""
    return np.array([np.mean(np.abs(y[max(0, p - CTX_MAX):p][m:] - y[max(0, p - CTX_MAX):p][:-m])) for p in pos])


def overlap_lags(s):
    H, step = SERIES[s][3], SERIES[s][8]
    n = int(step[:-1] if step[-1] == 'D' else step[:-2])
    per = 24 * n if SERIES[s][2] == 'hourly' else n
    return int(np.ceil(H / per))


def load_all():
    D = {}
    for s in SER:
        y = load_series(s)
        pos = origins(s, y)
        H, m = SERIES[s][3], SERIES[s][4]
        Y = np.stack([y.values[p:p + H] for p in pos])
        sc = mase_scales(y.values, pos, m)
        F, secs = {}, {}
        for k, (_, _, (ch, pat, field)) in MODELS.items():
            d = cache(ch, pat.format(s=s))
            Q = np.sort(d[field], axis=-1)
            assert Q.shape[0] == len(pos), (k, s)
            F[k] = Q
            if k in ('snaive', 'ets', 'theta', 'arima'):
                secs[k] = float(d[field + '_secs']) / len(pos)
            elif 'secs_pred' in d.files:
                secs[k] = float(d['secs_pred']) / len(pos)
            elif 'secs' in d.files:
                secs[k] = float(np.sum(d['secs'])) / len(pos)
            else:
                secs[k] = float(d['secs_total']) / len(pos)
        S = cache('12', f'lt_q8_{s}')['S']
        D[s] = {'Y': Y, 'sc': sc, 'F': F, 'secs': secs, 'S': S, 'pos': pos}
    return D


def per_origin(Y, Q, sc):
    """Per-origin MASE of the median and SQL (mean over steps and levels of twice the pinball loss / scale)."""
    taus = np.asarray(TAUS)
    u = Y[..., None] - Q
    pin = np.maximum(taus * u, (taus - 1) * u)
    sql = 2 * pin.mean(axis=(1, 2)) / sc
    mase = np.abs(Y - Q[..., 4]).mean(axis=1) / sc
    return mase, sql


def comp_board(N, D):
    R = {s: {k: per_origin(D[s]['Y'], D[s]['F'][k], D[s]['sc']) for k in MODELS} for s in SER}
    rel = {met: pd.DataFrame({k: [R[s][k][j].mean() / R[s]['snaive'][j].mean() for s in SER] for k in MODELS}, index=SER)
           for j, met in enumerate(('mase', 'sql'))}
    agg = {met: rel[met].apply(lambda c: gmean(c.values)) for met in rel}
    rng = np.random.default_rng(SEED)
    L = np.log(rel['sql'].values)
    idx = rng.integers(0, len(SER), (NBOOT, len(SER)))
    gb = np.exp(L[idx].mean(axis=1))                                   # NBOOT x models
    ranks = gb.argsort(axis=1).argsort(axis=1) + 1
    keys = list(MODELS)
    p1 = (ranks == 1).mean(axis=0)
    lo, hi = np.percentile(gb, [5, 95], axis=0)
    order = agg['sql'].sort_values().index
    N['board'] = {'agg': {k: {'mase': round(float(agg['mase'][k]), 3), 'sql': round(float(agg['sql'][k]), 3),
                              'p_rank1': round(float(p1[keys.index(k)]), 3),
                              'int90': [round(float(lo[keys.index(k)]), 3), round(float(hi[keys.index(k)]), 3)],
                              'rank': int(list(order).index(k) + 1)} for k in keys},
                  'rel': {met: {s: {k: round(float(rel[met].loc[s, k]), 3) for k in keys} for s in SER} for met in rel},
                  'leader': MODELS[order[0]][0], 'leader_key': order[0], 'second': MODELS[order[1]][0],
                  'best_by_series': {s: MODELS[rel['sql'].loc[s].idxmin()][0] for s in SER},
                  'n_distinct_best': int(rel['sql'].idxmin(axis=1).nunique()),
                  'n_origins': {s: int(len(D[s]['pos'])) for s in SER}}
    fig, ax = plt.subplots(figsize=(9, 5.6))
    yy = np.arange(len(order))[::-1]
    for i, k in enumerate(order):
        j = keys.index(k)
        g = MODELS[k][1]
        ax.hlines(yy[i], lo[j], hi[j], color=GCOL[g], lw=5, alpha=0.4)
        ax.plot(agg['sql'][k], yy[i], 'o', color=GCOL[g], ms=7, zorder=3)
    ax.axvline(1, color=st.DarkText, ls='--', lw=1)
    ax.set_yticks(yy, [MODELS[k][0] for k in order])
    ax.set_xlabel('SQL relative to the seasonal naive, geometric mean over seven series')
    h = [plt.Line2D([], [], color=GCOL[g], marker='o', lw=5, alpha=0.6) for g in GCOL]
    ax.legend(h, [GLAB[g] for g in GCOL], loc='upper center', bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
    st.save_fig('aits_ch13_cmp_board')
    return R


def comp_dm(N, D, R):
    keys = list(MODELS)
    out, stat = {}, pd.DataFrame(index=keys, columns=SER, dtype=float)
    sig = pd.DataFrame(False, index=keys, columns=SER)
    for s in SER:
        means = {k: R[s][k][1].mean() for k in keys}
        best = min(means, key=means.get)
        res = {}
        for k in keys:
            if k == best:
                continue
            r = dm_test(R[s][k][1] - R[s][best][1], h=overlap_lags(s))
            res[k] = r
        adj = holm([res[k]['p'] for k in res])
        for k, a in zip(res, adj):
            res[k]['p_holm'] = float(a)
            stat.loc[k, s] = res[k]['hln']
            sig.loc[k, s] = a < 0.05
        second = sorted(res, key=lambda k: means[k])[0]
        out[s] = {'best': MODELS[best][0], 'best_key': best, 'second': MODELS[second][0],
                  'second_t': round(res[second]['hln'], 2), 'second_p': float(res[second]['p']),
                  'second_p_holm': float(res[second]['p_holm']),
                  'n_not_sig': int(sum(res[k]['p_holm'] >= 0.05 for k in res)),
                  'not_sig': [MODELS[k][0] for k in res if res[k]['p_holm'] >= 0.05],
                  'lags': overlap_lags(s), 'T': int(len(D[s]['pos']))}
    # the 2026 claimants: best claimant of the board against each other claimant, every series, Holm over all tests
    lead = min(CLAIMANTS, key=lambda k: N['board']['agg'][k]['sql'])
    tests = [(s, k, dm_test(R[s][k][1] - R[s][lead][1], h=overlap_lags(s))) for s in SER for k in CLAIMANTS if k != lead]
    adj = holm([t[2]['p'] for t in tests])
    raw_sig = sum(t[2]['p'] < 0.05 for t in tests)
    N['dm'] = {'series': out, 'n_cmp_per_series': len(keys) - 1,
               'claim': {'lead': MODELS[lead][0], 'n_tests': len(tests), 'n_sig_raw': int(raw_sig),
                         'n_sig_holm': int((adj < 0.05).sum()),
                         'n_lead_better_sig': int(sum(a < 0.05 and t[2]['hln'] > 0 for t, a in zip(tests, adj))),
                         'n_lead_worse_sig': int(sum(a < 0.05 and t[2]['hln'] < 0 for t, a in zip(tests, adj))),
                         'n_lead_lower_mean': int(sum(t[2]['dbar'] > 0 for t in tests))}}
    fig, ax = plt.subplots(figsize=(10, 3.6))
    M = stat.values.astype(float).T                                   # series x models
    lim = np.nanpercentile(np.abs(M), 95)
    ax.imshow(np.clip(np.nan_to_num(M, nan=0.0), 0, lim), cmap='Blues', vmin=0, vmax=lim, aspect='auto')
    for i, s_ in enumerate(SER):
        for j, k in enumerate(keys):
            if np.isnan(M[i, j]):
                ax.text(j, i, 'best', ha='center', va='center', fontsize=9, color=st.IDAred, fontweight='bold')
            else:
                ax.text(j, i, f'{M[i, j]:.1f}' + ('*' if sig.loc[k, s_] else ''), ha='center', va='center', fontsize=9,
                        color='white' if M[i, j] > 0.6 * lim else st.DarkText)
    ax.set_yticks(range(len(SER)), [SHORT[s_] for s_ in SER])
    ax.set_xticks(range(len(keys)), [SHORTM[k] for k in keys], rotation=45, ha='right')
    ax.set_title('DM statistic against the best model of the series; * Holm-adjusted p < 0.05', fontsize=11)
    st.save_fig('aits_ch13_cmp_dm')


def comp_mcs(N, D, R):
    keys = list(MODELS)
    P = pd.DataFrame(index=keys, columns=SER, dtype=float)
    out = {}
    for s in SER:
        L = pd.DataFrame({k: R[s][k][1] for k in keys})
        r = mcs(L, alpha=0.10, B=NBOOT, block=max(2, overlap_lags(s) + 1), seed=SEED)
        for k in keys:
            P.loc[k, s] = r['p'][k]
        out[s] = {'size': len(r['set']), 'set': [MODELS[k][0] for k in r['set']]}
    inall = [MODELS[k][0] for k in keys if (P.loc[k] >= 0.10).all()]
    N['mcs'] = {'series': out, 'alpha': 0.10, 'in_all': inall,
                'n_in': {MODELS[k][0]: int((P.loc[k] >= 0.10).sum()) for k in keys},
                'mean_size': round(float(np.mean([out[s]['size'] for s in SER])), 1)}
    fig, ax = plt.subplots(figsize=(10, 3.6))
    M = P.values.astype(float).T
    ax.imshow(M >= 0.10, cmap=matplotlib.colors.ListedColormap(['#FFFFFF00', st.LightBlue]), aspect='auto')
    for i in range(len(SER)):
        for j in range(len(keys)):
            ax.text(j, i, f'{M[i, j]:.2f}', ha='center', va='center', fontsize=9,
                    color=st.DarkText, fontweight='bold' if M[i, j] >= 0.10 else 'normal')
    ax.set_yticks(range(len(SER)), [SHORT[s_] for s_ in SER])
    ax.set_xticks(range(len(keys)), [SHORTM[k] for k in keys], rotation=45, ha='right')
    ax.set_title('Shaded: in the 90% model confidence set; number: MCS p-value', fontsize=11)
    st.save_fig('aits_ch13_cmp_mcs')


def comp_calib(N, D):
    keys = list(MODELS)
    cov = {k: np.array([np.concatenate([(D[s]['Y'] <= D[s]['F'][k][..., j]).ravel() for s in SER]).mean()
                        for j in range(len(TAUS))]) for k in keys}
    cov_s = {k: {s: float(((D[s]['Y'] >= D[s]['F'][k][..., 0]) & (D[s]['Y'] <= D[s]['F'][k][..., 8])).mean()) for s in SER}
             for k in keys}
    ece = {k: float(np.mean(np.abs(cov[k] - np.asarray(TAUS)))) for k in keys}
    N['calib'] = {'cov': {MODELS[k][0]: [round(float(x), 3) for x in cov[k]] for k in keys},
                  'cov80': {MODELS[k][0]: round(float(cov[k][8] - cov[k][0]), 3) for k in keys},
                  'cov80_series': {MODELS[k][0]: {s: round(v, 3) for s, v in cov_s[k].items()} for k in keys},
                  'mace': {MODELS[k][0]: round(ece[k], 3) for k in keys},
                  'best_mace': MODELS[min(ece, key=ece.get)][0], 'worst_mace': MODELS[max(ece, key=ece.get)][0]}
    show = ['ets', 'chronos2', 'timesfm3', 'tirex2', 't0gamma', 'c3_base', 'ts_209m', 'toto_1b', 'llmtime']
    cols = {'ets': st.IDAred, 'chronos2': st.MainBlue, 'timesfm3': st.Forest, 'tirex2': st.Amber, 't0gamma': st.Orange,
            'c3_base': st.Teal, 'ts_209m': st.Crimson, 'toto_1b': st.LightBlue, 'llmtime': st.Purple}
    fig, ax = plt.subplots(figsize=(9, 5.2))
    t = np.asarray(TAUS)
    ax.axhline(0, color=st.DarkText, ls='--', lw=1)
    for k in show:
        ax.plot(t, cov[k] - t, '-o', color=cols[k], lw=1.6, ms=4, label=MODELS[k][0])
    ax.set_xticks(t)
    ax.set_xlabel(r'Quantile level $\tau$')
    ax.set_ylabel(r'Share of outcomes below $\hat q_\tau$ minus $\tau$')
    st.legend_outside_bottom(ax, ncol=5, y=-0.18)
    st.save_fig('aits_ch13_cmp_calib')


def comp_latency(N, D):
    keys = list(MODELS)
    sec = {k: float(np.median([D[s]['secs'][k] for s in SER])) for k in keys}
    acc = {k: N['board']['agg'][k]['sql'] for k in keys}
    N['latency'] = {MODELS[k][0]: round(sec[k], 4) for k in keys}
    N['latency_ratio_llm_c2'] = round(sec['llmtime'] / sec['chronos2'], 0)
    fig, ax = plt.subplots(figsize=(9, 5.2))
    lab = {'snaive': (6, 4), 'ets': (6, 4), 'theta': (-6, -12), 'arima': (6, 4), 'bolt': (6, 4), 'llmtime': (-6, 6),
           'ts_209m': (-8, -12), 'c3_base': (6, 8), 'toto_1b': (6, -10), 'timesfm25': (-6, 8)}
    for k in keys:
        g = MODELS[k][1]
        ax.scatter(sec[k], acc[k], s=50, color=GCOL[g], zorder=3)
        if k in lab:
            dx, dy = lab[k]
            ax.annotate(MODELS[k][0], (sec[k], acc[k]), xytext=(dx, dy), textcoords='offset points', fontsize=10,
                        color=st.DarkText, ha='left' if dx > 0 else 'right')
    ax.set_xscale('log')
    ax.set_xlabel('Seconds per forecast (median over the seven series, log scale)')
    ax.set_ylabel('Relative SQL (geometric mean)')
    h = [plt.Line2D([], [], color=GCOL[g], marker='o', lw=0) for g in GCOL]
    ax.legend(h, [GLAB[g] for g in GCOL], loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=False)
    st.save_fig('aits_ch13_cmp_latency')


def comp_runs(N, D, R):
    """Two runs of LLMTime with 10 sampled paths each, drawn from the 20 saved paths without overlap."""
    rng = np.random.default_rng(SEED)
    NS = 500
    out = {}
    lo, hi, full, c2, diff = [], [], [], [], []
    for s in SER:
        Y, sc, S = D[s]['Y'], D[s]['sc'], D[s]['S']
        m_full = float((np.abs(Y - np.median(S, axis=1)).mean(axis=1) / sc).mean())
        vals, dabs, flips = [], [], 0
        ref = float(R[s]['chronos2'][0].mean())
        for _ in range(NS):
            p = rng.permutation(S.shape[1])
            a = (np.abs(Y - np.median(S[:, p[:10]], axis=1)).mean(axis=1) / sc).mean()
            b = (np.abs(Y - np.median(S[:, p[10:]], axis=1)).mean(axis=1) / sc).mean()
            vals += [a, b]
            dabs.append(abs(a - b))
            flips += (a < ref) != (b < ref)
        vals = np.array(vals)
        out[s] = {'full': round(m_full, 3), 'p05': round(float(np.percentile(vals, 5)), 3),
                  'p95': round(float(np.percentile(vals, 95)), 3), 'mean_abs_diff': round(float(np.mean(dabs)), 3),
                  'rel_spread': round(float((np.percentile(vals, 95) - np.percentile(vals, 5)) / m_full), 3),
                  'chronos2': round(ref, 3), 'flip_share': round(flips / NS, 3)}
        lo.append(out[s]['p05'] / m_full)
        hi.append(out[s]['p95'] / m_full)
    N['runs'] = {'series': out, 'n_splits': NS, 'max_rel_spread': max(v['rel_spread'] for v in out.values()),
                 'max_rel_spread_series': SHORT[max(out, key=lambda s: out[s]['rel_spread'])],
                 'n_flip_series': int(sum(v['flip_share'] > 0 for v in out.values()))}
    fig, ax = plt.subplots(figsize=(9, 4.8))
    yy = np.arange(len(SER))[::-1]
    for i, s in enumerate(SER):
        o = out[s]
        ax.hlines(yy[i], o['p05'] / o['full'], o['p95'] / o['full'], color=st.Purple, lw=6, alpha=0.45)
        ax.plot(1, yy[i], 'o', color=st.Purple, ms=6, zorder=3)
        ax.plot(o['chronos2'] / o['full'], yy[i], 'D', color=st.MainBlue, ms=6, zorder=3)
    ax.axvline(1, color=st.DarkText, ls='--', lw=1)
    ax.set_yticks(yy, [SHORT[s] for s in SER])
    ax.set_xlabel('MASE relative to the LLMTime forecast from all 20 paths')
    h = [plt.Line2D([], [], color=st.Purple, lw=6, alpha=0.45), plt.Line2D([], [], color=st.Purple, marker='o', lw=0),
         plt.Line2D([], [], color=st.MainBlue, marker='D', lw=0)]
    ax.legend(h, ['5%-95% range over runs of 10 paths', 'LLMTime, 20 paths', 'Chronos-2'], loc='upper center',
              bbox_to_anchor=(0.5, -0.15), ncol=3, frameon=False)
    st.save_fig('aits_ch13_cmp_runs')


def main(which):
    st.apply()
    N = json.load(open(OUT)) if os.path.exists(OUT) else {}
    D = load_all()
    C = N.setdefault('cmp', {})
    C['models'] = {k: MODELS[k][0] for k in MODELS}
    R = comp_board(C, D)
    if 'dm' in which:
        comp_dm(C, D, R)
    if 'mcs' in which:
        comp_mcs(C, D, R)
    if 'calib' in which:
        comp_calib(C, D)
    if 'latency' in which:
        comp_latency(C, D)
    if 'runs' in which:
        comp_runs(C, D, R)
    json.dump(N, open(OUT, 'w'), indent=1, default=str)
    print(json.dumps(C, indent=1, default=str)[:8000])


if __name__ == '__main__':
    main(sys.argv[1:] or ['board', 'dm', 'mcs', 'calib', 'latency', 'runs'])
