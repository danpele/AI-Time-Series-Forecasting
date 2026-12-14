"""
export_interactive.py -- data of the interactive page of Chapter 12 (AITS): interactive/ch12_data.js
====================================================================================================
Calls the chapter's own functions (generate_all_charts.py: lt_forecasts, ctx_forecasts, score, scales, the names and
the One Fits All protocol) and reads the cached results (nothing is forecast or trained here). Exported, one part per
group of blocks:
  * lt     -- LLMTime (Qwen3 base, three sizes), Chronos-2, the statistical benchmarks on the seven series of Chapter 10:
              per-origin MASE (Diebold-Mariano tests and the scores of any subset of series are computed in the browser),
              WQL per series, seconds per forecast, NLL per value;
  * ex     -- Romanian load: the 72 hours before each of the 73 origins, the realised day, the 10%, 50% and 90% quantiles
              and five of the 20 sample paths of each LLMTime size, the median of Chronos-2 with the same history;
  * ofa    -- One Fits All and its three ablations on ETTh1: test MSE and MAE per seed, parameters, seconds per epoch,
              with DLinear and PatchTST of Chapters 8-9 (only the runs whose caches exist; empty while training runs);
  * ctx    -- the 111 target days of the calendar-text study: group, calendar text, the per-day absolute error and
              scale of every forecaster, the 48 hours before each day, the realised day and the medians;
  * plan   -- the planner's non-working flag for every day, with and without reasoning, seconds and tokens per decision;
  * agent  -- test and validation MASE of the four candidates per series, the agent's choices, backtests, seconds and
              tokens, with and without reasoning.
Rerun this script when caches appear (for instance the One Fits All runs), then latex/build_interactive_ch12.py.
Run:  python3 Quantlets/Ch_12/export_interactive.py
"""

import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_all_charts as g                       # noqa: E402

OUT = os.path.join(HERE, '..', '..', 'interactive', 'ch12_data.js')
SER = list(g.SERIES)
LT_MODELS = g.STATS + ['chronos2', 'c2', 'q17', 'q4', 'q8']


def r(x, d):
    """Rounded nested list (NaN written as null by the caller)."""
    return np.round(np.asarray(x, float), d).tolist()


def export_lt():
    mo, wq, secs, nll, lags, n_or = {}, {}, {}, {}, {}, {}
    for s in SER:
        y, pos, Y, sc, F, extra = g.lt_forecasts(s)
        R = {k: g.score(Y, Q, sc) for k, Q in F.items()}
        mo[s] = {k: r(R[k]['mase_o'], 6) for k in LT_MODELS if k in R}
        wq[s] = {k: round(R[k]['wql'], 6) for k in LT_MODELS if k in R}
        secs[s] = {k: round(extra[k]['secs'], 6) for k in LT_MODELS if k in extra}
        nll[s] = {k: round(extra[k]['nll'], 6) for k in g.LLM if k in extra}
        lags[s] = g.overlap_lags(s)
        n_or[s] = int(len(pos))
    models = [k for k in LT_MODELS if all(k in mo[s] for s in SER)]
    return {'series': SER, 'short': g.SHORT, 'models': models, 'names': g.NAME, 'mo': mo, 'wql': wq, 'secs': secs,
            'nll': nll, 'lag': lags, 'n_orig': n_or, 'size': {k: v[1] for k, v in g.LLM.items()},
            'llm': {k: v[0] for k, v in g.LLM.items()}}


def export_ex():
    s = 'ro_load'
    y, pos, Y, sc, F, _ = g.lt_forecasts(s)
    R = g.score(Y, F['q8'], sc)
    i0 = int(np.argmin(np.abs(R['mase_o'] - np.median(R['mase_o']))))           # the origin of the slide chart
    hist = np.stack([y.values[p - 72:p] for p in pos])
    out = {'t': [str(y.index[p])[:19] for p in pos], 'hist': r(hist, 1), 'Y': r(Y, 1), 'c2': r(F['c2'][..., 4], 1),
           'sc': r(sc, 4), 'i0': i0, 'm': {}}
    for k in g.LLM:
        if g.have(f'lt_{k}_{s}'):
            z = g.cache(f'lt_{k}_{s}')
            out['m'][k] = {'q': [r(F[k][..., j], 1) for j in (0, 4, 8)], 'S': r(z['S'][:, :5, :], 1),
                           'n_ctx': z['n_ctx'].astype(int).tolist(), 'n_tok': z['n_tok'].astype(int).tolist(),
                           'n_samp': int(z['S'].shape[1])}
    return out


def export_ofa():
    R = {}
    for m in g.OFA_M:
        for H in g.OFA_H:
            fs = sorted(glob.glob(os.path.join(g.CACHE, f'ofa_{m}_{H}_*.npz')))
            if not fs:
                continue
            zs = [dict(np.load(f)) for f in fs]
            R[f'{m}_{H}'] = {'mse': [float(z['test_mse']) for z in zs], 'mae': [float(z['test_mae']) for z in zs],
                             'seed': [os.path.basename(f)[:-4].split('_')[-1] for f in fs],
                             'n_params': int(zs[0]['n_params']), 'n_train': int(zs[0]['n_train']),
                             'secs_epoch': [float(z['secs_epoch']) for z in zs], 'epochs': [float(z['epochs']) for z in zs]}
    c9 = json.load(open(os.path.join(HERE, '..', 'Ch_09', 'ch9_numbers.json')))['compare']
    ref = {k: {met: {str(H): c9[met][f'{k}_ETTh1'][str(H)] for H in g.OFA_H} for met in ('mse', 'mae') if met in c9}
           for k, _ in g.REF9}
    return {'R': R, 'methods': g.OFA_M, 'names': g.OFA_NAME, 'H': g.OFA_H, 'ref': ref, 'ref_names': dict(g.REF9),
            'pub': g.PUB_TAN}


def export_ctx():
    y, T, pos, Y, sc, F = g.ctx_forecasts()
    ks = [k for k in ['snaive', 'U2', 'U8', 'F2', 'F8', 'P8', 'R8', 'C3U', 'C3T', 'notext', 'text'] if k in F]
    ae = {k: r(np.abs(Y - F[k][..., 4]).mean(1), 3) for k in ks}
    hist = np.stack([y.values[p - 48:p] for p in pos])
    return {'models': ks, 'names': {k: g.CTX_NAME[k] for k in ks}, 'groups': g.GROUPS,
            'date': [str(d)[:10] for d in T['date']], 'group': T['group'].tolist(), 'text': T['text'].tolist(),
            'ae': ae, 'sc': r(sc, 4), 'hist': r(hist, 1), 'Y': r(Y, 1), 'med': {k: r(F[k][..., 4], 1) for k in ks},
            't': [str(y.index[p])[:19] for p in pos]}


def export_plan():
    out = {}
    for mode in ('nothink', 'think'):
        if g.have(f'plan_{mode}'):
            z = g.cache(f'plan_{mode}')
            out[mode] = {'flag': z['flag'].astype(int).tolist(), 'secs': r(z['secs'], 3), 'ntok': z['ntok'].astype(int).tolist()}
    return out or None


def export_agent():
    out = {'series': SER, 'models': g.AG_M, 'names': g.AG_NAME, 'test': {}, 'val': {}, 'runs': {}}
    for s in SER:
        y, pos, Y, sc, F, _ = g.lt_forecasts(s)
        out['test'][s] = {k: round(g.score(Y, F[k], sc)['mase'], 6) for k in g.AG_M}
        v = g.cache(f'val_{s}')
        out['val'][s] = {k: round(float(np.mean(v[k])), 6) for k in g.AG_M}
    for mode in ('nothink', 'think'):
        if not g.have(f'agent_{mode}'):
            continue
        z = g.cache(f'agent_{mode}')
        M = {}
        for s in SER:
            bt = []
            for m in json.loads(str(z[f'trace_{s}'])):
                if m.get('role') == 'tool':
                    try:
                        c = json.loads(m['content'])
                    except (ValueError, TypeError):
                        continue
                    if isinstance(c, dict) and 'mase' in c and 'model' in c:
                        bt.append([g.AG_TOOL.get(c['model'], c['model']), c['mase']])
            M[s] = {'choice': g.AG_TOOL.get(str(z[f'choice_{s}'])), 'nbt': int(z[f'nbt_{s}']),
                    'secs': round(float(z[f'secs_{s}']), 2), 'ntok': int(z[f'ntok_{s}']), 'bt': bt}
        out['runs'][mode] = M
    return out


if __name__ == '__main__':
    D = {}
    for k, f in (('lt', export_lt), ('ex', export_ex), ('ofa', export_ofa), ('ctx', export_ctx), ('plan', export_plan),
                 ('agent', export_agent)):
        v = f()
        if v is not None:
            D[k] = v
        else:
            print(f'{k}: caches missing, left out')
    print('ofa runs in the cache:', len(D['ofa']['R']))
    s = json.dumps(D, separators=(',', ':'), default=float).replace('NaN', 'null')
    with open(OUT, 'w') as fh:
        fh.write('// Data of the interactive page of Chapter 12, written by Quantlets/Ch_12/export_interactive.py\n')
        fh.write('window.CH12_DATA = ' + s + ';\n')
    print('wrote', OUT, f'{len(s) / 1e6:.2f} MB')
