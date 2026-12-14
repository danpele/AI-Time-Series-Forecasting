"""Build the interactive page of Chapter 1 (forecasting workflow, baselines and validation): interactive/ch1.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch1.js, data in interactive/ch1_data.js (Quantlets/Ch_01/export_interactive.py),
readout texts and predictions in interactive/ch1_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_01/export_interactive.py && python3 latex/build_interactive_ch1.py && python3 latex/build_web_lecture.py 1

Charts without a block: none of the 16 data charts is skipped. The function plots of the losses and of the normal and
Laplace laws of errors (no data), the TikZ diagrams (roadmap, multi-step strategies, training windows, purging and
embargo) and the photographs have no block.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 1
TEX = 'EN/Courses/chapter1_forecasting_workflow_baselines_validation'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_01'

# (anchor, chart file, section key), in the order of the slides
BLOCKS = [('load', 'aits_ch1_load_overview', 'task'), ('week', 'aits_ch1_load_week', 'task'), ('acf', 'aits_ch1_load_acf', 'task'),
          ('rec-direct', 'aits_ch1_rec_direct', 'task'),
          ('base-hour', 'aits_ch1_baselines_hour', 'base'), ('base-dow', 'aits_ch1_baselines_dow', 'base'),
          ('daily', 'aits_ch1_daily_baselines', 'base'),
          ('ranks', 'aits_ch1_metric_ranks', 'err'), ('smape', 'aits_ch1_smape', 'err'), ('relmae', 'aits_ch1_relmae', 'err'),
          ('elicit', 'aits_ch1_elicit', 'err'),
          ('holdout', 'aits_ch1_holdout', 'val'), ('bhk', 'aits_ch1_bhk', 'val'), ('purge', 'aits_ch1_purge', 'val'),
          ('leak-load', 'aits_ch1_leak_load', 'leak'), ('realtime', 'aits_ch1_realtime', 'leak'),
          ('leak-xl', 'aits_ch1_leak_xl', 'leak'),
          ('fm-dayahead', 'aits_ch1_fm_dayahead', 'proto')]

PFX = {'load': 'ov', 'week': 'wk', 'acf': 'ac', 'rec-direct': 'rd', 'base-hour': 'bh', 'base-dow': 'bd', 'daily': 'dl', 'ranks': 'rk', 'smape': 'sm',
       'relmae': 'rm', 'elicit': 'el', 'holdout': 'ho', 'bhk': 'bk', 'purge': 'pg', 'leak-load': 'll', 'realtime': 'rt', 'leak-xl': 'xl', 'fm-dayahead': 'fm'}

SECTIONS = dict(task='The forecasting task', base='Baselines as the null hypothesis', err='Definitions and pathologies of error measures',
                val='Validation for dependent data', leak='Leakage', proto='The AITS backtest protocol')

L = dict(h1='Chapter 1 · Forecasting workflow, baselines and validation',
         note='The slide of the lecture is on the left, the same figure on the right, computed in the browser from the same data '
              'and the same forecasts. The ▶ button moves one parameter of the figure step by step: the profile year, the '
              'lag of the autocorrelation, the forecast day, the window of a baseline, the seasonal lag, the summary used for ranking, the forecast, the '
              'compared method, the quantile level, the length of a holdout block, the order of the fitted model, the purge '
              'gap, the width of a centred window, the last vintage of the evaluation, the exposure of a day in a batched call or the first target day of a comparison.',
         src='Data: Romanian hourly electricity load, Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data, 1 January 2023 '
             'to 12 November 2026; FRED-MD, vintage of October 2026 (McCracken and Ng 2016); US industrial production, ALFRED '
             'and FRED (St. Louis Fed). The estimated models (recursive, direct and MIMO autoregressions, calendar regression, ridge '
             'pipelines, real-time AR(3)), the Monte Carlo study, the random forests and the zero-shot forecasts of the foundation models '
             'come from the code of the chapter; the day-ahead forecast of the system operator is the one published by ENTSO-E; baselines, error measures and their aggregates are computed in the browser.')


def widgets():
    return {
     'load': (select('ov-y', 'Profile and range of', [('0', 'All years')] + [(str(y), str(y)) for y in range(2023, 2027)], '0')
              + play('ov'), charts('ov-a', 'ov-b')),
     'week': (select('wk-y', 'Weeks of', [('0', 'All years')] + [(str(y), str(y)) for y in range(2023, 2027)], '0')
              + play('wk'), charts('wk-c')),
     'acf': (slider('ac-k', 'Lag k', 1, 504, 1, 168)
             + select('ac-s', 'Right panel', [('1', 'Weekly difference'), ('2', 'Daily difference')], '1')
             + play('ac'), charts('ac-a', 'ac-b')),
     'rec-direct': (slider('rd-o', 'Forecast day (issued at 12:00 of the day before)', 0, 680, 1, 63) + play('rd'), charts('rd-a', 'rd-b')),
     'base-hour': (slider('bh-n', 'Window of the mean and drift baselines (days)', 1, 56, 1, 28) + play('bh'), charts('bh-c')),
     'base-dow': (slider('bd-k', 'Lag of the second seasonal naive forecast', 1, 14, 1, 7) + play('bd'), charts('bd-c')),
     'daily': (slider('dl-w', 'Window of the rolling mean (days)', 1, 28, 1, 7) + play('dl'), charts('dl-c')),
     'ranks': (slider('rk-s', 'Summary', 0, 6, 1, 0) + play('rk'), charts('rk-c')),
     'smape': (slider('sm-f', 'Forecast f', 0, 400, 5, 150) + play('sm'), charts('sm-c')),
     'relmae': (select('rm-a', 'Method compared with the naive forecast',
                       [('0', 'AR(1)'), ('1', 'Mean of the last 12 months'), ('2', 'Historical mean')], '0') + play('rm'), charts('rm-c')),
     'elicit': (slider('el-t', 'Quantile level τ of the third correction and of the pinball loss', 0.05, 0.95, 0.05, 0.9) + play('el'), charts('el-c')),
     'holdout': (slider('ho-w', 'Length of each holdout block (weeks)', 1, 13, 1, 4) + play('ho'), charts('ho-c')),
     'bhk': (slider('bk-p', 'Order of the fitted AR model', 1, 5, 1, 3)
             + select('bk-c', 'Criterion', [('0', 'MAPAE (precision)'), ('1', 'MPAE (bias)')], '0') + play('bk'), charts('bk-g')),
     'purge': (slider('pg-g', 'Purge and embargo gap', 0, 9, 1, 0) + play('pg'), charts('pg-a', 'pg-b')),
     'leak-load': (slider('ll-w', 'Width w of the centred moving average', 1, 24, 1, 3) + play('ll'), charts('ll-c')),
     'realtime': (slider('rt-e', 'Last vintage date included in the RMSE', 0, 83, 1, 83) + play('rt'), charts('rt-c')),
     'leak-xl': (select('xl-m', 'Market', [('2', 'France and Belgium'), ('0', 'France'), ('1', 'Belgium')], '2')
                 + slider('xl-l', 'Minimum number of later days whose history holds the prices of the day', 0, 7, 1, 0)
                 + play('xl'), charts('xl-c')),
     'fm-dayahead': (slider('fm-s', 'First target day of the evaluation', 0, 653, 1, 0) + play('fm'), charts('fm-c')),
    }


QA = {
 'load': ('Which year of the sample has the highest mean load?',
          '2024, with 6.18 GW; 2023 has 6.09 GW, 2025 6.11 GW and 2026, up to 12 November, 5.82 GW. The level does not move in '
          'one direction: a training window of several years mixes levels that differ by up to 0.36 GW in the annual mean.'),
 'week': ('▶ restricts the average week to one year at a time. Does the weekly minimum fall on Sunday around noon in every year?',
          'No. In 2024, 2025 and 2026 the minimum of the average week is on Sunday at 12:00 or 13:00, but in 2023 it is on Monday '
          'at 03:00 (4.76 GW), in the night after Sunday. The weekly maximum is on Wednesday at 20:00 in every year except 2026, '
          'when it moves to Tuesday at 20:00. The shape of the week is stable; the hours of its extremes are not.'),
 'acf': ('Is the autocorrelation of the hourly load at lag 168 (one week) larger or smaller than at lag 24 (one day)?',
         'Larger: 0.85 at lag 168 against 0.82 at lag 24 (and 0.96 at lag 1). The value one week earlier shares the hour and the '
         'type of day with the target; the value one day earlier shares only the hour, and on Mondays and Saturdays it comes from '
         'a different type of day. The autocorrelation of a seasonal series does not decay monotonically with the lag.'),
 'rec-direct': ('At how many of the 24 hours of the forecast day is the direct autoregression more accurate than the recursive one?',
                'At 22 of 24. The direct models have MAE 340 MW against 402 MW for the recursive model; at midnight, 13 hours '
                'ahead, the MAE is 107 against 187 MW and at 23:00, 36 hours ahead, 222 against 277 MW, where the recursive forecast is worse than the seasonal naive '
                '(253 MW). The one-step linear model is misspecified for hour-specific dynamics, so iterating it from the issue '
                'time accumulates bias; the efficiency argument for the recursive forecast holds only for a correct one-step model.'),
 'base-hour': ('▶ moves the window of the mean baseline from 1 to 56 days. What is the smallest MAE the mean baseline reaches?',
               'About 731 MW, with a 7-day window (766 MW with the 28 days of the slide). No window brings it near the seasonal '
               'naive with lag 168 (414 MW): a level, however it is averaged, cannot reproduce the daily profile. The drift '
               'baseline falls from 1297 MW with a 1-day window to 930 MW with 56 days, because a short window estimates its '
               'slope from a part of the daily cycle.'),
 'base-dow': ('▶ moves the period of the second seasonal naive forecast from 24 to 336 hours. Which period gives the smallest '
              'MAE over all forecast days?',
              '168 hours (MAE 414 MW). A period of 24 hours gives 537 MW and 336 hours, also the same weekday, 498 MW: an older '
              'copy of the same weekday carries two weeks of level change. Periods that are not multiples of 168 copy another '
              'type of day and are worse than both (561 to 749 MW).'),
 'daily': ('▶ moves the window of the rolling mean of daily load from 1 to 28 days. Which window gives the smallest MAE?',
           'Seven days (10.63 GWh); six days give 10.66 and 28 days 11.78 GWh. A window of one full week contains every weekday '
           'once and averages the weekly cycle out; it still cannot put the cycle back into the forecast, which is why the '
           'seasonal naive (8.57 GWh) and the calendar regression (8.55 GWh) remain better.'),
 'ranks': ('Under which summary is AR(1) not ranked first among the four one-step forecasters?',
           'Under the mean RMSE across series: the naive forecast is first (0.123), the mean of the last 12 months second '
           '(0.134) and AR(1) third (0.174). The average of RMSEs in the units of each series is decided by the few series with '
           'the largest errors. Under the scaled and relative summaries AR(1) is first (MASE 0.931).'),
 'smape': ('The forecast f = 50 of y = 100 has sAPE 66.7. Which over-forecast has the same sAPE?',
           'f = 200. The sAPE is symmetric in ratios: f = 2y and f = y/2 give the same 66.7, although the first error is twice '
           'as large in absolute terms. The over-forecast f = 150, with the same absolute error as f = 50, has sAPE 40.0.'),
 'relmae': ('With the mean of the last 12 months in place of AR(1), do the arithmetic and the geometric means of relative MAE '
            'against the naive forecast agree on which method is better?',
            'No. The arithmetic mean of the ratios is 1.011, which reads as the naive forecast being better; the geometric mean '
            'is 0.909, the 12-month mean being 9% better, and it has the smaller MAE on 71.6% of the 88 series. The arithmetic '
            'mean of ratios is biased against the method in the numerator; for AR(1) both means are below 1 (0.826 and 0.799), '
            'so only the size differs.'),
 'elicit': ('▶ moves the quantile level τ. At τ = 0.5, which correction has the smallest pinball loss?',
            'The mean correction. At τ = 0.5 the pinball loss is half the absolute loss, and the 0.5-quantile correction is the '
            'median correction; with only eight past errors the sample median is the noisier estimate of the centre, so the '
            'median correction loses 1.4% to the mean correction. Consistency for a functional is a property of the expected '
            'loss under the true distribution, not a guarantee for a forecast built from eight observations.'),
 'holdout': ('▶ lengthens the holdout blocks from 1 to 13 weeks. What happens to the range of the MAE ratios across blocks?',
             'It narrows: from 0.22–1.67 with 1-week blocks (97 blocks) to 0.53–1.03 with 4-week blocks and 0.66–0.95 with '
             '13-week blocks (7 blocks), around the rolling-origin value 0.770. With 13-week blocks lag 168 wins on every block, '
             'but the ratio still ranges from 0.66 to 0.95: a single holdout remains one draw.'),
 'bhk': ('▶ raises the order of the fitted AR model from 1 to 5. How does the MAPAE of nonDepCV move on the AR(3) DGP?',
         'It rises from 0.328 to 0.838. nonDepCV removes every training row within lag p of a test row, so higher orders leave '
         'fewer rows to estimate more coefficients. The 5-fold CV and LOOCV estimates stay near 0.094 for every order, and OOS '
         'near 0.14.'),
 'purge': ('▶ widens the purge and embargo gap from 0 to 28 days. How does the error of blocked 5-fold CV move?',
           'Hardly at all: between 250 and 255 MW for every gap, below the rolling-origin error on the last in-set year (299 MW). '
           'Blocked folds have overlap only at their edges, so purging changes little; the remaining optimism comes from '
           'change over time, which no resampling scheme removes (the in-set model has MAE 358 MW in 2025–2026). Shuffled CV '
           'rises from 122 MW to 273 MW at a 3-day gap and then runs out of training rows.'),
 'leak-load': ('▶ widens the centred moving average from 1 to 24 hours. Is there a width at which the leaky pipeline is no '
               'more accurate than the clean one (311 MW)?',
               'No. Every width up to 24 hours gives an MAE below 311 MW: 0 MW at w = 1 (the feature is the target), 34 MW at '
               'w = 3 and 267 MW at w = 24. Every centred window of these widths contains the target hour; a wider window '
               'dilutes the leak but does not remove it.'),
 'realtime': ('For vintages before 2020, which forecast has the larger RMSE: the one on the real-time vintage or the one on the '
              'latest data?',
              'The real-time forecast: 9.61 against 9.31, 3.3% larger. Over all 84 vintages the two RMSEs are 15.66 and 15.65, '
              'because the errors of the 2020 shock dominate both. Revisions of the last published month average 3.77 points '
              'against a standard deviation of monthly growth of 15.0.'),
}
QA['leak-xl'] = (
    '▶ raises the minimum number of later days of the call whose history holds the prices of the forecast day, from 0 to 7. '
    'Select Belgium. If Chronos-2 read the leaked prices, the most exposed days should gain most. Is the gain significant?',
    'No. For Belgium the change in MAE is −0.1% on all 366 days, −3.0% on the 274 days held by at least 2 later histories and '
    '−8.1% on the 45 days held by all 7, but the 95% interval of the mean daily difference contains zero at every step '
    '([−1.32, 0.53] EUR/MWh for the 45 days). For France cross-learning is about 4% worse at every step. The leak channel '
    'exists by construction; this model does not exploit it detectably.')

# predictions: (index of the correct option, options); every wrong option encodes one misconception (see the answers)
QA['fm-dayahead'] = (
    '▶ moves the first target day of the evaluation forward month by month. From 1 November 2025 every target day comes after '
    'the first release of the three foundation models. Does the ranking of the forecasts change on these days?',
    'No. On the 377 target days from 1 November 2025 the operator forecast has an MAE of 129 MW, Chronos-2 246 MW, TiRex '
    '285 MW, TimesFM 2.5 308 MW and the seasonal naive 406 MW, the same order as on all 681 days (127, 247, 283, 304 and '
    '414 MW). The result does not rest on days the models could have seen during pretraining.')

PREDICT = {
 'load': (1, ['2023: the annual mean falls from 2023 to 2026.',
              '2024.',
              '2026: the most recent year carries the highest demand.']),
 'week': (1, ['Yes: the weekend minimum is fixed by the calendar.',
              'No: in one year it falls in the night after Sunday.',
              'No: in most years it falls on Saturday.']),
 'acf': (1, ['Smaller: autocorrelation decays as the lag grows.',
             'Larger: the value one week earlier matches both the hour and the type of day.',
             'Equal: both lags are multiples of the daily period.']),
 'rec-direct': (2, ['At none: the recursive forecast uses the restrictions that link the horizons, so it is always more efficient.',
                    'At every hour: a model fitted to each horizon cannot be worse than an iterated one.',
                    'At most of them, but not at every hour.']),
 'base-hour': (0, ['About 731 MW, far above the 414 MW of the seasonal naive with lag 168.',
                   'Below 414 MW: a long enough window averages the noise away.',
                   'Exactly the MAE of the naive forecast at a 1-day window, since a one-day mean is the last value.']),
 'base-dow': (1, ['24 hours: the most recent day carries the most information.',
                  '168 hours.',
                  'Any multiple of 168 hours gives the same MAE, since every multiple is the same weekday.']),
 'daily': (2, ['One day: the most recent value tracks the level best.',
               '28 days: a longer average has less noise.',
               'Seven days.']),
 'ranks': (0, ['The mean RMSE across series.', 'The mean MAE across series.', 'The arithmetic mean of relative MAE.']),
 'smape': (1, ['f = 150: the same absolute error gives the same sAPE.',
               'f = 200.',
               'None: the sAPE of an over-forecast never exceeds 40.']),
 'relmae': (2, ['Yes: both are below 1.', 'Yes: both are above 1.',
                'No: the arithmetic mean is above 1 and the geometric mean below 1.']),
 'elicit': (0, ['The mean correction.',
                'The 0.5-quantile correction, because the pinball loss at τ = 0.5 is consistent for the median.',
                'All three tie, because at τ = 0.5 every correction estimates the centre of the same errors.']),
 'holdout': (1, ['It stays as wide: every block is still one draw.',
                 'It narrows; with 13-week blocks lag 168 wins everywhere, but the ratio still ranges from 0.66 to 0.95.',
                 'It collapses to 0.770: a 13-week holdout reproduces the rolling-origin estimate.']),
 'bhk': (2, ['It falls to the level of 5-fold CV once the order reaches the true order 3.',
             'It stays close to 5-fold CV: removing dependent rows only removes bias.',
             'It rises, because fewer training rows are left to estimate more coefficients.']),
 'purge': (0, ['It stays near 250–255 MW, below the rolling-origin error of 299 MW.',
               'It rises to the rolling-origin error once the gap reaches the horizon of 7 days.',
               'It rises steeply, like the shuffled CV error.']),
 'leak-load': (2, ['Yes: beyond about 12 hours the window averages the target away.',
                   'Yes: windows of even width do not contain the target hour.',
                   'No: every width up to 24 hours stays below 311 MW.']),
 'realtime': (0, ['The real-time forecast, by about 3%.',
                  'The forecast on the latest data, because revised data are noisier.',
                  'Neither: the same AR(3) gives the same forecast on any vintage.']),
}
PREDICT['leak-xl'] = (1, ['Yes: the days held by all 7 later histories gain significantly.',
                          'No: the change is negative for the most exposed Belgian days, but every interval contains zero.',
                          'No: with cross-learning the error rises on every subset, for both markets.'])
PREDICT['fm-dayahead'] = (0, ['No: the operator stays first and Chronos-2 stays ahead of the seasonal naive.',
                              'Yes: on days the models cannot have seen, they lose their lead over the seasonal naive.',
                              'Yes: on the most recent days the models catch up with the operator.'])

VEIL = {'rec-direct': {'out': True, 'charts': True}, 'ranks': {'out': True, 'charts': True}, 'relmae': {'out': True},
        'realtime': {'out': True}, 'load': {'out': True}, 'week': {'out': True}, 'acf': {'out': True, 'charts': True},
        'smape': {'out': True}}

TEXT_JS = r"""window.CH1_TEXT = {
  overview: (yr, o) => [
    `${yr ? 'Year ' + yr : 'Whole sample'}: mean load ${o.mean} GW; maximum ${o.max} GW (${o.tmax}); minimum ${o.min} GW (${o.tmin})`,
    `Evening peak of the working-day profile: ${o.peak} GW; Sunday and holiday load ${o.below}% below working-day load; public holidays: ${o.nh}`],
  week: (yr, o) => [
    `${yr ? 'Year ' + yr : 'Whole sample'}: ${o.nw} weeks without public holidays; highest mean ${o.max} GW (${o.maxAt}), lowest ${o.min} GW (${o.minAt})`,
    `Mean load relative to the working-day mean (${o.wd} GW): ${o.rel.join(', ')}; public holidays ${o.hol}`],
  acf: (k, dn, o) => [
    `Load (${o.n} hours): r_${k} = ${o.rk}; r_24 = ${o.r24}, r_168 = ${o.r168}, r_336 = ${o.r336}; white-noise band ±${o.band}`,
    `Right panel, ${dn}: r_${k} = ${o.dk}; r_1 = ${o.d1}, r_24 = ${o.d24}, r_168 = ${o.d168}`],
  multistep: (o) => [
    `MAE over 681 forecast days issued at 12:00 of the day before: MIMO ${o.mae[2]} MW, direct ${o.mae[1]} MW, recursive ${o.mae[0]} MW, seasonal naive (lag 168) ${o.mae[3]} MW`,
    `Midnight: direct ${o.h1[1]}, recursive ${o.h1[0]} MW; 23:00: direct ${o.h24[1]}, recursive ${o.h24[0]} MW; direct beats recursive at ${o.better} of 24 hours, MIMO beats direct at ${o.betterMimo}`,
    `MAE on ${o.day}: MIMO ${o.dmae[2]} MW, direct ${o.dmae[1]} MW, recursive ${o.dmae[0]} MW, seasonal naive ${o.dmae[3]} MW`],
  baseHour: (n, o) => [
    `MAE over 681 forecast days issued at 12:00, window of ${n} days: mean ${o.mae[0]} MW, naive ${o.mae[1]} MW, drift ${o.mae[2]} MW`,
    `Seasonal naive: lag 24 ${o.mae[3]} MW, lag 168 ${o.mae[4]} MW (no estimation, independent of the window)`,
    `Lag 168 is most accurate at hour ${o.best} and least accurate at hour ${o.worst}`],
  baseDow: (m, o) => [
    `MAE over 681 forecast days: lag 24 ${o.maeA} MW, lag ${m} ${o.maeB} MW`,
    `Wednesdays: lag 24 ${o.wedA} MW, lag ${m} ${o.wedB} MW; lag 24 on Mondays ${o.monA} MW, on Tuesdays ${o.tueA} MW`,
    `Public holidays: lag ${m} ${o.hol} MW (other days ${o.non} MW), lag 24 ${o.holA} MW`,
    `Lag 24 is more accurate on ${o.share}% of the days`],
  daily: (w, o) => [
    `MAE over 675 origins, horizons 1–7 days: rolling ${w}-day mean ${o.mae[0]}, seasonal naive (lag 7) ${o.mae[1]}, calendar regression ${o.mae[2]} GWh; mean daily load ${o.md} GWh`,
    `MAE relative to the rolling mean: seasonal naive ${o.gain[1]}% lower, calendar regression ${o.gain[2]}% lower`,
    `Seven days ahead: ${o.h7[0]}, ${o.h7[1]} and ${o.h7[2]} GWh`],
  ranks: (name, ord, s) => [
    `${name}: ${ord.join('; ')}`,
    `First place: ${s.slice(0, 4).map(r => r.name + ': ' + window.CH1_DATA.metrics.models[r.rank.indexOf(1)]).join('; ')}`,
    `${s.slice(4).map(r => r.name + ': ' + window.CH1_DATA.metrics.models[r.rank.indexOf(1)]).join('; ')}`],
  smape: (f, o) => [
    `Actual value y = 100, forecast f = ${f}: APE ${o.ape}, sAPE ${o.sape}`,
    o.twin === null ? (f === 0 ? `f = 0 reaches the bound 200, which no over-forecast reaches` : `The forecast equals the actual value`) :
      `The forecast f = ${o.twin} has the same sAPE ${o.sape}: the sAPE is symmetric in ratios, not in differences`],
  relmae: (a, o) => [
    `Relative MAE of ${a} against the naive forecast on 88 FRED-MD series: arithmetic mean ${o.am}, geometric mean ${o.gm}`,
    `Naive against ${a}: arithmetic mean ${o.amInv} (the reciprocal of ${o.am} is ${o.recip}); geometric mean ${o.gmInv}, exactly the reciprocal of ${o.gm}`,
    `${a} has the smaller MAE on ${o.share}% of the series`],
  elicit: (tau, o) => [
    `Squared loss: winner ${o.win[0]}; the others lose ${o.rel[0].filter(v => v !== '0.0').join('% and ')}%`,
    `Absolute loss: winner ${o.win[1]}; the others lose ${o.rel[1].filter(v => v !== '0.0').join('% and ')}%`,
    `Pinball loss at τ = ${tau}: winner ${o.win[2]}; losses above the best: mean ${o.rel[2][0]}%, median ${o.rel[2][1]}%, quantile ${o.rel[2][2]}%`,
    `${o.n} day-ahead hours; skewness of the seasonal naive errors ${o.skew}`],
  holdout: (w, o) => [
    `${o.nb} consecutive ${w}-week blocks; lag 168 wins on ${o.share}% of them`,
    `MAE ratio (lag 168 / lag 24) from ${o.min} (block starting ${o.minB}) to ${o.max} (block starting ${o.maxB})`,
    `Rolling origin over all 681 forecast days: ${o.full}`],
  bhkRow: (g, p, cells) => `${g} DGP, AR(${p}) model, MAPAE and bias (MPAE) of the RMSE estimate: ${cells.join('; ')}`,
  bhkMlp: (p, cv, oos, bcv, boos, reps) => `MLP with ${p} lags on the AR(3) DGP (${reps} trials): MAPAE ${cv} (5-fold CV) against ${oos} (OOS); bias ${bcv} against ${boos}`,
  purge: (g, o) => [
    o.shuf === null ? `Gap ${g} days: shuffled 5-fold CV not computed (a fold has fewer than 50 training rows); blocked 5-fold CV ${o.blk} MW` :
      `Gap ${g} days: shuffled 5-fold CV ${o.shuf} MW (${o.below}% below the rolling-origin error); blocked 5-fold CV ${o.blk} MW`,
    `Training rows of fold 1: shuffled ${o.n1S}, blocked ${o.n1B}; mean over the five folds: shuffled ${o.ntrS}, blocked ${o.ntrB} (of ${o.n} daily rows, ${o.first} to ${o.last})`,
    `Rolling origin on the last in-set year: ${o.roll} MW; in-set model on 2025–2026: ${o.oos} MW`],
  leakLoad: (w, o) => [
    `MAE over ${o.n} target hours: seasonal naive ${o.sn} MW, clean pipeline ${o.clean} MW (${o.gClean}% lower)`,
    `Centred ${w}-hour mean: ${o.cw} MW, ${o.gW}% below the seasonal naive; the window covers ${o.past} hour${o.past === 1 ? '' : 's'} before the target, the target and ${o.fut} hour${o.fut === 1 ? '' : 's'} after it`,
    `Full-sample scaling changes the MAE of the clean pipeline by ${o.scale}%`],
  leakXl: (mk, L, o) => [
    `${mk}, ${o.n} forecast days of 2016 held by at least ${L} later histor${L === 1 ? 'y' : 'ies'} of an 8-day call: MAE ${o.off} without cross-learning, ${o.cons} with it (${o.chg}%)`,
    `Mean daily difference ${o.d} EUR/MWh, 95% interval [${o.lo}, ${o.hi}] (Bartlett HAC, ${o.hac} lags)`,
    `All 366 days: ${o.allOff} without cross-learning, ${o.allCons} with consecutive calls, ${o.allSp} with days 46 days apart`],
  fm: (day, o) => [
    `Target days from ${day}: ${o.n}, of which ${o.nh} public holiday${o.nh === 1 ? '' : 's'}`,
    `MAE: operator forecast ${o.mae[5]} MW, Chronos-2 ${o.mae[3]} MW (with calendar inputs ${o.mae[4]} MW), TiRex ${o.mae[2]} MW, TimesFM 2.5 ${o.mae[1]} MW, seasonal naive (lag 168) ${o.mae[0]} MW`,
    `Chronos-2 against the operator: MAE ${o.ratio} times higher; mean daily difference ${o.d} MW, 95% interval [${o.lo}, ${o.hi}]`,
    o.nh ? `Public holidays: Chronos-2 ${o.hol[3]} MW, with calendar inputs ${o.hol[4]} MW, operator ${o.hol[5]} MW, seasonal naive ${o.hol[0]} MW` :
      `No public holiday among these target days`],
  realtime: (end, o) => [
    `Vintages 1 January 2005 to ${end} (${o.n}): RMSE ${o.rt} (real time) and ${o.ps} (latest data), percentage points of annualised growth; ${o.diff === null ? 'they differ by less than 0.1%' : 'the real-time RMSE is ' + o.diff + '% ' + o.dir}`,
    `Revision of the last published monthly growth: ${o.rev} points on average, largest ${o.max} (${o.maxM}); standard deviation of monthly growth ${o.sd}`]
};
"""


def _predict_js():
    global TEXT_JS
    pr = {a: dict(key=k, opts=opts, **({'veil': VEIL[a]} if a in VEIL else {'veil': {'out': True}})) for a, (k, opts) in PREDICT.items()}
    TEXT_JS += 'window.CH1_TEXT.predict = ' + json.dumps(pr, ensure_ascii=False) + ';\n'


_predict_js()


if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
