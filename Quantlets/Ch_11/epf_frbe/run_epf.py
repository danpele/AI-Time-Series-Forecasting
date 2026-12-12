"""Day-ahead prices of France and Belgium (EPF benchmark of Lago et al. 2021): separate vs joint forecasting.

Design, fixed before any run (2 December 2026):
- Data: data/electricity/epf_lago/{FR,BE}.csv (Zenodo 4624805), hourly, 9 January 2011 to 31 December 2016.
  Covariates: c = French generation forecast, e = French load forecast, g = c - e (the same in both files).
- Origins: every day D; at the origin all prices up to D-1 23:00 and c, e of day D are known. Horizon 24 h.
- Selection year 2015 (all 365 days), test year 2016 (366 days). The only choices made on 2015:
  context length of each TSFM in {720, 2048, 8192} hours, price lags yes/no for LightGBM. Nothing else is tuned.
- Models:
  SNaive    Lago et al. naive: same hour a week earlier on Mon/Sat/Sun, same hour a day earlier otherwise.
  LEAR      Lago et al. (2021, Sec. 5.1): 24 Lasso models, price lags d-1,d-2,d-3,d-7, c and e at d, d-1, d-7,
            weekday dummies; median/MAD + asinh scaling; alpha by LARS-AIC; average over 56/84/1092/1456-day
            windows. Joint: adds the other price at d-1,d-2,d-3,d-7.
  LGBM-30d / LGBM-1y  one LightGBM per day, fixed hyper-parameters, refit every day on the last 30 / 365 days.
            Features: hour, weekday, holiday, c, e, g (day D), optional own price at d-1 and d-7 (same hour).
            Joint: rows of both markets, market id, other price at d-1 (same hour).
  Chronos-2 zero-shot, covariates c, e, g, holiday (past and future). Joint: the two prices as one
            multivariate target (group attention across the two series).
  TimesFM 2.5, TiRex  zero-shot, price only (separate only).
- Score: MAE in EUR/MWh; DM test of Lago et al. (multivariate: daily sum of absolute errors over 24 hours).

Usage: python3 -I run_epf.py <step>   steps: lear, lgbm, chronos2, timesfm, tirex, snaive, all; chronos3 (separate venv with chronos-forecasting 3.0.0)
"""
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ.setdefault(_v, '1')        # one BLAS thread per worker: 4 workers x all cores froze the Mac (3-4 Dec 2026)
import sys
import time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DATA = os.path.join(REPO, 'data', 'electricity', 'epf_lago')
OUT = os.path.join(DATA, 'forecasts')
os.makedirs(OUT, exist_ok=True)
MARKETS = ['FR', 'BE']
SEL = ('2015-01-01', '2015-12-31')
TEST = ('2016-01-01', '2016-12-31')
CTX = [720, 2048, 8192]


def load():
    fr = pd.read_csv(os.path.join(DATA, 'FR.csv'), parse_dates=[0], index_col=0)
    be = pd.read_csv(os.path.join(DATA, 'BE.csv'), parse_dates=[0], index_col=0)
    df = pd.DataFrame({'FR': fr.iloc[:, 0].values, 'BE': be.iloc[:, 0].values,
                       'c': fr.iloc[:, 1].values, 'e': fr.iloc[:, 2].values}, index=fr.index)
    df['g'] = df.c - df.e
    import holidays
    hol = holidays.France(years=range(2011, 2017))
    df['hol'] = np.array([d in hol for d in df.index.date], float)
    return df


DF = load()
DAYS = pd.DatetimeIndex(sorted(set(DF.index.normalize())))
P = {m: DF[m].values.reshape(-1, 24) for m in MARKETS}             # day x hour
C = DF.c.values.reshape(-1, 24)
E = DF.e.values.reshape(-1, 24)
G = DF.g.values.reshape(-1, 24)
HOL = DF.hol.values.reshape(-1, 24)[:, 0]
DOW = DAYS.dayofweek.values


def day_ix(a, b):
    return np.where((DAYS >= a) & (DAYS <= b))[0]


ORIG = np.concatenate([day_ix(*SEL), day_ix(*TEST)])               # 731 origins


def save(name, F, Q=None):
    np.savez_compressed(os.path.join(OUT, name + '.npz'), days=DAYS[ORIG].strftime('%Y-%m-%d').values,
                        F=F, **({'Q': Q} if Q is not None else {}))
    print('saved', name, F.shape, flush=True)


# ----------------------------------------------------------------------------- SNaive
def run_snaive():
    F = np.zeros((len(ORIG), 2, 24))
    for k, d in enumerate(ORIG):
        lag = 7 if DOW[d] in (0, 5, 6) else 1
        for j, m in enumerate(MARKETS):
            F[k, j] = P[m][d - lag]
    save('SNaive_sep', F)


# ----------------------------------------------------------------------------- LEAR
def _inv_fit(x):
    from scipy.stats import median_abs_deviation
    med = np.median(x, axis=0)
    mad = median_abs_deviation(x, axis=0, scale='normal')
    mad = np.where(mad < 1e-8, 1.0, mad)
    return med, mad


def _lear_X(d, own, other):
    """Feature row for target day d (lags are relative to d)."""
    parts = [P[own][d - 1], P[own][d - 2], P[own][d - 3], P[own][d - 7]]
    if other is not None:
        parts += [P[other][d - 1], P[other][d - 2], P[other][d - 3], P[other][d - 7]]
    parts += [C[d], C[d - 1], C[d - 7], E[d], E[d - 1], E[d - 7]]
    return np.concatenate(parts)


def _lear_one(args):
    """LEAR as in epftoolbox (Lago et al. 2021): training days are the last W days whose 7-day lags fall inside
    the window (W - 7 days); median/MAD + asinh scaling of every X column and of every hourly target; alpha by
    LARS-AIC on the centred, unit-norm columns (the default normalize=True of the scikit-learn version used by
    epftoolbox), then a Lasso with that alpha on the scaled inputs."""
    d, own, other = args
    import warnings
    warnings.filterwarnings('ignore')
    from sklearn.linear_model import LassoLarsIC, Lasso
    preds = []
    xt = _lear_X(d, own, other)
    dummies_t = np.eye(7)[DOW[d]]
    for W in (56, 84, 1092, 1456):
        days = np.arange(d - W + 7, d)
        X = np.stack([_lear_X(t, own, other) for t in days])
        Y = P[own][days]
        D = np.eye(7)[DOW[days]]
        mx, sx = _inv_fit(X)
        my, sy = _inv_fit(Y)                                        # one scaler per hour (column)
        Xs = np.hstack([np.arcsinh((X - mx) / sx), D])
        xs = np.concatenate([np.arcsinh((xt - mx) / sx), dummies_t])
        Ys = np.arcsinh((Y - my) / sy)
        Xc = Xs - Xs.mean(axis=0)
        nrm = np.linalg.norm(Xc, axis=0)
        Xn = Xc / np.where(nrm < 1e-12, 1.0, nrm)
        f = np.zeros(24)
        for h in range(24):
            a = LassoLarsIC(criterion='aic', max_iter=2500, noise_variance=np.var(Ys[:, h])).fit(Xn, Ys[:, h]).alpha_
            mod = Lasso(alpha=a, max_iter=2500).fit(Xs, Ys[:, h])
            f[h] = mod.predict(xs[None])[0]
        preds.append(np.sinh(f) * sy + my)
    return np.mean(preds, axis=0)


def run_lear():
    from multiprocessing import Pool
    for joint in (False, True):
        if os.path.exists(os.path.join(OUT, 'LEAR_' + ('joint' if joint else 'sep') + '.npz')):
            continue
        test = day_ix(*TEST) if joint else ORIG                     # separate: 2015 too, to compare with Lago et al.
        jobs = [(d, own, (MARKETS[1 - j] if joint else None)) for d in test for j, own in enumerate(MARKETS)]
        t0 = time.time()
        cache = os.path.join(OUT, 'lear_cache')                    # one file per (day, market): a stopped run resumes
        os.makedirs(cache, exist_ok=True)
        key = lambda job: os.path.join(cache, '%s_%d_%s.npy' % ('joint' if joint else 'sep', job[0], job[1]))
        todo = [jb for jb in jobs if not os.path.exists(key(jb))]
        print('LEAR', 'joint' if joint else 'sep', len(jobs) - len(todo), 'of', len(jobs), 'cached', flush=True)
        with Pool(int(os.environ.get('EPF_WORKERS', 4))) as pool:
            for n, (jb, r) in enumerate(zip(todo, pool.imap(_lear_one, todo, chunksize=1)), 1):
                np.save(key(jb), r)
                if n % 50 == 0:
                    print('  %d/%d  %.0f s' % (n, len(todo), time.time() - t0), flush=True)
        F = np.full((len(ORIG), 2, 24), np.nan)
        pos = {d: k for k, d in enumerate(ORIG)}
        for jb in jobs:
            F[pos[jb[0]], MARKETS.index(jb[1])] = np.load(key(jb))
        save('LEAR_' + ('joint' if joint else 'sep'), F)
        print('LEAR', joint, round(time.time() - t0), 's', flush=True)


# ----------------------------------------------------------------------------- LightGBM
def _lgb_rows(days, own, other, lags, joint):
    rows = []
    for d in days:
        X = np.column_stack([np.arange(24), np.full(24, DOW[d]), np.full(24, HOL[d]), C[d], E[d], G[d]])
        if lags:
            X = np.column_stack([X, P[own][d - 1], P[own][d - 7]])
        if joint:
            X = np.column_stack([X, np.full(24, MARKETS.index(own)), P[other][d - 1]])
        rows.append(X)
    return np.vstack(rows)


LGB_PARAMS = dict(n_estimators=400, learning_rate=0.03, num_leaves=15, min_child_samples=10, subsample=0.8,
                  subsample_freq=1, colsample_bytree=0.8, verbose=-1, n_jobs=4, random_state=0)


def _lgb_one(args):
    d, window, lags, joint = args
    import lightgbm as lgb
    days = np.arange(d - window, d)
    out = np.zeros((2, 24))
    if joint:
        X = np.vstack([_lgb_rows(days, m, MARKETS[1 - j], lags, True) for j, m in enumerate(MARKETS)])
        y = np.concatenate([P[m][days].reshape(-1) for m in MARKETS])
        mod = lgb.LGBMRegressor(objective='l1', **LGB_PARAMS).fit(X, y)
        for j, m in enumerate(MARKETS):
            out[j] = mod.predict(_lgb_rows([d], m, MARKETS[1 - j], lags, True))
    else:
        for j, m in enumerate(MARKETS):
            X = _lgb_rows(days, m, None, lags, False)
            mod = lgb.LGBMRegressor(objective='l1', **LGB_PARAMS).fit(X, P[m][days].reshape(-1))
            out[j] = mod.predict(_lgb_rows([d], m, None, lags, False))
    return out


def run_lgbm():
    from multiprocessing import Pool
    for window in (30, 365):
        for joint in (False, True):
            for lags in (False, True):
                t0 = time.time()
                name = f"LGBM-{'30d' if window == 30 else '1y'}{'-lags' if lags else ''}_{'joint' if joint else 'sep'}"
                if os.path.exists(os.path.join(OUT, name + '.npz')):
                    continue
                with Pool(4) as pool:
                    res = pool.map(_lgb_one, [(d, window, lags, joint) for d in ORIG], chunksize=8)
                save(name, np.stack(res))
                print(name, round(time.time() - t0), 's', flush=True)


# ----------------------------------------------------------------------------- foundation models
QL = [0.1, 0.5, 0.9]


def _hours_before(d):
    return d * 24                                                   # index of hour 0 of day d in DF


def run_chronos2():
    import torch
    from chronos import BaseChronosPipeline
    pipe = BaseChronosPipeline.from_pretrained('amazon/chronos-2', device_map='mps', torch_dtype=torch.float32)
    cov = {k: DF[k].values.astype(np.float32) for k in ('c', 'e', 'g', 'hol')}
    price = {m: DF[m].values.astype(np.float32) for m in MARKETS}
    for L in CTX:
        for joint in (False, True):
            t0 = time.time()
            inputs = []
            for d in ORIG:
                s, t = _hours_before(d) - L, _hours_before(d)
                past = {k: v[s:t] for k, v in cov.items()}
                fut = {k: v[t:t + 24] for k, v in cov.items()}
                if joint:
                    inputs.append({'target': np.stack([price[m][s:t] for m in MARKETS]),
                                   'past_covariates': past, 'future_covariates': fut})
                else:
                    for m in MARKETS:
                        inputs.append({'target': price[m][s:t], 'past_covariates': past, 'future_covariates': fut})
            qs = []
            bs = 32 if L <= 2048 else 8
            for i in range(0, len(inputs), bs):
                q, _ = pipe.predict_quantiles(inputs[i:i + bs], prediction_length=24, quantile_levels=QL)
                qs += [np.asarray(x.cpu() if hasattr(x, 'cpu') else x) for x in q]
            if joint:
                Q = np.stack(qs)                                    # (days, 2, 24, 3)
            else:
                Q = np.stack(qs)[:, 0].reshape(len(ORIG), 2, 24, len(QL))
            save(f'Chronos-2-{L}_' + ('joint' if joint else 'sep'), Q[..., 1], Q)
            print('Chronos-2', L, joint, round(time.time() - t0), 's', flush=True)


def run_timesfm():
    import timesfm
    m = timesfm.TimesFM_2p5_200M_torch.from_pretrained('google/timesfm-2.5-200m-pytorch')
    m.compile(timesfm.ForecastConfig(max_context=8192, max_horizon=128, normalize_inputs=True,
                                     use_continuous_quantile_head=True, fix_quantile_crossing=True))
    for L in CTX:
        t0 = time.time()
        ctx = [DF[mk].values[_hours_before(d) - L:_hours_before(d)].astype(np.float32) for d in ORIG for mk in MARKETS]
        pt, qf = m.forecast(horizon=24, inputs=ctx)
        qf = np.asarray(qf)                                         # mean, q10..q90
        Q = qf[:, :24, [1, 5, 9]].reshape(len(ORIG), 2, 24, 3)
        save(f'TimesFM-2.5-{L}_sep', Q[..., 1], Q)
        print('TimesFM', L, round(time.time() - t0), 's', flush=True)


def run_tirex():
    import torch
    from tirex import load_model
    mod = load_model('NX-AI/TiRex', device='cpu')
    for L in CTX:
        t0 = time.time()
        ctx = [torch.tensor(DF[mk].values[_hours_before(d) - L:_hours_before(d)], dtype=torch.float32)
               for d in ORIG for mk in MARKETS]
        qs = []
        for i in range(0, len(ctx), 64):
            q = mod.forecast(context=torch.stack(ctx[i:i + 64]), prediction_length=24, output_type='numpy')[0]
            qs.append(np.asarray(q))
        q = np.concatenate(qs)                                      # (n, 24, 9) deciles
        Q = q[:, :, [0, 4, 8]].reshape(len(ORIG), 2, 24, 3)
        save(f'TiRex-{L}_sep', Q[..., 1], Q)
        print('TiRex', L, round(time.time() - t0), 's', flush=True)


def run_chronos3(size='base'):
    """Chronos-3 zero-shot (chronos-forecasting 3.0.0), same inputs as Chronos-2. Library defaults changed:
    cross_learning=False (the default True lets the days of one call read each other's histories, a leak) and
    clip_nonnegative=False (prices can be negative). CPU, 4 threads, 8 forecast days per call."""
    import torch
    torch.set_num_threads(4)
    from chronos import BaseChronosPipeline
    pipe = BaseChronosPipeline.from_pretrained(f'amazon/chronos-3-{size}', device_map='cpu')
    cov = {k: DF[k].values.astype(np.float32) for k in ('c', 'e', 'g', 'hol')}
    price = {m: DF[m].values.astype(np.float32) for m in MARKETS}
    for L in CTX:
        for joint in (False, True):
            name = f'Chronos-3-{size}-{L}_' + ('joint' if joint else 'sep')
            if os.path.exists(os.path.join(OUT, name + '.npz')):
                print('exists', name, flush=True)
                continue
            t0 = time.time()
            inputs = []
            for d in ORIG:
                s, t = _hours_before(d) - L, _hours_before(d)
                past = {k: v[s:t] for k, v in cov.items()}
                fut = {k: v[t:t + 24] for k, v in cov.items()}
                if joint:
                    inputs.append({'target': np.stack([price[m][s:t] for m in MARKETS]),
                                   'past_covariates': past, 'future_covariates': fut})
                else:
                    for m in MARKETS:
                        inputs.append({'target': price[m][s:t], 'past_covariates': past, 'future_covariates': fut})
            qs = []
            for i in range(0, len(inputs), 8):
                q, _ = pipe.predict_quantiles(inputs[i:i + 8], prediction_length=24, quantile_levels=QL,
                                              cross_learning=False, clip_nonnegative=False)
                qs += [np.asarray(x.cpu() if hasattr(x, 'cpu') else x) for x in q]
            Q = np.stack(qs) if joint else np.stack(qs)[:, 0].reshape(len(ORIG), 2, 24, len(QL))
            save(name, Q[..., 1], Q)
            print(name, round(time.time() - t0), 's', flush=True)


if __name__ == '__main__':
    step = sys.argv[1] if len(sys.argv) > 1 else 'all'
    steps = {'snaive': run_snaive, 'lear': run_lear, 'lgbm': run_lgbm, 'chronos2': run_chronos2,
             'timesfm': run_timesfm, 'tirex': run_tirex, 'chronos3': run_chronos3}
    for k, f in steps.items():
        if step == k or (step == 'all' and k != 'chronos3'):
            f()
