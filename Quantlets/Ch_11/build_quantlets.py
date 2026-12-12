"""
build_quantlets.py -- Quantlet folders of Chapter 11 (AITS): time series foundation models II, the 2026 generation
================================================================================================================
Metainfo.txt + Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The notebook code is
taken from generate_all_charts.py, ch11_fm.py and tsfm_models.py (inspect.getsource), so the Quantlets stay in sync
with the slides. The forecasts are computed once by ch11_fm.py (weights from the official Hugging Face repositories
of the authors, revisions fixed in MODELS) and cached in Quantlets/Ch_11/cache; a notebook outside the repository
first fetches the needed folders of the AITS repository (a sparse clone), then reads the caches and recomputes every
score, test and chart. The forecasting code is shown for reading and rerunning.
Run:  python3 Quantlets/Ch_11/generate_all_charts.py && python3 Quantlets/Ch_11/build_quantlets.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import generate_all_charts as g                 # noqa: E402
import ch11_fm as fmc                           # noqa: E402
import tsfm_models as tm                        # noqa: E402
from aits_quantlets import build_all            # noqa: E402

SUBMITTED = 'Saturday, 12 December 2026'
REVS = '; '.join(f'{v[0]}: {v[2]} at revision {v[3]} ({v[4]})' for v in fmc.MODELS.values())
TABREVS = '; '.join(f'{v[0]}: {v[1]} at revision {v[2]}, checkpoint {v[3]}' for v in fmc.TAB.values())
WEIGHTS = ('Pretrained weights from the official Hugging Face repositories of the authors, revisions fixed: ' + REVS)
ENERGY = ('Romanian hourly load and the day-ahead load forecast of the transmission system operator, ENTSO-E '
          'transparency data through Energy-Charts (data/energy of the AITS repository); Romanian hourly day-ahead '
          'price, Energy-Charts (downloaded at run time, not stored in the repository); hourly 2 m temperature of '
          'seven Romanian cities, ERA5 (Hersbach et al. 2020) through the Open-Meteo historical weather API, '
          'CC BY 4.0 (data/weather/ro_temperature_hourly.csv.gz)')
EPF = ('Day-ahead prices of France and Belgium with the French load and generation forecasts, 9 January 2011 to '
       '31 December 2016 (Lago et al. 2021, Zenodo record 4624805; data/electricity/epf_lago), and the forecasts of '
       'LEAR, LightGBM, TimesFM 2.5, Chronos-2 and Chronos-3 base saved in data/electricity/epf_lago/forecasts')
SEVEN = ('The seven series of Chapter 10 (Romanian load, German-Luxembourg price, ETTh1 OT, UCI electricity MT_002, '
         'Jena temperature, M5 FOODS_3, INDPRO) with the cached forecasts of Chapter 10 (Quantlets/Ch_10/cache)')
FEV = ('fev-bench results of 100 tasks (Shchur et al. 2025; github.com/autogluon/fev), saved in data/benchmarks/fev_bench '
       'on 11 December 2026, with the parameter counts of the open models from their safetensors metadata')
DATA = '; '.join([ENERGY, SEVEN, WEIGHTS])

SETUP = '''import sys, subprocess, inspect
import matplotlib, matplotlib.dates
# inside the AITS repository: use it; elsewhere (Colab): a sparse clone of the folders this notebook reads
ROOT = next((d for d in ('.', '..', '../..', '../../..') if os.path.isdir(os.path.join(d, 'Quantlets', 'Ch_11'))), None)
if ROOT is None:
    ROOT = 'AITS'
    if not os.path.isdir(ROOT):
        subprocess.run(['git', 'clone', '--depth', '1', '--filter=blob:none', '--sparse',
                        'https://github.com/danpele/AI-Time-Series-Forecasting.git', ROOT], check=True)
        subprocess.run(['git', '-C', ROOT, 'sparse-checkout', 'set', 'Quantlets/common', 'Quantlets/Ch_10',
                        'Quantlets/Ch_11', 'Quantlets/Ch_13', 'data/energy', 'data/weather', 'data/electricity', 'data/benchmarks',
                        'data/ett', 'data/m5', 'data/fredmd', 'charts'], check=True)
for d in ('common', 'Ch_10', 'Ch_13', 'Ch_11'):
    sys.path.insert(0, os.path.abspath(os.path.join(ROOT, 'Quantlets', d)))
import generate_all_charts as G            # first: the chapter script of Ch_11 (Ch_10 has one of the same name)
from ch11_fm import *                      # model code of the chapter (shown in the cells, run only on request)
from tsfm_models import *                  # fev-bench catalogue: load_fev, skill, table
from generate_all_charts import *          # constants, caches and scores of the chapter script
import aits_style as st
st.apply()
try:                                       # the chapter scripts select the Agg backend: show charts inline again
    get_ipython().run_line_magic('matplotlib', 'inline')
except NameError:                          # plain Python, not a notebook
    pass


def save(name):
    """Check the colours, then save as transparent PDF and PNG in the current folder and show the chart."""
    st.check_no_grey(plt.gcf())
    save_fig(name)'''

NOTE = ('\n\n# The forecasts are read from Quantlets/Ch_11/cache. To recompute one (Python 3.13, chronos-forecasting\n'
        '# 3.0.0, timesfm 3.0.2, tirex-2, tfc-t0, timestral, toto2), e.g. Chronos-3 base with covariates:\n'
        '#   import ch11_fm; ch11_fm.run("cov_c3_base_C", ch11_fm.task_cov, "c3_base", "C")')
MODELCODE = [fmc.covariates, fmc.cov_task_inputs, fmc.load, fmc.forecast, fmc.task_cov]

QUANTLETS = [
    dict(name='AITS_ch11_covariates',
         desc='Zero-shot forecasts of the Romanian hourly load, 24 hours ahead at the 73 rolling origins of Chapter 10, '
              'by the 2026 foundation models Chronos-2, Chronos-3 small and base, TimesFM-3, TiRex-2, t0-gamma and '
              'Timestral 123M, with and without covariates known over the horizon (ERA5 temperature, Romanian '
              'day-ahead price, public holidays), and by the tabular models TabPFN-TS and TabICLv2; MASE, WQL and '
              'coverage of the 10%-90% band; Diebold-Mariano tests with the HLN correction of each model with '
              'covariates against itself without, against the day-ahead forecast of the transmission system operator '
              'and against the best model of Chapter 10; an ablation of the covariates; the day with the largest gain.',
         keywords='foundation models, covariates, Chronos-3, TimesFM-3, TiRex-2, electricity load, temperature, '
                  'Diebold-Mariano test',
         consts=[SETUP], funcs=[g.comp_cov] + MODELCODE,
         run='N = {}\ncomp_cov(N)\nR = N["cov"]\nprint(json.dumps({k: {m: round(v[m], 4) for m in ("mase", "wql", '
             '"cov80") if m in v} for k, v in R["R"].items()}, indent=1))\nprint(json.dumps(R["dm"], indent=1))'
             + NOTE,
         charts=['aits_ch11_cov_gain', 'aits_ch11_cov_ablation', 'aits_ch11_cov_day', 'aits_ch11_cov_data'],
         data='; '.join([ENERGY, WEIGHTS, 'Tabular models: ' + TABREVS])),
    dict(name='AITS_ch11_epf',
         desc='The open benchmark of day-ahead electricity prices of Lago et al. (2021), France and Belgium: the '
              'LEAR benchmark replicated on the test period of the paper (4 January 2015 - 31 December 2016) against '
              'the published mean absolute errors; on 2016, LEAR, LightGBM, TimesFM 2.5 (price only) and Chronos-2 '
              'and Chronos-3 base with the French load and generation forecasts as covariates, each price forecast '
              'separately or both jointly as one multivariate target; one-sided multivariate Diebold-Mariano tests on '
              'the daily sums of absolute errors (Lago et al. 2021, Section 5).',
         keywords='electricity price forecasting, LEAR, Lasso, foundation models, Chronos, multivariate forecasting, '
                  'Diebold-Mariano test',
         consts=[SETUP], funcs=[g.epf_prices, g.comp_epf],
         run='N = {}\ncomp_epf(N)\nE = N["epf"]\nprint(json.dumps(E["replication"], indent=1))\n'
             'print(json.dumps({k: round(v["mae"], 3) for k, v in E["R"].items()}, indent=1))\n'
             'print(json.dumps(E["joint"], indent=1))',
         charts=['aits_ch11_epf_mae', 'aits_ch11_epf_dm'], data=EPF + '; ' + WEIGHTS),
    dict(name='AITS_ch11_scaling',
         desc='Sixteen 2026 checkpoints (Chronos-2, TimesFM-3, TiRex-2, t0-gamma and four sizes each of Chronos-3, '
              'Timestral and Toto 2.0) zero-shot on the seven series of Chapter 10, univariate, context 2048, the '
              'origins of Chapter 10; MASE and WQL relative to the seasonal naive forecast, geometric means over the '
              'series, against the Chapter 10 models and the statistical combination; scaling inside each family: '
              'relative WQL against the number of parameters and its log-log slope.',
         keywords='foundation models, scaling law, model size, Chronos-3, Toto 2.0, Timestral, zero-shot forecasting',
         consts=[SETUP], funcs=[g.ser_scores, g.comp_ser, fmc.task_ser],
         run='N = {}\ncomp_ser(N)\nprint(json.dumps({k: {m: round(v[m], 3) for m in v} for k, v in N["ser"]["agg"].items()}, '
             'indent=1))\nprint(json.dumps(N["ser"]["slopes"], indent=1))' + NOTE,
         charts=['aits_ch11_ser', 'aits_ch11_scale'], data='; '.join([SEVEN, WEIGHTS])),
    dict(name='AITS_ch11_cost',
         desc='Processor time per forecast of the sixteen 2026 checkpoints on the seven series of Chapter 10 (one '
              'laptop processor, four threads, batches of 16, model loading excluded) against their relative WQL; '
              'the cost/accuracy front of the models that no faster model beats.',
         keywords='foundation models, inference cost, latency, Pareto front, Timestral, Chronos-3, Toto 2.0',
         consts=[SETUP], funcs=[g.ser_scores, g.comp_cost],
         run='N = {}\ncomp_cost(N)\nprint(json.dumps(N["cost"], indent=1))',
         charts=['aits_ch11_cpu_front'], data='; '.join([SEVEN, WEIGHTS])),
    dict(name='AITS_ch11_finetune',
         desc='Chronos-2 fine-tuned on the Romanian hourly load of 1 January 2023 - 12 November 2025 (LoRA, Hu et al. '
              '2022, with and without covariates, and all weights; 1,000 steps, batches of 32, on a processor) and '
              'forecast at the 73 origins of Chapter 10; MASE and WQL against the zero-shot model and the Chapter 10 '
              'models; Diebold-Mariano tests with the HLN correction.',
         keywords='fine-tuning, LoRA, low-rank adaptation, Chronos-2, zero-shot forecasting, electricity load',
         consts=[SETUP], funcs=[g.comp_ft, fmc.ft_task],
         run='N = {}\ncomp_ft(N)\nprint(json.dumps({k: {m: round(v[m], 4) for m in ("mase", "wql")} for k, v in '
             'N["ft"]["R"].items()}, indent=1))\nprint(json.dumps(N["ft"]["dm"], indent=1))\n'
             'print(json.dumps(N["ft"]["info"], indent=1))',
         charts=['aits_ch11_ft'], data='; '.join([ENERGY, WEIGHTS])),
    dict(name='AITS_ch11_catalogue',
         desc='The fev-bench results of the pretrained models (100 tasks, Shchur et al. 2025): skill score against '
              'total inference time with the cost/accuracy front and the models whose weights are flagged '
              'non-commercial, skill against the number of parameters inside model families (Chronos-3, Toto 2.0, '
              'Timestral), the licence audit of the 2026 releases (licence texts read on the model pages, compared '
              'with the fev-bench commercial-use flag) and the worked examples of the lecture.',
         keywords='fev-bench, foundation models, licences, open weights, scaling, Pareto front, skill score',
         consts=[SETUP + '\nimport tsfm_models as TM'],
         funcs=[tm.table, tm.pareto, tm.comp_frontier, tm.comp_size, g.comp_lic, g.comp_worked],
         run='N = {}\nd = table()\ncomp_frontier(N, d)\ncomp_size(N, d)\ncomp_lic(N)\ncomp_worked(N)\n'
             'print(json.dumps(N["frontier"], indent=1, default=str))\nprint(json.dumps(N["lic"], indent=1))',
         charts=['aits_ch11_cat_frontier', 'aits_ch11_cat_size'], data=FEV),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 11, title(11), HERE, data=DATA, submitted=SUBMITTED)
