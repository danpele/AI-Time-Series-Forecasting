"""
decisions.py -- Chapter 14 (AITS): the value of price forecasts for a battery (day-ahead arbitrage)
==================================================================================================
A battery of 1 MW and 2 MWh (assumption), round-trip efficiency 85% (assumption: charging and discharging efficiency
sqrt(0.85) each), at most one full cycle per day (discharged energy <= 2 MWh), empty at the start and at the end of
each day. For each day D the operator solves a linear programme on the forecast prices of D (24 hours) and is paid
the realised prices:
    max_{c, d}  sum_h phat_h (d_h - c_h)   s.t.  s_h = s_{h-1} + sqrt(eta) c_h - d_h / sqrt(eta),  0 <= s_h <= E,
                0 <= c_h, d_h <= P,  s_0 = s_24 = 0,  sum_h d_h <= E;
realised profit = sum_h p_h (d_h - c_h). The schedule computed on the realised prices gives the perfect-foresight
profit; the capture ratio of a forecaster is its profit divided by that bound.
  * ro   -- Romanian day-ahead price (Energy-Charts), every day from 1 December 2025 to the last saved day: daily
            naive, weekly naive, the autoregressive expert model of Chapter 5 (structure of Ziel and Weron 2018), and
            four foundation models (Chronos-2, Chronos-3 base, TimesFM-3, TiRex-2; medians, context 2,048 hours).
  * frbe -- France and Belgium, 2016 (EPF benchmark of Lago et al. 2021): the saved forecasts of Chapter 11 (naive,
            LEAR, LightGBM, Chronos-2, Chronos-3 base, TimesFM 2.5, TiRex).
Scores: MAE (EUR/MWh) and the profit (EUR); Kendall tau between the two rankings; Diebold-Mariano test (HLN) on the
daily profit differences.
Output: charts/aits_ch14_bat_*.pdf/.png, Quantlets/Ch_14/ch14_numbers.json (key 'bat')
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import optimize, stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import aits_style as st                                            # noqa: E402
from fm_core import dm_test                                        # noqa: E402
from ch14_data import ro_price, RO_TEST                            # noqa: E402

OUT = os.path.join(HERE, 'ch14_numbers.json')
CACHE = os.path.join(HERE, 'cache')
POWER, ENERGY, ETA = 1.0, 2.0, 0.85        # MW, MWh, round-trip efficiency (assumptions)
WIN = 364                                   # estimation window of the expert model (days), as in Chapter 5
FMS = {'chronos2': 'Chronos-2', 'c3_base': 'Chronos-3 base', 'timesfm3': 'TimesFM-3', 'tirex2': 'TiRex-2'}
EPF = os.path.join(ROOT, 'data', 'electricity', 'epf_lago')
CH11 = {'SNaive_sep': 'Naive (Lago et al.)', 'LEAR_sep': 'LEAR', 'LGBM-1y-lags_sep': 'LightGBM',
        'Chronos-2-8192_sep': 'Chronos-2', 'Chronos-3-base-2048_sep': 'Chronos-3 base',
        'TimesFM-2.5-8192_sep': 'TimesFM 2.5', 'TiRex-2048_sep': 'TiRex'}
COL = {'Perfect foresight': st.DarkText, 'Daily naive': st.Amber, 'Weekly naive': st.Orange,
       'Expert model': st.Purple, 'Chronos-2': st.MainBlue, 'Chronos-3 base': st.Teal, 'TimesFM-3': st.Forest,
       'TiRex-2': st.IDAred}


# =============================================================================
# BATTERY SCHEDULE
# =============================================================================
def _lp():
    """Constraint matrices of the daily programme; variables x = (c_1..c_24, d_1..d_24)."""
    H = 24
    se = np.sqrt(ETA)
    L = np.tril(np.ones((H, H)))                 # s_h = sum_{j <= h} (se c_j - d_j / se)
    A_soc = np.hstack([se * L, -L / se])
    A_ub = np.vstack([A_soc, -A_soc, np.r_[np.zeros(H), np.ones(H)][None, :]])
    b_ub = np.r_[np.full(H, ENERGY), np.zeros(H), ENERGY]
    A_eq = A_soc[-1:]                            # s_24 = 0
    return A_ub, b_ub, A_eq, np.zeros(1)


LP = _lp()


def schedule(p):
    """Charge c and discharge d (MW) maximising sum p (d - c) under the battery constraints."""
    A_ub, b_ub, A_eq, b_eq = LP
    cost = np.r_[p, -p]                          # minimise sum p c - sum p d
    r = optimize.linprog(cost, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=[(0, POWER)] * 48,
                         method='highs')
    return r.x[:24], r.x[24:]


def profits(Ptrue, Pfc):
    """Daily realised profit (EUR) of the schedules computed on the forecasts."""
    out = np.empty(len(Ptrue))
    for i in range(len(Ptrue)):
        c, d = schedule(Pfc[i])
        out[i] = Ptrue[i] @ (d - c)
    return out


# =============================================================================
# FORECASTS
# =============================================================================
def expert_forecast(Y, win=WIN):
    """Autoregressive expert model (Chapter 5; structure of Ziel and Weron 2018): one OLS regression per hour h on the
    last `win` days, p[d,h] = b0 + b1 p[d-1,h] + b2 p[d-2,h] + b3 p[d-7,h] + b4 p[d-1,23] + b5 max p[d-1]
    + b6 min p[d-1] + six weekday indicators, with the weekdays of the days in `dow`."""
    Yv, dow = Y
    n = len(Yv)
    F = np.full_like(Yv, np.nan)

    def lag(v, k):
        return np.r_[np.full(k, np.nan), v[:-k]]
    Dm = np.eye(7)[dow][:, 1:]
    for h in range(24):
        X = np.column_stack([np.ones(n), lag(Yv[:, h], 1), lag(Yv[:, h], 2), lag(Yv[:, h], 7), lag(Yv[:, 23], 1),
                             lag(Yv.max(1), 1), lag(Yv.min(1), 1), Dm])
        for d in range(7 + win, n):
            b = np.linalg.lstsq(X[d - win:d], Yv[d - win:d, h], rcond=None)[0]
            F[d, h] = X[d] @ b
    return F


def ro_forecasts():
    P = ro_price()
    d0 = int(np.searchsorted(P.index, pd.Timestamp(RO_TEST)))
    Y = P.values
    days = P.index[d0:]
    F = {'Perfect foresight': Y[d0:]}
    F['Daily naive'] = Y[d0 - 1:-1]
    F['Weekly naive'] = Y[d0 - 7:-7]
    sub = slice(d0 - 7 - WIN - 2, None)
    E = expert_forecast((Y[sub], P.index[sub].dayofweek.values))
    F['Expert model'] = E[-len(days):]
    secs = {}
    for k, nm in FMS.items():
        p = os.path.join(CACHE, f'ro_{k}.npz')
        if os.path.exists(p):
            z = np.load(p)
            assert list(z['days']) == [str(d.date()) for d in days], 'cached days differ from the price table'
            F[nm] = z['Q'][..., 4].reshape(len(days), 24)
            secs[nm] = float(z['secs']) / len(days)
    return days, Y[d0:], F, secs


def frbe_forecasts():
    out = {}
    for j, mk in enumerate(('FR', 'BE')):
        df = pd.read_csv(os.path.join(EPF, f'{mk}.csv'), parse_dates=[0], index_col=0)
        Y = df.iloc[:, 0].values.reshape(-1, 24)
        days = pd.DatetimeIndex(sorted(set(df.index.normalize())))
        m = days.year == 2016
        F = {'Perfect foresight': Y[m]}
        for f, nm in CH11.items():
            z = np.load(os.path.join(EPF, 'forecasts', f + '.npz'), allow_pickle=True)
            zd = pd.DatetimeIndex(pd.to_datetime(z['days']))
            sel = zd.year == 2016
            assert sel.sum() == m.sum()
            F[nm] = z['F'][sel, j, :]
        out[mk] = (days[m], Y[m], F)
    return out


# =============================================================================
# EVALUATION
# =============================================================================
def evaluate(Ytrue, F):
    prof = {k: profits(Ytrue, f) for k, f in F.items()}
    best = prof['Perfect foresight']
    res = {}
    for k, f in F.items():
        res[k] = {'mae': float(np.abs(Ytrue - f).mean()), 'rmse': float(np.sqrt(((Ytrue - f) ** 2).mean())),
                  'profit': float(prof[k].sum()), 'capture': float(prof[k].sum() / best.sum()),
                  'rank_corr': float(np.nanmean([stats.spearmanr(Ytrue[i], f[i])[0] for i in range(len(f))]))}
    keys = [k for k in F if k != 'Perfect foresight']
    tau = stats.kendalltau([res[k]['mae'] for k in keys], [-res[k]['profit'] for k in keys])[0]
    return res, prof, float(tau)


def comp_bat(N):
    days, Y, F, secs = ro_forecasts()
    res, prof, tau = evaluate(Y, F)
    keys = [k for k in F if k != 'Perfect foresight']
    best_mae = min(keys, key=lambda k: res[k]['mae'])
    best_profit = max(keys, key=lambda k: res[k]['profit'])
    dm = {}
    for k in keys:
        if k != best_profit:
            t = dm_test(prof[best_profit] - prof[k])
            dm[k] = {'t': round(t['hln'], 2), 'p': round(t['p'], 4), 'dbar': round(t['dbar'], 2)}
    out = {'ro': {'n_days': len(days), 'first': str(days[0].date()), 'last': str(days[-1].date()),
                  'mean_price': round(float(Y.mean()), 2), 'mean_spread': round(float((Y.max(1) - Y.min(1)).mean()), 2),
                  'neg_hours': int((Y < 0).sum()),
                  'res': {k: {kk: round(v, 4) for kk, v in d.items()} for k, d in res.items()},
                  'tau_mae_profit': round(tau, 3), 'best_mae': best_mae, 'best_profit': best_profit,
                  'dm_vs_best_profit': dm, 'secs_per_day': {k: round(v, 3) for k, v in secs.items()}},
           'battery': {'power_mw': POWER, 'energy_mwh': ENERGY, 'eta': ETA}}
    # an example day: the day with the largest spread in the last month
    i = int(np.argmax((Y.max(1) - Y.min(1))[-31:])) + len(Y) - 31
    out['ro']['example_day'] = str(days[i].date())
    ex = {k: schedule(F[k][i]) for k in ('Perfect foresight', 'Expert model', 'Chronos-2') if k in F}
    out['ro']['example'] = {k: round(float(Y[i] @ (d - c)), 1) for k, (c, d) in ex.items()}
    chart_day(days[i], i, Y[i], F, ex)
    chart_scatter(res, 'aits_ch14_bat_ro')
    chart_cum(days, prof)
    fr = frbe_forecasts()
    out['frbe'] = {}
    for mk, (dd, Yt, Ft) in fr.items():
        r, p, t = evaluate(Yt, Ft)
        ks = [k for k in Ft if k != 'Perfect foresight']
        out['frbe'][mk] = {'res': {k: {kk: round(v, 4) for kk, v in d.items()} for k, d in r.items()},
                           'tau_mae_profit': round(t, 3), 'best_mae': min(ks, key=lambda k: r[k]['mae']),
                           'best_profit': max(ks, key=lambda k: r[k]['profit']), 'n_days': len(dd)}
    chart_frbe(out['frbe'])
    N['bat'] = out
    return out


# =============================================================================
# CHARTS
# =============================================================================
def chart_day(day, i, y, F, ex):
    fig, axs = plt.subplots(2, 1, figsize=(10, 5.0), sharex=True, gridspec_kw={'height_ratios': [1.3, 1]})
    h = np.arange(24)
    axs[0].plot(h, y, color=st.DarkText, lw=2, label='Realised price')
    for k in ('Expert model', 'Chronos-2'):
        axs[0].plot(h, F[k][i], lw=1.4, color=COL[k], label=f'{k} forecast')
    axs[0].set_ylabel('EUR/MWh')
    wd = 0.27
    scol = {'Perfect foresight': st.Forest, 'Expert model': st.Purple, 'Chronos-2': st.MainBlue}
    for j, (k, (c, d)) in enumerate(ex.items()):
        axs[1].bar(h + (j - 1) * wd, d - c, wd, color=scol[k], label=f'{k} schedule')
    axs[1].axhline(0, color=st.DarkText, lw=0.8)
    axs[1].set_ylabel('Net discharge\n(MW)')
    fig.align_ylabels(axs)
    axs[1].set_xlabel(f'Hour of {day.day} {day.strftime("%B %Y")}')
    axs[1].set_xticks(range(0, 24, 3))
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    st.save_fig('aits_ch14_bat_day')


def chart_scatter(res, name):
    fig, ax = plt.subplots(figsize=(9, 4.8))
    keys = [k for k in res if k != 'Perfect foresight']
    for k in keys:
        ax.scatter(res[k]['mae'], 100 * res[k]['capture'], s=60, color=COL.get(k, st.MainBlue), zorder=3, label=k,
                   marker='s' if k == 'Weekly naive' else 'o')
    ax.set_xlabel('MAE of the hourly price forecast (EUR/MWh)')
    ax.set_ylabel('Profit captured\n(% of perfect foresight)')
    st.legend_outside_bottom(ax, ncol=4, y=-0.2)
    st.save_fig(name)


def chart_cum(days, prof):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    for k, v in prof.items():
        ax.plot(days, np.cumsum(v) / 1000, lw=2 if k == 'Perfect foresight' else 1.4, color=COL[k], label=k,
                ls={'Perfect foresight': '--', 'Weekly naive': ':'}.get(k, '-'))
    ax.set_ylabel('Cumulative profit\n(thousand EUR)')
    ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=[1, 4, 7, 10]))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b %Y'))
    st.legend_outside_bottom(ax, ncol=4, y=-0.16)
    st.save_fig('aits_ch14_bat_cum')


def chart_frbe(fb):
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    cols = {'Naive (Lago et al.)': st.DarkText, 'LEAR': st.Purple, 'LightGBM': st.Orange, 'Chronos-2': st.MainBlue,
            'Chronos-3 base': st.Teal, 'TimesFM 2.5': st.Forest, 'TiRex': st.IDAred}
    for ax, mk, t in ((axs[0], 'FR', 'France, 2016'), (axs[1], 'BE', 'Belgium, 2016')):
        r = fb[mk]['res']
        for k, c in cols.items():
            ax.scatter(r[k]['mae'], 100 * r[k]['capture'], s=55, color=c, zorder=3, label=k,
                       marker='s' if k.startswith('Naive') else 'o')
        ax.set_title(t, fontsize=11)
        ax.set_xlabel('MAE (EUR/MWh)')
    axs[0].set_ylabel('Profit captured\n(% of perfect foresight)')
    st.fig_legend_bottom(fig, ncol=4, y=0.0)
    plt.tight_layout(rect=(0, 0.12, 1, 1))
    st.save_fig('aits_ch14_bat_frbe')


def main():
    st.apply()
    N = json.load(open(OUT)) if os.path.exists(OUT) else {}
    comp_bat(N)
    json.dump(N, open(OUT, 'w'), indent=1, default=str)
    print(json.dumps(N['bat'], indent=1, default=str)[:6000])


if __name__ == '__main__':
    main()
