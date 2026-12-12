"""
ch10_fm.py -- zero-shot forecasts of the time series foundation models of Chapter 10 (AITS)
==========================================================================================
Pretrained weights only from the official Hugging Face repositories of the authors, revisions pinned in MODELS.
Every task caches its result in Quantlets/Ch_10/cache (one file per model and task), so that a stopped run resumes;
generate_all_charts.py only reads the caches.
  * ser <model> <series>   seven real series, rolling origins fixed in advance (SERIES), context up to 2048 values;
                           quantile forecasts at the levels 0.1, ..., 0.9.
  * stat <series>          the statistical benchmarks of Chapter 2 on the same origins (statsforecast): seasonal
                           naive, AutoETS, AutoTheta, AutoARIMA, with predictive quantiles from their intervals.
  * ctx <model> <series>   context-length study: the same origins with the last L values only, L in CTX_L.
  * ett <model> <data>     ETTh1 and ETTm2 with the protocol of Chapters 7-9 (first 14,400 / 57,600 rows, 12/4/4
                           months, scores on data standardised with the training moments), context 512, horizons
                           96-720, every ETT_STRIDE-th rolling test window.
  * b2 <model> <dataset>   Chronos Benchmark II (Ansari et al. 2024, zero-shot datasets): the last H values of every
                           series, WQL and MASE as in the evaluation script of the Chronos repository.
  * all [kind ...]         every task whose cache is missing.
Models: Chronos-Bolt tiny/mini/small/base and Chronos-T5 small (chronos-forecasting), TimesFM 2.5 (timesfm), Moirai 2.0
small (uni2ts, through moirai_runner.py in its own environment: MOIRAI_PY).
Run:  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_10/ch10_fm.py all
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import subprocess
import sys
import tempfile
import time
import warnings

os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np                                                  # noqa: E402
import pandas as pd                                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(HERE, 'cache')
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
MOIRAI_PY = os.environ.get('MOIRAI_PY', '/opt/anaconda3/envs/tsfm311/bin/python')

TAUS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
# key: (display name, library, Hugging Face repository, revision (commit), licence on the model page, parameters)
MODELS = {
    'bolt_tiny': ('Chronos-Bolt tiny', 'chronos', 'amazon/chronos-bolt-tiny', 'a0e552de83495b5c28c14c71c374f3e33280b340', 'Apache 2.0'),
    'bolt_mini': ('Chronos-Bolt mini', 'chronos', 'amazon/chronos-bolt-mini', '251268337516a88e253628c43e1d26ec577b376b', 'Apache 2.0'),
    'bolt_small': ('Chronos-Bolt small', 'chronos', 'amazon/chronos-bolt-small', '772f3d25d38aec6d914c8949dab4462e2d46f5d8', 'Apache 2.0'),
    'bolt_base': ('Chronos-Bolt base', 'chronos', 'amazon/chronos-bolt-base', '5d9f166d69f47aef3401367a7b842e78fe97b121', 'Apache 2.0'),
    't5_small': ('Chronos-T5 small', 'chronos', 'amazon/chronos-t5-small', 'a971ba21945c4f1796b17a91fe69214b5f4ad472', 'Apache 2.0'),
    'timesfm25': ('TimesFM 2.5', 'timesfm', 'google/timesfm-2.5-200m-pytorch', '1d952420fba87f3c6dee4f240de0f1a0fbc790e3', 'Apache 2.0'),
    'moirai2': ('Moirai 2.0 small', 'moirai', 'Salesforce/moirai-2.0-R-small', '30f43ff08c8494f4943ae1521e9d4e94a0fbb389', 'CC BY-NC 4.0'),
}
MAIN = ['bolt_base', 'timesfm25', 'moirai2']               # the three models of the main comparison
BOLTS = ['bolt_tiny', 'bolt_mini', 'bolt_small', 'bolt_base']
DEVICE = {'chronos': os.environ.get('AITS_DEVICE_CHRONOS', 'mps'), 'timesfm': 'cpu', 'moirai': 'cpu'}
SEED = 2026

# =============================================================================
# THE SEVEN SERIES
# =============================================================================
# key: (name, unit, frequency, H, m, stat window, first origin, last origin, step between origins)
SERIES = {
    'ro_load': ('Romanian load', 'MW', 'hourly', 24, 24, 672, '2025-11-13', '2026-11-12', '5D'),
    'de_price': ('German-Luxembourg day-ahead price', 'EUR/MWh', 'hourly', 24, 24, 672, '2025-11-13', '2026-11-12', '5D'),
    'ett_ot': ('ETTh1 oil temperature', 'degrees C', 'hourly', 24, 24, 672, '2017-10-24', '2018-02-20', '2D'),
    'uci_elec': ('UCI electricity, client MT_002', 'kW', 'hourly', 24, 24, 672, '2014-07-01', '2014-09-07', '1D'),
    'jena_temp': ('Jena air temperature', 'degrees C', 'hourly', 24, 24, 672, '2020-04-01', '2020-12-31', '4D'),
    'm5_foods': ('M5 Walmart store CA_1, FOODS_3 unit sales', 'units', 'daily', 28, 7, 728, '2015-06-21', '2016-05-22', '7D'),
    'indpro': ('US industrial production index (INDPRO)', 'index 2017 = 100', 'monthly', 12, 12, 360, '2020-10-01', '2025-09-01', '1MS'),
}
CTX_MAX = 2048
CTX_L = [64, 128, 256, 512, 1024, 2048]


def _hourly(path, col_date='date'):
    w = pd.read_csv(path, parse_dates=[col_date]).set_index(col_date)
    y = w.stack()
    y.index = [d + pd.Timedelta(hours=int(h[1:])) for d, h in y.index]
    return y.astype(float).sort_index()


def load_series(key):
    """The series as a pandas Series with a DatetimeIndex (local time for the electricity series)."""
    if key == 'ro_load':
        return _hourly(os.path.join(ROOT, 'data', 'energy', 'ro_load_hourly.csv'))
    if key == 'de_price':
        return _hourly(os.path.join(ROOT, 'data', 'energy', 'de_price_hourly.csv'))
    if key == 'ett_ot':
        df = pd.read_csv(os.path.join(ROOT, 'data', 'ett', 'ETTh1.csv'), parse_dates=['date']).iloc[:14400]
        return pd.Series(df['OT'].values.astype(float), index=df['date'])
    if key == 'uci_elec':
        e = pd.read_csv(os.path.join(ROOT, 'data', 'electricity', 'uci_electricity_hourly_2014.csv.gz'),
                        index_col=0, parse_dates=True)
        return e['MT_002'].astype(float)
    if key == 'jena_temp':
        w = pd.read_csv(os.path.join(ROOT, 'data', 'weather', 'mpi_roof_2020.csv.gz'))
        t = pd.to_datetime(w['Date Time'], format='%d.%m.%Y %H:%M:%S')
        v = w['T (degC)'].astype(float).where(lambda s: s > -9000)
        s = pd.Series(v.values, index=t - pd.Timedelta(minutes=10))        # 00:10 ... 01:00 -> hour 00
        return s.resample('h').mean().interpolate().loc['2020-01-01':'2020-12-31 23:00']
    if key == 'm5_foods':
        s = pd.read_csv(os.path.join(ROOT, 'data', 'm5', 'm5_ca1_foods3_sales.csv'))
        dc = [c for c in s.columns if c.startswith('d_')]
        cal = pd.read_csv(os.path.join(ROOT, 'data', 'm5', 'm5_calendar.csv'), parse_dates=['date'])
        return pd.Series(s[dc].sum().values.astype(float), index=cal['date'].iloc[:len(dc)].values)
    if key == 'indpro':
        f = pd.read_csv(os.path.join(ROOT, 'data', 'fredmd', '2026-10-md.csv')).iloc[1:]
        return pd.Series(f['INDPRO'].values.astype(float), index=pd.to_datetime(f['sasdate'], format='%m/%d/%Y'))
    raise KeyError(key)


def origins(key, y):
    """Positions of the first forecast step of every origin (forecast issued at the end of the previous step)."""
    _, _, _, H, _, _, a, b, step = SERIES[key]
    days = pd.date_range(a, b, freq=step)
    pos = y.index.get_indexer(days)
    pos = pos[(pos >= 0) & (pos + H <= len(y))]
    return pos


def series_task(key):
    y = load_series(key)
    pos = origins(key, y)
    H = SERIES[key][3]
    ctx = [y.values[max(0, p - CTX_MAX):p] for p in pos]
    Y = np.stack([y.values[p:p + H] for p in pos])
    return y, pos, ctx, Y


# =============================================================================
# FOUNDATION MODELS
# =============================================================================
_LOADED = {}


def _torch():
    import torch
    torch.set_num_threads(int(os.environ.get('OMP_NUM_THREADS', '4')))
    return torch


def _chronos(key):
    torch = _torch()
    from chronos import BaseChronosPipeline
    _, _, repo, rev, _ = MODELS[key]
    return BaseChronosPipeline.from_pretrained(repo, revision=rev, device_map=DEVICE['chronos'], torch_dtype=torch.float32)


def _timesfm(C, H):
    _torch()
    import timesfm
    _, _, repo, rev, _ = MODELS['timesfm25']
    m = timesfm.TimesFM_2p5_200M_torch.from_pretrained(repo, revision=rev)
    m.compile(timesfm.ForecastConfig(max_context=C, max_horizon=int(np.ceil(H / 128) * 128), normalize_inputs=True,
                                     use_continuous_quantile_head=True, fix_quantile_crossing=True))
    return m


def forecast(key, contexts, H, C=CTX_MAX, batch=64):
    """Zero-shot forecasts (n, H, 9) at the levels TAUS from the last C values of every context."""
    lib = MODELS[key][1]
    ctx = [np.asarray(c, np.float32)[-C:] for c in contexts]
    if lib == 'moirai':
        with tempfile.TemporaryDirectory() as d:
            fi, fo = os.path.join(d, 'in.npz'), os.path.join(d, 'out.npz')
            arr = np.empty(len(ctx), dtype=object)
            arr[:] = ctx
            np.savez(fi, contexts=arr, H=H, C=C)
            subprocess.run([MOIRAI_PY, os.path.join(HERE, 'moirai_runner.py'), fi, fo], check=True)
            return np.load(fo)['Q'].astype(float)
    torch = _torch()
    out = []
    if lib == 'chronos':
        if key not in _LOADED:
            _LOADED[key] = _chronos(key)
        p = _LOADED[key]
        torch.manual_seed(SEED)
        for i in range(0, len(ctx), batch):
            with torch.no_grad():
                q, _ = p.predict_quantiles([torch.tensor(c) for c in ctx[i:i + batch]], prediction_length=H,
                                           quantile_levels=TAUS)
            out.append(np.asarray(q.cpu() if hasattr(q, 'cpu') else q, float))
    else:
        tag = ('timesfm', C, int(np.ceil(H / 128)))
        if tag not in _LOADED:
            _LOADED.clear()
            _LOADED[tag] = _timesfm(C, H)
        m = _LOADED[tag]
        for i in range(0, len(ctx), batch):
            _, qf = m.forecast(horizon=H, inputs=ctx[i:i + batch])
            out.append(np.asarray(qf, float)[:, :H, 1:])                  # column 0 is the mean
    return np.sort(np.concatenate(out), axis=-1)


# =============================================================================
# STATISTICAL BENCHMARKS OF CHAPTER 2
# =============================================================================
STATS = ['snaive', 'ets', 'theta', 'arima']
LEVELS = [20, 40, 60, 80]


def _stat_one(name, y, H, m):
    from statsforecast.models import SeasonalNaive, AutoETS, AutoTheta, AutoARIMA
    mod = {'snaive': lambda: SeasonalNaive(season_length=m), 'ets': lambda: AutoETS(season_length=m),
           'theta': lambda: AutoTheta(season_length=m), 'arima': lambda: AutoARIMA(season_length=m, approximation=True)}[name]()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        try:
            f = mod.forecast(y=np.asarray(y, float), h=H, level=LEVELS)
        except Exception:                                              # a failed fit falls back on the seasonal naive
            f = SeasonalNaive(season_length=m).forecast(y=np.asarray(y, float), h=H, level=LEVELS)
    cols = [f['lo-80'], f['lo-60'], f['lo-40'], f['lo-20'], f['mean'], f['hi-20'], f['hi-40'], f['hi-60'], f['hi-80']]
    return np.sort(np.column_stack(cols), axis=-1)


def stat_forecasts(key):
    from joblib import Parallel, delayed
    y, pos, _, _ = series_task(key)
    _, _, _, H, m, W, *_ = SERIES[key]
    out = {}
    for name in STATS:
        t0 = time.time()
        Q = Parallel(n_jobs=4)(delayed(_stat_one)(name, y.values[max(0, p - W):p], H, m) for p in pos)
        out[name] = np.stack(Q)
        out[name + '_secs'] = time.time() - t0
    return out


# =============================================================================
# ETT (protocol of Chapters 7-9)
# =============================================================================
ETT_ROWS = {'ETTh1': (8640, 11520, 14400), 'ETTm2': (34560, 46080, 57600)}
ETT_H = [96, 192, 336, 720]
ETT_L = 512
ETT_STRIDE = {'ETTh1': 7, 'ETTm2': 23}


def ett_frame(d):
    df = pd.read_csv(os.path.join(ROOT, 'data', 'ett', d + '.csv'), parse_dates=['date'])
    return df.iloc[:ETT_ROWS[d][2]]


def ett_windows(d):
    """Start rows of the scored test windows: every ETT_STRIDE-th window on the grid counted from the end of the
    training split, kept from the start of the test split on; idx = start - first test row, the position in the
    window losses of the Chapter 8-9 caches."""
    n_tr, n_va, N = ETT_ROWS[d]
    grid = n_tr + np.arange(0, N - 96 - n_tr + 1, ETT_STRIDE[d])
    starts = grid[grid >= n_va]
    return starts, starts - n_va


def ett_task(key, d):
    df = ett_frame(d)
    n_tr, n_va, N = ETT_ROWS[d]
    Y = df.iloc[:, 1:].values.astype(float).T                       # (7, N), original units
    mu, sd = Y[:, :n_tr].mean(1, keepdims=True), Y[:, :n_tr].std(1, keepdims=True)
    starts, idx = ett_windows(d)
    Hmax = max(ETT_H)
    ctx = [Y[c, s - ETT_L:s] for s in starts for c in range(7)]
    Q = forecast(key, ctx, Hmax, C=ETT_L).reshape(len(starts), 7, Hmax, len(TAUS))
    med = Q[..., 4]
    out = {'idx': idx}
    for H in ETT_H:
        ok = starts + H <= N
        z_hat = (med[ok, :, :H] - mu[None]) / sd[None]
        z = np.stack([(Y[:, s:s + H] - mu) / sd for s in starts[ok]])
        e = z - z_hat
        out[f'se_w_{H}'] = (e ** 2).mean(axis=(1, 2))
        out[f'ae_w_{H}'] = np.abs(e).mean(axis=(1, 2))
    return out


# =============================================================================
# CHRONOS BENCHMARK II (zero-shot datasets of Ansari et al. 2024)
# =============================================================================
B2_REPO, B2_REV = 'autogluon/chronos_datasets', 'eeecad0b82a8c237e212ce6f8d1abecb513e2cec'
B2 = {   # dataset: prediction length = -offset (scripts/evaluation/configs/zero-shot.yaml of the Chronos repository)
    'monash_australian_electricity': 48, 'ercot': 24, 'exchange_rate': 30, 'nn5': 56, 'monash_nn5_weekly': 8,
    'monash_weather': 30, 'monash_covid_deaths': 30, 'monash_fred_md': 12, 'monash_tourism_monthly': 24,
    'monash_tourism_quarterly': 8, 'monash_tourism_yearly': 4, 'monash_car_parts': 12, 'monash_hospital': 12,
    'monash_cif_2016': 12, 'monash_m1_yearly': 6, 'monash_m1_quarterly': 8, 'monash_m1_monthly': 18,
    'monash_m3_monthly': 18, 'monash_m3_yearly': 6, 'monash_m3_quarterly': 8,
}
SEASON = {'S': 3600, 'T': 1440, 'MIN': 1440, 'H': 24, 'D': 1, 'W': 1, 'M': 12, 'MS': 12, 'ME': 12, 'B': 5, 'Q': 4,
          'QS': 4, 'QE': 4, 'A': 1, 'Y': 1, 'AS': 1, 'YS': 1, 'YE': 1}


def b2_load(name):
    """Every series of a Benchmark II dataset (one series per target column, as to_gluonts_univariate does) and the
    seasonality of its frequency (gluonts.time_feature.get_seasonality)."""
    from huggingface_hub import hf_hub_download
    f = hf_hub_download(B2_REPO, f'{name}/train-00000-of-00001.parquet', repo_type='dataset', revision=B2_REV)
    df = pd.read_parquet(f)
    cols = [c for c in df.columns if c not in ('id', 'timestamp') and isinstance(df[c].iloc[0], (np.ndarray, list))]
    series = [np.asarray(v, float) for c in cols for v in df[c]]
    freq = pd.infer_freq(pd.DatetimeIndex(df['timestamp'].iloc[0][:50]))
    base = ''.join(ch for ch in freq.split('-')[0] if not ch.isdigit()).upper()
    mult = int(''.join(ch for ch in freq.split('-')[0] if ch.isdigit()) or 1)
    s = SEASON.get(base, 1)
    m = s // mult if s % mult == 0 else 1
    return series, m, freq


def b2_scores(series, Q, H, m):
    """WQL (mean over the 9 levels of the summed pinball loss over the summed |y|, times 2) and MASE (median forecast;
    scale: in-sample seasonal naive MAE of each series, lag m, or lag 1 if the history is not longer than m). Missing
    target values are left out of every sum, as the masked targets of the GluonTS evaluation."""
    y = np.stack([s[-H:] for s in series])
    taus = np.asarray(TAUS)
    u = y[..., None] - Q
    pin = np.maximum(taus * u, (taus - 1) * u)
    wql = float(np.mean(2 * np.nansum(pin, axis=(0, 1)) / np.nansum(np.abs(y))))
    mase = []
    for s, q in zip(series, Q):
        past = s[:-H]
        past = past[~np.isnan(past)]
        lag = m if len(past) > m else 1
        d = np.abs(past[lag:] - past[:-lag])
        scale = np.mean(d) if len(d) else np.nan
        err = np.abs(s[-H:] - q[:, 4])
        mase.append(np.nanmean(err) / scale if scale > 0 and np.isfinite(err).any() else np.nan)
    return wql, float(np.nanmean(mase))


def b2_task(key, name):
    series, m, freq = b2_load(name)
    H = B2[name]
    t0 = time.time()
    if key == 'snaive':
        Q = np.stack([_stat_one('snaive', s[:-H], H, m) for s in series])
    else:
        Q = forecast(key, [s[:-H] for s in series], H, C=2048 if key != 't5_small' else 512)
    wql, mase = b2_scores(series, Q, H, m)
    return {'wql': wql, 'mase': mase, 'n': len(series), 'H': H, 'm': m, 'freq': freq, 'secs': time.time() - t0}


# =============================================================================
# DRIVER
# =============================================================================
def path(name):
    return os.path.join(CACHE, name + '.npz')


def run(name, fn, *a):
    if os.path.exists(path(name)):
        return
    t0 = time.time()
    out = fn(*a)
    out['secs_total'] = time.time() - t0
    np.savez(path(name), **{k: np.asarray(v) for k, v in out.items()})
    print(f'{name}: {time.time() - t0:.0f} s', flush=True)


def task_ser(key, s):
    _, pos, ctx, Y = series_task(s)
    return {'Q': forecast(key, ctx, SERIES[s][3]), 'pos': pos, 'Y': Y}


def task_ctx(key, s):
    _, pos, ctx, Y = series_task(s)
    out = {'pos': pos}
    for L in CTX_L:
        out[f'Q_{L}'] = forecast(key, ctx, SERIES[s][3], C=L)
    return out


TASKS = {
    'ser': [(f'ser_{k}_{s}', task_ser, k, s) for k in BOLTS + ['timesfm25', 'moirai2'] for s in SERIES],
    'stat': [(f'stat_{s}', stat_forecasts, s) for s in SERIES],
    'ctx': [(f'ctx_{k}_{s}', task_ctx, k, s) for k in MAIN for s in SERIES],
    'ett': [(f'ett_{k}_{d}', ett_task, k, d) for k in ['bolt_small', 'bolt_base', 'timesfm25', 'moirai2']
            for d in ETT_ROWS],
    'b2': [(f'b2_{k}_{n}', b2_task, k, n) for k in ['snaive', 'bolt_small', 'bolt_base', 't5_small'] for n in B2],
}


def main(argv):
    os.makedirs(CACHE, exist_ok=True)
    if argv and argv[0] == 'all':
        kinds = argv[1:] or list(TASKS)
        for k in kinds:
            for name, fn, *a in TASKS[k]:
                run(name, fn, *a)
        return
    kind, *a = argv
    for name, fn, *args in TASKS[kind]:
        if list(args) == a:
            run(name, fn, *args)


if __name__ == '__main__':
    main(sys.argv[1:])
