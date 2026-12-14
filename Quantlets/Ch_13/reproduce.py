"""
reproduce.py -- Chapter 13 (AITS): re-running part of one fev-bench leaderboard row
=====================================================================================
The fev-bench row of Chronos-Bolt (amazon/chronos-bolt-base, zero-shot) is re-computed on a subset of the
100 tasks, with the task definitions of the benchmark (data/benchmarks/fev_bench/_tasks.yaml: horizon, number of
windows, seasonality, quantile levels 0.1-0.9) and the evaluation code of the benchmark (package fev 0.8.0, the
version of the published results). The seasonal naive forecast is re-computed on the same windows, so that the
skill score of the subset can be compared with the published one.
  * subset: eight univariate tasks with few forecasts each (five day-ahead electricity price markets, ERCOT monthly
    load, weekly hospital admissions, hourly load of the GEFCom 2014 task); 20 windows or fewer per task;
  * Chronos-Bolt runs on the processor (4 threads), batches of 64 series, full available context (the library
    truncates it to 2,048 values); the published runs used a graphics processor;
  * the seasonal naive repeats the last season (the benchmark's seasonality) and its quantiles come from the
    in-sample seasonal differences, as in the baseline of the benchmark (StatsForecast SeasonalNaive with
    prediction intervals); only its median is compared with the published row.
Each task is cached in Quantlets/Ch_13/cache/rep_<model>_<task>.json, so that a stopped run resumes.
Output: Quantlets/Ch_13/reproduce_numbers.json
Environment: Python 3.13 with fev 0.8.0, datasets 4.x, chronos-forecasting 3.0.0, torch 2.x
Run:  OMP_NUM_THREADS=4 nice -n 15 ~/venvs/aits_ch13/bin/python Quantlets/Ch_13/reproduce.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys
import time

os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np                                                  # noqa: E402
import pandas as pd                                                 # noqa: E402
import yaml                                                         # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BENCH = os.path.join(ROOT, 'data', 'benchmarks', 'fev_bench')
CACHE = os.path.join(HERE, 'cache')
OUT = os.path.join(HERE, 'reproduce_numbers.json')
TASKS = ['epf_be', 'epf_de', 'epf_fr', 'epf_np', 'epf_pjm', 'ercot_1M', 'hospital_admissions_1W', 'proenfo_gfc14']
REPO, REV = 'amazon/chronos-bolt-base', None
Q = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]


def task_defs():
    t = yaml.safe_load(open(os.path.join(BENCH, '_tasks.yaml')))['tasks']
    return {x['dataset_config']: x for x in t}


_PIPE = {}


def bolt():
    if 'p' not in _PIPE:
        import torch
        from chronos import BaseChronosPipeline
        torch.set_num_threads(4)
        t0 = time.time()
        _PIPE['p'] = BaseChronosPipeline.from_pretrained(REPO, device_map='cpu', torch_dtype=torch.float32)
        _PIPE['load'] = time.time() - t0
    return _PIPE['p']


def predict_bolt(task, past):
    import torch
    p = bolt()
    ctx = [torch.tensor(np.asarray(r[task.target], float)) for r in past]
    out = []
    for i in range(0, len(ctx), 64):
        q, _ = p.predict_quantiles(ctx[i:i + 64], prediction_length=task.horizon, quantile_levels=Q)
        out.append(q.numpy())
    q = np.concatenate(out)
    return [{'predictions': q[j, :, 4].tolist(), **{str(t): q[j, :, k].tolist() for k, t in enumerate(Q)}}
            for j in range(len(q))]


def predict_snaive(task, past):
    from scipy import stats
    m, H = task.seasonality, task.horizon
    preds = []
    for r in past:
        y = np.asarray(r[task.target], float)
        y = y[~np.isnan(y)] if np.isnan(y).any() else y
        k = np.arange(H)
        f = y[len(y) - m + (k % m)]
        res = y[m:] - y[:-m]
        sd = np.sqrt(np.mean(res ** 2)) if len(res) else 0.0
        hstep = np.sqrt(np.floor(k / m) + 1)                        # seasonal naive variance grows per full season
        d = {'predictions': f.tolist()}
        for t in Q:
            d[str(t)] = (f + stats.norm.ppf(t) * sd * hstep).tolist()
        preds.append(d)
    return preds


def run_task(name, model):
    f = os.path.join(CACHE, f'rep_{model}_{name}.json')
    if os.path.exists(f):
        return json.load(open(f))
    import fev
    spec = dict(task_defs()[name])
    task = fev.Task(**spec, task_name=name)
    fn = predict_bolt if model == 'bolt' else predict_snaive
    preds, secs = [], 0.0
    for w in task.iter_windows():
        past, _future = w.get_input_data()
        t0 = time.time()
        preds.append(fn(task, past))
        secs += time.time() - t0
    s = task.evaluation_summary(preds, model_name=model, inference_time_s=secs)
    r = {k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in s.items()
         if k in ('test_error', 'SQL', 'MASE', 'WQL', 'WAPE', 'inference_time_s', 'num_forecasts', 'fev_version')}
    r['load_s'] = _PIPE.get('load', 0.0)
    os.makedirs(CACHE, exist_ok=True)
    json.dump(r, open(f, 'w'), indent=1)
    print(name, model, r, flush=True)
    return r


def main():
    pub = {k: pd.read_csv(os.path.join(BENCH, f'{k}.csv')).set_index('task_name') for k in ('chronos-bolt', 'seasonal_naive')}
    rows = {}
    for name in TASKS:
        rb, rs = run_task(name, 'bolt'), run_task(name, 'snaive')
        pb, ps = pub['chronos-bolt'].loc[name], pub['seasonal_naive'].loc[name]
        rows[name] = {'sql_rep': rb['SQL'], 'sql_pub': float(pb['SQL']), 'mase_rep': rb['MASE'], 'mase_pub': float(pb['MASE']),
                      'sn_mase_rep': rs['MASE'], 'sn_mase_pub': float(ps['MASE']), 'sn_sql_pub': float(ps['SQL']),
                      'secs_rep': rb['inference_time_s'], 'secs_pub': float(pb['inference_time_s']),
                      'n_fc': int(rb['num_forecasts'])}
    d = pd.DataFrame(rows).T
    rel = lambda a, b: float(np.exp(np.log(np.clip(a / b, 0.01, 100)).mean()))      # noqa: E731
    N = {'tasks': rows, 'n_tasks': len(TASKS), 'repo': REPO,
         'skill_sql_rep': 1 - rel(d.sql_rep.values, d.sn_sql_pub.values),
         'skill_sql_pub': 1 - rel(d.sql_pub.values, d.sn_sql_pub.values),
         'skill_mase_rep': 1 - rel(d.mase_rep.values, d.sn_mase_rep.values),
         'skill_mase_pub': 1 - rel(d.mase_pub.values, d.sn_mase_pub.values),
         'max_abs_rel_diff_sql': float((d.sql_rep / d.sql_pub - 1).abs().max()),
         'mean_abs_rel_diff_sql': float((d.sql_rep / d.sql_pub - 1).abs().mean()),
         'max_abs_rel_diff_sn_mase': float((d.sn_mase_rep / d.sn_mase_pub - 1).abs().max()),
         'secs_rep': float(d.secs_rep.sum()), 'secs_pub': float(d.secs_pub.sum()), 'n_forecasts': int(d.n_fc.sum())}
    json.dump(N, open(OUT, 'w'), indent=1)
    print(json.dumps({k: v for k, v in N.items() if k != 'tasks'}, indent=1))
    print(d.to_string())
    chart(d)


SHORT = {'epf_be': 'EPF Belgium', 'epf_de': 'EPF Germany', 'epf_fr': 'EPF France', 'epf_np': 'EPF Nord Pool',
         'epf_pjm': 'EPF PJM', 'ercot_1M': 'ERCOT monthly', 'hospital_admissions_1W': 'Hospital weekly',
         'proenfo_gfc14': 'GEFCom 2014 load'}


def chart(d):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    sys.path.insert(0, os.path.join(HERE, '..', 'common'))
    import aits_style as st
    st.apply()
    fig, ax = plt.subplots(figsize=(9, 4.6))
    y = np.arange(len(d))[::-1]
    ax.barh(y + 0.2, d.sql_pub.astype(float), height=0.38, color=st.MainBlue, label='Published (fev-bench, 11 December 2026)')
    ax.barh(y - 0.2, d.sql_rep.astype(float), height=0.38, color=st.IDAred, label='Re-computed on one laptop')
    ax.set_yticks(y, [SHORT[t] for t in d.index])
    ax.set_xlabel('SQL of Chronos-Bolt (base) on the task')
    st.legend_outside_bottom(ax, ncol=2, y=-0.18)
    st.save_fig('aits_ch13_rep')


if __name__ == '__main__':
    main()
