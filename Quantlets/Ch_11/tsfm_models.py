"""
tsfm_models.py -- Chapter 11 (AITS): size, licence, cost and accuracy of the 2026 foundation models
================================================================================================
Sources, saved once (11 December 2026):
  * fev-bench results and model metadata (data/benchmarks/fev_bench/, github.com/autogluon/fev): skill score on
    100 tasks, inference time per task, organisation, commercial use allowed or not;
  * the number of parameters of each open model, read from the safetensors metadata of its Hugging Face repository
    (data/benchmarks/fev_bench/_params.json, written on the first run).
The TSFM.ai catalogue (https://tsfm.ai/models) lists the same models with their licences; it is used as an index, the
numbers here come from the primary sources above.
Components:
  * frontier -- skill score against total inference time on the 100 tasks (log scale; the time is the one reported
                by each submission, on its own hardware, so it is an order of magnitude, not a benchmark), open-weight and
                non-commercial models marked; the cost/accuracy Pareto front;
  * size     -- skill score against the number of parameters, by model family (scaling inside a family).
Output: charts/aits_ch11_cat_*.pdf/.png, Quantlets/Ch_11/tsfm_models_numbers.json
Run:  python3 Quantlets/Ch_11/tsfm_models.py [name ...]
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import re
import sys

import numpy as np
import pandas as pd
import yaml
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_13'))
import aits_style as st                                            # noqa: E402
from leaderboards import load_fev, fev_ratios, skill, nice        # noqa: E402

FEV = os.path.join(HERE, '..', '..', 'data', 'benchmarks', 'fev_bench')
PARAMS = os.path.join(FEV, '_params.json')
OUT = os.path.join(HERE, 'tsfm_models_numbers.json')
FAMILY_RX = {'Chronos-3': r'^chronos-3-', 'Toto 2.0': r'^toto-2_0-', 'Timestral': r'^timestral-', 'TSFM-1': r'^tsfm-1-',
            'Simons': r'^simons-', 'PDM': r'^pdm-'}


def hf_params(meta):
    """Number of parameters from the safetensors metadata of each Hugging Face repository (cached)."""
    have = json.load(open(PARAMS)) if os.path.exists(PARAMS) else {}
    from huggingface_hub import HfApi
    api = HfApi()
    for k, m in meta.items():
        url = (m or {}).get('url', '')
        if k in have or 'huggingface.co/' not in url:
            continue
        rid = '/'.join(url.split('huggingface.co/')[1].split('/')[:2])
        try:
            info = api.model_info(rid, files_metadata=False)
            have[k] = {'repo': rid, 'params': int(info.safetensors.total) if info.safetensors else None,
                       'license': (info.card_data or {}).get('license') if info.card_data else None}
        except Exception as e:                                      # noqa: BLE001
            have[k] = {'repo': rid, 'params': None, 'license': None, 'error': str(e)[:80]}
    json.dump(have, open(PARAMS, 'w'), indent=1)
    return have


def save(name):
    """Check the colours, then save as transparent PDF and PNG."""
    st.check_no_grey(plt.gcf())
    st.save_fig(name)


def table():
    fev = load_fev()
    meta = yaml.safe_load(open(os.path.join(FEV, '_models.yaml')))
    sk = skill(fev_ratios(fev, 'SQL'))
    t = fev.groupby('key').inference_time_s.sum()
    pr = hf_params(meta)
    rows = []
    for k in sk.index:
        m = meta.get(k) or {}
        rows.append({'key': k, 'name': nice(k), 'skill': sk[k], 'time_s': t.get(k, np.nan),
                     'type': m.get('model_type'), 'org': m.get('organization'), 'commercial': m.get('commercial_use'),
                     'params': (pr.get(k) or {}).get('params'), 'license': (pr.get(k) or {}).get('license')})
    return pd.DataFrame(rows).set_index('key')


def pareto(d):
    d = d.sort_values('time_s')
    best, keep = -np.inf, []
    for k, r in d.iterrows():
        if r.skill > best:
            keep.append(k)
            best = r.skill
    return keep


def comp_frontier(N, d):
    p = d[(d.type == 'pretrained') & (d.time_s > 0)].dropna(subset=['time_s'])
    front = pareto(p)
    N['frontier'] = {'n_models': int(len(p)), 'front': [p.loc[k, 'name'] for k in front],
                     'non_commercial': sorted(p[p.commercial == False].name.tolist()),          # noqa: E712
                     'fastest_front': {'name': p.loc[front[0], 'name'], 'time_s': round(float(p.loc[front[0], 'time_s']), 1),
                                       'skill': round(float(p.loc[front[0], 'skill']), 4)},
                     'best': {'name': p.loc[front[-1], 'name'], 'time_s': round(float(p.loc[front[-1], 'time_s']), 1),
                              'skill': round(float(p.loc[front[-1], 'skill']), 4)},
                     'stat': {n: {'time_s': round(float(d.loc[n, 'time_s']), 1), 'skill': round(float(d.loc[n, 'skill']), 4)}
                              for n in ('seasonal_naive', 'autoets', 'stat_ensemble') if n in d.index}}
    fig, ax = plt.subplots(figsize=(10, 5.6))
    nc = p.commercial == False                                                                    # noqa: E712
    ax.scatter(p.time_s[~nc], p.skill[~nc], s=34, color=st.MainBlue, label='Commercial use allowed', zorder=3)
    ax.scatter(p.time_s[nc], p.skill[nc], s=40, marker='s', color=st.IDAred, label='Non-commercial weights', zorder=3)
    f = p.loc[front].sort_values('time_s')
    ax.step(f.time_s, f.skill, where='post', color=st.Forest, lw=1.4, label='Cost/accuracy front', zorder=2)
    # labels of the front models: alternately above and below, with leader lines so that none overlap
    offs = [(22, -24), (-4, 16), (12, -28), (-30, 30), (4, 44), (-6, 18), (16, -36), (0, 18)]
    for i, k in enumerate(f.index):
        dx, dy = offs[i % len(offs)]
        ax.annotate(p.loc[k, 'name'], (p.loc[k, 'time_s'], p.loc[k, 'skill']), xytext=(dx, dy),
                    textcoords='offset points', ha='center', va='bottom' if dy > 0 else 'top', fontsize=10,
                    arrowprops=dict(arrowstyle='-', color=st.Forest, lw=0.7, shrinkA=0, shrinkB=3))
    ax.set_ylim(0.15, 0.68)
    s = d.loc['stat_ensemble'] if 'stat_ensemble' in d.index else None
    if s is not None:
        ax.scatter([s.time_s], [s.skill], s=50, marker='D', color=st.Amber, label='Statistical ensemble', zorder=3)
    ax.set_xscale('log')
    ax.set_xlabel('Total inference time on the 100 tasks, as reported by each submission (seconds, log scale)')
    ax.set_ylabel('fev-bench skill score (SQL)')
    st.legend_outside_bottom(ax, ncol=4, y=-0.2)
    save('aits_ch11_cat_frontier')


def comp_size(N, d):
    fam = {}
    for f, rx in FAMILY_RX.items():
        g = d[d.index.str.contains(rx) & d.params.notna()].sort_values('params')
        if len(g) >= 3:
            fam[f] = g
    N['size'] = {f: {g.loc[k, 'name']: {'params_M': round(g.loc[k, 'params'] / 1e6, 1), 'skill': round(float(g.loc[k, 'skill']), 4)}
                     for k in g.index} for f, g in fam.items()}
    fig, ax = plt.subplots(figsize=(9, 5.4))
    for (f, g), c in zip(fam.items(), st.PALETTE):
        ax.plot(g.params / 1e6, g.skill, '-o', color=c, ms=5, label=f)
    ax.set_xscale('log')
    ax.set_xlabel('Parameters (millions, log scale)')
    ax.set_ylabel('fev-bench skill score (SQL)')
    st.legend_outside_bottom(ax, ncol=len(fam), y=-0.16)
    save('aits_ch11_cat_size')


def main(which):
    st.apply()
    N = json.load(open(OUT)) if os.path.exists(OUT) else {}
    d = table()
    N['n_models'] = int(len(d))
    if 'frontier' in which:
        comp_frontier(N, d)
    if 'size' in which:
        comp_size(N, d)
    json.dump(N, open(OUT, 'w'), indent=1, default=str)
    print(json.dumps(N, indent=1, default=str)[:5000])


if __name__ == '__main__':
    main(sys.argv[1:] or ['frontier', 'size'])
