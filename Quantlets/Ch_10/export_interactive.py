"""
export_interactive.py -- data of the interactive page of Chapter 10 (AITS): interactive/ch10_data.js
====================================================================================================
Calls the chapter's own functions (generate_all_charts.py, ch10_fm.py) and reads the cached zero-shot forecasts
(nothing is forecast here). Exported, one part per group of blocks:
  * sc     -- the seven series: MASE, WQL and coverage of every model, scores relative to the seasonal naive forecast,
              Diebold-Mariano tests against the best benchmark, the declared pretraining overlap (ch10_numbers.json);
  * tok    -- four weeks of Romanian hourly load before 12 November 2026 (tokens computed in the browser);
  * ks     -- the four KernelSynth series of the slide and their kernel compositions;
  * mix    -- the three mean-scaled windows of TSMixup and the Dirichlet weights of the slide;
  * pg     -- the playground forecast: context, actual load and nine quantiles of Chronos-Bolt tiny;
  * ser    -- the seven series (daily means for the hourly ones) and their evaluation periods;
  * fan    -- the Romanian load around the 73 origins, the 10%, 50% and 90% quantiles of the three pretrained models
              and the AutoETS median at every origin;
  * ctx    -- MASE of the three pretrained models for every context length and series, and the seasonal naive MASE;
  * b2     -- Chronos Benchmark II: our scores and the published ones (only once the b2 caches exist);
  * ett    -- ETT: zero-shot scores, trained reference rows, Diebold-Mariano tests (only once the ett caches exist).
Rerun this script when caches appear.
Run:  python3 Quantlets/Ch_10/export_interactive.py
"""

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_all_charts as g                       # noqa: E402

OUT = os.path.join(HERE, '..', '..', 'interactive', 'ch10_data.js')
N = json.load(open(g.NUMBERS))
SER = list(g.SERIES)


def r(x, d):
    return np.round(np.asarray(x, float), d).tolist()


def export_sc():
    S = N['scores']
    R = {s: {k: {m: round(v[m], 5) for m in ('mase', 'wql', 'cov80')} for k, v in S['R'][s].items()} for s in SER}
    rel = {k: {s: {m: round(v[m], 5) for m in ('mase', 'wql')} for s, v in d.items()} for k, d in S['rel'].items()}
    dm = {s: {'best': d['best'], **{k: {'t': round(d[k]['hln'], 3), 'p': d[k]['p'], 'd': d[k]['dbar']} for k in g.FMS}}
          for s, d in S['dm'].items()}
    return {'series': SER, 'short': {s: g.SHORT[s] for s in SER}, 'names': g.NAMES, 'R': R, 'rel': rel, 'dm': dm,
            'leak': S['leak'], 'params': g.PARAMS, 'n_orig': {s: N['series'][s]['n_orig'] for s in SER}}


def export_tok():
    y = g.load_series('ro_load')
    x = y.loc['2026-10-15':'2026-11-11 23:00'].values
    return {'x': r(x, 2), 'start': '2026-10-15'}


def export_ks():
    out = {'x': [], 'j': [], 'labels': N['synth']['labels']}
    for i in range(4):
        x, lab, j = g.kernelsynth(seed=g.SEED + i)
        out['x'].append(r(x, 4))
        out['j'].append(j)
    return out


def export_mix():
    rng = np.random.default_rng(g.SEED)                     # the draws of fig_synth, in the same order
    parts = []
    for s in ('ro_load', 'jena_temp', 'de_price'):
        y = g.load_series(s).values
        a = rng.integers(0, len(y) - 512)
        w = y[a:a + 512]
        parts.append(r(w / np.mean(np.abs(w)), 4))
    lam = rng.dirichlet([1.5] * 3)
    return {'parts': parts, 'names': [g.SHORT[s] for s in ('ro_load', 'jena_temp', 'de_price')], 'lam': lam.tolist()}


def export_pg():
    P = json.load(open(os.path.join(HERE, 'playground_numbers.json')))
    y = g.load_series('ro_load')
    t0 = np.datetime64(P['day'])
    ctx = y[(y.index >= t0 - np.timedelta64(28, 'D')) & (y.index < t0)]
    return {'day': P['day'], 'hist': r(ctx.values[-72:], 2), 'h0': str(ctx.index[-72]), 'actual': P['actual'],
            'q': [P['quantiles'][f'{t:.1f}'] for t in g.TAUS], 'snaive': r(ctx.values[-168:][:24], 2),
            'scale': float(np.mean(np.abs(ctx.values[168:] - ctx.values[:-168])))}


def export_ser():
    out = {}
    for s in SER:
        y = g.load_series(s)
        pos = g.origins(s, y)
        H = g.SERIES[s][3]
        a, b = y.index[pos[0]], y.index[pos[-1] + H - 1]
        span = {'hourly': 150, 'daily': 900, 'monthly': 365 * 20}[g.SERIES[s][2]]
        lo = max(y.index[0], a - np.timedelta64(span, 'D'))
        w = y[(y.index >= lo) & (y.index <= b)]
        if g.SERIES[s][2] == 'hourly':
            w = w.resample('D').mean()
        out[s] = {'t0': str(w.index[0])[:10], 'freq': 'M' if g.SERIES[s][2] == 'monthly' else 'D', 'y': r(w.values, 3),
                  'a': str(a)[:10], 'b': str(b)[:10], 'unit': g.SERIES[s][1], 'name': g.SERIES[s][0],
                  'n': int(len(y)), 'H': H, 'n_orig': int(len(pos))}
    return out


def export_fan():
    y, pos, Y, sc, F = g.series_forecasts('ro_load')
    lo = int(pos[0]) - 72
    return {'t0': str(y.index[lo]), 'y': r(y.values[lo:int(pos[-1]) + 24], 1), 'pos': [int(p) - lo for p in pos],
            'q': {k: [r(F[k][:, :, i], 1) for i in (0, 4, 8)] for k in g.FMS}, 'ets': r(F['ets'][:, :, 4], 1),
            'scale': r(sc, 3)}


def export_ctx():
    out = {'L': g.CTX_L, 'mase': {}, 'snaive': {}}
    for s in SER:
        y, pos, Y, sc, F = g.series_forecasts(s)
        out['snaive'][s] = g.score_one(Y, F['snaive'], sc)['mase']
        for k in g.FMS:
            if not g.have(f'ctx_{k}_{s}'):
                return None
            C = g.cache(f'ctx_{k}_{s}')
            out['mase'][f'{k}_{s}'] = [round(g.score_one(Y, C[f'Q_{L}'], sc)['mase'], 5) for L in g.CTX_L]
    return out


def export_b2():
    B = N.get('bench2')
    if not B:
        return None
    return {'data': list(g.B2), 'ours': B['ours'], 'pub': B['pub'], 'n_series': B['n_series'], 'agg': B['agg'],
            'maxreldiff': B['maxreldiff']}


def export_ett():
    E = N.get('ett')
    if not E:
        return None
    return {k: E[k] for k in ('fm', 'ref', 'dm', 'olsn_sub', 'olsn_full', 'n_win', 'stride', 'pub_moirai', 'best_fm')
            if k in E}


if __name__ == '__main__':
    D = {}
    for k, f in (('sc', export_sc), ('tok', export_tok), ('ks', export_ks), ('mix', export_mix), ('pg', export_pg),
                 ('ser', export_ser), ('fan', export_fan), ('ctx', export_ctx), ('b2', export_b2), ('ett', export_ett)):
        v = f()
        if v is not None:
            D[k] = v
        else:
            print(f'{k}: caches missing, left out')
    s = json.dumps(D, separators=(',', ':'), default=float).replace('NaN', 'null')
    with open(OUT, 'w') as fh:
        fh.write('// Data of the interactive page of Chapter 10, written by Quantlets/Ch_10/export_interactive.py\n')
        fh.write('window.CH10_DATA = ' + s + ';\n')
    print('wrote', OUT, f'{len(s) / 1e6:.2f} MB')
