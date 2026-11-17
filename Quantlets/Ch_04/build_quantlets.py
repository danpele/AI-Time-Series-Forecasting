"""
build_quantlets.py -- Quantlet folders of Chapter 4 (AITS): probabilistic forecasting, quantiles, distributions and
proper scoring rules
=====================================================================================================================
Metainfo.txt + self-contained Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The
notebook code is taken from generate_all_charts.py (Chapter 4 and, for the load features and the M5 data, Chapter 3),
aits_data.py and fm_core.py (inspect.getsource), so the Quantlets stay in sync with the slides.
Run:  python3 Quantlets/Ch_04/generate_all_charts.py && python3 Quantlets/Ch_04/build_quantlets.py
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

g3 = g.g3
SUBMITTED = 'Wednesday, 18 November 2026'
LOADDATA = 'Romanian hourly electricity load (Energy-Charts, Fraunhofer ISE, ENTSO-E transparency data)'
M5DATA = ('M5 competition (Walmart unit sales, Kaggle 2020): store CA_1, department FOODS_3, sales, calendar and '
          'prices (saved once in data/m5 of the AITS repository)')
SIMDATA = 'Simulated data: the design of Table 1 of Gneiting, Balabdaoui and Raftery (2007)'
DATA = '; '.join([LOADDATA, M5DATA, SIMDATA])
INSTALL = ('# LightGBM (gradient-boosted trees); PyTorch is preinstalled in Colab\n'
           'import importlib.util, subprocess, sys\n'
           "if importlib.util.find_spec('lightgbm') is None:\n"
           "    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'lightgbm'], check=True)")

DATA_CONSTS = [
    "import io, glob, time, itertools, urllib.error",
    "# the data folder of the AITS repository if the notebook runs inside it; otherwise data/ of the session (Colab)",
    "DATA_DIR = next((os.path.join(d, 'data') for d in ('.', '..', '../..', '../../..')",
    "                 if os.path.isdir(os.path.join(d, 'data', 'energy'))), 'data')",
    f"DATA_RAW = {dmod.DATA_RAW!r}",
    f"LOAD_API = {dmod.LOAD_API!r}",
    f"LOAD_START = {dmod.LOAD_START!r}",
    f"UA = {dmod.UA!r}",
]
DATAF = [dmod._get, dmod.download_ro_load, dmod.ro_load_hourly, dmod.ro_load_series, dmod.orthodox_easter,
         dmod.ro_holidays]
SCORES = [fm.pinball, fm.crps_q, fm.interval_score, fm.hac_var, fm.dm_test]
FMNS = ('import types\n# the scoring functions of fm_core.py under the name fm of the chart script\n'
        'fm = types.SimpleNamespace(pinball=pinball, crps_q=crps_q, interval_score=interval_score, dm_test=dm_test)')

# the constants of the Chapter 3 chart script used here (protocol, LightGBM settings, M5) and of Chapter 4
CH3_CONSTS = module_body(g3, 'SEED = 2026', 'def save(')
CH4_CONSTS = module_body(g, "warnings.filterwarnings('ignore')", 'def save(')
LOADCORE3 = [g3.lgbm, g3.load_frame, g3.day_ahead_origins, g3.Cal, g3.direct_feats, g3.train_issues]
BRIDGE = ('# the Chapter 3 functions used by Chapter 4, under the name g3 of the chart script\n'
          'g3 = types.SimpleNamespace(LOAD_EVAL=LOAD_EVAL, ISSUE_GAP=ISSUE_GAP, TRAIN_DAYS=TRAIN_DAYS, '
          'REFIT_DAYS=REFIT_DAYS, M5_H=M5_H, M5_TRAIN_END=M5_TRAIN_END,\n'
          '                           lgbm=lgbm, load_frame=load_frame, day_ahead_origins=day_ahead_origins, Cal=Cal,\n'
          '                           direct_feats=direct_feats, train_issues=train_issues, m5_data=m5_data,\n'
          '                           m5_long=m5_long, m5_features=m5_features)\n'
          'fm = types.SimpleNamespace(pinball=pinball, crps_q=crps_q, interval_score=interval_score, dm_test=dm_test)')
CONSTS = (DATA_CONSTS + ['import json, warnings, matplotlib', 'from scipy import stats', src(*DATAF), src(*SCORES),
                         CH3_CONSTS, f'FEATS_ALL = {g3.FEATS_ALL!r}', src(*LOADCORE3, g3.m5_data, g3.m5_long, g3.m5_features),
                         "LOAD_EVAL, ISSUE_GAP, TRAIN_DAYS, REFIT_DAYS = '2025-01-01', 12, 364, 28",
                         "M5_DIR = os.path.join(DATA_DIR, 'm5')", BRIDGE, CH4_CONSTS])

# in the notebooks the networks are trained in the same process (the OpenMP clash of the chart script is macOS only)
RUN_NETS = '''def run_nets(y, cal, org):
    """Gaussian and Student-t outputs; the parameters of the predictive law for every origin and target hour."""
    return _run_nets(y, cal, org)'''

BASE = [g.save, g.day_str, g._npz]
LOADF = [g.load_setup, g.linear_design, g._windows, g.run_point, g.empirical, g.run_quantile_models, g._net_fit,
         g._net_params]
LOADF2 = [g._run_nets, g.load_forecasts, g._pit_bins, g.load_eval, g.insample_check]
LOADNOTE = ('\n\n# The first run trains 19 quantile LightGBM models, 19 linear quantile regressions and two networks at '
            'every\n# refit of the backtest (about an hour on a laptop) and keeps the forecasts in data/m4/_cache.')

QUANTLETS = [
    dict(name='AITS_ch4_scores',
         desc='Pinball loss and proper scoring rules: the pinball loss for the levels 0.1, 0.5 and 0.9 and its expected '
              'value under a gamma law (minimum at the quantile); expected logarithmic score, CRPS and linear score of '
              'Gaussian forecasts N(0, s^2) when the observation is N(0, 1) (the two proper scores are minimised at '
              's = 1, the improper linear score rewards s -> 0); CRPS of N(0, 1) at y = 1 in closed form and from 19 '
              'and 999 quantile levels.',
         keywords='pinball loss, quantile loss, proper scoring rule, CRPS, logarithmic score, linear score, '
                  'probabilistic forecasting',
         consts=['import json, warnings, matplotlib', 'from scipy import stats', src(*SCORES), FMNS,
                 module_body(g, 'TAUS = ', 'I90 = ')],
         funcs=[g.save, g.fig_pinball, g.crps_normal, g.fig_proper, g.worked_crps],
         run='print(json.dumps(fig_pinball(), indent=1))\nprint(json.dumps(fig_proper(), indent=1))\n'
             'print(json.dumps(worked_crps(), indent=1))',
         charts=['aits_ch4_pinball', 'aits_ch4_proper'], data=SIMDATA),
    dict(name='AITS_ch4_gbr',
         desc='Replication of the simulation study of Gneiting, Balabdaoui and Raftery (2007, Table 1): nature draws '
              'G_t = N(mu_t, 1) with mu_t ~ N(0, 1); the ideal, climatological, unfocused and Hamill\'s forecasters, '
              '10,000 cases; PIT histograms (all essentially uniform), mean CRPS and logarithmic score, coverage and '
              'mean width of the central 50% and 90% intervals, against Tables 3, 4 and 5 of the paper.',
         keywords='calibration, sharpness, probability integral transform, PIT histogram, CRPS, logarithmic score, '
                  'Gneiting Balabdaoui Raftery',
         consts=['import json, warnings, matplotlib', 'from scipy import stats', src(*SCORES), FMNS, "SEED = 2026", "GBR_N = 10000"],
         funcs=[g.save, g.gbr_sim, g._crps_num, g._quantile_num, g.fig_gbr],
         run="print(json.dumps(fig_gbr(), indent=1))",
         charts=['aits_ch4_gbr_pit', 'aits_ch4_gbr_scores'], data=SIMDATA),
    dict(name='AITS_ch4_load',
         desc='Probabilistic day-ahead forecasts of the Romanian hourly load (issue at 12:00 of the previous day, the 24 '
              'hours of the next day, 19 quantile levels from 0.05 to 0.95, sliding 364-day window, refit every 28 '
              'days): seasonal naive and pooled LightGBM with the empirical quantiles of their past errors, linear '
              'quantile regression, quantile LightGBM, and networks with a Gaussian and a Student-t output trained by '
              'maximum likelihood; CRPS, pinball loss by level, coverage and interval score, PIT histograms, '
              'reliability diagram, CRPS by hour, quantile crossing, Diebold-Mariano tests; a fan chart of one week.',
         keywords='quantile regression, quantile LightGBM, distributional neural network, Student-t, CRPS, PIT, '
                  'reliability diagram, quantile crossing, electricity load, day-ahead forecast',
         consts=CONSTS + [RUN_NETS], funcs=BASE + LOADF + LOADF2 + [g.fig_load, g.fig_fan, g.fig_crossing],
         run='print(json.dumps({k: v for k, v in fig_load().items() if k != "m"}, indent=1))\n'
             'print(json.dumps(fig_fan(), indent=1))\nprint(json.dumps(fig_crossing(), indent=1))' + LOADNOTE,
         charts=['aits_ch4_fan', 'aits_ch4_load_scores', 'aits_ch4_load_pinball', 'aits_ch4_load_pit',
                 'aits_ch4_load_reliability', 'aits_ch4_load_hour', 'aits_ch4_crossing'], data=LOADDATA),
    dict(name='AITS_ch4_paths',
         desc='Sample paths of the 24 hours of the day-ahead load: the pooled LightGBM forecast plus past errors drawn '
              'hour by hour (independent hours) or as whole past days (whole-day error paths), 200 paths per day; '
              'energy score, variogram score of order 0.5 and the coverage of the 90% interval of the daily energy; '
              'Diebold-Mariano tests.',
         keywords='sample paths, energy score, variogram score, multivariate forecast, dependence, electricity load',
         consts=CONSTS, funcs=BASE + [g.load_setup, g._windows, g.run_point, g.energy_score, g.variogram_score,
                                      g.fig_paths],
         run='print(json.dumps(fig_paths(), indent=1))',
         charts=['aits_ch4_paths_example', 'aits_ch4_paths_scores'], data=LOADDATA),
    dict(name='AITS_ch4_m5',
         desc='Count laws for the M5 sales of store CA_1, department FOODS_3 (823 products, 28 test days): Poisson and '
              'negative binomial laws around the 28-day mean and around the global LightGBM (Tweedie) mean of Chapter '
              '3, against the empirical quantiles of the last 28 days; weighted scaled pinball loss of the M5 '
              'uncertainty competition (nine levels, revenue weights; Makridakis et al. 2022), coverage, randomised PIT '
              '(Czado, Gneiting and Held 2009).',
         keywords='M5 uncertainty, scaled pinball loss, negative binomial, Poisson, count data, randomised PIT, '
                  'intermittent demand',
         consts=CONSTS, funcs=[g.save, g.m5_means, g.spl_m5, g.nb_dispersion, g.count_quantiles, g.fig_m5],
         run="print(json.dumps({k: v for k, v in fig_m5().items() if k in ('wspl', 'cover95')}, indent=1))",
         charts=['aits_ch4_m5_spl', 'aits_ch4_m5_pit'], data=M5DATA),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 4, title(4), HERE, data=DATA, submitted=SUBMITTED, install=INSTALL)
