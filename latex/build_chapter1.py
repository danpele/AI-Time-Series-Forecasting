r"""
build_chapter1.py -- Chapter 1 of AITS: Forecasting as a learning problem: workflow, baselines and leakage-free
validation (lecture)
================================================================================================================
Every number @{key} comes from Quantlets/Ch_01/ch1_numbers.json (generate_all_charts.py); none is typed by hand.
Students know MAE, RMSE, MASE and time-series cross-validation from TSA, Chapters 0 and 4; DM, MCS and scoring rules
are in ATS, Chapter 1 and AITS Chapter 13. Here: the claims behind the workflow, with their properties and failure modes.
Output: EN/Courses/chapter1_forecasting_workflow_baselines_validation.tex
Run:
  python3 Quantlets/Ch_01/generate_all_charts.py
  python3 latex/build_chapter1.py && python3 latex/aits_build.py compile 1
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, items, table, cols, block   # noqa: E402
from ch1_common import REFS, QLURL, bib, load, date, month      # noqa: E402

N = load()
V = Values()
P = V.put
D = Deck(1, 'lecture', refs=REFS)


def ql(folder):
    return f'\\quantlet{{{folder.replace("_", chr(92) + "_")}}}{{\\qlurl{{{folder}}}}}'


def chart(title, fig, folder, bullets, h='0.56\\textheight', size='footnotesize'):
    body = (f'\\begin{{center}}\n\\includegraphics[width=0.97\\textwidth,height={h},keepaspectratio]{{{fig}.pdf}}\n'
            f'\\end{{center}}\n\\vspace{{-0.25cm}}\n' + items(*bullets) + '\n' + ql(folder))
    D.frame(title, body, size)


def interp(what, bullets, size='small'):
    D.frame(f'Interpretation of {what}', items(*bullets), size)


def qa(question, answer):
    D.frame('Question for the room', items(*question))
    D.frame('Answer', items(*answer))


# =============================================================================
# NUMBERS
# =============================================================================
O = N['overview']
V.int('o.days', O['n_days'])
V.int('o.hours', O['n_hours'])
V.raw('o.first', date(O['first']))
V.raw('o.last', date(O['last']))
P('o.mean', O['mean'], 2)
P('o.max', O['max'], 2)
P('o.min', O['min'], 2)
V.raw('o.maxt', date(O['max_time']) + ', ' + O['max_time'][11:16])
V.raw('o.mint', date(O['min_time']) + ', ' + O['min_time'][11:16])
P('o.peak', O['peak_wd'], 2)
P('o.trough', O['trough_wd'], 2)
P('o.sun', 100 * (1 - O['ratio_sun_wd']), 0)
P('o.acf1', O['acf1'], 2)
P('o.acf24', O['acf24'], 2)
P('o.acf168', O['acf168'], 2)
V.int('o.hol', O['n_hol'])
P('o.y23', O['yearly']['2023'], 2)
P('o.y26', O['yearly']['2026'], 2)

M = N['multistep']
V.int('ms.n', M['n_origins'])
V.raw('ms.first', date(M['first']))
V.raw('ms.last', date(M['last']))
for k, t in [('Recursive', 'rec'), ('Direct', 'dir'), ('Seasonal naive (168)', 'sn')]:
    P(f'ms.{t}.mae', M['mae'][k], 0)
    P(f'ms.{t}.mase', M['mase'][k], 3)
    P(f'ms.{t}.h1', M['h1'][k], 0)
    P(f'ms.{t}.h24', M['h24'][k], 0)
V.int('ms.nb', M['n_better_direct'])

B = N['baselines']
V.int('b.n', B['n_origins'])
V.raw('b.first', date(B['first']))
V.raw('b.last', date(B['last']))
BK = [('Mean', 'mean'), ('Naive', 'naive'), ('Drift', 'drift'), ('Seasonal naive (24)', 'sn24'),
      ('Seasonal naive (168)', 'sn168')]
for k, t in BK:
    P(f'b.{t}.mae', 1000 * B['table'][k]['MAE'], 0)
    P(f'b.{t}.rmse', 1000 * B['table'][k]['RMSE'], 0)
    P(f'b.{t}.mape', B['table'][k]['MAPE'], 2)
    P(f'b.{t}.smape', B['table'][k]['sMAPE'], 2)
    P(f'b.{t}.mase', B['table'][k]['MASE'], 3)
    P(f'b.{t}.rmsse', B['table'][k]['RMSSE'], 3)
for i, dname in enumerate(['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']):
    P(f'b.sn24.{dname}', B['dow']['Seasonal naive (24)'][i], 0)
    P(f'b.sn168.{dname}', B['dow']['Seasonal naive (168)'][i], 0)
P('b.hol', B['hol_mae'], 0)
P('b.nonhol', B['nonhol_mae'], 0)
P('b.share24', 100 * B['share_days_24_wins'], 1)
V.raw('b.hbest', str(B['hour_best168']))
V.raw('b.hworst', str(B['hour_worst168']))

DY = N['daily']
V.int('dy.n', DY['n_origins'])
V.raw('dy.first', date(DY['first']))
V.raw('dy.last', date(DY['last']))
P('dy.level', DY['mean_daily'], 1)
for k, t in [('Rolling 7-day mean', 'roll'), ('Seasonal naive (7)', 'sn7'), ('Calendar regression', 'cal')]:
    P(f'dy.{t}.mae', DY['mae'][k], 2)
    P(f'dy.{t}.mase', DY['mase'][k], 3)
    P(f'dy.{t}.h1', DY['h1'][k], 2)
    P(f'dy.{t}.h7', DY['h7'][k], 2)
    P(f'dy.{t}.gain', 100 * (1 - DY['gmean_rel'][k]), 1)

S = N['smape']
P('s.over', S['over50'], 1)
P('s.under', S['under50'], 1)
P('s.x3', S['sape_x3'], 1)

MT = N['metrics']
V.raw('m.n', str(MT['n_series']))
V.raw('m.months', str(MT['n_months']))
V.raw('m.first', month(MT['first']))
V.raw('m.last', month(MT['last']))
V.raw('m.ninf', str(MT['n_mape_inf']))
V.int('m.nzero', MT['n_zero_actual'])
P('m.medmape', MT['mape_median_naive'], 0)
V.raw('m.worst', MT['mape_worst_series'].replace('_', '\\_'))
V.int('m.worstv', round(MT['mape_worst_value']))
P('m.am1', MT['amean_ar_naive'], 3)
P('m.am2', MT['amean_naive_ar'], 3)
P('m.gm', MT['gmean_ar_naive'], 3)
P('m.gm2', 1 / MT['gmean_ar_naive'], 3)
P('m.share', 100 * MT['share_ar_better'], 1)
AG = MT['agg']
for k, t in [('Mean', 'mean'), ('Naive', 'naive'), ('AR(1)', 'ar'), ('Mean of last 12', 'm12')]:
    P(f'm.{t}.mase', AG['Mean MASE'][k], 3)
    P(f'm.{t}.smape', AG['Mean sMAPE'][k], 1)
    P(f'm.{t}.medmape', AG['Median MAPE'][k], 0)
    P(f'm.{t}.rmse', AG['Mean RMSE (scale-dependent)'][k], 4)
    P(f'm.{t}.gm', AG['Rel. MAE, geometric mean'][k], 3)
    P(f'm.{t}.am', AG['Rel. MAE, arithmetic mean'][k], 3)
NC = MT['n_codes']
V.raw('m.codes', ', '.join(f'{NC[c]} with code {c}' for c in sorted(NC)))

E = N['elicit']
V.int('e.n', E['n'])
P('e.skew', E['skew'], 2)
for ln, t in [('Squared loss', 'sq'), ('Absolute loss', 'abs'), ('Pinball loss, tau = 0.9', 'pin')]:
    for k, u in [('Mean correction', 'mean'), ('Median correction', 'med'), ('0.9-quantile correction', 'q9')]:
        P(f'e.{t}.{u}', 100 * (E['rel'][ln][k] - 1), 1)

HO = N['holdout']
V.raw('ho.n', str(HO['n_blocks']))
P('ho.share', 100 * HO['share_168_wins'], 0)
P('ho.min', HO['min'], 2)
P('ho.max', HO['max'], 2)
P('ho.full', HO['full'], 3)
V.raw('ho.minb', date(HO['min_block']))
V.raw('ho.maxb', date(HO['max_block']))

PU = N['purge']
V.raw('pu.nin', str(PU['n_in']))
V.raw('pu.first', date(PU['first_in']))
V.raw('pu.last', date(PU['last_in']))
P('pu.s0', PU['shuffled'][0], 0)
P('pu.s1', PU['shuffled'][1], 0)
P('pu.s3', PU['shuffled'][3], 0)
P('pu.b0', PU['blocked'][0], 0)
P('pu.b7', PU['blocked'][PU['gaps'].index(7)], 0)
P('pu.roll', PU['rolling'], 0)
P('pu.oos', PU['oos'], 0)
P('pu.r0', 100 * (1 - PU['ratio0']), 0)
P('pu.n0', PU['ntr_shuffled'][0], 0)
P('pu.n3', PU['ntr_shuffled'][3], 0)
P('pu.n7', PU['ntr_shuffled'][PU['gaps'].index(7)], 0)
P('pu.nb7', PU['ntr_blocked'][PU['gaps'].index(7)], 0)

LL = N['leak_load']
V.int('ll.n', LL['n_hours'])
for k, t in [('Seasonal naive (168)', 'sn'), ('Clean pipeline', 'clean'), ('Full-sample scaling', 'scale'),
             ('Centred 24-hour mean', 'c24'), ('Centred 3-hour mean', 'c3')]:
    P(f'll.{t}', LL['mae'][k], 0)
P('ll.gclean', 100 * LL['gain_clean'], 1)
P('ll.gc24', 100 * LL['gain_c24'], 1)
P('ll.gc3', 100 * LL['gain_c3'], 1)
P('ll.gscale', 100 * LL['gain_scale'], 4)

LF = N['leak_fredmd']
V.raw('lf.n', str(LF['n_series']))
V.raw('lf.first', month(LF['1_0']['first']))
V.raw('lf.last', month(LF['1_0']['last']))
V.raw('lf.nobs', str(LF['1_0']['n']))
for h in (1, 6, 12):
    for lk in (0, 1):
        P(f'lf.{h}.{lk}', LF[f'{h}_{lk}']['rel_mse'], 2)
        P(f'lf.{h}.{lk}.pre', LF[f'{h}_{lk}']['rel_mse_pre2020'], 2)

RT = N['realtime']
V.raw('rt.n', str(RT['n']))
V.raw('rt.first', date(RT['first']))
V.raw('rt.last', date(RT['last']))
P('rt.rt', RT['rmse_rt'], 2)
P('rt.ps', RT['rmse_pseudo'], 2)
P('rt.rtp', RT['rmse_rt_pre2020'], 2)
P('rt.psp', RT['rmse_pseudo_pre2020'], 2)
P('rt.diffp', 100 * (RT['rmse_rt_pre2020'] / RT['rmse_pseudo_pre2020'] - 1), 1)
P('rt.mad', RT['mad_rev'], 2)
P('rt.max', RT['max_rev'], 1)
V.raw('rt.maxm', month(RT['max_rev_month']))
P('rt.sd', RT['sd_growth'], 1)
P('rt.fd', RT['mad_fc_diff'], 2)

BH = N['bhk']
V.int('bh.reps', BH['reps_lin'])
V.int('bh.mlp', BH['reps_mlp'])
P('bh.sd', BH['sar_sd'], 0)
PR = ['5-fold CV', 'LOOCV', 'nonDepCV', 'OOS']
for dgp, t in [('AR(3)', 'ar3'), ('MA(1)', 'ma1'), ('AR(12)', 'ar12')]:
    dd = 0 if dgp == 'AR(12)' else 3
    for pr in PR:
        u = pr.replace('-', '').replace(' ', '').lower()
        for p in (1, 3, 5):
            P(f'bh.{t}.{u}.{p}', BH['linear'][dgp][pr][p - 1][0], dd)
            P(f'bh.{t}.{u}.{p}.b', BH['linear'][dgp][pr][p - 1][1], dd)
    for pr in ['5-fold CV', 'nonDepCV', 'OOS']:
        u = pr.replace('-', '').replace(' ', '').lower()
        for p in (2, 3, 5):
            P(f'bhm.{t}.{u}.{p}', BH['mlp'][dgp][pr][p - 1][0], dd)
            P(f'bhm.{t}.{u}.{p}.b', BH['mlp'][dgp][pr][p - 1][1], dd)
# the paper's Table 1 (RMSE columns), stored in ch1_numbers.json by the replication
BP = BH['paper']
for dgp, t in [('AR(3)', 'ar3'), ('MA(1)', 'ma1'), ('AR(12)', 'ar12')]:
    dd = 0 if dgp == 'AR(12)' else 3
    for pr in PR:
        u = pr.replace('-', '').replace(' ', '').lower()
        for p in (1, 3, 5):
            P(f'bp.{t}.{u}.{p}', BP[dgp][pr][p - 1][0], dd)
            P(f'bp.{t}.{u}.{p}.b', BP[dgp][pr][p - 1][1], dd)

TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# OPENING
# =============================================================================
D.frame("Today's question and route", items(
    ('\\textbf{Question}: when does a forecasting result count as evidence that a method works?',
     ['a forecast accuracy number is a claim; it needs a task definition, a baseline, a loss and a validation design fixed before the model is fitted']),
    ('\\textbf{Route} of the chapter',
     ['the forecasting task: information set, origin, horizon; multi-step strategies; local and global models',
      'baselines as the null hypothesis; error measures and their pathologies',
      'validation for dependent data: rolling origin, cross-validation for autoregressions, purging and embargo',
      'leakage: a taxonomy and two ``find the leak\'\' cases; the backtest protocol used all semester']),
    'Statistical comparison of forecasters (DM, MCS) and proper scoring rules: ATS, Chapter 1 and Chapter 13 of this course'))

D.frame('Prerequisites for Today (1/2)', items(
    ('From TSA, Chapter 4: point forecasts, MAE, RMSE, MAPE, MASE and rolling-origin evaluation',
     ['$e_{t+h} = y_{t+h} - \\hat y_{t+h|t}$: the error of the forecast made at $t$ for $t + h$',
      'MASE: MAE divided by the in-sample MAE of the (seasonal) naive forecast']),
    ('From TSA, Chapter 0: stationarity, autocorrelation, AR and MA processes',
     ['AR($p$): $y_t = c + \\phi_1 y_{t-1} + \\dots + \\phi_p y_{t-p} + \\varepsilon_t$; MA(1): $y_t = \\varepsilon_t + \\theta\\varepsilon_{t-1}$']),
    ('Python: numpy, pandas, scikit-learn (pipelines, \\texttt{KFold}, \\texttt{TimeSeriesSplit}, ridge, random forest)',
     ['a scikit-learn \\texttt{Pipeline} chains pre-processing and model so that both are fitted on the same training data'])))

D.frame('Prerequisites for Today (2/2)', items(
    ('Loss and functional: a loss $L(\\hat y, y)$ defines which property of the predictive distribution is optimal',
     ['squared loss $\\to$ mean, absolute loss $\\to$ median, pinball loss $\\to$ quantile (ATS, Chapter 1)']),
    ('Principal components: the first $k$ eigenvectors of the correlation matrix of a standardised panel',
     ['factor estimates $\\hat F_t$: the projections of the panel on these eigenvectors']),
    ('Cross-validation (CV): $K$-fold CV splits the rows of a data set into $K$ folds, fits on $K - 1$ and scores on the left-out fold',
     ['leave-one-out CV (LOOCV): $K$ equals the number of rows'])))

D.frame('Learning outcomes', items(
    'Specify a forecasting task completely: target, information set, origin, horizon, frequency and type of forecast',
    'Choose recursive, direct or joint (MIMO) multi-step strategies and state their bias--variance trade-off',
    'Set up seasonal and non-seasonal baselines and use them as the null hypothesis of every comparison',
    'Diagnose the pathologies of percentage, relative and scaled error measures and aggregate relative errors correctly',
    'Decide when $K$-fold CV is valid for autoregressions, and purge and embargo overlapping targets',
    'Recognise and remove leakage in time-series pipelines; apply the AITS backtest protocol'))

D.frame('Data used in this chapter', table(
    TB + 'p{4.1cm}' + TB + 'p{4.9cm}' + TB + 'p{2.6cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['Electricity load, Romania (hourly), @{o.first} to @{o.last} & Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data & baselines, leakage',
     'FRED-MD, US monthly macro panel (vintage of October 2026) & Federal Reserve Bank of St.\\ Louis, \\refMN & error measures, factors',
     'US industrial production, real-time vintages & ALFRED (St.\\ Louis Fed) & revisions',
     'Simulated AR(3), MA(1) and seasonal AR(12) series & design of \\refBHK, Section 4 & CV validity'],
    size='scriptsize') + items(
    'Load: 15-minute values averaged within each local hour; daylight-saving days mapped to 24 hours',
    'All sources are public and need no account or key'), 'footnotesize')

D.frame('Reading and tools', items(
    ('Surveys: \\refPetro\\ (the forecasting workflow, open access), \\refHAB\\ (evaluation pitfalls), \\refTash',
     ['textbook: \\refFPP, Chapter 5 (the forecaster\'s toolbox)']),
    ('Python Quantlets of this chapter: \\href{' + QLURL + '}{Quantlets/Ch\\_01}',
     ['the harness \\texttt{aits\\_backtest.py} (rolling origin, baselines, metrics) is used in every chapter']),
    'Lecture notebook: \\href{\\colaburl{notebooks/EN/chapter1_lecture_notebook.ipynb}}{open in Google Colab}'))

# =============================================================================
# 1. THE FORECASTING TASK
# =============================================================================
D.section('The forecasting task')

D.frame('A forecast is a function of an information set', items(
    ('Target $y_{t+h}$; \\textbf{origin} $t$; \\textbf{horizon} $h \\in \\{1, \\dots, H\\}$; \\textbf{frequency}: the time step of $t$',
     ['$\\mathcal{I}_t$: the \\textbf{information set} at the origin, all data that are \\emph{published} by time $t$',
      'a forecast is a map $\\hat y_{t+h|t} = f(\\mathcal{I}_t)$; anything outside $\\mathcal{I}_t$ is leakage']),
    ('$\\mathcal{I}_t$ is about publication, not about the time stamp',
     ['a day-ahead load forecast is due before noon of the previous day; we use the end of that day, a simplification',
      'macro data are published with lags and revised later (Section 5)']),
    ('Exogenous inputs $x$ are in $\\mathcal{I}_t$ only as forecasts, unless they are known in advance',
     ['calendar effects and holidays are known; temperature is not (a weather forecast is)'])))

D.frame('What is forecast: point, quantile, density', items(
    ('\\textbf{Point}: one number per $(t, h)$; it must name the functional it targets (mean, median, quantile)',
     ['the loss used in evaluation decides which functional is optimal (Section 3, \\refGn)']),
    ('\\textbf{Quantile} $q_\\tau$ and \\textbf{interval} forecasts: several numbers per $(t, h)$; scored by the pinball loss',
     ['\\textbf{density}: a full predictive distribution $F_{t+h|t}$; scored by CRPS or the log score']),
    'Probabilistic forecasting and proper scoring rules: Chapter 4; conformal intervals: Chapter 5',
    'This chapter treats point forecasts; the validation design carries over unchanged to the other targets'))

D.frame('Multi-step strategies: recursive, direct, MIMO', items(
    ('\\textbf{Recursive} (iterated): fit one model $y_{t+1} = g(y_t, \\dots, y_{t-p+1}) + \\varepsilon_{t+1}$, feed forecasts back',
     ['one model for all $h$; errors of misspecification compound with $h$']),
    ('\\textbf{Direct}: one model per horizon, $y_{t+h} = g_h(y_t, \\dots, y_{t-p+1}) + u_{t+h}$',
     ['$H$ models; no compounding, but $u_{t+h}$ is MA($h - 1$) and each $g_h$ is estimated separately']),
    ('\\textbf{MIMO} (multi-input multi-output): one model returns the vector $(\\hat y_{t+1}, \\dots, \\hat y_{t+H})$',
     ['for linear least squares with the same inputs, MIMO equals direct; with neural networks it shares parameters across $h$',
      'hybrids (DirRec, DIRMO) and a comparison on the NN5 competition: \\refBTBAS'])), 'small')

D.frame('Recursive or direct: the theory', items(
    ('If the one-step model is correctly specified, recursive forecasts are efficient: they use the model\'s restrictions',
     ['direct estimation pays a variance cost for ignoring them \\refChev']),
    ('Under misspecification, direct estimation targets the $h$-step loss itself and is robust',
     ['the bias of the iterated forecast can grow with $h$; the direct forecast estimates the $h$-step projection']),
    ('Evidence on 170 US macro series: iterated AR forecasts tend to beat direct ones, more so at long horizons \\refMSW',
     ['on the NN5 data (daily cash withdrawals), multiple-output strategies did best \\refBTBAS']),
    'Conclusion: an empirical question, to be settled by the backtest, horizon by horizon'))

chart('Recursive and direct linear autoregressions for the day-ahead load', 'aits_ch1_rec_direct', 'AITS_ch1_task_multistep', [
    'Romanian load, @{ms.n} daily origins at 23:00 from @{ms.first} to @{ms.last}; refit every 28 days on the last 364 days',
    'Recursive: lags 1--24 and 168 of the hourly load; direct: the last 24 hours and the same hour a week earlier'])

interp('the multi-step comparison', [
    ('Average MAE: direct @{ms.dir.mae} MW, recursive @{ms.rec.mae} MW, seasonal naive (168) @{ms.sn.mae} MW',
     ['MASE (scale: in-sample seasonal naive, period 24): @{ms.dir.mase}, @{ms.rec.mase}, @{ms.sn.mase}']),
    'At $h = 1$ (midnight): direct @{ms.dir.h1}, recursive @{ms.rec.h1}, seasonal naive @{ms.sn.h1} MW; at $h = 24$: @{ms.dir.h24}, @{ms.rec.h24}, @{ms.sn.h24} MW',
    'Direct is better at @{ms.nb} of 24 horizons: the one-step linear model is misspecified for a load with hour-specific dynamics',
    'Both beat the seasonal naive on average; the margin shrinks from $h = 1$ to $h = 24$'])

D.frame('Local and global models', items(
    ('\\textbf{Local}: one model per series, fitted on that series only (ARIMA, ETS: TSA, Chapters 5 and 6)',
     ['\\textbf{global}: one model with shared parameters for a whole collection of series']),
    ('\\refMMH: for a set of series, a global model can produce the same forecasts as local models, at a higher complexity',
     ['global models need no similarity between series to be valid',
      'the gain comes from pooling: more data per parameter']),
    ('Consequences for evaluation',
     ['a global model trained on the test periods of \\emph{other} series sees information from the future: the cut-off must be a calendar date, not a per-series split',
      'global models with gradient boosting: Chapter 3; foundation models as the limit case: Chapters 10 and 11'])), 'small')

D.frame('The forecasting workflow', items(
    ('The forecasting process reviewed by \\refPetro: problem, data, model, evaluation, deployment, monitoring',
     ['each step makes decisions that can leak information into the next']),
    ('The decisions fixed \\emph{before} any model is fitted',
     ['target, frequency, horizons, origins, information set at each origin',
      'baselines, error measures, validation scheme, the test period']),
    ('The decisions made \\emph{on the training data only}',
     ['features, transformations, scaling, imputation, hyper-parameters, model selection']),
    'Writing the first list down is the pre-registration of a forecasting study (Section 6)'))

chart('The Romanian hourly load', 'aits_ch1_load_overview', 'AITS_ch1_task_multistep', [
    'Energy-Charts (ENTSO-E data), @{o.days} days, @{o.first} to @{o.last}; left: daily mean, red dots on public holidays; right: average hourly profile by type of day'], h='0.6\\textheight')

interp('the load data', [
    ('Mean @{o.mean} GW; maximum @{o.max} GW (@{o.maxt}); minimum @{o.min} GW (@{o.mint})',
     ['annual means: @{o.y23} GW in 2023, @{o.y26} GW in 2026 so far']),
    ('Three seasonal cycles: daily (two peaks on working days, @{o.peak} GW at the evening peak), weekly and annual',
     ['Sunday and holiday load is @{o.sun}\\% below working-day load on average; @{o.hol} holidays in the sample']),
    'Autocorrelation of the hourly series: @{o.acf1} at lag 1, @{o.acf24} at lag 24, @{o.acf168} at lag 168',
    'Holidays move the weekly pattern: a lag-168 baseline fails on them and on the week after'])

D.recap('the forecasting task', [
    'A forecast is a function of the information set at the origin; publication dates, not time stamps, define it',
    'Recursive and direct strategies trade variance for robustness to misspecification; MIMO equals direct for linear least squares',
    'Global models pool series; with them the train--test cut-off must be a calendar date',
    'The workflow separates decisions fixed in advance from decisions made on training data'])

# =============================================================================
# 2. BASELINES AS THE NULL HYPOTHESIS
# =============================================================================
D.section('Baselines as the null hypothesis')

D.frame('Four baselines', items(
    ('\\textbf{Mean}: $\\hat y_{t+h|t} = \\bar y$ over the training window; optimal for white noise around a constant',
     ['\\textbf{naive}: $\\hat y_{t+h|t} = y_t$; optimal for a random walk']),
    ('\\textbf{Seasonal naive} with period $m$: $\\hat y_{t+h|t} = y_{t+h-m\\lceil h/m \\rceil}$, the last value of the same season',
     ['$\\lceil h/m \\rceil$: the smallest integer not below $h/m$; for $h \\le m$ the value $m$ steps before the target']),
    ('\\textbf{Drift}: $\\hat y_{t+h|t} = y_t + h\\,(y_t - y_{t-n+1})/(n - 1)$, the naive forecast plus the average change of the last $n$ observations',
     ['equivalent to extrapolating the line through the first and last observation of the window \\refFPP']),
    'Each baseline is the optimal forecast of a simple data-generating process: beating it is the minimum evidence that a model learned more'), 'small')

D.frame('Why a baseline is a null hypothesis', items(
    ('A claim ``model A forecasts well\'\' is a comparison: A against the best simple method on the same origins and loss',
     ['$H_0$: A is not more accurate than the baseline; the evidence is the out-of-sample loss difference (tests: ATS, Chapter 1)']),
    ('\\refMSAa: on 1045 monthly M3 series, popular ML methods were less accurate than eight traditional statistical methods',
     ['the paper asks for comparisons on many series, with the benchmarks and the data published']),
    ('A baseline also checks the pipeline: an ``ML model\'\' worse than the seasonal naive has a bug or a leak in reverse',
     ['and a model far better than every baseline on the first try deserves a leak audit (Section 5)'])))

D.frame('Which seasonal naive for hourly load?', items(
    ('Two seasonal periods: daily ($m = 24$) and weekly ($m = 168$)',
     ['lag 24 copies yesterday: right for Tuesday to Friday, wrong after a weekend or a holiday',
      'lag 168 copies the same hour a week earlier: right for weekdays and weekends, wrong after a holiday week']),
    ('Day-ahead design used in this chapter: origin at 23:00 of day $d - 1$, targets the 24 hours of day $d$',
     ['forecast days from @{b.first} to @{b.last}: @{b.n} origins fixed before any model is fitted',
      'mean and drift use a sliding window of the last 28 days; MASE and RMSSE are scaled by the in-sample seasonal naive ($m = 24$) of that window'])))

D.frame('Day-ahead baselines on the Romanian load', table(
    'lrrrrrr', '\\textbf{Baseline} & \\textbf{MAE} & \\textbf{RMSE} & \\textbf{MAPE} & \\textbf{sMAPE} & \\textbf{MASE} & \\textbf{RMSSE}',
    ['Mean (28 days) & @{b.mean.mae} & @{b.mean.rmse} & @{b.mean.mape} & @{b.mean.smape} & @{b.mean.mase} & @{b.mean.rmsse}',
     'Naive & @{b.naive.mae} & @{b.naive.rmse} & @{b.naive.mape} & @{b.naive.smape} & @{b.naive.mase} & @{b.naive.rmsse}',
     'Drift (28 days) & @{b.drift.mae} & @{b.drift.rmse} & @{b.drift.mape} & @{b.drift.smape} & @{b.drift.mase} & @{b.drift.rmsse}',
     'Seasonal naive, lag 24 & @{b.sn24.mae} & @{b.sn24.rmse} & @{b.sn24.mape} & @{b.sn24.smape} & @{b.sn24.mase} & @{b.sn24.rmsse}',
     'Seasonal naive, lag 168 & @{b.sn168.mae} & @{b.sn168.rmse} & @{b.sn168.mape} & @{b.sn168.smape} & @{b.sn168.mase} & @{b.sn168.rmsse}'],
    size='footnotesize') + items(
    'MAE and RMSE in MW, MAPE and sMAPE in \\%; @{b.n} forecast days, 24 hours each',
    'The two seasonal baselines halve the error of the non-seasonal ones; lag 168 is better on average'), 'small')

chart('Baseline error by hour of the day', 'aits_ch1_baselines_hour', 'AITS_ch1_baselines', [
    'MAE by target hour, @{b.first} to @{b.last}; log scale'])

interp('the error by hour', [
    ('Non-seasonal baselines copy the 23:00 level into the whole day: small error at night, large at the morning and evening peaks',
     ['the 28-day mean is barely better than the naive (@{b.mean.mae} against @{b.naive.mae} MW): a level is not a daily profile']),
    'Seasonal naive (168) is most accurate at hour @{b.hbest} and least accurate at hour @{b.hworst}; at midday the weekly pattern is least stable (solar generation behind the meter, weather)',
    'Any model for this load must be judged hour by hour against the seasonal naive, not against the mean'])

chart('Seasonal naive forecasts by day of the week', 'aits_ch1_baselines_dow', 'AITS_ch1_baselines', [
    'MAE by weekday of the target day, @{b.first} to @{b.last}'])

interp('the weekday pattern', [
    ('Lag 24 is better from Tuesday to Friday (@{b.sn24.wed} MW on Wednesdays) but fails on Mondays (@{b.sn24.mon} MW, copies Sunday) and weekends',
     ['lag 168 is flatter across the week: @{b.sn168.wed} MW on Wednesdays, @{b.sn168.mon} MW on Mondays']),
    'Lag 24 is more accurate on @{b.share24}\\% of the forecast days: the average hides two regimes',
    'On public holidays lag 168 has an MAE of @{b.hol} MW, against @{b.nonhol} MW on other days',
    'The strongest simple benchmark combines the two by day type: a baseline can itself be engineered, and must then be fixed before the test'])

qa(['A foundation model beats a rolling weekly average on daily site load. What does that tell us?',
    'The claim: a \\href{https://www.linkedin.com/posts/arnaud-verstraeten-is-awesome_time-series-foundation-models-tsfms-have-share-7527001718425915392-mlt7/}{practitioner post (LinkedIn, November 2026)} that time series foundation models have ``solved\'\' local load forecasting; a practitioner claim, not a study'],
   [('Very little: the comparator is too weak',
     ['a rolling 7-day mean ignores the weekly cycle; the null for daily load is the seasonal naive with lag 7 and a calendar regression (weekday and holiday effects)']),
    ('One site, no error measure, no forecast origins, no test period: no evidence',
     ['the claim needs pre-registered origins, horizons, a scale-free measure and the strong baselines (Section 6)']),
    'Next slide: how much a rolling weekly mean loses against these nulls on the Romanian load'])

chart('A weak and two strong baselines for daily load', 'aits_ch1_daily_baselines', 'AITS_ch1_baselines', [
    'Romanian daily load (GWh), @{dy.n} daily origins from @{dy.first} to @{dy.last}, horizons 1 to 7 days, expanding window, refit every 28 days',
    'Calendar regression: weekday and holiday dummies and two annual Fourier pairs, least squares; MASE scaled by the in-sample seasonal naive (lag 7)'])

interp('the daily baselines', [
    ('MAE: rolling 7-day mean @{dy.roll.mae}, seasonal naive (7) @{dy.sn7.mae}, calendar regression @{dy.cal.mae} GWh, for a mean daily load of @{dy.level} GWh',
     ['MASE: @{dy.roll.mase}, @{dy.sn7.mase} and @{dy.cal.mase}']),
    ('Geometric mean of relative MAE over origins: the seasonal naive is @{dy.sn7.gain}\\% and the calendar regression @{dy.cal.gain}\\% more accurate than the rolling mean',
     ['at 7 days ahead: @{dy.roll.h7} against @{dy.sn7.h7} and @{dy.cal.h7} GWh']),
    'Beating the rolling weekly mean is reached by copying last week: any model claim must be stated against the stronger nulls'])

D.recap('baselines', [
    'Mean, naive, seasonal naive and drift are the optimal forecasts of simple processes; they are the null hypothesis',
    'For hourly load the seasonal period matters: lag 168 wins on average, lag 24 on most working days',
    'Report baselines on the same origins, horizons and metrics as the model; per hour and per day type when the error is heterogeneous'])

# =============================================================================
# 3. ERROR MEASURES AND THEIR PATHOLOGIES
# =============================================================================
D.section('Error measures and their pathologies')

D.frame('A taxonomy of point-forecast error measures', items(
    ('\\refHK\\ classify measures by how the error $e_t = y_t - \\hat y_t$ is standardised',
     ['\\textbf{scale-dependent}: MAE $= \\mathrm{mean}|e_t|$, RMSE $= \\sqrt{\\mathrm{mean}(e_t^2)}$',
      '\\textbf{percentage}: $p_t = 100 e_t / y_t$; MAPE $= \\mathrm{mean}|p_t|$, sMAPE',
      '\\textbf{relative errors}: $r_t = e_t / e^*_t$, with $e^*_t$ the error of a benchmark',
      '\\textbf{relative measures}: e.g.\\ relative MAE $= \\mathrm{MAE}/\\mathrm{MAE}^*$ on the same data',
      '\\textbf{scaled}: $q_t = e_t / s$ with $s$ an in-sample scale; MASE $= \\mathrm{mean}|q_t|$']),
    'Scale-dependent measures cannot be averaged across series of different units; the other classes can, each with a failure mode'), 'small')

D.frame('Percentage errors', items(
    ('MAPE is undefined when $y_t = 0$ and explodes when $y_t$ is near 0 \\refHK',
     ['meaningless for data without a natural zero (temperatures in Celsius, growth rates, interest-rate changes)']),
    ('MAPE penalises over-forecasts more heavily than under-forecasts of the same size for positive data',
     ['an under-forecast costs at most 100\\%, an over-forecast without bound',
      'minimising MAPE favours forecasts that are biased downwards']),
    ('sMAPE (M3, M4): $\\mathrm{sAPE}_t = 200\\,|y_t - \\hat y_t| / (|y_t| + |\\hat y_t|)$',
     ['bounded between 0 and 200; meant to fix the asymmetry of the MAPE \\refMSAb'])))

D.frame('The sMAPE is neither symmetric nor stable', items(
    ('For $y = 100$: $\\hat y = 150$ gives sAPE @{s.over}, $\\hat y = 50$ gives @{s.under} \\refGL',
     ['an under-forecast by 50 costs more than an over-forecast by 50: the asymmetry is reversed, not removed',
      'symmetric only in ratios: $\\hat y = 200$ and $\\hat y = 50$ both give @{s.under}']),
    ('If $y_t = 0$, sAPE equals 200 for any $\\hat y_t \\ne 0$, the maximum',
     ['if $y_t$ and $\\hat y_t$ are both near 0, sAPE is unstable']),
    'Bound and asymmetry make the sMAPE a poor loss for training; it survives as a reporting convention of the competitions'))

chart('Absolute and symmetric percentage errors', 'aits_ch1_smape', 'AITS_ch1_error_measures', [
    'Actual value $y = 100$; error as a function of the forecast $\\hat y$'])

interp('the two curves', [
    'APE is linear and unbounded above; for $\\hat y \\to 0$ it tends to 100',
    'sAPE is concave in the forecast, steeper below the actual than above it, and never exceeds 200',
    'For $\\hat y = 300$ the APE is 200 while the sAPE is @{s.x3}: large over-forecasts are cheap under the sMAPE'])

D.frame('Scaled errors: MASE and RMSSE', items(
    ('MASE \\refHK: $q_t = e_t \\big/ \\big(\\tfrac{1}{n-m}\\sum_{i=m+1}^{n}|y_i - y_{i-m}|\\big)$',
     ['the denominator: the in-sample MAE of the seasonal naive forecast with period $m$ on the $n$ training observations',
      'defined unless the training data are constant; MASE $< 1$: better than the in-sample one-step seasonal naive']),
    ('RMSSE (M5) \\refMSAc: $\\sqrt{\\mathrm{mean}(e_t^2) / \\big(\\tfrac{1}{n-1}\\sum_{i=2}^{n}(y_i - y_{i-1})^2\\big)}$',
     ['squared errors: optimal for the mean; suited to intermittent sales with many zeros, where MAE favours forecasting zero']),
    ('Scale computed on the training window of each origin',
     ['a scale computed on the test data leaks the test variance into the metric']),
    'Scaled measures can be averaged across series; this is how the M4 (MASE) and M5 (RMSSE) competitions ranked methods'), 'small')

D.frame('Relative errors and their aggregation', items(
    ('Relative MAE of method A against benchmark B on series $i$: $\\mathrm{rel}_i = \\mathrm{MAE}_{A,i} / \\mathrm{MAE}_{B,i}$',
     ['scale-free and interpretable: $\\mathrm{rel}_i = 0.8$ means 20\\% less absolute error than the benchmark']),
    ('Arithmetic mean of ratios: biased against the method in the numerator \\refDF',
     ['by Jensen\'s inequality $\\mathrm{mean}(\\mathrm{rel}_i) \\cdot \\mathrm{mean}(1/\\mathrm{rel}_i) \\ge 1$: both A and B can look worse than the other']),
    ('Geometric mean: $\\exp\\big(\\mathrm{mean}\\ln \\mathrm{rel}_i\\big)$; symmetric, $\\mathrm{GM}(A/B) = 1/\\mathrm{GM}(B/A)$',
     ['the aggregation recommended by \\refDF\\ (the AvgRelMAE); the harness reports both']),
    'Relative errors of single observations ($e_t/e^*_t$) are unstable when $e^*_t$ is near 0; relative \\emph{measures} avoid this'), 'small')

D.frame('Rankings change with the measure: the experiment', items(
    ('FRED-MD \\refMN: US monthly macro panel, transformed to stationarity with the codes of the paper',
     ['@{m.n} series observed from 1960 to @{m.last} without gaps (@{m.codes})',
      'codes: 1 level, 2 first difference, 4 logarithm, 5 log difference, 6 second log difference, 7 change of the growth rate']),
    ('Four one-step forecasters on @{m.months} monthly origins, @{m.first} to @{m.last}, expanding window',
     ['historical mean; naive; AR(1) by least squares; the mean of the last 12 months']),
    ('Ten summaries of the same forecasts across series: scale-dependent, percentage, scaled and relative',
     ['MASE and RMSSE scaled by the in-sample naive ($m = 1$); relative MAE against the naive forecast'])))

chart('Rankings of four forecasters under ten summaries', 'aits_ch1_metric_ranks', 'AITS_ch1_error_measures', [
    'FRED-MD (@{m.n} series), one-step forecasts, @{m.first} to @{m.last}; rank 1 is the best; value in brackets'],
    h='0.6\\textheight')

interp('the rankings', [
    ('Mean MAPE is infinite for every method: @{m.nzero} target values are exactly zero (@{m.ninf} series)',
     ['median MAPE across series is @{m.naive.medmape}\\% for the naive forecast and ranks the historical mean first']),
    'Mean sMAPE ranks the naive forecast first (@{m.naive.smape}) and the AR(1) second (@{m.ar.smape})',
    'Mean RMSE across series is dominated by the series with the largest scale and ranks the naive forecast first',
    ('MASE, RMSSE and the geometric relative MAE agree: AR(1) first (MASE @{m.ar.mase}), the 12-month mean second, the naive third',
     ['the measure must be chosen before the results are seen: otherwise it is a free parameter of the claim'])])

chart('Arithmetic and geometric means of relative MAE', 'aits_ch1_relmae', 'AITS_ch1_error_measures', [
    'Relative MAE of AR(1) against the naive forecast on each of the @{m.n} FRED-MD series'])

interp('the aggregation', [
    ('Arithmetic means: AR(1)/naive @{m.am1}, naive/AR(1) @{m.am2}',
     ['the reciprocal of @{m.am2} is not @{m.am1}: the two arithmetic means do not describe the same comparison']),
    'Geometric mean: AR(1)/naive @{m.gm}, so naive/AR(1) = @{m.gm2} exactly',
    'AR(1) has the smaller MAE on @{m.share}\\% of the series; the direction of the conclusion is the same here, the size is not',
    'When methods are close, the arithmetic mean of ratios can reverse the sign of the comparison'])

D.frame('Which point forecast does the loss reward?', items(
    ('A scoring function $S(x, y)$ is \\textbf{consistent} for a functional $T$ if $\\mathbb{E}_F S(T(F), Y) \\le \\mathbb{E}_F S(x, Y)$ for all $x$ and $F$ \\refGn',
     ['$x$: the point forecast; $Y \\sim F$: the outcome; $T(F)$: e.g.\\ the mean, the median or a quantile of $F$']),
    ('Squared error is consistent for the mean, absolute error for the median, the pinball loss $\\rho_\\tau$ for the $\\tau$-quantile',
     ['MAPE is consistent for a ``median of order $-1$\'\' that lies below the median for positive data: it rewards low forecasts']),
    ('Recommendation of \\refGn: specify the scoring function ex ante, or ask for a specific functional and score it consistently',
     ['a median forecast evaluated by RMSE, or a mean forecast by MAE, is judged against a target it does not aim at'])), 'small')

chart('Three corrections of the seasonal naive forecast under three losses', 'aits_ch1_elicit', 'AITS_ch1_error_measures', [
    'Romanian load, @{e.n} day-ahead hours; the seasonal naive (168) corrected by the mean, the median or the 0.9-quantile of its errors at the same hour of the week over the previous 8 weeks'])

interp('the corrections', [
    ('Pinball loss at $\\tau = 0.9$: the 0.9-quantile correction is best; the mean and the median corrections lose @{e.pin.mean}\\% and @{e.pin.med}\\%',
     ['under squared loss the same quantile forecast loses @{e.sq.q9}\\%, under absolute loss @{e.abs.q9}\\%']),
    ('The mean and median corrections are almost tied: the errors are nearly symmetric (skewness @{e.skew})',
     ['under absolute loss the median correction loses @{e.abs.med}\\% to the mean correction: with eight past errors the median is noisier']),
    'The ranking of forecasts depends on the loss: report the loss with the claim'])

qa(['Two papers compare the same two methods on the M4 data. One reports sMAPE, the other MASE, and they reach opposite rankings. Which one is right?'],
   ['Neither is ``right\'\' by itself: they answer different questions; the sMAPE ranking is also distorted by its bound and asymmetry',
    'The question is which loss reflects the decision; for a point forecast of the mean, a squared-error-based scaled measure (RMSSE)',
    'A ranking that flips with the measure is weak evidence: report several measures and the statistical comparison (Chapter 13)'])

D.recap('error measures', [
    'Scale-dependent, percentage, relative and scaled measures each have a failure mode \\refHK',
    'MAPE explodes near zero and rewards low forecasts; sMAPE is bounded and asymmetric in the other direction',
    'Aggregate relative errors with the geometric mean \\refDF; compute scales on training data only',
    'The loss elicits a functional \\refGn: fix it before the evaluation'])

# =============================================================================
# 4. VALIDATION FOR DEPENDENT DATA
# =============================================================================
D.section('Validation for dependent data')

D.frame('Holdout and rolling origin', items(
    ('\\textbf{Holdout}: one origin, one test block; the estimate depends on which block was held out \\refTash',
     ['a single split also invites repeated peeking: the test block becomes a validation block',
      'an empirical comparison of performance-estimation methods on real series: \\refCTM']),
    ('\\textbf{Rolling origin}: origins $t_1 < t_2 < \\dots$ fixed in advance; at each, train on data up to $t_j$ and forecast $h = 1, \\dots, H$',
     ['many test errors per horizon; the average is far less sensitive to one unusual period',
      'TSA, Chapter 4 called it time-series cross-validation; \\refTash\\ surveys the variants']),
    ('Choices to fix in advance: first origin, step between origins, horizons',
     ['\\textbf{expanding} window (all past data) or \\textbf{sliding} window (last $n$ observations: robust to structural change, higher variance)',
      '\\textbf{refit frequency}: re-estimate at every origin or every $k$ origins (cheaper; the model is updated with new data in between)'])), 'small')

chart('Single holdouts against the rolling origin', 'aits_ch1_holdout', 'AITS_ch1_validation', [
    'Ratio of the MAE of the seasonal naive with lag 168 to that with lag 24 on @{ho.n} consecutive 4-week holdout blocks'])

interp('the holdout blocks', [
    ('Lag 168 wins on @{ho.share}\\% of the blocks; the ratio ranges from @{ho.min} (block starting @{ho.minb}) to @{ho.max} (block starting @{ho.maxb})',
     ['the block of January 2025 contains the New Year holidays: a holdout placed there reverses the ranking']),
    'Rolling origin over the whole period: ratio @{ho.full}',
    'A single holdout is one draw from this distribution: a paper with one split reports one bar, not the line'])

D.frame('When is $K$-fold CV valid for time series?', items(
    ('The worry: in random $K$-fold CV, training rows lie on both sides of each test row, and errors are dependent \\refBB',
     ['remedies: $h$-block CV, which removes $h$ observations on each side of the test point \\refBCN; $hv$-block CV \\refRac']),
    ('\\refBHK, Section 3: a purely autoregressive model $y_t = g(\\mathbf{x}_t, \\theta) + \\varepsilon_t$, $\\mathbf{x}_t = (y_{t-1}, \\dots, y_{t-p})$',
     ['the series is embedded into rows $[\\mathbf{x}_t\', y_t]$ and $K$-fold CV leaves out whole rows',
      'Theorem 1: if the errors are a martingale difference sequence (uncorrelated), the CV estimate converges to the true prediction error']),
    ('Condition in practice: the model must not underfit; residual autocorrelation (Ljung--Box test on the CV residuals) signals failure',
     ['an overfitted, flexible model has uncorrelated errors: CV detects overfitting, which is what it is used for'])), 'small')

D.frame('Case study: Bergmeir, Hyndman and Koo (2018), Section 4', items(
    ('Design of the paper (Sections 4.1--4.5)',
     ['series of length 200: the first 70\\% (140 values) are the in-set, the last 60 values the out-set',
      'procedures on the in-set: 5-fold CV, LOOCV, nonDepCV (5-fold CV removing training rows within lag $p = 5$ of a test row), OOS (the last 20\\% of the in-set)',
      'models: linear AR(1)--AR(5); an MLP with up to 5 lags, 5 hidden units, weight decay 0.00316 (R package nnet)',
      'DGPs, 1000 trials each: stationary AR(3) and invertible MA(1) with random coefficients; a seasonal AR(12) fitted to US accidental deaths 1973--1978',
      'all series shifted to be positive (minus the minimum, plus one); one-step forecasts']),
    ('Criterion: the error of the error estimate, $\\widehat{PE} - PE$, with $PE$ the RMSE of the in-set model on the out-set',
     ['MAPAE: mean absolute $|\\widehat{PE} - PE|$ over trials (precision); MPAE: mean $\\widehat{PE} - PE$ (bias)'])), 'footnotesize')

D.frame('Our replication', items(
    ('Same design: lengths, splits, procedures, AR(1)--AR(5) by least squares, MAPAE and MPAE of the RMSE',
     ['@{bh.reps} trials per DGP for the linear models, as in the paper; @{bh.mlp} trials for the MLP']),
    ('Random coefficients: the paper refers to the stochastic design of \\refBCB',
     ['here: real roots of the AR(3) and MA(1) polynomials with modulus uniform on [1.1, 5] and random sign, Gaussian noise with unit variance']),
    ('Seasonal AR(12): least squares on the 72 monthly values of US accidental deaths, Gaussian noise with the residual standard deviation (@{bh.sd} deaths)',
     ['MLP: scikit-learn, 5 logistic hidden units, L2 penalty 0.00316, L-BFGS; LOOCV omitted for the MLP']),
    'LOOCV for the linear models in closed form: residual divided by one minus the leverage'), 'small')

chart('Precision of the error estimates: replication and paper', 'aits_ch1_bhk', 'AITS_ch1_bhk_replication', [
    'MAPAE of the RMSE estimate; solid: our replication, dashed: \\refBHK, Table 1 (linear AR models, series length 200)'],
    h='0.6\\textheight')

D.frame('Replicated Table 1 (RMSE, MAPAE and MPAE)', table(
    'llrrrr', '\\textbf{DGP} & \\textbf{Procedure} & \\textbf{MAPAE, ours} & \\textbf{MAPAE, paper} & \\textbf{MPAE, ours} & \\textbf{MPAE, paper}',
    ['AR(3) & 5-fold CV & @{bh.ar3.5foldcv.3} & @{bp.ar3.5foldcv.3} & @{bh.ar3.5foldcv.3.b} & @{bp.ar3.5foldcv.3.b}',
     'AR(3) & LOOCV & @{bh.ar3.loocv.3} & @{bp.ar3.loocv.3} & @{bh.ar3.loocv.3.b} & @{bp.ar3.loocv.3.b}',
     'AR(3) & nonDepCV & @{bh.ar3.nondepcv.3} & @{bp.ar3.nondepcv.3} & @{bh.ar3.nondepcv.3.b} & @{bp.ar3.nondepcv.3.b}',
     'AR(3) & OOS & @{bh.ar3.oos.3} & @{bp.ar3.oos.3} & @{bh.ar3.oos.3.b} & @{bp.ar3.oos.3.b}',
     '\\midrule MA(1) & 5-fold CV & @{bh.ma1.5foldcv.3} & @{bp.ma1.5foldcv.3} & @{bh.ma1.5foldcv.3.b} & @{bp.ma1.5foldcv.3.b}',
     'MA(1) & OOS & @{bh.ma1.oos.3} & @{bp.ma1.oos.3} & @{bh.ma1.oos.3.b} & @{bp.ma1.oos.3.b}',
     '\\midrule AR(12) & 5-fold CV & @{bh.ar12.5foldcv.3} & @{bp.ar12.5foldcv.3} & @{bh.ar12.5foldcv.3.b} & @{bp.ar12.5foldcv.3.b}',
     'AR(12) & OOS & @{bh.ar12.oos.3} & @{bp.ar12.oos.3} & @{bh.ar12.oos.3.b} & @{bp.ar12.oos.3.b}'],
    size='scriptsize') + items(
    'Fitted model: AR(3) in every row; @{bh.reps} trials per DGP, as in the paper',
    'Paper, Section 7: CV is preferable to OOS when the models fit the data well; only underfitting models with correlated errors make CV biased'), 'footnotesize')

interp('the replication', [
    ('AR(3) and MA(1): 5-fold CV and LOOCV are more precise than OOS (MAPAE @{bh.ar3.5foldcv.3} against @{bh.ar3.oos.3} for the AR(3) DGP); their bias is small',
     ['nonDepCV is the least precise: removing rows within lag 5 of a test row leaves few training rows (MAPAE @{bh.ar3.nondepcv.5} for AR(5))']),
    ('Seasonal AR(12) with models of order at most 5 (underfitting): the advantage of CV almost vanishes (@{bh.ar12.5foldcv.3} against @{bh.ar12.oos.3}), as in the paper',
     ['bias: @{bh.ar12.5foldcv.3.b} for CV, @{bh.ar12.oos.3.b} for OOS; the larger negative bias of CV in the paper (@{bp.ar12.5foldcv.3.b} against @{bp.ar12.oos.3.b}) is not reproduced: its seasonal DGP is not fully specified']),
    ('MLP, AR(3) DGP with 3 lags: MAPAE @{bhm.ar3.5foldcv.3} for 5-fold CV and @{bhm.ar3.oos.3} for OOS',
     ['CV is again more precise; its bias is @{bhm.ar3.5foldcv.3.b} against @{bhm.ar3.oos.3.b} for OOS'])], size='footnotesize')

D.frame('Overlapping targets: purging and embargo', items(
    ('A direct $h$-step model with an $h$-period target, e.g.\\ the mean load of the next $h$ days: neighbouring rows share $h - 1$ target days',
     ['the errors are MA($h - 1$): the condition of \\refBHK\\ fails by construction',
      'in random $K$-fold CV a test row has training neighbours with almost the same target and inputs']),
    ('\\textbf{Purging} \\refLdP, Chapter 7: remove from the training set every row whose target period overlaps a test row\'s target period',
     ['\\textbf{embargo}: also remove the rows right after each test block (their inputs contain test-period information)']),
    ('Here: a gap $g$ removes training rows within $g$ days of any test row, on both sides',
     ['$g \\ge h$ removes the target overlap; inputs built from moving averages may need a larger gap'])))

chart('Cross-validation of a 7-day-ahead model with overlapping targets', 'aits_ch1_purge', 'AITS_ch1_validation', [
    'Daily mean load, development sample @{pu.first} to @{pu.last} (@{pu.nin} rows); target: mean load of the next 7 days; random forest on 7- and 28-day moving averages and the last day'],
    h='0.5\\textheight')

interp('purging and embargo', [
    ('Shuffled 5-fold CV without a gap: MAE @{pu.s0} MW, @{pu.r0}\\% below the rolling-origin error on the last in-set year (@{pu.roll} MW)',
     ['a 1-day gap raises it to @{pu.s1} MW, a 3-day gap to @{pu.s3} MW']),
    ('Purging a shuffled CV removes almost all training rows: @{pu.n0} rows per fold remain without a gap, @{pu.n3} with 3 days, @{pu.n7} with 7',
     ['the same failure as nonDepCV in the replication']),
    'Blocked 5-fold CV with a 7-day purge and embargo: @{pu.b7} MW, with @{pu.nb7} training rows per fold',
    'The model fitted on the whole development sample has MAE @{pu.oos} MW in 2025--2026: the remaining gap is change over time, which no CV removes'])

qa(['Is it legitimate to tune the hyper-parameters of a random forest for the load by random 5-fold CV?'],
   ['For one-step targets and a model whose errors are uncorrelated, yes (\\refBHK); check the CV residuals with a Ljung--Box test',
    'For multi-day targets or inputs built from overlapping windows, no: use blocked folds with purging and embargo of at least $h$',
    'In both cases the final claim needs a rolling-origin test on later data that played no role in the tuning'])

D.recap('validation for dependent data', [
    'One holdout is one draw; rolling origin with origins fixed in advance averages over many',
    '$K$-fold CV is valid for autoregressions with uncorrelated errors \\refBHK; our replication reproduces the ordering of their Table 1',
    'Overlapping targets break the condition: purge and embargo by at least the horizon \\refLdP',
    'No resampling scheme removes the effect of structural change: keep a final test period'])

# =============================================================================
# 5. LEAKAGE
# =============================================================================
D.section('Leakage')

D.frame('What leakage is', items(
    ('\\refKRPS: leakage is the introduction of information about the target that would not be legitimately available at prediction time',
     ['two sources: leaking \\emph{features} (inputs that encode the target) and leaking \\emph{training examples} (test rows in training)']),
    ('\\refKN: a survey of leakage across 294 papers in 17 scientific fields, and a taxonomy of eight types',
     ['no clean train--test split; pre-processing on the full data; feature selection on the full data; duplicates',
      'illegitimate features; temporal leakage; non-independence between train and test; sampling bias in the test set']),
    'In forecasting every one of these has a temporal form: information from after the origin enters the model, the features or the choices'), 'small')

D.frame('Leakage in time-series pipelines', items(
    ('\\textbf{Full-sample pre-processing}: scaling, detrending, seasonal decomposition, imputation or outlier cleaning fitted on all data',
     ['an STL decomposition or a centred filter uses observations after $t$ at every $t$']),
    ('\\textbf{Centred rolling features} (\\texttt{rolling(w, center=True)}) and target-derived features (the daily mean of the forecast day)',
     ['\\textbf{model selection on the test set}: choosing the model, the lags or the stopping epoch by test error']),
    ('\\textbf{Revised data}: training and evaluating on the latest vintage instead of the data available at each origin \\refCS',
     ['\\textbf{global models}: training rows from other series after the cut-off date']),
    ('\\textbf{Pretraining overlap} of foundation models: the benchmark series may be in the pretraining corpus',
     ['GIFT-Eval publishes a pretraining set without its test series \\refGIFT; contamination checks: Chapters 10 and 13'])), 'small')

D.frame('Find the leak (a): day-ahead ridge regression for the load', items(
    ('Clean pipeline: ridge regression for each target hour, inputs known at 23:00 of the previous day',
     ['the load 24, 48 and 168 hours earlier, the last observed load, hour and weekday dummies, holiday flag',
      'standardisation and fit on a sliding window of 364 days, refit every 28 days; forecasts from @{b.first}']),
    ('Leaky variants',
     ['\\textbf{full-sample scaling}: means and standard deviations of all data, test period included',
      '\\textbf{centred 24-hour mean}: \\texttt{rolling(24, center=True)} of the load at the target hour',
      '\\textbf{centred 3-hour mean}: the same with a 3-hour window, a common ``smoothing\'\' feature']),
    'Which variant produces the most spectacular result, and is it a better model?'))

chart('Clean and leaky day-ahead pipelines', 'aits_ch1_leak_load', 'AITS_ch1_leakage', [
    'MAE over @{ll.n} target hours from @{b.first} to @{b.last}; the same ridge model and refit scheme in every variant'])

interp('the load pipelines', [
    ('The clean pipeline beats the seasonal naive by @{ll.gclean}\\% (@{ll.clean} against @{ll.sn} MW): a real gain',
     ['full-sample scaling changes the MAE by @{ll.gscale}\\% here: a linear model with stable inputs barely notices; still invalid, and harmful with drifting inputs or non-linear models']),
    ('A centred 24-hour mean ``improves\'\' the MAE to @{ll.c24} MW; a centred 3-hour mean to @{ll.c3} MW (@{ll.gc3}\\% below the seasonal naive)',
     ['the 3-hour window contains the target itself: the model reads the answer']),
    'Audit rule: list, for every input, the last time stamp it uses; any time stamp after the origin is a leak'])

D.frame('Find the leak (b): diffusion indexes', items(
    ('\\refSW: forecast $y^h_{t+h} = (1200/h)\\ln(\\mathrm{IP}_{t+h}/\\mathrm{IP}_t)$ by a direct regression on $k$ principal-component factors of a large panel and lags of IP growth',
     ['IP: US industrial production index; the benchmark is the same regression without factors (AR)']),
    ('Here: FRED-MD, the @{lf.n} transformed series without gaps from 1960; $k = 3$ factors, 3 lags of monthly IP growth; expanding window',
     ['targets from @{lf.first} to @{lf.last}, $h = 1, 6, 12$ months']),
    ('Clean: at each origin, standardise and extract the factors from data up to the origin only',
     ['leaky: standardise and extract the factors once, from the full sample up to 2026; their loadings use the future'])))

chart('Diffusion-index forecasts of industrial production', 'aits_ch1_leak_fredmd', 'AITS_ch1_leakage', [
    'MSE of the factor model relative to the AR benchmark; @{lf.nobs} targets, @{lf.first} to @{lf.last}'])

interp('the diffusion indexes', [
    ('Recursive factors: relative MSE @{lf.1.0}, @{lf.6.0} and @{lf.12.0} at $h = 1, 6, 12$; full-sample factors: @{lf.1.1}, @{lf.6.1}, @{lf.12.1}',
     ['up to 2019: @{lf.1.0.pre}, @{lf.6.0.pre}, @{lf.12.0.pre} (recursive) and @{lf.1.1.pre}, @{lf.6.1.pre}, @{lf.12.1.pre} (full sample)']),
    ('Here the factors at best tie with the AR benchmark ($h = 1$ up to 2019) and are worse at longer horizons and once the pandemic months enter',
     ['the 1970--1998 gains reported by \\refSW\\ are not a property of the method on every sample']),
    'The leak changes the numbers by a few per cent, in both directions: leakage is a bias of unknown sign, not always a flattering one'])

D.frame('Revised data and real-time data', items(
    ('Macro series are revised: the value of March 2021 published in April 2021 is not the value in today\'s database \\refCS',
     ['a pseudo-out-of-sample study on the latest vintage uses revisions the forecaster could not see']),
    ('Experiment: AR(3) for monthly IP growth (annualised), forecast of the first unpublished month',
     ['real time: the model is fitted on the vintage published on each date (ALFRED); pseudo: on today\'s data cut at the same month',
      '@{rt.n} quarterly vintage dates, @{rt.first} to @{rt.last}; the outcome is the latest value'])))

chart('Real-time and pseudo-out-of-sample errors', 'aits_ch1_realtime', 'AITS_ch1_leakage', [
    'Errors of the same AR(3) forecast fitted on the real-time vintage and on the latest data'])

interp('the real-time exercise', [
    ('RMSE @{rt.rt} (real time) and @{rt.ps} (latest data) percentage points: the 2020 shock dominates both',
     ['vintages before 2020: @{rt.rtp} against @{rt.psp}, the real-time error is @{rt.diffp}\\% larger']),
    ('The last published monthly growth is revised by @{rt.mad} points on average (largest: @{rt.max}, for @{rt.maxm}); the standard deviation of growth is @{rt.sd}',
     ['the two forecasts differ by @{rt.fd} points on average: revisions change the inputs more than the accuracy here']),
    'The honest comparison for macro forecasts uses the vintage available at each origin'])

D.recap('leakage', [
    'Leakage: information not available at prediction time in features, training rows or choices \\refKRPS, \\refKN',
    'Time-series forms: full-sample pre-processing, centred windows, target-derived features, test-set selection, revised data, pretraining overlap',
    'A centred 3-hour mean turns a @{ll.gclean}\\% gain into a @{ll.gc3}\\% one; full-sample PCA changes the DI result by a few per cent in either direction',
    'Audit the time stamps of every input and of every decision'])

# =============================================================================
# 6. THE AITS BACKTEST PROTOCOL
# =============================================================================
D.section('The AITS backtest protocol')

D.frame('The protocol used all semester', items(
    ('\\textbf{Pre-registered} before any model is fitted: target, frequency, information set, horizons $1, \\dots, H$, forecast origins, test period',
     ['baselines (at least naive and seasonal naive with every relevant period), error measures, aggregation across series']),
    ('\\textbf{Training data only}: features, scaling, imputation, hyper-parameters, model choice; the scale of MASE and RMSSE',
     ['window (expanding or sliding), refit frequency, gap (publication lag, purge and embargo of overlapping targets)']),
    ('\\textbf{Reported}: per-horizon tables, the average over origins, relative errors against the baselines (geometric means)',
     ['the number of models tried; a statistical comparison (DM, MCS: Chapter 13)']),
    'Foundation models: a pretraining-overlap check before any zero-shot comparison (Chapters 10 and 13)'))

D.frame('The harness \\texttt{aits\\_backtest.py}', items(
    ('\\texttt{origins(n, first, step, H)}: origins fixed in advance',
     ['\\texttt{backtest(y, models, origins, H, window=\'expanding\'|\'sliding\', size, refit\\_every, gap, m)}',
      'a model: any object with \\texttt{fit(y\\_train)} and \\texttt{predict(history, H)}; baselines \\texttt{Mean}, \\texttt{Naive}, \\texttt{SeasonalNaive(m)}, \\texttt{Drift}']),
    ('Output: one row per (model, origin, $h$) with the target, the forecast and the training-window scales',
     ['\\texttt{summary(res, [\'MAE\', \'RMSE\', \'MAPE\', \'sMAPE\', \'MASE\', \'RMSSE\'])}, \\texttt{per\\_horizon(res, \'MAE\')}',
      '\\texttt{relative(res, \'MAE\', ref=\'Naive\')}: geometric and arithmetic means of the ratios']),
    'Built-in checks: seasonal naive values, metrics by hand, sMAPE bound and asymmetry, symmetry of the geometric mean, window sizes, gap and refit schedule'), 'small')

D.frame('Checklist: common pitfalls in forecast evaluation', items(
    ('From \\refHAB',
     ['benchmarks missing or too weak; the naive forecast not reported',
      'error measures that are undefined or unstable for the data (percentage errors near zero), or summaries that mix scales',
      'data leakage through pre-processing, features or overlapping train and test windows',
      'non-stationary test periods summarised by one number; one test split',
      'conclusions from many comparisons without a statistical test']),
    'Each item maps to one line of the protocol of this section'), 'small')

D.recap('the backtest protocol', [
    'Fix the task, origins, horizons, baselines and measures first; make every other choice on training data',
    'The harness implements rolling origin, windows, refit frequency, gaps, baselines and scale-free measures',
    'The checklist of \\refHAB\\ is the review form for every forecast claim in this course'])

# =============================================================================
# 7. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

D.frame('The open question of the chapter', items(
    ('How optimistic are the published accuracy gains of machine-learning forecasters once the evaluation is made leakage-free?',
     ['leakage audits outside forecasting found flawed results in hundreds of papers \\refKN',
      'in forecasting the forms are temporal and often invisible in the paper: centred features, full-sample scaling, test-set tuning']),
    'An answer needs re-running published pipelines under the protocol of Section 6: work that an AI assistant can speed up, and the human must check'))

D.frame('What AI can contribute: the discovery loop', items(
    ('\\textbf{Literature}: ``List papers that forecast hourly electricity load with ML and report MAPE below 2\\%; give DOIs.\'\'',
     ['every DOI is checked on Crossref (title, authors, year); invented references are common']),
    ('\\textbf{Hypothesis and code}: ``Here is the paper\'s feature list; mark every feature that uses data after the forecast origin.\'\'',
     ['``Write a scikit-learn pipeline that reproduces the paper\'s split and a second one under rolling origin.\'\'']),
    ('\\textbf{Robustness and critique}: ``Which choices in this pipeline were made on the test data?\'\'',
     ['``Rewrite the evaluation with the seasonal naive (168) as benchmark and MASE.\'\'']),
    '\\textbf{Report}: the assistant drafts; the claims, numbers and references are verified line by line'), 'small')

D.frame('What the human checks', items(
    ('Time stamps: for each input, the last observation it uses, against the origin',
     ['\\texttt{center=True}, \\texttt{fit\\_transform} on the full frame, \\texttt{shuffle=True} in a time-series split, \\texttt{bfill} imputation']),
    ('Numbers: every reported number reproduced by code, not by the assistant\'s text',
     ['an assistant may report a metric it did not compute']),
    ('Design: origins, horizons and baselines fixed before the results; the number of variants tried',
     ['the assistant will happily try 50 variants and report the best one: that is selection on the test set'])))

D.frame('Mini-case: auditing an assistant-written pipeline', items(
    ('Task given to an assistant: ``Build a strong day-ahead model for the Romanian load.\'\'',
     ['suppose the returned pipeline adds a smoothed load feature with a centred window and scales all data at once (a constructed example, not a recorded answer)']),
    ('Audit on our data (Section 5)',
     ['centred 3-hour mean: MAE @{ll.c3} MW against @{ll.clean} MW for the clean pipeline, @{ll.sn} MW for the seasonal naive',
      'full-sample scaling: a change of @{ll.gscale}\\%, invisible in the metric and still a leak']),
    ('Same check for the validation scheme: shuffled 5-fold CV of the 7-day model reports @{pu.s0} MW; blocked CV with a 7-day purge and embargo @{pu.b7} MW',
     ['the assistant\'s code runs and its numbers are reproducible: both are wrong for the same reason, information from after the origin'])), 'small')

D.frame('Project idea', items(
    ('Replicate a published ML load- or price-forecasting study and re-evaluate it under the AITS protocol',
     ['reconstruct the paper\'s pipeline, list every input\'s time stamp, re-run with rolling origins and seasonal naive baselines',
      'report the accuracy gain before and after removing each leak, per horizon, with MASE and relative MAE (geometric mean)']),
    ('Doctoral extension: a leakage detector',
     ['a test that compares the model\'s error on shuffled and on blocked purged folds, calibrated by simulation as in \\refBHK']),
    'Data: Romanian load and prices (Energy-Charts), FRED-MD with ALFRED vintages for macro targets'))

# =============================================================================
# CLOSING
# =============================================================================
D.frame('Key takeaways', items(
    'A forecasting claim needs a task, a baseline, a loss and a validation design fixed before the model is fitted',
    'The seasonal naive with the right period is a strong null hypothesis: on the Romanian load it has MASE @{b.sn168.mase}',
    'Percentage measures fail near zero, sMAPE is bounded and asymmetric; use scaled measures and geometric means of relative errors',
    '$K$-fold CV is valid for well-specified autoregressions; overlapping targets need purging and embargo',
    'Leakage is a bias of unknown sign: a centred feature produced a @{ll.gc3}\\% ``gain\'\'; audit every time stamp'))

D.references(bib())
D.write(V)
