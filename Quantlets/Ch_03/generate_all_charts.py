"""
generate_all_charts.py -- charts and numbers of Chapter 3 (AITS): machine learning for forecasting, global models,
features and gradient boosting
====================================================================================================================
Course data (aits_data.py), backtest harness (aits_backtest.py), chart style (aits_style.py). Every number on the
slides comes from here (Quantlets/Ch_03/ch3_numbers.json).
  * strategies -- LightGBM on the Romanian hourly load under the day-ahead protocol of Chapter 1 (issue at 12:00 of
                  d-1, targets the 24 hours of d): recursive, direct (one model per target hour) and pooled direct
                  (one model for the 24 target hours, the hour as a feature), against the linear MIMO of Chapter 1;
  * features   -- feature ablation of the pooled LightGBM: lags, calendar, public holidays, annual Fourier terms,
                  rolling means;
  * fourier    -- annual Fourier terms fitted to the daily mean load (K = 1, 2, 4);
  * extrap     -- regression trees cannot extrapolate: LightGBM on the level and on the log differences of the US
                  consumer price index (FRED-MD, CPIAUCSL);
  * boosting   -- gradient boosting step by step (fits after 1, 10 and 200 rounds) and the validation curve against the
                  number of trees for three learning rates; small worked examples (one boosting step, XGBoost leaf
                  weight and split gain);
  * mmh        -- replication of Montero-Manso and Hyndman (2021) on M4 Hourly: global linear autoregressions of
                  growing order fitted by least squares on all series (each series divided by its MASE scale), local
                  autoregressions per series, one-step and 48-step MASE; the global coefficients by lag;
  * m4global   -- global LightGBM on M4 Hourly (no scaling, MASE scaling, window-mean scaling) against the global
                  linear AR, the M4 benchmarks and the global network of Chapter 2 (OWA);
  * m5         -- the M5 data of one store and department (CA_1, FOODS_3; 823 products, daily), the official
                  evaluation period (28 days): seasonal naive, ETS, local and global LightGBM (squared and Tweedie
                  loss); RMSSE and WRMSSE (Makridakis, Spiliotis and Assimakopoulos 2022);
  * shap       -- Shapley additive explanations (TreeSHAP) of the pooled LightGBM on the load: mean |SHAP| by feature,
                  dependence on the load a week earlier, decomposition of one forecast.
Output: charts/aits_ch3_*.pdf/.png, Quantlets/Ch_03/ch3_numbers.json
Run:  python3 Quantlets/Ch_03/generate_all_charts.py [name ...]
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

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import aits_style as st                                            # noqa: E402
import aits_backtest as bt                                         # noqa: E402
from aits_data import ro_load_series, ro_holidays, fredmd, DATA_DIR, DATA_RAW   # noqa: E402

warnings.filterwarnings('ignore')
SEED = 2026
N_JOBS = max(1, (os.cpu_count() or 2) - 2)
CACHE = os.path.join(DATA_DIR, 'm4', '_cache')

# --- the day-ahead protocol of Chapter 1 -----------------------------------------------------------------------
LOAD_EVAL = '2025-01-01'               # first forecast day
ISSUE_GAP = 12                         # issue at 12:00 of d-1: last observed hour 11:00-12:00; targets: horizons 13-36
TRAIN_DAYS = 364                       # sliding estimation window (days)
REFIT_DAYS = 28                        # refit frequency (days)
SCALE_H = 24 * TRAIN_DAYS              # MASE / RMSSE scale window
DOW = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

# --- LightGBM (the same settings everywhere unless stated) ---------------------------------------------------------
LGB = dict(n_estimators=500, learning_rate=0.05, num_leaves=31, min_child_samples=20, subsample=0.8,
           subsample_freq=1, colsample_bytree=0.8, reg_lambda=0.0, random_state=SEED, verbose=-1, n_jobs=N_JOBS)
FOURIER_K = 2                          # annual Fourier pairs of the load models

# --- M4 Hourly (Chapter 2) -------------------------------------------------------------------------------------------
M4_H, M4_M = 48, 24
MMH_ORDERS = [1, 2, 3, 6, 12, 18, 23, 24, 25, 36, 48, 72, 96, 120, 144, 167, 168, 169, 192, 240, 336, 504, 672]
LOCAL_MAX = 336                        # local AR orders up to this value (700 observations in the shortest series)
M4_LGB_L = 168                         # lags of the global LightGBM on M4 Hourly

# --- M5 (store CA_1, department FOODS_3) -----------------------------------------------------------------------------
M5_DIR = os.path.join(DATA_DIR, 'm5')
M5_H = 28                              # forecast horizon of M5 (days)
M5_TRAIN_END = 1941                    # last training day d_1941; evaluation days d_1942 ... d_1969
M5_LAGS = [28, 35, 42, 49, 56]         # lags >= 28: one model for the 28 horizons without recursion
M5_ROLL = [7, 28, 56]                  # rolling means of the lag-28 sales

COL = {'Recursive': st.Orange, 'Direct': st.Forest, 'Pooled direct': st.IDAred, 'MIMO (linear, Chapter 1)': st.Purple,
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


def _cached(name, fn, *args):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name + '.json')
    if os.path.exists(p):
        with open(p) as fh:
            return json.load(fh)
    r = fn(*args)
    with open(p, 'w') as fh:
        json.dump(r, fh, default=float)
    return r


def lgbm(**kw):
    import lightgbm as lgb
    return lgb.LGBMRegressor(**{**LGB, **kw})


# =============================================================================
# DATA: THE ROMANIAN HOURLY LOAD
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
    df['doy'] = df.index.dayofyear
    return df


def day_ahead_origins(df, first=LOAD_EVAL):
    """Origins indexed by 23:00 of d-1 (as in Chapter 1); with gap = ISSUE_GAP the last observation is 11:00 of d-1."""
    pos = np.where((df['hour'].values == 23) & (df.index >= pd.Timestamp(first) - pd.Timedelta(hours=1)))[0]
    return pos[pos + 24 <= len(df) - 1]


class Cal:
    """Calendar of the load, by absolute hour index (known in advance for any target)."""

    def __init__(self, df):
        self.hour = df['hour'].values
        self.dow = df['dow'].values
        self.hol = df['hol'].values
        self.doy = df['doy'].values

    def fourier(self, idx, K=FOURIER_K):
        a = 2 * np.pi * self.doy[idx] / 365.25
        return np.column_stack([f(k * a) for k in range(1, K + 1) for f in (np.sin, np.cos)])


FEATS_ALL = ('lags', 'calendar', 'holiday', 'fourier', 'rolling')


def direct_feats(y, cal, e, tau, use=FEATS_ALL, hour_feat=True):
    """Features of the target tau for a forecast issued with last observation e (tau - e = 13 ... 36).
    Returns (matrix, names)."""
    tau = np.atleast_1d(tau)
    e = np.broadcast_to(np.atleast_1d(e), tau.shape)
    cols, names = [], []
    if 'lags' in use:
        for i in range(24):                                            # the last 24 observed hours
            cols.append(y[e - i]); names.append(f'y(e-{i})' if i else 'y(e)')
        cols.append(y[tau - 48]); names.append('y(T-48)')               # same hour two days before the target
        cols.append(y[tau - 168]); names.append('y(T-168)')             # same hour a week before the target
    if 'calendar' in use:
        if hour_feat:
            cols.append(cal.hour[tau]); names.append('hour')
        cols.append(cal.dow[tau]); names.append('weekday')
    if 'holiday' in use:
        cols.append(cal.hol[tau]); names.append('holiday')
        cols.append(cal.hol[np.maximum(tau - 168, 0)]); names.append('holiday(T-168)')
    if 'fourier' in use:
        F = cal.fourier(tau)
        for j in range(F.shape[1]):
            cols.append(F[:, j]); names.append(f"{'sin' if j % 2 == 0 else 'cos'}{j // 2 + 1}")
    if 'rolling' in use:
        cs = np.r_[0.0, np.cumsum(y)]
        cols.append((cs[e + 1] - cs[e + 1 - 24]) / 24); names.append('mean 24 h')
        cols.append((cs[e + 1] - cs[e + 1 - 168]) / 168); names.append('mean 168 h')
    return np.column_stack(cols).astype(float), names


def train_issues(end, size):
    """Last observations e of the day-ahead issues inside the window y[end-size:end] whose 24 targets are observed:
    e at 11:00 (index of the 11:00 hour), targets e+13 ... e+36 <= end-1 (the last full issue is two days back)."""
    return np.arange(end - 1 - 48, end - size + 200, -24)[::-1]


class LoadLGBM:
    """LightGBM day-ahead models of the load. kind: 'pooled' (one model, hour of the target as a feature),
    'direct' (one model per target hour), 'recursive' (one-step model iterated 36 steps)."""

    def __init__(self, kind, cal, use=FEATS_ALL, size=24 * TRAIN_DAYS, name=None, **kw):
        self.kind, self.cal, self.use, self.size, self.kw = kind, cal, use, size, kw
        self.name = name or kind
        self.pending = False

    def fit(self, y):
        self.pending = True                                   # trained in predict, where the absolute index is known
        return self

    def _train(self, y):
        end = len(y)
        E = train_issues(end, self.size)
        E = E[E - 168 - 48 >= 0]
        if self.kind == 'recursive':
            s = np.arange(max(end - self.size, 200), end - 1)
            X, self.names = rec_feats(y, self.cal, s, self.use)
            self.m = lgbm(**self.kw).fit(X, y[s + 1])
            return
        if self.kind == 'pooled':
            ee = np.repeat(E, 24)
            tt = ee + np.tile(np.arange(13, 37), len(E))
            X, self.names = direct_feats(y, self.cal, ee, tt, self.use)
            self.m = lgbm(**self.kw).fit(X, y[tt])
            self.X, self.tt = X, tt
            return
        self.ms = []
        for k in range(13, 37):
            X, self.names = direct_feats(y, self.cal, E, E + k, self.use, hour_feat=False)
            self.ms.append(lgbm(**self.kw).fit(X, y[E + k]))

    def predict(self, hist, H):
        y = np.asarray(hist, dtype=float)
        if self.pending:
            self._train(y)
            self.pending = False
        e = len(y) - 1
        if self.kind == 'recursive':
            z = np.r_[y, np.zeros(H)]
            for i in range(H):
                X, _ = rec_feats(z, self.cal, np.array([e + i]), self.use)
                z[e + i + 1] = self.m.predict(X)[0]
            return z[e + 1:]
        assert H == 36
        tt = e + np.arange(13, 37)
        if self.kind == 'pooled':
            X, _ = direct_feats(y if len(y) > tt[-1] else np.r_[y, np.zeros(37)], self.cal, np.repeat(e, 24), tt,
                                self.use)
            f = self.m.predict(X)
        else:
            yy = np.r_[y, np.zeros(37)]
            f = np.array([m.predict(direct_feats(yy, self.cal, np.array([e]), np.array([e + k]), self.use,
                                                 hour_feat=False)[0])[0] for k, m in zip(range(13, 37), self.ms)])
        return np.r_[np.full(12, np.nan), f]


def rec_feats(y, cal, s, use=FEATS_ALL):
    """One-step features for the target s+1 (observations up to s)."""
    t = s + 1
    cols, names = [], []
    if 'lags' in use:
        for i in range(24):
            cols.append(y[s - i]); names.append(f'y(t-{i + 1})')
        cols.append(y[t - 48]); names.append('y(t-48)')
        cols.append(y[t - 168]); names.append('y(t-168)')
    if 'calendar' in use:
        cols.append(cal.hour[t]); names.append('hour')
        cols.append(cal.dow[t]); names.append('weekday')
    if 'holiday' in use:
        cols.append(cal.hol[t]); names.append('holiday')
        cols.append(cal.hol[t - 168]); names.append('holiday(t-168)')
    if 'fourier' in use:
        F = cal.fourier(t)
        for j in range(F.shape[1]):
            cols.append(F[:, j]); names.append(f'f{j}')
    if 'rolling' in use:
        cs = np.r_[0.0, np.cumsum(y[:s.max() + 1])]
        cols.append((cs[s + 1] - cs[s + 1 - 24]) / 24); names.append('mean 24 h')
        cols.append((cs[s + 1] - cs[s + 1 - 168]) / 168); names.append('mean 168 h')
    return np.column_stack(cols).astype(float), names


def run_load(models, df=None):
    df = load_frame() if df is None else df
    y = df['y'].values
    org = day_ahead_origins(df)
    return bt.backtest(y, models, org, H=24, window='sliding', size=24 * TRAIN_DAYS, refit_every=REFIT_DAYS, m=24,
                       gap=ISSUE_GAP, scale_size=SCALE_H), org


def ch1_numbers():
    with open(os.path.join(HERE, '..', 'Ch_01', 'ch1_numbers.json')) as fh:
        return json.load(fh)


# =============================================================================
# 1. STRATEGIES WITH LIGHTGBM
# =============================================================================
def fig_strategies(save_it=True):
    df = load_frame()
    cal = Cal(df)

    def run():
        models = {'Recursive': LoadLGBM('recursive', cal), 'Direct': LoadLGBM('direct', cal),
                  'Pooled direct': LoadLGBM('pooled', cal), 'Seasonal naive (168)': bt.SeasonalNaive(168)}
        res, org = run_load(models, df)
        return res.to_dict(orient='list')
    res = pd.DataFrame(_cached('ch3_load_strategies', run))
    S = bt.summary(res, ['MAE', 'RMSE', 'MASE'])
    ph = bt.per_horizon(res, 'MAE') * 1000
    c1 = ch1_numbers()['multistep']
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for k in ['Recursive', 'Direct', 'Pooled direct', 'Seasonal naive (168)']:
        ax.plot(ph.columns - 1, ph.loc[k].values, color=COL[k], marker='o', ms=3,
                label=('LightGBM, ' + k.lower()) if k != 'Seasonal naive (168)' else k)
    ax.axhline(c1['mae']['MIMO'], color=COL['MIMO (linear, Chapter 1)'], ls='--', lw=1.3,
               label='Linear MIMO of Chapter 1 (mean over the hours)')
    ax.set_xlabel('Hour of the forecast day (forecast issued at 12:00 of the previous day)')
    ax.set_ylabel('MAE (MW)')
    ax.set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 23])
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch3_strategies', save_it)
    nb = int((ph.loc['Pooled direct'] < ph.loc['Direct']).sum())
    return {'mae': {k: 1000 * float(S.loc[k, 'MAE']) for k in S.index},
            'rmse': {k: 1000 * float(S.loc[k, 'RMSE']) for k in S.index},
            'mase': {k: float(S.loc[k, 'MASE']) for k in S.index},
            'h0': {k: float(ph.loc[k, 1]) for k in ph.index}, 'h23': {k: float(ph.loc[k, 24]) for k in ph.index},
            'h12': {k: float(ph.loc[k, 13]) for k in ph.index},
            'n_pooled_better': nb, 'mimo': c1['mae']['MIMO'], 'n_origins': int(res['origin'].nunique()),
            'first': day_str(df.index[int(res['origin'].min()) + 1]),
            'last': day_str(df.index[int(res['origin'].max()) + 1])}


# =============================================================================
# 2. FEATURES
# =============================================================================
ABLATION = [('Lags only', ('lags',)), ('+ calendar', ('lags', 'calendar')),
            ('+ holidays', ('lags', 'calendar', 'holiday')),
            ('+ Fourier terms', ('lags', 'calendar', 'holiday', 'fourier')),
            ('+ rolling means', FEATS_ALL)]


def fig_features(save_it=True):
    df = load_frame()
    cal = Cal(df)
    hol_days = set(df.loc[df['hol'] == 1, 'day'])

    def run():
        models = {k: LoadLGBM('pooled', cal, use=u, name=k) for k, u in ABLATION}
        res, _ = run_load(models, df)
        return res.to_dict(orient='list')
    res = pd.DataFrame(_cached('ch3_load_features', run))
    S = bt.summary(res, ['MAE', 'MASE'])
    tday = df['day'].values[res['target'].values]
    res['hol'] = pd.Series(tday).isin(hol_days).values
    hm = res[res['hol']].groupby('model').apply(bt.mae, include_groups=False) * 1000
    nh = res[~res['hol']].groupby('model').apply(bt.mae, include_groups=False) * 1000
    names = [k for k, _ in ABLATION]
    fig, ax = plt.subplots(figsize=(9, 3.4))
    x = np.arange(len(names))
    ax.bar(x - 0.2, [nh[k] for k in names], 0.4, color=st.MainBlue, label='Ordinary days')
    ax.bar(x + 0.2, [hm[k] for k in names], 0.4, color=st.IDAred, label='Public holidays')
    for xi, k in zip(x, names):
        ax.text(xi - 0.2, nh[k] + 8, f'{nh[k]:.0f}', ha='center', fontsize=9)
        ax.text(xi + 0.2, hm[k] + 8, f'{hm[k]:.0f}', ha='center', fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylabel('MAE (MW)')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch3_features', save_it)
    return {'mae': {k: 1000 * float(S.loc[k, 'MAE']) for k in names}, 'mase': {k: float(S.loc[k, 'MASE']) for k in names},
            'hol': {k: float(hm[k]) for k in names}, 'nonhol': {k: float(nh[k]) for k in names},
            'n_hol_days': int(len({d for d in tday[res['hol'].values]}))}


def fig_fourier(save_it=True):
    """Annual Fourier terms fitted by least squares to the daily mean load (training years 2023-2024)."""
    df = load_frame()
    d = df.groupby('day')['y'].mean()
    d = d[d.index < pd.Timestamp('2025-01-01')]
    t = d.index.dayofyear.values
    out = {}
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.plot(d.index, d.values, color=st.LightBlue, lw=0.9, label='Daily mean load')
    for K, c in [(1, st.Amber), (2, st.IDAred), (4, st.MainBlue)]:
        a = 2 * np.pi * t / 365.25
        X = np.column_stack([np.ones(len(t))] + [f(k * a) for k in range(1, K + 1) for f in (np.sin, np.cos)])
        b = np.linalg.lstsq(X, d.values, rcond=None)[0]
        fit = X @ b
        r2 = 1 - np.sum((d.values - fit) ** 2) / np.sum((d.values - d.values.mean()) ** 2)
        out[str(K)] = {'r2': float(r2), 'coef': b.tolist()}
        ax.plot(d.index, fit, color=c, lw=1.6, label=f'K = {K} pairs ($R^2$ = {r2:.2f})')
    ax.set_ylabel('Load (GW)')
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch3_fourier', save_it)
    out['n_days'] = int(len(d))
    return out


# =============================================================================
# 3. TARGET TRANSFORMS: TREES DO NOT EXTRAPOLATE
# =============================================================================
EX_TRAIN_END = '2016-12-01'
EX_H = 36
EX_P = 12


def fig_extrap(save_it=True):
    X, codes = fredmd()
    cpi = X['CPIAUCSL'].dropna()
    cpi = cpi[cpi.index >= pd.Timestamp('1990-01-01')]
    tr = cpi[cpi.index <= pd.Timestamp(EX_TRAIN_END)]
    te = cpi[(cpi.index > pd.Timestamp(EX_TRAIN_END))].iloc[:EX_H]

    def emb(z, p):
        return np.array([z[i - p:i][::-1] for i in range(p, len(z))]), z[p:]

    def rec(model, hist, h, p):
        z = list(hist)
        for _ in range(h):
            z.append(model.predict(np.array(z[-p:][::-1])[None, :])[0])
        return np.array(z[len(hist):])
    lv = tr.values
    Xl, yl = emb(lv, EX_P)
    m1 = lgbm(n_estimators=300, n_jobs=1).fit(Xl, yl)
    f_level = rec(m1, lv, EX_H, EX_P)
    dl = np.diff(np.log(lv))
    Xd, yd = emb(dl, EX_P)
    m2 = lgbm(n_estimators=300, n_jobs=1).fit(Xd, yd)
    f_diff = np.exp(np.log(lv[-1]) + np.cumsum(rec(m2, dl, EX_H, EX_P)))
    fig, ax = plt.subplots(figsize=(9, 3.4))
    w = cpi[(cpi.index >= pd.Timestamp('2010-01-01')) & (cpi.index <= te.index[-1])]
    ax.plot(w.index, w.values, color=st.MainBlue, lw=1.4, label='US consumer price index (CPIAUCSL)')
    ax.plot(te.index, f_level, color=st.IDAred, lw=1.6, label='LightGBM on the level')
    ax.plot(te.index, f_diff, color=st.Forest, lw=1.6, label='LightGBM on the log differences')
    ax.axhline(lv.max(), color=st.Amber, ls='--', lw=1.0, label='Largest training value')
    ax.axvline(pd.Timestamp(EX_TRAIN_END), color=st.Amber, ls=':', lw=1.0)
    ax.set_ylabel('Index (1982-1984 = 100)')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch3_extrap', save_it)
    mae_l = float(np.mean(np.abs(te.values - f_level)))
    mae_d = float(np.mean(np.abs(te.values - f_diff)))
    return {'train_end': day_str(tr.index[-1]), 'test_end': day_str(te.index[-1]), 'max_train': float(lv.max()),
            'f_level_max': float(f_level.max()), 'last_true': float(te.values[-1]), 'last_level': float(f_level[-1]),
            'last_diff': float(f_diff[-1]), 'mae_level': mae_l, 'mae_diff': mae_d, 'p': EX_P, 'H': EX_H,
            'n_train': int(len(lv))}


# =============================================================================
# 4. GRADIENT BOOSTING
# =============================================================================
def fig_boosting(save_it=True):
    """(a) One week of the load against the hour of the week, fitted after 1, 10 and 200 rounds (lr 0.1, 8 leaves),
    trained on the 2024 hours. (b) Validation MAE of the pooled model against the number of trees."""
    df = load_frame()
    tr = df[(df.index >= '2024-01-01') & (df.index < '2025-01-01')]
    how = (tr['dow'] * 24 + tr['hour']).values[:, None]
    m = lgbm(n_estimators=200, learning_rate=0.1, num_leaves=8, subsample=1.0, colsample_bytree=1.0, n_jobs=1).fit(how, tr['y'].values)
    prof = tr.assign(how=how[:, 0]).groupby('how')['y'].mean()             # mean load by hour of the week, 2024
    hw = prof.index.values[:, None]
    out = {}
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.plot(np.arange(168), prof.values, color=st.MainBlue, lw=1.4, label='Mean load by hour of the week, 2024')
    for r, c in [(1, st.Amber), (10, st.Forest), (200, st.IDAred)]:
        f = m.predict(hw, num_iteration=r)
        out[str(r)] = float(np.mean(np.abs(prof.values - f)) * 1000)
        ax.step(np.arange(168), f, where='mid', color=c, lw=1.4, label=f'After {r} round' + ('s' if r > 1 else ''))
    ax.set_xticks(np.arange(0, 169, 24))
    ax.set_xticklabels(DOW + [''], fontsize=9)
    ax.set_ylabel('Load (GW)')
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch3_boosting_steps', save_it)
    out['F0'] = float(tr['y'].mean())

    # (b) validation curve: train on the 364 days before 2025-01-01, validate on the next 91 days
    cal = Cal(df)
    y = df['y'].values
    end = int(np.searchsorted(df.index, pd.Timestamp('2025-01-01'))) - ISSUE_GAP
    E = train_issues(end, 24 * TRAIN_DAYS)
    E = E[E - 216 >= 0]
    ee = np.repeat(E, 24); tt = ee + np.tile(np.arange(13, 37), len(E))
    Xtr, _ = direct_feats(y, cal, ee, tt)
    Ev = np.arange(end - 1, end - 1 + 24 * 91, 24)
    ev = np.repeat(Ev, 24); tv = ev + np.tile(np.arange(13, 37), len(Ev))
    Xva, _ = direct_feats(y, cal, ev, tv)
    curves = {}
    fig, ax = plt.subplots(figsize=(9, 3.4))
    for lr, c in [(0.3, st.IDAred), (0.05, st.MainBlue), (0.01, st.Forest)]:
        mm = lgbm(n_estimators=2000, learning_rate=lr, n_jobs=1).fit(Xtr, y[tt], eval_set=[(Xva, y[tv]), (Xtr, y[tt])],
                                                                    eval_metric='l1')
        v = np.array(mm.evals_result_['valid_0']['l1']) * 1000
        t_ = np.array(mm.evals_result_['valid_1']['l1']) * 1000
        curves[str(lr)] = {'best_iter': int(np.argmin(v) + 1), 'best': float(v.min()), 'last': float(v[-1]),
                           'train_last': float(t_[-1])}
        ax.plot(np.arange(1, len(v) + 1), v, color=c, lw=1.5, label=f'Validation, learning rate {lr}')
        ax.plot(np.arange(1, len(t_) + 1), t_, color=c, lw=1.0, ls=':', label=f'Training, learning rate {lr}')
        ax.plot(np.argmin(v) + 1, v.min(), 'o', color=c, ms=5)
    ax.set_xscale('log')
    ax.set_xticks([1, 10, 100, 1000, 2000])
    ax.set_xticklabels(['1', '10', '100', '1000', '2000'])
    ax.set_ylim(0, 1000)
    ax.set_xlabel('Number of trees (log scale)')
    ax.set_ylabel('MAE (MW)')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch3_boosting_curve', save_it)
    out['curves'] = curves
    out['val_first'] = day_str(df.index[Ev[0] + 13])
    out['val_last'] = day_str(df.index[Ev[-1] + 36])
    return out


def worked_boosting():
    """One gradient-boosting step with squared loss on six points, a stump on one feature; XGBoost leaf weight and
    split gain on the same split."""
    x = np.array([1., 2, 3, 4, 5, 6])
    y = np.array([3., 4, 5, 9, 10, 11])
    F0 = y.mean()
    r = y - F0
    best = None
    for s in (1.5, 2.5, 3.5, 4.5, 5.5):
        L, R = r[x < s], r[x >= s]
        sse = np.sum((L - L.mean()) ** 2) + np.sum((R - R.mean()) ** 2)
        if best is None or sse < best[1]:
            best = (s, sse, L.mean(), R.mean())
    s, sse, gL, gR = best
    eta = 0.5
    F1 = F0 + eta * np.where(x < s, gL, gR)
    lam = 1.0
    g = F0 - y                                   # gradient of (1/2)(y - F)^2 at F0
    GL, GR = g[x < s].sum(), g[x >= s].sum()
    HL, HR = float((x < s).sum()), float((x >= s).sum())
    wL, wR = -GL / (HL + lam), -GR / (HR + lam)
    gain = 0.5 * (GL ** 2 / (HL + lam) + GR ** 2 / (HR + lam) - (GL + GR) ** 2 / (HL + HR + lam))
    return {'x': x.tolist(), 'y': y.tolist(), 'F0': F0, 'r': r.tolist(), 'split': s, 'sse': sse,
            'sse0': float(np.sum(r ** 2)), 'gL': gL, 'gR': gR, 'eta': eta, 'F1': F1.tolist(),
            'mse0': float(np.mean(r ** 2)), 'mse1': float(np.mean((y - F1) ** 2)),
            'lam': lam, 'GL': GL, 'GR': GR, 'HL': HL, 'HR': HR, 'wL': wL, 'wR': wR, 'gain': gain}


# =============================================================================
# 5. GLOBAL MODELS: MONTERO-MANSO AND HYNDMAN (2021) ON M4 HOURLY
# =============================================================================
def _m4_read(name):
    p = os.path.join(DATA_DIR, 'm4', name)
    return pd.read_csv(p if os.path.exists(p) else DATA_RAW + 'm4/' + name, index_col=0)


def m4_hourly():
    tr, te = _m4_read('Hourly-train.csv'), _m4_read('Hourly-test.csv')
    return tr.index.tolist(), [r.dropna().values.astype(float) for _, r in tr.iterrows()], te.values.astype(float)


def mase_scale(x, m=M4_M):
    x = np.asarray(x, dtype=float)
    return float(np.mean(np.abs(x[m:] - x[:-m])))


def smape_m4(y, f):
    return 200 * np.abs(y - f) / (np.abs(y) + np.abs(f))


def m4_scores(train, test, F, ref='Naive2'):
    sc = np.array([mase_scale(x) for x in train])[:, None]
    out = {k: {'sMAPE': float(np.mean(smape_m4(test, f))), 'MASE': float(np.mean(np.abs(test - f) / sc))}
           for k, f in F.items()}
    for k in out:
        out[k]['OWA'] = 0.5 * (out[k]['sMAPE'] / out[ref]['sMAPE'] + out[k]['MASE'] / out[ref]['MASE'])
    return out


def ch2_m4():
    """Benchmark forecasts of Chapter 2 (cached there) and the Chapter 2 numbers."""
    with open(os.path.join(CACHE, 'm4_hourly_forecasts.json')) as fh:
        R = json.load(fh)
    F = {k: np.array([r['f'][k] for r in R]) for k in R[0]['f']}
    for k in ('ETS', 'ARIMA', 'MLP'):
        F[k] = np.array([r[k] for r in R])
    with open(os.path.join(CACHE, 'm4_hourly_global_net.json')) as fh:
        F['Global network (Chapter 2)'] = np.array(json.load(fh)['414']['f'])
    return F


def embed_xtx(series, L, intercept=True):
    """X'X and X'y of the stacked lag-embedded matrices of all series (order L), accumulated series by series."""
    p = L + int(intercept)
    A, b, n = np.zeros((p, p)), np.zeros(p), 0
    for z in series:
        if len(z) <= L:
            continue
        from numpy.lib.stride_tricks import sliding_window_view
        W = sliding_window_view(z, L + 1)                 # rows: z[i], ..., z[i+L]; target the last column
        X = W[:, :L][:, ::-1]                             # lag 1 first
        if intercept:
            X = np.c_[np.ones(len(X)), X]
        A += X.T @ X
        b += X.T @ W[:, L]
        n += len(X)
    return A, b, n


def ar_forecast(coef, z, L, H, intercept=True):
    hist = list(z[-L:])
    out = []
    for _ in range(H):
        x = np.array(hist[-L:][::-1])
        f = (coef[0] + x @ coef[1:]) if intercept else x @ coef
        out.append(f)
        hist.append(f)
    return np.array(out)


def ar_onestep(coef, z, test, L, intercept=True):
    """One-step-ahead forecasts of the 48 test values with the true lags."""
    full = np.r_[z, test]
    n = len(z)
    out = []
    for i in range(len(test)):
        x = full[n + i - L:n + i][::-1]
        out.append((coef[0] + x @ coef[1:]) if intercept else x @ coef)
    return np.array(out)


def _local_ar(z, L):
    A, b, n = embed_xtx([z], L)
    coef = np.linalg.lstsq(A, b, rcond=None)[0]
    return coef


def fig_mmh(save_it=True):
    ids, train, test = m4_hourly()
    sc = np.array([mase_scale(z) for z in train])
    norm = [z / s for z, s in zip(train, sc)]
    tnorm = test / sc[:, None]

    def run():
        res = {}
        for L in MMH_ORDERS:
            A, b, n = embed_xtx(norm, L)
            coef = np.linalg.solve(A, b)
            f48 = np.array([ar_forecast(coef, z, L, M4_H) for z in norm])
            f1 = np.array([ar_onestep(coef, z, t, L) for z, t in zip(norm, tnorm)])
            r = {'mase48': float(np.mean(np.abs(tnorm - f48))), 'mase1': float(np.mean(np.abs(tnorm - f1))),
                 'n_rows': int(n), 'f48': (f48 * sc[:, None]).tolist() if L in (24, 168, 336, 672) else None}
            if L <= LOCAL_MAX:
                from joblib import Parallel, delayed
                C = Parallel(n_jobs=N_JOBS)(delayed(_local_ar)(z, L) for z in norm)
                g48 = np.array([ar_forecast(c, z, L, M4_H) for c, z in zip(C, norm)])
                g1 = np.array([ar_onestep(c, z, t, L) for c, z, t in zip(C, norm, tnorm)])
                ae48 = np.abs(tnorm - g48)
                r['local_mase48'] = float(np.mean(ae48))
                r['local_mase48_med'] = float(np.median(ae48.mean(axis=1)))
                r['local_mase1'] = float(np.mean(np.abs(tnorm - g1)))
                r['local_mase1_med'] = float(np.median(np.abs(tnorm - g1).mean(axis=1)))
            if L in (24, 168, 336):
                r['coef'] = coef.tolist()
            res[str(L)] = r
            print('   MMH order', L, {k: v for k, v in r.items() if k in ('mase48', 'mase1', 'local_mase48', 'local_mase1')})
        return res
    R = _cached('ch3_mmh', run)
    F = ch2_m4()
    S2 = m4_scores(train, test, {k: F[k] for k in ('Naive2', 'sNaive', 'Theta', 'ETS', 'ARIMA', 'Comb')})
    # one-step MASE of the local benchmarks is not available from the cache: the 48-step panel carries them
    Ls = [int(k) for k in R]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, key, title in [(axs[0], 'mase1', 'One step ahead'), (axs[1], 'mase48', '48 steps ahead (M4 horizon)')]:
        ax.plot(Ls, [R[str(L)][key] for L in Ls], color=st.IDAred, marker='o', ms=3, lw=1.6,
                label='Global linear AR (one model, 414 series)')
        lo = [L for L in Ls if 'local_' + key in R[str(L)]]
        ax.plot(lo, [R[str(L)]['local_' + key] for L in lo], color=st.Purple, marker='s', ms=3, lw=1.3,
                label='Local linear AR (one model per series)')
        if key == 'mase48':
            for k, c, ls in [('ETS', st.Forest, '--'), ('ARIMA', st.Teal, '-.'), ('Theta', st.MainBlue, ':')]:
                ax.axhline(S2[k]['MASE'], color=c, ls=ls, lw=1.2, label=f'{k} (Chapter 2)')
        ax.set_xscale('log')
        ax.set_xticks([1, 6, 24, 168, 672])
        ax.set_xticklabels(['1', '6', '24', '168', '672'])
        ax.set_xlabel('Order of the autoregression L (log scale)')
        ax.set_ylabel('MASE')
        ax.set_title(title, fontsize=11)
        ax.set_ylim(0, 3 if key == 'mase48' else 1.5)
    h, l = axs[1].get_legend_handles_labels()
    st.fig_legend_bottom(fig, h, l, ncol=3, y=-0.06)
    plt.tight_layout()
    save('aits_ch3_mmh_lags', save_it)

    fig, ax = plt.subplots(figsize=(9, 3.2))
    c = np.array(R['336']['coef'][1:])
    ax.bar(np.arange(1, len(c) + 1), c, color=st.MainBlue, width=1.0)
    for lag in (1, 24, 168, 336):
        ax.annotate(f'lag {lag}', (lag, c[lag - 1]), textcoords='offset points', xytext=(4, 6), fontsize=9,
                    color=st.IDAred)
    ax.axhline(0, color=st.DarkText, lw=0.6)
    ax.set_xlabel('Lag (hours)')
    ax.set_ylabel('Coefficient')
    plt.tight_layout()
    save('aits_ch3_mmh_coef', save_it)
    best1 = min(Ls, key=lambda L: R[str(L)]['mase1'])
    best48 = min(Ls, key=lambda L: R[str(L)]['mase48'])
    lo = [L for L in Ls if 'local_mase48' in R[str(L)]]
    bestl48 = min(lo, key=lambda L: R[str(L)]['local_mase48'])
    bestl1 = min(lo, key=lambda L: R[str(L)]['local_mase1'])
    return {'orders': Ls, 'mase1': {str(L): R[str(L)]['mase1'] for L in Ls},
            'mase48': {str(L): R[str(L)]['mase48'] for L in Ls},
            'local_mase48': {str(L): R[str(L)]['local_mase48'] for L in lo},
            'local_mase1': {str(L): R[str(L)]['local_mase1'] for L in lo},
            'local_mase48_med': {str(L): R[str(L)]['local_mase48_med'] for L in lo},
            'best1': best1, 'best48': best48, 'bestl48': bestl48, 'bestl1': bestl1,
            'n_rows': {str(L): R[str(L)]['n_rows'] for L in Ls},
            'coef336': {str(k): R['336']['coef'][k] for k in (1, 2, 23, 24, 25, 167, 168, 169, 336)},
            'coef168': {str(k): R['168']['coef'][k] for k in (1, 2, 24, 168)},
            'intercept336': R['336']['coef'][0],
            'bench_mase': {k: S2[k]['MASE'] for k in S2}, 'n_series': len(train),
            'n_params_local': {str(L): len(train) * (L + 1) for L in (24, 168, 336)}}


# --- global LightGBM on M4 Hourly ---------------------------------------------------------------------------------
def _m4_lgb(train, scaling, L=M4_LGB_L):
    from numpy.lib.stride_tricks import sliding_window_view
    if scaling == 'MASE scale':
        s = [mase_scale(z) for z in train]
    elif scaling == 'None':
        s = [1.0] * len(train)
    X, Y = [], []
    for i, z in enumerate(train):
        W = sliding_window_view(z, L + 1)
        if scaling == 'Window mean':
            m = W[:, :L].mean(axis=1, keepdims=True)
            W = W / m
        else:
            W = W / s[i]
        X.append(W[:, :L][:, ::-1]); Y.append(W[:, L])
    X, Y = np.vstack(X), np.concatenate(Y)
    mod = lgbm(n_estimators=1000, learning_rate=0.05, num_leaves=63, min_child_samples=50).fit(X, Y)
    sc = np.array([np.mean(z[-L:]) if scaling == 'Window mean' else s[i] for i, z in enumerate(train)])
    Hm = np.array([np.asarray(z[-L:]) / c for z, c in zip(train, sc)])         # series x L, scaled
    out = []
    for _ in range(M4_H):
        f = mod.predict(Hm[:, ::-1][:, :L])
        out.append(f)
        Hm = np.c_[Hm[:, 1:], f]
    return (np.array(out).T * sc[:, None]).tolist()


def fig_m4global(save_it=True):
    ids, train, test = m4_hourly()
    F = ch2_m4()
    G = {}
    for scl in ('None', 'MASE scale', 'Window mean'):
        G[scl] = np.array(_cached(f'ch3_m4_lgb_{scl.replace(" ", "_")}', _m4_lgb, train, scl))
    mmh = _cached('ch3_mmh', lambda: None)
    sc = np.array([mase_scale(z) for z in train])
    best = min((int(k) for k, v in mmh.items() if v.get('f48')), key=lambda L: mmh[str(L)]['mase48'])
    Fall = {'Naive2': F['Naive2'], 'Theta': F['Theta'], 'Comb': F['Comb'], 'ETS': F['ETS'], 'ARIMA': F['ARIMA'],
            'Global network (Chapter 2)': F['Global network (Chapter 2)'],
            f'Global linear AR({best})': np.array(mmh[str(best)]['f48']),
            'Global LightGBM, no scaling': G['None'], 'Global LightGBM, MASE scale': G['MASE scale'],
            'Global LightGBM, window mean': G['Window mean']}
    S = m4_scores(train, test, Fall)
    names = list(Fall)
    fig, ax = plt.subplots(figsize=(9, 5.2))
    yy = np.arange(len(names))[::-1]
    colors = [st.Amber] * 5 + [st.Purple, st.Forest] + [st.IDAred] * 3
    ax.barh(yy, [S[k]['OWA'] for k in names], color=colors)
    for yi, k in zip(yy, names):
        ax.text(S[k]['OWA'] + 0.01, yi, f"{S[k]['OWA']:.3f}", va='center', fontsize=9.5)
    ax.set_yticks(yy)
    ax.set_yticklabels(names)
    ax.axvline(1, color=st.Amber, ls='--', lw=0.8)
    ax.set_xlabel('OWA on M4 Hourly (Naive2 = 1; lower is better)')
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=st.Amber, label='Local statistical methods (Chapter 2)'),
                       Patch(color=st.Purple, label='Global network (Chapter 2)'),
                       Patch(color=st.Forest, label='Global linear AR'), Patch(color=st.IDAred, label='Global LightGBM')],
              loc='upper center', bbox_to_anchor=(0.4, -0.15), ncol=2, frameon=False)
    plt.tight_layout()
    save('aits_ch3_m4_global', save_it)
    # share of series where the global LightGBM (MASE scale) beats ARIMA
    ae = lambda f: np.mean(np.abs(test - f), axis=1) / sc                      # noqa: E731
    share = float(np.mean(ae(G['MASE scale']) < ae(F['ARIMA'])))
    return {'scores': S, 'best_order': best, 'share_beats_arima': share, 'L': M4_LGB_L,
            'n_rows': int(sum(len(z) - M4_LGB_L for z in train))}


# =============================================================================
# 6. M5: ONE STORE AND DEPARTMENT
# =============================================================================
def m5_data():
    def rd(n):
        p = os.path.join(M5_DIR, n)
        return pd.read_csv(p if os.path.exists(p) else DATA_RAW + 'm5/' + n)
    sales = rd('m5_ca1_foods3_sales.csv')
    cal = rd('m5_calendar.csv')
    prices = rd('m5_ca1_foods3_prices.csv')
    return sales, cal, prices


def m5_long(sales, cal, prices):
    dcols = [c for c in sales.columns if c.startswith('d_')]
    Y = sales[dcols].values.astype(float)                         # items x 1969 days
    if 'd' not in cal.columns:                                      # the calendar rows are the days d_1, d_2, ...
        cal = cal.assign(d=[f'd_{i + 1}' for i in range(len(cal))])
    cal = cal.set_index('d').loc[dcols].reset_index()
    P = prices.pivot(index='item_id', columns='wm_yr_wk', values='sell_price')
    P = P.reindex(sales['item_id'])
    price = P[cal['wm_yr_wk'].values].values                       # items x days (NaN before the first sale)
    return Y, cal, price


def m5_features(Y, cal, price, days):
    """Rows (item, day) for the day indices `days` (0-based); every feature uses sales up to day-28 or values known
    in advance (calendar, price, SNAP, events)."""
    n, T = Y.shape
    it = np.repeat(np.arange(n), len(days))
    dd = np.tile(days, n)
    cols, names = [], []
    for l in M5_LAGS:
        cols.append(Y[it, dd - l]); names.append(f'sales(t-{l})')
    cs = np.c_[np.zeros(n), np.cumsum(Y, axis=1)]
    for w in M5_ROLL:
        e = dd - 28 + 1                                           # window ending at t-28
        cols.append((cs[it, e] - cs[it, e - w]) / w); names.append(f'mean {w} days (t-28)')
    cols.append(price[it, dd]); names.append('price')
    pm = np.nanmax(price, axis=1)
    cols.append(price[it, dd] / pm[it]); names.append('price / max price')
    cols.append(cal['wday'].values[dd]); names.append('weekday')
    cols.append(cal['month'].values[dd]); names.append('month')
    cols.append(pd.to_datetime(cal['date']).dt.day.values[dd]); names.append('day of month')
    cols.append(cal['snap_CA'].values[dd]); names.append('SNAP (CA)')
    ev = cal['event_name_1'].notna().astype(int).values
    cols.append(ev[dd]); names.append('event')
    cols.append(it); names.append('item')
    return np.column_stack(cols).astype(float), names, it, dd


def rmsse_m5(Y, F, last_train):
    """RMSSE of each series: scale = in-sample one-step naive MSE from the first non-zero sale (M5 Guide)."""
    out = []
    for i in range(Y.shape[0]):
        z = Y[i, :last_train]
        nz = np.nonzero(z)[0]
        z = z[nz[0]:] if len(nz) else z
        s = np.mean(np.diff(z) ** 2)
        out.append(np.sqrt(np.mean((Y[i, last_train:] - F[i]) ** 2) / s))
    return np.array(out)


def fig_m5(save_it=True):
    sales, cal, prices = m5_data()
    Y, cal, price = m5_long(sales, cal, prices)
    n, T = Y.shape
    LT = M5_TRAIN_END                                         # number of training days
    test = Y[:, LT:LT + M5_H]
    # revenue weights of the last 28 training days (M5 Guide, level 12 within the store and department)
    rev = np.nansum(Y[:, LT - 28:LT] * np.nan_to_num(price[:, LT - 28:LT]), axis=1)
    w = rev / rev.sum()

    def run():
        F = {}
        F['Seasonal naive (7)'] = np.tile(Y[:, LT - 7:LT], 4)
        F['Moving average (28 days)'] = np.repeat(Y[:, LT - 28:LT].mean(axis=1, keepdims=True), M5_H, axis=1)
        from statsforecast import StatsForecast
        from statsforecast.models import AutoETS
        df = pd.DataFrame({'unique_id': np.repeat(np.arange(n), LT), 'ds': np.tile(np.arange(LT), n),
                           'y': Y[:, :LT].ravel()})
        df = df[df.groupby('unique_id')['y'].transform(lambda z: np.cumsum(z) > 0)]
        df['ds'] = df['ds'].astype(int)
        sf = StatsForecast(models=[AutoETS(season_length=7)], freq=1, n_jobs=N_JOBS)
        fe = sf.forecast(df=df, h=M5_H)
        F['ETS'] = np.clip(fe.pivot(index='unique_id', columns='ds', values='AutoETS').reindex(range(n)).values, 0, None)
        days = np.arange(400, LT)
        X, names, it, dd = m5_features(Y, cal, price, days)
        ok = ~np.isnan(X[:, names.index('price')])
        Xt, _, _, _ = m5_features(Y, cal, price, np.arange(LT, LT + M5_H))
        for nm, obj in [('Global LightGBM, squared loss', 'regression'), ('Global LightGBM, Tweedie loss', 'tweedie')]:
            m = lgbm(objective=obj, n_estimators=1200, learning_rate=0.03, num_leaves=127, min_child_samples=100,
                     **({'tweedie_variance_power': 1.1} if obj == 'tweedie' else {}))
            m.fit(X[ok], Y[it[ok], dd[ok]], categorical_feature=[names.index('item')])
            F[nm] = np.clip(m.predict(Xt).reshape(n, M5_H), 0, None)
            if obj == 'tweedie':
                imp = dict(zip(names, m.booster_.feature_importance('gain')))
        # local LightGBM: the same features, one model per item (without the item feature)
        from joblib import Parallel, delayed
        cut = names.index('item')

        def one(i):
            r = it == i
            okr = ok & r
            if okr.sum() < 50:
                return [float(Y[i, LT - 28:LT].mean())] * M5_H
            mm = lgbm(objective='tweedie', tweedie_variance_power=1.1, n_estimators=300, learning_rate=0.03,
                      num_leaves=15, min_child_samples=20, n_jobs=1)
            mm.fit(X[okr][:, :cut], Y[i, dd[okr]])
            return np.clip(mm.predict(Xt[i * M5_H:(i + 1) * M5_H, :cut]), 0, None).tolist()
        F['Local LightGBM, Tweedie loss'] = np.array(Parallel(n_jobs=N_JOBS, prefer='threads')(delayed(one)(i) for i in range(n)))
        return {'F': {k: v.tolist() for k, v in F.items()}, 'imp': {k: float(v) for k, v in imp.items()},
                'n_rows': int(ok.sum()), 'names': names}
    R = _cached('ch3_m5', run)
    F = {k: np.array(v) for k, v in R['F'].items()}
    order = ['Seasonal naive (7)', 'Moving average (28 days)', 'ETS', 'Local LightGBM, Tweedie loss',
             'Global LightGBM, squared loss', 'Global LightGBM, Tweedie loss']
    sc = {k: rmsse_m5(Y, F[k], LT) for k in order}
    wr = {k: float(np.sum(w * sc[k])) for k in order}
    mr = {k: float(np.mean(sc[k])) for k in order}
    tot = {k: float(np.sqrt(np.mean((test.sum(0) - F[k].sum(0)) ** 2) / np.mean(np.diff(Y[:, :LT].sum(0)) ** 2)))
           for k in order}
    # chart 1: the data
    zero = (Y[:, :LT] == 0).mean(axis=1)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    dates = pd.to_datetime(cal['date'])
    axs[0].plot(dates[:LT], Y[:, :LT].sum(0), color=st.MainBlue, lw=0.6)
    axs[0].set_ylabel('Units sold per day')
    axs[0].set_title('Total sales, store CA_1, FOODS_3', fontsize=11)
    axs[1].hist(100 * zero, bins=25, color=st.IDAred)
    axs[1].set_xlabel('Share of days without a sale (%)')
    axs[1].set_ylabel('Number of products')
    axs[1].set_title('Intermittence of the 823 products', fontsize=11)
    plt.tight_layout()
    save('aits_ch3_m5_data', save_it)
    # chart 2: the scores at the product level and for the department total
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    yy = np.arange(len(order))[::-1]
    cols = [st.Amber, st.Amber, st.Forest, st.Purple, st.MainBlue, st.IDAred]
    for ax, vals, lab in [(axs[0], wr, 'WRMSSE, 823 products (revenue weights)'),
                          (axs[1], tot, 'RMSSE of the department total')]:
        ax.barh(yy, [vals[k] for k in order], color=cols)
        for yi, k in zip(yy, order):
            ax.text(vals[k] + 0.01, yi, f'{vals[k]:.3f}', va='center', fontsize=9.5)
        ax.set_xlabel(lab)
        ax.set_xlim(0, 1.3 * max(vals.values()))
    axs[0].set_yticks(yy)
    axs[0].set_yticklabels(order)
    plt.tight_layout()
    save('aits_ch3_m5_scores', save_it)
    # chart 3: three products
    pick = [int(np.argmax(rev)), int(np.argsort(rev)[len(rev) // 2]), int(np.argsort(zero)[int(0.9 * n)])]
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.0))
    for ax, i in zip(axs, pick):
        ax.plot(np.arange(-56, 0), Y[i, LT - 56:LT], color=st.MainBlue, lw=1.0, label='Sales')
        ax.plot(np.arange(0, M5_H), test[i], color=st.MainBlue, lw=1.0)
        ax.plot(np.arange(0, M5_H), F['Global LightGBM, Tweedie loss'][i], color=st.IDAred, lw=1.5,
                label='Global LightGBM, Tweedie')
        ax.plot(np.arange(0, M5_H), F['ETS'][i], color=st.Forest, lw=1.3, ls='--', label='ETS')
        ax.axvline(-0.5, color=st.Amber, ls=':', lw=1)
        ax.set_title(sales['item_id'][i] + f' ({100 * zero[i]:.0f}% zero days)', fontsize=10)
        ax.set_xlabel('Day relative to the forecast origin')
    axs[0].set_ylabel('Units')
    h, l = axs[0].get_legend_handles_labels()
    st.fig_legend_bottom(fig, h, l, ncol=3, y=-0.06)
    plt.tight_layout()
    save('aits_ch3_m5_items', save_it)
    imp = pd.Series(R['imp']).sort_values(ascending=False)
    imp = imp / imp.sum()
    return {'n_items': int(n), 'n_days_train': int(LT), 'first_test': str(cal['date'][LT]),
            'last_test': str(cal['date'][LT + M5_H - 1]), 'first_day': str(cal['date'][0]),
            'zero_median': float(np.median(zero)), 'zero_share_all': float((Y[:, :LT] == 0).mean()),
            'n_mostly_zero': int((zero > 0.5).sum()), 'wrmsse': wr, 'mrmsse': mr, 'total_rmsse': tot,
            'top_w': float(np.sort(w)[::-1][:82].sum()), 'n_rows': R['n_rows'],
            'imp': {k: float(v) for k, v in imp.head(8).items()}, 'items': [sales['item_id'][i] for i in pick]}


# =============================================================================
# 7. SHAP VALUES OF THE POOLED MODEL
# =============================================================================
SHAP_DAY = '2026-05-01'                # Labour Day (a public holiday), a Friday


def fig_shap(save_it=True):
    df = load_frame()
    cal = Cal(df)
    y = df['y'].values
    t = int(np.where(df.index == pd.Timestamp(SHAP_DAY))[0][0]) - 1          # 23:00 of the day before
    e = t - ISSUE_GAP
    end = e + 1
    mod = LoadLGBM('pooled', cal)
    mod.fit(None)
    mod.predict(y[:end], 36)
    m, names = mod.m, mod.names
    Xs = mod.X[-24 * 91:]                                                  # the last 91 training days
    C = m.predict(Xs, pred_contrib=True)
    phi, base = C[:, :-1], C[:, -1]
    imp = pd.Series(np.abs(phi).mean(axis=0), index=names).sort_values(ascending=False)
    top = imp.head(12)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    yy = np.arange(len(top))[::-1]
    ax.barh(yy, top.values * 1000, color=st.MainBlue)
    ax.set_yticks(yy)
    ax.set_yticklabels(top.index)
    ax.set_xlabel('Mean |SHAP value| (MW), last 91 training days')
    plt.tight_layout()
    save('aits_ch3_shap_bar', save_it)
    j = names.index('y(T-168)')
    jh = names.index('hour')
    fig, ax = plt.subplots(figsize=(9, 3.4))
    sca = ax.scatter(Xs[:, j], phi[:, j] * 1000, c=Xs[:, jh], cmap='viridis', s=6)
    cb = plt.colorbar(sca, ax=ax)
    cb.set_label('Hour of the target')
    ax.axhline(0, color=st.DarkText, lw=0.6)
    ax.set_xlabel('Load at the same hour a week before the target, y(T-168) (GW)')
    ax.set_ylabel('SHAP value of y(T-168) (MW)')
    plt.tight_layout()
    save('aits_ch3_shap_dependence', save_it)
    # decomposition of one forecast: 1 May 2026, 12:00
    tt = e + 13 + 12
    X1, _ = direct_feats(y, cal, np.array([e]), np.array([tt]))
    c1 = m.predict(X1, pred_contrib=True)[0]
    phi1, b1 = c1[:-1], c1[-1]
    s1 = pd.Series(phi1, index=names)
    order = s1.abs().sort_values(ascending=False).index[:6]
    rest = s1.drop(order).sum()
    fig, ax = plt.subplots(figsize=(9, 4.4))
    vals = [b1] + [s1[k] for k in order] + [rest]
    labs = ['Base value'] + [f'{k} = {X1[0, names.index(k)]:.3g}' for k in order] + ['Other features']
    cum = b1
    for i, (v, lab) in enumerate(zip(vals, labs)):
        if i == 0:
            ax.barh(len(vals) - i, v * 1000, color=st.Amber)
            continue
        ax.barh(len(vals) - i, v * 1000, left=cum * 1000, color=st.Forest if v > 0 else st.IDAred)
        cum += v
    ax.axvline(cum * 1000, color=st.MainBlue, ls='--', lw=1.1, label=f'Forecast {cum * 1000:.0f} MW')
    ax.axvline(y[tt] * 1000, color=st.Purple, ls=':', lw=1.3, label=f'Actual load {y[tt] * 1000:.0f} MW')
    ax.set_yticks(np.arange(len(vals), 0, -1))
    ax.set_yticklabels(labs, fontsize=9)
    ax.set_xlim(min(cum, b1, y[tt]) * 1000 - 900, max(b1, cum, y[tt]) * 1000 + 600)
    ax.set_xlabel('MW')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch3_shap_waterfall', save_it)
    # the same hour on the ordinary Friday a week later
    return {'imp': {k: float(v * 1000) for k, v in imp.head(12).items()}, 'n_feat': len(names),
            'base': float(b1 * 1000), 'f': float(cum * 1000), 'y': float(y[tt] * 1000),
            'phi1': {k: float(s1[k] * 1000) for k in order}, 'rest': float(rest * 1000),
            'x1': {k: float(X1[0, names.index(k)]) for k in order}, 'day': SHAP_DAY,
            'sum_check': float(abs(b1 + phi1.sum() - m.predict(X1)[0]) * 1000), 'n_shap_rows': int(len(Xs)),
            'yT168': float(y[tt - 168] * 1000)}


# =============================================================================
# RUN
# =============================================================================
STEPS = [('strategies', fig_strategies), ('features', fig_features), ('fourier', fig_fourier), ('extrap', fig_extrap),
         ('boosting', fig_boosting), ('mmh', fig_mmh), ('m4global', fig_m4global), ('m5', fig_m5), ('shap', fig_shap)]

if __name__ == '__main__':
    st.apply()
    only = sys.argv[1:]
    path = os.path.join(HERE, 'ch3_numbers.json')
    N = json.load(open(path)) if os.path.exists(path) else {}
    for k, f in STEPS:
        if only and k not in only:
            continue
        print('==', k)
        N[k] = f()
    N['worked_boost'] = worked_boosting()
    with open(path, 'w') as fh:
        json.dump(N, fh, indent=1, default=float)
    print('saved', path)
