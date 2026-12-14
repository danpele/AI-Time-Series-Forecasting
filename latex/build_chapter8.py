r"""
build_chapter8.py -- Chapter 8 of AITS (lecture): attention and Transformers for forecasting
=============================================================================================
Every number @{key} comes from Quantlets/Ch_08/ch8_numbers.json (generate_all_charts.py); none is typed by hand,
except the facts of the cited papers (published scores and settings), stated on the slide with the table or section.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter8_attention_transformers_forecasting.tex
Run:
  OMP_NUM_THREADS=3 nice -n 15 python3 Quantlets/Ch_08/ch8_nets.py all      (training, cached per task)
  python3 Quantlets/Ch_08/generate_all_charts.py
  python3 latex/build_chapter8.py && python3 latex/aits_build.py compile 8
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo, TOKEN    # noqa: E402
import ch8_common as cc                                           # noqa: E402
from ch8_common import bib, load, date                            # noqa: E402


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
    'figure': ('ch8_transformer_figure.png', C + 'The-Transformer-model-architecture.png',
               'Figure: Vaswani et al. (2017), Google; CC BY-SA 4.0; Wikimedia Commons'),
    'gomez': ('ch8_gomez.jpg', C + 'Aidan_Gomez_at_\\%22ALL_IN\\%22_2025_03.jpg',
              'Photo: Gabriel Hutchinson (2025); CC BY-SA 4.0; Wikimedia Commons'),
    'bengio': ('ch6_bengio.jpg', C + 'ICLR_2025_-_Yoshua_Bengio_02.jpg',
               'Photo: Xuthoria (2025); CC BY-SA 4.0; Wikimedia Commons'),
    'tsinghua': ('ch8_tsinghua.jpg', C + 'West_school_gate_of_Tsinghua_University_2011042202.JPG',
                 'Photo: Huangdan2060 (2011); CC0; Wikimedia Commons'),
    'ibm': ('ch8_ibm_watson.jpg', C + 'IBM_Thomas_J_Watson_Research_Laboratory_and_grounds.jpg',
            'Photo: Chris Samuel (2010); CC BY 2.0; Wikimedia Commons'),
    'doel': ('ch8_doel.jpg', C + 'Doel_Nuclear_Power_Station_(2016).jpg',
             'Photo: Tadmouri (2016); CC BY-SA 4.0; Wikimedia Commons'),
    'transformer': ('ch7_transformer.jpg', C + 'Substation_Power_Transformer_1.jpg',
                    'Photo: Yoshieslunchbox (2024); CC BY-SA 4.0; Wikimedia Commons'),
}


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.60', wr='0.36', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


D = Deck(8, 'lecture', refs=cc.refs())
TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# NUMBERS
# =============================================================================
N = load()
V = Values()
P = V.put
H4 = (96, 192, 336, 720)
DS = ('ETTh1', 'ETTm2')


def g(*path):
    x = N
    for k in path:
        if not isinstance(x, dict) or str(k) not in x:
            return None
        x = x[str(k)]
    return x


def put(key, val, d=3, sign=False):
    if val is not None:
        P(key, val, d, sign)


def pint(key, val):
    if val is not None:
        V.int(key, val)


def mat(M, d=2):
    return '\\begin{pmatrix}' + ' \\\\ '.join(' & '.join(f'{x:.{d}f}' for x in r) for r in M) + '\\end{pmatrix}'


W = N['worked']
for k in ('S', 'A', 'O', 'Ac', 'Oc'):
    V.raw(f'w.{k}', mat(W[k], 3 if k in ('A', 'Ac') else 2))
V.int('w.N', W['patch']['N'])
V.int('w.pt', W['patch']['scores_point'])
V.int('w.pp', W['patch']['scores_patch'])
P('w.ratio', W['patch']['ratio'], 0)
V.int('w.it.tok', W['itrans']['tokens_h1'])
V.int('w.it.sc', W['itrans']['scores_h1'])
V.int('w.inf.u', W['informer']['u'])
V.int('w.ac.k', W['autocorr']['k'])
for q, v in W['ql'].items():
    P(f'w.ql.{q}', v, 1)
P('w.ql.sum', W['ql_sum'], 1)

for d in DS:
    E = N['ett_data'][d]
    V.int(f'e.{d}.n', E['n'])
    V.int(f'e.{d}.ntr', E['n_tr'])
    V.int(f'e.{d}.nva', E['n_va'])
    V.int(f'e.{d}.nte', E['n_te'])
    V.raw(f'e.{d}.first', date(E['first']))
    V.raw(f'e.{d}.last', date(E['last']))
    V.raw(f'e.{d}.endtr', date(E['end_train']))
    V.raw(f'e.{d}.endva', date(E['end_val']))
    P(f'e.{d}.mtr', E['ot_mean_tr'], 1)
    P(f'e.{d}.mte', E['ot_mean_te'], 1)

AC = N['autocorr']
V.raw('ac.lags', ', '.join(str(x) for x in AC['top_lags']))
P('ac.R24', AC['R24'], 2)
P('ac.R12', AC['R12'], 2)
V.raw('ac.start', date(AC['start']))
V.int('ac.k', AC['k'])

ED = N['epf_data']
V.raw('ep.first', date(ED['first']))
V.raw('ep.last', date(ED['last']))
V.int('ep.n', ED['n_hours'])
for m in ('FR', 'BE'):
    P(f'ep.max.{m}', ED['max'][m], 0)
    P(f'ep.min.{m}', ED['min'][m], 0)
    P(f'ep.mean.{m}', ED['mean_test'][m], 1)
P('ep.cc', ED['corr_c_FR'], 2)
P('ep.ce', ED['corr_e_FR'], 2)
P('ep.cfb', ED['corr_FR_BE'], 2)

for k, d in N['pub'].items():
    for h, (mse, mae) in d.items():
        P(f'pub.{k}.{h}.mse', mse, 3)
        P(f'pub.{k}.{h}.mae', mae, 3)

for mod, tag in (('patch', 'pt'), ('itrans', 'it'), ('autoformer', 'af')):
    for d in DS:
        for h in H4:
            r = g(mod, 'm', f'{d}_{h}')
            if r is None:
                continue
            for s in ('mse', 'mae'):
                P(f'{tag}.{d}.{h}.{s}', r[s], 3)
            if 'gap_mse' in r:
                P(f'{tag}.{d}.{h}.gap', r['gap_mse'], 1, sign=True)
            pint(f'{tag}.{d}.{h}.npar', r['npar'])
            P(f'{tag}.{d}.{h}.min', r['secs'] / 60, 1)
            pint(f'{tag}.{d}.{h}.ep', r['epochs'])
            pint(f'{tag}.{d}.{h}.best', r['best_epoch'])
    for d in DS:
        put(f'{tag}.{d}.gap', g(mod, 'avg_gap', d), 1, sign=True)

A = g('patch', 'attn')
if A:
    P('pa.last', 100 * A['last_patch_share'], 1)
    P('pa.first', 100 * A['first_patch_share'], 1)
    P('pa.max', 100 * A['max_cell'], 1)
    P('pa.unif', 100 * A['uniform'], 1)
    P('pa.diag', 100 * A['diag_mean'], 1)
    P('pa.lag3', 100 * A['lag3'], 1)
    P('pa.lag0', 100 * A['lag_profile'][0], 1)
    P('pa.lag1', 100 * A['lag_profile'][1], 1)
    V.raw('pa.top', ', '.join(str(x + 1) for x in A['top_keys'][:3]))
    V.raw('pa.start', date(A['start']))
put('pt.ex.mae', g('patch', 'example', 'mae_patch'), 2)
if g('patch', 'example'):
    V.raw('pt.ex.start', date(g('patch', 'example', 'start')))
put('pt.h720.first', g('patch', 'mse_h_720', 'first'), 3)
put('pt.h720.last', g('patch', 'mse_h_720', 'last'), 3)
MC = g('patch', 'mse_c')
if MC:
    for k, v in MC.items():
        P(f'pt.c.{k}', v, 3)
for m in ('patchtst', 'itrans'):
    for Lb, v in (g('lookback', m) or {}).items():
        P(f'lb.{m}.{Lb}', v, 3)
for k in ('pci', 'nopatch', 'mix', 'none'):
    r = g('ablation', k)
    if r:
        P(f'ab.{k}.mse', r['mse'], 3)
        P(f'ab.{k}.mae', r['mae'], 3)
        P(f'ab.{k}.min', r['secs'] / 60, 1)
        P(f'ab.{k}.pmse', r['pub_mse'], 3)
        P(f'ab.{k}.pmae', r['pub_mae'], 3)
IA = g('itrans', 'attn')
if IA:
    V.raw('ia.top', IA['OT_top'])
    V.raw('ia.start', date(IA['start']))
    V.raw('ia.next', IA['OT_next'])
    P('ia.nextw', 100 * IA['OT_next_w'], 1)
    P('ia.self', 100 * IA['OT_self'], 1)
    P('ia.time', 100 * IA['time_share'], 1)
    P('ia.unif', 100 / len(IA['labels']), 1)
    for lab, v in zip(IA['labels'], IA['OT_row']):
        if lab in ('HUFL', 'HULL', 'MUFL', 'MULL', 'LUFL', 'LULL', 'OT'):
            P(f'ia.{lab}', 100 * v, 1)
CP = g('compare')
if CP:
    for k, r in CP['dm'].items():
        P(f'dm.{k}.d', r['dbar'], 3, sign=True)
        P(f'dm.{k}.t', r['hln'], 2, sign=True)
        P(f'dm.{k}.p', r['p'], 3)
        V.int(f'dm.{k}.T', r['T'])
    _cells = [(g('patch', 'm', f'{d}_{h}', 'mse'), g('itrans', 'm', f'{d}_{h}', 'mse'), CP['dm'].get(f'{d}_{h}'))
              for d in DS for h in H4]
    V.int('dm.n_cells', len(_cells))
    V.int('dm.n_pt_lower', sum(1 for a, b, _ in _cells if a is not None and b is not None and a < b))
    V.int('dm.n_sig', sum(1 for *_, r in _cells if r and r['p'] < 0.05))
    for k, d in CP['ch7'].items():
        for h, v in d.items():
            P(f'c7.{k}.{h}', v, 3)
    for k, r in CP['cost'].items():
        V.int(f'co.{k}.npar', r['npar'])
        P(f'co.{k}.min', r['secs'] / 60, 1)
        V.int(f'co.{k}.ep', r['epochs'])

TE = g('tft_epf')
if TE:
    V.int('te.n', TE['n_days'])
    for m in ('FR', 'BE'):
        for k, t in (('TFT (median)', 'tft'), ('LEAR', 'lear'), ('Naive', 'sn')):
            P(f'te.{m}.{t}', TE['m'][f'{m}|{k}'], 2)
            for y in (2015, 2016):
                P(f'te.{m}.{t}.{y}', TE['year'][f'{m}|{k}|{y}'], 2)
        for k, t in (('LEAR', 'lear'), ('Naive', 'sn')):
            r = TE['dm'][f'{m}|{k}']
            P(f'te.dm.{m}.{t}.d', r['dbar'] / 24, 2, sign=True)
            P(f'te.dm.{m}.{t}.t', r['hln'], 2, sign=True)
            P(f'te.dm.{m}.{t}.p', r['p'], 3)
        P(f'te.{m}.cov', 100 * TE['m'][f'{m}|cover80'], 1)
        P(f'te.{m}.wid', TE['m'][f'{m}|width80'], 1)
        for q in ('0.1', '0.5', '0.9'):
            P(f'te.{m}.below{q}', 100 * TE['m'][f'{m}|below{q}'], 1)
        P(f'te.{m}.q50', TE['m'][f'{m}|qrisk0.5'], 3)
        P(f'te.{m}.q90', TE['m'][f'{m}|qrisk0.9'], 3)
    WK = TE['week']
    V.raw('te.wk.first', date(WK['first']))
    V.raw('te.wk.last', date(WK['last']))
    P('te.wk.cov', 100 * WK['cover'], 0)
    P('te.wk.tft', WK['mae_tft'], 2)
    P('te.wk.lear', WK['mae_lear'], 2)
    for y in (2015, 2016):
        f = TE[f'fit{y}']
        V.int(f'te.{y}.ep', f['epochs'])
        V.int(f'te.{y}.best', f['best'])
        P(f'te.{y}.min', f['secs'] / 60, 0)
        V.int(f'te.{y}.ntr', f['n_train'])
    V.int('te.npar', TE['fit2016']['npar'])
TI = g('tft_interp')
if TI:
    for nm, t in (('Price', 'price'), ('Generation forecast', 'c'), ('Load forecast', 'e'), ('Hour of day', 'hour'),
                  ('Day of week', 'dow'), ('Public holiday', 'hol')):
        put(f'ti.p.{t}', 100 * TI['epf_past'][nm], 1)
        if nm in TI['epf_future']:
            P(f'ti.f.{t}', 100 * TI['epf_future'][nm], 1)
    P('ti.lag24', 100 * TI['epf_lag']['24'], 2)
    P('ti.lag168', 100 * TI['epf_lag']['168'], 2)
    P('ti.lagmean', 100 * TI['epf_lag']['mean'], 2)
    V.raw('ti.top', ', '.join(str(x) for x in TI['epf_lag']['top'][:3]))
    if 'elec_past' in TI:
        for nm, t in (('Hour of day', 'hour'), ('Day of week', 'dow'), ('Time index', 'time'),
                      ('Power usage', 'y')):
            P(f'ti.ep.{t}', TI['elec_past'][nm], 3)
            if nm in TI['elec_future']:
                P(f'ti.ef.{t}', TI['elec_future'][nm], 3)
        P('ti.el24', 100 * TI['elec_lag']['24'], 2)
        P('ti.el168', 100 * TI['elec_lag']['168'], 2)
        P('ti.elmean', 100 * TI['elec_lag']['mean'], 2)
        V.raw('ti.eltop', ', '.join(str(x) for x in TI['elec_lag']['top'][:3]))
TL = g('tft_elec')
if TL:
    V.int('tl.ids', TL['n_ids'])
    V.int('tl.nw', TL['n_windows'])
    for k in ('p50', 'p90', 'p10'):
        P(f'tl.{k}', TL[k], 3)
    P('tl.cov', 100 * TL['cover80'], 1)
    V.int('tl.ep', TL['epochs'])
    V.int('tl.best', TL['best'])
    P('tl.hrs', TL['secs'] / 3600, 1)
    V.int('tl.npar', TL['npar'])
    V.int('tl.ntr', TL['n_train'])
    V.int('tl.nva', TL['n_valid'])
    for k, t in (('TFT', 'tft'), ('DeepAR (Chapter 6)', 'dar'), ('LightGBM (Chapter 6)', 'lgb'),
                 ('Seasonal naive (168)', 'sn')):
        r = TL['daily'].get(k, {})
        for s in ('p50', 'p90'):
            put(f'tl.d.{t}.{s}', r.get(s), 3)

# =============================================================================
# OPENING
# =============================================================================
D.frame("Today's question", L(
    ('\\textbf{Question}: does attention help forecasting?',
     ['Chapter 6: recurrent and convolutional networks read a window step by step',
      'Chapter 7: dense networks map the whole window to the whole horizon',
      'this chapter: every position of the window can look at every other one']),
    ('Answer of this chapter',
     ['attention on time steps is costly and mixes channels',
      'on ETT, channel-independent and variate tokens give the lowest errors',
      'patches mainly cut the cost of a long window',
      'TFT adds covariates and quantiles, but LEAR stays ahead on prices']),
    ('Every model is replicated on real data',
     ['the exact published specification, the table cited on the slide',
      'the ETT protocol of Chapter 7, electricity loads and day-ahead prices'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.75cm, minimum height=0.86cm}]
\node[box] (a) {\textbf{1. Attention}\\refresher};
\node[box, right=of a] (b) {\textbf{2. Informer,}\\Autoformer};
\node[box, right=of b] (c) {\textbf{3. TFT}};
\node[box, right=of c, fill=IDAred!10, draw=IDAred] (d) {\textbf{4. Case}\\electricity};
\node[box, right=of d, fill=IDAred!10, draw=IDAred] (e) {\textbf{5. Case}\\prices};
\node[box, below=0.38cm of a] (f) {\textbf{6. PatchTST}};
\node[box, right=of f] (g) {\textbf{7. iTrans-}\\\textbf{former}};
\node[box, right=of g, fill=IDAred!10, draw=IDAred] (h) {\textbf{8. Case}\\ETT benchmark};
\node[box, right=of h] (i) {\textbf{9. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, f/g, g/h, h/i} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\draw[-{Latex}, thick, MainBlue] (e.south) |- ++(0,-0.19) -| (f.north);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('Five Transformer designs for forecasting',
     ['Informer and Autoformer (2021), TFT (2021), PatchTST (2023), iTransformer (2024)']),
    ('Replications of published experiments',
     ['each with the settings of the paper and its official code',
      'published and replicated scores side by side']),
    ('Evaluation as in Chapters 1 to 7',
     ['the same splits as Chapter 7, Diebold--Mariano (DM) tests, benchmarks'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Recurrent and convolutional networks (Chapter 6)',
     ['long short-term memory (LSTM) cells, encoder and decoder',
      'DeepAR on the electricity data, quantile forecasts']),
    ('Dense forecasters (Chapter 7)',
     ['direct multi-output forecasts of the whole horizon',
      'reversible instance normalisation (RevIN)',
      'the long-horizon protocol on the ETT data, N-HiTS and TiDE']),
    ('Linear algebra',
     ['matrix products, softmax of a vector, dot products as similarities'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Probabilistic forecasts (Chapter 4)',
     ['quantiles, the pinball (quantile) loss, coverage of intervals']),
    ('Electricity price forecasting (Chapter 5)',
     ['day-ahead auction, 24 hourly prices of day $d$ fixed on day $d-1$',
      'the LEAR model and the open benchmark of \\refLago']),
    ('Forecast comparison (Chapter 1)',
     ['loss differentials, DM test with the HLN correction'])), 'small')

F('Learning outcomes', L(
    ('Write scaled dot-product attention',
     ['multiple heads, masks, and the cost in the number of tokens']),
    ('Explain sparse and lag-based attention',
     ['ProbSparse attention of Informer, auto-correlation of Autoformer']),
    ('Specify the Temporal Fusion Transformer (TFT)',
     ['gating, variable selection, interpretable attention, quantile outputs']),
    ('Explain patching and channel independence',
     ['PatchTST, and the inverted tokens of iTransformer']),
    ('Replicate a published result and compare it',
     ['the exact specification, the published table, a test of the gap'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.6cm}' + TB + 'p{4.4cm}' + TB + 'p{2.6cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['ETTh1 (hourly) and ETTm2 (15 minutes), 7 channels, @{e.ETTh1.first} to @{e.ETTh1.last} & Electricity Transformer Temperature data \\refZhou & Autoformer, PatchTST, iTransformer',
     'Electricity: hourly consumption of 370 customers, 2011 to 2014 & UCI repository \\refTrindade & TFT',
     'Day-ahead prices of France and Belgium, @{ep.first} to @{ep.last}, with the French generation and load forecasts & open benchmark of \\refLago & TFT, LEAR'],
    size='footnotesize') + L(
    ('ETT: measurements of two electricity transformers',
     ['six load channels and the oil temperature (OT)', 'the same splits as in Chapter 7'])), 'small')

chart('The ETT data and the splits', 'aits_ch8_ett_data', 'AITS_ch8_autoformer', [
    ('Daily mean of the oil temperature (OT)',
     ['12 months of training, 4 of validation, 4 of test: the rows of Chapter 7',
      'ETTh1: @{e.ETTh1.ntr}, @{e.ETTh1.nva} and @{e.ETTh1.nte} hours',
      'ETTm2: @{e.ETTm2.ntr}, @{e.ETTm2.nva} and @{e.ETTm2.nte} quarter-hours'])],
    h='0.46\\textheight')

# =============================================================================
# 1. ATTENTION REFRESHER
# =============================================================================
D.section('Review of attention and the Transformer')

chart('Attention weights of a forecasting Transformer', 'aits_ch8_attn_map', 'AITS_ch8_patchtst', [
    ('PatchTST on ETTh1, $L = 336$ hours, $H = 96$',
     ['left: one test window of the oil temperature and the forecast',
      'right: attention between the 42 patches, mean over 512 test windows'])],
    h='0.5\\textheight')

interp('the attention map', [
    ('Each row: how one patch weighs all patches',
     ['each row sums to one', 'uniform weights would be @{pa.unif}\\% per patch']),
    ('The mean map is close to uniform',
     ['largest cell @{pa.max}\\%: no patch dominates on average',
      'a mean over windows can hide the patterns of single windows']),
    ('Near patches get less weight than far ones',
     ['the patch itself @{pa.lag0}\\%, the next one @{pa.lag1}\\%, 3 patches back @{pa.lag3}\\%',
      'the first patch @{pa.first}\\% and the last patch @{pa.last}\\% of all weight']),
    ('The structure behind the map',
     ['queries, keys and values: the rest of this section'])])

F('Attention as a soft look-up', L(
    ('A dictionary with keys and values',
     ['a query is compared with every key',
      'the answer is a weighted mean of the values, not one value']),
    ('Weights from similarities',
     [Eq('\\mathbf{o} = \\sum_{j=1}^{n} \\alpha_j \\mathbf{v}_j, \\qquad \\alpha_j = \\frac{\\exp\\left(s(\\mathbf{q}, \\mathbf{k}_j)\\right)}{\\sum_{l=1}^{n} \\exp\\left(s(\\mathbf{q}, \\mathbf{k}_l)\\right)}'),
      '$\\mathbf{q}$: query, $\\mathbf{k}_j$, $\\mathbf{v}_j$: key and value of token $j$, $n$: number of tokens',
      '$s$: similarity score, $\\alpha_j \\geq 0$ with $\\sum_j \\alpha_j = 1$']),
    ('Origin: translation with recurrent networks',
     ['\\refBahdanau: the decoder attends to the states of the encoder'])), 'small')

pframe('Origins of attention', [
    ('\\refBahdanau',
     ['Montr\\\'eal, with Yoshua Bengio',
      'additive score $s(\\mathbf{q}, \\mathbf{k}) = \\mathbf{w}^\\top \\tanh(W_1 \\mathbf{q} + W_2 \\mathbf{k})$',
      'attention on top of a recurrent encoder and decoder']),
    ('\\refVaswani',
     ['attention alone, without recurrence', 'the Transformer of this chapter'])],
    'bengio', 'Yoshua Bengio, co-author of the first attention model', h='0.42\\textheight')

F('Scaled dot-product attention', L(
    ('Queries, keys, values: maps of the tokens',
     [Eq('Q = X W^Q, \\quad K = X W^K, \\quad V = X W^V, \\qquad X \\in \\mathbb{R}^{n \\times d}'),
      '$X$: one token per row, $d$: model width',
      '$W^Q, W^K \\in \\mathbb{R}^{d \\times d_k}$, $W^V \\in \\mathbb{R}^{d \\times d_v}$: learned weights']),
    ('Attention, equation (1) of \\refVaswani',
     [Eq('\\mathrm{Attention}(Q, K, V) = \\mathrm{softmax}\\left(\\frac{Q K^\\top}{\\sqrt{d_k}}\\right) V'),
      'softmax over each row: the weights of one query over all keys',
      '$\\sqrt{d_k}$: keeps the scores at unit variance when $d_k$ grows'])), 'small')

F('Worked example: attention by hand (1/2)', L(
    ('Three tokens in two dimensions',
     [Eq('Q = \\begin{pmatrix} 1 & 0 \\\\ 0 & 1 \\\\ 1 & 1 \\end{pmatrix}, \\quad K = \\begin{pmatrix} 1 & 0 \\\\ 1 & 1 \\\\ 0 & 1 \\end{pmatrix}, \\quad V = \\begin{pmatrix} 2 & 0 \\\\ 0 & 2 \\\\ 4 & 4 \\end{pmatrix}, \\quad d_k = 2')]),
    ('Scores and weights',
     [Eq('S = \\frac{Q K^\\top}{\\sqrt{2}} = @{w.S}, \\qquad A = \\mathrm{softmax}(S) = @{w.A}'),
      'row 1: the first query matches keys 1 and 2 equally',
      'row 3: the third query weighs key 2 most'])), 'small')

F('Worked example: attention by hand (2/2)', L(
    ('Outputs: weighted means of the values',
     [Eq('O = A V = @{w.O}'),
      'token 1: $0.401 \\cdot (2, 0) + 0.401 \\cdot (0, 2) + 0.198 \\cdot (4, 4)$']),
    ('With a causal mask: token $i$ sees tokens $j \\le i$',
     [Eq('A^{\\text{causal}} = @{w.Ac}, \\qquad O^{\\text{causal}} = @{w.Oc}'),
      'masked scores set to $-\\infty$ before the softmax',
      'token 1 can only copy its own value'])), 'small')

F('Multi-head attention', L(
    ('Several attentions in parallel',
     [Eq('\\mathrm{head}_h = \\mathrm{Attention}\\left(X W^Q_h, X W^K_h, X W^V_h\\right), \\quad h = 1, \\dots, m_H'),
      Eq('\\mathrm{MultiHead}(X) = \\left[\\mathrm{head}_1, \\dots, \\mathrm{head}_{m_H}\\right] W^O'),
      '$m_H$: number of heads, $d_k = d_v = d / m_H$, $W^O \\in \\mathbb{R}^{d \\times d}$']),
    ('Why several heads',
     ['each head can follow another relation: the last day, the last week, a channel']),
    ('Settings of \\refVaswani, Section 3.2.2',
     ['$d = 512$, $m_H = 8$ heads, $d_k = d_v = 64$'])), 'small')

F('Positional encoding and the order of the inputs', L(
    ('Attention is permutation equivariant',
     ['reordering the tokens reorders the outputs in the same way',
      'the time order must be added to the tokens']),
    ('Sinusoidal encoding',
     [Eq('\\mathrm{PE}_{(t, 2i)} = \\sin\\left(t / 10000^{2i/d}\\right), \\qquad \\mathrm{PE}_{(t, 2i+1)} = \\cos\\left(t / 10000^{2i/d}\\right)'),
      '$t$: position of the token, $i = 0, \\dots, d/2 - 1$: index of the dimension',
      'Section 3.5 of \\refVaswani']),
    ('Learned positions',
     ['a free vector per position, as in PatchTST',
      'calendar features: hour, day of week, as in Informer and iTransformer'])), 'small')

F('The encoder layer', L(
    ('Two sub-layers, each with a residual connection',
     [Eq('Z = \\mathrm{Norm}\\left(X + \\mathrm{MultiHead}(X)\\right), \\qquad X\' = \\mathrm{Norm}\\left(Z + \\mathrm{FFN}(Z)\\right)'),
      Eq('\\mathrm{FFN}(\\mathbf{z}) = W_2\\, \\phi\\left(W_1 \\mathbf{z} + \\mathbf{b}_1\\right) + \\mathbf{b}_2'),
      '$\\phi$: ReLU or GELU, applied to each token separately',
      '$W_1 \\in \\mathbb{R}^{d_{ff} \\times d}$: inner width $d_{ff}$ (2048 in \\refVaswani)']),
    ('Attention mixes tokens',
     ['the feed-forward network (FFN) mixes the features of each token',
      'a stack of $N$ layers, $N = 6$ in the original model'])), 'small')

F('Layer and batch normalisation', L(
    ('Layer normalisation (LN), \\refBa',
     [Eq('\\mathrm{LN}(\\mathbf{z}) = \\boldsymbol\\gamma \\odot \\frac{\\mathbf{z} - \\mu(\\mathbf{z})}{\\sigma(\\mathbf{z})} + \\boldsymbol\\beta'),
      '$\\mu$, $\\sigma$: mean and standard deviation over the $d$ features of one token']),
    ('Batch normalisation (BN), \\refIoffe',
     ['each feature standardised over the tokens of the mini-batch',
      'PatchTST replaces LN by BN: fewer outliers in the time-series embeddings']),
    ('iTransformer: LN over each variate token',
     ['removes the level and scale differences between channels'])), 'small')

pframe('The Transformer of 2017', [
    ('\\refVaswani',
     ['eight authors, most at Google Brain and Google Research',
      'machine translation, English to German and French']),
    ('Encoder--decoder of attention layers',
     ['the decoder uses masked self-attention and cross-attention',
      'all positions processed in parallel, unlike a recurrent network']),
    ('In forecasting',
     ['the encoder reads the window, the decoder emits the horizon'])],
    'figure', 'The Transformer, Figure 1 of the paper', h='0.6\\textheight', wl='0.58', wr='0.38')

pframe('Aidan Gomez, co-author of the Transformer', [
    ('Aidan N. Gomez',
     ['an undergraduate intern at Google Brain in 2017',
      'later a co-founder of the language-model company Cohere']),
    ('Why the paper matters for forecasting',
     ['the encoder layer of this chapter is the layer of 2017',
      'the designs differ in what a token is and how they attend'])],
    'gomez', 'Aidan Gomez in 2025', h='0.48\\textheight')

F('Tokens of a time series', L(
    ('Time-step tokens: Informer, Autoformer',
     ['one token per time step, all channels in one vector',
      'cost of attention grows with $L^2$']),
    ('Patch tokens: PatchTST, \\refNie',
     ['one token per segment of $P$ steps of one channel',
      'as the image patches of \\refDosovitskiy']),
    ('Variate tokens: iTransformer, \\refLiu',
     ['one token per channel, the whole window of that channel',
      'attention between channels, not between times']),
    ('Mixed tokens: TFT, \\refLim',
     ['an LSTM builds local tokens, attention on top'])), 'small')

chart('Cost of attention against the look-back window', 'aits_ch8_cost', 'AITS_ch8_attention', [
    ('Attention scores per layer and head, log scale',
     ['time steps: $L^2$', 'patches: $N^2$ with $N = \\lfloor (L - P)/S \\rfloor + 2$',
      'variate tokens: the number of channels squared, independent of $L$'])],
    h='0.5\\textheight')

interp('the cost of attention', [
    ('$L = 336$: @{w.pt} scores for time-step tokens',
     ['@{w.N} patches give @{w.pp} scores: @{w.ratio} times fewer']),
    ('ETTh1 with variate tokens',
     ['7 channels and 4 calendar tokens: @{w.it.tok} tokens, @{w.it.sc} scores']),
    ('ProbSparse of Informer: about $5 \\lceil \\ln L \\rceil L$',
     ['a cut in cost of the time-step design, still more than patches']),
    ('Cost is one reason, accuracy is another',
     ['Sections 6 to 8 test whether the cheaper tokens also forecast better'])])

qa([('A Transformer reads 720 hourly values',
     ['of one series, as 720 time-step tokens',
      'or as patches of 16 with stride 8',
      'which design has the cheaper attention, and by how much?'])],
   [('Patches',
     ['$N = \\lfloor (720 - 16)/8 \\rfloor + 2 = 90$ tokens',
      '$90^2 = 8\\,100$ scores against $720^2 = 518\\,400$: 64 times fewer']),
    ('Rule of thumb',
     ['the cost falls with the square of the stride'])])

recap('attention', [
    ('Attention: weighted means of values',
     ['weights from the softmax of scaled query--key products']),
    ('Heads, positions and normalisation',
     ['the encoder layer: attention, FFN, residuals, LN or BN']),
    ('The token sets the cost and the bias',
     ['time steps, patches, variates, LSTM states'])])

# =============================================================================
# 2. INFORMER AND AUTOFORMER
# =============================================================================
D.section('Informer and Autoformer: attention for long sequences')

F('Long sequence time-series forecasting', L(
    ('The setting of \\refZhou',
     ['input windows and horizons of hundreds of steps',
      'multivariate: all channels in one model']),
    ('Two obstacles of the vanilla Transformer',
     ['memory and time of attention grow with $L^2$',
      'a step-by-step decoder is slow and accumulates errors']),
    ('Earlier answer: LogSparse attention',
     ['\\refLi', 'each token attends to positions at exponentially growing distances'])), 'small')

F('Informer: ProbSparse attention', L(
    ('Most queries attend almost uniformly',
     [Eq('M(\\mathbf{q}_i, K) = \\ln \\sum_{j=1}^{L_K} e^{\\mathbf{q}_i \\mathbf{k}_j^\\top / \\sqrt{d}} - \\frac{1}{L_K} \\sum_{j=1}^{L_K} \\frac{\\mathbf{q}_i \\mathbf{k}_j^\\top}{\\sqrt{d}}'),
      '$M$: log-sum-exp minus the mean score, a measure of how peaked query $i$ is',
      '$L_K$: number of keys, $d$: width of queries and keys',
      '$M = \\ln L_K$ for uniform weights: $M - \\ln L_K$ is a Kullback--Leibler divergence']),
    ('Only the $u$ most active queries are computed',
     ['$u = c \\ln L_Q$, the other queries output the mean of the values',
      '$M$ approximated by max minus mean on $L_K \\ln L_Q$ sampled pairs',
      'equations (2) to (4) of \\refZhou, cost $O(L \\ln L)$'])), 'small')

F('Informer: distilling and a one-pass decoder', L(
    ('Self-attention distilling',
     [Eq('X_{j+1} = \\mathrm{MaxPool}\\left(\\mathrm{ELU}\\left(\\mathrm{Conv1d}\\left(\\left[X_j\\right]_{\\mathrm{AB}}\\right)\\right)\\right)'),
      '$[X_j]_{\\mathrm{AB}}$: output of attention block $j$, ELU: exponential linear unit',
      'max-pooling with stride 2 halves the sequence after each layer']),
    ('Generative decoder',
     ['input: the last $L_{\\text{token}}$ known values and $H$ placeholders of zero',
      'all $H$ steps in one forward pass, no recursion']),
    ('Inputs',
     ['values, a learned position and calendar stamps, added in one embedding'])), 'small')

F('Autoformer: series decomposition inside the network', L(
    ('Decomposition block, \\refWu',
     [Eq('\\mathcal{X}_t = \\mathrm{AvgPool}\\left(\\mathrm{Padding}(\\mathcal{X})\\right), \\qquad \\mathcal{X}_s = \\mathcal{X} - \\mathcal{X}_t'),
      '$\\mathcal{X}$: a window of all channels, $\\mathcal{X}_t$: trend, $\\mathcal{X}_s$: seasonal part',
      'moving average of 25 steps, the ends padded with the first and last value',
      'equation (1) of the paper']),
    ('After every attention and FFN block',
     ['the encoder keeps the seasonal part only',
      'the decoder accumulates the trend parts into a trend forecast']),
    ('The idea of the classical decomposition',
     ['trend plus seasonal part plus remainder, here learned inside the network'])), 'small')

F('Autoformer: attention by auto-correlation', L(
    ('Auto-correlation of a series at lag $\\tau$',
     [Eq('\\mathcal{R}_{\\mathcal{X}\\mathcal{X}}(\\tau) = \\lim_{L \\to \\infty} \\frac{1}{L} \\sum_{t=1}^{L} \\mathcal{X}_t \\mathcal{X}_{t - \\tau}')]),
    ('All lags at once by the Wiener--Khinchin theorem',
     [Eq('\\mathcal{S}_{\\mathcal{X}\\mathcal{X}}(f) = \\mathcal{F}(\\mathcal{X}_t)\\, \\mathcal{F}^*(\\mathcal{X}_t), \\qquad \\mathcal{R}_{\\mathcal{X}\\mathcal{X}}(\\tau) = \\mathcal{F}^{-1}\\left(\\mathcal{S}_{\\mathcal{X}\\mathcal{X}}(f)\\right)'),
      '$\\mathcal{F}$: fast Fourier transform (FFT), $^*$: complex conjugate',
      'equation (8) of \\refWu, cost $O(L \\log L)$']),
    ('Queries and keys replace $\\mathcal{X}_t$ and $\\mathcal{X}_{t-\\tau}$',
     ['the correlation is computed between the query and the key series'])), 'small')

F('Autoformer: time-delay aggregation', L(
    ('Choose the $k$ lags with the largest correlation',
     [Eq('\\tau_1, \\dots, \\tau_k = \\arg \\mathrm{Topk}_{\\tau}\\, \\mathcal{R}_{Q,K}(\\tau), \\qquad k = \\lfloor c \\ln L \\rfloor'),
      Eq('\\hat{\\mathcal{R}}(\\tau_1), \\dots, \\hat{\\mathcal{R}}(\\tau_k) = \\mathrm{softmax}\\left(\\mathcal{R}_{Q,K}(\\tau_1), \\dots, \\mathcal{R}_{Q,K}(\\tau_k)\\right)'),
      Eq('\\mathrm{AutoCorrelation}(Q, K, V) = \\sum_{i=1}^{k} \\mathrm{Roll}(V, \\tau_i)\\, \\hat{\\mathcal{R}}(\\tau_i)')]),
    ('Reading',
     ['$\\mathrm{Roll}(V, \\tau)$: the value series shifted by $\\tau$ steps, circularly',
      'aggregates whole sub-series one period apart, not single points',
      '$c = 1$ and $L = 96$ give $k = $ @{w.ac.k} lags, equation (6) of \\refWu'])), 'small')

chart('Decomposition and auto-correlation of one window', 'aits_ch8_autocorr', 'AITS_ch8_autoformer', [
    ('ETTh1 oil temperature, 96 hours',
     ['window ending @{ac.start}',
      'left: moving average of 25 hours and the seasonal remainder',
      'right: $\\mathcal{R}(\\tau)$ of the seasonal part by FFT, the top lags in red'])],
    h='0.5\\textheight')

interp('the auto-correlation', [
    ('Correlation at 24 hours: @{ac.R24}',
     ['at 12 hours: @{ac.R12}', 'the daily cycle of the oil temperature appears in the seasonal part']),
    ('The top @{ac.k} lags: @{ac.lags}',
     ['lag 0 and the neighbouring lags, since $\\mathcal{R}$ is circular',
      'with $k = 4$ the daily lag is not among them in this window']),
    ('Consequence for the model',
     ['aggregation by lags works when the period dominates the short lags',
      'learned projections of $Q$ and $K$ can sharpen the peaks'])])

F('Autoformer: the architecture', L(
    ('Encoder: $N = 2$ layers',
     [Eq('\\mathcal{S}^{1} = \\mathrm{Decomp}\\left(\\mathrm{AutoCorr}(\\mathcal{X}) + \\mathcal{X}\\right), \\qquad \\mathcal{S}^{2} = \\mathrm{Decomp}\\left(\\mathrm{FFN}(\\mathcal{S}^{1}) + \\mathcal{S}^{1}\\right)'),
      'the trend parts are dropped, the seasonal part goes on']),
    ('Decoder: $M = 1$ layer',
     ['input: the last $L/2$ steps of the window and $H$ placeholders',
      'seasonal path: self- and cross-auto-correlation with the encoder',
      'trend path: the trend parts accumulated, projected and added']),
    ('Output',
     ['the sum of the seasonal and the trend forecasts'])), 'small')

F('Replication: Autoformer on ETTm2', L(
    ('Published specification',
     ['\\refWu, Section 4 and the official script for ETTm2',
      'input 96, decoder start 48, $d = 512$, 8 heads, $d_{ff} = 2048$',
      '2 encoder and 1 decoder layers, moving average 25, $c = 1$, dropout 0.05']),
    ('Training',
     ['Adam, learning rate $10^{-4}$ halved each epoch, batch 32, MSE loss',
      'at most 10 epochs, early stopping after 3 without gain on validation']),
    ('Data',
     ['ETTm2 with the 12/4/4-month split of Chapter 7',
      'channels standardised with the training mean and standard deviation']),
    ('Published result',
     ['\\refWu, Table 1, the column ETT (ETTm2), input length 96'])), 'small')

chart('Autoformer on ETTm2: replicated and published', 'aits_ch8_autoformer', 'AITS_ch8_autoformer', [
    ('Test MSE on standardised data, log scale',
     ['rolling windows over the test split', 'dashed: Table 1 of \\refWu, for Autoformer and for Informer'])],
    h='0.5\\textheight')

F('Autoformer on ETTm2: table of scores', table(
    'lrrrrrr', '$H$ & \\textbf{MSE} & \\textbf{MAE} & \\textbf{MSE, Table 1} & \\textbf{MAE, Table 1} & \\textbf{Informer MSE} & \\textbf{epochs}',
    [f'{h} & @{{af.ETTm2.{h}.mse}} & @{{af.ETTm2.{h}.mae}} & @{{pub.autoformer_ETTm2.{h}.mse}} & '
     f'@{{pub.autoformer_ETTm2.{h}.mae}} & @{{pub.informer_ETTm2.{h}.mse}} & @{{af.ETTm2.{h}.ep}}' for h in H4],
    size='scriptsize') + L(
    ('Replicated against published',
     ['@{af.ETTm2.96.mse} against @{pub.autoformer_ETTm2.96.mse} at $H = 96$',
      '@{af.ETTm2.720.mse} against @{pub.autoformer_ETTm2.720.mse} at $H = 720$',
      'largest absolute MSE gap over the four horizons: @{af.maxgap}']),
    ('Informer, reported in the same table',
     ['MSE @{pub.informer_ETTm2.720.mse} at $H = 720$: the error grows fast with $H$']),
    ('Table 10 of \\refWu',
     ['a standard deviation of about 0.02 over runs at $H = 96$'])), 'small')

pframe('The group behind Autoformer and iTransformer', [
    ('School of Software, Tsinghua University, Beijing',
     ['Mingsheng Long and co-authors', '\\refWu: Autoformer, Neural Information Processing Systems (NeurIPS) 2021',
      '\\refLiu: iTransformer, ICLR 2024']),
    ('Time-Series-Library',
     ['open code for many long-horizon models on the same splits',
      'the scripts used for the replications of this chapter'])],
    'tsinghua', 'West gate of Tsinghua University', h='0.42\\textheight')

qa([('Autoformer picks $k = \\lfloor \\ln 96 \\rfloor = 4$ lags',
     ['the data are hourly with a daily cycle',
      'what happens if the window is 96 quarter-hours (ETTm2)?'])],
   [('96 quarter-hours are 24 hours',
     ['the daily lag equals the window: $\\tau = 96$ is not a lag of the window',
      'the strongest lags are short ones, a few quarter-hours']),
    ('Consequence',
     ['the period aggregation is weak for a window of one period',
      'longer windows or the trend path must carry the daily cycle'])])

recap('Informer and Autoformer', [
    ('Informer: sparse queries, distilling',
     ['a one-pass decoder, cost $O(L \\ln L)$', 'its error grows quickly with the horizon']),
    ('Autoformer: decomposition and auto-correlation',
     ['attention between lagged sub-series, computed by FFT']),
    ('Replicated on ETTm2 with the published settings',
     ['the next designs change the tokens, not only the attention'])])

# =============================================================================
# 3. TFT
# =============================================================================
D.section('Temporal Fusion Transformer (TFT)')

F('Multi-horizon forecasting with mixed inputs', L(
    ('The setting of \\refLim',
     ['many related series, a horizon of $\\tau_{\\max}$ steps',
      'quantile forecasts of each step, not only the mean']),
    ('Three kinds of inputs',
     ['static covariates $\\mathbf{s}_i$: the identity of a customer or a market',
      'past-observed inputs $\\mathbf{z}_{i,t}$: known only up to the origin',
      'known future inputs $\\mathbf{x}_{i,t}$: calendar, forecasts of generation and load']),
    ('The forecast',
     [Eq('\\hat y_i(q, t, \\tau) = f_q\\left(\\tau, y_{i, t-k:t}, \\mathbf{z}_{i, t-k:t}, \\mathbf{x}_{i, t-k:t+\\tau}, \\mathbf{s}_i\\right)'),
      '$q$: quantile level, $\\tau$: lead time, $k$: length of the look-back'])), 'small')

TFTFIG = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, >=Latex, node distance=0.26cm,
  b/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum height=0.46cm, minimum width=2.2cm},
  r/.style={draw=IDAred, fill=IDAred!8, rounded corners, align=center, minimum height=0.46cm, minimum width=2.2cm}]
\node[b] (s) {static covariates};
\node[b, right=0.7cm of s] (p) {past inputs};
\node[b, right=0.7cm of p] (f) {known future inputs};
\node[r, below=of s] (se) {static encoders};
\node[r, below=of p] (vp) {variable selection};
\node[r, below=of f] (vf) {variable selection};
\node[b, below=of vp] (le) {LSTM encoder};
\node[b, below=of vf] (ld) {LSTM decoder};
\node[r, below=0.5cm of $(le)!0.5!(ld)$] (en) {static enrichment (GRN)};
\node[r, below=of en] (at) {interpretable multi-head attention};
\node[b, below=of at] (o) {GRN, then quantiles $\hat y(0.1), \hat y(0.5), \hat y(0.9)$};
\draw[->] (s) -- (se); \draw[->] (p) -- (vp); \draw[->] (f) -- (vf);
\draw[->] (vp) -- (le); \draw[->] (vf) -- (ld); \draw[->] (le) -- (ld);
\draw[->] (le) -- (en); \draw[->] (ld) -- (en); \draw[->] (en) -- (at); \draw[->] (at) -- (o);
\draw[->, IDAred] ([xshift=-0.4cm]se.south) |- (en); \draw[->, IDAred] (se.east) -- (vp.west);
\draw[->, IDAred] (se.south) -- ++(0,-0.13) -| ([xshift=-0.5cm]vf.south);
\end{tikzpicture}
\end{center}
'''
F('The TFT architecture', TFTFIG + L(
    ('Figure 2 of \\refLim, simplified',
     ['red: the components that use the static context or select inputs',
      'not drawn: the static states that start the LSTM, the gated skip connections'])), 'footnotesize')

F('Gating: GLU and the gated residual network', L(
    ('Gated linear unit (GLU), \\refDauphin',
     [Eq('\\mathrm{GLU}_\\omega(\\boldsymbol\\gamma) = \\sigma\\left(W_{4,\\omega} \\boldsymbol\\gamma + \\mathbf{b}_{4,\\omega}\\right) \\odot \\left(W_{5,\\omega} \\boldsymbol\\gamma + \\mathbf{b}_{5,\\omega}\\right)'),
      '$\\sigma$: logistic function, $\\odot$: element-wise product, $\\omega$: index of the block']),
    ('Gated residual network (GRN)',
     [Eq('\\boldsymbol\\eta_2 = \\mathrm{ELU}\\left(W_{2,\\omega} \\mathbf{a} + W_{3,\\omega} \\mathbf{c} + \\mathbf{b}_{2,\\omega}\\right), \\qquad \\boldsymbol\\eta_1 = W_{1,\\omega} \\boldsymbol\\eta_2 + \\mathbf{b}_{1,\\omega}'),
      Eq('\\mathrm{GRN}_\\omega(\\mathbf{a}, \\mathbf{c}) = \\mathrm{LN}\\left(\\mathbf{a} + \\mathrm{GLU}_\\omega(\\boldsymbol\\eta_1)\\right)'),
      '$\\mathbf{a}$: input, $\\mathbf{c}$: optional context vector, equations (2) to (4) of \\refLim',
      'a gate near zero turns the block into the identity: unused depth is skipped'])), 'small')

F('Variable selection networks', L(
    ('Each input $j$ is embedded into $d$ dimensions',
     ['$\\boldsymbol\\xi^{(j)}_t$: a linear map for a real input, an embedding for a category']),
    ('Selection weights, \\refLim',
     [Eq('\\mathbf{v}_{\\chi_t} = \\mathrm{softmax}\\left(\\mathrm{GRN}_{v_\\chi}\\left(\\Xi_t, \\mathbf{c}_s\\right)\\right), \\qquad \\tilde{\\boldsymbol\\xi}_t = \\sum_{j=1}^{m_\\chi} v^{(j)}_{\\chi_t}\\, \\mathrm{GRN}_{\\xi(j)}\\left(\\boldsymbol\\xi^{(j)}_t\\right)'),
      '$\\Xi_t$: all $m_\\chi$ embedded inputs at time $t$ in one vector',
      '$\\mathbf{c}_s$: context from the static covariates, equations (6) to (8)']),
    ('Reading',
     ['$v^{(j)}_{\\chi_t}$: a weight per input and time step, summing to one',
      'their mean over a test set measures the importance of each input'])), 'small')

F('Static context, LSTM and enrichment', L(
    ('Four static context vectors from GRNs',
     ['$\\mathbf{c}_s$: variable selection, $\\mathbf{c}_e$: enrichment',
      '$\\mathbf{c}_c$, $\\mathbf{c}_h$: initial cell and hidden state of the LSTM']),
    ('Local processing by an LSTM encoder and decoder',
     [Eq('\\tilde{\\boldsymbol\\phi}(t, n) = \\mathrm{LN}\\left(\\tilde{\\boldsymbol\\xi}_{t+n} + \\mathrm{GLU}_{\\tilde\\phi}\\left(\\boldsymbol\\phi(t, n)\\right)\\right), \\qquad n \\in [-k, \\tau_{\\max}]'),
      '$\\boldsymbol\\phi(t, n)$: LSTM output at position $n$ from the origin $t$',
      'the LSTM replaces the positional encoding']),
    ('Static enrichment',
     [Eq('\\boldsymbol\\theta(t, n) = \\mathrm{GRN}_\\theta\\left(\\tilde{\\boldsymbol\\phi}(t, n), \\mathbf{c}_e\\right)')])), 'small')

F('Interpretable multi-head attention', L(
    ('Heads share the values, \\refLim',
     [Eq('\\tilde H = \\frac{1}{m_H} \\sum_{h=1}^{m_H} \\mathrm{softmax}\\left(\\frac{Q W^{(h)}_Q \\left(K W^{(h)}_K\\right)^\\top}{\\sqrt{d_{\\mathrm{attn}}}}\\right) V W_V'),
      Eq('\\mathrm{InterpretableMultiHead}(Q, K, V) = \\tilde H\\, W_H'),
      '$W_V$: one value projection for all heads, $W_H$: output weights',
      'equations (13) to (16) of the paper']),
    ('Why one value projection',
     ['the mean of the head weights is one attention pattern over time',
      'it can be read as the importance of each past position']),
    ('Decoder mask',
     ['each position attends only to itself and earlier positions'])), 'small')

F('Quantile outputs and the training loss', L(
    ('One linear output per quantile',
     [Eq('\\hat y(q, t, \\tau) = W_q\\, \\tilde{\\boldsymbol\\psi}(t, \\tau) + b_q, \\qquad q \\in \\{0.1, 0.5, 0.9\\}'),
      '$\\tilde{\\boldsymbol\\psi}(t, \\tau)$: output of the last gated block at lead time $\\tau$']),
    ('Quantile loss, equations (24) and (25)',
     [Eq('\\mathcal{L}(\\Omega, W) = \\sum_{y_t \\in \\Omega} \\sum_{q} \\sum_{\\tau=1}^{\\tau_{\\max}} \\frac{\\mathrm{QL}\\left(y_t, \\hat y(q, t - \\tau, \\tau), q\\right)}{M\\, \\tau_{\\max}}'),
      Eq('\\mathrm{QL}(y, \\hat y, q) = q\\, (y - \\hat y)_+ + (1 - q)\\, (\\hat y - y)_+'),
      '$\\Omega$: training windows, $M$: their number, $(u)_+ = \\max(u, 0)$']),
    ('The pinball loss of Chapter 4',
     ['summed over three quantiles'])), 'small')

F('The q-Risk measure', L(
    ('Equation (26) of \\refLim',
     [Eq('q\\text{-Risk} = \\frac{2 \\sum_{y_t \\in \\tilde\\Omega} \\sum_{\\tau=1}^{\\tau_{\\max}} \\mathrm{QL}\\left(y_t, \\hat y(q, t - \\tau, \\tau), q\\right)}{\\sum_{y_t \\in \\tilde\\Omega} \\sum_{\\tau=1}^{\\tau_{\\max}} |y_t|}'),
      '$\\tilde\\Omega$: test windows', 'scale-free: customers of all sizes count']),
    ('Special cases',
     ['$q = 0.5$: the sum of absolute errors over the sum of $|y|$',
      'equal to the normalised deviation (ND) of DeepAR in Chapter 6']),
    ('Same measure as the $\\rho$-risk of \\refSalinas',
     ['the TFT and DeepAR tables can be compared directly'])), 'small')

F('Worked example: the quantile loss', L(
    ('One hour with observed price $y = 50$ EUR/MWh',
     ['forecasts $\\hat y(0.1) = 42$, $\\hat y(0.5) = 47$, $\\hat y(0.9) = 58$']),
    ('The three terms',
     [Eq('\\mathrm{QL}(50, 42, 0.1) = 0.1 \\cdot 8 = @{w.ql.0.1}, \\quad \\mathrm{QL}(50, 47, 0.5) = 0.5 \\cdot 3 = @{w.ql.0.5}'),
      Eq('\\mathrm{QL}(50, 58, 0.9) = (1 - 0.9) \\cdot 8 = @{w.ql.0.9}, \\qquad \\text{sum} = @{w.ql.sum}')]),
    ('Reading',
     ['the 0.9 quantile is penalised lightly when it lies above $y$',
      'and nine times more per unit when it lies below $y$'])), 'small')

F('The published TFT specification', L(
    ('Electricity, Table 1 of \\refLim',
     ['look-back $k = 168$ hours, horizon $\\tau_{\\max} = 24$',
      'state size 160, 4 heads, dropout 0.1', 'batch 64, learning rate 0.001, maximum gradient norm 0.01']),
    ('Training, Appendix A and the authors\' code',
     ['Adam, at most 100 epochs, early stopping after 5 epochs',
      '450\\,000 training and 50\\,000 validation windows drawn at random',
      'known inputs: hour, day of week, a time index',
      'static input: the identity of the customer']),
    ('Published result, Table 2',
     ['TFT: P50 q-Risk @{pub.tft_P50}, P90 @{pub.tft_P90}',
      'DeepAR: P50 @{pub.deepar_P50}, P90 @{pub.deepar_P90}'])),
  'small')

recap('the TFT', [
    ('Three types of inputs',
     ['static, past-observed, known future']),
    ('Gates and selection decide the inputs',
     ['GLU and GRN, selection weights per input']),
    ('LSTM for local patterns, attention for long ones',
     ['one value projection: readable attention weights']),
    ('Quantile outputs trained with the pinball loss', [])])

# =============================================================================
# 4. CASE: TFT ON ELECTRICITY
# =============================================================================
D.section('Case study: TFT on the electricity data')

F('Replication: TFT on the electricity data', L(
    ('Data, Appendix A of \\refLim',
     ['@{tl.ids} customers with consumption in 2014, hourly kW',
      'validation from @{tl.valid_first}, test @{tl.test_first} to @{tl.test_last}',
      'training on the earlier hours of 2014']),
    ('Our implementation',
     ['the model of the previous section in PyTorch, settings of Table 1',
      'Keras defaults kept: Glorot initialisation, gradient clipping per tensor']),
    ('Laptop budget',
     ['at most 8 epochs instead of 100, stopped early after @{tl.ep}',
      'weights of epoch @{tl.best}: later epochs did not lower the validation loss',
      '@{tl.ntr} training and @{tl.nva} validation windows, @{tl.hrs} hours of training']),
    ('Test windows',
     ['@{tl.nw} windows: every hourly origin of the test week'])), 'small')

chart('TFT on the electricity data: q-Risk', 'aits_ch8_tft_elec', 'AITS_ch8_tft', [
    ('Test week, all hourly origins',
     ['@{tl.test_first} to @{tl.test_last}',
      'reported: Table 2 of \\refLim, for the TFT and for DeepAR'])],
    h='0.5\\textheight')

interp('the electricity replication', [
    ('P50 q-Risk @{tl.p50} against @{pub.tft_P50} published',
     ['P90 q-Risk @{tl.p90} against @{pub.tft_P90}']),
    ('Coverage of the 0.1 to 0.9 interval: @{tl.cov}\\%',
     ['nominal 80\\%']),
    ('Where a gap can come from',
     ['@{tl.ep} epochs instead of up to 100, one seed',
      'the authors select hyperparameters by a random search on validation']),
    ('One test week',
     ['a single period', 'the published number has no interval either'])])

F('TFT against the models of Chapter 6', table(
    'lrr', '\\textbf{Model} & \\textbf{P50 q-Risk} & \\textbf{P90 q-Risk}',
    ['TFT (this chapter) & @{tl.d.tft.p50} & @{tl.d.tft.p90}',
     'DeepAR (Chapter 6) & @{tl.d.dar.p50} & @{tl.d.dar.p90}',
     'LightGBM, median (Chapter 6) & @{tl.d.lgb.p50} & --',
     'Seasonal naive, one week & @{tl.d.sn.p50} & --'], size='scriptsize') + L(
    ('Same 7 daily origins at 00:00 as in Chapter 6',
     ['@{tl.ids} customers, 24 hours each, q-Risk on kW']),
    ('Reading',
     ['the TFT is below DeepAR on both quantiles',
      'LightGBM has the lowest P50: @{tl.d.lgb.p50}, a point forecast only'])), 'small')

F('Variable importance on the electricity data', table(
    'lrrrr', '& \\textbf{Hour} & \\textbf{Day of week} & \\textbf{Time index} & \\textbf{Power usage}',
    ['Past inputs, this chapter & @{ti.ep.hour} & @{ti.ep.dow} & @{ti.ep.time} & @{ti.ep.y}',
     'Past inputs, Table B.4 (median) & 0.462 & 0.099 & 0.077 & 0.359',
     'Future inputs, this chapter & @{ti.ef.hour} & @{ti.ef.dow} & @{ti.ef.time} & --',
     'Future inputs, Table B.4 (median) & 0.738 & 0.124 & 0.137 & --'], size='scriptsize') + L(
    ('Our numbers are means over the test windows',
     ['Table B.4 of \\refLim reports medians of the same weights']),
    ('Attention by lag',
     ['24 hours: @{ti.el24}\\%, 168 hours: @{ti.el168}\\%, mean over lags: @{ti.elmean}\\%',
      'the largest weights at lags @{ti.eltop} hours'])), 'small')

# =============================================================================
# 5. CASE: TFT ON DAY-AHEAD PRICES
# =============================================================================
D.section('Case study: TFT with covariates on day-ahead prices')

chart('Day-ahead prices of France and Belgium', 'aits_ch8_epf_data', 'AITS_ch8_tft', [
    ('Hourly prices in EUR/MWh',
     ['open benchmark of \\refLago', 'with the French day-ahead forecasts of generation and load'])],
    h='0.5\\textheight')

interp('the price data', [
    ('Two coupled markets',
     ['correlation of the hourly prices: @{ep.cfb}']),
    ('Spikes in both directions',
     ['highest hour: @{ep.max.FR} (France), @{ep.max.BE} (Belgium)',
      'lowest hour: @{ep.min.FR} in both markets']),
    ('Covariates known on the day before',
     ['French load forecast: correlation @{ep.ce} with the French price',
      'French generation forecast: @{ep.cc}'])])

pframe('Difficulty of forecasting Belgian prices', [
    ('Nuclear plants: about half of Belgian output',
     ['several reactors were offline for long periods in 2014 to 2016',
      'scarcity raised Belgian prices above French ones at times']),
    ('In the benchmark',
     ['covariates are French only, also for the Belgian market',
      'Belgian spikes are not announced by the inputs'])],
    'doel', 'Doel nuclear power station, Belgium', h='0.42\\textheight')

F('Design of the price experiment', L(
    ('Benchmark of \\refLago',
     ['test years 2015 and 2016, forecasts of the 24 prices of each day',
      'LEAR: lasso-estimated autoregression, recalibrated every day',
      'LEAR averages four calibration windows, as in Section 5.1 of the paper']),
    ('TFT inputs',
     ['past: the price of the market, 168 hours before midnight',
      'known future: French generation and load forecasts, hour, weekday, holidays',
      'static: the market, one model for France and Belgium']),
    ('Training',
     ['settings of the electricity TFT, no search for prices',
      'one fit per test year, validation on the last 91 days before it',
      'at most 20 epochs: fit 2015 stopped after @{te.2015.ep}, fit 2016 after @{te.2016.ep}',
      '@{te.npar} weights per fit'])), 'small')

chart('TFT, LEAR and the naive forecast by year', 'aits_ch8_tft_epf_scores', 'AITS_ch8_tft', [
    ('Mean absolute error (MAE)',
     ['over the 24 hours of @{te.n} test days',
      'Naive: the same hour one day before, one week before on Monday, Saturday, Sunday'])],
    h='0.5\\textheight')

F('Accuracy and tests on the prices', table(
    'lrrrrr', '& \\textbf{TFT} & \\textbf{LEAR} & \\textbf{Naive} & \\textbf{DM vs LEAR} & \\textbf{DM vs Naive}',
    ['France, MAE & @{te.FR.tft} & @{te.FR.lear} & @{te.FR.sn} & $t = $ @{te.dm.FR.lear.t} & $t = $ @{te.dm.FR.sn.t}',
     'France, $p$-value & & & & @{te.dm.FR.lear.p} & @{te.dm.FR.sn.p}',
     'Belgium, MAE & @{te.BE.tft} & @{te.BE.lear} & @{te.BE.sn} & $t = $ @{te.dm.BE.lear.t} & $t = $ @{te.dm.BE.sn.t}',
     'Belgium, $p$-value & & & & @{te.dm.BE.lear.p} & @{te.dm.BE.sn.p}'], size='scriptsize') + L(
    ('DM test of \\refLago',
     ['loss of a day: the sum of the 24 absolute errors',
      'negative $t$: the TFT has the smaller loss']),
    ('Loss difference per hour, TFT minus LEAR',
     ['France @{te.dm.FR.lear.d}, Belgium @{te.dm.BE.lear.d} EUR/MWh'])), 'small')

interp('the price comparison', [
    ('By year',
     ['France 2016: TFT @{te.FR.tft.2016}, LEAR @{te.FR.lear.2016}',
      'Belgium 2016: TFT @{te.BE.tft.2016}, LEAR @{te.BE.lear.2016}']),
    ('Two designs, two recalibration schemes',
     ['LEAR is re-estimated every day on the latest data',
      'the TFT is fitted once per year, with no update within the year']),
    ('Reading',
     ['a global network with covariates is one candidate among many',
      'the published benchmark is the reference to beat'])])

chart('Quantile forecasts for one week of Belgian prices', 'aits_ch8_tft_fan', 'AITS_ch8_tft', [
    ('@{te.wk.first} to @{te.wk.last}',
     ['TFT quantiles 0.1, 0.5, 0.9 and the LEAR point forecast'])],
    h='0.5\\textheight')

interp('the quantile forecasts', [
    ('Coverage of the 80\\% interval over both years',
     ['France @{te.FR.cov}\\%, Belgium @{te.BE.cov}\\%',
      'mean width: France @{te.FR.wid}, Belgium @{te.BE.wid} EUR/MWh']),
    ('Calibration of each quantile, Belgium',
     ['share of prices below the 0.1, 0.5, 0.9 quantiles: @{te.BE.below0.1}, @{te.BE.below0.5}, @{te.BE.below0.9}\\%']),
    ('The week shown',
     ['coverage @{te.wk.cov}\\%, MAE of the median @{te.wk.tft}, LEAR @{te.wk.lear}']),
    ('q-Risk of the TFT', ['P50: France @{te.FR.q50}, Belgium @{te.BE.q50}'])])

F('Variable selection of the TFT on the prices', table(
    'lrr', '\\textbf{Input} & \\textbf{Past (\\%)} & \\textbf{Future (\\%)}',
    ['Price of the market & @{ti.p.price} & --',
     'French load forecast & @{ti.p.e} & @{ti.f.e}',
     'French generation forecast & @{ti.p.c} & @{ti.f.c}',
     'Hour of day & @{ti.p.hour} & @{ti.f.hour}',
     'Day of week & @{ti.p.dow} & @{ti.f.dow}',
     'Public holiday & @{ti.p.hol} & @{ti.f.hol}'], size='scriptsize') + L(
    ('Mean selection weights',
     ['over the test days of both fits']),
    ('Attention by lag',
     ['24 hours: @{ti.lag24}\\%, 168 hours: @{ti.lag168}\\%, mean @{ti.lagmean}\\%',
      'largest at lags @{ti.top} hours'])), 'small')

chart('Inputs and lags used by the TFT', 'aits_ch8_tft_interp', 'AITS_ch8_tft', [
    ('Selection weights and attention by lag',
     ['left: mean selection weights on the prices',
      'right: mean attention of the 24 decoder steps by the lag to the key, both data sets'])],
    h='0.5\\textheight')

interp('the TFT weights', [
    ('Weights rank inputs inside one model',
     ['they are not causal effects and not tests of significance']),
    ('They depend on the fit',
     ['correlated inputs (load and generation forecasts) can share weight',
      'two fits on different years can rank inputs differently']),
    ('Attention weights show where the model looks',
     ['a peak at 24 or 168 hours matches the daily and weekly cycles']),
    ('Use', ['a check of plausibility, not a proof of mechanism'])])

qa([('A colleague reads the selection weights',
     ['``the French generation forecast gets more weight than the load forecast,',
      'so generation drives Belgian prices more than the load\'\'',
      'is the conclusion justified?'])],
   [('No',
     ['the weights describe what one network uses for its fit',
      'the two forecasts are correlated: weight can move between them',
      'a causal claim needs a design: Chapter 14']),
    ('What can be said',
     ['removing an input and re-fitting tests its value for forecasting'])])

recap('TFT on electricity and prices', [
    ('Replicated on the electricity data',
     ['q-Risk compared with Table 2 and with DeepAR of Chapter 6']),
    ('Covariates and quantiles on day-ahead prices',
     ['compared with LEAR on the open benchmark, with DM tests']),
    ('Selection weights describe one fitted model', [])])

# =============================================================================
# 6. PatchTST
# =============================================================================
D.section('PatchTST: patches and channel independence')

F('Patching a univariate series', L(
    ('Segments of $P$ steps, stride $S$',
     [Eq('\\mathbf{x}^{(i)}_p \\in \\mathbb{R}^{P \\times N}, \\qquad N = \\left\\lfloor \\frac{L - P}{S} \\right\\rfloor + 2'),
      '$\\mathbf{x}^{(i)} \\in \\mathbb{R}^{L}$: window of channel $i$',
      'the last value is repeated $S$ times before patching: the $+2$',
      'Section 3.1 of \\refNie']),
    ('Patches are the tokens',
     [Eq('\\mathbf{x}^{(i)}_d = W_p\\, \\mathbf{x}^{(i)}_p + W_{\\text{pos}}, \\qquad W_p \\in \\mathbb{R}^{D \\times P}, \\; W_{\\text{pos}} \\in \\mathbb{R}^{D \\times N}'),
      '$D$: model width, $W_{\\text{pos}}$: learned positions']),
    ('Two gains',
     ['local meaning: a token holds a short pattern, not one noisy value',
      'cost: $N^2$ instead of $L^2$, so a longer look-back fits in memory'])), 'small')

F('Channel independence', L(
    ('Each channel is a separate univariate sample',
     ['the $M$ channels share all weights of the Transformer',
      'no mixing of channels inside the model']),
    ('Prediction head',
     [Eq('\\hat{\\mathbf{x}}^{(i)} = W_h\\, \\mathrm{Flatten}\\left(\\mathbf{z}^{(i)}\\right) + \\mathbf{b}_h, \\qquad W_h \\in \\mathbb{R}^{H \\times D N}'),
      '$\\mathbf{z}^{(i)} \\in \\mathbb{R}^{D \\times N}$: encoder output of channel $i$']),
    ('Loss',
     [Eq('\\mathcal{L} = \\frac{1}{M} \\sum_{i=1}^{M} \\left\\| \\mathbf{x}^{(i)}_{L+1:L+H} - \\hat{\\mathbf{x}}^{(i)} \\right\\|_2^2')]),
    ('Why it helps',
     ['more training samples, less over-fitting to channel correlations',
      'each channel attends with its own pattern'])), 'small')

F('Instance normalisation and the encoder', L(
    ('RevIN, \\refKim',
     [Eq('\\tilde{\\mathbf{x}}^{(i)} = \\frac{\\mathbf{x}^{(i)} - \\mu^{(i)}}{\\sigma^{(i)}}, \\qquad \\hat{\\mathbf{x}}^{(i)} \\leftarrow \\sigma^{(i)} \\hat{\\mathbf{x}}^{(i)} + \\mu^{(i)}'),
      '$\\mu^{(i)}$, $\\sigma^{(i)}$: mean and standard deviation of the window of channel $i$',
      'removes the shift in level between training and test periods']),
    ('Encoder of PatchTST',
     ['vanilla Transformer layers with BN instead of LN',
      'residual attention: the scores of layer $\\ell$ are added to those of layer $\\ell + 1$',
      'no decoder: the linear head maps the patch states to the horizon'])), 'small')

F('Replication: PatchTST, the published settings', L(
    ('PatchTST/42, \\refNie',
     ['Section 4.1 and Appendix A.1.4 of the paper', 'look-back $L = 336$, patch length $P = 16$, stride $S = 8$: $N = 42$',
      '3 encoder layers, MSE loss', 'Adam, learning rate $10^{-4}$, batch 128']),
    ('ETTm2: $D = 128$, 16 heads, $d_{ff} = 256$, dropout 0.2',
     ['one-cycle learning rate, 40\\% warm-up (official script)',
      'laptop budget: 20 epochs instead of 100, the same schedule shape']),
    ('ETTh1: $D = 16$, 4 heads, $d_{ff} = 128$',
     ['dropout 0.3 as in the official script', 'the appendix of the paper gives 0.2',
      '100 epochs, the rate kept for 3 epochs, then decayed by 0.9 per epoch']),
    ('Selection',
     ['the epoch with the lowest validation MSE'])), 'small')

pframe('The group behind PatchTST', [
    ('IBM Research and Princeton University',
     ['\\refNie: Yuqi Nie, Nam H. Nguyen, Phanwadee Sinthong, Jayant Kalagnanam',
      'published at ICLR 2023']),
    ('The title: ``a time series is worth 64 words\'\'',
     ['an echo of the image patches of \\refDosovitskiy',
      'PatchTST/64: $L = 512$ gives 64 patches'])],
    'ibm', 'IBM Thomas J. Watson Research Center', h='0.42\\textheight')

chart('PatchTST on ETTh1 and ETTm2: replicated and published', 'aits_ch8_patch_scores', 'AITS_ch8_patchtst', [
    ('Test MSE on standardised data',
     ['rolling windows over the test split', 'dashed: PatchTST/42 in Table 3 of \\refNie'])],
    h='0.5\\textheight')

F('PatchTST: table of scores', table(
    'lrrrrrrrr', '& \\multicolumn{4}{c}{\\textbf{ETTh1}} & \\multicolumn{4}{c}{\\textbf{ETTm2}} \\\\ $H$ & \\textbf{MSE} & \\textbf{Table 3} & \\textbf{MAE} & \\textbf{Table 3} & \\textbf{MSE} & \\textbf{Table 3} & \\textbf{MAE} & \\textbf{Table 3}',
    [f'{h} & @{{pt.ETTh1.{h}.mse}} & @{{pub.patchtst_ETTh1.{h}.mse}} & @{{pt.ETTh1.{h}.mae}} & @{{pub.patchtst_ETTh1.{h}.mae}} & '
     f'@{{pt.ETTm2.{h}.mse}} & @{{pub.patchtst_ETTm2.{h}.mse}} & @{{pt.ETTm2.{h}.mae}} & @{{pub.patchtst_ETTm2.{h}.mae}}' for h in H4],
    size='scriptsize') + L(
    ('Mean relative gap in MSE',
     ['replicated against published', 'ETTh1 @{pt.ETTh1.gap}\\%, ETTm2 @{pt.ETTm2.gap}\\%']),
    ('Weights and training time',
     ['ETTh1 at 96: @{pt.ETTh1.96.npar} weights, @{pt.ETTh1.96.min} minutes',
      'ETTm2 at 96: @{pt.ETTm2.96.npar} weights, @{pt.ETTm2.96.min} minutes'])), 'small')

interp('the PatchTST replication', [
    ('The published numbers are reproduced closely',
     ['ETTh1 at $H = 96$: @{pt.ETTh1.96.mse} against @{pub.patchtst_ETTh1.96.mse}',
      'ETTm2 at $H = 720$: @{pt.ETTm2.720.mse} against @{pub.patchtst_ETTm2.720.mse}']),
    ('Differences of protocol',
     ['all test windows scored, the official loader drops the last incomplete batch',
      'one seed', 'the paper reports one run as well']),
    ('Error by channel, ETTh1 at 96',
     ['OT @{pt.c.OT}, HUFL @{pt.c.HUFL}, LULL @{pt.c.LULL}'])])

chart('A PatchTST forecast of the oil temperature', 'aits_ch8_patch_example', 'AITS_ch8_patchtst', [
    ('ETTm2, 336 quarter-hours (3.5 days)',
     ['forecast origin @{pt.ex.start}', 'PatchTST and iTransformer, each trained for $H = 336$'])],
    h='0.5\\textheight')

interp('the example forecast', [
    ('The daily cycle is carried forward',
     ['MAE of PatchTST on this window: @{pt.ex.mae} degrees']),
    ('Errors grow with the lead time',
     ['$H = 720$: MSE @{pt.h720.first} over the first 96 steps, @{pt.h720.last} over the last 96']),
    ('One window shows the shape, not the accuracy',
     ['the tables score all test windows'])])

chart('Longer look-back windows', 'aits_ch8_lookback', 'AITS_ch8_patchtst', [
    ('ETTh1, $H = 96$, test MSE against the look-back $L$',
     ['the design of Figure 2 of \\refNie, on ETTh1'])],
    h='0.5\\textheight')

interp('the look-back study', [
    ('PatchTST: lower error with a longer window',
     ['$L = 96$: @{lb.patchtst.96}, $L = 336$: @{lb.patchtst.336}, $L = 720$: @{lb.patchtst.720}']),
    ('iTransformer: no gain beyond $L = 96$',
     ['$L = 96$: @{lb.itrans.96}, $L = 336$: @{lb.itrans.336}, $L = 720$: @{lb.itrans.720}']),
    ('Claim of \\refNie and \\refZeng',
     ['point-token Transformers do not gain from a longer window',
      'patches were designed so that a longer window helps']),
    ('One data set, one seed per point', ['differences of 0.01 are within noise'])])

F('Ablation of patching and channel independence', table(
    'lrrrrr', '\\textbf{Variant on ETTh1, $H = 96$} & \\textbf{MSE} & \\textbf{Table 10} & \\textbf{MAE} & \\textbf{Table 10} & \\textbf{minutes}',
    ['patches, channel-independent (PatchTST) & @{ab.pci.mse} & @{ab.pci.pmse} & @{ab.pci.mae} & @{ab.pci.pmae} & @{ab.pci.min}',
     'time steps, channel-independent & @{ab.nopatch.mse} & @{ab.nopatch.pmse} & @{ab.nopatch.mae} & @{ab.nopatch.pmae} & @{ab.nopatch.min}',
     'patches, channels mixed & @{ab.mix.mse} & @{ab.mix.pmse} & @{ab.mix.mae} & @{ab.mix.pmae} & @{ab.mix.min}',
     'time steps, channels mixed & @{ab.none.mse} & @{ab.none.pmse} & @{ab.none.mae} & @{ab.none.pmae} & @{ab.none.min}'],
    size='scriptsize') + L(
    ('Published: \\refNie, Table 10',
     ['the full version of Table 7, in the appendix of the paper']),
    ('Channels mixed',
     ['one token holds the patch or time step of all 7 channels']),
    ('Same settings otherwise', ['$L = 336$, the ETTh1 settings of the replication'])), 'small')

interp('the ablation', [
    ('Channel independence carries the gain',
     ['with patches: @{ab.pci.mse} independent, @{ab.mix.mse} mixed',
      'with time steps: @{ab.nopatch.mse} independent, @{ab.none.mse} mixed']),
    ('Patches do not lower the error here',
     ['time steps @{ab.nopatch.mse} against patches @{ab.pci.mse}',
      'Table 10 shows the same order on ETTh1 at 96']),
    ('Patches cut the training time',
     ['@{ab.pci.min} minutes with patches, @{ab.nopatch.min} with time steps']),
    ('One data set, one horizon, one seed', ['a pattern, not a proof'])])

qa([('PatchTST uses no channel interactions',
     ['yet the ETT channels are loads that heat the oil',
      'why can a channel-independent model still forecast OT well?'])],
   [('The history of OT already reflects the loads',
     ['the effect of the loads enters OT with a delay', 'the window of OT carries it']),
    ('Mixing has a cost',
     ['more parameters per token and spurious correlations in short training sets']),
    ('When mixing should help',
     ['known future covariates, as in the TFT price model'])])

recap('PatchTST', [
    ('Patches: local tokens and a lower cost', []),
    ('Channel independence',
     ['shared weights, univariate inputs']),
    ('RevIN, BN and a flatten head', []),
    ('Replicated against Table 3 on ETTh1 and ETTm2', [])])

# =============================================================================
# 7. iTRANSFORMER
# =============================================================================
D.section('iTransformer: attention across variates')

F('Inverting the tokens', L(
    ('One token per variate, \\refLiu',
     [Eq('\\mathbf{h}^0_n = \\mathrm{Embedding}\\left(\\mathbf{X}_{:,n}\\right), \\qquad \\mathbf{H}^{\\ell+1} = \\mathrm{TrmBlock}\\left(\\mathbf{H}^{\\ell}\\right), \\qquad \\hat{\\mathbf{Y}}_{:,n} = \\mathrm{Projection}\\left(\\mathbf{h}^{\\ell_{\\max}}_n\\right)'),
      '$\\mathbf{X}_{:,n} \\in \\mathbb{R}^{L}$: the whole window of variate $n$, Embedding: $\\mathbb{R}^{L} \\to \\mathbb{R}^{D}$',
      'Projection: a linear map $\\mathbb{R}^{D} \\to \\mathbb{R}^{H}$, equations (1) and (2)']),
    ('What each part does',
     ['attention: relations between variates, the map is $N \\times N$',
      'feed-forward network: the temporal pattern of each variate',
      'LN over the features of each variate token']),
    ('Calendar stamps as extra tokens',
     ['hour, weekday, day of month, day of year: 4 more tokens on ETTh1'])), 'small')

F('Replication: iTransformer, the published settings', L(
    ('Settings of \\refLiu',
     ['Section 4 and the official scripts', 'look-back $L = 96$ for every data set and horizon',
      '2 layers, 8 heads, dropout 0.1, Adam, learning rate $10^{-4}$, batch 32']),
    ('Widths',
     ['ETTh1: $D = d_{ff} = 256$', 'ETTm2: $D = d_{ff} = 128$']),
    ('Training',
     ['at most 10 epochs, rate halved each epoch, early stopping after 3']),
    ('Published result',
     ['Table 10 of \\refLiu: full results with $L = 96$',
      'the same table lists PatchTST at $L = 96$'])), 'small')

chart('iTransformer on ETTh1 and ETTm2: replicated and published', 'aits_ch8_itrans_scores', 'AITS_ch8_itransformer', [
    ('Test MSE on standardised data',
     ['rolling windows over the test split', 'dashed: iTransformer in Table 10 of \\refLiu'])],
    h='0.5\\textheight')

F('iTransformer: table of scores', table(
    'lrrrrrrrr', '& \\multicolumn{4}{c}{\\textbf{ETTh1}} & \\multicolumn{4}{c}{\\textbf{ETTm2}} \\\\ $H$ & \\textbf{MSE} & \\textbf{Table 10} & \\textbf{MAE} & \\textbf{Table 10} & \\textbf{MSE} & \\textbf{Table 10} & \\textbf{MAE} & \\textbf{Table 10}',
    [f'{h} & @{{it.ETTh1.{h}.mse}} & @{{pub.itrans_ETTh1.{h}.mse}} & @{{it.ETTh1.{h}.mae}} & @{{pub.itrans_ETTh1.{h}.mae}} & '
     f'@{{it.ETTm2.{h}.mse}} & @{{pub.itrans_ETTm2.{h}.mse}} & @{{it.ETTm2.{h}.mae}} & @{{pub.itrans_ETTm2.{h}.mae}}' for h in H4],
    size='scriptsize') + L(
    ('Mean relative gap in MSE',
     ['replicated against published', 'ETTh1 @{it.ETTh1.gap}\\%, ETTm2 @{it.ETTm2.gap}\\%']),
    ('Weights and training time at $H = 96$',
     ['ETTh1: @{it.ETTh1.96.npar} weights, @{it.ETTh1.96.min} minutes'])), 'small')

chart('Attention between the variates of ETTh1', 'aits_ch8_itrans_attn', 'AITS_ch8_itransformer', [
    ('Last layer, heads averaged, $H = 96$',
     ['one test window, forecast origin @{ia.start}', '7 measured channels and 4 calendar tokens'])],
    h='0.62\\textheight')

interp('the variate attention', [
    ('Row of the oil temperature (OT)',
     ['weight of OT on itself: @{ia.self}\\%',
      'next largest: the @{ia.next} token, @{ia.nextw}\\%',
      'uniform weights would give @{ia.unif}\\% per token']),
    ('Weights of OT on the load channels',
     ['HUFL @{ia.HUFL}\\%, MUFL @{ia.MUFL}\\%, LUFL @{ia.LUFL}\\%']),
    ('Calendar tokens',
     ['measured channels give @{ia.time}\\% of their attention to the 4 calendar tokens']),
    ('Reading', ['the map shows which channels the model combines, not why'])])

recap('iTransformer', [
    ('Tokens are variates; attention mixes channels',
     ['the FFN models time within each variate']),
    ('Short look-back $L = 96$ by default', []),
    ('Replicated against Table 10 on ETTh1 and ETTm2', [])])

# =============================================================================
# 8. CASE: THE ETT BENCHMARK
# =============================================================================
D.section('Case study: the Transformers on the ETT benchmark')

chart('All models on the ETT benchmark', 'aits_ch8_ett_all', 'AITS_ch8_benchmark', [
    ('Test MSE, this chapter and Chapter 7',
     ['same splits and test windows', 'N-BEATS (Neural Basis Expansion Analysis) and N-HiTS on ETTm2 from Chapter 7'])],
    h='0.5\\textheight')

F('Table of the ETT benchmark', table(
    'llrrrr', '& $H$ & \\textbf{PatchTST} & \\textbf{iTransformer} & \\textbf{Autoformer} & \\textbf{N-HiTS (Ch.\\ 7)}',
    [f'{d} & {h} & @{{pt.{d}.{h}.mse}} & @{{it.{d}.{h}.mse}} & ' +
     (f'@{{af.{d}.{h}.mse}} & @{{c7.nhits_{d}.{h}}}' if d == 'ETTm2' else '-- & --')
     for d in DS for h in H4], size='scriptsize') + L(
    ('Test MSE on standardised data',
     ['Autoformer and N-HiTS were run on ETTm2 only'])), 'small')

F('Comparison of PatchTST and iTransformer', table(
    'llrrrr', '& $H$ & \\textbf{PatchTST} & \\textbf{iTransformer} & \\textbf{HLN $t$} & \\textbf{$p$-value}',
    [f'{d} & {h} & @{{pt.{d}.{h}.mse}} & @{{it.{d}.{h}.mse}} & @{{dm.{d}_{h}.t}} & @{{dm.{d}_{h}.p}}'
     for d in DS for h in H4], size='scriptsize') + L(
    ('DM test on the window MSE',
     ['loss: squared error of a test window, mean over $H$ steps and 7 channels', 'HAC variance with $H - 1$ lags: consecutive windows overlap',
      'negative $t$: PatchTST has the smaller loss']),
    ('Different look-back windows',
     ['PatchTST $L = 336$, iTransformer $L = 96$, each as published'])), 'small')

interp('the benchmark', [
    ('On these two data sets',
     ['PatchTST lower in @{dm.n_pt_lower} of @{dm.n_cells} cells, significant at 5\\% in @{dm.n_sig}',
      'with $L = 96$ for both on ETTh1 at 96: @{lb.patchtst.96} against @{lb.itrans.96}']),
    ('Against Chapter 7',
     ['ETTm2 at 96: PatchTST @{pt.ETTm2.96.mse}, N-HiTS @{c7.nhits_ETTm2.96}',
      'ETTm2 at 720: PatchTST @{pt.ETTm2.720.mse}, N-HiTS @{c7.nhits_ETTm2.720}']),
    ('Autoformer has the largest MSE on ETTm2',
     ['at @{af.n_worst} of 4 horizons, against PatchTST and iTransformer',
      'its tokens mix the 7 channels at each time step, look-back $L = 96$'])])

F('Cost of the models', table(
    'lrrrr', '\\textbf{Model, data set} & \\textbf{weights, $H = 96$} & \\textbf{minutes} & \\textbf{weights, $H = 720$} & \\textbf{minutes}',
    ['PatchTST, ETTh1 & @{co.patchtst_ETTh1_96.npar} & @{co.patchtst_ETTh1_96.min} & @{co.patchtst_ETTh1_720.npar} & @{co.patchtst_ETTh1_720.min}',
     'PatchTST, ETTm2 & @{co.patchtst_ETTm2_96.npar} & @{co.patchtst_ETTm2_96.min} & @{co.patchtst_ETTm2_720.npar} & @{co.patchtst_ETTm2_720.min}',
     'iTransformer, ETTh1 & @{co.itrans_ETTh1_96.npar} & @{co.itrans_ETTh1_96.min} & @{co.itrans_ETTh1_720.npar} & @{co.itrans_ETTh1_720.min}',
     'iTransformer, ETTm2 & @{co.itrans_ETTm2_96.npar} & @{co.itrans_ETTm2_96.min} & @{co.itrans_ETTm2_720.npar} & @{co.itrans_ETTm2_720.min}',
     'Autoformer, ETTm2 & @{co.autoformer_ETTm2_96.npar} & @{co.autoformer_ETTm2_96.min} & @{co.autoformer_ETTm2_720.npar} & @{co.autoformer_ETTm2_720.min}'],
    size='scriptsize') + L(
    ('Hardware',
     ['Apple M-series graphics processor, or CPU for Autoformer',
      'minutes include early stopping']),
    ('The flatten head of PatchTST',
     ['$H \\times D N$ weights: most of the model at $H = 720$'])), 'small')

F('Interpretation of the Transformer tables', L(
    ('\\refZeng: a linear model on the window',
     ['matched or beat the Transformers of 2021 on these benchmarks',
      'Chapter 9 replicates this comparison']),
    ('What changed after 2022',
     ['patches, channel independence and RevIN', 'longer windows that the model can use']),
    ('What stays open',
     ['one seed, one split, a few data sets per paper',
      'the gaps between recent models are often within the seed spread'])), 'small')

recap('the ETT benchmark', [
    ('Same protocol for all models, published settings', []),
    ('PatchTST and iTransformer replicate their tables', []),
    ('Dense models of Chapter 7 are close competitors', []),
    ('A ranking needs tests and several seeds', [])])

# =============================================================================
# 9. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('When do channel interactions help?',
     ['PatchTST ignores them, iTransformer models only them',
      'the TFT uses known covariates of other markets']),
    ('Candidate explanations',
     ['the strength of lagged cross-correlations',
      'the length of the training set against the number of channels',
      'whether future values of other channels are known']),
    ('What an answer requires',
     ['the same protocol, window and budget for each design',
      'several seeds and data sets, a test of each difference'])))

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``List replications of PatchTST on ETT with their look-back.\'\'',
      'every DOI and arXiv number is checked on Crossref or arXiv']),
    ('Hypothesis and code',
     ['prompt: ``Add a channel-mixing layer after the patch encoder.\'\'',
      'prompt: ``Write a check that the scaler uses training rows only.\'\'']),
    ('Robustness and critique',
     ['prompt: ``Which settings of this benchmark favour long windows?\'\'']),
    ('Report',
     ['numbers come from the code'])), 'footnotesize')

F('Checks by the researcher', L(
    ('The published specification',
     ['layers, widths, windows, dropout: the paper and the official script',
      'a difference between them is reported, as for the PatchTST dropout']),
    ('The data protocol',
     ['splits, standardisation statistics from the training part only']),
    ('The benchmark',
     ['a naive forecast and a tuned model on the same windows']),
    ('The interpretation of weights',
     ['attention and selection weights are not explanations by themselves'])))

F('Exercise: different look-back windows in one table', L(
    ('Constructed example',
     ['an assistant reports PatchTST and iTransformer on ETTh1 at $H = 96$',
      'PatchTST @{pt.ETTh1.96.mse}, iTransformer @{it.ETTh1.96.mse}']),
    ('The check',
     ['PatchTST used $L = 336$, iTransformer $L = 96$',
      'with $L = 96$ for both: PatchTST @{lb.patchtst.96}, iTransformer @{lb.itrans.96}']),
    ('Consequence',
     ['the ranking mixes the model and the window',
      'a fair table states the window of every row'])), 'small')

F('Project idea', L(
    ('Transformers for European day-ahead prices',
     ['TFT with cross-border covariates against LEAR and a DNN',
      'the open benchmark of \\refLago and recent years']),
    ('Doctoral extension',
     ['a patch Transformer with known covariates',
      'tests of calibration and of the value of each covariate by refitting']),
    ('Data',
     ['EPF benchmark, ENTSO-E transparency data (public)'])))

F('Key takeaways', L(
    ('Attention: weighted means with learned weights',
     ['cost grows with the square of the number of tokens']),
    ('Informer and Autoformer attack the cost',
     ['sparse queries, auto-correlation over lags']),
    ('TFT: covariates, gating and quantiles',
     ['replicated on electricity, tested on day-ahead prices']),
    ('PatchTST and iTransformer change the tokens',
     ['patches of one channel, or one token per channel',
      'the gain on ETT comes from channel independence, not from patches']),
    ('Replication needs the exact specification',
     ['and a statement of every departure from it'])))

_src = '\n'.join(D.FR)
USED = {k for k in cc.R if re.search(r'\\ref' + k + r'(?![A-Za-z])', _src)}
for _k, _v in list(V.items()):                                      # p-values below 0.0005
    if _v == '⁅0.000⁆' and _k.endswith('.p'):
        V.raw(_k, '$<$0.001')
for k, (p50, p90) in N['pub_tft'].items():                          # Lim et al. (2021), Table 2
    P(f'pub.{k.lower()}_P50', p50, 3)
    P(f'pub.{k.lower()}_P90', p90, 3)
if TL:
    for k, v in TL['dates'].items():
        V.raw(f'tl.{k}', date(v))
if g('autoformer'):
    _af = {h: g('autoformer', 'm', f'ETTm2_{h}') for h in H4}
    P('af.maxgap', max(abs(r['mse'] - r['pub_mse']) for r in _af.values()), 3)
    V.int('af.n_worst', sum(1 for h in H4 if _af[h]['mse'] > max(g('patch', 'm', f'ETTm2_{h}', 'mse'),
                                                                 g('itrans', 'm', f'ETTm2_{h}', 'mse'))))
if os.environ.get('AITS_DRAFT'):                                     # layout checks before all caches exist
    miss = sorted({m.group(1) for m in TOKEN.finditer(_src)} - set(V))
    print("DRAFT: missing", len(miss), miss)
    for k in miss:
        V.raw(k, '??')
    for c in ('aits_ch8_autoformer',):                                  # charts whose cache is still missing
        if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'charts', c + '.pdf')):
            D.FR = [f.replace('{' + c + '.pdf}', '{example-image}') for f in D.FR]
D.references(bib(USED), per=12)
D.write(V)
