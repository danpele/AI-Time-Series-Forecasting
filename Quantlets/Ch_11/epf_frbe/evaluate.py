"""Scores of the FR+BE experiment: selection on 2015, test on 2016 (see run_epf.py for the design)."""
import glob
import json
import os
import sys
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_epf as R  # noqa: E402

FC = {}
for f in sorted(glob.glob(os.path.join(R.OUT, '*.npz'))):
    z = np.load(f, allow_pickle=True)
    if 'F' not in z or z['F'].shape[0] != len(R.ORIG):      # other files of the folder (e.g. ch1_crosslearning.npz)
        continue
    FC[os.path.basename(f)[:-4]] = (z['F'], z['Q'] if 'Q' in z else None)

days = pd.DatetimeIndex(R.DAYS[R.ORIG])
Y = np.stack([np.stack([R.P[m][d] for m in R.MARKETS]) for d in R.ORIG])     # (731, 2, 24)
sel = np.asarray(days.year == 2015)
tst = np.asarray(days.year == 2016)


def mae(F, mask, j=None):
    e = np.abs(F[mask] - Y[mask])
    return float(np.nanmean(e if j is None else e[:, j]))


def dm_lago(F1, F2, mask):
    """Multivariate DM of Lago et al. (2021): d_t = ||e1_t||_1 - ||e2_t||_1 over the 24 hours of day t.
    One-sided p-value of H1: model 2 more accurate than model 1."""
    d = np.abs(F1[mask] - Y[mask]).sum(axis=(1, 2)) - np.abs(F2[mask] - Y[mask]).sum(axis=(1, 2))
    T = len(d)
    stat = d.mean() / (d.std(ddof=0) / np.sqrt(T))
    return float(stat), float(1 - stats.norm.cdf(stat))


res = {'selection_2015': {}, 'choice': {}, 'test_2016': {}}

# ---- choices on 2015
for fam in ('Chronos-2', 'Chronos-3-base', 'TimesFM-2.5', 'TiRex'):
    for v in ('sep', 'joint'):
        cand = {L: FC[f'{fam}-{L}_{v}'][0] for L in R.CTX if f'{fam}-{L}_{v}' in FC}
        if not cand:
            continue
        s = {L: mae(F, sel) for L, F in cand.items()}
        res['selection_2015'][f'{fam}_{v}'] = s
        res['choice'][f'{fam}_{v}'] = int(min(s, key=s.get))
for w in ('30d', '1y'):
    for v in ('sep', 'joint'):
        a, b = f'LGBM-{w}_{v}', f'LGBM-{w}-lags_{v}'
        if a in FC and b in FC:
            s = {'no lags': mae(FC[a][0], sel), 'lags': mae(FC[b][0], sel)}
            res['selection_2015'][f'LGBM-{w}_{v}'] = s
            res['choice'][f'LGBM-{w}_{v}'] = b if s['lags'] < s['no lags'] else a

# ---- final models (chosen on 2015)
final = {}
for v in ('sep', 'joint'):
    for fam in ('Chronos-2', 'Chronos-3-base', 'TimesFM-2.5', 'TiRex'):
        k = f'{fam}_{v}'
        if k in res['choice']:
            final[f'{fam} ({v})'] = FC[f"{fam}-{res['choice'][k]}_{v}"]
    for w in ('30d', '1y'):
        k = f'LGBM-{w}_{v}'
        if k in res['choice']:
            final[f'LightGBM {w} ({v})'] = FC[res['choice'][k]]
    if f'LEAR_{v}' in FC:
        final[f'LEAR ({v})'] = FC[f'LEAR_{v}']
final['SNaive (sep)'] = FC['SNaive_sep']

tab = []
for name, (F, Q) in final.items():
    row = {'model': name, 'MAE': mae(F, tst), 'MAE FR': mae(F, tst, 0), 'MAE BE': mae(F, tst, 1),
           'RMSE': float(np.sqrt(np.nanmean((F[tst] - Y[tst]) ** 2)))}
    if Q is not None:
        lo, hi = Q[tst][..., 0], Q[tst][..., 2]
        row['cover80'] = float(np.mean((Y[tst] >= lo) & (Y[tst] <= hi)))
    tab.append(row)
tab = pd.DataFrame(tab).sort_values('MAE').reset_index(drop=True)
best = tab.model[0]
lear = {v: final[f'LEAR ({v})'][0] for v in ('sep', 'joint') if f'LEAR ({v})' in final}


def ref(m):
    """LEAR in the same version (separate or joint); LEAR separate for the models with one version only."""
    v = m.split('(')[1][:-1]
    return lear.get(v, lear.get('sep'))


has_lear = 'sep' in lear
tab['vs LEAR %'] = [100 * (r.MAE / mae(ref(r.model), tst) - 1) if has_lear else np.nan for r in tab.itertuples()]
tab['p (best better)'] = [np.nan if m == best else dm_lago(final[m][0], final[best][0], tst)[1] for m in tab.model]
tab['p (better than LEAR)'] = [np.nan if not has_lear or m.startswith('LEAR') else dm_lago(ref(m), final[m][0], tst)[1]
                               for m in tab.model]
tab['p (LEAR better)'] = [np.nan if not has_lear or m.startswith('LEAR') else dm_lago(final[m][0], ref(m), tst)[1]
                          for m in tab.model]
res['test_2016']['table'] = tab.round(4).to_dict(orient='records')

# ---- joint vs separate
js = []
for name in final:
    if name.endswith('(joint)'):
        s = name.replace('(joint)', '(sep)')
        if s in final:
            for j, m in enumerate(R.MARKETS):
                Fs, Fj = final[s][0], final[name][0]
                ch = 100 * (mae(Fj, tst, j) / mae(Fs, tst, j) - 1)
                d = np.abs(Fs[tst][:, j] - Y[tst][:, j]).sum(1) - np.abs(Fj[tst][:, j] - Y[tst][:, j]).sum(1)
                st = d.mean() / (d.std() / np.sqrt(len(d)))
                js.append({'model': name.split(' (')[0], 'market': m, 'change %': round(ch, 2),
                           'p two-sided': round(float(2 * (1 - stats.norm.cdf(abs(st)))), 4)})
res['test_2016']['joint_vs_sep'] = js

# ---- all context lengths on the test year (reported, not used for the choice)
res['test_2016']['all_runs_MAE'] = {k: round(mae(F, tst), 3) for k, (F, _) in FC.items() if not np.isnan(F[tst]).all()}

# ---- monthly MAE and share of Q4
mon = {}
for name, (F, _) in final.items():
    e = np.abs(F - Y).mean(axis=(1, 2))
    s = pd.Series(e[tst], index=days[tst]).groupby(days[tst].month).mean()
    mon[name] = s.round(3).to_dict()
    res.setdefault('q4_share', {})[name] = float(e[tst][days[tst].month >= 10].sum() / e[tst].sum())
res['test_2016']['monthly_MAE'] = mon

# ---- day with the largest FR-BE gap
gap = np.abs(Y[tst][:, 0] - Y[tst][:, 1]).mean(1)
k = int(np.argmax(gap))
res['test_2016']['largest_gap_day'] = {'date': str(days[tst][k].date()), 'mean_gap': float(gap[k]),
                                       'BE_max': float(Y[tst][k, 1].max()), 'FR_max': float(Y[tst][k, 0].max()),
                                       'MAE_BE': {n: float(np.abs(F[tst][k, 1] - Y[tst][k, 1]).mean()) for n, (F, _) in final.items()}}
res['equal_price_share_2016'] = float(np.mean(np.isclose(Y[tst][:, 0], Y[tst][:, 1], atol=0.01)))
if 'LEAR_sep' in FC:
    m15 = sel & (days >= '2015-01-04')
    res['LEAR_sep_2015-01-04_2016-12-31'] = {m: mae(FC['LEAR_sep'][0], np.asarray(m15 | tst), j) for j, m in enumerate(R.MARKETS)}

json.dump(res, open(os.path.join(HERE, 'results.json'), 'w'), indent=1, default=float)
pd.set_option('display.width', 200)
print(json.dumps(res['choice'], indent=1))
print(tab.round(3).to_string())
print(pd.DataFrame(js).to_string())
print('Q4 share', {k: round(v, 3) for k, v in res['q4_share'].items()})
print(res['test_2016']['largest_gap_day'])
print('LEAR check', res.get('LEAR_sep_2015-01-04_2016-12-31'))
