"""
build_chapter0_smoketest.py -- pipeline smoke test of AITS (not a course chapter)
==================================================================================
Writes EN/Courses/_smoketest.tex with: the title page, the acronym glossary, one text frame with @{key} numbers,
one chart frame (a chart drawn here with aits_style) and the references. Then:
    python3 latex/build_chapter0_smoketest.py && python3 latex/aits_build.py compile 0
The output (_smoketest.*, charts/aits_ch0_smoketest.*) is git-ignored.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'Quantlets', 'common'))
import numpy as np                                     # noqa: E402
import matplotlib                                      # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt                        # noqa: E402
import aits_style as st                                # noqa: E402
from aits_build import Deck, Values, items, fig        # noqa: E402

# a synthetic seasonal series and its seasonal naive forecast: the numbers on the slides come from here
rng = np.random.default_rng(2026)
t = np.arange(24 * 14)
y = 10 + 3 * np.sin(2 * np.pi * t / 24) + rng.normal(0, 0.5, t.size)
snaive = np.r_[np.full(24, np.nan), y[:-24]]
mae_snaive = np.nanmean(np.abs(y - snaive))
mae_naive = np.mean(np.abs(np.diff(y)))
V = Values()
V.put('mae_snaive', mae_snaive, 3)
V.put('mae_naive', mae_naive, 3)
V.put('ratio', mae_snaive / mae_naive, 2)
V.int('nobs', t.size)

st.apply()
f, ax = plt.subplots(figsize=(10, 3.6))
ax.plot(t[-96:], y[-96:], color=st.MainBlue, label='Synthetic hourly series')
ax.plot(t[-96:], snaive[-96:], color=st.IDAred, ls='--', label='Seasonal naive forecast (lag 24)')
ax.set_xlabel('Hour')
st.legend_outside_bottom(ax, ncol=2)
st.save_fig('aits_ch0_smoketest')

D = Deck(0, 'lecture', refs=r'\newcommand{\refPetropoulos}{\href{https://doi.org/10.1016/j.ijforecast.2021.11.001}{Petropoulos et al.\ (2022)}}')
D.section('Pipeline check')
D.frame('Numbers from code', items(
    'Synthetic hourly series with daily seasonality: @{nobs} observations',
    ('MAE of the seasonal naive forecast: @{mae_snaive}', ['MAE of the naive forecast: @{mae_naive}; ratio @{ratio}']),
    r'Baselines first: \refPetropoulos{} review the forecasting workflow',
    'Prerequisite material: TSA, Chapter 4; sister course: ATS, Chapter 13'))
D.frame('A chart from the style module', fig('aits_ch0_smoketest', h='0.6') + items(
    'Transparent background, legend below the plot, course palette'))
D.references([r'Petropoulos, F., Apiletti, D., Assimakopoulos, V., et al. (2022). '
              r'\href{https://doi.org/10.1016/j.ijforecast.2021.11.001}{Forecasting: theory and practice}. '
              r'\textit{International Journal of Forecasting}, 38(3), 705--871.'])
D.write(V)
