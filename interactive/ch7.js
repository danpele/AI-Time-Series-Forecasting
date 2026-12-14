// Chapter 7 interactive page (neural basis expansion: N-BEATS, N-HiTS and TiDE): one block per data chart of the lecture.
// The forecasts and stack outputs of the networks come from interactive/ch7_data.js (Quantlets/Ch_07/export_interactive.py);
// the bases, the pooling and interpolation, the ensembles, the scores and the weight counts are computed in the browser.
// The TiDE and Romanian-load blocks are drawn only when their data and their blocks exist.
(function () {
'use strict';
const { mean, median, nf, $, AX: AX0, layout, plot, out, Player, range, vline, hline, rng } = window.AITSI;
const D = window.CH7_DATA, T = window.CH7_TEXT;
const AX = (t, e) => AX0(t, Object.assign({ zeroline: false }, e));      // no zero lines (as no gridlines)

// ---------------------------------------------------------------- colours of generate_all_charts.py / aits_style.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44', light: '#7EA6E0' };
const lay = extra => { const t = extra && extra.xaxis && extra.xaxis.title && extra.xaxis.title.text;
  return layout(Object.assign({ legend: { orientation: 'h', x: 0, xanchor: 'left', y: t ? -0.3 : -0.14, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } },
    margin: { l: 60, r: 14, t: 14, b: 44 } }, extra)); };
const sub = t => ({ text: t, font: { size: 11, color: K.navy } });
const dline = (x, c, dash) => Object.assign(vline(x, c, dash), { line: { color: c, width: 1.2, dash: dash || 'dash' } });
const sum = a => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i]; return s; };
const ptp = a => Math.max(...a) - Math.min(...a);
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const dfmt = s => { const [y, m, d] = s.slice(0, 10).split('-'); return `${+d} ${MON[+m - 1]} ${y}`; };
const big = v => Math.round(v).toLocaleString('en');
const has = id => typeof document !== 'undefined' && document.getElementById && !!document.getElementById(id);
function interp(xq, xs, ys) {                      // np.interp: xs increasing, constant beyond the ends
  return xq.map(x => {
    if (x <= xs[0]) return ys[0];
    const n = xs.length; if (x >= xs[n - 1]) return ys[n - 1];
    let j = 1; while (xs[j] < x) j++;
    const w = (x - xs[j - 1]) / (xs[j] - xs[j - 1]); return ys[j - 1] + w * (ys[j] - ys[j - 1]);
  });
}
const linspace = (a, b, n) => n === 1 ? [a] : range(0, n - 1, 1).map(i => a + (b - a) * i / (n - 1));
function ranks(a) {                                // average ranks (ties share the mean rank)
  const o = a.map((v, i) => [v, i]).sort((p, q) => p[0] - q[0]), rk = new Array(a.length);
  for (let i = 0; i < o.length;) { let j = i; while (j + 1 < o.length && o[j + 1][0] === o[i][0]) j++;
    for (let k = i; k <= j; k++) rk[o[k][1]] = (i + j) / 2 + 1; i = j + 1; }
  return rk;
}
function spearman(a, b) {
  const x = ranks(a), y = ranks(b), mx = mean(x), my = mean(y);
  let sxy = 0, sx = 0, sy = 0; x.forEach((v, i) => { sxy += (v - mx) * (y[i] - my); sx += (v - mx) ** 2; sy += (y[i] - my) ** 2; });
  return sxy / Math.sqrt(sx * sy);
}

// ================================================================ M4 HOURLY
const M4 = D.m4, NS = M4.ids.length, H = M4.H, TL = M4.tail;
function i16(s) {
  const b = atob(s), u = new Uint8Array(b.length);
  for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  return new Int16Array(u.buffer);
}
// decode codes of length n*w (rows: series) into values with the range [lo, hi] of each series
function dec(codes, w, lo, hi, off = 0) {
  const v = new Float64Array(NS * w);
  for (let i = 0; i < NS; i++) { const a = lo[i], s = (hi[i] - lo[i]) / 65534;
    for (let h = 0; h < w; h++) v[i * w + h] = a + (codes[off + i * w + h] + 32767) * s; }
  return v;
}
let _m4 = null;
function m4() {                                    // decoded once, on first use
  if (_m4) return _m4;
  const Fc = i16(M4.F), Bc = i16(M4.B), Pc = i16(M4.parts), n = NS * H;
  const F = M4.keys.map((_, m) => dec(Fc, H, M4.lo, M4.hi, m * n));
  const B = {}; M4.bench.forEach((k, m) => { B[k] = dec(Bc, H, M4.lo, M4.hi, m * n); });
  const P = new Float64Array(NS * 3 * H);
  for (let i = 0; i < NS; i++) for (let p = 0; p < 3; p++) { const a = M4.plo[i][p], s = (M4.phi[i][p] - a) / 65534, o = (i * 3 + p) * H;
    for (let h = 0; h < H; h++) P[o + h] = a + (Pc[o + h] + 32767) * s; }
  _m4 = { F, B, P, test: dec(i16(M4.test), H, M4.lo, M4.hi), past: dec(i16(M4.past), TL, M4.lo, M4.hi), ens: {} };
  return _m4;
}
const KEYS = M4.keys, IDX = { G: [], I: [], GI: [] };
KEYS.forEach((k, m) => { IDX[k[0]].push(m); IDX.GI.push(m); });
function medianOf(idx) {                           // median ensemble of the members idx (cell by cell, as np.median)
  const F = m4().F, n = NS * H, o = new Float64Array(n), b = new Float64Array(idx.length), k = idx.length;
  for (let c = 0; c < n; c++) { for (let j = 0; j < k; j++) b[j] = F[idx[j]][c]; b.sort(); o[c] = k % 2 ? b[(k - 1) / 2] : (b[k / 2 - 1] + b[k / 2]) / 2; }
  return o;
}
const ens = kind => { const E = m4().ens; return E[kind] || (E[kind] = medianOf(IDX[kind])); };
// mean sMAPE and MASE over the series `rows` and the first hN steps
function scores(f, hN = H, rows = null) {
  const M = m4(), y = M.test; let s = 0, q = 0, n = 0;
  const it = rows || range(0, NS - 1, 1);
  for (const i of it) { const sc = M4.sc[i];
    for (let h = 0; h < hN; h++) { const c = i * H + h, e = Math.abs(y[c] - f[c]); s += 200 * e / (Math.abs(y[c]) + Math.abs(f[c])); q += e / sc; n++; } }
  return { smape: s / n, mase: q / n };
}
// OWA relative to Naive2: the published Naive2 values on the 48 steps (as in the chapter), Naive2 on the same steps otherwise
function owa(sc, hN = H) {
  const n2 = hN === H ? { smape: M4.naive2[0], mase: M4.naive2[1] } : scores(m4().B.Naive2, hN);
  return 0.5 * (sc.smape / n2.smape + sc.mase / n2.mase);
}
const sidx = id => M4.ids.indexOf(id);
const row = (A, i, w = H) => Array.from(A.subarray(i * w, i * w + w));
const ser = (f, i) => { const y = row(m4().test, i), g = row(f, i); return { smape: mean(y.map((v, h) => 200 * Math.abs(v - g[h]) / (Math.abs(v) + Math.abs(g[h])))),
  mase: mean(y.map((v, h) => Math.abs(v - g[h]))) / M4.sc[i] }; };

// ---------------------------------------------------------------- an hourly series and two N-BEATS forecasts
function example(i) {
  const M = m4();
  return { G: ser(ens('G'), i), I: ser(ens('I'), i), N2: ser(M.B.Naive2, i), len: M4.len[i] };
}
function drawExample() {
  const i = +$('mx-s').value, M = m4(), r = example(i), n = M4.len[i], id = M4.ids[i];
  const x0 = range(n - TL, n - 1, 1), x1 = range(n, n + H - 1, 1);
  plot('mx-c', [{ x: x0, y: row(M.past, i, TL), mode: 'lines', name: 'Training data (last 7 days)', line: { color: K.navy, width: 1.4 } },
    { x: x1, y: row(M.test, i), mode: 'lines', name: 'Test data', line: { color: K.navy, width: 1.4, dash: 'dot' } },
    { x: x1, y: row(ens('G'), i), mode: 'lines', name: 'N-BEATS-G (median of 18)', line: { color: K.blue, width: 1.6 } },
    { x: x1, y: row(ens('I'), i), mode: 'lines', name: 'N-BEATS-I (median of 18)', line: { color: K.red, width: 1.6 } },
    { x: x1, y: row(M.B.Naive2, i), mode: 'lines', name: 'Naive2', line: { color: K.amber, width: 1.3, dash: 'dash' } }],
  lay({ shapes: [dline(n - 0.5, K.blue)], xaxis: AX(`Hour of series ${id} (M4 Hourly)`), yaxis: AX('Value') }));
  out('mx-out', T.example(id, n, { smape: `N-BEATS-G ${nf(r.G.smape, 1)}, N-BEATS-I ${nf(r.I.smape, 1)}, Naive2 ${nf(r.N2.smape, 1)}`,
    mase: `N-BEATS-G ${nf(r.G.mase, 3)}, N-BEATS-I ${nf(r.I.mase, 3)}, Naive2 ${nf(r.N2.mase, 3)}`,
    best: [['N-BEATS-G', r.G.smape], ['N-BEATS-I', r.I.smape], ['Naive2', r.N2.smape]].sort((a, b) => a[1] - b[1])[0][0] }));
}

// ---------------------------------------------------------------- partial forecasts of the generic N-BEATS
function stacks(e, s) {
  const P = M4.ex_parts[e], cum = [P[0].slice()];
  for (let k = 1; k < P.length; k++) cum.push(cum[k - 1].map((v, h) => v + P[k][h]));
  const contrib = P.slice(1).map(p => mean(p.map(Math.abs))), tot = sum(contrib);
  const top5 = contrib.slice().sort((a, b) => b - a).slice(0, 5);
  const y = row(m4().test, sidx(M4.ex_ids[e])), sm = f => mean(y.map((v, h) => 200 * Math.abs(v - f[h]) / (Math.abs(v) + Math.abs(f[h]))));
  return { cum, contrib, top5: sum(top5) / tot, upto: sum(contrib.slice(0, s)) / tot, sm: sm(cum[s]), sm30: sm(cum[30]), y };
}
function drawStacks() {
  const e = +$('ms-e').value, s = +$('ms-s').value, r = stacks(e, s), h = range(1, H, 1);
  $('ms-s-v').textContent = s;
  const lab = i => i === 0 ? 'Last observed value' : `After ${i} stack${i > 1 ? 's' : ''}`;
  const tr = [[0, K.amber], [1, K.purple], [5, K.blue], [30, K.red]].map(([i, c]) => ({ x: h, y: r.cum[i], mode: 'lines', name: lab(i), line: { color: c, width: i === s ? 2.6 : 1.5 } }));
  if (![0, 1, 5, 30].includes(s)) tr.push({ x: h, y: r.cum[s], mode: 'lines', name: lab(s), line: { color: K.green, width: 2.4 } });
  tr.push({ x: h, y: r.y, mode: 'lines', name: 'Test data', line: { color: K.navy, width: 1.2, dash: 'dot' } });
  plot('ms-a', tr, lay({ title: sub('Partial forecasts'), margin: { l: 55, r: 10, t: 26, b: 44 }, xaxis: AX('Forecast step h (hours)'), yaxis: AX('Value') }));
  plot('ms-b', [{ type: 'bar', x: range(1, 30, 1), y: r.contrib, marker: { color: r.contrib.map((_, k) => k < s ? K.blue : K.light) }, hovertemplate: 'stack %{x}: %{y:.3f}<extra></extra>' }],
    lay({ showlegend: false, title: sub('Mean absolute stack forecast'), margin: { l: 50, r: 10, t: 26, b: 44 }, xaxis: AX('Stack s of N-BEATS-G'), yaxis: AX('') }));
  out('ms-out', T.stacks(M4.ex_ids[e], s, { sm: nf(r.sm, 1), sm30: nf(r.sm30, 1), c1: nf(r.contrib[0], 2), c30: nf(r.contrib[29], 2),
    top5: nf(100 * r.top5, 0), upto: nf(100 * r.upto, 0) }));
}

// ---------------------------------------------------------------- trend and seasonality bases
function bases(Hh, p) {
  const t = range(0, Hh - 1, 1).map(i => i / Hh), Kh = Math.floor(Hh / 2 - 1);
  return { t, K: Kh, trend: range(0, p, 1).map(j => t.map(v => v ** j)), cos: i => t.map(v => Math.cos(2 * Math.PI * i * v)), sin: i => t.map(v => Math.sin(2 * Math.PI * i * v)) };
}
function drawBases() {
  const Hh = +$('bs-h').value, p = +$('bs-p').value, ip = $('bs-i');
  const b = bases(Hh, p); ip.max = b.K; if (+ip.value > b.K) ip.value = b.K;
  const i = +ip.value, x = range(1, Hh, 1), TC = [K.blue, K.red, K.green, K.purple, K.orange];
  $('bs-h-v').textContent = Hh; $('bs-p-v').textContent = p; $('bs-i-v').textContent = i;
  plot('bs-a', b.trend.map((v, j) => ({ x, y: v, mode: 'lines', name: `t<sup>${j}</sup>`, line: { color: TC[j], width: 1.8 } })),
    lay({ title: sub(`Trend basis, t = (h − 1)/H, degree ${p}`), margin: { l: 45, r: 10, t: 26, b: 44 }, xaxis: AX('Forecast step h (hours)'), yaxis: AX('') }));
  const S = [[b.cos(1), 'cos(2π 1 t)', K.blue], [b.cos(i), `cos(2π ${i} t)`, K.red], [b.sin(1), 'sin(2π 1 t)', K.purple]];
  plot('bs-b', (i === 1 ? [S[0], S[2]] : S).map(([y, nm, c]) => ({ x, y, mode: 'lines', name: nm, line: { color: c, width: 1.6 } })),
    lay({ title: sub('Seasonality basis (three of its rows)'), margin: { l: 45, r: 10, t: 26, b: 44 }, xaxis: AX('Forecast step h (hours)'), yaxis: AX('') }));
  const per = Hh / i;
  out('bs-out', T.bases(Hh, p, i, { K: b.K, ns: 2 * b.K + 1, per: Number.isInteger(per) ? per : nf(per, 1), day: per === 24 }));
}

// ---------------------------------------------------------------- decomposition of an hourly forecast by N-BEATS-I
const part = (i, p) => Array.from(m4().P.subarray((i * 3 + p) * H, (i * 3 + p + 1) * H));
const pvar = a => { const m = mean(a); return mean(a.map(v => (v - m) ** 2)); };
function decomp(i) {
  const lev = part(i, 0), tr = part(i, 1), se = part(i, 2), lt = lev.map((v, h) => v + tr[h]);
  return { lev, tr, se, lt, level: lev[0], trend: ptp(lt), season: ptp(se), share: pvar(se) / Math.max(pvar(se.map((v, h) => v + lt[h])), 1e-9) };
}
let _share = null;
const shareMedian = () => _share !== null ? _share : (_share = median(range(0, NS - 1, 1).map(i => decomp(i).share)));
function drawDecomp() {
  const i = +$('dc-s').value, r = decomp(i), h = range(1, H, 1), M = m4();
  const m = { l: 45, r: 8, t: 26, b: 44 };
  plot('dc-a', [{ x: h, y: row(M.test, i), mode: 'lines', name: 'Test data', line: { color: K.navy, width: 1.2, dash: 'dot' } },
    { x: h, y: row(ens('I'), i), mode: 'lines', name: 'Forecast', line: { color: K.red, width: 1.6 } }],
  lay({ title: sub('Forecast'), margin: m, xaxis: AX('Forecast step h (hours)'), yaxis: AX('') }));
  plot('dc-b', [{ x: h, y: r.lt, mode: 'lines', name: 'Level + trend stack', line: { color: K.blue, width: 1.8 } }],
    lay({ title: sub('Level + trend stack'), margin: m, xaxis: AX('Forecast step h (hours)'), yaxis: AX('') }));
  plot('dc-c', [{ x: h, y: r.se, mode: 'lines', name: 'Seasonality stack', line: { color: K.green, width: 1.6 } }],
    lay({ title: sub('Seasonality stack'), margin: m, shapes: [Object.assign(hline(0, K.navy, 'dash'), { line: { color: K.navy, width: 0.8, dash: 'dash' } })], xaxis: AX('Forecast step h (hours)'), yaxis: AX('') }));
  out('dc-out', T.decomp(M4.ids[i], { level: nf(r.level, 1), trend: nf(r.trend, 2), season: nf(r.season, 1), share: nf(100 * r.share, 1), med: nf(100 * shareMedian(), 1) }));
}

// ---------------------------------------------------------------- accuracy of the ensembles and the benchmarks
const ROWS = [['N-BEATS-G+I, median of 36', 'GI', K.green], ['N-BEATS-G, median of 18', 'G', K.blue], ['N-BEATS-I, median of 18', 'I', K.red],
  ['Smyl (ES-RNN), M4 winner', 'smyl', K.navy], ['LightGBM (Chapter 3)', 'LightGBM (Chapter 3)', K.purple], ['ARIMA', 'ARIMA', K.teal],
  ['sNaive', 'sNaive', K.amber], ['ETS', 'ETS', K.orange], ['Theta', 'Theta', K.crimson]];
const MEAS = [['owa', 'OWA'], ['smape', 'sMAPE'], ['mase', 'MASE']];
function m4scores(hN) {
  const R = {};
  ROWS.forEach(([, k]) => { if (k === 'smyl') return;
    const f = ['G', 'I', 'GI'].includes(k) ? ens(k) : m4().B[k], s = scores(f, hN); R[k] = { smape: s.smape, mase: s.mase, owa: owa(s, hN) }; });
  R.smyl = hN === H ? { owa: M4.smyl, smape: null, mase: null } : { owa: null, smape: null, mase: null };
  const n2 = hN === H ? { smape: M4.naive2[0], mase: M4.naive2[1] } : scores(m4().B.Naive2, hN);
  R.Naive2 = { smape: n2.smape, mase: n2.mase, owa: 1 };
  return R;
}
function drawScores() {
  const ms = MEAS[+$('sc-m').value], hN = +$('sc-h').value, R = m4scores(hN), d = ms[0] === 'smape' ? 2 : 3;
  $('sc-h-v').textContent = hN;
  const rows = ROWS.filter(([, k]) => R[k][ms[0]] !== null), v = rows.map(([, k]) => R[k][ms[0]]), ref = R.Naive2[ms[0]];
  plot('sc-c', [{ type: 'bar', orientation: 'h', y: rows.map(r => r[0]), x: v, marker: { color: rows.map(r => r[2]) }, text: v.map(z => nf(z, d)), textposition: 'outside', cliponaxis: false, showlegend: false, hovertemplate: '%{x:.3f}<extra></extra>' },
    { x: [null], y: [null], mode: 'lines', name: ms[0] === 'owa' ? 'Naive2 = 1' : 'Naive2', line: { color: K.navy, width: 1, dash: 'dash' }, hoverinfo: 'skip' }],
  lay({ margin: { l: 175, r: 30, t: 14, b: 44 }, shapes: [Object.assign(vline(ref, K.navy, 'dash'), { line: { color: K.navy, width: 1, dash: 'dash' } })],
    xaxis: AX(`${ms[1]}, first ${hN} test hours`, { range: [0, 1.12 * Math.max(...v, ref)] }), yaxis: AX('', { autorange: 'reversed' }) }));
  const pick = ['GI', 'G', 'I', 'LightGBM (Chapter 3)', 'ARIMA'];
  out('sc-out', T.scores(hN, { list: rows.map(([nm, k]) => `${nm.replace(', M4 winner', '')} ${nf(R[k][ms[0]], d)}`).join(', '), meas: ms[1],
    gi: `sMAPE ${nf(R.GI.smape, 3)}, MASE ${nf(R.GI.mase, 3)}`, lgb: `sMAPE ${nf(R['LightGBM (Chapter 3)'].smape, 3)}, MASE ${nf(R['LightGBM (Chapter 3)'].mase, 3)}`,
    arima: `sMAPE ${nf(R.ARIMA.smape, 3)}, MASE ${nf(R.ARIMA.mase, 3)}`, n2: `sMAPE ${nf(R.Naive2.smape, 3)}, MASE ${nf(R.Naive2.mase, 3)}`, pick }));
}

// ---------------------------------------------------------------- ensemble size and look-back
let _mem = null;
function members() {                               // sMAPE, MASE and OWA of each of the 36 networks
  if (_mem) return _mem;
  _mem = KEYS.map((k, m) => { const s = scores(m4().F[m]); return { key: k, smape: s.smape, mase: s.mase, owa: owa(s) }; });
  return _mem;
}
function byMult(loss) {
  const M = members(), R = {};
  ['G', 'I'].forEach(kind => { R[kind] = M4.mults.map(mu => mean(M.filter(r => r.key[0] === kind && r.key.endsWith('_' + mu) && (loss === 'all' || r.key.split('_')[1] === loss)).map(r => r.owa))); });
  return R;
}
function draws(k, n = 20) {                        // OWA of the median of k networks drawn without replacement
  const u = rng(2026 + k).u, res = [];
  for (let d = 0; d < (k === KEYS.length ? 1 : n); d++) {
    const pool = range(0, KEYS.length - 1, 1);
    for (let j = 0; j < k; j++) { const q = j + Math.floor(u() * (pool.length - j)); [pool[j], pool[q]] = [pool[q], pool[j]]; }
    res.push(owa(scores(medianOf(pool.slice(0, k)))));
  }
  return res;
}
const LOSSES = [['all', 'mean over the three losses'], ['smape', 'sMAPE loss'], ['mape', 'MAPE loss'], ['mase', 'MASE loss']];
function drawEnsemble() {
  const k = +$('en-k').value, li = +$('en-l').value, loss = LOSSES[li][0], c = M4.size_curve, dr = draws(k), bm = byMult(loss);
  $('en-k-v').textContent = k;
  const x = c.map(r => r[0]);
  plot('en-a', [{ x, y: c.map(r => r[2]), mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' },
    { x, y: c.map(r => r[3]), mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: 'rgba(26,58,110,0.3)', name: '5% to 95% of the draws', hoverinfo: 'skip' },
    { x, y: c.map(r => r[1]), mode: 'lines+markers', name: 'mean over 200 draws', marker: { size: 6 }, line: { color: K.blue, width: 1.6 } },
    { x: dr.map(() => k), y: dr, mode: 'markers', name: `${dr.length} new draws of ${k}`, marker: { color: K.red, size: 7, symbol: 'circle-open', line: { width: 1.5 } }, hovertemplate: '%{y:.3f}<extra></extra>' }],
  lay({ legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } }, margin: { l: 55, r: 10, t: 14, b: 44 }, xaxis: AX('Members in the median ensemble', { range: [0, 37] }), yaxis: AX('OWA') }));
  const L = M4.mults.map(m => m * H);
  plot('en-b', ['G', 'I'].map(kd => ({ x: L, y: bm[kd], mode: 'lines+markers', name: `N-BEATS-${kd}, ${LOSSES[li][1]}`, marker: { size: 6 }, line: { color: kd === 'G' ? K.blue : K.red, width: 1.6 } })),
    lay({ legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } }, margin: { l: 55, r: 10, t: 14, b: 44 }, xaxis: AX('Look-back L (hours)', { tickvals: L }), yaxis: AX('OWA of a single member') }));
  const ex = c.find(r => r[0] === k);
  out('en-out', T.ensemble(k, { n: dr.length, lo: nf(Math.min(...dr), 3), hi: nf(Math.max(...dr), 3), m: nf(mean(dr), 3),
    ex: ex ? { m: nf(ex[1], 3), lo: nf(ex[2], 3), hi: nf(ex[3], 3) } : null, loss: LOSSES[li][1],
    g: M4.mults.map((m, j) => `${m}H ${nf(bm.G[j], 3)}`).join(', '), i: M4.mults.map((m, j) => `${m}H ${nf(bm.I[j], 3)}`).join(', ') }));
}

// ================================================================ ETTm2
const E = D.ett, EH = E.h, PO = E.pool;
const CH = { HUFL: 'high useful load', HULL: 'high useless load', MUFL: 'middle useful load', MULL: 'middle useless load',
  LUFL: 'low useful load', LULL: 'low useless load', OT: 'oil temperature' };
const day = (first, i) => new Date(Date.parse(first + 'T00:00:00Z') + i * 864e5).toISOString().slice(0, 10);
const qstamp = (first, i) => new Date(Date.parse(first.replace(' ', 'T') + 'Z') + i * 9e5).toISOString().slice(0, 16).replace('T', ' ');

// ---------------------------------------------------------------- multi-rate sampling and hierarchical interpolation
function pooled(x, k) { const o = []; for (let j = 0; j < x.length / k; j++) o.push(Math.max(...x.slice(j * k, j * k + k))); return o; }
function knots(y, r) {
  const Hh = y.length, hh = range(0, Hh - 1, 1), m = Math.max(Math.floor(Hh / r), 2), kn = linspace(0, Hh - 1, m), val = interp(kn, hh, y);
  const f = interp(hh, kn, val);
  return { m, kn, val, f, mae: mean(f.map((v, h) => Math.abs(v - y[h]))) };
}
function pool(off) {
  const x = PO.z.slice(off, off + PO.L), y = PO.z.slice(off + PO.L, off + PO.L + PO.H);
  return { x, y, err: [24, 12, 8, 4, 1].map(r => [r, knots(y, r)]) };
}
const KERN = [2, 4, 8, 16, 32, 48, 96], RAT = [48, 32, 24, 16, 12, 8, 6, 4, 3, 2, 1];
function drawPool() {
  const off = +$('pl-o').value, k1 = KERN[+$('pl-k1').value], k2 = KERN[+$('pl-k2').value], r1 = RAT[+$('pl-r1').value], r2 = RAT[+$('pl-r2').value];
  const P = pool(off), t = range(-PO.L, -1, 1), hh = range(0, PO.H - 1, 1);
  $('pl-o-v').textContent = dfmt(qstamp(PO.start, off)) + ' ' + qstamp(PO.start, off).slice(11);
  const tr = [{ x: t, y: P.x, mode: 'lines', name: `Input, L = ${PO.L}`, line: { color: K.navy, width: 0.9 } }];
  [[k1, K.red], [k2, K.blue]].forEach(([k, c]) => tr.push({ x: t.filter((_, i) => i % k === 0).map(v => v + k), y: pooled(P.x, k), mode: 'lines', line: { shape: 'vh', color: c, width: 1.4 }, name: `MaxPool, kernel k = ${k}` }));
  plot('pl-a', tr, lay({ title: sub('Multi-rate sampling'), legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } }, margin: { l: 55, r: 10, t: 26, b: 44 }, xaxis: AX('Step before the forecast origin (15 minutes)'), yaxis: AX('OT, standardised') }));
  const tr2 = [{ x: hh, y: P.y, mode: 'lines', name: `Target, H = ${PO.H}`, line: { color: K.navy, width: 1 } }];
  [[r1, K.red], [r2, K.blue]].forEach(([r, c]) => { const q = knots(P.y, r);
    tr2.push({ x: hh, y: q.f, mode: 'lines', name: `${q.m} knots, r = ${r}`, line: { color: c, width: 1.5 } });
    tr2.push({ x: q.kn, y: q.val, mode: 'markers', marker: { color: c, size: 6 }, showlegend: false, hoverinfo: 'skip' }); });
  plot('pl-b', tr2, lay({ title: sub('Hierarchical interpolation'), legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } }, margin: { l: 55, r: 10, t: 26, b: 44 }, xaxis: AX('Forecast step h (15 minutes)'), yaxis: AX('OT, standardised') }));
  const q1 = knots(P.y, r1), q2 = knots(P.y, r2);
  out('pl-out', T.pool(dfmt(qstamp(PO.start, off)), { L: PO.L, H: PO.H, k1, k2, n1: PO.L / k1, n2: PO.L / k2, m1: q1.m, m2: q2.m, e1: nf(q1.mae, 3), e2: nf(q2.mae, 3),
    all: P.err.map(([, q]) => `${q.m} knots ${nf(q.mae, 3)}`).join(', ') }));
}

// ---------------------------------------------------------------- stack outputs of N-HiTS on a long horizon
function nhitsEx(h, s) {
  const A = E.m[`nhits_${h}`], B = E.m[`nbeats_${h}`], obs = A.obs.slice(2 * h);
  const part = A.parts.slice(0, s).reduce((acc, p) => acc.map((v, j) => v + p[j]), new Array(h).fill(E.mu));
  const mae = f => mean(obs.map((v, j) => Math.abs(v - f[j])));
  return { A, B, obs, part, rng: A.parts.map(ptp), knots: A.ratios.map(r => Math.max(Math.floor(h / r), 1)), maeA: mae(A.ex), maeB: mae(B.ex), maeP: mae(part) };
}
function drawNhits() {
  const h = EH[+$('ns-h').value], s = +$('ns-s').value, r = nhitsEx(h, s);
  $('ns-s-v').textContent = s;
  const t = range(-2 * h, h - 1, 1).map(v => v / 96), f = range(0, h - 1, 1).map(v => v / 96);
  plot('ns-a', [{ x: t, y: r.A.obs, mode: 'lines', name: 'Observed OT', line: { color: K.navy, width: 0.8 } },
    { x: f, y: s === 3 ? r.A.ex : r.part, mode: 'lines', name: s === 3 ? 'N-HiTS' : `N-HiTS, stack${s > 1 ? 's 1 to ' + s : ' 1'}`, line: { color: K.red, width: 1.4 } },
    { x: f, y: r.B.ex, mode: 'lines', name: 'N-BEATS', line: { color: K.teal, width: 1.2 } }],
  lay({ title: sub(`Forecast of ${h} steps (${nf(h / 96, h % 96 ? 1 : 0)} days)`), legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } },
    margin: { l: 55, r: 10, t: 26, b: 44 }, shapes: [dline(0, K.blue)], xaxis: AX('Days from the forecast origin'), yaxis: AX('Degrees Celsius') }));
  const SC = [K.blue, K.green, K.red];
  plot('ns-b', r.A.parts.map((p, i) => ({ x: f, y: p, mode: 'lines', name: `Stack ${i + 1} (k = ${r.A.kernels[i]}, r = ${r.A.ratios[i]})`, line: { color: SC[i], width: i < s ? 1.6 : 0.8, dash: i < s ? 'solid' : 'dot' } })),
    lay({ title: sub('Stack outputs of N-HiTS'), legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } }, margin: { l: 55, r: 10, t: 26, b: 44 },
      shapes: [Object.assign(hline(0, K.navy, 'dash'), { line: { color: K.navy, width: 0.6, dash: 'dash' } })], xaxis: AX('Days from the forecast origin'), yaxis: AX('Degrees Celsius') }));
  out('ns-out', T.nhits(h, s, { start: dfmt(r.A.start), k: r.A.kernels.join(', '), r: r.A.ratios.join(', '),
    st: r.rng.map((v, i) => `stack ${i + 1}: ${r.knots[i]} knot${r.knots[i] > 1 ? 's' : ''}, range ${nf(v, 1)}`).join('; '),
    a: nf(r.maeA, 2), b: nf(r.maeB, 2), p: nf(r.maeP, 2) }));
}

// ---------------------------------------------------------------- the ETTm2 data and its splits
function ettData(c) { const S = E.stats[c]; return { min: S.min, max: S.max, mean: S.mean, y: E.daily[c] }; }
function drawEttData() {
  const c = E.cols[+$('ed-c').value], r = ettData(c), x = r.y.map((_, i) => day(E.first, i));
  plot('ed-c1', [{ x, y: r.y, mode: 'lines', name: `${c === 'OT' ? 'Oil temperature (OT)' : c}, daily mean`, line: { color: K.blue, width: 1 } },
    { x: [null], y: [null], mode: 'lines', name: 'End of training (60%)', line: { color: K.red, width: 1.2, dash: 'dash' } },
    { x: [null], y: [null], mode: 'lines', name: 'End of validation (80%)', line: { color: K.green, width: 1.2, dash: 'dash' } }],
  lay({ shapes: [dline(E.end_train, K.red), dline(E.end_val, K.green)], xaxis: AX('', { tickformat: '%b %Y', nticks: 8 }), yaxis: AX(c === 'OT' ? 'Degrees Celsius' : c) }));
  out('ed-out', T.ettData(c, CH[c], { min: nf(r.min, 1), max: nf(r.max, 1), tr: nf(r.mean[0], 1), va: nf(r.mean[1], 1), te: nf(r.mean[2], 1),
    n: big(E.n), ntr: big(E.n_tr), nva: big(E.n_va), nte: big(E.n_te), et: dfmt(E.end_train), ev: dfmt(E.end_val), first: dfmt(E.first), last: dfmt(E.last), unit: c === 'OT' ? ' degrees' : '' }));
}

// ---------------------------------------------------------------- N-HiTS and N-BEATS by horizon
const RULES = ['chosen on the validation MAE', 'best draw on the test set', 'mean over the draws', 'worst draw on the test set'];
function pickDraw(R, rule, n) {                    // index of the draw kept among the first n draws
  const idx = range(0, Math.min(n, R.tv.length) - 1, 1);
  if (rule === 0) return idx.reduce((a, i) => R.tv[i] < R.tv[a] ? i : a, 0);
  if (rule === 1) return idx.reduce((a, i) => R.tmse[i] < R.tmse[a] ? i : a, 0);
  if (rule === 3) return idx.reduce((a, i) => R.tmse[i] > R.tmse[a] ? i : a, 0);
  return null;
}
function ettScores(rule) {
  const S = {};
  ['nhits', 'nbeats'].forEach(m => { S[m] = EH.map(h => { const R = E.m[`${m}_${h}`], j = pickDraw(R, rule, 99);
    return j === null ? { mse: mean(R.tmse), mae: mean(R.tmae) } : { mse: R.tmse[j], mae: R.tmae[j] }; }); });
  const gain = EH.map((_, i) => 100 * (1 - S.nhits[i].mse / S.nbeats[i].mse));
  return { S, gain, avg: mean(gain) };
}
function drawEttScores() {
  const rule = +$('es-r').value, r = ettScores(rule), NM = { nhits: 'N-HiTS', nbeats: 'N-BEATS' }, CO = { nhits: K.red, nbeats: K.blue };
  [['es-a', 'mse', 0], ['es-b', 'mae', 1]].forEach(([id, k, j], q) => {
    const tr = [];
    ['nhits', 'nbeats'].forEach(m => {
      tr.push({ x: EH, y: r.S[m].map(v => v[k]), mode: 'lines+markers', name: `${NM[m]} (this chapter)`, marker: { size: 7 }, line: { color: CO[m], width: 1.7 }, showlegend: q === 0 });
      tr.push({ x: EH, y: EH.map(h => E.pub[`nhits_${m}`][h][j]), mode: 'lines+markers', name: `${NM[m]}, reported`, marker: { size: 7, symbol: 'square-open' }, line: { color: CO[m], width: 1.2, dash: 'dash' }, showlegend: q === 0 });
    });
    plot(id, tr, lay({ legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } }, margin: { l: 55, r: 10, t: 14, b: 44 },
      xaxis: AX('Horizon H (steps of 15 minutes)', { type: 'log', tickvals: EH, ticktext: EH.map(String) }), yaxis: AX(`Test ${k.toUpperCase()} (standardised)`) }));
  });
  out('es-out', T.ettScores(RULES[rule], { nh: r.S.nhits.map((v, i) => `${EH[i]}: ${nf(v.mse, 3)}`).join(', '), nb: r.S.nbeats.map((v, i) => `${EH[i]}: ${nf(v.mse, 3)}`).join(', '),
    gain: r.gain.map((v, i) => `${nf(v, 1)}% at ${EH[i]}`).join(', '), avg: nf(r.avg, 1), pub: EH.map(h => `${h}: ${nf(E.pub.nhits_nhits[h][0], 3)}`).join(', ') }));
}

// ---------------------------------------------------------------- configuration search on the validation split
function search(n) {
  return EH.map(h => {
    const A = E.m[`nhits_${h}`], B = E.m[`nbeats_${h}`], na = Math.min(n, A.tv.length), nb = Math.min(n, B.tv.length);
    const ja = pickDraw(A, 0, na), jb = pickDraw(B, 0, nb), ia = range(0, na - 1, 1);
    return { h, na, nb, ja, jb, chosen: A.tmse[ja], best: Math.min(...A.tmse.slice(0, na)), worst: Math.max(...A.tmse.slice(0, na)), nbeats: B.tmse[jb],
      rho: na >= 3 ? spearman(ia.map(i => A.tv[i]), ia.map(i => A.tmse[i])) : null };
  });
}
function drawSearch() {
  const n = +$('eh-n').value, S = search(n);
  $('eh-n-v').textContent = n;
  S.forEach((s, q) => {
    const A = E.m[`nhits_${s.h}`], B = E.m[`nbeats_${s.h}`], ia = range(0, A.tv.length - 1, 1), ib = range(0, B.tv.length - 1, 1);
    const txt = i => `kernels (${A.tk[i].join(', ')}), factors (${A.tr[i].join(', ')})` + (A.tseed[i] !== undefined ? `, seed ${A.tseed[i]}` : '');
    const tr = [{ x: ia.map(i => A.tv[i]), y: ia.map(i => A.tmse[i]), mode: 'markers', name: 'N-HiTS draw', text: ia.map(txt),
      marker: { color: ia.map(i => i < s.na ? K.blue : 'rgba(0,0,0,0)'), size: 7, line: { color: ia.map(i => i < s.na ? K.blue : K.light), width: 1.2 } }, hovertemplate: '%{text}<br>validation MAE %{x:.4f}, test MSE %{y:.4f}<extra></extra>', showlegend: q >= 2 },
    { x: ib.map(i => B.tv[i]), y: ib.map(i => B.tmse[i]), mode: 'markers', name: 'N-BEATS seed', marker: { symbol: 'x-thin', size: 8, line: { color: ib.map(i => i < s.nb ? K.green : K.light), width: 1.6 } },
      hovertemplate: 'validation MAE %{x:.4f}, test MSE %{y:.4f}<extra>N-BEATS</extra>', showlegend: q >= 2 },
    { x: [A.tv[s.ja]], y: [A.tmse[s.ja]], mode: 'markers', name: 'chosen on validation', marker: { symbol: 'star', size: 15, color: K.red }, hoverinfo: 'skip', showlegend: q >= 2 }];
    plot('eh-' + q, tr, lay({ title: sub(`H = ${s.h}`), legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } }, showlegend: q >= 2,
      margin: { l: 55, r: 10, t: 26, b: 44 }, xaxis: AX('Validation MAE', { nticks: 4 }), yaxis: AX(q % 2 ? '' : 'Test MSE') }));
  });
  out('eh-out', T.search(n, Math.min(n, 10), { ch: S.map(s => `${s.h}: ${nf(s.chosen, 3)}`).join(', '), best: S.map(s => `${s.h}: ${nf(s.best, 3)}`).join(', '),
    rng: S.map(s => `${s.h}: ${nf(s.best, 3)} to ${nf(s.worst, 3)}`).join(', '), rho: S[0].rho === null ? null : S.map(s => `${s.h}: ${nf(s.rho, 2)}`).join(', ') }));
}

// ---------------------------------------------------------------- size and training time by horizon
const block = (nIn, w, layers, nb, nfc) => nIn * w + w + (layers - 1) * (w * w + w) + w * nb + nb + w * nfc + nfc;
function weights(h, w, mult, model) {              // weights of the three blocks of 2 hidden layers (formula of the slides)
  const L = mult * h, R = E.m[`${model}_${h}`];
  return R.kernels.map((k, i) => block(Math.ceil(L / k), w, 2, L, Math.max(Math.floor(h / R.ratios[i]), 1)));
}
function drawCost() {
  const w = +$('ec-w').value, mult = +$('ec-m').value, NM = { nhits: 'N-HiTS', nbeats: 'N-BEATS' }, CO = { nhits: K.red, nbeats: K.blue };
  $('ec-w-v').textContent = w; $('ec-m-v').textContent = `${mult}H`;
  const Wt = {}; ['nhits', 'nbeats'].forEach(m => { Wt[m] = EH.map(h => sum(weights(h, w, mult, m))); });
  plot('ec-a', ['nhits', 'nbeats'].map(m => ({ x: EH, y: Wt[m].map(v => v / 1e6), mode: 'lines+markers', name: NM[m], marker: { size: 7 }, line: { color: CO[m], width: 1.6 } })),
    lay({ margin: { l: 55, r: 10, t: 14, b: 44 }, xaxis: AX('Horizon H', { tickvals: EH }), yaxis: AX('Weights (millions)') }));
  plot('ec-b', ['nhits', 'nbeats'].map(m => ({ x: EH, y: EH.map(h => E.m[`${m}_${h}`].secs), mode: 'lines+markers', name: NM[m], marker: { size: 7 }, line: { color: CO[m], width: 1.6 } })),
    lay({ margin: { l: 55, r: 10, t: 14, b: 44 }, xaxis: AX('Horizon H', { tickvals: EH }), yaxis: AX('Training time (seconds)') }));
  const st = weights(720, w, mult, 'nhits');
  out('ec-out', T.cost(w, mult, { nh: Wt.nhits.map((v, i) => `${EH[i]}: ${big(v)}`).join(', '), nb: Wt.nbeats.map((v, i) => `${EH[i]}: ${big(v)}`).join(', '),
    save: EH.map((h, i) => `${nf(100 * (1 - Wt.nhits[i] / Wt.nbeats[i]), 0)}% at ${h}`).join(', '), st: st.map(big).join(', '),
    secs: EH.map(h => `${h}: ${nf(E.m[`nhits_${h}`].secs, 1)} and ${nf(E.m[`nbeats_${h}`].secs, 1)}`).join(', '), trained: w === 512 && mult === 5 }));
}

// ================================================================ TiDE (drawn only when D.tide exists)
const TD = D.tide;
function tideScores(meas, seed) {
  const R = {};
  ['ETTh1', 'ETTm2'].forEach(d => { R[d] = TD.h.map(h => { const a = TD.m[`${d}_${h}`][meas];
    return seed < 0 ? { v: mean(a), lo: Math.min(...a), hi: Math.max(...a) } : { v: a[Math.min(seed, a.length - 1)], lo: null, hi: null }; }); });
  return R;
}
function drawTideScores() {
  const mi = +$('ts-m').value, meas = ['mse', 'mae'][mi], seed = +$('ts-s').value, R = tideScores(meas, seed);
  ['ETTh1', 'ETTm2'].forEach((d, q) => {
    const r = R[d], tr = [{ x: TD.h, y: r.map(v => v.v), mode: 'lines+markers', name: seed < 0 ? 'TiDE, mean of 3 seeds (this chapter)' : `TiDE, seed ${seed + 1} (this chapter)`, marker: { size: 7 },
      line: { color: K.green, width: 1.7 }, showlegend: q === 0,
      error_y: seed < 0 ? { type: 'data', symmetric: false, array: r.map(v => v.hi - v.v), arrayminus: r.map(v => v.v - v.lo), color: K.green, thickness: 1.2, width: 4 } : undefined }];
    const pt = TD.pub[`tide_tide_${d}`], pn = TD.pub[`tide_nhits_${d}`];
    if (pt) tr.push({ x: TD.h, y: TD.h.map(h => pt[h][mi]), mode: 'lines+markers', name: 'TiDE, reported', marker: { size: 7, symbol: 'square-open' }, line: { color: K.green, width: 1.2, dash: 'dash' }, showlegend: q === 0 });
    if (pn) tr.push({ x: TD.h, y: TD.h.map(h => pn[h][mi]), mode: 'lines+markers', name: 'N-HiTS, reported by Das et al.', marker: { size: 7, symbol: 'diamond-open' }, line: { color: K.red, width: 1.2, dash: 'dash' }, showlegend: q === 0 });
    if (d === 'ETTm2' && meas === 'mse' && E && E.m.nhits_96) tr.push({ x: EH, y: EH.map(h => E.m[`nhits_${h}`].mse), mode: 'lines+markers', name: 'N-HiTS (this chapter)', marker: { size: 6 }, line: { color: K.red, width: 1.3 }, showlegend: true });
    plot('ts-' + q, tr, lay({ title: sub(d), legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } }, margin: { l: 55, r: 10, t: 26, b: 44 },
      xaxis: AX('Horizon H', { type: 'log', tickvals: TD.h, ticktext: TD.h.map(String) }), yaxis: AX(`Test ${meas.toUpperCase()} (standardised)`) }));
  });
  out('ts-out', T.tideScores(meas.toUpperCase(), seed, { h1: R.ETTh1.map((v, i) => `${TD.h[i]}: ${nf(v.v, 3)}`).join(', '), m2: R.ETTm2.map((v, i) => `${TD.h[i]}: ${nf(v.v, 3)}`).join(', '),
    p1: TD.pub.tide_tide_ETTh1 ? TD.h.map(h => `${h}: ${nf(TD.pub.tide_tide_ETTh1[h][mi], 3)}`).join(', ') : '',
    p2: TD.pub.tide_tide_ETTm2 ? TD.h.map(h => `${h}: ${nf(TD.pub.tide_tide_ETTm2[h][mi], 3)}`).join(', ') : '' }));
}
function drawTideExample() {
  const sel = +$('tx-s').value, X = TD.example, Lb = TD.L, h = X.h, t = range(-Lb, h - 1, 1).map(v => v / 96), f = range(0, h - 1, 1).map(v => v / 96);
  const obs = X.obs.slice(Lb), SC = [K.green, K.blue, K.red], show = sel < 0 ? X.ex.map((_, i) => i) : [Math.min(sel, X.ex.length - 1)];
  const tr = [{ x: t, y: X.obs, mode: 'lines', name: 'Observed OT', line: { color: K.navy, width: 0.8 } }].concat(
    show.map(i => ({ x: f, y: X.ex[i], mode: 'lines', name: `TiDE, seed ${i + 1}`, line: { color: SC[i % 3], width: 1.1 } })));
  plot('tx-c', tr, lay({ shapes: [dline(0, K.blue)], xaxis: AX(`Days from the origin (L = ${Lb}, H = ${h})`), yaxis: AX('Degrees Celsius') }));
  const mae = X.ex.map(e => mean(obs.map((v, j) => Math.abs(v - e[j]))));
  out('tx-out', T.tideExample(dfmt(X.start), { mae: mae.map((v, i) => `seed ${i + 1} ${nf(v, 2)}`).join(', '), spread: nf(mean(f.map((_, j) => ptp(X.ex.map(e => e[j])))), 2) }));
}

// ================================================================ THE ROMANIAN LOAD (drawn only when D.load exists)
const LD = D.load;
const LCOL = { snaive: K.amber, lgb: K.purple, rnn: K.orange, tcn: K.teal, deepar: K.crimson, nbeats_i: K.blue, nhits: K.red, tide: K.green };
const mlab = e => { const [y, m] = LD.months[e].split('-'); return MON[+m - 1] + ' ' + y; };
const ndays = e => sum(LD.ndays.slice(0, e + 1));
function loadScores(e) {
  const days = ndays(e), S = {};
  LD.order.forEach(k => { const M = LD.m[k]; S[k] = { mae: sum(M.ae.slice(0, e + 1)) / (24 * days), rmse: Math.sqrt(sum(M.se.slice(0, e + 1)) / (24 * days)) }; });
  return { S, days };
}
function drawLoadScores() {
  const e = +$('ls-e').value; $('ls-e-v').textContent = mlab(e);
  const r = loadScores(e), S = r.S, y = LD.order.map(k => LD.names[k]), c = LD.order.map(k => LCOL[k] || K.blue);
  [['ls-a', 'mae', 'MAE (MW)', 150], ['ls-b', 'rmse', 'RMSE (MW)', 14]].forEach(([id, key, t, l], q) => {
    const v = LD.order.map(k => S[k][key]);
    plot(id, [{ type: 'bar', orientation: 'h', y, x: v, marker: { color: c }, text: v.map(z => nf(z, 0)), textposition: 'outside', cliponaxis: false, hovertemplate: '%{x:.1f} MW<extra></extra>' }],
      lay({ showlegend: false, margin: { l: l, r: 30, t: 14, b: 44 }, xaxis: AX(t, { range: [0, 1.15 * Math.max(...v)] }), yaxis: AX('', { autorange: 'reversed', showticklabels: q === 0, automargin: q === 0 }) }));
  });
  const nets = LD.order.slice(5), best = nets.reduce((a, k) => S[k].mae < S[a].mae ? k : a, nets[0]);
  out('ls-out', T.loadScores(mlab(e), r.days, { mae: LD.order.map(k => `${LD.names[k]} ${nf(S[k].mae, 0)}`).join(', '), rmse: LD.order.map(k => `${LD.names[k]} ${nf(S[k].rmse, 0)}`).join(', '),
    best: LD.names[best], under: nets.filter(k => S[k].mae < S.lgb.mae).map(k => LD.names[k]) }));
}
const pctl = (a, p) => { const b = [...a].sort((x, y) => x - y), h = (b.length - 1) * p, k = Math.floor(h); return b[k] + (h - k) * ((b[k + 1] ?? b[k]) - b[k]); };
function loadStacks(w) {
  const W = LD.weeks[w], j0 = LD.days.indexOf(W.first), hrs = range(0, 23, 1);
  const st = A => ({ m: hrs.map(h => mean(A.map(d => d[h]))), lo: hrs.map(h => pctl(A.map(d => d[h]), 0.1)), hi: hrs.map(h => pctl(A.map(d => d[h]), 0.9)),
    wk: j0 >= 0 ? hrs.map(h => mean(A.slice(j0, j0 + 7).map(d => d[h]))) : null });
  const mae = {}; Object.keys(W.f).forEach(k => { mae[k] = mean(W.y.map((v, i) => Math.abs(v - W.f[k][i]))); });
  return { W, season: st(LD.season), trend: st(LD.trend), mae };
}
function drawLoadStacks() {
  const w = +$('lk-w').value, r = loadStacks(w), hrs = range(0, 23, 1), tr = [];
  [['season', 'Seasonality stack', K.green, '46,125,50'], ['trend', 'Trend stack', K.blue, '26,58,110']].forEach(([k, nm, c, rgb]) => {
    const s = r[k];
    tr.push({ x: hrs, y: s.lo, mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' });
    tr.push({ x: hrs, y: s.hi, mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: `rgba(${rgb},0.3)`, name: k === 'season' ? '10% to 90% of the days' : nm + ', 10% to 90%', hoverinfo: 'skip', showlegend: k === 'season' });
    tr.push({ x: hrs, y: s.m, mode: 'lines', name: nm + ', mean', line: { color: c, width: 1.8 } });
    if (s.wk) tr.push({ x: hrs, y: s.wk, mode: 'lines', name: nm + ', mean of the week', line: { color: c, width: 1.4, dash: 'dot' } });
  });
  plot('lk-a', tr, lay({ title: sub('Stack outputs over all forecast days'), legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } }, margin: { l: 55, r: 10, t: 26, b: 44 },
    shapes: [Object.assign(hline(0, K.navy, 'dash'), { line: { color: K.navy, width: 0.6, dash: 'dash' } })], xaxis: AX('Hour of the forecast day', { tickvals: [0, 6, 12, 18, 23] }), yaxis: AX('Contribution (MW)') }));
  const x = range(0, 7 * 24 - 1, 1).map(v => v / 24), NMS = { lgb: 'LightGBM (Chapter 3)', nbeats_i: 'N-BEATS-I', nhits: 'N-HiTS', tide: 'TiDE' };
  plot('lk-b', [{ x, y: r.W.y, mode: 'lines', name: 'Observed load', line: { color: K.navy, width: 1.4 } }].concat(['nbeats_i', 'nhits', 'tide'].filter(k => r.W.f[k]).map(k => ({ x, y: r.W.f[k], mode: 'lines', name: NMS[k], line: { color: LCOL[k], width: 1.2 } }))),
    lay({ title: sub('A week of day-ahead forecasts'), legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } }, margin: { l: 55, r: 10, t: 26, b: 44 },
      xaxis: AX(`Days from ${dfmt(r.W.first)}`), yaxis: AX('Load (MW)') }));
  out('lk-out', T.loadStacks(dfmt(r.W.first), { mae: Object.keys(r.mae).map(k => `${NMS[k] || k} ${nf(r.mae[k], 0)}`).join(', '),
    sr: nf(ptp(r.season.m), 0), tr: nf(ptp(r.trend.m), 0), peak: r.season.m.indexOf(Math.max(...r.season.m)), trough: r.season.m.indexOf(Math.min(...r.season.m)) }));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const exi = M4.ex_ids.map(sidx), fill = (id, sel) => {
    $(id).innerHTML = M4.ids.map((s, i) => `<option value="${i}"${i === sel ? ' selected' : ''}>${s}</option>`).join(''); };
  const first = [];
  if (has('m4_example')) { fill('mx-s', exi[0]); on(['mx-s'], drawExample); P('mx-play', 'mx-s', exi, 1800); first.push(drawExample); }
  if (has('m4_stacks')) { on(['ms-e', 'ms-s'], drawStacks); P('ms-play', 'ms-s', range(0, 30, 1), 450); first.push(drawStacks); }
  if (has('bases')) { on(['bs-h', 'bs-p', 'bs-i'], drawBases); P('bs-play', 'bs-i', range(1, 23, 1), 600); first.push(drawBases); }
  if (has('m4_decomp')) { fill('dc-s', exi[0]); on(['dc-s'], drawDecomp); P('dc-play', 'dc-s', exi, 1800); first.push(drawDecomp); }
  if (has('m4_scores')) { on(['sc-m', 'sc-h'], drawScores); P('sc-play', 'sc-h', [1, 6, 12, 18, 24, 30, 36, 42, 48], 900); first.push(drawScores); }
  if (has('m4_ensemble')) { on(['en-k', 'en-l'], drawEnsemble); P('en-play', 'en-k', [1, 2, 3, 6, 9, 12, 18, 24, 36], 1400); first.push(drawEnsemble); }
  if (has('pool')) { on(['pl-o', 'pl-k1', 'pl-k2', 'pl-r1', 'pl-r2'], drawPool); P('pl-play', 'pl-r2', range(0, RAT.length - 1, 1), 1000); first.push(drawPool); }
  if (has('nhits_stacks')) { on(['ns-h', 'ns-s'], drawNhits); P('ns-play', 'ns-s', [1, 2, 3], 1400); first.push(drawNhits); }
  if (has('ett_data')) { on(['ed-c'], drawEttData); P('ed-play', 'ed-c', range(0, E.cols.length - 1, 1), 1500); first.push(drawEttData); }
  if (has('ett_scores')) { on(['es-r'], drawEttScores); P('es-play', 'es-r', [0, 1, 2, 3], 1600); first.push(drawEttScores); }
  if (has('ett_search')) { on(['eh-n'], drawSearch); P('eh-play', 'eh-n', range(1, 20, 1), 700); first.push(drawSearch); }
  if (has('ett_cost')) { on(['ec-w', 'ec-m'], drawCost); P('ec-play', 'ec-m', range(1, 10, 1), 900); first.push(drawCost); }
  if (TD && has('tide_scores')) { on(['ts-m', 'ts-s'], drawTideScores); P('ts-play', 'ts-s', [-1, 0, 1, 2], 1500); first.push(drawTideScores); }
  if (TD && TD.example && has('tide_example')) { on(['tx-s'], drawTideExample); P('tx-play', 'tx-s', [-1, 0, 1, 2], 1500); first.push(drawTideExample); }
  if (LD && has('load_scores')) { const e = $('ls-e'); e.max = LD.months.length - 1; e.value = LD.months.length - 1;
    on(['ls-e'], drawLoadScores); P('ls-play', 'ls-e', range(0, LD.months.length - 1, 1), 500); first.push(drawLoadScores); }
  if (LD && has('load_stacks')) { $('lk-w').innerHTML = LD.weeks.map((W, i) => `<option value="${i}">Week from ${dfmt(W.first)}</option>`).join('');
    on(['lk-w'], drawLoadStacks); P('lk-play', 'lk-w', range(0, LD.weeks.length - 1, 1), 1800); first.push(drawLoadStacks); }
  first.forEach(f => f());
}
window.CH7 = { m4, ens, scores, owa, example, stacks, bases, decomp, shareMedian, m4scores, members, byMult, draws, pool, knots, nhitsEx, ettData,
  ettScores, search, spearman, weights, tideScores, loadScores, loadStacks };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('m4_example')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
