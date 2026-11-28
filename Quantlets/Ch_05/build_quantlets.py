"""
build_quantlets.py -- Quantlet folders of Chapter 5 (AITS): conformal prediction for time series
================================================================================================
Metainfo.txt + self-contained Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The
notebook code is taken from generate_all_charts.py, aits_data.py and fm_core.py (inspect.getsource), so the Quantlets
stay in sync with the slides.
Run:  python3 Quantlets/Ch_05/generate_all_charts.py && python3 Quantlets/Ch_05/build_quantlets.py
      python3 notebooks/add_colab_banner.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import generate_all_charts as g                 # noqa: E402
import aits_data as dmod                        # noqa: E402
import fm_core as fm                            # noqa: E402
from aits_quantlets import build_all, src, module_body       # noqa: E402

SUBMITTED = 'Saturday, 28 November 2026'
PRICEDATA = ('Romanian day-ahead electricity prices (Energy-Charts, Fraunhofer ISE, ENTSO-E transparency data), '
             'downloaded at run time and cached locally')
LOADDATA = ('Romanian hourly electricity load (Energy-Charts, Fraunhofer ISE, ENTSO-E transparency data) and its '
            'day-ahead forecasts of Chapters 3 and 4 and of three foundation models, saved once in data/energy')
MARKETDATA = 'Daily open prices of NVIDIA and Bitcoin (EODHD, EOD Historical Data), saved once in data/market'
DATA = '; '.join([PRICEDATA, LOADDATA, MARKETDATA])
INSTALL = ''

DATA_CONSTS = [
    "import io, json, tempfile, warnings, matplotlib",
    "from scipy import optimize, signal, stats",
    "# the data folder of the AITS repository if the notebook runs inside it; otherwise data/ of the session (Colab)",
    "DATA_DIR = next((os.path.join(d, 'data') for d in ('.', '..', '../..', '../../..')",
    "                 if os.path.isdir(os.path.join(d, 'data', 'energy'))), 'data')",
    f"DATA_RAW = {dmod.DATA_RAW!r}",
    f"UA = {dmod.UA!r}",
    "HERE = '.'",
]
DATAF = [dmod._get, dmod.ro_load_hourly, dmod.ro_load_series]
FMF = [fm.pinball, fm.interval_score, fm.hac_var, fm.dm_test, fm.kupiec, fm.christoffersen, fm.ar_fit,
       fm.conformal_quantile, fm.online_threshold, fm.ar_scorecaster]
FMNS = ('import types\n# the functions of fm_core.py under the name fm of the chart script\n'
        'fm = types.SimpleNamespace(pinball=pinball, interval_score=interval_score, dm_test=dm_test, kupiec=kupiec,\n'
        '                           christoffersen=christoffersen, conformal_quantile=conformal_quantile,\n'
        '                           online_threshold=online_threshold, ar_scorecaster=ar_scorecaster)')
CH5_CONSTS = module_body(g, 'SEED = 2026', 'def save(')
TMPCACHE = ("# intermediate results are kept in a temporary folder\n"
            "CACHE = os.path.join(tempfile.gettempdir(), 'aits_ch5_cache')")
CONSTS = DATA_CONSTS + [src(*DATAF), src(*FMF), FMNS, CH5_CONSTS, TMPCACHE,
                        "PRICE_METHODS = ['Split conformal', 'Rolling window', 'Weighted', 'ACI', 'Quantile tracking', 'Conformal PID', 'EnbPI']"]

BASE = [g.save, g._npz, g._data_file, g.download_ro_price, g.ro_price_hourly, g.de_price_hourly, g.open_prices, g.load_forecasts, g.online_cp, g.stream,
        g.evaluate, g.local_coverage, g.cqr_scores]
PRICE = [g.expert_forecast, g.price_setup, g.price_thresholds, g._by_year]
ENB = [g.lag_matrix, g.make_model, g.enbpi_fit, g.enbpi_intervals, g.icp_intervals]
ENB_CONSTS = module_body(g, 'ENB_LEVELS = ', 'def enbpi_runs')
ENB_COL = module_body(g, 'ENB_COL = ', 'def fig_enbpi')
GARCH = [g.garch_filter, g.garch_fit, g.garch_scores, g.aci_gc, g.local_cov_gc]
FM_COL = module_body(g, 'FM_COL = ', 'def fm_intervals')
NOTE = '\n\n# The first run computes the forecasts and thresholds (a few minutes) and keeps them in a temporary folder.'

QUANTLETS = [
    dict(name='AITS_ch5_split',
         desc='Split conformal prediction on the Romanian day-ahead load: the 0.05-0.95 interval of the quantile '
              'LightGBM of Chapter 4 before and after conformalized quantile regression (Romano, Patterson and Candes '
              '2019) calibrated once on 182 days; coverage by month, width and interval score; the absolute-residual '
              'version around the point forecast; a worked example of the conformal quantile; the Beta law of the '
              'coverage given the calibration set.',
         keywords='conformal prediction, split conformal, conformalized quantile regression, coverage, exchangeability, '
                  'electricity load',
         consts=CONSTS, funcs=BASE + [g.fig_split],
         run='print(json.dumps(fig_split(), indent=1))', charts=['aits_ch5_split'], data=LOADDATA),
    dict(name='AITS_ch5_drift',
         desc='Failure of a fixed calibration set under drift: day-ahead electricity prices of '
              'Romania, an autoregressive expert model (the structure of Ziel and Weron 2018) refitted '
              'daily on 364 days, a split conformal 90% interval calibrated on 2020 and evaluated from 2021 to 2026; '
              'local coverage, scores by year and their autocorrelation; rolling-window and weighted calibration '
              '(non-exchangeable conformal prediction, Barber et al. 2023, weights 0.99^age).',
         keywords='conformal prediction, exchangeability, distribution drift, weighted conformal, electricity price, '
                  'energy crisis, local coverage',
         consts=CONSTS, funcs=BASE + PRICE + [g.fig_drift, g.fig_weighted],
         run="print(json.dumps(fig_drift()['year'], indent=1))\n"
             "print(json.dumps({k: v['all'] for k, v in fig_weighted().items() if isinstance(v, dict) and 'all' in v}, indent=1))" + NOTE,
         charts=['aits_ch5_drift', 'aits_ch5_scores_year', 'aits_ch5_weighted'], data=PRICEDATA),
    dict(name='AITS_ch5_enbpi',
         desc='Replication of EnbPI (Xu and Xie 2021, Algorithm 1 and Section 5.1) on the Romanian hourly load of 2025: '
              'B = 30 bootstrap models (ridge with generalised cross-validation, random forest of ten trees of depth '
              '2), leave-one-out ensemble residuals, the first 20% of the year for training, feedback after every '
              'hour, ten trials; coverage and width for five target coverages against split conformal with a 50:50 '
              'split; local coverage over the test period; batches of 24 hours and the mean as centre.',
         keywords='EnbPI, ensemble prediction intervals, bootstrap, leave-one-out residuals, conformal prediction, '
                  'time series, electricity load',
         consts=CONSTS + [ENB_CONSTS, ENB_COL], funcs=BASE + ENB + [g.enbpi_setup, g.enbpi_runs, g.fig_enbpi],
         run="print(json.dumps(fig_enbpi()['m'], indent=1))" + NOTE,
         charts=['aits_ch5_enbpi', 'aits_ch5_enbpi_local'], data=LOADDATA),
    dict(name='AITS_ch5_aci',
         desc='Replication of adaptive conformal inference (Gibbs and Candes 2021, Section 2.2) on NVIDIA and Bitcoin: '
              'squared daily returns of open prices, a GARCH(1,1) fitted every day on the last 1250 days, scores '
              '|V - s2| / s2, the empirical quantile of the last 1250 scores, alpha = 0.1, gamma = 0.005; local '
              'coverage over 500 days of the adaptive and the fixed level against a Bernoulli sequence; the path of '
              'the level; the step size gamma on the electricity-price scores.',
         keywords='adaptive conformal inference, ACI, GARCH, volatility, distribution shift, long-run coverage, '
                  'step size',
         consts=CONSTS + ['GAMMAS = [0.0005, 0.002, 0.005, 0.02, 0.05]'],
         funcs=BASE + PRICE + GARCH + [g.fig_aci, g.fig_gamma],
         run="print(json.dumps({k: v for k, v in fig_aci().items() if k in ('NVIDIA', 'Bitcoin')}, indent=1))\n"
             "print(json.dumps(fig_gamma(), indent=1))" + NOTE,
         charts=['aits_ch5_aci', 'aits_ch5_aci_alpha', 'aits_ch5_gamma'], data=MARKETDATA + '; ' + PRICEDATA),
    dict(name='AITS_ch5_pid',
         desc='Quantile tracking and conformal PID control (Angelopoulos, Candes and Tibshirani 2023) on the scores '
              'of the day-ahead electricity price: thresholds of the rolling window, ACI, quantile tracking and the '
              'PID controller (tangent integrator, AR(1) scorecaster) at 18:00 during the energy crisis; the bound of '
              'the long-run coverage gap of quantile tracking.',
         keywords='conformal PID control, quantile tracking, online conformal prediction, scorecaster, electricity '
                  'price',
         consts=CONSTS, funcs=BASE + PRICE + [g.fig_pid],
         run='print(json.dumps(fig_pid(), indent=1))' + NOTE, charts=['aits_ch5_pid'], data=PRICEDATA),
    dict(name='AITS_ch5_compare',
         desc='Coverage under drift: split conformal, rolling window, weighted conformal, ACI, quantile tracking, '
              'conformal PID and EnbPI on the day-ahead electricity prices (2021 to 2026) and five online methods on '
              'the Romanian day-ahead load (feedback delayed by one day); coverage, width, interval score, local '
              'coverage, coverage by volatility regime and by hour, Kupiec and Christoffersen tests of the misses; '
              'monthly coverage of ACI against its long-run guarantee.',
         keywords='conformal prediction, coverage under drift, interval score, local coverage, conditional coverage, '
                  'Kupiec test, Christoffersen test, electricity price, electricity load',
         consts=CONSTS, funcs=BASE + PRICE + ENB + [g.price_enbpi, g._tests, g.fig_compare, g.fig_mini],
         run="R = fig_compare()\nprint(json.dumps({k: {m: v[m] for m in ('cover', 'width', 'is')} for k, v in R['price'].items()}, indent=1))\n"
             "print(json.dumps({k: {m: v[m] for m in ('cover', 'width', 'is')} for k, v in R['load'].items()}, indent=1))\n"
             "print(json.dumps(fig_mini(), indent=1))" + NOTE,
         charts=['aits_ch5_compare_price', 'aits_ch5_local', 'aits_ch5_regime', 'aits_ch5_compare_load', 'aits_ch5_mini'],
         data=PRICEDATA + '; ' + LOADDATA),
    dict(name='AITS_ch5_de',
         desc='Second case study of coverage under drift: day-ahead electricity prices of the bidding zone '
              'Germany-Luxembourg with the design of the Romanian case study (autoregressive expert model refitted '
              'daily, calibration on 2020, test 2021 to 2026): local coverage of a fixed calibration set, coverage, '
              'width and interval score of split conformal, rolling window, weighted conformal, ACI, quantile '
              'tracking, conformal PID and EnbPI, local coverage of the adaptive methods, tests of the misses, and the '
              'same table for Romania.',
         keywords='conformal prediction, coverage under drift, electricity price, Germany-Luxembourg, Romania, ACI, '
                  'conformal PID, EnbPI, local coverage',
         consts=CONSTS, funcs=BASE + PRICE + ENB + [g.price_enbpi, g._tests, g.price_case, g.fig_de],
         run="R = fig_de()\nfor z, T in (('Germany-Luxembourg', R), ('Romania', R['ro'])):\n"
             "    print(z)\n    print(pd.DataFrame(T['m']).T[['cover', 'width', 'is', 'local_min']].round(3))" + NOTE,
         charts=['aits_ch5_de_drift', 'aits_ch5_de_compare', 'aits_ch5_de_local'],
         data=('Day-ahead prices of the bidding zone Germany-Luxembourg (Energy-Charts; Bundesnetzagentur, SMARD.de, '
               'CC BY 4.0), saved in data/energy of the AITS repository; ' + PRICEDATA)),
    dict(name='AITS_ch5_fm',
         desc='Conformalising the quantiles of foundation models: zero-shot deciles of Chronos-2, TimesFM 2.5 and TiRex '
              'for the Romanian day-ahead load (issue at 12:00 of the previous day, context of 56 days), coverage of '
              'the 0.1-0.9 interval overall and by hour, online conformalized quantile regression with a rolling '
              'window of 91 days per hour and a one-day delay, ACI; interval score and Diebold-Mariano tests against '
              'the pooled LightGBM with conformal intervals; results on the days after the release of all models.',
         keywords='foundation model, Chronos-2, TimesFM, TiRex, zero-shot, conformalized quantile regression, '
                  'calibration, electricity load',
         consts=CONSTS + [FM_COL], funcs=BASE + [g.fm_intervals, g._wis, g.fig_fm],
         run="R = fig_fm()\nprint(json.dumps({k: v['all'] for k, v in R['m'].items()}, indent=1))\nprint(json.dumps(R['dm'], indent=1))",
         charts=['aits_ch5_fm_cover', 'aits_ch5_fm_hour'], data=LOADDATA),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 5, title(5), HERE, data=DATA, submitted=SUBMITTED, install=INSTALL)
