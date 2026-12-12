"""
generate_all_charts.py -- Chapter 11 (AITS): time series foundation models II, the 2026 generation
==================================================================================================
Charts and numbers of the lecture, from the cached forecasts of ch11_fm.py (2026 models), the caches of Chapter 10
(Chronos-Bolt, TimesFM 2.5, Moirai 2.0 and the statistical benchmarks on the same origins), the forecasts of the
day-ahead price benchmark of Lago et al. (2021) in data/electricity/epf_lago/forecasts, and the fev-bench files in
data/benchmarks (tsfm_models.py).
Components:
  * cov     Romanian load with and without covariates (temperature, day-ahead price, holiday): MASE, WQL, coverage,
            DM tests of each model with covariates against itself without, against the system operator's forecast and
            against the Chapter 10 models; covariate ablation; one example day.
  * epf     day-ahead prices of France and Belgium (Lago et al. 2021): the LEAR benchmark replicated on the two-year
            test period of the paper; 2016: LEAR, LightGBM, univariate and covariate foundation models, separate and
            joint (two prices as one multivariate target); DM tests on the daily sums of absolute errors.
  * ser     the seven series of Chapter 10: relative MASE and WQL of the 2026 models (geometric means), scaling inside
            three families (Chronos-3, Timestral, Toto 2.0) and Chronos-Bolt (Chapter 10), log-log slopes.
  * cost    processor time per forecast against relative WQL: the cost/accuracy front measured on one laptop.
  * ft      Chronos-2 fine-tuned (LoRA and all weights) against zero-shot, DM tests.
  * lic     licence audit table (model pages, 12 December 2026).
  * worked  numbers of the worked examples.
Output: charts/aits_ch11_*.pdf/.png, Quantlets/Ch_11/ch11_numbers.json
Run:  python3 Quantlets/Ch_11/generate_all_charts.py [component ...]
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
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_10'))
sys.path.insert(0, HERE)
import aits_style as st                                            # noqa: E402
from fm_core import dm_test, gmean                                 # noqa: E402
from ch10_fm import SERIES, load_series, origins, TAUS             # noqa: E402

warnings.filterwarnings('ignore')
CACHE = os.path.join(HERE, 'cache')
CACHE10 = os.path.join(HERE, '..', 'Ch_10', 'cache')
EPF = os.path.join(ROOT, 'data', 'electricity', 'epf_lago')
NUMBERS = os.path.join(HERE, 'ch11_numbers.json')
CTX = 2048

# display names, parameters (millions), colours
NAME = {'chronos2': 'Chronos-2', 'c3_tiny': 'Chronos-3 tiny', 'c3_mini': 'Chronos-3 mini',
        'c3_small': 'Chronos-3 small', 'c3_base': 'Chronos-3 base', 'timesfm3': 'TimesFM-3', 'tirex2': 'TiRex-2',
        't0gamma': 't0-gamma', 'ts_5m': 'Timestral 5M', 'ts_28m': 'Timestral 28M', 'ts_123m': 'Timestral 123M',
        'ts_209m': 'Timestral 209M', 'toto_4m': 'Toto 2.0 4M', 'toto_22m': 'Toto 2.0 22M',
        'toto_313m': 'Toto 2.0 313M', 'toto_1b': 'Toto 2.0 1B', 'tabpfn': 'TabPFN-TS', 'tabicl': 'TabICLv2',
        'bolt_tiny': 'Chronos-Bolt tiny', 'bolt_mini': 'Chronos-Bolt mini', 'bolt_small': 'Chronos-Bolt small',
        'bolt_base': 'Chronos-Bolt base', 'timesfm25': 'TimesFM 2.5', 'moirai2': 'Moirai 2.0',
        'snaive': 'Seasonal naive', 'ets': 'AutoETS', 'theta': 'AutoTheta', 'arima': 'AutoARIMA',
        'comb': 'Combination', 'tso': 'Operator forecast'}
PARAMS = {'chronos2': 119.5, 'c3_tiny': 24.7, 'c3_mini': 46.4, 'c3_small': 155.6, 'c3_base': 473.4,
          'timesfm3': 330.7, 'tirex2': 82.5, 't0gamma': 255.6, 'ts_5m': 5.2, 'ts_28m': 27.8, 'ts_123m': 122.6,
          'ts_209m': 209.3, 'toto_4m': 4.1, 'toto_22m': 21.9, 'toto_313m': 312.7, 'toto_1b': 1041.0,
          'bolt_tiny': 8.6, 'bolt_mini': 21.2, 'bolt_small': 47.7, 'bolt_base': 205.3, 'timesfm25': 231.3,
          'moirai2': 11.4}
FAMILIES = {'Chronos-3': ['c3_tiny', 'c3_mini', 'c3_small', 'c3_base'],
            'Timestral': ['ts_5m', 'ts_28m', 'ts_123m', 'ts_209m'],
            'Toto 2.0': ['toto_4m', 'toto_22m', 'toto_313m', 'toto_1b'],
            'Chronos-Bolt': ['bolt_tiny', 'bolt_mini', 'bolt_small', 'bolt_base']}
FAMCOL = {'Chronos-3': st.IDAred, 'Timestral': st.Orange, 'Toto 2.0': st.Purple, 'Chronos-Bolt': st.MainBlue}
COV = ['chronos2', 'c3_small', 'c3_base', 'timesfm3', 'tirex2', 't0gamma', 'ts_123m', 'tabpfn', 'tabicl']
COL = {'chronos2': st.MainBlue, 'c3_small': st.Crimson, 'c3_base': st.IDAred, 'timesfm3': st.Forest,
       'tirex2': st.Purple, 't0gamma': st.Teal, 'ts_123m': st.Orange, 'tabpfn': st.Amber, 'tabicl': st.Amber}
NEW = ['chronos2', 'timesfm3', 'tirex2', 't0gamma', 'c3_tiny', 'c3_mini', 'c3_small', 'c3_base',
       'ts_5m', 'ts_28m', 'ts_123m', 'ts_209m', 'toto_4m', 'toto_22m', 'toto_313m', 'toto_1b']
OLD = ['bolt_tiny', 'bolt_mini', 'bolt_small', 'bolt_base', 'timesfm25', 'moirai2']
STATS = ['snaive', 'ets', 'theta', 'arima', 'comb']


def save(name):
    st.check_no_grey(plt.gcf())
    st.save_fig(name)


def have(name, d=CACHE):
    return os.path.exists(os.path.join(d, name + '.npz'))


def cache(name, d=CACHE):
    z = np.load(os.path.join(d, name + '.npz'), allow_pickle=False)
    return {k: z[k] for k in z.files}


def date_str(ts):
    ts = pd.Timestamp(ts)
    return f'{ts.day} {ts:%B %Y}'


# =============================================================================
# SCORES (the definitions of Chapter 10)
# =============================================================================
def wql(Y, Q):
    taus = np.asarray(TAUS)
    u = Y[..., None] - Q
    pin = np.maximum(taus * u, (taus - 1) * u).sum(axis=tuple(range(Y.ndim)))
    return float(np.mean(2 * pin / np.abs(Y).sum()))


def mase_scales(y, pos, m):
    """Scale of MASE at each origin: in-sample MAE of the seasonal naive forecast (lag m) over the context."""
    return np.array([np.mean(np.abs(y[max(0, p - CTX):p][m:] - y[max(0, p - CTX):p][:-m])) for p in pos])


def score(Y, Q, scale):
    med = Q[..., 4] if Q.ndim == 3 else Q
    e = np.abs(Y - med).mean(axis=1) / scale
    out = {'mase': float(e.mean()), 'mase_o': e}
    if Q.ndim == 3:
        out['wql'] = wql(Y, Q)
        out['cov80'] = float(np.mean((Y >= Q[..., 0]) & (Y <= Q[..., 8])))
        out['width80'] = float(np.mean(Q[..., 8] - Q[..., 0]))
    return out


def pub(d):
    """JSON-ready copy of a result dict (arrays dropped)."""
    return {k: v for k, v in d.items() if not isinstance(v, np.ndarray)}


def ro_frame():
    y = load_series('ro_load')
    pos = origins('ro_load', y)
    sc = mase_scales(y.values, pos, 24)
    Y = np.stack([y.values[p:p + 24] for p in pos])
    return y, pos, sc, Y


def tso_forecast(y, pos):
    sys.path.insert(0, os.path.join(HERE, '..', 'common'))
    from aits_data import ro_load_forecast_hourly
    f = ro_load_forecast_hourly('MW')
    s = f.stack()
    s.index = [d + pd.Timedelta(hours=int(h)) for d, h in s.index]
    s = pd.Series(s.values, index=pd.DatetimeIndex(s.index))
    return np.stack([s.reindex(y.index[p:p + 24]).values for p in pos])


# =============================================================================
# 1. COVARIATES ON THE ROMANIAN LOAD
# =============================================================================
def comp_cov(N):
    y, pos, sc, Y = ro_frame()
    R = {}
    for k in COV:
        for v in ('U', 'C', 'T', 'P', 'H'):
            nm = f'cov_{k}_{v}'
            if k in ('tabpfn', 'tabicl'):
                continue                                  # scored below, on the origins they were run on
            if have(nm):
                z = cache(nm)
                R[f'{k}_{v}'] = score(Y, z['Q'], sc)
                R[f'{k}_{v}']['secs'] = float(z['secs_pred'])
    S = cache('stat_ro_load', CACHE10)
    for k in STATS[:-1]:
        R[k] = score(Y, S[k], sc)
    R['comb'] = score(Y, np.sort((S['ets'] + S['theta'] + S['arima']) / 3, axis=-1), sc)
    for k in OLD:
        if have(f'ser_{k}_ro_load', CACHE10):
            R[k] = score(Y, cache(f'ser_{k}_ro_load', CACHE10)['Q'], sc)
    T = tso_forecast(y, pos)
    ok = ~np.isnan(T).any(axis=1)
    R['tso'] = score(Y[ok], T[ok], sc[ok])
    # tests (HLN-corrected DM on the origin MASE; origins 5 days apart, no overlap: h = 1)
    DM = {}
    for k in COV:
        if f'{k}_C' in R and f'{k}_U' in R:
            DM[f'{k}_CvU'] = dm_test(R[f'{k}_C']['mase_o'] - R[f'{k}_U']['mase_o'], h=1)
    cands = [k for k in R if k.endswith('_C')]
    best = min(cands, key=lambda k: R[k]['mase'])
    bestU = min([k for k in R if k.endswith('_U')], key=lambda k: R[k]['mase'])
    for k in cands + [bestU]:
        e = np.full(len(pos), np.nan)
        e[ok] = R['tso']['mase_o']
        DM[f'{k}_vTSO'] = dm_test(R[k]['mase_o'] - e, h=1)
    old_best = min(OLD + STATS, key=lambda k: R[k]['mase'] if k in R else 9)
    for k in cands:
        DM[f'{k}_vOld'] = dm_test(R[k]['mase_o'] - R[old_best]['mase_o'], h=1)
    # tabular models: scored on the origins of their caches, with the time series models on the same origins
    TB = {}
    tabs = [f'tab_{k}_{v}' for k in ('tabpfn', 'tabicl') for v in 'UC' if have(f'tab_{k}_{v}')]
    if tabs:
        sub = np.searchsorted(pos, cache(tabs[0])['pos'])
        for nm in tabs:
            z = cache(nm)
            TB[nm[4:]] = score(Y[sub], z['Q'], sc[sub])
            TB[nm[4:]]['secs'] = float(z['secs_pred']) / len(sub)
        for k in ('chronos2_U', 'chronos2_C', 'c3_base_U', 'c3_base_C'):
            TB[k] = score(Y[sub], cache(f'cov_{k}')['Q'][sub], sc[sub])
        TB['moirai2'] = score(Y[sub], cache('ser_moirai2_ro_load', CACHE10)['Q'][sub], sc[sub])
        TB['snaive'] = score(Y[sub], S['snaive'][sub], sc[sub])
        okt = ok[sub]
        TB['tso'] = score(Y[sub][okt], T[sub][okt], sc[sub][okt])
        TDM = {}
        for k in ('tabpfn', 'tabicl'):
            if f'{k}_C' in TB and f'{k}_U' in TB:
                TDM[f'{k}_CvU'] = dm_test(TB[f'{k}_C']['mase_o'] - TB[f'{k}_U']['mase_o'], h=1)
            if f'{k}_C' in TB:
                TDM[f'{k}_Cvc3'] = dm_test(TB[f'{k}_C']['mase_o'] - TB['c3_base_C']['mase_o'], h=1)
        TB = {'R': {k: pub(v) for k, v in TB.items()}, 'dm': TDM, 'n': int(len(sub)),
              'step': int(sub[1] - sub[0]) if len(sub) > 1 else 1}
    N['cov'] = {'R': {k: pub(v) for k, v in R.items()}, 'dm': DM, 'tab': TB, 'best_C': best, 'best_U': bestU,
                'old_best': old_best, 'n_orig': int(len(pos)), 'n_tso': int(ok.sum()),
                'first': str(y.index[pos[0]].date()), 'last': str(y.index[pos[-1]].date())}
    # chart 1: MASE without and with covariates, by model
    ks = [k for k in COV if f'{k}_C' in R]
    ks = sorted(ks, key=lambda k: R[f'{k}_C']['mase'])
    fig, ax = plt.subplots(figsize=(10, 4.6))
    x = np.arange(len(ks))
    ax.bar(x - 0.2, [R[f'{k}_U']['mase'] for k in ks], 0.4, color=st.LightBlue, label='Without covariates')
    ax.bar(x + 0.2, [R[f'{k}_C']['mase'] for k in ks], 0.4, color=st.MainBlue,
           label='With temperature, price and holiday')
    ax.axhline(R['tso']['mase'], color=st.IDAred, ls='--', lw=1.3, label='Operator day-ahead forecast')
    ax.axhline(R[old_best]['mase'], color=st.Forest, ls=':', lw=1.5, label=f'Best model of Chapter 10 ({NAME[old_best]})')
    ax.set_xticks(x)
    ax.set_xticklabels([NAME[k] for k in ks], rotation=20, ha='right')
    ax.set_ylabel('MASE, 73 origins')
    st.legend_outside_bottom(ax, ncol=2, y=-0.3)
    plt.tight_layout()
    save('aits_ch11_cov_gain')
    # chart 2: ablation
    ab = [k for k in ('chronos2', 'c3_base') if all(f'{k}_{v}' in R for v in 'UHTPC')]
    if ab:
        fig, ax = plt.subplots(figsize=(9, 4.2))
        lab = {'U': 'none', 'H': 'holiday', 'T': 'temperature\n+ holiday', 'P': 'price\n+ holiday',
               'C': 'temperature, price\n+ holiday'}
        for j, k in enumerate(ab):
            ax.plot(range(5), [R[f'{k}_{v}']['mase'] for v in 'UHTPC'], '-o', color=COL[k], label=NAME[k])
        ax.set_xticks(range(5))
        ax.set_xticklabels([lab[v] for v in 'UHTPC'])
        ax.set_ylabel('MASE, 73 origins')
        ax.set_xlabel('Covariates known over the 24 hours')
        st.legend_outside_bottom(ax, ncol=2, y=-0.32)
        plt.tight_layout()
        save('aits_ch11_cov_ablation')
        N['cov']['ablation'] = {k: {v: R[f'{k}_{v}']['mase'] for v in 'UHTPC'} for k in ab}
    # chart 3: the origin with the largest gain of the best covariate model
    k = best.rsplit('_', 1)[0]
    gain = R[f'{k}_U']['mase_o'] - R[f'{k}_C']['mase_o']
    j = int(np.argmax(gain))
    p = pos[j]
    QU = cache(f'cov_{k}_U')['Q'][j] if not k.startswith('tab') else cache(f'tab_{k}_U')['Q'][j]
    QC = cache(f'cov_{k}_C')['Q'][j] if not k.startswith('tab') else cache(f'tab_{k}_C')['Q'][j]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    hist = y.iloc[p - 72:p]
    t = y.index[p:p + 24]
    for ax, Q, ttl in zip(axs, (QU, QC), ('Without covariates', 'With covariates')):
        ax.plot(hist.index, hist.values, color=st.MainBlue, lw=1.1, label='Load before the origin')
        ax.fill_between(t, Q[:, 0], Q[:, 8], color=COL[k], alpha=0.3, lw=0, label='10%-90% band')
        ax.plot(t, Q[:, 4], color=COL[k], lw=1.6, label='Median forecast')
        ax.plot(t, Y[j], color=st.Forest, lw=1.4, label='Actual load')
        if T[j] is not None and not np.isnan(T[j]).any():
            ax.plot(t, T[j], color=st.Amber, lw=1.2, ls='--', label='Operator forecast')
        ax.set_title(ttl)
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b\n%Y'))
        ax.xaxis.set_major_locator(matplotlib.dates.DayLocator())
    axs[0].set_ylabel('MW')
    st.fig_legend_bottom(fig, ncol=5, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    save('aits_ch11_cov_day')
    N['cov']['day'] = {'model': k, 'date': str(t[0].date()), 'mae_U': float(np.abs(QU[:, 4] - Y[j]).mean()),
                       'mae_C': float(np.abs(QC[:, 4] - Y[j]).mean()),
                       'mae_tso': float(np.abs(T[j] - Y[j]).mean()) if not np.isnan(T[j]).any() else None,
                       'mae_v': {v: float(np.abs(cache(f'cov_{k}_{v}')['Q'][j][:, 4] - Y[j]).mean())
                                 for v in 'THP' if have(f'cov_{k}_{v}')},
                       'hol': bool(pd.Timestamp(t[0].date()) in __import__('aits_data').ro_holidays([t[0].year]))}
    # chart 4: the covariates over the test year
    sys.path.insert(0, HERE)
    from ch11_fm import covariates
    _, X = covariates()
    d = pd.DataFrame({'load': y, 'temp': X['temp'], 'price': X['price']}).loc['2025-01-01':]
    dd = d.resample('D').mean()
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    axs[0].scatter(dd.temp, dd.load, s=8, color=st.MainBlue, alpha=0.6, label='Daily mean, 2025-2026')
    c = np.polyfit(dd.temp, dd.load, 2)
    tt = np.linspace(dd.temp.min(), dd.temp.max(), 100)
    axs[0].plot(tt, np.polyval(c, tt), color=st.IDAred, lw=1.6, label='Quadratic fit')
    axs[0].set_xlabel('Mean temperature of seven cities (degrees C)')
    axs[0].set_ylabel('Load (MW)')
    axs[1].scatter(dd.price, dd.load, s=8, color=st.Forest, alpha=0.6, label='Daily mean, 2025-2026')
    axs[1].set_xlabel('Day-ahead price (EUR/MWh)')
    st.fig_legend_bottom(fig, ncol=2, y=0.0)
    plt.tight_layout(rect=(0, 0.08, 1, 1))
    save('aits_ch11_cov_data')
    hr = d.dropna()
    N['cov']['data'] = {'corr_temp_day': float(np.corrcoef(dd.temp, dd.load)[0, 1]),
                        'corr_price_hour': float(np.corrcoef(hr.price, hr.load)[0, 1]),
                        'corr_price_day': float(np.corrcoef(dd.price, dd.load)[0, 1]),
                        'tmin': float(np.polyval(c, tt).argmin() and tt[np.polyval(c, tt).argmin()]),
                        'n_days': int(len(dd))}


# =============================================================================
# 2. DAY-AHEAD PRICES OF FRANCE AND BELGIUM (Lago et al. 2021)
# =============================================================================
EPF_RUNS = {   # label: file (the context length chosen on 2015 for the foundation models)
    'SNaive': 'SNaive_sep', 'LightGBM': 'LGBM-1y-lags_sep', 'LEAR': 'LEAR_sep', 'LEAR joint': 'LEAR_joint',
    'TimesFM 2.5': 'TimesFM-2.5-8192_sep', 'Chronos-2': 'Chronos-2-8192_sep', 'Chronos-2 joint': 'Chronos-2-8192_joint',
    'Chronos-3 base': 'Chronos-3-base-2048_sep', 'Chronos-3 base joint': 'Chronos-3-base-8192_joint'}
PUB_LEAR = {'FR': 3.980, 'BE': 6.140}      # Lago et al. (2021), Table 3, LEAR ensemble, MAE (EUR/MWh)
PUB_DNN = {'FR': 3.910, 'BE': 5.821}       # same table, DNN ensemble


def epf_prices():
    fr = pd.read_csv(os.path.join(EPF, 'FR.csv'), parse_dates=[0], index_col=0)
    be = pd.read_csv(os.path.join(EPF, 'BE.csv'), parse_dates=[0], index_col=0)
    P = np.stack([fr.iloc[:, 0].values.reshape(-1, 24), be.iloc[:, 0].values.reshape(-1, 24)], axis=1)
    days = pd.DatetimeIndex(sorted(set(fr.index.normalize())))
    return days, P


def comp_epf(N):
    days, P = epf_prices()
    F = {}
    for lab, f in EPF_RUNS.items():
        z = np.load(os.path.join(EPF, 'forecasts', f + '.npz'), allow_pickle=True)
        F[lab] = (pd.DatetimeIndex(z['days']), z['F'])
    dd = F['LEAR'][0]
    Y = P[days.get_indexer(dd)]
    out = {'files': EPF_RUNS}
    # replication on the test period of the paper (4 January 2015 - 31 December 2016)
    m = (dd >= '2015-01-04') & (dd <= '2016-12-31')
    rep = {mk: float(np.abs(F['LEAR'][1][m, j] - Y[m, j]).mean()) for j, mk in enumerate(('FR', 'BE'))}
    out['replication'] = {'ours': rep, 'pub_lear': PUB_LEAR, 'pub_dnn': PUB_DNN, 'n_days': int(m.sum()),
                          'diff_pct': {k: 100 * (rep[k] / PUB_LEAR[k] - 1) for k in rep}}
    # 2016: every model
    t = np.asarray(dd.year == 2016)
    R = {}
    for lab, (di, Fc) in F.items():
        e = np.abs(Fc[t] - Y[t])
        R[lab] = {'mae': float(e.mean()), 'mae_FR': float(e[:, 0].mean()), 'mae_BE': float(e[:, 1].mean()),
                  'd': e.sum(axis=(1, 2))}
    labs = sorted(R, key=lambda k: R[k]['mae'])
    DMm = {}
    for a in labs:
        for b in labs:
            if a != b:
                r = dm_test(R[a]['d'] - R[b]['d'], h=1)
                DMm[f'{a}|{b}'] = {'stat': r['hln'], 'p_one': float(r['p'] / 2 if r['hln'] > 0 else 1 - r['p'] / 2)}
    out['R'] = {k: pub(v) for k, v in R.items()}
    out['order'] = labs
    out['dm'] = DMm
    out['n_test'] = int(t.sum())
    out['gain_c2_lear'] = 100 * (1 - R['Chronos-2']['mae'] / R['LEAR']['mae'])
    out['gain_c3j_lear'] = 100 * (1 - R['Chronos-3 base joint']['mae'] / R['LEAR']['mae'])
    jo = {}
    for mdl in ('Chronos-2', 'Chronos-3 base', 'LEAR'):
        for j, mk in enumerate(('FR', 'BE')):
            es = np.abs(F[mdl][1][t, j] - Y[t, j]).sum(axis=1)
            ej = np.abs(F[mdl + ' joint'][1][t, j] - Y[t, j]).sum(axis=1)
            r = dm_test(ej - es, h=1)
            jo[f'{mdl}_{mk}'] = {'change': 100 * (ej.sum() / es.sum() - 1), 'p': r['p'], 'hln': r['hln']}
    out['joint'] = jo
    N['epf'] = out
    # chart 1: MAE in 2016 by model
    fig, ax = plt.subplots(figsize=(10, 4.4))
    lab_plot = labs[::-1]
    col = [st.IDAred if 'Chronos' in k else st.Forest if k.startswith('LEAR') else st.Purple if 'TimesFM' in k
           else st.Amber for k in lab_plot]
    ax.barh(range(len(lab_plot)), [R[k]['mae'] for k in lab_plot], color=col)
    for i, k in enumerate(lab_plot):
        ax.text(R[k]['mae'] + 0.04, i, f"{R[k]['mae']:.2f}", va='center', fontsize=10)
    ax.set_yticks(range(len(lab_plot)))
    ax.set_yticklabels(lab_plot)
    ax.set_xlabel('MAE in 2016, France and Belgium (EUR/MWh)')
    ax.set_xlim(0, max(R[k]['mae'] for k in labs) * 1.12)
    from matplotlib.patches import Patch
    hs = [Patch(color=st.IDAred, label='Chronos, with covariates'), Patch(color=st.Forest, label='LEAR (Lago et al. 2021)'),
          Patch(color=st.Purple, label='TimesFM 2.5, price only'), Patch(color=st.Amber, label='Naive and LightGBM')]
    ax.legend(handles=hs, loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=4, frameon=False)
    plt.tight_layout()
    save('aits_ch11_epf_mae')
    # chart 2: DM p-values (Lago et al. 2021, Figure 5 layout): row model better than column model
    n = len(labs)
    M = np.full((n, n), np.nan)
    for i, a in enumerate(labs):
        for j, b in enumerate(labs):
            if a != b:
                M[i, j] = DMm[f'{b}|{a}']['p_one']          # H1: the row model a is more accurate than b
    fig, ax = plt.subplots(figsize=(9.5, 6.4))
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list('gr', [st.Forest, '#F4D03F', st.IDAred])
    im = ax.imshow(np.clip(M, 0, 0.1), cmap=cmap, vmin=0, vmax=0.1)
    ax.set_xticks(range(n))
    ax.set_xticklabels(labs, rotation=45, ha='right')
    ax.set_yticks(range(n))
    ax.set_yticklabels(labs)
    from mpl_toolkits.axes_grid1 import make_axes_locatable
    cb = plt.colorbar(im, cax=make_axes_locatable(ax).append_axes('right', size='4%', pad=0.15))
    cb.set_label('One-sided p-value')
    ax.set_xlabel('Model in the column')
    ax.set_ylabel('Model in the row')
    plt.tight_layout()
    save('aits_ch11_epf_dm')


# =============================================================================
# 3. THE SEVEN SERIES: 2026 MODELS, SCALING AND COST
# =============================================================================
def ser_scores():
    rel, secs, nfc = {}, {}, {}
    R = {}
    for s in SERIES:
        y = load_series(s)
        pos = origins(s, y)
        H, m = SERIES[s][3], SERIES[s][4]
        Y = np.stack([y.values[p:p + H] for p in pos])
        sc = np.array([np.mean(np.abs(y.values[max(0, p - CTX):p][m:] - y.values[max(0, p - CTX):p][:-m])) for p in pos])
        S = cache(f'stat_{s}', CACHE10)
        R[s] = {k: score(Y, S[k], sc) for k in STATS[:-1]}
        R[s]['comb'] = score(Y, np.sort((S['ets'] + S['theta'] + S['arima']) / 3, axis=-1), sc)
        for k in OLD:
            if have(f'ser_{k}_{s}', CACHE10):
                R[s][k] = score(Y, cache(f'ser_{k}_{s}', CACHE10)['Q'], sc)
        for k in NEW:
            if have(f'ser_{k}_{s}'):
                z = cache(f'ser_{k}_{s}')
                R[s][k] = score(Y, z['Q'], sc)
                secs[k] = secs.get(k, 0) + float(z['secs_pred'])
                nfc[k] = nfc.get(k, 0) + len(pos)
    models = [k for k in STATS + OLD + NEW if all(k in R[s] for s in SERIES)]
    for k in models:
        rel[k] = {s: {'mase': R[s][k]['mase'] / R[s]['snaive']['mase'], 'wql': R[s][k]['wql'] / R[s]['snaive']['wql']}
                  for s in SERIES}
    agg = {k: {'mase': gmean([rel[k][s]['mase'] for s in SERIES]), 'wql': gmean([rel[k][s]['wql'] for s in SERIES])}
           for k in models}
    return R, rel, agg, secs, nfc, models


def comp_ser(N):
    R, rel, agg, secs, nfc, models = ser_scores()
    out = {'agg': agg, 'models': models, 'rel': rel,
           'R': {s: {k: pub(v) for k, v in R[s].items()} for s in SERIES}}
    out['ms_per_fc'] = {k: 1000 * secs[k] / nfc[k] for k in secs if k in models}
    # DM of every new model against the best Chapter 10 model on each series (count of significant wins/losses)
    # log-log slopes inside each family: log(relative WQL) = a + b log(params)
    slopes = {}
    for f, ks in FAMILIES.items():
        ks = [k for k in ks if k in agg]
        if len(ks) >= 3:
            x = np.log10([PARAMS[k] for k in ks])
            for met in ('wql', 'mase'):
                yv = np.log10([agg[k][met] for k in ks])
                b, a = np.polyfit(x, yv, 1)
                slopes[f'{f}_{met}'] = {'b': float(b), 'factor10': float(10 ** b), 'n': len(ks)}
    out['slopes'] = slopes
    N['ser'] = out
    # chart 1: the 2026 models against Chapter 10 (relative WQL and MASE, geometric means)
    show = [k for k in ['comb', 'bolt_base', 'timesfm25', 'moirai2', 'chronos2', 'timesfm3', 'tirex2', 't0gamma',
                        'c3_base', 'ts_209m', 'toto_313m'] if k in agg]
    if show:
        fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
        for ax, met in zip(axs, ('mase', 'wql')):
            v = [agg[k][met] for k in show]
            col = [st.Amber if k == 'comb' else st.MainBlue if k in OLD else st.IDAred for k in show]
            ax.barh(range(len(show)), v, color=col)
            for i, x in enumerate(v):
                ax.text(x + 0.01, i, f'{x:.3f}', va='center', fontsize=10)
            ax.axvline(1, color=st.DarkText, ls='--', lw=1)
            ax.set_yticks(range(len(show)))
            ax.set_yticklabels([NAME[k] for k in show])
            ax.invert_yaxis()
            ax.set_xlabel(f'Relative {met.upper()}, geometric mean over 7 series')
            ax.set_xlim(0, max(v) * 1.2)
        from matplotlib.patches import Patch
        hs = [Patch(color=st.Amber, label='Statistical combination (Chapter 2)'),
              Patch(color=st.MainBlue, label='Models of Chapter 10'), Patch(color=st.IDAred, label='2026 models')]
        st.fig_legend_bottom(fig, handles=hs, labels=[h.get_label() for h in hs], ncol=3, y=0.0)
        plt.tight_layout(rect=(0, 0.07, 1, 1))
        save('aits_ch11_ser')
    # chart 2: scaling inside the families on the seven series
    fig, ax = plt.subplots(figsize=(9, 4.4))
    for f, ks in FAMILIES.items():
        ks = [k for k in ks if k in agg]
        if len(ks) >= 2:
            ax.plot([PARAMS[k] for k in ks], [agg[k]['wql'] for k in ks], '-o', color=FAMCOL[f], label=f)
    ax.set_xscale('log')
    ax.set_xlabel('Parameters (millions, log scale)')
    ax.set_ylabel('Relative WQL, geometric mean over 7 series')
    st.legend_outside_bottom(ax, ncol=4, y=-0.2)
    plt.tight_layout()
    save('aits_ch11_scale')


def comp_cost(N):
    R, rel, agg, secs, nfc, models = ser_scores()
    ks = [k for k in NEW if k in secs and k in agg]
    if not ks:
        return
    ms = {k: 1000 * secs[k] / nfc[k] for k in ks}
    order = sorted(ks, key=lambda k: ms[k])
    front, best = [], np.inf
    for k in order:
        if agg[k]['wql'] < best:
            front.append(k)
            best = agg[k]['wql']
    N['cost'] = {'ms': ms, 'front': front, 'n_fc': nfc[ks[0]],
                 'fastest': order[0], 'slowest': order[-1], 'ratio': ms[order[-1]] / ms[order[0]]}
    fig, ax = plt.subplots(figsize=(9, 4.8))
    for f, fk in FAMILIES.items():
        kk = [k for k in fk if k in ms]
        if kk:
            ax.scatter([ms[k] for k in kk], [agg[k]['wql'] for k in kk], s=40, color=FAMCOL[f], label=f, zorder=3)
    other = [k for k in ks if not any(k in v for v in FAMILIES.values())]
    for k in other:
        ax.scatter([ms[k]], [agg[k]['wql']], s=46, marker='D', color={'tirex2': st.Amber}.get(k, COL.get(k, st.Teal)),
                   zorder=3, label=NAME[k])
    fx = [ms[k] for k in front]
    fy = [agg[k]['wql'] for k in front]
    ax.step(fx, fy, where='post', color=st.Forest, lw=1.3, label='Cost/accuracy front', zorder=2)
    for i, k in enumerate(front):
        nxt = front[i + 1] if i + 1 < len(front) else None     # a close next point: label to the left
        left = nxt is not None and ms[nxt] / ms[k] < 1.5 and abs(agg[nxt]['wql'] - agg[k]['wql']) < 0.01
        last2 = left and i == len(front) - 2
        ax.annotate(NAME[k], (ms[k], agg[k]['wql']), xytext=(-5, 6) if last2 else (5, 5),
                    ha='right' if last2 else 'left', textcoords='offset points', fontsize=9.5)
    ax.set_xscale('log')
    ax.set_xlabel('Processor time per forecast (milliseconds, log scale; 4 threads)')
    ax.set_ylabel('Relative WQL, 7 series')
    st.legend_outside_bottom(ax, ncol=4, y=-0.2)
    plt.tight_layout()
    save('aits_ch11_cpu_front')


# =============================================================================
# 4. FINE-TUNING
# =============================================================================
def comp_ft(N):
    y, pos, sc, Y = ro_frame()
    R = {}
    for k in ('chronos2_U', 'chronos2_C'):
        if have(f'cov_{k}'):
            R[f'zs_{k[-1]}'] = score(Y, cache(f'cov_{k}')['Q'], sc)
    info = {}
    for m in ('lora_U', 'lora_C', 'full_U'):
        if have(f'ft_{m}'):
            z = cache(f'ft_{m}')
            R[m] = score(Y, z['Q'], sc)
            info[m] = {'secs_fit': float(z['secs_fit']), 'n_trainable': int(z['n_trainable']),
                       'n_train_obs': int(z['n_train_obs'])}
    if not info:
        return
    S = cache('stat_ro_load', CACHE10)
    R['snaive'] = score(Y, S['snaive'], sc)
    for k in ('moirai2', 'bolt_base'):
        R[k] = score(Y, cache(f'ser_{k}_ro_load', CACHE10)['Q'], sc)
    DM = {}
    for m in info:
        DM[m] = dm_test(R[m]['mase_o'] - R[f'zs_{m[-1]}']['mase_o'], h=1)
        DM[m + '_moirai'] = dm_test(R[m]['mase_o'] - R['moirai2']['mase_o'], h=1)
    N['ft'] = {'R': {k: pub(v) for k, v in R.items()}, 'info': info, 'dm': DM}
    ks = [k for k in ('snaive', 'bolt_base', 'moirai2', 'zs_U', 'lora_U', 'full_U', 'zs_C', 'lora_C') if k in R]
    lab = {'snaive': 'Seasonal naive', 'bolt_base': 'Chronos-Bolt base (Ch. 10)', 'moirai2': 'Moirai 2.0 (Ch. 10)',
           'zs_U': 'Chronos-2 zero-shot', 'lora_U': 'Chronos-2 LoRA', 'full_U': 'Chronos-2 all weights',
           'zs_C': 'Chronos-2 zero-shot, covariates', 'lora_C': 'Chronos-2 LoRA, covariates'}
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, met in zip(axs, ('mase', 'wql')):
        v = [R[k][met] for k in ks]
        col = [st.Amber if k == 'snaive' else st.MainBlue if k in ('bolt_base', 'moirai2') else
               st.LightBlue if k.startswith('zs') else st.IDAred for k in ks]
        ax.barh(range(len(ks)), v, color=col)
        for i, x in enumerate(v):
            ax.text(x * 1.01, i, f'{x:.3f}' if met == 'mase' else f'{x:.4f}', va='center', fontsize=10)
        ax.set_yticks(range(len(ks)))
        ax.set_yticklabels([lab[k] for k in ks])
        ax.invert_yaxis()
        ax.set_xlabel(met.upper() + ', Romanian load, 73 origins')
        ax.set_xlim(0, max(v) * 1.25)
    plt.tight_layout()
    save('aits_ch11_ft')


# =============================================================================
# 5. LICENCES (read on the model pages and in the LICENSE files, 12 December 2026)
# =============================================================================
LIC = [   # model, organisation, first upload of the weights, parameters (M), licence, commercial use, covariates, context
    ('Chronos-3', 'Amazon', '2026-11-27', '25-1507', 'Apache 2.0', 'yes', 'past and known future', '32,768'),
    ('Chronos-2', 'Amazon', '2025-10-30', '120', 'Apache 2.0', 'yes', 'past and known future', '8,192'),
    ('TimesFM-3', 'Google', '2026-08-24', '331', 'TimesFM Non-Commercial v1.0', 'no', 'past and past-future', 'not stated'),
    ('TiRex-2', 'NXAI', '2026-06-16', '83', 'Apache 2.0', 'yes', 'past and known future', 'not stated'),
    ('TiRex', 'NXAI', '2025-05-26', '35', 'NXAI Community (revenue cap)', 'below EUR 100M revenue', 'none', 'not stated'),
    ('t0-gamma', 'The Forecasting Company', '2026-10-12', '256', 'Apache 2.0', 'yes', 'past and known future', 'not stated'),
    ('Toto 2.0', 'Datadog', '2026-04-14', '4-2454', 'Apache 2.0', 'yes', 'none (multivariate target)', '4,096 in training'),
    ('Timestral', 'Mistral AI', '2026-10-14', '5-209', 'Modified MIT (revenue cap)', 'below USD 20M monthly revenue', 'past and known future', '32,768'),
    ('TimeH2O', 'H2O.ai', '2026-10-11', '6-109', 'H2O Non-Commercial v1.0', 'no', 'v1 only', '16,384 (tiny)'),
    ('Moirai 2.0', 'Salesforce', '2025-08-06', '11', 'CC BY-NC 4.0', 'no', 'none', 'not stated'),
    ('Timer-S1', 'Tsinghua / ByteDance', '2026-04-09', '8,304 (750 active)', 'Apache 2.0', 'yes', 'none', '11,520'),
    ('TabPFN-v2', 'Prior Labs', '2025-01-04', '11 (Hoo et al.)', 'Prior Labs 1.1 (Apache 2.0 + attribution)', 'yes, with attribution', 'any column', '4,096 rows (TabPFN-TS)'),
    ('TabPFN-3', 'Prior Labs', '2026-05-05', 'not stated', 'TabPFN-3 Non-Commercial v1.0', 'no', 'any column', 'not stated'),
]


def comp_lic(N):
    import yaml
    meta = yaml.safe_load(open(os.path.join(ROOT, 'data', 'benchmarks', 'fev_bench', '_models.yaml')))
    flag = {'TimesFM-3': 'timesfm-3', 'TiRex-2': 'tirex-2', 'TiRex': 'tirex', 'Timestral': 'timestral-209m',
            'TimeH2O': 'timeh2o-v1', 'Moirai 2.0': 'moirai-2_0', 'Chronos-3': 'chronos-3-base', 'Chronos-2': 'chronos-2',
            't0-gamma': 't0-gamma', 'Toto 2.0': 'toto-2_0-1b', 'TabPFN-v2': 'tabpfn-ts', 'TabPFN-3': 'tabpfn-ts-3'}
    N['lic'] = [dict(zip(('model', 'org', 'first', 'params', 'licence', 'commercial', 'covariates', 'context'), r),
                     fev_commercial=(meta.get(flag.get(r[0], ''), {}) or {}).get('commercial_use')) for r in LIC]


# =============================================================================
# 6. WORKED EXAMPLES
# =============================================================================
def comp_worked(N):
    W = {}
    # group attention by hand: one query (target at time t) and three keys (target, temperature, price)
    q = np.array([1.0, 0.5])
    K = np.array([[1.0, 0.0], [0.8, 0.6], [-0.2, 1.0]])
    Vv = np.array([2.0, -1.0, 0.5])
    a = K @ q / np.sqrt(2)
    w = np.exp(a) / np.exp(a).sum()
    W['ga'] = {'scores': a.round(3).tolist(), 'w': w.round(3).tolist(), 'out': float(w @ Vv)}
    # LoRA parameter count for a d x d projection
    for d, r in ((768, 8), (1024, 16)):
        W[f'lora_{d}'] = {'full': d * d, 'lora': 2 * d * r, 'share': 2 * r / d}
    # mixture of experts: Timer-S1 (8.3B total, 0.75B active)
    W['moe'] = {'total': 8.3, 'active': 0.75, 'share': 0.75 / 8.3}
    # power law from two family members (Toto 2.0 on fev-bench, tsfm_models_numbers.json)
    tm = json.load(open(os.path.join(HERE, 'tsfm_models_numbers.json')))
    W['fev'] = tm
    import tsfm_models as tm_mod
    d = tm_mod.table()
    W['fev_skill'] = {k: {'name': r['name'], 'skill': float(r['skill']), 'time_s': float(r['time_s'])}
                      for k, r in d.iterrows() if np.isfinite(r['skill'])}
    for f, ks in tm['size'].items():
        if len(ks) >= 3:
            x = np.log10([v['params_M'] for v in ks.values()])
            yv = [v['skill'] for v in ks.values()]
            W[f'fev_slope_{f}'] = float(np.polyfit(x, yv, 1)[0])
    N['worked'] = W


STEPS = [('lic', comp_lic), ('worked', comp_worked), ('epf', comp_epf), ('cov', comp_cov), ('ser', comp_ser),
         ('cost', comp_cost), ('ft', comp_ft)]


def main(which):
    st.apply()
    N = json.load(open(NUMBERS)) if os.path.exists(NUMBERS) else {}
    for name, fn in STEPS:
        if which and name not in which:
            continue
        print('==', name, flush=True)
        try:
            fn(N)
        except FileNotFoundError as e:
            print('   skipped (missing cache):', e)
    json.dump(N, open(NUMBERS, 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))


if __name__ == '__main__':
    main(sys.argv[1:])
