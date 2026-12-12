"""Build the interactive page of Chapter 8 (attention and Transformers for forecasting): interactive/ch8.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch8.js, data in interactive/ch8_data.js (Quantlets/Ch_08/export_interactive.py),
readout texts in interactive/ch8_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_08/export_interactive.py && python3 latex/build_interactive_ch8.py && python3 latex/build_web_lecture.py 8

Charts without a block: the photographs and the figure of the Transformer copied from Vaswani et al. (2017). The forecasts,
attention maps and selection weights of the networks come from the cached runs of the chapter's code; the decomposition and
auto-correlation, the attention costs, the lag profiles, the scores, the coverage, the q-Risk and the Diebold-Mariano tests
are computed in the browser.

A block whose networks have not been trained yet (no cache in Quantlets/Ch_08/cache) is left out; it appears at the
position of its chart in the deck, under the deck's section title, once its caches exist and the export is run again.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 8
TEX = 'EN/Courses/chapter8_attention_transformers_forecasting'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_08'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
QDIR = os.path.join(ROOT, 'Quantlets', 'Ch_08')
NUM = json.load(open(os.path.join(QDIR, 'ch8_numbers.json')))
ETT_H = [96, 192, 336, 720]
FIRST_SECTION = 'Data used in this chapter'          # the ETT chart comes before the first \section of the deck


def have(*names):
    """As generate_all_charts.have: every cache file exists."""
    return all(os.path.exists(os.path.join(QDIR, 'cache', n + '.npz')) for n in names)


def any_of(*names):
    return any(have(n) for n in names)


def ek(d, m, h, L=None):
    dl = {'patchtst': 336, 'itrans': 96, 'autoformer': 96}[m]
    return f'ch8_ett_{d}_{m}_{h}' + (f'_L{L}' if L and L != dl else '')


EPF = have('ch8_tft_epf_2015', 'ch8_tft_epf_2016')
AVAIL = {
    'attn_map': have(ek('ETTh1', 'patchtst', 96)),
    'autoformer': have(*[ek('ETTm2', 'autoformer', h) for h in ETT_H]) and 'autoformer' in NUM,
    'tft_elec': have('ch8_tft_elec'),
    'tft_interp': EPF, 'tft_epf_scores': EPF, 'tft_fan': EPF,
    'patch_scores': any_of(*[ek(d, 'patchtst', h) for d in ('ETTh1', 'ETTm2') for h in ETT_H]),
    'patch_example': any_of(*[ek('ETTm2', 'patchtst', h) for h in ETT_H]),
    'lookback': any_of(*[ek('ETTh1', m, 96, L) for m in ('patchtst', 'itrans') for L in (96, 192, 336, 720)
                         if L != {'patchtst': 336, 'itrans': 96}[m]]),
    'itrans_scores': any_of(*[ek(d, 'itrans', h) for d in ('ETTh1', 'ETTm2') for h in ETT_H]),
    'itrans_attn': have(ek('ETTh1', 'itrans', 96)),
    'ett_all': any_of(*[ek(d, m, h) for d in ('ETTh1', 'ETTm2') for m in ('patchtst', 'itrans') for h in ETT_H]),
}
CANDIDATES = ['ett_data', 'attn_map', 'cost', 'autocorr', 'autoformer', 'tft_elec', 'tft_interp', 'epf_data',
              'tft_epf_scores', 'tft_fan', 'patch_scores', 'patch_example', 'lookback', 'itrans_scores', 'itrans_attn',
              'ett_all']


def _deck_blocks():
    """BLOCKS and SECTIONS from the deck: each chart at its position in the .tex, under the title of its section."""
    s = open(os.path.join(ROOT, TEX + '.tex'), encoding='utf-8').read()
    end = s.find(r'\section{References}')
    body = s[:end] if end > 0 else s
    secs = [(m.start(), m.group(1)) for m in re.finditer(r'\\section\{([^{}]*)\}', body)]
    found = []
    for a in CANDIDATES:
        if a in AVAIL and not AVAIL[a]:
            continue
        m = re.search(r'includegraphics[^{]*\{aits_ch8_' + re.escape(a) + r'(\.\w+)?\}', body)
        if m is None:
            raise SystemExit(f'ch8: the chart aits_ch8_{a} is not in {TEX}.tex')
        before = [t for p, t in secs if p < m.start()]
        found.append((m.start(), a, before[-1] if before else FIRST_SECTION))
    found.sort()
    key = lambda t: re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')[:40]      # noqa: E731
    blocks = [(a, 'aits_ch8_' + a, key(t)) for _, a, t in found]
    return blocks, {key(t): t.replace('--', '–') for _, _, t in found}


BLOCKS, SECTIONS = _deck_blocks()

PFX = {'ett_data': 'ed', 'attn_map': 'am', 'cost': 'co', 'autocorr': 'ac', 'autoformer': 'af', 'tft_elec': 'te',
       'tft_interp': 'ti', 'epf_data': 'ep', 'tft_epf_scores': 'eps', 'tft_fan': 'tf', 'patch_scores': 'ps',
       'patch_example': 'px', 'lookback': 'lb', 'itrans_scores': 'is', 'itrans_attn': 'ia', 'ett_all': 'ea'}

L = dict(h1='Chapter 8 · Attention and Transformers for forecasting',
         note='The slide of the lecture is on the left, the same figure on the right, drawn in the browser from the same data '
              'and the same network outputs. ETTh1 and ETTm2 are the hourly and the 15-minute electricity transformer '
              'temperature data; PatchTST is the patch time-series Transformer, iTransformer the inverted Transformer and '
              'TFT the Temporal Fusion Transformer; LEAR is the lasso-estimated autoregression of the price benchmark. The '
              '▶ button moves one parameter of the figure step by step: the channel, the query patch, the look-back window, '
              'the end of the input window, the horizon, the number of test days scored, the largest lag shown, the year, '
              'the hours of the day scored, the week, the query token or the forecast horizon of a Diebold–Mariano test.',
         src='Data: ETTh1 and ETTm2, Zhou et al. (2021); day-ahead prices of France and Belgium with the French generation and '
             'load forecasts, Lago et al. (2021); UCI electricity load diagrams, 370 customers. Published values: Nie et al. '
             '(2023), Table 3; Liu et al. (2024), Table 10; Wu et al. (2021), Table 1; Lim et al. (2021), Table 2. The '
             'forecasts, attention maps and selection weights of the networks come from the code of the chapter; the '
             'decomposition and auto-correlation, the attention costs, the lag profiles, the scores, the coverage, the q-Risk '
             'and the Diebold–Mariano tests are computed in the browser.')

CHANNELS = [('0', 'HUFL (high useful load)'), ('1', 'HULL (high useless load)'), ('2', 'MUFL (middle useful load)'),
            ('3', 'MULL (middle useless load)'), ('4', 'LUFL (low useful load)'), ('5', 'LULL (low useless load)'),
            ('6', 'OT (oil temperature)')]
MEAS = [('0', 'MSE (mean squared error)'), ('1', 'MAE (mean absolute error)')]
H_OPTS = [(str(h), f'H = {h}') for h in ETT_H]


def widgets():
    W = {
     'ett_data': (select('ed-c', 'Channel', CHANNELS, '6') + play('ed'), charts('ed-a', 'ed-b')),
     'attn_map': (slider('am-q', 'Query patch (row)', 1, 42, 1, 42)
                  + select('am-m', 'Attention map', [('0', 'Mean over 512 test windows')], '0') + play('am'),
                  charts('am-a', 'am-b')),
     'cost': (slider('co-l', 'Look-back window L', 96, 1440, 16, 336)
              + select('co-p', 'Patch length P', [(str(p), str(p)) for p in (8, 12, 16, 24, 32, 64)], '16')
              + select('co-s', 'Stride S', [(str(s), str(s)) for s in (4, 8, 16)], '8') + play('co'), charts('co-c')),
     'autocorr': (slider('ac-s', 'End of the 96-hour input window', 11520, 14400, 1, 13020) + play('ac'),
                  charts('ac-a', 'ac-b')),
     'autoformer': (select('af-m', 'Measure', MEAS, '0') + select('af-h', 'Horizon (right)', H_OPTS, '96') + play('af'),
                    charts('af-a', 'af-b')),
     'tft_elec': (slider('te-d', 'Test days scored', 1, 7, 1, 7)
                  + select('te-o', 'Forecast origins', [('h', 'Every hourly origin of the test week'),
                                                        ('d', 'Daily origins at 00:00, models of Chapter 6')], 'h')
                  + play('te'), charts('te-a', 'te-b')),
     'tft_interp': (select('ti-f', 'Fit (prices)', [('mean', 'Mean of the 2015 and 2016 fits'), ('2015', 'Fit for 2015'),
                                                    ('2016', 'Fit for 2016')], 'mean')
                    + slider('ti-l', 'Largest lag shown (hours)', 24, 168, 24, 168) + play('ti'), charts('ti-a', 'ti-b')),
     'epf_data': (select('ep-s', 'Daily statistic', [('0', 'Daily mean'), ('1', 'Daily maximum'), ('2', 'Daily minimum')], '0')
                  + select('ep-y', 'Years', [('all', '2011 to 2016')], 'all') + play('ep'), charts('ep-c')),
     'tft_epf_scores': (select('eps-m', 'Measure', [('0', 'MAE (mean absolute error)'), ('1', 'RMSE (root mean squared error)')], '0')
                        + select('eps-h', 'Hours of the day scored', [('0', 'All 24 hours'), ('1', 'Hours 0 to 5'),
                                                                      ('2', 'Hours 6 to 11'), ('3', 'Hours 12 to 17'),
                                                                      ('4', 'Hours 18 to 23')], '0') + play('eps'),
                        charts('eps-a', 'eps-b')),
     'tft_fan': (select('tf-m', 'Market', [('BE', 'Belgium'), ('FR', 'France')], 'BE')
                 + slider('tf-w', 'First day of the week', 0, 724, 1, 683) + play('tf'), charts('tf-c')),
     'patch_scores': (select('ps-m', 'Measure', MEAS, '0') + select('ps-h', 'Horizon (bottom)', H_OPTS, '96') + play('ps'),
                      charts('ps-a', 'ps-b', 'ps-c')),
     'patch_example': (select('px-h', 'Horizon', H_OPTS, '336') + select('px-c', 'Channel', CHANNELS, '6') + play('px'),
                       charts('px-a')),
     'lookback': (select('lb-m', 'Measure', MEAS, '0') + select('lb-l', 'Look-back (right)', [('96', 'L = 96')], '96')
                  + play('lb'), charts('lb-a', 'lb-b')),
     'itrans_scores': (select('is-m', 'Measure', MEAS, '0') + select('is-h', 'Horizon (bottom)', H_OPTS, '96') + play('is'),
                       charts('is-a', 'is-b', 'is-c')),
     'itrans_attn': (select('ia-d', 'Data set', [('ETTh1', 'ETTh1'), ('ETTm2', 'ETTm2')], 'ETTh1')
                     + select('ia-h', 'Horizon', H_OPTS, '96') + select('ia-q', 'Query token (row)', [('6', 'OT')], '6')
                     + play('ia'), charts('ia-a', 'ia-b')),
     'ett_all': (select('ea-m', 'Measure', MEAS, '0') + select('ea-h', 'Horizon of the test', H_OPTS, '96')
                 + select('ea-p', 'Diebold–Mariano test', [('0', 'PatchTST against iTransformer'),
                                                           ('1', 'PatchTST against Autoformer'),
                                                           ('2', 'iTransformer against Autoformer')], '0') + play('ea'),
                 charts('ea-a', 'ea-b')),
    }
    return {a: W[a] for a, _, _ in BLOCKS}


def _date(s):
    """2018-04-11 12:00:00 -> 11 April 2018."""
    import datetime
    try:
        return datetime.date.fromisoformat(s[:10]).strftime('%d %B %Y').lstrip('0')
    except ValueError:
        return s


f = lambda x, d=0: f'{x:,.{d}f}'.replace('-', '−')                      # noqa: E731
pc = lambda x, d=1: f(100 * x, d) + '%'                                    # noqa: E731
pv = lambda p: '< 0.001' if p < 0.001 else f(p, 3)                         # noqa: E731
pp = lambda p: 'p < 0.001' if p < 0.001 else f'p = {f(p, 3)}'             # noqa: E731


def _dm(a, b, h=96):
    """Diebold-Mariano test of generate_all_charts on the window-level squared errors of two cached runs."""
    sys.path.insert(0, QDIR)
    import generate_all_charts as g
    ra, rb = g.cache(a), g.cache(b)
    if ra is None or rb is None:
        raise KeyError(a)
    return g.dm_test(ra['se_w'] - rb['se_w'], h=h)


def _acorr_top():
    """Top lags of the auto-correlation chart with their R, recomputed with the code of fig_autocorr."""
    import math
    import numpy as np
    sys.path.insert(0, QDIR)
    import generate_all_charts as g
    a, b, _ = g.ROWS['ETTh1']
    ot = g.ett_frame('ETTh1')['OT'].values
    z = (ot - ot[:a].mean()) / ot[:a].std()
    x = z[b + 1500 - 96:b + 1500]
    xp = np.r_[np.full(12, x[0]), x, np.full(12, x[-1])]
    seas = x - np.convolve(xp, np.ones(25) / 25, mode='valid')
    F = np.fft.rfft(seas)
    R = np.fft.irfft(F * np.conj(F), n=96)
    R = R / R[0]
    return sorted((int(t), float(R[t])) for t in NUM['autocorr']['top_lags'][:int(math.log(96))])


def _qa_core():
    E, W, A, P = NUM['ett_data'], NUM['worked'], NUM['autocorr'], NUM['epf_data']
    h1, m2 = E['ETTh1'], E['ETTm2']
    wp = W['patch']
    lag = _acorr_top()
    return {
     'ett_data': ('The models are trained on July 2016 to June 2017 and tested on late October 2017 to February 2018. How do '
                  'the oil temperatures of the two periods compare?',
                  f"The test period is colder. On ETTh1 the mean oil temperature (OT) is {f(h1['ot_mean_tr'], 1)} degrees in the "
                  f"training split and {f(h1['ot_mean_te'], 1)} in the test split; on ETTm2 {f(m2['ot_mean_tr'], 1)} and "
                  f"{f(m2['ot_mean_te'], 1)}. The channels are standardised with the training moments only, so the test "
                  f"inputs lie in the lower part of the training range. The splits have {f(h1['n_tr'])}, {f(h1['n_va'])} and "
                  f"{f(h1['n_te'])} hours (ETTh1) and {f(m2['n_tr'])}, {f(m2['n_va'])} and {f(m2['n_te'])} quarter-hours "
                  '(ETTm2); every score of the chapter describes autumn and winter of one transformer.'),
     'cost': (f"How many attention scores per layer and head does PatchTST compute at L = {wp['L']}, against time-step tokens?",
              f"N = ⌊(L − P)/S⌋ + 2 = ⌊({wp['L']} − {wp['P']})/{wp['S']}⌋ + 2 = {wp['N']} patches, so {f(wp['scores_patch'])} "
              f"scores against L² = {f(wp['scores_point'])}: {f(wp['ratio'])} times fewer. The variate tokens of iTransformer "
              f"on ETTh1 give {W['itrans']['tokens_h1']} tokens and {W['itrans']['scores_h1']} scores, whatever the look-back. "
              f"ProbSparse attention of Informer keeps about 5⌈ln L⌉ L = {f(NUM['cost']['prob'][2])} scores at L = 336, a cut "
              'against L² but still more than the patches.'),
     'autocorr': ('Which lags does the auto-correlation mechanism aggregate in this window, and is the daily lag among them?',
                  f"With c = 1 and L = 96 it keeps k = ⌊ln 96⌋ = {A['k']} lags: "
                  + ', '.join(f"{t} (R = {f(v, 3)})" for t, v in lag)
                  + f". The daily lag is not among them, although R(24) = {f(A['R24'], 2)} and R(12) = {f(A['R12'], 2)} show the "
                  'daily cycle in the seasonal part. The correlation is circular, R(τ) = R(96 − τ), so lag 95 repeats lag 1 and the '
                  'short lags dominate the ranking; the aggregation by lags helps only when the period dominates the short lags.'),
     'epf_data': ('How strongly are the French and Belgian prices coupled, and which inputs are known on the day before?',
                  f"The hourly prices of the two markets have correlation {f(P['corr_FR_BE'], 2)} over "
                  f"{_date(P['first'])} to {_date(P['last'])}. Spikes go both ways: the highest hour is {f(P['max']['FR'], 1)} "
                  f"EUR/MWh in France and {f(P['max']['BE'], 1)} in Belgium ({_date(P['max_day_BE'])}), the lowest "
                  f"{f(P['min']['FR'], 0)} in both. The French load forecast has correlation {f(P['corr_e_FR'], 2)} with the "
                  f"French price and the French generation forecast {f(P['corr_c_FR'], 2)}; both are published before the "
                  'auction and are known future inputs of the TFT. No Belgian covariate is in the benchmark.'),
    }


def _qa_nets():
    """Questions and answers of the blocks with trained networks; a block whose numbers are not in ch8_numbers.json yet
    gets no answer (its block is left out until the caches exist)."""
    Q = {}
    try:
        At = NUM['patch']['attn']
        Q['attn_map'] = ('Does the mean attention map of PatchTST pick out the patch one day earlier?',
                         f"No. The mean map is close to uniform: its largest cell is {pc(At['max_cell'])}, against "
                         f"{pc(At['uniform'])} for uniform weights over {At['n']} patches. The mean weight at a distance of 3 "
                         f"patches (24 hours) is {pc(At['lag3'])}, at the next patch {pc(At['lag_profile'][1])} and on the patch "
                         f"itself {pc(At['diag_mean'])}; no daily cycle appears. The first patch receives "
                         f"{pc(At['first_patch_share'])} of the attention and the last, which ends at the forecast origin, "
                         f"{pc(At['last_patch_share'])}. The map is a mean over 512 test windows of the oil temperature channel "
                         'in the last layer; single windows and single heads are sharper, and averaging them flattens the map.')
    except KeyError:
        pass
    try:
        m = NUM['autoformer']['m']
        Q['autoformer'] = ('Does Autoformer reproduce Table 1 of Wu et al. (2021) on ETTm2?',
                           'Test MSE (mean squared error): ' + ', '.join(f"{f(m[f'ETTm2_{h}']['mse'], 3)} at {h}" for h in ETT_H)
                           + ' against ' + ', '.join(f(NUM['pub']['autoformer_ETTm2'][str(h)][0], 3) for h in ETT_H)
                           + ' reported. Informer, as reported in the same table, has '
                           + ', '.join(f(NUM['pub']['informer_ETTm2'][str(h)][0], 3) for h in ETT_H)
                           + '. Epochs run before early stopping: '
                           + ', '.join(f"{m[f'ETTm2_{h}']['epochs']}" for h in ETT_H) + '.')
    except KeyError:
        pass
    try:
        T_ = NUM['tft_elec']
        dl = T_.get('daily', {})
        Q['tft_elec'] = ('Is the TFT of this chapter as accurate as the published TFT on the test week?',
                         f"Not quite: P50 q-Risk {f(T_['p50'], 3)} and P90 q-Risk {f(T_['p90'], 3)}, against {f(T_['pub']['TFT'][0], 3)} "
                         f"and {f(T_['pub']['TFT'][1], 3)} reported by Lim et al. (2021, Table 2), and {f(T_['pub']['DeepAR'][0], 3)} and "
                         f"{f(T_['pub']['DeepAR'][1], 3)} reported for DeepAR. The 0.1 to 0.9 interval covers {pc(T_['cover80'])} of "
                         f"the hours (nominal 80%). Training ran {T_['epochs']} epochs and kept the weights of epoch "
                         f"{T_['best']}, against up to 100 epochs and a random search in the paper. "
                         + ('On the 7 daily origins of Chapter 6, P50 (and P90) q-Risk: ' + '; '.join(
                             f"{k} {f(v['p50'], 3)}" + (f" ({f(v['p90'], 3)})" if 'p90' in v else '') for k, v in dl.items())
                            + '.' if dl else ''))
    except KeyError:
        pass
    try:
        I_ = NUM['tft_interp']
        top = lambda d: max(d, key=d.get)                           # noqa: E731
        Q['tft_interp'] = ('Which past input does the TFT weight most on the prices, and at which lags does it attend?',
                           f"{top(I_['epf_past'])}, with a mean selection weight of {pc(I_['epf_past'][top(I_['epf_past'])])}; "
                           'among the known future inputs ' + top(I_['epf_future']).lower() + ' with '
                           f"{pc(I_['epf_future'][top(I_['epf_future'])])}. Attention by lag on the prices: 24 hours "
                           f"{pc(I_['epf_lag']['24'], 2)}, 168 hours {pc(I_['epf_lag']['168'], 2)}, mean over lags "
                           f"{pc(I_['epf_lag']['mean'], 2)}; the largest weights at lags "
                           f"{', '.join(map(str, I_['epf_lag']['top']))} hours."
                           + (f" On the electricity data: 24 hours {pc(I_['elec_lag']['24'], 2)}, 168 hours "
                              f"{pc(I_['elec_lag']['168'], 2)}." if 'elec_lag' in I_ else '')
                           + ' The weights rank inputs inside one fitted model; they are not causal effects.')
    except KeyError:
        pass
    try:
        T_ = NUM['tft_epf']
        mm, dm = T_['m'], T_['dm']
        mk = {'FR': 'France', 'BE': 'Belgium'}
        worse = all(mm[f'{m}|TFT (median)'] > mm[f'{m}|LEAR'] for m in ('FR', 'BE'))
        Q['tft_epf_scores'] = ('Is the TFT with covariates more accurate than LEAR on the two test years?',
                               ('No, in neither market. ' if worse else '') + '; '.join(f"{mk[m]}: MAE TFT {f(mm[f'{m}|TFT (median)'], 2)}, LEAR {f(mm[f'{m}|LEAR'], 2)}, "
                                         f"naive {f(mm[f'{m}|Naive'], 2)} EUR/MWh, Diebold–Mariano test against LEAR "
                                         f"t = {f(dm[f'{m}|LEAR']['hln'], 2)}, {pp(dm[f'{m}|LEAR']['p'])}"
                                         for m in ('FR', 'BE'))
                               + f". The loss of a day is the sum of its 24 absolute errors, over {T_['n_days']} test days; a "
                               'negative t means a smaller loss of the TFT. LEAR is re-estimated every day, the TFT once a year.')
        w = T_['week']
        Q['tft_fan'] = ('How often do the Belgian prices fall inside the 0.1 to 0.9 quantiles of the TFT?',
                        f"Over both test years {pc(mm['BE|cover80'])} of the hours in Belgium and {pc(mm['FR|cover80'])} in "
                        f"France, for a nominal 80%; the mean width is {f(mm['BE|width80'], 1)} and {f(mm['FR|width80'], 1)} "
                        f"EUR/MWh. In Belgium {pc(mm['BE|below0.1'])}, {pc(mm['BE|below0.5'])} and {pc(mm['BE|below0.9'])} of "
                        f"the prices lie below the 0.1, 0.5 and 0.9 quantiles. In the week from {_date(w['first'])} the "
                        f"coverage is {pc(w['cover'])}, the MAE of the median {f(w['mae_tft'], 2)} and of LEAR "
                        f"{f(w['mae_lear'], 2)} EUR/MWh. Coverage over all hours is marginal: it says nothing about the hours "
                        'with spikes.')
    except KeyError:
        pass
    try:
        Pm = NUM['patch']
        m = Pm['m']
        Q['patch_scores'] = ('Does PatchTST reproduce Table 3 of Nie et al. (2023)?',
                             'Test MSE on ETTh1: ' + ', '.join(f"{f(m[f'ETTh1_{h}']['mse'], 3)} at {h}" for h in ETT_H)
                             + ' (reported: ' + ', '.join(f(NUM['pub']['patchtst_ETTh1'][str(h)][0], 3) for h in ETT_H)
                             + '); on ETTm2: ' + ', '.join(f"{f(m[f'ETTm2_{h}']['mse'], 3)} at {h}" for h in ETT_H)
                             + ' (reported: ' + ', '.join(f(NUM['pub']['patchtst_ETTm2'][str(h)][0], 3) for h in ETT_H)
                             + f"). Mean relative gap in MSE: {f(Pm['avg_gap']['ETTh1'], 1)}% on ETTh1 and "
                             f"{f(Pm['avg_gap']['ETTm2'], 1)}% on ETTm2, with one seed.")
        ex = Pm['example']
        Q['patch_example'] = ('Does one forecast window show how accurate PatchTST is?',
                              f"No. On the window from {_date(ex['start'])} the MAE of PatchTST is {f(ex['mae_patch'], 2)} "
                              'degrees; the scores of the tables average all test windows. Errors grow with the lead time: at '
                              f"H = 720 the MSE is {f(Pm['mse_h_720']['first'], 3)} over the first 96 steps and "
                              f"{f(Pm['mse_h_720']['last'], 3)} over the last 96.")
    except KeyError:
        pass
    try:
        Lb = NUM['lookback']
        Lb, Ab = NUM['lookback'], NUM['ablation']
        d96 = _dm('ch8_ett_ETTh1_patchtst_96_L96', 'ch8_ett_ETTh1_itrans_96')
        dab = _dm('ch8_abl_nopatch', 'ch8_ett_ETTh1_patchtst_96')
        Q['lookback'] = ('Does a longer look-back window lower the test MSE of both models?',
                         'Only for PatchTST: ' + ', '.join(f"L = {k}: {f(v, 3)}" for k, v in Lb['patchtst'].items())
                         + '. iTransformer gains nothing beyond L = 96: ' + ', '.join(f"L = {k}: {f(v, 3)}" for k, v in Lb['itrans'].items())
                         + f" (ETTh1, H = 96). At L = 96 the two models are not separated: Diebold–Mariano t = {f(d96['hln'], 2)}, "
                         f"{pp(d96['p'])}. In the ablation of Table 10 of Nie et al. (2023), mixing the channels raises the MSE "
                         f"from {f(Ab['pci']['mse'], 3)} to {f(Ab['mix']['mse'], 3)} with patches and from {f(Ab['nopatch']['mse'], 3)} "
                         f"to {f(Ab['none']['mse'], 3)} with time steps; time steps against patches, {f(Ab['nopatch']['mse'], 3)} "
                         f"against {f(Ab['pci']['mse'], 3)}, is not significant (t = {f(dab['hln'], 2)}, {pp(dab['p'])}). "
                         f"Patches cut the training time from {f(Ab['nopatch']['secs'] / 60)} to {f(Ab['pci']['secs'] / 60)} minutes.")
    except KeyError:
        pass
    try:
        Im = NUM['itrans']
        m = Im['m']
        Q['itrans_scores'] = ('Does iTransformer reproduce Table 10 of Liu et al. (2024)?',
                              'Test MSE on ETTh1: ' + ', '.join(f"{f(m[f'ETTh1_{h}']['mse'], 3)} at {h}" for h in ETT_H)
                              + ' (reported: ' + ', '.join(f(NUM['pub']['itrans_ETTh1'][str(h)][0], 3) for h in ETT_H)
                              + '); on ETTm2: ' + ', '.join(f"{f(m[f'ETTm2_{h}']['mse'], 3)} at {h}" for h in ETT_H)
                              + ' (reported: ' + ', '.join(f(NUM['pub']['itrans_ETTm2'][str(h)][0], 3) for h in ETT_H)
                              + f"). Mean relative gap in MSE: {f(Im['avg_gap']['ETTh1'], 1)}% and "
                              f"{f(Im['avg_gap']['ETTm2'], 1)}%.")
        a = Im['attn']
        io = a['labels'].index('OT')
        Q['itrans_attn'] = ('Which token does the oil temperature attend to most?',
                            (f"OT itself, with {pc(a['OT_self'])} of the row; next {a['OT_next']} with {pc(a['OT_next_w'])}, " if a['OT_top'] == 'OT' else
                             f"{a['OT_top']}, with {pc(max(a['OT_row']))} of the row; OT on itself {pc(a['OT_self'])}, ") +
                            f"against {pc(1 / len(a['labels']))} for uniform weights over {len(a['labels'])} tokens. The "
                            f"measured channels give {pc(a['time_share'])} of their attention to the 4 calendar tokens. "
                            'The map shows which channels the model combines, not why, and not a causal link.')
        _ = io
    except KeyError:
        pass
    try:
        C = NUM['compare']['dm']
        sig = [k for k, v in C.items() if v['p'] < 0.05]
        ns = [k for k, v in C.items() if v['p'] >= 0.05]
        Q['ett_all'] = ('Is PatchTST more accurate than iTransformer at every horizon?',
                        f"At {len(sig)} of the {len(C)} pairs of data set and horizon, yes. Diebold–Mariano test on the squared "
                        'error of every test window (HAC variance with H − 1 lags, Harvey–Leybourne–Newbold correction): '
                        + '; '.join(f"{k.replace('_', ', H = ')}: t = {f(v['hln'], 2)}, {pp(v['p'])}"
                                    for k, v in C.items())
                        + '. A negative t means a smaller loss of PatchTST.'
                        + (' Not separated from noise by this test: ' + ', '.join(k.replace('_', ' at H = ') for k in ns) + '.'
                           if ns else '')
                        + ' The test windows overlap, so the losses are strongly autocorrelated; the HAC variance accounts '
                          'for it.')
    except KeyError:
        pass
    return Q


def _qa():
    Q = _qa_core()
    Q.update(_qa_nets())
    return {a: Q.get(a, ('', '')) for a, _, _ in BLOCKS}


QA = _qa()

TEXT_JS = r"""window.CH8_TEXT = {
  ettData: (c, name, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, ${c} (${name}): values from ${o[d].min} to ${o[d].max}${c === 'OT' ? ' degrees' : ''}; mean ${o[d].tr} (training), ${o[d].va} (validation), ${o[d].te} (test)`)
    .concat([`Rows ${o.ETTh1.first} to ${o.ETTh1.last}: ETTh1 ${o.ETTh1.ntr}, ${o.ETTh1.nva} and ${o.ETTh1.nte} hours; ETTm2 ${o.ETTm2.ntr}, ${o.ETTm2.nva} and ${o.ETTm2.nte} quarter-hours`,
             `Training to ${o.ETTh1.et}, validation to ${o.ETTh1.ev}, test to ${o.ETTh1.last}`]),
  attn: (q, map, o) => [
    `${map}; the window on the left has its forecast origin on ${o.start}`,
    `Query patch ${q} (${o.span}): weight on itself ${o.self}` + (o.prev ? `, on the previous patch ${o.prev}` : '') + (o.back3 ? `, on the patch 24 hours earlier ${o.back3}` : '') + `; uniform weights ${o.uni}`,
    `Largest keys of this row: patches ${o.rtop}`,
    `Mean over all rows: patch itself ${o.p0}, next patch back ${o.p1}, 3 patches back (24 hours) ${o.p3}; most attended keys: patches ${o.top}; patch 42 receives ${o.last}`],
  cost: (L, P, S, o) => [
    `L = ${L}: time-step tokens give L² = ${o.point} scores per layer and head`,
    `Patches of length ${P} with stride ${S}: N = ⌊(L − P)/S⌋ + 2 = ${o.n} patches, N² = ${o.patch} scores, ${o.ratio} times fewer`,
    `ProbSparse attention of Informer: u = 5⌈ln L⌉ = ${o.u} active queries times L keys, ${o.prob} scores`,
    `Variate tokens of iTransformer on ETTh1: ${o.tok} tokens, ${o.vari} scores at every L`],
  acorr: (from, to, o) => [
    `ETTh1 oil temperature, standardised with the training moments: input window ${from} to ${to}`,
    `Range of the trend (moving average of 25 hours) ${o.tr}, of the seasonal part ${o.se}`,
    `R(24) = ${o.r24}, R(12) = ${o.r12}`,
    `Top k = ⌊ln 96⌋ = ${o.k} lags: ${o.top}, with R = ${o.rtop} and softmax weights ${o.w}` + (o.daily ? '' : '; the daily lag is not among them')],
  scores: (model, src, o) => o.sets.map(s => `${s.d}, test ${o.mt} by horizon (in brackets: ${src}): ${s.list}` + (s.gap !== null && s.gap !== undefined ? `; mean relative gap ${s.gap}% over ${s.n} horizons` : ''))
    .concat(o.sets.filter(s => s.first).map(s => `${s.d}, H = ${o.H}: MSE ${s.first} over the first ${s.n10} steps, ${s.lastv} over the last ${s.n10}; by channel: ${s.chan}`))
    .concat(o.sets.filter(s => s.npar).map(s => `${s.d}, H = ${o.H}, ${model} with look-back L = ${s.L}: ${s.npar} weights, ${s.mins} minutes, ${s.ep} epochs (best ${s.best})`)),
  informer: (H, a, b) => `H = ${H}: Autoformer ${a} (this chapter) against Informer ${b} (reported in the same table)`,
  example: (H, c, name, o) => [
    `ETTm2, ${c} (${name}), forecast origin ${o.start}, ${o.steps} steps of 15 minutes (${o.days} day${o.days === '1' ? '' : 's'})`,
    `MAE over this window: ${o.mae}${o.unit}`,
    `Test MSE of this channel over all windows (standardised): ${o.test}`],
  look: (L, mt, o, dm, abl, ab) => [
    `ETTh1, H = 96, test ${mt}: PatchTST ${o.patchtst.list}; iTransformer ${o.itrans.list}`,
    `Lowest ${mt}: PatchTST at L = ${o.patchtst.best}, iTransformer at L = ${o.itrans.best}`,
    `L = ${L}: PatchTST ${o.patchtst.here ?? '—'}` + (o.patchtst.secs ? ` (${o.patchtst.secs} minutes)` : '') + `, iTransformer ${o.itrans.here ?? '—'}` + (o.itrans.secs ? ` (${o.itrans.secs} minutes)` : '')]
    .concat(dm ? [`L = ${L}, Diebold–Mariano test of PatchTST against iTransformer on the squared error of every test window (HAC with 95 lags, HLN correction): ${dm}; negative t: PatchTST has the smaller loss`] : [])
    .concat(abl ? [`Ablation of PatchTST at L = 336, test MSE and training time: ${abl}`] : [])
    .concat(ab ? [`Time steps against patches, both channel-independent, same test: ${ab}; negative t: time steps have the smaller loss`] : []),
  variates: (d, H, tok, o) => [
    `${d}, H = ${H}, test window with forecast origin ${o.start}; row of ${tok}: largest weight on ${o.top} (${o.topv}), on itself ${o.self}; uniform ${o.uni} over ${o.n} tokens`,
    `Next largest: ${o.next}`,
    `Weights of ${tok} on the load channels: ${o.loads}`,
    `Measured channels: mean share of attention on the 4 calendar tokens ${o.time}`],
  all: (o, a, b) => o.sets.map(s => `${s.d}, H = ${o.H}, test ${o.mt}: ${s.list}; lowest: ${s.best}`)
    .concat(o.sets.map(s => s.dm ? `${s.d}, H = ${o.H}, Diebold–Mariano test of ${a} against ${b} on the squared error of ${s.dm.T} test windows (HAC with H − 1 lags, HLN correction): t = ${s.dm.t}, ${s.dm.p}; negative t: ${a} has the smaller loss`
      : `${s.d}: ${s.miss || a + ' or ' + b} is evaluated on ETTm2 only`)),
  tftElec: (days, hourly, o) => [
    `${hourly ? 'Every hourly origin' : 'Daily origins at 00:00'}, ${o.from} to ${o.to}: ${o.n} windows of 24 hours, ${o.ids} customers`,
    `q-Risk of the TFT: P10 ${o.p10}, P50 ${o.p50}, P90 ${o.p90}; coverage of the 0.1 to 0.9 interval ${o.cover} (nominal 80%)`,
    hourly ? `Reported for the test week (Lim et al., Table 2), P50 and P90: ${o.pub}` : `Same daily origins, P50 and P90 q-Risk: ${o.daily}`],
  interp: (fit, mx, o) => [
    `Prices, ${fit === 'mean' ? 'mean of the 2015 and 2016 fits' : 'fit for ' + fit}: past selection weights ${o.past}`,
    `Known future inputs: ${o.fut}`,
    `Attention by lag, prices: 24 hours ${o.p.a24}` + (o.p.a168 ? `, 168 hours ${o.p.a168}` : '') + `, mean over lags 1 to 168 ${o.p.m}; largest at lags ${o.p.top} (up to ${mx})`]
    .concat(o.e ? [`Electricity customers: 24 hours ${o.e.a24}` + (o.e.a168 ? `, 168 hours ${o.e.a168}` : '') + `, mean ${o.e.m}; largest at lags ${o.e.top}; past weights ${o.ep.past}; future weights ${o.ep.fut}`] : []),
  epfData: (period, o) => [
    `${period}: ${o.n} hourly prices per market; correlation of the French and Belgian prices ${o.corr}`,
    `Highest hour (EUR/MWh): ${o.max}; lowest: ${o.min}; mean: ${o.mean}`,
    `Correlation with the French price: French load forecast ${o.ce}, French generation forecast ${o.cc}`],
  epfScores: (mt, hours, nd, L) => L.map(r => `${r.m}, ${mt} over ${hours} of ${nd} test days (EUR/MWh): ${r.all}; by year ${r.y}`)
    .concat(L.map(r => `${r.m}, Diebold–Mariano test on the daily sum of absolute errors: TFT against LEAR ${r.dl}, against the naive forecast ${r.dn}; mean loss difference TFT minus LEAR ${r.diff} EUR/MWh per hour`)),
  fan: (m, a, b, o) => [
    `${m}, ${a} to ${b}: share of hours inside the 0.1 to 0.9 quantiles ${o.ins}; MAE of the TFT median ${o.maeT}, of LEAR ${o.maeL} EUR/MWh`,
    `All ${o.nd} test days: coverage ${o.cover} (nominal 80%), mean width ${o.width} EUR/MWh`,
    `Share of prices below the 0.1, 0.5 and 0.9 quantiles: ${o.below}`],
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
