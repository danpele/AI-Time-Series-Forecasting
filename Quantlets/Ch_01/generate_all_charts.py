"""
generate_all_charts.py -- charts and numbers of Chapter 1 (AITS): forecasting as a learning problem
=====================================================================================================
Course data (aits_data.py), backtest harness (aits_backtest.py), chart style (aits_style.py). Every number on the
slides comes from here (Quantlets/Ch_01/ch1_numbers.json).
  * overview      -- Romanian hourly electricity load (Energy-Charts, ENTSO-E data): daily, weekly, annual seasonality;
  * multistep     -- recursive versus direct linear autoregressions for the day-ahead load (24 horizons);
  * baselines     -- day-ahead mean, naive, seasonal naive (24 and 168 hours) and drift on the load, by hour and weekday;
  * daily         -- daily load: a rolling 7-day mean against the seasonal naive (lag 7) and a calendar regression;
  * smape         -- absolute and 'symmetric' percentage errors as functions of the forecast (Goodwin and Lawton 1999);
  * metrics       -- FRED-MD panel (McCracken and Ng 2016): rankings of four one-step forecasters under MAE-type,
                     percentage, scaled and relative measures; arithmetic versus geometric means of relative MAE
                     (Davydenko and Fildes 2013);
  * elicit        -- which point forecast a loss rewards: mean, median and 0.9-quantile corrections of the seasonal
                     naive load forecast under squared, absolute and pinball loss (Gneiting 2011);
  * holdout       -- single 4-week holdouts against the rolling-origin estimate (Tashman 2000);
  * bhk           -- Monte Carlo of Bergmeir, Hyndman and Koo (2018, Section 4): 5-fold CV, LOOCV, non-dependent CV and
                     OOS against the out-set error, AR(3), MA(1) and seasonal AR(12) processes, linear AR and MLP models;
  * purge         -- K-fold CV of a 7-day-ahead direct model with overlapping targets: purging and embargo
                     (Lopez de Prado 2018, Chapter 7);
  * leak_load     -- clean and leaky day-ahead ridge pipelines on the load (centred rolling mean, full-sample scaling);
  * leak_fredmd   -- diffusion-index forecasts of industrial production (Stock and Watson 2002): recursive versus
                     full-sample principal components;
  * realtime      -- real-time vintages (ALFRED) versus the latest vintage for industrial production growth.
  * leak_xl       -- cross-learning in batched Chronos-2 calls on the French and Belgian day-ahead prices of 2016
                     (Lago et al. 2021 benchmark): calls of 8 consecutive days against days 46 days apart.
  * fm            -- zero-shot foundation models (Chronos-2, TimesFM 2.5, TiRex) against the seasonal naive and the
                     day-ahead forecast published by the transmission system operator, on all days and on public holidays.
Seminar computations go in Quantlets/Ch_01/seminar1.py (it imports this module and reuses its functions).
Output: charts/aits_ch1_*.pdf/.png, Quantlets/Ch_01/ch1_numbers.json
Run:  python3 Quantlets/Ch_01/generate_all_charts.py [name ...]
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys
import urllib.request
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
from aits_data import (ro_load_hourly, ro_load_series, ro_holidays, fredmd, fredmd_transform,   # noqa: E402,F401
                       read_alfred, read_fred, DATA_DIR, DATA_RAW, ro_load_forecast_hourly)

warnings.filterwarnings('ignore')
SEED = 2026
LOAD_EVAL = '2025-01-01'               # first forecast day of every day-ahead backtest on the load
MEAN_WIN = 28                          # days in the sliding window of the mean and drift baselines
REFIT_DAYS = 28                        # refit frequency (days) of the estimated load models
TRAIN_DAYS = 364                       # sliding estimation window of the load models (days)
ISSUE_GAP = 12                         # forecasts for day d are issued at 12:00 of d-1; the last complete hour is
                                       # 11:00-12:00 (stamped 11:00), 12 hours before 23:00 of d-1
SCALE_H = 24 * TRAIN_DAYS              # common window (hours) of the MASE / RMSSE scale in all day-ahead backtests
MD_EVAL = '2000-01-01'                 # first target month of the FRED-MD backtests
FREDMD_VINTAGE = '2026-10'             # FRED-MD vintage used in the chapter (St. Louis Fed, saved in data/fredmd)
DI_K, DI_P = 3, 3                      # number of factors and of autoregressive lags (Stock and Watson 2002)
DI_H = (1, 6, 12)                      # horizons (months) of the diffusion-index forecasts
RT_FIRST, RT_LAST = '2005-01-01', '2025-10-01'   # vintage dates of the real-time industrial production exercise
BHK_N, BHK_IN = 200, 140               # series length and in-set (70%) of Bergmeir, Hyndman and Koo (2018, Section 4.1)
BHK_PMAX = 5                           # maximal AR order (Section 4.4)
BHK_REPS_LIN, BHK_REPS_MLP = 1000, 100  # Monte Carlo trials: linear models as in the paper, MLP reduced
PURGE_H, PURGE_L = 7, 55               # overlapping 7-day targets; first origin after 55 days of inputs
COL = {'Mean': st.Amber, 'Naive': st.Purple, 'Drift': st.Teal, 'Seasonal naive (24)': st.IDAred,
       'Seasonal naive (168)': st.MainBlue}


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
# 1. THE ROMANIAN LOAD
# =============================================================================
def load_frame():
    """Hourly load (GW) with the calendar fields used by the models."""
    s = ro_load_series()
    df = pd.DataFrame({'y': s.values}, index=s.index)
    df['hour'] = df.index.hour
    df['dow'] = df.index.dayofweek
    df['day'] = df.index.normalize()
    hol = ro_holidays(range(df.index[0].year, df.index[-1].year + 1))
    df['hol'] = df['day'].isin(hol).astype(int)
    return df


def acf(x, k):
    x = np.asarray(x, dtype=float) - np.mean(x)
    return float(np.sum(x[k:] * x[:-k]) / np.sum(x * x))


def fig_overview(save_it=True):
    """Daily mean load with holidays, average daily profile by type of day, and the last full week."""
    tab = ro_load_hourly()
    df = load_frame()
    daily = tab.mean(axis=1)
    hol = ro_holidays(range(daily.index[0].year, daily.index[-1].year + 1))
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={'width_ratios': [2, 1]})
    ax = axs[0]
    ax.plot(daily.index, daily.values, color=st.MainBlue, lw=0.9, label='Daily mean load')
    h = daily[daily.index.isin(hol)]
    ax.scatter(h.index, h.values, s=12, color=st.IDAred, zorder=3, label='Public holiday')
    ax.set_ylabel('Daily mean load (GW)')
    import matplotlib.dates as mdates
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax = axs[1]
    wd = df[(df.dow < 5) & (df.hol == 0)].groupby('hour')['y'].mean()
    sa = df[(df.dow == 5) & (df.hol == 0)].groupby('hour')['y'].mean()
    su = df[(df.dow == 6) | (df.hol == 1)].groupby('hour')['y'].mean()
    ax.plot(wd.index, wd.values, color=st.Forest, label='Working day (profile)')
    ax.plot(sa.index, sa.values, color=st.Orange, label='Saturday (profile)')
    ax.plot(su.index, su.values, color=st.Purple, label='Sunday or holiday (profile)')
    ax.set_xlabel('Hour (local time)')
    ax.set_ylabel('Mean load (GW)')
    ax.set_xticks([0, 6, 12, 18, 23])
    last_mon = df.index[(df.index.dayofweek == 0) & (df.index.hour == 0)][-2]
    st.fig_legend_bottom(fig, ncol=3, y=0.02)
    plt.tight_layout(rect=(0, 0.12, 1, 1))
    save('aits_ch1_load_overview', save_it)
    y = df['y'].values
    yearly = daily.groupby(daily.index.year).mean()
    return {'n_days': int(len(tab)), 'n_hours': int(len(df)), 'first': day_str(tab.index[0]),
            'last': day_str(tab.index[-1]), 'mean': float(y.mean()), 'max': float(y.max()), 'min': float(y.min()),
            'max_time': str(df['y'].idxmax()), 'min_time': str(df['y'].idxmin()),
            'peak_wd': float(wd.max()), 'trough_wd': float(wd.min()), 'ratio_sun_wd': float(su.mean() / wd.mean()),
            'acf24': acf(y, 24), 'acf168': acf(y, 168), 'acf1': acf(y, 1), 'week': day_str(last_mon),
            'n_hol': int(daily.index.isin(hol).sum()), 'yearly': {str(k): float(v) for k, v in yearly.items()}}


DOW = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
ACF_MAX = 504                          # three weeks of hourly lags


def acf_all(x, kmax):
    """Sample autocorrelations r_1, ..., r_kmax (denominator: sum of squares about the mean, as in TSA)."""
    x = np.asarray(x, dtype=float) - np.mean(x)
    c0 = np.sum(x * x)
    return np.array([np.sum(x[k:] * x[:-k]) / c0 for k in range(1, kmax + 1)])


def fig_week(save_it=True):
    """Weekly pattern: mean load by hour of the week (working weeks without holidays), with the 10-90% band."""
    df = load_frame()
    hol_days = set(df.loc[df.hol == 1, 'day'])
    week = df['day'] - pd.to_timedelta(df['dow'], unit='D')
    clean = ~week.isin({d - pd.Timedelta(days=d.dayofweek) for d in hol_days})
    d = df[clean].copy()
    d['how'] = d['dow'] * 24 + d['hour']
    g = d.groupby('how')['y']
    m, lo, hi = g.mean(), g.quantile(0.1), g.quantile(0.9)
    fig, ax = plt.subplots(figsize=(11, 4.0))
    ax.fill_between(m.index, lo.values, hi.values, color=st.MainBlue, alpha=0.18, lw=0, label='10%-90% range across weeks')
    ax.plot(m.index, m.values, color=st.MainBlue, lw=1.4, label='Mean load by hour of the week')
    for k in range(1, 7):
        ax.axvline(24 * k, color=st.IDAred, lw=0.6, ls=':')
    ax.set_xticks([24 * k + 12 for k in range(7)])
    ax.set_xticklabels(DOW)
    ax.set_xlim(0, 167)
    ax.set_ylabel('Load (GW)')
    st.fig_legend_bottom(fig, ncol=2, y=0.02)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch1_load_week', save_it)
    nh = df[df.hol == 0]
    by_dow = nh.groupby('dow')['y'].mean()
    wd = by_dow.loc[0:4].mean()
    hol_mean = df[df.hol == 1]['y'].mean()
    return {'n_weeks': int(clean.sum() // 168), 'dow_mean': {DOW[i]: float(v) for i, v in by_dow.items()},
            'wd_mean': wd, 'dow_rel': {DOW[i]: float(100 * (v / wd - 1)) for i, v in by_dow.items()},
            'hol_mean': float(hol_mean), 'hol_rel': float(100 * (hol_mean / wd - 1)),
            'how_max': float(m.max()), 'how_max_at': f'{DOW[int(m.idxmax()) // 24]} {int(m.idxmax()) % 24:02d}:00',
            'how_min': float(m.min()), 'how_min_at': f'{DOW[int(m.idxmin()) // 24]} {int(m.idxmin()) % 24:02d}:00'}


def fig_acf(save_it=True):
    """Sample ACF of the hourly load and of its weekly difference y_t - y_{t-168}, lags 1 to 504."""
    df = load_frame()
    y = df['y'].values
    r = acf_all(y, ACF_MAX)
    dw = y[168:] - y[:-168]
    rd = acf_all(dw, ACF_MAX)
    k = np.arange(1, ACF_MAX + 1)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.0), sharey=True)
    for ax, rr, n, title in [(axs[0], r, len(y), 'Load $y_t$'),
                             (axs[1], rd, len(dw), 'Weekly difference $y_t - y_{t-168}$')]:
        ax.vlines(k, 0, rr, color=st.MainBlue, lw=0.7)
        b = 1.96 / np.sqrt(n)
        ax.axhspan(-b, b, color=st.IDAred, alpha=0.25, lw=0)
        for L in (24, 168, 336):
            ax.plot(L, rr[L - 1], 'o', color=st.IDAred, ms=4)
        ax.axhline(0, color=st.MainBlue, lw=0.5)
        ax.set_xticks([0, 24, 168, 336, 504])
        ax.set_xlabel('Lag $k$ (hours)')
        ax.set_title(title, fontsize=11)
    axs[0].set_ylabel('Sample autocorrelation $r_k$')
    plt.tight_layout()
    save('aits_ch1_load_acf', save_it)
    x = y - y.mean()
    g = lambda L: float(np.sum(x[L:] * x[:-L]) / len(y))
    return {'n': int(len(y)), 'ybar': float(y.mean()), 'g0': float(np.sum(x * x) / len(y)),
            'g24': g(24), 'g168': g(168),
            'r': {str(L): float(r[L - 1]) for L in (1, 2, 6, 12, 24, 48, 167, 168, 169, 336, 504)},
            'rd': {str(L): float(rd[L - 1]) for L in (1, 24, 168, 336)},
            'bound': float(1.96 / np.sqrt(len(y))), 'r_min': float(r.min()), 'r_min_lag': int(np.argmin(r) + 1)}


def day_ahead_origins(df, first=LOAD_EVAL):
    """Day-ahead origins, indexed by 23:00 of day d-1; the backtests use gap = ISSUE_GAP, so the last observation seen
    is the hour 11:00-12:00 of d-1 (complete at the 12:00 issue time) and the targets are the 24 hours of day d (horizons 13 to 36 from the issue)."""
    pos = np.where((df['hour'].values == 23) & (df.index >= pd.Timestamp(first) - pd.Timedelta(hours=1)))[0]
    return pos[pos + 24 <= len(df) - 1]


# =============================================================================
# 2. MULTI-STEP STRATEGIES: RECURSIVE AND DIRECT
# =============================================================================
REC_LAGS = list(range(1, 25)) + [168]          # one-step model: the last 24 hours and the same hour a week earlier


def ols(X, y):
    return np.linalg.lstsq(np.c_[np.ones(len(X)), X], y, rcond=None)[0]


class RecursiveAR:
    """Linear one-step autoregression on REC_LAGS, iterated h = 1..H times (forecasts fed back as inputs)."""
    name = 'Recursive'

    def fit(self, y):
        L = max(REC_LAGS)
        X = np.column_stack([y[L - k:len(y) - k] for k in REC_LAGS])
        self.b = ols(X, y[L:])
        return self

    def predict(self, hist, H):
        h = list(np.asarray(hist[-max(REC_LAGS):], dtype=float))
        out = []
        for _ in range(H):
            x = np.r_[1.0, [h[-k] for k in REC_LAGS]]
            f = float(x @ self.b)
            out.append(f)
            h.append(f)
        return np.array(out)


class DirectAR:
    """One linear regression per horizon h: y[t+h] on y[t], ..., y[t-23] and y[t+h-168], fitted on the daily origins
    (hour 11, the last complete hour at the 12:00 issue time) of the training window only; H counts hours from it."""
    name = 'Direct'

    def __init__(self, H=24):
        self.H = H

    @staticmethod
    def feats(y, t, h):
        return np.r_[y[t - 23:t + 1][::-1], y[t + h - 168]]

    def fit(self, y):
        k = -(-self.H // 24)                                       # whole days needed to hold the H targets
        T = np.arange(len(y) - 1 - 24 * k, 167, -24)[::-1]        # origins at the hour of the last observation
        self.B = []
        for h in range(1, self.H + 1):
            X = np.array([self.feats(y, t, h) for t in T])
            self.B.append(ols(X, y[T + h]))
        return self

    def predict(self, hist, H):
        y, t = np.asarray(hist, dtype=float), len(hist) - 1
        return np.array([np.r_[1.0, self.feats(y, t, h)] @ self.B[h - 1] for h in range(1, H + 1)])


class MimoAR:
    """One linear model with H outputs: (y[t+1], ..., y[t+H]) on common inputs y[t], ..., y[t-23] and
    y[t+1-168], ..., y[t+H-168], fitted in one least-squares call on the daily origins of the training window."""
    name = 'MIMO'

    def __init__(self, H=24):
        self.H = H

    def feats(self, y, t):
        return np.r_[y[t - 23:t + 1][::-1], y[t + 1 - 168:t + self.H + 1 - 168]]

    def fit(self, y):
        k = -(-self.H // 24)
        T = np.arange(len(y) - 1 - 24 * k, 167, -24)[::-1]
        X = np.array([self.feats(y, t) for t in T])
        Y = np.array([y[t + 1:t + self.H + 1] for t in T])
        self.B = np.linalg.lstsq(np.c_[np.ones(len(X)), X], Y, rcond=None)[0]
        return self

    def predict(self, hist, H):
        y, t = np.asarray(hist, dtype=float), len(hist) - 1
        return (np.r_[1.0, self.feats(y, t)] @ self.B)[:H]


def fig_multistep(save_it=True):
    df = load_frame()
    y = df['y'].values
    org = day_ahead_origins(df)
    models = {'Recursive': RecursiveAR(), 'Direct': DirectAR(24 + ISSUE_GAP), 'MIMO': MimoAR(24 + ISSUE_GAP),
              'Seasonal naive (168)': bt.SeasonalNaive(168)}
    res = bt.backtest(y, models, org, H=24, window='sliding', size=24 * TRAIN_DAYS, refit_every=REFIT_DAYS, m=24,
                      gap=ISSUE_GAP, scale_size=SCALE_H)
    ph = bt.per_horizon(res, 'MAE')
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for k, c in [('Recursive', st.Orange), ('Direct', st.Forest), ('MIMO', st.IDAred), ('Seasonal naive (168)', st.MainBlue)]:
        ax.plot(ph.columns - 1, 1000 * ph.loc[k].values, color=c, marker='o', ms=3, label=k)
    ax.set_xlabel('Hour of the forecast day (forecast issued at 12:00 of the previous day)')
    ax.set_ylabel('MAE (MW)')
    ax.set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 23])
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch1_rec_direct', save_it)
    S = bt.summary(res, ['MAE', 'RMSE', 'MASE'])
    return {'n_origins': int(len(org)), 'first': day_str(df.index[org[0] + 1]), 'last': day_str(df.index[org[-1] + 1]),
            'mae': {k: 1000 * float(v) for k, v in S['MAE'].items()}, 'mase': S['MASE'].to_dict(),
            'h1': {k: 1000 * float(ph.loc[k, 1]) for k in ph.index}, 'h24': {k: 1000 * float(ph.loc[k, 24]) for k in ph.index},
            'n_better_direct': int((ph.loc['Direct'] < ph.loc['Recursive']).sum()),
            'n_better_direct_mimo': int((ph.loc['Direct'] < ph.loc['MIMO']).sum())}


# =============================================================================
# 3. BASELINES AS THE NULL HYPOTHESIS
# =============================================================================
BASE = ['Mean', 'Naive', 'Drift', 'Seasonal naive (24)', 'Seasonal naive (168)']


def baseline_backtest():
    df = load_frame()
    y = df['y'].values
    org = day_ahead_origins(df)
    models = {'Mean': bt.Mean(), 'Naive': bt.Naive(), 'Drift': bt.Drift(),
              'Seasonal naive (24)': bt.SeasonalNaive(24), 'Seasonal naive (168)': bt.SeasonalNaive(168)}
    res = bt.backtest(y, models, org, H=24, window='sliding', size=24 * MEAN_WIN, m=24, gap=ISSUE_GAP, scale_size=SCALE_H)
    res['hour'] = df['hour'].values[res['target'].values]
    res['dow'] = df['dow'].values[res['target'].values]
    res['hol'] = df['hol'].values[res['target'].values]
    return df, org, res


def fig_baselines(save_it=True):
    df, org, res = baseline_backtest()
    S = bt.summary(res, ['MAE', 'RMSE', 'MAPE', 'sMAPE', 'MASE', 'RMSSE'])
    byh = res.assign(a=(res.y - res.yhat).abs()).groupby(['model', 'hour'])['a'].mean().unstack('hour')
    byd = res.assign(a=(res.y - res.yhat).abs()).groupby(['model', 'dow'])['a'].mean().unstack('dow')
    fig, ax = plt.subplots(figsize=(9, 3.8))
    for k in BASE:
        ax.plot(byh.columns, 1000 * byh.loc[k].values, color=COL[k], marker='o', ms=2.5, label=k)
    ax.set_yscale('log')
    ax.set_xlabel('Hour of the forecast day (local time)')
    ax.set_ylabel('MAE (MW, log scale)')
    ax.set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 23])
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch1_baselines_hour', save_it)
    hol_all = res[res.hol == 1].assign(a=lambda r: (r.y - r.yhat).abs()).groupby('model')['a'].mean()
    fig, ax = plt.subplots(figsize=(9, 3.4))
    w = 0.38
    x = np.r_[np.arange(7), 7.6]                                   # the public holidays as an eighth group, set apart
    for i, k in enumerate(['Seasonal naive (24)', 'Seasonal naive (168)']):
        ax.bar(x + (i - 0.5) * w, 1000 * np.r_[byd.loc[k].values, hol_all[k]], w, color=COL[k], label=k)
    ax.axvline(7.0, color=st.MainBlue, lw=0.6, ls=':')
    ax.set_xticks(x)
    ax.set_xticklabels(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun', 'Holiday'])
    ax.set_ylabel('MAE (MW)')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch1_baselines_dow', save_it)
    hol = res[res.model == 'Seasonal naive (168)'].groupby('hol').apply(bt.mae, include_groups=False)
    days = res[(res.model == 'Seasonal naive (24)')].groupby('origin').apply(bt.mae, include_groups=False)
    days7 = res[(res.model == 'Seasonal naive (168)')].groupby('origin').apply(bt.mae, include_groups=False)
    # worked example: one working day, the evening hour 18:00
    days_ = df.index[org + 1]
    ex = [i for i, d in enumerate(days_) if d >= pd.Timestamp('2025-03-01') and d.dayofweek == 2
          and df['hol'].values[org[i] + 1] == 0][0]
    t0 = org[ex]
    r24 = res[(res.model == 'Seasonal naive (24)') & (res.origin == t0)]
    r168 = res[(res.model == 'Seasonal naive (168)') & (res.origin == t0)]
    T18 = t0 + 19
    # at 12:00 of d-1 the hour 18:00 of d-1 is not yet observed: the lag-24 forecast uses 18:00 of d-2
    example = {'day': day_str(df.index[t0 + 1]), 'y18': float(df['y'].values[T18]), 'f24': float(df['y'].values[T18 - 48]),
               'f168': float(df['y'].values[T18 - 168]), 'mae24': bt.mae(r24), 'mae168': bt.mae(r168),
               'scale': float(r24['scale_mae'].iloc[0]), 'mase24': bt.mae(r24) / float(r24['scale_mae'].iloc[0]),
               'mase168': bt.mae(r168) / float(r168['scale_mae'].iloc[0])}
    return {'n_origins': int(len(org)), 'first': day_str(df.index[org[0] + 1]), 'last': day_str(df.index[org[-1] + 1]),
            'example': example,
            'table': {k: {m: float(S.loc[k, m]) for m in S.columns} for k in S.index},
            'mae_mw': {k: 1000 * float(S.loc[k, 'MAE']) for k in S.index},
            'dow': {k: [1000 * float(v) for v in byd.loc[k].values] for k in byd.index},
            'hol_mae': 1000 * float(hol.get(1, np.nan)), 'nonhol_mae': 1000 * float(hol.get(0, np.nan)),
            'hol_mae24': 1000 * float(hol_all['Seasonal naive (24)']),
            'share_days_24_wins': float(np.mean(days.values < days7.values)),
            'hour_best168': int(byh.loc['Seasonal naive (168)'].idxmin()),
            'hour_worst168': int(byh.loc['Seasonal naive (168)'].idxmax())}


# =============================================================================
# 3b. A WEAK BASELINE: DAILY LOAD, ROLLING WEEKLY MEAN AGAINST STRONGER NULLS
# =============================================================================
DAILY_H = 7                            # horizons (days) of the daily-load comparison


class CalendarRegression:
    """OLS of the daily load on weekday dummies, a holiday dummy and annual Fourier terms (K = 2); the calendar of the
    target days is known in advance, so the forecast uses no future load."""
    name = 'Calendar regression'

    def __init__(self, dates, hol, K=2):
        self.d, self.hol, self.K = pd.DatetimeIndex(dates), np.asarray(hol, dtype=float), K

    def X(self, idx):
        d = self.d[idx]
        doy = 2 * np.pi * d.dayofyear.values / 365.25
        four = [f(k * doy) for k in range(1, self.K + 1) for f in (np.sin, np.cos)]
        return np.column_stack([np.eye(7)[d.dayofweek][:, 1:], self.hol[idx]] + four)

    def fit(self, y):
        self.n0 = len(y)
        self.b = ols(self.X(np.arange(len(y))), np.asarray(y, dtype=float))
        return self

    def predict(self, hist, H):
        idx = np.arange(len(hist), len(hist) + H)
        return np.c_[np.ones(H), self.X(idx)] @ self.b


def fig_daily(save_it=True):
    tab = ro_load_hourly()
    y = tab.sum(axis=1)                                            # daily energy (GWh)
    hol = y.index.isin(ro_holidays(range(y.index[0].year, y.index[-1].year + 1)))
    first = int(np.searchsorted(y.index, pd.Timestamp(LOAD_EVAL))) - 1
    org = bt.origins(len(y), first=first, step=1, H=DAILY_H)
    models = {'Rolling 7-day mean': bt.FunctionModel(f=lambda h, H: np.full(H, np.mean(h[-7:])), name='Rolling 7-day mean'),
              'Seasonal naive (7)': bt.SeasonalNaive(7),
              'Calendar regression': CalendarRegression(y.index, hol)}
    res = bt.backtest(y.values, models, org, H=DAILY_H, window='expanding', refit_every=REFIT_DAYS, m=7)
    S = bt.summary(res, ['MAE', 'MASE', 'MAPE'])
    ph = bt.per_horizon(res, 'MAE')
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for k, c in [('Rolling 7-day mean', st.Amber), ('Seasonal naive (7)', st.MainBlue), ('Calendar regression', st.Forest)]:
        ax.plot(ph.columns, ph.loc[k].values, color=c, marker='o', label=f'{k} (MASE {S.loc[k, "MASE"]:.2f})')
    ax.set_xlabel('Horizon (days)')
    ax.set_ylabel('MAE (GWh per day)')
    ax.set_xticks(range(1, DAILY_H + 1))
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch1_daily_baselines', save_it)
    rel = bt.relative(res, 'MAE', ref='Rolling 7-day mean')
    return {'n_origins': int(len(org)), 'first': day_str(y.index[org[0] + 1]), 'last': day_str(y.index[org[-1] + 1]),
            'mean_daily': float(y.loc[LOAD_EVAL:].mean()),
            'mae': S['MAE'].to_dict(), 'mase': S['MASE'].to_dict(), 'mape': S['MAPE'].to_dict(),
            'h1': ph[1].to_dict(), 'h7': ph[DAILY_H].to_dict(), 'gmean_rel': rel['gmean'].to_dict()}


# =============================================================================
# 4. ERROR MEASURES AND THEIR PATHOLOGIES
# =============================================================================
def fig_smape(save_it=True):
    """Absolute percentage error and 'symmetric' APE of a forecast f of y = 100."""
    y0 = 100.0
    f = np.linspace(0, 400, 801)
    ape = 100 * np.abs(y0 - f) / y0
    sape = 200 * np.abs(y0 - f) / (y0 + f)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(f, ape, color=st.MainBlue, label='APE = 100|y - f| / |y|')
    ax.plot(f, sape, color=st.IDAred, label='sAPE = 200|y - f| / (|y| + |f|)')
    ax.axvline(y0, color=st.DarkText, ls=':', lw=0.8)
    ax.axhline(200, color=st.Amber, ls='--', lw=0.8, label='Upper bound of sAPE (200)')
    ax.set_xlabel('Forecast f (actual value y = 100)')
    ax.set_ylabel('Error (%)')
    ax.set_ylim(0, 310)
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch1_smape', save_it)
    sa = lambda y, f: 200 * abs(y - f) / (abs(y) + abs(f))       # noqa: E731
    return {'over50': sa(100, 150), 'under50': sa(100, 50), 'ape50': 50.0, 'over_x2': sa(100, 200),
            'under_half': sa(100, 50), 'zero_actual': sa(0, 1), 'zero_fc': sa(100, 0),
            'ape_zero_fc': 100.0, 'ape_x3': 200.0, 'sape_x3': sa(100, 300), 'sape_inf': 200.0}


def fredmd_panel():
    """Transformed FRED-MD panel (codes of McCracken and Ng 2016), balanced from 1960-03 to the last month observed
    for at least 90% of the series; series with gaps in this sample are dropped."""
    X, codes = fredmd(FREDMD_VINTAGE)
    Z = fredmd_transform(X, codes).loc['1960-03-01':]
    ok = Z.notna().mean(axis=1)
    end = ok[ok >= 0.9].index[-1]
    Z = Z.loc[:end].dropna(axis=1)
    return Z, codes, X


def ar1_fit(y):
    return ols(y[:-1, None], y[1:])


def ar1_pred(b, hist, H):
    f, x = [], float(hist[-1])
    for _ in range(H):
        x = b[0] + b[1] * x
        f.append(x)
    return np.array(f)


def md_models():
    return {'Mean': bt.Mean(), 'Naive': bt.Naive(), 'AR(1)': bt.FunctionModel(fit_fn=ar1_fit, pred_fn=ar1_pred, name='AR(1)'),
            'Mean of last 12': bt.FunctionModel(f=lambda h, H: np.full(H, np.mean(h[-12:])), name='Mean of last 12')}


def md_backtest():
    Z, codes, _ = fredmd_panel()
    first = Z.index.get_loc(Z.loc[MD_EVAL:].index[0]) - 1
    out = []
    for c in Z.columns:
        y = Z[c].values
        org = bt.origins(len(y), first=first, step=1, H=1)
        r = bt.backtest(y, md_models(), org, H=1, window='expanding', m=1)
        r['series'] = c
        out.append(r)
    return Z, codes, pd.concat(out, ignore_index=True)


MD_METRICS = ['MAE', 'RMSE', 'MAPE', 'MASE', 'RMSSE']   # MAPE only to count the zero targets; percentage
# measures are not ranked: the transformed series are growth rates and differences, without a natural zero


def fig_metrics(save_it=True):
    Z, codes, res = md_backtest()
    per = {m: res.groupby(['series', 'model']).apply(bt.METRICS[m], include_groups=False).unstack('model')
           for m in MD_METRICS}
    models = list(md_models())
    rel = per['MAE'].div(per['MAE']['Naive'], axis=0)
    agg = pd.DataFrame({
        'Mean MAE (scale-dependent)': per['MAE'].mean(),
        'Mean RMSE (scale-dependent)': per['RMSE'].mean(),
        'Mean MASE': per['MASE'].mean(),
        'Mean RMSSE': per['RMSSE'].mean(),
        'Rel. MAE, arithmetic mean': rel.mean(),
        'Rel. MAE, geometric mean': rel.apply(bt.gmean),
        'Share of series lost (MAE)': 1 - per['MAE'].eq(per['MAE'].min(axis=1), axis=0).mean(),
    }).T[models]
    ranks = agg.rank(axis=1, method='min').where(np.isfinite(agg))     # no ranking where the measure is infinite
    fig, ax = plt.subplots(figsize=(9, 4.4))
    cmap = matplotlib.colors.ListedColormap([st.Forest, '#9CCB9E', '#F2C1A0', st.IDAred])
    ax.imshow(np.ma.masked_invalid(ranks.values.astype(float)), cmap=cmap, vmin=0.5, vmax=4.5, aspect='auto')
    for i in range(ranks.shape[0]):
        for j in range(ranks.shape[1]):
            v = agg.values[i, j]
            txt = 'infinite' if not np.isfinite(v) else (f'{v:.3g}' if abs(v) < 1e4 else f'{v:.2e}')
            rk = ranks.values[i, j]
            ax.text(j, i, f'{int(rk)}  ({txt})' if np.isfinite(rk) else 'infinite: some y = 0', ha='center',
                    va='center', fontsize=10, color='white' if rk in (1, 4) else st.DarkText)
    ax.set_xticks(range(len(models)))
    ax.set_xticklabels(models)
    ax.set_yticks(range(len(agg)))
    ax.set_yticklabels(agg.index)
    ax.tick_params(length=0)
    for s_ in ax.spines.values():
        s_.set_visible(False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=f'Rank {k}') for k, c in
                       zip(range(1, 5), [st.Forest, '#9CCB9E', '#F2C1A0', st.IDAred])],
              loc='upper center', bbox_to_anchor=(0.5, -0.06), ncol=4, frameon=False)
    plt.tight_layout()
    save('aits_ch1_metric_ranks', save_it)
    # Davydenko and Fildes: arithmetic versus geometric mean of relative MAE (AR(1) against naive)
    r = (per['MAE']['AR(1)'] / per['MAE']['Naive']).values
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.hist(np.log2(r), bins=30, color=st.MainBlue, alpha=0.8, label='Series (log2 of relative MAE, AR(1) / naive)')
    ax.axvline(np.log2(np.mean(r)), color=st.IDAred, ls='--', label='log2 of the arithmetic mean of AR(1) / naive')
    ax.axvline(-np.log2(np.mean(1 / r)), color=st.Orange, ls='--', label='minus log2 of the arithmetic mean of naive / AR(1)')
    ax.axvline(np.log2(bt.gmean(r)), color=st.Forest, lw=2, label='log2 of the geometric mean (symmetric)')
    ax.set_xlabel('log2 relative MAE (negative: AR(1) more accurate)')
    ax.set_ylabel('Number of series')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch1_relmae', save_it)
    worst = per['MAPE']['Naive'].replace(np.inf, np.nan).sort_values(ascending=False)
    n_inf = int(np.isinf(per['MAPE']['Naive']).sum())
    n_months = int(res[res.series == Z.columns[0]].groupby('model').size().iloc[0])
    return {'n_series': int(Z.shape[1]), 'n_months': n_months, 'first': str(Z.loc[MD_EVAL:].index[0].date())[:7],
            'last': str(Z.index[-1].date())[:7], 'agg': {i: agg.loc[i].to_dict() for i in agg.index},
            'ranks': {i: ranks.loc[i].fillna(0).to_dict() for i in ranks.index},
            'amean_ar_naive': float(np.mean(r)), 'amean_naive_ar': float(np.mean(1 / r)), 'gmean_ar_naive': bt.gmean(r),
            'share_ar_better': float(np.mean(r < 1)), 'mape_worst_series': worst.index[0],
            'mape_worst_value': float(worst.iloc[0]), 'n_mape_inf': n_inf,
            'n_zero_actual': int((res[res.model == 'Naive']['y'] == 0).sum()), 'mape_median_naive': float(per['MAPE']['Naive'].median()),
            'n_codes': {str(k): int(v) for k, v in codes[Z.columns].value_counts().items()}}


def fig_error_laws(save_it=True):
    """Gauss's normal law of errors and Laplace's first law of errors (double exponential), both with unit variance."""
    x = np.linspace(-4, 4, 801)
    nrm = np.exp(-x ** 2 / 2) / np.sqrt(2 * np.pi)
    b = 1 / np.sqrt(2)
    lap = np.exp(-np.abs(x) / b) / (2 * b)
    for name, main, other, lab_m, lab_o, col in [
            ('aits_ch1_law_normal', nrm, lap, 'Normal density, $\\sigma = 1$', 'Laplace density, same variance', st.MainBlue),
            ('aits_ch1_law_laplace', lap, nrm, 'Laplace density, $b = 1/\\sqrt{2}$', 'Normal density, same variance', st.IDAred)]:
        fig, ax = plt.subplots(figsize=(7.5, 2.9))
        ax.fill_between(x, 0, main, color=col, alpha=0.18, lw=0)
        ax.plot(x, main, color=col, lw=2, label=lab_m)
        ax.plot(x, other, color=st.Orange, lw=1.2, ls='--', label=lab_o)
        ax.axvline(0, color=col, lw=0.8, ls=':')
        ax.set_xlabel('Error $e$')
        ax.set_ylabel('Density')
        ax.set_xlim(-4, 4)
        ax.set_ylim(0, None)
        ax.legend(frameon=False, loc='upper right', fontsize=9)
        plt.tight_layout()
        save(name, save_it)
    e = np.linspace(-3, 3, 601)
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.plot(e, e ** 2, color=st.MainBlue, lw=2, label='Squared error $e^2$ (mean)')
    ax.plot(e, np.abs(e), color=st.IDAred, lw=2, label='Absolute error $|e|$ (median)')
    ax.plot(e, np.maximum(0.9 * e, -0.1 * e), color=st.Forest, lw=2,
            label='Pinball loss, $\\tau = 0.9$ (0.9-quantile)')
    ax.axhline(0, color=st.DarkText, lw=0.5)
    ax.axvline(0, color=st.DarkText, lw=0.5)
    ax.set_xlabel('Error $e = y - x$ (negative: over-forecast)')
    ax.set_ylabel('Loss')
    ax.set_xlim(-3, 3)
    ax.set_ylim(0, 4)
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch1_losses', save_it)
    from scipy import stats
    # unit variance: tail mass beyond 3, excess kurtosis, and the asymptotic variance (times n) of the sample mean and median
    # (median: 1 / (4 f(0)^2)); the efficient location estimator is the mean for normal errors, the median for Laplace errors
    return {'peak_normal': float(nrm.max()), 'peak_laplace': float(lap.max()),
            'tail3_normal': float(2 * stats.norm.sf(3)), 'tail3_laplace': float(np.exp(-3 / b)),
            'kurt_normal': 3.0, 'kurt_laplace': 6.0,
            'var_median_normal': float(1 / (4 * stats.norm.pdf(0) ** 2)), 'var_median_laplace': float(1 / (4 * (1 / (2 * b)) ** 2)),
            'var_mean': 1.0}


def pinball(y, f, tau):
    e = y - f
    return np.mean(np.maximum(tau * e, (tau - 1) * e))


def fig_elicit(save_it=True):
    """Seasonal naive (168) corrected by the mean, the median or the 0.9-quantile of its errors at the same hour of the
    week over the previous 8 weeks; each loss should favour the correction it is consistent for (Gneiting 2011)."""
    df = load_frame()
    y = df['y'].values
    org = day_ahead_origins(df)
    T = (org[:, None] + np.arange(1, 25)[None, :]).ravel()
    base = y[T - 168]
    E = np.column_stack([y[T - 168 * k] - y[T - 168 * (k + 1)] for k in range(1, 9)])   # past errors, known at t
    fc = {'Mean correction': base + E.mean(1), 'Median correction': base + np.median(E, 1),
          '0.9-quantile correction': base + np.quantile(E, 0.9, axis=1)}
    yt = y[T]
    L = {'Squared loss': lambda f: np.mean((yt - f) ** 2), 'Absolute loss': lambda f: np.mean(np.abs(yt - f)),
         'Pinball loss, tau = 0.9': lambda f: pinball(yt, f, 0.9)}
    tab = pd.DataFrame({ln: {k: lf(f) for k, f in fc.items()} for ln, lf in L.items()})
    relt = tab / tab.min()
    fig, ax = plt.subplots(figsize=(9, 3.6))
    w = 0.26
    x = np.arange(3)
    for i, (k, c) in enumerate(zip(fc, [st.MainBlue, st.Forest, st.IDAred])):
        ax.bar(x + (i - 1) * w, 100 * (relt.loc[k].values - 1), w, color=c, label=k)
    ax.set_xticks(x)
    ax.set_xticklabels(tab.columns)
    ax.set_ylabel('Loss above the best forecast (%)')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch1_elicit', save_it)
    skew = float(pd.Series((yt - base)).skew())
    return {'tab': {k: tab[k].to_dict() for k in tab.columns}, 'rel': {k: relt[k].to_dict() for k in relt.columns},
            'best': {k: tab[k].idxmin() for k in tab.columns}, 'skew': skew, 'n': int(len(yt))}


# =============================================================================
# 5. VALIDATION FOR DEPENDENT DATA
# =============================================================================
def fig_holdout(save_it=True):
    """Relative MAE of the two seasonal naive forecasts on consecutive 4-week holdouts and on the full rolling origin."""
    df, org, res = baseline_backtest()
    r = res[res.model.isin(['Seasonal naive (24)', 'Seasonal naive (168)'])].copy()
    r['block'] = (r['origin'] - org[0]) // (24 * 28)
    m = r.assign(a=(r.y - r.yhat).abs()).groupby(['block', 'model'])['a'].mean().unstack('model')
    m = m[r.groupby('block')['origin'].nunique() == 28]                        # complete 4-week blocks only
    ratio = m['Seasonal naive (168)'] / m['Seasonal naive (24)']
    starts = [df.index[org[0] + 1 + 24 * 28 * int(b)] for b in ratio.index]
    full = bt.mae(r[r.model == 'Seasonal naive (168)']) / bt.mae(r[r.model == 'Seasonal naive (24)'])
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.bar(starts, ratio.values, width=20, color=[st.Forest if v < 1 else st.IDAred for v in ratio.values])

    ax.axhline(1, color=st.DarkText, lw=0.8)
    ax.axhline(full, color=st.MainBlue, ls='--', lw=1.4)
    ax.set_ylabel('MAE ratio, lag 168 / lag 24')
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    st.legend_outside_bottom(ax, ncol=3, handles=[
        Patch(color=st.Forest, label='4-week holdout, lag 168 better'),
        Patch(color=st.IDAred, label='4-week holdout, lag 24 better'),
        Line2D([], [], color=st.MainBlue, ls='--', label='Rolling origin over the whole period')])
    plt.tight_layout()
    save('aits_ch1_holdout', save_it)
    return {'n_blocks': int(len(ratio)), 'share_168_wins': float(np.mean(ratio < 1)), 'min': float(ratio.min()),
            'max': float(ratio.max()), 'full': float(full), 'min_block': day_str(starts[int(np.argmin(ratio.values))]),
            'max_block': day_str(starts[int(np.argmax(ratio.values))])}


# =============================================================================
# 6. CASE STUDY: BERGMEIR, HYNDMAN AND KOO (2018), SECTION 4
# =============================================================================
# The paper's Table 1 (linear AR models, series length 200), RMSE columns: (MAPAE, MPAE) by procedure and AR order
BHK_PAPER = {
    'AR(3)': {'5-fold CV': [(0.098, -0.000), (0.089, 0.004), (0.090, 0.006), (0.092, 0.006), (0.094, 0.007)],
              'LOOCV': [(0.098, -0.002), (0.089, 0.002), (0.090, 0.002), (0.091, 0.001), (0.093, 0.001)],
              'nonDepCV': [(0.423, 0.411), (0.510, 0.505), (0.630, 0.628), (1.014, 1.014), (6.137, 6.137)],
              'OOS': [(0.170, -0.010), (0.157, -0.004), (0.158, -0.002), (0.160, -0.002), (0.163, -0.001)]},
    'MA(1)': {'5-fold CV': [(0.113, 0.013), (0.106, 0.008), (0.102, 0.012), (0.100, 0.009), (0.100, 0.012)],
              'LOOCV': [(0.113, 0.011), (0.105, 0.005), (0.101, 0.009), (0.099, 0.005), (0.098, 0.007)],
              'nonDepCV': [(0.264, 0.244), (0.359, 0.352), (0.482, 0.480), (0.862, 0.861), (10.225, 10.224)],
              'OOS': [(0.192, -0.010), (0.181, -0.006), (0.173, -0.003), (0.171, -0.003), (0.171, -0.005)]},
    'AR(12)': {'5-fold CV': [(150.890, -43.549), (154.210, -50.193), (158.004, -59.821), (166.364, -80.904), (172.824, -95.194)],
               'LOOCV': [(150.661, -44.063), (154.152, -52.161), (157.858, -62.983), (166.496, -84.866), (173.410, -100.682)],
               'nonDepCV': [(206.934, 126.776), (245.753, 187.501), (332.597, 292.792), (690.263, 664.060), (8101.953, 8090.237)],
               'OOS': [(157.690, -25.556), (161.896, -28.484), (165.107, -34.500), (171.390, -40.088), (177.577, -42.417)]}}
PROCS = ['5-fold CV', 'LOOCV', 'nonDepCV', 'OOS']


def usaccdeaths():
    """Monthly accidental deaths in the USA, 1973-1978 (Brockwell and Davis 1991; R data set USAccDeaths), saved once
    in data/misc."""
    path = os.path.join(DATA_DIR, 'misc', 'usaccdeaths.csv')
    if not os.path.exists(path):
        import statsmodels.api as sm
        d = sm.datasets.get_rdataset('USAccDeaths', 'datasets').data
        os.makedirs(os.path.dirname(path), exist_ok=True)
        d.to_csv(path, index=False)
    return pd.read_csv(path)['value'].values.astype(float)


def random_roots(rng, k):
    """Real roots of the characteristic polynomial, modulus uniform on [1.1, 5], random sign."""
    return rng.uniform(1.1, 5.0, k) * rng.choice([-1, 1], k)


def bhk_series(dgp, rng, n=BHK_N, burn=200, sar=None):
    e = rng.normal(size=n + burn)
    if dgp == 'AR(3)':
        c = np.poly(1 / random_roots(rng, 3))          # prod(1 - z/r_i) = 1 - phi_1 z - ... (monic in 1/r)
        phi = -c[1:]
        y = np.zeros(n + burn)
        for t in range(3, n + burn):
            y[t] = phi @ y[t - 3:t][::-1] + e[t]
    elif dgp == 'MA(1)':
        th = 1 / random_roots(rng, 1)[0]
        y = e.copy()
        y[1:] += th * e[:-1]
    else:                                              # AR(12) fitted to USAccDeaths
        b, s = sar
        y = np.zeros(n + burn)
        y[:12] = usaccdeaths()[:12]
        e = s * e
        for t in range(12, n + burn):
            y[t] = b[0] + b[1:] @ y[t - 12:t][::-1] + e[t]
    y = y[burn:]
    return y - y.min() + 1                             # 'made entirely positive by subtracting the minimum and adding 1'


def sar_params():
    x = usaccdeaths()
    X = np.column_stack([x[12 - k:len(x) - k] for k in range(1, 13)])
    b = ols(X, x[12:])
    r = x[12:] - np.c_[np.ones(len(X)), X] @ b
    return b, float(np.sqrt(r @ r / (len(r) - 13)))


def embed(y, p=BHK_PMAX):
    """Rows [y_{t-1}, ..., y_{t-p}, y_t] of the embedded series (matrix (2) of the paper)."""
    X = np.column_stack([y[p - k:len(y) - k] for k in range(1, p + 1)])
    return X, y[p:], np.arange(p, len(y))


class LinAR:
    def __init__(self, p):
        self.p = p

    def fit(self, X, y):
        self.b = ols(X[:, :self.p], y)
        return self

    def predict(self, X):
        return np.c_[np.ones(len(X)), X[:, :self.p]] @ self.b


class MLP:
    """5 hidden logistic units, weight decay 0.00316, BFGS-type optimiser (the nnet settings of Section 4.4)."""
    def __init__(self, p, seed=0):
        from sklearn.neural_network import MLPRegressor
        self.p = p
        self.m = MLPRegressor(hidden_layer_sizes=(5,), activation='logistic', solver='lbfgs', alpha=0.00316,
                              max_iter=500, random_state=seed)

    def fit(self, X, y):
        self.m.fit(X[:, :self.p], y)
        return self

    def predict(self, X):
        return self.m.predict(X[:, :self.p])


def errs(y, f):
    e = y - f
    return np.sqrt(np.mean(e ** 2)), np.mean(np.abs(e))


def bhk_trial(y, make, rng, procs=PROCS):
    """Estimated (RMSE, MAE) of each procedure on the in-set and the out-set error PE of the model fitted on the in-set."""
    X, Y, t = embed(y)
    ins = t < BHK_IN
    Xi, Yi, ti = X[ins], Y[ins], t[ins]
    out = {}
    folds = rng.permutation(len(Yi)) % 5
    if '5-fold CV' in procs or 'nonDepCV' in procs:
        f_cv, f_nd = np.empty(len(Yi)), np.empty(len(Yi))
        for k in range(5):
            te = folds == k
            f_cv[te] = make().fit(Xi[~te], Yi[~te]).predict(Xi[te])
            far = np.min(np.abs(ti[~te][:, None] - ti[te][None, :]), axis=1) > BHK_PMAX
            tr = np.where(~te)[0][far]
            if len(tr) > 6:
                f_nd[te] = make().fit(Xi[tr], Yi[tr]).predict(Xi[te])
            else:                                      # (almost) no training row left: predict the training mean
                f_nd[te] = Yi[tr].mean() if len(tr) else Yi[~te].mean()
        out['5-fold CV'], out['nonDepCV'] = errs(Yi, f_cv), errs(Yi, f_nd)
    if 'LOOCV' in procs:
        m = make()
        Z = np.c_[np.ones(len(Xi)), Xi[:, :m.p]]
        Hd = np.einsum('ij,ji->i', Z, np.linalg.pinv(Z.T @ Z) @ Z.T)
        r = Yi - Z @ ols(Xi[:, :m.p], Yi)
        out['LOOCV'] = errs(Yi, Yi - r / (1 - Hd))
    n_oos = int(round(0.2 * len(Yi)))                 # OOS: the last 20% of the in-set rows
    out['OOS'] = errs(Yi[-n_oos:], make().fit(Xi[:-n_oos], Yi[:-n_oos]).predict(Xi[-n_oos:]))
    pe = errs(Y[~ins], make().fit(Xi, Yi).predict(X[~ins]))
    return out, pe


def bhk_run(kind, reps, procs):
    rng = np.random.default_rng(SEED)
    sar = sar_params()
    res = {}
    for dgp in ['AR(3)', 'MA(1)', 'AR(12)']:
        acc = {(pr, p): [] for pr in procs for p in range(1, BHK_PMAX + 1)}
        for r in range(reps):
            y = bhk_series(dgp, rng, sar=sar)
            for p in range(1, BHK_PMAX + 1):
                make = (lambda p=p: LinAR(p)) if kind == 'linear' else (lambda p=p, r=r: MLP(p, seed=r))
                est, pe = bhk_trial(y, make, np.random.default_rng(SEED + r), procs)
                for pr in procs:
                    acc[(pr, p)].append([est[pr][0] - pe[0], est[pr][1] - pe[1]])
        res[dgp] = {pr: [[float(np.mean(np.abs(np.array(acc[(pr, p)])[:, 0]))), float(np.mean(np.array(acc[(pr, p)])[:, 0])),
                          float(np.mean(np.abs(np.array(acc[(pr, p)])[:, 1]))), float(np.mean(np.array(acc[(pr, p)])[:, 1]))]
                         for p in range(1, BHK_PMAX + 1)] for pr in procs}
        print('  bhk', kind, dgp, 'done')
    return res


def fig_bhk(save_it=True):
    lin = bhk_run('linear', BHK_REPS_LIN, PROCS)
    mlp = bhk_run('mlp', BHK_REPS_MLP, ['5-fold CV', 'nonDepCV', 'OOS'])
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.9))
    cols = {'5-fold CV': st.MainBlue, 'LOOCV': st.Teal, 'OOS': st.IDAred}
    for ax, dgp in zip(axs, ['AR(3)', 'MA(1)', 'AR(12)']):
        for pr in ['5-fold CV', 'LOOCV', 'OOS']:
            v = [lin[dgp][pr][p][0] for p in range(BHK_PMAX)]
            ax.plot(range(1, 6), v, color=cols[pr], marker='o', label=f'{pr} (replication)')
            pv_ = [BHK_PAPER[dgp][pr][p][0] for p in range(BHK_PMAX)]
            ax.plot(range(1, 6), pv_, color=cols[pr], ls='--', marker='x', label=f'{pr} (paper, Table 1)')
        ax.set_title(f'DGP: {dgp}' + (' (misspecified models)' if dgp == 'AR(12)' else ''))
        ax.set_xlabel('Order of the fitted AR model')
        ax.set_xticks(range(1, 6))
    axs[0].set_ylabel('MAPAE of the RMSE estimate')
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.12, 1, 1))
    save('aits_ch1_bhk', save_it)
    return {'linear': lin, 'mlp': mlp, 'reps_lin': BHK_REPS_LIN, 'reps_mlp': BHK_REPS_MLP, 'paper': BHK_PAPER,
            'sar_sd': sar_params()[1]}


# =============================================================================
# 7. OVERLAPPING h-STEP TARGETS: PURGING AND EMBARGO
# =============================================================================
def purge_data():
    """Daily mean load: target = mean of the next PURGE_H days (overlapping targets); smooth inputs known at the origin:
    the 7-day and 28-day means, the 7-day mean a week earlier, the 28-day mean four weeks earlier and the last day.
    Rows up to 2024 form the development sample (in-set), rows from 31 December 2024 the out-set."""
    d = ro_load_hourly().mean(axis=1)
    v = d.values
    m7, m28 = pd.Series(v).rolling(7).mean().values, pd.Series(v).rolling(28).mean().values
    T = np.arange(PURGE_L, len(v) - PURGE_H)
    X = np.column_stack([m7[T], m28[T], m7[T - 7], m28[T - 28], v[T]])
    Y = np.array([v[t + 1:t + 1 + PURGE_H].mean() for t in T])
    dates = d.index[T]
    ins = dates <= pd.Timestamp('2024-12-31') - pd.Timedelta(days=PURGE_H)
    outs = dates >= pd.Timestamp('2024-12-31')
    return X, Y, np.arange(len(T)), ins, outs, dates


def knn():
    """The learner of the purging experiment: a random forest (200 fully grown trees)."""
    from sklearn.ensemble import RandomForestRegressor
    return RandomForestRegressor(n_estimators=200, random_state=SEED, n_jobs=-1)


def cv_mae(X, Y, t, gap, shuffle, K=5, seed=SEED):
    """K-fold CV MAE; training rows within `gap` days of any test row are purged (both sides: purge + embargo)."""
    rng = np.random.default_rng(seed)
    fold = rng.permutation(len(Y)) % K if shuffle else (np.arange(len(Y)) * K) // len(Y)
    f = np.empty(len(Y))
    ntr = []
    for k in range(K):
        te = fold == k
        dist = np.min(np.abs(t[~te][:, None] - t[te][None, :]), axis=1)
        tr = np.where(~te)[0][dist > gap]
        ntr.append(len(tr))
        if len(tr) < 50:                                           # purging has removed (almost) all training rows
            return np.nan, float(np.mean(ntr))
        f[te] = knn().fit(X[tr], Y[tr]).predict(X[te])
    return float(np.mean(np.abs(Y - f))), float(np.mean(ntr))


def fig_purge(save_it=True):
    X, Y, t, ins, outs, dates = purge_data()
    Xi, Yi, ti = X[ins], Y[ins], t[ins]
    gaps = [0, 1, 2, 3, 5, 7, 10, 14, 20, 28]
    S = [cv_mae(Xi, Yi, ti, g, True) for g in gaps]
    B = [cv_mae(Xi, Yi, ti, g, False) for g in gaps]
    shuf, blk = [1000 * a for a, _ in S], [1000 * a for a, _ in B]
    ntr_s, ntr_b = [b for _, b in S], [b for _, b in B]
    # out-of-sample reference: rolling origin over the in-set's last year (refit every 28 days, embargo PURGE_H days)
    first = np.where(dates[ins] >= pd.Timestamp('2024-01-01'))[0][0]
    fo = []
    for s in range(first, len(Yi), 28):
        tr = np.arange(0, s - PURGE_H)
        e = min(s + 28, len(Yi))
        fo.append(np.abs(Yi[s:e] - knn().fit(Xi[tr], Yi[tr]).predict(Xi[s:e])))
    roll = 1000 * float(np.mean(np.concatenate(fo)))
    # the error of the in-set model on the out-set
    oos = 1000 * float(np.mean(np.abs(Y[outs] - knn().fit(Xi, Yi).predict(X[outs]))))
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(gaps, shuf, color=st.IDAred, marker='o', label='Shuffled 5-fold CV')
    ax.plot(gaps, blk, color=st.MainBlue, marker='s', label='Blocked 5-fold CV')
    ax.axhline(roll, color=st.Forest, ls='--', label='Rolling origin on the last in-set year')
    ax.axvline(PURGE_H, color=st.Amber, ls=':', lw=1, label=f'gap = h = {PURGE_H}')
    ax.set_xlabel('Purge and embargo gap (days)')
    ax.set_ylabel('MAE (MW)')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch1_purge', save_it)
    return {'gaps': gaps, 'shuffled': shuf, 'blocked': blk, 'rolling': roll, 'ntr_shuffled': ntr_s, 'ntr_blocked': ntr_b, 'oos': oos, 'n_in': int(ins.sum()),
            'n_out': int(outs.sum()), 'first_in': day_str(dates[ins][0]), 'last_in': day_str(dates[ins][-1]),
            'ratio0': shuf[0] / roll, 'ratio_blk0': blk[0] / roll, 'ratio_blk_h': blk[gaps.index(PURGE_H)] / roll,
            'max_gap_shuffled': max(g for g, v in zip(gaps, shuf) if np.isfinite(v))}


# =============================================================================
# 8. LEAKAGE: TWO "FIND THE LEAK" DEMONSTRATIONS
# =============================================================================
def load_features(df, leak_centred=None):
    """Inputs of the day-ahead ridge model for each target hour T, issued at 12:00 of the previous day: the latest
    observed load at the same hour (24 hours earlier for hours 0-11, 48 hours for 12-23), the load 48 and 168 hours
    earlier, the last observed load (hour 11:00 of the day before), hour and weekday dummies, holiday flag. The leaky variants
    add a moving average of `leak_centred` hours CENTRED on T (it contains the target and the hours after it)."""
    y = df['y']
    hr = df['hour'].values
    last = pd.Series(y.values[np.clip(np.arange(len(y)) - hr - 13, 0, None)], index=y.index)   # 11:00 of day d-1
    last[np.arange(len(y)) - hr - 13 < 0] = np.nan
    lagd = y.shift(24).where(hr <= 11, y.shift(48))                # latest observed load at the same hour
    F = pd.DataFrame({'lagd': lagd, 'lag48': y.shift(48), 'lag168': y.shift(168), 'last': last,
                      'hol': df['hol']}, index=df.index)
    F = F.join(pd.get_dummies(df['hour'], prefix='h', dtype=float)).join(pd.get_dummies(df['dow'], prefix='d', dtype=float))
    if leak_centred:
        F['ma_centred'] = y.rolling(leak_centred, center=True).mean()
    return F


def ridge_backtest(df, F, full_scale=False, alpha=1.0):
    """Refit every REFIT_DAYS days on a sliding TRAIN_DAYS window; forecasts for every hour from LOAD_EVAL."""
    from sklearn.linear_model import Ridge
    y = df['y'].values
    ok = F.notna().all(axis=1).values
    Fv = F.values
    if full_scale:                                                 # LEAK: mean and sd of the whole sample
        mu, sd = np.nanmean(Fv, 0), np.nanstd(Fv, 0) + 1e-12
    days = pd.date_range(LOAD_EVAL, df.index[-1].normalize(), freq='D')
    pred = pd.Series(np.nan, index=df.index)
    for k in range(0, len(days), REFIT_DAYS):
        d0 = days[k]
        issue = d0 - pd.Timedelta(hours=ISSUE_GAP)                 # 12:00 of d0-1: first hour not yet complete
        tr = ok & (df.index < issue) & (df.index >= d0 - pd.Timedelta(days=TRAIN_DAYS))
        te = ok & (df.index >= d0) & (df.index < d0 + pd.Timedelta(days=REFIT_DAYS))
        if not full_scale:                                         # clean: training-window statistics only
            mu, sd = Fv[tr].mean(0), Fv[tr].std(0) + 1e-12
        m = Ridge(alpha=alpha).fit((Fv[tr] - mu) / sd, y[tr])
        pred[te] = m.predict((Fv[te] - mu) / sd)
    return pred


def fig_leak_load(save_it=True):
    df = load_frame()
    clean = ridge_backtest(df, load_features(df))
    scale = ridge_backtest(df, load_features(df), full_scale=True)
    c24 = ridge_backtest(df, load_features(df, leak_centred=24))
    c3 = ridge_backtest(df, load_features(df, leak_centred=3))
    y = df['y']
    ev = clean.notna() & c24.notna() & c3.notna()
    snaive = y.shift(168)
    out = {k: 1000 * float((y[ev] - p[ev]).abs().mean()) for k, p in
           [('Seasonal naive (168)', snaive), ('Clean pipeline', clean), ('Full-sample scaling', scale),
            ('Centred 24-hour mean', c24), ('Centred 3-hour mean', c3)]}
    fig, ax = plt.subplots(figsize=(9, 3.6))
    names = list(out)
    cols = [st.MainBlue, st.Forest, st.Amber, st.Orange, st.IDAred]
    ax.barh(names[::-1], [out[k] for k in names][::-1], color=cols[::-1])
    for i, k in enumerate(names[::-1]):
        ax.text(out[k], i, f' {out[k]:.0f}', va='center', fontsize=10, color=st.DarkText)
    ax.set_xlabel('MAE of the day-ahead forecast (MW)')
    ax.set_xlim(0, 1.15 * max(out.values()))
    plt.tight_layout()
    save('aits_ch1_leak_load', save_it)
    sn = out['Seasonal naive (168)']
    return {'mae': out, 'n_hours': int(ev.sum()), 'first': day_str(y[ev].index[0]), 'last': day_str(y[ev].index[-1]),
            'gain_clean': 1 - out['Clean pipeline'] / sn, 'gain_c24': 1 - out['Centred 24-hour mean'] / sn,
            'gain_c3': 1 - out['Centred 3-hour mean'] / sn,
            'gain_scale': 1 - out['Full-sample scaling'] / out['Clean pipeline']}


def pca_factors(Z, k):
    """First k principal components of the standardised panel (rows: months)."""
    Zs = (Z - Z.mean(0)) / Z.std(0)
    U, s, Vt = np.linalg.svd(Zs, full_matrices=False)
    return U[:, :k] * s[:k]


def di_forecasts(Z, ip, h, leak):
    """Direct h-step forecasts of y^h_{t+h} = (1200/h) ln(IP_{t+h}/IP_t) (Stock and Watson 2002): AR with DI_P lags of
    monthly growth, and the same plus DI_K factors. leak=True: factors from the full-sample PCA (fixed once)."""
    lip = np.log(ip.reindex(Z.index).values)
    g = 1200 * np.r_[np.nan, np.diff(lip)]
    yh = np.full(len(lip), np.nan)
    yh[:len(lip) - h] = 1200 / h * (lip[h:] - lip[:-h])
    Fall = pca_factors(Z.values, DI_K) if leak else None
    first = Z.index.get_loc(Z.loc[MD_EVAL:].index[0]) - h
    rows = []
    for t in range(first, len(lip) - h):
        F = Fall[:t + 1] if leak else pca_factors(Z.values[:t + 1], DI_K)
        s = np.arange(DI_P, t - h + 1)                           # estimation rows: targets observed by t
        lags = np.column_stack([g[s - j] for j in range(DI_P)])
        lags_t = np.array([g[t - j] for j in range(DI_P)])
        ar = ols(lags, yh[s])
        di = ols(np.c_[F[s], lags], yh[s])
        rows.append((Z.index[t + h], yh[t], np.r_[1, lags_t] @ ar, np.r_[1, F[t], lags_t] @ di))
    return pd.DataFrame(rows, columns=['target', 'y', 'ar', 'di']).set_index('target')


def fig_leak_fredmd(save_it=True):
    Z, codes, X = fredmd_panel()
    ip = X['INDPRO']
    out = {}
    for h in DI_H:
        for leak in (False, True):
            r = di_forecasts(Z, ip, h, leak)
            q = r.loc[:'2019-12-01']
            out[f'{h}_{int(leak)}'] = {'rel_mse': float(np.mean((r.y - r.di) ** 2) / np.mean((r.y - r.ar) ** 2)),
                                       'rel_mse_pre2020': float(np.mean((q.y - q.di) ** 2) / np.mean((q.y - q.ar) ** 2)),
                                       'mse_ar': float(np.mean((r.y - r.ar) ** 2)), 'n': int(len(r)),
                                       'first': str(r.index[0].date())[:7], 'last': str(r.index[-1].date())[:7]}
    fig, ax = plt.subplots(figsize=(9, 3.6))
    w = 0.36
    x = np.arange(len(DI_H))
    for i, (leak, c, lab) in enumerate([(0, st.Forest, 'Factors re-estimated at each origin'),
                                        (1, st.IDAred, 'Factors from the full-sample PCA')]):
        v = [out[f'{h}_{leak}']['rel_mse'] for h in DI_H]
        ax.bar(x + (i - 0.5) * w, v, w, color=c, label=lab)
        for xi, vi in zip(x + (i - 0.5) * w, v):
            ax.text(xi, vi, f'{vi:.2f}', ha='center', va='bottom', fontsize=10, color=st.DarkText)
    ax.axhline(1, color=st.DarkText, lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([f'h = {h} month' + ('s' if h > 1 else '') for h in DI_H])
    ax.set_ylabel('MSE relative to the AR benchmark')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch1_leak_fredmd', save_it)
    out['n_series'] = int(Z.shape[1])
    return out


def alfred_vintage(vdate):
    """INDPRO as published on vdate (ALFRED), saved once in data/fredmd/_alfred."""
    path = os.path.join(DATA_DIR, 'fredmd', '_alfred', f'INDPRO_{vdate}.csv')
    if not os.path.exists(path):
        s = read_alfred('INDPRO', vdate)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        s.to_csv(path)
    return pd.read_csv(path, index_col=0, parse_dates=True).iloc[:, 0]


def ar_next(g, p=DI_P):
    """AR(p) by OLS on a growth series; forecast of the next month."""
    g = np.asarray(g, dtype=float)
    X = np.column_stack([g[p - 1 - j:len(g) - 1 - j] for j in range(p)])
    b = ols(X, g[p:])
    return float(np.r_[1, g[-1:-p - 1:-1]] @ b)


def fig_realtime(save_it=True):
    latest = read_fred('INDPRO')
    gl = 1200 * np.log(latest).diff().dropna()
    rows = []
    for vd in pd.date_range(RT_FIRST, RT_LAST, freq='3MS'):
        v = alfred_vintage(str(vd.date()))
        gv = (1200 * np.log(v).diff().dropna()).loc['1972-01-01':]
        last = gv.index[-1]
        nxt = last + pd.offsets.MonthBegin(1)
        if nxt not in gl.index:
            continue
        gp = gl.loc['1972-01-01':last]
        rows.append((vd, last, gv.iloc[-1], gl.loc[last], ar_next(gv.values), ar_next(gp.values), gl.loc[nxt]))
    R = pd.DataFrame(rows, columns=['vintage', 'last', 'g_rt', 'g_latest', 'f_rt', 'f_pseudo', 'actual'])
    rev = R['g_latest'] - R['g_rt']
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(R['vintage'], R['actual'] - R['f_rt'], color=st.IDAred, marker='o', ms=3, label='Real-time forecast error')
    ax.plot(R['vintage'], R['actual'] - R['f_pseudo'], color=st.MainBlue, marker='s', ms=3,
            label='Pseudo-out-of-sample error (latest data)')
    ax.axhline(0, color=st.DarkText, lw=0.8)
    ax.set_ylabel('Error, growth (% annualised)')
    ax.set_xlabel('Vintage (forecast date)')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch1_realtime', save_it)
    rm = lambda e: float(np.sqrt(np.mean(e ** 2)))                     # noqa: E731
    return {'n': int(len(R)), 'first': str(R['vintage'].iloc[0].date()), 'last': str(R['vintage'].iloc[-1].date()),
            'rmse_rt': rm(R['actual'] - R['f_rt']), 'rmse_pseudo': rm(R['actual'] - R['f_pseudo']),
            'rmse_rt_pre2020': rm((R['actual'] - R['f_rt'])[R['vintage'] < '2020-01-01']),
            'rmse_pseudo_pre2020': rm((R['actual'] - R['f_pseudo'])[R['vintage'] < '2020-01-01']),
            'mad_fc_diff': float((R['f_rt'] - R['f_pseudo']).abs().mean()),
            'mad_rev': float(rev.abs().mean()), 'max_rev': float(rev.abs().max()),
            'max_rev_month': str(R.loc[rev.abs().idxmax(), 'last'].date())[:7],
            'sd_growth': float(gl.loc['2005':].std())}


# =============================================================================
# 7. ZERO-SHOT FOUNDATION MODELS AND THE OPERATOR'S FORECAST ON THE DAY-AHEAD LOAD
# =============================================================================
FM_CTX = 24 * 56                       # context of the foundation models: the last 8 weeks before the issue time (fixed in advance)
FM_NAMES = ['Chronos-2', 'TimesFM 2.5', 'TiRex']
FM_CAL = 'Chronos-2, calendar inputs'
FM_OP = 'Operator forecast'
FM_RELEASE = {'TiRex': '2025-05-26', 'TimesFM 2.5': '2025-09-02', 'Chronos-2': '2025-10-30'}   # first release of the weights (Hugging Face)
FM_AFTER = '2025-11-01'                # first target day after the first release of all three models
FM_HAC = 7                             # Bartlett lags (days) of the variance of the mean daily loss difference
FM_FILE = 'energy/ro_load_fm_forecasts.npz'   # saved forecasts of the foundation models (data/ of the AITS repository)
FM_COL = {'Seasonal naive (168)': st.MainBlue, 'Chronos-2': st.IDAred, FM_CAL: st.Amber, 'TimesFM 2.5': st.Purple,
          'TiRex': st.Teal, FM_OP: st.Forest}


def fm_zero_shot(name, ctx, H, cov=None, batch=64):
    """Median zero-shot forecasts (n x H) of one foundation model on CPU; ctx: list of histories. cov (Chronos-2 only):
    list of dicts {'past': {name: array}, 'future': {name: array}} with inputs known for the forecast period."""
    import torch
    out = []
    if name == 'Chronos-2':
        from chronos import BaseChronosPipeline
        m = BaseChronosPipeline.from_pretrained('amazon/chronos-2', device_map='cpu', torch_dtype=torch.float32)
    elif name == 'TimesFM 2.5':
        import timesfm
        m = timesfm.TimesFM_2p5_200M_torch.from_pretrained('google/timesfm-2.5-200m-pytorch')
        m.compile(timesfm.ForecastConfig(max_context=2048, max_horizon=128, normalize_inputs=True,
                                         use_continuous_quantile_head=True, fix_quantile_crossing=True))
    else:
        from tirex import load_model
        m = load_model('NX-AI/TiRex', device='cpu')
    for i in range(0, len(ctx), batch):
        c = [np.asarray(x, np.float32) for x in ctx[i:i + batch]]
        with torch.no_grad():
            if name == 'Chronos-2':
                inp = [torch.tensor(x) for x in c] if cov is None else [
                    {'target': x, 'past_covariates': {k: np.asarray(v, np.float32) for k, v in z['past'].items()},
                     'future_covariates': {k: np.asarray(v, np.float32) for k, v in z['future'].items()}}
                    for x, z in zip(c, cov[i:i + batch])]
                q, _ = m.predict_quantiles(inp, prediction_length=H, quantile_levels=[0.5])
                out.append(np.stack([np.asarray(x)[0, :, 0] for x in q]))
            elif name == 'TimesFM 2.5':
                _, qf = m.forecast(horizon=H, inputs=c)
                out.append(np.asarray(qf)[:, :, 5])                # column 0 is the mean, columns 1-9 the deciles
            else:
                q = m.forecast(context=[torch.tensor(x) for x in c], prediction_length=H, output_type='numpy')[0]
                out.append(np.asarray(q)[:, :, 4])                 # the deciles 0.1, ..., 0.9
    return np.concatenate(out)


def fm_dayahead_forecasts():
    """Median day-ahead forecasts (GW; days x 24) of the zero-shot foundation models, issued at 12:00 of d-1 from the
    last FM_CTX hours. They are computed once (CPU, about five minutes) and saved in data/energy. A saved file (local,
    or from the raw GitHub URL of the AITS repository) is always used: a forecast day that is not in it gets NaN and
    is not scored. To forecast new days, delete the file and run again with the model libraries installed."""
    df = load_frame()
    y = df['y'].values
    org = day_ahead_origins(df)
    days = np.array(df.index[org + 1].strftime('%Y-%m-%d'), dtype='U10')
    path = os.path.join(DATA_DIR, FM_FILE)
    if not os.path.exists(path):
        try:
            raw = urllib.request.urlopen(DATA_RAW + FM_FILE, timeout=60).read()
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'wb').write(raw)
        except Exception:                                          # noqa: BLE001
            pass
    if os.path.exists(path):
        z = np.load(path, allow_pickle=False)
        saved = pd.Index(z['days'])
        return {k: pd.DataFrame(z[k], index=saved).reindex(days).values for k in z.files if k != 'days'}
    last = org - ISSUE_GAP                                         # hour 11 of d-1: the last complete hour at 12:00
    H = 24 + ISSUE_GAP
    ctx = [y[t - FM_CTX + 1:t + 1] for t in last]
    out = {name: fm_zero_shot(name, ctx, H)[:, ISSUE_GAP:] for name in FM_NAMES}
    hol, wkd = df['hol'].values.astype(float), (df['dow'].values >= 5).astype(float)
    cov = [{'past': {'holiday': hol[t - FM_CTX + 1:t + 1], 'weekend': wkd[t - FM_CTX + 1:t + 1]},
            'future': {'holiday': hol[t + 1:t + 1 + H], 'weekend': wkd[t + 1:t + 1 + H]}} for t in last]
    out[FM_CAL] = fm_zero_shot('Chronos-2', ctx, H, cov)[:, ISSUE_GAP:]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, days=days, **out)
    return out


def hac_se(d, lags):
    """Standard error of the mean of d with the Bartlett (Newey-West) long-run variance."""
    d = np.asarray(d, float) - np.mean(d)
    v = d @ d / len(d)
    for k in range(1, lags + 1):
        v += 2 * (1 - k / (lags + 1)) * (d[k:] @ d[:-k]) / len(d)
    return float(np.sqrt(v / len(d)))


FM_ORDER = ['Seasonal naive (168)', 'TimesFM 2.5', 'TiRex', 'Chronos-2', FM_CAL, FM_OP]


def fm_day_forecasts():
    """Target days, realised load A and the forecasts F (days x 24, GW) of the day-ahead comparison; ok marks the days
    with a complete published operator forecast, hol the public holidays."""
    df, org, res = baseline_backtest()
    y = df['y'].values
    days = df.index[org + 1]
    A = np.stack([y[t + 1:t + 25] for t in org])                   # realised load of each target day
    F = {'Seasonal naive (168)': res[res.model == 'Seasonal naive (168)'].sort_values(['origin', 'h'])['yhat'].values.reshape(len(org), 24)}
    F.update(fm_dayahead_forecasts())
    F[FM_OP] = ro_load_forecast_hourly().reindex(days).values
    ok = ~np.any([np.isnan(F[k]).any(axis=1) for k in F], axis=0)  # days with every forecast (operator: complete published day)
    hol = df['hol'].values[org + 1].astype(bool)
    return days, A, F, ok, hol


def fig_fm(save_it=True):
    days, A, F, ok, hol = fm_day_forecasts()
    order = FM_ORDER
    after = days >= pd.Timestamp(FM_AFTER)
    D = {k: 1000 * np.abs(A - F[k]).mean(axis=1) for k in order}  # daily MAE (MW)

    def wape(k, m):
        return float(100 * np.abs(A[m] - F[k][m]).sum() / np.abs(A[m]).sum())

    def diff(k, m):
        d = D[k][m] - D[FM_OP][m]
        se = hac_se(d, FM_HAC)
        return {'d': float(d.mean()), 'lo': float(d.mean() - 1.96 * se), 'hi': float(d.mean() + 1.96 * se),
                'share_better': float(np.mean(d < 0))}
    tab = {}
    for k in order:
        tab[k] = {'mae': float(D[k][ok].mean()), 'wape': wape(k, ok), 'mae_hol': float(D[k][ok & hol].mean()),
                  'mae_work': float(D[k][ok & ~hol].mean()), 'mae_after': float(D[k][ok & after].mean()),
                  'wape_hol': wape(k, ok & hol), 'wape_work': wape(k, ok & ~hol)}
        if k != FM_OP:
            tab[k]['diff'] = diff(k, ok)
            tab[k]['diff_after'] = diff(k, ok & after)
            tab[k]['diff_work'] = diff(k, ok & ~hol)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    w = 0.38
    x = np.arange(len(order))
    ax.bar(x - w / 2, [tab[k]['mae_work'] for k in order], w, color=st.MainBlue, label='Days that are not public holidays')
    ax.bar(x + w / 2, [tab[k]['mae_hol'] for k in order], w, color=st.IDAred, label='Public holidays')
    ax.set_xticks(x)
    ax.set_xticklabels(['Seasonal naive\n(lag 168)', 'TimesFM 2.5', 'TiRex', 'Chronos-2', 'Chronos-2,\ncalendar inputs', 'Operator\nforecast'])
    ax.set_ylabel('MAE (MW)')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch1_fm_dayahead', save_it)
    best = min(FM_NAMES + [FM_CAL], key=lambda k: tab[k]['mae'])
    return {'n_days': int(ok.sum()), 'n_hol': int((ok & hol).sum()), 'n_work': int((ok & ~hol).sum()), 'n_after': int((ok & after).sum()),
            'first': day_str(days[ok][0]), 'last': day_str(days[ok][-1]), 'after': FM_AFTER, 'ctx_days': FM_CTX // 24,
            'release': FM_RELEASE, 'best': best, 'table': tab,
            'rel_best_op': tab[best]['mae'] / tab[FM_OP]['mae'], 'rel_best_snaive': tab[best]['mae'] / tab['Seasonal naive (168)']['mae'],
            'hol_ratio': {k: tab[k]['mae_hol'] / tab[k]['mae_work'] for k in order}}


# =============================================================================
# CROSS-LEARNING IN BATCHED FOUNDATION-MODEL CALLS (day-ahead prices, France and Belgium, 2016)
# =============================================================================
XL_FILE = 'electricity/epf_lago/forecasts/ch1_crosslearning.npz'   # saved Chronos-2 forecasts of the three designs
XL_CTX = 720                           # hours of history per forecast (30 days)
XL_K = 8                               # forecast days per call
XL_STRIDE = 46                         # spacing of the days of a call in the spaced design (more than 30 days)
XL_ARMS = ['off', 'consecutive', 'spaced']


def xl_data():
    """Lago et al. (2021) EPF benchmark: day-ahead prices of France and Belgium, French generation (c) and load (e)
    forecasts, their difference g and a French holiday flag; hourly, 2011-01-09 to 2016-12-31."""
    def rd(mk):
        f = os.path.join(DATA_DIR, 'electricity', 'epf_lago', mk + '.csv')
        return pd.read_csv(f if os.path.exists(f) else DATA_RAW + f'electricity/epf_lago/{mk}.csv', parse_dates=[0], index_col=0)
    fr, be = rd('FR'), rd('BE')
    df = pd.DataFrame({'FR': fr.iloc[:, 0].values, 'BE': be.iloc[:, 0].values,
                       'c': fr.iloc[:, 1].values, 'e': fr.iloc[:, 2].values}, index=fr.index)
    df['g'] = df.c - df.e
    import holidays
    hol = holidays.France(years=range(2011, 2017))
    df['hol'] = np.array([d in hol for d in df.index.date], float)
    return df


def xl_calls(n):
    """Day indices of each call: consecutive blocks of XL_K days, and XL_K days XL_STRIDE days apart."""
    cons = [list(range(i, min(i + XL_K, n))) for i in range(0, n, XL_K)]
    spaced = [list(range(i, n, XL_STRIDE)) for i in range(XL_STRIDE)]
    return cons, spaced


def xl_forecasts():
    """Median Chronos-2 forecasts (arm, market, day, hour) for every day of 2016, 720 hours of history, covariates
    c, e, g and the holiday flag (past and future). Each call holds the days of one market only."""
    path = os.path.join(DATA_DIR, XL_FILE)
    if not os.path.exists(path):
        try:
            raw = urllib.request.urlopen(DATA_RAW + XL_FILE, timeout=60).read()
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'wb').write(raw)
        except Exception:                                          # noqa: BLE001
            pass
    if os.path.exists(path):
        z = np.load(path, allow_pickle=False)
        return z['F'], z['Y'], pd.DatetimeIndex(z['days'])
    import torch
    from chronos import BaseChronosPipeline
    df = xl_data()
    days = pd.DatetimeIndex(sorted(set(df.index.normalize())))
    test = np.where(days.year == 2016)[0]
    m = BaseChronosPipeline.from_pretrained('amazon/chronos-2', device_map='cpu', torch_dtype=torch.float32)
    cov = {k: df[k].values.astype(np.float32) for k in ('c', 'e', 'g', 'hol')}
    cons, spaced = xl_calls(len(test))
    F = np.zeros((3, 2, len(test), 24))
    for j, mk in enumerate(['FR', 'BE']):
        y = df[mk].values.astype(np.float32)

        def item(i):
            t = 24 * test[i]
            return {'target': y[t - XL_CTX:t], 'past_covariates': {k: v[t - XL_CTX:t] for k, v in cov.items()},
                    'future_covariates': {k: v[t:t + 24] for k, v in cov.items()}}
        for a, (calls, xl) in enumerate([(cons, False), (cons, True), (spaced, True)]):
            for c in calls:
                with torch.no_grad():
                    q, _ = m.predict_quantiles([item(i) for i in c], prediction_length=24, quantile_levels=[0.5],
                                               cross_learning=xl)
                for i, qi in zip(c, q):
                    F[a, j, i] = np.asarray(qi).reshape(-1, 24)[0]
            print(mk, XL_ARMS[a], flush=True)
    Y = np.stack([df[mk].values.reshape(-1, 24)[test] for mk in ['FR', 'BE']])
    np.savez_compressed(path, F=F, Y=Y, days=np.asarray(days[test].strftime('%Y-%m-%d'), dtype='U10'))
    return F, Y, days[test]


def fig_leak_xl(save_it=True):
    F, Y, days = xl_forecasts()
    n = len(days)
    ae = np.abs(F - Y[None]).mean(-1)                                 # arm x market x day: daily MAE
    d_day = ae.mean(1)                                                 # arm x day, mean of both markets
    mae = {a: float(d_day[k].mean()) for k, a in enumerate(XL_ARMS)}
    cons, spaced = xl_calls(n)
    pos = {}
    for a, calls in [('consecutive', cons), ('spaced', spaced)]:
        pos[a] = np.zeros(n, int)
        for c in calls:
            for k, i in enumerate(c):
                pos[a][i] = k + 1
    shift = {a: np.abs(F[k] - F[0]).mean(axis=(0, 2)) for k, a in [(1, 'consecutive'), (2, 'spaced')]}   # per day
    rel = {a: 100 * (d_day[k] / d_day[0] - 1) for k, a in [(1, 'consecutive'), (2, 'spaced')]}
    by_pos = {a: [float(shift[a][pos[a] == p].mean()) for p in range(1, XL_K + 1)] for a in shift}
    rel_pos = {a: [float(100 * (d_day[k][pos[a] == p].mean() / d_day[0][pos[a] == p].mean() - 1)) for p in range(1, XL_K + 1)]
               for k, a in [(1, 'consecutive'), (2, 'spaced')]}
    later = np.zeros(n, int)                                           # later days of the consecutive call
    for c in cons:
        for k, i in enumerate(c):
            later[i] = len(c) - 1 - k
    dd = d_day[1] - d_day[0]
    from scipy import stats as sst
    reg = sst.linregress(later, dd)
    chg = [float(100 * (d_day[1][later == L].mean() / d_day[0][later == L].mean() - 1)) for L in range(XL_K)]
    early, late = later >= XL_K // 2, later < XL_K // 2
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.bar(np.arange(XL_K), chg, 0.6, color=st.IDAred, label='Cross-learning, 8 consecutive days per call')
    ax.axhline(100 * (mae['spaced'] / mae['off'] - 1), color=st.MainBlue, ls='--', lw=1.6,
               label='Cross-learning, days 46 days apart (all days)')
    ax.axhline(0, color=st.DarkText, lw=0.8)
    ax.set_xticks(np.arange(XL_K))
    ax.set_xlabel('Later days of the call whose history contains the real prices of the forecast day')
    ax.set_ylabel('MAE change\nagainst off (%)')
    st.legend_outside_bottom(ax, ncol=2, y=-0.36)
    plt.tight_layout()
    save('aits_ch1_leak_xl', save_it)
    return {'n_days': n, 'first': day_str(days[0]), 'last': day_str(days[-1]), 'mae': mae,
            'gain_cons': 1 - mae['consecutive'] / mae['off'], 'gain_spaced': 1 - mae['spaced'] / mae['off'],
            'shift_pos': by_pos, 'rel_pos': rel_pos,
            'shift_mean': {a: float(shift[a].mean()) for a in shift},
            'shift_max': {a: float(np.abs(F[k] - F[0]).max()) for k, a in [(1, 'consecutive'), (2, 'spaced')]},
            'days_better_cons': float((d_day[1] < d_day[0]).mean()), 'chg_later': chg,
            'slope': float(reg.slope), 'slope_p': float(reg.pvalue),
            'chg_early': float(100 * (d_day[1][early].mean() / d_day[0][early].mean() - 1)),
            'chg_late': float(100 * (d_day[1][late].mean() / d_day[0][late].mean() - 1)),
            'ci': {a: xl_ci(d_day[k] - d_day[0]) for k, a in [(1, 'consecutive'), (2, 'spaced')]},
            'ci_early': xl_ci(dd[early]), 'ci_late': xl_ci(dd[late])}


def xl_ci(d):
    """Mean daily MAE difference (EUR/MWh), 95% interval and two-sided p-value, Bartlett HAC with FM_HAC lags."""
    from scipy import stats as sst
    se = hac_se(d, FM_HAC)
    m = float(np.mean(d))
    return {'d': m, 'lo': m - 1.96 * se, 'hi': m + 1.96 * se, 'p': float(2 * sst.norm.sf(abs(m / se)))}


# =============================================================================
# MAIN
# =============================================================================
STEPS = [('overview', fig_overview), ('week', fig_week), ('acf', fig_acf), ('multistep', fig_multistep), ('baselines', fig_baselines), ('daily', fig_daily), ('smape', fig_smape),
         ('metrics', fig_metrics), ('laws', fig_error_laws), ('elicit', fig_elicit), ('holdout', fig_holdout), ('bhk', fig_bhk),
         ('purge', fig_purge), ('leak_load', fig_leak_load), ('leak_fredmd', fig_leak_fredmd),
         ('realtime', fig_realtime), ('fm', fig_fm), ('leak_xl', fig_leak_xl)]

if __name__ == '__main__':
    st.apply()
    only = sys.argv[1:]
    path = os.path.join(HERE, 'ch1_numbers.json')
    N = json.load(open(path)) if os.path.exists(path) else {}
    for name, f in STEPS:
        if only and name not in only:
            continue
        print(name)
        N[name] = f()
        with open(path, 'w') as fh:
            json.dump(N, fh, indent=1, default=float)
    print('written ch1_numbers.json')
