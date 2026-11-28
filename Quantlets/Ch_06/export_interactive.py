"""
export_interactive.py -- data of the interactive page of Chapter 6 (AITS): interactive/ch6_data.js
==================================================================================================
Calls the chapter's own functions (generate_all_charts.py) and reads the cached outputs of the networks (nothing is
trained here). Exported:
  * load    -- monthly sums of the absolute and squared errors of the nine methods (by hour of the forecast day), so the
               page can score any span of months; four weeks of forecasts (the week of the slide first);
  * seeds   -- monthly sums of the absolute errors of the five runs of the RNN, the LSTM and the TCN and of the average
               of the first m runs, m = 1..5;
  * prob    -- monthly sums of the CRPS, the coverage, the width and the PIT counts of DeepAR and of the two past-error
               methods; the quantile fan of DeepAR and thirty sample paths for the seven days of the example week;
  * bptt    -- relative gradient norms by lag; context -- validation MAE by input length and seed; adding -- test MSE
               curves of the five networks;
  * elec    -- histogram of the customer scales, one week and the seven-day forecasts of twelve customers, the coverage
               curves, and the sums of the errors by test day and size group of the four methods;
  * m5      -- RMSSE and mean scaled pinball loss of every product, the revenue weights, the randomised PIT counts.
Run:  python3 Quantlets/Ch_06/export_interactive.py
"""

import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_all_charts as g                       # noqa: E402

OUT = os.path.join(HERE, '..', '..', 'interactive', 'ch6_data.js')
WEEKS = [g.FAN_DAY, '2026-01-12', '2026-04-06', '2026-07-13']    # Monday of each week (the week of the slide first)
MW = 1000.0


def r(x, d):
    return np.round(np.asarray(x, float), d).tolist()


def sig(x, n=4):
    """Rounded to n significant digits (values that span many orders of magnitude)."""
    return [float(f'{v:.{n}g}') for v in np.asarray(x, float).ravel()]


def export_load():
    df, y, org, org_all, Y, F, P = g.load_forecasts()
    days = pd.DatetimeIndex([df.index[t + 1] for t in org]).normalize()
    month = days.strftime('%Y-%m')
    months = sorted(set(month))
    order = ['snaive', 'lgb'] + g.KINDS
    M = {}
    for k in order:
        e = (Y - F[k]) * MW
        M[k] = {'ae': [r(np.abs(e[month == m]).sum(0), 1) for m in months],          # by hour of the forecast day
                'se': [float(round((e[month == m] ** 2).sum())) for m in months]}
    weeks = []
    for w in WEEKS:
        j0 = int(np.where(days == pd.Timestamp(w))[0][0])
        weeks.append({'first': w, 'y': r(Y[j0:j0 + 7].ravel() * MW, 0),
                      'f': {k: r(F[k][j0:j0 + 7].ravel() * MW, 0) for k in order}})
    load = {'order': order, 'names': {k: g.NAMES[k] for k in order}, 'months': months,
            'ndays': [int((month == m).sum()) for m in months], 'm': M, 'weeks': weeks}
    # the spread across seeds: single runs and the average of the first m runs
    seeds = {'seeds': g.SEEDS, 'kinds': g.SEED_KINDS, 'single': {}, 'ens': {}}
    for k in g.SEED_KINDS:
        runs = np.array([g.load_net(k, s)['F'] for s in g.SEEDS])
        seeds['single'][k] = [[round(float(np.abs(Y[month == m] - run[month == m]).sum() * MW), 1) for m in months] for run in runs]
        seeds['ens'][k] = [[round(float(np.abs(Y[month == m] - runs[:n].mean(0)[month == m]).sum() * MW), 1) for m in months]
                           for n in range(1, len(g.SEEDS) + 1)]
    return load, seeds, (days, month, months)


def export_prob(days, month, months):
    df, org, Y, Q = g.deepar_prob()
    names = ['Seasonal naive + past errors', 'LightGBM + past errors', 'DeepAR']
    M = {}
    for k in names:
        q = Q[k]
        crps = g.fm.crps_q(Y, q, g.TAUS) * MW
        b = (Y[..., None] > q).sum(-1)
        inside = (Y >= q[..., 0]) & (Y <= q[..., 18])
        M[k] = {'crps': [round(float(crps[month == m].sum()), 1) for m in months],
                'c90': [int(inside[month == m].sum()) for m in months],
                'w90': [round(float((q[..., 18] - q[..., 0])[month == m].sum() * MW), 1) for m in months],
                'pit': [np.bincount(b[month == m].ravel(), minlength=20).tolist() for m in months]}
    j0 = int(np.where(days == pd.Timestamp(g.FAN_DAY))[0][0])
    qd = Q['DeepAR']
    fan = {'first': g.FAN_DAY, 'q': r(qd[j0:j0 + 7].reshape(-1, len(g.TAUS)) * MW, 0), 'y': r(Y[j0:j0 + 7].ravel() * MW, 0),
           'paths': r(g.load_net('deepar')['paths'] * MW, 0),
           'w90h': r((qd[..., 18] - qd[..., 0]).mean(0) * MW, 2), 'n_days': int(len(Y))}
    return {'names': names, 'taus': g.TAUS.tolist(), 'm': M, 'fan': fan}


def export_bptt():
    R = g.nets('ch6_bptt', 'bptt')
    out = {}
    for tag in ('init', 'trained'):
        for k in ('rnn', 'lstm', 'gru'):
            v = R[f'{k}_{tag}'][::-1]                       # v[j]: j steps before the last hidden state
            out[f'{k}_{tag}'] = sig(v / v[0], 4)
    return out


def export_context():
    R = g.nets('ch6_context', 'context')
    return {'L': g.CONTEXTS, 'seeds': [g.SEED + s for s in range(3)], 'v': {k: r(R[k], 1) for k in ('rnn', 'lstm', 'gru')}}


def export_adding():
    out = {'names': list(g.ADD_MODELS), 'mse': {}, 'npar': {}}
    for name in g.ADD_MODELS:
        R = g.nets(g.adding_key(name), 'adding', name)
        out['iters'] = R['iters'].tolist()
        out['mse'][name] = sig(R['mse'], 5)
        out['npar'][name] = int(R['npar'])
        out['baseline'] = round(float(R['baseline']), 5)
    return out


def export_elec():
    num, (df, Z, T0, Y, F, R) = g.elec_eval()
    n, D = len(Z), g.ELEC['days']
    size = Z[:, :T0].mean(1)
    o = np.argsort(size)
    # the scales (the histogram of the slide: 30 bins of log10 of the mean load of the active customers)
    cnt, edges = np.histogram(np.log10(size[size > 0]), bins=30)
    # twelve customers ordered by size; the two of the slide are the median customer and the fifth largest
    ranks = [1, 37, 92, 148, n // 2, 222, 277, 332, 351, n - 5, n - 2, n - 1]
    cust = []
    for rk in ranks:
        i = int(o[rk])
        cust.append({'id': df.columns[i], 'size': round(float(size[i]), 1), 'rank': rk + 1,
                     'week': r(Z[i, T0 - 168:T0] / size[i], 3), 'y': r(Y[:, i].ravel(), 1),
                     'q': {v: [r(R[v][q][:, i].ravel(), 1) for q in ('q10', 'q50', 'q90')] for v in ('deepar', 'noscale')}})
    # sums by test day and by size group (smallest third, middle, largest third) of the four methods
    third = n // 3
    groups = [o[:third], o[third:n - third], o[-third:]]
    S = {}
    for k, f in F.items():
        e = (Y - f).astype(float)
        S[k] = {'ae': [[round(float(np.abs(e[d][gi]).sum()), 1) for gi in groups] for d in range(D)],
                'se': [[float(round((e[d][gi] ** 2).sum())) for gi in groups] for d in range(D)]}
    tot = {'y': [[round(float(np.abs(Y[d][gi]).sum()), 1) for gi in groups] for d in range(D)],
           'n': [int(len(gi)) * g.ELEC['H'] for gi in groups]}
    return {'hist': {'count': cnt.tolist(), 'edges': r(edges, 4)},
            'size': num['size'], 'n': int(n), 'week_first': g.day_str(df.index[T0 - 168]), 'test_first': num['test_first'],
            'cust': cust, 'pick': [ranks.index(n // 2), ranks.index(n - 5)],
            'methods': list(F), 'sums': S, 'tot': tot, 'paper': num['paper']['DeepAR'],
            'grid': R['deepar']['grid'].tolist(),
            'coverage': {v: r(R[v]['coverage'], 4) for v in ('deepar', 'noscale')},
            'cover80': {'deepar': num['m']['DeepAR']['cover80'], 'noscale': num['m']['DeepAR without scale handling']['cover80']}}


def export_m5():
    sales, cal, prices = g.g3.m5_data()
    Y, cal, price = g.g3.m5_long(sales, cal, prices)
    n, LT = Y.shape[0], g.g3.M5_TRAIN_END
    test = Y[:, LT:LT + 28]
    R = g.nets('ch6_m5', 'm5')
    Lg = g._npz6('ch6_m5_lgb', lambda: dict(zip(('mu', 'ma'), g.g4.m5_means(Y, cal, price, LT))))
    mu, ma = Lg['mu'], Lg['ma']
    rev = np.nansum(Y[:, LT - 28:LT] * np.nan_to_num(price[:, LT - 28:LT]), axis=1)
    rr = g.g4.nb_dispersion(Y, LT)
    P = {'Seasonal naive (7)': np.tile(Y[:, LT - 7:LT], 4), 'Moving average (28 days)': ma,
         'Global LightGBM (Tweedie)': mu, 'DeepAR (negative binomial)': R['mean']}
    Q = {'Empirical quantiles, last 28 days': np.repeat(np.quantile(Y[:, LT - 28:LT], g.M5_LEVELS, axis=1).T[:, None, :], 28, 1),
         'Negative binomial around the 28-day mean': g.g4.count_quantiles(ma, rr, g.M5_LEVELS),
         'Negative binomial around LightGBM': g.g4.count_quantiles(mu, rr, g.M5_LEVELS),
         'DeepAR (negative binomial)': R['Q']}
    rmsse = {k: r(g.g3.rmsse_m5(Y, v, LT), 5) for k, v in P.items()}
    spl = {k: r(g.g4.spl_m5(Y, v, LT).mean(1), 5) for k, v in Q.items()}          # mean over the nine levels
    # randomised PIT: the law around LightGBM with the draws of the lecture chart, DeepAR from its sample paths
    rng = np.random.default_rng(g.SEED)
    m_ = np.maximum(mu, 1e-6)
    RR = np.broadcast_to(rr[:, None], m_.shape)
    pp = np.where(np.isinf(RR), 1 - 1e-9, RR / (RR + m_))
    RR = np.where(np.isinf(RR), 1e9, RR)
    Fy, Fy1 = stats.nbinom.cdf(test, RR, pp), stats.nbinom.cdf(test - 1, RR, pp)
    u = {'Negative binomial around LightGBM': Fy1 + rng.random(test.shape) * (Fy - Fy1), 'DeepAR (negative binomial)': R['pit']}
    vol = Y[:, LT - 364:LT].mean(1)
    o = np.argsort(vol)
    half = n // 2
    grp = [o[:half], o[half:]]                                   # slower-selling and faster-selling half
    pit = {k: {str(b): [np.histogram(v[gi], bins=b, range=(0, 1))[0].tolist() for gi in grp] for b in (5, 10, 20)}
           for k, v in u.items()}
    return {'rmsse': rmsse, 'spl': spl, 'rev': r(rev, 2), 'pit': pit, 'half': [int(len(gi)) for gi in grp]}


if __name__ == '__main__':
    load, seeds, (days, month, months) = export_load()
    D = {'load': load, 'seeds': seeds, 'prob': export_prob(days, month, months), 'bptt': export_bptt(),
         'context': export_context(), 'adding': export_adding(), 'elec': export_elec(), 'm5': export_m5(),
         'tcn': dict(g.TCN)}
    s = json.dumps(D, separators=(',', ':'))
    with open(OUT, 'w') as fh:
        fh.write('// Data of the interactive page of Chapter 6, written by Quantlets/Ch_06/export_interactive.py\n')
        fh.write('window.CH6_DATA = ' + s + ';\n')
    print('wrote', OUT, f'{len(s) / 1e6:.2f} MB')
