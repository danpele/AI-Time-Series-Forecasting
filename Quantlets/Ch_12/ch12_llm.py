"""
ch12_llm.py -- forecasts with local language models for Chapter 12 (AITS)
=========================================================================
Open weights only (Qwen3, Apache 2.0, official Hugging Face repositories, revisions pinned in llm_core.LLMS); every
model runs on this machine. Every task caches its result in Quantlets/Ch_12/cache (one file per task), so that a
stopped run resumes; generate_all_charts.py only reads the caches.
  * lt <llm> <series>      LLMTime (Gruver et al. 2023, LLaMA settings of the authors' code) on the seven series of
                           Chapter 10, at the same rolling origins: 20 samples per origin, quantiles 0.1, ..., 0.9 of
                           the samples, NLL per dimension of the realised values; history = the 2,048-value context of
                           Chapter 10, truncated to fit 4,096 tokens.
  * c2 <series>            Chronos-2 on the same origins with the same truncated history as LLMTime (same
                           information), univariate, cross learning off.
  * all [kind ...]         every task whose cache is missing.
Run:  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_12/ch12_llm.py all lt
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys
import time

os.environ.setdefault('OMP_NUM_THREADS', '4')
os.environ.setdefault('TORCHDYNAMO_DISABLE', '1')
import numpy as np                                                  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(HERE, 'cache')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_10'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_11'))
import llm_core as lc                                               # noqa: E402
from ch10_fm import SERIES, series_task, TAUS                       # noqa: E402

LT_MODELS = ['q17', 'q4', 'q8']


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


def quantiles(S):
    """Empirical quantiles at TAUS of the samples (..., n_samples, H) -> (..., H, 9)."""
    return np.sort(np.moveaxis(np.quantile(S, TAUS, axis=-2), 0, -1), axis=-1)


def task_lt(key, s):
    y, pos, ctx, Y = series_task(s)
    H = Y.shape[1]
    S, nll, nctx, ntok, pad, secs = [], [], [], [], [], []
    for i in range(len(pos)):
        r = lc.llmtime(key, ctx[i], Y[i], H, seed=lc.SEED + i)
        S.append(r['S'])
        nll.append(r['nll'])
        nctx.append(r['n_ctx'])
        ntok.append(r['n_tok'])
        pad.append(r['padded'])
        secs.append(r['secs'])
        if i == 0:
            print(f'   {key} {s}: {r["n_ctx"]} values, {r["n_tok"]} tokens, {r["secs"]:.1f} s', flush=True)
    S = np.array(S, np.float32)                                     # (n, 20, H)
    return {'S': S, 'Q': quantiles(S), 'nll': np.array(nll, float), 'n_ctx': np.array(nctx), 'n_tok': np.array(ntok),
            'padded': np.array(pad), 'secs': np.array(secs), 'pos': pos, 'Y': Y}


def task_c2(s):
    from ch11_fm import forecast
    lt = np.load(path(f'lt_q8_{s}'))                               # the context lengths LLMTime could use
    y, pos, ctx, Y = series_task(s)
    c = [np.asarray(x)[-int(k):] for x, k in zip(ctx, lt['n_ctx'])]
    t0 = time.time()
    Q = forecast('chronos2', c, Y.shape[1])
    return {'Q': Q, 'pos': pos, 'Y': Y, 'secs_pred': time.time() - t0, 'n_ctx': lt['n_ctx']}


TASKS = {
    'lt': [(f'lt_{k}_{s}', task_lt, k, s) for k in LT_MODELS for s in SERIES],
    'c2': [(f'c2_{s}', task_c2, s) for s in SERIES],
}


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
