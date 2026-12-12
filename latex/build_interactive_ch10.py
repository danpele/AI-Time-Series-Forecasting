"""Build the interactive page of Chapter 10 (time series foundation models I: pretraining, tokenisation and zero-shot
forecasting): interactive/ch10.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch10.js, data in interactive/ch10_data.js (Quantlets/Ch_10/export_interactive.py),
readout texts in interactive/ch10_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_10/export_interactive.py && python3 latex/build_interactive_ch10.py && python3 latex/build_web_lecture.py 10

Charts without a block: the photographs. The zero-shot forecasts are not recomputed in the browser: the page reads the
cached forecasts and scores of the chapter's code and computes on top of them the geometric means over subsets of series,
the coverage of quantile bands, the Chronos tokens for any number of bins, new KernelSynth draws and TSMixup mixtures.

A block whose caches are missing (Chronos Benchmark II, ETT) or whose chart is not yet in the compiled deck is left out; it
appears at the position of its chart in the deck once its caches and chart exist and the export and this build are run again.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 10
TEX = 'EN/Courses/chapter10_foundation_models_pretraining_zero_shot'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_10'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
_s = open(os.path.join(ROOT, 'interactive', 'ch10_data.js'), encoding='utf-8').read()
DATA = json.loads(_s[_s.index('=') + 1:].strip().rstrip(';'))
NUM = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_10', 'ch10_numbers.json')))
FIRST_SECTION = "Today's question"

AVAIL = {'bench2': 'b2' in DATA, 'ett': 'ett' in DATA, 'ctx': 'ctx' in DATA}
CANDIDATES = ['opening', 'sizes', 'tsmixup', 'kernelsynth', 'tokens', 'bench2', 'playground', 'series', 'ser_mase',
              'ser_wql', 'fan', 'ctx', 'ett']


def _deck_blocks():
    """BLOCKS and SECTIONS from the deck: each chart at its position in the .tex, under the title of its section."""
    s = open(os.path.join(ROOT, TEX + '.tex'), encoding='utf-8').read()
    end = s.find(r'\section{References}')
    body = s[:end] if end > 0 else s
    secs = [(m.start(), m.group(1)) for m in re.finditer(r'\\section\{([^{}]*)\}', body)]
    found = []
    for a in CANDIDATES:
        if a in AVAIL and not AVAIL[a]:
            print(f'ch10: block {a} left out (caches missing)')
            continue
        m = re.search(r'includegraphics[^{]*\{aits_ch10_' + re.escape(a) + r'(\.\w+)?\}', body)
        if m is None:
            print(f'ch10: block {a} left out (chart aits_ch10_{a} not in the compiled deck yet)')
            continue
        before = [t for p, t in secs if p < m.start()]
        found.append((m.start(), a, before[-1] if before else FIRST_SECTION))
    found.sort()
    key = lambda t: re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')[:40]      # noqa: E731
    blocks = [(a, 'aits_ch10_' + a, key(t)) for _, a, t in found]
    return blocks, {key(t): t.replace('--', '–') for _, _, t in found}


BLOCKS, SECTIONS = _deck_blocks()

PFX = {'opening': 'op', 'sizes': 'sz', 'tsmixup': 'mx', 'kernelsynth': 'ks', 'tokens': 'tk', 'bench2': 'b2',
       'playground': 'pg', 'series': 'se', 'ser_mase': 'sm', 'ser_wql': 'sw', 'fan': 'fa', 'ctx': 'cx', 'ett': 'et'}

L = dict(h1='Chapter 10 · Time series foundation models I: pretraining, tokenisation and zero-shot forecasting',
         note='The slide of the lecture is on the left, the same figure on the right, drawn in the browser from the same data '
              'and the same forecasts. Chronos-Bolt, TimesFM 2.5 and Moirai 2.0 forecast every series zero-shot, with the '
              'weights of the official Hugging Face repositories of their authors; the benchmarks are the seasonal naive '
              'forecast, AutoETS, AutoTheta, AutoARIMA and their combination of Chapter 2, refitted at every origin. MASE '
              'scores the median forecast, WQL the nine quantile forecasts. The ▶ button moves one parameter of the figure '
              'step by step: the set of series in a geometric mean, a Dirichlet draw, a KernelSynth draw, the number of '
              'bins of the Chronos tokeniser, the hour of the forecast day, the series, the forecast origin or the horizon.',
         src='Data: Romanian hourly load and German-Luxembourg day-ahead price (ENTSO-E transparency data through '
             'Energy-Charts); ETTh1 and ETTm2, Zhou et al. (2021); UCI electricity, client MT_002, Trindade (2015); '
             'weather station Beutenberg of the Max Planck Institute for Biogeochemistry, Jena, 2020 (CC BY 4.0); M5 '
             'competition, store CA_1, FOODS_3; FRED-MD, vintage 2026-10, INDPRO; Chronos Benchmark II, Ansari et al. '
             '(2024). Pretrained weights: amazon/chronos-bolt-*, amazon/chronos-t5-small, google/timesfm-2.5-200m-pytorch '
             '(Apache 2.0) and Salesforce/moirai-2.0-R-small (CC BY-NC 4.0), revisions fixed in the chapter code.')

SER = DATA['sc']['series']
SHORT = DATA['sc']['short']
SUBSETS = ([('all', 'All seven series'), ('unseen', 'Series no model has seen')]
           + [(f'drop_{s}', f'Without {SHORT[s]}') for s in SER])


def widgets():
    W = {
     'opening': (select('op-s', 'Series in the geometric mean', SUBSETS, 'all') + play('op'), charts('op-a', 'op-b')),
     'sizes': (select('sz-s', 'Series in the geometric mean', SUBSETS, 'all') + play('sz'), charts('sz-c')),
     'tsmixup': (select('mx-d', 'Dirichlet weights', [('0', 'Draw of the slide')] + [(str(i), f'New draw {i}') for i in range(1, 13)], '0')
                 + play('mx'), charts('mx-c')),
     'kernelsynth': (select('ks-d', 'Kernel draws', [('0', 'Draws of the slide')] + [(str(i), f'New draw {i}') for i in range(1, 7)], '0')
                     + play('ks'), charts('ks-c')),
     'tokens': (select('tk-b', 'Number of bins B', [(str(b), f'B = {b}') for b in (4094, 1024, 256, 64, 16)], '4094') + play('tk'),
                charts('tk-a', 'tk-b2')),
     'bench2': (select('b2-m', 'Models', [('all', 'All four'), ('bolt_small', 'Chronos-Bolt small'), ('bolt_base', 'Chronos-Bolt base'),
                                          ('t5_small', 'Chronos-T5 small'), ('snaive', 'Seasonal naive')], 'all') + play('b2'),
                charts('b2-a', 'b2-b')),
     'playground': (select('pg-q', 'Quantile band', [('0', '10%–90%'), ('1', '20%–80%'), ('2', '30%–70%'), ('3', '40%–60%')], '0')
                    + slider('pg-h', 'Hour of the day (readout)', 0, 23, 1, 8) + play('pg'), charts('pg-c')),
     'series': (select('se-s', 'Series', [('all', 'All seven')] + [(s, SHORT[s]) for s in SER], 'all') + play('se'), charts('se-c')),
     'ser_mase': (select('sm-s', 'Series highlighted', [('none', 'None')] + [(s, SHORT[s]) for s in SER], 'none') + play('sm'),
                  charts('sm-c')),
     'ser_wql': (select('sw-s', 'Series highlighted', [('none', 'None')] + [(s, SHORT[s]) for s in SER], 'none') + play('sw'),
                 charts('sw-c')),
     'fan': (slider('fa-o', 'Forecast origin (1 to 73)', 0, 72, 1, 72) + play('fa'), charts('fa-c')),
     'ctx': (select('cx-s', 'Series (right)', [(s, SHORT[s]) for s in SER], 'ro_load') + play('cx'), charts('cx-a', 'cx-b')),
     'ett': (select('et-h', 'Horizon of the readout and tests', [(str(h), f'H = {h}') for h in (96, 192, 336, 720)], '96') + play('et'),
             charts('et-a', 'et-b')),
    }
    return {a: W[a] for a, _, _ in BLOCKS}


f = lambda x, d=0: f'{x:,.{d}f}'.replace('-', '−')                      # noqa: E731
pp = lambda p: 'p < 0.001' if p < 0.001 else f'p = {f(p, 3)}'             # noqa: E731


def _qa():
    S = NUM['scores']
    A, R, rel, dm = S['agg'], S['R'], S['rel'], S['dm']
    NM = DATA['sc']['names']
    Q = {}
    Q['opening'] = ('Which family has the lowest relative MASE over the seven series, and does the order change on the two '
                    'series that no model declares in its pretraining data?',
                    f"The pretrained models: TimesFM 2.5 {f(A['timesfm25']['mase'], 3)}, Moirai 2.0 {f(A['moirai2']['mase'], 3)}, "
                    f"Chronos-Bolt base {f(A['bolt_base']['mase'], 3)}, against {f(A['comb']['mase'], 3)} for the combination of "
                    "ETS, Theta and ARIMA. Choose “Series no model has seen” to recompute the geometric means on the Romanian "
                    "load and the German price only: the pretrained models stay ahead of the benchmarks there.")
    Q['sizes'] = ('Does a larger Chronos-Bolt forecast better on the seven series?',
                  f"Only up to small. Relative WQL: tiny {f(A['bolt_tiny']['wql'], 3)}, mini {f(A['bolt_mini']['wql'], 3)}, small "
                  f"{f(A['bolt_small']['wql'], 3)}, base {f(A['bolt_base']['wql'], 3)}. Moirai 2.0 small, with 11.4 million "
                  f"parameters, reaches {f(A['moirai2']['wql'], 3)}: the architecture and the corpus matter more than the size "
                  'on these series, and seven series cannot estimate a scaling exponent.')
    lam = NUM['synth']['lam']
    Q['tsmixup'] = ('Why are the windows mean-scaled before they are mixed?',
                    'So that no series dominates the mixture through its units: the load is in thousands of MW, the price in '
                    f"tens of EUR/MWh. After scaling, the weights alone decide the shape; on the slide they are "
                    f"{', '.join(f(v, 2) for v in lam)}, and the series with the largest weight sets most of the shape.")
    Q['kernelsynth'] = ('What does a product of a linear and a smooth kernel produce, compared with their sum?',
                        'A product modulates: a smooth series whose variance changes with time. A sum superposes: a smooth '
                        'series plus a linear trend. The kernel compositions of the slide are: '
                        + '; '.join(f'{i + 1}: {lab.replace(" x ", " × ")}' for i, lab in enumerate(NUM['synth']['labels'])) + '.')
    T_ = NUM['tokens']
    Q['tokens'] = ('How many of the 4094 tokens does four weeks of Romanian load use, and how large is the quantisation error?',
                   f"{T_['ids_used']} tokens, ids {T_['id_min']} to {T_['id_max']}: the scaled load lies between {f(T_['zmin'], 3)} "
                   f"and {f(T_['zmax'], 3)}, a narrow part of [−15, 15]. With s = {f(T_['s'], 1)} MW one bin is {f(T_['width_mw'], 1)} "
                   f"MW wide; the mean absolute quantisation error is {f(T_['meanerr'], 1)} MW and the largest {f(T_['maxerr'], 1)} MW. "
                   'Fewer bins make the error grow in proportion to the bin width.')
    if AVAIL['bench2']:
        B = NUM['bench2']
        md = {k: 100 * B['maxreldiff'][k]['wql'] for k in ('bolt_small', 'bolt_base', 't5_small')}
        Q['bench2'] = ('How close are our Benchmark II scores to the published ones, and why can Chronos-T5 differ more?',
                       f"Largest relative WQL difference over {B['n_data']} data sets: Chronos-Bolt small {f(md['bolt_small'], 1)}%, "
                       f"Chronos-Bolt base {f(md['bolt_base'], 1)}%, Chronos-T5 small {f(md['t5_small'], 1)}%. Chronos-Bolt "
                       'outputs its quantiles directly, so they are deterministic; Chronos-T5 samples 20 paths, so its quantiles '
                       'depend on the random seed.')
    P = NUM['worked']['playground']
    Q['playground'] = ('The browser and Python return the same quantiles for 12 November 2026. What does that establish?',
                       'That the model, its weights and the preprocessing of the context are the same in both. It says nothing '
                       f"about accuracy over many days: on this day the MAE is {f(P['mae_chronos'], 1)} MW against "
                       f"{f(P['mae_snaive'], 1)} MW for the weekly seasonal naive forecast, and the 10%–90% band covers "
                       f"{f(P['coverage_80'], 3)} of the 24 hours.")
    Ser = NUM['series']
    lk = DATA['sc']['leak']
    FMN = ('Chronos-Bolt', 'TimesFM 2.5', 'Moirai 2.0')
    seen = [f"{SHORT[x]} ({', '.join(m for m, v in zip(FMN, lk[x]) if v != 'no')})" for x in SER if any(v != 'no' for v in lk[x])]
    unseen = [SHORT[x] for x in SER if all(v == 'no' for v in lk[x])]
    Q['series'] = ('Which of the seven series could be in the pretraining corpus of a model?',
                   'Those its authors declare: ' + '; '.join(seen) + '. No model declares ' + ' or '.join(unseen)
                   + f". The evaluation uses {sum(r['n_orig'] for r in Ser.values())} rolling origins in total.")
    below = {k: sum(1 for s in SER if rel[k][s]['mase'] < min(rel[b][s]['mase'] for b in ('ets', 'theta', 'arima', 'comb')))
             for k in ('bolt_base', 'timesfm25', 'moirai2')}
    Q['ser_mase'] = ('On how many series is each pretrained model below every benchmark in relative MASE?',
                     f"Chronos-Bolt base {below['bolt_base']}, TimesFM 2.5 {below['timesfm25']}, Moirai 2.0 {below['moirai2']} of 7. "
                     f"On INDPRO AutoETS has {f(rel['ets']['indpro']['mase'], 3)}, ahead of Chronos-Bolt base "
                     f"({f(rel['bolt_base']['indpro']['mase'], 3)}) and Moirai 2.0 ({f(rel['moirai2']['indpro']['mase'], 3)}); "
                     f"TimesFM 2.5 has {f(rel['timesfm25']['indpro']['mase'], 3)} on a series it declares as seen.")
    Q['ser_wql'] = ('Are the pretrained quantiles calibrated where they are sharp?',
                    f"Mostly. On the Romanian load the 10%–90% band of Chronos-Bolt base covers {f(R['ro_load']['bolt_base']['cov80'], 2)} "
                    f"of the values (nominal 0.80), with a relative WQL of {f(rel['bolt_base']['ro_load']['wql'], 3)}; on M5 the band "
                    f"of Moirai 2.0 covers {f(R['m5_foods']['moirai2']['cov80'], 2)}: sharp but too narrow.")
    FN = S['fan']
    Q['fan'] = ('Does one forecast day show which pretrained model is most accurate on the Romanian load?',
                f"No. On {FN['day']} the MAE is {f(FN['bolt_base']['mae'])} MW for Chronos-Bolt base, {f(FN['timesfm25']['mae'])} for "
                f"TimesFM 2.5, {f(FN['moirai2']['mae'])} for Moirai 2.0 and {f(FN['ets']['mae'])} for AutoETS; move the origin to "
                'see the order change. The tables score all 73 origins and test the differences.')
    C = NUM.get('context')
    if C:
        Q['ctx'] = ('How long a context do the pretrained models need?',
                    'Longer contexts help on average: relative MASE over seven series '
                    + '; '.join(f"{NM[k]} {f(C['gm'][k]['64'], 3)} with L = 64, {f(C['gm'][k]['2048'], 3)} with L = 2048"
                                for k in ('bolt_base', 'timesfm25', 'moirai2'))
                    + f". On the Romanian load L = 64 hours misses the weekly cycle (Chronos-Bolt base MASE "
                      f"{f(C['ro']['bolt_base']['64'], 3)}, against {f(C['ro']['bolt_base']['2048'], 3)} with L = 2048).")
    if AVAIL['ett']:
        E = NUM['ett']
        fm96 = {k: E['fm'][f'{k}_ETTh1']['96']['mse'] for k in ('bolt_small', 'bolt_base', 'timesfm25', 'moirai2')
                if f'{k}_ETTh1' in E['fm']}
        rf96 = {m: E['ref'][f'{m}_ETTh1']['96'] for m in ('olsn', 'tsmixer', 'patchtst', 'tide', 'dlinear')
                if f'{m}_ETTh1' in E['ref']}
        RN = {'olsn': 'OLS-N', 'tsmixer': 'TSMixer', 'patchtst': 'PatchTST', 'tide': 'TiDE', 'dlinear': 'DLinear'}
        bf, br = min(fm96, key=fm96.get), min(rf96, key=rf96.get)
        Q['ett'] = ('Do the zero-shot models match the trained models of Chapters 7 to 9 on ETT?',
                    f"ETTh1 at H = 96: best zero-shot model {NM[bf]} with MSE {f(fm96[bf], 3)}, best trained model {RN[br]} with "
                    f"{f(rf96[br], 3)}. Moirai 2.0 trains on the ETT train splits, so its ETT scores are not zero-shot in the "
                    'strict sense. The Diebold–Mariano tests compare each model with OLS-N on the same test windows.')
    return {a: Q.get(a, ('', '')) for a, _, _ in BLOCKS}


QA = _qa()

TEXT_JS = r"""window.CH10_TEXT = {
  opening: (set, rows, b) => [`Geometric means over ${set} of the scores relative to the seasonal naive forecast`]
    .concat(rows.map(r => `${r.n}: relative MASE ${r.m}, relative WQL ${r.w}`))
    .concat([`Best benchmark: ${b.bm} (MASE ${b.bmv}), ${b.bw} (WQL ${b.bwv})`]),
  sizes: (set, bolts, other) => [`Geometric means over ${set}`]
    .concat(bolts.map(r => `${r.n} (${r.p} million parameters): relative WQL ${r.w}, relative MASE ${r.m}`))
    .concat(other.map(r => `${r.n} (${r.p} million parameters): relative WQL ${r.w}, relative MASE ${r.m}`)),
  mix: (draw, w, mx, mv) => [`Weights of ${draw} (Dirichlet with α = 1.5, k = 3): ${w}`,
    `Largest weight: ${mx}, ${mv}; windows of 512 hours, each divided by its mean absolute value`],
  ks: (draw, labels) => [`Kernel compositions of ${draw} (1024 steps, J = 5):`].concat(labels),
  tokens: (B, o) => [`B = ${B} bins on [−15, 15], bin width ${o.w} in scaled units, ${o.wmw} MW at the scale s = ${o.s} MW`,
    `Tokens used: ${o.used} distinct, ids ${o.lo} to ${o.hi}`,
    `Quantisation error: mean ${o.me} MW, largest ${o.mx} MW`,
    `First four hours: load ${o.first} MW, tokens ${o.ids}`],
  playground: (day, o) => [`Chronos-Bolt tiny, ${day}, context of 672 hours: MAE ${o.mae} MW, weekly seasonal naive ${o.maesn} MW, MASE ${o.mase}`,
    `${o.lab}: covers ${o.cov} of the 24 hours (nominal ${o.nom})`,
    `Hour ${o.h}:00: quantiles 0.1, 0.5, 0.9 = ${o.q1}, ${o.q5}, ${o.q9} MW; actual ${o.y} MW`],
  series: list => list.map(r => `${r.n} (${r.unit}): ${r.vals} values, ${r.no} origins, H = ${r.H}, forecast targets from ${r.a} to ${r.b}`),
  serAll: (M, below) => [`Relative ${M}: series on which each pretrained model is below every benchmark of Chapter 2`]
    .concat(below.map(r => `${r.n}: ${r.c} of 7`)),
  serOne: (M, s, list, best, dm, n) => [`${s}, relative ${M}, lowest first: ${list}`,
    `Diebold–Mariano tests on the MASE of ${n} origins against the best benchmark (${best}), HLN correction; negative t: lower error than the benchmark: ${dm}`],
  fan: (day, k, n, list, ets, mase) => [`Origin ${k} of ${n}, forecast day ${day}`,
    `MAE (MW): ${list}; AutoETS ${ets}`, `MASE of this origin: ${mase}`],
  ctx: (s, list, gm, sn) => [`${s}, MASE against the context length:`].concat(list)
    .concat([`Seasonal naive MASE on ${s}: ${sn}`, `Seven series, relative MASE: ${gm}`]),
  b2: (n, agg, diff) => [`${n} data sets of Chronos Benchmark II; geometric means of the scores relative to the published seasonal naive scores:`]
    .concat(agg).concat(diff),
  ett: (H, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, H = ${H}, zero-shot (every stride-th test window, ${o[d].n} windows): ${o[d].fm}`)
    .concat(['ETTh1', 'ETTm2'].map(d => `${d}, H = ${H}, trained (all test windows): ${o[d].ref}; OLS-N on the same subset ${o[d].sub}, on all windows ${o[d].full}`))
    .concat(['ETTh1', 'ETTm2'].map(d => `${d}, H = ${H}, Diebold–Mariano tests against OLS-N (negative t: lower loss than OLS-N): ${o[d].dm}`)),
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
