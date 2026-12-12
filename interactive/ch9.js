// Chapter 9 interactive page (linear and mixer models and the long-horizon benchmark debate): one block per data chart
// of the lecture. The scores and forecasts of the trained models come from interactive/ch9_data.js
// (Quantlets/Ch_09/export_interactive.py); the decomposition and forecast of DLinear for any window, the spectra and
// folds, the drop-last scores, the seed statistics, the training deviations of the Weather data and the
// Diebold–Mariano tests are computed in the browser. A block is drawn only when its data and its block exist.
(function () {
'use strict';
const { mean, nf, $, AX: AX0, layout, plot, out, Player, range, vline } = window.AITSI;
const D = window.CH9_DATA, T = window.CH9_TEXT;
const AX = (t, e) => AX0(t, Object.assign({ zeroline: false }, e));

// ---------------------------------------------------------------- colours and names of generate_all_charts.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44', light: '#7EA6E0' };
const COL = { dlinear: K.red, nlinear: K.blue, linear: K.green, rlinear: K.teal, ols: K.navy, olsn: K.amber,
  tsmixer: K.purple, timesnet: K.orange, patchtst: K.crimson, itrans: K.light, autoformer: K.green, nhits: K.amber,
  nbeats: K.teal, tide: K.amber, repeat: K.amber, snaive: K.teal };
const NAMES = { linear: 'Linear', nlinear: 'NLinear', dlinear: 'DLinear', rlinear: 'RLinear (RevIN)', ols: 'Least squares',
  olsn: 'Least squares, last value removed', tsmixer: 'TSMixer', timesnet: 'TimesNet', patchtst: 'PatchTST (Ch. 8)',
  itrans: 'iTransformer (Ch. 8)', autoformer: 'Autoformer (Ch. 8)', nhits: 'N-HiTS (Ch. 7)', nbeats: 'N-BEATS (Ch. 7)',
  tide: 'TiDE (Ch. 7)', repeat: 'Repeat', snaive: 'Seasonal naive' };
const SHORT = { olsn: 'OLS-N', nlinear: 'NLinear', dlinear: 'DLinear', tsmixer: 'TSMixer', timesnet: 'TimesNet',
  patchtst: 'PatchTST', itrans: 'iTransformer', autoformer: 'Autoformer', nhits: 'N-HiTS', nbeats: 'N-BEATS', tide: 'TiDE',
  repeat: 'Repeat', linear: 'Linear', rlinear: 'RLinear' };
const HS = [96, 192, 336, 720], SETS = ['ETTh1', 'ETTm2'], STEP = { ETTh1: 'hours', ETTm2: 'quarter-hours' };
const SEEDS = [2021, 2022, 2023, 2024, 2025];
const RDBU = [[0, '#053061'], [0.1, '#2166AC'], [0.2, '#4393C3'], [0.3, '#92C5DE'], [0.4, '#D1E5F0'], [0.5, '#F7F7F7'],
  [0.6, '#FDDBC7'], [0.7, '#F4A582'], [0.8, '#D6604D'], [0.9, '#B2182B'], [1, '#67001F']];        // matplotlib RdBu_r
const LEG = { orientation: 'h', x: 0, xanchor: 'left', y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } };
const lay = extra => layout(Object.assign({ legend: LEG, margin: { l: 60, r: 14, t: 26, b: 44 } }, extra));
const sub = t => ({ text: t, font: { size: 12, color: K.navy } });
const XH = (d, e) => AX(`Horizon H (${STEP[d]})`, Object.assign({ type: 'log', tickvals: HS, ticktext: HS.map(String) }, e));
const sum = a => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i]; return s; };
const sdp = a => { const m = mean(a); return Math.sqrt(sum(Array.from(a, v => (v - m) ** 2)) / a.length); };
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const dfmt = s => { const [y, m, d] = s.slice(0, 10).split('-'); return `${+d} ${MON[+m - 1]} ${y}`; };
const tfmt = s => dfmt(s) + (s.length > 10 ? ', ' + s.slice(11, 16) : '');
const big = v => Math.round(v).toLocaleString('en');
const has = id => typeof document !== 'undefined' && document.getElementById && !!document.getElementById(id);
const addMin = (s, k) => new Date(Date.parse(s.replace(' ', 'T').slice(0, 19) + 'Z') + k * 6e4).toISOString().slice(0, 19).replace('T', ' ');
const addDays = (s, k) => addMin(s.slice(0, 10) + ' 00:00:00', 1440 * k).slice(0, 10);
const p3 = p => p < 0.001 ? 'p < 0.001' : `p = ${nf(p, 3)}`;
function f32(s) {
  const b = atob(s), u = new Uint8Array(b.length);
  for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  return new Float32Array(u.buffer);
}
const dline = (x, c, dash) => Object.assign(vline(x, c, dash), { line: { color: c, width: 1.2, dash: dash || 'dot' } });

// ---------------------------------------------------------------- Student t and the Diebold–Mariano test
function betacf(a, b, x) {
  const FP = 1e-300; let qab = a + b, qap = a + 1, qam = a - 1, c = 1, d = 1 - qab * x / qap;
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
// as generate_all_charts.dm_test: HAC variance with h - 1 lags (rectangular, Bartlett if negative), HLN correction, t(T - 1)
function dmTest(d, h = 1) {
  const n = d.length, m = sum(d) / n, dc = Array.from(d, v => v - m);
  const hac = (q, bart) => { let v = 0; for (let t = 0; t < n; t++) v += dc[t] * dc[t]; v /= n;
    for (let k = 1; k <= q; k++) { const w = bart ? 1 - k / (q + 1) : 1; let s = 0; for (let t = k; t < n; t++) s += dc[t] * dc[t - k]; v += 2 * w * s / n; }
    return v; };
  let v = hac(h - 1, false); if (v <= 0) v = hac(Math.max(h - 1, 1), true);
  const dm = m / Math.sqrt(v / n), hln = Math.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n) * dm;
  return { T: n, dbar: m, hln, p: 2 * tsf(Math.abs(hln), n - 1) };
}
const dropLast = (se, B) => { const n = Math.floor(se.length / B) * B; return n ? mean(se.subarray ? se.subarray(0, n) : se.slice(0, n)) : NaN; };

// ---------------------------------------------------------------- seed statistics of the linear models
const LIN = D.lin;
// mean, min and max over the first k seeds; seed: 'mean' or an index
function linStat(m, d, h, mi = 0, k = 5) {
  const r = LIN[`${m}_${d}_${h}`]; if (!r) return null;
  const v = (mi ? r.mae : r.mse).slice(0, k);
  return { mean: mean(v), min: Math.min(...v), max: Math.max(...v), v, pub: r.pub ? r.pub[mi] : null, n: v.length };
}
const linVal = (m, d, h, seed, mi = 0) => { const r = LIN[`${m}_${d}_${h}`]; if (!r) return null; const v = mi ? r.mae : r.mse; return seed === 'mean' ? mean(v) : v[+seed]; };
const seedName = s => s === 'mean' ? 'mean of five seeds' : `seed ${SEEDS[+s]}`;
const SEED_OPTS = ['mean', '0', '1', '2', '3', '4'];

// ================================================================ THE ETT DATA AND THE SPLITS
const ETT = D.ett;
const CHN = { HUFL: 'high useful load', HULL: 'high useless load', MUFL: 'middle useful load', MULL: 'middle useless load',
  LUFL: 'low useful load', LULL: 'low useless load', OT: 'oil temperature' };
function ettStats(name, c) {
  const E = ETT[name], i = E.cols.indexOf(c), m = E.mean[c];
  return { m, z: (m[2] - E.mu[i]) / E.sd[i], E };
}
function drawEttData() {
  const c = ETT.ETTh1.cols[+$('ed-c').value], o = {};
  [['ed-a', 'ETTh1', 'hourly'], ['ed-b', 'ETTm2', '15 minutes']].forEach(([id, name, fr], j) => {
    const s = ettStats(name, c), E = s.E, y = E.daily[c], x = y.map((_, i) => addDays(E.first, i));
    const lab = ['Mean of training split', 'Mean of validation split', 'Mean of test split'], cl = [K.green, K.amber, K.red];
    const tr = [{ x, y, mode: 'lines', name: c === 'OT' ? 'Oil temperature, daily mean' : `${c}, daily mean`, line: { color: K.blue, width: 0.9 } }];
    E.seg.forEach((sg, k) => tr.push({ x: sg, y: [s.m[k], s.m[k]], mode: 'lines', name: lab[k], line: { color: cl[k], width: 3 } }));
    plot(id, tr, lay({ title: sub(`${name} (${fr})`), shapes: [dline(E.x_train, K.navy), dline(E.x_val, K.navy)],
      xaxis: AX('', { tickformat: '%b %Y', nticks: 5 }), yaxis: AX(c === 'OT' ? 'Degrees Celsius' : c) }));
    o[name] = { tr: nf(s.m[0], 1), va: nf(s.m[1], 1), te: nf(s.m[2], 1), z: nf(s.z, 2), ntr: big(E.n_tr), nva: big(E.n_va), nte: big(E.n_te),
      et: dfmt(E.seg[0][1]), ev: dfmt(E.seg[1][1]), last: dfmt(E.seg[2][1]) };
  });
  out('ed-out', T.ettData(c, CHN[c], o));
}

// ================================================================ A LINEAR MAP AGAINST A TRANSFORMER
function debate(mi, seed) {
  return HS.map(h => ({ h, dl: linVal('dlinear', 'ETTm2', h, seed, mi), af: D.debate.autoformer[h][mi], rep: D.base[`ETTm2_${h}`].repeat[mi],
    pdl: D.pub.dlinear_ETTm2[h][mi], prep: D.pub.repeat_ETTm2[h][mi] }));
}
function drawDebate() {
  const mi = +$('db-m').value, seed = $('db-s').value, R = debate(mi, seed), mt = mi ? 'MAE' : 'MSE';
  const ln = (k, nm, c, dash, sym, open) => ({ x: HS, y: R.map(r => r[k]), mode: 'lines+markers', name: nm,
    line: { color: c, width: dash ? 1.1 : 1.8, dash: dash || 'solid' }, marker: { symbol: sym, size: 7, color: open ? 'rgba(0,0,0,0)' : c, line: { color: c, width: 1.2 } } });
  plot('db-c', [ln('dl', `DLinear (this course, ${seedName(seed)})`, COL.dlinear, null, 'circle'), ln('pdl', 'DLinear, Table 2', COL.dlinear, 'dash', 'square', true),
    ln('af', 'Autoformer (this course, Chapter 8)', COL.autoformer, null, 'circle'), ln('rep', 'Repeat (this course)', COL.repeat, null, 'circle'),
    ln('prep', 'Repeat, Table 2', COL.repeat, 'dash', 'square', true)],
  lay({ xaxis: XH('ETTm2'), yaxis: AX(`Test ${mt} (standardised)`) }));
  out('db-out', T.debate(mt, seedName(seed), R.map(r => ({ h: r.h, dl: nf(r.dl, 3), af: nf(r.af, 3), rep: nf(r.rep, 3), pdl: nf(r.pdl, 3),
    gain: nf(100 * (1 - r.dl / r.af), 0) }))));
}

// ================================================================ LINEAR, NLINEAR, DLINEAR AGAINST TABLE 2
function linScores(mi, k) {
  const o = {};
  SETS.forEach(d => ['linear', 'nlinear', 'dlinear'].forEach(m => HS.forEach(h => { o[`${m}_${d}_${h}`] = linStat(m, d, h, mi, k); })));
  return o;
}
function drawLin() {
  const mi = +$('ls-m').value, k = +$('ls-k').value, S = linScores(mi, k), mt = mi ? 'MAE' : 'MSE';
  $('ls-k-v').textContent = k;
  SETS.forEach((d, di) => {
    const tr = [];
    ['linear', 'nlinear', 'dlinear'].forEach((m, j) => {
      const xs = HS.map(h => h * (1 + 0.04 * (j - 1))), r = HS.map(h => S[`${m}_${d}_${h}`]);
      tr.push({ x: xs, y: r.map(v => v.mean), mode: 'lines+markers', name: `${NAMES[m]}: ${k === 1 ? 'seed 2021' : k + ' seeds, mean and range'}`,
        line: { color: COL[m], width: 1.6 }, marker: { color: COL[m], size: 6 },
        error_y: { type: 'data', symmetric: false, array: r.map(v => v.max - v.mean), arrayminus: r.map(v => v.mean - v.min), color: COL[m], thickness: 1.2, width: 4 } });
      tr.push({ x: xs, y: r.map(v => v.pub), mode: 'lines+markers', name: `${NAMES[m]}, Table 2`,
        line: { color: COL[m], width: 1, dash: 'dash' }, marker: { symbol: 'square', size: 7, color: 'rgba(0,0,0,0)', line: { color: COL[m], width: 1.2 } } });
    });
    plot(di ? 'ls-b' : 'ls-a', tr, lay({ title: sub(d), xaxis: XH(d), yaxis: AX(`Test ${mt} (standardised)`), legend: Object.assign({}, LEG, { y: -0.32 }) }));
  });
  const cells = Object.values(S), inside = cells.filter(v => v.pub >= v.min - 1e-12 && v.pub <= v.max + 1e-12).length;
  const wide = Object.entries(S).sort((a, b) => (b[1].max - b[1].min) - (a[1].max - a[1].min))[0];
  out('ls-out', T.lin(mt, k, { inside, n: cells.length,
    rows: ['linear', 'nlinear', 'dlinear'].map(m => ({ m: NAMES[m], v: SETS.map(d => `${d} ` + HS.map(h => nf(S[`${m}_${d}_${h}`].mean, 3)).join(', ')).join('; '),
      p: SETS.map(d => HS.map(h => nf(S[`${m}_${d}_${h}`].pub, 3)).join(', ')).join('; ') })),
    wide: wide[0].split('_').map((v, i) => i ? v : NAMES[v]), wr: nf(wide[1].max - wide[1].min, 3), wmin: nf(wide[1].min, 3), wmax: nf(wide[1].max, 3) }));
}

// ================================================================ THE DECOMPOSITION OF ONE WINDOW
const DC = D.dec;
const WS = DC ? f32(DC.Ws) : null, WT = DC ? f32(DC.Wt) : null;
function movingAverage(x, k = 25) {
  const p = (k - 1) / 2, n = x.length, z = [];
  for (let i = -p; i < n + p; i++) z.push(x[Math.min(Math.max(i, 0), n - 1)]);
  const out_ = []; let s = 0; for (let i = 0; i < k; i++) s += z[i]; out_.push(s / k);
  for (let i = k; i < z.length; i++) { s += z[i] - z[i - k]; out_.push(s / k); }
  return out_;
}
const matvec = (W, x, H, L) => { const y = new Array(H).fill(0); for (let h = 0; h < H; h++) { let s = 0; const o = h * L; for (let j = 0; j < L; j++) s += W[o + j] * x[j]; y[h] = s; } return y; };
function decomp(s0) {
  const L = DC.L, H = DC.H, i0 = s0 - DC.row0, x = DC.z.slice(i0 - L, i0), y = DC.z.slice(i0, i0 + H);
  const t = movingAverage(x, 25), s = x.map((v, i) => v - t[i]), fs = matvec(WS, s, H, L), ft = matvec(WT, t, H, L);
  const f = fs.map((v, i) => v + ft[i] + DC.bias[i]);
  return { x, y, t, s, fs, ft, f, mae: mean(f.map((v, i) => Math.abs(v - y[i]))), tr: Math.max(...t) - Math.min(...t), rsd: sdp(s) };
}
const dateAt = (first, k) => addMin(first, 60 * k);
function drawDecomp() {
  const s0 = +$('dc-s').value, r = decomp(s0), when = dateAt(DC.first, s0 - DC.row0);
  $('dc-s-v').textContent = tfmt(when);
  const tt = range(-DC.L, -1, 1), th = range(1, DC.H, 1);
  plot('dc-a', [{ x: tt, y: r.x, mode: 'lines', name: 'Window x', line: { color: K.blue, width: 1 } },
    { x: tt, y: r.t, mode: 'lines', name: 'Trend: moving average of 25 hours', line: { color: K.red, width: 1.8 } },
    { x: tt, y: r.s, mode: 'lines', name: 'Remainder x − trend', line: { color: K.green, width: 0.9 } }],
  lay({ title: sub('Decomposition of the input'), xaxis: AX('Hours before the forecast origin'), yaxis: AX('Standardised OT') }));
  plot('dc-b', [{ x: th, y: r.y, mode: 'lines', name: 'Observed', line: { color: K.blue, width: 1 } },
    { x: th, y: r.f, mode: 'lines', name: 'DLinear forecast', line: { color: K.red, width: 1.8 } },
    { x: th, y: r.ft, mode: 'lines', name: 'Trend part W_t trend', line: { color: K.amber, width: 1.3, dash: 'dash' } },
    { x: th, y: r.fs, mode: 'lines', name: 'Remainder part W_s remainder', line: { color: K.green, width: 1.3, dash: 'dash' } }],
  lay({ title: sub('Forecast and its two parts'), xaxis: AX('Hours after the forecast origin'), yaxis: AX('') }));
  out('dc-out', T.decomp(tfmt(when), { mae: nf(r.mae, 2), tr: nf(r.tr, 2), rsd: nf(r.rsd, 2), pt: nf(mean(r.ft), 2), ps: nf(sdp(r.fs), 2) }));
}

// ================================================================ THE WEIGHTS OF DLINEAR
function weightStats(h) {             // h: 1-based forecast step
  const L = DC.L, H = DC.H, row = k => Array.from(WS.subarray((h - 1) * L, h * L)), rs = row();
  const rt = Array.from(WT.subarray((h - 1) * L, h * L));
  const same = mean(range(0, 23, 1).map(i => WS[i * L + L - 24 + i]));
  const rowSum = W => mean(range(0, H - 1, 1).map(i => sum(W.subarray(i * L, (i + 1) * L))));
  const top = rs.map((v, j) => [Math.abs(v), j - L]).sort((a, b) => b[0] - a[0]).slice(0, 3).map(v => v[1]);
  return { rs, rt, same, ts: rowSum(WT), ss: rowSum(WS), top, sums: [sum(rs), sum(rt)] };
}
function heat(W, H, L) { const z = []; for (let h = 0; h < H; h++) z.push(Array.from(W.subarray(h * L, (h + 1) * L))); return z; }
let HEAT = null;
function drawWeights() {
  const h = +$('wt-h').value, L = DC.L, H = DC.H, s = weightStats(h), xs = range(-L, -1, 1);
  $('wt-h-v').textContent = h;
  if (!HEAT) HEAT = [heat(WS, H, L), heat(WT, H, L)];
  [['wt-a', 0, WS, 'Remainder weights W_s'], ['wt-b', 1, WT, 'Trend weights W_t']].forEach(([id, k, W, tt]) => {
    let v = 0; for (let i = 0; i < W.length; i++) v = Math.max(v, Math.abs(W[i]));
    plot(id, [{ type: 'heatmap', z: HEAT[k], x: xs, y: range(1, H, 1), colorscale: RDBU, zmin: -v, zmax: v, colorbar: { thickness: 10, len: 0.9 } }],
      lay({ title: sub(tt), xaxis: AX('Input step (hours before the origin)'), yaxis: AX('Forecast step h', { autorange: 'reversed' }),
        shapes: [{ type: 'line', xref: 'paper', yref: 'y', x0: 0, x1: 1, y0: h, y1: h, line: { color: K.navy, width: 1.2, dash: 'dot' } }] }));
  });
  plot('wt-c', [{ x: xs, y: s.rs, mode: 'lines', name: `Row h = ${h} of W_s`, line: { color: K.red, width: 1.2 } },
    { x: xs, y: s.rt, mode: 'lines', name: `Row h = ${h} of W_t`, line: { color: K.blue, width: 1.2 } }],
  lay({ title: sub(`Weights of forecast step h = ${h}`), xaxis: AX('Input step (hours before the origin)'), yaxis: AX('Weight') }));
  out('wt-out', T.weights(h, { same: nf(s.same, 3), ts: nf(s.ts, 2), ss: nf(s.ss, 2), top: s.top.join(', '), rs: nf(s.sums[0], 2), rt: nf(s.sums[1], 2) }));
}

// ================================================================ LEAST SQUARES AGAINST THE TRAINED MODELS
function olsRows(d, mi, seed) {
  return HS.map(h => { const b = D.base[`${d}_${h}`]; return { h, ols: b.ols[mi], olsn: b.olsn[mi], linear: linVal('linear', d, h, seed, mi),
    nlinear: linVal('nlinear', d, h, seed, mi), dlinear: linVal('dlinear', d, h, seed, mi) }; });
}
function drawOls() {
  const mi = +$('ol-m').value, seed = $('ol-s').value, mt = mi ? 'MAE' : 'MSE', o = {};
  SETS.forEach((d, di) => {
    const R = olsRows(d, mi, seed), tr = ['ols', 'olsn', 'linear', 'nlinear', 'dlinear'].map(m => { const cf = m === 'ols' || m === 'olsn';
      return { x: HS, y: R.map(r => r[m]), mode: 'lines+markers', name: NAMES[m] + (cf ? ' (closed form)' : ` (Adam, ${seedName(seed)})`),
        line: { color: COL[m], width: cf ? 2.2 : 1.3, dash: cf ? 'solid' : 'dash' }, marker: { symbol: cf ? 'diamond' : 'circle', size: cf ? 8 : 6, color: COL[m] } }; });
    plot(di ? 'ol-b' : 'ol-a', tr, lay({ title: sub(d), xaxis: XH(d), yaxis: AX(`Test ${mt} (standardised)`), legend: Object.assign({}, LEG, { y: -0.32 }) }));
    o[d] = R.map(r => { const best = ['linear', 'nlinear', 'dlinear'].reduce((a, m) => r[m] < r[a] ? m : a, 'linear');
      return { h: r.h, ols: nf(r.ols, 3), olsn: nf(r.olsn, 3), best: SHORT[best], bv: nf(r[best], 3), win: r.olsn <= r[best] }; });
  });
  out('ol-out', T.ols(mt, seedName(seed), o));
}

// ================================================================ NORMALISATION OF THE WINDOW
function drawRevin() {
  const seed = $('rv-s').value, o = {};
  SETS.forEach((d, di) => {
    const v = m => HS.map(h => linVal(m, d, h, seed));
    plot(di ? 'rv-b' : 'rv-a', ['linear', 'nlinear', 'rlinear'].map(m => ({ x: HS, y: v(m), mode: 'lines+markers', name: NAMES[m],
      line: { color: COL[m], width: 1.8 }, marker: { color: COL[m], size: 7 } })), lay({ title: sub(d), xaxis: XH(d), yaxis: AX('Test MSE (standardised)') }));
    const lin = v('linear'), nl = v('nlinear'), rl = v('rlinear');
    o[d] = HS.map((h, i) => ({ h, g: nf(100 * (1 - rl[i] / lin[i]), 0), r: nf(rl[i], 3), n: nf(nl[i], 3), l: nf(lin[i], 3) }));
  });
  out('rv-out', T.revin(seedName(seed), o));
}

// ================================================================ TSMIXER
const TS = D.tsm;
function tsmVal(d, h, seed, mi = 0) { const r = TS[`${d}_${h}`]; if (!r) return null; const v = mi ? r.mae : r.mse; return seed === 'mean' ? mean(v) : v[+seed]; }
function drawTsm() {
  const seed = $('ts-s').value, nr = $('ts-r').value === '1', o = {};
  SETS.forEach((d, di) => {
    const R = HS.map(h => TS[`${d}_${h}`]), mu = HS.map(h => tsmVal(d, h, seed));
    const tr = [{ x: HS, y: mu, mode: 'lines+markers', name: `TSMixer: ${seed === 'mean' ? 'seeds, mean and range' : 'seed ' + SEEDS[+seed]}`,
      line: { color: COL.tsmixer, width: 1.8 }, marker: { color: COL.tsmixer, size: 7 },
      error_y: seed === 'mean' ? { type: 'data', symmetric: false, array: R.map((r, i) => Math.max(...r.mse) - mu[i]), arrayminus: R.map((r, i) => mu[i] - Math.min(...r.mse)), color: COL.tsmixer, thickness: 1.2, width: 4 } : { visible: false } },
    { x: HS, y: R.map(r => r.pub[0]), mode: 'lines+markers', name: 'TSMixer, Table 3', line: { color: COL.tsmixer, width: 1.1, dash: 'dash' },
      marker: { symbol: 'square', size: 7, color: 'rgba(0,0,0,0)', line: { color: COL.tsmixer, width: 1.2 } } },
    { x: HS, y: HS.map(h => linVal('dlinear', d, h, 'mean')), mode: 'lines+markers', name: 'DLinear (five seeds)', line: { color: COL.dlinear, width: 1.2 }, marker: { color: COL.dlinear, size: 6 } }];
    if (nr) tr.push({ x: HS, y: R.map(r => r.norev ? r.norev[0] : null), mode: 'lines+markers', name: 'TSMixer without RevIN (seed 2021)',
      line: { color: COL.tsmixer, width: 1.2, dash: 'dot' }, marker: { symbol: 'x', size: 7, color: COL.tsmixer } });
    plot(di ? 'ts-b' : 'ts-a', tr, lay({ title: sub(d), xaxis: XH(d), yaxis: AX('Test MSE (standardised)') }));
    o[d] = HS.map((h, i) => ({ h, v: nf(mu[i], 3), p: nf(R[i].pub[0], 3), n: R[i].mse.length, lo: nf(Math.min(...R[i].mse), 3), hi: nf(Math.max(...R[i].mse), 3),
      nr: R[i].norev ? nf(R[i].norev[0], 3) : '—', gap: nf(100 * (mu[i] / R[i].pub[0] - 1), 1) }));
  });
  out('ts-out', T.tsm(seed === 'mean' ? 'mean over the seeds' : 'seed ' + SEEDS[+seed], nr, o));
}

// ================================================================ PERIODS OF ONE WINDOW AND ITS 2D FOLD
const FF = D.fft;
function spectrum(s) {               // s: row index of the forecast origin (window s - 96 .. s - 1)
  const n = 96, i0 = s - FF.row0, amp = new Array(49).fill(0);
  FF.Z.forEach(z => { const x = z.slice(i0 - n, i0);
    for (let f = 0; f <= 48; f++) { let re = 0, im = 0; for (let t = 0; t < n; t++) { const a = 2 * Math.PI * f * t / n; re += x[t] * Math.cos(a); im -= x[t] * Math.sin(a); } amp[f] += Math.hypot(re, im) / FF.Z.length; } });
  amp[0] = 0;
  const top = amp.map((v, f) => [v, f]).sort((a, b) => b[0] - a[0]).slice(0, 5).map(v => v[1]);
  const per = top.map(f => Math.floor(n / f)), p = per[0], ot = FF.Z[6].slice(i0 - n, i0), rows = Math.ceil(n / p), fold = [];
  for (let r = 0; r < rows; r++) fold.push(range(0, p - 1, 1).map(j => r * p + j < n ? ot[r * p + j] : null));
  return { amp, top, per, p, fold, rows };
}
function drawFft() {
  const s = +$('ff-s').value, r = spectrum(s), a = dateAt(FF.first, s - 96 - FF.row0), b = dateAt(FF.first, s - 1 - FF.row0);
  $('ff-s-v').textContent = tfmt(b);
  const fs = range(1, 48, 1);
  plot('ff-a', [{ type: 'bar', x: fs, y: fs.map(f => r.top.includes(f) ? null : r.amp[f]), name: 'Amplitude, mean of the 7 channels', marker: { color: K.blue } },
    { type: 'bar', x: r.top, y: r.top.map(f => r.amp[f]), name: 'Top 5 frequencies', marker: { color: K.red } }],
  lay({ title: sub('Spectrum of one window'), barmode: 'overlay', bargap: 0.2, xaxis: AX('Frequency f (cycles per 96 hours)'), yaxis: AX('Amplitude') }));
  plot('ff-b', [{ type: 'heatmap', z: r.fold, x: range(0, r.p - 1, 1), y: range(1, r.rows, 1), colorscale: RDBU, colorbar: { thickness: 10, len: 0.9 }, hoverongaps: false }],
    lay({ title: sub('Oil temperature folded into 2D'), xaxis: AX(`Hour within the period of ${r.p} hours`), yaxis: AX('Cycle', { autorange: 'reversed', dtick: 1 }) }));
  out('ff-out', T.fft(tfmt(a), tfmt(b), { f: r.top.join(', '), per: r.per.join(', '), amp: r.top.map(f => nf(r.amp[f], 1)).join(', '), p: r.p, rows: r.rows }));
}

// ================================================================ TIMESNET
const TN = D.tnet;
const TNB = [['256', 'Test batch 256 (the default of the code)'], ['32', 'Test batch 32'], ['1', 'Test batch 1 (one window at a time)']];
const tnVal = (r, b) => b === '256' ? r.mse : b === '32' ? r.b32[0] : r.b1[0];
function drawTnet() {
  const b = $('tn-b').value, o = {};
  SETS.forEach((d, di) => {
    const R = HS.map(h => TN[`${d}_${h}`]);
    plot(di ? 'tn-b2' : 'tn-a', [{ x: HS, y: R.map(r => tnVal(r, b)), mode: 'lines+markers', name: `TimesNet (this course, test batch ${b})`, line: { color: COL.timesnet, width: 1.8 }, marker: { color: COL.timesnet, size: 7 } },
      { x: HS, y: R.map(r => r.pub[0]), mode: 'lines+markers', name: 'TimesNet, Table 13', line: { color: COL.timesnet, width: 1.1, dash: 'dash' }, marker: { symbol: 'square', size: 7, color: 'rgba(0,0,0,0)', line: { color: COL.timesnet, width: 1.2 } } },
      { x: HS, y: R.map(r => r.pub_dl96[0]), mode: 'lines+markers', name: 'DLinear (L = 96), Table 13', line: { color: COL.dlinear, width: 1.1, dash: 'dash' }, marker: { symbol: 'diamond', size: 7, color: 'rgba(0,0,0,0)', line: { color: COL.dlinear, width: 1.2 } } },
      { x: HS, y: HS.map(h => linVal('dlinear', d, h, 'mean')), mode: 'lines+markers', name: 'DLinear (L = 336), this course', line: { color: COL.dlinear, width: 1.2 }, marker: { color: COL.dlinear, size: 6 } }],
    lay({ title: sub(d), xaxis: XH(d), yaxis: AX('Test MSE (standardised)') }));
    o[d] = HS.map((h, i) => ({ h, v: nf(tnVal(R[i], b), 3), p: nf(R[i].pub[0], 3), b1: nf(R[i].b1[0], 3), b32: nf(R[i].b32[0], 3), d96: nf(R[i].pub_dl96[0], 3), d336: nf(linVal('dlinear', d, h, 'mean'), 3) }));
  });
  out('tn-out', T.tnet(b, o));
}

// ================================================================ THE LOOK-BACK WINDOW
const LK = D.look;
const LKS = [['dlinear', 96, 'solid', COL.dlinear], ['nlinear', 96, 'dash', K.amber], ['dlinear', 720, 'solid', COL.nlinear], ['nlinear', 720, 'dash', K.teal]];
function drawLook() {
  const li = +$('lb-l').value, Lb = LK.L[li], o = {};
  $('lb-l-v').textContent = Lb;
  SETS.forEach((d, di) => {
    const tr = LKS.filter(([m, h]) => LK.m[`${m}_${d}_${h}`]).map(([m, h, dash, c]) => ({ x: LK.L, y: LK.m[`${m}_${d}_${h}`], mode: 'lines+markers', name: `${NAMES[m]}, H = ${h}`,
      line: { color: c, width: 1.6, dash }, marker: { color: c, size: 6 } }));
    plot(di ? 'lb-b' : 'lb-a', tr, lay({ title: sub(d), xaxis: AX(`Look-back window L (${STEP[d]})`, { type: 'log', tickvals: LK.L, ticktext: LK.L.map(String) }),
      yaxis: AX('Test MSE (standardised)'), shapes: [dline(Lb, K.navy)] }));
    o[d] = LKS.filter(([m, h]) => LK.m[`${m}_${d}_${h}`]).map(([m, h]) => { const v = LK.m[`${m}_${d}_${h}`], bi = v.indexOf(Math.min(...v));
      return { m: NAMES[m], h, v: nf(v[li], 3), best: LK.L[bi], bv: nf(v[bi], 3) }; });
  });
  out('lb-out', T.look(Lb, o));
}

// ================================================================ DROP THE LAST TEST BATCH
const DR = D.drop;
const DRM = ['dlinear', 'nlinear', 'tsmixer', 'timesnet', 'patchtst', 'itrans'];
const DRSE = {};
const drSe = (m, h) => { const k = `${m}_${h}`; if (!(k in DRSE)) DRSE[k] = DR.models[k] ? f32(DR.models[k]) : null; return DRSE[k]; };
function dropScores(h, B) {
  return DRM.filter(m => drSe(m, h)).map(m => { const se = drSe(m, h); return { m, all: mean(se), b: dropLast(se, B), N: se.length, curve: DR.batches.slice(1).map(bb => dropLast(se, bb)) }; });
}
function drawDrop() {
  const h = +$('dl-h').value, B = +$('dl-b').value, R = dropScores(h, B), bs = DR.batches.slice(1);
  $('dl-b-v').textContent = B;
  const tr = [];
  R.forEach(r => { tr.push({ x: bs, y: r.curve, mode: 'lines+markers', name: NAMES[r.m], line: { color: COL[r.m], width: 1.6 }, marker: { color: COL[r.m], size: 6 } });
    tr.push({ x: [32], y: [r.all], mode: 'markers', showlegend: false, hoverinfo: 'y', marker: { symbol: 'line-ew', size: 14, line: { color: COL[r.m], width: 2 } } }); });
  plot('dl-a', tr, lay({ title: sub(`ETTh1, H = ${h}, this course`), xaxis: AX('Test batch size B', { type: 'log', tickvals: bs, ticktext: bs.map(String) }),
    yaxis: AX('Test MSE, last batch dropped'), shapes: B >= 32 ? [dline(B, K.navy)] : [] }));
  const tf = DR.tfb, tb = tf.batch.slice(1), tc = { PatchTST: COL.patchtst, DLinear: COL.dlinear, FEDformer: K.green };
  plot('dl-c', ['PatchTST', 'DLinear', 'FEDformer'].map(k => ({ x: tb, y: tf[k].slice(1), mode: 'lines+markers', name: `${k}, Qiu et al. (2024), Table 2`,
    line: { color: tc[k], width: 1.3, dash: 'dash' }, marker: { symbol: 'square', size: 7, color: 'rgba(0,0,0,0)', line: { color: tc[k], width: 1.2 } } })),
  lay({ title: sub('ETTh2, H = 336, published'), xaxis: AX('Test batch size B', { type: 'log', tickvals: tb, ticktext: tb.map(String) }), yaxis: AX('Test MSE, last batch dropped') }));
  const N = R[0].N, ordA = [...R].sort((a, b) => a.all - b.all).map(r => SHORT[r.m]), ordB = [...R].sort((a, b) => a.b - b.b).map(r => SHORT[r.m]);
  let flips = 0, pairs = 0; for (let i = 0; i < R.length; i++) for (let j = i + 1; j < R.length; j++) { pairs++; if ((R[i].all < R[j].all) !== (R[i].b < R[j].b)) flips++; }
  out('dl-out', T.drop(h, B, { N: big(N), drop: N % B, share: nf(100 * (N % B) / N, 1), rows: R.map(r => `${SHORT[r.m]} ${nf(r.all, 3)} → ${nf(r.b, 3)} (${nf(100 * (r.b / r.all - 1), 1)}%)`).join('; '),
    ordA: ordA.join(', '), ordB: ordB.join(', '), flips, pairs }));
}

// ================================================================ THE WEATHER DATA
const WE = D.wth;
const symlog = v => v === null ? null : Math.abs(v) <= 100 ? v / 100 : Math.sign(v) * (1 + Math.log10(Math.abs(v) / 100));
const SYMT = [-10000, -1000, -100, 0, 100, 1000];
function weatherVar(c) {
  const S = WE.series[c], tr = f32(S.train), raw = Array.from(tr), cl = raw.slice(), n = cl.length;
  // linear interpolation of the -9999 codes (ends: nearest value), as pandas interpolate(limit_direction='both')
  let i = 0; while (i < n) { if (cl[i] <= -9998) { let j = i; while (j < n && cl[j] <= -9998) j++;
    const a = i > 0 ? cl[i - 1] : null, b = j < n ? cl[j] : null;
    for (let k = i; k < j; k++) cl[k] = a === null ? b : b === null ? a : a + (b - a) * (k - i + 1) / (j - i + 1); i = j; } else i++; }
  return { S, sdRaw: sdp(raw), sdCl: sdp(cl), mRaw: mean(raw), mCl: mean(cl) };
}
function drawWeather() {
  const c = WE.vars[+$('we-v').value], w = weatherVar(c), nh = w.S.raw_h.length, ci = WE.cols.indexOf(c);
  const x = range(0, nh - 1, 1).map(k => addMin(WE.t0, 60 * k));
  const nm = c.split(' (')[0];
  plot('we-a', [{ x, y: w.S.raw_h.map(symlog), customdata: w.S.raw_h, hovertemplate: '%{customdata}<extra></extra>', mode: 'lines', name: `${nm} as published (codes kept)`, line: { color: K.red, width: 0.7 } },
    { x, y: w.S.clean_h.map(symlog), customdata: w.S.clean_h, hovertemplate: '%{customdata}<extra></extra>', mode: 'lines', name: `${nm}, codes interpolated`, line: { color: K.blue, width: 0.7 } }],
  lay({ title: sub(`${nm} at the Jena roof station, 2020`), xaxis: AX('', { tickformat: '%b %Y', nticks: 5 }),
    yaxis: AX(c.slice(nm.length).replace(/[()]/g, '').trim() + ' (symmetric log scale)', { tickvals: SYMT.map(symlog), ticktext: SYMT.map(v => v.toLocaleString('en')) }) }));
  const M = WE.mse, ln = (k, v, sym, dash, lab) => ({ x: HS, y: HS.map(h => M[h][k][v]), mode: 'lines+markers', name: lab,
    line: { color: k === 'dlinear_all' ? COL.dlinear : COL.ols, width: k === 'dlinear_all' ? 1.6 : 1.4, dash }, marker: { symbol: sym, size: 7, color: k === 'dlinear_all' ? COL.dlinear : COL.ols } });
  plot('we-b', [ln('dlinear_all', 0, 'circle', 'solid', 'DLinear, codes kept'), ln('ols_all', 0, 'diamond', 'solid', 'Least squares, codes kept'),
    ln('dlinear_all', 1, 'circle', 'dash', 'DLinear, codes interpolated'), ln('ols_all', 1, 'diamond', 'dash', 'Least squares, codes interpolated'),
    { x: HS, y: HS.map(h => WE.pub[h]), mode: 'lines+markers', name: 'DLinear, Table 2', line: { color: COL.dlinear, width: 1, dash: 'dot' }, marker: { symbol: 'square', size: 7, color: 'rgba(0,0,0,0)', line: { color: COL.dlinear, width: 1.2 } } }],
  lay({ title: sub('Test MSE on Weather'), xaxis: XH('ETTh1', { title: { text: 'Horizon H (10-minute steps)', font: { size: 12, color: K.navy } } }), yaxis: AX('Test MSE (standardised)') }));
  out('we-out', T.weather(nm, { codes: w.S.codes, ct: w.S.codes_train, sdR: nf(w.sdRaw, 1), sdC: nf(w.sdCl, 1), ratio: nf(w.sdRaw / w.sdCl, 1),
    oR: nf(M[96].ols[0][ci], 4), oC: nf(M[96].ols[1][ci], 4), dR: nf(M[96].dlinear_all[0], 3), dC: nf(M[96].dlinear_all[1], 3), pub: nf(WE.pub[96], 3),
    olR: nf(M[96].ols_all[0], 3), olC: nf(M[96].ols_all[1], 3) }));
}

// ================================================================ SEEDS AGAINST THE GAPS BETWEEN MODELS
function seedRuns(m, d, h) { if (m === 'tsmixer') { const r = TS && TS[`${d}_${h}`]; return r ? r.mse : []; } const r = LIN[`${m}_${d}_${h}`]; return r ? r.mse : []; }
function drawSeeds() {
  const k = +$('sd-k').value, o = {};
  $('sd-k-v').textContent = k;
  SETS.forEach((d, di) => {
    const tr = ['nlinear', 'dlinear', 'tsmixer'].map((m, j) => { const xs = [], ys = [];
      HS.forEach((h, i) => seedRuns(m, d, h).slice(0, k).forEach(v => { xs.push(i + 0.22 * (j - 1)); ys.push(v); }));
      return { x: xs, y: ys, mode: 'markers', name: `${NAMES[m]} (one dot per seed)`, marker: { color: COL[m], size: 7 } }; }).filter(t => t.x.length);
    plot(di ? 'sd-b' : 'sd-a', tr, lay({ title: sub(d), xaxis: AX(`Horizon H (${STEP[d]})`, { tickvals: [0, 1, 2, 3], ticktext: HS.map(String), range: [-0.5, 3.5] }), yaxis: AX('Test MSE (standardised)') }));
    o[d] = HS.map(h => { const a = seedRuns('dlinear', d, h).slice(0, k), b = seedRuns('nlinear', d, h).slice(0, k), n = Math.min(a.length, b.length);
      return { h, dr: nf(Math.max(...a) - Math.min(...a), 3), nr: nf(Math.max(...b) - Math.min(...b), 3), w: range(0, n - 1, 1).filter(i => a[i] < b[i]).length, n }; });
  });
  out('sd-out', T.seeds(k, o));
}

// ================================================================ ALL MODELS ON THE ETT BENCHMARK
const AL = D.all;
const ALSE = {};
const alSe = (m, d, h) => { const k = `${m}_${d}_${h}`; if (!(k in ALSE)) ALSE[k] = AL.se[k] ? f32(AL.se[k]) : null; return ALSE[k]; };
const CH9 = ['olsn', 'nlinear', 'dlinear', 'tsmixer', 'timesnet'];
function dmAll(d, h) {
  const base = alSe('olsn', d, h); if (!base) return [];
  return ['dlinear', 'nlinear', 'tsmixer', 'timesnet', 'patchtst', 'itrans', 'autoformer'].filter(m => alSe(m, d, h)).map(m => {
    const se = alSe(m, d, h), dd = new Float64Array(se.length); for (let i = 0; i < se.length; i++) dd[i] = se[i] - base[i];
    return Object.assign({ m }, dmTest(dd, h)); });
}
function drawAll() {
  const mi = +$('ea-m').value, h = +$('ea-h').value, hi = HS.indexOf(h), mt = mi ? 'MAE' : 'MSE', src = mi ? AL.mae : AL.mse, o = {};
  SETS.forEach((d, di) => {
    const tr = AL.models.filter(m => m !== 'repeat' && src[`${m}_${d}`]).map(m => { const c9 = CH9.includes(m);
      return { x: HS, y: src[`${m}_${d}`], mode: 'lines+markers', name: NAMES[m], line: { color: COL[m], width: c9 ? 2 : 1.1, dash: c9 ? 'solid' : 'dash' },
        marker: { symbol: c9 ? 'circle' : 'square', size: 6, color: c9 ? COL[m] : 'rgba(0,0,0,0)', line: { color: COL[m], width: 1.2 } } }; });
    plot(di ? 'ea-b' : 'ea-a', tr, lay({ title: sub(d), xaxis: XH(d), yaxis: AX(`Test ${mt} (standardised)`), shapes: [dline(h, K.navy)], legend: Object.assign({}, LEG, { y: -0.32 }) }));
    const cell = AL.models.filter(m => src[`${m}_${d}`]).map(m => [m, src[`${m}_${d}`][hi]]).sort((a, b) => a[1] - b[1]);
    o[d] = { list: cell.map(([m, v]) => `${SHORT[m]} ${nf(v, 3)}`).join(', '), best: SHORT[cell[0][0]],
      dm: dmAll(d, h).map(r => `${SHORT[r.m]} t = ${nf(r.hln, 2)}, ${p3(r.p)}`).join('; ') };
  });
  out('ea-out', T.all(mt, h, o));
}

// ================================================================ FOUR FORECASTS OF THE OIL TEMPERATURE
const EX = D.ex;
function example(ci) {
  const y = EX.obs[ci], f = {};
  Object.entries(EX.f).forEach(([m, F]) => { const v = F[ci]; f[m] = { v, mae: mean(v.map((x, i) => Math.abs(x - y[192 + i]))) }; });
  return { y, f };
}
function drawExample() {
  const ci = +$('ex-c').value, c = EX.cols[ci], r = example(ci), xo = range(0, r.y.length - 1, 1).map(k => addMin(EX.start, 15 * k));
  const tr = [{ x: xo, y: r.y, mode: 'lines', name: `Observed ${c}`, line: { color: K.blue, width: 1 } }];
  Object.entries(r.f).forEach(([m, q]) => tr.push({ x: xo.slice(192), y: q.v, mode: 'lines', name: NAMES[m], line: { color: COL[m], width: 1.5 } }));
  plot('ex-p', tr, lay({ xaxis: AX('', { tickformat: '%d %b %Y', nticks: 6 }), yaxis: AX(c === 'OT' ? 'Degrees Celsius' : c), shapes: [dline(EX.origin, K.navy)] }));
  out('ex-out', T.example(c, CHN[c], tfmt(EX.origin), Object.entries(r.f).map(([m, q]) => `${SHORT[m]} ${nf(q.mae, 2)}`).join(', ')));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const first = [];
  if (has('ett_data')) { on(['ed-c'], drawEttData); P('ed-play', 'ed-c', range(0, 6, 1), 1500); first.push(drawEttData); }
  if (D.debate && has('debate')) { on(['db-m', 'db-s'], drawDebate); P('db-play', 'db-s', SEED_OPTS, 1300); first.push(drawDebate); }
  if (has('lin_scores')) { on(['ls-m', 'ls-k'], drawLin); P('ls-play', 'ls-k', range(1, 5, 1), 1300); first.push(drawLin); }
  if (DC && has('decomp')) { const s = $('dc-s'); s.min = DC.b; s.max = DC.c - DC.H; s.value = DC.s0;
    on(['dc-s'], drawDecomp); P('dc-play', 'dc-s', range(DC.s0, DC.s0 + 24 * 30, 24), 600); first.push(drawDecomp); }
  if (DC && has('weights')) { on(['wt-h'], drawWeights); P('wt-play', 'wt-h', range(1, 96, 1), 250); first.push(drawWeights); }
  if (has('ols')) { on(['ol-m', 'ol-s'], drawOls); P('ol-play', 'ol-s', SEED_OPTS, 1300); first.push(drawOls); }
  if (has('revin')) { on(['rv-s'], drawRevin); P('rv-play', 'rv-s', SEED_OPTS, 1300); first.push(drawRevin); }
  if (TS && has('tsm_scores')) { on(['ts-s', 'ts-r'], drawTsm); P('ts-play', 'ts-s', ['mean', '0', '1', '2'], 1300); first.push(drawTsm); }
  if (FF && has('fft')) { const s = $('ff-s'); s.min = FF.b; s.max = FF.c; s.value = FF.s0;
    on(['ff-s'], drawFft); P('ff-play', 'ff-s', range(FF.s0, FF.s0 + 24 * 20, 24), 700); first.push(drawFft); }
  if (TN && has('tnet_scores')) { on(['tn-b'], drawTnet); P('tn-play', 'tn-b', ['256', '32', '1'], 1500); first.push(drawTnet); }
  if (LK && has('lookback')) { on(['lb-l'], drawLook); P('lb-play', 'lb-l', range(0, LK.L.length - 1, 1), 1100); first.push(drawLook); }
  if (DR && has('droplast')) { on(['dl-h', 'dl-b'], drawDrop); P('dl-play', 'dl-b', [1, 8, 16, 24, 32, 48, 64, 96, 128, 160, 192, 256, 320, 384, 448, 512], 600); first.push(drawDrop); }
  if (WE && has('weather')) { $('we-v').innerHTML = WE.vars.map((v, i) => `<option value="${i}">${v}</option>`).join(''); $('we-v').value = String(WE.vars.findIndex(v => v.startsWith('CO2')));
    on(['we-v'], drawWeather); P('we-play', 'we-v', range(0, WE.vars.length - 1, 1), 1600); first.push(drawWeather); }
  if (has('seeds')) { on(['sd-k'], drawSeeds); P('sd-play', 'sd-k', range(1, 5, 1), 1200); first.push(drawSeeds); }
  if (AL && has('ett_all')) { on(['ea-m', 'ea-h'], drawAll); P('ea-play', 'ea-h', HS, 1600); first.push(drawAll); }
  if (EX && has('example')) { on(['ex-c'], drawExample); P('ex-play', 'ex-c', range(0, 6, 1), 1300); first.push(drawExample); }
  first.forEach(f => f());
}
window.CH9 = { dmTest, dropLast, linStat, linScores, debate, decomp, weightStats, olsRows, spectrum, dropScores, weatherVar, dmAll, example, movingAverage, f32 };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('ett_data')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
