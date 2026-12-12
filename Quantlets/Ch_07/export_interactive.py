"""
export_interactive.py -- data of the interactive page of Chapter 7 (AITS): interactive/ch7_data.js
==================================================================================================
Calls the chapter's own functions (generate_all_charts.py) and reads the cached outputs of the networks (nothing is
trained here). Exported:
  * m4    -- the 414 hourly series of M4: the last 168 training hours, the 48 test hours, the MASE scale, the forecasts
             of the 36 N-BEATS networks and of the six benchmarks, the stack outputs of N-BEATS-I (median over the 18
             interpretable networks) and the partial forecasts of N-BEATS-G for the four example series of ch7_nets.py.
             The large arrays are stored as base64 Int16 with a range per series (decoded in interactive/ch7.js);
  * ett   -- ETTm2: daily means of the seven channels, the standardised oil temperature of the test part (pooling and
             interpolation are computed in the browser), the results of every configuration draw of N-HiTS and every
             seed of N-BEATS, and the example forecasts and stack outputs at the four horizons;
  * tide  -- TiDE on ETTm2 and ETTh1 (only if the eight caches ch7_ett_{ETTm2,ETTh1}_tide_{96,192,336,720} exist);
  * load  -- N-BEATS-I, N-HiTS and TiDE on the Romanian load (only if the caches ch7_load_{nbeats_i,nhits,tide} exist).
A part whose caches are missing is left out; the page then has no block for it. Rerun this script when they appear.
Run:  python3 Quantlets/Ch_07/export_interactive.py
"""

import base64
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_all_charts as g                       # noqa: E402

OUT = os.path.join(HERE, '..', '..', 'interactive', 'ch7_data.js')
NUM = json.load(open(os.path.join(HERE, 'ch7_numbers.json')))
TAIL = 7 * 24                                          # training hours shown before the M4 forecasts
LOAD_WEEKS = ['2026-10-05', '2026-01-12', '2026-04-06', '2026-07-13']   # Mondays; the week of the slide first


def r(x, d):
    return np.round(np.asarray(x, float), d).tolist()


def b64(a):
    return base64.b64encode(np.ascontiguousarray(a, dtype='<i2').tobytes()).decode('ascii')


def q16(A, lo, hi):
    """Int16 codes of A (rows: series, last axis: values) given the range [lo, hi] of each row."""
    span = np.where(hi > lo, hi - lo, 1.0)
    shp = lo.shape + (1,) * (A.ndim - lo.ndim)
    z = (A - lo.reshape(shp)) / span.reshape(shp)
    return np.round(z * 65534 - 32767).astype(np.int16)


# =============================================================================
# M4 HOURLY
# =============================================================================
def export_m4():
    keys = g.m4_member_keys()
    ids, series, test = g.m4_data()
    Z = {kk: g.cache(f'ch7_m4_{kk[0]}_{kk[1]}_{kk[2]}') for kk in keys}
    F = np.stack([Z[kk]['F'].astype(float) for kk in keys])                     # (36, n, H)
    B = g.m4_benchmarks()
    bn = list(B)
    Bf = np.stack([B[k] for k in bn])                                            # (6, n, H)
    tail = np.stack([s[-TAIL:] for s in series])                                 # (n, 168)
    sc = np.array([np.mean(np.abs(s[g.M4_M:] - s[:-g.M4_M])) for s in series])
    allv = np.concatenate([F.transpose(1, 0, 2).reshape(len(ids), -1), Bf.transpose(1, 0, 2).reshape(len(ids), -1),
                           test, tail], 1)
    lo, hi = allv.min(1), allv.max(1)
    # stack outputs of N-BEATS-I: median over the 18 interpretable networks (level, trend, seasonality)
    PI = np.median(np.stack([Z[k]['parts'] for k in keys if k[0] == 'I']), 0).astype(float)       # (n, 3, H)
    plo, phi = PI.min(2), PI.max(2)                                                                 # (n, 3)
    # partial forecasts of N-BEATS-G for the example series (median over the 18 generic networks)
    PG = np.median(np.stack([Z[k]['parts_ex'] for k in keys if k[0] == 'G']), 0)                  # (4, 31, H)
    ex_ids = ['H344', 'H1', 'H100', 'H200']                                        # M4_EXAMPLES of ch7_nets.py
    return {'ids': ids, 'len': [int(len(s)) for s in series], 'H': g.M4_H, 'tail': TAIL,
            'keys': ['_'.join(map(str, k)) for k in keys], 'bench': bn,
            'sc': [float(f'{v:.6g}') for v in sc], 'lo': [float(f'{v:.9g}') for v in lo], 'hi': [float(f'{v:.9g}') for v in hi],
            'F': b64(q16(F.transpose(1, 0, 2), lo, hi).transpose(1, 0, 2)),
            'B': b64(q16(Bf.transpose(1, 0, 2), lo, hi).transpose(1, 0, 2)),
            'test': b64(q16(test, lo, hi)), 'past': b64(q16(tail, lo, hi)),
            'parts': b64(q16(PI, plo, phi)), 'plo': r(plo, 5), 'phi': r(phi, 5),
            'ex_ids': ex_ids, 'ex_parts': [r(p, 3) for p in PG],
            'naive2': list(g.NAIVE2), 'smyl': g.M4_PUB['Smyl (ES-RNN), M4 winner'][2],
            'mults': g.M4_MULTS, 'losses': g.M4_LOSSES,
            'size_curve': NUM['m4']['size_curve'], 'npar': NUM['m4']['npar']}


# =============================================================================
# ETTm2: DATA, POOLING, N-HiTS AND N-BEATS
# =============================================================================
def export_ett():
    D = g.ett_split('ETTm2', g.SPLITS['nhits']['ETTm2'])
    df, Y, cols = D['df'].iloc[:D['N']], D['Y'][:, :D['N']], D['cols']      # the first 20 months: rows of the protocol
    n_tr, n_va = D['n_tr'], D['n_va']
    w = 96
    nd = Y.shape[1] // w
    daily = Y[:, :nd * w].reshape(len(cols), nd, w).mean(2)
    parts = [(0, n_tr), (n_tr, n_tr + n_va), (n_tr + n_va, Y.shape[1])]
    stats = {c: {'min': float(Y[i].min()), 'max': float(Y[i].max()),
                 'mean': [float(Y[i, a:b].mean()) for a, b in parts]} for i, c in enumerate(cols)}
    io = cols.index('OT')
    z = (Y[io] - D['mu'][io]) / D['sd'][io]
    L = 480
    p0 = n_tr + n_va - L
    out = {'cols': cols, 'first': str(df['date'].iloc[0].date()), 'daily': {c: r(daily[i], 3) for i, c in enumerate(cols)},
           'n': int(Y.shape[1]), 'n_tr': n_tr, 'n_va': n_va, 'n_te': D['n_te'],
           'end_train': str(df['date'].iloc[n_tr].date()), 'end_val': str(df['date'].iloc[n_tr + n_va].date()),
           'last': str(df['date'].iloc[-1].date()), 'stats': stats,
           'pool': {'z': r(z[p0:], 4), 'L': L, 'H': 96, 'origin': 2000,
                    'start': str(df['date'].iloc[n_tr + n_va])},
           'h': g.ETT_H, 'pub': {k: {str(h): list(v) for h, v in g.PUB[k].items()} for k in ('nhits_nhits', 'nhits_nbeats')},
           'm': {}}
    mu, sd = float(D['mu'][io]), float(D['sd'][io])
    for m in ('nhits', 'nbeats'):
        for h in g.ETT_H:
            c = g.cache(f'ch7_ett_ETTm2_{m}_{h}')
            s0 = int(c['ex_start'])
            seeds, secs = [], []
            for i in range(len(c['trials_val'])):
                p = os.path.join(g.CACHE, 'ett', f'ETTm2_{m}_{h}_t{i:02d}.npz')
                if os.path.exists(p):
                    t = np.load(p)
                    seeds.append(int(t['seed']))
                    secs.append(round(float(t['secs']), 2))
            out['m'][f'{m}_{h}'] = {
                'mse': float(c['test_mse']), 'mae': float(c['test_mae']), 'val_mae': float(c['val_mae']),
                'npar': int(c['npar']), 'secs': float(c['secs']), 'best': int(c['best']),
                'kernels': c['kernels'].tolist(), 'ratios': c['ratios'].tolist(), 'seed': int(c['seed']),
                'tv': r(c['trials_val'], 6), 'tmse': r(c['trials_test_mse'], 6), 'tmae': r(c['trials_test_mae'], 6),
                'tk': c['trials_kernels'].tolist(), 'tr': c['trials_ratios'].tolist(), 'tseed': seeds, 'tsecs': secs,
                'start': str(df['date'].iloc[s0]),
                'obs': r(Y[io, s0 - 2 * h:s0 + h], 3), 'ex': r(mu + sd * c['ex'], 3),
                'parts': [r(sd * p, 4) for p in c['parts']]}
    out['mu'], out['sd'] = mu, sd
    return out


# =============================================================================
# TiDE (optional)
# =============================================================================
def export_tide():
    names = [f'ch7_ett_{d}_tide_{h}' for d in ('ETTm2', 'ETTh1') for h in g.ETT_H]
    if not g.have(*names):
        return None
    out = {'h': g.ETT_H, 'm': {}, 'L': g.TIDE_L,
           'pub': {k: {str(h): list(v) for h, v in g.PUB[k].items()}
                   for k in ('tide_tide_ETTh1', 'tide_nhits_ETTh1', 'tide_tide_ETTm2', 'tide_nhits_ETTm2')}}
    for d in ('ETTm2', 'ETTh1'):
        for h in g.ETT_H:
            c = g.cache(f'ch7_ett_{d}_tide_{h}')
            out['m'][f'{d}_{h}'] = {'mse': r(np.atleast_1d(c['test_mse']), 6), 'mae': r(np.atleast_1d(c['test_mae']), 6),
                                    'epochs': r(np.atleast_1d(c['epochs']), 0), 'secs': r(np.atleast_1d(c['secs']), 2),
                                    'npar': int(c['npar'])}
    D = g.ett_split('ETTm2', g.SPLITS['tide']['ETTm2'])
    io = D['cols'].index('OT')
    c = g.cache('ch7_ett_ETTm2_tide_720')
    s0, h, L = int(c['ex_start']), 720, g.TIDE_L
    ex = np.atleast_2d(c['ex'])
    out['example'] = {'start': str(D['df']['date'].iloc[s0]), 'h': h,
                      'obs': r(D['Y'][io, s0 - L:s0 + h], 3),
                      'ex': [r(D['mu'][io] + D['sd'][io] * e, 3) for e in ex]}
    out['nhits_ours'] = {str(h): float(g.cache(f'ch7_ett_ETTm2_nhits_{h}')['test_mse'])
                         for h in g.ETT_H if g.have(f'ch7_ett_ETTm2_nhits_{h}')}
    return out


# =============================================================================
# THE ROMANIAN LOAD (optional)
# =============================================================================
def export_load():
    if not g.have(*[f'ch7_load_{m}' for m in g.LOAD_MODELS]):
        return None
    g6 = g.g6_module()
    df, y, org, org_all, Y, F, P = g6.load_forecasts()
    for m in g.LOAD_MODELS:
        c = g.cache(f'ch7_load_{m}')
        F[m] = c['F']
    order = ['snaive', 'lgb', 'rnn', 'tcn', 'deepar'] + g.LOAD_MODELS
    days = pd.DatetimeIndex([df.index[t + 1] for t in org]).normalize()
    month = days.strftime('%Y-%m')
    months = sorted(set(month))
    MW = 1000.0
    M = {}
    for k in order:
        e = (Y - F[k]) * MW
        M[k] = {'ae': [round(float(np.abs(e[month == m]).sum()), 1) for m in months],
                'se': [float(round((e[month == m] ** 2).sum())) for m in months]}
    weeks = []
    for w in LOAD_WEEKS:
        hit = np.where(days == pd.Timestamp(w))[0]
        if len(hit) and hit[0] + 7 <= len(days):
            j0 = int(hit[0])
            weeks.append({'first': w, 'y': r(Y[j0:j0 + 7].ravel() * MW, 0),
                          'f': {k: r(F[k][j0:j0 + 7].ravel() * MW, 0) for k in ['lgb'] + g.LOAD_MODELS}})
    if not weeks:                                         # the middle week of the forecast days (as in fig_load)
        j0 = len(days) // 2
        weeks.append({'first': str(days[j0].date()), 'y': r(Y[j0:j0 + 7].ravel() * MW, 0),
                      'f': {k: r(F[k][j0:j0 + 7].ravel() * MW, 0) for k in ['lgb'] + g.LOAD_MODELS}})
    PI = g.cache('ch7_load_nbeats_i')['parts'][:, :, 12:36] * MW            # (days, 3, 24) MW: level, trend, season
    return {'order': order, 'names': {k: g.NAMES[k] for k in order}, 'months': months,
            'ndays': [int((month == m).sum()) for m in months], 'm': M, 'weeks': weeks,
            'days': [str(d.date()) for d in days],
            'trend': [r(p, 1) for p in PI[:, 1]], 'season': [r(p, 1) for p in PI[:, 2]]}


if __name__ == '__main__':
    D = {'m4': export_m4(), 'ett': export_ett()}
    for k, f in (('tide', export_tide), ('load', export_load)):
        v = f()
        if v is not None:
            D[k] = v
        else:
            print(f'{k}: caches missing, left out')
    s = json.dumps(D, separators=(',', ':'))
    with open(OUT, 'w') as fh:
        fh.write('// Data of the interactive page of Chapter 7, written by Quantlets/Ch_07/export_interactive.py\n')
        fh.write('window.CH7_DATA = ' + s + ';\n')
    print('wrote', OUT, f'{len(s) / 1e6:.2f} MB')
