"""
export_interactive.py -- data of the interactive page of Chapter 13 (AITS): interactive/ch13_data.js
====================================================================================================
Calls the chapter's own functions (leaderboards.py: load_fev, load_gift, load_boom, fev_ratios, nice, the name tables;
ch13_compare.py: load_all, per_origin, overlap_lags, the model table; fm_core.mcs) and reads the saved results (nothing
is forecast here). Exported, one part per group of blocks:
  * fev    -- fev-bench, 70 entries x 100 tasks: error / error of the seasonal naive for SQL and MASE (not clipped,
              null where the entry has no result; the page applies the fev-bench rule: missing = 1, clip to
              [0.01, 100]), display names, pretrained zero-shot flag, the tasks each entry declares as seen in training;
  * gift   -- GIFT-Eval, 196 entries: geometric means of CRPS and MASE relative to the seasonal naive, model type,
              declared test-data leakage;
  * boom   -- BOOM leaderboard rows (relative CRPS and MASE) of the models also on fev-bench and GIFT-Eval;
  * rep    -- the re-computed and published scores of the Chronos-Bolt row on the eight tasks of reproduce.py;
  * cmp    -- the fifteen forecasters of Chapters 10-12 on the seven series: per-origin MASE and SQL (tests and
              aggregates are computed in the browser), seconds per forecast, coverage of each quantile level, MCS
              p-values (fm_core.mcs, the settings of ch13_compare.py), and the run-to-run variation of LLMTime for runs
              of 1 to 10 sampled paths (500 random splits of the 20 saved paths; 10 paths: the draws of the slide).
Run:  python3 Quantlets/Ch_13/export_interactive.py
"""

import json
import os
import re
import sys

import numpy as np
import pandas as pd
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import leaderboards as lb                              # noqa: E402
import ch13_compare as cc                              # noqa: E402
from fm_core import mcs                                # noqa: E402

OUT = os.path.join(HERE, '..', '..', 'interactive', 'ch13_data.js')
FM = 'Chronos|TimesFM|TiRex|Toto|Moirai|Sundial|Timestral|t0|TabPFN|TimeH2O|PDM|Simons|Zitra|ChakraTS|iAmTime'


def sig(x, d=6):
    """Value with d significant digits (None for NaN)."""
    x = float(x)
    return None if not np.isfinite(x) else float(f'{x:.{d}g}')


def export_fev():
    fev = lb.load_fev()
    meta = yaml.safe_load(open(os.path.join(lb.BENCH, 'fev_bench', '_models.yaml')))
    base = fev[fev.key == 'seasonal_naive'].set_index('task_name')
    tasks = list(base.index)
    keys = sorted(fev.key.unique())
    R = {}
    for met in ('SQL', 'MASE'):
        m = fev.pivot_table(index='task_name', columns='key', values=met, aggfunc='first').reindex(tasks)
        m = m.div(base[met], axis=0)
        R[met.lower()] = {k: [sig(v) for v in m[k].values] for k in keys}
    full = fev.groupby('key').task_name.nunique()
    share = fev.groupby('key').trained_on_this_dataset.mean().fillna(0)
    seen = fev.pivot_table(index='task_name', columns='key', values='trained_on_this_dataset', aggfunc='first').reindex(tasks)
    seen_idx = {k: [int(i) for i in np.flatnonzero(seen[k].astype('boolean').fillna(False).astype(bool).values)]
                for k in share.index if share[k] > 0}
    zs = [k for k in keys if (meta.get(k) or {}).get('model_type') == 'pretrained' and (meta.get(k) or {}).get('zero_shot')]
    return {'tasks': tasks, 'keys': keys, 'names': {k: lb.nice(k) for k in keys}, 'full': [k for k in keys if full[k] == len(tasks)],
            'zs': zs, 'share': {k: round(float(share[k]), 4) for k in seen_idx}, 'seen': seen_idx, 'r': R}, fev


def export_gift():
    gift, ncfg = lb.load_gift()
    return {'keys': list(gift.index), 'crps': [sig(v) for v in gift.CRPS], 'mase': [sig(v) for v in gift.MASE],
            'type': list(gift.type), 'leak': [str(v) for v in gift.leak], 'n_cfg': int(ncfg)}, gift


def export_same(fev, gift):
    boom = lb.load_boom()
    keys = set(fev.key)
    same = {n: v for n, v in lb.SAME.items() if v[0] in keys and v[1] in gift.index}
    agree = [n for n in same if n != 'AutoETS']                     # as comp_agree
    bump = [n for n, v in same.items() if v[2] and v[2] in boom.index]
    return {'same': same, 'agree': agree, 'fm': [n for n in agree if re.search(FM, n)], 'bump': bump,
            'boom': {n: {'crps': float(boom.loc[same[n][2], 'CRPS']), 'mase': float(boom.loc[same[n][2], 'MASE'])} for n in bump},
            'claims': lb.CLAIMS}


def export_rep():
    R = json.load(open(os.path.join(HERE, 'reproduce_numbers.json')))
    import reproduce as rp
    T = R['tasks']
    keep = ('sql_rep', 'sql_pub', 'mase_rep', 'mase_pub', 'sn_mase_rep', 'sn_mase_pub', 'sn_sql_pub', 'secs_rep', 'secs_pub', 'n_fc')
    return {'tasks': list(T), 'short': rp.SHORT, 'v': {t: {k: T[t][k] for k in keep} for t in T}}


def export_cmp():
    D = cc.load_all()
    keys = list(cc.MODELS)
    po = {met: {} for met in ('mase', 'sql')}
    cov, ncov, secs = {}, {}, {}
    pm = {'sql': {}, 'mase': {}}
    for s in cc.SER:
        R = {k: cc.per_origin(D[s]['Y'], D[s]['F'][k], D[s]['sc']) for k in keys}
        for j, met in enumerate(('mase', 'sql')):
            po[met][s] = {k: [sig(v) for v in R[k][j]] for k in keys}
            L = pd.DataFrame({k: R[k][j] for k in keys})
            r = mcs(L, alpha=0.10, B=cc.NBOOT, block=max(2, cc.overlap_lags(s) + 1), seed=cc.SEED)
            pm[met][s] = {k: round(float(r['p'][k]), 4) for k in keys}
        cov[s] = {k: [round(float((D[s]['Y'] <= D[s]['F'][k][..., j]).mean()), 5) for j in range(9)] for k in keys}
        ncov[s] = int(D[s]['Y'].size)
        secs[s] = {k: sig(D[s]['secs'][k], 5) for k in keys}
    # run-to-run variation of LLMTime: two runs of k paths from the 20 saved paths, without overlap.
    # k = 10 repeats the draws of ch13_compare.comp_runs (same generator, same order); the other k have their own seeds.
    NS = 500
    runs = {}
    for k in (10, 1, 2, 3, 4, 5, 6, 8):
        rng = np.random.default_rng(cc.SEED if k == 10 else cc.SEED + k)
        runs[k] = {}
        for s in cc.SER:
            Y, sc, S = D[s]['Y'], D[s]['sc'], D[s]['S']
            full = float((np.abs(Y - np.median(S, axis=1)).mean(axis=1) / sc).mean())
            ref = float(np.mean(po['mase'][s]['chronos2']))
            vals, flips = [], 0
            for _ in range(NS):
                p = rng.permutation(S.shape[1])
                a = (np.abs(Y - np.median(S[:, p[:k]], axis=1)).mean(axis=1) / sc).mean()
                b = (np.abs(Y - np.median(S[:, p[k:2 * k]], axis=1)).mean(axis=1) / sc).mean()
                vals += [a, b]
                flips += (a < ref) != (b < ref)
            runs[k][s] = {'full': round(full, 4), 'p05': round(float(np.percentile(vals, 5)), 4),
                          'p95': round(float(np.percentile(vals, 95)), 4), 'flip': round(flips / NS, 3)}
    return {'series': cc.SER, 'short': cc.SHORT, 'models': keys, 'names': {k: v[0] for k, v in cc.MODELS.items()},
            'shortm': cc.SHORTM, 'group': {k: v[1] for k, v in cc.MODELS.items()}, 'glab': cc.GLAB,
            'claimants': cc.CLAIMANTS, 'lags': {s: cc.overlap_lags(s) for s in cc.SER}, 'po': po, 'secs': secs,
            'cov': cov, 'ncov': ncov, 'mcs': pm, 'runs': {str(k): v for k, v in sorted(runs.items())}, 'n_splits': NS}


def main():
    F, fev = export_fev()
    G, gift = export_gift()
    out = {'fev': F, 'gift': G, 'lb': export_same(fev, gift), 'rep': export_rep(), 'cmp': export_cmp()}
    s = json.dumps(out, separators=(',', ':'), allow_nan=False)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('// Data of the Chapter 13 interactive page, written by Quantlets/Ch_13/export_interactive.py.\n'
                'window.CH13_DATA = ' + s + ';\n')
    print(f'wrote {os.path.relpath(OUT)} ({len(s) / 1e3:.0f} kB)')


if __name__ == '__main__':
    main()
