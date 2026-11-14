"""Build the interactive page of Chapter 1 (forecasting workflow, baselines and validation): interactive/ch1.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch1.js, data in interactive/ch1_data.js (Quantlets/Ch_01/export_interactive.py),
readout texts and predictions in interactive/ch1_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_01/export_interactive.py && python3 latex/build_interactive_ch1.py && python3 latex/build_web_lecture.py 1

Charts without a block: none of the 15 data charts is skipped; the TikZ diagrams (roadmap, multi-step strategies,
training windows, purging and embargo) and the photographs have no block.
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
BLOCKS = [('load', 'aits_ch1_load_overview', 'task'), ('rec-direct', 'aits_ch1_rec_direct', 'task'),
          ('base-hour', 'aits_ch1_baselines_hour', 'base'), ('base-dow', 'aits_ch1_baselines_dow', 'base'),
          ('daily', 'aits_ch1_daily_baselines', 'base'),
          ('ranks', 'aits_ch1_metric_ranks', 'err'), ('smape', 'aits_ch1_smape', 'err'), ('relmae', 'aits_ch1_relmae', 'err'),
          ('elicit', 'aits_ch1_elicit', 'err'),
          ('holdout', 'aits_ch1_holdout', 'val'), ('bhk', 'aits_ch1_bhk', 'val'), ('purge', 'aits_ch1_purge', 'val'),
          ('leak-load', 'aits_ch1_leak_load', 'leak'), ('leak-fredmd', 'aits_ch1_leak_fredmd', 'leak'),
          ('realtime', 'aits_ch1_realtime', 'leak')]

PFX = {'load': 'ov', 'rec-direct': 'rd', 'base-hour': 'bh', 'base-dow': 'bd', 'daily': 'dl', 'ranks': 'rk', 'smape': 'sm',
       'relmae': 'rm', 'elicit': 'el', 'holdout': 'ho', 'bhk': 'bk', 'purge': 'pg', 'leak-load': 'll', 'leak-fredmd': 'lf',
       'realtime': 'rt'}

SECTIONS = dict(task='The forecasting task', base='Baselines as the null hypothesis', err='Error measures and their pathologies',
                val='Validation for dependent data', leak='Leakage')

L = dict(h1='Chapter 1 · Forecasting workflow, baselines and validation',
         note='The slide of the lecture is on the left, the same figure on the right, computed in the browser from the same data '
              'and the same forecasts. The ▶ button moves one parameter of the figure step by step: the profile year, the '
              'forecast origin, the window of a baseline, the seasonal lag, the summary used for ranking, the forecast, the '
              'compared method, the quantile level, the length of a holdout block, the order of the fitted model, the purge '
              'gap, the width of a centred window or the end of the evaluation sample.',
         src='Data: Romanian hourly electricity load, Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data, 1 January 2023 '
             'to 12 November 2026; FRED-MD, vintage of October 2026 (McCracken and Ng 2016); US industrial production, ALFRED '
             'and FRED (St. Louis Fed). The estimated models (recursive and direct autoregressions, calendar regression, ridge '
             'pipelines, diffusion indexes, real-time AR(3)), the Monte Carlo study and the random forests come from the code '
             'of the chapter; baselines, error measures and their aggregates are computed in the browser.')


def widgets():
    return {
     'load': (select('ov-y', 'Profile and range of', [('0', 'All years')] + [(str(y), str(y)) for y in range(2023, 2027)], '0')
              + play('ov'), charts('ov-a', 'ov-b')),
     'rec-direct': (slider('rd-o', 'Forecast day (origin at 23:00 of the day before)', 0, 680, 1, 63) + play('rd'), charts('rd-a', 'rd-b')),
     'base-hour': (slider('bh-n', 'Window of the mean and drift baselines (days)', 1, 56, 1, 28) + play('bh'), charts('bh-c')),
     'base-dow': (slider('bd-k', 'Lag of the second seasonal naive forecast', 1, 14, 1, 7) + play('bd'), charts('bd-c')),
     'daily': (slider('dl-w', 'Window of the rolling mean (days)', 1, 28, 1, 7) + play('dl'), charts('dl-c')),
     'ranks': (slider('rk-s', 'Summary', 0, 9, 1, 0) + play('rk'), charts('rk-c')),
     'smape': (slider('sm-f', 'Forecast f', 0, 400, 5, 150) + play('sm'), charts('sm-c')),
     'relmae': (select('rm-a', 'Method compared with the naive forecast',
                       [('0', 'AR(1)'), ('1', 'Mean of the last 12 months'), ('2', 'Historical mean')], '0') + play('rm'), charts('rm-c')),
     'elicit': (slider('el-t', 'Quantile level τ of the third correction and of the pinball loss', 0.05, 0.95, 0.05, 0.9) + play('el'), charts('el-c')),
     'holdout': (slider('ho-w', 'Length of each holdout block (weeks)', 1, 13, 1, 4) + play('ho'), charts('ho-c')),
     'bhk': (slider('bk-p', 'Order of the fitted AR model', 1, 5, 1, 3)
             + select('bk-c', 'Criterion', [('0', 'MAPAE (precision)'), ('1', 'MPAE (bias)')], '0') + play('bk'), charts('bk-g')),
     'purge': (slider('pg-g', 'Purge and embargo gap', 0, 9, 1, 0) + play('pg'), charts('pg-a', 'pg-b')),
     'leak-load': (slider('ll-w', 'Width w of the centred moving average', 1, 24, 1, 3) + play('ll'), charts('ll-c')),
     'leak-fredmd': (slider('lf-e', 'Last target month of the evaluation', 0, 320, 1, 320) + play('lf'), charts('lf-c')),
     'realtime': (slider('rt-e', 'Last vintage date included in the RMSE', 0, 83, 1, 83) + play('rt'), charts('rt-c')),
    }


QA = {
 'load': ('Is the autocorrelation of the hourly load at lag 168 (one week) larger or smaller than at lag 24 (one day)?',
          'Larger: 0.85 at lag 168 against 0.82 at lag 24 (and 0.96 at lag 1). The value one week earlier shares the hour and the '
          'type of day with the target; the value one day earlier shares only the hour, and on Mondays and Saturdays it comes from '
          'a different type of day. Autocorrelation of a seasonal series does not decay monotonically with the lag.'),
 'rec-direct': ('At how many of the 24 horizons is the direct autoregression more accurate than the recursive one?',
                'At 19 of 24. The direct models have MAE 310 MW against 342 MW for the recursive model (MASE 0.726 against '
                '0.801); at h = 1 the MAE is 45 against 58 MW and at h = 24 194 against 204 MW. The one-step linear model is '
                'misspecified for hour-specific dynamics, so iterating it accumulates bias; the efficiency argument for the '
                'recursive forecast holds only for a correct one-step model.'),
 'base-hour': ('▶ moves the window of the mean baseline from 1 to 56 days. What is the smallest MAE the mean baseline reaches?',
               'About 723 MW, with an 8-day window (724 MW with a 1-day window, 762 MW with the 28 days of the slide). No window '
               'brings it near the seasonal naive with lag 168 (414 MW): a level, however it is averaged, cannot reproduce the '
               'daily profile. The drift baseline stays between 769 and 775 MW for every window.'),
 'base-dow': ('▶ moves the lag of the second seasonal naive forecast from 24 to 336 hours. Which lag gives the smallest MAE over '
              'all forecast days?',
              '168 hours (MAE 414 MW). Lag 24 gives 434 MW and lag 336, also the same weekday, 498 MW: an older copy of the same '
              'weekday carries two weeks of level change. Lags that are not multiples of 168 copy another type of day and are '
              'worse than both (561 to 749 MW).'),
 'daily': ('▶ moves the window of the rolling mean of daily load from 1 to 28 days. Which window gives the smallest MAE?',
           'Seven days (10.63 GWh); six days give 10.66 and 28 days 11.78 GWh. A window of one full week contains every weekday '
           'once and averages the weekly cycle out; it still cannot put the cycle back into the forecast, which is why the '
           'seasonal naive (8.57 GWh) and the calendar regression (8.55 GWh) remain better.'),
 'ranks': ('Under which summary does the historical mean rank first among the four one-step forecasters?',
           'Under the median MAPE (227% against 597% for the naive forecast). Percentage errors reward forecasts that are '
           'small in absolute value, and the historical mean of a series transformed to stationarity is close to zero. Under the '
           'scaled and relative measures the historical mean ranks last and AR(1) first (MASE 0.931).'),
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
             'It narrows: from 0.31–2.24 with 1-week blocks (97 blocks) to 0.62–1.30 with 4-week blocks and 0.84–1.16 with '
             '13-week blocks (7 blocks), around the rolling-origin value 0.953. Longer blocks average more days, but even 13-week '
             'blocks still disagree with each other: a single holdout remains one draw.'),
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
               'more accurate than the clean one (279 MW)?',
               'No. Every width up to 24 hours gives an MAE below 279 MW: 0 MW at w = 1 (the feature is the target), 34 MW at '
               'w = 3 and 256 MW at w = 24. Every centred window of these widths contains the target hour; a wider window '
               'dilutes the leak but does not remove it.'),
 'leak-fredmd': ('Does the full-sample PCA make the factor model look better than the recursive PCA at every horizon?',
                 'No. Over 2000–2026 the relative MSE with full-sample factors is lower at h = 1 and h = 6 (1.42 against 1.43, '
                 '1.70 against 1.73) but higher at h = 12 (1.61 against 1.58); with targets up to 2019, 1.28 against 1.22 at '
                 'h = 12. A leak is a bias of unknown sign, so a result that does not improve with it is not evidence that the '
                 'pipeline is clean.'),
 'realtime': ('For vintages before 2020, which forecast has the larger RMSE: the one on the real-time vintage or the one on the '
              'latest data?',
              'The real-time forecast: 9.61 against 9.31, 3.3% larger. Over all 84 vintages the two RMSEs are 15.66 and 15.65, '
              'because the errors of the 2020 shock dominate both. Revisions of the last published month average 3.77 points '
              'against a standard deviation of monthly growth of 15.0.'),
}

# predictions: (index of the correct option, options); every wrong option encodes one misconception (see the answers)
PREDICT = {
 'load': (1, ['Smaller: autocorrelation decays as the lag grows.',
              'Larger: the value one week earlier matches both the hour and the type of day.',
              'Equal: both lags are multiples of the daily period.']),
 'rec-direct': (2, ['At none: the recursive forecast uses the restrictions that link the horizons, so it is always more efficient.',
                    'At every horizon: a model fitted to each horizon cannot be worse than an iterated one.',
                    'At most of them, but not at every horizon.']),
 'base-hour': (0, ['About 720 MW, far above the 414 MW of the seasonal naive with lag 168.',
                   'Below 414 MW: a long enough window averages the noise away.',
                   'Exactly the MAE of the naive forecast at a 1-day window, since a one-day mean is the last value.']),
 'base-dow': (1, ['24 hours: the most recent day carries the most information.',
                  '168 hours.',
                  'Any multiple of 168 hours gives the same MAE, since every multiple is the same weekday.']),
 'daily': (2, ['One day: the most recent value tracks the level best.',
               '28 days: a longer average has less noise.',
               'Seven days.']),
 'ranks': (0, ['The median MAPE.', 'The mean MAE across series.', 'The arithmetic mean of relative MAE.']),
 'smape': (1, ['f = 150: the same absolute error gives the same sAPE.',
               'f = 200.',
               'None: the sAPE of an over-forecast never exceeds 40.']),
 'relmae': (2, ['Yes: both are below 1.', 'Yes: both are above 1.',
                'No: the arithmetic mean is above 1 and the geometric mean below 1.']),
 'elicit': (0, ['The mean correction.',
                'The 0.5-quantile correction, because the pinball loss at τ = 0.5 is consistent for the median.',
                'All three tie, because at τ = 0.5 every correction estimates the centre of the same errors.']),
 'holdout': (1, ['It stays as wide: every block is still one draw.',
                 'It narrows, but the 13-week blocks still range from about 0.84 to 1.16.',
                 'It collapses to 0.953: a 13-week holdout reproduces the rolling-origin estimate.']),
 'bhk': (2, ['It falls to the level of 5-fold CV once the order reaches the true order 3.',
             'It stays close to 5-fold CV: removing dependent rows only removes bias.',
             'It rises, because fewer training rows are left to estimate more coefficients.']),
 'purge': (0, ['It stays near 250–255 MW, below the rolling-origin error of 299 MW.',
               'It rises to the rolling-origin error once the gap reaches the horizon of 7 days.',
               'It rises steeply, like the shuffled CV error.']),
 'leak-load': (2, ['Yes: beyond about 12 hours the window averages the target away.',
                   'Yes: windows of even width do not contain the target hour.',
                   'No: every width up to 24 hours stays below 279 MW.']),
 'leak-fredmd': (1, ['Yes: a leak always makes the result look better.',
                     'No: it is better at 1 and 6 months and worse at 12 months.',
                     'It changes nothing: principal components do not depend on the sample.']),
 'realtime': (0, ['The real-time forecast, by about 3%.',
                  'The forecast on the latest data, because revised data are noisier.',
                  'Neither: the same AR(3) gives the same forecast on any vintage.']),
}
VEIL = {'rec-direct': {'out': True, 'charts': True}, 'ranks': {'out': True, 'charts': True}, 'relmae': {'out': True},
        'leak-fredmd': {'out': True, 'charts': True}, 'realtime': {'out': True}, 'load': {'out': True}, 'smape': {'out': True}}

TEXT_JS = r"""window.CH1_TEXT = {
  overview: (yr, o) => [
    `${yr ? 'Year ' + yr : 'Whole sample'}: mean load ${o.mean} GW; maximum ${o.max} GW (${o.tmax}); minimum ${o.min} GW (${o.tmin})`,
    `Evening peak of the working-day profile: ${o.peak} GW; Sunday and holiday load ${o.below}% below working-day load; public holidays: ${o.nh}`,
    `Autocorrelation of the hourly load (whole sample): ${o.r1} at lag 1, ${o.r24} at lag 24, ${o.r168} at lag 168`],
  multistep: (o) => [
    `MAE over 681 origins: direct ${o.mae[1]} MW, recursive ${o.mae[0]} MW, seasonal naive (lag 168) ${o.mae[2]} MW`,
    `MASE: direct ${o.mase[1]}, recursive ${o.mase[0]}, seasonal naive ${o.mase[2]}`,
    `h = 1 (midnight): ${o.h1[1]}, ${o.h1[0]} and ${o.h1[2]} MW; h = 24: ${o.h24[1]}, ${o.h24[0]} and ${o.h24[2]} MW; direct is better at ${o.better} of 24 horizons`,
    `MAE on ${o.day}: direct ${o.dmae[1]} MW, recursive ${o.dmae[0]} MW, seasonal naive ${o.dmae[2]} MW`],
  baseHour: (n, o) => [
    `MAE over 681 forecast days, window of ${n} days: mean ${o.mae[0]} MW, naive ${o.mae[1]} MW, drift ${o.mae[2]} MW`,
    `Seasonal naive: lag 24 ${o.mae[3]} MW, lag 168 ${o.mae[4]} MW (no estimation, independent of the window)`,
    `Lag 168 is most accurate at hour ${o.best} and least accurate at hour ${o.worst}`],
  baseDow: (m, o) => [
    `MAE over 681 forecast days: lag 24 ${o.maeA} MW, lag ${m} ${o.maeB} MW`,
    `Wednesdays: lag 24 ${o.wedA} MW, lag ${m} ${o.wedB} MW; Mondays, lag 24: ${o.monA} MW`,
    `Lag ${m} on public holidays: ${o.hol} MW; on other days: ${o.non} MW`,
    `Lag 24 is more accurate on ${o.share}% of the days`],
  daily: (w, o) => [
    `MAE over 675 origins, horizons 1–7 days: rolling ${w}-day mean ${o.mae[0]}, seasonal naive (lag 7) ${o.mae[1]}, calendar regression ${o.mae[2]} GWh; mean daily load ${o.md} GWh`,
    `MASE (scale: in-sample seasonal naive with lag 7): ${o.mase[0]}, ${o.mase[1]}, ${o.mase[2]}`,
    `Geometric mean of relative MAE against the rolling mean: seasonal naive ${o.gm[1]}% and calendar regression ${o.gm[2]}% better`,
    `Seven days ahead: ${o.h7[0]}, ${o.h7[1]} and ${o.h7[2]} GWh`],
  ranks: (name, ord, s) => [
    `${name}: ${ord.join('; ')}`,
    `First place: ${s.map(r => r.name + ': ' + (r.rank.indexOf(1) < 0 ? 'no ranking (infinite)' : window.CH1_DATA.metrics.models[r.rank.indexOf(1)])).slice(0, 5).join('; ')}`,
    `${s.slice(5).map(r => r.name + ': ' + window.CH1_DATA.metrics.models[r.rank.indexOf(1)]).join('; ')}`],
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
  leakFredmd: (end, n, rec, full) => [
    `Targets January 2000 to ${end} (${n} months), MSE of the factor model relative to the AR benchmark`,
    `Factors re-estimated at each origin: ${rec[0]}, ${rec[1]}, ${rec[2]} at h = 1, 6, 12 months`,
    `Factors from the full-sample PCA: ${full[0]}, ${full[1]}, ${full[2]}`],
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
