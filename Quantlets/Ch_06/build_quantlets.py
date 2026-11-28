"""
build_quantlets.py -- Quantlet folders of Chapter 6 (AITS): neural networks for sequences (RNN, LSTM, GRU, TCN,
encoder-decoder, DeepAR)
=====================================================================================================================
Metainfo.txt + self-contained Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The
notebook code is taken from generate_all_charts.py (Chapter 6 and, for the load protocol, the point backtest and the M5
data, Chapters 3 and 4), aits_data.py and fm_core.py (inspect.getsource), so the Quantlets stay in sync with the slides.
The notebooks read the cached forecasts of the networks (Quantlets/Ch_06/cache) and train a network only when its cache
is missing.
Run:  python3 Quantlets/Ch_06/generate_all_charts.py && python3 Quantlets/Ch_06/build_quantlets.py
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

g3, g4 = g.g3, g.g4
SUBMITTED = 'Saturday, 28 November 2026'
LOADDATA = 'Romanian hourly electricity load (Energy-Charts, Fraunhofer ISE, ENTSO-E transparency data)'
ELECDATA = ('UCI ElectricityLoadDiagrams20112014 (Trindade 2015, CC BY 4.0): hourly load of 370 customers, 1 January to '
            '7 September 2014 (saved once in data/electricity of the AITS repository)')
M5DATA = ('M5 competition (Walmart unit sales, Kaggle 2020): store CA_1, department FOODS_3, sales, calendar and '
          'prices (saved once in data/m5 of the AITS repository)')
SIMDATA = 'Simulated data: the adding problem of Hochreiter and Schmidhuber (1997), sequences of 200 steps'
DATA = '; '.join([LOADDATA, ELECDATA, M5DATA, SIMDATA])
INSTALL = ('# LightGBM (gradient-boosted trees); PyTorch is preinstalled in Colab\n'
           'import importlib.util, subprocess, sys\n'
           "if importlib.util.find_spec('lightgbm') is None:\n"
           "    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'lightgbm'], check=True)")

DATA_CONSTS = [
    "import io, glob, time, itertools, urllib.error, subprocess, sys, matplotlib",
    "import torch",
    "# the data folder of the AITS repository if the notebook runs inside it; otherwise data/ of the session (Colab)",
    "DATA_DIR = next((os.path.join(d, 'data') for d in ('.', '..', '../..', '../../..')",
    "                 if os.path.isdir(os.path.join(d, 'data', 'energy'))), 'data')",
    "# the folder of the chapter scripts (cached forecasts of the networks in HERE/cache)",
    "HERE = next((os.path.join(d, 'Quantlets', 'Ch_06') for d in ('.', '..', '../..', '../../..')",
    "             if os.path.isdir(os.path.join(d, 'Quantlets', 'Ch_06'))), '.')",
    "CACHE_RAW = 'https://raw.githubusercontent.com/danpele/AI-Time-Series-Forecasting/main/Quantlets/Ch_06/cache/'",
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

# the constants and functions of the Chapter 3 and Chapter 4 chart scripts used here
CH3_CONSTS = module_body(g3, 'SEED = 2026', 'def save(')
CH4_CONSTS = module_body(g4, "warnings.filterwarnings('ignore')", 'def save(')
CH3F = [g3.lgbm, g3.load_frame, g3.day_ahead_origins, g3.Cal, g3.direct_feats, g3.train_issues, g3.m5_data, g3.m5_long,
        g3.m5_features, g3.rmsse_m5]
BRIDGE3 = ('# the Chapter 3 functions under the name g3 of the chart scripts\n'
           'g3 = types.SimpleNamespace(LOAD_EVAL=LOAD_EVAL, ISSUE_GAP=ISSUE_GAP, TRAIN_DAYS=TRAIN_DAYS, '
           'REFIT_DAYS=REFIT_DAYS, M5_H=M5_H, M5_TRAIN_END=M5_TRAIN_END,\n'
           '                           lgbm=lgbm, load_frame=load_frame, day_ahead_origins=day_ahead_origins, Cal=Cal,\n'
           '                           direct_feats=direct_feats, train_issues=train_issues, m5_data=m5_data,\n'
           '                           m5_long=m5_long, m5_features=m5_features, rmsse_m5=rmsse_m5)')
CH4F = [g4._npz, g4.load_setup, g4._windows, g4.run_point, g4.empirical, g4.m5_means, g4.nb_dispersion,
        g4.count_quantiles, g4.spl_m5]
BRIDGE4 = ('# the Chapter 4 functions under the name g4 of the chart script (load_setup is redefined below for Chapter 6)\n'
           'g4 = types.SimpleNamespace(M5_LEVELS=M5_LEVELS, load_setup=load_setup, run_point=run_point, empirical=empirical,\n'
           '                           m5_means=m5_means, nb_dispersion=nb_dispersion, count_quantiles=count_quantiles,\n'
           '                           spl_m5=spl_m5)')
CH6_CONSTS = module_body(g, "warnings.filterwarnings('ignore')", 'def save(')
# in the notebooks the networks are trained in the same process, with one PyTorch thread (LightGBM and PyTorch ship
# different OpenMP runtimes on macOS); a cached forecast is read locally or from the repository before any training
RUN_NETS = '''NET['threads'] = 1
torch.set_num_threads(1)


def _npz6(name, fn):
    """Cached dictionary of arrays (Quantlets/Ch_06/cache, locally or from the AITS repository), else computed."""
    p = cache_path(name)
    if not os.path.exists(p):
        try:
            urllib.request.urlretrieve(CACHE_RAW + name + '.npz', p)
        except Exception:                                   # noqa: BLE001
            np.savez_compressed(p, **fn())
    z = np.load(p, allow_pickle=False)
    return {k: z[k] for k in z.files}


def nets(name, *args):
    """The cached result of a network task (Quantlets/Ch_06/cache, locally or from the AITS repository); if there is
    no cache, the task is computed here (the load backtests take from minutes to an hour each on a laptop)."""
    p = cache_path(name)
    if not os.path.exists(p):
        try:
            urllib.request.urlretrieve(CACHE_RAW + name + '.npz', p)
        except Exception:                                   # noqa: BLE001
            nets_main([str(a) for a in args])
    z = np.load(p, allow_pickle=False)
    return {k: z[k] for k in z.files}'''
CONSTS = (DATA_CONSTS + ['import json, warnings', 'from scipy import stats', src(*DATAF), src(*SCORES), FMNS,
                         CH3_CONSTS, f'FEATS_ALL = {g3.FEATS_ALL!r}', src(*CH3F),
                         "LOAD_EVAL, ISSUE_GAP, TRAIN_DAYS, REFIT_DAYS = '2025-01-01', 12, 364, 28",
                         "M5_DIR = os.path.join(DATA_DIR, 'm5')", BRIDGE3, CH4_CONSTS, src(*CH4F), BRIDGE4, CH6_CONSTS])

BASE = [g.save, g.day_str, g.cache_path]
NETF = [g.covariates, g.seq_data, g.tcn_stack, g.seq_net, g.n_params, g.split_windows, g.fit_seq, g.predict_seq]
DEEPARF = [g.deepar_net, g.deepar_fit, g.deepar_sample, g.fit_deepar_load, g.predict_deepar_load]
LOADF = [g.load_setup, g.run_load_net, g.load_net]
OTHERF = [g.unrolled_grads, g.run_bptt, g.run_context, g.adding_data, g.adding_net, g.run_adding, g.adding_key,
          g.elec_data, g.elec_setup, g.run_elec, g.elec_net, g.elec_lgb_feats, g.run_elec_lgb, g.m5_cov, g.run_m5,
          g.nets_main]
ENGINE = BASE + NETF + DEEPARF + LOADF + OTHERF       # everything the network tasks need, the same in every notebook
NOTE = ('\n\n# The forecasts of the networks are read from Quantlets/Ch_06/cache (locally or from the AITS repository).\n'
        '# Without the cache the networks are trained here.')

QUANTLETS = [
    dict(name='AITS_ch6_bptt',
         desc='Backpropagation through time on the Romanian hourly load: norm of the gradient of the loss with respect '
              'to the hidden state k steps back for a recurrent network, an LSTM and a GRU of 64 units (explicit '
              'unrolling of the recursions), at initialisation and after training on the first training window; the '
              'scalar recursion as a worked example; validation error of the three networks against the length of the '
              'input window (24 to 336 hours, three seeds).',
         keywords='recurrent neural network, backpropagation through time, vanishing gradient, LSTM, GRU, input window, '
                  'electricity load',
         consts=CONSTS + [RUN_NETS], funcs=ENGINE + [g.fig_bptt, g.fig_context],
         run='print(json.dumps(fig_bptt(), indent=1))\nprint(json.dumps(fig_context(), indent=1))' + NOTE,
         charts=['aits_ch6_bptt', 'aits_ch6_context'], data=LOADDATA),
    dict(name='AITS_ch6_tcn',
         desc='Receptive field of temporal convolutional networks: residual blocks with two causal convolutions of '
              'kernel size k, with dilation doubling in each block (1 + 2 (k - 1)(2^n - 1)) and without dilation '
              '(1 + 2 (k - 1) n); the depth needed to see a day, a week and a year of hourly data.',
         keywords='temporal convolutional network, dilated causal convolution, receptive field, WaveNet',
         consts=['import json, warnings, matplotlib', "TCN = dict(k=3, levels=6, channels=32)"],
         funcs=[g.save, g.receptive_field, g.fig_tcn],
         run='print(json.dumps(fig_tcn(), indent=1))', charts=['aits_ch6_tcn'], data='Formulas only (no data)'),
    dict(name='AITS_ch6_adding',
         desc='The adding problem of Hochreiter and Schmidhuber (1997) with the settings of Bai, Kolter and Koltun '
              '(2018, Section 5.2 and Tables 2-3 of the supplement), sequence length 200: a TCN (kernel 6, 7 blocks, 27 '
              'channels), an LSTM (2 layers of 77 units, SGD and Adam), a GRU and a recurrent network of about 70,000 '
              'weights; test mean squared error against the training iteration (batches of 32, 7,000 iterations).',
         keywords='adding problem, long memory, temporal convolutional network, LSTM, GRU, recurrent neural network',
         consts=CONSTS + [RUN_NETS], funcs=ENGINE + [g.fig_adding],
         run='print(json.dumps(fig_adding(), indent=1))' + NOTE, charts=['aits_ch6_adding'], data=SIMDATA),
    dict(name='AITS_ch6_load',
         desc='Day-ahead forecasts of the Romanian hourly load on the rolling origins of Chapters 3 and 4 (issue at 12:00 '
              'of the previous day, the 24 hours of the next day, sliding 364-day window, refit every 28 days): a '
              'multilayer perceptron, a recurrent network, LSTM, GRU, a temporal convolutional network, an '
              'encoder-decoder LSTM and DeepAR, against the seasonal naive and the pooled LightGBM; MAE, RMSE, MASE, MAE '
              'by hour, Diebold-Mariano tests with the Bonferroni correction, the spread across five random seeds and '
              'the forecast averaged over them; quantiles and sample paths of DeepAR: CRPS, coverage and PIT against '
              'the past-error methods of Chapter 4.',
         keywords='LSTM, GRU, temporal convolutional network, encoder-decoder, DeepAR, LightGBM, electricity load, '
                  'day-ahead forecast, Diebold-Mariano, random seeds, CRPS',
         consts=CONSTS + [RUN_NETS],
         funcs=ENGINE + [g.load_forecasts, g.mase_scales, g.load_eval, g.fig_load, g.fig_week, g.fig_seeds,
                         g.deepar_prob, g.fig_deepar],
         run='print(json.dumps({k: v for k, v in fig_load().items() if k != "m"}, indent=1))\n'
             'print(json.dumps(fig_week(), indent=1))\nprint(json.dumps(fig_seeds(), indent=1))\n'
             'print(json.dumps({k: v for k, v in fig_deepar().items() if k != "m"}, indent=1))' + NOTE,
         charts=['aits_ch6_week', 'aits_ch6_load_scores', 'aits_ch6_hour', 'aits_ch6_seeds', 'aits_ch6_deepar_fan',
                 'aits_ch6_load_prob'], data=LOADDATA),
    dict(name='AITS_ch6_elec',
         desc='Replication of the electricity experiment of Salinas, Flunkert, Gasthaus and Januschowski (2020): 370 '
              'customers, training range 1 January to 31 August 2014, seven rolling day-ahead windows with one model, '
              'conditioning range 168 hours, three LSTM layers of 40 cells, customer embedding, Gaussian likelihood, '
              'scaling by the mean and weighted sampling, 500,000 training windows, 200 sample paths; ND, NRMSE and '
              'rho-risks against the seasonal naive, a global LightGBM and DeepAR without scale handling; coverage of '
              'the forecast quantiles; Diebold-Mariano tests on the hourly losses.',
         keywords='DeepAR, electricity, global model, scale handling, normalised deviation, rho-risk, calibration, '
                  'LightGBM',
         consts=CONSTS + [RUN_NETS], funcs=ENGINE + [g.rho_risk, g.elec_eval, g.fig_elec],
         run='print(json.dumps({k: v for k, v in fig_elec().items() if k != "m"}, indent=1))' + NOTE,
         charts=['aits_ch6_elec_data', 'aits_ch6_elec_scores', 'aits_ch6_elec_calib'], data=ELECDATA),
    dict(name='AITS_ch6_m5',
         desc='DeepAR with the negative binomial likelihood on the M5 sales of store CA_1, department FOODS_3 (823 '
              'products, 28 test days): conditioning range 56 days, three LSTM layers of 40 cells, product embedding, '
              'calendar, price and age covariates, 200 sample paths; WRMSSE of the mean forecast and the weighted '
              'scaled pinball loss of the quantiles against the global LightGBM (Tweedie) of Chapter 3 and the count '
              'laws of Chapter 4; paired comparison across products; randomised PIT.',
         keywords='DeepAR, negative binomial, M5, intermittent demand, WRMSSE, scaled pinball loss, randomised PIT, '
                  'global model',
         consts=CONSTS + [RUN_NETS], funcs=ENGINE + [g.fig_m5],
         run="print(json.dumps({k: v for k, v in fig_m5().items() if k in ('wrmsse', 'wspl', 'pair')}, indent=1))" + NOTE,
         charts=['aits_ch6_m5_scores', 'aits_ch6_m5_pit'], data=M5DATA),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 6, title(6), HERE, data=DATA, submitted=SUBMITTED, install=INSTALL)
