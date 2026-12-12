"""Build the interactive page of Chapter 9 (linear and mixer models and the long-horizon benchmark debate):
interactive/ch9.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch9.js, data in interactive/ch9_data.js (Quantlets/Ch_09/export_interactive.py),
readout texts in interactive/ch9_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_09/export_interactive.py && python3 latex/build_interactive_ch9.py && python3 latex/build_web_lecture.py 9

Charts without a block: the photographs. The scores and forecasts of the trained models come from the cached runs of the
chapter's code; the DLinear decomposition and forecast of any window, the spectra and folds, the drop-last scores, the
seed statistics, the training deviations of the Weather data and the Diebold-Mariano tests are computed in the browser.

A block whose models have not been trained yet, or whose chart is not yet in the compiled deck, is left out; it appears at
the position of its chart in the deck, under the deck's section title, once its caches and chart exist and the export and
this build are run again.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 9
TEX = 'EN/Courses/chapter9_linear_mixer_models_benchmark_debate'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_09'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
_s = open(os.path.join(ROOT, 'interactive', 'ch9_data.js'), encoding='utf-8').read()
DATA = json.loads(_s[_s.index('=') + 1:].strip().rstrip(';'))
ETT_H = [96, 192, 336, 720]
FIRST_SECTION = "Today's question"            # the opening chart comes before the first \section of the deck
SETS = ('ETTh1', 'ETTm2')

AVAIL = {
    'debate': 'debate' in DATA,
    'decomp': 'dec' in DATA, 'weights': 'dec' in DATA,
    'tsm_scores': 'tsm' in DATA and all(f'{d}_{h}' in DATA['tsm'] for d in SETS for h in ETT_H),
    'tnet_scores': 'tnet' in DATA and all(f'{d}_{h}' in DATA['tnet'] for d in SETS for h in ETT_H),
    'fft': 'fft' in DATA,
    'lookback': 'look' in DATA,
    'droplast': 'drop' in DATA and all(f'{m}_336' in DATA['drop']['models'] for m in
                                       ('dlinear', 'nlinear', 'tsmixer', 'timesnet', 'patchtst', 'itrans')),
    'weather': 'wth' in DATA and DATA['wth'].get('dl', False),
    'ett_all': 'all' in DATA and all(f'{m}_{d}' in DATA['all']['mse'] for m in ('tsmixer', 'timesnet') for d in SETS),
    'example': 'ex' in DATA and len(DATA['ex']['f']) == 4,
}
CANDIDATES = ['debate', 'ett_data', 'lin_scores', 'decomp', 'weights', 'ols', 'revin', 'tsm_scores', 'fft',
              'tnet_scores', 'lookback', 'droplast', 'weather', 'seeds', 'ett_all', 'example']


def _deck_blocks():
    """BLOCKS and SECTIONS from the deck: each chart at its position in the .tex, under the title of its section."""
    s = open(os.path.join(ROOT, TEX + '.tex'), encoding='utf-8').read()
    end = s.find(r'\section{References}')
    body = s[:end] if end > 0 else s
    secs = [(m.start(), m.group(1)) for m in re.finditer(r'\\section\{([^{}]*)\}', body)]
    found = []
    for a in CANDIDATES:
        if a in AVAIL and not AVAIL[a]:
            print(f'ch9: block {a} left out (caches missing)')
            continue
        m = re.search(r'includegraphics[^{]*\{aits_ch9_' + re.escape(a) + r'(\.\w+)?\}', body)
        if m is None:
            print(f'ch9: block {a} left out (chart aits_ch9_{a} not in the compiled deck yet)')
            continue
        before = [t for p, t in secs if p < m.start()]
        found.append((m.start(), a, before[-1] if before else FIRST_SECTION))
    found.sort()
    key = lambda t: re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')[:40]      # noqa: E731
    blocks = [(a, 'aits_ch9_' + a, key(t)) for _, a, t in found]
    return blocks, {key(t): t.replace('--', '–') for _, _, t in found}


BLOCKS, SECTIONS = _deck_blocks()

PFX = {'debate': 'db', 'ett_data': 'ed', 'lin_scores': 'ls', 'decomp': 'dc', 'weights': 'wt', 'ols': 'ol', 'revin': 'rv',
       'tsm_scores': 'ts', 'fft': 'ff', 'tnet_scores': 'tn', 'lookback': 'lb', 'droplast': 'dl', 'weather': 'we',
       'seeds': 'sd', 'ett_all': 'ea', 'example': 'ex'}

L = dict(h1='Chapter 9 · Linear and mixer models and the long-horizon benchmark debate',
         note='The slide of the lecture is on the left, the same figure on the right, drawn in the browser from the same data '
              'and the same model outputs. ETTh1 and ETTm2 are the hourly and the 15-minute electricity transformer '
              'temperature data; Linear, NLinear and DLinear are the linear models of Zeng et al. (2023), OLS-N the '
              'least-squares map on windows minus their last value, TSMixer the all-MLP mixer of Chen et al. (2023) and '
              'TimesNet the period-based model of Wu et al. (2023). The ▶ button moves one parameter of the figure step by '
              'step: the channel, the seed, the number of seeds, the forecast origin, the forecast step, the end of the '
              'input window, the test batch, the look-back window, the test batch size, the variable or the horizon of a '
              'Diebold–Mariano test.',
         src='Data: ETTh1 and ETTm2, Zhou et al. (2021); weather station Beutenberg of the Max Planck Institute for '
             'Biogeochemistry, Jena, 2020 (CC BY 4.0). Published values: Zeng et al. (2023), Table 2; Chen et al. (2023), '
             'Table 3; Wu et al. (2023), Table 13; Qiu et al. (2024), Table 2. The scores and forecasts of the models come '
             'from the code of the chapter; the DLinear decomposition and forecast of any window, the spectra and folds, '
             'the drop-last scores, the seed statistics, the training deviations of the Weather data and the '
             'Diebold–Mariano tests are computed in the browser.')

CHANNELS = [('0', 'HUFL (high useful load)'), ('1', 'HULL (high useless load)'), ('2', 'MUFL (middle useful load)'),
            ('3', 'MULL (middle useless load)'), ('4', 'LUFL (low useful load)'), ('5', 'LULL (low useless load)'),
            ('6', 'OT (oil temperature)')]
MEAS = [('0', 'MSE (mean squared error)'), ('1', 'MAE (mean absolute error)')]
SEEDS = [('mean', 'Mean of five seeds')] + [(str(i), f'Seed {s}') for i, s in enumerate(range(2021, 2026))]
H_OPTS = [(str(h), f'H = {h}') for h in ETT_H]


def widgets():
    W = {
     'debate': (select('db-m', 'Measure', MEAS, '0') + select('db-s', 'DLinear', SEEDS, 'mean') + play('db'), charts('db-c')),
     'ett_data': (select('ed-c', 'Channel', CHANNELS, '6') + play('ed'), charts('ed-a', 'ed-b')),
     'lin_scores': (select('ls-m', 'Measure', MEAS, '0') + slider('ls-k', 'Seeds used (from 2021)', 1, 5, 1, 5) + play('ls'),
                    charts('ls-a', 'ls-b')),
     'decomp': (slider('dc-s', 'Forecast origin', 11520, 14304, 1, 11520) + play('dc'), charts('dc-a', 'dc-b')),
     'weights': (slider('wt-h', 'Forecast step h', 1, 96, 1, 1) + play('wt'), charts('wt-a', 'wt-b', 'wt-c')),
     'ols': (select('ol-m', 'Measure', MEAS, '0') + select('ol-s', 'Trained models', SEEDS, 'mean') + play('ol'),
             charts('ol-a', 'ol-b')),
     'revin': (select('rv-s', 'Trained models', SEEDS, 'mean') + play('rv'), charts('rv-a', 'rv-b')),
     'tsm_scores': (select('ts-s', 'TSMixer', [('mean', 'Mean of three seeds')] + [(str(i), f'Seed {s}') for i, s in
                                                enumerate(range(2021, 2024))], 'mean')
                    + select('ts-r', 'Without RevIN', [('0', 'Not shown'), ('1', 'Shown (seed 2021)')], '0') + play('ts'),
                    charts('ts-a', 'ts-b')),
     'fft': (slider('ff-s', 'End of the 96-hour window', 11520, 14400, 1, 12240) + play('ff'), charts('ff-a', 'ff-b')),
     'tnet_scores': (select('tn-b', 'Test batch of TimesNet', [('256', 'Batch 256 (default of the code)'),
                                                              ('32', 'Batch 32'), ('1', 'Batch 1 (one window at a time)')], '256')
                     + play('tn'), charts('tn-a', 'tn-b2')),
     'lookback': (slider('lb-l', 'Look-back window L (marker)', 0, 6, 1, 4) + play('lb'), charts('lb-a', 'lb-b')),
     'droplast': (select('dl-h', 'Horizon', H_OPTS, '336') + slider('dl-b', 'Test batch size B', 1, 512, 1, 32) + play('dl'),
                  charts('dl-a', 'dl-c')),
     'weather': (select('we-v', 'Variable', [('2', 'CO2 (ppm)')], '2') + play('we'), charts('we-a', 'we-b')),
     'seeds': (slider('sd-k', 'Seeds shown (from 2021)', 1, 5, 1, 5) + play('sd'), charts('sd-a', 'sd-b')),
     'ett_all': (select('ea-m', 'Measure', MEAS, '0') + select('ea-h', 'Horizon of the tests', H_OPTS, '96') + play('ea'),
                 charts('ea-a', 'ea-b')),
     'example': (select('ex-c', 'Channel', CHANNELS, '6') + play('ex'), charts('ex-p')),
    }
    return {a: W[a] for a, _, _ in BLOCKS}


f = lambda x, d=0: f'{x:,.{d}f}'.replace('-', '−')                      # noqa: E731
pp = lambda p: 'p < 0.001' if p < 0.001 else f'p = {f(p, 3)}'             # noqa: E731
mean = lambda v: sum(v) / len(v)                                            # noqa: E731


def _qa():
    import numpy as np
    sys.path.insert(0, os.path.join(ROOT, 'Quantlets', 'Ch_09'))
    import generate_all_charts as g
    E, Ln, B, P = DATA['ett'], DATA['lin'], DATA['base'], DATA['pub']
    Q = {}
    h1, m2 = E['ETTh1'], E['ETTm2']
    Q['ett_data'] = ('The models are trained on July 2016 to June 2017 and tested on late October 2017 to February 2018. Where '
                     'does the oil temperature of the test split lie in standardised units?',
                     f"Far below the training mean. On ETTh1 the oil temperature (OT) has mean {f(h1['mean']['OT'][0], 1)} "
                     f"degrees in the training split and {f(h1['mean']['OT'][2], 1)} in the test split, which is "
                     f"{f((h1['mean']['OT'][2] - h1['mu'][6]) / h1['sd'][6], 2)} training standard deviations; on ETTm2 "
                     f"{f(m2['mean']['OT'][0], 1)} and {f(m2['mean']['OT'][2], 1)}. A model that carries the training level "
                     'into its forecast misses the test level; normalising each window removes that level.')
    if 'debate' in DATA:
        A = DATA['debate']['autoformer']
        dl = {h: mean(Ln[f'dlinear_ETTm2_{h}']['mse']) for h in ETT_H}
        Q['debate'] = ('By how much does DLinear lower the test MSE of Autoformer on ETTm2, and at which horizon is the gap '
                       'smallest?',
                       'By ' + ', '.join(f"{f(100 * (1 - dl[h] / A[str(h)][0]))}% at H = {h}" for h in ETT_H)
                       + f". DLinear (L = 336, mean of five seeds): {', '.join(f(dl[h], 3) for h in ETT_H)}; Autoformer of "
                       f"Chapter 8 (L = 96): {', '.join(f(A[str(h)][0], 3) for h in ETT_H)}. The gap shrinks with the horizon, "
                       f"and the two models also differ in look-back. Repeat at H = 96: {f(B['ETTm2_96']['repeat'][0], 3)} "
                       f"(Table 2: {f(P['repeat_ETTm2']['96'][0], 3)}).")
    cells = [(m, d, h) for m in ('linear', 'nlinear', 'dlinear') for d in SETS for h in ETT_H]
    inside = sum(1 for m, d, h in cells if min(Ln[f'{m}_{d}_{h}']['mse']) <= Ln[f'{m}_{d}_{h}']['pub'][0]
                 <= max(Ln[f'{m}_{d}_{h}']['mse']))
    w = max(cells, key=lambda c: max(Ln['_'.join(map(str, c))]['mse']) - min(Ln['_'.join(map(str, c))]['mse']))
    wr = Ln['_'.join(map(str, w))]['mse']
    Q['lin_scores'] = ('In how many of the 24 cells does the published value of Table 2 lie inside the range of five seeds?',
                       f"In {inside} of 24. The widest seed range is {w[0].capitalize() if w[0] != 'dlinear' else 'DLinear'} on "
                       f"{w[1]} at H = {w[2]}: from {f(min(wr), 3)} to {f(max(wr), 3)}, against {f(Ln['_'.join(map(str, w))]['pub'][0], 3)} "
                       f"published. NLinear varies least: on ETTh1 at 720 from {f(min(Ln['nlinear_ETTh1_720']['mse']), 3)} to "
                       f"{f(max(Ln['nlinear_ETTh1_720']['mse']), 3)}. A single published run is one draw from such a range.")
    if 'dec' in DATA:
        NUM = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_09', 'ch9_numbers.json')))
        dc, wt = NUM.get('decomp'), NUM.get('weights')
        if dc:
            Q['decomp'] = ('Which part of the DLinear forecast carries the level of the window?',
                           f"The trend part. The trend of this window (origin {dc['start'][:10]}) spans {f(dc['trend_range'], 2)} "
                           f"standard deviations, and the trend part of the forecast sits at the level of the window (mean "
                           f"{f(dc['part_t_mean'], 2)}). The remainder has standard deviation {f(dc['rem_sd'], 2)} and its part of the "
                           f"forecast {f(dc['part_s_sd'], 2)}: a damped daily cycle. MAE of this window: {f(dc['mae'], 2)} standard "
                           'deviations; one window shows the mechanism, not the accuracy.')
        if wt:
            Q['weights'] = ('How does the remainder map W_s encode the daily cycle?',
                            'Through diagonal stripes: forecast step h weighs the inputs 24k hours before its own hour. The mean '
                            f"weight on the same hour one day back is {f(wt['same_hour'], 3)}, against a mean absolute weight of "
                            f"{f(wt['prof_mean'], 3)}. The rows of W_t sum to {f(wt['trend_sum'], 2)} on average and those of W_s to "
                            f"{f(wt['rem_sum'], 2)}: the trend part carries the level.")
    rows = []
    for d in SETS:
        for h in ETT_H:
            b = B[f'{d}_{h}']
            tr = {m: mean(Ln[f'{m}_{d}_{h}']['mse']) for m in ('linear', 'nlinear', 'dlinear')}
            rows.append((d, h, b['olsn'][0], b['ols'][0], min(tr.values())))
    nwin = sum(1 for r in rows if r[2] <= r[4])
    Q['ols'] = ('Does the closed-form least-squares map need training to match the trained linear models?',
                f"No. OLS-N, least squares on windows minus their last value, is at or below the best trained linear model in "
                f"{nwin} of 8 cells: ETTh1 at 720, {f(rows[3][2], 3)} against {f(rows[3][4], 3)}; ETTm2 at 720, "
                f"{f(rows[7][2], 3)} against {f(rows[7][4], 3)}. Plain OLS fails on ETTm2 at 720 ({f(rows[7][3], 3)}): its "
                'intercept carries the training level. One linear solve, no seed.')
    gain = {f'{d}_{h}': 100 * (1 - mean(Ln[f'rlinear_{d}_{h}']['mse']) / mean(Ln[f'linear_{d}_{h}']['mse']))
            for d in SETS for h in ETT_H}
    Q['revin'] = ('At which horizons does RevIN help the linear map most?',
                  f"At the long horizons. RLinear lowers the test MSE of Linear by {f(gain['ETTh1_720'])}% on ETTh1 at 720 and "
                  f"{f(gain['ETTm2_720'])}% on ETTm2 at 720, against {f(gain['ETTh1_96'])}% and {f(gain['ETTm2_96'])}% at 96. "
                  f"NLinear and RLinear are close (ETTh1 at 720: {f(mean(Ln['nlinear_ETTh1_720']['mse']), 3)} and "
                  f"{f(mean(Ln['rlinear_ETTh1_720']['mse']), 3)}): removing the level is the main part.")
    if AVAIL['tsm_scores']:
        T = DATA['tsm']
        gp = {d: mean([100 * (mean(T[f'{d}_{h}']['mse']) / T[f'{d}_{h}']['pub'][0] - 1) for h in ETT_H]) for d in SETS}
        Q['tsm_scores'] = ('Does TSMixer reproduce Table 3 of Chen et al. (2023), and does it beat OLS-N?',
                           'Test MSE, mean of the seeds: ' + '; '.join(d + ' ' + ', '.join(f"{f(mean(T[f'{d}_{h}']['mse']), 3)} ({f(T[f'{d}_{h}']['pub'][0], 3)})" for h in ETT_H) for d in SETS)
                           + f", published in brackets; mean relative gap {f(gp['ETTh1'], 1)}% and {f(gp['ETTm2'], 1)}%. OLS-N at 720: "
                           f"{f(B['ETTh1_720']['olsn'][0], 3)} on ETTh1 and {f(B['ETTm2_720']['olsn'][0], 3)} on ETTm2.")
    if 'fft' in DATA:
        NUM = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_09', 'ch9_numbers.json')))
        F = NUM.get('fft')
        if F:
            Q['fft'] = ('Which period does TimesNet fold this 96-hour window by first?',
                        f"{F['p']} hours: the largest amplitude is at frequency {F['top_f'][0]} cycles per 96 hours ({f(F['amp'][0], 1)}). "
                        f"The top five frequencies {', '.join(map(str, F['top_f']))} give the periods {', '.join(map(str, F['periods']))} "
                        f"hours. The fold has {F['rows']} rows of {F['p']} columns: columns compare the same hour on consecutive "
                        'days, rows the hours within a day.')
    if AVAIL['tnet_scores']:
        T = DATA['tnet']
        Q['tnet_scores'] = ('Does the test score of TimesNet depend on how many windows are forecast together?',
                            'Yes, because the periods are chosen from the amplitudes averaged over the batch. ETTh1 at 96: '
                            f"batch 1 {f(T['ETTh1_96']['b1'][0], 3)}, batch 32 {f(T['ETTh1_96']['b32'][0], 3)}, batch 256 "
                            f"{f(T['ETTh1_96']['mse'], 3)}; Table 13: {f(T['ETTh1_96']['pub'][0], 3)}. On ETTm2 at 720 TimesNet "
                            f"has {f(T['ETTm2_720']['mse'], 3)}, DLinear at L = 336 {f(mean(Ln['dlinear_ETTm2_720']['mse']), 3)}, "
                            f"DLinear at L = 96 in Table 13 {f(T['ETTm2_720']['pub_dl96'][0], 3)}.")
    if 'look' in DATA:
        K_ = DATA['look']
        v = K_['m'].get('dlinear_ETTm2_720')
        if v:
            Q['lookback'] = ('How much does the window given to DLinear change its score on ETTm2 at H = 720?',
                             'From ' + ', '.join(f"{f(x, 3)} at L = {Lb}" for Lb, x in zip(K_['L'], v))
                             + f". Table 13 of Wu et al. (2023) runs DLinear at L = 96 ({f(K_['pub96']['ETTm2_720'], 3)}). "
                             'A baseline run at a short window is a weakened baseline.')
    if AVAIL['droplast']:
        se = {m: np.frombuffer(__import__('base64').b64decode(DATA['drop']['models'][f'{m}_336']), '<f4')
              for m in ('dlinear', 'nlinear', 'tsmixer', 'timesnet', 'patchtst', 'itrans')}
        n = len(se['dlinear'])
        Q['droplast'] = ('How many ETTh1 test windows does a loader with drop_last remove at H = 336, and which?',
                         f"N mod B of the {n:,} windows: {n % 32} with B = 32, {n % 512} with B = 512, always the last ones in "
                         'time. DLinear: ' + f"{f(float(se['dlinear'].mean()), 3)} with every window, "
                         f"{f(g.drop_last(se['dlinear'], 512), 3)} with B = 512; PatchTST {f(float(se['patchtst'].mean()), 3)} and "
                         f"{f(g.drop_last(se['patchtst'], 512), 3)}. A fair table scores every window.")
    if AVAIL['weather']:
        W = DATA['wth']
        Q['weather'] = ('Why is the Weather score lower when the −9999 codes are kept?',
                        'The codes inflate the training standard deviation of three variables, so their standardised errors '
                        f"shrink. DLinear at 96: {f(W['mse']['96']['dlinear_all'][0], 3)} with the codes, "
                        f"{f(W['mse']['96']['dlinear_all'][1], 3)} interpolated; published {f(W['pub']['96'], 3)}. Least squares at 96: "
                        f"{f(W['mse']['96']['ols_all'][0], 3)} and {f(W['mse']['96']['ols_all'][1], 3)}. The codes "
                        f"({', '.join(str(W['series'][c]['codes']) for c in W['vars'])} for {', '.join(c.split(' (')[0] for c in W['vars'])}) "
                        'all lie in the training split.')
    dr = {(d, h): max(Ln[f'dlinear_{d}_{h}']['mse']) - min(Ln[f'dlinear_{d}_{h}']['mse']) for d in SETS for h in ETT_H}
    nr = {(d, h): max(Ln[f'nlinear_{d}_{h}']['mse']) - min(Ln[f'nlinear_{d}_{h}']['mse']) for d in SETS for h in ETT_H}
    Q['seeds'] = ('Can one seed reverse the order of DLinear and NLinear?',
                  f"Yes, where the seed spread exceeds the gap. DLinear ranges over {f(dr[('ETTh1', 720)], 3)} on ETTh1 at 720 and "
                  f"NLinear over {f(nr[('ETTh1', 720)], 3)}; on ETTm2 at 336 DLinear over {f(dr[('ETTm2', 336)], 3)}. Report the mean "
                  'and range over several seeds and test the differences.')
    if AVAIL['ett_all']:
        A = DATA['all']
        Q['ett_all'] = ('Which model has the lowest test MSE at H = 720 on each data set?',
                        '; '.join(d + ': ' + min(((m, A['mse'][f'{m}_{d}'][3]) for m in A['models'] if f'{m}_{d}' in A['mse']),
                                                 key=lambda t: t[1])[0] for d in SETS)
                        + '. The Diebold–Mariano tests against OLS-N on the squared error of every test window (HAC with H − 1 '
                          'lags, HLN correction) are recomputed for the horizon chosen; a negative t means a smaller loss than '
                          'OLS-N, and most gaps are not separated from noise.')
    if AVAIL['example']:
        NUM = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_09', 'ch9_numbers.json')))
        X = NUM.get('example')
        if X:
            Q['example'] = ('Does one forecast window show which model is most accurate?',
                            f"No. On the window from {X['start'][:10]} the MAE of the oil temperature is "
                            + ', '.join(f"{n_} {f(X[m], 2)}" for m, n_ in (('dlinear', 'DLinear'), ('tsmixer', 'TSMixer'),
                                                                        ('timesnet', 'TimesNet'), ('patchtst', 'PatchTST')))
                            + ' degrees; the tables average all test windows.')
    return {a: Q.get(a, ('', '')) for a, _, _ in BLOCKS}


QA = _qa()

TEXT_JS = r"""window.CH9_TEXT = {
  ettData: (c, name, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, ${c} (${name}): mean ${o[d].tr} (training), ${o[d].va} (validation), ${o[d].te} (test); test mean in training standard deviations ${o[d].z}`)
    .concat([`Splits: ETTh1 ${o.ETTh1.ntr}, ${o.ETTh1.nva} and ${o.ETTh1.nte} hours; ETTm2 ${o.ETTm2.ntr}, ${o.ETTm2.nva} and ${o.ETTm2.nte} quarter-hours`,
             `Training to ${o.ETTh1.et}, validation to ${o.ETTh1.ev}, test to ${o.ETTh1.last}`]),
  debate: (mt, seed, R) => [`ETTm2, test ${mt}, DLinear ${seed} (L = 336), Autoformer of Chapter 8 (L = 96)`]
    .concat(R.map(r => `H = ${r.h}: DLinear ${r.dl} (Table 2: ${r.pdl}), Autoformer ${r.af}, Repeat ${r.rep}; DLinear lower by ${r.gain}%`)),
  lin: (mt, k, o) => o.rows.map(r => `${r.m}, test ${mt}, mean of ${k} seed${k > 1 ? 's' : ''}: ${r.v}; Table 2: ${r.p}`)
    .concat([`Table 2 inside the range of the seeds: ${o.inside} of ${o.n} cells` + (k === 1 ? ' (one seed: the range is a point)' : ''),
             `Widest range: ${o.wide[0]} on ${o.wide[1]} at H = ${o.wide[2]}, ${o.wr} (from ${o.wmin} to ${o.wmax})`]),
  decomp: (when, o) => [`ETTh1, oil temperature, forecast origin ${when}, L = 336, H = 96`,
    `Range of the trend over the window ${o.tr}, standard deviation of the remainder ${o.rsd} (standardised units)`,
    `Mean of the trend part of the forecast ${o.pt}, standard deviation of the remainder part ${o.ps}`,
    `MAE of this forecast ${o.mae} standard deviations`],
  weights: (h, o) => [`Forecast step h = ${h}: row sums W_s ${o.rs}, W_t ${o.rt}; largest remainder weights at input steps ${o.top}`,
    `Mean same-hour weight one day back (h = 1 to 24): ${o.same}`,
    `Mean row sum over all steps: W_t ${o.ts}, W_s ${o.ss}`],
  ols: (mt, seed, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, test ${mt}: ` + o[d].map(r => `H = ${r.h} OLS ${r.ols}, OLS-N ${r.olsn}, best trained ${r.best} ${r.bv}`).join('; '))
    .concat([`Trained models: ${seed}; OLS-N at or below the best trained linear model in ${['ETTh1', 'ETTm2'].reduce((s, d) => s + o[d].filter(r => r.win).length, 0)} of 8 cells`]),
  revin: (seed, o) => ['ETTh1', 'ETTm2'].map(d => `${d} (${seed}): ` + o[d].map(r => `H = ${r.h} Linear ${r.l}, NLinear ${r.n}, RLinear ${r.r} (${r.g}% below Linear)`).join('; ')),
  tsm: (seed, nr, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, TSMixer ${seed}: ` + o[d].map(r => `H = ${r.h} ${r.v} (Table 3: ${r.p}; seeds ${r.lo} to ${r.hi})` + (nr ? `, without RevIN ${r.nr}` : '')).join('; ')),
  fft: (a, b, o) => [`ETTh1, seven channels standardised, window ${a} to ${b}`,
    `Top 5 frequencies (cycles per 96 hours): ${o.f}; periods ${o.per} hours; amplitudes ${o.amp}`,
    `Fold of the oil temperature at the first period: ${o.rows} rows of ${o.p} columns`],
  tnet: (b, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, TimesNet with test batch ${b}: ` + o[d].map(r => `H = ${r.h} ${r.v} (Table 13: ${r.p})`).join('; '))
    .concat(['ETTh1', 'ETTm2'].map(d => `${d}, batch 1 against 32: ` + o[d].map(r => `${r.b1} / ${r.b32}`).join(', ') + `; DLinear L = 96 (Table 13): ` + o[d].map(r => r.d96).join(', ') + `; DLinear L = 336: ` + o[d].map(r => r.d336).join(', '))),
  look: (L, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, L = ${L}: ` + o[d].map(r => `${r.m} H = ${r.h} ${r.v} (lowest ${r.bv} at L = ${r.best})`).join('; ')),
  drop: (h, B, o) => [`ETTh1, H = ${h}: ${o.N} test windows; with B = ${B} the last ${o.drop} (${o.share}%) are dropped`,
    `Test MSE, every window → last batch dropped: ${o.rows}`,
    `Ranking with every window: ${o.ordA}; with B = ${B}: ${o.ordB}; ${o.flips} of ${o.pairs} pairs change order`],
  weather: (v, o) => [`${v}: ${o.codes} codes of −9999, ${o.ct} of them in the training split (70% of the rows)`,
    `Training standard deviation ${o.sdR} with the codes, ${o.sdC} with the codes interpolated (${o.ratio} times larger)`,
    `Least squares, H = 96, test MSE of ${v}: ${o.oR} with the codes, ${o.oC} interpolated`,
    `All 21 variables, H = 96: DLinear ${o.dR} with the codes, ${o.dC} interpolated (Table 2: ${o.pub}); least squares ${o.olR} and ${o.olC}`],
  seeds: (k, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, ${k} seed${k > 1 ? 's' : ''}: ` + o[d].map(r => `H = ${r.h} DLinear range ${r.dr}, NLinear range ${r.nr}, DLinear lower in ${r.w} of ${r.n}`).join('; ')),
  all: (mt, H, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, H = ${H}, test ${mt}: ${o[d].list}; lowest: ${o[d].best}`)
    .concat(['ETTh1', 'ETTm2'].map(d => `${d}, H = ${H}, Diebold–Mariano tests against OLS-N (window MSE, HAC with H − 1 lags, HLN correction; negative t: smaller loss than OLS-N): ${o[d].dm}`)),
  example: (c, name, when, list) => [`ETTm2, ${c} (${name}), forecast origin ${when}, H = 336 quarter-hours (3.5 days)`,
    `MAE over this window: ${list}${c === 'OT' ? ' degrees' : ''}`],
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
