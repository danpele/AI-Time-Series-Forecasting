r"""
build_chapter5.py -- Chapter 5 of AITS (lecture): conformal prediction for time series
======================================================================================
Every number @{key} comes from Quantlets/Ch_05/ch5_numbers.json (generate_all_charts.py); none is typed by hand,
except the facts of the cited papers, stated on the slide.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter5_<slug>.tex
Run:
  python3 Quantlets/Ch_05/generate_all_charts.py
  python3 latex/build_chapter5.py && python3 latex/aits_build.py compile 5
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo, block     # noqa: E402
from ch5_common import REFS, bib, load, date, month                # noqa: E402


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


def thm(title, name, statement, after, size='small'):
    """A theorem frame: the statement in a block (assumptions and claim as bullets), remarks below."""
    D.frame(title, block('\\intitle{' + name + '}', L(*statement)) + '\n' + L(*after), size)


C = 'https://commons.wikimedia.org/wiki/File:'
PH = {   # file, Commons page, credit (licences checked with the Wikimedia Commons API; photos/CREDITS.md)
    'holloway': ('ch5_royal_holloway.jpg', C + 'Founder\\%27s_Building,_Royal_Holloway,_University_of_London_-_Diliff.jpg',
                 'Photo: Diliff (2015); CC BY-SA 3.0; Wikimedia Commons'),
    'candes': ('ch5_candes.jpg', C + 'Emmanuel_Cand\\%C3\\%A8s_in_2026_02.jpg', 'Photo: Cmichel67 (2026); CC BY-SA 4.0; Wikimedia Commons'),
    'eex': ('ch5_eex.jpg', C + 'City-Hochhaus_Leipzig_EEX.jpg', 'Photo: Dirk Bindmann (2022); CC BY-SA 4.0; Wikimedia Commons'),
    'pylon': ('ch1_pylon_predelus.jpg', C + 'Delta_pylon_Pasul_Predelu\\%C8\\%99_RO_2018_-_1.jpg', 'Photo: Drprv (2018); CC BY-SA 3.0; Wikimedia Commons'),
    'governor': ('ch5_governor.jpg', C + 'Boulton_and_Watt_centrifugal_governor-MJ.jpg',
                 'Photo: Mirko Junge (2008); CC BY 3.0; Wikimedia Commons'),
    'nvidia': ('ch5_nvidia.jpg', C + 'NVIDIA_Headquarters.jpg', 'Photo: Coolcaesar (2018); CC BY-SA 4.0; Wikimedia Commons'),
    'scada': ('ch4_scada.jpg', C + 'US_Navy_110328-N-OJ170-009_Hideji_Kawasaki_operates_the_supervisory_control_and_data_acquisition_(SCADA)_system_to_balance_an_electrical_load_insid.jpg',
              'Photo: Joe Schmitt, U.S. Navy (2011); public domain; Wikimedia Commons'),
}


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.60', wr='0.36', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


D = Deck(5, 'lecture', refs=REFS)
TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# NUMBERS
# =============================================================================
N = load()
V = Values()
P = V.put

SP = N['split']
V.int('sp.ncal', SP['n_cal'])
V.int('sp.ncald', SP['n_cal_days'])
V.int('sp.ntest', SP['n_test_days'])
V.raw('sp.c0', date(SP['first_cal']))
V.raw('sp.c1', date(SP['last_cal']))
V.raw('sp.t0', date(SP['first_test']))
V.raw('sp.t1', date(SP['last_test']))
P('sp.q', SP['qhat'], 0)
P('sp.raw', 100 * SP['cover_raw'], 1)
P('sp.cqr', 100 * SP['cover_cqr'], 1)
P('sp.rawcal', 100 * SP['cover_raw_cal'], 1)
P('sp.wraw', SP['width_raw'], 0)
P('sp.wcqr', SP['width_cqr'], 0)
P('sp.israw', SP['is_raw'], 0)
P('sp.iscqr', SP['is_cqr'], 0)
P('sp.mminraw', SP['month_min_raw'], 1)
P('sp.mmaxraw', SP['month_max_raw'], 1)
P('sp.mmincqr', SP['month_min_cqr'], 1)
P('sp.mmaxcqr', SP['month_max_cqr'], 1)
P('sp.upper', 100 * SP['upper'], 2)
P('sp.abs.q', SP['abs']['qhat'], 0)
P('sp.abs.c', 100 * SP['abs']['cover'], 1)
P('sp.abs.w', SP['abs']['width'], 0)
P('sp.abs.is', SP['abs']['is'], 0)
EX = SP['example']
V.raw('ex.sorted1', ', '.join(str(v) for v in EX['sorted'][:10]))
V.raw('ex.sorted2', ', '.join(str(v) for v in EX['sorted'][10:]))
V.int('ex.k', EX['k'])
V.int('ex.q', EX['qhat'])
V.int('ex.max', EX['max'])
for nn, t in ((100, 'a'), (1000, 'b'), (SP['n_cal'], 'c')):
    P(f'beta.{t}.lo', 100 * SP[f'beta_{nn}']['lo'], 1)
    P(f'beta.{t}.hi', 100 * SP[f'beta_{nn}']['hi'], 1)

DR = N['drift']
V.raw('dr.first', date(DR['series_first']))
V.raw('dr.last', date(DR['last']))
V.raw('dr.t0', date(DR['first_test']))
V.int('dr.ncal', DR['n_cal_days'])
V.int('dr.ntest', DR['n_test_days'])
P('dr.q', DR['qhat_mean'], 1)
P('dr.qmin', DR['qhat_min'], 1)
P('dr.qmax', DR['qhat_max'], 1)
for y in ('2021', '2022', '2023', '2024', '2025', '2026', 'all'):
    P(f'dr.c{y}', 100 * DR['year'][y]['cover'], 1)
for y in ('2020', '2021', '2022', '2023', '2024', '2025', '2026'):
    P(f'dr.q90.{y}', DR['q90'][y], 0)
    P(f'dr.p.{y}', DR['price_mean'][y], 0)
P('dr.acf1', DR['acf1'], 2)
P('dr.acf7', DR['acf7'], 2)
P('dr.band', DR['acf_band'], 2)
P('dr.lmin', 100 * DR['local_min'], 1)
V.raw('dr.lminday', date(DR['local_min_day']))
P('dr.neg', 100 * DR['neg_share'], 1)
P('dr.ratio', DR['q90']['2022'] / DR['q90']['2020'], 1)

W = N['weighted']
WT = {'Split conformal': 'st', 'Rolling window': 'ro', 'Weighted': 'we'}
for k, t in WT.items():
    for y in ('2021', '2022', '2023', 'all'):
        P(f'w.{t}.c{y}', 100 * W[k][y]['cover'], 1)
        P(f'w.{t}.w{y}', W[k][y]['width'], 0)
    P(f'w.{t}.lmin', 100 * W[k]['local_min'], 1)
P('w.sum', W['w_sum'], 0)
P('w.last30', 100 * W['w_last30'], 1)
P('w.half', W['half_life'], 0)
WE = W['example']
P('we.pinf', WE['p_inf'], 3)
P('we.cum9', WE['cum_at_9'], 3)
P('we.cum12', WE['cum_at_12'], 3)
P('we.p15', WE['p_15'], 3)
P('we.qw', WE['q_weighted'], 0)
P('we.qp', WE['q_plain'], 0)

EN = N['enbpi']
V.int('en.n', EN['n'])
V.int('en.T', EN['T'])
V.int('en.ntest', EN['n_test'])
V.raw('en.t0', date(EN['first_test']))
V.raw('en.t1', date(EN['last_test']))
V.raw('en.tr1', date(EN['last_train']))
ET = {'EnbPI, ridge': 'er', 'EnbPI, random forest': 'ef', 'Split conformal, ridge': 'sr', 'Split conformal, random forest': 'sf'}
for k, t in ET.items():
    m = EN['m'][k]
    P(f'en.{t}.c90', 100 * m['cover90'], 1)
    P(f'en.{t}.c95', 100 * m['cover95'], 1)
    P(f'en.{t}.c75', 100 * m['cover75'], 1)
    P(f'en.{t}.w90', m['width90'], 0)
    P(f'en.{t}.sd', 100 * m['cover90_sd'], 2)
    P(f'en.{t}.lmin', 100 * m['local_min'], 1)
    P(f'en.{t}.lmax', 100 * m['local_max'], 1)
P('en.mae.r', EN['mae']['Ridge'], 0)
P('en.mae.f', EN['mae']['Random forest'], 0)
P('en.s24.c', 100 * EN['s24']['cover'], 1)
P('en.s24.w', EN['s24']['width'], 0)
P('en.mean.c', 100 * EN['mean_centre']['cover'], 1)
P('en.load', EN['mean_load'], 0)

AC = N['aci']
for k, t in (('NVIDIA', 'nv'), ('Bitcoin', 'bt')):
    a = AC[k]
    V.int(f'ac.{t}.T', a['T'])
    V.raw(f'ac.{t}.first', date(a['first']))
    V.raw(f'ac.{t}.last', date(a['last']))
    V.raw(f'ac.{t}.p0', date(a['first_price']))
    P(f'ac.{t}.cf', 100 * a['cover_fixed'], 1)
    P(f'ac.{t}.ca', 100 * a['cover_aci'], 1)
    P(f'ac.{t}.lminf', 100 * a['local_min_fixed'], 1)
    P(f'ac.{t}.lmaxf', 100 * a['local_max_fixed'], 1)
    P(f'ac.{t}.lmina', 100 * a['local_min_aci'], 1)
    P(f'ac.{t}.lmaxa', 100 * a['local_max_aci'], 1)
    P(f'ac.{t}.lminb', 100 * a['local_min_bern'], 1)
    P(f'ac.{t}.lmaxb', 100 * a['local_max_bern'], 1)
    P(f'ac.{t}.amin', a['alpha_min'], 3)
    P(f'ac.{t}.amax', a['alpha_max'], 3)
    P(f'ac.{t}.gap', a['gap'], 4)
    P(f'ac.{t}.bound', a['bound'], 3)
    V.raw(f'ac.{t}.lminday', str(a['local_min_fixed_day'])[:4])
P('ac.miss', AC['step_miss'], 4)
P('ac.cover', AC['step_cover'], 4)
P('ac.b250', AC['bound_T']['250'], 3)
P('ac.b1000', AC['bound_T']['1000'], 3)
P('ac.b5000', AC['bound_T']['5000'], 3)

GA = N['gamma']
for g_, t in (('0.0005', 'a'), ('0.002', 'b'), ('0.005', 'c'), ('0.02', 'd'), ('0.05', 'e')):
    P(f'ga.{t}.c', 100 * GA[g_]['cover'], 1)
    P(f'ga.{t}.lmin', 100 * GA[g_]['local_min'], 1)
    P(f'ga.{t}.inf', 100 * GA[g_]['inf'], 1)
    P(f'ga.{t}.is', GA[g_]['is'], 0)
    P(f'ga.{t}.amin', GA[g_]['alpha_min'], 3)
    P(f'ga.{t}.amax', GA[g_]['alpha_max'], 2)
    P(f'ga.{t}.bound', GA[g_]['bound'], 3)

PI = N['pid']
V.raw('pi.first', date(PI['first']))
V.raw('pi.last', date(PI['last']))
PT = {'Rolling window': 'ro', 'ACI': 'ac', 'Quantile tracking': 'qt', 'Conformal PID': 'pd'}
for k, t in PT.items():
    P(f'pi.{t}.c', 100 * PI[k]['cover'], 1)
    P(f'pi.{t}.med', PI[k]['q_median'], 0)
    P(f'pi.{t}.max', PI[k]['q_max'], 0)
P('pi.eta', PI['eta_h'], 1)
P('pi.bound', PI['qt_bound'], 3)
P('pi.gap', PI['qt_gap'], 3)
P('pi.b', PI['b_max'], 0)

CP = N['compare']
CT = {'Split conformal': 'st', 'Rolling window': 'ro', 'Weighted': 'we', 'ACI': 'ac', 'Quantile tracking': 'qt',
      'Conformal PID': 'pd', 'EnbPI': 'en'}
for k, t in CT.items():
    m = CP['price'][k]
    P(f'cp.{t}.c', 100 * m['cover'], 1)
    P(f'cp.{t}.w', m['width'], 0)
    P(f'cp.{t}.is', m['is'], 0)
    P(f'cp.{t}.lmin', 100 * m['local_min'], 1)
    P(f'cp.{t}.mmin', 100 * m['month_min'], 1)
    V.int(f'cp.{t}.ku', m['kupiec_rej'])
    V.int(f'cp.{t}.ch', m['christ_rej'])
    V.int(f'cp.{t}.m85', m['months_below85'])
    for r_, rn in enumerate(('lo', 'mid', 'hi')):
        P(f'cp.{t}.r{rn}', 100 * m['regime'][r_], 1)
        P(f'cp.{t}.w{rn}', m['regime_width'][r_], 0)
    for y in ('2021', '2022'):
        P(f'cp.{t}.y{y}', 100 * m['year'][y], 1)
V.int('cp.nm', CP['price']['ACI']['n_months'])
V.int('cp.nd', CP['price_meta']['n_days'])
P('cp.mae', CP['price_meta']['mae_expert'], 1)
P('cp.maeen', CP['price_meta']['mae_enbpi'], 1)
P('cp.cut1', CP['price_meta']['cuts'][0], 0)
P('cp.cut2', CP['price_meta']['cuts'][1], 0)
for k, t in CT.items():
    if k in CP['load']:
        m = CP['load'][k]
        P(f'cl.{t}.c', 100 * m['cover'], 1)
        P(f'cl.{t}.w', m['width'], 0)
        P(f'cl.{t}.is', m['is'], 0)
        P(f'cl.{t}.lmin', 100 * m['local_min'], 1)
        V.int(f'cl.{t}.ku', m['kupiec_rej'])
        V.int(f'cl.{t}.ch', m['christ_rej'])
LP = CP['load_pooled']
P('cl.pool.c', 100 * LP['cover'], 1)
P('cl.pool.min', 100 * LP['hour_min'], 1)
P('cl.pool.max', 100 * LP['hour_max'], 1)
V.raw('cl.pool.hmin', f"{LP['hour_argmin']:02d}:00")
V.raw('cl.pool.hmax', f"{LP['hour_argmax']:02d}:00")
P('cl.hmin', 100 * CP['load_meta']['hour_min'], 1)
P('cl.hmax', 100 * CP['load_meta']['hour_max'], 1)
V.int('cl.nd', CP['load_meta']['n_days'])
V.int('cl.ncal', CP['load_meta']['n_cal_days'])
V.raw('cl.first', date(CP['load_meta']['first']))
V.raw('cl.last', date(CP['load_meta']['last']))
V.raw('cl.c0', date(CP['load_meta']['first_cal']))
P('cl.mae', CP['load_meta']['mae'], 0)

FMN = N['fm']
V.int('fm.nd', FMN['n_days'])
V.int('fm.nafter', FMN['n_after'])
V.raw('fm.first', date(FMN['first']))
V.raw('fm.last', date(FMN['last']))
V.raw('fm.after', date(FMN['after']))
V.int('fm.cal', FMN['cal'])
V.int('fm.ctx', FMN['ctx_days'])
FT = {'Chronos-2': 'c2', 'TimesFM 2.5': 'tf', 'TiRex': 'tx', 'Quantile LightGBM': 'qg', 'LightGBM + conformal': 'lg'}
for k, t in FT.items():
    m = FMN['m'][k]
    for tag in ('all', 'after'):
        s_ = '' if tag == 'all' else '.af'
        if k != 'LightGBM + conformal':
            P(f'fm.{t}.raw{s_}', 100 * m[tag]['raw'], 1)
            P(f'fm.{t}.israw{s_}', m[tag]['is_raw'], 0)
        P(f'fm.{t}.cqr{s_}', 100 * m[tag]['cqr'], 1)
        P(f'fm.{t}.aci{s_}', 100 * m[tag]['aci'], 1)
        P(f'fm.{t}.iscqr{s_}', m[tag]['is_cqr'], 0)
    P(f'fm.{t}.wraw', m['all']['w_raw'], 0)
    P(f'fm.{t}.wcqr', m['all']['w_cqr'], 0)
    if k != 'LightGBM + conformal':
        P(f'fm.{t}.hmin', 100 * min(m['hour_raw']), 1)
        P(f'fm.{t}.hmax', 100 * max(m['hour_raw']), 1)
        P(f'fm.{t}.h12', 100 * m['hour_raw'][12], 1)
        P(f'fm.{t}.h3', 100 * m['hour_raw'][3], 1)
        P(f'fm.{t}.q12', m['hour_q'][12], 0, sign=True)
        P(f'fm.{t}.q3', m['hour_q'][3], 0, sign=True)
        P(f'fm.{t}.c12', 100 * m['hour_cqr'][12], 1)
        d = FMN['dm'][k]
        P(f'fm.{t}.dm', d['dbar'], 0, sign=True)
        P(f'fm.{t}.dmp', d['p'], 3)
    if k in ('Chronos-2', 'TimesFM 2.5', 'TiRex', 'LightGBM + conformal'):
        P(f'fm.{t}.mae', m['mae_median'], 0)

DE = N['de']
for zz, T in (('de', DE), ('ro', DE['ro'])):
    P(f'{zz}.mae', T['mae'], 1)
    P(f'{zz}.maeen', T['mae_enbpi'], 1)
    P(f'{zz}.neg', 100 * T['neg_share'], 1)
    P(f'{zz}.pmin', T['price_min'], 0)
    P(f'{zz}.pmax', T['price_max'], 0)
    P(f'{zz}.qmin', T['qhat_min'], 1)
    P(f'{zz}.qmax', T['qhat_max'], 1)
    for y in ('2020', '2021', '2022', '2023', '2024', '2026'):
        P(f'{zz}.p{y}', T['price'][y], 0)
        P(f'{zz}.q90.{y}', T['q90'][y], 0)
    P(f'{zz}.ratio', T['q90']['2022'] / T['q90']['2020'], 1)
    for k, t in CT.items():
        m = T['m'][k]
        P(f'{zz}.{t}.c', 100 * m['cover'], 1)
        P(f'{zz}.{t}.w', m['width'], 0)
        P(f'{zz}.{t}.is', m['is'], 0)
        P(f'{zz}.{t}.lmin', 100 * m['local_min'], 1)
        V.raw(f'{zz}.{t}.lminday', month(m['local_min_day']))
        P(f'{zz}.{t}.mmin', 100 * m['month_min'], 1)
        V.int(f'{zz}.{t}.m85', m['months_below85'])
        V.int(f'{zz}.{t}.ku', m['kupiec_rej'])
        V.int(f'{zz}.{t}.ch', m['christ_rej'])
        for y in ('2021', '2022', '2023', '2024', '2026'):
            P(f'{zz}.{t}.y{y}', 100 * m['year'][y], 1)
V.int('de.nd', DE['n_days'])
V.int('de.nm', DE['m']['ACI']['n_months'])

MI = N['mini']
P('mi.long', 100 * MI['long_run'], 1)
P('mi.min', 100 * MI['month_min'], 1)
V.raw('mi.minname', month(MI['month_min_name']))
P('mi.max', 100 * MI['month_max'], 1)
V.int('mi.n', MI['months'])
V.int('mi.b85', MI['months_below85'])
V.int('mi.b80', MI['months_below80'])
P('mi.bound', MI['bound'], 3)
P('mi.bmonth', MI['bound_month'], 1)
V.int('mi.T', MI['T'])

# =============================================================================
# OPENING
# =============================================================================
D.frame("Today's question", L(
    ('\\textbf{Question}: can a forecast interval be trusted?',
     ['Chapter 4: the 90\\% interval of quantile LightGBM covered far less than 90\\%',
      'past out-of-sample errors gave intervals close to the nominal level']),
    ('Answer of this chapter',
     ['conformal prediction: calibrate any forecast on its own past errors',
      'a coverage guarantee without a model of the data, under exchangeability']),
    ('Time series break exchangeability',
     ['weighted, adaptive and ensemble versions restore the coverage under drift',
      'tested on Romanian and German prices, the Romanian load, NVIDIA and Bitcoin'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.14cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.12cm, minimum height=0.95cm, inner sep=1.5pt}]
\node[box] (a) {\textbf{1. Split}\\conformal};
\node[box, right=of a] (b) {\textbf{2. Drift,}\\weights};
\node[box, right=of b, fill=IDAred!10, draw=IDAred] (c) {\textbf{3. Case}\\EnbPI};
\node[box, right=of c, fill=IDAred!10, draw=IDAred] (d) {\textbf{4. Case}\\ACI};
\node[box, right=of d] (e) {\textbf{5. PID}\\control};
\node[box, right=of e, fill=IDAred!10, draw=IDAred] (f) {\textbf{6. Case}\\Romania};
\node[box, right=of f, fill=IDAred!10, draw=IDAred] (g) {\textbf{7. Case}\\Germany};
\node[box, right=of g] (h) {\textbf{8. Load,}\\models};
\node[box, right=of h] (k) {\textbf{9. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, e/f, f/g, g/h, h/k} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('The guarantee and its assumption',
     ['split conformal prediction, exchangeability, the coverage theorem']),
    ('What fails in time series, and the repairs',
     ['weighted calibration, EnbPI of \\refXX, adaptive inference of \\refGC',
      'quantile tracking and conformal PID control']),
    ('Evidence and application',
     ['two case studies: Romanian and German--Luxembourg prices',
      'the day-ahead load and the quantiles of foundation models'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Day-ahead protocol (Chapter 1)',
     ['forecasts issued at 12:00 of day $d-1$ for the 24 hours of day $d$',
      'rolling origins, no information from the test period']),
    ('Pooled LightGBM and its quantile version',
     ['point forecast of Chapter 3, 19 quantile models of Chapter 4',
      'sliding 364-day window, refit every 28 days']),
    ('Foundation models (Chapter 1)',
     ['networks pretrained on many series, used without training on the target'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Quantiles and intervals (Chapter 4)',
     ['central $(1 - \\alpha)$ interval $[q_{\\alpha/2}, q_{1 - \\alpha/2}]$',
      'coverage, sharpness, the pinball loss and the interval score']),
    ('Order statistics',
     ['the $k$-th smallest of $n$ values, written $s_{(k)}$',
      'ranks of independent draws from a continuous law are uniform']),
    ('Volatility models (TSA, Chapter 5)',
     ['GARCH(1,1) and its one-step variance forecast'])), 'small')

F('Learning outcomes', L(
    ('State the split conformal guarantee',
     ['its assumption, its proof and its limits']),
    ('Explain why time series violate exchangeability',
     ['and bound the coverage gap of weighted conformal prediction']),
    ('Apply EnbPI, ACI and feedback control',
     ['quantile tracking and conformal PID control',
      'with the published specifications of \\refXX and \\refGC']),
    ('Evaluate intervals under drift',
     ['local coverage, width, interval score, tests of the misses']),
    ('Calibrate the quantiles of a foundation model',
     ['zero-shot forecasts of the Romanian load'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.6cm}' + TB + 'p{4.5cm}' + TB + 'p{2.5cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['Day-ahead electricity price, Romania, hourly, @{dr.first} to @{dr.last} & Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data & drift, all methods',
     'Day-ahead electricity price, Germany--Luxembourg, hourly, the same period & Energy-Charts, data of Bundesnetzagentur, SMARD.de & second case study',
     'Electricity load, Romania, hourly, from 1 January 2023 & Energy-Charts, ENTSO-E transparency data & split conformal, EnbPI, foundation models',
     'NVIDIA (from @{ac.nv.p0}) and Bitcoin (from @{ac.bt.p0}), daily open prices & EODHD (EOD Historical Data) & adaptive inference'],
    size='footnotesize') + L(
    ('Every interval is evaluated out of sample',
     ['calibration scores come from days before the target day'])), 'small')

pframe('Origins of conformal prediction', [
    ('Vovk, Gammerman and Shafer, from the late 1990s',
     ['prediction sets with a guaranteed error rate \\refVGS',
      'developed at Royal Holloway, University of London']),
    ('Split (inductive) version',
     ['one calibration set, no refitting \\refPPVG',
      'regression analysis of \\refLGR']),
    ('Tutorials',
     ['\\refSV, \\refAB'])],
    'holloway', 'Founder\'s Building, Royal Holloway, University of London', h='0.36\\textheight')

# =============================================================================
# 1. SPLIT CONFORMAL PREDICTION
# =============================================================================
D.section('Split conformal prediction')

F('Calibration of an interval forecast', L(
    ('Question of this section',
     ['how can a 90\\% interval be made to cover 90\\% of the time?']),
    ('Starting point: the result of Chapter 4',
     ['quantile LightGBM, interval $[\\hat q_{0.05}, \\hat q_{0.95}]$ of the day-ahead load',
      'the interval is too narrow out of sample']),
    ('Idea',
     ['measure on past forecasts by how much the interval misses',
      'widen every new interval by a quantile of these misses'])), 'small')

chart('Quantile LightGBM intervals before and after split conformal', 'aits_ch5_split', 'AITS_ch5_split', [
    ('Day-ahead load, nominal coverage 90\\%',
     ['left: one week of October 2026, right: coverage by month',
      'calibration on @{sp.ncald} days, test from @{sp.t0} to @{sp.t1}'])],
    h='0.54\\textheight')

interp('the calibration', [
    ('The raw interval covers @{sp.raw}\\% of the test hours',
     ['monthly coverage between @{sp.mminraw}\\% and @{sp.mmaxraw}\\%',
      'mean width @{sp.wraw} MW']),
    ('After calibration it covers @{sp.cqr}\\%',
     ['each bound is moved outwards by @{sp.q} MW',
      'monthly coverage between @{sp.mmincqr}\\% and @{sp.mmaxcqr}\\%']),
    ('Coverage is bought with width',
     ['mean width @{sp.wcqr} MW',
      'interval score @{sp.iscqr} MW against @{sp.israw} MW: the wider interval is better'])])

F('Prediction sets and the coverage target', L(
    ('Data: pairs $Z_i = (X_i, Y_i)$, $i = 1, \\dots, n + 1$',
     ['$X_i$: inputs of forecast $i$, $Y_i$: its target',
      'the first $n$ pairs are observed, $Y_{n+1}$ is to be predicted']),
    ('Prediction set $\\hat C_n(x)$',
     ['a set of values for $Y_{n+1}$, built from the first $n$ pairs',
      'in this chapter an interval']),
    ('Marginal coverage at level $1 - \\alpha$',
     [Eq('P\\left(Y_{n+1} \\in \\hat C_n(X_{n+1})\\right) \\ge 1 - \\alpha'),
      '$\\alpha$: miscoverage level, $\\alpha = 0.1$ for a 90\\% interval',
      'the probability is over all $n + 1$ pairs'])), 'small')

F('Exchangeability', L(
    ('Definition',
     [Eq('(Z_1, \\dots, Z_{n+1}) \\overset{d}{=} (Z_{\\pi(1)}, \\dots, Z_{\\pi(n+1)}) \\quad \\text{for every permutation } \\pi'),
      'the joint law does not depend on the order of the pairs']),
    ('Independent draws from one law are exchangeable',
     ['exchangeability is weaker: draws without replacement also qualify']),
    ('Consequence used by conformal prediction',
     ['the rank of the last pair among all $n + 1$ is uniform',
      'no assumption on the law of $Z_i$ or on the forecasting model'])), 'small')

F('Nonconformity scores', L(
    ('A score measures the misfit of a forecast',
     [Eq('s_i = s(X_i, Y_i), \\qquad \\text{larger } s_i \\text{: worse fit}')]),
    ('Absolute residual of a point forecast $\\hat f$',
     [Eq('s(x, y) = |y - \\hat f(x)|')]),
    ('Scaled residual',
     [Eq('s(x, y) = |y - \\hat f(x)| \\,/\\, \\hat\\sigma(x)'),
      '$\\hat\\sigma(x)$: a forecast of the error scale']),
    ('The score function is fixed before calibration',
     ['$\\hat f$ and $\\hat\\sigma$ are fitted on data not used for the scores'])), 'small')

F('Split conformal prediction', L(
    ('Step 1: fit the forecaster on a training set',
     ['the score function $s$ is then fixed']),
    ('Step 2: scores of $n$ calibration cases',
     ['$s_i = s(X_i, Y_i)$, cases not used in step 1']),
    ('Step 3: the conformal quantile',
     [Eq('\\hat q = s_{(k)}, \\qquad k = \\lceil (n + 1)(1 - \\alpha) \\rceil'),
      '$s_{(k)}$: the $k$-th smallest calibration score',
      '$\\hat q = +\\infty$ if $k > n$']),
    ('Step 4: the prediction set of a new case',
     [Eq('\\hat C_n(x) = \\{y : s(x, y) \\le \\hat q\\} = [\\hat f(x) - \\hat q,\\ \\hat f(x) + \\hat q]'),
      'the interval form holds for the absolute residual'])), 'footnotesize')

F('Worked example: the conformal quantile', L(
    ('Calibration scores: $n = 19$ absolute errors, in MW',
     ['pooled LightGBM, 12:00, the first 19 forecast days of 2025',
      'sorted: @{ex.sorted1},',
      '@{ex.sorted2}']),
    ('Rank for $\\alpha = 0.1$',
     ['$k = \\lceil 20 \\times 0.9 \\rceil = $ @{ex.k}',
      '$\\hat q = s_{(18)} = $ @{ex.q} MW']),
    ('Interval of the next day',
     ['$[\\hat f - $ @{ex.q}$,\\ \\hat f + $ @{ex.q}$]$ MW']),
    ('The rank uses $n + 1$',
     ['the empirical 0.9 quantile would use rank $\\lceil 19 \\times 0.9 \\rceil = 18$ as well',
      'with $n = 9$ the rank is $\\lceil 10 \\times 0.9 \\rceil = 9$: the largest score'])), 'small')

thm('Marginal coverage of split conformal prediction', 'Theorem (\\refVGS; \\refLGR, Theorem 2.2)', [
    ('Assumptions',
     ['the calibration pairs and the new pair $Z_1, \\dots, Z_{n+1}$ are exchangeable',
      'the score function $s$ does not depend on these pairs']),
    ('Claim',
     [Eq('P\\left(Y_{n+1} \\in \\hat C_n(X_{n+1})\\right) \\ge 1 - \\alpha')]),
    ('If the scores are almost surely distinct',
     [Eq('P\\left(Y_{n+1} \\in \\hat C_n(X_{n+1})\\right) \\le 1 - \\alpha + \\frac{1}{n + 1}')])], [
    ('No assumption on the law of the data or on $\\hat f$',
     ['a poor forecaster gives valid but wide intervals'])], 'footnotesize')

F('Proof of the coverage theorem', L(
    ('The scores $s_1, \\dots, s_{n+1}$ are exchangeable',
     ['a fixed function is applied to exchangeable pairs']),
    ('The rank of $s_{n+1}$ among them is uniform',
     [Eq('P\\left(s_{n+1} \\le s_{(k)}^{\\,n+1}\\right) \\ge \\frac{k}{n + 1}'),
      '$s_{(k)}^{\\,n+1}$: the $k$-th smallest of all $n + 1$ scores',
      'equality when there are no ties']),
    ('The same event in terms of the first $n$ scores',
     ['$s_{n+1} \\le s_{(k)}^{\\,n+1}$ holds exactly when $s_{n+1} \\le s_{(k)}$',
      '$s_{(k)}$: the $k$-th smallest of the $n$ calibration scores']),
    ('With $k = \\lceil (n + 1)(1 - \\alpha) \\rceil$',
     [Eq('P(s_{n+1} \\le \\hat q) \\ge \\frac{\\lceil (n + 1)(1 - \\alpha) \\rceil}{n + 1} \\ge 1 - \\alpha')])), 'footnotesize')

F('Size of the calibration set', L(
    ('A finite interval needs $k \\le n$',
     [Eq('n \\ge \\frac{1 - \\alpha}{\\alpha}'),
      '$\\alpha = 0.1$: at least 9 scores, $\\alpha = 0.01$: at least 99']),
    ('Over-coverage is at most $1 / (n + 1)$',
     ['load calibration: $n = $ @{sp.ncal}, coverage at most @{sp.upper}\\%',
      'realised @{sp.cqr}\\%: the test errors were smaller than the calibration errors']),
    ('Coverage given the calibration set \\refVovk',
     [Eq('P\\left(Y_{n+1} \\in \\hat C_n \\mid Z_1, \\dots, Z_n\\right) \\sim \\mathrm{Beta}(n + 1 - l,\\ l), \\qquad l = \\lfloor (n + 1)\\alpha \\rfloor'),
      '5\\% to 95\\% range for $n = 100$: @{beta.a.lo}\\% to @{beta.a.hi}\\%',
      'for $n = 1000$: @{beta.b.lo}\\% to @{beta.b.hi}\\%',
      'distribution charts: ATS, Chapter 13'])), 'footnotesize')

F('Conformalized quantile regression', L(
    ('Start from two quantile forecasts \\refRPC',
     ['$\\hat q_{lo}(x)$ and $\\hat q_{hi}(x)$, levels $\\alpha/2$ and $1 - \\alpha/2$']),
    ('Score: the signed distance to the interval',
     [Eq('s(x, y) = \\max\\left\\{\\hat q_{lo}(x) - y,\\ y - \\hat q_{hi}(x)\\right\\}'),
      'positive outside the interval, negative inside']),
    ('Calibrated interval',
     [Eq('\\hat C_n(x) = \\left[\\hat q_{lo}(x) - \\hat q,\\ \\hat q_{hi}(x) + \\hat q\\right]'),
      '$\\hat q$: the conformal quantile of the calibration scores',
      '$\\hat q < 0$ shrinks an interval that is too wide']),
    ('Abbreviation: CQR',
     ['the interval keeps the shape learned by the quantile model'])), 'small')

F('Point forecast and quantile forecast as starting points', L(
    ('Two calibrated 90\\% intervals of the load',
     ['calibration on the same @{sp.ncald} days, pooled over the 24 hours']),
    ('Absolute residual around the pooled LightGBM',
     ['$\\hat q = $ @{sp.abs.q} MW, constant width @{sp.abs.w} MW',
      'coverage @{sp.abs.c}\\%, interval score @{sp.abs.is} MW']),
    ('CQR around quantile LightGBM',
     ['$\\hat q = $ @{sp.q} MW, mean width @{sp.wcqr} MW',
      'coverage @{sp.cqr}\\%, interval score @{sp.iscqr} MW']),
    ('The width of CQR follows the hour and the day',
     ['narrower at night, wider at midday: a lower interval score'])), 'small')

F('Marginal and conditional coverage', L(
    ('The theorem is marginal',
     ['an average over all cases and all calibration sets']),
    ('Conditional coverage',
     [Eq('P\\left(Y_{n+1} \\in \\hat C_n(X_{n+1}) \\mid X_{n+1} = x\\right) \\ge 1 - \\alpha \\quad \\text{for all } x'),
      'the property a user usually wants']),
    ('Impossibility \\refBCRTa',
     ['no method guarantees it for every law without infinite intervals',
      'for continuous inputs']),
    ('Practical route',
     ['coverage within groups: one calibration set per hour or regime',
      'checked empirically in Sections 6 to 8'])), 'small')

qa([('A colleague calibrates on the training rows',
     ['scores: the residuals of the rows used to fit LightGBM',
      'does the coverage theorem apply?'])],
   [('No',
     ['the score function depends on the calibration pairs',
      'training residuals are smaller than new residuals: not exchangeable',
      'Chapter 4: in-sample coverage far above the out-of-sample one',
      'the calibration cases must be new to the fitted model'])])

recap('split conformal prediction', [
    ('A quantile of past scores widens the interval',
     ['rank $\\lceil (n + 1)(1 - \\alpha) \\rceil$ of $n$ calibration scores']),
    ('Coverage at least $1 - \\alpha$ under exchangeability',
     ['marginal, for any forecaster and any law']),
    ('Load: @{sp.raw}\\% before, @{sp.cqr}\\% after',
     ['the calibration set was close to the test days']),
    ('Next: a calibration set far from the test days',
     ['electricity prices before and during an energy crisis'])])

# =============================================================================
# 2. EXCHANGEABILITY AND ITS FAILURE
# =============================================================================
D.section('Exchangeability and its failure')

pframe('Day-ahead electricity prices', [
    ('Question of this section',
     ['what happens to the guarantee when the data drift?']),
    ('Day-ahead auction of the Romanian bidding zone',
     ['24 hourly prices of day $d$, fixed on day $d - 1$',
      'prices fall below zero in @{dr.neg}\\% of the hours since 2021']),
    ('Energy crisis of 2021 to 2023',
     ['mean price @{dr.p.2020} EUR/MWh in 2020, @{dr.p.2022} in 2022']),
    ('Conformal intervals for prices',
     ['\\refKZ, \\refZDF'])],
    'pylon', '400 kV transmission line, Predelu\\c{s} pass, Romania', h='0.40\\textheight')

chart('A fixed calibration set on day-ahead electricity prices', 'aits_ch5_drift', 'AITS_ch5_drift', [
    ('Top: daily mean price, 7-day average',
     ['shaded: the calibration year 2020',
      'bottom: coverage of the 90\\% interval in a centred 90-day window'])],
    h='0.60\\textheight')

interp('the local coverage', [
    ('The interval is valid where it was calibrated',
     ['threshold $\\hat q$ between @{dr.qmin} and @{dr.qmax} EUR/MWh by hour']),
    ('Coverage collapses with the crisis',
     ['@{dr.c2021}\\% in 2021, @{dr.c2022}\\% in 2022',
      'lowest 90-day window: @{dr.lmin}\\%, around @{dr.lminday}']),
    ('It never recovers',
     ['@{dr.c2024}\\% in 2024, @{dr.c2026}\\% in 2026',
      'the errors of 2020 do not describe later years'])])

F('The expert model of the day-ahead price', L(
    ('Expert model, one regression per hour $h$',
     [Eq('p_{d,h} = \\beta_{h,0} + \\beta_{h,1}\\, p_{d-1,h} + \\beta_{h,2}\\, p_{d-2,h} + \\beta_{h,3}\\, p_{d-7,h} + \\beta_{h,4}\\, p_{d-1,24}'),
      Eq('\\qquad +\\ \\beta_{h,5}\\, p^{\\max}_{d-1} + \\beta_{h,6}\\, p^{\\min}_{d-1} + \\sum_{j=1}^{6} \\beta_{h,6+j}\\, D_{j,d} + \\varepsilon_{d,h}'),
      '$p_{d,h}$: price of hour $h$ on day $d$, $p_{d-1,24}$: last hour of the previous day',
      '$p^{\\max}_{d-1}$, $p^{\\min}_{d-1}$: highest and lowest price of the previous day',
      '$D_{j,d}$: weekday indicators']),
    ('Structure of \\refZW',
     ['benchmark family of the price forecasting literature \\refLMSW']),
    ('Estimation',
     ['least squares on the last 364 days, refitted every day',
      'mean absolute error since 2021: @{cp.mae} EUR/MWh'])), 'footnotesize')

chart('Forecast errors by year and their autocorrelation', 'aits_ch5_scores_year', 'AITS_ch5_drift', [
    ('Scores $s = |p - \\hat p|$ of the expert model',
     ['left: 0.9 quantile by year, the calibration year in amber',
      'right: autocorrelation of the daily mean score, 2021 to 2026'])],
    h='0.50\\textheight')

interp('the scores', [
    ('The law of the scores changes',
     ['0.9 quantile: @{dr.q90.2020} EUR/MWh in 2020, @{dr.q90.2022} in 2022',
      'a factor of @{dr.ratio} in two years']),
    ('The scores are dependent',
     ['autocorrelation @{dr.acf1} at lag 1, @{dr.acf7} at lag 7',
      'band of an independent series: $\\pm$ @{dr.band}']),
    ('Both facts contradict exchangeability',
     ['the last score is not a typical member of the calibration set'])])

F('Sources of non-exchangeability in forecasting', L(
    ('Distribution drift',
     ['the level and scale of the errors change: crises, new technology']),
    ('Serial dependence',
     ['large errors cluster: volatility, weather regimes']),
    ('Model updates',
     ['a refitted forecaster changes the score function']),
    ('Seasonality',
     ['errors differ by hour, weekday and season']),
    ('Consequence',
     ['the rank of the new score is not uniform',
      'coverage can fall below or rise above $1 - \\alpha$'])), 'small')

F('Weighted conformal prediction', L(
    ('Weights on the calibration scores \\refBCRT',
     ['$w_i \\in [0, 1]$, fixed in advance, larger for more relevant cases']),
    ('Normalised weights',
     [Eq('\\tilde w_i = \\frac{w_i}{w_1 + \\dots + w_n + 1}, \\qquad \\tilde w_{n+1} = \\frac{1}{w_1 + \\dots + w_n + 1}')]),
    ('Weighted conformal quantile',
     [Eq('\\hat q = \\inf\\Big\\{q : \\sum_{i=1}^{n} \\tilde w_i\\, \\mathbf{1}\\{s_i \\le q\\} \\ge 1 - \\alpha\\Big\\}'),
      'the new case has weight $\\tilde w_{n+1}$ at $+\\infty$',
      '$\\hat q = +\\infty$ when the weights of the scores sum to less than $1 - \\alpha$']),
    ('Equal weights $w_i = 1$ give split conformal prediction', [])), 'footnotesize')

thm('Coverage without exchangeability', 'Theorem (\\refBCRT, Theorem 2)', [
    ('Assumptions',
     ['fixed weights $w_i \\in [0, 1]$, a score function fitted on other data',
      'no assumption on the joint law of $Z = (Z_1, \\dots, Z_{n+1})$']),
    ('Claim',
     [Eq('P\\left(Y_{n+1} \\in \\hat C_n(X_{n+1})\\right) \\ge 1 - \\alpha - \\sum_{i=1}^{n} \\tilde w_i\\, d_{\\mathrm{TV}}\\!\\left(S(Z), S(Z^i)\\right)'),
      '$Z^i$: the sequence $Z$ with the pairs $i$ and $n + 1$ swapped',
      '$S(Z)$: the vector of the $n + 1$ scores',
      '$d_{\\mathrm{TV}}$: total variation distance between two laws'])], [
    ('The sum is the coverage gap',
     ['zero for exchangeable data, whatever the weights'])], 'footnotesize')

F('Reading the coverage-gap bound', L(
    ('Total variation distance',
     [Eq('d_{\\mathrm{TV}}(P, Q) = \\sup_{A} |P(A) - Q(A)|'),
      'between 0 (same law) and 1 (disjoint supports)']),
    ('Independent pairs \\refBCRT, Lemma 1',
     [Eq('\\text{coverage gap} \\le 2 \\sum_{i=1}^{n} \\tilde w_i\\, d_{\\mathrm{TV}}(Z_i, Z_{n+1})'),
      'each calibration case counts by its weight times its distance to the new case']),
    ('The trade-off',
     ['old cases are far from the new one: give them small weights',
      'small weights leave few effective scores: a wider, noisier quantile']),
    ('The bound cannot be computed from the data',
     ['it guides the choice of weights, it does not certify coverage'])), 'footnotesize')

F('Choice of the weights', L(
    ('Geometric weights',
     [Eq('w_i = \\rho^{\\,n + 1 - i}, \\qquad 0 < \\rho < 1'),
      '$\\rho = 0.99$ in the experiments of \\refBCRT, Section 5',
      'the weight halves every @{w.half} days']),
    ('Rolling window of $m$ cases',
     ['$w_i = 1$ for the last $m$ cases, 0 before']),
    ('Effective calibration size for $\\rho = 0.99$',
     ['the weights sum to @{w.sum} after one year of daily scores',
      'the last 30 days carry @{w.last30}\\% of the mass']),
    ('Covariate shift needs other weights',
     ['likelihood ratios of the inputs \\refTBCR'])), 'small')

F('Worked example: the weighted quantile', L(
    ('Nine scores, oldest first, $\\alpha = 0.2$',
     ['4, 9, 3, 12, 6, 5, 15, 7, 8',
      'weights $w_i = 0.9^{\\,10 - i}$, mass of the new case $\\tilde w_{10} = $ @{we.pinf}']),
    ('Cumulative weight, scores in increasing order',
     ['up to the score 9: @{we.cum9}',
      'up to the score 12: @{we.cum12}, still below 0.8',
      'the score 15 adds @{we.p15}']),
    ('Weighted quantile: @{we.qw}',
     ['unweighted conformal quantile: @{we.qp}']),
    ('Recent large scores count more',
     ['the score 15 is the third most recent'])), 'small')

chart('Fixed, rolling and weighted calibration on the prices', 'aits_ch5_weighted', 'AITS_ch5_drift', [
    ('Top: local coverage, 90-day window',
     ['bottom: mean width of the 90\\% interval, 7-day average',
      'rolling window of 364 days, weights with $\\rho = 0.99$'])],
    h='0.62\\textheight')

interp('the three calibrations', [
    ('An updated calibration set restores coverage',
     ['2021 to 2026: fixed @{w.st.call}\\%, rolling @{w.ro.call}\\%, weighted @{w.we.call}\\%']),
    ('The rolling window reacts slowly',
     ['@{w.ro.c2021}\\% in 2021, lowest 90-day window @{w.ro.lmin}\\%',
      'a year of calm scores outweighs the first weeks of the crisis']),
    ('The weights react faster',
     ['@{w.we.c2021}\\% in 2021, lowest window @{w.we.lmin}\\%',
      'width in 2022: @{w.we.w2022} against @{w.ro.w2022} EUR/MWh']),
    ('Both over-cover after the crisis',
     ['2023: @{w.ro.c2023}\\% and @{w.we.c2023}\\%'])], 'footnotesize')

qa([('Choice of the decay $\\rho$',
     ['a smaller $\\rho$ forgets old scores faster',
      'why not take $\\rho = 0.9$ for electricity prices?'])],
   [('The effective calibration set becomes too small',
     ['the weights sum to less than $\\rho / (1 - \\rho) = 9$',
      'the new case then has a mass above $1/10$ at $+\\infty$',
      'the scores carry less than 0.9 of the mass: the 90\\% quantile is infinite',
      'small $\\rho$: fast adaptation, unstable and wide intervals'])])

recap('exchangeability and its failure', [
    ('A fixed calibration set failed under drift',
     ['@{dr.call}\\% coverage instead of 90\\% on the prices']),
    ('Weighted distances bound the coverage gap',
     ['\\refBCRT: weights times total variation']),
    ('Rolling and weighted calibration help',
     ['@{w.ro.call}\\% and @{w.we.call}\\%, with a delay after each break']),
    ('Next: residuals without a calibration split',
     ['the ensemble method EnbPI'])])

# =============================================================================
# 3. CASE STUDY: ENBPI
# =============================================================================
D.section('Case study: EnbPI')

pframe('Motivation and scope of the case study', [
    ('Question of this section',
     ['can all the data train the model and still calibrate it?']),
    ('\\refXX',
     ['Ensemble batch Prediction Intervals (EnbPI)',
      'bootstrap ensemble, leave-one-out residuals, no refit at test time']),
    ('Their experiments: hourly solar and wind data',
     ['split conformal prediction lost coverage, EnbPI kept it']),
    ('Replication on the Romanian hourly load of 2025',
     ['Algorithm 1 and the settings of their Section 5.1'])],
    'scada', 'Balancing an electrical load in a control room', h='0.36\\textheight')

chart('Coverage and width of EnbPI and split conformal', 'aits_ch5_enbpi', 'AITS_ch5_enbpi', [
    ('Romanian hourly load of 2025, one hour ahead',
     ['training on the first 20\\% of the year, test on @{en.ntest} hours',
      'five target coverages, EnbPI averaged over 10 trials'])],
    h='0.52\\textheight')

interp('the replication', [
    ('EnbPI stays close to every target',
     ['target 90\\%: ridge @{en.er.c90}\\%, random forest @{en.ef.c90}\\%',
      'target 95\\%: @{en.er.c95}\\% and @{en.ef.c95}\\%']),
    ('Split conformal prediction under-covers',
     ['target 90\\%: ridge @{en.sr.c90}\\%, random forest @{en.sf.c90}\\%',
      'it fits on half of the training hours and never updates']),
    ('The finding of the paper is reproduced',
     ['\\refXX, Figure 2: EnbPI near the target, split conformal below it']),
    ('Width depends on the model',
     ['ridge @{en.er.w90} MW, random forest @{en.ef.w90} MW at 90\\%'])], 'footnotesize')

F('EnbPI: ensemble and leave-one-out residuals', L(
    ('Training data $(x_i, y_i)$, $i = 1, \\dots, T$',
     ['$B$ bootstrap samples $S_b$ of size $T$, drawn with replacement',
      'one model $\\hat f^{\\,b}$ fitted on each sample']),
    ('Leave-one-out ensemble predictor of point $i$',
     [Eq('\\hat f_{-i}(x) = \\frac{1}{|\\{b : i \\notin S_b\\}|} \\sum_{b :\\, i \\notin S_b} \\hat f^{\\,b}(x)'),
      'the mean of the models that did not see point $i$']),
    ('Residuals of the training points',
     [Eq('\\hat\\varepsilon_i = |y_i - \\hat f_{-i}(x_i)|, \\qquad i = 1, \\dots, T'),
      'out-of-sample errors without a calibration split']),
    ('\\refXX, Algorithm 1, lines 1 to 10', [])), 'footnotesize')

F('EnbPI: intervals and sliding residuals', L(
    ('Centre of the interval at a test time $t > T$',
     [Eq('\\hat f_{-t}(x_t) = (1 - \\alpha) \\text{ quantile of } \\{\\hat f_{-i}(x_t)\\}_{i=1}^{T}'),
      'Algorithm 1, line 12']),
    ('Interval',
     [Eq('\\hat C_t(x_t) = \\left[\\hat f_{-t}(x_t) \\pm w_t\\right], \\qquad w_t = (1 - \\alpha) \\text{ quantile of the last } T \\text{ residuals}')]),
    ('Feedback after every batch of $s$ test points',
     ['the new residuals $|y_t - \\hat f_{-t}(x_t)|$ replace the oldest ones',
      '$s = 1$: the residual of each hour is known before the next forecast']),
    ('The models are never refitted',
     ['only the residual window moves'])), 'footnotesize')

thm('Approximate coverage of EnbPI', 'Theorem (\\refXX, Theorem 1)', [
    ('Assumption 1: the errors $\\varepsilon_t = y_t - f(x_t)$',
     ['stationary and strongly mixing, summable mixing coefficients (bound $M$)',
      'distribution function Lipschitz with constant $L$']),
    ('Assumption 2: estimation quality',
     ['$\\frac{1}{T} \\sum_{t \\le T} (\\hat\\varepsilon_t - \\varepsilon_t)^2 \\le \\delta_T^2$ with $\\delta_T \\to 0$']),
    ('Claim',
     [Eq('\\left|P\\left(Y_{T+1} \\in \\hat C_{T+1}\\right) - (1 - \\alpha)\\right| \\le 12 \\left(\\tfrac{M}{2}\\right)^{1/3} \\left(\\frac{\\log T}{T}\\right)^{1/3} + 2 (L + 1)\\, \\delta_T^{2/3}')])], [
    ('Exchangeability is replaced by stationary errors',
     ['$f$: the true regression function, estimated consistently',
      'approximate coverage, exact only as $T \\to \\infty$'])], 'footnotesize')

F('Specification of the replication', table(
    TB + 'p{3.0cm}' + TB + 'p{4.3cm}' + TB + 'p{4.0cm}',
    '\\textbf{Element} & \\textbf{\\refXX, Section 5.1} & \\textbf{Replication}',
    ['Data & hourly solar and wind series, one year, 8760 hours & Romanian hourly load, 2025',
     'Inputs $x_t$ & history of $y_t$ (univariate case) & the last 24 hourly values',
     'Training & first 20\\% of the hours & @{en.T} hours, to @{en.tr1}',
     'Ensemble & $B = 30$, mean aggregation & the same',
     'Feedback & $s = 1$ & the same',
     'Models & ridge, random forest & the same settings',
     'Comparison & split conformal, 50:50 split & the same',
     'Trials & 10 & 10'],
    size='footnotesize') + L(
    ('Model settings of the paper',
     ['ridge: penalty by generalised cross-validation, ten values in $[0.0001, 10]$',
      'random forest: ten trees of depth 2, no row resampling'])), 'footnotesize')

chart('Local coverage of EnbPI through the test period', 'aits_ch5_enbpi_local', 'AITS_ch5_enbpi', [
    ('Target coverage 90\\%, centred window of 30 days',
     ['test hours from @{en.t0} to @{en.t1}',
      'solid: EnbPI, dashed: split conformal prediction'])],
    h='0.50\\textheight')

interp('the local coverage of EnbPI', [
    ('EnbPI with ridge stays within a few points',
     ['30-day coverage between @{en.er.lmin}\\% and @{en.er.lmax}\\%']),
    ('Split conformal with ridge drifts below',
     ['between @{en.sr.lmin}\\% and @{en.sr.lmax}\\%']),
    ('A weak model makes the residuals non-stationary',
     ['random forest, mean absolute error @{en.mae.f} MW against @{en.mae.r} MW for ridge',
      'EnbPI with the forest: between @{en.ef.lmin}\\% and @{en.ef.lmax}\\%']),
    ('The sliding window repairs the average coverage',
     ['single months still deviate',
      'Assumption 1 fails when the model misses the seasonal level'])], 'footnotesize')

F('Design choices of EnbPI', L(
    ('Batch size $s$',
     ['$s = 24$, feedback once a day: coverage @{en.s24.c}\\%, width @{en.s24.w} MW',
      '$s = 1$: @{en.er.c90}\\% and @{en.er.w90} MW']),
    ('Centre of the interval',
     ['mean of the leave-one-out predictions: coverage @{en.mean.c}\\%',
      'the form used by \\refXXb']),
    ('No refit',
     ['cheap at test time',
      'the point forecast ages: only the width adapts']),
    ('Number of models',
     ['\\refXX recommend $B$ between 20 and 30'])), 'small')

recap('EnbPI', [
    ('Leave-one-out residuals of a bootstrap ensemble',
     ['all the training data fit the model and calibrate it']),
    ('A sliding residual window follows the errors',
     ['coverage @{en.er.c90}\\% against @{en.sr.c90}\\% for split conformal']),
    ('Guarantee: approximate, for stationary errors',
     ['no protection against a break in the error law']),
    ('Next: a method with a guarantee under any drift',
     ['adaptive conformal inference'])])

# =============================================================================
# 4. CASE STUDY: ADAPTIVE CONFORMAL INFERENCE
# =============================================================================
D.section('Case study: adaptive conformal inference')

pframe('Motivation and scope of the case study', [
    ('Question of this section',
     ['can coverage be controlled without any assumption on the data?']),
    ('\\refGC',
     ['adaptive conformal inference (ACI)',
      'the miscoverage level is updated after every outcome']),
    ('Their example: stock-market volatility',
     ['GARCH(1,1) forecasts, four stocks, Nvidia among them']),
    ('Replication',
     ['their Section 2.2 on NVIDIA and on Bitcoin'])],
    'candes', 'Emmanuel Cand\\`es, co-author of the study', h='0.44\\textheight', wl='0.62', wr='0.34')

chart('Local coverage of fixed and adaptive levels on volatility', 'aits_ch5_aci', 'AITS_ch5_aci', [
    ('Coverage of 90\\% intervals of the squared return',
     ['centred window of 500 days, GARCH(1,1) scores',
      'amber: an independent Bernoulli(0.1) sequence of misses'])],
    h='0.54\\textheight')

interp('the local coverage', [
    ('NVIDIA: the fixed level drifts',
     ['local coverage between @{ac.nv.lminf}\\% and @{ac.nv.lmaxf}\\%, lowest around @{ac.nv.lminday}',
      'ACI: between @{ac.nv.lmina}\\% and @{ac.nv.lmaxa}\\%']),
    ('ACI stays within the range of independent misses',
     ['Bernoulli sequence: @{ac.nv.lminb}\\% to @{ac.nv.lmaxb}\\%']),
    ('Bitcoin: both methods stay near 90\\%',
     ['fixed @{ac.bt.lminf}\\% to @{ac.bt.lmaxf}\\%, ACI @{ac.bt.lmina}\\% to @{ac.bt.lmaxa}\\%']),
    ('Overall coverage hides the difference',
     ['NVIDIA: @{ac.nv.cf}\\% fixed, @{ac.nv.ca}\\% adaptive'])], 'footnotesize')

pframe('Specification of the case study', [
    ('Returns and target \\refGC, Section 2.2',
     ['$R_t = (P_t - P_{t-1}) / P_{t-1}$ of daily open prices $P_t$',
      'target $V_t = R_t^2$']),
    ('GARCH(1,1) on the last 1250 days',
     ['$\\hat\\sigma_t^2 = \\hat\\omega + \\hat\\tau V_{t-1} + \\hat\\beta \\hat\\sigma_{t-1}^2$, refitted every day',
      'model of \\refBol, Gaussian likelihood']),
    ('Score and its quantile',
     ['$S_t = |V_t - \\hat\\sigma_t^2| / \\hat\\sigma_t^2$',
      '$\\hat Q_t(p)$: empirical $p$-quantile of the last 1250 scores']),
    ('Settings',
     ['$\\alpha = 0.1$, step $\\gamma = 0.005$',
      'local coverage over 500 days, their equation (4)'])],
    'nvidia', 'NVIDIA headquarters, Santa Clara', h='0.30\\textheight', wl='0.66', wr='0.32', size='footnotesize')

F('Adaptive conformal inference', L(
    ('Prediction set with a time-varying level $\\alpha_t$',
     [Eq('\\hat C_t(\\alpha_t) = \\left\\{y : S_t(y) \\le \\hat Q_t(1 - \\alpha_t)\\right\\}'),
      '$\\hat Q_t(p) = +\\infty$ for $p > 1$, $-\\infty$ for $p < 0$']),
    ('Miss indicator',
     [Eq('\\mathrm{err}_t = \\mathbf{1}\\left\\{Y_t \\notin \\hat C_t(\\alpha_t)\\right\\}')]),
    ('Update \\refGC, equation (2)',
     [Eq('\\alpha_{t+1} = \\alpha_t + \\gamma\\,(\\alpha - \\mathrm{err}_t)'),
      '$\\gamma > 0$: step size, $\\alpha$: target miscoverage',
      'a miss lowers $\\alpha_t$: the next interval is wider',
      'a covered outcome raises $\\alpha_t$ slightly'])), 'small')

F('Worked example: the update of the level', L(
    ('Start at $\\alpha_t = 0.1$ with $\\gamma = 0.005$', []),
    ('After a miss, $\\mathrm{err}_t = 1$',
     ['$\\alpha_{t+1} = 0.1 + 0.005 \\times (0.1 - 1) = $ @{ac.miss}',
      'the interval uses the $1 - $ @{ac.miss} quantile of the scores']),
    ('After a covered outcome, $\\mathrm{err}_t = 0$',
     ['$\\alpha_{t+1} = 0.1 + 0.005 \\times 0.1 = $ @{ac.cover}']),
    ('Balance',
     ['one miss is offset by nine covered outcomes',
      '$\\alpha_t$ is stationary when the miss rate equals $\\alpha$'])), 'small')

thm('Long-run coverage of ACI', 'Theorem (\\refGC, Proposition 4.1)', [
    ('Assumptions',
     ['none on the data or on the forecaster',
      'sets with $\\hat Q_t(p) = +\\infty$ for $p > 1$ and $-\\infty$ for $p < 0$']),
    ('Claim, with probability one, for every $T$',
     [Eq('\\left|\\frac{1}{T} \\sum_{t=1}^{T} \\mathrm{err}_t - \\alpha\\right| \\le \\frac{\\max\\{\\alpha_1, 1 - \\alpha_1\\} + \\gamma}{T\\,\\gamma}'),
      '$\\alpha_1$: initial level'])], [
    ('The miss rate converges to $\\alpha$ at rate $1/T$',
     ['$\\alpha_1 = 0.1$, $\\gamma = 0.005$: bound @{ac.b250} for $T = 250$, @{ac.b5000} for $T = 5000$']),
    ('NVIDIA, $T = $ @{ac.nv.T}',
     ['realised gap @{ac.nv.gap}, bound @{ac.nv.bound}'])], 'footnotesize')

F('Proof of the long-run bound', L(
    ('The level stays in a bounded range',
     [Eq('\\alpha_t \\in [-\\gamma,\\ 1 + \\gamma] \\quad \\text{for all } t'),
      '\\refGC, Lemma 4.1',
      '$\\alpha_t < 0$ gives an infinite interval, no miss, an increase',
      '$\\alpha_t > 1$ gives an empty set, a miss, a decrease']),
    ('Unroll the update',
     [Eq('\\alpha_{T+1} = \\alpha_1 + \\gamma \\sum_{t=1}^{T} (\\alpha - \\mathrm{err}_t)')]),
    ('Solve for the miss rate',
     [Eq('\\frac{1}{T} \\sum_{t=1}^{T} \\mathrm{err}_t - \\alpha = \\frac{\\alpha_1 - \\alpha_{T+1}}{T\\,\\gamma}'),
      'the numerator is at most $\\max\\{\\alpha_1, 1 - \\alpha_1\\} + \\gamma$ in absolute value'])), 'footnotesize')

F('Scope of the long-run guarantee', L(
    ('An average over time',
     ['no statement about a given day, month or regime']),
    ('Achievable by a trivial rule',
     ['an infinite interval on 9 days of 10 and an empty set on the tenth',
      'the bound holds, the forecast is useless']),
    ('Infinite intervals are possible',
     ['whenever $\\alpha_t \\le 0$, after a run of misses']),
    ('Usefulness comes from the score',
     ['a good forecaster keeps $\\alpha_t$ near $\\alpha$ and the intervals short',
      'ACI then corrects the drift that remains'])), 'small')

chart('The adaptive level on NVIDIA and Bitcoin', 'aits_ch5_aci_alpha', 'AITS_ch5_aci', [
    ('Level $\\alpha_t$ of ACI with $\\gamma = 0.005$',
     ['dashed line: the target $\\alpha = 0.1$'])],
    h='0.50\\textheight')

interp('the adaptive level', [
    ('The level moves away from 0.1 for years',
     ['NVIDIA: between @{ac.nv.amin} and @{ac.nv.amax}',
      'Bitcoin: between @{ac.bt.amin} and @{ac.bt.amax}']),
    ('Low $\\alpha_t$: the score quantile was too small',
     ['NVIDIA around 2016 to 2019, the years where the fixed level under-covers']),
    ('High $\\alpha_t$: the stored scores are too large',
     ['calm periods after volatile ones']),
    ('The level never reached zero',
     ['no infinite interval in either series'])])

chart('The step size of ACI on electricity prices', 'aits_ch5_gamma', 'AITS_ch5_aci', [
    ('ACI on the price scores, 2021 to 2026',
     ['left: local coverage, 90-day window',
      'right: the level $\\alpha_t$ of the hour 12:00'])],
    h='0.52\\textheight')

interp('the step size', [
    ('A small step adapts too slowly',
     ['$\\gamma = 0.0005$: lowest 90-day coverage @{ga.a.lmin}\\%']),
    ('A large step tracks the target closely',
     ['$\\gamma = 0.05$: lowest window @{ga.e.lmin}\\%',
      'the level swings between @{ga.e.amin} and @{ga.e.amax}']),
    ('The price of a large step',
     ['@{ga.e.inf}\\% of the intervals are infinite, @{ga.c.inf}\\% for $\\gamma = 0.005$']),
    ('The bound favours large steps, the user does not',
     ['$\\gamma = 0.005$: lowest window @{ga.c.lmin}\\%, the value of \\refGC',
      'adaptive step sizes: \\refGCb, \\refZDF'])], 'footnotesize')

qa([('Coverage of ACI in one year',
     ['a report states 90\\% coverage over 2000 days',
      'is the coverage of each calendar year also 90\\%?'])],
   [('Not guaranteed',
     ['the bound controls the average over all $T$ days',
      'for $T = 250$ the bound is @{ac.b250}: no information',
      'prices: ACI covered @{cp.ac.y2021}\\% in 2021 and @{cp.ac.y2022}\\% in 2022',
      'local coverage must be reported next to the average'])])

recap('adaptive conformal inference', [
    ('ACI updates the level after every outcome',
     ['$\\alpha_{t+1} = \\alpha_t + \\gamma(\\alpha - \\mathrm{err}_t)$']),
    ('Long-run miss rate $\\alpha$ for any data',
     ['bound of order $1 / (T\\gamma)$, no exchangeability']),
    ('NVIDIA: local coverage within @{ac.nv.lmina}\\% to @{ac.nv.lmaxa}\\%',
     ['fixed level: down to @{ac.nv.lminf}\\%']),
    ('Next: the same feedback applied to the threshold',
     ['quantile tracking and conformal PID control'])])

# =============================================================================
# 5. QUANTILE TRACKING AND CONFORMAL PID CONTROL
# =============================================================================
D.section('Quantile tracking and conformal PID control')

pframe('Feedback control of the threshold', [
    ('Question of this section',
     ['can the threshold itself be steered by the misses?']),
    ('Control view \\refACT',
     ['the coverage error is the signal, the threshold is the input',
      'proportional, integral and derivative terms (PID)']),
    ('Difference from ACI',
     ['ACI moves a level and reads a quantile of stored scores',
      'the controller moves the threshold directly: no infinite intervals'])],
    'governor', 'Centrifugal governor of a Boulton and Watt steam engine', h='0.46\\textheight', wl='0.62', wr='0.34')

chart('Thresholds of the online methods during the energy crisis', 'aits_ch5_pid', 'AITS_ch5_pid', [
    ('Hour 18:00, from @{pi.first} to @{pi.last}',
     ['thin line: the score, the absolute error of the expert model',
      'thresholds of four online methods for the 90\\% interval'])],
    h='0.54\\textheight')

interp('the thresholds', [
    ('The rolling quantile lags behind the scores',
     ['coverage in this window: @{pi.ro.c}\\%']),
    ('ACI jumps to high quantiles of the stored scores',
     ['largest threshold @{pi.ac.max} EUR/MWh, coverage @{pi.ac.c}\\%']),
    ('Quantile tracking moves by fixed steps',
     ['learning rate @{pi.eta} EUR/MWh, coverage @{pi.qt.c}\\%']),
    ('The PID controller adds a forecast of the scores',
     ['median threshold @{pi.pd.med} EUR/MWh, largest @{pi.pd.max} EUR/MWh',
      'coverage @{pi.pd.c}\\%'])], 'footnotesize')

F('Quantile tracking', L(
    ('Update of the threshold',
     [Eq('q_{t+1} = q_t + \\eta\\,(\\mathrm{err}_t - \\alpha), \\qquad \\mathrm{err}_t = \\mathbf{1}\\{s_t > q_t\\}'),
      '\\refACT, equation (7)',
      '$\\eta > 0$: learning rate, in the units of the score',
      'a miss raises the threshold by $\\eta(1 - \\alpha)$, a cover lowers it by $\\eta\\alpha$']),
    ('Online gradient descent on the pinball loss',
     ['$\\mathrm{err}_t - \\alpha$ is minus a subgradient of $\\rho_{1-\\alpha}(s_t - q)$ at $q_t$',
      'the threshold tracks the $1 - \\alpha$ quantile of the scores']),
    ('The proportional term of the controller',
     ['the threshold is always finite'])), 'small')

thm('Long-run coverage of quantile tracking', 'Theorem (\\refACT, Proposition 1)', [
    ('Assumption',
     ['scores in $[-b, b]$ for some finite $b$, no other condition']),
    ('Claim, for every learning rate $\\eta > 0$ and every $T$',
     [Eq('\\left|\\frac{1}{T} \\sum_{t=1}^{T} (\\mathrm{err}_t - \\alpha)\\right| \\le \\frac{b + \\eta}{\\eta\\, T}')])], [
    ('The bound $b$ need not be known',
     ['prices at 18:00: largest score @{pi.b} EUR/MWh, bound @{pi.bound}',
      'realised gap over @{cp.nd} days: @{pi.gap}']),
    ('Choice of $\\eta$',
     ['here 5\\% of the largest calibration score of each hour',
      'small $\\eta$: slow, large $\\eta$: volatile thresholds'])], 'footnotesize')

F('Conformal PID control', L(
    ('Threshold of the controller',
     [Eq('q_{t+1} = \\underbrace{q_{t+1}^{\\mathrm{P}}}_{\\text{quantile tracking}} + \\underbrace{r_t\\Big(\\sum_{i=1}^{t} (\\mathrm{err}_i - \\alpha)\\Big)}_{\\text{integrator}} + \\underbrace{g_{t+1}}_{\\text{scorecaster}}'),
      '$q_{t+1}^{\\mathrm{P}} = q_t^{\\mathrm{P}} + \\eta\\,(\\mathrm{err}_t - \\alpha)$: the quantile-tracking state',
      '\\refACT, equations (3) and (5)']),
    ('Integrator $r_t$',
     [Eq('r_t(x) = K_I \\tan\\!\\left(\\frac{x \\log t}{t\\, C_{\\mathrm{sat}}}\\right)'),
      'grows without bound when the accumulated error persists',
      '$K_I$, $C_{\\mathrm{sat}}$: gain and saturation constants']),
    ('Scorecaster $g_{t+1}$',
     ['a forecast of the next score from past scores',
      'here an AR(1) fitted on the last 364 scores'])), 'footnotesize')

F('Roles of the terms of the controller', L(
    ('Proportional term',
     ['reacts to the last miss']),
    ('Integral term',
     ['corrects a miss rate that stays above or below $\\alpha$',
      'gives long-run coverage for any scorecaster \\refACT, Theorem 1']),
    ('Derivative term, the scorecaster',
     ['anticipates predictable changes of the scores',
      'trend, seasonality, volatility clusters']),
    ('Risk of the scorecaster',
     ['a poor forecast of the scores adds variance to the threshold']),
    ('ACI as a special case',
     ['quantile tracking applied to the level instead of the threshold'])), 'small')

recap('quantile tracking and PID control', [
    ('Feedback on the threshold instead of the level',
     ['$q_{t+1} = q_t + \\eta(\\mathrm{err}_t - \\alpha)$']),
    ('Long-run coverage for bounded scores',
     ['bound $(b + \\eta) / (\\eta T)$, no distributional assumption']),
    ('Integrator and scorecaster refine the tracker',
     ['faster recovery, thresholds that follow the scores']),
    ('Next: all methods on the same data',
     ['two case studies on day-ahead prices'])])

# =============================================================================
# 6. CASE STUDY: ROMANIAN DAY-AHEAD PRICES
# =============================================================================
D.section('Case study: Romanian day-ahead prices')

F('The Romanian market and the design of the comparison', L(
    ('Question of this section',
     ['which method keeps coverage under drift at the lowest width?']),
    ('The regime change of Section 2',
     ['mean price @{ro.p2020} EUR/MWh in 2020, @{ro.p2022} in 2022, @{ro.p2024} in 2024',
      '0.9 quantile of the forecast errors: @{ro.q90.2020}, @{ro.q90.2022} and @{ro.q90.2024} EUR/MWh']),
    ('Design: @{cp.nd} test days, 2021 to 2026',
     ['scores of the expert model, one stream per hour',
      'every method initialised on the scores of 2020']),
    ('Seven methods',
     ['split conformal, rolling window, weighted, ACI, quantile tracking, conformal PID',
      'EnbPI: 30 ridge models on the days before 2021, never refitted'])), 'small')

chart('Coverage and width of seven methods on the Romanian prices', 'aits_ch5_compare_price', 'AITS_ch5_compare', [
    ('90\\% intervals of the price, 2021 to 2026',
     ['left: coverage of all hours, right: mean width'])],
    h='0.54\\textheight')

interp('the comparison', [
    ('Feedback methods reach the target',
     ['ACI @{cp.ac.c}\\%, quantile tracking @{cp.qt.c}\\%, PID @{cp.pd.c}\\%, weighted @{cp.we.c}\\%']),
    ('Window methods fall short',
     ['rolling window @{cp.ro.c}\\%, EnbPI @{cp.en.c}\\%, split conformal @{cp.st.c}\\%']),
    ('Widths are similar among the valid methods',
     ['from @{cp.pd.w} (PID) to @{cp.ac.w} (ACI) EUR/MWh']),
    ('EnbPI without refit loses accuracy',
     ['mean absolute error @{cp.maeen} against @{cp.mae} EUR/MWh for the daily refit',
      'coverage @{cp.en.y2021}\\% in 2021'])], 'footnotesize')

F('Measures of interval quality', L(
    ('Coverage and mean width over the test targets',
     [Eq('\\widehat{\\mathrm{cov}} = \\frac{1}{T} \\sum_{t=1}^{T} \\mathbf{1}\\{y_t \\in \\hat C_t\\}, \\qquad \\bar w = \\frac{1}{T} \\sum_{t=1}^{T} (u_t - l_t)'),
      '$\\hat C_t = [l_t, u_t]$']),
    ('Local coverage in a window of $m$ periods',
     [Eq('\\mathrm{cov}_t^{(m)} = \\frac{1}{m} \\sum_{r = t - m/2 + 1}^{t + m/2} \\mathbf{1}\\{y_r \\in \\hat C_r\\}')]),
    ('Interval score (Chapter 4)',
     [Eq('\\mathrm{IS}_\\alpha = (u - l) + \\tfrac{2}{\\alpha}(l - y)\\,\\mathbf{1}\\{y < l\\} + \\tfrac{2}{\\alpha}(y - u)\\,\\mathbf{1}\\{y > u\\}'),
      'proper: it ranks intervals by width and misses together \\refGR'])), 'footnotesize')

F('Tests of the sequence of misses', L(
    ('Unconditional coverage \\refKup',
     [Eq('\\mathrm{LR}_{uc} = -2 \\log \\frac{\\alpha^{x} (1 - \\alpha)^{T - x}}{\\hat\\pi^{x} (1 - \\hat\\pi)^{T - x}} \\sim \\chi^2(1) \\text{ under } H_0'),
      '$x$: number of misses in $T$ periods, $\\hat\\pi = x / T$',
      '$H_0$: the miss probability is $\\alpha$']),
    ('Independence \\refChr',
     [Eq('\\mathrm{LR}_{ind} = -2 \\log \\frac{L(\\hat\\pi)}{L(\\hat\\pi_{01}, \\hat\\pi_{11})} \\sim \\chi^2(1) \\text{ under } H_0'),
      '$\\hat\\pi_{01}$, $\\hat\\pi_{11}$: miss rates after a cover and after a miss',
      '$L$: likelihood of the miss sequence as a Markov chain',
      '$H_0$: a miss does not change the probability of the next miss'])), 'footnotesize')

chart('Local coverage of the adaptive methods on the Romanian prices', 'aits_ch5_local', 'AITS_ch5_compare', [
    ('90\\% intervals, centred window of 90 days',
     ['five methods, all hours pooled'])],
    h='0.54\\textheight')

interp('the local coverage of the methods', [
    ('Every method has windows far below 90\\%',
     ['lowest 90-day window: ACI @{cp.ac.lmin}\\%, PID @{cp.pd.lmin}\\%, quantile tracking @{cp.qt.lmin}\\%',
      'around @{ro.qt.lminday} for quantile tracking, @{ro.ac.lminday} for ACI']),
    ('Window methods dip much deeper',
     ['rolling window @{cp.ro.lmin}\\%, EnbPI @{cp.en.lmin}\\%']),
    ('Over-coverage follows',
     ['2023: thresholds learned in the crisis stay too wide']),
    ('Months below 85\\% coverage, of @{cp.nm}',
     ['ACI @{cp.ac.m85}, PID @{cp.pd.m85}, rolling window @{cp.ro.m85}, split conformal @{cp.st.m85}'])], 'footnotesize')

chart('Coverage by volatility regime', 'aits_ch5_regime', 'AITS_ch5_compare', [
    ('Test days sorted by the recent mean score',
     ['mean score of the previous 7 days, cut points @{cp.cut1} and @{cp.cut2} EUR/MWh',
      'the regime is known when the forecast is issued'])],
    h='0.50\\textheight')

interp('the regimes', [
    ('Coverage depends on the regime',
     ['rolling window: @{cp.ro.rlo}\\% calm, @{cp.ro.rhi}\\% volatile',
      'split conformal: @{cp.st.rlo}\\% and @{cp.st.rhi}\\%']),
    ('Feedback methods are more even',
     ['ACI: @{cp.ac.rlo}\\%, @{cp.ac.rmid}\\%, @{cp.ac.rhi}\\%',
      'PID: @{cp.pd.rlo}\\%, @{cp.pd.rmid}\\%, @{cp.pd.rhi}\\%']),
    ('Misses still cluster',
     ['independence rejected at 5\\% in @{cp.ac.ch} of 24 hours for ACI',
      'in @{cp.pd.ch} of 24 for the PID controller']),
    ('Test of unconditional coverage by hour',
     ['rejected in @{cp.ac.ku} of 24 hours for ACI, @{cp.ro.ku} for the rolling window'])], 'footnotesize')

qa([('Reported coverage of a conformal method',
     ['a paper reports 90.1\\% coverage on a test set of five years',
      'which further numbers decide whether the intervals are usable?'])],
   [('Coverage over time, within groups, and width',
     ['local coverage: the lowest window, not only the mean',
      'coverage by hour, season or volatility regime',
      'mean width and interval score against a baseline',
      'the share of infinite or empty sets'])])

recap('the Romanian case study', [
    ('Static calibration failed, feedback methods held',
     ['@{cp.st.c}\\% against @{cp.ac.c}\\% (ACI) and @{cp.pd.c}\\% (PID)']),
    ('No method was valid in every window',
     ['lowest 90-day coverage of ACI: @{cp.ac.lmin}\\%']),
    ('Coverage depends on the volatility regime',
     ['misses cluster for every method']),
    ('Next: the same design on a second market',
     ['the day-ahead prices of Germany--Luxembourg'])])

# =============================================================================
# 7. CASE STUDY: GERMAN-LUXEMBOURG DAY-AHEAD PRICES
# =============================================================================
D.section('Case study: German--Luxembourg day-ahead prices')

pframe('The German--Luxembourg market', [
    ('Question of this section',
     ['do the findings of the Romanian case hold on a second market?']),
    ('Bidding zone Germany--Luxembourg',
     ['hourly day-ahead prices over the same period as for Romania',
      'prices below zero in @{de.neg}\\% of the hours since 2021, Romania: @{ro.neg}\\%']),
    ('The same regime change',
     ['mean price @{de.p2020} EUR/MWh in 2020, @{de.p2022} in 2022, @{de.p2024} in 2024',
      'range of the hourly price: @{de.pmin} to @{de.pmax} EUR/MWh']),
    ('The same design as for Romania',
     ['expert model, calibration on 2020, @{de.nd} test days, seven methods'])],
    'eex', 'Seat of the European Energy Exchange, Leipzig', h='0.38\\textheight')

chart('A fixed calibration set on the German prices', 'aits_ch5_de_drift', 'AITS_ch5_de', [
    ('Top: daily mean price, 7-day average',
     ['shaded: the calibration year 2020',
      'bottom: coverage of the 90\\% interval in a centred 90-day window'])],
    h='0.60\\textheight')

interp('the German drift', [
    ('The scores drift as in Romania',
     ['0.9 quantile of the errors: @{de.q90.2020} EUR/MWh in 2020, @{de.q90.2022} in 2022',
      'a factor of @{de.ratio}, against @{ro.ratio} in Romania']),
    ('The fixed interval fails in the same way',
     ['@{de.st.y2021}\\% in 2021, @{de.st.y2022}\\% in 2022, @{de.st.y2024}\\% in 2024',
      'lowest 90-day window: @{de.st.lmin}\\%']),
    ('Its thresholds are slightly larger',
     ['@{de.qmin} to @{de.qmax} EUR/MWh by hour, Romania: @{ro.qmin} to @{ro.qmax}',
      'coverage over the test period: @{de.st.c}\\%, Romania: @{ro.st.c}\\%'])])

chart('Coverage and width of seven methods on the German prices', 'aits_ch5_de_compare', 'AITS_ch5_de', [
    ('90\\% intervals of the price, 2021 to 2026',
     ['left: coverage of all hours, right: mean width'])],
    h='0.54\\textheight')

interp('the German comparison', [
    ('Feedback methods reach the target',
     ['ACI @{de.ac.c}\\%, quantile tracking @{de.qt.c}\\%, PID @{de.pd.c}\\%, weighted @{de.we.c}\\%']),
    ('Window methods fall short',
     ['rolling window @{de.ro.c}\\%, EnbPI @{de.en.c}\\%, split conformal @{de.st.c}\\%']),
    ('Widths of the valid methods',
     ['from @{de.pd.w} (PID) to @{de.ac.w} (ACI) EUR/MWh']),
    ('Interval score, in EUR/MWh',
     ['PID @{de.pd.is}, quantile tracking @{de.qt.is}, weighted @{de.we.is}, ACI @{de.ac.is}',
      'rolling window @{de.ro.is}, EnbPI @{de.en.is}, split conformal @{de.st.is}'])], 'footnotesize')

chart('Local coverage of the adaptive methods on the German prices', 'aits_ch5_de_local', 'AITS_ch5_de', [
    ('90\\% intervals, centred window of 90 days',
     ['five methods, all hours pooled'])],
    h='0.54\\textheight')

interp('the German local coverage', [
    ('The lowest windows open the crisis',
     ['ACI @{de.ac.lmin}\\% around @{de.ac.lminday}, PID @{de.pd.lmin}\\% around @{de.pd.lminday}']),
    ('Window methods dip much deeper',
     ['rolling window @{de.ro.lmin}\\%, EnbPI @{de.en.lmin}\\%']),
    ('Months below 85\\% coverage, of @{de.nm}',
     ['ACI @{de.ac.m85}, PID @{de.pd.m85}, rolling window @{de.ro.m85}, split conformal @{de.st.m85}']),
    ('Tests of the misses, hours rejected of 24',
     ['unconditional coverage: ACI @{de.ac.ku}, rolling window @{de.ro.ku}',
      'independence: ACI @{de.ac.ch}, PID @{de.pd.ch}'])], 'footnotesize')

F('The two markets compared', table(
    'lrrrrrr',
    ' & \\multicolumn{3}{c}{\\textbf{Romania}} & \\multicolumn{3}{c}{\\textbf{Germany--Luxembourg}} \\\\\n\\textbf{Method} & \\textbf{Cov.} & \\textbf{Width} & \\textbf{Low} & \\textbf{Cov.} & \\textbf{Width} & \\textbf{Low}',
    ['Split conformal & @{ro.st.c} & @{ro.st.w} & @{ro.st.lmin} & @{de.st.c} & @{de.st.w} & @{de.st.lmin}',
     'Rolling window & @{ro.ro.c} & @{ro.ro.w} & @{ro.ro.lmin} & @{de.ro.c} & @{de.ro.w} & @{de.ro.lmin}',
     'Weighted & @{ro.we.c} & @{ro.we.w} & @{ro.we.lmin} & @{de.we.c} & @{de.we.w} & @{de.we.lmin}',
     'ACI & @{ro.ac.c} & @{ro.ac.w} & @{ro.ac.lmin} & @{de.ac.c} & @{de.ac.w} & @{de.ac.lmin}',
     'Quantile tracking & @{ro.qt.c} & @{ro.qt.w} & @{ro.qt.lmin} & @{de.qt.c} & @{de.qt.w} & @{de.qt.lmin}',
     'Conformal PID & @{ro.pd.c} & @{ro.pd.w} & @{ro.pd.lmin} & @{de.pd.c} & @{de.pd.w} & @{de.pd.lmin}',
     'EnbPI & @{ro.en.c} & @{ro.en.w} & @{ro.en.lmin} & @{de.en.c} & @{de.en.w} & @{de.en.lmin}'],
    size='footnotesize') + L(
    ('90\\% intervals, 2021 to 2026',
     ['Cov.: coverage in \\%, Width: mean width in EUR/MWh',
      'Low: lowest coverage of a 90-day window, in \\%'])), 'footnotesize')

interp('the two markets', [
    ('The same ranking of the methods',
     ['feedback and weights near 90\\%, windows below, the fixed set far below']),
    ('The fixed set fails more in Romania',
     ['@{ro.st.c}\\% against @{de.st.c}\\%: the calibration errors of 2020 were smaller',
      '0.9 quantile in 2020: @{ro.q90.2020} against @{de.q90.2020} EUR/MWh']),
    ('Intervals are wider in Romania',
     ['ACI: @{ro.ac.w} against @{de.ac.w} EUR/MWh, model error @{ro.mae} against @{de.mae} EUR/MWh']),
    ('The worst period of ACI differs',
     ['Romania: @{ro.ac.lmin}\\% around @{ro.ac.lminday}, Germany--Luxembourg: @{de.ac.lmin}\\% around @{de.ac.lminday}',
      'a second break in Romania after the crisis'])], 'footnotesize')

recap('the German case study', [
    ('The findings do not depend on one market',
     ['fixed set @{de.st.c}\\%, ACI @{de.ac.c}\\%, PID @{de.pd.c}\\%']),
    ('Levels differ with the market',
     ['width, the size of the failure, the date of the worst window']),
    ('Long-run validity with local shortfalls in both',
     ['lowest 90-day coverage of ACI: @{ro.ac.lmin}\\% and @{de.ac.lmin}\\%']),
    ('Next: the day-ahead load and pretrained models',
     ['delayed feedback, pooled thresholds, zero-shot quantiles'])])

# =============================================================================
# 8. DAY-AHEAD LOAD AND FOUNDATION-MODEL QUANTILES
# =============================================================================
D.section('Day-ahead load and foundation-model quantiles')

F('Intervals for the day-ahead load', L(
    ('Questions of this section',
     ['what changes when the last outcome is not yet known?',
      'are zero-shot quantiles calibrated on the Romanian load?']),
    ('Online methods on the load',
     ['pooled LightGBM of Chapter 3, absolute errors as scores',
      'calibration from @{cl.c0}, @{cl.nd} test days from @{cl.first}']),
    ('Quantiles of three foundation models',
     ['raw coverage by hour, then calibration by hour'])), 'small')

chart('Online conformal methods on the Romanian load', 'aits_ch5_compare_load', 'AITS_ch5_compare', [
    ('Pooled LightGBM, 90\\% intervals',
     ['@{cl.nd} forecast days from @{cl.first}, left: coverage and mean width',
      'right: coverage by hour of a rolling window, pooled or by hour'])],
    h='0.52\\textheight')

interp('the load comparison', [
    ('A calmer series: every method is close',
     ['split conformal @{cl.st.c}\\%, rolling @{cl.ro.c}\\%, weighted @{cl.we.c}\\%',
      'ACI @{cl.ac.c}\\%, quantile tracking @{cl.qt.c}\\%']),
    ('Widths differ by a few per cent',
     ['@{cl.ro.w} MW (rolling) to @{cl.qt.w} MW (quantile tracking)']),
    ('One threshold for all hours hides a failure',
     ['overall @{cl.pool.c}\\%, but @{cl.pool.min}\\% at @{cl.pool.hmin} and @{cl.pool.max}\\% at @{cl.pool.hmax}']),
    ('One threshold per hour evens it out',
     ['between @{cl.hmin}\\% and @{cl.hmax}\\% by hour'])], 'footnotesize')

F('Delayed feedback in day-ahead forecasting', L(
    ('The forecast of day $d$ is issued at 12:00 of $d - 1$',
     ['the load of $d - 1$ is observed only until 11:00']),
    ('Scores available at the issue',
     [Eq('\\{s_{j,h} : j \\le d - 2\\}'),
      'the scores of day $d - 1$ arrive one day late']),
    ('Updates with a delay of one day',
     [Eq('\\alpha_{d} = \\alpha_{d-1} + \\gamma\\,(\\alpha - \\mathrm{err}_{d-2})'),
      'the same shift for rolling windows and quantile tracking']),
    ('Prices need no delay',
     ['the prices of $d - 1$ are published on $d - 2$']),
    ('A leak to avoid',
     ['using the score of $d - 1$ gives intervals that cannot be issued'])), 'small')


F('Quantile forecasts of foundation models', L(
    ('Three pretrained models',
     ['Chronos-2 \\refChrTwo, TimesFM 2.5 \\refDKS, TiRex \\refAPK',
      'each returns the deciles 0.1 to 0.9 of every horizon']),
    ('Protocol of Chapter 1',
     ['issue at 12:00 of $d - 1$, context of the last @{fm.ctx} days',
      'horizons 13 to 36 hours: the 24 hours of day $d$']),
    ('Interval studied',
     ['$[\\hat q_{0.1}, \\hat q_{0.9}]$, nominal coverage 80\\%',
      'calibration of such models: \\refADS'])), 'small')

chart('Coverage by hour of the zero-shot quantiles', 'aits_ch5_fm_hour', 'AITS_ch5_fm', [
    ('Coverage of the 80\\% interval by target hour',
     ['@{fm.nd} forecast days from @{fm.first} to @{fm.last}',
      'left: raw quantiles, right: after conformal calibration by hour'])],
    h='0.54\\textheight')

interp('the coverage by hour', [
    ('Overall coverage is close to 80\\%',
     ['Chronos-2 @{fm.c2.raw}\\%, TimesFM 2.5 @{fm.tf.raw}\\%, TiRex @{fm.tx.raw}\\%',
      'quantile LightGBM: @{fm.qg.raw}\\%']),
    ('It hides a pattern by hour',
     ['TimesFM 2.5: @{fm.tf.h3}\\% at 03:00, @{fm.tf.h12}\\% at 12:00',
      'TiRex: @{fm.tx.h3}\\% and @{fm.tx.h12}\\%, Chronos-2: @{fm.c2.h3}\\% and @{fm.c2.h12}\\%']),
    ('Too wide at night, too narrow at midday',
     ['the midday load depends on solar output, unknown to the models']),
    ('Calibration by hour flattens the profile',
     ['12:00 after calibration: @{fm.tf.c12}\\% (TimesFM 2.5), @{fm.tx.c12}\\% (TiRex)'])], 'footnotesize')

F('Pretraining overlap and the evaluation period', L(
    ('A zero-shot test needs unseen data',
     ['a series inside the pretraining corpus inflates the accuracy',
      'its errors would also be too small: optimistic intervals']),
    ('First release of the weights',
     ['TiRex: 26 May 2025, TimesFM 2.5: 2 September 2025',
      'Chronos-2: 30 October 2025']),
    ('Targets after all three releases',
     ['@{fm.nafter} days from @{fm.after}',
      'no released model can have seen them']),
    ('Results on these days',
     ['raw coverage: @{fm.c2.raw.af}\\%, @{fm.tf.raw.af}\\%, @{fm.tx.raw.af}\\%',
      'the same picture as on all @{fm.nd} days'])), 'small')

F('Online conformalized quantile regression', L(
    ('CQR score of each target hour',
     [Eq('s_{d,h} = \\max\\left\\{\\hat q_{0.1,d,h} - y_{d,h},\\ y_{d,h} - \\hat q_{0.9,d,h}\\right\\}')]),
    ('Threshold: one rolling window per hour',
     [Eq('\\hat q_{d,h} = \\text{conformal quantile of } \\{s_{j,h} : d - 1 - m \\le j \\le d - 2\\}'),
      '$m = $ @{fm.cal} days, level $\\alpha = 0.2$, delay of one day']),
    ('Calibrated interval',
     [Eq('\\left[\\hat q_{0.1,d,h} - \\hat q_{d,h},\\ \\hat q_{0.9,d,h} + \\hat q_{d,h}\\right]')]),
    ('Thresholds learned at 03:00 and 12:00, in MW',
     ['TimesFM 2.5: @{fm.tf.q3} and @{fm.tf.q12}',
      'TiRex: @{fm.tx.q3} and @{fm.tx.q12}',
      'negative at night: the interval is narrowed'])), 'footnotesize')

chart('Coverage and interval score before and after calibration', 'aits_ch5_fm_cover', 'AITS_ch5_fm', [
    ('80\\% intervals of the day-ahead load',
     ['@{fm.nd} forecast days, light bars: raw quantiles, full bars: calibrated',
      'LightGBM + conformal: point forecast with absolute-residual scores'])],
    h='0.54\\textheight')

interp('the calibrated intervals', [
    ('All calibrated intervals cover about 80\\%',
     ['Chronos-2 @{fm.c2.cqr}\\%, TimesFM 2.5 @{fm.tf.cqr}\\%, TiRex @{fm.tx.cqr}\\%',
      'quantile LightGBM @{fm.qg.cqr}\\%, from @{fm.qg.raw}\\% raw']),
    ('Calibration lowers the interval score',
     ['TimesFM 2.5: @{fm.tf.israw} to @{fm.tf.iscqr} MW, TiRex: @{fm.tx.israw} to @{fm.tx.iscqr} MW',
      'quantile LightGBM: @{fm.qg.israw} to @{fm.qg.iscqr} MW']),
    ('The foundation models keep their order',
     ['Chronos-2 stays first: @{fm.c2.iscqr} MW',
      'LightGBM + conformal: @{fm.lg.iscqr} MW'])], 'footnotesize')

F('Comparison with the trained model', L(
    ('Interval score against LightGBM + conformal',
     ['Diebold--Mariano test on the daily score, HAC variance with 6 lags (Chapter 1)',
      'mean difference in MW and $p$-value']),
    ('Results',
     ['Chronos-2: @{fm.c2.dm}, $p = $ @{fm.c2.dmp}',
      'TiRex: @{fm.tx.dm}, $p = $ @{fm.tx.dmp}',
      'TimesFM 2.5: @{fm.tf.dm}, $p = $ @{fm.tf.dmp}',
      'quantile LightGBM: @{fm.qg.dm}, $p = $ @{fm.qg.dmp}']),
    ('Reading',
     ['Chronos-2 is not separated from the trained model at the 5\\% level',
      'TimesFM 2.5 is significantly worse']),
    ('One series, one protocol',
     ['benchmarks over many series: Chapters 10, 11 and 13'])), 'small')

F('Limits of conformal calibration', L(
    ('Calibration shifts the bounds',
     ['it cannot reorder the forecasts or sharpen the centre']),
    ('The width inherits the quality of the model',
     ['a poor quantile model gives valid but wide intervals']),
    ('One level at a time',
     ['a calibrated 80\\% interval says nothing about the 95\\% interval',
      'the deciles do not reach beyond 0.1 and 0.9']),
    ('One horizon at a time',
     ['24 calibrated hours do not give a 80\\% band for the whole day',
      'joint coverage needs the dependence between hours (Chapter 4)'])), 'small')

recap('load and foundation-model quantiles', [
    ('Zero-shot intervals: near 80\\% on average',
     ['and far from it by hour: @{fm.tf.h12}\\% to @{fm.tf.h3}\\% for TimesFM 2.5']),
    ('Online CQR by hour repairs the profile',
     ['a rolling window of @{fm.cal} days, one-day delay']),
    ('Calibration is cheap and model-free',
     ['it needs only past forecasts and outcomes']),
    ('Next: how AI tools fit into this research',
     ['the discovery loop of the chapter'])])

# =============================================================================
# 9. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('The open question of the chapter', L(
    ('Which guarantee matters for a decision?',
     ['long-run coverage holds for ACI on any data',
      'its lowest 90-day coverage on the prices was @{cp.ac.lmin}\\%']),
    ('Candidate answers',
     ['coverage within regimes known in advance',
      'faster feedback: step sizes that adapt to the drift',
      'better scores: a forecaster of the error scale']),
    ('What an answer requires',
     ['the same streams of scores for every method',
      'local and conditional coverage, width, tests of the misses'])))

F('What AI can contribute: the discovery loop', L(
    ('Literature',
     ['prompt: ``List conformal methods with guarantees under distribution shift.\'\'',
      'every DOI and theorem number is checked against the source']),
    ('Hypothesis and code',
     ['prompt: ``Implement ACI with delayed feedback for day-ahead forecasts.\'\'',
      'prompt: ``Write a test that fails if a threshold uses a future score.\'\'']),
    ('Robustness and critique',
     ['prompt: ``Which assumption of each coverage theorem fails on these data?\'\'']),
    ('Report',
     ['numbers come from the code'])), 'footnotesize')

F('What the human checks', L(
    ('The statement of each guarantee',
     ['marginal, conditional or long-run, and under which assumptions']),
    ('The information set',
     ['scores, weights and step sizes fixed with past data only',
      'the delay between a forecast and its outcome']),
    ('The evaluation',
     ['coverage over time and by group, not one average',
      'width and interval score next to the coverage'])))

chart('Mini-case: monthly coverage of ACI on the prices', 'aits_ch5_mini', 'AITS_ch5_compare', [
    ('Constructed claim of an assistant',
     ['``ACI guarantees 90\\% coverage, so every month is covered at 90\\%\'\'',
      'check: coverage of the 90\\% interval in each of @{mi.n} months'])],
    h='0.48\\textheight')

interp('the mini-case', [
    ('The long-run coverage is as stated',
     ['@{mi.long}\\% over @{mi.T} days, bound on the gap @{mi.bound}']),
    ('The monthly coverage is not',
     ['from @{mi.min}\\% (@{mi.minname}) to @{mi.max}\\%',
      '@{mi.b85} of @{mi.n} months below 85\\%, @{mi.b80} below 80\\%']),
    ('The theorem explains why',
     ['for $T = 30$ days the bound is @{mi.bmonth}: no constraint at all']),
    ('Correct statement',
     ['the average miss rate converges to 10\\%',
      'no period of fixed length is guaranteed'])])

F('Project idea', L(
    ('Conformal intervals for a European series',
     ['a price or load series, day-ahead protocol with the correct delay',
      'split, weighted, ACI, quantile tracking and EnbPI on the same scores']),
    ('Replication target',
     ['\\refZDF on French prices, or \\refGC on other assets']),
    ('Doctoral extension',
     ['intervals for the 24 hours jointly',
      'or conditional coverage by regime with a proof or a counterexample']),
    ('Data',
     ['Energy-Charts (prices, load), EODHD series of the course'])))

F('Key takeaways', L(
    ('Split conformal calibrates any forecast',
     ['marginal coverage $1 - \\alpha$ under exchangeability']),
    ('Time series are not exchangeable',
     ['a fixed calibration set covered @{dr.call}\\% of the Romanian prices',
      'and @{de.st.c}\\% of the German--Luxembourg prices']),
    ('Weights bound the coverage gap',
     ['by weighted total variation distances \\refBCRT']),
    ('Feedback gives long-run coverage for any data',
     ['ACI and quantile tracking, bounds of order $1/T$']),
    ('Long-run is not local or conditional',
     ['report coverage over time and by group, with the width']),
    ('Zero-shot quantiles need calibration by hour', [])))

import re as _re                                                   # noqa: E402
with open(os.path.abspath(__file__)) as _fh:
    _src = _fh.read()
USED = {k for k in __import__('ch5_common').R if _re.search(r'\\\\ref' + k + r'(?![A-Za-z])', _src)}
D.references(bib(USED), per=11)
D.write(V)
