"""
intermittent.py -- Chapter 14 (AITS): intermittent demand on M5 (Walmart store CA_1, department FOODS_3)
=======================================================================================================
823 products, daily unit sales, origin d_1941 (22 May 2016), the 28 days of the M5 evaluation period (d_1942 -
d_1969). History of a product: from its first sale.
  * classes  -- Syntetos, Boylan and Croston (2005): average inter-demand interval ADI and squared coefficient of
                variation of the non-zero sizes CV^2; cut-offs 1.32 and 0.49 (smooth, erratic, intermittent, lumpy).
  * point    -- zero forecast, moving average of 28 days, seasonal naive (7 days), SES, Croston (1972), SBA (Syntetos
                and Boylan 2005), TSB (Teunter, Syntetos and Babai 2011), all with smoothing constant 0.1; the
                foundation models (median and mean of the nine deciles); DeepAR with the negative binomial output
                (Chapter 6, mean of 200 paths). Scores: MAE, MASE, RMSSE (the M5 accuracy scale).
  * probabilistic -- count distributions: Poisson and negative binomial around the TSB rate, per-product negative
                binomial and zero-inflated negative binomial fitted by maximum likelihood on the last 364 days; the
                quantile forecasts of the foundation models and DeepAR. Scores: scaled pinball loss at the deciles,
                log score of the count distributions.
  * newsvendor -- daily order of each product = the tau-quantile forecast (critical fractile tau = c_u / (c_u + c_o)),
                integer orders; cost in US dollars with c_u = tau p, c_o = (1 - tau) p (p: the sell price).
Reads Quantlets/Ch_14/cache/m5_*.npz (ch14_run.py) and Quantlets/Ch_06/cache/ch6_m5.npz (DeepAR, Chapter 6).
Output: charts/aits_ch14_m5_*.pdf/.png, Quantlets/Ch_14/ch14_numbers.json (key 'm5')
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys
import time

import numpy as np
from scipy import optimize, special, stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, HERE)
import aits_style as st                                            # noqa: E402
from ch14_data import m5_sales, m5_prices, M5_END, M5_H            # noqa: E402

OUT = os.path.join(HERE, 'ch14_numbers.json')
CACHE = os.path.join(HERE, 'cache')
DECILES = np.round(np.arange(1, 10) / 10, 1)
M5_LEVELS = np.array([0.005, 0.025, 0.165, 0.25, 0.5, 0.75, 0.835, 0.975, 0.995])   # Chapter 6 DeepAR quantiles
ALPHA = 0.1
FIT_DAYS = 364
CLASSES = ['Smooth', 'Erratic', 'Intermittent', 'Lumpy']
FMS = {'chronos2': 'Chronos-2', 'c3_base': 'Chronos-3 base', 'timesfm3': 'TimesFM-3', 'tirex2': 'TiRex-2'}
CCOL = {'Smooth': st.Forest, 'Erratic': st.Amber, 'Intermittent': st.MainBlue, 'Lumpy': st.IDAred}


# =============================================================================
# CLASSIFICATION AND METHODS
# =============================================================================
def history(y):
    """Sales from the first non-zero day (the product is listed from then on)."""
    nz = np.flatnonzero(y > 0)
    return y[nz[0]:] if len(nz) else y[-28:]


def sbc_class(y):
    """ADI, CV^2 and the class of Syntetos, Boylan and Croston (2005)."""
    nz = np.flatnonzero(y > 0)
    if len(nz) < 2:
        return np.inf, 0.0, 'Lumpy'
    adi = len(y) / len(nz)
    z = y[nz]
    cv2 = float(z.var() / z.mean() ** 2)
    cls = ('Smooth' if cv2 < 0.49 else 'Erratic') if adi < 1.32 else ('Intermittent' if cv2 < 0.49 else 'Lumpy')
    return adi, cv2, cls


def ses(y, a=ALPHA):
    s = y[0]
    for v in y[1:]:
        s = a * v + (1 - a) * s
    return s


def croston(y, a=ALPHA, variant='croston'):
    """Croston (1972): smoothed size z and smoothed interval p, updated only after a demand; forecast z / p.
    SBA (Syntetos and Boylan 2005): (1 - a / 2) z / p."""
    nz = np.flatnonzero(y > 0)
    if len(nz) == 0:
        return 0.0
    z, p, last = y[nz[0]], nz[0] + 1.0, nz[0]
    for t in nz[1:]:
        z = a * y[t] + (1 - a) * z
        p = a * (t - last) + (1 - a) * p
        last = t
    f = z / p
    return (1 - a / 2) * f if variant == 'sba' else f


def tsb(y, a=ALPHA, b=ALPHA):
    """Teunter, Syntetos and Babai (2011): demand probability d updated every period, size z after a demand;
    forecast d z."""
    nz = np.flatnonzero(y > 0)
    if len(nz) == 0:
        return 0.0, 0.0
    d, z = (y > 0).mean(), y[nz].mean()
    for v in y:
        d = b * float(v > 0) + (1 - b) * d
        if v > 0:
            z = a * v + (1 - a) * z
    return d * z, d


def nb_moments(y):
    """Negative binomial (mean mu, size k) by the method of moments; Poisson if not over-dispersed."""
    mu, v = y.mean(), y.var()
    k = mu ** 2 / (v - mu) if v > mu + 1e-9 else np.inf
    return mu, k


def nb_logpmf(x, mu, k):
    if not np.isfinite(k):
        return stats.poisson.logpmf(x, mu)
    p = k / (k + mu)
    return stats.nbinom.logpmf(x, k, p)


def zinb_fit(y):
    """Zero-inflated negative binomial by maximum likelihood: P(0) = pi + (1 - pi) NB(0), P(x) = (1 - pi) NB(x)."""
    y = np.asarray(y, float)
    mu0 = max(y.mean(), 1e-3)

    def nll(th):
        pi, mu, k = special.expit(th[0]), np.exp(th[1]), np.exp(th[2])
        l0 = np.log(pi + (1 - pi) * np.exp(stats.nbinom.logpmf(0, k, k / (k + mu))) + 1e-300)
        lp = np.log1p(-pi) + stats.nbinom.logpmf(y, k, k / (k + mu))
        return -np.where(y == 0, l0, lp).sum()
    r = optimize.minimize(nll, [0.0, np.log(mu0), 0.0], method='Nelder-Mead', options={'maxiter': 600})
    return special.expit(r.x[0]), np.exp(r.x[1]), np.exp(r.x[2])


def zinb_ppf(q, pi, mu, k):
    """Quantile of the zero-inflated negative binomial."""
    qq = np.clip((q - pi) / (1 - pi), 0, 1)
    return np.where(q <= pi, 0.0, stats.nbinom.ppf(qq, k, k / (k + mu)))


def zinb_logpmf(x, pi, mu, k):
    l = np.log1p(-pi) + stats.nbinom.logpmf(x, k, k / (k + mu))
    l0 = np.log(pi + (1 - pi) * np.exp(stats.nbinom.logpmf(0, k, k / (k + mu))))
    return np.where(x == 0, l0, l)


def interp_q(Q, have, want):
    """Quantiles at the levels `want`, linear in the level between the available levels."""
    out = np.empty(Q.shape[:-1] + (len(want),))
    for j, t in enumerate(want):
        i = int(np.clip(np.searchsorted(have, t) - 1, 0, len(have) - 2))
        w = (t - have[i]) / (have[i + 1] - have[i])
        out[..., j] = (1 - w) * Q[..., i] + w * Q[..., i + 1]
    return out


# =============================================================================
# FORECASTS
# =============================================================================
def all_forecasts():
    Y = m5_sales()
    n = Y.shape[0]
    tr, te = Y[:, :M5_END], Y[:, M5_END:M5_END + M5_H]
    pt, Q, secs = {}, {}, {}
    hist = [history(tr[i]) for i in range(n)]
    t0 = time.time()
    pt['Zero'] = np.zeros(n)
    pt['Moving average (28 days)'] = np.array([h[-28:].mean() for h in hist])
    pt['SES'] = np.array([ses(h) for h in hist])
    secs['SES'] = time.time() - t0
    t0 = time.time()
    pt['Croston'] = np.array([croston(h) for h in hist])
    secs['Croston'] = time.time() - t0
    t0 = time.time()
    pt['SBA'] = np.array([croston(h, variant='sba') for h in hist])
    secs['SBA'] = time.time() - t0
    t0 = time.time()
    tb = np.array([tsb(h) for h in hist])
    pt['TSB'] = tb[:, 0]
    secs['TSB'] = time.time() - t0
    P = {k: np.repeat(v[:, None], M5_H, 1) for k, v in pt.items()}
    P['Seasonal naive (7 days)'] = np.tile(tr[:, -7:], (1, 4))
    # count distributions around the TSB rate and fitted per product on the last 364 days
    lam = np.maximum(pt['TSB'], 1e-6)
    Q['TSB + Poisson'] = np.repeat(stats.poisson.ppf(DECILES[None, :], lam[:, None])[:, None, :], M5_H, 1)
    nb = [nb_moments(h[-FIT_DAYS:]) for h in hist]
    kk = np.array([k for _, k in nb])
    Q['TSB + NB'] = np.repeat(np.stack([stats.nbinom.ppf(DECILES, kk[i], kk[i] / (kk[i] + lam[i]))
                                        if np.isfinite(kk[i]) else stats.poisson.ppf(DECILES, lam[i])
                                        for i in range(n)])[:, None, :], M5_H, 1)
    t0 = time.time()
    zp = np.array([zinb_fit(h[-FIT_DAYS:]) for h in hist])
    secs['ZINB'] = time.time() - t0
    Q['ZINB'] = np.repeat(np.stack([zinb_ppf(DECILES, *zp[i]) for i in range(n)])[:, None, :], M5_H, 1)
    # log scores on the 28 test days (static distributions)
    logs = {'Poisson (TSB rate)': stats.poisson.logpmf(te, lam[:, None]),
            'NB (TSB rate)': np.stack([nb_logpmf(te[i], lam[i], kk[i]) for i in range(n)]),
            'NB (ML, 364 days)': np.stack([nb_logpmf(te[i], *nb_ml(hist[i][-FIT_DAYS:])) for i in range(n)]),
            'ZINB (ML, 364 days)': np.stack([zinb_logpmf(te[i], *zp[i]) for i in range(n)])}
    # foundation models and DeepAR
    for k, nm in FMS.items():
        p = os.path.join(CACHE, f'm5_{k}.npz')
        if os.path.exists(p):
            z = np.load(p)
            Qk = np.maximum(z['Q'], 0)
            Q[nm] = Qk
            P[nm + ' (median)'] = Qk[..., 4]
            P[nm + ' (mean)'] = Qk.mean(-1)
            secs[nm] = float(z['secs'])
    z6 = np.load(os.path.join(ROOT, 'Quantlets', 'Ch_06', 'cache', 'ch6_m5.npz'))
    Q['DeepAR (NB output)'] = interp_q(z6['Q'], M5_LEVELS, DECILES)
    P['DeepAR (NB output, mean)'] = z6['mean']
    P['DeepAR (NB output, median)'] = z6['Q'][..., 4]
    secs['DeepAR (NB output)'] = float(z6['secs'])
    return Y, tr, te, hist, P, Q, logs, secs, zp


def nb_ml(y):
    """Negative binomial by maximum likelihood (mean mu, size k); Poisson if the likelihood prefers k -> infinity."""
    y = np.asarray(y, float)
    mu = max(y.mean(), 1e-3)

    def nll(lk):
        k = np.exp(lk)
        return -stats.nbinom.logpmf(y, k, k / (k + mu)).sum()
    r = optimize.minimize_scalar(nll, bounds=(-6, 8), method='bounded')
    k = np.exp(r.x)
    return (mu, k) if r.x < 7.9 else (mu, np.inf)


# =============================================================================
# SCORES
# =============================================================================
def scales(hist):
    """MASE scale: in-sample mean |y_t - y_{t-1}|; RMSSE scale: in-sample mean (y_t - y_{t-1})^2 (M5)."""
    a = np.array([np.abs(np.diff(h)).mean() for h in hist])
    b = np.array([(np.diff(h) ** 2).mean() for h in hist])
    return np.maximum(a, 1e-9), np.maximum(b, 1e-9)


def pinball(y, q, t):
    u = y - q
    return np.maximum(t * u, (t - 1) * u)


def comp_m5(N):
    Y, tr, te, hist, P, Q, logs, secs, zp = all_forecasts()
    n = Y.shape[0]
    cls = [sbc_class(h) for h in hist]
    lab = np.array([c[2] for c in cls])
    adi = np.array([c[0] for c in cls])
    cv2 = np.array([c[1] for c in cls])
    sa, sr = scales(hist)
    price = m5_prices()[:, M5_END:M5_END + M5_H]
    out = {'n': n, 'classes': {c: int((lab == c).sum()) for c in CLASSES},
           'share_zero_test': round(float((te == 0).mean()), 3),
           'share_zero_hist': round(float(np.mean([(h == 0).mean() for h in hist])), 3),
           'adi_median': round(float(np.median(adi[np.isfinite(adi)])), 2),
           'cv2_median': round(float(np.median(cv2)), 2)}
    pts = {}
    for k, F in P.items():
        e = te - F
        pts[k] = {'mae': float(np.abs(e).mean()),
                  'mase': float((np.abs(e).mean(1) / sa).mean()),
                  'rmsse': float(np.sqrt((e ** 2).mean(1) / sr).mean()),
                  'rmsse_cls': {c: float(np.sqrt((e[lab == c] ** 2).mean(1) / sr[lab == c]).mean()) for c in CLASSES},
                  'mase_cls': {c: float((np.abs(e[lab == c]).mean(1) / sa[lab == c]).mean()) for c in CLASSES},
                  'bias': float(e.mean())}
    out['point'] = {k: {kk: (round(v, 4) if not isinstance(v, dict) else {c: round(x, 4) for c, x in v.items()})
                        for kk, v in d.items()} for k, d in pts.items()}
    # probabilistic: scaled pinball at the deciles, coverage of the 10%-90% interval
    pq = {}
    for k, Qk in Q.items():
        L = np.stack([pinball(te, Qk[..., j], t) for j, t in enumerate(DECILES)], -1)    # n x H x 9
        pq[k] = {'spl': float((L.mean((1, 2)) / sa).mean()),
                 'spl_cls': {c: float((L[lab == c].mean((1, 2)) / sa[lab == c]).mean()) for c in CLASSES},
                 'cov80': float(((te >= Qk[..., 0]) & (te <= Qk[..., 8])).mean()),
                 'q50_zero': float((Qk[..., 4] < 0.5).mean())}
    out['prob'] = {k: {kk: (round(v, 4) if not isinstance(v, dict) else {c: round(x, 4) for c, x in v.items()})
                       for kk, v in d.items()} for k, d in pq.items()}
    out['logscore'] = {k: round(float(-v.mean()), 4) for k, v in logs.items()}
    out['logscore_cls'] = {k: {c: round(float(-v[lab == c].mean()), 4) for c in CLASSES} for k, v in logs.items()}
    out['zinb_pi_median'] = round(float(np.median(zp[:, 0])), 3)
    out['secs'] = {k: round(v, 3) for k, v in secs.items()}
    # newsvendor
    taus = [0.5, 0.6, 0.7, 0.8, 0.9]
    nv = {}
    for k, Qk in Q.items():
        nv[k] = {}
        for t in taus:
            q = np.ceil(interp_q(Qk, DECILES, [t])[..., 0] - 1e-9).clip(0)
            nv[k][str(t)] = float((price * pinball(te, q, t)).sum())
    out['newsvendor'] = {k: {t: round(v, 1) for t, v in d.items()} for k, d in nv.items()}
    out['nv_best'] = {str(t): min(nv, key=lambda k: nv[k][str(t)]) for t in taus}
    # newsvendor cost of point forecasts used as orders (rounded), for the contrast with MAE
    nvp = {}
    for k in ('Zero', 'TSB', 'Croston', 'Chronos-2 (median)', 'Chronos-2 (mean)'):
        if k in P:
            q = np.round(P[k]).clip(0)
            nvp[k] = {str(t): round(float((price * pinball(te, q, t)).sum()), 1) for t in taus}
    out['newsvendor_point'] = nvp
    out['revenue_test'] = round(float((price * te).sum()), 0)
    N['m5'] = out
    chart_classes(adi, cv2, lab)
    chart_point(pts)
    chart_prob(pq)
    chart_newsvendor(nv, taus)
    return out


# =============================================================================
# CHARTS
# =============================================================================
def chart_classes(adi, cv2, lab):
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    a = np.clip(adi, 1, 60)
    for c in CLASSES:
        m = lab == c
        ax.scatter(a[m], np.clip(cv2[m], 0.005, 10), s=10, color=CCOL[c], alpha=0.75,
                   label=f'{c} ({int(m.sum())})')
    ax.axvline(1.32, color=st.DarkText, ls='--', lw=1)
    ax.axhline(0.49, color=st.DarkText, ls='--', lw=1)
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlabel('Average inter-demand interval ADI (days, log scale)')
    ax.set_ylabel('$CV^2$ of non-zero sales (log scale)')
    st.legend_outside_bottom(ax, ncol=4, y=-0.2)
    st.save_fig('aits_ch14_m5_classes')


def chart_point(pts):
    base = ['Zero', 'Moving average (28 days)', 'Seasonal naive (7 days)', 'SES', 'Croston', 'SBA', 'TSB']
    nets = ['DeepAR (NB output)'] + [v for v in FMS.values() if v + ' (mean)' in pts]
    labels = base + [k.replace(' (NB output)', ' (NB)') for k in nets]

    def val(k, metric, which):
        if k in pts:
            return pts[k][metric]
        key = f'{k} ({which})' if k + f' ({which})' in pts else k.replace(')', f', {which})')
        return pts[key][metric]
    keys = base + nets
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
    y = np.arange(len(keys))[::-1]
    col = [st.Purple if k == 'Zero' else st.Teal if 'DeepAR' in k else st.MainBlue if k in nets else st.IDAred
           for k in keys]
    axs[0].barh(y, [val(k, 'mase', 'median') for k in keys], color=col)
    axs[1].barh(y, [val(k, 'rmsse', 'mean') for k in keys], color=col)
    axs[0].set_yticks(y, labels)
    axs[0].set_xlabel('MASE (networks: median forecast)')
    axs[1].set_xlabel('RMSSE (networks: mean forecast)')
    h = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (st.Purple, st.IDAred, st.Teal, st.MainBlue)]
    fig.legend(h, ['Zero forecast', 'Statistical methods', 'DeepAR (Chapter 6)', 'Foundation models'],
               loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=4, frameon=False)
    plt.tight_layout()
    st.save_fig('aits_ch14_m5_point')


def chart_prob(pq):
    keys = ['TSB + Poisson', 'TSB + NB', 'ZINB', 'DeepAR (NB output)'] + [v for v in FMS.values() if v in pq]
    fig, ax = plt.subplots(figsize=(10, 4.4))
    x = np.arange(len(CLASSES))
    wd = 0.8 / len(keys)
    cols = [st.Amber, st.Orange, st.Crimson, st.Teal, st.MainBlue, st.Forest, st.Purple, st.IDAred]
    for j, k in enumerate(keys):
        ax.bar(x + (j - (len(keys) - 1) / 2) * wd, [pq[k]['spl_cls'][c] for c in CLASSES], wd, color=cols[j], label=k,
               hatch='///' if j < 3 else None, edgecolor='white' if j < 3 else None, lw=0)   # hatched: count models
    ax.set_xticks(x, CLASSES)
    ax.set_ylim(0.3, None)
    ax.set_ylabel('Scaled pinball loss,\nmean of the nine deciles')
    st.legend_outside_bottom(ax, ncol=4, y=-0.14)
    st.save_fig('aits_ch14_m5_prob')


def chart_newsvendor(nv, taus):
    keys = ['TSB + Poisson', 'TSB + NB', 'ZINB', 'DeepAR (NB output)'] + [v for v in FMS.values() if v in nv]
    cols = [st.Amber, st.Orange, st.Crimson, st.Teal, st.MainBlue, st.Forest, st.Purple, st.IDAred]
    fig, ax = plt.subplots(figsize=(10, 4.4))
    for j, k in enumerate(keys):
        ax.plot(taus, [nv[k][str(t)] / 1000 for t in taus], '--o' if j < 3 else '-o', ms=4, lw=1.5, color=cols[j],
                label=k)                                                  # dashed: count models
    ax.set_xticks(taus)
    ax.set_xlabel(r'Critical fractile $\tau = c_u / (c_u + c_o)$')
    ax.set_ylabel('Cost, 28 days\n(thousand USD)')
    st.legend_outside_bottom(ax, ncol=4, y=-0.2)
    st.save_fig('aits_ch14_m5_newsvendor')


def main():
    st.apply()
    N = json.load(open(OUT)) if os.path.exists(OUT) else {}
    comp_m5(N)
    json.dump(N, open(OUT, 'w'), indent=1, default=str)
    print(json.dumps(N['m5'], indent=1, default=str)[:7000])


if __name__ == '__main__':
    main()
