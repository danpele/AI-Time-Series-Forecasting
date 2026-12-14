r"""
build_chapter13.py -- Chapter 13 of AITS (lecture): evaluating AI forecasters: benchmarks, leakage, contamination
and statistical comparison
=================================================================================================================
Every number @{key} comes from Quantlets/Ch_13 (leaderboards_numbers.json: leaderboards.py; ch13_numbers.json:
ch13_compare.py; reproduce_numbers.json: reproduce.py), from the saved results of Chapters 1 and 12, or from the
cited pages (vendor claims and published benchmark facts, stated on the slide with their source).
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter13_evaluating_ai_forecasters.tex
Run:
  python3 Quantlets/Ch_13/generate_all_charts.py
  python3 latex/build_chapter13.py && python3 latex/aits_build.py compile 13
"""

import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo, TOKEN, ROOT    # noqa: E402
import ch13_common as cc                                                 # noqa: E402
from ch13_common import bib, load, load_other                           # noqa: E402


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


D = Deck(13, 'lecture', refs=cc.refs())
TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# NUMBERS
# =============================================================================
LB = load('leaderboards_numbers.json')
CM = load('ch13_numbers.json').get('cmp', {})
RP = load('reproduce_numbers.json')
C1 = load_other(1, 'ch1_numbers.json').get('leak_xl', {})
C12 = load_other(12, 'ch12_numbers.json')
V = Values()
P = V.put


def pv(k, p):
    if p < 0.0005:
        V.raw(k, '$<$0.001')
    else:
        P(k, p, 3)


SER = ['ro_load', 'de_price', 'ett_ot', 'uci_elec', 'jena_temp', 'm5_foods', 'indpro']
SHORT = {'ro_load': 'Romanian load', 'de_price': 'German price', 'ett_ot': 'ETTh1 OT', 'uci_elec': 'UCI electricity',
         'jena_temp': 'Jena temperature', 'm5_foods': 'M5 FOODS\\_3', 'indpro': 'INDPRO'}

if LB:
    d = LB['data']
    for k in ('fev_models', 'fev_tasks', 'gift_models', 'gift_configs', 'boom_models'):
        V.int(f'd.{k}', d[k])
    a = LB['agree']
    V.int('ag.n', a['n_models'])
    P('ag.tau', a['kendall_tau'], 3)
    V.raw('ag.p', f"$<$0.001" if a['p_value'] < 0.001 else f"{a['p_value']:.3f}")
    V.int('ag.shift', a['max_rank_shift'])
    V.raw('ag.shiftm', a['max_shift_model'])
    r = a['ranks']
    V.raw('ag.c2', f"{r['Chronos-2'][0]} and {r['Chronos-2'][1]}")
    V.raw('ag.tfm3', f"{r['TimesFM-3'][0]} and {r['TimesFM-3'][1]}")
    b = LB['bump']
    V.int('bp.n', b['n_models'])
    for k, v in b['kendall_tau'].items():
        P('bp.' + {'fev-bench vs GIFT-Eval': 'fg', 'fev-bench vs BOOM': 'fb', 'GIFT-Eval vs BOOM': 'gb'}[k], v, 3)
    for k, v in b['top1'].items():
        V.raw('bp.top.' + {'fev-bench': 'f', 'GIFT-Eval': 'g', 'BOOM': 'b'}[k], v)
    toto = [m for m in b['ranks'] if m.startswith('Toto')]
    for j, c in enumerate(('f', 'g', 'b')):
        P(f'bp.toto.{c}', np.mean([b['ranks'][m][j] for m in toto]), 1)
        V.int(f'bp.c2.{c}', b['ranks']['Chronos-2'][j])
        V.int(f'bp.t25.{c}', b['ranks']['Toto 2.0 2.5B'][j])
    V.int('bp.ntoto', len(toto))
    bo = LB['boot']
    V.int('bt.n', bo['n_boot'])
    ms = list(bo['models'])
    P('bt.s1', 100 * bo['models'][ms[0]]['skill'], 1)
    P('bt.s2', 100 * bo['models'][ms[1]]['skill'], 1)
    P('bt.s10', 100 * bo['models'][ms[-1]]['skill'], 1)
    P('bt.p1', bo['models'][ms[0]]['p_rank1'], 3)
    P('bt.gap12', 100 * bo['gap_1_2'], 2)
    P('bt.gap110', 100 * bo['gap_1_10'], 2)
    wide = max(bo['models'].items(), key=lambda kv: kv[1]['rank_90'][1] - kv[1]['rank_90'][0])
    V.raw('bt.widem', {'chakrats_api': 'ChakraTS API', 'ci-proto': 'ci-proto', 'tsfm-1-224m': 'TSFM-1-224M',
                        'TimeRSI': 'TimeRSI-1.0', 'dwabi': 'D-wabi', 'timersi-1_5': 'TimeRSI-1.5'}.get(wide[0], wide[0]))
    V.raw('bt.widei', f"[{wide[1]['rank_90'][0]}, {wide[1]['rank_90'][1]}]")
    lk = LB['leak']
    V.int('lk.nfev', lk['n_models_fev'])
    V.int('lk.nflag', len(lk['fev']))
    for k, n in (('moirai-2_0', 'moirai'), ('timesfm-2_5', 'tfm'), ('toto-1_0', 'toto'), ('flowstate', 'flow')):
        e = lk['fev'][k]
        P(f'lk.{n}.share', 100 * e['share_tasks'], 0)
        V.int(f'lk.{n}.ra', e['rank_all'])
        V.int(f'lk.{n}.rc', e['rank_clean'])
        P(f'lk.{n}.sa', 100 * e['skill_all'], 1)
        P(f'lk.{n}.sc', 100 * e['skill_clean'], 1)
        V.int(f'lk.{n}.nc', e['n_clean_tasks'])
    V.int('lk.gflag', lk['gift_flagged'])
    V.int('lk.gmod', lk['gift_models'])
    ty = LB['types']
    V.int('ty.agentic', ty['top20_by_type'].get('agentic', 0))
    V.int('ty.pre', ty['top20_by_type'].get('pretrained', 0) + ty['top20_by_type'].get('zero-shot', 0))
    V.int('ty.bestrank', ty['best_pretrained_rank'])
    V.raw('ty.top1', ty['top1'])
    ag = LB['agg']
    V.int('agg.n', ag['n_models'])
    for k, v in ag['kendall_tau'].items():
        a_, b_ = k.split(' | ')
        sh = {'Skill score (geometric mean)': 'gm', 'Arithmetic mean of ratios': 'am', 'Average rank': 'ar', 'Win rate': 'wr'}
        P(f'agg.tau.{sh[a_]}.{sh[b_]}', v, 3)
    V.int('agg.shift', ag['max_shift_top12'])
    P('agg.maxr', ag['am_max_ratio'], 1)
    P('agg.logmaxr', np.log(ag['am_max_ratio']), 2)
    V.raw('agg.maxtask', ag['am_max_ratio_task'].replace('_', '\\_'))
    t12 = ag['top12']
    V.raw('agg.chakra', ', '.join(str(x) for x in t12['ChakraTS API']))
    V.raw('agg.ci', ', '.join(str(x) for x in t12['ci-proto']))
    V.raw('agg.rsi', ', '.join(str(x) for x in t12['TimeRSI-1.0']))
    gp = LB['gap']
    V.raw('gp.lead', gp['leader'])
    V.int('gp.nsig', gp['n_sig_holm'])
    V.int('gp.ncmp', gp['n_cmp'])
    g2 = gp['models']['Chronos-3 base']
    P('gp.c3b.gap', 100 * g2['gap'], 2)
    P('gp.c3b.lo', 100 * g2['ci95'][0], 2)
    P('gp.c3b.hi', 100 * g2['ci95'][1], 2)
    pv('gp.c3b.p', g2['p_holm'])
    V.int('gp.c3b.w', g2['wins_leader'])
    cl = LB['claims']
    for k, n in (('TimesFM-3', 'tfm'), ('Timestral 209M', 'ts'), ('t0-gamma', 't0'), ('Chronos-3 large', 'c3')):
        e = cl['models'][k]
        for f in ('fev_all', 'fev_zs', 'gift_all', 'gift_pre', 'gift_clean'):
            V.int(f'cl.{n}.{f}', e[f])
        P(f'cl.{n}.skill', 100 * e['fev_skill'], 1)
        P(f'cl.{n}.crps', e['gift_crps'], 3)
    for f in ('n_fev', 'n_fev_zs', 'n_gift', 'n_gift_pre', 'n_gift_clean'):
        V.int(f'cl.{f}', cl[f])
    V.raw('cl.gtop', cl['gift_top_all'])

if RP:
    V.int('rp.n', RP['n_tasks'])
    V.int('rp.nfc', RP['n_forecasts'])
    P('rp.srep', 100 * RP['skill_sql_rep'], 1)
    P('rp.spub', 100 * RP['skill_sql_pub'], 1)
    P('rp.mrep', 100 * RP['skill_mase_rep'], 1)
    P('rp.mpub', 100 * RP['skill_mase_pub'], 1)
    P('rp.maxd', 100 * RP['max_abs_rel_diff_sql'], 1)
    P('rp.meand', 100 * RP['mean_abs_rel_diff_sql'], 2)
    P('rp.secrep', RP['secs_rep'], 1)
    P('rp.secpub', RP['secs_pub'], 1)
    t = RP['tasks']['proenfo_gfc14']
    P('rp.gfc.rep', t['sql_rep'], 3)
    P('rp.gfc.pub', t['sql_pub'], 3)
    t = RP['tasks']['epf_be']
    P('rp.be.rep', t['sql_rep'], 4)
    P('rp.be.pub', t['sql_pub'], 4)

NM = {}
if CM:
    NM = CM['models']
    inv = {v: k for k, v in NM.items()}
    bd = CM['board']
    for k, e in bd['agg'].items():
        P(f'bd.{k}.sql', e['sql'], 3)
        P(f'bd.{k}.mase', e['mase'], 3)
        P(f'bd.{k}.p1', e['p_rank1'], 3)
        V.int(f'bd.{k}.rank', e['rank'])
        V.raw(f'bd.{k}.int', f"[{e['int90'][0]:.3f}, {e['int90'][1]:.3f}]")
    V.raw('bd.lead', bd['leader'])
    V.raw('bd.second', bd['second'])
    V.int('bd.ndist', bd['n_distinct_best'])
    for i, grp in enumerate((SER[:3], SER[3:5], SER[5:])):
        V.raw(f'bd.bests{i + 1}', ', '.join(f'{SHORT[s]}: {bd["best_by_series"][s]}' for s in grp))
    dm = CM['dm']
    V.int('dm.ncmp', dm['n_cmp_per_series'])
    for s in SER:
        e = dm['series'][s]
        V.raw(f'dm.{s}.best', e['best'])
        V.raw(f'dm.{s}.second', e['second'])
        P(f'dm.{s}.t', e['second_t'], 2)
        pv(f'dm.{s}.p', e['second_p'])
        V.int(f'dm.{s}.nns', e['n_not_sig'])
    dc = dm['claim']
    V.raw('dmc.lead', dc['lead'])
    from scipy import stats as _st
    P('dmc.signp', _st.binomtest(dc['n_lead_lower_mean'], dc['n_tests'], 0.5).pvalue, 2)
    for f in ('n_tests', 'n_sig_raw', 'n_sig_holm', 'n_lead_lower_mean'):
        V.int(f'dmc.{f}', dc[f])
    mc = CM['mcs']
    P('mcs.mean', mc['mean_size'], 1)
    V.raw('mcs.all', ', '.join(mc['in_all']))
    V.int('mcs.nall', len(mc['in_all']))
    for s in SER:
        V.int(f'mcs.{s}', mc['series'][s]['size'])
    for k in ('AutoETS', 'AutoARIMA', 'Seasonal naive', 'LLMTime (Qwen3-8B)', 'TiRex-2', 'Chronos-3 base', 'TimesFM-3'):
        V.int(f'mcs.n.{inv[k]}', mc['n_in'][k])
    ca = CM['calib']
    for k, v in ca['cov80'].items():
        P(f'cal.{inv[k]}.c80', 100 * v, 1)
        P(f'cal.{inv[k]}.mace', ca['mace'][k], 3)
    V.raw('cal.best', ca['best_mace'])
    V.raw('cal.worst', ca['worst_mace'])
    P('cal.c2.q1', ca['cov']['Chronos-2'][0], 3)
    P('cal.c2.q9', ca['cov']['Chronos-2'][8], 3)
    P('cal.lt.q1', ca['cov']['LLMTime (Qwen3-8B)'][0], 3)
    P('cal.lt.q9', ca['cov']['LLMTime (Qwen3-8B)'][8], 3)
    lt = CM['latency']
    for k, v in lt.items():
        P(f'lat.{inv[k]}', v, 3 if v < 1 else 1)
    P('lat.ratio', CM['latency_ratio_llm_c2'], 0)
    rn = CM['runs']
    V.int('runs.n', rn['n_splits'])
    P('runs.max', 100 * rn['max_rel_spread'], 1)
    V.raw('runs.maxs', rn['max_rel_spread_series'])
    for s in SER:
        e = rn['series'][s]
        P(f'runs.{s}.full', e['full'], 3)
        V.raw(f'runs.{s}.int', f"[{e['p05']:.3f}, {e['p95']:.3f}]")
        P(f'runs.{s}.c2', e['chronos2'], 3)
        P(f'runs.{s}.mad', e['mean_abs_diff'], 3)
    P('runs.indpro.flip', 100 * rn['series']['indpro']['flip_share'], 1)

if C1:
    P('xl.off', C1['mae']['off'], 2)
    P('xl.cons', C1['mae']['consecutive'], 2)
    P('xl.shc', C1['shift_mean']['consecutive'], 2)
    P('xl.shmax', C1['shift_max']['consecutive'], 1)
if C12:
    X = C12['ctx']['R']
    P('c12.c3u.h', X['C3U']['H']['mae'], 0)
    P('c12.c3t.h', X['C3T']['H']['mae'], 0)
    P('c12.f8.h', X['F8']['H']['mae'], 0)
    V.int('c12.nh', C12['ctx']['n']['H'])

# fev-bench worked example of the aggregation rules: two models, the task where their ratios differ most
FEV = os.path.join(ROOT, 'data', 'benchmarks', 'fev_bench')
if os.path.exists(FEV):
    def _sql(k):
        return pd.read_csv(os.path.join(FEV, k + '.csv')).set_index('task_name')['SQL']
    sn, A, B = _sql('seasonal_naive'), _sql('chronos-3-large'), _sql('chronos-bolt')
    rA, rB = (A / sn).clip(0.01, 100), (B / sn).clip(0.01, 100)
    t1 = 'epf_de'
    t2 = (np.log(rB) - np.log(rA)).abs().idxmax()
    for nm, r in (('a', rA), ('b', rB)):
        P(f'wx.{nm}1', r[t1], 3)
        P(f'wx.{nm}2', r[t2], 3)
        P(f'wx.{nm}.gm', np.sqrt(r[t1] * r[t2]), 3)
        P(f'wx.{nm}.am', (r[t1] + r[t2]) / 2, 3)
    V.raw('wx.t1', t1.replace('_', '\\_'))
    V.raw('wx.t2', t2.replace('_', '\\_'))
    P('wx.sum.gm', np.sqrt(rA[t1] * rA[t2]) / np.sqrt(rB[t1] * rB[t2]), 3)
    P('wx.sum.gm2', np.sqrt((rA[t1] / rB[t1]) * (rA[t2] / rB[t2])), 3)

# =============================================================================
# OPENING
# =============================================================================
F("Today's question", L(
    ('\\textbf{Question}: which forecaster is the best?',
     ['four makers of foundation models claimed first place in 2026',
      'on the same three public leaderboards, within three months']),
    ('Answer of this chapter',
     ['a rank is an estimate, with a design, a noise and a leakage risk',
      'claims are tested with rank agreement, bootstrap, DM and MCS']),
    ('Evidence',
     ['the raw results of fev-bench, GIFT-Eval and BOOM',
      'the forecasts of Chapters 10--12 on seven series'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.75cm, minimum height=0.86cm}]
\node[box] (a) {\textbf{1. Benchmark}\\design};
\node[box, right=of a, fill=IDAred!10, draw=IDAred] (b) {\textbf{2. Aggre-}\\gation};
\node[box, right=of b, fill=IDAred!10, draw=IDAred] (c) {\textbf{3. Rank}\\agreement};
\node[box, right=of c, fill=IDAred!10, draw=IDAred] (d) {\textbf{4. Leaderboard}\\uncertainty};
\node[box, right=of d, fill=IDAred!10, draw=IDAred] (e) {\textbf{5. Leakage}\\contamination};
\node[box, below=0.38cm of a] (f) {\textbf{6. Vendor}\\claims};
\node[box, right=of f, fill=IDAred!10, draw=IDAred] (g) {\textbf{7. DM, MCS}\\multiple tests};
\node[box, right=of g, fill=IDAred!10, draw=IDAred] (h) {\textbf{8. Calibration}\\cost, runs};
\node[box, right=of h] (i) {\textbf{9. Text and}\\critiques};
\node[box, right=of i] (j) {\textbf{10. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, f/g, g/h, h/i, i/j} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\draw[-{Latex}, thick, MainBlue] (e.south) |- ++(0,-0.19) -| (f.north);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('Two sources of evidence',
     ['public leaderboards: design, aggregation, agreement, leakage',
      'our own forecasts of Chapters 10--12: tests, calibration, cost']),
    ('Computations on real results (red)',
     ['every rank, interval and test statistic is computed from saved results'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Scores (Chapters 1 and 4)',
     ['mean absolute scaled error (MASE), scaled quantile loss (SQL)',
      'continuous ranked probability score (CRPS), pinball loss']),
    ('Tests (Chapter 1)',
     ['Diebold--Mariano (DM) test with the Harvey--Leybourne--Newbold (HLN) correction',
      'heteroskedasticity and autocorrelation consistent (HAC) variance']),
    ('Leakage (Chapter 1)',
     ['information not available at the forecast origin',
      'cross-learning in batched calls of a foundation model'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Foundation models (Chapters 10 and 11)',
     ['time series foundation models (TSFMs), zero-shot forecasting',
      'the seven series of Chapter 10 and their rolling origins']),
    ('Language models (Chapter 12)',
     ['LLMTime, text-steered forecasts of Chronos-3']),
    ('Statistics (TSA, Chapter 4)',
     ['bootstrap, block bootstrap, $p$-values'])), 'small')

F('Learning outcomes', L(
    ('Read the design of a benchmark',
     ['tasks, horizons, metrics, aggregation and leakage rules']),
    ('Measure how much rankings agree',
     ['Kendall $\\tau$ across benchmarks and across aggregation rules']),
    ('Quantify the uncertainty of a rank',
     ['task bootstrap, paired tests of the leader, Holm adjustment']),
    ('Audit leakage and contamination',
     ['declared overlap, library defaults, the knowledge of a language model']),
    ('Test a claim of first place on your own data',
     ['DM, model confidence set (MCS), calibration, cost'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.6cm}' + TB + 'p{4.4cm}' + TB + 'p{2.5cm}',
    '\\textbf{Results} & \\textbf{Source} & \\textbf{Use}',
    ['fev-bench: @{d.fev_models} entries, @{d.fev_tasks} tasks & \\refShchur, saved 11 December 2026 & Sections 2--6',
     'GIFT-Eval: @{d.gift_models} entries, @{d.gift_configs} configurations & \\refAksu, saved 11 December 2026 & Sections 3, 5, 6',
     'BOOM: @{d.boom_models} entries & \\refCohen, saved 11 December 2026 & Section 3',
     'Forecasts of 15 models, seven series & Chapters 10, 11 and 12 & Sections 7, 8',
     'Vendor announcements and model cards & Google, Mistral AI, The Forecasting Company, Amazon & Section 6'],
    size='scriptsize') + L(
    ('All three leaderboards are under Apache 2.0',
     ['one CSV per model and task: the scores behind every published rank'])), 'small')

chart('Claims of first place on two leaderboards', 'aits_ch13_lb_claims', 'AITS_ch13_leaderboards', [
    ('Ranks on 11 December 2026',
     ['the four 2026 models whose makers announced first place',
      'fev-bench by skill score, GIFT-Eval by relative CRPS'])],
    h='0.6\\textheight')

interp('the opening chart', [
    ('Chronos-3 large leads fev-bench',
     ['rank @{cl.c3.fev_all} of @{cl.n_fev}, rank @{cl.c3.gift_pre} among @{cl.n_gift_pre} pretrained GIFT-Eval entries']),
    ('The other three claimants rank lower today',
     ['TimesFM-3: @{cl.tfm.fev_zs} of @{cl.n_fev_zs} pretrained zero-shot entries on fev-bench',
      't0-gamma: @{cl.t0.fev_zs}, Timestral 209M: @{cl.ts.fev_zs}']),
    ('Questions behind this picture',
     ['were the claims false when they were made?',
      'are the gaps larger than the noise of the benchmark?',
      'do the ranks hold on data the models never saw?'])])

# =============================================================================
# 1. BENCHMARK DESIGN
# =============================================================================
D.section('Design of forecasting benchmarks')

F('A benchmark as a sample of forecasting tasks', L(
    ('A task $r = 1, \\dots, R$',
     ['a data set, a horizon $H_r$, origins $o \\in \\mathcal{O}_r$, a seasonality $m_r$',
      'quantile levels $\\tau \\in \\mathcal{T}$ and covariates known at the origin']),
    ('Error of model $j$ on task $r$',
     [Eq(r'E_{rj} = \frac{1}{|\mathcal{O}_r|} \sum_{o \in \mathcal{O}_r} \ell\big(y_{o+1:o+H_r},\ \hat F_{j,o}\big)'),
      '$\\ell$: a scoring rule, $\\hat F_{j,o}$: the forecast issued at origin $o$']),
    ('A leaderboard reduces $E_{rj}$ to one number per model',
     ['the choice of tasks and of the reduction decides the ranking'])), 'small')

F('Scores used by the leaderboards', L(
    ('MASE (\\refHKoehler)',
     [Eq(r'\mathrm{MASE} = \frac{\frac{1}{H}\sum_{h=1}^{H} |y_{o+h} - \hat y_{o+h}|}{\frac{1}{o-m}\sum_{t=m+1}^{o} |y_t - y_{t-m}|}'),
      'denominator: in-sample error of the seasonal naive forecast with period $m$']),
    ('Scaled quantile loss (SQL) of fev-bench',
     [Eq(r'\mathrm{SQL} = \frac{1}{H|\mathcal{T}|} \sum_{h=1}^{H}\sum_{\tau \in \mathcal{T}} \frac{2\,\rho_\tau(y_{o+h} - \hat q_{\tau,o+h})}{\frac{1}{o-m}\sum_{t=m+1}^{o} |y_t - y_{t-m}|}'),
      '$\\rho_\\tau(u) = u(\\tau - \\mathbb{1}\\{u < 0\\})$: the pinball loss',
      'CRPS of GIFT-Eval: the same pinball sum, divided by $\\sum |y|$ instead'])), 'footnotesize')

pframe('The Monash archive', [
    ('\\refGodahewa',
     ['25 public data sets, ten error measures',
      'the first large shared archive for global models']),
    ('Design',
     ['fixed train and test splits per data set',
      'later reused in the pretraining corpora of foundation models']),
    ('Consequence for this chapter',
     ['an archive used for training cannot also test zero-shot claims'])],
    'monash', 'Monash University, Clayton campus')

pframe('GIFT-Eval', [
    ('\\refAksu, Salesforce',
     ['23 data sets, about 144,000 series, 7 domains, 10 frequencies',
      '@{d.gift_configs} configurations: short, medium and long horizons']),
    ('Test set: the last 10\\% of each series',
     ['rolling windows, MASE and CRPS relative to the seasonal naive']),
    ('A separate pretraining corpus',
     ['GiftEvalPretrain: 88 data sets declared free of overlap',
      'each entry declares test-data leakage (yes or no)'])],
    'salesforce', 'Salesforce Tower, San Francisco')

pframe('fev-bench', [
    ('\\refShchur, Amazon (AutoGluon team)',
     ['100 tasks from 96 data sets, 7 domains',
      '46 tasks with covariates, 35 multivariate']),
    ('Scores and aggregation',
     ['SQL as main metric, MASE for point forecasts',
      'win rate and skill score against the seasonal naive']),
    ('Declared overlap',
     ['each submission flags the tasks seen in training'])],
    'amazon', 'Amazon headquarters, Seattle')

F('BOOM and TIME', L(
    ('BOOM (\\refCohen, Datadog)',
     ['observability data: about 350 million observations, 2,807 series',
      'published together with Toto, the forecasting model of Datadog']),
    ('TIME (\\refQiao)',
     ['50 new data sets, 98 tasks, built for strict zero-shot evaluation',
      'scores by pattern: trend, seasonality and other features']),
    ('Two answers to contamination',
     ['BOOM: a domain absent from public pretraining corpora',
      'TIME: data sets collected after the corpora were assembled'])), 'small')

F('Living benchmarks', L(
    ('Impermanent (\\refGarza)',
     ['forecasts scored as the data arrive: daily updates',
      'activity series of the 400 most-starred GitHub repositories']),
    ('LiveHouse-TS (\\refWen)',
     ['prequential evaluation on real future data, 11 domains',
      'static rankings ``undergo a dramatic reshuffling under a live protocol\'\'']),
    ('Prequential principle (\\refDawid)',
     ['every forecast is issued before its outcome exists',
      'no pretraining corpus can contain the test data'])), 'small')

F('Benchmarks of conditions and of tasks', L(
    ('QuitoBench (\\refXueQ)',
     ['application traffic from 9 business domains of Alipay',
      '8 regimes: trend $\\times$ seasonality $\\times$ forecastability']),
    ('Results of QuitoBench',
     ['deep models lead with 96 values of context, TSFMs with 576 or more',
      'forecastability drives a 3.64-fold gap in mean absolute error']),
    ('ARFBench (\\refXieARF)',
     ['750 questions on 142 series from 63 software incidents',
      'question answering on anomalies, not forecasting',
      'best model: 62.7\\% accuracy'])), 'small')

F('Design choices of the benchmarks', table(
    TB + 'p{2.0cm}' + TB + 'p{2.3cm}' + TB + 'p{2.3cm}' + TB + 'p{2.4cm}' + TB + 'p{2.0cm}',
    '\\textbf{Benchmark} & \\textbf{Tasks} & \\textbf{Main score} & \\textbf{Aggregation} & \\textbf{Leakage}',
    ['Monash & 25 data sets & ten measures & per data set & none declared',
     'GIFT-Eval & 97 configurations & CRPS, MASE & geometric mean, rank & declared flag',
     'fev-bench & 100 tasks & SQL, MASE & skill score, win rate & declared per task',
     'BOOM & observability & CRPS, MASE & geometric mean, rank & new domain',
     'TIME & 98 tasks & CRPS, MASE & by pattern & new data',
     'LiveHouse-TS & 17 data sets & live scores & by period & future data'],
    size='scriptsize') + L(
    ('Each column is a choice that can move a rank',
     ['Sections 2--5 measure how much'])), 'small')

qa([('A model is first on BOOM and fifth on fev-bench',
     ['Which design choices could explain the difference?'])],
   [('Different tasks',
     ['observability series against a mix of seven domains']),
    ('Different aggregation and score',
     ['geometric mean of CRPS ratios against the skill score of SQL']),
    ('Different exposure',
     ['the maker of the model also built the benchmark'])])

recap('benchmark design', [
    ('A benchmark samples tasks, origins and scores', []),
    ('Each answers contamination differently', ['new domains, new data, live data']),
    ('Next: how scores become one number', [])])

# =============================================================================
# 2. AGGREGATION
# =============================================================================
D.section('Aggregation of scores across tasks')

chart('Ranks of the leading entries under four rules', 'aits_ch13_lb_agg', 'AITS_ch13_leaderboards', [
    ('One fev-bench matrix, four aggregation rules',
     ['@{agg.n} entries with results on all 100 tasks, SQL',
      'the twelve leading entries by skill score'])],
    h='0.6\\textheight')

F('Geometric mean of relative scores', L(
    ('Error relative to a baseline $\\beta$ on task $r$',
     [Eq(r'q_{rj} = \frac{E_{rj}}{E_{r\beta}}, \qquad \bar q_j^{\,\mathrm{G}} = \exp\Big(\frac{1}{R}\sum_{r=1}^{R} \log q_{rj}\Big)'),
      '$\\beta$: the seasonal naive forecast, $\\bar q^{\\,\\mathrm{G}}_j$: the geometric mean']),
    ('Why geometric (\\refFleming)',
     ['ratios of two models do not depend on the baseline:',
      Eq(r'\bar q_j^{\,\mathrm{G}} / \bar q_k^{\,\mathrm{G}} = \exp\Big(\frac{1}{R}\sum_r \log \frac{E_{rj}}{E_{rk}}\Big)'),
      'the arithmetic mean of ratios lacks this property'])), 'small')

F('Skill score and win rate of fev-bench', L(
    ('Skill score with clipping (\\refShchur)',
     [Eq(r'S_j = 1 - \exp\Big(\frac{1}{R}\sum_{r=1}^{R} \log \operatorname{clip}\big(q_{rj};\ 0.01,\ 100\big)\Big)'),
      'a failed task counts as the baseline, $q_{rj} = 1$',
      'clipping limits the weight of a single extreme task']),
    ('Win rate against the $M - 1$ other entries',
     [Eq(r'W_j = \frac{1}{R(M-1)}\sum_{r=1}^{R}\sum_{k \ne j}\Big[\mathbb{1}(E_{rj} < E_{rk}) + \tfrac{1}{2}\mathbb{1}(E_{rj} = E_{rk})\Big]'),
      'it uses only the order of the errors on each task']),
    ('Average rank', ['mean over tasks of the rank of $E_{rj}$ among the $M$ entries'])), 'footnotesize')

F('Worked example: two tasks, two models', table(
    'lrrrr', '\\textbf{Model} & \\textbf{@{wx.t1}} & \\textbf{@{wx.t2}} & \\textbf{Geometric} & \\textbf{Arithmetic}',
    ['Chronos-3 large & @{wx.a1} & @{wx.a2} & @{wx.a.gm} & @{wx.a.am}',
     'Chronos-Bolt & @{wx.b1} & @{wx.b2} & @{wx.b.gm} & @{wx.b.am}'],
    size='scriptsize') + L(
    ('SQL relative to the seasonal naive, fev-bench',
     ['second task: the one where the two ratios differ most']),
    ('Ratio of the two geometric means: @{wx.sum.gm}',
     ['equal to the geometric mean of the direct ratios, @{wx.sum.gm2}',
      'the baseline cancels', 'with the arithmetic mean it does not'])), 'small')

interp('the four rules', [
    ('The leader does not move',
     ['Chronos-3 large is first under all four rules']),
    ('Positions 4 to 12 move',
     ['largest change of a top-12 entry across rules: @{agg.shift} places',
      'ChakraTS API: ranks @{agg.chakra}',
      'TimeRSI-1.0: ranks @{agg.rsi}']),
    ('Why',
     ['the skill score weighs the size of a win, the win rate only its sign'])])

F('Agreement of the aggregation rules', table(
    'lrrr', '& \\textbf{Arithmetic mean} & \\textbf{Average rank} & \\textbf{Win rate}',
    ['Skill score (geometric mean) & @{agg.tau.gm.am} & @{agg.tau.gm.ar} & @{agg.tau.gm.wr}',
     'Arithmetic mean of ratios & & @{agg.tau.am.ar} & @{agg.tau.am.wr}',
     'Average rank & & & @{agg.tau.ar.wr}'],
    size='scriptsize') + L(
    ('Kendall $\\tau$ between the rankings of @{agg.n} entries',
     ['defined in Section 3']),
    ('Average rank and win rate give the same order',
     ['with one result per task, the win rate is a linear function of the average rank']),
    ('Largest clipped ratio in the matrix: @{agg.maxr}',
     ['on task @{agg.maxtask}: one task can dominate an arithmetic mean'])), 'small')

qa([('A paper averages MASE ratios arithmetically',
     ['What can a single task with a ratio of @{agg.maxr} do to the ranking?'])],
   [('It can decide the ranking alone',
     ['the arithmetic mean is dominated by the largest ratios',
      'the geometric mean adds its logarithm, @{agg.logmaxr}, to the sum']),
    ('Read the aggregation rule before the table', [])])

recap('aggregation', [
    ('Relative scores, geometric mean, clipping', []),
    ('Win rate and average rank: the order only', []),
    ('The leader is stable here, the middle is not', []),
    ('Next: do different benchmarks agree?', [])])

# =============================================================================
# 3. RANK AGREEMENT
# =============================================================================
D.section('Rank agreement across benchmarks')

chart('Ranks on fev-bench and on GIFT-Eval', 'aits_ch13_lb_agree', 'AITS_ch13_leaderboards', [
    ('@{ag.n} models present on both leaderboards',
     ['fev-bench: skill score of SQL, GIFT-Eval: geometric mean of relative CRPS'])],
    h='0.66\\textheight')

F('Kendall rank correlation', L(
    ('Pairs $(j, k)$ ranked by benchmarks $A$ and $B$',
     [Eq(r'\tau = \frac{n_c - n_d}{\binom{n}{2}}, \qquad n_c = \#\{(j,k): (a_j - a_k)(b_j - b_k) > 0\}'),
      '$a_j, b_j$: ranks of model $j$, $n_d$: the discordant pairs, $n$ models']),
    ('Test of $H_0$: independent rankings (\\refKendall)',
     [Eq(r'z = \frac{3\tau\sqrt{n(n-1)}}{\sqrt{2(2n+5)}} \ \xrightarrow{d}\ \mathcal{N}(0,1)'),
      'ties: the $\\tau_b$ correction of \\refKendallB']),
    ('Reading', ['$\\tau = 1$: same order, $\\tau = 0$: no association'])), 'footnotesize')

interp('the agreement of fev-bench and GIFT-Eval', [
    ('High agreement',
     ['$\\tau = $ @{ag.tau} over @{ag.n} models, $p$ @{ag.p}']),
    ('Large moves of single models',
     ['largest shift: @{ag.shiftm}, @{ag.shift} places (ranks @{ag.c2})',
      'TimesFM-3: ranks @{ag.tfm3}']),
    ('A high $\\tau$ is not a stable top',
     ['most pairs agree because baselines and leaders are far apart',
      'the order among close models carries little information'])])

chart('Ranks on three benchmarks', 'aits_ch13_lb_bump', 'AITS_ch13_leaderboards', [
    ('The @{bp.n} models present on all three',
     ['rank by the probabilistic score of each benchmark'])],
    h='0.68\\textheight')

interp('the three benchmarks', [
    ('Agreement between pairs',
     ['fev-bench and GIFT-Eval: $\\tau = $ @{bp.fg}',
      'fev-bench and BOOM: @{bp.fb}, GIFT-Eval and BOOM: @{bp.gb}']),
    ('Three leaders among the @{bp.n} common models',
     ['fev-bench: @{bp.top.f}, GIFT-Eval: @{bp.top.g}, BOOM: @{bp.top.b}']),
    ('Chronos-2 moves from rank @{bp.c2.f} to rank @{bp.c2.b}',
     ['first on fev-bench, @{bp.c2.b}th on BOOM'])])

F('Benchmarks published by model makers', L(
    ('Two of the three benchmarks have a maker',
     ['BOOM: Datadog, maker of Toto (\\refCohen)',
      'fev-bench: the AutoGluon team at Amazon, maker of Chronos (\\refShchur)']),
    ('Mean rank of the @{bp.ntoto} Toto models',
     ['fev-bench @{bp.toto.f}, GIFT-Eval @{bp.toto.g}, BOOM @{bp.toto.b}']),
    ('Chronos-2',
     ['rank @{bp.c2.f} on fev-bench, @{bp.c2.g} on GIFT-Eval, @{bp.c2.b} on BOOM']),
    ('What the numbers show',
     ['each family ranks best on the benchmark of its maker',
      'a domain effect and a home effect cannot be separated here'])), 'small')

qa([('Toto ranks better on BOOM than elsewhere',
     ['Is this evidence that BOOM is biased?'])],
   [('Not by itself',
     ['Toto was trained on observability data, the domain of BOOM',
      'a specialised model should win in its own domain']),
    ('What would separate the explanations',
     ['an observability benchmark built by a third party',
      'the same Toto models on data of another observability provider'])])

recap('rank agreement', [
    ('Kendall $\\tau$ counts concordant pairs', []),
    ('High $\\tau$, yet single models move far', []),
    ('Three benchmarks, three different leaders', []),
    ('Next: how certain is a single leaderboard?', [])])

# =============================================================================
# 4. UNCERTAINTY OF A LEADERBOARD
# =============================================================================
D.section('Uncertainty of a leaderboard')

pframe('Tasks as a sample', [
    ('The 100 tasks are one draw of possible tasks',
     ['another draw would give another ranking']),
    ('Bootstrap (\\refEfron)',
     ['resample the tasks with replacement',
      'recompute the score and the rank of every model']),
    ('fev-bench reports bootstrap intervals',
     ['for pairwise statistics, 1,000 resamples of tasks'])],
    'efron', 'Bradley Efron')

chart('Task bootstrap of the fev-bench ranking', 'aits_ch13_lb_boot', 'AITS_ch13_bootstrap', [
    ('Ten leading entries with results on all tasks',
     ['@{bt.n} resamples of the 100 tasks, skill score of SQL'])],
    h='0.58\\textheight')

F('The task bootstrap', L(
    ('Resample $b = 1, \\dots, B$',
     [Eq(r'r^{(b)}_1, \dots, r^{(b)}_R \overset{\text{iid}}{\sim} \mathrm{Uniform}\{1, \dots, R\}, \qquad S^{(b)}_j = 1 - \exp\Big(\frac{1}{R}\sum_{i=1}^{R} \log q_{r^{(b)}_i j}\Big)'),
      '$q_{rj}$: the clipped ratio of the previous section']),
    ('Two summaries per model',
     [Eq(r'\hat P(\text{rank } 1) = \frac{1}{B}\sum_{b=1}^{B} \mathbb{1}\big\{S^{(b)}_j = \max_k S^{(b)}_k\big\}'),
      'and the 5\\% and 95\\% quantiles of the bootstrap ranks']),
    ('Assumption', ['tasks are exchangeable draws: related tasks make intervals too narrow'])), 'footnotesize')

interp('the bootstrap', [
    ('The leader is clear',
     ['skill @{bt.s1} against @{bt.s2} for the second entry',
      'probability of rank 1 for Chronos-3 large: @{bt.p1}']),
    ('Behind the top three the order is uncertain',
     ['@{bt.widem}: 90\\% interval of the rank @{bt.widei}',
      'skill from position 1 to 10 falls by @{bt.gap110} points only']),
    ('A rank is an estimate', ['report it with an interval'])])

chart('Lead of the fev-bench leader over the next entries', 'aits_ch13_lb_gap', 'AITS_ch13_bootstrap', [
    ('@{gp.lead} against the next nine entries',
     ['difference of skill scores with 95\\% task-bootstrap intervals'])],
    h='0.56\\textheight')

F('A paired test of the leader', L(
    ('Log-ratio difference on task $r$',
     [Eq(r'd_r = \log q_{rk} - \log q_{r\ell}, \qquad H_0:\ d_r \overset{d}{=} -d_r'),
      '$\\ell$: the leader, $k$: a challenger', '$d_r > 0$: the leader wins the task']),
    ('Sign-flip test',
     [Eq(r'p = \frac{1}{B}\sum_{b=1}^{B} \mathbb{1}\Big\{\Big|\frac{1}{R}\sum_r s^{(b)}_r d_r\Big| \ge \Big|\bar d\Big|\Big\}, \quad s^{(b)}_r \in \{-1, 1\}'),
      'the signs are drawn at random: the distribution of $\\bar d$ under $H_0$']),
    ('Nine challengers: nine tests', ['adjusted with Holm (Section 7)'])), 'footnotesize')

interp('the paired tests', [
    ('Against Chronos-3 base, the closest entry',
     ['lead @{gp.c3b.gap} points, 95\\% interval [@{gp.c3b.lo}, @{gp.c3b.hi}]',
      'leader better on @{gp.c3b.w} of 100 tasks, Holm-adjusted $p$ = @{gp.c3b.p}']),
    ('All @{gp.ncmp} leads are significant after Holm',
     ['@{gp.nsig} of @{gp.ncmp} at 5\\%']),
    ('Significant on these 100 tasks',
     ['a statement about the task population of fev-bench',
      'not about your data, and not about later models'])])

F('Reproducing a leaderboard row', L(
    ('The published row is a claim too',
     ['the code, the model revision and the task definitions are public']),
    ('Chronos-Bolt (base) on @{rp.n} fev-bench tasks',
     ['five day-ahead markets of electricity price forecasting (EPF)',
      'monthly load of the Electric Reliability Council of Texas (ERCOT)',
      'weekly hospital admissions',
      'GEFCom 2014 hourly load (Global Energy Forecasting Competition)']),
    ('Same evaluation code as the published results',
     ['the task definitions of the benchmark, version 0.8.0',
      'one laptop processor instead of a graphics processor'])), 'small')

chart('Published and re-computed scores of one leaderboard row', 'aits_ch13_rep', 'AITS_ch13_reproduce', [
    ('Chronos-Bolt (base), zero-shot, SQL per task',
     ['@{rp.nfc} forecasts over the @{rp.n} tasks'])],
    h='0.56\\textheight')

interp('the reproduction', [
    ('Agreement task by task',
     ['mean absolute relative difference of SQL: @{rp.meand}\\%',
      'EPF Belgium: @{rp.be.rep} re-computed, @{rp.be.pub} published']),
    ('Largest difference: @{rp.maxd}\\%',
     ['GEFCom 2014: @{rp.gfc.rep} against @{rp.gfc.pub}']),
    ('Skill score on the subset',
     ['SQL: @{rp.srep} re-computed, @{rp.spub} published',
      'MASE: @{rp.mrep} re-computed, @{rp.mpub} published'])])

recap('leaderboard uncertainty', [
    ('Bootstrap the tasks, report rank intervals', []),
    ('Test the lead with a paired test', []),
    ('Reproduce a row before trusting it', []),
    ('Next: did the model see the test data?', [])])

# =============================================================================
# 5. LEAKAGE AND CONTAMINATION
# =============================================================================
D.section('Leakage and contamination')

F('Information set of a fair forecast', L(
    ('A forecast at $o$ may use only',
     [Eq(r'\mathcal{I}_o = \sigma\big(y_{1:o},\ x_{1:o+H}^{\text{known}}\big) \ \cup\ \mathcal{I}^{\text{model}}'),
      '$x^{\\text{known}}$: covariates known in advance, such as calendars',
      '$\\mathcal{I}^{\\text{model}}$: what the weights learned in pretraining']),
    ('Leakage (\\refKN)',
     ['$\\mathcal{I}^{\\text{model}}$ or the pipeline contains values after $o$']),
    ('Contamination',
     ['the special case where pretraining data include the test series'])), 'small')

F('Channels of leakage', table(
    TB + 'p{3.0cm}' + TB + 'p{5.0cm}' + TB + 'p{3.0cm}',
    '\\textbf{Channel} & \\textbf{Mechanism} & \\textbf{Course example}',
    ['Pretraining overlap & the test series is in the training corpus & fev-bench flags',
     'Temporal overlap & a correlated series covers the test period & shocks shared across series',
     'Library defaults & one call mixes histories of several origins & Chapter 1',
     'Selection on the test set & a model chosen after seeing test scores & leaderboard updates',
     'Language model knowledge & the LLM read news of the test period & Chapter 12'],
    size='scriptsize') + L(
    ('\\refMeyerM: two of these channels', ['train--test overlap and temporal overlap'])), 'small')

F('Frequency of pretraining overlap', L(
    ('\\refMeyerM, 22 foundation models',
     ['401 data sets used in pretraining, fine-tuning or evaluation',
      'only 6\\% never appeared in any pretraining or fine-tuning corpus']),
    ('Consequence',
     ['a zero-shot score on a public archive is often not zero-shot',
      'overlap must be declared and checked per task']),
    ('Audits of contamination',
     ['\\refLiAudit: auditing tools for six TSFMs on 187 data sets'])), 'small')

F('Leakage declared on the leaderboards', L(
    ('GIFT-Eval',
     ['a binary flag: was any test data in the training set?',
      '@{lk.gflag} of @{lk.gmod} entries declare leakage']),
    ('fev-bench',
     ['a flag per task: was the model trained on this data set?',
      '@{lk.nflag} of @{lk.nfev} entries flag at least one task']),
    ('Both flags are declarations',
     ['written by the submitter, not verified by the benchmark']),
    ('The fev-bench paper replaces flagged scores',
     ['by the scores of Chronos-Bolt (base) on those tasks'])), 'small')

chart('Ranks with and without the tasks seen in training', 'aits_ch13_lb_leak', 'AITS_ch13_leakage', [
    ('Entries flagging 5\\% of the tasks or more',
     ['all entries are ranked again on the tasks the model did not see'])],
    h='0.5\\textheight')

F('The contamination audit', L(
    ('Tasks not seen by model $j$',
     [Eq(r'\mathcal{R}_j = \{r:\ \text{model } j \text{ did not declare task } r\}'),
      'every entry is scored on the same tasks $\\mathcal{R}_j$']),
    ('Clean skill score',
     [Eq(r'S^{\text{clean}}_j = 1 - \exp\Big(\frac{1}{|\mathcal{R}_j|}\sum_{r \in \mathcal{R}_j} \log q_{rj}\Big)'),
      'the rank of $S^{\\text{clean}}_j$ among all entries on $\\mathcal{R}_j$']),
    ('Interpretation', ['a fall in rank: the seen tasks were among its best'])), 'small')

interp('the audit', [
    ('TimesFM 2.5 flags @{lk.tfm.share}\\% of the tasks',
     ['rank @{lk.tfm.ra} on all tasks, rank @{lk.tfm.rc} on the @{lk.tfm.nc} unseen tasks',
      'skill @{lk.tfm.sa} against @{lk.tfm.sc}']),
    ('Moirai 2.0 flags @{lk.moirai.share}\\% of the tasks',
     ['rank @{lk.moirai.ra} against @{lk.moirai.rc}: no loss']),
    ('Toto 1.0 flags @{lk.toto.share}\\%',
     ['rank @{lk.toto.ra} against @{lk.toto.rc}']),
    ('A flag alone does not tell the gain', ['the audit measures it'])])

F('Leakage through library defaults', L(
    ('Cross-learning in a batched call (Chapter 1)',
     ['a model reads all inputs of one call together',
      'in a backtest, a later origin holds the outcome of an earlier one']),
    ('Chronos-2, French and Belgian prices, 2016',
     ['mean change of an hourly forecast: @{xl.shc} EUR/MWh',
      'largest change: @{xl.shmax} EUR/MWh']),
    ('Default of the library',
     ['Chronos-2: off, Chronos-3: on', 'read the defaults before the first run']),
    ('Rule of the course', ['one origin per call, or cross-learning off'])), 'small')

F('Agentic entries on GIFT-Eval', L(
    ('Agents choose and combine models per data set',
     ['an LLM, a pool of forecasters, a selection on validation windows']),
    ('Top 20 of GIFT-Eval on 11 December 2026',
     ['@{ty.agentic} agentic systems, @{ty.pre} pretrained models',
      'first: @{ty.top1}, best pretrained model at rank @{ty.bestrank}']),
    ('Questions for an agentic entry',
     ['which windows did the selection see?',
      'how often was the agent re-run against the public test set?'])), 'small')

F('Statements of the 2026 model makers on overlap', L(
    ('Chronos-3 (\\refAmazonCard)',
     ['training data cut on 15 January 2025',
      'decontaminated against fev-bench and TIME, train and test parts']),
    ('TimesFM-3 (\\refGoogleCard)',
     ['GiftEvalPretrain without the data sets that overlap with fev-bench']),
    ('Timestral (\\refMistral)',
     ['``nothing we backtest was seen during pre-training\'\'']),
    ('Status', ['statements of the makers: checkable only with the training data'])), 'small')

qa([('A TSFM is pretrained on a corpus up to 2025',
     ['Your test period is 2026. Is the evaluation free of leakage?'])],
   [('Not necessarily',
     ['the corpus may contain a correlated series that covers 2026',
      'the model choice may have used 2026 scores',
      'a batched call may mix origins (library defaults)']),
    ('Check each channel of the table', [])])

recap('leakage', [
    ('Information set of forecast and weights', []),
    ('Declared flags: per entry or per task', []),
    ('Audit: rank again on unseen tasks', []),
    ('Library defaults and agents open new channels', []),
    ('Next: the claims of 2026', [])])

# =============================================================================
# 6. VENDOR CLAIMS
# =============================================================================
D.section('Claims of first place in 2026')

F('Announcements of first place in 2026', table(
    TB + 'p{1.9cm}' + TB + 'p{1.7cm}' + TB + 'p{5.6cm}' + TB + 'p{2.1cm}',
    '\\textbf{Model} & \\textbf{Date} & \\textbf{Claim (quotation)} & \\textbf{Source}',
    ['TimesFM-3 & 31 Aug 2026 & ``the top-ranked model in terms of both point and probabilistic forecasting metrics\'\' & \\refGoogleBlog',
     't0-gamma & 13 Oct 2026 & ``ranks first among time-series foundation models on GIFT-Eval, fev-bench and TIME\'\' & \\refTFC',
     'Timestral & 15 Oct 2026 & ``ranks first on all three of the field\'s main public benchmarks\'\' & \\refMistral',
     'Chronos-3 & 4 Dec 2026 & ``Chronos-3 (Large) ranks first on fev-bench, GIFT-Eval, and TIME\'\' & \\refAmazonBlog'],
    size='scriptsize') + L(
    ('Claims of the makers, quoted', [])), 'small')

pframe('Coexistence of several claims of first place', [
    ('Different dates',
     ['each claim holds for the leaderboard of its release day']),
    ('Different comparison sets',
     ['TimesFM-3: among pretrained models only',
      't0-gamma: agents and ensembles excluded']),
    ('Different summaries',
     ['average rank (TimesFM-3), skill score (Chronos-3)'])],
    'google', 'Google campus, Mountain View', h='0.3\\textheight')

F('Published scores of t0-gamma on GIFT-Eval', L(
    ('t0-gamma, MASE on GIFT-Eval',
     ['0.6580 on its model card (\\refTFCCard)',
      '0.6608 on the announcement of its maker (\\refTFC)',
      '0.661 in the table of the Timestral card (\\refMistralCard)']),
    ('Timestral 209M, same metric', ['0.658 on its own card']),
    ('Consequence',
     ['the first place of one claim rests on the third decimal',
      'differences of this size need a test, Section 7']),
    ('The t0 paper (\\refMeyerL)', ['t0-beta third on GIFT-Eval: no first place claimed'])), 'small')

interp('the claims against the leaderboards', [
    ('fev-bench, pretrained zero-shot entries',
     ['Chronos-3 large @{cl.c3.fev_zs}, Timestral 209M @{cl.ts.fev_zs}',
      't0-gamma @{cl.t0.fev_zs}, TimesFM-3 @{cl.tfm.fev_zs}']),
    ('GIFT-Eval, pretrained, no declared leakage',
     ['Chronos-3 large @{cl.c3.gift_clean}, Timestral 209M @{cl.ts.gift_clean} of @{cl.n_gift_clean}',
      't0-gamma @{cl.t0.gift_clean}, TimesFM-3 @{cl.tfm.gift_clean}']),
    ('Skill scores on fev-bench',
     ['@{cl.c3.skill}, @{cl.ts.skill}, @{cl.t0.skill} and @{cl.tfm.skill}',
      'the last three equal the values in the table of the Timestral card'])])

qa([('A model card says ``state of the art on GIFT-Eval\'\'',
     ['Which three facts do you need to check the statement?'])],
   [('The date and the comparison set',
     ['all entries, pretrained only, or zero-shot only']),
    ('The summary',
     ['average rank, geometric mean or skill score']),
    ('The noise', ['an interval or a test of the gap to the second entry'])])

recap('vendor claims', [
    ('Claims are dated, filtered and summarised', []),
    ('Published numbers differ in the third decimal', []),
    ('Next: test the claimants on our own data', [])])

# =============================================================================
# 7. STATISTICAL COMPARISON
# =============================================================================
D.section('Statistical comparison of forecasters')

chart('Comparison of fifteen forecasters on the seven series of Chapter 10', 'aits_ch13_cmp_board', 'AITS_ch13_dmmcs', [
    ('Bars: 90\\% series-bootstrap intervals', [])],
    h='0.76\\textheight')

interp('the board', [
    ('Order by SQL relative to the seasonal naive',
     ['@{bd.lead} @{bd.ts_209m.sql}, @{bd.second} @{bd.t0gamma.sql}',
      'Toto 2.0 1B @{bd.toto_1b.sql}, TimesFM 2.5 @{bd.timesfm25.sql}']),
    ('Probability of rank 1 over resampled series',
     ['Timestral 209M @{bd.ts_209m.p1}, TimesFM 2.5 @{bd.timesfm25.p1}, t0-gamma @{bd.t0gamma.p1}']),
    ('Best model by series',
     ['@{bd.bests1}', '@{bd.bests2}', '@{bd.bests3}'])])

F('The Diebold--Mariano test', L(
    ('Loss differential at origin $o$',
     [Eq(r'd_o = L\big(y_{o+1:o+H}, \hat F_{k,o}\big) - L\big(y_{o+1:o+H}, \hat F_{\ell,o}\big), \qquad H_0: \mathbb{E}[d_o] = 0'),
      '$L$: the SQL of the origin, $\\ell$: the best model of the series']),
    ('DM statistic with HLN correction',
     [Eq(r'\mathrm{DM} = \frac{\bar d}{\sqrt{\hat\sigma^2_{\mathrm{HAC}}/T}}, \qquad \mathrm{HLN} = \sqrt{\frac{T + 1 - 2h + h(h-1)/T}{T}}\ \mathrm{DM} \sim t_{T-1}'),
      '$T$: number of origins, $h$: overlapping windows, lags of the HAC variance']),
    ('A test of forecasts, not of models', ['\\refDMar, \\refHLN, \\refDiebold'])), 'footnotesize')

chart('Tests against the best model of each series', 'aits_ch13_cmp_dm', 'AITS_ch13_dmmcs', [
    ('HLN-corrected DM statistic, per-origin SQL',
     ['positive: higher loss than the best model of the series'])],
    h='0.68\\textheight')

interp('the tests', [
    ('No model is separated from all others',
     ['Romanian load: @{dm.ro_load.best} against @{dm.ro_load.second}, statistic @{dm.ro_load.t}, $p$ = @{dm.ro_load.p}',
      'German price: @{dm.de_price.best} against @{dm.de_price.second}, $p$ = @{dm.de_price.p}']),
    ('Not separated from the best after Holm',
     ['Romanian load: @{dm.ro_load.nns} of @{dm.ncmp} models, German price: @{dm.de_price.nns}',
      'ETTh1: @{dm.ett_ot.nns} of @{dm.ncmp}']),
    ('The statistical benchmarks',
     ['significantly worse than the best model on most series'])])

F('Multiple testing', L(
    ('$m$ tests at level $\\alpha$ each',
     [Eq(r'P(\text{at least one false rejection}) \le 1 - (1 - \alpha)^m \approx m\alpha'),
      'family-wise error rate (FWER): the probability on the left']),
    ('Holm step-down (\\refHolm)',
     [Eq(r'p_{(1)} \le \dots \le p_{(m)}, \qquad \tilde p_{(i)} = \max_{j \le i}\ \min\big\{1,\ (m - j + 1)\,p_{(j)}\big\}'),
      'controls the FWER for any dependence among the tests']),
    ('Benjamini--Hochberg (\\refBH)',
     ['controls the false discovery rate: the expected share of false rejections'])), 'footnotesize')

F('Data snooping across many forecasters', L(
    ('Reality check (\\refWhite)',
     [Eq(r'H_0:\ \max_{k = 1, \dots, M} \mathbb{E}[d_{k,o}] \le 0'),
      '$d_{k,o}$: loss of the benchmark minus loss of model $k$',
      'is the best of $M$ models better than the benchmark?']),
    ('Superior predictive ability (\\refHansen)',
     ['studentised statistics, less sensitive to poor models']),
    ('Leaderboards are data snooping at scale',
     ['many entries, one public test set, repeated submissions'])), 'small')

F('The model confidence set (1/2)', L(
    ('Set of the best models at level $\\alpha$',
     ['\\refHLNas', Eq(r'\widehat{\mathcal{M}}^*_{1-\alpha} \supseteq \mathcal{M}^* \ \text{ with probability} \ge 1 - \alpha \ \text{asymptotically}'),
      '$\\mathcal{M}^*$: the models with the smallest expected loss']),
    ('Equal predictive ability within a set $\\mathcal{M}$',
     [Eq(r'H_{0,\mathcal{M}}:\ \mathbb{E}[d_{ij,o}] = 0 \ \ \forall\, i, j \in \mathcal{M}'),
      '$d_{ij,o}$: loss of model $i$ minus loss of model $j$ at origin $o$'])), 'small')

F('The model confidence set (2/2)', L(
    ('Statistic $T_{\\max}$',
     [Eq(r't_{i\cdot} = \frac{\bar d_{i\cdot}}{\widehat{\mathrm{se}}(\bar d_{i\cdot})}, \qquad T_{\max} = \max_{i \in \mathcal{M}} t_{i\cdot}'),
      '$\\bar d_{i\\cdot}$: mean loss of model $i$ minus the mean of the set',
      'standard errors and the null distribution: moving-block bootstrap']),
    ('Elimination',
     ['if $H_{0,\\mathcal{M}}$ is rejected, drop $\\arg\\max_i t_{i\\cdot}$ and test again',
      'MCS $p$-value of a model: the largest $p$ up to its elimination']),
    ('Here', ['$\\alpha = 0.10$, 2,000 resamples, per series'])), 'footnotesize')

chart('Model confidence sets by series', 'aits_ch13_cmp_mcs', 'AITS_ch13_dmmcs', [
    ('Per-origin SQL, $\\alpha = 0.10$',
     ['2,000 moving-block bootstrap resamples per series'])],
    h='0.68\\textheight')

interp('the model confidence sets', [
    ('Sets are large',
     ['mean size @{mcs.mean} of 15 models',
      'Romanian load: @{mcs.ro_load} models, ETTh1: @{mcs.ett_ot}']),
    ('In the set on all seven series',
     ['@{mcs.all}']),
    ('Rarely in the set',
     ['AutoETS on @{mcs.n.ets} series, AutoARIMA on @{mcs.n.arima}',
      'LLMTime on @{mcs.n.llmtime}, the seasonal naive on @{mcs.n.snaive}'])])

F('Tests of the claims of first place on the course data', L(
    ('The four claimants on seven series',
     ['TimesFM-3, t0-gamma, Chronos-3 base, Timestral 209M',
      'the best claimant by the board: @{dmc.lead}']),
    ('@{dmc.n_tests} DM tests against the other three, all series',
     ['@{dmc.lead} has the lower mean loss in @{dmc.n_lead_lower_mean} of @{dmc.n_tests}',
      'significant at 5\\% before adjustment: @{dmc.n_sig_raw}',
      'significant after Holm: @{dmc.n_sig_holm}']),
    ('Conclusion',
     ['the four claimants are not separated by these tests on these data',
      'not separated is not equal: the samples are short'])), 'small')

qa([('A model wins most comparisons, none significant',
     ['@{dmc.lead} has the lower mean loss in @{dmc.n_lead_lower_mean} of @{dmc.n_tests} tests.',
      'May its maker call it the best model on these series?'])],
   [('No',
     ['@{dmc.n_lead_lower_mean} of @{dmc.n_tests} is compatible with chance: sign test $p$ = @{dmc.signp}',
      'the DM tests cannot separate the models at this sample size']),
    ('Accurate wording',
     ['``in the model confidence set on every series, with two other models\'\''])])

recap('statistical comparison', [
    ('DM with HLN for pairs, MCS for sets', []),
    ('Adjust for many tests: Holm, reality check', []),
    ('Our data cannot separate the 2026 claimants', []),
    ('Next: are the quantiles right?', [])])

# =============================================================================
# 8. CALIBRATION, COST AND REPEATABILITY
# =============================================================================
D.section('Calibration, cost and repeatability')

chart('Calibration of the quantile forecasts', 'aits_ch13_cmp_calib', 'AITS_ch13_calibration', [
    ('Share below each quantile, minus the level',
     ['pooled over the seven series, all origins and steps'])],
    h='0.64\\textheight')

F('Probabilistic calibration', L(
    ('Calibration of quantile $\\tau$ (\\refGBR)',
     [Eq(r'\hat c_\tau = \frac{1}{N}\sum_{n=1}^{N} \mathbb{1}\big\{y_n \le \hat q_{\tau,n}\big\} \ \overset{?}{=}\ \tau'),
      '$n$: all (series, origin, step) triples, $N$ of them']),
    ('Mean absolute calibration error (MACE)',
     [Eq(r'\mathrm{MACE} = \frac{1}{|\mathcal{T}|}\sum_{\tau \in \mathcal{T}} \big|\hat c_\tau - \tau\big|')]),
    ('Calibration and sharpness',
     ['maximise sharpness subject to calibration',
      'proper scores such as SQL reward both (\\refGneiting)'])), 'small')

interp('the calibration', [
    ('Most foundation models are close to the diagonal',
     ['MACE: Toto 2.0 1B @{cal.toto_1b.mace}, TimesFM 2.5 @{cal.timesfm25.mace}, Timestral 209M @{cal.ts_209m.mace}']),
    ('Coverage of the 10\\%--90\\% band (nominal 80\\%)',
     ['Chronos-2 @{cal.chronos2.c80}\\%, Chronos-3 base @{cal.c3_base.c80}\\%',
      'LLMTime @{cal.llmtime.c80}\\%: its bands are too narrow']),
    ('Literature',
     ['\\refAdler: TSFMs better calibrated than baselines',
      '\\refDecker: miscalibration hidden by aggregate scores'])])

chart('Latency and accuracy', 'aits_ch13_cmp_latency', 'AITS_ch13_calibration', [
    ('Seconds per forecast on one laptop',
     ['Chronos-Bolt and LLMTime on the graphics processor, the others on 4 threads'])],
    h='0.64\\textheight')

interp('the latency', [
    ('Most foundation models: hundredths of a second',
     ['Chronos-2 @{lat.chronos2} s, TimesFM-3 @{lat.timesfm3} s, Timestral 209M @{lat.ts_209m} s']),
    ('LLMTime: @{lat.llmtime} s per forecast',
     ['about @{lat.ratio} times Chronos-2, with a larger error']),
    ('Latency is part of the result',
     ['a leaderboard that omits cost hides a trade-off'])])

chart('Run-to-run variation of a sampled forecast', 'aits_ch13_cmp_runs', 'AITS_ch13_calibration', [
    ('LLMTime, Qwen3-8B: two runs of 10 paths',
     ['@{runs.n} random splits of the 20 saved paths per origin'])],
    h='0.56\\textheight')

interp('the run-to-run variation', [
    ('Two runs of the same forecaster differ',
     ['largest 5\\%--95\\% range: @{runs.max}\\% of the MASE, on @{runs.maxs}',
      'Romanian load: MASE @{runs.ro_load.full}, runs in @{runs.ro_load.int}']),
    ('Larger than some gaps between models',
     ['INDPRO: Chronos-2 @{runs.indpro.c2}, LLMTime runs in @{runs.indpro.int}',
      'the order of the two flips in @{runs.indpro.flip}\\% of the run pairs']),
    ('Report the seed and the number of samples', [])])

F('Evaluating text-steered forecasts', L(
    ('The translator is part of the forecaster',
     ['an LLM turns text into statements that steer Chronos-3']),
    ('Its knowledge enters $\\mathcal{I}^{\\text{model}}$',
     ['an LLM trained after the test period may know the outcome',
      'the release date of the LLM must precede the first origin']),
    ('Run-to-run variation',
     ['sampled translations differ between runs: fix seeds, repeat']),
    ('Chapter 12, @{c12.nh} Romanian holidays',
     ['MAE @{c12.c3t.h} MW with text, @{c12.c3u.h} MW without',
      'a calendar flag in Chronos-2: @{c12.f8.h} MW'])), 'small')

F('Multimodal and question-answering benchmarks', L(
    ('Context is Key (\\refWilliams)',
     ['tasks that require the text to forecast well',
      'scored with a region-weighted CRPS']),
    ('ARFBench (\\refXieARF)',
     ['questions on incidents: accuracy and F1, not a forecast score']),
    ('Checks specific to text',
     ['was the text written before the origin?',
      'does a model without text match the model with text?',
      'is the gain larger than the run-to-run variation?'])), 'small')

recap('calibration, cost and repeatability', [
    ('Calibration: coverage of every quantile', []),
    ('Latency: part of the result', []),
    ('Sampled forecasts vary between runs', []),
    ('Text adds a second information set', []),
    ('Next: what the critics say', [])])

# =============================================================================
# 9. CRITIQUES
# =============================================================================
D.section('Critiques of forecasting benchmarks, 2024--2026')

F('Critiques of 2024 and 2025', L(
    ('\\refBergmeir',
     ['LLMs and foundation models: ``not (yet) as good as hoped\'\'',
      'weak baselines, overlap of pretraining and test data']),
    ('\\refRoque',
     ['with four chosen data sets, 46\\% of methods could be reported best']),
    ('\\refBrigato',
     ['about 5,000 trained networks, 8 models, 14 data sets',
      'small changes of setup overturn claims of state of the art']),
    ('\\refMeyerM', ['known and unknown overlap of training and test data'])), 'small')

F('Critiques of 2026', L(
    ('\\refHyndman',
     ['evaluate on your own data with rolling origins',
      'direct and indirect leakage, for example shocks shared across series',
      'strong statistical baselines, not weak ones']),
    ('\\refWen',
     ['static rankings reshuffle under a live protocol']),
    ('\\refDecker',
     ['aggregate scores hide miscalibration'])), 'small')

F('A protocol for a claim of first place', L(
    ('Before the run',
     ['fix tasks, origins, scores and aggregation in advance',
      'list the training data and check overlap per task']),
    ('During the run',
     ['one origin per call, defaults read, seeds fixed, time recorded']),
    ('After the run',
     ['rank intervals by bootstrap, DM and MCS, Holm',
      'calibration of every quantile, cost per forecast']),
    ('Report',
     ['the date, the comparison set, the summary and the noise'])), 'small')

recap('critiques', [
    ('Selection of data sets can make any model best', []),
    ('Overlap is the rule, not the exception', []),
    ('Your own data, rolling origins, strong baselines', []),
    ('Next: AI-assisted discovery', [])])

# =============================================================================
# 10. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('How much of a leaderboard gain is contamination?',
     ['declared flags are incomplete, overlap is common']),
    ('Candidate answers',
     ['live benchmarks: scores on data that did not exist',
      'audits: re-rank on tasks unseen by every model']),
    ('What an answer requires',
     ['the training data of each model, task by task',
      'scores on new data with the same origins'])), 'small')

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``List the pretraining corpora of TimesFM-3 with their sources.\'\'',
      'every claim checked on the model card']),
    ('Code',
     ['prompt: ``Write the task bootstrap of the fev-bench skill score.\'\'']),
    ('Critique',
     ['prompt: ``Which channel of leakage could this backtest contain?\'\'']),
    ('Report', ['numbers come from the code, not from the assistant'])), 'footnotesize')

F('Checks by the researcher', L(
    ('The aggregation rule',
     ['geometric or arithmetic mean, clipping, failed tasks']),
    ('The comparison set',
     ['all entries or a filtered subset, and the date']),
    ('The information set',
     ['flags, release dates, library defaults']),
    ('The noise', ['intervals and adjusted tests'])), 'small')

F('Exercise: an arithmetic mean of ratios', L(
    ('Constructed example',
     ['an assistant ranks the fev-bench entries by the arithmetic mean of SQL ratios',
      'it calls the result the skill score']),
    ('The check',
     [Eq(r'1 - \frac{1}{R}\sum_r q_{rj} \ \ne\ 1 - \exp\Big(\frac{1}{R}\sum_r \log q_{rj}\Big)'),
      'Kendall $\\tau$ of the two rankings: @{agg.tau.gm.am}']),
    ('Consequence',
     ['the leader stays, but the order of close entries changes',
      'one task with ratio @{agg.maxr} weighs as much as many ordinary tasks'])), 'small')

F('Project idea', L(
    ('Contamination audit of a TSFM on your data',
     ['series published before and after the training cut-off of the model',
      'DM and MCS of the zero-shot model against strong baselines']),
    ('Doctoral extension',
     ['a live benchmark on ENTSO-E data, forecasts issued before the outcome',
      'rank agreement with fev-bench and GIFT-Eval over time']),
    ('Data', ['ENTSO-E prices and load, the saved leaderboards'])), 'small')

F('Key takeaways', L(
    ('A rank depends on tasks, score and aggregation',
     ['four rules give Kendall $\\tau$ between @{agg.tau.gm.wr} and @{agg.tau.ar.wr}']),
    ('Benchmarks agree broadly, leaders differ',
     ['three benchmarks, three different leaders']),
    ('Rank intervals and paired tests',
     ['the fev-bench leader is separated, the order of positions 4--10 is uncertain']),
    ('Leakage: declared, audited, and through defaults',
     ['TimesFM 2.5 falls from rank @{lk.tfm.ra} to @{lk.tfm.rc} on unseen tasks']),
    ('On our data the claimants are not separated',
     ['@{dmc.n_sig_holm} of @{dmc.n_tests} DM tests significant after Holm'])), 'small')

F('Checks (1/2)', L(
    ('Why aggregate ratios with a geometric mean?',
     ['the ratio of two models does not depend on the baseline']),
    ('What does Kendall $\\tau$ count?',
     ['concordant minus discordant pairs, over all pairs']),
    ('What does the task bootstrap assume?',
     ['tasks are exchangeable draws from a population'])), 'small')

F('Checks (2/2)', L(
    ('What does a GIFT-Eval leakage flag certify?',
     ['only a declaration of the submitter']),
    ('What does the MCS contain?',
     ['the best models with probability at least $1 - \\alpha$']),
    ('Why report the seed of LLMTime?',
     ['two runs differ by more than some model gaps'])), 'small')

_src = '\n'.join(D.FR)
USED = {k for k in cc.R if re.search(r'\\ref' + k + r'(?![A-Za-z])', _src)}
if os.environ.get('AITS_DRAFT'):
    miss = sorted({m.group(1) for m in TOKEN.finditer(_src)} - set(V))
    print("DRAFT: missing", len(miss), miss[:40])
    for k in miss:
        V.raw(k, '??')
D.references(bib(USED), per=12)
for _k in [k for k, v in V.items() if v == '$<$0.001']:
    D.FR = [f.replace('$p$ = @{' + _k + '}', '$p < 0.001$') for f in D.FR]
D.write(V)
