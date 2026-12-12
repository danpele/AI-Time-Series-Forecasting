r"""
build_chapter10.py -- Chapter 10 of AITS (lecture): time series foundation models I, pretraining, tokenisation and
zero-shot forecasting
==================================================================================================================
Every number @{key} comes from Quantlets/Ch_10/ch10_numbers.json (generate_all_charts.py) and the Chapter 9 numbers;
none is typed by hand, except the facts of the cited papers and model cards (published settings and sizes), stated on
the slide with the table or section.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter10_foundation_models_pretraining_zero_shot.tex
Run:
  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_10/ch10_fm.py all      (zero-shot forecasts, cached per task)
  python3 Quantlets/Ch_10/generate_all_charts.py
  python3 latex/build_chapter10.py && python3 latex/aits_build.py compile 10
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo, TOKEN    # noqa: E402
import ch10_common as cc                                          # noqa: E402
from ch10_common import bib, load, date                           # noqa: E402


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
    'shannon': ('ch10_shannon.jpg', C + 'Claude_Shannon_1958_MIT_portrait_cropped.jpg',
                'Photo: MIT Photo Service (1958); public domain; Wikimedia Commons'),
    'datacentre': ('ch10_datacentre.jpg', C + 'BalticServers_data_center.jpg',
                   'Photo: BalticServers.com (2013); CC BY-SA 3.0; Wikimedia Commons'),
    'amazon': ('ch10_amazon.jpg', C + 'Amazon_Spheres_from_6th_Avenue,_April_2020.jpg',
               'Photo: SounderBruce (2020); CC BY-SA 4.0; Wikimedia Commons'),
    'google': ('ch9_google.jpg', C + 'Google\\%C2\\%B4s_Gradient_Canopy,_Mountain_View,_California_04.jpg',
               'Photo: GualdimG (2025); CC BY-SA 4.0; Wikimedia Commons'),
    'salesforce': ('ch10_salesforce.jpg', C + 'View_of_Salesforce_Tower_(San_Francisco)_July_2022.jpg',
                   'Photo: Beno\\^it Prieur (2022); CC0; Wikimedia Commons'),
    'montreal': ('ch10_mila.jpg', C + 'Universit\\%C3\\%A9_de_Montr\\%C3\\%A9al,_Pavillon_Roger-Gaudry.JPG',
                 'Photo: Laurent B\\\'elanger (2015); CC BY-SA 4.0; Wikimedia Commons'),
}


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.58', wr='0.38', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


D = Deck(10, 'lecture', refs=cc.refs())
TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# NUMBERS
# =============================================================================
N = load()
V = Values()
P = V.put
SER = ['ro_load', 'de_price', 'ett_ot', 'uci_elec', 'jena_temp', 'm5_foods', 'indpro']
STATS = ['snaive', 'ets', 'theta', 'arima', 'comb']
FMS = ['bolt_base', 'timesfm25', 'moirai2']
BOLTS = ['bolt_tiny', 'bolt_mini', 'bolt_small', 'bolt_base']
NM = {'snaive': 'seasonal naive', 'ets': 'AutoETS', 'theta': 'AutoTheta', 'arima': 'AutoARIMA',
      'comb': 'the combination', 'bolt_base': 'Chronos-Bolt base', 'timesfm25': 'TimesFM 2.5',
      'moirai2': 'Moirai 2.0', 'bolt_tiny': 'Chronos-Bolt tiny', 'bolt_mini': 'Chronos-Bolt mini',
      'bolt_small': 'Chronos-Bolt small'}
SHORT = {'ro_load': 'Romanian load', 'de_price': 'German price', 'ett_ot': 'ETTh1 OT', 'uci_elec': 'UCI electricity',
         'jena_temp': 'Jena temperature', 'm5_foods': 'M5 FOODS\\_3', 'indpro': 'INDPRO'}
H4 = (96, 192, 336, 720)
DS = ('ETTh1', 'ETTm2')


def g(*path):
    x = N
    for k in path:
        if not isinstance(x, dict) or str(k) not in x:
            return None
        x = x[str(k)]
    return x


W = N['worked']
T = W['tok']
V.raw('w.tok.x', ', '.join(f'{v:g}' for v in T['x']))
P('w.tok.s', T['s'], 1)
V.raw('w.tok.z', ', '.join(f'{v:.3f}' for v in T['z']))
V.raw('w.tok.ids', ', '.join(str(v) for v in T['ids']))
V.raw('w.tok.q', ', '.join(f'{v:.2f}' for v in T['q']))
P('w.tok.width', T['width'], 1)
for k, v in W['patch'].items():
    V.int(f'w.patch.{k}', v)
P('w.dir.mean', W['dir']['mean'], 3)
P('w.dir.p80', W['dir']['p80'], 3)
PG = W['playground']
V.raw('pg.day', date(PG['day']))
V.int('pg.ctx', PG['context_hours'])
P('pg.mae', PG['mae_chronos'], 1)
P('pg.maesn', PG['mae_snaive'], 1)
P('pg.mase', PG['mase_chronos'], 3)
P('pg.wql', PG['wql_chronos'], 4)
P('pg.cov', PG['coverage_80'], 3)
for k, r in W['models'].items():
    V.raw(f'mod.{k}.rev', r['rev'])

TK = g('tokens')
if TK:
    P('tok.s', TK['s'], 1)
    V.int('tok.n', TK['n'])
    V.int('tok.used', TK['ids_used'])
    V.int('tok.lo', TK['id_min'])
    V.int('tok.hi', TK['id_max'])
    P('tok.width', TK['width'], 5)
    P('tok.wmw', TK['width_mw'], 1)
    P('tok.maxerr', TK['maxerr'], 1)
    P('tok.meanerr', TK['meanerr'], 1)
    P('tok.zmin', TK['zmin'], 3)
    P('tok.zmax', TK['zmax'], 3)
    P('tok.xmin', TK['xmin'], 0)
    P('tok.xmax', TK['xmax'], 0)
    V.raw('tok.first', ', '.join(f'{v:.2f}' for v in TK['first']))
    V.raw('tok.fids', ', '.join(str(v) for v in TK['first_ids']))
    V.raw('tok.fq', ', '.join(f'{v:.2f}' for v in TK['first_q']))

SY = g('synth')
if SY:
    V.raw('sy.lam', ', '.join(f'{v:.2f}' for v in SY['lam']))
    for i, lab in enumerate(SY['labels']):
        V.raw(f'sy.lab{i + 1}', lab.replace('x', '$\\times$'))

SS = g('series')
if SS:
    for s, r in SS.items():
        V.int(f'ser.{s}.n', r['n'])
        V.int(f'ser.{s}.norig', r['n_orig'])
        V.raw(f'ser.{s}.a', date(r['a']))
        V.raw(f'ser.{s}.b', date(r['b']))
        V.raw(f'ser.{s}.first', date(r['first']))
        V.raw(f'ser.{s}.last', date(r['last']))
        V.int(f'ser.{s}.H', r['H'])
        V.int(f'ser.{s}.m', r['m'])
        V.int(f'ser.{s}.ctx', r['ctx_min'])
    V.int('ser.norig', sum(r['n_orig'] for r in SS.values()))

SC = g('scores')
if SC:
    for s in SER:
        for k, r in SC['R'][s].items():
            P(f'sc.{s}.{k}.mase', r['mase'], 3)
            P(f'sc.{s}.{k}.wql', r['wql'], 4 if r['wql'] < 0.1 else 3)
            P(f'sc.{s}.{k}.cov', r['cov80'], 2)
        for k in SC['rel']:
            P(f'rel.{s}.{k}.mase', SC['rel'][k][s]['mase'], 3)
            P(f'rel.{s}.{k}.wql', SC['rel'][k][s]['wql'], 3)
        dm = SC['dm'][s]
        V.raw(f'dm.{s}.best', NM[dm['best']])
        for k in FMS:
            P(f'dm.{s}.{k}.t', dm[k]['hln'], 2, sign=True)
            P(f'dm.{s}.{k}.p', dm[k]['p'], 3)
    for k, r in SC['agg'].items():
        P(f'agg.{k}.mase', r['mase'], 3)
        P(f'agg.{k}.wql', r['wql'], 3)
    for k in FMS:
        V.int(f'nsig.{k}', SC['n_sig_better'][k])
        V.int(f'nsigw.{k}', SC['n_sig_worse'][k])
        V.int(f'wins.{k}', SC['wins_mase'][k])
        r = SC['agg_clean'][k]
        V.int(f'clean.{k}.n', r['n'])
        P(f'clean.{k}.mase', r['mase'], 3)
        P(f'clean.{k}.comb', r['comb_mase'], 3)
        P(f'clean.{k}.ratio', r['mase'] / r['comb_mase'], 2)
        P(f'all.{k}.ratio', SC['agg'][k]['mase'] / SC['agg']['comb']['mase'], 2)
    V.int('wins.stats', sum(SC['wins_mase'][k] for k in STATS))
    FN = SC['fan']
    V.raw('fan.day', FN['day'])
    for k in FMS + ['ets']:
        P(f'fan.{k}.mae', FN[k]['mae'], 0)
    for k in FMS:
        P(f'fan.{k}.cov', FN[k]['cov'], 2)
    P('gain.tfm', 100 * (1 - SC['agg']['timesfm25']['mase'] / SC['agg']['comb']['mase']), 0)
    P('gain.moi', 100 * (1 - SC['agg']['moirai2']['mase'] / SC['agg']['comb']['mase']), 0)
    P('gain.bolt', 100 * (1 - SC['agg']['bolt_base']['mase'] / SC['agg']['comb']['mase']), 0)
    ss = SC['stat_secs']
    P('secs.arima', sum(r['arima'] for r in ss.values()) / 60, 1)

CX = g('context')
if CX:
    for k in FMS:
        for Lc, v in CX['gm'][k].items():
            P(f'ctx.{k}.{Lc}', v, 3)
        for Lc, v in CX['ro'][k].items():
            P(f'ctxro.{k}.{Lc}', v, 3)
        V.int(f'ctx.best.{k}', CX['best_L'][k])

ET = g('ett')
if ET:
    for key, v in ET['fm'].items():
        for h, r in v.items():
            P(f'ett.{key}.{h}', r['mse'], 3)
            P(f'etta.{key}.{h}', r['mae'], 3)
    for key, v in ET['ref'].items():
        for h, x in v.items():
            P(f'c.{key}.{h}', x, 3)
    for key, x in ET['olsn_sub'].items():
        P(f'olsnsub.{key}', x, 3)
    for key, x in ET['olsn_full'].items():
        P(f'olsnfull.{key}', x, 3)
    for key, r in ET['dm'].items():
        P(f'edm.{key}.t', r['hln'], 2, sign=True)
        P(f'edm.{key}.p', r['p'], 3)
    for key, n in ET['n_win'].items():
        V.int(f'nwin.{key}', n)
    for d in DS:
        V.int(f'estride.{d}', ET['stride'][d])
        for sz, (mse, mae) in ET['pub_moirai'][d].items():
            P(f'pubm.{d}.{sz}', mse, 3)
    edm = ET['dm']
    for d in DS:
        V.int(f'edm.nworse.{d}', sum(1 for k, r in edm.items() if d in k and r['p'] < 0.05 and r['dbar'] > 0))
        V.int(f'edm.n.{d}', sum(1 for k in edm if d in k))
    V.int('edm.nworse', sum(1 for r in edm.values() if r['p'] < 0.05 and r['dbar'] > 0))
    V.int('edm.nbetter', sum(1 for r in edm.values() if r['p'] < 0.05 and r['dbar'] < 0))
    V.int('edm.n', len(edm))

B2 = g('bench2')
if B2:
    V.int('b2.n', B2['n_data'])
    V.int('b2.series', sum(B2['n_series'].values()))
    A = B2['agg']
    for k in ('bolt_small', 'bolt_base', 't5_small'):
        for m in ('wql', 'mase'):
            P(f'b2.ours.{k}.{m}', A[f'ours_{k}_{m}'], 3)
            P(f'b2.pub.{k}.{m}', A[f'pub_{k}_{m}'], 3)
    for m in ('wql', 'mase'):
        P(f'b2.paper.t5_small.{m}', A[f'paper_t5_small_{m}'], 3)
    for k, r in B2['maxreldiff'].items():
        for m, v in r.items():
            P(f'b2.diff.{k}.{m}', 100 * v, 1)
    for k in ('bolt_small', 'bolt_base'):
        P(f'b2.hosp.{k}.ours', B2['ours'][f'{k}_monash_hospital']['mase'], 3)
        P(f'b2.hosp.{k}.pub', B2['pub'][f'{k}_monash_hospital']['mase'], 3)
        P(f'b2.diffx.{k}.mase', 100 * max(abs(B2['ours'][f'{k}_{n}']['mase'] / B2['pub'][f'{k}_{n}']['mase'] - 1)
                                          for n in B2['n_series'] if n != 'monash_hospital'), 1)
    for n in ('monash_tourism_monthly', 'nn5', 'monash_fred_md'):
        for k in ('bolt_small', 't5_small'):
            P(f'b2.{n}.{k}.ours', B2['ours'][f'{k}_{n}']['wql'], 3)
            P(f'b2.{n}.{k}.pub', B2['pub'][f'{k}_{n}']['wql'], 3)
        P(f'b2.{n}.paper', B2['pub'][f'paper_{n}']['wql'], 3)

# =============================================================================
# OPENING
# =============================================================================
F("Today's question", L(
    ('\\textbf{Question}: can a pretrained model forecast?',
     ['a single network, trained once on many series, applied to a new one',
      'no parameter is estimated on the series to forecast']),
    ('Answer of this chapter',
     ['on seven real series, three such models beat the statistical benchmarks',
      'the lead remains on the series the models did not see in pretraining',
      'on ETT, the zero-shot models stay behind the best trained models']),
    ('Every number comes from a replication',
     ['Chronos Benchmark II of \\refAnsari, recomputed',
      'the rolling-origin protocol of Chapters 1 and 2'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.75cm, minimum height=0.86cm}]
\node[box] (a) {\textbf{1. Language}\\models};
\node[box, right=of a] (b) {\textbf{2. Corpora}\\synthetic data};
\node[box, right=of b] (c) {\textbf{3. Chronos}\\tokens};
\node[box, right=of c] (d) {\textbf{4. TimesFM}\\patches};
\node[box, right=of d] (e) {\textbf{5. Moirai}\\any-variate};
\node[box, below=0.38cm of a] (f) {\textbf{6. Other}\\models};
\node[box, right=of f] (g) {\textbf{7. Zero-shot}\\protocol};
\node[box, right=of g, fill=IDAred!10, draw=IDAred] (h) {\textbf{8. Case}\\seven series};
\node[box, right=of h, fill=IDAred!10, draw=IDAred] (i) {\textbf{9. Case}\\ETT};
\node[box, right=of i] (j) {\textbf{10. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, f/g, g/h, h/i, i/j} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\draw[-{Latex}, thick, MainBlue] (e.south) |- ++(0,-0.19) -| (f.north);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('Three architectures in detail',
     ['\\refAnsari: Chronos', '\\refDas: TimesFM', '\\refWoo: Moirai']),
    ('Four more in summary',
     ['Lag-Llama, TimeGPT, MOMENT, Tiny Time Mixers']),
    ('Two case studies',
     ['seven series against Chapter 2', 'ETT against Chapters 7 to 9'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Attention and Transformers (Chapter 8)',
     ['scaled dot-product attention, multi-head attention, positional encodings',
      'patching of PatchTST: a window cut into patches, each patch one token']),
    ('Statistical benchmarks (Chapter 2)',
     ['exponential smoothing (ETS), the Theta method, ARIMA, their combination',
      'the M4 lesson: simple combinations are hard to beat']),
    ('Probabilistic forecasts (Chapter 4)',
     ['quantile forecasts, the pinball loss, the continuous ranked probability score (CRPS)'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('The rolling-origin protocol (Chapter 1)',
     ['origins fixed in advance, the forecast uses data up to the origin only',
      'mean absolute scaled error (MASE), Diebold--Mariano (DM) tests']),
    ('The ETT benchmark (Chapters 7 to 9)',
     ['12/4/4 months of training, validation and test',
      'mean squared error (MSE) on standardised data, every test window']),
    ('Leakage (Chapter 1)',
     ['any information from the test period in fitting, scaling or selection'])), 'small')

F('Learning outcomes', L(
    ('Explain pretraining and zero-shot forecasting',
     ['the language-model objective and what transfers to time series']),
    ('Derive three tokenisations',
     ['scaling and quantisation (Chronos), patches (TimesFM), flattened variates (Moirai)']),
    ('Describe pretraining corpora',
     ['real collections, TSMixup and KernelSynth']),
    ('Run a leakage-free zero-shot comparison',
     ['fixed origins, statistical baselines, scaled and quantile scores, DM tests']),
    ('Audit a zero-shot claim',
     ['the pretraining overlap of every model with every test series'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.9cm}' + TB + 'p{3.9cm}' + TB + 'p{2.7cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['Romanian load (hourly) and German-Luxembourg day-ahead price (hourly) & ENTSO-E transparency data through Energy-Charts & seven-series case',
     'ETTh1 and ETTm2 & \\refZhou & both cases',
     'UCI electricity (client MT\\_002, hourly) & \\refTrindade & seven-series case',
     'Jena air temperature (hourly means of 10-minute records) & \\refMPI & seven-series case',
     'M5: Walmart store CA\\_1, FOODS\\_3 unit sales (daily) & the M5 competition data & seven-series case',
     'US industrial production, INDPRO (monthly) & FRED-MD, vintage 2026-10 & seven-series case',
     'Chronos Benchmark II: @{b2.n} data sets, @{b2.series} series & \\refAnsari, Hugging Face & replication'],
    size='scriptsize') + L(
    ('Every model is used with its published weights',
     ['the official Hugging Face repositories of the authors, revisions fixed'])), 'small')

chart('Zero-shot models against the statistical benchmarks', 'aits_ch10_opening', 'AITS_ch10_zeroshot', [
    ('Scores relative to the seasonal naive forecast',
     ['geometric mean over seven series, @{ser.norig} rolling origins in total',
      'MASE: median forecast, WQL: nine quantiles (both defined in Section 7)'])],
    h='0.58\\textheight')

interp('the opening comparison', [
    ('The three pretrained models lead',
     ['relative MASE: TimesFM 2.5 @{agg.timesfm25.mase}, Moirai 2.0 @{agg.moirai2.mase}, Chronos-Bolt base @{agg.bolt_base.mase}',
      'best statistical benchmark: the combination, @{agg.comb.mase}']),
    ('The lead is larger on the quantiles',
     ['relative WQL: TimesFM 2.5 @{agg.timesfm25.wql}, combination @{agg.comb.wql}']),
    ('Questions behind this picture',
     ['did the models see these series in pretraining?',
      'is the gain the same on every series, and is it separated from noise?'])])

# =============================================================================
# 1. FROM LANGUAGE MODELS TO TIME SERIES
# =============================================================================
D.section('Language models and time series')

pframe('Discrete symbols and their probabilities', [
    ('A message is a sequence of symbols',
     ['\\refShannon modelled text as a stochastic process over a finite alphabet',
      'the probability of the next symbol given the previous ones']),
    ('Language models estimate the same quantity',
     ['symbols are tokens: words or pieces of words',
      'a neural network outputs a distribution over the vocabulary']),
    ('The question for time series',
     ['real values instead of a finite alphabet',
      'Chronos maps values to a finite alphabet (Section 3)'])],
    'shannon', 'Claude E. Shannon at MIT, 1958', h='0.5\\textheight')

F('The autoregressive language-model objective', L(
    ('Factorisation of a sequence of tokens',
     [Eq('p_\\theta(z_1, \\dots, z_T) = \\prod_{t=1}^{T} p_\\theta\\left(z_t \\mid z_1, \\dots, z_{t-1}\\right)'),
      '$z_t \\in \\{1, \\dots, V\\}$: token at position $t$, $V$: size of the vocabulary',
      '$\\theta$: the weights of the network']),
    ('Training: cross-entropy over the corpus',
     [Eq('\\ell(\\theta) = - \\sum_{t=1}^{T} \\log p_\\theta\\left(z_t \\mid z_{<t}\\right)'),
      'minimised over billions of tokens by stochastic gradient descent']),
    ('Forecasting is generation',
     ['draw $z_{T+1}$ from $p_\\theta(\\cdot \\mid z_{\\le T})$, append it, repeat'])), 'small')

F('Attention as the sequence model', L(
    ('Scaled dot-product attention, \\refVaswani',
     [Eq('\\mathrm{Attn}(Q, K, V) = \\mathrm{softmax}\\left(\\frac{Q K^\\top}{\\sqrt{d_k}} + M\\right) V'),
      '$Q, K, V$: queries, keys and values, linear maps of the token embeddings',
      '$d_k$: dimension of a key', '$M$: mask, $-\\infty$ above the diagonal for a causal decoder']),
    ('Decoder-only and encoder-decoder',
     ['decoder-only (GPT, \\refBrown): one causal stack, next-token prediction',
      'encoder-decoder (T5, \\refRaffel): the encoder reads, the decoder writes'])), 'small')

F('Pretraining, fine-tuning and zero-shot use', L(
    ('Pretraining',
     ['the weights $\\theta^\\ast$ are estimated once, on a corpus $\\mathcal{D}_{\\mathrm{pre}}$']),
    ('Fine-tuning',
     ['$\\theta^\\ast$ is the starting point of further training on the target data']),
    ('Zero-shot forecasting',
     [Eq('\\hat q_\\tau\\left(y_{T+h}\\right) = f_{\\theta^\\ast}\\left(y_{T-L+1}, \\dots, y_T;\\, h, \\tau\\right)'),
      '$\\hat q_\\tau$: forecast of the $\\tau$-quantile of $y_{T+h}$, $L$: context length',
      'no parameter is updated: the context is the only input from the target']),
    ('In-context learning',
     ['\\refBrown: a large model adapts to a task from examples in its input'])), 'small')

F('What changes for time series', L(
    ('No vocabulary',
     ['real values on any scale: load in MW, prices in EUR/MWh, an index']),
    ('Many frequencies',
     ['minutes to years, seasonal periods 24, 168, 7, 12']),
    ('Variable dimension',
     ['one series or many, with or without covariates']),
    ('Smaller public corpora',
     ['text: trillions of tokens, time series: tens to hundreds of billions of values']),
    ('Three answers in this chapter',
     ['scale and quantise (Chronos)', 'scale and patch (TimesFM, Chronos-Bolt)',
      'flatten the variates (Moirai)'])), 'small')

F('Scaling laws of language models', L(
    ('Test loss as a power law in the model size',
     [Eq('\\mathcal{L}(N) = \\left(\\frac{N_c}{N}\\right)^{\\alpha_N}'),
      '$N$: number of non-embedding parameters, $N_c$ and $\\alpha_N$: fitted constants',
      '\\refKaplan, equation (1.1): $\\alpha_N \\approx 0.076$ for text']),
    ('Reading the exponent',
     ['doubling $N$ multiplies the loss by $2^{-\\alpha_N} \\approx 0.95$',
      'a straight line on log--log axes, over several orders of magnitude']),
    ('The question for forecasting',
     ['does a larger pretrained forecaster forecast better?',
      'the four Chronos-Bolt sizes on our seven series answer it'])), 'small')

chart('Model size and accuracy on the seven series', 'aits_ch10_sizes', 'AITS_ch10_zeroshot', [
    ('Chronos-Bolt tiny, mini, small and base',
     ['9, 21, 48 and 205 million parameters (\\refAmazon)',
      'geometric means of the relative scores over the seven series'])],
    h='0.55\\textheight')

interp('the four model sizes', [
    ('Accuracy improves with size, then flattens',
     ['relative WQL: tiny @{agg.bolt_tiny.wql}, mini @{agg.bolt_mini.wql}, small @{agg.bolt_small.wql}, base @{agg.bolt_base.wql}',
      'relative MASE: small @{agg.bolt_small.mase}, base @{agg.bolt_base.mase}']),
    ('Architecture matters more than size here',
     ['Moirai 2.0 small (11 million): relative WQL @{agg.moirai2.wql}',
      'TimesFM 2.5 (200 million): @{agg.timesfm25.wql}']),
    ('No power law on seven series',
     ['seven series cannot estimate an exponent', 'the benchmark of Section 3 has more series'])])

pframe('Pretraining compute', [
    ('Pretraining happens once, at scale',
     ['accelerators in data centres, days to weeks per model',
      'the cost is paid by the developer, not by the forecaster']),
    ('Inference is cheap',
     ['a laptop forecasts thousands of series in minutes',
      'the seven-series case below runs zero-shot on a laptop processor']),
    ('The statistical benchmarks are not free either',
     ['AutoARIMA: @{secs.arima} minutes of model search on the same origins'])],
    'datacentre', 'Server racks in a data centre', h='0.42\\textheight')

qa([('A model trained on Wikipedia page views',
     ['forecasts the Romanian load without any training on it.',
      'Which assumption makes this possible?'])],
   [('Shared structure across series',
     ['seasonality, trends, level shifts and noise look alike after scaling',
      'the model learns a prior over such patterns from the corpus']),
    ('What it cannot know',
     ['the calendar of Romanian holidays, the weather, the market rules',
      'information outside the context window is unavailable to it'])])

recap('language models and time series', [
    ('Next-token prediction with a Transformer', []),
    ('Pretraining once, zero-shot use without updates', []),
    ('Time series need a tokenisation of real values', []),
    ('Next: the data these models are trained on', [])])

# =============================================================================
# 2. PRETRAINING CORPORA AND SYNTHETIC DATA
# =============================================================================
D.section('Pretraining corpora and synthetic data')

F('Pretraining corpora of the models', table(
    TB + 'p{2.6cm}' + TB + 'p{4.5cm}' + TB + 'p{4.2cm}',
    '\\textbf{Model} & \\textbf{Corpus} & \\textbf{Size}',
    ['Chronos & 28 public data sets, TSMixup, KernelSynth (Table 3) & about 84 billion observations',
     'TimesFM & Google Trends, Wikipedia page views, synthetic, M4, electricity, traffic, weather (Table 1) & of order 100 billion time points',
     'Moirai & LOTSA, nine domains (Tables 2--3) & 27.6 billion observations',
     'Moirai 2.0 & GIFT-Eval pretraining and train splits, mixup, KernelSynth, internal telemetry (Section 4) & about 295 billion observations',
     'Lag-Llama & 27 data sets, part held out (Section 5.1) & 352 million windows',
     'MOMENT & the Time Series Pile (Appendix E) & 1.23 billion time stamps',
     'TimeGPT & public series, not itemised & over 100 billion data points'],
    size='scriptsize') + L(
    ('Sources: the papers of the models',
     ['\\refAnsari, \\refDas, \\refWoo, \\refLiuM', '\\refRasul, \\refGoswami, \\refGarza'])), 'small')

F('Synthetic data: TSMixup', L(
    ('Convex combinations of scaled series',
     ['\\refAnsari, Algorithm 1', Eq('\\tilde{\\mathbf{x}}_{1:l} = \\sum_{i=1}^{k} \\lambda_i\\, \\frac{\\mathbf{x}^{(i)}_{1:l}}{s^{(i)}}, \\qquad \\boldsymbol\\lambda \\sim \\mathrm{Dir}(\\alpha), \\qquad k \\sim \\mathcal{U}\\{1, \\dots, K\\}'),
      '$\\mathbf{x}^{(i)}$: a window of length $l$ from a training series',
      '$s^{(i)}$: its mean absolute value (mean scaling)',
      '$\\lambda_i \\ge 0$, $\\sum_i \\lambda_i = 1$: Dirichlet weights']),
    ('Published settings',
     ['$K = 3$, $\\alpha = 1.5$, $l \\sim \\mathcal{U}\\{128, \\dots, 2048\\}$',
      '10 million mixtures from the 28 training data sets']),
    ('Origin', ['mixup of images, \\refZhang'])), 'small')

chart('A TSMixup series from three course series', 'aits_ch10_tsmixup', 'AITS_ch10_tokens', [
    ('Windows of 512 hours, mean-scaled',
     ['Romanian load, Jena temperature, German price',
      'Dirichlet weights with $\\alpha = 1.5$: @{sy.lam}'])],
    h='0.52\\textheight')

interp('the TSMixup series', [
    ('The largest weight sets the shape',
     ['a component with a small weight is nearly invisible',
      'with $\\alpha = 1.5$, a weight above 0.8 is rare: probability @{w.dir.p80}']),
    ('New series, familiar patterns',
     ['the daily cycles of the heavier components remain visible',
      'the scale is removed before mixing, so no series dominates by its units']),
    ('Purpose',
     ['more diverse training contexts from the same real data'])])

F('Synthetic data: KernelSynth', L(
    ('Gaussian-process draws from random kernels',
     ['\\refAnsari, Algorithm 2', Eq('\\kappa = \\kappa_1 \\star \\kappa_2 \\star \\dots \\star \\kappa_j, \\qquad \\star \\in \\{+, \\times\\}, \\qquad \\mathbf{x} \\sim \\mathcal{GP}(0, \\kappa)'),
      '$j \\sim \\mathcal{U}\\{1, \\dots, J\\}$ kernels drawn from a bank, $J = 5$',
      'each $\\star$ drawn at random: sums add patterns, products modulate them']),
    ('Published settings',
     ['one million series of length 1024', 'mixed with TSMixup in the ratio 1:9'])), 'small')

F('The kernel bank of KernelSynth', L(
    ('Six families, \\refAnsari (Table 2)',
     [Eq('\\kappa_{\\mathrm{RBF}}(t, t\') = \\exp\\left(-\\frac{(t - t\')^2}{2\\ell^2}\\right), \\qquad \\kappa_{\\mathrm{Per}}(t, t\') = \\exp\\left(-\\frac{2 \\sin^2(\\pi |t - t\'| / p)}{\\ell^2}\\right)'),
      Eq('\\kappa_{\\mathrm{RQ}}(t, t\') = \\left(1 + \\frac{(t - t\')^2}{2 a \\ell^2}\\right)^{-a}, \\qquad \\kappa_{\\mathrm{Lin}}(t, t\') = \\sigma^2 (t - c)(t\' - c)'),
      'constant and white-noise kernels complete the bank',
      '$\\ell$: length scale, $p$: period, $a$: mixture parameter, $c$: offset']),
    ('Roles',
     ['RBF and RQ: smooth local variation', 'periodic: seasonality with period $p$',
      'linear: trend', 'white noise: observation noise'])), 'small')

chart('Four KernelSynth series', 'aits_ch10_kernelsynth', 'AITS_ch10_tokens', [
    ('Our implementation of Algorithm 2',
     ['1024 steps, $J = 5$', 'a bank with the six kernel families of Table 2, fewer parameter values'])],
    h='0.56\\textheight')

interp('the KernelSynth series', [
    ('Kernel compositions of the four series',
     ['1: @{sy.lab1}', '2: @{sy.lab2}', '3: @{sy.lab3}', '4: @{sy.lab4}']),
    ('Products modulate, sums superpose',
     ['a linear kernel times a smooth one gives a variance that grows in time',
      'a periodic plus a linear kernel gives a seasonal series with a trend']),
    ('What synthetic data cannot provide',
     ['calendar effects, holidays, market rules, structural breaks'])])

F('Pretraining data and test data can overlap', L(
    ('The zero-shot claim needs disjoint data',
     [Eq('\\mathcal{D}_{\\mathrm{pre}} \\cap \\mathcal{D}_{\\mathrm{test}} = \\emptyset'),
      'otherwise the forecast may recall the test values instead of predicting them']),
    ('Three degrees of overlap',
     ['the same data set, same period: the test values were seen',
      'the same data set, earlier period: the series was seen, not its test values',
      'a related source: the domain was seen']),
    ('What the authors report',
     ['Chronos: Benchmark I (in training) and Benchmark II (not in training)',
      'fev-bench and GIFT-Eval: a declared overlap flag for each model and task'])), 'small')

F('Declared overlap with the seven series', table(
    'lccc', '\\textbf{Series} & \\textbf{Chronos-Bolt} & \\textbf{TimesFM 2.5} & \\textbf{Moirai 2.0}',
    [f'{SHORT[s]} & {a} & {b} & {c}' for s, (a, b, c) in N['scores']['leak'].items()] if SC else [],
    size='scriptsize') + L(
    ('Yes: in the corpus, declared by the authors',
     ['Chronos: \\refAnsari, Table 3 (UCI electricity in Benchmark I)',
      'TimesFM 2.5, Moirai 2.0: tasks flagged as trained on in the fev-bench files',
      'Moirai 2.0 also trains on the GIFT-Eval train splits: ETT, electricity, Jena']),
    ('No: not declared', ['absence of a flag is not proof of absence'])), 'footnotesize')

recap('pretraining corpora', [
    ('Tens to hundreds of billions of real values', []),
    ('TSMixup and KernelSynth add diversity', []),
    ('The corpus decides which tests are zero-shot', []),
    ('Next: how Chronos turns values into tokens', [])])

# =============================================================================
# 3. CHRONOS
# =============================================================================
D.section('Chronos: scaling and quantisation tokens')

F('Mean scaling of the context', L(
    ('The scale of a context of length $C$',
     ['\\refAnsari, Section 3.1', Eq('s = \\frac{1}{C} \\sum_{i=1}^{C} |x_i|, \\qquad \\tilde x_i = \\frac{x_i}{s}'),
      '$x_1, \\dots, x_C$: the context, $s$: its mean absolute value',
      'computed from the context only: no information after the origin']),
    ('Why the mean and not a standardisation',
     ['zero stays zero: counts and intermittent demand keep their meaning',
      'the shape is kept, the units are removed']),
    ('Forecasts are rescaled at the end',
     [Eq('\\hat x_{C+h} = s\\, \\hat{\\tilde x}_{C+h}')])), 'small')

F('Quantisation into tokens', L(
    ('Uniform bins on $[-15, 15]$',
     [Eq('q(\\tilde x) = j \\quad \\text{if} \\quad b_{j-1} \\le \\tilde x < b_j, \\qquad j = 1, \\dots, B'),
      '$c_1 < \\dots < c_B$: equally spaced centres, $b_j = (c_j + c_{j+1}) / 2$: edges',
      '$B = 4094$ bins plus two special tokens (padding, end of sequence)']),
    ('Dequantisation',
     [Eq('d(j) = c_j, \\qquad \\hat x = s\\, c_j')]),
    ('Bin width in scaled units',
     ['$30 / 4093 = $ @{tok.width}: the precision of a single token'])), 'small')

F('Worked example: four values into tokens', L(
    ('Values @{w.tok.x}, eleven bins on $[-2, 2]$',
     ['a small vocabulary for the example, the same formulas as Chronos']),
    ('Step 1: scale',
     ['$s = $ @{w.tok.s}, scaled values @{w.tok.z}']),
    ('Step 2: tokens',
     ['bin width @{w.tok.width}, centres $-2, -1.6, \\dots, 2$',
      'token ids (from 0): @{w.tok.ids}']),
    ('Step 3: dequantise',
     ['$s\\, c_j$: @{w.tok.q}',
      'the error is at most half a bin times $s$'])), 'small')

chart('Chronos tokens of the Romanian load', 'aits_ch10_tokens', 'AITS_ch10_tokens', [
    ('Four weeks of load before 12 November 2026',
     ['left: the scaled context, right: the token ids of the first three days',
      '$B = 4094$ bins on $[-15, 15]$'])],
    h='0.52\\textheight')

interp('the tokens of the load', [
    ('A narrow part of the vocabulary is used',
     ['scale $s = $ @{tok.s} MW, scaled values from @{tok.zmin} to @{tok.zmax}',
      '@{tok.used} distinct tokens, ids @{tok.lo} to @{tok.hi} of 4094']),
    ('Quantisation error',
     ['one bin is @{tok.wmw} MW wide at this scale',
      'mean absolute error @{tok.meanerr} MW, maximum @{tok.maxerr} MW']),
    ('First four hours',
     ['load @{tok.first} MW', 'tokens @{tok.fids}', 'dequantised @{tok.fq} MW'])])

F('Training and forecasting with tokens', L(
    ('Cross-entropy over the bins',
     [Eq('\\ell(\\theta) = -\\sum_{h=1}^{H+1} \\sum_{j=1}^{B} \\mathbf{1}\\left(z_{C+h} = j\\right) \\log p_\\theta\\left(z_{C+h} = j \\mid z_{1:C+h-1}\\right)'),
      '$z_{1:C}$: tokens of the context, $z_{C+1:C+H}$: tokens of the target, then EOS',
      'a classification loss: no assumption about the shape of the distribution']),
    ('Architecture',
     ['T5 encoder-decoder (\\refRaffel), the vocabulary replaced by the bins',
      'sizes from 20 to 710 million parameters, context 512, horizon 64']),
    ('Probabilistic forecasts by sampling',
     ['draw tokens autoregressively, dequantise, repeat 20 times',
      'quantiles are the empirical quantiles of the sample paths'])), 'small')

F('Chronos-Bolt: patches and direct quantiles', L(
    ('Patches instead of single values, \\refAmazon',
     ['the scaled context is cut into patches of 16 values',
      'each patch is one input token of a T5 encoder']),
    ('Direct multi-step quantile output',
     [Eq('\\ell(\\theta) = \\sum_{h=1}^{64} \\sum_{\\tau} \\rho_\\tau\\left(\\tilde x_{C+h} - \\hat{\\tilde q}_{\\tau, h}\\right), \\qquad \\rho_\\tau(u) = u\\left(\\tau - \\mathbf{1}\\{u < 0\\}\\right)'),
      '$\\tau \\in \\{0.1, \\dots, 0.9\\}$: nine quantile levels, $\\rho_\\tau$: pinball loss',
      'the decoder writes all 64 steps at once, no sampling']),
    ('Published settings',
     ['context up to 2048, sizes 9, 21, 48 and 205 million parameters',
      'longer horizons: the median is appended and the model is called again'])), 'small')

F('Worked example: tokens for a long context', L(
    ('Context $L = 2048$, horizon $H = 720$',
     ['Chronos-T5: one token per value, at most 512 values read',
      'Chronos-Bolt: @{w.patch.bolt_in} patch tokens of 16 values']),
    ('Calls of the model for $H = 720$',
     ['Chronos-Bolt: $\\lceil 720 / 64 \\rceil = $ @{w.patch.bolt_out_steps} calls',
      'each call appends the 64 medians to the context']),
    ('Consequence',
     ['attention cost grows with the square of the number of tokens',
      'patches make long contexts affordable'])), 'small')

pframe('The Chronos group at Amazon', [
    ('Amazon Web Services AI labs',
     ['Chronos: \\refAnsari, Transactions on Machine Learning Research',
      'Chronos-Bolt (2024), Chronos-2 (\\refAnsariB)']),
    ('Weights and code are open',
     ['Apache 2.0 licence, Hugging Face repositories amazon/chronos-*',
      'the evaluation script and per-data-set results are public']),
    ('The same team runs fev-bench',
     ['\\refShchur: a benchmark of 100 tasks',
      'a benchmark run by a model developer: read it with that in mind'])],
    'amazon', 'The Amazon Spheres, Seattle', h='0.36\\textheight', wl='0.56', wr='0.40')

F('Chronos Benchmark II: the protocol', L(
    ('27 data sets not used in training',
     ['\\refAnsari, Table 3', 'we use the @{b2.n} data sets read directly from the public Parquet files',
      'test: the last $H$ values of every series, one origin']),
    ('Scores',
     ['WQL over nine quantiles, MASE of the median forecast',
      'MASE scale: in-sample seasonal naive with the period of the frequency']),
    ('Aggregate over data sets',
     [Eq('\\overline{R} = \\left(\\prod_{d=1}^{D} \\frac{S_d^{\\mathrm{model}}}{S_d^{\\mathrm{seasonal\\ naive}}}\\right)^{1/D}'),
      '$S_d$: WQL or MASE on data set $d$, $D$: number of data sets'])), 'small')

chart('Replication of Chronos Benchmark II', 'aits_ch10_bench2', 'AITS_ch10_bench2', [
    ('Our scores against the published ones',
     ['@{b2.n} data sets', 'Chronos-Bolt small and base, Chronos-T5 small, seasonal naive',
      'published: the result files of the Chronos repository, logarithmic axes'])],
    h='0.56\\textheight')

interp('the replication', [
    ('Chronos-Bolt WQL reproduces on every data set',
     ['largest relative difference: small @{b2.diff.bolt_small.wql}\\%, base @{b2.diff.bolt_base.wql}\\%',
      'MASE within @{b2.diffx.bolt_small.mase}\\% except the hospital data',
      'hospital MASE of Bolt small: ours @{b2.hosp.bolt_small.ours}, published @{b2.hosp.bolt_small.pub}']),
    ('Chronos-T5 is close but not equal',
     ['sampling: 20 paths, the quantiles depend on the random seed',
      'tourism monthly WQL: ours @{b2.monash_tourism_monthly.t5_small.ours}, Table 9 @{b2.monash_tourism_monthly.paper}']),
    ('Seasonal naive: MASE yes, WQL no',
     ['largest relative MASE difference @{b2.diff.snaive.mase}\\%',
      'its quantiles are built differently: WQL apart by up to @{b2.diff.snaive.wql}\\%'])])

F('Aggregated relative scores on Benchmark II', table(
    'lcccc', '& \\multicolumn{2}{c}{\\textbf{Relative WQL}} & \\multicolumn{2}{c}{\\textbf{Relative MASE}} \\\\ \\textbf{Model} & \\textbf{ours} & \\textbf{published} & \\textbf{ours} & \\textbf{published}',
    ['Chronos-T5 small & @{b2.ours.t5_small.wql} & @{b2.paper.t5_small.wql} & @{b2.ours.t5_small.mase} & @{b2.paper.t5_small.mase}',
     'Chronos-Bolt small & @{b2.ours.bolt_small.wql} & @{b2.pub.bolt_small.wql} & @{b2.ours.bolt_small.mase} & @{b2.pub.bolt_small.mase}',
     'Chronos-Bolt base & @{b2.ours.bolt_base.wql} & @{b2.pub.bolt_base.wql} & @{b2.ours.bolt_base.mase} & @{b2.pub.bolt_base.mase}'],
    size='scriptsize') + L(
    ('Geometric means over the same @{b2.n} data sets',
     ['denominators: the published seasonal naive scores',
      'Chronos-T5: Tables 9 and 10 of \\refAnsari', 'Chronos-Bolt: the result files of the repository']),
    ('Patches and direct quantiles beat sampled tokens',
     ['Chronos-Bolt small has a lower relative WQL than Chronos-T5 small']),
    ('Vendor results', ['the Chronos-Bolt rows are published by the developer, not in a paper'])), 'small')

qa([('Chronos scales by the mean absolute value',
     ['A context has mean zero, like a temperature in Celsius around zero.',
      'What goes wrong?'])],
   [('The scale is small, the scaled values are large',
     ['values far from zero fall outside $[-15, 15]$ and are clipped to the end bins',
      'a shift of the units changes the forecast: Celsius and Kelvin differ']),
    ('Patch models with instance normalisation',
     ['subtract the mean and divide by the deviation: invariant to the units'])])

recap('Chronos', [
    ('Mean scaling and 4094 uniform bins', []),
    ('Cross-entropy over bins, forecasts by sampling', []),
    ('Chronos-Bolt: patches and nine direct quantiles', []),
    ('Benchmark II reproduced from the public files', [])])

# =============================================================================
# 4. TIMESFM
# =============================================================================
D.section('TimesFM: patches and decoder-only design')

F('Input patches and output patches', L(
    ('Patches of the context',
     ['\\refDas, Section 3', Eq('\\mathbf{t}_j = \\mathrm{InputRes}\\left(\\tilde{\\mathbf{y}}_j \\odot (1 - \\tilde{\\mathbf{m}}_j)\\right) + \\mathbf{PE}_j'),
      '$\\tilde{\\mathbf{y}}_j \\in \\mathbb{R}^{p}$: the $j$-th input patch, $p = 32$',
      '$\\tilde{\\mathbf{m}}_j$: padding mask, $\\mathbf{PE}_j$: positional encoding',
      'InputRes: a residual multilayer perceptron (MLP)']),
    ('Causal Transformer and output patches',
     [Eq('\\mathbf{o}_j = \\mathrm{Transformer}\\left(\\mathbf{t}_1, \\dots, \\mathbf{t}_j\\right), \\qquad \\hat{\\mathbf{y}}_{pj+1:pj+h} = \\mathrm{OutputRes}(\\mathbf{o}_j)'),
      'output patch length $h = 128$: four input patches ahead'])), 'small')

F('Training and decoding of TimesFM', L(
    ('Loss over all patch positions',
     [Eq('\\ell(\\theta) = \\frac{1}{N} \\sum_{j=1}^{N} \\mathrm{MSE}\\left(\\hat{\\mathbf{y}}_{pj+1:pj+h}, \\mathbf{y}_{pj+1:pj+h}\\right)'),
      'every prefix of the context is a training example: decoder-only efficiency',
      'random masking of the first patch teaches every context length']),
    ('Long horizons',
     ['the output patch is appended to the input, the model is called again',
      '$H = 720$: $\\lceil 720 / 128 \\rceil = $ @{w.patch.tfm_out_steps} calls']),
    ('Published settings',
     ['200 million parameters, 20 layers, 16 heads, model dimension 1280',
      'maximum training context 512'])), 'small')

F('TimesFM 2.5', L(
    ('Changes stated by the developer, \\refGoogle',
     ['200 million parameters, down from 500 million in version 2.0',
      'context up to 16,384 values', 'no frequency indicator']),
    ('Continuous quantile head',
     ['an optional head of 30 million parameters for quantile forecasts',
      'horizons up to 1000 steps']),
    ('Pretraining data stated on the model card',
     ['GIFT-Eval pretraining split, Wikipedia page views, Google Trends',
      'synthetic and augmented series']),
    ('Licence', ['Apache 2.0: commercial use allowed'])), 'small')

pframe('The TimesFM group at Google', [
    ('Google Research',
     ['TimesFM: \\refDas, International Conference on Machine Learning 2024',
      'versions 2.0 (2024), 2.5 (2025)']),
    ('A decoder-only design',
     ['the structure of large language models', 'patches instead of word pieces']),
    ('Licences differ between versions',
     ['up to 2.5: Apache 2.0', 'later versions: restricted licences, read the model card'])],
    'google', 'Google, Mountain View, California', h='0.36\\textheight', wl='0.56', wr='0.40')

F('Encoder-decoder against decoder-only', table(
    TB + 'p{2.6cm}' + TB + 'p{4.3cm}' + TB + 'p{4.3cm}', '& \\textbf{Encoder-decoder} & \\textbf{Decoder-only}',
    ['Models & Chronos, Chronos-Bolt (T5) & TimesFM, Moirai 2.0, Lag-Llama',
     'Context & read once by the encoder & read causally, patch by patch',
     'Training signal & one target window per context & a target after every patch',
     'Long horizons & repeated calls with appended medians & repeated calls with appended patches'],
    size='scriptsize') + L(
    ('Both autoregressive beyond their horizon',
     ['Chronos-Bolt: 64 steps per call, TimesFM: 128 steps per call',
      'errors of the appended forecasts propagate'])), 'small')

recap('TimesFM', [
    ('Input patches of 32, output patches of 128', []),
    ('Causal training on every prefix', []),
    ('Version 2.5: long context, quantile head', []),
    ('Next: many variates in one sequence', [])])

# =============================================================================
# 5. MOIRAI
# =============================================================================
D.section('Moirai: any-variate attention')

F('Flattening a multivariate series', L(
    ('One sequence of patch tokens',
     ['\\refWoo, Section 3.1', '$M$ variates, each cut into patches, concatenated into one sequence',
      'token $(i, m)$: patch $i$ of variate $m$']),
    ('Multi patch-size projections',
     ['patch sizes 8, 16, 32, 64 and 128, chosen by the frequency',
      'hourly data: 32 or 64, monthly: 8, 16 or 32']),
    ('Number of tokens',
     ['three variates, $L = 512$, patches of 16: $3 \\times 32 = 96$ tokens',
      'the cost of attention grows with $(M L / p)^2$'])), 'small')

F('Any-variate attention', L(
    ('Attention score between tokens $(i, m)$ and $(j, n)$',
     [Eq('A_{ij, mn} = \\left(W^Q \\mathbf{x}_{i, m}\\right)^\\top R_{i - j} \\left(W^K \\mathbf{x}_{j, n}\\right) + u^{(1)} \\mathbf{1}\\{m = n\\} + u^{(2)} \\mathbf{1}\\{m \\ne n\\}'),
      '$R_{i-j}$: rotary position matrix of the time distance (RoPE, \\refSu)',
      '$u^{(1)}, u^{(2)}$: learned scalars, the same for every pair of variates']),
    ('Invariant to the order of the variates',
     ['the score depends only on whether two tokens belong to the same variate',
      'one model for any number of variates and covariates'])), 'small')

F('The output of Moirai', L(
    ('A mixture distribution',
     ['\\refWoo, Section 3.1.3', Eq('p\\left(y_t \\mid \\hat{\\boldsymbol\\phi}\\right) = \\sum_{c=1}^{4} w_c\\, p_c\\left(y_t \\mid \\hat{\\boldsymbol\\phi}_c\\right), \\qquad \\sum_{c} w_c = 1'),
      'components: Student $t$, negative binomial, log-normal, low-variance normal',
      '$w_c$ and $\\hat{\\boldsymbol\\phi}_c$: weights and parameters, outputs of the network']),
    ('Training',
     ['negative log-likelihood of the masked future patches',
      'masked encoder: the future patches are replaced by a learned mask token']),
    ('Published settings',
     ['small 14, base 91, large 311 million parameters, LOTSA corpus'])), 'small')

F('Moirai 2.0', L(
    ('Simpler than Moirai, \\refLiuM',
     ['decoder-only instead of a masked encoder',
      'one patch size (16) instead of five', 'nine quantiles and the pinball loss instead of a mixture']),
    ('Multi-token prediction',
     ['four future patches predicted from each position']),
    ('Size and data',
     ['small: 11.4 million parameters, the model used here',
      'about 295 billion observations, including internal Salesforce telemetry']),
    ('Licence',
     ['CC BY-NC 4.0: research use only, no commercial use'])), 'small')

pframe('The Moirai group at Salesforce', [
    ('Salesforce AI Research',
     ['Moirai: \\refWoo, International Conference on Machine Learning 2024',
      'Moirai 2.0: \\refLiuM']),
    ('The same group runs GIFT-Eval',
     ['\\refAksu: 23 data sets, a pretraining split without overlap',
      'Moirai 2.0 trains on the train splits of the GIFT-Eval data sets']),
    ('Non-commercial weights',
     ['the released checkpoint is for research only'])],
    'salesforce', 'Salesforce Tower, San Francisco', h='0.5\\textheight', wl='0.62', wr='0.34')

recap('Moirai', [
    ('Variates flattened into one token sequence', []),
    ('Attention biased by same or different variate', []),
    ('Moirai 2.0: decoder-only, quantile loss', []),
    ('Next: four more models in brief', [])])

# =============================================================================
# 6. OTHER MODELS
# =============================================================================
D.section('Lag-Llama, TimeGPT, MOMENT and Tiny Time Mixers')

pframe('Lag-Llama', [
    ('Lagged values as tokens, \\refRasul',
     ['token at $t$: $\\mathbf{k}_t = \\left(y_{t - l}\\right)_{l \\in \\mathcal{L}}$ with date features',
      '$\\mathcal{L}$: lags of the common frequencies (hours, days, weeks, years)']),
    ('A decoder-only LLaMA, \\refTouvron',
     ['Student $t$ output: $y_t \\sim t\\left(\\hat\\mu_t, \\hat\\sigma_t, \\hat\\nu_t\\right)$',
      '2.45 million parameters, 27 data sets']),
    ('ETT in pretraining',
     ['ETTh1, ETTh2 and ETTm1 seen, ETTm2 unseen (Table 3)'])],
    'montreal', 'Universit\\\'e de Montr\\\'eal, home of Mila', h='0.25\\textheight', wl='0.56', wr='0.40')

F('TimeGPT', L(
    ('A closed model, \\refGarza',
     ['Transformer encoder-decoder, trained on over 100 billion data points',
      'prediction intervals by conformal prediction']),
    ('Access through an application interface',
     ['weights not released, an API key is needed',
      'the training corpus is not itemised']),
    ('Consequence for evaluation',
     ['the pretraining overlap with a test series cannot be checked',
      'results cannot be reproduced after the model changes'])), 'small')

F('MOMENT', L(
    ('Masked reconstruction, \\refGoswami',
     [Eq('\\ell(\\theta) = \\frac{1}{|\\mathcal{M}|} \\sum_{j \\in \\mathcal{M}} \\left\\| \\mathbf{x}_j - \\hat{\\mathbf{x}}_j \\right\\|_2^2'),
      '$\\mathcal{M}$: the masked patches, 30\\% of 64 patches of 8 values',
      'a T5 encoder of 40, 125 or 385 million parameters']),
    ('A general-purpose representation',
     ['forecasting, classification, anomaly detection, imputation',
      'long-horizon forecasting needs a trained linear head']),
    ('ETT in pretraining',
     ['the Time Series Pile contains the training splits of ETT'])), 'small')

F('Tiny Time Mixers', L(
    ('A small pretrained mixer, \\refEkambaram',
     ['the TSMixer backbone of Chapter 9, adaptive patching',
      'from 1 million parameters: runs on a processor in milliseconds']),
    ('Resolution prefix tuning',
     ['a learned token encodes the frequency of the series']),
    ('Pretraining',
     ['about one billion samples from the Monash and LibCity collections',
      'Weather, Electricity and Traffic removed for evaluation (Section 4.1)']),
    ('Licence', ['Apache 2.0 for the released weights'])), 'small')

F('The models side by side', table(
    'llllll', '\\textbf{Model} & \\textbf{Tokens} & \\textbf{Design} & \\textbf{Output} & \\textbf{Size (M)} & \\textbf{Licence}',
    ['Chronos & bins & enc.-dec. & categorical & 20--710 & Apache 2.0',
     'Chronos-Bolt & patches 16 & enc.-dec. & 9 quantiles & 9--205 & Apache 2.0',
     'TimesFM 2.5 & patches 32 & decoder & quantiles & 200 & Apache 2.0',
     'Moirai & patches 8--128 & encoder & mixture & 14--311 & CC BY-NC 4.0',
     'Moirai 2.0 & patches 16 & decoder & 9 quantiles & 11.4 & CC BY-NC 4.0',
     'Lag-Llama & lags & decoder & Student $t$ & 2.4 & Apache 2.0',
     'MOMENT & patches 8 & encoder & reconstruction & 40--385 & MIT',
     'TTM & patches & mixer & point & 1--5 & Apache 2.0',
     'TimeGPT & not published & enc.-dec. & intervals & not published & closed'],
    size='scriptsize') + L(
    ('Licences: the Hugging Face page of each model',
     ['non-commercial weights cannot be used in a commercial forecasting system'])), 'small')

recap('the other models', [
    ('Lag-Llama: lags as tokens, Student $t$ output', []),
    ('TimeGPT: closed weights, unverifiable corpus', []),
    ('MOMENT: masked reconstruction, ETT seen', []),
    ('TTM: one million parameters', [])])

# =============================================================================
# 7. THE ZERO-SHOT PROTOCOL
# =============================================================================
D.section('The zero-shot protocol')

F('Requirements of a zero-shot evaluation', L(
    ('Fixed weights',
     ['the published checkpoint, its revision recorded, no update on the target']),
    ('Origins fixed in advance',
     ['the context ends at the origin', 'the same origins for every model and baseline']),
    ('No overlap with the pretraining corpus',
     ['checked against what the authors declare, series by series']),
    ('One series per call',
     ['batched calls can share information across series (cross-learning, Chapter 1)']),
    ('Strong statistical baselines',
     ['the benchmarks of Chapter 2, fitted at every origin on past data only'])), 'small')

F('Scaled and quantile scores', L(
    ('MASE of the median forecast, \\refHKoehler',
     [Eq('\\mathrm{MASE}_o = \\frac{\\frac{1}{H} \\sum_{h=1}^{H} \\left| y_{T_o + h} - \\hat q_{0.5, h} \\right|}{\\frac{1}{C - m} \\sum_{t=m+1}^{C} \\left| y_t - y_{t - m} \\right|}'),
      '$o$: origin, $T_o$: its last observed time, $C$: context length (at most 2048)',
      '$m$: seasonal period of the series']),
    ('Weighted quantile loss (WQL), \\refAnsari',
     [Eq('\\mathrm{WQL} = \\frac{1}{9} \\sum_{\\tau} \\frac{2 \\sum_{o, h} \\rho_\\tau\\left(y_{T_o + h} - \\hat q_{\\tau, h}\\right)}{\\sum_{o, h} |y_{T_o + h}|}'),
      'a quantile approximation of the CRPS scaled by the level (\\refGneiting)'])), 'small')

F('Statistical benchmarks of Chapter 2', L(
    ('Fitted at every origin on the last values only',
     ['hourly: 672 values (28 days), daily: 728, monthly: 360']),
    ('AutoETS, \\refHyndmanETS',
     ['error, trend and season chosen by the corrected Akaike criterion']),
    ('AutoARIMA, \\refHKhand', ['stepwise search, seasonal differencing by a test']),
    ('AutoTheta, \\refFiorucci', ['optimised Theta method, after \\refAssim']),
    ('Combination',
     [Eq('\\hat q^{\\mathrm{comb}}_{\\tau} = \\tfrac{1}{3}\\left(\\hat q^{\\mathrm{ETS}}_{\\tau} + \\hat q^{\\mathrm{ARIMA}}_{\\tau} + \\hat q^{\\mathrm{Theta}}_{\\tau}\\right)'),
      'the average of the three quantile forecasts, as in M4 (\\refMakridakis)'])), 'small')

F('Comparing forecasters across series', L(
    ('Relative score of model $k$ on series $s$',
     [Eq('r_{k, s} = \\frac{S_{k, s}}{S_{\\mathrm{snaive}, s}}, \\qquad \\overline{r}_k = \\left(\\prod_{s=1}^{7} r_{k, s}\\right)^{1/7}'),
      '$S$: MASE or WQL, the geometric mean treats gains and losses symmetrically']),
    ('DM test on each series, \\refDMar',
     ['loss of origin $o$: $d_o = \\mathrm{MASE}_o^{\\mathrm{model}} - \\mathrm{MASE}_o^{\\mathrm{best\\ benchmark}}$',
      'HAC variance with as many lags as overlapping targets, correction of \\refHLN',
      'the best benchmark is chosen on the same origins: the test favours the benchmark'])), 'small')

chart('The same forecast in the browser and in Python', 'aits_ch10_playground', 'AITS_ch10_playground', [
    ('Chronos-Bolt tiny, load of @{pg.day}',
     ['context: the @{pg.ctx} hours before the day',
      'the TSFM.ai playground runs the same model in the browser'])],
    h='0.52\\textheight')

interp('the warm-up forecast', [
    ('Python result',
     ['MAE @{pg.mae} MW against @{pg.maesn} MW for the weekly seasonal naive',
      'MASE @{pg.mase}, 10\\%--90\\% band covers @{pg.cov} of the 24 hours']),
    ('What the browser comparison checks',
     ['that the implementation and the preprocessing give the same quantiles',
      'differences come from numerical precision and quantised weights']),
    ('What it does not check',
     ['accuracy over many days, calibration, leakage'])])

qa([('A zero-shot model is evaluated on ETTh1',
     ['Its training corpus contains the ETTh1 train split.',
      'Is the evaluation zero-shot?'])],
   [('Not in the strict sense',
     ['the series was seen, even if the test months were not',
      'the model may have learned this transformer\'s seasonal pattern']),
    ('What to report',
     ['the declared overlap next to the score', 'a comparison on series no model has seen'])])

recap('the zero-shot protocol', [
    ('Fixed weights and origins, one series per call', []),
    ('MASE, WQL, relative scores, DM tests', []),
    ('Overlap declared for every model and series', []),
    ('Next: seven series against Chapter 2', [])])

# =============================================================================
# 8. CASE: SEVEN SERIES
# =============================================================================
D.section('Case study: zero-shot models against the benchmarks of Chapter 2')

D.frame('The seven series and their evaluation periods',
        '\\begin{center}\n\\includegraphics[width=0.97\\textwidth,height=0.76\\textheight,keepaspectratio]{aits_ch10_series.pdf}\n'
        '\\end{center}\n' + ql('AITS_ch10_zeroshot'), 'footnotesize')

F('Origins and horizons', table(
    'lrrrrl', '\\textbf{Series} & \\textbf{values} & \\textbf{origins} & $H$ & $m$ & \\textbf{evaluation period}',
    [f'{SHORT[s]} & @{{ser.{s}.n}} & @{{ser.{s}.norig}} & @{{ser.{s}.H}} & @{{ser.{s}.m}} & @{{ser.{s}.a}} to @{{ser.{s}.b}}'
     for s in SER], size='scriptsize') + L(
    ('Spacing of the origins',
     ['load and price: 5 days, ETT: 2 days, UCI: 1 day', 'Jena: 4 days, M5: weekly, INDPRO: monthly']),
    ('Context of the pretrained models',
     ['the last 2048 values before the origin, or all available'])), 'small')

interp('the seven series', [
    ('Different difficulties',
     ['load and temperature: strong daily cycles',
      'price: spikes and negative values', 'INDPRO: a smooth trend with recessions']),
    ('Different overlaps with the corpora',
     ['Romanian load and German price: no model declares them',
      'UCI electricity: in the Chronos corpus', 'M5 and INDPRO: declared by TimesFM 2.5 and Moirai 2.0']),
    ('Origins chosen before any model was run',
     ['the last year of each series, or the ETT test split'])])

chart('MASE by series', 'aits_ch10_ser_mase', 'AITS_ch10_zeroshot', [
    ('MASE relative to the seasonal naive forecast',
     ['circles: pretrained models, squares: Chapter 2 benchmarks',
      'left of 1: better than the seasonal naive forecast'])],
    h='0.58\\textheight')

interp('MASE by series', [
    ('Largest gains on the electricity series',
     ['Romanian load: Moirai 2.0 @{rel.ro_load.moirai2.mase}, AutoARIMA @{rel.ro_load.arima.mase}',
      'German price: Moirai 2.0 @{rel.de_price.moirai2.mase}, AutoTheta @{rel.de_price.theta.mase}']),
    ('Small gains on ETT',
     ['ETTh1 OT: Chronos-Bolt base @{rel.ett_ot.bolt_base.mase}, combination @{rel.ett_ot.comb.mase}']),
    ('INDPRO: a benchmark is ahead of two models',
     ['AutoETS @{rel.indpro.ets.mase}, Chronos-Bolt @{rel.indpro.bolt_base.mase}, Moirai 2.0 @{rel.indpro.moirai2.mase}',
      'TimesFM 2.5 @{rel.indpro.timesfm25.mase}: a series it declares as seen'])])

chart('WQL by series', 'aits_ch10_ser_wql', 'AITS_ch10_zeroshot', [
    ('WQL relative to the seasonal naive forecast',
     ['nine quantiles from 0.1 to 0.9', 'benchmarks: quantiles from their prediction intervals'])],
    h='0.58\\textheight')

interp('WQL by series', [
    ('Pretrained quantiles are sharper',
     ['Romanian load: Moirai 2.0 @{rel.ro_load.moirai2.wql}, AutoARIMA @{rel.ro_load.arima.wql}',
      'M5: TimesFM 2.5 @{rel.m5_foods.timesfm25.wql}, AutoARIMA @{rel.m5_foods.arima.wql}']),
    ('Coverage of the 10\\%--90\\% band',
     ['Romanian load: Chronos-Bolt @{sc.ro_load.bolt_base.cov}, M5: Moirai 2.0 @{sc.m5_foods.moirai2.cov}',
      'nominal 0.80: the pretrained bands are close on load, narrow on M5']),
    ('Gaussian intervals of the benchmarks',
     ['symmetric bands miss the skew of prices and sales'])])

F('Tests against the best benchmark of each series', table(
    'llrrr', '\\textbf{Series} & \\textbf{best benchmark} & \\textbf{Chronos-Bolt} & \\textbf{TimesFM 2.5} & \\textbf{Moirai 2.0}',
    [f'{SHORT[s]} & @{{dm.{s}.best}} & @{{dm.{s}.bolt_base.t}} (@{{dm.{s}.bolt_base.p}}) & '
     f'@{{dm.{s}.timesfm25.t}} (@{{dm.{s}.timesfm25.p}}) & @{{dm.{s}.moirai2.t}} (@{{dm.{s}.moirai2.p}})' for s in SER],
    size='scriptsize') + L(
    ('HLN $t$ statistic ($p$-value) on the origin MASE',
     ['negative: the pretrained model has the lower error',
      'best benchmark: the lowest MASE among the five, on the same origins'])), 'small')

interp('the tests', [
    ('Significant gains at 5\\%',
     ['Chronos-Bolt base: @{nsig.bolt_base} of 7 series', 'TimesFM 2.5: @{nsig.timesfm25} of 7, Moirai 2.0: @{nsig.moirai2} of 7']),
    ('No significant loss',
     ['significantly worse than the best benchmark: Chronos-Bolt @{nsigw.bolt_base}, TimesFM @{nsigw.timesfm25}, Moirai @{nsigw.moirai2}']),
    ('``Not significant\'\' does not mean ``equal\'\'',
     ['ETTh1 OT: Chronos-Bolt $t = $ @{dm.ett_ot.bolt_base.t}, $p = $ @{dm.ett_ot.bolt_base.p}',
      'the test fails to separate the two from noise on 60 origins'])])

F('Gains on the series the models did not see', table(
    'lccc', '& \\textbf{Chronos-Bolt base} & \\textbf{TimesFM 2.5} & \\textbf{Moirai 2.0}',
    ['series without declared overlap & @{clean.bolt_base.n} & @{clean.timesfm25.n} & @{clean.moirai2.n}',
     'relative MASE of the model & @{clean.bolt_base.mase} & @{clean.timesfm25.mase} & @{clean.moirai2.mase}',
     'relative MASE of the combination & @{clean.bolt_base.comb} & @{clean.timesfm25.comb} & @{clean.moirai2.comb}',
     'model / combination, unseen series & @{clean.bolt_base.ratio} & @{clean.timesfm25.ratio} & @{clean.moirai2.ratio}',
     'model / combination, all seven series & @{all.bolt_base.ratio} & @{all.timesfm25.ratio} & @{all.moirai2.ratio}'],
    size='scriptsize') + L(
    ('Geometric means over unseen series',
     ['the series not declared by each model',
      'Moirai 2.0 declares five of the seven: only load and price remain']),
    ('The lead over the combination survives',
     ['ratio on unseen series close to the ratio on all seven, or lower',
      'the subsets differ by model: no ranking across columns'])), 'small')

chart('Three zero-shot forecasts of the Romanian load', 'aits_ch10_fan', 'AITS_ch10_zeroshot', [
    ('Last origin of the evaluation, @{fan.day}',
     ['the 72 hours before the origin and the next 24 hours',
      'AutoETS of Chapter 2 dashed'])],
    h='0.52\\textheight')

interp('the example forecasts', [
    ('MAE on this day, MW',
     ['Chronos-Bolt base @{fan.bolt_base.mae}, TimesFM 2.5 @{fan.timesfm25.mae}, Moirai 2.0 @{fan.moirai2.mae}',
      'AutoETS @{fan.ets.mae}']),
    ('All three carry the daily profile forward',
     ['they differ in the level of the evening peak']),
    ('One day', ['the tables score all @{ser.ro_load.norig} origins'])])

chart('Context length and accuracy', 'aits_ch10_ctx', 'AITS_ch10_zeroshot', [
    ('The last $L$ values before each origin',
     ['left: relative MASE, geometric mean over seven series',
      'right: MASE on the Romanian load'])],
    h='0.55\\textheight')

interp('the context-length study', [
    ('Longer contexts help',
     ['TimesFM 2.5: @{ctx.timesfm25.64} with $L = 64$, @{ctx.timesfm25.2048} with $L = 2048$',
      'Moirai 2.0: @{ctx.moirai2.64} with $L = 64$, @{ctx.moirai2.2048} with $L = 2048$']),
    ('Best context length',
     ['Chronos-Bolt @{ctx.best.bolt_base}, TimesFM 2.5 @{ctx.best.timesfm25}, Moirai 2.0 @{ctx.best.moirai2}']),
    ('Romanian load',
     ['$L = 64$ misses the weekly cycle: Chronos-Bolt MASE @{ctxro.bolt_base.64}',
      '$L = 2048$ holds twelve weeks: @{ctxro.bolt_base.2048}'])])

qa([('Moirai 2.0 has the lowest MASE on Romanian load',
     ['It is also the smallest model.', 'Can we conclude that small models forecast load best?'])],
   [('No', ['one series, one year of origins, one checkpoint per family',
            'the DM test against the other two models is not shown here']),
    ('What the evidence supports',
     ['all three pretrained models beat the best benchmark on this series',
      'differences among them need their own tests'])])

recap('the seven-series case', [
    ('Pretrained models lead on electricity series', []),
    ('Gains significant on most series', []),
    ('The lead survives on unseen series', []),
    ('Longer contexts help every model', [])])

# =============================================================================
# 9. CASE: ETT
# =============================================================================
D.section('Case study: zero-shot models on the ETT benchmark')

F('The ETT comparison', L(
    ('The protocol of Chapters 7 to 9',
     ['ETTh1 and ETTm2, test months October 2017 to February 2018',
      'MSE on data standardised with the training moments, seven channels']),
    ('Zero-shot models',
     ['context $L = 512$ of the raw series, forecasts standardised afterwards',
      'every @{estride.ETTh1}-th test window of ETTh1, every @{estride.ETTm2}-th of ETTm2']),
    ('Trained models as reference rows',
     ['the scores of Chapters 7 to 9 on every test window',
      'OLS-N on the same subset: @{olsnsub.ETTh1_96} against @{olsnfull.ETTh1_96} on all windows'])), 'small')

chart('Zero-shot and trained models on ETT', 'aits_ch10_ett', 'AITS_ch10_ett', [
    ('Test MSE on standardised data',
     ['solid: zero-shot, dashed: trained in Chapters 7 to 9',
      'each trained model with its published look-back'])],
    h='0.62\\textheight')

F('ETT: zero-shot against trained models', table(
    'lrrrrrrrr', '& \\multicolumn{4}{c}{\\textbf{ETTh1}} & \\multicolumn{4}{c}{\\textbf{ETTm2}} \\\\ \\textbf{Model} & 96 & 192 & 336 & 720 & 96 & 192 & 336 & 720',
    [f'{nm} & ' + ' & '.join(f'@{{ett.{k}_{d}.{h}}}' for d in DS for h in H4) for nm, k in (
        ('Chronos-Bolt small', 'bolt_small'), ('Chronos-Bolt base', 'bolt_base'), ('TimesFM 2.5', 'timesfm25'),
        ('Moirai 2.0', 'moirai2'))] +
    [f'{nm} & ' + ' & '.join(f'@{{c.{k}_{d}.{h}}}' for d in DS for h in H4) for nm, k in (
        ('OLS-N, Ch.\\ 9', 'olsn'), ('TSMixer, Ch.\\ 9', 'tsmixer'), ('PatchTST, Ch.\\ 8', 'patchtst'),
        ('TiDE, Ch.\\ 7', 'tide'), ('Repeat', 'repeat'))],
    size='scriptsize') + L(
    ('Test MSE; the first four rows are zero-shot',
     ['trained rows: all test windows, zero-shot rows: the subset above'])), 'small')

interp('the ETT comparison', [
    ('The best trained models stay ahead',
     ['ETTh1, $H = 96$: TSMixer @{c.tsmixer_ETTh1.96}, TimesFM 2.5 @{ett.timesfm25_ETTh1.96}',
      'ETTm2, $H = 720$: TiDE @{c.tide_ETTm2.720}, TimesFM 2.5 @{ett.timesfm25_ETTm2.720}']),
    ('One exception: ETTh1 at $H = 720$',
     ['TimesFM 2.5 @{ett.timesfm25_ETTh1.720}, OLS-N @{olsnsub.ETTh1_720} on the same windows',
      'test: $t = $ @{edm.timesfm25_ETTh1_720.t}, $p = $ @{edm.timesfm25_ETTh1_720.p}, no evidence of a gain']),
    ('Tests against OLS-N on the same windows',
     ['zero-shot significantly worse in @{edm.nworse} of @{edm.n} cells',
      'ETTh1: @{edm.nworse.ETTh1} of @{edm.n.ETTh1}, ETTm2: @{edm.nworse.ETTm2} of @{edm.n.ETTm2}',
      'significantly better in @{edm.nbetter} cells'])])

F('Overlap of the ETT data with the corpora', L(
    ('Chronos and Chronos-Bolt',
     ['ETT is in Benchmark II: not used in training (\\refAnsari, Table 3)']),
    ('TimesFM',
     ['ETT excluded from pretraining (\\refDas, Section 6.1)',
      'TimesFM 2.5: no ETT task flagged in the fev-bench files']),
    ('Moirai 2.0',
     ['ETT tasks flagged as trained on in the fev-bench files',
      'its corpus contains the GIFT-Eval train splits of ETT']),
    ('Published zero-shot reference',
     ['Moirai small, mean over horizons (\\refWoo, Table 6): ETTh1 @{pubm.ETTh1.small}, ETTm2 @{pubm.ETTm2.small}'])), 'small')

qa([('A paper reports a zero-shot win on ETTm2',
     ['The model is Moirai 2.0.', 'What do you check first?'])],
   [('The overlap',
     ['its corpus contains ETT: the win is not zero-shot in the strict sense']),
    ('Then the protocol',
     ['the same test windows and the same standardisation as the trained rows',
      'a test of the difference, not one number per cell'])])

recap('the ETT case', [
    ('Trained models of Chapters 7 to 9 stay ahead', []),
    ('Zero-shot needs no training on ETT at all', []),
    ('Overlap differs by model: state it', [])])

# =============================================================================
# 10. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('The open question of the chapter', L(
    ('How much of a zero-shot gain is memory?',
     ['models score better on series their corpora contain',
      'the declared overlap is coarse: data set, not period']),
    ('Candidate explanations',
     ['recall of seen test values', 'familiarity with a domain',
      'genuine transfer of patterns across series']),
    ('What an answer requires',
     ['series released after the training cut-off of every model',
      'origins and scores fixed before the forecasts are computed'])))

F('What AI can contribute: the discovery loop', L(
    ('Literature',
     ['prompt: ``List the pretraining data sets of each model, with the table.\'\'',
      'every claim checked against the paper or the model card']),
    ('Hypothesis and code',
     ['prompt: ``Write a rolling-origin loop with one series per model call.\'\'',
      'prompt: ``Pin the revision of every Hugging Face checkpoint.\'\'']),
    ('Robustness and critique',
     ['prompt: ``Which of these series could be in the corpus?\'\'']),
    ('Report', ['numbers come from the code'])), 'footnotesize')

F('What the human checks', L(
    ('The weights',
     ['the official repository of the authors and its licence']),
    ('The overlap',
     ['the paper, the model card and the benchmark declarations, per series']),
    ('The protocol',
     ['context ends at the origin, one series per call, fixed origins']),
    ('The baselines',
     ['the Chapter 2 benchmarks refitted at every origin, same scores'])))

F('Mini-case: a claim of a zero-shot win', L(
    ('Constructed example',
     ['an assistant writes: ``TimesFM 2.5 is the best zero-shot model on INDPRO\'\'',
      'its evidence: relative MASE @{rel.indpro.timesfm25.mase}, the lowest of all models']),
    ('The check',
     ['the fev-bench files flag the FRED-MD tasks as seen by TimesFM 2.5',
      'on INDPRO, AutoETS has @{rel.indpro.ets.mase}, Chronos-Bolt base @{rel.indpro.bolt_base.mase}']),
    ('Consequence',
     ['the win is on a series from its corpus', 'it is not evidence of zero-shot transfer'])), 'small')

F('Project idea', L(
    ('A contamination-free zero-shot test',
     ['series published after the training cut-off of each model',
      'for example ENTSO-E load and prices of 2026, other countries']),
    ('Doctoral extension',
     ['a test of memorisation: forecasts on seen against unseen periods of one series',
      'or fine-tuning against zero-shot on the same origins (Chapter 11)']),
    ('Data',
     ['ENTSO-E transparency data, FRED, Eurostat', 'weights with open licences'])))

F('Key takeaways', L(
    ('Pretrained models forecast without training',
     ['the context is the only input from the target series']),
    ('Three tokenisations',
     ['bins (Chronos), patches (TimesFM, Chronos-Bolt), flattened variates (Moirai)']),
    ('Beat Chapter 2 on most of seven series',
     ['relative MASE @{agg.timesfm25.mase} against @{agg.comb.mase} for the combination']),
    ('Overlap must be stated',
     ['here the lead survives on the series a model did not see']),
    ('Trained models still lead on ETT',
     ['zero-shot is a strong default, not a guaranteed winner'])))

F('Checks (1/2)', L(
    ('Why scale by the mean absolute value?',
     ['zero stays zero and units cancel', 'computed from the context only']),
    ('How many calls does Chronos-Bolt need for $H = 720$?',
     ['$\\lceil 720 / 64 \\rceil = $ @{w.patch.bolt_out_steps}']),
    ('What makes Moirai\'s attention variate-agnostic?',
     ['two learned biases: same variate or different variate'])), 'small')

F('Checks (2/2)', L(
    ('What does WQL approximate?',
     ['the CRPS, through nine pinball losses, scaled by the level of the series']),
    ('Why report the declared overlap?',
     ['a seen series turns a zero-shot score into a recall score']),
    ('Why one series per call?',
     ['batched models can share information across the series of a call'])), 'small')

_src = '\n'.join(D.FR)
USED = {k for k in cc.R if re.search(r'\\ref' + k + r'(?![A-Za-z])', _src)}
for _k, _v in list(V.items()):                                      # p-values below 0.0005
    if _v == '⁅0.000⁆' and _k.endswith('.p'):
        V.raw(_k, '$<$0.001')
if os.environ.get('AITS_DRAFT'):                                     # layout checks before all caches exist
    miss = sorted({m.group(1) for m in TOKEN.finditer(_src)} - set(V))
    print("DRAFT: missing", len(miss), miss[:20])
    for k in miss:
        V.raw(k, '??')
    for c in ('aits_ch10_ctx', 'aits_ch10_ett', 'aits_ch10_bench2'):
        if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'charts', c + '.pdf')):
            D.FR = [f.replace('{' + c + '.pdf}', '{example-image}') for f in D.FR]
D.references(bib(USED), per=12)
D.write(V)
