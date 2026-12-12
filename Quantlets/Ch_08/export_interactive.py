"""
export_interactive.py -- data of the interactive page of Chapter 8 (AITS): interactive/ch8_data.js
===================================================================================================
Calls the chapter's own functions (generate_all_charts.py) and reads the cached outputs of the networks (nothing is
trained here). Exported, one part per group of blocks:
  * ett      -- ETTh1 and ETTm2: daily means of the seven channels, the splits and the statistics by channel;
  * cost     -- the settings of the cost chart (the counts are computed in the browser);
  * acorr    -- the standardised oil temperature of ETTh1 around the test split (decomposition and auto-correlation
                are computed in the browser);
  * epf      -- the day-ahead prices of France and Belgium: daily means, maxima and minima, statistics by year;
  * attn     -- PatchTST on ETTh1, H = 96: one test window, its forecast, the attention between the 42 patches;
  * models   -- PatchTST, iTransformer and Autoformer on ETTh1 and ETTm2 at every horizon whose cache exists: scores,
                MSE by forecast step and by channel, the squared error of every test window (for the Diebold-Mariano
                tests), cost, the ETTm2 example forecasts and the attention between the variates of iTransformer;
  * look     -- the look-back runs of PatchTST and iTransformer and the patching and channel-independence ablation
                of PatchTST on ETTh1, H = 96 (with the squared error of every test window);
  * ch7      -- N-BEATS and N-HiTS of Chapter 7 on ETT (test MSE and MAE);
  * tftp     -- TFT on the prices: the 0.1, 0.5, 0.9 quantiles of every test day, LEAR, the naive forecast, the prices,
                the selection weights and the attention of both fits;
  * tfte     -- TFT on the UCI electricity data: pinball-loss sums by test day and origin hour (q-Risk is computed in the
                browser), the daily-origin comparison with the Chapter 6 models, the selection weights and the attention.
A part whose caches are missing is left out (or holds only the runs that exist); the page then has no block for it.
Rerun this script when the caches appear.
Run:  python3 Quantlets/Ch_08/export_interactive.py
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

OUT = os.path.join(HERE, '..', '..', 'interactive', 'ch8_data.js')
MODELS = ('patchtst', 'itrans', 'autoformer')
SETS = ('ETTh1', 'ETTm2')
TIME_TOKENS = ['hour', 'weekday', 'day', 'day of year']


def r(x, d):
    return np.round(np.asarray(x, float), d).tolist()


def f32(a):
    """Base64 of a float32 array (decoded in interactive/ch8.js)."""
    return base64.b64encode(np.ascontiguousarray(a, dtype='<f4').tobytes()).decode('ascii')


def moments(df, name):
    a = g.ROWS[name][0]
    X = df.iloc[:, 1:].values.astype(float)
    return X[:a].mean(0), X[:a].std(0)


# =============================================================================
# ETT DATA
# =============================================================================
def export_ett():
    out = {}
    for name in SETS:
        df = g.ett_frame(name)
        per = 24 if name == 'ETTh1' else 96
        cols = list(df.columns[1:])
        a, b, c = g.ROWS[name]
        X = df.iloc[:, 1:].values.astype(float)
        nd = len(X) // per
        daily = X[:nd * per].reshape(nd, per, -1).mean(1)
        parts = [(0, a), (a, b), (b, c)]
        out[name] = {'cols': cols, 'first': str(df['date'].iloc[0].date()), 'last': str(df['date'].iloc[-1].date()),
                     'n': c, 'n_tr': a, 'n_va': b - a, 'n_te': c - b,
                     'end_train': str(df['date'].iloc[a - 1].date()), 'end_val': str(df['date'].iloc[b - 1].date()),
                     'x_train': str(df['date'].iloc[a]), 'x_val': str(df['date'].iloc[b]),
                     'daily': {cc: r(daily[:, i], 3) for i, cc in enumerate(cols)},
                     'stats': {cc: {'min': float(X[:, i].min()), 'max': float(X[:, i].max()),
                                    'mean': [float(X[p:q, i].mean()) for p, q in parts]} for i, cc in enumerate(cols)}}
    return out


# =============================================================================
# COST AND AUTO-CORRELATION
# =============================================================================
def export_cost():
    W = g.worked()
    return {'L': [96, 192, 336, 512, 720, 1440], 'P': W['patch']['P'], 'S': W['patch']['S'],
            'tokens': W['itrans']['tokens_h1'], 'c': W['informer']['c']}


def export_acorr():
    df = g.ett_frame('ETTh1')
    a, b, c = g.ROWS['ETTh1']
    ot = df['OT'].values.astype(float)
    z = (ot - ot[:a].mean()) / ot[:a].std()
    lo = b - 96
    return {'z': r(z[lo:c], 5), 'row0': lo, 'b': b, 'c': c, 's0': b + 1500, 'L': 96, 'ma': 25,
            'k': int(math.log(96)), 'first': str(df['date'].iloc[lo])}


# =============================================================================
# DAY-AHEAD PRICES
# =============================================================================
def export_epf():
    df = g.epf_prices()
    D = df[['FR', 'BE']].resample('D')
    mean, mx, mn = D.mean(), D.max(), D.min()

    def stats(h):
        return {'max': {m: float(h[m].max()) for m in g.MARKETS}, 'min': {m: float(h[m].min()) for m in g.MARKETS},
                'mean': {m: float(h[m].mean()) for m in g.MARKETS},
                'corr_FR_BE': float(np.corrcoef(h['FR'], h['BE'])[0, 1]),
                'corr_c_FR': float(np.corrcoef(h['c'], h['FR'])[0, 1]),
                'corr_e_FR': float(np.corrcoef(h['e'], h['FR'])[0, 1]),
                'n_hours': int(len(h)), 'max_day': {m: str(h[m].idxmax().date()) for m in g.MARKETS}}
    years = sorted(set(df.index.year))
    return {'first': str(mean.index[0].date()), 'n_days': int(len(mean)),
            'mean': {m: r(mean[m], 2) for m in g.MARKETS}, 'max': {m: r(mx[m], 2) for m in g.MARKETS},
            'min': {m: r(mn[m], 2) for m in g.MARKETS}, 'years': years,
            'stats': dict({'all': stats(df)}, **{str(y): stats(df.loc[str(y)]) for y in years}),
            'test': {m: float(df[m]['2015':'2016'].mean()) for m in g.MARKETS}}


# =============================================================================
# PatchTST, iTransformer, Autoformer
# =============================================================================
def export_attn():
    c = g.cache(g.ett_key('ETTh1', 'patchtst', 96))
    if c is None:
        return None
    df = g.ett_frame('ETTh1')
    mu, sd = moments(df, 'ETTh1')
    io = list(df.columns[1:]).index('OT')
    s0, L = int(c['ex_start']), int(c['L'])
    A = c['attn'][io]                                     # (heads, 42, 42): the example window, OT channel
    return {'start': str(df['date'].iloc[s0]), 'L': L, 'H': 96, 'P': 16, 'S': 8,
            'obs': r(df['OT'].values[s0 - L:s0 + 96], 3), 'ex': r(mu[io] + sd[io] * c['ex'][io], 3),
            'mean': r(c['attn_mean'], 5), 'heads': [r(h, 5) for h in A], 'win': r(A.mean(0), 5)}


def export_models():
    out, ex = {}, {}
    frames = {d: g.ett_frame(d) for d in SETS}
    for d in SETS:
        df = frames[d]
        mu, sd = moments(df, d)
        X = df.iloc[:, 1:].values.astype(float)
        for m in MODELS:
            for h in g.ETT_H:
                c = g.cache(g.ett_key(d, m, h))
                if c is None:
                    continue
                k = f'{d}_{m}_{h}'
                out[k] = {'mse': float(c['test_mse']), 'mae': float(c['test_mae']), 'val': float(c['val_mse']),
                          'mse_h': r(c['mse_h'], 5), 'mse_c': r(c['mse_c'], 5), 'npar': int(c['npar']),
                          'secs': float(c['secs']), 'epochs': int(c['epochs']), 'best': int(c['best_epoch']),
                          'L': int(c['L']), 'n_w': int(len(c['se_w'])), 'se_w': f32(c['se_w']),
                          'start': str(df['date'].iloc[int(c['ex_start'])])}
                if m == 'itrans' and 'attn' in c:
                    out[k]['attn'] = r(c['attn'], 4)
                if d == 'ETTm2':                           # example forecasts of the ETTm2 test window
                    s0 = int(c['ex_start'])
                    ex[k] = {'s0': s0, 'f': [r(mu[i] + sd[i] * c['ex'][i], 3) for i in range(X.shape[1])]}
                    ok = f'{d}_{h}'
                    if ok not in ex:
                        ex[ok] = {'s0': s0, 'start': str(df['date'].iloc[s0]), 'back': 336,
                                  'obs': [r(X[s0 - 336:s0 + h, i], 3) for i in range(X.shape[1])]}
    if not out:
        return None
    return {'h': g.ETT_H, 'm': out, 'ex': ex, 'cols': list(frames['ETTh1'].columns[1:]),
            'tokens': list(frames['ETTh1'].columns[1:]) + TIME_TOKENS,
            'pub': {k: {str(h): list(v) for h, v in d_.items()} for k, d_ in g.PUB.items()}}


def export_look():
    out = {}
    for m in ('patchtst', 'itrans'):
        for L in g.LOOKBACK[m]:
            c = g.cache(g.ett_key('ETTh1', m, 96, L))
            if c is not None:
                out[f'{m}_{L}'] = {'mse': float(c['test_mse']), 'mae': float(c['test_mae']), 'mse_h': r(c['mse_h'], 5),
                                   'secs': float(c['secs']), 'npar': int(c['npar']), 'epochs': int(c['epochs']),
                                   'se_w': f32(c['se_w'])}
    abl = {}
    for k, name in (('pci', g.ett_key('ETTh1', 'patchtst', 96)), ('nopatch', 'ch8_abl_nopatch'), ('mix', 'ch8_abl_mix'),
                    ('none', 'ch8_abl_none')):
        c = g.cache(name)
        if c is not None:
            abl[k] = {'mse': float(c['test_mse']), 'mae': float(c['test_mae']), 'secs': float(c['secs']),
                      'npar': int(c['npar']), 'se_w': f32(c['se_w'])}
    if not out:
        return None
    return {'L': g.LOOKBACK['patchtst'], 'm': out, 'abl': abl}


def export_ch7():
    out = {}
    for d in SETS:
        for m in ('nbeats', 'nhits'):                       # the Chapter 7 models of the comparison chart
            ks = [f'ch7_ett_{d}_{m}_{h}' for h in g.ETT_H]
            if g.have(*ks, ch=7):
                cs = [g.cache(k, ch=7) for k in ks]
                out[f'{m}_{d}'] = {'mse': [float(np.mean(c['test_mse'])) for c in cs],
                                   'mae': [float(np.mean(c['test_mae'])) for c in cs]}
    return out


# =============================================================================
# TFT ON THE PRICES
# =============================================================================
def export_tftp():
    if not g.have(*[f'ch8_tft_epf_{y}' for y in g.EPF_YEARS]):
        return None
    days, Y, Q, FL, FS = g.epf_forecasts()
    rs = {y: g.cache(f'ch8_tft_epf_{y}') for y in g.EPF_YEARS}
    known = [g.KNOWN[str(k)] for k in rs[g.EPF_YEARS[0]]['known']]
    out = {'days': [str(d.date()) for d in days], 'markets': g.MARKETS, 'quant': list(g.QUANT),
           'Y': {}, 'q10': {}, 'q50': {}, 'q90': {}, 'lear': {}, 'naive': {},
           'past': known + ['Price'], 'future': known, 'fit': {}}
    for j, m in enumerate(g.MARKETS):
        out['Y'][m] = r(Y[:, j].ravel(), 2)
        for qi, k in enumerate(('q10', 'q50', 'q90')):
            out[k][m] = r(Q[:, j, :, qi].ravel(), 4)
        out['lear'][m] = r(FL[:, j].ravel(), 4)
        out['naive'][m] = r(FS[:, j].ravel(), 4)
    for y, c in rs.items():
        out['fit'][str(y)] = {'w_h': r(c['w_h'], 5), 'w_f': r(c['w_f'], 5), 'att': r(c['att'], 6),
                              'epochs': int(len(c['hist'])), 'best': int(np.argmin(c['hist']) + 1),
                              'npar': int(c['npar'])}
    return out


# =============================================================================
# TFT ON THE ELECTRICITY DATA
# =============================================================================
def pin(Y, F, q):
    d = Y - F
    return np.maximum(q * d, (q - 1) * d)


def export_tfte():
    r_ = g.cache('ch8_tft_elec')
    if r_ is None:
        return None
    Q, Y = r_['Q'].astype(float), r_['Y'].astype(float)
    tf = r_['t_first'].astype(np.int64)
    day = tf // 24 - tf.min() // 24
    hour = tf % 24
    nd = int(day.max()) + 1
    S = {k: np.zeros((nd, 24)) for k in ('p10', 'p50', 'p90', 'absy', 'inside', 'n')}
    P = {'p10': pin(Y, Q[..., 0], 0.1).sum(1), 'p50': pin(Y, Q[..., 1], 0.5).sum(1), 'p90': pin(Y, Q[..., 2], 0.9).sum(1),
         'absy': np.abs(Y).sum(1), 'inside': ((Y >= Q[..., 0]) & (Y <= Q[..., 2])).sum(1), 'n': np.full(len(Y), Y.shape[1])}
    for k, v in P.items():
        np.add.at(S[k], (day, hour), v)
    t0 = pd.Timestamp('2011-01-01')
    out = {'nd': nd, 'first': str((pd.Timestamp(int(tf.min()), unit='h')).date()),
           'n_ids': int(len(np.unique(r_['ids']))), 'n_windows': int(len(Y)),
           'sums': {k: r(v, 4) for k, v in S.items()}, 'pub': {k: list(v) for k, v in g.PUB_TFT.items()},
           'test_first': str((t0 + pd.Timedelta(days=1339)).date()), 'test_last': str((t0 + pd.Timedelta(days=1345)).date()),
           'att': r(r_['att'], 6), 'w_h': r(r_['w_h'], 5), 'w_f': r(r_['w_f'], 5),
           'past': ['Hour of day', 'Day of week', 'Time index', 'Power usage'],
           'future': ['Hour of day', 'Day of week', 'Time index'],
           'epochs': int(len(r_['hist'])), 'best': int(np.argmin(r_['hist']) + 1)}
    # daily origins at 00:00: the protocol of Chapter 6 (as fig_tft_elec)
    sel = hour == 0
    ids, dd = r_['ids'][sel], (tf[sel] - tf[sel].min()) // 24
    Yd, Qd = Y[sel], Q[sel]
    nd0 = int(dd.max()) + 1
    agg = lambda v: [float(v[dd == i].sum()) for i in range(nd0)]          # noqa: E731
    daily = {'absy': agg(np.abs(Yd).sum(1)), 'TFT|p50': agg(pin(Yd, Qd[..., 1], 0.5).sum(1)),
             'TFT|p90': agg(pin(Yd, Qd[..., 2], 0.9).sum(1))}
    dp, lg = g.cache('ch6_elec_deepar', ch=6), g.cache('ch6_elec_lgb', ch=6)
    if dp is not None:
        el = pd.read_csv(os.path.join(g.DATA_DIR, 'electricity', 'uci_electricity_hourly_2014.csv.gz'),
                         index_col='time', parse_dates=True)
        Z = el.values.T
        T0 = int(np.searchsorted(el.index, pd.Timestamp('2014-09-01')))
        idx = T0 + 24 * dd[:, None] + np.arange(24)[None, :]
        Y6 = Z[ids[:, None], idx]
        daily['DeepAR|p50'] = agg(pin(Y6, dp['q50'][dd, ids], 0.5).sum(1))
        daily['DeepAR|p90'] = agg(pin(Y6, dp['q90'][dd, ids], 0.9).sum(1))
        if lg is not None:
            daily['LightGBM|p50'] = agg(pin(Y6, lg['F'][dd, ids], 0.5).sum(1))
        daily['Seasonal naive|p50'] = agg(pin(Y6, Z[ids[:, None], idx - 168], 0.5).sum(1))
        daily['absy6'] = agg(np.abs(Y6).sum(1))
    out['daily'] = daily
    out['n_daily'] = int(sel.sum())
    return out


if __name__ == '__main__':
    D = {'ett': export_ett(), 'cost': export_cost(), 'acorr': export_acorr(), 'epf': export_epf(), 'ch7': export_ch7()}
    for k, f in (('attn', export_attn), ('models', export_models), ('look', export_look), ('tftp', export_tftp),
                 ('tfte', export_tfte)):
        v = f()
        if v is not None:
            D[k] = v
        else:
            print(f'{k}: caches missing, left out')
    if 'models' in D:
        print('ETT runs exported:', ', '.join(sorted(D['models']['m'])))
    s = json.dumps(D, separators=(',', ':'))
    with open(OUT, 'w') as fh:
        fh.write('// Data of the interactive page of Chapter 8, written by Quantlets/Ch_08/export_interactive.py\n')
        fh.write('window.CH8_DATA = ' + s + ';\n')
    print('wrote', OUT, f'{len(s) / 1e6:.2f} MB')
