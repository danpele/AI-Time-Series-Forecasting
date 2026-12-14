r"""
build_chapter4.py -- Chapter 4 of AITS (lecture): probabilistic forecasting, quantiles, distributions and proper
scoring rules
==================================================================================================================
Every number @{key} comes from Quantlets/Ch_04/ch4_numbers.json (generate_all_charts.py); none is typed by hand,
except the facts of the cited papers, stated on the slide.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter4_<slug>.tex
Run:
  python3 Quantlets/Ch_04/generate_all_charts.py
  python3 latex/build_chapter4.py && python3 latex/aits_build.py compile 4
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo           # noqa: E402
from ch4_common import REFS, bib, load, date                       # noqa: E402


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
    'raftery': ('ch4_raftery.jpg', C + 'Adrian_Raftery.jpg', 'Photo: RJRyder (2024); CC BY-SA 4.0; Wikimedia Commons'),
    'ecmwf': ('ch4_ecmwf.jpg', C + 'European_Centre_for_Medium-Range_Weather_Forecasts.jpg',
              'Photo: James Hutchinson (2020); CC BY-SA 4.0; Wikimedia Commons'),
    'scada': ('ch4_scada.jpg', C + 'US_Navy_110328-N-OJ170-009_Hideji_Kawasaki_operates_the_supervisory_control_and_data_acquisition_(SCADA)_system_to_balance_an_electrical_load_insid.jpg',
              'Photo: Joe Schmitt, U.S. Navy (2011); public domain; Wikimedia Commons'),
    'pylon': ('ch1_pylon_predelus.jpg', C + 'Delta_pylon_Pasul_Predelu\\%C8\\%99_RO_2018_-_1.jpg', 'Photo: Drprv (2018); CC BY-SA 3.0; Wikimedia Commons'),
    'walmart': ('ch2_walmart.jpg', C + 'Walmart_Supercenter,_Yucca_Valley.jpg', 'Photo: YosemiteYamper (2023); CC BY-SA 4.0; Wikimedia Commons'),
}


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.60', wr='0.36', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


D = Deck(4, 'lecture', refs=REFS)
TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# NUMBERS
# =============================================================================
N = load()
V = Values()
P = V.put

PB = N['pinball']
for t in ('0.1', '0.5', '0.9'):
    P(f'pb.q{t[-1]}', PB['levels'][t]['quantile'], 2)
P('pb.mean', PB['mean'], 1)
EX = PB['example']
for i, v in enumerate(EX['loss']):
    P(f'pb.l{i + 1}', v, 2)
P('pb.m7', EX['mean'], 2)
P('pb.m5', EX['mean_q5'], 2)

PR = N['proper']
P('pr.crps1', PR['crps_at1'], 3)
P('pr.crps2', PR['crps_at2'], 3)
P('pr.log1', PR['logs_at1'], 3)
P('pr.log2', PR['logs_at2'], 3)
P('pr.lin1', PR['lin_at1'], 3)
P('pr.lin02', PR['lin_at02'], 3)

WC = N['worked_crps']
P('wc.exact', WC['exact'], 4)
P('wc.q19', WC['q19'], 4)
P('wc.q999', WC['q999'], 4)
P('wc.cdf', WC['cdf'], 4)
P('wc.pdf', WC['pdf'], 4)

G = N['gbr']
GT = {'Ideal': 'id', 'Climatological': 'cl', 'Unfocused': 'un', "Hamill's": 'ha'}
for k, t in GT.items():
    f = G['f'][k]
    P(f'g.{t}.crps', f['crps'], 3)
    P(f'g.{t}.logs', f['logs'], 3)
    P(f'g.{t}.w90', f['width90'], 2)
    P(f'g.{t}.w50', f['width50'], 2)
    P(f'g.{t}.c90', 100 * f['cover90'], 1)
    P(f'g.{t}.c50', 100 * f['cover50'], 1)
    P(f'g.{t}.pmin', f['pit_min'], 2)
    P(f'g.{t}.pmax', f['pit_max'], 2)
    for key in ('crps', 'logs', 'width90', 'width50', 'cover90', 'cover50'):
        V.raw(f'g.{t}.paper.{key}', f"{G['paper'][key][k]:g}")
V.int('g.n', G['n'])

LD = N['load']
V.int('l.n', LD['n_days'])
V.raw('l.first', date(LD['first']))
V.raw('l.last', date(LD['last']))
MT = {'Seasonal naive + past errors': 'sn', 'LightGBM + past errors': 'lg', 'Linear quantile regression': 'lq',
      'Quantile LightGBM': 'qg', 'Network, Gaussian output': 'ng', 'Network, Student-t output': 'nt'}
for k, t in MT.items():
    m = LD['m'][k]
    P(f'l.{t}.crps', m['crps'], 0)
    P(f'l.{t}.c90', 100 * m['cover90'], 1)
    P(f'l.{t}.c50', 100 * m['cover50'], 1)
    P(f'l.{t}.w90', m['width90'], 0)
    P(f'l.{t}.is90', m['is90'], 0)
    P(f'l.{t}.mae', m['median_mae'], 0)
    P(f'l.{t}.tails', 100 * m['pit_tails'], 1)
    P(f'l.{t}.r05', m['reliab'][0], 2)
    P(f'l.{t}.r95', m['reliab'][-1], 2)
    P(f'l.{t}.h12', m['crps_hour'][12], 0)
    P(f'l.{t}.h3', m['crps_hour'][3], 0)
    if k != 'Quantile LightGBM':
        d = LD['dm'][k]
        P(f'l.{t}.dm', d['dbar'], 1, sign=True)
        P(f'l.{t}.dmt', d['hln'], 2, sign=True)
        P(f'l.{t}.dmp', d['p'], 3)
P('l.ng.logs', LD['m']['Network, Gaussian output']['logs'], 2)
P('l.nt.logs', LD['m']['Network, Student-t output']['logs'], 2)
P('l.nu', LD['nu_median'], 1)
P('l.dmnet', LD['dm_net']['dbar'], 1, sign=True)
P('l.dmnetp', LD['dm_net']['p'], 2)
IS = LD['insample']
P('in.c', 100 * IS['cover_in'], 1)
P('in.w', IS['width_in'], 0)
P('in.mi', IS['mae_in'], 0)
P('in.mo', IS['mae_out'], 0)
V.int('in.n', IS['n_rows'])
P('l.pb05', LD['m']['LightGBM + past errors']['pinball'][0] / LD['m']['Quantile LightGBM']['pinball'][0], 2)
P('l.pb50', LD['m']['LightGBM + past errors']['pinball'][9] / LD['m']['Quantile LightGBM']['pinball'][9], 2)
P('l.pb95', LD['m']['LightGBM + past errors']['pinball'][-1] / LD['m']['Quantile LightGBM']['pinball'][-1], 2)

FN = N['fan']
V.raw('fan.first', date(FN['first']))
V.raw('fan.last', date(FN['last']))
P('fan.in90', 100 * FN['inside90'], 1)
P('fan.wmean', FN['width90_mean'], 0)
P('fan.wmin', FN['width90_min'], 0)
P('fan.wmax', FN['width90_max'], 0)

CR = N['crossing']
P('cr.ql', 100 * CR['Linear quantile regression']['share'], 1)
P('cr.qg', 100 * CR['Quantile LightGBM']['share'], 1)
P('cr.ql.pairs', 100 * CR['Linear quantile regression']['pairs'], 1)
P('cr.qg.pairs', 100 * CR['Quantile LightGBM']['pairs'], 1)
P('cr.ql.size', CR['Linear quantile regression']['size_mw'], 0)
P('cr.qg.size', CR['Quantile LightGBM']['size_mw'], 0)
P('cr.qg.u', CR['Quantile LightGBM']['crps_unsorted'], 1)
P('cr.qg.s', CR['Quantile LightGBM']['crps_sorted'], 1)

PA = N['paths']
P('pa.es.i', PA['es']['ind'], 0)
P('pa.es.d', PA['es']['day'], 0)
P('pa.vs.i', PA['vs']['ind'], 2)
P('pa.vs.d', PA['vs']['day'], 2)
P('pa.c.i', 100 * PA['cover_total']['ind'], 1)
P('pa.c.d', 100 * PA['cover_total']['day'], 1)
P('pa.w.i', PA['width_total']['ind'], 0)
P('pa.w.d', PA['width_total']['day'], 0)
P('pa.dmes', PA['dm_es']['hln'], 1)
P('pa.dmvs', PA['dm_vs']['hln'], 1)
P('pa.corr', PA['corr_adjacent'], 2)
P('pa.corr023', PA['corr_0_23'], 2)
V.int('pa.M', PA['n_paths'])

M5 = N['m5']
V.int('m5.n', M5['n_items'])
V.raw('m5.first', date(M5['first_test']))
V.raw('m5.last', date(M5['last_test']))
M5T = {'Empirical quantiles, last 28 days': 'emp', 'Poisson around the 28-day mean': 'pma',
       'Negative binomial around the 28-day mean': 'nma', 'Poisson around LightGBM (Tweedie)': 'plg',
       'Negative binomial around LightGBM (Tweedie)': 'nlg'}
for k, t in M5T.items():
    P(f'm5.{t}', M5['wspl'][k], 4)
    P(f'm5.{t}.c', 100 * M5['cover95'][k], 1)
    P(f'm5.{t}.l005', M5['by_level'][k][0], 3)
    P(f'm5.{t}.l995', M5['by_level'][k][-1], 3)
P('m5.od', 100 * M5['share_overdispersed'], 1)
P('m5.r', M5['r_median'], 2)
P('m5.pit.p0', M5['pit']['Poisson around LightGBM (Tweedie)'][0], 2)
P('m5.pit.p9', M5['pit']['Poisson around LightGBM (Tweedie)'][-1], 2)
P('m5.pit.n0', M5['pit']['Negative binomial around LightGBM (Tweedie)'][0], 2)
P('m5.pit.n9', M5['pit']['Negative binomial around LightGBM (Tweedie)'][-1], 2)

# =============================================================================
# OPENING
# =============================================================================
D.frame("Today's question", L(
    ('\\textbf{Question}: how uncertain is tomorrow\'s load?',
     ['Chapter 3: one number per hour, the best point forecast',
      'a grid operator also needs the range it must be ready for']),
    ('Answer of this chapter',
     ['forecast a distribution: quantiles, a density or sample paths',
      'judge it with proper scoring rules, calibration and sharpness']),
    ('Every method is tested on real data',
     ['the Romanian load, M5 sales and a landmark simulation study'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.25cm, minimum height=0.95cm}]
\node[box] (a) {\textbf{1. Distri-}\\\textbf{butions}};
\node[box, right=of a] (b) {\textbf{2. Pinball}\\loss};
\node[box, right=of b] (c) {\textbf{3. Scoring}\\rules};
\node[box, right=of c, fill=IDAred!10, draw=IDAred] (d) {\textbf{4. Case}\\calibration};
\node[box, right=of d] (e) {\textbf{5. Load}\\forecasts};
\node[box, right=of e] (f) {\textbf{6. Distri-}\\\textbf{butional}\\heads};
\node[box, right=of f] (g) {\textbf{7. Sample}\\paths};
\node[box, right=of g] (h) {\textbf{8. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, e/f, f/g, g/h} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('What a probabilistic forecast is',
     ['quantiles, intervals, densities and sample paths']),
    ('How to judge it',
     ['the pinball loss, proper scoring rules',
      'calibration and sharpness: the case of \\refGBR']),
    ('How to produce it',
     ['quantile regression and quantile LightGBM',
      'networks with a distributional output, count laws',
      'sample paths for the whole forecast day'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Day-ahead protocol (Chapter 1)',
     ['forecasts issued at 12:00 of day $d-1$ for the 24 hours of day $d$',
      'rolling origins, a sliding 364-day window, refit every 28 days']),
    ('Pooled direct LightGBM (Chapter 3)',
     ['one model for the 24 target hours, the hour as a feature',
      'lags, calendar, holidays, Fourier terms, rolling means']),
    ('M5 sales (Chapter 3)',
     ['store CA\\_1, department FOODS\\_3, 28 test days',
      'global LightGBM with the Tweedie loss'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Probability (TSA, Chapter 1)',
     ['distribution function, density, quantile function',
      'normal, Student-$t$, Poisson and negative binomial laws']),
    ('Estimation',
     ['maximum likelihood, the negative log-likelihood as a loss']),
    ('Forecast comparison (Chapter 1)',
     ['loss differentials, the Diebold--Mariano test'])), 'small')

F('Learning outcomes', L(
    ('Define the forms of a probabilistic forecast',
     ['distribution, quantiles, intervals, density, sample paths']),
    ('Derive why the pinball loss elicits a quantile',
     ['and fit linear and boosted quantile models']),
    ('Evaluate forecasts with proper scoring rules',
     ['log score, CRPS, interval score, energy and variogram scores']),
    ('Separate calibration from sharpness',
     ['PIT histograms, reliability diagrams, replicate \\refGBR']),
    ('Train distributional outputs',
     ['Gaussian, Student-$t$, Poisson and negative binomial laws'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.4cm}' + TB + 'p{4.8cm}' + TB + 'p{2.4cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['Electricity load, Romania (hourly), from 1 January 2023 & Energy-Charts (Fraunhofer ISE), ENTSO-E transparency data & quantiles, scores, paths',
     'M5 sales: store CA\\_1, department FOODS\\_3, @{m5.n} products, daily & M5 competition data (Walmart) & count laws',
     'Simulated forecasters, @{g.n} cases & the design of \\refGBR & calibration'],
    size='footnotesize') + L(
    ('Load: @{l.n} forecast days',
     ['from @{l.first} to @{l.last}', '24 hours each, 19 quantile levels'])), 'small')

# =============================================================================
# 1. PROBABILISTIC FORECASTS
# =============================================================================
D.section('Probabilistic forecasts')

F('Point and distributional forecasts', L(
    ('Chapters 1 to 3 forecast one number per target',
     ['the conditional mean or median of $Y_{t+h}$ given the information $\\mathcal{F}_t$']),
    ('A probabilistic forecast is a whole law',
     [Eq('F_{t+h|t}(y) = P\\left(Y_{t+h} \\le y \\mid \\mathcal{F}_t\\right)'),
      '$F_{t+h|t}$: predictive distribution function of the target $Y_{t+h}$',
      '$\\mathcal{F}_t$: information available at the issue time $t$']),
    ('The point forecast is one functional of it',
     ['mean, median or another quantile'])), 'small')

chart('A week of probabilistic day-ahead load forecasts', 'aits_ch4_fan', 'AITS_ch4_load', [
    ('Quantile LightGBM, issued at 12:00 of $d - 1$',
     ['shaded: central 50\\%, 70\\% and 90\\% intervals, line: median',
      'week from @{fan.first} to @{fan.last}'])],
    h='0.5\\textheight')

interp('the fan chart', [
    ('The interval width changes with the hour',
     ['90\\% interval: from @{fan.wmin} to @{fan.wmax} MW, mean @{fan.wmean} MW']),
    ('The observed load stays inside most of the time',
     ['@{fan.in90}\\% of the 168 hours fall in the 90\\% interval']),
    ('One week proves nothing',
     ['coverage and scores are judged on @{l.n} days in Section 5'])])

pframe('Probabilistic forecasting in weather and energy', [
    ('Weather services issue ensembles',
     ['many model runs from perturbed initial states',
      'the spread of the runs measures the uncertainty']),
    ('Energy forecasting followed',
     ['GEFCom2014: load, price, wind and solar tracks \\refHPFZ',
      'every track scored by the pinball loss of quantiles']),
    ('Theory of evaluation',
     ['\\refGR, \\refGBR, \\refGK'])],
    'ecmwf', 'European Centre for Medium-Range Weather Forecasts (ECMWF), Reading', h='0.40\\textheight')

F('Forms of a probabilistic forecast', L(
    ('Quantiles at chosen levels',
     [Eq('q_\\tau = F^{-1}(\\tau) = \\inf\\{y : F(y) \\ge \\tau\\}, \\qquad 0 < \\tau < 1'),
      '$\\tau$: quantile level, $F^{-1}$: generalised inverse of $F$']),
    ('Central interval with nominal coverage $1 - \\alpha$',
     ['$[q_{\\alpha/2}, q_{1 - \\alpha/2}]$, for example $[q_{0.05}, q_{0.95}]$ for 90\\%']),
    ('A parametric density $f(y \\mid \\theta)$',
     ['the model outputs the parameters $\\theta$, for example $(\\mu, \\sigma)$']),
    ('Sample paths',
     ['$M$ joint draws of all horizons, for multivariate questions'])), 'small')

F('The newsvendor decision and the predictive distribution', L(
    ('Choose an amount $q$ before $Y$ is known',
     ['under-provision costs $c_u$ per unit, over-provision $c_o$ per unit']),
    ('Expected cost and its minimiser',
     [Eq('C(q) = c_u\\, E(Y - q)^+ + c_o\\, E(q - Y)^+, \\qquad q^* = F^{-1}\\!\\left(\\frac{c_u}{c_u + c_o}\\right)'),
      '$(x)^+ = \\max(x, 0)$',
      'derivative: $C\'(q) = -c_u(1 - F(q)) + c_o F(q) = 0$']),
    ('Worked example',
     ['$c_u = 3$, $c_o = 1$: the optimal amount is the 0.75 quantile',
      'a point forecast cannot serve this decision'])), 'small')

qa([('Reserve purchase for tomorrow\'s peak hour',
     ['a shortfall costs four times as much as a surplus',
      'which quantile of the load forecast should be bought?'])],
   [('The 0.8 quantile',
     ['$c_u / (c_u + c_o) = 4 / (4 + 1) = 0.8$',
      'the median would leave a 50\\% chance of a costly shortfall'])])

recap('probabilistic forecasts', [
    ('A probabilistic forecast is a predictive law',
     ['quantiles, intervals, densities or sample paths']),
    ('Decisions with asymmetric costs need quantiles',
     ['the newsvendor solution is the quantile $c_u / (c_u + c_o)$']),
    ('Next: the loss that targets a quantile',
     ['the pinball loss'])])

# =============================================================================
# 2. QUANTILES AND THE PINBALL LOSS
# =============================================================================
D.section('Quantiles and the pinball loss')

chart('Expected value of the pinball loss', 'aits_ch4_pinball', 'AITS_ch4_scores', [
    ('Left: the loss of an error $u = y - q$ for three levels',
     ['right: expected loss when $Y$ follows a gamma law with shape 2 and scale 1',
      'dotted lines: the true quantiles of that law'])],
    h='0.5\\textheight')

interp('the pinball loss', [
    ('The loss is asymmetric for $\\tau \\ne 0.5$',
     ['level 0.9: an under-forecast costs 9 times as much as an over-forecast']),
    ('Each expected loss is lowest at the quantile',
     ['0.1: @{pb.q1}, 0.5: @{pb.q5}, 0.9: @{pb.q9}',
      'the mean of the law is @{pb.mean}: the median differs from the mean']),
    ('A skewed law spaces the quantiles unevenly',
     ['the upper quantile is farther from the median than the lower one'])])

F('The pinball loss', L(
    ('Definition for the level $\\tau$',
     [Eq('\\rho_\\tau(u) = u\\,(\\tau - \\mathbf{1}\\{u < 0\\}) = \\max\\{\\tau u,\\, (\\tau - 1) u\\}, \\qquad u = y - q'),
      '$q$: quantile forecast, $y$: observation, $\\mathbf{1}\\{\\cdot\\}$: indicator']),
    ('Special case $\\tau = 0.5$',
     ['$\\rho_{0.5}(u) = |u| / 2$: half the absolute error']),
    ('Other names',
     ['quantile loss, check function, quantile score'])), 'small')

F('Elicitation of the quantile by the pinball loss', L(
    ('Expected loss of the forecast $q$ when $Y \\sim F$',
     [Eq('L(q) = E\\,\\rho_\\tau(Y - q) = \\tau \\int_q^{\\infty} (y - q)\\, dF(y) + (1 - \\tau) \\int_{-\\infty}^{q} (q - y)\\, dF(y)')]),
    ('First-order condition',
     [Eq('L\'(q) = -\\tau\\,(1 - F(q)) + (1 - \\tau)\\, F(q) = F(q) - \\tau = 0'),
      'the minimiser is $q^* = F^{-1}(\\tau)$',
      '$L$ is convex in $q$']),
    ('Consequence',
     ['minimising the average pinball loss estimates a quantile'])), 'small')

F('Worked example: the pinball loss', L(
    ('Observations $y = (3, 5, 4, 8, 6)$, $\\tau = 0.9$, $q = 7$',
     ['$y < q$ except $y = 8$: losses $(1 - 0.9)(7 - y)$ for the first four',
      'loss of $y = 8$: $0.9 \\times (8 - 7)$',
      'losses: @{pb.l1}, @{pb.l2}, @{pb.l3}, @{pb.l4}, @{pb.l5}']),
    ('Average loss',
     ['$q = 7$: @{pb.m7}', '$q = 5$, the sample median: @{pb.m5}']),
    ('Reading',
     ['a 0.9 quantile forecast must sit near the top of the sample',
      'the median is penalised heavily for the observation 8'])), 'small')

F('Linear quantile regression (1/2)', L(
    ('\\refKB: one linear model per level',
     [Eq('\\hat\\beta_\\tau = \\arg\\min_{\\beta} \\sum_{i=1}^{n} \\rho_\\tau\\left(y_i - x_i^{\\top}\\beta\\right), \\qquad \\hat q_\\tau(x) = x^{\\top}\\hat\\beta_\\tau'),
      '$x_i$: features of case $i$, $\\beta$: coefficients, $n$: training cases']),
    ('A linear programme',
     ['the residuals are split into positive and negative parts',
      'solved by the simplex or an interior-point method']),
    ('No distributional assumption',
     ['heteroscedasticity appears as different slopes across levels'])), 'small')

F('Linear quantile regression (2/2)', L(
    ('Properties',
     ['equivariance: the $\\tau$-quantile of $a + bY$ is $a + b\\,\\hat q_\\tau$ for $b > 0$',
      'about $n\\tau$ residuals are negative and $n(1 - \\tau)$ positive']),
    ('Design for the load',
     ['the features of Chapter 3: lags, rolling means, holidays, Fourier terms',
      'hour and weekday as indicator variables, an intercept']),
    ('Limit',
     ['the quantiles are linear in the features: no interactions'])), 'small')

F('Quantile gradient boosting', L(
    ('Boosting (Chapter 3) with the pinball loss',
     [Eq('g_i = \\frac{\\partial \\rho_\\tau(y_i - f_i)}{\\partial f_i} = \\mathbf{1}\\{y_i < f_i\\} - \\tau'),
      '$f_i$: current prediction, $g_i$: gradient fitted by the next tree']),
    ('The gradient only knows the side of the error',
     ['LightGBM resets each leaf to the $\\tau$-quantile of its residuals \\refLGBdoc']),
    ('One model per level',
     ['19 levels $\\tau = 0.05, 0.10, \\dots, 0.95$ in this chapter',
      'the features and settings of the pooled model of Chapter 3'])), 'small')

F('Crossing of separately estimated quantiles', L(
    ('Nothing ties the 19 models together',
     ['each level is fitted on its own',
      'the fitted $\\hat q_{0.55}(x)$ can fall below $\\hat q_{0.50}(x)$']),
    ('A crossing is an invalid forecast',
     ['a distribution function cannot decrease']),
    ('Rearrangement \\refCFG',
     ['sort the forecast quantiles of each case in increasing order',
      'the sorted curve is a valid quantile function',
      'it is never farther from the true curve than the unsorted one'])), 'small')

chart('Quantile crossing in the day-ahead load forecasts', 'aits_ch4_crossing', 'AITS_ch4_load', [
    ('Forecasts with at least one crossing',
     ['share among the 19 levels, by target hour, before sorting',
      '@{l.n} forecast days'])],
    h='0.5\\textheight')

interp('the crossings', [
    ('Crossings are frequent for both models',
     ['linear quantile regression: @{cr.ql}\\% of the forecasts',
      'quantile LightGBM: @{cr.qg}\\% of the forecasts']),
    ('They are small',
     ['mean size: @{cr.ql.size} MW (linear), @{cr.qg.size} MW (LightGBM)']),
    ('Sorting fixes them and lowers the score',
     ['CRPS of quantile LightGBM: @{cr.qg.u} MW unsorted, @{cr.qg.s} MW sorted',
      'every quantile forecast in this chapter is sorted'])])

recap('quantiles and the pinball loss', [
    ('The pinball loss is minimised by the quantile',
     ['$F(q) = \\tau$ at the optimum']),
    ('Quantile models: linear and boosted',
     ['one model per level, sorted afterwards']),
    ('Next: scoring a whole distribution',
     ['proper scoring rules'])])

# =============================================================================
# 3. PROPER SCORING RULES
# =============================================================================
D.section('Proper scoring rules')

chart('Expected scores of a Gaussian forecast', 'aits_ch4_proper', 'AITS_ch4_scores', [
    ('The truth is $Y \\sim N(0, 1)$, the forecast is $N(0, s^2)$',
     ['expected score against the forecast standard deviation $s$',
      'dot: the minimum of each curve, dashed line: $s = 1$'])],
    h='0.48\\textheight')

interp('the expected scores', [
    ('Log score and CRPS are lowest at $s = 1$',
     ['CRPS: @{pr.crps1} at $s = 1$, @{pr.crps2} at $s = 2$',
      'log score: @{pr.log1} at $s = 1$, @{pr.log2} at $s = 2$']),
    ('The linear score keeps falling as $s \\to 0$',
     ['@{pr.lin1} at $s = 1$, @{pr.lin02} at $s = 0.2$',
      'it rewards a forecast that is too sharp']),
    ('A score must make honesty optimal',
     ['this is the definition of a proper scoring rule'])])

F('Scoring rules and propriety', L(
    ('A scoring rule $S(F, y)$ is a loss',
     ['$F$: forecast distribution, $y$: observation, lower is better']),
    ('Expected score when $Y \\sim G$',
     [Eq('S(F, G) = E_{Y \\sim G}\\, S(F, Y)')]),
    ('Proper and strictly proper \\refGR',
     [Eq('S(G, G) \\le S(F, G) \\quad \\text{for all } F, G'),
      'strictly proper: equality only if $F = G$',
      'the forecaster minimises the expected score by reporting the true belief'])), 'small')

F('The logarithmic score', L(
    ('Definition',
     [Eq('\\mathrm{LogS}(F, y) = -\\log f(y)'),
      '$f$: density of $F$',
      'the negative log-likelihood of one observation']),
    ('Strictly proper and local',
     ['depends only on the density at the observed value']),
    ('Sensitive to the tails',
     ['$f(y) \\to 0$ gives an unbounded score',
      'undefined for quantile forecasts without a density'])), 'small')

F('The continuous ranked probability score', L(
    ('Definition \\refMW',
     [Eq('\\mathrm{CRPS}(F, y) = \\int_{-\\infty}^{\\infty} \\left(F(z) - \\mathbf{1}\\{y \\le z\\}\\right)^2 dz'),
      'squared distance between the forecast and the step at $y$']),
    ('Kernel form \\refGR',
     [Eq('\\mathrm{CRPS}(F, y) = E|X - y| - \\tfrac{1}{2} E|X - X\'|'),
      '$X, X\'$: independent draws from $F$']),
    ('Properties',
     ['strictly proper for laws with a finite mean',
      'in the units of $y$',
      'equals $|\\hat y - y|$ for a point forecast $\\hat y$'])), 'small')

F('CRPS of a Gaussian forecast', L(
    ('Closed form for $F = N(\\mu, \\sigma^2)$ \\refGR',
     [Eq('\\mathrm{CRPS}(F, y) = \\sigma \\left[ z\\,(2\\Phi(z) - 1) + 2\\varphi(z) - \\frac{1}{\\sqrt{\\pi}} \\right], \\qquad z = \\frac{y - \\mu}{\\sigma}'),
      '$\\Phi$, $\\varphi$: standard normal distribution and density']),
    ('Worked example: $\\mu = 0$, $\\sigma = 1$, $y = 1$',
     ['$\\Phi(1) = $ @{wc.cdf}, $\\varphi(1) = $ @{wc.pdf}',
      '$\\mathrm{CRPS} = 1 \\times (2 \\times$ @{wc.cdf} $- 1) + 2 \\times$ @{wc.pdf} $- 0.5642 = $ @{wc.exact}'])), 'small')

F('CRPS as an integral of pinball losses', L(
    ('Quantile decomposition',
     [Eq('\\mathrm{CRPS}(F, y) = 2 \\int_0^1 \\rho_\\tau\\left(y - F^{-1}(\\tau)\\right) d\\tau'),
      '\\refLT, \\refGRan']),
    ('Approximation with $K$ levels $\\tau_1, \\dots, \\tau_K$',
     [Eq('\\mathrm{CRPS}(F, y) \\approx \\frac{2}{K} \\sum_{k=1}^{K} \\rho_{\\tau_k}\\left(y - \\hat q_{\\tau_k}\\right)')]),
    ('Worked example, $N(0, 1)$ at $y = 1$',
     ['exact: @{wc.exact}', '19 levels from 0.05 to 0.95: @{wc.q19}', '999 levels: @{wc.q999}',
      'the 19-level grid misses the tails beyond 0.05 and 0.95']),
    ('Every quantile model gets a CRPS',
     ['this is how the methods of Section 5 are compared'])), 'small')

F('Scores used by benchmarks', L(
    ('Weighted quantile loss (WQL) \\refAST',
     [Eq('\\mathrm{WQL} = \\frac{\\sum_{t} \\frac{2}{K}\\sum_{k} \\rho_{\\tau_k}\\left(y_t - \\hat q_{\\tau_k, t}\\right)}{\\sum_t |y_t|}'),
      'the quantile CRPS summed over the targets, divided by the summed $|y|$']),
    ('Interval score of $[l, u]$ \\refWin',
     [Eq('\\mathrm{IS}_\\alpha = (u - l) + \\tfrac{2}{\\alpha}(l - y)\\,\\mathbf{1}\\{y < l\\} + \\tfrac{2}{\\alpha}(y - u)\\,\\mathbf{1}\\{y > u\\}'),
      '$[l, u]$: central $(1 - \\alpha)$ interval',
      'width plus a penalty for misses',
      'averaged over several intervals: weighted interval score (WIS) \\refBRGR'])), 'footnotesize')

F('The linear score as an improper score', L(
    ('Definition',
     [Eq('\\mathrm{LinS}(F, y) = -f(y)'),
      'rewards a high density at the observation']),
    ('Expected value for $Y \\sim N(0, 1)$, $F = N(0, s^2)$',
     [Eq('E\\,\\mathrm{LinS} = -\\frac{1}{\\sqrt{2\\pi(1 + s^2)}}'),
      'decreasing in $s \\to 0$: the most overconfident forecast wins']),
    ('Lesson',
     ['a score that looks reasonable can reward dishonest forecasts',
      'use only proper scores to rank probabilistic forecasts'])), 'small')

qa([('A forecaster paid for coverage',
     ['the pay rises as the coverage of the 90\\% interval nears 90\\%',
      'can a useless forecast reach a perfect pay?'])],
   [('Yes',
     ['an interval that is wide on 90\\% of the days and empty on the rest',
      'or the climatological interval, the same on every day',
      'coverage alone is not a proper score',
      'the interval score is'])])

recap('proper scoring rules', [
    ('Proper scores make the true belief optimal',
     ['log score, CRPS, pinball, interval score']),
    ('CRPS links distributions and quantiles',
     ['twice the integral of the pinball losses']),
    ('Next: what a good score is made of',
     ['calibration and sharpness'])])

# =============================================================================
# 4. CASE STUDY: CALIBRATION AND SHARPNESS
# =============================================================================
D.section('Case study: calibration and sharpness')

pframe('Motivation and scope of the case study', [
    ('\\refGBR',
     ['what does it mean for a forecast to be good?',
      'the PIT histogram was the standard check of calibration']),
    ('Their simulation study',
     ['four forecasters of the same Gaussian process',
      'all four pass the PIT check, only one is ideal']),
    ('Replication',
     ['the design of their Table 1, @{g.n} cases'])],
    'raftery', 'Adrian Raftery, co-author of the study', h='0.42\\textheight')

F('Probability integral transform', L(
    ('Definition \\refDaw, \\refDGT',
     [Eq('U_t = F_t(Y_t)'),
      '$F_t$: forecast distribution, $Y_t$: observation']),
    ('If $F_t$ is the true law, $U_t$ is uniform on $[0, 1]$',
     ['the PIT histogram should be flat']),
    ('Shapes of departure',
     ['U-shape: intervals too narrow, hump: too wide',
      'slope: biased forecasts']),
    ('Count data: the randomised PIT \\refCGH',
     ['$U = F(y - 1) + V\\,(F(y) - F(y - 1))$, $V$ uniform'])), 'small')

F('Specification of the simulation study', table(
    TB + 'p{2.8cm}' + TB + 'p{8.4cm}', '\\textbf{Forecaster} & \\textbf{Forecast $F_t$} (nature: $G_t = N(\\mu_t, 1)$, $\\mu_t \\sim N(0, 1)$)',
    ['Ideal & $N(\\mu_t, 1)$',
     'Climatological & $N(0, 2)$, the unconditional law',
     'Unfocused & $\\tfrac{1}{2}\\{N(\\mu_t, 1) + N(\\mu_t + \\tau_t, 1)\\}$, $\\tau_t = \\pm 1$ with probability $\\tfrac12$ each',
     "Hamill's & $N(\\mu_t + \\delta_t, \\sigma_t^2)$, $(\\delta_t, \\sigma_t^2) = (\\tfrac12, 1), (-\\tfrac12, 1)$ or $(0, \\tfrac{169}{100})$, probability $\\tfrac13$ each"],
    size='footnotesize') + L(
    ('Table 1 of \\refGBR',
     ['@{g.n} independent cases $t$, observation $Y_t \\sim G_t$'])), 'small')

chart('PIT histograms of the four forecasters', 'aits_ch4_gbr_pit', 'AITS_ch4_gbr', [
    ('@{g.n} simulated cases, 10 bins',
     ['dashed line: the uniform density'])],
    h='0.42\\textheight')

interp('the PIT histograms', [
    ('All four histograms are essentially flat',
     ['bin heights: ideal @{g.id.pmin} to @{g.id.pmax}, Hamill\'s @{g.ha.pmin} to @{g.ha.pmax}']),
    ('Only the ideal forecaster uses $\\mu_t$',
     ['the climatological forecaster ignores it',
      'the unfocused and Hamill\'s forecasters add random biases']),
    ('A flat PIT is necessary, not sufficient',
     ['this is the main point of \\refGBR'])])

F('Modes of calibration', L(
    ('Probabilistic calibration \\refGBR',
     [Eq('\\frac{1}{T}\\sum_{t=1}^{T} G_t\\left(F_t^{-1}(p)\\right) \\to p \\quad \\text{for all } p \\in (0, 1)'),
      '$G_t$: true law at time $t$',
      'equivalent to a uniform PIT']),
    ('Marginal calibration',
     ['the average forecast law equals the average true law']),
    ('In the simulation',
     ['ideal and climatological: both modes',
      'unfocused: probabilistic only',
      'Hamill\'s: probabilistic up to an error of at most 0.0032'])), 'small')

chart('Scores and sharpness of the four forecasters', 'aits_ch4_gbr_scores', 'AITS_ch4_gbr', [
    ('Mean CRPS and width of the 90\\% interval',
     ['@{g.n} simulated cases'])],
    h='0.42\\textheight')

interp('the scores', [
    ('CRPS ranks the ideal forecaster first',
     ['ideal @{g.id.crps}, Hamill\'s @{g.ha.crps}, unfocused @{g.un.crps}, climatological @{g.cl.crps}',
      'Table 5 of the paper: @{g.id.paper.crps}, @{g.ha.paper.crps}, @{g.un.paper.crps}, @{g.cl.paper.crps}']),
    ('The ideal forecaster is also the sharpest',
     ['90\\% widths: @{g.id.w90}, @{g.ha.w90}, @{g.un.w90}, @{g.cl.w90}',
      'Table 4: @{g.id.paper.width90}, @{g.ha.paper.width90}, @{g.un.paper.width90}, @{g.cl.paper.width90}']),
    ('Coverage cannot separate them',
     ['90\\% coverage: @{g.id.c90}\\%, @{g.ha.c90}\\%, @{g.un.c90}\\%, @{g.cl.c90}\\%'])], 'footnotesize')

interp('the log score', [
    ('The log score gives the same ranking',
     ['ideal @{g.id.logs}, Hamill\'s @{g.ha.logs}, unfocused @{g.un.logs}, climatological @{g.cl.logs}',
      'Table 5: @{g.id.paper.logs}, @{g.ha.paper.logs}, @{g.un.paper.logs}, @{g.cl.paper.logs}']),
    ('Proper scores reward both properties',
     ['calibration and sharpness together',
      'the ideal forecast is calibrated and the sharpest']),
    ('The ranking and widths are reproduced',
     ['small differences come from the random draws'])])

F('The sharpness principle', L(
    ('\\refGBR, Section 2.4',
     ['maximise the sharpness of the predictive law',
      'subject to calibration']),
    ('Sharpness',
     ['concentration of the forecast law: a property of the forecast alone',
      'measured by the mean width of central intervals']),
    ('Calibration',
     ['statistical consistency of forecasts and observations',
      'a joint property of the forecast and the data']),
    ('Proper scores reward both at once',
     ['a sharp but miscalibrated forecast is penalised'])), 'small')

F('Reliability diagram of quantile forecasts', L(
    ('For each level $\\tau_k$, the hit rate',
     [Eq('\\hat p_k = \\frac{1}{T} \\sum_{t=1}^{T} \\mathbf{1}\\left\\{y_t \\le \\hat q_{\\tau_k, t}\\right\\}'),
      'calibrated quantiles: $\\hat p_k \\approx \\tau_k$, on the diagonal']),
    ('Reading',
     ['points below the diagonal at high levels: upper quantiles too low',
      'points above it at low levels: lower quantiles too high']),
    ('PIT bins of a quantile grid',
     ['the share of $y_t$ between $\\hat q_{\\tau_k}$ and $\\hat q_{\\tau_{k+1}}$',
      'should equal $\\tau_{k+1} - \\tau_k$'])), 'small')

recap('calibration and sharpness', [
    ('Four forecasters, four flat PIT histograms',
     ['calibration alone cannot rank them']),
    ('Proper scores rank them correctly',
     ['they reward sharpness subject to calibration']),
    ('Next: the same tools on the Romanian load',
     ['six methods, @{l.n} forecast days'])])

# =============================================================================
# 5. PROBABILISTIC DAY-AHEAD FORECASTS OF THE LOAD
# =============================================================================
D.section('Probabilistic forecasts of the Romanian load')

pframe('Uncertainty in day-ahead load', [
    ('The system operator balances supply and load',
     ['reserves are bought for the likely range of the error',
      'an upper quantile of tomorrow\'s load sets the reserve']),
    ('The question of this section',
     ['which method gives the best predictive distribution?',
      'scored on @{l.n} forecast days by CRPS, coverage and PIT']),
    ('Same protocol as Chapters 1 and 3',
     ['issue at 12:00 of $d-1$, the 24 hours of $d$',
      'sliding 364-day window, refit every 28 days'])],
    'scada', 'Balancing an electrical load in a control room', h='0.36\\textheight')

F('Probabilistic methods of the comparison', table(
    TB + 'p{3.8cm}' + TB + 'p{7.4cm}', '\\textbf{Method} & \\textbf{Predictive distribution}',
    ['Seasonal naive + past errors & $y_{T-168}$ plus the empirical quantiles of its past errors',
     'LightGBM + past errors & pooled LightGBM of Chapter 3 plus the empirical quantiles of its past errors',
     'Linear quantile regression & \\refKB, 19 levels, the features of Chapter 3',
     'Quantile LightGBM & 19 pinball-loss models, the features of Chapter 3',
     'Network, Gaussian output & two hidden layers of 64 units, outputs $(\\mu, \\sigma)$',
     'Network, Student-$t$ output & the same network, outputs $(\\mu, \\sigma, \\nu)$'],
    size='footnotesize') + L(
    ('Every quantile set is sorted before scoring',
     ['19 levels from 0.05 to 0.95'])), 'small')

F('Quantiles from past errors of a point forecast', L(
    ('Quantiles from the errors of a point model',
     [Eq('\\hat q_{\\tau, d, h} = \\hat y_{d,h} + Q_\\tau\\left\\{e_{j,h} : d - 1 - 364 \\le j \\le d - 2\\right\\}'),
      '$\\hat y_{d,h}$: point forecast for hour $h$ of day $d$',
      '$e_{j,h} = y_{j,h} - \\hat y_{j,h}$: past out-of-sample errors of the same hour',
      '$Q_\\tau$: empirical $\\tau$-quantile']),
    ('Day $d - 1$ is excluded',
     ['at 12:00 of $d - 1$ its afternoon is not yet observed']),
    ('Assumes exchangeable errors over the year',
     ['the same spread on calm and on volatile days'])), 'small')

F('Networks with a distributional output', L(
    ('Likelihood training \\refSFGJ',
     [Eq('\\hat\\theta = \\arg\\min_{\\theta} -\\sum_{i} \\log p\\left(y_i \\mid g_\\theta(\\mathbf{x}_i)\\right)'),
      '$g_\\theta$: the network, $\\mathbf{x}_i$: the features of Chapter 3',
      '$p$: the chosen law, its parameters the outputs of $g_\\theta$']),
    ('Output layer',
     ['$\\mu$: identity, $\\sigma = \\mathrm{softplus}(\\cdot) + 10^{-3}$',
      'Student-$t$: $\\nu = 2 + \\mathrm{softplus}(\\cdot)$, a finite variance']),
    ('Training',
     ['inputs and target standardised on the training window',
      'Adam, 60 epochs, batches of 256, one network per refit'])), 'small')

chart('CRPS and coverage of the six methods', 'aits_ch4_load_scores', 'AITS_ch4_load', [
    ('@{l.n} forecast days of 24 hours',
     ['from @{l.first} to @{l.last}'] +
     ['left: mean CRPS from the 19 quantiles, right: coverage of $[\\hat q_{0.05}, \\hat q_{0.95}]$',
      'dashed line: the nominal 90\\%'])],
    h='0.48\\textheight')

interp('the scores (1/2)', [
    ('LightGBM with past errors has the lowest CRPS',
     ['@{l.lg.crps} MW, against @{l.qg.crps} MW for quantile LightGBM',
      'seasonal naive with past errors: @{l.sn.crps} MW']),
    ('The four learned distributions are close in CRPS',
     ['linear @{l.lq.crps}, Gaussian network @{l.ng.crps}, Student-$t$ network @{l.nt.crps} MW']),
    ('Their medians are as accurate as the point model',
     ['MAE of the median: quantile LightGBM @{l.qg.mae} MW, LightGBM + past errors @{l.lg.mae} MW'])])

interp('the scores (2/2)', [
    ('Coverage separates the methods',
     ['past errors: @{l.sn.c90}\\% and @{l.lg.c90}\\%, linear quantiles @{l.lq.c90}\\%',
      'quantile LightGBM @{l.qg.c90}\\%, networks @{l.ng.c90}\\% and @{l.nt.c90}\\%']),
    ('The learned intervals are too narrow',
     ['90\\% width: @{l.qg.w90} MW (quantile LightGBM) against @{l.lg.w90} MW (past errors)',
      'interval score: @{l.qg.is90} against @{l.lg.is90} MW']),
    ('Why, on the next slides',
     ['the spread is learned from the training data the model has already fitted'])])

F('In-sample and out-of-sample spread', L(
    ('First training window, @{in.n} rows',
     ['quantile LightGBM, levels 0.05 and 0.95, fitted and evaluated on the same rows']),
    ('In the training window',
     ['coverage of the 90\\% interval @{in.c}\\%, mean width @{in.w} MW',
      'MAE of the point model on its training rows: @{in.mi} MW']),
    ('On the next 28 forecast days',
     ['MAE of the same point model: @{in.mo} MW']),
    ('Flexible learners fit the training noise',
     ['in-sample errors understate the out-of-sample spread',
      'past out-of-sample errors measure it directly: Chapter 5 builds on this'])), 'small')

chart('Pinball loss by quantile level', 'aits_ch4_load_pinball', 'AITS_ch4_load', [
    ('Pinball loss relative to quantile LightGBM',
     ['19 levels, @{l.n} forecast days of 24 hours'])],
    h='0.46\\textheight')

interp('the pinball loss by level', [
    ('Near the median the learned models are as good',
     ['level 0.5: LightGBM + past errors at @{l.pb50} times quantile LightGBM']),
    ('In the tails the past errors win',
     ['level 0.05: LightGBM + past errors at @{l.pb05} times quantile LightGBM',
      'level 0.95: @{l.pb95} times: narrow intervals are punished at both ends']),
    ('The seasonal naive loses everywhere',
     ['most at the centre, where its point forecast is weakest'])])

chart('PIT histograms of the six methods', 'aits_ch4_load_pit', 'AITS_ch4_load', [
    ('PIT histograms with 20 bins',
     ['networks: exact PIT', 'other methods: bins of the 19 quantiles'] +
     ['dashed line: the uniform density'])],
    h='0.52\\textheight')

interp('the PIT histograms', [
    ('Past errors give nearly flat histograms',
     ['share outside the 90\\% interval: @{l.lg.tails}\\% (LightGBM), @{l.sn.tails}\\% (seasonal naive)']),
    ('The learned laws are U-shaped',
     ['outside the 90\\% interval: quantile LightGBM @{l.qg.tails}\\%, Gaussian network @{l.ng.tails}\\%',
      'U-shape: the forecast law is too narrow']),
    ('Linear quantile regression is in between',
     ['@{l.lq.tails}\\% outside: a less flexible model overfits less'])])

chart('Reliability of the quantile forecasts', 'aits_ch4_load_reliability', 'AITS_ch4_load', [
    ('Share of observations below each quantile',
     ['dashed: the diagonal of perfect reliability'])],
    h='0.46\\textheight')

interp('the reliability diagram', [
    ('Past errors stay on the diagonal',
     ['LightGBM: @{l.lg.r05} below the 0.05 quantile, @{l.lg.r95} below the 0.95 quantile']),
    ('The learned models are flatter than the diagonal',
     ['quantile LightGBM: @{l.qg.r05} and @{l.qg.r95}',
      'lower quantiles too high, upper quantiles too low']),
    ('Reliability is read before the score',
     ['it says how to repair a forecast: here, widen it'])])

chart('CRPS by hour of the forecast day', 'aits_ch4_load_hour', 'AITS_ch4_load', [
    ('Mean CRPS of each target hour',
     ['forecasts issued at 12:00 of the previous day'])],
    h='0.46\\textheight')

interp('the CRPS by hour', [
    ('The uncertainty peaks at midday',
     ['LightGBM + past errors: @{l.lg.h3} MW at 03:00, @{l.lg.h12} MW at 12:00']),
    ('Midday load depends on rooftop solar output',
     ['no feature of the model describes tomorrow\'s sunshine (Chapter 3)']),
    ('At night the methods are close',
     ['03:00: LightGBM + past errors @{l.lg.h3} MW, quantile LightGBM @{l.qg.h3} MW',
      'narrow laws cost little in calm hours'])])

F('Significance of the score differences', L(
    ('Loss differential of the daily mean CRPS',
     [Eq('d_t = \\overline{\\mathrm{CRPS}}_{t}(\\text{method}) - \\overline{\\mathrm{CRPS}}_{t}(\\text{quantile LightGBM})'),
      'reference: quantile LightGBM',
      'Diebold--Mariano test, HAC variance with 6 lags (Chapter 1)']),
    ('Results ($\\bar d$ in MW, statistic, $p$-value)',
     ['LightGBM + past errors: @{l.lg.dm}, @{l.lg.dmt}, @{l.lg.dmp}',
      'seasonal naive + past errors: @{l.sn.dm}, @{l.sn.dmt}, @{l.sn.dmp}',
      'linear quantile regression: @{l.lq.dm}, @{l.lq.dmt}, @{l.lq.dmp}',
      'Student-$t$ network: @{l.nt.dm}, @{l.nt.dmt}, @{l.nt.dmp}']),
    ('Only past errors beat quantile LightGBM',
     ['significantly at the 1\\% level'])), 'footnotesize')

qa([('A colleague trains quantile LightGBM',
     ['in-sample coverage of the 90\\% interval: @{in.c}\\%',
      'is the model calibrated?'])],
   [('Not necessarily',
     ['in-sample coverage says nothing about new days',
      'out-of-sample coverage here: @{l.qg.c90}\\%',
      'calibration is judged on forecasts made before the outcome'])])

recap('probabilistic load forecasts', [
    ('Past errors gave the best distribution',
     ['lowest CRPS, coverage near the nominal level']),
    ('Learned spreads were too narrow',
     ['quantile LightGBM and the networks fitted the training noise']),
    ('Next: the parametric laws in detail',
     ['Gaussian, Student-$t$ and laws for counts'])])

# =============================================================================
# 6. DISTRIBUTIONAL OUTPUTS AND COUNT LAWS
# =============================================================================
D.section('Distributional outputs and count laws')

F('Common output laws', L(
    ('Gaussian $N(\\mu, \\sigma^2)$',
     [Eq('-\\log f(y) = \\log\\sigma + \\tfrac12 \\log(2\\pi) + \\frac{(y - \\mu)^2}{2\\sigma^2}')]),
    ('Student-$t$ with $\\nu$ degrees of freedom',
     [Eq('-\\log f(y) = \\log\\sigma - \\log\\frac{\\Gamma(\\frac{\\nu+1}{2})}{\\Gamma(\\frac{\\nu}{2})\\sqrt{\\nu\\pi}} + \\frac{\\nu + 1}{2}\\log\\left(1 + \\frac{(y - \\mu)^2}{\\nu\\sigma^2}\\right)'),
      'heavier tails: a large error costs only logarithmically']),
    ('Mixture of $K$ components',
     [Eq('f(y) = \\sum_{k=1}^{K} w_k\\, f_k(y \\mid \\theta_k), \\qquad \\sum_k w_k = 1'),
      'multimodal or skewed laws, weights from a softmax output'])), 'footnotesize')

F('Laws for counts', L(
    ('Poisson with mean $\\mu$',
     [Eq('P(Y = y) = e^{-\\mu}\\mu^y / y!, \\qquad \\mathrm{Var}\\,Y = \\mu')]),
    ('Negative binomial with mean $\\mu$ and size $r$',
     [Eq('P(Y = y) = \\frac{\\Gamma(y + r)}{\\Gamma(r)\\, y!}\\left(\\frac{r}{r + \\mu}\\right)^{r}\\left(\\frac{\\mu}{r + \\mu}\\right)^{y}, \\qquad \\mathrm{Var}\\,Y = \\mu + \\frac{\\mu^2}{r}'),
      'overdispersion: the variance exceeds the mean',
      'DeepAR uses it for counts \\refSFGJ']),
    ('Size of each product, method of moments',
     [Eq('\\hat r_i = \\frac{\\overline{m^2}}{\\overline{(y - m)^2} - \\bar m}'),
      '$m$: mean of the 28 days before each training day, last 364 days',
      'Poisson if the excess variance is not positive'])), 'footnotesize')

F('The scaled pinball loss of M5 Uncertainty', L(
    ('Nine levels \\refMFiveU',
     ['$u \\in \\{0.005, 0.025, 0.165, 0.25, 0.5, 0.75, 0.835, 0.975, 0.995\\}$']),
    ('Scaled pinball loss (SPL)',
     [Eq('\\mathrm{SPL}_{i,u} = \\frac{\\frac{1}{h}\\sum_{t=n+1}^{n+h} \\rho_u\\left(y_{i,t} - \\hat q_{u,i,t}\\right)}{\\frac{1}{n-1}\\sum_{t=2}^{n} |y_{i,t} - y_{i,t-1}|}'),
      'series $i$, level $u$, $h = 28$ test days',
      '$n$: training days from the first sale']),
    ('Weighted scaled pinball loss (WSPL)',
     [Eq('\\mathrm{WSPL} = \\sum_i w_i \\, \\frac{1}{9}\\sum_u \\mathrm{SPL}_{i,u}'),
      '$w_i$: share of product $i$ in the revenue of the last 28 training days'])), 'footnotesize')


F('Gaussian and Student-$t$ outputs on the load', L(
    ('Log score with the load in MW',
     ['Gaussian network @{l.ng.logs}, Student-$t$ network @{l.nt.logs}',
      'median degrees of freedom of the Student-$t$ output: @{l.nu}']),
    ('The log score sees the tails',
     ['a miss far outside a narrow Gaussian law costs $(y - \\mu)^2 / 2\\sigma^2$',
      'the Student-$t$ law pays only logarithmically']),
    ('The CRPS barely separates them',
     ['@{l.ng.crps} against @{l.nt.crps} MW, DM: $\\bar d = $ @{l.dmnet} MW, $p = $ @{l.dmnetp}']),
    ('Both laws are too narrow',
     ['the output law cannot repair a spread learned in-sample'])), 'small')

pframe('Count data: the M5 sales', [
    ('Daily unit sales of @{m5.n} products',
     ['store CA\\_1, department FOODS\\_3 (Chapter 3)',
      'many zeros and small counts: no Gaussian law fits']),
    ('Two mean forecasts of Chapter 3',
     ['the 28-day moving average',
      'the global LightGBM with the Tweedie loss']),
    ('Two laws around each mean',
     ['Poisson and negative binomial',
      'benchmark: the empirical quantiles of the last 28 days'])],
    'walmart', 'A Walmart Supercenter', h='0.36\\textheight')

chart('Scaled pinball loss of the count forecasts', 'aits_ch4_m5_spl', 'AITS_ch4_m5', [
    ('Left: WSPL over the nine levels',
     ['right: weighted SPL by level, colours as on the left',
      '28 test days from @{m5.first} to @{m5.last}'])],
    h='0.46\\textheight')

interp('the scaled pinball loss', [
    ('Negative binomial beats Poisson',
     ['around both means'] +
     ['28-day mean: @{m5.nma} against @{m5.pma}',
      'LightGBM mean: @{m5.nlg} against @{m5.plg}']),
    ('The gain comes from the tails',
     ['level 0.995: Poisson @{m5.plg.l995}, negative binomial @{m5.nlg.l995}',
      '@{m5.od}\\% of the products are overdispersed, median size $\\hat r = $ @{m5.r}']),
    ('The better mean does not give the better law',
     ['negative binomial around the 28-day mean: @{m5.nma}, the lowest WSPL',
      'around the LightGBM mean: @{m5.nlg}'])], 'footnotesize')

chart('Randomised PIT of the two count laws', 'aits_ch4_m5_pit', 'AITS_ch4_m5', [
    ('Laws around the global LightGBM (Tweedie) mean',
     ['randomised PIT \\refCGH, 10 bins, all products and test days'])],
    h='0.42\\textheight')

interp('the randomised PIT', [
    ('Poisson is U-shaped',
     ['first bin @{m5.pit.p0}, last bin @{m5.pit.p9}: too many extreme outcomes']),
    ('The negative binomial is nearly flat',
     ['first bin @{m5.pit.n0}, last bin @{m5.pit.n9}']),
    ('Coverage of the 95\\% interval',
     ['Poisson @{m5.plg.c}\\%, negative binomial @{m5.nlg.c}\\%'])])

recap('distributional outputs and count laws', [
    ('The output law must match the data',
     ['heavy tails: Student-$t$, overdispersed counts: negative binomial']),
    ('The log score rewards correct tails',
     ['the CRPS is less sensitive to them']),
    ('Next: the joint law of the 24 hours',
     ['sample paths and multivariate scores'])])
# =============================================================================
# 7. SAMPLE PATHS
# =============================================================================
D.section('Sample paths and multivariate scores')

F('Sample paths for functions of the day', L(
    ('Many decisions depend on the whole day',
     ['daily energy: the sum of the 24 hours',
      'daily peak: the maximum of the 24 hours']),
    ('Marginal quantiles do not determine them',
     ['the law of a sum depends on the correlation of the hours']),
    ('A sample path is a joint draw of the 24 hours',
     ['$M$ paths give quantiles of any function of the day']),
    ('Two ways to draw from past errors',
     ['independent hours: each hour from its own past errors',
      'whole-day paths: the 24 errors of one past day together'])), 'small')

F('Multivariate proper scores', L(
    ('Energy score \\refGR, the CRPS of vectors',
     [Eq('\\mathrm{ES}(F, \\mathbf{y}) = E\\|\\mathbf{X} - \\mathbf{y}\\| - \\tfrac12 E\\|\\mathbf{X} - \\mathbf{X}\'\\|'),
      '$\\mathbf{X}, \\mathbf{X}\'$: independent paths from $F$, $\\|\\cdot\\|$: Euclidean norm']),
    ('Variogram score of order $p$ \\refSH',
     [Eq('\\mathrm{VS}_p(F, \\mathbf{y}) = \\sum_{i<j} \\left(|y_i - y_j|^{p} - E|X_i - X_j|^{p}\\right)^2'),
      'compares the differences between hours: sensitive to correlation',
      '$p = 0.5$ in this chapter']),
    ('Estimated with the $M$ sample paths', [])), 'footnotesize')

chart('Sample paths of one forecast day', 'aits_ch4_paths_example', 'AITS_ch4_paths', [
    ('30 of the @{pa.M} paths for @{fan.first}',
     ['LightGBM forecast plus past errors',
      'left: drawn hour by hour, right: as whole past days'])],
    h='0.46\\textheight')

interp('the sample paths', [
    ('Independent hours give jagged paths',
     ['each hour moves on its own around the forecast']),
    ('Whole-day paths are smooth',
     ['a past day that was too high stays too high all day',
      'mean correlation of the errors of adjacent hours: @{pa.corr}',
      'correlation of the hours 0 and 23: @{pa.corr023}']),
    ('Both have the same marginal laws',
     ['the CRPS of each hour is the same in expectation'])])

chart('Scores of the sample paths', 'aits_ch4_paths_scores', 'AITS_ch4_paths', [
    ('Energy and variogram scores',
     ['right: coverage of the daily energy'] +
     ['@{l.n} forecast days, @{pa.M} paths per day'])],
    h='0.44\\textheight')

interp('the path scores', [
    ('Both multivariate scores prefer whole-day paths',
     ['energy score @{pa.es.d} against @{pa.es.i} MW, DM statistic @{pa.dmes}',
      'variogram score @{pa.vs.d} against @{pa.vs.i}, DM statistic @{pa.dmvs}']),
    ('The daily energy shows why',
     ['90\\% interval of the daily sum covers @{pa.c.d}\\% (whole days), @{pa.c.i}\\% (independent)',
      'mean width @{pa.w.d} MWh against @{pa.w.i} MWh']),
    ('Independent errors cancel in a sum',
     ['positively correlated errors do not'])], 'footnotesize')

recap('sample paths', [
    ('Marginal quantiles do not describe a day',
     ['sums and peaks need the joint law']),
    ('Whole-day error paths keep the dependence',
     ['the energy and variogram scores detect it']),
    ('Next: how AI tools fit into this research',
     ['the discovery loop of the chapter'])])

# =============================================================================
# 8. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('Why are learned spreads too narrow?',
     ['quantile LightGBM: @{in.c}\\% coverage in-sample, @{l.qg.c90}\\% out of sample']),
    ('Candidate explanations',
     ['overfitting of flexible learners',
      'distribution shift between the training year and the forecast days',
      'the horizon: training rows mix 13 to 36 hours ahead']),
    ('What an answer requires',
     ['the same backtest for each explanation',
      'coverage and proper scores, tested as in Section 5'])))

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``List studies on the calibration of quantile gradient boosting.\'\'',
      'every DOI is checked on Crossref']),
    ('Hypothesis and code',
     ['prompt: ``Write a cross-fitted version: quantiles from out-of-fold predictions.\'\'',
      'prompt: ``Add a test that fails if a scoring rule is improper.\'\'']),
    ('Robustness and critique',
     ['prompt: ``Which settings of LightGBM shrink the in-sample fit?\'\'']),
    ('Report',
     ['numbers come from the code'])), 'footnotesize')

F('Checks by the researcher', L(
    ('The scoring rule',
     ['proper, in the units of the target, the same quantile grid for all']),
    ('The information set',
     ['past errors only from days observed at the issue time']),
    ('The evaluation sample',
     ['coverage and PIT on forecasts, never on fitted values'])))

F('Exercise: verification of an AI assistant\'s calibration claim', L(
    ('Constructed example',
     ['an assistant reports a 90\\% coverage of @{in.c}\\% for quantile LightGBM',
      'and concludes that the intervals are calibrated']),
    ('The check',
     ['the coverage was computed on the training rows',
      'on @{l.n} forecast days it is @{l.qg.c90}\\%']),
    ('A second check with a proper score',
     ['interval score @{l.qg.is90} MW against @{l.lg.is90} MW for past errors',
      'a claim of calibration needs out-of-sample PIT or coverage'])), 'small')

F('Project idea', L(
    ('Calibrating learned quantiles',
     ['cross-fitted errors, conformal corrections (Chapter 5), or both',
      'on the load of several European countries, Energy-Charts']),
    ('Doctoral extension',
     ['a joint model of the 24 hours: copulas or multivariate outputs',
      'scored by energy and variogram scores']),
    ('Data',
     ['Energy-Charts load, M5 (public)'])))

F('Key takeaways', L(
    ('A probabilistic forecast is a law',
     ['quantiles, densities and paths serve different decisions']),
    ('The pinball loss elicits quantiles', []),
    ('Proper scores rank forecasts honestly',
     ['calibration alone cannot: \\refGBR']),
    ('Out-of-sample errors gave calibrated laws',
     ['learned spreads were too narrow on the load']),
    ('Counts need overdispersed laws', []),
    ('Paths carry the dependence between hours',
     ['daily energy: @{pa.c.d}\\% against @{pa.c.i}\\% coverage'])))

import re as _re                                                   # noqa: E402
with open(os.path.abspath(__file__)) as _fh:
    _src = _fh.read()
USED = {k for k in __import__('ch4_common').R if _re.search(r'\\\\ref' + k + r'(?![A-Za-z])', _src)}
D.references(bib(USED), per=13)
D.write(V)
