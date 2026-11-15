"""
export_interactive.py -- data of the Chapter 2 interactive page (interactive/ch2_data.js)
==========================================================================================
Calls the functions of generate_all_charts.py (same data, same models, same cached forecasts) and writes only what
the page needs:
  * the published results (competition sizes, official M4 OWA);
  * M4 Hourly: the last two weeks of training data and the 48 test hours of every series, the 24 seasonal indices,
    |r_24| and the critical limit of the seasonality test, the selected ETS form and ARIMA order;
  * per series and method: mean sMAPE and mean scaled absolute error over the horizons 1-24 and 25-48 (replicated
    and official benchmarks, Theta variants, local and global networks), from which the page computes OWA;
  * the OWA of all 127 equal-weight combinations of the seven pooled methods;
  * the adjusted series, forecasts and parameters of a few example series (SES, Holt, damped trend; theta lines);
  * the day-ahead absolute errors of the twelve methods on the Romanian load (issued at 12:00 of the previous day).
Run:  python3 Quantlets/Ch_02/export_interactive.py      (writes interactive/ch2_data.js)
AI for Time Series Forecasting - Daniel Traian PELE
"""
import itertools
import json
import os
import sys
import warnings

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_all_charts as g                                     # noqa: E402

warnings.filterwarnings('ignore')
bt = g.bt
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'interactive', 'ch2_data.js')
NUM = json.load(open(os.path.join(HERE, 'ch2_numbers.json')))
EX_SERIES = [g.EX_ETS, g.EX_THETA, 0, 120, 250, 360]                # example series of the trend and theta blocks


def sig(x, d=5):
    """Values with d significant digits (NaN -> null)."""
    out = []
    for v in np.asarray(x, dtype=float).ravel():
        out.append(None if not np.isfinite(v) else float(f'{v:.{d}g}'))
    return out


def rnd(x, d=4):
    return [None if not np.isfinite(v) else round(float(v), d) for v in np.asarray(x, dtype=float).ravel()]


def per_series(test, f, sc):
    """Mean sMAPE and mean |e|/scale per series over the horizons 1-24 and 25-48: [s1, s2, m1, m2] x 414."""
    s = g.smape_m4(test, f)
    a = np.abs(test - f) / sc
    return [rnd(s[:, :24].mean(1)), rnd(s[:, 24:].mean(1)), rnd(a[:, :24].mean(1)), rnd(a[:, 24:].mean(1))]


def m4_part():
    ids, train, test = g.m4_hourly()
    info = g.m4_info().loc[ids]
    F, R = g.m4_forecasts()
    sc = np.array([g.mase_scale(x) for x in train])[:, None]
    off = g._m4_read(os.path.basename(g.OFFICIAL))
    O = {k: off[off.method == k].loc[ids].iloc[:, 1:].values.astype(float) for k in off.method.unique()}
    O['Comb'] = (O['SES'] + O['Holt'] + O['Damped']) / 3
    from statsforecast.models import Theta  # noqa: F401  (the variants come from the cache of fig_theta)
    TV = g._cached('m4_hourly_theta_variants', None)
    LOC = np.array(g._cached('m4_hourly_local_net', None))
    GL = g._cached('m4_hourly_global_net', None)
    meth = {k: F[k] for k in g.ORDER}
    meth.update({'off:' + k: v for k, v in O.items()})
    meth.update({'STM': np.array([r['Theta'] for r in TV]), 'OTM': np.array([r['OptimizedTheta'] for r in TV]),
                 'DOTM': np.array([r['DynamicOptimizedTheta'] for r in TV]), 'Local network': LOC})
    meth.update({f'Global {k}': np.array(GL[str(k)]['f']) for k in g.GLOBAL_SIZES})
    met = {k: per_series(test, f, sc) for k, f in meth.items()}
    # series windows: last two weeks of training data and the test period
    win, idx, rr, lim, seas = [], [], [], [], []
    for x, t in zip(train, test):
        win.append(sig(np.r_[x[-14 * 24:], t], 5))
        S, fig24, _ = g.decompose_mult(x, g.M4_M)
        idx.append(rnd(fig24, 5))
        a, b = g.test_stat(x, g.M4_M)
        rr.append(round(a, 5))
        lim.append(round(b, 5))
        seas.append(bool(g.seasonality_test(x, g.M4_M)))
    o = pd.DataFrame([r['arima_order'] for r in R], columns=['p', 'q', 'P', 'Q', 'm', 'd', 'D'])
    orders = o.apply(lambda r: f"({r.p},{r.d},{r.q})({r.P},{r.D},{r.Q})", axis=1).tolist()
    return {'ids': ids, 'len': [len(x) for x in train], 'cat': info['category'].tolist(), 'win': win, 'idx': idx,
            'r24': rr, 'lim': lim, 'seas': seas, 'ets': [r['ets_model'] for r in R], 'arima': orders,
            'met': met, 'published': {k: v['Hourly'] for k, v in g.PUBLISHED.items()},
            'global_sizes': g.GLOBAL_SIZES, 'n_windows': {str(k): GL[str(k)]['n_windows'] for k in g.GLOBAL_SIZES}}, train


def examples(train):
    """Seasonally adjusted series and the SES, Holt, damped-trend and theta quantities of the example series."""
    out = []
    for i in EX_SERIES:
        y = train[i]
        s = g.seasonality_test(y, g.M4_M)
        des = y / (g.decompose_mult(y, g.M4_M)[0] if s else 1.0)
        f_ses, m_ses = g.ets_fixed(des, g.M4_H, 'ANN')
        f_holt, m_holt = g.ets_fixed(des, g.M4_H, 'AAN', False)
        f_damp, m_damp = g.ets_fixed(des, g.M4_H, 'AAN', True)
        f, th = g.theta_classic(des, g.M4_H)
        out.append({'id': None, 'i': int(i), 'des': sig(des, 6),
                    'ses': sig(f_ses, 6), 'holt': sig(f_holt, 6), 'damp': sig(f_damp, 6),
                    'par': {'ses_a': float(m_ses['par'][0]), 'holt_a': float(m_holt['par'][0]), 'holt_b': float(m_holt['par'][1]),
                            'damp_a': float(m_damp['par'][0]), 'damp_b': float(m_damp['par'][1]), 'damp_phi': float(m_damp['par'][3]),
                            'aicc': [float(m_ses['aicc']), float(m_holt['aicc']), float(m_damp['aicc'])]},
                    'theta': {'a': th['a'], 'b': th['b'], 'alpha': th['alpha'], 'l0': th['l0'], 'f': sig(f, 6)}})
    return out


def comb_part():
    """OWA of every equal-weight combination of the seven pooled methods (fig_comb)."""
    ids, train, test = g.m4_hourly()
    F, _ = g.m4_forecasts()
    base = g.m4_scores(train, test, {'Naive2': F['Naive2']})['Naive2']
    sc = np.array([g.mase_scale(x) for x in train])[:, None]
    rows = []
    for k in range(1, len(g.POOL) + 1):
        for c in itertools.combinations(range(len(g.POOL)), k):
            f = np.mean([F[g.POOL[j]] for j in c], axis=0)
            owa = 0.5 * (np.mean(g.smape_m4(test, f)) / base['sMAPE'] + np.mean(np.abs(test - f) / sc) / base['MASE'])
            rows.append([sum(1 << j for j in c), round(float(owa), 5)])
    return {'pool': g.POOL, 'rows': rows}


def load_part():
    """Day-ahead backtest of fig_load (same models, origins, windows and issue time): absolute errors in MW."""
    df = g.load_frame()
    y = df['y'].values
    org = g.load_origins(df)
    EA = g._cached(f'load_ets_arima_gap{g.ISSUE_GAP}_{len(org)}_{int(org[-1])}', g._load_ets_arima, y, org)
    look = {int(t) - g.ISSUE_GAP: r for t, r in zip(org, EA)}
    models = {}
    for k, m in g.LOAD_MODELS:
        nm = g._load_name(k, m)
        if k.startswith('Seasonal naive'):
            models[nm] = bt.SeasonalNaive(24 if '24' in k else 168)
        elif k in ('ETS', 'ARIMA'):
            models[nm] = bt.FunctionModel(f=lambda h, H, k=k: np.array(look[len(h) - 1][k]), name=nm)
        else:
            models[nm] = g.M4Method(k, m, nm)
    res = bt.backtest(y, models, org, H=g.LOAD_H, window='sliding', size=g.LOAD_WIN, m=24, gap=g.ISSUE_GAP,
                      scale_size=g.SCALE_H)
    names = list(dict.fromkeys(res['model']))
    err = {}
    for nm in names:
        r = res[res.model == nm].sort_values(['origin', 'h'])
        err[nm] = [int(round(10000 * v)) for v in np.abs(r['y'].values - r['yhat'].values)]
    r0 = res[res.model == names[0]].groupby('origin')['scale_mae'].first()
    days = [g.day_str(df.index[t + 1]) for t in org]
    return {'names': names, 'days': days, 'scale': [int(round(1000 * v)) for v in r0.values], 'err': err,
            'chg11': NUM['load']['chg11'], 'chg23': NUM['load']['chg23']}


if __name__ == '__main__':
    m4, train = m4_part()
    ids = m4['ids']
    ex = examples(train)
    for e in ex:
        e['id'] = ids[e['i']]
    D = {'comp': {'list': [list(c) for c in g.COMPETITIONS], 'entries': g.ENTRY_LABEL},
         'pub': {'top': {k: list(v) for k, v in list(g.PUB_TOP.items())[:3]},
                 'bench': {k: {'Hourly': v['Hourly']['OWA'], 'Total': v['Total']['OWA']} for k, v in g.PUBLISHED.items()}},
         'm4': m4, 'ex': ex, 'comb': comb_part(), 'puzzle': NUM['puzzle'], 'load': load_part(),
         'numbers': {'ets': NUM['ets'], 'arima': NUM['arima'], 'm4bench_agree': NUM['m4bench']['agree'],
                     'theta_hb': NUM['theta']['hb_maxreldiff']}}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as fh:
        fh.write('// Data of the Chapter 2 interactive page, written by Quantlets/Ch_02/export_interactive.py\n')
        fh.write('window.CH2_DATA = ' + json.dumps(D, separators=(',', ':')) + ';\n')
    print('written', OUT, f'{os.path.getsize(OUT) / 1e6:.2f} MB')
