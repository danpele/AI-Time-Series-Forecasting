// Chapter 3 interactive page (machine learning for forecasting: global models, features and gradient boosting): one block
// per data chart of the lecture, computed in the browser from interactive/ch3_data.js (Quantlets/Ch_03/export_interactive.py).
(function () {
'use strict';
const D = window.CH3_DATA, T = window.CH3_TEXT;
const { mean, median, nf, $, AX, layout, plot, out, solve, Player, range, vline, hline } = window.AITSI;

// ---------------------------------------------------------------- colours of generate_all_charts.py / aits_style.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44', light: '#7EA6E0' };
const lay = extra => { const t = extra && extra.xaxis && extra.xaxis.title && extra.xaxis.title.text;
  return layout(Object.assign({ legend: { orientation: 'h', x: 0, xanchor: 'left', y: t ? -0.3 : -0.14, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } },
    margin: { l: 60, r: 14, t: 14, b: 44 } }, extra)); };
const sum = a => a.reduce((s, v) => s + v, 0);
const g3 = x => String(+(+x).toPrecision(3));                        // Python's format '.3g'

// ---------------------------------------------------------------- day-ahead errors on the load (strategies, ablation)
const LD = D.load, ND = LD.days.length;
const DSEL = ['all forecast days', 'Monday to Friday', 'Saturday and Sunday', 'forecast days in 2025', 'forecast days in 2026'];
const inSel = (s, i) => { const x = new Date(LD.days[i] + 'T00:00:00Z'), w = (x.getUTCDay() + 6) % 7, y = x.getUTCFullYear();
  return s === 0 || (s === 1 && w < 5) || (s === 2 && w >= 5) || (s === 3 && y === 2025) || (s === 4 && y === 2026); };
// err in 0.1 MW, 24 target hours per forecast day; scale (MASE) in 0.01 MW per forecast day
function dayScores(err, days) {
  const dm = days.map(i => mean(err.slice(24 * i, 24 * i + 24)) / 10);
  return { mae: mean(dm), mase: mean(dm.map((v, j) => v / (LD.scale[days[j]] / 100))),
    hour: range(0, 23, 1).map(h => mean(days.map(i => err[24 * i + h] / 10))) };
}
function strategies(s) {
  const days = range(0, ND - 1, 1).filter(i => inSel(s, i)), S = LD.strat;
  const R = Object.fromEntries(S.names.map(nm => [nm, dayScores(S.err[nm], days)]));
  return { days, R, better: R['Pooled direct'].hour.filter((v, h) => v < R.Direct.hour[h]).length };
}
const SCOL = { Recursive: K.orange, Direct: K.green, 'Pooled direct': K.red, 'Seasonal naive (168)': K.blue };
function drawStrategies() {
  const s = +$('st-d').value, r = strategies(s), hrs = range(0, 23, 1);
  const tr = LD.strat.names.map(nm => ({ x: hrs, y: r.R[nm].hour, name: nm === 'Seasonal naive (168)' ? nm : 'LightGBM, ' + nm.toLowerCase(),
    mode: 'lines+markers', marker: { size: 4 }, line: { color: SCOL[nm], width: 1.8 }, hovertemplate: '%{x}:00: %{y:.0f} MW<extra></extra>' }));
  tr.push({ x: [0, 23], y: [LD.mimo, LD.mimo], name: 'Linear MIMO of Chapter 1', mode: 'lines', line: { color: K.purple, width: 1.5, dash: 'dash' } });
  plot('st-c', tr, lay({ xaxis: AX('Hour of the forecast day', { tickvals: [0, 3, 6, 9, 12, 15, 18, 21, 23] }), yaxis: AX('MAE (MW)') }));
  const R = r.R;
  out('st-out', T.strategies(DSEL[s], { n: r.days.length, rec: nf(R.Recursive.mae, 0), dir: nf(R.Direct.mae, 0), pool: nf(R['Pooled direct'].mae, 0),
    sn: nf(R['Seasonal naive (168)'].mae, 0), mase: ['Recursive', 'Direct', 'Pooled direct', 'Seasonal naive (168)'].map(k => nf(R[k].mase, 3)),
    h0: nf(R.Recursive.hour[0], 0), h12: nf(R.Recursive.hour[12], 0), better: r.better, mimo: nf(LD.mimo, 0),
    gain: nf(100 * (1 - R.Recursive.mae / LD.mimo), 1), all: s === 0 }));
}

// ---------------------------------------------------------------- feature ablation
const FSEL = ['all forecast days', 'forecast days in 2025', 'forecast days in 2026'];
function ablation(s) {
  const yr = i => +LD.days[i].slice(0, 4), ok = i => s === 0 || (s === 1 && yr(i) === 2025) || (s === 2 && yr(i) === 2026);
  const all = range(0, ND - 1, 1).filter(ok), hol = all.filter(i => LD.hol[i]), ord = all.filter(i => !LD.hol[i]);
  const F = LD.feat, f = (nm, d) => mean(d.map(i => mean(F.err[nm].slice(24 * i, 24 * i + 24)) / 10));
  return { names: F.names, all: F.names.map(nm => f(nm, all)), hol: F.names.map(nm => f(nm, hol)), ord: F.names.map(nm => f(nm, ord)), nh: hol.length, n: all.length };
}
function drawFeatures() {
  const s = +$('fe-d').value, r = ablation(s);
  plot('fe-c', [
    { type: 'bar', x: r.names, y: r.ord, name: 'Ordinary days', marker: { color: K.blue }, text: r.ord.map(v => nf(v, 0)), textposition: 'outside', cliponaxis: false, textfont: { size: 10, color: K.navy } },
    { type: 'bar', x: r.names, y: r.hol, name: 'Public holidays', marker: { color: K.red }, text: r.hol.map(v => nf(v, 0)), textposition: 'outside', cliponaxis: false, textfont: { size: 10, color: K.navy } }
  ], lay({ barmode: 'group', xaxis: AX(''), yaxis: AX('MAE (MW)', { range: [0, 1.15 * Math.max(...r.hol, ...r.ord)] }) }));
  const i = k => r.names.indexOf(k);
  out('fe-out', T.features(FSEL[s], { n: r.n, nh: r.nh, all: r.all.map(v => nf(v, 0)), hol: r.hol.map(v => nf(v, 0)),
    best: r.names[r.all.indexOf(Math.min(...r.all))], h0: nf(r.hol[i('+ calendar')], 0), h1: nf(r.hol[i('+ holidays')], 0) }));
}

// ---------------------------------------------------------------- annual Fourier terms
const FO = D.fourier;
function fourierFit(Kp) {
  const X = FO.doy.map(t => { const a = 2 * Math.PI * t / 365.25, r = [1]; for (let k = 1; k <= Kp; k++) r.push(Math.sin(k * a), Math.cos(k * a)); return r; });
  const p = X[0].length, A = range(0, p - 1, 1).map(i => range(0, p - 1, 1).map(j => sum(X.map(r => r[i] * r[j])))), b = range(0, p - 1, 1).map(i => sum(X.map((r, n) => r[i] * FO.y[n])));
  const c = solve(A, b), fit = X.map(r => sum(r.map((v, j) => v * c[j]))), my = mean(FO.y);
  return { fit, r2: 1 - sum(FO.y.map((v, n) => (v - fit[n]) ** 2)) / sum(FO.y.map(v => (v - my) ** 2)) };
}
function drawFourier() {
  const k = +$('fo-k').value, A = fourierFit(1), B = fourierFit(2), C = fourierFit(k);
  $('fo-k-v').textContent = k;
  plot('fo-c', [
    { x: FO.dates, y: FO.y, name: 'Daily mean load', mode: 'lines', line: { color: K.light, width: 1 } },
    { x: FO.dates, y: A.fit, name: `K = 1 pair (R² = ${nf(A.r2, 2)})`, mode: 'lines', line: { color: K.amber, width: 2 } },
    { x: FO.dates, y: B.fit, name: `K = 2 pairs (R² = ${nf(B.r2, 2)})`, mode: 'lines', line: { color: K.red, width: 2 } },
    { x: FO.dates, y: C.fit, name: `K = ${k} pairs (R² = ${nf(C.r2, 2)})`, mode: 'lines', line: { color: K.blue, width: 2 } }
  ], lay({ xaxis: AX('', { type: 'date', tickformat: '%Y-%m', dtick: 'M6' }), yaxis: AX('Load (GW)') }));
  out('fo-out', T.fourier(k, { r1: nf(A.r2, 2), r2: nf(B.r2, 2), rk: nf(C.r2, 2), n: FO.y.length, par: 2 * k + 1 }));
}

// ---------------------------------------------------------------- trees do not extrapolate (CPI)
const EX = D.extrap;
function drawExtrap() {
  const h = +$('ex-h').value, te = EX.test.slice(0, h), yv = Object.fromEntries(EX.dates.map((d, i) => [d, EX.y[i]]));
  $('ex-h-v').textContent = h;
  plot('ex-c', [
    { x: EX.dates, y: EX.y, name: 'US consumer price index (CPIAUCSL)', mode: 'lines', line: { color: K.blue, width: 1.6 } },
    { x: te, y: EX.level.slice(0, h), name: 'LightGBM on the level', mode: 'lines', line: { color: K.red, width: 2 } },
    { x: te, y: EX.diff.slice(0, h), name: 'LightGBM on the log differences', mode: 'lines', line: { color: K.green, width: 2 } },
    { x: [EX.dates[0], EX.dates[EX.dates.length - 1]], y: [EX.max_train, EX.max_train], name: 'Largest training value', mode: 'lines', line: { color: K.amber, width: 1.2, dash: 'dash' } }
  ], lay({ shapes: [{ type: 'line', xref: 'x', yref: 'paper', x0: EX.train_end, x1: EX.train_end, y0: 0, y1: 1, line: { color: K.amber, width: 1, dash: 'dot' } }],
    xaxis: AX('', { type: 'date', tickformat: '%Y' }), yaxis: AX('Index (1982-1984 = 100)') }));
  const act = te.map(d => yv[d]), mae = f => mean(act.map((v, i) => Math.abs(v - f[i])));
  out('ex-out', T.extrap(h, { last: te[h - 1], act: nf(act[h - 1], 1), lv: nf(EX.level[h - 1], 1), df: nf(EX.diff[h - 1], 1), maeL: nf(mae(EX.level), 2),
    maeD: nf(mae(EX.diff), 2), max: nf(EX.max_train, 1), lvMax: nf(Math.max(...EX.level.slice(0, h)), 1) }));
}

// ---------------------------------------------------------------- boosting rounds
const BO = D.boost, DOW = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const dist = r => 1000 * mean(BO.profile.map((v, i) => Math.abs(v - BO.fits[r - 1][i])));
function drawBoostSteps() {
  const r = +$('bs-r').value, x = range(0, 167, 1);
  $('bs-r-v').textContent = r;
  const step = (rr, c) => ({ x, y: BO.fits[rr - 1], name: `After ${rr} round${rr > 1 ? 's' : ''}`, mode: 'lines', line: { color: c, width: 1.8, shape: 'hvh' } });
  plot('bs-c', [{ x, y: BO.profile, name: 'Mean load by hour of the week, 2024', mode: 'lines', line: { color: K.blue, width: 1.6 } },
    step(1, K.amber), step(10, K.green), step(r, K.red)],
  lay({ xaxis: AX('', { tickvals: range(0, 144, 24), ticktext: DOW }), yaxis: AX('Load (GW)') }));
  out('bs-out', T.boostSteps(r, { d1: nf(dist(1), 0), d10: nf(dist(10), 0), dr: nf(dist(r), 0), f0: nf(BO.F0, 3) }));
}

// ---------------------------------------------------------------- validation curves
const LR = [['0.3', K.red], ['0.05', K.blue], ['0.01', K.green]];
function drawBoostCurve() {
  const n = +$('bc-n').value, x = range(1, 2000, 1);
  $('bc-n-v').textContent = n;
  const tr = [];
  LR.forEach(([lr, c]) => {
    const v = BO.curves[lr].valid, t = BO.curves[lr].train, m = Math.min(...v), at = v.indexOf(m);
    tr.push({ x, y: v, name: `Validation, learning rate ${lr}`, mode: 'lines', line: { color: c, width: 1.8 } },
      { x, y: t, name: `Training, learning rate ${lr}`, mode: 'lines', line: { color: c, width: 1.1, dash: 'dot' } },
      { x: [at + 1], y: [m], mode: 'markers', marker: { color: c, size: 7 }, showlegend: false, hovertemplate: `minimum %{y:.0f} MW after %{x} trees<extra></extra>` });
  });
  plot('bc-c', tr, lay({ shapes: [vline(n, K.navy, 'dash')], xaxis: AX('Number of trees (log scale)', { type: 'log', tickvals: [1, 10, 100, 1000, 2000], ticktext: ['1', '10', '100', '1000', '2000'] }),
    yaxis: AX('MAE (MW)', { range: [0, 1000] }) }));
  const r = LR.map(([lr]) => { const v = BO.curves[lr].valid.slice(0, n), m = Math.min(...v); return { lr, at: nf(v[n - 1], 0), tr: nf(BO.curves[lr].train[n - 1], 0), best: nf(m, 0), bi: v.indexOf(m) + 1 }; });
  out('bc-out', T.boostCurve(n, r, D.numbers.boosting));
}

// ---------------------------------------------------------------- global and local autoregressions on M4 Hourly
const MM = D.mmh, OR = MM.orders;
function drawMmh() {
  const L = OR[+$('mm-L').value], loc = OR.filter(o => MM.local_mase1[String(o)] !== undefined);
  $('mm-L-v').textContent = L;
  const panel = (id, key, ymax, bench) => {
    const tr = [{ x: OR, y: OR.map(o => MM[key][String(o)]), name: 'Global linear AR (one model, 414 series)', mode: 'lines+markers', marker: { size: 5 }, line: { color: K.red, width: 2 } },
      { x: loc, y: loc.map(o => MM['local_' + key][String(o)]), name: 'Local linear AR (one model per series)', mode: 'lines+markers', marker: { size: 5, symbol: 'square' }, line: { color: K.purple, width: 1.6 } }];
    if (bench) [['ETS', K.green, 'dash'], ['ARIMA', K.teal, 'dashdot'], ['Theta', K.blue, 'dot']].forEach(([k, c, d]) =>
      tr.push({ x: [1, 672], y: [MM.bench[k], MM.bench[k]], name: `${k} (Chapter 2)`, mode: 'lines', line: { color: c, width: 1.4, dash: d } }));
    plot(id, tr, lay({ title: { text: bench ? '48 steps ahead (M4 horizon)' : 'One step ahead', font: { size: 12, color: K.navy }, x: 0.02 }, margin: { l: 60, r: 14, t: 34, b: 44 },
      shapes: [vline(L, K.navy, 'dash')], xaxis: AX('Order of the autoregression L (log scale)', { type: 'log', tickvals: [1, 6, 24, 168, 672], ticktext: ['1', '6', '24', '168', '672'] }),
      yaxis: AX('MASE', { range: [0, ymax] }) }));
  };
  panel('mm-a', 'mase1', 1.5, false); panel('mm-b', 'mase48', 3, true);
  const k = String(L), has = MM.local_mase1[k] !== undefined;
  out('mm-out', T.mmh(L, { g1: nf(MM.mase1[k], 3), g48: nf(MM.mase48[k], 3), l1: has ? nf(MM.local_mase1[k], 3) : null, l48: has ? nf(MM.local_mase48[k], 3) : null,
    rows: MM.n_rows[k].toLocaleString('en'), pl: (MM.n_series * (L + 1)).toLocaleString('en'), pg: (L + 1).toLocaleString('en') }));
}

// ---------------------------------------------------------------- coefficients of the global AR
function drawMmhCoef() {
  const L = $('mc-L').value, c = MM.coef[L], b = c.slice(1), lags = range(1, b.length, 1);
  const marks = [1, 24, 168, 336].filter(l => l <= b.length);
  plot('mc-c', [{ type: 'bar', x: lags, y: b, name: 'Coefficient', marker: { color: K.blue }, hovertemplate: 'lag %{x}: %{y:.3f}<extra></extra>' },
    { x: marks, y: marks.map(l => b[l - 1]), text: marks.map(l => 'lag ' + l), mode: 'markers+text', textposition: marks.map(l => (l > 0.8 * b.length ? 'top left' : 'top right')), textfont: { color: K.red, size: 11 },
      marker: { color: K.red, size: 6 }, showlegend: false, hoverinfo: 'skip' }],
  lay({ showlegend: false, bargap: 0, shapes: [hline(0, K.navy)], xaxis: AX('Lag (hours)'), yaxis: AX('Coefficient') }));
  const at = l => (l <= b.length ? nf(b[l - 1], 3) : null);
  out('mc-out', T.mmhCoef(+L, { c1: at(1), c24: at(24), c168: at(168), c336: at(336), sum: nf(sum(b), 3), ic: nf(c[0], 4) }));
}

// ---------------------------------------------------------------- global models on M4 Hourly (OWA)
const M4 = D.m4, NS = M4.ids.length;
const HSEL = ['horizons 1–48', 'horizons 1–24', 'horizons 25–48'];
const subsetOf = s => range(0, NS - 1, 1).filter(i => s === 0 || M4.len[i] === s);
const pick = (m, i, hs) => (hs === 0 ? (m[0][i] + m[1][i]) / 2 : hs === 1 ? m[0][i] : m[1][i]);
const pickA = (m, i, hs) => (hs === 0 ? (m[2][i] + m[3][i]) / 2 : hs === 1 ? m[2][i] : m[3][i]);
function m4owa(hs, s) {
  const idx = subsetOf(s), tot = k => ({ sMAPE: mean(idx.map(i => pick(M4.met[k], i, hs))), MASE: mean(idx.map(i => pickA(M4.met[k], i, hs))) }), b = tot('Naive2');
  const O = Object.fromEntries(M4.names.map(k => { const a = tot(k); return [k, 0.5 * (a.sMAPE / b.sMAPE + a.MASE / b.MASE)]; }));
  const share = mean(idx.map(i => (pickA(M4.met['Global LightGBM, MASE scale'], i, hs) < pickA(M4.met.ARIMA, i, hs) ? 1 : 0)));
  return { O, share, n: idx.length };
}
const MCOL = k => (k.startsWith('Global LightGBM') ? K.red : k.startsWith('Global linear') ? K.green : k.startsWith('Global network') ? K.purple : K.amber);
function drawM4global() {
  const hs = +$('mg-h').value, s = +$('mg-s').value, r = m4owa(hs, s), nm = M4.names.slice().reverse(), v = nm.map(k => r.O[k]);
  plot('mg-c', [{ type: 'bar', orientation: 'h', y: nm, x: v, marker: { color: nm.map(MCOL) }, text: v.map(x => ' ' + nf(x, 3)), textposition: 'outside', cliponaxis: false,
    textfont: { color: K.navy, size: 10 }, hovertemplate: '%{y}: OWA %{x:.3f}<extra></extra>' }],
  lay({ showlegend: false, shapes: [{ type: 'line', xref: 'x', yref: 'paper', x0: 1, x1: 1, y0: 0, y1: 1, line: { color: K.amber, width: 1, dash: 'dash' } }],
    xaxis: AX('OWA on M4 Hourly (Naive2 = 1)', { range: [0, 1.15 * Math.max(...v)] }), yaxis: AX('', { automargin: true }), margin: { l: 60, r: 56, t: 10, b: 44 } }));
  const best = M4.names.reduce((a, b) => (r.O[b] < r.O[a] ? b : a));
  out('mg-out', T.m4global(HSEL[hs], s, { n: r.n, lgb: nf(r.O['Global LightGBM, MASE scale'], 3), wm: nf(r.O['Global LightGBM, window mean'], 3), ns: nf(r.O['Global LightGBM, no scaling'], 3),
    arima: nf(r.O.ARIMA, 3), net: nf(r.O['Global network (Chapter 2)'], 3), ar: nf(r.O['Global linear AR(336)'], 3), best, share: nf(100 * r.share, 1), rows: M4.n_rows.toLocaleString('en') }));
}

// ---------------------------------------------------------------- M5 data
const M5 = D.m5;
function drawM5data() {
  const z = +$('md-z').value, zs = M5.zero.map(v => 100 * v), lo = Math.min(...zs), hi = Math.max(...zs);
  $('md-z-v').textContent = z + '%';
  plot('md-a', [{ x: M5.dates, y: M5.total, mode: 'lines', name: 'Units sold per day', line: { color: K.blue, width: 0.8 } }],
    lay({ showlegend: false, title: { text: 'Total sales, store CA_1, FOODS_3', font: { size: 12, color: K.navy }, x: 0.02 }, margin: { l: 60, r: 14, t: 34, b: 44 },
      xaxis: AX('', { type: 'date', tickformat: '%Y' }), yaxis: AX('Units sold per day') }));
  plot('md-b', [{ type: 'histogram', x: zs, xbins: { start: lo, end: hi + 1e-9, size: (hi - lo) / 25 }, marker: { color: K.red }, name: 'Products', hovertemplate: '%{x}%: %{y} products<extra></extra>' }],
    lay({ showlegend: false, title: { text: 'Intermittence of the 823 products', font: { size: 12, color: K.navy }, x: 0.02 }, margin: { l: 60, r: 14, t: 34, b: 44 },
      shapes: [vline(z, K.navy, 'dash')], xaxis: AX('Share of days without a sale (%)'), yaxis: AX('Number of products') }));
  out('md-out', T.m5data(z, { above: zs.filter(v => v > z).length, n: M5.n, med: nf(100 * median(M5.zero), 1), all: nf(100 * D.numbers.m5.zero_share_all, 1),
    first: M5.dates[0], minTot: Math.min(...M5.total) }));
}

// ---------------------------------------------------------------- M5 scores
const M5COL = [K.amber, K.amber, K.green, K.purple, K.blue, K.red];
function m5scores(ntop, eq) {
  const ord = range(0, M5.n - 1, 1).sort((a, b) => M5.w[b] - M5.w[a]).slice(0, ntop), wsum = sum(ord.map(i => M5.w[i]));
  const sc = Object.fromEntries(M5.order.map(k => [k, eq ? mean(ord.map(i => M5.rmsse[k][i])) : sum(ord.map(i => M5.w[i] * M5.rmsse[k][i])) / wsum]));
  const tot = Object.fromEntries(M5.order.map(k => [k, Math.sqrt(mean(M5.tot_test.map((v, h) => (v - M5.tot_f[k][h]) ** 2)) / M5.scale_tot)]));
  return { sc, tot, wsum };
}
function drawM5scores() {
  const n = +$('ms-n').value, eq = $('ms-w').value === '1', r = m5scores(n, eq), nm = M5.order.slice().reverse(), col = M5COL.slice().reverse();
  $('ms-n-v').textContent = n;
  const bars = (id, vals, lab) => plot(id, [{ type: 'bar', orientation: 'h', y: nm, x: nm.map(k => vals[k]), marker: { color: col }, text: nm.map(k => ' ' + nf(vals[k], 3)),
    textposition: 'outside', cliponaxis: false, textfont: { color: K.navy, size: 10 }, hovertemplate: '%{y}: %{x:.3f}<extra></extra>' }],
  lay({ showlegend: false, xaxis: AX(lab, { range: [0, 1.3 * Math.max(...Object.values(vals))] }), yaxis: AX('', { automargin: true }), margin: { l: 60, r: 56, t: 10, b: 44 } }));
  bars('ms-a', r.sc, `${eq ? 'Mean RMSSE' : 'WRMSSE'}, ${n} largest products`);
  bars('ms-b', r.tot, 'RMSSE of the department total');
  const best = o => M5.order.reduce((a, b) => (o[b] < o[a] ? b : a));
  out('ms-out', T.m5scores(n, eq, { best: best(r.sc), bv: nf(r.sc[best(r.sc)], 3), ma: nf(r.sc['Moving average (28 days)'], 3), ets: nf(r.sc.ETS, 3),
    sq: nf(r.sc['Global LightGBM, squared loss'], 3), tw: nf(r.sc['Global LightGBM, Tweedie loss'], 3), loc: nf(r.sc['Local LightGBM, Tweedie loss'], 3),
    w: nf(100 * r.wsum, 1), tTw: nf(r.tot['Global LightGBM, Tweedie loss'], 3), tEts: nf(r.tot.ETS, 3), tMa: nf(r.tot['Moving average (28 days)'], 3),
    first: M5.first_test, last: M5.last_test }));
}

// ---------------------------------------------------------------- three products
function itemPlot(id, it) {
  const xh = range(-56, -1, 1), xt = range(0, 27, 1);
  plot(id, [{ x: xh, y: it.hist, name: 'Sales', mode: 'lines', line: { color: K.blue, width: 1 } },
    { x: xt, y: it.test, mode: 'lines', showlegend: false, line: { color: K.blue, width: 1 } },
    { x: xt, y: it.tw, name: 'Global LightGBM, Tweedie', mode: 'lines', line: { color: K.red, width: 2 } },
    { x: xt, y: it.ets, name: 'ETS', mode: 'lines', line: { color: K.green, width: 1.6, dash: 'dash' } }],
  lay({ title: { text: `${it.id} (${nf(100 * it.zero, 0)}% zero days)`, font: { size: 11, color: K.navy }, x: 0.02 }, margin: { l: 44, r: 8, t: 34, b: 44 },
    shapes: [vline(-0.5, K.amber, 'dot')], xaxis: AX('Day relative to the origin'), yaxis: AX('Units') }));
}
function drawM5items() {
  const its = ['mi-a', 'mi-b', 'mi-c'].map(s => M5.items[+$(s).value]);
  itemPlot('mi-ca', its[0]); itemPlot('mi-cb', its[1]); itemPlot('mi-cc', its[2]);
  const rm = (k, it) => nf(M5.rmsse[k][it.i], 3);
  out('mi-out', its.map(it => T.m5item(it.id, { rank: it.rank, zero: nf(100 * it.zero, 0), tw: rm('Global LightGBM, Tweedie loss', it), ets: rm('ETS', it),
    ma: rm('Moving average (28 days)', it), mt: nf(mean(it.test), 2), mh: nf(mean(it.hist.slice(-28)), 2) })));
}

// ---------------------------------------------------------------- mean absolute SHAP values
const SH = D.shap, NR = SH.hour.length;
function shapImp(h) {
  const rows = range(0, NR - 1, 1).filter(i => h < 0 || SH.hour[i] === h);
  return SH.names.map((nm, j) => ({ nm, v: mean(rows.map(i => Math.abs(SH.phi[j][i]))) / 10 })).sort((a, b) => b.v - a.v);
}
function drawShapBar() {
  const h = +$('sb-h').value, r = shapImp(h), top = r.slice(0, 12).reverse();
  plot('sb-c', [{ type: 'bar', orientation: 'h', y: top.map(x => x.nm), x: top.map(x => x.v), marker: { color: K.blue }, hovertemplate: '%{y}: %{x:.0f} MW<extra></extra>' }],
    lay({ showlegend: false, xaxis: AX(`Mean |SHAP value| (MW), last 91 training days${h < 0 ? '' : ', target hour ' + h + ':00'}`), yaxis: AX('', { automargin: true }), margin: { l: 60, r: 14, t: 10, b: 44 } }));
  const R = Object.fromEntries(r.map(x => [x.nm, x.v]));
  out('sb-out', T.shapBar(h, { top: r.slice(0, 3).map(x => `${x.nm} ${nf(x.v, 0)} MW`), w: nf(R['y(T-168)'], 0), h48: nf(R['y(T-48)'], 0), wd: nf(R.weekday, 0),
    hr: nf(R.hour, 0), n: SH.names.length, rows: h < 0 ? NR : NR / 24, first: SH.first, last: SH.last }));
}

// ---------------------------------------------------------------- decomposition of one forecast (1 May 2026)
function drawShapWaterfall() {
  const h = +$('sw-h').value, Dd = SH.day, phi = Dd.phi[h], x = Dd.x[h], b = Dd.base[h];
  $('sw-h-v').textContent = h + ':00';
  const idx = range(0, phi.length - 1, 1).sort((p, q) => Math.abs(phi[q]) - Math.abs(phi[p])).slice(0, 6);
  const rest = sum(phi) - sum(idx.map(j => phi[j])), vals = [b].concat(idx.map(j => phi[j]), [rest]);
  const labs = ['Base value'].concat(idx.map(j => `${SH.names[j]} = ${g3(x[j])}`), ['Other features']);
  let cum = b; const base = [0], col = [K.amber];
  for (let i = 1; i < vals.length; i++) { base.push(vals[i] >= 0 ? cum : cum + vals[i]); col.push(vals[i] > 0 ? K.green : K.red); cum += vals[i]; }
  const len = vals.map((v, i) => (i === 0 ? v : Math.abs(v))), f = cum, yv = Dd.y[h];
  plot('sw-c', [{ type: 'bar', orientation: 'h', y: labs.slice().reverse(), x: len.slice().reverse(), base: base.slice().reverse(), marker: { color: col.slice().reverse() }, showlegend: false,
    customdata: vals.slice().reverse(), hovertemplate: '%{y}: %{customdata:+.0f} MW<extra></extra>' },
    { x: [f, f], y: [labs[labs.length - 1], labs[0]], mode: 'lines', name: `Forecast ${nf(f, 0)} MW`, line: { color: K.blue, width: 1.6, dash: 'dash' } },
    { x: [yv, yv], y: [labs[labs.length - 1], labs[0]], mode: 'lines', name: `Actual load ${nf(yv, 0)} MW`, line: { color: K.purple, width: 1.8, dash: 'dot' } }],
  lay({ xaxis: AX('MW', { range: [Math.min(f, b, yv) - 900, Math.max(f, b, yv) + 600] }), yaxis: AX('', { automargin: true, type: 'category' }), margin: { l: 60, r: 14, t: 10, b: 44 } }));
  out('sw-out', T.shapWaterfall(h, { base: nf(b, 0), f: nf(f, 0), y: nf(yv, 0), y168: nf(Dd.y168[h], 0), top: idx.slice(0, 3).map(j => `${SH.names[j]} = ${g3(x[j])}: ${nf(phi[j], 0)} MW`),
    rest: nf(rest, 0), check: nf(Math.abs(b + sum(phi) - f), 3) }));
}

// ---------------------------------------------------------------- dependence plot
function drawShapDep() {
  const f = $('sd-f').value, j = SH.names.indexOf(f), xs = SH.x[f], ph = SH.phi[j].map(v => v / 10);
  plot('sd-c', [{ x: xs, y: ph, mode: 'markers', name: 'One target hour', marker: { size: 4, color: SH.hour, colorscale: 'Viridis', cmin: 0, cmax: 23,
    colorbar: { title: { text: 'Hour of the target', side: 'right', font: { size: 11, color: K.navy } }, thickness: 12, tickfont: { size: 10, color: K.navy } } },
    hovertemplate: `${f} = %{x:.3f}: %{y:.0f} MW<extra></extra>` }],
  lay({ showlegend: false, shapes: [hline(0, K.navy)], xaxis: AX(f.startsWith('y(') || f.startsWith('mean') ? `${f} (GW)` : f), yaxis: AX(`SHAP value of ${f} (MW)`) }));
  const mx = mean(xs), my = mean(ph), sl = sum(xs.map((v, i) => (v - mx) * (ph[i] - my))) / sum(xs.map(v => (v - mx) ** 2));
  const mid = range(0, NR - 1, 1).filter(i => SH.hour[i] >= 10 && SH.hour[i] <= 14 && xs[i] < 4.5);
  out('sd-out', T.shapDep(f, { lo: nf(Math.min(...ph), 0), hi: nf(Math.max(...ph), 0), sl: nf(sl, 0), unit: f.startsWith('y(') || f.startsWith('mean') ? 'MW per GW' : 'MW per unit',
    n: NR, mid: f === 'y(T-168)' ? mid.length : null, midRes: f === 'y(T-168)' ? nf(mean(mid.map(i => ph[i] - (my + sl * (xs[i] - mx)))), 0) : null }));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  on(['st-d'], drawStrategies); P('st-play', 'st-d', [0, 1, 2, 3, 4], 1600);
  on(['fe-d'], drawFeatures); P('fe-play', 'fe-d', [0, 1, 2], 1600);
  on(['fo-k'], drawFourier); P('fo-play', 'fo-k', range(1, 8, 1), 900);
  on(['ex-h'], drawExtrap); P('ex-play', 'ex-h', range(1, 36, 1), 250);
  on(['bs-r'], drawBoostSteps); P('bs-play', 'bs-r', range(1, 20, 1).concat(range(25, 200, 5)), 200);
  on(['bc-n'], drawBoostCurve); P('bc-play', 'bc-n', [1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 70, 100, 150, 200, 300, 414, 500, 700, 1000, 1500, 2000], 500);
  on(['mm-L'], drawMmh); P('mm-play', 'mm-L', range(0, OR.length - 1, 1), 600);
  on(['mc-L'], drawMmhCoef); P('mc-play', 'mc-L', ['24', '168', '336'], 1600);
  on(['mg-h', 'mg-s'], drawM4global); P('mg-play', 'mg-h', [0, 1, 2], 1600);
  on(['md-z'], drawM5data); P('md-play', 'md-z', range(10, 90, 5), 500);
  on(['ms-n', 'ms-w'], drawM5scores); P('ms-play', 'ms-n', [10, 20, 50, 82, 100, 200, 400, 823], 1200);
  on(['mi-a', 'mi-b', 'mi-c'], drawM5items); P('mi-play', 'mi-c', range(0, M5.items.length - 1, 1), 1100);
  on(['sb-h'], drawShapBar); P('sb-play', 'sb-h', range(-1, 23, 1), 800);
  on(['sw-h'], drawShapWaterfall); P('sw-play', 'sw-h', range(0, 23, 1), 800);
  on(['sd-f'], drawShapDep); P('sd-play', 'sd-f', Object.keys(SH.x), 1500);
  [drawStrategies, drawFeatures, drawFourier, drawExtrap, drawBoostSteps, drawBoostCurve, drawMmh, drawMmhCoef, drawM4global, drawM5data, drawM5scores,
    drawM5items, drawShapBar, drawShapWaterfall, drawShapDep].forEach(f => f());
}
window.CH3 = { strategies, ablation, fourierFit, dist, m4owa, m5scores, shapImp };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('strategies')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
