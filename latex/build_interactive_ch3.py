"""Build the interactive page of Chapter 3 (machine learning for forecasting: global models, features and gradient boosting):
interactive/ch3.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch3.js, data in interactive/ch3_data.js (Quantlets/Ch_03/export_interactive.py),
readout texts in interactive/ch3_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_03/export_interactive.py && python3 latex/build_interactive_ch3.py && python3 latex/build_web_lecture.py 3

Charts without a block: none of the 15 data charts is skipped. The LightGBM forecasts, the fits after each boosting round,
the validation curves and the SHAP values are exported from the chapter's code; scores by hour and by subset of days, the
Fourier fits, MASE, OWA, RMSSE, WRMSSE and the SHAP summaries are computed in the browser. The TikZ roadmap and the
photographs have no block.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 3
TEX = 'EN/Courses/chapter3_machine_learning_global_models_boosting'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_03'

# (anchor, chart file, section key), in the order of the slides
BLOCKS = [('strategies', 'aits_ch3_strategies', 'reg'),
          ('features', 'aits_ch3_features', 'feat'), ('fourier', 'aits_ch3_fourier', 'feat'),
          ('extrap', 'aits_ch3_extrap', 'trans'),
          ('boost_steps', 'aits_ch3_boosting_steps', 'boost'), ('boost_curve', 'aits_ch3_boosting_curve', 'boost'),
          ('mmh_lags', 'aits_ch3_mmh_lags', 'glob'), ('mmh_coef', 'aits_ch3_mmh_coef', 'glob'),
          ('m4_global', 'aits_ch3_m4_global', 'glob'),
          ('m5_data', 'aits_ch3_m5_data', 'm5'), ('m5_scores', 'aits_ch3_m5_scores', 'm5'), ('m5_items', 'aits_ch3_m5_items', 'm5'),
          ('shap_bar', 'aits_ch3_shap_bar', 'shap'), ('shap_waterfall', 'aits_ch3_shap_waterfall', 'shap'),
          ('shap_dependence', 'aits_ch3_shap_dependence', 'shap')]

PFX = {'strategies': 'st', 'features': 'fe', 'fourier': 'fo', 'extrap': 'ex', 'boost_steps': 'bs', 'boost_curve': 'bc',
       'mmh_lags': 'mm', 'mmh_coef': 'mc', 'm4_global': 'mg', 'm5_data': 'md', 'm5_scores': 'ms', 'm5_items': 'mi',
       'shap_bar': 'sb', 'shap_waterfall': 'sw', 'shap_dependence': 'sd'}

SECTIONS = dict(reg='Forecasting as supervised regression', feat='Features for forecasting',
                trans='Target transforms and scaling', boost='Gradient boosting with trees',
                glob='Case study: locality and globality', m5='Global LightGBM on M5 sales',
                shap='Explaining forecasts with SHAP values')

L = dict(h1='Chapter 3 · Machine learning for forecasting: global models, features and gradient boosting',
         note='The slide of the lecture is on the left, the same figure on the right, computed in the browser from the same data '
              'and the same model outputs. The ▶ button moves one parameter of the figure step by step: the forecast days scored, '
              'the number of Fourier pairs, the forecast horizon, the number of boosting rounds or trees, the order of the '
              'autoregression, the horizons scored, the threshold of intermittence, the number of products in the weighted score, '
              'the product shown, the target hour or the feature explained.',
         src='Data: Romanian hourly electricity load, Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data; FRED-MD '
             '(McCracken and Ng), vintage 2026-10, US consumer price index CPIAUCSL; M4 Hourly, 414 series '
             '(github.com/Mcompetitions/M4-methods); M5, store CA_1, department FOODS_3. The LightGBM forecasts, the fits after '
             'each boosting round, the validation curves, the autoregressions and the SHAP values come from the code of the '
             'chapter; the scores by hour and by subset, the Fourier fits, MASE, OWA, RMSSE, WRMSSE and the SHAP summaries are '
             'computed in the browser.')

DAYS = [('0', 'All forecast days'), ('1', 'Monday to Friday'), ('2', 'Saturday and Sunday'), ('3', '2025'), ('4', '2026')]
H3 = [('0', 'Horizons 1–48'), ('1', 'Horizons 1–24'), ('2', 'Horizons 25–48')]
ORDERS = [1, 2, 3, 6, 12, 18, 23, 24, 25, 36, 48, 72, 96, 120, 144, 167, 168, 169, 192, 240, 336, 504, 672]
SHAP_FEATS = ['y(T-168)', 'y(T-48)', 'y(e)', 'mean 168 h', 'hour', 'weekday', 'holiday', 'cos1']


def _items():
    """Labels of the exported M5 products (the three products of the slide first)."""
    import json
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'interactive', 'ch3_data.js')
    s = open(p).read()
    d = json.loads(s[s.index('=') + 1:].rstrip().rstrip(';'))
    return [(str(k), f"{it['id']} (revenue rank {it['rank']})") for k, it in enumerate(d['m5']['items'])]


def widgets():
    it = _items()
    return {
     'strategies': (select('st-d', 'Forecast days', DAYS, '0') + play('st'), charts('st-c')),
     'features': (select('fe-d', 'Forecast days', [('0', 'All forecast days'), ('1', '2025'), ('2', '2026')], '0') + play('fe'),
                  charts('fe-c')),
     'fourier': (slider('fo-k', 'Fourier pairs K of the third fit', 1, 8, 1, 4) + play('fo'), charts('fo-c')),
     'extrap': (slider('ex-h', 'Forecast horizon (months)', 1, 36, 1, 36) + play('ex'), charts('ex-c')),
     'boost_steps': (slider('bs-r', 'Boosting rounds of the third fit', 1, 200, 1, 200) + play('bs'), charts('bs-c')),
     'boost_curve': (slider('bc-n', 'Number of trees (stopping point)', 1, 2000, 1, 2000) + play('bc'), charts('bc-c')),
     'mmh_lags': (slider('mm-L', 'Order L (index of the orders fitted)', 0, len(ORDERS) - 1, 1, ORDERS.index(336)) + play('mm'),
                  charts('mm-a', 'mm-b')),
     'mmh_coef': (select('mc-L', 'Order of the global autoregression', [('24', 'AR(24)'), ('168', 'AR(168)'), ('336', 'AR(336)')], '336')
                  + play('mc'), charts('mc-c')),
     'm4_global': (select('mg-h', 'Horizons scored', H3, '0')
                   + select('mg-s', 'Series', [('0', 'All 414'), ('700', '700 training hours'), ('960', '960 training hours')], '0')
                   + play('mg'), charts('mg-c')),
     'm5_data': (slider('md-z', 'Threshold of the share of days without a sale', 10, 90, 5, 50) + play('md'), charts('md-a', 'md-b')),
     'm5_scores': (slider('ms-n', 'Products scored (largest by revenue)', 10, 823, 1, 823)
                   + select('ms-w', 'Weights', [('0', 'Revenue weights (WRMSSE)'), ('1', 'Equal weights')], '0') + play('ms'),
                   charts('ms-a', 'ms-b')),
     'm5_items': (select('mi-a', 'Left product', it, '0') + select('mi-b', 'Centre product', it, '1')
                  + select('mi-c', 'Right product', it, '2') + play('mi'), charts('mi-ca', 'mi-cb', 'mi-cc', cls='three')),
     'shap_bar': (select('sb-h', 'Target hour', [('-1', 'All target hours')] + [(str(h), f'{h}:00') for h in range(24)], '-1')
                  + play('sb'), charts('sb-c')),
     'shap_waterfall': (slider('sw-h', 'Target hour on 1 May 2026', 0, 23, 1, 12) + play('sw'), charts('sw-c')),
     'shap_dependence': (select('sd-f', 'Feature', [(f, f) for f in SHAP_FEATS], 'y(T-168)') + play('sd'), charts('sd-c')),
    }


QA = {
 'strategies': ('Does the recursive LightGBM keep its lead over the direct strategies at the first hours of the forecast day?',
                'No. At 0:00 the direct model (117 MW) and the recursive model (119 MW) are close and the pooled direct model is '
                'worse (150 MW); the recursive model leads over the whole day (272 MW against 287 and 295 MW) because it is more '
                'accurate around midday, where all errors peak (490 MW for the recursive model at 12:00).'),
 'features': ('Which feature family lowers the holiday error most, and does it change the error on ordinary days?',
              'The holiday indicators: the holiday MAE falls from 563 MW to 362 MW, while the MAE on ordinary days moves only '
              'from 284 MW to 274 MW. The 29 holiday days are a small share of the 681 days, so the overall MAE falls by less, '
              'from 296 MW to 277 MW.'),
 'fourier': ('▶ raises the number of Fourier pairs K. Does the fit of the daily mean load approach the data?',
             'Slowly: R² is 0.23 for K = 1, 0.32 for K = 2, 0.38 for K = 4 and 0.45 for K = 8. The annual terms describe a '
             'smooth yearly cycle; the weekly and holiday movements of the daily mean, which dominate, lie outside the span of '
             'these terms.'),
 'extrap': ('▶ extends the horizon. When does the level model stop following the index?',
            'From the start: its forecasts stay at about 239.1, below the largest training value of 242.6, while the index '
            'keeps rising to 258.6 in December 2019. A regression tree predicts averages of training targets, so a level '
            'model cannot leave the training range; on the log differences the forecast ends at 261.8 and the MAE over 36 '
            'months is 1.85 index points against 11.48.'),
 'boost_steps': ('▶ adds rounds one by one. Why is the fit after one round so far from the profile?',
                 'The first tree has only 8 leaves and its output is multiplied by the learning rate 0.1, so the fit moves only a '
                 'tenth of the way from the mean: the mean distance to the profile is 602 MW after 1 round, 404 MW after 10 and '
                 '20 MW after 200 rounds.'),
 'boost_curve': ('Does a smaller learning rate give a lower validation error, and at what cost?',
                 'Slightly: the minimum is 326 MW after 414 trees at rate 0.3 and 320 MW after 2,000 trees at rate 0.01, where the '
                 'curve is still falling. The cost is the number of trees; the training error goes to 4 MW at rate 0.3, so the '
                 'stopping point has to be chosen on the validation days.'),
 'mmh_lags': ('▶ moves the order L. From which order on does the global autoregression beat the local ones one step ahead?',
              'Only at L = 336, where local models overfit: one step ahead, the global MASE is 0.451 against 0.908 for the local '
              'models fitted to about 364 rows each, while at L = 48 the local models are better (0.430 against 0.508). The best '
              'global 48-step MASE is 0.908 at L = 504, the best local one 0.852 at L = 168.'),
 'mmh_coef': ('Which lags carry the largest coefficients of the global AR(336)?',
              'Lag 1 (0.664), then lag 24 (0.316) and lag 168 (0.193): the last hour, the same hour a day earlier and the same '
              'hour a week earlier. The daily and weekly seasonality is learned from the data; no seasonal period is given to '
              'the model.'),
 'm4_global': ('Does the global LightGBM with the MASE scale also lead on each half of the horizon?',
               'Over all 48 horizons its OWA is 0.500 against 0.562 for ARIMA and 0.614 for the global network of Chapter 2. On '
               'horizons 1–24 the window-mean scaling is marginally ahead (0.479 against 0.481, ARIMA 0.522); on horizons 25–48 '
               'the MASE scale leads (0.519 against 0.560, ARIMA 0.598). Without scaling the same model has OWA 1.610: the '
               'scaling of the series decides the result.'),
 'm5_data': ('▶ moves the threshold. How many products have no sale on more than half of the days?',
             '459 of the 823 products. Over all products and days 53.0% of the values are zeros, and the median product has '
             'no sale on 55.2% of the days; the department total is smooth and weekly.'),
 'm5_scores': ('Does the ranking of the models on the products agree with the ranking on the department total?',
               'No. On the 823 products the 28-day moving average has the lowest WRMSSE (0.942), before ETS (0.953) and the global '
               'LightGBM models (0.960 and 0.962). On the department total the global Tweedie model leads with RMSSE 0.392 '
               'against 0.444 for ETS and 0.822 for the moving average.'),
 'm5_items': ('Which model shows a weekly pattern in the forecasts of single products, and where does it come from?',
              'The global LightGBM: it learns the weekly pattern from all products through the weekday feature. ETS forecasts a '
              'smoother path because the weekly pattern is weak in one noisy series; for an intermittent product both give a '
              'small mean and neither reproduces the zeros and spikes.'),
 'shap_bar': ('▶ moves the target hour. Is y(T-168) the most important feature at every hour?',
              'Yes, at all 24 target hours, but its weight changes over the day: a mean |SHAP value| of 270 MW at 0:00, 609 MW '
              'at 12:00 and 818 MW at 19:00. Over all hours it leads with 510 MW, before y(T-48) (251 MW), the weekday (146 MW) '
              'and the hour (114 MW); the values rank contributions to the forecast and carry no causal meaning.'),
 'shap_waterfall': ('Why is the forecast for 1 May 2026, 12:00 too high even though the holiday indicator lowers it?',
                    'The forecast is 4704 MW against an actual load of 3742 MW. The holiday indicator contributes −459 MW and the low '
                    'load a week earlier (4290 MW) −636 MW, but one holiday indicator cannot tell Labour Day from other holidays. '
                    'The parts add up exactly to the forecast, starting from the base value of 6122 MW.'),
 'shap_dependence': ('Is the effect of the week-earlier load the same at every hour of the day?',
                     'No. The effect increases almost linearly with y(T-168), but below 4.5 GW the midday hours lie above the line: '
                     'the effect of the lag depends on the hour, an interaction that the tree ensemble learns without a seasonal '
                     'period in the specification.'),
}

TEXT_JS = r"""window.CH3_TEXT = {
  strategies: (d, o) => [
    `${o.n} forecast days (${d}), issued at 12:00 of the previous day: MAE recursive ${o.rec} MW, pooled direct ${o.pool} MW, direct ${o.dir} MW, seasonal naive (168) ${o.sn} MW`,
    `MASE: recursive ${o.mase[0]}, direct ${o.mase[1]}, pooled direct ${o.mase[2]}, seasonal naive ${o.mase[3]}`,
    `Recursive: ${o.h0} MW at 0:00, ${o.h12} MW at 12:00; pooled direct better than direct at ${o.better} of 24 hours`,
    o.all ? `Linear MIMO of Chapter 1 on the same days: ${o.mimo} MW; the recursive LightGBM is ${o.gain}% lower` : `Linear MIMO of Chapter 1 (all forecast days): ${o.mimo} MW`],
  features: (d, o) => [
    `${o.n} forecast days (${d}), ${o.nh} of them public holidays`,
    `MAE, all days: lags only ${o.all[0]}, + calendar ${o.all[1]}, + holidays ${o.all[2]}, + Fourier terms ${o.all[3]}, + rolling means ${o.all[4]} MW; lowest: ${o.best}`,
    `Holiday MAE from ${o.h0} MW (+ calendar) to ${o.h1} MW (+ holidays)`],
  fourier: (k, o) => [
    `Daily mean load, ${o.n} days of 2023 and 2024: R² = ${o.r1} (K = 1), ${o.r2} (K = 2), ${o.rk} (K = ${k})`,
    `K = ${k}: ${o.par} coefficients (a constant and ${k} sine-cosine pairs), fitted by least squares`],
  extrap: (h, o) => [
    `Horizon ${h} month${h > 1 ? 's' : ''} (to ${o.last}): index ${o.act}; level model ${o.lv}, log-difference model ${o.df}`,
    `MAE over the first ${h} month${h > 1 ? 's' : ''}: level ${o.maeL}, log differences ${o.maeD} index points`,
    `Largest forecast of the level model ${o.lvMax}; largest training value ${o.max}`],
  boostSteps: (r, o) => [
    `Mean distance to the weekly profile: ${o.d1} MW after 1 round, ${o.d10} MW after 10, ${o.dr} MW after ${r}`,
    `Starting value F0 = ${o.f0} GW, the mean load of 2024; learning rate 0.1, trees with 8 leaves`],
  boostCurve: (n, r, N) => [
    `${n} trees: validation MAE ${r.map(x => x.at + ' MW (rate ' + x.lr + ')').join(', ')}`,
    `Training MAE: ${r.map(x => x.tr + ' MW (rate ' + x.lr + ')').join(', ')}`,
    `Minimum up to ${n} trees: ${r.map(x => x.best + ' MW after ' + x.bi + ' trees (rate ' + x.lr + ')').join(', ')}`,
    `Training on the 364 days before 1 January 2025, validation from ${N.val_first} to ${N.val_last}`],
  mmh: (L, o) => [
    `L = ${L}: global AR, MASE ${o.g1} one step ahead and ${o.g48} at 48 steps, ${o.rows} training rows`,
    o.l1 ? `Local AR: MASE ${o.l1} one step ahead and ${o.l48} at 48 steps` : `Local AR: not fitted for orders above 336 (the short series have 700 observations)`,
    `Coefficients: ${o.pg} in the global model, ${o.pl} in the 414 local models together`],
  mmhCoef: (L, o) => [
    `Global AR(${L}): lag 1 ${o.c1}, lag 24 ${o.c24}${o.c168 ? ', lag 168 ' + o.c168 : ''}${o.c336 ? ', lag 336 ' + o.c336 : ''}`,
    `Sum of the lag coefficients ${o.sum}; intercept ${o.ic} (series divided by their MASE scale)`],
  m4global: (h, s, o) => [
    `${s ? o.n + ' series with ' + s + ' training hours' : 'All ' + o.n + ' series'}, ${h}: global LightGBM OWA ${o.lgb} (MASE scale), ${o.wm} (window mean), ${o.ns} (no scaling)`,
    `ARIMA ${o.arima}, global network of Chapter 2 ${o.net}, global linear AR(336) ${o.ar}; lowest: ${o.best}`,
    `Global LightGBM (MASE scale) beats ARIMA on ${o.share}% of these series; ${o.rows} training rows`],
  m5data: (z, o) => [
    `${o.above} of ${o.n} products have no sale on more than ${z}% of the days`,
    `Median product: ${o.med}% days without a sale; all products and days: ${o.all}% zeros`,
    `Daily sales from ${o.first}; smallest daily total ${o.minTot} units`],
  m5scores: (n, eq, o) => [
    `${n} largest products (${o.w}% of the revenue), ${eq ? 'equal weights' : 'revenue weights'}: lowest score ${o.best} (${o.bv})`,
    `Moving average ${o.ma}, ETS ${o.ets}, global LightGBM ${o.sq} (squared loss) and ${o.tw} (Tweedie), local LightGBM ${o.loc}`,
    `Department total: global Tweedie ${o.tTw}, ETS ${o.tEts}, moving average ${o.tMa}; evaluation days ${o.first} to ${o.last}`],
  m5item: (id, o) => `${id} (revenue rank ${o.rank}, ${o.zero}% zero days): RMSSE global Tweedie ${o.tw}, ETS ${o.ets}, moving average ${o.ma}; mean sales ${o.mt} in the evaluation days, ${o.mh} in the last 28 training days`,
  shapBar: (h, o) => [
    `${h < 0 ? 'All target hours' : 'Target hour ' + h + ':00'}: ${o.rows} rows of the last 91 training days (${o.first} to ${o.last}), ${o.n} features`,
    `Largest mean |SHAP value|: ${o.top.join(', ')}`,
    `y(T-168) ${o.w} MW, y(T-48) ${o.h48} MW, weekday ${o.wd} MW, hour ${o.hr} MW`],
  shapWaterfall: (h, o) => [
    `1 May 2026, ${h}:00: base value ${o.base} MW, forecast ${o.f} MW, actual load ${o.y} MW; a week earlier ${o.y168} MW`,
    `Largest contributions: ${o.top.join('; ')}; other features ${o.rest} MW`,
    `Base value plus the 36 contributions minus the forecast: ${o.check} MW`],
  shapDep: (f, o) => [
    `SHAP values of ${f} over ${o.n} rows: from ${o.lo} to ${o.hi} MW; least-squares slope ${o.sl} ${o.unit}`].concat(o.mid !== null ?
    [`Midday hours (10:00 to 14:00) with y(T-168) below 4.5 GW: ${o.mid} rows, on average ${o.midRes} MW from the line`] : []),
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
