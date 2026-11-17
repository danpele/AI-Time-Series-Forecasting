// Chapter 4 interactive page (probabilistic forecasting: quantiles, distributions and proper scoring rules): one block per
// data chart of the lecture, computed in the browser from interactive/ch4_data.js (Quantlets/Ch_04/export_interactive.py).
(function () {
'use strict';
const D = window.CH4_DATA, T = window.CH4_TEXT;
const { mean, nf, $, AX, layout, plot, out, Player, range, vline, hline, normCdf } = window.AITSI;

// ---------------------------------------------------------------- colours of generate_all_charts.py / aits_style.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44', light: '#7EA6E0' };
const lay = extra => { const t = extra && extra.xaxis && extra.xaxis.title && extra.xaxis.title.text;
  return layout(Object.assign({ legend: { orientation: 'h', x: 0, xanchor: 'left', y: t ? -0.3 : -0.14, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } },
    margin: { l: 60, r: 14, t: 14, b: 44 } }, extra)); };
const sum = a => a.reduce((s, v) => s + v, 0);
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const dfmt = s => { const [y, m, d] = s.split('-'); return `${+d} ${MON[+m - 1]} ${y}`; };     // 2026-10-05 -> 5 October 2026
const MCOL = { 'Seasonal naive + past errors': K.amber, 'LightGBM + past errors': K.blue, 'Linear quantile regression': K.green,
  'Quantile LightGBM': K.red, 'Network, Gaussian output': K.purple, 'Network, Student-t output': K.orange };

// ---------------------------------------------------------------- pinball loss under a gamma(2, 1) law
const gCdf = x => x <= 0 ? 0 : 1 - Math.exp(-x) * (1 + x);
const gQ = p => { let a = 0, b = 40; for (let i = 0; i < 80; i++) { const c = (a + b) / 2; gCdf(c) < p ? a = c : b = c; } return (a + b) / 2; };
// E rho_tau(Y - q) = tau (mu - q) + q F(q) - int_0^q y f(y) dy, with int_0^q y^2 e^{-y} dy = 2 - e^{-q}(q^2 + 2q + 2)
const expPin = (q, tau) => tau * (2 - q) + q * gCdf(q) - (2 - Math.exp(-q) * (q * q + 2 * q + 2));
function pinball(tau) {
  const u = range(-3, 3, 0.02), q = range(0, 7, 0.01), lv = [0.1, 0.5, 0.9];
  const col = { 0.1: K.blue, 0.5: K.green, 0.9: K.red };
  const levels = lv.includes(tau) ? lv : lv.concat([tau]);
  return { u, q, levels, col: t => col[t] || K.purple, el: t => q.map(x => expPin(x, t)) };
}
function drawPinball() {
  const tau = +$('pb-t').value, r = pinball(tau);
  $('pb-t-v').textContent = nf(tau, 2);
  plot('pb-a', r.levels.map(t => ({ x: r.u, y: r.u.map(v => Math.max(t * v, (t - 1) * v)), name: `level ${t}`, mode: 'lines', line: { color: r.col(t), width: 2 } })),
    lay({ xaxis: AX('Error u = y - q'), yaxis: AX('Pinball loss') }));
  plot('pb-b', r.levels.map(t => ({ x: r.q, y: r.el(t), name: `level ${t}`, mode: 'lines', line: { color: r.col(t), width: 2 } })),
    lay({ shapes: r.levels.map(t => vline(gQ(t), r.col(t), 'dot')), xaxis: AX('Forecast q'), yaxis: AX('Expected pinball loss', { range: [0, 2] }) }));
  const el = r.el(tau), k = el.indexOf(Math.min(...el));
  out('pb-out', T.pinball(nf(tau, 2), { q: nf(gQ(tau), 2), arg: nf(r.q[k], 2), min: nf(el[k], 3), w: nf(tau / (1 - tau), 2) }));
}

// ---------------------------------------------------------------- expected scores of N(0, s^2) when Y ~ N(0, 1)
const logS = s => 0.5 * Math.log(2 * Math.PI * s * s) + 1 / (2 * s * s);
const crpsE = s => (Math.sqrt(2 * (1 + s * s)) - s) / Math.sqrt(Math.PI);
const linS = s => -1 / Math.sqrt(2 * Math.PI * (1 + s * s));
function drawProper() {
  const s0 = +$('pr-s').value, s = range(0.2, 3, 0.01);
  $('pr-s-v').textContent = nf(s0, 2);
  [['pr-a', logS, K.blue, 'Log score'], ['pr-b', crpsE, K.green, 'CRPS'], ['pr-c', linS, K.red, 'Linear score (improper)']].forEach(([id, f, c, t]) =>
    plot(id, [{ x: s, y: s.map(f), mode: 'lines', name: t, line: { color: c, width: 2 } },
      { x: [s0], y: [f(s0)], mode: 'markers', name: `s = ${nf(s0, 2)}`, marker: { color: c, size: 9 } }],
    lay({ showlegend: false, shapes: [vline(1, K.amber, 'dash')], xaxis: AX('Standard deviation s'), yaxis: AX(t) })));
  out('pr-out', T.proper(nf(s0, 2), { log: nf(logS(s0), 3), crps: nf(crpsE(s0), 3), lin: nf(linS(s0), 3), log1: nf(logS(1), 3), crps1: nf(crpsE(1), 3), lin1: nf(linS(1), 3) }));
}

// ---------------------------------------------------------------- Gneiting, Balabdaoui and Raftery (2007)
const G = D.gbr, GCOL = [K.blue, K.green, K.purple, K.red];
function gbr(n, bins) {
  return G.names.map((nm, k) => {
    const p = G.pit[k].slice(0, n), h = new Array(bins).fill(0);
    p.forEach(v => { h[Math.min(bins - 1, Math.floor(v * bins))]++; });
    const w = G.w90[k].slice(0, n);
    return { nm, h: h.map(c => c / n * bins), crps: mean(G.crps[k].slice(0, n)), w90: mean(w) };
  });
}
function drawGbrPit() {
  const n = +$('gp-n').value, bins = +$('gp-b').value, R = gbr(n, bins);
  $('gp-n-v').textContent = n.toLocaleString('en');
  R.forEach((r, k) => plot('gp-' + k, [{ type: 'bar', x: range(0, bins - 1, 1).map(i => (i + 0.5) / bins), y: r.h, width: 1 / bins, marker: { color: GCOL[k] }, name: r.nm,
    hovertemplate: '%{y:.2f}<extra></extra>' }], lay({ showlegend: false, shapes: [hline(1, K.amber, 'dash')], title: { text: r.nm + ' forecaster', font: { size: 11, color: K.navy } },
    margin: { l: 40, r: 6, t: 26, b: 40 }, xaxis: AX('PIT', { range: [0, 1] }), yaxis: AX(k ? '' : 'Density', { range: [0, 1.6] }) })));
  out('gp-out', T.gbrPit(n.toLocaleString('en'), bins, R.map(r => ({ nm: r.nm, lo: nf(Math.min(...r.h), 2), hi: nf(Math.max(...r.h), 2) }))));
}
function drawGbrScores() {
  const n = +$('gs-n').value, R = gbr(n, 10), y = R.map(r => r.nm + ' forecaster');
  $('gs-n-v').textContent = n.toLocaleString('en');
  plot('gs-a', [{ type: 'bar', orientation: 'h', y, x: R.map(r => r.crps), marker: { color: GCOL }, text: R.map(r => nf(r.crps, 3)), textposition: 'outside', cliponaxis: false }],
    lay({ showlegend: false, xaxis: AX('Mean CRPS', { range: [0, 1] }), yaxis: AX('', { autorange: 'reversed' }) }));
  plot('gs-b', [{ type: 'bar', orientation: 'h', y, x: R.map(r => r.w90), marker: { color: GCOL }, text: R.map(r => nf(r.w90, 3)), textposition: 'outside', cliponaxis: false }],
    lay({ showlegend: false, xaxis: AX('Mean width of the 90% interval', { range: [0, 5.8] }), yaxis: AX('', { autorange: 'reversed', showticklabels: false }) }));
  out('gs-out', T.gbrScores(n.toLocaleString('en'), R.map(r => ({ nm: r.nm, crps: nf(r.crps, 3), w: nf(r.w90, 2) }))));
}

// ---------------------------------------------------------------- the load: monthly sums from January 2025 to month e
const LD = D.load, ME = LD.months.length - 1, MN = LD.methods;
const mlab = e => { const [y, m] = LD.months[e].split('-'); return ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][+m - 1] + ' ' + y; };
function loadScores(e) {
  const S = {};
  MN.forEach(k => {
    const M = LD.m[k], idx = range(0, e, 1), n = sum(idx.map(i => M.n[i]));
    const add = key => idx.reduce((a, i) => a.map((v, j) => v + M[key][i][j]), new Array(M[key][0].length).fill(0));
    S[k] = { n, crps: sum(idx.map(i => M.crps[i])) / n, c90: sum(idx.map(i => M.c90[i])) / n, c50: sum(idx.map(i => M.c50[i])) / n,
      w90: sum(idx.map(i => M.w90[i])) / n, is90: sum(idx.map(i => M.is90[i])) / n, pin: add('pin').map(v => v / n),
      rel: add('rel').map(v => v / n), pit: add('pit').map(v => v / n * 20), hour: add('hour').map(v => v / (n / 24)) };
  });
  return { S, days: sum(range(0, e, 1).map(i => LD.ndays[i])) };
}
const endSlider = id => { const e = +$(id).value; $(id + '-v').textContent = mlab(e); return e; };
function drawLoadScores() {
  const e = endSlider('ls-e'), r = loadScores(e), S = r.S, y = MN;
  plot('ls-a', [{ type: 'bar', orientation: 'h', y, x: y.map(k => S[k].crps), marker: { color: y.map(k => MCOL[k]) }, text: y.map(k => nf(S[k].crps, 0)), textposition: 'outside', cliponaxis: false }],
    lay({ showlegend: false, margin: { l: 190, r: 14, t: 14, b: 44 }, xaxis: AX('Mean CRPS (MW)', { range: [0, 380] }), yaxis: AX('', { autorange: 'reversed' }) }));
  plot('ls-b', [{ type: 'bar', orientation: 'h', y, x: y.map(k => 100 * S[k].c90), marker: { color: y.map(k => MCOL[k]) }, text: y.map(k => nf(100 * S[k].c90, 1) + '%'), textposition: 'outside', cliponaxis: false }],
    lay({ showlegend: false, shapes: [vline(90, K.navy, 'dash')], xaxis: AX('Coverage of the central 90% interval (%)', { range: [50, 100] }), yaxis: AX('', { autorange: 'reversed', showticklabels: false }) }));
  const best = y.reduce((a, k) => S[k].crps < S[a].crps ? k : a, y[0]);
  out('ls-out', T.loadScores(mlab(e), r.days, { best, bv: nf(S[best].crps, 0), lg: nf(S['LightGBM + past errors'].crps, 0), qg: nf(S['Quantile LightGBM'].crps, 0),
    c: y.map(k => k + ' ' + nf(100 * S[k].c90, 1) + '%'), wl: nf(S['LightGBM + past errors'].w90, 0), wq: nf(S['Quantile LightGBM'].w90, 0) }));
}
function drawLoadPinball() {
  const e = endSlider('lp-e'), S = loadScores(e).S, base = S['Quantile LightGBM'].pin;
  plot('lp-c', MN.map(k => ({ x: LD.taus, y: S[k].pin.map((v, j) => v / base[j]), name: k, mode: 'lines+markers', marker: { size: 4 }, line: { color: MCOL[k], width: 1.8 } })),
    lay({ shapes: [hline(1, K.navy, 'dot')], xaxis: AX('Quantile level'), yaxis: AX('Relative pinball loss') }));
  const lg = S['LightGBM + past errors'].pin;
  out('lp-out', T.loadPinball(mlab(e), { r05: nf(lg[0] / base[0], 2), r50: nf(lg[9] / base[9], 2), r95: nf(lg[18] / base[18], 2), sn: nf(S['Seasonal naive + past errors'].pin[9] / base[9], 2) }));
}
function drawLoadPit() {
  const e = endSlider('lt-e'), S = loadScores(e).S;
  MN.forEach((k, i) => plot('lt-' + i, [{ type: 'bar', x: range(0, 19, 1).map(j => 0.025 + 0.05 * j), y: S[k].pit, width: 0.05, marker: { color: MCOL[k] }, hovertemplate: '%{y:.2f}<extra></extra>' }],
    lay({ showlegend: false, title: { text: k, font: { size: 11, color: K.navy } }, shapes: [hline(1, K.navy, 'dash')], margin: { l: 40, r: 6, t: 26, b: 40 },
      xaxis: AX('PIT', { range: [0, 1] }), yaxis: AX(i % 3 ? '' : 'Density', { range: [0, 4] }) })));
  out('lt-out', T.loadPit(mlab(e), MN.map(k => k + ' ' + nf(100 * (S[k].pit[0] + S[k].pit[19]) / 20, 1) + '%')));
}
function drawLoadRel() {
  const e = endSlider('lr-e'), S = loadScores(e).S;
  plot('lr-c', [{ x: [0, 1], y: [0, 1], mode: 'lines', name: 'Perfect reliability', line: { color: K.navy, dash: 'dash', width: 1 } }].concat(
    MN.map(k => ({ x: LD.taus, y: S[k].rel, name: k, mode: 'lines+markers', marker: { size: 4 }, line: { color: MCOL[k], width: 1.6 } }))),
    lay({ xaxis: AX('Nominal level of the quantile'), yaxis: AX('Share below the quantile') }));
  out('lr-out', T.loadRel(mlab(e), MN.map(k => ({ k, a: nf(S[k].rel[0], 2), b: nf(S[k].rel[18], 2) }))));
}
function drawLoadHour() {
  const e = endSlider('lh-e'), S = loadScores(e).S, h = range(0, 23, 1);
  plot('lh-c', MN.map(k => ({ x: h, y: S[k].hour, name: k, mode: 'lines+markers', marker: { size: 4 }, line: { color: MCOL[k], width: 1.6 } })),
    lay({ xaxis: AX('Hour of the forecast day', { tickvals: [0, 3, 6, 9, 12, 15, 18, 21, 23] }), yaxis: AX('Mean CRPS (MW)') }));
  const lg = S['LightGBM + past errors'].hour;
  out('lh-out', T.loadHour(mlab(e), { h3: nf(lg[3], 0), h12: nf(lg[12], 0), peak: lg.indexOf(Math.max(...lg)), q3: nf(S['Quantile LightGBM'].hour[3], 0) }));
}
function drawCrossing() {
  const e = endSlider('cr-e'), h = range(0, 23, 1), days = sum(range(0, e, 1).map(i => LD.ndays[i]));
  const share = k => h.map(j => 100 * sum(range(0, e, 1).map(i => LD.cross[k][i][j])) / days);
  const C = { 'Linear quantile regression': share('Linear quantile regression'), 'Quantile LightGBM': share('Quantile LightGBM') };
  plot('cr-c', Object.keys(C).map(k => ({ x: h, y: C[k], name: k, mode: 'lines+markers', marker: { size: 4 }, line: { color: MCOL[k], width: 1.8 } })),
    lay({ xaxis: AX('Hour of the forecast day', { tickvals: [0, 3, 6, 9, 12, 15, 18, 21, 23] }), yaxis: AX('Crossing forecasts (%)', { range: [0, 105] }) }));
  out('cr-out', T.crossing(mlab(e), days, { ql: nf(mean(C['Linear quantile regression']), 1), qg: nf(mean(C['Quantile LightGBM']), 1),
    lo: C['Linear quantile regression'].indexOf(Math.min(...C['Linear quantile regression'])) }));
}

// ---------------------------------------------------------------- fan chart: four weeks of quantile LightGBM
function drawFan() {
  const w = +$('fa-w').value, F = LD.fan[w], lv = +$('fa-l').value, n = F.y.length;
  const t0 = new Date(F.first + 'T00:00:00'), x = range(0, n - 1, 1).map(i => new Date(t0.getTime() + i * 3600e3));
  const pairs = [[0, 18, 0.30, '90% interval'], [2, 16, 0.45, '70% interval'], [4, 14, 0.65, '50% interval']].filter(p => p[0] >= lv);
  const tr = [];
  pairs.forEach(([a, b, op, nm]) => {
    tr.push({ x, y: F.q.map(r => r[a]), mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' });
    tr.push({ x, y: F.q.map(r => r[b]), mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: `rgba(205,0,0,${op})`, name: nm, hoverinfo: 'skip' });
  });
  tr.push({ x, y: F.q.map(r => r[9]), mode: 'lines', name: 'Median', line: { color: K.red, width: 1.4 } });
  tr.push({ x, y: F.y, mode: 'lines', name: 'Observed load', line: { color: K.blue, width: 1.4 } });
  plot('fa-c', tr, lay({ xaxis: AX('', { tickformat: '%Y-%m-%d' }), yaxis: AX('Load (MW)') }));
  const a = pairs[0][0], b = pairs[0][1], inside = F.y.filter((v, i) => v >= F.q[i][a] && v <= F.q[i][b]).length, wd = F.q.map(r => r[b] - r[a]);
  out('fa-out', T.fan(dfmt(F.first), pairs[0][3], { inside: nf(100 * inside / n, 1), wmin: nf(Math.min(...wd), 0), wmax: nf(Math.max(...wd), 0), wmean: nf(mean(wd), 0) }));
}

// ---------------------------------------------------------------- sample paths
const PA = D.paths, PDAYS = Object.keys(PA.ex);
function drawPathsEx() {
  const d = PDAYS[+$('pe-d').value], E = PA.ex[d], np = +$('pe-n').value, h = range(0, 23, 1);
  $('pe-n-v').textContent = np;
  [['pe-a', E.ind, K.purple, 'Independent hours'], ['pe-b', E.day, K.green, 'Whole-day error paths']].forEach(([id, X, c, t], k) => {
    const tr = X.slice(0, np).map((p, i) => ({ x: h, y: p, mode: 'lines', line: { color: c, width: 0.7 }, opacity: 0.6, showlegend: false, hoverinfo: 'skip' }));
    tr.push({ x: h, y: E.y, mode: 'lines', name: 'Observed load', line: { color: K.blue, width: 2.2 }, showlegend: k === 0 });
    plot(id, tr, lay({ title: { text: t, font: { size: 11, color: K.navy } }, margin: { l: 55, r: 8, t: 26, b: 44 }, xaxis: AX('Hour of the day', { tickvals: [0, 6, 12, 18, 23] }),
      yaxis: AX(k ? '' : 'Load (MW)', { range: [2800, 8400] }) }));
  });
  const tot = X => X.slice(0, np).map(p => sum(p));
  const sd = a => Math.sqrt(mean(a.map(v => (v - mean(a)) ** 2)));
  out('pe-out', T.pathsEx(dfmt(d), np, { sdi: nf(sd(tot(E.ind)), 0), sdd: nf(sd(tot(E.day)), 0), y: nf(sum(E.y), 0), corr: nf(PA.corr, 2) }));
}
function drawPathsScores() {
  const e = +$('ps-e').value; $('ps-e-v').textContent = mlab(e);
  const idx = range(0, e, 1), n = sum(idx.map(i => PA.ndays[i])), A = PA.agg;
  const v = nm => ({ es: sum(idx.map(i => A[nm].es[i])) / n, vs: sum(idx.map(i => A[nm].vs[i])) / n, cov: 100 * sum(idx.map(i => A[nm].cov[i])) / n, w: sum(idx.map(i => A[nm].wid[i])) / n });
  const I = v('ind'), Dd = v('day'), lab = ['Independent<br>hours', 'Whole-day<br>paths'], cc = [K.purple, K.green];
  [['ps-a', [I.es, Dd.es], 'Energy score (MW)', 0], ['ps-b', [I.vs, Dd.vs], 'Variogram score (p = 0.5)', 3], ['ps-c', [I.cov, Dd.cov], 'Coverage of the daily energy (%)', 1]].forEach(([id, y, t, d]) =>
    plot(id, [{ type: 'bar', x: lab, y, marker: { color: cc }, text: y.map(z => nf(z, d)), textposition: 'outside', cliponaxis: false }],
      lay({ showlegend: false, title: { text: t, font: { size: 11, color: K.navy } }, margin: { l: 45, r: 24, t: 26, b: 48 }, shapes: id === 'ps-c' ? [hline(90, K.navy, 'dash')] : [],
        yaxis: AX('', { range: [0, 1.2 * Math.max(...y)] }) })));
  out('ps-out', T.pathsScores(mlab(e), n, { esi: nf(I.es, 0), esd: nf(Dd.es, 0), vsi: nf(I.vs, 2), vsd: nf(Dd.vs, 2), ci: nf(I.cov, 1), cd: nf(Dd.cov, 1), wi: nf(I.w, 0), wd: nf(Dd.w, 0) }));
}

// ---------------------------------------------------------------- M5: scaled pinball loss and randomised PIT
const M5 = D.m5, NI = M5.rev.length, ORD = range(0, NI - 1, 1).sort((a, b) => M5.rev[b] - M5.rev[a]);
const M5COL = [K.amber, K.teal, K.green, K.purple, K.red];
const M5LAB = ['Empirical, last 28 days', 'Poisson, 28-day mean', 'Neg. binomial, 28-day mean', 'Poisson, LightGBM', 'Neg. binomial, LightGBM'];
function m5spl(n, eq) {
  const it = ORD.slice(0, n), W = eq ? it.map(() => 1 / n) : (s => it.map(i => M5.rev[i] / s))(sum(it.map(i => M5.rev[i])));
  return M5.names.map(k => { const lv = M5.levels.map((_, j) => sum(it.map((i, q) => W[q] * M5.spl[k][i][j]))); return { k, lv, w: mean(lv) }; });
}
function drawM5spl() {
  const n = +$('m5-n').value, eq = $('m5-w').value === '1', R = m5spl(n, eq);
  $('m5-n-v').textContent = n;
  plot('m5-a', [{ type: 'bar', orientation: 'h', y: M5LAB, x: R.map(r => r.w), marker: { color: M5COL }, text: R.map(r => nf(r.w, 4)), textposition: 'outside', cliponaxis: false }],
    lay({ showlegend: false, margin: { l: 170, r: 40, t: 14, b: 44 }, xaxis: AX(eq ? 'Mean SPL' : 'WSPL', { range: [0, 1.3 * Math.max(...R.map(r => r.w))] }), yaxis: AX('', { autorange: 'reversed' }) }));
  plot('m5-b', R.map((r, j) => ({ x: M5.levels.map(String), y: r.lv, name: r.k, mode: 'lines+markers', marker: { size: 4 }, line: { color: M5COL[j], width: 1.6 } })),
    lay({ showlegend: false, xaxis: AX('Quantile level', { type: 'category' }), yaxis: AX(eq ? 'Mean SPL' : 'Weighted SPL') }));
  const best = R.reduce((a, r) => r.w < a.w ? r : a, R[0]);
  out('m5-out', T.m5spl(n, eq, { best: best.k, bv: nf(best.w, 4), p: nf(R[3].w, 4), nb: nf(R[4].w, 4), pma: nf(R[1].w, 4), nma: nf(R[2].w, 4) }));
}
function drawM5pit() {
  const n = +$('mp-n').value, it = ORD.slice(0, n); $('mp-n-v').textContent = n;
  const keys = Object.keys(M5.pit), H = keys.map(k => { const c = new Array(10).fill(0); it.forEach(i => M5.pit[k][i].forEach((v, j) => { c[j] += v; })); const t = sum(c); return c.map(v => v / t * 10); });
  keys.forEach((k, q) => plot('mp-' + q, [{ type: 'bar', x: range(0, 9, 1).map(j => 0.05 + 0.1 * j), y: H[q], width: 0.1, marker: { color: [K.purple, K.red][q] }, hovertemplate: '%{y:.2f}<extra></extra>' }],
    lay({ showlegend: false, title: { text: k, font: { size: 11, color: K.navy } }, shapes: [hline(1, K.navy, 'dash')], margin: { l: 40, r: 6, t: 26, b: 40 },
      xaxis: AX('Randomised PIT', { range: [0, 1] }), yaxis: AX(q ? '' : 'Density', { range: [0, 2.2] }) })));
  out('mp-out', T.m5pit(n, { p0: nf(H[0][0], 2), p9: nf(H[0][9], 2), n0: nf(H[1][0], 2), n9: nf(H[1][9], 2) }));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const months = range(0, ME, 1);
  on(['fa-w', 'fa-l'], drawFan); P('fa-play', 'fa-w', [0, 1, 2, 3], 1800);
  on(['pb-t'], drawPinball); P('pb-play', 'pb-t', range(0.05, 0.95, 0.05), 500);
  on(['cr-e'], drawCrossing); P('cr-play', 'cr-e', months, 500);
  on(['pr-s'], drawProper); P('pr-play', 'pr-s', range(0.2, 3, 0.1), 300);
  on(['gp-n', 'gp-b'], drawGbrPit); P('gp-play', 'gp-n', [100, 200, 500, 1000, 2000, 5000, 10000], 900);
  on(['gs-n'], drawGbrScores); P('gs-play', 'gs-n', [100, 200, 500, 1000, 2000, 5000, 10000], 900);
  on(['ls-e'], drawLoadScores); P('ls-play', 'ls-e', months, 500);
  on(['lp-e'], drawLoadPinball); P('lp-play', 'lp-e', months, 500);
  on(['lt-e'], drawLoadPit); P('lt-play', 'lt-e', months, 500);
  on(['lr-e'], drawLoadRel); P('lr-play', 'lr-e', months, 500);
  on(['lh-e'], drawLoadHour); P('lh-play', 'lh-e', months, 500);
  on(['m5-n', 'm5-w'], drawM5spl); P('m5-play', 'm5-n', [10, 20, 50, 100, 200, 400, NI], 1000);
  on(['mp-n'], drawM5pit); P('mp-play', 'mp-n', [10, 20, 50, 100, 200, 400, NI], 1000);
  on(['pe-d', 'pe-n'], drawPathsEx); P('pe-play', 'pe-d', range(0, PDAYS.length - 1, 1), 1400);
  on(['ps-e'], drawPathsScores); P('ps-play', 'ps-e', months, 500);
  [drawFan, drawPinball, drawCrossing, drawProper, drawGbrPit, drawGbrScores, drawLoadScores, drawLoadPinball, drawLoadPit, drawLoadRel,
    drawLoadHour, drawM5spl, drawM5pit, drawPathsEx, drawPathsScores].forEach(f => f());
}
window.CH4 = { pinball, expPin, gQ, logS, crpsE, linS, gbr, loadScores, m5spl };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('fan')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
