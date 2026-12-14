r"""
build_chapter6.py -- Chapter 6 of AITS (lecture): neural networks for sequences (RNN, LSTM, GRU, TCN, encoder-decoder,
DeepAR)
==================================================================================================================
Every number @{key} comes from Quantlets/Ch_06/ch6_numbers.json (generate_all_charts.py); none is typed by hand,
except the facts of the cited papers, stated on the slide.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter6_<slug>.tex
Run:
  python3 Quantlets/Ch_06/generate_all_charts.py
  python3 latex/build_chapter6.py && python3 latex/aits_build.py compile 6
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo           # noqa: E402
from ch6_common import REFS, bib, load, date                       # noqa: E402


class Eq(str):
    """A display formula placed between bullets."""


def L(*xs):
    """Bullets: a string is a level-1 bullet; (text, [sub, ...]) adds level-2 bullets; Eq(...) is a display formula."""
    out = ['\\begin{itemize}']
    for x in xs:
        if isinstance(x, Eq):
            out.append('\\[\n' + x + '\n\\]')
        elif isinstance(x, tuple):
            out.append('    \\item ' + x[0])
            subs = list(x[1])
            while subs and isinstance(subs[0], Eq):
                out.append('\\[\n' + subs.pop(0) + '\n\\]')
            if subs:
                out.append('    \\begin{itemize}')
                for s in subs:
                    out.append('\\[\n' + s + '\n\\]' if isinstance(s, Eq) else '        \\item ' + s)
                out.append('    \\end{itemize}')
        else:
            out.append('    \\item ' + x)
    out.append('\\end{itemize}')
    return '\n'.join(out)


def ql(folder):
    return f'\\quantlet{{{folder.replace("_", chr(92) + "_")}}}{{\\qlurl{{{folder}}}}}'


def F(title, body, size='small'):
    D.frame(title, body, size)


def chart(title, fig, folder, bullets, h='0.56\\textheight', size='footnotesize'):
    body = (f'\\begin{{center}}\n\\includegraphics[width=0.97\\textwidth,height={h},keepaspectratio]{{{fig}.pdf}}\n'
            f'\\end{{center}}\n\\vspace{{-0.25cm}}\n' + L(*bullets) + '\n' + ql(folder))
    D.frame(title, body, size)


def interp(what, bullets, size='small'):
    D.frame(f'Interpretation of {what}', L(*bullets), size)


def recap(t, bullets):
    D.frame(f'Recap: {t}', L(*bullets))


def qa(question, answer):
    D.frame('Question for the room', L(*question))
    D.frame('Answer', L(*answer))


C = 'https://commons.wikimedia.org/wiki/File:'
PH = {   # file, Commons page, credit (licences checked with the Wikimedia Commons API; photos/CREDITS.md)
    'schmidhuber': ('ch6_schmidhuber.jpg', C + 'J\\%C3\\%BCrgen_Schmidhuber,_2017_(cropped).jpg',
                    'Photo: ITU/R. Farrell (2017); CC BY 2.0; Wikimedia Commons'),
    'hochreiter': ('ch6_hochreiter.jpg', C + 'Sepp_Hochreiter.JPG', 'Photo: Eulenreich (2015); CC BY-SA 4.0; Wikimedia Commons'),
    'bengio': ('ch6_bengio.jpg', C + 'ICLR_2025_-_Yoshua_Bengio_02.jpg', 'Photo: Xuthoria (2025); CC BY-SA 4.0; Wikimedia Commons'),
    'meter': ('ch6_meter.jpg', C + 'Logarex_smart_household_electricity_meter_build_year_2023.jpg',
              'Photo: RobbieIanMorrison (2025); CC BY 4.0; Wikimedia Commons'),
    'amazon': ('ch6_amazon.jpg', C + 'Amazon_Fulfillment_Center_MSP1_(48609899896).jpg',
               'Photo: Tony Webster (2019); CC BY 2.0; Wikimedia Commons'),
    'pylon': ('ch1_pylon_predelus.jpg', C + 'Delta_pylon_Pasul_Predelu\\%C8\\%99_RO_2018_-_1.jpg', 'Photo: Drprv (2018); CC BY-SA 3.0; Wikimedia Commons'),
    'walmart': ('ch2_walmart.jpg', C + 'Walmart_Supercenter,_Yucca_Valley.jpg', 'Photo: YosemiteYamper (2023); CC BY-SA 4.0; Wikimedia Commons'),
}


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.60', wr='0.36', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


def sci(x, d=1):
    """A number in scientific notation for the slides: 2.6e-11 -> $2.6 \\times 10^{-11}$."""
    if x == 0:
        return '0'
    m, e = f'{x:.{d}e}'.split('e')
    return f'${m} \\times 10^{{{int(e)}}}$'


D = Deck(6, 'lecture', refs=REFS)
TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# NUMBERS
# =============================================================================
N = load()
V = Values()
P = V.put

LD = N['load']
V.int('l.n', LD['n_days'])
V.raw('l.first', date(LD['first']))
V.raw('l.last', date(LD['last']))
V.int('l.refits', LD['n_refits'])
V.int('l.nhol', LD['n_hol'])
for k in LD['order']:
    m = LD['m'][k]
    P(f'l.{k}.mae', m['mae'], 0)
    P(f'l.{k}.rmse', m['rmse'], 0)
    P(f'l.{k}.mase', m['mase'], 3)
    P(f'l.{k}.h3', m['mae_hour'][3], 0)
    P(f'l.{k}.h12', m['mae_hour'][12], 0)
    P(f'l.{k}.hol', LD['mae_hol'][k], 0)
    P(f'l.{k}.ord', LD['mae_ord'][k], 0)
    P(f'l.{k}.rel', m['mae'] / LD['m']['lgb']['mae'], 2)
    if 'npar' in m:
        V.int(f'l.{k}.npar', m['npar'])
        P(f'l.{k}.secs', m['secs'], 0)
        P(f'l.{k}.epochs', m['epochs'], 1)
        d = LD['dm_lgb'][k]
        P(f'l.{k}.dm', d['dbar'], 1, sign=True)
        P(f'l.{k}.dmt', d['hln'], 2, sign=True)
        P(f'l.{k}.dmp', d['p'], 3)
        P(f'l.{k}.dmpb', d['p_bonf'], 3)
        P(f'l.{k}.dmp2', LD['dm_lgb_mse'][k]['p'], 3)
    if k != 'snaive':
        d = LD['dm_snaive'][k]
        P(f'l.{k}.sn.dm', d['dbar'], 1, sign=True)
        P(f'l.{k}.sn.t', d['hln'], 2, sign=True)
        P(f'l.{k}.sn.p', d['p'], 3)
BEST = LD['best_net']
P('l.tcn.dmabs', abs(LD['dm_lgb']['tcn']['dbar']), 1)

WK = N['week']
V.raw('w.first', date(WK['first']))
V.raw('w.last', date(WK['last']))
for k, v in WK['mae'].items():
    P(f'w.{k}', v, 0)
P('w.peak', WK['peak'], 0)
P('w.trough', WK['trough'], 0)

SD = N['seeds']
P('s.lgb', SD['lgb'], 0)
for k, v in SD['k'].items():
    P(f's.{k}.min', v['min'], 0)
    P(f's.{k}.max', v['max'], 0)
    P(f's.{k}.sd', v['sd'], 1)
    P(f's.{k}.mean', v['mean'], 0)
    P(f's.{k}.ens', v['ens'], 0)
    P(f's.{k}.ens.dm', v['dm']['dbar'], 1, sign=True)
    P(f's.{k}.ens.t', v['dm']['hln'], 2, sign=True)
    P(f's.{k}.ens.p', v['dm']['p'], 3)
    P(f's.{k}.pair.p', v['pair_dm']['p'], 3)
    P(f's.{k}.pair.d', v['pair_dm']['dbar'], 1, sign=True)

DA = N['deepar']
for k, t in (('DeepAR', 'da'), ('LightGBM + past errors', 'lg'), ('Seasonal naive + past errors', 'sn')):
    m = DA['m'][k]
    P(f'd.{t}.crps', m['crps'], 0)
    P(f'd.{t}.c90', 100 * m['cover90'], 1)
    P(f'd.{t}.c50', 100 * m['cover50'], 1)
    P(f'd.{t}.w90', m['width90'], 0)
    P(f'd.{t}.is90', m['is90'], 0)
    P(f'd.{t}.tails', 100 * m['pit_tails'], 1)
    P(f'd.{t}.mae', m['mae'], 0)
P('d.dm', DA['dm']['dbar'], 1, sign=True)
P('d.dmt', DA['dm']['hln'], 2, sign=True)
P('d.dmp', DA['dm']['p'], 3)
P('d.fan.in90', 100 * DA['fan']['inside90'], 1)
P('d.fan.w', DA['fan']['width90_mean'], 0)
P('d.w0', DA['fan']['width90_h0'], 0)
P('d.w12', DA['fan']['width90_h12'], 0)
P('d.w23', DA['fan']['width90_h23'], 0)

B = N['bptt']
for k in ('rnn', 'lstm', 'gru'):
    for tag, t in (('init', 'i'), ('trained', 't')):
        V.raw(f'b.{k}.{t}.r24', sci(B[f'{k}_{tag}']['r24']))
        V.raw(f'b.{k}.{t}.r167', sci(B[f'{k}_{tag}']['r167']))
P('b.sv.i', B['sv_init'], 2)
P('b.sv.t', B['sv_trained'], 2)
P('b.s09.24', B['scalar']['0.9']['24'], 3)
V.raw('b.s09.168', sci(B['scalar']['0.9']['168']))
P('b.s11.24', B['scalar']['1.1']['24'], 1)
V.raw('b.s11.168', sci(B['scalar']['1.1']['168']))

CX = N['context']
for k in ('rnn', 'lstm', 'gru'):
    for j, Lc in enumerate(CX['L']):
        P(f'c.{k}.{Lc}', CX[k]['mean'][j], 0)
    V.raw(f'c.{k}.best', str(CX[k]['best']))

T = N['tcn']
for k, v in T.items():
    V.int(f't.{k}', v)

AD = N['adding']
AT = {'TCN': 'tcn', 'LSTM': 'lstm', 'LSTM (Adam)': 'lstma', 'GRU': 'gru', 'RNN': 'rnn'}
for k, t in AT.items():
    m = AD['m'][k]
    V.raw(f'a.{t}.final', sci(m['final']) if m['final'] < 0.01 else f"{m['final']:.3f}")
    V.raw(f'a.{t}.at1000', sci(m['at1000']) if m['at1000'] < 0.01 else f"{m['at1000']:.3f}")
    V.int(f'a.{t}.npar', m['npar'])
    V.raw(f'a.{t}.solved', f"{m['solved_at']:,}".replace(',', '\\,') if m['solved_at'] >= 0 else 'never')
P('a.base', AD['baseline'], 4)

E = N['elec']
ET = {'Seasonal naive (168)': 'sn', 'Global LightGBM': 'lg', 'DeepAR': 'da', 'DeepAR without scale handling': 'ns'}
for k, t in ET.items():
    m = E['m'][k]
    P(f'e.{t}.nd', m['nd'], 3)
    P(f'e.{t}.nrmse', m['nrmse'], 3)
    P(f'e.{t}.rho50', m['rho50'], 3)
    P(f'e.{t}.small', m['nd_small'], 3)
    P(f'e.{t}.large', m['nd_large'], 3)
    if 'rho90' in m:
        P(f'e.{t}.rho90', m['rho90'], 3)
        P(f'e.{t}.c80', 100 * m['cover80'], 1)
        P(f'e.{t}.cov10', m['coverage'][1], 2)
        P(f'e.{t}.cov50', m['coverage'][9], 2)
        P(f'e.{t}.cov90', m['coverage'][17], 2)
        V.int(f'e.{t}.epochs', m['epochs'])
        V.int(f'e.{t}.npar', m['npar'])
        P(f'e.{t}.min', m['secs'] / 60, 0)
    if k != 'DeepAR':
        d = E['dm'][k]
        P(f'e.{t}.dm', d['dbar'], 3, sign=True)
        P(f'e.{t}.dmt', d['hln'], 2, sign=True)
        P(f'e.{t}.dmp', d['p'], 3)
V.int('e.n', E['n'])
V.raw('e.first', date(E['first']))
V.raw('e.trainlast', date(E['train_last']))
V.raw('e.testfirst', date(E['test_first']))
V.raw('e.testlast', date(E['test_last']))
P('e.size.min', E['size']['min'], 1)
P('e.size.med', E['size']['median'], 0)
V.int('e.size.max', E['size']['max'])
V.int('e.size.ratio', E['size']['max'] / E['size']['median'])
P('e.size.top10', 100 * E['size']['top10_share'], 0)
V.int('e.size.nzero', E['size']['n_zero'])
V.raw('e.example', E['example'].split('_')[1].lstrip('0'))
V.int('e.lgbrows', E['lgb_rows'])

M5 = N['m5']
V.int('m5.n', M5['n_items'])
V.raw('m5.first', date(M5['first_test']))
V.raw('m5.last', date(M5['last_test']))
M5P = {'Seasonal naive (7)': 'sn', 'Moving average (28 days)': 'ma', 'Global LightGBM (Tweedie)': 'lg',
       'DeepAR (negative binomial)': 'da'}
for k, t in M5P.items():
    P(f'm5.{t}.w', M5['wrmsse'][k], 3)
    P(f'm5.{t}.tot', M5['total_rmsse'][k], 3)
    P(f'm5.{t}.slow', M5['rmsse_slow'][k], 3)
    P(f'm5.{t}.fast', M5['rmsse_fast'][k], 3)
M5Q = {'Empirical quantiles, last 28 days': 'emp', 'Negative binomial around the 28-day mean': 'nma',
       'Negative binomial around LightGBM': 'nlg', 'DeepAR (negative binomial)': 'da'}
for k, t in M5Q.items():
    P(f'm5.{t}.s', M5['wspl'][k], 4)
    P(f'm5.{t}.c', 100 * M5['cover95'][k], 1)
    P(f'm5.{t}.l995', M5['by_level'][k][-1], 3)
    P(f'm5.{t}.l005', M5['by_level'][k][0], 3)
for k, t in (('rmsse', 'pr'), ('spl', 'ps')):
    p = M5['pair'][k]
    P(f'm5.{t}.d', p['wdiff'], 3, sign=True)
    P(f'm5.{t}.lo', p['ci'][0], 3, sign=True)
    P(f'm5.{t}.hi', p['ci'][1], 3, sign=True)
    P(f'm5.{t}.share', 100 * p['share_better'], 0)
P('m5.pit.da0', M5['pit']['DeepAR (negative binomial)'][0], 2)
P('m5.pit.da9', M5['pit']['DeepAR (negative binomial)'][-1], 2)
P('m5.pit.lg0', M5['pit']['Negative binomial around LightGBM'][0], 2)
P('m5.pit.lg9', M5['pit']['Negative binomial around LightGBM'][-1], 2)
V.int('m5.npar', M5['npar'])
V.int('m5.epochs', M5['epochs'])

WKD = N['worked']
for k in ('rnn', 'lstm', 'gru', 'head', 'n_train', 'n_val', 'p', 'n'):
    V.int(f'wk.{k}', WKD[k])
P('wk.nu', WKD['nu_load'], 2)
P('wk.mean', WKD['mean_first'], 0)
P('wk.f', WKD['sigmoid']['f'], 3)
V.raw('wk.f168', sci(WKD['sigmoid']['f168']))
P('wk.f5', WKD['sigmoid']['f5'], 4)
P('wk.f5.168', WKD['sigmoid']['f5_168'], 2)

# =============================================================================
# OPENING
# =============================================================================
D.frame("Today's question", L(
    ('\\textbf{Question}: do sequence networks forecast better?',
     ['Chapter 3: lags and calendar features, built by hand, in LightGBM',
      'a sequence network reads the raw history and learns its own features']),
    ('Answer of this chapter',
     ['recurrent networks, gated cells, temporal convolutions, DeepAR',
      'each model with its equations, then a test against the benchmarks']),
    ('Every model is tested on real data',
     ['the Romanian load, 370 electricity customers, M5 sales',
      'against the seasonal naive and the LightGBM of Chapter 3'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.62cm, minimum height=0.86cm}]
\node[box] (a) {\textbf{1. Sequence}\\networks};
\node[box, right=of a] (b) {\textbf{2. RNN}\\and BPTT};
\node[box, right=of b] (c) {\textbf{3. LSTM}\\and GRU};
\node[box, right=of c] (d) {\textbf{4. TCN}};
\node[box, right=of d, fill=IDAred!10, draw=IDAred] (e) {\textbf{5. Case}\\adding};
\node[box, right=of e] (f) {\textbf{6. Encoder--}\\decoder};
\node[box, below=0.38cm of a] (g) {\textbf{7. DeepAR}};
\node[box, right=of g, fill=IDAred!10, draw=IDAred] (h) {\textbf{8. Case}\\electricity};
\node[box, right=of h] (i) {\textbf{9. Load}\\backtest};
\node[box, right=of i] (j) {\textbf{10. M5}\\sales};
\node[box, right=of j] (k) {\textbf{11. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, e/f, g/h, h/i, i/j, j/k} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\draw[-{Latex}, thick, MainBlue] (f.south) |- ++(0,-0.19) -| (g.north);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('Architectures for sequences',
     ['recurrent networks and their gradient problem, LSTM and GRU',
      'temporal convolutional networks, encoder--decoder models']),
    ('A probabilistic global model',
     ['DeepAR: likelihood training, scaling, covariates, sampling']),
    ('Evaluation as in Chapters 1 to 4',
     ['two replications of published experiments',
      'rolling origins of the load, the M5 test period'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Day-ahead protocol (Chapter 1)',
     ['forecasts issued at 12:00 of day $d-1$ for the 24 hours of day $d$',
      'rolling origins, a sliding 364-day window, refit every 28 days']),
    ('Pooled LightGBM and global models (Chapter 3)',
     ['one model for the 24 target hours of the load',
      'one model for all products of the M5 data']),
    ('Probabilistic forecasts (Chapter 4)',
     ['quantiles, sample paths, CRPS, coverage, PIT histograms',
      'networks with a distributional output, the negative binomial law'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Feed-forward networks',
     ['layers, activation functions, backpropagation',
      'stochastic gradient descent, validation and early stopping']),
    ('Estimation',
     ['maximum likelihood, the negative log-likelihood as a loss']),
    ('Forecast comparison (Chapter 1)',
     ['loss differentials, the Diebold--Mariano (DM) test']),
    ('A wider survey of deep forecasters',
     ['ATS, Chapter 12'])), 'small')

F('Learning outcomes', L(
    ('Write the recursion of a recurrent network',
     ['and derive backpropagation through time']),
    ('Explain vanishing and exploding gradients',
     ['from the product of Jacobian matrices']),
    ('State the LSTM, GRU and TCN equations',
     ['gates, cell state, dilated causal convolutions, receptive field']),
    ('Specify DeepAR',
     ['likelihood, scale handling, covariates, ancestral sampling']),
    ('Test deep models against strong benchmarks',
     ['rolling origins, DM tests, the spread across random seeds'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.5cm}' + TB + 'p{4.6cm}' + TB + 'p{2.5cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['Electricity load, Romania (hourly), from 1 January 2023 & Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data & all networks, backtest',
     'Electricity load of @{e.n} customers (hourly), 2014 & UCI Machine Learning Repository \\refTri & DeepAR case study',
     'M5 sales: store CA\\_1, department FOODS\\_3, @{m5.n} products, daily & M5 competition data (Walmart) & DeepAR on counts',
     'Adding problem, sequences of 200 steps & the design of \\refHS & long memory'],
    size='footnotesize') + L(
    ('Load: @{l.n} forecast days',
     ['from @{l.first} to @{l.last}'])), 'small')

# =============================================================================
# 1. NEURAL NETWORKS FOR SEQUENCES
# =============================================================================
D.section('Neural networks for sequences')

F('Feature tables and sequence models', L(
    ('Chapter 3 turned the series into a table',
     ['each row: lags, rolling means and calendar fields of one target',
      'the analyst decides which lags enter']),
    ('A sequence network reads the window itself',
     [Eq('\\hat{\\mathbf{y}}_{t+1:t+H} = g_\\theta\\left(\\mathbf{x}_{t-L+1}, \\dots, \\mathbf{x}_t\\right)'),
      '$\\mathbf{x}_s$: the series and its covariates at time $s$',
      '$L$: length of the input window, $H$: forecast horizon',
      '$g_\\theta$: a network with weights $\\theta$']),
    ('The question of this section',
     ['what must $g_\\theta$ look like to use the order of the inputs?'])), 'small')

chart('A week of day-ahead forecasts by neural networks', 'aits_ch6_week', 'AITS_ch6_load', [
    ('Romanian load, forecasts issued at 12:00 of $d - 1$',
     ['week from @{w.first} to @{w.last}',
      'LSTM, TCN and DeepAR are defined in Sections 3, 4 and 7'])],
    h='0.5\\textheight')

interp('the week of forecasts', [
    ('All forecasts follow the daily and weekly cycle',
     ['load between @{w.trough} and @{w.peak} MW in this week']),
    ('The errors of the week, MAE in MW',
     ['LightGBM @{w.lgb}, LSTM @{w.lstm}, TCN @{w.tcn}, DeepAR @{w.deepar}',
      'seasonal naive: @{w.snaive}']),
    ('One week ranks nothing',
     ['Section 9 compares the models on @{l.n} forecast days'])])

pframe('Recurrent networks in forecasting', [
    ('Recurrent networks for sequences',
     ['backpropagation \\refRHW, the simple recurrent network \\refElm',
      'long short-term memory \\refHS']),
    ('Forecasting applications',
     ['the M4 winner: exponential smoothing with an LSTM \\refSmyl',
      'DeepAR for retail demand \\refSFGJ']),
    ('Surveys',
     ['\\refHBB, \\refBen'])],
    'schmidhuber', 'J\\"urgen Schmidhuber, co-author of the LSTM', h='0.42\\textheight')

F('The multilayer perceptron', L(
    ('One hidden layer of $n$ units',
     [Eq('\\mathbf{h} = \\varphi\\left(W^{(1)} \\mathbf{x} + \\mathbf{b}^{(1)}\\right), \\qquad \\hat{\\mathbf{y}} = W^{(2)} \\mathbf{h} + \\mathbf{b}^{(2)}'),
      '$\\mathbf{x} \\in \\mathbb{R}^{d}$: inputs, $\\mathbf{h} \\in \\mathbb{R}^{n}$: hidden units',
      '$W^{(1)}, W^{(2)}$: weight matrices, $\\mathbf{b}^{(1)}, \\mathbf{b}^{(2)}$: bias vectors',
      '$\\varphi$: activation applied to each unit, here $\\varphi(u) = \\max(u, 0)$']),
    ('Multilayer perceptron (MLP)',
     ['several hidden layers composed in the same way']),
    ('Forecasting with an MLP',
     ['$\\mathbf{x}$: the $L$ values of the window stacked in one vector'])), 'small')

F('Training a network', L(
    ('Empirical risk over the $N$ training windows',
     [Eq('\\hat\\theta = \\arg\\min_\\theta \\frac{1}{N} \\sum_{i=1}^{N} \\ell\\left(\\mathbf{y}_i, g_\\theta(\\mathbf{x}_i)\\right)'),
      '$\\ell$: loss, here the squared error or a negative log-likelihood']),
    ('Stochastic gradient descent on batches $B$',
     [Eq('\\theta \\leftarrow \\theta - \\eta\\, \\frac{1}{|B|} \\sum_{i \\in B} \\nabla_\\theta\\, \\ell\\left(\\mathbf{y}_i, g_\\theta(\\mathbf{x}_i)\\right)'),
      '$\\eta$: learning rate',
      'Adam rescales each coordinate by running moments of the gradient \\refKB']),
    ('Early stopping',
     ['training stops when the loss on validation windows stops falling'])), 'small')

F('Windows as training examples', L(
    ('One example per origin $t$ of the training range',
     ['input: $(\\mathbf{x}_{t-L+1}, \\dots, \\mathbf{x}_t)$, target: $(y_{t+1}, \\dots, y_{t+H})$']),
    ('Load backtest of this chapter',
     ['$L = 168$ hours, targets: steps 13 to 36 after the last observed hour',
      '@{wk.n_train} training and @{wk.n_val} validation windows per fit']),
    ('Validation windows are the latest ones',
     ['targets in the last 28 days of the training window',
      'training targets end before the first validation target']),
    ('Inputs are standardised',
     ['mean and standard deviation of the training window only'])), 'small')

F('Limits of the MLP on a window', L(
    ('Each lag has its own column of weights',
     ['$W^{(1)}$ has $n \\times L\\,(1 + p)$ entries for $p$ covariates per step',
      'the load MLP of Section 9: @{l.mlp.npar} weights, most of them in $W^{(1)}$']),
    ('No notion of order',
     ['permuting the inputs and the columns of $W^{(1)}$ gives the same model',
      'a pattern learned at one lag is not transferred to another']),
    ('Fixed input length',
     ['a longer window needs a new, larger network']),
    ('Sequence models share weights across time',
     ['recurrent networks: Section 2, convolutions: Section 4'])), 'small')

qa([('A network trained on the windows of 2025',
     ['its inputs are standardised with the mean of 2025 and 2026 together',
      'is the backtest of 2026 still valid?'])],
   [('No',
     ['the mean of 2026 is not known at the forecast origins of 2026',
      'the scaling constants are parameters: fitted on the training window',
      'the same rule holds for early stopping and model selection'])])

recap('neural networks for sequences', [
    ('A sequence network maps a window to a forecast',
     ['trained on all windows of the training range']),
    ('The MLP treats the window as an unordered vector',
     ['one weight column per lag']),
    ('Next: sharing weights across time',
     ['the recurrent network and its gradient'])])

# =============================================================================
# 2. RECURRENT NETWORKS AND BACKPROPAGATION THROUGH TIME
# =============================================================================
D.section('Recurrent networks and backpropagation through time')

chart('Gradient norms through time', 'aits_ch6_bptt', 'AITS_ch6_bptt', [
    ('Gradient of the loss at earlier states',
     ['norm relative to the last state, networks of 64 units on the load',
      'RNN, LSTM and GRU are defined in this section and the next'])],
    h='0.5\\textheight')

interp('the gradient norms', [
    ('The gradient shrinks geometrically with distance',
     ['a straight line on the logarithmic scale']),
    ('At initialisation, 24 steps back',
     ['RNN @{b.rnn.i.r24}, LSTM @{b.lstm.i.r24}, GRU @{b.gru.i.r24} of the last-step norm']),
    ('After training, 24 steps back',
     ['RNN @{b.rnn.t.r24}, LSTM @{b.lstm.t.r24}, GRU @{b.gru.t.r24}']),
    ('After training, 167 steps back',
     ['RNN @{b.rnn.t.r167}, LSTM @{b.lstm.t.r167}, GRU @{b.gru.t.r167}',
      'inputs of a week ago barely influence the weights'])])

F('The recurrent network', L(
    ('Recursion over the window \\refElm',
     [Eq('\\mathbf{h}_t = \\tanh\\left(W \\mathbf{x}_t + U \\mathbf{h}_{t-1} + \\mathbf{b}\\right), \\qquad \\mathbf{h}_0 = \\mathbf{0}'),
      '$\\mathbf{x}_t \\in \\mathbb{R}^{p}$: input at step $t$, $\\mathbf{h}_t \\in \\mathbb{R}^{n}$: hidden state',
      '$W \\in \\mathbb{R}^{n \\times p}$, $U \\in \\mathbb{R}^{n \\times n}$, $\\mathbf{b} \\in \\mathbb{R}^{n}$: the same at every step']),
    ('Recurrent neural network (RNN)',
     ['$\\mathbf{h}_t$ summarises $\\mathbf{x}_1, \\dots, \\mathbf{x}_t$ in $n$ numbers',
      'the number of weights does not depend on the window length']),
    ('A nonlinear state-space model',
     ['deterministic state, no innovation term'])), 'small')

F('Forecasting with a recurrent encoder', L(
    ('The last state feeds an output layer',
     [Eq('\\hat{\\mathbf{y}} = V\\, \\varphi\\left(A\\, [\\mathbf{h}_L;\\, \\mathbf{c}] + \\mathbf{a}\\right) + \\mathbf{v}'),
      '$\\mathbf{h}_L$: state after the $L$ steps of the window',
      '$\\mathbf{c}$: covariates of the target hours, known in advance',
      '$A, \\mathbf{a}, V, \\mathbf{v}$: weights of the output layers, $[\\,\\cdot\\,;\\,\\cdot\\,]$: stacking']),
    ('All 24 target hours at once',
     ['the direct multi-output strategy of Chapter 3']),
    ('Covariates in this chapter',
     ['hour (sine, cosine), weekday, public holiday, annual Fourier terms'])), 'small')

F('Backpropagation through time (1/2)', L(
    ('Loss at the end of the window',
     ['$\\ell = \\ell(\\mathbf{y}, \\hat{\\mathbf{y}})$, a function of $\\mathbf{h}_L$']),
    ('The weights act at every step',
     [Eq('\\frac{\\partial \\ell}{\\partial U} = \\sum_{t=1}^{L} \\frac{\\partial \\ell}{\\partial \\mathbf{h}_L}\\, \\frac{\\partial \\mathbf{h}_L}{\\partial \\mathbf{h}_t}\\, \\frac{\\partial^{+} \\mathbf{h}_t}{\\partial U}'),
      '$\\partial^{+} \\mathbf{h}_t / \\partial U$: derivative with $\\mathbf{h}_{t-1}$ held fixed',
      'term $t$: the effect of step $t$ on the final loss']),
    ('Backpropagation through time (BPTT)',
     ['backpropagation on the network unrolled over the $L$ steps \\refWer'])), 'small')

F('Backpropagation through time (2/2)', L(
    ('The state-to-state derivative is a product',
     [Eq('\\frac{\\partial \\mathbf{h}_L}{\\partial \\mathbf{h}_t} = \\prod_{s=t+1}^{L} J_s, \\qquad J_s = \\frac{\\partial \\mathbf{h}_s}{\\partial \\mathbf{h}_{s-1}} = \\mathrm{diag}\\left(1 - \\mathbf{h}_s^{2}\\right) U'),
      '$J_s$: Jacobian matrix of one step',
      '$1 - \\mathbf{h}_s^2$: derivative of $\\tanh$, between 0 and 1']),
    ('Bound on its norm',
     [Eq('\\left\\| \\frac{\\partial \\mathbf{h}_L}{\\partial \\mathbf{h}_t} \\right\\| \\le \\prod_{s=t+1}^{L} \\|J_s\\| \\le \\left(\\gamma\\, \\sigma_{\\max}(U)\\right)^{L - t}'),
      '$\\sigma_{\\max}(U)$: largest singular value of $U$',
      '$\\gamma$: bound of the activation derivative, $\\gamma = 1$ for $\\tanh$'])), 'small')

pframe('Vanishing and exploding gradients', [
    ('Vanishing \\refBSF',
     ['$\\gamma\\, \\sigma_{\\max}(U) < 1$: the bound decays exponentially in $L - t$',
      'distant inputs stop influencing the weights']),
    ('Exploding',
     ['only possible when $\\gamma\\, \\sigma_{\\max}(U) > 1$ \\refPMB',
      'the update jumps, the loss diverges']),
    ('The condition is sufficient, not necessary',
     ['here $\\sigma_{\\max}(U) = $ @{b.sv.i} at initialisation, @{b.sv.t} after training',
      'saturated units, $1 - h^2 \\approx 0$, still shrink the product'])],
    'bengio', 'Yoshua Bengio, co-author of both analyses', h='0.40\\textheight')

F('Worked example: the scalar recursion', L(
    ('One unit without activation',
     ['$h_t = w\\, h_{t-1} + x_t$, so that $\\partial h_L / \\partial h_t = w^{L - t}$']),
    ('$w = 0.9$',
     ['24 steps: $0.9^{24} = $ @{b.s09.24}',
      '168 steps: $0.9^{168} = $ @{b.s09.168}']),
    ('$w = 1.1$',
     ['24 steps: $1.1^{24} = $ @{b.s11.24}',
      '168 steps: $1.1^{168} = $ @{b.s11.168}']),
    ('Reading',
     ['only $w = 1$ keeps a gradient of constant size',
      'a weekly dependence at hourly frequency is 168 steps away'])), 'small')

F('Gradient clipping and truncation', L(
    ('Clipping the gradient norm \\refPMB',
     [Eq('\\mathbf{g} \\leftarrow \\mathbf{g}\\, \\min\\left(1, \\frac{c}{\\|\\mathbf{g}\\|}\\right)'),
      '$\\mathbf{g}$: gradient of the batch, $c$: threshold',
      'limits the step when the gradient explodes',
      'this chapter: $c = 1$ for the point networks']),
    ('Truncated BPTT',
     ['the product of Jacobians is cut after $\\tau$ steps',
      'cheaper, and blind to dependences longer than $\\tau$']),
    ('Neither repairs vanishing gradients',
     ['that needs a different recursion: Section 3'])), 'small')

qa([('A recurrent network with $\\sigma_{\\max}(U) = 0.8$',
     ['the task depends on an input 50 steps back',
      'by what factor, at most, is its gradient scaled?'])],
   [('By $0.8^{50} \\approx 1.4 \\times 10^{-5}$',
     ['the bound $(\\gamma\\, \\sigma_{\\max})^{L-t}$ with $\\gamma = 1$',
      'the signal of that input is lost in the noise of the batch',
      'a larger learning rate does not help: recent steps would diverge'])])

recap('recurrent networks', [
    ('One set of weights, applied at every step',
     ['the state $\\mathbf{h}_t$ carries the past']),
    ('BPTT multiplies one Jacobian per step',
     ['gradients vanish or explode geometrically']),
    ('On the load the gradient is local',
     ['@{b.rnn.t.r167} of its last-step norm after 167 steps']),
    ('Next: a recursion with an additive memory',
     ['LSTM and GRU'])])

# =============================================================================
# 3. GATED RECURRENT NETWORKS
# =============================================================================
D.section('Gated recurrent networks: LSTM and GRU')

chart('Validation error against the length of the input window', 'aits_ch6_context', 'AITS_ch6_bptt', [
    ('Day-ahead MAE on 56 validation days',
     ['the 56 days before the first forecast origin', 'mean of three random seeds, bars: smallest and largest',
      'the same training targets for every window length'])],
    h='0.5\\textheight')

interp('the input-length experiment', [
    ('The input length changes the error little',
     ['24 hours: RNN @{c.rnn.24}, LSTM @{c.lstm.24}, GRU @{c.gru.24} MW',
      '168 hours: RNN @{c.rnn.168}, LSTM @{c.lstm.168}, GRU @{c.gru.168} MW',
      '336 hours: RNN @{c.rnn.336}, LSTM @{c.lstm.336}, GRU @{c.gru.336} MW']),
    ('Differences are within the spread of the seeds',
     ['the bars of neighbouring window lengths overlap']),
    ('The calendar inputs carry the weekly pattern',
     ['weekday and hour of each target are given to the network',
      'a window of one day is then nearly as informative as a week']),
    ('Lowest mean error',
     ['RNN at @{c.rnn.best}, LSTM at @{c.lstm.best}, GRU at @{c.gru.best} hours'])])

pframe('The long short-term memory', [
    ('\\refHS',
     ['a memory cell whose state is carried forward by addition',
      'the error flows back through the cell without decay']),
    ('The forget gate \\refGSC',
     ['lets the cell reset its state',
      'the form used today, studied by \\refGreff']),
    ('Long short-term memory (LSTM)',
     ['gates decide what to store, keep and read out'])],
    'hochreiter', 'Sepp Hochreiter, co-author of the LSTM', h='0.44\\textheight')

F('LSTM: the gates (1/2)', L(
    ('Three gates, each a vector in $(0, 1)^n$',
     [Eq('\\mathbf{i}_t = \\sigma\\left(W_i \\mathbf{x}_t + U_i \\mathbf{h}_{t-1} + \\mathbf{b}_i\\right)'),
      Eq('\\mathbf{f}_t = \\sigma\\left(W_f \\mathbf{x}_t + U_f \\mathbf{h}_{t-1} + \\mathbf{b}_f\\right)'),
      Eq('\\mathbf{o}_t = \\sigma\\left(W_o \\mathbf{x}_t + U_o \\mathbf{h}_{t-1} + \\mathbf{b}_o\\right)'),
      '$\\sigma(u) = 1 / (1 + e^{-u})$: logistic function, applied to each unit',
      '$\\mathbf{i}_t$: input gate, $\\mathbf{f}_t$: forget gate, $\\mathbf{o}_t$: output gate',
      'each gate has its own weights $W_\\cdot$, $U_\\cdot$, $\\mathbf{b}_\\cdot$']),
    ('A gate multiplies another vector unit by unit',
     ['near 0: the unit is blocked, near 1: it passes'])), 'small')

F('LSTM: cell state and output (2/2)', L(
    ('Candidate values',
     [Eq('\\tilde{\\mathbf{c}}_t = \\tanh\\left(W_c \\mathbf{x}_t + U_c \\mathbf{h}_{t-1} + \\mathbf{b}_c\\right)')]),
    ('Cell state: an additive update',
     [Eq('\\mathbf{c}_t = \\mathbf{f}_t \\odot \\mathbf{c}_{t-1} + \\mathbf{i}_t \\odot \\tilde{\\mathbf{c}}_t'),
      '$\\odot$: product unit by unit, $\\mathbf{c}_0 = \\mathbf{0}$']),
    ('Hidden state: a gated read-out',
     [Eq('\\mathbf{h}_t = \\mathbf{o}_t \\odot \\tanh(\\mathbf{c}_t)')]),
    ('Reading',
     ['$\\mathbf{f}_t$: share of the old memory kept',
      '$\\mathbf{i}_t$: share of the candidate written',
      '$\\mathbf{o}_t$: share of the memory shown to the next layer'])), 'small')

F('Gradient flow through the cell state', L(
    ('Direct path from $\\mathbf{c}_{t-1}$ to $\\mathbf{c}_t$',
     [Eq('\\frac{\\partial \\mathbf{c}_t}{\\partial \\mathbf{c}_{t-1}} = \\mathrm{diag}(\\mathbf{f}_t) + \\text{terms through } \\mathbf{h}_{t-1}'),
      'no weight matrix and no activation derivative on this path']),
    ('Over $k$ steps along the direct path',
     [Eq('\\prod_{s=t+1}^{t+k} \\mathrm{diag}(\\mathbf{f}_s)'),
      'a unit with $f \\approx 1$ keeps its gradient over many steps']),
    ('The 1997 cell had $\\mathbf{f}_t = \\mathbf{1}$',
     ['the constant error carousel of \\refHS']),
    ('The gates are learned',
     ['a long memory is possible, it is not guaranteed'])), 'small')

F('Worked example: the forget gate and the memory', L(
    ('A unit with a constant forget gate $f$',
     ['after $k$ steps the stored value is scaled by $f^{k}$']),
    ('Forget-gate input 2',
     ['$f = \\sigma(2) = $ @{wk.f}',
      'after 168 steps: $f^{168} = $ @{wk.f168}']),
    ('Forget-gate input 5',
     ['$f = \\sigma(5) = $ @{wk.f5}',
      'after 168 steps: $f^{168} = $ @{wk.f5.168}']),
    ('Initialisation matters',
     ['a positive forget-gate bias starts the cell with a long memory \\refGSC',
      'DeepAR sets this bias to 1 \\refSFGJ'])), 'small')

F('The gated recurrent unit', L(
    ('Two gates and no separate cell \\refCho',
     [Eq('\\mathbf{z}_t = \\sigma\\left(W_z \\mathbf{x}_t + U_z \\mathbf{h}_{t-1} + \\mathbf{b}_z\\right), \\qquad \\mathbf{r}_t = \\sigma\\left(W_r \\mathbf{x}_t + U_r \\mathbf{h}_{t-1} + \\mathbf{b}_r\\right)'),
      Eq('\\tilde{\\mathbf{h}}_t = \\tanh\\left(W_h \\mathbf{x}_t + U_h (\\mathbf{r}_t \\odot \\mathbf{h}_{t-1}) + \\mathbf{b}_h\\right)'),
      Eq('\\mathbf{h}_t = \\mathbf{z}_t \\odot \\mathbf{h}_{t-1} + (1 - \\mathbf{z}_t) \\odot \\tilde{\\mathbf{h}}_t'),
      '$\\mathbf{z}_t$: update gate, $\\mathbf{r}_t$: reset gate, $\\tilde{\\mathbf{h}}_t$: candidate state']),
    ('Gated recurrent unit (GRU)',
     ['$\\mathbf{z}_t$ plays the roles of the forget and input gates',
      'direct path: $\\partial \\mathbf{h}_t / \\partial \\mathbf{h}_{t-1} = \\mathrm{diag}(\\mathbf{z}_t) + \\dots$'])), 'small')

F('Number of weights', L(
    ('One block of weights per gate or candidate',
     [Eq('n\\,(n + p) + n'),
      '$n$: hidden units, $p$: inputs per step',
      '$W$: $n \\times p$, $U$: $n \\times n$, bias: $n$']),
    ('RNN: one block, GRU: three, LSTM: four',
     ['the same $n$ gives the LSTM four times the weights of the RNN']),
    ('Worked example: $n = $ @{wk.n}, $p = $ @{wk.p}',
     ['RNN: @{wk.rnn}', 'GRU: $3 \\times$ @{wk.rnn} $ = $ @{wk.gru}',
      'LSTM: $4 \\times$ @{wk.rnn} $ = $ @{wk.lstm}']),
    ('Comparisons at equal size use different $n$',
     ['as in the case study of Section 5'])), 'small')

qa([('An LSTM is trained on windows of 168 hours',
     ['its forget gates settle near 0.9',
      'how far back does its memory reach?'])],
   [('About 20 to 40 steps',
     ['$0.9^{22} \\approx 0.1$: a tenth of the stored value is left after 22 steps',
      '$0.9^{168} \\approx 2 \\times 10^{-8}$: nothing of last week is left',
      'the weekly pattern must then come from the calendar inputs'])])

recap('LSTM and GRU', [
    ('The cell state is updated by addition',
     ['gated by $\\mathbf{f}_t$ and $\\mathbf{i}_t$']),
    ('The cell gradient is a product of forget gates',
     ['long memory when the forget gate stays near 1']),
    ('GRU: two gates, three blocks of weights', []),
    ('Next: a model without recursion',
     ['causal convolutions'])])

# =============================================================================
# 4. TEMPORAL CONVOLUTIONAL NETWORKS
# =============================================================================
D.section('Temporal convolutional networks')

chart('Receptive field of causal convolutions', 'aits_ch6_tcn', 'AITS_ch6_tcn', [
    ('Number of past steps seen by the last output',
     ['residual blocks with two convolutions of kernel size $k$',
      'solid: dilation doubling in each block, dashed: no dilation'])],
    h='0.5\\textheight')

interp('the receptive field', [
    ('Without dilation the field grows linearly',
     ['kernel 3: @{t.plain_week} blocks to see one week of hours',
      '@{t.plain_year} blocks to see one year']),
    ('With dilation it grows exponentially',
     ['kernel 3: 6 blocks see @{t.k3n6} hours',
      '@{t.dil_year} blocks see a year: @{t.k3n12} hours']),
    ('The depth sets the memory',
     ['chosen before training, from the dependence to be captured'])])

F('Causal and dilated convolutions', L(
    ('A filter of size $k$ applied with dilation $d$',
     [Eq('(\\mathbf{x} *_d f)(t) = \\sum_{i=0}^{k-1} f(i)\\, \\mathbf{x}_{t - d\\,i}'),
      '$f(0), \\dots, f(k-1)$: the weights of the filter',
      '$d$: spacing between the inputs used, $d = 1$: an ordinary convolution']),
    ('Causal',
     ['the output at $t$ uses $\\mathbf{x}_t, \\mathbf{x}_{t-d}, \\dots, \\mathbf{x}_{t-(k-1)d}$ only',
      'no future value enters: valid for forecasting']),
    ('The same filter at every $t$',
     ['weights shared across time, as in a recurrent network',
      'all time steps are computed in parallel'])), 'small')

F('Receptive field of a temporal convolutional network', L(
    ('One convolution widens the field by $(k - 1)\\,d$',
     ['the farthest input used is $(k-1)\\,d$ steps back']),
    ('Block $i = 0, \\dots, n-1$',
     ['two convolutions with dilation $d = 2^{i}$']),
    ('Receptive field of $n$ blocks',
     [Eq('R = 1 + \\sum_{i=0}^{n-1} 2\\,(k - 1)\\, 2^{i} = 1 + 2\\,(k - 1)\\left(2^{n} - 1\\right)'),
      '$R$: number of inputs that influence the last output']),
    ('Temporal convolutional network (TCN)',
     ['\\refBKK, dilated causal convolutions as in WaveNet \\refOord',
      'the output at $t$ is a function of $\\mathbf{x}_{t-R+1}, \\dots, \\mathbf{x}_t$'])), 'small')

F('Residual blocks and weight normalisation', L(
    ('Residual block',
     [Eq('\\mathbf{o} = \\varphi\\left(\\mathbf{x} + \\mathcal{F}(\\mathbf{x})\\right)'),
      '$\\mathcal{F}$: two dilated causal convolutions, each followed by $\\varphi$',
      '$\\varphi(u) = \\max(u, 0)$',
      'a $1 \\times 1$ convolution on $\\mathbf{x}$ when the widths differ']),
    ('The identity path carries the gradient',
     ['from the output to any block in at most $n$ steps']),
    ('Weight normalisation \\refSK',
     [Eq('\\mathbf{w} = g\\, \\frac{\\mathbf{v}}{\\|\\mathbf{v}\\|}'),
      'length $g$ and direction $\\mathbf{v}$ of each filter are learned separately'])), 'small')

F('Worked example: a network for a week of hourly data', L(
    ('Requirement',
     ['the last output must see $L = 168$ hours']),
    ('Kernel $k = 3$',
     ['5 blocks: $R = 1 + 2 \\times 2 \\times 31 = $ @{t.k3n5}, too short',
      '6 blocks: $R = 1 + 2 \\times 2 \\times 63 = $ @{t.k3n6}']),
    ('Load backtest',
     ['$k = 3$, 6 blocks, 32 channels: @{l.tcn.npar} weights']),
    ('Adding problem of Section 5',
     ['$k = 6$, 7 blocks: $R = 1 + 2 \\times 5 \\times 127 = $ @{t.adding}',
      'sequence length 200'])), 'small')

F('Recurrent and convolutional models', table(
    TB + 'p{3.3cm}' + TB + 'p{3.9cm}' + TB + 'p{3.9cm}', '& \\textbf{RNN, LSTM, GRU} & \\textbf{TCN}',
    ['Memory & the state, unbounded in principle & the receptive field $R$, fixed',
     'Gradient path to an input $k$ steps back & $k$ steps & at most the number of blocks',
     'Computation over time & sequential & parallel',
     'Forecasting a new point & one step from the stored state & the last $R$ inputs again',
     'Weights shared over time & yes & yes'],
    size='footnotesize') + L(
    ('Both are tested by \\refBKK',
     ['on the task of the next section'])), 'small')

recap('temporal convolutional networks', [
    ('Causal filters see the past only', []),
    ('Dilation doubles the reach of each block',
     ['$R = 1 + 2\\,(k-1)(2^{n} - 1)$']),
    ('Short gradient paths, parallel computation', []),
    ('Next: which model keeps information longest?',
     ['a published stress test'])])

# =============================================================================
# 5. CASE STUDY: THE ADDING PROBLEM
# =============================================================================
D.section('Case study: long memory in the adding problem')

F('Motivation and scope of the case study', L(
    ('The adding problem \\refHS',
     ['two marked numbers in a long sequence must be added',
      'the marks can be far apart: a test of long memory']),
    ('\\refBKK, Section 5.2',
     ['a generic TCN against LSTM, GRU and RNN of equal size',
      'claim: the TCN converges faster and to a lower error']),
    ('Replication',
     ['sequence length $T = 200$, the settings of their supplement',
      'test error against the training iteration, as in their Figure 2'])), 'small')

F('The adding problem', L(
    ('Input: a sequence of $T$ pairs',
     ['first coordinate: independent uniform draws on $[0, 1]$',
      'second coordinate: 1 at two positions, 0 elsewhere']),
    ('Target',
     ['the sum of the two values marked by 1']),
    ('Reference error',
     ['always predicting 1: mean squared error (MSE) $1/6 \\approx 0.167$',
      'on the test set used here: @{a.base}, the paper quotes 0.1767']),
    ('What a model must do',
     ['store the first marked value until the second one arrives',
      'ignore the other $T - 2$ values'])), 'small')

F('Specification of the replication', table(
    TB + 'p{2.2cm}' + TB + 'p{6.0cm}' + TB + 'p{2.9cm}', '\\textbf{Model} & \\textbf{Settings} & \\textbf{Weights}',
    ['TCN & kernel 6, 7 blocks, 27 channels, Adam, learning rate 0.002 & @{a.tcn.npar}',
     'LSTM & 2 layers of 77 units, forget bias 5, SGD, rate 0.001, clipping 50 & @{a.lstm.npar}',
     'LSTM (Adam) & the same network, Adam, learning rate 0.002 & @{a.lstma.npar}',
     'GRU & 2 layers of 87 units, Adam, learning rate 0.002 & @{a.gru.npar}',
     'RNN & 2 layers of 152 units, Adam, learning rate 0.002 & @{a.rnn.npar}'],
    size='footnotesize') + L(
    ('TCN and LSTM: Tables 2 and 3 of the supplement',
     ['TCN weights drawn from $N(0, 0.01)$, weight normalisation']),
    ('Other rows: set here at about 70,000 weights',
     ['the paper lists no GRU or RNN settings for this task']),
    ('Training',
     ['50,000 sequences, batches of 32, 7,000 iterations, 1,000 test sequences'])), 'footnotesize')

chart('Test error on the adding problem', 'aits_ch6_adding', 'AITS_ch6_adding', [
    ('Mean squared error on 1,000 test sequences, $T = 200$',
     ['dotted line: the error of always predicting 1'])],
    h='0.5\\textheight')

interp('the adding problem (1/2)', [
    ('TCN and GRU solve the task',
     ['MSE below 0.01 after @{a.gru.solved} iterations (GRU) and @{a.tcn.solved} (TCN)',
      'after 7,000 iterations: GRU @{a.gru.final}, TCN @{a.tcn.final}']),
    ('LSTM and RNN stay at the reference error',
     ['LSTM @{a.lstm.final}, with Adam @{a.lstma.final}, RNN @{a.rnn.final}',
      'no better than always predicting 1']),
    ('The optimiser is not the cause',
     ['the LSTM fails with both of its optimisers'])])

interp('the adding problem (2/2)', [
    ('Agreement with the paper',
     ['Table 1 reports $T = 600$: TCN $5.8 \\times 10^{-5}$, GRU $5.3 \\times 10^{-5}$, LSTM 0.164, RNN 0.177',
      'the same split into two groups at $T = 200$']),
    ('One claim is not reproduced',
     ['the paper finds the TCN faster than the GRU',
      'here the GRU crosses 0.01 first, with settings chosen in this chapter']),
    ('Equal size does not mean equal memory',
     ['the gates of the LSTM had to learn to hold a value for up to 200 steps',
      'the TCN sees @{t.adding} steps by construction'])])

recap('the adding problem', [
    ('A published stress test, replicated',
     ['TCN and GRU succeed, LSTM and RNN fail within 7,000 iterations']),
    ('Long memory is an empirical property',
     ['of the architecture, its initialisation and its training']),
    ('Next: producing a whole horizon',
     ['the encoder--decoder model'])])


# =============================================================================
# 6. ENCODER-DECODER MODELS
# =============================================================================
D.section('Encoder--decoder models')

chart('Error by hour of the forecast day', 'aits_ch6_hour', 'AITS_ch6_load', [
    ('Mean absolute error of each target hour',
     ['@{l.n} forecast days', 'LSTM and TCN: direct output layer for the 24 hours',
      'encoder--decoder LSTM and DeepAR: one step at a time, 36 steps'])],
    h='0.5\\textheight')

interp('the error by hour', [
    ('The error peaks at midday for every model',
     ['12:00: LightGBM @{l.lgb.h12}, LSTM @{l.lstm.h12}, TCN @{l.tcn.h12} MW',
      'the midday load depends on rooftop solar output (Chapter 3)']),
    ('LightGBM is ahead at night',
     ['03:00: LightGBM @{l.lgb.h3} MW, LSTM @{l.lstm.h3}, TCN @{l.tcn.h3} MW']),
    ('Step-by-step decoders',
     ['encoder--decoder LSTM: @{l.seq2seq.h3} MW at 03:00, @{l.seq2seq.h12} at 12:00',
      'DeepAR: @{l.deepar.h3} and @{l.deepar.h12} MW',
      'their forecasts pass through 12 unobserved hours first'])])



F('The encoder--decoder architecture', L(
    ('Encoder: a recurrent network over the window',
     [Eq('\\mathbf{h}_t = f_{\\mathrm{enc}}\\left(\\mathbf{h}_{t-1}, \\mathbf{x}_t\\right), \\qquad t = 1, \\dots, L'),
      'the final state $\\mathbf{h}_L$ summarises the window']),
    ('Decoder: a second network over the horizon',
     [Eq('\\mathbf{s}_j = f_{\\mathrm{dec}}\\left(\\mathbf{s}_{j-1},\\, \\hat y_{j-1},\\, \\mathbf{c}_j\\right), \\qquad \\hat y_j = \\mathbf{v}^{\\top} \\mathbf{s}_j + a, \\qquad \\mathbf{s}_0 = \\mathbf{h}_L'),
      '$\\mathbf{s}_j$: decoder state at forecast step $j = 1, \\dots, H$',
      '$\\mathbf{c}_j$: covariates of step $j$, $\\hat y_0$: the last observation',
      '$f_{\\mathrm{enc}}, f_{\\mathrm{dec}}$: LSTM or GRU steps, $\\mathbf{v}, a$: output weights']),
    ('Sequence-to-sequence models',
     ['\\refSVL, \\refCho', 'input and output sequences of different lengths'])), 'small')

F('Teacher forcing and exposure bias', L(
    ('Teacher forcing \\refBVJS',
     ['in training the decoder receives the true $y_{j-1}$',
      'every step is then a one-step forecast: fast, stable training']),
    ('At forecast time the truth is unknown',
     ['the decoder receives its own forecast $\\hat y_{j-1}$',
      'the recursive strategy of Chapter 3, inside the network']),
    ('Exposure bias',
     ['the decoder never saw its own errors during training',
      'errors can accumulate along the horizon']),
    ('Day-ahead load',
     ['the decoder runs 36 steps: 12 hours to midnight, then the 24 targets'])), 'small')

F('Direct output layer and recursive decoder', L(
    ('Direct output layer',
     ['one forward pass gives the $H$ forecasts',
      'the horizon is fixed by the size of the output layer']),
    ('Recursive decoder',
     ['any horizon from the same weights',
      'covariates of each future step enter where they apply',
      'sampling instead of feeding the mean gives sample paths: Section 7']),
    ('The trade-off of Chapter 3 returns',
     ['direct: no error accumulation, no coherence between steps',
      'recursive: coherent paths, accumulated errors'])), 'small')

recap('encoder--decoder models', [
    ('An encoder summarises the window',
     ['a decoder unrolls the horizon step by step']),
    ('Teacher forcing trains one-step forecasts',
     ['the rollout feeds forecasts back: exposure bias']),
    ('Over the @{l.n} days',
     ['encoder--decoder LSTM: MAE @{l.seq2seq.mae} MW, direct LSTM: @{l.lstm.mae} MW']),
    ('Next: a decoder that samples',
     ['DeepAR'])])



# =============================================================================
# 7. DEEPAR
# =============================================================================
D.section('DeepAR: an autoregressive recurrent network')

chart('DeepAR forecast of one week of the load', 'aits_ch6_deepar_fan', 'AITS_ch6_load', [
    ('Left: quantiles of 200 sample paths',
     ['issued at 12:00 of $d - 1$', 'week from @{w.first} to @{w.last}',
      'right: 30 of the paths of the first day'])],
    h='0.5\\textheight')

interp('the DeepAR forecast', [
    ('The paths are smooth and coherent',
     ['each path is one possible day: its hours move together',
      'the dependence comes from feeding each draw back']),
    ('The spread changes with the hour',
     ['mean 90\\% width: @{d.w0} MW at 00:00, @{d.w12} MW at 12:00, @{d.w23} MW at 23:00',
      'the uncertainty pattern is learned, not assumed']),
    ('In this week',
     ['@{d.fan.in90}\\% of the 168 hours fall inside the 90\\% interval',
      'calibration over @{l.n} days is judged in Section 9'])])



pframe('Probabilistic demand forecasting at scale', [
    ('\\refSFGJ',
     ['forecasts for hundreds of thousands of products',
      'many short, intermittent series of very different scales']),
    ('One model for all series',
     ['a global model in the sense of Chapter 3',
      'new products are forecast from the behaviour of similar ones']),
    ('A full predictive distribution',
     ['stock decisions need quantiles (Chapter 4)',
      'sample paths give the law of sums over a lead time'])],
    'amazon', 'An Amazon fulfilment centre', h='0.34\\textheight')

F('The DeepAR model', L(
    ('Target: the law of the future given the past',
     [Eq('Q_\\Theta\\left(\\mathbf{z}_{i, t_0:T} \\mid \\mathbf{z}_{i, 1:t_0 - 1}, \\mathbf{x}_{i, 1:T}\\right) = \\prod_{t = t_0}^{T} \\ell\\left(z_{i,t} \\mid \\theta(\\mathbf{h}_{i,t}, \\Theta)\\right)'),
      '$z_{i,t}$: value of series $i$ at time $t$, $\\mathbf{x}_{i,t}$: covariates',
      '$[1, t_0 - 1]$: conditioning range, $[t_0, T]$: prediction range']),
    ('An autoregressive recurrent network',
     [Eq('\\mathbf{h}_{i,t} = h\\left(\\mathbf{h}_{i,t-1},\\, z_{i,t-1},\\, \\mathbf{x}_{i,t},\\, \\Theta\\right)'),
      '$h$: a multi-layer LSTM with weights $\\Theta$',
      '$\\ell(z \\mid \\theta)$: a fixed law with parameters $\\theta$, computed from $\\mathbf{h}_{i,t}$']),
    ('Section 3 of \\refSFGJ', [])), 'small')

F('Likelihood models', L(
    ('Gaussian, for real-valued data',
     [Eq('\\mu = \\mathbf{w}_\\mu^{\\top} \\mathbf{h}_{i,t} + b_\\mu, \\qquad \\sigma = \\log\\left(1 + \\exp\\left(\\mathbf{w}_\\sigma^{\\top} \\mathbf{h}_{i,t} + b_\\sigma\\right)\\right)'),
      'the map $u \\mapsto \\log(1 + e^{u})$ (softplus) keeps $\\sigma$ positive']),
    ('Negative binomial, for counts',
     [Eq('\\mu = \\log\\left(1 + \\exp\\left(\\mathbf{w}_\\mu^{\\top} \\mathbf{h}_{i,t} + b_\\mu\\right)\\right), \\qquad \\alpha = \\log\\left(1 + \\exp\\left(\\mathbf{w}_\\alpha^{\\top} \\mathbf{h}_{i,t} + b_\\alpha\\right)\\right)'),
      'mean $\\mu$, shape $\\alpha$, variance $\\mu + \\mu^{2} \\alpha$',
      'the law of Chapter 4 with size $r = 1 / \\alpha$']),
    ('Section 3.1',
     ['the law is chosen to match the data, as in Chapter 4'])), 'small')

F('Training by maximum likelihood', L(
    ('Log-likelihood of the training windows',
     [Eq('\\mathcal{L}(\\Theta) = \\sum_{i=1}^{N} \\sum_{t = t_0}^{T} \\log \\ell\\left(z_{i,t} \\mid \\theta(\\mathbf{h}_{i,t})\\right)'),
      '$N$: number of series, maximised by stochastic gradient descent',
      '$\\mathbf{h}_{i,t}$ is a deterministic function of observed values: no latent state']),
    ('Windows',
     ['fixed length $T$, starting points spread over each series',
      'a window may start before the series: missing values set to zero']),
    ('Encoder and decoder share their weights',
     ['the likelihood terms of the conditioning range are included as well']),
    ('Section 3.2',
     ['training uses the observed $z_{i,t-1}$: teacher forcing'])), 'small')

F('Scale handling', L(
    ('Series of very different sizes share one network',
     ['inputs and outputs would span orders of magnitude']),
    ('Scale of each series from its conditioning range',
     [Eq('\\nu_i = 1 + \\frac{1}{t_0} \\sum_{t=1}^{t_0} z_{i,t}'),
      'the input $z_{i,t-1}$ is divided by $\\nu_i$']),
    ('The output is multiplied back',
     ['Gaussian: $\\mu = \\nu_i\\, o_\\mu$, $\\sigma = \\nu_i\\, \\mathrm{softplus}(o_\\sigma)$',
      'negative binomial: $\\mu = \\nu_i\\, \\mathrm{softplus}(o_\\mu)$, $\\alpha = \\mathrm{softplus}(o_\\alpha) / \\sqrt{\\nu_i}$',
      '$o_\\mu, o_\\sigma, o_\\alpha$: outputs of the network']),
    ('Weighted sampling of windows',
     ['a window of series $i$ is drawn with probability proportional to $\\nu_i$',
      'large series are few: uniform sampling would underfit them']),
    ('Section 3.3', [])), 'footnotesize')

F('Covariates', L(
    ('Any input known over the prediction range',
     ['calendar fields, prices and promotions, planned events']),
    ('Features of the paper, Section 3.4',
     ['age: distance to the first observation of the series',
      'hour of the day and day of the week for hourly data',
      'encoded as increasing numbers, standardised']),
    ('One categorical feature per series',
     ['an embedding: a vector of learned numbers for each series',
      'series with similar behaviour obtain nearby vectors']),
    ('Covariates carry the absolute time',
     ['the position inside the window is random by construction'])), 'small')

F('Ancestral sampling', L(
    ('State at the forecast origin',
     ['the recursion run over the conditioning range with observed values']),
    ('For $t = t_0, \\dots, T$',
     [Eq('\\tilde z_{i,t} \\sim \\ell\\left(\\cdot \\mid \\theta(\\tilde{\\mathbf{h}}_{i,t})\\right), \\qquad \\tilde{\\mathbf{h}}_{i,t} = h\\left(\\tilde{\\mathbf{h}}_{i,t-1},\\, \\tilde z_{i,t-1},\\, \\mathbf{x}_{i,t},\\, \\Theta\\right)'),
      'each draw $\\tilde z_{i,t}$ is fed back as the next input']),
    ('Repeated $M$ times',
     ['$M$ sample paths from the joint law of the prediction range',
      '$M = 200$ in the paper and in this chapter']),
    ('Quantiles from the paths',
     ['of each time point, or of any function of the path: sums, maxima',
      'the path forecasts of Chapter 4'])), 'small')

F('Worked example: the scale of two series', L(
    ('Two electricity customers of Section 8',
     ['mean hourly load: @{e.size.med} kW (the median customer) and @{e.size.max} kW (the largest)']),
    ('Scales',
     ['$\\nu \\approx 1 + $ @{e.size.med} and $\\nu \\approx 1 + $ @{e.size.max}',
      'after division both inputs are of order 1']),
    ('The same network output for both',
     ['$o_\\mu = 1.2$ means 1.2 times the recent mean of the customer',
      'the weights describe shapes, the scale is restored by $\\nu_i$']),
    ('Romanian load, first training window',
     ['mean of the conditioning week @{wk.mean} MW: $\\nu = $ @{wk.nu} with the load in GW'])), 'small')

qa([('A DeepAR model is trained with teacher forcing',
     ['at forecast time it is fed the mean $\\mu_t$ instead of a draw',
      'what is lost?'])],
   [('The joint distribution',
     ['one deterministic path of conditional means remains',
      'its step-wise $\\sigma_t$ assume the past equals the mean path',
      'the uncertainty of sums and of later steps is understated'])])

recap('DeepAR', [
    ('An autoregressive LSTM with a likelihood output',
     ['Gaussian or negative binomial']),
    ('Trained by maximum likelihood on windows',
     ['of all series, scaled by $\\nu_i$']),
    ('Forecasts are sample paths',
     ['drawn step by step, 200 per series']),
    ('Next: the electricity experiment of the paper',
     ['370 customers'])])

# =============================================================================
# 8. CASE STUDY: DEEPAR ON ELECTRICITY
# =============================================================================
D.section('Case study: DeepAR on the electricity data')

pframe('Motivation and scope of the case study', [
    ('\\refSFGJ, Section 4',
     ['hourly load of 370 customers \\refTri',
      'DeepAR against matrix factorisation \\refYRD']),
    ('Published result',
     ['normalised deviation 0.07 for DeepAR, 0.16 for matrix factorisation',
      'normalised root mean squared error 1.00 against 1.15']),
    ('Replication',
     ['the settings of the paper on the same data',
      'two benchmarks the paper does not report: seasonal naive, LightGBM'])],
    'meter', 'A smart electricity meter', h='0.40\\textheight')

chart('Scale of the 370 customers', 'aits_ch6_elec_data', 'AITS_ch6_elec', [
    ('Left: mean hourly load of each customer',
     ['from @{e.first} to @{e.trainlast}', 'right: the last training week of two customers, divided by their mean'])],
    h='0.48\\textheight')

interp('the customer scales', [
    ('The scales span four orders of magnitude',
     ['smallest active customer @{e.size.min} kW, median @{e.size.med} kW, largest @{e.size.max} kW']),
    ('A few customers carry the total',
     ['the ten largest: @{e.size.top10}\\% of the load',
      'an accuracy measure summed over customers is driven by them']),
    ('After scaling the shapes are comparable',
     ['daily and weekly cycles of similar relative size',
      'this is what one network can share across customers'])])

F('Specification of the experiment', table(
    TB + 'p{3.4cm}' + TB + 'p{7.8cm}', '\\textbf{Element} & \\textbf{Setting of \\refSFGJ}',
    ['Training range & 1 January to 31 August 2014, hourly, 370 customers',
     'Test & 7 rolling windows of 24 hours, 1 to 7 September 2014, one model for all',
     'Ranges & conditioning 168 hours, prediction 24 hours',
     'Network & 3 LSTM layers of 40 cells, customer embedding of size 20',
     'Likelihood & Gaussian, scale $\\nu_i$ and weighted sampling',
     'Covariates & age, hour of the day, day of the week',
     'Training & 500,000 windows, Adam, learning rate 0.001, batches of 64, early stopping',
     'Forecast & median and quantiles of 200 sample paths'],
    size='footnotesize') + L(
    ('Early stopping here',
     ['10\\% of the windows held out, at most 6 passes over the rest'])), 'small')

F('Accuracy measures of the experiment', L(
    ('Normalised deviation (ND)',
     [Eq('\\mathrm{ND} = \\frac{\\sum_{i,t} |z_{i,t} - \\hat z_{i,t}|}{\\sum_{i,t} |z_{i,t}|}'),
      '$\\hat z_{i,t}$: the median of the predictive law']),
    ('Normalised root mean squared error (NRMSE)',
     [Eq('\\mathrm{NRMSE} = \\frac{\\sqrt{\\frac{1}{n} \\sum_{i,t} (z_{i,t} - \\hat z_{i,t})^{2}}}{\\frac{1}{n} \\sum_{i,t} |z_{i,t}|}'),
      '$n$: number of customer-hours in the test period']),
    ('$\\rho$-risk: a normalised quantile loss',
     [Eq('\\rho\\text{-risk} = \\frac{\\sum_{i,t} 2\\,\\rho_\\rho\\left(z_{i,t} - \\hat z^{\\rho}_{i,t}\\right)}{\\sum_{i,t} z_{i,t}}'),
      '$\\rho_\\rho$: the pinball loss of Chapter 4 at level $\\rho$, $\\hat z^{\\rho}$: quantile forecast'])), 'footnotesize')

chart('Accuracy on the seven test days', 'aits_ch6_elec_scores', 'AITS_ch6_elec', [
    ('ND and NRMSE over @{e.n} customers and 168 hours',
     ['from @{e.testfirst} to @{e.testlast}',
      'dashed line: the value published for DeepAR'])],
    h='0.46\\textheight')

interp('the accuracy (1/2)', [
    ('The published ND is reproduced',
     ['DeepAR: ND @{e.da.nd}, against 0.07 in the paper',
      'NRMSE @{e.da.nrmse}, below the published 1.00']),
    ('Two benchmarks the paper does not report',
     ['seasonal naive: ND @{e.sn.nd}, NRMSE @{e.sn.nrmse}',
      'global LightGBM: ND @{e.lg.nd}, NRMSE @{e.lg.nrmse}']),
    ('Matrix factorisation was a weak benchmark',
     ['its published ND of 0.16 is above the seasonal naive of this replication'])])

interp('the accuracy (2/2)', [
    ('The global LightGBM is more accurate than DeepAR',
     ['ND @{e.lg.nd} against @{e.da.nd}',
      'DM test on the 168 hourly losses: statistic @{e.lg.dmt}, $p = $ @{e.lg.dmp}']),
    ('DeepAR beats the seasonal naive',
     ['difference in ND @{e.sn.dm}, statistic @{e.sn.dmt}, $p = $ @{e.sn.dmp}']),
    ('Scale handling is essential',
     ['without it: ND @{e.ns.nd}, NRMSE @{e.ns.nrmse}',
      'largest third of the customers: ND @{e.ns.large}, against @{e.da.large} with scaling']),
    ('Small customers are harder for every model',
     ['smallest third: DeepAR @{e.da.small}, LightGBM @{e.lg.small}, seasonal naive @{e.sn.small}'])])



chart('Calibration and the forecasts of one customer', 'aits_ch6_elec_calib', 'AITS_ch6_elec', [
    ('Left: share of observations below each quantile',
     ['right: customer number @{e.example}, seven day-ahead forecasts'])],
    h='0.48\\textheight')

interp('the calibration', [
    ('The DeepAR quantiles are close to the diagonal',
     ['share below the 0.1, 0.5 and 0.9 quantiles: @{e.da.cov10}, @{e.da.cov50}, @{e.da.cov90}',
      'coverage of the 80\\% interval: @{e.da.c80}\\%']),
    ('Without scale handling',
     ['@{e.ns.cov10}, @{e.ns.cov50}, @{e.ns.cov90}',
      'coverage of the 80\\% interval: @{e.ns.c80}\\%']),
    ('Quantile losses of DeepAR',
     ['0.5-risk @{e.da.rho50}, 0.9-risk @{e.da.rho90}']),
    ('Seven days are a short test period',
     ['the paper evaluates the same seven days'])])

recap('DeepAR on the electricity data', [
    ('The published accuracy is reproduced',
     ['ND @{e.da.nd} with the settings of the paper']),
    ('Strong benchmarks change the picture',
     ['LightGBM @{e.lg.nd}, seasonal naive @{e.sn.nd}']),
    ('Scale handling',
     ['ND @{e.ns.nd} without it']),
    ('Next: one series, many forecast origins',
     ['the Romanian load'])])


# =============================================================================
# 9. DEEP MODELS ON THE ROMANIAN LOAD
# =============================================================================
D.section('Deep models against the benchmarks on the Romanian load')

pframe('Claim and protocol of the load comparison', [
    ('Claim to be tested',
     ['a sequence network forecasts the load better than LightGBM']),
    ('Protocol of Chapters 1, 3 and 4',
     ['issue at 12:00 of $d-1$, the 24 hours of $d$',
      'sliding 364-day window, refit every 28 days',
      '@{l.n} forecast days, @{l.first} to @{l.last}']),
    ('Benchmarks on the same origins',
     ['seasonal naive: the same hour a week earlier',
      'pooled LightGBM of Chapter 3'])],
    'pylon', 'Transmission line in the Predelu\\c{s} pass, Romania', h='0.40\\textheight')

F('Networks of the backtest', table(
    TB + 'p{2.9cm}' + TB + 'p{6.3cm}' + TB + 'p{1.6cm}', '\\textbf{Model} & \\textbf{Architecture} & \\textbf{Weights}',
    ['MLP & the window stacked, one hidden layer of 64 units & @{l.mlp.npar}',
     'RNN & 64 units, direct output layer & @{l.rnn.npar}',
     'LSTM & 64 units, direct output layer & @{l.lstm.npar}',
     'GRU & 64 units, direct output layer & @{l.gru.npar}',
     'TCN & kernel 3, 6 blocks, 32 channels, direct output layer & @{l.tcn.npar}',
     'Encoder--decoder LSTM & 64 units each, decoder over 36 steps & @{l.seq2seq.npar}',
     'DeepAR & 3 LSTM layers of 40 cells, Gaussian likelihood & @{l.deepar.npar}'],
    size='footnotesize') + L(
    ('Common settings',
     ['window of 168 hours, Adam, at most 30 passes, early stopping',
      'point networks: squared error, the loss of the LightGBM benchmark',
      'DeepAR: median of 200 paths, the covariates of the other networks']),
    ('Training of DeepAR',
     ['80 passes at the first fit, learning rate 0.001',
      'each refit continues from the previous weights, at most 20 passes'])), 'footnotesize')

F('Leakage-free training of the networks', L(
    ('Everything is fitted before the issue time',
     ['weights, scaling constants and the stopping epoch']),
    ('At each refit',
     ['training window: the 364 days before 12:00 of $d - 1$',
      'validation: its last 28 days, never the forecast days',
      'a new random initialisation, except for DeepAR']),
    ('Between refits',
     ['the weights are frozen, only the input window moves']),
    ('Architectures were fixed in advance',
     ['64 units, 168 hours, one learning rate',
      'no setting was tuned on the forecast days'])), 'small')

chart('Accuracy of the nine methods', 'aits_ch6_load_scores', 'AITS_ch6_load', [
    ('MAE and RMSE over @{l.n} forecast days of 24 hours',
     ['from @{l.first} to @{l.last}'])],
    h='0.52\\textheight')

interp('the accuracy (1/2)', [
    ('Every network beats the seasonal naive',
     ['seasonal naive: MAE @{l.snaive.mae} MW',
      'networks: from @{l.rnn.mae} MW (RNN) to @{l.mlp.mae} MW (MLP)']),
    ('No network beats LightGBM in MAE',
     ['LightGBM @{l.lgb.mae} MW',
      'closest: RNN @{l.rnn.mae}, GRU @{l.gru.mae}, TCN @{l.tcn.mae} MW']),
    ('In RMSE four networks are below LightGBM',
     ['LightGBM @{l.lgb.rmse} MW',
      'RNN @{l.rnn.rmse}, GRU @{l.gru.rmse}, TCN @{l.tcn.rmse}, LSTM @{l.lstm.rmse} MW',
      'none of these differences is significant (next slides)'])])

interp('the accuracy (2/2)', [
    ('The plain RNN matches the gated networks',
     ['RNN @{l.rnn.mae}, GRU @{l.gru.mae}, LSTM @{l.lstm.mae} MW',
      'with a window of 168 hours and calendar inputs, gates bring no gain here']),
    ('The MLP is the weakest network',
     ['@{l.mlp.mae} MW with @{l.mlp.npar} weights']),
    ('Step-by-step decoders are behind direct outputs',
     ['encoder--decoder LSTM @{l.seq2seq.mae} MW, DeepAR @{l.deepar.mae} MW']),
    ('Public holidays, @{l.nhol} forecast days',
     ['LightGBM @{l.lgb.hol} MW, RNN @{l.rnn.hol} MW, seasonal naive @{l.snaive.hol} MW'])])

F('Statistical comparison with LightGBM', table(
    'lrrrrr', '\\textbf{Network} & $\\bar d$ (MW) & \\textbf{DM} & $p$ & $p$, \\textbf{Bonferroni} & $p$, \\textbf{squared error}',
    [f'{nm} & @{{l.{k}.dm}} & @{{l.{k}.dmt}} & @{{l.{k}.dmp}} & @{{l.{k}.dmpb}} & @{{l.{k}.dmp2}}'
     for nm, k in (('MLP', 'mlp'), ('RNN', 'rnn'), ('LSTM', 'lstm'), ('GRU', 'gru'), ('TCN', 'tcn'),
                   ('Encoder--decoder LSTM', 'seq2seq'), ('DeepAR', 'deepar'))],
    size='footnotesize') + L(
    ('Loss differential of the daily MAE',
     ['$d_t = \\mathrm{MAE}_t(\\text{network}) - \\mathrm{MAE}_t(\\text{LightGBM})$, @{l.n} days',
      'DM test with the correction of \\refHLN, HAC variance with 6 lags (Chapter 1)']),
    ('Bonferroni correction for seven comparisons',
     ['each $p$-value is multiplied by 7, capped at 1']),
    ('No network is significantly better',
     ['last column: the same test on the daily mean squared error'])), 'footnotesize')



chart('Spread across random seeds', 'aits_ch6_seeds', 'AITS_ch6_load', [
    ('MAE of the whole backtest for five random seeds',
     ['diamond: the forecast averaged over the five runs',
      'dashed line: LightGBM'])],
    h='0.46\\textheight')

interp('the spread across seeds', [
    ('The same architecture gives different backtests',
     ['RNN: from @{s.rnn.min} to @{s.rnn.max} MW',
      'LSTM: @{s.lstm.min} to @{s.lstm.max} MW, TCN: @{s.tcn.min} to @{s.tcn.max} MW']),
    ('Two runs of one model can differ significantly',
     ['first two seeds of the RNN: $\\bar d = $ @{s.rnn.pair.d} MW, DM $p = $ @{s.rnn.pair.p}']),
    ('Averaging the five runs lowers the error',
     ['RNN @{s.rnn.ens}, TCN @{s.tcn.ens}, LSTM @{s.lstm.ens} MW, LightGBM @{s.lgb} MW']),
    ('Averaged networks against LightGBM',
     ['DM $p$-values: RNN @{s.rnn.ens.p}, TCN @{s.tcn.ens.p}, LSTM @{s.lstm.ens.p}'])])



chart('Probabilistic forecasts of DeepAR', 'aits_ch6_load_prob', 'AITS_ch6_load', [
    ('CRPS, 90\\% coverage and PIT histogram',
     ['CRPS from 19 quantiles, interval $[\\hat q_{0.05}, \\hat q_{0.95}]$', 'past-error methods: Chapter 4',
      '@{l.n} forecast days'])],
    h='0.46\\textheight')

interp('the probabilistic forecasts of DeepAR', [
    ('DeepAR has the higher CRPS',
     ['@{d.da.crps} MW against @{d.lg.crps} MW for LightGBM with past errors',
      'DM test on the daily CRPS: statistic @{d.dmt}, $p = $ @{d.dmp}']),
    ('Its intervals are too narrow',
     ['90\\% interval: coverage @{d.da.c90}\\%, mean width @{d.da.w90} MW',
      'past errors: @{d.lg.c90}\\% and @{d.lg.w90} MW']),
    ('The PIT histogram is U-shaped',
     ['@{d.da.tails}\\% of the observations fall outside the 90\\% interval']),
    ('The finding of Chapter 4 holds for DeepAR',
     ['a spread learned on the training window understates the forecast error'])])

qa([('A report: an LSTM beats LightGBM by 2\\%',
     ['one training run, one test year',
      'which three items must the report add?'])],
   [('Seeds, a test and the validation rule',
     ['the spread over several seeds: here up to @{s.rnn.sd} MW of standard deviation',
      'a DM test of the loss differential on origins fixed in advance',
      'proof that early stopping and tuning used data before each origin'])])

recap('deep models on the Romanian load', [
    ('Networks reach the accuracy of LightGBM',
     ['RNN, GRU and TCN within @{l.tcn.dmabs} MW in MAE, not significant']),
    ('They do not exceed it',
     ['the claim of the section is not supported on this series']),
    ('Seeds matter as much as architectures',
     ['averaging runs is the cheapest improvement']),
    ('Next: many related series',
     ['the setting of global deep models'])])



# =============================================================================
# 10. GLOBAL DEEP MODELS ON M5
# =============================================================================
D.section('Global deep models: DeepAR on the M5 sales')

pframe('Count data and many series', [
    ('The setting DeepAR was built for',
     ['@{m5.n} products of store CA\\_1, department FOODS\\_3',
      'intermittent counts, scales from near zero to hundreds per day']),
    ('Benchmark of Chapter 3',
     ['global LightGBM with the Tweedie loss',
      'Chapter 4: a negative binomial law around its mean']),
    ('DeepAR here',
     ['negative binomial likelihood, product embedding',
      'conditioning 56 days, prediction 28 days',
      'covariates: calendar, SNAP days, events, relative price, age'])],
    'walmart', 'A Walmart Supercenter', h='0.36\\textheight')

chart('Point and quantile accuracy on M5', 'aits_ch6_m5_scores', 'AITS_ch6_m5', [
    ('Left: WRMSSE of the point forecasts (Chapter 3)',
     ['right: WSPL of the quantile forecasts (Chapter 4)',
      '28 test days from @{m5.first} to @{m5.last}'])],
    h='0.46\\textheight')

interp('the accuracy on M5', [
    ('DeepAR has the lowest WRMSSE',
     ['@{m5.da.w}, LightGBM @{m5.lg.w}, 28-day moving average @{m5.ma.w}',
      'difference to LightGBM @{m5.pr.d}, bootstrap 95\\% interval [@{m5.pr.lo}, @{m5.pr.hi}]']),
    ('The gain comes from the fast-selling products',
     ['mean RMSSE of the faster half: @{m5.da.fast} against @{m5.lg.fast}',
      'slower half: @{m5.da.slow} against @{m5.lg.slow}']),
    ('Quantiles: DeepAR and the simplest law are level',
     ['WSPL @{m5.da.s}, negative binomial around the 28-day mean @{m5.nma.s}',
      'negative binomial around LightGBM @{m5.nlg.s}',
      'difference to it @{m5.ps.d}, interval [@{m5.ps.lo}, @{m5.ps.hi}]']),
    ('One forecast origin',
     ['the interval resamples the @{m5.n} products, not the time'])], 'footnotesize')



chart('Randomised PIT on M5', 'aits_ch6_m5_pit', 'AITS_ch6_m5', [
    ('All products and test days, 10 bins',
     ['left: negative binomial law around the LightGBM mean (Chapter 4)',
      'right: DeepAR, PIT from the 200 sample paths'])],
    h='0.42\\textheight')

interp('the randomised PIT', [
    ('Both laws put too much mass in the first bin',
     ['DeepAR @{m5.pit.da0}, law around LightGBM @{m5.pit.lg0}',
      'more low outcomes than forecast']),
    ('The upper tail is close to uniform',
     ['last bin: DeepAR @{m5.pit.da9}, law around LightGBM @{m5.pit.lg9}']),
    ('Coverage of the 95\\% interval',
     ['DeepAR @{m5.da.c}\\%, law around LightGBM @{m5.nlg.c}\\%'])])

F('Global deep models in the literature', L(
    ('One network for many series \\refBen',
     ['weights shared across series, as in Chapter 3 for trees',
      'series-specific inputs: scale, embedding, covariates']),
    ('Evidence from competitions',
     ['M4: the winner combined exponential smoothing with an LSTM \\refSmyl',
      'M5: tree ensembles won, a DeepAR-type ensemble ranked third \\refMFive']),
    ('Conditions reported for recurrent models',
     ['\\refHBB', 'many series of similar behaviour, enough history per series',
      'careful preprocessing: scaling and deseasonalisation']),
    ('This chapter',
     ['one long series: networks match LightGBM',
      '370 customers: LightGBM ahead, 823 products: DeepAR ahead'])), 'small')

recap('global deep models', [
    ('DeepAR on counts: scale, embedding, count law', []),
    ('On M5 it is at least as accurate as LightGBM',
     ['WRMSSE @{m5.da.w} against @{m5.lg.w}']),
    ('The ranking depends on the data set',
     ['electricity: ND @{e.da.nd} against @{e.lg.nd} for LightGBM']),
    ('Next: how AI tools fit into this research',
     ['the discovery loop of the chapter'])])

# =============================================================================
# 11. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('When does a sequence network beat boosted trees?',
     ['load: RNN @{l.rnn.mae} MW, LightGBM @{l.lgb.mae} MW',
      'M5: DeepAR @{m5.da.w}, LightGBM @{m5.lg.w} in WRMSSE']),
    ('Candidate explanations',
     ['the number of related series and their length',
      'covariates that neither model has, such as weather',
      'the match between training loss and accuracy measure']),
    ('What an answer requires',
     ['the same origins and benchmarks for each explanation',
      'several seeds and a test, as in Section 9'])))

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``List comparisons of DeepAR with gradient boosting on public data.\'\'',
      'every DOI is checked on Crossref']),
    ('Hypothesis and code',
     ['prompt: ``Write a TCN with a receptive field of 336 hours and a test of causality.\'\'',
      'prompt: ``Add a check that no validation window ends after the forecast origin.\'\'']),
    ('Robustness and critique',
     ['prompt: ``Which settings of this backtest could favour the network?\'\'']),
    ('Report',
     ['numbers come from the code'])), 'footnotesize')

F('Checks by the researcher', L(
    ('The published specification',
     ['layers, cells, likelihood, scaling: read from the paper, not from memory']),
    ('The information set',
     ['scaling constants, stopping epoch and tuning before each origin']),
    ('The benchmark',
     ['a seasonal naive and a tuned tree model on the same origins']),
    ('The randomness',
     ['several seeds, the spread reported with the mean'])))

F('Exercise: a claim based on a single training run', L(
    ('Constructed example',
     ['an assistant trains the TCN once and reports an MAE of @{s.tcn.min} MW',
      'it concludes that the TCN beats LightGBM at @{s.lgb} MW']),
    ('The check',
     ['the five seeds of the same TCN range from @{s.tcn.min} to @{s.tcn.max} MW',
      'the reported run is the best of the five']),
    ('A second check with a test',
     ['average of the five runs: @{s.tcn.ens} MW, DM $p = $ @{s.tcn.ens.p} against LightGBM',
      'the difference is not separated from noise'])), 'small')

F('Project idea', L(
    ('Deep and tree models across European loads',
     ['hourly load of several countries, Energy-Charts',
      'one global network against one global LightGBM']),
    ('Doctoral extension',
     ['weather covariates known at the issue time',
      'calibration of the DeepAR quantiles by conformal methods']),
    ('Data',
     ['Energy-Charts load, UCI electricity, M5 (public)'])))

F('Key takeaways', L(
    ('Recurrent networks share weights across time',
     ['their gradient is a product of Jacobians']),
    ('Gates and dilations lengthen the memory',
     ['adding problem: GRU and TCN succeed, LSTM and RNN fail']),
    ('DeepAR: likelihood, scale, sampled paths',
     ['the published ND on electricity is reproduced: @{e.da.nd}']),
    ('LightGBM remains a strong benchmark',
     ['ahead on electricity, level on the load, behind on M5']),
    ('A deep model is reported with its seeds',
     ['and tested on origins fixed in advance'])))

import re as _re                                                   # noqa: E402
with open(os.path.abspath(__file__)) as _fh:
    _src = _fh.read()
USED = {k for k in __import__('ch6_common').R if _re.search(r'\\\\ref' + k + r'(?![A-Za-z])', _src)}
for _k, _v in list(V.items()):                                      # p-values below 0.0005
    if _v == '⁅0.000⁆' and (_k.endswith('p') or _k.endswith('dmpb') or _k.endswith('dmp2')):
        V.raw(_k, '$<$0.001')
D.references(bib(USED), per=13)
D.write(V)

