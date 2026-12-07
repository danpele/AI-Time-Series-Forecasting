"""
export_interactive.py -- data of the Chapter 1 interactive page (interactive/ch1_data.js)
==========================================================================================
Calls the functions of generate_all_charts.py (same data, same models, same settings) and writes only what the page
needs. The baselines, the hour and weekday tables, the holdout blocks, the corrections of the seasonal naive forecast
and the daily rolling-mean and seasonal naive forecasts are recomputed in the browser from the hourly load; the
estimated models (recursive and direct autoregressions, calendar regression, ridge pipelines, real-time AR
forecasts) are exported from the chapter's own code, and the Monte Carlo and random-forest results are
read from ch1_numbers.json.
Run:  python3 Quantlets/Ch_01/export_interactive.py      (writes interactive/ch1_data.js)
AI for Time Series Forecasting - Daniel Traian PELE
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_all_charts as g                                     # noqa: E402

bt = g.bt
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'interactive', 'ch1_data.js')
NUM = json.load(open(os.path.join(HERE, 'ch1_numbers.json')))


def r(x, d=5):
    """Rounded list; NaN and infinity become null."""
    return [None if (v is None or not np.isfinite(v)) else round(float(v), d) for v in np.asarray(x, dtype=float).ravel()]


def clean(o):
    """JSON-safe copy: NaN and infinite numbers become null (the page reads null as 'not defined')."""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return float(o) if np.isfinite(o) else None
    if isinstance(o, np.integer):
        return int(o)
    return o


def load_part():
    df = g.load_frame()
    days = df['day'].values[::24]
    hol = np.where(df['hol'].values[::24] == 1)[0]
    return df, {'start': g.day_str(df.index[0]), 'y': r(df['y'].values, 5), 'hol': [int(i) for i in hol],
                'n_days': int(len(days))}


def multistep_part(df):
    """Forecasts of the recursive, direct and MIMO autoregressions of fig_multistep (same models, origins and windows)."""
    y = df['y'].values
    org = g.day_ahead_origins(df)
    models = {'Recursive': g.RecursiveAR(), 'Direct': g.DirectAR(24 + g.ISSUE_GAP), 'MIMO': g.MimoAR(24 + g.ISSUE_GAP)}
    res = bt.backtest(y, models, org, H=24, window='sliding', size=24 * g.TRAIN_DAYS, refit_every=g.REFIT_DAYS, m=24,
                      gap=g.ISSUE_GAP, scale_size=g.SCALE_H)
    out = {'org0': int(org[0]), 'n': int(len(org)), 'size': 24 * g.TRAIN_DAYS, 'gap': g.ISSUE_GAP}
    for k in models:
        f = res[res.model == k].sort_values(['origin', 'h'])['yhat'].values
        out[k] = r(f, 5)
    return out


def daily_part():
    """Calendar-regression forecasts of fig_daily (expanding window, refit every 28 days, horizons 1-7)."""
    tab = g.ro_load_hourly()
    y = tab.sum(axis=1)
    hol = y.index.isin(g.ro_holidays(range(y.index[0].year, y.index[-1].year + 1)))
    first = int(np.searchsorted(y.index, pd.Timestamp(g.LOAD_EVAL))) - 1
    org = bt.origins(len(y), first=first, step=1, H=g.DAILY_H)
    res = bt.backtest(y.values, {'Calendar regression': g.CalendarRegression(y.index, hol)}, org, H=g.DAILY_H,
                      window='expanding', refit_every=g.REFIT_DAYS, m=7)
    f = res.sort_values(['origin', 'h'])['yhat'].values
    return {'org0': int(org[0]), 'n': int(len(org)), 'H': g.DAILY_H, 'cal': r(f, 4), 'y': r(y.values, 5)}


def metrics_part():
    """Per-series one-step metrics of the four forecasters on the FRED-MD panel (fig_metrics)."""
    Z, codes, res = g.md_backtest()
    models = list(g.md_models())
    per = {m: res.groupby(['series', 'model']).apply(bt.METRICS[m], include_groups=False).unstack('model')[models]
           for m in g.MD_METRICS}
    return {'models': models, 'series': list(per['MAE'].index),
            'per': {m: [rinf(per[m][k].values) for k in models] for m in g.MD_METRICS}}


def rinf(x):
    """Per-series metric: 'inf' where it is infinite (some y = 0), null where it is not defined (0/0; pandas skips it)."""
    return ['inf' if np.isinf(v) else None if np.isnan(v) else float(f'{v:.12g}') for v in np.asarray(x, dtype=float)]


def leak_load_part(df):
    """MAE of the day-ahead ridge pipelines (fig_leak_load) and of the leaky variant for centred widths 1-24 hours."""
    y = df['y']
    clean = g.ridge_backtest(df, g.load_features(df))
    scale = g.ridge_backtest(df, g.load_features(df), full_scale=True)
    widths = list(range(1, 25))
    cw = {}
    for w in widths:
        t0 = time.time()
        cw[w] = g.ridge_backtest(df, g.load_features(df, leak_centred=w))
        print(f'  centred width {w}: {time.time() - t0:.1f} s')
    ev = clean.notna() & cw[24].notna() & cw[3].notna()
    mae = lambda p: 1000 * float((y[ev] - p[ev]).abs().mean())       # noqa: E731
    return {'snaive': mae(y.shift(168)), 'clean': mae(clean), 'scale': mae(scale),
            'widths': widths, 'centred': [mae(cw[w]) for w in widths],
            'n_ok': [int((ev & cw[w].notna()).sum()) for w in widths], 'n': int(ev.sum())}


def realtime_part():
    """The table of fig_realtime: one row per vintage date (ALFRED); the latest data are read from FRED."""
    latest = g.read_fred('INDPRO')
    gl = 1200 * np.log(latest).diff().dropna()
    rows = []
    for vd in pd.date_range(g.RT_FIRST, g.RT_LAST, freq='3MS'):
        v = g.alfred_vintage(str(vd.date()))
        gv = (1200 * np.log(v).diff().dropna()).loc['1972-01-01':]
        last = gv.index[-1]
        nxt = last + pd.offsets.MonthBegin(1)
        if nxt not in gl.index:
            continue
        gp = gl.loc['1972-01-01':last]
        rows.append((str(vd.date()), str(last.date())[:7], gv.iloc[-1], gl.loc[last], g.ar_next(gv.values),
                     g.ar_next(gp.values), gl.loc[nxt]))
    R = pd.DataFrame(rows, columns=['vintage', 'last', 'g_rt', 'g_latest', 'f_rt', 'f_pseudo', 'actual'])
    return {'vintage': list(R['vintage']), 'last': list(R['last']), 'g_rt': r(R.g_rt, 4), 'g_latest': r(R.g_latest, 4),
            'f_rt': r(R.f_rt, 4), 'f_pseudo': r(R.f_pseudo, 4), 'actual': r(R.actual, 4),
            'sd_growth': NUM['realtime']['sd_growth']}


def purge_part():
    """Fold assignment of the shuffled 5-fold CV of fig_purge (same seed) and the results of ch1_numbers.json."""
    X, Y, t, ins, outs, dates = g.purge_data()
    n = int(ins.sum())
    fold = (np.random.default_rng(g.SEED).permutation(n) % 5).tolist()
    p = NUM['purge']
    return {'n': n, 'fold': fold, 'first': g.day_str(dates[ins][0]), 'last': g.day_str(dates[ins][-1]),
            'gaps': p['gaps'], 'shuffled': r(p['shuffled'], 3), 'blocked': r(p['blocked'], 3), 'rolling': p['rolling'],
            'oos': p['oos'], 'ntr_shuffled': p['ntr_shuffled'], 'ntr_blocked': p['ntr_blocked']}


def fm_part():
    """Daily MAE (MW) of the day-ahead comparison of Section 6 (seasonal naive, three zero-shot foundation models, Chronos-2
    with calendar inputs, operator forecast) on the days with a complete operator forecast, with the holiday flag."""
    days, A, F, ok, hol = g.fm_day_forecasts()
    return {'days': [g.day_str(d) for d in days[ok]], 'hol': [int(v) for v in hol[ok]], 'names': g.FM_ORDER,
            'mae': [r(1000 * np.abs(A[ok] - F[k][ok]).mean(axis=1), 2) for k in g.FM_ORDER], 'hac': g.FM_HAC,
            'after': g.FM_AFTER}


def leak_xl_part():
    """Daily MAE (EUR/MWh) of the three cross-learning designs (off, consecutive calls, spaced calls) for France and Belgium,
    2016, and the number of later days of the consecutive call whose history holds the prices of each day."""
    F, Y, days = g.xl_forecasts()
    n = len(days)
    cons, _ = g.xl_calls(n)
    later = [0] * n
    for c in cons:
        for k, i in enumerate(c):
            later[i] = len(c) - 1 - k
    ae = np.abs(F - Y[None]).mean(-1)
    return {'days': [str(d)[:10] for d in days], 'later': later, 'k': g.XL_K, 'hac': g.FM_HAC,
            'mae': [[r(ae[a, j], 4) for j in range(2)] for a in range(3)]}


def main():
    steps = sys.argv[1:]
    old = {}
    if os.path.exists(OUT) and steps:                               # update only the named parts
        s = open(OUT, encoding='utf-8').read()
        old = json.loads(s[s.index('{'):s.rindex('}') + 1])
    D = dict(old)
    t0 = time.time()
    df, D['load'] = load_part()
    want = lambda k: not steps or k in steps                        # noqa: E731
    if want('multistep'):
        D['multistep'] = multistep_part(df); print('multistep', round(time.time() - t0))
    if want('daily'):
        D['daily'] = daily_part(); print('daily', round(time.time() - t0))
    if want('metrics'):
        D['metrics'] = metrics_part(); print('metrics', round(time.time() - t0))
    if want('purge'):
        D['purge'] = purge_part(); print('purge', round(time.time() - t0))
    if want('realtime'):
        try:
            D['realtime'] = realtime_part(); print('realtime', round(time.time() - t0))
        except Exception as e:                                       # noqa: BLE001  (FRED not reachable)
            print('realtime: FRED not reachable, part kept from the previous export:', e)
    if want('leak_load'):
        D['leak_load'] = leak_load_part(df); print('leak_load', round(time.time() - t0))
    if want('leak_xl'):
        D['leak_xl'] = leak_xl_part(); print('leak_xl', round(time.time() - t0))
    if want('fm'):
        D['fm'] = fm_part(); print('fm', round(time.time() - t0))
    D['bhk'] = {k: NUM['bhk'][k] for k in ('linear', 'mlp', 'paper', 'reps_lin', 'reps_mlp')}
    D.pop('leak_fredmd', None)                                       # the diffusion-index case is no longer in the deck
    D['numbers'] = {k: NUM[k] for k in ('overview', 'week', 'acf', 'multistep', 'baselines', 'daily', 'metrics', 'elicit',
                                        'holdout', 'leak_load', 'realtime', 'smape', 'fm')}
    s = json.dumps(clean(D), separators=(',', ':'), allow_nan=False, default=float)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('// Data of the Chapter 1 interactive page, written by Quantlets/Ch_01/export_interactive.py.\n'
                'window.CH1_DATA = ' + s + ';\n')
    print('wrote', OUT, f'{len(s) / 1e6:.2f} MB')


if __name__ == '__main__':
    main()
