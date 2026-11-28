"""Build the interactive page of Chapter 6 (neural networks for sequences: RNN, LSTM, TCN and DeepAR):
interactive/ch6.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch6.js, data in interactive/ch6_data.js (Quantlets/Ch_06/export_interactive.py),
readout texts in interactive/ch6_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_06/export_interactive.py && python3 latex/build_interactive_ch6.py && python3 latex/build_web_lecture.py 6

Charts without a block: none of the 15 data charts is skipped. The forecasts, quantiles and sample paths of the networks,
the gradient norms, the validation errors and the training curves come from the cached runs of the chapter's code; the
scores over a span of months, test days, customer groups or products and the receptive field are computed in the browser.
The diagrams and the photographs have no block.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 6
TEX = 'EN/Courses/chapter6_neural_networks_sequences_deepar'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_06'
NUM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Quantlets', 'Ch_06', 'ch6_numbers.json')))

# (anchor, chart file, section key), in the order of the slides
BLOCKS = [('week', 'aits_ch6_week', 'intro'),
          ('bptt', 'aits_ch6_bptt', 'rnn'),
          ('context', 'aits_ch6_context', 'gated'),
          ('tcn', 'aits_ch6_tcn', 'tcn'),
          ('adding', 'aits_ch6_adding', 'adding'),
          ('hour', 'aits_ch6_hour', 'encdec'),
          ('deepar_fan', 'aits_ch6_deepar_fan', 'deepar'),
          ('elec_data', 'aits_ch6_elec_data', 'elec'), ('elec_scores', 'aits_ch6_elec_scores', 'elec'),
          ('elec_calib', 'aits_ch6_elec_calib', 'elec'),
          ('load_scores', 'aits_ch6_load_scores', 'load'), ('seeds', 'aits_ch6_seeds', 'load'),
          ('load_prob', 'aits_ch6_load_prob', 'load'),
          ('m5_scores', 'aits_ch6_m5_scores', 'm5'), ('m5_pit', 'aits_ch6_m5_pit', 'm5')]

PFX = {'week': 'wk', 'bptt': 'bp', 'context': 'cx', 'tcn': 'tc', 'adding': 'ad', 'hour': 'lh', 'deepar_fan': 'df',
       'elec_data': 'ed', 'elec_scores': 'es', 'elec_calib': 'ec', 'load_scores': 'lo', 'seeds': 'se', 'load_prob': 'lp',
       'm5_scores': 'ms', 'm5_pit': 'mq'}

SECTIONS = dict(intro='Neural networks for sequences', rnn='Recurrent networks and backpropagation through time',
                gated='Gated recurrent networks: LSTM and GRU', tcn='Temporal convolutional networks',
                adding='Case study: long memory in the adding problem', encdec='Encoder–decoder models',
                deepar='DeepAR: an autoregressive recurrent network', elec='Case study: DeepAR on the electricity data',
                load='Deep models against the benchmarks on the Romanian load',
                m5='Global deep models: DeepAR on the M5 sales')

L = dict(h1='Chapter 6 · Neural networks for sequences: RNN, LSTM, TCN and DeepAR',
         note='The slide of the lecture is on the left, the same figure on the right, drawn in the browser from the same data '
              'and the same model outputs. The ▶ button moves one parameter of the figure step by step: the week shown, the '
              'number of steps back in time, the length of the input window, the number of residual blocks, the training '
              'iteration, the last month scored, the forecast day, the customer, the number of test days, the number of '
              'seeds averaged or the group of products.',
         src='Data: Romanian hourly electricity load, Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data; hourly load '
             'of 370 customers, UCI Machine Learning Repository (ElectricityLoadDiagrams20112014); M5, store CA_1, department '
             'FOODS_3; the adding problem with the settings of Bai, Kolter and Koltun (2018). The forecasts, quantiles and '
             'sample paths of the networks, the gradient norms and the training curves come from the code of the chapter; '
             'scores over a span of months, test days, customer groups or products and the receptive field are computed in '
             'the browser.')

MONTHS = 23
WEEKS = [('0', 'Week from 5 October 2026'), ('1', 'Week from 12 January 2026'), ('2', 'Week from 6 April 2026'),
         ('3', 'Week from 13 July 2026')]
DAYS7 = [(str(i), d) for i, d in enumerate(['5 October 2026', '6 October 2026', '7 October 2026', '8 October 2026',
                                            '9 October 2026', '10 October 2026', '11 October 2026'])]


def endm(i, label='Last month scored (from January 2025)'):
    return slider(i, label, 0, MONTHS - 1, 1, MONTHS - 1)


def widgets():
    return {
     'week': (select('wk-w', 'Week', WEEKS, '0')
              + select('wk-s', 'Forecasts shown', [('slide', 'LightGBM, LSTM, TCN, DeepAR'), ('rec', 'RNN, LSTM, GRU'),
                                                   ('other', 'MLP, TCN, encoder-decoder LSTM'),
                                                   ('bench', 'Seasonal naive, LightGBM')], 'slide') + play('wk'), charts('wk-c')),
     'bptt': (slider('bp-l', 'Steps back from the last hidden state', 0, 167, 1, 24) + play('bp'), charts('bp-a', 'bp-b')),
     'context': (select('cx-s', 'Runs', [('mean', 'Mean of three seeds, with their range'), ('0', 'Seed 2026'), ('1', 'Seed 2027'),
                                         ('2', 'Seed 2028')], 'mean')
                 + slider('cx-l', 'Input window', 0, 4, 1, 3) + play('cx'), charts('cx-c')),
     'tcn': (slider('tc-k', 'Kernel size k of the second pair of curves', 2, 9, 1, 7)
             + slider('tc-n', 'Residual blocks n', 1, 10, 1, 6) + play('tc'), charts('tc-c')),
     'adding': (slider('ad-i', 'Training iteration', 0, 7000, 100, 7000) + play('ad'), charts('ad-c')),
     'hour': (endm('lh-e') + play('lh'), charts('lh-c')),
     'deepar_fan': (select('df-d', 'Day of the sample paths', DAYS7, '0') + play('df'), charts('df-a', 'df-b')),
     'elec_data': (select('ed-a', 'First customer', []) + select('ed-b', 'Second customer', []) + play('ed'), charts('ed-h', 'ed-w')),
     'elec_scores': (slider('es-d', 'Test days scored (from 1 September 2014)', 1, 7, 1, 7)
                     + select('es-g', 'Customers', [('all', 'All 370 customers'), ('0', 'Smallest third (123 customers)'),
                                                    ('1', 'Middle third (124 customers)'), ('2', 'Largest third (123 customers)')], 'all')
                     + play('es'), charts('es-a', 'es-b')),
     'elec_calib': (select('ec-c', 'Customer', [])
                    + select('ec-m', 'Forecast shown', [('deepar', 'DeepAR'), ('noscale', 'DeepAR without scale handling')], 'deepar')
                    + play('ec'), charts('ec-a', 'ec-b')),
     'load_scores': (endm('lo-e') + play('lo'), charts('lo-a', 'lo-b')),
     'seeds': (slider('se-m', 'Seeds averaged', 1, 5, 1, 5) + endm('se-e') + play('se'), charts('se-c')),
     'load_prob': (endm('lp-e') + play('lp'), charts('lp-a', 'lp-b', 'lp-c', cls='three')),
     'm5_scores': (slider('ms-n', 'Products scored (largest by revenue)', 10, 823, 1, 823) + play('ms'), charts('ms-a', 'ms-b')),
     'm5_pit': (select('mq-b', 'Bins', [('5', '5'), ('10', '10'), ('20', '20')], '10')
                + select('mq-g', 'Products', [('0', 'All 823 products'), ('1', 'Slower-selling half (411 products)'),
                                              ('2', 'Faster-selling half (412 products)')], '0') + play('mq'), charts('mq-0', 'mq-1')),
    }


def sci(x):
    """5.3 × 10^-2 in HTML."""
    m, e = f'{x:.1e}'.split('e')
    return f'{m} × 10<sup>−{-int(e)}</sup>'


def pval(p):
    return 'p &lt; 0.001' if p < 0.0005 else f'p = {p:.3f}'


def _qa():
    f = lambda x, d=0: f'{x:,.{d}f}'                                       # noqa: E731
    sg = lambda x, d=2: f'{x:+.{d}f}'.replace('-', '−')                    # noqa: E731
    W, B, C, A, T_ = NUM['week'], NUM['bptt'], NUM['context'], NUM['adding'], NUM['tcn']
    Ld, M, S, P, E, M5 = NUM['load'], NUM['load']['m'], NUM['seeds'], NUM['deepar'], NUM['elec'], NUM['m5']
    em = E['m']
    dp, lp = P['m']['DeepAR'], P['m']['LightGBM + past errors']
    dn, ln_ = 'DeepAR (negative binomial)', 'Global LightGBM (Tweedie)'
    npar = [v['npar'] for v in A['m'].values()]
    return {
     'week': ('Does the week from 5 October 2026 show which model forecasts the load best?',
              f"No. In this week the MAE is {f(W['mae']['lgb'])} MW for LightGBM, {f(W['mae']['lstm'])} MW for the LSTM, "
              f"{f(W['mae']['tcn'])} MW for the TCN and {f(W['mae']['deepar'])} MW for the median of DeepAR, and the seasonal "
              f"naive forecast has {f(W['mae']['snaive'])} MW. One week of 168 hours ranks nothing: over the {Ld['n_days']} "
              f"forecast days the seasonal naive has {f(M['snaive']['mae'])} MW and LightGBM {f(M['lgb']['mae'])} MW."),
     'bptt': ('▶ moves the lag. How much of the gradient norm of the last step is left 24 and 167 steps back after training?',
              f"24 steps back: RNN {sci(B['rnn_trained']['r24'])}, LSTM {sci(B['lstm_trained']['r24'])}, GRU "
              f"{sci(B['gru_trained']['r24'])} of the last-step norm. 167 steps back: RNN {sci(B['rnn_trained']['r167'])}, LSTM "
              f"{sci(B['lstm_trained']['r167'])}, GRU {sci(B['gru_trained']['r167'])}. The norm shrinks geometrically with the "
              'distance (a straight line on the logarithmic scale), so the inputs of a week ago barely influence the weights.'),
     'context': ('Does a longer input window always lower the validation error of the recurrent networks?',
                 f"No. With 24 hours the mean validation MAE is RNN {f(C['rnn']['mean'][0])}, LSTM {f(C['lstm']['mean'][0])}, GRU "
                 f"{f(C['gru']['mean'][0])} MW; with 168 hours {f(C['rnn']['mean'][3])}, {f(C['lstm']['mean'][3])} and "
                 f"{f(C['gru']['mean'][3])} MW; with 336 hours {f(C['rnn']['mean'][4])}, {f(C['lstm']['mean'][4])} and "
                 f"{f(C['gru']['mean'][4])} MW. The lowest mean error is at {C['rnn']['best']} hours for the RNN, at "
                 f"{C['lstm']['best']} hours for the LSTM and at {C['gru']['best']} hours for the GRU."),
     'tcn': ('How many residual blocks with kernel size 3 does the network need to see one week of hourly data, with and '
             'without dilation?',
             f"Six blocks with dilation, R = 1 + 2 · 2 · (2<sup>6</sup> − 1) = {T_['k3n6']} hours, against {T_['plain_week']} "
             f"blocks without dilation, where R = 1 + 4n. One year of hours needs {T_['dil_year']} dilated blocks "
             f"({f(T_['k3n12'])} hours) or {f(T_['plain_year'])} blocks without dilation: the dilated field grows "
             'exponentially with the depth, the plain one linearly.'),
     'adding': ('Which networks solve the adding problem with T = 200, and after how many iterations?',
                f"The GRU and the TCN: their test MSE falls below 0.01 after {f(A['m']['GRU']['solved_at'])} iterations (GRU) "
                f"and {f(A['m']['TCN']['solved_at'])} (TCN); after 7,000 iterations it is {sci(A['m']['GRU']['final'])} and "
                f"{sci(A['m']['TCN']['final'])}. The LSTM ({f(A['m']['LSTM']['final'], 3)} with SGD, "
                f"{f(A['m']['LSTM (Adam)']['final'], 3)} with Adam) and the RNN ({f(A['m']['RNN']['final'], 3)}) stay at the "
                f"error of always predicting 1, although the five networks have a comparable size ({f(min(npar))} to "
                f"{f(max(npar))} weights)."),
     'hour': ('At which hours is LightGBM ahead of the networks, and when is the error of every model largest?',
              f"LightGBM is ahead at night: {f(M['lgb']['mae_hour'][3])} MW at 03:00 against {f(M['lstm']['mae_hour'][3])} MW "
              f"for the LSTM and {f(M['tcn']['mae_hour'][3])} MW for the TCN. The error peaks at midday for every model: at "
              f"12:00 LightGBM {f(M['lgb']['mae_hour'][12])}, LSTM {f(M['lstm']['mae_hour'][12])}, TCN "
              f"{f(M['tcn']['mae_hour'][12])} MW, when the load depends on rooftop solar output. The step-by-step decoders "
              f"have {f(M['seq2seq']['mae_hour'][3])} and {f(M['seq2seq']['mae_hour'][12])} MW (encoder-decoder LSTM) and "
              f"{f(M['deepar']['mae_hour'][3])} and {f(M['deepar']['mae_hour'][12])} MW (DeepAR) at the two hours."),
     'deepar_fan': ('Is the spread of the DeepAR forecast the same at every hour of the forecast day?',
                    f"No: over the {Ld['n_days']} forecast days the mean width of the 90% interval is "
                    f"{f(P['fan']['width90_h0'])} MW at 00:00, {f(P['fan']['width90_h12'])} MW at 12:00 and "
                    f"{f(P['fan']['width90_h23'])} MW at 23:00; the pattern is learned, not assumed. In this week "
                    f"{f(100 * P['fan']['inside90'], 1)}% of the 168 hours fall inside the 90% interval. Each sample path is one "
                    'possible day: every draw is fed back into the network, so the hours of a path move together.'),
     'elec_data': ('Why does one network for the 370 customers need to handle the scale of each series?',
                   f"The scales span four orders of magnitude: the smallest active customer has a mean load of "
                   f"{f(E['size']['min'], 1)} kW, the median customer {f(E['size']['median'])} kW and the largest "
                   f"{f(E['size']['max'])} kW, and the ten largest carry {f(100 * E['size']['top10_share'])}% of the total load. "
                   'After division by the mean load the daily and weekly cycles have a similar relative size, and this is what '
                   'one network can share across customers.'),
     'elec_scores': ('Is DeepAR the most accurate of the four methods on the seven test days?',
                     f"No: the global LightGBM has ND {f(em['Global LightGBM']['nd'], 3)} against {f(em['DeepAR']['nd'], 3)} for "
                     f"DeepAR (Diebold–Mariano statistic {sg(E['dm']['Global LightGBM']['hln'])} on the 168 hourly losses, "
                     f"{pval(E['dm']['Global LightGBM']['p'])}). DeepAR beats the seasonal naive forecast "
                     f"({f(em['Seasonal naive (168)']['nd'], 3)}; {pval(E['dm']['Seasonal naive (168)']['p'])}) and is close to "
                     f"the ND of {E['paper']['DeepAR']['nd']} of the paper. Without scale handling the ND is "
                     f"{f(em['DeepAR without scale handling']['nd'], 3)}; on the largest third of the customers it is "
                     f"{f(em['DeepAR without scale handling']['nd_large'], 3)}, against {f(em['DeepAR']['nd_large'], 3)} with scaling."),
     'elec_calib': ('How close are the quantiles of DeepAR to the diagonal?',
                    f"The shares of observations below the 0.1, 0.5 and 0.9 quantiles are {f(em['DeepAR']['coverage'][1], 2)}, "
                    f"{f(em['DeepAR']['coverage'][9], 2)} and {f(em['DeepAR']['coverage'][17], 2)}, and the 80% interval covers "
                    f"{f(100 * em['DeepAR']['cover80'], 1)}%. Without scale handling the shares are "
                    f"{f(em['DeepAR without scale handling']['coverage'][1], 2)}, {f(em['DeepAR without scale handling']['coverage'][9], 2)} "
                    f"and {f(em['DeepAR without scale handling']['coverage'][17], 2)}, and the coverage is "
                    f"{f(100 * em['DeepAR without scale handling']['cover80'], 1)}%. Seven days are a short test period."),
     'load_scores': (f"Does any network beat LightGBM on the {Ld['n_days']} forecast days?",
                     f"Not in MAE: LightGBM has {f(M['lgb']['mae'])} MW and the closest networks are the RNN "
                     f"({f(M['rnn']['mae'])} MW), the GRU ({f(M['gru']['mae'])} MW) and the TCN ({f(M['tcn']['mae'])} MW); the "
                     f"Diebold–Mariano test does not separate them from LightGBM (p = {f(Ld['dm_lgb']['rnn']['p'], 3)}, "
                     f"{f(Ld['dm_lgb']['gru']['p'], 3)} and {f(Ld['dm_lgb']['tcn']['p'], 3)}). In RMSE the three are below LightGBM: "
                     f"{f(M['rnn']['rmse'])}, {f(M['gru']['rmse'])} and {f(M['tcn']['rmse'])} MW against {f(M['lgb']['rmse'])} MW "
                     f"(the LSTM has {f(M['lstm']['rmse'])} MW). "
                     f"Every network beats the seasonal naive forecast ({f(M['snaive']['mae'])} MW)."),
     'seeds': ('▶ increases the number of seeds averaged. What does averaging the five runs change?',
               f"Single runs of one architecture differ: RNN from {f(S['k']['rnn']['min'])} to {f(S['k']['rnn']['max'])} MW, LSTM "
               f"{f(S['k']['lstm']['min'])} to {f(S['k']['lstm']['max'])} MW, TCN {f(S['k']['tcn']['min'])} to "
               f"{f(S['k']['tcn']['max'])} MW; for the first two seeds of the RNN the mean difference is "
               f"{sg(S['k']['rnn']['pair_dm']['dbar'], 1)} MW (Diebold–Mariano {pval(S['k']['rnn']['pair_dm']['p'])}). The "
               f"average of the five runs has {f(S['k']['rnn']['ens'])} MW (RNN), {f(S['k']['tcn']['ens'])} MW (TCN) and "
               f"{f(S['k']['lstm']['ens'])} MW (LSTM), against {f(S['lgb'])} MW for LightGBM; the test does not separate the "
               f"averaged networks from LightGBM (p = {f(S['k']['rnn']['dm']['p'], 3)}, {f(S['k']['tcn']['dm']['p'], 3)} and "
               f"{f(S['k']['lstm']['dm']['p'], 3)})."),
     'load_prob': ('Are the intervals of DeepAR calibrated on the Romanian load?',
                   f"No, they are too narrow: the 90% interval covers {f(100 * dp['cover90'], 1)}% of the observations with a mean "
                   f"width of {f(dp['width90'])} MW, against {f(100 * lp['cover90'], 1)}% and {f(lp['width90'])} MW for LightGBM "
                   f"with past errors. The PIT histogram is U-shaped: {f(100 * dp['pit_tails'], 1)}% of the observations fall "
                   f"outside the 90% interval. The CRPS is {f(dp['crps'])} MW against {f(lp['crps'])} MW (Diebold–Mariano "
                   f"statistic {sg(P['dm']['hln'])} on the daily CRPS, {pval(P['dm']['p'])})."),
     'm5_scores': ('From which products does the lower WRMSSE of DeepAR come?',
                   f"From the fast-selling ones: the mean RMSSE of the faster half is {f(M5['rmsse_fast'][dn], 3)} against "
                   f"{f(M5['rmsse_fast'][ln_], 3)} for LightGBM, that of the slower half {f(M5['rmsse_slow'][dn], 3)} against "
                   f"{f(M5['rmsse_slow'][ln_], 3)}. Over the 823 products the WRMSSE is {f(M5['wrmsse'][dn], 3)} against "
                   f"{f(M5['wrmsse'][ln_], 3)} (difference {sg(M5['pair']['rmsse']['wdiff'], 3)}, bootstrap 95% interval "
                   f"[{sg(M5['pair']['rmsse']['ci'][0], 3)}, {sg(M5['pair']['rmsse']['ci'][1], 3)}]). For the quantiles the WSPL "
                   f"of DeepAR is {f(M5['wspl'][dn], 4)}, that of the negative binomial law around the 28-day mean "
                   f"{f(M5['wspl']['Negative binomial around the 28-day mean'], 4)}; the difference to the law around LightGBM "
                   f"({f(M5['wspl']['Negative binomial around LightGBM'], 4)}) is {sg(M5['pair']['spl']['wdiff'], 3)} with the "
                   f"interval [{sg(M5['pair']['spl']['ci'][0], 3)}, {sg(M5['pair']['spl']['ci'][1], 3)}], which contains zero."),
     'm5_pit': ('What do the first bins of the two randomised PIT histograms show?',
                f"Both laws put too much mass in the first bin: {f(M5['pit'][dn][0], 2)} for DeepAR and "
                f"{f(M5['pit']['Negative binomial around LightGBM'][0], 2)} for the law around LightGBM, so low outcomes are "
                f"more frequent than forecast. The last bins are {f(M5['pit'][dn][-1], 2)} and "
                f"{f(M5['pit']['Negative binomial around LightGBM'][-1], 2)}; the 95% interval covers "
                f"{f(100 * M5['cover95'][dn], 1)}% and {f(100 * M5['cover95']['Negative binomial around LightGBM'], 1)}% of the "
                'observations.'),
    }


QA = _qa()

TEXT_JS = r"""window.CH6_TEXT = {
  week: (w, o) => [
    `Week from ${w}: observed load between ${o.trough} and ${o.peak} MW`,
    `MAE over the 168 hours (MW): ${o.list}`,
    `MAE of the seasonal naive forecast (lag 168) in this week: ${o.sn} MW`],
  bptt: (lag, o) => [
    `Gradient norm ${lag} steps back, relative to the norm at the last hidden state`,
    `At initialisation: ${o.init}`,
    `After training: ${o.trained}`],
  context: (L, seed, o) => [
    `Input window of ${L} hours, ${seed === null ? 'mean validation MAE of three seeds' : 'validation MAE of seed ' + seed} (MW): ${o.v}`,
    `Window with the lowest ${seed === null ? 'mean ' : ''}validation MAE (hours): ${o.best}`],
  tcn: (n, k, o) => [
    `${n} residual blocks, kernel size 3: receptive field R = 1 + 2(k − 1)(2<sup>n</sup> − 1) = ${o.r3} time steps; without dilation R = 1 + 2(k − 1)n = ${o.p3}`,
    `${n} residual blocks, kernel size ${k}: ${o.rk} time steps with dilation, ${o.pk} without`,
    `Blocks needed for one week (168 hours) with kernel size 3: ${o.w3} with dilation, ${o.wp3} without; for one year (8,760 hours): ${o.y3} and ${o.yp3}`,
    `Dilated blocks needed with kernel size ${k}: ${o.wk} for one week, ${o.yk} for one year`],
  adding: (it, o) => [
    `Test MSE after ${it} training iterations: ${o.list}`,
    `Networks with a test MSE below 0.01 at this iteration: ${o.solved}` + (o.first ? ` (first below 0.01: ${o.first})` : ''),
    `MSE of the constant forecast 1 on the 1,000 test sequences: ${o.base}`],
  hour: (m, n, o) => [
    `${n} forecast days to ${m}, MAE at 03:00 and at 12:00 (MW): ${o.direct}`,
    `Step-by-step decoders, MAE at 03:00 and at 12:00 (MW): ${o.dec}`,
    `Hour with the largest MAE: ${o.peak}`],
  fan: (w, d, o) => [
    `Week from ${w}: ${o.inside}% of the 168 hours inside the 90% interval of DeepAR; mean width ${o.width} MW`,
    `${d}: ${o.dayIn} of the 24 hours inside the 90% interval; width ${o.w0} MW at 00:00, ${o.w12} MW at 12:00, ${o.w23} MW at 23:00`,
    `Mean width of the 90% interval over the ${o.n} forecast days: ${o.a0} MW at 00:00, ${o.a12} MW at 12:00, ${o.a23} MW at 23:00`],
  elecData: o => [
    `${o.a}: rank ${o.ra} of ${o.n} by mean load; ${o.b}: rank ${o.rb}; ratio of the two mean loads ${o.ratio}`,
    `Largest hourly load of the week relative to the mean load of the customer: ${o.pa} and ${o.pb}`,
    `Mean load of the smallest active customer ${o.min} kW, of the median customer ${o.med} kW, of the largest ${o.max} kW; the ten largest customers carry ${o.top}% of the total load`],
  elecScores: (d, g, o) => [
    `${d === 7 ? 'Seven test days' : d === 1 ? 'First test day' : 'First ' + d + ' test days'}, ${g === 'all' ? 'all 370 customers' : ['smallest', 'middle', 'largest'][+g] + ' third of the customers by mean load'}`,
    `ND (summed absolute errors divided by the summed load): ${o.nd}`,
    `NRMSE (root mean squared error divided by the mean load): ${o.nrmse}`,
    `Lowest ND: ${o.best}`],
  elecCalib: o => [
    `Share of observations below the 0.1, 0.5 and 0.9 quantiles, 370 customers and seven days: DeepAR ${o.a}; without scale handling ${o.b}`,
    `Coverage of the 80% interval: DeepAR ${o.ca}%, without scale handling ${o.cb}%`,
    `${o.cust}, ${o.model}: ${o.inside} of the 168 hours inside the 80% interval; ND of the median forecast ${o.nd}`],
  loadScores: (m, n, o) => [
    `${n} forecast days to ${m}, MAE (MW): ${o.mae}`,
    `RMSE (MW): ${o.rmse}`,
    `Network with the lowest MAE: ${o.bm}; networks with a lower MAE than LightGBM: ${o.um.length ? o.um.join(', ') : 'none'}; with a lower RMSE: ${o.ur.length ? o.ur.join(', ') : 'none'}`],
  seeds: (k, m, n, o) => [
    `${n} forecast days to ${m}, MAE of the ${k === 1 ? 'first run (seed 2026)' : k === 5 ? 'forecast averaged over the five seeds' : 'forecast averaged over the first ' + k + ' seeds'} (MW): ${o.ens}; LightGBM ${o.lgb}`,
    `MAE of the five single runs (MW): ${o.rng}`,
    `Averaged forecasts with a lower MAE than LightGBM: ${o.below.length ? o.below.join(', ') : 'none'}`],
  prob: (m, n, o) => [
    `${n} forecast days to ${m}, mean CRPS: DeepAR ${o.cd} MW, LightGBM + past errors ${o.cl} MW, seasonal naive + past errors ${o.cs} MW`,
    `90% interval of DeepAR: coverage ${o.vd}%, mean width ${o.wd} MW; LightGBM + past errors: ${o.vl}% and ${o.wl} MW; seasonal naive + past errors: ${o.vs}% and ${o.ws} MW`,
    `Share of observations outside the 90% interval (first and last PIT bins): DeepAR ${o.td}%, LightGBM + past errors ${o.tl}%`],
  m5: (n, all, o) => [
    n === all ? `All ${n} products, weights proportional to the revenue of the last 28 training days`
      : `${n} products with the largest revenue (${o.share}% of the revenue of the ${all} products in the last 28 training days), weights proportional to revenue`,
    `WRMSSE: ${o.wr}`,
    `WSPL: ${o.ws}`,
    `Lowest WRMSSE: ${o.br}; lowest WSPL: ${o.bs}`],
  m5pit: (g, b, n, o) => [
    `Randomised PIT of ${g} (${n} products × 28 test days), ${b} bins; a calibrated law gives the density 1 in every bin`,
    `Negative binomial around LightGBM: first bin ${o.l0}, last bin ${o.l9}`,
    `DeepAR (negative binomial): first bin ${o.d0}, last bin ${o.d9}`],
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
