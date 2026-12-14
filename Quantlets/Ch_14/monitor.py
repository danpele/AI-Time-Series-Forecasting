"""
monitor.py -- Chapter 14 (AITS): monitoring a deployed forecaster (Romanian day-ahead price)
===========================================================================================
  * cusum    -- the autoregressive expert model of Chapter 5, re-estimated every day on the last 364 days, issues
                day-ahead forecasts of the Romanian price from October 2019; the log of its daily MAE is monitored
                with an upper CUSUM (Page 1954): z_t = (log MAE_t - mu_0) / sigma_0 with mu_0, sigma_0 from the
                reference year 2020, S_t = max(0, S_{t-1} + z_t - k), alarm when S_t > h; k = 0.5, h = 5. The
                in-control average run length ARL_0 of (k, h) is computed by simulation under N(0, 1).
  * tracking -- Trigg (1964) tracking signal on the daily mean error of the expert model and of Chronos-2 over the
                test period of the battery case: TS_t = E_t / M_t, E_t = g e_t + (1 - g) E_{t-1},
                M_t = g |e_t| + (1 - g) M_{t-1}, g = 0.1; rolling 28-day MAE of both models.
Output: charts/aits_ch14_mon_*.pdf/.png, Quantlets/Ch_14/ch14_numbers.json (key 'mon')
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import aits_style as st                                            # noqa: E402
from ch14_data import ro_price, RO_TEST                            # noqa: E402
from decisions import expert_forecast, WIN                         # noqa: E402

OUT = os.path.join(HERE, 'ch14_numbers.json')
CACHE = os.path.join(HERE, 'cache')
REF = ('2020-01-01', '2020-12-31')
K, H = 0.5, 5.0
G = 0.1
SEED = 2026


def cusum(z, k=K, h=H, reset=True):
    """Upper CUSUM path and alarm positions (restart from 0 after an alarm if reset)."""
    S = np.zeros(len(z))
    s, alarms = 0.0, []
    for t, v in enumerate(z):
        s = max(0.0, s + v - k)
        S[t] = s
        if s > h:
            alarms.append(t)
            if reset:
                s = 0.0
    return S, alarms


def cusum_recal(x, start, mu, sd, k=K, h=H, win=364):
    """Upper CUSUM on log MAE; after an alarm the reference mean and standard deviation are re-estimated on the last
    `win` days and the statistic restarts at 0."""
    S = np.zeros(len(x) - start)
    s, alarms = 0.0, []
    for t in range(start, len(x)):
        s = max(0.0, s + (x[t] - mu) / sd - k)
        S[t - start] = s
        if s > h:
            alarms.append(t - start)
            w = x[max(0, t - win + 1):t + 1]
            mu, sd, s = w.mean(), w.std(ddof=1), 0.0
    return S, alarms


def arl0(k=K, h=H, n=4000, T=5000, seed=SEED):
    """In-control average run length of the upper CUSUM under N(0, 1), by simulation (runs longer than T censored)."""
    rng = np.random.default_rng(seed)
    L = []
    for _ in range(n):
        s = 0.0
        for t in range(T):
            s = max(0.0, s + rng.standard_normal() - k)
            if s > h:
                break
        L.append(t + 1)
    return float(np.mean(L))


def trigg(e, g=G):
    E = M = 0.0
    out = np.empty(len(e))
    for t, v in enumerate(e):
        E = g * v + (1 - g) * E
        M = g * abs(v) + (1 - g) * M
        out[t] = E / M if M > 0 else 0.0
    return out


def expert_cache():
    p = os.path.join(CACHE, 'mon_expert.npz')
    P = ro_price()
    if os.path.exists(p):
        z = np.load(p)
        if len(z['F']) == len(P):
            return P, z['F']
    F = expert_forecast((P.values, P.index.dayofweek.values))
    np.savez_compressed(p, F=F)
    return P, F


def comp_mon(N):
    P, F = expert_cache()
    Y = P.values
    ok = ~np.isnan(F).any(1)
    days = P.index[ok]
    mae = np.abs(Y[ok] - F[ok]).mean(1)
    x = np.log(mae)
    ref = (days >= REF[0]) & (days <= REF[1])
    mu, sd = x[ref].mean(), x[ref].std(ddof=1)
    z = (x - mu) / sd
    start = int(np.flatnonzero(days > pd.Timestamp(REF[1]))[0])
    S, al = cusum(z[start:])
    al_days = [days[start + a] for a in al]
    S2, al2 = cusum_recal(x, start, mu, sd)
    al2_days = [days[start + a] for a in al2]
    yr = days.year.values
    out = {'first_day': str(days[0].date()), 'ref': list(REF), 'mae_ref': round(float(mae[ref].mean()), 2),
           'k': K, 'h': H, 'arl0': round(arl0(), 0),
           'first_alarm': str(al_days[0].date()) if al_days else None,
           'n_alarms': len(al_days), 'alarms_by_year': {str(y): int(sum(d.year == y for d in al_days))
                                                       for y in sorted(set(yr[start:]))},
           'mae_by_year': {str(y): round(float(mae[yr == y].mean()), 2) for y in sorted(set(yr))}}
    out['recal'] = {'n_alarms': len(al2_days), 'alarms': [str(d.date()) for d in al2_days],
                    'alarms_by_year': {str(y): int(sum(d.year == y for d in al2_days)) for y in sorted(set(yr[start:]))}}
    # days from the start of the monitored period to the first alarm
    if al_days:
        out['days_to_alarm'] = int((al_days[0] - days[start]).days)
    # test period: expert model and Chronos-2
    t0 = int(np.searchsorted(P.index, pd.Timestamp(RO_TEST)))
    td = P.index[t0:]
    e_exp = (Y[t0:] - F[t0:]).mean(1)
    a_exp = np.abs(Y[t0:] - F[t0:]).mean(1)
    zc = np.load(os.path.join(CACHE, 'ro_chronos2.npz'))
    Fc = zc['Q'][..., 4].reshape(len(td), 24)
    e_c2 = (Y[t0:] - Fc).mean(1)
    a_c2 = np.abs(Y[t0:] - Fc).mean(1)
    ts_exp, ts_c2 = trigg(e_exp), trigg(e_c2)
    out['test'] = {'ts_max_abs_expert': round(float(np.abs(ts_exp).max()), 3),
                   'ts_max_abs_c2': round(float(np.abs(ts_c2).max()), 3),
                   'ts_days_above_05_expert': int((np.abs(ts_exp) > 0.5).sum()),
                   'ts_days_above_05_c2': int((np.abs(ts_c2) > 0.5).sum()),
                   'share_c2_better_28d': round(float((pd.Series(a_c2).rolling(28).mean() <
                                                       pd.Series(a_exp).rolling(28).mean())[27:].mean()), 3),
                   'n_days': len(td)}
    N['mon'] = out
    chart_cusum(days, mae, start, S2, al2)
    chart_test(td, a_exp, a_c2, ts_exp, ts_c2)
    return out


def chart_cusum(days, mae, start, S, al):
    fig, axs = plt.subplots(2, 1, figsize=(10, 4.8), sharex=True, gridspec_kw={'height_ratios': [1, 1]})
    axs[0].plot(days, pd.Series(mae).rolling(7, center=True).mean(), color=st.MainBlue, lw=1.1,
                label='Daily MAE of the expert model (7-day mean)')
    axs[0].axvspan(pd.Timestamp(REF[0]), pd.Timestamp(REF[1]), color=st.Amber, alpha=0.3, lw=0,
                   label='Reference year 2020')
    axs[0].set_yscale('log')
    axs[0].set_ylabel('MAE, log scale')
    fig.align_ylabels(axs)
    axs[1].plot(days[start:], S, color=st.IDAred, lw=1.1, label='CUSUM statistic $S_t$')
    axs[1].axhline(H, color=st.DarkText, ls='--', lw=1, label=f'Threshold h = {H:g}')
    for a in al:
        axs[1].axvline(days[start + a], color=st.Purple, lw=0.5, alpha=0.6)
    axs[1].plot([], [], color=st.Purple, lw=1, label='Alarm (reference re-estimated)')
    axs[1].set_ylabel('$S_t$')
    axs[1].xaxis.set_major_locator(matplotlib.dates.YearLocator())
    axs[1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'))
    st.fig_legend_bottom(fig, ncol=3, y=0.0)
    plt.tight_layout(rect=(0, 0.1, 1, 1))
    st.save_fig('aits_ch14_mon_cusum')


def chart_test(td, a_exp, a_c2, ts_exp, ts_c2):
    fig, axs = plt.subplots(2, 1, figsize=(10, 4.8), sharex=True)
    axs[0].plot(td, pd.Series(a_exp).rolling(28).mean(), color=st.Purple, lw=1.4, label='Expert model')
    axs[0].plot(td, pd.Series(a_c2).rolling(28).mean(), color=st.MainBlue, lw=1.4, label='Chronos-2')
    axs[0].set_ylabel('28-day MAE\n(EUR/MWh)')
    axs[1].plot(td, ts_exp, color=st.Purple, lw=1.2)
    axs[1].plot(td, ts_c2, color=st.MainBlue, lw=1.2)
    for v in (-0.5, 0.5):
        axs[1].axhline(v, color=st.DarkText, ls='--', lw=0.9)
    axs[1].set_ylabel('Tracking signal')
    axs[1].set_ylim(-1, 1)
    axs[1].xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=[1, 4, 7, 10]))
    axs[1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b %Y'))
    st.fig_legend_bottom(fig, ncol=2, y=0.0)
    plt.tight_layout(rect=(0, 0.07, 1, 1))
    st.save_fig('aits_ch14_mon_test')


def main():
    st.apply()
    N = json.load(open(OUT)) if os.path.exists(OUT) else {}
    comp_mon(N)
    json.dump(N, open(OUT, 'w'), indent=1, default=str)
    print(json.dumps(N['mon'], indent=1, default=str))


if __name__ == '__main__':
    main()
