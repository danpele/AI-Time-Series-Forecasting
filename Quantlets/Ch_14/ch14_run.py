"""
ch14_run.py -- forecasts of Chapter 14 (AITS): every model run of the chapter, cached one file per task
=====================================================================================================
Every task writes Quantlets/Ch_14/cache/<task>.npz, so that a stopped run resumes; generate_all_charts.py only reads
the caches. Inference and model fitting run on the processor (4 threads), so that the recorded times are comparable.
  * tour_ets             Australian domestic tourism (Wickramasuriya, Athanasopoulos and Hyndman 2019): 555 monthly
                         series, January 1998 - December 2016; rolling training window of 96 months, 132 windows
                         (the last one ends in November 2016), AutoETS base forecasts 1-12 months ahead for every
                         series, with the in-sample one-step residuals (needed by WLS and MinT). One file per window.
  * tour_fm <model>      the same 132 windows, 555 series, context = the same 96 months, zero-shot quantiles.
  * m5_fm <model>        M5, Walmart store CA_1, department FOODS_3 (823 products), origin d_1941 (22 May 2016),
                         the 28 evaluation days d_1942 - d_1969, context = the 1,941 days of history.
  * ro_fm <model>        Romanian day-ahead price, every day D from 1 December 2025 to the last saved day: context
                         = the 2,048 hourly prices up to D-1 23:00 (known at the noon auction of D-1), 24 hours ahead.
  * all                  every task whose cache is missing.
Models (Chapter 11 loaders, revisions pinned there): chronos2 (Chronos-2), c3_base (Chronos-3 base), timesfm3
(TimesFM-3), tirex2 (TiRex-2). Library defaults, cross_learning=False.
Environment: ~/venvs/aits_ch14 (layered on aits_ch13 and aits_ch11, plus hierarchicalforecast 1.5.3).
Run:  TORCHDYNAMO_DISABLE=1 OMP_NUM_THREADS=4 nice -n 15 ~/venvs/aits_ch14/bin/python Quantlets/Ch_14/ch14_run.py all
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys
import time
import warnings

os.environ.setdefault('OMP_NUM_THREADS', '4')
os.environ.setdefault('TORCHDYNAMO_DISABLE', '1')
import numpy as np                                                  # noqa: E402
import pandas as pd                                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(HERE, 'cache')
sys.path.insert(0, HERE)
from ch14_data import (tourism, smat, TOUR_WIN, TOUR_H, n_windows, m5_sales, M5_END, M5_H,       # noqa: E402
                       ro_price, RO_TEST, RO_CTX)

warnings.filterwarnings('ignore')
FM_KEYS = ['chronos2', 'c3_base', 'timesfm3', 'tirex2']


def path(name):
    return os.path.join(CACHE, name + '.npz')


def save(name, out):
    np.savez_compressed(path(name), **{k: np.asarray(v) for k, v in out.items()})


# =============================================================================
# TOURISM: AutoETS BASE FORECASTS
# =============================================================================
def ets_window(w, Yall):
    """AutoETS (statsforecast, the algorithm of Hyndman et al. 2002 and Hyndman and Khandakar 2008) on every one of the
    555 series of window w: months w ... w + 95. Returns the 1-12 step forecasts and the one-step in-sample residuals."""
    from statsforecast import StatsForecast
    from statsforecast.models import AutoETS
    Y = Yall[:, w:w + TOUR_WIN]
    n = Y.shape[0]
    ids = [f's{i:03d}' for i in range(n)]
    ds = pd.date_range('1998-01-01', periods=TOUR_WIN, freq='MS')
    df = pd.DataFrame({'unique_id': np.repeat(ids, TOUR_WIN), 'ds': np.tile(ds, n), 'y': Y.ravel()})
    sf = StatsForecast(models=[AutoETS(season_length=12)], freq='MS', n_jobs=1)
    f = sf.forecast(df=df, h=TOUR_H, fitted=True)
    fv = sf.forecast_fitted_values()
    F = f.sort_values(['unique_id', 'ds'])['AutoETS'].values.reshape(n, TOUR_H)
    fit = fv.sort_values(['unique_id', 'ds'])['AutoETS'].values.reshape(n, TOUR_WIN)
    return F, Y - fit


def task_tour_ets():
    _, B, _ = tourism()
    S, _ = smat()
    Yall = S @ B.T                                                     # 555 x 228
    for w in range(n_windows()):
        name = f'tour_ets_w{w:03d}'
        if os.path.exists(path(name)):
            continue
        t0 = time.time()
        F, E = ets_window(w, Yall)
        save(name, {'F': F, 'E': E, 'secs': time.time() - t0})
        print(f'{name}: {time.time() - t0:.1f} s', flush=True)


# =============================================================================
# FOUNDATION MODELS (Chapter 11 loaders)
# =============================================================================
def _fm():
    sys.path.insert(0, os.path.join(ROOT, 'Quantlets', 'Ch_11'))
    import ch11_fm
    return ch11_fm


def task_tour_fm(key, chunk=12):
    fm = _fm()
    _, B, _ = tourism()
    S, _ = smat()
    Yall = S @ B.T
    nw = n_windows()
    for c0 in range(0, nw, chunk):
        name = f'tour_{key}_c{c0:03d}'
        if os.path.exists(path(name)):
            continue
        ws = range(c0, min(nw, c0 + chunk))
        ctx = [Yall[i, w:w + TOUR_WIN] for w in ws for i in range(Yall.shape[0])]
        fm.load(key)
        t0 = time.time()
        Q = fm.forecast(key, ctx, TOUR_H, batch=256)
        save(name, {'Q': Q.reshape(len(ws), Yall.shape[0], TOUR_H, -1), 'w': np.array(list(ws)),
                    'secs': time.time() - t0})
        print(f'{name}: {time.time() - t0:.1f} s', flush=True)


def task_m5_fm(key):
    name = f'm5_{key}'
    if os.path.exists(path(name)):
        return
    fm = _fm()
    Y = m5_sales()
    ctx = [Y[i, :M5_END] for i in range(Y.shape[0])]
    fm.load(key)
    t0 = time.time()
    Q = fm.forecast(key, ctx, M5_H, batch=64)
    save(name, {'Q': Q, 'secs': time.time() - t0, 'n': len(ctx)})
    print(f'{name}: {time.time() - t0:.1f} s', flush=True)


def task_ro_fm(key):
    name = f'ro_{key}'
    if os.path.exists(path(name)):
        return
    fm = _fm()
    P = ro_price()
    y = P.values.ravel()
    days = P.index
    d0 = int(np.searchsorted(days, pd.Timestamp(RO_TEST)))
    pos = np.arange(d0, len(days))
    ctx = [y[24 * d - RO_CTX:24 * d] for d in pos]
    fm.load(key)
    t0 = time.time()
    Q = fm.forecast(key, ctx, 24, batch=32)
    save(name, {'Q': Q, 'days': np.array([str(days[d].date()) for d in pos]), 'secs': time.time() - t0,
                'n': len(ctx)})
    print(f'{name}: {time.time() - t0:.1f} s', flush=True)


def main(argv):
    os.makedirs(CACHE, exist_ok=True)
    kind = argv[0] if argv else 'all'
    if kind in ('all', 'ro_fm'):
        for k in FM_KEYS:
            task_ro_fm(k)
    if kind in ('all', 'm5_fm'):
        for k in FM_KEYS:
            task_m5_fm(k)
    if kind in ('all', 'tour_ets'):
        task_tour_ets()
    if kind in ('all', 'tour_fm'):
        for k in (argv[1:] if kind == 'tour_fm' and len(argv) > 1 else ['chronos2']):
            task_tour_fm(k)


if __name__ == '__main__':
    main(sys.argv[1:])
