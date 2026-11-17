"""Build the interactive page of Chapter 4 (probabilistic forecasting: quantiles, distributions and proper scoring rules):
interactive/ch4.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch4.js, data in interactive/ch4_data.js (Quantlets/Ch_04/export_interactive.py),
readout texts in interactive/ch4_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_04/export_interactive.py && python3 latex/build_interactive_ch4.py && python3 latex/build_web_lecture.py 4

Charts without a block: none of the 15 data charts is skipped. The quantile forecasts, the network laws, the sample paths and
the count laws come from the chapter's code (exported per month, day or product); the scores over a span of months, the
pinball losses, PIT and reliability, the expected scores, the simulated PIT histograms and the M5 weights are computed in the
browser. The TikZ roadmap and the photographs have no block.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 4
TEX = 'EN/Courses/chapter4_probabilistic_forecasting_scoring_rules'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_04'
NUM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Quantlets', 'Ch_04', 'ch4_numbers.json')))

# (anchor, chart file, section key), in the order of the slides
BLOCKS = [('fan', 'aits_ch4_fan', 'prob'),
          ('pinball', 'aits_ch4_pinball', 'pin'), ('crossing', 'aits_ch4_crossing', 'pin'),
          ('proper', 'aits_ch4_proper', 'proper'),
          ('gbr_pit', 'aits_ch4_gbr_pit', 'case'), ('gbr_scores', 'aits_ch4_gbr_scores', 'case'),
          ('load_scores', 'aits_ch4_load_scores', 'load'), ('load_pinball', 'aits_ch4_load_pinball', 'load'),
          ('load_pit', 'aits_ch4_load_pit', 'load'), ('load_reliability', 'aits_ch4_load_reliability', 'load'),
          ('load_hour', 'aits_ch4_load_hour', 'load'),
          ('m5_spl', 'aits_ch4_m5_spl', 'dist'), ('m5_pit', 'aits_ch4_m5_pit', 'dist'),
          ('paths_example', 'aits_ch4_paths_example', 'paths'), ('paths_scores', 'aits_ch4_paths_scores', 'paths')]

PFX = {'fan': 'fa', 'pinball': 'pb', 'crossing': 'cr', 'proper': 'pr', 'gbr_pit': 'gp', 'gbr_scores': 'gs',
       'load_scores': 'ls', 'load_pinball': 'lp', 'load_pit': 'lt', 'load_reliability': 'lr', 'load_hour': 'lh',
       'm5_spl': 'm5', 'm5_pit': 'mp', 'paths_example': 'pe', 'paths_scores': 'ps'}

SECTIONS = dict(prob='Probabilistic forecasts', pin='Quantiles and the pinball loss', proper='Proper scoring rules',
                case='Case study: calibration and sharpness', load='Probabilistic forecasts of the Romanian load',
                dist='Distributional outputs and count laws', paths='Sample paths and multivariate scores')

L = dict(h1='Chapter 4 · Probabilistic forecasting: quantiles, distributions and proper scoring rules',
         note='The slide of the lecture is on the left, the same figure on the right, computed in the browser from the same data '
              'and the same model outputs. The ▶ button moves one parameter of the figure step by step: the week shown, the '
              'quantile level, the last month scored, the standard deviation of the forecast, the number of simulated cases, '
              'the number of products scored or the forecast day.',
         src='Data: Romanian hourly electricity load, Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data; M5, store CA_1, '
             'department FOODS_3; the simulation design of Gneiting, Balabdaoui and Raftery (2007, Table 1). The quantile '
             'forecasts, the network laws, the sample paths and the count laws come from the code of the chapter; scores over a '
             'span of months, PIT and reliability, the expected scores and the M5 weights are computed in the browser.')

MONTHS = 23
WEEKS = [('0', 'Week from 5 October 2026'), ('1', 'Week from 12 January 2026'), ('2', 'Week from 6 April 2026'),
         ('3', 'Week from 13 July 2026')]
DAYS7 = [(str(i), d) for i, d in enumerate(['5 October 2026', '6 October 2026', '7 October 2026', '8 October 2026',
                                            '9 October 2026', '10 October 2026', '11 October 2026'])]


def endm(i, label='Last month scored (from January 2025)'):
    return slider(i, label, 0, MONTHS - 1, 1, MONTHS - 1)


def widgets():
    return {
     'fan': (select('fa-w', 'Week', WEEKS, '0') + select('fa-l', 'Widest interval shown', [('0', '90%'), ('2', '70%'), ('4', '50%')], '0')
             + play('fa'), charts('fa-c')),
     'pinball': (slider('pb-t', 'Additional quantile level', 0.05, 0.95, 0.05, 0.9) + play('pb'), charts('pb-a', 'pb-b')),
     'crossing': (endm('cr-e') + play('cr'), charts('cr-c')),
     'proper': (slider('pr-s', 'Forecast standard deviation s', 0.2, 3, 0.05, 1) + play('pr'), charts('pr-a', 'pr-b', 'pr-c', cls='three')),
     'gbr_pit': (slider('gp-n', 'Simulated cases', 100, 10000, 100, 10000) + select('gp-b', 'Bins', [('5', '5'), ('10', '10'), ('20', '20')], '10')
                 + play('gp'), charts('gp-0', 'gp-1', 'gp-2', 'gp-3')),
     'gbr_scores': (slider('gs-n', 'Simulated cases', 100, 10000, 100, 10000) + play('gs'), charts('gs-a', 'gs-b')),
     'load_scores': (endm('ls-e') + play('ls'), charts('ls-a', 'ls-b')),
     'load_pinball': (endm('lp-e') + play('lp'), charts('lp-c')),
     'load_pit': (endm('lt-e') + play('lt'), charts('lt-0', 'lt-1', 'lt-2', 'lt-3', 'lt-4', 'lt-5', cls='three')),
     'load_reliability': (endm('lr-e') + play('lr'), charts('lr-c')),
     'load_hour': (endm('lh-e') + play('lh'), charts('lh-c')),
     'm5_spl': (slider('m5-n', 'Products scored (largest by revenue)', 10, 823, 1, 823)
                + select('m5-w', 'Weights', [('0', 'Revenue weights (WSPL)'), ('1', 'Equal weights')], '0') + play('m5'),
                charts('m5-a', 'm5-b')),
     'm5_pit': (slider('mp-n', 'Products (largest by revenue)', 10, 823, 1, 823) + play('mp'), charts('mp-0', 'mp-1')),
     'paths_example': (select('pe-d', 'Forecast day', DAYS7, '0') + slider('pe-n', 'Paths shown', 5, 30, 5, 30) + play('pe'),
                       charts('pe-a', 'pe-b')),
     'paths_scores': (endm('ps-e') + play('ps'), charts('ps-a', 'ps-b', 'ps-c', cls='three')),
    }


def _qa():
    m = NUM['load']['m']
    G = NUM['gbr']['f']
    pa, m5, fan, cr, ins = NUM['paths'], NUM['m5'], NUM['fan'], NUM['crossing'], NUM['load']['insample']
    f = lambda x, d=0: f'{x:,.{d}f}'                                       # noqa: E731
    lg, qg, ng = m['LightGBM + past errors'], m['Quantile LightGBM'], m['Network, Gaussian output']
    return {
     'fan': ('Does the 90% interval of the week of 5 October 2026 cover the load as often as it should?',
             f"Less: {f(100 * fan['inside90'], 1)}% of the 168 hours fall inside, against 90% nominal; over all {NUM['load']['n_days']} "
             f"forecast days quantile LightGBM covers {f(100 * qg['cover90'], 1)}%. The width changes from {f(fan['width90_min'])} to "
             f"{f(fan['width90_max'])} MW within the week, but on average it is too narrow."),
     'pinball': ('▶ moves an extra level. Where is the expected pinball loss of the level 0.95 lowest?',
                 'At the 0.95 quantile of the gamma law, 4.74: the first-order condition F(q) = τ holds for every level, so each curve '
                 'has its minimum at its own quantile; the higher the level, the farther the minimum lies in the right tail.'),
     'crossing': ('Are the crossings of the quantile models a rare event?',
                  f"No: before sorting, {f(100 * cr['Quantile LightGBM']['share'], 1)}% of the quantile LightGBM forecasts and "
                  f"{f(100 * cr['Linear quantile regression']['share'], 1)}% of the linear ones contain at least one crossing. They are "
                  f"small ({f(cr['Quantile LightGBM']['size_mw'])} and {f(cr['Linear quantile regression']['size_mw'])} MW on average), "
                  f"and sorting lowers the CRPS of quantile LightGBM from {f(cr['Quantile LightGBM']['crps_unsorted'], 1)} to "
                  f"{f(cr['Quantile LightGBM']['crps_sorted'], 1)} MW."),
     'proper': ('▶ moves s. Which of the three expected scores is lowest at the true standard deviation s = 1?',
                f"The log score ({f(NUM['proper']['logs_at1'], 3)}) and the CRPS ({f(NUM['proper']['crps_at1'], 3)}), both proper. The "
                f"linear score keeps falling as s shrinks: {f(NUM['proper']['lin_at1'], 3)} at s = 1 and {f(NUM['proper']['lin_at02'], 3)} "
                'at s = 0.2, so it rewards a forecast that is too sharp.'),
     'gbr_pit': ('Which of the four forecasters has a PIT histogram that reveals it is not ideal?',
                 f"None: all four histograms are essentially flat (bin heights between {f(min(v['pit_min'] for v in G.values()), 2)} and "
                 f"{f(max(v['pit_max'] for v in G.values()), 2)} with 10,000 cases). A flat PIT "
                 'histogram is necessary for a calibrated forecast, but it cannot separate the ideal forecaster from the '
                 "climatological, unfocused and Hamill's forecasters."),
     'gbr_scores': ('Which score separates the four forecasters, and in which order?',
                    f"The CRPS: ideal {f(G['Ideal']['crps'], 3)}, Hamill's {f(G[chr(72) + 'amill' + chr(39) + 's']['crps'], 3)}, "
                    f"unfocused {f(G['Unfocused']['crps'], 3)}, climatological {f(G['Climatological']['crps'], 3)}. The ideal "
                    f"forecaster is also the sharpest (90% width {f(G['Ideal']['width90'], 2)} against {f(G['Climatological']['width90'], 2)})."),
     'load_scores': ('Which method has the lowest CRPS, and does it also cover the load at the nominal rate?',
                     f"LightGBM with the empirical quantiles of its past errors: CRPS {f(lg['crps'])} MW and {f(100 * lg['cover90'], 1)}% "
                     f"coverage of the 90% interval. Quantile LightGBM has a CRPS of {f(qg['crps'])} MW but covers only "
                     f"{f(100 * qg['cover90'], 1)}%: its intervals ({f(qg['width90'])} MW) are much narrower than those of the past "
                     f"errors ({f(lg['width90'])} MW). In its training window it covers {f(100 * ins['cover_in'], 1)}%."),
     'load_pinball': ('At which levels do the past errors beat quantile LightGBM?',
                      f"In the tails: at the level 0.05 the pinball loss of LightGBM with past errors is "
                      f"{f(lg['pinball'][0] / qg['pinball'][0], 2)} times that of quantile LightGBM, at 0.95 "
                      f"{f(lg['pinball'][-1] / qg['pinball'][-1], 2)} times; at the median the two are close "
                      f"({f(lg['pinball'][9] / qg['pinball'][9], 2)})."),
     'load_pit': ('What does the U-shape of the PIT histograms of the learned methods mean?',
                  f"That the forecast laws are too narrow: {f(100 * qg['pit_tails'], 1)}% of the observations fall outside the 90% "
                  f"interval of quantile LightGBM and {f(100 * ng['pit_tails'], 1)}% outside that of the Gaussian network, against "
                  f"{f(100 * lg['pit_tails'], 1)}% for LightGBM with past errors."),
     'load_reliability': ('Where do the learned quantiles lie relative to the diagonal?',
                          f"Too close to the median: {f(qg['reliab'][0], 2)} of the observations lie below the 0.05 quantile of "
                          f"quantile LightGBM and {f(qg['reliab'][-1], 2)} below its 0.95 quantile; for the past errors "
                          f"{f(lg['reliab'][0], 2)} and {f(lg['reliab'][-1], 2)}."),
     'load_hour': ('At which hour is the day-ahead load most uncertain?',
                   f"At midday: the CRPS of LightGBM with past errors rises from {f(lg['crps_hour'][3])} MW at 03:00 to "
                   f"{f(lg['crps_hour'][12])} MW at 12:00, when rooftop solar output, which no feature describes, moves the load."),
     'm5_spl': ('Does the better mean forecast also give the better count law?',
                f"No: around the 28-day mean the negative binomial reaches WSPL {f(m5['wspl']['Negative binomial around the 28-day mean'], 4)}, "
                f"around the global LightGBM mean {f(m5['wspl']['Negative binomial around LightGBM (Tweedie)'], 4)}. Around both "
                f"means the negative binomial beats Poisson ({f(m5['wspl']['Poisson around the 28-day mean'], 4)} and "
                f"{f(m5['wspl']['Poisson around LightGBM (Tweedie)'], 4)})."),
     'm5_pit': ('Which count law gives the flatter randomised PIT histogram?',
                f"The negative binomial: end bins {f(m5['pit']['Negative binomial around LightGBM (Tweedie)'][0], 2)} and "
                f"{f(m5['pit']['Negative binomial around LightGBM (Tweedie)'][-1], 2)}, against "
                f"{f(m5['pit']['Poisson around LightGBM (Tweedie)'][0], 2)} and {f(m5['pit']['Poisson around LightGBM (Tweedie)'][-1], 2)} "
                'for Poisson, whose variance equals the mean and is too small for the overdispersed sales.'),
     'paths_example': ('Do the two kinds of paths have different hourly quantiles?',
                       'Not in expectation: both draw each hour from the same past errors, so their marginal laws are the same. '
                       f"They differ in the joint law: whole-day paths keep the correlation of adjacent hours ({f(pa['corr_adjacent'], 2)}), "
                       'so a day that starts high stays high.'),
     'paths_scores': ('Why does the daily energy expose independent hours so clearly?',
                      f"Independent errors cancel in a sum: the 90% interval of the daily energy covers {f(100 * pa['cover_total']['ind'], 1)}% "
                      f"with independent hours and {f(100 * pa['cover_total']['day'], 1)}% with whole-day paths. The energy score "
                      f"({f(pa['es']['ind'])} against {f(pa['es']['day'])} MW) and the variogram score ({f(pa['vs']['ind'], 2)} against "
                      f"{f(pa['vs']['day'], 2)}) agree."),
    }


QA = _qa()

TEXT_JS = r"""window.CH4_TEXT = {
  fan: (w, iv, o) => [
    `Quantile LightGBM, week from ${w}: ${o.inside}% of the 168 hours inside the ${iv}`,
    `Width of the ${iv}: from ${o.wmin} to ${o.wmax} MW, mean ${o.wmean} MW`],
  pinball: (t, o) => [
    `Gamma law with shape 2 and scale 1 (mean 2): quantile of level ${t} = ${o.q}`,
    `Minimum of the expected pinball loss at q = ${o.arg} (grid step 0.01), value ${o.min}`,
    `An observation above the forecast costs ${o.w} times as much as one below it at this level`],
  crossing: (m, n, o) => [
    `${n} forecast days to ${m}: mean share of forecasts with a crossing, linear quantile regression ${o.ql}%, quantile LightGBM ${o.qg}%`,
    `Fewest crossings of the linear model at ${o.lo}:00`],
  proper: (s, o) => [
    `s = ${s}: log score ${o.log}, CRPS ${o.crps}, linear score ${o.lin}`,
    `At the truth, s = 1: log score ${o.log1}, CRPS ${o.crps1}, linear score ${o.lin1}`],
  gbrPit: (n, b, R) => [`${n} simulated cases, ${b} bins`].concat(R.map(r => `${r.nm}: bin heights from ${r.lo} to ${r.hi}`)),
  gbrScores: (n, R) => [`${n} simulated cases`].concat(R.map(r => `${r.nm}: mean CRPS ${r.crps}, mean width of the 90% interval ${r.w}`)),
  loadScores: (m, n, o) => [
    `${n} forecast days to ${m}: lowest CRPS ${o.best} (${o.bv} MW); LightGBM + past errors ${o.lg} MW, quantile LightGBM ${o.qg} MW`,
    `Coverage of the 90% interval: ${o.c.join(', ')}`,
    `Mean width of the 90% interval: past errors ${o.wl} MW, quantile LightGBM ${o.wq} MW`],
  loadPinball: (m, o) => [
    `To ${m}, LightGBM + past errors relative to quantile LightGBM: ${o.r05} at the level 0.05, ${o.r50} at 0.5, ${o.r95} at 0.95`,
    `Seasonal naive + past errors at the median: ${o.sn}`],
  loadPit: (m, R) => [`Share outside the 90% interval, to ${m}: ${R.join(', ')}`],
  loadRel: (m, R) => [`To ${m}, share below the 0.05 and 0.95 quantiles:`].concat(R.map(r => `${r.k}: ${r.a} and ${r.b}`)),
  loadHour: (m, o) => [
    `To ${m}, LightGBM + past errors: CRPS ${o.h3} MW at 03:00 and ${o.h12} MW at 12:00; peak at ${o.peak}:00`,
    `Quantile LightGBM at 03:00: ${o.q3} MW`],
  m5spl: (n, eq, o) => [
    `${n} largest products, ${eq ? 'equal weights' : 'revenue weights'}: lowest score ${o.best} (${o.bv})`,
    `Around the 28-day mean: Poisson ${o.pma}, negative binomial ${o.nma}; around LightGBM: Poisson ${o.p}, negative binomial ${o.nb}`],
  m5pit: (n, o) => [
    `${n} largest products, 28 test days: Poisson end bins ${o.p0} and ${o.p9}`,
    `Negative binomial end bins ${o.n0} and ${o.n9}`],
  pathsEx: (d, n, o) => [
    `${d}, ${n} paths of each kind; observed daily energy ${o.y} MWh`,
    `Standard deviation of the daily energy across the paths: independent hours ${o.sdi} MWh, whole-day paths ${o.sdd} MWh`,
    `Mean correlation of the errors of adjacent hours: ${o.corr}`],
  pathsScores: (m, n, o) => [
    `${n} forecast days to ${m}: energy score ${o.esi} (independent) against ${o.esd} MW (whole days)`,
    `Variogram score ${o.vsi} against ${o.vsd}`,
    `Coverage of the daily energy ${o.ci}% against ${o.cd}%; mean width ${o.wi} against ${o.wd} MWh`],
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
