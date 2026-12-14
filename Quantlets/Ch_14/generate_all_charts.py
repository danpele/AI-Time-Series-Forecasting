"""
generate_all_charts.py -- all charts and numbers of Chapter 14 (AITS)
=====================================================================
Reads the caches written by ch14_run.py (forecasts of every model) and the saved results of Chapters 5, 6, 11 and 13.
  1. hier.py          : forecast reconciliation on Australian domestic tourism (555 series, 132 rolling windows)
  2. intermittent.py  : intermittent demand on M5 (CA_1, FOODS_3): classes, Croston/SBA/TSB, count distributions,
                        foundation models, DeepAR, the newsvendor
  3. decisions.py     : the value of day-ahead price forecasts for a battery (Romania 2025-2026; France and Belgium 2016)
  4. monitor.py       : CUSUM and tracking-signal monitoring of a deployed price forecaster
  5. costs.py         : run time, energy and carbon of the forecasters of Chapters 13 and 14
Run:  python3 Quantlets/Ch_14/generate_all_charts.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import hier             # noqa: E402
import intermittent     # noqa: E402
import decisions        # noqa: E402
import monitor          # noqa: E402
import costs            # noqa: E402

if __name__ == '__main__':
    hier.main()
    intermittent.main()
    decisions.main()
    monitor.main()
    costs.main()
