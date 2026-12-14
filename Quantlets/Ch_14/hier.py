"""
hier.py -- Chapter 14 (AITS): forecast reconciliation on Australian domestic tourism
====================================================================================
Design of Wickramasuriya, Athanasopoulos and Hyndman (2019, the tourism application): 555 monthly series (Australia,
7 states, 27 zones, 76 regions, each also split by 4 purposes of travel), January 1998 - December 2016; rolling
training window of 96 months moved by one month until November 2016 (132 windows: 132 one-step, ..., 121
twelve-step forecasts per series); AutoETS base forecasts for all 555 series; reconciliation by bottom-up (BU),
top-down with average historical proportions (TD, Gross and Sohl 1990), OLS, WLS with structural scaling (WLSs), WLS
with variance scaling (WLSv) and MinT with the shrinkage estimator of Schaefer and Strimmer (2005) (MinT(Shrink));
average RMSE per level and its percentage change relative to the base forecasts.
A second set of base forecasts: Chronos-2 zero-shot (median), same windows and context (96 months), reconciled by BU,
OLS and WLSs (structural scaling needs no in-sample residuals).
Reads Quantlets/Ch_14/cache/tour_ets_w*.npz and tour_chronos2_c*.npz (ch14_run.py).
Output: charts/aits_ch14_tour_*.pdf/.png, Quantlets/Ch_14/ch14_numbers.json (key 'hier')
AI for Time Series Forecasting - Daniel Traian PELE
"""

import glob
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import aits_style as st                                            # noqa: E402
from ch14_data import tourism, smat, TOUR_WIN, TOUR_H, LEVELS, n_windows   # noqa: E402

OUT = os.path.join(HERE, 'ch14_numbers.json')
CACHE = os.path.join(HERE, 'cache')
HS = [1, 2, 3, 6, 12]
METHODS = ['BU', 'TD', 'OLS', 'WLSs', 'WLSv', 'MinT(Shrink)']
MCOL = {'BU': st.Amber, 'TD': st.Purple, 'OLS': st.Teal, 'WLSs': st.Orange, 'WLSv': st.Forest,
        'MinT(Shrink)': st.IDAred}


# =============================================================================
# RECONCILIATION
# =============================================================================
def shrink_cov(E):
    """MinT(Shrink): W = lambda diag(W1) + (1 - lambda) W1, W1 = E E' / T (one-step in-sample residuals, n x T); the
    intensity of Schaefer and Strimmer (2005), computed on the standardised residuals z:
    lambda = sum_{i != j} Var(r_ij) / sum_{i != j} r_ij^2."""
    n, T = E.shape
    W1 = E @ E.T / T
    Ec = E - E.mean(axis=1, keepdims=True)
    sd = np.sqrt((Ec ** 2).sum(axis=1) / (T - 1))
    sd[sd == 0] = 1.0
    Z = Ec / sd[:, None]
    wbar = Z @ Z.T / T
    var_r = T / (T - 1) ** 3 * ((Z ** 2) @ (Z ** 2).T - T * wbar ** 2)
    r = T / (T - 1) * wbar
    np.fill_diagonal(var_r, 0)
    np.fill_diagonal(r, 0)
    lam = float(np.clip(var_r.sum() / max((r ** 2).sum(), 1e-12), 0, 1))
    W = (1 - lam) * W1
    W[np.diag_indices(n)] = np.diag(W1)
    return W, lam


def proj_G(S, W):
    """G = (S' W^-1 S)^-1 S' W^-1 (MinT / GLS); W diagonal or full."""
    if W.ndim == 1:
        Wi_S = S / W[:, None]
    else:
        Wi_S = np.linalg.solve(W, S)
    return np.linalg.solve(S.T @ Wi_S, Wi_S.T)


def reconcile(S, F, E=None, method='OLS', B_train=None):
    """Coherent forecasts S G F for the base forecasts F (n x H)."""
    n, m = S.shape
    if method == 'Base':
        return F
    if method == 'BU':                                   # the last m rows of S are the bottom series (a permutation of
        return S @ (S[-m:].T @ F[-m:])                   # the columns of S): map their forecasts back to column order
    if method == 'TD':                                   # average historical proportions of the total (Gross-Sohl A)
        p = (B_train / B_train.sum(axis=1, keepdims=True).clip(1e-9)).mean(axis=0)
        return S @ (p[:, None] * F[0][None, :])
    if method == 'OLS':
        return S @ proj_G(S, np.ones(n)) @ F
    if method == 'WLSs':
        return S @ proj_G(S, S.sum(axis=1)) @ F
    if method == 'WLSv':
        return S @ proj_G(S, (E ** 2).mean(axis=1)) @ F
    if method == 'MinT(Shrink)':
        W, _ = shrink_cov(E)
        return S @ proj_G(S, W) @ F
    raise KeyError(method)


# =============================================================================
# RUN
# =============================================================================
def load_windows():
    files = sorted(glob.glob(os.path.join(CACHE, 'tour_ets_w*.npz')))
    return [np.load(f) for f in files]


def load_fm(key='chronos2'):
    files = sorted(glob.glob(os.path.join(CACHE, f'tour_{key}_c*.npz')))
    if not files:
        return None
    Q = np.concatenate([np.load(f)['Q'] for f in files])          # windows x 555 x 12 x 9
    secs = float(sum(np.load(f)['secs'] for f in files))
    return Q, secs


def errors(S, B, Yall, W, fm=None):
    """Squared errors per method, series, window and horizon (NaN beyond the end of the sample)."""
    nw = len(W)
    T = Yall.shape[1]
    out = {}
    meths = ['Base'] + METHODS
    for k in meths:
        out[k] = np.full((S.shape[0], nw, TOUR_H), np.nan)
    if fm is not None:
        for k in ('TSFM base', 'TSFM BU', 'TSFM OLS', 'TSFM WLSs'):
            out[k] = np.full((S.shape[0], nw, TOUR_H), np.nan)
    lam = []
    for w in range(nw):
        F, E = W[w]['F'], W[w]['E']
        Bt = B[w:w + TOUR_WIN]
        end = w + TOUR_WIN
        hmax = min(TOUR_H, T - end)
        Ytrue = Yall[:, end:end + hmax]
        Wsh, lm = shrink_cov(E)
        lam.append(lm)
        for k in meths:
            R = S @ proj_G(S, Wsh) @ F if k == 'MinT(Shrink)' else reconcile(S, F, E, k, Bt)
            out[k][:, w, :hmax] = (R[:, :hmax] - Ytrue) ** 2
        if fm is not None:
            Fm = fm[w][:, :, 4]                                  # median
            for k, mth in (('TSFM base', 'Base'), ('TSFM BU', 'BU'), ('TSFM OLS', 'OLS'), ('TSFM WLSs', 'WLSs')):
                R = reconcile(S, Fm, None, mth)
                out[k][:, w, :hmax] = (R[:, :hmax] - Ytrue) ** 2
    return out, np.array(lam)


def table(SE, lev):
    """Average RMSE per level and horizon (RMSE over the windows of each series, averaged over the series)."""
    res = {}
    for k, e in SE.items():
        rm = np.sqrt(np.nanmean(e, axis=1))                       # series x H
        res[k] = np.array([[rm[lev == L, h].mean() for h in range(TOUR_H)] for L in range(len(LEVELS))])
    return res


def pct(res, k, base='Base'):
    """Percentage change of the average RMSE of method k relative to the base: columns h = 1, 2, 3, 6, 12, 1-6,
    1-12 (averages over the horizons of the per-horizon average RMSE)."""
    def cols(a):
        return np.column_stack([a[:, h - 1] for h in HS] + [a[:, :6].mean(1), a.mean(1)])
    return 100 * (cols(res[k]) / cols(res[base]) - 1)


def comp_hier(N):
    dates, B, codes = tourism()
    S, lev = smat(codes)
    Yall = S @ B.T
    W = load_windows()
    fmz = load_fm('chronos2')
    fm = fmz[0] if fmz is not None and len(fmz[0]) == len(W) else None
    SE, lam = errors(S, B, Yall, W, fm)
    res = table(SE, lev)
    P = {k: pct(res, k) for k in METHODS}
    ets_secs = float(sum(float(w['secs']) for w in W))
    out = {'n_series': int(S.shape[0]), 'n_bottom': int(S.shape[1]), 'n_windows': len(W),
           'n_levels': {LEVELS[i]: int((lev == i).sum()) for i in range(len(LEVELS))},
           'base_rmse': {LEVELS[i]: [round(float(x), 2) for x in np.r_[res['Base'][i, [h - 1 for h in HS]],
                                                                         res['Base'][i, :6].mean(),
                                                                         res['Base'][i].mean()]]
                         for i in range(len(LEVELS))},
           'pct': {k: {LEVELS[i]: [round(float(x), 2) for x in P[k][i]] for i in range(len(LEVELS))} for k in METHODS},
           'lambda_mean': round(float(lam.mean()), 3), 'lambda_range': [round(float(lam.min()), 3),
                                                                        round(float(lam.max()), 3)],
           'ets_secs_total': round(ets_secs, 1), 'ets_fits': int(S.shape[0] * len(W)),
           'ets_secs_per_fit': round(ets_secs / (S.shape[0] * len(W)), 4)}
    # best method per level (1-12)
    out['best_112'] = {LEVELS[i]: min(METHODS, key=lambda k: P[k][i, -1]) for i in range(len(LEVELS))}
    # coherence gap of the base forecasts: total minus the sum of the bottom-level base forecasts, window 1, h = 1
    gap = [abs(w['F'][0, 0] - w['F'][-S.shape[1]:, 0].sum()) / w['F'][0, 0] for w in W]
    out['incoh_mean_pct'] = round(100 * float(np.mean(gap)), 2)
    out['incoh_max_pct'] = round(100 * float(np.max(gap)), 2)
    out['data'] = {'start': str(dates[0].date()), 'end': str(dates[-1].date()), 'months': len(dates),
                   'total_2016': round(float(Yall[0, -12:].sum()), 0),
                   'share_zero_bottom': round(float((B == 0).mean()), 3)}
    if fm is not None:
        out['fm'] = {k: {LEVELS[i]: round(float(x), 2) for i, x in enumerate(100 * (res[k].mean(1) /
                                                                                   res['Base'].mean(1) - 1))}
                     for k in ('TSFM base', 'TSFM BU', 'TSFM OLS', 'TSFM WLSs')}
        out['fm_rmse'] = {k: {LEVELS[i]: round(float(x), 2) for i, x in enumerate(res[k].mean(1))}
                          for k in ('TSFM base', 'TSFM OLS', 'TSFM WLSs')}
        out['ets_ols_vs_base'] = {LEVELS[i]: round(float(x), 2) for i, x in enumerate(P['OLS'][:, -1])}
        out['fm_secs_total'] = round(fmz[1], 1)
        out['fm_secs_per_series'] = round(fmz[1] / (S.shape[0] * len(W)), 4)
    out['rmse_h'] = {k: np.round(v, 3).tolist() for k, v in res.items()}     # level x horizon, for the web page
    N['hier'] = out
    chart_data(dates, Yall, S, lev, codes)
    chart_levels(P)
    chart_horizon(res)
    if fm is not None:
        chart_fm(res)
    return out


# =============================================================================
# CHARTS
# =============================================================================
def chart_data(dates, Yall, S, lev, codes):
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
    axs[0].plot(dates, Yall[0] / 1000, color=st.MainBlue, lw=1.2, label='Australia')
    pr = np.where(lev == 4)[0]
    cols = [st.IDAred, st.Forest, st.Amber, st.Purple]
    names = {'Bus': 'Business', 'Hol': 'Holiday', 'Oth': 'Other', 'Vis': 'Visiting friends and relatives'}
    pk = sorted({c[3:] for c in codes})
    for j, i in enumerate(pr):
        axs[1].plot(dates, Yall[i] / 1000, color=cols[j], lw=1.0, label=names[pk[j]])
    axs[0].set_ylabel('Visitor nights (millions)')
    axs[1].set_ylabel('Visitor nights (millions)')
    for ax in axs:
        ax.xaxis.set_major_locator(matplotlib.dates.YearLocator(4))
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
    st.fig_legend_bottom(fig, ncol=5, y=0.0)
    plt.tight_layout(rect=(0, 0.08, 1, 1))
    st.save_fig('aits_ch14_tour_data')


def chart_levels(P):
    fig, ax = plt.subplots(figsize=(10, 4.6))
    x = np.arange(len(LEVELS))
    wd = 0.13
    top = 8.0                                            # top-down is far off this scale below the top level
    for j, k in enumerate(METHODS):
        v = P[k][:, -1]
        ax.bar(x + (j - 2.5) * wd, np.clip(v, -top, top), wd, color=MCOL[k], label=k)
        for i in np.flatnonzero(v > top):
            ax.text(x[i] + (j - 2.5) * wd, top + 0.3, f'{v[i]:+.0f}', ha='center', va='bottom', fontsize=8,
                    color=MCOL[k], rotation=90)
    ax.set_ylim(-5, top + 4)
    ax.axhline(0, color=st.DarkText, lw=0.8)
    ax.set_xticks(x, [L.replace(' x ', ' x\n') for L in LEVELS])
    ax.set_ylabel('Change of average RMSE\nagainst ETS base (%)')
    st.legend_outside_bottom(ax, ncol=6, y=-0.2)
    st.save_fig('aits_ch14_tour_levels')


def chart_horizon(res):
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharey=False)
    for ax, i, t in ((axs[0], 0, 'Australia'), (axs[1], 7, 'Regions x purpose (bottom level)')):
        for k in METHODS:
            ax.plot(np.arange(1, TOUR_H + 1), 100 * (res[k][i] / res['Base'][i] - 1), '-o', ms=3, lw=1.4,
                    color=MCOL[k], label=k)
        ax.axhline(0, color=st.DarkText, lw=0.8, ls='--')
        ax.set_title(t, fontsize=11)
        ax.set_xlabel('Horizon (months)')
        ax.set_xticks([1, 3, 6, 9, 12])
    axs[0].set_ylabel('Change of average RMSE (%)')
    st.fig_legend_bottom(fig, ncol=6, y=0.0)
    plt.tight_layout(rect=(0, 0.08, 1, 1))
    st.save_fig('aits_ch14_tour_horizon')


def chart_fm(res):
    fig, ax = plt.subplots(figsize=(10, 4.4))
    x = np.arange(len(LEVELS))
    sets = [('Base', 'ETS base', st.MainBlue), ('MinT(Shrink)', 'ETS + MinT(Shrink)', st.IDAred),
            ('TSFM base', 'Chronos-2 base', st.Teal), ('TSFM OLS', 'Chronos-2 + OLS', st.Forest),
            ('TSFM WLSs', 'Chronos-2 + WLSs', st.Orange)]
    wd = 0.16
    for j, (k, lab, c) in enumerate(sets):
        ax.bar(x + (j - 2) * wd, res[k].mean(1) / res['Base'].mean(1), wd, color=c, label=lab)
    ax.axhline(1, color=st.DarkText, lw=0.8, ls='--')
    ax.set_xticks(x, [L.replace(' x ', ' x\n') for L in LEVELS])
    ax.set_ylabel('Average RMSE, horizons 1-12\n(relative to ETS base)')
    v = np.concatenate([res[k].mean(1) / res['Base'].mean(1) for k, _, _ in sets])
    ax.set_ylim(np.floor(20 * v.min() - 0.5) / 20, np.ceil(20 * v.max() + 0.5) / 20)
    st.legend_outside_bottom(ax, ncol=5, y=-0.2)
    st.save_fig('aits_ch14_tour_fm')


def main():
    st.apply()
    N = json.load(open(OUT)) if os.path.exists(OUT) else {}
    comp_hier(N)
    json.dump(N, open(OUT, 'w'), indent=1, default=str)
    print(json.dumps(N['hier'], indent=1, default=str)[:6000])


if __name__ == '__main__':
    main()
