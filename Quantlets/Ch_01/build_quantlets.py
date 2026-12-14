"""
build_quantlets.py -- Quantlet folders of Chapter 1 (AITS): forecasting workflow, baselines and leakage-free validation
=======================================================================================================================
Metainfo.txt + self-contained Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The
notebook code is taken from generate_all_charts.py, aits_data.py and aits_backtest.py (inspect.getsource), so the
Quantlets stay in sync with the slides.
Run:  python3 Quantlets/Ch_01/generate_all_charts.py && python3 Quantlets/Ch_01/build_quantlets.py
      python3 notebooks/add_colab_banner.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import inspect
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import generate_all_charts as g                 # noqa: E402
import aits_backtest as bt                      # noqa: E402
import aits_data as dmod                        # noqa: E402
from aits_quantlets import build_all, src       # noqa: E402

SUBMITTED = 'Saturday, 14 November 2026'
DATA = ('Romanian hourly electricity load (Energy-Charts, Fraunhofer ISE, ENTSO-E transparency data; saved once in '
        'data/energy of the AITS repository); FRED-MD monthly database, vintage 2026-10 (McCracken and Ng 2016, Federal '
        'Reserve Bank of St. Louis; saved in data/fredmd); real-time vintages of US industrial production (ALFRED)')
LOADDATA = 'Romanian hourly electricity load (Energy-Charts, Fraunhofer ISE, ENTSO-E transparency data)'
MDDATA = 'FRED-MD monthly database, vintage 2026-10 (McCracken and Ng 2016, Federal Reserve Bank of St. Louis)'
NODATA = 'Simulated data (design of Bergmeir, Hyndman and Koo 2018, Section 4); US accidental deaths 1973-1978 (R data set USAccDeaths)'


def harness():
    """The backtest harness (aits_backtest.py without its checks) and the namespace bt used by the chapter code."""
    s = inspect.getsource(bt)
    body = s[s.index('import numpy as np'):s.index("if __name__ == '__main__':")].rstrip()
    names = ['origins', 'Mean', 'Naive', 'SeasonalNaive', 'Drift', 'FunctionModel', 'backtest', 'mae', 'rmse', 'mape',
             'smape', 'mase', 'rmsse', 'METRICS', 'summary', 'per_horizon', 'gmean', 'relative']
    return (body + '\n\n\nimport types\nbt = types.SimpleNamespace(' + ', '.join(f'{n}={n}' for n in names) + ')')


DATA_CONSTS = [
    "import io, glob, time, urllib.error",
    "DATA_DIR = 'data'                       # data saved once by the notebook (Colab: the session folder)",
    f"DATA_RAW = {dmod.DATA_RAW!r}",
    f"LOAD_API = {dmod.LOAD_API!r}",
    f"LOAD_START = {dmod.LOAD_START!r}",
    f"UA = {dmod.UA!r}",
    f"FREDMD_URL = {dmod.FREDMD_URL!r}",
    f"FREDMD_ON_FRED = {dmod.FREDMD_ON_FRED!r}",
    f"FREDMD_SPREADS = {dmod.FREDMD_SPREADS!r}",
]
DATAF = [dmod._get, dmod.download_ro_load, dmod.ro_load_hourly, dmod.ro_load_series, dmod.orthodox_easter,
         dmod.ro_holidays, dmod._read_fredmd_csv, dmod.fredmd, dmod._fredmd_from_fred, dmod.fredmd_transform,
         dmod.read_alfred]
CONSTS = DATA_CONSTS + [
    'import json, warnings, matplotlib', src(*DATAF), harness(),
    f'SEED = {g.SEED!r}', f'LOAD_EVAL = {g.LOAD_EVAL!r}', f'MEAN_WIN = {g.MEAN_WIN!r}', f'REFIT_DAYS = {g.REFIT_DAYS!r}',
    f'TRAIN_DAYS = {g.TRAIN_DAYS!r}', f'ISSUE_GAP = {g.ISSUE_GAP!r}', 'SCALE_H = 24 * TRAIN_DAYS', f'MD_EVAL = {g.MD_EVAL!r}', f'FREDMD_VINTAGE = {g.FREDMD_VINTAGE!r}',
    f'RT_FIRST, RT_LAST = {g.RT_FIRST!r}, {g.RT_LAST!r}',
    f'BHK_N, BHK_IN = {g.BHK_N!r}, {g.BHK_IN!r}', f'BHK_PMAX = {g.BHK_PMAX!r}',
    f'BHK_REPS_LIN, BHK_REPS_MLP = {g.BHK_REPS_LIN!r}, {g.BHK_REPS_MLP!r}', f'PURGE_H, PURGE_L = {g.PURGE_H!r}, {g.PURGE_L!r}',
    f'DAILY_H = {g.DAILY_H!r}', f'REC_LAGS = {g.REC_LAGS!r}', f'BASE = {g.BASE!r}', f'PROCS = {g.PROCS!r}',
    f'MD_METRICS = {g.MD_METRICS!r}', f'DOW = {g.DOW!r}', f'ACF_MAX = {g.ACF_MAX!r}', f'DI_P = {g.DI_P!r}',
    f'BHK_PAPER = {g.BHK_PAPER!r}',
    "COL = {'Mean': st.Amber, 'Naive': st.Purple, 'Drift': st.Teal, 'Seasonal naive (24)': st.IDAred, "
    "'Seasonal naive (168)': st.MainBlue}",
]
CORE = [g.save, g.day_str, g.ols, g.load_frame, g.acf, g.day_ahead_origins]
LOAD = [g.fig_overview, g.fig_week, g.acf_all, g.fig_acf, g.RecursiveAR, g.DirectAR, g.MimoAR, g.fig_multistep]
BASEL = [g.baseline_backtest, g.fig_baselines, g.CalendarRegression, g.fig_daily]
METR = [g.fig_smape, g.fredmd_panel, g.ar1_fit, g.ar1_pred, g.md_models, g.md_backtest, g.fig_metrics, g.fig_error_laws, g.pinball,
        g.fig_elicit]
VALID = [g.baseline_backtest, g.fig_holdout, g.purge_data, g.knn, g.cv_mae, g.fig_purge]
BHK = [g.usaccdeaths, g.random_roots, g.bhk_series, g.sar_params, g.embed, g.LinAR, g.MLP, g.errs, g.bhk_trial,
       g.bhk_run, g.fig_bhk]
LEAK = [g.load_features, g.ridge_backtest, g.fig_leak_load, g.alfred_vintage, g.ar_next, g.fig_realtime,
        g.hac_se, g.xl_data, g.xl_calls, g.xl_forecasts, g.xl_ci, g.fig_leak_xl]
FMQ = [g.baseline_backtest, g.fm_zero_shot, g.fm_dayahead_forecasts, g.hac_se, g.fm_day_forecasts, g.fig_fm]
FM_EXTRA = [
    'import urllib.request', f'FORECAST_API = {dmod.FORECAST_API!r}', f'FORECAST_START = {dmod.FORECAST_START!r}',
    src(dmod.download_ro_load_forecast, dmod.ro_load_forecast_hourly),
    f'FM_CTX = {g.FM_CTX!r}', f'FM_NAMES = {g.FM_NAMES!r}', f'FM_CAL = {g.FM_CAL!r}', f'FM_OP = {g.FM_OP!r}',
    f'FM_RELEASE = {g.FM_RELEASE!r}', f'FM_AFTER = {g.FM_AFTER!r}', f'FM_HAC = {g.FM_HAC!r}', f'FM_FILE = {g.FM_FILE!r}', f'FM_ORDER = {g.FM_ORDER!r}',
]
FMCONSTS = CONSTS + FM_EXTRA
FMDATA = ('Romanian hourly electricity load and the day-ahead load forecast of the transmission system operator '
          '(Energy-Charts, Fraunhofer ISE, ENTSO-E transparency data; saved once in data/energy of the AITS repository); '
          'saved median forecasts of the foundation models (data/energy/ro_load_fm_forecasts.npz)')

QUANTLETS = [
    dict(name='AITS_ch1_task_multistep',
         desc='The forecasting task on the Romanian hourly electricity load: daily mean load with public holidays and '
              'the average hourly profile by type of day; recursive and direct linear autoregressions for the day-ahead '
              'load (issued at 12:00 for the 24 hours of the next day) against the seasonal naive forecast, in a rolling-origin '
              'backtest; weekly pattern and sample autocorrelation of the load.',
         keywords='forecasting task, information set, multi-step forecasting, recursive, direct, MIMO, electricity load, Romania',
         consts=CONSTS, funcs=CORE + LOAD, run='print(fig_overview())\nprint(fig_week())\nprint(fig_acf())\nprint(fig_multistep())',
         charts=['aits_ch1_load_overview', 'aits_ch1_load_week', 'aits_ch1_load_acf', 'aits_ch1_rec_direct'], data=LOADDATA),
    dict(name='AITS_ch1_baselines',
         desc='Baselines as the null hypothesis: day-ahead mean, naive, drift and seasonal naive (lag 24 and lag 168) '
              'forecasts of the Romanian hourly load issued at 12:00 of the previous day, with MAE, RMSE, MAPE, sMAPE, MASE and '
              'RMSSE by hour and weekday; '
              'daily load: a rolling 7-day mean against the seasonal naive (lag 7) and a calendar regression.',
         keywords='baseline, seasonal naive, drift, MASE, RMSSE, rolling origin, weak benchmark, electricity load',
         consts=CONSTS, funcs=CORE + BASEL, run='print(fig_baselines())\nprint(fig_daily())',
         charts=['aits_ch1_baselines_hour', 'aits_ch1_baselines_dow', 'aits_ch1_daily_baselines'], data=LOADDATA),
    dict(name='AITS_ch1_error_measures',
         desc='Definitions and pathologies of error measures (Hyndman and Koehler 2006): APE and sAPE as functions of the '
              'forecast; rankings of four one-step forecasters of the FRED-MD series under ten summaries (scale-dependent, '
              'percentage, scaled, relative); arithmetic and geometric means of relative MAE (Davydenko and Fildes 2013); '
              'squared, absolute and pinball losses with the normal and Laplace laws of errors; mean, median and 0.9-quantile '
              'corrections of the seasonal naive load forecast under three losses (Gneiting 2011).',
         keywords='MAPE, sMAPE, MASE, RMSSE, relative MAE, geometric mean, consistent scoring function, FRED-MD',
         consts=CONSTS, funcs=CORE + METR, run='print(fig_smape())\nprint(fig_metrics())\nprint(fig_error_laws())\nprint(fig_elicit())',
         charts=['aits_ch1_smape', 'aits_ch1_metric_ranks', 'aits_ch1_relmae', 'aits_ch1_losses', 'aits_ch1_law_normal',
                 'aits_ch1_law_laplace', 'aits_ch1_elicit'], data=DATA),
    dict(name='AITS_ch1_validation',
         desc='Validation for dependent data: single 4-week holdouts against the rolling-origin estimate (Tashman 2000); '
              'shuffled and blocked 5-fold cross-validation of a 7-day-ahead random forest with overlapping targets, '
              'with purging and embargo gaps (Lopez de Prado 2018, Chapter 7).',
         keywords='holdout, rolling origin, cross-validation, purging, embargo, overlapping targets, random forest',
         consts=CONSTS, funcs=CORE + VALID, run='print(fig_holdout())\nprint(fig_purge())',
         charts=['aits_ch1_holdout', 'aits_ch1_purge'], data=LOADDATA),
    dict(name='AITS_ch1_bhk_replication',
         desc='Replication of the Monte Carlo study of Bergmeir, Hyndman and Koo (2018, Section 4): series of length 200 '
              'from AR(3), MA(1) and a seasonal AR(12) fitted to US accidental deaths; 5-fold CV, LOOCV, non-dependent CV '
              'and OOS evaluation of AR(1)-AR(5) and MLP models; MAPAE and MPAE of the RMSE estimate against the paper\'s '
              'Table 1. The full run takes several minutes (set BHK_REPS_LIN, BHK_REPS_MLP lower for a quick run).',
         keywords='cross-validation, autoregression, Monte Carlo, out-of-sample evaluation, MAPAE, replication',
         consts=CONSTS, funcs=CORE + BHK, run='print(json.dumps(fig_bhk(), indent=1)[:3000])',
         charts=['aits_ch1_bhk'], data=NODATA),
    dict(name='AITS_ch1_leakage',
         desc='Leakage: clean and leaky day-ahead ridge pipelines for the Romanian load (full-sample scaling, centred '
              '24-hour and 3-hour moving averages), issued at 12:00 of the previous day; real-time (ALFRED vintages) and '
              'pseudo-out-of-sample errors of an AR(3) forecast of industrial production growth; cross-learning in batched '
              'Chronos-2 calls on the French and Belgian day-ahead prices of 2016 (Lago et al. 2021 benchmark).',
         keywords='data leakage, centred moving average, full-sample scaling, real-time data, ALFRED, cross-learning, Chronos-2',
         consts=CONSTS + [f'XL_FILE = {g.XL_FILE!r}', f'XL_CTX, XL_K, XL_STRIDE = {g.XL_CTX!r}, {g.XL_K!r}, {g.XL_STRIDE!r}',
                          f'XL_ARMS = {g.XL_ARMS!r}', f'FM_HAC = {g.FM_HAC!r}'], funcs=CORE + LEAK,
         run='print(fig_leak_load())\nprint(fig_realtime())\nprint(fig_leak_xl())',
         charts=['aits_ch1_leak_load', 'aits_ch1_realtime', 'aits_ch1_leak_xl'], data=DATA),
    dict(name='AITS_ch1_fm_dayahead',
         desc='Zero-shot foundation models on the Romanian day-ahead load: median forecasts of Chronos-2, TimesFM 2.5 and '
              'TiRex (and Chronos-2 with holiday and weekend flags), issued at 12:00 of the previous day from the last 56 '
              'days of load, against the seasonal naive forecast (lag 168) and the day-ahead forecast of the transmission '
              'system operator; MAE and WAPE on all days, on public holidays and on the days after the release of the '
              'weights; mean daily MAE difference from the operator forecast with a Newey-West confidence interval. The '
              'saved forecasts are read from data/energy; recomputing them needs the chronos, timesfm and tirex libraries '
              '(CPU, about five minutes).',
         keywords='foundation model, zero-shot, Chronos-2, TimesFM, TiRex, day-ahead load, system operator forecast, public holidays',
         consts=FMCONSTS, funcs=CORE + FMQ, run='print(json.dumps(fig_fm(), indent=1))',
         charts=['aits_ch1_fm_dayahead'], data=FMDATA),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 1, title(1), HERE, data=DATA, submitted=SUBMITTED)
