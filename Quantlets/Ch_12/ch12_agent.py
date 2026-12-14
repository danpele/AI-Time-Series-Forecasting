"""
ch12_agent.py -- a tool-calling forecasting agent and its audit (AITS, Chapter 12)
==================================================================================
An instruction-tuned open model (Qwen3-8B, llm_core.LLMS['q8i']) chooses, for each of the seven series of Chapter 10,
one forecaster among the seasonal naive forecast, AutoETS, AutoTheta and Chronos-2. It can call three tools, described
to it in the JSON-schema format of function calling (the format of MCP tools):
  * describe_series()      name, unit, frequency, horizon, seasonal period, length and summary statistics of the
                           history before the test period;
  * backtest(model)        MASE of the model on the 10 rolling origins that precede the first test origin of Chapter
                           10 (validation origins, same step and horizon; no test data);
  * submit_choice(model)   the final choice (ends the episode).
Greedy decoding, reasoning block off, at most 8 turns. The choice is then scored on the test origins of Chapter 10
with the cached forecasts (Chapters 10 and 11) and compared with fixed rules: always Chronos-2, and the model with the
lowest validation MASE. Every task caches its result in Quantlets/Ch_12/cache.
  * val <series>     validation forecasts of the four models (statsforecast and Chronos-2), MASE per origin.
  * agent <mode>     the agent on the seven series (mode nothink / think); traces saved as JSON text.
Run:  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_12/ch12_agent.py all
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import re
import sys
import time

os.environ.setdefault('OMP_NUM_THREADS', '4')
os.environ.setdefault('TORCHDYNAMO_DISABLE', '1')
import numpy as np                                                  # noqa: E402
import pandas as pd                                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'cache')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_10'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_11'))
from ch10_fm import SERIES, load_series, origins, CTX_MAX          # noqa: E402

AGENT = 'q8i'
N_VAL = 10
MENU = {'seasonal_naive': 'snaive', 'auto_ets': 'ets', 'auto_theta': 'theta', 'chronos2': 'chronos2'}
TOOLS = [
    {'type': 'function', 'function': {
        'name': 'describe_series', 'description': 'Describe the series to be forecast and its history.',
        'parameters': {'type': 'object', 'properties': {}, 'required': []}}},
    {'type': 'function', 'function': {
        'name': 'backtest',
        'description': ('Mean absolute scaled error (MASE, lower is better; 1 = the in-sample seasonal naive error) of '
                        'a model on the 10 most recent rolling origins before the forecast period.'),
        'parameters': {'type': 'object', 'properties': {
            'model': {'type': 'string', 'enum': list(MENU),
                      'description': 'seasonal_naive, auto_ets, auto_theta (statistical models fitted at each origin) '
                                     'or chronos2 (a pretrained time series foundation model, zero-shot).'}},
            'required': ['model']}}},
    {'type': 'function', 'function': {
        'name': 'submit_choice', 'description': 'Submit the model that will produce all forecasts of the test period.',
        'parameters': {'type': 'object', 'properties': {'model': {'type': 'string', 'enum': list(MENU)}},
                       'required': ['model']}}},
]
SYSTEM = ('You are a forecasting agent. Your task: choose the model that will forecast the series described by the '
          'tool describe_series over the coming test period. Use the tools, then call submit_choice exactly once.')


def path(name):
    return os.path.join(CACHE, name + '.npz')


def val_origins(s, y):
    """The N_VAL origins before the first test origin of Chapter 10 (same step), positions in y."""
    _, _, _, H, _, _, a, _, step = SERIES[s]
    off = pd.tseries.frequencies.to_offset(step)
    days = [pd.Timestamp(a) - k * off for k in range(N_VAL, 0, -1)]
    pos = y.index.get_indexer(days)
    return pos[pos >= 0]


def task_val(s):
    from ch10_fm import _stat_one
    from ch11_fm import forecast
    y = load_series(s)
    pos = val_origins(s, y)
    _, _, _, H, m, W, *_ = SERIES[s]
    Y = np.stack([y.values[p:p + H] for p in pos])
    sc = np.array([np.mean(np.abs(y.values[max(0, p - CTX_MAX):p][m:] - y.values[max(0, p - CTX_MAX):p][:-m]))
                   for p in pos])
    out = {'pos': pos, 'Y': Y, 'scale': sc}
    for nm in ('snaive', 'ets', 'theta'):
        Q = np.stack([_stat_one(nm, y.values[max(0, p - W):p], H, m) for p in pos])
        out[nm] = np.abs(Q[..., 4] - Y).mean(1) / sc
    Q = forecast('chronos2', [y.values[max(0, p - CTX_MAX):p] for p in pos], H)
    out['chronos2'] = np.abs(Q[..., 4] - Y).mean(1) / sc
    return out


def describe(s):
    y = load_series(s)
    name, unit, freq, H, m, *_ = SERIES[s]
    first = origins(s, y)[0]
    h = y.values[max(0, first - CTX_MAX):first]
    return {'name': name, 'unit': unit, 'frequency': freq, 'horizon': int(H), 'seasonal_period': int(m),
            'history_length': int(len(h)), 'history_start': str(y.index[max(0, first - CTX_MAX)].date()),
            'history_end': str(y.index[first - 1].date()), 'mean': round(float(np.mean(h)), 2),
            'std': round(float(np.std(h)), 2), 'min': round(float(np.min(h)), 2), 'max': round(float(np.max(h)), 2),
            'last_value': round(float(h[-1]), 2)}


def calls(text):
    out = []
    for m in re.finditer(r'<tool_call>\s*(\{.*?\})\s*</tool_call>', text, re.S):
        try:
            out.append(json.loads(m.group(1)))
        except json.JSONDecodeError:
            pass
    return out


def episode(s, think=False, max_turns=8):
    import llm_core as lc
    v = np.load(path(f'val_{s}'))
    msgs = [{'role': 'system', 'content': SYSTEM},
            {'role': 'user', 'content': 'Choose the forecasting model for the series. Start with describe_series.'}]
    trace, choice, secs, ntok = [], None, 0.0, 0
    for _ in range(max_turns):
        out, sec, _, nt = lc.chat_mlx(AGENT, msgs, max_new=4096 if think else 512, think=think, tools=TOOLS)
        secs += sec
        ntok += nt
        cs = calls(out)
        visible = re.sub(r'<think>.*?</think>', '', out, flags=re.S).strip()
        msgs.append({'role': 'assistant', 'content': visible})
        trace.append({'role': 'assistant', 'content': visible})
        if not cs:
            msgs.append({'role': 'user', 'content': 'Use the tools; finish with submit_choice.'})
            trace.append(msgs[-1])
            continue
        for c in cs:
            nm, args = c.get('name'), c.get('arguments', {}) or {}
            if nm == 'describe_series':
                res = describe(s)
            elif nm == 'backtest':
                k = MENU.get(args.get('model'))
                res = ({'model': args.get('model'), 'mase': round(float(np.mean(v[k])), 3), 'origins': int(len(v[k]))}
                       if k else {'error': 'unknown model'})
            elif nm == 'submit_choice':
                choice = args.get('model')
                res = {'submitted': choice}
            else:
                res = {'error': 'unknown tool'}
            msgs.append({'role': 'tool', 'content': json.dumps(res)})
            trace.append(msgs[-1])
        if choice is not None:
            break
    return choice, trace, secs, ntok


def task_agent(mode):
    out = {}
    for s in SERIES:
        t0 = time.time()
        choice, trace, secs, ntok = episode(s, think=(mode == 'think'))
        out[f'choice_{s}'] = str(choice)
        out[f'trace_{s}'] = json.dumps(trace)
        out[f'secs_{s}'] = secs
        out[f'ntok_{s}'] = ntok
        out[f'nbt_{s}'] = sum(1 for t in trace if t['role'] == 'tool' and '"mase"' in t['content'])
        print(f'   {s}: {choice} ({out[f"nbt_{s}"]} backtests, {secs:.0f} s, {time.time() - t0:.0f} s)', flush=True)
    return out


def run(name, fn, *a):
    if os.path.exists(path(name)):
        return
    t0 = time.time()
    out = fn(*a)
    out['secs_total'] = time.time() - t0
    tmp = path(name)[:-4] + '.tmp.npz'
    np.savez(tmp, **{k: np.asarray(v) for k, v in out.items()})
    os.replace(tmp, path(name))
    print(f'{name}: {time.time() - t0:.0f} s', flush=True)


TASKS = {'val': [(f'val_{s}', task_val, s) for s in SERIES],
         'agent': [(f'agent_{m}', task_agent, m) for m in ('nothink', 'think')]}


def main(argv):
    os.makedirs(CACHE, exist_ok=True)
    if argv and argv[0] == 'all':
        for k in argv[1:] or list(TASKS):
            for name, fn, *a in TASKS[k]:
                run(name, fn, *a)
        return
    kind, *a = argv
    for name, fn, *args in TASKS[kind]:
        if list(args) == a:
            run(name, fn, *args)


if __name__ == '__main__':
    main(sys.argv[1:])
