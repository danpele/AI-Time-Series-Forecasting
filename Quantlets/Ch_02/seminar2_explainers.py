"""
seminar2_explainers.py -- explanatory charts of the Seminar 2 primer (AITS): formulas drawn, clearly labelled
==============================================================================================================
  * primer_ses_weights  -- the weights alpha (1 - alpha)^j that SES puts on past observations, for three alphas;
  * primer_damped       -- forecast functions of Holt's linear trend and of the damped trend for three phis;
  * primer_comb         -- error variance of the combination w e1 + (1 - w) e2 as a function of w, for three error
                           correlations (Bates and Granger 1969).
Output: charts/aits_ch2_sem_primer_*.pdf/.png, Quantlets/Ch_02/sem2_primer.json (numbers of the primer, local)
Run:  python3 Quantlets/Ch_02/seminar2_explainers.py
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


def save(name):
    st.check_no_grey(plt.gcf())
    st.save_fig(name)


def primer_ses_weights(alphas=(0.1, 0.3, 0.7), J=20):
    """Weights alpha (1 - alpha)^j of y_{t-j} in the SES level."""
    fig, ax = plt.subplots(figsize=(9, 3.6))
    j = np.arange(J)
    for a, c in zip(alphas, [st.MainBlue, st.Forest, st.IDAred]):
        ax.plot(j, a * (1 - a) ** j, color=c, marker='o', ms=3, label=f'alpha = {a}')
    ax.set_xlabel('Age of the observation j (periods before t)')
    ax.set_ylabel('Weight in the level')
    ax.set_xticks([0, 2, 4, 6, 8, 10, 12, 14, 16, 18])
    st.legend_outside_bottom(ax, ncol=3)
    plt.tight_layout()
    save('aits_ch2_sem_primer_ses')
    return {'alphas': list(alphas), 'w0': [a for a in alphas], 'w5': [a * (1 - a) ** 5 for a in alphas],
            'half_life': [float(np.log(0.5) / np.log(1 - a)) for a in alphas]}


def primer_damped(phis=(0.8, 0.9, 0.98), l0=100.0, b0=2.0, H=48):
    """Forecast functions l + (phi + ... + phi^h) b and the Holt line l + h b."""
    h = np.arange(1, H + 1)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(h, l0 + h * b0, color=st.IDAred, lw=1.6, label='Holt (phi = 1)')
    out = {}
    for p, c in zip(phis, [st.MainBlue, st.Forest, st.Orange]):
        f = l0 + b0 * np.cumsum(p ** h)
        ax.plot(h, f, color=c, lw=1.4, label=f'damped, phi = {p}')
        ax.axhline(l0 + b0 * p / (1 - p), color=c, lw=0.8, ls='--')
        out[str(p)] = {'h12': float(f[11]), 'h48': float(f[-1]), 'limit': float(l0 + b0 * p / (1 - p))}
    ax.set_xlabel('Horizon h')
    ax.set_ylabel('Forecast')
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch2_sem_primer_damped')
    return {'l0': l0, 'b0': b0, 'holt48': float(l0 + H * b0), **out}


def primer_comb(s1=1.0, s2=1.5, rhos=(0.0, 0.5, 0.8)):
    """Variance of w e1 + (1 - w) e2 against w."""
    w = np.linspace(-0.2, 1.4, 321)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    out = {}
    for r, c in zip(rhos, [st.MainBlue, st.Forest, st.IDAred]):
        v = w ** 2 * s1 ** 2 + (1 - w) ** 2 * s2 ** 2 + 2 * w * (1 - w) * r * s1 * s2
        ax.plot(w, v, color=c, lw=1.5, label=f'rho = {r}')
        ws = (s2 ** 2 - r * s1 * s2) / (s1 ** 2 + s2 ** 2 - 2 * r * s1 * s2)
        vs = ws ** 2 * s1 ** 2 + (1 - ws) ** 2 * s2 ** 2 + 2 * ws * (1 - ws) * r * s1 * s2
        ax.plot(ws, vs, 'o', color=c)
        out[str(r)] = {'w': float(ws), 'v': float(vs)}
    ax.axhline(s1 ** 2, color=st.DarkText, lw=0.8, ls='--', label='variance of the better forecast')
    ax.set_xlabel('Weight w of forecast 1')
    ax.set_ylabel('Error variance of the combination')
    ax.set_ylim(0, 3)
    st.legend_outside_bottom(ax, ncol=4)
    plt.tight_layout()
    save('aits_ch2_sem_primer_comb')
    return {'s1': s1, 's2': s2, **out}


if __name__ == '__main__':
    st.apply()
    out = {'ses': primer_ses_weights(), 'damped': primer_damped(), 'comb': primer_comb()}
    json.dump(out, open(os.path.join(HERE, 'sem2_primer.json'), 'w'), indent=1)
    print('written sem2_primer.json')
