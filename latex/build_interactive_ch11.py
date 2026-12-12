"""Build the interactive page of Chapter 11 (time series foundation models II: the 2026 generation): interactive/ch11.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch11.js, data in interactive/ch11_data.js (Quantlets/Ch_11/export_interactive.py),
readout texts in interactive/ch11_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_11/export_interactive.py && python3 latex/build_interactive_ch11.py && python3 latex/build_web_lecture.py 11

Charts without a block: the photographs. The forecasts are not recomputed in the browser: the page reads the per-origin
scores and quantiles of the cached runs of the chapter's code and computes on top of them MASE, WQL, pinball losses,
coverage, Diebold-Mariano tests, geometric means over subsets of series, log-log slopes and cost/accuracy fronts.

A block whose caches are missing (the sixteen 2026 models on the seven series, fine-tuning) or whose chart is not yet in the
compiled deck is left out; it appears at the position of its chart in the deck once its caches and chart exist and the
export and this build are run again.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 11
TEX = 'EN/Courses/chapter11_foundation_models_2026_generation'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_11'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
_s = open(os.path.join(ROOT, 'interactive', 'ch11_data.js'), encoding='utf-8').read()
DATA = json.loads(_s[_s.index('=') + 1:].strip().rstrip(';'))
NUM = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_11', 'ch11_numbers.json')))
TM = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_11', 'tsfm_models_numbers.json')))
FIRST_SECTION = "Today's question"

AVAIL = {'ser': 'ser' in DATA, 'scale': 'ser' in DATA, 'cpu_front': 'ser' in DATA and 'cost' in DATA, 'ft': 'ft' in DATA}
CANDIDATES = ['cov_gain', 'cat_frontier', 'cov_data', 'cov_ablation', 'cov_day', 'epf_mae', 'epf_dm', 'cat_size', 'ser',
              'scale', 'cpu_front', 'ft']


def _deck_blocks():
    """BLOCKS and SECTIONS from the deck: each chart at its position in the .tex, under the title of its section."""
    s = open(os.path.join(ROOT, TEX + '.tex'), encoding='utf-8').read()
    end = s.find(r'\section{References}')
    body = s[:end] if end > 0 else s
    secs = [(m.start(), m.group(1)) for m in re.finditer(r'\\section\{([^{}]*)\}', body)]
    found = []
    for a in CANDIDATES:
        if a in AVAIL and not AVAIL[a]:
            print(f'ch11: block {a} left out (caches missing)')
            continue
        m = re.search(r'includegraphics[^{]*\{aits_ch11_' + re.escape(a) + r'(\.\w+)?\}', body)
        if m is None:
            print(f'ch11: block {a} left out (chart aits_ch11_{a} not in the compiled deck yet)')
            continue
        before = [t for p, t in secs if p < m.start()]
        found.append((m.start(), a, before[-1] if before else FIRST_SECTION))
    found.sort()
    key = lambda t: re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')[:40]      # noqa: E731
    blocks = [(a, 'aits_ch11_' + a, key(t)) for _, a, t in found]
    return blocks, {key(t): t.replace('--', '–') for _, _, t in found}


BLOCKS, SECTIONS = _deck_blocks()

PFX = {'cov_gain': 'cg', 'cat_frontier': 'cf', 'cov_data': 'cd', 'cov_ablation': 'ab', 'cov_day': 'dy', 'epf_mae': 'em',
       'epf_dm': 'ed', 'cat_size': 'cs', 'ser': 'sr', 'scale': 'sl', 'cpu_front': 'cp', 'ft': 'ft'}

L = dict(h1='Chapter 11 · Time series foundation models II: the 2026 generation',
         note='The slide of the lecture is on the left, the same figure on the right, drawn in the browser from the same data '
              'and the same forecasts. The 2026 models (Chronos-2, Chronos-3, TimesFM-3, TiRex-2, t0-gamma, Timestral) '
              'forecast the Romanian hourly load at the 73 rolling origins of Chapter 10, with and without temperature, '
              'day-ahead price and holiday known over the 24 hours, and the day-ahead prices of France and Belgium in 2016 '
              'against LEAR, the benchmark of Lago et al. (2021). MASE scores the median forecast, WQL and the pinball '
              'losses the nine quantile forecasts; Diebold–Mariano tests use the HLN correction. The ▶ button moves one '
              'parameter of the figure step by step: the model, the score, the set of covariates, the forecast origin, the '
              'season, the month or quarter of 2016, the time budget or the members of a model family.',
         src='Data: Romanian hourly load, day-ahead load forecast of the transmission system operator and Romanian day-ahead '
             'price (ENTSO-E transparency data through Energy-Charts); hourly 2 m temperature of seven Romanian cities, ERA5 '
             '(Hersbach et al. 2020) through Open-Meteo; French and Belgian day-ahead prices with their exogenous forecasts, '
             'Lago et al. (2021); the seven series of Chapter 10; fev-bench results of 100 tasks, Shchur et al. (2025). '
             'Pretrained weights from the Hugging Face repositories of their authors, revisions fixed in the chapter code.')

NM = DATA['cov']['names']
CMOD = DATA['cov']['models']
SCORE_OPTS = ([('mase', 'MASE'), ('wql', 'WQL (nine quantile levels)')]
              + [(f'q{j}', f'Scaled pinball loss, τ = 0.{j + 1}') for j in range(9)])


def _cmod_by_mase():
    R, sy = DATA['cov']['runs'], DATA['cov']['sy']
    return sorted(CMOD, key=lambda k: sum(R[k + '_C']['m']) / len(sy))


def _logrange(vals, pad=0.1):
    lo, hi = math.log10(min(vals)), math.log10(max(vals))
    return math.floor(lo * 10) / 10 - pad, math.ceil(hi * 10) / 10 + pad


def widgets():
    fv = [r[2] for r in DATA['fev']['rows']] + ([DATA['fev']['stat'][0]] if DATA['fev'].get('stat') else [])
    flo, fhi = _logrange(fv, 0)
    flo = math.floor(flo * 5) / 5
    fhi = math.ceil(fhi * 5) / 5
    W = {
     'cov_gain': (select('cg-m', 'Score', [('mase', 'MASE'), ('wql', 'WQL'), ('cov', 'Coverage of the 10%–90% band')], 'mase')
                  + select('cg-k', 'Model in the readout (bold)', [(k, NM[k]) for k in _cmod_by_mase()], NUM['cov']['best_C'][:-2])
                  + play('cg'), charts('cg-c')),
     'cat_frontier': (slider('cf-b', 'Time budget', f'{flo:.1f}', f'{fhi:.1f}', 0.1, f'{fhi:.1f}') + play('cf'), charts('cf-c')),
     'cov_data': (select('cd-p', 'Days', [('all', 'All 681 days'), ('winter', 'Winter'), ('spring', 'Spring'), ('summer', 'Summer'),
                                         ('autumn', 'Autumn'), ('y2025', '2025'), ('y2026', '2026')], 'all') + play('cd'),
                  charts('cd-a', 'cd-b')),
     'cov_ablation': (select('ab-s', 'Score', SCORE_OPTS, 'mase') + play('ab'), charts('ab-c')),
     'cov_day': (select('dy-k', 'Model', [(k, NM[k]) for k in _cmod_by_mase()], DATA['day']['best'])
                 + slider('dy-o', 'Forecast origin', 0, 72, 1, 0) + play('dy'), charts('dy-c')),
     'epf_mae': (select('em-mk', 'Market', [('both', 'France and Belgium'), ('FR', 'France'), ('BE', 'Belgium')], 'both')
                 + select('em-p', 'Period', [('all', 'All of 2016')] + [(str(m), f'{mn} 2016') for m, mn in enumerate(
                     ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
                      'November', 'December'], 1)], 'all') + play('em'), charts('em-c')),
     'epf_dm': (select('ed-mk', 'Market', [('both', 'France and Belgium'), ('FR', 'France'), ('BE', 'Belgium')], 'both')
                + select('ed-p', 'Period', [('all', 'All of 2016')] + [(f'Q{q}', f'Quarter {q} of 2016') for q in range(1, 5)], 'all')
                + play('ed'), charts('ed-c')),
     'cat_size': (select('cs-d', 'Members in the log-linear fit', [('0', 'All members'), ('1', 'Without the largest'),
                                                                   ('2', 'Without the two largest')], '0') + play('cs'), charts('cs-c')),
    }
    if AVAIL['ser']:
        SR = DATA['ser']
        subs = [('all', 'All seven series')] + [(f'drop_{s}', f'Without {SR["short"][s]}') for s in SR['series']]
        W['ser'] = (select('sr-s', 'Series in the geometric mean', subs, 'all') + play('sr'), charts('sr-c'))
        W['scale'] = (select('sl-m', 'Score', [('wql', 'Relative WQL'), ('mase', 'Relative MASE')], 'wql')
                      + select('sl-s', 'Series in the geometric mean', subs, 'all') + play('sl'), charts('sl-c'))
    if AVAIL['cpu_front']:
        clo, chi = _logrange(list(DATA['cost']['ms'].values()))
        W['cpu_front'] = (slider('cp-b', 'Time budget per forecast', f'{clo:.1f}', f'{chi:.1f}', 0.1, f'{chi:.1f}') + play('cp'),
                          charts('cp-c'))
    if AVAIL['ft']:
        W['ft'] = (select('ft-s', 'Score (right)', SCORE_OPTS[1:], 'wql') + play('ft'), charts('ft-c'))
    return {a: W[a] for a, _, _ in BLOCKS}


f = lambda x, d=0: f'{x:,.{d}f}'.replace('-', '−')                      # noqa: E731
pp = lambda p: 'p < 0.001' if p < 0.001 else f'p = {f(p, 3)}'             # noqa: E731


def _date(d):
    import datetime
    t = datetime.date.fromisoformat(d)
    return f'{t.day} {t:%B %Y}'


def _hours(s):
    return f'{f(s, 0)} seconds' if s < 600 else f'{f(s / 3600, 1)} hours' if s < 36000 else f'{f(s / 3600, 0)} hours'


def _qa():
    C = NUM['cov']
    R, dm = C['R'], C['dm']
    Q = {}
    b = C['best_C'][:-2]
    sig = [k for k in CMOD if dm[f'{k}_CvU']['p'] < 0.05 and dm[f'{k}_CvU']['dbar'] < 0]
    Q['cov_gain'] = ('Does every model that accepts covariates forecast the load better with them?',
                     f"No. The MASE falls significantly for {len(sig)} of {len(CMOD)} models, most for {NM[b]} "
                     f"({f(R[b + '_U']['mase'], 3)} without, {f(R[b + '_C']['mase'], 3)} with covariates, {pp(dm[b + '_CvU']['p'])}). "
                     f"t0-gamma ({pp(dm['t0gamma_CvU']['p'])}) and TiRex-2 ({pp(dm['tirex2_CvU']['p'])}) do not gain: the "
                     "interface accepts covariates, the network may ignore them. With covariates the best model is not separated "
                     f"from the operator's forecast (MASE {f(R['tso']['mase'], 3)}, {pp(dm[b + '_C_vTSO']['p'])}).")
    F = TM['frontier']
    Q['cat_frontier'] = ('Can the fev-bench times rank the models by cost?',
                         'Only by order of magnitude: each submission reports the time on its own hardware. '
                         f"{len(F['front'])} of {F['n_models']} models are on the front, from {F['fastest_front']['name']} "
                         f"(skill {f(F['fastest_front']['skill'], 3)} in {_hours(F['fastest_front']['time_s'])}) to "
                         f"{F['best']['name']} ({f(F['best']['skill'], 3)} in {_hours(F['best']['time_s'])}); the statistical "
                         f"ensemble reaches {f(F['stat']['stat_ensemble']['skill'], 3)} in {_hours(F['stat']['stat_ensemble']['time_s'])}. "
                         f"{len(F['non_commercial'])} of the {F['n_models']} models are flagged non-commercial.")
    Dd = C['data']
    Q['cov_data'] = ('Why can a linear temperature term not carry the covariate gain?',
                     f"The link is U-shaped: heating in winter, cooling in summer, with the fitted minimum of the load near "
                     f"{f(Dd['tmin'], 0)} °C; over all {Dd['n_days']} days the correlation of the daily means is "
                     f"{f(Dd['corr_temp_day'], 2)}. Choose winter or summer to see the two branches with opposite slopes. The "
                     f"price is correlated with the load at {f(Dd['corr_price_hour'], 2)} hour by hour, mostly through the daily "
                     f"cycle of both, and at {f(Dd['corr_price_day'], 2)} in daily means.")
    A = C['ablation']
    Q['cov_ablation'] = ('Which covariate carries the gain, and why is the gain an upper bound?',
                         f"Temperature: Chronos-3 base {f(A['c3_base']['H'], 3)} with the holiday only, {f(A['c3_base']['T'], 3)} "
                         f"with temperature and holiday; Chronos-2 {f(A['chronos2']['H'], 3)} and {f(A['chronos2']['T'], 3)}. The "
                         f"price adds little once temperature is in ({f(A['c3_base']['C'], 3)} and {f(A['chronos2']['C'], 3)} with "
                         'all three). The temperature over the 24 hours is the realised one, not a weather forecast issued before '
                         'the origin, so the gain is an upper bound on what a real forecast would deliver.')
    Dy = C['day']
    Q['cov_day'] = ('Does this day show that covariates help?',
                    f"It illustrates the mechanism: on {_date(Dy['date'])} the model without covariates copies "
                    f"the midday dip of the previous day (MAE {f(Dy['mae_U'])} MW); with covariates it does not "
                    f"({f(Dy['mae_C'])} MW, operator {f(Dy['mae_tso'])} MW; temperature and holiday only {f(Dy['mae_v']['T'])} MW, "
                    f"price and holiday {f(Dy['mae_v']['P'])} MW). It is the origin with the largest gain, chosen after the fact: "
                    'step through the 73 origins to see days where the covariates do not help. The evidence is the test over all origins.')
    E = NUM['epf']
    ER, rep = E['R'], E['replication']
    Q['epf_mae'] = ('How far ahead of LEAR are the foundation models in 2016, and is our LEAR the published one?',
                    f"Chronos-3 base joint has MAE {f(ER['Chronos-3 base joint']['mae'], 2)} EUR/MWh, Chronos-2 "
                    f"{f(ER['Chronos-2']['mae'], 2)}, LEAR {f(ER['LEAR']['mae'], 2)}: gains over LEAR of {f(E['gain_c3j_lear'], 0)}% and "
                    f"{f(E['gain_c2_lear'], 0)}%. TimesFM 2.5, with the price alone, has {f(ER['TimesFM 2.5']['mae'], 2)}. Our "
                    f"LEAR on the {rep['n_days']} test days of the paper: France {f(rep['ours']['FR'], 2)} (published "
                    f"{f(rep['pub_lear']['FR'], 2)}), Belgium {f(rep['ours']['BE'], 2)} ({f(rep['pub_lear']['BE'], 2)}).")
    dme = E['dm']
    Q['epf_dm'] = ('Is Chronos-3 base joint significantly more accurate than Chronos-3 base forecasting each market alone?',
                   f"Not at 5%: one-sided {pp(dme['Chronos-3 base|Chronos-3 base joint']['p_one'])} for the daily sums over both "
                   f"markets in 2016. Chronos-2 against LEAR: {pp(dme['LEAR|Chronos-2']['p_one'])}; Chronos-3 base joint against "
                   f"Chronos-2: {pp(dme['Chronos-2|Chronos-3 base joint']['p_one'])}. Not significant means not separated from "
                   'noise by this test, not equal accuracy.')
    W = NUM['worked']
    sz = TM['size']
    Q['cat_size'] = ('How much skill does a tenfold larger model add inside a family?',
                     f"The slope of skill on log10 of the size: Chronos-3 {f(W['fev_slope_Chronos-3'], 3)}, Toto 2.0 "
                     f"{f(W['fev_slope_Toto 2.0'], 3)}, Timestral {f(W['fev_slope_Timestral'], 3)}. The curves flatten: Toto 2.0 "
                     f"1B {f(sz['Toto 2.0']['Toto 2.0 1B']['skill'], 3)}, 2.5B {f(sz['Toto 2.0']['Toto 2.0 2.5B']['skill'], 3)}; "
                     'drop the largest members to see the slopes of Chronos-3, Toto 2.0 and Timestral rise. The recipe matters more than the size: Timestral 5M '
                     f"{f(sz['Timestral']['Timestral 5M']['skill'], 3)} against Toto 2.0 1B {f(sz['Toto 2.0']['Toto 2.0 1B']['skill'], 3)}.")
    S = NUM.get('ser')
    if AVAIL['ser'] and S:
        ag = S['agg']
        new = [k for k in S['models'] if k in DATA['ser']['new']]
        bn = min(new, key=lambda k: ag[k]['wql'])
        old = [k for k in S['models'] if k in DATA['ser']['old']]
        bo = min(old, key=lambda k: ag[k]['wql']) if old else None
        Q['ser'] = ('Do the 2026 models improve on Chapter 10 when they forecast the seven series without covariates?',
                    f"Best 2026 model in relative WQL: {NM[bn]} ({f(ag[bn]['wql'], 3)}, relative MASE {f(ag[bn]['mase'], 3)})"
                    + (f"; best model of Chapter 10: {NM[bo]} ({f(ag[bo]['wql'], 3)}, {f(ag[bo]['mase'], 3)})" if bo else '')
                    + (f"; combination of Chapter 2: {f(ag['comb']['wql'], 3)}, {f(ag['comb']['mase'], 3)}" if 'comb' in ag else '')
                    + '. Without covariates the gains of the covariate case do not appear; drop one series at a time to see '
                      'how much of the order rests on a single series.')
        sl = S.get('slopes', {})
        fams = [fm for fm in ('Chronos-3', 'Timestral', 'Toto 2.0', 'Chronos-Bolt') if f'{fm}_wql' in sl]
        if fams:
            Q['scale'] = ('Does relative WQL fall with model size on the seven series?',
                          'Log–log slope of relative WQL on the number of parameters: '
                          + ', '.join(f"{fm} {f(sl[fm + '_wql']['b'], 3)} (factor {f(sl[fm + '_wql']['factor10'], 3)} per tenfold size)"
                                      for fm in fams)
                          + '. Four points per family give a slope, not a law: no confidence band is claimed.')
    Co = NUM.get('cost')
    if AVAIL['cpu_front'] and Co:
        Q['cpu_front'] = ('Which models should be considered when the processor time per forecast is limited?',
                          'Only those on the front: ' + ', '.join(NM[k] for k in Co['front'])
                          + f". The fastest model ({NM[Co['fastest']]}) is {f(Co['ratio'], 0)} times faster than the slowest "
                            f"({NM[Co['slowest']]}); a model off the front is slower and no more accurate than one on it. Move the "
                            'budget to see the best model each budget allows.')
    Ft = NUM.get('ft')
    if AVAIL['ft'] and Ft:
        rows = []
        for m in Ft['info']:
            r = Ft['dm'][m]
            rows.append(f"{m.replace('_U', ', load only').replace('_C', ', covariates').replace('lora', 'LoRA').replace('full', 'all weights')}: "
                        f"MASE {f(Ft['R'][m]['mase'], 3)} against {f(Ft['R']['zs_' + m[-1]]['mase'], 3)} zero-shot "
                        f"(t = {f(r['hln'], 2)}, {pp(r['p'])})")
        Q['ft'] = ('Does fine-tuning Chronos-2 on the Romanian load beat the zero-shot model?', '; '.join(rows) + '.')
    return {a: Q.get(a, ('', '')) for a, _, _ in BLOCKS}


QA = _qa()

TEXT_JS = r"""window.CH11_TEXT = {
  opening: (n, s, u, c, chg, dcu, tso, mC, dct, mU, dut, on, om, dco, nsig, nm) => [
    `${n}, ${s} over 73 origins: ${u} without covariates, ${c} with temperature, price and holiday`,
    `MASE reduction with covariates: ${chg}%; Diebold–Mariano test on the origin MASE, with minus without: ${dcu}`,
    `Operator day-ahead forecast: MASE ${tso}; ${n} with covariates ${mC} (${dct}), without ${mU} (${dut})`,
    `Best model of Chapter 10, ${on}: MASE ${om}; ${n} with covariates against it: ${dco}`,
    `Covariate gain significant at 5% for ${nsig} of ${nm} models`],
  frontier: (n, nnc, nf, list, f0, fl, st, B, nin, best, bestC) => [
    `${n} pretrained models with published times, ${nnc} flagged non-commercial; ${nf} on the front: ${list}`,
    `Fastest on the front: ${f0.n}, skill ${f0.s} in ${f0.t}; best: ${fl.n}, skill ${fl.s} in ${fl.t}`]
    .concat(st ? [`Statistical ensemble: skill ${st.s} in ${st.t}`] : [])
    .concat([`Budget ${B}: ${nin} models; highest skill ${best}; highest among weights allowing commercial use ${bestC}`]),
  covData: (per, n, ct, tmin, cph, cpd) => [`${n} daily means, ${per}`,
    `Temperature: correlation with the load ${ct}; ` + (tmin === null ? 'the quadratic fit has its minimum at the edge of the temperature range' : `fitted minimum of the load at ${tmin} °C`),
    `Price: correlation with the load ${cph} hour by hour, ${cpd} in daily means`],
  ablation: (s, rows) => [`${s}, 73 origins, nested covariate sets:`]
    .concat(rows.map(r => `${r.n}: ${r.vals}`))
    .concat(rows.map(r => `${r.n}, Diebold–Mariano tests on the origin losses: temperature added to the holiday ${r.th}; price added to temperature ${r.ct}; price added to the holiday ${r.ph}`)),
  day: (n, o, N, day, hol, u, c, t, vs, best) => [`${n}, origin ${o} of ${N}, forecast day ${day}${hol ? ' (public holiday)' : ''}${best ? '; the origin with the largest covariate gain' : ''}`,
    `MAE: ${u} MW without covariates, ${c} MW with temperature, price and holiday` + (t === null ? '' : `, operator forecast ${t} MW`)]
    .concat(vs ? [`Nested sets: ${vs}`] : []),
  epfMae: (per, mk, nd, list, g2, g3, r) => [`MAE (EUR/MWh), ${per}, ${mk}, ${nd} days, lowest first: ${list}`,
    `Gain over LEAR: Chronos-2 ${g2}%, Chronos-3 base joint ${g3}%`,
    `LEAR on the ${r.n} test days of Lago et al. (2021): France ${r.fr} (published ${r.pfr}), Belgium ${r.be} (published ${r.pbe})`],
  epfDm: (per, mk, nd, sig, np, a, b, jo) => [`One-sided Diebold–Mariano tests on the daily sums of absolute errors, ${per}, ${mk}, ${nd} days: ${sig} of ${np} ordered pairs significant at 5%`,
    `Chronos-2 against LEAR: ${a}; Chronos-3 base joint against Chronos-2: ${b}`,
    'Joint against separate targets, change in the sum of absolute errors (two-sided test):'].concat(jo),
  size: (drop, rows) => [`Slope of the fev-bench skill on log10 of the number of parameters, ${['all members', 'without the largest member', 'without the two largest members'][drop]}:`]
    .concat(rows.map(r => `${r.f}: ${r.b} per tenfold size (${r.n} of ${r.N} members); ${r.lo} to ${r.hi}`)),
  ser: (set, list, bm, bmv, bw, bwv) => [`Geometric means over ${set}, relative MASE / relative WQL: ${list}`,
    `Lowest relative MASE: ${bm} ${bmv}; lowest relative WQL: ${bw} ${bwv}`],
  scale: (set, M, rows) => [`Log–log slope of relative ${M} on the number of parameters, ${set}:`]
    .concat(rows.map(r => `${r.f}: slope ${r.b}, factor ${r.fac} per tenfold size (change ${r.pct}%), ${r.n} sizes`)),
  cost: (front, f0, f1, ratio, times, B, nin, best, nfc) => [`Models on the front: ${front}`,
    `Fastest: ${f0}, slowest: ${f1}, a range of ${ratio} times; ${nfc} forecasts per model on the laptop processor, 4 threads`,
    `Processor time per forecast: ${times}`, `Budget ${B} per forecast: ${nin} models; lowest relative WQL ${best}`],
  ft: (s, rows) => rows.map(r => `${r.n}: MASE ${r.mase} (zero-shot ${r.zs}); ${s} ${r.s} (zero-shot ${r.zss}), Diebold–Mariano test against zero-shot: MASE ${r.dmM}, ${s} ${r.dm}; against Moirai 2.0 (MASE) ${r.dmm}; ${r.min} minutes of training, ${r.par} trainable parameters`),
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
