"""
build_quantlets.py -- Quantlet folders of Chapter 12 (AITS): large language models for time series
==================================================================================================
Metainfo.txt + Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The notebook code is
taken from generate_all_charts.py, llm_core.py, ch12_llm.py, ch12_ofa.py, ch12_context.py and ch12_agent.py
(inspect.getsource), so the Quantlets stay in sync with the slides. The language-model runs are computed once on a
laptop (open weights of the official Hugging Face repositories, revisions fixed in llm_core.LLMS) and cached in
Quantlets/Ch_12/cache; a notebook outside the repository first fetches the needed folders of the AITS repository (a
sparse clone), then reads the caches and recomputes every score, test and chart. The model code is shown for reading
and rerunning (a free Colab GPU runs the 1.7B model; the 8B model needs about 17 GB of memory in bfloat16).
Run:  python3 Quantlets/Ch_12/generate_all_charts.py && python3 Quantlets/Ch_12/build_quantlets.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import generate_all_charts as g                 # noqa: E402
import llm_core as lc                           # noqa: E402
import ch12_llm as cl                           # noqa: E402
import ch12_ofa as co                           # noqa: E402
import ch12_context as cx                       # noqa: E402
import ch12_agent as ca                         # noqa: E402
from aits_quantlets import build_all            # noqa: E402

SUBMITTED = 'Saturday, 12 December 2026'
REVS = '; '.join(f'{v[0]}: {v[1]} at revision {v[2]} ({v[4]})' for v in lc.LLMS.values())
WEIGHTS = ('Language models: open weights from the official Hugging Face repositories of Qwen, revisions fixed: '
           + REVS + '; GPT-2: ' + co.GPT2[0] + ' at revision ' + co.GPT2[1] + ' (MIT); Chronos-2: amazon/chronos-2 '
           'at the revision of Chapter 11 (Apache 2.0); Chronos-3: amazon/chronos-3-base at revision '
           '82143e8cca0640097599f53020829e66423e1f20 (Apache 2.0), text encoder as fixed in the checkpoint')
SEVEN = ('The seven series of Chapter 10 (Romanian load, German-Luxembourg price, ETTh1 OT, UCI electricity MT_002, '
         'Jena temperature, M5 FOODS_3, INDPRO) with the cached forecasts of Chapters 10 and 11 (Quantlets/Ch_10/cache, '
         'Quantlets/Ch_11/cache)')
ETT = 'ETTh1 (Zhou et al. 2021), the first 14,400 rows, data/ett of the AITS repository'
LOAD = ('Romanian hourly load, ENTSO-E transparency data through Energy-Charts (data/energy); Romanian public holidays '
        '(Labour Code, art. 139, through the holidays package) and national observances that are working days '
        '(Wikipedia, "Public holidays in Romania", revision 1317077720, CC BY-SA 4.0), saved in '
        'data/misc/ro_calendar_text.csv')
DATA = '; '.join([SEVEN, ETT, LOAD, WEIGHTS])

SETUP = '''import sys, subprocess, inspect
import matplotlib, matplotlib.dates
# inside the AITS repository: use it; elsewhere (Colab): a sparse clone of the folders this notebook reads
ROOT = next((d for d in ('.', '..', '../..', '../../..') if os.path.isdir(os.path.join(d, 'Quantlets', 'Ch_12'))), None)
if ROOT is None:
    ROOT = 'AITS'
    if not os.path.isdir(ROOT):
        subprocess.run(['git', 'clone', '--depth', '1', '--filter=blob:none', '--sparse',
                        'https://github.com/danpele/AI-Time-Series-Forecasting.git', ROOT], check=True)
        subprocess.run(['git', '-C', ROOT, 'sparse-checkout', 'set', 'Quantlets/common', 'Quantlets/Ch_07',
                        'Quantlets/Ch_09', 'Quantlets/Ch_10', 'Quantlets/Ch_11', 'Quantlets/Ch_12', 'data/energy',
                        'data/weather', 'data/electricity', 'data/ett', 'data/m5', 'data/fredmd', 'data/misc',
                        'charts'], check=True)
for d in ('common', 'Ch_07', 'Ch_10', 'Ch_11', 'Ch_12'):
    sys.path.insert(0, os.path.abspath(os.path.join(ROOT, 'Quantlets', d)))
import generate_all_charts as G            # first: the chapter script of Ch_12 (other chapters have one of the same name)
from generate_all_charts import *          # constants, caches and scores of the chapter script
import llm_core as lc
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

# module constants of the model code shown in a notebook (the chapter script keeps the last word on shared names)
LT_CONST = 'from llm_core import *\nfrom ch12_llm import *\nfrom generate_all_charts import *'
OFA_CONST = ('import torch\nimport torch.nn as nn\nimport torch.nn.functional as F\nfrom ch12_ofa import *\n'
             'from generate_all_charts import *')

NOTE = ('\n\n# The language-model runs are read from Quantlets/Ch_12/cache. To recompute one origin (transformers on a\n'
        '# GPU, or mlx-lm on Apple silicon), e.g. LLMTime with Qwen3-1.7B-Base on the Romanian load:\n'
        '#   from ch10_fm import series_task; y, pos, ctx, Y = series_task("ro_load")\n'
        '#   r = lc.llmtime("q17", ctx[0], Y[0], 24); print(np.median(r["S"], 0))')

QUANTLETS = [
    dict(name='AITS_ch12_llmtime',
         desc='LLMTime (Gruver et al. 2023) with three open base language models (Qwen3-1.7B, 4B and 8B Base) on the '
              'seven series of Chapter 10 at the rolling origins of Chapter 10: the series written as digits (scaling '
              'by an offset and the 0.99-quantile, three digits, comma separators, LLaMA settings of the authors\' '
              'code), 20 sampled continuations per origin, quantiles of the samples; MASE, WQL and NLL per dimension '
              'against the statistical benchmarks of Chapter 2 and Chronos-2 with the same history; Diebold-Mariano '
              'tests with the HLN correction; seconds per forecast on one laptop.',
         keywords='large language models, LLMTime, tokenisation, zero-shot forecasting, Qwen3, Chronos-2, '
                  'Diebold-Mariano test',
         consts=[SETUP, LT_CONST],
         funcs=[g.lt_forecasts, g.comp_lt, lc.scaler, lc.serialize, lc.deserialize, lc.truncate, lc._sample_mlx,
                lc.llmtime, cl.task_lt],
         run='N = {}\ncomp_lt(N)\nprint(pd.DataFrame(N["lt"]["agg"]).T.round(3))\n'
             'print(json.dumps(N["lt"]["secs"], indent=1))\nprint(json.dumps(N["lt"]["worked"], indent=1))' + NOTE,
         charts=['aits_ch12_lt_example', 'aits_ch12_lt_scores', 'aits_ch12_lt_size', 'aits_ch12_lt_cost'],
         data='; '.join([SEVEN, WEIGHTS])),
    dict(name='AITS_ch12_ablation',
         desc='One Fits All (Zhou et al. 2023: frozen GPT-2 blocks between a patch embedding and a linear head) and '
              'the three ablations of Tan et al. (2024): the language model removed, replaced by one attention layer, '
              'replaced by one Transformer block; trained on ETTh1 with the protocol of Chapters 7-9 (12/4/4 months, '
              'standardised, every rolling test window), four horizons, three seeds; test MSE and MAE, paired tests '
              'over the test windows, parameters and training time, against DLinear and PatchTST of Chapters 8-9.',
         keywords='large language models, One Fits All, GPT4TS, ablation, ETTh1, long-horizon forecasting, GPT-2',
         consts=[SETUP, OFA_CONST], funcs=[g.comp_ofa, co.MHA, co.OFA, co.run_one],
         run='N = {}\ncomp_ofa(N)\nprint(pd.DataFrame(N["ofa"]["R"]).T[["mse", "mae", "n_params", "n_train", '
             '"secs_epoch"]])\nprint(json.dumps(N["ofa"]["dm"], indent=1))',
         charts=['aits_ch12_ofa_mse', 'aits_ch12_ofa_cost'], data='; '.join([ETT, WEIGHTS])),
    dict(name='AITS_ch12_context',
         desc='Calendar text as context for the Romanian hourly load, 24 hours ahead from midnight, on the weekday '
              'public holidays, the weekday national observances (working days) and ordinary control days of 2024-'
              '2026: Chronos-2 without covariates, with the public-holiday flag of the calendar, and with the flag '
              'set by an open language model (Qwen3-8B) that reads only the calendar entry and calls a forecasting '
              'tool (with and without its reasoning block); direct forecasts of the language model from the last '
              'seven days with and without the calendar entry; Chronos-3 with and without the calendar entry, turned '
              'into statements by the translator prompts of the chronos-forecasting package run with Qwen3-8B; MAE '
              'and MASE by group of days, Diebold-Mariano tests.',
         keywords='large language models, context-aided forecasting, text covariates, holidays, planner, '
                  'tool calling, Chronos-2, Chronos-3, electricity load',
         consts=[SETUP],
         funcs=[cx.build_calendar, cx.targets, cx.frame, cx.task_c2, cx.parse_call, cx.task_plan, cx.task_direct,
                cx.c3_frames, cx.task_c3, g.ctx_forecasts, g.comp_ctx],
         run='N = {}\ncomp_ctx(N)\nprint(pd.DataFrame({k: {g: v[g]["mae"] for g in v} for k, v in N["ctx"]["R"].items()}).T.round(1))\n'
             'print(json.dumps({k: {g: v[g] for g in ("H", "O", "N")} for k, v in N["ctx"]["plan"].items()}, indent=1))',
         charts=['aits_ch12_ctx_mae', 'aits_ch12_ctx_day', 'aits_ch12_plan'], data='; '.join([LOAD, WEIGHTS])),
    dict(name='AITS_ch12_agent',
         desc='A tool-calling forecasting agent: an open language model (Qwen3-8B) chooses, for each of the seven '
              'series of Chapter 10, a forecaster among the seasonal naive forecast, AutoETS, AutoTheta and Chronos-2, '
              'with tools that describe the series, backtest a model on ten validation origins before the test period '
              'and submit the choice (function-calling schemas, the format of MCP tools); the trace of every episode; '
              'the test MASE of the choices against always Chronos-2 and the lowest validation MASE.',
         keywords='large language models, agents, tool calling, model selection, MCP, Chronos-2, forecasting pipeline',
         consts=[SETUP], funcs=[ca.val_origins, ca.task_val, ca.describe, ca.episode, g.comp_agent],
         run='N = {}\ncomp_agent(N)\nprint(json.dumps(N["agent"]["gm"], indent=1))\n'
             'print(pd.DataFrame({s: {k: v for k, v in r.items() if not k.startswith("trace")} for s, r in '
             'N["agent"]["series"].items()}).T)',
         charts=['aits_ch12_agent'], data='; '.join([SEVEN, WEIGHTS])),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 12, title(12), HERE, data=DATA, submitted=SUBMITTED)
