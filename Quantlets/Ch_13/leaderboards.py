"""
leaderboards.py -- Chapter 13 (AITS): do foundation-model rankings survive a change of benchmark?
=================================================================================================
Raw results of three public benchmarks, saved once in data/benchmarks/ (11 December 2026):
  * fev-bench (Shchur et al. 2025, arXiv:2509.26468): 100 tasks, one CSV per model, github.com/autogluon/fev;
  * GIFT-Eval (Aksu et al. 2024, arXiv:2410.10393): 97 dataset/horizon configurations, one CSV per model,
    huggingface.co/spaces/Salesforce/GIFT-Eval;
  * BOOM (Cohen et al. 2025, arXiv:2505.14766): observability series, aggregated leaderboard,
    huggingface.co/spaces/Datadog/BOOM.
Each benchmark is aggregated with its own published rule:
  * fev-bench: skill score 1 - geometric mean over tasks of clip(error / error of seasonal naive, 0.01, 100), a
    failed task counts as the seasonal naive (ratio 1); probabilistic metric SQL (scaled quantile loss), point MASE;
  * GIFT-Eval: geometric mean over configurations of CRPS (weighted quantile loss) and MASE relative to seasonal naive;
  * BOOM: the leaderboard values (geometric means of MASE and CRPS relative to seasonal naive).
Components:
  * agree  -- fev-bench skill against GIFT-Eval relative CRPS for the models on both; Kendall tau of the two rankings;
  * bump   -- ranks of the models present on all three benchmarks;
  * boot   -- task bootstrap on fev-bench: probability of rank 1 and 90% rank intervals of the leading models;
  * leak   -- test-data leakage declared on the leaderboards (GIFT-Eval flag, fev-bench trained_on_this_dataset):
              rank of each model on all tasks and on the tasks it did not see in training (all models compared on
              the same tasks);
  * types  -- model types among the leading GIFT-Eval entries (agentic systems, fine-tuned and pretrained models);
  * agg    -- four aggregation rules on the same fev-bench matrix (skill score, arithmetic mean of ratios, average
              rank, win rate) and the ranks they give;
  * gap    -- the lead of the fev-bench leader over the next nine entries: task bootstrap interval of the skill
              difference, sign-flip test of the mean log-ratio difference, Holm adjustment;
  * claims -- ranks of the 2026 models whose makers claim first place (TimesFM-3, Timestral, t0, Chronos-3) on
              fev-bench and GIFT-Eval: all entries, pretrained zero-shot entries, entries without declared leakage.
Output: charts/aits_ch13_lb_*.pdf/.png, Quantlets/Ch_13/leaderboards_numbers.json
Run:  python3 Quantlets/Ch_13/leaderboards.py [name ...]
AI for Time Series Forecasting - Daniel Traian PELE
"""

import glob
import json
import os
import re
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402
from scipy import stats                                            # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import aits_style as st                                            # noqa: E402

BENCH = os.path.join(HERE, '..', '..', 'data', 'benchmarks')
OUT = os.path.join(HERE, 'leaderboards_numbers.json')
SEED = 2026
NBOOT = 2000          # task bootstrap replications
TOPK = 10             # models followed in the bootstrap
GIFT_CRPS = 'eval_metrics/mean_weighted_sum_quantile_loss'
GIFT_MASE = 'eval_metrics/MASE[0.5]'

# the same model under the three naming schemes: display name -> (fev-bench file, GIFT-Eval folder, BOOM row)
SAME = {
    'Seasonal naive': ('seasonal_naive', 'Seasonal_Naive', 'seasonalnaive'),
    'AutoARIMA': ('autoarima', 'Auto_Arima', 'autoarima'),
    'AutoETS': ('autoets', 'Auto_ETS', 'autoets'),
    'AutoTheta': ('autotheta', 'Auto_Theta', 'autotheta'),
    'Chronos-Bolt': ('chronos-bolt', 'chronos_bolt_base', 'chronos_bolt_base'),
    'Chronos-2': ('chronos-2', 'Chronos-2', 'chronos_2'),
    'TimesFM-2.5': ('timesfm-2_5', 'TimesFM-2.5', 'timesfm_2_5_200m'),
    'Moirai-2': ('moirai-2_0', 'Moirai2', 'moirai_2_small'),
    'Toto 1.0': ('toto-1_0', 'Toto_Open_Base_1.0', 'Toto-Open-Base-1.0'),
    'Toto 2.0 4M': ('toto-2_0-4m', 'Toto-2.0-4m', 'toto_2.0_4m'),
    'Toto 2.0 22M': ('toto-2_0-22m', 'Toto-2.0-22m', 'toto_2.0_22m'),
    'Toto 2.0 313M': ('toto-2_0-313m', 'Toto-2.0-313m', 'toto_2.0_313m'),
    'Toto 2.0 1B': ('toto-2_0-1b', 'Toto-2.0-1B', 'toto_2.0_1b'),
    'Toto 2.0 2.5B': ('toto-2_0-2_5b', 'Toto-2.0-2.5B', 'toto_2.0_2.5b'),
    'Sundial': ('sundial-base', 'sundial_base_128m', None),
    'TiRex': ('tirex', 'TiRex', None),
    'TiRex-2': ('tirex-2', 'TiRex-2-Zeroshot', None),
    'TimesFM-3': ('timesfm-3', 'TimesFM-3', None),
    't0-beta': ('t0-beta', 't0-beta', None),
    't0-gamma': ('t0-gamma', 't0-gamma', None),
    'TabPFN-TS': ('tabpfn-ts', 'TabPFN-TS', None),
    'TimeH2O': ('timeh2o-v1', 'TimeH2O-v1', None),
    'TimeH2O tiny': ('timeh2o-v1-tiny', 'TimeH2O-v1-tiny', None),
    'DeepAR': ('deepar', 'DeepAR', None),
    'PatchTST': ('patchtst', 'PatchTST', None),
    'TFT': ('tft', 'TFT', None),
    'Naive': ('naive', 'Naive', None),
    'ChakraTS-OS-10M': ('chakrats-os-10m', 'ChakraTS-OS-10M', None),
    'iAmTime': ('iamtime', 'iAmTime', None),
    'Zitra-Core-3.5': ('zitra-core-3_5', 'Zitra-Core-3.5', None),
    'Zitra-Titan-3.5': ('zitra-titan-3_5', 'Zitra-Titan-3.5', None),
}
for s in ('tiny', 'mini', 'small', 'base', 'large'):
    SAME[f'Chronos-3 {s}'] = (f'chronos-3-{s}', f'Chronos-3 ({s.capitalize()})', None)
for s in ('5m', '28m', '123m', '209m'):
    SAME[f'Timestral {s.upper()}'] = (f'timestral-{s}', f'Timestral-{s.upper()}', None)
for s in ('femto', 'nano', 'pico'):
    SAME[f'PDM-{s.capitalize()}'] = (f'pdm-{s}', f'PDM-{s.capitalize()}', None)
for s in ('25m', '60m', '178m', '297m'):
    SAME[f'Simons-{s.upper()}'] = (f'simons-{s}', f'Simons-{s.upper()}', None)


# ------------------------------------------------------------------------------------------------ data
def load_fev():
    rows = []
    for f in sorted(glob.glob(os.path.join(BENCH, 'fev_bench', '*.csv'))):
        d = pd.read_csv(f)
        d['key'] = os.path.basename(f)[:-4]
        rows.append(d)
    return pd.concat(rows, ignore_index=True)


def fev_ratios(fev, metric, drop_leaked=False):
    """Task x model matrix of error / error of seasonal naive (fev-bench rule: missing task = ratio 1, clip)."""
    base = fev[fev.key == 'seasonal_naive'].set_index('task_name')[metric]
    d = fev.copy()
    if drop_leaked:
        d.loc[d.trained_on_this_dataset.astype('boolean').fillna(False).astype(bool), metric] = np.nan
    m = d.pivot_table(index='task_name', columns='key', values=metric, aggfunc='first').reindex(base.index)
    return m.div(base, axis=0).fillna(1.0).clip(0.01, 100)


def skill(r):
    return 1 - np.exp(np.log(r).mean())


def load_gift():
    rows, cfg = [], {}
    for f in sorted(glob.glob(os.path.join(BENCH, 'gift_eval', '*', 'all_results.csv'))):
        m = os.path.basename(os.path.dirname(f))
        d = pd.read_csv(f)
        d['key'] = m
        d['dataset'] = d['dataset'].str.lower()
        rows.append(d.drop_duplicates('dataset'))
        c = f.replace('all_results.csv', 'config.json')
        cfg[m] = json.load(open(c)) if os.path.exists(c) else {}
    g = pd.concat(rows, ignore_index=True)
    base = g[g.key == 'Seasonal_Naive'].set_index('dataset')
    out = {}
    for k, d in g.groupby('key'):
        d = d.set_index('dataset').reindex(base.index)
        if d[GIFT_CRPS].isna().any():
            continue
        out[k] = {'CRPS': float(np.exp(np.log(d[GIFT_CRPS] / base[GIFT_CRPS]).mean())),
                  'MASE': float(np.exp(np.log(d[GIFT_MASE] / base[GIFT_MASE]).mean())),
                  'leak': cfg[k].get('testdata_leakage', 'n/a'), 'type': cfg[k].get('model_type', 'n/a')}
    return pd.DataFrame(out).T, len(base)


def load_boom():
    return pd.read_csv(os.path.join(BENCH, 'boom', 'leaderboards', 'BOOM_leaderboard.csv')).set_index('model')


# ------------------------------------------------------------------------------------------------ components
def comp_agree(N, fev, gift):
    sq = skill(fev_ratios(fev, 'SQL'))
    rows = [(name, sq[f], gift.loc[g, 'CRPS']) for name, (f, g, _) in SAME.items() if f in sq and g in gift.index]
    d = pd.DataFrame(rows, columns=['model', 'fev', 'gift']).set_index('model')
    d = d.drop(index=[m for m in ('AutoETS',) if m in d.index])        # AutoETS: GIFT-Eval geometric mean dominated by a few failures
    tau, p = stats.kendalltau(-d.fev, d.gift)
    rf, rg = d.fev.rank(ascending=False), d.gift.rank()
    N['agree'] = {'n_models': int(len(d)), 'kendall_tau': round(float(tau), 3), 'p_value': float(f'{p:.2g}'),
                  'top1_fev': rf.idxmin(), 'top1_gift': rg.idxmin(),
                  'max_rank_shift': int((rf - rg).abs().max()), 'max_shift_model': (rf - rg).abs().idxmax(),
                  'ranks': {m: [int(rf[m]), int(rg[m])] for m in d.index}}
    fig, ax = plt.subplots(figsize=(9, 6.2))
    fm = d.index.str.contains('Chronos|TimesFM|TiRex|Toto|Moirai|Sundial|Timestral|t0|TabPFN|TimeH2O|PDM|Simons|Zitra|ChakraTS|iAmTime')
    n = len(d)
    ax.plot([1, n], [1, n], color=st.DarkText, lw=0.8, ls='--', label='Same rank on both benchmarks')
    ax.scatter(rf[~fm], rg[~fm], s=34, color=st.IDAred, label='Statistical and deep baselines', zorder=3)
    ax.scatter(rf[fm], rg[fm], s=34, color=st.MainBlue, label='Pretrained foundation models', zorder=3)
    off = {'Chronos-3 large': (8, -6), 'Chronos-2': (-8, 4), 'TimesFM-2.5': (8, 2), 'ChakraTS-OS-10M': (-8, 4),
           'Seasonal naive': (-8, 6), 'TimesFM-3': (8, -8)}
    for m, (dx, dy) in off.items():
        if m in d.index:
            ax.annotate(m, (rf[m], rg[m]), xytext=(dx, dy), textcoords='offset points', fontsize=10.5,
                        color=st.DarkText, ha='left' if dx > 0 else 'right')
    ax.set_xlabel('Rank on fev-bench (skill score, SQL)')
    ax.set_ylabel('Rank on GIFT-Eval (relative CRPS)')
    ax.set_xlim(0, n + 4)
    ax.set_ylim(0, n + 2)
    st.legend_outside_bottom(ax, ncol=3, y=-0.13)
    st.save_fig('aits_ch13_lb_agree')


def comp_bump(N, fev, gift, boom):
    sq = skill(fev_ratios(fev, 'SQL'))
    names = [n for n, (f, g, b) in SAME.items() if b and f in sq and g in gift.index and b in boom.index]
    d = pd.DataFrame({'fev-bench': [-sq[SAME[n][0]] for n in names],
                      'GIFT-Eval': [gift.loc[SAME[n][1], 'CRPS'] for n in names],
                      'BOOM': [boom.loc[SAME[n][2], 'CRPS'] + 1e-6 * boom.loc[SAME[n][2], 'MASE'] for n in names]},
                     index=names).rank()
    taus = {f'{a} vs {b}': round(float(stats.kendalltau(d[a], d[b])[0]), 3)
            for a, b in (('fev-bench', 'GIFT-Eval'), ('fev-bench', 'BOOM'), ('GIFT-Eval', 'BOOM'))}
    N['bump'] = {'n_models': len(names), 'kendall_tau': taus, 'top1': {c: d[c].idxmin() for c in d},
                 'ranks': {m: [int(x) for x in d.loc[m]] for m in d.index}}
    fig, ax = plt.subplots(figsize=(9, 6.2))
    cols = {m: (st.Purple if m.startswith('Toto') else st.MainBlue if m in ('Chronos-2', 'Chronos-Bolt', 'TimesFM-2.5', 'Moirai-2')
                else st.IDAred) for m in names}
    for m in names:
        ax.plot(range(3), d.loc[m], '-o', color=cols[m], lw=1.6, ms=5)
        ax.annotate(m, (2, d.loc[m, 'BOOM']), xytext=(6, 0), textcoords='offset points', va='center', fontsize=10, color=cols[m])
        ax.annotate(m, (0, d.loc[m, 'fev-bench']), xytext=(-6, 0), textcoords='offset points', va='center', ha='right', fontsize=10, color=cols[m])
    ax.set_xticks(range(3), list(d.columns))
    ax.set_xlim(-0.9, 2.9)
    ax.set_yticks(range(1, len(names) + 1, 2))
    ax.invert_yaxis()
    ax.set_ylabel('Rank by probabilistic score (1 = best)')
    for sp in ('left',):
        ax.spines[sp].set_visible(True)
    h = [plt.Line2D([], [], color=c, marker='o', lw=1.6) for c in (st.Purple, st.MainBlue, st.IDAred)]
    ax.legend(h, ['Toto family (Datadog, publisher of BOOM)', 'Other foundation models', 'Statistical baselines'],
              loc='upper center', bbox_to_anchor=(0.5, -0.08), ncol=3, frameon=False)
    st.save_fig('aits_ch13_lb_bump')


def nice(k):
    inv = {v[0]: n for n, v in SAME.items()}
    if k in inv:
        return inv[k]
    import yaml
    meta = yaml.safe_load(open(os.path.join(BENCH, 'fev_bench', '_models.yaml')))
    m = meta.get(k) or {}
    return m.get('display_name') or {'flowstate': 'FlowState', 'chakrats_api': 'ChakraTS API'}.get(k, k)


def comp_boot(N, fev):
    r = fev_ratios(fev, 'SQL')
    full = fev.groupby('key').task_name.nunique()
    r = r[[k for k in r.columns if full[k] == len(r)]]
    sk = skill(r).sort_values(ascending=False)
    top = list(sk.index[:TOPK])
    L = np.log(r[top].values)
    rng = np.random.default_rng(SEED)
    ranks = np.empty((NBOOT, TOPK), int)
    for b in range(NBOOT):
        i = rng.integers(0, len(L), len(L))
        ranks[b] = stats.rankdata(L[i].mean(0), method='min')
    p1 = (ranks == 1).mean(0)
    lo, hi = np.percentile(ranks, [5, 95], axis=0)
    N['boot'] = {'n_tasks': int(len(r)), 'n_boot': NBOOT,
                 'models': {m: {'skill': round(float(sk[m]), 4), 'p_rank1': round(float(p1[j]), 3),
                                'rank_90': [int(lo[j]), int(hi[j])]} for j, m in enumerate(top)},
                 'gap_1_2': round(float(sk.iloc[0] - sk.iloc[1]), 4), 'gap_1_10': round(float(sk.iloc[0] - sk.iloc[TOPK - 1]), 4)}
    fig, ax = plt.subplots(figsize=(9, 5.2))
    y = np.arange(TOPK)[::-1]
    ax.hlines(y, lo, hi, color=st.MainBlue, lw=5, alpha=0.45, label='90% bootstrap interval of the rank')
    ax.plot(np.arange(1, TOPK + 1), y, 'o', color=st.IDAred, ms=7, label='Rank on the 100 tasks')
    for j, m in enumerate(top):
        if p1[j] > 0:
            ax.annotate(f'P(rank 1) = {p1[j]:.3f}', (hi[j], y[j]), xytext=(8, 0), textcoords='offset points', va='center', fontsize=10.5)
    ax.set_yticks(y, [nice(m) for m in top])
    ax.set_xlim(0.5, TOPK + 0.8)
    ax.set_xticks(range(1, TOPK + 1))
    ax.set_xlabel('Rank by fev-bench skill score (SQL)')
    st.legend_outside_bottom(ax, ncol=2, y=-0.17)
    st.save_fig('aits_ch13_lb_boot')


def comp_leak(N, fev, gift):
    share = fev.groupby('key').trained_on_this_dataset.mean().fillna(0)
    lk = share[share > 0].sort_values(ascending=False)
    r = fev_ratios(fev, 'SQL')
    s_all = skill(r)
    rk_all = s_all.rank(ascending=False)
    seen = fev.pivot_table(index='task_name', columns='key', values='trained_on_this_dataset', aggfunc='first').reindex(r.index)
    s_cln, rk_cln, n_cln = {}, {}, {}
    for k in lk.index:
        keep = ~seen[k].astype('boolean').fillna(False).astype(bool)            # tasks model k did not see
        sk = skill(r[keep])
        s_cln[k], rk_cln[k], n_cln[k] = sk[k], sk.rank(ascending=False)[k], int(keep.sum())
    gl = gift.groupby(['type', 'leak']).size()
    N['leak'] = {'fev': {k: {'share_tasks': round(float(lk[k]), 2), 'skill_all': round(float(s_all[k]), 4),
                             'skill_clean': round(float(s_cln[k]), 4), 'rank_all': int(rk_all[k]), 'rank_clean': int(rk_cln[k]),
                             'n_clean_tasks': n_cln[k]}
                         for k in lk.index},
                 'n_models_fev': int(s_all.size),
                 'gift_flagged': int((gift.leak == 'Yes').sum()), 'gift_models': int(len(gift)),
                 'gift_by_type': {f'{a} / {b}': int(v) for (a, b), v in gl.items()}}
    ks = [k for k in lk.index if lk[k] >= 0.05]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    y = np.arange(len(ks))[::-1]
    for i, k in enumerate(ks):
        ax.annotate('', (rk_cln[k], y[i]), (rk_all[k], y[i]), arrowprops=dict(arrowstyle='->', color=st.DarkText, lw=1.2))
        ax.annotate(f'{100 * lk[k]:.0f}% of tasks seen in training', (max(rk_all[k], rk_cln[k]), y[i]), xytext=(10, 0),
                    textcoords='offset points', va='center', fontsize=10.5)
    ax.plot([rk_all[k] for k in ks], y, 'o', color=st.IDAred, ms=8, label='All 100 tasks (as published)', zorder=3)
    ax.plot([rk_cln[k] for k in ks], y, 'o', color=st.MainBlue, ms=8, label='Only the tasks the model did not see', zorder=3)
    ax.set_yticks(y, [nice(k) for k in ks])
    ax.set_xlim(30, s_all.size + 12)
    ax.set_ylim(-0.6, len(ks) - 0.4)
    ax.set_xlabel(f'Rank among the {s_all.size} fev-bench entries (1 = best)')
    st.legend_outside_bottom(ax, ncol=2, y=-0.2)
    st.save_fig('aits_ch13_lb_leak')


def comp_types(N, gift):
    g = gift.sort_values('CRPS')
    top = g.head(20)
    N['types'] = {'top20_by_type': {k: int(v) for k, v in top.type.value_counts().items()},
                  'best_pretrained': g[g.type.isin(['pretrained', 'zero-shot'])].index[0],
                  'best_pretrained_rank': int(np.flatnonzero(g.type.isin(['pretrained', 'zero-shot']))[0] + 1),
                  'top1': g.index[0], 'top1_type': g.type.iloc[0], 'n_models': int(len(g))}


def fev_full(fev, metric='SQL'):
    """Task x model matrix of the raw errors of the models that completed all tasks."""
    full = fev.groupby('key').task_name.nunique()
    keys = [k for k in full.index if full[k] == fev.task_name.nunique()]
    return fev[fev.key.isin(keys)].pivot_table(index='task_name', columns='key', values=metric, aggfunc='first')


def comp_agg(N, fev):
    """Four aggregation rules over the same task x model matrix of fev-bench (SQL):
    skill score (1 - geometric mean of clipped ratios), arithmetic mean of the ratios, average rank, win rate."""
    E = fev_full(fev)
    r = E.div(E['seasonal_naive'], axis=0).clip(0.01, 100)
    gm = 1 - np.exp(np.log(r).mean())
    am = 1 - r.mean()
    rk = E.rank(axis=1)                                          # rank 1 = lowest error on the task
    ar = rk.mean()
    m = E.shape[1]
    wr = (m - rk).sum() / (len(E) * (m - 1))                     # share of (task, opponent) pairs won, ties count 1/2
    R = pd.DataFrame({'Skill score (geometric mean)': gm.rank(ascending=False),
                      'Arithmetic mean of ratios': am.rank(ascending=False),
                      'Average rank': ar.rank(), 'Win rate': wr.rank(ascending=False)})
    top = list(gm.sort_values(ascending=False).index[:12])
    cols = list(R.columns)
    taus = {f'{a} | {b}': round(float(stats.kendalltau(R[a], R[b])[0]), 3) for i, a in enumerate(cols) for b in cols[i + 1:]}
    first = {c: nice(R[c].idxmin()) for c in cols}
    # worked example: two models, two tasks
    N['agg'] = {'n_models': int(m), 'n_tasks': int(len(E)), 'kendall_tau': taus, 'top1': first,
                'top12': {nice(k): [int(R.loc[k, c]) for c in cols] for k in top},
                'max_shift_top12': int((R.loc[top].max(axis=1) - R.loc[top].min(axis=1)).max()),
                'am_max_ratio_task': E.index[int(np.argmax(r.max(axis=1).values))],
                'am_max_ratio': round(float(r.max().max()), 2),
                'n_distinct_top1': len(set(first.values()))}
    fig, ax = plt.subplots(figsize=(9, 5.4))
    x = np.arange(len(cols))
    colors = st.PALETTE + [st.Teal, st.LightBlue, st.Crimson, st.Forest]
    for j, k in enumerate(top):
        ax.plot(x, R.loc[k, cols], '-o', color=colors[j % len(colors)], lw=1.5, ms=5)
        ax.annotate(nice(k), (x[-1], R.loc[k, cols[-1]]), xytext=(6, 0), textcoords='offset points', va='center',
                    fontsize=10, color=colors[j % len(colors)])
        ax.annotate(nice(k), (x[0], R.loc[k, cols[0]]), xytext=(-6, 0), textcoords='offset points', va='center',
                    ha='right', fontsize=10, color=colors[j % len(colors)])
    ax.set_xticks(x, ['Skill score\n(geometric mean)', 'Arithmetic mean\nof ratios', 'Average rank', 'Win rate'])
    ax.set_xlim(-1.1, len(cols) - 1 + 1.1)
    ax.invert_yaxis()
    ax.set_ylabel(f'Rank among the {m} entries with all tasks')
    ax.spines['left'].set_visible(True)
    st.save_fig('aits_ch13_lb_agg')


def comp_gap(N, fev):
    """Is the leader of fev-bench separated from the next entries? Paired task bootstrap of the difference of skill
    scores and a sign-flip (randomisation) test of the mean log-ratio difference, Holm-adjusted over the comparisons."""
    E = fev_full(fev)
    r = E.div(E['seasonal_naive'], axis=0).clip(0.01, 100)
    L = np.log(r)
    sk = (1 - np.exp(L.mean())).sort_values(ascending=False)
    lead, rest = sk.index[0], list(sk.index[1:10])
    rng = np.random.default_rng(SEED)
    n = len(L)
    idx = rng.integers(0, n, (NBOOT, n))
    signs = rng.choice([-1.0, 1.0], (NBOOT * 5, n))
    out, pvals = {}, []
    for k in rest:
        d = (L[k] - L[lead]).values                               # > 0: the leader has the lower error on the task
        gap = float(sk[lead] - sk[k])
        bs = np.array([np.exp(L[k].values[i].mean()) - np.exp(L[lead].values[i].mean()) for i in idx])
        t_obs = abs(d.mean())
        p = float((np.abs((signs * d).mean(axis=1)) >= t_obs).mean())
        out[k] = {'gap': round(gap, 4), 'ci95': [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)],
                  'p': p, 'wins_leader': int((d > 0).sum())}
        pvals.append(p)
    from fm_core import holm
    adj = holm(pvals)
    for k, a in zip(rest, adj):
        out[k]['p_holm'] = float(a)
    N['gap'] = {'leader': nice(lead), 'n_tasks': int(n), 'n_models': int(E.shape[1]),
                'models': {nice(k): v for k, v in out.items()},
                'n_sig_holm': int(sum(a < 0.05 for a in adj)), 'n_cmp': len(rest)}
    fig, ax = plt.subplots(figsize=(9, 5.0))
    y = np.arange(len(rest))[::-1]
    for i, k in enumerate(rest):
        lo, hi = out[k]['ci95']
        sig = out[k]['p_holm'] < 0.05
        ax.hlines(y[i], 100 * lo, 100 * hi, color=st.MainBlue, lw=5, alpha=0.45)
        ax.plot(100 * out[k]['gap'], y[i], 'o', ms=7, color=st.IDAred if sig else st.MainBlue, zorder=3)
    ax.axvline(0, color=st.DarkText, ls='--', lw=1)
    ax.set_yticks(y, [nice(k) for k in rest])
    ax.set_xlabel(f'Skill-score lead of {nice(lead)} over the entry (points of SQL skill)')
    h = [plt.Line2D([], [], color=st.MainBlue, lw=5, alpha=0.45),
         plt.Line2D([], [], color=st.IDAred, marker='o', lw=0), plt.Line2D([], [], color=st.MainBlue, marker='o', lw=0)]
    ax.legend(h, ['95% task-bootstrap interval', 'Difference significant (Holm, 5%)', 'Not significant (Holm, 5%)'],
              loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=3, frameon=False)
    st.save_fig('aits_ch13_lb_gap')


CLAIMS = {'TimesFM-3': ('timesfm-3', 'TimesFM-3'), 'Timestral 209M': ('timestral-209m', 'Timestral-209M'),
          't0-gamma': ('t0-gamma', 't0-gamma'), 'Chronos-3 large': ('chronos-3-large', 'Chronos-3 (Large)')}


def comp_claims(N, fev, gift):
    """Ranks of the four 2026 models whose makers claim first place, on the two independent leaderboards, among all
    entries, among pretrained zero-shot models only, and on GIFT-Eval among entries without declared leakage."""
    import yaml
    meta = yaml.safe_load(open(os.path.join(BENCH, 'fev_bench', '_models.yaml')))
    sq = skill(fev_ratios(fev, 'SQL'))
    zs = [k for k in sq.index if (meta.get(k) or {}).get('model_type') == 'pretrained' and (meta.get(k) or {}).get('zero_shot')]
    g = gift.copy()
    g_pre = g[g.type.isin(['pretrained', 'zero-shot'])]
    g_clean = g_pre[g_pre.leak != 'Yes']
    out = {}
    for name, (f, gk) in CLAIMS.items():
        out[name] = {'fev_all': int(sq.rank(ascending=False)[f]), 'fev_zs': int(sq[zs].rank(ascending=False)[f]),
                     'gift_all': int(g.CRPS.rank()[gk]), 'gift_pre': int(g_pre.CRPS.rank()[gk]),
                     'gift_clean': int(g_clean.CRPS.rank()[gk]) if gk in g_clean.index else None,
                     'fev_skill': round(float(sq[f]), 4), 'gift_crps': round(float(g.loc[gk, 'CRPS']), 4),
                     'gift_leak': str(g.loc[gk, 'leak'])}
    N['claims'] = {'models': out, 'n_fev': int(sq.size), 'n_fev_zs': len(zs), 'n_gift': int(len(g)),
                   'n_gift_pre': int(len(g_pre)), 'n_gift_clean': int(len(g_clean)),
                   'fev_top_zs': nice(sq[zs].idxmax()), 'gift_top_pre': g_pre.CRPS.idxmin(),
                   'gift_top_clean': g_clean.CRPS.idxmin(), 'fev_top_all': nice(sq.idxmax()), 'gift_top_all': g.CRPS.idxmin()}
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.4), sharey=True)
    names = list(CLAIMS)
    y = np.arange(len(names))[::-1]
    for ax, cols_, labs, ttl in ((axs[0], ('fev_all', 'fev_zs'), (f'All {sq.size} entries', f'{len(zs)} pretrained zero-shot'), 'fev-bench (skill score, SQL)'),
                                 (axs[1], ('gift_all', 'gift_pre', 'gift_clean'), (f'All {len(g)} entries', f'{len(g_pre)} pretrained', f'{len(g_clean)} pretrained, no declared leakage'), 'GIFT-Eval (relative CRPS)')):
        for j, (c, lab) in enumerate(zip(cols_, labs)):
            v = [out[n][c] if out[n][c] is not None else np.nan for n in names]
            ax.plot(v, y + 0.18 * (1 - j), 'o', ms=7, color=[st.IDAred, st.MainBlue, st.Forest][j], label=lab)
            for vi, yi in zip(v, y + 0.18 * (1 - j)):
                if not np.isnan(vi):
                    ax.annotate(f'{int(vi)}', (vi, yi), xytext=(6, 0), textcoords='offset points', va='center', fontsize=10)
        ax.set_xscale('log')
        ax.set_xticks([1, 2, 5, 10, 20, 50], ['1', '2', '5', '10', '20', '50'])
        ax.minorticks_off()
        ax.set_xlabel('Rank (1 = best, log scale)')
        ax.set_title(ttl, fontsize=12)
        ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=1, frameon=False)
    axs[0].set_yticks(y, names)
    st.save_fig('aits_ch13_lb_claims')


def main(which):
    st.apply()
    N = json.load(open(OUT)) if os.path.exists(OUT) else {}
    fev = load_fev()
    gift, ncfg = load_gift()
    boom = load_boom()
    N['data'] = {'fev_models': int(fev.key.nunique()), 'fev_tasks': int(fev.task_name.nunique()),
                 'gift_models': int(len(gift)), 'gift_configs': int(ncfg), 'boom_models': int(len(boom)),
                 'saved': '11 December 2026'}
    if 'agree' in which:
        comp_agree(N, fev, gift)
    if 'bump' in which:
        comp_bump(N, fev, gift, boom)
    if 'boot' in which:
        comp_boot(N, fev)
    if 'leak' in which:
        comp_leak(N, fev, gift)
    if 'types' in which:
        comp_types(N, gift)
    if 'agg' in which:
        comp_agg(N, fev)
    if 'gap' in which:
        comp_gap(N, fev)
    if 'claims' in which:
        comp_claims(N, fev, gift)
    json.dump(N, open(OUT, 'w'), indent=1, default=str)
    print(json.dumps(N, indent=1, default=str)[:6000])


if __name__ == '__main__':
    main(sys.argv[1:] or ['agree', 'bump', 'boot', 'leak', 'types', 'agg', 'gap', 'claims'])
