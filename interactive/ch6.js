// Chapter 6 interactive page (neural networks for sequences: RNN, LSTM, TCN and DeepAR): one block per data chart of the
// lecture. The forecasts of the networks come from interactive/ch6_data.js (Quantlets/Ch_06/export_interactive.py); the
// scores over a span of months, days or products and the receptive field are computed in the browser.
(function () {
'use strict';
const { mean, nf, $, AX, layout, plot, out, Player, range, vline, hline } = window.AITSI;
const D = window.CH6_DATA, T = window.CH6_TEXT;

// ---------------------------------------------------------------- colours of generate_all_charts.py (COL) / aits_style.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44' };
const COL = { snaive: K.amber, lgb: K.blue, mlp: K.teal, rnn: K.orange, lstm: K.red, gru: K.purple, tcn: K.green, seq2seq: K.crimson, deepar: K.navy };
const lay = extra => { const t = extra && extra.xaxis && extra.xaxis.title && extra.xaxis.title.text;
  return layout(Object.assign({ legend: { orientation: 'h', x: 0, xanchor: 'left', y: t ? -0.3 : -0.14, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } },
    margin: { l: 60, r: 14, t: 14, b: 44 } }, extra)); };
const sub = t => ({ text: t, font: { size: 11, color: K.navy } });
const sum = a => a.reduce((s, v) => s + v, 0);
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const dfmt = s => { const [y, m, d] = s.split('-'); return `${+d} ${MON[+m - 1]} ${y}`; };     // 2026-10-05 -> 5 October 2026
// hourly time stamps 'YYYY-MM-DD HH:MM' from 00:00 of the day `first` (strings, so that no time zone enters)
const stamp = (first, i) => new Date(Date.parse(first + 'T00:00:00Z') + i * 3600e3).toISOString().slice(0, 16).replace('T', ' ');
const hours = (first, n) => range(0, n - 1, 1).map(i => stamp(first, i));
// a positive number that may be very small: 1.00, 3.6 × 10^-1, 2.6 × 10^-11
function sci(x) {
  if (!(x >= 1e-12)) return 'below 10<sup>−12</sup>';
  if (x >= 0.9995) return nf(x, 2);
  let e = Math.floor(Math.log10(x)), m = x / 10 ** e;
  if (+m.toFixed(1) >= 10) { m /= 10; e += 1; }
  return `${m.toFixed(1)} × 10<sup>−${-e}</sup>`;
}
const HT = [0, 3, 6, 9, 12, 15, 18, 21, 23];

// ---------------------------------------------------------------- the load: monthly sums from January 2025 to month e
const LD = D.load, ME = LD.months.length - 1, ORDER = LD.order, NM = LD.names;
const mlab = e => { const [y, m] = LD.months[e].split('-'); return MON[+m - 1] + ' ' + y; };
const ndays = e => sum(LD.ndays.slice(0, e + 1));
function loadScores(e) {
  const days = ndays(e), S = {};
  ORDER.forEach(k => {
    const M = LD.m[k], hour = new Array(24).fill(0);
    for (let i = 0; i <= e; i++) M.ae[i].forEach((v, h) => { hour[h] += v; });
    S[k] = { mae: sum(hour) / (24 * days), rmse: Math.sqrt(sum(M.se.slice(0, e + 1)) / (24 * days)), hour: hour.map(v => v / days) };
  });
  return { S, days };
}
const endSlider = id => { const e = +$(id).value; $(id + '-v').textContent = mlab(e); return e; };

// ---------------------------------------------------------------- a week of day-ahead forecasts
const SETS = { slide: ['lgb', 'lstm', 'tcn', 'deepar'], rec: ['rnn', 'lstm', 'gru'], other: ['mlp', 'tcn', 'seq2seq'], bench: ['snaive', 'lgb'] };
function week(w) {
  const W = LD.weeks[w], mae = {};
  ORDER.forEach(k => { mae[k] = mean(W.y.map((v, i) => Math.abs(v - W.f[k][i]))); });
  return { W, mae, peak: Math.max(...W.y), trough: Math.min(...W.y) };
}
function drawWeek() {
  const w = +$('wk-w').value, set = SETS[$('wk-s').value], r = week(w), x = hours(r.W.first, r.W.y.length);
  const tr = [{ x, y: r.W.y, mode: 'lines', name: 'Observed load', line: { color: K.navy, width: 2.2 } }].concat(
    set.map(k => ({ x, y: r.W.f[k], mode: 'lines', name: k === 'deepar' ? 'DeepAR (median)' : NM[k], line: { color: k === 'deepar' ? K.amber : COL[k], width: 1.4 } })));
  plot('wk-c', tr, lay({ xaxis: AX('', { tickformat: '%d %b %Y', nticks: 5 }), yaxis: AX('Load (MW)') }));
  out('wk-out', T.week(dfmt(r.W.first), { peak: nf(r.peak, 0), trough: nf(r.trough, 0), sn: nf(r.mae.snaive, 0),
    list: set.filter(k => k !== 'snaive').map(k => `${NM[k]} ${nf(r.mae[k], 0)}`).join(', ') }));
}

// ---------------------------------------------------------------- backpropagation through time: gradient norms by lag
const BP = D.bptt, RK = ['rnn', 'lstm', 'gru'];
const bptt = lag => ({ init: RK.map(k => BP[k + '_init'][lag]), trained: RK.map(k => BP[k + '_trained'][lag]) });
function drawBptt() {
  const lag = +$('bp-l').value, r = bptt(lag), x = range(0, 167, 1);
  $('bp-l-v').textContent = lag;
  [['bp-a', 'init', 'At initialisation'], ['bp-b', 'trained', 'After training']].forEach(([id, tag, t], q) => {
    const tr = RK.map(k => ({ x, y: BP[`${k}_${tag}`].map(v => v >= 1e-12 ? v : null), mode: 'lines', name: NM[k], line: { color: COL[k], width: 2 }, showlegend: q === 0,
      hovertemplate: '%{y:.2e}<extra>' + NM[k] + '</extra>' }));
    RK.forEach(k => { const v = BP[`${k}_${tag}`][lag]; if (v >= 1e-12) tr.push({ x: [lag], y: [v], mode: 'markers', marker: { color: COL[k], size: 8 }, showlegend: false, hoverinfo: 'skip' }); });
    plot(id, tr, lay({ title: sub(t), margin: { l: 60, r: 10, t: 26, b: 44 }, shapes: [Object.assign(vline(lag, K.navy, 'dot'), { line: { color: K.navy, width: 1, dash: 'dot' } })],
      xaxis: AX('Steps back from the last hidden state', { tickvals: [0, 24, 48, 72, 96, 120, 144, 167], range: [-3, 170] }),
      yaxis: AX(q ? '' : 'Relative gradient norm', { type: 'log', range: [-12, Math.log10(5)], dtick: 2, exponentformat: 'power' }) }));
  });
  out('bp-out', T.bptt(lag, { init: RK.map((k, i) => `${NM[k]} ${sci(r.init[i])}`).join(', '), trained: RK.map((k, i) => `${NM[k]} ${sci(r.trained[i])}`).join(', ') }));
}

// ---------------------------------------------------------------- validation error against the input length
const CX = D.context;
function context(sel) {
  const R = {};
  RK.forEach(k => { const v = CX.v[k]; R[k] = sel === 'mean'
    ? { y: CX.L.map((_, j) => mean(v.map(s => s[j]))), lo: CX.L.map((_, j) => Math.min(...v.map(s => s[j]))), hi: CX.L.map((_, j) => Math.max(...v.map(s => s[j]))) }
    : { y: v[+sel] }; R[k].best = CX.L[R[k].y.indexOf(Math.min(...R[k].y))]; });
  return R;
}
function drawContext() {
  const sel = $('cx-s').value, j = +$('cx-l').value, R = context(sel), x = CX.L.map((_, i) => i);
  $('cx-l-v').textContent = CX.L[j] + ' hours';
  plot('cx-c', RK.map(k => Object.assign({ x, y: R[k].y, mode: 'lines+markers', name: NM[k], marker: { size: 7 }, line: { color: COL[k], width: 1.8 } },
    sel === 'mean' ? { error_y: { type: 'data', symmetric: false, array: R[k].hi.map((v, i) => v - R[k].y[i]), arrayminus: R[k].y.map((v, i) => v - R[k].lo[i]), color: COL[k], thickness: 1.2, width: 4 } } : {})),
  lay({ shapes: [Object.assign(vline(j, K.navy, 'dot'), { line: { color: K.navy, width: 1, dash: 'dot' } })],
    xaxis: AX('Length of the input window (hours)', { tickvals: x, ticktext: CX.L.map(String), range: [-0.3, x.length - 0.7] }), yaxis: AX('Validation MAE (MW)') }));
  out('cx-out', T.context(CX.L[j], sel === 'mean' ? null : CX.seeds[+sel], { v: RK.map(k => `${NM[k]} ${nf(R[k].y[j], 0)}`).join(', '),
    best: RK.map(k => `${NM[k]} at ${R[k].best}`).join(', ') }));
}

// ---------------------------------------------------------------- receptive field of a temporal convolutional network
const rf = (k, n, dilated = true) => 1 + 2 * (k - 1) * (dilated ? 2 ** n - 1 : n);
const blocksFor = (k, R, dilated = true) => dilated ? Math.ceil(Math.log2((R - 1) / (2 * (k - 1)) + 1)) : Math.ceil((R - 1) / (2 * (k - 1)));
function drawTcn() {
  const k2 = +$('tc-k').value, n0 = +$('tc-n').value, n = range(1, 10, 1), tr = [];
  $('tc-k-v').textContent = k2; $('tc-n-v').textContent = n0;
  (k2 === 3 ? [[3, K.green]] : [[3, K.green], [k2, K.purple]]).forEach(([k, c]) => {
    tr.push({ x: n, y: n.map(i => rf(k, i)), mode: 'lines+markers', name: `dilated, k = ${k}`, marker: { size: 6, color: c }, line: { color: c, width: 2 } });
    tr.push({ x: n, y: n.map(i => rf(k, i, false)), mode: 'lines+markers', name: `not dilated, k = ${k}`, marker: { size: 6, symbol: 'square', color: c }, line: { color: c, width: 1.6, dash: 'dash' } });
  });
  const ref = [[24, '1 day'], [168, '1 week'], [8760, '1 year']];
  ref.forEach(([v]) => tr.push({ x: [0.7, 11.9], y: [v, v], mode: 'lines', line: { color: K.amber, width: 1.3, dash: 'dot' }, showlegend: false, hoverinfo: 'skip' }));
  plot('tc-c', tr, lay({ shapes: [Object.assign(vline(n0, K.navy, 'dot'), { line: { color: K.navy, width: 1, dash: 'dot' } })],
  annotations: ref.map(([v, t]) => ({ x: 10.2, y: Math.log10(v), xref: 'x', yref: 'y', text: t, showarrow: false, xanchor: 'left', yanchor: 'bottom', font: { size: 10, color: K.navy } })),
  xaxis: AX('Number of residual blocks', { tickvals: n, range: [0.7, 11.9] }), yaxis: AX('Receptive field (time steps)', { type: 'log', exponentformat: 'none' }) }));
  const f = v => v.toLocaleString('en');
  out('tc-out', T.tcn(n0, k2, { r3: f(rf(3, n0)), p3: f(rf(3, n0, false)), rk: f(rf(k2, n0)), pk: f(rf(k2, n0, false)),
    w3: blocksFor(3, 168), wp3: blocksFor(3, 168, false), y3: blocksFor(3, 8760), yp3: f(blocksFor(3, 8760, false)), wk: blocksFor(k2, 168), yk: blocksFor(k2, 8760) }));
}

// ---------------------------------------------------------------- the adding problem
const AD = D.adding, ACOL = { 'TCN': K.green, 'LSTM': K.red, 'LSTM (Adam)': K.crimson, 'GRU': K.purple, 'RNN': K.orange };
const ALAB = { 'TCN': 'TCN', 'LSTM': 'LSTM (SGD)', 'LSTM (Adam)': 'LSTM (Adam)', 'GRU': 'GRU', 'RNN': 'RNN' };
function adding(it) {
  const j = AD.iters.indexOf(it);
  return { j, mse: AD.names.map(k => AD.mse[k][j]), solved: AD.names.filter(k => AD.mse[k][j] < 0.01).map(k => ALAB[k]),
    first: AD.names.map(k => { const q = AD.mse[k].findIndex(v => v < 0.01); return q < 0 || q > j ? null : AD.iters[q]; }) };
}
const mseFmt = v => v >= 0.001 ? nf(v, 3) : sci(v);
function drawAdding() {
  const it = +$('ad-i').value, r = adding(it);
  $('ad-i-v').textContent = it.toLocaleString('en');
  const tr = AD.names.map(k => ({ x: AD.iters.slice(0, r.j + 1), y: AD.mse[k].slice(0, r.j + 1), mode: 'lines', name: ALAB[k], line: { color: ACOL[k], width: 2, dash: k === 'LSTM (Adam)' ? 'dash' : 'solid' } }));
  tr.push({ x: [0, 7000], y: [AD.baseline, AD.baseline], mode: 'lines', name: 'always predicting 1', line: { color: K.amber, width: 1.5, dash: 'dot' }, hoverinfo: 'skip' });
  AD.names.forEach((k, i) => tr.push({ x: [it], y: [r.mse[i]], mode: 'markers', marker: { color: ACOL[k], size: 7 }, showlegend: false, hoverinfo: 'skip' }));
  plot('ad-c', tr, lay({ xaxis: AX('Training iteration (batches of 32)', { range: [-100, 7150] }), yaxis: AX('Test MSE', { range: [0, 0.25] }) }));
  out('ad-out', T.adding(it.toLocaleString('en'), { list: AD.names.map((k, i) => `${ALAB[k]} ${mseFmt(r.mse[i])}`).join(', '),
    solved: r.solved.length ? r.solved.join(', ') : 'none',
    first: AD.names.map((k, i) => r.first[i] === null ? null : `${ALAB[k]} at iteration ${r.first[i].toLocaleString('en')}`).filter(Boolean).join(', '),
    base: nf(AD.baseline, 3) }));
}

// ---------------------------------------------------------------- MAE by hour of the forecast day
const HK = ['snaive', 'lgb', 'lstm', 'tcn', 'seq2seq', 'deepar'];
function drawHour() {
  const e = endSlider('lh-e'), r = loadScores(e), S = r.S, h = range(0, 23, 1);
  plot('lh-c', HK.map(k => ({ x: h, y: S[k].hour, name: NM[k], mode: 'lines+markers', marker: { size: 4 }, line: { color: COL[k], width: 1.6 } })),
    lay({ xaxis: AX('Hour of the forecast day', { tickvals: HT }), yaxis: AX('MAE (MW)') }));
  const two = k => `${NM[k]} ${nf(S[k].hour[3], 0)} and ${nf(S[k].hour[12], 0)}`;
  out('lh-out', T.hour(mlab(e), r.days, { direct: ['lgb', 'lstm', 'tcn'].map(two).join(', '), dec: ['seq2seq', 'deepar'].map(two).join(', '),
    peak: (p => p.every(h => h === p[0]) ? `${p[0]}:00 for each of the six models` : HK.map((k, i) => `${NM[k]} ${p[i]}:00`).join(', '))(HK.map(k => S[k].hour.indexOf(Math.max(...S[k].hour)))) }));
}

// ---------------------------------------------------------------- DeepAR: quantile fan and sample paths of the example week
const FN = D.prob.fan;
function fan(d) {
  const inside = FN.y.map((v, i) => v >= FN.q[i][0] && v <= FN.q[i][18]), wd = FN.q.map(q => q[18] - q[0]), a = 24 * d;
  return { inside: 100 * mean(inside.map(Number)), width: mean(wd), dayIn: inside.slice(a, a + 24).filter(Boolean).length, w: [wd[a], wd[a + 12], wd[a + 23]], dayW: mean(wd.slice(a, a + 24)) };
}
function drawFan() {
  const d = +$('df-d').value, r = fan(d), x = hours(FN.first, FN.y.length), tr = [], h = range(0, 23, 1);
  [[0, 18, 0.30, '90% interval'], [2, 16, 0.45, '70% interval'], [4, 14, 0.65, '50% interval']].forEach(([a, b, op, nm]) => {
    tr.push({ x, y: FN.q.map(q => q[a]), mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' });
    tr.push({ x, y: FN.q.map(q => q[b]), mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: `rgba(205,0,0,${op})`, name: nm, hoverinfo: 'skip' });
  });
  tr.push({ x, y: FN.q.map(q => q[9]), mode: 'lines', name: 'Median', line: { color: K.red, width: 1.4 } });
  tr.push({ x, y: FN.y, mode: 'lines', name: 'Observed load', line: { color: K.blue, width: 1.4 } });
  plot('df-a', tr, lay({ margin: { l: 55, r: 10, t: 26, b: 44 }, title: sub('Quantile forecast of the week'),
    shapes: [{ type: 'rect', xref: 'x', yref: 'paper', x0: x[24 * d], x1: x[24 * d + 23], y0: 0, y1: 1, line: { color: K.navy, width: 1, dash: 'dot' }, fillcolor: 'rgba(0,0,0,0)' }],
    xaxis: AX('', { tickformat: '%d %b %Y', nticks: 4 }), yaxis: AX('Load (MW)') }));
  const pt = FN.paths[d].map(p => ({ x: h, y: p, mode: 'lines', line: { color: K.purple, width: 0.7 }, opacity: 0.6, showlegend: false, hoverinfo: 'skip' }));
  pt.push({ x: h, y: FN.y.slice(24 * d, 24 * d + 24), mode: 'lines', name: 'Observed load', line: { color: K.blue, width: 2.2 }, showlegend: false });
  plot('df-b', pt, lay({ margin: { l: 50, r: 8, t: 26, b: 44 }, title: sub('30 sample paths'), xaxis: AX('Hour of the day', { tickvals: [0, 6, 12, 18, 23] }), yaxis: AX('') }));
  out('df-out', T.fan(dfmt(FN.first), dfmt(stamp(FN.first, 24 * d).slice(0, 10)), { inside: nf(r.inside, 1), width: nf(r.width, 0), dayIn: r.dayIn,
    w0: nf(r.w[0], 0), w12: nf(r.w[1], 0), w23: nf(r.w[2], 0), a0: nf(FN.w90h[0], 0), a12: nf(FN.w90h[12], 0), a23: nf(FN.w90h[23], 0), n: FN.n_days }));
}

// ---------------------------------------------------------------- electricity: customer scales
const EL = D.elec, CU = EL.cust, kw = v => (v >= 100 ? Math.round(v) : +v.toFixed(1)).toLocaleString('en');
const custLabel = c => `${c.id} (mean ${kw(c.size)} kW)`;
function drawElecData() {
  const a = CU[+$('ed-a').value], b = CU[+$('ed-b').value], H = EL.hist, x = hours(EL.week_first, 168);
  plot('ed-h', [{ type: 'bar', x: H.count.map((_, i) => (H.edges[i] + H.edges[i + 1]) / 2), y: H.count, width: H.edges[1] - H.edges[0], marker: { color: K.blue },
    hovertemplate: '%{y} customers<extra></extra>' }],
  lay({ showlegend: false, shapes: [[a, K.red], [b, K.green]].map(([c, col]) => Object.assign(vline(Math.log10(c.size), col, 'dash'), { line: { color: col, width: 1.6, dash: 'dash' } })),
    xaxis: AX('Mean hourly load (kW, log scale)', { tickvals: [0, 1, 2, 3, 4], ticktext: ['1', '10', '100', '1,000', '10,000'] }), yaxis: AX('Number of customers') }));
  plot('ed-w', [[a, K.red], [b, K.green]].map(([c, col]) => ({ x, y: c.week, mode: 'lines', name: custLabel(c), line: { color: col, width: 1.4 } })),
    lay({ xaxis: AX('', { tickformat: '%d %b %Y', nticks: 4 }), yaxis: AX('Load / mean load') }));
  const s = EL.size;
  out('ed-out', T.elecData({ a: custLabel(a), b: custLabel(b), ra: a.rank, rb: b.rank, n: EL.n, ratio: nf(Math.max(a.size, b.size) / Math.min(a.size, b.size), 1),
    pa: nf(Math.max(...a.week), 2), pb: nf(Math.max(...b.week), 2), min: nf(s.min, 1), med: nf(s.median, 0), max: Math.round(s.max).toLocaleString('en'), top: nf(100 * s.top10_share, 0) }));
}

// ---------------------------------------------------------------- electricity: ND and NRMSE over test days and size groups
function elecScores(d, g) {
  const gs = g === 'all' ? [0, 1, 2] : [+g], days = range(0, d - 1, 1);
  const tot = M => sum(days.map(i => sum(gs.map(j => M[i][j])))), y = tot(EL.tot.y), n = d * sum(gs.map(j => EL.tot.n[j]));
  return EL.methods.map(k => ({ k, nd: tot(EL.sums[k].ae) / y, nrmse: Math.sqrt(tot(EL.sums[k].se) / n) / (y / n) }));
}
const ELAB = ['Seasonal naive (168)', 'Global LightGBM', 'DeepAR', 'DeepAR without<br>scale handling'], ECOL = [K.amber, K.blue, K.red, K.purple];
function drawElecScores() {
  const d = +$('es-d').value, g = $('es-g').value, R = elecScores(d, g);
  $('es-d-v').textContent = d;
  [['es-a', 'nd', 'ND', 150], ['es-b', 'nrmse', 'NRMSE', 14]].forEach(([id, key, t, l], q) => {
    const v = R.map(r => r[key]), p = EL.paper[key];
    plot(id, [{ type: 'bar', orientation: 'h', y: ELAB, x: v, marker: { color: ECOL }, text: v.map(z => nf(z, 3)), textposition: 'outside', cliponaxis: false, showlegend: false, hovertemplate: '%{x:.3f}<extra></extra>' },
      { x: [null], y: [null], mode: 'lines', name: 'DeepAR in the paper', line: { color: K.navy, width: 1.5, dash: 'dash' }, hoverinfo: 'skip' }],
    lay({ showlegend: true, margin: { l: l, r: 30, t: 14, b: 44 }, shapes: [Object.assign(vline(p, K.navy, 'dash'), { line: { color: K.navy, width: 1.5, dash: 'dash' } })], xaxis: AX(t, { range: [0, 1.25 * Math.max(...v, p)] }), yaxis: AX('', { autorange: 'reversed', showticklabels: q === 0 }) }));
  });
  out('es-out', T.elecScores(d, g, { nd: R.map(r => `${r.k} ${nf(r.nd, 3)}`).join(', '), nrmse: R.map(r => `${r.k} ${nf(r.nrmse, 3)}`).join(', '),
    best: R.reduce((a, r) => r.nd < a.nd ? r : a, R[0]).k }));
}

// ---------------------------------------------------------------- electricity: calibration and the forecast of one customer
const VLAB = { deepar: 'DeepAR', noscale: 'DeepAR without scale handling' }, VCOL = { deepar: K.red, noscale: K.purple }, VRGB = { deepar: '205,0,0', noscale: '142,68,173' };
function elecCust(i, v) {
  const c = CU[i], [q10, q50, q90] = c.q[v];
  return { c, q10, q50, q90, inside: c.y.filter((y, t) => y >= q10[t] && y <= q90[t]).length, nd: sum(c.y.map((y, t) => Math.abs(y - q50[t]))) / sum(c.y.map(Math.abs)) };
}
function drawElecCalib() {
  const i = +$('ec-c').value, v = $('ec-m').value, r = elecCust(i, v), x = hours(EL.test_first, 168), C = EL.coverage;
  plot('ec-a', [{ x: [0, 1], y: [0, 1], mode: 'lines', name: 'Perfect calibration', line: { color: K.navy, width: 1, dash: 'dash' }, hoverinfo: 'skip' },
    { x: EL.grid, y: C.deepar, mode: 'lines+markers', name: 'DeepAR', marker: { size: 5 }, line: { color: K.red, width: 1.6 } },
    { x: EL.grid, y: C.noscale, mode: 'lines+markers', name: 'without scale handling', marker: { size: 5 }, line: { color: K.purple, width: 1.6 } }],
  lay({ xaxis: AX('Quantile level'), yaxis: AX('Share of observations below') }));
  plot('ec-b', [{ x, y: r.q10, mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' },
    { x, y: r.q90, mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: `rgba(${VRGB[v]},0.35)`, name: '80% interval', hoverinfo: 'skip' },
    { x, y: r.q50, mode: 'lines', name: 'Median', line: { color: VCOL[v], width: 1.4 } },
    { x, y: r.c.y, mode: 'lines', name: 'Observed', line: { color: K.blue, width: 1.4 } }],
  lay({ xaxis: AX('', { tickformat: '%d %b %Y', nticks: 4 }), yaxis: AX(`Load of ${r.c.id} (kW)`) }));
  const f = a => `${nf(a[1], 2)}, ${nf(a[9], 2)}, ${nf(a[17], 2)}`;
  out('ec-out', T.elecCalib({ a: f(C.deepar), b: f(C.noscale), ca: nf(100 * EL.cover80.deepar, 1), cb: nf(100 * EL.cover80.noscale, 1),
    cust: custLabel(r.c), model: VLAB[v], inside: r.inside, nd: nf(r.nd, 3) }));
}

// ---------------------------------------------------------------- the load: MAE and RMSE of the nine methods
function drawLoadScores() {
  const e = endSlider('lo-e'), r = loadScores(e), S = r.S, y = ORDER.map(k => NM[k]), c = ORDER.map(k => COL[k]);
  [['lo-a', 'mae', 'MAE (MW)', 150], ['lo-b', 'rmse', 'RMSE (MW)', 14]].forEach(([id, key, t, l], q) => {
    const v = ORDER.map(k => S[k][key]);
    plot(id, [{ type: 'bar', orientation: 'h', y, x: v, marker: { color: c }, text: v.map(z => nf(z, 0)), textposition: 'outside', cliponaxis: false, hovertemplate: '%{x:.1f} MW<extra></extra>' }],
      lay({ showlegend: false, margin: { l: l, r: 30, t: 14, b: 44 }, xaxis: AX(t, { range: [0, 1.15 * Math.max(...v)] }), yaxis: AX('', { autorange: 'reversed', showticklabels: q === 0 }) }));
  });
  const nets = ORDER.filter(k => k !== 'snaive' && k !== 'lgb'), best = key => nets.reduce((a, k) => S[k][key] < S[a][key] ? k : a, nets[0]);
  const under = key => nets.filter(k => S[k][key] < S.lgb[key]).map(k => NM[k]);
  out('lo-out', T.loadScores(mlab(e), r.days, { mae: ORDER.map(k => `${NM[k]} ${nf(S[k].mae, 0)}`).join(', '), rmse: ORDER.map(k => `${NM[k]} ${nf(S[k].rmse, 0)}`).join(', '),
    bm: NM[best('mae')], um: under('mae'), ur: under('rmse') }));
}

// ---------------------------------------------------------------- the spread across seeds and the average of the first m runs
const SD = D.seeds, SK = SD.kinds;
function seeds(m, e) {
  const n = 24 * ndays(e), tot = a => sum(a.slice(0, e + 1)) / n;
  return { lgb: loadScores(e).S.lgb.mae, single: SK.map(k => SD.single[k].map(tot)), ens: SK.map(k => tot(SD.ens[k][m - 1])) };
}
function drawSeeds() {
  const m = +$('se-m').value, e = endSlider('se-e'), r = seeds(m, e);
  $('se-m-v').textContent = m;
  const xs = [], ys = [], cs = [], sy = [], tx = [];
  SK.forEach((k, i) => r.single[i].forEach((v, s) => { xs.push(v); ys.push(i); cs.push(COL[k]); sy.push(s < m ? 'circle' : 'circle-open'); tx.push(`${NM[k]}, seed ${SD.seeds[s]}`); }));
  plot('se-c', [{ x: xs, y: ys, mode: 'markers', name: 'single seed', text: tx, marker: { color: cs, symbol: sy, size: 11, opacity: 0.85, line: { width: 1.6, color: cs } }, hovertemplate: '%{text}: %{x:.1f} MW<extra></extra>' },
    { x: r.ens, y: [0, 1, 2], mode: 'markers', name: m === SD.seeds.length ? `average of the ${m} seeds` : m === 1 ? 'first seed' : `average of the first ${m} seeds`,
      marker: { color: K.navy, symbol: 'diamond', size: 12 }, hovertemplate: '%{x:.1f} MW<extra></extra>' },
    { x: [r.lgb, r.lgb], y: [-0.6, 2.6], mode: 'lines', name: NM.lgb, line: { color: COL.lgb, width: 1.6, dash: 'dash' }, hoverinfo: 'skip' }],
  lay({ xaxis: AX('MAE over the forecast days (MW)'), yaxis: AX('', { tickvals: [0, 1, 2], ticktext: SK.map(k => NM[k]), range: [2.6, -0.6] }) }));
  out('se-out', T.seeds(m, mlab(e), ndays(e), { ens: SK.map((k, i) => `${NM[k]} ${nf(r.ens[i], 0)}`).join(', '), lgb: nf(r.lgb, 0),
    rng: SK.map((k, i) => `${NM[k]} from ${nf(Math.min(...r.single[i]), 0)} to ${nf(Math.max(...r.single[i]), 0)}`).join(', '),
    below: SK.filter((k, i) => r.ens[i] < r.lgb).map(k => NM[k]) }));
}

// ---------------------------------------------------------------- the load: CRPS, coverage and PIT of DeepAR
const PR = D.prob, PCOL = { 'Seasonal naive + past errors': K.amber, 'LightGBM + past errors': K.blue, 'DeepAR': K.red };
function prob(e) {
  const n = 24 * ndays(e), S = {};
  PR.names.forEach(k => { const M = PR.m[k], pit = new Array(20).fill(0);
    for (let i = 0; i <= e; i++) M.pit[i].forEach((v, j) => { pit[j] += v; });
    S[k] = { crps: sum(M.crps.slice(0, e + 1)) / n, c90: 100 * sum(M.c90.slice(0, e + 1)) / n, w90: sum(M.w90.slice(0, e + 1)) / n, pit: pit.map(v => v / n * 20) };
    S[k].tails = 100 * (S[k].pit[0] + S[k].pit[19]) / 20; });
  return S;
}
function drawProb() {
  const e = endSlider('lp-e'), S = prob(e), y = ['Seasonal naive<br>+ past errors', 'LightGBM<br>+ past errors', 'DeepAR'], c = PR.names.map(k => PCOL[k]);
  const v = PR.names.map(k => S[k].crps), cv = PR.names.map(k => S[k].c90);
  plot('lp-a', [{ type: 'bar', orientation: 'h', y, x: v, marker: { color: c }, text: v.map(z => nf(z, 0)), textposition: 'outside', cliponaxis: false, hovertemplate: '%{x:.1f} MW<extra></extra>' }],
    lay({ showlegend: false, margin: { l: 105, r: 28, t: 14, b: 44 }, xaxis: AX('Mean CRPS (MW)', { range: [0, 1.22 * Math.max(...v)] }), yaxis: AX('', { autorange: 'reversed' }) }));
  plot('lp-b', [{ type: 'bar', orientation: 'h', y, x: cv, marker: { color: c }, text: cv.map(z => nf(z, 1) + '%'), textposition: 'outside', cliponaxis: false, hovertemplate: '%{x:.1f}%<extra></extra>' }],
    lay({ showlegend: false, margin: { l: 14, r: 40, t: 14, b: 44 }, shapes: [Object.assign(vline(90, K.navy, 'dash'), { line: { color: K.navy, width: 1.3, dash: 'dash' } })],
      xaxis: AX('Coverage, 90% interval (%)', { range: [Math.min(50, Math.floor(Math.min(...cv) - 5)), 100] }), yaxis: AX('', { autorange: 'reversed', showticklabels: false }) }));
  plot('lp-c', [{ type: 'bar', x: range(0, 19, 1).map(j => 0.025 + 0.05 * j), y: S.DeepAR.pit, width: 0.05, marker: { color: K.red }, hovertemplate: '%{y:.2f}<extra></extra>' }],
    lay({ showlegend: false, margin: { l: 44, r: 8, t: 14, b: 44 }, shapes: [Object.assign(hline(1, K.navy, 'dash'), { line: { color: K.navy, width: 1.3, dash: 'dash' } })],
      xaxis: AX('PIT of DeepAR', { range: [0, 1] }), yaxis: AX('Density') }));
  const d = S.DeepAR, l = S['LightGBM + past errors'], s = S['Seasonal naive + past errors'];
  out('lp-out', T.prob(mlab(e), ndays(e), { cd: nf(d.crps, 0), cl: nf(l.crps, 0), cs: nf(s.crps, 0), vd: nf(d.c90, 1), wd: nf(d.w90, 0), vl: nf(l.c90, 1), wl: nf(l.w90, 0),
    vs: nf(s.c90, 1), ws: nf(s.w90, 0), td: nf(d.tails, 1), tl: nf(l.tails, 1) }));
}

// ---------------------------------------------------------------- M5: WRMSSE and WSPL of the n products with the largest revenue
const M5 = D.m5, NI = M5.rev.length, MORD = range(0, NI - 1, 1).sort((a, b) => M5.rev[b] - M5.rev[a]);
const PN = Object.keys(M5.rmsse), QN = Object.keys(M5.spl), M5COL = [K.amber, K.teal, K.blue, K.red];
const br = s => s.replace(' around ', '<br>around ').replace(', last', ',<br>last').replace(' (negative', '<br>(negative').replace(' (Tweedie', '<br>(Tweedie').replace(' (28', '<br>(28');
function m5scores(n) {
  const it = MORD.slice(0, n), tot = sum(it.map(i => M5.rev[i])), w = A => sum(it.map(i => M5.rev[i] * A[i])) / tot;
  return { wrmsse: PN.map(k => w(M5.rmsse[k])), wspl: QN.map(k => w(M5.spl[k])), share: tot / sum(M5.rev) };
}
function drawM5() {
  const n = +$('ms-n').value, r = m5scores(n);
  $('ms-n-v').textContent = n;
  [['ms-a', PN, r.wrmsse, 'WRMSSE (revenue weights)'], ['ms-b', QN, r.wspl, 'WSPL (nine quantile levels)']].forEach(([id, names, v, t]) =>
    plot(id, [{ type: 'bar', orientation: 'h', y: names.map(br), x: v, marker: { color: M5COL }, text: v.map(z => nf(z, 3)), textposition: 'outside', cliponaxis: false, hovertemplate: '%{x:.4f}<extra></extra>' }],
      lay({ showlegend: false, margin: { l: 132, r: 36, t: 14, b: 44 }, xaxis: AX(t, { range: [0, 1.2 * Math.max(...v)] }), yaxis: AX('', { autorange: 'reversed', tickfont: { size: 10, color: K.navy } }) })));
  const lo = (names, v) => names[v.indexOf(Math.min(...v))];
  out('ms-out', T.m5(n, NI, { share: nf(100 * r.share, 1), wr: PN.map((k, i) => `${k} ${nf(r.wrmsse[i], 3)}`).join(', '), ws: QN.map((k, i) => `${k} ${nf(r.wspl[i], 4)}`).join(', '),
    br: lo(PN, r.wrmsse), bs: lo(QN, r.wspl) }));
}

// ---------------------------------------------------------------- M5: randomised PIT of the two laws
const PK = Object.keys(M5.pit), PITCOL = [K.blue, K.red], GLAB = ['all products', 'the slower-selling half of the products', 'the faster-selling half of the products'];
function m5pit(bins, g) {
  return PK.map(k => { const A = M5.pit[k][bins], c = g === 0 ? A[0].map((v, j) => v + A[1][j]) : A[g - 1], t = sum(c); return c.map(v => v / t * bins); });
}
function drawM5pit() {
  const bins = +$('mq-b').value, g = +$('mq-g').value, H = m5pit(bins, g), top = Math.max(1.6, 1.1 * Math.max(...H[0], ...H[1]));
  PK.forEach((k, q) => plot('mq-' + q, [{ type: 'bar', x: range(0, bins - 1, 1).map(j => (j + 0.5) / bins), y: H[q], width: 1 / bins, marker: { color: PITCOL[q] }, hovertemplate: '%{y:.2f}<extra></extra>' }],
    lay({ showlegend: false, title: sub(k), shapes: [Object.assign(hline(1, K.navy, 'dash'), { line: { color: K.navy, width: 1.3, dash: 'dash' } })], margin: { l: 44, r: 8, t: 26, b: 44 },
      xaxis: AX('Randomised PIT', { range: [0, 1] }), yaxis: AX(q ? '' : 'Density', { range: [0, top] }) })));
  out('mq-out', T.m5pit(GLAB[g], bins, g === 0 ? NI : M5.half[g - 1], { l0: nf(H[0][0], 2), l9: nf(H[0][bins - 1], 2), d0: nf(H[1][0], 2), d9: nf(H[1][bins - 1], 2) }));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const months = range(0, ME, 1), ci = range(0, CU.length - 1, 1);
  const fill = (id, sel) => { $(id).innerHTML = CU.map((c, i) => `<option value="${i}"${i === sel ? ' selected' : ''}>${custLabel(c)}</option>`).join(''); };
  fill('ed-a', EL.pick[0]); fill('ed-b', EL.pick[1]); fill('ec-c', EL.pick[1]);
  on(['wk-w', 'wk-s'], drawWeek); P('wk-play', 'wk-w', [0, 1, 2, 3], 1800);
  on(['bp-l'], drawBptt); P('bp-play', 'bp-l', range(0, 156, 12).concat([167]), 700);
  on(['cx-s', 'cx-l'], drawContext); P('cx-play', 'cx-l', range(0, CX.L.length - 1, 1), 1300);
  on(['tc-k', 'tc-n'], drawTcn); P('tc-play', 'tc-n', range(1, 10, 1), 900);
  on(['ad-i'], drawAdding); P('ad-play', 'ad-i', range(0, 7000, 200), 250);
  on(['lh-e'], drawHour); P('lh-play', 'lh-e', months, 500);
  on(['df-d'], drawFan); P('df-play', 'df-d', range(0, 6, 1), 1500);
  on(['ed-a', 'ed-b'], drawElecData); P('ed-play', 'ed-a', ci, 1400);
  on(['es-d', 'es-g'], drawElecScores); P('es-play', 'es-d', range(1, 7, 1), 1000);
  on(['ec-c', 'ec-m'], drawElecCalib); P('ec-play', 'ec-c', ci, 1400);
  on(['lo-e'], drawLoadScores); P('lo-play', 'lo-e', months, 500);
  on(['se-m', 'se-e'], drawSeeds); P('se-play', 'se-m', range(1, 5, 1), 1200);
  on(['lp-e'], drawProb); P('lp-play', 'lp-e', months, 500);
  on(['ms-n'], drawM5); P('ms-play', 'ms-n', [10, 20, 50, 100, 200, 400, NI], 1000);
  on(['mq-b', 'mq-g'], drawM5pit); P('mq-play', 'mq-g', [0, 1, 2], 1800);
  [drawWeek, drawBptt, drawContext, drawTcn, drawAdding, drawHour, drawFan, drawElecData, drawElecScores, drawElecCalib, drawLoadScores, drawSeeds,
    drawProb, drawM5, drawM5pit].forEach(f => f());
}
window.CH6 = { loadScores, week, bptt, context, rf, blocksFor, adding, fan, elecScores, elecCust, seeds, prob, m5scores, m5pit, sci };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('week')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
