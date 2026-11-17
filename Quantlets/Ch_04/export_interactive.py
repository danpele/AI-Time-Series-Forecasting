"""
export_interactive.py -- data of the interactive page of Chapter 4 (AITS): interactive/ch4_data.js
==================================================================================================
Calls the chapter's own functions (generate_all_charts.py) and exports what the page needs:
  * gbr    -- PIT value, CRPS and width of the 90% interval of every simulated case of the four forecasters;
  * load   -- monthly sums of the scores of the six methods (CRPS, pinball by level, coverage, widths, interval score,
              reliability and PIT counts, CRPS by hour, crossings before sorting), so the page can score any span of months;
  * fan    -- the 19 sorted quantiles of quantile LightGBM and the load for four weeks (the week of the slide first);
  * paths  -- thirty sample paths of each kind for the seven days of the fan week; monthly sums of the path scores;
  * m5     -- the SPL of every product, level and count law, the revenue weights and the randomised PIT counts.
Run:  python3 Quantlets/Ch_04/export_interactive.py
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

OUT = os.path.join(HERE, '..', '..', 'interactive', 'ch4_data.js')
WEEKS = [g.FAN_DAY, '2026-01-12', '2026-04-06', '2026-07-13']    # Monday of each week (fan chart first)


def r(x, d):
    return np.round(np.asarray(x, float), d).tolist()


def export_gbr():
    y, F, f, (mu, tau, delta, sig) = g.gbr_sim()
    out = {'names': list(F), 'pit': [], 'crps': [], 'w90': []}
    for nm in F:
        lo, hi = g._quantile_num(F[nm], 0.05), g._quantile_num(F[nm], 0.95)
        out['pit'].append(r(F[nm](y), 4))
        out['crps'].append(r(g._crps_num(y, F[nm]), 4))
        out['w90'].append(r(np.broadcast_to(hi - lo, y.shape), 3))      # constant for the climatological forecaster
    return out


def export_load():
    out, (df, y, org, Qs, Y, P, nets, org_all, crps) = g.load_eval()
    _, _, _, Q, _, _, _, _ = g.load_forecasts()
    days = pd.DatetimeIndex([df.index[t + 1] for t in org]).normalize()
    month = days.strftime('%Y-%m')
    months = sorted(set(month))
    MW = 1000.0
    M = {}
    for k in g.METHODS:
        q = Qs[k]
        lo, hi, l5, h5 = q[..., 0], q[..., 18], q[..., 4], q[..., 14]
        if k.startswith('Network'):
            d = 'normal' if 'Gaussian' in k else 't'
            L = stats.norm(nets['normal_mu'], nets['normal_sc']) if d == 'normal' else stats.t(nets['t_nu'], nets['t_mu'], nets['t_sc'])
            pb = np.minimum((L.cdf(Y) * 20).astype(int), 19)
        else:
            pb = g._pit_bins(Y, q)
        rows = {'crps': [], 'pin': [], 'c90': [], 'c50': [], 'w90': [], 'is90': [], 'rel': [], 'pit': [], 'hour': [], 'n': []}
        for m in months:
            s = month == m
            yy = Y[s]
            rows['crps'].append(float(crps[k][s].sum()))
            rows['pin'].append(r([fm_pin(yy, q[s][..., j], a) * MW for j, a in enumerate(g.TAUS)], 2))
            rows['c90'].append(int(np.sum((yy >= lo[s]) & (yy <= hi[s]))))
            rows['c50'].append(int(np.sum((yy >= l5[s]) & (yy <= h5[s]))))
            rows['w90'].append(float(np.sum(hi[s] - lo[s]) * MW))
            rows['is90'].append(float(g.fm.interval_score(yy, lo[s], hi[s], 0.1).sum() * MW))
            rows['rel'].append([int(np.sum(yy <= q[s][..., j])) for j in range(len(g.TAUS))])
            rows['pit'].append(np.bincount(pb[s].ravel(), minlength=20).tolist())
            rows['hour'].append(r(crps[k][s].sum(0), 1))
            rows['n'].append(int(yy.size))
        M[k] = {kk: (r(v, 1) if kk in ('crps', 'w90', 'is90') else v) for kk, v in rows.items()}
    cross = {k: [np.any(np.diff(Q[k], axis=-1) < 0, axis=-1)[month == m].sum(0).tolist() for m in months]
             for k in ['Linear quantile regression', 'Quantile LightGBM']}
    ndays = [int((month == m).sum()) for m in months]
    # fan chart: four weeks
    fan = []
    for w in WEEKS:
        j0 = int(np.where(days == pd.Timestamp(w))[0][0])
        fan.append({'first': w, 'q': r(Qs['Quantile LightGBM'][j0:j0 + 7].reshape(-1, 19) * MW, 0),
                    'y': r(Y[j0:j0 + 7].ravel() * MW, 0)})
    return {'methods': g.METHODS, 'months': months, 'ndays': ndays, 'taus': g.TAUS.tolist(), 'm': M, 'cross': cross,
            'fan': fan}


def fm_pin(y, q, a):
    return float(g.fm.pinball(y, q, a).sum())


def export_paths():
    o, keep = g._paths_run()
    month = pd.DatetimeIndex(o['days']).strftime('%Y-%m')
    months = sorted(set(month))
    agg = {}
    for nm, A in o['per_day'].items():
        agg[nm] = {'es': [float(A[month == m, 0].sum()) for m in months], 'vs': [float(A[month == m, 1].sum()) for m in months],
                   'cov': [int(A[month == m, 2].sum()) for m in months], 'wid': [float(A[month == m, 3].sum() * 1000) for m in months]}
    ex = {d: {'f': r(f * 1000, 0), 'y': r(yy * 1000, 0), 'ind': r(ind * 1000, 0), 'day': r(day * 1000, 0)}
          for d, (f, yy, ind, day) in sorted(g.KEEP7.items())}
    return {'months': months, 'ndays': [int((month == m).sum()) for m in months], 'agg': agg, 'ex': ex,
            'corr': o['corr_adjacent']}


def export_m5():
    sales, cal, prices = g.g3.m5_data()
    Y, cal, price = g.g3.m5_long(sales, cal, prices)
    LT = g.g3.M5_TRAIN_END
    test = Y[:, LT:LT + 28]
    mu, ma = g.m5_means(Y, cal, price, LT)
    rev = np.nansum(Y[:, LT - 28:LT] * np.nan_to_num(price[:, LT - 28:LT]), axis=1)
    rr = g.nb_dispersion(Y, LT)
    inf = np.full(len(rr), np.inf)
    Q = {'Empirical quantiles, last 28 days': np.repeat(np.quantile(Y[:, LT - 28:LT], g.M5_LEVELS, axis=1).T[:, None, :], 28, 1),
         'Poisson around the 28-day mean': g.count_quantiles(ma, inf, g.M5_LEVELS),
         'Negative binomial around the 28-day mean': g.count_quantiles(ma, rr, g.M5_LEVELS),
         'Poisson around LightGBM (Tweedie)': g.count_quantiles(mu, inf, g.M5_LEVELS),
         'Negative binomial around LightGBM (Tweedie)': g.count_quantiles(mu, rr, g.M5_LEVELS)}
    spl = {k: r(g.spl_m5(Y, v, LT), 4) for k, v in Q.items()}
    # randomised PIT counts per product (the same draws as the lecture chart)
    rng = np.random.default_rng(g.SEED)
    m_ = np.maximum(mu, 1e-6)
    pit = {}
    for k, rv in (('Poisson around LightGBM (Tweedie)', inf), ('Negative binomial around LightGBM (Tweedie)', rr)):
        if np.all(np.isinf(rv)):
            Fy, Fy1 = stats.poisson.cdf(test, m_), stats.poisson.cdf(test - 1, m_)
        else:
            RR = np.broadcast_to(rv[:, None], m_.shape)
            pp = np.where(np.isinf(RR), 1 - 1e-9, RR / (RR + m_))
            RR = np.where(np.isinf(RR), 1e9, RR)
            Fy, Fy1 = stats.nbinom.cdf(test, RR, pp), stats.nbinom.cdf(test - 1, RR, pp)
        u = Fy1 + rng.random(test.shape) * (Fy - Fy1)
        pit[k] = [np.histogram(u[i], bins=10, range=(0, 1))[0].tolist() for i in range(len(u))]
    return {'names': list(Q), 'levels': g.M5_LEVELS.tolist(), 'spl': spl, 'rev': r(rev, 2), 'pit': pit,
            'ids': sales['item_id'].tolist()}


if __name__ == '__main__':
    D = {'gbr': export_gbr(), 'load': export_load(), 'paths': export_paths(), 'm5': export_m5()}
    s = json.dumps(D, separators=(',', ':'))
    with open(OUT, 'w') as fh:
        fh.write('// Data of the interactive page of Chapter 4, written by Quantlets/Ch_04/export_interactive.py\n')
        fh.write('window.CH4_DATA = ' + s + ';\n')
    print('wrote', OUT, f'{len(s) / 1e6:.2f} MB')
