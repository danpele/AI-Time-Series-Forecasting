"""Build the interactive page of Chapter 14 (forecasting in practice): interactive/ch14.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch14.js, data in interactive/ch14_data.js (Quantlets/Ch_14/export_interactive.py),
readout texts in interactive/ch14_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_14/export_interactive.py && python3 latex/build_interactive_ch14.py && python3 latex/build_web_lecture.py 14

Charts without a block: the photographs (Sydney, Monash, Walmart, Arrow, battery, data centre). The page reads the
tourism series and the RMSE of every reconciliation method by level and horizon, the M5 scores per product and per
demand class, the newsvendor costs, the daily battery profits and MAE of every price forecaster, the hourly prices,
forecasts and schedules of the last 60 days, the daily log MAE of the expert model and the seconds per forecast; it
computes percentage changes, demand classes, capture ratios, Kendall tau, Diebold-Mariano tests, CUSUM paths with
re-estimation of the reference, tracking signals and the energy of a year of forecasts. No forecast and no battery
schedule is recomputed in the browser.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 14
TEX = 'EN/Courses/chapter14_forecasting_in_practice'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_14'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
_s = open(os.path.join(ROOT, 'interactive', 'ch14_data.js'), encoding='utf-8').read()
DATA = json.loads(_s[_s.index('=') + 1:].strip().rstrip(';'))
NUM = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_14', 'ch14_numbers.json')))
FIRST_SECTION = "Today's question"

CANDIDATES = ['bat_frbe', 'tour_data', 'tour_levels', 'tour_horizon', 'tour_fm', 'm5_classes', 'm5_point', 'm5_prob',
              'm5_newsvendor', 'bat_day', 'bat_ro', 'bat_cum', 'mon_cusum', 'mon_test', 'cost_energy']


def _deck_blocks():
    """BLOCKS and SECTIONS from the deck: each chart at its position in the .tex, under the title of its section."""
    s = open(os.path.join(ROOT, TEX + '.tex'), encoding='utf-8').read()
    end = s.find(r'\section{References}')
    body = s[:end] if end > 0 else s
    secs = [(m.start(), m.group(1)) for m in re.finditer(r'\\section\{([^{}]*)\}', body)]
    found = []
    for a in CANDIDATES:
        m = re.search(r'includegraphics[^{]*\{aits_ch14_' + re.escape(a) + r'(\.\w+)?\}', body)
        if m is None:
            print(f'ch14: block {a} left out (chart aits_ch14_{a} not in the deck)')
            continue
        before = [t for p, t in secs if p < m.start()]
        found.append((m.start(), a, before[-1] if before else FIRST_SECTION))
    found.sort()
    key = lambda t: re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')[:40]      # noqa: E731
    return [(a, 'aits_ch14_' + a, key(t)) for _, a, t in found], {key(t): t.replace('--', '–') for _, _, t in found}


BLOCKS, SECTIONS = _deck_blocks()

PFX = {'bat_frbe': 'bf', 'tour_data': 'td', 'tour_levels': 'tl', 'tour_horizon': 'th', 'tour_fm': 'tf', 'm5_classes': 'mc',
       'm5_point': 'mp', 'm5_prob': 'mq', 'm5_newsvendor': 'nv', 'bat_day': 'bd', 'bat_ro': 'br', 'bat_cum': 'bc',
       'mon_cusum': 'cu', 'mon_test': 'mt', 'cost_energy': 'ce'}

L = dict(h1='Chapter 14 · Forecasting in practice: hierarchies, intermittent demand, decisions, monitoring and cost',
         note='The slide of the lecture is on the left, the same figure on the right, drawn in the browser from the same data. '
              'Australian domestic tourism (555 monthly series of visitor nights, 1998–2016) with ETS (exponential smoothing) '
              'and Chronos-2 base forecasts reconciled by bottom-up (BU), top-down (TD), ordinary and weighted least squares '
              '(OLS, WLSs, WLSv) and MinT(Shrink) (trace minimisation with a shrinkage covariance); 823 M5 products of one '
              'Walmart store with point, quantile and newsvendor scores (MASE, mean absolute scaled error; RMSSE, root mean '
              'squared scaled error; scaled pinball loss); a battery that trades on day-ahead price forecasts in Romania, '
              'France and Belgium; a CUSUM (cumulative sum) monitor and a tracking signal on the errors of a deployed price '
              'forecaster; the energy of a year of forecasts. The forecasts, the battery schedules and the run times come '
              'from the code of the chapter; the page recomputes the scores, classes, capture ratios, tests and monitors '
              'from them. The ▶ button moves one parameter of the figure step by step: the months of the test year, the '
              'state, the horizon, the level, the cut-off, the demand class, the quantile level, the critical fractile, the '
              'day, the threshold, the rolling window, the power draw.',
         src='Data: Australian domestic tourism, National Visitor Survey of Tourism Research Australia (as used by Wickramasuriya, '
             'Athanasopoulos and Hyndman 2019); M5 competition, Walmart store CA_1, department FOODS_3 (Makridakis, Spiliotis '
             'and Assimakopoulos 2022), with the DeepAR forecasts of Chapter 6; Romanian day-ahead price from ENTSO-E '
             'transparency data through Energy-Charts, 1 December 2025 – 12 December 2026, and since October 2019 for the '
             'monitor; French and Belgian day-ahead prices of 2016 (Lago et al. 2021) with the forecasts of Chapter 11; run '
             'times of Chapter 13 and of this chapter on one laptop; carbon intensity of Romanian electricity in 2025 (Ember '
             '2026, through Our World in Data).')

TO = DATA['tour']
STATES = list(TO['series'])
LVS = TO['levels']
HC = [('h1', 'h = 1'), ('h2', 'h = 2'), ('h3', 'h = 3'), ('h6', 'h = 6'), ('h12', 'h = 12'), ('1-6', 'Mean over h = 1–6'),
      ('1-12', 'Mean over h = 1–12')]
CLS = [('All', 'All 823 products'), ('Smooth', 'Smooth'), ('Erratic', 'Erratic'), ('Intermittent', 'Intermittent'), ('Lumpy', 'Lumpy')]
RO = DATA['bat']['ro']
RMON = sorted({d[:7] for d in RO['days']})
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November',
          'December']
EX = RO['last']['days'].index(RO['example'])


def widgets():
    lv = [(str(i), l.replace(' x ', ' × ')) for i, l in enumerate(LVS)]
    W = {
     'bat_frbe': (slider('bf-a', 'First month of 2016', 1, 12, 1, 1) + slider('bf-b', 'Last month of 2016', 1, 12, 1, 12) + play('bf'),
                  charts('bf-c')),
     'tour_data': (select('td-s', 'Area', [(s, s) for s in STATES], 'Australia') + play('td'), charts('td-c')),
     'tour_levels': (select('tl-h', 'Forecast horizon', HC, '1-12') + play('tl'), charts('tl-c')),
     'tour_horizon': (select('th-a', 'Level, left panel', lv, '0') + select('th-b', 'Level, right panel', lv, '7') + play('th'),
                      charts('th-c')),
     'tour_fm': (select('tf-h', 'Forecast horizon', HC, '1-12')
                 + select('tf-m', 'Forecasts shown', [('slide', 'As on the slide'), ('bu', 'With Chronos-2 bottom-up'),
                                                      ('ols', 'ETS and Chronos-2, base and OLS')], 'slide') + play('tf'), charts('tf-c')),
     'm5_classes': (slider('mc-a', 'Cut-off of ADI (days)', 1, 3, 0.02, 1.32) + slider('mc-v', 'Cut-off of CV²', 0.1, 1.5, 0.01, 0.49)
                    + play('mc'), charts('mc-c')),
     'm5_point': (select('mp-k', 'Demand class', CLS, 'All')
                  + select('mp-f', 'Point forecast of the networks', [('slide', 'As on the slide'),
                                                                      ('median', 'Median for both'), ('mean', 'Mean for both')], 'slide')
                  + play('mp'), charts('mp-c')),
     'm5_prob': (select('mq-q', 'Quantile level', [('avg', 'Mean of the nine deciles')] + [(f'{q / 10:.1f}', f'τ = {q / 10:.1f}') for q in range(1, 10)], 'avg')
                 + play('mq'), charts('mq-c')),
     'm5_newsvendor': (slider('nv-t', 'Critical fractile τ', 0.1, 0.9, 0.1, 0.9) + select('nv-k', 'Products', CLS, 'All')
                       + select('nv-p', 'Point forecasts used as orders', [('off', 'Not shown'), ('on', 'Shown (rounded)')], 'off')
                       + play('nv'), charts('nv-c')),
     'bat_day': (slider('bd-d', 'Day', 0, len(RO['last']['days']) - 1, 1, EX) + play('bd'), charts('bd-c')),
     'bat_ro': (slider('br-a', 'First month', 0, len(RMON) - 1, 1, 0) + slider('br-b', 'Last month', 0, len(RMON) - 1, 1, len(RMON) - 1)
                + play('br'), charts('br-c')),
     'bat_cum': (slider('bc-a', 'Start of the cumulation', 0, len(RMON) - 2, 1, 0) + play('bc'), charts('bc-c')),
     'mon_cusum': (slider('cu-k', 'Allowance k', 0.25, 1.5, 0.05, 0.5) + slider('cu-h', 'Threshold h', 2, 10, 0.5, 5)
                   + select('cu-r', 'After an alarm', [('yes', 'Re-estimate the reference'),
                                                       ('no', 'Keep the reference of 2020')], 'yes') + play('cu'), charts('cu-c')),
     'mon_test': (slider('mt-w', 'Rolling window', 7, 91, 7, 28) + slider('mt-g', 'Smoothing constant γ of the tracking signal', 0.02, 0.5, 0.01, 0.1)
                  + play('mt'), charts('mt-c')),
     'cost_energy': (slider('ce-p', 'Assumed power draw', 10, 300, 5, 40)
                     + select('ce-n', 'Series forecast once a day', [('1000', '1,000'), ('10000', '10,000'), ('30490', '30,490 (M5)'),
                                                                     ('100000', '100,000'), ('1000000', '1,000,000')], '30490')
                     + play('ce'), charts('ce-c')),
    }
    return {a: W[a] for a, _, _ in BLOCKS}


f = lambda x, d=0: f'{x:,.{d}f}'.replace('-', '−')                      # noqa: E731
s = lambda x, d=1: ('+' if x >= 0 else '') + f(x, d)                    # noqa: E731


def _qa():
    Q = {}
    B = NUM['bat']
    fr, be = B['frbe']['FR']['res'], B['frbe']['BE']['res']
    Q['bat_frbe'] = ('LightGBM has a lower MAE than the naive forecast in France. Does it earn more with the battery?',
                     f"No. In France LightGBM has MAE {f(fr['LightGBM']['mae'], 2)} EUR/MWh against {f(fr['Naive (Lago et al.)']['mae'], 2)} "
                     f"for the naive forecast, but captures {f(100 * fr['LightGBM']['capture'], 1)}% of the perfect-foresight profit against "
                     f"{f(100 * fr['Naive (Lago et al.)']['capture'], 1)}%; in Belgium {f(100 * be['LightGBM']['capture'], 1)}% against "
                     f"{f(100 * be['Naive (Lago et al.)']['capture'], 1)}%. The schedule depends on the order of the hours, and LightGBM "
                     f"flattens the daily shape. Across the seven forecasters the rankings by MAE and by profit still agree closely: "
                     f"Kendall τ {f(B['frbe']['FR']['tau_mae_profit'], 2)} in France, {f(B['frbe']['BE']['tau_mae_profit'], 2)} in Belgium.")
    H = NUM['hier']
    Q['tour_data'] = ('Which purpose of travel drives the seasonal pattern of the national total?',
                      f"Holiday travel: it has the summer peak in January that the total shows, while business and other travel are "
                      f"flatter. The total was {f(H['data']['total_2016'] / 1000, 1)} million visitor nights in 2016. At the bottom "
                      f"of the hierarchy, 304 series of region and purpose, {f(100 * H['data']['share_zero_bottom'], 1)}% of the months are zero.")
    P = H['pct']
    Q['tour_levels'] = ('MinT gains about 2% at the bottom level. Is a gain this small worth the effort?',
                        f"Yes: the reconciled forecasts add up at every level, and the gain is systematic below the top. MinT(Shrink) is "
                        f"best on {sum(v == 'MinT(Shrink)' for v in H['best_112'].values())} of 8 levels over horizons 1–12: regions "
                        f"{s(P['MinT(Shrink)']['Regions'][-1])}%, zones × purpose {s(P['MinT(Shrink)']['Zones x purpose'][-1])}%, "
                        f"bottom level {s(P['MinT(Shrink)']['Regions x purpose'][-1])}%; on the four purposes OLS is best "
                        f"({s(P['OLS']['Purpose'][-1])}%). Bottom-up loses at the top (Australia {s(P['BU']['Australia'][-1])}%), "
                        f"top-down below it (regions {s(P['TD']['Regions'][-1])}%). The cost is one matrix product per window.")
    Q['tour_horizon'] = ('Does reconciliation help at every horizon at the top level?',
                         f"No. For Australia MinT(Shrink) is {s(P['MinT(Shrink)']['Australia'][0])}% at h = 1 and "
                         f"{s(P['MinT(Shrink)']['Australia'][4])}% at h = 12; the total is hard to improve. At the bottom level it gains at "
                         f"every horizon ({s(P['MinT(Shrink)']['Regions x purpose'][0])}% at h = 1, {s(P['MinT(Shrink)']['Regions x purpose'][4])}% "
                         f"at h = 12), while top-down loses {f(P['TD']['Regions x purpose'][0], 1)}% at h = 1. The covariance estimate "
                         f"of the one-step errors is used for every horizon.")
    fm = H['fm']
    Q['tour_fm'] = ('Chronos-2 base forecasts are reconciled bottom-up. Why does the national total get worse by more than 80%?',
                    f"The Chronos-2 point forecasts are medians, and a sum of medians is not the median of the sum: Australia "
                    f"{s(fm['TSFM BU']['Australia'])}%. Reconciled with OLS the same base forecasts give Australia {s(fm['TSFM OLS']['Australia'])}%, "
                    f"regions {s(fm['TSFM OLS']['Regions'])}%, bottom level {s(fm['TSFM OLS']['Regions x purpose'])}%. WLSs trusts the "
                    f"bottom forecasts most: {s(fm['TSFM WLSs']['Australia'])}% at the top. The choice of base forecaster and the choice of "
                    f"reconciliation are separate questions.")
    M = NUM['m5']
    c = M['classes']
    Q['m5_classes'] = ('How sensitive is the share of intermittent products to the cut-offs of Syntetos, Boylan and Croston?',
                       f"With ADI 1.32 and CV² 0.49 the counts are intermittent {c['Intermittent']}, lumpy {c['Lumpy']}, smooth "
                       f"{c['Smooth']}, erratic {c['Erratic']}; median ADI {f(M['adi_median'], 2)} days, median CV² {f(M['cv2_median'], 2)}. "
                       'Many products lie close to both lines: with a CV² cut-off of 0.40 instead of 0.49, 195 products change class and lumpy '
                       '(395) becomes the largest class; with an ADI cut-off of 1.20, 66 products change class. The classes guide the choice '
                       'of method, they are not a property of the data.')
    pt = M['point']
    Q['m5_point'] = ('Croston beats TSB on MAE for a product that stopped selling a month before the origin. Which method is more useful for the next order?',
                     f"TSB: its probability of demand has decayed, so its forecast is low; Croston still forecasts the old rate, stock that "
                     f"will not sell. MAE over 28 days rewards any forecast near zero. Over all products the mean MASE is TSB "
                     f"{f(pt['TSB']['mase'], 3)}, Croston {f(pt['Croston']['mase'], 3)}, Chronos-3 base (median) {f(pt['Chronos-3 base (median)']['mase'], 3)}, "
                     f"zero forecast {f(pt['Zero']['mase'], 3)}. The median suits the absolute error and the mean the squared error: "
                     f"Chronos-2 median MASE {f(pt['Chronos-2 (median)']['mase'], 3)}, RMSSE {f(pt['Chronos-2 (median)']['rmsse'], 3)}; "
                     f"mean {f(pt['Chronos-2 (mean)']['mase'], 3)} and {f(pt['Chronos-2 (mean)']['rmsse'], 3)}.")
    pr = M['prob']
    Q['m5_prob'] = ('A foundation model gives a 0.9 quantile between 0 and 1 for the daily sales of a product. How many units should the store keep for a 90% service level?',
                    f"One unit, the smallest integer at or above the quantile; with zero units the service level is the probability of no "
                    f"demand. The continuous quantiles of the foundation models are an approximation, yet they score well: scaled pinball "
                    f"loss Chronos-3 base {f(pr['Chronos-3 base']['spl'], 3)}, TSB + NB {f(pr['TSB + NB']['spl'], 3)}, TSB + Poisson "
                    f"{f(pr['TSB + Poisson']['spl'], 3)}. Coverage of the 10%–90% interval: Chronos-2 {f(100 * pr['Chronos-2']['cov80'], 1)}%, "
                    f"Chronos-3 base {f(100 * pr['Chronos-3 base']['cov80'], 1)}%.")
    nv, nvp = M['newsvendor'], M['newsvendor_point']
    Q['m5_newsvendor'] = ('The TSB point forecast has a low MAE. Is it a good order at a critical fractile of 0.9?',
                          f"No. Used as the order it costs {f(nvp['TSB']['0.9'] / 1000, 1)} thousand USD over 28 days at τ = 0.9, against "
                          f"{f(nv['Chronos-3 base']['0.9'] / 1000, 1)} for the 0.9 quantile of Chronos-3 base and {f(nv['TSB + Poisson']['0.9'] / 1000, 1)} "
                          f"for the Poisson quantile around the TSB rate. The newsvendor cost is a pinball loss at τ = c_u / (c_u + c_o), so the "
                          f"order must be the τ-quantile; the Chronos-2 median costs {f(nvp['Chronos-2 (median)']['0.9'] / 1000, 1)}, its 0.9 "
                          f"quantile {f(nv['Chronos-2']['0.9'] / 1000, 1)}. Sales value of the period: {f(M['revenue_test'] / 1000, 0)} thousand USD.")
    ex = B['ro']['example']
    Q['bat_day'] = ('Both forecasts miss the evening peak by a wide margin. Why does the battery still earn most of the possible profit?',
                    f"The schedule needs only the order of the hours: both forecasts place the discharge in the expensive evening hours. "
                    f"On 3 December 2026 perfect foresight earns {f(ex['Perfect foresight'], 0)} EUR, the expert model {f(ex['Expert model'], 0)} "
                    f"EUR and Chronos-2 {f(ex['Chronos-2'], 0)} EUR. An error that shifts every hour equally costs nothing.")
    r = B['ro']['res']
    Q['bat_ro'] = ('Two forecasters have the same MAE. Which one is worth more to the battery operator?',
                   f"The one that ranks the hours correctly. In Romania the rankings by MAE and by profit agree closely (Kendall τ "
                   f"{f(B['ro']['tau_mae_profit'], 2)}): naive forecasts capture {f(100 * r['Daily naive']['capture'], 1)}% and "
                   f"{f(100 * r['Weekly naive']['capture'], 1)}%, the expert model {f(100 * r['Expert model']['capture'], 1)}%, the foundation "
                   f"models {f(100 * min(r[k]['capture'] for k in ('Chronos-2', 'Chronos-3 base', 'TimesFM-3', 'TiRex-2')), 1)}–"
                   f"{f(100 * max(r[k]['capture'] for k in ('Chronos-2', 'Chronos-3 base', 'TimesFM-3', 'TiRex-2')), 1)}% of "
                   f"{f(r['Perfect foresight']['profit'] / 1000, 1)} thousand EUR. Evaluate with the decision: simulate the schedule and "
                   'compute the realised profit.')
    dm = B['ro']['dm_vs_best_profit']
    Q['bat_cum'] = ('Chronos-3 base earns the most. Is it significantly better than Chronos-2?',
                    f"Not by this test. The daily profit difference against Chronos-3 base has mean {f(dm['Chronos-2']['dbar'], 2)} EUR per day for "
                    f"Chronos-2, HLN {f(dm['Chronos-2']['t'], 2)}, p = {f(dm['Chronos-2']['p'], 3)}; for the expert model {f(dm['Expert model']['dbar'], 2)} "
                    f"EUR, HLN {f(dm['Expert model']['t'], 2)}, p = {f(dm['Expert model']['p'], 3)}. Not significant means not separated from "
                    f"noise by this test, not equal. After {B['ro']['n_days']} days: perfect foresight {f(r['Perfect foresight']['profit'] / 1000, 1)}, "
                    f"Chronos-3 base {f(r['Chronos-3 base']['profit'] / 1000, 1)}, expert model {f(r['Expert model']['profit'] / 1000, 1)} thousand EUR.")
    mo = NUM['mon']
    ry = mo['recal']['alarms_by_year']
    Q['mon_cusum'] = ('A monitor raises no alarm for a year. Does this show that the forecaster is still good?',
                      f"No. The CUSUM watches the error level against its reference; a forecaster that was poor in the reference period stays "
                      f"poor. With k = 0.5, h = 5 and re-estimation after each alarm the first alarm comes on 12 February 2021, "
                      f"{mo['days_to_alarm']} days after the reference year, and there are {mo['recal']['n_alarms']} alarms ("
                      + ', '.join(f'{y}: {v}' for y, v in ry.items()) + f"); 2023 and 2025 have none although the mean daily MAE was "
                      f"{f(mo['mae_by_year']['2023'], 1)} and {f(mo['mae_by_year']['2025'], 1)} EUR/MWh against {f(mo['mae_ref'], 1)} in 2020. "
                      f"Keeping the reference of 2020 gives {mo['n_alarms']} alarms. Compare with a benchmark as well.")
    te = mo['test']
    Q['mon_test'] = ('The errors of both models rise at the end of 2026. Is one model failing?',
                     f"No: both rise at once, a change of the price process rather than of one model. Chronos-2 has the lower 28-day MAE on "
                     f"{f(100 * te['share_c2_better_28d'], 1)}% of the days; the tracking signal exceeds 0.5 in absolute value on "
                     f"{te['ts_days_above_05_expert']} days for the expert model and {te['ts_days_above_05_c2']} days for Chronos-2 (γ = 0.1). "
                     'The tracking signal detects bias, the CUSUM of the MAE detects a change of the error level.')
    co = NUM['cost']
    rw = co['rows']
    Q['cost_energy'] = ('A foundation model beats AutoETS by 3% in MASE and needs ten times its run time. When is it worth deploying?',
                        f"When the 3% changes decisions, and when the cost is small in absolute terms. For one forecast a day of 30,490 series, "
                        f"at an assumed 40 W, Chronos-2 needs {f(rw['Chronos-2']['year_kwh'], 1)} kWh per year and AutoETS "
                        f"{f(rw['AutoETS']['year_kwh'], 1)} kWh; LLMTime {f(rw['LLMTime (Qwen3-8B)']['year_kwh'], 0)} kWh and "
                        f"{f(rw['LLMTime (Qwen3-8B)']['year_kg'], 0)} kg CO₂e, {f(co['ratio_llm_chronos2'], 0)} times Chronos-2. Milliseconds "
                        'per series are negligible for a few thousand series, not for millions updated every hour.')
    return {a: Q.get(a, ('', '')) for a, _, _ in BLOCKS}


QA = _qa()

TEXT_JS = r"""window.CH14_TEXT = {
  frbe: (per, n, best, bm, bc, pf, lm, lc, nm, nc, blm, blc, bnm, bnc, tf, tb, topf, topb) => [`France, ${per}, ${n} days: lowest MAE ${best} ${bm} EUR/MWh, which captures ${bc}% of the perfect-foresight profit (${pf} thousand EUR); highest profit ${topf}`,
    `LightGBM: MAE ${lm}, ${lc}% of the profit; naive forecast (Lago et al.): MAE ${nm}, ${nc}%. Belgium: LightGBM ${blm} and ${blc}%, naive ${bnm} and ${bnc}%; highest profit ${topb}`,
    `Kendall τ between the ranking by MAE and the ranking by profit, seven forecasters: France ${tf}, Belgium ${tb}`],
  tour: (st, t16, sh, pk, pks, ylo, vlo, yhi, vhi) => [`${st}: ${t16} million visitor nights in 2016; shares by purpose in 2016: ${sh}`,
    `Month with the largest mean share of the annual total, 1998–2016: ${pk} (${pks}%)`, `Lowest annual total ${vlo} million (${ylo}), highest ${vhi} million (${yhi})`],
  levels: (c, mint, nm, best, bu0, bu4, td3, td7) => [`Change of the average RMSE of MinT(Shrink) against the ETS base forecasts, ${c}, 132 windows: ${mint}`,
    `Best method by level (${nm} of 8 levels MinT(Shrink)): ${best}`, `Bottom-up: Australia ${bu0}%, purposes ${bu4}%; top-down: regions ${td3}%, bottom level ${td7}%`],
  horizon: (a, b) => [a, b].map(r => `${r.l}: MinT(Shrink) ${r.m1}% at h = 1 and ${r.m12}% at h = 12, below the base at ${r.nb} of 12 horizons; bottom-up ${r.bu}% and top-down ${r.td}% at h = 1`),
  fm: (c, b0, b3, b7, o0, o3, o7, w0, u0, m7) => [`Change of the average RMSE against the ETS base forecasts, ${c}. Chronos-2 base: Australia ${b0}%, regions ${b3}%, bottom level ${b7}%`,
    `Chronos-2 reconciled with OLS: Australia ${o0}%, regions ${o3}%, bottom level ${o7}%; with WLSs: Australia ${w0}%; bottom-up of the medians: Australia ${u0}%`,
    `ETS with MinT(Shrink), bottom level: ${m7}%`],
  classes: (a, c, n, cnt, ma, mc, mv) => [`Cut-offs ADI ${a} days and CV² ${c}, ${n} products: ${cnt}`,
    `Median ADI ${ma} days, median CV² ${mc}`, mv ? `Products in a different class than with the cut-offs 1.32 and 0.49: ${mv}` : 'Same classes as with the cut-offs 1.32 and 0.49 of Syntetos, Boylan and Croston'],
  point: (c, n, wa, wr, bm, vbm, tsb, cro, zero, br, vbr, rtsb, c2mm, c2mr, c2am, c2ar) => [`Mean MASE over ${n} products (${c}), test period of 28 days, networks with the ${wa}: lowest ${bm} ${vbm}; TSB ${tsb}, Croston ${cro}, zero forecast ${zero}`,
    `Mean RMSSE, networks with the ${wr}: lowest ${br} ${vbr}; TSB ${rtsb}`, `Chronos-2 median: MASE ${c2mm}, RMSSE ${c2mr}; Chronos-2 mean: MASE ${c2am}, RMSSE ${c2ar}`],
  prob: (lab, n, all, best, cov) => [`Scaled pinball loss, ${lab}, all ${n} products, lowest first: ${all}`, `Lowest by demand class: ${best}`,
    `Share of outcomes inside the 10%–90% interval (nominal 80%), all products: ${cov}`],
  news: (t, g, n, best, vb, nb, po, tsb, c2m, c2a, c2q, rev) => [`Newsvendor cost over 28 days at τ = ${t}, ${g} products (${n}), order = integer τ-quantile: lowest ${best} ${vb} thousand USD; TSB + NB ${nb}, TSB + Poisson ${po}`,
    `Point forecast used as the order: TSB ${tsb}, Chronos-2 median ${c2m}, Chronos-2 mean ${c2a} thousand USD; Chronos-2 τ-quantile ${c2q}`].concat(rev ? [`Sales value of the test period: ${rev} thousand USD`] : []),
  day: (d, lo, hi, pf, ex, c2, pex, pc2, bex, bc2, rex, rc2, isEx) => [`${d}${isEx ? ' (the day of the slide)' : ''}: realised price from ${lo} to ${hi} EUR/MWh`,
    `Profit of the day at the realised prices: perfect foresight ${pf} EUR, expert model ${ex} EUR (${pex}%), Chronos-2 ${c2} EUR (${pc2}%)`,
    `Mean forecast error (forecast minus price): expert model ${bex}, Chronos-2 ${bc2} EUR/MWh; Spearman correlation of forecast and price over the 24 hours: ${rex} and ${rc2}`],
  ro: (w, n, caps, tau, best, bm, top, pf) => [`${w}, ${n} days: share of the perfect-foresight profit (${pf} thousand EUR) captured: ${caps}`,
    `Kendall τ between the ranking by MAE and the ranking by profit, seven forecasters: ${tau}`, `Lowest MAE: ${best} ${bm} EUR/MWh; highest profit: ${top}`],
  cum: (w, n, pf, list, best, dm) => [`${w}, ${n} days: perfect foresight ${pf} thousand EUR; ${list}`,
    `Diebold–Mariano tests (HLN correction) of the daily profit differences against ${best}: ${dm}`],
  cusum: (k, h, recal, first, dd, n, by, arl, src, m20, m22) => [first ? `k = ${k}, h = ${h}: first alarm on ${first}, ${dd} days after the end of the reference year 2020` : `k = ${k}, h = ${h}: no alarm`,
    `${n} alarms ${recal ? '(reference re-estimated on the last 364 days after each alarm)' : '(reference of 2020 kept)'}: ${by}`,
    `In-control average run length ARL₀ under N(0, 1): ${arl} days (${src === 'chapter' ? 'simulation of the chapter, 4,000 runs' : 'simulation in the browser, 2,000 runs, censored at 5,000 days'})`,
    `Mean daily MAE of the expert model: ${m20} EUR/MWh in 2020, ${m22} in 2022`],
  montest: (w, sh, n, g, ne, nc, me, mc, ae, ac, nd) => [`Chronos-2 has the lower ${w}-day MAE on ${sh}% of the ${n} days with a full window`,
    `Tracking signal with γ = ${g}: |TS| > 0.5 on ${ne} days for the expert model and ${nc} days for Chronos-2; largest |TS| ${me} and ${mc}`,
    `Mean daily MAE over the ${nd} days: expert model ${ae}, Chronos-2 ${ac} EUR/MWh`],
  cost: (P, n, lms, lkwh, lkg, cms, ckwh, ems, ekwh, r1, r2, tsb, ci) => [`One forecast a day for ${n} series during a year, at ${P} W: LLMTime ${lms} ms per forecast, ${lkwh} kWh and ${lkg} kg CO₂e at ${ci} g CO₂e per kWh`,
    `Chronos-2: ${cms} ms, ${ckwh} kWh; AutoETS: ${ems} ms, ${ekwh} kWh`, `LLMTime takes ${r1} times the seasonal naive and ${r2} times Chronos-2; TSB on M5: ${tsb} ms per product`],
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
