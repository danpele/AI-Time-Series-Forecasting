"""
costs.py -- Chapter 14 (AITS): compute, energy and carbon cost of forecasting
=============================================================================
Measured run times only: the seconds per forecast of Chapter 13 (fifteen forecasters, seven series, one laptop,
4 processor threads; ch13_numbers.json) and the run times of this chapter (Croston, TSB, AutoETS, foundation models
on M5, tourism and the Romanian price; DeepAR training of Chapter 6).
Energy = run time x P, with P = 40 W, an assumed average power draw of the laptop under load (stated on the slide;
not measured). Carbon = energy x 250.75 gCO2e/kWh, the lifecycle carbon intensity of Romanian electricity generation
in 2025 (Ember 2026, Yearly Electricity Data Europe, through Our World in Data, CC BY 4.0).
Scenario: one forecast per series per day for the 30,490 series of M5 during one year.
Output: charts/aits_ch14_cost_*.pdf/.png, Quantlets/Ch_14/ch14_numbers.json (key 'cost')
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import aits_style as st                                            # noqa: E402

OUT = os.path.join(HERE, 'ch14_numbers.json')
POWER_W = 40.0                  # assumption: average power draw of the laptop under load
CI_RO = 250.75                  # gCO2e/kWh, Romania 2025 (Ember 2026 via Our World in Data)
M5_SERIES = 30490               # series of the M5 competition (bottom level)
GROUPS = {'Statistical': st.IDAred, 'Foundation model': st.MainBlue, 'Language model': st.Purple}


def comp_cost(N):
    c13 = json.load(open(os.path.join(ROOT, 'Quantlets', 'Ch_13', 'ch13_numbers.json')))['cmp']['latency']
    m5 = N.get('m5', {}).get('secs', {})
    hi = N.get('hier', {})
    grp = {'Seasonal naive': 'Statistical', 'AutoETS': 'Statistical', 'AutoTheta': 'Statistical',
           'AutoARIMA': 'Statistical', 'LLMTime (Qwen3-8B)': 'Language model'}
    rows = {k: (v, grp.get(k, 'Foundation model')) for k, v in c13.items()}
    n5 = N.get('m5', {}).get('n', 823)
    for k in ('Croston', 'TSB'):
        if k in m5:
            rows[k + ' (M5)'] = (m5[k] / n5, 'Statistical')
    if 'ets_secs_per_fit' in hi:
        rows['AutoETS (tourism)'] = (hi['ets_secs_per_fit'], 'Statistical')
    if 'fm_secs_per_series' in hi:
        rows['Chronos-2 (tourism)'] = (hi['fm_secs_per_series'], 'Foundation model')
    out = {'power_w': POWER_W, 'ci_ro': CI_RO, 'm5_series': M5_SERIES, 'rows': {}}
    for k, (s, g) in rows.items():
        wh_per_k = s * 1000 * POWER_W / 3600                      # Wh per 1,000 forecasts
        year_kwh = s * M5_SERIES * 365 * POWER_W / 3.6e6
        out['rows'][k] = {'secs': round(s, 5), 'group': g, 'wh_per_1000': round(wh_per_k, 4),
                          'year_kwh': round(year_kwh, 2), 'year_kg': round(year_kwh * CI_RO / 1000, 2)}
    out['deepar_train_secs'] = N.get('m5', {}).get('secs', {}).get('DeepAR (NB output)')
    if out['deepar_train_secs']:
        out['deepar_train_wh'] = round(out['deepar_train_secs'] * POWER_W / 3600, 1)
    r = out['rows']
    out['ratio_llm_snaive'] = round(r['LLMTime (Qwen3-8B)']['secs'] / r['Seasonal naive']['secs'], 0)
    out['ratio_llm_chronos2'] = round(r['LLMTime (Qwen3-8B)']['secs'] / r['Chronos-2']['secs'], 0)
    out['ratio_c2_ets'] = round(r['Chronos-2']['secs'] / r['AutoETS']['secs'], 2)
    out['bloom_t'] = [24.7, 50.5]                                 # Luccioni et al. (2023), abstract
    N['cost'] = out
    chart(out)
    return out


SHOW = ['Seasonal naive', 'TSB (M5)', 'Croston (M5)', 'Chronos-2 (tourism)', 'Chronos-Bolt base', 'AutoTheta',
        'TiRex-2', 'AutoETS (tourism)', 'Chronos-2', 'AutoETS', 'TimesFM-3', 'Chronos-3 base', 'AutoARIMA',
        'LLMTime (Qwen3-8B)']                         # one row per method family (the full table is in ch14_numbers.json)


def chart(out):
    r = out['rows']
    keys = sorted([k for k in SHOW if k in r], key=lambda k: r[k]['secs'])
    fig, ax = plt.subplots(figsize=(10, 4.6))
    x = np.arange(len(keys))
    ax.bar(x, [r[k]['year_kwh'] for k in keys], color=[GROUPS[r[k]['group']] for k in keys], width=0.7)
    ax.set_yscale('log')
    ax.set_xticks(x, [k.replace(' (', '\n(') for k in keys], rotation=40, ha='right', rotation_mode='anchor')
    ax.set_ylabel('kWh per year\n(log scale)')
    sec = ax.secondary_yaxis('right', functions=(lambda v: v * out['ci_ro'] / 1000, lambda v: v * 1000 / out['ci_ro']))
    sec.set_ylabel('kg CO$_2$e per year')
    h = [plt.Rectangle((0, 0), 1, 1, color=c) for c in GROUPS.values()]
    ax.legend(h, list(GROUPS), loc='upper center', bbox_to_anchor=(0.5, -0.42), ncol=3, frameon=False)
    st.save_fig('aits_ch14_cost_energy')


def main():
    st.apply()
    N = json.load(open(OUT)) if os.path.exists(OUT) else {}
    comp_cost(N)
    json.dump(N, open(OUT, 'w'), indent=1, default=str)
    print(json.dumps(N['cost'], indent=1, default=str))


if __name__ == '__main__':
    main()
