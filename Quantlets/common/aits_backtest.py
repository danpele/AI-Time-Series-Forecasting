"""
aits_backtest.py -- the AITS backtest harness (rolling-origin evaluation), used in every chapter
=================================================================================================
A forecast is evaluated as a claim against baselines, on origins fixed BEFORE any model is fitted:

    import aits_backtest as bt
    org = bt.origins(len(y), first=n0, step=24)                      # pre-registered forecast origins
    res = bt.backtest(y, {'snaive24': bt.SeasonalNaive(24), 'snaive168': bt.SeasonalNaive(168)},
                      org, H=24, window='sliding', size=24 * 56, refit_every=7, gap=0, m=24)
    bt.summary(res, ['MAE', 'RMSE', 'MASE'])                        # one row per model
    bt.per_horizon(res, 'MAE')                                       # models x horizons
    bt.relative(res, 'MAE', ref='snaive24')                          # relative MAE, geometric mean over origins

Conventions
  * y is a 1-D array; an origin t is the index of the LAST observation available when the forecast is made; the
    forecast targets y[t+1], ..., y[t+H].
  * window='expanding' trains on y[0 : t+1-gap]; window='sliding' on the last `size` of these observations.
  * gap (embargo) drops the last `gap` observations before the origin: the model is fitted on, and conditions on,
    data up to t-gap only (a publication lag, or an embargo between training and test data); it forecasts H+gap
    steps and is scored on the targets t+1..t+H.
  * refit_every = k: the model is re-estimated at every k-th origin and only updated with new data in between
    (fit() on the training window, predict() on the latest history); k = 1 refits at every origin.
  * the scale of MASE / RMSSE is computed on the training window of each origin (in-sample seasonal naive with
    period m, Hyndman and Koehler 2006; RMSSE as in the M5 competition), so no test information enters the scale.

A model is any object with fit(y_train) -> self and predict(history, H) -> array of length H. The baselines below
(Mean, Naive, SeasonalNaive, Drift) follow this interface; wrap a function f(history, H) with FunctionModel.

Metrics: MAE, RMSE, MAPE, sMAPE, MASE, RMSSE (scaled per origin; RMSSE pooled before the root), relative MAE with geometric-mean
aggregation (Davydenko and Fildes 2013).

AI for Time Series Forecasting - Daniel Traian PELE
"""

import numpy as np
import pandas as pd


# =============================================================================
# ORIGINS
# =============================================================================
def origins(n, first, step=1, H=1, last=None):
    """Forecast origins fixed in advance: first, first+step, ... while the H-step target exists (<= n-1)."""
    last = n - 1 - H if last is None else min(last, n - 1 - H)
    return np.arange(first, last + 1, step, dtype=int)


# =============================================================================
# BASELINES
# =============================================================================
class Mean:
    """Historical mean of the training window."""
    name = 'Mean'

    def fit(self, y):
        self.mu = float(np.mean(y))
        return self

    def predict(self, hist, H):
        return np.full(H, self.mu)


class Naive:
    """Last observed value (random walk)."""
    name = 'Naive'

    def fit(self, y):
        return self

    def predict(self, hist, H):
        return np.full(H, float(hist[-1]))


class SeasonalNaive:
    """The value one season (period m) earlier: y[t+h-m*ceil(h/m)]."""

    def __init__(self, m):
        self.m = int(m)
        self.name = f'Seasonal naive ({m})'

    def fit(self, y):
        return self

    def predict(self, hist, H):
        m = self.m
        last = np.asarray(hist[-m:], dtype=float)
        return np.array([last[(h - 1) % m] for h in range(1, H + 1)])


class Drift:
    """Naive plus the average change of the training window (Hyndman and Athanasopoulos, Section 5.2)."""
    name = 'Drift'

    def fit(self, y):
        y = np.asarray(y, dtype=float)
        self.slope = (y[-1] - y[0]) / max(len(y) - 1, 1)
        return self

    def predict(self, hist, H):
        return float(hist[-1]) + self.slope * np.arange(1, H + 1)


class FunctionModel:
    """Wrap f(history, H) (no estimation) or a pair fit_fn(y_train) -> params, pred_fn(params, history, H)."""

    def __init__(self, f=None, fit_fn=None, pred_fn=None, name='model'):
        self.f, self.fit_fn, self.pred_fn, self.name = f, fit_fn, pred_fn, name

    def fit(self, y):
        self.par = self.fit_fn(y) if self.fit_fn else None
        return self

    def predict(self, hist, H):
        return np.asarray(self.f(hist, H) if self.f else self.pred_fn(self.par, hist, H), dtype=float)


BASELINES = {'Mean': Mean, 'Naive': Naive, 'Drift': Drift}


# =============================================================================
# THE BACKTEST
# =============================================================================
def _scales(train, m):
    """In-sample one-season-ahead seasonal naive errors of the training window: MAE (MASE) and MSE (RMSSE)."""
    d = train[m:] - train[:-m]
    return float(np.mean(np.abs(d))), float(np.mean(d ** 2))


def backtest(y, models, orig, H, window='expanding', size=None, refit_every=1, gap=0, m=1, scale_size=None):
    """Rolling-origin evaluation. Returns a long DataFrame with one row per (model, origin, h):
    model, origin, h, target (index), y, yhat, scale_mae, scale_mse (training-window scales for MASE / RMSSE).
    scale_size: if given, the scales use the last scale_size observations before the origin (the same for every
    model and training window), so that MASE values of different backtests are comparable."""
    y = np.asarray(y, dtype=float)
    assert window in ('expanding', 'sliding')
    assert window == 'expanding' or size, 'a sliding window needs size'
    orig = np.asarray(orig, dtype=int)
    assert np.all(np.diff(orig) > 0) and orig[-1] + H <= len(y) - 1, 'every origin needs its H targets in the sample'
    rows = []
    for name, mod in models.items():
        for k, t in enumerate(orig):
            end = t + 1 - gap                                  # training data: y[start:end]
            start = 0 if window == 'expanding' else max(0, end - size)
            train = y[start:end]
            if k % refit_every == 0:
                mod.fit(train)
            # with a gap the last observation seen is t-gap: forecast H+gap steps and keep the targets t+1..t+H
            yhat = np.asarray(mod.predict(y[:end], H + gap), dtype=float)[gap:]
            strain = y[max(0, end - scale_size):end] if scale_size else train
            s1, s2 = _scales(strain, m) if len(strain) > m else (np.nan, np.nan)
            for h in range(1, H + 1):
                rows.append((name, int(t), h, int(t + h), y[t + h], yhat[h - 1], s1, s2))
    return pd.DataFrame(rows, columns=['model', 'origin', 'h', 'target', 'y', 'yhat', 'scale_mae', 'scale_mse'])


# =============================================================================
# METRICS (point forecasts; Hyndman and Koehler 2006 taxonomy)
# =============================================================================
def _e(df):
    return df['y'].values - df['yhat'].values


def mae(df):
    return float(np.mean(np.abs(_e(df))))


def rmse(df):
    return float(np.sqrt(np.mean(_e(df) ** 2)))


def mape(df):
    """Percentage error, 100 |e| / |y| (undefined at y = 0, explodes near 0)."""
    return float(100 * np.mean(np.abs(_e(df)) / np.abs(df['y'].values)))


def smape(df):
    """'Symmetric' MAPE of the M3/M4 competitions: 200 |e| / (|y| + |yhat|), bounded in [0, 200]."""
    y, f = df['y'].values, df['yhat'].values
    return float(np.mean(200 * np.abs(y - f) / (np.abs(y) + np.abs(f))))


def mase(df):
    """Mean absolute scaled error: mean over origins of MAE(origin) / in-sample seasonal naive MAE (training window)."""
    g = df.assign(a=np.abs(_e(df))).groupby('origin')
    return float(np.mean(g['a'].mean() / g['scale_mae'].first()))


def rmsse(df):
    """Root mean squared scaled error (M5 form): sqrt of the mean over all origins and horizons of e^2 / scale_mse,
    where scale_mse is the in-sample seasonal naive MSE of each origin's window. The root is taken once, after
    averaging, so RMSSE is a squared-error measure (it rewards the conditional mean)."""
    return float(np.sqrt(np.mean(_e(df) ** 2 / df['scale_mse'].values)))


METRICS = {'MAE': mae, 'RMSE': rmse, 'MAPE': mape, 'sMAPE': smape, 'MASE': mase, 'RMSSE': rmsse}


def summary(res, metrics=('MAE', 'RMSE', 'MASE')):
    """One row per model, one column per metric (models in the order of the backtest)."""
    order = list(dict.fromkeys(res['model']))
    out = pd.DataFrame({k: res.groupby('model').apply(METRICS[k], include_groups=False) for k in metrics})
    return out.loc[order]


def per_horizon(res, metric='MAE'):
    """Models x horizons table of one metric."""
    order = list(dict.fromkeys(res['model']))
    t = res.groupby(['model', 'h']).apply(METRICS[metric], include_groups=False).unstack('h')
    return t.loc[order]


def gmean(x):
    x = np.asarray(x, dtype=float)
    return float(np.exp(np.mean(np.log(x))))


def relative(res, metric='MAE', ref=None, by='origin'):
    """Relative error of each model against `ref`: the metric per `by` group (origins, or series), the ratio
    model / ref per group, aggregated by the geometric mean (Davydenko and Fildes 2013); also the arithmetic mean of
    the ratios (biased upwards) for comparison. Returns a DataFrame with columns gmean, amean."""
    f = METRICS[metric]
    t = res.groupby(['model', by]).apply(f, include_groups=False).unstack(by)
    r = t / t.loc[ref]
    return pd.DataFrame({'gmean': r.apply(gmean, axis=1), 'amean': r.mean(axis=1)})


# =============================================================================
# CHECKS
# =============================================================================
if __name__ == '__main__':
    rng = np.random.default_rng(1)
    n, m = 24 * 60, 24
    t = np.arange(n)
    y = 10 + 3 * np.sin(2 * np.pi * t / m) + rng.normal(0, 0.3, n)
    org = origins(n, first=24 * 30, step=24, H=24)
    assert org[0] == 720 and org[-1] + 24 <= n - 1 and np.all(np.diff(org) == 24)

    res = backtest(y, {'snaive': SeasonalNaive(24), 'naive': Naive(), 'mean': Mean(), 'drift': Drift()},
                   org, H=24, window='sliding', size=24 * 14, m=24)
    # 1) the seasonal naive forecast for h equals the value 24 hours earlier
    r = res[res.model == 'snaive']
    assert np.allclose(r['yhat'].values, y[r['target'].values - 24])
    # 2) metrics by hand
    e = r['y'].values - r['yhat'].values
    assert abs(mae(r) - np.mean(np.abs(e))) < 1e-12 and abs(rmse(r) - np.sqrt(np.mean(e ** 2))) < 1e-12
    # 3) MASE of the seasonal naive is about 1 on a stationary seasonal series; the others are far worse
    S = summary(res, ['MAE', 'RMSE', 'MAPE', 'sMAPE', 'MASE', 'RMSSE'])
    assert 0.8 < S.loc['snaive', 'MASE'] < 1.2 and S.loc['mean', 'MASE'] > 3
    # 4) sMAPE is bounded by 200, and asymmetric: over-forecast by 50 costs less than under-forecast by 50
    d = pd.DataFrame({'y': [100.0, 100.0], 'yhat': [150.0, 50.0]})
    assert smape(d.iloc[[0]]) < smape(d.iloc[[1]]) <= 200
    # 5) geometric-mean relative MAE is symmetric: rel(A, B) * rel(B, A) = 1; the arithmetic mean is not
    ra = relative(res, 'MAE', ref='snaive').loc['naive']
    rb = relative(res, 'MAE', ref='naive').loc['snaive']
    assert abs(ra['gmean'] * rb['gmean'] - 1) < 1e-10 and ra['amean'] * rb['amean'] > 1
    # 6) a sliding window never uses more than `size` observations; a gap removes the last observations
    class Probe:
        name = 'probe'

        def fit(self, y_):
            self.n = len(y_)
            self.last = y_[-1]
            return self

        def predict(self, hist, H):
            return np.full(H, float(self.n))
    p = backtest(y, {'p': Probe()}, org, H=1, window='sliding', size=100)
    assert (p['yhat'] == 100).all()
    g = backtest(y, {'p': Probe()}, org, H=1, window='expanding', gap=5)
    assert (g['yhat'].values == org + 1 - 5).all()
    # 7) refit frequency: the model is re-estimated only every k-th origin
    q = backtest(y, {'p': Probe()}, org, H=1, window='expanding', refit_every=7)
    assert (q['yhat'].values == np.repeat(org[::7] + 1, 7)[:len(org)]).all()
    print(S.round(3))
    print(per_horizon(res, 'MAE').iloc[:, :6].round(3))
    print('all checks passed')
