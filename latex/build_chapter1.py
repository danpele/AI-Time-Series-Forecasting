r"""
build_chapter1.py -- Chapter 1 of AITS (lecture): forecasting workflow, baselines and validation
================================================================================================
Every number @{key} comes from Quantlets/Ch_01/ch1_numbers.json (generate_all_charts.py); none is typed by hand.
Slide style: tools/HOUSE_RULES.md, "Slide style" (short level-1 claims, details in level-2 bullets, a formula with
defined symbols for every method, chart right after each section opening, plain noun-phrase titles).
Output: EN/Courses/chapter1_forecasting_workflow_baselines_validation.tex
Run:
  python3 Quantlets/Ch_01/generate_all_charts.py
  python3 latex/build_chapter1.py && python3 latex/aits_build.py compile 1
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo           # noqa: E402
from ch1_common import REFS, QLURL, bib, load, date, month        # noqa: E402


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
            while subs and isinstance(subs[0], Eq):          # a formula right under its level-1 bullet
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
    'fitzroy': ('ch1_fitzroy.jpg', C + 'Robert_Fitzroy.jpg', 'Photo: Charles Hemus (c.\\ 1910); public domain; Wikimedia Commons'),
    'richardson': ('ch1_richardson.png', C + 'Lewis_Fry_Richardson.png', 'Photo: NOAA; public domain; Wikimedia Commons'),
    'box': ('ch1_box.jpg', C + 'GeorgeEPBox_(cropped).jpg', 'Photo: DavidMCEddy (2011); CC BY-SA 3.0; Wikimedia Commons'),
    'granger': ('ch1_granger.jpg', C + 'Clive_Granger_by_Olaf_Storbeck.jpg', 'Photo: Olaf Storbeck (2008); CC BY-SA 2.0; Wikimedia Commons'),
    'gauss': ('ch1_gauss.jpg', C + 'Carl_Friedrich_Gauss_1840_by_Jensen.jpg', 'Portrait: Christian Albrecht Jensen (1840); public domain; Wikimedia Commons'),
    'laplace': ('ch1_laplace.jpg', C + 'Pierre-Simon_Laplace.jpg', 'Portrait: Paulin Guérin (1838); public domain; Wikimedia Commons'),
    'pylon': ('ch1_pylon_predelus.jpg', C + 'Delta_pylon_Pasul_Predelu\\%C8\\%99_RO_2018_-_1.jpg', 'Photo: Drprv (2018); CC BY-SA 3.0; Wikimedia Commons'),
    'ford': ('ch1_ford_assembly_1913.jpg', C + 'Ford_assembly_line_-_1913.jpg', 'Photo: unknown author (1913); public domain; Wikimedia Commons'),
}


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.60', wr='0.36', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


D = Deck(1, 'lecture', refs=REFS)

# =============================================================================
# NUMBERS
# =============================================================================
N = load()
V = Values()
P = V.put


O = N['overview']
V.int('o.days', O['n_days'])
V.int('o.hours', O['n_hours'])
V.raw('o.first', date(O['first']))
V.raw('o.last', date(O['last']))
P('o.mean', O['mean'], 2)
P('o.max', O['max'], 2)
P('o.min', O['min'], 2)
V.raw('o.maxt', date(O['max_time']) + ', ' + O['max_time'][11:16])
V.raw('o.mint', date(O['min_time']) + ', ' + O['min_time'][11:16])
P('o.peak', O['peak_wd'], 2)
P('o.trough', O['trough_wd'], 2)
P('o.sun', 100 * (1 - O['ratio_sun_wd']), 0)
P('o.acf1', O['acf1'], 2)
P('o.acf24', O['acf24'], 2)
P('o.acf168', O['acf168'], 2)
V.int('o.hol', O['n_hol'])
P('o.y23', O['yearly']['2023'], 2)
P('o.y26', O['yearly']['2026'], 2)

W = N['week']
V.int('w.weeks', W['n_weeks'])
for d in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']:
    P('w.' + d[:3].lower(), W['dow_mean'][d], 2)
    P('w.' + d[:3].lower() + '.rel', W['dow_rel'][d], 1, sign=True)
P('w.wd', W['wd_mean'], 2)
P('w.hol', W['hol_mean'], 2)
P('w.hol.rel', W['hol_rel'], 1, sign=True)
P('w.max', W['how_max'], 2)
V.raw('w.maxat', W['how_max_at'])
P('w.min', W['how_min'], 2)
V.raw('w.minat', W['how_min_at'])

A = N['acf']
V.int('a.n', A['n'])
P('a.ybar', A['ybar'], 3)
P('a.g0', A['g0'], 3)
P('a.g24', A['g24'], 3)
P('a.g168', A['g168'], 3)
for lag in ('1', '2', '6', '12', '24', '48', '167', '168', '169', '336', '504'):
    P('a.r' + lag, A['r'][lag], 2)
for lag in ('1', '24', '168', '336'):
    P('a.d' + lag, A['rd'][lag], 2, sign=True)
P('a.b', A['bound'], 3)

M = N['multistep']
V.int('ms.n', M['n_origins'])
V.raw('ms.first', date(M['first']))
V.raw('ms.last', date(M['last']))
for k, t in [('Recursive', 'rec'), ('Direct', 'dir'), ('Seasonal naive (168)', 'sn')]:
    P(f'ms.{t}.mae', M['mae'][k], 0)
    P(f'ms.{t}.mase', M['mase'][k], 3)
    P(f'ms.{t}.h1', M['h1'][k], 0)
    P(f'ms.{t}.h24', M['h24'][k], 0)
V.int('ms.nb', M['n_better_direct'])

B = N['baselines']
V.int('b.n', B['n_origins'])
V.raw('b.first', date(B['first']))
V.raw('b.last', date(B['last']))
BK = [('Mean', 'mean'), ('Naive', 'naive'), ('Drift', 'drift'), ('Seasonal naive (24)', 'sn24'),
      ('Seasonal naive (168)', 'sn168')]
for k, t in BK:
    P(f'b.{t}.mae', 1000 * B['table'][k]['MAE'], 0)
    P(f'b.{t}.rmse', 1000 * B['table'][k]['RMSE'], 0)
    P(f'b.{t}.mape', B['table'][k]['MAPE'], 2)
    P(f'b.{t}.smape', B['table'][k]['sMAPE'], 2)
    P(f'b.{t}.mase', B['table'][k]['MASE'], 3)
    P(f'b.{t}.rmsse', B['table'][k]['RMSSE'], 3)
for i, dname in enumerate(['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']):
    P(f'b.sn24.{dname}', B['dow']['Seasonal naive (24)'][i], 0)
    P(f'b.sn168.{dname}', B['dow']['Seasonal naive (168)'][i], 0)
P('b.hol', B['hol_mae'], 0)
P('b.nonhol', B['nonhol_mae'], 0)
P('b.share24', 100 * B['share_days_24_wins'], 1)
V.raw('b.hbest', str(B['hour_best168']))
V.raw('b.hworst', str(B['hour_worst168']))

DY = N['daily']
V.int('dy.n', DY['n_origins'])
V.raw('dy.first', date(DY['first']))
V.raw('dy.last', date(DY['last']))
P('dy.level', DY['mean_daily'], 1)
for k, t in [('Rolling 7-day mean', 'roll'), ('Seasonal naive (7)', 'sn7'), ('Calendar regression', 'cal')]:
    P(f'dy.{t}.mae', DY['mae'][k], 2)
    P(f'dy.{t}.mase', DY['mase'][k], 3)
    P(f'dy.{t}.h1', DY['h1'][k], 2)
    P(f'dy.{t}.h7', DY['h7'][k], 2)
    P(f'dy.{t}.gain', 100 * (1 - DY['gmean_rel'][k]), 1)

S = N['smape']
P('s.over', S['over50'], 1)
P('s.under', S['under50'], 1)
P('s.x3', S['sape_x3'], 1)

MT = N['metrics']
V.raw('m.n', str(MT['n_series']))
V.raw('m.months', str(MT['n_months']))
V.raw('m.first', month(MT['first']))
V.raw('m.last', month(MT['last']))
V.raw('m.ninf', str(MT['n_mape_inf']))
V.int('m.nzero', MT['n_zero_actual'])
V.raw('m.worst', MT['mape_worst_series'].replace('_', '\\_'))
V.int('m.worstv', round(MT['mape_worst_value']))
P('m.am1', MT['amean_ar_naive'], 3)
P('m.am2', MT['amean_naive_ar'], 3)
P('m.gm', MT['gmean_ar_naive'], 3)
P('m.gm2', 1 / MT['gmean_ar_naive'], 3)
P('m.share', 100 * MT['share_ar_better'], 1)
AG = MT['agg']
for k, t in [('Mean', 'mean'), ('Naive', 'naive'), ('AR(1)', 'ar'), ('Mean of last 12', 'm12')]:
    P(f'm.{t}.mase', AG['Mean MASE'][k], 3)
    P(f'm.{t}.rmse', AG['Mean RMSE (scale-dependent)'][k], 4)
    P(f'm.{t}.gm', AG['Rel. MAE, geometric mean'][k], 3)
    P(f'm.{t}.am', AG['Rel. MAE, arithmetic mean'][k], 3)
NC = MT['n_codes']
V.raw('m.codes', ', '.join(f'{NC[c]} with code {c}' for c in sorted(NC)))

E = N['elicit']
V.int('e.n', E['n'])
P('e.skew', E['skew'], 2)
for ln, t in [('Squared loss', 'sq'), ('Absolute loss', 'abs'), ('Pinball loss, tau = 0.9', 'pin')]:
    for k, u in [('Mean correction', 'mean'), ('Median correction', 'med'), ('0.9-quantile correction', 'q9')]:
        P(f'e.{t}.{u}', 100 * (E['rel'][ln][k] - 1), 1)

HO = N['holdout']
V.raw('ho.n', str(HO['n_blocks']))
P('ho.share', 100 * HO['share_168_wins'], 0)
P('ho.min', HO['min'], 2)
P('ho.max', HO['max'], 2)
P('ho.full', HO['full'], 3)
V.raw('ho.minb', date(HO['min_block']))
V.raw('ho.maxb', date(HO['max_block']))

PU = N['purge']
V.raw('pu.nin', str(PU['n_in']))
V.raw('pu.first', date(PU['first_in']))
V.raw('pu.last', date(PU['last_in']))
P('pu.s0', PU['shuffled'][0], 0)
P('pu.s1', PU['shuffled'][1], 0)
P('pu.s3', PU['shuffled'][3], 0)
P('pu.b0', PU['blocked'][0], 0)
P('pu.b7', PU['blocked'][PU['gaps'].index(7)], 0)
P('pu.roll', PU['rolling'], 0)
P('pu.oos', PU['oos'], 0)
P('pu.r0', 100 * (1 - PU['ratio0']), 0)
P('pu.n0', PU['ntr_shuffled'][0], 0)
P('pu.n3', PU['ntr_shuffled'][3], 0)
P('pu.n7', PU['ntr_shuffled'][PU['gaps'].index(7)], 0)
P('pu.nb7', PU['ntr_blocked'][PU['gaps'].index(7)], 0)

LL = N['leak_load']
V.int('ll.n', LL['n_hours'])
for k, t in [('Seasonal naive (168)', 'sn'), ('Clean pipeline', 'clean'), ('Full-sample scaling', 'scale'),
             ('Centred 24-hour mean', 'c24'), ('Centred 3-hour mean', 'c3')]:
    P(f'll.{t}', LL['mae'][k], 0)
P('ll.gclean', 100 * LL['gain_clean'], 1)
P('ll.gc24', 100 * LL['gain_c24'], 1)
P('ll.gc3', 100 * LL['gain_c3'], 1)
P('ll.gscale', 100 * LL['gain_scale'], 4)

LF = N['leak_fredmd']
V.raw('lf.n', str(LF['n_series']))
V.raw('lf.first', month(LF['1_0']['first']))
V.raw('lf.last', month(LF['1_0']['last']))
V.raw('lf.nobs', str(LF['1_0']['n']))
for h in (1, 6, 12):
    for lk in (0, 1):
        P(f'lf.{h}.{lk}', LF[f'{h}_{lk}']['rel_mse'], 2)
        P(f'lf.{h}.{lk}.pre', LF[f'{h}_{lk}']['rel_mse_pre2020'], 2)

RT = N['realtime']
V.raw('rt.n', str(RT['n']))
V.raw('rt.first', date(RT['first']))
V.raw('rt.last', date(RT['last']))
P('rt.rt', RT['rmse_rt'], 2)
P('rt.ps', RT['rmse_pseudo'], 2)
P('rt.rtp', RT['rmse_rt_pre2020'], 2)
P('rt.psp', RT['rmse_pseudo_pre2020'], 2)
P('rt.diffp', 100 * (RT['rmse_rt_pre2020'] / RT['rmse_pseudo_pre2020'] - 1), 1)
P('rt.mad', RT['mad_rev'], 2)
P('rt.max', RT['max_rev'], 1)
V.raw('rt.maxm', month(RT['max_rev_month']))
P('rt.sd', RT['sd_growth'], 1)
P('rt.fd', RT['mad_fc_diff'], 2)

BH = N['bhk']
V.int('bh.reps', BH['reps_lin'])
V.int('bh.mlp', BH['reps_mlp'])
P('bh.sd', BH['sar_sd'], 0)
PR = ['5-fold CV', 'LOOCV', 'nonDepCV', 'OOS']
for dgp, t in [('AR(3)', 'ar3'), ('MA(1)', 'ma1'), ('AR(12)', 'ar12')]:
    dd = 0 if dgp == 'AR(12)' else 3
    for pr in PR:
        u = pr.replace('-', '').replace(' ', '').lower()
        for p in (1, 3, 5):
            P(f'bh.{t}.{u}.{p}', BH['linear'][dgp][pr][p - 1][0], dd)
            P(f'bh.{t}.{u}.{p}.b', BH['linear'][dgp][pr][p - 1][1], dd)
    for pr in ['5-fold CV', 'nonDepCV', 'OOS']:
        u = pr.replace('-', '').replace(' ', '').lower()
        for p in (2, 3, 5):
            P(f'bhm.{t}.{u}.{p}', BH['mlp'][dgp][pr][p - 1][0], dd)
            P(f'bhm.{t}.{u}.{p}.b', BH['mlp'][dgp][pr][p - 1][1], dd)
# the paper's Table 1 (RMSE columns), stored in ch1_numbers.json by the replication
BP = BH['paper']
for dgp, t in [('AR(3)', 'ar3'), ('MA(1)', 'ma1'), ('AR(12)', 'ar12')]:
    dd = 0 if dgp == 'AR(12)' else 3
    for pr in PR:
        u = pr.replace('-', '').replace(' ', '').lower()
        for p in (1, 3, 5):
            P(f'bp.{t}.{u}.{p}', BP[dgp][pr][p - 1][0], dd)
            P(f'bp.{t}.{u}.{p}.b', BP[dgp][pr][p - 1][1], dd)

EX = B['example']
V.raw('ex.day', date(EX['day']))
P('ex.y', 1000 * EX['y18'], 0)
P('ex.f24', 1000 * EX['f24'], 0)
P('ex.f168', 1000 * EX['f168'], 0)
P('ex.e24', 1000 * (EX['y18'] - EX['f24']), 0)
P('ex.e168', 1000 * (EX['y18'] - EX['f168']), 0)
P('ex.mae24', 1000 * EX['mae24'], 0)
P('ex.mae168', 1000 * EX['mae168'], 0)
P('ex.scale', 1000 * EX['scale'], 0)
P('ex.mase24', EX['mase24'], 3)
P('ex.mase168', EX['mase168'], 3)

TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# OPENING
# =============================================================================
_bf, _bu, _bc = PH['box']
EPI = (r'\begin{columns}[T,onlytextwidth]' '\n'
       r'\begin{column}{0.14\textwidth}\centering' '\n'
       r'\includegraphics[height=0.2\textheight]{' + _bf + '}\n'
       r'\end{column}' '\n'
       r'\begin{column}{0.82\textwidth}' '\n'
       r'\begin{quote}' '\n'
       r"{\small\itshape ``All models are wrong but some are useful.''\par}" '\n'
       r'{\footnotesize\hfill --- \refBoxA\par}' '\n'
       r'\end{quote}' '\n'
       r'\vspace{1mm}{\tiny\color{FooterGray}George E.\ P.\ Box (1919--2013). \imgcredit{' + _bu + '}{' + _bc + r'}\par}' '\n'
       r'\end{column}' '\n'
       r'\end{columns}' '\n')
D.frame("Today's question", EPI + L(
    ('\\textbf{Question}: when is a result evidence?',
     ['an accuracy number is a claim about a method',
      'it needs a task, a baseline, a loss and a validation design',
      'all four are fixed before the model is fitted']),
    ('\\textbf{Answer}: a backtest protocol',
     ['origins, horizons, baselines and error measures registered in advance',
      'every other choice made on training data only',
      'the same protocol is used in every later chapter']),
    ('Not covered here: statistical tests',
     ['Diebold--Mariano (DM) tests and the model confidence set (MCS)',
      'see ATS, Chapter 1, and Chapter 13 of this course'])), 'footnotesize')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.35cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.75cm, minimum height=0.95cm}]
\node[box] (a) {\textbf{1. Task}\\information set\\origin, horizon};
\node[box, right=of a] (b) {\textbf{2. Null}\\baselines};
\node[box, right=of b] (c) {\textbf{3. Loss}\\error measures};
\node[box, right=of c] (d) {\textbf{4. Validation}\\rolling origin, CV};
\node[box, right=of d] (e) {\textbf{5. Threats}\\leakage};
\node[box, right=of e, fill=IDAred!10, draw=IDAred] (f) {\textbf{6. Protocol}\\AITS backtest};
\foreach \x/\y in {a/b, b/c, c/d, d/e, e/f} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('Sections and their questions',
     ['task: what exactly is forecast, from which information, for which horizons',
      'null: which simple forecast a method must beat',
      'loss: how a forecast error is measured and aggregated']),
    ('Protection of the comparison',
     ['validation: how out-of-sample error is estimated for dependent data',
      'threats: how information from the future enters a pipeline',
      'protocol: the rules applied in every chapter of the course'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Forecast errors (TSA, Chapter 4)',
     ['$e_{t+h} = y_{t+h} - \\hat y_{t+h|t}$: error of the forecast made at $t$ for $t + h$',
      'MAE: mean absolute error',
      'RMSE: root mean squared error',
      'MAPE: mean absolute percentage error',
      'MASE (mean absolute scaled error): MAE relative to an in-sample naive forecast']),
    ('AR and MA processes (TSA, Chapter 0)',
     ['AR($p$): $y_t = c + \\phi_1 y_{t-1} + \\dots + \\phi_p y_{t-p} + \\varepsilon_t$, with $\\varepsilon_t$ white noise',
      'MA(1): $y_t = \\varepsilon_t + \\theta\\varepsilon_{t-1}$, invertible if $|\\theta| < 1$'])))

F('Prerequisites for Today (2/2)', L(
    ('Python for machine learning',
     ['numpy, pandas, scikit-learn: \\texttt{Pipeline}, \\texttt{KFold}, ridge regression, random forest',
      'a \\texttt{Pipeline} fits pre-processing and model on the same training rows']),
    ('Cross-validation (CV)',
     ['$K$-fold CV: the rows are split into $K$ folds',
      'the model is fitted on $K - 1$ folds and scored on the left-out fold',
      'leave-one-out CV (LOOCV): $K$ equals the number of rows']),
    ('Principal components',
     ['factors: projections of a standardised panel on its first eigenvectors',
      'the eigenvectors are those of the correlation matrix of the panel'])))

F('Learning outcomes', L(
    ('Specify a forecasting task completely',
     ['target, information set, origin, horizon, frequency, type of forecast']),
    ('Choose a multi-step strategy',
     ['recursive, direct or multiple-output, with the bias--variance trade-off']),
    ('Use baselines and error measures correctly',
     ['seasonal and non-seasonal baselines as the null',
      'scaled measures and geometric means of relative errors']),
    ('Validate forecasts on dependent data',
     ['rolling origin and the conditions under which $K$-fold CV is valid',
      'purging and embargo of overlapping targets']),
    ('Detect leakage, apply the protocol',
     ['information-set audit of features, pre-processing, model selection and data vintages'])))

F('Data used in this chapter', table(
    TB + 'p{4.1cm}' + TB + 'p{4.9cm}' + TB + 'p{2.6cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['Electricity load, Romania (hourly), @{o.first} to @{o.last} & Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data & baselines, leakage',
     'FRED-MD, US monthly macro panel (vintage of October 2026) & Federal Reserve Bank of St.\\ Louis, \\refMN & error measures, factors',
     'US industrial production, real-time vintages & ALFRED (St.\\ Louis Fed) & revisions',
     'Simulated AR(3), MA(1) and seasonal AR(12) series & design of \\refBHK, Section 4 & CV validity'],
    size='scriptsize') + L(
    ('Public sources, no account or key',
     ['load: 15-minute values averaged within each local hour',
      'daylight-saving days mapped to 24 hours'])), 'footnotesize')

F('Reading and tools', L(
    ('Surveys',
     ['\\refPetro: the forecasting process, open access',
      '\\refHAB: pitfalls of forecast evaluation',
      '\\refTash: out-of-sample tests']),
    ('Textbook', ['\\refFPP, Chapter 5: the forecaster\'s toolbox']),
    ('Code of the chapter',
     ['Python Quantlets: \\href{' + QLURL + '}{Quantlets/Ch\\_01}',
      'lecture notebook: \\href{\\colaburl{notebooks/EN/chapter1_lecture_notebook.ipynb}}{open in Google Colab}'])))

D.frame('Forecasting and its verification in history (1/2)', cols(
    L(('1859: the Royal Charter storm',
       ['a gale off Anglesey sinks the \\textit{Royal Charter}',
        'many other ships are lost in the same storm',
        'it leads to storm warnings based on telegraphed observations']),
      ('1861: the first public forecasts',
       ['Robert FitzRoy heads the Meteorological Department',
        'storm warnings by telegraph from February 1861',
        'daily forecasts in \\textit{The Times} from 1 August 1861']),
      ('Forecasts judged by their errors',
       ['wrong forecasts are criticised in the press and in Parliament',
        'public forecasts end in May 1866, after FitzRoy\'s death']),
      ('Errors need a reference',
       ['the press counted the wrong forecasts',
        'a count of errors means little without a simple alternative',
        'example of such an alternative: persistence'])),
    ph('fitzroy', 'Robert FitzRoy (1805--1865)', h='0.5\\textheight'), '0.62', '0.34'), 'footnotesize')

D.frame('Forecasting and its verification in history (2/2)', cols(
    L(('1922: numerical weather prediction',
       ['\\refRich{} computes one six-hour step by hand',
        'the predicted pressure change is far larger than any observed one']),
      ('Diagnosis of the failure',
       ['the initial data were not balanced',
        'errors in the observed winds dominate the computed tendency',
        'the numerical scheme itself was sound']),
      ('1950: the first computer forecast',
       ['\\refCFN{} on the ENIAC computer',
        'a filtered (barotropic) model']),
      ('Richardson\'s outlook (Preface, p.\\ vii)',
       ['{\\itshape ``Perhaps some day in the dim future it will be possible to advance the computations faster than the weather advances \\ldots{} But that is a dream.\'\'}'])),
    ph('richardson', 'Lewis Fry Richardson (1881--1953)', h='0.5\\textheight'), '0.62', '0.34'), 'footnotesize')

# =============================================================================
# 1. THE FORECASTING TASK
# =============================================================================
D.section('The forecasting task')

F('Motivation and scope of the forecasting task', L(
    ('Question: what exactly is forecast?',
     ['the target variable, its frequency and the horizons',
      'the information available when the forecast is made',
      'the form of the forecast: a number, a quantile or a distribution']),
    ('The task comes first',
     ['baselines, losses and validation designs are defined relative to the task',
      'if the task is not stated, an accuracy figure cannot be checked']),
    ('Running example: Romanian load',
     ['hourly electricity load of Romania',
      'day-ahead forecasts of 24 hourly values, as made by system operators'])))

chart('Romanian hourly electricity load', 'aits_ch1_load_overview', 'AITS_ch1_task_multistep', [
    ('Energy-Charts (ENTSO-E data)',
     ['@{o.days} days, @{o.first} to @{o.last}',
      'left: daily mean load, public holidays as red dots',
      'right: average hourly profile by type of day'])], h='0.52\\textheight')

interp('the load data (1/2)', [
    ('Level and range of the series',
     ['mean @{o.mean} GW',
      'maximum @{o.max} GW (@{o.maxt})',
      'minimum @{o.min} GW (@{o.mint})',
      'annual means: @{o.y23} GW in 2023, @{o.y26} GW in 2026 so far']),
    ('Seasonal cycles',
     ['daily: two peaks on working days, @{o.peak} GW at the evening peak',
      'weekly: Sunday and holiday load @{o.sun}\\% below working-day load',
      'annual: winter maximum, spring and autumn minima'])])

chart('Weekly pattern of the load', 'aits_ch1_load_week', 'AITS_ch1_task_multistep', [
    ('Mean load by hour of the week',
     ['@{w.weeks} weeks without public holidays',
      'shaded band: 10\\% to 90\\% quantiles across weeks'])], h='0.52\\textheight')

F('Mean load by day of the week', table(
    'lrr', '\\textbf{Day} & \\textbf{Mean load (GW)} & \\textbf{Difference from working days (\\%)}',
    ['Monday & @{w.mon} & @{w.mon.rel}', 'Tuesday & @{w.tue} & @{w.tue.rel}',
     'Wednesday & @{w.wed} & @{w.wed.rel}', 'Thursday & @{w.thu} & @{w.thu.rel}',
     'Friday & @{w.fri} & @{w.fri.rel}', 'Saturday & @{w.sat} & @{w.sat.rel}',
     'Sunday & @{w.sun} & @{w.sun.rel}', '\\midrule Public holiday & @{w.hol} & @{w.hol.rel}'],
    size='footnotesize') + L(
    ('Computation',
     [Eq('\\bar y_{j} = \\frac{1}{|\\mathcal{D}_j|}\\sum_{t \\in \\mathcal{D}_j} y_t, \\qquad \\Delta_j = 100\\left(\\frac{\\bar y_j}{\\bar y_{\\mathrm{wd}}} - 1\\right)'),
      '$\\mathcal{D}_j$: hours of weekday $j$, holidays excluded',
      '$\\bar y_{\\mathrm{wd}} = $ @{w.wd} GW: mean of Monday to Friday'])), 'footnotesize')

interp('the weekly pattern', [
    ('Five similar working days',
     ['Tuesday to Friday within 1\\% of the working-day mean',
      'Monday @{w.mon.rel}\\%: its night hours follow the low Sunday level']),
    ('Weekend and holidays',
     ['Saturday @{w.sat.rel}\\%, Sunday @{w.sun.rel}\\%',
      'a public holiday looks like a Sunday: @{w.hol.rel}\\%']),
    ('Extremes of the average week',
     ['highest: @{w.max} GW, @{w.maxat}',
      'lowest: @{w.min} GW, @{w.minat}'])])

F('Sample autocorrelation', L(
    ('Autocovariance and autocorrelation at lag $k$',
     [Eq('\\hat\\gamma_k = \\frac{1}{n}\\sum_{t=k+1}^{n}(y_t - \\bar y)(y_{t-k} - \\bar y), \\qquad r_k = \\frac{\\hat\\gamma_k}{\\hat\\gamma_0}'),
      '$n$: number of observations',
      '$\\bar y$: sample mean',
      '$\\hat\\gamma_0$: sample variance',
      '$r_k$: correlation of the series with itself $k$ hours earlier']),
    ('Computed on the Romanian load',
     ['$n = $ @{a.n} hours, $\\bar y = $ @{a.ybar} GW, $\\hat\\gamma_0 = $ @{a.g0} GW$^2$',
      'one day: $r_{24} = $ @{a.g24} / @{a.g0} $=$ @{a.r24}',
      'one week: $r_{168} = $ @{a.g168} / @{a.g0} $=$ @{a.r168}']),
    ('Reference band for white noise',
     ['$\\pm 1.96/\\sqrt{n} = \\pm$ @{a.b} (TSA, Chapter 1)'])), 'small')

chart('Autocorrelation of the hourly load', 'aits_ch1_load_acf', 'AITS_ch1_task_multistep', [
    ('Sample autocorrelations, lags 1 to 504 hours',
     ['left: the load',
      'right: the weekly difference $y_t - y_{t-168}$',
      'red dots: lags 24, 168 and 336',
      'shaded: white-noise band'])], h='0.5\\textheight')

interp('the autocorrelations', [
    ('Peaks at multiples of 24 hours',
     ['$r_1 = $ @{a.r1}, $r_{24} = $ @{a.r24}, $r_{48} = $ @{a.r48}',
      'troughs between them: $r_6 = $ @{a.r6}, $r_{12} = $ @{a.r12}']),
    ('The weekly lag is the highest daily peak',
     ['$r_{168} = $ @{a.r168}, above $r_{167} = $ @{a.r167} and $r_{169} = $ @{a.r169}',
      'it decays slowly: $r_{336} = $ @{a.r336}, $r_{504} = $ @{a.r504}']),
    ('After the weekly difference',
     ['short-lag dependence remains: $r_1 = $ @{a.d1}, $r_{24} = $ @{a.d24}',
      'negative at lag 168: $r_{168} = $ @{a.d168}',
      'a shock at $t$ enters $d_t$ and, with opposite sign, $d_{t+168}$'])])

F('Implications for the forecast', L(
    ('Two candidate seasonal lags',
     ['lag 24 copies yesterday',
      'lag 168 copies the same hour last week',
      'both are tested as baselines in Section 2']),
    ('Holidays break the weekly pattern',
     ['@{o.hol} public holidays in the sample',
      'copying last week fails on a holiday and in the week after it']),
    ('Calendar information in the forecast',
     ['weekday and holiday of the target day are known in advance',
      'the forecast can condition on them'])))

D.frame('The Romanian transmission grid', cols(
    L(('Load: consumption covered by the grid',
       ['published per quarter-hour by ENTSO-E',
        'redistributed by Energy-Charts (Fraunhofer ISE)']),
      ('Day-ahead planning',
       ['generation is scheduled in the day-ahead market',
        'forecast errors are balanced in real time at a cost']),
      ('Hourly load as a benchmark series',
       ['long, clean and strongly seasonal',
        'its forecast errors have a direct economic cost'])),
    ph('pylon', '400 kV transmission line, Predeluș pass, Romania', h='0.42\\textheight'), '0.58', '0.38'))

F('Information set, origin and horizon', L(
    ('Forecast as a function of $\\mathcal{F}_t$',
     [Eq('\\hat y_{t+h|t} = f\\left(\\mathcal{F}_t\\right), \\qquad h = 1, \\dots, H'),
      '$t$: forecast origin',
      '$h$: horizon, up to the largest horizon $H$',
      '$\\hat y_{t+h|t}$: forecast of $y_{t+h}$ made at $t$',
      '$\\mathcal{F}_t$: information set, all data \\emph{published} up to time $t$',
      '$f$: the forecasting rule']),
    ('Data enter $\\mathcal{F}_t$ when published',
     ['a day-ahead load forecast is due around noon of the previous day',
      'this chapter uses the end of that day as origin, a simplification',
      'macroeconomic data appear with lags and are revised (Section 5)'])), 'small')

F('Forecast targets: point, quantile, density', L(
    ('The predictive distribution',
     [Eq('F_{t+h|t}(y) = P\\left(y_{t+h} \\le y \\mid \\mathcal{F}_t\\right)'),
      '$F_{t+h|t}$: conditional distribution function of the target given $\\mathcal{F}_t$',
      'a forecast reports one functional of $F_{t+h|t}$, or all of it']),
    ('Common targets',
     ['point: the mean $\\mathbb{E}(y_{t+h} \\mid \\mathcal{F}_t)$ or the median $F^{-1}_{t+h|t}(0.5)$',
      'quantile: $q_\\tau = F^{-1}_{t+h|t}(\\tau)$ for a level $\\tau \\in (0, 1)$',
      'interval: a pair of quantiles',
      'density: the whole $F_{t+h|t}$']),
    ('This chapter: point forecasts',
     ['probabilistic forecasts and their scores: Chapter 4',
      'conformal intervals: Chapter 5'])), 'small')

F('Recursive multi-step strategy', L(
    ('One one-step model, iterated',
     [Eq('\\hat y_{t+h|t} = g\\left(\\tilde y_{t+h-1}, \\dots, \\tilde y_{t+h-p}; \\hat\\theta\\right), \\qquad \\tilde y_s = \\begin{cases} y_s, & s \\le t\\\\ \\hat y_{s|t}, & s > t \\end{cases}'),
      '$g$: one-step model with parameters $\\theta$, fitted to one-step errors',
      '$p$: number of lags',
      '$\\tilde y_s$: the observation if known, otherwise its own earlier forecast']),
    ('Forecasts fed back as inputs',
     ['the $h$-step forecast implied by the one-step model',
      'misspecification errors of $g$ are fed back and can compound with $h$'])), 'small')

F('Direct multi-step strategy', L(
    ('One model per horizon',
     [Eq('y_{t+h} = g_h\\left(y_t, \\dots, y_{t-p+1}; \\theta_h\\right) + u_{t+h}, \\qquad h = 1, \\dots, H'),
      '$g_h$, $\\theta_h$: model and parameters of horizon $h$',
      'each $\\theta_h$ is estimated by minimising $h$-step errors',
      '$u_{t+h}$: $h$-step error, MA($h - 1$) even for a correct model']),
    ('No feedback, one fit per horizon',
     ['the best $h$-step predictor within the model class',
      'cost: $H$ estimations',
      'the restrictions that link the horizons are ignored'])), 'small')

F('Multiple-output strategy (MIMO)', L(
    ('One model, all horizons at once',
     [Eq('\\left(\\hat y_{t+1|t}, \\dots, \\hat y_{t+H|t}\\right) = G\\left(y_t, \\dots, y_{t-p+1}; \\Theta\\right)'),
      'MIMO: multi-input multi-output',
      '$G$ maps $p$ lags to $H$ outputs with shared parameters $\\Theta$']),
    ('Linear least squares: MIMO = direct',
     ['with the same inputs the least-squares problem separates by column',
      'each column of $\\hat\\Theta$ is the direct estimate $\\hat\\theta_h$']),
    ('Neural networks: shared hidden layers',
     ['DirRec: direct with recursive inputs',
      'DIRMO: direct models for blocks of horizons \\refBTBAS'])), 'small')

STRAT = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize,
  m/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, minimum width=1.0cm, minimum height=0.5cm},
  o/.style={minimum width=0.9cm}]
\node[align=center] (in) at (0,-1.4) {inputs\\ $y_t, \dots, y_{t-p+1}$};
\node[m] (r1) at (2.6,0) {$g$}; \node[m] (r2) at (4.1,0) {$g$}; \node[m] (r3) at (5.6,0) {$g$};
\node[o] at (2.6,-0.55) {$\hat y_{t+1}$}; \node[o] at (4.1,-0.55) {$\hat y_{t+2}$}; \node[o] at (5.6,-0.55) {$\hat y_{t+3}$};
\draw[-{Latex}, IDAred, thick] (r1) -- (r2); \draw[-{Latex}, IDAred, thick] (r2) -- (r3);
\node[m] (d1) at (2.6,-1.4) {$g_1$}; \node[m] (d2) at (4.1,-1.4) {$g_2$}; \node[m] (d3) at (5.6,-1.4) {$g_3$};
\node[o] at (2.6,-1.95) {$\hat y_{t+1}$}; \node[o] at (4.1,-1.95) {$\hat y_{t+2}$}; \node[o] at (5.6,-1.95) {$\hat y_{t+3}$};
\node[m, minimum width=4.0cm] (m1) at (4.1,-2.8) {$G$};
\node[o] at (4.1,-3.35) {$(\hat y_{t+1}, \hat y_{t+2}, \hat y_{t+3})$};
\node[anchor=west] at (6.6,0) {\textbf{recursive}}; \node[anchor=west] at (6.6,-1.4) {\textbf{direct}};
\node[anchor=west] at (6.6,-2.8) {\textbf{MIMO}};
\draw[-{Latex}] (in) -- (r1.west); \draw[-{Latex}] (in) -- (d1.west); \draw[-{Latex}] (in) -- (m1.west);
\end{tikzpicture}
\end{center}
'''
F('Recursive, direct and MIMO strategies', STRAT + L(
    ('Reading the diagram',
     ['recursive: one model $g$, its forecasts fed back as inputs (red arrows)',
      'direct: $H$ separate models $g_1, \\dots, g_H$ on the same inputs',
      'MIMO: one model $G$ with $H$ outputs'])), 'footnotesize')

F('Recursive and direct estimation: theory (1/2)', L(
    ('Correct model: recursive is efficient',
     ['the recursive forecast uses the restrictions that link the horizons',
      'direct estimation pays a variance cost for ignoring them \\refChev']),
    ('Misspecified model: direct is robust',
     ['the iterated forecast inherits a bias that can grow with $h$',
      'the direct forecast estimates the best linear $h$-step predictor directly'])))

F('Recursive and direct estimation: theory (2/2)', L(
    ('170 US monthly macro series \\refMSW',
     ['iterated AR forecasts tend to beat direct ones',
      'the advantage grows with the horizon when long lags are allowed']),
    ('NN5 competition \\refBTBAS',
     ['daily cash withdrawals',
      'multiple-output strategies performed best']),
    ('No general winner',
     ['the choice is made horizon by horizon in the backtest'])))

chart('Recursive and direct autoregressions for the day-ahead load', 'aits_ch1_rec_direct', 'AITS_ch1_task_multistep', [
    ('Romanian load, day-ahead, 2025--2026',
     ['@{ms.n} daily origins at 23:00, @{ms.first} to @{ms.last}',
      'refit every 28 days on the last 364 days',
      'recursive: lags 1--24 and 168',
      'direct: last 24 hours and the same hour a week earlier'])], h='0.5\\textheight')

interp('the multi-step comparison', [
    ('Direct is more accurate on average',
     ['MAE: direct @{ms.dir.mae} MW, recursive @{ms.rec.mae} MW',
      'seasonal naive (lag 168): @{ms.sn.mae} MW',
      'MASE: @{ms.dir.mase} (direct), @{ms.rec.mase} (recursive), @{ms.sn.mase} (seasonal naive)']),
    ('The gap depends on the horizon',
     ['$h = 1$ (midnight): @{ms.dir.h1}, @{ms.rec.h1} and @{ms.sn.h1} MW',
      '$h = 24$: @{ms.dir.h24}, @{ms.rec.h24} and @{ms.sn.h24} MW',
      'direct is better at @{ms.nb} of 24 horizons']),
    ('Why direct wins here',
     ['the linear one-step model cannot represent hour-specific dynamics',
      'the direct models can, with one equation per hour'])])

F('Local and global models', L(
    ('Local: one model per series',
     [Eq('\\hat y_{i, t+h|t} = f\\left(\\mathcal{F}_{i,t}; \\hat\\theta_i\\right), \\qquad \\hat\\theta_i \\text{ estimated on series } i \\text{ only}'),
      '$i = 1, \\dots, N$: series index',
      'ARIMA and ETS (exponential smoothing) are local (TSA, Chapters 3 and 4)']),
    ('Global: one shared parameter vector',
     [Eq('\\hat\\theta = \\arg\\min_\\theta \\sum_{i=1}^{N} \\sum_{t} L\\left(y_{i,t+h}, f(\\mathcal{F}_{i,t}; \\theta)\\right)'),
      '$L$: loss function',
      'a global model can reproduce local forecasts at higher complexity \\refMMH']),
    ('Evaluation of global models',
     ['the train--test cut-off must be one calendar date for all series'])), 'footnotesize')

D.frame('Model building as an iterative workflow', cols(
    L(('Box--Jenkins cycle (TSA, Chapter 3)',
       ['identification, estimation, diagnostic checking, forecasting',
        'repeated until the residuals pass the checks']),
      ('Forecasting process \\refPetro',
       ['problem, data, model, evaluation, deployment, monitoring']),
      ('Fixed before any fit',
       ['target, horizons, origins, information set',
        'baselines, error measures, test period']),
      ('Made on training data only',
       ['features, transformations, scaling, imputation',
        'hyper-parameters and model choice']),
      ('Box on model elaboration',
       [r"{\itshape ``Since all models are wrong the scientist cannot obtain a `correct' one by excessive elaboration.''} \refBoxB, p.\ 792"])),
    ph('box', 'George E.\\ P.\\ Box (1919--2013)', h='0.48\\textheight'), '0.62', '0.34'), 'footnotesize')

recap('the forecasting task', [
    ('A forecast uses $\\mathcal{F}_t$ only',
     ['$\\mathcal{F}_t$: the information set at the origin',
      'data enter $\\mathcal{F}_t$ on their publication date']),
    ('Strategies differ in bias and variance',
     ['recursive, direct and MIMO',
      'MIMO equals direct for linear least squares']),
    ('Global models pool series',
     ['with them the train--test cut-off is one calendar date']),
    ('Next: baselines',
     ['a well-specified task still needs a reference',
      'which simple forecast must a model beat?'])])

# =============================================================================
# 2. BASELINES AS THE NULL HYPOTHESIS
# =============================================================================
D.section('Baselines as the null hypothesis')

F('Motivation and scope of the baselines', L(
    ('Question: which forecast must a model beat?',
     ['a claim ``model A forecasts well\'\' is a comparison with an alternative',
      'the alternative must be strong, cheap and fixed in advance']),
    ('Origins and horizons come from the task',
     ['the baselines are computed on the origins and horizons of the task']),
    ('Outline',
     ['baseline errors on the load by hour',
      'definitions of the baselines',
      'evidence from the literature and from the load'])))

chart('Baseline errors by hour of the day', 'aits_ch1_baselines_hour', 'AITS_ch1_baselines', [
    ('Romanian load, day-ahead, 2025--2026',
     ['@{b.n} days, @{b.first} to @{b.last}',
      'mean absolute error (MAE) by target hour, log scale',
      'the five baselines are defined on the next slides'])], h='0.5\\textheight')

interp('the error by hour', [
    ('Non-seasonal: one level for the day',
     ['the non-seasonal baselines copy one level into the whole day',
      'small error at night, large at the morning and evening peaks',
      '28-day mean barely better than naive: @{b.mean.mae} against @{b.naive.mae} MW']),
    ('Seasonal baselines follow the profile',
     ['lag 168 is most accurate at hour @{b.hbest}, least accurate at hour @{b.hworst}',
      'midday is least stable: weather and solar generation behind the meter']),
    ('Evaluation by hour',
     ['a model for this load is compared with the seasonal naive hour by hour'])])

F('Mean and naive baselines', L(
    ('Mean: average of the training window',
     [Eq('\\hat y_{t+h|t} = \\bar y_t = \\frac{1}{n}\\sum_{s=t-n+1}^{t} y_s'),
      '$n$: length of the training window',
      'optimal for white noise around a constant mean']),
    ('Naive: the last observation',
     [Eq('\\hat y_{t+h|t} = y_t'),
      'optimal for a random walk $y_t = y_{t-1} + \\varepsilon_t$ under squared loss'])))

F('Seasonal naive and drift baselines', L(
    ('Seasonal naive with period $m$',
     [Eq('\\hat y_{t+h|t} = y_{t+h-m\\lceil h/m \\rceil}'),
      'the last observed value of the same season',
      '$m$: seasonal period (24 or 168 for hourly load)',
      '$\\lceil h/m \\rceil$: the smallest integer $\\ge h/m$',
      'for $h \\le m$: the value $m$ steps before the target']),
    ('Drift: naive plus the average change',
     [Eq('\\hat y_{t+h|t} = y_t + h\\,\\frac{y_t - y_{t-n+1}}{n - 1}'),
      'the line through the first and last observation of the window',
      'extrapolated to the horizon \\refFPP'])), 'small')

F('Baselines as optimal forecasts of simple processes', table(
    'lll', '\\textbf{Baseline} & \\textbf{Process for which it is optimal} & \\textbf{Typical use}',
    ['Mean & $y_t = \\mu + \\varepsilon_t$ & stationary series without dynamics',
     'Naive & $y_t = y_{t-1} + \\varepsilon_t$ & prices, exchange rates',
     'Seasonal naive & $y_t = y_{t-m} + \\varepsilon_t$ & strongly seasonal series',
     'Drift & $y_t = c + y_{t-1} + \\varepsilon_t$ & trending series'],
    size='footnotesize') + L(
    ('Optimal under squared loss',
     ['$\\varepsilon_t$: white noise',
      'optimal for every horizon',
      'beating a baseline is the minimum evidence of learning more than this process'])), 'small')

F('Day-ahead backtest design', L(
    ('Origins: last hour of each day',
     [Eq('\\mathcal{O} = \\left\\{t : t \\text{ is 23:00 of day } d - 1,\\; d \\ge \\text{1 January 2025}\\right\\}, \\qquad |\\mathcal{O}| = @{b.n}'),
      'targets: the 24 hours of day $d$, horizons $h = 1, \\dots, 24$']),
    ('Training windows',
     ['mean and drift: the last 28 days before the origin (sliding window)',
      'seasonal naive: no estimation']),
    ('Accuracy measures',
     ['MAE and RMSE: see the Prerequisites',
      'MAPE, sMAPE, MASE and RMSSE: defined in Section 3'])), 'small')

F('Worked example: one forecast day', L(
    ('Wednesday @{ex.day}, 18:00',
     ['observed load $y = $ @{ex.y} MW',
      'lag 24: $\\hat y = y_{T-24} = $ @{ex.f24} MW, error $e = y - \\hat y = $ @{ex.e24} MW',
      'lag 168: $\\hat y = y_{T-168} = $ @{ex.f168} MW, error @{ex.e168} MW']),
    ('MAE over the 24 hours of that day',
     [Eq('\\mathrm{MAE}_d = \\frac{1}{24}\\sum_{h=1}^{24}\\left|y_{t+h} - \\hat y_{t+h|t}\\right|'),
      'lag 24: @{ex.mae24} MW',
      'lag 168: @{ex.mae168} MW']),
    ('A single day can mislead',
     ['on that Wednesday the ranking is the opposite of the average ranking (next slide)'])), 'small')

F('Day-ahead baseline accuracy on the Romanian load', table(
    'lrrrrrr', '\\textbf{Baseline} & \\textbf{MAE} & \\textbf{RMSE} & \\textbf{MAPE} & \\textbf{sMAPE} & \\textbf{MASE} & \\textbf{RMSSE}',
    ['Mean (28 days) & @{b.mean.mae} & @{b.mean.rmse} & @{b.mean.mape} & @{b.mean.smape} & @{b.mean.mase} & @{b.mean.rmsse}',
     'Naive & @{b.naive.mae} & @{b.naive.rmse} & @{b.naive.mape} & @{b.naive.smape} & @{b.naive.mase} & @{b.naive.rmsse}',
     'Drift (28 days) & @{b.drift.mae} & @{b.drift.rmse} & @{b.drift.mape} & @{b.drift.smape} & @{b.drift.mase} & @{b.drift.rmsse}',
     'Seasonal naive, lag 24 & @{b.sn24.mae} & @{b.sn24.rmse} & @{b.sn24.mape} & @{b.sn24.smape} & @{b.sn24.mase} & @{b.sn24.rmsse}',
     'Seasonal naive, lag 168 & @{b.sn168.mae} & @{b.sn168.rmse} & @{b.sn168.mape} & @{b.sn168.smape} & @{b.sn168.mase} & @{b.sn168.rmsse}'],
    size='footnotesize') + L(
    ('Seasonal baselines halve the error',
     ['MAE and RMSE in MW, MAPE and sMAPE in \\%',
      '@{b.n} forecast days of 24 hours',
      'lag 168 has the lowest MAE on average']),
    ('Measures defined in Section 3',
     ['percentage and scaled measures are listed here for completeness'])), 'small')

chart('Seasonal naive errors by day of the week', 'aits_ch1_baselines_dow', 'AITS_ch1_baselines', [
    ('MAE by weekday of the target day',
     ['@{b.first} to @{b.last}',
      'lag 24 copies the previous day',
      'lag 168 copies the same day a week earlier'])], h='0.5\\textheight')

interp('the weekday pattern', [
    ('Lag 24 wins from Tuesday to Friday',
     ['@{b.sn24.wed} MW on Wednesdays, against @{b.sn168.wed} MW for lag 168']),
    ('Lag 24 fails after a change of day type',
     ['Mondays: @{b.sn24.mon} MW, because it copies Sunday',
      'Saturdays and Sundays are also worse']),
    ('Lag 168 fails on holidays',
     ['MAE @{b.hol} MW on public holidays',
      '@{b.nonhol} MW on other days']),
    ('Average and typical day differ',
     ['lag 24 is more accurate on @{b.share24}\\% of the days',
      'lag 168 still wins on average'])])

F('The M forecasting competitions', L(
    ('Open competitions organised by Spyros Makridakis',
     ['participants submit forecasts for a common set of series',
      'accuracy is computed by the organisers on held-out data']),
    ('M3 \\refMH',
     ['3003 yearly, quarterly, monthly and other series',
      'accuracy measured mainly by the sMAPE']),
    ('M4 \\refMSAb',
     ['100,000 series, from yearly to hourly',
      'ranking by sMAPE, MASE and their combination (OWA)']),
    ('M5 \\refMSAc',
     ['hierarchical daily unit sales of Walmart',
      'accuracy measured by a weighted RMSSE']),
    ('Chapter 2',
     ['design, results and replication of the M competitions'])), 'small')

F('Baselines as the null hypothesis (1/2)', L(
    ('A claim is a test against a baseline',
     ['$H_0$: the method is not more accurate than the baseline',
      'same origins and same loss for both',
      'evidence: the out-of-sample loss difference and its test (ATS, Chapter 1)']),
    ('Large-scale evidence \\refMSAa',
     ['1045 monthly M3 series',
      'popular machine-learning (ML) methods against eight statistical methods',
      'the statistical methods were more accurate'])))

F('Baselines as the null hypothesis (2/2)', L(
    ('A baseline also tests the pipeline',
     ['a model worse than the seasonal naive points to an error in the pipeline',
      'a first attempt far better than every baseline is suspicious',
      'it calls for a leakage audit (Section 5)']),
    ('A baseline can itself be engineered',
     ['example: lag 24 on Tuesday to Friday, lag 168 otherwise',
      'such a rule must also be fixed before the test period'])))

qa([('The question',
     ['a foundation model beats a rolling weekly average on daily site load',
      'what does that tell us?']),
    ('The post',
     ['\\href{https://www.linkedin.com/posts/arnaud-verstraeten-is-awesome_time-series-foundation-models-tsfms-have-share-7527001718425915392-mlt7/}{LinkedIn, November 2026}',
      'claim: foundation models have ``solved\'\' local load forecasting'])],
   [('The comparator is weak',
     ['a rolling 7-day mean ignores the weekly cycle',
      'null for daily load: seasonal naive with lag 7, calendar regression']),
    ('One site, no measure, no test period',
     ['no error measure, no origins, no test period are reported',
      'not enough to support the claim',
      'Section 6 lists what a comparison must report']),
    ('Next slides: the gap on Romanian load',
     ['daily totals, three baselines, rolling origin'])])

F('Calendar regression for daily load', L(
    ('Least squares on calendar variables',
     [Eq('y_d = \\beta_0 + \\sum_{j=2}^{7}\\beta_j D_{j,d} + \\gamma H_d + \\sum_{k=1}^{2}\\left[a_k \\sin\\frac{2\\pi k\\,\\mathrm{doy}_d}{365.25} + b_k \\cos\\frac{2\\pi k\\,\\mathrm{doy}_d}{365.25}\\right] + u_d'),
      '$y_d$: load of day $d$ (GWh)',
      '$D_{j,d}$: weekday dummies, Monday is the reference',
      '$H_d$: public-holiday dummy',
      '$\\mathrm{doy}_d$: day of the year',
      '$a_k, b_k$: two annual Fourier pairs',
      '$u_d$: error']),
    ('Forecast from the calendar alone',
     ['the expected load of a calendar day',
      'no load observed after the origin is used']),
    ('Competitors',
     ['rolling 7-day mean $\\hat y_{d+h} = \\frac17\\sum_{j=0}^{6} y_{d-j}$',
      'seasonal naive $\\hat y_{d+h} = y_{d+h-7\\lceil h/7\\rceil}$'])), 'footnotesize')

chart('Rolling-mean, seasonal naive and calendar baselines for daily load', 'aits_ch1_daily_baselines', 'AITS_ch1_baselines', [
    ('Romanian daily load (GWh), 1--7 days ahead',
     ['@{dy.n} origins, @{dy.first} to @{dy.last}',
      'expanding window, refit every 28 days',
      'MASE scaled by the in-sample seasonal naive with lag 7'])], h='0.5\\textheight')

interp('the daily baselines', [
    ('The rolling mean is the weakest',
     ['MAE: rolling mean @{dy.roll.mae} GWh',
      'seasonal naive @{dy.sn7.mae} GWh, calendar regression @{dy.cal.mae} GWh',
      'MASE: @{dy.roll.mase}, @{dy.sn7.mase} and @{dy.cal.mase}',
      'mean daily load: @{dy.level} GWh']),
    ('Gain from the weekly structure alone',
     ['geometric mean of relative MAE against the rolling mean',
      'seasonal naive @{dy.sn7.gain}\\% better, calendar regression @{dy.cal.gain}\\% better',
      'seven days ahead: @{dy.roll.h7} against @{dy.sn7.h7} and @{dy.cal.h7} GWh']),
    ('A weak comparator inflates the gain',
     ['copying last week already beats the rolling weekly mean by @{dy.sn7.gain}\\%'])], size='footnotesize')

recap('baselines', [
    ('Baselines are optimal for simple processes',
     ['mean, naive, seasonal naive and drift',
      'they form the null hypothesis of every forecasting claim']),
    ('For hourly load the period matters',
     ['lag 168 wins on average',
      'lag 24 wins on most working days']),
    ('Same origins, horizons and measures',
     ['baselines are reported exactly like the model']),
    ('Next: error measures',
     ['the comparison depends on how errors are measured and aggregated'])])

# =============================================================================
# 3. ERROR MEASURES AND THEIR PATHOLOGIES
# =============================================================================
D.section('Error measures and their pathologies')

F('Motivation and scope of the error measures', L(
    ('Question: how are errors measured?',
     ['how forecast errors are measured and aggregated',
      'across hours, origins and series with different scales and units']),
    ('Six measures, different rankings',
     ['the table of baselines already contained six measures',
      'their rankings partly differ']),
    ('Outline',
     ['rankings on the FRED-MD panel',
      'four classes of measures, their formulas and failure modes',
      'the loss and the functional it rewards'])))

F('One-step forecasters of the FRED-MD series', L(
    ('Data',
     ['FRED-MD: monthly US macroeconomic panel of \\refMN',
      'all series transformed to stationarity (growth rates, differences)']),
    ('Historical mean and naive',
     [Eq('\\hat y_{t+1|t} = \\bar y_t = \\frac{1}{t}\\sum_{s=1}^{t} y_s, \\qquad \\hat y_{t+1|t} = y_t')]),
    ('AR(1) by least squares',
     [Eq('y_s = c + \\phi\\, y_{s-1} + \\varepsilon_s, \\qquad \\hat y_{t+1|t} = \\hat c_t + \\hat\\phi_t\\, y_t'),
      '$\\hat c_t, \\hat\\phi_t$: least-squares estimates on $y_1, \\dots, y_t$',
      'nests the mean ($\\phi = 0$) and the naive ($c = 0$, $\\phi = 1$)']),
    ('Mean of the last 12 months',
     [Eq('\\hat y_{t+1|t} = \\frac{1}{12}\\sum_{j=0}^{11} y_{t-j}')])), 'small')

F('Summaries in the ranking', L(
    ('Seven summaries of the same forecasts',
     ['scale-dependent: mean MAE and mean RMSE across series',
      'scaled: mean MASE and mean RMSSE',
      'relative MAE against the naive: arithmetic and geometric mean',
      'share of series on which a forecaster is not the best']),
    ('Definitions',
     ['scaled and relative measures: following slides']),
    ('Ranking within each row',
     ['rank 1 is the best',
      'the summary value is in brackets'])), 'small')

chart('Rankings of one-step forecasters under alternative summaries', 'aits_ch1_metric_ranks', 'AITS_ch1_error_measures', [
    ('FRED-MD, @{m.n} series without gaps',
     ['all observed from 1960',
      '@{m.months} monthly origins, @{m.first} to @{m.last}',
      'expanding estimation window, one-step forecasts'])], h='0.54\\textheight')

interp('the rankings (1/2)', [
    ('No percentage measures in this ranking',
     ['the transformed series are growth rates and differences',
      'they have no natural zero and change sign',
      '@{m.nzero} target values are exactly zero, in @{m.ninf} series']),
    ('Where percentage measures apply',
     ['positive data measured from a natural zero, such as the load',
      'their failure modes: next slides']),
    ('Scale-dependent: naive first',
     ['the mean RMSE across series is dominated by the series with the largest scale'])])

interp('the rankings (2/2)', [
    ('Scaled and relative measures agree',
     ['MASE, RMSSE and the geometric mean of relative MAE',
      'AR(1) first (MASE @{m.ar.mase})',
      'then the 12-month mean, then the naive forecast']),
    ('Choose the measure in advance',
     ['seven summaries and four forecasters leave room for choice',
      'a favourable ranking can be found after the fact'])])

F('Classes of error measures', table(
    'llll', '\\textbf{Class} & \\textbf{Unit of error} & \\textbf{Measures} & \\textbf{Failure mode}',
    ['Scale-dependent & $e_t$ & MAE, RMSE & no averaging across scales',
     'Percentage & $p_t = 100\\,e_t/y_t$ & MAPE, sMAPE & undefined or explosive near $y_t = 0$',
     'Relative & $r_t = e_t/e^*_t$ & relative MAE & unstable when $e^*_t \\approx 0$',
     'Scaled & $q_t = e_t/s$ & MASE, RMSSE & needs a non-constant training window'],
    size='footnotesize') + L(
    ('Classification of \\refHK',
     ['$e^*_t$: error of a benchmark forecast at $t$',
      '$s$: in-sample scale computed on training data'])), 'small')

F('Scale-dependent measures', L(
    ('MAE and RMSE over $T$ forecasts',
     [Eq('\\mathrm{MAE} = \\frac{1}{T}\\sum_{t=1}^{T}|e_t|, \\qquad \\mathrm{RMSE} = \\Big(\\frac{1}{T}\\sum_{t=1}^{T} e_t^2\\Big)^{1/2}'),
      '$e_t = y_t - \\hat y_t$: forecast error',
      '$T$: number of forecasts evaluated']),
    ('Units and weighting',
     ['MAE: the average absolute error, in the unit of the data',
      'RMSE: weights large errors more',
      'always $\\mathrm{RMSE} \\ge \\mathrm{MAE}$']),
    ('Limitation',
     ['an average across series is dominated by the series with the largest scale'])))

F('Percentage errors', L(
    ('Mean absolute percentage error',
     [Eq('\\mathrm{MAPE} = \\frac{100}{T}\\sum_{t=1}^{T}\\left|\\frac{y_t - \\hat y_t}{y_t}\\right|'),
      'unit-free',
      'meaningful only for data with a natural zero',
      'not for Celsius temperatures or growth rates']),
    ('Failure modes \\refHK',
     ['undefined for $y_t = 0$, explosive for $y_t$ near 0',
      'positive data: an under-forecast costs at most 100\\%',
      'an over-forecast is unbounded']),
    ('Downward bias',
     ['forecasts chosen to minimise MAPE are systematically too low'])))

F('Symmetric percentage error (sMAPE)', L(
    ('Definition in M3 and M4 \\refMSAb',
     [Eq('\\mathrm{sMAPE} = \\frac{1}{T}\\sum_{t=1}^{T}\\frac{200\\,|y_t - \\hat y_t|}{|y_t| + |\\hat y_t|}'),
      'each term (sAPE) lies between 0 and 200',
      'it was meant to remove the asymmetry of the MAPE']),
    ('Properties \\refGL',
     ['symmetric in ratios: $\\hat y = 2y$ and $\\hat y = y/2$ give the same sAPE',
      'not symmetric in differences',
      'under-forecasts cost more than over-forecasts of the same size',
      'for $y_t = 0$ every non-zero forecast receives the maximum 200'])), 'small')

F('Worked example: APE and sAPE for $y = 100$', L(
    ('Over-forecast by 50: $\\hat y = 150$',
     [Eq('\\mathrm{APE} = 100\\,\\frac{|100 - 150|}{100} = 50, \\qquad \\mathrm{sAPE} = \\frac{200 \\cdot 50}{100 + 150} = @{s.over}'),
      'APE: absolute percentage error, one term of the MAPE']),
    ('Under-forecast by 50: $\\hat y = 50$',
     [Eq('\\mathrm{APE} = 50, \\qquad \\mathrm{sAPE} = \\frac{200 \\cdot 50}{100 + 50} = @{s.under}')]),
    ('Comparison',
     ['the APE gives both errors the same value',
      'the sAPE gives the under-forecast a larger one'])), 'small')

chart('Absolute and symmetric percentage errors', 'aits_ch1_smape', 'AITS_ch1_error_measures', [
    ('Actual value $y = 100$',
     ['each error as a function of the forecast $\\hat y$'])])

interp('the two percentage errors', [
    ('APE: linear, unbounded above',
     ['for $\\hat y \\to 0$ it tends to 100']),
    ('sAPE: bounded by 200',
     ['steeper below the actual value',
      'for $\\hat y = 300$ the APE is 200 and the sAPE @{s.x3}']),
    ('sMAPE as a training loss',
     ['large over-forecasts are penalised little',
      'it is unsuitable for fitting models'])])

F('Scaled errors: MASE', L(
    ('Mean absolute scaled error \\refHK',
     [Eq('\\mathrm{MASE} = \\frac{\\frac{1}{T}\\sum_{t}|e_t|}{\\frac{1}{n-m}\\sum_{i=m+1}^{n}|y_i - y_{i-m}|}'),
      'denominator: in-sample MAE of the one-step seasonal naive forecast',
      '$m$: seasonal period, $n$: number of training observations',
      '$m = 1$ gives the non-seasonal naive scale']),
    ('Interpretation',
     ['the error in units of a naive in-sample error',
      'MASE $< 1$: better than that naive benchmark',
      'defined unless the training data are constant',
      'averaging across series is meaningful']),
    ('Scale from the training window',
     ['the scale is computed on the training window of each origin',
      'a scale computed on the test period puts test information into the measure'])), 'footnotesize')

F('Scaled errors: RMSSE', L(
    ('Root mean squared scaled error',
     [Eq('\\mathrm{RMSSE} = \\left(\\frac{\\frac{1}{T}\\sum_{t} e_t^2}{\\frac{1}{n-1}\\sum_{i=2}^{n}(y_i - y_{i-1})^2}\\right)^{1/2}'),
      'the measure of the M5 competition \\refMSAc',
      'denominator: in-sample mean squared error of the one-step naive forecast']),
    ('Squared errors and the mean',
     ['a squared-error measure: optimal for forecasts of the mean (later in this section)',
      'suited to intermittent sales with many zeros',
      'there absolute errors would favour a forecast of zero'])))

F('Worked example: MASE of one forecast day', L(
    ('Wednesday @{ex.day}, seasonal naive',
     ['forecasts of the 24 hours of the day',
      'MAE of the day: lag 24 @{ex.mae24} MW, lag 168 @{ex.mae168} MW']),
    ('Scale: in-sample seasonal naive',
     [Eq('s = \\frac{1}{n - 24}\\sum_{i=25}^{n}|y_i - y_{i-24}| = @{ex.scale}\\ \\text{MW}'),
      'one-step seasonal naive with $m = 24$ on the 28 training days']),
    ('MASE of the day',
     [Eq('\\mathrm{MASE}_{24} = \\frac{@{ex.mae24}}{@{ex.scale}} = @{ex.mase24}, \\qquad \\mathrm{MASE}_{168} = \\frac{@{ex.mae168}}{@{ex.scale}} = @{ex.mase168}'),
      'the averages over all @{b.n} days are in the baseline table'])), 'small')

F('Relative measures and their aggregation', L(
    ('Relative MAE of A against B',
     [Eq('\\mathrm{rel}_i = \\frac{\\mathrm{MAE}_{A,i}}{\\mathrm{MAE}_{B,i}}, \\qquad \\mathrm{GM} = \\exp\\Big(\\frac{1}{N}\\sum_{i=1}^{N}\\ln \\mathrm{rel}_i\\Big)'),
      'A: method, B: benchmark, $i$: series, $N$: number of series',
      'GM: geometric mean of the ratios (AvgRelMAE of \\refDF)']),
    ('Interpretation',
     ['$\\mathrm{rel}_i = 0.8$: 20\\% less absolute error than the benchmark on series $i$',
      'GM is symmetric: $\\mathrm{GM}(A/B) = 1/\\mathrm{GM}(B/A)$']),
    ('No ratios of single errors',
     ['$e_t/e^*_t$ is unstable when the benchmark error $e^*_t$ is near zero'])), 'small')

F('Bias of arithmetic means of ratios', L(
    ('Arithmetic and harmonic means',
     [Eq('\\frac{1}{N}\\sum_{i}\\mathrm{rel}_i \\cdot \\frac{1}{N}\\sum_{i}\\frac{1}{\\mathrm{rel}_i} \\;\\ge\\; 1'),
      'the inequality between arithmetic and harmonic means',
      'equality only if all ratios are equal']),
    ('Effect on comparisons \\refDF',
     ['A can look worse than B and B worse than A under the arithmetic mean',
      'the bias is against the method in the numerator']),
    ('The geometric mean has no such bias',
     ['it averages $\\ln\\mathrm{rel}_i$, which is antisymmetric in A and B'])))

chart('Arithmetic and geometric means of relative MAE', 'aits_ch1_relmae', 'AITS_ch1_error_measures', [
    ('Relative MAE of AR(1) against naive',
     ['one ratio for each of the @{m.n} FRED-MD series'])])

interp('the aggregation', [
    ('Arithmetic means in both directions',
     ['AR(1)/naive: @{m.am1}',
      'naive/AR(1): @{m.am2}, not the reciprocal of the first']),
    ('Geometric mean',
     ['AR(1)/naive @{m.gm}, hence naive/AR(1) = @{m.gm2} exactly']),
    ('Same direction here, different size',
     ['AR(1) has the smaller MAE on @{m.share}\\% of the series',
      'for close methods the arithmetic mean can reverse the comparison'])])

F('Loss functions and consistent point forecasts', L(
    ('Consistent scoring function \\refGn',
     [Eq('\\mathbb{E}_F\\, S\\left(T(F), Y\\right) \\le \\mathbb{E}_F\\, S(x, Y) \\quad \\text{for all } x \\text{ and } F'),
      '$S(x, y)$: scoring function',
      '$x$: point forecast, $Y \\sim F$: outcome',
      '$T(F)$: a property of $F$ (mean, median, quantile)',
      'strictly consistent: equality only for $x = T(F)$']),
    ('Interpretation',
     ['reporting $T(F)$ is optimal whatever the true distribution $F$']),
    ('Recommendation of \\refGn',
     ['specify the scoring function ex ante',
      'or ask for a functional and score it consistently'])), 'small')

chart('Squared, absolute and pinball losses', 'aits_ch1_losses', 'AITS_ch1_error_measures', [
    ('Loss as a function of the error $e = y - x$',
     ['squared error: symmetric, grows fast with large errors',
      'absolute error: symmetric, linear',
      'pinball loss ($\\tau = 0.9$): under-forecasts cost nine times more'])], h='0.5\\textheight')

chart('Normal law of errors', 'aits_ch1_law_normal', 'AITS_ch1_error_measures', [
    ('Gauss (1809): errors with density $\\varphi(e) = \\frac{1}{\\sigma\\sqrt{2\\pi}}\\, e^{-e^2/(2\\sigma^2)}$',
     ['the likelihood of $n$ errors is maximised by minimising $\\sum_i e_i^2$',
      'normal errors lead to least squares and to the mean'])], h='0.5\\textheight')

D.frame('Squared loss and the mean', cols(
    L(('Squared error: the mean',
       [Eq('\\frac{d}{dx}\\,\\mathbb{E}(Y - x)^2 = -2\\,\\mathbb{E}(Y - x) = 0 \\;\\Rightarrow\\; x^* = \\mathbb{E}Y'),
        '$x^*$: the optimal point forecast']),
      ('Least squares',
       ['Gauss and Legendre: minimising squared residuals',
        'RMSE and RMSSE reward forecasts of the conditional mean']),
      ('Bregman losses',
       ['all losses consistent for the mean form one family',
        'see ATS, Chapter 1'])),
    ph('gauss', 'Carl Friedrich Gauss (1777--1855)', h='0.48\\textheight'), '0.62', '0.34'))

chart('Laplace law of errors', 'aits_ch1_law_laplace', 'AITS_ch1_error_measures', [
    ('Laplace (1774): errors with density $f(e) = \\frac{1}{2b}\\, e^{-|e|/b}$',
     ['the likelihood of $n$ errors is maximised by minimising $\\sum_i |e_i|$',
      'Laplace errors lead to least absolute deviations and to the median'])], h='0.5\\textheight')

D.frame('Absolute loss and the median', cols(
    L(('Absolute error: the median',
       [Eq('\\frac{d}{dx}\\,\\mathbb{E}|Y - x| = F(x) - \\left(1 - F(x)\\right) = 0 \\;\\Rightarrow\\; F(x^*) = \\tfrac12'),
        '$F$: distribution function of $Y$']),
      ('Least absolute deviations',
       ['Laplace: minimising absolute deviations',
        'MAE and MASE reward forecasts of the conditional median']),
      ('MAPE',
       ['consistent for a ``median of order $-1$\'\' \\refGn',
        'below the median for positive data'])),
    ph('laplace', 'Pierre-Simon Laplace (1749--1827)', h='0.48\\textheight'), '0.62', '0.34'))

F('Pinball loss and quantiles', L(
    ('Pinball loss at level $\\tau$',
     [Eq('\\rho_\\tau(y, q) = \\left(\\tau - \\mathbf{1}\\{y < q\\}\\right)(y - q), \\qquad \\tau \\in (0, 1)'),
      '$q$: quantile forecast',
      '$\\mathbf{1}\\{y < q\\}$: 1 if the forecast is above the outcome, 0 otherwise']),
    ('Asymmetric costs',
     ['under-forecasts cost $\\tau$ per unit, over-forecasts $1 - \\tau$',
      'the expected loss is minimised by the $\\tau$-quantile $F^{-1}(\\tau)$']),
    ('Probabilistic scores built on it',
     ['interval and quantile scores',
      'CRPS (continuous ranked probability score): Chapter 4'])))

chart('Mean, median and quantile corrections of the seasonal naive forecast', 'aits_ch1_elicit', 'AITS_ch1_error_measures', [
    ('Romanian load, @{e.n} day-ahead hours',
     ['seasonal naive (lag 168) plus a correction',
      'mean, median or 0.9-quantile of its errors at the same hour of the week',
      'errors of the previous 8 weeks'])], h='0.5\\textheight')

interp('the corrections', [
    ('Each loss rewards its functional',
     ['pinball loss ($\\tau = 0.9$): the quantile correction wins',
      'mean and median lose @{e.pin.mean}\\% and @{e.pin.med}\\%',
      'squared and absolute loss: the quantile correction loses @{e.sq.q9}\\% and @{e.abs.q9}\\%']),
    ('Mean and median almost tied',
     ['the errors are nearly symmetric (skewness @{e.skew})',
      'with eight past errors the median is the noisier estimate',
      'it loses @{e.abs.med}\\% under absolute loss']),
    ('Report the loss with the result',
     ['which correction is best depends on the loss used in evaluation'])], size='footnotesize')

qa([('The question',
     ['two papers compare the same two methods on the M4 data',
      'their rankings are opposite: which one is right?']),
    ('The detail',
     ['one reports sMAPE, the other MASE'])],
   [('Neither, without a stated loss',
     ['sMAPE and MASE reward different properties',
      'the sMAPE is also distorted by its bound and asymmetry']),
    ('The use of the forecast defines the loss',
     ['for a point forecast of the mean: a squared-error scaled measure such as RMSSE']),
    ('A measure-dependent ranking is weak',
     ['report several measures',
      'add a statistical comparison (Chapter 13)'])])

recap('error measures', [
    ('Four classes \\refHK',
     ['scale-dependent, percentage, relative, scaled',
      'each with its own failure mode']),
    ('Percentage measures',
     ['fail near zero',
      'the sMAPE is bounded and asymmetric']),
    ('Relative errors: geometric mean \\refDF',
     ['scales computed on training data only']),
    ('The loss defines the functional \\refGn', []),
    ('Next: validation',
     ['task, baseline and loss are now fixed',
      'how is out-of-sample error estimated from dependent data?'])])

# =============================================================================
# 4. VALIDATION FOR DEPENDENT DATA
# =============================================================================
D.section('Validation for dependent data')

F('Motivation and scope of validation for dependent data', L(('Question: out-of-sample error',
       ['how is it estimated from one dependent series?',
        'observations are autocorrelated',
        'the future is not exchangeable with the past']),
      ('The quantity to estimate',
       ['the error measure is fixed',
        'its expected value on new data is unknown']),
      ('Outline',
       ['single holdout against rolling origin',
        'when $K$-fold CV is valid: \\refBHK',
        'a replication of their Monte Carlo study',
        'overlapping targets: purging and embargo'])))

chart('Single holdouts and the rolling origin', 'aits_ch1_holdout', 'AITS_ch1_validation', [
    ('Ratio of MAE: lag 168 over lag 24',
     ['seasonal naive forecasts of the Romanian load',
      '@{ho.n} consecutive 4-week holdout blocks',
      'dashed line: all origins of the period'])], h='0.5\\textheight')

interp('the holdout blocks', [
    ('The ranking depends on the block',
     ['lag 168 wins on @{ho.share}\\% of the blocks',
      'lowest ratio @{ho.min}, block starting @{ho.minb}',
      'highest ratio @{ho.max}, block starting @{ho.maxb}']),
    ('Rolling origin over the period: @{ho.full}',
     ['the average over many origins',
      'far less sensitive to one unusual month']),
    ('A single holdout picks one ratio',
     ['the January 2025 block contains the New Year holidays',
      'it reverses the ranking'])])

F('Holdout and rolling origin', L(
    ('Holdout: one origin, one test block',
     [Eq('\\mathcal{T}_{\\mathrm{train}} = \\{1, \\dots, t_0\\}, \\qquad \\mathcal{T}_{\\mathrm{test}} = \\{t_0 + 1, \\dots, t_0 + P\\}'),
      '$t_0$: origin, $P$: length of the test block',
      'repeated use turns it into a validation block \\refTash']),
    ('Rolling origin: $t_1 < \\dots < t_J$',
     [Eq('\\widehat{\\mathrm{MAE}}(h) = \\frac{1}{J}\\sum_{j=1}^{J}\\left|y_{t_j+h} - \\hat y_{t_j+h|t_j}\\right|'),
      'origins fixed in advance',
      '$J$: number of origins',
      'one error per origin and horizon',
      'TSA, Chapter 4 calls it time-series cross-validation',
      'comparison of estimation schemes on real series: \\refCTM'])), 'small')

WIN = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, x=0.42cm, y=0.42cm]
\node[anchor=east] at (-0.3, 0) {expanding};
\node[anchor=east] at (-0.3, -3.6) {sliding};
\foreach \j in {0,1,2} {
  \pgfmathsetmacro{\e}{8+2*\j}
  \fill[MainBlue!35] (0, -\j*0.9) rectangle (\e, -\j*0.9-0.6);
  \fill[IDAred!60] (\e, -\j*0.9) rectangle (\e+2, -\j*0.9-0.6);
  \fill[MainBlue!35] (2*\j, -3.6-\j*0.9) rectangle (\e, -3.6-\j*0.9-0.6);
  \fill[IDAred!60] (\e, -3.6-\j*0.9) rectangle (\e+2, -3.6-\j*0.9-0.6);
}
\draw[-{Latex}] (0, -6.6) -- (17, -6.6) node[right] {time};
\fill[MainBlue!35] (18.5, -0.6) rectangle (19.3, -0.1); \node[anchor=west] at (19.4, -0.35) {training window};
\fill[IDAred!60] (18.5, -1.5) rectangle (19.3, -1.0); \node[anchor=west] at (19.4, -1.25) {test block (horizons $1, \dots, H$)};
\end{tikzpicture}
\end{center}
'''
F('Expanding and sliding training windows', WIN + L(
    ('Two window types',
     ['expanding: $\\mathcal{T}_j = \\{1, \\dots, t_j\\}$',
      'sliding: $\\mathcal{T}_j = \\{t_j - n + 1, \\dots, t_j\\}$, with fixed length $n$',
      'a sliding window adapts to structural change, at the cost of higher variance'])), 'footnotesize')

F('Refit frequency and gap', L(
    ('Refit every $k$-th origin',
     [Eq('\\hat\\theta_{j} = \\hat\\theta\\left(\\mathcal{T}_{k\\lfloor (j-1)/k \\rfloor + 1}\\right), \\qquad \\hat y_{t_j+h|t_j} = f\\left(y_{1:t_j}; \\hat\\theta_j\\right)'),
      '$k$: refit frequency, $\\lfloor \\cdot \\rfloor$: integer part',
      'between refits the model is applied to new data with old parameters']),
    ('Gap $g$ before the origin',
     [Eq('\\mathcal{T}_j^{(g)} = \\{\\dots, t_j - g\\}'),
      'the last $g$ observations before the origin are not used',
      'it models a publication lag, or an embargo between training and test data'])), 'small')

F('Validity of $K$-fold CV for time series', L(
    ('Embedded series',
     ['rows $(\\mathbf{x}_t\', y_t)$ with $\\mathbf{x}_t = (y_{t-1}, \\dots, y_{t-p})\'$',
      '$K$-fold CV leaves out whole rows of this matrix']),
    ('Concern: neighbours on both sides \\refBB',
     ['test rows have training neighbours before and after them',
      '$h$-block CV removes $h$ rows on each side of a test row \\refBCN',
      '$hv$-block CV: \\refRac']),
    ('Result of \\refBHK, Section 3',
     [Eq('y_t = g(\\mathbf{x}_t, \\theta) + \\varepsilon_t, \\qquad \\mathbb{E}\\left(\\varepsilon_t \\mid \\varepsilon_{t-1}, y_{t-1}, \\varepsilon_{t-2}, \\dots\\right) = 0'),
      'Theorem 1: errors form a martingale difference sequence',
      'then the CV estimate of the prediction error is consistent',
      'practical check: Ljung--Box test on the CV residuals'])), 'footnotesize')

F('Case study: design of Bergmeir, Hyndman and Koo (2018) (1/2)', L(
    ('Series and splits (Section 4.1)',
     ['length 200',
      'in-set: the first 140 values',
      'out-set: the last 60 values',
      'all series shifted to be positive (minus the minimum, plus one)']),
    ('Procedures on the in-set (Section 4.3)',
     ['5-fold CV and LOOCV on the embedded rows',
      'nonDepCV: 5-fold CV without training rows within lag $p = 5$ of a test row',
      'OOS: out-of-sample evaluation on the last 20\\% of the in-set']),
    ('Models (Section 4.4)',
     ['linear AR(1) to AR(5) by least squares',
      'multilayer perceptron (MLP): up to 5 lags, 5 hidden units',
      'MLP weight decay 0.00316'])), 'small')

F('Case study: design of Bergmeir, Hyndman and Koo (2018) (2/2)', L(
    ('Processes, 1000 trials each (Section 4.5)',
     ['stationary AR(3) and invertible MA(1), new coefficients in every trial',
      'AR and MA roots real, modulus uniform on [1.1, 5], random sign',
      'Gaussian noise with unit variance',
      'seasonal AR(12) fitted to US accidental deaths 1973--1978',
      'its noise: Gaussian with the residual standard deviation (@{bh.sd})']),
    ('Criterion: error of the error estimate',
     [Eq('\\mathrm{MAPAE} = \\frac{1}{M}\\sum_{j=1}^{M}\\left|\\widehat{PE}_j - PE_j\\right|, \\qquad \\mathrm{MPAE} = \\frac{1}{M}\\sum_{j=1}^{M}\\left(\\widehat{PE}_j - PE_j\\right)'),
      '$PE_j$: RMSE of the in-set model on the out-set of trial $j$',
      '$\\widehat{PE}_j$: its estimate by a procedure',
      '$M$: number of trials',
      'MAPAE measures precision, MPAE measures bias'])), 'footnotesize')

chart('Precision of cross-validation and out-of-sample error estimates', 'aits_ch1_bhk', 'AITS_ch1_bhk_replication', [
    ('MAPAE of the RMSE estimate',
     ['by fitted AR order, linear AR models, series length 200',
      '@{bh.reps} trials per process',
      'solid: replication, dashed: \\refBHK, Table 1'])], h='0.56\\textheight')

interp('the replication (1/2)', [
    ('Correct models: CV beats OOS',
     ['AR(3) process, AR(3) model',
      'MAPAE @{bh.ar3.5foldcv.3} (5-fold CV) against @{bh.ar3.oos.3} (OOS)',
      'the bias of both is small']),
    ('nonDepCV is the least precise',
     ['removing rows within lag 5 of a test row leaves few training rows',
      'MAPAE @{bh.ar3.nondepcv.5} for AR(5)']),
    ('Underfitting: the CV advantage vanishes',
     ['seasonal AR(12) process, AR orders up to 5',
      'MAPAE @{bh.ar12.5foldcv.3} (CV) against @{bh.ar12.oos.3} (OOS)'])])

F('Replicated Table 1 of Bergmeir, Hyndman and Koo (2018)', table(
    'llrrrr', '\\textbf{DGP} & \\textbf{Procedure} & \\textbf{MAPAE, replication} & \\textbf{MAPAE, paper} & \\textbf{MPAE, replication} & \\textbf{MPAE, paper}',
    ['AR(3) & 5-fold CV & @{bh.ar3.5foldcv.3} & @{bp.ar3.5foldcv.3} & @{bh.ar3.5foldcv.3.b} & @{bp.ar3.5foldcv.3.b}',
     'AR(3) & LOOCV & @{bh.ar3.loocv.3} & @{bp.ar3.loocv.3} & @{bh.ar3.loocv.3.b} & @{bp.ar3.loocv.3.b}',
     'AR(3) & nonDepCV & @{bh.ar3.nondepcv.3} & @{bp.ar3.nondepcv.3} & @{bh.ar3.nondepcv.3.b} & @{bp.ar3.nondepcv.3.b}',
     'AR(3) & OOS & @{bh.ar3.oos.3} & @{bp.ar3.oos.3} & @{bh.ar3.oos.3.b} & @{bp.ar3.oos.3.b}',
     '\\midrule MA(1) & 5-fold CV & @{bh.ma1.5foldcv.3} & @{bp.ma1.5foldcv.3} & @{bh.ma1.5foldcv.3.b} & @{bp.ma1.5foldcv.3.b}',
     'MA(1) & OOS & @{bh.ma1.oos.3} & @{bp.ma1.oos.3} & @{bh.ma1.oos.3.b} & @{bp.ma1.oos.3.b}',
     '\\midrule AR(12) & 5-fold CV & @{bh.ar12.5foldcv.3} & @{bp.ar12.5foldcv.3} & @{bh.ar12.5foldcv.3.b} & @{bp.ar12.5foldcv.3.b}',
     'AR(12) & OOS & @{bh.ar12.oos.3} & @{bp.ar12.oos.3} & @{bh.ar12.oos.3.b} & @{bp.ar12.oos.3.b}'],
    size='scriptsize') + L(
    ('Fitted model: AR(3) in every row',
     ['RMSE columns of the paper',
      'conclusion of the paper (Section 7): CV is preferable to OOS',
      'provided the models fit the data well'])), 'footnotesize')

interp('the replication (2/2)', [
    ('Bias under misspecification',
     ['seasonal AR(12), replication: MPAE @{bh.ar12.5foldcv.3.b} (CV), @{bh.ar12.oos.3.b} (OOS)',
      'the paper: larger negative bias of CV, @{bp.ar12.5foldcv.3.b} against @{bp.ar12.oos.3.b}',
      'the paper describes its seasonal process only qualitatively']),
    ('Nonlinear model, @{bh.mlp} trials',
     ['MLP with 3 lags on the AR(3) process',
      'MAPAE @{bhm.ar3.5foldcv.3} (CV) against @{bhm.ar3.oos.3} (OOS)',
      'bias @{bhm.ar3.5foldcv.3.b} against @{bhm.ar3.oos.3.b}']),
    ('Recommendation',
     ['$K$-fold CV for flexible autoregressions with uncorrelated errors',
      'check the CV residuals'])], size='footnotesize')

F('Overlapping targets', L(
    ('Target: mean load of the next $h$ days',
     [Eq('y^{(h)}_t = \\frac{1}{h}\\sum_{j=1}^{h} y_{t+j}, \\qquad \\mathrm{Cov}\\left(y^{(h)}_t, y^{(h)}_{t+1}\\right) \\ne 0'),
      'neighbouring rows share $h - 1$ target days',
      'the forecast errors are MA($h - 1$)']),
    ('Consequence for random $K$-fold CV',
     ['a test row has training neighbours with almost the same target and inputs',
      'the condition of \\refBHK\\ fails by construction'])))

F('Purging and embargo', L(
    ('Purging (\\refLdP, Chapter 7)',
     [Eq('\\mathcal{T}^{(g)}_k = \\left\\{s \\notin \\mathcal{V}_k : \\min_{t \\in \\mathcal{V}_k}|s - t| > g\\right\\}'),
      'remove training rows whose targets overlap a test target',
      '$\\mathcal{V}_k$: rows of test fold $k$, $g$: gap in days',
      '$g \\ge h$ removes all target overlap']),
    ('Embargo after each test block',
     ['remove also the rows right after the block',
      'their inputs contain information from the test period',
      'inputs built from moving averages need a larger gap']),
    ('Blocked folds',
     ['contiguous test blocks',
      'purging then removes only rows at the block edges'])), 'small')

PURGE = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, x=0.45cm, y=0.45cm]
\fill[MainBlue!35] (0,0) rectangle (9,0.8);
\fill[Amber!70] (9,0) rectangle (11,0.8);
\fill[IDAred!60] (11,0) rectangle (16,0.8);
\fill[Amber!40] (16,0) rectangle (18.5,0.8);
\fill[MainBlue!35] (18.5,0) rectangle (26,0.8);
\node at (4.5,1.3) {training}; \node at (10,1.3) {purged}; \node at (13.5,1.3) {test fold $\mathcal{V}_k$};
\node at (17.25,1.3) {embargo}; \node at (22.25,1.3) {training};
\draw[decorate, decoration={brace, amplitude=3pt, mirror}] (9,-0.1) -- (11,-0.1) node[midway, below=3pt] {$g$};
\draw[decorate, decoration={brace, amplitude=3pt, mirror}] (16,-0.1) -- (18.5,-0.1) node[midway, below=3pt] {$g$};
\draw[-{Latex}] (0,-1.4) -- (26.5,-1.4) node[right] {time};
\end{tikzpicture}
\end{center}
'''
F('Purging and embargo around one test fold', PURGE + L(
    ('Training set of a contiguous test fold',
     [Eq('\\mathcal{T}_k = \\left\\{t : t < \\min \\mathcal{V}_k - g\\right\\} \\cup \\left\\{t : t > \\max \\mathcal{V}_k + g\\right\\}'),
      '$\\mathcal{V}_k$: rows (origins) of test fold $k$',
      '$\\min\\mathcal{V}_k$, $\\max\\mathcal{V}_k$: its first and last row',
      '$g$: gap in rows, purged before the fold and embargoed after it']),
    ('Choice of the gap',
     ['$g \\ge h$ for $h$-step targets: no training target overlaps a test target',
      'add the longest input window when inputs are moving averages'])), 'footnotesize')

chart('Cross-validation of a 7-day-ahead model with overlapping targets', 'aits_ch1_purge', 'AITS_ch1_validation', [
    ('Daily load, 7-day-ahead mean',
     ['development sample @{pu.first} to @{pu.last} (@{pu.nin} rows)',
      'target: mean load of the next 7 days',
      'random forest on the 7- and 28-day moving averages and the last day'])], h='0.46\\textheight')

interp('purging and embargo', [
    ('Shuffled CV without gap: too optimistic',
     ['MAE @{pu.s0} MW, @{pu.r0}\\% below the rolling-origin error (@{pu.roll} MW)',
      'rolling origin on the last in-set year',
      'a 1-day gap gives @{pu.s1} MW, a 3-day gap @{pu.s3} MW']),
    ('Purged shuffled CV: few rows left',
     ['@{pu.n0} training rows per fold without a gap',
      '@{pu.n3} with 3 days, @{pu.n7} with 7']),
    ('Blocked folds, 7-day purge and embargo',
     ['MAE @{pu.b7} MW with @{pu.nb7} training rows per fold']),
    ('Change over time remains',
     ['the in-set model has MAE @{pu.oos} MW in 2025--2026',
      'resampling within the development sample cannot measure this change'])], size='footnotesize')

qa([('The question',
     ['can a random forest for the load be tuned by random 5-fold CV?'])],
   [('One-step targets: yes',
     ['if the errors are uncorrelated \\refBHK',
      'check the CV residuals with a Ljung--Box test']),
    ('Multi-day targets: no',
     ['also for overlapping inputs',
      'use blocked folds with purging and embargo of at least $h$']),
    ('A final test on later data',
     ['needed in both cases',
      'a rolling-origin test on a period that played no role in tuning'])])

recap('validation for dependent data', [
    ('A single holdout can reverse a ranking',
     ['a rolling origin with origins fixed in advance averages over many']),
    ('When $K$-fold CV is valid \\refBHK',
     ['autoregressions with uncorrelated errors',
      'the replication reproduces the ordering of their Table 1']),
    ('Overlapping targets \\refLdP',
     ['purging and embargo of at least the horizon']),
    ('Next: leakage',
     ['a valid scheme still fails if future information enters the pipeline',
      'through the features, the pre-processing or the choices'])])

# =============================================================================
# 5. LEAKAGE
# =============================================================================
D.section('Leakage')

F('Motivation and scope of the leakage analysis', L(
    ('Question: how does the future leak in?',
     ['how information from after the origin enters a forecast',
      'through features, pre-processing, model selection or the data themselves']),
    ('Beyond the choice of rows',
     ['a validation scheme decides which rows train the model',
      'leakage concerns what those rows contain']),
    ('Outline',
     ['a leaky load pipeline',
      'definition and taxonomy',
      'two further cases on FRED-MD'])))

chart('Clean and leaky day-ahead pipelines', 'aits_ch1_leak_load', 'AITS_ch1_leakage', [
    ('Ridge regression for each target hour',
     ['@{ll.n} target hours, @{b.first} to @{b.last}',
      'inputs: load 24, 48 and 168 hours earlier, last observed load',
      'calendar inputs: hour and weekday dummies, holiday flag',
      'leaky variants: full-sample scaling, centred moving averages of 24 or 3 hours'])], h='0.44\\textheight')

interp('the load pipelines', [
    ('The clean pipeline improves',
     ['MAE @{ll.clean} MW against @{ll.sn} MW for the seasonal naive',
      '@{ll.gclean}\\% lower']),
    ('Centred averages: false gains',
     ['24 hours: @{ll.c24} MW',
      '3 hours: @{ll.c3} MW, @{ll.gc3}\\% below the seasonal naive',
      'the 3-hour window contains the target itself']),
    ('Full-sample scaling: @{ll.gscale}\\%',
     ['almost no effect for a linear model with stable inputs',
      'under drift the effect can be large'])])

F('Definition of leakage', L(
    ('Leakage \\refKRPS',
     [Eq('\\hat y_{t+h|t} = f\\left(\\mathcal{F}_{t\'}\\right) \\text{ with } t\' > t \\qquad \\text{instead of} \\qquad f\\left(\\mathcal{F}_t\\right)'),
      'information about the target not legitimately available at prediction time',
      '$\\mathcal{F}_{t\'}$: an information set from after the origin',
      'often the full sample $\\mathcal{F}_T$']),
    ('Channels of leakage \\refKRPS',
     ['leaking features: inputs that encode the target',
      'leaking training examples: test rows used for training']),
    ('Survey across science \\refKN',
     ['294 papers in 17 fields affected',
      'a taxonomy of eight types'])), 'small')

F('Taxonomy of leakage and its time-series forms', table(
    TB + 'p{4.6cm}' + TB + 'p{6.9cm}', '\\textbf{Type} \\refKN & \\textbf{Time-series form}',
    ['No clean train--test split & test period used in development',
     'Pre-processing on train and test & full-sample scaling, detrending, decomposition, imputation',
     'Feature selection on train and test & lags or variables chosen on the whole sample',
     'Duplicates & overlapping windows in train and test',
     'Illegitimate features & centred moving averages, target-day aggregates',
     'Temporal leakage & training data after the cut-off (global models)',
     'Non-independence of train and test & overlapping targets without purging',
     'Sampling bias in the test set & test period chosen after seeing results'],
    size='scriptsize'), 'small')

F('Leakage as an information-set violation (1/2)', L(
    ('Full-sample scaling',
     [Eq('\\tilde x_s = \\frac{x_s - \\hat\\mu_T}{\\hat\\sigma_T} \\quad \\text{instead of} \\quad \\tilde x_s = \\frac{x_s - \\hat\\mu_t}{\\hat\\sigma_t}, \\qquad s \\le t'),
      '$\\hat\\mu_T$, $\\hat\\sigma_T$: mean and standard deviation of the whole sample',
      'the whole sample includes the test period']),
    ('Centred moving average of width $w$',
     [Eq('\\bar y^{c}_t = \\frac{1}{w}\\sum_{j=-\\lfloor w/2 \\rfloor}^{\\lceil w/2 \\rceil - 1} y_{t+j}'),
      'it uses $y_{t+1}, \\dots$ after the origin',
      'the trailing average $\\frac1w\\sum_{j=0}^{w-1} y_{t-j}$ is legitimate'])), 'small')

F('Leakage as an information-set violation (2/2)', L(
    ('Model selection on the test set',
     [Eq('\\hat m = \\arg\\min_{m} \\mathrm{MAE}_{\\mathrm{test}}(m) \\;\\Rightarrow\\; \\mathrm{MAE}_{\\mathrm{test}}(\\hat m) \\text{ is biased downwards}'),
      '$m$: candidate model or hyper-parameter',
      'the minimum over many candidates is optimistic']),
    ('Revised data',
     ['$y_s^{(v)}$: value of period $s$ published at date $v$',
      'real time uses $v \\le t$, the latest vintage $v = T$']),
    ('Pretraining overlap',
     ['foundation models: benchmark series inside the pretraining corpus',
      'GIFT-Eval has a pretraining set without its test series \\refGIFT',
      'contamination checks: Chapters 10 and 13'])), 'small')

D.frame('Diffusion indexes and industrial production', cols(
    L(('Forecasting model of \\refSW',
       [Eq('y^{h}_{t+h} = \\alpha_h + \\beta_h\' \\hat F_t + \\sum_{j=0}^{p-1}\\gamma_{hj}\\, \\Delta y_{t-j} + u_{t+h}'),
        '$y^{h}_{t+h} = \\frac{1200}{h}\\ln(\\mathrm{IP}_{t+h}/\\mathrm{IP}_t)$, IP: industrial production',
        'annualised IP growth over $h$ months',
        '$\\hat F_t$: $k$ principal-component factors of a large panel',
        '$\\Delta y_t$: monthly IP growth']),
      ('Benchmark: AR without factors',
       ['the same regression without $\\hat F_t$',
        'here: FRED-MD, @{lf.n} series, $k = 3$, $p = 3$, expanding window'])),
    ph('ford', 'Assembly line, Ford Highland Park plant (1913)', h='0.34\\textheight'), '0.64', '0.32'), 'footnotesize')

F('Recursive and full-sample factors', L(
    ('Clean: factors at each origin',
     [Eq('\\hat F_s^{(t)} = \\hat\\Lambda_t\' \\tilde X_s, \\quad s \\le t, \\qquad \\hat\\Lambda_t = \\text{first } k \\text{ eigenvectors of } \\tfrac1t\\textstyle\\sum_{s \\le t}\\tilde X_s \\tilde X_s\''),
      'estimated from data up to $t$ only',
      '$\\tilde X_s$: panel standardised with means and variances up to $t$',
      '$\\hat\\Lambda_t$: loadings']),
    ('Leaky: one PCA on the full sample',
     [Eq('\\hat F_s^{(T)} = \\hat\\Lambda_T\' \\tilde X_s^{(T)}'),
      'the loadings and the standardisation use data up to 2026']),
    ('Targets',
     ['@{lf.first} to @{lf.last}',
      'horizons $h = 1, 6, 12$ months'])), 'small')

chart('Diffusion-index forecasts of industrial production', 'aits_ch1_leak_fredmd', 'AITS_ch1_leakage', [
    ('MSE relative to the AR benchmark',
     ['factor model against AR, @{lf.nobs} targets, @{lf.first} to @{lf.last}'])])

interp('the diffusion indexes', [
    ('Recursive and full-sample: similar',
     ['relative MSE at $h = 1, 6, 12$',
      'recursive factors: @{lf.1.0}, @{lf.6.0}, @{lf.12.0}',
      'full-sample factors: @{lf.1.1}, @{lf.6.1}, @{lf.12.1}',
      'targets up to 2019: @{lf.1.0.pre}, @{lf.6.0.pre}, @{lf.12.0.pre} and @{lf.1.1.pre}, @{lf.6.1.pre}, @{lf.12.1.pre}']),
    ('Factors at best tie with the AR',
     ['a tie at $h = 1$ up to 2019',
      'worse at longer horizons and once the pandemic months enter']),
    ('Leaks do not always flatter the model',
     ['here the full-sample factors move the relative MSE by a few per cent',
      'up or down'])], size='footnotesize')

F('Revised data and real-time vintages', L(
    ('Real-time data set \\refCS',
     [Eq('y_s^{(v)}: \\text{value of period } s \\text{ as published at date } v, \\qquad v \\ge s'),
      'a forecast at $t$ can only use $\\{y_s^{(t)} : s \\le t\\}$',
      'that is, the vintage of date $t$']),
    ('Pseudo-out-of-sample uses $y_s^{(T)}$',
     ['the latest vintage contains revisions the forecaster could not see']),
    ('Exercise: AR(3) for IP growth',
     ['forecast of the first unpublished month',
      '@{rt.n} quarterly vintage dates from ALFRED, @{rt.first} to @{rt.last}',
      'outcome: the latest published value'])), 'small')

chart('Real-time and pseudo-out-of-sample forecast errors', 'aits_ch1_realtime', 'AITS_ch1_leakage', [
    ('The same AR(3) forecast, two data sets',
     ['fitted on the real-time vintage and on the latest data'])])

interp('the real-time exercise', [
    ('2020 dominates both error series',
     ['RMSE @{rt.rt} (real time) and @{rt.ps} (latest data)',
      'in percentage points of annualised growth']),
    ('Before 2020: real time is worse',
     ['@{rt.rtp} against @{rt.psp}: @{rt.diffp}\\% larger']),
    ('Revisions are large',
     ['the last published monthly growth is revised by @{rt.mad} points on average',
      'largest revision: @{rt.max} points, for @{rt.maxm}',
      'standard deviation of monthly growth: @{rt.sd}'])])

recap('leakage', [
    ('Leakage \\refKRPS, \\refKN',
     ['information not available at prediction time',
      'in features, training rows, pre-processing, choices or data vintages']),
    ('Centred features: false gains',
     ['a @{ll.gclean}\\% gain becomes @{ll.gc3}\\% with a centred 3-hour mean']),
    ('Other leaks move results either way',
     ['full-sample factors, revised data']),
    ('Next: the course protocol',
     ['the four sections become rules applied in every chapter'])])

# =============================================================================
# 6. THE AITS BACKTEST PROTOCOL
# =============================================================================
D.section('The AITS backtest protocol')

F('Motivation and scope of the backtest protocol', L(
    ('Question: what makes a claim checkable?',
     ['the answers of Sections 1--5, written as a protocol']),
    ('Use in the course',
     ['every chapter, seminar and project reports results under this protocol'])))

F('The AITS backtest protocol (1/2)', L(
    ('Registered before any model is fitted',
     ['target, frequency, information set',
      'horizons $1, \\dots, H$, origins $\\mathcal{O}$, test period',
      'baselines: at least naive and seasonal naive for every relevant period',
      'error measures and their aggregation across series']),
    ('Decided on training data only',
     ['features, scaling, imputation, hyper-parameters, model choice',
      'the scales of MASE and RMSSE',
      'window type, refit frequency, gap (publication lag, purging and embargo)'])), 'small')

F('The AITS backtest protocol (2/2)', L(
    ('Reported',
     ['per-horizon tables and averages over origins',
      'relative errors against the baselines, aggregated by geometric means',
      'the number of models tried',
      'a statistical comparison (DM, MCS: Chapter 13)']),
    ('Foundation models',
     ['a pretraining-overlap check before any zero-shot comparison',
      'see Chapters 10 and 13'])))

F('The backtest harness of the course', L(
    ('Origins and backtest',
     ['\\texttt{origins(n, first, step, H)}: origins fixed in advance',
      '\\texttt{backtest(y, models, origins, H, window, size, refit\\_every, gap, m)}',
      'a model is any object with \\texttt{fit(y\\_train)} and \\texttt{predict(history, H)}']),
    ('Baselines and measures',
     ['\\texttt{Mean}, \\texttt{Naive}, \\texttt{SeasonalNaive(m)}, \\texttt{Drift}',
      '\\texttt{summary}, \\texttt{per\\_horizon}: MAE, RMSE, MAPE, sMAPE, MASE, RMSSE',
      '\\texttt{relative(res, \'MAE\', ref)}: geometric and arithmetic means of relative MAE']),
    ('One row per model, origin, horizon',
     ['target and forecast',
      'the training-window scales of MASE and RMSSE'])), 'small')

F('Common pitfalls in forecast evaluation', L(
    ('Checklist of \\refHAB',
     ['benchmarks missing or too weak',
      'error measures undefined for the data',
      'summaries that mix scales',
      'leakage through pre-processing, features or overlapping windows',
      'one test split',
      'non-stationary test periods summarised by one number',
      'conclusions from many comparisons without a statistical test']),
    ('Each item maps to one line of the protocol', [])), 'small')

recap('the backtest protocol', [
    ('Fix the design first',
     ['task, origins, horizons, baselines and measures']),
    ('Everything else on training data', []),
    ('Report fully',
     ['per horizon and against the baselines',
      'with the number of models tried']),
    ('Next: AI for scientific discovery',
     ['the same protocol applies when an AI assistant writes the pipeline'])])

# =============================================================================
# 7. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open question: ML gains without leakage', L(
    ('How large are published ML gains?',
     ['measured under leakage-free evaluation',
      'leakage audits found flawed results in hundreds of papers \\refKN',
      'those audits were outside forecasting',
      'in forecasting the forms are temporal and often invisible in the paper']),
    ('Work needed',
     ['re-running published pipelines under the protocol of Section 6',
      'an AI assistant can speed up the coding',
      'the researcher checks every step'])))

F('AI assistants in the research workflow', L(
    ('Literature',
     ['prompt: ``List papers that forecast hourly electricity load with ML and report MAPE below 2\\%; give DOIs.\'\'',
      'every DOI is checked on Crossref (title, authors, year)']),
    ('Hypothesis and code',
     ['prompt: ``Mark every feature in this list that uses data after the forecast origin.\'\'',
      'prompt: ``Write a scikit-learn pipeline with the paper\'s split and a second one with rolling origins.\'\'']),
    ('Robustness and critique',
     ['prompt: ``Which choices in this pipeline were made on the test data?\'\'']),
    ('Report',
     ['the assistant can write a first draft',
      'each claim, number and reference is then checked'])), 'footnotesize')

F('Checks done by the researcher', L(
    ('Time stamps of every input',
     ['\\texttt{center=True}, \\texttt{fit\\_transform} on the full frame',
      '\\texttt{shuffle=True}, backward-fill imputation']),
    ('Numbers',
     ['every reported number is recomputed by code before it is used']),
    ('Design',
     ['origins, horizons and baselines fixed before the results',
      'the number of variants tried',
      'choosing the best of many on the test data biases the result'])))

F('Mini-case: audit of an assistant-written pipeline', L(
    ('Constructed example',
     ['an assistant asked for ``a strong day-ahead model for the Romanian load\'\'',
      'suppose it adds a centred smoothed load feature',
      'suppose it also scales all data at once']),
    ('Audit on the course data',
     ['centred 3-hour mean: MAE @{ll.c3} MW',
      'clean pipeline @{ll.clean} MW, seasonal naive @{ll.sn} MW',
      'full-sample scaling: a change of @{ll.gscale}\\%, small here but still a leak']),
    ('Validation scheme',
     ['shuffled 5-fold CV of the 7-day model: @{pu.s0} MW',
      'blocked CV with a 7-day purge and embargo: @{pu.b7} MW'])), 'small')

F('Project idea', L(
    ('Re-evaluate a published ML study',
     ['a load or price forecasting study, under the AITS protocol',
      'reconstruct the pipeline and list the time stamp of every input',
      'rolling origins, seasonal naive baselines',
      'MASE and geometric-mean relative MAE per horizon',
      'report the gain before and after removing each leak']),
    ('Doctoral extension: a leakage test',
     ['compare errors on shuffled and on blocked purged folds',
      'calibrate the test by simulation as in \\refBHK']),
    ('Data',
     ['Romanian load and prices (Energy-Charts)',
      'FRED-MD with ALFRED vintages for macro targets'])), 'small')

D.section('Conclusions')

F('Conclusions (1/2)', L(
    ('The task',
     ['a forecast is a function of the information set at the origin',
      'data enter it on their publication date',
      'recursive, direct and MIMO strategies trade bias against variance']),
    ('Baselines',
     ['the seasonal naive with the right period is a strong null',
      'lag 168 on the Romanian load: MASE @{b.sn168.mase}',
      'a rolling weekly mean is a weak comparator for daily load']),
    ('Error measures',
     ['the loss fixes the functional that is rewarded: mean, median, quantile',
      'percentage measures need positive data with a natural zero',
      'relative errors are aggregated with the geometric mean'])), 'small')

F('Conclusions (2/2)', L(
    ('Validation',
     ['a single holdout can reverse a ranking',
      'rolling origins average over many test periods',
      '$K$-fold CV is valid for autoregressions with uncorrelated errors',
      'overlapping targets need purging and embargo']),
    ('Leakage',
     ['a centred 3-hour mean produced a @{ll.gc3}\\% false gain',
      'other leaks move results in either direction']),
    ('Protocol',
     ['task, origins, baselines and measures fixed before any fit',
      'every other choice made on training data',
      'the same rules in every chapter of the course'])), 'small')

D.references(bib(), per=13)
D.write(V)
