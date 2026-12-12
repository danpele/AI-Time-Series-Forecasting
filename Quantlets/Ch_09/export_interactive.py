"""
export_interactive.py -- data of the interactive page of Chapter 9 (AITS): interactive/ch9_data.js
===================================================================================================
Calls the chapter's own functions (generate_all_charts.py) and reads the cached outputs of the trained models (nothing
is trained here). Exported, one part per group of blocks:
  * ett     -- ETTh1 and ETTm2: daily means of the seven channels, the splits and the mean of each split;
  * lin     -- Linear, NLinear, DLinear and RLinear at L = 336: the test MSE and MAE of every seed, Table 2;
  * base    -- Repeat, the seasonal naive forecast and the closed-form least-squares maps (OLS, OLS-N);
  * debate  -- the Autoformer of Chapter 8 on ETTm2;
  * dec     -- the standardised oil temperature of ETTh1 around the test split and the two weight matrices of the
               seed-2021 DLinear (H = 96) with its bias, recovered from the cached forecast (forecasts of any window are
               computed in the browser);
  * fft     -- the seven standardised ETTh1 channels of the test split (spectra and folds computed in the browser);
  * tsm     -- TSMixer: every seed, without RevIN, Table 3;
  * tnet    -- TimesNet: scores with the test batches 256, 32 and 1, Table 13 with its DLinear column;
  * look    -- DLinear and NLinear against the look-back window;
  * drop    -- the squared error of every test window on ETTh1 (drop-last scores computed in the browser), Table 2 of
               Qiu et al. (2024);
  * wth     -- the Weather data: the variables with -9999 codes (training part at full resolution, the year hourly),
               the test MSE of each variable of least squares and DLinear with the codes kept and interpolated;
  * all     -- every model of Chapters 7 to 9: test MSE and MAE, the squared error of every test window (Diebold-Mariano
               tests computed in the browser), weights and minutes;
  * ex      -- ETTm2, H = 336: the forecasts of four models for the example window, all seven channels.
A part whose caches are missing is left out (or holds only the runs that exist); the page then has no block for it.
Rerun this script when the caches appear.
Run:  python3 Quantlets/Ch_09/export_interactive.py
"""

import base64
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_all_charts as g                       # noqa: E402

OUT = os.path.join(HERE, '..', '..', 'interactive', 'ch9_data.js')
SETS = g.DATASETS
H = g.ETT_H


def r(x, d):
    return np.round(np.asarray(x, float), d).tolist()


def f32(a):
    """Base64 of a float32 array (decoded in interactive/ch9.js)."""
    return base64.b64encode(np.ascontiguousarray(a, dtype='<f4').tobytes()).decode('ascii')


def runs(d, m, h, L=None):
    return g.seed_runs(d, m, h, L)


# =============================================================================
# DATA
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
        mu, sd = X[:a].mean(0), X[:a].std(0)
        dt = lambda i: str(df['date'].iloc[i])                       # noqa: E731
        out[name] = {'cols': cols, 'first': dt(0)[:10], 'n_tr': a, 'n_va': b - a, 'n_te': c - b, 'n': c,
                     'seg': [[dt(lo), dt(hi - 1)] for lo, hi in parts], 'x_train': dt(a), 'x_val': dt(b),
                     'daily': {cc: r(daily[:, i], 3) for i, cc in enumerate(cols)},
                     'mean': {cc: [float(X[p:q, i].mean()) for p, q in parts] for i, cc in enumerate(cols)},
                     'mu': mu.tolist(), 'sd': sd.tolist()}
    return out


# =============================================================================
# LINEAR MODELS, BASELINES, AUTOFORMER
# =============================================================================
def export_lin():
    out = {}
    for m in g.LIN_MODELS:
        for d in SETS:
            for h in H:
                rs = runs(d, m, h)
                if not rs:
                    continue
                row = {'mse': [float(x['test_mse']) for x in rs], 'mae': [float(x['test_mae']) for x in rs],
                       'd32': [g.drop_last(x['se_w'], 32) for x in rs], 'npar': int(rs[0]['npar'])}
                if f'{m}_{d}' in g.PUB:
                    row['pub'] = list(g.PUB[f'{m}_{d}'][h])
                out[f'{m}_{d}_{h}'] = row
    return out


def export_base():
    out = {}
    for d in SETS:
        b = g.cache(f'ch9_base_{d}')
        if b is None:
            continue
        for h in H:
            out[f'{d}_{h}'] = {k: [float(b[f'{k}_{h}_mse']), float(b[f'{k}_{h}_mae'])]
                               for k in ('ols', 'olsn', 'repeat', 'snaive')}
            if f'repeat_{d}' in g.PUB:
                out[f'{d}_{h}']['pub_repeat'] = list(g.PUB[f'repeat_{d}'][h])
    return out


def export_debate():
    rs = [g.get('ETTm2', 'autoformer', h) for h in H]
    if any(x is None for x in rs):
        return None
    return {'autoformer': {str(h): [float(x['test_mse']), float(x['test_mae'])] for h, x in zip(H, rs)}}


# =============================================================================
# DLinear WINDOW, WEIGHTS AND THE FFT WINDOW
# =============================================================================
def export_dec():
    rr = g.get('ETTh1', 'dlinear', 96)
    if rr is None or 'W_s' not in rr:
        return None
    Z, df = g.standardised('ETTh1')
    a, b, c = g.ROWS['ETTh1']
    L = 336
    s0 = int(rr['ex_start'])
    Ws, Wt = rr['W_s'].astype(float), rr['W_t'].astype(float)
    # bias of the two linear maps (shared by the channels): the cached forecast minus the two weighted parts
    bias = []
    for ci in range(7):
        x = Z[ci, s0 - L:s0]
        t = g.moving_average(x, 25)
        bias.append(rr['ex'][ci] - Ws @ (x - t) - Wt @ t)
    bias = np.array(bias)
    lo = b - L
    return {'z': r(Z[-1, lo:c], 5), 'row0': lo, 'b': b, 'c': c, 's0': s0, 'L': L, 'H': 96,
            'first': str(df['date'].iloc[lo]), 'Ws': f32(Ws), 'Wt': f32(Wt), 'bias': r(bias.mean(0), 6),
            'bias_spread': float(bias.std(0).max()), 'ex': r(rr['ex'][-1], 5)}


def export_fft():
    Z, df = g.standardised('ETTh1')
    a, b, c = g.ROWS['ETTh1']
    lo = b - 96
    return {'Z': [r(Z[i, lo:c], 4) for i in range(7)], 'row0': lo, 'b': b, 'c': c, 's0': b + 24 * 30,
            'first': str(df['date'].iloc[lo]), 'cols': list(df.columns[1:])}


# =============================================================================
# TSMixer AND TimesNet
# =============================================================================
def export_tsm():
    out = {}
    for d in SETS:
        for h in H:
            rs = runs(d, 'tsmixer', h)
            if not rs:
                continue
            nr = g.get(d, 'tsmixer_norev', h)
            out[f'{d}_{h}'] = {'mse': [float(x['test_mse']) for x in rs], 'mae': [float(x['test_mae']) for x in rs],
                               'pub': list(g.PUB[f'tsmixer_{d}'][h]), 'hp': list(g.TSM_HP[d][h]),
                               'npar': int(rs[0]['npar']), 'ep': float(np.mean([int(x['epochs']) for x in rs])),
                               'min': float(np.mean([float(x['secs']) for x in rs])) / 60,
                               'norev': None if nr is None else [float(nr['test_mse']), float(nr['test_mae'])]}
    return out or None


def export_tnet():
    out = {}
    for d in SETS:
        for h in H:
            x = g.get(d, 'timesnet', h)
            if x is None:
                continue
            out[f'{d}_{h}'] = {'mse': float(x['test_mse']), 'mae': float(x['test_mae']),
                               'b32': [float(x['test_mse_b32']), float(x['test_mae_b32'])],
                               'b1': [float(x['test_mse_b1']), float(x['test_mae_b1'])],
                               'pub': list(g.PUB[f'timesnet_{d}'][h]), 'pub_dl96': list(g.PUB[f'dlinear96_{d}'][h]),
                               'npar': int(x['npar']), 'ep': int(x['epochs']), 'min': float(x['secs']) / 60}
    return out or None


# =============================================================================
# LOOK-BACK AND DROP-LAST
# =============================================================================
def export_look():
    out = {'L': g.LOOKBACK_L, 'm': {}}
    for m, hs in g.LOOKBACK.items():
        for d in SETS:
            for h in hs:
                v = [g.get(d, m, h, Lb) for Lb in g.LOOKBACK_L]
                if all(x is not None for x in v):
                    out['m'][f'{m}_{d}_{h}'] = [float(x['test_mse']) for x in v]
    for d in SETS:
        for h in H:
            out.setdefault('pub96', {})[f'{d}_{h}'] = g.PUB[f'dlinear96_{d}'][h][0]
    return out if out['m'] else None


DROP_MODELS = ['dlinear', 'nlinear', 'tsmixer', 'timesnet', 'patchtst', 'itrans']


def export_drop():
    out = {'models': {}, 'tfb': g.PUB_TFB, 'batches': g.BATCHES}
    for h in H:
        for m in DROP_MODELS:
            x = g.get('ETTh1', m, h)
            if x is not None:
                out['models'][f'{m}_{h}'] = f32(x['se_w'])
    return out


# =============================================================================
# WEATHER
# =============================================================================
def export_wth():
    b, bc = g.cache('ch9_base_Weather'), g.cache('ch9_base_WeatherClean')
    if b is None or bc is None:
        return None
    df = pd.read_csv(os.path.join(g.DATA_DIR, 'weather', 'mpi_roof_2020.csv.gz'))
    X = df.iloc[:, 1:]
    cols = list(X.columns)
    N = len(df)
    n_tr = int(0.7 * N)
    t = pd.to_datetime(df['Date Time'], format='%d.%m.%Y %H:%M:%S')
    vars_ = [c for c in cols if (X[c] <= -9998).any()]
    out = {'N': N, 'n_tr': n_tr, 'n_te': int(0.2 * N), 'cols': cols, 'vars': vars_, 'first': str(t.iloc[0]),
           'last': str(t.iloc[-1]), 'series': {}, 'mse': {}, 'pub': {str(h): g.PUB['dlinear_Weather'][h][0] for h in H}}
    hour = (np.arange(N) // 6)
    for c in vars_:
        v = X[c].values.astype(float)
        cl = X[c].mask(X[c] <= -9998).interpolate(limit_direction='both').values
        # one value per hour: the smallest of the six records (a -9999 code stays visible), the interpolated mean
        raw_h = pd.Series(v).groupby(hour).min().values
        cl_h = pd.Series(cl).groupby(hour).mean().values
        out['series'][c] = {'raw_h': r(raw_h, 2), 'clean_h': r(cl_h, 2), 'train': f32(v[:n_tr]),
                            'codes': int((X[c] <= -9998).sum()), 'codes_train': int((X[c].iloc[:n_tr] <= -9998).sum())}
    out['t0'] = str(t.iloc[0].floor('h'))
    for h in H:
        row = {'ols': [r(b[f'ols_{h}_mse_c'], 5), r(bc[f'ols_{h}_mse_c'], 5)],
               'ols_all': [float(b[f'ols_{h}_mse']), float(bc[f'ols_{h}_mse'])],
               'repeat_all': [float(b[f'repeat_{h}_mse']), float(bc[f'repeat_{h}_mse'])]}
        dl = [g.get(v, 'dlinear', h) for v in ('Weather', 'WeatherClean')]
        if all(x is not None for x in dl):
            row['dlinear'] = [r(x['mse_c'], 5) for x in dl]
            row['dlinear_all'] = [float(x['test_mse']) for x in dl]
        out['mse'][str(h)] = row
    out['dl'] = all('dlinear' in v for v in out['mse'].values())
    return out


# =============================================================================
# ALL MODELS AND THE EXAMPLE
# =============================================================================
SE_MODELS = ['olsn', 'nlinear', 'dlinear', 'tsmixer', 'timesnet', 'patchtst', 'itrans', 'autoformer']


def export_all():
    out = {'models': g.ALL, 'mse': {}, 'mae': {}, 'se': {}, 'cost': {}}
    for d in SETS:
        for m in g.ALL:
            v = [g.mse_of(d, m, h) for h in H]
            a = [g.mse_of(d, m, h, 'test_mae') for h in H]
            if any(x is None for x in v):
                continue
            out['mse'][f'{m}_{d}'] = v
            out['mae'][f'{m}_{d}'] = a
        b = g.cache(f'ch9_base_{d}')
        for h in H:
            for m in SE_MODELS:
                if m == 'olsn':
                    se = b[f'olsn_{h}_se_w'] if b is not None else None
                else:
                    rs = runs(d, m, h)
                    se = np.mean([x['se_w'] for x in rs], 0) if rs else None
                if se is not None:
                    out['se'][f'{m}_{d}_{h}'] = f32(se)
            for m in SE_MODELS[1:] + ['nhits', 'tide']:
                rs = runs(d, m, h)
                if rs:
                    out['cost'][f'{m}_{d}_{h}'] = [int(np.asarray(rs[0]['npar']).ravel()[0]),
                                                   float(np.mean([np.mean(q['secs']) for q in rs])) / 60]
    return out


def export_ex():
    ms = ['dlinear', 'tsmixer', 'timesnet', 'patchtst']
    rs = {m: g.get('ETTm2', m, 336) for m in ms}
    if rs['dlinear'] is None:
        return None
    Z, df = g.standardised('ETTm2')
    X = df.iloc[:, 1:].values.astype(float)
    a = g.ROWS['ETTm2'][0]
    mu, sd = X[:a].mean(0), X[:a].std(0)
    s0 = int(rs['dlinear']['ex_start'])
    out = {'start': str(df['date'].iloc[s0 - 192]), 'origin': str(df['date'].iloc[s0]), 'cols': list(df.columns[1:]),
           'obs': [r(X[s0 - 192:s0 + 336, i], 3) for i in range(7)], 'f': {}}
    for m, x in rs.items():
        if x is not None and int(x['ex_start']) == s0:
            out['f'][m] = [r(mu[i] + sd[i] * x['ex'][i], 3) for i in range(7)]
    return out


if __name__ == '__main__':
    D = {'ett': export_ett(), 'lin': export_lin(), 'base': export_base(), 'pub': {k: {str(h): list(v) for h, v in dd.items()}
                                                                              for k, dd in g.PUB.items()}}
    for k, f in (('debate', export_debate), ('dec', export_dec), ('fft', export_fft), ('tsm', export_tsm),
                 ('tnet', export_tnet), ('look', export_look), ('drop', export_drop), ('wth', export_wth),
                 ('all', export_all), ('ex', export_ex)):
        v = f()
        if v is not None:
            D[k] = v
        else:
            print(f'{k}: caches missing, left out')
    s = json.dumps(D, separators=(',', ':'))
    with open(OUT, 'w') as fh:
        fh.write('// Data of the interactive page of Chapter 9, written by Quantlets/Ch_09/export_interactive.py\n')
        fh.write('window.CH9_DATA = ' + s + ';\n')
    print('wrote', OUT, f'{len(s) / 1e6:.2f} MB')
