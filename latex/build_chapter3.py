r"""
build_chapter3.py -- Chapter 3 of AITS (lecture): machine learning for forecasting, global models, features and
gradient boosting
==================================================================================================================
Every number @{key} comes from Quantlets/Ch_03/ch3_numbers.json (generate_all_charts.py); none is typed by hand,
except the facts of the cited papers, stated on the slide.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter3_machine_learning_global_models_boosting.tex
Run:
  python3 Quantlets/Ch_03/generate_all_charts.py
  python3 latex/build_chapter3.py && python3 latex/aits_build.py compile 3
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo           # noqa: E402
from ch3_common import REFS, QLURL, bib, load, date               # noqa: E402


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


def quote(text, src):
    return f'{{\\itshape ``{text}\'\'}} {src}'


C = 'https://commons.wikimedia.org/wiki/File:'
PH = {   # file, Commons page, credit (licences checked with the Wikimedia Commons API; photos/CREDITS.md)
    'shapley': ('ch3_shapley.jpg', C + 'Shapley,_Lloyd_(1980).jpg', 'Photo: Konrad Jacobs (1980); CC BY-SA 2.0 de; Wikimedia Commons'),
    'pylon': ('ch1_pylon_predelus.jpg', C + 'Delta_pylon_Pasul_Predelu\\%C8\\%99_RO_2018_-_1.jpg', 'Photo: Drprv (2018); CC BY-SA 3.0; Wikimedia Commons'),
    'monash': ('ch2_monash.jpg', C + 'Clayton_-_Monash_University.jpg', 'Photo: Donaldytong (2008); public domain; Wikimedia Commons'),
    'walmart': ('ch2_walmart.jpg', C + 'Walmart_Supercenter,_Yucca_Valley.jpg', 'Photo: YosemiteYamper (2023); CC BY-SA 4.0; Wikimedia Commons'),
}


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.60', wr='0.36', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


D = Deck(3, 'lecture', refs=REFS)

# =============================================================================
# NUMBERS
# =============================================================================
N = load()
V = Values()
P = V.put

S = N['strategies']
TAGS = {'Recursive': 'rec', 'Direct': 'dir', 'Pooled direct': 'pool', 'Seasonal naive (168)': 'sn'}
for k, t in TAGS.items():
    P(f's.{t}', S['mae'][k], 0)
    P(f's.{t}.m', S['mase'][k], 3)
    P(f's.{t}.h0', S['h0'][k], 0)
    P(f's.{t}.h23', S['h23'][k], 0)
    P(f's.{t}.h12', S['h12'][k], 0)
P('s.mimo', S['mimo'], 0)
V.int('s.nb', S['n_pooled_better'])
V.int('s.n', S['n_origins'])
V.raw('s.first', date(S['first']))
V.raw('s.last', date(S['last']))
P('s.gain', 100 * (1 - S['mae']['Recursive'] / S['mimo']), 1)

FE = N['features']
FT = {'Lags only': 'lags', '+ calendar': 'cal', '+ holidays': 'hol', '+ Fourier terms': 'fou', '+ rolling means': 'roll'}
for k, t in FT.items():
    P(f'f.{t}', FE['mae'][k], 0)
    P(f'f.{t}.h', FE['hol'][k], 0)
    P(f'f.{t}.n', FE['nonhol'][k], 0)
V.int('f.nhol', FE['n_hol_days'])

FO = N['fourier']
for k in ('1', '2', '4'):
    P(f'fo.r{k}', FO[k]['r2'], 2)
V.int('fo.n', FO['n_days'])

X = N['extrap']
P('x.max', X['max_train'], 1)
P('x.flev', X['f_level_max'], 1)
P('x.last', X['last_true'], 1)
P('x.llev', X['last_level'], 1)
P('x.ldiff', X['last_diff'], 1)
P('x.mlev', X['mae_level'], 2)
P('x.mdiff', X['mae_diff'], 2)
V.int('x.p', X['p'])
V.int('x.H', X['H'])
V.raw('x.end', date(X['train_end'])[-8:] if False else 'December 2016')

B = N['boosting']
P('b.F0', B['F0'], 3)
for r in ('1', '10', '200'):
    P(f'b.r{r}', B[r], 0)
for lr, t in (('0.3', 'a'), ('0.05', 'b'), ('0.01', 'c')):
    V.int(f'b.{t}.it', B['curves'][lr]['best_iter'])
    P(f'b.{t}.best', B['curves'][lr]['best'], 0)
    P(f'b.{t}.tr', B['curves'][lr]['train_last'], 0)
V.raw('b.vf', date(B['val_first']))
V.raw('b.vl', date(B['val_last']))

W = N['worked_boost']
for k in ('F0', 'split', 'gL', 'gR', 'eta', 'lam', 'GL', 'GR', 'wL', 'wR', 'gain', 'sse', 'sse0'):
    P(f'w.{k}', W[k], 2 if k not in ('split',) else 1)
P('w.HL', W['HL'], 0)
P('w.HR', W['HR'], 0)
P('w.F1L', W['F1'][0], 2)
P('w.F1R', W['F1'][-1], 2)
P('w.mse0', W['mse0'], 2)
P('w.mse1', W['mse1'], 2)

M = N['mmh']
V.int('m.b1', M['best1'])
V.int('m.b48', M['best48'])
V.int('m.bl48', M['bestl48'])
V.int('m.bl1', M['bestl1'])
for L_ in M['mase1']:
    P(f'm.g1.{L_}', M['mase1'][L_], 3)
    P(f'm.g48.{L_}', M['mase48'][L_], 3)
for L_ in M['local_mase1']:
    P(f'm.l1.{L_}', M['local_mase1'][L_], 3)
    P(f'm.l48.{L_}', M['local_mase48'][L_], 3)
P('m.g1.best', M['mase1'][str(M['best1'])], 3)
P('m.g48.best', M['mase48'][str(M['best48'])], 3)
P('m.l48.best', M['local_mase48'][str(M['bestl48'])], 3)
P('m.l1.best', M['local_mase1'][str(M['bestl1'])], 3)
for k in ('ETS', 'ARIMA', 'Theta', 'Naive2', 'sNaive'):
    P(f'm.bm.{k.lower()}', M['bench_mase'][k], 3)
for k in ('1', '24', '168', '336'):
    P(f'm.c336.{k}', M['coef336'][k], 3)
V.int('m.rows336', M['n_rows']['336'])
V.int('m.rows24', M['n_rows']['24'])
V.int('m.npl168', M['n_params_local']['168'])

G = N['m4global']
GS = G['scores']
best = G['best_order']
for k, t in [('Naive2', 'n2'), ('Theta', 'th'), ('Comb', 'co'), ('ETS', 'ets'), ('ARIMA', 'ar'),
             ('Global network (Chapter 2)', 'net'), (f'Global linear AR({best})', 'lin'),
             ('Global LightGBM, no scaling', 'g0'), ('Global LightGBM, MASE scale', 'g1'),
             ('Global LightGBM, window mean', 'g2')]:
    P(f'g.{t}', GS[k]['OWA'], 3)
    P(f'g.{t}.s', GS[k]['sMAPE'], 2)
    P(f'g.{t}.m', GS[k]['MASE'], 3)
P('g.share', 100 * G['share_beats_arima'], 1)
V.int('g.rows', G['n_rows'])
V.int('g.L', G['L'])
V.int('g.best', best)

F5 = N['m5']
V.int('q.n', F5['n_items'])
V.int('q.T', F5['n_days_train'])
V.raw('q.first', date(F5['first_day']))
V.raw('q.tf', date(F5['first_test']))
V.raw('q.tl', date(F5['last_test']))
P('q.zero', 100 * F5['zero_share_all'], 1)
P('q.zmed', 100 * F5['zero_median'], 1)
V.int('q.nz', F5['n_mostly_zero'])
P('q.topw', 100 * F5['top_w'], 1)
V.int('q.rows', F5['n_rows'])
QT = {'Seasonal naive (7)': 'sn', 'Moving average (28 days)': 'ma', 'ETS': 'ets', 'Local LightGBM, Tweedie loss': 'loc',
      'Global LightGBM, squared loss': 'gl2', 'Global LightGBM, Tweedie loss': 'gtw'}
for k, t in QT.items():
    P(f'q.{t}', F5['wrmsse'][k], 3)
    P(f'q.{t}.m', F5['mrmsse'][k], 3)
    P(f'q.{t}.tot', F5['total_rmsse'][k], 3)
_imp = list(F5['imp'].items())
for i in range(4):
    V.raw(f'q.imp{i + 1}', _imp[i][0])
    P(f'q.imp{i + 1}v', 100 * _imp[i][1], 1)

SH = N['shap']
_si = list(SH['imp'].items())
for i in range(5):
    V.raw(f'h.imp{i + 1}', _si[i][0])
    P(f'h.imp{i + 1}v', _si[i][1], 0)
P('h.base', SH['base'], 0)
P('h.f', SH['f'], 0)
P('h.y', SH['y'], 0)
P('h.rest', SH['rest'], 0)
P('h.y168', SH['yT168'], 0)
_p1 = list(SH['phi1'].items())
for i in range(3):
    V.raw(f'h.p{i + 1}', _p1[i][0])
    P(f'h.p{i + 1}v', _p1[i][1], 0, sign=True)
    V.raw(f'h.x{i + 1}', f"{SH['x1'][_p1[i][0]]:.4g}")
V.int('h.nf', SH['n_feat'])
V.raw('h.chk', f"{SH['sum_check']:.0e}".replace('e-', '\\times 10^{-') + '}' if SH['sum_check'] > 0 else '0')

TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# OPENING
# =============================================================================
D.frame("Today's question", L(
    ('\\textbf{Question}: when does a learned model beat ARIMA?',
     ['Chapter 2: local networks lost to ARIMA on M4 Hourly',
      'one global network came close, still behind ARIMA']),
    ('Answer of this chapter',
     ['forecasting rewritten as a regression on features',
      'one model for many series, trained with gradient boosting',
      'tested on the Romanian load, M4 Hourly and M5 sales']),
    ('Every gain is measured against Chapters 1 and 2',
     ['the same backtest, baselines and scaled errors'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.25cm, minimum height=0.95cm}]
\node[box] (a) {\textbf{1. Regres-}\\\textbf{sion}};
\node[box, right=of a] (b) {\textbf{2. Fea-}\\\textbf{tures}};
\node[box, right=of b] (c) {\textbf{3. Target}\\transforms};
\node[box, right=of c] (d) {\textbf{4. Gradient}\\boosting};
\node[box, right=of d, fill=IDAred!10, draw=IDAred] (e) {\textbf{5. Case}\\global AR};
\node[box, right=of e] (f) {\textbf{6. M5}\\sales};
\node[box, right=of f] (g) {\textbf{7. SHAP}\\values};
\node[box, right=of g] (h) {\textbf{8. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, e/f, f/g, g/h} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('From a series to a table',
     ['targets, lags and multi-step strategies',
      'features, transforms and scaling']),
    ('The learner',
     ['regression trees and gradient boosting',
      'XGBoost and LightGBM']),
    ('Global models',
     ['one model for many series: theory and replication',
      'M5 sales of one store and department',
      'explaining a forecast with SHAP values'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Day-ahead protocol (Chapter 1)',
     ['forecasts issued at 12:00 of day $d-1$ for the 24 hours of day $d$',
      'last observed hour 11:00--12:00: horizons 13 to 36',
      'rolling origins, a sliding 364-day window, refit every 28 days']),
    ('Multi-step strategies (Chapter 1)',
     ['recursive, direct and MIMO linear autoregressions',
      'MIMO: one model with 36 outputs, MAE @{s.mimo} MW']),
    ('Error measures (Chapters 1 and 2)',
     ['MAE, MASE, RMSSE, sMAPE, OWA'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('M4 Hourly (Chapter 2)',
     ['414 series, horizon 48, seasonal period 24',
      'local benchmarks: ETS, ARIMA, Theta, Comb']),
    ('Local and global models (Chapter 2)',
     ['local: one model per series',
      'global: one model for the windows of all series']),
    ('Regression and the bias--variance trade-off',
     ['least squares, regularisation',
      'training, validation and test samples'])), 'small')

F('Learning outcomes', L(
    ('Write a forecasting task as a regression',
     ['targets, features and the information set at the issue time']),
    ('Build features without leakage',
     ['lags, calendar, Fourier terms, rolling statistics']),
    ('Explain gradient boosting with trees',
     ['functional gradient descent, XGBoost and LightGBM']),
    ('State when a global model can match local ones',
     ['replicate the global autoregressions of \\refMMH']),
    ('Evaluate and explain a global LightGBM',
     ['M4 Hourly, M5 sales and the Romanian load, SHAP values'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.2cm}' + TB + 'p{5.0cm}' + TB + 'p{2.4cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['Electricity load, Romania (hourly), from 1 January 2023 & Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data & strategies, features, boosting, SHAP',
     'M4 Hourly: 414 series, 48 test hours each & M4 competition, official data & case study',
     'M5 sales: store CA\\_1, department FOODS\\_3, @{q.n} products, daily & M5 competition data (Walmart) & global LightGBM',
     'US consumer price index (CPIAUCSL), monthly & FRED-MD (St.\\ Louis Fed) & target transforms'],
    size='footnotesize') + L(
    ('Public sources, no account or key', [])), 'footnotesize')

F('Reading and tools', L(
    ('Global models and trees',
     ['\\refMMH: locality and globality',
      '\\refJan: forecasting with trees',
      '\\refMFive: M5 results']),
    ('Gradient boosting',
     ['\\refFri, \\refChen, \\refLGBM',
      '\\refESL, Chapter 10, and \\refNK']),
    ('Code of the chapter',
     ['Python Quantlets: \\href{' + QLURL + '}{Quantlets/Ch\\_03}',
      'LightGBM \\refLGBdoc, mlforecast \\refMLF',
      'lecture notebook: \\href{\\colaburl{notebooks/EN/chapter3_lecture_notebook.ipynb}}{open in Google Colab}'])), 'footnotesize')

# =============================================================================
# 1. FORECASTING AS REGRESSION
# =============================================================================
D.section('Forecasting as supervised regression')

F('Motivation and scope of the reduction to regression', L(
    ('Machine-learning methods need a table',
     ['rows: forecast situations','columns: features known at the issue time',
      'target: the value to forecast']),
    ('The table fixes the strategy',
     ['which targets, which features, how many models']),
    ('This section',
     ['three strategies with LightGBM on the Romanian load',
      'the same protocol as the linear models of Chapter 1'])))

chart('LightGBM strategies for the day-ahead load', 'aits_ch3_strategies', 'AITS_ch3_strategies', [
    ('MAE by hour of the forecast day',
     ['@{s.n} days, @{s.first} to @{s.last}',
      'issued at 12:00 of the previous day, refit every 28 days',
      'dashed: the linear MIMO of Chapter 1, mean over the hours'])])

interp('the LightGBM strategies', [
    ('Every LightGBM strategy beats the linear models',
     ['recursive @{s.rec} MW, pooled direct @{s.pool} MW, direct @{s.dir} MW',
      'linear MIMO @{s.mimo} MW, seasonal naive @{s.sn} MW']),
    ('The recursive model is the most accurate here',
     ['@{s.gain}\\% below the linear MIMO',
      'the calendar features of the target hour enter every step']),
    ('Errors peak around midday',
     ['recursive: @{s.rec.h0} MW at 0:00, @{s.rec.h12} MW at 12:00',
      'midday grid load falls with rooftop solar output, unseen by the model']),
    ('Pooled direct beats direct at @{s.nb} of 24 hours', [])])

F('Supervised regression for a forecast', L(
    ('Information at the issue time $e$',
     ['$\\mathcal{I}_e$: observations $y_1, \\dots, y_e$ and calendar data',
      'target $y_{e+k}$, $k$ steps after the last observation']),
    ('A feature map and a learner',
     [Eq('\\hat y_{e+k} = f(\\mathbf{x}_{e,k}), \\qquad \\mathbf{x}_{e,k} = \\phi(\\mathcal{I}_e, e+k)'),
      '$\\phi$: feature map, uses only $\\mathcal{I}_e$ and the target time',
      '$f$: the learner, chosen to minimise a loss on past issues']),
    ('Empirical risk over training issues $e \\in \\mathcal{E}$',
     [Eq('\\hat f = \\arg\\min_{f \\in \\mathcal{F}} \\sum_{e \\in \\mathcal{E}} \\ell\\big(y_{e+k}, f(\\mathbf{x}_{e,k})\\big)'),
      '$\\ell$: loss, $\\mathcal{F}$: model class'])), 'footnotesize')

F('Worked example: rows of the load table', L(
    ('Issue on day $d-1$ at 12:00',
     ['last observation $e$: the hour 11:00--12:00 of day $d-1$',
      'target: the hour 18:00 of day $d$, $k = 31$']),
    ('Features of this row',
     ['$y_e, \\dots, y_{e-23}$: the last 24 observed hours',
      '$y_{T-48}$, $y_{T-168}$: the target hour two days and a week before',
      'hour, weekday, holiday of the target $T = e + k$']),
    ('The load a day before the target is unknown',
     ['$y_{T-24}$: 18:00 of day $d-1$, after the issue time',
      'a model that uses it leaks the future (Chapter 1)'])), 'small')

F('Recursive strategy with a learner', L(
    ('One one-step model',
     [Eq('\\hat y_{t+1} = f\\big(y_t, \\dots, y_{t-23},\\, y_{t+1-48},\\, y_{t+1-168},\\, \\mathbf{c}_{t+1}\\big)'),
      '$\\mathbf{c}_{t+1}$: calendar of the target hour']),
    ('Iterated 36 times from $e$',
     ['forecasts replace the unknown lags',
      'errors of early steps enter later inputs']),
    ('Training rows',
     ['every hour of the window: about $364 \\times 24$ rows',
      'the most rows of the three strategies'])), 'small')

F('Direct and pooled direct strategies', L(
    ('Direct: one model per step $k$',
     [Eq('\\hat y_{e+k} = f_k(\\mathbf{x}_{e,k}), \\qquad k = 13, \\dots, 36'),
      '24 models, one row per day each: 364 rows']),
    ('Pooled direct: one model, the step as a feature',
     [Eq('\\hat y_{e+k} = f(\\mathbf{x}_{e,k}, k)'),
      'one model on $364 \\times 24$ rows',
      'the hour of the target identifies $k$ here']),
    ('MIMO with trees',
     ['LightGBM fits one output per model',
      'multi-output trees exist but are rarely used'])), 'small')

F('Trade-offs between the strategies', table(
    'lccc', '\\textbf{Strategy} & \\textbf{Models} & \\textbf{Rows per model} & \\textbf{Error feedback}',
    ['Recursive & 1 & $\\approx 364 \\times 24$ & yes',
     'Direct & 24 & 364 & no',
     'Pooled direct & 1 & $364 \\times 24$ & no',
     'MIMO (linear, Chapter 1) & 1 & 364 & no'], size='footnotesize') + L(
    ('Direct models see few rows',
     ['each tree is fitted on 364 targets']),
    ('Pooling shares the structure across hours',
     ['one tree can split on the hour, or not']),
    ('No general winner \\refBTBAS',
     ['the backtest decides, as in Chapter 1'])), 'small')

pframe('Gradient boosting for electricity load', [
    ('GEFCom2012 load track \\refHPF',
     ['hourly load of 20 zones of a US utility',
      'public Kaggle competition, 2012']),
    ('A winning approach \\refBTH',
     ['one boosted model per hour of the day',
      'component-wise boosting of additive models',
      'temperature and calendar effects']),
    ('Today: trees instead of additive models',
     ['LightGBM on the Romanian load, no weather data'])],
    'pylon', '400 kV transmission line, Predeluș pass, Romania', h='0.42\\textheight', wl='0.58', wr='0.38')

qa([('Recursive forecasts and error feedback',
     ['the recursive model feeds its own forecasts back',
      'why is it the most accurate here?'])],
   [('Its inputs are mostly observed',
     ['the 24-hour lags of the target hour are forecasts only for later steps',
      'the week-earlier lag $y_{T-168}$ is always observed']),
    ('It sees the most training rows',
     ['every hour of the year, not one row per day']),
    ('Calendar features anchor every step',
     ['hour, weekday and holiday of each target hour'])])

recap('forecasting as regression', [
    ('A forecast is a regression on features at $e$', []),
    ('The strategy fixes targets, rows and models', []),
    ('LightGBM beats the linear models on the load',
     ['recursive @{s.rec} MW against MIMO @{s.mimo} MW']),
    ('Next: which features to give the learner', [])])

# =============================================================================
# 2. FEATURES
# =============================================================================
D.section('Features for forecasting')

F('Motivation and scope of feature engineering', L(
    ('A tree sees only its features',
     ['no notion of time, order or seasonality without them']),
    ('Four families',
     ['lags of the target','calendar and public holidays',
      'Fourier terms of the annual cycle','rolling statistics']),
    ('This section',
     ['an ablation of the pooled direct model on the load',
      'each family added in turn, the same backtest'])))

chart('Feature ablation of the pooled LightGBM', 'aits_ch3_features', 'AITS_ch3_features', [
    ('MAE in MW, ordinary days and public holidays',
     ['@{f.nhol} target days are public holidays',
      'each bar adds one family of features to the bar on its left'])])

interp('the feature ablation', [
    ('Calendar features give the largest gain',
     ['MAE from @{f.lags} MW (lags only) to @{f.cal} MW']),
    ('Holiday indicators repair the holidays',
     ['holiday MAE from @{f.cal.h} MW to @{f.hol.h} MW',
      'all days: @{f.hol} MW']),
    ('Fourier terms and rolling means do not help',
     ['all days: @{f.fou} MW and @{f.roll} MW',
      'one year of data: an annual cycle is seen once']),
    ('A feature is a hypothesis',
     ['it is kept only if the backtest error falls'])])

F('Lag features and the issue time', L(
    ('Lag $j$ of the target $T$',
     [Eq('\\text{lag}_j(T) = y_{T-j}, \\qquad \\text{known at } e \\iff T - j \\le e'),
      'day-ahead, $T - e \\in \\{13, \\dots, 36\\}$']),
    ('Valid lags differ by target hour',
     ['$y_{T-24}$: known only for $T - e \\le 24$, the hours 0 to 11',
      '$y_{T-48}$ and $y_{T-168}$: known for every hour']),
    ('One rule for all features',
     ['index every feature by the issue time $e$, not by the target'])), 'small')

F('Calendar features and public holidays', L(
    ('Known in advance for any target',
     ['hour of the day, weekday, month, day of the year',
      'public holidays: fixed dates, Orthodox Easter and Pentecost']),
    ('Encodings',
     ['integer codes: trees split them into groups',
      'one-hot indicators: needed by linear models',
      'categorical splits in LightGBM: groups of levels']),
    ('Holiday features',
     ['holiday indicator of the target day',
      'holiday indicator a week earlier: corrects $y_{T-168}$'])), 'small')

F('Fourier terms of the annual cycle', L(
    ('$K$ pairs of sines and cosines \\refFPP',
     [Eq('s_t = \\sum_{k=1}^{K} \\left[a_k \\sin\\!\\left(\\frac{2\\pi k\\, \\tau_t}{365.25}\\right) + b_k \\cos\\!\\left(\\frac{2\\pi k\\, \\tau_t}{365.25}\\right)\\right]'),
      '$\\tau_t$: day of the year of time $t$',
      '$a_k, b_k$: coefficients estimated by least squares']),
    ('$K$ sets the smoothness',
     ['$K = 1$: one wave per year',
      'larger $K$: sharper seasonal shapes, more parameters']),
    ('A smooth calendar for any period',
     ['periods that are not integers, such as 365.25 days'])), 'small')

chart('Annual Fourier terms fitted to the daily mean load', 'aits_ch3_fourier', 'AITS_ch3_features', [
    ('Daily mean load, 2023--2024, @{fo.n} days',
     ['least-squares fits with $K = 1, 2, 4$ pairs'])])

interp('the Fourier fits', [
    ('The annual cycle explains a small share',
     ['$R^2$ = @{fo.r1}, @{fo.r2} and @{fo.r4} for $K = 1, 2, 4$']),
    ('Weekly and holiday effects dominate',
     ['the daily mean moves more within a week than over a year']),
    ('For a tree, the terms are coded dates',
     ['splits on $\\sin$ and $\\cos$ isolate weeks of the training year',
      'with one year of data these splits fit noise'])])

F('Rolling-window features', L(
    ('Mean of the last $w$ observations at $e$',
     [Eq('\\bar y_e^{(w)} = \\frac{1}{w} \\sum_{i=0}^{w-1} y_{e-i}'),
      '$w = 24$: level of the last day',
      '$w = 168$: level of the last week']),
    ('Indexed by the issue time',
     ['a window ending at the target $T$ uses the future',
      'centred windows leak the future (Chapter 1)']),
    ('Other statistics',
     ['standard deviation, minimum, maximum, exponential means',
      'means of lagged values: the M5 models of Section 6'])), 'small')

F('Known and observed covariates', L(
    ('Known in advance',
     ['calendar, holidays, prices set by the retailer, promotions']),
    ('Observed only up to $e$',
     ['temperature, generation, prices of other markets',
      'in the future only as forecasts']),
    ('Using the realised values is leakage',
     ['the backtest must use the forecast available at $e$',
      'weather forecasts are archived for this reason']),
    ('The load models here use no weather data', [])), 'small')

qa([('Fourier terms and the training window',
     ['the Fourier terms raised the error from @{f.hol} MW to @{f.fou} MW',
      'what would change with ten years of data?'])],
   [('The annual cycle would be seen ten times',
     ['splits on the terms would average over years',
      'the noise of one year would cancel']),
    ('A 364-day window cannot learn an annual pattern',
     ['each date of the year appears once in training'])])

recap('features for forecasting', [
    ('Features encode what the tree cannot see', []),
    ('Every feature is indexed by the issue time', []),
    ('Calendar and holidays gave the gains here',
     ['@{f.lags} MW $\\to$ @{f.hol} MW']),
    ('Next: transforms of the target', [])])

# =============================================================================
# 3. TARGET TRANSFORMS
# =============================================================================
D.section('Target transforms and scaling')

F('Motivation and scope of target transforms', L(
    ('A tree predicts averages of training targets',
     ['its forecasts stay in the range of the training targets']),
    ('Trends move the target out of range',
     ['prices, sales of a growing product, a new level of the load']),
    ('This section',
     ['differences and logarithms of the target',
      'per-series scaling for global models'])))

chart('LightGBM on the level and on the log differences of the CPI', 'aits_ch3_extrap', 'AITS_ch3_transforms', [
    ('US consumer price index, monthly',
     ['training to December 2016, @{x.H} months forecast recursively',
      'inputs: the last @{x.p} values of the modelled series'])])

interp('the extrapolation', [
    ('The tree on the level forecasts a flat line',
     ['flat at @{x.llev}, below the largest training value @{x.max}',
      'the index reached @{x.last} in December 2019']),
    ('The tree on log differences follows the trend',
     ['last forecast @{x.ldiff}',
      'MAE @{x.mdiff} against @{x.mlev} index points']),
    ('The transform carries the extrapolation',
     ['the tree forecasts monthly inflation, a stable quantity'])])

F('Extrapolation by regression trees', L(
    ('A regression tree is piecewise constant',
     [Eq('f(\\mathbf{x}) = \\sum_{j=1}^{J} w_j\\, \\mathbf{1}\\{\\mathbf{x} \\in R_j\\}'),
      '$R_j$: disjoint regions of the feature space, $J$ leaves',
      '$w_j$: mean of the training targets in $R_j$ (squared loss)']),
    ('A sum of trees has bounded forecasts',
     [Eq('\\min_i y_i \\le f(\\mathbf{x}) \\le \\max_i y_i \\quad \\text{for a single tree}'),
      'boosting with shrinkage stays close to this range']),
    ('Linear models extrapolate, for better or worse', [])), 'small')

F('Differencing and log transforms', L(
    ('Model the change, then integrate',
     [Eq('z_t = \\log y_t - \\log y_{t-1}, \\qquad \\hat y_{e+k} = y_e \\exp\\Big(\\sum_{j=1}^{k} \\hat z_{e+j}\\Big)'),
      '$z_t$: log difference, the growth rate']),
    ('Box--Cox family \\refBoxCox',
     [Eq('y_t^{(\\lambda)} = \\begin{cases} (y_t^{\\lambda} - 1)/\\lambda, & \\lambda \\neq 0 \\\\ \\log y_t, & \\lambda = 0 \\end{cases}'),
      '$\\lambda$: transformation parameter, estimated or chosen']),
    ('Back-transformed forecasts are medians',
     ['the mean needs a correction for the variance on the log scale'])), 'footnotesize')

F('Scaling the series of a global model', L(
    ('Series of different size share one model',
     [Eq('\\tilde y_{i,t} = y_{i,t} / s_i, \\qquad \\hat y_{i,t} = s_i\\, \\hat{\\tilde y}_{i,t}'),
      '$s_i$: scale of series $i$, known at the issue time']),
    ('Two common scales',
     ['MASE scale: in-sample MAE of the seasonal naive \\refMMH',
      'window mean: mean of the inputs of each window (Chapter 2)']),
    ('Without scaling',
     ['large series dominate the squared loss',
      'trees split on the level instead of the shape'])), 'small')

recap('target transforms and scaling', [
    ('Trees forecast within the training range', []),
    ('Growth rates restore extrapolation',
     ['CPI: MAE @{x.mlev} $\\to$ @{x.mdiff}']),
    ('Global models need a scale per series', []),
    ('Next: the learner itself, gradient boosting', [])])

# =============================================================================
# 4. GRADIENT BOOSTING
# =============================================================================
D.section('Gradient boosting with trees')

F('Motivation and scope of gradient boosting', L(
    ('The method behind most winning tabular models',
     ['M5 winners \\refMFive, Kaggle forecasting \\refBM',
      'tabular benchmarks \\refGOV',
      'windowed boosting against deep networks \\refEHKR']),
    ('A sum of small trees',
     ['each tree corrects the errors of the previous ones']),
    ('This section',
     ['regression trees and boosting as gradient descent',
      'XGBoost and LightGBM, hyperparameters, early stopping'])))

chart('Gradient boosting of the weekly load profile', 'aits_ch3_boosting_steps', 'AITS_ch3_boosting', [
    ('Feature: the hour of the week, 2024 hours',
     ['fits after 1, 10 and 200 rounds, learning rate 0.1, 8 leaves'])])

interp('the boosting rounds', [
    ('Round 1: one small tree, shrunk',
     ['mean distance to the profile @{b.r1} MW']),
    ('Round 10: day and night, weekdays and weekend',
     ['@{b.r10} MW from the profile']),
    ('Round 200: the profile, step by step',
     ['@{b.r200} MW from the profile',
      'each round adds a tree fitted to the remaining error'])])

F('Regression trees', L(
    ('Recursive binary splits \\refESL',
     ['split on feature $j$ at threshold $s$: $\\{x_j < s\\}$ and $\\{x_j \\ge s\\}$',
      'each leaf predicts a constant']),
    ('Best split by the reduction of the loss',
     [Eq('\\min_{j,\\, s} \\Big[\\sum_{x_{ij} < s} (y_i - \\bar y_L)^2 + \\sum_{x_{ij} \\ge s} (y_i - \\bar y_R)^2\\Big]'),
      '$\\bar y_L, \\bar y_R$: means of the targets left and right']),
    ('Properties',
     ['invariant to monotone transforms of each feature',
      'interactions without specifying them',
      'high variance alone: averaged \\refBrei or boosted'])), 'small')

F('Gradient boosting as gradient descent', L(
    ('Additive model of $M$ trees \\refFri',
     [Eq('F_M(\\mathbf{x}) = F_0 + \\eta \\sum_{m=1}^{M} h_m(\\mathbf{x})'),
      '$F_0$: a constant, $h_m$: tree $m$, $\\eta$: learning rate']),
    ('Round $m$',
     [Eq('r_{im} = -\\left.\\frac{\\partial \\ell(y_i, F)}{\\partial F}\\right|_{F = F_{m-1}(\\mathbf{x}_i)}'),
      'fit tree $h_m$ to the pseudo-residuals $r_{im}$',
      'squared loss: $r_{im} = y_i - F_{m-1}(\\mathbf{x}_i)$, the residual']),
    ('Gradient descent in function space',
     ['each tree is a step against the gradient of the loss'])), 'footnotesize')

F('Worked example: one boosting step', L(
    ('Six points',
     ['$x = 1, \\dots, 6$, $y = 3, 4, 5, 9, 10, 11$',
      'start: $F_0 = \\bar y = @{w.F0}$']),
    ('Residuals and the best stump',
     ['$r = -4, -3, -2, 2, 3, 4$',
      'best split $x < @{w.split}$: leaf means @{w.gL} and @{w.gR}',
      'sum of squares @{w.sse0} $\\to$ @{w.sse}']),
    ('Update with $\\eta = @{w.eta}$',
     [Eq('F_1 = @{w.F0} + @{w.eta} \\times (\\pm 3) = @{w.F1L} \\text{ or } @{w.F1R}'),
      'mean squared error @{w.mse0} $\\to$ @{w.mse1}'])), 'small')

F('Second-order boosting (XGBoost)', L(
    ('Regularised objective \\refChen',
     [Eq('\\mathcal{L}^{(m)} = \\sum_i \\big[g_i\\, h_m(\\mathbf{x}_i) + \\tfrac12 H_i\\, h_m(\\mathbf{x}_i)^2\\big] + \\gamma J + \\tfrac{\\lambda}{2} \\sum_{j=1}^{J} w_j^2'),
      '$g_i, H_i$: first and second derivatives of the loss at $F_{m-1}$',
      '$\\gamma$: cost per leaf, $\\lambda$: ridge penalty on leaf values']),
    ('Optimal leaf value and split gain',
     [Eq('w_j^{*} = -\\frac{G_j}{H_j + \\lambda}, \\qquad \\text{Gain} = \\frac12\\left[\\frac{G_L^2}{H_L + \\lambda} + \\frac{G_R^2}{H_R + \\lambda} - \\frac{(G_L + G_R)^2}{H_L + H_R + \\lambda}\\right] - \\gamma'),
      '$G_j, H_j$: sums of $g_i$ and $H_i$ over the points of leaf $j$'])), 'footnotesize')

F('Worked example: leaf values and gain', L(
    ('The same six points, squared loss $\\tfrac12 (y - F)^2$',
     ['$g_i = F_0 - y_i$, $H_i = 1$, $\\lambda = @{w.lam}$, $\\gamma = 0$']),
    ('Split $x < @{w.split}$',
     ['$G_L = @{w.GL}$, $H_L = @{w.HL}$, $G_R = @{w.GR}$, $H_R = @{w.HR}$']),
    ('Leaf values',
     [Eq('w_L^{*} = -\\frac{@{w.GL}}{@{w.HL} + @{w.lam}} = @{w.wL}, \\qquad w_R^{*} = @{w.wR}'),
      'shrunk towards zero against the leaf means $\\mp 3$']),
    ('Gain of the split',
     [Eq('\\tfrac12 \\left[\\tfrac{81}{4} + \\tfrac{81}{4} - 0\\right] = @{w.gain}')])), 'small')

F('LightGBM', L(
    ('XGBoost objective, faster training \\refLGBM',
     ['histogram splits: each feature binned into at most 255 values',
      'leaf-wise growth: split the leaf with the largest gain']),
    ('Two sampling devices',
     ['GOSS: keep large gradients, sample small ones',
      'EFB: bundle features that are rarely non-zero together']),
    ('Practical properties',
     ['native categorical features and missing values',
      'losses: squared, absolute, Tweedie, Poisson, quantile'])), 'small')

F('Hyperparameters of the chapter', table(
    'llp{5.2cm}', '\\textbf{Parameter} & \\textbf{Value} & \\textbf{Role}',
    ['learning rate $\\eta$ & 0.05 & shrinkage of each tree',
     'number of trees $M$ & 500 & rounds of boosting',
     'leaves per tree & 31 & tree size, depth of interactions',
     'minimum rows per leaf & 20 & smallest leaf',
     'row subsample & 0.8 & stochastic boosting',
     'feature subsample & 0.8 & features tried per tree'], size='footnotesize') + L(
    ('The same values for every load model', ['no tuning on the test period'])), 'small')

chart('Validation error against the number of trees', 'aits_ch3_boosting_curve', 'AITS_ch3_boosting', [
    ('Pooled direct model on the load',
     ['training: the 364 days before 1 January 2025',
      'validation: @{b.vf} to @{b.vl}; dots: the minimum'.replace('; ', ', ')])])

interp('the validation curves', [
    ('A smaller learning rate needs more trees',
     ['rate 0.3: minimum @{b.a.best} MW after @{b.a.it} trees',
      'rate 0.01: @{b.c.best} MW after @{b.c.it} trees']),
    ('The training error goes to zero',
     ['@{b.a.tr} MW after 2000 trees at rate 0.3']),
    ('The validation error stays flat',
     ['shrinkage and subsampling slow the overfit',
      'the number of trees is still chosen on validation data'])])

F('Early stopping with time-ordered validation', L(
    ('Stop when the validation loss stops falling',
     [Eq('\\hat M = \\arg\\min_{M} \\sum_{t \\in \\mathcal{V}} \\ell\\big(y_t, F_M(\\mathbf{x}_t)\\big)'),
      '$\\mathcal{V}$: validation targets after the training targets']),
    ('Validation follows the training block',
     ['a random split leaks through overlapping lags \\refHABa',
      'a gap between the blocks, as in Chapter 1']),
    ('Inside a backtest',
     ['the validation block lies before the forecast origin',
      'the test period is never used to choose $M$'])), 'small')

F('Losses for forecasting', L(
    ('Squared loss: the conditional mean', []),
    ('Absolute loss: the conditional median', []),
    ('Tweedie loss for counts \\refJor',
     [Eq('\\ell(y, \\mu) = -\\frac{y\\, \\mu^{1-p}}{1-p} + \\frac{\\mu^{2-p}}{2-p}, \\qquad 1 < p < 2'),
      '$\\mu = \\exp F(\\mathbf{x})$: mean of the sales',
      'compound Poisson--gamma: a mass at zero, positive values']),
    ('Quantile loss: Chapter 4', [])), 'small')

recap('gradient boosting', [
    ('A boosted model is a sum of shrunk trees', []),
    ('Each tree fits the negative gradient of the loss', []),
    ('XGBoost and LightGBM add second-order steps',
     ['and regularised leaf values']),
    ('Next: one model for many series', [])])

# =============================================================================
# 5. CASE STUDY: GLOBAL AUTOREGRESSIONS
# =============================================================================
D.section('Case study: locality and globality')

pframe('Motivation and scope of the case study', [
    ('\\refMMH',
     ['one model for a group of series: when is it as good as local models?',
      'theory: an equivalence and generalisation bounds']),
    ('Their main experiment',
     ['global linear autoregressions of growing order',
      'fitted to all series of a data set at once']),
    ('Replication on M4 Hourly',
     ['the 414 series of Chapter 2, against local models'])],
    'monash', 'Monash University, Clayton campus', h='0.42\\textheight')

F('Local and global models', L(
    ('Local: one function per series $i$',
     [Eq('\\hat y_{i,t+1} = f_i(y_{i,t}, \\dots, y_{i,t-L+1}), \\qquad i = 1, \\dots, N'),
      '$N$: number of series, $L$: number of lags']),
    ('Global: one function for all series',
     [Eq('\\hat y_{i,t+1} = f(y_{i,t}, \\dots, y_{i,t-L+1})'),
      'trained on the stacked windows of all series']),
    ('Cross-learning',
     ['a pattern learned on one series is used on the others'])), 'small')

F('Equivalence of local and global methods', L(
    ('Proposition 1 of \\refMMH',
     ['for every local method there is a global one with the same forecasts',
      'and for every global method a local one with the same forecasts']),
    ('The global model needs more memory',
     ['it must recognise the series from its recent values',
      'longer input windows than the local models']),
    ('Consequence',
     ['globality costs no accuracy in principle',
      'the question is estimation, not expressiveness'])), 'small')

F('Complexity and generalisation', L(
    ('Proposition 2 of \\refMMH, losses in $[0, 1]$',
     [Eq('E_{\\text{out}} \\le E_{\\text{in}} + \\sqrt{\\frac{\\log |\\mathcal{H}| + \\log(2/\\delta)}{2NK}}'),
      '$E_{\\text{in}}, E_{\\text{out}}$: in-sample and out-of-sample errors',
      '$\\mathcal{H}$: finite set of candidate models, $NK$: $N$ series of $K$ observations',
      'holds with probability at least $1 - \\delta$']),
    ('Local: $|\\mathcal{H}| = \\prod_i |\\mathcal{H}_i|$, global: $|\\mathcal{J}|$',
     ['local complexity grows with the number of series',
      'global complexity stays fixed: richer global models are affordable'])), 'footnotesize')

F('Specification of the replication', table(
    TB + 'p{3.3cm}' + TB + 'p{7.6cm}', '\\textbf{Element} & \\textbf{Specification}',
    ['Data & M4 Hourly: 414 series, 700 or 960 training hours, 48 test hours',
     'Scaling & each series divided by its MASE scale before pooling \\refMMH',
     'Model & linear AR of order $L$, least squares on the stacked lag matrices',
     'Orders & $L$ from 1 to 672, below the shortest series (700)',
     'Forecasts & one step ahead; 48 steps by recursion'.replace('; ', ', '),
     'Measure & MASE (seasonal naive scale, $m = 24$)',
     'Local comparison & the same AR fitted to each series; ETS, ARIMA, Theta'],
    size='footnotesize') + L(
    ('No seasonal period and no tuning', ['as in the paper'])), 'small')

chart('Global and local autoregressions on M4 Hourly', 'aits_ch3_mmh_lags', 'AITS_ch3_global_mmh', [
    ('MASE against the order $L$',
     ['left: one-step forecasts of the 48 test hours with the observed lags',
      'right: 48-step recursive forecasts; lines: local methods of Chapter 2'.replace('; ', ', ')])],
    h='0.52\\textheight')

interp('the autoregression orders (1/2)', [
    ('Both errors drop once the daily lag enters',
     ['global one-step MASE @{m.g1.18} at $L = 18$, @{m.g1.25} at $L = 25$']),
    ('At moderate orders the local models are better',
     ['one step, $L = 48$: local @{m.l1.48}, global @{m.g1.48}',
      'best local order @{m.bl1}: MASE @{m.l1.best}']),
    ('At long orders the local models overfit',
     ['local, $L = 336$: @{m.l1.336}, from about 364 rows per short series',
      'global, $L = 336$: @{m.g1.336}, from @{m.rows336} rows'])])

interp('the autoregression orders (2/2)', [
    ('The global model needs a longer memory',
     ['best global order @{m.b48}: 48-step MASE @{m.g48.best}',
      'best local order @{m.bl48}: @{m.l48.best}']),
    ('Proposition 1 in the data',
     ['the global AR matches the local ones only with more lags',
      'on M4 Hourly it does not overtake the best local AR']),
    ('Both linear models beat ARIMA in MASE',
     ['ARIMA @{m.bm.arima}, ETS @{m.bm.ets}, Theta @{m.bm.theta}'])])

chart('Coefficients of the global AR(336) on M4 Hourly', 'aits_ch3_mmh_coef', 'AITS_ch3_global_mmh', [
    ('Least-squares coefficients by lag',
     ['all 414 series, each divided by its MASE scale'])], h='0.5\\textheight')

interp('the global coefficients', [
    ('Weight on the last hour and on the daily lags',
     ['lag 1: @{m.c336.1}, lag 24: @{m.c336.24}']),
    ('The weekly lag carries information',
     ['lag 168: @{m.c336.168}']),
    ('The seasonal structure is learned from the data',
     ['no seasonal period was given to the model'])])

chart('Global models on M4 Hourly', 'aits_ch3_m4_global', 'AITS_ch3_global_mmh', [
    ('OWA over the 414 series, horizon 48',
     ['global LightGBM: @{g.L} lags, one-step model iterated 48 times'])], h='0.62\\textheight')

interp('the global models', [
    ('Global LightGBM is the most accurate',
     ['OWA @{g.g1} with the MASE scale',
      'ARIMA @{g.ar}, global network of Chapter 2 @{g.net}']),
    ('Scaling decides the result',
     ['no scaling: @{g.g0}','window mean: @{g.g2}']),
    ('It beats ARIMA on @{g.share}\\% of the series',
     ['@{g.rows} training rows from 414 series'])])

F('Sources of the advantage of global models', L(
    ('More rows per parameter',
     ['one model on all windows instead of 414 small samples']),
    ('Patterns shared across series',
     ['daily and weekly cycles of the same kind of data']),
    ('Limits \\refHBBg',
     ['heterogeneous groups need more memory or features',
      'a series identifier or a cluster model \\refBBS',
      'shared scaling hides differences in level']),
    ('Global deep models: Chapter 6', ['DeepAR \\refSFGJ'])), 'small')

qa([('Proposition 1 and the global model',
     ['every local method has an equivalent global method',
      'why did the local AR(336) still fail?'])],
   [('The equivalence concerns what can be represented',
     ['not what can be estimated from the data']),
    ('A local AR(336) has 337 coefficients',
     ['estimated from about 364 rows of the shortest series']),
    ('The global AR(336) uses all series',
     ['the same 337 coefficients from @{m.rows336} rows'])])

recap('locality and globality', [
    ('A global model can match any local method', []),
    ('Its complexity does not grow with the series', []),
    ('M4 Hourly: global AR needs long memory',
     ['the best local AR stays ahead']),
    ('Global LightGBM has the best OWA, @{g.g1}',
     ['ARIMA @{g.ar}, network of Chapter 2 @{g.net}']),
    ('Next: many short, intermittent series in M5', [])])

# =============================================================================
# 6. M5
# =============================================================================
D.section('Global LightGBM on M5 sales')

pframe('Motivation and scope of the M5 application', [
    ('M5 \\refMFive: 42\\,840 Walmart sales series',
     ['3\\,049 products in 10 stores, 12 aggregation levels',
      'horizon 28 days, 5\\,507 teams \\refMFiveI']),
    ('Winning entry \\refMFiveI',
     [quote('which was based on multiple direct and recursive LightGBM models.', '')]),
    ('This section',
     ['one store and department: CA\\_1, FOODS\\_3, @{q.n} products',
      'the official evaluation period of 28 days'])],
    'walmart', 'Walmart Supercenter, Yucca Valley, California', h='0.38\\textheight', size='footnotesize')

chart('Sales of store CA\\_1, department FOODS\\_3', 'aits_ch3_m5_data', 'AITS_ch3_m5', [
    ('@{q.n} products, daily sales from @{q.first}',
     ['left: total units per day','right: share of days without a sale, by product'])],
    h='0.5\\textheight')

interp('the M5 data', [
    ('Most product-days have no sale',
     ['@{q.zero}\\% zeros over all products and days',
      'median product: @{q.zmed}\\% zero days']),
    ('Little signal per product',
     ['@{q.nz} products have no sale on more than half of the days']),
    ('The total is smooth and weekly',
     ['the store sells on every day of the year except Christmas'])])

F('Features of the M5 models', L(
    ('Lags of at least 28 days',
     ['sales 28, 35, 42, 49 and 56 days before the target',
      'one model forecasts all 28 days, no recursion']),
    ('Rolling means of the lag-28 sales',
     ['windows of 7, 28 and 56 days']),
    ('Known in advance',
     ['price and price relative to its maximum',
      'weekday, month, day of the month',
      'SNAP days: food-stamp purchases allowed in California',
      'event days: holidays, sports, religious events']),
    ('Product identifier as a categorical feature', [])), 'footnotesize')

F('Models of the M5 comparison', table(
    TB + 'p{4.2cm}' + TB + 'p{6.8cm}', '\\textbf{Model} & \\textbf{Specification}',
    ['Seasonal naive (7) & the last week repeated',
     'Moving average (28 days) & mean of the last 28 days',
     'ETS & automatic ETS per product, period 7, from the first sale',
     'Local LightGBM & one model per product, Tweedie loss, 300 trees',
     'Global LightGBM, squared loss & one model for all products',
     'Global LightGBM, Tweedie loss & the same, Tweedie loss with $p = 1.1$'],
    size='footnotesize') + L(
    ('Scores of M5',
     ['RMSSE per product, weighted by its dollar sales (WRMSSE)',
      'weights: the last 28 training days, within the department'])), 'small')

chart('Scores of the M5 models by level', 'aits_ch3_m5_scores', 'AITS_ch3_m5', [
    ('Evaluation days @{q.tf} to @{q.tl}',
     ['left: the @{q.n} products, right: their sum, the department total'])], h='0.5\\textheight')

interp('the M5 scores (1/2)', [
    ('Products: no model beats a 28-day mean',
     ['WRMSSE: moving average @{q.ma}, ETS @{q.ets}',
      'global LightGBM: @{q.gl2} (squared loss), @{q.gtw} (Tweedie)']),
    ('Noise dominates single products',
     ['@{q.nz} of @{q.n} products sell on fewer than half of the days',
      'a point forecast near the mean is close to optimal']),
    ('Global beats local with the same features',
     ['local LightGBM: @{q.loc}, seasonal naive: @{q.sn}'])])

interp('the M5 scores (2/2)', [
    ('Department total: the global Tweedie model leads',
     ['RMSSE @{q.gtw.tot} against ETS @{q.ets.tot}',
      'moving average @{q.ma.tot}, squared loss @{q.gl2.tot}']),
    ('Errors of the products partly cancel in the sum',
     ['shared weekly and price effects remain, and the global model learns them']),
    ('M5 weighs 12 levels equally',
     ['the aggregate levels reward the global models \\refMFive',
      'one level alone can reverse the ranking'])])

chart('Forecasts of three products', 'aits_ch3_m5_items', 'AITS_ch3_m5', [
    ('Last 56 training days and the 28 evaluation days',
     ['left: largest dollar sales, centre: median, right: an intermittent product'])],
    h='0.48\\textheight')

interp('the product forecasts', [
    ('The global model has a weekly pattern',
     ['learned from all products through the weekday feature']),
    ('ETS forecasts a smoother path',
     ['the weekly pattern is weak in a single noisy series']),
    ('Intermittent products: a small mean',
     ['point forecasts cannot reproduce zeros and spikes',
      'distributions of the sales: Chapter 4'])])

F('Gain importance in the global M5 model', L(
    ('Share of the total split gain',
     ['@{q.imp1}: @{q.imp1v}\\%', '@{q.imp2}: @{q.imp2v}\\%',
      '@{q.imp3}: @{q.imp3v}\\%', '@{q.imp4}: @{q.imp4v}\\%']),
    ('Gain importance is a training statistic',
     ['it measures how often and how well a feature splits',
      'it is biased towards features with many values']),
    ('Single forecasts: SHAP values', ['next section'])), 'small')

recap('global LightGBM on M5', [
    ('One model for @{q.n} products', []),
    ('Lags of 28 days avoid recursion', []),
    ('Products: a 28-day mean is hard to beat', ['WRMSSE @{q.ma}, global Tweedie @{q.gtw}']),
    ('Department total: the global model leads', ['RMSSE @{q.gtw.tot}, ETS @{q.ets.tot}']),
    ('Next: explaining a forecast', [])])

# =============================================================================
# 7. SHAP
# =============================================================================
D.section('Explaining forecasts with SHAP values')

F('Motivation and scope of the explanations', L(
    ('A boosted model has thousands of splits',
     ['no coefficient to read off']),
    ('Two questions',
     ['which features drive the forecasts on average?',
      'why is this forecast high or low?']),
    ('This section',
     ['Shapley values of the pooled LightGBM on the load',
      'one forecast for a public holiday decomposed'])))

chart('Mean absolute SHAP values of the load model', 'aits_ch3_shap_bar', 'AITS_ch3_shap', [
    ('Pooled direct LightGBM, issue of 30 April 2026',
     ['mean $|\\phi_j|$ over the target hours of the last 91 training days'])], h='0.5\\textheight')

interp('the mean SHAP values', [
    ('The week-earlier load dominates',
     ['@{h.imp1}: @{h.imp1v} MW on average']),
    ('Then calendar and recent load',
     ['@{h.imp2}: @{h.imp2v} MW, @{h.imp3}: @{h.imp3v} MW',
      '@{h.imp4}: @{h.imp4v} MW, @{h.imp5}: @{h.imp5v} MW']),
    ('Lags of the target hour lead', ['a week and two days before the target']),
    ('A ranking of contributions, not of causes', [])])

pframe('The Shapley value', [
    ('Fair division of a payout \\refShap',
     [Eq('\\phi_j = \\sum_{S \\subseteq \\mathcal{N} \\setminus \\{j\\}} \\frac{|S|!\\,(p - |S| - 1)!}{p!}\\big[v(S \\cup \\{j\\}) - v(S)\\big]'),
      '$\\mathcal{N}$: the $p$ features, $S$: a coalition',
      '$v(S)$: expected forecast when the features in $S$ are known']),
    ('Average marginal contribution of feature $j$',
     ['over all orders in which features are added'])],
    'shapley', 'Lloyd S. Shapley (1923--2016), 1980', h='0.42\\textheight', wl='0.64', wr='0.32', size='footnotesize')

F('SHAP values of a forecast', L(
    ('Additive explanation \\refLL',
     [Eq('\\hat y = f(\\mathbf{x}) = \\phi_0 + \\sum_{j=1}^{p} \\phi_j(\\mathbf{x})'),
      '$\\phi_0$: base value, the mean forecast on the training data',
      '$\\phi_j(\\mathbf{x})$: contribution of feature $j$ to this forecast']),
    ('Axioms that make it unique',
     ['local accuracy: the contributions add up to the forecast',
      'missingness: an absent feature gets zero',
      'consistency: a larger marginal effect never lowers $\\phi_j$']),
    ('TreeSHAP \\refLEC',
     ['exact values for trees in polynomial time',
      'built into LightGBM and XGBoost'])), 'small')

chart('Decomposition of the forecast for 1 May 2026, 12:00', 'aits_ch3_shap_waterfall', 'AITS_ch3_shap', [
    ('Labour Day, a public holiday',
     ['issued on 30 April at 12:00',
      'bars: base value and the six largest contributions'])], h='0.6\\textheight')

interp('the holiday forecast', [
    ('From the base value to the forecast',
     ['base @{h.base} MW, forecast @{h.f} MW, actual @{h.y} MW']),
    ('Largest contributions',
     ['@{h.p1} = @{h.x1}: @{h.p1v} MW',
      '@{h.p2} = @{h.x2}: @{h.p2v} MW',
      '@{h.p3} = @{h.x3}: @{h.p3v} MW']),
    ('The parts add up exactly',
     ['@{h.nf} features, other features together @{h.rest} MW']),
    ('The forecast is still too high',
     ['a week earlier, 24 April, the load was already low: @{h.y168} MW',
      'one holiday indicator cannot tell Labour Day from other holidays'])])

chart('Dependence of the forecast on the week-earlier load', 'aits_ch3_shap_dependence', 'AITS_ch3_shap', [
    ('SHAP value of $y_{T-168}$ against its value',
     ['colour: hour of the target, last 91 training days'])], h='0.5\\textheight')

interp('the dependence plot', [
    ('An increasing, nearly linear effect',
     ['a higher load a week earlier raises the forecast']),
    ('Low midday values are discounted',
     ['below 4.5 GW the midday hours lie above the line',
      'the effect of the lag depends on the hour: an interaction']),
    ('A tree ensemble recovers a seasonal AR term',
     ['without a seasonal period in the specification'])])

F('Limits of SHAP explanations', L(
    ('Correlated features share credit arbitrarily',
     ['$y_{e}$ and the 24-hour mean carry the same information',
      'the split of credit depends on the tree structure']),
    ('Explanations of the model, not of the load',
     ['a large $\\phi_j$ is not a causal effect']),
    ('Base values depend on the background data',
     ['training rows, not the test period']),
    ('Use them to audit',
     ['a leak shows as a dominant feature that should be unknown'])), 'small')

qa([('A SHAP audit',
     ['in a new model, $y_{T-24}$ has the largest mean $|\\phi_j|$',
      'what does this suggest?'])],
   [('Probably a leak',
     ['$y_{T-24}$ is unknown at 12:00 for the hours 12 to 23',
      'check the feature map against the issue time']),
    ('Then rerun the backtest',
     ['a leak-free model loses this feature for the late hours'])])

recap('SHAP values', [
    ('Shapley values split a forecast additively', []),
    ('TreeSHAP computes them exactly for trees', []),
    ('The load model rests on the week-earlier load',
     ['and on calendar features']),
    ('Next: questions for AI-assisted research', [])])

# =============================================================================
# 8. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('When does a global model beat local ones?',
     ['M4 Hourly: global LightGBM ahead of ARIMA',
      'Romanian load: one series, the gain comes from features']),
    ('What an answer requires',
     ['the same backtest for every model',
      'a measure of similarity between the series',
      'a test of the differences (Chapter 13)'])))

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``List studies comparing global and local models on M4.\'\'',
      'every DOI is checked on Crossref']),
    ('Hypothesis and code',
     ['prompt: ``Write a lag matrix whose rows use only data up to 12:00.\'\'',
      'prompt: ``Add a unit test that fails if a feature uses the target day.\'\'']),
    ('Robustness and critique',
     ['prompt: ``Which LightGBM defaults changed between versions 3 and 4?\'\'']),
    ('Report',
     ['numbers come from the code'])), 'footnotesize')

F('Checks by the researcher', L(
    ('The information set of every feature',
     ['lags, rolling windows and covariates against the issue time']),
    ('The validation design',
     ['time-ordered blocks, no tuning on the test period']),
    ('The comparison',
     ['the same origins, scales and baselines as Chapters 1 and 2'])))

F('Exercise: verification of an AI assistant\'s feature code', L(
    ('Constructed example',
     ['an assistant adds $y_{T-24}$ and a centred 24-hour mean to the load model']),
    ('The check',
     ['$y_{T-24}$: unknown at 12:00 for the hours 12 to 23',
      'the centred mean uses 12 future hours']),
    ('The leak-free model of this chapter',
     ['pooled direct: @{s.pool} MW, recursive: @{s.rec} MW',
      'a lower error with these features is no evidence of skill'])), 'small')

F('Project idea', L(
    ('Global LightGBM across countries',
     ['hourly load of several European countries, Energy-Charts',
      'one model for all countries against one model per country']),
    ('Doctoral extension',
     ['a measure of similarity that predicts the gain of the global model',
      'or the bounds of \\refMMH estimated on real groups']),
    ('Data',
     ['Energy-Charts load, M4, M5 (public)'])))

F('Key takeaways', L(
    ('Forecasting reduces to regression on features',
     ['every feature is indexed by the issue time']),
    ('Calendar and holidays carried the load gains', []),
    ('Trees need transforms to extrapolate', []),
    ('Boosting fits trees to loss gradients', []),
    ('Global models gain from many related series',
     ['M4 Hourly: OWA @{g.g1}, M5 total: RMSSE @{q.gtw.tot}',
      'a global linear AR needs a longer memory than local ones']),
    ('SHAP values audit a forecast', [])))

import re as _re                                                   # noqa: E402
with open(os.path.abspath(__file__)) as _fh:
    _src = _fh.read()
USED = {k for k in __import__('ch3_common').R if _re.search(r'\\\\ref' + k + r'(?![A-Za-z])', _src)}
D.references(bib(USED), per=13)
D.write(V)
