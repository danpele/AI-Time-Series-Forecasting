"""
build_quantlets.py -- Quantlet folders of Chapter 2 (AITS): statistical benchmarks at scale and the M competitions
=================================================================================================================
Metainfo.txt + self-contained Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The
notebook code is taken from generate_all_charts.py, aits_data.py and aits_backtest.py (inspect.getsource), so the
Quantlets stay in sync with the slides.
Run:  python3 Quantlets/Ch_02/generate_all_charts.py && python3 Quantlets/Ch_02/build_quantlets.py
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

SUBMITTED = 'Sunday, 15 November 2026'
M4DATA = ('M4 competition, hourly series: official data and benchmark forecasts (github.com/Mcompetitions/M4-methods; '
          'saved once in data/m4 of the AITS repository); official results "Evaluation and Ranks.xlsx"')
LOADDATA = 'Romanian hourly electricity load (Energy-Charts, Fraunhofer ISE, ENTSO-E transparency data)'
NODATA = 'Published results of the M competitions (papers and the M4 repository); simulated forecast errors'
DATA = M4DATA + '; ' + LOADDATA
INSTALL = ('# statsforecast: Python ports of the R functions forecast::ets and forecast::auto.arima\n'
           'import importlib.util, subprocess, sys\n'
           "if importlib.util.find_spec('statsforecast') is None:\n"
           "    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'statsforecast'], check=True)")


def harness():
    """The backtest harness (aits_backtest.py without its checks) and the namespace bt used by the chapter code."""
    s = inspect.getsource(bt)
    body = s[s.index('import numpy as np'):s.index("if __name__ == '__main__':")].rstrip()
    names = ['origins', 'Mean', 'Naive', 'SeasonalNaive', 'Drift', 'FunctionModel', 'backtest', 'mae', 'rmse', 'mape',
             'smape', 'mase', 'rmsse', 'METRICS', 'summary', 'per_horizon', 'gmean', 'relative']
    return (body + '\n\n\nimport types\nbt = types.SimpleNamespace(' + ', '.join(f'{n}={n}' for n in names) + ')')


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
CONSTS = DATA_CONSTS + [
    'import json, warnings, matplotlib', src(*DATAF), harness(),
    f'SEED = {g.SEED!r}', f'M4_H, M4_M = {g.M4_H!r}, {g.M4_M!r}',
    "M4_DIR = os.path.join(DATA_DIR, 'm4')",
    "CACHE = os.path.join(M4_DIR, '_cache')",
    f'N_JOBS = {g.N_JOBS!r}' if False else 'N_JOBS = max(1, (os.cpu_count() or 2) - 1)',
    f'LOAD_EVAL = {g.LOAD_EVAL!r}', f'LOAD_WIN = {g.LOAD_WIN!r}', f'LOAD_STEP = {g.LOAD_STEP!r}', f'LOAD_H = {g.LOAD_H!r}',
    f'ISSUE_GAP = {g.ISSUE_GAP!r}', f'SCALE_H = {g.SCALE_H!r}',
    f'ML_L = {g.ML_L!r}', f'ML_STRIDE = {g.ML_STRIDE!r}', f'GLOBAL_SIZES = {g.GLOBAL_SIZES!r}', f'ML_SEEDS = {g.ML_SEEDS!r}',
    f'PUZZLE_T = {g.PUZZLE_T!r}', f'PUZZLE_REPS = {g.PUZZLE_REPS!r}', f'PUZZLE = {g.PUZZLE!r}',
    'PUBLISHED = ' + repr({k: {f: dict(v) for f, v in d.items()} for k, d in g.PUBLISHED.items()
                          if k not in ('ETS', 'ARIMA')}),
    f'PUB_TOP = {g.PUB_TOP!r}',
    "OFFICIAL = os.path.join(M4_DIR, 'Hourly-official-benchmark-forecasts.csv')",
    f'COMPETITIONS = {g.COMPETITIONS!r}', f'ENTRY_LABEL = {g.ENTRY_LABEL!r}',
    f'EXAMPLES = {g.EXAMPLES!r}', f'EX_ETS, EX_THETA = {g.EX_ETS!r}, {g.EX_THETA!r}', f'ORDER = {g.ORDER!r}',
    f'POOL = {g.POOL!r}', f'LOAD_MODELS = {g.LOAD_MODELS!r}',
    "COL = {'Naive1': st.Purple, 'sNaive': st.Teal, 'Naive2': st.Amber, 'SES': st.MainBlue, 'Holt': st.Orange, "
    "'Damped': st.Forest, 'Theta': st.IDAred, 'Comb': st.Crimson, 'ETS': st.MainBlue, 'ARIMA': st.Forest, 'MLP': st.Purple}",
]
CORE = [g.save, g.day_str, g._m4_read, g.m4_hourly, g.m4_info, g.acf_r, g.seasonality_test, g.test_stat,
        g.decompose_mult, g.ets_fixed, g.theta_classic, g.m4_benchmarks, g.auto_ets, g.auto_arima, g._ml_acf,
        g._ml_seasonality_test, g._ml_moving_averages, g._ml_deseasonalize, g.mlp_benchmark, g.smape_m4,
        g.mase_scale, g.m4_scores, g._cached, g._one_series, g.m4_forecasts]
COMP = [g.fig_competitions]
REPL = [g.fig_m4data, g.fig_m4bench]
ETSAR = [g.fig_ets, g.fig_arima]
THETA = [g.ses_drift, g.fig_theta]
COMB = [g.fig_comb, g.optimal_weight, g.fig_puzzle]
LOAD = [g.M4Method, g.load_frame, g.load_origins, g._load_name, g._load_ets_arima, g.fig_load]
MLF = [g.windows, g.net, g.forecast_net, g.global_forecasts, g._local_one, g.fig_ml]

M4NOTE = ('\n\n# M4 Hourly is read from data/m4 of the AITS repository (or its raw GitHub URL). The first run fits '
          'every benchmark to the 414 series (a few minutes on a laptop) and keeps the forecasts in data/m4/_cache.')

QUANTLETS = [
    dict(name='AITS_ch2_m_competitions',
         desc='The M forecasting competitions: number of series and of methods or teams of M1 to M6 (from the '
              'competition papers) and the official M4 results, OWA over all 100,000 series of the leading submissions '
              'and of the statistical and machine-learning benchmarks (Makridakis, Spiliotis and Assimakopoulos 2020).',
         keywords='M competitions, M4, OWA, sMAPE, MASE, forecasting competition, benchmark',
         consts=CONSTS, funcs=[g.save] + COMP, run='print(fig_competitions())',
         charts=['aits_ch2_competitions', 'aits_ch2_m4_published'], data=NODATA),
    dict(name='AITS_ch2_m4_replication',
         desc='Replication of the M4 benchmarks on the 414 hourly series with the specification of the competition '
              '(Benchmarks and Evaluation.R): 90% autocorrelation seasonality test, classical multiplicative '
              'decomposition, Naive1, sNaive, Naive2, SES, Holt, Damped, Theta and Comb, automatic ETS and ARIMA, the MLP '
              'benchmark; sMAPE, MASE and OWA against the official results.',
         keywords='M4, replication, seasonality test, classical decomposition, Theta, exponential smoothing, OWA',
         consts=CONSTS, funcs=CORE + REPL, run='print(fig_m4data())\nprint(json.dumps(fig_m4bench()["scores"], indent=1))' + M4NOTE,
         charts=['aits_ch2_m4_hourly', 'aits_ch2_seasonality_test', 'aits_ch2_decomposition', 'aits_ch2_m4_replication',
                 'aits_ch2_m4_horizon'], data=M4DATA),
    dict(name='AITS_ch2_ets_arima',
         desc='Automatic exponential smoothing (ETS, selection by AICc) and automatic ARIMA (Hyndman-Khandakar stepwise '
              'search) on M4 Hourly: the selected ETS forms and ARIMA orders, SES, Holt and damped-trend forecasts of one '
              'series, and ETS against ARIMA series by series.',
         keywords='exponential smoothing, ETS, damped trend, AICc, auto.arima, seasonal ARIMA, M4 Hourly',
         consts=CONSTS, funcs=CORE + ETSAR, run='print(fig_ets())\nprint(fig_arima())' + M4NOTE,
         charts=['aits_ch2_ets_selected', 'aits_ch2_ses_holt_damped', 'aits_ch2_arima_orders', 'aits_ch2_ets_arima'],
         data=M4DATA),
    dict(name='AITS_ch2_theta',
         desc='The Theta method (Assimakopoulos and Nikolopoulos 2000): theta lines of one M4 hourly series; the classic '
              'Theta forecast written as SES with drift (Hyndman and Billah 2003) on every series; standard, optimised and '
              'dynamic optimised Theta models (Fiorucci et al. 2016) on M4 Hourly.',
         keywords='Theta method, theta line, SES with drift, optimised Theta, dynamic optimised Theta, M4',
         consts=CONSTS, funcs=CORE + THETA, run='print(fig_theta())' + M4NOTE,
         charts=['aits_ch2_theta_lines', 'aits_ch2_theta_variants'], data=M4DATA),
    dict(name='AITS_ch2_combinations',
         desc='Forecast combinations: all 127 equal-weight combinations of seven methods on M4 Hourly (OWA by number of '
              'members); a simulation of two forecasts with estimated and equal combination weights (the forecast '
              'combination puzzle, Smith and Wallis 2009; Claeskens et al. 2016).',
         keywords='forecast combination, Bates and Granger, optimal weights, combination puzzle, equal weights, M4',
         consts=CONSTS, funcs=CORE + COMB, run='print(fig_comb())\nprint(fig_puzzle())' + M4NOTE,
         charts=['aits_ch2_comb_size', 'aits_ch2_puzzle'], data=M4DATA),
    dict(name='AITS_ch2_load',
         desc='The M4 benchmarks on the Romanian hourly load under the AITS backtest protocol of Chapter 1: day-ahead '
              'forecasts issued at 12:00 of the previous day, a 28-day sliding window, seasonal naive baselines, the M4 benchmarks with seasonal '
              'period 24 and 168, automatic ETS and ARIMA; MASE, sMAPE and geometric-mean relative MAE.',
         keywords='electricity load, day-ahead forecast, Theta, seasonal period, rolling origin, MASE, Romania',
         consts=CONSTS, funcs=CORE + LOAD, run='print(fig_load())',
         charts=['aits_ch2_load_bench', 'aits_ch2_load_horizon'], data=LOADDATA),
    dict(name='AITS_ch2_ml_local_global',
         desc='Early results of machine learning in forecasting competitions: the M4 MLP benchmark, one neural network per series (local) and one '
              'network trained on the windows of 10 to 414 series (global) on M4 Hourly, against Theta, ETS and ARIMA.',
         keywords='machine learning, local model, global model, cross-learning, neural network, overfitting, M4',
         consts=CONSTS, funcs=CORE + MLF, run='print(fig_ml())' + M4NOTE,
         charts=['aits_ch2_ml_local_global'], data=M4DATA),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 2, title(2), HERE, data=DATA, submitted=SUBMITTED, install=INSTALL)
