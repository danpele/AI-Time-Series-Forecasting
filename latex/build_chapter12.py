r"""
build_chapter12.py -- Chapter 12 of AITS (lecture): large language models for time series: prompting,
reprogramming, multimodal context and agents
=====================================================================================================
Every number @{key} comes from Quantlets/Ch_12/ch12_numbers.json (generate_all_charts.py) and sem12_results.json
(seminar12.py); none is typed by hand, except the facts of the cited papers and model cards (published sizes,
backbones, published table values), stated on the slide with their source.
Slide style: tools/HOUSE_RULES.md, "Slide style".
Output: EN/Courses/chapter12_large_language_models_time_series.tex
Run:
  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_12/ch12_llm.py all       (LLMTime, Chronos-2 with the same history)
  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_12/ch12_ofa.py all       (One Fits All and the ablations)
  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_12/ch12_context.py all   (calendar text, planner, direct prompts)
  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_12/ch12_agent.py all     (the agent)
  python3 Quantlets/Ch_12/generate_all_charts.py && python3 Quantlets/Ch_12/seminar12.py
  python3 latex/build_chapter12.py && python3 latex/aits_build.py compile 12
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, table, cols, photo, TOKEN    # noqa: E402
import ch12_common as cc                                          # noqa: E402
from ch12_common import bib, load, date                           # noqa: E402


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


PH = cc.PH


def ph(key, cap, h='0.5\\textheight'):
    f, url, cred = PH[key]
    return photo(f, cap, url, cred, h=h)


def pframe(title, bullets, key, cap, h='0.5\\textheight', wl='0.58', wr='0.38', size='small'):
    D.frame(title, cols(L(*bullets), ph(key, cap, h), wl, wr), size)


D = Deck(12, 'lecture', refs=cc.refs())
TB = '>{\\raggedright\\arraybackslash}'

# =============================================================================
# NUMBERS
# =============================================================================
N = load() if os.path.exists(os.path.join(cc.QL, 'ch12_numbers.json')) else {}
SM = load('sem12_results.json') if os.path.exists(os.path.join(cc.QL, 'sem12_results.json')) else {'A': {}, 'B': {}}
V = Values()
P = V.put
SER = ['ro_load', 'de_price', 'ett_ot', 'uci_elec', 'jena_temp', 'm5_foods', 'indpro']
SHORT = {'ro_load': 'Romanian load', 'de_price': 'German price', 'ett_ot': 'ETTh1 OT', 'uci_elec': 'UCI electricity',
         'jena_temp': 'Jena temperature', 'm5_foods': 'M5 FOODS\\_3', 'indpro': 'INDPRO'}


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


def fmt_int(x):
    return f'{int(round(x)):,}'


# ---- LLMTime
LT = g('lt')
if LT:
    for k, r in LT['agg'].items():
        P(f'lt.{k}.mase', r['mase'], 3)
        P(f'lt.{k}.wql', r['wql'], 3)
    for k, v in LT['secs'].items():
        P(f'lt.{k}.secs', v, 2 if v < 1 else 1)
    for s in SER:
        for k in LT['R'][s]:
            P(f'lt.{s}.{k}.mase', LT['R'][s][k]['mase'], 3)
            P(f'lt.{s}.{k}.wql', LT['R'][s][k]['wql'], 3)
            P(f'lt.{s}.{k}.cov', LT['R'][s][k]['cov80'], 2)
        for k in LT.get('nll', {}):
            P(f'lt.nll.{k}.{s}', LT['nll'][k][s], 2)
        if s in LT.get('ctx', {}):
            V.raw(f'lt.ctx.{s}', fmt_int(LT['ctx'][s]['n_ctx']))
            V.raw(f'lt.tok.{s}', fmt_int(LT['ctx'][s]['n_tok']))
            P(f'lt.tpv.{s}', LT['ctx'][s]['n_tok'] / LT['ctx'][s]['n_ctx'], 2)
            P(f'lt.pad.{s}', 100 * LT['ctx'][s]['padded'], 1)
    for k, r in LT['dm'].items():
        s, a, b = k.split('|')
        P(f'ltdm.{s}.{a}.{b}.t', r['hln'], 2, sign=True)
        pv(f'ltdm.{s}.{a}.{b}.p', r['p'])
    for f in ('n_q8_better_c2', 'n_q8_sig_worse_c2', 'n_q8_sig_better_c2', 'n_q8_better_ets', 'n_q8_better_snaive'):
        if f in LT:
            V.int(f'lt.{f}', LT[f])
    for met in ('wql', 'mase'):
        if f'slope_{met}' in LT:
            P(f'lt.slope.{met}', LT[f'slope_{met}']['b'], 3, sign=True)
            P(f'lt.slope.{met}.f', LT[f'slope_{met}']['factor10'], 3)
    if 'q8' in LT['secs'] and 'c2' in LT['secs']:
        P('lt.ratio', LT['secs']['q8'] / LT['secs']['c2'], 0)
    EX = LT.get('example')
    if EX:
        V.raw('lt.ex.date', date(EX['date']))
        P('lt.ex.q8', EX['mase_q8'], 3)
        P('lt.ex.c2', EX['mase_c2'], 3)
        V.raw('lt.ex.nctx', fmt_int(EX['n_ctx']))
        V.raw('lt.ex.ntok', fmt_int(EX['n_tok']))
    W = LT.get('worked')
    if W:
        P('w.b', W['b'], 1)
        P('w.a', W['a'], 1)
        P('w.min', W['min'], 0)
        P('w.max', W['max'], 0)
        for i in range(4):
            P(f'w.x{i}', W['x'][i], 0)
            P(f'w.z{i}', W['z'][i], 4)
        V.raw('w.str', '\\texttt{' + W['str'] + '}')
        V.raw('w.d0', W['str'].split(',')[0])


# =============================================================================
# OPENING
# =============================================================================
F("Today's question", L(
    ('\\textbf{Question}: do language models forecast?',
     ['a large language model (LLM) predicts the next token of a text',
      'a time series can be written as text, and text can describe a series']),
    ('Answer of this chapter',
     ['as forecasters of numbers, open LLMs trail a time series model',
      'as readers of context and as planners, they add what numbers miss',
      'every claim is tested against strong baselines on real data']),
    ('Open weights only',
     ['Qwen3 models up to 8 billion parameters, run on one laptop'])), 'small')

ROAD = r'''
\begin{center}
\begin{tikzpicture}[font=\scriptsize, node distance=0.22cm,
  box/.style={draw=MainBlue, fill=MainBlue!8, rounded corners, align=center, minimum width=1.75cm, minimum height=0.86cm}]
\node[box] (a) {\textbf{1. Language}\\models};
\node[box, right=of a, fill=IDAred!10, draw=IDAred] (b) {\textbf{2. LLMTime}\\digits};
\node[box, right=of b] (c) {\textbf{3. PromptCast}\\sentences};
\node[box, right=of c, fill=IDAred!10, draw=IDAred] (d) {\textbf{4. Reprogram}\\ablations};
\node[box, right=of d, fill=IDAred!10, draw=IDAred] (e) {\textbf{5. Context}\\calendar text};
\node[box, below=0.38cm of a] (f) {\textbf{6. Text-steered}\\TSFMs};
\node[box, right=of f] (g) {\textbf{7. Series}\\language models};
\node[box, right=of g, fill=IDAred!10, draw=IDAred] (h) {\textbf{8. Planners}\\reasoning};
\node[box, right=of h, fill=IDAred!10, draw=IDAred] (i) {\textbf{9. Agents}\\tools, MCP};
\node[box, right=of i] (j) {\textbf{10. AI}\\discovery};
\foreach \x/\y in {a/b, b/c, c/d, d/e, f/g, g/h, h/i, i/j} \draw[-{Latex}, thick, MainBlue] (\x) -- (\y);
\draw[-{Latex}, thick, MainBlue] (e.south) |- ++(0,-0.19) -| (f.north);
\end{tikzpicture}
\end{center}
'''
F('Roadmap of the chapter', ROAD + L(
    ('Four uses of a language model',
     ['forecaster of digits, backbone of a trained model',
      'reader of context, planner and agent that calls forecasting tools']),
    ('Four case studies on real data (red)',
     ['LLMTime on seven series, the ablations of \\refTan on ETTh1',
      'calendar text for the Romanian load, an agent that picks a model'])), 'footnotesize')

F('Prerequisites for Today (1/2)', L(
    ('Foundation models (Chapters 10 and 11)',
     ['zero-shot forecasting, tokens and patches, Chronos-2',
      'covariates known over the horizon, the seven series of Chapter 10']),
    ('Attention (Chapter 8)',
     ['scaled dot-product attention, decoder-only stacks, patching']),
    ('The long-horizon benchmark (Chapter 9)',
     ['ETTh1 with the 12/4/4 split, DLinear, the look-back window'])), 'small')

F('Prerequisites for Today (2/2)', L(
    ('Scores and tests (Chapters 1 and 4)',
     ['mean absolute scaled error (MASE), weighted quantile loss (WQL)',
      'Diebold--Mariano (DM) test with the small-sample correction']),
    ('Probabilistic forecasts (Chapter 4)',
     ['quantiles from samples, the pinball loss',
      'the continuous ranked probability score (CRPS)']),
    ('Fine-tuning (Chapter 11)',
     ['low-rank adaptation (LoRA), frozen and trained weights'])), 'small')

F('Learning outcomes', L(
    ('Write a series as tokens',
     ['the LLMTime encoding, its scaling and its likelihood']),
    ('Test whether the language model matters',
     ['ablations of a reprogrammed model, compute and accuracy']),
    ('Separate context from history',
     ['context-aided forecasting, the modality gap']),
    ('Use an LLM as planner of a forecaster',
     ['text into covariates, tool calls, reasoning']),
    ('Audit a forecasting agent',
     ['information set, validation, tests of its choices'])), 'small')

F('Data used in this chapter', table(
    TB + 'p{4.9cm}' + TB + 'p{4.1cm}' + TB + 'p{2.5cm}',
    '\\textbf{Series} & \\textbf{Source} & \\textbf{Use}',
    ['The seven series of Chapter 10, same rolling origins & Chapter 10 & LLMTime',
     'ETTh1, first 14,400 rows, 12/4/4 months & \\refZhouI & ablations',
     'Romanian load (hourly) & ENTSO-E transparency data through Energy-Charts & context, planner',
     'Romanian public holidays & Labour Code, art.\\ 139, \\refLabour & context, planner',
     'National observances (working days) & \\refWikiRO & context, planner'],
    size='scriptsize') + L(
    ('Models from the official repositories',
     ['Qwen3 (\\refQwen), GPT-2 (\\refRadford), Chronos-2 (\\refAnsariB)',
      'revisions fixed in the Quantlets'])), 'small')

chart('LLMTime and Chronos-2 on seven series', 'aits_ch12_lt_scores', 'AITS_ch12_llmtime', [
    ('Scores relative to the seasonal naive forecast',
     ['geometric means over the seven series of Chapter 10, same origins',
      'LLMTime: three open base LLMs, Chronos-2 with the same history'])],
    h='0.62\\textheight')

interp('the opening comparison', [
    ('Chronos-2 leads with the same history',
     ['relative WQL @{lt.c2.wql}, against @{lt.q8.wql} for LLMTime with Qwen3-8B']),
    ('The best LLM against the naive forecast',
     ['relative MASE of LLMTime with Qwen3-8B: @{lt.q8.mase}']),
    ('Questions behind this picture',
     ['what does a text model see in a string of digits?',
      'does a larger language model forecast better?',
      'what does a forecast cost in time?'])])

# =============================================================================
# 1. LANGUAGE MODELS AND NUMBERS
# =============================================================================
D.section('Language models and numbers')

pframe('Prediction of the next symbol', [
    ('\\refShannon: the entropy of English',
     ['subjects guessed the next letter of a text',
      'the guesses measure how predictable a language is']),
    ('A language model does the same',
     ['it assigns a probability to every next token',
      'it is trained on trillions of tokens of text']),
    ('A forecaster does the same',
     ['it assigns a distribution to the next value'])],
    'shannon', 'Claude Shannon', h='0.46\\textheight')

F('The autoregressive language model', L(
    ('Factorisation of a sequence of tokens',
     [Eq(r'p_\theta(u_1, \dots, u_n) = \prod_{i=1}^{n} p_\theta(u_i \mid u_1, \dots, u_{i-1})'),
      '$u_i$: the $i$-th token, from a vocabulary $\\mathcal{V}$',
      '$\\theta$: weights of a decoder-only Transformer (Chapter 8)']),
    ('Next-token distribution',
     [Eq(r'p_\theta(u_i = v \mid u_{<i}) = \frac{\exp(z_{i,v}/T)}{\sum_{w \in \mathcal{V}} \exp(z_{i,w}/T)}'),
      '$z_{i,v}$: logit of token $v$, $T$: temperature of the sampling']),
    ('Training', ['maximise the log-likelihood of the text corpus'])), 'small')

F('Tokenisation of numbers by a language model', L(
    ('Tokenisers split text into sub-words',
     ['byte-pair encoding (BPE) merges frequent strings',
      'a number such as 1234 can become two tokens, 12 and 34']),
    ('Problem for numbers',
     ['equal values may be cut differently in different contexts',
      'the model must then learn arithmetic across irregular pieces']),
    ('Two remedies',
     ['spaces between digits: one token per digit (\\refGruver, GPT-3)',
      'tokenisers that split every digit: LLaMA, Qwen3']),
    ('Qwen3 used here', ['every digit and the comma are tokens of their own'])), 'small')

F('Uses of a language model in forecasting', table(
    TB + 'p{2.4cm}' + TB + 'p{3.4cm}' + TB + 'p{2.6cm}' + TB + 'p{2.6cm}',
    '\\textbf{Use} & \\textbf{What the LLM does} & \\textbf{Examples} & \\textbf{Section}',
    ['Prompting & continues the series written as text & LLMTime, PromptCast & 2, 3',
     'Reprogramming & a frozen backbone inside a trained model & Time-LLM, OFA & 4',
     'Multimodal & reads text and series together & CiK, ChatTS, OpenTSLM & 5--7',
     'Planner, agent & calls forecasting tools & planners, agents, MCP & 8, 9'],
    size='scriptsize') + L(
    ('Each use makes a different claim',
     ['and needs a different test against a baseline'])), 'small')

F('The open models of this chapter', table(
    TB + 'p{2.7cm}' + TB + 'p{1.6cm}' + TB + 'p{2.2cm}' + TB + 'p{4.6cm}',
    '\\textbf{Model} & \\textbf{Size} & \\textbf{Licence} & \\textbf{Use here}',
    ['Qwen3-1.7B, 4B, 8B Base & 1.7, 4.0, 8.2 B & Apache 2.0 & LLMTime',
     'Qwen3-8B & 8.2 B & Apache 2.0 & planner, direct forecasts, agent',
     'GPT-2 (first 6 blocks) & 0.12 B & MIT & One Fits All',
     'Chronos-2 & 0.12 B & Apache 2.0 & the time series baseline'],
    size='scriptsize') + L(
    ('Sizes: billions of parameters, model pages',
     ['\\refQwen, \\refRadford, \\refAnsariB', 'all run on one laptop, no paid interface']),
    ('Base and instruction-tuned models',
     ['a base model continues text', 'an instruction-tuned model follows requests'])), 'small')

qa([('A tokeniser merges digits into pieces',
     ['Why can the same value be encoded differently in two places?'])],
   [('Merges depend on the neighbouring characters',
     ['1234 may become 12 and 34, or 123 and 4, depending on the context',
      'the model then sees two unrelated token sequences for one number']),
    ('Remedy', ['one token per digit, fixed precision'])])

recap('language models and numbers', [
    ('A language model predicts the next token', []),
    ('Numbers need one token per digit', []),
    ('Four uses, four different claims', []),
    ('Next: the series as a string of digits', [])])

# =============================================================================
# 2. LLMTIME
# =============================================================================
D.section('LLMTime: the series as a string of digits')

F('Principle of LLMTime', L(
    ('\\refGruver, NeurIPS 2023',
     ['write the history as digits, let the LLM continue the string',
      'no training: the base LLM is used zero-shot']),
    ('Three steps',
     ['scale the values, write them with fixed precision',
      'sample many continuations from the LLM',
      'decode them back into numbers: a sample of forecast paths']),
    ('The claim',
     ['LLMs match or beat purpose-built forecasters zero-shot',
      'the claim is tested here on the series of Chapter 10'])), 'small')

F('LLMTime encoding (1/2): scaling', L(
    ('Affine scaling of the history $x_1, \\dots, x_L$',
     [Eq(r'z_t = \frac{x_t - b}{a},\qquad b = \min_t x_t - \beta\left(\max_t x_t - \min_t x_t\right),\qquad a = Q_\alpha\left(x_t - b\right)'),
      '$b$: offset below the minimum, $\\beta = 0.3$: share of the range kept as margin',
      '$a$: the $\\alpha$-quantile of the shifted values, $\\alpha = 0.99$']),
    ('Why',
     ['all scaled values are positive: no minus sign needed',
      'most values lie below one: few digits per value']),
    ('Settings of the authors for open LLMs',
     ['the LLaMA settings of the \\refGruver repository'])), 'small')

F('LLMTime encoding (2/2): digits', L(
    ('Fixed precision $k = 3$, no decimal point',
     [Eq(r's_t = \mathrm{digits}\left(\lfloor 10^{k} z_t \rfloor\right),\qquad \text{string} = s_1,\, s_2,\, \dots,\, s_L,'),
      'leading zeros dropped: $0.523 \\to 523$, $1.05 \\to 1050$',
      'a comma closes every value']),
    ('Decoding a generated string',
     [Eq(r'\hat x = a \left(10^{-k}\, \mathrm{int}(s) + \tfrac{1}{2}\, 10^{-k}\right) + b'),
      'the half-bin term places the value in the middle of its bin']),
    ('Sampling restricted to valid tokens',
     ['only the digits 0--9 and the comma can be generated'])), 'small')

F('Worked example: four hours of the Romanian load', L(
    ('History before @{lt.ex.date}, 2,048 hours',
     ['minimum @{w.min} MW, maximum @{w.max} MW',
      '$b = $ @{w.b}, $a = $ @{w.a}']),
    ('The last four hourly loads (MW)',
     ['@{w.x0}, @{w.x1}, @{w.x2}, @{w.x3}',
      'scaled: @{w.z0}, @{w.z1}, @{w.z2}, @{w.z3}']),
    ('The string the model reads',
     ['@{w.str}', 'each digit and each comma is one token of Qwen3'])), 'small')

F('Density from digit probabilities', L(
    ('Probability of the digits of one value',
     [Eq(r'P(s) = \prod_{j} p_\theta\left(u_j \mid \text{history}, u_{<j}\right)'),
      '$u_j$: the tokens of the value, the closing comma included']),
    ('A uniform density inside each bin of width $10^{-k}$',
     [Eq(r'\log p_x(x) = \log P(s) + k \log 10 - \log a'),
      '$- \\log a$: the Jacobian of $z = (x - b)/a$']),
    ('Negative log-likelihood per value (NLL/D)',
     [Eq(r'\mathrm{NLL/D} = -\frac{1}{H} \sum_{h=1}^{H} \log p_x(x_{T+h} \mid x_{1:T+h-1})'),
      'lower is better, comparable across models on the same series'])), 'small')

F('Samples, quantiles and the point forecast', L(
    ('$S = 20$ sampled continuations per origin',
     ['temperature 1.0, nucleus sampling with mass 0.9',
      'each sample decoded into a path $\\hat x^{(s)}_{T+1:T+H}$']),
    ('Quantiles and median',
     [Eq(r'\hat q_\tau(x_{T+h}) = \text{empirical } \tau\text{-quantile of } \{\hat x^{(s)}_{T+h}\}_{s=1}^{S}'),
      'the median of the samples is the point forecast']),
    ('A context window of 4,096 tokens',
     ['the longest history whose tokens, plus 1.2 times the output, fit',
      'the window of LLaMA-2 in \\refGruver'])), 'small')

F('The design of the comparison', L(
    ('Seven series, origins of Chapter 10',
     ['load, price, ETTh1, electricity, temperature, sales, production',
      'horizons of 24 hours, 28 days and 12 months']),
    ('Three base models of one family',
     ['Qwen3-1.7B, 4B and 8B Base (\\refQwen): the effect of size']),
    ('Same information for Chronos-2',
     ['Chronos-2 gets the same truncated history as LLMTime',
      'Chronos-2 with 2,048 values and the Chapter 2 models as references']),
    ('Scores of Chapter 10',
     ['MASE of the median, WQL of nine quantiles',
      'coverage of the 10\\%--90\\% band'])), 'small')

F('Length of the history in the context window', table(
    'lrrr', '\\textbf{Series} & \\textbf{Values} & \\textbf{Tokens} & \\textbf{Tokens per value}',
    [f'{SHORT[s]} & @{{lt.ctx.{s}}} & @{{lt.tok.{s}}} & @{{lt.tpv.{s}}}' for s in SER],
    size='scriptsize') + L(
    ('Mean over the origins, Qwen3 tokeniser',
     ['about four tokens per value: three digits and a comma']),
    ('Chronos-2 in Chapter 10 read 2,048 values',
     ['LLMTime sees less than half of that history on hourly series'])), 'small')

chart('LLMTime forecast of the Romanian load', 'aits_ch12_lt_example', 'AITS_ch12_llmtime', [
    ('Origin @{lt.ex.date}, 24 hours ahead',
     ['Qwen3-8B Base, @{lt.ex.nctx} values of history in @{lt.ex.ntok} tokens'])],
    h='0.62\\textheight')

interp('the example', [
    ('The samples reproduce the daily shape',
     ['the morning ramp and the evening peak of the history']),
    ('They disagree on the level',
     ['the spread across samples is the forecast uncertainty']),
    ('This origin: MASE @{lt.ex.q8} for LLMTime',
     ['Chronos-2 with the same history: @{lt.ex.c2}',
      'the origin with the median LLMTime error'])])

F('Scores on the seven series', table(
    'lrrrrrr', '& \\multicolumn{2}{c}{\\textbf{AutoETS}} & \\multicolumn{2}{c}{\\textbf{Chronos-2}} & \\multicolumn{2}{c}{\\textbf{LLMTime 8B}} \\\\ \\textbf{Series} & MASE & WQL & MASE & WQL & MASE & WQL',
    [f'{SHORT[s]} & @{{lt.{s}.ets.mase}} & @{{lt.{s}.ets.wql}} & @{{lt.{s}.c2.mase}} & @{{lt.{s}.c2.wql}} & @{{lt.{s}.q8.mase}} & @{{lt.{s}.q8.wql}}'
     for s in SER],
    size='scriptsize') + L(
    ('Chronos-2 with the history LLMTime could read',
     ['LLMTime 8B: Qwen3-8B Base, 20 samples per origin'])), 'small')

F('Tests against Chronos-2', table(
    'lrrr', '\\textbf{Series} & \\textbf{DM statistic} & \\textbf{$p$-value} & \\textbf{Lower MASE}',
    [f'{SHORT[s]} & @{{ltdm.{s}.q8.c2.t}} & @{{ltdm.{s}.q8.c2.p}} & ' +
     ('LLMTime' if LT and 'q8' in LT['R'][s] and LT['R'][s]['q8']['mase'] < LT['R'][s]['c2']['mase'] else 'Chronos-2')
     for s in SER],
    size='scriptsize') + L(
    ('Loss differential per origin',
     [Eq(r'd_o = \mathrm{MASE}^{\mathrm{LLMTime}}_o - \mathrm{MASE}^{\mathrm{Chronos\text{-}2}}_o,\qquad H_0:\ \mathbb{E}[d_o] = 0'),
      'HLN-corrected DM statistic (\\refHLN), lags for overlapping windows']),
    ('Negative statistic: LLMTime has the lower error', [])), 'footnotesize')

interp('the tests', [
    ('Against Chronos-2 with the same history',
     ['LLMTime lower MASE on @{lt.n_q8_better_c2} of 7 series',
      'significantly worse at 5\\% on @{lt.n_q8_sig_worse_c2}, better on @{lt.n_q8_sig_better_c2}']),
    ('Against the simple baselines',
     ['lower MASE than the seasonal naive on @{lt.n_q8_better_snaive} of 7 series',
      'lower than AutoETS on @{lt.n_q8_better_ets} of 7 series']),
    ('Not significant is not equal',
     ['a large $p$-value says only that the test cannot separate the two'])])

chart('Size of the language model', 'aits_ch12_lt_size', 'AITS_ch12_llmtime', [
    ('Qwen3 base models of 1.7, 4 and 8 billion',
     ['left: relative WQL', 'right: NLL per value relative to the 1.7B model'])],
    h='0.62\\textheight')

interp('the size effect', [
    ('Relative WQL by size',
     ['1.7B: @{lt.q17.wql}, 4B: @{lt.q4.wql}, 8B: @{lt.q8.wql}',
      'log--log slope @{lt.slope.wql}: factor @{lt.slope.wql.f} per tenfold size']),
    ('\\refGruver: larger LLMs forecast better',
     ['their likelihood improved with the size of the GPT-3 and LLaMA models']),
    ('Three sizes are a short curve',
     ['a slope from three points is a description, not a law (Chapter 11)'])])

chart('Time and accuracy', 'aits_ch12_lt_cost', 'AITS_ch12_llmtime', [
    ('Seconds per forecast on one laptop',
     ['LLMTime: 20 samples on the graphics processor',
      'Chronos-2 and the statistical models on four processor threads'])],
    h='0.62\\textheight')

interp('the cost', [
    ('LLMTime 8B: @{lt.q8.secs} s per forecast',
     ['Chronos-2 with the same history: @{lt.c2.secs} s',
      'a ratio of about @{lt.ratio} to one']),
    ('The cost grows with the history',
     ['every value is four tokens, and 20 samples are drawn']),
    ('For a forecasting service',
     ['the pretrained time series model is cheaper and more accurate here'])])

F('Explanations for the accuracy of digit forecasts', L(
    ('\\refGruver: an argument from compression',
     ['LLMs prefer simple continuations: repetition, trends, seasonality',
      'a bias towards low-complexity sequences, as in many series']),
    ('What the model cannot know',
     ['the units, the calendar, the meaning of the series',
      'the string carries values only, no time stamps']),
    ('Alignment hurts calibration',
     ['\\refGruver: instruction tuning worsened the calibration of GPT-4',
      'LLMTime uses base models, as here'])), 'small')

qa([('LLMTime and a pretrained forecaster',
     ['Chronos-2 also turns values into tokens (Chapter 10).',
      'What is the essential difference to LLMTime?'])],
   [('The training corpus',
     ['Chronos-2 was trained on time series with a forecasting loss',
      'Qwen3 was trained on text: series are a small part of it']),
    ('The tokens',
     ['Chronos-2: one token per patch of values',
      'LLMTime: about four tokens per value, so less history fits'])])

recap('LLMTime', [
    ('Scale, write digits, sample, decode', []),
    ('The likelihood comes from digit probabilities', []),
    ('Open LLMs trail Chronos-2 on these series', []),
    ('Slower by orders of magnitude', [])])

# =============================================================================
# 3. PROMPTCAST
# =============================================================================
D.section('PromptCast: forecasts from text prompts')

F('PromptCast', L(
    ('\\refXue: forecasting as question answering',
     ['the history and the question are written as sentences',
      'a language model answers with the next value as text']),
    ('A template of the paper',
     ['input: "From day 1 to day 15, the city had [values] visitors."',
      'question: "How many visitors will the city have on day 16?"',
      'output: "The city will have [value] visitors on day 16."']),
    ('Training',
     ['language models fine-tuned on the prompts of a benchmark']),
    ('Data set PISA', ['weather, electricity and human mobility series'])), 'small')

F('Comparison of LLMTime and PromptCast', table(
    TB + 'p{2.6cm}' + TB + 'p{4.0cm}' + TB + 'p{4.0cm}',
    '& \\textbf{LLMTime} & \\textbf{PromptCast}',
    ['Input & digits and separators & sentences with numbers',
     'Model & base LLM, zero-shot & fine-tuned LLM',
     'Output & a sample of paths & one value per question',
     'Context & none beyond the values & units and entity names'],
    size='scriptsize') + L(
    ('A sentence can carry context',
     ['the name of the series, its unit, a date: the idea of Section 5']),
    ('A sentence costs tokens',
     ['fewer values fit in the same window'])), 'small')

recap('PromptCast', [
    ('Sentences instead of digit strings', []),
    ('Fine-tuned, one value per question', []),
    ('Next: the LLM inside a trained model', [])])


# ---- One Fits All and the ablations
OF = g('ofa')
OFA_M = ['ori', 'removeLLM', 'llm2attn', 'llm2trsf']
OFA_N = {'ori': 'OFA (frozen GPT-2)', 'removeLLM': 'Without the LLM', 'llm2attn': 'LLM to attention',
         'llm2trsf': 'LLM to Transformer'}
HS = [96, 192, 336, 720]
if OF:
    for k, r in OF['R'].items():
        P(f'ofa.{k}.mse', r['mse'], 3)
        P(f'ofa.{k}.mae', r['mae'], 3)
        P(f'ofa.{k}.sd', r['mse_sd'], 3)
        V.int(f'ofa.{k}.seeds', r['n_seeds'])
        P(f'ofa.{k}.params', r['n_params'] / 1e6, 1 if r['n_params'] > 1e6 else 2)
        P(f'ofa.{k}.train', r['n_train'] / 1e6, 2)
        P(f'ofa.{k}.epoch', r['secs_epoch'], 0 if r['secs_epoch'] > 10 else 1)
        P(f'ofa.{k}.epochs', r['epochs'], 1)
    for k, r in OF['dm'].items():
        P(f'ofadm.{k}.t', r['hln'], 2, sign=True)
        pv(f'ofadm.{k}.p', r['p'])
    for m, r in OF.get('avg', {}).items():
        P(f'ofa.avg.{m}.mse', r['mse'], 3)
        P(f'ofa.avg.{m}.mae', r['mae'], 3)
    for f in ('n_abl_better', 'n_abl', 'n_abl_sig_better', 'n_abl_sig_worse'):
        if f in OF:
            V.int(f'ofa.{f}', OF[f])
    for k, d in OF['ref'].items():
        for H, v in d.items():
            P(f'ofa.ref.{k}.{H}', v, 3)
    for m, d in OF.get('pub', {}).items():
        P(f'ofa.pub.avg.{m}', sum(v['mse'] for v in d.values()) / len(d), 3)
        for H, v in d.items():
            P(f'ofa.pub.{m}.{H}.mse', v['mse'], 3)
            P(f'ofa.pub.{m}.{H}.mae', v['mae'], 3)
    if 'ori_96' in OF['R'] and 'removeLLM_96' in OF['R']:
        P('ofa.ratio.params', OF['R']['ori_96']['n_params'] / OF['R']['removeLLM_96']['n_params'], 0)
        P('ofa.ratio.secs', OF['R']['ori_96']['secs_epoch'] / OF['R']['removeLLM_96']['secs_epoch'], 0)


def ofa_row(m):
    return OFA_N[m] + ' & ' + ' & '.join(f'@{{ofa.{m}_{H}.mse}}' for H in HS)


def ofa_win(H):
    if not OF or f'ori_{H}' not in OF['R']:
        return ''
    best = min(OFA_M, key=lambda m: OF['R'].get(f'{m}_{H}', {'mse': 9})['mse'])
    return OFA_N[best]


# ---- Context: calendar text for the Romanian load
CX = g('ctx')
GRP = {'H': 'public holidays', 'O': 'observances', 'N': 'ordinary days'}
CTXN = {'snaive': 'Seasonal naive (previous day)', 'U8': 'Chronos-2, load only', 'F8': 'Chronos-2 + calendar flag',
        'P8': 'Chronos-2 + flag of the planner', 'R8': 'Chronos-2 + flag, planner with reasoning',
        'notext': 'Qwen3-8B direct, no text', 'text': 'Qwen3-8B direct, with the text',
        'C3U': 'Chronos-3, no text', 'C3T': 'Chronos-3 + text, Qwen3-8B translator',
        'U2': 'Chronos-2, load only (2,048 h)', 'F2': 'Chronos-2 + flag (2,048 h)'}
if CX:
    for grp, n in CX['n'].items():
        V.int(f'ctx.n.{grp}', n)
    V.raw('ctx.first', date(CX['first']))
    V.raw('ctx.last', date(CX['last']))
    for k, d in CX['R'].items():
        for grp, r in d.items():
            P(f'ctx.{k}.{grp}.mae', r['mae'], 0)
            P(f'ctx.{k}.{grp}.mase', r['mase'], 3)
    for k, r in CX['dm'].items():
        k = k.replace('|', '.')
        if r['hln'] != r['hln']:                       # identical forecasts on every day: no test
            V.raw(f'ctxdm.{k}.t', 'identical')
            continue
        P(f'ctxdm.{k}.t', r['hln'], 2, sign=True)
        pv(f'ctxdm.{k}.p', r['p'])
    for mode, d in CX.get('plan', {}).items():
        for grp in GRP:
            P(f'plan.{mode}.{grp}.acc', 100 * d[grp]['acc'], 0)
            V.int(f'plan.{mode}.{grp}.wrong', d[grp]['n_wrong'])
            V.int(f'plan.{mode}.{grp}.fail', d[grp]['n_fail'])
        P(f'plan.{mode}.secs', d['secs'], 1)
        V.raw(f'plan.{mode}.ntok', fmt_int(d['ntok']))
        V.int(f'plan.{mode}.nwrong', len(d['wrong']))
    if 'direct_secs' in CX:
        P('ctx.direct.secs', CX['direct_secs'], 1)
    if 'c2_secs' in CX:
        P('ctx.c2.secs', CX['c2_secs'], 2)
    EXC = CX.get('example')
    if EXC:
        V.raw('ctx.ex.date', date(EXC['date']))
        V.raw('ctx.ex.name', EXC['text'].split(': ', 1)[-1])
        for k in ('U8', 'F8', 'text', 'notext', 'C3U', 'C3T'):
            if f'mae_{k}' in EXC:
                P(f'ctx.ex.{k}', EXC[f'mae_{k}'], 0)
    C3 = CX.get('c3')
    if C3:
        V.int('c3.fail', C3['n_fail'])
        V.int('c3.items', C3['n_items'])
        P('c3.secs', C3['secs_trans'], 0)
        V.raw('c3.nin', fmt_int(C3['n_in']))
        P('c3.nout', C3['n_out'], 0)
        for grp in GRP:
            V.int(f'c3.nst.{grp}', C3['n_stmt'][grp])
        V.int('c3.nseas', C3['types'].get('seasonality', 0))
        V.int('c3.nall', sum(C3['types'].values()))
        V.raw('c3.types', ', '.join(f'{k.replace("_", " ")} ({v})' for k, v in
                                    sorted(C3['types'].items(), key=lambda kv: -kv[1])))
        if C3.get('example_H'):
            d, sts = C3['example_H']
            V.raw('c3.ex.date', date(d))
            V.raw('c3.ex.type', sts[0][0].replace('_', ' '))
            sent = sts[0][1].replace('%', '\\%').replace('_', '\\_').replace('&', '\\&')
            parts, lines = sent.split(', '), ['']
            for q in parts:                                # two lines of at most about 75 characters
                lines[-1:] = [lines[-1] + ', ' + q] if lines[-1] and len(lines[-1]) + len(q) < 72 else \
                    ([lines[-1] + ',', q] if lines[-1] else [q])
            V.raw('c3.ex.sent1', lines[0])
            V.raw('c3.ex.sent2', ' '.join(lines[1:]))
            V.raw('c3.ex.steps', f'{sts[0][2][0][0]} to {sts[0][2][0][1]}' if sts[0][2] else 'none')
    if 'C3T' in CX['R'] and 'C3U' in CX['R']:
        for grp in GRP:
            P(f'c3.gain.{grp}', 100 * (CX['R']['C3T'][grp]['mae'] / CX['R']['C3U'][grp]['mae'] - 1), 1, sign=True)
    if 'F8' in CX['R'] and 'U8' in CX['R']:
        for grp in GRP:
            P(f'ctx.gain.{grp}', 100 * (1 - CX['R']['F8'][grp]['mae'] / CX['R']['U8'][grp]['mae']), 1)


def ctx_row(k):
    if not CX or k not in CX['R']:
        return None
    return CTXN[k] + ' & ' + ' & '.join(f'@{{ctx.{k}.{grp}.mae}}' for grp in GRP)


def ctx_dm_row(a, b, label):
    if not CX or f'{a}|{b}|H' not in CX['dm']:
        return None
    return label + ' & ' + ' & '.join(
        f'@{{ctxdm.{a}.{b}.{grp}.t}}' if CX['dm'][f'{a}|{b}|{grp}']['hln'] != CX['dm'][f'{a}|{b}|{grp}']['hln']
        else f'@{{ctxdm.{a}.{b}.{grp}.t}} (@{{ctxdm.{a}.{b}.{grp}.p}})' for grp in GRP)


# ---- The agent
AG = g('agent')
AGN = {'snaive': 'seasonal naive', 'ets': 'AutoETS', 'theta': 'AutoTheta', 'chronos2': 'Chronos-2', None: 'none'}
if AG:
    for r, v in AG['gm'].items():
        P(f'ag.gm.{r}', v, 3)
    for s, d in AG['series'].items():
        for k, v in d['test'].items():
            P(f'ag.{s}.test.{k}', v, 3)
        for k, v in d['val'].items():
            P(f'ag.{s}.val.{k}', v, 3)
        V.raw(f'ag.{s}.valbest', AGN[d['val_best']])
        V.raw(f'ag.{s}.testbest', AGN[d['test_best']])
        for mode in ('nothink', 'think'):
            if f'agent_{mode}' in d:
                V.raw(f'ag.{s}.{mode}', AGN[d[f'agent_{mode}']])
                V.int(f'ag.{s}.{mode}.nbt', d[f'nbt_{mode}'])
                P(f'ag.{s}.{mode}.secs', d[f'secs_{mode}'], 0)
    for mode in ('nothink', 'think'):
        if f'agent_{mode}' in AG['gm']:
            ss = [s for s in SER if f'agent_{mode}' in AG['series'][s]]
            V.int(f'ag.{mode}.nval', sum(AG['series'][s][f'agent_{mode}'] == AG['series'][s]['val_best'] for s in ss))
            V.int(f'ag.{mode}.ntest', sum(AG['series'][s][f'agent_{mode}'] == AG['series'][s]['test_best'] for s in ss))
            V.int(f'ag.{mode}.nc2', sum(AG['series'][s][f'agent_{mode}'] == 'chronos2' for s in ss))
            P(f'ag.{mode}.secs', sum(AG['series'][s][f'secs_{mode}'] for s in ss) / len(ss), 0)
            V.int(f'ag.{mode}.nbt', sum(AG['series'][s][f'nbt_{mode}'] for s in ss))
            V.int(f'ag.{mode}.nzero', sum(AG['series'][s][f'nbt_{mode}'] == 0 for s in ss))
    V.int('ag.nvaltest', sum(AG['series'][s]['val_best'] == AG['series'][s]['test_best'] for s in SER))

# ---- Seminar Part A numbers reused in the lecture (One Fits All parameter count)
A4 = SM['A'].get('A4')
if A4:
    V.raw('pa.block', fmt_int(A4['block']))
    V.raw('pa.frozen', fmt_int(A4['frozen']))
    V.raw('pa.trained', fmt_int(A4['trained']))
    V.raw('pa.out', fmt_int(A4['out']))

# =============================================================================
# 4. REPROGRAMMING AND THE ABLATION CRITIQUE
# =============================================================================
D.section('Reprogramming a frozen language model')

F('The LLM as a frozen backbone', L(
    ('A different use of the weights',
     ['the series never becomes text', 'patches are embedded into the space of the LLM']),
    ('Trainable parts around a frozen body',
     ['an input layer: patches to vectors of width $d$',
      'an output head: hidden states to the forecast']),
    ('The hope',
     ['sequence knowledge of the LLM transfers to time series',
      'few trained weights: good with little data']),
    ('Two models of 2023--2024', ['One Fits All (OFA) and Time-LLM'])), 'small')

F('One Fits All (OFA)', L(
    ('\\refZhouO, NeurIPS 2023, also called GPT4TS',
     ['the first six blocks of GPT-2 (\\refRadford), width $d = 768$']),
    ('Forward pass of one channel',
     [Eq(r'\tilde x = \frac{x - \mu}{\sigma},\qquad \mathbf{e}_p = W_{\mathrm{in}}\, \tilde x_{(p-1)S+1 : (p-1)S+P} + \mathbf{w}^{\mathrm{pos}}_p,\qquad \mathbf{h} = \mathrm{GPT2}_{1:6}(\mathbf{e}_{1:N})'),
      '$\\mu, \\sigma$: mean and standard deviation of the context window',
      'patch length $P = 16$, stride $S = 8$, $N = 42$ patches of a context of 336']),
    ('Forecast and training',
     [Eq(r'\hat x_{T+1:T+H} = \sigma\, W_{\mathrm{out}}\, \mathrm{vec}(\mathbf{h}) + \mu'),
      'trained: $W_{\\mathrm{in}}$, $W_{\\mathrm{out}}$, positions $\\mathbf{w}^{\\mathrm{pos}}$, layer norms',
      'frozen: attention and feed-forward weights of GPT-2'])), 'footnotesize')

F('Parameters of One Fits All', L(
    ('One GPT-2 block has @{pa.block} weights',
     ['attention $4d^2 + 4d$, feed-forward $8d^2 + 5d$, two layer norms $4d$']),
    ('Frozen and trained for $H = 96$',
     ['frozen: @{pa.frozen}, six blocks and the token embeddings',
      'trained: @{pa.trained}, of which the head has @{pa.out}']),
    ('The head dominates the trained part',
     [Eq(r'|W_{\mathrm{out}}| = N d H + H = 42 \cdot 768 \cdot 96 + 96'),
      'the same head appears in PatchTST (Chapter 8)'])), 'small')

F('Time-LLM: reprogramming with text prototypes', L(
    ('\\refJin, ICLR 2024: a frozen LLaMA-7B',
     ['patch embeddings are mapped to text prototypes, a prompt is added']),
    ('Reprogramming by cross-attention',
     [Eq(r'\mathbf{Z} = \mathrm{softmax}\!\left(\frac{(\mathbf{E} W_Q)(\mathbf{E}^{\prime} W_K)^\top}{\sqrt{d_k}}\right) \mathbf{E}^{\prime} W_V,\qquad \mathbf{E}^{\prime} = A\, \mathbf{E}_{\mathrm{vocab}}'),
      '$\\mathbf{E}$: patch embeddings, $\\mathbf{E}_{\\mathrm{vocab}}$: the word embeddings of the LLM',
      '$A$: learned weights that form $V^{\\prime} \\ll |\\mathcal{V}|$ prototypes from words']),
    ('Prompt as prefix',
     ['a text with the domain, the task and statistics of the input',
      'the prompt tokens precede the reprogrammed patches'])), 'footnotesize')

F('Reprogramming attention by hand', L(
    ('One patch embedding and three prototypes, $d_k = 2$',
     ['query $\\mathbf{q} = (0.8, -0.4)$',
      'keys $(1, 0)$, $(0, 1)$, $(0.6, 0.6)$, values $(2, 0)$, $(0, 2)$, $(1, 1)$']),
    ('Scores, weights and output',
     [Eq(r'\mathbf{s} = K\mathbf{q}/\sqrt{2} = (@{pr.s0},\ @{pr.s1},\ @{pr.s2}),\qquad \boldsymbol{\alpha} = \mathrm{softmax}(\mathbf{s}) = (@{pr.w0},\ @{pr.w1},\ @{pr.w2})'),
      'output $\\sum_j \\alpha_j \\mathbf{v}_j = $ (@{pr.o0}, @{pr.o1})']),
    ('Reading',
     ['the patch is described mostly by the first prototype',
      'the LLM then reads a mixture of word embeddings'])), 'small')

F('The reprogramming claim and the test of Tan et al. (2024)', L(
    ('The claim of reprogramming',
     ['the pretrained LLM carries knowledge useful for forecasting']),
    ('\\refTan, NeurIPS 2024: three ablations',
     ['remove the LLM: patch embedding straight to the head',
      'replace it by one self-attention layer, trained',
      'replace it by one Transformer block, trained']),
    ('Their finding on 13 data sets',
     ['the ablations matched or beat the LLM models in most cases',
      'at a fraction of the training and inference time']),
    ('Our test', ['OFA and the ablations on ETTh1, with our protocol'])), 'small')

F('Ablations of Tan et al. (2024)', L(
    ('Without the LLM',
     [Eq(r'\hat x = \sigma\, W_{\mathrm{out}}\, \mathrm{vec}(\mathbf{e}_{1:N}) + \mu')]),
    ('LLM replaced by one attention layer',
     [Eq(r'\mathbf{h} = \mathrm{LN}\big(\mathbf{e} + \mathrm{MHA}(\mathbf{e}, \mathbf{e}, \mathbf{e})\big)'),
      'eight heads, trained from scratch']),
    ('LLM replaced by one Transformer block',
     [Eq(r'\mathbf{h}^\prime = \mathrm{LN}\big(\mathbf{e} + \mathrm{MHA}(\mathbf{e})\big),\qquad \mathbf{h} = \mathrm{LN}\big(\mathbf{h}^\prime + \mathrm{FFN}(\mathbf{h}^\prime)\big)'),
      '12 heads, a feed-forward network (FFN) of width 2,048, trained']),
    ('Everything else unchanged',
     ['same patches, head, normalisation, optimiser, epochs'])), 'footnotesize')

F('Protocol of the replication', L(
    ('ETTh1 as in Chapters 7--9',
     ['first 14,400 hours: 12 months training, 4 validation, 4 test',
      'standardised with training moments, all seven channels, MSE loss']),
    ('Settings of the code of \\refTan',
     ['context 336, batch 256, at most 10 epochs, early stopping after 3',
      'Adam, cosine schedule, learning rate $10^{-4}$ (OFA), $10^{-3}$ (ablations)']),
    ('Horizons and seeds',
     ['$H \\in \\{96, 192, 336, 720\\}$, three seeds each',
      'test MSE over every rolling window of the test period']),
    ('References from Chapters 8 and 9',
     ['DLinear and PatchTST on the same split'])), 'small')

chart('OFA and the ablations on ETTh1', 'aits_ch12_ofa_mse', 'AITS_ch12_ablation', [
    ('Test MSE by horizon, mean over three seeds',
     ['error bars: one standard deviation across seeds', 'markers: DLinear and PatchTST of Chapters 8--9'])],
    h='0.62\\textheight')

F('Test MSE of OFA and the ablations', table(
    'lrrrr', '\\textbf{Model} & $H = 96$ & $H = 192$ & $H = 336$ & $H = 720$',
    [ofa_row(m) for m in OFA_M] +
    ['DLinear (Chapter 9) & ' + ' & '.join(f'@{{ofa.ref.dlinear.{H}}}' for H in HS),
     'PatchTST (Chapter 8) & ' + ' & '.join(f'@{{ofa.ref.patchtst.{H}}}' for H in HS)],
    size='scriptsize') + L(
    ('Mean over three seeds, standardised ETTh1',
     ['lowest MSE at $H = 96$: ' + ofa_win(96), 'lowest MSE at $H = 720$: ' + ofa_win(720)])), 'small')

F('Tests of the ablations against OFA', table(
    'lrrrr', '\\textbf{Ablation} & $H = 96$ & $H = 192$ & $H = 336$ & $H = 720$',
    [OFA_N[m] + ' & ' + ' & '.join(f'@{{ofadm.{m}_{H}.t}}' for H in HS) for m in OFA_M[1:]],
    size='scriptsize') + L(
    ('HLN-corrected DM statistics',
     [Eq(r'd_w = \overline{\mathrm{SE}}^{\,\mathrm{ablation}}_w - \overline{\mathrm{SE}}^{\,\mathrm{OFA}}_w'),
      '$w$: test window, $\\overline{\\mathrm{SE}}$: squared error averaged over seeds and steps',
      'negative: the ablation has lower error, lags $H - 1$ for overlapping windows']),
    ('Count over the 12 comparisons',
     ['ablation lower MSE: @{ofa.n_abl_better} of @{ofa.n_abl}',
      'significantly lower: @{ofa.n_abl_sig_better}, significantly higher: @{ofa.n_abl_sig_worse}'])), 'footnotesize')

chart('Parameters and training time', 'aits_ch12_ofa_cost', 'AITS_ch12_ablation', [
    ('$H = 96$, one laptop, seconds per training epoch',
     ['left: all and trained parameters in millions', 'right: seconds per epoch'])],
    h='0.6\\textheight')

interp('the ablation study', [
    ('The LLM body adds weights and time',
     ['OFA: @{ofa.ori_96.params} million weights, @{ofa.ori_96.train} million trained',
      'without the LLM: @{ofa.removeLLM_96.params} million, @{ofa.ratio.secs} times faster per epoch']),
    ('Without the LLM: lower MSE at every horizon',
     ['mean over the horizons: @{ofa.avg.removeLLM.mse} against @{ofa.avg.ori.mse} for OFA',
      'significant at $H = 720$: DM @{ofadm.removeLLM_720.t}, $p$-value @{ofadm.removeLLM_720.p}']),
    ('Attention or a Transformer block: higher MSE',
     ['significantly higher in @{ofa.n_abl_sig_worse} of 8 comparisons, mean @{ofa.avg.llm2attn.mse} with attention',
      'Table 14 of the paper also ranks them behind OFA on ETTh1']),
    ('The main conclusion of \\refTan holds here',
     ['the pretrained language model is not what makes the forecast'])])

F('Replicated and published numbers', table(
    'lrrrr', '\\textbf{OFA, ETTh1, MSE} & $H = 96$ & $H = 192$ & $H = 336$ & $H = 720$',
    ['Ours: first 14,400 rows, 3 seeds & ' + ' & '.join(f'@{{ofa.ori_{H}.mse}}' for H in HS),
     '\\refTan, Table 14 & ' + ' & '.join(f'@{{ofa.pub.ori.{H}.mse}}' for H in HS),
     'Ours: without the LLM & ' + ' & '.join(f'@{{ofa.removeLLM_{H}.mse}}' for H in HS),
     '\\refTan: without the LLM & ' + ' & '.join(f'@{{ofa.pub.removeLLM.{H}.mse}}' for H in HS)],
    size='scriptsize') + L(
    ('Why the numbers differ',
     ['the paper uses the split of \\refZhouI on the full series',
      'our test period is the 12/4/4 split of Chapters 7--9',
      'three seeds here, five in \\refTan']),
    ('Published mean over the four horizons (Table 14)',
     ['OFA @{ofa.pub.avg.ori}, without the LLM @{ofa.pub.avg.removeLLM}'])), 'small')

qa([('OFA is better than DLinear on one horizon',
     ['Does this show that GPT-2 knows something about ETTh1?'])],
   [('No: compare with the ablation',
     ['not with another model: OFA and DLinear differ in many parts',
      'only the ablation changes the LLM alone']),
    ('The ablation is the controlled experiment',
     ['one factor changed, everything else fixed'])])

recap('reprogramming', [
    ('A frozen LLM between a patch layer and a head', []),
    ('Ablations remove or replace the LLM', []),
    ('Removing the LLM matches it, at far less cost', []),
    ('Next: text as context, not as backbone', [])])

# =============================================================================
# 5. CONTEXT-AIDED FORECASTING
# =============================================================================
D.section('Context-aided forecasting')

pframe('Information available only as text', [
    ('Some information exists only as text',
     ['a holiday next Thursday, a planned outage', 'a strike, a new regulation, a promotion']),
    ('Context-aided forecasting',
     [Eq(r'\hat F_{T+1:T+H} = f\big(x_{1:T},\ C\big)'),
      '$x_{1:T}$: the history, $C$: a text', '$\\hat F$: the forecast distribution']),
    ('Who can read $C$?',
     ['an LLM reads text', 'a time series model reads numbers'])],
    'newspapers', 'A stack of newspapers', h='0.40\\textheight')

F('Context is Key (CiK)', L(
    ('\\refWilliams, ICML 2025: a benchmark',
     ['71 tasks in which the text is needed for a good forecast',
      'real series with written context: future events, constraints, causes']),
    ('Score: a region-of-interest CRPS (RCRPS)',
     [Eq(r'\mathrm{RCRPS} = \alpha\left[\frac{1}{2|\mathcal{I}|}\sum_{t \in \mathcal{I}} \mathrm{CRPS}_t + \frac{1}{2|\mathcal{I}^c|}\sum_{t \notin \mathcal{I}} \mathrm{CRPS}_t + \beta\, \mathrm{CRPS}\big(v_C(\tilde X),\ 0\big)\right]'),
      '$\\mathcal{I}$: the steps the text is about, $\\mathcal{I}^c$: the other steps',
      '$v_C$: violation of the stated constraints, $\\beta = 10$, $\\alpha$: a scale of the task']),
    ('Finding', ['large LLMs with direct prompts used the text best'])), 'footnotesize')

F('Direct prompting of an LLM', L(
    ('A simple prompt did best in \\refWilliams',
     ['the history, the text and the request as one chat message',
      'the model writes the forecast as numbers in a fixed format']),
    ('Samples from repeated calls',
     [Eq(r'\hat x^{(s)}_{T+1:T+H} \sim p_\theta\big(\cdot \mid \text{prompt}(x_{1:T}, C)\big),\qquad s = 1, \dots, S'),
      'quantiles over the samples, as with LLMTime']),
    ('The best results came from large models',
     ['Llama-3.1-405B, GPT-4o: far beyond a laptop',
      'here: Qwen3-8B, a test of what a small model does'])), 'small')

F('The modality gap', L(
    ('Two kinds of skill in one forecast',
     ['reading the text: what does "public holiday" imply?',
      'continuing the numbers: level, daily cycle, noise']),
    ('An LLM has the first, a TSFM the second',
     ['a time series foundation model (TSFM) cannot read the text',
      'an LLM writes numbers worse than a TSFM (Section 2)']),
    ('Three ways to bridge it',
     ['an LLM writes the forecast with the text: direct prompting',
      'text turned into covariates of a TSFM: a planner (Section 8)',
      'a model trained on both: Sections 6 and 7'])), 'small')

pframe('Case study: calendar text for the Romanian load', [
    ('Romanian hourly load, 24 hours from midnight',
     ['@{ctx.first} to @{ctx.last}, weekdays only']),
    ('Three groups of days',
     ['@{ctx.n.H} public holidays (non-working days)',
      '@{ctx.n.O} national observances (working days)',
      '@{ctx.n.N} ordinary weekdays as controls']),
    ('The text: one calendar line per day',
     ['"Thursday 1 May 2025: Labour Day"'])],
    'parade', 'National Day parade, Bucharest', h='0.30\\textheight')

F('The calendar text', L(
    ('Public holidays: Labour Code, art.\\ 139',
     ['the days the law makes non-working, through the holidays package']),
    ('Observances: working days with a name',
     ['Heroes\' Day, Day of the Romanian Language, Constitution Day',
      'list of \\refWikiRO, a revision of 16 October 2025']),
    ('Why observances matter',
     ['a name in the calendar does not mean a day off',
      'a reader must tell a holiday from an observance']),
    ('All known before the issue time',
     ['the calendar is fixed years ahead'])), 'small')

F('Forecasters of the context study', table(
    TB + 'p{4.2cm}' + TB + 'p{3.6cm}' + TB + 'p{3.4cm}',
    '\\textbf{Forecaster} & \\textbf{Reads} & \\textbf{Role}',
    ['Seasonal naive (previous day) & the load & floor',
     'Chronos-2, load only & the load & no context',
     'Chronos-2 + calendar flag & load, true flag & ideal parser',
     'Chronos-2 + flag of the planner & load, flag from the LLM & LLM as parser',
     'same, planner with reasoning & load, flag from the LLM & effect of reasoning',
     'Qwen3-8B direct, no text & the last 168 hours & LLM as forecaster',
     'Qwen3-8B direct, with the text & the last 168 hours and text & direct prompting',
     'Chronos-3, no text / with text & load; statements from the LLM & text steering (Section 6)'],
    size='scriptsize') + L(
    ('Chronos-2 reads 8,192 hours of history',
     ['almost a year: earlier holidays are in the context', 'the version with 2,048 hours is in the Quantlet'])), 'small')

chart('Errors by group of days', 'aits_ch12_ctx_mae', 'AITS_ch12_context', [
    ('Mean absolute error (MW) of the median, 24 hours',
     ['@{ctx.n.H} holidays, @{ctx.n.O} observances, @{ctx.n.N} ordinary weekdays'])],
    h='0.62\\textheight')

F('Mean absolute error (MW)', table(
    'lrrr', '\\textbf{Forecaster} & \\textbf{Holidays} & \\textbf{Observances} & \\textbf{Ordinary}',
    [r for r in (ctx_row(k) for k in ('snaive', 'U8', 'F8', 'P8', 'R8', 'C3U', 'C3T', 'notext', 'text')) if r],
    size='scriptsize') + L(
    ('MAE of the median over 24 hours, mean over days',
     ['the calendar flag cuts the holiday MAE by @{ctx.gain.H}\\%',
      'reduction on observances @{ctx.gain.O}\\%, on ordinary days @{ctx.gain.N}\\%'])), 'small')

F('Tests of the context gain', table(
    'lrrr', '\\textbf{Comparison} & \\textbf{Holidays} & \\textbf{Observances} & \\textbf{Ordinary}',
    [r for r in (ctx_dm_row('F8', 'U8', 'flag vs load only'), ctx_dm_row('P8', 'F8', 'planner vs true flag'),
                 ctx_dm_row('text', 'notext', 'direct: text vs no text'),
                 ctx_dm_row('text', 'F8', 'direct with text vs flag'),
                 ctx_dm_row('C3T', 'C3U', 'Chronos-3: text vs no text')) if r],
    size='scriptsize') + L(
    ('HLN-corrected DM statistic',
     ['$p$-value in brackets']),
    ('Loss differential per day',
     [Eq(r'd_i = \frac{\mathrm{MAE}^{A}_i - \mathrm{MAE}^{B}_i}{\mathrm{scale}_i}'),
      '$i$: day, scale: in-sample MAE of the seasonal naive (MASE units)',
      'days are separate 24-hour windows: no overlap, lag zero'])), 'footnotesize')

chart('Forecasts for a public holiday', 'aits_ch12_ctx_day', 'AITS_ch12_context', [
    ('@{ctx.ex.date}: @{ctx.ex.name}',
     ['the holiday with the median gain from the calendar flag'])],
    h='0.62\\textheight')

interp('the holiday case', [
    ('Without the text, both models expect a weekday',
     ['MAE @{ctx.ex.U8} MW for Chronos-2 with the load only']),
    ('With the flag, Chronos-2 lowers the level',
     ['MAE @{ctx.ex.F8} MW: the covariate carries the calendar']),
    ('The LLM with the text',
     ['MAE @{ctx.ex.text} MW, without the text @{ctx.ex.notext} MW',
      'the text barely changes its forecast'])])

interp('the context study', [
    ('The text matters where it says something',
     ['large gains on holidays, none on ordinary days']),
    ('Reading the calendar is not trivial',
     ['Qwen3-8B flags almost every named observance as a day off',
      'Section 8 scores it as a parser']),
    ('But it should not write the numbers',
     ['direct forecasts with text trail Chronos-2 with the flag',
      'the modality gap: parse with the LLM, forecast with the TSFM'])])

qa([('Observances carry a name in the calendar',
     ['A model flags every named day as a holiday.',
      'What happens to its forecast of Constitution Day?'])],
   [('It lowers the load on a working day',
     ['the error rises against a model without the text',
      'context helps only if it is read correctly']),
    ('So the planner must be scored as a parser',
     ['share of correct flags on holidays and on observances'])])

recap('context-aided forecasting', [
    ('Some information exists only as text', []),
    ('CiK: a benchmark that needs the text', []),
    ('Calendar text helps on holidays only', []),
    ('LLM parses, the TSFM forecasts', [])])


# =============================================================================
# 6. TEXT-STEERED FOUNDATION MODELS
# =============================================================================
D.section('Text-steered foundation models')

F('Text inputs of time series models', L(
    ('The reverse of reprogramming',
     ['a time series model stays in charge of the numbers',
      'text enters as a few extra tokens that steer the forecast']),
    ('Two designs of 2026',
     ['Chronos-3: templated statements through a frozen text encoder',
      'STRIDE: the reasoning of a small LLM as a prefix token']),
    ('Both keep the strength of a TSFM',
     ['the daily shape and the noise come from the series model'])), 'small')

pframe('Chronos-3: steering with text', [
    ('\\refAmazonBlog, \\refAmazonCard',
     ['Apache 2.0, five sizes, no paper yet']),
    ('Training data with text by construction',
     ['synthetic events: spikes, level shifts, trends',
      'each event described by a text template']),
    ('A restricted vocabulary of statements',
     ['11 types: spike, jump, level shift, seasonality, censor, \\dots'])],
    'amazon', 'The Spheres, Amazon headquarters, Seattle', h='0.40\\textheight')

F('Chronos-3: text conditioning', L(
    ('An LLM translates free text into statements',
     ['"public holiday on Thursday" $\\to$ a level shift on the steps of that day',
      'the translator is outside the checkpoint: any LLM can be used']),
    ('Statements become prefix tokens',
     [Eq(r'\mathbf{t}_j = W_{\mathrm{p}}\, \mathrm{Enc}(\text{statement}_j),\qquad \text{input} = (\mathbf{t}_1, \dots, \mathbf{t}_J,\ \mathbf{e}_1, \dots, \mathbf{e}_N)'),
      '$\\mathrm{Enc}$: frozen Qwen3-Embedding-0.6B, $W_{\\mathrm{p}}$: a learned projection',
      '$\\mathbf{e}_p$: the patch tokens of the series']),
    ('Event markers on the steps',
     ['a binary row marks the steps each statement is about'])), 'footnotesize')

F('Chronos-3: published results', L(
    ('fev-text benchmark of the blog',
     ['text context reduces the forecast error by about 30\\% on average']),
    ('LLM as translator, against LLM as forecaster',
     ['skill score 59.1 with a translator', '62.1 when the LLM revises the forecast, 61.7 when it writes it',
      'about 12 times faster and 98\\% cheaper with the translator']),
    ('Source: one blog post of the developer',
     ['no peer-reviewed paper, no independent replication yet'])), 'small')

F('STRIDE: reasoning as a prefix token', L(
    ('\\refAhamed (2026)',
     ['a large LLM writes reasoning about a series: trend, events, regime',
      'a small LLM (Gemma-3-4B) is distilled to write it, with LoRA']),
    ('Fusion with the TSFM',
     [Eq(r'\mathbf{e}_R = \mathbf{h}_R\, W_{\mathrm{proj}},\qquad E_{\mathrm{fused}} = \big(\mathbf{e}_R,\ \mathbf{e}_1, \dots, \mathbf{e}_N\big)'),
      '$\\mathbf{h}_R$: mean-pooled hidden state of the small LLM',
      'prefix of Chronos-2, trained with a cross-entropy and a quantile loss']),
    ('Result on GIFT-Eval',
     ['MASE 0.674 against 0.698 for Chronos-2 alone (the paper, Fig.\\ 4)'])), 'footnotesize')

F('Chronos-3 steered by calendar text', L(
    ('Our test on the Romanian load (Section 5)',
     ['Chronos-3 base, 8,192 hours of context, with and without text',
      'the calendar line of the target day as the free text']),
    ('Translator: Qwen3-8B instead of the Bedrock LLM',
     ['the prompts and tool of the package, one call per day',
      'about @{c3.nin} prompt tokens per call, @{c3.secs} s per day']),
    ('Output of the translator',
     ['days with a statement: holidays @{c3.nst.H} of @{ctx.n.H}, observances @{c3.nst.O} of @{ctx.n.O}',
      'ordinary days @{c3.nst.N} of @{ctx.n.N}, failed translations: @{c3.fail}']),
    ('Example, @{c3.ex.date}',
     ['@{c3.ex.type}: "@{c3.ex.sent1}', '@{c3.ex.sent2}"',
      'type of all statements: @{c3.types}'])), 'footnotesize')

F('Chronos-3 with text: errors', table(
    'lrrr', '\\textbf{Forecaster} & \\textbf{Holidays} & \\textbf{Observances} & \\textbf{Ordinary}',
    [r for r in (ctx_row(k) for k in ('U8', 'F8', 'C3U', 'C3T')) if r] +
    [r for r in (ctx_dm_row('C3T', 'C3U', 'DM: text vs no text'),) if r],
    size='scriptsize') + L(
    ('MAE in MW, DM with $p$-value in brackets',
     ['change of the holiday MAE with text: @{c3.gain.H}\\% (positive: higher error)',
      'on observances @{c3.gain.O}\\%, on ordinary days @{c3.gain.N}\\%']),
    ('A flag covariate as the reference',
     ['Chronos-2 with the calendar flag reads the same information',
      'holiday MAE @{ctx.F8.H.mae} MW, against @{ctx.C3T.H.mae} MW for Chronos-3 with text'])), 'small')

interp('Chronos-3 with text', [
    ('The translation decides the result',
     ['every statement describes a weekly cycle, none a lower level',
      'the text adds no significant change on any group of days']),
    ('The holiday stays unread',
     ['a level shift on the target day was the useful statement',
      'by default the package calls a larger hosted LLM'])])

recap('text-steered models', [
    ('Text as a few prefix tokens', []),
    ('Chronos-3: an LLM translates, a TSFM forecasts', []),
    ('STRIDE: distilled reasoning as one token', []),
    ('Both 2026, not yet peer-reviewed', [])])

# =============================================================================
# 7. TIME-SERIES LANGUAGE MODELS
# =============================================================================
D.section('Time-series language models')

F('Language models with time-series inputs', L(
    ('A time-series language model (TSLM)',
     ['an LLM with an encoder for series: patches become tokens',
      'the answer is text: a description, a diagnosis, a forecast']),
    ('Token sequence of a TSLM',
     [Eq(r'\big(w_1, \dots, w_a,\ \phi(\mathbf{x}_{1:P}), \dots, \phi(\mathbf{x}_{(N-1)P+1:NP}),\ w_{a+1}, \dots\big)'),
      '$w_i$: word tokens, $\\phi$: the series encoder, $P$: patch length']),
    ('Trained in two stages',
     ['alignment of $\\phi$ with the LLM, then fine-tuning on questions'])), 'small')

F('ChatTS', L(
    ('\\refXie, VLDB 2025',
     ['Qwen2.5-14B-Instruct with a series encoder',
      'a five-layer perceptron encodes each patch']),
    ('Fully synthetic training data',
     ['series generated from attributes: trend, period, noise, local events',
      'questions and answers generated from the same attributes']),
    ('Results reported',
     ['46.0\\% better on alignment and 25.8\\% on reasoning tasks',
      'against GPT-4o with text or images of the series']),
    ('Task', ['understanding and reasoning, not forecasting accuracy'])), 'small')

F('OpenTSLM', L(
    ('\\refLanger: medical text and series',
     ['Llama-3.2 and Gemma-3 backbones of 270 million to 3 billion',
      'soft-prompt tokens or gated cross-attention (Flamingo)']),
    ('OpenTSLM TeeMoE, \\refChenTee',
     ['three LoRA adapters over a frozen Qwen3.6-27B, mixed by a controller',
      'one adapter aggregates 13 pretrained forecasters']),
    ('A mixture of adapters',
     [Eq(r'\Delta W = \pi_1 \Delta W_1 + \pi_2 \Delta W_2 + \pi_3 \Delta W_3,\qquad \Delta W_k = B_k A_k'),
      '$\\pi_k$: weights of the controller, $B_k A_k$: low-rank update (\\refHu)'])), 'footnotesize')

F('PostTime: post-training over a TSFM', L(
    ('\\refLiuPT (2026)',
     ['Gemma-3-4B reads the context and the forecast of TimesFM-2.5',
      'it learns to revise, keep or ignore that forecast']),
    ('Fine-tuning, then reinforcement learning',
     ['supervised fine-tuning (SFT) on worked revisions', 'a reward computed from the realised values: verifiable',
      'GRPO, the algorithm of the next section']),
    ('The division of labour',
     ['the TSFM provides the prior forecast',
      'the LLM decides whether the text justifies a change'])), 'small')

qa([('A TSLM answers questions about a series well',
     ['Does this make it a better forecaster than Chronos-2?'])],
   [('Not by itself',
     ['describing a trend and forecasting its level are different tasks',
      '\\refMerrill: LLMs still struggle to reason about series zero-shot']),
    ('The test is the same as for any forecaster',
     ['rolling origins, scale-free scores, a strong baseline'])])

recap('time-series language models', [
    ('An LLM with a series encoder', []),
    ('ChatTS, OpenTSLM: reasoning about series', []),
    ('PostTime: the LLM revises a TSFM forecast', [])])

# =============================================================================
# 8. PLANNERS AND REASONING
# =============================================================================
D.section('The LLM as planner and reasoner')

pframe('Planning in artificial intelligence', [
    ('Newell and Simon, 1950s',
     ['problem solving as search over operators towards a goal']),
    ('An LLM planner does the same with words',
     ['it decomposes a request into calls of tools',
      'the tools do the computation: here, a forecaster']),
    ('For forecasting',
     ['the LLM reads text and sets inputs', 'the TSFM produces the numbers'])],
    'simon', 'Herbert Simon and Allen Newell, 1958', h='0.36\\textheight')

F('Tool calls', L(
    ('A tool is a function with a schema',
     ['name, description, typed arguments, written in JSON',
      'the model replies with a call instead of text']),
    ('LLMs can learn when to call a tool',
     ['\\refSchick']),
    ('Toolformer',
     ['learned calls to a calculator, a search engine, a calendar']),
    ('The loop of one call',
     [Eq(r'a = \arg\max_{a}\, p_\theta\big(a \mid \text{system}, \text{tools}, \text{request}\big),\qquad o = \mathrm{tool}(a)'),
      '$a$: the generated call, $o$: the result, given back to the model']),
    ('Why a planner helps a TSFM',
     ['the TSFM gets a clean covariate instead of raw text'])), 'small')

F('Chain of thought and reasoning models', L(
    ('Chain of thought (\\refWei)',
     ['the model writes intermediate steps, then the answer',
      'a prompt with worked examples elicits the steps']),
    ('Reasoning models',
     ['trained to write long reasoning before the answer',
      'Qwen3 switches between thinking and non-thinking modes (\\refQwen)']),
    ('Cost',
     ['many more generated tokens for every decision',
      'the case study measures the time and the accuracy'])), 'small')

F('Reinforcement learning with verifiable rewards', L(
    ('Group relative policy optimisation (GRPO)',
     ['\\refShao: $G$ answers per prompt, rewards compared within the group',
      Eq(r'\hat A_i = \frac{r_i - \mathrm{mean}(r_1, \dots, r_G)}{\mathrm{std}(r_1, \dots, r_G)}'),
      Eq(r'\mathcal{J}(\theta) = \mathbb{E}\Big[\tfrac{1}{G}\sum_{i=1}^{G} \min\big(\rho_i \hat A_i,\ \mathrm{clip}(\rho_i, 1 - \epsilon, 1 + \epsilon)\, \hat A_i\big)\Big] - \beta\, \mathrm{KL}\big(\pi_\theta \,\|\, \pi_{\mathrm{ref}}\big)'),
      '$r_i$: reward, $\\rho_i = \\pi_\\theta(o_i) / \\pi_{\\mathrm{old}}(o_i)$: probability ratio of answer $o_i$']),
    ('A forecast is verifiable',
     ['the reward is a score of the realised values, as in \\refGuo for mathematics'])), 'footnotesize')

F('RL-tuned forecasters of 2025--2026', table(
    TB + 'p{2.4cm}' + TB + 'p{3.4cm}' + TB + 'p{5.4cm}',
    '\\textbf{Model} & \\textbf{Base LLM} & \\textbf{Training and role}',
    ['Time-R1 & Qwen2.5-7B-Instruct & fine-tuning, then RL with a forecast reward (\\refZhouR)',
     'PostTime & Gemma-3-4B & SFT, then GRPO, revises TimesFM-2.5 (\\refLiuPT)',
     'CastFlow & Qwen3-4B & SFT, then GRPO, refines an ensemble prior (\\refPan)'],
    size='scriptsize') + L(
    ('Common pattern',
     ['a small LLM, a reward from realised values, a TSFM or ensemble as prior']),
    ('Open question',
     ['gains reported by the authors, few independent tests so far'])), 'small')


#=============================================================================
# 8. CASE STUDY: THE LLM AS PLANNER
#=============================================================================
F('Case study: the LLM as planner', L(
    ('The planner reads the calendar line only',
     ['Qwen3-8B, instruction-tuned, one tool: forecast\\_load',
      'argument non\\_working\\_day: true or false']),
    ('The tool runs Chronos-2',
     ['the flag becomes the covariate over the 24 hours',
      'the same call as the ideal parser, with the flag of the LLM']),
    ('Two modes of Qwen3',
     ['without reasoning: the tool call comes at once',
      'with reasoning: a thinking block first, then the call']),
    ('Scored as a parser and as a forecaster',
     ['share of correct flags', 'MAE of the resulting forecast'])), 'small')

F('The forecasting tool and a single call', L(
    ('The tool, as the model sees it (JSON schema)',
     ['\\texttt{forecast\\_load(non\\_working\\_day: boolean)}',
      'description: true if the day is a public holiday, a non-working day']),
    ('Input and output',
     ['user: "Calendar entry: Monday 1 December 2025: National Day"',
      'model: \\texttt{\\{"name": "forecast\\_load", "arguments": \\{"non\\_working\\_day": true\\}\\}}']),
    ('Parsing',
     ['the call is read from the reply, the argument checked',
      'no valid call: counted as a failure, the flag set to false'])), 'small')

chart('Decisions of the planner', 'aits_ch12_plan', 'AITS_ch12_context', [
    ('Correct flags by group of days',
     ['right: seconds per decision', 'Qwen3-8B on the graphics processor of one laptop'])],
    h='0.6\\textheight')

interp('the planner', [
    ('Holidays: all flags correct in both modes',
     ['correct on @{plan.nothink.H.acc}\\% and @{plan.think.H.acc}\\%: MAE @{ctx.P8.H.mae} MW, as with the true flag']),
    ('Observances: almost all flagged as days off',
     ['correct on @{plan.nothink.O.acc}\\% without and @{plan.think.O.acc}\\% with reasoning',
      'MAE @{ctx.P8.O.mae} MW against @{ctx.F8.O.mae} MW with the true flag']),
    ('Reasoning adds new errors',
     ['@{plan.think.N.wrong} ordinary days flagged, @{plan.think.secs} s per decision',
      '@{plan.think.ntok} generated tokens per decision, against @{plan.nothink.ntok}'])])


qa([('The planner flags Constitution Day as a holiday',
     ['Who is responsible for the forecast error, the LLM or Chronos-2?'])],
   [('The planner: it set a wrong input',
     ['Chronos-2 forecast correctly given the flag it received',
      'score the two stages separately: flags, then forecasts']),
    ('Hence the ideal-parser baseline',
     ['Chronos-2 with the true flag isolates the error of the planner'])])

recap('planners and reasoning', [
    ('The LLM sets inputs, the TSFM forecasts', []),
    ('Reasoning costs tokens and time', []),
    ('RL with rewards from realised values', [])])

# =============================================================================
# 9. AGENTS
# =============================================================================
D.section('Forecasting agents and tools')

F('Single calls and agents', L(
    ('ReAct (\\refYao)',
     ['the model alternates reasoning, a tool call and its result',
      'until it decides to answer']),
    ('A forecasting agent',
     ['tools: load data, describe, backtest, forecast, plot',
      'the LLM chooses the next tool from what it has seen']),
    ('What can go wrong',
     ['a tool that sees the test period: leakage',
      'a choice driven by the wording of a tool, not by its result'])), 'small')

F('Forecasting agents of 2026', L(
    ('TimeClaw (\\refLiTC)',
     ['a harness of temporal tools, memory and experience',
      'best accuracy on a reasoning benchmark, with GPT-5-nano']),
    ('CastFlow (\\refPan)',
     ['a frozen LLM orchestrates tools, a memory of good trajectories',
      'a small LLM, trained with GRPO, refines an ensemble forecast']),
    ('TimeSeriesScientist (\\refZhaoTSS)',
     ['agents for curation, planning, forecasting and reporting']),
    ('Survey', ['\\refChenSurvey: forecasting, anomalies, decision support'])), 'small')

F('Foundation models as tools: MCP', L(
    ('Model Context Protocol (MCP)',
     ['\\refAnthropic, specification: \\refMCPspec',
      'a server exposes tools, the agent host calls them (JSON-RPC 2.0)']),
    ('A forecasting server',
     ['a tool forecast(series, horizon, covariates) backed by a TSFM',
      'the agent does not need to know the model inside']),
    ('State in December 2026',
     ['TSFM.ai gives design guidance, no public forecasting server',
      'we found no official MCP server of a TSFM developer',
      'community servers wrap TimesFM 2.5 or Chronos-2 (e.g.\\ timesfm-mcp on PyPI)']),
    ('Our agent uses the same tool format', ['run locally, without a protocol server'])), 'small')

#=============================================================================
# 9. CASE STUDY: AN AGENT THAT CHOOSES A FORECASTER
#=============================================================================
F('Case study: model selection by an agent', L(
    ('Task of the agent, per series',
     ['choose one of four forecasters for the whole test period',
      'seasonal naive, AutoETS, AutoTheta, Chronos-2']),
    ('Three tools',
     ['describe\\_series: name, unit, frequency, horizon, statistics',
      'backtest(model): MASE on ten origins before the test period',
      'submit\\_choice(model): ends the episode']),
    ('Qwen3-8B with and without reasoning',
     ['the seven series of Chapter 10, one episode each']),
    ('No leak',
     ['validation origins end before the first test origin'])), 'small')

F('The agent loop', L(
    ('One episode',
     [Eq(r'm_{k+1} = \mathrm{LLM}\big(\text{system},\ \text{task},\ a_1, o_1, \dots, a_k, o_k\big)'),
      '$a_k$: the $k$-th tool call, $o_k$: its result returned as text',
      '$m_{k+1}$: a new call or the final answer']),
    ('Stop rule',
     ['submit\\_choice called, or eight turns reached']),
    ('Two baselines without an LLM',
     ['always Chronos-2', 'the lowest validation MASE: a fixed rule']),
    ('The question',
     ['does the agent beat a one-line rule that uses the same tools?'])), 'small')

chart('Choices of the agent', 'aits_ch12_agent', 'AITS_ch12_agent', [
    ('Test MASE relative to the seasonal naive',
     ['markers: choices of the agent, without and with reasoning'])],
    h='0.6\\textheight')

F('Scores of the selection rules', table(
    'lr', '\\textbf{Rule} & \\textbf{Geometric mean of relative MASE}',
    ['Always Chronos-2 & @{ag.gm.chronos2}',
     'Lowest validation MASE & @{ag.gm.val_best}',
     'Agent, Qwen3-8B without reasoning & @{ag.gm.agent_nothink}',
     'Agent, Qwen3-8B with reasoning & @{ag.gm.agent_think}',
     'Best on the test period (not available) & @{ag.gm.test_best}'],
    size='scriptsize') + L(
    ('Relative to the seasonal naive, seven series',
     ['the last row looks at the test period: an upper bound']),
    ('Agreement with the rules',
     ['without reasoning: same as validation rule on @{ag.nothink.nval} of 7',
      'with reasoning: on @{ag.think.nval} of 7, Chronos-2 chosen on @{ag.think.nc2}'])), 'small')

interp('the agent', [
    ('Without reasoning: it follows the backtests',
     ['the validation winner on @{ag.nothink.nval} of 7 series: score @{ag.gm.agent_nothink}',
      'a fixed rule on the same backtests scores @{ag.gm.val_best}']),
    ('With reasoning: it often skips the evidence',
     ['@{ag.think.nzero} series chosen without a backtest, @{ag.think.nbt} backtests in all',
      'score @{ag.gm.agent_think}, against @{ag.gm.chronos2} for always Chronos-2']),
    ('Validation picks the test winner on @{ag.nvaltest} of 7',
     ['ten origins are a noisy guide, for agents and rules alike']),
    ('Cost of an episode',
     ['@{ag.think.secs} s with reasoning, @{ag.nothink.secs} s without',
      'the rule costs nothing beyond the backtests'])])

F('Auditing a forecasting agent', L(
    ('Information set',
     ['what did each tool see? any value after the origin is a leak']),
    ('Validation design',
     ['how many origins? are they before the test period?']),
    ('Baselines',
     ['always the strongest model', 'the validation rule without an LLM']),
    ('Trace',
     ['every call and result logged', 'the run must be reproducible']),
    ('Tests', ['DM tests of the chosen forecasts, as for any model'])), 'small')


F('Auditing the agent of this chapter', L(
    ('Information set',
     ['describe\\_series and backtest stop before the first test origin']),
    ('Validation',
     ['ten origins: a short and noisy guide']),
    ('Baselines',
     ['always Chronos-2 and the validation rule are both reported']),
    ('Trace',
     ['every call, result and the reply are stored in the Quantlet']),
    ('Verdict',
     ['without reasoning it repeats the rule, at a cost',
      'with reasoning it chooses worse than the rule'])), 'small')

recap('agents', [
    ('An agent loops over tool calls', []),
    ('MCP exposes tools in a standard way', []),
    ('Compare the agent with a fixed rule', []),
    ('Audit the information set and the trace', [])])

# =============================================================================
# 10. AI FOR SCIENTIFIC DISCOVERY
# =============================================================================
D.section('AI for scientific discovery')

F('Open research question', L(
    ('When does text beat a covariate?',
     ['a calendar flag captures holidays fully',
      'news of an outage or a strike has no ready-made flag']),
    ('Candidate answers',
     ['an LLM translator into statements, as in Chronos-3',
      'a TSLM trained on text and series together']),
    ('What an answer requires',
     ['archived text with time stamps before each origin',
      'the same origins, a TSFM baseline and DM tests'])), 'small')

F('AI assistants in the research process', L(
    ('Literature',
     ['prompt: ``List the ablations of Tan et al.\\ (2024) with their exact wording.\'\'',
      'every claim checked in the paper']),
    ('Code',
     ['prompt: ``Write the LLMTime scaling and digit encoding for three digits.\'\'']),
    ('Critique',
     ['prompt: ``Which tool of this agent could see the test period?\'\'']),
    ('Report', ['numbers come from the code'])), 'footnotesize')

F('Checks by the researcher', L(
    ('Tokenisation',
     ['how the chosen tokeniser splits digits and separators']),
    ('The ablation',
     ['the LLM removed with everything else fixed']),
    ('The information set of the text',
     ['was the text written before the issue time?']),
    ('Baselines', ['a TSFM with the same history, the seasonal naive'])), 'small')

F('Exercise: a likelihood without the Jacobian of the scaling', L(
    ('Constructed example',
     ['an assistant compares the NLL of LLMTime on two series',
      'it reports $-\\log P(s)/H$, the probability of the digits only']),
    ('The check',
     [Eq(r'-\log p_x(x) = -\log P(s) - k \log 10 + \log a'),
      'the terms $k \\log 10$ and $\\log a$ are missing']),
    ('Consequence',
     ['series with a large scale $a$ look better than they are',
      'the comparison across series is meaningless'])), 'small')

F('Project idea', L(
    ('Replicate the ablations on a new data set',
     ['the design of \\refTan', 'OFA and its three ablations, five seeds, DM tests']),
    ('Doctoral extension',
     ['Chronos-3 steered by translated news against a covariate model',
      'archived news with time stamps, rolling origins']),
    ('Data',
     ['ENTSO-E load and prices, a news archive with dates'])), 'small')

F('Key takeaways', L(
    ('Digits as tokens work, but trail Chronos-2',
     ['relative WQL @{lt.q8.wql} for LLMTime 8B, @{lt.c2.wql} for Chronos-2']),
    ('Test the LLM by ablation',
     ['without the LLM: MSE @{ofa.avg.removeLLM.mse} against @{ofa.avg.ori.mse}, far less compute']),
    ('Text helps where it carries information',
     ['the calendar flag cut holiday errors by @{ctx.gain.H}\\%']),
    ('Let the LLM parse, the TSFM forecast',
     ['and score the parse: @{plan.nothink.O.wrong} of @{ctx.n.O} observances flagged as days off']),
    ('Audit agents like any forecaster',
     ['information set, baselines, trace, tests'])), 'small')

F('Checks (1/2)', L(
    ('Why does LLMTime shift the values by $b$?',
     ['to make all scaled values positive: no minus sign']),
    ('What does the ablation without the LLM keep?',
     ['patching, normalisation, the head and the training']),
    ('What is the modality gap?',
     ['an LLM reads text, a TSFM writes numbers better'])), 'small')

F('Checks (2/2)', L(
    ('How does Chronos-3 read text?',
     ['statements as prefix tokens from a frozen encoder']),
    ('What does GRPO compare?',
     ['rewards of several answers to the same prompt']),
    ('Which baseline exposes a useless agent?',
     ['a fixed rule on the same tools'])), 'small')

# ---- reprogramming attention by hand (seminar Part A3)
A3 = SM['A'].get('A3')
if A3:
    for i in range(3):
        P(f'pr.s{i}', A3['s'][i], 3)
        P(f'pr.w{i}', A3['w'][i], 3)
    for i in range(2):
        P(f'pr.o{i}', A3['out'][i], 3)

_src = '\n'.join(D.FR)
USED = {k for k in cc.R if re.search(r'\\ref' + k + r'(?![A-Za-z])', _src)}
if os.environ.get('AITS_DRAFT'):                                     # layout checks before all caches exist
    miss = sorted({m.group(1) for m in TOKEN.finditer(_src)} - set(V))
    print("DRAFT: missing", len(miss), miss[:40])
    for k in miss:
        V.raw(k, '??')
    for c in re.findall(r'\{(aits_ch12_[a-z_0-9]+)\.pdf\}', _src):
        if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'charts', c + '.pdf')):
            D.FR = [f.replace('{' + c + '.pdf}', '{example-image}') for f in D.FR]
D.references(bib(USED), per=12)
for _k in [k for k, v in V.items() if v == '$<$0.001']:
    D.FR = [f.replace('$p = $ @{' + _k + '}', '$p < 0.001$') for f in D.FR]
D.write(V)
