r"""
build_chapter7.py -- Chapter 7 of AITS (lecture): neural basis expansion and MLP forecasters (N-BEATS, N-HiTS, TiDE)
====================================================================================================================
Every number @{key} comes from Quantlets/Ch_07/ch7_numbers.json (generate_all_charts.py); none is typed by hand,
except the facts of the cited papers, stated on the slide.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter7_<slug>.tex
Run:
  python3 Quantlets/Ch_07/generate_all_charts.py
  python3 latex/build_chapter7.py && python3 latex/aits_build.py compile 7
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo           # noqa: E402
import ch7_common as cc                                           # noqa: E402
from ch7_common import bib, load, date                            # noqa: E402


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
    'bengio': ('ch6_bengio.jpg', C + 'ICLR_2025_-_Yoshua_Bengio_02.jpg', 'Photo: Xuthoria (2025); CC BY-SA 4.0; Wikimedia Commons'),
    'transformer': ('ch7_transformer.jpg', C + 'Substation_Power_Transformer_1.jpg', 'Photo: Yoshieslunchbox (2024); CC BY-SA 4.0; Wikimedia Commons'),
    'gadalin': ('ch7_substation_gadalin.jpg', C + 'GadalinCJ_(6).JPG', 'Photo: Țetcu Mircea Rareș (2012); CC BY-SA 3.0; Wikimedia Commons'),
    'fourier': ('ch7_fourier.jpg', C + 'Joseph_Fourier.jpg', 'Lithograph: A. F. B. Geille after J.-L. Boilly (c. 1823); public domain; Wikimedia Commons'),
    'weierstrass': ('ch7_weierstrass.jpg', C + 'Karl_Weierstrass_2.jpg', 'Painting: Conrad Fehr (1895); public domain; Wikimedia Commons'),
    'cmu': ('ch7_cmu_gates.jpg', C + 'Carnegie_Mellon_University_Gates_Hillman_Complex_west_side.jpg', 'Photo: Dllu (2015); CC BY-SA 4.0; Wikimedia Commons'),
}


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.60', wr='0.36', size='small'):
    if key in PH:
        D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)
    else:
        D.frame(title, L(*bullets), size)


D = Deck(7, 'lecture', refs=cc.refs())
TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# NUMBERS
# =============================================================================
N = load()
V = Values()
P = V.put
HT = 'tide' in N                      # TiDE on ETTm2 and ETTh1
HL = 'load' in N                      # the Romanian load

BS = N['bases']
V.int('b.ntr', BS['n_trend'])
V.int('b.nse', BS['n_season'])
V.int('b.K', BS['K'])

M = N['m4']
V.int('m4.n', M['n'])
for k in ('G', 'I', 'GI'):
    for s in ('sMAPE', 'MASE', 'OWA'):
        P(f'm4.{k}.{s}', M['ens'][k][s], 3)
for k, t in (('Naive2', 'n2'), ('sNaive', 'sn'), ('Theta', 'th'), ('ETS', 'ets'), ('ARIMA', 'ar'),
             ('LightGBM (Chapter 3)', 'lgb')):
    for s in ('sMAPE', 'MASE', 'OWA'):
        P(f'm4.{t}.{s}', M['bench'][k][s], 3)
P('m4.smyl', M['pub']['Smyl (ES-RNN), M4 winner']['OWA'], 3)
for k in 'GI':
    P(f'm4.{k}.min', M['mem_stats'][k]['min'], 3)
    P(f'm4.{k}.max', M['mem_stats'][k]['max'], 3)
    P(f'm4.{k}.med', M['mem_stats'][k]['median'], 3)
    for l in ('smape', 'mape', 'mase'):
        P(f'm4.{k}.loss.{l}', M['by_loss'][k][l], 3)
    for i, m in enumerate([2, 3, 4, 5, 6, 7]):
        P(f'm4.{k}.mult{m}', M['by_mult'][k][i], 3)
    V.int(f'm4.{k}.npar', M['npar'][k])
    P(f'm4.{k}.min_s', M['secs'][k] / 60, 1)
for k, t in (('ARIMA', 'ar'), ('LightGBM (Chapter 3)', 'lgb'), ('ETS', 'ets')):
    pr = M['pair'][k]
    P(f'm4.pair.{t}.d', pr['smape'][0], 2, sign=True)
    P(f'm4.pair.{t}.lo', pr['smape'][1], 2, sign=True)
    P(f'm4.pair.{t}.hi', pr['smape'][2], 2, sign=True)
    P(f'm4.pair.{t}.md', pr['mase'][0], 3, sign=True)
    P(f'm4.pair.{t}.mlo', pr['mase'][1], 3, sign=True)
    P(f'm4.pair.{t}.mhi', pr['mase'][2], 3, sign=True)
    P(f'm4.pair.{t}.share', 100 * pr['share_better'], 0)
SC = {int(r[0]): r for r in M['size_curve']}
for s in (1, 3, 6, 18):
    P(f'm4.size{s}', SC[s][1], 3)
    P(f'm4.size{s}.lo', SC[s][2], 3)
    P(f'm4.size{s}.hi', SC[s][3], 3)
EX = M['example']
V.raw('m4.ex', EX['id'])
V.int('m4.ex.n', EX['n'])
for k in ('G', 'I', 'Naive2'):
    P(f'm4.ex.{k}', EX['smape'][k], 1)
P('m4.dec.season', M['decomp']['season_range'], 0)
P('m4.dec.trend', M['decomp']['trend_range'], 2)
P('m4.dec.share', 100 * M['decomp']['share_season_median'], 1)
P('m4.st.top5', 100 * M['stacks']['top5_share'], 0)
P('m4.st.first', M['stacks']['first'], 2)
P('m4.st.last', M['stacks']['last'], 2)

W = N['worked']
V.int('w.g', W['g_block'])
V.int('w.gnet', W['g_net'])
V.int('w.nb720', W['nb720_block'])
V.int('w.nb720t', W['nb720_total'])
for i, v in enumerate(W['nh720_blocks']):
    V.int(f'w.nh720.{i}', v)
V.int('w.nh720t', W['nh720_total'])

ED = N['ett_data']
V.int('e.n', ED['n'])
V.raw('e.first', date(ED['first']))
V.raw('e.last', date(ED['last']))
V.int('e.ntr', ED['n_tr'])
V.int('e.nva', ED['n_va'])
V.int('e.nte', ED['n_te'])
V.raw('e.endtr', date(ED['end_train']))
V.raw('e.endva', date(ED['end_val']))
P('e.otmin', ED['ot_min'], 1)
P('e.otmax', ED['ot_max'], 1)
V.int('e.h1n', ED['h1_n'])
V.int('e.h1u', ED['h1_used'])
V.int('e.nfile', ED['n_file'])

PO = N['pool']
for r in ('24', '12', '8', '4'):
    P(f'po.{r}', PO['interp_mae'][r], 3)

E = N['ett']
for h in (96, 192, 336, 720):
    for m in ('nhits', 'nbeats'):
        r = E['m'][f'{m}_{h}']
        P(f'et.{m}.{h}.mse', r['mse'], 3)
        P(f'et.{m}.{h}.mae', r['mae'], 3)
        V.int(f'et.{m}.{h}.npar', r['npar'])
        P(f'et.{m}.{h}.secs', r['secs'], 1)
        P(f'et.{m}.{h}.tmin', r['trials_mse_min'], 3)
        P(f'et.{m}.{h}.tmax', r['trials_mse_max'], 3)
        P(f'et.{m}.{h}.rho', r['rank_val_test'], 2)
        V.raw(f'et.{m}.{h}.k', ', '.join(str(x) for x in r['kernels']))
        V.raw(f'et.{m}.{h}.r', ', '.join(str(x) for x in r['ratios']))
    g = E['m'][f'gain_{h}']
    P(f'et.gain.{h}.mse', g['mse'], 1)
    P(f'et.gain.{h}.mae', g['mae'], 1)
    P(f'et.gain.{h}.npar', g['npar'], 0)
    P(f'et.loss.{h}.mse', -g['mse'], 1)
P('et.gain', E['avg_gain_mse'], 1)
EXE = E['example']
for i in range(3):
    P(f'et.ex.range{i}', EXE['range'][i], 1)
    V.int(f'et.ex.knots{i}', EXE['knots'][i])
V.raw('et.ex.start', date(EXE['start']))

PUB = N.get('pub', {})
for key, d in PUB.items():
    for h, (mse, mae) in d.items():
        P(f'pub.{key}.{h}.mse', mse, 3)
        P(f'pub.{key}.{h}.mae', mae, 3)

if HT:
    T = N['tide']
    for d in ('ETTm2', 'ETTh1'):
        for h in (96, 192, 336, 720):
            r = T['m'][f'{d}_{h}']
            for s in ('mse', 'mae', 'mse_min', 'mse_max'):
                P(f'td.{d}.{h}.{s}', r[s], 3)
            P(f'td.{d}.{h}.ep', r['epochs'], 0)
            P(f'td.{d}.{h}.min', r['secs'] / 60, 1)
            V.int(f'td.{d}.{h}.npar', r['npar'])
            P(f'td.{d}.{h}.gap', r['mse'] - PUB[f'tide_tide_{d}'][str(h)][0], 3, sign=True)
        P(f'td.{d}.maxgap', max(abs(T['m'][f'{d}_{h}']['mse'] - PUB[f'tide_tide_{d}'][str(h)][0])
                                 for h in (96, 192, 336, 720)), 3)

if HL:
    LD = N['load']
    V.int('l.n', LD['n_days'])
    V.raw('l.first', date(LD['first']))
    V.raw('l.last', date(LD['last']))
    for k in LD['order']:
        m = LD['m'][k]
        P(f'l.{k}.mae', m['mae'], 0)
        P(f'l.{k}.rmse', m['rmse'], 0)
        P(f'l.{k}.mase', m['mase'], 3)
        if 'npar' in m:
            V.int(f'l.{k}.npar', m['npar'])
            P(f'l.{k}.secs', m['secs'], 0)
            P(f'l.{k}.steps', m['steps'], 0)
            V.int(f'l.{k}.refits', m['n_refits'])
            for t, dd in (('lgb', LD['dm_lgb']), ('sn', LD['dm_snaive']), ('rnn', LD['dm_rnn'])):
                P(f'l.{k}.{t}.d', dd[k]['dbar'], 1, sign=True)
                P(f'l.{k}.{t}.t', dd[k]['hln'], 2, sign=True)
                P(f'l.{k}.{t}.p', dd[k]['p'], 3)
            P(f'l.{k}.lgb.pb', LD['dm_lgb'][k]['p_bonf'], 3)
    P('l.ens.mae', LD['ens']['mae'], 0)
    P('l.ens.p', LD['ens']['dm_lgb']['p'], 3)
    P('l.ens.d', LD['ens']['dm_lgb']['dbar'], 1, sign=True)
    V.raw('l.wk.first', date(LD['week']['first']))
    for k, v in LD['week']['mae'].items():
        P(f'l.wk.{k}', v, 0)
    ST = LD['stacks']
    P('l.st.season', ST['season_range'], 0)
    P('l.st.trend', ST['trend_range'], 0)
    P('l.st.trendsd', ST['trend_sd'], 0)
    V.raw('l.st.peak', str(ST['season_peak_hour']))
    V.raw('l.st.trough', str(ST['season_trough_hour']))

# =============================================================================
# OPENING
# =============================================================================
D.frame("Today's question", L(
    ('\\textbf{Question}: can stacked dense layers forecast?',
     ['Chapter 6: recurrent and convolutional networks read the window in order',
      'this chapter: fully connected networks map the whole window to the whole horizon']),
    ('Answer of this chapter',
     ['N-BEATS: residual stacks of blocks that expand the forecast in a basis',
      'N-HiTS: multi-rate inputs and interpolated outputs for long horizons',
      'TiDE: a dense encoder and decoder with covariates']),
    ('Every model is tested on real data',
     ['M4 hourly series, the ETT transformer data, the Romanian load',
      'against the statistical benchmarks and the LightGBM of Chapter 3'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.62cm, minimum height=0.86cm}]
\node[box] (a) {\textbf{1. Dense}\\forecasters};
\node[box, right=of a] (b) {\textbf{2. N-BEATS}\\blocks};
\node[box, right=of b] (c) {\textbf{3. Trend and}\\seasonality};
\node[box, right=of c, fill=IDAred!10, draw=IDAred] (d) {\textbf{4. Case}\\M4 hourly};
\node[box, right=of d] (e) {\textbf{5. N-HiTS}};
\node[box, right=of e, fill=IDAred!10, draw=IDAred] (f) {\textbf{6. Case}\\ETTm2};
\node[box, below=0.38cm of a] (g) {\textbf{7. TiDE}};
\node[box, right=of g, fill=IDAred!10, draw=IDAred] (h) {\textbf{8. Case}\\ETTh1, ETTm2};
\node[box, right=of h] (i) {\textbf{9. Load}\\backtest};
\node[box, right=of i] (j) {\textbf{10. Reading}\\benchmarks};
\node[box, right=of j] (k) {\textbf{11. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, e/f, g/h, h/i, i/j, j/k} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\draw[-{Latex}, thick, MainBlue] (f.south) |- ++(0,-0.19) -| (g.north);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('Three architectures built from dense layers',
     ['N-BEATS (2020), N-HiTS (2023), TiDE (2023)']),
    ('Replications of published experiments',
     ['N-BEATS on M4 Hourly', 'N-HiTS and TiDE on the long-horizon ETT benchmark']),
    ('Evaluation as in Chapters 1 to 6',
     ['rolling origins of the Romanian load, DM tests against LightGBM'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Feed-forward networks (Chapter 6)',
     ['the multilayer perceptron (MLP), ReLU, training by stochastic gradient descent',
      'windows as training examples, early stopping on validation windows']),
    ('Direct multi-output forecasts (Chapter 3)',
     ['one model outputs all $H$ steps of the horizon at once']),
    ('M4 accuracy measures (Chapter 2)',
     ['sMAPE, MASE and the overall weighted average (OWA) relative to Naive2'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Decomposition of a series',
     ['trend and seasonal components: TSA, Chapter 2',
      'Fourier terms for seasonality (Chapter 3)']),
    ('Day-ahead protocol of the load (Chapter 1)',
     ['forecasts issued at 12:00 of day $d-1$ for the 24 hours of day $d$',
      'rolling origins, a sliding 364-day window, refit every 28 days']),
    ('Forecast comparison (Chapter 1)',
     ['loss differentials, the Diebold--Mariano (DM) test'])), 'small')

F('Learning outcomes', L(
    ('State the N-BEATS block and its stacking',
     ['backcast, forecast, doubly residual connections']),
    ('Write the trend and seasonality bases',
     ['and explain what the interpretable stacks identify']),
    ('Explain multi-rate sampling and interpolation',
     ['and the cost of N-HiTS against N-BEATS at long horizons']),
    ('Specify TiDE',
     ['feature projection, dense encoder and decoder, temporal decoder, RevIN']),
    ('Replicate a published benchmark and test it',
     ['exact specification, selection on validation, statistical comparison'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.4cm}' + TB + 'p{4.7cm}' + TB + 'p{2.5cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['M4 Hourly: @{m4.n} series, 700 or 960 hours each, horizon 48 & M4 competition \\refMSAf & N-BEATS',
     'ETTm2: @{e.n} quarter-hours (20 months), 7 channels, @{e.first} to @{e.last} & Electricity Transformer Temperature data \\refZhou & N-HiTS, TiDE',
     'ETTh1: @{e.h1u} hours (20 months), 7 channels & the same source & TiDE',
     'Electricity load, Romania (hourly), from 1 January 2023 & Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data & all three networks'],
    size='footnotesize') + L(
    ('ETT: measurements of two electricity transformers',
     ['six load channels and the oil temperature (OT)'])), 'small')

# =============================================================================
# 1. DENSE FORECASTERS
# =============================================================================
D.section('Fully connected forecasters')

chart('An hourly M4 series and two N-BEATS forecasts', 'aits_ch7_m4_example', 'AITS_ch7_m4', [
    ('Series @{m4.ex} of M4 Hourly, @{m4.ex.n} training hours',
     ['48 test hours, forecasts issued once at the end of the training part',
      'N-BEATS-G and N-BEATS-I are defined in Sections 2 and 3'])],
    h='0.5\\textheight')

interp('the example forecasts', [
    ('Both networks reproduce the daily profile',
     ['including the higher second peak of the test period']),
    ('sMAPE on this series',
     ['N-BEATS-G @{m4.ex.G}, N-BEATS-I @{m4.ex.I}, Naive2 @{m4.ex.Naive2}']),
    ('The networks never saw this series alone',
     ['one model is trained on windows of all @{m4.n} hourly series']),
    ('One series ranks nothing',
     ['Section 4 scores all series against the M4 benchmarks'])])

F('A dense network for the whole horizon', L(
    ('Map the look-back window to the horizon',
     [Eq('\\hat{\\mathbf{y}} = \\left(\\hat y_{T+1}, \\dots, \\hat y_{T+H}\\right) = g_\\theta\\left(y_{T-L+1}, \\dots, y_T\\right)'),
      '$T$: forecast origin, $L$: length of the look-back window',
      '$H$: horizon, $g_\\theta$: a stack of fully connected layers with weights $\\theta$']),
    ('All $H$ steps from one forward pass',
     ['the direct multi-output (MIMO) strategy of Chapter 3',
      'no recursion, so no accumulation of one-step errors']),
    ('Fully connected layer',
     [Eq('\\mathrm{FC}(\\mathbf{x}) = \\mathrm{ReLU}\\left(W \\mathbf{x} + \\mathbf{b}\\right), \\qquad \\mathrm{ReLU}(u) = \\max(u, 0)')])), 'small')

F('Motivation for fully connected forecasters', L(
    ('Evidence before 2019',
     ['statistical methods ahead of most machine learning methods on M3 \\refMSAc',
      'M4: the winner combined exponential smoothing with an LSTM \\refSmyl']),
    ('The claim of \\refOCCB',
     ['a deep network of dense layers, without time-series components',
      'beats the statistical benchmarks and the M4 winner on M4']),
    ('Design aims of N-BEATS',
     ['a simple and generic architecture',
      'an optional decomposition into trend and seasonality'])), 'small')

pframe('The research group behind N-BEATS', [
    ('Element AI and Mila, Montr\\\'eal',
     ['\\refOCCB: Oreshkin, Carpov, Chapados and Bengio',
      'published at the International Conference on Learning Representations (ICLR) 2020']),
    ('Extensions',
     ['N-BEATSx with exogenous inputs \\refOlivares',
      'N-HiTS for long horizons \\refChallu'])],
    'bengio', 'Yoshua Bengio, co-author of N-BEATS', h='0.42\\textheight')

F('Global training on many series', L(
    ('One network for all series of a data set',
     ['each training example: a window cut from one series',
      'weights shared across series, as for the global models of Chapter 3']),
    ('Windows drawn at random',
     ['a series $i$ drawn uniformly, then a cut point $T$ in its history',
      'input: the $L$ values before $T$, target: the $H$ values from $T + 1$']),
    ('Scale',
     ['M4: scale-free losses (sMAPE, MAPE, MASE), no input normalisation',
      'ETT and the load: series standardised with training statistics'])), 'small')

qa([('An MLP maps 336 inputs to 48 outputs',
     ['it is trained on windows of 414 series',
      'which information can it not use?'])],
   [('Anything older than the window',
     ['the look-back $L$ fixes the memory, here 14 days of hours']),
    ('The identity of the series',
     ['no embedding: the network sees only the values of the window']),
    ('Calendar and covariates',
     ['N-BEATS uses the past values only', 'TiDE adds covariates (Section 7)'])])

recap('fully connected forecasters', [
    ('A dense network maps $L$ inputs to $H$ outputs',
     ['one forward pass for the whole horizon']),
    ('Trained globally on windows of many series',
     ['scale handled by the loss or by standardisation']),
    ('Next: the block structure of N-BEATS',
     ['residual stacking and basis expansion'])])

# =============================================================================
# 2. N-BEATS
# =============================================================================
D.section('N-BEATS: blocks and doubly residual stacking')

chart('Partial forecasts of the generic N-BEATS', 'aits_ch7_m4_stacks', 'AITS_ch7_m4', [
    ('Series @{m4.ex}, median over the 18 generic networks',
     ['left: the forecast after the first $s$ stacks, from the last observed value',
      'right: mean absolute forecast of each of the 30 stacks'])],
    h='0.5\\textheight')

interp('the partial forecasts', [
    ('The first stack draws most of the daily profile',
     ['mean absolute contribution @{m4.st.first} against @{m4.st.last} for stack 30']),
    ('Later stacks refine the forecast',
     ['the five largest stacks carry @{m4.st.top5}\\% of the total contribution']),
    ('No stack has a fixed role',
     ['the generic network decides what each stack models']),
    ('The structure behind the chart',
     ['blocks with two outputs, joined by residual connections'])])

BLOCK = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, >=Latex, node distance=0.18cm,
  fc/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, minimum width=1.5cm, minimum height=0.42cm},
  lin/.style={draw=IDAred, fill=IDAred!8, rounded corners, minimum width=1.2cm, minimum height=0.42cm}]
\node (x) {$\mathbf{x}_\ell$};
\node[fc, right=0.35cm of x] (f1) {FC, ReLU};
\node[fc, right=of f1] (f2) {FC, ReLU};
\node[fc, right=of f2] (f3) {FC, ReLU};
\node[fc, right=of f3] (f4) {FC, ReLU};
\node[lin, above right=0.05cm and 0.4cm of f4] (lb) {Linear $\to \boldsymbol\theta^b_\ell$};
\node[lin, below right=0.05cm and 0.4cm of f4] (lf) {Linear $\to \boldsymbol\theta^f_\ell$};
\node[right=0.3cm of lb] (b) {$\hat{\mathbf{x}}_\ell = V^b_\ell \boldsymbol\theta^b_\ell$};
\node[right=0.3cm of lf] (f) {$\hat{\mathbf{y}}_\ell = V^f_\ell \boldsymbol\theta^f_\ell$};
\draw[->] (x) -- (f1); \draw[->] (f1) -- (f2); \draw[->] (f2) -- (f3); \draw[->] (f3) -- (f4);
\draw[->] (f4.east) -- (lb.west); \draw[->] (f4.east) -- (lf.west);
\draw[->] (lb) -- (b); \draw[->] (lf) -- (f);
\end{tikzpicture}
\end{center}
'''
F('The N-BEATS block', BLOCK + L(
    ('Four dense layers, then two linear heads',
     [Eq('\\mathbf{h}_\\ell = \\mathrm{FC}_{\\ell,4}\\left(\\mathrm{FC}_{\\ell,3}\\left(\\mathrm{FC}_{\\ell,2}\\left(\\mathrm{FC}_{\\ell,1}(\\mathbf{x}_\\ell)\\right)\\right)\\right), \\quad \\boldsymbol\\theta^b_\\ell = W^b_\\ell \\mathbf{h}_\\ell, \\quad \\boldsymbol\\theta^f_\\ell = W^f_\\ell \\mathbf{h}_\\ell'),
      '$\\mathbf{x}_\\ell \\in \\mathbb{R}^L$: input of block $\\ell$, $\\mathbf{h}_\\ell$: hidden vector of width $n$',
      '$\\boldsymbol\\theta^b_\\ell, \\boldsymbol\\theta^f_\\ell$: expansion coefficients of the backcast and the forecast'])), 'footnotesize')

F('Basis expansion of the block outputs', L(
    ('Forecast and backcast are linear in a basis',
     [Eq('\\hat{\\mathbf{y}}_\\ell = \\sum_{i=1}^{\\dim \\theta^f} \\theta^f_{\\ell,i}\\, \\mathbf{v}^f_i = V^f_\\ell\\, \\boldsymbol\\theta^f_\\ell, \\qquad \\hat{\\mathbf{x}}_\\ell = V^b_\\ell\\, \\boldsymbol\\theta^b_\\ell'),
      '$\\mathbf{v}^f_i \\in \\mathbb{R}^H$: forecast basis vectors, columns of $V^f_\\ell$',
      '$\\mathbf{v}^b_i \\in \\mathbb{R}^L$: backcast basis vectors, columns of $V^b_\\ell$']),
    ('Generic basis',
     ['$V^f_\\ell$ and $V^b_\\ell$ are learned weight matrices with a bias',
      'the network chooses its own waveforms']),
    ('Fixed bases (Section 3)',
     ['polynomials for the trend, Fourier terms for seasonality',
      'the coefficients $\\boldsymbol\\theta$ then have a meaning'])), 'small')

F('Doubly residual stacking', L(
    ('Each block removes what it explained',
     [Eq('\\mathbf{x}_{\\ell+1} = \\mathbf{x}_\\ell - \\hat{\\mathbf{x}}_\\ell, \\qquad \\mathbf{x}_1 = \\left(y_{T-L+1}, \\dots, y_T\\right)'),
      'backcast residual: the next block sees only the unexplained part']),
    ('The forecasts of all blocks are summed',
     [Eq('\\hat{\\mathbf{y}} = y_T\\, \\mathbf{1}_H + \\sum_{\\ell=1}^{B} \\hat{\\mathbf{y}}_\\ell'),
      '$B$: number of blocks, $\\mathbf{1}_H$: vector of $H$ ones',
      '$y_T \\mathbf{1}_H$: forecast started at the last observed value']),
    ('Two residual paths',
     ['inputs: subtraction of backcasts, outputs: addition of partial forecasts',
      'gradients reach every block directly through the sum'])), 'small')

F('Blocks, stacks and the generic configuration', L(
    ('A stack: blocks of one kind',
     ['a stack forecast is the sum of the forecasts of its blocks',
      'the network forecast is the sum of the stack forecasts']),
    ('N-BEATS-G, the generic network \\refOCCB',
     ['30 stacks of 1 block, 4 layers of 512 units in each block',
      'generic bases, no weights shared between blocks']),
    ('Look-back',
     ['$L = 2H, 3H, \\dots, 7H$ with $H = 48$ on M4 Hourly',
      'one network for each $L$', 'the networks form an ensemble (Section 4)'])), 'small')

F('Worked example: weights of the generic network', L(
    ('One generic block, $L = 7 \\times 48 = 336$, $H = 48$, $n = 512$',
     [Eq('\\underbrace{L n + n}_{\\text{layer 1}} + \\underbrace{3\\,(n^2 + n)}_{\\text{layers 2--4}} + \\underbrace{n L + L}_{\\text{backcast}} + \\underbrace{n H + H}_{\\text{forecast}}'),
      'one block: @{w.g} weights']),
    ('Thirty blocks',
     ['$30 \\times$ @{w.g} $=$ @{w.gnet} weights',
      'the count of the network trained in Section 4: @{m4.G.npar}']),
    ('Reading',
     ['about two thirds of each block are its three inner layers',
      'the input and backcast layers grow with $L$, the forecast layer with $H$'])), 'small')

F('Training losses of the M4 networks', L(
    ('Symmetric mean absolute percentage error',
     [Eq('\\mathrm{sMAPE} = \\frac{200}{H} \\sum_{h=1}^{H} \\frac{|y_{T+h} - \\hat y_{T+h}|}{|y_{T+h}| + |\\hat y_{T+h}|}')]),
    ('Mean absolute percentage error',
     [Eq('\\mathrm{MAPE} = \\frac{100}{H} \\sum_{h=1}^{H} \\frac{|y_{T+h} - \\hat y_{T+h}|}{|y_{T+h}|}')]),
    ('Mean absolute scaled error, season $m = 24$',
     [Eq('\\mathrm{MASE} = \\frac{1}{H} \\sum_{h=1}^{H} \\frac{|y_{T+h} - \\hat y_{T+h}|}{\\frac{1}{n - m} \\sum_{t=m+1}^{n} |y_t - y_{t-m}|}'),
      '$n$: number of past values in the scale, the input window in training',
      'each network is trained on one of the three losses'])), 'footnotesize')

F('The training procedure of N-BEATS on M4', L(
    ('Sampling \\refOCCB',
     ['a batch of 1\\,024 windows, each from a series drawn at random',
      'cut point among the last $L_H \\cdot H$ points of the training part, $L_H = 10$']),
    ('Optimisation',
     ['Adam, learning rate 0.001 \\refKB',
      '5\\,000 batches for each network on M4 Hourly']),
    ('Short series',
     ['inputs before the first observation are set to zero and masked',
      'masked points do not enter the loss or the backcast residual'])), 'small')

qa([('A block outputs a backcast equal to its input',
     ['$\\hat{\\mathbf{x}}_\\ell = \\mathbf{x}_\\ell$',
      'what does the next block receive?'])],
   [('A vector of zeros',
     ['$\\mathbf{x}_{\\ell+1} = \\mathbf{x}_\\ell - \\hat{\\mathbf{x}}_\\ell = \\mathbf{0}$',
      'later blocks then output their biases only, the same for every series']),
    ('The backcast is a means, not an aim',
     ['it is not scored', 'it decides what the next block still has to explain'])])

recap('N-BEATS blocks', [
    ('A block: dense layers, then two linear heads',
     ['backcast coefficients $\\boldsymbol\\theta^b$, forecast coefficients $\\boldsymbol\\theta^f$']),
    ('Doubly residual stacking',
     ['inputs reduced by backcasts, forecasts summed']),
    ('Generic network: 30 stacks with learned bases',
     ['@{m4.G.npar} weights for $L = 336$']),
    ('Next: fixed bases for an interpretable network', [])])

# =============================================================================
# 3. INTERPRETABLE N-BEATS
# =============================================================================
D.section('Interpretable N-BEATS: trend and seasonality bases')

chart('Trend and seasonality bases of N-BEATS-I', 'aits_ch7_bases', 'AITS_ch7_m4', [
    ('Columns of $V^f$ for $H = 48$',
     ['left: the polynomial basis of degree 2',
      'right: three of the @{b.nse} Fourier vectors'])],
    h='0.5\\textheight')

interp('the bases', [
    ('The trend basis contains only slow shapes',
     ['a constant, a line and a parabola over the horizon']),
    ('The seasonality basis contains periodic shapes',
     ['harmonic $i$ completes $i$ cycles over the $H = 48$ steps',
      'harmonic 2 has a period of 24 steps: the daily cycle of hourly data']),
    ('The forecast of a block is a combination of them',
     ['the network outputs only the coefficients'])])

pframe('Polynomials as a basis', [
    ('Weierstrass approximation theorem (1885)',
     ['a continuous function on a closed interval is a uniform limit of polynomials']),
    ('Use in N-BEATS',
     ['a polynomial of low degree over the horizon describes a smooth trend',
      'a low degree keeps the trend from absorbing the daily cycle'])],
    'weierstrass', 'Karl Weierstrass', h='0.44\\textheight')

F('The trend basis', L(
    ('Polynomial of small degree $p$ over the horizon',
     [Eq('\\hat{\\mathbf{y}}^{\\,tr}_{\\ell} = T\\, \\boldsymbol\\theta^f_{\\ell}, \\qquad T = \\left[\\mathbf{1}, \\mathbf{t}, \\mathbf{t}^2, \\dots, \\mathbf{t}^p\\right], \\qquad \\mathbf{t} = \\frac{1}{H}\\left(0, 1, \\dots, H - 1\\right)^{\\top}'),
      '$T \\in \\mathbb{R}^{H \\times (p+1)}$: the trend basis, powers taken element by element',
      '$\\theta^f_{\\ell,0}, \\dots, \\theta^f_{\\ell,p}$: level, slope, curvature, \\dots']),
    ('Degree $p = 2$ in the M4 networks \\refOCCB',
     ['@{b.ntr} coefficients per block, whatever the horizon']),
    ('Backcast',
     ['the same polynomial on the grid of the $L$ past steps'])), 'small')

pframe('Fourier series as a basis', [
    ('Fourier (1822), the theory of heat',
     ['a periodic function as a sum of sines and cosines']),
    ('Use in forecasting',
     ['Fourier terms as regressors for seasonality (Chapter 3)',
      'N-BEATS-I: a Fourier basis for the output of the seasonality stack'])],
    'fourier', 'Joseph Fourier', h='0.44\\textheight')

F('The seasonality basis', L(
    ('Fourier series over the horizon',
     [Eq('\\hat{\\mathbf{y}}^{\\,s}_{\\ell} = S\\, \\boldsymbol\\theta^f_{\\ell}, \\qquad S = \\left[\\mathbf{1}, \\cos(2\\pi \\mathbf{t}), \\dots, \\cos(2\\pi K \\mathbf{t}), \\sin(2\\pi \\mathbf{t}), \\dots, \\sin(2\\pi K \\mathbf{t})\\right]'),
      '$K = \\lfloor H/2 - 1 \\rfloor$ harmonics, $\\mathbf{t}$ as for the trend',
      'harmonic $i$: period $H / i$ steps']),
    ('$H = 48$',
     ['$K = $ @{b.K} harmonics, @{b.nse} columns of $S$',
      'periods from 48 hours down to about 2 hours']),
    ('A periodic, not a seasonal-naive, forecast',
     ['amplitudes and phases are set by the coefficients of each window'])), 'small')

F('The interpretable architecture N-BEATS-I', L(
    ('Two stacks \\refOCCB',
     ['trend stack: 3 blocks, 4 layers of 256 units, polynomial basis',
      'seasonality stack: 3 blocks, 4 layers of 2\\,048 units, Fourier basis']),
    ('Weights shared inside each stack',
     ['the three blocks of a stack have the same weights',
      'each block still sees a different residual input']),
    ('Order: trend first, then seasonality',
     ['the trend stack removes the slow part of the window',
      'the seasonality stack models what is left']),
    ('Size for $L = 336$',
     ['@{m4.I.npar} weights against @{m4.G.npar} for the generic network'])), 'small')

chart('Decomposition of an hourly forecast by N-BEATS-I', 'aits_ch7_m4_decomp', 'AITS_ch7_m4', [
    ('Series @{m4.ex}, median of 18 networks',
     ['interpretable networks, one for each loss and look-back',
      'left: forecast, middle: level and trend stack, right: seasonality stack'])],
    h='0.48\\textheight')

interp('the decomposition', [
    ('The seasonality stack carries the daily profile',
     ['range of @{m4.dec.season} units over the 48 hours']),
    ('The trend stack is almost flat',
     ['range of @{m4.dec.trend} units: a level, not a trend']),
    ('Over all @{m4.n} series',
     ['median share of the forecast variance from the seasonality stack: @{m4.dec.share}\\%']),
    ('Interpretation needs care',
     ['the split depends on the order of the stacks and on the bases'])])

F('Identification of trend and seasonality in N-BEATS-I', L(
    ('The bases restrict the shapes, not the split',
     ['a constant belongs to both bases: the level can sit in either stack',
      'a slow harmonic can mimic a trend over a short horizon']),
    ('The split is learned for accuracy',
     ['no constraint makes the trend stack equal to a smooth trend']),
    ('Compared with a classical decomposition',
     ['STL and X-13 decompose the past', 'N-BEATS-I decomposes the forecast',
      'TSA, Chapter 2 for seasonal--trend decomposition']),
    ('A useful diagnostic',
     ['a trend stack that swings within one day signals a problem'])), 'small')

F('Worked example: coefficients of a block', L(
    ('Trend block, $p = 2$, $H = 48$',
     ['forecast coefficients $\\theta^f_0, \\theta^f_1, \\theta^f_2$',
      'forecast at step $h$: $\\theta^f_0 + \\theta^f_1 \\frac{h-1}{48} + \\theta^f_2 \\left(\\frac{h-1}{48}\\right)^2$']),
    ('Seasonality block, $H = 48$',
     ['@{b.nse} coefficients: a constant, @{b.K} cosines and @{b.K} sines',
      'a pure daily cycle uses only harmonic 2: $a \\cos(4\\pi t) + b \\sin(4\\pi t)$']),
    ('Amplitude and phase of harmonic $i$',
     [Eq('a \\cos(2\\pi i t) + b \\sin(2\\pi i t) = \\sqrt{a^2 + b^2}\\, \\cos\\left(2\\pi i t - \\varphi\\right), \\quad \\tan \\varphi = b / a')])), 'small')

qa([('An interpretable network is trained with $H = 7$',
     ['the data are daily, with a weekly cycle',
      'how many harmonics does its seasonality basis have?'])],
   [('$K = \\lfloor 7/2 - 1 \\rfloor = 2$',
     ['periods of 7 and 3.5 days', 'together with the constant: 5 columns of $S$']),
    ('A longer horizon gives a richer basis',
     ['the basis is tied to $H$, not to the seasonal period of the data'])])

recap('interpretable N-BEATS', [
    ('Fixed bases turn coefficients into components',
     ['polynomial trend of degree 2, Fourier seasonality']),
    ('Two stacks with shared weights',
     ['trend first, seasonality second']),
    ('On M4 Hourly the seasonality stack dominates',
     ['the trend stack is nearly a constant level']),
    ('Next: the published M4 experiment', [])])

# =============================================================================
# 4. CASE STUDY: N-BEATS ON M4 HOURLY
# =============================================================================
D.section('Case study: N-BEATS on the M4 hourly series')

chart('Accuracy of the N-BEATS ensembles on M4 Hourly', 'aits_ch7_m4_scores', 'AITS_ch7_m4', [
    ('OWA relative to Naive2 on the @{m4.n} hourly series',
     ['statistical benchmarks: Chapter 2, LightGBM: Chapter 3',
      'M4 winner: published result on the hourly series'])],
    h='0.5\\textheight')

interp('the accuracy (1/2)', [
    ('The ensembles have the lowest OWA',
     ['N-BEATS-G @{m4.G.OWA}, N-BEATS-I @{m4.I.OWA}, both together @{m4.GI.OWA}',
      'M4 winner @{m4.smyl}, global LightGBM @{m4.lgb.OWA}, ARIMA @{m4.ar.OWA}']),
    ('sMAPE of the ensemble of both kinds',
     ['@{m4.GI.sMAPE} against @{m4.lgb.sMAPE} for LightGBM and @{m4.ar.sMAPE} for ARIMA']),
    ('MASE of the ensemble of both kinds',
     ['@{m4.GI.MASE} against @{m4.lgb.MASE} for LightGBM and @{m4.ar.MASE} for ARIMA'])])

interp('the accuracy (2/2)', [
    ('Single networks are much weaker',
     ['generic: OWA from @{m4.G.min} to @{m4.G.max}',
      'interpretable: from @{m4.I.min} to @{m4.I.max}']),
    ('The ensemble is a central part of the method',
     ['the median of 18 networks beats each of its members']),
    ('Interpretability costs little accuracy here',
     ['OWA @{m4.I.OWA} for N-BEATS-I against @{m4.G.OWA} for N-BEATS-G'])])

F('The published experiment', L(
    ('Data and protocol \\refOCCB',
     ['the M4 data \\refMSAf', 'one forecast origin, the 48 test hours',
      'scored with sMAPE, MASE and OWA as in the competition']),
    ('Hourly settings (Table 18 of the paper)',
     ['$L_H = 10$, batch 1\\,024, 5\\,000 batches, Adam with learning rate 0.001',
      'generic and interpretable networks with the sizes of Sections 2 and 3']),
    ('Ensemble of 180 networks (Section 3.4)',
     ['three losses, six look-backs $L = 2H, \\dots, 7H$, several random initialisations',
      'the forecast is the median of the networks, step by step'])), 'small')

F('The replication on M4 Hourly', L(
    ('Ensemble of this chapter',
     ['3 losses $\\times$ 6 look-backs $=$ 18 networks of each kind',
      'one random initialisation for each combination']),
    ('The published ensemble is ten times larger',
     ['the paper reports an OWA loss below 0.5\\% for an ensemble of 18 (Figure 3)',
      'the size curve below shows what more members add']),
    ('Training cost of one network',
     ['generic @{m4.G.min_s} minutes, interpretable @{m4.I.min_s} minutes on one GPU']),
    ('Benchmarks on the same test hours',
     ['Naive2, sNaive, Theta, ETS, ARIMA (Chapter 2), global LightGBM (Chapter 3)'])), 'small')

F('Overall weighted average', L(
    ('Relative accuracy against Naive2, as in M4',
     [Eq('\\mathrm{OWA} = \\frac{1}{2}\\left(\\frac{\\overline{\\mathrm{sMAPE}}}{\\overline{\\mathrm{sMAPE}}_{\\mathrm{Naive2}}} + \\frac{\\overline{\\mathrm{MASE}}}{\\overline{\\mathrm{MASE}}_{\\mathrm{Naive2}}}\\right)'),
      'bars: means over all series and the 48 horizons',
      'Naive2 on M4 Hourly: sMAPE @{m4.n2.sMAPE}, MASE @{m4.n2.MASE}']),
    ('Evaluation scale of MASE',
     ['the whole training part of each series, $m = 24$']),
    ('Reading',
     ['OWA $< 1$: better than Naive2 on average over the two measures'])), 'small')

chart('Ensemble size, look-back and accuracy', 'aits_ch7_m4_ensemble', 'AITS_ch7_m4', [
    ('Left: median of $k$ networks drawn from 36',
     ['OWA, mean and spread over 200 draws for each $k$', 'right: OWA of single networks against the look-back, mean over the three losses'])],
    h='0.48\\textheight')

interp('the ensemble experiment', [
    ('The first members bring most of the gain',
     ['1 network: @{m4.size1}, 3: @{m4.size3}, 6: @{m4.size6}, 18: @{m4.size18}']),
    ('The spread of the draws shrinks with size',
     ['1 network: from @{m4.size1.lo} to @{m4.size1.hi}',
      '18 networks: from @{m4.size18.lo} to @{m4.size18.hi}']),
    ('Short look-backs are worse',
     ['generic: @{m4.G.mult2} for $L = 2H$, @{m4.G.mult6} for $L = 6H$',
      'interpretable: @{m4.I.mult2} for $L = 2H$, @{m4.I.mult7} for $L = 7H$'])])

F('Paired comparison over the series', table(
    'lrrrr', '\\textbf{Against} & $\\bar d$, \\textbf{sMAPE} & \\textbf{95\\% interval} & $\\bar d$, \\textbf{MASE} & \\textbf{series better}',
    ['ARIMA & @{m4.pair.ar.d} & [@{m4.pair.ar.lo}, @{m4.pair.ar.hi}] & @{m4.pair.ar.md} & @{m4.pair.ar.share}\\%',
     'ETS & @{m4.pair.ets.d} & [@{m4.pair.ets.lo}, @{m4.pair.ets.hi}] & @{m4.pair.ets.md} & @{m4.pair.ets.share}\\%',
     'LightGBM (Chapter 3) & @{m4.pair.lgb.d} & [@{m4.pair.lgb.lo}, @{m4.pair.lgb.hi}] & @{m4.pair.lgb.md} & @{m4.pair.lgb.share}\\%'],
    size='footnotesize') + L(
    ('Difference per series: N-BEATS minus benchmark',
     ['N-BEATS: the median of all 36 networks (G+I)',
      '$d_i = \\mathrm{sMAPE}_i(\\text{N-BEATS}) - \\mathrm{sMAPE}_i(\\text{benchmark})$',
      '95\\% interval: percentile bootstrap over the @{m4.n} series']),
    ('One forecast origin',
     ['the series are the units of the comparison, not the time']),
    ('Last column: share of series with a lower sMAPE', [])), 'footnotesize')

qa([('The ensemble beats ARIMA on M4 Hourly',
     ['would you expect the same on 414 new hourly series?'])],
   [('Only for series like those of M4',
     ['the comparison resamples these series, not new data sets',
      'the test hours are one window at the end of each series']),
    ('Two further checks',
     ['a second test window in time', 'series from another domain, such as the load of Section 9'])])

recap('the M4 case study', [
    ('The N-BEATS ensemble leads on M4 Hourly',
     ['OWA @{m4.GI.OWA}, M4 winner @{m4.smyl}, LightGBM @{m4.lgb.OWA}']),
    ('The median of many networks is essential',
     ['single networks: OWA from @{m4.G.min} to @{m4.I.max}']),
    ('The interpretable network is nearly as accurate', []),
    ('Next: long horizons', ['where N-BEATS becomes costly'])])

# =============================================================================
# 5. N-HiTS
# =============================================================================
D.section('N-HiTS: multi-rate sampling and hierarchical interpolation')

chart('Multi-rate sampling and interpolation on ETTm2', 'aits_ch7_pool', 'AITS_ch7_ett', [
    ('ETTm2 oil temperature, standardised',
     ['a window of the test part',
      'left: the $L = 480$ inputs and their max-pooled versions',
      'right: the next $H = 96$ values and a linear interpolation through knots'])],
    h='0.48\\textheight')

interp('the sampling and the interpolation', [
    ('Pooling keeps the shape of the input',
     ['kernel 8: 60 values instead of 480, the daily cycle remains']),
    ('Few knots describe the target well',
     ['mean absolute error of the interpolation through the true values:',
      '4 knots @{po.24}, 12 knots @{po.8} (standardised units)']),
    ('The idea of N-HiTS',
     ['let each block see the input at one rate',
      'let it forecast few knots, at one time scale'])])

pframe('The research group behind N-HiTS', [
    ('\\refChallu',
     ['Carnegie Mellon University (Auton Lab) and Nixtla',
      'with B. Oreshkin, first author of N-BEATS']),
    ('Published at AAAI 2023', ['the conference of the Association for the Advancement of Artificial Intelligence']),
    ('Open-source implementation',
     ['the NeuralForecast library of Nixtla, also used in the seminar'])],
    'cmu', 'Gates Hillman Complex, Carnegie Mellon University', h='0.40\\textheight')

F('Long horizons and N-BEATS', L(
    ('The output layer grows with the horizon',
     ['generic forecast head: $n \\times H$ weights in every block',
      'look-back $L = 5H$: the input and backcast layers grow as well']),
    ('Worked example: $H = 720$, $L = 3\\,600$, two layers of 512',
     ['one generic block: @{w.nb720} weights, three blocks: @{w.nb720t}']),
    ('Two further problems',
     ['the forecast of each step is free: the long path can be jagged',
      'nothing makes a block specialise on one time scale']),
    ('Long-horizon benchmark',
     ['$H$ = 96, 192, 336, 720 steps, standard since \\refZhou'])), 'small')

F('Multi-rate signal sampling', L(
    ('Each block pools its input \\refChallu',
     [Eq('\\mathbf{x}^{(p)}_\\ell = \\mathrm{MaxPool}\\left(\\mathbf{x}_\\ell, k_\\ell\\right), \\qquad x^{(p)}_{\\ell,j} = \\max_{(j-1)k_\\ell < i \\le j k_\\ell} x_{\\ell,i}'),
      '$k_\\ell$: kernel size of block $\\ell$, $\\mathbf{x}^{(p)}_\\ell \\in \\mathbb{R}^{\\lceil L/k_\\ell \\rceil}$']),
    ('Large kernels: slow components',
     ['fewer inputs, fewer weights in the first layer']),
    ('Then the block of N-BEATS',
     [Eq('\\mathbf{h}_\\ell = \\mathrm{MLP}_\\ell\\left(\\mathbf{x}^{(p)}_\\ell\\right), \\qquad \\boldsymbol\\theta^b_\\ell = W^b_\\ell \\mathbf{h}_\\ell, \\qquad \\boldsymbol\\theta^f_\\ell = W^f_\\ell \\mathbf{h}_\\ell'),
      'the backcast still has $L$ values: the residual input stays at full rate'])), 'small')

F('Hierarchical interpolation', L(
    ('The forecast head outputs few knots',
     ['$\\boldsymbol\\theta^f_\\ell \\in \\mathbb{R}^{m_\\ell}$, $m_\\ell = \\max(\\lfloor H / r_\\ell \\rfloor, 1)$',
      'the paper rounds $H / r_\\ell$ up, the code of this chapter down',
      '$r_\\ell$: downsampling factor of block $\\ell$',
      'the paper writes $\\lceil r_\\ell H \\rceil$ with the expressiveness ratio, the inverse of $r_\\ell$']),
    ('Linear interpolation to the $H$ steps',
     [Eq('\\hat y_{\\ell}(\\tau) = \\theta^f_{\\ell}[\\tau_1] + \\frac{\\theta^f_{\\ell}[\\tau_2] - \\theta^f_{\\ell}[\\tau_1]}{\\tau_2 - \\tau_1}\\,\\left(\\tau - \\tau_1\\right)'),
      '$\\tau_1 \\le \\tau \\le \\tau_2$: the knots next to forecast step $\\tau$',
      '$\\theta^f_{\\ell}[\\tau_j]$: value of the forecast at knot $\\tau_j$']),
    ('A fixed basis of hat functions',
     ['interpolation is linear in $\\boldsymbol\\theta^f_\\ell$: a basis expansion as in N-BEATS'])), 'small')

F('Stacks at several time scales', L(
    ('Long-horizon configuration \\refChallu',
     ['3 stacks of 1 block, 2 layers of 512 units, $L = 5H$',
      'kernels and downsampling factors chosen per data set']),
    ('Coarse to fine',
     ['first stack: large $k$ and large $r$, the slow part of the path',
      'last stack: $k = 1$, $r = 1$, the details']),
    ('Candidate sets of the paper (Table A3)',
     ['kernels: (2,2,2), (4,4,4), (8,8,8), (8,4,1), (16,8,1)',
      'factors: (168,24,1), (24,12,1), (180,60,1), (40,20,1), (64,8,1)']),
    ('Hierarchical interpolation as regularisation',
     ['a stack with $r_\\ell > 1$ cannot produce high-frequency noise'])), 'small')

F('Worked example: weights at $H = 720$', L(
    ('N-HiTS chosen on the validation split of ETTm2',
     ['kernels (@{et.nhits.720.k}), downsampling factors (@{et.nhits.720.r})']),
    ('Weights of the three blocks',
     ['stack 1: @{w.nh720.0}, stack 2: @{w.nh720.1}, stack 3: @{w.nh720.2}',
      'total @{w.nh720t} against @{w.nb720t} for three generic blocks']),
    ('Where the saving comes from',
     ['first layer: $\\lceil L / k_\\ell \\rceil \\times 512$ instead of $L \\times 512$',
      'forecast head: $512 \\times m_\\ell$ instead of $512 \\times H$']),
    ('The backcast head is not reduced',
     ['$512 \\times L$ weights in every block'])), 'small')

chart('Stack outputs of N-HiTS on a long horizon', 'aits_ch7_nhits_stacks', 'AITS_ch7_ett', [
    ('ETTm2, oil temperature',
     ['forecast origin @{et.ex.start}',
      'left: 720 steps of N-HiTS and N-BEATS', 'right: the three stack forecasts of N-HiTS, in degrees'])],
    h='0.48\\textheight')

interp('the stack outputs', [
    ('The stacks split the forecast by time scale',
     ['stack 1: @{et.ex.knots0} knots, range @{et.ex.range0} degrees: a level',
      'stack 2: @{et.ex.knots1} knots, one per 2 hours, range @{et.ex.range1} degrees: the daily cycle',
      'stack 3: all 720 steps, range @{et.ex.range2} degrees: corrections within the day']),
    ('Both networks follow the daily cycle',
     ['the daily peaks are somewhat too low over the 7.5 days']),
    ('The decomposition is learned, not imposed',
     ['only the number of knots of each stack is fixed'])])

qa([('N-HiTS with $H = 96$ and $r_1 = 168$',
     ['how many knots does the first stack forecast?'])],
   [('One: $m_1 = \\max(\\lfloor 96/168 \\rfloor, 1) = 1$',
     ['a constant over the horizon, a level',
      'factors larger than $H$ make a stack forecast the level only'])])

recap('N-HiTS', [
    ('Input pooling: each block reads one time scale',
     ['$\\mathrm{MaxPool}(\\mathbf{x}, k_\\ell)$']),
    ('Output interpolation: few knots per block',
     ['$m_\\ell = \\max(\\lfloor H / r_\\ell \\rfloor, 1)$ values, interpolated to $H$']),
    ('Fewer weights at long horizons',
     ['@{w.nh720t} against @{w.nb720t} at $H = 720$']),
    ('Next: the published long-horizon experiment', [])])

# =============================================================================
# 6. CASE STUDY: N-HiTS ON ETTm2
# =============================================================================
D.section('Case study: N-HiTS against N-BEATS on ETTm2')

chart('Splits of the ETTm2 data', 'aits_ch7_ett_data', 'AITS_ch7_ett', [
    ('Oil temperature of transformer 2',
     ['daily means of the quarter-hours', 'the first 20 months of the file: @{e.first} to @{e.last}',
      '@{e.n} observations, 7 channels'])],
    h='0.48\\textheight')

interp('the ETTm2 data', [
    ('Annual cycle and level shifts',
     ['oil temperature between @{e.otmin} and @{e.otmax} degrees']),
    ('Splits of 12, 4 and 4 months',
     ['training to @{e.endtr}, validation to @{e.endva}',
      '@{e.ntr}, @{e.nva} and @{e.nte} observations, @{e.nfile} in the file']),
    ('One test period for all horizons',
     ['late October 2017 to February 2018: autumn and winter'])])

pframe('Electricity transformer temperature', [
    ('Why the oil temperature matters',
     ['it reflects the thermal load of a transformer',
      'overheating shortens the life of the insulation']),
    ('ETT data \\refZhou',
     ['two transformers, hourly (ETTh) and quarter-hourly (ETTm) versions',
      'a standard data set of the long-horizon benchmark'])],
    'transformer', 'An oil-filled substation power transformer', h='0.42\\textheight')

F('The long-horizon protocol', L(
    ('Rows and splits as in \\refZhou',
     ['the first 20 months, split into 12, 4 and 4 months']),
    ('Each channel is forecast on its own',
     ['one network for the 7 channels, univariate inputs',
      'each channel standardised with its training mean and standard deviation']),
    ('Rolling windows, stride 1',
     ['every test origin with a complete target window is scored']),
    ('Scores on the standardised scale',
     [Eq('\\mathrm{MSE} = \\frac{1}{|\\mathcal{W}|\\, H\\, C} \\sum_{w \\in \\mathcal{W}} \\sum_{c=1}^{C} \\sum_{h=1}^{H} \\left(z_{c, w+h} - \\hat z_{c, w+h}\\right)^2'),
      '$\\mathcal{W}$: test origins, $C = 7$ channels, $z$: standardised values',
      'MAE: the same with absolute errors'])), 'small')

F('The published experiment', L(
    ('Settings of \\refChallu, Table A3',
     ['look-back $L = 5H$, 3 stacks of 1 block, 2 layers of 512 units',
      '1\\,000 training steps, batch 256, MAE loss',
      'Adam, learning rate 0.001, halved three times during training']),
    ('Configuration search',
     ['kernels, downsampling factors and seed drawn 20 times',
      'the draw with the lowest validation MAE is kept']),
    ('Baseline in this chapter',
     ['the same network with $k_\\ell = r_\\ell = 1$: a generic N-BEATS of three blocks',
      'seed chosen on validation among 10 draws'])), 'small')

chart('N-HiTS and N-BEATS on ETTm2 by horizon', 'aits_ch7_ett_scores', 'AITS_ch7_ett', [
    ('Test MSE and MAE, standardised',
     ['all channels and rolling test windows', 'open markers: values reported in Table 1 of \\refChallu'])],
    h='0.48\\textheight')

interp('the long-horizon scores', [
    ('N-HiTS is more accurate only at $H = 96$',
     ['MSE @{et.nhits.96.mse} against @{et.nbeats.96.mse}: @{et.gain.96.mse}\\% lower']),
    ('N-BEATS is more accurate at 192, 336 and 720',
     ['MSE of N-HiTS higher by @{et.loss.192.mse}, @{et.loss.336.mse} and @{et.loss.720.mse}\\%',
      'at 720: N-HiTS @{et.nhits.720.mse}, N-BEATS @{et.nbeats.720.mse}']),
    ('Published values, Table 1 of \\refChallu',
     ['N-HiTS: @{pub.nhits_nhits.96.mse} at 96, @{pub.nhits_nhits.720.mse} at 720',
      'N-BEATS: @{pub.nhits_nbeats.96.mse} at 96, @{pub.nhits_nbeats.720.mse} at 720',
      'close to the values here except N-HiTS at 720'])])

F('Scores by horizon', table(
    'lrrrrrr', '$H$ & \\textbf{N-HiTS MSE} & \\textbf{N-BEATS MSE} & \\textbf{N-HiTS MAE} & \\textbf{N-BEATS MAE} & \\textbf{reported N-HiTS MSE} & \\textbf{weights saved}',
    [f'{h} & @{{et.nhits.{h}.mse}} & @{{et.nbeats.{h}.mse}} & @{{et.nhits.{h}.mae}} & @{{et.nbeats.{h}.mae}} & @{{pub.nhits_nhits.{h}.mse}} & @{{et.gain.{h}.npar}}\\%'
     for h in (96, 192, 336, 720)], size='footnotesize') + L(
    ('Selected configurations',
     ['kernels (@{et.nhits.96.k}) at 96, (@{et.nhits.720.k}) at 720',
      'downsampling factors (@{et.nhits.96.r}) at 96 to 336, (@{et.nhits.720.r}) at 720']),
    ('Weights saved: share of the N-BEATS weights', [])), 'footnotesize')

chart('Configuration search on the validation split', 'aits_ch7_ett_search', 'AITS_ch7_ett', [
    ('Each point: one draw of the configuration',
     ['kernels, downsampling factors and seed', 'validation MAE against test MSE', 'star: the draw kept'])],
    h='0.46\\textheight')

interp('the configuration search', [
    ('Validation ranks the draws only roughly',
     ['Spearman correlation of validation MAE and test MSE: @{et.nhits.96.rho} at 96',
      '@{et.nhits.336.rho} at 336, @{et.nhits.720.rho} at 720']),
    ('The spread of the draws is wide at 720',
     ['test MSE from @{et.nhits.720.tmin} to @{et.nhits.720.tmax}']),
    ('The chosen draw is not always the best on test',
     ['at 192: test MSE @{et.nhits.192.mse} chosen, @{et.nhits.192.tmin} for the best draw',
      'reporting the best test draw would select on the test set'])])

chart('Size and training time by horizon', 'aits_ch7_ett_cost', 'AITS_ch7_ett', [
    ('Weights and training time',
     ['selected networks, 1\\,000 training steps', 'one GPU of a laptop (Apple M-series), batch 256'])],
    h='0.46\\textheight')

interp('the cost', [
    ('N-HiTS grows more slowly with the horizon',
     ['720: @{et.nhits.720.npar} weights against @{et.nbeats.720.npar}']),
    ('Training time is short for both',
     ['@{et.nhits.720.secs} against @{et.nbeats.720.secs} seconds at 720']),
    ('The search costs more than one network',
     ['20 draws per horizon for N-HiTS, 10 for N-BEATS'])])

qa([('A paper reports N-HiTS against N-BEATS',
     ['N-HiTS: best of 20 configurations, N-BEATS: one configuration',
      'is the comparison fair?'])],
   [('Not without care',
     ['a larger search gives a better validation score by selection alone',
      'here N-BEATS got 10 draws of its seed, N-HiTS 20 draws of its settings']),
    ('A fair design',
     ['the same search budget for both, chosen on validation only'])])

recap('the ETTm2 case study', [
    ('N-HiTS is ahead of N-BEATS only at $H = 96$',
     ['N-BEATS has the lower MSE at 192, 336 and 720']),
    ('The advantage at 720 does not reproduce',
     ['same rows, splits and settings of Table A3, a search for each model']),
    ('With fewer weights',
     ['@{et.gain.720.npar}\\% fewer at $H = 720$']),
    ('Selection on validation is noisy',
     ['test MSE of the draws at 720: @{et.nhits.720.tmin} to @{et.nhits.720.tmax}']),
    ('Next: covariates and a dense encoder', [])])

# =============================================================================
# 7. TiDE
# =============================================================================
D.section('TiDE: dense encoder and decoder with covariates')

if HT:
    chart('A long-horizon forecast of TiDE', 'aits_ch7_tide_example', 'AITS_ch7_tide', [
        ('ETTm2, oil temperature, $L = H = 720$',
         ['three random seeds of the network of Section 8'])],
        h='0.48\\textheight')

    interp('the TiDE forecast', [
        ('A smooth path with the daily cycle',
         ['calendar features tell the network the time of day of each step']),
        ('The three seeds give almost the same path',
         ['the daily peaks are lower than observed in the second half']),
        ('The network behind the chart',
         ['covariates enter the encoder and a decoder for each step'])])

TIDE = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, >=Latex, node distance=0.25cm,
  rb/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum height=0.55cm},
  io/.style={align=center}]
\node[io] (y) {look-back\\ $\mathbf{y}_{1:L}$};
\node[io, below=0.15cm of y] (x) {covariates\\ $\mathbf{x}_{1:L+H}$};
\node[rb, right=0.5cm of x] (p) {feature\\projection};
\node[rb, right=0.6cm of p, yshift=0.4cm] (e) {dense\\encoder};
\node[rb, right=of e] (d) {dense\\decoder};
\node[rb, right=of d] (r) {reshape\\ $p \times H$};
\node[rb, right=of r] (t) {temporal\\decoder};
\node[io, right=0.4cm of t] (o) {$\hat{\mathbf{y}}_{L+1:L+H}$};
\node[rb, above=0.35cm of d, draw=IDAred, fill=IDAred!8] (lin) {linear map $L \to H$};
\draw[->] (y) -| (e); \draw[->] (x) -- (p); \draw[->] (p) -- (e); \draw[->] (e) -- (d); \draw[->] (d) -- (r);
\draw[->] (r) -- (t); \draw[->] (t) -- (o); \draw[->] (p.south) |- ++(0,-0.3) -| (t.south);
\draw[->] (y.north) |- (lin.west); \draw[->] (lin.east) -| (o.north);
\end{tikzpicture}
\end{center}
'''
F('The TiDE architecture', TIDE + L(
    ('Time-series dense encoder (TiDE) \\refDas',
     ['every box is made of residual blocks of dense layers',
      'covariates known for the horizon enter twice: in the encoder and per step'])), 'footnotesize')

F('The residual block of TiDE', L(
    ('Hidden layer, linear skip, normalisation',
     [Eq('\\mathrm{RB}(\\mathbf{u}) = \\mathrm{LN}\\left(\\mathrm{Dropout}\\left(W_2\\, \\mathrm{ReLU}(W_1 \\mathbf{u} + \\mathbf{b}_1) + \\mathbf{b}_2\\right) + W_s \\mathbf{u} + \\mathbf{b}_s\\right)'),
      '$W_1$: hidden layer, $W_2$: output layer, $W_s$: linear skip',
      'LN: layer normalisation \\refBa, Dropout: random zeroing of units in training']),
    ('Hyperparameters of a block',
     ['input size, hidden size, output size, dropout rate']),
    ('Compared with N-BEATS',
     ['two layers per block instead of four', 'a skip connection inside every block'])), 'small')

F('Feature projection and dense encoder', L(
    ('Covariates of each step projected',
     [Eq('\\tilde{\\mathbf{x}}_t = \\mathrm{RB}_{\\mathrm{proj}}\\left(\\mathbf{x}_t\\right) \\in \\mathbb{R}^{\\tilde r}, \\qquad t = 1, \\dots, L + H'),
      '$\\mathbf{x}_t \\in \\mathbb{R}^{r}$: covariates at step $t$, $\\tilde r < r$: projected size']),
    ('Encoder on the stacked inputs',
     [Eq('\\mathbf{e} = \\mathrm{Encoder}\\left(\\mathbf{y}_{1:L};\\, \\tilde{\\mathbf{x}}_{1:L+H};\\, \\mathbf{a}\\right)'),
      '$\\mathbf{a}$: static attributes of the series, $[\\,\\cdot\\,;\\,\\cdot\\,]$: stacking',
      'Encoder: $n_e$ residual blocks of hidden size $d$']),
    ('Projection keeps the input small',
     ['$(L + H)\\, \\tilde r$ instead of $(L + H)\\, r$ covariate inputs'])), 'small')

F('Dense decoder and temporal decoder', L(
    ('Decoder: one vector for each step',
     [Eq('\\mathbf{g} = \\mathrm{Decoder}(\\mathbf{e}) \\in \\mathbb{R}^{p H}, \\qquad D = \\mathrm{Reshape}(\\mathbf{g}) = [\\mathbf{d}_1, \\dots, \\mathbf{d}_H] \\in \\mathbb{R}^{p \\times H}'),
      '$p$: decoder output size per step']),
    ('Temporal decoder: the same block at every step',
     [Eq('\\hat y_{L+t} = \\mathrm{RB}_{\\mathrm{temp}}\\left(\\mathbf{d}_t;\\, \\tilde{\\mathbf{x}}_{L+t}\\right) + \\left(A\\, \\mathbf{y}_{1:L}\\right)_t, \\qquad t = 1, \\dots, H'),
      '$\\tilde{\\mathbf{x}}_{L+t}$: projected covariates of step $t$: a direct path for calendar effects',
      '$A \\in \\mathbb{R}^{H \\times L}$: global linear residual from the look-back'])), 'small')

F('Reversible instance normalisation', L(
    ('Each window standardised by its own statistics',
     [Eq('\\tilde y_t = \\gamma\\, \\frac{y_t - \\mu}{\\sigma} + \\beta, \\qquad \\mu = \\frac{1}{L}\\sum_{t=1}^{L} y_t, \\quad \\sigma^2 = \\frac{1}{L}\\sum_{t=1}^{L} (y_t - \\mu)^2 + \\epsilon'),
      '$\\gamma, \\beta$: learned scale and shift, $\\epsilon$: a small constant']),
    ('The output is mapped back',
     [Eq('\\hat y_{L+t} = \\mu + \\sigma\\, \\frac{\\hat{\\tilde y}_{L+t} - \\beta}{\\gamma}')]),
    ('Reversible instance normalisation (RevIN)',
     ['removes level shifts between training and test windows',
      'the network forecasts the shape, the window supplies the level'])), 'small')

F('A linear model as a special case', L(
    ('Without hidden layers TiDE is linear',
     ['only the global residual $A\\, \\mathbf{y}_{1:L}$ and linear covariate maps remain']),
    ('Theory in \\refDas, Appendix A',
     ['for a linear dynamical system, a linear map of a long enough look-back',
      'reaches the optimal forecast error as $L$ grows']),
    ('Practical reading',
     ['the dense layers model what the linear part misses',
      'a linear baseline is the natural benchmark (Chapter 9)'])), 'small')

F('The published TiDE settings', L(
    ('Long-horizon benchmark of \\refDas, Table 8',
     ['look-back $L = 720$, batch 512, MSE loss, cosine decay of the learning rate',
      'RevIN, calendar covariates of each step']),
    ('ETTm2',
     ['hidden size 512, 2 encoder and 2 decoder blocks, $p = 16$',
      'temporal decoder hidden size 128, no dropout, learning rate $2.52 \\times 10^{-4}$']),
    ('ETTh1',
     ['hidden size 256, 2 encoder and 2 decoder blocks, $p = 8$',
      'dropout 0.3, learning rate $3.82 \\times 10^{-5}$']),
    ('Splits: 12, 4 and 4 months of 30 days', ['the row boundaries of the authors\' code'])), 'small')

qa([('TiDE gets the hour of day of every target step',
     ['N-HiTS gets only the past values',
      'which of the two can forecast a holiday?'])],
   [('Only a model with a holiday covariate',
     ['TiDE, if the holiday flag is among its covariates',
      'N-HiTS can only repeat patterns of its look-back']),
    ('ETT has no holiday covariate',
     ['the calendar features are time of day, weekday, day, month and week'])])

recap('TiDE', [
    ('Dense encoder and decoder of residual blocks', []),
    ('Covariates enter twice',
     ['flattened in the encoder, per step in the temporal decoder']),
    ('RevIN and a global linear residual',
     ['level handled by the window, a linear model as the base']),
    ('Next: TiDE on the long-horizon benchmark', [])])

# =============================================================================
# 8. CASE STUDY: TiDE
# =============================================================================
if HT:
    D.section('Case study: TiDE on ETTh1 and ETTm2')

    chart('TiDE on ETTh1 and ETTm2 by horizon', 'aits_ch7_tide_scores', 'AITS_ch7_tide', [
        ('Test MSE, standardised, mean of three seeds',
         ['bars: smallest and largest of the three seeds',
          'open markers: values reported in Table 2 of \\refDas'])],
        h='0.48\\textheight')

    interp('the TiDE scores', [
        ('ETTh1, MSE at 96 and 720',
         ['here @{td.ETTh1.96.mse} and @{td.ETTh1.720.mse}',
          'reported @{pub.tide_tide_ETTh1.96.mse} and @{pub.tide_tide_ETTh1.720.mse}']),
        ('ETTm2, MSE at 96 and 720',
         ['here @{td.ETTm2.96.mse} and @{td.ETTm2.720.mse}',
          'reported @{pub.tide_tide_ETTm2.96.mse} and @{pub.tide_tide_ETTm2.720.mse}']),
        ('ETTm2 matches Table 2, ETTh1 is slightly above',
         ['ETTm2: within @{td.ETTm2.maxgap} of Table 2 at every horizon',
          'ETTh1: from @{td.ETTh1.96.gap} at 96 to @{td.ETTh1.720.gap} at 720']),
        ('Seeds move the score little',
         ['ETTm2 at 720: from @{td.ETTm2.720.mse_min} to @{td.ETTm2.720.mse_max}'])])

    F('Scores of TiDE by horizon', table(
        'lrrrrrr', '$H$ & \\textbf{ETTh1 MSE} & \\textbf{reported} & \\textbf{ETTm2 MSE} & \\textbf{reported} & \\textbf{ETTm2 MAE} & \\textbf{reported}',
        [f'{h} & @{{td.ETTh1.{h}.mse}} & @{{pub.tide_tide_ETTh1.{h}.mse}} & @{{td.ETTm2.{h}.mse}} & @{{pub.tide_tide_ETTm2.{h}.mse}} & @{{td.ETTm2.{h}.mae}} & @{{pub.tide_tide_ETTm2.{h}.mae}}'
         for h in (96, 192, 336, 720)], size='footnotesize') + L(
        ('Mean of three seeds, standardised scale', []),
        ('Weights of the networks',
         ['ETTm2: @{td.ETTm2.720.npar} at $H = 720$, ETTh1: @{td.ETTh1.720.npar}']),
        ('The same rows and splits as the N-HiTS case',
         ['12, 4 and 4 months of the first 20 months'])), 'footnotesize')

    F('Comparing TiDE with N-HiTS', L(
        ('Within one paper',
         ['\\refDas report N-HiTS on their own splits and look-back',
          'ETTm2 at 720: N-HiTS @{pub.tide_nhits_ETTm2.720.mse}, TiDE @{pub.tide_tide_ETTm2.720.mse}']),
        ('Across the two replications of this chapter',
         ['ETTm2 at 720: N-HiTS @{et.nhits.720.mse}, N-BEATS @{et.nbeats.720.mse}, TiDE @{td.ETTm2.720.mse}',
          'same rows and test months', 'look-back $5H$ against 720, 20 draws against 3 seeds']),
        ('Benchmark tables mix protocols',
         ['splits, look-back and the handling of the last batch differ between papers'])), 'small')

    qa([('TiDE beats N-HiTS by 0.01 in MSE at one horizon',
         ['three seeds, one data set',
          'what would make the claim credible?'])],
       [('A test with a known error rate',
         ['loss differentials of the same test windows, with serial dependence',
          'the seed spread of both models, not only of TiDE']),
        ('More than one data set',
         ['the ranking of long-horizon models changes between data sets'])])

    recap('the TiDE case study', [
        ('TiDE is accurate on both ETT data sets',
         ['ETTm2 at 720: MSE @{td.ETTm2.720.mse}, reported @{pub.tide_tide_ETTm2.720.mse}',
          'ETTh1 slightly above the reported values']),
        ('Seeds matter little for this dense network', []),
        ('Benchmark numbers depend on the protocol',
         ['splits and look-back must match before a comparison']),
        ('Next: the three networks on the Romanian load', [])])

# =============================================================================
# 9. THE ROMANIAN LOAD
# =============================================================================
if HL:
    D.section('N-BEATS, N-HiTS and TiDE on the Romanian load')

    chart('Day-ahead accuracy on the Romanian load', 'aits_ch7_load_scores', 'AITS_ch7_load', [
        ('MAE and RMSE over @{l.n} forecast days',
         ['@{l.first} to @{l.last}, forecasts issued at 12:00 of the previous day',
          'benchmarks of Chapters 3 and 6 on the same origins'])],
        h='0.48\\textheight')

    interp('the load accuracy', [
        ('The three networks of this chapter',
         ['N-BEATS-I @{l.nbeats_i.mae}, N-HiTS @{l.nhits.mae}, TiDE @{l.tide.mae} MW']),
        ('The benchmarks',
         ['LightGBM @{l.lgb.mae}, RNN of Chapter 6 @{l.rnn.mae}, seasonal naive @{l.snaive.mae} MW']),
        ('N-HiTS, N-BEATS-I: not separated from LightGBM',
         ['DM test on the daily MAE: $p = $ @{l.nhits.lgb.p} and @{l.nbeats_i.lgb.p}']),
        ('TiDE is less accurate than LightGBM',
         ['$\\bar d = $ @{l.tide.lgb.d} MW, $p$ @{l.tide.lgb.p}']),
        ('Average of the three networks',
         ['@{l.ens.mae} MW, against LightGBM: $\\bar d = $ @{l.ens.d} MW, $p = $ @{l.ens.p}'])])

    pframe('The Romanian transmission grid', [
        ('Load: the demand served by the grid',
         ['hourly values from the ENTSO-E transparency data']),
        ('Day-ahead forecasts are operational',
         ['scheduling of generation and of cross-border exchanges'])],
        'gadalin', 'High-voltage substation, Gădălin, Cluj county', h='0.42\\textheight')

    F('Setting of the load backtest', L(
        ('The protocol of Chapters 3 to 6',
         ['issue at 12:00 of $d - 1$, the 24 hours of $d$ are steps 13 to 36',
          'sliding window of 364 days, refit every 28 days, @{l.nhits.refits} refits']),
        ('Inputs and outputs',
         ['$L = 168$ hours, $H = 48$ steps, batches of 256 windows',
          'last 28 days of each window for validation and early stopping']),
        ('The three networks',
         ['N-BEATS-I and N-HiTS on the load only, MAE loss',
          'TiDE with the calendar covariates of Chapter 6, MSE loss']),
        ('Weights',
         ['N-BEATS-I @{l.nbeats_i.npar}, N-HiTS @{l.nhits.npar}, TiDE @{l.tide.npar}'])), 'small')

    F('Statistical comparison with LightGBM', table(
        'lrrrrr', '\\textbf{Network} & $\\bar d$ (MW) & \\textbf{DM} & $p$ & $p$, \\textbf{Bonferroni} & $\\bar d$ \\textbf{vs RNN}',
        [f'{nm} & @{{l.{k}.lgb.d}} & @{{l.{k}.lgb.t}} & @{{l.{k}.lgb.p}} & @{{l.{k}.lgb.pb}} & @{{l.{k}.rnn.d}}'
         for nm, k in (('N-BEATS-I', 'nbeats_i'), ('N-HiTS', 'nhits'), ('TiDE', 'tide'))],
        size='footnotesize') + L(
        ('Loss differential of the daily MAE',
         ['$d_t = \\mathrm{MAE}_t(\\text{network}) - \\mathrm{MAE}_t(\\text{LightGBM})$, @{l.n} days',
          'DM test with the correction of \\refHLN, HAC variance with 6 lags']),
        ('Bonferroni correction for three comparisons', []),
        ('Last column', ['difference to the RNN of Chapter 6, in MW'])), 'footnotesize')

    chart('Stack outputs of N-BEATS-I on the load', 'aits_ch7_load_stacks', 'AITS_ch7_load', [
        ('Left: trend and seasonality stacks, all days',
         ['the 24 target hours', 'right: one week of forecasts from @{l.wk.first}'])],
        h='0.48\\textheight')

    interp('the load stacks', [
        ('The seasonality stack draws the daily profile',
         ['mean range @{l.st.season} MW, lowest at hour @{l.st.trough}, highest at hour @{l.st.peak}']),
        ('The trend stack moves the level of the day',
         ['standard deviation of its daily mean across days: @{l.st.trendsd} MW']),
        ('Errors of the week',
         ['LightGBM @{l.wk.lgb}, N-BEATS-I @{l.wk.nbeats_i}, N-HiTS @{l.wk.nhits}, TiDE @{l.wk.tide} MW'])])

    qa([('TiDE has calendar covariates, N-HiTS has none',
         ['which days should favour TiDE?'])],
       [('Days whose profile differs from the last week',
         ['public holidays and the days around them',
          'the change between summer and winter time']),
        ('A check',
         ['compare the daily errors of the two networks on those days only'])])

    recap('the load backtest', [
        ('Dense networks on a single long series',
         ['N-BEATS-I @{l.nbeats_i.mae}, N-HiTS @{l.nhits.mae}, TiDE @{l.tide.mae} MW']),
        ('None is significantly better than LightGBM',
         ['LightGBM @{l.lgb.mae} MW', 'TiDE is significantly less accurate']),
        ('The stacks of N-BEATS-I are readable',
         ['daily profile in the seasonality stack, level in the trend stack']),
        ('Next: how to read long-horizon benchmark tables', [])])

# =============================================================================
# 10. READING LONG-HORIZON BENCHMARKS
# =============================================================================
D.section('Interpretation of long-horizon benchmark tables')

F('Content of a benchmark table', L(
    ('One number per model, data set and horizon',
     ['usually a single training run, one test split, no interval']),
    ('Hidden choices',
     ['splits, look-back, standardisation, test windows, the last incomplete batch',
      'the search budget of each model']),
    ('In this chapter',
     ['N-HiTS on ETTm2 at 96: test MSE of the 20 draws from @{et.nhits.96.tmin} to @{et.nhits.96.tmax}',
      'the gap to N-BEATS at 96 is smaller than this spread'])), 'small')

F('Reproduction of a published ranking', L(
    ('Table 1 of \\refChallu, ETTm2',
     ['N-HiTS ahead of N-BEATS at all four horizons',
      'MSE at 720: @{pub.nhits_nhits.720.mse} against @{pub.nhits_nbeats.720.mse}']),
    ('This chapter: the protocol of Table A3',
     ['same rows and splits as the paper',
      'N-HiTS ahead only at 96: @{et.nhits.96.mse} against @{et.nbeats.96.mse}',
      'at 720: @{et.nhits.720.mse} against @{et.nbeats.720.mse}']),
    ('Where the difference can come from',
     ['the draws of the search: N-HiTS at 720 from @{et.nhits.720.tmin} to @{et.nhits.720.tmax}',
      'one search per model and horizon, one test period, no test of the gap']),
    ('Reading',
     ['a ranking in one paper is one outcome of a noisy experiment',
      'a replication under the same protocol is the check'])), 'small')

F('Rules for a fair comparison', L(
    ('The same protocol for every model',
     ['splits, look-back, scaling, test windows fixed in advance']),
    ('The same search budget',
     ['number of configurations and seeds, chosen on validation only']),
    ('Uncertainty of the score',
     ['spread over seeds, a test of the loss differentials (Chapter 1)',
      'several data sets, with a correction for multiple comparisons']),
    ('A linear and a seasonal naive baseline',
     ['Chapter 9 shows how often they match deep models'])), 'small')

qa([('A table shows model A ahead on 20 of 28 cells',
     ['7 data sets $\\times$ 4 horizons, one run each',
      'is A better than B?'])],
   [('The cells are not independent',
     ['the four horizons of one data set share the network and the test period']),
    ('A stronger design',
     ['seeds, tests per data set, a sign test over data sets, not over cells'])])

recap('interpretation of benchmark tables', [
    ('A table cell is one draw of a noisy experiment', []),
    ('Fix protocol and budget before testing', []),
    ('Report seeds, intervals and tests', []),
    ('Next: how AI tools fit into this research', [])])

# =============================================================================
# 11. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('When does the basis of a network matter?',
     ['M4 Hourly: generic OWA @{m4.G.OWA}, interpretable @{m4.I.OWA}',
      'ETTm2: interpolated outputs ahead only at $H = 96$, behind at 192 to 720']),
    ('Candidate explanations',
     ['the smoothness of the target path over the horizon',
      'the number of series and windows for training',
      'the size of the search over configurations']),
    ('What an answer requires',
     ['the same protocol and budget for each architecture',
      'several seeds and data sets, a test of each difference'])))

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``List replications of N-HiTS on ETT with their splits and look-back.\'\'',
      'every DOI and arXiv number is checked on Crossref or arXiv']),
    ('Hypothesis and code',
     ['prompt: ``Write N-HiTS with a Fourier forecast head instead of interpolation.\'\'',
      'prompt: ``Add a check that no test window is used for model selection.\'\'']),
    ('Robustness and critique',
     ['prompt: ``Which settings of this benchmark could favour N-HiTS?\'\'']),
    ('Report',
     ['numbers come from the code'])), 'footnotesize')

F('Checks by the researcher', L(
    ('The published specification',
     ['layers, widths, kernels, factors, losses: read from the paper tables']),
    ('The data protocol',
     ['splits, standardisation statistics from the training part only']),
    ('The benchmark',
     ['a seasonal naive and a tuned tree model on the same origins']),
    ('The randomness and the search',
     ['seeds and draws reported with the chosen configuration'])))

F('Exercise: model selection on the test set', L(
    ('Constructed example',
     ['an assistant runs the 20 N-HiTS draws at $H = 192$',
      'it reports the lowest test MSE: @{et.nhits.192.tmin}']),
    ('The check',
     ['the draw chosen on validation scores @{et.nhits.192.mse}',
      'the reported number is the minimum over 20 test scores']),
    ('Consequence',
     ['N-BEATS (@{et.nbeats.192.mse}) would appear beaten, yet it is ahead',
      'only the validation choice is a valid out-of-sample number'])), 'small')

F('Project idea', L(
    ('Interpretable stacks for European loads',
     ['N-BEATS-I and N-HiTS on the hourly load of several countries',
      'against LightGBM with calendar features on the same origins']),
    ('Doctoral extension',
     ['a holiday-aware basis: an extra stack driven by the calendar',
      'test of the stack outputs against a classical decomposition']),
    ('Data',
     ['Energy-Charts load, M4 Hourly, ETT (public)'])))

F('Key takeaways', L(
    ('N-BEATS: dense blocks with basis expansion',
     ['doubly residual stacking of backcasts and forecasts']),
    ('Fixed bases give interpretable stacks',
     ['the split between stacks is learned, not identified']),
    ('Ensembles are part of the method',
     ['M4 Hourly: OWA @{m4.GI.OWA} for the median of 36 networks']),
    ('N-HiTS: pooling and interpolation for long horizons',
     ['fewer weights than N-BEATS', 'on ETTm2 more accurate only at $H = 96$']),
    ('TiDE: a dense encoder--decoder with covariates',
     ['a linear residual and RevIN as its base'])))

import re as _re                                                   # noqa: E402
_src = '\n'.join(D.FR)
USED = {k for k in cc.R if _re.search(r'\\ref' + k + r'(?![A-Za-z])', _src)}
for _k, _v in list(V.items()):                                      # p-values below 0.0005
    if _v == '⁅0.000⁆' and _k.endswith('.p'):
        V.raw(_k, '$<$0.001')
D.references(bib(USED), per=13)
D.write(V)
