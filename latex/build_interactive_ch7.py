"""Build the interactive page of Chapter 7 (neural basis expansion: N-BEATS, N-HiTS and TiDE): interactive/ch7.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch7.js, data in interactive/ch7_data.js (Quantlets/Ch_07/export_interactive.py),
readout texts in interactive/ch7_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_07/export_interactive.py && python3 latex/build_interactive_ch7.py && python3 latex/build_web_lecture.py 7

Charts without a block: none of the twelve data charts of the deck is skipped. The forecasts and stack outputs of the
networks and the results of the configuration draws come from the cached runs of the chapter's code; the bases, the
pooling and interpolation, the median ensembles, the scores and the weight counts are computed in the browser. The
photographs have no block.

The TiDE case study (aits_ch7_tide_scores, aits_ch7_tide_example) and the Romanian load (aits_ch7_load_scores,
aits_ch7_load_stacks) get their blocks automatically once (1) their caches exist in Quantlets/Ch_07/cache, (2) their
results are in ch7_numbers.json (generate_all_charts.py tide / load) and (3) their charts are in the compiled deck. Each
block goes to the position of its chart in the deck, under the deck's section title.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 7
TEX = 'EN/Courses/chapter7_neural_basis_expansion_nbeats_nhits_tide'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_07'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
QDIR = os.path.join(ROOT, 'Quantlets', 'Ch_07')
NUM = json.load(open(os.path.join(QDIR, 'ch7_numbers.json')))
ETT_H = [96, 192, 336, 720]


def have(*names):
    """As generate_all_charts.have: every cache file exists."""
    return all(os.path.exists(os.path.join(QDIR, 'cache', n + '.npz')) for n in names)


# candidate blocks: (anchor, chart file, condition); the core blocks are always there
OPTIONAL = {
    'tide_scores': have(*[f'ch7_ett_{d}_tide_{h}' for d in ('ETTm2', 'ETTh1') for h in ETT_H]) and 'tide' in NUM,
    'load_scores': have('ch7_load_nbeats_i', 'ch7_load_nhits', 'ch7_load_tide') and 'load' in NUM,
}
OPTIONAL['tide_example'] = OPTIONAL['tide_scores']
OPTIONAL['load_stacks'] = OPTIONAL['load_scores']
CANDIDATES = ['m4_example', 'm4_stacks', 'bases', 'm4_decomp', 'm4_scores', 'm4_ensemble', 'pool', 'nhits_stacks',
              'ett_data', 'ett_scores', 'ett_search', 'ett_cost', 'tide_scores', 'tide_example', 'load_scores', 'load_stacks']


def _deck_blocks():
    """BLOCKS and SECTIONS from the deck: each chart at its position in the .tex, under the title of its section."""
    s = open(os.path.join(ROOT, TEX + '.tex'), encoding='utf-8').read()
    end = s.find(r'\section{References}')
    body = s[:end] if end > 0 else s
    secs = [(m.start(), m.group(1)) for m in re.finditer(r'\\section\{([^{}]*)\}', body)]
    found = []
    for a in CANDIDATES:
        if a in OPTIONAL and not OPTIONAL[a]:
            continue
        m = re.search(r'includegraphics[^{]*\{aits_ch7_' + re.escape(a) + r'(\.\w+)?\}', body)
        if m is None:
            if a in OPTIONAL:
                continue                                     # not (yet) in the deck
            raise SystemExit(f'ch7: the chart aits_ch7_{a} is not in {TEX}.tex')
        title = [t for p, t in secs if p < m.start()][-1]
        found.append((m.start(), a, title))
    found.sort()
    key = lambda t: re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')[:40]      # noqa: E731
    blocks = [(a, 'aits_ch7_' + a, key(t)) for _, a, t in found]
    return blocks, {key(t): t.replace('--', '–') for _, _, t in found}


BLOCKS, SECTIONS = _deck_blocks()

PFX = {'m4_example': 'mx', 'm4_stacks': 'ms', 'bases': 'bs', 'm4_decomp': 'dc', 'm4_scores': 'sc', 'm4_ensemble': 'en',
       'pool': 'pl', 'nhits_stacks': 'ns', 'ett_data': 'ed', 'ett_scores': 'es', 'ett_search': 'eh', 'ett_cost': 'ec',
       'tide_scores': 'ts', 'tide_example': 'tx', 'load_scores': 'ls', 'load_stacks': 'lk'}

L = dict(h1='Chapter 7 · Neural basis expansion: N-BEATS, N-HiTS and TiDE',
         note='The slide of the lecture is on the left, the same figure on the right, drawn in the browser from the same data '
              'and the same network outputs. N-BEATS is the neural basis expansion analysis for time series, N-HiTS the '
              'neural hierarchical interpolation for time series and TiDE the time-series dense encoder; M4 is the fourth '
              'Makridakis forecasting competition and ETTm2 the 15-minute electricity transformer temperature data of '
              'transformer 2. The ▶ button moves one parameter of the figure step by step: the series, the number of stacks '
              'summed, the harmonic of the seasonality basis, the number of test hours scored, the number of networks in the '
              'ensemble, the number of interpolation knots, the channel, the rule that selects a configuration, the search '
              'budget or the look-back.',
         src='Data: M4 Hourly, 414 series (M4 repository); ETTm2, Zhou et al. (2021). Published values: M4 official results; '
             'Challu et al. (2023), Table 1. The forecasts, stack outputs and configuration draws of the networks come from the '
             'code of the chapter; the bases, the pooling and interpolation, the median ensembles, the scores and the weight '
             'counts are computed in the browser.')

ex_ids = ['H344', 'H1', 'H100', 'H200']
H_OPTS = [(str(i), f'H = {h}' + ('' if h != 720 else ' (7.5 days)')) for i, h in enumerate(ETT_H)]
CHANNELS = [('0', 'HUFL (high useful load)'), ('1', 'HULL (high useless load)'), ('2', 'MUFL (middle useful load)'),
            ('3', 'MULL (middle useless load)'), ('4', 'LUFL (low useful load)'), ('5', 'LULL (low useless load)'),
            ('6', 'OT (oil temperature)')]
KERN = [2, 4, 8, 16, 32, 48, 96]
RAT = [48, 32, 24, 16, 12, 8, 6, 4, 3, 2, 1]


def widgets():
    k_opts = [(str(i), str(k)) for i, k in enumerate(KERN)]
    r_opts = [(str(i), f'r = {r} ({max(96 // r, 2)} knots)') for i, r in enumerate(RAT)]
    n_te = NUM['ett_data']['n_te']
    W = {
     'm4_example': (select('mx-s', 'Series', []) + play('mx'), charts('mx-c')),
     'm4_stacks': (select('ms-e', 'Series', [(str(i), s) for i, s in enumerate(ex_ids)], '0')
                   + slider('ms-s', 'Stacks summed', 0, 30, 1, 30) + play('ms'), charts('ms-a', 'ms-b')),
     'bases': (slider('bs-h', 'Horizon H', 12, 96, 2, 48) + slider('bs-p', 'Degree of the trend basis', 0, 4, 1, 2)
               + slider('bs-i', 'Harmonic of the second cosine', 1, 23, 1, 2) + play('bs'), charts('bs-a', 'bs-b')),
     'm4_decomp': (select('dc-s', 'Series', []) + play('dc'), charts('dc-a', 'dc-b', 'dc-c', cls='three')),
     'm4_scores': (select('sc-m', 'Measure', [('0', 'OWA'), ('1', 'sMAPE'), ('2', 'MASE')], '0')
                   + slider('sc-h', 'Test hours scored (from the first)', 1, 48, 1, 48) + play('sc'), charts('sc-c')),
     'm4_ensemble': (slider('en-k', 'Networks in the median ensemble', 1, 36, 1, 18)
                     + select('en-l', 'Single networks (right)', [('0', 'Mean over the three losses'), ('1', 'sMAPE loss'),
                                                                  ('2', 'MAPE loss'), ('3', 'MASE loss')], '0') + play('en'),
                     charts('en-a', 'en-b')),
     'pool': (slider('pl-o', 'Forecast origin', 0, n_te - 96, 1, 2000)
              + select('pl-k1', 'First kernel', k_opts, '2') + select('pl-k2', 'Second kernel', k_opts, '4')
              + select('pl-r1', 'First downsampling factor', r_opts, '2') + select('pl-r2', 'Second downsampling factor', r_opts, '5')
              + play('pl'), charts('pl-a', 'pl-b')),
     'nhits_stacks': (select('ns-h', 'Horizon', H_OPTS, '3') + slider('ns-s', 'Stacks of N-HiTS summed', 1, 3, 1, 3) + play('ns'),
                      charts('ns-a', 'ns-b')),
     'ett_data': (select('ed-c', 'Channel', CHANNELS, '6') + play('ed'), charts('ed-c1')),
     'ett_scores': (select('es-r', 'Draw reported for each horizon', [('0', 'Chosen on the validation MAE'),
                                                                      ('1', 'Best draw on the test set'),
                                                                      ('2', 'Mean over the draws'),
                                                                      ('3', 'Worst draw on the test set')], '0') + play('es'),
                    charts('es-a', 'es-b')),
     'ett_search': (slider('eh-n', 'Draws evaluated (N-BEATS: at most 10 seeds)', 1, 20, 1, 20) + play('eh'),
                    charts('eh-0', 'eh-1', 'eh-2', 'eh-3')),
     'ett_cost': (slider('ec-w', 'Width of the hidden layers', 128, 1024, 128, 512)
                  + slider('ec-m', 'Look-back L', 1, 10, 1, 5) + play('ec'), charts('ec-a', 'ec-b')),
     'tide_scores': (select('ts-m', 'Measure', [('0', 'MSE'), ('1', 'MAE')], '0')
                     + select('ts-s', 'Runs', [('-1', 'Mean of three seeds, with their range'), ('0', 'Seed 1'), ('1', 'Seed 2'),
                                               ('2', 'Seed 3')], '-1') + play('ts'), charts('ts-0', 'ts-1')),
     'tide_example': (select('tx-s', 'Forecasts shown', [('-1', 'All three seeds'), ('0', 'Seed 1'), ('1', 'Seed 2'),
                                                         ('2', 'Seed 3')], '-1') + play('tx'), charts('tx-c')),
     'load_scores': (slider('ls-e', 'Last month scored', 0, 30, 1, 30) + play('ls'), charts('ls-a', 'ls-b')),
     'load_stacks': (select('lk-w', 'Week', []) + play('lk'), charts('lk-a', 'lk-b')),
    }
    return {a: W[a] for a, _, _ in BLOCKS}


def _date(s):
    """2018-04-11 12:00:00 -> 11 April 2018."""
    import datetime
    try:
        return datetime.date.fromisoformat(s[:10]).strftime('%d %B %Y').lstrip('0')
    except ValueError:
        return s


def _qa():
    f = lambda x, d=0: f'{x:,.{d}f}'.replace('-', '−')                    # noqa: E731
    M, E, P, D = NUM['m4'], NUM['ett'], NUM['pool'], NUM['ett_data']
    ms, en, bn, ex = M['mem_stats'], M['ens'], M['bench'], M['example']
    em = E['m']
    sc = {int(r[0]): r for r in M['size_curve']}
    W = NUM['worked']
    lgb = 'LightGBM (Chapter 3)'
    Q = {
     'm4_example': (f"Does series {ex['id']} show which of the two N-BEATS ensembles is more accurate?",
                    f"No. On this series the symmetric mean absolute percentage error (sMAPE) is {f(ex['smape']['G'], 1)} for "
                    f"N-BEATS-G (generic), {f(ex['smape']['I'], 1)} for N-BEATS-I (interpretable) and "
                    f"{f(ex['smape']['Naive2'], 1)} for Naive2, the naive forecast of the seasonally adjusted series. One series "
                    f"ranks nothing: over the {M['n']} hourly series the sMAPE is {f(en['G']['sMAPE'], 2)} for the generic and "
                    f"{f(en['I']['sMAPE'], 2)} for the interpretable ensemble. Neither network was trained on this series alone: "
                    f"each is trained on windows of all {M['n']} series."),
     'm4_stacks': ('▶ adds the stacks one at a time. Which stacks change the forecast of H344 most?',
                   f"The first: its mean absolute forecast is {f(M['stacks']['first'], 2)}, against "
                   f"{f(M['stacks']['last'], 2)} for stack 30, and the five largest stacks carry "
                   f"{f(100 * M['stacks']['top5_share'])}% of the total. The later stacks refine the daily profile: with "
                   'doubly residual stacking each block receives the part of the input that the blocks before it did not '
                   'explain (the backcast is subtracted) and adds its own partial forecast. No stack has a fixed role in the '
                   'generic network.'),
     'bases': (f"How many coefficients does a seasonality block output for H = {NUM['bases']['H']}, and what is the period "
               'of harmonic 2?',
               f"{NUM['bases']['n_season']}: the constant, K = ⌊H/2 − 1⌋ = {NUM['bases']['K']} cosines and {NUM['bases']['K']} "
               f"sines. Harmonic 2 completes two cycles over the {NUM['bases']['H']} steps, a period of 24 steps: the daily "
               f"cycle of hourly data. The trend block of degree {NUM['bases']['p']} outputs {NUM['bases']['n_trend']} "
               f"coefficients, against {NUM['bases']['H']} forecast values of a generic block."),
     'm4_decomp': ('Which stack of N-BEATS-I carries the forecast of H344?',
                   f"The seasonality stack: its range over the 48 hours is {f(M['decomp']['season_range'], 1)} units, against "
                   f"{f(M['decomp']['trend_range'], 2)} for the level and trend stack, which is almost flat (a level, not a "
                   f"trend). Over the {M['n']} series the median share of the forecast variance from the seasonality stack is "
                   f"{f(100 * M['decomp']['share_season_median'], 1)}%. The split depends on the order of the stacks and on the "
                   'bases; it describes the network, it does not estimate a trend of the series.'),
     'm4_scores': ('Is a single N-BEATS network more accurate than the M4 winner on the hourly series?',
                   f"Not always. The overall weighted average (OWA) of the symmetric mean absolute percentage error and the mean "
                   f"absolute scaled error (MASE), relative to Naive2, is {f(en['G']['OWA'], 3)} for the median of the 18 generic "
                   f"networks, {f(en['I']['OWA'], 3)} for the 18 interpretable ones and {f(en['GI']['OWA'], 3)} for all 36, "
                   f"against {f(M['pub']['Smyl (ES-RNN), M4 winner']['OWA'], 3)} for the M4 winner (Smyl, exponential smoothing "
                   f"with a recurrent neural network, ES-RNN), {f(bn[lgb]['OWA'], 3)} for the global LightGBM (light gradient "
                   f"boosting machine) of Chapter 3 and {f(bn['ARIMA']['OWA'], 3)} for ARIMA (autoregressive integrated moving "
                   f"average). Single generic networks range from {f(ms['G']['min'], 3)} to {f(ms['G']['max'], 3)}, single "
                   f"interpretable ones from {f(ms['I']['min'], 3)} to {f(ms['I']['max'], 3)}: several are worse than the "
                   'winner, and the ensemble is a central part of the method.'),
     'm4_ensemble': ('▶ increases the number of networks in the median. How many networks bring most of the gain?',
                     f"The first few. Mean OWA over 200 draws: 1 network {f(sc[1][1], 3)}, 3 networks {f(sc[3][1], 3)}, 6 "
                     f"{f(sc[6][1], 3)}, 18 {f(sc[18][1], 3)}, all 36 {f(sc[36][1], 3)}. The spread of the draws shrinks: "
                     f"{f(sc[1][2], 3)} to {f(sc[1][3], 3)} (5% to 95%) for one network, {f(sc[18][2], 3)} to {f(sc[18][3], 3)} "
                     f"for 18. Short look-backs are worse: the generic networks have {f(M['by_mult']['G'][0], 3)} for L = 2H and "
                     f"{f(M['by_mult']['G'][4], 3)} for L = 6H, the interpretable ones {f(M['by_mult']['I'][0], 3)} for L = 2H "
                     f"and {f(M['by_mult']['I'][5], 3)} for L = 7H."),
     'pool': (f"How many knots describe the next {P['H']} quarter-hours of the oil temperature (OT) at this origin?",
              f"Few. The mean absolute error (MAE) of a linear interpolation through the true values is "
              f"{f(P['interp_mae']['24'], 3)} with 4 knots, {f(P['interp_mae']['8'], 3)} with 12 knots and "
              f"{f(P['interp_mae']['4'], 3)} with 24 knots (standardised units). MaxPool with kernel 8 keeps {P['L'] // 8} of the "
              f"{P['L']} inputs, and the daily cycle remains. N-HiTS lets each stack read the input at one rate and forecast "
              'few knots, at one time scale.'),
     'nhits_stacks': ('▶ adds the stacks of N-HiTS one at a time. What does each stack contribute at H = 720?',
                      f"Stack 1 (kernel {E['example']['kernels'][0]}, downsampling factor {E['example']['ratios'][0]}) forecasts "
                      f"{E['example']['knots'][0]} knots, range {f(E['example']['range'][0], 1)} degrees; stack 2 (kernel "
                      f"{E['example']['kernels'][1]}, factor {E['example']['ratios'][1]}) {E['example']['knots'][1]} knots, range "
                      f"{f(E['example']['range'][1], 1)} degrees; stack 3 (kernel {E['example']['kernels'][2]}, factor "
                      f"{E['example']['ratios'][2]}) all {E['example']['knots'][2]} steps, range {f(E['example']['range'][2], 1)} "
                      'degrees. Stack 1 sets a level, stack 2, with one knot every two hours, carries the daily cycle, and '
                      'stack 3 adds corrections within the day. Only the number of knots of each stack is fixed; the split by '
                      'time scale is learned. Both networks follow the daily cycle, with daily peaks somewhat too low.'),
     'ett_data': ('The test period runs from late October 2017 to February 2018. What does this mean for the scores at every horizon?',
                  f"All horizons are scored on the same months, autumn and winter. As in the long-horizon benchmark, only the "
                  f"first 20 months of the file are used ({f(D['n'])} of {f(D['n_file'])} rows), split into 12, 4 and 4 months: "
                  f"training to {_date(D['end_train'])} ({f(D['n_tr'])} observations), validation to {_date(D['end_val'])} "
                  f"({f(D['n_va'])}) and test ({f(D['n_te'])}); the oil temperature ranges from {f(D['ot_min'], 1)} to "
                  f"{f(D['ot_max'], 1)} degrees. The scores describe this season of one transformer, not the whole year."),
     'ett_scores': ('Is N-HiTS more accurate than N-BEATS at every horizon, as in Table 1 of Challu et al. (2023)?',
                    f"No. The mean squared error (MSE) of N-HiTS is lower only at 96, by {f(em['gain_96']['mse'], 1)}% "
                    f"({f(em['nhits_96']['mse'], 3)} against {f(em['nbeats_96']['mse'], 3)}); it is higher by "
                    f"{f(-em['gain_192']['mse'], 1)}% at 192, {f(-em['gain_336']['mse'], 1)}% at 336 and "
                    f"{f(-em['gain_720']['mse'], 1)}% at 720 ({f(em['nhits_720']['mse'], 3)} against "
                    f"{f(em['nbeats_720']['mse'], 3)}). Table 1 reports N-HiTS ahead at all four horizons, at 720 with "
                    f"{NUM['pub']['nhits_nhits']['720'][0]} against {NUM['pub']['nhits_nbeats']['720'][0]}. The rows, splits and "
                    'settings are the same here; the published advantage at long horizons is within the spread of the '
                    f"configuration search (N-HiTS draws at 720: {f(em['nhits_720']['trials_mse_min'], 3)} to "
                    f"{f(em['nhits_720']['trials_mse_max'], 3)}) and does not reproduce."),
     'ett_search': ('▶ increases the number of configuration draws. Does a larger search always give a lower test MSE?',
                    f"No. Validation ranks the draws only roughly: the Spearman correlation of validation MAE and test MSE is "
                    f"{f(em['nhits_96']['rank_val_test'], 2)} at 96, {f(em['nhits_336']['rank_val_test'], 2)} at 336 and "
                    f"{f(em['nhits_720']['rank_val_test'], 2)} at 720. At 192 the draw chosen on validation has test MSE "
                    f"{f(em['nhits_192']['mse'], 3)}, the best draw on test {f(em['nhits_192']['trials_mse_min'], 3)} (N-BEATS "
                    f"{f(em['nbeats_192']['mse'], 3)}); at 720 the "
                    f"draws range from {f(em['nhits_720']['trials_mse_min'], 3)} to {f(em['nhits_720']['trials_mse_max'], 3)}. "
                    'Reporting the best test draw would select on the test set.'),
     'ett_cost': ('Why does N-HiTS have fewer weights than N-BEATS at H = 720 although both have three blocks of width 512?',
                  f"The first layer of a stack reads ⌈L/k⌉ pooled inputs and its forecast head outputs ⌊H/r⌋ knots: the three "
                  f"stacks have {f(W['nh720_blocks'][0])}, {f(W['nh720_blocks'][1])} and {f(W['nh720_blocks'][2])} weights, "
                  f"{f(W['nh720_total'])} in total against {f(W['nb720_total'])} for three generic blocks "
                  f"({f(em['gain_720']['npar'])}% fewer). The backcast head, 512 × L weights, is not reduced. Training takes "
                  f"{f(em['nhits_720']['secs'], 1)} against {f(em['nbeats_720']['secs'], 1)} seconds at 720; the search of 20 "
                  'draws (10 for N-BEATS) costs more than one network.'),
    }
    if 'tide_scores' in PFX and OPTIONAL['tide_scores']:
        T_ = NUM['tide']['m']
        Q['tide_scores'] = ('Does TiDE reproduce the published scores on ETTh1 and ETTm2?',
                            f"Mean MSE of three seeds on ETTh1 (hourly data of transformer 1): "
                            + ', '.join(f"{f(T_[f'ETTh1_{h}']['mse'], 3)} at {h}" for h in ETT_H)
                            + f" (reported: {', '.join(str(NUM['pub']['tide_tide_ETTh1'][str(h)][0]) for h in ETT_H)}); on ETTm2: "
                            + ', '.join(f"{f(T_[f'ETTm2_{h}']['mse'], 3)} at {h}" for h in ETT_H)
                            + f" (reported: {', '.join(str(NUM['pub']['tide_tide_ETTm2'][str(h)][0]) for h in ETT_H)}). "
                            f"The seeds differ: on ETTm2 at 720 the MSE ranges from {f(T_['ETTm2_720']['mse_min'], 3)} to "
                            f"{f(T_['ETTm2_720']['mse_max'], 3)}. On ETTm2 the scores reproduce the published table; on ETTh1 they lie "
                            'slightly above it, most at 336 and 720. On ETTm2 the rows and splits are those of the N-HiTS case '
                            'study; the look-back (720 against 5H) and the search (3 seeds against 20 draws) differ.')
        Q['tide_example'] = ('Do the three seeds of TiDE give the same forecast of 720 steps?',
                             'Almost. The three networks differ only in their random seed (same data, settings and early '
                             'stopping on the validation split), and their forecasts from the origin of '
                             f"{_date(NUM['tide'].get('example_start', ''))} nearly coincide; all three put the daily peaks of the "
                             'second half below the observed ones. The readout gives the MAE of each seed and their mean range. '
                             f"Over the test part the seeds differ little too: on ETTm2 at 720 the MSE ranges from "
                             f"{f(T_['ETTm2_720']['mse_min'], 3)} to {f(T_['ETTm2_720']['mse_max'], 3)}.")
    if 'load_scores' in PFX and OPTIONAL['load_scores']:
        Ld = NUM['load']
        mm = Ld['m']
        nm = {'nbeats_i': 'N-BEATS-I', 'nhits': 'N-HiTS', 'tide': 'TiDE'}
        Q['load_scores'] = (f"Does any of the three networks beat LightGBM on the {Ld['n_days']} forecast days of the Romanian "
                            'load?',
                            'MAE (MW): ' + ', '.join(f"{nm[k]} {f(mm[k]['mae'])}" for k in nm)
                            + f", against {f(mm['lgb']['mae'])} for LightGBM and {f(mm['snaive']['mae'])} for the seasonal "
                            'naive forecast. Diebold–Mariano (DM) test of the daily MAE against LightGBM: '
                            + ', '.join(f"{nm[k]} p = {f(Ld['dm_lgb'][k]['p'], 3)}" for k in nm)
                            + f". The mean of the three networks has MAE {f(Ld['ens']['mae'])} MW "
                            f"(p = {f(Ld['ens']['dm_lgb']['p'], 3)} against LightGBM). No network is significantly more "
                            'accurate than LightGBM; N-HiTS and N-BEATS-I are not separated from it by the test, and TiDE is '
                            'significantly less accurate.')
        Q['load_stacks'] = ('What do the trend and seasonality stacks of N-BEATS-I describe on the load?',
                            f"The seasonality stack carries the daily profile: the range of its mean over the forecast days is "
                            f"{f(Ld['stacks']['season_range'])} MW, with the peak at {Ld['stacks']['season_peak_hour']}:00 and the "
                            f"trough at {Ld['stacks']['season_trough_hour']}:00. The mean of the trend stack varies by "
                            f"{f(Ld['stacks']['trend_range'])} MW over the day; it moves the level of each day (standard deviation "
                            f"{f(Ld['stacks']['trend_sd'])} MW across days).")
    return {a: Q[a] for a, _, _ in BLOCKS}


QA = _qa()

TEXT_JS = r"""window.CH7_TEXT = {
  example: (id, n, o) => [
    `Series ${id}: ${n.toLocaleString('en')} training hours, forecasts of the 48 test hours issued at the end of the training part`,
    `sMAPE (symmetric mean absolute percentage error) on this series: ${o.smape}`,
    `MASE (mean absolute scaled error, seasonal naive scale with m = 24) on this series: ${o.mase}`,
    `Lowest sMAPE on this series: ${o.best}`],
  stacks: (id, s, o) => [
    `Series ${id}, median over the 18 generic networks: ${s === 0 ? 'the last observed value only' : 'forecast after ' + s + ' stack' + (s > 1 ? 's' : '')}; sMAPE against the test data ${o.sm} (after all 30 stacks: ${o.sm30})`,
    `Mean absolute stack forecast: stack 1 ${o.c1}, stack 30 ${o.c30}; the five largest stacks carry ${o.top5}% of the total`,
    `Stacks 1 to ${s} carry ${o.upto}% of the total mean absolute stack forecast`],
  bases: (H, p, i, o) => [
    `H = ${H}: trend basis of ${p + 1} row${p ? 's' : ''} (powers 0 to ${p} of t = (h − 1)/H); seasonality basis of 2K + 1 = ${o.ns} rows, K = ⌊H/2 − 1⌋ = ${o.K}`,
    `Harmonic ${i}: ${i} cycle${i > 1 ? 's' : ''} over the ${H} steps, period ${o.per} steps` + (o.day ? ' (one day of hourly data)' : ''),
    `Coefficients output by one block for the forecast: ${p + 1} (trend), ${o.ns} (seasonality), ${H} (generic block)`],
  decomp: (id, o) => [
    `Series ${id}, median over the 18 interpretable networks: level ${o.level}; range of level + trend over the 48 hours ${o.trend}, range of the seasonality stack ${o.season}`,
    `Variance of the seasonality stack relative to the variance of the forecast: ${o.share}% on this series (above 100% when the level and trend stack moves against it); median over the 414 series ${o.med}%`],
  scores: (h, o) => [
    `${h === 48 ? 'All 48 test hours' : 'First ' + h + ' of the 48 test hours'}, 414 series, ${o.meas}: ${o.list}`,
    h === 48 ? 'OWA (overall weighted average) relative to the published Naive2 values on M4 Hourly: sMAPE 18.383, MASE 2.395'
             : `OWA relative to Naive2 on the same ${h} hours: ${o.n2}`,
    `Ensemble of the 36 networks: ${o.gi}; LightGBM (light gradient boosting machine, Chapter 3): ${o.lgb}; ARIMA (autoregressive integrated moving average): ${o.arima}`]
    .concat(h === 48 ? [] : ['The M4 winner (Smyl, ES-RNN) is published only for the 48 hours']),
  ensemble: (k, o) => [
    k === 36 ? 'Median of all 36 networks: OWA ' + o.m : `Median of ${k} networks drawn at random from the 36, ${o.n} new draws: OWA from ${o.lo} to ${o.hi}, mean ${o.m}`,
    o.ex ? `Experiment of the chapter, 200 draws of ${k}: mean OWA ${o.ex.m}, 5% to 95% of the draws ${o.ex.lo} to ${o.ex.hi}` : `The experiment of the chapter uses 1, 2, 3, 6, 9, 12, 18, 24 and 36 networks`,
    `OWA of single networks by look-back L, ${o.loss}: generic ${o.g}; interpretable ${o.i}`],
  pool: (d, o) => [
    `Window ending ${d}: ${o.L} inputs before the origin, ${o.H} target steps of 15 minutes`,
    `MaxPool with kernel ${o.k1}: ${o.n1} values; kernel ${o.k2}: ${o.n2} values`,
    `MAE (mean absolute error) of the linear interpolation through the true values, standardised units: ${o.m1} knots ${o.e1}, ${o.m2} knots ${o.e2}`,
    `Same error for 4, 8, 12, 24 and 96 knots: ${o.all}`],
  nhits: (h, s, o) => [
    `Horizon ${h}, forecast origin ${o.start}; N-HiTS chosen on validation: kernels (${o.k}), downsampling factors (${o.r})`,
    `Stack outputs (degrees): ${o.st}`,
    `MAE over the ${h} steps of this window (degrees): N-HiTS ${o.a}, N-BEATS ${o.b}` + (s < 3 ? `; N-HiTS with stack${s > 1 ? 's 1 to ' + s : ' 1'} only ${o.p}` : '')],
  ettData: (c, name, o) => [
    `${c} (${name}): quarter-hourly values from ${o.min} to ${o.max}${o.unit}, ${o.first} to ${o.last}, ${o.n} observations`,
    `Mean in the training, validation and test parts: ${o.tr}, ${o.va} and ${o.te}`,
    `First 20 months of the file, split into 12, 4 and 4 months: ${o.ntr}, ${o.nva} and ${o.nte} observations; training to ${o.et}, validation to ${o.ev}`],
  ettScores: (rule, o) => [
    `Draw ${rule === 'mean over the draws' ? 'scores: ' + rule : 'reported: ' + rule}`,
    `Test MSE (mean squared error), N-HiTS: ${o.nh}; N-BEATS: ${o.nb}`,
    `MSE reduction of N-HiTS against N-BEATS (negative: N-BEATS lower): ${o.gain}; mean over the four horizons ${o.avg}%`,
    `N-HiTS reported in Table 1 of Challu et al. (2023): ${o.pub}`],
  search: (n, nb, o) => [
    `First ${n} draw${n > 1 ? 's' : ''} of N-HiTS (kernels, downsampling factors, seed) and first ${nb} seed${nb > 1 ? 's' : ''} of N-BEATS, the draw kept has the lowest validation MAE`,
    `Test MSE of the N-HiTS draw kept: ${o.ch}`,
    `Test MSE of these N-HiTS draws, lowest to highest: ${o.rng}`,
    o.rho === null ? 'Spearman correlation of validation MAE and test MSE: needs at least three draws' : `Spearman correlation of validation MAE and test MSE over these draws: ${o.rho}`],
  cost: (w, m, o) => [
    `Width ${w}, look-back L = ${m}H, two hidden layers per block; weights at H = 96, 192, 336 and 720: N-HiTS ${o.nh}; N-BEATS ${o.nb}`,
    `Weights saved by N-HiTS: ${o.save}; its three stacks at H = 720: ${o.st}`,
    `Training time of the trained networks (width 512, L = 5H, 1,000 steps), N-HiTS and N-BEATS in seconds: ${o.secs}` + (o.trained ? '' : ' (measured for the trained networks, not for this width and look-back)')],
  tideScores: (m, seed, o) => [
    `Test ${m} of TiDE (${seed < 0 ? 'mean of three seeds' : 'seed ' + (seed + 1)}), ETTh1: ${o.h1}; ETTm2: ${o.m2}`,
    `Reported by Das et al. (2023), ETTh1: ${o.p1}; ETTm2: ${o.p2}`],
  tideExample: (d, o) => [
    `ETTm2, oil temperature, forecast origin ${d}; MAE over the 720 steps (degrees): ${o.mae}`,
    `Mean range of the three forecasts at each step: ${o.spread} degrees`],
  loadScores: (m, n, o) => [
    `${n} forecast days to ${m}, MAE (MW): ${o.mae}`,
    `RMSE (root mean squared error, MW): ${o.rmse}`,
    `Network of this chapter with the lowest MAE: ${o.best}; with a lower MAE than LightGBM: ${o.under.length ? o.under.join(', ') : 'none'}`],
  loadStacks: (w, o) => [
    `Week from ${w}, MAE (MW): ${o.mae}`,
    `Mean seasonality stack: range ${o.sr} MW, peak at ${o.peak}:00, trough at ${o.trough}:00; mean trend stack: range ${o.tr} MW`],
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
