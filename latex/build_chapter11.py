r"""
build_chapter11.py -- Chapter 11 of AITS (lecture): time series foundation models II, the 2026 generation
(multivariate, covariates, scaling, fine-tuning)
==========================================================================================================
Every number @{key} comes from Quantlets/Ch_11/ch11_numbers.json (generate_all_charts.py) and
Quantlets/Ch_11/tsfm_models_numbers.json; none is typed by hand, except the facts of the cited papers and model cards
(published sizes, context lengths, licences), stated on the slide with their source.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter11_foundation_models_2026_generation.tex
Run:
  TORCHDYNAMO_DISABLE=1 OMP_NUM_THREADS=4 nice -n 15 python Quantlets/Ch_11/ch11_fm.py all   (forecasts, one cache per task)
  python3 Quantlets/Ch_11/tsfm_models.py && python3 Quantlets/Ch_11/generate_all_charts.py
  python3 latex/build_chapter11.py && python3 latex/aits_build.py compile 11
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo, TOKEN    # noqa: E402
import ch11_common as cc                                          # noqa: E402
from ch11_common import bib, load, date                           # noqa: E402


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
    'stevenson': ('ch11_stevenson.jpg', C + 'Stevenson_screen_exterior.JPG',
                  'Photo: author not stated (2005); public domain; Wikimedia Commons'),
    'jku': ('ch11_jku.jpg', C + 'Science_Park_4,_Johannes_Kepler_University_Linz_-_JKU.jpg',
            'Photo: Thomas Nordwest (2025); CC BY 4.0; Wikimedia Commons'),
    'datacentre': ('ch10_datacentre.jpg', C + 'BalticServers_data_center.jpg',
                   'Photo: BalticServers.com (2013); CC BY-SA 3.0; Wikimedia Commons'),
    'amazon': ('ch10_amazon.jpg', C + 'Amazon_Spheres_from_6th_Avenue,_April_2020.jpg',
               'Photo: SounderBruce (2020); CC BY-SA 4.0; Wikimedia Commons'),
    'google': ('ch9_google.jpg', C + 'Google\\%C2\\%B4s_Gradient_Canopy,_Mountain_View,_California_04.jpg',
               'Photo: GualdimG (2025); CC BY-SA 4.0; Wikimedia Commons'),
}


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.58', wr='0.38', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


D = Deck(11, 'lecture', refs=cc.refs())
TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# NUMBERS
# =============================================================================
N = load()
TM = load('tsfm_models_numbers.json')
V = Values()
P = V.put
NM = {'chronos2': 'Chronos-2', 'c3_tiny': 'Chronos-3 tiny', 'c3_mini': 'Chronos-3 mini',
      'c3_small': 'Chronos-3 small', 'c3_base': 'Chronos-3 base', 'timesfm3': 'TimesFM-3', 'tirex2': 'TiRex-2',
      't0gamma': 't0-gamma', 'ts_5m': 'Timestral 5M', 'ts_28m': 'Timestral 28M', 'ts_123m': 'Timestral 123M',
      'ts_209m': 'Timestral 209M', 'toto_4m': 'Toto 2.0 4M', 'toto_22m': 'Toto 2.0 22M',
      'toto_313m': 'Toto 2.0 313M', 'toto_1b': 'Toto 2.0 1B', 'tabpfn': 'TabPFN-TS', 'tabicl': 'TabICLv2',
      'bolt_base': 'Chronos-Bolt base', 'timesfm25': 'TimesFM 2.5', 'moirai2': 'Moirai 2.0',
      'snaive': 'seasonal naive', 'comb': 'the combination', 'ets': 'AutoETS', 'theta': 'AutoTheta',
      'arima': 'AutoARIMA', 'tso': 'operator forecast'}
COVM = ['chronos2', 'c3_small', 'c3_base', 'timesfm3', 'tirex2', 't0gamma', 'ts_123m', 'tabpfn', 'tabicl']


def g(*path):
    x = N
    for k in path:
        if not isinstance(x, dict) or str(k) not in x:
            return None
        x = x[str(k)]
    return x


def key(s):
    return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_')


def pv(k, p):
    """p-value with three decimals; below 0.0005 written as <0.001."""
    if p < 0.0005:
        V.raw(k, '$<$0.001')
    else:
        P(k, p, 3)


# ---- worked examples and catalogue
W = N['worked']
P('ga.w1', W['ga']['w'][0], 3)
P('ga.w2', W['ga']['w'][1], 3)
P('ga.w3', W['ga']['w'][2], 3)
P('ga.s1', W['ga']['scores'][0], 3)
P('ga.s2', W['ga']['scores'][1], 3)
P('ga.s3', W['ga']['scores'][2], 3)
P('ga.out', W['ga']['out'], 3)
for d in (768, 1024):
    r = W[f'lora_{d}']
    V.int(f'lora{d}.full', r['full'])
    V.int(f'lora{d}.lora', r['lora'])
    P(f'lora{d}.pct', 100 * r['share'], 1)
P('moe.pct', 100 * W['moe']['share'], 1)
FS = W['fev_skill']
for k, r in FS.items():
    P(f'fev.{key(k)}', r['skill'], 3)
for f in ('Chronos-3', 'Toto 2.0', 'Timestral'):
    P(f'fevslope.{key(f)}', W[f'fev_slope_{f}'], 3)
FR = TM['frontier']
V.int('cat.n', FR['n_models'])
V.int('cat.nall', TM['n_models'])
V.int('cat.nfront', len(FR['front']))
V.int('cat.nnc', len(FR['non_commercial']))
P('cat.best', FR['best']['skill'], 3)
P('cat.fast', FR['fastest_front']['skill'], 3)
P('cat.fast.t', FR['fastest_front']['time_s'], 0)
P('cat.best.t', FR['best']['time_s'] / 3600, 1)
P('cat.ens', FR['stat']['stat_ensemble']['skill'], 3)
P('cat.ens.t', FR['stat']['stat_ensemble']['time_s'] / 3600, 0)
for f, ks in TM['size'].items():
    for k, r in ks.items():
        P(f'size.{key(k)}', r['skill'], 3)

P('mem.ts5', 5.2e6 * 4 / 1e6, 0)        # sizes from the model pages (millions of parameters), 4 bytes each
P('mem.toto1b', 1041.0e6 * 4 / 1e9, 1)

# ---- licences
for i, r in enumerate(N['lic']):
    for f in ('model', 'org', 'params', 'licence', 'commercial', 'covariates', 'context'):
        V.raw(f'lic.{i}.{f}', r[f].replace('&', '\\&').replace('$', '\\$'))
    V.raw(f'lic.{i}.first', date(r['first']))
    V.raw(f'lic.{i}.fev', {True: 'yes', False: 'no', None: 'not listed'}[r['fev_commercial']])

# ---- covariates on the Romanian load
CV = g('cov')
if CV:
    for k, r in CV['R'].items():
        P(f'cv.{k}.mase', r['mase'], 3)
        if 'wql' in r:
            P(f'cv.{k}.wql', r['wql'], 4)
            P(f'cv.{k}.cov', r['cov80'], 2)
        if 'secs' in r:
            P(f'cv.{k}.secs', r['secs'], 1)
    for k in COVM:
        if f'{k}_C' in CV['R']:
            P(f'cv.{k}.gain', 100 * (1 - CV['R'][f'{k}_C']['mase'] / CV['R'][f'{k}_U']['mase']), 0)
    for k, r in CV['dm'].items():
        P(f'cdm.{k}.t', r['hln'], 2, sign=True)
        pv(f'cdm.{k}.p', r['p'])
    V.raw('cv.best', NM[CV['best_C'][:-2]])
    V.raw('cv.oldbest', NM[CV['old_best']])
    V.int('cv.n', CV['n_orig'])
    V.int('cv.ntso', CV['n_tso'])
    V.raw('cv.first', date(CV['first']))
    V.raw('cv.last', date(CV['last']))
    TBL = CV.get('tab') or {}
    if TBL:
        for k, r in TBL['R'].items():
            P(f'tb.{k}.mase', r['mase'], 3)
            if 'wql' in r:
                P(f'tb.{k}.wql', r['wql'], 4)
                P(f'tb.{k}.cov', r['cov80'], 2)
            if 'secs' in r:
                P(f'tb.{k}.secs', r['secs'], 1)
        for k, r in TBL['dm'].items():
            P(f'tbdm.{k}.t', r['hln'], 2, sign=True)
            pv(f'tbdm.{k}.p', r['p'])
        V.int('tb.n', TBL['n'])
        V.int('tb.step', TBL['step'])
    DY = CV['day']
    V.raw('day.date', date(DY['date']))
    V.raw('day.model', NM[DY['model']])
    for k in ('mae_U', 'mae_C', 'mae_tso'):
        P(f'day.{k}', DY[k], 0)
    for k, v in DY['mae_v'].items():
        P(f'day.mae_{k}', v, 0)
    DA = CV['data']
    P('dat.ctemp', DA['corr_temp_day'], 2)
    P('dat.cprice', DA['corr_price_hour'], 2)
    P('dat.cpriced', DA['corr_price_day'], 2)
    P('dat.tmin', DA['tmin'], 0)
    V.int('dat.ndays', DA['n_days'])
    for k, r in CV.get('ablation', {}).items():
        for v, x in r.items():
            P(f'ab.{k}.{v}', x, 3)
    sig = [k for k in COVM if f'{k}_CvU' in CV['dm'] and CV['dm'][f'{k}_CvU']['p'] < 0.05
           and CV['dm'][f'{k}_CvU']['hln'] < 0]
    gains = [100 * (1 - CV['R'][f'{k}_C']['mase'] / CV['R'][f'{k}_U']['mase']) for k in sig]
    P('cv.gmin', min(gains), 0)
    P('cv.gmax', max(gains), 0)
    pv('cv.pmax', max(CV['dm'][f'{k}_CvU']['p'] for k in sig))
    nsig = sum(1 for k in COVM if f'{k}_CvU' in CV['dm'] and CV['dm'][f'{k}_CvU']['p'] < 0.05
               and CV['dm'][f'{k}_CvU']['hln'] < 0)
    V.int('cv.nsig', nsig)
    V.int('cv.nmod', sum(1 for k in COVM if f'{k}_CvU' in CV['dm']))

# ---- EPF
EP = g('epf')
if EP:
    for m in ('FR', 'BE'):
        P(f'rep.{m}', EP['replication']['ours'][m], 3)
        P(f'rep.pub.{m}', EP['replication']['pub_lear'][m], 3)
        P(f'rep.dnn.{m}', EP['replication']['pub_dnn'][m], 3)
        P(f'rep.diff.{m}', EP['replication']['diff_pct'][m], 1)
    V.int('rep.n', EP['replication']['n_days'])
    V.int('epf.n', EP['n_test'])
    for lab, r in EP['R'].items():
        for f in ('mae', 'mae_FR', 'mae_BE'):
            P(f'epf.{key(lab)}.{f}', r[f], 2)
    P('epf.gain.c2', EP['gain_c2_lear'], 0)
    P('epf.gain.c3j', EP['gain_c3j_lear'], 0)
    for k, r in EP['joint'].items():
        P(f'jo.{key(k)}.chg', r['change'], 1, sign=True)
        pv(f'jo.{key(k)}.p', r['p'])
    for k, r in EP['dm'].items():
        a, b = k.split('|')
        pv(f'edm.{key(a)}.{key(b)}', r['p_one'])

# ---- seven series, scaling and cost
SR = g('ser')
if SR:
    for k, r in SR['agg'].items():
        P(f'agg.{k}.mase', r['mase'], 3)
        P(f'agg.{k}.wql', r['wql'], 3)
    for k, r in SR['slopes'].items():
        P(f'sl.{key(k)}', r['b'], 3, sign=True)
        P(f'sl.{key(k)}.f', r['factor10'], 3)
if SR:
    NEWM = [k for k in SR['agg'] if k in NM and k not in ('snaive', 'comb', 'ets', 'theta', 'arima', 'bolt_base',
                                                          'timesfm25', 'moirai2') and not k.startswith('bolt')]
    bw = min(NEWM, key=lambda k: SR['agg'][k]['wql'])
    bm = min(NEWM, key=lambda k: SR['agg'][k]['mase'])
    V.raw('ser.bestw', NM[bw])
    P('ser.bestw.v', SR['agg'][bw]['wql'], 3)
    V.raw('ser.bestm', NM[bm])
    P('ser.bestm.v', SR['agg'][bm]['mase'], 3)
CO = g('cost')
if CO:
    for k, v in CO['ms'].items():
        P(f'ms.{k}', v, 0 if v >= 10 else 1)
    V.raw('cost.front', ', '.join(NM[k] for k in CO['front']))
    _h = (len(CO['front']) + 1) // 2                                   # two lines on the slides
    V.raw('cost.front1', ', '.join(NM[k] for k in CO['front'][:_h]))
    V.raw('cost.front2', ', '.join(NM[k] for k in CO['front'][_h:]))
    V.raw('cost.fastest', NM[CO['fastest']])
    V.raw('cost.slowest', NM[CO['slowest']])
    P('cost.ratio', CO['ratio'], 0)

# ---- fine-tuning
FT = g('ft')
if FT:
    for k, r in FT['R'].items():
        P(f'ft.{k}.mase', r['mase'], 3)
        P(f'ft.{k}.wql', r['wql'], 4)
        P(f'ft.{k}.cov', r['cov80'], 2)
    for k, r in FT['info'].items():
        P(f'ft.{k}.min', r['secs_fit'] / 60, 0)
        V.int(f'ft.{k}.np', r['n_trainable'])
        V.int(f'ft.{k}.nobs', r['n_train_obs'])
    for k, r in FT['dm'].items():
        P(f'ftdm.{k}.t', r['hln'], 2, sign=True)
        pv(f'ftdm.{k}.p', r['p'])

# =============================================================================
# OPENING
# =============================================================================
F("Today's question", L(
    ('\\textbf{Question}: what do the 2026 models add?',
     ['Chapter 10: one series in, its forecast out, no training',
      'the 2026 releases read covariates and several series at once']),
    ('Answer of this chapter',
     ['covariates cut the error of most models on the Romanian load',
      'the best one is not separated from the operator\'s forecast by a test',
      'size helps inside a family, and the gain flattens']),
    ('Every number comes from code on real data',
     ['official weights, pinned revisions, the protocol of Chapter 10'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.75cm, minimum height=0.86cm}]
\node[box] (a) {\textbf{1. The 2026}\\releases};
\node[box, right=of a] (b) {\textbf{2. Covariates}\\architectures};
\node[box, right=of b, fill=IDAred!10, draw=IDAred] (c) {\textbf{3. Case}\\Romanian load};
\node[box, right=of c, fill=IDAred!10, draw=IDAred] (d) {\textbf{4. Case}\\prices};
\node[box, right=of d] (e) {\textbf{5. Scaling}\\laws, experts};
\node[box, below=0.38cm of a] (f) {\textbf{6. Small}\\and fast};
\node[box, right=of f] (g) {\textbf{7. Tabular}\\models};
\node[box, right=of g] (h) {\textbf{8. Fine-tuning}\\LoRA};
\node[box, right=of h] (i) {\textbf{9. Licences}\\and cost};
\node[box, right=of i] (j) {\textbf{10. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, f/g, g/h, h/i, i/j} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\draw[-{Latex}, thick, MainBlue] (e.south) |- ++(0,-0.19) -| (f.north);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('Six 2026 families in detail',
     ['Chronos-2 and Chronos-3, TimesFM-3, TiRex-2, t0, Toto 2.0, Timestral']),
    ('Two case studies with covariates',
     ['Romanian load with weather, price and calendar',
      'the French and Belgian price benchmark of \\refLago']),
    ('Three questions of practice',
     ['size, fine-tuning, licence'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Foundation models (Chapter 10)',
     ['pretraining, zero-shot use, tokens and patches',
      'Chronos, TimesFM, Moirai, the overlap of corpora and test series']),
    ('Attention (Chapter 8)',
     ['scaled dot-product attention, encoder and decoder stacks',
      'channel independence of PatchTST']),
    ('Recurrent networks (Chapter 6)',
     ['the long short-term memory (LSTM) cell and its gates'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Scores and tests (Chapters 1 and 4)',
     ['mean absolute scaled error (MASE), weighted quantile loss (WQL)',
      'Diebold--Mariano (DM) tests with the small-sample correction']),
    ('Regularised regression (Chapter 3)',
     ['the Lasso, its penalty and the choice of the penalty weight']),
    ('Electricity data (Chapters 1 and 10)',
     ['Romanian load from the transmission system operator (TSO)',
      'the 73 rolling origins of Chapter 10'])), 'small')

F('Learning outcomes', L(
    ('Classify covariates by what is known when',
     ['past-only, known-future and static covariates']),
    ('Explain variate and group attention',
     ['how one network mixes the series of a group']),
    ('Run a covariate forecast without leakage',
     ['issue time, information set, realised against forecast weather']),
    ('Read a scaling curve',
     ['power laws, mixture of experts (MoE), the limits of size']),
    ('Fine-tune with low-rank adaptation (LoRA)',
     ['and test the gain against the zero-shot model']),
    ('Audit the licence of a model',
     ['commercial use, revenue caps, attribution'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.9cm}' + TB + 'p{4.1cm}' + TB + 'p{2.5cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['Romanian load (hourly) and the TSO day-ahead load forecast & ENTSO-E transparency data through Energy-Charts & covariate case',
     'Romanian day-ahead price (hourly) & ENTSO-E transparency data through Energy-Charts & covariate case',
     'Hourly 2 m temperature of seven Romanian cities & ERA5 (\\refHersbach) via \\refOpenMeteo & covariate case',
     'French and Belgian day-ahead prices, load and generation forecasts, 2011--2016 & \\refLago & price case',
     'The seven series of Chapter 10 & Chapter 10 & scaling, cost',
     'fev-bench results of 100 tasks, @{cat.nall} submissions & \\refShchur & catalogue, scaling'],
    size='scriptsize') + L(
    ('Weights from the official repositories',
     ['Hugging Face repositories of the authors, revisions fixed in the Quantlets'])), 'small')

chart('Covariates and the 2026 models on the Romanian load', 'aits_ch11_cov_gain', 'AITS_ch11_covariates', [
    ('MASE over @{cv.n} origins, 24 hours ahead',
     ['light bars: the load alone, dark bars: with temperature, price and holiday',
      'red line: the TSO forecast, green line: the best model of Chapter 10'])],
    h='0.55\\textheight')

interp('the opening comparison', [
    ('Covariates help most models',
     ['@{cv.best}: MASE @{cv.c3_base_U.mase} without, @{cv.c3_base_C.mase} with covariates',
      'Chronos-2: @{cv.chronos2_U.mase} and @{cv.chronos2_C.mase}']),
    ('The best model and the operator forecast',
     ['TSO forecast: MASE @{cv.tso.mase}',
      'difference not significant: $p = $ @{cdm.c3_base_C_vTSO.p}']),
    ('Questions behind this picture',
     ['which covariate carries the gain?',
      'was the temperature known when the forecast was issued?'])])

# =============================================================================
# 1. THE 2026 LANDSCAPE
# =============================================================================
D.section('The 2026 releases')

pframe('Changes since Chapter 10', [
    ('Chapter 10: univariate zero-shot models',
     ['Chronos-Bolt, TimesFM 2.5, Moirai 2.0',
      'one target series, no covariates in the main use']),
    ('2026: three directions',
     ['covariates and several series in one forward pass',
      'larger models and mixtures of experts',
      'very small models for processors without accelerators']),
    ('And more models than one can test',
     ['fev-bench lists @{cat.nall} submissions on 100 tasks'])],
    'datacentre', 'Server racks in a data centre', h='0.42\\textheight')

F('Releases covered in this chapter', table(
    TB + 'p{2.2cm}' + TB + 'p{2.6cm}' + TB + 'p{2.3cm}' + TB + 'p{1.6cm}' + TB + 'p{2.9cm}',
    '\\textbf{Model} & \\textbf{Developer} & \\textbf{Weights since} & \\textbf{Size (M)} & \\textbf{Licence}',
    [f'@{{lic.{i}.model}} & @{{lic.{i}.org}} & @{{lic.{i}.first}} & @{{lic.{i}.params}} & @{{lic.{i}.licence}}'
     for i in range(len(N['lic']))],
    size='tiny') + L(
    ('Sizes: millions of parameters, model pages',
     ['dates: first upload of the weights to Hugging Face'])), 'small')

F('Kinds of covariates', L(
    ('Past-only covariates',
     ['observed up to the issue time, unknown afterwards',
      'example: the realised price of yesterday, the measured wind']),
    ('Known-future covariates',
     ['known for the whole horizon when the forecast is issued',
      'example: calendar, holidays, a day-ahead price cleared before the issue time']),
    ('Static covariates',
     ['one value per series: country, type of consumer']),
    ('The question for every covariate',
     ['what was known at the issue time, not what is known today'])), 'small')

F('The forecasting problem with covariates', L(
    ('Quantile forecast at the origin $T$',
     [Eq(r'\hat q_\tau(y_{T+h}) = f_\theta\left(y_{T-L+1:T},\; \mathbf{x}^{\mathrm{p}}_{T-L+1:T},\; \mathbf{x}^{\mathrm{f}}_{T-L+1:T+H},\; \mathbf{s};\; h, \tau\right)'),
      '$y_{T-L+1:T}$: the last $L$ values of the target',
      '$\\mathbf{x}^{\\mathrm{p}}$: past-only covariates, observed up to $T$',
      '$\\mathbf{x}^{\\mathrm{f}}$: known-future covariates, known up to $T + H$',
      '$\\mathbf{s}$: static covariates, $h = 1, \\dots, H$, $\\tau$: quantile level']),
    ('Zero-shot',
     ['$\\theta$ is fixed: the model learns the link to the covariates in context'])), 'small')

F('Multivariate targets and covariates', L(
    ('A multivariate target',
     ['several series forecast jointly: French and Belgian prices',
      'each target may inform the others']),
    ('Covariates',
     ['inputs that are not forecast: temperature, calendar, a price']),
    ('One mechanism for both in 2026',
     ['a group of series in one forward pass',
      'targets and covariates are rows of the group, marked by their role']),
    ('Chapter 10 models',
     ['one series per call: no information flows across series'])), 'small')

F('The fev-bench skill score', L(
    ('Scaled quantile loss of a model on a task',
     ['\\refShchur: 100 tasks, many with covariates, rolling windows',
      'relative to the seasonal naive forecast on the same task']),
    ('Skill score over the tasks',
     [Eq(r'S_m = 1 - \exp\left(\frac{1}{K}\sum_{k=1}^{K} \log \frac{\min\{\max\{\mathrm{SQL}_{m,k},\, \ell\},\, u\}}{\mathrm{SQL}_{\mathrm{SN},k}}\right)'),
      '$\\mathrm{SQL}_{m,k}$: scaled quantile loss of model $m$ on task $k$, $K = 100$',
      '$\\ell, u$: clipping bounds of the ratio, SN: seasonal naive']),
    ('Reading', ['$S_m = 0.5$: geometric-mean loss half that of the seasonal naive'])), 'small')

chart('The fev-bench cost and accuracy front', 'aits_ch11_cat_frontier', 'AITS_ch11_catalogue', [
    ('@{cat.n} pretrained models, 100 tasks',
     ['times measured by each submitter on its own hardware: an order of magnitude'])],
    h='0.7\\textheight')

interp('the fev-bench front', [
    ('@{cat.nfront} models are on the front',
     ['fastest on the front: TimeH2O tiny, skill @{cat.fast} in @{cat.fast.t} seconds',
      'best: Chronos-3 large, skill @{cat.best} in @{cat.best.t} hours']),
    ('The statistical ensemble',
     ['skill @{cat.ens} in about @{cat.ens.t} hours of model fitting']),
    ('Licences on the front',
     ['@{cat.nnc} of @{cat.n} models are flagged non-commercial in the fev-bench files',
      'Section 9 checks these flags against the licence texts'])])

recap('the 2026 releases', [
    ('Covariates and groups of series', []),
    ('Sizes from 4 million to 8 billion', []),
    ('Covariates: past-only, known-future, static', []),
    ('fev-bench as the common yardstick', [])])

# =============================================================================
# 2. COVARIATES AND MULTIVARIATE ARCHITECTURES
# =============================================================================
D.section('Covariates and multivariate architectures')

F('Time attention and variate attention', L(
    ('A group of $V$ series cut into $P$ patches',
     ['token $\\mathbf{h}_{v,p} \\in \\mathbb{R}^d$: series $v$, patch $p$']),
    ('Time attention: within one series',
     [Eq(r'\mathbf{h}_{v,\cdot} \leftarrow \mathrm{Attn}\left(\mathbf{h}_{v,\cdot} W_Q,\; \mathbf{h}_{v,\cdot} W_K,\; \mathbf{h}_{v,\cdot} W_V\right)'),
      'every patch of series $v$ attends to the other patches of $v$']),
    ('Variate attention: across series at one patch',
     [Eq(r'\mathbf{h}_{\cdot,p} \leftarrow \mathrm{Attn}\left(\mathbf{h}_{\cdot,p} W_Q,\; \mathbf{h}_{\cdot,p} W_K,\; \mathbf{h}_{\cdot,p} W_V\right)'),
      'every series attends to the others at the same time step']),
    ('Layers alternate the two',
     ['cost $O(V P^2 + P V^2)$ instead of $O(V^2 P^2)$ for full attention'])), 'footnotesize')

F('Group attention of Chronos-2', L(
    ('Attention restricted to a group',
     ['\\refAnsariB, Section 3', Eq(r'\alpha_{ij} = \frac{\exp\left(\mathbf{q}_i^\top \mathbf{k}_j / \sqrt{d_k} + M_{ij}\right)}{\sum_{l} \exp\left(\mathbf{q}_i^\top \mathbf{k}_l / \sqrt{d_k} + M_{il}\right)},\qquad M_{ij} = \begin{cases} 0 & g(i) = g(j) \\ -\infty & \text{otherwise}\end{cases}'),
      '$i, j$: series at the same patch, $g(i)$: group of series $i$',
      '$\\mathbf{q}_i, \\mathbf{k}_j$: query and key vectors, $d_k$: their dimension']),
    ('What a group is',
     ['one target with its covariates, or several related targets',
      'series of different groups in one batch do not interact']),
    ('Covariates enter as extra rows',
     ['known-future rows carry values over the horizon, targets do not'])), 'footnotesize')

F('Group attention by hand', L(
    ('One query, three keys at the same patch',
     ['rows: load (target), temperature, price, $d_k = 2$',
      '$\\mathbf{q} = (1, 0.5)$, keys $(1, 0)$, $(0.8, 0.6)$, $(-0.2, 1)$']),
    ('Scores and weights',
     [Eq(r'\mathbf{q}^\top \mathbf{k}_j / \sqrt{2} = (@{ga.s1},\; @{ga.s2},\; @{ga.s3}) \;\Rightarrow\; \boldsymbol\alpha = (@{ga.w1},\; @{ga.w2},\; @{ga.w3})'),
      'the softmax of the scores, the weights sum to one']),
    ('Output for the load row',
     ['values $(2, -1, 0.5)$: output $\\sum_j \\alpha_j v_j = $ @{ga.out}',
      'the temperature row pulls the load token towards its value'])), 'small')

F('Training Chronos-2 for groups', L(
    ('Data with real covariates are scarce',
     ['\\refAnsariB: multivariate synthetic series added to the corpus',
      'univariate series combined into groups with induced dependence']),
    ('Objective: the quantile loss',
     [Eq(r'\ell_\tau(y, \hat q) = \left(\mathbb{1}\{y < \hat q\} - \tau\right)(\hat q - y)'),
      'summed over 21 quantile levels and the horizon']),
    ('Size and context',
     ['120 million parameters, context up to 8,192 (model card)']),
    ('Use without groups',
     ['a group of one series: a univariate zero-shot model'])), 'small')

pframe('Chronos-3', [
    ('Released 27 November 2026',
     ['five sizes, 25 million to 1.5 billion (\\refAmazonCard)',
      'Apache 2.0, no paper yet: \\refAmazonBlog']),
    ('Encoder-only with group attention',
     ['context up to 32,768 time steps',
      'covariates and multivariate targets as in Chronos-2']),
    ('Training cut-off 15 January 2025',
     ['fev-bench and TIME test windows removed from the corpus'])],
    'amazon', 'The Spheres, Amazon headquarters, Seattle', h='0.42\\textheight')

F('Chronos-3: non-crossing quantiles', L(
    ('103 quantile levels from one head',
     [Eq(r'\hat q_{\tau_1} = a,\qquad \hat q_{\tau_k} = \hat q_{\tau_{k-1}} + \mathrm{softplus}(b_k),\quad k = 2, \dots, 103'),
      '$a, b_k$: outputs of the head, $\\mathrm{softplus}(b) = \\log(1 + e^b) > 0$',
      'increments are positive, so $\\hat q_{\\tau_1} < \\hat q_{\\tau_2} < \\dots$ always']),
    ('Why it matters',
     ['Chapter 4: crossing quantiles need sorting after the fact',
      'here the order holds by construction (model card)']),
    ('In our runs',
     ['nine of the 103 levels are read: 0.1, 0.2, \\dots, 0.9'])), 'small')

F('Chronos-3: aggregates and text', L(
    ('An aggregation head',
     ['forecasts of the sum, the maximum or the minimum over the horizon',
      'example: the daily peak load, not only the 24 hourly loads']),
    ('Why not sum the hourly quantiles?',
     [Eq(r'q_\tau\Big(\sum_{h=1}^{H} y_{T+h}\Big) \ne \sum_{h=1}^{H} q_\tau(y_{T+h})\quad\text{in general}'),
      'equality holds for the median of a sum only in special cases']),
    ('Text steering',
     ['a short text, such as a planned outage, conditions the forecast',
      'described on the model card, not evaluated here'])), 'small')

pframe('TimesFM-3', [
    ('Released August 2026',
     ['331 million parameters (\\refGoogleCard)',
      'TimesFM Non-Commercial License v1.0']),
    ('Covariates in the network',
     ['past-only and past-and-future covariates',
      'variate attention between the target and the covariates']),
    ('Training data',
     ['over one trillion time points (\\refGoogleBlog)',
      'nine output quantiles'])],
    'google', 'Gradient Canopy, Google, Mountain View', h='0.42\\textheight')

F('Use of TimesFM-3', L(
    ('Input of one call',
     ['target context and a matrix of covariates of length $L + H$',
      'past-only covariates given over the context only']),
    ('Chapter 10 used TimesFM 2.5',
     ['covariates through an external linear regression on the residuals',
      'TimesFM-3 learns the link inside the network']),
    ('Non-commercial weights',
     ['research and teaching: allowed', 'a production forecast for a company: not allowed'])), 'small')

pframe('TiRex-2: a recurrent model', [
    ('\\refPodest, 1 July 2026',
     ['successor of TiRex (\\refAuer), xLSTM backbone (\\refBeck)',
      '38.4 million univariate and 44.1 million multivariate parameters']),
    ('Apache 2.0',
     ['TiRex had a revenue-capped community licence']),
    ('Covariates through a variate mixer',
     ['past and known-future covariates, multivariate targets'])],
    'jku', 'Science Park 4, Johannes Kepler University Linz', h='0.42\\textheight')

F('The sLSTM cell of xLSTM', L(
    ('Exponential gates and a normaliser',
     ['\\refBeck, Section 2.2', Eq(r'c_t = f_t\, c_{t-1} + i_t\, z_t,\qquad n_t = f_t\, n_{t-1} + i_t,\qquad h_t = o_t\, \frac{c_t}{n_t}'),
      '$c_t$: cell state, $n_t$: normaliser state, $h_t$: hidden state',
      '$z_t$: cell input, $i_t = \\exp(\\tilde i_t)$, $f_t$: input and forget gates, $o_t$: output gate']),
    ('Why recurrence for forecasting',
     ['state tracking over long contexts, cost linear in the length',
      'the forecast continues the state: streaming use (\\refPodest)']),
    ('Multivariate extension',
     ['a variate mixer with asymmetric group attention between the series'])), 'footnotesize')

F('t0-gamma', L(
    ('The Forecasting Company, October 2026',
     ['256 million parameters, Apache 2.0 (\\refTFC)',
      'the t0 report describes the earlier alpha and beta (\\refMeyer)']),
    ('Architecture',
     ['layers alternate time attention and variate attention',
      'known-future covariates over the horizon']),
    ('fev-bench skill',
     ['t0-gamma @{fev.t0_gamma}, t0-beta @{fev.t0_beta}'])), 'small')

F('Timestral and Toto 2.0', L(
    ('Timestral, Mistral AI, October 2026',
     ['four sizes, 5 to 209 million, context 32,768 (\\refMistral)',
      'covariates, Modified MIT licence with a revenue cap']),
    ('Toto 2.0, Datadog, April 2026',
     ['\\refKhwaja: sizes from 4 million to 2.5 billion',
      'multivariate targets, no exogenous covariates',
      'pretrained on internal observability data and synthetic series']),
    ('Both publish a family of sizes',
     ['scaling inside a family: Section 5'])), 'small')

F('Covariate handling of the 2026 models', table(
    TB + 'p{2.2cm}' + TB + 'p{3.2cm}' + TB + 'p{3.0cm}' + TB + 'p{2.8cm}',
    '\\textbf{Model} & \\textbf{Mixing across series} & \\textbf{Covariates} & \\textbf{Backbone}',
    ['Chronos-2 & group attention & past, known future & encoder',
     'Chronos-3 & group attention & past, known future & encoder',
     'TimesFM-3 & variate attention & past, past and future & Transformer',
     'TiRex-2 & asymmetric group attention & past, known future & xLSTM',
     't0-gamma & variate attention & known future & Transformer',
     'Timestral & not stated in detail & past, known future & Transformer'],
    size='scriptsize') + L(
    ('Sources: papers and model cards',
     ['\\refAnsariB, \\refAmazonCard, \\refGoogleCard',
      '\\refPodest, \\refMeyer, \\refMistral'])), 'small')

qa([('A model has variate attention',
     ['You give it the load and tomorrow\'s realised temperature.',
      'Is the forecast leak-free?'])],
   [('Not as a forecast issued today',
     ['the realised temperature of tomorrow is unknown at the issue time',
      'a weather forecast would be the honest input']),
    ('What the result measures',
     ['an upper bound: the value of perfect weather information'])])

recap('covariates and architectures', [
    ('Time and variate attention alternate', []),
    ('Groups bound who sees whom', []),
    ('Chronos-3: 103 non-crossing quantiles', []),
    ('TiRex-2: a recurrent alternative', [])])

# =============================================================================
# 3. CASE: ROMANIAN LOAD WITH COVARIATES
# =============================================================================
D.section('Case study: Romanian load with covariates')

pframe('Design of the case study', [
    ('Target: Romanian hourly load',
     ['@{cv.n} origins every five days, @{cv.first} to @{cv.last}',
      'the origins and context of Chapter 10, 24 hours ahead']),
    ('Three covariates over context and horizon',
     ['mean 2 m temperature of seven cities (ERA5)',
      'Romanian day-ahead price', 'public holiday indicator']),
    ('Each model run twice',
     ['without and with covariates, same context of 2,048 hours'])],
    'stevenson', 'A Stevenson screen for air temperature', h='0.45\\textheight')

F('Information available at the issue time', L(
    ('Issue time: midnight before the target day',
     ['context: load up to the origin, 2,048 hours']),
    ('Holiday indicator',
     ['the calendar: known years ahead']),
    ('Day-ahead price',
     ['cleared at noon on the day before delivery',
      'the price of every target hour is known at the issue time']),
    ('Temperature',
     ['ERA5 reanalysis: values known after the fact',
      'a forecaster would use a weather forecast instead',
      'the gain from temperature is an upper bound']),
    ('No other leak',
     ['every covariate ends at the horizon, the load at the origin'])), 'small')

chart('The covariates and the load', 'aits_ch11_cov_data', 'AITS_ch11_covariates', [
    ('Daily means, @{dat.ndays} days of 2025 and 2026',
     ['left: temperature, with a quadratic fit', 'right: the day-ahead price'])],
    h='0.52\\textheight')

interp('the covariates', [
    ('Temperature: a U-shaped link',
     ['heating in winter and cooling in summer',
      'the fitted minimum of the load near @{dat.tmin} degrees Celsius',
      'correlation of daily means: @{dat.ctemp}']),
    ('Price: a weaker link',
     ['hourly correlation @{dat.cprice}, mostly the daily cycle of both',
      'daily means: @{dat.cpriced}']),
    ('Neither is linear',
     ['a pretrained model must learn the link from the context alone'])])

F('Scores of the models', table(
    'lrrrrrr', '& \\multicolumn{3}{c}{\\textbf{Load only}} & \\multicolumn{3}{c}{\\textbf{With covariates}} \\\\ \\textbf{Model} & MASE & WQL & Cover & MASE & WQL & Cover',
    [f'{NM[k]} & @{{cv.{k}_U.mase}} & @{{cv.{k}_U.wql}} & @{{cv.{k}_U.cov}} & @{{cv.{k}_C.mase}} & @{{cv.{k}_C.wql}} & @{{cv.{k}_C.cov}}'
     for k in COVM if CV and f'{k}_C' in CV['R']] +
    ['TSO forecast & & & & @{cv.tso.mase} & & ',
     'Moirai 2.0 (Ch.\\ 10) & @{cv.moirai2.mase} & @{cv.moirai2.wql} & @{cv.moirai2.cov} & & & ',
     'Seasonal naive & @{cv.snaive.mase} & @{cv.snaive.wql} & @{cv.snaive.cov} & & & '],
    size='scriptsize') + L(
    ('@{cv.n} origins, 24 hours, nine quantiles',
     ['Cover: share of actual loads inside the 10\\%--90\\% band, nominal 0.80'])), 'small')

F('Tests of the covariate gain', table(
    'lrrr', '\\textbf{Model} & \\textbf{Reduction in MASE (\\%)} & \\textbf{DM statistic} & \\textbf{$p$-value}',
    [f'{NM[k]} & @{{cv.{k}.gain}} & @{{cdm.{k}_CvU.t}} & @{{cdm.{k}_CvU.p}}'
     for k in COVM if CV and f'{k}_CvU' in CV['dm']],
    size='scriptsize') + L(
    ('Loss differential: MASE with minus without',
     [Eq(r'd_o = \mathrm{MASE}^{\mathrm{C}}_o - \mathrm{MASE}^{\mathrm{U}}_o,\qquad H_0:\ \mathbb{E}[d_o] = 0'),
      '$o$: origin, origins five days apart: no overlap of the 24-hour windows',
      'HLN-corrected DM statistic (\\refHLN), Student $t$ with $@{cv.n} - 1$ degrees of freedom']),
    ('Gain significant for @{cv.nsig} of @{cv.nmod} models', [])), 'footnotesize')

interp('the covariate gain', [
    ('Chronos-2, Chronos-3, TimesFM-3, Timestral',
     ['MASE falls by @{cv.gmin} to @{cv.gmax} per cent',
      'largest $p$-value among them: @{cv.pmax}']),
    ('t0-gamma and TiRex-2 do not gain',
     ['t0-gamma: @{cv.t0gamma_U.mase} and @{cv.t0gamma_C.mase}, $p = $ @{cdm.t0gamma_CvU.p}',
      'TiRex-2: @{cv.tirex2_U.mase} and @{cv.tirex2_C.mase}, $p = $ @{cdm.tirex2_CvU.p}']),
    ('Covariate support is not covariate use',
     ['the interface accepts covariates, the network may ignore them',
      'test every model on the data at hand'])])

chart('Contribution of each covariate', 'aits_ch11_cov_ablation', 'AITS_ch11_covariates', [
    ('MASE with nested sets of covariates',
     ['Chronos-2 and Chronos-3 base, the same @{cv.n} origins'])],
    h='0.52\\textheight')

interp('the ablation', [
    ('Temperature carries most of the gain',
     ['Chronos-3 base: holiday @{ab.c3_base.H}, temperature and holiday @{ab.c3_base.T}',
      'Chronos-2: holiday @{ab.chronos2.H}, temperature and holiday @{ab.chronos2.T}']),
    ('Price adds little once temperature is in',
     ['Chronos-3 base: all three @{ab.c3_base.C}, Chronos-2: @{ab.chronos2.C}']),
    ('The holiday indicator alone',
     ['few holidays among @{cv.n} origins: a small average effect']),
    ('Recall the caveat',
     ['temperature is realised: the gain is an upper bound'])])

chart('Example day with and without covariates', 'aits_ch11_cov_day', 'AITS_ch11_covariates', [
    ('Origin with the largest gain: @{day.date}',
     ['@{day.model}, 72 hours of context shown, 2,048 used'])],
    h='0.5\\textheight')

interp('the example day', [
    ('Without covariates the model copies a dip',
     ['the previous day had a low midday load',
      'mean absolute error @{day.mae_U} MW']),
    ('With covariates the dip is not repeated',
     ['mean absolute error @{day.mae_C} MW, TSO forecast @{day.mae_tso} MW',
      'temperature and holiday only: @{day.mae_T} MW, price and holiday: @{day.mae_P} MW']),
    ('One day is an illustration',
     ['the evidence is the test over @{cv.n} origins'])])

F('Comparison with the operator and with Chapter 10', L(
    ('The TSO day-ahead forecast',
     ['published by the operator before the day, MASE @{cv.tso.mase}',
      '@{day.model} with covariates: @{cv.c3_base_C.mase}, $p = $ @{cdm.c3_base_C_vTSO.p}',
      'without covariates: @{cv.c3_base_U.mase}, $p = $ @{cdm.c3_base_U_vTSO.p}']),
    ('The best model of Chapter 10',
     ['@{cv.oldbest}: MASE @{cv.moirai2.mase}, load only',
      'Chronos-3 base with covariates is better, $p = $ @{cdm.c3_base_C_vOld.p}',
      'Chronos-3 base without covariates: @{cv.c3_base_U.mase}']),
    ('What remains',
     ['the operator uses weather forecasts, not realised weather'])), 'small')

F('Speed of the covariate forecasts', table(
    'lrr', '\\textbf{Model} & \\textbf{Seconds, load only} & \\textbf{Seconds, with covariates}',
    [f'{NM[k]} & @{{cv.{k}_U.secs}} & @{{cv.{k}_C.secs}}' for k in COVM if CV and f'{k}_C' in CV['R']
     and 'secs' in CV['R'][f'{k}_C']],
    size='scriptsize') + L(
    ('All @{cv.n} origins on one laptop processor',
     ['four threads, batches of 16 forecasts, model loading excluded',
      'covariates add rows to the group: more tokens per forecast'])), 'small')

qa([('A colleague adds tomorrow\'s realised temperature',
     ['and reports the model ``beats the operator\'\'.',
      'What do you answer?'])],
   [('The comparison is not fair',
     ['the operator forecast used a weather forecast',
      'here the difference is not even significant']),
    ('What a fair test needs',
     ['the weather forecast available at the issue time',
      'archived numerical weather forecasts for each origin'])])

recap('the Romanian load case', [
    ('Covariates cut the MASE of @{cv.nsig} of @{cv.nmod} models', []),
    ('Temperature carries most of the gain', []),
    ('No significant gap to the TSO forecast', []),
    ('Realised temperature: an upper bound', [])])

# =============================================================================
# 4. CASE: DAY-AHEAD PRICES OF FRANCE AND BELGIUM
# =============================================================================
D.section('Case study: day-ahead prices of France and Belgium')

F('The open benchmark of Lago et al.', L(
    ('\\refLago: an open price benchmark',
     ['five markets, six years of hourly prices each',
      'France and Belgium: 9 January 2011 to 31 December 2016']),
    ('Covariates in the data',
     ['day-ahead forecasts of the French load and generation',
      'the same French forecasts are used for Belgium']),
    ('Test period of the paper',
     ['4 January 2015 to 31 December 2016, @{rep.n} days',
      'forecasts for the 24 hours of the next day']),
    ('Here', ['2015 selects the context, 2016 tests all models'])), 'small')

F('The LEAR benchmark', L(
    ('Lasso estimated autoregression, one per hour',
     ['\\refLago, Section 4, after \\refUniejewski',
      Eq(r'\hat\beta_h = \arg\min_\beta\ \sum_{d} \left(\tilde p_{d,h} - \mathbf{x}_d^\top \beta\right)^2 + \lambda_h \lVert\beta\rVert_1'),
      '$\\tilde p_{d,h}$: price of day $d$, hour $h$, after the asinh transform',
      '$\\mathbf{x}_d$: prices of days $d{-}1, d{-}2, d{-}3, d{-}7$, covariates, weekday',
      '$\\lambda_h$: chosen by the Akaike criterion, Lasso of \\refTibshirani']),
    ('Variance stabilisation',
     [Eq(r'\tilde p = \operatorname{asinh}\left(\frac{p - \operatorname{med}(p)}{\operatorname{MAD}(p)}\right)'),
      'MAD: median absolute deviation, both on the calibration window']),
    ('Ensemble of four windows', ['56, 84, 1,092 and 1,456 days, averaged'])), 'footnotesize')

F('Replication of LEAR', table(
    'lrrr', '\\textbf{Market} & \\textbf{Our LEAR} & \\textbf{Published LEAR} & \\textbf{Published DNN}',
    ['France & @{rep.FR} & @{rep.pub.FR} & @{rep.dnn.FR}',
     'Belgium & @{rep.BE} & @{rep.pub.BE} & @{rep.dnn.BE}'],
    size='scriptsize') + L(
    ('Mean absolute error, EUR/MWh, @{rep.n} test days',
     ['published values: \\refLago, Table 3', 'DNN: their deep neural network ensemble']),
    ('Differences',
     ['France @{rep.diff.FR}\\%, Belgium @{rep.diff.BE}\\% above the published LEAR',
      'our Lasso path uses the current scikit-learn release']),
    ('Close enough to serve as the benchmark', [])), 'small')

F('Foundation models on the price benchmark', L(
    ('Univariate and covariate runs',
     ['TimesFM 2.5: the price alone',
      'Chronos-2 and Chronos-3 base: both forecasts, their difference, holidays']),
    ('Separate and joint targets',
     ['separate: one market per group', 'joint: both prices as one multivariate target']),
    ('Context length chosen on 2015',
     ['2,048 or 8,192 hours, the better one on 2015 kept for 2016']),
    ('Chronos-3 settings',
     ['no sharing across groups of a batch: cross learning switched off',
      'negative prices allowed: no clipping at zero'])), 'small')

chart('Price forecasts in 2016', 'aits_ch11_epf_mae', 'AITS_ch11_epf', [
    ('Mean absolute error over both markets, @{epf.n} days',
     ['joint: French and Belgian prices forecast as one target'])],
    h='0.52\\textheight')

interp('the price comparison', [
    ('The covariate foundation models lead',
     ['Chronos-3 base joint: MAE @{epf.Chronos_3_base_joint.mae} EUR/MWh',
      'Chronos-2: @{epf.Chronos_2.mae}, LEAR: @{epf.LEAR.mae}']),
    ('Gain over LEAR',
     ['Chronos-2: @{epf.gain.c2}\\%, Chronos-3 base joint: @{epf.gain.c3j}\\%']),
    ('The univariate model falls behind',
     ['TimesFM 2.5, price only: @{epf.TimesFM_2_5.mae}',
      'the load forecasts carry the information LEAR uses'])])

chart('Tests between the price models', 'aits_ch11_epf_dm', 'AITS_ch11_epf', [
    ('One-sided DM tests as in \\refLago, Figure 5',
     ['green: the row model is significantly more accurate than the column model'])],
    h='0.74\\textheight', size='scriptsize')

F('Multivariate DM test of the benchmark', L(
    ('One loss per day, summed over the 24 hours',
     ['\\refLago, Section 5', Eq(r'\Delta_d^{A,B} = \lVert \boldsymbol\varepsilon_d^{A} \rVert_1 - \lVert \boldsymbol\varepsilon_d^{B} \rVert_1,\qquad \lVert \boldsymbol\varepsilon_d \rVert_1 = \sum_{h=1}^{24} \lvert p_{d,h} - \hat p_{d,h} \rvert'),
      '$\\boldsymbol\\varepsilon_d^A$: the 24 errors of model $A$ on day $d$']),
    ('One-sided test',
     ['$H_1$: $\\mathbb{E}[\\Delta_d^{A,B}] > 0$, model $B$ more accurate',
      'a test of the 24-hour vector, not of each hour']),
    ('Results',
     ['Chronos-2 against LEAR: $p = $ @{edm.LEAR.Chronos_2}',
      'Chronos-3 base joint against Chronos-2: $p = $ @{edm.Chronos_2.Chronos_3_base_joint}'])), 'footnotesize')

F('Separate or joint targets', table(
    'lrrrr', '& \\multicolumn{2}{c}{\\textbf{France}} & \\multicolumn{2}{c}{\\textbf{Belgium}} \\\\ \\textbf{Model} & change (\\%) & $p$ & change (\\%) & $p$',
    [f'{nm} & @{{jo.{k}_FR.chg}} & @{{jo.{k}_FR.p}} & @{{jo.{k}_BE.chg}} & @{{jo.{k}_BE.p}}'
     for nm, k in (('Chronos-2', 'Chronos_2'), ('Chronos-3 base', 'Chronos_3_base'), ('LEAR', 'LEAR'))],
    size='scriptsize') + L(
    ('Change of the MAE, joint against separate',
     ['negative: the joint forecast is better', 'two-sided DM test on the daily L1 losses']),
    ('Joint helps the foundation models a little',
     ['no change is significant at 5\\% for them']),
    ('LEAR with the other price gets worse in France', [])), 'small')

F('Possible overlap of the 2016 prices with the corpora', L(
    ('The data are public since 2020',
     ['and the fev-bench tasks epf\\_fr and epf\\_be use them']),
    ('What the model pages and fev-bench declare',
     ['no model here is flagged as trained on epf\\_fr or epf\\_be',
      'Chronos-3: fev-bench test windows removed from the corpus']),
    ('What this does not rule out',
     ['the same prices in another public collection',
      'a declaration is not a proof: Chapter 13 tests memorisation']),
    ('Our protocol', ['2016 never used to choose any setting'])), 'small')

qa([('Chronos-3 joint has the lowest MAE',
     ['and LEAR is a 2021 benchmark.',
      'Is LEAR obsolete?'])],
   [('Not as a benchmark',
     ['transparent and cheap, reproduced here within @{rep.diff.BE}\\%',
      'it runs in minutes per year of forecasts on a laptop']),
    ('What the result shows',
     ['a pretrained model with covariates beats it by @{epf.gain.c3j}\\% on this test',
      'one market pair, one year: other markets need their own test'])])

recap('the price case', [
    ('LEAR replicated closely', []),
    ('Covariate models beat LEAR in 2016', []),
    ('Joint targets: small, insignificant gains', []),
    ('Declarations of overlap checked', [])])

# =============================================================================
# 5. SCALING
# =============================================================================
D.section('Scaling: size, data and experts')

F('Scaling laws: model size and data', L(
    ('Loss as a power law in size (\\refKaplan)',
     [Eq(r'\mathcal{L}(N) = \left(\frac{N_c}{N}\right)^{\alpha_N}'),
      '$N$: parameters, $N_c, \\alpha_N$: fitted constants']),
    ('Size and data together (\\refHoffmann)',
     [Eq(r'\mathcal{L}(N, D) = E + \frac{A}{N^{\alpha}} + \frac{B}{D^{\beta}}'),
      '$D$: training tokens, $E$: irreducible loss, $A, B, \\alpha, \\beta$: fitted',
      'for a fixed compute budget, $N$ and $D$ should grow together']),
    ('For time series',
     ['\\refEdwards and \\refYao report power laws for forecasters',
      'with smaller exponents and earlier saturation than for text'])), 'footnotesize')

pframe('Toto 2.0: a scaling study', [
    ('\\refKhwaja, May 2026',
     ['one recipe, sizes from 4 million to 2.5 billion',
      'Apache 2.0, multivariate targets']),
    ('Hyper-parameters that transfer across sizes',
     ['unit-scaled maximal update parametrisation (u-$\\mu$P, \\refBlake)',
      'tuned once on a small model, reused on the large ones']),
    ('Pretraining data',
     ['internal observability series of Datadog and synthetic series'])],
    'datacentre', 'Server racks in a data centre', h='0.42\\textheight')

F('Mixture of experts', L(
    ('A layer of $E$ expert networks and a router',
     ['\\refShazeer, \\refFedus', Eq(r'\mathbf{y} = \sum_{e \in \mathcal{T}_k(\mathbf{x})} g_e(\mathbf{x})\, \mathrm{FFN}_e(\mathbf{x}),\qquad g(\mathbf{x}) = \mathrm{softmax}\left(\mathrm{TopK}(W_r \mathbf{x})\right)'),
      '$\\mathbf{x}$: token, $\\mathrm{FFN}_e$: expert $e$, a feed-forward network',
      '$W_r$: router weights, $\\mathcal{T}_k$: the $k$ experts with the highest scores']),
    ('Total and active parameters',
     ['each token uses $k$ of $E$ experts', 'memory grows with $E$, compute with $k$']),
    ('An auxiliary loss balances the experts', ['otherwise a few experts take all tokens'])), 'footnotesize')

F('Timer-S1, Time-MoE and Sundial', L(
    ('Timer-S1 (\\refLiuT)',
     ['8.3 billion parameters, about 0.75 billion active per token',
      'context 11,520, Apache 2.0']),
    ('Share of active parameters',
     ['$0.75 / 8.3 \\approx$ @{moe.pct}\\%: the compute of a 0.75 billion dense model']),
    ('Time-MoE (\\refShi)', ['a billion-scale decoder with expert layers']),
    ('Sundial (\\refLiuS)',
     ['generative forecasts by flow matching (\\refLipman)']),
    ('Not run here', ['above our limit of one billion parameters on a laptop'])), 'small')

F('Flow matching in Sundial', L(
    ('A velocity field from noise to the next patch',
     [Eq(r'\mathcal{L}_{\mathrm{FM}}(\theta) = \mathbb{E}_{s, \boldsymbol\epsilon, \mathbf{y}} \left\lVert v_\theta\left(\mathbf{y}_s, s \mid \mathbf{h}\right) - (\mathbf{y} - \boldsymbol\epsilon)\right\rVert^2,\qquad \mathbf{y}_s = s\,\mathbf{y} + (1 - s)\,\boldsymbol\epsilon'),
      '$\\mathbf{y}$: the next patch, $\\boldsymbol\\epsilon \\sim \\mathcal{N}(0, I)$, $s \\sim \\mathcal{U}(0, 1)$',
      '$\\mathbf{h}$: representation of the context, $v_\\theta$: network']),
    ('Sampling',
     ['integrate $d\\mathbf{y}_s / ds = v_\\theta$ from $s = 0$ to $1$, many draws',
      'quantiles from the sample paths']),
    ('Difference from a quantile head',
     ['joint paths across the horizon, not marginal quantiles'])), 'footnotesize')

chart('Scaling inside model families on fev-bench', 'aits_ch11_cat_size', 'AITS_ch11_catalogue', [
    ('fev-bench skill against parameters',
     ['each line: one family, one recipe, several sizes'])],
    h='0.66\\textheight')

interp('the fev-bench families', [
    ('Skill rises with size, then flattens',
     ['Chronos-3: tiny @{size.Chronos_3_tiny}, base @{size.Chronos_3_base}, large @{size.Chronos_3_large}',
      'Toto 2.0: 4M @{size.Toto_2_0_4M}, 1B @{size.Toto_2_0_1B}, 2.5B @{size.Toto_2_0_2_5B}']),
    ('Gain per tenfold increase in size',
     ['slope of skill on $\\log_{10} N$: Chronos-3 @{fevslope.Chronos_3}, Toto 2.0 @{fevslope.Toto_2_0}',
      'Timestral @{fevslope.Timestral}']),
    ('Recipe matters more than size',
     ['Timestral 5M @{size.Timestral_5M} against Toto 2.0 1B @{size.Toto_2_0_1B}'])])

F('The 2026 models on the seven series', L(
    ('The seven series of Chapter 10',
     ['Romanian load, German price, ETTh1, UCI electricity, Jena, M5, INDPRO',
      'same origins, same context of 2,048, univariate']),
    ('Sixteen 2026 checkpoints',
     ['Chronos-2, TimesFM-3, TiRex-2, t0-gamma',
      'four sizes each of Chronos-3, Timestral and Toto 2.0']),
    ('Scores relative to the seasonal naive',
     ['geometric mean over the seven series, as in Chapter 10'])), 'small')

chart('The 2026 models against Chapter 10', 'aits_ch11_ser', 'AITS_ch11_scaling', [
    ('Relative MASE and WQL, seven series',
     ['blue: Chapter 10, red: 2026, amber: statistical combination'])],
    h='0.66\\textheight')

interp('the seven-series comparison', [
    ('The 2026 models move the front a little',
     ['lowest relative WQL: @{ser.bestw} @{ser.bestw.v}, TimesFM 2.5 (Chapter 10) @{agg.timesfm25.wql}',
      'lowest relative MASE: @{ser.bestm} @{ser.bestm.v}, TimesFM 2.5 @{agg.timesfm25.mase}']),
    ('Univariate use hides the main change',
     ['no covariates here: the gains of Section 3 do not appear']),
    ('The combination of Chapter 2',
     ['relative WQL @{agg.comb.wql}, MASE @{agg.comb.mase}'])])

chart('Model size and accuracy on the seven series', 'aits_ch11_scale', 'AITS_ch11_scaling', [
    ('Relative WQL against parameters, log scale',
     ['four families: Chronos-3, Timestral, Toto 2.0 and Chronos-Bolt (Chapter 10)'])],
    h='0.64\\textheight')

interp('the scaling curves', [
    ('Log--log slope of relative WQL on size',
     ['Chronos-3 @{sl.Chronos_3_wql}, Timestral @{sl.Timestral_wql}, Toto 2.0 @{sl.Toto_2_0_wql}',
      'a slope of $-0.02$: a tenfold larger model has 4.5\\% lower WQL']),
    ('Factor per tenfold increase',
     ['Chronos-3 @{sl.Chronos_3_wql.f}, Timestral @{sl.Timestral_wql.f}, Toto 2.0 @{sl.Toto_2_0_wql.f}']),
    ('Four points per family',
     ['a slope, not a law: no confidence band is claimed'])])

F('Interpretation of a power law', L(
    ('Slope $b$ on log--log axes',
     [Eq(r'\log_{10} \mathcal{L} = a + b \log_{10} N \;\Rightarrow\; \frac{\mathcal{L}(10N)}{\mathcal{L}(N)} = 10^{b}'),
      '$\\mathcal{L}$: relative WQL, $N$: parameters, $a, b$: least squares']),
    ('Example', ['$b = -0.05$: $10^{-0.05} = 0.891$, an 11\\% lower loss per tenfold']),
    ('Compute cost of the gain',
     ['inference time grows roughly with $N$: tenfold time for that gain',
      'Section 6 measures the time'])), 'small')

qa([('Toto 2.0 2.5B is the largest open model',
     ['in this chapter.', 'Should a utility deploy it?'])],
   [('Not on size alone',
     ['on fev-bench, Toto 2.0 2.5B @{size.Toto_2_0_2_5B} and 1B @{size.Toto_2_0_1B}: no gain',
      'Chronos-3 small, 155 million, reaches @{size.Chronos_3_small}']),
    ('What decides',
     ['accuracy on the utility\'s own series, latency, covariates, licence'])])

recap('scaling', [
    ('Power laws: size and data together', []),
    ('Experts: total and active parameters', []),
    ('Gains flatten above a few hundred million', []),
    ('Recipe matters more than size', [])])

# =============================================================================
# 6. SMALL AND FAST MODELS
# =============================================================================
D.section('Small and fast models')

F('Motivation for small models', L(
    ('Many series, short deadlines',
     ['a retailer forecasts millions of series overnight',
      'a grid operator re-forecasts every 15 minutes']),
    ('Hardware without accelerators',
     ['laptops, servers of a utility, edge devices']),
    ('Memory of the weights',
     [Eq(r'\mathrm{Memory} \approx N \times b'),
      '$N$: parameters, $b$: bytes per parameter (4 in 32-bit, 2 in 16-bit)',
      'Timestral 5M: about @{mem.ts5} MB in 32-bit, Toto 2.0 1B: about @{mem.toto1b} GB'])), 'small')

F('Small models of 2026', table(
    TB + 'p{2.6cm}' + TB + 'p{2.2cm}' + TB + 'p{2.6cm}' + TB + 'p{3.4cm}',
    '\\textbf{Model} & \\textbf{Size (M)} & \\textbf{fev-bench skill} & \\textbf{Licence}',
    ['Timestral 5M & 5.2 & @{fev.timestral_5m} & Modified MIT, revenue cap',
     'TimeH2O tiny & 5.8 & @{fev.timeh2o_v1_tiny} & non-commercial',
     'Toto 2.0 4M & 4.1 & @{fev.toto_2_0_4m} & Apache 2.0',
     'Moirai 2.0 small & 11.4 & @{fev.moirai_2_0} & CC BY-NC 4.0',
     'Chronos-3 tiny & 24.7 & @{fev.chronos_3_tiny} & Apache 2.0',
     'Chronos-2 & 119.5 & @{fev.chronos_2} & Apache 2.0'],
    size='scriptsize') + L(
    ('Sizes: model pages and safetensors metadata',
     ['TimeH2O tiny: univariate, context 16,384 (\\refHtwo)',
      'Moirai 2.0: \\refLiuM'])), 'small')

F('Measuring cost on one machine', L(
    ('Time per forecast',
     [Eq(r'c_m = \frac{1}{\sum_s n_s} \sum_{s=1}^{7} t_{m,s}'),
      '$t_{m,s}$: seconds of model $m$ on series $s$, $n_s$: number of origins']),
    ('Same machine for all models',
     ['a laptop processor, four threads, batches of 16 forecasts',
      'model loading excluded, one run per model']),
    ('Why not the fev-bench times',
     ['each submitter used its own hardware'])), 'small')

chart('Cost and accuracy on a laptop', 'aits_ch11_cpu_front', 'AITS_ch11_cost', [
    ('Relative WQL against time per forecast',
     ['green: models that no faster model beats'])],
    h='0.62\\textheight')

interp('the laptop front', [
    ('Models on the front',
     ['@{cost.front1},', '@{cost.front2}']),
    ('A range of @{cost.ratio} times in speed',
     ['fastest: @{cost.fastest}, slowest: @{cost.slowest}']),
    ('Times per forecast',
     ['Timestral 5M @{ms.ts_5m} ms, Chronos-3 small @{ms.c3_small} ms, Toto 2.0 1B @{ms.toto_1b} ms']),
    ('Choose on the front', ['a model off the front is slower and no more accurate'])])

recap('small and fast models', [
    ('Memory: parameters times bytes', []),
    ('Measure time on your own hardware', []),
    ('Small models are on the front', [])])

# =============================================================================
# 7. TABULAR FOUNDATION MODELS
# =============================================================================
D.section('Tabular foundation models')

F('Prior-data fitted networks', L(
    ('Bayesian prediction learned from simulations',
     ['\\refMueller', Eq(r'p(y \mid \mathbf{x}, \mathcal{D}) = \int p(y \mid \mathbf{x}, \phi)\, p(\phi \mid \mathcal{D})\, d\phi'),
      '$\\mathcal{D}$: the training rows, $\\phi$: a data-generating mechanism']),
    ('Training on the prior',
     [Eq(r'\min_\theta\ \mathbb{E}_{\phi \sim p(\phi),\ \mathcal{D} \sim p(\cdot\mid\phi)} \left[-\log q_\theta\left(y \mid \mathbf{x}, \mathcal{D}\right)\right]'),
      '$q_\\theta$: a Transformer that reads $\\mathcal{D}$ and $\\mathbf{x}$ in one pass']),
    ('TabPFN (\\refHollmann)',
     ['priors from random causal graphs, tables of up to 10,000 rows'])), 'footnotesize')

F('TabPFN-TS: a forecast as a regression', L(
    ('\\refHoo: each time step is a row',
     [Eq(r'\mathbf{x}_t = \left(t,\ \sin\tfrac{2\pi t}{P_j},\ \cos\tfrac{2\pi t}{P_j},\ \dots,\ \mathbf{c}_t\right),\qquad y_t'),
      '$P_j$: calendar periods and the five largest periodogram peaks',
      '$\\mathbf{c}_t$: covariates of time $t$']),
    ('Context rows with $y$, horizon rows without',
     ['TabPFN predicts the distribution of $y$ on the horizon rows']),
    ('No order among rows',
     ['the time structure lives only in the features']),
    ('Here', ['context of 4,096 hours, TabPFN v2 regressor weights'])), 'footnotesize')

F('TabICLv2', L(
    ('\\refQu, ICML 2026',
     ['a tabular in-context learner, open weights',
      'column embedding, row interaction, then learning across rows']),
    ('Same features as TabPFN-TS',
     ['the regression of the previous slide with another backbone']),
    ('Quantile output',
     ['nine quantiles read from its predictive distribution'])), 'small')

F('Tabular models on the Romanian load', table(
    'lrrrrrr', '& \\multicolumn{3}{c}{\\textbf{Load only}} & \\multicolumn{3}{c}{\\textbf{With covariates}} \\\\ \\textbf{Model} & MASE & WQL & Cover & MASE & WQL & Cover',
    [f'{NM[k]} & @{{tb.{k}_U.mase}} & @{{tb.{k}_U.wql}} & @{{tb.{k}_U.cov}} & @{{tb.{k}_C.mase}} & @{{tb.{k}_C.wql}} & @{{tb.{k}_C.cov}}'
     for k in ('tabpfn', 'tabicl', 'chronos2', 'c3_base')] +
    ['TSO forecast & & & & @{tb.tso.mase} & & ',
     'Seasonal naive & @{tb.snaive.mase} & @{tb.snaive.wql} & @{tb.snaive.cov} & & & '],
    size='scriptsize') + L(
    ('@{tb.n} of the @{cv.n} origins, evenly spaced',
     ['one origin in @{tb.step}, all rows on the same origins',
      'tabular models: 4,096 rows of context, time series models: 2,048 hours'])), 'small')

interp('the tabular models', [
    ('Covariates enter as columns',
     ['TabPFN-TS: MASE @{tb.tabpfn_U.mase} without, @{tb.tabpfn_C.mase} with covariates',
      'TabICLv2: @{tb.tabicl_U.mase} and @{tb.tabicl_C.mase}']),
    ('Against the time series models',
     ['Chronos-3 base with covariates: @{tb.c3_base_C.mase}',
      'TabPFN-TS against it: $p = $ @{tbdm.tabpfn_Cvc3.p}, TabICLv2: $p = $ @{tbdm.tabicl_Cvc3.p}']),
    ('Cost', ['seconds per forecast: TabPFN-TS @{tb.tabpfn_C.secs}, TabICLv2 @{tb.tabicl_C.secs}']),
    ('A different prior',
     ['regression on features, not a learned model of sequences'])])

recap('tabular foundation models', [
    ('PFN: Bayesian prediction from simulations', []),
    ('TabPFN-TS: time as features', []),
    ('Covariates as ordinary columns', [])])

# =============================================================================
# 8. FINE-TUNING
# =============================================================================
D.section('Fine-tuning and zero-shot use')

F('Fine-tuning a pretrained forecaster', L(
    ('Continue training on the target data',
     [Eq(r'\hat\theta = \arg\min_\theta \sum_{(c, y) \in \mathcal{D}_{\mathrm{tr}}} \sum_{\tau} \ell_\tau\left(y, f_\theta(c)_\tau\right),\qquad \theta^{(0)} = \theta^\ast'),
      '$\\theta^\\ast$: pretrained weights, $(c, y)$: context and target windows',
      '$\\mathcal{D}_{\\mathrm{tr}}$: windows ending before the first test origin']),
    ('Risks',
     ['overfitting a short history, forgetting the pretrained prior']),
    ('Options',
     ['all weights, a low-rank update, or only more context'])), 'small')

F('Low-rank adaptation', L(
    ('\\refHu: a trainable low-rank update',
     [Eq(r'W = W_0 + \frac{\alpha}{r} B A,\qquad B \in \mathbb{R}^{d \times r},\ A \in \mathbb{R}^{r \times k},\ r \ll \min(d, k)'),
      '$W_0$: frozen pretrained matrix, $A, B$: trained, $B = 0$ at the start',
      '$r$: rank, $\\alpha$: scaling constant']),
    ('Parameters for one $d \\times d$ matrix',
     ['$d = 768$, $r = 8$: @{lora768.lora} instead of @{lora768.full}, @{lora768.pct}\\%',
      '$d = 1024$, $r = 16$: @{lora1024.lora} instead of @{lora1024.full}, @{lora1024.pct}\\%']),
    ('After training',
     ['$BA$ is added to $W_0$: no extra cost at inference'])), 'footnotesize')

F('In-context fine-tuning', L(
    ('\\refDasB: examples in the context',
     ['the prompt holds the target history and related series',
      'separated by a learned token, the model is trained to use them']),
    ('No update at the user side',
     ['the adaptation is in the input, the weights stay fixed']),
    ('Group attention does the same',
     ['related series in the group of Chronos-2 or Chronos-3',
      'the covariate case of Section 3 is in-context adaptation'])), 'small')

F('Design of the fine-tuning experiment', L(
    ('Chronos-2 on the Romanian load',
     ['training windows: 1 January 2023 to 12 November 2025',
      'test: the @{cv.n} origins of Section 3, never seen in training']),
    ('Three variants',
     ['LoRA, load only', 'LoRA, with covariates', 'all weights, load only']),
    ('Budget',
     ['1,000 steps, batches of 32',
      'learning rate $10^{-5}$ for LoRA, $10^{-6}$ for all weights',
      'context 2,048, batch 32: below the library defaults 8,192 and 256',
      'processor only: no accelerator used']),
    ('Compared with',
     ['the zero-shot model and the Chapter 10 models on the same origins'])), 'small')

chart('Fine-tuned against zero-shot', 'aits_ch11_ft', 'AITS_ch11_finetune', [
    ('MASE and WQL on the Romanian load, @{cv.n} origins',
     ['red: fine-tuned, light blue: zero-shot, dark blue: Chapter 10'])],
    h='0.6\\textheight')

F('Tests of the fine-tuning gain', table(
    'lrrrrr', '\\textbf{Variant} & \\textbf{MASE} & \\textbf{Zero-shot} & \\textbf{DM} & \\textbf{$p$} & \\textbf{Minutes}',
    ['LoRA, load only & @{ft.lora_U.mase} & @{ft.zs_U.mase} & @{ftdm.lora_U.t} & @{ftdm.lora_U.p} & @{ft.lora_U.min}',
     'LoRA, covariates & @{ft.lora_C.mase} & @{ft.zs_C.mase} & @{ftdm.lora_C.t} & @{ftdm.lora_C.p} & @{ft.lora_C.min}',
     'All weights, load only & @{ft.full_U.mase} & @{ft.zs_U.mase} & @{ftdm.full_U.t} & @{ftdm.full_U.p} & @{ft.full_U.min}'],
    size='scriptsize') + L(
    ('DM test of the origin-level MASE',
     ['negative statistic: the fine-tuned model is better',
      'minutes: training time on the laptop processor']),
    ('Trainable parameters',
     ['LoRA: @{ft.lora_U.np}, all weights: @{ft.full_U.np}'])), 'small')

interp('the fine-tuning results', [
    ('Load only: no gain',
     ['LoRA @{ft.lora_U.mase}, all weights @{ft.full_U.mase}, zero-shot @{ft.zs_U.mase}',
      'LoRA against zero-shot: $p = $ @{ftdm.lora_U.p}, all weights: $p = $ @{ftdm.full_U.p}']),
    ('With covariates: a loss',
     ['LoRA @{ft.lora_C.mase}, zero-shot @{ft.zs_C.mase}, $p = $ @{ftdm.lora_C.p}']),
    ('Against Chapter 10',
     ['Moirai 2.0 @{ft.moirai2.mase}: LoRA load only, $p = $ @{ftdm.lora_U_moirai.p}']),
    ('Covariates matter more than fine-tuning', [])])

qa([('Fine-tuning used three years of load',
     ['Why can it fail to help, or even hurt?'])],
   [('The prior already fits the load',
     ['daily and weekly cycles are common in the pretraining corpus']),
    ('Training shifts the model',
     ['towards the years 2023--2025, away from the general prior']),
    ('The budget is small',
     ['1,000 steps on a processor: a larger budget may help',
     'more steps also risk forgetting the prior'])])

recap('fine-tuning', [
    ('LoRA trains a small share of weights', []),
    ('In-context adaptation needs no training', []),
    ('No gain on the Romanian load here', []),
    ('Test the gain against zero-shot', [])])

# =============================================================================
# 9. LICENCES AND COST
# =============================================================================
D.section('Licences, cost and catalogues')

F('Licence types of open weights', L(
    ('Permissive',
     ['Apache 2.0: commercial use, modification, a notice of the licence',
      'Chronos-2 and 3, TiRex-2, t0-gamma, Toto 2.0, Timer-S1']),
    ('Revenue caps',
     ['Timestral: Modified MIT, excluded above USD 20 million monthly revenue',
      'TiRex (2025): free below EUR 100 million annual revenue']),
    ('Non-commercial',
     ['TimesFM-3, TimeH2O, Moirai 2.0 (CC BY-NC 4.0), TabPFN-3']),
    ('Attribution',
     ['TabPFN v2: Apache 2.0 with ``Built with PriorLabs-TabPFN\'\''])), 'small')

F('Licence audit', table(
    TB + 'p{1.9cm}' + TB + 'p{3.4cm}' + TB + 'p{2.8cm}' + TB + 'p{1.4cm}' + TB + 'p{2.3cm}',
    '\\textbf{Model} & \\textbf{Licence} & \\textbf{Commercial use} & \\textbf{fev-bench} & \\textbf{Covariates}',
    [f'@{{lic.{i}.model}} & @{{lic.{i}.licence}} & @{{lic.{i}.commercial}} & @{{lic.{i}.fev}} & @{{lic.{i}.covariates}}'
     for i in range(len(N['lic']))],
    size='tiny') + L(
    ('Licence texts read on 12 December 2026',
     ['fev-bench: the commercial-use flag in its metadata'])), 'small')

F('Disagreements between licence flags', L(
    ('Timestral and TiRex',
     ['flagged not for commercial use in the fev-bench metadata',
      'their licences allow it below a revenue threshold']),
    ('Why it matters',
     ['a small firm may use them, a large one may not',
      'a yes/no flag loses this condition']),
    ('Rule',
     ['read the LICENSE file of the revision you download',
      'a catalogue such as \\refTSFMai is an index, not the licence'])), 'small')

F('Costs other than the licence', L(
    ('Hardware',
     ['memory for the weights, accelerators for models above a billion']),
    ('Latency',
     ['time per forecast on the target machine (Section 6)']),
    ('Maintenance',
     ['revisions change: pin the commit, re-test after updates']),
    ('Gated access',
     ['TimeH2O: weights after accepting terms on Hugging Face']),
    ('Data',
     ['covariates must exist at the issue time, every day'])), 'small')

F('A checklist before deployment', L(
    ('Weights', ['official repository, pinned revision, licence of that revision']),
    ('Data overlap', ['declared training data against your test period']),
    ('Covariates', ['each one available at the issue time']),
    ('Benchmark', ['the TSO or in-house forecast, statistical baselines, DM tests']),
    ('Cost', ['time per forecast on your hardware'])), 'small')

recap('licences and cost', [
    ('Three licence types and attribution', []),
    ('Catalogue flags can be wrong', []),
    ('Pin revisions, measure latency', [])])

# =============================================================================
# 10. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('How much of the covariate gain survives?',
     ['realised temperature gave an upper bound',
      'a weather forecast has its own error']),
    ('Candidate answers',
     ['most of the gain: the forecast error of temperature is small a day ahead',
      'little: the operator already exploits the weather forecast']),
    ('What an answer requires',
     ['archived day-ahead weather forecasts for each origin',
      'the same origins, models and tests'])))

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``List the covariate types each model accepts, with the source.\'\'',
      'every claim checked on the model card']),
    ('Code',
     ['prompt: ``Build covariates known at midnight before each target day.\'\'']),
    ('Critique',
     ['prompt: ``Which input of this forecast was not known at the issue time?\'\'']),
    ('Report', ['numbers come from the code'])), 'footnotesize')

F('Checks by the researcher', L(
    ('The information set',
     ['issue time of each covariate, revisions of the data']),
    ('The library defaults',
     ['Chronos-3 shares information across a batch unless told not to']),
    ('The licence',
     ['of the exact revision used']),
    ('The baseline', ['the operator forecast, not only other models'])))

F('Exercise: leakage through a library default', L(
    ('Constructed example',
     ['an assistant batches the 73 origins into one call of Chronos-3',
      'the library default lets series of a batch attend to each other']),
    ('The check',
     ['later origins contain the target values of earlier ones',
      'cross learning must be switched off for a rolling evaluation']),
    ('Consequence',
     ['scores improve without any real gain', 'Chronos-2 has the safe default'])), 'small')

F('Project idea', L(
    ('Weather forecasts as covariates',
     ['day-ahead temperature forecasts archived for Romania',
      'the gain of Section 3 with forecast instead of realised weather']),
    ('Doctoral extension',
     ['a test of the value of information: realised, forecast, none',
      'other countries of ENTSO-E with the same protocol']),
    ('Data', ['ENTSO-E, ERA5, archived numerical weather forecasts'])))

F('Key takeaways', L(
    ('Covariates are the main 2026 change',
     ['MASE down by up to @{cv.gmax}\\% on the Romanian load']),
    ('Check what was known at the issue time',
     ['realised weather gives an upper bound']),
    ('Covariate models beat LEAR on prices',
     ['Chronos-3 base joint by @{epf.gain.c3j}\\% in 2016']),
    ('Size helps, then flattens',
     ['recipe and data matter more than parameters']),
    ('Read the licence, measure the cost',
     ['non-commercial weights and revenue caps are common'])))

F('Checks (1/2)', L(
    ('Is a day-ahead price a known-future covariate?',
     ['yes: it is cleared at noon of the day before delivery']),
    ('Why do Chronos-3 quantiles never cross?',
     ['each level adds a positive softplus increment']),
    ('Total and active parameters of Timer-S1?',
     ['8.3 billion and about 0.75 billion'])), 'small')

F('Checks (2/2)', L(
    ('What does LoRA train?',
     ['two low-rank matrices per adapted weight matrix']),
    ('Why is the fev-bench time not a cost benchmark?',
     ['each submitter ran on its own hardware']),
    ('Why switch off cross learning?',
     ['batched origins would see each other\'s targets'])), 'small')

_src = '\n'.join(D.FR)
USED = {k for k in cc.R if re.search(r'\\ref' + k + r'(?![A-Za-z])', _src)}
if os.environ.get('AITS_DRAFT'):                                     # layout checks before all caches exist
    miss = sorted({m.group(1) for m in TOKEN.finditer(_src)} - set(V))
    print("DRAFT: missing", len(miss), miss[:30])
    for k in miss:
        V.raw(k, '??')
    for c in ('aits_ch11_ser', 'aits_ch11_scale', 'aits_ch11_cpu_front', 'aits_ch11_ft'):
        if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'charts', c + '.pdf')):
            D.FR = [f.replace('{' + c + '.pdf}', '{example-image}') for f in D.FR]
D.references(bib(USED), per=12)
for _k in [k for k, v in V.items() if v == '$<$0.001']:
    D.FR = [f.replace('$p = $ @{' + _k + '}', '$p < 0.001$') for f in D.FR]
D.write(V)
