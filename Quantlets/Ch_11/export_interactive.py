"""
export_interactive.py -- data of the interactive page of Chapter 11 (AITS): interactive/ch11_data.js
====================================================================================================
Calls the chapter's own functions (generate_all_charts.py, tsfm_models.py, ch11_fm.covariates) and reads the cached
forecasts (nothing is forecast here). Exported, one part per group of blocks:
  * cov    -- Romanian load, 73 origins: per-origin MASE, per-origin pinball sums at the nine quantile levels and
              per-origin coverage counts of every covariate run (U, C, T, P, H), of the Chapter 10 models and the
              statistical benchmarks, and the per-origin MASE of the operator's forecast (scores, tests and ablations
              are recomputed in the browser);
  * day    -- the load around the 73 origins, the 10%, 50% and 90% quantiles of every covariate run and the operator's
              day-ahead forecast at every origin;
  * cdat   -- daily means (and hourly values) of load, temperature and day-ahead price since 1 January 2025;
  * epf    -- France and Belgium, 2016: the daily sum of absolute errors of every price model in each market (MAE and
              Diebold-Mariano tests recomputed in the browser), and the replication of LEAR on 2015-2016;
  * fev    -- fev-bench: skill score, inference time and licence flag of the pretrained models, family sizes;
  * ser    -- the seven series: relative MASE and WQL of the 2026 models (only once the ser caches exist);
  * cost   -- processor time per forecast (only once the ser caches exist);
  * ft     -- fine-tuned Chronos-2: per-origin scores (only once the ft caches exist).
Rerun this script when caches appear.
Run:  python3 Quantlets/Ch_11/export_interactive.py
"""

import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_all_charts as g                       # noqa: E402

OUT = os.path.join(HERE, '..', '..', 'interactive', 'ch11_data.js')
N = json.load(open(g.NUMBERS))
SER = list(g.SERIES)
SHORT = {'ro_load': 'Romanian load', 'de_price': 'German price', 'ett_ot': 'ETTh1 OT', 'uci_elec': 'UCI electricity',
         'jena_temp': 'Jena temperature', 'm5_foods': 'M5 FOODS_3', 'indpro': 'US industrial production'}   # Chapter 10
TAUS = np.asarray(g.TAUS)


def r(x, d):
    """Rounded nested list (NaN written as null by the caller)."""
    return np.round(np.asarray(x, float), d).tolist()


def origin_scores(Y, Q, sc):
    """Per-origin MASE (median), per-origin pinball sums at the nine levels, per-origin count of hours in the 10%-90%
    band. WQL = mean over levels of 2 * sum_o pin[o, tau] / sum_o sum_h |y|, as generate_all_charts.wql."""
    med = Q[..., 4]
    u = Y[..., None] - Q
    pin = np.maximum(TAUS * u, (TAUS - 1) * u).sum(axis=1)                  # origins x 9
    return {'m': r(np.abs(Y - med).mean(axis=1) / sc, 6), 'pin': r(pin, 3),
            'c': ((Y >= Q[..., 0]) & (Y <= Q[..., 8])).sum(axis=1).astype(int).tolist()}


def cov_runs():
    """Every covariate run in the cache: key '<model>_<variant>' -> Q (origins x 24 x 9)."""
    out = {}
    for k in g.COV:
        if k in ('tabpfn', 'tabicl'):        # run on a subset of the origins only: not in the 73-origin explorer
            continue
        for v in 'UCTPH':
            nm = f'cov_{k}_{v}'
            if g.have(nm):
                out[f'{k}_{v}'] = g.cache(nm)
    return out


def export_cov():
    y, pos, sc, Y = g.ro_frame()
    runs = cov_runs()
    C = N['cov']
    R = {k: dict(origin_scores(Y, z['Q'], sc), secs=round(float(z['secs_pred']), 2)) for k, z in runs.items()}
    S = g.cache('stat_ro_load', g.CACHE10)
    ref = {k: origin_scores(Y, S[k], sc) for k in g.STATS[:-1]}
    ref['comb'] = origin_scores(Y, np.sort((S['ets'] + S['theta'] + S['arima']) / 3, axis=-1), sc)
    for k in g.OLD:
        if g.have(f'ser_{k}_ro_load', g.CACHE10):
            ref[k] = origin_scores(Y, g.cache(f'ser_{k}_ro_load', g.CACHE10)['Q'], sc)
    T = g.tso_forecast(y, pos)
    tso = np.abs(Y - T).mean(axis=1) / sc
    models = [k for k in g.COV if f'{k}_U' in R and f'{k}_C' in R]
    return {'models': models, 'runs': R, 'ref': ref, 'tso': r(tso, 6), 'sy': r(np.abs(Y).sum(axis=1), 2),
            'names': g.NAME, 'old_best': C['old_best'], 'n_orig': int(len(pos)), 'first': C['first'], 'last': C['last'],
            'stats': g.STATS, 'old': g.OLD}


def export_day():
    y, pos, sc, Y = g.ro_frame()
    runs = cov_runs()
    T = g.tso_forecast(y, pos)
    lo = int(pos[0]) - 72
    from aits_data import ro_holidays
    hol = ro_holidays(range(2025, 2027))
    days = [y.index[p] for p in pos]
    return {'t0': str(y.index[lo]), 'y': r(y.values[lo:int(pos[-1]) + 24], 1), 'pos': [int(p) - lo for p in pos],
            'q': {k: [r(z['Q'][..., 0], 0), r(z['Q'][..., 4], 1), r(z['Q'][..., 8], 0)] for k, z in runs.items()},
            'tso': r(T, 1), 'hol': [bool(pd.Timestamp(d.date()) in hol) for d in days], 'best': N['cov']['day']['model']}


def export_cdat():
    from ch11_fm import covariates
    y, X = covariates()
    d = pd.DataFrame({'load': y, 'temp': X['temp'], 'price': X['price']}).loc['2025-01-01':]
    dd = d.resample('D').mean()
    hr = d.dropna()
    return {'d0': str(dd.index[0].date()), 'load': r(dd.load, 2), 'temp': r(dd.temp, 3), 'price': r(dd.price, 3),
            'h0': str(hr.index[0]), 'hload': r(hr.load, 1), 'hprice': r(hr.price, 2),
            'hday': [int(v) for v in (hr.index.normalize() - dd.index[0]).days]}


def export_epf():
    days, P = g.epf_prices()
    E = N['epf']
    out = {'labs': list(g.EPF_RUNS), 'e': {}, 'rep': E['replication'], 'n_test': E['n_test']}
    for lab, f in g.EPF_RUNS.items():
        z = np.load(os.path.join(g.EPF, 'forecasts', f + '.npz'), allow_pickle=True)
        dd = pd.DatetimeIndex(z['days'])
        Y = P[days.get_indexer(dd)]
        t = np.asarray(dd.year == 2016)
        e = np.abs(z['F'][t] - Y[t]).sum(axis=2)                          # days x 2 (FR, BE)
        out['e'][lab] = [r(e[:, 0], 3), r(e[:, 1], 3)]
        out['d0'] = str(dd[t][0].date())
        out['nd'] = int(t.sum())
    return out


def export_fev():
    """The rows of tsfm_models.table() used by comp_frontier (skill, time, licence flag; no parameter lookup)."""
    import yaml
    import tsfm_models as tm
    fev = tm.load_fev()
    meta = yaml.safe_load(open(os.path.join(tm.FEV, '_models.yaml')))
    sk = tm.skill(tm.fev_ratios(fev, 'SQL'))
    t = fev.groupby('key').inference_time_s.sum()
    rows, stat = [], None
    for k in sk.index:
        m = meta.get(k) or {}
        ts = t.get(k, np.nan)
        if k == 'stat_ensemble':
            stat = [round(float(ts), 2), round(float(sk[k]), 6)]
        if m.get('model_type') == 'pretrained' and np.isfinite(ts) and ts > 0:
            rows.append([tm.nice(k), round(float(sk[k]), 6), round(float(ts), 2), m.get('commercial_use') is False])
    rows.sort(key=lambda v: v[2])
    TM = json.load(open(os.path.join(HERE, 'tsfm_models_numbers.json')))
    return {'rows': rows, 'stat': stat, 'size': TM['size'], 'front': TM['frontier']['front']}


def _ser():
    R, rel, agg, secs, nfc, models = g.ser_scores()
    if not any(k in models for k in g.NEW):
        return None
    return R, rel, agg, secs, nfc, models


SER_CACHE = {}


def ser_data():
    if 'v' not in SER_CACHE:
        SER_CACHE['v'] = _ser()
    return SER_CACHE['v']


def export_ser():
    v = ser_data()
    if v is None:
        return None
    R, rel, agg, secs, nfc, models = v
    return {'series': SER, 'short': SHORT, 'models': models, 'new': [k for k in g.NEW if k in models],
            'old': [k for k in g.OLD if k in models], 'stats': [k for k in g.STATS if k in models],
            'rel': {k: {s: {m: round(rel[k][s][m], 6) for m in ('mase', 'wql')} for s in SER} for k in models},
            'params': {k: g.PARAMS[k] for k in models if k in g.PARAMS}, 'families': g.FAMILIES}


def export_cost():
    v = ser_data()
    if v is None:
        return None
    R, rel, agg, secs, nfc, models = v
    ks = [k for k in g.NEW if k in secs and k in agg]
    if not ks:
        return None
    return {'ms': {k: round(1000 * secs[k] / nfc[k], 4) for k in ks}, 'n_fc': int(nfc[ks[0]])}


def export_ft():
    y, pos, sc, Y = g.ro_frame()
    R, info = {}, {}
    for m in ('lora_U', 'lora_C', 'full_U'):
        if g.have(f'ft_{m}'):
            z = g.cache(f'ft_{m}')
            R[m] = origin_scores(Y, z['Q'], sc)
            info[m] = {'secs_fit': float(z['secs_fit']), 'n_trainable': int(z['n_trainable']),
                       'n_train_obs': int(z['n_train_obs'])}
    if not info:
        return None
    for k in ('chronos2_U', 'chronos2_C'):
        if g.have(f'cov_{k}'):
            R[f'zs_{k[-1]}'] = origin_scores(Y, g.cache(f'cov_{k}')['Q'], sc)
    R['snaive'] = origin_scores(Y, g.cache('stat_ro_load', g.CACHE10)['snaive'], sc)
    for k in ('moirai2', 'bolt_base'):
        R[k] = origin_scores(Y, g.cache(f'ser_{k}_ro_load', g.CACHE10)['Q'], sc)
    return {'runs': R, 'info': info}


if __name__ == '__main__':
    D = {}
    for k, f in (('cov', export_cov), ('day', export_day), ('cdat', export_cdat), ('epf', export_epf),
                 ('fev', export_fev), ('ser', export_ser), ('cost', export_cost), ('ft', export_ft)):
        v = f()
        if v is not None:
            D[k] = v
        else:
            print(f'{k}: caches missing, left out')
    s = json.dumps(D, separators=(',', ':'), default=float).replace('NaN', 'null')
    with open(OUT, 'w') as fh:
        fh.write('// Data of the interactive page of Chapter 11, written by Quantlets/Ch_11/export_interactive.py\n')
        fh.write('window.CH11_DATA = ' + s + ';\n')
    print('wrote', OUT, f'{len(s) / 1e6:.2f} MB')
