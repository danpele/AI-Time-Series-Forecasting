"""
build_quantlets.py -- Quantlet folders of Chapter 8 (AITS): attention and Transformers for forecasting
======================================================================================================
Metainfo.txt + self-contained Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The
notebook code is taken from generate_all_charts.py and attn_nets.py (inspect.getsource), so the Quantlets stay in sync
with the slides. The notebooks read the forecasts of the trained networks from Quantlets/Ch_08/cache (and the
Chapter 6 and 7 caches used for comparison), locally or from the AITS repository; the networks themselves are trained
by ch8_nets.py, whose classes are shown in the notebooks for reading.
Run:  python3 Quantlets/Ch_08/generate_all_charts.py && python3 Quantlets/Ch_08/build_quantlets.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import generate_all_charts as g                 # noqa: E402
from aits_quantlets import build_all, src       # noqa: E402

SUBMITTED = 'Friday, 11 December 2026'
ETTDATA = ('Electricity Transformer Temperature data sets ETTh1 (hourly) and ETTm2 (15-minute) of Zhou et al. (2021), '
           'July 2016 to June 2018 (github.com/zhouhaoyi/ETDataset)')
ELECDATA = ('ElectricityLoadDiagrams20112014 (Trindade 2015, UCI Machine Learning Repository), hourly consumption of '
            '370 customers in 2014 (saved once in data/electricity of the AITS repository)')
EPFDATA = ('Day-ahead prices of France and Belgium with the French generation and load forecasts, 2011 to 2016, '
           'open benchmark of Lago, Marcjasz, De Schutter and Weron (2021), with the LEAR and naive forecasts '
           '(saved once in data/electricity/epf_lago of the AITS repository)')
DATA = '; '.join([ETTDATA, ELECDATA, EPFDATA])

SETUP = '''import math, sys, matplotlib, matplotlib.dates
# the data folder and the cache folders of the AITS repository if the notebook runs inside it; else folders of the
# session (Colab), filled from the repository and from the ETT repository of Zhou et al. (2021)
ROOT = next((d for d in ('.', '..', '../..', '../../..') if os.path.isdir(os.path.join(d, 'Quantlets', 'Ch_08'))), '.')
DATA_DIR = os.path.join(ROOT, 'data')
CACHES = {n: os.path.join(ROOT, 'Quantlets', f'Ch_{n:02d}', 'cache') for n in (6, 7, 8)}
RAW = 'https://raw.githubusercontent.com/danpele/AI-Time-Series-Forecasting/main/'
ETT_RAW = 'https://raw.githubusercontent.com/zhouhaoyi/ETDataset/main/ETT-small/'


def fetch(path, url):
    """Download a file once if it is not there."""
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return path


def have(*names, ch=8):
    """The cached results of the trained networks of chapter ch, locally or from the AITS repository."""
    for n in names:
        try:
            fetch(os.path.join(CACHES[ch], n + '.npz'), RAW + f'Quantlets/Ch_{ch:02d}/cache/' + n + '.npz')
        except Exception:                                   # noqa: BLE001
            return False
    return True


def cache(name, ch=8):
    if not have(name, ch=ch):
        return None
    z = np.load(os.path.join(CACHES[ch], name + '.npz'), allow_pickle=False)
    return {k: z[k] for k in z.files}


def get_data():
    for f in ('ETTh1.csv', 'ETTm2.csv'):
        fetch(os.path.join(DATA_DIR, 'ett', f), ETT_RAW + f)
    for f in ('FR.csv', 'BE.csv', 'forecasts/LEAR_sep.npz', 'forecasts/SNaive_sep.npz'):
        fetch(os.path.join(DATA_DIR, 'electricity', 'epf_lago', f), RAW + 'data/electricity/epf_lago/' + f)
    f = 'uci_electricity_hourly_2014.csv.gz'
    fetch(os.path.join(DATA_DIR, 'electricity', f), RAW + 'data/electricity/' + f)


class Missing(Exception):
    pass'''


def consts(names):
    return [SETUP, '\n'.join(f'{n} = {getattr(g, n)!r}' for n in names)]


BASE = ['ETT_H', 'ROWS', 'LOOKBACK', 'DEFAULT_L', 'ABL', 'QUANT', 'EPF_YEARS', 'MARKETS', 'KNOWN', 'PUB', 'PUB_TFT', 'PUB_ABL',
        'NAMES']
COLS = ("COL = {'patchtst': st.IDAred, 'itrans': st.MainBlue, 'autoformer': st.Forest, 'informer': st.Amber,\n"
        "       'nhits': st.Purple, 'tide': st.Teal, 'nbeats': st.Orange, 'tft': st.IDAred, 'lear': st.MainBlue,\n"
        "       'snaive': st.Amber, 'deepar': st.Forest, 'lgb': st.Purple}")
CONSTS = consts(BASE) + [COLS]
COMMON = [g.save, g.need, g.ett_key, g.xlog, g.softmax, g.dm_test, g.ett_frame, g.ett_row, g.model_table,
          g.scores_chart]
NOTE = ('\n\n# The forecasts of the networks are read from Quantlets/Ch_08/cache (locally or from the AITS repository);\n'
        '# the networks are trained by ch8_nets.py of the repository.')
NETS = ('# The networks (attn_nets.py of the repository), shown for reading; the training loops are in ch8_nets.py\n'
        'import torch\nfrom torch import nn\nimport torch.nn.functional as F\n\n')


def nets(*objs):
    import attn_nets as an                       # noqa: E402  (PyTorch, imported only to copy the source)
    return NETS + src(*[getattr(an, o) for o in objs])


QUANTLETS = [
    dict(name='AITS_ch8_attention',
         desc='Scaled dot-product attention of Vaswani et al. (2017) worked by hand on three tokens, with and without '
              'a causal mask; the number of attention scores per layer and head against the look-back window for '
              'time-step tokens, patches of length 16 with stride 8 (PatchTST), variate tokens (iTransformer) and the '
              'ProbSparse attention of Informer; the quantile loss of one forecast.',
         keywords='attention, Transformer, softmax, causal mask, patching, computational cost, quantile loss',
         consts=CONSTS, funcs=COMMON + [g.worked, g.fig_cost],
         run='print(json.dumps(worked(), indent=1))\nprint(json.dumps(fig_cost(), indent=1))',
         charts=['aits_ch8_cost'], data='Formulas only (no data)'),
    dict(name='AITS_ch8_autoformer',
         desc='The ETT data with the 12/4/4-month splits of the long-horizon protocol; series decomposition by a '
              'moving average of 25 steps and the auto-correlation of the seasonal part by the fast Fourier transform '
              '(Wiener-Khinchin) with the top floor(ln L) lags, the mechanism of Autoformer (Wu et al. 2021); '
              'Autoformer on ETTm2 with the settings of the official script (input 96, two encoder and one decoder '
              'layer, d = 512) against Table 1 of the paper, with Informer as reported there.',
         keywords='Autoformer, Informer, auto-correlation, series decomposition, ETTm2, long-horizon forecasting',
         consts=CONSTS + [nets('MovingAvg', 'Decomp', 'AutoCorrelation')],
         funcs=COMMON + [g.fig_ett_data, g.fig_autocorr, g.fig_autoformer],
         run='get_data()\nprint(json.dumps(fig_ett_data(), indent=1))\nprint(json.dumps(fig_autocorr(), indent=1))\n'
             'print(json.dumps(fig_autoformer(), indent=1))' + NOTE,
         charts=['aits_ch8_ett_data', 'aits_ch8_autocorr', 'aits_ch8_autoformer'], data=ETTDATA),
    dict(name='AITS_ch8_patchtst',
         desc='Replication of PatchTST/42 (Nie et al. 2023) on ETTh1 and ETTm2 with the settings of Appendix A.1.4 '
              'and the official scripts: look-back 336, patches of 16 with stride 8, channel independence, RevIN, '
              'three encoder layers with batch normalisation; test MSE and MAE against Table 3; the mean attention '
              'between patches; an example forecast; the test MSE against the look-back window for PatchTST and '
              'iTransformer; the ablation of patching and channel independence on ETTh1.',
         keywords='PatchTST, patching, channel independence, Transformer, ETTh1, ETTm2, look-back window, ablation',
         consts=CONSTS + [nets('RevIN', 'BN', 'TSTLayer', 'PatchTST')],
         funcs=COMMON + [g.fig_patch, g.fig_lookback, g.ablation],
         run='get_data()\nprint(json.dumps(fig_patch(), indent=1, default=float))\n'
             'print(json.dumps(fig_lookback(), indent=1))\nprint(json.dumps(ablation(), indent=1))' + NOTE,
         charts=['aits_ch8_patch_scores', 'aits_ch8_attn_map', 'aits_ch8_patch_example', 'aits_ch8_lookback'],
         data=ETTDATA),
    dict(name='AITS_ch8_itransformer',
         desc='Replication of iTransformer (Liu et al. 2024) on ETTh1 and ETTm2 with the settings of the official '
              'scripts: look-back 96, one token per variate and four calendar tokens, two layers; test MSE and MAE '
              'against Table 10 of the paper; the mean attention between the variates of ETTh1.',
         keywords='iTransformer, inverted Transformer, variate tokens, multivariate forecasting, ETTh1, ETTm2',
         consts=CONSTS + [nets('ITransformer')], funcs=COMMON + [g.fig_itrans],
         run='get_data()\nprint(json.dumps(fig_itrans(), indent=1, default=float))' + NOTE,
         charts=['aits_ch8_itrans_scores', 'aits_ch8_itrans_attn'], data=ETTDATA),
    dict(name='AITS_ch8_benchmark',
         desc='PatchTST, iTransformer and Autoformer of this chapter with N-BEATS and N-HiTS of Chapter 7 on the ETT '
              'benchmark (same splits and test windows): test MSE by horizon, Diebold-Mariano tests of PatchTST '
              'against iTransformer on the window losses with HAC variance and the HLN correction, weights and '
              'training time.',
         keywords='Transformer, benchmark, ETT, Diebold-Mariano test, PatchTST, iTransformer, N-HiTS',
         consts=CONSTS, funcs=COMMON + [g.dm_pairs, g.fig_compare],
         run='get_data()\nprint(json.dumps(fig_compare(), indent=1, default=float))' + NOTE,
         charts=['aits_ch8_ett_all'], data=ETTDATA),
    dict(name='AITS_ch8_tft',
         desc='Temporal Fusion Transformer (Lim et al. 2021): replication on the UCI electricity data with the '
              'settings of Table 1 (look-back 168, horizon 24, state 160, 4 heads), P50 and P90 q-Risk against Table 2 '
              'and against DeepAR, LightGBM and the seasonal naive forecast of Chapter 6; day-ahead prices of France '
              'and Belgium (Lago et al. 2021) with the French generation and load forecasts as known inputs, '
              'quantiles 0.1, 0.5 and 0.9, MAE and Diebold-Mariano tests against LEAR and the naive benchmark for 2015 '
              'and 2016, coverage of the intervals, variable selection weights and attention by lag.',
         keywords='Temporal Fusion Transformer, quantile forecasts, electricity prices, variable selection, '
                  'interpretable attention, q-Risk, LEAR',
         consts=CONSTS + [nets('GLU', 'GRN', 'MultiLinear', 'MultiGRN', 'VSN', 'InterpretableMHA')],
         funcs=COMMON + [g.kept_epoch, g.epf_prices, g.fig_epf_data, g.epf_forecasts, g.fig_tft_epf, g.tft_interp_epf,
                         g.lag_profile, g.fig_tft_interp, g.qrisk, g.fig_tft_elec],
         run='get_data()\nprint(json.dumps(fig_epf_data(), indent=1))\n'
             'print(json.dumps(fig_tft_epf(), indent=1, default=float))\n'
             'print(json.dumps(fig_tft_interp(), indent=1, default=float))\n'
             'print(json.dumps(fig_tft_elec(), indent=1, default=float))' + NOTE,
         charts=['aits_ch8_epf_data', 'aits_ch8_tft_epf_scores', 'aits_ch8_tft_fan', 'aits_ch8_tft_interp',
                 'aits_ch8_tft_elec'], data='; '.join([ELECDATA, EPFDATA])),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 8, title(8), HERE, data=DATA, submitted=SUBMITTED)
