r"""
build_chapter2.py -- Chapter 2 of AITS (lecture): statistical benchmarks at scale and the M competitions
========================================================================================================
Every number @{key} comes from Quantlets/Ch_02/ch2_numbers.json (generate_all_charts.py); none is typed by hand,
except the facts of the competition papers, cited on the slide.
Slide style: tools/HOUSE_RULES.md, "Slide style" (short level-1 claims, details in level-2 bullets, a formula with
defined symbols for every method, chart right after each section opening, plain noun-phrase titles).
Output: EN/Courses/chapter2_statistical_benchmarks_m_competitions.tex
Run:
  python3 Quantlets/Ch_02/generate_all_charts.py
  python3 latex/build_chapter2.py && python3 latex/aits_build.py compile 2
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo           # noqa: E402
from ch2_common import REFS, QLURL, bib, load, date               # noqa: E402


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
    'granger': ('ch1_granger.jpg', C + 'Clive_Granger_by_Olaf_Storbeck.jpg', 'Photo: Olaf Storbeck (2008); CC BY-SA 2.0; Wikimedia Commons'),
    'box': ('ch1_box.jpg', C + 'GeorgeEPBox_(cropped).jpg', 'Photo: DavidMCEddy (2011); CC BY-SA 3.0; Wikimedia Commons'),
    'insead': ('ch2_insead.jpg', C + '2018-03-10_13-30-20_-_Fontainebleau_-_INSEAD.jpg', 'Photo: Baidax (2018); CC BY-SA 4.0; Wikimedia Commons'),
    'nicosia': ('ch2_unic.jpg', C + 'UNIC_Main_Entrance.jpg', 'Photo: University of Nicosia (2017); CC BY-SA 4.0; Wikimedia Commons'),
    'ntua': ('ch2_ntua.jpg', C + 'Ntua-Campus.jpg', 'Photo: Dionyziz (2008); CC BY-SA 3.0; Wikimedia Commons'),
    'monash': ('ch2_monash.jpg', C + 'Clayton_-_Monash_University.jpg', 'Photo: Donaldytong (2008); public domain; Wikimedia Commons'),
    'walmart': ('ch2_walmart.jpg', C + 'Walmart_Supercenter,_Yucca_Valley.jpg', 'Photo: YosemiteYamper (2023); CC BY-SA 4.0; Wikimedia Commons'),
    'carnegie': ('ch2_carnegie.jpg', C + 'Hamerschlag_Hall,_Carnegie_Mellon_University,_2023-04-27,_01.jpg', 'Photo: Cbaile19 (2023); CC0; Wikimedia Commons'),
    'akaike': ('ch2_akaike.jpg', C + 'Akaike.jpg', 'Photo: The Institute of Statistical Mathematics; CC BY-SA 4.0; Wikimedia Commons'),
}
def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.60', wr='0.36', size='small'):
    if key in PH:
        D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)
    else:
        D.frame(title, L(*bullets), size)


D = Deck(2, 'lecture', refs=REFS)

# =============================================================================
# NUMBERS
# =============================================================================
N = load()
V = Values()
P = V.put

MD = N['m4data']
V.int('d.n', MD['n'])
V.int('d.n700', MD['n700'])
V.int('d.n960', MD['n960'])
V.int('d.min', MD['min_len'])
V.int('d.max', MD['max_len'])

MB = N['m4bench']
SC = MB['scores']
OF = MB['official']
PU = MB['published']
TAG = {'Naive1': 'naive1', 'sNaive': 'snaive', 'Naive2': 'naive2', 'SES': 'ses', 'Holt': 'holt', 'Damped': 'damped',
       'Theta': 'theta', 'Comb': 'comb', 'ETS': 'ets', 'ARIMA': 'arima', 'MLP': 'mlp'}
for k, t in TAG.items():
    P(f'r.{t}.s', SC[k]['sMAPE'], 3)
    P(f'r.{t}.m', SC[k]['MASE'], 3)
    P(f'r.{t}.o', SC[k]['OWA'], 3)
    if k in PU:
        hp = PU[k]['Hourly']
        P(f'p.{t}.s', hp['sMAPE'], 3)
        if hp.get('MASE') is not None:
            P(f'p.{t}.m', hp['MASE'], 3)
        P(f'p.{t}.o', hp['OWA'], 3)
        if 'Total' in PU[k]:
            P(f'pt.{t}.o', PU[k]['Total']['OWA'], 3)
            P(f'pt.{t}.s', PU[k]['Total']['sMAPE'], 3)
P('pt.rnn.o', PU['RNN']['Total']['OWA'], 3)
for k in ('SES', 'Holt', 'Damped', 'Theta', 'ETS', 'ARIMA', 'Naive2'):
    V.int(f'ag.{TAG[k]}', MB['agree'][k])
V.int('r.nseas', MB['n_seasonal'])
_ns = MD['n'] - MB['n_seasonal']
V.raw('r.nonseastxt', 'one series is not' if _ns == 1 else f'{_ns} series are not')
V.int('r.expl.holt', MB['n_explosive']['Holt'])
V.int('r.expl.damped', MB['n_explosive']['Damped'])
V.int('r.explm.holt', MB['n_explosive_mine']['Holt'])
V.int('r.explm.damped', MB['n_explosive_mine']['Damped'])
P('r.gap.holt', MB['gap']['Holt'][0], 1)
EX = MB['example']
V.raw('ex.id', EX['id'])
V.int('ex.n', EX['n'])
P('ex.r24', EX['r24'], 3)
P('ex.r1', EX['r1'], 3)
P('ex.sum', EX['sum_r2'], 3)
P('ex.lim', EX['lim'], 3)
P('ex.simin', EX['si_min'], 3)
P('ex.simax', EX['si_max'], 3)
V.raw('ex.hmin', str(EX['h_min']))
V.raw('ex.hmax', str(EX['h_max']))
for k in ('Naive2', 'SES', 'Theta', 'Comb', 'ETS', 'ARIMA'):
    P(f'r.{TAG[k]}.h1', MB['h1'][k], 2)
    P(f'r.{TAG[k]}.h48', MB['h48'][k], 2)
# OWA worked example from the official totals of Theta and Naive2 (hourly)
P('w.owa.th', 0.5 * (PU['Theta']['Hourly']['sMAPE'] / PU['Naive2']['Hourly']['sMAPE']
                     + PU['Theta']['Hourly']['MASE'] / PU['Naive2']['Hourly']['MASE']), 3)
P('w.owa.r1', PU['Theta']['Hourly']['sMAPE'] / PU['Naive2']['Hourly']['sMAPE'], 4)
P('w.owa.r2', PU['Theta']['Hourly']['MASE'] / PU['Naive2']['Hourly']['MASE'], 4)

CP = N['competitions']
TOP = dict(zip(CP['names'], CP['owa']))
P('top.smyl', TOP['Smyl (hybrid ES-RNN)'], 3)
P('top.fforma', TOP['Montero-Manso et al. (FFORMA)'], 3)

ET = N['ets']
cnt = ET['counts']
V.int('e.nmod', len(cnt))
V.int('e.nonseas', sum(v for k, v in cnt.items() if k.endswith(',N)')))
V.int('e.seas', sum(v for k, v in cnt.items() if not k.endswith(',N)')))
V.int('e.damped', sum(v for k, v in cnt.items() if 'Ad' in k))
V.int('e.trend', sum(v for k, v in cnt.items() if k.split(',')[1] in ('A', 'Ad')))
V.int('e.merr', sum(v for k, v in cnt.items() if k.startswith('ETS(M')))
top_e = sorted(cnt.items(), key=lambda kv: -kv[1])
V.raw('e.top1', top_e[0][0])
V.int('e.top1n', top_e[0][1])
V.raw('e.top2', top_e[1][0])
V.int('e.top2n', top_e[1][1])
V.int('e.ann', cnt.get('ETS(A,N,N)', 0) + cnt.get('ETS(M,N,N)', 0))
EE = ET['example']
V.raw('ee.id', 'H330')
P('ee.sa', EE['ses_alpha'], 3)
P('ee.ha', EE['holt_alpha'], 3)
P('ee.hb', EE['holt_beta'], 4)
P('ee.da', EE['damp_alpha'], 3)
P('ee.db', EE['damp_beta'], 4)
P('ee.dphi', EE['damp_phi'], 3)
P('ee.as', EE['aicc_ses'], 1)
P('ee.ah', EE['aicc_holt'], 1)
P('ee.ad', EE['aicc_damp'], 1)
for k in ('SES', 'Holt', 'Damped'):
    P(f'e.h48.{k.lower()}', ET['h48'][k], 2)

AR = N['arima']
V.int('a.D1', AR['n_D1'])
V.int('a.d0', AR['n_d0'])
V.int('a.d1', AR['n_d1'])
V.int('a.sarma', AR['n_seasonal_ar_ma'])
P('a.share', 100 * AR['share_arima_better'], 1)
P('a.ratio', AR['median_ratio'], 3)
P('a.corr', AR['corr_log'], 3)
ta = list(AR['top'].items())
V.raw('a.top1', ta[0][0])
P('a.mpq', AR['median_pq'], 0)
V.int('a.top1n', ta[0][1])

TH = N['theta']
TS = TH['scores']
for k, t in [('Classic Theta (M4)', 'cl'), ('Standard Theta model', 'stm'), ('Optimised Theta (OTM)', 'otm'),
             ('Dynamic optimised Theta (DOTM)', 'dotm')]:
    P(f't.{t}.o', TS[k]['OWA'], 3)
    P(f't.{t}.s', TS[k]['sMAPE'], 3)
    P(f't.{t}.m', TS[k]['MASE'], 3)
V.raw('t.id', TH['example']['id'])
P('t.b', TH['example']['b'], 3)
P('t.a', TH['example']['a'], 1)
P('t.alpha', TH['example']['alpha'], 3)
V.raw('t.hb', f"{TH['hb_maxreldiff']:.0e}".replace('e-', '\\times 10^{-') + '}')

CB = N['comb']
V.int('c.n', CB['n_comb'])
P('c.all7', CB['all7'], 3)
P('c.shd', CB['ses_holt_damped'], 3)
P('c.eat', CB['ets_arima_theta'], 3)
V.raw('c.best', CB['best']['members'].replace('+', ', '))
P('c.besto', CB['best']['OWA'], 3)
P('c.share', 100 * CB['share_beats_best_single'], 1)
for k in ('1', '2', '4', '7'):
    P(f'c.med{k}', CB['median_by_k'][k], 3)
    P(f'c.max{k}', CB['max_by_k'][k], 3)
P('c.arima', CB['single']['ARIMA'], 3)

PZ = N['puzzle']
P('z.w', PZ['w_opt'], 3)
P('z.gain', PZ['gain_opt'], 1)
P('z.s2', PZ['s2'], 2)
P('z.rho', PZ['rho'], 1)
V.int('z.reps', PZ['reps'])
P('z.r10', 100 * (PZ['ratio']['10'] - 1), 1)
P('z.r20', 100 * (PZ['ratio']['20'] - 1), 1)
P('z.r500', 100 * (1 - PZ['ratio']['500']), 1)
V.raw('z.cross', str(PZ['cross']))

LD = N['load']
V.int('l.n', LD['n_origins'])
V.raw('l.first', date(LD['first']))
V.raw('l.last', date(LD['last']))
LT = {'Seasonal naive (24)': 'sn24', 'Seasonal naive (168)': 'sn168', 'Naive2 (m = 24)': 'n2a', 'SES (m = 24)': 'sesa',
      'Theta (m = 24)': 'tha', 'Comb (m = 24)': 'coa', 'Naive2 (m = 168)': 'n2b', 'SES (m = 168)': 'sesb',
      'Theta (m = 168)': 'thb', 'Comb (m = 168)': 'cob', 'ETS (m = 24)': 'ets', 'ARIMA (m = 24)': 'arima'}
for k, t in LT.items():
    P(f'l.{t}.mae', LD['mae_mw'][k], 0)
    P(f'l.{t}.mase', LD['table'][k]['MASE'], 3)
    P(f'l.{t}.smape', LD['table'][k]['sMAPE'], 2)
    P(f'l.{t}.gm', LD['gm_rel'][k], 3)
    P(f'l.{t}.h24', LD['h24'][k], 0)
    P(f'l.{t}.h1', LD['h1'][k], 0)
P('l.chg11', LD['chg11'], 1)
P('l.chg23', LD['chg23'], 1)

ML = N['ml']
MS = ML['scores']
for k, t in [('Local network', 'loc'), ('MLP (M4 benchmark)', 'mlp'), ('Theta', 'th'), ('ETS', 'ets'), ('ARIMA', 'ar'),
             ('Global, 10 series', 'g10'), ('Global, 50 series', 'g50'), ('Global, 100 series', 'g100'), ('Global, 200 series', 'g200'), ('Global, 414 series', 'g414')]:
    P(f'm.{t}', MS[k]['OWA'], 3)
V.int('m.npar', ML['n_par'])
V.int('m.nloc', ML['n_local_windows_700'])
V.int('m.nloc2', ML['n_local_windows_960'])
V.int('m.nwin', ML['n_windows']['414'])
V.int('m.nwin10', ML['n_windows']['10'])
V.raw('m.L', str(ML['L']))

W = N['worked']
WS = W['ses']
for i, v in enumerate(WS['levels']):
    P(f'ws.l{i + 1}', v, 3)
P('ws.f', WS['f'], 3)
for i, v in enumerate(WS['w']):
    P(f'ws.w{i}', v, 3)
WD = W['damped']
for h in ('1', '2', '5', '10', '48'):
    P(f'wd.{h}', WD['f'][h], 2)
P('wd.lim', WD['limit'], 1)
P('wd.holt', WD['holt10'], 1)
WT = W['theta']
P('wt.a', WT['a'], 2)
P('wt.b', WT['b'], 3)
for i in range(6):
    P(f'wt.l0{i + 1}', WT['line0'][i], 2)
    P(f'wt.l2{i + 1}', WT['line2'][i], 2)
P('wt.l07', WT['line0_7'], 2)
WB = W['bg']
P('wb.w', WB['w'], 3)
P('wb.vopt', WB['var_opt'], 3)
P('wb.veq', WB['var_eq'], 3)
WA = W['arima_space']
V.int('wa.orders', WA['orders'])
V.int('wa.const', WA['with_const'])

TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# OPENING
# =============================================================================
_bf, _bu, _bc = PH['granger']
EPI = (r'\begin{columns}[T,onlytextwidth]' '\n'
       r'\begin{column}{0.14\textwidth}\centering' '\n'
       r'\includegraphics[height=0.2\textheight]{' + _bf + '}\n'
       r'\end{column}' '\n'
       r'\begin{column}{0.82\textwidth}' '\n'
       r'\begin{quote}' '\n'
       r"{\small\itshape ``The main conclusion is that the composite set of forecasts can yield lower mean-square error than either of the original forecasts.''\par}" '\n'
       r'{\footnotesize\hfill --- \refBG, abstract, p.\ 451\par}' '\n'
       r'\end{quote}' '\n'
       r'\vspace{1mm}{\tiny\color{FooterGray}Clive W.\ J.\ Granger (1934--2009). \imgcredit{' + _bu + '}{' + _bc + r'}\par}' '\n'
       r'\end{column}' '\n'
       r'\end{columns}' '\n')
D.frame("Today's question", EPI + L(
    ('\\textbf{Question}: which forecast must AI beat?',
     ['a benchmark: a method, a specification and a score on public data',
      'it must run automatically on thousands of series']),
    ('Answer: the benchmarks of the M competitions',
     ['exponential smoothing, ARIMA, Theta and their combinations',
      'replicated on M4 Hourly with the specification of the competition']),
    ('Global ML models follow in Chapter 3', [])), 'footnotesize')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.25cm, minimum height=0.95cm}]
\node[box] (a) {\textbf{1. M}\\competitions};
\node[box, right=of a] (b) {\textbf{2. ETS}\\at scale};
\node[box, right=of b] (c) {\textbf{3. ARIMA}\\at scale};
\node[box, right=of c] (d) {\textbf{4. Theta}\\method};
\node[box, right=of d] (e) {\textbf{5. Combi-}\\\textbf{nations}};
\node[box, right=of e, fill=IDAred!10, draw=IDAred] (f) {\textbf{6. Case}\\M4 Hourly};
\node[box, right=of f] (g) {\textbf{7. ML}\\local fits};
\node[box, right=of g] (h) {\textbf{8. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, e/f, f/g, g/h} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('Evidence of the M competitions',
     ['what was compared, how it was scored, what was found']),
    ('Methods that won',
     ['exponential smoothing and ARIMA with automatic selection',
      'the Theta method and forecast combinations']),
    ('Replication and its limits',
     ['the M4 benchmark row on M4 Hourly',
      'the same benchmarks on the Romanian load',
      'why machine learning lost in M3 and M4 and won in M5'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('ARIMA models (TSA, Chapter 2)',
     ['ARMA($p, q$): $\\phi(B) y_t = c + \\theta(B)\\varepsilon_t$',
      '$B$: backshift operator, $B y_t = y_{t-1}$',
      'ARIMA($p, d, q$): ARMA after $d$ differences $(1 - B)^d y_t$']),
    ('Unit roots (TSA, Chapter 3)',
     ['ADF and KPSS tests for the number of differences']),
    ('Seasonality (TSA, Chapter 4)',
     ['seasonal period $m$: 24 for hourly data with a daily cycle',
      'seasonal differences $(1 - B^m) y_t$',
      'exponential smoothing and Holt--Winters as recursions'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Error measures (Chapter 1)',
     ['sMAPE: $\\frac{1}{h}\\sum_{j=1}^{h} 200|y_{n+j} - \\hat y_{n+j}|/(|y_{n+j}| + |\\hat y_{n+j}|)$',
      'MASE: MAE over the in-sample MAE of the seasonal naive']),
    ('Backtest protocol (Chapter 1)',
     ['origins fixed in advance, baselines, scaled measures',
      'geometric means of relative errors']),
    ('Likelihood and information criteria',
     ['maximum likelihood estimation',
      'AIC $= -2\\log L + 2k$, with $k$ estimated parameters'])), 'small')

F('Learning outcomes', L(
    ('Read the evidence of the M competitions',
     ['data, horizons and main findings',
      'measures: sMAPE, MASE, OWA, WRMSSE']),
    ('Write and estimate the benchmark models',
     ['ETS state space models and the damped trend',
      'seasonal ARIMA and the Theta method']),
    ('Explain automatic selection at scale',
     ['AICc over the ETS family',
      'the Hyndman--Khandakar algorithm for ARIMA']),
    ('Combine forecasts and explain the puzzle', []),
    ('Replicate a published benchmark exactly',
     ['the M4 benchmarks on M4 Hourly, then on the Romanian load'])))

F('Data used in this chapter', table(
    TB + 'p{4.0cm}' + TB + 'p{5.2cm}' + TB + 'p{2.4cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['M4 Hourly: @{d.n} series, 48 test hours each & M4 competition, official data and benchmark forecasts \\refMFR & case study',
     'Official M4 results by frequency & ``Evaluation and Ranks.xlsx\'\' of the M4 repository & evidence',
     'Electricity load, Romania (hourly), from 1 January 2023 & Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data & transfer to new data',
     'Two simulated forecasts with correlated errors & design of this chapter & combination puzzle'],
    size='footnotesize') + L(
    ('Public sources, no account or key', [])), 'footnotesize')

F('Reading and tools', L(
    ('Competitions',
     ['\\refHyn: a history of forecasting competitions',
      '\\refMFour: M4',
      '\\refMFive: M5']),
    ('Methods',
     ['\\refHKOS: exponential smoothing',
      '\\refHK: automatic ETS and ARIMA',
      '\\refWHLK: combinations',
      '\\refFPP, Chapters 8 and 9']),
    ('Code of the chapter',
     ['Python Quantlets: \\href{' + QLURL + '}{Quantlets/Ch\\_02}',
      'statsforecast: Python ports of \\texttt{ets} and \\texttt{auto.arima}',
      'lecture notebook: \\href{\\colaburl{notebooks/EN/chapter2_lecture_notebook.ipynb}}{open in Google Colab}'])), 'footnotesize')

# =============================================================================
# 1. THE M COMPETITIONS
# =============================================================================
D.section('The M competitions and empirical forecasting research')

F('Motivation and scope of the M competitions', L(
    ('Which methods are accurate on real data?',
     ['theory ranks methods under assumed models',
      'competitions rank them on held-out data',
      'the answer is a distribution of errors over many series']),
    ('From one series to thousands',
     ['Chapter 1 fixed the protocol for one series',
      'competitions apply the same protocol to thousands']),
    ('Content of the section',
     ['scale, design, error measures and findings'])))

chart('Scale of the M competitions', 'aits_ch2_competitions', 'AITS_ch2_m_competitions', [
    ('Series per competition (assets for M6)',
     ['labels: submitted methods or teams',
      'sources: \\refMH, \\refMOne, \\refMTwo, \\refMThree',
      'sources: \\refMFour, \\refMFiveI, \\refMSix'])],
    h='0.5\\textheight')

interp('the competition scale', [
    ('Three orders of magnitude in four decades',
     ['111 series in 1979, 3003 in M3, 100\\,000 in M4']),
    ('From methods to teams',
     ['M1 and M3: 24 methods, many run by the organisers',
      'M5: 5\\,507 teams on Kaggle \\refMFiveI']),
    ('M2 and M6 are small by design',
     ['M2: 29 series forecast in real time with company information',
      'M6: 100 financial assets forecast and traded in real time'])])

F('Forecasting accuracy before the M competitions', L(
    ('\\refNG',
     ['Box--Jenkins models, exponential smoothing and their combination']),
    ('\\refMH: 111 series',
     ['read before the Royal Statistical Society',
      'simple methods as accurate as Box--Jenkins models',
      'a critical discussion followed']),
    ('Reply to Priestley, quoted in \\refHyn',
     [quote('There is a fact that Professor Priestley must accept: empirical evidence is in disagreement with his theoretical arguments.', '')]),
    ('\\refHyn, abstract, p.\\ 7',
     [quote('Forecasting competitions are now so widespread that it is often forgotten how controversial they were when first held, and how influential they have been over the years.', '')])), 'footnotesize')

pframe('The M1 competition (1982)', [
    ('\\refMOne: 1001 series',
     ['24 methods, yearly, quarterly and monthly series',
      'horizons 6, 8 and 18',
      '111-series subsample for Box--Jenkins']),
    ('Organised by Makridakis at INSEAD',
     ['experts ran their own methods on the same series']),
    ('Conclusion on combinations (p.\\ 142)',
     [quote('Furthermore, combining the forecasts of a few methods improves overall forecasting accuracy over and above that of the individual forecasting methods used in the combining.', '')])],
    'insead', 'Courtyard of INSEAD, Fontainebleau', size='footnotesize', h='0.36\\textheight')

F('The M2 and M3 competitions', L(
    ('M2 \\refMTwo: 29 series in real time',
     ['23 series from four companies, 6 macroeconomic series',
      'forecasters could ask the companies for information']),
    ('M3 \\refMThree: 3003 series',
     ['645 yearly, 756 quarterly, 1428 monthly, 174 other',
      'horizons 6, 8, 18 and 8',
      '24 entries; best entry: Theta \\refAN, \\refHyn'.replace('; ', ', ')]),
    ('M3 became the reference data set',
     ['used to test new methods for two decades',
      'examples: \\refMSAa, \\refFPLPK'])), 'small')

pframe('The M4 competition (2018)', [
    ('\\refMFour: 100\\,000 series',
     ['61 methods: 49 submissions, 10 benchmarks',
      'plus ETS and ARIMA as standards \\refMFR']),
    ('Six frequencies',
     ['yearly 23\\,000, quarterly 24\\,000, monthly 48\\,000',
      'weekly 359, daily 4\\,227, hourly 414',
      'horizons 6, 8, 18, 13, 14 and 48']),
    ('Run from 1 January to 31 May 2018',
     ['University of Nicosia with the NTUA Forecasting and Strategy Unit']),
    ('Point forecasts and prediction intervals', [])],
    'nicosia', 'University of Nicosia, main entrance', size='footnotesize', h='0.44\\textheight')

pframe('The M5 competition (2020)', [
    ('\\refMFive: 42\\,840 Walmart sales series',
     ['3\\,049 products in 10 stores',
      'stores in California, Texas and Wisconsin',
      '12 aggregation levels; horizon 28 days'.replace('; ', ', ')]),
    ('Kaggle, March to June 2020',
     ['5\\,507 teams in the accuracy track \\refMFiveI',
      '892 teams in the uncertainty track']),
    ('Winning entry, \\refMFiveI',
     [quote('which was based on multiple direct and recursive LightGBM models.', '')])],
    'walmart', 'Walmart Supercenter, Yucca Valley, California', size='footnotesize', h='0.34\\textheight')

F('The M6 competition (2022--2023)', L(
    ('\\refMSix: forecasts and investments',
     ['February 2022 to February 2023, 12 monthly submissions',
      '50 S\\&P 500 stocks and 50 international exchange-traded funds']),
    ('Two scores',
     ['forecasts: ranked probability score of return quintiles',
      'decisions: a variant of the information ratio of the portfolio']),
    ('Low predictability of financial targets',
     ['the evaluation design matters more than the winners'])), 'small')

F('Design of the M competitions', table(
    'lrrll', '\\textbf{Competition} & \\textbf{Series} & \\textbf{Horizons} & \\textbf{Main measures} & \\textbf{Entries}',
    ['M1 (1982) & 1001 & 6, 8, 18 & MAPE, ranks, others & 24 methods',
     'M3 (2000) & 3003 & 6, 8, 18, 8 & sMAPE, others & 24 methods',
     'M4 (2018) & 100\\,000 & 6 to 48 & sMAPE, MASE, OWA & 61 methods',
     'M5 (2020) & 42\\,840 & 28 & WRMSSE & 5\\,507 teams',
     'M6 (2022) & 100 assets & monthly rounds & RPS, information ratio & 226 teams'],
    size='footnotesize') + L(
    ('Common rules',
     ['test data hidden until the submission deadline',
      'benchmarks published with code from M4 onwards'])), 'small')

F('Error measures of M4 (1/2)', L(
    ('Symmetric MAPE of one series',
     [Eq('\\mathrm{sMAPE} = \\frac{1}{h}\\sum_{j=1}^{h}\\frac{200\\,|y_{n+j} - \\hat y_{n+j}|}{|y_{n+j}| + |\\hat y_{n+j}|}'),
      '$n$: length of the training data',
      '$y_{n+j}$: test value; $\\hat y_{n+j}$: its forecast'.replace('; ', ', '),
      '$h$: horizon']),
    ('Mean absolute scaled error \\refHKsix',
     [Eq('\\mathrm{MASE} = \\frac{\\frac{1}{h}\\sum_{j=1}^{h}|y_{n+j} - \\hat y_{n+j}|}{\\frac{1}{n-m}\\sum_{t=m+1}^{n}|y_t - y_{t-m}|}'),
      '$m$: 1 yearly, 4 quarterly, 12 monthly, 24 hourly'])), 'small')

F('Error measures of M4 (2/2)', L(
    ('Overall weighted average (OWA)',
     [Eq('\\mathrm{OWA} = \\frac{1}{2}\\left(\\frac{\\overline{\\mathrm{sMAPE}}}{\\overline{\\mathrm{sMAPE}}_{\\mathrm{Naive2}}} + \\frac{\\overline{\\mathrm{MASE}}}{\\overline{\\mathrm{MASE}}_{\\mathrm{Naive2}}}\\right)'),
      'bars: means over all series and horizons',
      'Naive2: naive forecast of the seasonally adjusted series']),
    ('Reading the OWA',
     ['average improvement over Naive2 in two measures',
      'OWA $< 1$: better than Naive2']),
    ('A ratio of means',
     ['computed once from the totals',
      'a few series with large errors move the totals'])), 'small')

F('Worked example: OWA of Theta on M4 Hourly', L(
    ('Official totals, 414 series, 48 horizons',
     ['Theta: sMAPE @{p.theta.s}, MASE @{p.theta.m}',
      'Naive2: sMAPE @{p.naive2.s}, MASE @{p.naive2.m}']),
    ('Two ratios',
     [Eq('\\frac{@{p.theta.s}}{@{p.naive2.s}} = @{w.owa.r1}, \\qquad \\frac{@{p.theta.m}}{@{p.naive2.m}} = @{w.owa.r2}')]),
    ('Their average',
     [Eq('\\mathrm{OWA}_{\\mathrm{Theta}} = \\tfrac12\\left(@{w.owa.r1} + @{w.owa.r2}\\right) = @{w.owa.th}'),
      'better in sMAPE, worse in MASE',
      'on hourly data Theta does not beat Naive2'])), 'small')

F('Weighted scaled error of M5 (WRMSSE)', L(
    ('RMSSE of series $i$ \\refMFive',
     [Eq('\\mathrm{RMSSE}_i = \\left(\\frac{\\frac{1}{h}\\sum_{j=1}^{h}(y_{i,n+j} - \\hat y_{i,n+j})^2}{\\frac{1}{n-1}\\sum_{t=2}^{n}(y_{i,t} - y_{i,t-1})^2}\\right)^{1/2}'),
      'denominator: in-sample MSE of the one-step naive forecast',
      'counted from the first non-zero sale']),
    ('Weighted over the 42\\,840 series',
     [Eq('\\mathrm{WRMSSE} = \\sum_{i=1}^{42\\,840} w_i\\,\\mathrm{RMSSE}_i, \\qquad \\sum_i w_i = 1'),
      '$w_i$: dollar sales of series $i$ in the last 28 training days',
      'every one of the 12 levels weighs the same']),
    ('Squared errors target the mean of sales', [])), 'footnotesize')

chart('Official M4 results of leading submissions and benchmarks', 'aits_ch2_m4_published', 'AITS_ch2_m_competitions', [
    ('OWA over all 100\\,000 series',
     ['sources: \\refMFR, \\refMFour',
      'red: the three best submissions',
      'blue: statistical benchmarks; purple: ML benchmarks'.replace('; ', ', ')])],
    h='0.6\\textheight')

interp('the M4 results', [
    ('The winner was a hybrid',
     ['\\refSmyl: exponential smoothing with a global recurrent network',
      'OWA of the winner: @{top.smyl}']),
    ('Second: FFORMA \\refMMAT',
     ['a learned combination of nine methods, OWA @{top.fforma}']),
    ('Statistical benchmarks close behind',
     ['Theta @{pt.theta.o}, Comb @{pt.comb.o}, Damped @{pt.damped.o}']),
    ('ML benchmarks worse than Naive2',
     ['MLP @{pt.mlp.o}, RNN @{pt.rnn.o}'])])

F('Main findings of the M competitions (1/2)', L(
    ('Simple methods are hard to beat',
     ['\\refMOne, p.\\ 112, summarising earlier studies:',
      quote('(c) More complex or statistically sophisticated methods are not necessarily more accurate than simpler methods.', '')]),
    ('Combinations rank high',
     ['\\refMFourA, abstract, p.\\ 802:',
      quote('Out Of the 17 most accurate methods, 12 were ``combinations\'\' of mostly statistical approaches.', '')]),
    ('Rankings depend on the measure',
     ['the order of the methods changes between measures and horizons'])), 'footnotesize')

F('Main findings of the M competitions (2/2)', L(
    ('M4: pure machine learning lost',
     ['\\refMFourA, abstract, p.\\ 802:',
      quote('The six pure ML methods performed poorly, with none of them being more accurate than the combination benchmark and only one being more accurate than Na\\"ive2.', '')]),
    ('M4: the best method was a hybrid',
     ['statistical preprocessing of each series',
      'a neural network trained across series \\refSmyl']),
    ('M5: machine learning won',
     ['gradient-boosted trees (LightGBM) \\refMFiveI',
      'many related series, calendar and price inputs, a hierarchy'])), 'footnotesize')

qa([('Does the M4 ranking choose a company\'s method?', ['a ranking of 61 methods on 100\\,000 series'])],
   [('Only for similar series',
     ['M4 series: positive, mostly business and macro data',
      'given lengths and frequencies']),
    ('Only under the competition measure',
     ['OWA averages sMAPE and MASE',
      'a decision may need a quantile or a cost (Chapter 1)']),
    ('The benchmarks transfer, the ranking may not',
     ['re-run them with the protocol of Chapter 1',
      'Section 6 does this for the Romanian load'])])

recap('the M competitions', [
    ('Claims tested on held-out data', []),
    ('M4 scores: sMAPE, MASE and OWA',
     ['M5: weighted RMSSE over a sales hierarchy']),
    ('Combinations and simple methods ranked high', []),
    ('Pure ML lost in M4 and won in M5', []),
    ('Next: exponential smoothing at scale', [])])

# =============================================================================
# 2. EXPONENTIAL SMOOTHING AT SCALE
# =============================================================================
D.section('Exponential smoothing at scale')

F('Motivation and scope of exponential smoothing at scale', L(
    ('One method per series, for thousands',
     ['no analyst inspects each series',
      'selection must be automatic and reproducible']),
    ('Four of the M4 benchmarks',
     ['SES, Holt, Damped and ETS']),
    ('Content of the section',
     ['forms selected on M4 Hourly, then the methods',
      'state space models and selection by AICc'])))

chart('ETS forms selected by AICc on M4 Hourly', 'aits_ch2_ets_selected', 'AITS_ch2_ets_arima', [
    ('Automatic ETS, period 24, @{d.n} series',
     ['ETS(error, trend, seasonality), defined on the next slides',
      'A additive, M multiplicative, Ad additive damped, N none'])])

interp('the selected forms', [
    ('@{e.nmod} different forms selected',
     ['most frequent: @{e.top1}, @{e.top1n} series',
      'second: @{e.top2}, @{e.top2n} series']),
    ('Seasonality dropped on @{e.nonseas} series',
     ['@{e.ann} series get a flat forecast, ETS(A,N,N) or ETS(M,N,N)',
      '@{r.nseas} of @{d.n} series pass the seasonality test of Section 6']),
    ('Other components',
     ['trend in @{e.trend} series, damped in @{e.damped}',
      'multiplicative error in @{e.merr} series'])])

pframe('Exponential smoothing in history', [
    ('Robert G.\\ Brown, US Navy',
     ['spare-parts inventories',
      'book of 1959 \\refGaB']),
    ('Charles C.\\ Holt (1957)',
     ['ONR Memorandum 52, Carnegie Institute of Technology',
      'reprinted as \\refHolt']),
    ('Peter R.\\ Winters (1960)',
     ['\\refWin: the Holt--Winters method']),
    ('Statistical foundation',
     ['\\refMuth: SES optimal for a random walk plus noise',
      '\\refOKS, \\refHKSG: state space models'])],
    'carnegie', 'Hamerschlag Hall of the former Carnegie Institute of Technology, now Carnegie Mellon University', size='footnotesize', h='0.36\\textheight')

F('Simple exponential smoothing (SES)', L(
    ('Level corrected by a share of the error',
     [Eq('\\ell_t = \\alpha y_t + (1 - \\alpha)\\ell_{t-1} = \\ell_{t-1} + \\alpha e_t, \\qquad \\hat y_{t+h|t} = \\ell_t'),
      '$\\ell_t$: level',
      '$\\alpha \\in (0, 1)$: smoothing parameter',
      '$e_t = y_t - \\ell_{t-1}$: one-step error']),
    ('Weighted average of the past',
     [Eq('\\ell_t = \\sum_{j=0}^{t-1}\\alpha(1 - \\alpha)^j y_{t-j} + (1 - \\alpha)^t \\ell_0'),
      '$\\ell_0$: initial level, estimated with $\\alpha$']),
    ('Limits of $\\alpha$',
     ['$\\alpha \\to 1$: the naive forecast',
      '$\\alpha \\to 0$: the initial level for ever'])), 'footnotesize')

F('Worked example: SES recursion', L(
    ('Data and parameters',
     ['$y = (10, 12, 11, 13, 12, 14)$, $\\alpha = 0.3$, $\\ell_0 = 10$']),
    ('Levels',
     [Eq('\\ell_1 = 0.3 \\cdot 10 + 0.7 \\cdot 10 = @{ws.l1}, \\quad \\ell_2 = 0.3 \\cdot 12 + 0.7 \\cdot @{ws.l1} = @{ws.l2}'),
      '$\\ell_3 = $ @{ws.l3}, $\\ell_4 = $ @{ws.l4}, $\\ell_5 = $ @{ws.l5}, $\\ell_6 = $ @{ws.l6}']),
    ('Forecast for every horizon', [Eq('\\hat y_{6+h|6} = \\ell_6 = @{ws.f}, \\qquad h = 1, 2, \\dots')]),
    ('Weights of the last four observations',
     ['@{ws.w0}, @{ws.w1}, @{ws.w2}, @{ws.w3}: $\\alpha(1 - \\alpha)^j$'])), 'small')

F('Holt\'s linear trend method', L(
    ('Level and slope, each smoothed',
     [Eq('\\ell_t = \\alpha y_t + (1 - \\alpha)(\\ell_{t-1} + b_{t-1})'),
      Eq('b_t = \\beta^*(\\ell_t - \\ell_{t-1}) + (1 - \\beta^*) b_{t-1}'),
      '$b_t$: slope',
      '$\\beta^* \\in (0, 1)$: smoothing parameter of the slope']),
    ('Forecast: a straight line', [Eq('\\hat y_{t+h|t} = \\ell_t + h\\,b_t')]),
    ('Risk at long horizons',
     ['the last slope is extrapolated for all horizons'])), 'small')

F('Damped trend', L(
    ('\\refGM: slope multiplied by $\\phi$',
     [Eq('\\ell_t = \\alpha y_t + (1 - \\alpha)(\\ell_{t-1} + \\phi b_{t-1}), \\qquad b_t = \\beta^*(\\ell_t - \\ell_{t-1}) + (1 - \\beta^*)\\phi b_{t-1}'),
      '$\\phi \\in (0, 1)$: damping parameter',
      'R and statsforecast restrict it to $[0.8, 0.98]$']),
    ('Forecast function',
     [Eq('\\hat y_{t+h|t} = \\ell_t + (\\phi + \\phi^2 + \\dots + \\phi^h)\\,b_t \\;\\longrightarrow\\; \\ell_t + \\frac{\\phi}{1 - \\phi}b_t \\quad (h \\to \\infty)'),
      '$\\phi = 1$: Holt',
      '$\\phi = 0$: SES']),
    ('\\refGM, abstract, p.\\ 1237', [quote('This paper develops an exponential smoothing model designed to damp erratic trends.', '')])), 'footnotesize')

F('Worked example: damped trend forecasts', L(
    ('Final states and damping',
     ['$\\ell_n = 100$, $b_n = 2$, $\\phi = 0.9$']),
    ('Forecasts',
     [Eq('\\hat y_{n+1} = 100 + 0.9 \\cdot 2 = @{wd.1}, \\qquad \\hat y_{n+2} = 100 + (0.9 + 0.81) \\cdot 2 = @{wd.2}'),
      '$h = 5$: @{wd.5}',
      '$h = 10$: @{wd.10}',
      '$h = 48$: @{wd.48}']),
    ('Limit and comparison',
     ['long-run level $100 + 2 \\cdot 0.9/0.1 = $ @{wd.lim}',
      'Holt at $h = 10$: $100 + 20 = $ @{wd.holt}'])), 'small')

F('Holt--Winters seasonal methods', L(
    ('Additive seasonality, period $m$',
     [Eq('\\ell_t = \\alpha(y_t - s_{t-m}) + (1 - \\alpha)(\\ell_{t-1} + b_{t-1})'),
      Eq('s_t = \\gamma(y_t - \\ell_{t-1} - b_{t-1}) + (1 - \\gamma)s_{t-m}'),
      '$s_t$: seasonal component',
      '$\\gamma$: its smoothing parameter']),
    ('Forecast', [Eq('\\hat y_{t+h|t} = \\ell_t + h b_t + s_{t+h-m(k+1)}, \\qquad k = \\lfloor (h-1)/m \\rfloor')]),
    ('Multiplicative version \\refWin',
     ['$y_t/s_{t-m}$ in place of $y_t - s_{t-m}$',
      'seasonal swings proportional to the level'])), 'footnotesize')

F('The ETS taxonomy', table(
    'llll', '\\textbf{Trend} & \\textbf{Seasonal N} & \\textbf{Seasonal A} & \\textbf{Seasonal M}',
    ['N (none) & (N,N): SES & (N,A) & (N,M)',
     'A (additive) & (A,N): Holt & (A,A): additive Holt--Winters & (A,M): Holt--Winters',
     'Ad (additive damped) & (Ad,N): damped trend & (Ad,A) & (Ad,M)',
     'M (multiplicative) & (M,N) & (M,A) & (M,M)',
     'Md (multiplicative damped) & (Md,N) & (Md,A) & (Md,M)'],
    size='scriptsize') + L(
    ('30 state space models',
     ['15 methods $\\times$ 2 error types (A, M) \\refHK, \\refHKOS',
      'example: ETS(A,Ad,N), the damped trend with additive errors',
      'a likelihood for each model makes them comparable'])), 'small')

F('State space form of ETS (1/2)', L(
    ('ETS(A,N,N): SES with additive errors',
     [Eq('y_t = \\ell_{t-1} + \\varepsilon_t, \\qquad \\ell_t = \\ell_{t-1} + \\alpha\\varepsilon_t, \\qquad \\varepsilon_t \\sim \\mathrm{NID}(0, \\sigma^2)'),
      'one source of error drives both equations \\refOKS']),
    ('ETS(A,Ad,N): damped trend',
     [Eq('y_t = \\ell_{t-1} + \\phi b_{t-1} + \\varepsilon_t, \\quad \\ell_t = \\ell_{t-1} + \\phi b_{t-1} + \\alpha\\varepsilon_t, \\quad b_t = \\phi b_{t-1} + \\beta\\varepsilon_t'),
      '$\\beta = \\alpha\\beta^*$: slope parameter of the state space form'])), 'small')

F('State space form of ETS (2/2)', L(
    ('ETS(M,A,M): multiplicative error and season',
     [Eq('y_t = (\\ell_{t-1} + b_{t-1})s_{t-m}(1 + \\varepsilon_t)'),
      Eq('\\ell_t = (\\ell_{t-1} + b_{t-1})(1 + \\alpha\\varepsilon_t), \\quad b_t = b_{t-1} + \\beta(\\ell_{t-1} + b_{t-1})\\varepsilon_t, \\quad s_t = s_{t-m}(1 + \\gamma\\varepsilon_t)'),
      '$\\varepsilon_t$: relative error',
      'point forecasts of the multiplicative Holt--Winters method']),
    ('Same point forecasts, different distributions',
     ['additive and multiplicative errors give different likelihoods',
      'and different prediction intervals'])), 'small')

F('Estimation by maximum likelihood', L(
    ('Criterion \\refHK, Section 2.4',
     [Eq('L^*(\\theta, x_0) = n\\log\\Big(\\sum_{t=1}^{n}\\varepsilon_t^2\\Big) + 2\\sum_{t=1}^{n}\\log|r(x_{t-1})|'),
      '$\\theta$: parameters; $x_0$: initial states'.replace('; ', ', '),
      '$x_t$: state vector (level, slope, seasonal states)',
      '$r(x_{t-1}) = 1$ for additive errors',
      '$r(x_{t-1})$: one-step forecast for multiplicative errors']),
    ('Parameter space',
     ['$0 < \\alpha < 1$, $0 < \\beta < \\alpha$, $0 < \\gamma < 1 - \\alpha$, $0 < \\phi < 1$',
      'seasonal states sum to 0 (additive) or to $m$ (multiplicative)'])), 'footnotesize')

pframe('Information criteria', [
    ('Akaike\'s criterion and its correction',
     [Eq('\\mathrm{AIC} = -2\\log L + 2k, \\qquad \\mathrm{AICc} = \\mathrm{AIC} + \\frac{2k(k + 1)}{n - k - 1}'),
      Eq('\\mathrm{BIC} = \\mathrm{AIC} + k(\\log n - 2)'),
      '$\\log L$: maximised log-likelihood',
      '$k$: parameters, initial states and error variance',
      '$n$: observations',
      'sources: \\refAIC; AICc: \\refHT'.replace('; ', ', ')]),
    ('Estimated out-of-sample loss',
     ['$m = 24$ adds 24 initial states and $\\gamma$'])],
    'akaike', 'Hirotugu Akaike (1927--2009)', size='footnotesize', h='0.42\\textheight', wl='0.64', wr='0.32')

F('Automatic ETS selection', L(
    ('Algorithm of \\refHKSG, \\refHK',
     ['fit every admissible model by maximum likelihood',
      'choose the smallest AICc and forecast with that model']),
    ('Models excluded',
     ['additive errors with multiplicative trend or season',
      'the model (M,M,A), numerically unstable',
      'multiplicative models for data that are not positive']),
    ('Local selection',
     ['one model per series, chosen on that series only'])), 'small')

chart('SES, Holt and damped-trend forecasts of one hourly series', 'aits_ch2_ses_holt_damped', 'AITS_ch2_ets_arima', [
    ('Series @{ee.id}, seasonally adjusted', ['forecasts for 48 hours'])])

interp('the three trend forecasts', [
    ('Estimated parameters',
     ['SES: $\\alpha = $ @{ee.sa}',
      'Holt: $\\alpha = $ @{ee.ha}, $\\beta = $ @{ee.hb}',
      'damped: $\\alpha = $ @{ee.da}, $\\beta = $ @{ee.db}, $\\phi = $ @{ee.dphi}']),
    ('AICc: @{ee.as}, @{ee.ah}, @{ee.ad}',
     ['the slope and $\\phi$ must pay for themselves']),
    ('All 414 series, sMAPE at $h = 48$',
     ['SES @{e.h48.ses}, Holt @{e.h48.holt}, damped @{e.h48.damped}',
      'damping protects the long horizon'])])

F('Evidence on the damped trend', L(
    ('\\refGaB, abstract, p.\\ 637',
     [quote('Regrettably, there has been little progress in the identification and selection of exponential smoothing methods. The research in this area is best described as inconclusive, and it is still difficult to beat the application of a damped trend to every time series.', '')]),
    ('M4, all 100\\,000 series (official OWA)',
     ['Damped @{pt.damped.o}, Holt @{pt.holt.o}, SES @{pt.ses.o}']),
    ('M4 Hourly (official OWA)',
     ['Damped @{p.damped.o}, Holt @{p.holt.o}',
      'an undamped trend over 48 hours is costly'])), 'footnotesize')

qa([('Why does AICc drop the season?', ['@{r.nseas} of @{d.n} series pass the test of Section 6', 'AICc drops seasonality on @{e.nonseas} of them'])],
   [('24 more initial states to estimate',
     ['the penalty $2k$ grows by about 50']),
    ('A harder numerical search',
     ['25 or more parameters found by numerical search',
      'a poor optimum of the seasonal model loses to a simple model']),
    ('Remedies',
     ['seasonal adjustment first (Section 6)',
      'models with fewer seasonal parameters'])])

recap('exponential smoothing at scale', [
    ('Recursions with state space models behind them',
     ['SES, Holt, damped trend, Holt--Winters']),
    ('30 ETS models chosen by AICc',
     ['automatic and local to each series']),
    ('The damped trend is the robust default', []),
    ('Next: ARIMA, the other automatic family', [])])

# =============================================================================
# 3. ARIMA AT SCALE
# =============================================================================
D.section('ARIMA at scale')

F('Motivation and scope of ARIMA at scale', L(
    ('The Box--Jenkins cycle without an analyst',
     ['identification by ACF plots does not scale to 100\\,000 series']),
    ('ETS and ARIMA overlap',
     ['every linear ETS model is an ARIMA model \\refHK',
      'the nonlinear ETS models have no ARIMA form']),
    ('Content of the section',
     ['orders chosen on M4 Hourly, seasonal ARIMA',
      'unit-root tests and the stepwise search'])))

chart('Seasonal ARIMA orders selected on M4 Hourly', 'aits_ch2_arima_orders', 'AITS_ch2_ets_arima', [
    ('Ten most frequent orders $(p, d, q)(P, D, Q)_{24}$',
     ['chosen by the Hyndman--Khandakar algorithm'])])

interp('the selected orders', [
    ('Seasonal differencing almost everywhere',
     ['$D = 1$ for @{a.D1} of @{d.n} series',
      'seasonal AR or MA terms in @{a.sarma} series']),
    ('Few ordinary differences',
     ['$d = 0$ for @{a.d0} series, $d = 1$ for @{a.d1}']),
    ('Most frequent: @{a.top1}',
     ['@{a.top1n} series',
      'low orders dominate: median $p + q$ equal to @{a.mpq}'])])

pframe('The Box--Jenkins cycle', [
    ('Four steps',
     ['identification, estimation, diagnostic checks, forecasting',
      'Box and Jenkins (1970); TSA, Chapter 3'.replace('; ', ', ')]),
    ('Identification by eye',
     ['autocorrelation plots of the differenced series',
      'partial autocorrelation plots']),
    ('Automatic versions replace the eye',
     ['unit-root tests for the differences',
      'information criteria for the orders'])],
    'box', 'George E.\\ P.\\ Box (1919--2013)', h='0.46\\textheight')

F('Seasonal ARIMA model', L(
    ('ARIMA$(p, d, q)(P, D, Q)_m$',
     [Eq('\\phi(B)\\Phi(B^m)(1 - B)^d(1 - B^m)^D y_t = c + \\theta(B)\\Theta(B^m)\\varepsilon_t'),
      '$\\phi, \\theta$: polynomials of degree $p, q$',
      '$\\Phi, \\Theta$: polynomials of degree $P, Q$ in $B^m$',
      '$d, D$: ordinary and seasonal differences',
      '$c$: constant',
      '$\\varepsilon_t$: white noise']),
    ('Example: ARIMA$(1,0,0)(0,1,1)_{24}$',
     [Eq('(1 - \\phi_1 B)(y_t - y_{t-24}) = (1 + \\Theta_1 B^{24})\\varepsilon_t')])), 'small')

F('Choosing the number of differences', L(
    ('$d$: successive KPSS tests \\refKPSS',
     [Eq('\\eta = \\frac{1}{n^2\\hat\\sigma^2_\\infty}\\sum_{t=1}^{n} S_t^2, \\qquad S_t = \\sum_{s=1}^{t}\\hat u_s'),
      '$\\hat u_s$: deviations from the mean',
      '$\\hat\\sigma^2_\\infty$: long-run variance',
      '$H_0$: stationarity',
      'difference while $H_0$ is rejected at 5\\%, at most $d = 2$']),
    ('$D \\in \\{0, 1\\}$: seasonal unit-root test',
     ['\\refHK: an extended Canova--Hansen test \\refCH',
      'later software: the OCSB test \\refOCSB',
      'or the strength of the seasonal component'])), 'footnotesize')

F('Stepwise search of Hyndman and Khandakar', L(
    ('Step 1: four starting models',
     ['\\refHK, Section 3.2',
      'ARIMA$(2,d,2)(1,D,1)$, $(0,d,0)(0,D,0)$',
      'ARIMA$(1,d,0)(1,D,0)$, $(0,d,1)(0,D,1)$',
      'with a constant if $d + D \\le 1$']),
    ('Step 2: up to 13 neighbours',
     ['one of $p, q, P, Q$ changed by $\\pm 1$',
      '$p$ and $q$ together, $P$ and $Q$ together',
      'constant on or off',
      'move while a neighbour improves the criterion']),
    ('Constraints',
     ['$p, q \\le 5$ and $P, Q \\le 2$',
      'roots near the unit circle rejected (modulus below 1.001)'])), 'footnotesize')

F('Criterion and size of the search', L(
    ('Corrected AIC for ARIMA',
     [Eq('\\mathrm{AICc} = -2\\log L + 2K + \\frac{2K(K + 1)}{n - K - 1}, \\qquad K = p + q + P + Q + k'),
      '$k = 1$ with a constant, 0 otherwise',
      'the paper uses AIC, the software AICc']),
    ('Worked example: size of the model space',
     ['$p, q \\le 5$, $P, Q \\le 2$, $p + q + P + Q \\le 5$: @{wa.orders} orders',
      'with or without a constant: @{wa.const} models for given $d, D$',
      'the stepwise search visits only a small part of them']),
    ('Approximation for long seasonal series',
     ['conditional sum of squares during the search',
      'exact likelihood for the final model'])), 'footnotesize')

chart('ETS against ARIMA on the M4 hourly series', 'aits_ch2_ets_arima', 'AITS_ch2_ets_arima', [
    ('sMAPE of each series, 48 test hours',
     ['logarithmic axes; below the line ARIMA is better'.replace('; ', ', ')])],
    h='0.58\\textheight')

interp('ETS against ARIMA', [
    ('ARIMA better on @{a.share}\\% of series',
     ['median ratio of sMAPE (ARIMA/ETS): @{a.ratio}']),
    ('Strongly related errors',
     ['correlation of log sMAPE: @{a.corr}',
      'hard series are hard for both']),
    ('Totals on M4 Hourly',
     ['OWA: ARIMA @{r.arima.o}, ETS @{r.ets.o}',
      'the seasonal difference copies the daily profile'])])

recap('ARIMA at scale', [
    ('Tests choose $d$ and $D$', []),
    ('AICc chooses the orders', []),
    ('A stepwise search keeps it feasible', []),
    ('Seasonal differencing wins on hourly data', []),
    ('Next: Theta, a method without selection', [])])

# =============================================================================
# 4. THE THETA METHOD
# =============================================================================
D.section('The Theta method')

F('Motivation and scope of the Theta method', L(
    ('Why did a fixed method win M3?',
     ['Theta has one smoothing parameter and a fixed structure',
      'ETS and ARIMA select among many models']),
    ('Content of the section',
     ['theta lines and the M3 implementation',
      'Theta as SES with drift',
      'optimised and dynamic versions'])))

chart('Theta lines of one hourly series', 'aits_ch2_theta_lines', 'AITS_ch2_theta', [
    ('Series @{t.id}, seasonally adjusted, last ten days',
     ['Theta forecast for 48 hours'])])

interp('the theta lines', [
    ('Theta line 0: the least-squares line',
     ['slope @{t.b} per hour, the long-run trend']),
    ('Theta line 2: twice the series minus the line',
     ['it doubles the local curvature',
      'SES ($\\alpha = $ @{t.alpha}) extrapolates it as a flat line']),
    ('Average of a trend and a level',
     ['the forecast slope is half the slope of line 0'])])

pframe('The theta line', [
    ('\\refAN: scaled second differences',
     [Eq('\\nabla^2 Z_t(\\theta) = \\theta\\,\\nabla^2 y_t, \\qquad t = 3, \\dots, n'),
      '$\\nabla^2 y_t = y_t - 2y_{t-1} + y_{t-2}$',
      '$Z_1, Z_2$ minimise $\\sum_t (y_t - Z_t(\\theta))^2$']),
    ('Solution \\refHB',
     [Eq('Z_t(\\theta) = \\theta y_t + (1 - \\theta)(A_n + B_n t)'),
      '$A_n, B_n$: least-squares line of $y$ on $t$']),
    ('\\refAN, abstract, p.\\ 521',
     [quote('The proposed method decomposes the original time series into two or more different Theta-lines.', '')])],
    'ntua', 'National Technical University of Athens, Zografou campus', size='footnotesize', h='0.36\\textheight')

F('The Theta method of M3 and M4', L(
    ('Steps \\refAN, M4 code \\refMFR',
     ['1. seasonality test at lag $m$ (90\\% level)',
      '2. if seasonal: divide by multiplicative indices',
      '3. theta line 0: extrapolate the least-squares line',
      '4. theta line 2: $Z_t(2) = 2y_t - (A_n + B_n t)$, extrapolated by SES',
      '5. average the two extrapolations with weights 1/2',
      '6. multiply by the seasonal indices']),
    ('Combination identity',
     [Eq('\\tfrac12 Z_t(0) + \\tfrac12 Z_t(2) = y_t'),
      'the two lines decompose the data exactly'])), 'small')

F('Worked example: theta lines of a short series', L(
    ('Data and line',
     ['$y = (20, 23, 22, 26, 25, 28)$, $t = 1, \\dots, 6$',
      'least squares: $A_n = $ @{wt.a}, $B_n = $ @{wt.b}']),
    ('Theta line 0',
     ['@{wt.l01}, @{wt.l02}, @{wt.l03}, @{wt.l04}, @{wt.l05}, @{wt.l06}',
      'extrapolated to $t = 7$: @{wt.l07}']),
    ('Theta line 2 $= 2y_t - Z_t(0)$',
     ['@{wt.l21}, @{wt.l22}, @{wt.l23}, @{wt.l24}, @{wt.l25}, @{wt.l26}',
      'deviations from the trend doubled',
      'SES of this line gives the level part'])), 'small')

F('Theta as SES with drift', L(
    ('Forecast function of \\refHB',
     [Eq('\\hat y_{n+h|n} = \\tilde y_{n+h|n} + \\tfrac12 \\hat b_0\\left(h - 1 + \\frac{1}{\\alpha} - \\frac{(1 - \\alpha)^n}{\\alpha}\\right)'),
      '$\\tilde y_{n+h|n}$: SES forecast of $y$ with parameter $\\alpha$',
      '$\\hat b_0$: slope $B_n$ of the least-squares line',
      'large $n$: a constant drift $\\hat b_0/2$ per step']),
    ('SES with drift, ARIMA(0,1,1) with drift',
     [Eq('y_t = \\ell_{t-1} + b + \\varepsilon_t, \\qquad \\ell_t = \\ell_{t-1} + b + \\alpha\\varepsilon_t')]),
    ('\\refHB, abstract, p.\\ 287',
     [quote('We show that the method can be expressed much more simply; furthermore we show that the forecasts obtained are equivalent to simple exponential smoothing with drift.', '')])), 'footnotesize')

F('Optimised and dynamic Theta models', L(
    ('OTM \\refFPLPK, Section 3.1',
     [Eq('y_t = \\mu_t + \\varepsilon_t, \\quad \\mu_t = \\ell_{t-1} + \\left(1 - \\tfrac1\\theta\\right)\\left[(1 - \\alpha)^{t-1}A_n + \\tfrac{1 - (1 - \\alpha)^t}{\\alpha}B_n\\right], \\quad \\ell_t = \\alpha y_t + (1 - \\alpha)\\ell_{t-1}'),
      '$\\theta \\ge 1$ estimated with $\\alpha$ and $\\ell_0$',
      '$\\theta = 2$: the standard Theta model (STM)']),
    ('DOTM, Section 3.2',
     ['$A_n, B_n$ replaced by $A_{t-1}, B_{t-1}$',
      'least-squares coefficients updated with each observation',
      'on M3: lowest sMAPE and MASE of the family (Table 4)'])), 'footnotesize')

chart('Theta variants on M4 Hourly', 'aits_ch2_theta_variants', 'AITS_ch2_theta', [
    ('sMAPE and MASE relative to Naive2, @{d.n} series',
     ['the same seasonal adjustment for all variants'])])

interp('the Theta variants', [
    ('Classic Theta of M4: OWA @{t.cl.o}',
     ['STM: @{t.stm.o}, the same method in state space form']),
    ('Optimising $\\theta$ helps a little',
     ['OTM @{t.otm.o}, DOTM @{t.dotm.o}']),
    ('Far from ARIMA on hourly data',
     ['ARIMA @{r.arima.o}',
      'fixed seasonal indices miss changing daily profiles']),
    ('SES with drift on every series',
     ['largest relative difference $@{t.hb}$, rounding error'])])

recap('the Theta method', [
    ('A least-squares line and a smoothed level', []),
    ('SES with half the slope as drift \\refHB', []),
    ('Optimised and dynamic versions \\refFPLPK', []),
    ('Next: combinations of methods', [])])

# =============================================================================
# 5. FORECAST COMBINATIONS
# =============================================================================
D.section('Forecast combinations')

F('Motivation and scope of forecast combinations', L(
    ('Why does averaging forecasts work?',
     ['combinations ranked high in every M competition',
      'Theta averages two extrapolations',
      'Comb averages SES, Holt and Damped']),
    ('How should the weights be chosen?',
     ['optimal weights, estimated weights, equal weights']),
    ('Content of the section',
     ['combinations on M4 Hourly, optimal weights',
      'the combination puzzle and FFORMA'])))

chart('Equal-weight combinations on M4 Hourly', 'aits_ch2_comb_size', 'AITS_ch2_combinations', [
    ('All @{c.n} subsets of seven methods, equal weights',
     ['SES, Holt, Damped, Theta, ETS, ARIMA, seasonal naive',
      'OWA over @{d.n} series by number of members'])])

interp('the combinations', [
    ('Fewer bad outcomes',
     ['largest OWA, single methods: @{c.max1}',
      'largest OWA, pairs: @{c.max2}',
      'largest OWA, four methods: @{c.max4}']),
    ('Better median',
     ['@{c.med1} for one method, @{c.med2} for two, @{c.med7} for seven']),
    ('The best single method is hard to beat',
     ['only @{c.share}\\% of combinations beat ARIMA (@{c.arima})',
      'best: @{c.best}, OWA @{c.besto}']),
    ('Comb of M4: @{c.shd}',
     ['similar members, little diversification'])], size='footnotesize')

pframe('Combination of forecasts', [
    ('\\refBG',
     ['two forecasts of airline passenger data',
      'weights from the past errors of the two forecasts']),
    ('Their conclusion (abstract, p.\\ 451)',
     [quote('The main conclusion is that the composite set of forecasts can yield lower mean-square error than either of the original forecasts.', '')]),
    ('Twenty years later, \\refGra',
     [quote('The combination of forecasts is a simple, pragmatic and sensible way to possibly produce better forecasts.', '')]),
    ('Reviews: \\refClem, \\refWHLK', [])],
    'granger', 'Clive W.\\ J.\\ Granger (1934--2009)', size='footnotesize', h='0.44\\textheight')

F('Optimal weights for two forecasts', L(
    ('Two unbiased forecasts',
     [Eq('\\hat y_c = w\\,\\hat y_1 + (1 - w)\\,\\hat y_2, \\qquad \\mathrm{Var}(e_c) = w^2\\sigma_1^2 + (1 - w)^2\\sigma_2^2 + 2w(1 - w)\\rho\\sigma_1\\sigma_2'),
      '$\\sigma_1, \\sigma_2$: error standard deviations',
      '$\\rho$: error correlation']),
    ('Minimiser',
     [Eq('w^* = \\frac{\\sigma_2^2 - \\rho\\sigma_1\\sigma_2}{\\sigma_1^2 + \\sigma_2^2 - 2\\rho\\sigma_1\\sigma_2}'),
      'the better forecast gets more weight',
      '$w^* = 1/2$ if $\\sigma_1 = \\sigma_2$',
      'gain over the better forecast unless $\\rho \\ge \\sigma_1/\\sigma_2$ ($\\sigma_1 \\le \\sigma_2$)'])), 'small')

F('Worked example: two-forecast weights', L(
    ('$\\sigma_1 = 2$, $\\sigma_2 = 3$, $\\rho = 0.3$',
     [Eq('w^* = \\frac{9 - 0.3 \\cdot 6}{4 + 9 - 2 \\cdot 0.3 \\cdot 6} = \\frac{7.2}{9.4} = @{wb.w}')]),
    ('Error variances',
     ['forecast 1 alone: 4',
      'forecast 2 alone: 9',
      'optimal combination: @{wb.vopt}',
      'equal weights: @{wb.veq}']),
    ('Reading',
     ['the optimal combination beats the better forecast',
      'equal weights do not, here'])), 'small')

F('Weights for many forecasts', L(
    ('$K$ forecasts, error covariance $\\Sigma$',
     [Eq('w^* = \\frac{\\Sigma^{-1}\\iota}{\\iota\'\\Sigma^{-1}\\iota}, \\qquad \\mathrm{Var}(e_c) = \\frac{1}{\\iota\'\\Sigma^{-1}\\iota}'),
      '$\\iota$: vector of ones',
      'weights sum to one \\refCMVW']),
    ('Regression weights \\refGR',
     [Eq('y_t = \\beta_0 + \\sum_{k=1}^{K}\\beta_k\\hat y_{k,t} + u_t'),
      'least squares on past forecasts',
      'free weights and an intercept correct biases']),
    ('$K(K+1)/2$ second moments to estimate', [])), 'small')

F('The forecast combination puzzle', L(
    ('Definition: \\refSWa, abstract, p.\\ 331',
     [quote('This article presents a formal explanation of the forecast combination puzzle, that simple combinations of point forecasts are repeatedly found to outperform sophisticated weighted combinations in empirical applications.', '')]),
    ('Origin of the term: \\refSWb', ['as attributed by \\refWHLK']),
    ('Estimation error of the weights',
     ['\\refSWa: finite-sample error offsets the optimal gain',
      '\\refCMVW: estimated weights are random',
      'the combination becomes biased and more variable'])), 'footnotesize')

F('Sampling variability of estimated weights', L(
    ('Weight from past errors \\refCMVW',
     [Eq('\\hat w = \\frac{\\hat\\sigma_2^2 - \\hat\\sigma_{12}}{\\hat\\sigma_1^2 + \\hat\\sigma_2^2 - 2\\hat\\sigma_{12}}, \\qquad \\hat\\sigma_{12} = \\frac1T\\sum_{t=1}^{T}e_{1,t}e_{2,t}'),
      '$T$: number of past errors',
      '$\\hat\\sigma_k^2$: sample error variances']),
    ('Weight independent of the new errors',
     [Eq('\\mathbb{E}\\,e_c^2 = \\mathrm{Var}(e_c)\\big|_{w = \\mathbb{E}\\hat w} + \\mathrm{Var}(\\hat w)\\,\\mathbb{E}(e_1 - e_2)^2'),
      'second term: the price of estimation',
      'it falls like $1/T$']),
    ('Equal weights pay no such price',
     ['they win when $w^*$ is near $1/2$ and $T$ is small'])), 'small')

chart('Estimated and equal combination weights', 'aits_ch2_puzzle', 'AITS_ch2_combinations', [
    ('Simulation of two unbiased forecasts',
     ['$\\sigma_1 = 1$, $\\sigma_2 = $ @{z.s2}, $\\rho = $ @{z.rho}, @{z.reps} replications per $T$',
      'expected squared error relative to equal weights'])])

interp('the combination puzzle', [
    ('Optimal weight @{z.w}',
     ['only @{z.gain}\\% better than equal weights']),
    ('Few past errors: the estimate loses',
     ['@{z.r10}\\% worse than equal weights with $T = 10$',
      '@{z.r20}\\% worse with $T = 20$']),
    ('From $T = $ @{z.cross} the estimate wins',
     ['$T = 500$: @{z.r500}\\% better than equal weights',
      'the true optimal weight gives @{z.gain}\\%']),
    ('Same price for short local fits',
     ['every parameter estimated on one short series (Section 7)'])])

F('The Comb benchmark of M4', L(
    ('Average of three smoothing methods',
     [Eq('\\hat y^{\\mathrm{Comb}}_{n+h} = \\tfrac13\\left(\\hat y^{\\mathrm{SES}}_{n+h} + \\hat y^{\\mathrm{Holt}}_{n+h} + \\hat y^{\\mathrm{Damped}}_{n+h}\\right)'),
      'all three on the seasonally adjusted series',
      'then reseasonalised']),
    ('All 100\\,000 series (official OWA)',
     ['Comb @{pt.comb.o}',
      'SES @{pt.ses.o}, Holt @{pt.holt.o}, Damped @{pt.damped.o}']),
    ('M4 Hourly (official OWA)',
     ['Comb @{p.comb.o}',
      'it inherits the explosive Holt trends (Section 6)'])), 'small')

pframe('Feature-based forecast model averaging (FFORMA)', [
    ('\\refMMAT: learned weights',
     ['nine methods, incl.\\ Theta, ARIMA, ETS, TBATS',
      '42 features per series: trend, seasonality, entropy']),
    ('Gradient-boosted trees \\refChen',
     [Eq('w_m(f_n) = \\frac{e^{p_m(f_n)}}{\\sum_{j=1}^{9}e^{p_j(f_n)}}, \\qquad \\bar L_n = \\sum_{m=1}^{9} w_m(f_n)\\,L_{nm}'),
      '$f_n$: features of series $n$',
      '$p_m$: tree output for method $m$',
      '$L_{nm}$: OWA contribution of method $m$']),
    ('Second in M4, OWA @{top.fforma}',
     ['meta-learner across series, local base methods'])],
    'monash', 'Monash University, Clayton campus', size='scriptsize', h='0.3\\textheight')

recap('forecast combinations', [
    ('Combinations limit the risk of a bad choice', []),
    ('Optimal weights must be estimated', []),
    ('Estimation error explains the puzzle', []),
    ('FFORMA learns weights across series', []),
    ('Next: the M4 benchmarks, replicated', [])])

# =============================================================================
# 6. CASE STUDY: THE M4 BENCHMARKS ON M4 HOURLY
# =============================================================================
D.section('Case study: the M4 benchmarks on M4 Hourly')

F('Motivation and scope of the case study', L(
    ('Can the M4 benchmark row be reproduced?',
     ['specification: \\refMGuide, ``The Benchmarks\'\', pp.\\ 6--7',
      'code: ``Benchmarks and Evaluation.R\'\' \\refMFR',
      'reference: official results of \\refMFour']),
    ('Why the hourly series',
     ['414 series, 48 horizons, a strong daily cycle',
      'the frequency of the Romanian load']),
    ('Content of the section',
     ['data, test, decomposition, benchmarks, scores',
      'then the Romanian load'])))

chart('The hourly series of M4', 'aits_ch2_m4_hourly', 'AITS_ch2_m4_replication', [
    ('Two of the @{d.n} series',
     ['last two weeks of training data and the 48 test hours'])],
    h='0.55\\textheight')

interp('the M4 hourly data', [
    ('@{d.n} series, category ``Other\'\'',
     ['@{d.n700} with @{d.min} training hours',
      '@{d.n960} with @{d.max} training hours',
      '48 test hours each']),
    ('Daily cycles of different shapes and levels',
     ['some series also show weekly patterns and trends']),
    ('Positive values',
     ['sMAPE and multiplicative models are defined'])])

F('Specification (1/3): the seasonality test', L(
    ('90\\% test at lag $m$ \\refMGuide',
     [Eq('\\text{seasonal} \\iff |r_m| > 1.645\\,\\sqrt{\\frac{1 + 2\\sum_{k=1}^{m-1} r_k^2}{n}}'),
      '$r_k$: sample autocorrelation at lag $k$',
      '$m = 24$; $n$: length of the series'.replace('; ', ', '),
      'bound: Bartlett variance of $r_m$ under an MA($m - 1$) null',
      'also \\refFPLPK, Section 2.1']),
    ('Series shorter than $3m$: not seasonal', []),
    ('Worked example: @{ex.id}, $n = $ @{ex.n}',
     ['$r_1 = $ @{ex.r1}, $\\sum_{k<24} r_k^2 = $ @{ex.sum}',
      'critical limit @{ex.lim}, $r_{24} = $ @{ex.r24}: seasonal'])), 'footnotesize')

chart('Seasonality test on the M4 hourly series', 'aits_ch2_seasonality_test', 'AITS_ch2_m4_replication', [
    ('One point per series', ['$|r_{24}|$ against its critical limit'])])

interp('the seasonality test', [
    ('@{r.nseas} of @{d.n} series seasonal', ['@{r.nonseastxt}']),
    ('Most series far above the limit',
     ['the daily cycle dominates the autocorrelations']),
    ('The test decides the pipeline',
     ['seasonal series are decomposed',
      'all benchmarks except Naive1 and sNaive use the adjusted series'])])

F('Specification (2/3): classical decomposition', L(
    ('Trend: centred $2 \\times 24$ moving average',
     [Eq('T_t = \\frac{1}{24}\\left(\\tfrac12 y_{t-12} + y_{t-11} + \\dots + y_{t+11} + \\tfrac12 y_{t+12}\\right)')]),
    ('Seasonal indices by position',
     [Eq('\\bar s_j = \\operatorname{mean}\\{y_t/T_t : t \\equiv j \\bmod 24\\}, \\qquad s_j = \\frac{\\bar s_j}{\\frac{1}{24}\\sum_{i=1}^{24}\\bar s_i}'),
      '$j = 1, \\dots, 24$: position in the daily cycle']),
    ('Adjustment and reseasonalisation',
     ['adjusted series: $y_t/s_{j(t)}$',
      'forecasts multiplied by the last 24 indices',
      'indices repeated over the 48 hours'])), 'small')

chart('Classical decomposition of one hourly series', 'aits_ch2_decomposition', 'AITS_ch2_m4_replication', [
    ('Series @{ex.id}, last week of training data',
     ['moving-average trend, adjusted series, 24 seasonal indices'])],
    h='0.52\\textheight')

interp('the decomposition', [
    ('Indices from @{ex.simin} to @{ex.simax}',
     ['minimum at position @{ex.hmin}, maximum at @{ex.hmax}',
      'positions counted from the first observation']),
    ('Smooth but not flat adjusted series',
     ['extrapolated by Naive2, SES, Holt, Damped and Theta']),
    ('One fixed profile',
     ['weekdays and weekends share the same 24 indices'])])

F('Specification (3/3): the benchmarks', table(
    'll', '\\textbf{Benchmark} & \\textbf{Forecast (adjusted series $x_t = y_t/s_{j(t)}$)}',
    ['Naive1 & $y_n$ (raw series)',
     'sNaive & $y_{n+h-24\\lceil h/24\\rceil}$ (raw series)',
     'Naive2 & $x_n$, reseasonalised',
     'SES, Holt, Damped & ETS(A,N,N), ETS(A,A,N), ETS(A,Ad,N), optimised initial states',
     'Theta & the classic Theta method (Section 4); negative forecasts set to zero',
     'Comb & average of SES, Holt and Damped',
     'ETS, ARIMA & automatic selection on the raw series (standards of comparison)',
     'MLP & 3 lags of the adjusted, detrended series; 6 linear hidden units'],
    size='scriptsize') + L(
    ('Scores',
     ['sMAPE and MASE ($m = 24$) per series, then averaged',
      'OWA from the totals'])), 'small')

F('Replicated and official M4 Hourly results', table(
    'lrrrrrr', '& \\multicolumn{3}{c}{\\textbf{Replication}} & \\multicolumn{3}{c}{\\textbf{Official}} \\\\\n\\textbf{Method} & sMAPE & MASE & OWA & sMAPE & MASE & OWA',
    ['Naive1 & @{r.naive1.s} & @{r.naive1.m} & @{r.naive1.o} & @{p.naive1.s} & @{p.naive1.m} & @{p.naive1.o}',
     'sNaive & @{r.snaive.s} & @{r.snaive.m} & @{r.snaive.o} & @{p.snaive.s} & @{p.snaive.m} & @{p.snaive.o}',
     'Naive2 & @{r.naive2.s} & @{r.naive2.m} & @{r.naive2.o} & @{p.naive2.s} & @{p.naive2.m} & @{p.naive2.o}',
     'SES & @{r.ses.s} & @{r.ses.m} & @{r.ses.o} & @{p.ses.s} & @{p.ses.m} & @{p.ses.o}',
     'Holt & @{r.holt.s} & @{r.holt.m} & @{r.holt.o} & @{p.holt.s} & @{p.holt.m} & @{p.holt.o}',
     'Damped & @{r.damped.s} & @{r.damped.m} & @{r.damped.o} & @{p.damped.s} & @{p.damped.m} & @{p.damped.o}',
     'Theta & @{r.theta.s} & @{r.theta.m} & @{r.theta.o} & @{p.theta.s} & @{p.theta.m} & @{p.theta.o}',
     'Comb & @{r.comb.s} & @{r.comb.m} & @{r.comb.o} & @{p.comb.s} & @{p.comb.m} & @{p.comb.o}',
     'ETS & @{r.ets.s} & @{r.ets.m} & @{r.ets.o} & @{p.ets.s} & @{p.ets.m} & @{p.ets.o}',
     'ARIMA & @{r.arima.s} & @{r.arima.m} & @{r.arima.o} & @{p.arima.s} & @{p.arima.m} & @{p.arima.o}',
     'MLP & @{r.mlp.s} & @{r.mlp.m} & @{r.mlp.o} & @{p.mlp.s} & -- & @{p.mlp.o}'],
    size='scriptsize') + L(
    ('Official values \\refMFR',
     ['sheet ``Point Forecasts-Frequency\'\'',
      'ETS and ARIMA from the official forecasts'])), 'footnotesize')

chart('OWA of the replicated and official M4 Hourly benchmarks', 'aits_ch2_m4_replication', 'AITS_ch2_m4_replication', [
    ('OWA relative to Naive2', ['@{d.n} hourly series'])])

interp('the replication (1/2)', [
    ('Exact where nothing is optimised',
     ['Naive1, sNaive and Naive2 match the official totals']),
    ('SES and Theta agree series by series',
     ['within 1\\% of the official forecasts on @{ag.ses} (SES) series',
      'and on @{ag.theta} (Theta) of @{d.n} series',
      'Theta: OWA @{r.theta.o} against @{p.theta.o}']),
    ('The seasonal naive beats all smoothing',
     ['OWA @{r.snaive.o}',
      'copying yesterday beats a fixed multiplicative profile'])])

interp('the replication (2/2)', [
    ('Holt and Damped differ',
     ['agreement on @{ag.holt} (Holt) and @{ag.damped} (Damped) series',
      'official MASE above 10: @{r.expl.holt} series (Holt), @{r.expl.damped} (Damped)',
      'replication: @{r.explm.holt} and @{r.explm.damped} series']),
    ('Same model, different optimum',
     ['trend parameters come from a numerical search',
      'many official fits extrapolate a steep slope',
      'largest gap in MASE for one series: @{r.gap.holt}']),
    ('ETS and ARIMA close in total',
     ['OWA here: @{r.ets.o} and @{r.arima.o}',
      'officially: @{p.ets.o} and @{p.arima.o}'])], size='footnotesize')

F('M4 benchmarks on the Romanian load', L(
    ('Protocol of Chapter 1',
     ['issued at 12:00 for the 24 hours of the next day',
      'horizons of 13 to 36 hours after the last observation',
      '@{l.n} forecast days, one in five, @{l.first} to @{l.last}',
      'window: the last 28 days (672 hours), refitted every time']),
    ('Methods',
     ['baselines: seasonal naive with lags 24 and 168',
      'M4 benchmarks with $m = 24$, the M4 hourly rule',
      'M4 benchmarks with $m = 168$, one week',
      'automatic ETS and ARIMA with $m = 24$']),
    ('Measures',
     ['MAE, sMAPE, MASE (seasonal naive, $m = 24$, 364 days before issue)',
      'geometric mean of relative MAE against lag 168'])), 'small')

chart('M4 benchmarks on the Romanian hourly load', 'aits_ch2_load_bench', 'AITS_ch2_load', [
    ('MASE of day-ahead forecasts', ['@{l.n} forecast days, @{l.first} to @{l.last}'])], h='0.62\\textheight')

interp('the load benchmarks', [
    ('No M4 benchmark beats the weekly naive',
     ['seasonal naive (168): MASE @{l.sn168.mase}, MAE @{l.sn168.mae} MW',
      'closest: ARIMA, MASE @{l.arima.mase}, MAE @{l.arima.mae} MW',
      'Theta: MASE @{l.tha.mase} with $m = 24$, @{l.thb.mase} with $m = 168$']),
    ('The level comes from the 11:00 value',
     ['Naive2, SES and Theta start from the last deseasonalised value',
      'mean day-to-day change at 11:00: @{l.chg11}\\%',
      'at 23:00: @{l.chg23}\\%']),
    ('Automatic ETS fails here',
     ['MASE @{l.ets.mase}',
      'AICc chooses non-seasonal forms, as on M4 Hourly'])], size='footnotesize')

chart('Day-ahead errors by hour on the Romanian load', 'aits_ch2_load_horizon', 'AITS_ch2_load', [
    ('MAE by hour of the target day', ['issued at 12:00 of the previous day, @{l.n} forecast days'])])

interp('the load horizons', [
    ('The level methods are poor at every hour',
     ['00:00: Theta ($m = 168$) @{l.thb.h1} MW, seasonal naive (168) @{l.sn168.h1} MW',
      '23:00: Theta ($m = 168$) @{l.thb.h24} MW, seasonal naive (168) @{l.sn168.h24} MW']),
    ('Copies of observed hours do best early',
     ['00:00: seasonal naive (24) @{l.sn24.h1} MW, ARIMA @{l.arima.h1} MW',
      'the hours before noon of day $d-1$ are already observed']),
    ('The issue time belongs to the specification',
     ['M4 forecasts start right after the last observation',
      'day-ahead bids are due around noon of the previous day'])])

recap('the case study', [
    ('The M4 row is reproducible',
     ['exactly for the naive methods',
      'series by series for SES and Theta']),
    ('Trend estimation is fragile',
     ['Holt and Damped depend on the optimiser']),
    ('Romanian load: the weekly naive is not beaten', []),
    ('Next: why the ML benchmarks lost', [])])

# =============================================================================
# 7. WHY MACHINE LEARNING ONCE LOST
# =============================================================================
D.section('Early results of machine learning in forecasting competitions')

F('Motivation and scope of the machine-learning results', L(
    ('Why did ML lose in M3 and M4 and win in M5?',
     ['one model class, fitted locally or globally',
      'the M4 MLP benchmark: a local network on three lags']),
    ('Content of the section',
     ['local and global networks on M4 Hourly',
      'four reasons and the link to Chapter 3'])))

chart('Local and global neural networks on M4 Hourly', 'aits_ch2_ml_local_global', 'AITS_ch2_ml_local_global', [
    ('One network architecture',
     ['input: @{m.L} past hours divided by their mean; 48 outputs'.replace('; ', ', '),
      'one hidden layer of 256 units, average of five random starts',
      'local: one network per series; global: one for $k$ series'.replace('; ', ', ')])],
    h='0.5\\textheight')

interp('local and global networks', [
    ('Local network',
     ['OWA @{m.loc}: better than the M4 MLP (@{m.mlp})',
      'worse than ARIMA (@{m.ar})']),
    ('Global network improves with more series',
     ['OWA @{m.g10} with 10 series, @{m.g50} with 50',
      'OWA @{m.g200} with 200, @{m.g414} with all @{d.n}',
      'from 50 series on it beats the local networks']),
    ('Same architecture, different data',
     ['@{m.nloc} training windows for a series of 700 hours',
      '@{m.nwin} windows for the global network',
      '@{m.npar} weights in the network'])], size='footnotesize')

F('Evidence before M4', L(
    ('\\refMSAa',
     ['1045 monthly M3 series, horizon 18',
      'eight statistical against ten ML methods',
      'ML: MLP, Bayesian NN, RBF, kernel, $k$-NN, CART, SVR, GP, RNN, LSTM']),
    ('Abstract of the paper',
     [quote('After comparing the post-sample accuracy of popular ML methods with that of eight traditional statistical ones, we found that the former are dominated across both accuracy measures used and for all forecasting horizons examined.', '')]),
    ('Earlier competitions',
     ['NN3, for neural networks \\refCHN',
      'the tourism competition \\refAHSW'])), 'footnotesize')

F('Small samples per series', L(
    ('Training windows of one series',
     [Eq('N_{\\mathrm{win}} = n - L - H + 1'),
      '$n$: length; $L$: input length; $H$: horizon'.replace('; ', ', '),
      '$n = 700$, $L = 168$, $H = 48$: @{m.nloc} windows',
      '$n = 960$: @{m.nloc2} windows']),
    ('Weights of the network',
     [Eq('k = (L + 1)\\,u + (u + 1)\\,H'),
      '$u$: hidden units',
      '$u = 256$: @{m.npar} weights, far more than windows']),
    ('Hourly series are long by M4 standards',
     ['minimum lengths 13 (yearly), 16 (quarterly), 42 (monthly)',
      'minimum length 700 (hourly) \\refMGuide'])), 'footnotesize')

F('Local fitting and overfitting', L(
    ('Error of a fitted forecast at a new point',
     [Eq('\\mathbb{E}(y - \\hat f)^2 = \\sigma^2 + \\left(f - \\mathbb{E}\\hat f\\right)^2 + \\mathrm{Var}(\\hat f)'),
      '$f$: best predictor',
      '$\\sigma^2$: noise variance',
      'then the squared bias and the variance of the estimate']),
    ('Flexible local models: high variance',
     ['few windows make the variance term dominate',
      'averaging five starts reduces it only partly']),
    ('Statistical benchmarks: few parameters',
     ['SES has two',
      'a small bias costs less than a large variance'])), 'small')

F('Absence of cross-learning', L(
    ('Global model (Chapter 1)',
     [Eq('\\hat\\theta = \\arg\\min_\\theta \\sum_{i=1}^{N}\\sum_{t} L\\left(\\frac{y_{i,t+1:t+H}}{s_{i,t}}, f\\Big(\\frac{y_{i,t-L+1:t}}{s_{i,t}}; \\theta\\Big)\\right)'),
      '$s_{i,t}$: scale of series $i$ at origin $t$, the mean of the inputs',
      '$N$: number of series']),
    ('Patterns shared across series',
     ['\\refMMH: a global model can match any local models',
      'evidence: \\refSSMA, \\refJan']),
    ('The M4 winner and M5',
     ['\\refSmyl: global network, local states',
      'M5: global LightGBM models'])), 'footnotesize')

F('Statistical and machine-learning methods', L(
    ('\\refMSAa, Section 5',
     [quote('Knowing that a certain sophisticated method is not as accurate as a much simpler one is upsetting from a scientific point of view as the former requires a great deal of academic expertise and ample computer time to be applied.', '')]),
    ('After M5',
     ['the evidence points to local fitting, not to the method class',
      'ML wins with many related series and exogenous inputs']),
    ('Chapter 3',
     ['global models, features and gradient boosting'])), 'footnotesize')

recap('early results of machine learning', [
    ('Local ML: many weights, few windows', []),
    ('Global ML: one model learns from all series', []),
    ('ARIMA still leads a simple global network', ['better architectures: Chapters 6--8']),
    ('Next: AI assistants for such questions', [])])

# =============================================================================
# 8. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('When does a benchmark row transfer?',
     ['the M4 row depends on the seasonal period',
      'it also depends on the optimiser and the measure',
      'Romanian load: no M4 benchmark beats the weekly seasonal naive']),
    ('What an answer requires',
     ['the exact specification, re-run under a fixed protocol',
      'an AI assistant speeds up the coding',
      'the human checks the specification'])))

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``List papers replicating the M4 benchmarks on hourly data.\'\'',
      'every DOI is checked on Crossref']),
    ('Hypothesis and code',
     ['prompt: ``Translate Theta.classic of the M4 code into Python.\'\'',
      'prompt: ``Test that Theta equals SES with drift on simulated series.\'\'']),
    ('Robustness and critique',
     ['prompt: ``Which ets settings in forecast 8.2 differ from statsforecast?\'\'']),
    ('Report',
     ['numbers come from the code',
      'references come from Crossref'])), 'footnotesize')

F('Checks by the researcher', L(
    ('The specification, line by line',
     ['seasonality test, decomposition, reseasonalisation',
      'truncation of negative forecasts']),
    ('The scores',
     ['OWA from mean sMAPE and mean MASE',
      'MASE scale on training data, with the period of the frequency']),
    ('The reference values',
     ['official results and forecasts',
      'not numbers remembered by the assistant'])))

F('Exercise: verification of an AI assistant\'s summary of M4', L(
    ('Constructed example',
     ['``Holt is a strong benchmark on M4 Hourly and Comb improves on it.\'\'']),
    ('Official results, OWA on M4 Hourly',
     ['Holt @{p.holt.o}, Comb @{p.comb.o}',
      'Naive2 1.000, seasonal naive @{p.snaive.o}',
      'both statements are false for the hourly series']),
    ('Replication',
     ['replicated Holt: @{r.holt.o}',
      'official Holt: explosive trends on @{r.expl.holt} series',
      'the summary ignores the optimiser'])), 'small')

F('Project idea', L(
    ('Replicate an M4 benchmark row',
     ['exact specification from the M4 code',
      'official numbers as reference',
      'then a new data set under the AITS protocol']),
    ('Doctoral extension',
     ['a test choosing between periods 24 and 168, calibrated by simulation',
      'or Theta with two seasonal periods against ARIMA and a global network']),
    ('Data',
     ['M4 (official repository)',
      'Romanian load and prices (Energy-Charts)'])))

F('Key takeaways', L(
    ('The M competitions are the experiments',
     ['sMAPE, MASE and OWA; WRMSSE in M5'.replace('; ', ', ')]),
    ('ETS and ARIMA select a model by AICc', []),
    ('Theta and combinations need no selection', []),
    ('Equal weights are hard to beat', []),
    ('A benchmark transfers with its specification',
     ['Romanian load, issued at 12:00: the weekly naive stays the best']),
    ('Local ML lacked data per series',
     ['global models are the subject of Chapter 3'])))

D.references(bib(), per=13)
D.write(V)
