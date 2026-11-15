"""
generate_all_charts.py -- charts and numbers of Chapter 2 (AITS): statistical benchmarks at scale and the M competitions
=========================================================================================================================
Course data (aits_data.py), backtest harness (aits_backtest.py), chart style (aits_style.py). Every number on the
slides comes from here (Quantlets/Ch_02/ch2_numbers.json).
  * competitions -- scale of the M competitions (series and methods, from the competition papers) and the published
                    M4 results (OWA of the leading submissions and of the benchmarks, Makridakis et al. 2020, Table 4);
  * m4data       -- the 414 hourly series of the M4 competition (official data, github.com/Mcompetitions/M4-methods);
  * m4bench      -- replication of the M4 statistical benchmarks on M4 Hourly with the competition's own specification
                    ("Benchmarks and Evaluation.R" of the M4 repository): 90% autocorrelation seasonality test,
                    classical multiplicative decomposition, Naive1, sNaive, Naive2, SES, Holt, Damped, Theta, Comb;
                    automatic ETS and ARIMA (statsforecast ports of forecast::ets and forecast::auto.arima);
                    the MLP benchmark ("ML_benchmarks.py"); sMAPE, MASE and OWA against the published values;
  * ets          -- ETS forms selected by AICc on M4 Hourly; SES, Holt and damped-trend forecasts of one series;
  * arima        -- orders selected by the Hyndman-Khandakar algorithm on M4 Hourly; ETS against ARIMA by series;
  * theta        -- theta lines of one series; classic Theta against SES with drift (Hyndman and Billah 2003); the
                    standard, optimised and dynamic optimised Theta models (Fiorucci et al. 2016);
  * comb         -- all equal-weight combinations of seven methods on M4 Hourly; estimated against equal weights in a
                    simulation of two forecasts (the forecast combination puzzle, Smith and Wallis 2009);
  * load         -- the same benchmarks on the Romanian hourly load under the AITS backtest protocol of Chapter 1;
  * ml           -- local and global neural networks on M4 Hourly: the M4 MLP benchmark, a local network per series and
                    one global network trained on windows of all series;
  * worked       -- the small worked examples of the lecture (SES recursion, damped trend, theta line, two-forecast
                    weights, AICc).
Seminar computations go in Quantlets/Ch_02/seminar2.py (it imports this module and reuses its functions).
Output: charts/aits_ch2_*.pdf/.png, Quantlets/Ch_02/ch2_numbers.json
Run:  python3 Quantlets/Ch_02/generate_all_charts.py [name ...]
AI for Time Series Forecasting - Daniel Traian PELE
"""

import itertools
import json
import os
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import aits_style as st                                            # noqa: E402
import aits_backtest as bt                                         # noqa: E402
from aits_data import ro_load_series, ro_holidays, DATA_DIR, DATA_RAW   # noqa: E402

warnings.filterwarnings('ignore')
SEED = 2026
M4_H, M4_M = 48, 24                    # horizon and seasonal period of M4 Hourly (M4 Competitor's Guide)
M4_DIR = os.path.join(DATA_DIR, 'm4')
CACHE = os.path.join(M4_DIR, '_cache')  # forecasts of the slow models (git-ignored; deleted = recomputed)
N_JOBS = max(1, (os.cpu_count() or 2) - 2)
LOAD_EVAL = '2025-01-01'               # first forecast day of the load backtest (as in Chapter 1)
LOAD_WIN = 24 * 28                     # sliding window: the last 28 days (672 hours, the length of a short M4 series)
LOAD_STEP = 5                          # one forecast day in five: every weekday is covered
ISSUE_GAP = 12                         # forecasts for day d are issued at 12:00 of d-1 (as in Chapter 1): origins are
                                       # indexed by 23:00 of d-1; the last complete hour is 11:00-12:00 (stamped 11:00)
SCALE_H = 24 * 364                     # MASE / RMSSE scale: the 364 days before the issue time (as in Chapter 1)
LOAD_H = 24                            # day-ahead: the 24 hours of the next day
ML_L = 168                             # input window of the neural networks (one week of hours)
ML_STRIDE = 4                          # stride between training windows of the global network
GLOBAL_SIZES = [10, 25, 50, 100, 200, 414]   # number of series in the training set of the global network
ML_SEEDS = 5                           # every network is an average of 5 networks with different random starts
PUZZLE_T = [10, 20, 30, 50, 100, 200, 500]   # training sizes of the combination-weight simulation
PUZZLE_REPS = 20000
PUZZLE = dict(s1=1.0, s2=1.15, rho=0.6)      # error standard deviations and correlation of the two forecasts

# Official M4 results ("Evaluation and Ranks.xlsx", sheet "Point Forecasts-Frequency", github.com/Mcompetitions/M4-methods;
# the results of Makridakis, Spiliotis and Assimakopoulos 2020): sMAPE, MASE and OWA, hourly series and all 100,000 series.
PUBLISHED = {
    'Naive1': {'Hourly': (43.003, 11.608, 3.593), 'Total': (14.208, 2.044, 1.058)},
    'sNaive': {'Hourly': (13.912, 1.193, 0.627), 'Total': (14.657, 2.057, 1.078)},
    'Naive2': {'Hourly': (18.383, 2.395, 1.000), 'Total': (13.564, 1.912, 1.000)},
    'SES': {'Hourly': (18.094, 2.385, 0.990), 'Total': (13.087, 1.885, 0.975)},
    'Holt': {'Hourly': (29.249, 9.356, 2.749), 'Total': (13.775, 1.772, 0.971)},
    'Damped': {'Hourly': (19.265, 2.956, 1.141), 'Total': (12.661, 1.683, 0.907)},
    'Theta': {'Hourly': (18.138, 2.455, 1.006), 'Total': (12.309, 1.696, 0.897)},
    'Comb': {'Hourly': (22.053, 4.582, 1.556), 'Total': (12.555, 1.663, 0.898)},
    'MLP': {'Hourly': (13.842, None, 0.921), 'Total': (21.653, None, 1.642)},
    'RNN': {'Hourly': (14.698, None, 1.036), 'Total': (21.152, None, 1.482)},
}
PUBLISHED = {k: {f: dict(zip(('sMAPE', 'MASE', 'OWA'), v)) for f, v in d.items()} for k, d in PUBLISHED.items()}
# leading submissions, OWA (hourly, all series), same sheet
PUB_TOP = {'Smyl (hybrid ES-RNN)': (0.440, 0.821), 'Montero-Manso et al. (FFORMA)': (0.484, 0.838),
           'Pawlikowski et al.': (0.444, 0.841), 'Jaganathan and Prakash': (0.474, 0.842),
           'Fiorucci and Louzada': (0.674, 0.843), 'Petropoulos and Svetunkov': (0.663, 0.848)}
OFFICIAL = os.path.join(M4_DIR, 'Hourly-official-benchmark-forecasts.csv')   # official forecasts of 7 benchmarks

COL = {'Naive1': st.Purple, 'sNaive': st.Teal, 'Naive2': st.Amber, 'SES': st.MainBlue, 'Holt': st.Orange,
       'Damped': st.Forest, 'Theta': st.IDAred, 'Comb': st.Crimson, 'ETS': st.MainBlue, 'ARIMA': st.Forest,
       'MLP': st.Purple}


def save(name, save_it=True):
    st.check_no_grey(plt.gcf())
    if save_it:
        st.save_fig(name)
    else:
        plt.show()
        plt.close()


def day_str(ts):
    return str(pd.Timestamp(ts).date())


# =============================================================================
# DATA: M4 HOURLY
# =============================================================================
def _m4_read(name):
    p = os.path.join(M4_DIR, name)
    return pd.read_csv(p if os.path.exists(p) else DATA_RAW + 'm4/' + name, index_col=0)


def m4_hourly():
    """M4 Hourly: ids, the 414 training series (lengths 700 or 960) and the 414 x 48 test values; the official copy of
    the M4 data (github.com/Mcompetitions/M4-methods, folder Dataset), saved once in data/m4."""
    tr, te = _m4_read('Hourly-train.csv'), _m4_read('Hourly-test.csv')
    train = [r.dropna().values.astype(float) for _, r in tr.iterrows()]
    return tr.index.tolist(), train, te.values.astype(float)


def m4_info():
    return _m4_read('M4-info-hourly.csv')


# =============================================================================
# THE M4 BENCHMARKS ("Benchmarks and Evaluation.R" of the M4 repository)
# =============================================================================
def acf_r(x, nlag):
    """Sample autocorrelations r_1..r_nlag as in R's acf (mean removed, denominator the full sum of squares)."""
    x = np.asarray(x, dtype=float) - np.mean(x)
    d = np.sum(x * x)
    return np.array([np.sum(x[k:] * x[:-k]) / d for k in range(1, nlag + 1)])


def seasonality_test(y, m, r_lagmax=True):
    """90% autocorrelation test of the M4 benchmarks: seasonal if |r_m| > 1.645 sqrt((1 + 2 sum_{k<m} r_k^2) / n);
    series shorter than 3m are not seasonal. r_lagmax: as in R, acf is computed up to lag floor(10 log10 n) only, so a
    longer period m is never found seasonal (R returns NA, set to FALSE)."""
    n = len(y)
    if n < 3 * m:
        return False
    if r_lagmax and m > int(np.floor(10 * np.log10(n))):
        return False
    r = acf_r(y, m)
    lim = 1.645 / np.sqrt(n) * np.sqrt(1 + 2 * np.sum(r[:m - 1] ** 2))
    return bool(abs(r[m - 1]) > lim)


def test_stat(y, m):
    """|r_m| and the critical limit of the seasonality test (for the charts)."""
    n = len(y)
    r = acf_r(y, m)
    return float(abs(r[m - 1])), float(1.645 / np.sqrt(n) * np.sqrt(1 + 2 * np.sum(r[:m - 1] ** 2)))


def decompose_mult(y, m):
    """Classical multiplicative decomposition (R: decompose(type = 'multiplicative')): centred moving average of
    order 2 x m (m even) as trend, seasonal index of each position = mean of y / trend, normalised to mean 1.
    Returns the seasonal component (length n) and the m indices (position 1 = first observation)."""
    y = np.asarray(y, dtype=float)
    n = len(y)
    w = np.r_[0.5, np.ones(m - 1), 0.5] / m if m % 2 == 0 else np.ones(m) / m
    k = len(w) // 2
    trend = np.full(n, np.nan)
    for t in range(k, n - k):
        trend[t] = np.dot(w, y[t - k:t + k + 1])
    ratio = y / trend
    fig = np.array([np.nanmean(ratio[i::m]) for i in range(m)])
    fig = fig / fig.mean()
    return np.resize(fig, n), fig, trend


def ets_fixed(y, h, model, damped=False):
    """forecast::ses / holt (damped = FALSE, TRUE): ETS(A,N,N) and ETS(A,A,N), ETS(A,Ad,N) with optimised initial
    states, by maximum likelihood (statsforecast port of forecast::ets)."""
    from statsforecast.models import AutoETS
    m = AutoETS(season_length=1, model=model, damped=damped if model[1] != 'N' else None).fit(np.asarray(y, float))
    return np.asarray(m.predict(h=h)['mean'], dtype=float), m.model_


def theta_classic(y, h):
    """Theta.classic of the M4 benchmarks: theta line 0 = least-squares line on t = 1..n; theta line 2 = 2y - line 0,
    extrapolated by SES; forecast = equal-weight average of the two extrapolations; negative values set to 0."""
    y = np.asarray(y, dtype=float)
    n = len(y)
    t = np.arange(1, n + 1)
    b, a = np.polyfit(t, y, 1)
    line0_in = a + b * t
    line0_out = a + b * np.arange(n + 1, n + h + 1)
    line2 = 2 * y - line0_in
    ses2, mod = ets_fixed(line2, h, 'ANN')
    f = 0.5 * ses2 + 0.5 * line0_out
    return np.maximum(f, 0), dict(a=float(a), b=float(b), line0_in=line0_in, line0_out=line0_out, line2=line2,
                                  ses2=ses2, alpha=float(mod['par'][0]), l0=float(mod['par'][4]))


def m4_benchmarks(y, h=M4_H, m=M4_M, r_lagmax=True):
    """The eight statistical benchmarks of M4: Naive1, sNaive, Naive2, SES, Holt, Damped, Theta, Comb.
    Seasonal adjustment (if the 90% test says seasonal) by classical multiplicative decomposition; the forecasts of
    the adjusted series are multiplied by the last m seasonal indices."""
    y = np.asarray(y, dtype=float)
    seas = m > 1 and seasonality_test(y, m, r_lagmax)
    if seas:
        S, _, _ = decompose_mult(y, m)
        des = y / S
        si = np.resize(S[-m:], h)
    else:
        des, si = y, np.ones(h)
    f = {'Naive1': np.full(h, y[-1]),
         'sNaive': np.resize(y[-m:], h) if m > 1 else np.full(h, y[-1]),
         'Naive2': np.full(h, des[-1]) * si}
    f['SES'] = ets_fixed(des, h, 'ANN')[0] * si
    f['Holt'] = ets_fixed(des, h, 'AAN', False)[0] * si
    f['Damped'] = ets_fixed(des, h, 'AAN', True)[0] * si
    f['Theta'] = theta_classic(des, h)[0] * si
    f['Comb'] = (f['SES'] + f['Holt'] + f['Damped']) / 3
    return f, seas


def auto_ets(y, h=M4_H, m=M4_M):
    """forecast::ets with automatic selection by AICc (statsforecast AutoETS)."""
    from statsforecast.models import AutoETS
    mod = AutoETS(season_length=m).fit(np.asarray(y, float))
    return np.asarray(mod.predict(h=h)['mean'], float), mod.model_['method']


def auto_arima(y, h=M4_H, m=M4_M):
    """forecast::auto.arima, Hyndman-Khandakar stepwise search by AICc (statsforecast AutoARIMA; the approximation
    of the likelihood during the search is used for long seasonal series, as in R)."""
    from statsforecast.models import AutoARIMA
    mod = AutoARIMA(season_length=m, approximation=True).fit(np.asarray(y, float))
    return np.asarray(mod.predict(h=h)['mean'], float), tuple(int(v) for v in mod.model_['arma'])


# ---- the M4 MLP benchmark (ML_benchmarks.py of the M4 repository)
def _ml_acf(data, k):
    m = np.mean(data)
    return float(np.sum((data[k:] - m) * (data[:-k] - m)) / np.sum((data - m) ** 2))


def _ml_seasonality_test(ts, ppy):
    """The test of ML_benchmarks.py (as published: r_1 enters unsquared)."""
    s = _ml_acf(ts, 1)
    for i in range(2, ppy):
        s = s + _ml_acf(ts, i) ** 2
    return abs(_ml_acf(ts, ppy)) > 1.645 * np.sqrt((1 + 2 * s) / len(ts))


def _ml_moving_averages(ts, window):
    s = pd.Series(ts)
    if len(ts) % 2 == 0:                                 # as published (the test is on the length of the series)
        ma = s.rolling(window, center=True).mean().rolling(2, center=True).mean().values
        return np.roll(ma, -1)
    return s.rolling(window, center=True).mean().values


def _ml_deseasonalize(ts, ppy):
    if _ml_seasonality_test(ts, ppy):
        le = ts * 100 / _ml_moving_averages(ts, ppy)
        le = np.hstack((le, np.full(ppy - len(le) % ppy, np.nan)))
        si = np.nanmean(le.reshape(-1, ppy), 0)
        return si / (np.sum(si) / (ppy * 100))
    return np.full(ppy, 100.0)


def mlp_benchmark(y, h=M4_H, ppy=M4_M, in_size=3):
    """M4 MLP benchmark: deseasonalise, remove a least-squares line, 3 lagged inputs, sklearn MLP with 6 linear hidden
    units (adam, 100 iterations, random_state 42), recursive forecasts, trend and seasonality added back."""
    from sklearn.neural_network import MLPRegressor
    ts = np.asarray(y, dtype=float).copy()
    n = len(ts)
    si = _ml_deseasonalize(ts, ppy)
    ts = ts * 100 / si[np.arange(n) % ppy]
    a, b = np.polyfit(np.arange(n), ts, 1)
    ts = ts - (a * np.arange(n) + b)
    X = np.column_stack([ts[i:n - in_size + i] for i in range(in_size)])
    Y = ts[in_size:]
    mod = MLPRegressor(hidden_layer_sizes=6, activation='identity', solver='adam', max_iter=100,
                       learning_rate='adaptive', learning_rate_init=0.001, random_state=42).fit(X, Y)
    x = ts[-in_size:].copy()
    out = []
    for _ in range(h):
        p = float(mod.predict(x[None, :])[0])
        out.append(p)
        x = np.r_[x[1:], p]
    out = np.array(out) + a * np.arange(n, n + h) + b
    return out * si[np.arange(n, n + h) % ppy] / 100


# ---- error measures of M4 (per series and horizon; totals are means over all series and horizons)
def smape_m4(y, f):
    return 200 * np.abs(y - f) / (np.abs(y) + np.abs(f))


def mase_scale(insample, m=M4_M):
    x = np.asarray(insample, dtype=float)
    return float(np.mean(np.abs(x[m:] - x[:-m])))


def m4_scores(train, test, F, ref='Naive2', m=M4_M):
    """sMAPE and MASE (means over series and horizons) and OWA = (sMAPE/sMAPE_ref + MASE/MASE_ref)/2."""
    sc = np.array([mase_scale(x, m) for x in train])[:, None]
    out = {}
    for k, f in F.items():
        out[k] = {'sMAPE': float(np.mean(smape_m4(test, f))), 'MASE': float(np.mean(np.abs(test - f) / sc))}
    for k in out:
        out[k]['OWA'] = 0.5 * (out[k]['sMAPE'] / out[ref]['sMAPE'] + out[k]['MASE'] / out[ref]['MASE'])
    return out


def _cached(name, fn, *args):
    """Run fn(*args) once and keep its result in data/m4/_cache/<name>.json."""
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name + '.json')
    if os.path.exists(p):
        with open(p) as fh:
            return json.load(fh)
    r = fn(*args)
    with open(p, 'w') as fh:
        json.dump(r, fh, default=float)
    return r


def _one_series(y):
    f, seas = m4_benchmarks(y)
    fe, me = auto_ets(y)
    fa, ma = auto_arima(y)
    return {'f': {k: v.tolist() for k, v in f.items()}, 'seasonal': seas, 'ETS': fe.tolist(), 'ets_model': me,
            'ARIMA': fa.tolist(), 'arima_order': list(ma), 'MLP': mlp_benchmark(y).tolist()}


def m4_forecasts():
    """All benchmark forecasts of the 414 hourly series (parallel over series; cached)."""
    def run():
        from joblib import Parallel, delayed
        _, train, _ = m4_hourly()
        return Parallel(n_jobs=N_JOBS, verbose=0)(delayed(_one_series)(y) for y in train)
    R = _cached('m4_hourly_forecasts', run)
    F = {k: np.array([r['f'][k] for r in R]) for k in R[0]['f']}
    F['ETS'] = np.array([r['ETS'] for r in R])
    F['ARIMA'] = np.array([r['ARIMA'] for r in R])
    F['MLP'] = np.array([r['MLP'] for r in R])
    return F, R


ORDER = ['Naive1', 'sNaive', 'Naive2', 'SES', 'Holt', 'Damped', 'Theta', 'Comb', 'ETS', 'ARIMA', 'MLP']


# =============================================================================
# 1. THE M COMPETITIONS
# =============================================================================
# number of series and of methods (or teams) of each competition, from the competition papers
COMPETITIONS = [   # (name, year of the competition, number of series or assets, entries)
    ('Makridakis and Hibon', 1979, 111, None), ('M1', 1982, 1001, 24), ('M2', 1993, 29, None),
    ('M3', 2000, 3003, 24), ('M4', 2018, 100000, 61), ('M5', 2020, 42840, 5507), ('M6', 2022, 100, 226)]
ENTRY_LABEL = {'M1': '24 methods', 'M3': '24 methods', 'M4': '61 methods', 'M5': '5,507 teams', 'M6': '226 teams'}


def fig_competitions(save_it=True):
    """Published M4 results: OWA of the leading submissions and of the benchmarks (all series and hourly)."""
    fig, ax = plt.subplots(figsize=(9, 3.8))
    for nm, yr, ns, _ in COMPETITIONS:
        ax.scatter(yr, ns, s=60, color=st.IDAred if nm.startswith('M') else st.MainBlue, zorder=3)
        lab = nm + (f' ({ENTRY_LABEL[nm]})' if nm in ENTRY_LABEL else '')
        ax.annotate(lab, (yr, ns), textcoords='offset points', xytext=(6, 6), fontsize=10.5)
    ax.set_yscale('log')
    ax.set_ylim(10, 4e5)
    ax.set_xlim(1976, 2028)
    ax.set_xlabel('Year of the competition')
    ax.set_ylabel('Number of series (log scale)')
    plt.tight_layout()
    save('aits_ch2_competitions', save_it)
    names = [k for k in list(PUB_TOP)[:3]] + [k for k in ['Comb', 'Theta', 'Damped', 'SES', 'ETS', 'ARIMA', 'Holt', 'Naive2',
                                                'MLP', 'RNN'] if k in PUBLISHED]
    vals = [PUB_TOP[k][1] for k in names[:3]] + [PUBLISHED[k]['Total']['OWA'] for k in names[3:]]
    cols = [st.IDAred] * 3 + [st.Purple if k in ('MLP', 'RNN') else st.MainBlue for k in names[3:]]
    fig, ax = plt.subplots(figsize=(9, 3.9))
    y = np.arange(len(names))[::-1]
    ax.barh(y, vals, color=cols)
    ax.axvline(1, color=st.DarkText, lw=0.8, ls='--')
    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.set_xlabel('OWA, all 100,000 series (Naive2 = 1)')
    ax.set_xlim(0, max(vals) * 1.12)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=st.IDAred, label='Leading submissions'), Patch(color=st.MainBlue, label='Statistical benchmarks'),
                       Patch(color=st.Purple, label='Machine-learning benchmarks')],
              loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False)
    plt.tight_layout()
    save('aits_ch2_m4_published', save_it)
    return {'names': names, 'owa': vals, 'competitions': COMPETITIONS}


# =============================================================================
# 2. M4 HOURLY: DATA
# =============================================================================
EXAMPLES = [0, 120, 250, 360]          # four hourly series shown in the data chart
EX_ETS, EX_THETA = 329, 374            # H330 (SES, Holt, damped trend) and H375 (theta lines): clear trends, alpha < 0.7


def fig_m4data(save_it=True):
    ids, train, test = m4_hourly()
    info = m4_info().loc[ids]
    lens = np.array([len(x) for x in train])
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for ax, i in zip(axs.ravel(), EXAMPLES[:2]):
        x = train[i][-14 * 24:]
        t0 = len(train[i]) - len(x)
        ax.plot(np.arange(t0, len(train[i])), x, color=st.MainBlue, lw=0.9, label='Training data (last two weeks)')
        ax.plot(np.arange(len(train[i]), len(train[i]) + M4_H), test[i], color=st.IDAred, lw=1.1,
                label='Test period (48 hours)')
        ax.set_title(f'{ids[i]} ({info.loc[ids[i], "category"]}, length {len(train[i])})', fontsize=11)
        ax.set_xlabel('Hour index')
    st.fig_legend_bottom(fig, ncol=2, y=0.02)
    plt.tight_layout(rect=(0, 0.07, 1, 1))
    save('aits_ch2_m4_hourly', save_it)
    cat = info['category'].value_counts().to_dict()
    return {'n': len(train), 'n700': int((lens == 700).sum()), 'n960': int((lens == 960).sum()),
            'min_len': int(lens.min()), 'max_len': int(lens.max()), 'categories': {k: int(v) for k, v in cat.items()},
            'examples': [ids[i] for i in EXAMPLES[:2]], 'min_value': float(min(x.min() for x in train)),
            'n_test_values': int(test.size)}


# =============================================================================
# 3. CASE STUDY: REPLICATION OF THE M4 BENCHMARKS ON M4 HOURLY
# =============================================================================
def fig_m4bench(save_it=True):
    ids, train, test = m4_hourly()
    F, R = m4_forecasts()
    S = m4_scores(train, test, {k: F[k] for k in ORDER})
    seas = np.array([r['seasonal'] for r in R])
    off = _m4_read(os.path.basename(OFFICIAL))
    O = {k: off[off.method == k].loc[ids].iloc[:, 1:].values.astype(float) for k in off.method.unique()}
    SO = m4_scores(train, test, O)
    for k in ('ETS', 'ARIMA'):
        PUBLISHED[k] = {'Hourly': SO[k]}
    agree = {k: int(np.sum(np.max(np.abs(O[k] - F[k]) / np.abs(O[k]).clip(1e-9), axis=1) < 0.01)) for k in O}
    sc = np.array([mase_scale(x) for x in train])[:, None]
    gap = {k: np.sort((np.abs(test - O[k]) / sc).mean(1) - (np.abs(test - F[k]) / sc).mean(1))[::-1][:5].tolist()
           for k in ('Holt', 'Damped')}
    nexpl = {k: int(np.sum((np.abs(test - O[k]) / sc).mean(1) > 10)) for k in ('Holt', 'Damped')}
    # seasonality test: |r_24| against the critical limit
    st_ = np.array([test_stat(x, M4_M) for x in train])
    fig, ax = plt.subplots(figsize=(8, 3.9))
    ax.scatter(st_[seas, 1], st_[seas, 0], s=10, color=st.MainBlue, label='Seasonal (test rejects)')
    ax.scatter(st_[~seas, 1], st_[~seas, 0], s=14, color=st.IDAred, marker='x', label='Not seasonal')
    lim = np.linspace(st_[:, 1].min() * 0.9, st_[:, 1].max() * 1.05, 10)
    ax.plot(lim, lim, color=st.DarkText, lw=0.8, ls='--', label='$|r_{24}|$ = critical limit')
    ax.set_xlabel('Critical limit $1.645\\,[(1 + 2\\sum_{k<24} r_k^2)/n]^{1/2}$')
    ax.set_ylabel('$|r_{24}|$')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch2_seasonality_test', save_it)
    # decomposition of one series
    i = EXAMPLES[1]
    y = train[i]
    Sx, fig24, trend = decompose_mult(y, M4_M)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.7), gridspec_kw={'width_ratios': [2.2, 1]})
    w = slice(len(y) - 7 * 24, len(y))
    tt = np.arange(len(y))[w]
    axs[0].plot(tt, y[w], color=st.MainBlue, lw=1.0, label='Series')
    axs[0].plot(tt, trend[w], color=st.Forest, lw=1.4, label='Centred 2x24 moving average')
    axs[0].plot(tt, (y / Sx)[w], color=st.IDAred, lw=1.0, label='Seasonally adjusted series')
    axs[0].set_xlabel('Hour index (last week of the training data)')
    axs[1].bar(np.arange(1, 25), fig24, color=st.Amber, label='Seasonal index')
    axs[1].axhline(1, color=st.DarkText, lw=0.8, ls='--')
    axs[1].set_xlabel('Position in the 24-hour cycle')
    st.fig_legend_bottom(fig, ncol=4, y=0.02)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch2_decomposition', save_it)
    # replicated against published (OWA)
    meth = [k for k in ORDER if k != 'Naive2']
    fig, ax = plt.subplots(figsize=(9, 3.7))
    x = np.arange(len(meth))
    ax.bar(x - 0.2, [S[k]['OWA'] for k in meth], 0.4, color=st.MainBlue, label='Replication')
    if PUBLISHED:
        ax.bar(x + 0.2, [PUBLISHED[k]['Hourly']['OWA'] if k in PUBLISHED and PUBLISHED[k]['Hourly']['OWA'] else np.nan for k in meth], 0.4,
               color=st.IDAred, label='Official M4 results')
    ax.axhline(1, color=st.DarkText, lw=0.8, ls='--')
    ax.set_xticks(x)
    ax.set_xticklabels(meth)
    ax.set_ylabel('OWA, M4 Hourly (Naive2 = 1)')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch2_m4_replication', save_it)
    # sMAPE by horizon
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for k in ['Naive2', 'SES', 'Theta', 'Comb', 'ETS', 'ARIMA']:
        ax.plot(np.arange(1, M4_H + 1), smape_m4(test, F[k]).mean(axis=0), color=COL[k], lw=1.3, label=k,
                ls='--' if k == 'Naive2' else '-')
    ax.set_xlabel('Horizon h (hours)')
    ax.set_ylabel('sMAPE (%)')
    ax.set_xticks([1, 6, 12, 18, 24, 30, 36, 42, 48])
    st.legend_outside_bottom(ax, ncol=6)
    plt.tight_layout()
    save('aits_ch2_m4_horizon', save_it)
    # worked example of the seasonality test and the OWA
    r = acf_r(train[i], M4_M)
    ex = {'id': ids[i], 'n': len(train[i]), 'r24': float(r[23]), 'r1': float(r[0]),
          'sum_r2': float(np.sum(r[:23] ** 2)), 'lim': test_stat(train[i], M4_M)[1],
          'si_min': float(fig24.min()), 'si_max': float(fig24.max()),
          'h_min': int(np.argmin(fig24) + 1), 'h_max': int(np.argmax(fig24) + 1)}
    sm = {k: float(np.mean(smape_m4(test, F[k]), axis=1).mean()) for k in ORDER}
    better = {k: int(np.sum(np.mean(smape_m4(test, F[k]), axis=1) < np.mean(smape_m4(test, F['Naive2']), axis=1)))
              for k in ORDER}
    return {'scores': S, 'n_seasonal': int(seas.sum()), 'example': ex, 'smape_check': sm, 'n_better_naive2': better,
            'published': PUBLISHED, 'official': SO, 'agree': agree, 'gap': gap, 'n_explosive': nexpl,
            'n_explosive_mine': {k: int(np.sum((np.abs(test - F[k]) / sc).mean(1) > 10)) for k in ('Holt', 'Damped')}, 'h1': {k: float(smape_m4(test[:, 0], F[k][:, 0]).mean()) for k in ORDER},
            'h48': {k: float(smape_m4(test[:, -1], F[k][:, -1]).mean()) for k in ORDER}}


# =============================================================================
# 4. EXPONENTIAL SMOOTHING AT SCALE
# =============================================================================
def fig_ets(save_it=True):
    ids, train, test = m4_hourly()
    F, R = m4_forecasts()
    meth = pd.Series([r['ets_model'] for r in R]).value_counts()
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.bar(np.arange(len(meth)), meth.values, color=st.MainBlue)
    ax.set_xticks(np.arange(len(meth)))
    ax.set_xticklabels(meth.index, rotation=30, ha='right')
    ax.set_ylabel('Number of series')
    for xi, v in enumerate(meth.values):
        ax.text(xi, v + 2, str(v), ha='center', fontsize=10)
    plt.tight_layout()
    save('aits_ch2_ets_selected', save_it)
    # SES, Holt and damped trend on one seasonally adjusted series
    i = EX_ETS
    y = train[i]
    seas = seasonality_test(y, M4_M)
    Sx = decompose_mult(y, M4_M)[0] if seas else np.ones(len(y))
    des = y / Sx
    h = M4_H
    f_ses, m_ses = ets_fixed(des, h, 'ANN')
    f_holt, m_holt = ets_fixed(des, h, 'AAN', False)
    f_damp, m_damp = ets_fixed(des, h, 'AAN', True)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    tt = np.arange(len(y) - 4 * 24, len(y))
    ax.plot(tt, des[tt], color=getattr(st, 'LightBlue', '#7EA6E0'), lw=1.0, label='Seasonally adjusted series')
    tf = np.arange(len(y), len(y) + h)
    for f, k, ls in [(f_ses, 'SES', '-'), (f_holt, 'Holt', '-'), (f_damp, 'Damped', '--')]:
        ax.plot(tf, f, color={'SES': st.MainBlue, 'Holt': st.Orange, 'Damped': st.Forest}[k], lw=2.0, ls=ls, label=k)
    ax.set_xlabel('Hour index')
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch2_ses_holt_damped', save_it)
    # damped versus Holt by horizon on all series (sMAPE)
    sm = {k: smape_m4(test, F[k]).mean(axis=0) for k in ['SES', 'Holt', 'Damped']}
    comps = pd.Series([r['ets_model'] for r in R])
    return {'counts': meth.to_dict(), 'n_seasonal_ets': int(comps.str.endswith(',A)').sum() + comps.str.endswith(',M)').sum()),
            'n_damped': int(comps.str.contains('Ad').sum()), 'n_trend': int(comps.str.contains(',A').sum()),
            'n_mult_error': int(comps.str.startswith('ETS(M').sum()),
            'example': {'id': ids[i], 'seasonal': bool(seas),
                        'ses_alpha': float(m_ses['par'][0]), 'holt_alpha': float(m_holt['par'][0]),
                        'holt_beta': float(m_holt['par'][1]), 'damp_alpha': float(m_damp['par'][0]),
                        'damp_beta': float(m_damp['par'][1]), 'damp_phi': float(m_damp['par'][3]),
                        'aicc_ses': float(m_ses['aicc']), 'aicc_holt': float(m_holt['aicc']),
                        'aicc_damp': float(m_damp['aicc'])},
            'h48': {k: float(v[-1]) for k, v in sm.items()}, 'h1': {k: float(v[0]) for k, v in sm.items()}}


# =============================================================================
# 5. ARIMA AT SCALE
# =============================================================================
def fig_arima(save_it=True):
    ids, train, test = m4_hourly()
    F, R = m4_forecasts()
    o = pd.DataFrame([r['arima_order'] for r in R], columns=['p', 'q', 'P', 'Q', 'm', 'd', 'D'])
    lab = o.apply(lambda r: f"({r.p},{r.d},{r.q})({r.P},{r.D},{r.Q})", axis=1)
    top = lab.value_counts().head(10)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.bar(np.arange(len(top)), top.values, color=st.Forest)
    ax.set_xticks(np.arange(len(top)))
    ax.set_xticklabels(top.index, rotation=30, ha='right')
    ax.set_ylabel('Number of series')
    for xi, v in enumerate(top.values):
        ax.text(xi, v + 1, str(v), ha='center', fontsize=10)
    plt.tight_layout()
    save('aits_ch2_arima_orders', save_it)
    # ETS against ARIMA, series by series (sMAPE over the 48 hours)
    se = smape_m4(test, F['ETS']).mean(axis=1)
    sa = smape_m4(test, F['ARIMA']).mean(axis=1)
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.scatter(se, sa, s=10, color=st.MainBlue, label='One M4 hourly series')
    lo, hi = max(0.3, min(se.min(), sa.min())), max(se.max(), sa.max()) * 1.1
    ax.plot([lo, hi], [lo, hi], color=st.IDAred, lw=0.9, ls='--', label='Equal accuracy')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlabel('sMAPE of ETS (%)')
    ax.set_ylabel('sMAPE of ARIMA (%)')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch2_ets_arima', save_it)
    return {'top': top.to_dict(), 'n_D1': int((o.D == 1).sum()), 'n_d0': int((o.d == 0).sum()),
            'n_d1': int((o.d == 1).sum()), 'n_d2': int((o.d == 2).sum()),
            'n_seasonal_ar_ma': int(((o.P + o.Q) > 0).sum()), 'n_white': int(((o.p + o.q + o.P + o.Q) == 0).sum()),
            'median_pq': float((o.p + o.q).median()), 'share_arima_better': float(np.mean(sa < se)),
            'median_ratio': float(np.median(sa / se)), 'corr_log': float(np.corrcoef(np.log(se), np.log(sa))[0, 1])}


# =============================================================================
# 6. THE THETA METHOD
# =============================================================================
def ses_drift(y, h, alpha, l0z, a, b):
    """Theta forecast written as SES with drift (Hyndman and Billah 2003): SES of y with the alpha of theta line 2,
    started at l0 = (l0(line 2) + a)/2, plus b/2 (h - 1 + 1/alpha) and a transient term (1 - alpha)^n that vanishes."""
    y = np.asarray(y, dtype=float)
    n = len(y)
    l = 0.5 * (l0z + a)
    for v in y:
        l = alpha * v + (1 - alpha) * l
    hh = np.arange(1, h + 1)
    return l + 0.5 * b * (hh - 1 + 1 / alpha) - 0.5 * (1 - alpha) ** n * b * (1 - alpha) / alpha


def fig_theta(save_it=True):
    from statsforecast.models import Theta, OptimizedTheta, DynamicOptimizedTheta
    ids, train, test = m4_hourly()
    F, R = m4_forecasts()
    i = EX_THETA
    y = train[i]
    seas = seasonality_test(y, M4_M)
    Sx = decompose_mult(y, M4_M)[0] if seas else np.ones(len(y))
    des = y / Sx
    f, th = theta_classic(des, M4_H)
    n = len(des)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    tt = np.arange(1, n + 1)
    tf = np.arange(n + 1, n + M4_H + 1)
    w = tt > n - 10 * 24
    ax.plot(tt[w], des[w], color=st.MainBlue, lw=0.9, label='Seasonally adjusted series')
    ax.plot(np.r_[tt[w], tf], np.r_[th['line0_in'][w], th['line0_out']], color=st.Forest, lw=1.4,
            label='Theta line 0 (least-squares line)')
    ax.plot(tt[w], th['line2'][w], color=st.Orange, lw=0.8, label='Theta line 2 = 2y - line 0')
    ax.plot(tf, th['ses2'], color=st.Orange, lw=1.8, ls='--', label='SES of theta line 2')
    ax.plot(tf, f, color=st.IDAred, lw=2.0, label='Theta forecast (average)')
    ax.set_xlabel('Hour index')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch2_theta_lines', save_it)
    # Hyndman and Billah (2003): the classic Theta forecast equals SES with drift b/2, checked on every series
    diffs = []
    for y in train:
        s = seasonality_test(y, M4_M)
        d = y / (decompose_mult(y, M4_M)[0] if s else 1.0)
        ft, t2 = theta_classic(d, M4_H)
        f_hb = np.maximum(ses_drift(d, M4_H, t2['alpha'], t2['l0'], t2['a'], t2['b']), 0)
        diffs.append(float(np.max(np.abs(f_hb - ft) / np.abs(ft).clip(1e-9))))
    # standard, optimised and dynamic optimised Theta (Fiorucci et al. 2016), with the same seasonal adjustment
    def run():
        from joblib import Parallel, delayed

        def one(y):
            return {type(M).__name__: np.asarray(M.fit(y).predict(M4_H)['mean'], float).tolist()
                    for M in [Theta(season_length=M4_M), OptimizedTheta(season_length=M4_M),
                              DynamicOptimizedTheta(season_length=M4_M)]}
        return Parallel(n_jobs=N_JOBS)(delayed(one)(y) for y in train)
    TV = _cached('m4_hourly_theta_variants', run)
    G = {'Classic Theta (M4)': F['Theta'],
         'Standard Theta model': np.array([r['Theta'] for r in TV]),
         'Optimised Theta (OTM)': np.array([r['OptimizedTheta'] for r in TV]),
         'Dynamic optimised Theta (DOTM)': np.array([r['DynamicOptimizedTheta'] for r in TV]),
         'Naive2': F['Naive2']}
    S = m4_scores(train, test, G)
    keys = [k for k in G if k != 'Naive2']
    short = {'Classic Theta (M4)': 'Classic (M4)', 'Standard Theta model': 'STM', 'Optimised Theta (OTM)': 'OTM',
             'Dynamic optimised Theta (DOTM)': 'DOTM'}
    fig, ax = plt.subplots(figsize=(9, 3.4))
    x = np.arange(len(keys))
    ax.bar(x - 0.2, [S[k]['sMAPE'] / S['Naive2']['sMAPE'] for k in keys], 0.4, color=st.MainBlue,
           label='sMAPE relative to Naive2')
    ax.bar(x + 0.2, [S[k]['MASE'] / S['Naive2']['MASE'] for k in keys], 0.4, color=st.IDAred,
           label='MASE relative to Naive2')
    ax.axhline(1, color=st.DarkText, lw=0.8, ls='--')
    ax.set_xticks(x)
    ax.set_xticklabels([short[k] for k in keys])
    ax.set_ylabel('Ratio to Naive2')
    ax.set_ylim(0.9, 1.05)
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch2_theta_variants', save_it)
    return {'example': {'id': ids[i], 'a': th['a'], 'b': th['b'], 'alpha': th['alpha']},
            'hb_maxreldiff': float(np.max(diffs)), 'hb_median': float(np.median(diffs)),
            'scores': S}


# =============================================================================
# 7. FORECAST COMBINATIONS
# =============================================================================
POOL = ['SES', 'Holt', 'Damped', 'Theta', 'ETS', 'ARIMA', 'sNaive']


def fig_comb(save_it=True):
    ids, train, test = m4_hourly()
    F, R = m4_forecasts()
    base = m4_scores(train, test, {'Naive2': F['Naive2']})['Naive2']
    sc = np.array([mase_scale(x) for x in train])[:, None]

    def owa(f):
        return 0.5 * (np.mean(smape_m4(test, f)) / base['sMAPE'] + np.mean(np.abs(test - f) / sc) / base['MASE'])
    rows = []
    for k in range(1, len(POOL) + 1):
        for c in itertools.combinations(POOL, k):
            rows.append((k, '+'.join(c), owa(np.mean([F[j] for j in c], axis=0))))
    T = pd.DataFrame(rows, columns=['k', 'members', 'OWA'])
    rng = np.random.default_rng(SEED)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.scatter(T.k + rng.uniform(-0.12, 0.12, len(T)), T.OWA, s=12, color=st.MainBlue, label='One equal-weight combination')
    med = T.groupby('k').OWA.median()
    ax.plot(med.index, med.values, color=st.IDAred, marker='o', lw=1.6, label='Median over the combinations of that size')
    best1 = T[T.k == 1].OWA.min()
    ax.axhline(best1, color=st.Forest, lw=1.0, ls='--', label='Best single method')
    ax.set_xlabel('Number of methods combined')
    ax.set_ylabel('OWA, M4 Hourly')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch2_comb_size', save_it)
    T1 = T[T.k == 1].set_index('members').OWA.to_dict()
    best = T.loc[T.OWA.idxmin()]
    return {'single': T1, 'median_by_k': med.to_dict(), 'max_by_k': T.groupby('k').OWA.max().to_dict(),
            'min_by_k': T.groupby('k').OWA.min().to_dict(), 'best': {'members': best.members, 'OWA': float(best.OWA)},
            'all7': float(T[T.k == len(POOL)].OWA.iloc[0]), 'n_comb': int(len(T)),
            'share_beats_best_single': float(np.mean(T[T.k >= 2].OWA < best1)),
            'ets_arima_theta': float(T[T.members == 'Theta+ETS+ARIMA'].OWA.iloc[0]),
            'ses_holt_damped': float(T[T.members == 'SES+Holt+Damped'].OWA.iloc[0])}


def optimal_weight(s1, s2, rho):
    """Bates and Granger (1969): weight of forecast 1 minimising the variance of w e1 + (1 - w) e2."""
    c = rho * s1 * s2
    return (s2 ** 2 - c) / (s1 ** 2 + s2 ** 2 - 2 * c)


def fig_puzzle(save_it=True):
    """Two unbiased forecasts with error standard deviations s1, s2 and correlation rho: the expected squared error of
    the combination with the weight estimated on T past errors, against equal weights and the optimal weight."""
    s1, s2, rho = PUZZLE['s1'], PUZZLE['s2'], PUZZLE['rho']
    C = np.array([[s1 ** 2, rho * s1 * s2], [rho * s1 * s2, s2 ** 2]])
    w_opt = optimal_weight(s1, s2, rho)
    mse = lambda w: w ** 2 * C[0, 0] + (1 - w) ** 2 * C[1, 1] + 2 * w * (1 - w) * C[0, 1]   # noqa: E731
    rng = np.random.default_rng(SEED)
    L = np.linalg.cholesky(C)
    est = []
    for T in PUZZLE_T:
        e = rng.standard_normal((PUZZLE_REPS, T, 2)) @ L.T
        v1, v2 = np.mean(e[:, :, 0] ** 2, 1), np.mean(e[:, :, 1] ** 2, 1)
        c12 = np.mean(e[:, :, 0] * e[:, :, 1], 1)
        w = (v2 - c12) / (v1 + v2 - 2 * c12)
        est.append(float(np.mean(mse(w)) / mse(0.5)))
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(PUZZLE_T, est, color=st.IDAred, marker='o', label='Estimated optimal weight')
    ax.axhline(1, color=st.MainBlue, lw=1.4, label='Equal weights (1/2, 1/2)')
    ax.axhline(mse(w_opt) / mse(0.5), color=st.Forest, lw=1.4, ls='--', label='True optimal weight')
    ax.set_xscale('log')
    ax.set_xticks(PUZZLE_T)
    ax.set_xticklabels([str(t) for t in PUZZLE_T])
    ax.set_xlabel('Number of past errors used to estimate the weight (T)')
    ax.set_ylabel('MSE relative to equal weights')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch2_puzzle', save_it)
    cross = next((T for T, r in zip(PUZZLE_T, est) if r < 1), None)
    return {'w_opt': float(w_opt), 'gain_opt': float(100 * (1 - mse(w_opt) / mse(0.5))), 'ratio': dict(zip(map(str, PUZZLE_T), est)),
            'cross': cross, 'reps': PUZZLE_REPS, **PUZZLE, 'mse_eq': float(mse(0.5)), 'mse_opt': float(mse(w_opt))}


# =============================================================================
# 8. THE ROMANIAN LOAD UNDER THE AITS PROTOCOL
# =============================================================================
class M4Method:
    """One M4 benchmark (or automatic ETS / ARIMA) as a model of the backtest harness: fitted on the training window
    at every origin (refit_every = 1), forecasts from the end of that window."""
    _store = {}

    def __init__(self, method, m=24, name=None):
        self.method, self.m = method, m
        self.name = name or method

    def fit(self, y):
        self.y = np.asarray(y, dtype=float)
        return self

    def predict(self, hist, H):
        key = (self.m, len(hist), float(self.y[-1]), float(self.y[0]), H)
        if self.method in ('ETS', 'ARIMA'):
            k2 = (self.method,) + key
            if k2 not in M4Method._store:
                M4Method._store[k2] = (auto_ets if self.method == 'ETS' else auto_arima)(self.y, H, self.m)[0]
            return M4Method._store[k2]
        if key not in M4Method._store:
            M4Method._store[key] = m4_benchmarks(self.y, H, self.m, r_lagmax=False)
        return M4Method._store[key][0][self.method]


def load_frame():
    s = ro_load_series()
    df = pd.DataFrame({'y': s.values}, index=s.index)
    df['hour'] = df.index.hour
    df['dow'] = df.index.dayofweek
    df['day'] = df.index.normalize()
    hol = ro_holidays(range(df.index[0].year, df.index[-1].year + 1))
    df['hol'] = df['day'].isin(hol).astype(int)
    return df


def load_origins(df):
    pos = np.where((df['hour'].values == 23) & (df.index >= pd.Timestamp(LOAD_EVAL) - pd.Timedelta(hours=1)))[0]
    pos = pos[pos + LOAD_H <= len(df) - 1]
    return pos[::LOAD_STEP]


LOAD_MODELS = [('Seasonal naive (24)', None), ('Seasonal naive (168)', None), ('Naive2', 24), ('SES', 24),
               ('Theta', 24), ('Comb', 24), ('Naive2', 168), ('SES', 168), ('Theta', 168), ('Comb', 168),
               ('ETS', 24), ('ARIMA', 24)]


def _load_name(k, m):
    return k if m is None else f'{k} (m = {m})'


def _load_ets_arima(y, org):
    """ETS and ARIMA forecasts at every origin (parallel; cached)."""
    from joblib import Parallel, delayed

    def one(t):
        end = t + 1 - ISSUE_GAP                                    # last observation: hour 11:00 of d-1
        tr = y[max(0, end - LOAD_WIN):end]
        H = LOAD_H + ISSUE_GAP
        return {'ETS': auto_ets(tr, H, 24)[0].tolist(), 'ARIMA': auto_arima(tr, H, 24)[0].tolist()}
    return Parallel(n_jobs=N_JOBS)(delayed(one)(int(t)) for t in org)


def fig_load(save_it=True):
    df = load_frame()
    y = df['y'].values
    org = load_origins(df)
    EA = _cached(f'load_ets_arima_gap{ISSUE_GAP}_{len(org)}_{int(org[-1])}', _load_ets_arima, y, org)
    look = {int(t) - ISSUE_GAP: r for t, r in zip(org, EA)}
    models = {}
    for k, m in LOAD_MODELS:
        nm = _load_name(k, m)
        if k.startswith('Seasonal naive'):
            models[nm] = bt.SeasonalNaive(24 if '24' in k else 168)
        elif k in ('ETS', 'ARIMA'):
            models[nm] = bt.FunctionModel(f=lambda h, H, k=k: np.array(look[len(h) - 1][k]), name=nm)
        else:
            models[nm] = M4Method(k, m, nm)
    res = bt.backtest(y, models, org, H=LOAD_H, window='sliding', size=LOAD_WIN, m=24, gap=ISSUE_GAP, scale_size=SCALE_H)
    S = bt.summary(res, ['MAE', 'RMSE', 'sMAPE', 'MASE', 'RMSSE'])
    rel = bt.relative(res, 'MAE', ref='Seasonal naive (168)')
    fig, ax = plt.subplots(figsize=(9, 3.9))
    names = list(S.index)
    cols = [st.MainBlue, st.MainBlue] + [st.Amber] * 4 + [st.IDAred] * 4 + [st.Forest] * 2
    ax.barh(np.arange(len(names))[::-1], S['MASE'].values, color=cols)
    for yi, v in zip(np.arange(len(names))[::-1], S['MASE'].values):
        ax.text(v + 0.01, yi, f'{v:.3f}', va='center', fontsize=9.5)
    ax.set_yticks(np.arange(len(names))[::-1])
    ax.set_yticklabels(names)
    ax.set_xlabel('MASE (scale: seasonal naive, m = 24, 364 days before the issue time)')
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=st.MainBlue, label='Baselines of Chapter 1'),
                       Patch(color=st.Amber, label='M4 benchmarks, m = 24'),
                       Patch(color=st.IDAred, label='M4 benchmarks, m = 168'),
                       Patch(color=st.Forest, label='Automatic ETS and ARIMA, m = 24')],
              loc='upper center', bbox_to_anchor=(0.45, -0.17), ncol=2, frameon=False)
    plt.tight_layout()
    save('aits_ch2_load_bench', save_it)
    ph = bt.per_horizon(res, 'MAE') * 1000
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for nm, c, ls in [('Seasonal naive (168)', st.MainBlue, '--'), ('Theta (m = 24)', st.Amber, '-'),
                      ('Theta (m = 168)', st.IDAred, '-'), ('Comb (m = 168)', st.Crimson, '-'),
                      ('ETS (m = 24)', st.Forest, '-'), ('ARIMA (m = 24)', st.Purple, '-')]:
        ax.plot(ph.columns - 1, ph.loc[nm].values, color=c, ls=ls, marker='o', ms=2.5, label=nm)
    ax.set_xlabel('Hour of the target day (forecasts issued at 12:00 of the previous day)')
    ax.set_ylabel('MAE (MW)')
    ax.set_xticks([0, 4, 8, 12, 16, 20, 23])
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch2_load_horizon', save_it)
    ev = df[df.index >= pd.Timestamp(LOAD_EVAL)].pivot_table(index='day', columns='hour', values='y')
    chg = 100 * (ev / ev.shift(1) - 1).abs().mean()                 # mean absolute day-to-day change by hour (%)
    return {'n_origins': int(len(org)), 'first': day_str(df.index[org[0] + 1]), 'last': day_str(df.index[org[-1] + 1]),
            'chg11': float(chg[11]), 'chg23': float(chg[23]),
            'table': {k: {mm: float(S.loc[k, mm]) for mm in S.columns} for k in S.index},
            'gm_rel': rel['gmean'].to_dict(), 'mae_mw': {k: 1000 * float(S.loc[k, 'MAE']) for k in S.index},
            'h24': {k: float(ph.loc[k, 24]) for k in ph.index}, 'h1': {k: float(ph.loc[k, 1]) for k in ph.index}}


# =============================================================================
# 9. WHY MACHINE LEARNING ONCE LOST: LOCAL AND GLOBAL NETWORKS
# =============================================================================
def windows(y, L=ML_L, H=M4_H, stride=1):
    """Training windows of one series: inputs of length L and the next H values, both divided by the mean of the
    inputs (the scale is known at the forecast origin)."""
    X, Y = [], []
    for e in range(L, len(y) - H + 1, stride):
        s = np.mean(y[e - L:e])
        X.append(y[e - L:e] / s)
        Y.append(y[e:e + H] / s)
    return np.array(X), np.array(Y)


def net(seed=SEED, hidden=(256,)):
    from sklearn.neural_network import MLPRegressor
    return MLPRegressor(hidden_layer_sizes=hidden, activation='relu', solver='adam', learning_rate_init=1e-3,
                        max_iter=200, early_stopping=True, validation_fraction=0.1, n_iter_no_change=10,
                        random_state=seed)


def forecast_net(model, y):
    s = np.mean(y[-ML_L:])
    return model.predict((y[-ML_L:] / s)[None, :])[0] * s


def global_forecasts(train, idx):
    """One global network (average of ML_SEEDS random starts) on the windows of the series idx, applied to all series."""
    X, Y = zip(*[windows(train[i], stride=ML_STRIDE) for i in idx])
    X, Y = np.vstack(X), np.vstack(Y)
    f = []
    for seed in range(ML_SEEDS):
        mod = net(seed=SEED + seed).fit(X, Y)
        f.append([forecast_net(mod, y) for y in train])
    return np.mean(f, axis=0), int(len(X)), mod


def _local_one(y):
    """The same network fitted to the windows of one series only (average of ML_SEEDS random starts)."""
    X, Y = windows(y, stride=1)
    return np.mean([forecast_net(net(seed=SEED + s).fit(X, Y), y) for s in range(ML_SEEDS)], axis=0).tolist()


def fig_ml(save_it=True):
    ids, train, test = m4_hourly()
    F, R = m4_forecasts()

    def run_local():
        from joblib import Parallel, delayed
        return Parallel(n_jobs=N_JOBS)(delayed(_local_one)(y) for y in train)
    LOC = np.array(_cached('m4_hourly_local_net', run_local))
    rng = np.random.default_rng(SEED)
    perm = rng.permutation(len(train))

    def run_global():
        out = {}
        for k in GLOBAL_SIZES:
            f, nwin, mod = global_forecasts(train, perm[:k])
            out[str(k)] = {'f': f.tolist(), 'n_windows': nwin, 'n_par': int(sum(c.size for c in mod.coefs_) +
                                                                            sum(c.size for c in mod.intercepts_))}
        return out
    GL = _cached('m4_hourly_global_net', run_global)
    G = {f'Global, {k} series': np.array(GL[str(k)]['f']) for k in GLOBAL_SIZES}
    S = m4_scores(train, test, {'Naive2': F['Naive2'], 'Theta': F['Theta'], 'Comb': F['Comb'], 'ETS': F['ETS'],
                                'ARIMA': F['ARIMA'], 'MLP (M4 benchmark)': F['MLP'], 'Local network': LOC, **G})
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.plot(GLOBAL_SIZES, [S[f'Global, {k} series']['OWA'] for k in GLOBAL_SIZES], color=st.IDAred, marker='o',
            lw=1.8, label='Global network (one model, windows of k series)')
    for k, c, ls in [('Local network', st.Purple, '-'), ('MLP (M4 benchmark)', st.Amber, ':'),
                     ('Theta', st.MainBlue, '--'), ('ETS', st.Forest, '--'), ('ARIMA', st.Teal, '-.')]:
        ax.axhline(S[k]['OWA'], color=c, ls=ls, lw=1.3, label=k + (', one per series' if k == 'Local network' else ''))
    ax.set_xscale('log')
    ax.set_xticks(GLOBAL_SIZES)
    ax.set_xticklabels([str(k) for k in GLOBAL_SIZES])
    ax.set_xlabel('Number of series in the training set of the global network (k)')
    ax.set_ylabel('OWA, M4 Hourly (all 414 series)')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch2_ml_local_global', save_it)
    nloc = windows(train[0], stride=1)[0].shape[0]
    return {'scores': S, 'n_windows': {k: GL[str(k)]['n_windows'] for k in GLOBAL_SIZES},
            'n_par': GL[str(GLOBAL_SIZES[-1])]['n_par'], 'n_local_windows_700': int(nloc),
            'n_local_windows_960': int(windows(train[[len(x) for x in train].index(960)], stride=1)[0].shape[0]),
            'L': ML_L, 'stride': ML_STRIDE}


# =============================================================================
# 10. WORKED EXAMPLES
# =============================================================================
def worked():
    out = {}
    # SES recursion on a small series
    y = np.array([10., 12, 11, 13, 12, 14])
    a, l = 0.3, 10.0
    lev = []
    for v in y:
        l = a * v + (1 - a) * l
        lev.append(l)
    out['ses'] = {'y': y.tolist(), 'alpha': a, 'l0': 10.0, 'levels': lev, 'f': lev[-1],
                  'w': [a * (1 - a) ** j for j in range(4)]}
    # damped trend forecast
    L0, B0, phi = 100.0, 2.0, 0.9
    out['damped'] = {'l': L0, 'b': B0, 'phi': phi,
                     'f': {str(h): L0 + B0 * sum(phi ** j for j in range(1, h + 1)) for h in (1, 2, 5, 10, 48)},
                     'limit': L0 + B0 * phi / (1 - phi), 'holt10': L0 + 10 * B0}
    # theta line of a short series
    y = np.array([20., 23, 22, 26, 25, 28])
    t = np.arange(1, 7)
    b, a0 = np.polyfit(t, y, 1)
    line0 = a0 + b * t
    out['theta'] = {'y': y.tolist(), 'a': float(a0), 'b': float(b), 'line0': line0.tolist(),
                    'line2': (2 * y - line0).tolist(), 'line0_7': float(a0 + 7 * b),
                    'mean_line2': float(np.mean(2 * y - line0))}
    # two-forecast weights
    s1, s2, rho = 2.0, 3.0, 0.3
    w = optimal_weight(s1, s2, rho)
    v = lambda w: w ** 2 * s1 ** 2 + (1 - w) ** 2 * s2 ** 2 + 2 * w * (1 - w) * rho * s1 * s2   # noqa: E731
    out['bg'] = {'s1': s1, 's2': s2, 'rho': rho, 'w': float(w), 'var_opt': float(v(w)), 'var_eq': float(v(0.5)),
                 'var1': s1 ** 2, 'var2': s2 ** 2}
    # size of the ARIMA model space of auto.arima (max p, q = 5, P, Q = 2, p + q + P + Q <= 5) for given d, D
    orders = [(p, q, P, Q) for p in range(6) for q in range(6) for P in range(3) for Q in range(3) if p + q + P + Q <= 5]
    out['arima_space'] = {'orders': len(orders), 'with_const': 2 * len(orders), 'start_models': 4, 'max_moves': 13}
    return out


# =============================================================================
# MAIN
# =============================================================================
STEPS = [('competitions', fig_competitions), ('m4data', fig_m4data), ('m4bench', fig_m4bench), ('ets', fig_ets),
         ('arima', fig_arima), ('theta', fig_theta), ('comb', fig_comb), ('puzzle', fig_puzzle), ('load', fig_load),
         ('ml', fig_ml), ('worked', worked)]

if __name__ == '__main__':
    st.apply()
    only = sys.argv[1:]
    path = os.path.join(HERE, 'ch2_numbers.json')
    N = json.load(open(path)) if os.path.exists(path) else {}
    for name, f in STEPS:
        if only and name not in only:
            continue
        print(name)
        N[name] = f()
        with open(path, 'w') as fh:
            json.dump(N, fh, indent=1, default=float)
    print('written ch2_numbers.json')
