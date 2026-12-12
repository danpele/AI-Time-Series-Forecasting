"""
build_quantlets.py -- Quantlet folders of Chapter 7 (AITS): neural basis expansion and MLP forecasters (N-BEATS,
N-HiTS, TiDE)
=================================================================================================================
Metainfo.txt + self-contained Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The
notebook code is taken from generate_all_charts.py and basis_nets.py (inspect.getsource), so the Quantlets stay in sync
with the slides. The notebooks read the forecasts of the trained networks from Quantlets/Ch_07/cache (locally or from
the AITS repository); the networks themselves are trained by ch7_nets.py (GPU recommended), whose classes are shown in
the notebooks for reading.
Run:  python3 Quantlets/Ch_07/generate_all_charts.py && python3 Quantlets/Ch_07/build_quantlets.py
      python3 notebooks/add_colab_banner.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import torch                                    # noqa: E402,F401  (before the chart script, which stubs it otherwise)
import generate_all_charts as g                 # noqa: E402
from aits_quantlets import build_all, src       # noqa: E402

SUBMITTED = 'Friday, 11 December 2026'
M4DATA = ('M4 competition, hourly series (Makridakis, Spyrou and Assimakopoulos 2020): 414 series, horizon 48 '
          '(saved once in data/m4 of the AITS repository)')
ETTDATA = ('Electricity Transformer Temperature data sets ETTm2 (15-minute) and ETTh1 (hourly) of Zhou et al. (2021), '
           'July 2016 to June 2018 (github.com/zhouhaoyi/ETDataset)')
LOADDATA = 'Romanian hourly electricity load (Energy-Charts, Fraunhofer ISE, ENTSO-E transparency data)'
DATA = '; '.join([M4DATA, ETTDATA, LOADDATA])

SETUP = '''import math, importlib.util, sys, matplotlib, matplotlib.dates
import types
# the data folder and the chapter folder of the AITS repository if the notebook runs inside it; else folders of the
# session (Colab), filled from the repository and from the ETT repository of Zhou et al. (2021)
DATA_DIR = next((os.path.join(d, 'data') for d in ('.', '..', '../..', '../../..')
                 if os.path.isdir(os.path.join(d, 'data', 'm4'))), 'data')
HERE = next((os.path.join(d, 'Quantlets', 'Ch_07') for d in ('.', '..', '../..', '../../..')
             if os.path.isdir(os.path.join(d, 'Quantlets', 'Ch_07'))), '.')
CACHE = os.path.join(HERE, 'cache')
os.makedirs(CACHE, exist_ok=True)
RAW = 'https://raw.githubusercontent.com/danpele/AI-Time-Series-Forecasting/main/'
ETT_RAW = 'https://raw.githubusercontent.com/zhouhaoyi/ETDataset/main/ETT-small/'


def fetch(path, url):
    """Download a file once if it is not there."""
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return path


def have(*names):
    """The cached results of the trained networks (Quantlets/Ch_07/cache), locally or from the AITS repository."""
    for n in names:
        try:
            fetch(os.path.join(CACHE, n + '.npz'), RAW + 'Quantlets/Ch_07/cache/' + n + '.npz')
        except Exception:                                   # noqa: BLE001
            return False
    return True


def cache(name):
    if not have(name):
        return None
    z = np.load(os.path.join(CACHE, name + '.npz'), allow_pickle=False)
    return {k: z[k] for k in z.files}


def get_data():
    for f in ('Hourly-train.csv', 'Hourly-test.csv'):
        fetch(os.path.join(DATA_DIR, 'm4', f), RAW + 'data/m4/' + f)
    for f in ('ETTm2.csv', 'ETTh1.csv'):
        fetch(os.path.join(DATA_DIR, 'ett', f), ETT_RAW + f)


class Missing(Exception):
    pass'''


def consts(names):
    return [SETUP, '\n'.join(f'{n} = {getattr(g, n)!r}' for n in names)]


BASE = ['M4_H', 'M4_M', 'M4_LOSSES', 'M4_MULTS', 'M4_EXAMPLE', 'ETT_H', 'NHITS_KERNELS', 'NHITS_RATIOS', 'SPLITS',
        'TIDE_L', 'LOAD_MODELS', 'M4_PUB', 'NAIVE2', 'PUB']
COLS = ("COL = {'G': st.MainBlue, 'I': st.IDAred, 'GI': st.Forest, 'nhits': st.IDAred, 'nbeats': st.MainBlue,\n"
        "       'tide': st.Forest, 'snaive': st.Amber, 'lgb': st.Purple, 'rnn': st.Orange, 'tcn': st.Teal,\n"
        "       'nbeats_i': st.MainBlue, 'pub': st.DarkText}\n"
        f"NAMES = {g.NAMES!r}")
CONSTS = consts(BASE) + [COLS]
COMMON = [g.save, g.need, g.boot_mean_ci]
NOTE = ('\n\n# The forecasts of the networks are read from Quantlets/Ch_07/cache (locally or from the AITS repository);\n'
        '# the networks are trained by ch7_nets.py of the repository.')
NETS = ('# The networks (basis_nets.py of the repository), shown for reading; the training loops are in ch7_nets.py\n'
        'import torch\nfrom torch import nn\n\n')

QUANTLETS = [
    dict(name='AITS_ch7_bases',
         desc='The fixed bases of the interpretable N-BEATS (Oreshkin, Carpov, Chapados and Bengio 2020): the '
              'polynomial trend basis of degree 2 and the Fourier seasonality basis with floor(H/2 - 1) harmonics on '
              'the grid t = (0, ..., H - 1)/H for H = 48; weight counts of a generic N-BEATS block and of the N-HiTS '
              'blocks at the horizon 720.',
         keywords='N-BEATS, basis expansion, polynomial trend, Fourier series, seasonality, N-HiTS, number of weights',
         consts=CONSTS, funcs=COMMON + [g.trend_basis, g.season_basis, g.fig_bases, g.worked],
         run='print(json.dumps(fig_bases(), indent=1))\nprint(json.dumps(worked(), indent=1))',
         charts=['aits_ch7_bases'], data='Formulas only (no data)'),
    dict(name='AITS_ch7_m4',
         desc='Replication of N-BEATS (Oreshkin et al. 2020) on the 414 hourly series of M4, horizon 48: 18 generic '
              'networks (30 stacks of one block, four layers of 512) and 18 interpretable networks (trend and '
              'seasonality stacks), trained with the sMAPE, MAPE and MASE losses on look-backs of 2H to 7H, combined '
              'by the median; sMAPE, MASE and OWA against Naive2, the seasonal naive, Theta, ETS, ARIMA, the global '
              'LightGBM of Chapter 3 and the M4 winner; bootstrap intervals over series; the decomposition of the '
              'interpretable forecast into level, trend and seasonality; OWA against the size of the ensemble.',
         keywords='N-BEATS, M4 competition, hourly data, ensemble, sMAPE, MASE, OWA, interpretable deep learning',
         consts=CONSTS, funcs=COMMON + [g.m4_data, g.m4_member_keys, g.m4_scores, g.summary, g.m4_benchmarks,
                                        g.fig_m4],
         run='get_data()\nr = fig_m4()\nprint(json.dumps({k: v for k, v in r.items() if k != "members"}, indent=1, '
             'default=float))' + NOTE,
         charts=['aits_ch7_m4_scores', 'aits_ch7_m4_example', 'aits_ch7_m4_decomp', 'aits_ch7_m4_stacks',
                 'aits_ch7_m4_ensemble'], data=M4DATA),
    dict(name='AITS_ch7_ett',
         desc='Replication of N-HiTS (Challu et al. 2023) on ETTm2 with the settings of their Table A3: look-back '
              '5H, three stacks of one block with two layers of 512 units, MAE loss, 1,000 steps, kernels and '
              'downsampling factors chosen with the seed on the validation part over 20 random draws; N-BEATS without '
              'pooling and interpolation as the baseline; horizons 96, 192, 336 and 720; MSE and MAE on the '
              'standardised test part against the published values; the stack outputs, the search and the cost in '
              'weights and seconds; max-pooling and linear interpolation on a window of the oil temperature.',
         keywords='N-HiTS, N-BEATS, long-horizon forecasting, ETTm2, multi-rate sampling, hierarchical '
                  'interpolation, hyperparameter search',
         consts=CONSTS, funcs=COMMON + [g.ett_frame, g.ett_split, g.fig_ett_data, g.fig_pool, g.ett_results,
                                        g.fig_ett],
         run='get_data()\nprint(json.dumps(fig_ett_data(), indent=1, default=float))\n'
             'print(json.dumps(fig_pool(), indent=1, default=float))\n'
             'print(json.dumps(fig_ett(), indent=1, default=float))' + NOTE,
         charts=['aits_ch7_ett_data', 'aits_ch7_pool', 'aits_ch7_ett_scores', 'aits_ch7_nhits_stacks',
                 'aits_ch7_ett_search', 'aits_ch7_ett_cost'], data=ETTDATA),
]
if g.have(*[f'ch7_ett_{d}_tide_{h}' for d in ('ETTm2', 'ETTh1') for h in g.ETT_H]):
    import basis_nets as bn                     # noqa: E402
    QUANTLETS.append(dict(
        name='AITS_ch7_tide',
        desc='Replication of TiDE (Das et al. 2023) on ETTh1 and ETTm2 with the hyperparameters of their Table 8: '
             'look-back 720, feature projection of the time covariates, dense encoder and decoder of residual blocks, '
             'temporal decoder, global linear residual and reversible instance normalisation; three seeds per '
             'horizon (96 to 720); MSE and MAE on the standardised test part against the published values of TiDE, '
             'N-HiTS and DLinear, and against the N-HiTS of this chapter.',
        keywords='TiDE, dense encoder, MLP, long-horizon forecasting, ETTh1, ETTm2, reversible instance normalisation',
        consts=CONSTS + [NETS + src(bn.ResBlock, bn.TiDE)], funcs=COMMON + [g.ett_frame, g.ett_split, g.fig_tide],
        run='get_data()\nprint(json.dumps(fig_tide(), indent=1, default=float))' + NOTE,
        charts=['aits_ch7_tide_scores', 'aits_ch7_tide_example'], data=ETTDATA))

if g.have(*[f'ch7_load_{m}' for m in g.LOAD_MODELS] + ['ch7_load_bench']):
    import fm_core as fm                        # noqa: E402
    FMNS = ('import types\n# the Diebold-Mariano test of fm_core.py under the name fm of the chart script\n'
            'fm = types.SimpleNamespace(dm_test=dm_test)\n\n\n'
            'def g6_module():\n    raise RuntimeError("the Chapter 6 backtest is read from cache/ch7_load_bench.npz")')
    QUANTLETS.append(dict(
        name='AITS_ch7_load',
        desc='N-BEATS-I, N-HiTS and TiDE on the Romanian hourly load with the day-ahead protocol of Chapters 3 to 6 '
             '(issue at 12:00 of the previous day, the 24 hours of the next day, sliding 364-day window, refit every 28 '
             'days, 681 forecast days from 1 January 2025): MAE, RMSE and MASE against the seasonal naive, the pooled '
             'LightGBM of Chapter 3 and the networks of Chapter 6; Diebold-Mariano tests with the Harvey-Leybourne-'
             'Newbold correction and the Bonferroni correction; the average of the three networks; the trend and '
             'seasonality stacks of N-BEATS-I by hour of the day; one week of forecasts.',
        keywords='N-BEATS, N-HiTS, TiDE, electricity load, day-ahead forecast, Diebold-Mariano, LightGBM, '
                 'interpretable stacks',
        consts=CONSTS + [f'LOAD_BENCH = {g.LOAD_BENCH!r}', src(fm.hac_var, fm.dm_test), FMNS],
        funcs=COMMON + [g.load_bench, g.fig_load],
        run='R = fig_load()\nprint(json.dumps({k: v for k, v in R.items() if k != "m"}, indent=1, default=float))\n'
            'print(pd.DataFrame(R["m"]).T[["mae", "rmse", "mase"]].astype(float).round(3))' + NOTE,
        charts=['aits_ch7_load_scores', 'aits_ch7_load_stacks'], data=LOADDATA))

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 7, title(7), HERE, data=DATA, submitted=SUBMITTED)
