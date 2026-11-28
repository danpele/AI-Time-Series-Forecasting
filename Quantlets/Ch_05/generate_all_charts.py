"""
generate_all_charts.py -- charts and numbers of Chapter 5 (AITS): conformal prediction for time series
======================================================================================================
Course data (aits_data.py), conformal methods and scoring of fm_core.py, chart style (aits_style.py). Every number on
the slides comes from here (Quantlets/Ch_05/ch5_numbers.json).
  * split     -- split conformal calibration of the quantile LightGBM of Chapter 4 on the Romanian day-ahead load
                 (conformalized quantile regression, Romano, Patterson and Candes 2019); worked example of the
                 conformal quantile;
  * drift     -- Romanian day-ahead electricity prices: an autoregressive expert model
                 and a split conformal interval calibrated once; local coverage through the 2021-2023 energy crisis;
  * weighted  -- rolling and weighted (non-exchangeable, Barber et al. 2023) calibration on the same scores;
  * enbpi     -- EnbPI (Xu and Xie 2021, Algorithm 1 and Section 5.1) on the Romanian hourly load of 2025: ridge and
                 random forest, B = 30, the first 20% of the year for training, against split conformal;
  * aci       -- adaptive conformal inference (Gibbs and Candes 2021, Section 2.2) on the volatility of NVIDIA and
                 Bitcoin: GARCH(1,1) on the last 1250 days, scores |V - s2| / s2, gamma = 0.005, local coverage;
  * gamma     -- the step size of ACI on the electricity prices;
  * pid       -- quantile tracking and conformal PID control (Angelopoulos, Candes and Tibshirani 2023) on the prices;
  * compare   -- all methods on the prices and on the load: coverage, width, interval score, local coverage, coverage
                 by hour and by volatility regime, Kupiec and Christoffersen tests of the misses;
  * de        -- second case study: the comparison on the day-ahead prices of the bidding zone Germany-Luxembourg;
  * fm        -- zero-shot quantiles of Chronos-2, TimesFM 2.5 and TiRex on the day-ahead load: raw coverage of the
                 0.1-0.9 interval and its conformalised versions (rolling CQR, ACI);
  * mini      -- the mini-case of the last section: long-run coverage of ACI against its worst month.
Output: charts/aits_ch5_*.pdf/.png, Quantlets/Ch_05/ch5_numbers.json
Run:  python3 Quantlets/Ch_05/generate_all_charts.py [name ...]
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402
from scipy import optimize, signal, stats                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import aits_style as st                                            # noqa: E402
import fm_core as fm                                               # noqa: E402
from aits_data import DATA_DIR, DATA_RAW, _get, read_market, ro_load_series   # noqa: E402

warnings.filterwarnings('ignore')
SEED = 2026
ALPHA = 0.1                            # miscoverage level of the chapter: 90% intervals
CACHE = os.path.join(HERE, '_cache')   # intermediate results of the chapter

# --- Romanian day-ahead electricity prices (Energy-Charts, Fraunhofer ISE): downloaded at run time, cached locally ----
PRICE_API = 'https://api.energy-charts.info/price?bzn=RO&start={a}&end={b}'
PRICE_START = '2018-10-01'            # first day of the prices used (the expert model needs 371 days before 2020)
PRICE_END = '2026-11-12'               # last day of the prices used (the last day of the saved load)
PRICE_FILE = os.path.join('energy', '_parts', 'ro_price_hourly.csv')   # local cache, not in the repository
DE_FILE = 'energy/de_price_hourly.csv'   # second market: bidding zone Germany-Luxembourg (Bundesnetzagentur | SMARD.de, CC BY 4.0)
PRICE_WIN = 364                        # estimation window of the expert model (days)
PRICE_CAL = ('2020-01-01', '2020-12-31')   # calibration year of the split conformal interval
PRICE_TEST = '2021-01-01'              # first test day
LOCAL_DAYS = 90                        # window of the local coverage (days)
ROLL_DAYS = 364                        # rolling calibration window (days)
RHO = 0.99                             # decay of the weights of non-exchangeable conformal (Barber et al. 2023)
GAMMA = 0.005                          # step size of ACI (Gibbs and Candes 2021)

# --- Romanian day-ahead load: forecasts of Chapters 3 and 4 and of the foundation models, saved once -------------------
LOAD_FILE = 'energy/ro_load_ch5_forecasts.npz'
LOAD_CAL = 182                         # calibration days of the split conformal interval of the load
FM_NAMES = ['Chronos-2', 'TimesFM 2.5', 'TiRex']
FM_CTX = 24 * 56                       # context of the foundation models: the last 8 weeks before the issue time
FM_RELEASE = {'TiRex': '2025-05-26', 'TimesFM 2.5': '2025-09-02', 'Chronos-2': '2025-10-30'}   # first release of the weights
FM_AFTER = '2025-11-01'                # first target day after the release of all three models
FM_TAUS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
FM_ALPHA = 0.2                         # the 0.1-0.9 interval of the foundation models: 80%
FM_CAL = 91                            # rolling calibration window of the foundation-model intervals (days)

# --- EnbPI (Xu and Xie 2021, Section 5.1) -----------------------------------------------------------------------------
ENB_YEAR = '2025'
ENB_TRAIN = 0.2                        # share of the year used for training
ENB_B = 30                             # bootstrap models
ENB_LAGS = 24                          # inputs: the last 24 hourly values

# --- ACI (Gibbs and Candes 2021, Section 2.2) -------------------------------------------------------------------------
ACI_FIT = 1250                         # days used to fit the GARCH(1,1) model and to form the score quantile
ACI_LOCAL = 500                        # window of the local coverage (days)
ACI_ASSETS = {'NVIDIA': 'NVDA.US', 'Bitcoin': 'BTC-USD.CC'}
ACI_START = {'NVIDIA': '1999-01-22', 'Bitcoin': '2014-09-17'}

COL = {'Split conformal': st.IDAred, 'Rolling window': st.Amber, 'Weighted': st.Purple, 'ACI': st.MainBlue,
       'Quantile tracking': st.Teal, 'Conformal PID': st.Forest, 'EnbPI': st.Orange, 'Raw': st.Crimson}


def save(name, save_it=True):
    st.check_no_grey(plt.gcf())
    if save_it:
        st.save_fig(name)
    else:
        plt.show()
        plt.close()


def _npz(name, fn):
    """Cached dictionary of arrays (Quantlets/Ch_05/_cache/<name>.npz)."""
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name + '.npz')
    if os.path.exists(p):
        z = np.load(p, allow_pickle=False)
        return {k: z[k] for k in z.files}
    r = fn()
    np.savez_compressed(p, **r)
    return r


def _data_file(rel):
    """Local path of a file of data/ of the AITS repository; downloaded from the raw GitHub URL if it is missing."""
    path = os.path.join(DATA_DIR, rel)
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'wb').write(_get(DATA_RAW + rel))
    return path


# =============================================================================
# 1. DATA
# =============================================================================
def download_ro_price(start=PRICE_START, end=PRICE_END, path=None):
    """Download the Romanian day-ahead prices from Energy-Charts (EUR/MWh; hourly values, quarter-hourly from 1 October
    2025; UTC; no key), convert to local time (Europe/Bucharest) and average within each hour. Each local day becomes
    one row of 24 values: on the spring DST day the missing hour is interpolated from its neighbours, on the autumn
    DST day the repeated hour is the mean of its two occurrences. The table is kept in a local cache only (the terms of
    the source for this bidding zone allow private and internal use): it is not part of the course repository."""
    parts = []
    for y in range(int(start[:4]), int(end[:4]) + 1):               # one request per year
        a = f'{y - 1}-12-31' if y > int(start[:4]) else str((pd.Timestamp(start) - pd.Timedelta(days=1)).date())
        b = min(str((pd.Timestamp(end) + pd.Timedelta(days=1)).date()), f'{y + 1}-01-01')
        d = json.loads(_get(PRICE_API.format(a=a, b=b)))
        parts.append(pd.Series(d['price'], index=pd.to_datetime(d['unix_seconds'], unit='s', utc=True), dtype=float))
    s = pd.concat(parts).sort_index()
    s = s[~s.index.duplicated()].dropna().tz_convert('Europe/Bucharest')
    df = pd.DataFrame({'y': s.values, 'day': s.index.tz_localize(None).normalize(), 'hour': s.index.hour})
    tab = df.groupby(['day', 'hour'])['y'].mean().unstack('hour').loc[start:end]
    tab = tab.interpolate(axis=1, limit_direction='both')
    tab.index.name = 'date'
    tab.columns = [f'h{h:02d}' for h in tab.columns]
    path = path or os.path.join(DATA_DIR, PRICE_FILE)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tab.round(2).to_csv(path)
    return tab


def ro_price_hourly():
    """Romanian day-ahead electricity prices (EUR/MWh), local time: a days x 24 table (columns 0..23). Read from the
    local cache; downloaded from Energy-Charts on the first call."""
    path = os.path.join(DATA_DIR, PRICE_FILE)
    tab = pd.read_csv(path, index_col='date', parse_dates=True) if os.path.exists(path) else download_ro_price()
    tab.columns = range(24)
    return tab


def de_price_hourly():
    """Day-ahead electricity prices of the bidding zone Germany-Luxembourg (EUR/MWh), local time: a days x 24 table
    (columns 0..23) from data/energy of the AITS repository (Energy-Charts; Bundesnetzagentur | SMARD.de, CC BY 4.0)."""
    tab = pd.read_csv(_data_file(DE_FILE), index_col='date', parse_dates=True)
    tab.columns = range(24)
    return tab


def open_prices(symbol, start):
    """Daily open prices of a market series (EODHD), adjusted for splits and dividends with the ratio of the adjusted
    to the unadjusted close."""
    t = read_market(symbol).loc[start:]
    t = t[(t['open'] > 0) & (t['close'] > 0)]
    if not symbol.endswith('.CC'):
        t = t[t.index.dayofweek < 5]
    return (t['open'] * t['adjusted_close'] / t['close']).rename(symbol)


def load_forecasts():
    """The day-ahead forecasts of the Romanian load used in this chapter (GW; issue at 12:00 of d-1, the 24 hours of d),
    saved once in data/energy:
      days_all, Y_all, F_all -- observations and the pooled LightGBM point forecast of Chapter 3, from 10 January 2024;
      days, Y, F             -- the same from 1 January 2025 (the forecast days of Chapter 4);
      QLO, QHI               -- the 0.05 and 0.95 quantiles of the quantile LightGBM of Chapter 4 (sorted);
      QG10, QG90             -- its 0.1 and 0.9 quantiles;
      fm_<model>             -- the zero-shot deciles 0.1, ..., 0.9 of the foundation models (days x 24 x 9)."""
    z = np.load(_data_file(LOAD_FILE), allow_pickle=False)
    out = {k: z[k] for k in z.files}
    out['days'] = pd.DatetimeIndex(out['days'])
    out['days_all'] = pd.DatetimeIndex(out['days_all'])
    return out


def build_load_file():
    """Write data/energy/ro_load_ch5_forecasts.npz from the backtests of Chapter 4 (pooled LightGBM, quantile LightGBM)
    and the zero-shot quantile forecasts of the foundation models (CPU). Run once, inside the repository."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('aits_ch4_charts', os.path.join(HERE, '..', 'Ch_04', 'generate_all_charts.py'))
    g4 = importlib.util.module_from_spec(spec)
    sys.modules['aits_ch4_charts'] = g4
    spec.loader.exec_module(g4)
    df, cal, y, org_all, org = g4.load_setup()
    P = g4.run_point(y, cal, org_all)
    qm = g4.run_quantile_models(y, cal, org)
    QG = np.sort(qm['QG'], axis=-1)
    sel = np.isin(P['org'], org)
    out = {'days_all': np.array(df.index[org_all + 1].strftime('%Y-%m-%d'), dtype='U10'),
           'Y_all': P['Y'].astype(np.float32), 'F_all': P['F'].astype(np.float32),
           'days': np.array(df.index[org + 1].strftime('%Y-%m-%d'), dtype='U10'),
           'Y': P['Y'][sel].astype(np.float32), 'F': P['F'][sel].astype(np.float32),
           'QLO': QG[..., 0].astype(np.float32), 'QHI': QG[..., 18].astype(np.float32),
           'QG10': QG[..., 1].astype(np.float32), 'QG90': QG[..., 17].astype(np.float32)}
    last = org - g4.ISSUE_GAP                                      # hour 11 of d-1: the last complete hour at 12:00
    ctx = [y[t - FM_CTX + 1:t + 1] for t in last]
    for name in FM_NAMES:
        q = _npz('fm_' + name.replace(' ', '_').replace('.', ''),
                 lambda: {'q': fm.fm_forecast(name, ctx, 24 + g4.ISSUE_GAP, FM_TAUS)[:, g4.ISSUE_GAP:].astype(np.float32)})
        out['fm_' + name] = q['q']
    path = os.path.join(DATA_DIR, LOAD_FILE)
    np.savez_compressed(path, **out)
    return path


# =============================================================================
# 2. CONFORMAL METHODS FOR A STREAM OF SCORES
# =============================================================================
def online_cp(s, alpha, method='rolling', start=250, window=None, rho=RHO, gamma=GAMMA, eta=None, delay=0):
    """Online conformal thresholds q_t for a stream of scores s_t; the interval at time t is {y : s_t(y) <= q_t} and
    the miss indicator is err_t = 1{s_t > q_t}. The threshold of time t uses the scores up to time t - 1 - delay
    (delay = 0: the last score is known when the next forecast is issued; delay = 1: day-ahead load, where the scores
    of day d-1 are not complete at 12:00 of d-1).
    method: 'static'   split conformal on the first `start` scores, never updated;
            'rolling'  conformal quantile of the last `window` known scores (all known scores if window is None);
            'weighted' weights rho^(age) on the known scores (non-exchangeable conformal, Barber et al. 2023);
            'aci'      adaptive conformal inference (Gibbs and Candes 2021): alpha_{t+1} = alpha_t + gamma (alpha - err_t),
                       threshold = conformal quantile of the last `window` known scores at level 1 - alpha_t;
            'qt'       quantile tracking (Angelopoulos, Candes and Tibshirani 2023): q_{t+1} = q_t + eta (err_t - alpha).
    Returns (q, alpha_t): arrays of the length of s, NaN before `start`."""
    s = np.asarray(s, float)
    T = len(s)
    q = np.full(T, np.nan)
    at = np.full(T, np.nan)
    err = np.zeros(T)
    a_t = alpha
    q_static = fm.conformal_quantile(s[:start], alpha)
    q_t = q_static
    if eta is None:
        eta = 0.05 * np.max(s[:start])
    for t in range(start, T):
        m = t - delay                                   # the scores s[:m] are known at the issue of forecast t
        if m - 1 >= start:                              # feedback: the newly known miss indicator
            a_t = a_t + gamma * (alpha - err[m - 1])
            q_t = q_t + eta * (err[m - 1] - alpha)
        past = s[:m] if window is None else s[max(0, m - window):m]
        if method == 'static':
            q[t] = q_static
        elif method == 'rolling':
            q[t] = fm.conformal_quantile(past, alpha)
        elif method == 'weighted':
            q[t] = fm.conformal_quantile(s[:m], alpha, weights=rho ** np.arange(m, 0, -1))
        elif method == 'aci':
            at[t] = a_t
            q[t] = np.inf if a_t <= 0 else (-np.inf if a_t >= 1 else fm.conformal_quantile(past, a_t))
        else:
            q[t] = q_t
        err[t] = float(s[t] > q[t])
    return q, at


def stream(S, alpha, method, start, **kw):
    """online_cp for every column of a score matrix S (days x hours): one stream per hour of the day."""
    return np.column_stack([online_cp(S[:, j], alpha, method, start, **kw)[0] for j in range(S.shape[1])])


def evaluate(S, Q, width=None, alpha=ALPHA):
    """Coverage, width and interval score of the intervals with scores S and thresholds Q (absolute-residual scores:
    width 2Q; for CQR pass the raw width, the interval is widened by Q on each side). Infinite intervals are counted
    separately; the mean width and the interval score are taken over the finite ones."""
    ok = ~np.isnan(Q)
    cov = (S <= Q)[ok]
    w = (2 * Q if width is None else width + 2 * Q)[ok]
    fin = np.isfinite(w)
    isc = w + 2 / alpha * np.maximum(S[ok] - Q[ok], 0)
    return {'cover': float(cov.mean()), 'width': float(w[fin].mean()), 'width_median': float(np.median(w)),
            'inf': float(1 - fin.mean()), 'is': float(isc[fin].mean()), 'n': int(ok.sum())}


def local_coverage(S, Q, days=LOCAL_DAYS):
    """Local coverage: the share of covered targets in a centred window of `days` rows (all hours pooled)."""
    c = pd.Series(np.where(np.isnan(Q).any(axis=1), np.nan, (S <= Q).mean(axis=1)))
    return c.rolling(days, center=True, min_periods=days).mean().values


# =============================================================================
# 3. SPLIT CONFORMAL ON THE ROMANIAN LOAD (Section 1)
# =============================================================================
def cqr_scores(Y, lo, hi):
    """Score of conformalized quantile regression (Romano, Patterson and Candes 2019): max(lo - y, y - hi)."""
    return np.maximum(lo - Y, Y - hi)


def fig_split(save_it=True):
    R = load_forecasts()
    Y, lo, hi, days = R['Y'] * 1000, R['QLO'] * 1000, R['QHI'] * 1000, R['days']       # MW
    S = cqr_scores(Y, lo, hi)
    n_cal = LOAD_CAL
    qhat = fm.conformal_quantile(S[:n_cal].ravel(), ALPHA)                           # one threshold, all hours pooled
    test = np.arange(len(days)) >= n_cal
    raw = (S <= 0)
    cal = (S <= qhat)
    month = days.strftime('%Y-%m')
    months = sorted(set(month[test]))
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.5), gridspec_kw={'width_ratios': [1.25, 1]})
    j0 = int(np.where(days == pd.Timestamp('2026-10-05'))[0][0])                     # the week of the fan chart of Chapter 4
    x = pd.date_range(days[j0], periods=7 * 24, freq='h')
    sl = slice(j0, j0 + 7)
    axs[0].fill_between(x, (lo[sl] - qhat).ravel(), (hi[sl] + qhat).ravel(), color=st.MainBlue, alpha=0.30, lw=0,
                        label='After split conformal')
    axs[0].fill_between(x, lo[sl].ravel(), hi[sl].ravel(), color=st.IDAred, alpha=0.45, lw=0, label='Quantile LightGBM interval')
    axs[0].plot(x, Y[sl].ravel(), color=st.DarkText, lw=1.1, label='Observed load')
    axs[0].set_ylabel('Load (MW)')
    axs[0].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b'))
    axs[0].xaxis.set_major_locator(matplotlib.dates.DayLocator(interval=2))
    axs[0].set_xlabel('October 2026')
    cr = [100 * raw[test & (month == m)].mean() for m in months]
    cc = [100 * cal[test & (month == m)].mean() for m in months]
    xm = pd.to_datetime([m + '-15' for m in months])
    axs[1].plot(xm, cr, color=st.IDAred, marker='o', ms=3, lw=1.5)
    axs[1].plot(xm, cc, color=st.MainBlue, marker='o', ms=3, lw=1.5)
    axs[1].axhline(90, color=st.DarkText, ls='--', lw=1)
    axs[1].set_ylabel('Monthly coverage (%)')
    axs[1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b %Y'))
    axs[1].xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=(1, 7)))
    st.fig_legend_bottom(fig, ncol=3)
    plt.tight_layout()
    save('aits_ch5_split', save_it)
    # the absolute-residual version around the point forecast: constant width
    Sa = np.abs(Y - R['F'] * 1000)
    qabs = fm.conformal_quantile(Sa[:n_cal].ravel(), ALPHA)
    # worked example: the 19 absolute errors of 12:00 on the first 19 forecast days
    ex = np.round(Sa[:19, 12]).astype(int)
    k = int(np.ceil(20 * (1 - ALPHA)))
    n = int(S[:n_cal].size)
    out = {'n_cal_days': n_cal, 'n_cal': n, 'n_test_days': int(test.sum()), 'qhat': float(qhat),
           'first_cal': str(days[0].date()), 'last_cal': str(days[n_cal - 1].date()),
           'first_test': str(days[n_cal].date()), 'last_test': str(days[-1].date()),
           'cover_raw': float(raw[test].mean()), 'cover_cqr': float(cal[test].mean()),
           'cover_raw_cal': float(raw[:n_cal].mean()), 'cover_cqr_cal': float(cal[:n_cal].mean()),
           'width_raw': float((hi - lo)[test].mean()), 'width_cqr': float((hi - lo)[test].mean() + 2 * qhat),
           'is_raw': float(fm.interval_score(Y, lo, hi, ALPHA)[test].mean()),
           'is_cqr': float(fm.interval_score(Y, lo - qhat, hi + qhat, ALPHA)[test].mean()),
           'month_min_raw': float(min(cr)), 'month_max_raw': float(max(cr)),
           'month_min_cqr': float(min(cc)), 'month_max_cqr': float(max(cc)),
           'upper': float(1 - ALPHA + 1 / (n + 1)),
           'abs': {'qhat': float(qabs), 'cover': float((Sa <= qabs)[test].mean()), 'width': float(2 * qabs),
                   'is': float(fm.interval_score(Y, R['F'] * 1000 - qabs, R['F'] * 1000 + qabs, ALPHA)[test].mean())},
           'example': {'scores': ex.tolist(), 'sorted': np.sort(ex).tolist(), 'k': k,
                       'qhat': int(np.sort(ex)[k - 1]), 'n': 19, 'max': int(ex.max()),
                       'k9': int(np.ceil(10 * (1 - ALPHA)))},
           'week_first': str(days[j0].date()), 'week_last': str(days[j0 + 6].date()),
           'week_raw': float(raw[sl].mean()), 'week_cqr': float(cal[sl].mean())}
    # coverage given the calibration set: Beta(n + 1 - l, l), l = floor((n + 1) alpha) (Vovk 2012)
    for nn in (100, 1000, n):
        l = int(np.floor((nn + 1) * ALPHA))
        b = stats.beta(nn + 1 - l, l)
        out[f'beta_{nn}'] = {'lo': float(b.ppf(0.05)), 'hi': float(b.ppf(0.95)), 'sd': float(b.std())}
    return out


# =============================================================================
# 4. ELECTRICITY PRICES: THE EXPERT MODEL AND THE FAILURE OF A FIXED CALIBRATION SET (Section 2)
# =============================================================================
def expert_forecast(P, win=PRICE_WIN):
    """Day-ahead point forecasts of an autoregressive expert model (the structure of Ziel and Weron 2018), one OLS
    regression per hour h on the last `win` days:
      p[d,h] = b0 + b1 p[d-1,h] + b2 p[d-2,h] + b3 p[d-7,h] + b4 p[d-1,23] + b5 max p[d-1] + b6 min p[d-1]
               + six weekday indicators.
    The forecast of day d uses the prices up to day d-1 only (they are published on day d-2)."""
    Y = P.values
    n = len(Y)
    F = np.full_like(Y, np.nan)
    lag = lambda v, k: np.r_[np.full(k, np.nan), v[:-k]]            # noqa: E731
    Dm = np.eye(7)[P.index.dayofweek.values][:, 1:]
    for h in range(24):
        X = np.column_stack([np.ones(n), lag(Y[:, h], 1), lag(Y[:, h], 2), lag(Y[:, h], 7), lag(Y[:, 23], 1),
                             lag(Y.max(1), 1), lag(Y.min(1), 1), Dm])
        for d in range(7 + win, n):
            b = np.linalg.lstsq(X[d - win:d], Y[d - win:d, h], rcond=None)[0]
            F[d, h] = X[d] @ b
    return F


def price_setup(zone='RO'):
    """Prices P (days x 24), expert forecasts F, absolute errors S; index positions of the calibration year and of
    the first test day. zone: 'RO' (Romania, the main series) or 'DE' (Germany-Luxembourg, the second market)."""
    P = ro_price_hourly() if zone == 'RO' else de_price_hourly()
    F = _npz('price_expert' + ('' if zone == 'RO' else '_' + zone), lambda: {'F': expert_forecast(P)})['F']
    S = np.abs(P.values - F)
    c0 = int(np.searchsorted(P.index, pd.Timestamp(PRICE_CAL[0])))
    c1 = int(np.searchsorted(P.index, pd.Timestamp(PRICE_TEST)))
    return P, F, S, c0, c1


def price_thresholds(zone='RO'):
    """Thresholds of every online method on the price scores (rows from the first calibration day; one stream per
    hour): the calibration year 2020 initialises every method, the test period starts on 1 January 2021."""
    P, F, S, c0, c1 = price_setup(zone)
    s, n0 = S[c0:], c1 - c0

    def run():
        out = {'Split conformal': stream(s, ALPHA, 'static', n0),
               'Rolling window': stream(s, ALPHA, 'rolling', n0, window=ROLL_DAYS),
               'Weighted': stream(s, ALPHA, 'weighted', n0),
               'ACI': stream(s, ALPHA, 'aci', n0, window=ROLL_DAYS),
               'Quantile tracking': stream(s, ALPHA, 'qt', n0)}
        sc = fm.ar_scorecaster(p=1, window=ROLL_DAYS)
        out['Conformal PID'] = np.column_stack([
            fm.online_threshold(s[:, j], ALPHA, method='pid', start=n0, eta=0.05 * np.max(s[:n0, j]),
                                KI=np.max(s[:n0, j]), Csat=5.0, scorecaster=sc)[0] for j in range(24)])
        return out
    Q = _npz('price_thresholds' + ('' if zone == 'RO' else '_' + zone), run)
    return P.index[c0:], P.values[c0:], F[c0:], s, n0, Q


def _by_year(days, S, Q, n0):
    out = {}
    yr = days.year.values
    for y in sorted(set(yr[n0:])):
        m = (yr == y) & (np.arange(len(days)) >= n0)
        out[str(y)] = evaluate(S[m], Q[m])
    out['all'] = evaluate(S[n0:], Q[n0:])
    return out


def fig_drift(save_it=True):
    days, Y, F, S, n0, Q = price_thresholds()
    q = Q['Split conformal']
    lc = local_coverage(S, q)
    fig, axs = plt.subplots(2, 1, figsize=(10, 4.2), sharex=True, gridspec_kw={'height_ratios': [1, 1.15]})
    axs[0].plot(days, pd.Series(Y.mean(1)).rolling(7, center=True).mean().values, color=st.MainBlue, lw=1.1)
    axs[0].axvspan(days[0], days[n0 - 1], color=st.Amber, alpha=0.30, lw=0)
    axs[0].set_ylabel('Price (EUR/MWh)')
    axs[1].plot(days[n0:], 100 * lc[n0:], color=st.IDAred, lw=1.6, label='Split conformal, calibrated on 2020')
    axs[1].axhline(90, color=st.DarkText, ls='--', lw=1, label='Nominal 90%')
    axs[1].set_ylabel('Local coverage (%)')
    axs[1].set_ylim(0, 100)
    axs[1].xaxis.set_major_locator(matplotlib.dates.YearLocator())
    axs[1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
    st.legend_outside_bottom(axs[1], ncol=2, y=-0.28)
    plt.tight_layout()
    save('aits_ch5_drift', save_it)
    # scores by year: 0.9 quantile of the absolute errors; autocorrelation of the daily mean score
    yr = days.year.values
    years = sorted(set(yr))
    q90 = {str(y): float(np.quantile(S[yr == y], 0.9)) for y in years}
    mae = {str(y): float(S[yr == y].mean()) for y in years}
    d = pd.Series(S[n0:].mean(1))
    acf = [float(d.autocorr(k)) for k in range(1, 15)]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.1))
    axs[0].bar([str(y) for y in years], [q90[str(y)] for y in years],
               color=[st.Amber if y == int(PRICE_CAL[0][:4]) else st.MainBlue for y in years])
    for i, y in enumerate(years):
        axs[0].text(i, q90[str(y)] + 1.5, f'{q90[str(y)]:.0f}', ha='center', fontsize=9.5)
    axs[0].set_ylabel('EUR/MWh')
    axs[0].set_title('0.9 quantile of the absolute error, by year', fontsize=10)
    axs[1].set_title('Autocorrelation of the daily mean absolute error', fontsize=10)
    axs[0].set_ylim(0, 1.15 * max(q90.values()))
    axs[1].bar(np.arange(1, 15), acf, color=st.Forest, width=0.6)
    axs[1].axhline(1.96 / np.sqrt(len(d)), color=st.DarkText, ls='--', lw=1)
    axs[1].axhline(-1.96 / np.sqrt(len(d)), color=st.DarkText, ls='--', lw=1)
    axs[1].set_xlabel('Lag (days)')
    axs[1].set_ylabel('Autocorrelation')
    axs[1].set_xticks([1, 3, 5, 7, 9, 11, 13])
    plt.tight_layout()
    save('aits_ch5_scores_year', save_it)
    lcv = lc[n0:]
    kmin = int(np.nanargmin(lcv))
    out = {'first': str(days[0].date()), 'last': str(days[-1].date()), 'first_test': str(days[n0].date()),
           'series_first': PRICE_START,
           'n_cal_days': int(n0), 'n_test_days': int(len(days) - n0), 'qhat_mean': float(q[n0].mean()),
           'qhat_min': float(q[n0].min()), 'qhat_max': float(q[n0].max()),
           'year': _by_year(days, S, q, n0), 'q90': q90, 'mae': mae, 'acf1': acf[0], 'acf7': acf[6],
           'acf_band': float(1.96 / np.sqrt(len(d))),
           'local_min': float(np.nanmin(lcv)), 'local_min_day': str(days[n0:][kmin].date()),
           'local_max': float(np.nanmax(lcv)),
           'price_mean': {str(y): float(Y[yr == y].mean()) for y in years},
           'price_max': float(Y.max()), 'price_min': float(Y.min()),
           'neg_share': float((Y[n0:] < 0).mean())}
    return out


def fig_weighted(save_it=True):
    days, Y, F, S, n0, Q = price_thresholds()
    names = ['Split conformal', 'Rolling window', 'Weighted']
    fig, axs = plt.subplots(2, 1, figsize=(10, 4.4), sharex=True)
    for k in names:
        axs[0].plot(days[n0:], 100 * local_coverage(S, Q[k])[n0:], color=COL[k], lw=1.5, label=k)
        axs[1].plot(days[n0:], pd.Series(2 * Q[k][n0:].mean(1)).rolling(7, center=True).mean().values, color=COL[k], lw=1.3, label=k)
    axs[0].axhline(90, color=st.DarkText, ls='--', lw=1)
    axs[0].set_ylabel('Local coverage (%)')
    axs[0].set_ylim(0, 100)
    axs[1].set_ylabel('Width (EUR/MWh)')
    axs[1].xaxis.set_major_locator(matplotlib.dates.YearLocator())
    axs[1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
    st.legend_outside_bottom(axs[1], ncol=3, y=-0.28)
    plt.tight_layout()
    save('aits_ch5_weighted', save_it)
    out = {k: _by_year(days, S, Q[k], n0) for k in names}
    for k in names:
        lc = local_coverage(S, Q[k])[n0:]
        out[k]['local_min'] = float(np.nanmin(lc))
        out[k]['local_max'] = float(np.nanmax(lc))
    w = RHO ** np.arange(n0, 0, -1)
    wt = np.append(w, 1.0) / (w.sum() + 1.0)
    out['rho'] = RHO
    out['ess'] = float(1 / np.sum(wt ** 2))                         # effective number of calibration scores
    out['w_last30'] = float(wt[-31:-1].sum())                       # weight of the 30 most recent scores
    out['w_new'] = float(wt[-1])
    out['half_life'] = float(np.log(0.5) / np.log(RHO))
    out['w_sum'] = float(w.sum())
    # worked example of the weighted quantile: nine scores (oldest first), weights 0.9^(age), alpha = 0.2
    sc = np.array([4.0, 9.0, 3.0, 12.0, 6.0, 5.0, 15.0, 7.0, 8.0])
    ww = 0.9 ** np.arange(9, 0, -1)
    pw = np.append(ww, 1.0) / (ww.sum() + 1.0)
    o = np.argsort(sc)
    out['example'] = {'scores': sc.tolist(), 'w': ww.tolist(), 'p': pw.tolist(),
                      'q_weighted': float(fm.conformal_quantile(sc, 0.2, weights=ww)),
                      'q_plain': float(fm.conformal_quantile(sc, 0.2)), 'p_inf': float(pw[-1]),
                      'cum_at_12': float(pw[:-1][o][:8].sum()), 'cum_at_9': float(pw[:-1][o][:7].sum()),
                      'p_15': float(pw[6])}
    return out


# =============================================================================
# 5. ENBPI (Xu and Xie 2021, Algorithm 1 and Section 5.1) ON THE HOURLY LOAD
# =============================================================================
def lag_matrix(y, L):
    """Inputs X_t = (y_{t-L}, ..., y_{t-1}) and targets y_t, t = L, ..., n - 1."""
    y = np.asarray(y, float)
    X = np.column_stack([y[k:len(y) - L + k] for k in range(L)])
    return X, y[L:]


def make_model(kind, seed=0):
    """The regression algorithms of Xu and Xie (2021, Appendix B.1): ridge with the penalty chosen by generalised
    cross-validation over ten grid points in [0.0001, 10]; a random forest of ten trees of depth 2 without row
    resampling."""
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import RidgeCV
    if kind == 'Ridge':
        return RidgeCV(alphas=np.linspace(0.0001, 10, 10))
    return RandomForestRegressor(n_estimators=10, max_depth=2, bootstrap=False, max_features='sqrt', random_state=seed)


def enbpi_fit(X, y, T, kind, B=ENB_B, seed=SEED):
    """Lines 1-10 of Algorithm 1 of Xu and Xie (2021): B models fitted on bootstrap samples of the first T points.
    Returns the leave-one-out ensemble predictions of every point: L[i, t] = mean over the models whose sample does
    not contain i of their prediction at x_t (i = 1..T, all t)."""
    rng = np.random.default_rng(seed)
    n = len(y)
    preds = np.empty((B, n))
    out_bag = np.ones((T, B))
    for b in range(B):
        idx = rng.integers(0, T, T)
        out_bag[np.unique(idx), b] = 0.0
        preds[b] = make_model(kind, seed + b).fit(X[idx], y[idx]).predict(X)
    cnt = out_bag.sum(1, keepdims=True)
    W = np.where(cnt > 0, out_bag / np.maximum(cnt, 1), 1.0 / B)   # a point in every sample: all models
    return W @ preds


def enbpi_intervals(L, y, T, alpha, s=1, centre='quantile'):
    """Lines 5-21 of Algorithm 1: training residuals |y_i - f_{-i}(x_i)|; the centre of the interval of a test point
    is the (1 - alpha) quantile of the T leave-one-out predictions at x_t (line 12; centre='mean': their mean, the
    aggregation of the 2023 version); the half-width is the (1 - alpha) quantile of the last T residuals; the
    residuals are updated after every batch of s test points. Returns (centre, half-width) of the test points."""
    r_train = np.abs(y[:T] - np.diag(L[:, :T]))
    c = np.quantile(L[:, T:], 1 - alpha, axis=0) if centre == 'quantile' else L[:, T:].mean(0)
    r = np.r_[r_train, np.abs(y[T:] - c)]
    n1 = len(y) - T
    half = np.empty(n1)
    for k in range(n1):
        e = T + (k // s) * s                                       # residuals known at test point k
        half[k] = np.quantile(r[e - T:e], 1 - alpha)
    return c, half


def icp_intervals(X, y, T, kind, alpha, seed=SEED):
    """Split (inductive) conformal prediction with a 50:50 split of the training points (the comparison method of Xu
    and Xie 2021, Section 5.1): fit on the first half, calibrate on the second, one threshold for all test points."""
    h = T // 2
    m = make_model(kind, seed).fit(X[:h], y[:h])
    q = fm.conformal_quantile(np.abs(y[h:T] - m.predict(X[h:T])), alpha)
    return m.predict(X[T:]), np.full(len(y) - T, q)


def enbpi_setup():
    s = ro_load_series('MW')
    s = s[ENB_YEAR]
    X, y = lag_matrix(s.values, ENB_LAGS)
    return s.index[ENB_LAGS:], X, y, int(ENB_TRAIN * len(y))


ENB_LEVELS = [0.75, 0.80, 0.85, 0.90, 0.95]                          # target coverages of Figure 1 of the paper
ENB_TRIALS = 10


def enbpi_runs():
    """EnbPI and split conformal with ridge and the random forest, ten trials (bootstrap samples drawn independently),
    five target coverages; coverage and width on the test hours."""
    idx, X, y, T = enbpi_setup()

    def run():
        out = {}
        for kind in ('Ridge', 'Random forest'):
            cov = np.zeros((ENB_TRIALS, len(ENB_LEVELS)))
            wid = np.zeros_like(cov)
            hit = None
            for tr in range(ENB_TRIALS):
                L = enbpi_fit(X, y, T, kind, seed=SEED + 100 * tr)
                for j, lv in enumerate(ENB_LEVELS):
                    c, half = enbpi_intervals(L, y, T, 1 - lv)
                    h = np.abs(y[T:] - c) <= half
                    cov[tr, j], wid[tr, j] = h.mean(), 2 * half.mean()
                    if tr == 0 and lv == 0.90:
                        hit = h
                        out[f'{kind}_half'] = half
                        out[f'{kind}_centre'] = c
                        out[f'{kind}_mae'] = np.array(np.abs(y[T:] - L[:, T:].mean(0)).mean())
            out[f'{kind}_cov'], out[f'{kind}_wid'], out[f'{kind}_hit'] = cov, wid, hit
            ic = np.zeros(len(ENB_LEVELS))
            iw = np.zeros(len(ENB_LEVELS))
            for j, lv in enumerate(ENB_LEVELS):
                c, half = icp_intervals(X, y, T, kind, 1 - lv)
                h = np.abs(y[T:] - c) <= half
                ic[j], iw[j] = h.mean(), 2 * half.mean()
                if lv == 0.90:
                    out[f'{kind}_icp_hit'] = h
            out[f'{kind}_icp_cov'], out[f'{kind}_icp_wid'] = ic, iw
        # batches of 24 test hours (feedback once a day) and the mean as centre, ridge, 90%
        L = enbpi_fit(X, y, T, 'Ridge', seed=SEED)
        for nm, kw in (('s24', dict(s=24)), ('mean', dict(centre='mean'))):
            c, half = enbpi_intervals(L, y, T, 0.1, **kw)
            out[f'Ridge_{nm}'] = np.array([(np.abs(y[T:] - c) <= half).mean(), 2 * half.mean()])
        return out
    return idx, X, y, T, _npz('enbpi_runs', run)


ENB_COL = {'EnbPI, ridge': st.MainBlue, 'EnbPI, random forest': st.Forest, 'Split conformal, ridge': st.IDAred,
           'Split conformal, random forest': st.Amber}


def fig_enbpi(save_it=True):
    idx, X, y, T, R = enbpi_runs()
    lv = 100 * np.array(ENB_LEVELS)
    ser = {'EnbPI, ridge': ('Ridge_cov', 'Ridge_wid'), 'EnbPI, random forest': ('Random forest_cov', 'Random forest_wid'),
           'Split conformal, ridge': ('Ridge_icp_cov', 'Ridge_icp_wid'),
           'Split conformal, random forest': ('Random forest_icp_cov', 'Random forest_icp_wid')}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for k, (a, b) in ser.items():
        cv = R[a].mean(0) if R[a].ndim == 2 else R[a]
        wd = R[b].mean(0) if R[b].ndim == 2 else R[b]
        ls = '-' if k.startswith('EnbPI') else '--'
        axs[0].plot(lv, 100 * cv, color=ENB_COL[k], marker='o', ms=3.5, lw=1.5, ls=ls, label=k)
        axs[1].plot(lv, wd, color=ENB_COL[k], marker='o', ms=3.5, lw=1.5, ls=ls, label=k)
    axs[0].plot(lv, lv, color=st.DarkText, ls=':', lw=1)
    axs[0].set_xlabel('Target coverage (%)')
    axs[0].set_ylabel('Coverage on the test hours (%)')
    axs[1].set_xlabel('Target coverage (%)')
    axs[1].set_ylabel('Mean width (MW)')
    for ax in axs:
        ax.set_xticks(lv)
    st.fig_legend_bottom(fig, ncol=4)
    plt.tight_layout()
    save('aits_ch5_enbpi', save_it)
    # local coverage over the test period, 90% target: windows of 30 days of hours
    win = 24 * 30
    t_idx = idx[T:]
    fig, ax = plt.subplots(figsize=(10, 3.3))
    loc = {}
    for k, key in (('EnbPI, ridge', 'Ridge_hit'), ('EnbPI, random forest', 'Random forest_hit'),
                   ('Split conformal, ridge', 'Ridge_icp_hit'), ('Split conformal, random forest', 'Random forest_icp_hit')):
        lc = pd.Series(R[key].astype(float)).rolling(win, center=True, min_periods=win).mean().values
        loc[k] = lc
        ax.plot(t_idx, 100 * lc, color=ENB_COL[k], lw=1.5, ls='-' if k.startswith('EnbPI') else '--', label=k)
    ax.axhline(90, color=st.DarkText, ls=':', lw=1)
    ax.set_ylabel('Local coverage, 30 days (%)')
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b %Y'))
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch5_enbpi_local', save_it)
    j = ENB_LEVELS.index(0.90)
    out = {'n': int(len(y)), 'T': int(T), 'n_test': int(len(y) - T), 'first_train': str(idx[0]), 'last_train': str(idx[T - 1]),
           'first_test': str(idx[T]), 'last_test': str(idx[-1]), 'B': ENB_B, 'lags': ENB_LAGS, 'trials': ENB_TRIALS,
           'levels': ENB_LEVELS, 'm': {}}
    for k, (a, b) in ser.items():
        cv, wd = np.atleast_2d(R[a]), np.atleast_2d(R[b])
        out['m'][k] = {'cover': cv.mean(0).tolist(), 'width': wd.mean(0).tolist(), 'cover90': float(cv[:, j].mean()),
                       'cover90_sd': float(cv[:, j].std()), 'width90': float(wd[:, j].mean()),
                       'cover95': float(cv[:, -1].mean()), 'cover75': float(cv[:, 0].mean()),
                       'local_min': float(np.nanmin(loc[k])), 'local_max': float(np.nanmax(loc[k]))}
    out['mae'] = {'Ridge': float(R['Ridge_mae']), 'Random forest': float(R['Random forest_mae'])}
    out['s24'] = {'cover': float(R['Ridge_s24'][0]), 'width': float(R['Ridge_s24'][1])}
    out['mean_centre'] = {'cover': float(R['Ridge_mean'][0]), 'width': float(R['Ridge_mean'][1])}
    out['mean_load'] = float(y[T:].mean())
    return out


# =============================================================================
# 6. ADAPTIVE CONFORMAL INFERENCE (Gibbs and Candes 2021, Section 2.2) ON VOLATILITY
# =============================================================================
def garch_filter(r2, om, ta, be, v0):
    """Variances h_0..h_n of a GARCH(1,1): h_t = om + ta r2_{t-1} + be h_{t-1}, h_0 = v0 (h_n is the forecast)."""
    u = np.r_[v0, om + ta * r2]
    return signal.lfilter([1.0], [1.0, -be], u)


def garch_fit(r, x0=None):
    """Gaussian maximum likelihood fit of a GARCH(1,1) to the returns r; returns (omega, tau, beta) and the optimiser
    state (for a warm start on the next day)."""
    r2 = r ** 2
    v0 = r2.mean()

    def nll(p):
        om, ta, be = np.exp(p[0]), 1 / (1 + np.exp(-p[1])), 1 / (1 + np.exp(-p[2]))
        if ta + be >= 0.9999:
            return 1e10
        h = garch_filter(r2, om, ta, be, v0)[:-1]
        return 0.5 * np.sum(np.log(h) + r2 / h)
    if x0 is None:
        x0 = np.array([np.log(0.05 * v0), np.log(0.08 / 0.92), np.log(0.9 / 0.1)])
    res = optimize.minimize(nll, x0, method='Nelder-Mead', options={'maxiter': 600, 'xatol': 1e-4, 'fatol': 1e-6})
    p = res.x
    return (float(np.exp(p[0])), float(1 / (1 + np.exp(-p[1]))), float(1 / (1 + np.exp(-p[2])))), p


def garch_scores(symbol, start, fit=ACI_FIT):
    """Section 2.2 of Gibbs and Candes (2021): returns R_t of the daily open prices, V_t = R_t^2; for every t > fit a
    GARCH(1,1) fitted on the last `fit` days gives the forecast s2_t; the score is S_t = |V_t - s2_t| / s2_t."""
    def run():
        p = open_prices(symbol, start)
        r = 100 * p.pct_change().dropna()
        rv = r.values
        S = np.full(len(rv), np.nan)
        F = np.full(len(rv), np.nan)
        x0 = None
        for t in range(fit, len(rv)):
            w = rv[t - fit:t]
            (om, ta, be), x0 = garch_fit(w, x0 if t % 250 else None)        # a cold start once a year
            F[t] = garch_filter(w ** 2, om, ta, be, (w ** 2).mean())[-1]
            S[t] = abs(rv[t] ** 2 - F[t]) / F[t]
        return {'S': S, 'F': F, 'V': rv ** 2, 'days': np.array(r.index.strftime('%Y-%m-%d'), dtype='U10')}
    return _npz('garch_' + symbol.replace('.', '_'), run)


def aci_gc(S, alpha=ALPHA, gamma=GAMMA, look=ACI_FIT):
    """ACI exactly as in Section 2.2 of Gibbs and Candes (2021): Q_t(p) = the empirical p-quantile of the last `look`
    scores, interval {S_t <= Q_t(1 - alpha_t)}, alpha_{t+1} = alpha_t + gamma (alpha - err_t); gamma = 0 keeps alpha
    fixed. Returns (err, alpha_t, threshold) from the first time with `look` past scores."""
    T = len(S)
    err = np.zeros(T)
    at = np.full(T, alpha)
    q = np.full(T, np.nan)
    a = alpha
    for t in range(look, T):
        at[t] = a
        p = 1 - a
        if p > 1:
            q[t] = np.inf
        elif p <= 0:
            q[t] = -np.inf
        else:
            q[t] = np.sort(S[t - look:t])[int(np.ceil(look * p)) - 1]
        err[t] = float(S[t] > q[t])
        a = a + gamma * (alpha - err[t])
    return err[look:], at[look:], q[look:]


def local_cov_gc(err, w=ACI_LOCAL):
    """Equation (4) of Gibbs and Candes (2021): 1 - the mean of err over the 500 days centred at t."""
    return 1 - pd.Series(err).rolling(w, center=True, min_periods=w).mean().values


def fig_aci(save_it=True):
    out = {}
    rng = np.random.default_rng(SEED)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    fig2, axs2 = plt.subplots(1, 2, figsize=(10, 3.0), sharey=True)
    for ax, ax2, (name, sym) in zip(axs, axs2, ACI_ASSETS.items()):
        G = garch_scores(sym, ACI_START[name])
        S = G['S'][ACI_FIT:]
        days = pd.DatetimeIndex(G['days'][ACI_FIT:])[ACI_FIT:]
        e_a, a_t, q_a = aci_gc(S)
        e_f, _, q_f = aci_gc(S, gamma=0.0)
        bern = (rng.random(len(e_a)) < ALPHA).astype(float)
        la, lf, lb = local_cov_gc(e_a), local_cov_gc(e_f), local_cov_gc(bern)
        ax.plot(days, 100 * lb, color=st.Amber, lw=1.0, label='Bernoulli(0.1) sequence')
        ax.plot(days, 100 * lf, color=st.IDAred, lw=1.5, label='Fixed level')
        ax.plot(days, 100 * la, color=st.MainBlue, lw=1.5, label='Adaptive level (ACI)')
        ax.axhline(90, color=st.DarkText, ls='--', lw=1)
        ax.set_title(name, fontsize=11)
        ax.xaxis.set_major_locator(matplotlib.dates.YearLocator(4 if name == 'NVIDIA' else 1))
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
        ax2.plot(days, a_t, color=st.MainBlue, lw=0.9)
        ax2.axhline(ALPHA, color=st.DarkText, ls='--', lw=1)
        ax2.set_title(name, fontsize=11)
        ax2.xaxis.set_major_locator(matplotlib.dates.YearLocator(4 if name == 'NVIDIA' else 1))
        ax2.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
        T = len(e_a)
        kmin = int(np.nanargmin(lf))
        out[name] = {'T': T, 'first': str(days[0].date()), 'last': str(days[-1].date()),
                     'first_price': ACI_START[name],
                     'cover_fixed': float(1 - e_f.mean()), 'cover_aci': float(1 - e_a.mean()),
                     'local_min_fixed': float(np.nanmin(lf)), 'local_max_fixed': float(np.nanmax(lf)),
                     'local_min_fixed_day': str(days[kmin].date()),
                     'local_min_aci': float(np.nanmin(la)), 'local_max_aci': float(np.nanmax(la)),
                     'local_min_bern': float(np.nanmin(lb)), 'local_max_bern': float(np.nanmax(lb)),
                     'alpha_min': float(a_t.min()), 'alpha_max': float(a_t.max()), 'alpha_mean': float(a_t.mean()),
                     'inf_share': float(np.mean(~np.isfinite(q_a))), 'gap': float(abs(e_a.mean() - ALPHA)),
                     'bound': float((max(ALPHA, 1 - ALPHA) + GAMMA) / (T * GAMMA)),
                     'q_fixed_median': float(np.median(q_f)), 'q_aci_median': float(np.median(q_a[np.isfinite(q_a)]))}
    axs[0].set_ylabel('Local coverage (%)')
    axs2[0].set_ylabel('Level $\\alpha_t$')
    st.fig_legend_bottom(fig, ncol=3)
    fig.tight_layout()
    plt.figure(fig.number)
    save('aits_ch5_aci', save_it)
    fig2.tight_layout()
    plt.figure(fig2.number)
    save('aits_ch5_aci_alpha', save_it)
    out['gamma'], out['fit'], out['local'] = GAMMA, ACI_FIT, ACI_LOCAL
    # worked example of the update: alpha_t after a miss and after a covered day
    out['step_miss'] = float(ALPHA + GAMMA * (ALPHA - 1))
    out['step_cover'] = float(ALPHA + GAMMA * ALPHA)
    out['bound_T'] = {str(T): float((max(ALPHA, 1 - ALPHA) + GAMMA) / (T * GAMMA)) for T in (250, 1000, 5000)}
    return out


# =============================================================================
# 7. STEP SIZE, QUANTILE TRACKING AND PID ON THE PRICES; ALL METHODS COMPARED
# =============================================================================
GAMMAS = [0.0005, 0.002, 0.005, 0.02, 0.05]


def fig_gamma(save_it=True):
    days, Y, F, S, n0, Q = price_thresholds()

    def run():
        out = {}
        for g_ in GAMMAS:
            qa = [online_cp(S[:, j], ALPHA, 'aci', n0, window=ROLL_DAYS, gamma=g_) for j in range(24)]
            out[f'q_{g_}'] = np.column_stack([a[0] for a in qa])
            out[f'a_{g_}'] = np.column_stack([a[1] for a in qa])
        return out
    R = _npz('price_gamma', run)
    show = [(0.0005, st.Amber), (0.005, st.MainBlue), (0.05, st.Purple)]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for g_, c in show:
        axs[0].plot(days[n0:], 100 * local_coverage(S, R[f'q_{g_}'])[n0:], color=c, lw=1.4, label=f'$\\gamma$ = {g_:g}')
        axs[1].plot(days[n0:], R[f'a_{g_}'][n0:, 12], color=c, lw=0.9, label=f'$\\gamma$ = {g_:g}')
    axs[0].axhline(90, color=st.DarkText, ls='--', lw=1)
    axs[1].axhline(ALPHA, color=st.DarkText, ls='--', lw=1)
    axs[1].axhline(0, color=st.DarkText, ls=':', lw=1)
    axs[0].set_ylabel('Local coverage (%)')
    axs[1].set_ylabel('Level $\\alpha_t$, hour 12:00')
    for ax in axs:
        ax.xaxis.set_major_locator(matplotlib.dates.YearLocator())
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
    st.fig_legend_bottom(fig, ncol=3)
    plt.tight_layout()
    save('aits_ch5_gamma', save_it)
    out = {}
    for g_ in GAMMAS:
        q = R[f'q_{g_}']
        e = evaluate(S[n0:], q[n0:])
        lc = local_coverage(S, q)[n0:]
        a = R[f'a_{g_}'][n0:]
        out[f'{g_:g}'] = dict(e, local_min=float(np.nanmin(lc)), local_max=float(np.nanmax(lc)),
                              alpha_min=float(np.nanmin(a)), alpha_max=float(np.nanmax(a)),
                              bound=float((1 - ALPHA + g_) / ((len(days) - n0) * g_)))
    return out


def fig_pid(save_it=True):
    days, Y, F, S, n0, Q = price_thresholds()
    a, b = int(np.searchsorted(days, pd.Timestamp('2021-07-01'))), int(np.searchsorted(days, pd.Timestamp('2023-07-01')))
    h = 18
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.plot(days[a:b], S[a:b, h], color=st.Purple, lw=0.6, label='Score |error|')
    for k in ['Rolling window', 'ACI', 'Quantile tracking', 'Conformal PID']:
        ax.plot(days[a:b], np.where(np.isfinite(Q[k][a:b, h]), Q[k][a:b, h], np.nan), color=COL[k], lw=1.4, label=k)
    ax.set_ylabel('Threshold, hour 18:00 (EUR/MWh)')
    ax.set_ylim(0, np.nanpercentile(S[a:b, h], 99.7))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b %Y'))
    st.legend_outside_bottom(ax, ncol=5)
    plt.tight_layout()
    save('aits_ch5_pid', save_it)
    out = {'hour': h, 'first': str(days[a].date()), 'last': str(days[b - 1].date())}
    for k in ['Rolling window', 'ACI', 'Quantile tracking', 'Conformal PID']:
        q = Q[k][a:b, h]
        out[k] = {'cover': float((S[a:b, h] <= q).mean()), 'q_median': float(np.nanmedian(q[np.isfinite(q)])),
                  'q_max': float(np.nanmax(q[np.isfinite(q)])), 'inf': float(np.mean(~np.isfinite(q)))}
    # eta of the quantile tracker (5% of the largest calibration score, by hour) and the bound of Proposition 1
    eta = 0.05 * S[:n0].max(0)
    T = len(days) - n0
    out['eta_h'] = float(eta[h])
    out['eta_mean'] = float(eta.mean())
    out['b_max'] = float(S[:, h].max())
    out['qt_bound'] = float((S[:, h].max() + eta[h]) / (eta[h] * T))
    e = (S[n0:, h] > Q['Quantile tracking'][n0:, h]).mean()
    out['qt_gap'] = float(abs(e - ALPHA))
    return out


def price_enbpi(zone='RO'):
    """EnbPI on the prices: for each hour, the regressors of the expert model, B = 30 ridge models on bootstrap samples
    of the days before the test period (never refitted), residual window updated every day (s = 1)."""
    P, F, S, c0, c1 = price_setup(zone)

    def run():
        Yv = P.values
        n = len(Yv)
        lag = lambda v, k: np.r_[np.full(k, np.nan), v[:-k]]        # noqa: E731
        Dm = np.eye(7)[P.index.dayofweek.values][:, 1:]
        C = np.zeros((n - c1, 24))
        Hw = np.zeros((n - c1, 24))
        for h in range(24):
            X = np.column_stack([lag(Yv[:, h], 1), lag(Yv[:, h], 2), lag(Yv[:, h], 7), lag(Yv[:, 23], 1),
                                 lag(Yv.max(1), 1), lag(Yv.min(1), 1), Dm])[7:]
            y = Yv[7:, h]
            T = c1 - 7
            L = enbpi_fit(X, y, T, 'Ridge', seed=SEED + h)
            C[:, h], Hw[:, h] = enbpi_intervals(L, y, T, ALPHA)
        return {'C': C, 'H': Hw}
    R = _npz('price_enbpi' + ('' if zone == 'RO' else '_' + zone), run)
    Se = np.abs(P.values[c1:] - R['C'])
    return Se, R['H']


def _tests(S, Q):
    """Kupiec and Christoffersen tests of the misses of each hourly stream: the number of hours (of 24) rejected at 5%."""
    ku, ch = 0, 0
    for j in range(S.shape[1]):
        hit = (S[:, j] > Q[:, j]).astype(int)
        ku += fm.kupiec(hit, ALPHA)[1] < 0.05
        ch += fm.christoffersen(hit, ALPHA)['p_ind'] < 0.05
    return int(ku), int(ch)


def fig_compare(save_it=True):
    days, Y, F, S, n0, Q = price_thresholds()
    Se, He = price_enbpi()
    names = ['Split conformal', 'Rolling window', 'Weighted', 'ACI', 'Quantile tracking', 'Conformal PID', 'EnbPI']
    St = {k: S[n0:] for k in names[:-1]}
    Qt = {k: Q[k][n0:] for k in names[:-1]}
    St['EnbPI'], Qt['EnbPI'] = Se, He
    dt = days[n0:]
    out = {'price': {}, 'load': {}}
    month = dt.strftime('%Y-%m')
    # volatility regime known at the issue: terciles of the mean |error| of the previous 7 days
    vol = pd.Series(S.mean(1)).rolling(7).mean().shift(1).values[n0:]
    cut = np.nanquantile(vol, [1 / 3, 2 / 3])
    reg = np.digitize(vol, cut)
    for k in names:
        e = evaluate(St[k], Qt[k])
        lc = local_coverage(St[k], Qt[k])
        cm = pd.Series((St[k] <= Qt[k]).mean(1)).groupby(month).mean()
        ku, ch = _tests(St[k], Qt[k])
        e.update(local_min=float(np.nanmin(lc)), local_max=float(np.nanmax(lc)), month_min=float(cm.min()),
                 month_min_name=str(cm.idxmin()), months_below85=int((cm < 0.85).sum()), n_months=int(len(cm)),
                 kupiec_rej=ku, christ_rej=ch,
                 regime=[float((St[k] <= Qt[k])[reg == r].mean()) for r in range(3)],
                 regime_width=[float(np.nanmean(np.where(np.isfinite(Qt[k]), 2 * Qt[k], np.nan)[reg == r])) for r in range(3)],
                 year={str(y): float((St[k] <= Qt[k])[dt.year == y].mean()) for y in sorted(set(dt.year))})
        out['price'][k] = e
    out['price_meta'] = {'first': str(dt[0].date()), 'last': str(dt[-1].date()), 'n_days': int(len(dt)),
                         'cuts': cut.tolist(), 'mae_expert': float(S[n0:].mean()), 'mae_enbpi': float(Se.mean())}
    cols = [COL[k] for k in names]
    yy = np.arange(len(names))[::-1]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.5), sharey=True)
    c = [100 * out['price'][k]['cover'] for k in names]
    w = [out['price'][k]['width'] for k in names]
    axs[0].barh(yy, c, color=cols)
    axs[0].axvline(90, color=st.DarkText, ls='--', lw=1)
    for yi, ci in zip(yy, c):
        axs[0].text(max(ci, 90) + 0.8, yi, f'{ci:.1f}%', va='center', fontsize=9.5)
    axs[0].set_xlim(40, 108)
    axs[0].set_xlabel('Coverage of the 90% interval (%)')
    axs[1].barh(yy, w, color=cols)
    for yi, wi in zip(yy, w):
        axs[1].text(wi + 1.5, yi, f'{wi:.0f}', va='center', fontsize=9.5)
    axs[1].set_xlim(0, 1.18 * max(w))
    axs[1].set_xlabel('Mean width of the finite intervals (EUR/MWh)')
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels(names)
    plt.tight_layout()
    save('aits_ch5_compare_price', save_it)
    # local coverage of the adaptive methods
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for k in ['Rolling window', 'ACI', 'Quantile tracking', 'Conformal PID', 'EnbPI']:
        ax.plot(dt, 100 * local_coverage(St[k], Qt[k]), color=COL[k], lw=1.4, label=k)
    ax.axhline(90, color=st.DarkText, ls='--', lw=1)
    ax.set_ylabel('Local coverage, 90 days (%)')
    ax.xaxis.set_major_locator(matplotlib.dates.YearLocator())
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
    st.legend_outside_bottom(ax, ncol=5)
    plt.tight_layout()
    save('aits_ch5_local', save_it)
    # coverage by volatility regime
    fig, ax = plt.subplots(figsize=(10, 3.3))
    show = ['Split conformal', 'Rolling window', 'ACI', 'Quantile tracking', 'Conformal PID', 'EnbPI']
    bw = 0.13
    for i, k in enumerate(show):
        ax.bar(np.arange(3) + (i - 2.5) * bw, [100 * v for v in out['price'][k]['regime']], width=bw, color=COL[k], label=k)
    ax.axhline(90, color=st.DarkText, ls='--', lw=1)
    ax.set_xticks(np.arange(3))
    ax.set_xticklabels(['Calm third', 'Middle third', 'Volatile third'])
    ax.set_ylabel('Coverage (%)')
    ax.set_ylim(0, 105)
    st.legend_outside_bottom(ax, ncol=6)
    plt.tight_layout()
    save('aits_ch5_regime', save_it)
    # --- the Romanian day-ahead load: absolute errors of the pooled LightGBM, scores of day d-1 not yet known (delay 1)
    R = load_forecasts()
    Sl = np.abs(R['Y_all'] - R['F_all']) * 1000
    dl = R['days_all']
    m0 = int(np.searchsorted(dl, pd.Timestamp('2025-01-01')))

    def run():
        return {'Split conformal': stream(Sl, ALPHA, 'static', m0, delay=1),
                'Rolling window': stream(Sl, ALPHA, 'rolling', m0, window=ROLL_DAYS, delay=1),
                'Weighted': stream(Sl, ALPHA, 'weighted', m0, delay=1),
                'ACI': stream(Sl, ALPHA, 'aci', m0, window=ROLL_DAYS, delay=1),
                'Quantile tracking': stream(Sl, ALPHA, 'qt', m0, delay=1)}
    Ql = _npz('load_thresholds', run)
    lnames = list(Ql)
    for k in lnames:
        e = evaluate(Sl[m0:], Ql[k][m0:])
        lc = local_coverage(Sl[m0:], Ql[k][m0:])
        ku, ch = _tests(Sl[m0:], Ql[k][m0:])
        e.update(local_min=float(np.nanmin(lc)), local_max=float(np.nanmax(lc)), kupiec_rej=ku, christ_rej=ch,
                 hour=[float(v) for v in (Sl[m0:] <= Ql[k][m0:]).mean(0)],
                 width_hour=[float(v) for v in np.where(np.isfinite(Ql[k][m0:]), 2 * Ql[k][m0:], np.nan).mean(0)])
        out['load'][k] = e
    # one pooled threshold for the 24 hours (rolling window): marginal coverage holds, coverage by hour does not
    pooled = np.full(len(dl), np.nan)
    for t in range(m0, len(dl)):
        pooled[t] = fm.conformal_quantile(Sl[max(0, t - 1 - ROLL_DAYS):t - 1].ravel(), ALPHA)
    cp = (Sl[m0:] <= pooled[m0:, None])
    out['load_pooled'] = {'cover': float(cp.mean()), 'hour': [float(v) for v in cp.mean(0)],
                          'hour_min': float(cp.mean(0).min()), 'hour_max': float(cp.mean(0).max()),
                          'hour_argmin': int(cp.mean(0).argmin()), 'hour_argmax': int(cp.mean(0).argmax()),
                          'width': float(2 * pooled[m0:].mean())}
    ph = out['load']['Rolling window']['hour']
    out['load_meta'] = {'first': str(dl[m0].date()), 'last': str(dl[-1].date()), 'n_days': int(len(dl) - m0),
                        'n_cal_days': int(m0), 'first_cal': str(dl[0].date()), 'mae': float(Sl[m0:].mean()),
                        'hour_min': float(min(ph)), 'hour_max': float(max(ph))}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    yy = np.arange(len(lnames))[::-1]
    c = [100 * out['load'][k]['cover'] for k in lnames]
    axs[0].barh(yy, c, color=[COL[k] for k in lnames])
    axs[0].axvline(90, color=st.DarkText, ls='--', lw=1)
    for yi, ci, k in zip(yy, c, lnames):
        axs[0].text(max(ci, 90) + 0.4, yi, f"{ci:.1f}%, {out['load'][k]['width']:.0f} MW", va='center', fontsize=9.5)
    axs[0].set_xlim(70, 106)
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels(lnames)
    axs[0].set_xlabel('Coverage (%) and mean width')
    axs[1].plot(np.arange(24), 100 * np.array(out['load_pooled']['hour']), color=st.IDAred, marker='o', ms=3, lw=1.4,
                label='One threshold for all hours')
    axs[1].plot(np.arange(24), 100 * np.array(ph), color=st.Amber, marker='o', ms=3, lw=1.4, label='One threshold per hour')
    axs[1].axhline(90, color=st.DarkText, ls='--', lw=1)
    axs[1].set_xlabel('Hour of the forecast day')
    axs[1].set_ylabel('Coverage (%)')
    axs[1].set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 23])
    st.legend_outside_bottom(axs[1], ncol=2)
    plt.tight_layout()
    save('aits_ch5_compare_load', save_it)
    return out


PRICE_METHODS = ['Split conformal', 'Rolling window', 'Weighted', 'ACI', 'Quantile tracking', 'Conformal PID', 'EnbPI']


def price_case(zone):
    """The coverage-under-drift comparison of one market: scores and thresholds of the seven methods on the test days,
    and the table of results (coverage, width, interval score, local and monthly coverage, tests of the misses)."""
    days, Y, F, S, n0, Q = price_thresholds(zone)
    Se, He = price_enbpi(zone)
    St = {k: S[n0:] for k in PRICE_METHODS[:-1]}
    Qt = {k: Q[k][n0:] for k in PRICE_METHODS[:-1]}
    St['EnbPI'], Qt['EnbPI'] = Se, He
    dt = days[n0:]
    month = dt.strftime('%Y-%m')
    yr = days.year.values
    out = {'m': {}, 'first': str(dt[0].date()), 'last': str(dt[-1].date()), 'n_days': int(len(dt)),
           'mae': float(S[n0:].mean()), 'mae_enbpi': float(Se.mean()),
           'price': {str(y): float(Y[yr == y].mean()) for y in sorted(set(yr))},
           'q90': {str(y): float(np.quantile(S[yr == y], 0.9)) for y in sorted(set(yr))},
           'neg_share': float((Y[n0:] < 0).mean()), 'price_max': float(Y.max()), 'price_min': float(Y.min()),
           'qhat_min': float(Q['Split conformal'][n0].min()), 'qhat_max': float(Q['Split conformal'][n0].max())}
    for k in PRICE_METHODS:
        e = evaluate(St[k], Qt[k])
        lc = local_coverage(St[k], Qt[k])
        cm = pd.Series((St[k] <= Qt[k]).mean(1)).groupby(month).mean()
        ku, ch = _tests(St[k], Qt[k])
        kmin = int(np.nanargmin(lc))
        e.update(local_min=float(np.nanmin(lc)), local_max=float(np.nanmax(lc)), local_min_day=str(dt[kmin].date()),
                 month_min=float(cm.min()), month_min_name=str(cm.idxmin()), months_below85=int((cm < 0.85).sum()),
                 n_months=int(len(cm)), kupiec_rej=ku, christ_rej=ch,
                 year={str(y): float((St[k] <= Qt[k])[dt.year == y].mean()) for y in sorted(set(dt.year))})
        out['m'][k] = e
    return out, (days, Y, n0, dt, St, Qt)


def fig_de(save_it=True):
    """Second case study: the day-ahead prices of the bidding zone Germany-Luxembourg. The same expert model,
    calibration year 2020 and methods as for Romania: drift chart, comparison of the methods, local coverage."""
    out, (days, Y, n0, dt, St, Qt) = price_case('DE')
    # chart 1: the price and the local coverage of the interval calibrated on 2020
    lc = local_coverage(St['Split conformal'], Qt['Split conformal'])
    fig, axs = plt.subplots(2, 1, figsize=(10, 4.2), sharex=True, gridspec_kw={'height_ratios': [1, 1.15]})
    axs[0].plot(days, pd.Series(Y.mean(1)).rolling(7, center=True).mean().values, color=st.MainBlue, lw=1.1)
    axs[0].axvspan(days[0], days[n0 - 1], color=st.Amber, alpha=0.30, lw=0)
    axs[0].set_ylabel('Price (EUR/MWh)')
    axs[1].plot(dt, 100 * lc, color=st.IDAred, lw=1.6, label='Split conformal, calibrated on 2020')
    axs[1].axhline(90, color=st.DarkText, ls='--', lw=1, label='Nominal 90%')
    axs[1].set_ylabel('Local coverage (%)')
    axs[1].set_ylim(0, 100)
    axs[1].xaxis.set_major_locator(matplotlib.dates.YearLocator())
    axs[1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
    st.legend_outside_bottom(axs[1], ncol=2, y=-0.28)
    plt.tight_layout()
    save('aits_ch5_de_drift', save_it)
    # chart 2: coverage and width of the seven methods
    names = PRICE_METHODS
    cols = [COL[k] for k in names]
    yy = np.arange(len(names))[::-1]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.5), sharey=True)
    c = [100 * out['m'][k]['cover'] for k in names]
    w = [out['m'][k]['width'] for k in names]
    axs[0].barh(yy, c, color=cols)
    axs[0].axvline(90, color=st.DarkText, ls='--', lw=1)
    for yi, ci in zip(yy, c):
        axs[0].text(max(ci, 90) + 0.8, yi, f'{ci:.1f}%', va='center', fontsize=9.5)
    axs[0].set_xlim(40, 108)
    axs[0].set_xlabel('Coverage of the 90% interval (%)')
    axs[1].barh(yy, w, color=cols)
    for yi, wi in zip(yy, w):
        axs[1].text(wi + 1.5, yi, f'{wi:.0f}', va='center', fontsize=9.5)
    axs[1].set_xlim(0, 1.18 * max(w))
    axs[1].set_xlabel('Mean width of the finite intervals (EUR/MWh)')
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels(names)
    plt.tight_layout()
    save('aits_ch5_de_compare', save_it)
    # chart 3: local coverage of the adaptive methods
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for k in ['Rolling window', 'ACI', 'Quantile tracking', 'Conformal PID', 'EnbPI']:
        ax.plot(dt, 100 * local_coverage(St[k], Qt[k]), color=COL[k], lw=1.4, label=k)
    ax.axhline(90, color=st.DarkText, ls='--', lw=1)
    ax.set_ylabel('Local coverage, 90 days (%)')
    ax.xaxis.set_major_locator(matplotlib.dates.YearLocator())
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
    st.legend_outside_bottom(ax, ncol=5)
    plt.tight_layout()
    save('aits_ch5_de_local', save_it)
    out['ro'] = price_case('RO')[0]                                  # the Romanian table, for the synthesis of the two markets
    return out


# =============================================================================
# 8. CONFORMALISING THE QUANTILES OF FOUNDATION MODELS (day-ahead load)
# =============================================================================
FM_COL = {'Chronos-2': st.IDAred, 'TimesFM 2.5': st.Purple, 'TiRex': st.Teal, 'Quantile LightGBM': st.Amber,
          'LightGBM + conformal': st.MainBlue}


def fm_intervals():
    """Raw and conformalised 0.1-0.9 intervals of the day-ahead load (MW): the three foundation models, the quantile
    LightGBM of Chapter 4 and the pooled LightGBM point forecast with absolute-residual scores. Calibration: rolling
    window of FM_CAL days per hour, scores up to day d-2 (delay 1); ACI on the same window."""
    R = load_forecasts()
    Y = R['Y'] * 1000
    src = {k: (R['fm_' + k][..., 0] * 1000, R['fm_' + k][..., -1] * 1000) for k in FM_NAMES}
    src['Quantile LightGBM'] = (R['QG10'] * 1000, R['QG90'] * 1000)

    def run():
        out = {}
        for k, (lo, hi) in src.items():
            S = cqr_scores(Y, lo, hi)
            out[k + '|S'] = S
            out[k + '|W'] = hi - lo
            out[k + '|cqr'] = stream(S, FM_ALPHA, 'rolling', FM_CAL, window=FM_CAL, delay=1)
            out[k + '|aci'] = stream(S, FM_ALPHA, 'aci', FM_CAL, window=FM_CAL, delay=1)
        Sa = np.abs(Y - R['F'] * 1000)
        out['LightGBM + conformal|S'] = Sa
        out['LightGBM + conformal|W'] = np.zeros_like(Sa)
        out['LightGBM + conformal|cqr'] = stream(Sa, FM_ALPHA, 'rolling', FM_CAL, window=FM_CAL, delay=1)
        out['LightGBM + conformal|aci'] = stream(Sa, FM_ALPHA, 'aci', FM_CAL, window=FM_CAL, delay=1)
        return out
    return R['days'], Y, src, _npz('fm_intervals', run)


def _wis(S, Q, W, alpha):
    """Mean interval score of the interval widened by Q on each side (raw width W, CQR score S)."""
    w = W + 2 * Q
    fin = np.isfinite(w)
    return float((w + 2 / alpha * np.maximum(S - Q, 0))[fin].mean())


def fig_fm(save_it=True):
    days, Y, src, Z = fm_intervals()
    names = FM_NAMES + ['Quantile LightGBM', 'LightGBM + conformal']
    ev = np.arange(len(days)) >= FM_CAL                               # days with a full calibration window
    after = ev & (days >= pd.Timestamp(FM_AFTER))
    out = {'m': {}, 'n_days': int(ev.sum()), 'n_after': int(after.sum()), 'first': str(days[FM_CAL].date()),
           'last': str(days[-1].date()), 'after': FM_AFTER, 'cal': FM_CAL, 'release': FM_RELEASE,
           'ctx_days': FM_CTX // 24}
    for k in names:
        S, W = Z[k + '|S'], Z[k + '|W']
        zero = np.zeros_like(S)
        d = {}
        for tag, m in (('all', ev), ('after', after)):
            d[tag] = {'raw': float((S <= 0)[m].mean()) if k != 'LightGBM + conformal' else float('nan'),
                      'cqr': float((S <= Z[k + '|cqr'])[m].mean()), 'aci': float((S <= Z[k + '|aci'])[m].mean()),
                      'w_raw': float(W[m].mean()), 'w_cqr': float((W + 2 * Z[k + '|cqr'])[m].mean()),
                      'is_raw': _wis(S[m], zero[m], W[m], FM_ALPHA) if k != 'LightGBM + conformal' else float('nan'),
                      'is_cqr': _wis(S[m], Z[k + '|cqr'][m], W[m], FM_ALPHA),
                      'is_aci': _wis(S[m], Z[k + '|aci'][m], W[m], FM_ALPHA),
                      'q_mean': float(Z[k + '|cqr'][m].mean())}
        d['hour_raw'] = [float(v) for v in (S <= 0)[ev].mean(0)]
        d['hour_cqr'] = [float(v) for v in (S <= Z[k + '|cqr'])[ev].mean(0)]
        d['hour_q'] = [float(v) for v in Z[k + '|cqr'][ev].mean(0)]
        if k in src:
            lo, hi = src[k]
            d['below'] = float((Y < lo)[ev].mean())
            d['above'] = float((Y > hi)[ev].mean())
            d['mae_median'] = float('nan')
        out['m'][k] = d
    R = load_forecasts()
    for k in FM_NAMES:
        out['m'][k]['mae_median'] = float(np.abs(Y - R['fm_' + k][..., 4] * 1000)[ev].mean())
    out['m']['LightGBM + conformal']['mae_median'] = float(np.abs(Y - R['F'] * 1000)[ev].mean())
    # Diebold-Mariano on the daily interval score, each conformalised model against LightGBM + conformal
    def daily_is(k):
        S, W, Qc = Z[k + '|S'][ev], Z[k + '|W'][ev], Z[k + '|cqr'][ev]
        return (W + 2 * Qc + 2 / FM_ALPHA * np.maximum(S - Qc, 0)).mean(1)
    ref = daily_is('LightGBM + conformal')
    out['dm'] = {k: fm.dm_test(daily_is(k) - ref, h=7) for k in names[:-1]}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.5), sharey=True)
    yy = np.arange(len(names))[::-1]
    for i, k in enumerate(names):
        d = out['m'][k]['all']
        raw = k != 'LightGBM + conformal'
        if raw:
            axs[0].barh(yy[i] + 0.2, 100 * d['raw'], height=0.38, color=FM_COL[k], alpha=0.45)
            axs[1].barh(yy[i] + 0.2, d['is_raw'], height=0.38, color=FM_COL[k], alpha=0.45)
        axs[0].barh(yy[i] - 0.2, 100 * d['cqr'], height=0.38, color=FM_COL[k])
        axs[1].barh(yy[i] - 0.2, d['is_cqr'], height=0.38, color=FM_COL[k])
        axs[0].text(max(100 * d['cqr'], 100 * d['raw'] if raw else 0) + 0.8, yy[i],
                    (f"{100 * d['raw']:.1f}% to " if raw else '') + f"{100 * d['cqr']:.1f}%", va='center', fontsize=9)
        axs[1].text(max(d['is_cqr'], d['is_raw'] if raw else 0) + 15, yy[i],
                    (f"{d['is_raw']:.0f} to " if raw else '') + f"{d['is_cqr']:.0f}", va='center', fontsize=9)
    axs[0].axvline(80, color=st.DarkText, ls='--', lw=1)
    axs[0].set_xlim(40, 108)
    axs[0].set_xlabel('Coverage of the 80% interval (%)')
    axs[1].set_xlabel('Interval score (MW)')
    axs[1].set_xlim(0, 1.35 * max(out['m'][k]['all']['is_raw'] for k in names[:-1]))
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels(names)
    from matplotlib.patches import Patch
    fig.legend([Patch(color=st.MainBlue, alpha=0.45), Patch(color=st.MainBlue)],
               ['Raw quantiles (light shade)', 'After conformal calibration (full shade)'], loc='upper center',
               bbox_to_anchor=(0.5, -0.02), ncol=2, frameon=False)
    plt.tight_layout()
    save('aits_ch5_fm_cover', save_it)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    for k in names[:-1]:
        axs[0].plot(np.arange(24), 100 * np.array(out['m'][k]['hour_raw']), color=FM_COL[k], marker='o', ms=3, lw=1.4, label=k)
        axs[1].plot(np.arange(24), 100 * np.array(out['m'][k]['hour_cqr']), color=FM_COL[k], marker='o', ms=3, lw=1.4, label=k)
    for ax, t in zip(axs, ['Raw quantiles', 'After conformal calibration']):
        ax.axhline(80, color=st.DarkText, ls='--', lw=1)
        ax.set_title(t, fontsize=11)
        ax.set_xlabel('Hour of the forecast day')
        ax.set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 23])
    axs[0].set_ylabel('Coverage (%)')
    st.fig_legend_bottom(fig, ncol=4)
    plt.tight_layout()
    save('aits_ch5_fm_hour', save_it)
    return out


# =============================================================================
# 9. MINI-CASE OF THE LAST SECTION: LONG-RUN AND MONTHLY COVERAGE OF ACI ON THE PRICES
# =============================================================================
def fig_mini(save_it=True):
    days, Y, F, S, n0, Q = price_thresholds()
    dt = days[n0:]
    month = dt.strftime('%Y-%m')
    cov = {k: pd.Series((S[n0:] <= Q[k][n0:]).mean(1)).groupby(month).mean() for k in ('ACI', 'Split conformal')}
    x = pd.to_datetime(cov['ACI'].index + '-15')
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.bar(x, 100 * cov['ACI'].values, width=24, color=st.MainBlue, label='ACI, monthly coverage')
    ax.axhline(90, color=st.DarkText, ls='--', lw=1, label='Nominal 90%')
    ax.set_ylim(60, 100)
    ax.set_ylabel('Coverage (%)')
    ax.xaxis.set_major_locator(matplotlib.dates.YearLocator())
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch5_mini', save_it)
    c = cov['ACI']
    T = len(dt)
    inf_month = pd.Series((~np.isfinite(Q['ACI'][n0:])).mean(1)).groupby(month).mean()
    return {'long_run': float((S[n0:] <= Q['ACI'][n0:]).mean()), 'month_min': float(c.min()), 'month_min_name': str(c.idxmin()),
            'month_max': float(c.max()), 'months': int(len(c)), 'months_below85': int((c < 0.85).sum()),
            'months_below80': int((c < 0.80).sum()), 'bound': float((1 - ALPHA + GAMMA) / (T * GAMMA)), 'T': int(T),
            'bound_month': float((1 - ALPHA + GAMMA) / (30 * GAMMA)),
            'inf_share': float((~np.isfinite(Q['ACI'][n0:])).mean()), 'inf_month_max': float(inf_month.max()),
            'inf_month_name': str(inf_month.idxmax())}


# =============================================================================
# 10. MAIN
# =============================================================================
STEPS = [('split', fig_split), ('drift', fig_drift), ('weighted', fig_weighted), ('enbpi', fig_enbpi), ('aci', fig_aci),
         ('gamma', fig_gamma), ('pid', fig_pid), ('compare', fig_compare), ('de', fig_de), ('fm', fig_fm), ('mini', fig_mini)]

if __name__ == '__main__':
    if sys.argv[1:] == ['--data']:                        # the saved data files of the chapter (run once)
        print(ro_price_hourly().shape)
        print(build_load_file())
        sys.exit(0)
    st.apply()
    only = sys.argv[1:]
    path = os.path.join(HERE, 'ch5_numbers.json')
    N = json.load(open(path)) if os.path.exists(path) else {}
    for k, f in STEPS:
        if only and k not in only:
            continue
        print('==', k, flush=True)
        N[k] = f()
    with open(path, 'w') as fh:
        json.dump(N, fh, indent=1, default=float)
    print('saved', path)
