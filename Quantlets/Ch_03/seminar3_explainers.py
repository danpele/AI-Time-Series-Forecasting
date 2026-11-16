"""
seminar3_explainers.py -- explanatory charts of the Seminar 3 primer (AITS): simulations and formulas, clearly labelled
=======================================================================================================================
  * primer_boost  -- gradient boosting with regression stumps and squared loss on simulated data: the fit after 1, 10
                     and 100 rounds;
  * primer_extrap -- a simulated linear trend: a boosted tree ensemble (LightGBM) and a least-squares line fitted to the
                     first 100 points and extended for 40 more;
  * primer_tweedie -- the Tweedie loss -y mu^(1-p)/(1-p) + mu^(2-p)/(2-p) against the mean mu for an observed y = 0
                     and y = 3, three powers p (Jorgensen 1987).
Output: charts/aits_ch3_sem_primer_*.pdf/.png, Quantlets/Ch_03/sem3_primer.json (numbers of the primer, local)
Run:  python3 Quantlets/Ch_03/seminar3_explainers.py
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


def stump(x, r):
    """Least-squares stump of r on a sorted x: (threshold, left mean, right mean)."""
    cs, cs2, n = np.cumsum(r), np.cumsum(r ** 2), len(r)
    best = None
    for i in range(1, n):
        if x[i] == x[i - 1]:
            continue
        mL, mR = cs[i - 1] / i, (cs[-1] - cs[i - 1]) / (n - i)
        sse = cs2[-1] - i * mL ** 2 - (n - i) * mR ** 2
        if best is None or sse < best[0]:
            best = (sse, (x[i] + x[i - 1]) / 2, mL, mR)
    return best[1:]


def primer_boost(n=200, eta=0.3, rounds=(1, 10, 100)):
    """Squared-loss boosting with stumps on y = sin(x) + noise, x in [0, 2 pi]."""
    rng = np.random.default_rng(SEED)
    x = np.sort(rng.uniform(0, 2 * np.pi, n))
    y = np.sin(x) + rng.normal(0, 0.3, n)
    F = np.full(n, y.mean())
    fits, mse = {}, {}
    for m in range(1, max(rounds) + 1):
        s, a, b = stump(x, y - F)
        F = F + eta * np.where(x < s, a, b)
        if m in rounds:
            fits[m] = F.copy()
            mse[str(m)] = float(np.mean((y - F) ** 2))
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.scatter(x, y, s=8, color=st.LightBlue, label='Simulated data')
    ax.plot(x, np.sin(x), color=st.MainBlue, lw=1.2, ls='--', label='True mean sin(x)')
    for m, c in zip(rounds, [st.Amber, st.Forest, st.IDAred]):
        ax.step(x, fits[m], where='mid', color=c, lw=1.6, label=f'After {m} round' + ('s' if m > 1 else ''))
    ax.set_xlabel('x')
    ax.set_ylabel('y')
    st.legend_outside_bottom(ax, ncol=5)
    plt.tight_layout()
    save('aits_ch3_sem_primer_boost')
    return {'eta': eta, 'mse': mse, 'mse0': float(np.mean((y - y.mean()) ** 2)), 'noise_var': 0.09, 'n': n}


def primer_extrap(n=100, H=40):
    """y_t = 0.5 t + noise, t = 1..n; LightGBM (lags not used: the feature is t) and a line, extended to n + H."""
    import lightgbm as lgb
    rng = np.random.default_rng(SEED)
    t = np.arange(1, n + 1, dtype=float)
    y = 0.5 * t + rng.normal(0, 2, n)
    tf = np.arange(1, n + H + 1, dtype=float)
    m = lgb.LGBMRegressor(n_estimators=200, learning_rate=0.1, num_leaves=8, min_child_samples=5, verbose=-1,
                          random_state=SEED).fit(t[:, None], y)
    ft = m.predict(tf[:, None])
    b = np.polyfit(t, y, 1)
    fl = np.polyval(b, tf)
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.scatter(t, y, s=8, color=st.LightBlue, label='Simulated training data')
    ax.plot(tf, 0.5 * tf, color=st.MainBlue, lw=1.2, ls='--', label='True mean 0.5 t')
    ax.plot(tf, ft, color=st.IDAred, lw=1.6, label='LightGBM on t')
    ax.plot(tf, fl, color=st.Forest, lw=1.4, label='Least-squares line')
    ax.axvline(n + 0.5, color=st.Amber, ls=':', lw=1.2)
    ax.set_xlabel('t')
    ax.set_ylabel('y')
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch3_sem_primer_extrap')
    return {'n': n, 'H': H, 'tree_last': float(ft[-1]), 'tree_n': float(ft[n - 1]), 'line_last': float(fl[-1]),
            'true_last': float(0.5 * tf[-1]), 'ymax': float(y.max())}


def tweedie(y, mu, p):
    return -y * mu ** (1 - p) / (1 - p) + mu ** (2 - p) / (2 - p)


def primer_tweedie(ps=(1.1, 1.5, 1.9), ys=(0.0, 3.0)):
    mu = np.linspace(0.05, 8, 400)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.3))
    out = {}
    for ax, yv in zip(axs, ys):
        for p, c in zip(ps, [st.MainBlue, st.Forest, st.IDAred]):
            L = tweedie(yv, mu, p)
            L = L - L.min()
            ax.plot(mu, L, color=c, lw=1.5, label=f'Tweedie, p = {p}')
            out[f'{yv:g}_{p}'] = float(mu[np.argmin(tweedie(yv, mu, p))])
        ax.plot(mu, 0.5 * (yv - mu) ** 2, color=st.Amber, lw=1.3, ls='--', label='Squared loss / 2')
        ax.set_ylim(0, 6)
        ax.set_xlabel(r'Predicted mean $\mu$')
        ax.set_title(f'Observed y = {yv:g}', fontsize=12)
    axs[0].set_ylabel('Loss minus its minimum')
    h, l = axs[0].get_legend_handles_labels()
    st.fig_legend_bottom(fig, h, l, ncol=4, y=-0.06)
    plt.tight_layout()
    save('aits_ch3_sem_primer_tweedie')
    return out


if __name__ == '__main__':
    st.apply()
    out = {'boost': primer_boost(), 'extrap': primer_extrap(), 'tweedie': primer_tweedie()}
    json.dump(out, open(os.path.join(HERE, 'sem3_primer.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))
