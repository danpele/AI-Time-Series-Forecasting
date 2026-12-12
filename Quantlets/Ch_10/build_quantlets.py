"""
build_quantlets.py -- Quantlet folders of Chapter 10 (AITS): time series foundation models I, pretraining,
tokenisation and zero-shot forecasting
=========================================================================================================
Metainfo.txt + self-contained Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The
notebook code is taken from generate_all_charts.py and ch10_fm.py (inspect.getsource), so the Quantlets stay in sync
with the slides. The zero-shot forecasts are computed once by ch10_fm.py (weights from the official Hugging Face
repositories of the authors, revisions fixed in MODELS) and cached in Quantlets/Ch_10/cache; the notebooks read the
caches locally or from the AITS repository. The forecasting code is shown in the notebooks for reading and rerunning.
Run:  python3 Quantlets/Ch_10/generate_all_charts.py && python3 Quantlets/Ch_10/build_quantlets.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import inspect
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import generate_all_charts as g                 # noqa: E402
import ch10_fm as fmc                           # noqa: E402
import fm_core                                  # noqa: E402
from aits_quantlets import build_all, src       # noqa: E402

SUBMITTED = 'Saturday, 12 December 2026'
REVS = '; '.join(f'{v[0]}: {v[2]} at revision {v[3]} ({v[4]})' for v in fmc.MODELS.values())
WEIGHTS = ('Pretrained weights from the official Hugging Face repositories of the authors, revisions fixed: ' + REVS)
ENERGY = ('Romanian hourly load and German-Luxembourg hourly day-ahead price, ENTSO-E transparency data through '
          'Energy-Charts (load from January 2023, price from October 2018, both to November 2026; data/energy of the AITS repository)')
OTHER = ('ETTh1 and ETTm2 of Zhou et al. (2021) (github.com/zhouhaoyi/ETDataset); UCI ElectricityLoadDiagrams20112014, '
         'client MT_002, hourly 2014 (Trindade 2015); Jena weather station of the Max Planck Institute for '
         'Biogeochemistry, 2020, CC BY 4.0; M5 competition, store CA_1, FOODS_3 unit sales; FRED-MD vintage 2026-10, '
         'INDPRO')
B2DATA = ('Chronos Benchmark II: 20 data sets of autogluon/chronos_datasets on Hugging Face, revision '
          f'{fmc.B2_REV}; published scores: the result files of the Chronos repository (amazon-science/chronos-'
          'forecasting, scripts/evaluation/results) and Tables 9 and 10 of Ansari et al. (2024)')
DATA = '; '.join([ENERGY, OTHER, WEIGHTS])

SETUP = '''import math, sys, time, subprocess, tempfile, matplotlib, matplotlib.dates, matplotlib.ticker
import matplotlib.ticker as mticker
# the data and cache folders of the AITS repository if the notebook runs inside it; else folders of the session
# (Colab), filled from the repository and from the ETT repository of Zhou et al. (2021)
ROOT = next((d for d in ('.', '..', '../..', '../../..') if os.path.isdir(os.path.join(d, 'Quantlets', 'Ch_10'))), '.')
HERE = os.path.join(ROOT, 'Quantlets', 'Ch_10')
CACHES = {n: os.path.join(ROOT, 'Quantlets', f'Ch_{n:02d}', 'cache') for n in (9, 10)}
CH9_NUMBERS = os.path.join(ROOT, 'Quantlets', 'Ch_09', 'ch9_numbers.json')
PUB_BOLT = os.path.join(HERE, 'pub_chronos_results.csv')
RAW = 'https://raw.githubusercontent.com/danpele/AI-Time-Series-Forecasting/main/'
ETT_RAW = 'https://raw.githubusercontent.com/zhouhaoyi/ETDataset/main/ETT-small/'
MOIRAI_PY = sys.executable          # Moirai 2.0 runs in a Python environment with uni2ts (moirai_runner.py)


def fetch(path, url):
    """Download a file once if it is not there."""
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return path


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, '/')


class Missing(Exception):
    pass


def have(*names, ch=10):
    """The cached forecasts of chapter ch, locally or from the AITS repository."""
    for n in names:
        p = os.path.join(CACHES[ch], n + '.npz')
        try:
            fetch(p, RAW + rel(p))
        except Exception:                                   # noqa: BLE001
            return False
    return True


def need(*names, ch=10):
    miss = [n for n in names if not have(n, ch=ch)]
    if miss:
        raise Missing(', '.join(miss[:3]))


def cache(name, ch=10):
    need(name, ch=ch)
    z = np.load(os.path.join(CACHES[ch], name + '.npz'), allow_pickle=False)
    return {k: z[k] for k in z.files}


def get_data():
    for f in ('energy/ro_load_hourly.csv', 'energy/de_price_hourly.csv', 'electricity/uci_electricity_hourly_2014.csv.gz',
              'weather/mpi_roof_2020.csv.gz', 'm5/m5_ca1_foods3_sales.csv', 'm5/m5_calendar.csv',
              'fredmd/2026-10-md.csv'):
        fetch(os.path.join(ROOT, 'data', f), RAW + 'data/' + f)
    for f in ('ETTh1.csv', 'ETTm2.csv'):
        fetch(os.path.join(ROOT, 'data', 'ett', f), ETT_RAW + f)
    for p in (os.path.join(HERE, 'playground_numbers.json'), PUB_BOLT, CH9_NUMBERS):
        fetch(p, RAW + rel(p))'''


def block(mod, start, end):
    s = inspect.getsource(mod)
    i = s.index(start)
    return s[i:s.index(end, i)].rstrip()


CONSTS = [SETUP,
          block(fmc, 'TAUS = ', 'MAIN = ') + '\n' + block(fmc, 'SERIES = {', '\n\n\ndef _hourly'),
          block(fmc, 'ETT_ROWS = ', '\n\n\ndef ett_frame'),
          block(fmc, 'B2_REPO, B2_REV', '\n\n\ndef b2_load'),
          'SEED = 2026\n' + block(g, 'STATS = [', 'PUB_BOLT = ') + '\n' + block(g, 'PUB_MOIRAI = ', '\n\n\ndef save'),
          block(g, 'ETT_FM = ', '\n\n\ndef fig_ett'),
          'DEVICE = {"chronos": "cpu", "timesfm": "cpu", "moirai": "cpu"}\n_LOADED = {}\nLEVELS = [20, 40, 60, 80]']
COMMON = [fm_core.gmean, fm_core.hac_var, fm_core.dm_test, g.save, fmc._hourly, fmc.load_series, fmc.origins, g.date_str]
SCORES = [g.pinball_sum, g.wql, g.mase_scales, g.series_forecasts, g.score_one, g.overlap_lags]
MODELCODE = [fmc._torch, fmc._chronos, fmc._timesfm, fmc.forecast, fmc._stat_one]
NOTE = ('\n\n# The zero-shot forecasts are read from Quantlets/Ch_10/cache (locally or from the AITS repository).\n'
        '# To recompute one, e.g. Chronos-Bolt base on the Romanian load:\n'
        '#   y, pos = load_series("ro_load"), origins("ro_load", load_series("ro_load"))\n'
        '#   Q = forecast("bolt_base", [y.values[max(0, p - CTX_MAX):p] for p in pos], 24)\n'
        '# (pip install chronos-forecasting timesfm; Moirai 2.0 needs uni2ts in its own environment)')

PLAY = '''DAY = '2026-11-12'          # forecast day (the last day of the saved load)


def playground(save_it=True):
    """Chronos-Bolt tiny (pinned revision) on the 672 hours before DAY: the quantiles to compare with the TSFM.ai
    playground (tsfm.ai/playground), the context as a CSV to paste there, the scores of the day."""
    y = load_series('ro_load')
    t0 = pd.Timestamp(DAY)
    ctx = y[(y.index >= t0 - pd.Timedelta(days=28)) & (y.index < t0)]
    test = y[(y.index >= t0) & (y.index < t0 + pd.Timedelta(hours=24))]
    pd.DataFrame({'timestamp': ctx.index.strftime('%Y-%m-%d %H:%M'), 'load_MW': ctx.values}).to_csv(
        'playground_context.csv', index=False)
    try:
        Q = forecast('bolt_tiny', [ctx.values], 24, C=len(ctx))[0]          # (24, 9)
        src_ = 'computed here'
    except ImportError:                                               # no chronos-forecasting: the saved quantiles
        P = json.load(open(os.path.join(HERE, 'playground_numbers.json')))
        Q = np.stack([P['quantiles'][f'{t:.1f}'] for t in TAUS], axis=1)
        src_ = 'saved quantiles'
    med = Q[:, 4]
    snaive = ctx.values[-168:][:24]
    scale = np.mean(np.abs(ctx.values[168:] - ctx.values[:-168]))
    out = {'source': src_, 'mae_chronos': float(np.mean(np.abs(test.values - med))),
           'mae_snaive': float(np.mean(np.abs(test.values - snaive))),
           'mase_chronos': float(np.mean(np.abs(test.values - med)) / scale),
           'wql_chronos': wql(test.values[None], Q[None]),
           'coverage_80': float(np.mean((test.values >= Q[:, 0]) & (test.values <= Q[:, 8]))),
           'hour_8': Q[8, [0, 4, 8]].round(1).tolist(), 'hour_18': Q[18, [0, 4, 8]].round(1).tolist()}
    fig, ax = plt.subplots(figsize=(9, 4.6))
    tail = ctx[-72:]
    ax.plot(tail.index, tail.values, color=st.MainBlue, lw=1.3, label='Load, last three days of the context')
    ax.fill_between(test.index, Q[:, 0], Q[:, 8], color=st.Amber, alpha=0.35, lw=0, label='Chronos-Bolt tiny, 10%-90% band')
    ax.plot(test.index, med, color=st.IDAred, lw=1.5, label='Chronos-Bolt tiny, median')
    ax.plot(test.index, test.values, color=st.Forest, lw=1.5, label=f'Actual load, {t0:%d %B %Y}')
    ax.set_ylabel('Load (MW)')
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b %Y'))
    ax.xaxis.set_major_locator(matplotlib.dates.DayLocator())
    st.legend_outside_bottom(ax, ncol=2, y=-0.16)
    save('aits_ch10_playground', save_it)
    return out'''

QUANTLETS = [
    dict(name='AITS_ch10_playground',
         desc='Seminar warm-up: Chronos-Bolt tiny (Ansari et al. 2024; amazon/chronos-bolt-tiny, revision fixed) '
              'forecasts the Romanian hourly load of 12 November 2026 zero-shot from the 672 hours before it; the '
              'context is written as a CSV to paste into the TSFM.ai playground, where the same model runs in the '
              'browser, and the quantiles at hours 8 and 18 are compared; MAE against the weekly seasonal naive '
              'forecast, MASE, WQL and the coverage of the 10%-90% band.',
         keywords='Chronos-Bolt, zero-shot forecasting, foundation model, quantile forecast, electricity load',
         consts=CONSTS + [PLAY], funcs=COMMON + [g.pinball_sum, g.wql] + MODELCODE,
         run='get_data()\nprint(json.dumps(playground(), indent=1))',
         charts=['aits_ch10_playground'], data='; '.join([ENERGY, WEIGHTS])),
    dict(name='AITS_ch10_tokens',
         desc='Chronos tokenisation (Ansari et al. 2024, Section 3.1): mean scaling and 4094 uniform bins on [-15, 15] '
              'applied to four weeks of Romanian hourly load, the tokens used and the quantisation error; KernelSynth '
              '(Algorithm 2): Gaussian-process series from random sums and products of kernels of the six families '
              'of Table 2; TSMixup (Algorithm 1): a Dirichlet mixture of three mean-scaled course series; the worked '
              'examples of the slides.',
         keywords='Chronos, tokenisation, quantisation, KernelSynth, TSMixup, Gaussian process, synthetic data',
         consts=CONSTS, funcs=COMMON + [g.chronos_tokens, g.fig_tokens, g.kernel_bank, g.kernelsynth, g.fig_synth,
                                        g.worked],
         run='get_data()\nprint(json.dumps(fig_tokens(), indent=1))\nprint(json.dumps(fig_synth(), indent=1))\n'
             'print(json.dumps(worked(), indent=1))',
         charts=['aits_ch10_tokens', 'aits_ch10_kernelsynth', 'aits_ch10_tsmixup'], data=DATA),
    dict(name='AITS_ch10_zeroshot',
         desc='Zero-shot Chronos-Bolt (tiny, mini, small, base), TimesFM 2.5 and Moirai 2.0 small against the '
              'statistical benchmarks of Chapter 2 (seasonal naive, AutoETS, AutoTheta, AutoARIMA and their '
              'combination, refitted at every origin) on seven real series: Romanian load, German price, ETTh1 oil '
              'temperature, UCI electricity, Jena temperature, M5 FOODS_3 sales and US industrial production; rolling '
              'origins fixed in advance, MASE of the median and WQL of nine quantiles, relative scores aggregated by '
              'geometric means, Diebold-Mariano tests with the HLN correction against the best benchmark of each '
              'series, the declared pretraining overlap of each model with each series, coverage of the 10%-90% '
              'bands and a context-length study (64 to 2048 values).',
         keywords='foundation models, zero-shot forecasting, Chronos-Bolt, TimesFM, Moirai, MASE, WQL, '
                  'Diebold-Mariano test, data leakage',
         consts=CONSTS, funcs=COMMON + SCORES + [g.fig_series, g.fig_scores, g.fig_context] + MODELCODE,
         run='get_data()\nprint(json.dumps(fig_series(), indent=1, default=float))\n'
             'R = fig_scores()\nprint(json.dumps({k: R[k] for k in ("agg", "agg_clean", "n_sig_better", "wins_mase")}, '
             'indent=1, default=float))\nprint(json.dumps(fig_context(), indent=1, default=float))' + NOTE,
         charts=['aits_ch10_series', 'aits_ch10_opening', 'aits_ch10_ser_mase', 'aits_ch10_ser_wql',
                 'aits_ch10_sizes', 'aits_ch10_fan', 'aits_ch10_ctx'], data=DATA),
    dict(name='AITS_ch10_bench2',
         desc='Replication of Chronos Benchmark II (Ansari et al. 2024) on 20 of its 27 data sets: Chronos-Bolt '
              'small and base, Chronos-T5 small and the seasonal naive forecast, zero-shot on the last H values of '
              'every series; WQL and MASE against the result files of the Chronos repository and Tables 9 and 10 of '
              'the paper; geometric means of the scores relative to the seasonal naive forecast.',
         keywords='Chronos, Chronos-Bolt, replication, Benchmark II, WQL, MASE, zero-shot forecasting',
         consts=CONSTS, funcs=COMMON + [g.fig_bench2] + MODELCODE + [fmc.b2_load, fmc.b2_scores, fmc.b2_task],
         run='get_data()\nR = fig_bench2()\nprint(json.dumps({k: R[k] for k in ("agg", "maxreldiff", "n_series")}, '
             'indent=1, default=float))' + NOTE,
         charts=['aits_ch10_bench2'], data=B2DATA + '; ' + WEIGHTS),
    dict(name='AITS_ch10_ett',
         desc='Zero-shot Chronos-Bolt small and base, TimesFM 2.5 and Moirai 2.0 small on the ETT long-horizon '
              'benchmark (ETTh1 and ETTm2, test months of Chapters 7 to 9, context 512, horizons 96 to 720, MSE on '
              'data standardised with the training moments) next to the trained models of Chapters 7 to 9 (OLS-N, '
              'TSMixer, PatchTST, TiDE, DLinear, Repeat); Diebold-Mariano tests against OLS-N on the same test '
              'windows; the published zero-shot Moirai scores of Woo et al. (2024), Table 6.',
         keywords='ETT, long-horizon forecasting, zero-shot forecasting, foundation models, Diebold-Mariano test',
         consts=CONSTS, funcs=COMMON + [g.fig_ett] + MODELCODE + [fmc.ett_frame, fmc.ett_windows, fmc.ett_task],
         run='get_data()\nR = fig_ett()\nprint(json.dumps({k: R[k] for k in ("fm", "ref", "best_fm")}, indent=1, '
             'default=float))' + NOTE,
         charts=['aits_ch10_ett'], data='; '.join([OTHER.split(';')[0], WEIGHTS])),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 10, title(10), HERE, data=DATA, submitted=SUBMITTED)
