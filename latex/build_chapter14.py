r"""
build_chapter14.py -- Chapter 14 of AITS (lecture): forecasting in practice: hierarchies, intermittent demand,
decisions and deployment
=================================================================================================================
Every number @{key} comes from Quantlets/Ch_14/ch14_numbers.json (generate_all_charts.py: hier.py, intermittent.py,
decisions.py, monitor.py, costs.py), from the saved results of Chapters 11 and 13, or from the cited sources.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter14_forecasting_in_practice.tex
Run:
  python3 Quantlets/Ch_14/generate_all_charts.py
  python3 latex/build_chapter14.py && python3 latex/aits_build.py compile 14
"""

import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo, TOKEN    # noqa: E402
import ch14_common as cc                                          # noqa: E402
from ch14_common import bib, load, load_other, date               # noqa: E402


class Eq(str):
    """A display formula placed between bullets."""


def L(*xs):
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


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = cc.PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.42\\textheight', wl='0.58', wr='0.38', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


D = Deck(14, 'lecture', refs=cc.refs())
TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# NUMBERS
# =============================================================================
N = load('ch14_numbers.json')
C13 = load_other(13, 'ch13_numbers.json').get('cmp', {})
V = Values()
P = V.put


def pv(k, p):
    if p < 0.0005:
        V.raw(k, '$<$0.001')
    else:
        P(k, p, 3)


LEV = ['Australia', 'States', 'Zones', 'Regions', 'Purpose', 'States x purpose', 'Zones x purpose',
       'Regions x purpose']
MS = {'BU': 'bu', 'TD': 'td', 'OLS': 'ols', 'WLSs': 'wlss', 'WLSv': 'wlsv', 'MinT(Shrink)': 'mint'}
H = N.get('hier', {})
if H:
    V.int('h.nser', H['n_series'])
    V.int('h.nbot', H['n_bottom'])
    V.int('h.nwin', H['n_windows'])
    V.int('h.nfits', H['ets_fits'])
    P('h.lam', H['lambda_mean'], 2)
    P('h.lamlo', H['lambda_range'][0], 2)
    P('h.lamhi', H['lambda_range'][1], 2)
    P('h.incoh', H['incoh_mean_pct'], 1)
    P('h.incohmax', H['incoh_max_pct'], 1)
    P('h.etsfit', 1000 * H['ets_secs_per_fit'], 0)
    P('h.etsmin', H['ets_secs_total'] / 60, 0)
    P('h.zero', 100 * H['data']['share_zero_bottom'], 1)
    P('h.tot16', H['data']['total_2016'] / 1000, 0)
    for m, s in MS.items():
        for i, lv in enumerate(LEV):
            for c in range(7):
                P(f'h.p.{s}.{i}.{c}', H['pct'][m][lv][c], 1, sign=True)
    for i, lv in enumerate(LEV):
        V.raw(f'h.best.{i}', H['best_112'][lv])
        P(f'h.b.{i}.0', H['base_rmse'][lv][0], 0)
        P(f'h.b.{i}.6', H['base_rmse'][lv][6], 0)
    V.int('h.nmint', sum(H['best_112'][lv] == 'MinT(Shrink)' for lv in LEV))
    if 'fm' in H:
        for k, s in (('TSFM base', 'base'), ('TSFM BU', 'bu'), ('TSFM OLS', 'ols'), ('TSFM WLSs', 'wlss')):
            for i, lv in enumerate(LEV):
                P(f'h.fm.{s}.{i}', H['fm'][k][lv], 1, sign=True)
        P('h.fmser', 1000 * H['fm_secs_per_series'], 1)
        P('h.fmmin', H['fm_secs_total'] / 60, 1)

M = N.get('m5', {})
CL = ['Smooth', 'Erratic', 'Intermittent', 'Lumpy']
if M:
    V.int('m.n', M['n'])
    for c in CL:
        V.int(f'm.cls.{c[:3].lower()}', M['classes'][c])
    P('m.z0', 100 * M['share_zero_test'], 1)
    P('m.zh', 100 * M['share_zero_hist'], 1)
    P('m.adi', M['adi_median'], 2)
    P('m.cv2', M['cv2_median'], 2)
    P('m.pi', M['zinb_pi_median'], 2)
    pt = M['point']
    PK = {'Zero': 'zero', 'Moving average (28 days)': 'ma', 'Seasonal naive (7 days)': 'sn', 'SES': 'ses',
          'Croston': 'cro', 'SBA': 'sba', 'TSB': 'tsb', 'Chronos-2 (median)': 'c2md', 'Chronos-2 (mean)': 'c2mn',
          'Chronos-3 base (median)': 'c3md', 'Chronos-3 base (mean)': 'c3mn', 'TimesFM-3 (median)': 'tfmd',
          'TimesFM-3 (mean)': 'tfmn', 'TiRex-2 (median)': 'txmd', 'TiRex-2 (mean)': 'txmn',
          'DeepAR (NB output, mean)': 'damn', 'DeepAR (NB output, median)': 'damd'}
    for k, s in PK.items():
        if k in pt:
            P(f'm.{s}.mase', pt[k]['mase'], 3)
            P(f'm.{s}.rmsse', pt[k]['rmsse'], 3)
            P(f'm.{s}.mae', pt[k]['mae'], 3)
            P(f'm.{s}.bias', pt[k]['bias'], 3, sign=True)
            for c in CL:
                P(f'm.{s}.mase.{c[:3].lower()}', pt[k]['mase_cls'][c], 3)
    pq = M['prob']
    QK = {'TSB + Poisson': 'tp', 'TSB + NB': 'tn', 'ZINB': 'zi', 'Chronos-2': 'c2', 'Chronos-3 base': 'c3',
          'TimesFM-3': 'tf', 'TiRex-2': 'tx', 'DeepAR (NB output)': 'da'}
    for k, s in QK.items():
        if k in pq:
            P(f'm.q.{s}.spl', pq[k]['spl'], 3)
            P(f'm.q.{s}.cov', 100 * pq[k]['cov80'], 1)
            for c in CL:
                P(f'm.q.{s}.{c[:3].lower()}', pq[k]['spl_cls'][c], 3)
    ls = M['logscore']
    for k, s in (('Poisson (TSB rate)', 'po'), ('NB (TSB rate)', 'nbt'), ('NB (ML, 364 days)', 'nb'),
                 ('ZINB (ML, 364 days)', 'zi')):
        P(f'm.ls.{s}', ls[k], 3)
        for c in CL:
            P(f'm.ls.{s}.{c[:3].lower()}', M['logscore_cls'][k][c], 3)
    nv = M['newsvendor']
    for k, s in QK.items():
        if k in nv:
            for t in ('0.5', '0.8', '0.9'):
                P(f'm.nv.{s}.{t[-1]}', nv[k][t] / 1000, 1)
    for k, s in (('Zero', 'zero'), ('TSB', 'tsb'), ('Chronos-2 (median)', 'c2md'), ('Chronos-2 (mean)', 'c2mn')):
        for t in ('0.5', '0.8', '0.9'):
            P(f'm.nvp.{s}.{t[-1]}', M['newsvendor_point'][k][t] / 1000, 1)
    V.raw('m.nvbest9', M['nv_best']['0.9'])
    P('m.rev', M['revenue_test'] / 1000, 0)
    sc = M['secs']
    P('m.s.cro', 1000 * sc['Croston'] / M['n'], 2)
    P('m.s.c2', 1000 * sc['Chronos-2'] / M['n'], 0)
    P('m.s.c3', 1000 * sc['Chronos-3 base'] / M['n'], 0)
    P('m.s.da', sc['DeepAR (NB output)'] / 60, 0)

B = N.get('bat', {})
BK = {'Perfect foresight': 'pf', 'Daily naive': 'dn', 'Weekly naive': 'wn', 'Expert model': 'ex',
      'Chronos-2': 'c2', 'Chronos-3 base': 'c3', 'TimesFM-3': 'tf', 'TiRex-2': 'tx'}
if B:
    r = B['ro']
    V.int('b.n', r['n_days'])
    V.raw('b.first', date(r['first']))
    V.raw('b.last', date(r['last']))
    P('b.price', r['mean_price'], 0)
    P('b.spread', r['mean_spread'], 0)
    V.int('b.neg', r['neg_hours'])
    P('b.tau', r['tau_mae_profit'], 2)
    V.raw('b.bestp', r['best_profit'])
    V.raw('b.bestm', r['best_mae'])
    V.raw('b.exday', date(r['example_day']))
    for k, s in BK.items():
        e = r['res'][k]
        P(f'b.{s}.mae', e['mae'], 1)
        P(f'b.{s}.prof', e['profit'] / 1000, 1)
        P(f'b.{s}.cap', 100 * e['capture'], 1)
    for k, s in BK.items():
        if k in r['dm_vs_best_profit']:
            d = r['dm_vs_best_profit'][k]
            P(f'b.dm.{s}.t', d['t'], 2)
            pv(f'b.dm.{s}.p', d['p'])
            P(f'b.dm.{s}.d', d['dbar'], 1)
    for k, s in (('Perfect foresight', 'pf'), ('Expert model', 'ex'), ('Chronos-2', 'c2')):
        P(f'b.exd.{s}', r['example'][k], 0)
    for k, s in (('Chronos-2', 'c2'), ('Chronos-3 base', 'c3'), ('TimesFM-3', 'tf'), ('TiRex-2', 'tx')):
        P(f'b.sec.{s}', 1000 * r['secs_per_day'][k], 0)
    V.raw('b.pw', f"{B['battery']['power_mw']:g}")
    V.raw('b.en', f"{B['battery']['energy_mwh']:g}")
    P('b.eta', 100 * B['battery']['eta'], 0)
    FK = {'Naive (Lago et al.)': 'nv', 'LEAR': 'lear', 'LightGBM': 'lgb', 'Chronos-2': 'c2', 'Chronos-3 base': 'c3',
          'TimesFM 2.5': 'tf', 'TiRex': 'tx'}
    for mk in ('FR', 'BE'):
        f = B['frbe'][mk]
        P(f'f.{mk}.tau', f['tau_mae_profit'], 2)
        for k, s in FK.items():
            P(f'f.{mk}.{s}.mae', f['res'][k]['mae'], 2)
            P(f'f.{mk}.{s}.cap', 100 * f['res'][k]['capture'], 1)
            P(f'f.{mk}.{s}.rk', f['res'][k]['rank_corr'], 2)
        V.int(f'f.{mk}.n', f['n_days'])

MO = N.get('mon', {})
if MO:
    V.raw('mo.first', date(MO['first_day']))
    P('mo.arl', MO['arl0'], 0)
    V.raw('mo.alarm', date(MO['first_alarm']))
    V.int('mo.dta', MO['days_to_alarm'])
    V.int('mo.nal', MO['n_alarms'])
    V.int('mo.nrec', MO['recal']['n_alarms'])
    for y, n in MO['recal']['alarms_by_year'].items():
        V.int(f'mo.ry.{y}', n)
    for y, v in MO['mae_by_year'].items():
        P(f'mo.mae.{y}', v, 1)
    t = MO['test']
    V.int('mo.ts.ex', t['ts_days_above_05_expert'])
    V.int('mo.ts.c2', t['ts_days_above_05_c2'])
    P('mo.c2b', 100 * t['share_c2_better_28d'], 0)
    V.int('mo.tn', t['n_days'])

CO = N.get('cost', {})
if CO:
    rw = CO['rows']
    for k, s in (('LLMTime (Qwen3-8B)', 'llm'), ('Chronos-2', 'c2'), ('AutoETS', 'ets'), ('Seasonal naive', 'sn'),
                 ('AutoARIMA', 'arima'), ('Chronos-3 base', 'c3'), ('Chronos-Bolt base', 'bolt'),
                 ('TiRex-2', 'tx'), ('TimesFM-3', 'tf')):
        e = rw[k]
        P(f'c.{s}.ms', 1000 * e['secs'], 1 if 1000 * e['secs'] < 100 else 0)
        P(f'c.{s}.kwh', e['year_kwh'], 1 if e['year_kwh'] < 100 else 0)
        P(f'c.{s}.kg', e['year_kg'], 1 if e['year_kg'] < 100 else 0)
    if 'TSB (M5)' in rw:
        P('c.tsb.ms', 1000 * rw['TSB (M5)']['secs'], 2)
        P('c.tsb.kwh', rw['TSB (M5)']['year_kwh'], 2)
    V.int('c.w', int(CO['power_w']))
    P('c.ci', CO['ci_ro'], 0)
    V.int('c.m5', CO['m5_series'])
    V.int('c.r.llm.sn', int(CO['ratio_llm_snaive']))
    V.int('c.r.llm.c2', int(CO['ratio_llm_chronos2']))
    P('c.datr', CO['deepar_train_wh'], 1)
    P('c.dag', CO['deepar_train_wh'] * CO['ci_ro'] / 1000, 1)
    P('c.bl1', CO['bloom_t'][0], 1)
    P('c.bl2', CO['bloom_t'][1], 1)
    P('c.fcyear', CO['m5_series'] * 365 / 1e6, 1)

# =============================================================================
# OPENING
# =============================================================================
F("Today's question", L(
    ('\\textbf{Question}: what does a forecast need in use?',
     ['coherent numbers across the levels of an organisation',
      'sensible forecasts for products that sell on few days',
      'decisions that earn more than the decisions of a cheaper forecast']),
    ('Answer of this chapter',
     ['reconcile, choose the loss of the decision, monitor, count the cost']),
    ('Evidence',
     ['Australian tourism, M5 sales, Romanian and French day-ahead prices',
      'forecasts of Chapters 5, 6, 11 and 13, and new runs on the same data'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.75cm, minimum height=0.86cm}]
\node[box] (a) {\textbf{1. Hierarchies}\\coherence};
\node[box, right=of a, fill=IDAred!10, draw=IDAred] (b) {\textbf{2. MinT}\\tourism};
\node[box, right=of b, fill=IDAred!10, draw=IDAred] (c) {\textbf{3. Intermittent}\\demand};
\node[box, right=of c, fill=IDAred!10, draw=IDAred] (d) {\textbf{4. Counts}\\and TSFMs};
\node[box, right=of d, fill=IDAred!10, draw=IDAred] (e) {\textbf{5. Value}\\of forecasts};
\node[box, below=0.38cm of a, fill=IDAred!10, draw=IDAred] (f) {\textbf{6. Monitoring}\\and drift};
\node[box, right=of f, fill=IDAred!10, draw=IDAred] (g) {\textbf{7. Compute}\\and carbon};
\node[box, right=of g] (h) {\textbf{8. Responsible}\\use};
\node[box, right=of h] (i) {\textbf{9. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, f/g, g/h, h/i} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\draw[-{Latex}, thick, MainBlue] (e.south) |- ++(0,-0.19) -| (f.north);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('From one series to an organisation',
     ['many series that must add up, many series that are mostly zero']),
    ('From a score to a decision',
     ['the loss of the user, the drift of the data, the cost of the computation']),
    ('Computations on real data (red)',
     ['every number is computed from the data and forecasts of the course'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Statistical benchmarks (Chapter 2)',
     ['exponential smoothing (ETS) in state-space form, AutoETS']),
    ('Probabilistic forecasts (Chapter 4)',
     ['quantile forecasts, pinball loss, coverage']),
    ('Neural forecasters (Chapter 6)',
     ['DeepAR with a negative binomial (NB) output on M5']),
    ('Online calibration (Chapter 5)',
     ['the autoregressive expert model of the Romanian price',
      'adaptive conformal inference (ACI) under drift'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Foundation models (Chapters 10 and 11)',
     ['time series foundation models (TSFMs), zero-shot forecasting',
      'Chronos-2, Chronos-3, TimesFM-3, TiRex-2']),
    ('Evaluation (Chapter 13)',
     ['Diebold--Mariano (DM) test with the Harvey--Leybourne--Newbold (HLN) correction',
      'seconds per forecast on one laptop']),
    ('Linear algebra',
     ['generalised least squares (GLS), projections, trace of a matrix'])), 'small')

F('Learning outcomes', L(
    ('Reconcile forecasts of a hierarchy',
     ['bottom-up, top-down, OLS, WLS and MinT, with their formulas']),
    ('Forecast intermittent demand',
     ['classify series, apply Croston, SBA and TSB, score count forecasts']),
    ('Evaluate forecasts by the value of decisions',
     ['newsvendor critical fractile, battery arbitrage on day-ahead prices']),
    ('Monitor a deployed forecaster',
     ['CUSUM and tracking signal, retraining rules']),
    ('Account for compute, energy and licences',
     ['run time, energy, carbon, model cards and the AI Act'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.4cm}' + TB + 'p{4.8cm}' + TB + 'p{2.4cm}',
    '\\textbf{Data} & \\textbf{Source} & \\textbf{Use}',
    ['Australian domestic tourism: @{h.nser} monthly series, 1998--2016 & \\refTRA, visitor nights & Sections 1--2',
     'M5: @{m.n} products of store CA\\_1, FOODS\\_3, daily & \\refMSA & Sections 3--5',
     'Romanian day-ahead price, hourly, 2018--2026 & \\refECh (ENTSO-E data) & Sections 5--6',
     'French and Belgian day-ahead prices, 2016 & \\refLago, forecasts of Chapter 11 & Section 5',
     'Run times of the forecasters & Chapter 13, this chapter & Section 7'],
    size='scriptsize') + L(
    ('Laptop-sized subsets',
     ['one M5 store and department, one rolling design for tourism'])), 'small')

chart('Accuracy and value of day-ahead price forecasts', 'aits_ch14_bat_frbe', 'AITS_ch14_battery', [
    ('A battery that trades on each forecast, 2016',
     ['forecasts of Chapter 11, one schedule per day, paid at the realised prices'])],
    h='0.6\\textheight')

interp('the opening chart', [
    ('Lower error usually means more profit',
     ['France: Chronos-3 base has MAE @{f.FR.c3.mae}',
      'it captures @{f.FR.c3.cap}\\% of the perfect-foresight profit']),
    ('One exception changes the reading',
     ['LightGBM: MAE @{f.FR.lgb.mae}, below the naive forecast (@{f.FR.nv.mae})',
      'yet it captures @{f.FR.lgb.cap}\\%, less than the naive @{f.FR.nv.cap}\\%']),
    ('Questions of this chapter',
     ['which loss matches the decision?',
      'what else must hold before a forecast is used?'])])

# =============================================================================
# 1. HIERARCHIES
# =============================================================================
D.section('Hierarchical and grouped time series')

F('Coherence of forecasts', L(
    ('Forecasts are used at several levels',
     ['a national total for policy, regions for local planning',
      'a store total for staffing, products for orders']),
    ('Independent forecasts do not add up',
     ['the national forecast differs from the sum of the regional ones',
      'two plans built on the same data contradict each other']),
    ('Question of this section',
     ['how to make forecasts add up, and gain accuracy while doing so?'])), 'small')

chart('Australian domestic tourism: total and purposes of travel', 'aits_ch14_tour_data', 'AITS_ch14_hierarchy', [
    ('Visitor nights, monthly, 1998--2016',
     ['National Visitor Survey of Tourism Research Australia (\\refTRA)'])],
    h='0.55\\textheight')

interp('the tourism data', [
    ('Strong annual seasonality',
     ['summer peak in January, holiday travel drives the total']),
    ('Different shapes by purpose',
     ['holiday and visiting friends and relatives: seasonal',
      'business and other: flatter, with their own trends']),
    ('Disaggregation adds noise',
     ['@{h.nbot} series of region and purpose at the bottom',
      '@{h.zero}\\% of the bottom-level months are zero'])])

TREE = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, level distance=0.95cm,
  level 1/.style={sibling distance=3.4cm}, level 2/.style={sibling distance=1.3cm},
  every node/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, minimum width=0.9cm, align=center}]
\node {Total}
  child {node {A} child {node {A1}} child {node {A2}}}
  child {node {B} child {node {B1}} child {node {B2}} child {node {B3}}};
\end{tikzpicture}
\end{center}
'''
F('Summing matrix of a hierarchy', TREE + L(
    ('$m$ bottom-level series, $n$ series in total',
     [Eq(r'\boldsymbol y_t = \boldsymbol S\, \boldsymbol b_t, \qquad \boldsymbol S = \begin{pmatrix} \boldsymbol C \\ \boldsymbol I_m \end{pmatrix}'),
      '$\\boldsymbol b_t \\in \\mathbb{R}^m$: bottom level, $\\boldsymbol y_t \\in \\mathbb{R}^n$: all series',
      '$\\boldsymbol C$: $(n - m) \\times m$ matrix of zeros and ones, one row per aggregate'])), 'footnotesize')

F('Grouped structures', L(
    ('Two or more ways to disaggregate',
     ['geography: Australia, 7 states, 27 zones, 76 regions',
      'purpose: holiday, visiting, business, other']),
    ('Crossed attributes',
     ['each geographic node is split by purpose',
      'the aggregates do not form a single tree']),
    ('Tourism: @{h.nser} series from @{h.nbot} bottom series',
     ['the same equation $\\boldsymbol y_t = \\boldsymbol S \\boldsymbol b_t$ holds',
      '$\\boldsymbol S$ has one row for every geographic node and purpose'])), 'small')

F('Base forecasts and incoherence', L(
    ('Base forecasts $\\hat{\\boldsymbol y}_h$',
     ['one model per series, fitted independently, $h$ steps ahead',
      'coherence would require $\\hat{\\boldsymbol y}_h = \\boldsymbol S \\hat{\\boldsymbol b}_h$']),
    ('Tourism, AutoETS base forecasts',
     ['national forecast minus the sum of the @{h.nbot} bottom forecasts, $h = 1$',
      'mean absolute gap: @{h.incoh}\\% of the national forecast',
      'largest gap over the @{h.nwin} windows: @{h.incohmax}\\%'])), 'small')

F('Reconciliation as a linear map', L(
    ('Reconciled forecasts (\\refHyndAhmed)',
     [Eq(r'\tilde{\boldsymbol y}_h = \boldsymbol S \boldsymbol G\, \hat{\boldsymbol y}_h'),
      '$\\boldsymbol G$: an $m \\times n$ matrix that maps all base forecasts to the bottom level',
      '$\\boldsymbol S$ adds the bottom level up: the result is coherent']),
    ('Unbiasedness',
     ['if the base forecasts are unbiased, the reconciled ones are unbiased when',
      Eq(r'\boldsymbol S \boldsymbol G \boldsymbol S = \boldsymbol S'),
      'then $\\boldsymbol S \\boldsymbol G$ is a projection onto the coherent subspace (\\refPanag)'])), 'footnotesize')

F('Bottom-up and top-down', L(
    ('Bottom-up (BU)',
     [Eq(r'\boldsymbol G_{\mathrm{BU}} = \big(\boldsymbol 0_{m \times (n-m)} \ \ \boldsymbol I_m\big)'),
      'forecasts only the bottom level, then adds up']),
    ('Top-down (TD) with historical proportions',
     ['average historical proportions of \\refGrossSohl:',
      Eq(r'\tilde b_{j,h} = p_j\, \hat y_{\mathrm{Total},h}, \qquad p_j = \frac{1}{T}\sum_{t=1}^{T} \frac{b_{j,t}}{y_{\mathrm{Total},t}}'),
      '$p_j$: average share of bottom series $j$ in the total over the training window',
      'violates $\\boldsymbol S\\boldsymbol G\\boldsymbol S = \\boldsymbol S$: biased even for unbiased base forecasts'])), 'footnotesize')

F('Trace minimisation (MinT)', L(
    ('Covariance of the reconciled errors',
     ['result of \\refWick:',
      Eq(r'\operatorname{Var}\big(\boldsymbol y_{T+h} - \tilde{\boldsymbol y}_h\big) = \boldsymbol S \boldsymbol G \boldsymbol W_h \boldsymbol G^\top \boldsymbol S^\top'),
      '$\\boldsymbol W_h$: covariance of the $h$-step base forecast errors']),
    ('Minimise the trace subject to $\\boldsymbol S \\boldsymbol G \\boldsymbol S = \\boldsymbol S$',
     [Eq(r'\boldsymbol G = \big(\boldsymbol S^\top \boldsymbol W_h^{-1} \boldsymbol S\big)^{-1} \boldsymbol S^\top \boldsymbol W_h^{-1}'),
      'the trace is the sum of the error variances of all $n$ series',
      'the solution has the form of a GLS estimator'])), 'footnotesize')

F('Estimators of the error covariance', L(
    ('$\\boldsymbol W_h = k_h \\boldsymbol \\Lambda$, with $k_h > 0$',
     ['OLS: $\\boldsymbol \\Lambda = \\boldsymbol I_n$ (\\refHyndAhmed)',
      'WLS, structural scaling (WLSs): $\\boldsymbol \\Lambda = \\operatorname{diag}(\\boldsymbol S \\boldsymbol 1_m)$',
      'WLS, variance scaling (WLSv): $\\boldsymbol \\Lambda = \\operatorname{diag}(\\widehat{\\boldsymbol W}_1)$']),
    ('One-step in-sample errors $\\hat{\\boldsymbol e}_t$',
     [Eq(r'\widehat{\boldsymbol W}_1 = \frac{1}{T}\sum_{t=1}^{T} \hat{\boldsymbol e}_t \hat{\boldsymbol e}_t^\top'),
      'MinT(Sample): $\\boldsymbol \\Lambda = \\widehat{\\boldsymbol W}_1$, singular when $n > T$']),
    ('The scale $k_h$ cancels in $\\boldsymbol G$', [])), 'footnotesize')

F('The shrinkage estimator: MinT(Shrink)', L(
    ('Shrink the off-diagonal elements towards zero',
     [Eq(r'\widehat{\boldsymbol W}_{1}^{*} = \lambda\, \operatorname{diag}(\widehat{\boldsymbol W}_1) + (1 - \lambda)\, \widehat{\boldsymbol W}_1'),
      'variances unchanged, covariances multiplied by $1 - \\lambda$']),
    ('Intensity of \\refSchStr',
     [Eq(r'\hat\lambda = \frac{\sum_{i \ne j} \widehat{\operatorname{Var}}(\hat r_{ij})}{\sum_{i \ne j} \hat r_{ij}^2}'),
      '$\\hat r_{ij}$: sample correlation of the one-step errors of series $i$ and $j$',
      'large when correlations are noisy relative to their size']),
    ('Tourism: $\\hat\\lambda$ = @{h.lam} on average',
     ['range over the @{h.nwin} windows: [@{h.lamlo}, @{h.lamhi}]'])), 'footnotesize')

pframe('Forecast reconciliation at Monash University', [
    ('Hyndman, Athanasopoulos and coauthors',
     ['OLS combination of hierarchical forecasts (\\refHyndAhmed)',
      'MinT and the tourism application (\\refWick)',
      'the review of the field (\\refAthB)']),
    ('Software',
     ['the hts and fable packages in R',
      'hierarchicalforecast in Python (\\refOlivares)'])],
    'monash', 'Monash University, Clayton campus')

qa([('A planner uses bottom-up forecasts only',
     ['Why can bottom-up be less accurate at the top than the base forecast?'])],
   [('Noise at the bottom',
     ['bottom series are short of signal: seasonality is hard to detect',
      'their errors add up at the national level']),
    ('Information ignored',
     ['the aggregate series carry trend and seasonality clearly',
      'BU uses none of their base forecasts: $\\boldsymbol G_{\\mathrm{BU}}$ has zeros there'])])

recap('hierarchical and grouped time series', [
    ('Coherence: $\\boldsymbol y = \\boldsymbol S \\boldsymbol b$', []),
    ('Reconciliation: $\\tilde{\\boldsymbol y} = \\boldsymbol S \\boldsymbol G \\hat{\\boldsymbol y}$', []),
    ('MinT: the GLS form, with an estimate of $\\boldsymbol W_h$', []),
    ('Next: MinT on the tourism data', [])])

# =============================================================================
# 2. CASE STUDY: TOURISM
# =============================================================================
D.section('Reconciliation of Australian tourism forecasts')

pframe('The National Visitor Survey', [
    ('Tourism Research Australia (\\refTRA)',
     ['survey of the domestic travel of Australian residents',
      'visitor nights by region of stay and purpose of travel']),
    ('The benchmark hierarchy of the field',
     ['used by \\refAthA, \\refWick and the review \\refAthB',
      'the monthly file of 1998--2016 is public'])],
    'sydney', 'Sydney Opera House, New South Wales', h='0.26\\textheight')

F('Design of the case study', L(
    ('Specification of the published study',
     ['tourism application of \\refWick',
      '@{h.nser} series, monthly, January 1998 -- December 2016',
      'rolling training window of 96 months, moved by one month',
      '@{h.nwin} windows: the last one ends in November 2016']),
    ('Base forecasts and evaluation',
     ['AutoETS on every series (\\refHKS, \\refHyndKhan), $h = 1, \\dots, 12$',
      'RMSE per series over the windows, averaged within each level',
      'percentage change against the base forecasts']),
    ('Reconciliation', ['BU, TD, OLS, WLSs, WLSv, MinT(Shrink)'])), 'small')

chart('Accuracy of reconciled forecasts by level', 'aits_ch14_tour_levels', 'AITS_ch14_hierarchy', [
    ('Change of RMSE against the ETS base forecasts',
     ['average over horizons 1--12 and @{h.nwin} rolling windows'])],
    h='0.56\\textheight')

interp('the accuracy by level', [
    ('MinT(Shrink) is best on @{h.nmint} of 8 levels',
     ['Australia @{h.p.mint.0.6}\\%, states @{h.p.mint.1.6}\\%, regions @{h.p.mint.3.6}\\%',
      'bottom level (regions $\\times$ purpose): @{h.p.mint.7.6}\\%',
      'purposes: @{h.p.mint.4.6}\\%, OLS is best there with @{h.p.ols.4.6}\\%']),
    ('Bottom-up loses at the top',
     ['Australia @{h.p.bu.0.6}\\%, purposes @{h.p.bu.4.6}\\%']),
    ('Top-down loses below the top',
     ['regions @{h.p.td.3.6}\\%, bottom level @{h.p.td.7.6}\\%'])])

F('Average RMSE by level, horizons 1--12', table(
    'lrrrrrr', '\\textbf{Level} & \\textbf{BU} & \\textbf{TD} & \\textbf{OLS} & \\textbf{WLSs} & \\textbf{WLSv} & \\textbf{MinT}',
    [f'{lv} & ' + ' & '.join(f'@{{h.p.{s}.{i}.6}}' for s in MS.values()) for i, lv in
     enumerate(['Australia', 'States', 'Zones', 'Regions', 'Purpose', 'States $\\times$ purpose',
                'Zones $\\times$ purpose', 'Regions $\\times$ purpose'])],
    size='scriptsize') + L(
    ('Percentage change against the ETS base forecasts',
     ['negative: more accurate than the base, MinT: MinT(Shrink)']),
    ('Best method per level', ['MinT(Shrink) on @{h.nmint} of 8 levels'])), 'small')

chart('Accuracy by forecast horizon', 'aits_ch14_tour_horizon', 'AITS_ch14_hierarchy', [
    ('Change of RMSE against the ETS base forecasts',
     ['top level and bottom level, horizons 1 to 12 months'])],
    h='0.55\\textheight')

interp('the accuracy by horizon', [
    ('Top level, Australia',
     ['MinT(Shrink): @{h.p.mint.0.0}\\% at $h = 1$, @{h.p.mint.0.4}\\% at $h = 12$',
      'worse than the base at some horizons: the total is hard to improve',
      'BU: @{h.p.bu.0.0}\\% at $h = 1$']),
    ('Bottom level',
     ['MinT(Shrink): @{h.p.mint.7.0}\\% at $h = 1$, @{h.p.mint.7.4}\\% at $h = 12$',
      'TD: @{h.p.td.7.0}\\% at $h = 1$']),
    ('Exceptions',
     ['purpose level: MinT(Shrink) @{h.p.mint.4.0}\\% at $h = 1$, @{h.p.mint.4.4}\\% at $h = 12$',
      'Australia at $h = 1$: @{h.p.mint.0.0}\\%',
      'the other six levels gain at every horizon'])])

F('Published results', L(
    ('Findings of \\refWick on these data',
     ['MinT(Shrink) improves on the base forecasts at all levels',
      'bottom-up loses most at the aggregate levels',
      'ETS and ARIMA base forecasts, both reconciled']),
    ('Our replication with ETS base forecasts',
     ['the same ordering: MinT(Shrink) best on @{h.nmint} of 8 levels',
      'one exception: the four purposes, @{h.p.mint.4.6}\\% against the base',
      'Python AutoETS instead of the forecast package of R',
      'MinT(Sample) is not used: with $n > T$ the sample covariance is singular'])), 'small')

chart('Foundation-model base forecasts in a hierarchy', 'aits_ch14_tour_fm', 'AITS_ch14_hierarchy', [
    ('Chronos-2 zero-shot, 96 months of context',
     ['average RMSE over horizons 1--12, relative to the ETS base forecasts'])],
    h='0.55\\textheight')

interp('the foundation-model base forecasts', [
    ('Chronos-2 base against ETS base',
     ['Australia @{h.fm.base.0}\\%, regions @{h.fm.base.3}\\%, bottom @{h.fm.base.7}\\%']),
    ('Reconciliation of Chronos-2 with OLS',
     ['Australia @{h.fm.ols.0}\\%, regions @{h.fm.ols.3}\\%, bottom level @{h.fm.ols.7}\\%',
      'WLSs: @{h.fm.wlss.0}\\% at the top, it trusts the bottom forecasts most']),
    ('Bottom-up of the medians fails',
     ['Australia @{h.fm.bu.0}\\%: a sum of medians is not the median of the sum',
      'not shown in the chart']),
    ('Two separate questions',
     ['which base forecaster: ETS or a foundation model',
      'which reconciliation: it applies to any base forecasts'])])

F('Cost of the two base forecasters', L(
    ('AutoETS',
     ['@{h.nfits} model fits, @{h.etsfit} ms per fit on one processor core',
      'in-sample errors come with the fit: WLSv and MinT are available']),
    ('Chronos-2',
     ['@{h.fmser} ms per series on 4 processor threads',
      'no in-sample one-step errors without extra forecasts',
      'OLS and structural scaling (WLSs) need only $\\boldsymbol S$'])), 'small')

qa([('MinT gains less than 2\\% at the bottom level',
     ['Is a gain this small worth the effort?'])],
   [('Coherence comes for free',
     ['the reconciled forecasts add up at every level']),
    ('The gain is systematic below the top',
     ['regions @{h.p.mint.3.6}\\%, zones $\\times$ purpose @{h.p.mint.6.6}\\%, at every horizon']),
    ('The cost is a matrix product',
     ['one $m \\times n$ matrix per window, no new model'])])

recap('reconciliation of tourism forecasts', [
    ('MinT(Shrink) is best on @{h.nmint} of 8 levels', []),
    ('BU fails at the top, TD below the top', []),
    ('Reconcile TSFM forecasts by OLS, not bottom-up', []),
    ('Next: series that are mostly zero', [])])

# =============================================================================
# 3. INTERMITTENT DEMAND
# =============================================================================
D.section('Intermittent demand')

F('Intermittent demand at the bottom of retail hierarchies', L(
    ('Bottom levels of retail hierarchies',
     ['one product in one store: many days without a sale']),
    ('M5, store CA\\_1, department FOODS\\_3',
     ['data of the M5 competition (\\refMSA)',
      '@{m.n} products, daily unit sales from 29 January 2011',
      'evaluation: the 28 days from 23 May to 19 June 2016',
      '@{m.z0}\\% of the product-days of the test period are zero']),
    ('Question of this section',
     ['which methods and which scores suit such series?'])), 'small')

chart('Demand classes of the M5 products', 'aits_ch14_m5_classes', 'AITS_ch14_intermittent', [
    ('One point per product, from its first sale',
     ['cut-offs of \\refSBC: ADI 1.32, $CV^2$ 0.49'])],
    h='0.56\\textheight')

interp('the demand classes', [
    ('Most products are intermittent or lumpy',
     ['intermittent @{m.cls.int}, lumpy @{m.cls.lum}, smooth @{m.cls.smo}, erratic @{m.cls.err}']),
    ('Median ADI @{m.adi} days, median $CV^2$ @{m.cv2}',
     ['a sale on about every second day, moderate size variation']),
    ('The class guides the method',
     ['smooth: ETS and its relatives',
      'intermittent and lumpy: methods for sizes and intervals'])])

F('Classification of demand patterns', L(
    ('Average inter-demand interval',
     [Eq(r'\mathrm{ADI} = \frac{T}{\#\{t: y_t > 0\}}'),
      '$T$: days since the first sale']),
    ('Variation of the non-zero sizes',
     ['squared coefficient of variation:',
      Eq(r'CV^2 = \frac{\operatorname{Var}(y_t \mid y_t > 0)}{\mathbb{E}[y_t \mid y_t > 0]^2}')]),
    ('Four classes (\\refSBC)',
     ['smooth: ADI $< 1.32$ and $CV^2 < 0.49$',
      'erratic: ADI $< 1.32$ and $CV^2 \\ge 0.49$',
      'intermittent: ADI $\\ge 1.32$ and $CV^2 < 0.49$',
      'lumpy: ADI $\\ge 1.32$ and $CV^2 \\ge 0.49$',
      'cut-offs: where SBA starts to beat Croston in mean squared error'])), 'footnotesize')

F('Croston method', L(
    ('Separate sizes and intervals (\\refCroston)',
     ['update only in periods $t$ with a demand, $y_t > 0$:',
      Eq(r'\hat z_t = \alpha y_t + (1 - \alpha)\hat z_{t-1}, \qquad \hat p_t = \alpha q_t + (1 - \alpha)\hat p_{t-1}'),
      '$q_t$: periods since the previous demand, $\\alpha$: smoothing constant']),
    ('Forecast of the demand per period',
     [Eq(r'\hat y_{t+h} = \hat z_t / \hat p_t \quad \text{for all } h'),
      'no change between demands: the forecast stays flat']),
    ('Here', ['$\\alpha = 0.1$ for sizes and intervals'])), 'footnotesize')

F('The bias of Croston and the SBA correction', L(
    ('$\\mathbb{E}[\\hat z / \\hat p] \\ne \\mathbb{E}[\\hat z] / \\mathbb{E}[\\hat p]$ (\\refSBa)',
     ['Jensen: $\\mathbb{E}[1/\\hat p] > 1/\\mathbb{E}[\\hat p]$, so Croston overforecasts',
      'approximate bias: $\\frac{\\alpha}{2 - \\alpha}\\,\\frac{\\mu_z (p - 1)}{p^2}$']),
    ('Syntetos--Boylan approximation (SBA)',
     ['correction of \\refSBb:',
      Eq(r'\hat y^{\mathrm{SBA}}_{t+h} = \Big(1 - \frac{\alpha}{2}\Big) \frac{\hat z_t}{\hat p_t}'),
      'approximately unbiased for small $\\alpha$']),
    ('M5, mean error (actual minus forecast)',
     ['Croston @{m.cro.bias}, SBA @{m.sba.bias} units per day'])), 'footnotesize')

F('Teunter--Syntetos--Babai method', L(
    ('A probability of demand, not an interval',
     ['method of \\refTSB:',
      Eq(r'\hat d_t = \beta\, \mathbb{1}\{y_t > 0\} + (1 - \beta)\hat d_{t-1}'),
      'updated in every period, also when there is no demand']),
    ('Size and forecast',
     [Eq(r'\hat z_t = \alpha y_t + (1 - \alpha)\hat z_{t-1} \ \text{ if } y_t > 0, \qquad \hat y_{t+h} = \hat d_t\, \hat z_t'),
      'unbiased, and decays when a product stops selling']),
    ('Obsolescence',
     ['Croston keeps the last rate forever after the last sale',
      'TSB lowers $\\hat d_t$ every day without a sale'])), 'footnotesize')

pframe('Walmart and the M5 competition', [
    ('M5 accuracy competition (\\refMSA)',
     ['42,840 series of Walmart unit sales, 30,490 at the bottom',
      'ten stores in three US states, 28 days ahead']),
    ('Main findings',
     ['LightGBM and global models won the accuracy track',
      'scaled errors weighted by sales value: the WRMSSE']),
    ('This chapter', ['one store, one department: @{m.n} products'])],
    'walmart', 'A Walmart Supercenter')

chart('Point forecasts of the M5 products', 'aits_ch14_m5_point', 'AITS_ch14_intermittent', [
    ('Mean over @{m.n} products, test period of 28 days',
     ['networks: median for MASE, mean for RMSSE'])],
    h='0.56\\textheight')

interp('the point forecasts', [
    ('Chronos-3 base has the lowest MASE',
     ['MASE: Chronos-3 base @{m.c3md.mase}, TSB @{m.tsb.mase}, Croston @{m.cro.mase}',
      'RMSSE: Chronos-3 base @{m.c3mn.rmsse}, TSB @{m.tsb.rmsse}']),
    ('Median for MASE, mean for RMSSE',
     ['Chronos-2 median: MASE @{m.c2md.mase}, RMSSE @{m.c2md.rmsse}',
      'Chronos-2 mean: MASE @{m.c2mn.mase}, RMSSE @{m.c2mn.rmsse}']),
    ('The zero forecast',
     ['MASE @{m.zero.mase}: worse than all methods here'])])

F('Scaled errors for intermittent series', L(
    ('Mean absolute scaled error (MASE)',
     [Eq(r'\mathrm{MASE}_i = \frac{\frac{1}{H}\sum_{h=1}^{H} |y_{i,T+h} - \hat y_{i,T+h}|}{\frac{1}{T-1}\sum_{t=2}^{T} |y_{i,t} - y_{i,t-1}|}')]),
    ('Root mean squared scaled error (RMSSE)',
     [Eq(r'\mathrm{RMSSE}_i = \sqrt{\frac{\frac{1}{H}\sum_{h=1}^{H} (y_{i,T+h} - \hat y_{i,T+h})^2}{\frac{1}{T-1}\sum_{t=2}^{T} (y_{i,t} - y_{i,t-1})^2}}'),
      '$T$: days since the first sale, $H = 28$']),
    ('The scales never vanish', ['every product sold at least twice before the origin'])), 'footnotesize')

F('Point forecasts and error measures', L(
    ('Optimal point forecasts (\\refGneitingQ)',
     ['absolute error: the median of the predictive distribution',
      'squared error: the mean']),
    ('Intermittent series (\\refKolassa)',
     ['if $P(y = 0) > 0.5$, the median is zero',
      'the MAE then rewards a forecast of zero for every day',
      'a zero forecast never triggers an order: useless for stock control']),
    ('Consequence',
     ['report a score that matches the decision, or the full distribution'])), 'small')

qa([('Croston beats TSB on MAE for one product',
     ['The product stopped selling a month before the origin.',
      'Which method is more useful for the next order?'])],
   [('TSB',
     ['its probability of demand has decayed: a low forecast',
      'Croston still forecasts the old rate: stock that will not sell']),
    ('Check the score',
     ['MAE over 28 days rewards any forecast near zero',
      'look at the bias and at the cost of the order'])])

recap('intermittent demand', [
    ('Classes from ADI and $CV^2$', []),
    ('Croston, SBA and TSB: sizes and intervals', []),
    ('Choose the point forecast for the score', []),
    ('Next: full distributions for counts', [])])

# =============================================================================
# 4. COUNT DISTRIBUTIONS AND FOUNDATION MODELS
# =============================================================================
D.section('Count distributions and foundation models for intermittent series')

chart('Quantile forecasts by demand class', 'aits_ch14_m5_prob', 'AITS_ch14_intermittent', [
    ('Scaled pinball loss, mean of the nine deciles',
     ['count distributions, DeepAR with NB output (Chapter 6), four TSFMs'])],
    h='0.55\\textheight')

interp('the quantile forecasts', [
    ('Scaled pinball loss, all products',
     ['Chronos-3 base @{m.q.c3.spl}, TimesFM-3 @{m.q.tf.spl}, Chronos-2 @{m.q.c2.spl}',
      'DeepAR @{m.q.da.spl}, TSB + NB @{m.q.tn.spl}, TSB + Poisson @{m.q.tp.spl}']),
    ('Coverage of the 10\\%--90\\% interval',
     ['Chronos-2 @{m.q.c2.cov}\\%, Chronos-3 base @{m.q.c3.cov}\\%, TSB + NB @{m.q.tn.cov}\\%']),
    ('Zero-shot models handle zeros',
     ['none of the four models is told that the data are counts',
      'their quantiles are continuous and can be negative: clipped at zero'])])

F('Poisson and negative binomial forecasts', L(
    ('Poisson with the TSB rate $\\hat\\lambda = \\hat d \\hat z$',
     [Eq(r'P(Y = y) = e^{-\hat\lambda} \hat\lambda^{y} / y!'),
      'variance equal to the mean']),
    ('Negative binomial (NB), mean $\\mu$, size $k$',
     [Eq(r'P(Y = y) = \frac{\Gamma(y + k)}{\Gamma(k)\, y!} \Big(\frac{k}{k + \mu}\Big)^{k} \Big(\frac{\mu}{k + \mu}\Big)^{y}'),
      '$\\operatorname{Var}(Y) = \\mu + \\mu^2/k$: over-dispersion for finite $k$',
      'here $k$ by moments on the last 364 days'])), 'footnotesize')

F('Zero-inflated negative binomial', L(
    ('Two sources of zeros (\\refLambert)',
     [Eq(r'P(Y = 0) = \pi + (1 - \pi)\, f_{\mathrm{NB}}(0), \qquad P(Y = y) = (1 - \pi) f_{\mathrm{NB}}(y),\ y \ge 1'),
      '$\\pi$: probability of a structural zero, for example the product is not on the shelf']),
    ('Fit per product',
     ['maximum likelihood on the last 364 days of each product',
      'median $\\hat\\pi$ over the @{m.n} products: @{m.pi}']),
    ('Output heads of networks',
     ['DeepAR emits the mean $\\mu_t$ and shape $\\alpha_t$ of an NB at each step (\\refSalinas)',
      'a zero-inflated head adds $\\pi_t$ through a sigmoid output'])), 'footnotesize')

F('Log score of the count distributions', table(
    'lrrrrr', '\\textbf{Distribution} & \\textbf{All} & \\textbf{Smooth} & \\textbf{Erratic} & \\textbf{Intermittent} & \\textbf{Lumpy}',
    ['Poisson, TSB rate & @{m.ls.po} & @{m.ls.po.smo} & @{m.ls.po.err} & @{m.ls.po.int} & @{m.ls.po.lum}',
     'NB, TSB rate & @{m.ls.nbt} & @{m.ls.nbt.smo} & @{m.ls.nbt.err} & @{m.ls.nbt.int} & @{m.ls.nbt.lum}',
     'NB, maximum likelihood & @{m.ls.nb} & @{m.ls.nb.smo} & @{m.ls.nb.err} & @{m.ls.nb.int} & @{m.ls.nb.lum}',
     'ZINB, maximum likelihood & @{m.ls.zi} & @{m.ls.zi.smo} & @{m.ls.zi.err} & @{m.ls.zi.int} & @{m.ls.zi.lum}'],
    size='scriptsize') + L(
    ('Negative log predictive probability',
     ['mean over products and days:',
      Eq(r'\mathrm{LogS} = -\frac{1}{NH}\sum_{i,h} \log \hat P\big(Y_{i,T+h} = y_{i,T+h}\big)'),
      'lower is better, a proper scoring rule']),
    ('Over-dispersion matters most', ['Poisson is worst in every class'])), 'footnotesize')

F('TSFMs on intermittent series', L(
    ('Scaling of the context',
     ['mean scaling of Chronos (Chapter 10) divides by the mean absolute value',
      'zeros stay exactly zero after scaling']),
    ('Training data',
     ['retail data sets are common in public archives',
      'overlap of the pretraining corpus with M5 must be checked (Chapter 13)']),
    ('Limits',
     ['quantiles are not integers: an order needs rounding',
      'no explicit probability of zero, unlike the ZINB'])), 'small')

qa([('A TSFM gives a 0.9 quantile between 0 and 1',
     ['for the daily sales of a product.',
      'How many units should the store keep on the shelf for a 90\\% service level?'])],
   [('One unit',
     ['the smallest integer at or above the quantile',
      'with zero units the service level is the probability of no demand']),
    ('A continuous quantile is an approximation',
     ['a count model gives the integer quantile directly'])])

recap('count distributions and TSFMs', [
    ('NB and ZINB: dispersion and excess zeros', []),
    ('Log score and pinball loss for counts', []),
    ('TSFMs zero-shot are competitive on M5', []),
    ('Next: the value of a forecast for a decision', [])])

# =============================================================================
# 5. VALUE FOR DECISIONS
# =============================================================================
D.section('Forecast value for decisions')

F('Cost-based evaluation', L(
    ('A forecast is used to choose an action $a$',
     [Eq(r'a^*(\hat F) = \arg\min_a \ \mathbb{E}_{Y \sim \hat F}\big[c(a, Y)\big]'),
      '$c(a, y)$: cost of action $a$ when the outcome is $y$']),
    ('Value of a forecaster',
     [Eq(r'\bar c = \frac{1}{N}\sum_{n=1}^{N} c\big(a^*(\hat F_n), y_n\big)'),
      'realised cost of the actions chosen on its forecasts']),
    ('Asymmetric costs (\\refGranger)',
     ['the optimal point forecast is no longer the mean or the median'])), 'small')

pframe('The newsvendor problem', [
    ('Order $q$ before the demand $Y$ is known',
     ['$c_u$: cost of one unit short (lost margin)',
      '$c_o$: cost of one unit left over (waste, holding)']),
    ('Expected cost and optimal order (\\refArrow)',
     [Eq(r'\mathbb{E}\,c(q, Y) = c_u\,\mathbb{E}(Y - q)^+ + c_o\,\mathbb{E}(q - Y)^+'),
      Eq(r'q^* = F^{-1}\Big(\frac{c_u}{c_u + c_o}\Big)'),
      'the critical fractile $\\tau = c_u / (c_u + c_o)$'])],
    'arrow', 'Kenneth Arrow', h='0.36\\textheight', size='footnotesize')

F('Newsvendor cost and pinball loss', L(
    ('Cost of an order $q$: a scaled pinball loss',
     [Eq(r'c_u (y - q)^+ + c_o (q - y)^+ = (c_u + c_o)\, \rho_\tau(y - q)'),
      '$\\rho_\\tau(u) = u(\\tau - \\mathbb{1}\\{u < 0\\})$, with $\\tau = c_u/(c_u + c_o)$']),
    ('Consequence',
     ['the best forecaster for the decision has the lowest pinball loss at $\\tau$',
      'the pinball loss at other levels and the MAE are irrelevant']),
    ('M5, this chapter',
     ['$c_u = \\tau p$, $c_o = (1 - \\tau) p$, $p$: sell price of the product (USD)',
      'daily orders, integer: $\\lceil \\hat q_\\tau \\rceil$, perishable stock'])), 'footnotesize')

chart('Newsvendor cost of the M5 forecasts', 'aits_ch14_m5_newsvendor', 'AITS_ch14_intermittent', [
    ('Total cost over @{m.n} products and 28 days',
     ['order: the integer quantile at the critical fractile'])],
    h='0.55\\textheight')

interp('the newsvendor cost', [
    ('Lowest cost at $\\tau = 0.9$: @{m.nvbest9}',
     ['Chronos-3 base @{m.nv.c3.9}, TSB + NB @{m.nv.tn.9}, TSB + Poisson @{m.nv.tp.9} thousand USD']),
    ('Quantile orders against point orders, $\\tau = 0.9$',
     ['TSB point forecast as order: @{m.nvp.tsb.9} thousand USD',
      'Chronos-2 median as order: @{m.nvp.c2md.9}, its 0.9 quantile: @{m.nv.c2.9}']),
    ('Scale', ['sales value of the test period: @{m.rev} thousand USD'])])

pframe('Battery arbitrage on the day-ahead market', [
    ('Buy in cheap hours, sell in expensive hours',
     ['the schedule of day $D$ is fixed before the prices of $D$ are known',
      'its value depends on the forecast of the price shape']),
    ('Value of storage (\\refSioshansi)',
     ['arbitrage value from perfect foresight is an upper bound']),
    ('Value of forecasts (\\refKathZiel)',
     ['trading gains measure the economic value of a price forecast'])],
    'battery', 'A battery storage system, Rheineck', h='0.32\\textheight')

F('The daily schedule as a linear programme', L(
    ('Battery of @{b.pw} MW and @{b.en} MWh',
     ['round-trip efficiency @{b.eta}\\%', 'assumed values: a two-hour battery']),
    ('Charge $c_h$, discharge $d_h$, state of charge $s_h$',
     [Eq(r'\max_{c,\,d}\ \sum_{h=1}^{24} \hat p_h (d_h - c_h) \quad \text{s.t.}\quad s_h = s_{h-1} + \sqrt{\eta}\, c_h - d_h/\sqrt{\eta}'),
      Eq(r'0 \le s_h \le E, \quad 0 \le c_h, d_h \le P, \quad s_0 = s_{24} = 0, \quad \textstyle\sum_h d_h \le E'),
      '$\\hat p_h$: forecast price of hour $h$, $\\eta$: round-trip efficiency']),
    ('Realised profit of the schedule',
     ['$\\sum_h p_h (d_h - c_h)$ at the realised prices $p_h$'])), 'footnotesize')

chart('Battery operation on an example day', 'aits_ch14_bat_day', 'AITS_ch14_battery', [
    ('Romanian day-ahead price, @{b.exday}',
     ['the day with the largest price spread in the last month'])],
    h='0.56\\textheight')

interp('the example day', [
    ('The level is missed, the shape is kept',
     ['both forecasts stay far below the evening peak',
      'both place the discharge in the expensive evening hours']),
    ('Profit of the day',
     ['perfect foresight @{b.exd.pf} EUR',
      'expert model @{b.exd.ex} EUR, Chronos-2 @{b.exd.c2} EUR']),
    ('The decision needs the shape of the day',
     ['which hours are cheap and dear, and whether the spread covers the losses'])])

chart('Accuracy and profit, Romania', 'aits_ch14_bat_ro', 'AITS_ch14_battery', [
    ('@{b.n} days, @{b.first} -- @{b.last}',
     ['MAE of the hourly forecasts and profit relative to perfect foresight'])],
    h='0.55\\textheight')

interp('accuracy and profit in Romania', [
    ('Profit follows accuracy across classes of models',
     ['naive forecasts: @{b.dn.cap}\\% and @{b.wn.cap}\\% of the perfect-foresight profit',
      'expert model @{b.ex.cap}\\%, foundation models @{b.tx.cap}--@{b.c3.cap}\\%']),
    ('Rank agreement: Kendall $\\tau$ = @{b.tau}',
     ['between the ranking by MAE and the ranking by profit']),
    ('Perfect foresight: @{b.pf.prof} thousand EUR',
     ['mean daily spread of the price: @{b.spread} EUR/MWh',
      '@{b.neg} hours with a negative price'])])

chart('Cumulative profit of the battery, Romania', 'aits_ch14_bat_cum', 'AITS_ch14_battery', [
    ('One schedule per day on each forecast',
     ['@{b.first} -- @{b.last}, realised day-ahead prices'])],
    h='0.52\\textheight')

interp('the cumulative profit', [
    ('The order of the lines is kept over the year',
     ['perfect foresight @{b.pf.prof}, Chronos-3 base @{b.c3.prof} thousand EUR after @{b.n} days']),
    ('Naive forecasts fall behind steadily',
     ['daily naive @{b.dn.prof}, weekly naive @{b.wn.prof} thousand EUR']),
    ('Expert model', ['@{b.ex.prof} thousand EUR, between the naive and the TSFMs'])])

F('Testing the difference in profit', L(
    ('Daily profit differential against @{b.bestp}',
     [Eq(r'd_D = \pi_D^{\text{best}} - \pi_D^{k}, \qquad \mathrm{HLN} \sim t_{T-1}'),
      '$\\pi_D^{k}$: realised profit on day $D$ of the schedule built on forecaster $k$']),
    ('Results over @{b.n} days',
     ['expert model: $\\bar d$ = @{b.dm.ex.d} EUR per day, HLN @{b.dm.ex.t}, $p$ = @{b.dm.ex.p}',
      'Chronos-2: $\\bar d$ = @{b.dm.c2.d}, HLN @{b.dm.c2.t}, $p$ = @{b.dm.c2.p}',
      'TiRex-2: $\\bar d$ = @{b.dm.tx.d}, HLN @{b.dm.tx.t}, $p$ = @{b.dm.tx.p}']),
    ('Reading',
     ['the other foundation models are not separated from @{b.bestp} by this test',
      'the expert model and the naive forecasts earn significantly less'])), 'footnotesize')

F('Accuracy and profit in France and Belgium', L(
    ('Same forecasts as Chapter 11, test year 2016',
     ['France: $\\tau$ = @{f.FR.tau} between MAE and profit rankings',
      'Belgium: $\\tau$ = @{f.BE.tau}']),
    ('LightGBM is the counter-example',
     ['France: lower MAE than the naive, @{f.FR.lgb.cap}\\% against @{f.FR.nv.cap}\\% of the profit',
      'Belgium: @{f.BE.lgb.cap}\\% against @{f.BE.nv.cap}\\%']),
    ('Why',
     ['LightGBM ranks the hours better than the naive: @{f.FR.lgb.rk} against @{f.FR.nv.rk}',
      'ranking: daily Spearman correlation of forecast and realised prices, averaged',
      'with $\\eta < 1$ the schedule also uses the size of the forecast spread',
      'MAE and ranking each describe only part of what the schedule needs'])), 'small')

qa([('Two forecasters have the same MAE',
     ['Which one is worth more to the battery operator?'])],
   [('The one that gets the shape of the day right',
     ['which hours are cheap and dear, and by how much']),
    ('Evaluate with the decision',
     ['simulate the schedule, compute the realised profit',
      'test the daily profit differences, as for any loss'])])

recap('forecast value for decisions', [
    ('Newsvendor: the quantile at $c_u/(c_u + c_o)$', []),
    ('Battery: profit depends on the shape of the day', []),
    ('Accuracy and value usually agree, not always', []),
    ('Next: forecasters after deployment', [])])

# =============================================================================
# 6. MONITORING AND DRIFT
# =============================================================================
D.section('Monitoring and drift')

F('Concept drift and a deployed price forecaster', L(
    ('Concept drift (\\refGama)',
     ['the joint distribution of inputs and target changes over time',
      'sudden, gradual, incremental or recurring']),
    ('Romanian day-ahead price',
     ['the expert model of Chapter 5, re-estimated daily on 364 days (\\refZielWeron)',
      'forecasts from @{mo.first} to @{b.last}']),
    ('Question of this section',
     ['how quickly does a monitor detect that the errors have changed?'])), 'small')

chart('Monitoring the errors of a price forecaster', 'aits_ch14_mon_cusum', 'AITS_ch14_monitoring', [
    ('Daily MAE of the expert model',
     ['upper CUSUM on the logarithm of the daily MAE',
      'reference year 2020, $k = 0.5$, $h = 5$, re-estimated after each alarm'])],
    h='0.56\\textheight')

F('The CUSUM statistic', L(
    ('Standardised daily error (\\refPage)',
     [Eq(r'z_t = \frac{\log \mathrm{MAE}_t - \mu_0}{\sigma_0}, \qquad S_t = \max\big(0,\ S_{t-1} + z_t - k\big)'),
      '$\\mu_0, \\sigma_0$: mean and standard deviation in the reference period',
      '$k$: allowance, half the shift to be detected, in units of $\\sigma_0$']),
    ('Alarm when $S_t > h$',
     ['in-control average run length (ARL$_0$): mean time to a false alarm',
      'ARL$_0$ of $k = 0.5$, $h = 5$ under $\\mathcal{N}(0,1)$: @{mo.arl} days, by simulation']),
    ('After an alarm',
     ['re-estimate $\\mu_0$, $\\sigma_0$ on the last 364 days and restart'])), 'footnotesize')

interp('the CUSUM monitor', [
    ('First alarm on @{mo.alarm}',
     ['@{mo.dta} days after the end of the reference year',
      'mean daily MAE: @{mo.mae.2020} EUR/MWh in 2020, @{mo.mae.2022} in 2022']),
    ('@{mo.nrec} alarms in total',
     ['2021: @{mo.ry.2021}, 2022: @{mo.ry.2022}, 2023: @{mo.ry.2023}, 2024: @{mo.ry.2024}, 2025: @{mo.ry.2025}, 2026: @{mo.ry.2026}']),
    ('Without re-estimation',
     ['the reference of 2020 stays: @{mo.nal} alarms, the monitor is useless'])])

F('The tracking signal', L(
    ('Bias of the errors $e_t = y_t - \\hat y_t$ (\\refTrigg)',
     [Eq(r'E_t = \gamma e_t + (1 - \gamma)E_{t-1}, \qquad M_t = \gamma |e_t| + (1 - \gamma) M_{t-1}, \qquad \mathrm{TS}_t = E_t / M_t'),
      '$-1 \\le \\mathrm{TS}_t \\le 1$, near $\\pm 1$: persistent over- or underforecasting',
      '$\\gamma = 0.1$, daily mean error of the 24 hours']),
    ('Use',
     ['detects bias, not variance: a complement to the CUSUM of the MAE',
      'the sign tells the direction of the correction'])), 'footnotesize')

chart('Rolling accuracy and tracking signal, 2025--2026', 'aits_ch14_mon_test', 'AITS_ch14_monitoring', [
    ('Expert model and Chronos-2, Romanian price',
     ['28-day rolling MAE and Trigg tracking signal, $\\gamma = 0.1$'])],
    h='0.56\\textheight')

interp('the rolling accuracy', [
    ('Chronos-2 is ahead most of the time',
     ['lower 28-day MAE on @{mo.c2b}\\% of the @{mo.tn} days']),
    ('Bias episodes',
     ['$|\\mathrm{TS}_t| > 0.5$: expert model on @{mo.ts.ex} days, Chronos-2 on @{mo.ts.c2}']),
    ('Errors rise at the end of 2026',
     ['both models at once: a change of the price process, not of one model'])])

F('Responses to an alarm', L(
    ('Recalibrate the uncertainty',
     ['adaptive conformal intervals of Chapter 5 react within days']),
    ('Refit or re-select the model',
     ['a rolling window forgets the old regime',
      'a foundation model needs no refit: only its context moves']),
    ('Escalate to a human',
     ['a structural change (a new market rule) needs judgement',
      'log every alarm and the decision taken'])), 'small')

qa([('A monitor raises no alarm for a year',
     ['Does this show that the forecaster is still good?'])],
   [('No',
     ['the CUSUM watches the error level against its reference',
      'a forecaster that was poor in the reference period stays poor']),
    ('Compare with a benchmark',
     ['monitor the difference to a simple forecast, as in the rolling MAE'])])

recap('monitoring and drift', [
    ('CUSUM on the error, tracking signal on the bias', []),
    ('Re-estimate the reference after an alarm', []),
    ('Next: the cost of computing forecasts', [])])

# =============================================================================
# 7. COMPUTE AND CARBON
# =============================================================================
D.section('Compute, energy and carbon cost')

F('Computational cost of forecasts', L(
    ('A forecaster runs many times',
     ['every series, every day, for years: @{c.fcyear} million forecasts per year for M5']),
    ('Cost has three parts',
     ['run time: latency and hardware',
      'energy: run time times power',
      'carbon: energy times the carbon intensity of the grid']),
    ('Training and inference',
     ['training is paid once, inference at every forecast',
      'for a foundation model the user pays only inference'])), 'small')

chart('Energy of a year of forecasts', 'aits_ch14_cost_energy', 'AITS_ch14_cost', [
    ('One forecast per day for the @{c.m5} M5 series',
     ['measured seconds per forecast (Chapter 13 and this chapter), power assumed @{c.w} W'])],
    h='0.62\\textheight')

F('Carbon emissions from run time', L(
    ('Energy and emissions (\\refLacoste)',
     [Eq(r'E = t \times P, \qquad \mathrm{CO_2e} = E \times I'),
      '$t$: measured run time, $P$: average power, $I$: carbon intensity of the grid']),
    ('Values used',
     ['$P$ = @{c.w} W: an assumed average draw of the laptop, not measured',
      '$I$ = @{c.ci} g CO$_2$e per kWh: Romania, 2025, lifecycle basis (\\refEmber)']),
    ('Limits',
     ['ignores idle power, cooling and the manufacture of the hardware'])), 'footnotesize')

interp('the energy chart', [
    ('LLMTime takes @{c.r.llm.sn} times the seasonal naive',
     ['LLMTime: @{c.llm.ms} ms per forecast, @{c.llm.kwh} kWh and @{c.llm.kg} kg CO$_2$e per year',
      'Chronos-2: @{c.c2.ms} ms, @{c.c2.kwh} kWh, AutoETS: @{c.ets.ms} ms, @{c.ets.kwh} kWh']),
    ('LLMTime takes @{c.r.llm.c2} times longer than Chronos-2',
     ['with a larger error in Chapter 13']),
    ('TSB on M5: @{c.tsb.ms} ms per product',
     ['competitive with the foundation models in Section 4'])])

F('Training cost of small and large models', L(
    ('DeepAR of Chapter 6 on the M5 department',
     ['@{m.s.da} minutes of training: @{c.datr} Wh, @{c.dag} g CO$_2$e at the Romanian intensity']),
    ('Large models (\\refStrubell, \\refPatterson)',
     ['training emissions grow with model size, hardware and the grid']),
    ('BLOOM, 176 billion parameters (\\refLuccioni)',
     ['@{c.bl1} t CO$_2$e from the dynamic power of the final training',
      '@{c.bl2} t including equipment manufacturing and idle consumption']),
    ('Pretrained TSFMs move the cost to their makers', [])), 'small')

pframe('Data centres and the measurement of energy', [
    ('A data centre',
     ['servers, cooling and power supply', 'the cloud bill includes the energy']),
    ('Measuring a run',
     ['time every model, report the hardware',
      'state the power and the grid intensity used'])],
    'datacentre', 'A data centre')

qa([('A TSFM beats AutoETS by 3\\% in MASE',
     ['and needs ten times its run time.',
      'When is it worth deploying?'])],
   [('When the 3\\% changes decisions',
     ['compute the value of the decision, as in Section 5']),
    ('When the cost is small in absolute terms',
     ['milliseconds per series are negligible for a few thousand series',
      'not for millions of series updated every hour'])])

recap('compute, energy and carbon', [
    ('Energy = run time $\\times$ power', []),
    ('Carbon = energy $\\times$ grid intensity', []),
    ('LLM forecasters cost orders of magnitude more', []),
    ('Next: using forecasting models responsibly', [])])

# =============================================================================
# 8. RESPONSIBLE USE
# =============================================================================
D.section('Responsible use of forecasting models')

F('Licences of foundation models', L(
    ('Read the licence before deployment',
     ['Chronos-2, Chronos-3, TiRex-2: Apache 2.0, commercial use allowed',
      'TimesFM-3: TimesFM Non-Commercial License v1.0 (\\refGoogleCard)']),
    ('Consequence for this chapter',
     ['the TimesFM-3 rows are research results',
      'a company could not trade the battery on them']),
    ('Data licences',
     ['M5 and tourism: the terms of each publisher',
      'Romanian prices: private and internal use only at the data provider'])), 'small')

F('Documentation of models and data', L(
    ('Model cards (\\refMitchell)',
     ['intended use, training data, evaluation, limitations']),
    ('Datasheets for data sets (\\refGebru)',
     ['motivation, collection, preprocessing, uses to avoid']),
    ('For a forecasting system',
     ['the training cut-off and the evaluation period',
      'the information set at the forecast origin',
      'the monitors and the retraining rule'])), 'small')

F('Regulation: the EU Artificial Intelligence Act', L(
    ('Regulation (EU) 2024/1689 (\\refEUAIA)',
     ['obligations by risk class of the use, not by method']),
    ('High-risk uses include',
     ['creditworthiness assessment of natural persons',
      'critical infrastructure such as the supply of electricity']),
    ('Obligations for high-risk systems',
     ['risk management, data governance, logging',
      'human oversight, accuracy and robustness, documentation'])), 'small')

F('Failure modes to report', L(
    ('Leakage',
     ['a feature not known at the origin (Chapters 1 and 13)']),
    ('Silent drift',
     ['errors rise without an alarm when the monitor is not re-estimated']),
    ('Mismatch of loss and decision',
     ['the best MAE does not give the best orders or profits']),
    ('Incoherent numbers',
     ['plans at two levels that contradict each other'])), 'small')

qa([('A vendor offers the top TSFM of a leaderboard',
     ['List three checks before it replaces the current forecaster.'])],
   [('Licence and data',
     ['commercial use, and overlap of its training data with your series']),
    ('Value on your decision',
     ['the cost or profit on your own rolling origins']),
    ('Operation',
     ['latency, energy and a monitor with a rule for alarms'])])

recap('responsible use', [
    ('Licence, model card, datasheet', []),
    ('Risk class under the AI Act', []),
    ('Report leakage, drift and loss mismatch', []),
    ('Next: AI-assisted discovery', [])])

# =============================================================================
# 9. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('Which loss should train a forecaster?',
     ['the forecaster is used for decisions',
      'accuracy and value agree on average, not for every model']),
    ('Candidate answers',
     ['decision-focused learning: train on the cost of the decision',
      'quantile forecasts at the critical fractile of the user']),
    ('What an answer requires',
     ['real costs of the decisions, not assumed ones',
      'tests of value differences on many origins'])), 'small')

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``Find papers that evaluate price forecasts by battery profit.\'\'',
      'every reference checked on its DOI']),
    ('Code',
     ['prompt: ``Write the daily battery schedule as a linear programme.\'\'']),
    ('Critique',
     ['prompt: ``Which assumption of this schedule favours one forecaster?\'\'']),
    ('Report', ['numbers come from the code, not from the assistant'])), 'footnotesize')

F('Checks by the researcher', L(
    ('The constraints of the decision',
     ['power, energy, efficiency, cycles per day']),
    ('The information set',
     ['prices of day $D$ unknown when the schedule is fixed']),
    ('The reconciliation',
     ['$\\boldsymbol S \\boldsymbol G \\boldsymbol S = \\boldsymbol S$ holds, the forecasts add up']),
    ('The scores', ['the loss matches the decision'])), 'small')

F('Exercise: look-ahead bias in a battery schedule', L(
    ('Constructed example',
     ['an assistant writes the battery code',
      'it uses the realised prices of day $D$ to rank the hours',
      'and the forecasts only to report an MAE']),
    ('The check',
     ['every forecaster then earns @{b.pf.prof} thousand EUR',
      'the true value of Chronos-2 is @{b.c2.prof} thousand EUR']),
    ('Consequence',
     ['identical profits for different forecasts signal leakage'])), 'small')

F('Project idea', L(
    ('Forecast value on your own decision',
     ['a battery, an order or a staffing plan on public data',
      'rank forecasters by MAE and by realised value, test with DM']),
    ('Doctoral extension',
     ['a forecaster trained on the decision loss',
      'reconciled probabilistic forecasts of a hierarchy']),
    ('Data', ['ENTSO-E prices, M5, Australian tourism'])), 'small')

F('Key takeaways', L(
    ('Reconcile, do not forecast levels separately',
     ['MinT(Shrink) improves @{h.nmint} of 8 tourism levels over ETS base forecasts']),
    ('Intermittent series need their own scores',
     ['median for MAE, mean for RMSSE, quantiles for orders']),
    ('Evaluate the decision, not only the error',
     ['LightGBM: lower MAE than the naive, lower battery profit']),
    ('Monitor, and re-estimate the reference',
     ['first CUSUM alarm on @{mo.alarm}, @{mo.dta} days after the reference year']),
    ('Count the cost and read the licence',
     ['LLMTime takes @{c.r.llm.c2} times longer than Chronos-2'])), 'small')

F('Checks (1/2)', L(
    ('Which condition makes reconciliation unbiased?',
     ['$\\boldsymbol S \\boldsymbol G \\boldsymbol S = \\boldsymbol S$']),
    ('Why is Croston biased upwards?',
     ['the expectation of a ratio exceeds the ratio of expectations']),
    ('Which quantile solves the newsvendor problem?',
     ['the critical fractile $c_u / (c_u + c_o)$'])), 'small')

F('Checks (2/2)', L(
    ('What does the battery need from a forecast?',
     ['the cheap and dear hours of the day, and the size of the spread']),
    ('What does the CUSUM allowance $k$ set?',
     ['half the shift in the mean to be detected']),
    ('How is the carbon cost of a forecast computed?',
     ['run time $\\times$ power $\\times$ carbon intensity of the grid'])), 'small')

_src = '\n'.join(D.FR)
USED = {k for k in cc.R if re.search(r'\\ref' + k + r'(?![A-Za-z])', _src)}
if os.environ.get('AITS_DRAFT'):
    miss = sorted({m.group(1) for m in TOKEN.finditer(_src)} - set(V))
    print("DRAFT: missing", len(miss), [m for m in miss if not m.startswith("h.")])
    for k in miss:
        V.raw(k, '??')
D.references(bib(USED), per=12)
for _k in [k for k, v in V.items() if v == '$<$0.001']:
    D.FR = [f.replace('$p$ = @{' + _k + '}', '$p < 0.001$') for f in D.FR]
D.write(V)
