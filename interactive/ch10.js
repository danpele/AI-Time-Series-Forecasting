// Chapter 10 interactive page (time series foundation models I: pretraining, tokenisation and zero-shot forecasting):
// one block per data chart of the lecture. The zero-shot forecasts and their scores come from interactive/ch10_data.js
// (Quantlets/Ch_10/export_interactive.py, from the cached runs of the chapter's code); the Chronos tokens, KernelSynth
// draws, TSMixup mixtures, geometric means over subsets of series, coverage of quantile bands and context-length
// summaries are computed in the browser. A block is drawn only when its data and its block exist.
(function () {
'use strict';
const { mean, nf, $, AX: AX0, layout, plot, out, Player, range, vline, hline, rng } = window.AITSI;
const D = window.CH10_DATA, T = window.CH10_TEXT;
const AX = (t, e) => AX0(t, Object.assign({ zeroline: false }, e));

// ---------------------------------------------------------------- colours and names of generate_all_charts.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44' };
const COL = { snaive: K.amber, ets: K.green, theta: K.amber, arima: K.purple, comb: K.orange, bolt_base: K.red,
  timesfm25: K.blue, moirai2: K.teal, bolt_tiny: K.amber, bolt_mini: K.orange, bolt_small: K.purple, t5_small: K.green };
const SC = D.sc, NAMES = SC.names, SER = SC.series, SHORT = SC.short;
const STATS = ['ets', 'theta', 'arima', 'comb'], FMS = ['bolt_base', 'timesfm25', 'moirai2'];
const BOLTS = ['bolt_tiny', 'bolt_mini', 'bolt_small', 'bolt_base'];
const LEG = { orientation: 'h', x: 0, xanchor: 'left', y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 }, traceorder: 'normal' };
const lay = extra => layout(Object.assign({ legend: LEG, margin: { l: 60, r: 14, t: 26, b: 44 } }, extra));
const sub = t => ({ text: t, font: { size: 12, color: K.navy } });
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const dfmt = s => { const [y, m, d] = s.slice(0, 10).split('-'); return `${+d} ${MON[+m - 1]} ${y}`; };
const addMin = (s, k) => new Date(Date.parse(s.replace(' ', 'T').slice(0, 19) + 'Z') + k * 6e4).toISOString().slice(0, 19).replace('T', ' ');
const addDays = (s, k) => addMin(s.slice(0, 10) + ' 00:00:00', 1440 * k).slice(0, 10);
const addMonths = (s, k) => { const y = +s.slice(0, 4), m = +s.slice(5, 7) - 1 + k; return `${y + Math.floor(m / 12)}-${String(m % 12 + 1).padStart(2, '0')}-01`; };
const gmean = a => Math.exp(mean(a.map(Math.log)));
const p3 = p => p < 0.001 ? 'p < 0.001' : `p = ${nf(p, 3)}`;
const has = id => typeof document !== 'undefined' && document.getElementById && !!document.getElementById(id);
const big = v => Math.round(v).toLocaleString('en');

// ---------------------------------------------------------------- subsets of the seven series
// 'all', 'unseen' (no model declares an overlap), 'drop_<series>' (one series left out)
const UNSEEN = SER.filter(s => SC.leak[s].every(v => v === 'no'));
function subset(v) {
  if (v === 'unseen') return UNSEEN;
  if (v.startsWith('drop_')) return SER.filter(s => s !== v.slice(5));
  return SER;
}
const subsetName = v => v === 'all' ? 'all seven series' : v === 'unseen' ? `the series no model declares (${UNSEEN.map(s => SHORT[s]).join(', ')})`
  : `six series, without ${SHORT[v.slice(5)]}`;
const relAgg = (k, ss, m) => gmean(ss.map(s => SC.rel[k][s][m]));
const SUBSET_OPTS = ['all', 'unseen'].concat(SER.map(s => 'drop_' + s));

// ================================================================ OPENING: GEOMETRIC MEANS OF RELATIVE SCORES
const ORDER = STATS.concat(FMS);
function opening(v) {
  const ss = subset(v);
  return ORDER.map(k => ({ k, mase: relAgg(k, ss, 'mase'), wql: relAgg(k, ss, 'wql') }));
}
function drawOpening() {
  const v = $('op-s').value, R = opening(v);
  [['op-a', 'mase', 'MASE'], ['op-b', 'wql', 'WQL']].forEach(([id, m, lab]) => {
    const x = R.map(r => r[m]), y = R.map(r => NAMES[r.k]);
    plot(id, [{ type: 'bar', orientation: 'h', x, y, marker: { color: R.map(r => COL[r.k]) }, text: x.map(z => nf(z, 3)),
      textposition: 'outside', cliponaxis: false, showlegend: false, hovertemplate: '%{y}: %{x:.3f}<extra></extra>' }],
    lay({ margin: { l: 10, r: 40, t: 26, b: 44 }, title: sub(`Relative ${lab}`), shapes: [Object.assign(vline(1, K.navy, 'dash'), { line: { color: K.navy, width: 1, dash: 'dash' } })],
      xaxis: AX(`Geometric mean, ${subset(v).length} series`, { range: [0, 1.18 * Math.max(...x, 1)] }),
      yaxis: AX('', { autorange: 'reversed' }) }));
  });
  const best = m => R.filter(r => STATS.includes(r.k)).sort((a, b) => a[m] - b[m])[0];
  out('op-out', T.opening(subsetName(v), R.map(r => ({ n: NAMES[r.k], m: nf(r.mase, 3), w: nf(r.wql, 3) })),
    { bm: NAMES[best('mase').k], bmv: nf(best('mase').mase, 3), bw: NAMES[best('wql').k], bwv: nf(best('wql').wql, 3) }));
}

// ================================================================ MODEL SIZE
function drawSizes() {
  const v = $('sz-s').value, ss = subset(v), P = SC.params, tr = [];
  [['wql', 'circle', 'solid'], ['mase', 'square', 'dash']].forEach(([m, sym, dash]) => {
    tr.push({ x: BOLTS.map(k => P[k]), y: BOLTS.map(k => relAgg(k, ss, m)), mode: 'lines+markers', name: `Chronos-Bolt, relative ${m.toUpperCase()}`,
      line: { color: K.red, dash, width: 1.6 }, marker: { symbol: sym, size: 7, color: K.red } });
    ['timesfm25', 'moirai2'].forEach(k => tr.push({ x: [P[k]], y: [relAgg(k, ss, m)], mode: 'markers', name: `${NAMES[k]}, relative ${m.toUpperCase()}`,
      marker: { symbol: sym, size: 9, color: COL[k] } }));
  });
  plot('sz-c', tr, lay({ xaxis: AX('Parameters (millions, log scale)', { type: 'log', tickvals: [9, 21, 48, 100, 205], ticktext: ['9', '21', '48', '100', '205'] }),
    yaxis: AX(`Geometric mean over ${ss.length} series`), legend: Object.assign({}, LEG, { y: -0.34 }) }));
  out('sz-out', T.sizes(subsetName(v), BOLTS.map(k => ({ n: NAMES[k], p: P[k], w: nf(relAgg(k, ss, 'wql'), 3), m: nf(relAgg(k, ss, 'mase'), 3) })),
    ['timesfm25', 'moirai2'].map(k => ({ n: NAMES[k], p: P[k], w: nf(relAgg(k, ss, 'wql'), 3), m: nf(relAgg(k, ss, 'mase'), 3) }))));
}

// ================================================================ TSMIXUP
function gammaDraw(a, z) {                               // Marsaglia–Tsang, shape a >= 1, scale 1
  const d = a - 1 / 3, c = 1 / Math.sqrt(9 * d);
  for (;;) { let x, v; do { x = z(); v = 1 + c * x; } while (v <= 0); v = v * v * v; const u = z.u();
    if (u < 1 - 0.0331 * x ** 4 || Math.log(u) < 0.5 * x * x + d * (1 - v + Math.log(v))) return d * v; }
}
function dirichlet(seed, alpha = 1.5, k = 3) { const z = rng(seed), g = Array.from({ length: k }, () => gammaDraw(alpha, z)), s = g.reduce((a, b) => a + b, 0); return g.map(x => x / s); }
const MX = D.mix;
function mixture(draw) {
  const lam = draw === 0 ? MX.lam : dirichlet(2026 + draw);
  const mix = MX.parts[0].map((_, t) => lam.reduce((a, l, i) => a + l * MX.parts[i][t], 0));
  return { lam, mix };
}
function drawMix() {
  const dr = +$('mx-d').value, R = mixture(dr), x = range(0, 511, 1), cl = [K.blue, K.green, K.amber];
  const tr = MX.parts.map((p, i) => ({ x, y: p, mode: 'lines', name: `${MX.names[i]}, scaled (weight ${nf(R.lam[i], 2)})`, line: { color: cl[i], width: 0.9 }, opacity: 0.9 }));
  tr.push({ x, y: R.mix, mode: 'lines', name: 'TSMixup series', line: { color: K.red, width: 1.8 } });
  plot('mx-c', tr, lay({ xaxis: AX('Time step (hours)'), yaxis: AX('Mean-scaled value') }));
  const imax = R.lam.indexOf(Math.max(...R.lam));
  out('mx-out', T.mix(dr === 0 ? 'the draw of the slide' : `Dirichlet draw ${dr}`, R.lam.map((l, i) => `${MX.names[i]} ${nf(l, 3)}`).join(', '),
    MX.names[imax], nf(R.lam[imax], 3)));
}

// ================================================================ KERNELSYNTH
const KS = D.ks, NKS = 1024;
function bank(n) {
  const t = Float64Array.from({ length: n }, (_, i) => i / (n - 1));
  const fill = f => { const M = new Float64Array(n * n); for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) M[i * n + j] = f(t[i], t[j], i, j); return M; };
  return {
    'Constant': () => fill(() => 1), 'White noise': () => fill((a, b, i, j) => i === j ? 0.1 : 0),
    'Linear': () => fill((a, b) => (a - 0.5) * (b - 0.5) * 4),
    'RBF (0.1)': () => fill((a, b) => Math.exp(-((a - b) ** 2) / (2 * 0.01))), 'RBF (1.0)': () => fill((a, b) => Math.exp(-((a - b) ** 2) / 2)),
    'Rational quadratic': () => fill((a, b) => 1 / (1 + (a - b) ** 2 / (2 * 0.01))),
    'Periodic (24)': () => fill((a, b) => Math.exp(-2 * Math.sin(Math.PI * Math.abs(a - b) * n / 24) ** 2)),
    'Periodic (168)': () => fill((a, b) => Math.exp(-2 * Math.sin(Math.PI * Math.abs(a - b) * n / 168) ** 2)),
  };
}
function cholDraw(Km, n, z) {                            // x = L e with K = L L' (jitter as in kernelsynth)
  let tr = 0; for (let i = 0; i < n; i++) tr += Km[i * n + i];
  const jit = 1e-6 + 1e-4 * tr / n;
  for (let i = 0; i < n; i++) Km[i * n + i] += jit;
  for (let j = 0; j < n; j++) {
    let s = Km[j * n + j]; for (let k = 0; k < j; k++) s -= Km[j * n + k] ** 2;
    const d = Math.sqrt(Math.max(s, 1e-12)); Km[j * n + j] = d;
    for (let i = j + 1; i < n; i++) { let v = Km[i * n + j]; for (let k = 0; k < j; k++) v -= Km[i * n + k] * Km[j * n + k]; Km[i * n + j] = v / d; }
  }
  const e = Array.from({ length: n }, z), x = new Float64Array(n);
  for (let i = 0; i < n; i++) { let v = 0; for (let k = 0; k <= i; k++) v += Km[i * n + k] * e[k]; x[i] = v; }
  return x;
}
function kernelsynth(seed, n = NKS, J = 5) {
  const z = rng(seed), B = bank(n), names = Object.keys(B), pick = () => names[Math.floor(z.u() * names.length)];
  const j = 1 + Math.floor(z.u() * J), first = pick();
  let Km = B[first](), label = first;
  for (let i = 1; i < j; i++) {
    const nm = pick(), M = B[nm]();
    if (z.u() < 0.5) { for (let q = 0; q < Km.length; q++) Km[q] += M[q]; label = `${label} + ${nm}`; }
    else { for (let q = 0; q < Km.length; q++) Km[q] *= M[q]; label = `(${label}) × ${nm}`; }
  }
  return { x: Array.from(cholDraw(Km, n, z)), label, j };
}
const ksCache = {};
function ksDraws(dr) {
  if (dr === 0) return KS.x.map((x, i) => ({ x, label: KS.labels[i].replace(/ x /g, ' × '), j: KS.j[i] }));
  if (!ksCache[dr]) ksCache[dr] = [0, 1, 2, 3].map(i => kernelsynth(1000 * dr + i));
  return ksCache[dr];
}
function drawKs() {
  const dr = +$('ks-d').value, S = ksDraws(dr), cl = [K.blue, K.red, K.green, K.amber], x = range(0, NKS - 1, 1), tr = [];
  const L = { grid: { rows: 2, columns: 2, pattern: 'independent', xgap: 0.12, ygap: 0.3 }, showlegend: false, annotations: [] };
  S.forEach((s, i) => {
    const a = i ? String(i + 1) : '';
    tr.push({ x, y: s.x, mode: 'lines', line: { color: cl[i], width: 1 }, xaxis: 'x' + a, yaxis: 'y' + a, name: `Series ${i + 1}` });
    L['xaxis' + a] = AX(i > 1 ? 'Time step' : '', { tickfont: { size: 10, color: K.navy } });
    L['yaxis' + a] = AX('', { tickfont: { size: 10, color: K.navy } });
    L.annotations.push({ text: `Series ${i + 1}: ${s.j} kernel${s.j > 1 ? 's' : ''}`, xref: `x${a} domain`, yref: `y${a} domain`, x: 0.5, y: 1.12,
      showarrow: false, font: { size: 11, color: K.navy } });
  });
  plot('ks-c', tr, lay(Object.assign(L, { margin: { l: 44, r: 10, t: 24, b: 40 } })));
  out('ks-out', T.ks(dr === 0 ? 'the draws of the slide (seeds 2026 to 2029)' : `new draw ${dr}`, S.map((s, i) => `${i + 1}: ${s.label}`)));
}

// ================================================================ CHRONOS TOKENS
const TK = D.tok;
function tokens(B) {
  const x = TK.x, s = mean(x.map(Math.abs)), w = 30 / (B - 1);
  const ids = x.map(v => Math.min(B - 1, Math.max(0, Math.floor((v / s + 15) / w - 0.5) + 1)));
  const q = ids.map(i => s * (-15 + i * w)), err = x.map((v, i) => Math.abs(v - q[i]));
  const lo = Math.min(...ids), hi = Math.max(...ids);
  return { s, w, ids, q, lo, hi, used: new Set(ids).size, meanErr: mean(err), maxErr: Math.max(...err), clo: -15 + lo * w, chi: -15 + hi * w };
}
function drawTokens() {
  const B = +$('tk-b').value, R = tokens(B), t = TK.x.map((_, i) => i / 24);
  plot('tk-a', [{ x: t, y: TK.x.map(v => v / R.s), mode: 'lines', name: 'Scaled load x/s', line: { color: K.blue, width: 0.9 } },
    { x: [0, t[t.length - 1]], y: [R.clo, R.clo], mode: 'lines', name: 'Centre of the lowest and highest bin used', line: { color: K.red, dash: 'dot', width: 1 } },
    { x: [0, t[t.length - 1]], y: [R.chi, R.chi], mode: 'lines', showlegend: false, line: { color: K.red, dash: 'dot', width: 1 } }],
  lay({ xaxis: AX(`Days of the context (from ${dfmt(TK.start)})`), yaxis: AX('Scaled value') }));
  plot('tk-b2', [{ x: t.slice(0, 72), y: R.ids.slice(0, 72), mode: 'lines', line: { shape: 'hvh', color: K.red, width: 1.3 }, name: 'Token id (first three days)' }],
    lay({ xaxis: AX('Days of the context'), yaxis: AX(`Token id (0 to ${B - 1})`) }));
  out('tk-out', T.tokens(B, { s: nf(R.s, 1), used: R.used, lo: R.lo, hi: R.hi, w: nf(R.w, 5), wmw: nf(R.w * R.s, 1), me: nf(R.meanErr, 1), mx: nf(R.maxErr, 1),
    first: TK.x.slice(0, 4).map(v => nf(v, 2)).join(', '), ids: R.ids.slice(0, 4).join(', ') }));
}

// ================================================================ THE PLAYGROUND FORECAST
const PG = D.pg, BANDS = [[0, 8], [1, 7], [2, 6], [3, 5]];
function playground(b) {
  const [lo, hi] = BANDS[b], y = PG.actual, med = PG.q[4];
  const mae = mean(y.map((v, i) => Math.abs(v - med[i]))), maesn = mean(y.map((v, i) => Math.abs(v - PG.snaive[i])));
  const cov = mean(y.map((v, i) => +(v >= PG.q[lo][i] && v <= PG.q[hi][i])));
  return { mae, maesn, mase: mae / PG.scale, cov, nominal: (hi - lo) / 10 };
}
function drawPlayground() {
  const b = +$('pg-q').value, h = +$('pg-h').value, R = playground(b), [lo, hi] = BANDS[b];
  const xh = range(0, 71, 1).map(k => addMin(PG.h0, 60 * k)), xf = range(0, 23, 1).map(k => addMin(PG.day + ' 00:00:00', 60 * k));
  const lab = `${(lo + 1) * 10}%–${(hi + 1) * 10}% band`;
  plot('pg-c', [{ x: xh, y: PG.hist, mode: 'lines', name: 'Load, last three days of the context', line: { color: K.blue, width: 1.3 } },
    { x: xf, y: PG.q[hi], mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' },
    { x: xf, y: PG.q[lo], mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: 'rgba(181,133,63,0.35)', name: `Chronos-Bolt tiny, ${lab}` },
    { x: xf, y: PG.q[4], mode: 'lines', name: 'Chronos-Bolt tiny, median', line: { color: K.red, width: 1.6 } },
    { x: xf, y: PG.actual, mode: 'lines', name: `Actual load, ${dfmt(PG.day)}`, line: { color: K.green, width: 1.6 } }],
  lay({ xaxis: AX('', { tickformat: '%d %b %Y', dtick: 86400000, tick0: PG.h0.slice(0, 10) }), yaxis: AX('Load (MW)'), shapes: [Object.assign(vline(xf[h], K.navy, 'dot'), { line: { color: K.navy, width: 1, dash: 'dot' } })] }));
  out('pg-out', T.playground(dfmt(PG.day), { mae: nf(R.mae, 1), maesn: nf(R.maesn, 1), mase: nf(R.mase, 3), lab, cov: nf(R.cov, 3), nom: nf(R.nominal, 1),
    h, q1: nf(PG.q[0][h], 1), q5: nf(PG.q[4][h], 1), q9: nf(PG.q[8][h], 1), y: nf(PG.actual[h], 1) }));
}

// ================================================================ THE SEVEN SERIES
const SE = D.ser;
const seX = s => { const r = SE[s]; return r.y.map((_, i) => r.freq === 'M' ? addMonths(r.t0, i) : addDays(r.t0, i)); };
function drawSeries() {
  const v = $('se-s').value, list = v === 'all' ? SER : [v], tr = [], shapes = [];
  const L = v === 'all' ? { grid: { rows: 2, columns: 4, pattern: 'independent', xgap: 0.16, ygap: 0.5 }, annotations: [] } : { annotations: [] };
  list.forEach((s, i) => {
    const a = i ? String(i + 1) : '', r = SE[s];
    tr.push({ x: seX(s), y: r.y, mode: 'lines', line: { color: K.blue, width: 0.9 }, xaxis: 'x' + a, yaxis: 'y' + a,
      name: 'Series (hourly series: daily means)', showlegend: i === 0 });
    shapes.push({ type: 'rect', xref: 'x' + a, yref: `y${a} domain`, x0: r.a, x1: r.b, y0: 0, y1: 1, fillcolor: 'rgba(181,133,63,0.3)', line: { width: 0 }, layer: 'below' });
    L['xaxis' + a] = AX('', v === 'all' ? { tickformat: '%Y', dtick: r.freq === 'M' ? 'M120' : 'M12', tick0: '2000-01-01', tickfont: { size: 10, color: K.navy } }
      : { tickformat: '%b %Y', nticks: 6, tickfont: { size: 10, color: K.navy } });
    L['yaxis' + a] = AX(v === 'all' ? '' : r.unit, { nticks: 4, tickfont: { size: 10, color: K.navy } });
    L.annotations.push({ text: v === 'all' ? SHORT[s] : `${r.name} (${r.unit})`, xref: `x${a} domain`, yref: `y${a} domain`, x: 0.5, y: 1.12, showarrow: false, font: { size: 11, color: K.navy } });
  });
  tr.push({ x: [null], y: [null], mode: 'lines', line: { color: 'rgba(181,133,63,0.5)', width: 10 }, name: 'Evaluation period (rolling origins)' });
  plot('se-c', tr, lay(Object.assign(L, { shapes, margin: { l: 50, r: 10, t: 30, b: 40 }, legend: Object.assign({}, LEG, { y: -0.14 }) })));
  out('se-out', T.series(list.map(s => ({ n: SE[s].name, unit: SE[s].unit, vals: big(SE[s].n), no: SE[s].n_orig, H: SE[s].H, a: dfmt(SE[s].a), b: dfmt(SE[s].b) }))));
}

// ================================================================ RELATIVE MASE AND WQL BY SERIES
const MODELS7 = STATS.concat(FMS);
function serRows(m) { return SER.map(s => MODELS7.map(k => ({ k, v: SC.rel[k][s][m] }))); }
function drawSer(pfx, m) {
  const hl = $(`${pfx}-s`).value, R = serRows(m), tr = [];
  MODELS7.forEach((k, j) => {
    const fm = FMS.includes(k);
    tr.push({ x: SER.map((s, i) => R[i][j].v), y: SER.map((s, i) => i + 0.1 * (j - 3)), mode: 'markers', name: NAMES[k],
      marker: { color: COL[k], symbol: fm ? 'circle' : 'square', size: fm ? 9 : 7 }, text: SER.map(s => SHORT[s]),
      hovertemplate: `%{text}, ${NAMES[k]}: %{x:.3f}<extra></extra>` });
  });
  const shapes = [Object.assign(vline(1, K.navy, 'dash'), { line: { color: K.navy, width: 1, dash: 'dash' } })];
  if (hl !== 'none') { const i = SER.indexOf(hl); shapes.push({ type: 'rect', xref: 'paper', yref: 'y', x0: 0, x1: 1, y0: i - 0.45, y1: i + 0.45, fillcolor: 'rgba(181,133,63,0.3)', line: { width: 0 }, layer: 'below' }); }
  const W = ($(`${pfx}-c`).clientWidth || 600), ml = 150;
  plot(`${pfx}-c`, tr, lay({ shapes, xaxis: AX(`Relative ${m.toUpperCase()}`),
    yaxis: AX('', { tickvals: range(0, 6, 1), ticktext: SER.map(s => SHORT[s]), autorange: 'reversed', automargin: false }), margin: { l: ml, r: 14, t: 20, b: 44 },
    legend: Object.assign({}, LEG, { y: -0.22, x: -(ml - 6) / Math.max(W - ml - 14, 100) }) }));
  if (hl === 'none') {
    const below = FMS.map(k => ({ n: NAMES[k], c: SER.filter(s => SC.rel[k][s][m] < Math.min(...STATS.map(b => SC.rel[b][s][m]))).length }));
    out(`${pfx}-out`, T.serAll(m.toUpperCase(), below));
  } else {
    const i = SER.indexOf(hl), rows = R[i].slice().sort((a, b) => a.v - b.v), dm = SC.dm[hl];
    out(`${pfx}-out`, T.serOne(m.toUpperCase(), SHORT[hl], rows.map(r => `${NAMES[r.k]} ${nf(r.v, 3)}`).join(', '),
      NAMES[dm.best], FMS.map(k => `${NAMES[k]} t = ${nf(dm[k].t, 2)}, ${p3(dm[k].p)}`).join('; '), SC.n_orig[hl]));
  }
}

// ================================================================ THREE FORECASTS OF THE ROMANIAN LOAD
const FA = D.fan;
function fanAt(o) {
  const p = FA.pos[o], y = FA.y.slice(p, p + 24), r = {};
  FMS.forEach(k => { const q = FA.q[k].map(a => a[o]); r[k] = { q, mae: mean(y.map((v, i) => Math.abs(v - q[1][i]))),
    cov: mean(y.map((v, i) => +(v >= q[0][i] && v <= q[2][i]))) }; });
  r.ets = mean(y.map((v, i) => Math.abs(v - FA.ets[o][i])));
  return { p, y, r };
}
function drawFan() {
  const o = +$('fa-o').value, R = fanAt(o), xh = range(-72, -1, 1).map(k => addMin(FA.t0, 60 * (R.p + k))), xf = range(0, 23, 1).map(k => addMin(FA.t0, 60 * (R.p + k)));
  const ymin = Math.min(...FA.y.slice(R.p - 72, R.p + 24), ...FMS.map(k => Math.min(...R.r[k].q[0]))), ymax = Math.max(...FA.y.slice(R.p - 72, R.p + 24), ...FMS.map(k => Math.max(...R.r[k].q[2])));
  const fill = { bolt_base: 'rgba(205,0,0,0.3)', timesfm25: 'rgba(26,58,110,0.3)', moirai2: 'rgba(23,162,184,0.3)' };
  const tr = [], L = { grid: { rows: 1, columns: 3, pattern: 'independent', xgap: 0.06 }, annotations: [] };
  FMS.forEach((k, i) => {
    const q = R.r[k].q, a = i ? String(i + 1) : '', ax = { xaxis: 'x' + a, yaxis: 'y' + a }, lg = i === 0;
    tr.push(Object.assign({ x: xh, y: FA.y.slice(R.p - 72, R.p), mode: 'lines', name: 'Load before the origin', showlegend: lg, line: { color: K.blue, width: 1.1 } }, ax),
      Object.assign({ x: xf, y: q[2], mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' }, ax),
      Object.assign({ x: xf, y: q[0], mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: fill[k], name: `10%–90% band, ${NAMES[k]}` }, ax),
      Object.assign({ x: xf, y: q[1], mode: 'lines', name: `Median, ${NAMES[k]}`, line: { color: COL[k], width: 1.6 } }, ax),
      Object.assign({ x: xf, y: R.y, mode: 'lines', name: 'Actual load', showlegend: lg, line: { color: K.green, width: 1.4 } }, ax),
      Object.assign({ x: xf, y: FA.ets[o], mode: 'lines', name: 'AutoETS (Chapter 2)', showlegend: lg, line: { color: K.purple, width: 1.1, dash: 'dash' } }, ax));
    L['xaxis' + a] = AX('', { tickformat: '%d %b', nticks: 3, tickfont: { size: 10, color: K.navy } });
    L['yaxis' + a] = AX(i ? '' : 'Load (MW)', { range: [ymin - 150, ymax + 150], showticklabels: !i, tickfont: { size: 10, color: K.navy } });
    L.annotations.push({ text: NAMES[k], xref: `x${a} domain`, yref: `y${a} domain`, x: 0.5, y: 1.1, showarrow: false, font: { size: 11, color: K.navy } });
  });
  plot('fa-c', tr, lay(Object.assign(L, { margin: { l: 56, r: 10, t: 26, b: 40 }, legend: Object.assign({}, LEG, { y: -0.18 }) })));
  out('fa-out', T.fan(dfmt(xf[0]), o + 1, FA.pos.length, FMS.map(k => `${NAMES[k]} ${big(R.r[k].mae)} (band covers ${Math.round(24 * R.r[k].cov)} of 24 hours)`).join(', '),
    big(R.r.ets), FMS.map(k => `${NAMES[k]} ${nf(R.r[k].mae / FA.scale[o], 3)}`).join(', ')));
}

// ================================================================ CONTEXT LENGTH
const CX = D.ctx;
function ctxGm(k) { return CX.L.map((_, j) => gmean(SER.map(s => CX.mase[`${k}_${s}`][j] / CX.snaive[s]))); }
function drawCtx() {
  const s = $('cx-s').value, L = CX.L, xa = AX('Context length L (values before the origin)', { type: 'log', tickvals: L, ticktext: L.map(String) });
  plot('cx-a', FMS.map(k => ({ x: L, y: ctxGm(k), mode: 'lines+markers', name: NAMES[k], line: { color: COL[k], width: 1.6 }, marker: { size: 7, color: COL[k] } })),
    lay({ title: sub('Seven series'), xaxis: xa, yaxis: AX('Relative MASE, geometric mean'), shapes: [Object.assign(hline(1, K.navy, 'dash'), { line: { color: K.navy, width: 1, dash: 'dash' } })] }));
  plot('cx-b', FMS.map(k => ({ x: L, y: CX.mase[`${k}_${s}`], mode: 'lines+markers', name: NAMES[k], line: { color: COL[k], width: 1.6 }, marker: { size: 7, color: COL[k] } })),
    lay({ title: sub(SHORT[s]), xaxis: xa, yaxis: AX('MASE'), showlegend: false }));
  const best = (v) => L[v.indexOf(Math.min(...v))];
  out('cx-out', T.ctx(SHORT[s], FMS.map(k => { const v = CX.mase[`${k}_${s}`]; return `${NAMES[k]} ${nf(v[0], 3)} at L = ${L[0]}, ${nf(v[v.length - 1], 3)} at L = ${L[L.length - 1]}, lowest at L = ${best(v)}`; }),
    FMS.map(k => { const g = ctxGm(k); return `${NAMES[k]} ${nf(g[0], 3)} → ${nf(g[g.length - 1], 3)} (lowest at L = ${best(g)})`; }).join('; '), nf(CX.snaive[s], 3)));
}

// ================================================================ CHRONOS BENCHMARK II (once its caches exist)
const B2 = D.b2, B2M = [['bolt_small', 'circle', K.purple], ['bolt_base', 'square', K.red], ['t5_small', 'triangle-up', K.green], ['snaive', 'diamond', K.teal]];
function drawB2() {
  const sel = $('b2-m').value, ms = B2M.filter(r => sel === 'all' || r[0] === sel);
  [['b2-a', 'wql', 'WQL'], ['b2-b', 'mase', 'MASE']].forEach(([id, m, lab]) => {
    const tr = ms.map(([k, sym, c]) => ({ x: B2.data.map(n => B2.pub[`${k}_${n}`][m]), y: B2.data.map(n => B2.ours[`${k}_${n}`][m]), mode: 'markers',
      name: NAMES[k] || 'Seasonal naive', marker: { symbol: sym, size: 8, color: c }, text: B2.data, hovertemplate: '%{text}: published %{x:.3f}, ours %{y:.3f}<extra></extra>' }));
    const all = tr.flatMap(t => t.x.concat(t.y)).filter(v => v > 0), lo = Math.min(...all) * 0.8, hi = Math.max(...all) * 1.2;
    tr.push({ x: [lo, hi], y: [lo, hi], mode: 'lines', line: { color: K.navy, dash: 'dash', width: 1 }, showlegend: false, hoverinfo: 'skip' });
    plot(id, tr, lay({ xaxis: AX(`Published ${lab} (Chronos repository)`, { type: 'log' }), yaxis: AX(`Our ${lab}`, { type: 'log' }) }));
  });
  const A = B2.agg, keys = ['bolt_small', 'bolt_base', 't5_small'];
  out('b2-out', T.b2(B2.data.length, keys.map(k => `${NAMES[k]}: relative WQL ${nf(A[`ours_${k}_wql`], 3)} (published ${nf(A[`pub_${k}_wql`], 3)}), relative MASE ${nf(A[`ours_${k}_mase`], 3)} (published ${nf(A[`pub_${k}_mase`], 3)})`),
    ms.map(([k]) => `${NAMES[k] || 'Seasonal naive'}: largest relative difference WQL ${nf(100 * B2.maxreldiff[k].wql, 1)}%, MASE ${nf(100 * B2.maxreldiff[k].mase, 1)}%`)));
}

// ================================================================ ETT (once its caches exist)
const ET = D.ett, HS = [96, 192, 336, 720], SETS = ['ETTh1', 'ETTm2'], ETFM = ['bolt_small', 'bolt_base', 'timesfm25', 'moirai2'];
const REF = [['olsn', 'OLS-N (Ch. 9)', K.amber], ['tsmixer', 'TSMixer (Ch. 9)', K.green], ['patchtst', 'PatchTST (Ch. 8)', K.teal], ['tide', 'TiDE (Ch. 7)', K.orange], ['dlinear', 'DLinear (Ch. 9)', K.crimson]];
function drawEtt() {
  const H = +$('et-h').value, o = {};
  SETS.forEach((d, di) => {
    const tr = ETFM.filter(k => ET.fm[`${k}_${d}`]).map(k => ({ x: HS, y: HS.map(h => ET.fm[`${k}_${d}`][h].mse), mode: 'lines+markers', name: `${NAMES[k]} (zero-shot)`,
      line: { color: COL[k], width: 2 }, marker: { size: 6, color: COL[k] } }));
    REF.filter(([m]) => ET.ref[`${m}_${d}`]).forEach(([m, nm, c]) => tr.push({ x: HS, y: HS.map(h => ET.ref[`${m}_${d}`][h]), mode: 'lines+markers', name: nm + ', trained',
      line: { color: c, width: 1.1, dash: 'dash' }, marker: { symbol: 'square-open', size: 6, color: c } }));
    plot(di ? 'et-b' : 'et-a', tr, lay({ title: sub(d), xaxis: AX(`Horizon H (${d === 'ETTh1' ? 'hours' : 'quarter-hours'})`, { type: 'log', tickvals: HS, ticktext: HS.map(String) }),
      yaxis: AX('Test MSE (standardised)'), shapes: [Object.assign(vline(H, K.navy, 'dot'), { line: { color: K.navy, width: 1, dash: 'dot' } })], legend: Object.assign({}, LEG, { y: -0.32 }) }));
    o[d] = { fm: ETFM.filter(k => ET.fm[`${k}_${d}`]).map(k => `${NAMES[k]} ${nf(ET.fm[`${k}_${d}`][H].mse, 3)}`).join(', '),
      ref: REF.filter(([m]) => ET.ref[`${m}_${d}`]).map(([m, nm]) => `${nm.split(' (')[0]} ${nf(ET.ref[`${m}_${d}`][H], 3)}`).join(', '),
      dm: ETFM.filter(k => ET.dm[`${k}_${d}_${H}`]).map(k => { const r = ET.dm[`${k}_${d}_${H}`]; return `${NAMES[k]} t = ${nf(r.hln, 2)}, ${p3(r.p)}`; }).join('; '),
      sub: nf(ET.olsn_sub[`${d}_${H}`], 3), full: nf(ET.olsn_full[`${d}_${H}`], 3), n: ET.n_win[`${d}_${H}`] };
  });
  out('et-out', T.ett(H, o));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const first = [];
  if (has('opening')) { on(['op-s'], drawOpening); P('op-play', 'op-s', SUBSET_OPTS, 1500); first.push(drawOpening); }
  if (has('sizes')) { on(['sz-s'], drawSizes); P('sz-play', 'sz-s', SUBSET_OPTS, 1500); first.push(drawSizes); }
  if (has('tsmixup')) { on(['mx-d'], drawMix); P('mx-play', 'mx-d', range(0, 12, 1), 1200); first.push(drawMix); }
  if (has('kernelsynth')) { on(['ks-d'], drawKs); P('ks-play', 'ks-d', range(0, 6, 1), 2500); first.push(drawKs); }
  if (has('tokens')) { on(['tk-b'], drawTokens); P('tk-play', 'tk-b', ['4094', '1024', '256', '64', '16'], 1500); first.push(drawTokens); }
  if (B2 && has('bench2')) { on(['b2-m'], drawB2); P('b2-play', 'b2-m', ['all', 'bolt_small', 'bolt_base', 't5_small', 'snaive'], 1500); first.push(drawB2); }
  if (has('playground')) { on(['pg-q', 'pg-h'], drawPlayground); P('pg-play', 'pg-h', range(0, 23, 1), 600); first.push(drawPlayground); }
  if (has('series')) { on(['se-s'], drawSeries); P('se-play', 'se-s', ['all'].concat(SER), 1600); first.push(drawSeries); }
  if (has('ser_mase')) { on(['sm-s'], () => drawSer('sm', 'mase')); P('sm-play', 'sm-s', ['none'].concat(SER), 1600); first.push(() => drawSer('sm', 'mase')); }
  if (has('ser_wql')) { on(['sw-s'], () => drawSer('sw', 'wql')); P('sw-play', 'sw-s', ['none'].concat(SER), 1600); first.push(() => drawSer('sw', 'wql')); }
  if (has('fan')) { const s = $('fa-o'); s.max = FA.pos.length - 1; s.value = FA.pos.length - 1;
    on(['fa-o'], drawFan); P('fa-play', 'fa-o', range(0, FA.pos.length - 1, 1), 700); first.push(drawFan); }
  if (CX && has('ctx')) { on(['cx-s'], drawCtx); P('cx-play', 'cx-s', SER, 1500); first.push(drawCtx); }
  if (ET && has('ett')) { on(['et-h'], drawEtt); P('et-play', 'et-h', HS.map(String), 1500); first.push(drawEtt); }
  first.forEach(f => f());
}
window.CH10 = { opening, tokens, mixture, dirichlet, playground, fanAt, ctxGm, relAgg, subset, kernelsynth };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('opening')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
