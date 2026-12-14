"""
build_quantlets.py -- Quantlet folders of Chapter 14 (AITS): forecasting in practice
====================================================================================
Metainfo.txt + Colab notebook + charts for each Quantlet (Quantlets/common/aits_quantlets.py). The notebook code is
taken from hier.py, intermittent.py, decisions.py, monitor.py and costs.py (inspect.getsource), so the Quantlets stay in
sync with the slides. The forecasts (AutoETS and Chronos-2 on the tourism windows, four foundation models on M5 and on
the Romanian price) are read from Quantlets/Ch_14/cache; a notebook outside the repository first fetches the needed
folders of the AITS repository (a sparse clone).
Run:  python3 Quantlets/Ch_14/generate_all_charts.py && python3 Quantlets/Ch_14/build_quantlets.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import hier as hi                               # noqa: E402
import intermittent as im                       # noqa: E402
import decisions as dc                          # noqa: E402
import monitor as mo                            # noqa: E402
import costs as co                              # noqa: E402
from aits_quantlets import build_all            # noqa: E402

SUBMITTED = 'Sunday, 13 December 2026'
TOUR = ('Australian domestic tourism, visitor nights, 304 monthly bottom series 1998-2016 (Tourism Research Australia, '
        'National Visitor Survey; file TourismData_v3.csv of Wickramasuriya, Athanasopoulos and Hyndman 2019), saved in '
        'data/tourism of the AITS repository')
M5 = ('M5 competition (Makridakis, Spiliotis and Assimakopoulos 2022): unit sales and sell prices of the 823 products of '
      'store CA_1, department FOODS_3, saved in data/m5')
PRICE = ('Romanian day-ahead electricity price, hourly, 1 October 2018 - 12 December 2026 (Energy-Charts API of '
         'Fraunhofer ISE, ENTSO-E data; downloaded at run time when the local copy is missing); French and Belgian '
         'day-ahead prices 2011-2016 of Lago et al. (2021) with the saved forecasts of Chapter 11 '
         '(data/electricity/epf_lago)')
COST = 'Seconds per forecast of fifteen forecasters (Quantlets/Ch_13/ch13_numbers.json) and of the Chapter 14 runs'
DATA = '; '.join([TOUR, M5, PRICE, COST])


def setup(folders, mod):
    return f'''import sys, subprocess, inspect
# inside the AITS repository: use it; elsewhere (Colab): a sparse clone of the folders this notebook reads
ROOT = next((d for d in ('.', '..', '../..', '../../..') if os.path.isdir(os.path.join(d, 'Quantlets', 'Ch_14'))), None)
if ROOT is None:
    ROOT = 'AITS'
    if not os.path.isdir(ROOT):
        subprocess.run(['git', 'clone', '--depth', '1', '--filter=blob:none', '--sparse',
                        'https://github.com/danpele/AI-Time-Series-Forecasting.git', ROOT], check=True)
        subprocess.run(['git', '-C', ROOT, 'sparse-checkout', 'set', 'Quantlets/common', 'Quantlets/Ch_14', 'charts',
                        {", ".join(repr(f) for f in folders)}], check=True)
for d in ('common', 'Ch_14'):
    sys.path.insert(0, os.path.abspath(os.path.join(ROOT, 'Quantlets', d)))
from {mod} import *                          # constants of the chapter script
import aits_style as st
st.apply()
try:                                       # the chapter scripts select the Agg backend: show charts inline again
    get_ipython().run_line_magic('matplotlib', 'inline')
except NameError:
    pass'''


H_DIRS = ['data/tourism']
M_DIRS = ['data/m5', 'Quantlets/Ch_06/cache']
B_DIRS = ['data/energy', 'data/electricity/epf_lago']
C_DIRS = ['Quantlets/Ch_13', 'data/m5', 'Quantlets/Ch_06/cache']

QUANTLETS = [
    dict(name='AITS_ch14_hierarchy',
         desc='Forecast reconciliation of Australian domestic tourism (555 series: Australia, 7 states, 27 zones, '
              '76 regions, 4 purposes of travel and their crossings; 304 bottom series): AutoETS base forecasts on '
              '132 rolling windows of 96 months, horizons 1-12; bottom-up, top-down by average historical proportions, '
              'OLS, WLS with structural and variance scaling, and MinT with the Schaefer-Strimmer shrinkage estimator '
              '(Wickramasuriya, Athanasopoulos and Hyndman 2019); change of RMSE against the base forecasts by level '
              'and horizon; Chronos-2 zero-shot base forecasts reconciled by BU, OLS and WLS.',
         keywords='hierarchical forecasting, forecast reconciliation, MinT, grouped time series, shrinkage, tourism, '
                  'foundation models',
         consts=[setup(H_DIRS, 'hier')],
         funcs=[hi.shrink_cov, hi.proj_G, hi.reconcile, hi.load_windows, hi.load_fm, hi.errors, hi.table, hi.pct,
                hi.chart_data, hi.chart_levels, hi.chart_horizon, hi.chart_fm, hi.comp_hier],
         run='N = {}\ncomp_hier(N)\nprint(json.dumps(N["hier"]["pct"]["MinT(Shrink)"], indent=1))',
         charts=['aits_ch14_tour_data', 'aits_ch14_tour_levels', 'aits_ch14_tour_horizon', 'aits_ch14_tour_fm'],
         data=TOUR),
    dict(name='AITS_ch14_intermittent',
         desc='Intermittent demand of the 823 M5 products of store CA_1, department FOODS_3: classification of '
              'Syntetos, Boylan and Croston (2005) by ADI and CV2; Croston, SBA and TSB point forecasts against '
              'seasonal naive, SES and four zero-shot foundation models (Chronos-2, Chronos-3 base, TimesFM-3, '
              'TiRex-2) and DeepAR with a negative binomial output (Chapter 6), MASE and RMSSE for 28 days; Poisson, '
              'negative binomial and zero-inflated negative binomial distributions, log score and scaled pinball loss; '
              'newsvendor cost of the orders at the critical fractile, with the sell prices of the products.',
         keywords='intermittent demand, Croston, SBA, TSB, negative binomial, zero-inflated, newsvendor, M5, '
                  'foundation models',
         consts=[setup(M_DIRS, 'intermittent')],
         funcs=[im.history, im.sbc_class, im.ses, im.croston, im.tsb, im.nb_moments, im.nb_logpmf, im.zinb_fit,
                im.zinb_ppf, im.zinb_logpmf, im.interp_q, im.nb_ml, im.all_forecasts, im.scales, im.pinball,
                im.chart_classes, im.chart_point, im.chart_prob, im.chart_newsvendor, im.comp_m5],
         run='N = {}\ncomp_m5(N)\nprint(json.dumps({k: N["m5"][k] for k in ("classes", "logscore", "nv_best")}, '
             'indent=1))',
         charts=['aits_ch14_m5_classes', 'aits_ch14_m5_point', 'aits_ch14_m5_prob', 'aits_ch14_m5_newsvendor'],
         data=M5),
    dict(name='AITS_ch14_battery',
         desc='Economic value of day-ahead price forecasts: a battery of 1 MW and 2 MWh (round-trip efficiency 85%, '
              'empty at the start and the end of each day) scheduled by a linear programme on each forecast and paid '
              'at the realised prices; Romania, 1 December 2025 - 12 December 2026, with naive forecasts, the '
              'autoregressive expert model of Chapter 5 and four zero-shot foundation models; France and Belgium 2016 '
              'with the forecasts of Chapter 11; share of the perfect-foresight profit, Kendall tau between the MAE '
              'and profit rankings, Diebold-Mariano tests on the daily profits.',
         keywords='electricity price forecasting, battery storage, arbitrage, linear programming, forecast value, '
                  'Diebold-Mariano test, foundation models',
         consts=[setup(B_DIRS, 'decisions')],
         funcs=[dc._lp, dc.schedule, dc.profits, dc.expert_forecast, dc.ro_forecasts, dc.frbe_forecasts, dc.evaluate,
                dc.chart_day, dc.chart_scatter, dc.chart_cum, dc.chart_frbe, dc.comp_bat],
         run='LP = _lp()\nN = {}\ncomp_bat(N)\nprint(json.dumps({k: v["capture"] for k, v in N["bat"]["ro"]["res"].items()}, '
             'indent=1))',
         charts=['aits_ch14_bat_day', 'aits_ch14_bat_ro', 'aits_ch14_bat_cum', 'aits_ch14_bat_frbe'], data=PRICE),
    dict(name='AITS_ch14_monitoring',
         desc='Monitoring a deployed price forecaster: the autoregressive expert model of Chapter 5 re-estimated '
              'daily on the Romanian day-ahead price, 2019-2026; upper CUSUM (Page 1954) on the standardised '
              'logarithm of the daily MAE with reference year 2020, k = 0.5, h = 5, simulated in-control average run '
              'length, re-estimation of the reference after each alarm; 28-day rolling MAE and the Trigg tracking '
              'signal of the expert model and Chronos-2 in the test period.',
         keywords='forecast monitoring, concept drift, CUSUM, tracking signal, average run length, electricity prices',
         consts=[setup(B_DIRS, 'monitor')],
         funcs=[mo.cusum, mo.cusum_recal, mo.arl0, mo.trigg, mo.expert_cache, mo.chart_cusum, mo.chart_test,
                mo.comp_mon],
         run='N = {}\ncomp_mon(N)\nprint(json.dumps({k: v for k, v in N["mon"].items() if k != "test"}, indent=1))',
         charts=['aits_ch14_mon_cusum', 'aits_ch14_mon_test'], data=PRICE),
    dict(name='AITS_ch14_cost',
         desc='Compute, energy and carbon cost of forecasting: measured seconds per forecast of fifteen forecasters '
              '(Chapter 13: statistical benchmarks, foundation models, LLMTime) and of the Chapter 14 runs, converted '
              'to the energy of one forecast per day for the 30,490 M5 series with an assumed laptop power of 40 W, '
              'and to emissions with the carbon intensity of Romanian electricity in 2025 (250.75 gCO2e/kWh, Ember '
              'via Our World in Data).',
         keywords='energy, carbon footprint, latency, green AI, foundation models, LLMTime',
         consts=[setup(C_DIRS, 'costs')],
         funcs=[co.comp_cost, co.chart],
         run='N = json.load(open(os.path.join(ROOT, "Quantlets", "Ch_14", "ch14_numbers.json")))\ncomp_cost(N)\n'
             'print(json.dumps(N["cost"]["rows"], indent=1)[:3000])',
         charts=['aits_ch14_cost_energy'], data=COST),
]

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'latex'))
    from aits_chapters import title                                 # noqa: E402
    build_all(QUANTLETS, 14, title(14), HERE, data=DATA, submitted=SUBMITTED)
