"""
ch12_context.py -- text context for the Romanian load: calendar text, a TSFM with the calendar as a covariate, an LLM
planner and direct LLM forecasts (AITS, Chapter 12)
====================================================================================================================
Text covariates are real: the names of the Romanian public holidays (Labour Code, Law 53/2003, art. 139, as listed by
the `holidays` package) and of the national observances that are working days ("Other working holidays and
observances", Wikipedia, "Public holidays in Romania", revision 1317077720 of 16 October 2025, CC BY-SA 4.0), saved in
data/misc/ro_calendar_text.csv.
Target days: every weekday from 1 January 2024 to 12 November 2026 that is a public holiday (H) or a national observance
(O), and, as controls (N), the same weekday one week earlier when it carries no entry. The forecast is issued at
midnight before the target day, 24 hours ahead. Every task caches its result in Quantlets/Ch_12/cache.
  * c2 <variant>     Chronos-2, cross learning off: U2/U8 univariate with 2,048 / 8,192 hours of context; F2/F8 with the
                     calendar's public-holiday flag as a known-future covariate over context and horizon; P8 / R8 with
                     the flag of the target day set by the LLM planner without / with reasoning (past flags from the
                     calendar).
  * plan <mode>      Qwen3-8B reads only the entry of the target day ("Tuesday 1 December 2026: National Day") and
                     calls the tool forecast_load(non_working_day); mode nothink / think (Qwen3 reasoning block on).
  * direct <mode>    Qwen3-8B forecasts the 24 hourly loads itself (direct prompt, Williams et al. 2025): the last 7
                     days (168 values, MW) with (text) or without (notext) the entry of the target day; 10 samples,
                     digits and commas only, temperature 0.7, nucleus 0.9; median and quantiles of the samples.
  * c3 <mode>        Chronos-3 base (text checkpoint) with 8,192 hours of context: notext, or text: the calendar entry
                     translated into Chronos-3 statements by Qwen3-8B (a Translator of chronos-forecasting 3.0 with the
                     prompts of the package; the Bedrock translator of the package is not used), then predict_df.
Run:  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_12/ch12_context.py all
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
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(HERE, 'cache')
CAL = os.path.join(ROOT, 'data', 'misc', 'ro_calendar_text.csv')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_10'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_11'))
from ch10_fm import load_series, TAUS                               # noqa: E402

WIKI = 'https://en.wikipedia.org/w/index.php?title=Public_holidays_in_Romania&oldid=1317077720'
# national observances that are working days (fixed dates), names as on the page
OBS_FIXED = [('01-15', 'National Culture Day'), ('02-24', 'Dragobete'), ('03-01', 'Martisor'),
             ('03-08', "Women's Day"), ('03-27', 'Day of the Union of Bessarabia with Romania'),
             ('05-09', 'Independence Day, Victory Day and Europe Day'), ('05-10', 'Monarchy Day'),
             ('06-26', 'National Flag Day'), ('07-29', 'National Anthem Day'), ('08-31', 'Romanian Language Day'),
             ('10-25', 'Armed Forces Day'), ('11-14', 'Dobruja Day'), ('11-28', 'Bukovina Day'),
             ('12-08', 'Constitution Day')]
FIRST, LAST = '2024-01-01', '2026-11-12'
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']
PLANNER = 'q8i'
TOOL = {'type': 'function', 'function': {
    'name': 'forecast_load',
    'description': ('Forecast the hourly electricity load of Romania for the next day with the Chronos-2 time series '
                    'foundation model. The model is given the load history and a flag that marks non-working days '
                    '(public holidays on which most offices, schools and factories are closed); the same flag marks '
                    'the non-working days of the history.'),
    'parameters': {'type': 'object', 'properties': {
        'non_working_day': {'type': 'boolean',
                            'description': 'True if the forecast day is a non-working public holiday in Romania.'}},
        'required': ['non_working_day']}}}
SYSTEM_PLAN = ('You plan day-ahead forecasts of the Romanian electricity load. For each request you receive the '
               'calendar entry of the forecast day. Call the tool forecast_load exactly once.')
SYSTEM_DIRECT = ('You are a forecaster of the hourly electricity load of Romania (MW). Reply with exactly 24 integers '
                 'separated by commas, the load of hours 0 to 23 of the forecast day, and nothing else.')


def date_text(d):
    d = pd.Timestamp(d)
    return f'{DAYS[d.dayofweek]} {d.day} {MONTHS[d.month - 1]} {d.year}'


# =============================================================================
# CALENDAR TEXT AND TARGET DAYS
# =============================================================================
def build_calendar():
    """data/misc/ro_calendar_text.csv: date, name, kind (holiday / observance), source; 2023-2026."""
    import holidays
    from aits_data import orthodox_easter
    rows = []
    for y in range(2023, 2027):
        for d, n in sorted(holidays.country_holidays('RO', years=[y], language='en_US').items()):
            rows.append((pd.Timestamp(d), n, 'holiday', 'Labour Code art. 139 (holidays package)'))
        hol = {r[0] for r in rows}
        for md, n in OBS_FIXED:
            d = pd.Timestamp(f'{y}-{md}')
            if d not in hol:
                rows.append((d, n, 'observance', WIKI))
        rows.append((orthodox_easter(y) + pd.Timedelta(days=39), "Heroes' Day (Ascension)", 'observance', WIKI))
    df = pd.DataFrame(rows, columns=['date', 'name', 'kind', 'source']).sort_values('date')
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')
    df.to_csv(CAL, index=False)
    return df


def calendar():
    if not os.path.exists(CAL):
        build_calendar()
    df = pd.read_csv(CAL, parse_dates=['date'])
    return df


def targets():
    """Target days: weekday public holidays (H), weekday observances (O) and controls (N: same weekday one week
    earlier, without an entry), from FIRST to LAST."""
    cal = calendar()
    ent = dict(zip(cal['date'], zip(cal['name'], cal['kind'])))
    rows = []
    for d, (n, k) in sorted(ent.items()):
        if not (pd.Timestamp(FIRST) <= d <= pd.Timestamp(LAST)) or d.dayofweek > 4:
            continue
        rows.append((d, 'H' if k == 'holiday' else 'O', n))
        c = d - pd.Timedelta(days=7)
        if c not in ent and c >= pd.Timestamp(FIRST):
            rows.append((c, 'N', ''))
    T = pd.DataFrame(rows, columns=['date', 'group', 'name']).drop_duplicates('date').sort_values('date')
    T['text'] = [f'{date_text(d)}: {n}' if n else f'{date_text(d)}: no entry in the calendar'
                 for d, n in zip(T['date'], T['name'])]
    return T.reset_index(drop=True)


def frame():
    """Load (hourly), the calendar flag (1 on public holidays), positions of the target days."""
    y = load_series('ro_load')
    cal = calendar()
    hol = set(cal.loc[cal['kind'] == 'holiday', 'date'])
    flag = pd.Series(pd.DatetimeIndex(y.index.normalize()).isin(list(hol)).astype(float), index=y.index)
    T = targets()
    pos = y.index.get_indexer(T['date'])
    return y, flag, T, pos


# =============================================================================
# TASKS
# =============================================================================
def path(name):
    return os.path.join(CACHE, name + '.npz')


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


def plan_flags(mode):
    z = np.load(path(f'plan_{mode}'))
    return z['flag'].astype(float)


def task_c2(variant):
    from ch11_fm import forecast
    y, flag, T, pos = frame()
    C = 2048 if variant.endswith('2') else 8192
    ctx = [y.values[p - C:p] for p in pos]
    cov = None
    if variant[0] in 'FPR':
        f = np.stack([flag.values[p - C:p + 24] for p in pos])
        if variant[0] in 'PR':
            f[:, C:] = plan_flags('nothink' if variant[0] == 'P' else 'think')[:, None]
        cov = [r[None] for r in f]
    t0 = time.time()
    Q = forecast('chronos2', ctx, 24, cov=cov, names=['hol'] if cov is not None else None)
    return {'Q': Q, 'pos': pos, 'secs_pred': time.time() - t0}


def parse_call(text):
    """The boolean argument of the forecast_load call in a Qwen3 reply (<tool_call>{json}</tool_call>); None if none."""
    m = re.search(r'<tool_call>\s*(\{.*?\})\s*</tool_call>', text, re.S)
    if not m:
        m = re.search(r'(\{[^{}]*"non_working_day"[^{}]*\}[^{}]*\})', text, re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(1))
        a = d.get('arguments', d)
        if isinstance(a, str):
            a = json.loads(a)
        v = a.get('non_working_day')
        return bool(v) if isinstance(v, bool) else None
    except (json.JSONDecodeError, AttributeError):
        return None


def task_plan(mode):
    import llm_core as lc
    _, _, T, pos = frame()
    flags, secs, ntok, replies = [], [], [], []
    for i, t in enumerate(T['text']):
        msg = [{'role': 'system', 'content': SYSTEM_PLAN}, {'role': 'user', 'content': f'Calendar entry: {t}'}]
        out, s, _, nt = lc.chat_mlx(PLANNER, msg, max_new=4096 if mode == 'think' else 256,
                                    think=(mode == 'think'), tools=[TOOL])
        v = parse_call(out)
        flags.append(-1 if v is None else int(v))
        secs.append(s)
        ntok.append(nt)
        replies.append(out[-2000:])
        if i < 2:
            print('   ', t, '->', v, f'{s:.1f} s, {nt} tokens', flush=True)
    return {'flag': np.array(flags), 'secs': np.array(secs), 'ntok': np.array(ntok), 'reply': np.array(replies),
            'text': T['text'].values.astype(str), 'pos': pos}


def task_direct(mode):
    import llm_core as lc
    y, _, T, pos = frame()
    S, secs, first = [], [], []
    for i, (p, t) in enumerate(zip(pos, T['text'])):
        hist = y.values[p - 168:p]
        days = [', '.join(str(int(round(v))) for v in hist[k * 24:(k + 1) * 24]) for k in range(7)]
        lines = '\n'.join(f'{date_text(y.index[p - 168 + 24 * k])}: {d}' for k, d in enumerate(days))
        task = f'Forecast day: {t}' if mode == 'text' else f'Forecast day: {date_text(y.index[p])}'
        msg = [{'role': 'system', 'content': SYSTEM_DIRECT},
               {'role': 'user', 'content': f'Hourly load of the last 7 days (MW, hours 0 to 23):\n{lines}\n\n{task}'}]
        Sm, s, f0 = lc.direct_mlx(PLANNER, msg, 24, n=10, seed=lc.SEED + i)
        S.append(Sm)
        secs.append(s)
        first.append(f0[:200])
        if i == 0:
            print('   ', task, f0[:120], f'{s:.1f} s', flush=True)
    S = np.array(S)
    Q = np.sort(np.moveaxis(np.nanquantile(S, TAUS, axis=1), 0, -1), axis=-1)
    return {'S': S, 'Q': Q, 'secs': np.array(secs), 'first': np.array(first), 'pos': pos}


def qwen_translator():
    """A Chronos-3 Translator whose LLM is the local Qwen3-8B (one tool call per item, the package's prompts)."""
    import llm_core as lc
    from chronos.chronos3.text.translation import Translator, TranslationError

    class QwenTranslator(Translator):
        def _complete(self, system, user, tool):
            tools = [{'type': 'function', 'function': {'name': tool['name'], 'description': tool['description'],
                                                       'parameters': tool['input_schema']}}]
            msg = [{'role': 'system', 'content': '\n\n'.join(system)}, {'role': 'user', 'content': user}]
            out, s, n_in, n_out = lc.chat_mlx_cached(PLANNER, msg, max_new=3072, think=False, tools=tools)
            self.log.append({'secs': s, 'n_in': n_in, 'n_out': n_out, 'reply': out[-3000:]})
            m = re.search(r'<tool_call>\s*(\{.*\})\s*</tool_call>', out, re.S)
            if not m:
                raise TranslationError('no tool call in the reply')
            try:
                d = json.loads(m.group(1))
            except json.JSONDecodeError as e:
                raise TranslationError(f'tool call is not JSON: {e}')
            if d.get('name') != tool['name']:
                raise TranslationError('call of another tool')
            a = d.get('arguments', {})
            return json.loads(a) if isinstance(a, str) else a

    t = QwenTranslator(max_workers=1, context_length=C3_CTX, max_attempts=2)
    t.log = []
    return t


C3_CTX = 8192


def c3_frames(y, T, pos):
    """Long-format frames of predict_df: one item per target day (its last C3_CTX hours)."""
    df = pd.concat([pd.DataFrame({'item_id': str(d.date()), 'timestamp': y.index[p - C3_CTX:p],
                                  'target': y.values[p - C3_CTX:p]}) for d, p in zip(T['date'], pos)])
    return df


def task_c3(mode):
    import ch11_fm as fm
    from chronos.chronos3.text.translation import ForecastTexts
    y, _, T, pos = frame()
    df = c3_frames(y, T, pos)
    texts, extra = None, {}
    if mode == 'text':
        tj = path('c3_trans')[:-4] + '.json'
        if not os.path.exists(tj):
            tr = qwen_translator()
            t0 = time.time()
            txt = {str(d.date()): e for d, e in zip(T['date'], T['text'])}
            ft = tr.translate_df(df, txt, prediction_length=24, freq='h')
            ft.save(tj)
            json.dump({'secs': time.time() - t0, 'log': tr.log}, open(tj[:-5] + '_log.json', 'w'))
        texts = ForecastTexts.load(tj)
        lg = json.load(open(tj[:-5] + '_log.json'))
        extra = {'n_fail': len(texts.failures), 'n_items': len(T), 'secs_trans': lg['secs'],
                 'n_calls': len(lg['log']), 'n_in': np.mean([r['n_in'] for r in lg['log']]),
                 'n_out': np.mean([r['n_out'] for r in lg['log']]),
                 'stmts': json.dumps({k: [[st.type, st.sentence, [list(e) for e in st.episodes]]
                                          for st in v.statements] for k, v in texts.items.items()})}
    m = fm.load('c3_base')
    t0 = time.time()
    pr = m.predict_df(df, prediction_length=24, quantile_levels=list(TAUS), id_column='item_id',
                      timestamp_column='timestamp', target='target', text=texts,
                      cross_learning=False)
    secs = time.time() - t0
    Q = np.stack([pr.loc[pr['item_id'] == str(d.date()), [str(t) for t in TAUS]].values for d in T['date']])
    return {'Q': np.sort(Q, axis=-1), 'pos': pos, 'secs_pred': secs, **extra}


TASKS = {
    'plan': [(f'plan_{m}', task_plan, m) for m in ('nothink', 'think')],
    'c2': [(f'ctx_c2_{v}', task_c2, v) for v in ('U2', 'U8', 'F2', 'F8', 'P8', 'R8')],
    'direct': [(f'direct_{m}', task_direct, m) for m in ('notext', 'text')],
    'c3': [(f'ctx_c3_{m}', task_c3, m) for m in ('notext', 'text')],
}


def main(argv):
    os.makedirs(CACHE, exist_ok=True)
    if argv and argv[0] == 'cal':
        print(build_calendar().tail())
        print(targets().groupby('group').size())
        return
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
