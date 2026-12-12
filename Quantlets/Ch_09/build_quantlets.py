"""
build_quantlets.py -- Quantlet folders of Chapter 9 (AITS): linear and mixer models and the long-horizon benchmark
debate
==================================================================================================================
Metainfo.txt + self-contained Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The
notebook code is taken from generate_all_charts.py and mix_nets.py (inspect.getsource), so the Quantlets stay in sync
with the slides. The notebooks read the forecasts of the trained models from Quantlets/Ch_09/cache (and the Chapter 7
and 8 caches used for comparison), locally or from the AITS repository; the models are trained by ch9_nets.py, whose
classes are shown in the notebooks for reading.
Run:  python3 Quantlets/Ch_09/generate_all_charts.py && python3 Quantlets/Ch_09/build_quantlets.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import generate_all_charts as g                 # noqa: E402
from aits_quantlets import build_all, src       # noqa: E402

SUBMITTED = 'Saturday, 12 December 2026'
ETTDATA = ('Electricity Transformer Temperature data sets ETTh1 (hourly) and ETTm2 (15-minute) of Zhou et al. (2021), '
           'July 2016 to June 2018 (github.com/zhouhaoyi/ETDataset)')
WDATA = ('Weather station Beutenberg of the Max Planck Institute for Biogeochemistry, Jena: 21 variables every 10 '
         'minutes in 2020, CC BY 4.0 (www.bgc-jena.mpg.de/wetter; saved once in data/weather of the AITS repository)')
DATA = '; '.join([ETTDATA, WDATA])

SETUP = '''import math, sys, matplotlib, matplotlib.dates, matplotlib.ticker
# the data folder and the cache folders of the AITS repository if the notebook runs inside it; else folders of the
# session (Colab), filled from the repository and from the ETT repository of Zhou et al. (2021)
ROOT = next((d for d in ('.', '..', '../..', '../../..') if os.path.isdir(os.path.join(d, 'Quantlets', 'Ch_09'))), '.')
DATA_DIR = os.path.join(ROOT, 'data')
CACHES = {n: os.path.join(ROOT, 'Quantlets', f'Ch_{n:02d}', 'cache') for n in (7, 8, 9)}
RAW = 'https://raw.githubusercontent.com/danpele/AI-Time-Series-Forecasting/main/'
ETT_RAW = 'https://raw.githubusercontent.com/zhouhaoyi/ETDataset/main/ETT-small/'


def fetch(path, url):
    """Download a file once if it is not there."""
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return path


def have(*names, ch=9):
    """The cached results of the trained models of chapter ch, locally or from the AITS repository."""
    for n in names:
        try:
            fetch(os.path.join(CACHES[ch], n + '.npz'), RAW + f'Quantlets/Ch_{ch:02d}/cache/' + n + '.npz')
        except Exception:                                   # noqa: BLE001
            return False
    return True


def cache(name, ch=9):
    if not have(name, ch=ch):
        return None
    z = np.load(os.path.join(CACHES[ch], name + '.npz'), allow_pickle=False)
    return {k: z[k] for k in z.files}


def get_data():
    for f in ('ETTh1.csv', 'ETTm2.csv'):
        fetch(os.path.join(DATA_DIR, 'ett', f), ETT_RAW + f)
    fetch(os.path.join(DATA_DIR, 'weather', 'mpi_roof_2020.csv.gz'), RAW + 'data/weather/mpi_roof_2020.csv.gz')


class Missing(Exception):
    pass'''


def consts(names):
    return [SETUP, '\n'.join(f'{n} = {getattr(g, n)!r}' for n in names)]


BASE = ['ETT_H', 'DATASETS', 'ROWS', 'STEP', 'LIN_MODELS', 'LIN_SEEDS', 'TSM_SEEDS', 'LOOKBACK_L', 'LOOKBACK',
        'BATCHES', 'PUB', 'PUB_TFB', 'TSM_HP', 'NAMES', 'CH', 'ALL']
COLS = ("COL = {'dlinear': st.IDAred, 'nlinear': st.MainBlue, 'linear': st.Forest, 'rlinear': st.Teal,\n"
        "       'ols': st.DarkText, 'olsn': st.Amber, 'tsmixer': st.Purple, 'timesnet': st.Orange,\n"
        "       'patchtst': st.Crimson, 'itrans': '#7EA6E0', 'autoformer': st.Forest, 'nhits': st.Amber,\n"
        "       'nbeats': st.Teal, 'tide': st.Amber, 'repeat': st.Amber, 'snaive': st.Teal}")
CONSTS = consts(BASE) + [COLS]
COMMON = [g.save, g.need, g.key, g.get, g.seeds_of, g.seed_runs, g.mse_of, g.dm_test, g.drop_last, g.xlog,
          g.ett_frame, g.standardised, g.ma_np]
NOTE = ('\n\n# The forecasts of the models are read from Quantlets/Ch_09/cache (locally or from the AITS repository);\n'
        '# the models are trained by ch9_nets.py of the repository.')
NETS = ('# The models (mix_nets.py of the repository), shown for reading; the training loops are in ch9_nets.py\n'
        'import torch\nfrom torch import nn\nimport torch.nn.functional as F\n\n')


def nets(*objs):
    import mix_nets as mn                        # noqa: E402  (PyTorch, imported only to copy the source)
    return NETS + src(*[getattr(mn, o) for o in objs])


QUANTLETS = [
    dict(name='AITS_ch9_linear',
         desc='Replication of Linear, NLinear and DLinear (LTSF-Linear, Zeng et al. 2023) on ETTh1 and ETTm2 with '
              'the settings of the official scripts (look-back 336, weights shared by the channels, Adam, at most 10 '
              'epochs), five seeds per cell against Table 2 of the paper; the ETT splits and the level of each split; '
              'DLinear against the Autoformer of Chapter 8; the moving-average decomposition of one window and the '
              'weights of DLinear; the closed-form least-squares map with and without the last value removed (Toner '
              'and Darlow 2024); RLinear with reversible instance normalisation.',
         keywords='DLinear, NLinear, LTSF-Linear, least squares, RevIN, ETTh1, ETTm2, long-horizon forecasting',
         consts=CONSTS + [nets('Linear', 'NLinear', 'moving_average', 'DLinear', 'RevIN', 'RLinear')],
         funcs=COMMON + [g.worked, g.fig_ett_data, g.fig_debate, g.fig_decomp, g.lin_table, g.fig_linear,
                         g.fig_weights, g.ols_table, g.fig_ols, g.fig_revin],
         run='get_data()\nprint(json.dumps(worked(), indent=1))\nprint(json.dumps(fig_ett_data(), indent=1))\n'
             'print(json.dumps(fig_debate(), indent=1))\nprint(json.dumps(fig_decomp(), indent=1))\n'
             'print(json.dumps(fig_linear(), indent=1))\nprint(json.dumps(fig_weights(), indent=1))\n'
             'print(json.dumps(fig_ols(), indent=1))\nprint(json.dumps(fig_revin(), indent=1))' + NOTE,
         charts=['aits_ch9_ett_data', 'aits_ch9_debate', 'aits_ch9_decomp', 'aits_ch9_lin_scores',
                 'aits_ch9_weights', 'aits_ch9_ols', 'aits_ch9_revin'], data=ETTDATA),
    dict(name='AITS_ch9_tsmixer',
         desc='Replication of TSMixer (Chen et al. 2023) on ETTh1 and ETTm2 with the settings of Table 8 of the paper '
              '(look-back 512, RevIN, batch normalisation over steps and channels, time mixing and feature mixing, '
              'Adam, at most 100 epochs, early stopping after 5), three seeds per cell, against Table 3; the same '
              'model without RevIN.',
         keywords='TSMixer, MLP-Mixer, time mixing, feature mixing, RevIN, ETTh1, ETTm2',
         consts=CONSTS + [nets('RevIN', 'FlatBN', 'dense', 'MixerBlock', 'TSMixer')],
         funcs=COMMON + [g.fig_tsmixer],
         run='get_data()\nprint(json.dumps(fig_tsmixer(), indent=1, default=float))' + NOTE,
         charts=['aits_ch9_tsm_scores'], data=ETTDATA),
    dict(name='AITS_ch9_timesnet',
         desc='The fast Fourier transform of one ETTh1 window, its top-5 periods and the 2D fold at the first period; '
              'replication of TimesNet (Wu et al. 2023) on ETTh1 and ETTm2 with the settings of Table 7 (look-back '
              '96, k = 5, two TimesBlocks with Inception kernels, d = 32, 10 epochs) against Table 13, with the DLinear '
              'column of that table; the dependence of the TimesNet test score on the test batch size.',
         keywords='TimesNet, Fourier transform, periodicity, Inception, 2D variation, ETTh1, ETTm2',
         consts=CONSTS + [nets('Inception', 'fft_periods', 'TimesBlock', 'sinusoid', 'DataEmbedding', 'TimesNet')],
         funcs=COMMON + [g.fig_fft, g.fig_timesnet],
         run='get_data()\nprint(json.dumps(fig_fft(), indent=1))\n'
             'print(json.dumps(fig_timesnet(), indent=1, default=float))' + NOTE,
         charts=['aits_ch9_fft', 'aits_ch9_tnet_scores'], data=ETTDATA),
    dict(name='AITS_ch9_pathologies',
         desc='Pathologies of the long-horizon benchmark: DLinear and NLinear against the look-back window (24 to 720 '
              'steps) and DLinear at look-back 96 against the DLinear column of Table 13 of Wu et al. (2023); the '
              'test MSE when the last incomplete test batch is dropped, against the batch size, with Table 2 of Qiu et '
              'al. (2024); the -9999 codes of the Weather data, read from the station archive, and their effect on '
              'the standardised scores of DLinear and least squares; the spread of the test MSE over seeds.',
         keywords='benchmark, look-back window, drop_last, Weather data, sentinel values, seeds, reproducibility',
         consts=CONSTS, funcs=COMMON + [g.fig_lookback, g.fig_droplast, g.fig_weather, g.fig_seeds],
         run='get_data()\nprint(json.dumps(fig_lookback(), indent=1))\n'
             'print(json.dumps(fig_droplast(), indent=1, default=float))\n'
             'print(json.dumps(fig_weather(), indent=1, default=float))\nprint(json.dumps(fig_seeds(), indent=1))'
             + NOTE,
         charts=['aits_ch9_lookback', 'aits_ch9_droplast', 'aits_ch9_weather', 'aits_ch9_seeds'], data=DATA),
    dict(name='AITS_ch9_benchmark',
         desc='All models of Chapters 7, 8 and 9 on the ETT benchmark (same splits and test windows): least squares '
              'with the last value removed (OLS-N), NLinear, DLinear, TSMixer, TimesNet, PatchTST, iTransformer, '
              'Autoformer, N-HiTS, N-BEATS, TiDE and Repeat; Diebold-Mariano tests against OLS-N on the window '
              'losses with HAC variance and the HLN correction; weights and training time; four forecasts of the oil '
              'temperature.',
         keywords='benchmark, ETT, Diebold-Mariano test, least squares, DLinear, TSMixer, TimesNet, PatchTST',
         consts=CONSTS, funcs=COMMON + [g.fig_compare, g.fig_example],
         run='get_data()\nprint(json.dumps(fig_compare(), indent=1, default=float))\n'
             'print(json.dumps(fig_example(), indent=1, default=float))' + NOTE,
         charts=['aits_ch9_ett_all', 'aits_ch9_example'], data=ETTDATA),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 9, title(9), HERE, data=DATA, submitted=SUBMITTED)
