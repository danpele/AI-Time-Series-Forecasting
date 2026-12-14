"""
generate_all_charts.py -- all charts and numbers of Chapter 13 (AITS)
=====================================================================
  1. leaderboards.py  : fev-bench, GIFT-Eval and BOOM results saved in data/benchmarks (agreement, aggregation,
                        bootstrap, paired tests of the leader, declared leakage, vendor claims)
  2. ch13_compare.py  : the saved forecasts of Chapters 10-12 (board, DM, MCS, calibration, latency, runs)
  3. reproduce.py     : chart of the re-computed fev-bench row (reads its cache; re-running the model needs fev 0.8.0)
Run:  python3 Quantlets/Ch_13/generate_all_charts.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import leaderboards        # noqa: E402
import ch13_compare        # noqa: E402
import reproduce           # noqa: E402

if __name__ == '__main__':
    leaderboards.main(['agree', 'bump', 'boot', 'leak', 'types', 'agg', 'gap', 'claims'])
    ch13_compare.main(['board', 'dm', 'mcs', 'calib', 'latency', 'runs'])
    reproduce.main()
