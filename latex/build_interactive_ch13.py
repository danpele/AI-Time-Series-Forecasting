"""Build the interactive page of Chapter 13 (evaluating AI forecasters): interactive/ch13.html.

One block per data chart of the lecture body, in slide order: the slide on the left, the same chart computed in the
browser on the right. Logic in interactive/ch13.js, data in interactive/ch13_data.js (Quantlets/Ch_13/export_interactive.py),
readout texts in interactive/ch13_text.js (written here), slide images in interactive/slides/.

    python3 Quantlets/Ch_13/export_interactive.py && python3 latex/build_interactive_ch13.py && python3 latex/build_web_lecture.py 13

Charts without a block: the photographs and portraits (Monash, Salesforce, Amazon, Efron, Google). The page reads the
leaderboard results of fev-bench, GIFT-Eval and BOOM saved on 11 December 2026, the re-computed Chronos-Bolt row and the
saved forecasts of the fifteen forecasters of Chapters 10-12; it computes skill scores, ranks, aggregation rules, Kendall
tau, task and series bootstraps, sign-flip tests, Diebold-Mariano tests, Holm adjustments, coverage and latency summaries.
The MCS p-values (moving-block bootstrap) and the run-to-run variation of LLMTime are computed by the export script.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interactive_common import slider, select, play, charts  # noqa: E402

N = 13
TEX = 'EN/Courses/chapter13_evaluating_ai_forecasters'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_13'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
_s = open(os.path.join(ROOT, 'interactive', 'ch13_data.js'), encoding='utf-8').read()
DATA = json.loads(_s[_s.index('=') + 1:].strip().rstrip(';'))
LBN = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_13', 'leaderboards_numbers.json')))
CMP = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_13', 'ch13_numbers.json')))['cmp']
REP = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_13', 'reproduce_numbers.json')))
FIRST_SECTION = "Today's question"

CANDIDATES = ['lb_claims', 'lb_agg', 'lb_agree', 'lb_bump', 'lb_boot', 'lb_gap', 'rep', 'lb_leak',
              'cmp_board', 'cmp_dm', 'cmp_mcs', 'cmp_calib', 'cmp_latency', 'cmp_runs']


def _deck_blocks():
    """BLOCKS and SECTIONS from the deck: each chart at its position in the .tex, under the title of its section."""
    s = open(os.path.join(ROOT, TEX + '.tex'), encoding='utf-8').read()
    end = s.find(r'\section{References}')
    body = s[:end] if end > 0 else s
    secs = [(m.start(), m.group(1)) for m in re.finditer(r'\\section\{([^{}]*)\}', body)]
    found = []
    for a in CANDIDATES:
        m = re.search(r'includegraphics[^{]*\{aits_ch13_' + re.escape(a) + r'(\.\w+)?\}', body)
        if m is None:
            print(f'ch13: block {a} left out (chart aits_ch13_{a} not in the deck)')
            continue
        before = [t for p, t in secs if p < m.start()]
        found.append((m.start(), a, before[-1] if before else FIRST_SECTION))
    found.sort()
    key = lambda t: re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')[:40]      # noqa: E731
    return [(a, 'aits_ch13_' + a, key(t)) for _, a, t in found], {key(t): t.replace('--', '–') for _, _, t in found}


BLOCKS, SECTIONS = _deck_blocks()

PFX = {'lb_claims': 'cl', 'lb_agg': 'ag', 'lb_agree': 'ar', 'lb_bump': 'bp', 'lb_boot': 'bt', 'lb_gap': 'gp', 'rep': 'rp',
       'lb_leak': 'lk', 'cmp_board': 'cb', 'cmp_dm': 'cd', 'cmp_mcs': 'cm', 'cmp_calib': 'cc', 'cmp_latency': 'lt', 'cmp_runs': 'rn'}

L = dict(h1='Chapter 13 · Evaluating AI forecasters: benchmarks, leakage, contamination and statistical comparison',
         note='The slide of the lecture is on the left, the same figure on the right, drawn in the browser from the same data. '
              'The first half uses the public results of three benchmarks saved on 11 December 2026: fev-bench (100 tasks, 70 '
              'entries), GIFT-Eval (97 dataset and horizon configurations, 196 entries) and BOOM (observability series). fev-bench '
              'ranks by a skill score, one minus the geometric mean over tasks of the error relative to the seasonal naive '
              'forecast, for SQL (scaled quantile loss) and MASE (mean absolute scaled error); GIFT-Eval by the geometric mean of '
              'CRPS (continuous ranked probability score, computed as weighted quantile loss) and MASE relative to the seasonal '
              'naive forecast. The second half compares fifteen forecasters of Chapters 10–12 (four statistical benchmarks, ten '
              'foundation models, LLMTime with a large language model) on the seven series of Chapter 10, from their saved '
              'forecasts: Diebold–Mariano (DM) tests with the Harvey–Leybourne–Newbold (HLN) correction, Holm adjustment, model '
              'confidence sets (MCS), calibration of the nine quantile forecasts and latency. The ▶ button moves one parameter '
              'of the figure step by step: the model, the number of tasks, the tasks left out, the series, the level of the '
              'confidence set, the number of sampled paths.',
         src='Data: fev-bench results (Shchur et al. 2025, github.com/autogluon/fev), GIFT-Eval results (Aksu et al. 2024, '
             'Salesforce GIFT-Eval space on Hugging Face), BOOM leaderboard (Cohen et al. 2025, Datadog BOOM space on Hugging '
             'Face), all saved on 11 December 2026; Chronos-Bolt (base) re-run with the fev 0.8.0 evaluation code; the seven '
             'series of Chapter 10 (Romanian load and German-Luxembourg day-ahead price from ENTSO-E transparency data through '
             'Energy-Charts; ETTh1, Zhou et al. 2021; UCI electricity; Jena climate; M5 Walmart FOODS_3; US industrial '
             'production, FRED) with the forecasts saved by the code of Chapters 10, 11 and 12.')

CM = DATA['cmp']
SH = CM['short']
CLN = list(DATA['lb']['claims'])
SCORE = [('sql', 'Probabilistic: SQL on fev-bench, CRPS on GIFT-Eval'), ('mase', 'Point: MASE on both')]


def widgets():
    lk = sorted([k for k, v in DATA['fev']['share'].items() if v >= 0.05], key=lambda k: -DATA['fev']['share'][k])
    W = {
     'lb_claims': (select('cl-m', 'Score', SCORE, 'sql') + select('cl-k', 'Model in the readout (larger marker)', [(n, n) for n in CLN], CLN[0])
                   + play('cl'), charts('cl-c')),
     'lb_agg': (slider('ag-x', 'Tasks with the largest ratio left out', 0, 10, 1, 0) + play('ag'), charts('ag-c')),
     'lb_agree': (select('ar-m', 'Score', SCORE, 'sql') + slider('ar-n', 'Models included, best on fev-bench first', 10, 46, 1, 46)
                  + play('ar'), charts('ar-c')),
     'lb_bump': (select('bp-m', 'Score', [('sql', 'Probabilistic (SQL, CRPS)'), ('mase', 'Point (MASE)')], 'sql')
                 + select('bp-k', 'Model highlighted', [('all', 'All fourteen')] + [(n, n) for n in DATA['lb']['bump']], 'all') + play('bp'),
                 charts('bp-c')),
     'lb_boot': (slider('bt-n', 'Tasks drawn in each resample', 10, 100, 10, 100) + play('bt'), charts('bt-c')),
     'lb_gap': (slider('gp-n', 'Tasks used', 20, 100, 10, 100) + play('gp'), charts('gp-c')),
     'rep': (select('rp-m', 'Score', [('sql', 'SQL of Chronos-Bolt'), ('mase', 'MASE of Chronos-Bolt'), ('sn', 'MASE of the seasonal naive'),
                                      ('secs', 'Seconds of inference')], 'sql')
             + select('rp-t', 'Task in the readout', [(t, DATA['rep']['short'][t]) for t in DATA['rep']['tasks']], DATA['rep']['tasks'][0])
             + play('rp'), charts('rp-c')),
     'lb_leak': (select('lk-m', 'Score', [('sql', 'SQL'), ('mase', 'MASE')], 'sql')
                 + select('lk-r', 'Tasks removed', [('seen', 'The tasks seen in training'), ('random', 'The same number of random tasks')], 'seen')
                 + select('lk-k', 'Entry in the readout', [(k, DATA['fev']['names'][k]) for k in lk], lk[0]) + play('lk'), charts('lk-c')),
     'cmp_board': (select('cb-m', 'Score', [('sql', 'SQL'), ('mase', 'MASE')], 'sql')
                   + select('cb-x', 'Series left out', [('none', 'None (all seven)')] + [(s, SH[s]) for s in CM['series']], 'none')
                   + play('cb'), charts('cb-c')),
     'cmp_dm': (select('cd-m', 'Loss', [('sql', 'SQL per origin'), ('mase', 'MASE per origin')], 'sql')
                + select('cd-s', 'Series in the readout', [(s, SH[s]) for s in CM['series']], CM['series'][0]) + play('cd'), charts('cd-c')),
     'cmp_mcs': (select('cm-m', 'Loss', [('sql', 'SQL per origin'), ('mase', 'MASE per origin')], 'sql')
                 + slider('cm-a', 'Level α', 0.01, 0.5, 0.01, 0.10) + play('cm'), charts('cm-c')),
     'cmp_calib': (select('cc-s', 'Series', [('all', 'Pooled over the seven series')] + [(s, SH[s]) for s in CM['series']], 'all')
                   + select('cc-g', 'Models shown', [('slide', 'As on the slide'), ('stat', 'Statistical benchmarks'),
                                                     ('fm25', 'Foundation models, 2024–2025'), ('fm26', 'Foundation models, 2026'),
                                                     ('llm', 'LLMTime, Chronos-2, seasonal naive')], 'slide') + play('cc'), charts('cc-c')),
     'cmp_latency': (select('lt-s', 'Series', [('med', 'Median over the seven series')] + [(s, SH[s]) for s in CM['series']], 'med')
                     + play('lt'), charts('lt-c')),
     'cmp_runs': (select('rn-k', 'Paths per run', [(k, k) for k in sorted(CM['runs'], key=int)], '10') + play('rn'), charts('rn-c')),
    }
    return {a: W[a] for a, _, _ in BLOCKS}


f = lambda x, d=0: f'{x:,.{d}f}'.replace('-', '−')                      # noqa: E731


def _qa():
    Q = {}
    C = LBN['claims']
    m = C['models']
    Q['lb_claims'] = ('Four makers announced first place in 2026. How many of the four models are first on both leaderboards?',
                      f"One. Chronos-3 large is first on fev-bench among all {C['n_fev']} entries and first among the {C['n_gift_pre']} "
                      f"pretrained GIFT-Eval entries, but {m['Chronos-3 large']['gift_all']}th among all {C['n_gift']} GIFT-Eval entries, "
                      f"behind entries led by the agentic system {C['gift_top_all']}. TimesFM-3 is {m['TimesFM-3']['fev_all']}th on fev-bench and "
                      f"{m['TimesFM-3']['gift_all']}th on GIFT-Eval, Timestral 209M {m['Timestral 209M']['fev_all']}th and "
                      f"{m['Timestral 209M']['gift_all']}th, t0-gamma {m['t0-gamma']['fev_all']}th and {m['t0-gamma']['gift_all']}th.")
    A = LBN['agg']
    tau = A['kendall_tau']
    t5 = A['top12']
    Q['lb_agg'] = ('Does the aggregation rule change who is first?',
                   f"Not the leader: Chronos-3 large is first under all four rules on the {A['n_models']} entries with all "
                   f"{A['n_tasks']} tasks. Below the top three the order moves: among the twelve leading entries the largest change "
                   f"is {A['max_shift_top12']} places (TimeRSI-1.0: {t5['TimeRSI-1.0'][0]}th by skill score, {t5['TimeRSI-1.0'][2]}th by "
                   f"average rank). Kendall τ between the skill score and the arithmetic mean of ratios is "
                   f"{f(tau['Skill score (geometric mean) | Arithmetic mean of ratios'], 3)}, between the skill score and the average "
                   f"rank {f(tau['Skill score (geometric mean) | Average rank'], 3)}; average rank and win rate always agree (τ = 1), "
                   f"since the win rate is a linear function of the average rank. The arithmetic mean is pulled by single tasks: the "
                   f"largest ratio is {f(A['am_max_ratio'], 1)} on {A['am_max_ratio_task']}.")
    G = LBN['agree']
    Q['lb_agree'] = ('Two benchmarks agree with Kendall τ close to 0.87. Does that make the ranking of two neighbouring models reliable?',
                     f"No. τ = {f(G['kendall_tau'], 3)} over {G['n_models']} models ({'p'} ≈ 2 × 10⁻¹⁷) says that the two benchmarks "
                     f"separate strong models from weak ones. Neighbouring models can still swap: {G['max_shift_model']} moves by "
                     f"{G['max_rank_shift']} places ({G['ranks'][G['max_shift_model']][0]}th on fev-bench, "
                     f"{G['ranks'][G['max_shift_model']][1]}th on GIFT-Eval). Moving ▶ to fewer models, the best ones on fev-bench, "
                     'shows that the agreement is lower among the leaders.')
    B = LBN['bump']
    kt = B['kendall_tau']
    rk = B['ranks']
    Q['lb_bump'] = ('Is BOOM, published by the makers of Toto, a neutral judge of Toto?',
                    f"The data do not settle it, but they show the pattern to check: Toto 2.0 2.5B is first on GIFT-Eval and on BOOM and "
                    f"{rk['Toto 2.0 2.5B'][0]}th on fev-bench; Chronos-2 is first on fev-bench, {rk['Chronos-2'][1]}th on GIFT-Eval "
                    f"and {rk['Chronos-2'][2]}th on BOOM. Kendall τ: fev-bench and GIFT-Eval {f(kt['fev-bench vs GIFT-Eval'], 3)}, "
                    f"fev-bench and BOOM {f(kt['fev-bench vs BOOM'], 3)}, GIFT-Eval and BOOM {f(kt['GIFT-Eval vs BOOM'], 3)}. "
                    'Observability series are a domain on which Toto was trained; a domain benchmark rewards domain training.')
    Bt = LBN['boot']
    lead = next(iter(Bt['models']))
    Q['lb_boot'] = ('The leader is ahead by less than half a point of skill. Is its first place an accident of the 100 tasks?',
                    f"Not on these tasks: in {f(Bt['n_boot'])} resamples of the {Bt['n_tasks']} tasks Chronos-3 large is first with "
                    f"probability {f(Bt['models'][lead]['p_rank1'], 3)}, although its lead over the second entry is "
                    f"{f(100 * Bt['gap_1_2'], 2)} points of skill (skill score {f(Bt['models'][lead]['skill'], 4)}). The lead is small but "
                    'consistent across tasks. Ranks 4 to 10 are not separated: their 90% intervals overlap. With ▶, fewer tasks per '
                    'resample widen every interval.')
    Gp = LBN['gap']
    g0 = Gp['models']['Chronos-3 base']
    Q['lb_gap'] = ('Is the lead of Chronos-3 large over Chronos-3 base significant?',
                   f"Yes, on the 100 tasks: lead {f(100 * g0['gap'], 2)} points, 95% task-bootstrap interval "
                   f"[{f(100 * g0['ci95'][0], 2)}, {f(100 * g0['ci95'][1], 2)}], sign-flip p = {f(g0['p'], 4)}, Holm-adjusted "
                   f"{f(g0['p_holm'], 4)}; the leader has the lower error on {g0['wins_leader']} of {Gp['n_tasks']} tasks. All "
                   f"{Gp['n_cmp']} comparisons are significant after Holm. The test is conditional on these 100 tasks; "
                   'with fewer tasks (▶) the intervals widen and the comparison with Chronos-3 base is the first to lose significance.')
    R = REP
    Q['rep'] = ('Can one leaderboard row be reproduced on a laptop?',
                f"On {R['n_tasks']} tasks with {R['n_forecasts']} forecasts, yes: the skill score of SQL on the subset is "
                f"{f(100 * R['skill_sql_rep'], 1)}% re-computed against {f(100 * R['skill_sql_pub'], 1)}% published, MASE "
                f"{f(100 * R['skill_mase_rep'], 1)}% and {f(100 * R['skill_mase_pub'], 1)}%. The mean absolute relative difference of the "
                f"task SQL is {f(100 * R['mean_abs_rel_diff_sql'], 2)}%, the largest {f(100 * R['max_abs_rel_diff_sql'], 1)}% on the "
                'GEFCom 2014 load. The seasonal naive MASE is '
                'identical to the published one, so the windows and the scaling are the same.')
    Lk = LBN['leak']['fev']
    t = Lk['timesfm-2_5']
    Q['lb_leak'] = ('TimesFM-2.5 declares that 10% of the fev-bench tasks were in its training data. What happens to its rank when they are removed?',
                    f"It falls from {t['rank_all']} to {t['rank_clean']} among the {LBN['leak']['n_models_fev']} entries (skill "
                    f"{f(t['skill_all'], 4)} on all tasks, {f(t['skill_clean'], 4)} on its {t['n_clean_tasks']} unseen tasks). Moirai-2, "
                    f"which declares {round(100 * Lk['moirai-2_0']['share_tasks'])}% of the tasks, moves from {Lk['moirai-2_0']['rank_all']} to "
                    f"{Lk['moirai-2_0']['rank_clean']}: the share of seen tasks alone does not predict the effect. The control with the same "
                    f"number of random tasks removed shows how much of a move is noise. On GIFT-Eval {LBN['leak']['gift_flagged']} of "
                    f"{LBN['leak']['gift_models']} entries declare test-data leakage.")
    Bo = CMP['board']
    ag = Bo['agg']
    p1 = sorted(((v['p_rank1'], CMP['models'][k]) for k, v in ag.items() if v['p_rank1'] > 0), reverse=True)
    Q['cmp_board'] = ('Which of the fifteen forecasters is best on the seven series?',
                      f"None is separated. By the geometric mean of the relative SQL Timestral 209M ({f(ag['ts_209m']['sql'], 3)}) leads "
                      f"t0-gamma ({f(ag['t0gamma']['sql'], 3)}) and Toto 2.0 1B ({f(ag['toto_1b']['sql'], 3)}); the probability of first place "
                      f"in 2,000 series-bootstrap resamples is " + ', '.join(f'{n} {f(p, 3)}' for p, n in p1)
                      + f". The best model differs by series ({Bo['n_distinct_best']} different winners). AutoARIMA reaches "
                      f"{f(ag['arima']['sql'], 3)}, LLMTime {f(ag['llmtime']['sql'], 3)}. Leaving one series out with ▶ changes the leader.")
    Dm = CMP['dm']
    cl = Dm['claim']
    ro = Dm['series']['ro_load']
    Q['cmp_dm'] = ('Timestral 209M has the lowest relative SQL among the four 2026 models that claim first place. Is it significantly better than the other three?',
                   f"No. Over {cl['n_tests']} DM tests (three rivals on seven series) {cl['n_sig_raw']} have p < 0.05 before adjustment and "
                   f"{cl['n_sig_holm']} after Holm; Timestral 209M has the lower mean loss in {cl['n_lead_lower_mean']} of {cl['n_tests']}. "
                   f"Per series the best model is rarely separated from the next: on the Romanian load {ro['best']} against {ro['second']} "
                   f"gives t = {f(ro['second_t'], 2)}, p = {f(ro['second_p'], 3)}, and {ro['n_not_sig']} of {Dm['n_cmp_per_series']} rivals "
                   'are not separated from it after Holm. Not significant means not separated from noise by this test, not equal.')
    Mc = CMP['mcs']
    Q['cmp_mcs'] = ('How many models stay in the 90% model confidence set, and which are in every set?',
                    f"On average {f(Mc['mean_size'], 1)} of 15 per series, from {min(v['size'] for v in Mc['series'].values())} on the "
                    f"Romanian load to {max(v['size'] for v in Mc['series'].values())} on ETTh1. In all seven sets: "
                    + ', '.join(Mc['in_all']) + '. The set contains the best model with probability 90%; a large set means the data do '
                    'not separate the models. A smaller α keeps more models in the set.')
    Ca = CMP['calib']
    Q['cmp_calib'] = ('Which forecaster has the best calibrated quantiles, and is LLMTime well calibrated?',
                      f"Toto 2.0 1B has the lowest mean absolute calibration error, {f(Ca['mace']['Toto 2.0 1B'], 3)} (mean over the nine "
                      f"levels of |share below the quantile − τ|), TimesFM 2.5 {f(Ca['mace']['TimesFM 2.5'], 3)}; AutoTheta has the highest, "
                      f"{f(Ca['mace']['AutoTheta'], 3)}. LLMTime has {f(Ca['mace']['LLMTime (Qwen3-8B)'], 3)}: its 10%–90% interval covers "
                      f"{f(100 * Ca['cov80']['LLMTime (Qwen3-8B)'], 1)}% of the outcomes against the nominal 80% (Chronos-2 "
                      f"{f(100 * Ca['cov80']['Chronos-2'], 1)}%), so its sampled paths are too narrow.")
    lat = CMP['latency']
    Q['cmp_latency'] = ('What does the accuracy of LLMTime cost in time?',
                        f"LLMTime needs {f(lat['LLMTime (Qwen3-8B)'], 2)} seconds per forecast (median over the seven series), Chronos-2 "
                        f"{f(1000 * lat['Chronos-2'], 1)} ms: about {f(CMP['latency_ratio_llm_c2'])} times longer, for a relative SQL of "
                        f"{f(ag['llmtime']['sql'], 3)} against {f(ag['chronos2']['sql'], 3)}. Timestral 209M, the most accurate on the board, "
                        f"needs {f(1000 * lat['Timestral 209M'], 1)} ms; the seasonal naive {f(1000 * lat['Seasonal naive'], 1)} ms.")
    Ru = CMP['runs']
    Q['cmp_runs'] = ('Two runs of LLMTime with the same prompt give different MASE. Can that change a conclusion?',
                     f"Rarely on these series. With runs of 10 paths the 5%–95% range of the MASE over {Ru['n_splits']} random splits reaches "
                     f"{f(100 * Ru['max_rel_spread'], 1)}% of the 20-path MASE ({Ru['max_rel_spread_series']}); the two runs fall on different "
                     f"sides of Chronos-2 on {Ru['n_flip_series']} of 7 series (INDPRO, in {f(100 * Ru['series']['indpro']['flip_share'], 1)}% "
                     'of the splits). With fewer paths per run (▶) the range widens; a sampled forecaster is evaluated over several runs.')
    return {a: Q.get(a, ('', '')) for a, _, _ in BLOCKS}


QA = _qa()

TEXT_JS = r"""window.CH13_TEXT = {
  claims: (n, M, r, N, fl, gl, top) => [`${n}, ranks by ${M[0]} on fev-bench and ${M[1]} on GIFT-Eval: fev-bench ${r.fev_all} of ${N.fev} entries and ${r.fev_zs} of ${N.zs} pretrained zero-shot entries; GIFT-Eval ${r.gift_all} of ${N.gift} entries, ${r.gift_pre} of ${N.pre} pretrained entries` + (r.gift_clean === null ? ' (declares leakage)' : `, ${r.gift_clean} of ${N.clean} pretrained entries without declared leakage`),
    `Rank among all entries of fev-bench: ${fl}; of GIFT-Eval: ${gl}`,
    `First place: fev-bench ${top.fev} (all entries), ${top.zs} (pretrained zero-shot); GIFT-Eval ${top.gift} (all entries), ${top.pre} (pretrained)`],
  agg: (nt, m, taus, first, sh, shm, rem, et, er) => [`Kendall τ between the ranks of the ${m} entries under two rules, ${nt} tasks: ${taus}`,
    `First place: ${first}`, `Largest change of rank among the twelve leading entries (by skill score on all tasks): ${sh} places (${shm})`,
    rem ? `Tasks left out (largest ratio to the seasonal naive of any entry): ${rem}` : `Largest ratio to the seasonal naive of any entry: ${er} on ${et}`],
  agree: (n, M, tau, p, tf, tg, mx, mm) => [`Kendall τ between the ranks on fev-bench (${M[0]} skill score) and on GIFT-Eval (relative ${M[1]}), ${n} models: ${tau} (${p})`,
    `First place: fev-bench ${tf}, GIFT-Eval ${tg}`, `Largest difference of rank: ${mx} places (${mm})`],
  bump: (n, kind, t, top, sel) => [`Kendall τ of the ${kind} ranks of the ${n} models: fev-bench and GIFT-Eval ${t[0]}, fev-bench and BOOM ${t[1]}, GIFT-Eval and BOOM ${t[2]}`,
    `First place: fev-bench ${top[0]}, GIFT-Eval ${top[1]}, BOOM ${top[2]}`].concat(sel ? [`${sel[0]}: rank ${sel[1]} on fev-bench, ${sel[2]} on GIFT-Eval, ${sel[3]} on BOOM`] : []),
  boot: (nt, B, l, sl, s, ss, g12, g110, p1, ints) => [`Skill score (SQL) on the 100 tasks: ${l} ${sl}, ${s} ${ss}; lead over the second ${g12} points, over the tenth ${g110} points`,
    `Probability of rank 1 in ${B.toLocaleString('en')} resamples of ${nt} tasks drawn in the browser: ${p1}`, `90% interval of the rank: ${ints}`],
  gap: (n, l, k, g, lo, hi, p, ph, w, ns, nc, nsl, lf) => [`${l} against ${k}, ${n} tasks: lead ${g} points of SQL skill, 95% task-bootstrap interval [${lo}, ${hi}]; sign-flip test ${p}, Holm-adjusted ${ph}; lower error on ${w} of ${n} tasks`,
    `Comparisons significant after Holm at 5%: ${ns} of ${nc}` + (nsl ? `; not significant: ${nsl}` : '')].concat(lf ? [] : [`On this subset ${l} is not the entry with the highest skill score`]),
  rep: (t, lab, pub, rep, d, nfc, mad, mx, tmx, sr, sp, mr, mp, nall, nt, secr, secp) => [`${t}, ${lab}: published ${pub}, re-computed ${rep} (difference ${d}%), ${nfc} forecasts`,
    `SQL over the ${nt} tasks: mean absolute relative difference ${mad}%, largest ${mx}% (${tmx})`,
    `Skill score of the subset, ${nall} forecasts: SQL ${sr}% re-computed, ${sp}% published; MASE ${mr}% and ${mp}%`,
    `Seconds of inference over the ${nt} tasks: ${secr} re-computed on the processor, ${secp} published`],
  leak: (n, sh, M, ra, rc, nk, mode, rr, list, ng, ngt) => [`${n} declares ${sh}% of the tasks as seen in training; rank by ${M} skill score on all 100 tasks: ${ra}`,
    mode === 'seen' ? `Rank on its ${nk} unseen tasks, all entries ranked again: ${rc}` : `Rank with ${100 - nk} random tasks removed, mean over 200 draws: ${rc} (5%–95%: ${rr})`,
    `All entries flagging 5% of the tasks or more (rank on all tasks → ${mode === 'seen' ? 'rank without the seen tasks' : 'mean rank with random tasks removed'}): ${list}`,
    `GIFT-Eval: ${ng} of ${ngt} entries declare test-data leakage`],
  board: (M, ns, out, top, llm, ar, p1, nd, best) => [`${M} relative to the seasonal naive, geometric mean over ${ns} series${out ? ` (${out} left out)` : ''}, lowest first: ${top}; AutoARIMA ${ar}, LLMTime ${llm}`,
    `Probability of first place in 2,000 series-bootstrap resamples drawn in the browser: ${p1}`, `Lowest relative ${M} by series (${nd} different models): ${best}`],
  dm: (s, T, M, b, sc, t, p, ph, nn, nc, nsl, C, lag) => [`${s}, ${T} origins, per-origin ${M}: best ${b}; second ${sc}, DM statistic ${t}, ${p}, Holm-adjusted ${ph} (${lag} lag)`,
    `Not separated from ${b} after Holm at 5%: ${nn} of ${nc}` + (nn ? ` (${nsl})` : ''),
    `The four 2026 claimants: ${C.lead} (lowest relative ${M}) against the other three on the seven series: ${C.n} tests, ${C.raw} with p < 0.05, ${C.holm} after Holm; lower mean loss in ${C.lower}`],
  mcs: (a, M, sizes, ms, all, none) => [`Model confidence set at α = ${a}, per-origin ${M}: size by series ${sizes}; mean size ${ms} of 15`,
    `In every set: ${all}`, `In no set: ${none}`],
  calib: (w, n, lo, vlo, hi, vhi, cov) => [`Mean absolute calibration error (mean over the nine levels of |share below the quantile − τ|), ${w}, ${n.toLocaleString('en')} outcomes: lowest ${lo} ${vlo}, highest ${hi} ${vhi}`,
    `Share of outcomes inside the 10%–90% interval (nominal 80%): ${cov}`],
  latency: (w, sl, al, sc, ac, r, b, ab, sb, nr, an, sn) => [`Seconds per forecast, ${w}: LLMTime ${sl} (relative SQL ${al}), Chronos-2 ${sc} (${ac}); LLMTime takes ${r} times longer`,
    `Lowest relative SQL: ${b} ${ab}, ${sb} per forecast`, `Fastest model within 5% of the lowest relative SQL: ${nr} ${an}, ${sn} per forecast`],
  runs: (k, ns, mx, ms, list, fl) => [`LLMTime, two runs of ${k} sampled path${k === '1' ? '' : 's'}, ${ns} random splits of the 20 saved paths: 5%–95% range of the MASE as a share of the 20-path MASE, ${list}`,
    `Largest range: ${mx}% (${ms})`, fl ? `Share of splits in which the two runs fall on different sides of Chronos-2: ${fl}` : 'The two runs never fall on different sides of Chronos-2'],
};
"""

if __name__ == '__main__':
    import interactive_common
    interactive_common.build(sys.modules[__name__])
