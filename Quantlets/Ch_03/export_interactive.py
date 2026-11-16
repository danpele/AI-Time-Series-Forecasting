"""
export_interactive.py -- data of the Chapter 3 interactive page (interactive/ch3_data.js)
==========================================================================================
Calls the functions of generate_all_charts.py (same data, same models, same cached forecasts) and writes only what
the page needs:
  * the day-ahead absolute errors (0.1 MW) of the LightGBM strategies and of the feature ablation on the Romanian load,
    the MASE scale of every forecast day and the public-holiday flag of every target day;
  * the daily mean load of 2023-2024 (the page fits the Fourier terms by least squares);
  * the CPI series and the two LightGBM forecasts (level, log differences) of the extrapolation example;
  * the fits of the weekly load profile after every boosting round (1-200) and the validation and training curves of
    the three learning rates;
  * the one-step and 48-step MASE of the global and local autoregressions by order, the global coefficients;
  * per series and method on M4 Hourly: mean sMAPE and mean scaled absolute error over the horizons 1-24 and 25-48
    (the page computes OWA);
  * M5 (CA_1, FOODS_3): RMSSE of every product and model, revenue weights, the department total and its forecasts, the
    sales and forecasts of a set of products;
  * the SHAP values of the pooled LightGBM (last 91 training days) and the decomposition of the 24 forecasts issued
    for 1 May 2026.
Run:  python3 Quantlets/Ch_03/export_interactive.py      (writes interactive/ch3_data.js)
AI for Time Series Forecasting - Daniel Traian PELE
"""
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
OUT = os.path.join(ROOT, 'interactive', 'ch3_data.js')
NUM = json.load(open(os.path.join(HERE, 'ch3_numbers.json')))


def sig(x, d=5):
    return [None if not np.isfinite(v) else float(f'{v:.{d}g}') for v in np.asarray(x, dtype=float).ravel()]


def rnd(x, d=4):
    return [None if not np.isfinite(v) else round(float(v), d) for v in np.asarray(x, dtype=float).ravel()]


def errs(res, df):
    """Absolute errors in 0.1 MW per model (origin-major, 24 target hours each), the MASE scale (0.01 MW) per origin."""
    names = list(dict.fromkeys(res['model']))
    err = {}
    for nm in names:
        r = res[res.model == nm].sort_values(['origin', 'h'])
        err[nm] = [int(round(10000 * v)) for v in np.abs(r['y'].values - r['yhat'].values)]
    r0 = res[res.model == names[0]].sort_values(['origin', 'h'])
    org = r0.groupby('origin')['scale_mae'].first()
    days = [g.day_str(df.index[int(t) + 1]) for t in org.index]
    hol = set(df.loc[df['hol'] == 1, 'day'])
    hday = [int(pd.Timestamp(d) in hol) for d in days]
    return names, err, [int(round(100000 * v)) for v in org.values], days, hday


def load_part():
    df = g.load_frame()
    S = pd.DataFrame(g._cached('ch3_load_strategies', None))
    F = pd.DataFrame(g._cached('ch3_load_features', None))
    n1, e1, sc, days, hday = errs(S, df)
    n2, e2, sc2, days2, _ = errs(F, df)
    assert days == days2 and sc == sc2
    return {'days': days, 'hol': hday, 'scale': sc, 'strat': {'names': n1, 'err': e1}, 'feat': {'names': n2, 'err': e2},
            'mimo': NUM['strategies']['mimo']}


def fourier_part():
    df = g.load_frame()
    d = df.groupby('day')['y'].mean()
    d = d[d.index < pd.Timestamp('2025-01-01')]
    return {'dates': [g.day_str(x) for x in d.index], 'doy': d.index.dayofyear.tolist(), 'y': rnd(d.values, 5)}


def extrap_part():
    """The computation of fig_extrap (same data, same models), keeping the forecast paths."""
    X, codes = g.fredmd()
    cpi = X['CPIAUCSL'].dropna()
    cpi = cpi[cpi.index >= pd.Timestamp('1990-01-01')]
    tr = cpi[cpi.index <= pd.Timestamp(g.EX_TRAIN_END)]
    te = cpi[(cpi.index > pd.Timestamp(g.EX_TRAIN_END))].iloc[:g.EX_H]

    def emb(z, p):
        return np.array([z[i - p:i][::-1] for i in range(p, len(z))]), z[p:]

    def rec(model, hist, h, p):
        z = list(hist)
        for _ in range(h):
            z.append(model.predict(np.array(z[-p:][::-1])[None, :])[0])
        return np.array(z[len(hist):])
    lv = tr.values
    Xl, yl = emb(lv, g.EX_P)
    f_level = rec(g.lgbm(n_estimators=300, n_jobs=1).fit(Xl, yl), lv, g.EX_H, g.EX_P)
    dl = np.diff(np.log(lv))
    Xd, yd = emb(dl, g.EX_P)
    f_diff = np.exp(np.log(lv[-1]) + np.cumsum(rec(g.lgbm(n_estimators=300, n_jobs=1).fit(Xd, yd), dl, g.EX_H, g.EX_P)))
    w = cpi[(cpi.index >= pd.Timestamp('2010-01-01')) & (cpi.index <= te.index[-1])]
    assert abs(np.mean(np.abs(te.values - f_level)) - NUM['extrap']['mae_level']) < 1e-6
    return {'dates': [g.day_str(x)[:7] for x in w.index], 'y': rnd(w.values, 3), 'test': [g.day_str(x)[:7] for x in te.index],
            'level': rnd(f_level, 3), 'diff': rnd(f_diff, 3), 'max_train': float(lv.max()), 'train_end': g.EX_TRAIN_END[:7]}


def boosting_part():
    """Part (a) of fig_boosting with the fit after every round; part (b) validation and training curves."""
    df = g.load_frame()
    tr = df[(df.index >= '2024-01-01') & (df.index < '2025-01-01')]
    how = (tr['dow'] * 24 + tr['hour']).values[:, None]
    m = g.lgbm(n_estimators=200, learning_rate=0.1, num_leaves=8, subsample=1.0, colsample_bytree=1.0,
               n_jobs=1).fit(how, tr['y'].values)
    prof = tr.assign(how=how[:, 0]).groupby('how')['y'].mean()
    hw = prof.index.values[:, None]
    fits = [rnd(m.predict(hw, num_iteration=r), 4) for r in range(1, 201)]
    for r in (1, 10, 200):
        assert abs(np.mean(np.abs(prof.values - np.array(fits[r - 1]))) * 1000 - NUM['boosting'][str(r)]) < 0.05
    cal = g.Cal(df)
    y = df['y'].values
    end = int(np.searchsorted(df.index, pd.Timestamp('2025-01-01'))) - g.ISSUE_GAP
    E = g.train_issues(end, 24 * g.TRAIN_DAYS)
    E = E[E - 216 >= 0]
    ee = np.repeat(E, 24); tt = ee + np.tile(np.arange(13, 37), len(E))
    Xtr, _ = g.direct_feats(y, cal, ee, tt)
    Ev = np.arange(end - 1, end - 1 + 24 * 91, 24)
    ev = np.repeat(Ev, 24); tv = ev + np.tile(np.arange(13, 37), len(Ev))
    Xva, _ = g.direct_feats(y, cal, ev, tv)
    curves = {}
    for lr in (0.3, 0.05, 0.01):
        mm = g.lgbm(n_estimators=2000, learning_rate=lr, n_jobs=1).fit(Xtr, y[tt], eval_set=[(Xva, y[tv]), (Xtr, y[tt])],
                                                                       eval_metric='l1')
        v = np.array(mm.evals_result_['valid_0']['l1']) * 1000
        t_ = np.array(mm.evals_result_['valid_1']['l1']) * 1000
        assert abs(v.min() - NUM['boosting']['curves'][str(lr)]['best']) < 0.05
        curves[str(lr)] = {'valid': rnd(v, 4), 'train': rnd(t_, 2)}
    return {'profile': rnd(prof.values, 4), 'fits': fits, 'curves': curves, 'F0': NUM['boosting']['F0']}


def mmh_part():
    R = g._cached('ch3_mmh', None)
    M = NUM['mmh']
    return {'orders': M['orders'], 'mase1': M['mase1'], 'mase48': M['mase48'], 'local_mase1': M['local_mase1'],
            'local_mase48': M['local_mase48'], 'n_rows': M['n_rows'], 'bench': M['bench_mase'], 'n_series': M['n_series'],
            'coef': {L: rnd(R[L]['coef'], 5) for L in ('24', '168', '336')}}


def m4_part():
    ids, train, test = g.m4_hourly()
    F = g.ch2_m4()
    mmh = g._cached('ch3_mmh', None)
    best = NUM['m4global']['best_order']
    Fall = {'Naive2': F['Naive2'], 'Theta': F['Theta'], 'Comb': F['Comb'], 'ETS': F['ETS'], 'ARIMA': F['ARIMA'],
            'Global network (Chapter 2)': F['Global network (Chapter 2)'],
            f'Global linear AR({best})': np.array(mmh[str(best)]['f48'])}
    for scl, nm in (('None', 'no scaling'), ('MASE scale', 'MASE scale'), ('Window mean', 'window mean')):
        Fall[f'Global LightGBM, {nm}'] = np.array(g._cached(f'ch3_m4_lgb_{scl.replace(" ", "_")}', None))
    sc = np.array([g.mase_scale(z) for z in train])[:, None]
    met = {}
    for k, f in Fall.items():
        s = g.smape_m4(test, f)
        a = np.abs(test - f) / sc
        met[k] = [rnd(s[:, :24].mean(1)), rnd(s[:, 24:].mean(1)), rnd(a[:, :24].mean(1)), rnd(a[:, 24:].mean(1))]
    return {'ids': ids, 'len': [len(z) for z in train], 'names': list(Fall), 'met': met,
            'n_rows': NUM['m4global']['n_rows']}


def m5_part():
    sales, cal, prices = g.m5_data()
    Y, cal, price = g.m5_long(sales, cal, prices)
    n, T = Y.shape
    LT = g.M5_TRAIN_END
    test = Y[:, LT:LT + g.M5_H]
    rev = np.nansum(Y[:, LT - 28:LT] * np.nan_to_num(price[:, LT - 28:LT]), axis=1)
    w = rev / rev.sum()
    R = g._cached('ch3_m5', None)
    F = {k: np.array(v) for k, v in R['F'].items()}
    order = ['Seasonal naive (7)', 'Moving average (28 days)', 'ETS', 'Local LightGBM, Tweedie loss',
             'Global LightGBM, squared loss', 'Global LightGBM, Tweedie loss']
    rm = {k: rnd(g.rmsse_m5(Y, F[k], LT), 5) for k in order}
    for k in order:
        assert abs(np.sum(w * np.array(rm[k])) - NUM['m5']['wrmsse'][k]) < 1e-3
    zero = (Y[:, :LT] == 0).mean(axis=1)
    tot = Y[:, :LT].sum(0)
    scale_tot = float(np.mean(np.diff(tot) ** 2))
    pick = [int(np.argmax(rev)), int(np.argsort(rev)[len(rev) // 2]), int(np.argsort(zero)[int(0.9 * n)])]
    ranks = np.argsort(-rev)
    more = [int(ranks[k]) for k in np.linspace(0, n - 1, 40).astype(int)]
    items = list(dict.fromkeys(pick + more))
    ex = [{'id': sales['item_id'][i], 'i': i, 'rank': int(np.where(ranks == i)[0][0]) + 1, 'zero': round(float(zero[i]), 4),
           'hist': Y[i, LT - 56:LT].astype(int).tolist(), 'test': test[i].astype(int).tolist(),
           'tw': rnd(F['Global LightGBM, Tweedie loss'][i], 3), 'ets': rnd(F['ETS'][i], 3)} for i in items]
    return {'n': int(n), 'dates': pd.to_datetime(cal['date'][:LT]).dt.strftime('%Y-%m-%d').tolist(),
            'total': tot.astype(int).tolist(), 'zero': rnd(zero, 4), 'w': sig(w, 6), 'order': order, 'rmsse': rm,
            'tot_test': test.sum(0).astype(int).tolist(), 'tot_f': {k: rnd(F[k].sum(0), 2) for k in order},
            'scale_tot': scale_tot, 'items': ex, 'first_test': NUM['m5']['first_test'], 'last_test': NUM['m5']['last_test']}


def shap_part():
    """The computation of fig_shap: SHAP values of the last 91 training days and of the 24 forecasts for 1 May 2026."""
    df = g.load_frame()
    cal = g.Cal(df)
    y = df['y'].values
    t = int(np.where(df.index == pd.Timestamp(g.SHAP_DAY))[0][0]) - 1
    e = t - g.ISSUE_GAP
    mod = g.LoadLGBM('pooled', cal)
    mod.fit(None)
    mod.predict(y[:e + 1], 36)
    m, names = mod.m, mod.names
    Xs = mod.X[-24 * 91:]
    C = m.predict(Xs, pred_contrib=True)
    phi = C[:, :-1]
    tt = e + np.arange(13, 37)
    X1, _ = g.direct_feats(y, cal, np.repeat(e, 24), tt)
    C1 = m.predict(X1, pred_contrib=True)
    S = NUM['shap']
    assert abs(C1[12, -1] * 1000 - S['base']) < 0.01 and abs(C1[12].sum() * 1000 - S['f']) < 0.01
    keep = ['y(T-168)', 'y(T-48)', 'y(e)', 'mean 168 h', 'hour', 'weekday', 'holiday', 'cos1']
    days = [g.day_str(df.index[int(x)]) for x in mod.tt[-24 * 91:]]
    hol = set(df.loc[df['hol'] == 1, 'day'])
    return {'names': names, 'phi': [[int(round(10000 * v)) for v in row] for row in phi.T],
            'x': {k: rnd(Xs[:, names.index(k)], 5) for k in keep}, 'hour': Xs[:, names.index('hour')].astype(int).tolist(),
            'hol': [int(pd.Timestamp(d) in hol) for d in days[::24]], 'first': days[0], 'last': days[-1],
            'day': {'base': rnd(C1[:, -1] * 1000, 3), 'phi': [rnd(r * 1000, 3) for r in C1[:, :-1]],
                    'x': [rnd(r, 5) for r in X1], 'y': rnd(y[tt] * 1000, 2), 'y168': rnd(y[tt - 168] * 1000, 2)}}


if __name__ == '__main__':
    D = {'load': load_part(), 'fourier': fourier_part(), 'extrap': extrap_part(), 'boost': boosting_part(),
         'mmh': mmh_part(), 'm4': m4_part(), 'm5': m5_part(), 'shap': shap_part(),
         'numbers': {k: NUM[k] for k in ('strategies', 'features', 'fourier', 'extrap', 'm4global', 'shap')}}
    D['numbers']['boosting'] = {k: NUM['boosting'][k] for k in ('1', '10', '200', 'curves', 'val_first', 'val_last')}
    D['numbers']['m5'] = {k: NUM['m5'][k] for k in ('wrmsse', 'mrmsse', 'total_rmsse', 'n_mostly_zero', 'zero_median',
                                                    'zero_share_all', 'items')}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as fh:
        fh.write('// Data of the Chapter 3 interactive page, written by Quantlets/Ch_03/export_interactive.py\n')
        fh.write('window.CH3_DATA = ' + json.dumps(D, separators=(',', ':')) + ';\n')
    print('written', OUT, f'{os.path.getsize(OUT) / 1e6:.2f} MB')
