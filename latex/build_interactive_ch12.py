"""Build the interactive page of Chapter 12 (large language models for time series): interactive/ch12.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch12.js, data in interactive/ch12_data.js (Quantlets/Ch_12/export_interactive.py),
readout texts in interactive/ch12_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_12/export_interactive.py && python3 latex/build_interactive_ch12.py && python3 latex/build_web_lecture.py 12

Charts without a block: the photographs and portraits. The forecasts are not recomputed in the browser: the page reads the
per-origin scores, quantiles, sample paths, decisions and training results of the cached runs of the chapter's code and
computes on top of them relative MASE and WQL, geometric means, Diebold-Mariano tests, log-log slopes, MAE by group of
days and the planner's accuracy.

The two One Fits All charts may still be placeholders in the compiled deck (example-image): their blocks are then placed
on the frame of the same title, and the page shows the runs that exist in the cache (a short note while there are none).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 12
TEX = 'EN/Courses/chapter12_large_language_models_time_series'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_12'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
_s = open(os.path.join(ROOT, 'interactive', 'ch12_data.js'), encoding='utf-8').read()
DATA = json.loads(_s[_s.index('=') + 1:].strip().rstrip(';'))
NUM = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_12', 'ch12_numbers.json')))
FIRST_SECTION = "Today's question"

CANDIDATES = ['lt_scores', 'lt_example', 'lt_size', 'lt_cost', 'ofa_mse', 'ofa_cost', 'ctx_mae', 'ctx_day', 'plan', 'agent']
# frames that hold a chart still shown as a placeholder in the compiled deck
FALLBACK = {'ofa_mse': 'OFA and the ablations on ETTh1', 'ofa_cost': 'Parameters and training time'}


def _frame_starts(body):
    """(position, plain title) of every frame of the deck body."""
    import interactive_common as ic
    out = []
    for m in re.finditer(r'\\begin\{frame\}', body):
        i = m.end()
        if body[i:i + 1] == '[':
            i = body.index(']', i) + 1
        title = ''
        if body[i:i + 1] == '{':
            title, i = ic.balanced(body, i)
        out.append((m.start(), ic.latex_text(title)))
    return out


def _deck_blocks():
    """BLOCKS and SECTIONS from the deck: each chart at its position in the .tex, under the title of its section."""
    s = open(os.path.join(ROOT, TEX + '.tex'), encoding='utf-8').read()
    end = s.find(r'\section{References}')
    body = s[:end] if end > 0 else s
    secs = [(m.start(), m.group(1)) for m in re.finditer(r'\\section\{([^{}]*)\}', body)]
    frames = _frame_starts(body)
    found, pending = [], set()
    for a in CANDIDATES:
        m = re.search(r'includegraphics[^{]*\{aits_ch12_' + re.escape(a) + r'(\.\w+)?\}', body)
        if m is not None:
            pos = m.start()
        elif a in FALLBACK and any(t == FALLBACK[a] for _, t in frames):
            pos = next(p for p, t in frames if t == FALLBACK[a]) + 1
            pending.add('aits_ch12_' + a)
        else:
            print(f'ch12: block {a} left out (chart aits_ch12_{a} not in the deck)')
            continue
        before = [t for p, t in secs if p < pos]
        found.append((pos, a, before[-1] if before else FIRST_SECTION))
    found.sort()
    key = lambda t: re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')[:40]      # noqa: E731
    blocks = [(a, 'aits_ch12_' + a, key(t)) for _, a, t in found]
    return blocks, {key(t): t.replace('--', '–') for _, _, t in found}, pending


BLOCKS, SECTIONS, PENDING_CHARTS = _deck_blocks()

PFX = {'lt_scores': 'ls', 'lt_example': 'le', 'lt_size': 'lz', 'lt_cost': 'lc', 'ofa_mse': 'om', 'ofa_cost': 'oc',
       'ctx_mae': 'cm', 'ctx_day': 'cd', 'plan': 'pl', 'agent': 'ag'}

L = dict(h1='Chapter 12 · Large language models for time series',
         note='The slide of the lecture is on the left, the same figure on the right, drawn in the browser from the same data '
              'and the same forecasts. LLMTime writes a series as a string of digits and lets a large language model (LLM), '
              'here Qwen3 base models with 1.7, 4 and 8 billion parameters, continue it; it is compared with Chronos-2 given the '
              'same history and with seasonal naive, exponential smoothing (AutoETS), Theta and ARIMA (autoregressive '
              'integrated moving average) forecasts on the seven series of Chapter 10. One Fits All (OFA), a frozen GPT-2 '
              '(Generative Pre-trained Transformer 2) with trained input and output layers, is tested against three ablations '
              'on ETTh1 (Electricity Transformer Temperature, hourly). On the Romanian hourly load, Chronos-2 receives a '
              'calendar flag set from the public holidays or by an LLM planner, and an LLM forecasts the load directly with '
              'and without the calendar text; a tool-calling agent then chooses a forecaster for each series. MASE (mean '
              'absolute scaled error) scores the median forecast, WQL (weighted quantile loss) the nine quantile forecasts, '
              'MAE (mean absolute error) and MSE (mean squared error) the point forecasts; NLL is the negative log-likelihood '
              'per value. Diebold–Mariano (DM) tests use the Harvey–Leybourne–Newbold (HLN) correction. The ▶ button moves '
              'one parameter of the figure step by step: the series, the forecast origin, the horizon, the year, the test day, '
              'the group of days.',
         src='Data: the seven series of Chapter 10 (Romanian load and German-Luxembourg day-ahead price from ENTSO-E '
             'transparency data through Energy-Charts; ETTh1, Zhou et al. 2021; UCI electricity; Jena climate; M5 Walmart '
             'FOODS_3; US industrial production, FRED); Romanian public holidays (Labour Code, art. 139) and national '
             'observances. Models: Qwen3 base (Qwen team 2025), GPT-2 (Radford et al. 2019), Chronos-2 and Chronos-3 from '
             'the repositories of their authors, revisions fixed in the chapter code; published ablations of Tan et al. (2024).')

LT, CX, AG, OF = DATA['lt'], DATA['ctx'], DATA['agent'], DATA['ofa']
SH = LT['short']
SUBS = [('all', 'All seven series (geometric mean)')] + [(s, SH[s]) for s in LT['series']]


def widgets():
    W = {
     'lt_scores': (select('ls-s', 'Series', SUBS, 'all') + play('ls'), charts('ls-c')),
     'lt_example': (select('le-k', 'Language model', [(k, LT['llm'][k]) for k in ('q17', 'q4', 'q8') if k in DATA['ex']['m']], 'q8')
                    + slider('le-o', 'Forecast origin', 0, len(DATA['ex']['t']) - 1, 1, DATA['ex']['i0']) + play('le'), charts('le-c')),
     'lt_size': (select('lz-m', 'Score', [('wql', 'Relative WQL'), ('mase', 'Relative MASE')], 'wql')
                 + select('lz-s', 'Series', SUBS, 'all') + play('lz'), charts('lz-c')),
     'lt_cost': (select('lc-m', 'Score', [('wql', 'Relative WQL'), ('mase', 'Relative MASE')], 'wql')
                 + select('lc-s', 'Series', SUBS, 'all') + play('lc'), charts('lc-c')),
     'ofa_mse': (select('om-m', 'Score', [('mse', 'MSE'), ('mae', 'MAE')], 'mse')
                 + select('om-h', 'Horizon in the readout', [(str(h), f'H = {h}') for h in OF['H']], str(OF['H'][0]))
                 + select('om-seed', 'Seeds', [('mean', 'Mean over seeds')], 'mean') + play('om'), charts('om-c')),
     'ofa_cost': (select('oc-h', 'Horizon', [(str(h), f'H = {h}') for h in OF['H']], '96') + play('oc'), charts('oc-c')),
     'ctx_mae': (select('cm-s', 'Score', [('mae', 'MAE (MW)'), ('mase', 'MASE')], 'mae')
                 + select('cm-y', 'Target days', [('all', 'All years')] + [(y, y) for y in sorted({d[:4] for d in CX['date']})], 'all')
                 + play('cm'), charts('cm-c')),
     'ctx_day': (select('cd-d', 'Test day', []) + select('cd-k', 'Forecasts shown', [
                     ('slide', 'As on the slide'), ('c2', 'Chronos-2: no flag, flag, planner flags'), ('c3', 'Chronos-3: without and with text'),
                     ('llm', 'Qwen3-8B direct: without and with text')], 'slide') + play('cd'), charts('cd-c')),
     'plan': (select('pl-g', 'Group of days', [('all', 'All groups')] + [(g, t) for g, t in CX['groups'].items()], 'all')
              + select('pl-m', 'Wrong decisions of', [('nothink', 'Planner without reasoning'), ('think', 'Planner with reasoning')], 'nothink')
              + play('pl'), charts('pl-c')),
     'agent': (select('ag-s', 'Series in the readout (bold)', [(s, SH[s]) for s in AG['series']], AG['series'][0])
               + select('ag-v', 'Choices shown', [('both', 'Without and with reasoning'), ('nothink', 'Without reasoning'),
                                                  ('think', 'With reasoning')], 'both') + play('ag'), charts('ag-c')),
    }
    return {a: W[a] for a, _, _ in BLOCKS}


f = lambda x, d=0: f'{x:,.{d}f}'.replace('-', '−')                      # noqa: E731
pp = lambda p: 'p < 0.001' if p < 0.001 else f'p = {f(p, 3)}'             # noqa: E731


def _date(d):
    import datetime
    t = datetime.date.fromisoformat(d)
    return f'{t.day} {t:%B %Y}'


def _mean(a):
    return sum(a) / len(a)


def _qa():
    Q = {}
    T, NM = NUM['lt'], LT['names']
    ag = T['agg']
    Q['lt_scores'] = ('Does the largest LLMTime model forecast the seven series better than Chronos-2 given the same history?',
                      f"No. Geometric mean of the relative MASE: LLMTime with Qwen3-8B {f(ag['q8']['mase'], 3)}, Chronos-2 with "
                      f"the same history {f(ag['c2']['mase'], 3)}; relative WQL {f(ag['q8']['wql'], 3)} and {f(ag['c2']['wql'], 3)}. "
                      f"Qwen3-8B has the lower MASE on {T['n_q8_better_c2']} of 7 series; the DM test finds it significantly worse "
                      f"on {T['n_q8_sig_worse_c2']} and significantly better on {T['n_q8_sig_better_c2']}. It has a lower MASE than "
                      f"the seasonal naive forecast on {T['n_q8_better_snaive']} and than AutoETS on {T['n_q8_better_ets']} of 7 series.")
    E = T['example']
    cov = T['R']['ro_load']['q8']['cov80']
    Q['lt_example'] = ('How well calibrated is the band built from the sampled digit strings?',
                       f"On {_date(E['date'])}, the origin with the median MASE of Qwen3-8B, the MASE is {f(E['mase_q8'], 3)} against "
                       f"{f(E['mase_c2'], 3)} for Chronos-2, from {f(E['n_ctx'])} values written as {f(E['n_tok'])} tokens. Over the "
                       f"73 origins the 10%–90% band covers {f(100 * cov, 1)}% of the hours, below the nominal 80%: the spread of "
                       'the sampled continuations is narrower than the forecast error.')
    import math
    ser = LT['series']
    ks = [k for k in ('q17', 'q4', 'q8') if all(k in LT['wql'][s] for s in ser)]
    rw = {k: math.exp(_mean([math.log(LT['wql'][s][k] / LT['wql'][s]['snaive']) for s in ser])) for k in ks + ['c2']}
    x = [math.log10(LT['size'][k]) for k in ks]
    yv = [math.log10(rw[k]) for k in ks]
    mx, my = _mean(x), _mean(yv)
    b = sum((u - mx) * (w - my) for u, w in zip(x, yv)) / sum((u - mx) ** 2 for u in x)
    nl = LT['nll']
    dn = {s: nl[s]['q8'] - nl[s]['q17'] for s in ser if 'q17' in nl[s] and 'q8' in nl[s]}
    Q['lt_size'] = ('Does a larger language model forecast better?',
                    'A little. Relative WQL, geometric mean over the seven series: '
                    + ', '.join(f"{LT['llm'][k]} {f(rw[k], 3)}" for k in ks)
                    + f"; log–log slope {f(b, 3)}, a factor {f(10 ** b, 3)} per tenfold size. Chronos-2 with the same history "
                    f"stays at {f(rw['c2'], 3)}. From 1.7B to 8B the NLL per value changes by at most "
                    f"{f(max(abs(v) for v in dn.values()), 2)} on the {len(dn)} series with both runs.")
    sc = T['secs']
    Q['lt_cost'] = ('What does one forecast of LLMTime cost compared with Chronos-2?',
                    f"Qwen3-8B needs {f(sc['q8'], 1)} seconds per forecast, Qwen3-1.7B {f(sc['q17'], 1)}, Chronos-2 with the same "
                    f"history {f(sc['c2'], 3)} and AutoETS {f(sc['ets'], 3)} on the same laptop: the 8B model is about "
                    f"{f(sc['q8'] / sc['c2'], 0)} times slower than Chronos-2 and less accurate.")
    R = OF['R']
    done = [H for H in OF['H'] if all(f'{m}_{H}' in R for m in OF['methods'])]
    if done:
        nb = sum(_mean(R[f'{m}_{H}']['mse']) < _mean(R[f'ori_{H}']['mse']) for H in done for m in OF['methods'][1:])
        Q['ofa_mse'] = ('Does the frozen GPT-2 make One Fits All more accurate than the same network without it?',
                        f"In our runs an ablation has a lower mean MSE than OFA in {nb} of {3 * len(done)} comparisons over "
                        f"{len(done)} horizon{'s' if len(done) > 1 else ''}: "
                        + '; '.join(f"H = {H}: OFA {f(_mean(R[f'ori_{H}']['mse']), 3)}, without the LLM "
                                    f"{f(_mean(R[f'removeLLM_{H}']['mse']), 3)}" for H in done)
                        + '. Tan et al. (2024) report the same pattern on ETTh1.')
    else:
        P = OF['pub']
        Q['ofa_mse'] = ('Does the frozen GPT-2 make One Fits All more accurate than the same network without it?',
                        'In the published ablations of Tan et al. (2024) on ETTh1 it does not: MSE of OFA against the network '
                        'without the LLM, '
                        + ', '.join(f"H = {H}: {f(P['ori'][str(H)]['mse'], 3)} and {f(P['removeLLM'][str(H)]['mse'], 3)}" for H in OF['H'])
                        + '. Our runs of the four networks: results pending.')
    H0 = 96
    if all(f'{m}_{H0}' in R for m in ('ori', 'removeLLM')):
        a, b = R[f'ori_{H0}'], R[f'removeLLM_{H0}']
        Q['ofa_cost'] = ('What does the frozen language model cost in training?',
                         f"At H = 96 OFA has {f(a['n_params'] / 1e6, 1)} million parameters, of which {f(a['n_train'] / 1e6, 2)} million "
                         f"are trained, and needs {f(_mean(a['secs_epoch']), 0)} seconds per epoch; without the LLM the network has "
                         f"{f(b['n_params'] / 1e6, 2)} million parameters and needs {f(_mean(b['secs_epoch']), 0)} seconds per epoch.")
    else:
        Q['ofa_cost'] = ('What does the frozen language model cost in training?',
                         'The frozen GPT-2 is not trained but every forward and backward pass runs through it, so the time per '
                         'epoch grows with its size while the number of trained parameters stays small. Our runs: results pending.')
    C = NUM['ctx']
    Rc, dm, n = C['R'], C['dm'], C['n']
    Q['ctx_mae'] = ('Where does the calendar flag help Chronos-2, and does the calendar text help the direct forecast of the LLM?',
                    f"The flag helps on the {n['H']} public holidays: MAE {f(Rc['U8']['H']['mae'])} MW without it, "
                    f"{f(Rc['F8']['H']['mae'])} MW with it ({pp(dm['F8|U8|H']['p'])}); on observances ({pp(dm['F8|U8|O']['p'])}) and "
                    f"ordinary days ({pp(dm['F8|U8|N']['p'])}) the difference is not separated from noise. Qwen3-8B forecasting the "
                    f"load directly has MAE {f(Rc['text']['H']['mae'])} MW on holidays with the text and {f(Rc['notext']['H']['mae'])} "
                    f"without ({pp(dm['text|notext|H']['p'])}); Chronos-3 with the translated text {f(Rc['C3T']['H']['mae'])} against "
                    f"{f(Rc['C3U']['H']['mae'])} ({pp(dm['C3T|C3U|H']['p'])}).")
    Ex = C['example']
    Q['ctx_day'] = ('Is this day evidence that the flag helps?',
                    f"It illustrates the mechanism: on {_date(Ex['date'])} ({Ex['text'].split(': ', 1)[1]}) the MAE is "
                    f"{f(Ex['mae_U8'])} MW without the flag and {f(Ex['mae_F8'])} MW with it; Qwen3-8B direct "
                    f"{f(Ex['mae_notext'])} MW without and {f(Ex['mae_text'])} MW with the text. It is the holiday with the median "
                    f"gain of the flag among the {n['H']}; the evidence is the test over all holidays. Step through the days to see "
                    'observances, where the flag set by the planner raises the error.')
    Pn = C['plan']
    pg = lambda m, g: f(100 * Pn[m][g]['acc'], 1)                            # noqa: E731
    Q['plan'] = ('Does reasoning make the planner\'s decisions more accurate?',
                 f"Not on the days that matter. Correct non-working flags without reasoning: holidays {pg('nothink', 'H')}%, "
                 f"observances {pg('nothink', 'O')}%, ordinary days {pg('nothink', 'N')}%; with reasoning {pg('think', 'H')}%, "
                 f"{pg('think', 'O')}% and {pg('think', 'N')}%, at {f(Pn['think']['secs'], 1)} seconds per decision instead of "
                 f"{f(Pn['nothink']['secs'], 1)}. Both planners treat most observances as days off; Chronos-2 fed with these flags "
                 f"has MAE {f(Rc['P8']['O']['mae'])} MW on observances against {f(Rc['F8']['O']['mae'])} MW with the correct flag "
                 f"({pp(dm['P8|F8|O']['p'])}).")
    A = NUM['agent']
    gm, S = A['gm'], A['series']
    same = sum(S[s].get('agent_nothink') == S[s]['val_best'] for s in S)
    nbt = {m: sum(S[s].get(f'nbt_{m}', 0) for s in S) for m in ('nothink', 'think')}
    Q['agent'] = ('Does the agent choose a forecaster better than a fixed rule?',
                  f"Geometric mean of the test MASE relative to the seasonal naive forecast: Chronos-2 on every series "
                  f"{f(gm['chronos2'], 3)}, lowest validation MASE {f(gm['val_best'], 3)}, agent without reasoning "
                  f"{f(gm['agent_nothink'], 3)}, agent with reasoning {f(gm['agent_think'], 3)}; the best choice after the fact "
                  f"reaches {f(gm['test_best'], 3)}. Without reasoning the agent picks the validation winner on {same} of {len(S)} "
                  f"series after {nbt['nothink']} backtests; with reasoning it runs {nbt['think']} backtests and often answers "
                  'before looking at the results.')
    return {a: Q.get(a, ('', '')) for a, _, _ in BLOCKS}


QA = _qa()

TEXT_JS = r"""window.CH12_TEXT = {
  scoresAll: (list, c, n) => [`Relative MASE / relative WQL, geometric mean over the ${n} series (seasonal naive = 1): ${list}`,
    `LLMTime with Qwen3-8B against Chronos-2 with the same history: lower MASE on ${c.better} of ${n} series; DM test at 5%: significantly worse on ${c.sigWorse}, significantly better on ${c.sigBetter}`,
    `Qwen3-8B has a lower MASE than AutoETS on ${c.betterEts} and than the seasonal naive forecast on ${c.betterSn} of ${n} series`],
  scoresOne: (s, list, no, lag, dc, de, dn, mq, mc) => [`${s}, relative MASE / relative WQL (seasonal naive = 1): ${list}`,
    `MASE over ${no} origins: LLMTime with Qwen3-8B ${mq}, Chronos-2 with the same history ${mc}`,
    `DM tests on the origin MASE (${lag} lag${lag === 1 ? '' : 's'} for overlapping windows), Qwen3-8B minus: Chronos-2 ${dc}; AutoETS ${de}; seasonal naive ${dn}`],
  example: (m, o, N, day, med, ml, mc, inb, nctx, ntok) => [`LLMTime with ${m}, Romanian load, origin ${o} of ${N}, ${day}${med ? '; the origin with the median MASE of Qwen3-8B' : ''}`,
    `MASE at this origin: LLMTime median ${ml}, Chronos-2 median with the same history ${mc}`,
    `Realised hours inside the 10%–90% band: ${inb} of 24; context of ${nctx} values written as ${ntok} tokens`],
  size: (set, M, list, c2, ets, b, fac, n, nll, miss) => [`Relative ${M}, ${set}: ${list}; Chronos-2 with the same history ${c2}, AutoETS ${ets}`,
    `Log–log slope of relative ${M} on the number of parameters, ${n} sizes: ${b}, a factor ${fac} per tenfold size`,
    `NLL per value of the 8B model minus NLL of the 1.7B model: ${nll}` + (miss ? `; no 1.7B run for ${miss}` : '')],
  cost: (set, list, rc, r17, M, best, bv) => [`Seconds per forecast, ${set}: ${list}`,
    `LLMTime with Qwen3-8B is ${rc} times slower than Chronos-2 with the same history` + (r17 === null ? '' : ` and ${r17} times slower than Qwen3-1.7B`),
    `Lowest relative ${M}: ${best} ${bv}`],
  ofaPending: (M, H, refs) => [`One Fits All and the ablations: results pending`, `Test ${M} at H = ${H}: ${refs}`],
  ofaMse: (M, H, sd, rows, refs, nd, nb, na, np) => [`Test ${M} at H = ${H}, ${sd}: ` + (rows || 'results pending'), `References: ${refs}`]
    .concat(nd ? [`Horizons with all four networks: ${nd}; an ablation has a lower mean MSE than OFA in ${nb} of ${na} comparisons`] : [])
    .concat(np ? [`Horizons with runs pending: ${np}`] : []),
  ofaCostPending: H => [`One Fits All, H = ${H}: results pending`],
  ofaCost: (H, rows) => [`H = ${H}, parameters and training time:`].concat(rows.map(r => `${r.n}: ${r.all} million parameters, ${r.tr} million trained; ${r.se} seconds per epoch, ${r.ep} epochs on average (${r.k} seed${r.k === 1 ? '' : 's'})`)),
  ctxMae: (per, S, rows) => [`${S} over 24 hours, target days from ${per}:`]
    .concat(rows.map(r => `${r.g}, ${r.n} days: lowest ${r.best} ${r.bv}; Chronos-2 ${r.u} without the flag, ${r.f} with it (DM test ${r.fu}); Qwen3-8B direct ${r.nt} without the text, ${r.tx} with it (${r.tn})`
      + (r.c3t !== null ? `; Chronos-3 ${r.c3u} without the text, ${r.c3t} with it (${r.c3})` : ''))),
  ctxDay: (text, g, ex, list) => [`${text} (${g})${ex ? '; the public holiday with the median gain of the calendar flag' : ''}`,
    `MAE over the 24 hours (MW), lowest first: ${list}`],
  plan: (rows, m, g, nw, list) => rows.map(r => `${r.n}: ${r.acc}; ${r.secs} seconds and ${r.tok} tokens per decision`)
    .concat([`Wrong decisions of the ${m.toLowerCase()}, ${g}: ${nw}`]).concat(list),
  agent: (rules, s, cand, runs) => [`Geometric mean of the test MASE relative to the seasonal naive forecast over the seven series: ${rules}`,
    `${s}, test MASE of the candidates: ${cand}`]
    .concat(runs.map(r => `${r.n}: choice ${r.c}; ${r.nbt} backtest${r.nbt === 1 ? '' : 's'}` + (r.bt ? ` (validation MASE: ${r.bt})` : '') + `; ${r.secs} seconds, ${r.tok} tokens`)),
};
"""


def _slide_pages(sp):
    """interactive_common.slide_pages, with the placeholder charts located by the title of their frame."""
    import types
    import interactive_common as ic
    real = types.SimpleNamespace(**{k: getattr(sp, k) for k in dir(sp) if not k.startswith('__')})
    real.BLOCKS = [b for b in sp.BLOCKS if b[1] not in PENDING_CHARTS]
    res = _ORIG(real)
    if PENDING_CHARTS:
        tex = os.path.join(ic.ROOT, TEX)
        frames = ic.frames_of(open(tex + '.tex', encoding='utf-8').read())
        pages = re.findall(r'\\beamer@framepages \{(\d+)\}\{(\d+)\}', open(tex + '.nav', encoding='utf-8').read())
        for a, chart, _ in sp.BLOCKS:
            if chart in PENDING_CHARTS:
                k = next(k for k, (t, _) in enumerate(frames) if ic.latex_text(t) == FALLBACK[a])
                res[chart] = (int(pages[k][0]), FALLBACK[a])
    return {c: res[c] for _, c, _ in sp.BLOCKS}


_ORIG = None

if __name__ == '__main__':
    import interactive_common
    _ORIG = interactive_common.slide_pages
    interactive_common.slide_pages = _slide_pages
    interactive_common.build(sys.modules[__name__])
