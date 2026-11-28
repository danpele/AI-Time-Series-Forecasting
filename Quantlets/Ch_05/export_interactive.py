"""
export_interactive.py -- data of the interactive page of Chapter 5 (AITS): interactive/ch5_data.js
==================================================================================================
Calls the chapter's own functions (generate_all_charts.py) and exports what the page needs:
  * split  -- CQR scores and raw widths of the quantile LightGBM interval (0.05-0.95) of the day-ahead load, by day and
              hour; load and bounds of the week of the slide;
  * price  -- absolute errors of the expert model of the day-ahead price by day and hour (from 1 January 2020), the daily
              mean price, the thresholds of the conformal PID controller, and the miss indicators and daily widths of the
              PID controller and of EnbPI (the split, rolling, weighted, ACI and quantile-tracking thresholds are
              recomputed in the browser from the scores);
  * enbpi  -- coverage and width of the ten trials and five target coverages, hit indicators of the 90% intervals;
  * aci    -- GARCH(1,1) scores of NVIDIA and Bitcoin, the days, and the Bernoulli(0.1) sequence of the lecture chart;
  * load   -- absolute errors of the pooled LightGBM point forecast of the load by day and hour (from 10 January 2024);
  * fm     -- CQR scores and raw widths of the 0.1-0.9 intervals of the foundation models and of quantile LightGBM.
Run:  python3 Quantlets/Ch_05/export_interactive.py
"""

import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_all_charts as g                       # noqa: E402

OUT = os.path.join(HERE, '..', '..', 'interactive', 'ch5_data.js')
WEEK = '2026-10-05'                                   # the week of the split conformal chart


def flat(x, d):
    """Row-major list rounded to d decimals; non-finite values become null."""
    a = np.round(np.asarray(x, float), d).ravel()
    return [v if np.isfinite(v) else None for v in a.tolist()]


def bits(b):
    return ''.join('1' if v else '0' for v in np.asarray(b).ravel())


def daily(days):
    """First day of a run of consecutive days."""
    assert (np.diff(days.values).astype('timedelta64[D]').astype(int) == 1).all()
    return str(days[0].date())


def export_split():
    R = g.load_forecasts()
    Y, lo, hi, days = R['Y'] * 1000, R['QLO'] * 1000, R['QHI'] * 1000, R['days']
    S = g.cqr_scores(Y, lo, hi)
    j0 = int(np.where(days == pd.Timestamp(WEEK))[0][0])
    sl = slice(j0, j0 + 7)
    return {'first': daily(days), 'n': len(days), 'n_cal': g.LOAD_CAL, 'S': flat(S, 4), 'W': flat(hi - lo, 2),
            'week': {'j0': j0, 'first': WEEK, 'y': flat(Y[sl], 1), 'lo': flat(lo[sl], 1), 'hi': flat(hi[sl], 1)}}


def agg(S, Q):
    """Hit indicators (day by hour) and the daily sum of the finite widths 2Q with their count."""
    w = np.where(np.isfinite(Q), 2 * Q, 0.0)
    return {'hit': bits(S <= Q), 'w': flat(w.sum(1), 2), 'nf': np.isfinite(Q).sum(1).astype(int).tolist()}


def export_price():
    days, Y, F, S, n0, Q = g.price_thresholds()
    Se, He = g.price_enbpi()
    pid = Q['Conformal PID'][n0:]
    return {'first': daily(days), 'n': len(days), 'n0': int(n0), 'S': flat(S, 4), 'pm': flat(Y.mean(1), 2),
            'pid': flat(pid, 3), 'agg': {'Conformal PID': agg(S[n0:], pid), 'EnbPI': agg(Se, He)},
            'roll': g.ROLL_DAYS, 'rho': g.RHO, 'gamma': g.GAMMA, 'gammas': g.GAMMAS, 'local': g.LOCAL_DAYS}


def export_de():
    """German case study: daily mean price, and for every method the covered hours, the summed finite widths and the
    number of finite intervals of each test day."""
    out, (days, Y, n0, dt, St, Qt) = g.price_case('DE')
    m = {}
    for k in g.PRICE_METHODS:
        fin = np.isfinite(Qt[k])
        m[k] = {'hit': (St[k] <= Qt[k]).sum(1).astype(int).tolist(), 'w': flat(np.where(fin, 2 * Qt[k], 0.0).sum(1), 1),
                'nf': fin.sum(1).astype(int).tolist()}
    return {'names': g.PRICE_METHODS, 'first': daily(days), 'n0': int(n0), 'pm': flat(Y.mean(1), 2), 'm': m}


def export_enbpi():
    idx, X, y, T, R = g.enbpi_runs()
    assert (np.diff(idx[T:].values).astype('timedelta64[h]').astype(int) == 1).all()
    ser = {'EnbPI, ridge': ('Ridge_cov', 'Ridge_wid', 'Ridge_hit'),
           'EnbPI, random forest': ('Random forest_cov', 'Random forest_wid', 'Random forest_hit'),
           'Split conformal, ridge': ('Ridge_icp_cov', 'Ridge_icp_wid', 'Ridge_icp_hit'),
           'Split conformal, random forest': ('Random forest_icp_cov', 'Random forest_icp_wid', 'Random forest_icp_hit')}
    out = {'levels': g.ENB_LEVELS, 'first_test': str(idx[T]), 'n_test': int(len(y) - T), 'm': {}}
    for k, (a, b, h) in ser.items():
        out['m'][k] = {'cov': [flat(v, 5) for v in np.atleast_2d(R[a])], 'wid': [flat(v, 2) for v in np.atleast_2d(R[b])],
                       'hit': bits(R[h])}
    return out


def export_aci():
    rng = np.random.default_rng(g.SEED)                # the same draws, in the same order, as fig_aci
    out = {'fit': g.ACI_FIT, 'local': g.ACI_LOCAL, 'gamma': g.GAMMA, 'a': {}}
    for name, sym in g.ACI_ASSETS.items():
        G = g.garch_scores(sym, g.ACI_START[name])
        S = G['S'][g.ACI_FIT:]
        days = G['days'][g.ACI_FIT:][g.ACI_FIT:]
        T = len(S) - g.ACI_FIT
        bern = rng.random(T) < g.ALPHA
        out['a'][name] = {'S': [float(f'{v:.6g}') for v in S], 'days': [str(d) for d in days], 'bern': bits(bern)}
    return out


def export_load():
    R = g.load_forecasts()
    Sl = np.abs(R['Y_all'] - R['F_all']) * 1000
    dl = R['days_all']
    m0 = int(np.searchsorted(dl, pd.Timestamp('2025-01-01')))
    return {'first': daily(dl), 'n': len(dl), 'm0': m0, 'S': flat(Sl, 4)}


def export_fm():
    days, Y, src, Z = g.fm_intervals()
    names = g.FM_NAMES + ['Quantile LightGBM', 'LightGBM + conformal']
    return {'first': daily(days), 'n': len(days), 'cal': g.FM_CAL, 'alpha': g.FM_ALPHA, 'after': g.FM_AFTER, 'names': names,
            'S': {k: flat(Z[k + '|S'], 4) for k in names}, 'W': {k: flat(Z[k + '|W'], 2) for k in names[:-1]}}


if __name__ == '__main__':
    D = {'alpha': g.ALPHA, 'split': export_split(), 'price': export_price(), 'de': export_de(), 'enbpi': export_enbpi(), 'aci': export_aci(),
         'load': export_load(), 'fm': export_fm()}
    s = json.dumps(D, separators=(',', ':'), allow_nan=False)
    with open(OUT, 'w') as fh:
        fh.write('// Data of the interactive page of Chapter 5, written by Quantlets/Ch_05/export_interactive.py\n')
        fh.write('window.CH5_DATA = ' + s + ';\n')
    print('wrote', OUT, f'{len(s) / 1e6:.2f} MB')
