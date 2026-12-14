r"""
build_chapter9.py -- Chapter 9 of AITS (lecture): linear and mixer models and the long-horizon benchmark debate
==============================================================================================================
Every number @{key} comes from Quantlets/Ch_09/ch9_numbers.json (generate_all_charts.py); none is typed by hand,
except the facts of the cited papers (published settings), stated on the slide with the table or section.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter9_linear_mixer_models_benchmark_debate.tex
Run:
  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_09/ch9_nets.py all      (training, cached per task)
  python3 Quantlets/Ch_09/generate_all_charts.py
  python3 latex/build_chapter9.py && python3 latex/aits_build.py compile 9
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo, TOKEN    # noqa: E402
import ch9_common as cc                                           # noqa: E402
from ch9_common import bib, load, date                            # noqa: E402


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
    'cuhk': ('ch9_cuhk.jpg', C + 'Chinese_University_of_Hong_Kong_\\%E9\\%A6\\%99\\%E6\\%B8\\%AF\\%E4\\%B8\\%AD\\%E6\\%96\\%87\\%E5\\%A4\\%A7\\%E5\\%AD\\%B8.JPG',
             'Photo: Citobun (2013); CC BY-SA 3.0; Wikimedia Commons'),
    'google': ('ch9_google.jpg', C + 'Google\\%C2\\%B4s_Gradient_Canopy,_Mountain_View,_California_04.jpg',
               'Photo: GualdimG (2025); CC BY-SA 4.0; Wikimedia Commons'),
    'mpi': ('ch9_mpi_jena.jpg', C + 'Max-Planck-Institut_f\\%C3\\%BCr_Biogeochemie_in_Jena.jpg',
            'Photo: CPhilipp (2020); CC BY-SA 4.0; Wikimedia Commons'),
    'tsinghua': ('ch8_tsinghua.jpg', C + 'West_school_gate_of_Tsinghua_University,_2011042202.jpg',
                 'Photo: Huangdan2060 (2011); CC0; Wikimedia Commons'),
    'fourier': ('ch7_fourier.jpg', C + 'Joseph_Fourier.jpg',
                'Portrait: A. F. B. Geille after J.-L. Boilly (c. 1823); public domain; Wikimedia Commons'),
    'transformer': ('ch7_transformer.jpg', C + 'Substation_Power_Transformer_1.jpg',
                    'Photo: Yoshieslunchbox (2024); CC BY-SA 4.0; Wikimedia Commons'),
}


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.58', wr='0.38', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


D = Deck(9, 'lecture', refs=cc.refs())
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


W = N['worked']
V.raw('w.x', ', '.join(f'{v:g}' for v in W['dec']['x']))
V.raw('w.t', ', '.join(f'{v:.2f}' for v in W['dec']['trend']))
V.raw('w.r', ', '.join(f'{v:.2f}' for v in W['dec']['rem']))
V.raw('w.n', ', '.join(f'{v:g}' for v in W['dec']['nlin_in']))
for k, v in W['npar'].items():
    V.int(f'w.np.{k}', v)
V.int('w.drop.N', W['drop']['N'])
for r in W['drop']['rows']:
    V.int(f'w.drop.{r["B"]}.full', r['full'])
    V.int(f'w.drop.{r["B"]}.d', r['dropped'])
    P(f'w.drop.{r["B"]}.s', r['share'], 1)
V.int('w.tn.T', W['tnet']['T'])
for f, p in W['tnet']['periods'].items():
    V.int(f'w.tn.p{f}', p)

for d in DS:
    E = g('ett_data', d)
    if E:
        V.int(f'e.{d}.n', E['n'])
        V.int(f'e.{d}.ntr', E['n_tr'])
        V.int(f'e.{d}.nva', E['n_va'])
        V.int(f'e.{d}.nte', E['n_te'])
        V.raw(f'e.{d}.first', date(E['first']))
        V.raw(f'e.{d}.last', date(E['last']))
        V.raw(f'e.{d}.endtr', date(E['end_train']))
        V.raw(f'e.{d}.endva', date(E['end_val']))
        P(f'e.{d}.mtr', E['ot_mean_tr'], 1)
        P(f'e.{d}.mva', E['ot_mean_va'], 1)
        P(f'e.{d}.mte', E['ot_mean_te'], 1)
        P(f'e.{d}.sdtr', E['ot_sd_tr'], 1)
        P(f'e.{d}.zte', E['z_mean_te'], 2)
        P(f'e.{d}.zsd', E['z_sd_te'], 2)
        for h, n in E['n_windows_te'].items():
            V.int(f'e.{d}.nw.{h}', n)

for k, dd in N['pub'].items():
    for h, (mse, mae) in dd.items():
        P(f'pub.{k}.{h}.mse', mse, 3)
        P(f'pub.{k}.{h}.mae', mae, 3)
TF = N['pub_tfb']
for i, B in enumerate(TF['batch']):
    for k in ('PatchTST', 'DLinear', 'FEDformer'):
        P(f'tfb.{k}.{B}', TF[k][i], 3)

DB = g('debate')
if DB:
    for m in ('dlinear', 'autoformer', 'repeat'):
        for h in H4:
            P(f'db.{m}.{h}', DB[m][str(h)], 3)
    for h in H4:
        P(f'db.gain.{h}', DB['gain'][str(h)], 0)

DC = g('decomp')
if DC:
    V.raw('dc.start', date(DC['start']))
    P('dc.mae', DC['mae'], 2)
    P('dc.trange', DC['trend_range'], 2)
    P('dc.rsd', DC['rem_sd'], 2)

LT = g('linear') or {}
for k, r in LT.items():
    m, d, h = k.split('_')
    for s in ('mse', 'mae', 'min', 'max', 'sd'):
        P(f'lin.{m}.{d}.{h}.{s}', r[s], 3)
    P(f'lin.{m}.{d}.{h}.d32', r['mse_drop32'], 3)
    if 'gap' in r:
        P(f'lin.{m}.{d}.{h}.gap', r['gap'], 1, sign=True)
    pint(f'lin.{m}.{d}.{h}.npar', r['npar'])
    P(f'lin.{m}.{d}.{h}.ep', r['epochs'], 1)
    P(f'lin.{m}.{d}.{h}.sec', r['secs'], 0)
if LT:
    for m in ('linear', 'nlinear', 'dlinear'):
        cells = [LT[f'{m}_{d}_{h}'] for d in DS for h in H4 if f'{m}_{d}_{h}' in LT]
        V.int(f'lin.{m}.nin', sum(1 for r in cells if r.get('in_range')))
        V.int(f'lin.{m}.ncell', len(cells))
        for d in DS:
            cd = [LT[f'{m}_{d}_{h}'] for h in H4 if f'{m}_{d}_{h}' in LT]
            P(f'lin.{m}.{d}.absgap', sum(abs(r['gap']) for r in cd) / max(len(cd), 1), 1)
    V.int('lin.nseeds', max(r['n'] for r in LT.values()))
    ins = [r for k, r in LT.items() if 'in_range' in r]
    V.int('lin.nin', sum(1 for r in ins if r['in_range']))
    V.int('lin.ncells', len(ins))
    P('lin.maxrange', max(r['max'] - r['min'] for r in LT.values()), 3)
    P('lin.dl.h1.720.range', LT['dlinear_ETTh1_720']['max'] - LT['dlinear_ETTh1_720']['min'], 3)

WT = g('weights')
if WT:
    P('wt.same', WT['same_hour'], 3)
    P('wt.mean', WT['prof_mean'], 3)
    P('wt.p24', WT['prof24'], 3)
    P('wt.tsum', WT['trend_sum'], 2)
    P('wt.rsum', WT['rem_sum'], 2)

OL = g('ols') or {}
for k, r in OL.items():
    for m, v in r.items():
        P(f'ols.{k}.{m}', v, 3)

RV = g('revin')
if RV:
    for d in DS:
        for h in H4:
            P(f'rv.gain.{d}.{h}', RV['gain'][f'{d}_{h}'], 0)

TS = g('tsmixer')
if TS:
    for k, r in TS['m'].items():
        d, h = k.split('_')
        for s in ('mse', 'mae', 'min', 'max', 'pub_mse', 'pub_mae'):
            P(f'tsm.{d}.{h}.{s}', r[s], 3)
        P(f'tsm.{d}.{h}.gap', r['gap'], 1, sign=True)
        P(f'tsm.{d}.{h}.ep', r['epochs'], 1)
        P(f'tsm.{d}.{h}.best', r['best_epoch'], 1)
        pint(f'tsm.{d}.{h}.npar', r['npar'])
        P(f'tsm.{d}.{h}.mins', r['secs'] / 60, 1)
        V.int(f'tsm.{d}.{h}.n', r['n'])
        put(f'tsm.{d}.{h}.norev', r['norev'], 3)
    for d in DS:
        P(f'tsm.{d}.gap', TS[f'avg_gap_{d}'], 1, sign=True)

FT = g('fft')
if FT:
    V.raw('fft.start', date(FT['start']))
    V.raw('fft.f', ', '.join(map(str, FT['top_f'])))
    V.raw('fft.p', ', '.join(map(str, FT['periods'])))
    V.int('fft.p1', FT['p'])
    V.int('fft.rows', FT['rows'])
    P('fft.a1', FT['amp'][0], 1)
    P('fft.a2', FT['amp'][1], 1)

TN = g('timesnet')
if TN:
    for k, r in TN['m'].items():
        d, h = k.split('_')
        for s in ('mse', 'mae', 'pub_mse', 'pub_mae', 'mse_b1', 'mse_b32'):
            P(f'tn.{d}.{h}.{s}', r[s], 3)
        P(f'tn.{d}.{h}.gap', r['gap'], 1, sign=True)
        pint(f'tn.{d}.{h}.ep', r['epochs'])
        pint(f'tn.{d}.{h}.best', r['best_epoch'])
        pint(f'tn.{d}.{h}.npar', r['npar'])
        P(f'tn.{d}.{h}.min', r['secs'] / 60, 0)
        pint(f'tn.{d}.{h}.top', r['top_period'])
        pint(f'tn.{d}.{h}.ndist', r['n_distinct_first'])
    for d in DS:
        P(f'tn.{d}.gap', TN[f'avg_gap_{d}'], 1, sign=True)
    P('tn.maxdiff', max(100 * abs(r['mse_b1'] / r['mse_b32'] - 1) for r in TN['m'].values()), 3)

LB = g('lookback')
if LB:
    for k, dd in LB.items():
        if k == 'L96':
            continue
        for Lb, v in dd.items():
            P(f'lb.{k}.{Lb}', v, 3)
    for k, r in LB['L96'].items():
        for s, v in r.items():
            P(f'l96.{k}.{s}', v, 3)
    n_flip = 0
    for d in DS:
        for h in H4:
            r = LB['L96'][f'{d}_{h}']
            tn = g('timesnet', 'm', f'{d}_{h}', 'mse')
            if tn is not None:
                n_flip += (r['mse96'] > tn) and (r['mse336'] < tn)
    V.int('l96.nflip', n_flip)

DL = g('droplast')
if DL:
    for m, r in DL['models'].items():
        P(f'dl.{m}.all', r['all'], 3)
        for B, v in r['drop'].items():
            P(f'dl.{m}.{B}', v, 3)
    V.int('dl.N', DL['models']['dlinear']['N'])
    P('dl.max32', DL['max_change32'], 1)
    V.int('dl.flips', DL['flips512'])
    V.int('dl.pairs', DL['pairs'])

WE = g('weather')
if WE:
    V.int('we.N', WE['N'])
    V.int('we.ntr', WE['n_tr'])
    V.int('we.nte', WE['n_te'])
    V.int('we.nvar', WE['n_vars'])
    V.int('we.ncodes', WE['n_codes'])
    V.int('we.intrain', WE['codes_in_train'])
    for c, n in WE['codes'].items():
        V.int('we.c.' + c.split(' ')[0].replace('.', ''), n)
    P('we.sdraw', WE['co2_sd_raw'], 1)
    P('we.sdclean', WE['co2_sd_clean'], 1)
    P('we.mraw', WE['co2_mean_raw'], 1)
    P('we.mclean', WE['co2_mean_clean'], 1)
    P('we.ratio', WE['co2_sd_raw'] / WE['co2_sd_clean'], 0)
    for h, r in WE['m'].items():
        for v in ('raw', 'clean'):
            for s, x in r[v].items():
                P(f'we.{h}.{v}.{s}', x, 3)
        P(f'we.{h}.drop', 100 * (1 - r['raw']['dlinear'] / r['clean']['dlinear']), 0)

CP = g('compare')
if CP:
    for k, dd in CP['mse'].items():
        for h, v in dd.items():
            P(f'c.{k}.{h}', v, 3)
    for k, dd in CP['mae'].items():
        for h, v in dd.items():
            put(f'ca.{k}.{h}', v, 3)
    for k, r in CP['dm'].items():
        P(f'dm.{k}.t', r['hln'], 2, sign=True)
        P(f'dm.{k}.p', r['p'], 3)
        P(f'dm.{k}.d', r['dbar'], 3, sign=True)
    for k, r in CP['cost'].items():
        V.int(f'co.{k}.npar', r['npar'])
        P(f'co.{k}.min', r['secs'] / 60, 1)
    NM = {'olsn': 'OLS-N', 'nlinear': 'NLinear', 'dlinear': 'DLinear', 'tsmixer': 'TSMixer', 'timesnet': 'TimesNet',
          'patchtst': 'PatchTST', 'itrans': 'iTransformer', 'autoformer': 'Autoformer', 'nhits': 'N-HiTS',
          'nbeats': 'N-BEATS', 'tide': 'TiDE', 'repeat': 'Repeat'}
    for k, m in CP['best'].items():
        V.raw(f'best.{k}', NM[m])
    sig = [r for k, r in CP['dm'].items()]
    V.int('dm.n', len(sig))
    V.int('dm.nworse', sum(1 for r in sig if r['p'] < 0.05 and r['dbar'] > 0))
    V.int('dm.nbetter', sum(1 for r in sig if r['p'] < 0.05 and r['dbar'] < 0))
    V.int('dm.nsig', sum(1 for r in sig if r['p'] < 0.05))
    better = sorted(k.split('_')[0] + ' ' + k.split('_')[1] + ' ' + k.split('_')[2] for k, r in CP['dm'].items()
                    if r['p'] < 0.05 and r['dbar'] < 0)
    V.raw('dm.better', ', '.join(better) if better else 'none')

SD = g('seeds')
if SD:
    for k, r in SD.items():
        P(f'sd.{k}', r['range'], 3)

EX = g('example')
if EX:
    V.raw('ex.start', date(EX['start']))
    for m in ('dlinear', 'tsmixer', 'timesnet', 'patchtst'):
        put(f'ex.{m}', EX.get(m), 2)

# =============================================================================
# OPENING
# =============================================================================
D.frame("Today's question", L(
    ('\\textbf{Question}: do complex models win?',
     ['Chapter 7: dense networks map the whole window to the whole horizon',
      'Chapter 8: Transformers attend over steps, patches or variates',
      'this chapter: a single linear map against all of them']),
    ('Answer of this chapter',
     ['a least-squares map with the last value removed matches the trained networks',
      'TSMixer and TimesNet replicate their tables, without a clear gain over it',
      'look-back, normalisation, test batches and seeds move the ranking']),
    ('Every model is replicated on real data',
     ['the exact published specification, the table cited on the slide',
      'the ETT protocol of Chapters 7 and 8, and the Weather data from its source'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.75cm, minimum height=0.86cm}]
\node[box] (a) {\textbf{1. The}\\benchmark};
\node[box, right=of a] (b) {\textbf{2. LTSF-}\\\textbf{Linear}};
\node[box, right=of b] (c) {\textbf{3. Least}\\squares};
\node[box, right=of c] (d) {\textbf{4. RevIN}\\normalisation};
\node[box, right=of d] (e) {\textbf{5. TSMixer}};
\node[box, below=0.38cm of a] (f) {\textbf{6. TimesNet}};
\node[box, right=of f, fill=IDAred!10, draw=IDAred] (g) {\textbf{7. Benchmark}\\pathologies};
\node[box, right=of g, fill=IDAred!10, draw=IDAred] (h) {\textbf{8. Case}\\Chapters 7--9};
\node[box, right=of h] (i) {\textbf{9. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, f/g, g/h, h/i} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\draw[-{Latex}, thick, MainBlue] (e.south) |- ++(0,-0.19) -| (f.north);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('Three landmark papers replicated',
     ['\\refZeng: Linear, NLinear and DLinear',
      '\\refChen: TSMixer', '\\refWuT: TimesNet']),
    ('The benchmark itself under test',
     ['look-back window, normalisation, the test loader, the data file, seeds']),
    ('One table for Chapters 7, 8 and 9',
     ['same splits, same test windows, Diebold--Mariano (DM) tests'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('The long-horizon protocol (Chapters 7 and 8)',
     ['ETT data, 12/4/4 months of training, validation and test',
      'standardised with training moments, every rolling test window scored',
      'N-BEATS, N-HiTS, TiDE, PatchTST, iTransformer, Autoformer on these splits']),
    ('Channel independence (Chapter 8)',
     ['one model shared by all channels, each channel a separate sample',
      'the PatchTST ablation: channel independence, not patching, lowered the error']),
    ('Linear regression',
     ['least squares, normal equations, the design matrix'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Forecast comparison (Chapter 1)',
     ['loss differentials, DM test with the HLN correction',
      'heteroskedasticity and autocorrelation consistent (HAC) variance']),
    ('Fourier analysis (TSA)',
     ['the discrete Fourier transform, amplitude, period $= T / f$']),
    ('Training of networks (Chapter 6)',
     ['mini-batches, Adam, early stopping on a validation split',
      'batch normalisation (BN), dropout, residual connections'])), 'small')

F('Learning outcomes', L(
    ('Write Linear, NLinear and DLinear',
     ['and show that all three are linear maps of the window']),
    ('Solve the linear forecaster in closed form',
     ['normal equations, with and without the last value removed']),
    ('Explain reversible instance normalisation',
     ['RevIN, and the level shift of the ETT test period']),
    ('Specify TSMixer and TimesNet',
     ['time and feature mixing', 'periods by the fast Fourier transform (FFT), 2D convolutions']),
    ('Audit a benchmark result',
     ['look-back, the test loader, the data file, seeds, a test of each gap'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.6cm}' + TB + 'p{4.4cm}' + TB + 'p{2.6cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['ETTh1 (hourly) and ETTm2 (15 minutes), 7 channels, @{e.ETTh1.first} to @{e.ETTh1.last} & Electricity Transformer Temperature data \\refZhou & every model, the splits of Chapters 7 and 8',
     'Weather: 21 variables every 10 minutes, Jena, 2020 & \\refMPI, the source of the Weather benchmark & DLinear and least squares'],
    size='footnotesize') + L(
    ('ETT: six load channels and the oil temperature (OT)',
     ['the forecasts of Chapters 7 and 8 on the same windows are the reference rows']),
    ('Weather: read from the station archive',
     ['the original records of the Max Planck Institute, not a copy of a benchmark file'])), 'small')

chart('A linear map against a Transformer on ETTm2', 'aits_ch9_debate', 'AITS_ch9_linear', [
    ('Test MSE, standardised data, published look-back',
     ['DLinear ($L = 336$, mean of five seeds), Autoformer of Chapter 8 ($L = 96$)',
      'Repeat: the last value of the window carried forward', 'dashed: Table 2 of \\refZeng'])],
    h='0.6\\textheight')

interp('the opening comparison', [
    ('The linear map has the lower error',
     ['$H = 96$: DLinear @{db.dlinear.96}, Autoformer @{db.autoformer.96}, @{db.gain.96}\\% lower',
      '$H = 720$: DLinear @{db.dlinear.720}, Autoformer @{db.autoformer.720}, @{db.gain.720}\\% lower']),
    ('The replications agree with the published table',
     ['DLinear at 96: @{db.dlinear.96} against @{pub.dlinear_ETTm2.96.mse}',
      'Repeat at 96: @{db.repeat.96} against @{pub.repeat_ETTm2.96.mse}']),
    ('Questions behind this picture',
     ['is the gain a property of the model, of the window, or of the protocol?',
      'the rest of the chapter takes the comparison apart'])])

# =============================================================================
# 1. THE BENCHMARK
# =============================================================================
D.section('The long-horizon benchmark')

chart('The ETT data and the level of each split', 'aits_ch9_ett_data', 'AITS_ch9_linear', [
    ('Daily mean of the oil temperature (OT)',
     ['horizontal bars: the mean of the training, validation and test splits',
      'ETTh1: @{e.ETTh1.ntr}, @{e.ETTh1.nva} and @{e.ETTh1.nte} hours',
      'ETTm2: @{e.ETTm2.ntr}, @{e.ETTm2.nva} and @{e.ETTm2.nte} quarter-hours'])],
    h='0.6\\textheight')

interp('the splits', [
    ('Test months colder than the training year',
     ['ETTh1 OT: mean @{e.ETTh1.mtr} degrees in training, @{e.ETTh1.mte} in test',
      'ETTm2 OT: mean @{e.ETTm2.mtr} degrees in training, @{e.ETTm2.mte} in test']),
    ('In standardised units',
     ['ETTh1 test OT: mean @{e.ETTh1.zte}, standard deviation @{e.ETTh1.zsd}',
      'a model that learned the training level misses it in the test months']),
    ('Consequence for the protocol',
     ['the test split is one season of one transformer',
      'normalisation inside each window becomes decisive (Section 4)'])])

F('The long-horizon forecasting task', L(
    ('Multivariate windows',
     [Eq('\\mathbf{X}_t = \\left(\\mathbf{y}_{t-L+1}, \\dots, \\mathbf{y}_{t}\\right) \\in \\mathbb{R}^{C \\times L}, \\qquad \\mathbf{Y}_t = \\left(\\mathbf{y}_{t+1}, \\dots, \\mathbf{y}_{t+H}\\right) \\in \\mathbb{R}^{C \\times H}'),
      '$C$: number of channels, $L$: look-back window, $H$: horizon',
      '$\\mathbf{y}_s \\in \\mathbb{R}^C$: the channels at step $s$, standardised']),
    ('Direct multi-step (DMS) forecast',
     [Eq('\\hat{\\mathbf{Y}}_t = f_\\theta\\left(\\mathbf{X}_t\\right)'),
      'all $H$ steps in one pass, no forecast fed back as an input',
      'iterated multi-step (IMS): one step at a time, errors accumulate']),
    ('Horizons of the benchmark',
     ['$H \\in \\{96, 192, 336, 720\\}$ steps, for every data set'])), 'small')

F('Scores on standardised data', L(
    ('Standardisation with training moments',
     [Eq('z_{c,s} = \\frac{y_{c,s} - \\bar y_c}{s_c}, \\qquad \\bar y_c, s_c \\text{ from the training split only}')]),
    ('Mean squared and absolute error over windows',
     [Eq('\\mathrm{MSE} = \\frac{1}{N C H} \\sum_{j=1}^{N} \\sum_{c=1}^{C} \\sum_{h=1}^{H} \\left(z_{c, t_j + h} - \\hat z_{c, t_j + h}\\right)^2, \\qquad \\mathrm{MAE}: \\text{ absolute values}'),
      '$t_j$: origin of test window $j$, $N$: number of test windows',
      'every channel counts equally, in units of its training standard deviation']),
    ('Rolling windows, stride one',
     ['$N = T_{\\mathrm{test}} - H + 1$: ETTh1 at $H = 96$ gives @{e.ETTh1.nw.96} windows',
      'consecutive windows share $H - 1$ targets: the window losses are autocorrelated'])), 'small')

pframe('Origin of the ETT data', [
    ('ETT data set, \\refZhou',
     ['two transformers of a Chinese power grid, July 2016 to June 2018',
      'six load series: high, middle and low, each useful and useless',
      'target in the papers: the oil temperature (OT)']),
    ('Why OT matters',
     ['a transformer overheats when its oil runs hot',
      'a forecast of OT sets the safe load ahead of time']),
    ('Versions', ['ETTh: hourly, ETTm: every 15 minutes', '1 and 2: the two stations'])],
    'transformer', 'A substation power transformer', h='0.5\\textheight')

F('Naive benchmarks of the long horizon', L(
    ('Repeat: the last value',
     [Eq('\\hat z_{c, t+h} = z_{c, t}, \\qquad h = 1, \\dots, H'),
      'the ``Repeat\'\' column of Table 2 of \\refZeng']),
    ('Seasonal naive with period $m$',
     [Eq('\\hat z_{c, t+h} = z_{c, t + h - m \\lceil h / m \\rceil}'),
      '$m = 24$ hours for ETTh1, $m = 96$ quarter-hours for ETTm2']),
    ('Test MSE at $H = 96$',
     ['ETTh1: Repeat @{ols.ETTh1_96.repeat}, seasonal naive @{ols.ETTh1_96.snaive}',
      'ETTm2: Repeat @{ols.ETTm2_96.repeat}, seasonal naive @{ols.ETTm2_96.snaive}'])), 'small')

pframe('The claim of Zeng et al. (2023)', [
    ('\\refZeng',
     ['The Chinese University of Hong Kong and IDEA, Shenzhen',
      'title: ``Are Transformers effective for time series forecasting?\'\'']),
    ('The argument',
     ['self-attention is permutation invariant: order enters only through encodings',
      'a one-layer linear map, LTSF-Linear, beat the Transformers of 2021 on nine data sets']),
    ('What followed',
     ['PatchTST, iTransformer, TSMixer and TimesNet answered with new designs',
      'and with the linear models in every results table'])],
    'cuhk', 'The Chinese University of Hong Kong', h='0.38\\textheight')

recap('the benchmark', [
    ('Windows of $L$ steps, $H$ steps ahead', []),
    ('MSE and MAE on standardised data', []),
    ('ETT test months far below the training level', []),
    ('Next: the linear models of the 2023 claim', [])])

# =============================================================================
# 2. LTSF-LINEAR
# =============================================================================
D.section('LTSF-Linear: Linear, NLinear and DLinear')

chart('Linear, NLinear and DLinear: replicated and published', 'aits_ch9_lin_scores', 'AITS_ch9_linear', [
    ('Test MSE, $L = 336$, @{lin.nseeds} seeds per point',
     ['bars: the range over the seeds', 'dashed: Table 2 of \\refZeng, one run each'])],
    h='0.6\\textheight')

F('Content of the replication chart', L(
    ('Three models, two data sets, four horizons',
     ['the formulas of the three models follow on the next slides']),
    ('Published values against the seed range',
     ['a published value inside the range: reproduced within seed noise',
      'outside the range: a difference of setting, code or chance']),
    ('The width of the bars',
     ['how much a single published run can depend on its seed'])), 'small')

F('Linear: one weight matrix for all channels', L(
    ('The model of \\refZeng, Section 4',
     [Eq('\\hat{\\mathbf{y}}_c = W \\mathbf{x}_c + \\mathbf{b}, \\qquad W \\in \\mathbb{R}^{H \\times L}, \\ \\mathbf{b} \\in \\mathbb{R}^{H}'),
      '$\\mathbf{x}_c \\in \\mathbb{R}^L$: the window of channel $c$, $\\hat{\\mathbf{y}}_c \\in \\mathbb{R}^H$: its forecast',
      'row $h$ of $W$: the weights of the $L$ past values for step $h$']),
    ('Shared by the channels',
     ['the same $W$ and $\\mathbf{b}$ for every channel: channel independence',
      '$L H + H$ parameters: @{w.np.linear} for $L = 336$, $H = 96$']),
    ('Trained by Adam on the MSE',
     ['no hidden layer, no activation: a linear regression fitted by gradients'])), 'small')

F('NLinear: removing the last value', L(
    ('Subtract the last value, add it back',
     [Eq('\\hat{\\mathbf{y}}_c = W \\left(\\mathbf{x}_c - x_{c,L} \\mathbf{1}_L\\right) + \\mathbf{b} + x_{c,L} \\mathbf{1}_H'),
      '$x_{c,L}$: the last observed value of channel $c$, $\\mathbf{1}_L$: a vector of ones']),
    ('What it removes',
     ['the level of the window: the model sees only changes relative to $x_{c,L}$',
      'a level shift between training and test no longer moves the input']),
    ('Example',
     ['window $(@{w.x})$: input to $W$ is $(@{w.n})$'])), 'small')

F('DLinear: trend and remainder', L(
    ('Moving-average decomposition, kernel $k = 25$',
     [Eq('\\mathbf{t}_c = \\mathrm{MA}_k\\left(\\mathbf{x}_c\\right), \\qquad \\mathbf{s}_c = \\mathbf{x}_c - \\mathbf{t}_c'),
      '$\\mathrm{MA}_k$: centred mean of $k$ values, the two ends padded by repeating the end values',
      'the decomposition of Autoformer (Chapter 8)']),
    ('One linear map per part',
     [Eq('\\hat{\\mathbf{y}}_c = W_s \\mathbf{s}_c + W_t \\mathbf{t}_c + \\mathbf{b}_s + \\mathbf{b}_t'),
      '$W_s, W_t \\in \\mathbb{R}^{H \\times L}$: @{w.np.dlinear} parameters for $L = 336$, $H = 96$'])), 'small')

F('Worked example: a DLinear decomposition by hand', L(
    ('Window of $L = 7$ values, kernel $k = 3$',
     ['$\\mathbf{x} = (@{w.x})$',
      'padding: one copy of the first and one of the last value']),
    ('Trend: the mean of three neighbours',
     ['$t_1 = (2 + 2 + 4) / 3$, $t_7 = (6 + 8 + 8) / 3$',
      '$\\mathbf{t} = (@{w.t})$']),
    ('Remainder: what the trend leaves',
     ['$\\mathbf{s} = \\mathbf{x} - \\mathbf{t} = (@{w.r})$',
      'the remainder of the last value is positive: the window ends on a rise'])), 'small')

chart('The decomposition of one ETTh1 window', 'aits_ch9_decomp', 'AITS_ch9_linear', [
    ('DLinear, $L = 336$ hours, $H = 96$, oil temperature',
     ['forecast origin @{dc.start}', 'right: the forecast as the sum of its two parts'])],
    h='0.6\\textheight')

interp('the decomposition', [
    ('The trend carries the level',
     ['range of the trend over the window: @{dc.trange} standard deviations',
      'the trend part of the forecast sits at the level of the window']),
    ('The remainder carries the daily cycle',
     ['standard deviation of the remainder: @{dc.rsd}',
      'its part of the forecast repeats the cycle with a small amplitude']),
    ('Error of this window',
     ['MAE @{dc.mae} standard deviations', 'one window shows the mechanism, not the accuracy'])])

F('Replication: the published settings', L(
    ('Settings of \\refZeng and their scripts',
     ['look-back $L = 336$, channels shared (\\texttt{individual = False})',
      'batch 32, Adam, MSE loss, at most 10 epochs, early stopping after 3',
      'learning rate halved after every epoch from the second one']),
    ('Learning rate of the scripts',
     ['ETTh1: 0.005 at every horizon',
      'ETTm2: 0.001 for $H = 96, 192$, and 0.01 for $H = 336, 720$']),
    ('Protocol of this course',
     ['the splits and test windows of Chapters 7 and 8',
      '@{lin.nseeds} seeds per cell, against one run in the paper'])), 'small')

F('Linear, NLinear and DLinear on ETTh1', table(
    'lrrrrrr', '$H$ & \\textbf{Linear} & \\textbf{Table 2} & \\textbf{NLinear} & \\textbf{Table 2} & \\textbf{DLinear} & \\textbf{Table 2}',
    [f'{h} & @{{lin.linear.ETTh1.{h}.mse}} & @{{pub.linear_ETTh1.{h}.mse}} & @{{lin.nlinear.ETTh1.{h}.mse}} & @{{pub.nlinear_ETTh1.{h}.mse}} & '
     f'@{{lin.dlinear.ETTh1.{h}.mse}} & @{{pub.dlinear_ETTh1.{h}.mse}}' for h in H4], size='scriptsize') + L(
    ('Test MSE, mean of @{lin.nseeds} seeds',
     ['DLinear at 720: seeds from @{lin.dlinear.ETTh1.720.min} to @{lin.dlinear.ETTh1.720.max}',
      'NLinear at 720: seeds from @{lin.nlinear.ETTh1.720.min} to @{lin.nlinear.ETTh1.720.max}'])), 'small')

F('Linear, NLinear and DLinear on ETTm2', table(
    'lrrrrrr', '$H$ & \\textbf{Linear} & \\textbf{Table 2} & \\textbf{NLinear} & \\textbf{Table 2} & \\textbf{DLinear} & \\textbf{Table 2}',
    [f'{h} & @{{lin.linear.ETTm2.{h}.mse}} & @{{pub.linear_ETTm2.{h}.mse}} & @{{lin.nlinear.ETTm2.{h}.mse}} & @{{pub.nlinear_ETTm2.{h}.mse}} & '
     f'@{{lin.dlinear.ETTm2.{h}.mse}} & @{{pub.dlinear_ETTm2.{h}.mse}}' for h in H4], size='scriptsize') + L(
    ('Test MSE, mean of @{lin.nseeds} seeds',
     ['mean absolute gap to Table 2: Linear @{lin.linear.ETTm2.absgap}\\%, NLinear @{lin.nlinear.ETTm2.absgap}\\%, DLinear @{lin.dlinear.ETTm2.absgap}\\%',
      'DLinear at 336: seeds from @{lin.dlinear.ETTm2.336.min} to @{lin.dlinear.ETTm2.336.max}'])), 'small')

interp('the replication', [
    ('NLinear is reproduced closely and is stable',
     ['ETTh1 at 720: @{lin.nlinear.ETTh1.720.mse} against @{pub.nlinear_ETTh1.720.mse}',
      'seed ranges of NLinear are a few thousandths']),
    ('DLinear and Linear depend on the seed',
     ['the published value lies inside the seed range in @{lin.nin} of @{lin.ncells} cells',
      'widest range: @{lin.maxrange}, larger than many gaps between published models']),
    ('Linear at 720 on ETTh1',
     ['Table 2: @{pub.linear_ETTh1.720.mse}, here @{lin.linear.ETTh1.720.mse}',
      'a single run with a large learning rate can land far from the mean'])])

chart('The weights of DLinear', 'aits_ch9_weights', 'AITS_ch9_linear', [
    ('ETTh1, $L = 336$, $H = 96$, one seed',
     ['rows: forecast steps $h$, columns: input steps before the origin',
      'red: positive weight, blue: negative weight'])],
    h='0.6\\textheight')

interp('the weights', [
    ('Remainder weights: diagonal stripes',
     ['step $h$ weighs the inputs $24 k$ hours before its own hour',
      'same-hour weight one day back: @{wt.same}, mean absolute weight @{wt.mean}']),
    ('Trend weights: near the origin',
     ['the recent level dominates the trend part',
      'mean row sum: trend @{wt.tsum}, remainder @{wt.rsum}']),
    ('Reading',
     ['the model learned a daily seasonal profile and a level',
      'the visualisation of Figure 5 of \\refZeng, on ETTh1'])])

qa([('DLinear and Linear have the same inputs',
     ['why can they reach different test errors?',
      'can DLinear represent a forecast that Linear cannot?'])],
   [('Both are linear maps of the window',
     ['next section: $W_s(I - M) + W_t M$ is one $H \\times L$ matrix',
      'DLinear cannot represent anything that Linear cannot']),
    ('The difference is the optimisation',
     ['two parametrisations of the same function class', 'different paths of Adam, early stopping and seeds'])])

recap('LTSF-Linear', [
    ('Linear, NLinear, DLinear: one map $\\mathbb{R}^L \\to \\mathbb{R}^H$', []),
    ('Shared by the channels: channel independence', []),
    ('Replicated with several seeds against Table 2', []),
    ('Next: the same models solved in closed form', [])])

# =============================================================================
# 3. LEAST SQUARES
# =============================================================================
D.section('Least squares and the linear family')

chart('Least squares against the trained linear models', 'aits_ch9_ols', 'AITS_ch9_linear', [
    ('Test MSE, $L = 336$',
     ['diamonds: the closed-form solution, with and without the last value removed',
      'circles: the trained models of Section 2, mean of the seeds'])],
    h='0.6\\textheight')

F('The linear models as one function class', L(
    ('NLinear is a linear map of the window',
     [Eq('W\\left(\\mathbf{x} - x_L \\mathbf{1}_L\\right) + \\mathbf{b} + x_L \\mathbf{1}_H = \\left(W + (\\mathbf{1}_H - W \\mathbf{1}_L)\\, \\mathbf{e}_L^\\top\\right) \\mathbf{x} + \\mathbf{b}'),
      '$\\mathbf{e}_L$: the unit vector that picks the last value']),
    ('DLinear is a linear map of the window',
     [Eq('W_s (I - M) \\mathbf{x} + W_t M \\mathbf{x} + \\mathbf{b} = \\left(W_s + (W_t - W_s) M\\right) \\mathbf{x} + \\mathbf{b}'),
      '$M \\in \\mathbb{R}^{L \\times L}$: the moving-average matrix, with the padding rows']),
    ('Result of \\refToner',
     ['Linear, NLinear and DLinear span the same affine maps $\\mathbf{x} \\mapsto A \\mathbf{x} + \\mathbf{b}$',
      'the training loss is convex in $(A, \\mathbf{b})$: one global optimum'])), 'small')

F('Least squares in closed form', L(
    ('Design over all training windows and channels',
     [Eq('\\tilde{X} = \\begin{pmatrix} \\mathbf{x}_{1}^\\top & 1 \\\\ \\vdots & \\vdots \\\\ \\mathbf{x}_{n}^\\top & 1 \\end{pmatrix} \\in \\mathbb{R}^{n \\times (L+1)}, \\qquad Y = \\begin{pmatrix} \\mathbf{y}_{1}^\\top \\\\ \\vdots \\\\ \\mathbf{y}_{n}^\\top \\end{pmatrix} \\in \\mathbb{R}^{n \\times H}'),
      '$n$: number of training windows times the $C$ channels (pooled: shared weights)']),
    ('Normal equations',
     [Eq('\\left[\\hat{A}, \\hat{\\mathbf{b}}\\right]^\\top = \\left(\\tilde{X}^\\top \\tilde{X}\\right)^{-1} \\tilde{X}^\\top Y'),
      'the minimiser of the training MSE over every affine map of the window',
      'one solve of a $(L+1) \\times (L+1)$ system per horizon, in seconds']),
    ('OLS-N: OLS with the last value removed',
     ['the same solve on $\\mathbf{x} - x_L \\mathbf{1}_L$ and $\\mathbf{y} - x_L \\mathbf{1}_H$: the closed form of NLinear'])), 'small')

F('Least squares and the trained models', table(
    'llrrrrr', '& $H$ & \\textbf{OLS} & \\textbf{OLS-N} & \\textbf{Linear} & \\textbf{NLinear} & \\textbf{DLinear}',
    [f'{d} & {h} & @{{ols.{d}_{h}.ols}} & @{{ols.{d}_{h}.olsn}} & @{{ols.{d}_{h}.linear}} & @{{ols.{d}_{h}.nlinear}} & @{{ols.{d}_{h}.dlinear}}'
     for d in DS for h in H4], size='scriptsize') + L(
    ('Test MSE; trained models: mean of the seeds',
     ['OLS-N: ordinary least squares on windows minus their last value'])), 'small')

interp('least squares', [
    ('OLS-N matches every trained linear model',
     ['ETTh1 at 720: OLS-N @{ols.ETTh1_720.olsn}, NLinear @{ols.ETTh1_720.nlinear}, DLinear @{ols.ETTh1_720.dlinear}',
      'ETTm2 at 720: OLS-N @{ols.ETTm2_720.olsn}, NLinear @{ols.ETTm2_720.nlinear}']),
    ('Plain OLS fails at long horizons on ETTm2',
     ['@{ols.ETTm2_720.ols} at 720: the training level is built into $\\hat{\\mathbf{b}}$',
      'removing the last value repairs it: the role of normalisation']),
    ('Consequence for the benchmark',
     ['the strongest linear baseline needs no training, no seed and no tuning',
      'it is the reference of the comparison in Section 8'])])

recap('least squares', [
    ('Linear, NLinear and DLinear: one convex problem', []),
    ('OLS-N: the closed form of NLinear, no seed', []),
    ('The level of the window beats the architecture', []),
    ('Next: normalisation inside each window', [])])

# =============================================================================
# 4. NORMALISATION
# =============================================================================
D.section('Normalisation: RevIN and distribution shift')

chart('Normalisation of the window', 'aits_ch9_revin', 'AITS_ch9_linear', [
    ('Linear, NLinear, RLinear, $L = 336$, seed means',
     ['RLinear: the Linear model inside reversible instance normalisation'])],
    h='0.6\\textheight')

F('Reversible instance normalisation (RevIN)', L(
    ('Normalise each window and channel, \\refKim',
     [Eq('\\tilde x_{c,i} = \\gamma_c \\frac{x_{c,i} - \\mu_c}{\\sqrt{\\sigma_c^2 + \\varepsilon}} + \\beta_c, \\qquad \\mu_c = \\frac{1}{L} \\sum_{i=1}^{L} x_{c,i}, \\quad \\sigma_c^2 = \\frac{1}{L} \\sum_{i=1}^{L} \\left(x_{c,i} - \\mu_c\\right)^2'),
      '$\\gamma_c, \\beta_c$: learned scale and shift of channel $c$, $\\varepsilon = 10^{-5}$']),
    ('Map the output back with the same moments',
     [Eq('\\hat y_{c,h} = \\mu_c + \\sqrt{\\sigma_c^2 + \\varepsilon}\\; \\frac{\\tilde y_{c,h} - \\beta_c}{\\gamma_c}'),
      'the network works on windows of mean zero and unit variance']),
    ('Why it helps under a level shift',
     ['the window moments come from the window: no training level is carried over'])), 'small')

F('Comparison of window normalisations', L(
    ('NLinear: location only',
     ['subtract the last value $x_{c,L}$, add it back']),
    ('RevIN: location and scale',
     ['window mean and standard deviation, a learned affine map',
      'used by PatchTST (Chapter 8) and TSMixer']),
    ('Series stationarisation, \\refLiuNS',
     ['RevIN without the learned affine map', 'used by TimesNet and iTransformer']),
    ('Common property',
     ['the forecast moves with the level of the window',
      'a shift of the whole window by $a$ shifts the forecast by $a$'])), 'small')

interp('normalisation', [
    ('Normalisation helps at long horizons',
     ['ETTh1 at 720: RLinear lowers the MSE of Linear by @{rv.gain.ETTh1.720}\\%',
      'ETTm2 at 720: by @{rv.gain.ETTm2.720}\\%']),
    ('At short horizons the gain is small',
     ['ETTh1 at 96: @{rv.gain.ETTh1.96}\\%, ETTm2 at 96: @{rv.gain.ETTm2.96}\\%']),
    ('NLinear and RLinear are close',
     ['removing the level is the main part', 'scaling by the window deviation adds little on ETT'])])

qa([('The ETT test months are colder',
     ['does RevIN use information from the test period?',
      'is that a leak?'])],
   [('It uses the input window only',
     ['the moments of the $L$ observed values before the origin',
      'they are known at the forecast origin: no leak']),
    ('A leak would be',
     ['moments of the test split, or of the target window $\\mathbf{Y}_t$',
      'for example, a scaler fitted on the whole series'])])

recap('normalisation', [
    ('RevIN: window moments in, the same moments out', []),
    ('NLinear: the location-only special case', []),
    ('Most of the long-horizon gain is the level', []),
    ('Next: a deeper model that keeps the linear core', [])])

# =============================================================================
# 5. TSMIXER
# =============================================================================
D.section('TSMixer: mixing time and channels')

pframe('Linear models and mixer models', [
    ('\\refChen',
     ['Google Cloud AI Research, Transactions on Machine Learning Research',
      'starts from the linear models of \\refZeng']),
    ('Argument of Section 3 of the paper',
     ['a time-step-dependent linear map fits periodic and smooth patterns',
      'stacking such maps with nonlinear mixing across channels adds capacity']),
    ('Design source',
     ['the MLP-Mixer for images of \\refTolstikhin'])],
    'google', 'Google, Mountain View: Gradient Canopy building', h='0.4\\textheight')

F('TSMixer: the block', L(
    ('Time mixing: one map across the $L$ steps',
     [Eq('U = X + \\mathrm{Drop}\\left(\\mathrm{ReLU}\\left(\\mathrm{BN}(X)\\, A^\\top + \\mathbf{1}_C \\mathbf{a}^\\top\\right)\\right), \\qquad A \\in \\mathbb{R}^{L \\times L}'),
      '$X \\in \\mathbb{R}^{C \\times L}$: rows are channels, the map shared by them', 'BN: batch normalisation of every cell']),
    ('Feature mixing: an MLP across the $C$ channels',
     [Eq('Z = U + \\mathrm{Drop}\\left(W_2\\, \\mathrm{Drop}\\left(\\mathrm{ReLU}\\left(W_1 \\mathrm{BN}(U) + \\mathbf{b}_1 \\mathbf{1}_L^\\top\\right)\\right) + \\mathbf{b}_2 \\mathbf{1}_L^\\top\\right)'),
      '$W_1 \\in \\mathbb{R}^{F \\times C}$, $W_2 \\in \\mathbb{R}^{C \\times F}$: hidden size $F$']),
    ('Head and normalisation',
     ['$N_b$ blocks, then a temporal projection $\\hat Y = Z P^\\top + \\mathbf{1}_C \\mathbf{p}^\\top$, $P \\in \\mathbb{R}^{H \\times L}$',
      'RevIN before the first block and after the head'])), 'footnotesize')

F('Roles of time mixing and feature mixing', L(
    ('Time mixing',
     ['the linear map of Section 2, inside a residual block',
      'with one block and no feature mixing, TSMixer is close to RLinear']),
    ('Feature mixing',
     ['the only place where channels interact', 'Chapter 8: channel mixing hurt PatchTST on ETTh1']),
    ('Size for $L = 512$',
     ['ETTh1, $H = 96$ (6 blocks, $F = 512$): @{w.np.tsmixer_ETTh1_96} parameters',
      'the $L \\times L$ time-mixing matrices dominate: $512^2$ per block'])), 'small')

F('Replication: TSMixer, the published settings', L(
    ('Settings of \\refChen, Section 5 and Table 8',
     ['look-back $L = 512$, RevIN, batch normalisation, ReLU',
      'Adam, MSE, batch 32, at most 100 epochs, early stopping after 5']),
    ('Tuned per data set and horizon, Table 8',
     ['ETTh1: learning rate $10^{-4}$ to $10^{-3}$, 2 to 6 blocks, dropout 0.9',
      'ETTm2: 1 to 8 blocks, hidden size 256 or 512, dropout 0.9 or 0.1']),
    ('Two sources disagree',
     ['the authors\' script for ETTm2 at 96: 2 blocks and hidden size 64',
      'Table 8: 8 blocks and hidden size 256', 'the table is used here'])), 'small')

chart('TSMixer on ETTh1 and ETTm2: replicated and published', 'aits_ch9_tsm_scores', 'AITS_ch9_tsmixer', [
    ('Test MSE, @{tsm.ETTh1.96.n} seeds per point',
     ['dashed: Table 3 of \\refChen', 'DLinear of Section 2 for reference'])],
    h='0.6\\textheight')

F('TSMixer: table of scores', table(
    'lrrrrrrrr', '& \\multicolumn{4}{c}{\\textbf{ETTh1}} & \\multicolumn{4}{c}{\\textbf{ETTm2}} \\\\ $H$ & \\textbf{MSE} & \\textbf{Table 3} & \\textbf{MAE} & \\textbf{Table 3} & \\textbf{MSE} & \\textbf{Table 3} & \\textbf{MAE} & \\textbf{Table 3}',
    [f'{h} & @{{tsm.ETTh1.{h}.mse}} & @{{tsm.ETTh1.{h}.pub_mse}} & @{{tsm.ETTh1.{h}.mae}} & @{{tsm.ETTh1.{h}.pub_mae}} & '
     f'@{{tsm.ETTm2.{h}.mse}} & @{{tsm.ETTm2.{h}.pub_mse}} & @{{tsm.ETTm2.{h}.mae}} & @{{tsm.ETTm2.{h}.pub_mae}}' for h in H4],
    size='scriptsize') + L(
    ('Mean relative gap in MSE',
     ['ETTh1 @{tsm.ETTh1.gap}\\%, ETTm2 @{tsm.ETTm2.gap}\\%']),
    ('Training',
     ['ETTh1 at 96: @{tsm.ETTh1.96.npar} weights, @{tsm.ETTh1.96.ep} epochs, @{tsm.ETTh1.96.mins} minutes (seed means)'])), 'small')

interp('the TSMixer replication', [
    ('Against the published table',
     ['ETTh1 at 96: @{tsm.ETTh1.96.mse} against @{tsm.ETTh1.96.pub_mse}',
      'ETTm2 at 720: @{tsm.ETTm2.720.mse} against @{tsm.ETTm2.720.pub_mse}']),
    ('Against the linear models',
     ['ETTh1 at 720: TSMixer @{tsm.ETTh1.720.mse}, OLS-N @{ols.ETTh1_720.olsn}',
      'ETTm2 at 720: TSMixer @{tsm.ETTm2.720.mse}, OLS-N @{ols.ETTm2_720.olsn}']),
    ('Seed ranges',
     ['ETTh1 at 96: from @{tsm.ETTh1.96.min} to @{tsm.ETTh1.96.max}'])])

F('TSMixer without RevIN', table(
    'lrrrr', '$H$ & \\textbf{ETTh1, RevIN} & \\textbf{ETTh1, none} & \\textbf{ETTm2, RevIN} & \\textbf{ETTm2, none}',
    [f'{h} & @{{tsm.ETTh1.{h}.mse}} & @{{tsm.ETTh1.{h}.norev}} & @{{tsm.ETTm2.{h}.mse}} & @{{tsm.ETTm2.{h}.norev}}'
     for h in H4], size='scriptsize') + L(
    ('Same settings, RevIN removed, first seed',
     ['the ``TSMixer\'\' row without normalisation; the paper reports TSMixer with RevIN']),
    ('Reading',
     ['the mixer without normalisation pays for the level shift of the test months',
      'as plain OLS does in Section 3'])), 'small')

recap('TSMixer', [
    ('Time mixing: the linear map in a residual block', []),
    ('Feature mixing: the only channel interaction', []),
    ('Replicated against Table 3 with three seeds', []),
    ('Next: a model built on periods', [])])

# =============================================================================
# 6. TIMESNET
# =============================================================================
D.section('TimesNet: periods and 2D variation')

chart('Periods of a window and the 2D fold', 'aits_ch9_fft', 'AITS_ch9_timesnet', [
    ('ETTh1, 96 hours from @{fft.start}',
     ['left: FFT amplitude, mean over the 7 channels', 'right: the oil temperature folded at the first period'])],
    h='0.6\\textheight')

pframe('Periods from the Fourier transform', [
    ('Discrete Fourier transform of a window',
     [Eq('\\mathbf{A} = \\mathrm{Avg}\\left(\\left|\\mathrm{FFT}(\\mathbf{X}_{1D})\\right|\\right), \\quad \\{f_1, \\dots, f_k\\} = \\underset{f}{\\arg\\mathrm{Topk}}\\left(A_f\\right)'),
      '$A_f$: amplitude at frequency $f$, mean over the $d$ features']),
    ('Periods, equation (1) of \\refWuT',
     [Eq('p_i = \\left\\lfloor T / f_i \\right\\rfloor, \\qquad i = 1, \\dots, k'),
      '$T$: length of the sequence, $k = 5$ periods'])],
    'fourier', 'Joseph Fourier (1768--1830)', h='0.42\\textheight', wl='0.62', wr='0.34')

interp('the spectrum', [
    ('Largest amplitudes',
     ['frequencies @{fft.f} cycles per 96 hours',
      'periods @{fft.p} hours']),
    ('The daily cycle comes first',
     ['frequency 4 in 96 hours: a period of @{fft.p1} hours, amplitude @{fft.a1}',
      'the fold has @{fft.rows} rows, one per day, and @{fft.p1} columns']),
    ('What the 2D table shows',
     ['columns: the same hour on consecutive days (inter-period variation)',
      'rows: the hours within one day (intra-period variation)'])])

F('TimesNet: the block', L(
    ('Fold, convolve, unfold, equations (3) to (5)',
     [Eq('\\mathbf{X}^{i}_{2D} = \\mathrm{Reshape}_{p_i, f_i}\\left(\\mathrm{Padding}(\\mathbf{X}_{1D})\\right), \\quad \\hat{\\mathbf{X}}^{i}_{1D} = \\mathrm{Trunc}\\left(\\mathrm{Reshape}\\left(\\mathrm{Inception}(\\mathbf{X}^{i}_{2D})\\right)\\right)'),
      '$\\mathbf{X}_{1D} \\in \\mathbb{R}^{T \\times d}$: the embedded sequence, zero padding to a multiple of $p_i$']),
    ('Aggregation weighted by amplitude, equation (6)',
     [Eq('\\mathbf{X}^{l} = \\sum_{i=1}^{k} \\frac{\\exp(A_{f_i})}{\\sum_{j} \\exp(A_{f_j})}\\, \\hat{\\mathbf{X}}^{i}_{1D} + \\mathbf{X}^{l-1}')]),
    ('Inception block, \\refSzegedy',
     ['the mean of 2D convolutions with kernels $1 \\times 1, 3 \\times 3, \\dots, 11 \\times 11$'])), 'footnotesize')

F('TimesNet for forecasting', L(
    ('From the window to the sequence of $T = L + H$ steps',
     ['series stationarisation of each window, then an embedding of width $d$',
      'a linear map along time extends $L$ steps to $L + H$']),
    ('Example: $L = 96$, $H = 96$, $T = @{w.tn.T}$',
     ['$f = 1, 2, 3, 4, 8$ give periods @{w.tn.p1}, @{w.tn.p2}, @{w.tn.p3}, @{w.tn.p4}, @{w.tn.p8}',
      'period 48 folds the sequence into 4 rows of 48 columns']),
    ('Output',
     ['2 TimesBlocks with layer normalisation, a projection from $d$ to the $C$ channels',
      'the last $H$ steps, mapped back with the window moments'])), 'small')

pframe('The group behind TimesNet', [
    ('\\refWuT',
     ['School of Software, Tsinghua University, Beijing',
      'the group of Autoformer (Chapter 8) and iTransformer']),
    ('Time-Series-Library',
     ['the group\'s open code base for many forecasters, used by many later papers',
      'the run scripts of TimesNet come from it'])],
    'tsinghua', 'Tsinghua University, west gate', h='0.5\\textheight')

F('Replication: TimesNet, the published settings', L(
    ('Settings of \\refWuT, Table 7',
     ['$L = 96$, $k = 5$, 2 layers, 6 Inception kernels, dropout 0.1',
      'Adam, learning rate $10^{-4}$ halved each epoch, MSE, batch 32, 10 epochs',
      '$d = \\min\\{\\max\\{2^{\\lceil \\log C \\rceil}, 32\\}, 512\\} = 32$ for $C = 7$']),
    ('Two sources disagree',
     ['the library scripts use $d = 16$ for ETTh1 and stop ETTm2 at 1 epoch for 192 and 720',
      'Table 7 is used here: $d = 32$, 10 epochs, early stopping after 3']),
    ('Inner width', ['$d_{ff} = 32$, as in the scripts'])), 'small')

chart('TimesNet on ETTh1 and ETTm2: replicated and published', 'aits_ch9_tnet_scores', 'AITS_ch9_timesnet', [
    ('Test MSE, one seed',
     ['dashed: Table 13 of \\refWuT, with its DLinear column at $L = 96$',
      'solid red: DLinear at $L = 336$ of Section 2'])],
    h='0.6\\textheight')

F('TimesNet: table of scores', table(
    'lrrrrrrrr', '& \\multicolumn{4}{c}{\\textbf{ETTh1}} & \\multicolumn{4}{c}{\\textbf{ETTm2}} \\\\ $H$ & \\textbf{MSE} & \\textbf{Table 13} & \\textbf{MAE} & \\textbf{Table 13} & \\textbf{MSE} & \\textbf{Table 13} & \\textbf{MAE} & \\textbf{Table 13}',
    [f'{h} & @{{tn.ETTh1.{h}.mse}} & @{{tn.ETTh1.{h}.pub_mse}} & @{{tn.ETTh1.{h}.mae}} & @{{tn.ETTh1.{h}.pub_mae}} & '
     f'@{{tn.ETTm2.{h}.mse}} & @{{tn.ETTm2.{h}.pub_mse}} & @{{tn.ETTm2.{h}.mae}} & @{{tn.ETTm2.{h}.pub_mae}}' for h in H4],
    size='scriptsize') + L(
    ('Mean relative gap in MSE',
     ['ETTh1 @{tn.ETTh1.gap}\\%, ETTm2 @{tn.ETTm2.gap}\\%']),
    ('Training',
     ['ETTm2 at 720: @{tn.ETTm2.720.npar} weights, @{tn.ETTm2.720.ep} epochs, @{tn.ETTm2.720.min} minutes'])), 'small')

interp('the TimesNet replication', [
    ('Close to Table 13',
     ['ETTh1 at 96: @{tn.ETTh1.96.mse} against @{tn.ETTh1.96.pub_mse}',
      'ETTm2 at 96: @{tn.ETTm2.96.mse} against @{tn.ETTm2.96.pub_mse}']),
    ('Table 13 puts TimesNet ahead of DLinear',
     ['with DLinear at $L = 96$: ETTm2 at 720, @{pub.timesnet_ETTm2.720.mse} against @{pub.dlinear96_ETTm2.720.mse}']),
    ('With DLinear at its own window, $L = 336$',
     ['ETTm2 at 720: TimesNet @{tn.ETTm2.720.mse}, DLinear @{lin.dlinear.ETTm2.720.mse}',
      'the order depends on the look-back given to the baseline (Section 7)'])])

F('Dependence of the forecast on the test batch', L(
    ('The periods are chosen per batch',
     ['$\\mathbf{A}$ averages the amplitudes over all windows of the mini-batch',
      'the forecast of one window can depend on the other windows in its batch']),
    ('Test MSE with sequential test batches',
     ['ETTh1 at 96: batch 1 @{tn.ETTh1.96.mse_b1}, batch 32 @{tn.ETTh1.96.mse_b32}',
      'ETTm2 at 96: batch 1 @{tn.ETTm2.96.mse_b1}, batch 32 @{tn.ETTm2.96.mse_b32}',
      'largest relative difference over the 8 cells: @{tn.maxdiff}\\%']),
    ('Reading',
     ['on ETT the daily period and its multiples lead in almost every batch',
      'the selected periods rarely change, so the score hardly moves',
      'a test that every forecast is independent of its batch is still part of the protocol'])), 'small')

recap('TimesNet', [
    ('FFT periods, a 2D fold, Inception convolutions', []),
    ('Replicated against Table 13', []),
    ('Periods chosen per batch: check the score', []),
    ('Next: what else in the protocol moves a score', [])])

# =============================================================================
# 7. BENCHMARK PATHOLOGIES
# =============================================================================
D.section('Benchmark pathologies')

chart('The look-back window', 'aits_ch9_lookback', 'AITS_ch9_pathologies', [
    ('DLinear and NLinear, one seed per point',
     ['test MSE against the look-back $L$, at $H = 96$ and $H = 720$'])],
    h='0.6\\textheight')

interp('the look-back study', [
    ('Linear models gain from a longer window',
     ['ETTm2, DLinear at 720: $L = 96$ @{lb.dlinear_ETTm2_720.96}, $L = 336$ @{lb.dlinear_ETTm2_720.336}',
      'ETTh1, NLinear at 720: $L = 96$ @{lb.nlinear_ETTh1_720.96}, $L = 336$ @{lb.nlinear_ETTh1_720.336}']),
    ('The claim of \\refZeng, Figure 4',
     ['the linear models improve with $L$, the 2021 Transformers do not']),
    ('Very short windows',
     ['$L = 24$ on ETTm2 is six hours: DLinear at 720, @{lb.dlinear_ETTm2_720.24}'])])

F('Look-back window of the baseline', table(
    'llrrrrr', '& $H$ & \\textbf{DLinear $L = 96$} & \\textbf{Table 13} & \\textbf{DLinear $L = 336$} & \\textbf{Table 2} & \\textbf{TimesNet}',
    [f'{d} & {h} & @{{l96.{d}_{h}.mse96}} & @{{l96.{d}_{h}.pub96}} & @{{l96.{d}_{h}.mse336}} & @{{l96.{d}_{h}.pub336}} & @{{tn.{d}.{h}.mse}}'
     for d in DS for h in H4], size='scriptsize') + L(
    ('Test MSE; DLinear one seed here',
     ['Table 13 of \\refWuT runs every baseline at $L = 96$',
      'TimesNet beats DLinear at $L = 96$ and loses to DLinear at $L = 336$ in @{l96.nflip} of 8 cells'])), 'small')

F('Mechanism of the drop-last bug', L(
    ('A sequential test loader with batch size $B$',
     [Eq('N_B = B \\left\\lfloor N / B \\right\\rfloor, \\qquad \\text{dropped: } N - N_B = N \\bmod B'),
      '\\texttt{drop\\_last=True} discards the last incomplete batch']),
    ('Score that is reported',
     [Eq('\\mathrm{MSE}_B = \\frac{1}{N_B} \\sum_{j=1}^{N_B} e_j, \\qquad e_j: \\text{ the MSE of test window } j'),
      'the dropped windows are the last in time, not a random subset']),
    ('ETTh1, $H = 336$: $N = @{w.drop.N}$ windows',
     ['$B = 32$: @{w.drop.32.d} dropped, $B = 128$: @{w.drop.128.d}, $B = 512$: @{w.drop.512.d} (@{w.drop.512.s}\\%)'])), 'small')

F('Discovery of the drop-last bug', L(
    ('\\refQiu, the TFB benchmark',
     ['the ``drop last\'\' trick in the test phase of several benchmark codes',
      'Table 2: ETTh2, $L = 512$, $H = 336$, MSE against the batch size']),
    ('Published effect, Table 2 of \\refQiu',
     ['PatchTST: @{tfb.PatchTST.1} with $B = 1$, @{tfb.PatchTST.512} with $B = 512$',
      'DLinear: @{tfb.DLinear.1} with $B = 1$, @{tfb.DLinear.512} with $B = 512$']),
    ('In the code of LTSF-Linear',
     ['the test loader dropped the last batch until 15 March 2023, \\refZengCode',
      'the published Table 2 predates the change'])), 'small')

chart('Test scores with the last batch dropped', 'aits_ch9_droplast', 'AITS_ch9_pathologies', [
    ('Left: ETTh1, $H = 336$, $N = @{dl.N}$ test windows',
     ['each model scored again with the last incomplete batch dropped',
      'short marks: every window scored', 'right: Table 2 of \\refQiu on ETTh2'])],
    h='0.6\\textheight')

interp('the drop-last study', [
    ('Small batches: small effect on ETTh1',
     ['DLinear: @{dl.dlinear.all} with every window, @{dl.dlinear.32} with $B = 32$',
      'largest change at $B = 32$ over all models and cells: @{dl.max32}\\%']),
    ('Large batches drop the last weeks of the test',
     ['DLinear with $B = 512$: @{dl.dlinear.512}', 'PatchTST: @{dl.patchtst.all} with every window, @{dl.patchtst.512} with $B = 512$',
      'the dropped windows end the test split, in February 2018']),
    ('Rankings can change',
     ['@{dl.flips} of @{dl.pairs} model pairs change order at $B = 512$',
      'a fair table uses \\texttt{drop\\_last=False} for every model'])])

pframe('The Weather benchmark at its source', [
    ('Roof station of the institute in Jena',
     ['\\refMPI: @{we.nvar} variables every 10 minutes, 2020',
      '@{we.N} records: exactly the size of the benchmark file']),
    ('Missing values are coded $-9999$',
     ['@{we.ncodes} codes: wind speed @{we.c.wv}, maximum PAR @{we.c.max}, CO$_2$ @{we.c.CO2}',
      'all @{we.intrain} fall in the training split (70\\% of the rows)']),
    ('The benchmark keeps the codes',
     ['the Repeat score of Table 2 is reproduced only with the codes kept'])],
    'mpi', 'Max Planck Institute for Biogeochemistry, Jena', h='0.36\\textheight')

chart('Sentinel codes in the Weather benchmark', 'aits_ch9_weather', 'AITS_ch9_pathologies', [
    ('Left: CO$_2$ with the codes, and interpolated',
     ['right: test MSE with the codes kept and with the codes interpolated',
      'DLinear (one seed) and least squares, $L = 336$, splits 70/10/20'])],
    h='0.74\\textheight')

interp('the Weather data', [
    ('The codes inflate the training deviation',
     ['CO$_2$: @{we.sdraw} ppm with the codes, @{we.sdclean} ppm without, @{we.ratio} times larger',
      'every CO$_2$ error is then divided by a deviation @{we.ratio} times too large']),
    ('The benchmark score is flattered',
     ['DLinear at 96: @{we.96.raw.dlinear} with the codes, @{we.96.clean.dlinear} interpolated',
      'the published @{pub.dlinear_Weather.96.mse} matches the version with the codes']),
    ('Consequence',
     ['the scores of the Weather benchmark are not scores of the clean series',
      'comparisons on the same file remain internally consistent'])])

chart('Seed variation and differences between models', 'aits_ch9_seeds', 'AITS_ch9_pathologies', [
    ('Test MSE of every seed',
     ['NLinear and DLinear: five seeds, TSMixer: three seeds'])],
    h='0.6\\textheight')

interp('the seeds', [
    ('DLinear spreads, NLinear does not',
     ['ETTh1 at 720: DLinear range @{sd.dlinear_ETTh1_720}, NLinear range @{sd.nlinear_ETTh1_720}',
      'ETTm2 at 336: DLinear range @{sd.dlinear_ETTm2_336}']),
    ('Published gaps of the same size',
     ['many tables separate models by 0.01 on one run',
      'the seed spread of one model can exceed that']),
    ('Practice', ['report the mean and range over seeds, test the differences'])])

F('A reproducibility checklist for the benchmark', L(
    ('Data',
     ['the source file and its version, the codes for missing values',
      'splits as row indices, moments from the training split only']),
    ('Protocol',
     ['the look-back of every model, stated in the table',
      'every test window scored: \\texttt{drop\\_last=False}, batch-independent forecasts']),
    ('Estimation',
     ['several seeds, the selection rule, the settings of the paper and of the code']),
    ('Comparison',
     ['a closed-form linear baseline and the naive forecasts on the same windows',
      'DM tests with HAC variance for overlapping windows'])), 'small')

qa([('A new model beats DLinear by 0.005 on ETTh1',
     ['which three checks come first?'])],
   [('First checks',
     ['the look-back of both models', 'the seed spread of both models',
      'the test loader: every window, the same windows for both']),
    ('Then a test',
     ['DM on the window losses, HAC variance with $H - 1$ lags',
      'against the strongest linear baseline, not the weakest'])])

recap('the pathologies', [
    ('Look-back: the baseline\'s window decides', []),
    ('Drop-last and test batches change the score', []),
    ('Weather: sentinel codes in the benchmark file', []),
    ('Seeds: one run is not a result', [])])

# =============================================================================
# 8. CASE: ONE TABLE FOR CHAPTERS 7-9
# =============================================================================
D.section('Case study: joint comparison of the models of Chapters 7 to 9')

chart('All models on the ETT benchmark', 'aits_ch9_ett_all', 'AITS_ch9_benchmark', [
    ('Test MSE on the same splits and test windows',
     ['solid: this chapter', 'dashed: Chapters 7 and 8', 'each model with its published look-back'])],
    h='0.5\\textheight')

F('The comparison on ETTh1', table(
    'lrrrr', '\\textbf{Model ($L$)} & $H = 96$ & $H = 192$ & $H = 336$ & $H = 720$',
    [f'{nm} & ' + ' & '.join(f'@{{c.{k}_ETTh1.{h}}}' for h in H4) for nm, k in (
        ('OLS-N (336)', 'olsn'), ('NLinear (336)', 'nlinear'), ('DLinear (336)', 'dlinear'),
        ('TSMixer (512)', 'tsmixer'), ('TimesNet (96)', 'timesnet'), ('PatchTST, Ch.\\ 8 (336)', 'patchtst'),
        ('iTransformer, Ch.\\ 8 (96)', 'itrans'), ('TiDE, Ch.\\ 7 (720)', 'tide'), ('Repeat', 'repeat'))],
    size='scriptsize') + L(
    ('Test MSE; lowest in each column',
     ['@{best.ETTh1_96}, @{best.ETTh1_192}, @{best.ETTh1_336}, @{best.ETTh1_720}'])), 'small')

F('The comparison on ETTm2', table(
    'lrrrr', '\\textbf{Model ($L$)} & $H = 96$ & $H = 192$ & $H = 336$ & $H = 720$',
    [f'{nm} & ' + ' & '.join(f'@{{c.{k}_ETTm2.{h}}}' for h in H4) for nm, k in (
        ('OLS-N (336)', 'olsn'), ('NLinear (336)', 'nlinear'), ('DLinear (336)', 'dlinear'),
        ('TSMixer (512)', 'tsmixer'), ('TimesNet (96)', 'timesnet'), ('PatchTST, Ch.\\ 8 (336)', 'patchtst'),
        ('iTransformer, Ch.\\ 8 (96)', 'itrans'), ('Autoformer, Ch.\\ 8 (96)', 'autoformer'),
        ('N-HiTS, Ch.\\ 7 ($5H$)', 'nhits'), ('TiDE, Ch.\\ 7 (720)', 'tide'), ('Repeat', 'repeat'))],
    size='scriptsize') + L(
    ('Test MSE; lowest in each column',
     ['@{best.ETTm2_96}, @{best.ETTm2_192}, @{best.ETTm2_336}, @{best.ETTm2_720}'])), 'small')

interp('the two tables', [
    ('ETTh1: TSMixer lowest up to 336 hours, OLS-N at 720',
     ['$H = 96$: TSMixer @{c.tsmixer_ETTh1.96}, OLS-N @{c.olsn_ETTh1.96}, PatchTST @{c.patchtst_ETTh1.96}',
      '$H = 720$: OLS-N @{c.olsn_ETTh1.720}, TSMixer @{c.tsmixer_ETTh1.720}']),
    ('ETTm2: TiDE of Chapter 7 lowest in every column',
     ['$H = 720$: TiDE @{c.tide_ETTm2.720}, PatchTST @{c.patchtst_ETTm2.720}, OLS-N @{c.olsn_ETTm2.720}',
      'TiDE reads $L = 720$ steps', 'its window losses were not stored: it is not in the tests']),
    ('TimesNet with $L = 96$ trails the linear map',
     ['ETTm2 at 720: TimesNet @{c.timesnet_ETTm2.720}, OLS-N @{c.olsn_ETTm2.720}'])])

F('Tests against the least-squares baseline', table(
    'lrrrrrrrr', '& \\multicolumn{4}{c}{\\textbf{ETTh1: HLN $t$}} & \\multicolumn{4}{c}{\\textbf{ETTm2: HLN $t$}} \\\\ \\textbf{Model} & 96 & 192 & 336 & 720 & 96 & 192 & 336 & 720',
    [f'{nm} & ' + ' & '.join(('--' if (k == 'autoformer' and d == 'ETTh1') else f'@{{dm.{k}_{d}_{h}.t}}')
                             for d in DS for h in H4) for nm, k in (
        ('NLinear', 'nlinear'), ('DLinear', 'dlinear'), ('TSMixer', 'tsmixer'), ('TimesNet', 'timesnet'),
        ('PatchTST', 'patchtst'), ('iTransformer', 'itrans'), ('Autoformer', 'autoformer'))], size='scriptsize') + L(
    ('DM test of \\refDMar against OLS-N',
     ['loss differential: model minus OLS-N', 'negative $t$: the model is better',
      'HAC variance with $H - 1$ lags, correction of \\refHLN',
      'reference distribution $t(N - 1)$', 'Autoformer: ETTm2 only, as in Chapter 8',
      'seeds: the window losses averaged over the seeds'])), 'small')

interp('the tests', [
    ('Significant at 5\\% in @{dm.nsig} of @{dm.n} tests',
     ['@{dm.nworse} with a larger error than OLS-N, @{dm.nbetter} with a smaller one',
      'significantly better than OLS-N: @{dm.better}']),
    ('``Not significant\'\' does not mean ``equal\'\'',
     ['the window losses overlap: the effective sample is small',
      'the test only fails to separate the two from noise']),
    ('Building on Chapter 8',
     ['channel independence carried PatchTST', 'here a channel-independent linear map matches it',
      'feature mixing in TSMixer does not separate itself from it'])])

F('Size and training time', table(
    'lrrrr', '\\textbf{Model, data set} & \\textbf{weights, $H = 96$} & \\textbf{minutes} & \\textbf{weights, $H = 720$} & \\textbf{minutes}',
    [f'{nm}, {d} & @{{co.{k}_{d}_96.npar}} & @{{co.{k}_{d}_96.min}} & @{{co.{k}_{d}_720.npar}} & @{{co.{k}_{d}_720.min}}'
     for nm, k, d in (('DLinear', 'dlinear', 'ETTm2'), ('TSMixer', 'tsmixer', 'ETTm2'),
                      ('TimesNet', 'timesnet', 'ETTm2'), ('PatchTST', 'patchtst', 'ETTm2'),
                      ('iTransformer', 'itrans', 'ETTm2'), ('Autoformer', 'autoformer', 'ETTm2'))],
    size='scriptsize') + L(
    ('Hardware',
     ['linear models on the CPU, the others on an Apple M-series graphics processor',
      'OLS-N: one linear solve, seconds on the CPU'])), 'small')

chart('Example forecasts of the oil temperature', 'aits_ch9_example', 'AITS_ch9_benchmark', [
    ('ETTm2, $H = 336$ quarter-hours (3.5 days)',
     ['forecast origin @{ex.start}', 'each model trained for $H = 336$, first seed'])],
    h='0.6\\textheight')

interp('the example forecasts', [
    ('MAE on this window, degrees Celsius',
     ['DLinear @{ex.dlinear}, TSMixer @{ex.tsmixer}, TimesNet @{ex.timesnet}, PatchTST @{ex.patchtst}']),
    ('All four carry the daily cycle forward',
     ['the differences are in the level and the amplitude']),
    ('One window', ['the tables and tests score all test windows'])])

recap('the comparison', [
    ('One protocol, three chapters, eleven forecasters', []),
    ('OLS-N: the reference that needs no training', []),
    ('Most gaps are within noise by the DM test', []),
    ('Rankings mix model, window and protocol', [])])

# =============================================================================
# 9. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('When does a nonlinear model beat least squares?',
     ['on ETT, OLS-N is matched but rarely beaten',
      'TFB and other benchmarks report data sets where deep models win']),
    ('Candidate explanations',
     ['the length of the training set against the size of the model',
      'nonlinear regimes: spikes, saturation, switching',
      'informative channel interactions and known covariates']),
    ('What an answer requires',
     ['the same protocol and look-back for every model',
      'seeds, tests, and data sets chosen before the results are seen'])))

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``List benchmarks where a linear model was beaten, with DOIs.\'\'',
      'every DOI and arXiv number is checked on Crossref or arXiv']),
    ('Hypothesis and code',
     ['prompt: ``Write the closed-form least-squares baseline for these windows.\'\'',
      'prompt: ``Check that the test loader scores every window.\'\'']),
    ('Robustness and critique',
     ['prompt: ``Which settings of this table favour the new model?\'\'']),
    ('Report',
     ['numbers come from the code'])), 'footnotesize')

F('Checks by the researcher', L(
    ('The published specification',
     ['the table of the paper and the run script, and every difference between them',
      'TSMixer: Table 8 against the script', 'TimesNet: Table 7 against the scripts']),
    ('The data file',
     ['the source of the data, its codes for missing values, its length']),
    ('The test loader', ['every window scored, forecasts independent of the batch']),
    ('The baselines', ['the closed-form linear map and the naive forecasts, same windows'])))

F('Exercise: a baseline with a short look-back window', L(
    ('Constructed example',
     ['an assistant writes: ``TimesNet beats DLinear on ETTm2 at $H = 720$\'\'',
      'its evidence: Table 13, @{pub.timesnet_ETTm2.720.mse} against @{pub.dlinear96_ETTm2.720.mse}']),
    ('The check',
     ['Table 13 runs DLinear at $L = 96$', '\\refZeng use $L = 336$',
      'on our windows: TimesNet @{tn.ETTm2.720.mse}, DLinear at $L = 336$ @{lin.dlinear.ETTm2.720.mse}']),
    ('Consequence',
     ['the claim holds for one look-back of the baseline only',
      'a fair table states and tunes the window of every row'])), 'small')

F('Project idea', L(
    ('Least squares against deep forecasters',
     ['OLS-N and RLinear in closed form against TSMixer, PatchTST and TimesNet',
      'ETT, Weather from its source, and one data set of your choice']),
    ('Doctoral extension',
     ['a test across many data sets with a correction for multiple comparisons',
      'or a regime-switching linear baseline with closed-form fits']),
    ('Data',
     ['ETT, the Jena weather archive (CC BY 4.0), ENTSO-E transparency data'])))

F('Key takeaways', L(
    ('Linear, NLinear, DLinear: one convex problem',
     ['solved in closed form by least squares, no seed needed']),
    ('Normalising the window is most of the gain',
     ['NLinear, RevIN and stationarisation remove the level of the window']),
    ('TSMixer and TimesNet replicate their tables',
     ['neither is significantly better than OLS-N in any cell']),
    ('Protocol choices move published rankings',
     ['look-back, drop-last, batch-dependent forecasts, sentinel codes, seeds']),
    ('A benchmark result needs an audit',
     ['the checklist of Section 7 and a test of every gap'])))

F('Checks (1/2)', L(
    ('Write DLinear as one matrix $A$',
     ['$A = W_s + (W_t - W_s) M$, with $M$ the moving-average matrix']),
    ('Why does OLS-N need no seed?',
     ['the least-squares problem has one solution, found by a linear solve']),
    ('What does RevIN use at the origin?',
     ['the mean and deviation of the observed window only'])), 'small')

F('Checks (2/2)', L(
    ('How many windows does drop-last remove?',
     ['$N \\bmod B$', 'ETTh1 at $H = 336$ with $B = 128$: @{w.drop.128.d}']),
    ('Why can TimesNet\'s score change with the batch?',
     ['its periods come from the amplitudes averaged over the batch']),
    ('Why are Weather scores flattered?',
     ['the $-9999$ codes inflate the training deviation of three variables'])), 'small')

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
    for c in ('aits_ch9_tsm_scores', 'aits_ch9_tnet_scores', 'aits_ch9_droplast', 'aits_ch9_ett_all',
              'aits_ch9_seeds', 'aits_ch9_example', 'aits_ch9_weather', 'aits_ch9_lookback'):
        if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'charts', c + '.pdf')):
            D.FR = [f.replace('{' + c + '.pdf}', '{example-image}') for f in D.FR]
D.references(bib(USED), per=12)
D.write(V)
