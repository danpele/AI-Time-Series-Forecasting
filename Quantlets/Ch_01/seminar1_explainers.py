"""
seminar1_explainers.py -- explanatory charts of the Seminar 1 primer (AITS): simulations, clearly labelled as such
=====================================================================================================================
  * primer_losses   -- expected squared, absolute and pinball (tau = 0.9) loss of a log-normal variable as functions of
                       the point forecast (simulation): the minimisers are the mean, the median and the 0.9-quantile;
  * primer_holdout  -- simulated AR(1) series: the MAE of a forecast estimated on one holdout block varies far more than
                       the MAE estimated on many rolling origins (simulation);
  * primer_overlap  -- simulated random walk: correlation of overlapping h-step errors at lag k equals (h - k)/h.
Output: charts/aits_ch1_sem_primer_*.pdf/.png, Quantlets/Ch_01/sem1_primer.json (numbers of the primer, local)
Run:  python3 Quantlets/Ch_01/seminar1_explainers.py
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt     # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import aits_style as st             # noqa: E402

SEED = 2026


def save(name):
    st.check_no_grey(plt.gcf())
    st.save_fig(name)


def primer_losses(n=200_000, sigma=0.6):
    """Y log-normal, ln Y ~ N(0, sigma^2): expected losses of a point forecast x (Monte Carlo)."""
    rng = np.random.default_rng(SEED)
    y = np.exp(sigma * rng.standard_normal(n))
    xs = np.linspace(0.3, 2.6, 231)
    sq = np.array([np.mean((y - x) ** 2) for x in xs])
    ab = np.array([np.mean(np.abs(y - x)) for x in xs])
    pin = np.array([np.mean(np.maximum(0.9 * (y - x), (0.9 - 1) * (y - x))) for x in xs])
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for v, c, lab in [(sq, st.MainBlue, 'Squared loss'), (ab, st.Forest, 'Absolute loss'),
                      (pin, st.IDAred, 'Pinball loss, tau = 0.9')]:
        ax.plot(xs, v / v.min(), color=c, label=lab)
        ax.plot(xs[np.argmin(v)], 1, 'o', color=c)
    ax.set_xlabel('Point forecast x')
    ax.set_ylabel('Expected loss / its minimum')
    ax.set_ylim(0.95, 2.0)
    ax.set_title('Simulation: log-normal outcome, ln Y ~ N(0, 0.36)')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch1_sem_primer_losses')
    return {'sigma': sigma, 'mean': float(np.exp(sigma ** 2 / 2)), 'median': 1.0,
            'q90': float(np.exp(sigma * 1.2815515655446004)), 'x_sq': float(xs[np.argmin(sq)]),
            'x_ab': float(xs[np.argmin(ab)]), 'x_pin': float(xs[np.argmin(pin)])}


def primer_holdout(n=600, phi=0.7, reps=400, block=50, first=300):
    """Simulated AR(1): MAE of the one-step AR(1) forecast (true coefficient) estimated on one holdout block of 50
    observations, against the MAE over all rolling origins from `first` on; spread over `reps` simulated series."""
    rng = np.random.default_rng(SEED + 1)
    hold, roll = [], []
    for _ in range(reps):
        e = rng.standard_normal(n)
        y = np.zeros(n)
        for t in range(1, n):
            y[t] = phi * y[t - 1] + e[t]
        err = np.abs(y[first + 1:] - phi * y[first:-1])
        hold.append(err[:block].mean())
        roll.append(err.mean())
    hold, roll = np.array(hold), np.array(roll)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    bins = np.linspace(0.55, 1.05, 41)
    ax.hist(hold, bins=bins, color=st.IDAred, alpha=0.7, label=f'One holdout block of {block} forecasts')
    ax.hist(roll, bins=bins, color=st.MainBlue, alpha=0.7, label=f'Rolling origin, {n - first - 1} forecasts')
    ax.axvline(np.sqrt(2 / np.pi), color=st.Forest, ls='--', label='True expected absolute error')
    ax.set_xlabel('Estimated MAE')
    ax.set_ylabel('Number of simulated series')
    ax.set_title(f'Simulation: {reps} AR(1) series, phi = {phi}')
    st.legend_outside_bottom(ax, ncol=2)
    plt.tight_layout()
    save('aits_ch1_sem_primer_holdout')
    return {'reps': reps, 'phi': phi, 'block': block, 'n_roll': int(n - first - 1), 'true': float(np.sqrt(2 / np.pi)),
            'sd_hold': float(hold.std()), 'sd_roll': float(roll.std()), 'ratio': float(hold.std() / roll.std())}


def primer_overlap(n=20_000, h=7):
    """Simulated random walk: h-step errors of the naive forecast at consecutive origins; correlation by lag."""
    rng = np.random.default_rng(SEED + 2)
    eps = rng.standard_normal(n)
    e = np.convolve(eps, np.ones(h), mode='valid')        # e_t = eps_{t+1} + ... + eps_{t+h}
    lags = np.arange(0, 2 * h)
    emp = [1.0] + [float(np.corrcoef(e[:-k], e[k:])[0, 1]) for k in lags[1:]]
    theo = np.maximum(h - lags, 0) / h
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.bar(lags, emp, color=st.MainBlue, alpha=0.8, label='Simulated correlation')
    ax.plot(lags, theo, 'o--', color=st.IDAred, label='Theory: (h - k)/h for k < h, 0 otherwise')
    ax.axvline(h - 0.5, color=st.Forest, ls=':', label=f'gap = h = {h}')
    ax.set_xlabel('Distance k between forecast origins')
    ax.set_ylabel('Correlation of h-step errors')
    ax.set_title(f'Simulation: random walk, naive forecast, h = {h}')
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch1_sem_primer_overlap')
    return {'h': h, 'corr1': emp[1], 'theo1': float(theo[1]), 'corr_h': emp[h], 'var_ratio': float(e.var() / eps.var())}


if __name__ == '__main__':
    st.apply()
    out = {'losses': primer_losses(), 'holdout': primer_holdout(), 'overlap': primer_overlap()}
    json.dump(out, open(os.path.join(HERE, 'sem1_primer.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))
