"""
playground.py -- Chapter 10 (AITS): the same zero-shot forecast in the browser and in Python
===========================================================================================
Seminar warm-up. Chronos-Bolt tiny (Ansari et al. 2024) forecasts the Romanian hourly load of 12 November 2026 from
the four weeks before it, zero-shot. The same context is exported as a two-column CSV, to be pasted into the TSFM.ai
playground (https://tsfm.ai/playground), where Chronos-Bolt tiny runs on the student's own device; the students then
compare the browser quantiles with the ones computed here (chronos-forecasting, CPU, float32).
Data: Romanian hourly load (Transelectrica, through Energy-Charts / ENTSO-E), data/energy/ro_load_hourly.csv.
Output: Quantlets/Ch_10/playground_context.csv (timestamp, load in MW),
        Quantlets/Ch_10/playground_numbers.json, charts/aits_ch10_playground.pdf/.png
Run:  python3 Quantlets/Ch_10/playground.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import aits_style as st                                            # noqa: E402
import fm_core as fm                                               # noqa: E402

LOAD = os.path.join(HERE, '..', '..', 'data', 'energy', 'ro_load_hourly.csv')
DAY = '2026-11-12'          # forecast day (the last day of the saved load)
CTX_DAYS = 28               # context: four weeks of hours
H = 24
MODEL = 'Chronos-Bolt tiny'


def main():
    st.apply()
    w = pd.read_csv(LOAD, parse_dates=['date']).set_index('date')
    y = w.stack()
    y.index = [d + pd.Timedelta(hours=int(h[1:])) for d, h in y.index]
    y = y.astype(float).sort_index()
    t0 = pd.Timestamp(DAY)
    ctx = y[(y.index >= t0 - pd.Timedelta(days=CTX_DAYS)) & (y.index < t0)]
    test = y[(y.index >= t0) & (y.index < t0 + pd.Timedelta(hours=H))]
    pd.DataFrame({'timestamp': ctx.index.strftime('%Y-%m-%d %H:%M'), 'load_MW': ctx.values}).to_csv(
        os.path.join(HERE, 'playground_context.csv'), index=False)
    Q = fm.fm_forecast(MODEL, [ctx.values], H, fm.DECILES)[0]       # (H, 9)
    med = Q[:, 4]
    snaive = ctx.values[-168:][:H]                                  # same hours one week earlier
    m_scale = np.mean(np.abs(ctx.values[168:] - ctx.values[:-168]))             # weekly seasonal naive scale (MASE)
    N = {'model': MODEL, 'day': DAY, 'context_hours': int(len(ctx)),
         'mae_chronos': round(float(np.mean(np.abs(test.values - med))), 1),
         'mae_snaive': round(float(np.mean(np.abs(test.values - snaive))), 1),
         'mase_chronos': round(float(np.mean(np.abs(test.values - med)) / m_scale), 3),
         'wql_chronos': round(float(fm.wql(test.values[None], Q[None], fm.DECILES)), 4),
         'coverage_80': round(float(np.mean((test.values >= Q[:, 0]) & (test.values <= Q[:, 8]))), 3),
         'quantiles': {f'{t:.1f}': [round(float(v), 1) for v in Q[:, k]] for k, t in enumerate(fm.DECILES)},
         'actual': [round(float(v), 1) for v in test.values]}
    json.dump(N, open(os.path.join(HERE, 'playground_numbers.json'), 'w'), indent=1)
    fig, ax = plt.subplots(figsize=(9, 4.6))
    tail = ctx[-72:]
    ax.plot(tail.index, tail.values, color=st.MainBlue, lw=1.3, label='Load, last three days of the context')
    ax.fill_between(test.index, Q[:, 0], Q[:, 8], color=st.Amber, alpha=0.35, lw=0, label='Chronos-Bolt tiny, 10%-90% band')
    ax.plot(test.index, med, color=st.IDAred, lw=1.5, label='Chronos-Bolt tiny, median')
    ax.plot(test.index, test.values, color=st.Forest, lw=1.5, label=f'Actual load, {t0:%d %B %Y}')
    ax.set_ylabel('Load (MW)')
    import matplotlib.dates as mdates
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b %Y'))
    ax.xaxis.set_major_locator(mdates.DayLocator())
    st.legend_outside_bottom(ax, ncol=2, y=-0.16)
    st.save_fig('aits_ch10_playground')
    print(json.dumps({k: v for k, v in N.items() if k not in ('quantiles', 'actual')}, indent=1))


if __name__ == '__main__':
    main()
