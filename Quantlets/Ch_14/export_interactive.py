"""
export_interactive.py -- data of the interactive page of Chapter 14 (interactive/ch14_data.js)
==============================================================================================
Uses the chapter's own functions and caches (hier.py, intermittent.py, decisions.py, monitor.py, costs.py) and the
numbers of ch14_numbers.json. Exported: the tourism series by state and purpose, the RMSE of every reconciliation
method by level and horizon, ADI and CV2 of the M5 products with the class scores, the newsvendor costs, the daily
battery profits and MAE of every price forecaster (Romania and France/Belgium) with the hourly prices, forecasts and
schedules of the last 60 days, the daily log MAE of the expert model, the daily errors of the expert model and Chronos-2
in the test period, and the seconds per forecast. Forecasts are not recomputed in the browser.
Run:  python3 Quantlets/Ch_14/export_interactive.py
"""

import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ch14_data import tourism, smat, LEVELS, RO_TEST                    # noqa: E402
import intermittent as im                                                # noqa: E402
import decisions as dc                                                   # noqa: E402
import monitor as mo                                                     # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'interactive', 'ch14_data.js')
N = json.load(open(os.path.join(HERE, 'ch14_numbers.json')))


def rd(a, d=2):
    return np.round(np.asarray(a, float), d).tolist()


def tour():
    dates, B, codes = tourism()
    S, lev = smat(codes)
    Y = S @ B.T
    geo = np.array([c[0] for c in codes])
    pur = np.array([c[3:] for c in codes])
    st_names = {'A': 'New South Wales', 'B': 'Victoria', 'C': 'Queensland', 'D': 'South Australia',
                'E': 'Western Australia', 'F': 'Tasmania', 'G': 'Northern Territory'}
    pk = ['Hol', 'Vis', 'Bus', 'Oth']
    series = {'Australia': {p: rd(B[:, pur == p].sum(1) / 1000, 3) for p in pk}}
    for g, nm in st_names.items():
        series[nm] = {p: rd(B[:, (geo == g) & (pur == p)].sum(1) / 1000, 3) for p in pk}
    h = N['hier']
    return {'months': [str(d.date())[:7] for d in dates], 'series': series, 'total': rd(Y[0] / 1000, 3),
            'levels': LEVELS, 'methods': ['Base', 'BU', 'TD', 'OLS', 'WLSs', 'WLSv', 'MinT(Shrink)'],
            'rmse': {k: v for k, v in h['rmse_h'].items()}, 'n_windows': h['n_windows'],
            'fm': h.get('fm', {}), 'best': h['best_112']}


def m5():
    Y, tr, te, hist, P, Q, logs, secs, zp = im.all_forecasts()
    cls = [im.sbc_class(x) for x in hist]
    adi = np.array([c[0] for c in cls])
    cv2 = np.array([c[1] for c in cls])
    sa, sr = im.scales(hist)
    keys = ['Zero', 'Seasonal naive (7 days)', 'SES', 'Croston', 'SBA', 'TSB', 'Chronos-2 (median)',
            'Chronos-3 base (median)', 'TimesFM-3 (median)', 'TiRex-2 (median)', 'DeepAR (NB output, median)',
            'Chronos-2 (mean)', 'Chronos-3 base (mean)', 'TimesFM-3 (mean)', 'TiRex-2 (mean)',
            'DeepAR (NB output, mean)']
    mase = {k: rd(np.abs(te - P[k]).mean(1) / sa, 4) for k in keys if k in P}
    rmsse = {k: rd(np.sqrt(((te - P[k]) ** 2).mean(1) / sr), 4) for k in keys if k in P}
    spl = {}
    for k, Qk in Q.items():
        L = np.stack([im.pinball(te, Qk[..., j], t) for j, t in enumerate(im.DECILES)], -1)
        spl[k] = rd(L.mean((1, 2)) / sa, 4)
    m = N['m5']
    lab = np.array([c[2] for c in cls])
    groups = {'All': np.ones(len(hist), bool)}
    groups.update({c: lab == c for c in im.CLASSES})
    price = im.m5_prices()[:, im.M5_END:im.M5_END + im.M5_H]
    taus = [round(0.1 * j, 1) for j in range(1, 10)]
    spl_dec, cov, nvc = {}, {}, {}
    for k, Qk in Q.items():
        L = np.stack([im.pinball(te, Qk[..., j], t) for j, t in enumerate(im.DECILES)], -1).mean(1) / sa[:, None]
        spl_dec[k] = {g: rd(L[ix].mean(0), 4) for g, ix in groups.items()}       # scaled pinball loss by decile
        c80 = ((te >= Qk[..., 0]) & (te <= Qk[..., 8])).mean(1)
        cov[k] = {g: round(float(c80[ix].mean()), 4) for g, ix in groups.items()}
        cst = {}
        for t in taus:                                                             # newsvendor cost, integer order
            q = np.ceil(im.interp_q(Qk, im.DECILES, [t])[..., 0] - 1e-9).clip(0)
            cst[str(t)] = (price * im.pinball(te, q, t)).sum(1)
        nvc[k] = {g: {t: round(float(v[ix].sum()), 1) for t, v in cst.items()} for g, ix in groups.items()}
    nvpc = {}
    for k in ('Zero', 'TSB', 'Croston', 'Chronos-2 (median)', 'Chronos-2 (mean)'):
        q = np.round(P[k]).clip(0)
        nvpc[k] = {g: {str(t): round(float((price[ix] * im.pinball(te[ix], q[ix], t)).sum()), 1) for t in taus}
                   for g, ix in groups.items()}
    for k in ('Moving average (28 days)',):
        mase[k] = rd(np.abs(te - P[k]).mean(1) / sa, 4)
        rmsse[k] = rd(np.sqrt(((te - P[k]) ** 2).mean(1) / sr), 4)
    return {'adi': rd(np.clip(adi, 1, 400), 6), 'cv2': rd(cv2, 6), 'cls': lab.tolist(), 'mase': mase, 'rmsse': rmsse,
            'spl': spl, 'spl_dec': spl_dec, 'cov': cov, 'nvc': nvc, 'nvpc': nvpc,
            'nv': m['newsvendor'], 'nvp': m['newsvendor_point'], 'n': int(len(hist)), 'rev': m['revenue_test']}


def battery():
    days, Y, F, secs = dc.ro_forecasts()
    keys = list(F)
    prof = {k: dc.profits(Y, F[k]) for k in keys}
    mae = {k: np.abs(Y - F[k]).mean(1) for k in keys}
    last = slice(len(days) - 60, None)
    sch = {}
    for k in ('Perfect foresight', 'Expert model', 'Chronos-2'):
        sch[k] = [rd(np.subtract(*dc.schedule(F[k][i])[::-1]), 6) for i in range(len(days))[last]]
    ro = {'days': [str(d.date()) for d in days], 'keys': keys, 'profit': {k: rd(v, 1) for k, v in prof.items()},
          'mae': {k: rd(v, 2) for k, v in mae.items()},
          'last': {'days': [str(d.date()) for d in days[last]], 'price': rd(Y[last], 2),
                   'fc': {k: rd(F[k][last], 2) for k in ('Expert model', 'Chronos-2')}, 'sched': sch},
          'example': N['bat']['ro']['example_day']}
    fr = dc.frbe_forecasts()
    fb = {}
    for mk, (dd, Yt, Ft) in fr.items():
        fb[mk] = {'keys': list(Ft), 'days': [str(d.date()) for d in dd],
                  'profit': {k: rd(dc.profits(Yt, f), 1) for k, f in Ft.items()},
                  'mae': {k: rd(np.abs(Yt - f).mean(1), 2) for k, f in Ft.items()}}
    return {'ro': ro, 'frbe': fb}


def monitor():
    P, F = mo.expert_cache()
    Yv = P.values
    ok = ~np.isnan(F).any(1)
    days = P.index[ok]
    mae = np.abs(Yv[ok] - F[ok]).mean(1)
    t0 = int(np.searchsorted(P.index, pd.Timestamp(RO_TEST)))
    td = P.index[t0:]
    zc = np.load(os.path.join(HERE, 'cache', 'ro_chronos2.npz'))
    Fc = zc['Q'][..., 4].reshape(len(td), 24)
    return {'days': [str(d.date()) for d in days], 'logmae': rd(np.log(mae), 4), 'ref': list(mo.REF),
            'test': {'days': [str(d.date()) for d in td], 'e_exp': rd((Yv[t0:] - F[t0:]).mean(1), 3),
                     'a_exp': rd(np.abs(Yv[t0:] - F[t0:]).mean(1), 3), 'e_c2': rd((Yv[t0:] - Fc).mean(1), 3),
                     'a_c2': rd(np.abs(Yv[t0:] - Fc).mean(1), 3)},
            'arl0': N['mon']['arl0'], 'k': mo.K, 'h': mo.H}


def cost():
    c = N['cost']
    return {'rows': {k: {'secs': v['secs'], 'group': v['group']} for k, v in c['rows'].items()},
            'power_w': c['power_w'], 'ci': c['ci_ro'], 'series': c['m5_series']}


def main():
    D = {'tour': tour(), 'm5': m5(), 'bat': battery(), 'mon': monitor(), 'cost': cost()}
    s = json.dumps(D, separators=(',', ':'))
    with open(OUT, 'w') as f:
        f.write('window.CH14_DATA = ' + s + ';\n')
    print(OUT, f'{len(s) / 1e6:.2f} MB')


if __name__ == '__main__':
    main()
