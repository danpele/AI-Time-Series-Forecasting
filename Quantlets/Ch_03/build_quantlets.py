"""
build_quantlets.py -- Quantlet folders of Chapter 3 (AITS): machine learning for forecasting, global models, features
and gradient boosting
=====================================================================================================================
Metainfo.txt + self-contained Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The
notebook code is taken from generate_all_charts.py (Chapter 3 and, for the M4 benchmarks, Chapter 2), aits_data.py and
aits_backtest.py (inspect.getsource), so the Quantlets stay in sync with the slides.
Run:  python3 Quantlets/Ch_03/generate_all_charts.py && python3 Quantlets/Ch_03/build_quantlets.py
      python3 notebooks/add_colab_banner.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import importlib.util
import inspect
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import generate_all_charts as g                 # noqa: E402
import aits_backtest as bt                      # noqa: E402
import aits_data as dmod                        # noqa: E402
from aits_quantlets import build_all, src, module_body       # noqa: E402

# the Chapter 2 chart module (M4 benchmarks and the global network of Chapter 2), loaded under its own name
_spec = importlib.util.spec_from_file_location('aits_ch2_charts', os.path.join(HERE, '..', 'Ch_02',
                                                                               'generate_all_charts.py'))
g2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g2)

SUBMITTED = 'Monday, 16 November 2026'
LOADDATA = 'Romanian hourly electricity load (Energy-Charts, Fraunhofer ISE, ENTSO-E transparency data)'
FREDDATA = 'FRED-MD monthly database (McCracken and Ng 2016), vintage 2026-10: US consumer price index CPIAUCSL'
M4DATA = ('M4 competition, hourly series: official data (github.com/Mcompetitions/M4-methods; saved once in data/m4 of '
          'the AITS repository)')
M5DATA = ('M5 competition (Walmart unit sales, Kaggle 2020): store CA_1, department FOODS_3, sales, calendar and '
          'prices (saved once in data/m5 of the AITS repository)')
DATA = '; '.join([LOADDATA, FREDDATA, M4DATA, M5DATA])
INSTALL = ('# LightGBM (gradient-boosted trees) and statsforecast (automatic ETS and ARIMA)\n'
           'import importlib.util, subprocess, sys\n'
           "for _p in ('lightgbm', 'statsforecast'):\n"
           '    if importlib.util.find_spec(_p) is None:\n'
           "        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', _p], check=True)")


def harness():
    """The backtest harness (aits_backtest.py without its checks) and the namespace bt used by the chapter code."""
    s = inspect.getsource(bt)
    body = s[s.index('import numpy as np'):s.index("if __name__ == '__main__':")].rstrip()
    names = ['origins', 'Mean', 'Naive', 'SeasonalNaive', 'Drift', 'FunctionModel', 'backtest', 'mae', 'rmse', 'mape',
             'smape', 'mase', 'rmsse', 'METRICS', 'summary', 'per_horizon', 'gmean', 'relative']
    return (body + '\n\n\nimport types\nbt = types.SimpleNamespace(' + ', '.join(f'{n}={n}' for n in names) + ')')


def ch1_mimo():
    """The MAE of the linear MIMO autoregression of Chapter 1 (the reference line of the strategies chart)."""
    with open(os.path.join(HERE, '..', 'Ch_01', 'ch1_numbers.json')) as fh:
        return json.load(fh)['multistep']['mae']['MIMO']


DATA_CONSTS = [
    "import io, glob, time, itertools, urllib.error",
    "# the data folder of the AITS repository if the notebook runs inside it; otherwise data/ of the session (Colab)",
    "DATA_DIR = next((os.path.join(d, 'data') for d in ('.', '..', '../..', '../../..')",
    "                 if os.path.isdir(os.path.join(d, 'data', 'm4'))), 'data')",
    f"DATA_RAW = {dmod.DATA_RAW!r}",
    f"LOAD_API = {dmod.LOAD_API!r}",
    f"LOAD_START = {dmod.LOAD_START!r}",
    f"UA = {dmod.UA!r}",
]
DATAF = [dmod._get, dmod.download_ro_load, dmod.ro_load_hourly, dmod.ro_load_series, dmod.orthodox_easter,
         dmod.ro_holidays]
FREDF = [dmod._read_fredmd_csv, dmod.fredmd, dmod._fredmd_from_fred]

# the constants block of the Chapter 3 chart script (seed, protocol, LightGBM settings, M4, M5, colours)
CH3_CONSTS = module_body(g, 'SEED = 2026', 'def save(')
CH3_EXTRA = [
    'st.LightBlue = LightBlue',
    f'FEATS_ALL = {g.FEATS_ALL!r}',
    'ABLATION = ' + repr(g.ABLATION),
    f'EX_TRAIN_END, EX_H, EX_P = {g.EX_TRAIN_END!r}, {g.EX_H!r}, {g.EX_P!r}',
    f'SHAP_DAY = {g.SHAP_DAY!r}',
]
CONSTS = DATA_CONSTS + ['import json, warnings, matplotlib', src(*DATAF), harness(), CH3_CONSTS] + CH3_EXTRA

CH1 = f'''def ch1_numbers():
    """Chapter 1 result used as a reference line: MAE (MW) of the linear MIMO autoregression on the same backtest."""
    return {{'multistep': {{'mae': {{'MIMO': {ch1_mimo()!r}}}}}}}'''

LOADCORE = [g.save, g.day_str, g._cached, g.lgbm, g.load_frame, g.day_ahead_origins, g.Cal, g.direct_feats,
            g.train_issues, g.LoadLGBM, g.rec_feats, g.run_load]

# --- M4 Hourly: Chapter 2 benchmarks (ETS, ARIMA, Theta, ..., the global network) and the Chapter 3 models -------------
CH2_CONSTS = [f"SEED = {g2.SEED!r}", f'M4_H, M4_M = {g2.M4_H!r}, {g2.M4_M!r}', "M4_DIR = os.path.join(DATA_DIR, 'm4')",
              f'ML_L = {g2.ML_L!r}', f'ML_STRIDE = {g2.ML_STRIDE!r}', f'ML_SEEDS = {g2.ML_SEEDS!r}']
CH2F = [g2.acf_r, g2.seasonality_test, g2.test_stat, g2.decompose_mult, g2.ets_fixed, g2.theta_classic,
        g2.m4_benchmarks, g2.auto_ets, g2.auto_arima, g2._ml_acf, g2._ml_seasonality_test, g2._ml_moving_averages,
        g2._ml_deseasonalize, g2.mlp_benchmark, g2._one_series, g2.m4_forecasts, g2.windows, g2.net, g2.forecast_net,
        g2.global_forecasts]
CH2_BRIDGE = '''def ch2_benchmarks():
    """The Chapter 2 forecasts used as benchmarks, computed once and kept in data/m4/_cache: the M4 benchmarks, ETS,
    ARIMA and the MLP of every series (m4_forecasts) and the global network of Chapter 2 trained on the windows of all
    414 series (the series in the random order of Chapter 2)."""
    m4_forecasts()
    p = os.path.join(CACHE, 'm4_hourly_global_net.json')
    if not os.path.exists(p):
        _, train, _ = m4_hourly()
        perm = np.random.default_rng(SEED).permutation(len(train))
        f, nwin, mod = global_forecasts(train, perm)
        with open(p, 'w') as fh:
            json.dump({str(len(train)): {'f': f.tolist(), 'n_windows': nwin}}, fh)'''
M4F = [g._m4_read, g.m4_hourly, g.mase_scale, g.smape_m4, g.m4_scores, g.ch2_m4, g.embed_xtx, g.ar_forecast,
       g.ar_onestep, g._local_ar, g.fig_mmh, g._m4_lgb, g.fig_m4global]

M4NOTE = ('\n\n# M4 Hourly is read from data/m4 of the AITS repository (or its raw GitHub URL). The first run fits the '
          'Chapter 2 benchmarks, the\n# global and local autoregressions and three global LightGBM models (several '
          'minutes on a laptop) and keeps the results in data/m4/_cache.')
LOADNOTE = ('\n\n# The first run trains the LightGBM models at every refit of the backtest (a few minutes on a laptop) '
            'and keeps the\n# forecasts in data/m4/_cache.')

QUANTLETS = [
    dict(name='AITS_ch3_strategies',
         desc='Multi-step strategies with LightGBM on the Romanian hourly load under the day-ahead protocol of Chapter 1 '
              '(forecast issued at 12:00 of the previous day for the 24 hours of the next day, 364-day sliding window, '
              'refit every 28 days): recursive, direct (one model per target hour) and pooled direct (one model for the '
              '24 target hours, the hour as a feature), against the seasonal naive forecast and the linear MIMO '
              'autoregression of Chapter 1; MAE by hour of the forecast day, MAE, RMSE and MASE.',
         keywords='LightGBM, gradient boosting, recursive strategy, direct strategy, multi-step forecasting, '
                  'electricity load, day-ahead forecast',
         consts=CONSTS, funcs=LOADCORE + [g.fig_strategies], run=CH1 + '\n\n\nprint(json.dumps(fig_strategies(), indent=1))' + LOADNOTE,
         charts=['aits_ch3_strategies'], data=LOADDATA),
    dict(name='AITS_ch3_features',
         desc='Feature engineering for the pooled LightGBM model of the Romanian hourly load: ablation from lags only to '
              'lags, calendar, public holidays, annual Fourier terms and rolling means (MAE on ordinary days and on '
              'public holidays), and annual Fourier terms with K = 1, 2 and 4 pairs fitted by least squares to the '
              'daily mean load.',
         keywords='feature engineering, lags, calendar features, public holidays, Fourier terms, rolling means, '
                  'LightGBM, electricity load',
         consts=CONSTS, funcs=LOADCORE + [g.fig_features, g.fig_fourier],
         run='print(json.dumps(fig_features(), indent=1))\nprint(json.dumps(fig_fourier(), indent=1))' + LOADNOTE,
         charts=['aits_ch3_features', 'aits_ch3_fourier'], data=LOADDATA),
    dict(name='AITS_ch3_transforms',
         desc='Regression trees cannot extrapolate: LightGBM with 12 lags fitted to the level and to the log '
              'differences of the US consumer price index (FRED-MD, CPIAUCSL, January 1990 to December 2016) and '
              'iterated 36 months ahead; the level model stays below the largest training value.',
         keywords='regression trees, extrapolation, target transformation, differencing, LightGBM, consumer price '
                  'index, FRED-MD',
         consts=DATA_CONSTS + ['import json, warnings, matplotlib',
                               src(dmod._get, dmod.read_fred),
                               module_body(dmod, 'FREDMD_PAGE = ', 'def _read_fredmd_csv('),
                               src(*FREDF), CH3_CONSTS] + CH3_EXTRA,
         funcs=[g.save, g.day_str, g.lgbm, g.fig_extrap],
         run="fredmd('2026-10')        # the FRED-MD vintage of the lecture (saved in data/fredmd)\n"
             "print(json.dumps(fig_extrap(), indent=1))",
         charts=['aits_ch3_extrap'], data=FREDDATA),
    dict(name='AITS_ch3_boosting',
         desc='Gradient boosting step by step: LightGBM fits of the mean weekly load profile of 2024 after 1, 10 and '
              '200 rounds; validation and training MAE of the pooled day-ahead model against the number of trees for '
              'learning rates 0.3, 0.05 and 0.01 (training on the 364 days before 1 January 2025, validation on the '
              'next 91 days); one boosting step, the XGBoost leaf weight and the split gain on six points.',
         keywords='gradient boosting, learning rate, shrinkage, number of trees, early stopping, XGBoost, split gain, '
                  'LightGBM',
         consts=CONSTS, funcs=LOADCORE + [g.fig_boosting, g.worked_boosting],
         run='print(json.dumps(fig_boosting(), indent=1))\nprint(json.dumps(worked_boosting(), indent=1))',
         charts=['aits_ch3_boosting_steps', 'aits_ch3_boosting_curve'], data=LOADDATA),
    dict(name='AITS_ch3_global_mmh',
         desc='Global and local models on M4 Hourly: replication of Montero-Manso and Hyndman (2021), global linear '
              'autoregressions of orders 1 to 672 fitted by least squares to all 414 series (each divided by its MASE '
              'scale) against one autoregression per series, one-step and 48-step MASE, the coefficients of the global '
              'AR(336); global LightGBM with 168 lags (no scaling, MASE scale, window mean) against the M4 benchmarks, '
              'ETS, ARIMA and the global network of Chapter 2 (OWA).',
         keywords='global model, local model, cross-learning, autoregression, Montero-Manso and Hyndman, LightGBM, '
                  'M4, OWA, MASE',
         consts=CONSTS + CH2_CONSTS, funcs=[g.save, g.day_str, g._cached, g.lgbm] + CH2F + M4F,
         run=CH2_BRIDGE + '\n\n\nch2_benchmarks()\nprint(json.dumps({k: v for k, v in fig_mmh().items() '
             "if k in ('best1', 'best48', 'bestl48', 'bestl1', 'bench_mase')}, indent=1))\n"
             "print(json.dumps(fig_m4global()['scores'], indent=1))" + M4NOTE,
         charts=['aits_ch3_mmh_lags', 'aits_ch3_mmh_coef', 'aits_ch3_m4_global'], data=M4DATA),
    dict(name='AITS_ch3_m5',
         desc='Global gradient boosting on intermittent retail sales: the M5 data of store CA_1, department FOODS_3 '
              '(823 products, daily), the official evaluation period of 28 days; seasonal naive, moving average, ETS, '
              'local LightGBM (one model per product) and global LightGBM with squared and Tweedie loss; RMSSE, '
              'WRMSSE with revenue weights and the RMSSE of the department total (Makridakis, Spiliotis and '
              'Assimakopoulos 2022).',
         keywords='M5, intermittent demand, Tweedie loss, global model, LightGBM, RMSSE, WRMSSE, retail sales',
         consts=CONSTS, funcs=[g.save, g.day_str, g._cached, g.lgbm, g.m5_data, g.m5_long, g.m5_features, g.rmsse_m5,
                               g.fig_m5],
         run="print(json.dumps({k: v for k, v in fig_m5().items() if k in ('wrmsse', 'total_rmsse', 'imp')}, indent=1))"
             '\n\n# The first run fits ETS to 823 series and the global and local LightGBM models (several minutes on a '
             'laptop)\n# and keeps the forecasts in data/m4/_cache.',
         charts=['aits_ch3_m5_data', 'aits_ch3_m5_scores', 'aits_ch3_m5_items'], data=M5DATA),
    dict(name='AITS_ch3_shap',
         desc='Shapley additive explanations (TreeSHAP) of the pooled LightGBM day-ahead model of the Romanian load, '
              'trained on the 364 days before the forecast for 1 May 2026 (Labour Day): mean absolute SHAP value by '
              'feature over the last 91 training days, decomposition of the forecast for 1 May 2026, 12:00, and the '
              'dependence of the forecast on the load at the same hour a week earlier.',
         keywords='SHAP, Shapley values, TreeSHAP, explainability, feature attribution, LightGBM, electricity load',
         consts=CONSTS, funcs=LOADCORE + [g.fig_shap], run='print(json.dumps(fig_shap(), indent=1))',
         charts=['aits_ch3_shap_bar', 'aits_ch3_shap_waterfall', 'aits_ch3_shap_dependence'], data=LOADDATA),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 3, title(3), HERE, data=DATA, submitted=SUBMITTED, install=INSTALL)
