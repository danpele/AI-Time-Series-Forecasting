// Chapter 8 interactive page (attention and Transformers for forecasting): one block per data chart of the lecture.
// The forecasts, attention maps and selection weights of the networks come from interactive/ch8_data.js
// (Quantlets/Ch_08/export_interactive.py); the decomposition and auto-correlation, the attention costs, the lag profiles,
// the scores, the coverage, the q-Risk and the Diebold–Mariano tests are computed in the browser.
// A block is drawn only when its data and its block exist.
(function () {
'use strict';
const { mean, nf, $, AX: AX0, layout, plot, out, Player, range, vline, hline } = window.AITSI;
const D = window.CH8_DATA, T = window.CH8_TEXT;
const AX = (t, e) => AX0(t, Object.assign({ zeroline: false }, e));      // no zero lines (as no gridlines)

// ---------------------------------------------------------------- colours of generate_all_charts.py / aits_style.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44', light: '#7EA6E0' };
const COL = { patchtst: K.red, itrans: K.blue, autoformer: K.green, informer: K.amber, nhits: K.purple,
  nbeats: K.orange, tft: K.red, lear: K.blue, snaive: K.amber, deepar: K.green, lgb: K.purple };
const NAMES = { patchtst: 'PatchTST', itrans: 'iTransformer', autoformer: 'Autoformer', informer: 'Informer',
  nhits: 'N-HiTS (Chapter 7)', nbeats: 'N-BEATS (Chapter 7)' };
const BLUES = [[0, '#F7FBFF'], [0.125, '#DEEBF7'], [0.25, '#C6DBEF'], [0.375, '#9ECAE1'], [0.5, '#6BAED6'],
  [0.625, '#4292C6'], [0.75, '#2171B5'], [0.875, '#08519C'], [1, '#08306B']];             // matplotlib 'Blues'
const LEG = { orientation: 'h', x: 0, xanchor: 'left', y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } };
const lay = extra => layout(Object.assign({ legend: LEG, margin: { l: 60, r: 14, t: 26, b: 44 } }, extra));
const sub = t => ({ text: t, font: { size: 12, color: K.navy } });
const dline = (x, c, dash, w) => Object.assign(vline(x, c, dash), { line: { color: c, width: w || 1.2, dash: dash || 'dash' } });
const sum = a => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i]; return s; };
const ptp = a => Math.max(...a) - Math.min(...a);
const argmax = a => a.reduce((b, v, i) => v > a[b] ? i : b, 0);
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const WD = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const dfmt = s => { const [y, m, d] = s.slice(0, 10).split('-'); return `${+d} ${MON[+m - 1]} ${y}`; };
const tfmt = s => dfmt(s) + (s.length > 10 ? ', ' + s.slice(11, 16) : '');
const big = v => Math.round(v).toLocaleString('en');
const pc = (v, d = 1) => nf(100 * v, d) + '%';
const has = id => typeof document !== 'undefined' && document.getElementById && !!document.getElementById(id);
const addDays = (s, k) => new Date(Date.parse(s.slice(0, 10) + 'T00:00:00Z') + k * 864e5).toISOString().slice(0, 10);
const addHours = (s, k) => new Date(Date.parse(s.replace(' ', 'T').slice(0, 19) + 'Z') + k * 36e5).toISOString().slice(0, 19).replace('T', ' ');
function f32(s) {
  const b = atob(s), u = new Uint8Array(b.length);
  for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  return new Float32Array(u.buffer);
}

// ---------------------------------------------------------------- Student t and the Diebold–Mariano test
function betacf(a, b, x) {                         // continued fraction of the incomplete beta function (Numerical Recipes)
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
function lgamma(z) {                               // Lanczos approximation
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
const tsf = (t, df) => 0.5 * betai(df / 2, 0.5, df / (df + t * t));            // P(T > t), t >= 0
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

// ================================================================ THE ETT DATA AND THE SPLITS
const ETT = D.ett;
const CHN = { HUFL: 'high useful load', HULL: 'high useless load', MUFL: 'middle useful load', MULL: 'middle useless load',
  LUFL: 'low useful load', LULL: 'low useless load', OT: 'oil temperature' };
function ettData(name, c) { const E = ETT[name], S = E.stats[c]; return { E, S, y: E.daily[c] }; }
function drawEttData() {
  const c = ETT.ETTh1.cols[+$('ed-c').value], o = {};
  [['ed-a', 'ETTh1', 'hourly'], ['ed-b', 'ETTm2', '15 minutes']].forEach(([id, name, fr]) => {
    const r = ettData(name, c), x = r.y.map((_, i) => addDays(r.E.first, i));
    plot(id, [{ x, y: r.y, mode: 'lines', name: c === 'OT' ? 'Oil temperature (OT), daily mean' : `${c} (${CHN[c]}), daily mean`, line: { color: K.blue, width: 1 } },
      { x: [null], y: [null], mode: 'lines', name: 'End of training (12 months)', line: { color: K.red, width: 1.2, dash: 'dash' } },
      { x: [null], y: [null], mode: 'lines', name: 'End of validation (16 months)', line: { color: K.green, width: 1.2, dash: 'dash' } }],
    lay({ title: sub(`${name} (${fr})`), shapes: [dline(r.E.x_train, K.red), dline(r.E.x_val, K.green)],
      xaxis: AX('', { tickformat: '%b %Y', nticks: 5 }), yaxis: AX(c === 'OT' ? 'Degrees Celsius' : c) }));
    o[name] = { min: nf(r.S.min, 1), max: nf(r.S.max, 1), tr: nf(r.S.mean[0], 1), va: nf(r.S.mean[1], 1), te: nf(r.S.mean[2], 1),
      n: big(r.E.n), ntr: big(r.E.n_tr), nva: big(r.E.n_va), nte: big(r.E.n_te), et: dfmt(r.E.end_train), ev: dfmt(r.E.end_val),
      first: dfmt(r.E.first), last: dfmt(r.E.last) };
  });
  out('ed-out', T.ettData(c, CHN[c], o));
}

// ================================================================ ATTENTION BETWEEN THE PATCHES OF PatchTST
const AT = D.attn;
const MAPS = AT ? [['mean', 'Mean over 512 test windows'], ['win', 'This window, heads averaged']].concat(AT.heads.map((_, i) => [i, `This window, head ${i + 1}`])) : [];
const amap = k => k === 'mean' ? AT.mean : k === 'win' ? AT.win : AT.heads[k];
function attnStats(A, q) {                         // q: query patch, 1-based
  const n = A.length, row = A[q - 1], col = range(0, n - 1, 1).map(j => mean(A.map(rw => rw[j])));
  const prof = range(0, n - 1, 1).map(k => mean(range(k, n - 1, 1).map(i => A[i][i - k])));      // mean of diag(A, -k)
  const top = col.map((v, j) => [v, j + 1]).sort((a, b) => b[0] - a[0]).slice(0, 5).map(v => v[1]);
  const rtop = row.map((v, j) => [v, j + 1]).sort((a, b) => b[0] - a[0]).slice(0, 3);
  return { n, row, col, prof, top, rtop, self: row[q - 1], prev: q > 1 ? row[q - 2] : null, back3: q > 3 ? row[q - 4] : null };
}
function drawAttn() {
  const q = +$('am-q').value, mk = MAPS[+$('am-m').value][0], A = amap(mk), s = attnStats(A, q), L = AT.L;
  $('am-q-v').textContent = q;
  const t = range(-L, AT.H - 1, 1).map(v => v / 24), f = range(0, AT.H - 1, 1).map(v => v / 24);
  const a0 = (q - 1) * AT.S - L, a1 = Math.min((q - 1) * AT.S + AT.P, L) - L;
  const shapes = range(0, L, 48).map(j => Object.assign(vline((j - L) / 24, 'rgba(26,58,110,0.25)'), { line: { color: 'rgba(26,58,110,0.25)', width: 0.6 } }));
  shapes.push(dline(0, K.blue));
  shapes.push({ type: 'rect', xref: 'x', yref: 'paper', x0: a0 / 24, x1: a1 / 24, y0: 0, y1: 1, fillcolor: 'rgba(205,0,0,0.3)', line: { width: 0 } });
  plot('am-a', [{ x: t, y: AT.obs, mode: 'lines', name: 'Observed OT', line: { color: K.navy, width: 0.9 } },
    { x: f, y: AT.ex, mode: 'lines', name: 'PatchTST, H = 96', line: { color: COL.patchtst, width: 1.6 } },
    { x: [null], y: [null], mode: 'markers', marker: { symbol: 'square', size: 10, color: 'rgba(205,0,0,0.3)' }, name: `Query patch ${q}` }],
  lay({ title: sub('Input of 336 hours: 42 patches of 16 hours'), shapes, xaxis: AX('Days from the forecast origin'), yaxis: AX('Degrees Celsius') }));
  const idx = range(1, s.n, 1);
  plot('am-b', [{ type: 'heatmap', z: A, x: idx, y: idx, colorscale: BLUES, colorbar: { thickness: 10, tickfont: { size: 10, color: K.navy }, outlinewidth: 0 },
    hovertemplate: 'query %{y}, key %{x}: %{z:.4f}<extra></extra>' }],
  lay({ title: sub(mk === 'mean' ? 'Mean attention, last layer' : MAPS[+$('am-m').value][1]), margin: { l: 50, r: 10, t: 26, b: 44 },
    shapes: [{ type: 'rect', xref: 'paper', yref: 'y', x0: 0, x1: 1, y0: q - 0.5, y1: q + 0.5, line: { color: K.red, width: 1.6 } }],
    xaxis: AX('Key patch', { constrain: 'domain' }), yaxis: AX('Query patch', { autorange: 'reversed' }) }));
  const st0 = (q - 1) * AT.S, span = st0 + AT.P > L ? `the last ${L - st0} hours of the input and ${st0 + AT.P - L} padded steps` : `input hours ${L - st0} to ${L - st0 - AT.P + 1} before the origin`;
  out('am-out', T.attn(q, MAPS[+$('am-m').value][1], { span, self: pc(s.self), prev: s.prev === null ? null : pc(s.prev),
    back3: s.back3 === null ? null : pc(s.back3), uni: pc(1 / s.n), rtop: s.rtop.map(([v, j]) => `${j} (${pc(v)})`).join(', '),
    top: s.top.join(', '), last: pc(s.col[s.n - 1]), p0: pc(mean(range(0, s.n - 1, 1).map(i => A[i][i]))), p1: pc(s.prof[1]), p3: pc(s.prof[3]),
    start: tfmt(AT.start) }));
}

// ================================================================ COST OF ATTENTION
const CO = D.cost;
function cost(L, P, S) {
  const n = Math.floor((L - P) / S) + 2;
  return { point: L * L, n, patch: n * n, prob: CO.c * Math.ceil(Math.log(L)) * L, vari: CO.tokens ** 2 };
}
function drawCost() {
  const L = +$('co-l').value, P = +$('co-p').value, S = +$('co-s').value;
  $('co-l-v').textContent = L;
  const Ls = CO.L, C = Ls.map(l => cost(l, P, S)), r = cost(L, P, S);
  const ser = [['point', K.amber, 'Time-step tokens (L²)'], ['prob', K.green, 'ProbSparse, Informer (5 ⌈ln L⌉ L)'],
    ['patch', K.red, `Patches, PatchTST (N², P = ${P}, S = ${S})`], ['vari', K.blue, `Variate tokens, iTransformer (${CO.tokens}² on ETTh1)`]];
  const tr = ser.map(([k, c, nm]) => ({ x: Ls, y: C.map(v => v[k]), mode: 'lines+markers', name: nm, marker: { size: 6 }, line: { color: c, width: 1.7 } }));
  tr.push({ x: ser.map(() => L), y: ser.map(([k]) => r[k]), mode: 'markers', marker: { size: 11, symbol: 'circle-open', color: ser.map(v => v[1]), line: { width: 2 } }, showlegend: false, hovertemplate: '%{y:,.0f}<extra></extra>' });
  plot('co-c', tr, lay({ shapes: [dline(L, K.navy, 'dot', 1)], xaxis: AX('Look-back window L (time steps)', { type: 'log', tickvals: Ls, ticktext: Ls.map(String) }),
    yaxis: AX('Scores per layer and head', { type: 'log', exponentformat: 'power' }) }));
  out('co-out', T.cost(L, P, S, { point: big(r.point), n: r.n, patch: big(r.patch), ratio: nf(r.point / r.patch, r.point % r.patch ? 1 : 0),
    prob: big(r.prob), lnL: Math.ceil(Math.log(L)), tok: CO.tokens, vari: big(r.vari), u: CO.c * Math.ceil(Math.log(L)) }));
}

// ================================================================ DECOMPOSITION AND AUTO-CORRELATION (AUTOFORMER)
const AC = D.acorr;
function acorr(s0) {
  const n = AC.L, p = (AC.ma - 1) / 2, i0 = s0 - AC.row0, x = AC.z.slice(i0 - n, i0);
  const xp = Array(p).fill(x[0]).concat(x, Array(p).fill(x[n - 1]));
  const trend = range(0, n - 1, 1).map(i => { let s = 0; for (let j = 0; j < AC.ma; j++) s += xp[i + j]; return s / AC.ma; });
  const seas = x.map((v, i) => v - trend[i]);
  // circular auto-correlation R(tau) = sum_t s_t s_{t+tau mod n} / R(0) (the FFT formula of the chapter, computed directly);
  // R(tau) = R(n - tau): ties are broken towards the shorter lag
  const R0 = range(0, n - 1, 1).map(tau => { let s = 0; for (let t = 0; t < n; t++) s += seas[t] * seas[(t + tau) % n]; return s; });
  const R = R0.map((v, tau) => (v + R0[(n - tau) % n]) / 2 / R0[0]);
  const top = R.map((v, i) => [v, i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]).slice(0, AC.k).map(v => v[1]);
  const w = top.map(i => Math.exp(R[i] - R[top[0]])), ws = sum(w);
  return { x, trend, seas, R, top, w: w.map(v => v / ws) };
}
const rowTime = i => addHours(AC.first, i - AC.row0);
function drawAcorr() {
  const s0 = +$('ac-s').value, r = acorr(s0), t = range(-AC.L, -1, 1);
  $('ac-s-v').textContent = tfmt(rowTime(s0 - 1));
  plot('ac-a', [{ x: t, y: r.x, mode: 'lines', name: 'Input window', line: { color: K.navy, width: 1 } },
    { x: t, y: r.trend, mode: 'lines', name: `Trend (moving average, ${AC.ma} steps)`, line: { color: K.red, width: 1.6 } },
    { x: t, y: r.seas, mode: 'lines', name: 'Seasonal part', line: { color: K.teal, width: 1.2 } }],
  lay({ title: sub('Series decomposition'), xaxis: AX('Hours before the forecast origin'), yaxis: AX('OT, standardised') }));
  const lags = range(0, AC.L - 1, 1), inTop = new Set(r.top);
  plot('ac-b', [{ type: 'bar', x: lags, y: r.R, marker: { color: lags.map(i => inTop.has(i) ? K.red : K.blue) }, showlegend: false, hovertemplate: 'lag %{x}: %{y:.3f}<extra></extra>' },
    { x: [null], y: [null], type: 'bar', marker: { color: K.blue }, name: 'R(τ) of the seasonal part' },
    { x: [null], y: [null], type: 'bar', marker: { color: K.red }, name: `Top k = ${AC.k} lags` }],
  lay({ title: sub('Auto-correlation by FFT'), bargap: 0.2, xaxis: AX('Lag τ (hours)'), yaxis: AX('Auto-correlation') }));
  const st = r.top.map((v, i) => [v, i]).sort((a, b) => a[0] - b[0]);
  out('ac-out', T.acorr(tfmt(rowTime(s0 - AC.L)), tfmt(rowTime(s0 - 1)), { k: AC.k, r24: nf(r.R[24], 2), r12: nf(r.R[12], 2),
    top: st.map(v => v[0]).join(', '), rtop: st.map(v => nf(r.R[v[0]], 3)).join(', '), w: st.map(v => nf(r.w[v[1]], 3)).join(', '),
    tr: nf(ptp(r.trend), 2), se: nf(ptp(r.seas), 2), daily: r.top.includes(24) || r.top.includes(72) }));
}

// ================================================================ SCORES OF PatchTST, iTransformer, Autoformer
const MD = D.models;
const run = (d, m, h) => MD && MD.m[`${d}_${m}_${h}`];
const pub = (k, h, j) => MD && MD.pub[k] && MD.pub[k][h] ? MD.pub[k][h][j] : null;
const hOf = (m, sets) => MD ? MD.h.filter(h => sets.some(d => run(d, m, h))) : [];
function fillH(id, hs, def) {
  const el = $(id), cur = el.value || String(def);
  el.innerHTML = hs.map(h => `<option value="${h}">H = ${h}</option>`).join('');
  el.value = hs.includes(+cur) ? cur : String(hs.includes(def) ? def : hs[hs.length - 1]);
}
function scoreRows(m, d, j) {                     // j = 0: MSE, 1: MAE
  return MD.h.map(h => { const R = run(d, m, h), p = pub(`${m}_${d}`, h, j);
    return { h, v: R ? (j ? R.mae : R.mse) : null, p, gap: R && p ? 100 * ((j ? R.mae : R.mse) / p - 1) : null }; });
}
function drawScoresOf(pfx, m, sets, extra) {
  const j = +$(pfx + '-m').value, H = +$(pfx + '-h').value, mt = j ? 'MAE' : 'MSE';
  const ids = sets.map((_, i) => `${pfx}-${'ab'[i]}`);
  sets.forEach((d, q) => {
    const S = scoreRows(m, d, j), tr = [{ x: MD.h, y: S.map(s => s.v), mode: 'lines+markers', name: `${NAMES[m]} (this chapter)`, marker: { size: 7 }, line: { color: COL[m], width: 1.8 } },
      { x: MD.h, y: S.map(s => s.p), mode: 'lines+markers', name: `${NAMES[m]}, reported`, marker: { size: 7, symbol: 'square-open' }, line: { color: COL[m], width: 1.2, dash: 'dash' } }];
    (extra || []).forEach(e => { if (MD.pub[`${e}_${d}`]) tr.push({ x: MD.h, y: MD.h.map(h => pub(`${e}_${d}`, h, j)), mode: 'lines+markers', name: `${NAMES[e]}, reported`, marker: { size: 7, symbol: 'diamond-open' }, line: { color: COL[e], width: 1.2, dash: 'dash' } }); });
    const R = run(d, m, H);
    if (R) tr.push({ x: [H], y: [j ? R.mae : R.mse], mode: 'markers', marker: { size: 14, symbol: 'circle-open', color: K.navy, line: { width: 2 } }, showlegend: false, hoverinfo: 'skip' });
    plot(ids[q], tr, lay({ title: sub(d), xaxis: AX('Horizon H', { type: 'log', tickvals: MD.h, ticktext: MD.h.map(String) }), yaxis: AX(`Test ${mt} (standardised)`) }));
  });
  const last = `${pfx}-${'abc'[sets.length]}`;
  plot(last, sets.filter(d => run(d, m, H)).map((d, q) => ({ x: range(1, H, 1), y: run(d, m, H).mse_h, mode: 'lines', name: `${d}, H = ${H}`, line: { color: q ? K.purple : COL[m], width: 1.4 } })),
    lay({ title: sub(`MSE by forecast step, ${NAMES[m]}`), xaxis: AX('Forecast step h'), yaxis: AX('Test MSE (standardised)') }));
  const o = { mt, H, sets: sets.map(d => { const S = scoreRows(m, d, j), R = run(d, m, H), g = S.filter(s => s.gap !== null);
    if (!R) return { d, list: S.filter(s => s.v !== null).map(s => `${s.h}: ${nf(s.v, 3)}`).join(', ') };
    const n10 = Math.max(1, Math.round(H / 10)), mh = R.mse_h;
    return { d, list: S.filter(s => s.v !== null).map(s => `${s.h}: ${nf(s.v, 3)}` + (s.p !== null ? ` (${nf(s.p, 3)})` : '')).join(', '),
      gap: g.length ? nf(mean(g.map(s => s.gap)), 1) : null, n: g.length, first: nf(mean(mh.slice(0, n10)), 3), lastv: nf(mean(mh.slice(-n10)), 3), n10,
      chan: MD.cols.map((c, i) => `${c} ${nf(R.mse_c[i], 3)}`).join(', '), npar: big(R.npar), mins: nf(R.secs / 60, 1), ep: R.epochs, best: R.best, L: R.L }; }) };
  return o;
}
function drawPatchScores() { out('ps-out', T.scores('PatchTST', 'Table 3 of Nie et al. (2023), PatchTST/42', drawScoresOf('ps', 'patchtst', ['ETTh1', 'ETTm2']))); }
function drawItransScores() { out('is-out', T.scores('iTransformer', 'Table 10 of Liu et al. (2024)', drawScoresOf('is', 'itrans', ['ETTh1', 'ETTm2']))); }
function drawAutoformer() {
  const o = drawScoresOf('af', 'autoformer', ['ETTm2'], ['informer']);
  const H = o.H, inf = pub('informer_ETTm2', H, 0), R = run('ETTm2', 'autoformer', H);
  out('af-out', T.scores('Autoformer', 'Table 1 of Wu et al. (2021)', o).concat(R && inf ? [T.informer(H, nf(R.mse, 3), nf(inf, 3))] : []));
}

// ---------------------------------------------------------------- one forecast of PatchTST and iTransformer on ETTm2
function example(H, c) {
  const E = MD.ex[`ETTm2_${H}`], res = { E, f: {} };
  ['patchtst', 'itrans'].forEach(m => { const F = MD.ex[`ETTm2_${m}_${H}`]; if (F && F.s0 === E.s0) res.f[m] = F.f[c]; });
  const y = E.obs[c].slice(E.back);
  res.mae = {}; Object.keys(res.f).forEach(m => { res.mae[m] = mean(y.map((v, i) => Math.abs(v - res.f[m][i]))); });
  res.y = y;
  return res;
}
function drawExample() {
  const H = +$('px-h').value, c = +$('px-c').value, r = example(H, c), E = r.E, cn = MD.cols[c];
  const t = range(-E.back, H - 1, 1).map(v => v / 96), f = range(0, H - 1, 1).map(v => v / 96);
  const tr = [{ x: t, y: E.obs[c], mode: 'lines', name: `Observed ${cn}`, line: { color: K.navy, width: 0.9 } }];
  Object.keys(r.f).forEach(m => tr.push({ x: f, y: r.f[m], mode: 'lines', name: NAMES[m], line: { color: COL[m], width: m === 'patchtst' ? 1.6 : 1.4 } }));
  plot('px-a', tr, lay({ title: sub(`ETTm2, 15-minute steps, H = ${H}`), shapes: [dline(0, K.blue)], xaxis: AX('Days from the forecast origin'), yaxis: AX(cn === 'OT' ? 'Degrees Celsius' : cn) }));
  const R = m => run('ETTm2', m, H);
  out('px-out', T.example(H, cn, CHN[cn], { start: tfmt(E.start), mae: Object.keys(r.mae).map(m => `${NAMES[m]} ${nf(r.mae[m], 2)}`).join(', '),
    unit: cn === 'OT' ? ' degrees' : '', test: ['patchtst', 'itrans'].filter(R).map(m => `${NAMES[m]} ${nf(R(m).mse_c[c], 3)}`).join(', '),
    steps: H, days: nf(H / 96, H % 96 ? 1 : 0) }));
}

// ---------------------------------------------------------------- longer look-back windows
const LK = D.look;
const lrun = (m, L) => LK && LK.m[`${m}_${L}`];
function drawLook() {
  const j = +$('lb-m').value, L = +$('lb-l').value, mt = j ? 'MAE' : 'MSE';
  const tr = ['patchtst', 'itrans'].map(m => ({ x: LK.L, y: LK.L.map(l => lrun(m, l) ? (j ? lrun(m, l).mae : lrun(m, l).mse) : null), mode: 'lines+markers', name: NAMES[m], marker: { size: 7 }, line: { color: COL[m], width: 1.8 } }));
  plot('lb-a', tr, lay({ title: sub(`Test ${mt} by look-back window`), shapes: [dline(L, K.navy, 'dot', 1)], xaxis: AX('Look-back window L (hours)', { type: 'log', tickvals: LK.L, ticktext: LK.L.map(String) }), yaxis: AX(`Test ${mt}, ETTh1, H = 96`) }));
  plot('lb-b', ['patchtst', 'itrans'].filter(m => lrun(m, L)).map(m => ({ x: range(1, 96, 1), y: lrun(m, L).mse_h, mode: 'lines', name: `${NAMES[m]}, L = ${L}`, line: { color: COL[m], width: 1.4 } })),
    lay({ title: sub(`MSE by forecast step, L = ${L}`), xaxis: AX('Forecast step h (hours)'), yaxis: AX('Test MSE (standardised)') }));
  const o = {}; ['patchtst', 'itrans'].forEach(m => { const v = LK.L.filter(l => lrun(m, l)).map(l => [l, j ? lrun(m, l).mae : lrun(m, l).mse]);
    const b = v.reduce((a, x) => x[1] < a[1] ? x : a, v[0] || [null, Infinity]);
    o[m] = { list: v.map(([l, x]) => `L = ${l}: ${nf(x, 3)}`).join(', '), best: b[0], here: lrun(m, L) ? nf(j ? lrun(m, L).mae : lrun(m, L).mse, 3) : null,
      secs: lrun(m, L) ? nf(lrun(m, L).secs / 60, 1) : null }; });
  const A = LK.abl, an = { pci: 'patches, channel-independent', nopatch: 'time steps, channel-independent', mix: 'patches, channels mixed', none: 'time steps, channels mixed' };
  const P = lrun('patchtst', L), I = lrun('itrans', L), dm = P && I ? dmSe(P.se_w, I.se_w, 96) : null;
  const ab = A.pci && A.nopatch ? dmSe(A.nopatch.se_w, A.pci.se_w, 96) : null;
  const pf = t => `t = ${nf(t.hln, 2)}, ` + (t.p < 0.001 ? 'p < 0.001' : 'p = ' + nf(t.p, 3));
  out('lb-out', T.look(L, mt, o, dm ? pf(dm) : null,
    Object.keys(A).length ? Object.keys(an).filter(k => A[k]).map(k => `${an[k]} ${nf(A[k].mse, 3)} (${nf(A[k].secs / 60, 0)} minutes)`).join(', ') : null,
    ab ? pf(ab) : null));
}

// ---------------------------------------------------------------- attention between the variates of iTransformer
function drawVar() {
  const d = $('ia-d').value, H = +$('ia-h').value, q = +$('ia-q').value, R = run(d, 'itrans', H);
  if (!R) return;
  const A = R.attn, lab = MD.tokens, n = lab.length, row = A[q];
  plot('ia-a', [{ type: 'heatmap', z: A, x: lab, y: lab, colorscale: BLUES, colorbar: { thickness: 10, tickfont: { size: 10, color: K.navy }, outlinewidth: 0 }, hovertemplate: 'query %{y}, key %{x}: %{z:.3f}<extra></extra>' }],
    lay({ title: sub(`${d}, H = ${H}, last layer, heads averaged`), margin: { l: 80, r: 10, t: 26, b: 80 },
      shapes: [{ type: 'rect', xref: 'paper', yref: 'y', x0: 0, x1: 1, y0: q - 0.5, y1: q + 0.5, line: { color: K.red, width: 1.6 } }],
      xaxis: AX('Key token', { tickangle: -60 }), yaxis: AX('Query token', { autorange: 'reversed' }) }));
  plot('ia-b', [{ type: 'bar', x: lab, y: row, marker: { color: lab.map((_, i) => i === q ? K.red : i < 7 ? K.blue : K.light) }, hovertemplate: '%{x}: %{y:.3f}<extra></extra>', showlegend: false },
    { x: [null], y: [null], mode: 'lines', name: `Uniform, 1/${n}`, line: { color: K.navy, width: 1, dash: 'dash' } }],
  lay({ title: sub(`Row of the query token ${lab[q]}`), margin: { l: 55, r: 10, t: 26, b: 80 }, shapes: [Object.assign(hline(1 / n, K.navy, 'dash'), { line: { color: K.navy, width: 1, dash: 'dash' } })],
    xaxis: AX('', { tickangle: -60 }), yaxis: AX('Attention weight') }));
  const ts = mean(range(0, 6, 1).map(i => sum(A[i].slice(7))));
  const ord = row.map((v, i) => [v, i]).filter(v => v[1] !== q).sort((a, b) => b[0] - a[0]);
  out('ia-out', T.variates(d, H, lab[q], { top: lab[argmax(row)], topv: pc(row[argmax(row)]), self: pc(row[q]), uni: pc(1 / n), n,
    loads: ['HUFL', 'MUFL', 'LUFL'].map(c => `${c} ${pc(row[lab.indexOf(c)])}`).join(', '), next: ord.slice(0, 3).map(([v, i]) => `${lab[i]} ${pc(v)}`).join(', '),
    time: pc(ts), start: tfmt(R.start) }));
}

// ---------------------------------------------------------------- all models on the ETT benchmark
const CH7 = D.ch7 || {};
const PAIRS = [['patchtst', 'itrans'], ['patchtst', 'autoformer'], ['itrans', 'autoformer']];
const _sw = {};
const sew = (d, m, h) => { const k = `${d}_${m}_${h}`; return _sw[k] || (_sw[k] = f32(run(d, m, h).se_w)); };
const _sd = new Map();
function dmSe(sa, sb, h) {                        // DM test on the window-level squared errors of two runs (base64 float32)
  const k = sa + '|' + sb; if (_sd.has(k)) return _sd.get(k);
  const x = f32(sa), y = f32(sb); if (x.length !== y.length) return null;
  const dd = new Float64Array(x.length); for (let i = 0; i < x.length; i++) dd[i] = Math.fround(x[i] - y[i]);
  const t = dmTest(dd, h); _sd.set(k, t); return t;
}
function dmPair(d, a, b, h) {
  if (!run(d, a, h) || !run(d, b, h)) return null;
  const x = sew(d, a, h), y = sew(d, b, h);
  if (x.length !== y.length) return null;
  const dd = new Float64Array(x.length); for (let i = 0; i < x.length; i++) dd[i] = Math.fround(x[i] - y[i]);
  return dmTest(dd, h);
}
function drawAll() {
  const j = +$('ea-m').value, H = +$('ea-h').value, pr = PAIRS[+$('ea-p').value], mt = j ? 'MAE' : 'MSE', o = { H, mt, sets: [] };
  ['ETTh1', 'ETTm2'].forEach((d, q) => {
    const tr = [], vals = [];
    ['patchtst', 'itrans', 'autoformer'].forEach(m => { const y = MD.h.map(h => run(d, m, h) ? (j ? run(d, m, h).mae : run(d, m, h).mse) : null);
      if (y.some(v => v !== null)) { tr.push({ x: MD.h, y, mode: 'lines+markers', name: NAMES[m], marker: { size: 7 }, line: { color: COL[m], width: 1.8 } });
        if (y[MD.h.indexOf(H)] !== null) vals.push([NAMES[m], y[MD.h.indexOf(H)]]); } });
    ['nbeats', 'nhits'].forEach(m => { const c = CH7[`${m}_${d}`]; if (!c) return; const y = j ? c.mae : c.mse;
      tr.push({ x: MD.h, y, mode: 'lines+markers', name: NAMES[m], marker: { size: 7, symbol: 'square-open' }, line: { color: COL[m], width: 1.3, dash: 'dash' } });
      vals.push([NAMES[m], y[MD.h.indexOf(H)]]); });
    plot(`ea-${'ab'[q]}`, tr, lay({ title: sub(d), shapes: [dline(H, K.navy, 'dot', 1)], legend: Object.assign({}, LEG, { y: -0.25 }),
      xaxis: AX('Horizon H', { type: 'log', tickvals: MD.h, ticktext: MD.h.map(String) }), yaxis: AX(`Test ${mt} (standardised)`) }));
    const t = dmPair(d, pr[0], pr[1], H);
    const best = vals.reduce((a, v) => v[1] < a[1] ? v : a, vals[0] || ['', Infinity]);
    o.sets.push({ d, list: vals.map(([n, v]) => `${n} ${nf(v, 3)}`).join(', '), best: best[0], miss: pr.filter(m => !MD.h.some(h => run(d, m, h))).map(m => NAMES[m]).join(' and '), dm: t ? { t: nf(t.hln, 2), p: t.p < 0.001 ? 'p < 0.001' : 'p = ' + nf(t.p, 3), T: big(t.T) } : null });
  });
  out('ea-out', T.all(o, NAMES[pr[0]], NAMES[pr[1]]));
}

// ================================================================ TFT ON THE ELECTRICITY DATA
const TE = D.tfte;
function qriskE(days, hourly) {
  const S = TE.sums, acc = { p10: 0, p50: 0, p90: 0, absy: 0, inside: 0, n: 0 };
  for (let d = 0; d < days; d++) for (let h = 0; h < 24; h++) { if (!hourly && h) continue; Object.keys(acc).forEach(k => { acc[k] += S[k][d][h]; }); }
  return { p10: 2 * acc.p10 / acc.absy, p50: 2 * acc.p50 / acc.absy, p90: 2 * acc.p90 / acc.absy, cover: acc.inside / acc.n, nw: acc.n / 24 };
}
function dailyE(days) {
  const Dd = TE.daily, s = (k, a) => sum(Dd[k].slice(0, days)) * 2 / sum(Dd[a].slice(0, days)), r = {};
  r.TFT = { p50: s('TFT|p50', 'absy'), p90: s('TFT|p90', 'absy') };
  if (Dd['DeepAR|p50']) r['DeepAR (Chapter 6)'] = { p50: s('DeepAR|p50', 'absy6'), p90: s('DeepAR|p90', 'absy6') };
  if (Dd['LightGBM|p50']) r['LightGBM (Chapter 6)'] = { p50: s('LightGBM|p50', 'absy6'), p90: null };
  if (Dd['Seasonal naive|p50']) r['Seasonal naive (168)'] = { p50: s('Seasonal naive|p50', 'absy6'), p90: null };
  return r;
}
function drawTftElec() {
  const days = +$('te-d').value, hourly = $('te-o').value === 'h', r = qriskE(days, hourly), dl = dailyE(Math.min(days, TE.daily.absy.length));
  $('te-d-v').textContent = days;
  let rows;
  if (hourly) rows = [['TFT (this chapter)', r.p50, r.p90, K.red], ['TFT, reported', TE.pub.TFT[0], TE.pub.TFT[1], K.amber], ['DeepAR, reported', TE.pub.DeepAR[0], TE.pub.DeepAR[1], K.green]];
  else rows = [['TFT (this chapter)', dl.TFT.p50, dl.TFT.p90, K.red]].concat(Object.keys(dl).filter(k => k !== 'TFT').map(k => [k, dl[k].p50, dl[k].p90, k.startsWith('DeepAR') ? K.green : k.startsWith('Light') ? K.purple : K.amber]));
  [['te-a', 1, 'P50 q-Risk'], ['te-b', 2, 'P90 q-Risk']].forEach(([id, i, tt], q) => {
    const rr = rows.filter(v => v[i] !== null);
    plot(id, [{ type: 'bar', x: rr.map(v => v[0]), y: rr.map(v => v[i]), marker: { color: rr.map(v => v[3]) }, text: rr.map(v => nf(v[i], 3)), textposition: 'outside', cliponaxis: false, hovertemplate: '%{y:.4f}<extra></extra>' }],
      lay({ showlegend: false, title: sub(tt), margin: { l: 60, r: 10, t: 26, b: 70 }, xaxis: AX('', { tickangle: -12 }),
        yaxis: AX(q ? '' : `q-Risk, first ${days} test day${days > 1 ? 's' : ''}`, { range: [0, 1.2 * Math.max(...rr.map(v => v[i]))] }) }));
  });
  const last = addDays(TE.test_first, days - 1);
  out('te-out', T.tftElec(days, hourly, { from: dfmt(TE.test_first), to: dfmt(last), n: big(r.nw), ids: TE.n_ids,
    p10: nf(r.p10, 3), p50: nf(r.p50, 3), p90: nf(r.p90, 3), cover: pc(r.cover), pub: `TFT ${nf(TE.pub.TFT[0], 3)} and ${nf(TE.pub.TFT[1], 3)}, DeepAR ${nf(TE.pub.DeepAR[0], 3)} and ${nf(TE.pub.DeepAR[1], 3)}`,
    daily: Object.keys(dl).map(k => `${k} ${nf(dl[k].p50, 3)}` + (dl[k].p90 !== null ? ` and ${nf(dl[k].p90, 3)}` : '')).join('; ') }));
}

// ================================================================ TFT: SELECTION WEIGHTS AND ATTENTION BY LAG
const TP = D.tftp;
function lagProfile(att, Tenc = 168) {           // as generate_all_charts.lag_profile
  const nd = att.length, Tt = att[0].length, prof = new Array(Tt).fill(0), cnt = new Array(Tt).fill(0);
  for (let i = 0; i < nd; i++) { const q = Tenc + i; for (let k = 0; k <= q; k++) { prof[q - k] += att[i][k]; cnt[q - k] += 1; } }
  return prof.map((v, i) => v / Math.max(cnt[i], 1));
}
const avgArr = (a, b) => a.map((v, i) => Array.isArray(v) ? avgArr(v, b[i]) : (v + b[i]) / 2);
function tftWeights(fit) {
  const F = TP.fit, ys = Object.keys(F);
  const pick = k => fit === 'mean' ? avgArr(F[ys[0]][k], F[ys[1]][k]) : F[fit][k];
  return { wh: pick('w_h'), wf: pick('w_f'), att: pick('att') };
}
function drawInterp() {
  const fit = $('ti-f').value, mx = +$('ti-l').value, W = tftWeights(fit);
  $('ti-l-v').textContent = mx;
  const ks = TP.past, fy = ks.map(k => TP.future.indexOf(k));
  plot('ti-a', [{ type: 'bar', orientation: 'h', y: ks, x: W.wh, name: 'Past inputs', marker: { color: K.blue }, hovertemplate: '%{y}: %{x:.3f}<extra></extra>' },
    { type: 'bar', orientation: 'h', y: ks.filter((_, i) => fy[i] >= 0), x: fy.filter(i => i >= 0).map(i => W.wf[i]), name: 'Known future inputs', marker: { color: K.red }, hovertemplate: '%{y}: %{x:.3f}<extra></extra>' }],
  lay({ title: sub(`Variable selection, prices${fit === 'mean' ? '' : ', fit for ' + fit}`), barmode: 'group', margin: { l: 130, r: 10, t: 26, b: 44 },
    xaxis: AX('Mean selection weight'), yaxis: AX('', { autorange: 'reversed' }) }));
  const pp = lagProfile(W.att), lags = range(1, mx, 1), tr = [{ x: lags, y: lags.map(l => pp[l]), mode: 'lines', name: 'Prices (France and Belgium)', line: { color: K.red, width: 1.4 } }];
  let pe = null;
  if (TE) { pe = lagProfile(TE.att); tr.push({ x: lags, y: lags.map(l => pe[l]), mode: 'lines', name: 'Electricity customers', line: { color: K.blue, width: 1.4 } }); }
  plot('ti-b', tr, lay({ title: sub('Attention by lag'), shapes: range(24, mx, 24).map(k => Object.assign(vline(k, 'rgba(26,58,110,0.25)'), { line: { color: 'rgba(26,58,110,0.25)', width: 0.6 } })),
    xaxis: AX('Lag between query and key (hours)'), yaxis: AX('Mean attention weight') }));
  const top = p => lags.map(l => [p[l], l]).sort((a, b) => b[0] - a[0]).slice(0, 5).map(v => v[1]).join(', ');
  const st = p => ({ a24: pc(p[24], 2), a168: mx >= 168 ? pc(p[168], 2) : null, m: pc(mean(range(1, 168, 1).map(l => p[l])), 2), top: top(p) });
  out('ti-out', T.interp(fit, mx, { past: ks.map((k, i) => `${k} ${pc(W.wh[i])}`).join(', '), fut: TP.future.map((k, i) => `${k} ${pc(W.wf[i])}`).join(', '),
    p: st(pp), e: pe ? st(pe) : null, ep: TE ? { past: TE.past.map((k, i) => `${k} ${pc(TE.w_h[i])}`).join(', '), fut: TE.future.map((k, i) => `${k} ${pc(TE.w_f[i])}`).join(', ') } : null }));
}

// ================================================================ DAY-AHEAD PRICES
const EP = D.epf;
const STATS = [['mean', 'daily mean'], ['max', 'daily maximum'], ['min', 'daily minimum']];
function drawEpfData() {
  const st = STATS[+$('ep-s').value], yr = $('ep-y').value, x = EP.mean.FR.map((_, i) => addDays(EP.first, i));
  const tr = [{ x, y: EP[st[0]].FR, mode: 'lines', name: `France, ${st[1]}`, line: { color: K.blue, width: 0.8 } },
    { x, y: EP[st[0]].BE, mode: 'lines', name: `Belgium, ${st[1]}`, line: { color: K.red, width: 0.8 } },
    { x: [null], y: [null], type: 'bar', marker: { color: 'rgba(26,58,110,0.12)' }, name: 'Test years 2015 and 2016' }];
  plot('ep-c', tr, lay({ shapes: [{ type: 'rect', xref: 'x', yref: 'paper', x0: '2015-01-01', x1: '2016-12-31', y0: 0, y1: 1, fillcolor: 'rgba(26,58,110,0.12)', line: { width: 0 }, layer: 'below' }],
    xaxis: AX('', yr === 'all' ? { tickformat: '%Y' } : { range: [`${yr}-01-01`, `${yr}-12-31`], tickformat: '%b %Y' }), yaxis: AX('EUR/MWh') }));
  const S = EP.stats[yr];
  out('ep-out', T.epfData(yr === 'all' ? `${dfmt(EP.first)} to 31 December 2016` : yr, { n: big(S.n_hours), corr: nf(S.corr_FR_BE, 2),
    max: `France ${nf(S.max.FR, 1)} (${dfmt(S.max_day.FR)}), Belgium ${nf(S.max.BE, 1)} (${dfmt(S.max_day.BE)})`, min: `France ${nf(S.min.FR, 1)}, Belgium ${nf(S.min.BE, 1)}`,
    mean: `France ${nf(S.mean.FR, 1)}, Belgium ${nf(S.mean.BE, 1)}`, ce: nf(S.corr_e_FR, 2), cc: nf(S.corr_c_FR, 2) }));
}

// ---------------------------------------------------------------- TFT, LEAR and the naive forecast by year
const HB = [[0, 23, 'all 24 hours'], [0, 5, 'hours 0 to 5'], [6, 11, 'hours 6 to 11'], [12, 17, 'hours 12 to 17'], [18, 23, 'hours 18 to 23']];
const FC = [['naive', 'Naive', K.amber], ['lear', 'LEAR', K.blue], ['q50', 'TFT (median)', K.red]];
function epfScores(j, hb) {                       // j = 0: MAE, 1: RMSE; hb: block of hours
  const [h0, h1] = HB[hb], nd = TP.days.length, yrs = [...new Set(TP.days.map(d => d.slice(0, 4)))], R = {};
  TP.markets.forEach(m => { const Y = TP.Y[m];
    R[m] = { year: {}, all: {}, loss: {} };
    FC.forEach(([k]) => { const F = TP[k][m], L = new Float64Array(nd), byY = {}; yrs.forEach(y => { byY[y] = [0, 0]; });
      let tot = 0, n = 0;
      for (let d = 0; d < nd; d++) { let l = 0; for (let h = h0; h <= h1; h++) { const e = Y[d * 24 + h] - F[d * 24 + h], v = j ? e * e : Math.abs(e); tot += v; n++; l += Math.abs(e); byY[TP.days[d].slice(0, 4)][0] += v; byY[TP.days[d].slice(0, 4)][1]++; } L[d] = l; }
      const fin = v => j ? Math.sqrt(v) : v;
      R[m].all[k] = fin(tot / n); R[m].loss[k] = L; yrs.forEach(y => { R[m].year[`${k}|${y}`] = fin(byY[y][0] / byY[y][1]); }); });
    R[m].dm = { lear: dmTest(R[m].loss.q50.map((v, d) => v - R[m].loss.lear[d]), 1), naive: dmTest(R[m].loss.q50.map((v, d) => v - R[m].loss.naive[d]), 1) };
  });
  return { R, yrs, nh: h1 - h0 + 1 };
}
function drawEpfScores() {
  const j = +$('eps-m').value, hb = +$('eps-h').value, r = epfScores(j, hb), mt = j ? 'RMSE' : 'MAE';
  TP.markets.forEach((m, q) => {
    plot(`eps-${'ab'[q]}`, FC.map(([k, nm, c]) => ({ type: 'bar', x: r.yrs, y: r.yrs.map(y => r.R[m].year[`${k}|${y}`]), name: nm, marker: { color: c }, hovertemplate: '%{y:.2f}<extra>' + nm + '</extra>' })),
      lay({ title: sub({ FR: 'France', BE: 'Belgium' }[m]), barmode: 'group', xaxis: AX('', { type: 'category' }), yaxis: AX(`${mt} (EUR/MWh)`) }));
  });
  const p = v => v < 0.001 ? 'p < 0.001' : 'p = ' + nf(v, 3);
  out('eps-out', T.epfScores(mt, HB[hb][2], TP.days.length, TP.markets.map(m => ({ m: { FR: 'France', BE: 'Belgium' }[m],
    all: FC.map(([k, nm]) => `${nm} ${nf(r.R[m].all[k], 2)}`).join(', '),
    y: r.yrs.map(y => `${y}: ` + FC.map(([k, nm]) => `${nm} ${nf(r.R[m].year[`${k}|${y}`], 2)}`).join(', ')).join('; '),
    dl: `t = ${nf(r.R[m].dm.lear.hln, 2)}, ${p(r.R[m].dm.lear.p)}`, dn: `t = ${nf(r.R[m].dm.naive.hln, 2)}, ${p(r.R[m].dm.naive.p)}`,
    diff: nf(r.R[m].dm.lear.dbar / r.nh, 2) }))));
}

// ---------------------------------------------------------------- quantile forecasts for one week
function fan(m, d0) {
  const Y = TP.Y[m], sl = [d0 * 24, (d0 + 7) * 24], g = (A) => A.slice(sl[0], sl[1]);
  const y = g(Y), lo = g(TP.q10[m]), md = g(TP.q50[m]), hi = g(TP.q90[m]), le = g(TP.lear[m]);
  const ins = y.filter((v, i) => v >= lo[i] && v <= hi[i]).length / y.length;
  const all = { cover: 0, width: 0, below: [0, 0, 0] }, n = Y.length;
  for (let i = 0; i < n; i++) { const v = Y[i]; if (v >= TP.q10[m][i] && v <= TP.q90[m][i]) all.cover++; all.width += TP.q90[m][i] - TP.q10[m][i];
    ['q10', 'q50', 'q90'].forEach((k, j) => { if (v <= TP[k][m][i]) all.below[j]++; }); }
  return { y, lo, md, hi, le, ins, maeT: mean(y.map((v, i) => Math.abs(v - md[i]))), maeL: mean(y.map((v, i) => Math.abs(v - le[i]))),
    cover: all.cover / n, width: all.width / n, below: all.below.map(v => v / n) };
}
function drawFan() {
  const m = $('tf-m').value, d0 = +$('tf-w').value, r = fan(m, d0), first = TP.days[d0];
  $('tf-w-v').textContent = `${WD[new Date(first + 'T00:00:00Z').getUTCDay()]} ${dfmt(first)}`;
  const x = range(0, 167, 1).map(h => addHours(first + ' 00:00:00', h));
  plot('tf-c', [{ x, y: r.lo, mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' },
    { x, y: r.hi, mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: 'rgba(205,0,0,0.3)', name: 'TFT 0.1 to 0.9 quantiles', hoverinfo: 'skip' },
    { x, y: r.md, mode: 'lines', name: 'TFT median', line: { color: K.red, width: 1.4 } },
    { x, y: r.le, mode: 'lines', name: 'LEAR', line: { color: K.blue, width: 1.2, dash: 'dash' } },
    { x, y: r.y, mode: 'lines', name: 'Observed price', line: { color: K.navy, width: 1.1 } }],
  lay({ title: sub({ FR: 'France', BE: 'Belgium' }[m]), legend: Object.assign({}, LEG, { traceorder: 'normal' }), xaxis: AX('', { tickformat: '%a %d %b %Y', nticks: 5 }), yaxis: AX('EUR/MWh') }));
  out('tf-out', T.fan({ FR: 'France', BE: 'Belgium' }[m], dfmt(first), dfmt(TP.days[d0 + 6]), { ins: pc(r.ins, 1), maeT: nf(r.maeT, 2), maeL: nf(r.maeL, 2),
    cover: pc(r.cover, 1), width: nf(r.width, 2), below: r.below.map(v => pc(v, 1)).join(', '), nd: TP.days.length }));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const first = [];
  if (has('ett_data')) { on(['ed-c'], drawEttData); P('ed-play', 'ed-c', range(0, 6, 1), 1500); first.push(drawEttData); }
  if (AT && has('attn_map')) { $('am-m').innerHTML = MAPS.map((v, i) => `<option value="${i}">${v[1]}</option>`).join('');
    on(['am-q', 'am-m'], drawAttn); P('am-play', 'am-q', range(1, 42, 1), 500); first.push(drawAttn); }
  if (has('cost')) { on(['co-l', 'co-p', 'co-s'], drawCost); P('co-play', 'co-l', range(96, 1440, 48), 350); first.push(drawCost); }
  if (has('autocorr')) { const s = $('ac-s'); s.min = AC.b; s.max = AC.c; s.value = AC.s0;
    on(['ac-s'], drawAcorr); P('ac-play', 'ac-s', range(AC.s0 - 96, AC.s0 + 96, 3), 450); first.push(drawAcorr); }
  if (MD && has('autoformer')) { fillH('af-h', hOf('autoformer', ['ETTm2']), 96); on(['af-m', 'af-h'], drawAutoformer); P('af-play', 'af-h', hOf('autoformer', ['ETTm2']), 1500); first.push(drawAutoformer); }
  if (TE && has('tft_elec')) { const s = $('te-d'); s.max = TE.nd; s.value = TE.nd; on(['te-d', 'te-o'], drawTftElec); P('te-play', 'te-d', range(1, TE.nd, 1), 1000); first.push(drawTftElec); }
  if (TP && has('tft_interp')) { on(['ti-f', 'ti-l'], drawInterp); P('ti-play', 'ti-l', range(24, 168, 24), 1000); first.push(drawInterp); }
  if (has('epf_data')) { $('ep-y').innerHTML = '<option value="all">2011 to 2016</option>' + EP.years.map(y => `<option value="${y}">${y}</option>`).join('');
    on(['ep-s', 'ep-y'], drawEpfData); P('ep-play', 'ep-y', ['all'].concat(EP.years.map(String)), 1400); first.push(drawEpfData); }
  if (TP && has('tft_epf_scores')) { on(['eps-m', 'eps-h'], drawEpfScores); P('eps-play', 'eps-h', range(0, HB.length - 1, 1), 1400); first.push(drawEpfScores); }
  if (TP && has('tft_fan')) { const s = $('tf-w'), d0 = Math.max(TP.days.indexOf('2016-11-14'), 0); s.max = TP.days.length - 7; s.value = d0;
    on(['tf-m', 'tf-w'], drawFan); P('tf-play', 'tf-w', range(0, TP.days.length - 7, 7), 900); first.push(drawFan); }
  if (MD && has('patch_scores')) { fillH('ps-h', hOf('patchtst', ['ETTh1', 'ETTm2']), 96); on(['ps-m', 'ps-h'], drawPatchScores); P('ps-play', 'ps-h', hOf('patchtst', ['ETTh1', 'ETTm2']), 1500); first.push(drawPatchScores); }
  if (MD && has('patch_example')) { const hs = MD.h.filter(h => MD.ex[`ETTm2_${h}`] && MD.ex[`ETTm2_patchtst_${h}`]); fillH('px-h', hs, 336);
    on(['px-h', 'px-c'], drawExample); P('px-play', 'px-h', hs, 1500); first.push(drawExample); }
  if (LK && has('lookback')) { $('lb-l').innerHTML = LK.L.map(l => `<option value="${l}">L = ${l}</option>`).join(''); $('lb-l').value = '96';
    on(['lb-m', 'lb-l'], drawLook); P('lb-play', 'lb-l', LK.L, 1500); first.push(drawLook); }
  if (MD && has('itrans_scores')) { fillH('is-h', hOf('itrans', ['ETTh1', 'ETTm2']), 96); on(['is-m', 'is-h'], drawItransScores); P('is-play', 'is-h', hOf('itrans', ['ETTh1', 'ETTm2']), 1500); first.push(drawItransScores); }
  if (MD && has('itrans_attn')) { const fill = () => fillH('ia-h', hOf('itrans', [$('ia-d').value]), 96);
    $('ia-q').innerHTML = MD.tokens.map((t, i) => `<option value="${i}">${t}</option>`).join(''); $('ia-q').value = String(MD.tokens.indexOf('OT')); fill();
    $('ia-d').addEventListener('change', fill); on(['ia-d', 'ia-h', 'ia-q'], drawVar); P('ia-play', 'ia-q', range(0, MD.tokens.length - 1, 1), 1100); first.push(drawVar); }
  if (MD && has('ett_all')) { fillH('ea-h', MD.h.filter(h => ['patchtst', 'itrans'].some(m => run('ETTh1', m, h) || run('ETTm2', m, h))), 96);
    on(['ea-m', 'ea-h', 'ea-p'], drawAll); P('ea-play', 'ea-h', MD.h, 1600); first.push(drawAll); }
  first.forEach(f => f());
}
window.CH8 = { dmTest, tsf, attnStats, cost, acorr, scoreRows, example, qriskE, dailyE, lagProfile, tftWeights, epfScores, fan, dmPair, f32 };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('ett_data')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
