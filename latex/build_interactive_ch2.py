"""Build the interactive page of Chapter 2 (statistical benchmarks at scale and the M competitions): interactive/ch2.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch2.js, data in interactive/ch2_data.js (Quantlets/Ch_02/export_interactive.py),
readout texts in interactive/ch2_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_02/export_interactive.py && python3 latex/build_interactive_ch2.py && python3 latex/build_web_lecture.py 2

Charts without a block: none of the 17 data charts is skipped. The forecasts of ETS, ARIMA, the Theta variants and the
neural networks are exported from the chapter's code; sMAPE, MASE, OWA, combinations, seasonality tests, the
decomposition, the theta lines and the load scores are computed in the browser. The TikZ roadmap and the photographs have
no block.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 2
TEX = 'EN/Courses/chapter2_statistical_benchmarks_m_competitions'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_02'

# (anchor, chart file, section key), in the order of the slides
BLOCKS = [('scale', 'aits_ch2_competitions', 'm'), ('m4res', 'aits_ch2_m4_published', 'm'),
          ('ets-forms', 'aits_ch2_ets_selected', 'ets'), ('trend3', 'aits_ch2_ses_holt_damped', 'ets'),
          ('arima-orders', 'aits_ch2_arima_orders', 'arima'), ('ets-arima', 'aits_ch2_ets_arima', 'arima'),
          ('theta-lines', 'aits_ch2_theta_lines', 'theta'), ('theta-var', 'aits_ch2_theta_variants', 'theta'),
          ('comb', 'aits_ch2_comb_size', 'comb'), ('puzzle', 'aits_ch2_puzzle', 'comb'),
          ('m4data', 'aits_ch2_m4_hourly', 'case'), ('seas', 'aits_ch2_seasonality_test', 'case'),
          ('decomp', 'aits_ch2_decomposition', 'case'), ('repl', 'aits_ch2_m4_replication', 'case'),
          ('load', 'aits_ch2_load_bench', 'case'), ('load-hour', 'aits_ch2_load_horizon', 'case'),
          ('ml', 'aits_ch2_ml_local_global', 'ml')]

PFX = {'scale': 'sc', 'm4res': 'mr', 'ets-forms': 'ef', 'trend3': 't3', 'arima-orders': 'ao', 'ets-arima': 'ea',
       'theta-lines': 'tl', 'theta-var': 'tv', 'comb': 'cb', 'puzzle': 'pz', 'm4data': 'md', 'seas': 'ss', 'decomp': 'dc',
       'repl': 'rp', 'load': 'lb', 'load-hour': 'lh', 'ml': 'ml'}

SECTIONS = dict(m='The M competitions and empirical forecasting research', ets='Exponential smoothing at scale',
                arima='ARIMA at scale', theta='The Theta method', comb='Forecast combinations',
                case='Case study: the M4 benchmarks on M4 Hourly', ml='Early results of machine learning in forecasting competitions')

L = dict(h1='Chapter 2 · Statistical benchmarks at scale and the M competitions',
         note='The slide of the lecture is on the left, the same figure on the right, computed in the browser from the same data '
              'and the same forecasts. The ▶ button moves one parameter of the figure step by step: the quantity plotted, the '
              'set of series, the frequency of the official results, the example series, the number of orders shown, the '
              'horizons scored, the theta coefficient, the method left out of the combinations, the error correlation, the '
              'level of the seasonality test or the forecast days of the load backtest.',
         src='Data: M4 Hourly, 414 series, and the official benchmark forecasts (github.com/Mcompetitions/M4-methods); official '
             'M4 results ("Evaluation and Ranks.xlsx"); Romanian hourly electricity load, Energy-Charts (Fraunhofer ISE), ENTSO-E '
             'transparency data. The forecasts of the M4 benchmarks, of automatic ETS and ARIMA, of the Theta variants and of '
             'the neural networks come from the code of the chapter; sMAPE, MASE, OWA, combinations, the seasonality test, the '
             'decomposition, the theta lines and the load scores are computed in the browser.')

H3 = [('0', 'Horizons 1–48'), ('1', 'Horizons 1–24'), ('2', 'Horizons 25–48')]
EXS = [('0', 'H330'), ('1', 'H375'), ('2', 'H1'), ('3', 'H121'), ('4', 'H251'), ('5', 'H361')]
DAYS = [('0', 'All forecast days'), ('1', 'Monday to Friday'), ('2', 'Saturday and Sunday'), ('3', '2025'), ('4', '2026')]


def widgets():
    return {
     'scale': (select('sc-v', 'Quantity plotted', [('0', 'Number of series'), ('1', 'Methods or teams')], '0') + play('sc'), charts('sc-c')),
     'm4res': (select('mr-f', 'Series', [('Total', 'All 100,000 series'), ('Hourly', '414 hourly series')], 'Total') + play('mr'), charts('mr-c')),
     'ets-forms': (select('ef-s', 'Series', [('0', 'All 414'), ('700', '700 training hours'), ('960', '960 training hours')], '0')
                   + play('ef'), charts('ef-c')),
     'trend3': (select('t3-i', 'Series', EXS, '0') + play('t3'), charts('t3-c')),
     'arima-orders': (slider('ao-n', 'Orders shown', 5, 20, 1, 10)
                      + select('ao-s', 'Series', [('0', 'All 414'), ('700', '700 training hours'), ('960', '960 training hours')], '0')
                      + play('ao'), charts('ao-c')),
     'ets-arima': (select('ea-h', 'Horizons scored', H3, '0') + play('ea'), charts('ea-c')),
     'theta-lines': (slider('tl-t', 'Coefficient θ of the second theta line', 1, 5, 0.25, 2) + select('tl-i', 'Series', EXS, '1')
                     + play('tl'), charts('tl-c')),
     'theta-var': (select('tv-h', 'Horizons scored', H3, '0') + play('tv'), charts('tv-c')),
     'comb': (select('cb-x', 'Method left out of the pool', [('-1', 'None (all seven)')] +
                     [(str(i), k) for i, k in enumerate(['SES', 'Holt', 'Damped', 'Theta', 'ETS', 'ARIMA', 'sNaive'])], '-1')
              + play('cb'), charts('cb-c')),
     'puzzle': (slider('pz-r', 'Error correlation ρ', -0.2, 0.9, 0.1, 0.6) + play('pz'), charts('pz-c')),
     'm4data': (slider('md-a', 'Left series', 0, 413, 1, 0) + slider('md-b', 'Right series', 0, 413, 1, 120) + play('md'),
                charts('md-a-c', 'md-b-c')),
     'seas': (select('ss-z', 'Level of the test', [('1.282', '80% (z = 1.282)'), ('1.645', '90% (z = 1.645, M4)'),
                                                    ('1.96', '95% (z = 1.960)'), ('2.576', '99% (z = 2.576)')], '1.645')
              + play('ss'), charts('ss-c')),
     'decomp': (slider('dc-i', 'Series', 0, 413, 1, 120) + play('dc'), charts('dc-a', 'dc-b')),
     'repl': (select('rp-h', 'Horizons scored', H3, '0') + play('rp'), charts('rp-c')),
     'load': (select('lb-d', 'Forecast days', DAYS, '0') + play('lb'), charts('lb-c')),
     'load-hour': (select('lh-d', 'Forecast days', DAYS, '0') + play('lh'), charts('lh-c')),
     'ml': (select('ml-h', 'Horizons scored', H3, '0') + play('ml'), charts('ml-c')),
    }


QA = {
 'scale': ('By how many orders of magnitude did the number of series grow from Makridakis and Hibon (1979) to M4?',
           'About three: from 111 series to 100,000, a factor of 900 (log10 ≈ 2.95). The number of entries grew differently: '
           '24 methods in M1 and M3, 61 in M4, then 5,507 teams in M5 once the competition moved to Kaggle.'),
 'm4res': ('Which benchmarks beat Naive2 on all 100,000 series, and do they still beat it on the 414 hourly series?',
           'On all series every statistical benchmark has OWA below 1 (Comb 0.898, Theta 0.897, Damped 0.907, SES 0.975, Holt '
           '0.971), while MLP (1.642) and RNN (1.482) do not. On the hourly series the order changes: Theta 1.006, Damped '
           '1.141, Comb 1.556 and Holt 2.749 are all worse than Naive2, SES (0.990) is barely better, and MLP (0.921) beats it. '
           'A ranking on all series does not carry over to one frequency.'),
 'ets-forms': ('Does AICc select seasonal ETS forms more often for the long (960 hours) or the short (700 hours) series?',
               'For the long series: seasonality is dropped on 35 of 245 series with 960 hours, against 87 of 169 with 700 '
               'hours. With fewer observations the 24 initial seasonal states cost relatively more in the criterion; the '
               'most frequent form becomes ETS(A,N,N), a flat forecast (41 series).'),
 'trend3': ('On series H330, which of the three forms has the smallest AICc, and is it the one with the trend?',
            'SES (10663.2), against 10669.5 for Holt and 10669.3 for the damped trend. The estimated slope smoothing '
            'parameters are close to zero (β = 0.0006 and 0.0001) and do not improve the fit enough to pay their penalty. '
            'Across all 414 series the damped trend has the lowest sMAPE at h = 48 (18.08, against 18.12 for SES and 19.40 for '
            'Holt).'),
 'arima-orders': ('What share of the 414 series does the most frequent order, (2,0,0)(2,1,0), cover, and what do almost all '
                  'orders have in common?',
                  '18 series, 4.3%; the ten most frequent orders together cover 106 series. What they share is the seasonal '
                  'difference: D = 1 for 400 of 414 series, with seasonal AR or MA terms in 399. The selection is dispersed in '
                  'the short-run orders and almost unanimous on the seasonal structure.'),
 'ets-arima': ('Is the advantage of ARIMA over ETS larger in the first or in the second day of the horizon?',
               'In the first day: ARIMA has the lower sMAPE on 73.4% of the series for horizons 1–24 and on 66.9% for 25–48; '
               'the OWA is 0.522 against 0.767 and 0.598 against 0.836. The seasonal difference copies yesterday’s profile, '
               'which ages with the horizon; the errors of the two families stay strongly related (correlation of log sMAPE '
               '0.93–0.95).'),
 'theta-lines': ('▶ moves θ from 1 to 5. How does the slope of the forecast change?',
                 'It equals (1 − 1/θ) times the slope of the least-squares line: 0 at θ = 1, where the forecast is SES of the '
                 'data, half the slope (0.0077 per hour for H375) at θ = 2, the classic method, and 80% of it at θ = 5. A '
                 'larger θ gives line 0 more weight and the smoothed level less; the combination identity '
                 '(1 − 1/θ) Z(0) + (1/θ) Z(θ) = y holds for every θ.'),
 'theta-var': ('Does optimising θ help Theta more in the first or in the second day of the horizon?',
               'Slightly more in the second day: OWA 0.995 (OTM) against 1.011 (classic) for horizons 25–48, 0.989 against '
               '1.000 for 1–24. The gain is about 1%, far from ARIMA (0.522 and 0.598): the fixed seasonal indices, not θ, '
               'limit the Theta method on hourly data.'),
 'comb': ('▶ leaves one method at a time out of the pool. Without which method does no combination beat the best single '
          'method?',
          'Without ARIMA or without the seasonal naive. Without ARIMA the best single method is sNaive (OWA 0.627) and no '
          'combination beats it; without sNaive the best single method is ARIMA (0.562) and none beats it either. With both in '
          'the pool, ARIMA + sNaive reaches 0.558: the only gains over the best method come from combining the two members '
          'that copy the daily profile in different ways.'),
 'puzzle': ('▶ moves the error correlation ρ. Does the number of past errors at which the estimated weight beats equal '
            'weights depend on ρ?',
            'Yes. At ρ = 0.6 the estimated weight wins from T = 50 (optimal weight 0.671, a 3.0% gain). At ρ = 0.9 the '
            'optimal weight is 1.139, a negative weight on the second forecast, the gain is 9.4% and the estimate wins from '
            'T = 20; at ρ = 0 the optimal weight is 0.569, the gain 1.9%, and the estimate needs T = 100. The puzzle is about '
            'the size of the optimal gain relative to the estimation error, not about combinations in general.'),
 'm4data': ('▶ steps through the series. Do all M4 hourly series have the same level and the same daily shape?',
            'No. The levels range from tens to hundreds of thousands, and the daily profiles differ in shape and amplitude; '
            'some series also show weekly patterns or trends. All values are positive, so sMAPE and multiplicative models are '
            'defined; 169 series have 700 training hours and 245 have 960.'),
 'seas': ('Does the decision of the seasonality test change between the 80% and the 99% level?',
          'Hardly: 413 series are seasonal at the 80%, 90% and 95% levels and 411 at the 99% level. Most |r24| values are '
          'far above the critical limit, so the level of the test hardly matters on hourly data; the one series below the '
          'limit at 90% is not decomposed and is forecast without seasonal adjustment.'),
 'decomp': ('▶ steps through the series. Is the ratio between the largest and the smallest seasonal index similar across '
            'series?',
            'No. For H121 the indices run from 0.777 to 1.200, a ratio of 1.5; across the 414 series the ratio of the largest '
            'to the smallest index ranges from 1.01 to 126, with a median of 1.80. Each series gets its own 24 indices, '
            'estimated once from the whole training sample and shared by weekdays and weekends.'),
 'repl': ('Over which horizons is the gap between the replicated and the official Holt largest?',
          'Over horizons 25–48: OWA 1.065 replicated against 3.571 official, after 1.024 against 1.878 for horizons 1–24. The '
          'official fits with a steep slope extrapolate it for 48 hours, so their errors grow with the horizon; where nothing '
          'is optimised (Naive1, sNaive) the two columns coincide at every horizon.'),
 'load': ('▶ restricts the forecast days. Is there a subset of days on which an M4 benchmark beats the weekly seasonal '
          'naive?',
          'No. On Monday to Friday ARIMA comes closest (MASE 1.045 against 0.993), on Saturday and Sunday Naive2 and SES '
          'with m = 168 (1.305 against 0.785); in 2025 (ARIMA 1.188 against 0.949) and in 2026 (1.086 against 0.916) the '
          'weekly naive also wins. The weekend is where the level methods fail least and the weekly naive gains most.'),
 'load-hour': ('Which method has the lowest MAE at 00:00, the first hour of the target day, and why?',
               'The seasonal naive with lag 24 (194 MW), before ARIMA (208 MW) and the seasonal naive with lag 168 (220 MW). '
               'At 00:00 the value 24 hours earlier is already observed at the 12:00 issue time, so the lag-24 copy uses the '
               'most recent same-hour value; from 12:00 on it must reach back 48 hours.'),
 'ml': ('Is the ranking of the local network, the global network and ARIMA the same on the first and on the second day of '
        'the horizon?',
        'Yes. On both halves ARIMA is best (0.522 and 0.598), the global network trained on 200 series second (0.595 and '
        '0.602) and the local networks third (0.693 and 0.696). The global network gains on the second day relative to '
        'ARIMA: its 48 outputs are trained jointly on the windows of many series (31,875 for 200 series), while the seasonal '
        'difference of ARIMA ages with the horizon.'),
}

TEXT_JS = r"""window.CH2_TEXT = {
  scale: (v, o) => (v === 0 ? [
    `Series: ${o.mh} (Makridakis and Hibon 1979), ${o.m3} (M3), ${o.m4.toLocaleString('en')} (M4): ${o.ratio} orders of magnitude`,
    `M2 (29 series) and M6 (100 assets) were run in real time` ] : [
    `Entries: ${o.m1} methods in M1 and M3, ${o.m4m} in M4, ${o.m5t.toLocaleString('en')} teams in M5, ${o.m6} in M6`,
    `Makridakis and Hibon (1979) and M2 had no comparable count of entries`]),
  m4res: (f, o) => [
    `${f === 'Total' ? 'All 100,000 series' : '414 hourly series'}: Smyl ${o.top[0]}, FFORMA ${o.top[1]}, Pawlikowski et al. ${o.top[2]}`,
    `Theta ${o.theta}, Comb ${o.comb}, Holt ${o.holt}; MLP ${o.mlp}, RNN ${o.rnn}`,
    `Benchmarks with OWA below 1 (better than Naive2): ${o.below}`],
  etsForms: (s, o) => [
    `${s ? o.n + ' series with ' + s + ' training hours' : 'All ' + o.n + ' series'}: ${o.k} different forms; most frequent ${o.first} (${o.fn}), then ${o.second} (${o.sn})`,
    `Seasonality dropped on ${o.noSeas} series, ${o.flat} of them with a flat forecast, ETS(A,N,N) or ETS(M,N,N)`,
    `Trend in ${o.trend} series, damped in ${o.damped}; multiplicative error in ${o.mult}`],
  trend3: (id, o) => [
    `${id} (${o.n} hours), seasonally adjusted: SES α = ${o.a}; Holt α = ${o.ha}, β = ${o.hb}; damped α = ${o.da}, β = ${o.db}, φ = ${o.phi}`,
    `AICc: SES ${o.aicc[0]}, Holt ${o.aicc[1]}, damped ${o.aicc[2]}; smallest: ${o.best}`,
    `Forecast at h = 48: ${o.h48[0]}, ${o.h48[1]} and ${o.h48[2]}; last adjusted value ${o.last}`],
  arima: (s, k, o) => [
    `${s ? o.n + ' series with ' + s + ' training hours' : 'All ' + o.n + ' series'}: ${o.distinct} different orders; the ${k} shown cover ${o.share}% of the series`,
    `Most frequent: ${o.top} (${o.tn} series); median p + q: ${o.medpq}`,
    `D = 1 for ${o.D1} series, seasonal AR or MA terms in ${o.seasArma}; d = 0 for ${o.d0}, d = 1 for ${o.d1}`],
  etsArima: (h, o) => [
    `${h}: ARIMA has the lower sMAPE on ${o.better}% of the series; median ratio of sMAPE (ARIMA/ETS) ${o.ratio}`,
    `Correlation of log sMAPE: ${o.corr}; OWA: ARIMA ${o.owaA}, ETS ${o.owaE}`],
  theta: (id, th, o) => [
    `${id}: slope of theta line 0 ${o.B} per hour; SES of the second line with α = ${o.alpha} (estimated for θ = 2)`,
    `θ = ${th}: weights ${o.w0} on line 0 and ${o.w1} on the smoothed line; forecast slope ${o.slope} per hour`,
    `Forecast at h = 1: ${o.f1}; at h = 48: ${o.f48}`],
  thetaVar: (h, o) => [
    `OWA over ${h}: classic Theta ${o.o[0]}, STM ${o.o[1]}, OTM ${o.o[2]}, DOTM ${o.o[3]}`,
    `ARIMA over the same horizons: ${o.arima}`],
  comb: (ex, o) => [
    `${ex ? 'Pool without ' + ex : 'All seven methods'}: ${o.n} equal-weight combinations`,
    `Largest OWA: ${o.max1} (single methods), ${o.max2} (pairs), ${o.max4} (four methods); median ${o.med1}, ${o.med2} and ${o.medAll} (${o.kAll} methods)`,
    `Best single method: ${o.bestName} (${o.best1}); ${o.share}% of the combinations beat it; best overall: ${o.best} (${o.bestO})`],
  puzzle: (rho, o) => [
    `ρ = ${rho}: optimal weight ${o.wo}, ${o.gain}% lower MSE than equal weights`,
    `Estimated weight: ${o.t10}% ${+o.t10 >= 0 ? 'worse' : 'better'} than equal weights with T = 10; ${o.t500}% ${+o.t500 >= 0 ? 'better' : 'worse'} with T = 500`,
    `${o.cross ? 'The estimate beats equal weights from T = ' + o.cross : 'The estimate does not beat equal weights for any T up to 500'} (${o.reps.toLocaleString('en')} replications per T${o.exact ? ', as on the slide' : ', computed in the browser'})`],
  m4data: (a, b, o) => [
    `${a.id}: ${a.n} training hours, last two weeks between ${a.lo} and ${a.hi}`,
    `${b.id}: ${b.n} training hours, last two weeks between ${b.lo} and ${b.hi}`,
    `${o.n700} series with 700 and ${o.n960} with 960 training hours; 48 test hours each`],
  seas: (lv, z, o) => [
    `Level ${lv} (z = ${z}): ${o.n} of 414 series seasonal; not seasonal: ${o.no}`,
    `Smallest |r24|: ${o.minR}; largest critical limit at this level: ${o.maxLim}`],
  decomp: (id, o) => [
    `${id} (${o.n} training hours): seasonal indices from ${o.min} (position ${o.pmin}) to ${o.max} (position ${o.pmax})`,
    `${o.seas ? 'Seasonal by the 90% test: the benchmarks extrapolate the adjusted series' : 'Not seasonal by the 90% test: the benchmarks use the raw series'}`],
  repl: (h, hs, o) => [
    `OWA over ${h}, replication against official: Theta ${o.th[0]} and ${o.th[1]}, Holt ${o.holt[0]} and ${o.holt[1]}, Damped ${o.damp[0]} and ${o.damp[1]}, Comb ${o.comb[0]} and ${o.comb[1]}`,
    `ETS ${o.ets[0]} and ${o.ets[1]}, ARIMA ${o.arima[0]} and ${o.arima[1]}; seasonal naive ${o.sn}`,
    hs === 0 ? `Official column: published results (ETS and ARIMA from the official forecasts); forecasts within 1% of the official ones: SES ${o.agree.SES}, Theta ${o.agree.Theta}, Holt ${o.agree.Holt}, Damped ${o.agree.Damped} of 414 series`
             : `Official column: computed from the official forecasts (MLP: published total only); Naive1 and sNaive have the same forecasts in both columns`],
  load: (d, o) => [
    `${o.n} forecast days (${d}), issued at 12:00 of the previous day: seasonal naive (168) MASE ${o.sn}, MAE ${o.snMae} MW; lowest MASE: ${o.best}`,
    `Best M4 benchmark: ${o.bm4}, MASE ${o.bm4m}, MAE ${o.bm4a} MW; Theta ${o.tha} (m = 24) and ${o.thb} (m = 168); ETS ${o.ets}`,
    `Geometric mean of the daily MAE of Theta (m = 168) relative to the seasonal naive (168): ${o.gm}`],
  loadHour: (d, o) => [
    `${o.n} forecast days (${d}); 00:00: Theta (m = 168) ${o.th0} MW, seasonal naive (168) ${o.sn0} MW, seasonal naive (24) ${o.s24} MW, ARIMA ${o.ar0} MW`,
    `23:00: Theta (m = 168) ${o.th23} MW, seasonal naive (168) ${o.sn23} MW`,
    `Mean day-to-day change of the load at 11:00, the last observed hour: ${o.chg11}%; at 23:00: ${o.chg23}%`],
  ml: (h, o) => [
    `OWA over ${h}, global network trained on 10, 25, 50, 100, 200 and 414 series: ${o.g.join(', ')}`,
    `Local networks ${o.loc}, MLP benchmark ${o.mlp}, ARIMA ${o.arima}; ${o.first ? 'the global network beats the local ones from ' + o.first + ' series' : 'the global network does not beat the local ones'}`,
    `Training windows of the global network: ${o.w10.toLocaleString('en')} (10 series) to ${o.w414.toLocaleString('en')} (414 series)`],
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
