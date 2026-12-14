"""
build_quantlets.py -- Quantlet folders of Chapter 13 (AITS): evaluating AI forecasters
======================================================================================
Metainfo.txt + Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The notebook code is
taken from leaderboards.py, ch13_compare.py and reproduce.py (inspect.getsource), so the Quantlets stay in sync with
the slides. The leaderboard results are the files saved in data/benchmarks (11 December 2026); the forecasts of
Chapters 10-12 are read from their caches; a notebook outside the repository first fetches the needed folders of the
AITS repository (a sparse clone).
Run:  python3 Quantlets/Ch_13/generate_all_charts.py && python3 Quantlets/Ch_13/build_quantlets.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import leaderboards as lb                       # noqa: E402
import ch13_compare as cm                       # noqa: E402
import reproduce as rp                          # noqa: E402
from aits_quantlets import build_all            # noqa: E402

SUBMITTED = 'Sunday, 13 December 2026'
BENCH = ('Raw results of fev-bench (Shchur et al. 2025; github.com/autogluon/fev), GIFT-Eval (Aksu et al. 2024; '
         'huggingface.co/spaces/Salesforce/GIFT-Eval) and BOOM (Cohen et al. 2025; huggingface.co/spaces/Datadog/BOOM), '
         'saved on 11 December 2026 in data/benchmarks of the AITS repository (Apache 2.0)')
SEVEN = ('The seven series of Chapter 10 (Romanian load, German-Luxembourg price, ETTh1 OT, UCI electricity MT_002, '
         'Jena temperature, M5 FOODS_3, INDPRO) with the cached forecasts of Chapters 10, 11 and 12 '
         '(Quantlets/Ch_10/cache, Quantlets/Ch_11/cache, Quantlets/Ch_12/cache)')
DATA = '; '.join([BENCH, SEVEN])


def setup(folders, mod):
    return f'''import sys, subprocess, inspect
# inside the AITS repository: use it; elsewhere (Colab): a sparse clone of the folders this notebook reads
ROOT = next((d for d in ('.', '..', '../..', '../../..') if os.path.isdir(os.path.join(d, 'Quantlets', 'Ch_13'))), None)
if ROOT is None:
    ROOT = 'AITS'
    if not os.path.isdir(ROOT):
        subprocess.run(['git', 'clone', '--depth', '1', '--filter=blob:none', '--sparse',
                        'https://github.com/danpele/AI-Time-Series-Forecasting.git', ROOT], check=True)
        subprocess.run(['git', '-C', ROOT, 'sparse-checkout', 'set', 'Quantlets/common', 'Quantlets/Ch_13', 'charts',
                        {", ".join(repr(f) for f in folders)}], check=True)
for d in ('common', 'Ch_10', 'Ch_13'):
    sys.path.insert(0, os.path.abspath(os.path.join(ROOT, 'Quantlets', d)))
from {mod} import *                          # constants of the chapter script
import aits_style as st
st.apply()
try:                                       # the chapter scripts select the Agg backend: show charts inline again
    get_ipython().run_line_magic('matplotlib', 'inline')
except NameError:
    pass'''


LB_DIRS = ['data/benchmarks']
CM_DIRS = ['Quantlets/Ch_10', 'Quantlets/Ch_11/cache', 'Quantlets/Ch_12/cache', 'data/energy', 'data/weather',
           'data/electricity', 'data/ett', 'data/m5', 'data/fredmd']
LOAD_LB = 'N = {}\nfev = load_fev()\ngift, ncfg = load_gift()\nboom = load_boom()\n'
LOAD_CM = 'N = {}\nD = load_all()\nR = comp_board(N, D)\n'

QUANTLETS = [
    dict(name='AITS_ch13_leaderboards',
         desc='Rank agreement of three public forecasting benchmarks from their raw results: fev-bench (100 tasks, '
              'skill score of the scaled quantile loss against the seasonal naive, clipped ratios, failed task = '
              'baseline), GIFT-Eval (97 configurations, geometric mean of CRPS relative to the seasonal naive) and '
              'BOOM (leaderboard values); Kendall tau of the rankings of the models present on two and on three '
              'benchmarks; four aggregation rules on the same fev-bench matrix (skill score, arithmetic mean of ratios, '
              'average rank, win rate); ranks of the 2026 models whose makers announced first place (TimesFM-3, '
              'Timestral, t0-gamma, Chronos-3) among all entries, pretrained zero-shot entries and entries without '
              'declared leakage.',
         keywords='forecast evaluation, benchmarks, fev-bench, GIFT-Eval, BOOM, Kendall tau, aggregation, '
                  'geometric mean, foundation models',
         consts=[setup(LB_DIRS, 'leaderboards')],
         funcs=[lb.load_fev, lb.fev_ratios, lb.skill, lb.load_gift, lb.load_boom, lb.nice, lb.fev_full,
                lb.comp_agree, lb.comp_bump, lb.comp_agg, lb.comp_claims],
         run=LOAD_LB + 'comp_agree(N, fev, gift)\ncomp_bump(N, fev, gift, boom)\ncomp_agg(N, fev)\n'
             'comp_claims(N, fev, gift)\nprint(json.dumps({k: N[k] for k in ("agg", "claims")}, indent=1)[:3000])',
         charts=['aits_ch13_lb_claims', 'aits_ch13_lb_agg', 'aits_ch13_lb_agree', 'aits_ch13_lb_bump'], data=BENCH),
    dict(name='AITS_ch13_bootstrap',
         desc='Uncertainty of the fev-bench ranking: task bootstrap (2,000 resamples of the 100 tasks) of the skill '
              'score of the ten leading entries with results on all tasks, probability of rank 1 and 90% rank '
              'intervals; paired comparison of the leader with the next nine entries: 95% task-bootstrap interval of '
              'the difference of skill scores and a sign-flip test of the mean log-ratio difference, Holm-adjusted.',
         keywords='forecast evaluation, bootstrap, leaderboard, rank uncertainty, randomisation test, Holm, fev-bench',
         consts=[setup(LB_DIRS, 'leaderboards')],
         funcs=[lb.load_fev, lb.fev_ratios, lb.skill, lb.nice, lb.fev_full, lb.comp_boot, lb.comp_gap],
         run='N = {}\nfev = load_fev()\ncomp_boot(N, fev)\ncomp_gap(N, fev)\nprint(json.dumps(N, indent=1)[:3000])',
         charts=['aits_ch13_lb_boot', 'aits_ch13_lb_gap'], data=BENCH),
    dict(name='AITS_ch13_leakage',
         desc='Contamination audit of fev-bench and GIFT-Eval: the test-data leakage declared by the submissions '
              '(GIFT-Eval flag per entry, fev-bench flag per task); every fev-bench entry that flags tasks is ranked '
              'again, together with all other entries, on the tasks it did not see in training; model types among the '
              'leading GIFT-Eval entries (agentic systems, fine-tuned and pretrained models).',
         keywords='forecast evaluation, data leakage, contamination, pretraining overlap, foundation models, '
                  'fev-bench, GIFT-Eval',
         consts=[setup(LB_DIRS, 'leaderboards')],
         funcs=[lb.load_fev, lb.fev_ratios, lb.skill, lb.load_gift, lb.nice, lb.comp_leak, lb.comp_types],
         run=LOAD_LB + 'comp_leak(N, fev, gift)\ncomp_types(N, gift)\nprint(json.dumps(N, indent=1)[:3000])',
         charts=['aits_ch13_lb_leak'], data=BENCH),
    dict(name='AITS_ch13_reproduce',
         desc='Re-computation of part of one fev-bench leaderboard row: Chronos-Bolt (base), zero-shot, on eight '
              'univariate tasks (five day-ahead electricity price markets, ERCOT monthly load, weekly hospital '
              'admissions, GEFCom 2014 hourly load) with the task definitions and the evaluation code of the benchmark '
              '(fev 0.8.0), on one laptop processor; SQL and MASE per task against the published results, skill score '
              'of the subset, inference time. The forecasts are cached; re-running them needs the packages fev 0.8.0 '
              'and chronos-forecasting.',
         keywords='reproducibility, forecast evaluation, fev-bench, Chronos-Bolt, zero-shot forecasting, leaderboard',
         consts=[setup(LB_DIRS + ['Quantlets/Ch_13/cache'], 'reproduce')],
         funcs=[rp.task_defs, rp.bolt, rp.predict_bolt, rp.predict_snaive, rp.run_task, rp.chart, rp.main],
         run='# to re-run the forecasts: !pip install fev==0.8.0 chronos-forecasting, then delete cache/rep_*.json\n'
             'main()',
         charts=['aits_ch13_rep'], data=BENCH + '; Chronos-Bolt (base): amazon/chronos-bolt-base (Apache 2.0)'),
    dict(name='AITS_ch13_dmmcs',
         desc='Statistical comparison of fifteen forecasters of Chapters 10-12 on the seven series of Chapter 10 '
              '(statistical benchmarks, foundation models of 2024-2026, LLMTime): MASE and scaled quantile loss per '
              'origin, geometric means relative to the seasonal naive with series-bootstrap intervals and the '
              'probability of rank 1; Diebold-Mariano tests with the HLN correction of every model against the best '
              'model of each series, Holm-adjusted; 90% model confidence sets (Hansen, Lunde and Nason 2011, T_max '
              'statistic, moving-block bootstrap); DM tests among the four 2026 models whose makers claim first place.',
         keywords='Diebold-Mariano test, model confidence set, multiple testing, Holm, foundation models, '
                  'forecast comparison',
         consts=[setup(CM_DIRS, 'ch13_compare')],
         funcs=[cm.cache, cm.mase_scales, cm.overlap_lags, cm.load_all, cm.per_origin, cm.comp_board, cm.comp_dm,
                cm.comp_mcs],
         run=LOAD_CM + 'comp_dm(N, D, R)\ncomp_mcs(N, D, R)\nprint(json.dumps({k: N[k] for k in ("dm", "mcs")}, '
             'indent=1, default=str)[:3000])',
         charts=['aits_ch13_cmp_board', 'aits_ch13_cmp_dm', 'aits_ch13_cmp_mcs'], data=SEVEN),
    dict(name='AITS_ch13_calibration',
         desc='Calibration, cost and repeatability of the fifteen forecasters of Chapters 10-12 on the seven series of '
              'Chapter 10: share of outcomes below each of the nine quantile forecasts, coverage of the 10%-90% band, '
              'mean absolute calibration error; seconds per forecast on one laptop against the accuracy; run-to-run '
              'variation of LLMTime (Qwen3-8B), with the 20 sampled paths of each origin split at random into two runs '
              'of 10 paths.',
         keywords='calibration, probabilistic forecasting, quantiles, latency, run-to-run variation, LLMTime, '
                  'foundation models',
         consts=[setup(CM_DIRS, 'ch13_compare')],
         funcs=[cm.cache, cm.mase_scales, cm.overlap_lags, cm.load_all, cm.per_origin, cm.comp_board, cm.comp_calib,
                cm.comp_latency, cm.comp_runs],
         run=LOAD_CM + 'comp_calib(N, D)\ncomp_latency(N, D)\ncomp_runs(N, D, R)\n'
             'print(json.dumps({k: N[k] for k in ("calib", "latency", "runs")}, indent=1, default=str)[:3000])',
         charts=['aits_ch13_cmp_calib', 'aits_ch13_cmp_latency', 'aits_ch13_cmp_runs'], data=SEVEN),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 13, title(13), HERE, data=DATA, submitted=SUBMITTED)
