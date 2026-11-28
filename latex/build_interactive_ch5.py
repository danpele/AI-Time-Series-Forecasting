"""Build the interactive page of Chapter 5 (conformal prediction for time series): interactive/ch5.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch5.js, data in interactive/ch5_data.js (Quantlets/Ch_05/export_interactive.py),
readout texts in interactive/ch5_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_05/export_interactive.py && python3 latex/build_interactive_ch5.py && python3 latex/build_web_lecture.py 5

Charts without a block: none of the 17 data charts is skipped. The scores of the models (quantile LightGBM, the expert
model of the price, the GARCH(1,1) fits, the foundation models, the pooled LightGBM), the EnbPI runs and the thresholds of
the conformal PID controller come from the chapter's code; the split, rolling, weighted, ACI, quantile-tracking and CQR
thresholds are recomputed in the browser from the scores, each from the scores known at the issue of the forecast. The
photographs have no block.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 5
TEX = 'EN/Courses/chapter5_conformal_prediction_time_series'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_05'
NUM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Quantlets', 'Ch_05', 'ch5_numbers.json')))

# (anchor, chart file, section key), in the order of the slides
BLOCKS = [('split', 'aits_ch5_split', 'split'),
          ('drift', 'aits_ch5_drift', 'exch'), ('scores_year', 'aits_ch5_scores_year', 'exch'), ('weighted', 'aits_ch5_weighted', 'exch'),
          ('enbpi', 'aits_ch5_enbpi', 'enbpi'), ('enbpi_local', 'aits_ch5_enbpi_local', 'enbpi'),
          ('aci', 'aits_ch5_aci', 'aci'), ('aci_alpha', 'aits_ch5_aci_alpha', 'aci'), ('gamma', 'aits_ch5_gamma', 'aci'),
          ('pid', 'aits_ch5_pid', 'pid'),
          ('compare_price', 'aits_ch5_compare_price', 'ro'), ('local', 'aits_ch5_local', 'ro'),
          ('regime', 'aits_ch5_regime', 'ro'),
          ('de_drift', 'aits_ch5_de_drift', 'de'), ('de_compare', 'aits_ch5_de_compare', 'de'), ('de_local', 'aits_ch5_de_local', 'de'),
          ('compare_load', 'aits_ch5_compare_load', 'fm'), ('fm_hour', 'aits_ch5_fm_hour', 'fm'), ('fm_cover', 'aits_ch5_fm_cover', 'fm'),
          ('mini', 'aits_ch5_mini', 'disc')]

PFX = {'split': 'sp', 'drift': 'dr', 'scores_year': 'sy', 'weighted': 'we', 'enbpi': 'en', 'enbpi_local': 'el', 'aci': 'ac',
       'aci_alpha': 'aa', 'gamma': 'ga', 'pid': 'pi', 'compare_price': 'cp', 'local': 'lo', 'regime': 'rg', 'de_drift': 'gd', 'de_compare': 'gc', 'de_local': 'gl', 'compare_load': 'cl',
       'fm_hour': 'fh', 'fm_cover': 'fc', 'mini': 'mi'}

SECTIONS = dict(split='Split conformal prediction', exch='Exchangeability and its failure', enbpi='Case study: EnbPI',
                aci='Case study: adaptive conformal inference', pid='Quantile tracking and conformal PID control',
                ro='Case study: Romanian day-ahead prices', de='Case study: German–Luxembourg day-ahead prices',
                fm='Day-ahead load and foundation-model quantiles',
                disc='AI for scientific discovery')

L = dict(h1='Chapter 5 · Conformal prediction for time series',
         note='The slide of the lecture is on the left, the same figure on the right, computed in the browser from the scores '
              'of the same models. The ▶ button moves one parameter of the figure step by step: the size of the calibration '
              'set, the calibration year, the hour of the day, the decay of the weights, the target coverage, the window of '
              'the local coverage, the step size of adaptive conformal inference, the step of quantile tracking, the test '
              'year or the length of the calibration window.',
         src='Data: Romanian day-ahead electricity prices and Romanian hourly electricity load, Energy-Charts (Fraunhofer ISE), ENTSO-E '
             'transparency data; day-ahead prices of the bidding zone Germany-Luxembourg, Energy-Charts, Bundesnetzagentur | SMARD.de; ENTSO-E '
             'transparency data; daily open prices of NVIDIA and Bitcoin, EODHD. The forecasts and scores of the models, the '
             'EnbPI runs and the thresholds of the conformal PID controller come from the code of the chapter; the split, '
             'rolling, weighted, ACI, quantile-tracking and CQR thresholds are computed in the browser from the scores known '
             'at the issue of each forecast.')

HOURS = [(str(h), f'{h:02d}:00') for h in range(24)]
GAMMAS = [(str(v), str(v)) for v in (0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1)]
FMW = [(str(v), str(v)) for v in (7, 14, 28, 56, 91, 182)]
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def stack(*ids):
    """Two charts one above the other, as on the slide."""
    return ('<div class="charts" style="grid-template-columns:1fr">'
            + ''.join(f'<div class="chart" id="{i}" style="height:250px"></div>' for i in ids) + '</div>')


def widgets():
    return {
     'split': (slider('sp-n', 'Calibration days', 28, 364, 7, 182) + play('sp'), charts('sp-a', 'sp-b')),
     'drift': (select('dr-y', 'Calibration year', [(str(y), str(y)) for y in range(2020, 2025)], '2020') + play('dr'), stack('dr-a', 'dr-b')),
     'scores_year': (select('sy-h', 'Hours', [('-1', 'All hours')] + HOURS, '-1') + slider('sy-q', 'Quantile level', 0.5, 0.99, 0.01, 0.9)
                     + play('sy'), charts('sy-a', 'sy-b')),
     'weighted': (select('we-r', 'Decay ρ of the weights', [(str(v), str(v)) for v in (0.85, 0.95, 0.98, 0.99, 0.995, 0.999)], '0.99')
                  + play('we'), stack('we-a', 'we-b')),
     'enbpi': (select('en-l', 'Target coverage', [(str(i), f'{v}%') for i, v in enumerate((75, 80, 85, 90, 95))], '3')
               + slider('en-t', 'Trials averaged', 1, 10, 1, 10) + play('en'), charts('en-a', 'en-b')),
     'enbpi_local': (slider('el-w', 'Window of the local coverage (days)', 7, 60, 1, 30) + play('el'), charts('el-c')),
     'aci': (slider('ac-g', 'Step size γ', 0, 0.03, 0.001, 0.005) + play('ac'), charts('ac-0', 'ac-1')),
     'aci_alpha': (slider('aa-g', 'Step size γ', 0, 0.03, 0.001, 0.005) + play('aa'), charts('aa-0', 'aa-1')),
     'gamma': (select('ga-g', 'Additional step size γ', GAMMAS, '0.005') + select('ga-h', 'Hour of the level α<sub>t</sub>', HOURS, '12')
               + play('ga'), charts('ga-a', 'ga-b')),
     'pid': (select('pi-h', 'Hour', HOURS, '18') + slider('pi-e', 'Step η of quantile tracking, as a share of the largest calibration score', 0.01, 0.2, 0.01, 0.05)
             + play('pi'), charts('pi-c')),
     'de_drift': (slider('gd-w', 'Window of the local coverage (days)', 30, 180, 10, 90) + play('gd'), stack('gd-a', 'gd-b')),
     'de_compare': (select('gc-y', 'Test period', [('0', '2021 to 2026')] + [(str(y), str(y)) for y in range(2021, 2027)], '0')
                    + play('gc'), charts('gc-a', 'gc-b')),
     'de_local': (slider('gl-w', 'Window of the local coverage (days)', 30, 180, 10, 90) + play('gl'), charts('gl-c')),
     'compare_price': (select('cp-y', 'Test period', [('0', '2021 to 2026')] + [(str(y), str(y)) for y in range(2021, 2027)], '0')
                       + play('cp'), charts('cp-a', 'cp-b')),
     'local': (slider('lo-w', 'Window of the local coverage (days)', 30, 180, 10, 90) + play('lo'), charts('lo-c')),
     'regime': (slider('rg-k', 'Days in the recent mean score', 1, 28, 1, 7) + play('rg'), charts('rg-c')),
     'compare_load': (select('cl-w', 'Rolling calibration window (days)', [(str(v), str(v)) for v in (28, 56, 91, 182, 364)], '364')
                      + play('cl'), charts('cl-a', 'cl-b')),
     'fm_hour': (select('fh-w', 'Calibration window (days)', FMW, '91') + play('fh'), charts('fh-a', 'fh-b')),
     'fm_cover': (select('fc-w', 'Calibration window (days)', FMW, '91')
                  + select('fc-m', 'Calibration', [('cqr', 'Rolling CQR'), ('aci', 'ACI on the same window')], 'cqr')
                  + select('fc-p', 'Forecast days', [('all', 'From 2 April 2025'), ('after', 'From 1 November 2025')], 'all')
                  + play('fc'), charts('fc-a', 'fc-b')),
     'mini': (select('mi-g', 'Step size γ of ACI', GAMMAS, '0.005') + play('mi'), charts('mi-c')),
    }


def _qa():
    f = lambda x, d=0: f'{x:,.{d}f}'                                       # noqa: E731
    p = lambda x, d=1: f'{100 * x:.{d}f}%'                                 # noqa: E731
    sp, dr, we, en, ac, ga, pi = NUM['split'], NUM['drift'], NUM['weighted'], NUM['enbpi'], NUM['aci'], NUM['gamma'], NUM['pid']
    de = NUM['de']
    cp, cl, lp, fm, mi = NUM['compare']['price'], NUM['compare']['load'], NUM['compare']['load_pooled'], NUM['fm']['m'], NUM['mini']
    em, nv, bt = en['m'], ac['NVIDIA'], ac['Bitcoin']
    return {
     'split': ('The calibrated interval is almost twice as wide as the raw one. Is it the better interval forecast?',
               f"Yes, by the interval score: {f(sp['is_cqr'])} MW against {f(sp['is_raw'])} MW. The raw interval covers "
               f"{p(sp['cover_raw'])} of the test hours with a mean width of {f(sp['width_raw'])} MW; after each bound is moved "
               f"outwards by {f(sp['qhat'])} MW the interval covers {p(sp['cover_cqr'])} with a mean width of {f(sp['width_cqr'])} MW."),
     'drift': ('The interval is calibrated once, on 2020. Does its coverage return to 90% after the energy crisis?',
               f"No: it covers {p(dr['year']['2021']['cover'])} in 2021, {p(dr['year']['2022']['cover'])} in 2022, "
               f"{p(dr['year']['2024']['cover'])} in 2024 and {p(dr['year']['2026']['cover'])} in 2026; the lowest 90-day window, "
               f"around 15 August 2022, has {p(dr['local_min'])}. The thresholds, between {f(dr['qhat_min'], 1)} and "
               f"{f(dr['qhat_max'], 1)} EUR/MWh by hour, describe the errors of 2020 only."),
     'scores_year': ('Which two properties of the scores contradict exchangeability?',
                     f"Their law changes and they are dependent. The 0.9 quantile of the absolute error rises from {f(dr['q90']['2020'])} "
                     f"EUR/MWh in 2020 to {f(dr['q90']['2022'])} in 2022, a factor of {f(dr['q90']['2022'] / dr['q90']['2020'], 1)}; the "
                     f"daily mean score has autocorrelation {f(dr['acf1'], 2)} at lag 1 and {f(dr['acf7'], 2)} at lag 7, against a band of "
                     f"±{f(dr['acf_band'], 2)} for an independent series."),
     'weighted': ('A smaller ρ forgets old scores faster. Why not take ρ = 0.85 for electricity prices?',
                  'The weights then sum to less than ρ/(1 − ρ) = 5.7, so the new case has a mass above 0.15 at +∞ and the scores carry '
                  'less than 0.9 of the mass: the 90% quantile is infinite on every day. The same holds for every ρ up to 0.9, where '
                  'the weights sum to less than 9. With ρ = 0.99 the weighted calibration covers '
                  f"{p(we['Weighted']['all']['cover'])} over 2021 to 2026, against {p(we['Rolling window']['all']['cover'])} for the "
                  f"rolling window and {p(we['Split conformal']['all']['cover'])} for the fixed calibration set; in 2021 it covers "
                  f"{p(we['Weighted']['2021']['cover'])}, the rolling window {p(we['Rolling window']['2021']['cover'])}."),
     'enbpi': ('At the 90% target, which method stays close to the target, and what decides the width?',
               f"EnbPI: {p(em['EnbPI, ridge']['cover90'])} with ridge and {p(em['EnbPI, random forest']['cover90'])} with the random "
               f"forest, against {p(em['Split conformal, ridge']['cover90'])} and {p(em['Split conformal, random forest']['cover90'])} "
               'for split conformal prediction, which fits on half of the training hours and never updates. The width depends on the '
               f"model: {f(em['EnbPI, ridge']['width90'])} MW for ridge and {f(em['EnbPI, random forest']['width90'])} MW for the "
               'random forest.'),
     'enbpi_local': ('Does EnbPI keep its coverage in every window of 30 days?',
                     f"With ridge it stays between {p(em['EnbPI, ridge']['local_min'])} and {p(em['EnbPI, ridge']['local_max'])}. With "
                     f"the random forest, whose mean absolute error is {f(en['mae']['Random forest'])} MW against "
                     f"{f(en['mae']['Ridge'])} MW for ridge, it moves between {p(em['EnbPI, random forest']['local_min'])} and "
                     f"{p(em['EnbPI, random forest']['local_max'])}: the sliding residuals repair the average coverage, single months "
                     'still deviate when the model misses the seasonal level.'),
     'aci': ('On NVIDIA the fixed level and ACI have nearly the same overall coverage. Where do they differ?',
             f"In the local coverage. Overall the fixed level covers {p(nv['cover_fixed'])} and ACI {p(nv['cover_aci'])}; over windows "
             f"of 500 days the fixed level moves between {p(nv['local_min_fixed'])} and {p(nv['local_max_fixed'])}, ACI between "
             f"{p(nv['local_min_aci'])} and {p(nv['local_max_aci'])}, within the range of an independent Bernoulli sequence "
             f"({p(nv['local_min_bern'])} to {p(nv['local_max_bern'])})."),
     'aci_alpha': ('What does a level α<sub>t</sub> below 0.1 say about the stored scores?',
                   'That their 0.9 quantile was too small: after misses ACI lowers the level and takes a higher quantile of the stored '
                   f"scores. On NVIDIA the level moves between {f(nv['alpha_min'], 3)} and {f(nv['alpha_max'], 3)}, on Bitcoin between "
                   f"{f(bt['alpha_min'], 3)} and {f(bt['alpha_max'], 3)}; it never reaches zero, so no interval is infinite."),
     'gamma': ('The bound on the long-run coverage gap decreases with γ. Why not choose γ = 0.05?',
               f"The lowest 90-day coverage rises from {p(ga['0.0005']['local_min'])} (γ = 0.0005) to {p(ga['0.005']['local_min'])} "
               f"(γ = 0.005) and {p(ga['0.05']['local_min'])} (γ = 0.05), but with γ = 0.05 the level swings between "
               f"{f(ga['0.05']['alpha_min'], 3).replace('-', '−')} and {f(ga['0.05']['alpha_max'], 2)} and {p(ga['0.05']['inf'])} of the "
               'intervals are infinite.'),
     'pid': ('Which threshold stays closest to the scores during the crisis, at a similar coverage?',
             f"That of the conformal PID controller: median threshold {f(pi['Conformal PID']['q_median'])} EUR/MWh against "
             f"{f(pi['Quantile tracking']['q_median'])} for quantile tracking, with coverage {p(pi['Conformal PID']['cover'])} and "
             f"{p(pi['Quantile tracking']['cover'])}. The rolling quantile lags behind the scores ({p(pi['Rolling window']['cover'])}); "
             f"ACI jumps to high quantiles of the stored scores (largest threshold {f(pi['ACI']['q_max'])} EUR/MWh, coverage "
             f"{p(pi['ACI']['cover'])})."),
     'de_drift': ('Does the interval calibrated on 2020 fail on the German prices as it did on the Romanian ones?',
                  f"Yes. It covers {p(de['m']['Split conformal']['cover'])} of the hours from 2021 to 2026 (Romania "
                  f"{p(de['ro']['m']['Split conformal']['cover'])}) and {p(de['m']['Split conformal']['year']['2022'])} in 2022; the 0.9 quantile "
                  f"of the errors rose from {f(de['q90']['2020'])} EUR/MWh in 2020 to {f(de['q90']['2022'])} in 2022."),
     'de_compare': ('Is the ranking of the methods on the German prices the same as on the Romanian prices?',
                    f"Yes. ACI covers {p(de['m']['ACI']['cover'])} (Romania {p(de['ro']['m']['ACI']['cover'])}), the PID controller "
                    f"{p(de['m']['Conformal PID']['cover'])} ({p(de['ro']['m']['Conformal PID']['cover'])}), the rolling window "
                    f"{p(de['m']['Rolling window']['cover'])} ({p(de['ro']['m']['Rolling window']['cover'])}) and split conformal "
                    f"{p(de['m']['Split conformal']['cover'])} ({p(de['ro']['m']['Split conformal']['cover'])}). The intervals are narrower: "
                    f"{f(de['m']['ACI']['width'])} against {f(de['ro']['m']['ACI']['width'])} EUR/MWh for ACI."),
     'de_local': ('When is the coverage of ACI lowest in each market?',
                  f"On the German prices at the start of the crisis: {p(de['m']['ACI']['local_min'])} in the 90-day window around "
                  f"{MONTHS[int(de['m']['ACI']['local_min_day'][5:7]) - 1]} {de['m']['ACI']['local_min_day'][:4]}. On the Romanian prices the lowest "
                  f"window, {p(de['ro']['m']['ACI']['local_min'])}, lies around {MONTHS[int(de['ro']['m']['ACI']['local_min_day'][5:7]) - 1]} "
                  f"{de['ro']['m']['ACI']['local_min_day'][:4]}."),
     'compare_price': ('Which methods reach the 90% target on the prices, and at what width?',
                       f"The feedback methods and the weighted calibration: ACI {p(cp['ACI']['cover'])}, quantile tracking "
                       f"{p(cp['Quantile tracking']['cover'])}, conformal PID {p(cp['Conformal PID']['cover'])}, weighted "
                       f"{p(cp['Weighted']['cover'])}, with mean widths from {f(cp['Conformal PID']['width'])} to {f(cp['ACI']['width'])} "
                       f"EUR/MWh. The rolling window covers {p(cp['Rolling window']['cover'])}, EnbPI without refit "
                       f"{p(cp['EnbPI']['cover'])}, split conformal {p(cp['Split conformal']['cover'])}."),
     'local': ('Do the feedback methods keep the coverage at the start of the crisis?',
               f"They dip as well, but less: the lowest 90-day window has {p(cp['ACI']['local_min'])} for ACI, "
               f"{p(cp['Conformal PID']['local_min'])} for the PID controller and {p(cp['Quantile tracking']['local_min'])} for quantile "
               f"tracking, against {p(cp['Rolling window']['local_min'])} for the rolling window and {p(cp['EnbPI']['local_min'])} for "
               f"EnbPI. Of {cp['ACI']['n_months']} months, {cp['ACI']['months_below85']} are below 85% for ACI and "
               f"{cp['Conformal PID']['months_below85']} for the PID controller."),
     'regime': ('Is the coverage the same on calm and on volatile days?',
                f"No. The rolling window covers {p(cp['Rolling window']['regime'][0])} in the calm third and "
                f"{p(cp['Rolling window']['regime'][2])} in the volatile third, split conformal {p(cp['Split conformal']['regime'][0])} "
                f"and {p(cp['Split conformal']['regime'][2])}. The feedback methods are more even: ACI "
                f"{', '.join(p(v) for v in cp['ACI']['regime'])}; the PID controller {', '.join(p(v) for v in cp['Conformal PID']['regime'])}."),
     'compare_load': ('One rolling threshold for all 24 hours covers close to 90% overall. Is that sufficient?',
                      f"No: overall it covers {p(lp['cover'])}, but {p(lp['hour_min'])} at {lp['hour_argmin']:02d}:00 and "
                      f"{p(lp['hour_max'])} at {lp['hour_argmax']:02d}:00. With one threshold per hour the coverage by hour lies "
                      f"between {p(NUM['compare']['load_meta']['hour_min'])} and {p(NUM['compare']['load_meta']['hour_max'])}."),
     'fm_hour': ('The zero-shot intervals cover close to 80% overall. What does the coverage by hour show?',
                 f"Intervals that are too wide at night and too narrow at midday: TimesFM 2.5 covers {p(fm['TimesFM 2.5']['hour_raw'][3])} "
                 f"at 03:00 and {p(fm['TimesFM 2.5']['hour_raw'][12])} at 12:00, TiRex {p(fm['TiRex']['hour_raw'][3])} and "
                 f"{p(fm['TiRex']['hour_raw'][12])}. After calibration by hour the coverage at 12:00 is "
                 f"{p(fm['TimesFM 2.5']['hour_cqr'][12])} for TimesFM 2.5 and {p(fm['TiRex']['hour_cqr'][12])} for TiRex."),
     'fm_cover': ('Does conformal calibration change which model has the lowest interval score?',
                  f"No: Chronos-2 stays first, with {f(fm['Chronos-2']['all']['is_raw'])} MW before and "
                  f"{f(fm['Chronos-2']['all']['is_cqr'])} MW after calibration. All calibrated intervals cover about 80% and the "
                  f"interval scores fall: TimesFM 2.5 from {f(fm['TimesFM 2.5']['all']['is_raw'])} to "
                  f"{f(fm['TimesFM 2.5']['all']['is_cqr'])} MW, TiRex from {f(fm['TiRex']['all']['is_raw'])} to "
                  f"{f(fm['TiRex']['all']['is_cqr'])} MW. Quantile LightGBM gains most, from {p(fm['Quantile LightGBM']['all']['raw'])} "
                  f"to {p(fm['Quantile LightGBM']['all']['cqr'])} coverage and from {f(fm['Quantile LightGBM']['all']['is_raw'])} to "
                  f"{f(fm['Quantile LightGBM']['all']['is_cqr'])} MW; LightGBM with conformal intervals has "
                  f"{f(fm['LightGBM + conformal']['all']['is_cqr'])} MW."),
     'mini': ('ACI covers close to 90% over the whole test period. Is every month covered at 90%?',
              f"No. The long-run coverage is {p(mi['long_run'])} over {f(mi['T'])} days, with a bound of {f(mi['bound'], 3)} on the gap; "
              f"the monthly coverage runs from {p(mi['month_min'])} ({MONTHS[int(mi['month_min_name'][5:]) - 1]} {mi['month_min_name'][:4]}) to {p(mi['month_max'])}, with "
              f"{mi['months_below85']} of {mi['months']} months below 85% and {mi['months_below80']} below 80%. For T = 30 days the "
              f"bound is {f(mi['bound_month'], 1)}: it does not constrain a single month."),
    }


QA = _qa()

TEXT_JS = r"""window.CH5_TEXT = {
  split: (nc, o) => [
    `Calibration on the first ${nc} forecast days (${o.n} scores): each bound is moved outwards by ${o.q} MW`,
    `${o.nt} test days: coverage ${o.raw} for the quantile LightGBM interval, ${o.cqr} after calibration`,
    `Mean width ${o.wraw} MW and ${o.wcqr} MW; interval score ${o.israw} MW and ${o.iscqr} MW`,
    `Monthly coverage from ${o.mr0}% to ${o.mr1}% before calibration, from ${o.mc0}% to ${o.mc1}% after`,
    `Week from ${o.week}: ${o.wkraw} of the 168 hours inside the quantile LightGBM interval, ${o.wkcqr} inside the calibrated one`],
  drift: (y, o) => [
    `Calibration on the ${o.n} days of ${y}: threshold by hour between ${o.q0} and ${o.q1} EUR/MWh`,
    `Coverage of the 90% interval by year: ${o.years}`,
    `Coverage in a centred window of ${o.w} days: lowest ${o.min}%, around ${o.day}; highest ${o.max}%`],
  scoresYear: (hrs, lv, o) => [
    `${lv} quantile of the absolute error, ${hrs}: ${o.qc} EUR/MWh in ${o.cal}, largest in ${o.ymax} with ${o.qmax} EUR/MWh, a factor of ${o.fac}`,
    `Autocorrelation of the daily mean absolute error, ${o.y0} to ${o.y1}: ${o.a1} at lag 1, ${o.a7} at lag 7; band of an independent series ±${o.band}`],
  weighted: (rho, o) => [
    `Coverage of the 90% interval, 2021 to 2026: fixed calibration set ${o.fixed}, rolling window ${o.roll}, weights with ρ = ${rho} ${o.wt}`,
    `2021: rolling window ${o.r21}, weighted ${o.w21}; lowest ${o.w}-day window: rolling window ${o.rmin}%, weighted ${o.wmin}%`,
    o.ww22 === null ? `Every weighted interval is infinite: the new case carries a mass of at least ${o.mass} at +∞, more than α = 0.1`
      : `Mean width in 2022: rolling window ${o.rw22}, weighted ${o.ww22} EUR/MWh; coverage in 2023: ${o.r23} and ${o.w23}`,
    `ρ = ${rho}: half-life of a weight ${o.half} days; the weights sum to at most ρ/(1 − ρ) = ${o.wsum}; infinite weighted intervals ${o.inf}%`],
  enbpi: (lv, nt, n, o) => [
    `Target coverage ${lv}%, ${n} test hours, mean of ${nt} ${nt > 1 ? 'trials' : 'trial'}: EnbPI with ridge ${o.er}, EnbPI with the random forest ${o.ef}`,
    `Split conformal prediction: ${o.sr} with ridge, ${o.sf} with the random forest`,
    `Mean width: EnbPI ${o.wer} MW (ridge) and ${o.wef} MW (random forest); split conformal ${o.wsr} MW and ${o.wsf} MW`],
  enbpiLocal: (w, R) => [`Target coverage 90%, coverage in a centred window of ${w} days:`].concat(R.map(r => `${r.k}: from ${r.a}% to ${r.b}%`)),
  aci: (g, w, R) => [].concat(...R.map(r => [
    `${r.name}, ${r.n} days from ${r.first}: coverage ${r.cf} at the fixed level, ${r.ca} with ACI (γ = ${g})`,
    `${r.name}, coverage in a centred window of ${w} days: fixed level from ${r.f0}% to ${r.f1}%, ACI from ${r.a0}% to ${r.a1}%, Bernoulli(0.1) sequence from ${r.b0}% to ${r.b1}%`])),
  aciAlpha: (g, R) => R.map(r =>
    `${r.name}, γ = ${g}: level α<sub>t</sub> between ${r.a0} and ${r.a1}, mean ${r.am}; infinite intervals on ${r.ninf} of ${r.n} days; ` +
    (r.bound === null ? `the level stays at α = 0.1; distance of the miss rate from α ${r.gap}` : `distance of the miss rate from α ${r.gap}, bound ${r.bound}`)),
  gamma: (g, w, o) => [
    `γ = ${g}: coverage ${o.cover}, mean width of the finite intervals ${o.width} EUR/MWh; coverage in a ${w}-day window from ${o.min}% to ${o.max}%`,
    `Level α<sub>t</sub> over the 24 hours between ${o.a0} and ${o.a1}; infinite intervals: ${o.ninf} of ${o.n}${o.inf}`,
    `Bound on the long-run coverage gap, (1 − α + γ)/(Tγ): ${o.bound}`,
    `Lowest ${w}-day coverage: ${o.mins}`],
  pid: (h, a, b, o) => [
    `Hour ${h}, ${a} to ${b}, coverage: rolling window ${o.cr}, ACI ${o.ca}, quantile tracking ${o.cq}, conformal PID ${o.cp}`,
    `Median threshold (EUR/MWh): rolling window ${o.mr}, quantile tracking ${o.mq}, conformal PID ${o.mp}; largest threshold: ACI ${o.xa}, conformal PID ${o.xp}`,
    `Quantile tracking: η = ${o.f} × the largest calibration score = ${o.eta} EUR/MWh; the threshold rises by ${o.up} after a miss and falls by ${o.down} after a covered hour`],
  deDrift: (w, years, mn, day, mx, all) => [
    `Germany-Luxembourg, calibration on the 366 days of 2020. Coverage of the 90% interval by year: ${years}; 2021 to 2026: ${all}%`,
    `Coverage in a centred window of ${w} days: lowest ${mn}%, around ${day}; highest ${mx}%`],
  deCompare: (period, days, cov, wid) => [
    `Germany-Luxembourg, ${period}, ${days} days. Coverage of the 90% interval: ${cov}`,
    `Mean width of the finite intervals (EUR/MWh): ${wid}`],
  deLocal: (w, mins, maxs) => [
    `Germany-Luxembourg, lowest coverage of a centred window of ${w} days: ${mins}`,
    `Highest: ${maxs}`],
  comparePrice: (period, days, cov, wid) => [
    `${period}, ${days} days. Coverage of the 90% interval: ${cov}`,
    `Mean width of the finite intervals (EUR/MWh): ${wid}`],
  local: (w, mins, maxs) => [
    `Lowest coverage of a centred window of ${w} days: ${mins}`,
    `Highest: ${maxs}`],
  regime: (k, c0, c1, R) => [`Regime of a test day: mean absolute error of the previous ${k} ${k > 1 ? 'days' : 'day'}; cut points ${c0} and ${c1} EUR/MWh`].concat(
    R.map(r => `${r.k}: ${r.c[0]} calm, ${r.c[1]} middle, ${r.c[2]} volatile`)),
  load: (W, n, list, o) => [
    `${n} forecast days, rolling window of ${W} days, coverage and mean width: ${list}`,
    `One threshold for all hours: coverage ${o.pc}; by hour from ${o.pmin} at ${o.hmin} to ${o.pmax} at ${o.hmax}`,
    `One threshold per hour: coverage by hour from ${o.h0} to ${o.h1}`],
  fmHour: (W, n, raw, R) => [
    `${n} forecast days, coverage of the raw 80% interval: ${raw}`,
    `Raw coverage at 03:00 and at 12:00: ${R.map(r => `${r.k} ${r.r3} and ${r.r12}`).join('; ')}`,
    `After calibration on the last ${W} days, by hour, at 03:00 and at 12:00: ${R.map(r => `${r.k} ${r.c3} and ${r.c12}`).join('; ')}`],
  fmCover: (W, meth, n, after, R) => [
    `${n} forecast days${after ? ' from ' + after : ''}, ${meth} with a window of ${W} days. Coverage of the 80% interval: ` +
      R.map(r => `${r.k} ${r.raw ? r.raw + ' raw, ' : ''}${r.cal} calibrated`).join('; '),
    `Interval score (MW): ` + R.map(r => `${r.k} ${r.israw ? r.israw + ' raw, ' : ''}${r.iscal} calibrated`).join('; '),
    `Mean threshold of rolling CQR, added to each bound (MW): ` + R.map(r => `${r.k} ${r.q}`).join(', ')],
  mini: (g, n, o) => [
    `ACI with γ = ${g}, ${n} days: long-run coverage ${o.long}; bound on the gap, (1 − α + γ)/(Tγ): ${o.bound}`,
    `Coverage by month from ${o.min} (${o.minName}) to ${o.max}; ${o.b85} of the ${o.n} months below 85%, ${o.b80} below 80%`,
    `Bound for T = 30 days: ${o.b30}; infinite intervals in ${o.ninf} of the hours of the test period`],
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
