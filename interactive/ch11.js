// Chapter 11 interactive page (time series foundation models II: the 2026 generation): one block per data chart of the
// lecture. The forecasts and the per-origin scores come from interactive/ch11_data.js (Quantlets/Ch_11/export_interactive.py,
// from the cached runs of the chapter's code); MASE, WQL, pinball losses, coverage, Diebold–Mariano tests with the HLN
// correction, geometric means, log–log slopes and cost/accuracy fronts are computed in the browser. A block is drawn only
// when its data and its block exist.
(function () {
'use strict';
const { mean, sum, nf, $, AX: AX0, layout, plot, out, Player, range } = window.AITSI;
const D = window.CH11_DATA, T = window.CH11_TEXT;
const AX = (t, e) => AX0(t, Object.assign({ zeroline: false }, e));

// ---------------------------------------------------------------- colours and names of generate_all_charts.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44', light: '#7EA6E0' };
const COL = { chronos2: K.blue, c3_small: K.crimson, c3_base: K.red, timesfm3: K.green, tirex2: K.purple, t0gamma: K.teal,
  ts_123m: K.orange, tabpfn: K.amber, tabicl: K.amber };
const RGBA = { [K.blue]: '26,58,110', [K.red]: '205,0,0', [K.green]: '46,125,50', [K.amber]: '181,133,63', [K.orange]: '230,126,34',
  [K.purple]: '142,68,173', [K.teal]: '23,162,184', [K.crimson]: '220,53,69' };
const fillOf = (c, a = 0.3) => `rgba(${RGBA[c] || '26,58,110'},${a})`;
const FAMCOL = { 'Chronos-3': K.red, 'Timestral': K.orange, 'Toto 2.0': K.purple, 'Chronos-Bolt': K.blue };
const CV = D.cov, NAMES = CV.names, TAUS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9];
const LEG = { orientation: 'h', x: 0, xanchor: 'left', y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 }, traceorder: 'normal' };
const lay = extra => layout(Object.assign({ legend: LEG, margin: { l: 60, r: 14, t: 26, b: 44 } }, extra));
const sub = t => ({ text: t, font: { size: 12, color: K.navy } });
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const dfmt = s => { const [y, m, d] = s.slice(0, 10).split('-'); return `${+d} ${MON[+m - 1]} ${y}`; };
const addMin = (s, k) => new Date(Date.parse(s.replace(' ', 'T').slice(0, 19) + 'Z') + k * 6e4).toISOString().slice(0, 19).replace('T', ' ');
const addDays = (s, k) => addMin(s.slice(0, 10) + ' 00:00:00', 1440 * k).slice(0, 10);
const gmean = a => Math.exp(mean(a.map(Math.log)));
const p3 = p => p < 0.001 ? 'p < 0.001' : `p = ${nf(p, 3)}`;
const has = id => typeof document !== 'undefined' && document.getElementById && !!document.getElementById(id);
const big = v => Math.round(v).toLocaleString('en');
const dash = (c, d, w = 1.3) => ({ color: c, width: w, dash: d });
const hl = (y, c, d) => ({ type: 'line', xref: 'paper', yref: 'y', x0: 0, x1: 1, y0: y, y1: y, line: dash(c, d, 1.4) });
const vl = (x, c, d) => ({ type: 'line', xref: 'x', yref: 'paper', x0: x, x1: x, y0: 0, y1: 1, line: dash(c, d, 1.2) });
const legLine = (name, line) => ({ x: [null], y: [null], mode: 'lines', name, line, hoverinfo: 'skip' });
const legBox = (name, color) => ({ x: [null], y: [null], type: 'bar', name, marker: { color }, hoverinfo: 'skip' });

// ---------------------------------------------------------------- Diebold–Mariano test of fm_core.dm_test (HLN correction, t(T − 1))
function betacf(a, b, x) {
  const FP = 1e-300; const qab = a + b, qap = a + 1, qam = a - 1; let c = 1, d = 1 - qab * x / qap;
  if (Math.abs(d) < FP) d = FP; d = 1 / d; let h = d;
  for (let m = 1; m <= 300; m++) {
    const m2 = 2 * m; let aa = m * (b - m) * x / ((qam + m2) * (a + m2));
    d = 1 + aa * d; if (Math.abs(d) < FP) d = FP; c = 1 + aa / c; if (Math.abs(c) < FP) c = FP; d = 1 / d; h *= d * c;
    aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2));
    d = 1 + aa * d; if (Math.abs(d) < FP) d = FP; c = 1 + aa / c; if (Math.abs(c) < FP) c = FP; d = 1 / d;
    const del = d * c; h *= del; if (Math.abs(del - 1) < 1e-15) break;
  }
  return h;
}
function lgamma(z) {
  const g = [676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61502916214059, 12.507343278686905,
    -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
  if (z < 0.5) return Math.log(Math.PI / Math.abs(Math.sin(Math.PI * z))) - lgamma(1 - z);
  z -= 1; let x = 0.99999999999980993; for (let i = 0; i < 8; i++) x += g[i] / (z + i + 1);
  const t = z + 7.5; return 0.5 * Math.log(2 * Math.PI) + (z + 0.5) * Math.log(t) - t + Math.log(x);
}
function betai(a, b, x) {
  if (x <= 0) return 0; if (x >= 1) return 1;
  const bt = Math.exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * Math.log(x) + b * Math.log(1 - x));
  return x < (a + 1) / (a + b + 2) ? bt * betacf(a, b, x) / a : 1 - bt * betacf(b, a, 1 - x) / b;
}
const tsf = (t, df) => 0.5 * betai(df / 2, 0.5, df / (df + t * t));
function dmTest(d0, h = 1) {
  const d = d0.filter(v => v !== null && Number.isFinite(v)), n = d.length, m = sum(d) / n, dc = d.map(v => v - m);
  const hac = (q, bart) => { let v = 0; for (let t = 0; t < n; t++) v += dc[t] * dc[t]; v /= n;
    for (let k = 1; k <= q; k++) { const w = bart ? 1 - k / (q + 1) : 1; let s = 0; for (let t = k; t < n; t++) s += dc[t] * dc[t - k]; v += 2 * w * s / n; }
    return v; };
  let v = hac(h - 1, false); if (v <= 0) v = hac(Math.max(h - 1, 1), true);
  const dm = m / Math.sqrt(v / n), hln = Math.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n) * dm;
  return { T: n, dbar: m, hln, p: 2 * tsf(Math.abs(hln), n - 1) };
}
const minus = (a, b) => a.map((v, i) => (v === null || b[i] === null) ? null : v - b[i]);
const dmTxt = r => `t = ${nf(r.hln, 2)}, ${p3(r.p)}`;

// ---------------------------------------------------------------- scores from the per-origin exports
// o = { m: MASE per origin, pin: origins x 9 pinball sums, c: hours inside the 10%–90% band per origin }
const SY = CV.sy, SYS = sum(SY);
const SCORES = ['mase', 'wql'].concat(TAUS.map((_, j) => 'q' + j));
const scoreName = s => s === 'mase' ? 'MASE' : s === 'wql' ? 'WQL' : s === 'cov' ? 'coverage of the 10%–90% band' : `scaled pinball loss at τ = ${nf(TAUS[+s.slice(1)], 1)}`;
const scoreShort = s => s === 'mase' ? 'MASE' : s === 'wql' ? 'WQL' : s === 'cov' ? 'Coverage' : `Pinball, τ = ${nf(TAUS[+s.slice(1)], 1)}`;
function score(o, s) {
  if (s === 'mase') return mean(o.m);
  if (s === 'cov') return sum(o.c) / (24 * o.c.length);
  if (s === 'wql') return mean(TAUS.map((_, j) => 2 * sum(o.pin.map(r => r[j])) / SYS));
  const j = +s.slice(1); return 2 * sum(o.pin.map(r => r[j])) / SYS;
}
function perOrigin(o, s) {                              // loss per origin for the DM tests
  if (s === 'mase') return o.m;
  if (s === 'wql') return o.pin.map(r => sum(r));
  const j = +s.slice(1); return o.pin.map(r => r[j]);
}
const sdig = s => s === 'mase' || s === 'cov' ? 3 : 4;

// ================================================================ OPENING: COVARIATES AND THE 2026 MODELS
const RUN = CV.runs, CMOD = CV.models, OLDB = CV.old_best;
const byMase = () => CMOD.slice().sort((a, b) => score(RUN[a + '_C'], 'mase') - score(RUN[b + '_C'], 'mase'));
function covGain(k) {
  const U = RUN[k + '_U'], C = RUN[k + '_C'];
  return { mU: score(U, 'mase'), mC: score(C, 'mase'), chg: 100 * (1 - score(C, 'mase') / score(U, 'mase')),
    cu: dmTest(minus(C.m, U.m)), ct: dmTest(minus(C.m, CV.tso)), ut: dmTest(minus(U.m, CV.tso)), co: dmTest(minus(C.m, CV.ref[OLDB].m)) };
}
function drawOpening() {
  const s = $('cg-m').value, k = $('cg-k').value, ks = byMase(), dg = sdig(s);
  const u = ks.map(m => score(RUN[m + '_U'], s)), c = ks.map(m => score(RUN[m + '_C'], s)), x = ks.map(m => NAMES[m]);
  const tr = [{ type: 'bar', x, y: u, name: 'Without covariates', marker: { color: K.light }, hovertemplate: `%{x}, without covariates: %{y:.${dg}f}<extra></extra>` },
    { type: 'bar', x, y: c, name: 'With temperature, price and holiday', marker: { color: K.blue }, hovertemplate: `%{x}, with covariates: %{y:.${dg}f}<extra></extra>` }];
  const shapes = [], ob = score(CV.ref[OLDB], s);
  if (s === 'mase') { const t = mean(CV.tso.filter(v => v !== null)); shapes.push(hl(t, K.red, 'dash')); tr.push(legLine('Operator day-ahead forecast', dash(K.red, 'dash', 1.4))); }
  if (s === 'cov') { shapes.push(hl(0.8, K.navy, 'dash')); tr.push(legLine('Nominal coverage 0.80', dash(K.navy, 'dash', 1.4))); }
  shapes.push(hl(ob, K.green, 'dot')); tr.push(legLine(`Best model of Chapter 10 (${NAMES[OLDB]})`, dash(K.green, 'dot', 1.6)));
  const top = Math.max(...u, ...c, ob, s === 'cov' ? 0.8 : 0) * 1.12;
  plot('cg-c', tr, lay({ barmode: 'group', shapes, margin: { l: 60, r: 14, t: 16, b: 60 },
    xaxis: AX('', { tickangle: -20, tickvals: x, ticktext: ks.map(m => m === k ? `<b>${NAMES[m]}</b>` : NAMES[m]) }),
    yaxis: AX(`${scoreShort(s)}, ${CV.n_orig} origins`, { range: [s === 'cov' ? 0.5 : 0, top] }), legend: Object.assign({}, LEG, { y: -0.38 }) }));
  const G = covGain(k), U = RUN[k + '_U'], C = RUN[k + '_C'];
  out('cg-out', T.opening(NAMES[k], scoreName(s), nf(score(U, s), dg), nf(score(C, s), dg), nf(G.chg, 0), dmTxt(G.cu),
    nf(mean(CV.tso.filter(v => v !== null)), 3), nf(G.mC, 3), dmTxt(G.ct), nf(G.mU, 3), dmTxt(G.ut), NAMES[OLDB], nf(score(CV.ref[OLDB], 'mase'), 3), dmTxt(G.co),
    CMOD.filter(m => { const g = covGain(m); return g.cu.p < 0.05 && g.cu.dbar < 0; }).length, CMOD.length));
}

// ================================================================ THE fev-bench FRONT
const FV = D.fev;
function pareto(rows) {                                 // rows sorted by time; keep each model that beats every faster one
  let best = -Infinity; const keep = [];
  rows.slice().sort((a, b) => a[2] - b[2]).forEach(r => { if (r[1] > best) { keep.push(r); best = r[1]; } });
  return keep;
}
const hrs = s => s < 600 ? `${nf(s, 0)} seconds` : s < 36000 ? `${nf(s / 3600, 1)} hours` : `${nf(s / 3600, 0)} hours`;
function drawFrontier() {
  const b = +$('cf-b').value, B = 10 ** b, rows = FV.rows, front = pareto(rows), inB = rows.filter(r => r[2] <= B);
  $('cf-b-v').textContent = hrs(B);
  const tr = [];
  [[false, 'Commercial use allowed', 'circle', K.blue], [true, 'Non-commercial weights', 'square', K.red]].forEach(([nc, name, sym, c]) => {
    const R = rows.filter(r => r[3] === nc);
    tr.push({ x: R.map(r => r[2]), y: R.map(r => r[1]), mode: 'markers', name, text: R.map(r => r[0]),
      marker: { symbol: sym, size: 8, color: c, opacity: R.map(r => r[2] <= B ? 1 : 0.3) }, hovertemplate: '%{text}: skill %{y:.3f}, %{x:,.0f} s<extra></extra>' });
  });
  tr.push({ x: front.map(r => r[2]), y: front.map(r => r[1]), mode: 'lines', line: { shape: 'hv', color: K.green, width: 1.5 }, name: 'Cost/accuracy front', hoverinfo: 'skip' });
  const OFF = [[40, 30], [25, 52], [45, 28], [-60, -22], [-55, -50], [0, -38], [40, 40], [25, -30]];
  const ann = front.map((r, i) => { const [ax, ay] = OFF[i % OFF.length]; return { x: Math.log10(r[2]), y: r[1], text: r[0], ax, ay, showarrow: true, arrowwidth: 0.8,
    arrowcolor: K.navy, arrowhead: 0, font: { size: 10, color: K.navy }, bgcolor: 'rgba(255,255,255,0.75)' }; });
  if (FV.stat) tr.push({ x: [FV.stat[0]], y: [FV.stat[1]], mode: 'markers', name: 'Statistical ensemble', marker: { symbol: 'diamond', size: 10, color: K.amber },
    hovertemplate: 'Statistical ensemble: skill %{y:.3f}, %{x:,.0f} s<extra></extra>' });
  const ys = rows.map(r => r[1]).concat(FV.stat ? [FV.stat[1]] : []);
  const wide = ($('cf-c').clientWidth || 800) >= 600;
  plot('cf-c', tr, lay({ shapes: [vl(B, K.navy, 'dot')], annotations: wide ? ann : [], margin: { l: 60, r: 14, t: 16, b: 44 },
    xaxis: AX(wide ? 'Total inference time on the 100 tasks (seconds, log scale)' : 'Inference time, 100 tasks (s, log scale)', { type: 'log', exponentformat: 'power', dtick: 1 }),
    yaxis: AX('fev-bench skill score (SQL)', { range: [Math.min(...ys) - 0.02, Math.max(...ys) + 0.05] }), legend: Object.assign({}, LEG, { y: -0.24 }) }));
  const best = inB.slice().sort((a, b2) => b2[1] - a[1])[0], bestC = inB.filter(r => !r[3]).sort((a, b2) => b2[1] - a[1])[0];
  const f0 = front[0], fl = front[front.length - 1];
  out('cf-out', T.frontier(rows.length, rows.filter(r => r[3]).length, front.length, front.map(r => r[0]).join(', '),
    { n: f0[0], s: nf(f0[1], 3), t: hrs(f0[2]) }, { n: fl[0], s: nf(fl[1], 3), t: hrs(fl[2]) },
    FV.stat ? { s: nf(FV.stat[1], 3), t: hrs(FV.stat[0]) } : null,
    hrs(B), inB.length, best ? `${best[0]} (${nf(best[1], 3)})` : 'none', bestC ? `${bestC[0]} (${nf(bestC[1], 3)})` : 'none'));
}

// ================================================================ THE COVARIATES AND THE LOAD
const CD = D.cdat;
const cdDates = CD.load.map((_, i) => addDays(CD.d0, i));
const PERIODS = { all: () => true, winter: d => [12, 1, 2].includes(+d.slice(5, 7)), spring: d => [3, 4, 5].includes(+d.slice(5, 7)),
  summer: d => [6, 7, 8].includes(+d.slice(5, 7)), autumn: d => [9, 10, 11].includes(+d.slice(5, 7)), y2025: d => d.startsWith('2025'), y2026: d => d.startsWith('2026') };
const PERIOD_NAME = { all: 'all days of 2025 and 2026', winter: 'winter days (December to February)', spring: 'spring days (March to May)',
  summer: 'summer days (June to August)', autumn: 'autumn days (September to November)', y2025: 'the days of 2025', y2026: 'the days of 2026' };
function corr(x, y) {
  const mx = mean(x), my = mean(y); let sxy = 0, sxx = 0, syy = 0;
  for (let i = 0; i < x.length; i++) { const a = x[i] - mx, b = y[i] - my; sxy += a * b; sxx += a * a; syy += b * b; }
  return sxy / Math.sqrt(sxx * syy);
}
function polyfit2(x, y) {                               // least squares y = c0 x^2 + c1 x + c2 (centred for stability)
  const mx = mean(x), z = x.map(v => v - mx), S = k => sum(z.map(v => v ** k)), Sy = k => sum(z.map((v, i) => v ** k * y[i]));
  const A = [[S(4), S(3), S(2)], [S(3), S(2), S(1)], [S(2), S(1), x.length]], bb = [Sy(2), Sy(1), Sy(0)];
  const c = window.AITSI.solve(A, bb);
  return t => c[0] * (t - mx) ** 2 + c[1] * (t - mx) + c[2];
}
function covData(p) {
  const f = PERIODS[p], idx = cdDates.map((d, i) => f(d) ? i : -1).filter(i => i >= 0);
  const t = idx.map(i => CD.temp[i]), l = idx.map(i => CD.load[i]), pr = idx.map(i => CD.price[i]);
  const fit = polyfit2(t, l), lo = Math.min(...t), hi = Math.max(...t), tt = range(0, 99, 1).map(i => lo + (hi - lo) * i / 99);
  const yy = tt.map(fit), am = yy.indexOf(Math.min(...yy));
  const set = new Set(idx), hi2 = CD.hday.map((d, i) => set.has(d) ? i : -1).filter(i => i >= 0);
  return { idx, t, l, pr, tt, yy, tmin: tt[am], edge: am === 0 || am === 99, ct: corr(t, l), cpd: corr(pr, l),
    cph: corr(hi2.map(i => CD.hprice[i]), hi2.map(i => CD.hload[i])), n: idx.length };
}
function drawCovData() {
  const p = $('cd-p').value, R = covData(p), dates = R.idx.map(i => dfmt(cdDates[i]));
  plot('cd-a', [{ x: R.t, y: R.l, mode: 'markers', name: 'Daily mean', marker: { size: 5, color: K.blue, opacity: 0.6 }, text: dates,
    hovertemplate: '%{text}: %{x:.1f} °C, %{y:,.0f} MW<extra></extra>' },
  { x: R.tt, y: R.yy, mode: 'lines', name: 'Quadratic fit', line: { color: K.red, width: 2 }, hoverinfo: 'skip' }],
  lay({ xaxis: AX('Mean temperature of seven cities (°C)'), yaxis: AX('Load (MW)'), legend: Object.assign({}, LEG, { y: -0.24 }) }));
  plot('cd-b', [{ x: R.pr, y: R.l, mode: 'markers', name: 'Daily mean', marker: { size: 5, color: K.green, opacity: 0.6 }, text: dates,
    hovertemplate: '%{text}: %{x:.1f} EUR/MWh, %{y:,.0f} MW<extra></extra>' }],
  lay({ xaxis: AX('Day-ahead price (EUR/MWh)'), yaxis: AX('Load (MW)'), legend: Object.assign({}, LEG, { y: -0.24 }) }));
  out('cd-out', T.covData(PERIOD_NAME[p], R.n, nf(R.ct, 2), R.edge ? null : nf(R.tmin, 1), nf(R.cph, 2), nf(R.cpd, 2)));
}

// ================================================================ ABLATION OF THE COVARIATES
const VARS = ['U', 'H', 'T', 'P', 'C'], VLAB = { U: 'none', H: 'holiday', T: 'temperature + holiday', P: 'price + holiday', C: 'temperature, price + holiday' };
const VTICK = { U: 'none', H: 'holiday', T: 'temperature<br>+ holiday', P: 'price<br>+ holiday', C: 'temperature,<br>price<br>+ holiday' };
const ABM = CMOD.filter(k => VARS.every(v => RUN[`${k}_${v}`]));
function drawAblation() {
  const s = $('ab-s').value, dg = sdig(s), xl = VARS.map(v => VTICK[v]);
  const tr = ABM.map(k => ({ x: xl, y: VARS.map(v => score(RUN[`${k}_${v}`], s)), mode: 'lines+markers', name: NAMES[k],
    line: { color: COL[k], width: 2 }, marker: { size: 8, color: COL[k] }, text: VARS.map(v => VLAB[v]), hovertemplate: `${NAMES[k]}, %{text}: %{y:.${dg}f}<extra></extra>` }));
  plot('ab-c', tr, lay({ xaxis: AX('Covariates known over the 24 hours', { tickangle: 0, tickfont: { size: 10, color: K.navy } }),
    yaxis: AX(`${scoreShort(s)}, ${CV.n_orig} origins`), legend: Object.assign({}, LEG, { y: -0.42 }), margin: { l: 60, r: 14, t: 16, b: 50 } }));
  out('ab-out', T.ablation(scoreName(s), ABM.map(k => {
    const v = VARS.map(x => nf(score(RUN[`${k}_${x}`], s), dg));
    const loss = x => perOrigin(RUN[`${k}_${x}`], s);
    return { n: NAMES[k], vals: VARS.map((x, i) => `${VLAB[x]} ${v[i]}`).join(', '),
      th: dmTxt(dmTest(minus(loss('T'), loss('H')))), ct: dmTxt(dmTest(minus(loss('C'), loss('T')))), ph: dmTxt(dmTest(minus(loss('P'), loss('H')))) };
  })));
}

// ================================================================ ONE DAY WITH AND WITHOUT COVARIATES
const DY = D.day, NO = DY.pos.length;
const bestOrigin = k => { const g = RUN[k + '_U'].m.map((v, i) => v - RUN[k + '_C'].m[i]); return g.indexOf(Math.max(...g)); };
const maeOf = (a, y) => mean(y.map((v, i) => Math.abs(v - a[i])));
function dayAt(k, o) {
  const p = DY.pos[o], y = DY.y.slice(p, p + 24), q = v => DY.q[`${k}_${v}`];
  const r = { p, y, tso: DY.tso[o], day: addMin(DY.t0, 60 * p).slice(0, 10), hol: DY.hol[o], mae: {} };
  VARS.forEach(v => { if (q(v)) r.mae[v] = maeOf(q(v)[1][o], y); });
  r.maeT = r.tso && r.tso.every(v => v !== null) ? maeOf(r.tso, y) : null;
  return r;
}
function drawDay() {
  const k = $('dy-k').value, o = +$('dy-o').value, R = dayAt(k, o), c = COL[k] || K.red;
  $('dy-o-v').textContent = `${o + 1} of ${NO}, ${dfmt(R.day)}`;
  const xh = range(-72, -1, 1).map(i => addMin(DY.t0, 60 * (R.p + i))), xf = range(0, 23, 1).map(i => addMin(DY.t0, 60 * (R.p + i)));
  const hist = DY.y.slice(R.p - 72, R.p), tr = [], L = { grid: { rows: 1, columns: 2, pattern: 'independent', xgap: 0.06 }, annotations: [] };
  const all = hist.concat(R.y, ...['U', 'C'].flatMap(v => [DY.q[`${k}_${v}`][0][o], DY.q[`${k}_${v}`][2][o]]), R.tso || []).filter(v => v !== null);
  const ymin = Math.min(...all), ymax = Math.max(...all);
  ['U', 'C'].forEach((v, i) => {
    const Q = DY.q[`${k}_${v}`], a = i ? '2' : '', ax = { xaxis: 'x' + a, yaxis: 'y' + a }, lg = i === 0;
    tr.push(Object.assign({ x: xh, y: hist, mode: 'lines', name: 'Load before the origin', showlegend: lg, line: { color: K.blue, width: 1.1 } }, ax),
      Object.assign({ x: xf, y: Q[2][o], mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' }, ax),
      Object.assign({ x: xf, y: Q[0][o], mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: fillOf(c), name: '10%–90% band', showlegend: lg }, ax),
      Object.assign({ x: xf, y: Q[1][o], mode: 'lines', name: 'Median forecast', showlegend: lg, line: { color: c, width: 1.8 } }, ax),
      Object.assign({ x: xf, y: R.y, mode: 'lines', name: 'Actual load', showlegend: lg, line: { color: K.green, width: 1.5 } }, ax));
    if (R.maeT !== null) tr.push(Object.assign({ x: xf, y: R.tso, mode: 'lines', name: 'Operator forecast', showlegend: lg, line: { color: K.amber, width: 1.3, dash: 'dash' } }, ax));
    L['xaxis' + a] = AX('', { tickformat: '%d %b<br>%Y', dtick: ($('dy-c').clientWidth || 800) < 600 ? 2 * 86400000 : 86400000, tickangle: 0, tickfont: { size: 10, color: K.navy } });
    L['yaxis' + a] = AX(i ? '' : 'MW', { range: [ymin - 150, ymax + 150], showticklabels: !i, tickfont: { size: 10, color: K.navy } });
    L.annotations.push({ text: i ? 'With covariates' : 'Without covariates', xref: `x${a} domain`, yref: `y${a} domain`, x: 0.5, y: 1.1, showarrow: false, font: { size: 12, color: K.navy } });
  });
  plot('dy-c', tr, lay(Object.assign(L, { margin: { l: 56, r: 10, t: 28, b: 50 }, legend: Object.assign({}, LEG, { y: -0.2 }) })));
  const vs = ['T', 'P', 'H'].filter(v => R.mae[v] !== undefined).map(v => `${VLAB[v]} ${big(R.mae[v])} MW`);
  out('dy-out', T.day(NAMES[k], o + 1, NO, dfmt(R.day), R.hol, big(R.mae.U), big(R.mae.C), R.maeT === null ? null : big(R.maeT), vs.join(', '),
    o === bestOrigin(k)));
}

// ================================================================ PRICE FORECASTS IN 2016
const EP = D.epf, ELAB = EP.labs, eDates = range(0, EP.nd - 1, 1).map(i => addDays(EP.d0, i));
const ECOL = l => l.includes('Chronos') ? K.red : l.startsWith('LEAR') ? K.green : l.includes('TimesFM') ? K.purple : K.amber;
const MK = { both: 'France and Belgium', FR: 'France', BE: 'Belgium' };
function epfDays(per) {
  if (per === 'all') return eDates.map((_, i) => i);
  if (per.startsWith('Q')) { const q = +per.slice(1); return eDates.map((d, i) => Math.ceil(+d.slice(5, 7) / 3) === q ? i : -1).filter(i => i >= 0); }
  return eDates.map((d, i) => +d.slice(5, 7) === +per ? i : -1).filter(i => i >= 0);
}
const perName = per => per === 'all' ? '2016' : per.startsWith('Q') ? `quarter ${per.slice(1)} of 2016` : `${MON[+per - 1]} 2016`;
function dayLoss(lab, mk, idx) { const e = EP.e[lab]; return idx.map(i => mk === 'FR' ? e[0][i] : mk === 'BE' ? e[1][i] : e[0][i] + e[1][i]); }
function epfMae(mk, idx) { const r = {}; ELAB.forEach(l => { r[l] = sum(dayLoss(l, mk, idx)) / (24 * idx.length * (mk === 'both' ? 2 : 1)); }); return r; }
function drawEpfMae() {
  const mk = $('em-mk').value, per = $('em-p').value, idx = epfDays(per), M = epfMae(mk, idx);
  const labs = ELAB.slice().sort((a, b) => M[a] - M[b]), x = labs.map(l => M[l]);
  const tr = [{ type: 'bar', orientation: 'h', x, y: labs, marker: { color: labs.map(ECOL) }, text: x.map(v => nf(v, 2)), textposition: 'outside', cliponaxis: false,
    showlegend: false, hovertemplate: '%{y}: %{x:.3f} EUR/MWh<extra></extra>' },
  legBox('Chronos, with covariates', K.red), legBox('LEAR (Lago et al. 2021)', K.green), legBox('TimesFM 2.5, price only', K.purple), legBox('Naive and LightGBM', K.amber)];
  plot('em-c', tr, lay({ margin: { l: 10, r: 40, t: 16, b: 44 }, xaxis: AX(`MAE, ${perName(per)}, ${MK[mk]} (EUR/MWh)`, { range: [0, 1.15 * Math.max(...x)] }),
    yaxis: AX('', { autorange: 'reversed' }), legend: Object.assign({}, LEG, { y: -0.22 }) }));
  const rp = EP.rep;
  out('em-out', T.epfMae(perName(per), MK[mk], idx.length, labs.map(l => `${l} ${nf(M[l], 2)}`).join(', '),
    nf(100 * (1 - M['Chronos-2'] / M.LEAR), 0), nf(100 * (1 - M['Chronos-3 base joint'] / M.LEAR), 0),
    { fr: nf(rp.ours.FR, 2), be: nf(rp.ours.BE, 2), pfr: nf(rp.pub_lear.FR, 2), pbe: nf(rp.pub_lear.BE, 2), n: rp.n_days }));
}

// ================================================================ TESTS BETWEEN THE PRICE MODELS
function epfDm(mk, idx) {                               // P[i][j]: one-sided p-value, H1: row model more accurate than column model
  const M = epfMae(mk, idx), labs = ELAB.slice().sort((a, b) => M[a] - M[b]), L = {};
  labs.forEach(l => { L[l] = dayLoss(l, mk, idx); });
  const P = labs.map(a => labs.map(b => { if (a === b) return null; const r = dmTest(minus(L[b], L[a])); return r.hln > 0 ? r.p / 2 : 1 - r.p / 2; }));
  return { labs, P, L };
}
function drawEpfDm() {
  const mk = $('ed-mk').value, per = $('ed-p').value, idx = epfDays(per), R = epfDm(mk, idx), n = R.labs.length;
  plot('ed-c', [{ type: 'heatmap', z: R.P.map(r => r.map(v => v === null ? null : Math.min(v, 0.1))), x: R.labs, y: R.labs, zmin: 0, zmax: 0.1,
    colorscale: [[0, K.green], [0.5, '#F4D03F'], [1, K.red]], customdata: R.P, xgap: 1, ygap: 1,
    hovertemplate: 'Row %{y} against column %{x}: p = %{customdata:.4f}<extra></extra>',
    colorbar: { title: { text: 'One-sided p-value', side: 'right', font: { size: 11, color: K.navy } }, thickness: 12, len: 0.9, tickfont: { size: 10, color: K.navy } } }],
  lay({ margin: { l: 10, r: 10, t: 12, b: 10 }, xaxis: AX('Model in the column', { tickangle: -50, tickfont: { size: 10, color: K.navy }, side: 'bottom' }),
    yaxis: AX('Model in the row', { autorange: 'reversed', tickfont: { size: 10, color: K.navy } }) }));
  let sig = 0; R.P.forEach(r => r.forEach(v => { if (v !== null && v < 0.05) sig++; }));
  const pv = (a, b) => R.P[R.labs.indexOf(a)][R.labs.indexOf(b)];
  const mks = mk === 'both' ? ['FR', 'BE'] : [mk];
  const jo = ['Chronos-2', 'Chronos-3 base', 'LEAR'].map(m => `${m}: ` + mks.map(x => {
    const es = dayLoss(m, x, idx), ej = dayLoss(m + ' joint', x, idx), r = dmTest(minus(ej, es));
    return `${MK[x]} ${nf(100 * (sum(ej) / sum(es) - 1), 1)}% (${p3(r.p)})`; }).join(', '));
  out('ed-out', T.epfDm(perName(per), MK[mk], idx.length, sig, n * (n - 1), p3(pv('Chronos-2', 'LEAR')), p3(pv('Chronos-3 base joint', 'Chronos-2')), jo));
}

// ================================================================ SCALING INSIDE MODEL FAMILIES ON fev-bench
const FAM = FV.size, FAMS = Object.keys(FAM), PAL = [K.blue, K.red, K.green, K.amber, K.purple, K.orange];
function olsSlope(x, y) { const mx = mean(x), my = mean(y); let a = 0, b = 0; x.forEach((v, i) => { a += (v - mx) * (y[i] - my); b += (v - mx) ** 2; }); return { b: a / b, a: my - a / b * mx }; }
function famFit(f, drop) {
  const m = Object.entries(FAM[f]).map(([n, v]) => ({ n, p: v.params_M, s: v.skill })).sort((a, b) => a.p - b.p);
  const use = m.slice(0, Math.max(2, m.length - drop));
  return { m, use, fit: olsSlope(use.map(r => Math.log10(r.p)), use.map(r => r.s)) };
}
function drawSize() {
  const drop = +$('cs-d').value, tr = [];
  FAMS.forEach((f, i) => {
    const R = famFit(f, drop), c = PAL[i % PAL.length], x0 = R.use[0].p, x1 = R.use[R.use.length - 1].p;
    tr.push({ x: R.m.map(r => r.p), y: R.m.map(r => r.s), mode: 'lines+markers', name: f, line: { color: c, width: 1.8 }, marker: { size: 7, color: c },
      text: R.m.map(r => r.n), hovertemplate: '%{text}: %{x:,.1f} million parameters, skill %{y:.3f}<extra></extra>' });
    tr.push({ x: [x0, x1], y: [x0, x1].map(v => R.fit.a + R.fit.b * Math.log10(v)), mode: 'lines', showlegend: false,
      line: { color: c, width: 1.2, dash: 'dash' }, hoverinfo: 'skip' });
  });
  tr.push(legLine('Log-linear fit on the members used', dash(K.navy, 'dash', 1.2)));
  plot('cs-c', tr, lay({ xaxis: AX('Parameters (millions, log scale)', { type: 'log', dtick: 1 }), yaxis: AX('fev-bench skill score (SQL)'), legend: Object.assign({}, LEG, { y: -0.24 }) }));
  out('cs-out', T.size(drop, FAMS.map(f => { const R = famFit(f, drop); return { f, n: R.use.length, N: R.m.length, b: nf(R.fit.b, 3),
    lo: `${R.m[0].n} ${nf(R.m[0].s, 3)}`, hi: `${R.m[R.m.length - 1].n} ${nf(R.m[R.m.length - 1].s, 3)}` }; })));
}

// ================================================================ THE SEVEN SERIES (once the ser caches exist)
const SR = D.ser, CO = D.cost;
const SSER = SR ? SR.series : [];
const subsetOf = v => v.startsWith('drop_') ? SSER.filter(s => s !== v.slice(5)) : SSER;
const subsetName = v => v === 'all' ? 'all seven series' : `six series, without ${SR.short[v.slice(5)]}`;
const agg = (k, ss, m) => gmean(ss.map(s => SR.rel[k][s][m]));
const SHOW = ['comb', 'bolt_base', 'timesfm25', 'moirai2', 'chronos2', 'timesfm3', 'tirex2', 't0gamma', 'c3_base', 'ts_209m', 'toto_313m'];
const serCol = k => k === 'comb' ? K.amber : (SR && SR.old.includes(k)) ? K.blue : K.red;
function twoBars(id, rows, panels, colOf, legend) {      // two horizontal bar panels sharing the model axis
  const tr = [], L = { annotations: [], shapes: [] };
  const narrow = ($(id).clientWidth || 800) < 560;          // phones: the panels one above the other
  panels.forEach((P, j) => {
    const x = rows.map(P.f), a = j ? '2' : '', ya = narrow && j ? 'y2' : 'y';
    tr.push({ type: 'bar', orientation: 'h', x, y: rows.map(P.lab), xaxis: 'x' + a, yaxis: ya, marker: { color: rows.map(colOf) }, text: x.map(z => nf(z, P.d)),
      textposition: 'outside', cliponaxis: false, showlegend: false, hovertemplate: `%{y}: %{x:.${P.d}f}<extra></extra>` });
    L['xaxis' + a] = AX(P.title, { domain: narrow ? [0, 1] : j ? [0.55, 1] : [0, 0.45], range: [0, 1.22 * Math.max(...x, P.ref || 0)], anchor: ya });
    L.annotations.push({ text: P.head, xref: `x${a} domain`, yref: 'paper', x: 0.5, y: narrow ? (j ? 0.45 : 1.04) : 1.06, showarrow: false, font: { size: 12, color: K.navy } });
    if (P.ref) L.shapes.push({ type: 'line', xref: 'x' + a, yref: narrow ? (j ? 'y2 domain' : 'y domain') : 'paper', x0: P.ref, x1: P.ref, y0: 0, y1: 1, layer: 'below', line: dash(K.navy, 'dash', 1) });
  });
  L.yaxis = AX('', { autorange: 'reversed', tickfont: { size: 10, color: K.navy } });
  if (narrow) {
    L.yaxis.domain = [0.6, 1];
    L.yaxis2 = AX('', { autorange: 'reversed', tickfont: { size: 10, color: K.navy }, domain: [0, 0.4] });
    L.height = 640;
    $(id).style.height = '640px';
  }
  plot(id, tr.concat(legend || []), lay(Object.assign(L, { margin: { l: 10, r: 40, t: 26, b: 44 }, legend: Object.assign({}, LEG, { y: narrow ? -0.12 : -0.2 }) })));
}
function drawSer() {
  const v = $('sr-s').value, ss = subsetOf(v), show = SHOW.filter(k => SR.rel[k]);
  twoBars('sr-c', show, [['mase', 'MASE'], ['wql', 'WQL']].map(([m, lab]) => ({ f: k => agg(k, ss, m), lab: k => NAMES[k], d: 3, ref: 1,
    title: `Geometric mean, ${ss.length} series`, head: `Relative ${lab}` })), serCol,
  [legBox('Statistical combination (Chapter 2)', K.amber), legBox('Models of Chapter 10', K.blue), legBox('2026 models', K.red)]);
  const all = SR.models.filter(k => !SR.stats.includes(k) || k === 'comb');
  const best = m => all.slice().sort((a, b) => agg(a, ss, m) - agg(b, ss, m))[0];
  out('sr-out', T.ser(subsetName(v), show.map(k => `${NAMES[k]} ${nf(agg(k, ss, 'mase'), 3)} / ${nf(agg(k, ss, 'wql'), 3)}`).join(', '),
    NAMES[best('mase')], nf(agg(best('mase'), ss, 'mase'), 3), NAMES[best('wql')], nf(agg(best('wql'), ss, 'wql'), 3)));
}

// ================================================================ MODEL SIZE AND ACCURACY ON THE SEVEN SERIES
function famSlopes(ss, m) {
  const r = {};
  Object.entries(SR.families).forEach(([f, ks]) => {
    const kk = ks.filter(k => SR.rel[k] && SR.params[k]);
    if (kk.length >= 2) r[f] = { kk, fit: olsSlope(kk.map(k => Math.log10(SR.params[k])), kk.map(k => Math.log10(agg(k, ss, m)))) };
  });
  return r;
}
function drawScale() {
  const v = $('sl-s').value, m = $('sl-m').value, ss = subsetOf(v), F = famSlopes(ss, m), tr = [];
  Object.entries(F).forEach(([f, R]) => tr.push({ x: R.kk.map(k => SR.params[k]), y: R.kk.map(k => agg(k, ss, m)), mode: 'lines+markers', name: f,
    line: { color: FAMCOL[f] || K.teal, width: 1.8 }, marker: { size: 7, color: FAMCOL[f] || K.teal }, text: R.kk.map(k => NAMES[k]),
    hovertemplate: `%{text}: %{x:,.1f} million parameters, relative ${m.toUpperCase()} %{y:.3f}<extra></extra>` }));
  plot('sl-c', tr, lay({ xaxis: AX('Parameters (millions, log scale)', { type: 'log', dtick: 1 }), yaxis: AX(`Relative ${m.toUpperCase()}, geometric mean over ${ss.length} series`),
    legend: Object.assign({}, LEG, { y: -0.24 }) }));
  out('sl-out', T.scale(subsetName(v), m.toUpperCase(), Object.entries(F).filter(([, R]) => R.kk.length >= 3).map(([f, R]) =>
    ({ f, n: R.kk.length, b: nf(R.fit.b, 3), fac: nf(10 ** R.fit.b, 3), pct: (R.fit.b > 0 ? '+' : '') + nf(100 * (10 ** R.fit.b - 1), 1) }))));
}

// ================================================================ COST AND ACCURACY ON A LAPTOP
function costFront() {
  const ks = Object.keys(CO.ms).filter(k => SR.rel[k]), w = k => agg(k, SSER, 'wql');
  const order = ks.slice().sort((a, b) => CO.ms[a] - CO.ms[b]), front = []; let best = Infinity;
  order.forEach(k => { if (w(k) < best) { front.push(k); best = w(k); } });
  return { ks, order, front, w };
}
function drawCost() {
  const b = +$('cp-b').value, B = 10 ** b, R = costFront(), tr = [], fam = {};
  $('cp-b-v').textContent = `${B < 10 ? nf(B, 1) : big(B)} ms`;
  Object.entries(SR.families).forEach(([f, ks]) => ks.forEach(k => { fam[k] = f; }));
  Object.keys(SR.families).forEach(f => { const kk = R.ks.filter(k => fam[k] === f); if (kk.length) tr.push({ x: kk.map(k => CO.ms[k]), y: kk.map(R.w), mode: 'markers', name: f,
    marker: { size: 9, color: FAMCOL[f], opacity: kk.map(k => CO.ms[k] <= B ? 1 : 0.3) }, text: kk.map(k => NAMES[k]), hovertemplate: '%{text}: %{x:.1f} ms, relative WQL %{y:.3f}<extra></extra>' }); });
  R.ks.filter(k => !fam[k]).forEach(k => tr.push({ x: [CO.ms[k]], y: [R.w(k)], mode: 'markers', name: NAMES[k], marker: { symbol: 'diamond', size: 10, color: COL[k] || K.teal, opacity: CO.ms[k] <= B ? 1 : 0.3 },
    hovertemplate: `${NAMES[k]}: %{x:.1f} ms, relative WQL %{y:.3f}<extra></extra>` }));
  tr.push({ x: R.front.map(k => CO.ms[k]), y: R.front.map(R.w), mode: 'lines', line: { shape: 'hv', color: K.green, width: 1.5 }, name: 'Cost/accuracy front', hoverinfo: 'skip' });
  const OFF = [[30, -30], [-30, 32], [35, 30], [-40, -30]];
  const ann = R.front.map((k, i) => { const [ax, ay] = OFF[i % OFF.length]; return { x: Math.log10(CO.ms[k]), y: R.w(k), text: NAMES[k], ax, ay, showarrow: true, arrowwidth: 0.8,
    arrowcolor: K.navy, arrowhead: 0, font: { size: 10, color: K.navy }, bgcolor: 'rgba(255,255,255,0.75)' }; });
  plot('cp-c', tr, lay({ shapes: [vl(B, K.navy, 'dot')], annotations: ($('cp-c').clientWidth || 800) >= 600 ? ann : [], xaxis: AX('Processor time per forecast (ms, log scale)', { type: 'log' }),
    yaxis: AX('Relative WQL, 7 series'), legend: Object.assign({}, LEG, { y: -0.24 }) }));
  const inB = R.ks.filter(k => CO.ms[k] <= B).sort((a, c) => R.w(a) - R.w(c)), f0 = R.order[0], f1 = R.order[R.order.length - 1];
  out('cp-out', T.cost(R.front.map(k => NAMES[k]).join(', '), NAMES[f0], NAMES[f1], nf(CO.ms[f1] / CO.ms[f0], 0),
    ['ts_5m', 'c3_small', 'toto_1b'].filter(k => CO.ms[k]).map(k => `${NAMES[k]} ${nf(CO.ms[k], 1)} ms`).join(', '),
    `${B < 10 ? nf(B, 1) : big(B)} ms`, inB.length, inB.length ? `${NAMES[inB[0]]} (relative WQL ${nf(R.w(inB[0]), 3)})` : 'none', CO.n_fc));
}

// ================================================================ FINE-TUNED AGAINST ZERO-SHOT
const FT = D.ft, FTK = ['snaive', 'bolt_base', 'moirai2', 'zs_U', 'lora_U', 'full_U', 'zs_C', 'lora_C'];
const FTL = { snaive: 'Seasonal naive', bolt_base: 'Chronos-Bolt base (Ch. 10)', moirai2: 'Moirai 2.0 (Ch. 10)', zs_U: 'Chronos-2 zero-shot',
  lora_U: 'Chronos-2 LoRA', full_U: 'Chronos-2 all weights', zs_C: 'Chronos-2 zero-shot, covariates', lora_C: 'Chronos-2 LoRA, covariates' };
const ftCol = k => k === 'snaive' ? K.amber : (k === 'bolt_base' || k === 'moirai2') ? K.blue : k.startsWith('zs') ? K.light : K.red;
function drawFt() {
  const s = $('ft-s').value, ks = FTK.filter(k => FT.runs[k]);
  twoBars('ft-c', ks, ['mase', s].map(sc => ({ f: k => score(FT.runs[k], sc), lab: k => FTL[k], d: sdig(sc), title: `${scoreShort(sc)}, ${CV.n_orig} origins`,
    head: scoreShort(sc) })), ftCol, [legBox('Fine-tuned', K.red), legBox('Zero-shot', K.light), legBox('Chapter 10', K.blue), legBox('Seasonal naive', K.amber)]);
  out('ft-out', T.ft(scoreName(s), Object.keys(FT.info).map(m => {
    const R = FT.runs[m], Z = FT.runs['zs_' + m.slice(-1)], I = FT.info[m];
    return { n: FTL[m], mase: nf(score(R, 'mase'), 3), zs: nf(score(Z, 'mase'), 3), s: nf(score(R, s), sdig(s)), zss: nf(score(Z, s), sdig(s)),
      dm: dmTxt(dmTest(minus(perOrigin(R, s), perOrigin(Z, s)))), dmM: dmTxt(dmTest(minus(R.m, Z.m))), dmm: dmTxt(dmTest(minus(R.m, FT.runs.moirai2.m))), min: nf(I.secs_fit / 60, 1),
      par: big(I.n_trainable) };
  })));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const first = [];
  if (has('cov_gain')) { on(['cg-m', 'cg-k'], drawOpening); P('cg-play', 'cg-k', byMase(), 1600); first.push(drawOpening); }
  if (has('cat_frontier')) { const s = $('cf-b'); on(['cf-b'], drawFrontier); P('cf-play', 'cf-b', range(+s.min, +s.max, 0.2), 500); first.push(drawFrontier); }
  if (has('cov_data')) { on(['cd-p'], drawCovData); P('cd-play', 'cd-p', Object.keys(PERIODS), 1600); first.push(drawCovData); }
  if (has('cov_ablation')) { on(['ab-s'], drawAblation); P('ab-play', 'ab-s', SCORES, 1400); first.push(drawAblation); }
  if (has('cov_day')) { const s = $('dy-o'); s.max = NO - 1; s.value = bestOrigin($('dy-k').value);
    on(['dy-k', 'dy-o'], drawDay); P('dy-play', 'dy-o', range(0, NO - 1, 1), 700); first.push(drawDay); }
  if (has('epf_mae')) { on(['em-mk', 'em-p'], drawEpfMae); P('em-play', 'em-p', ['all'].concat(range(1, 12, 1).map(String)), 1300); first.push(drawEpfMae); }
  if (has('epf_dm')) { on(['ed-mk', 'ed-p'], drawEpfDm); P('ed-play', 'ed-p', ['all', 'Q1', 'Q2', 'Q3', 'Q4'], 1800); first.push(drawEpfDm); }
  if (has('cat_size')) { on(['cs-d'], drawSize); P('cs-play', 'cs-d', ['0', '1', '2'], 1800); first.push(drawSize); }
  if (SR && has('ser')) { on(['sr-s'], drawSer); P('sr-play', 'sr-s', ['all'].concat(SSER.map(s => 'drop_' + s)), 1500); first.push(drawSer); }
  if (SR && has('scale')) { on(['sl-s', 'sl-m'], drawScale); P('sl-play', 'sl-s', ['all'].concat(SSER.map(s => 'drop_' + s)), 1500); first.push(drawScale); }
  if (SR && CO && has('cpu_front')) { const s = $('cp-b'); on(['cp-b'], drawCost); P('cp-play', 'cp-b', range(+s.min, +s.max, 0.1), 500); first.push(drawCost); }
  if (FT && has('ft')) { on(['ft-s'], drawFt); P('ft-play', 'ft-s', SCORES.slice(1), 1400); first.push(drawFt); }
  first.forEach(f => f());
}
window.CH11 = { score, covGain, pareto, covData, epfMae, epfDm, famFit, dayAt, bestOrigin, dmTest, agg: (k, m) => agg(k, SSER, m),
  famSlopes: m => famSlopes(SSER, m), costFront: () => (SR && CO ? costFront() : null) };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('cov_gain')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
