// Chapter 5 interactive page (conformal prediction for time series): one block per data chart of the lecture, computed in
// the browser from interactive/ch5_data.js (Quantlets/Ch_05/export_interactive.py). The conformal thresholds follow
// online_cp and aci_gc of Quantlets/Ch_05/generate_all_charts.py and conformal_quantile of Quantlets/common/fm_core.py.
(function () {
'use strict';
const D = window.CH5_DATA, T = window.CH5_TEXT;
const { nf, $, AX, layout, plot, out, Player, range, hline, quantile, median } = window.AITSI;

// ---------------------------------------------------------------- colours of generate_all_charts.py / aits_style.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44' };
const COL = { 'Split conformal': K.red, 'Rolling window': K.amber, 'Weighted': K.purple, 'ACI': K.blue, 'Quantile tracking': K.teal,
  'Conformal PID': K.green, 'EnbPI': K.orange };
const ENB_COL = { 'EnbPI, ridge': K.blue, 'EnbPI, random forest': K.green, 'Split conformal, ridge': K.red, 'Split conformal, random forest': K.amber };
const FM_COL = { 'Chronos-2': K.red, 'TimesFM 2.5': K.purple, 'TiRex': K.teal, 'Quantile LightGBM': K.amber, 'LightGBM + conformal': K.blue };
const lay = extra => { const t = extra && extra.xaxis && extra.xaxis.title && extra.xaxis.title.text;
  return layout(Object.assign({ legend: { orientation: 'h', x: 0, xanchor: 'left', y: t ? -0.3 : -0.14, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } },
    margin: { l: 60, r: 14, t: 14, b: 44 } }, extra)); };
const ttl = s => ({ text: s, font: { size: 11, color: K.navy } });
const yearAx = (step, extra) => AX('', Object.assign({ type: 'date', tickformat: '%Y', dtick: 'M' + 12 * (step || 1), hoverformat: '%d %b %Y' }, extra));
const HT = [0, 3, 6, 9, 12, 15, 18, 21, 23];
const padX = x => { const a = Date.parse(x[0]), b = Date.parse(x[x.length - 1]); return [new Date(a - 0.05 * (b - a)).toISOString().slice(0, 10), new Date(b + 0.01 * (b - a)).toISOString().slice(0, 10)]; };
// value labels of horizontal bars, to the right of the bar and of the reference line (as on the slides)
const barText = (y, x, text) => ({ type: 'scatter', mode: 'text', y, x, text, textposition: 'middle right', textfont: { size: 11, color: '#1F2A44' }, showlegend: false, hoverinfo: 'skip', cliponaxis: false });
const vref = x => ({ type: 'line', xref: 'x', yref: 'paper', x0: x, x1: x, y0: 0, y1: 1, line: { color: '#1F2A44', width: 1.2, dash: 'dash' } });
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const dfmt = s => { const [y, m, d] = s.split('-'); return `${+d} ${MON[+m - 1]} ${y}`; };      // 2022-08-15 -> 15 August 2022
const mfmt = s => { const [y, m] = s.split('-'); return `${MON[+m - 1]} ${y}`; };
const hh = h => String(h).padStart(2, '0') + ':00';
const big = n => n.toLocaleString('en');
const p1 = x => nf(100 * x, 1) + '%';
const dates = (first, n) => { const t0 = Date.parse(first + 'T00:00:00Z'); return Array.from({ length: n }, (_, i) => new Date(t0 + i * 864e5).toISOString().slice(0, 10)); };
const sum = a => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i]; return s; };
const fin = a => a.filter(v => v !== null && Number.isFinite(v));
const lo = a => Math.min(...fin(a)), hi = a => Math.max(...fin(a));
const cols = (flat, n, m) => Array.from({ length: m }, (_, h) => { const c = new Float64Array(n); for (let d = 0; d < n; d++) c[d] = flat[d * m + h]; return c; });
const memo = (store, key, f) => (key in store ? store[key] : (store[key] = f()));
const rgba = (hex, a) => `rgba(${parseInt(hex.slice(1, 3), 16)},${parseInt(hex.slice(3, 5), 16)},${parseInt(hex.slice(5, 7), 16)},${a})`;
const plotQ = q => Array.from(q, v => (Number.isFinite(v) ? v : null));

// ---------------------------------------------------------------- conformal thresholds for a stream of scores
// Conformal quantile of n sorted scores: the ceil((n + 1)(1 - alpha))-th smallest, +infinity if that rank exceeds n.
const cqSorted = (a, n, alpha) => { const k = Math.ceil((n + 1) * (1 - alpha)); return k > n ? Infinity : a[k - 1]; };
const cq = (scores, alpha) => { const a = Float64Array.from(scores).sort(); return cqSorted(a, a.length, alpha); };
class SortedWin {                   // the known scores of a calibration window, kept sorted
  constructor(cap) { this.a = new Float64Array(cap + 1); this.n = 0; }
  pos(v) { let l = 0, r = this.n; while (l < r) { const m = (l + r) >> 1; if (this.a[m] < v) l = m + 1; else r = m; } return l; }
  add(v) { const p = this.pos(v); this.a.copyWithin(p + 1, p, this.n); this.a[p] = v; this.n++; }
  del(v) { const p = this.pos(v); this.a.copyWithin(p, p + 1, this.n); this.n--; }
  cq(alpha) { return cqSorted(this.a, this.n, alpha); }
}
// online_cp: the threshold of time t uses the scores s[0..t-1-delay]. method: 'static' (first `start` scores), 'rolling'
// (the last `window` known scores), 'aci' (level alpha_t, alpha_{t+1} = alpha_t + gamma (alpha - err_t)), 'qt' (quantile
// tracking, q_{t+1} = q_t + eta (err_t - alpha)). Returns { q, at }, NaN before `start`.
function onlineCP(s, alpha, method, start, o) {
  o = o || {};
  const n = s.length, q = new Float64Array(n).fill(NaN), at = new Float64Array(n).fill(NaN), err = new Float64Array(n);
  const delay = o.delay || 0, gamma = o.gamma === undefined ? D.price.gamma : o.gamma, W = o.window || n;
  const qStatic = cq(s.subarray(0, start), alpha);
  let mx = -Infinity; for (let i = 0; i < start; i++) mx = Math.max(mx, s[i]);
  const eta = o.eta === undefined ? 0.05 * mx : o.eta;
  const win = new SortedWin(n);
  let a = alpha, qt = qStatic, b = 0, e = 0;                       // the window holds s[b..e)
  for (let t = start; t < n; t++) {
    const m = t - delay;
    if (m - 1 >= start) { a = a + gamma * (alpha - err[m - 1]); qt = qt + eta * (err[m - 1] - alpha); }
    if (method === 'rolling' || method === 'aci') {
      while (e < m) win.add(s[e++]);
      while (b < Math.max(0, m - W)) win.del(s[b++]);
    }
    if (method === 'static') q[t] = qStatic;
    else if (method === 'rolling') q[t] = win.cq(alpha);
    else if (method === 'aci') { at[t] = a; q[t] = a <= 0 ? Infinity : a >= 1 ? -Infinity : win.cq(a); }
    else q[t] = qt;
    err[t] = s[t] > q[t] ? 1 : 0;
  }
  return { q, at };
}
// Weighted conformal quantile (Barber et al. 2023): weights rho^age on the known scores and a unit mass at +infinity.
function weightedCP(s, alpha, start, rho, delay) {
  const n = s.length, q = new Float64Array(n).fill(NaN), ord = Array.from(s.keys()).sort((i, j) => s[i] - s[j]);
  const pw = new Float64Array(n + 1), cw = new Float64Array(n + 1);
  for (let j = 1; j <= n; j++) { pw[j] = Math.pow(rho, j); cw[j] = cw[j - 1] + pw[j]; }
  for (let t = start; t < n; t++) {
    const m = t - (delay || 0), target = (1 - alpha - 1e-12) * (cw[m] + 1);
    let c = 0, v = Infinity;
    for (let i = 0; i < n; i++) { const j = ord[i]; if (j >= m) continue; c += pw[m - j]; if (c >= target) { v = s[j]; break; } }
    q[t] = v;
  }
  return q;
}
// ACI of Gibbs and Candes (2021, Section 2.2): empirical quantile of the last `look` scores at the level 1 - alpha_t.
function aciGC(S, alpha, gamma, look) {
  const n = S.length - look, err = new Uint8Array(n), at = new Float64Array(n), q = new Float64Array(n), win = new SortedWin(look);
  for (let i = 0; i < look; i++) win.add(S[i]);
  let a = alpha;
  for (let t = look; t < S.length; t++) {
    const p = 1 - a, k = t - look;
    at[k] = a;
    q[k] = p > 1 ? Infinity : p <= 0 ? -Infinity : win.a[Math.ceil(look * p) - 1];
    err[k] = S[t] > q[k] ? 1 : 0;
    a = a + gamma * (alpha - err[k]);
    win.del(S[t - look]); win.add(S[t]);
  }
  return { err, at, q };
}
// Centred rolling mean with a full window (pandas rolling(w, center=True, min_periods=w)); null where it is not defined.
function rollCentre(x, w) {
  const n = x.length, off = (w - 1) >> 1, r = new Array(n).fill(null), cs = new Float64Array(n + 1), bad = new Int32Array(n + 1);
  for (let i = 0; i < n; i++) { const ok = Number.isFinite(x[i]); cs[i + 1] = cs[i] + (ok ? x[i] : 0); bad[i + 1] = bad[i] + (ok ? 0 : 1); }
  for (let i = 0; i < n; i++) { const e = i + off, b = e - w + 1; if (b >= 0 && e < n && bad[e + 1] === bad[b]) r[i] = (cs[e + 1] - cs[b]) / w; }
  return r;
}
// Daily summary of the intervals with thresholds Q (one array per hour) on the days from..n-1: covered hours, sum of the
// finite widths 2Q, number of finite widths, mean width of the day (NaN if a threshold is infinite).
function summary(Sh, Qh, from) {
  const n = Sh[0].length - from, H = Sh.length, hits = new Float64Array(n), w = new Float64Array(n), nfin = new Float64Array(n), mw = new Float64Array(n);
  const hit = Qh.map(() => new Uint8Array(n));
  for (let d = 0; d < n; d++) {
    for (let h = 0; h < H; h++) {
      const q = Qh[h][from + d];
      if (Sh[h][from + d] <= q) { hits[d]++; hit[h][d] = 1; }
      if (Number.isFinite(q)) { w[d] += 2 * q; nfin[d]++; }
    }
    mw[d] = nfin[d] === H ? w[d] / H : NaN;
  }
  return { hits, w, nfin, mw, hit, H };
}
function fromBits(o, n, H) {       // the same summary from exported hit indicators (conformal PID, EnbPI)
  const hits = new Float64Array(n), hit = Array.from({ length: H }, () => new Uint8Array(n));
  for (let d = 0; d < n; d++) for (let h = 0; h < H; h++) if (o.hit.charCodeAt(d * H + h) === 49) { hits[d]++; hit[h][d] = 1; }
  return { hits, w: Float64Array.from(o.w), nfin: Float64Array.from(o.nf), mw: o.w.map((v, d) => (o.nf[d] === H ? v / H : NaN)), hit, H };
}
function evalM(M, keep) {           // coverage, mean width of the finite intervals, share of infinite intervals
  let c = 0, w = 0, f = 0, n = 0;
  for (let d = 0; d < M.hits.length; d++) if (!keep || keep(d)) { c += M.hits[d]; w += M.w[d]; f += M.nfin[d]; n += M.H; }
  return { cover: c / n, width: w / f, inf: 1 - f / n, ninf: n - f, n };
}

// ---------------------------------------------------------------- 1. split conformal on the load (CQR)
const SP = D.split, SPD = dates(SP.first, SP.n), AL = D.alpha;
function split(nc) {
  const S = SP.S, W = SP.W, q = cq(S.slice(0, nc * 24), AL), M = {}, o = { q, nc, nscores: nc * 24, ntest: SP.n - nc };
  let cr = 0, cc = 0, w = 0, ir = 0, ic = 0;
  for (let d = nc; d < SP.n; d++) {
    const m = SPD[d].slice(0, 7), g = M[m] || (M[m] = { r: 0, c: 0, n: 0 });
    for (let h = 0; h < 24; h++) {
      const s = S[d * 24 + h], wd = W[d * 24 + h];
      if (s <= 0) { cr++; g.r++; }
      if (s <= q) { cc++; g.c++; }
      g.n++; w += wd; ir += wd + 2 / AL * Math.max(s, 0); ic += wd + 2 * q + 2 / AL * Math.max(s - q, 0);
    }
  }
  const n = o.ntest * 24, wk = SP.week;
  let wr = 0, wc = 0;
  for (let i = wk.j0 * 24; i < (wk.j0 + 7) * 24; i++) { wr += S[i] <= 0; wc += S[i] <= q; }
  o.months = Object.keys(M).sort();
  o.mraw = o.months.map(m => 100 * M[m].r / M[m].n); o.mcqr = o.months.map(m => 100 * M[m].c / M[m].n);
  return Object.assign(o, { raw: cr / n, cqr: cc / n, wraw: w / n, wcqr: w / n + 2 * q, israw: ir / n, iscqr: ic / n, wkraw: wr / 168, wkcqr: wc / 168 });
}
function drawSplit() {
  const nc = +$('sp-n').value, r = split(nc), wk = SP.week;
  $('sp-n-v').textContent = nc;
  const x = range(0, 167, 1).map(i => SPD[wk.j0 + Math.floor(i / 24)] + 'T' + hh(i % 24));
  const band = (a, b, c, name) => [{ x, y: a, mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' },
    { x, y: b, mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: c, name, hoverinfo: 'skip' }];
  plot('sp-a', band(wk.lo.map(v => v - r.q), wk.hi.map(v => v + r.q), 'rgba(26,58,110,0.30)', 'After split conformal')
    .concat(band(wk.lo, wk.hi, 'rgba(205,0,0,0.45)', 'Quantile LightGBM interval'))
    .concat([{ x, y: wk.y, mode: 'lines', name: 'Observed load', line: { color: K.navy, width: 1.3 } }]),
  lay({ xaxis: AX(mfmt(wk.first), { type: 'date', tickformat: '%d %b', dtick: 2 * 864e5 }), yaxis: AX('Load (MW)') }));
  const xm = r.months.map(m => m + '-15');
  plot('sp-b', [{ x: xm, y: r.mraw, name: 'Quantile LightGBM interval', mode: 'lines+markers', marker: { size: 5 }, line: { color: K.red, width: 1.8 } },
    { x: xm, y: r.mcqr, name: 'After split conformal', mode: 'lines+markers', marker: { size: 5 }, line: { color: K.blue, width: 1.8 } }],
  lay({ shapes: [hline(90, K.navy, 'dash')], xaxis: AX('', { type: 'date', tickformat: '%b %Y', dtick: 'M6', hoverformat: '%B %Y' }),
    yaxis: AX('Monthly coverage (%)') }));
  out('sp-out', T.split(nc, { n: big(r.nscores), q: nf(r.q, 0), nt: r.ntest, raw: p1(r.raw), cqr: p1(r.cqr), wraw: nf(r.wraw, 0), wcqr: nf(r.wcqr, 0),
    israw: nf(r.israw, 0), iscqr: nf(r.iscqr, 0), mr0: nf(lo(r.mraw), 1), mr1: nf(hi(r.mraw), 1), mc0: nf(lo(r.mcqr), 1), mc1: nf(hi(r.mcqr), 1),
    wkraw: p1(r.wkraw), wkcqr: p1(r.wkcqr), week: dfmt(wk.first) }));
}

// ---------------------------------------------------------------- the day-ahead prices: scores by hour, online methods
const P = D.price, NP = P.n, N0 = P.n0, NT = NP - N0, PD = dates(P.first, NP), PT = PD.slice(N0), PS = cols(P.S, NP, 24);
const PYR = PD.map(d => +d.slice(0, 4)), TYEARS = [...new Set(PYR.slice(N0))];
const stores = { q: {}, m: {} };
function priceQ(name, par) {       // thresholds of a method for the 24 hourly streams (cached)
  return memo(stores.q, name + '|' + par, () => {
    if (name === 'Split conformal') return PS.map(s => onlineCP(s, AL, 'static', N0).q);
    if (name === 'Rolling window') return PS.map(s => onlineCP(s, AL, 'rolling', N0, { window: par }).q);
    if (name === 'Weighted') return PS.map(s => weightedCP(s, AL, N0, par, 0));
    if (name === 'Quantile tracking') return PS.map(s => onlineCP(s, AL, 'qt', N0).q);
    const r = PS.map(s => onlineCP(s, AL, 'aci', N0, { window: P.roll, gamma: par }));   // ACI
    const q = r.map(v => v.q); q.at = r.map(v => v.at); return q;
  });
}
const DEF = { 'Split conformal': 0, 'Rolling window': P.roll, 'Weighted': P.rho, 'ACI': P.gamma, 'Quantile tracking': 0 };
function priceM(name, par) {       // daily summary of a method on the test days
  if (name in P.agg) return memo(stores.m, name, () => fromBits(P.agg[name], NT, 24));
  if (par === undefined) par = DEF[name];
  return memo(stores.m, name + '|' + par, () => summary(PS, priceQ(name, par), N0));
}
const localOf = (M, w) => rollCentre(Array.from(M.hits, v => v / M.H), w).map(v => (v === null ? null : 100 * v));
const byYear = M => TYEARS.map(y => evalM(M, d => PYR[N0 + d] === y));

// 2. a fixed calibration set: calibration on one year, test on the days after it
function drift(yc) {
  const a = PYR.indexOf(yc), b = PYR.lastIndexOf(yc) + 1, q = PS.map(s => cq(s.subarray(a, b), AL));
  const c = new Array(NP).fill(NaN), yrs = {};
  for (let d = b; d < NP; d++) {
    let k = 0; for (let h = 0; h < 24; h++) k += PS[h][d] <= q[h];
    c[d] = k / 24; const g = yrs[PYR[d]] || (yrs[PYR[d]] = [0, 0]); g[0] += k; g[1] += 24;
  }
  const lc = rollCentre(c, P.local).map(v => (v === null ? null : 100 * v)), mn = lo(lc);
  return { a, b, q, lc, years: Object.keys(yrs).map(y => [y, yrs[y][0] / yrs[y][1]]), min: mn, minDay: PD[lc.indexOf(mn)], max: hi(lc) };
}
function drawDrift() {
  const yc = +$('dr-y').value, r = drift(yc);
  plot('dr-a', [{ x: PD, y: rollCentre(P.pm, 7), mode: 'lines', name: 'Daily mean price, 7-day average', line: { color: K.blue, width: 1.3 } }],
    lay({ showlegend: false, margin: { l: 60, r: 14, t: 8, b: 26 }, xaxis: yearAx(1, { range: padX(PD) }),
      shapes: [{ type: 'rect', xref: 'x', yref: 'paper', x0: PD[r.a], x1: PD[r.b - 1], y0: 0, y1: 1, fillcolor: K.amber, opacity: 0.3, line: { width: 0 } }],
      yaxis: AX('Price (EUR/MWh)') }));
  plot('dr-b', [{ x: PD.slice(r.b), y: r.lc.slice(r.b), mode: 'lines', name: `Split conformal, calibrated on ${yc}`, line: { color: K.red, width: 1.8 } },
    { x: [PD[0], PD[NP - 1]], y: [90, 90], mode: 'lines', name: 'Nominal 90%', line: { color: K.navy, width: 1.2, dash: 'dash' }, hoverinfo: 'skip' }],
  lay({ margin: { l: 60, r: 14, t: 8, b: 30 }, xaxis: yearAx(1, { range: padX(PD) }), yaxis: AX('Local coverage (%)', { range: [-4, 100] }) }));
  out('dr-out', T.drift(yc, { n: r.b - r.a, q0: nf(Math.min(...r.q), 1), q1: nf(Math.max(...r.q), 1), years: r.years.map(([y, c]) => `${y} ${p1(c)}`).join(', '),
    w: P.local, min: nf(r.min, 1), day: dfmt(r.minDay), max: nf(r.max, 1) }));
}

// 3. scores by year and their autocorrelation
function scoresYear(h, lv) {
  const years = [...new Set(PYR)], pick = d => (h < 0 ? PS.map(s => s[d]) : [PS[h][d]]);
  const qy = years.map(y => { const v = []; for (let d = 0; d < NP; d++) if (PYR[d] === y) v.push(...pick(d)); return quantile(v, lv); });
  const x = []; for (let d = N0; d < NP; d++) { const v = pick(d); x.push(sum(v) / v.length); }
  const corr = k => { const n = x.length - k; let ma = 0, mb = 0; for (let i = 0; i < n; i++) { ma += x[i + k]; mb += x[i]; } ma /= n; mb /= n;
    let ab = 0, aa = 0, bb = 0; for (let i = 0; i < n; i++) { const u = x[i + k] - ma, v = x[i] - mb; ab += u * v; aa += u * u; bb += v * v; } return ab / Math.sqrt(aa * bb); };
  return { years, qy, acf: range(1, 14, 1).map(corr), band: 1.96 / Math.sqrt(x.length) };
}
function drawScoresYear() {
  const h = +$('sy-h').value, lv = +$('sy-q').value, r = scoresYear(h, lv), cal = PYR[0];
  $('sy-q-v').textContent = +lv.toFixed(2);
  plot('sy-a', [{ type: 'bar', x: r.years.map(String), y: r.qy, marker: { color: r.years.map(y => (y === cal ? K.amber : K.blue)) }, text: r.qy.map(v => nf(v, 0)),
    textposition: 'outside', cliponaxis: false, hovertemplate: '%{x}: %{y:.1f} EUR/MWh<extra></extra>' }],
  lay({ showlegend: false, title: ttl(`${+lv.toFixed(2)} quantile of the absolute error, by year`), margin: { l: 55, r: 8, t: 30, b: 40 },
    xaxis: AX('', { type: 'category' }), yaxis: AX('EUR/MWh', { range: [0, 1.15 * Math.max(...r.qy)] }) }));
  plot('sy-b', [{ type: 'bar', x: range(1, 14, 1), y: r.acf, width: 0.6, marker: { color: K.green }, hovertemplate: 'lag %{x}: %{y:.2f}<extra></extra>' }],
    lay({ showlegend: false, title: ttl('Autocorrelation of the daily mean absolute error'), margin: { l: 55, r: 8, t: 30, b: 40 },
      shapes: [hline(r.band, K.navy, 'dash'), hline(-r.band, K.navy, 'dash')].map(s => { s.line.width = 1.2; return s; }),
      xaxis: AX('Lag (days)', { tickvals: [1, 3, 5, 7, 9, 11, 13] }), yaxis: AX('Autocorrelation') }));
  const k = r.qy.indexOf(Math.max(...r.qy));
  out('sy-out', T.scoresYear(h < 0 ? 'all hours' : 'hour ' + hh(h), +lv.toFixed(2), { cal, qc: nf(r.qy[0], 0), ymax: r.years[k], qmax: nf(r.qy[k], 0), fac: nf(r.qy[k] / r.qy[0], 1),
    a1: nf(r.acf[0], 2), a7: nf(r.acf[6], 2), band: nf(r.band, 2), y0: TYEARS[0], y1: TYEARS[TYEARS.length - 1] }));
}

// 4. fixed, rolling and weighted calibration
function weighted(rho) {
  const names = ['Split conformal', 'Rolling window', 'Weighted'], R = {};
  names.forEach(k => { const M = priceM(k, k === 'Weighted' ? rho : undefined), lc = localOf(M, P.local);
    R[k] = { M, lc, all: evalM(M), year: byYear(M), min: lo(lc), max: hi(lc) }; });
  return { names, R };
}
function drawWeighted() {
  const rho = +$('we-r').value, { names, R } = weighted(rho), nm = k => (k === 'Weighted' ? `Weighted, ρ = ${rho}` : k);
  plot('we-a', names.map(k => ({ x: PT, y: R[k].lc, name: nm(k), mode: 'lines', line: { color: COL[k], width: 1.7 } })),
    lay({ showlegend: false, margin: { l: 60, r: 14, t: 8, b: 26 }, shapes: [hline(90, K.navy, 'dash')], xaxis: yearAx(1, { range: padX(PT) }), yaxis: AX('Local coverage (%)', { range: [-4, 100] }) }));
  plot('we-b', names.map(k => ({ x: PT, y: rollCentre(R[k].M.mw, 7), name: nm(k), mode: 'lines', line: { color: COL[k], width: 1.5 } })),
    lay({ margin: { l: 60, r: 14, t: 8, b: 30 }, xaxis: yearAx(1, { range: padX(PT) }), yaxis: AX('Width (EUR/MWh)') }));
  const y = TYEARS.indexOf(2021), y2 = TYEARS.indexOf(2022), y3 = TYEARS.indexOf(2023), Wt = R.Weighted, Ro = R['Rolling window'];
  out('we-out', T.weighted(rho, { fixed: p1(R['Split conformal'].all.cover), roll: p1(Ro.all.cover), wt: p1(Wt.all.cover), r21: p1(Ro.year[y].cover), w21: p1(Wt.year[y].cover),
    rmin: nf(Ro.min, 1), wmin: nf(Wt.min, 1), rw22: nf(Ro.year[y2].width, 0), ww22: Wt.year[y2].inf < 1 ? nf(Wt.year[y2].width, 0) : null,
    r23: p1(Ro.year[y3].cover), w23: p1(Wt.year[y3].cover), half: nf(Math.log(0.5) / Math.log(rho), 0), wsum: nf(rho / (1 - rho), 0),
    inf: nf(100 * Wt.all.inf, 1), mass: nf(1 / (rho / (1 - rho) + 1), 3), w: P.local }));
}

// ---------------------------------------------------------------- 5-6. EnbPI on the hourly load of 2025
const EN = D.enbpi, ENK = Object.keys(EN.m);
function enbpi(nt) {               // mean coverage and width over the first nt trials, by target coverage
  const R = {};
  ENK.forEach(k => { const m = EN.m[k], rows = m.cov.slice(0, nt), av = A => A[0].map((_, j) => sum(A.map(r => r[j])) / A.length);
    R[k] = { cov: av(rows), wid: av(m.wid.slice(0, nt)) }; });
  return R;
}
function drawEnbpi() {
  const j = +$('en-l').value, nt = +$('en-t').value, R = enbpi(nt), lv = EN.levels.map(v => 100 * v);
  $('en-t-v').textContent = nt;
  const tr = key => ENK.map(k => ({ x: lv, y: R[k][key].map(v => (key === 'cov' ? 100 * v : v)), name: k, mode: 'lines+markers',
    marker: { size: lv.map((_, i) => (i === j ? 10 : 5)) }, line: { color: ENB_COL[k], width: 1.8, dash: k.startsWith('EnbPI') ? 'solid' : 'dash' } }));
  plot('en-a', tr('cov').concat([{ x: lv, y: lv, mode: 'lines', name: 'Target', line: { color: K.navy, width: 1.2, dash: 'dot' }, hoverinfo: 'skip', showlegend: false }]),
    lay({ xaxis: AX('Target coverage (%)', { tickvals: lv }), yaxis: AX('Coverage on the test hours (%)') }));
  plot('en-b', tr('wid'), lay({ xaxis: AX('Target coverage (%)', { tickvals: lv }), yaxis: AX('Mean width (MW)') }));
  const c = k => p1(R[k].cov[j]), w = k => nf(R[k].wid[j], 0);
  out('en-out', T.enbpi(nf(lv[j], 0), nt, big(EN.n_test), { er: c(ENK[0]), ef: c(ENK[1]), sr: c(ENK[2]), sf: c(ENK[3]), wer: w(ENK[0]), wef: w(ENK[1]), wsr: w(ENK[2]), wsf: w(ENK[3]) }));
}
const ENX = (() => { const t0 = Date.parse(EN.first_test.replace(' ', 'T') + 'Z'); return Array.from({ length: EN.n_test }, (_, i) => new Date(t0 + i * 36e5).toISOString().slice(0, 16)); })();
function enbpiLocal(days) {
  const R = {};
  ENK.forEach(k => { const h = EN.m[k].hit, x = new Float64Array(h.length); for (let i = 0; i < h.length; i++) x[i] = h.charCodeAt(i) === 49 ? 100 : 0;
    const lc = rollCentre(x, 24 * days); R[k] = { lc, min: lo(lc), max: hi(lc) }; });
  return R;
}
function drawEnbpiLocal() {
  const w = +$('el-w').value, R = enbpiLocal(w);
  $('el-w-v').textContent = w;
  plot('el-c', ENK.map(k => ({ x: ENX, y: R[k].lc, name: k, mode: 'lines', line: { color: ENB_COL[k], width: 1.7, dash: k.startsWith('EnbPI') ? 'solid' : 'dash' } })),
    lay({ shapes: [Object.assign(hline(90, K.navy, 'dot'), {})], xaxis: AX('', { type: 'date', tickformat: '%b %Y', dtick: 'M3', tick0: '2025-04-01', tickangle: 0, hoverformat: '%d %b %Y %H:%M', range: [ENX[0], ENX[ENX.length - 1]] }),
      yaxis: AX(`Local coverage, ${w} days (%)`) }));
  out('el-out', T.enbpiLocal(w, ENK.map(k => ({ k, a: nf(R[k].min, 1), b: nf(R[k].max, 1) }))));
}

// ---------------------------------------------------------------- 7-8. ACI on the volatility of NVIDIA and Bitcoin
const AC = D.aci, ACN = Object.keys(AC.a), aciStore = {};
function aciRun(name, gamma) {
  return memo(aciStore, name + '|' + gamma, () => {
    const A = AC.a[name], r = aciGC(Float64Array.from(A.S), AL, gamma, AC.fit), n = r.err.length;
    const local = e => rollCentre(Array.from(e, v => 1 - v), AC.local).map(v => (v === null ? null : 100 * v));
    const lc = local(r.err), qf = fin(Array.from(r.q));
    return { n, cover: 1 - sum(r.err) / n, lc, lmin: lo(lc), lmax: hi(lc), at: r.at, amin: Math.min(...r.at), amax: Math.max(...r.at), amean: sum(r.at) / n,
      ninf: n - qf.length, gap: Math.abs(sum(r.err) / n - AL), bound: gamma > 0 ? (Math.max(AL, 1 - AL) + gamma) / (n * gamma) : null,
      bern: (() => { const b = local(Array.from(A.bern, c => +c)); return { lc: b, min: lo(b), max: hi(b) }; })() };
  });
}
const gval = id => { const g = +$(id).value; $(id + '-v').textContent = g; return g; };
function drawAci() {
  const g = gval('ac-g');
  ACN.forEach((name, i) => {
    const x = AC.a[name].days, f = aciRun(name, 0), a = aciRun(name, g);
    plot('ac-' + i, [{ x, y: a.bern.lc, name: 'Bernoulli(0.1) sequence', mode: 'lines', line: { color: K.amber, width: 1.2 } },
      { x, y: f.lc, name: 'Fixed level', mode: 'lines', line: { color: K.red, width: 1.7 } },
      { x, y: a.lc, name: `Adaptive level (ACI), γ = ${g}`, mode: 'lines', line: { color: K.blue, width: 1.7 } }],
    lay({ title: ttl(name), margin: { l: 55, r: 10, t: 28, b: 40 }, shapes: [hline(90, K.navy, 'dash')],
      xaxis: yearAx(i === 0 ? 4 : 1), yaxis: AX(i ? '' : 'Local coverage (%)', { range: [80, 96] }) }));
  });
  out('ac-out', T.aci(g, AC.local, ACN.map(name => { const f = aciRun(name, 0), a = aciRun(name, g), A = AC.a[name];
    return { name, n: big(a.n), first: dfmt(A.days[0]), cf: p1(f.cover), ca: p1(a.cover), f0: nf(f.lmin, 1), f1: nf(f.lmax, 1), a0: nf(a.lmin, 1), a1: nf(a.lmax, 1),
      b0: nf(a.bern.min, 1), b1: nf(a.bern.max, 1) }; })));
}
function drawAciAlpha() {
  const g = gval('aa-g');
  ACN.forEach((name, i) => {
    const a = aciRun(name, g);
    plot('aa-' + i, [{ x: AC.a[name].days, y: Array.from(a.at), name: 'Level α<sub>t</sub>', mode: 'lines', line: { color: K.blue, width: 1.1 } }],
      lay({ showlegend: false, title: ttl(name), margin: { l: 55, r: 10, t: 28, b: 40 }, shapes: [hline(AL, K.navy, 'dash')], xaxis: yearAx(i === 0 ? 4 : 1),
        yaxis: AX(i ? '' : 'Level α<sub>t</sub>') }));
  });
  out('aa-out', T.aciAlpha(g, ACN.map(name => { const a = aciRun(name, g);
    return { name, n: big(a.n), a0: nf(a.amin, 3), a1: nf(a.amax, 3), am: nf(a.amean, 3), ninf: a.ninf, gap: nf(a.gap, 4), bound: a.bound === null ? null : nf(a.bound, 3) }; })));
}

// ---------------------------------------------------------------- 9. the step size of ACI on the prices
function gammaRun(g) {
  const q = priceQ('ACI', g), M = priceM('ACI', g), lc = localOf(M, P.local), e = evalM(M);
  let a0 = Infinity, a1 = -Infinity;
  q.at.forEach(a => { for (let d = N0; d < NP; d++) { a0 = Math.min(a0, a[d]); a1 = Math.max(a1, a[d]); } });
  return { q, lc, e, min: lo(lc), max: hi(lc), a0, a1, bound: (1 - AL + g) / (NT * g) };
}
const GSHOW = [[0.0005, K.amber], [0.005, K.blue], [0.05, K.purple]];
function drawGamma() {
  const g = +$('ga-g').value, h = +$('ga-h').value, show = GSHOW.some(v => v[0] === g) ? GSHOW : GSHOW.concat([[g, K.teal]]);
  const R = show.map(([v]) => gammaRun(v));
  plot('ga-a', show.map(([v, c], i) => ({ x: PT, y: R[i].lc, name: `γ = ${v}`, mode: 'lines', line: { color: c, width: 1.6 } })),
    lay({ shapes: [hline(90, K.navy, 'dash')], xaxis: yearAx(1), yaxis: AX('Local coverage (%)') }));
  plot('ga-b', show.map(([v, c], i) => ({ x: PT, y: Array.from(R[i].q.at[h].subarray(N0)), name: `γ = ${v}`, mode: 'lines', line: { color: c, width: 1.1 } })),
    lay({ shapes: [hline(AL, K.navy, 'dash'), hline(0, K.navy, 'dot')].map(s => { s.line.width = 1.2; return s; }), xaxis: yearAx(1),
      yaxis: AX(`Level α<sub>t</sub>, hour ${hh(h)}`) }));
  const r = gammaRun(g);
  out('ga-out', T.gamma(g, P.local, { cover: p1(r.e.cover), min: nf(r.min, 1), max: nf(r.max, 1), a0: nf(r.a0, 3), a1: nf(r.a1, 3), ninf: big(r.e.ninf), n: big(r.e.n),
    inf: r.e.inf >= 0.0005 ? ` (${nf(100 * r.e.inf, 1)}%)` : '', width: nf(r.e.width, 0), bound: nf(r.bound, 3), mins: GSHOW.map(([v], i) => `γ = ${v}: ${nf(R[i].min, 1)}%`).join(', ') }));
}

// ---------------------------------------------------------------- 10. thresholds during the energy crisis
const PIDQ = cols(P.pid, NT, 24), WA = PD.indexOf('2021-07-01'), WB = PD.indexOf('2023-07-01');
function pidRun(h, f) {
  const s = PS[h], eta = f * Math.max(...s.subarray(0, N0));
  const Q = { 'Rolling window': priceQ('Rolling window', P.roll)[h], 'ACI': priceQ('ACI', P.gamma)[h], 'Quantile tracking': onlineCP(s, AL, 'qt', N0, { eta }).q };
  const R = { eta, names: ['Rolling window', 'ACI', 'Quantile tracking', 'Conformal PID'], sc: Array.from(s.subarray(WA, WB)) };
  R.names.forEach(k => {
    const q = k === 'Conformal PID' ? Array.from(PIDQ[h].subarray(WA - N0, WB - N0)) : Array.from(Q[k].subarray(WA, WB));
    const hit = k === 'Conformal PID' ? Array.from(priceM(k).hit[h].subarray(WA - N0, WB - N0)) : q.map((v, i) => +(R.sc[i] <= v)), f2 = fin(q);
    R[k] = { q, cover: sum(hit) / q.length, med: median(f2), max: Math.max(...f2) };
  });
  return R;
}
function drawPid() {
  const h = +$('pi-h').value, f = +$('pi-e').value, R = pidRun(h, f), x = PD.slice(WA, WB);
  $('pi-e-v').textContent = nf(f, 2);
  plot('pi-c', [{ x, y: R.sc, name: 'Score |error|', mode: 'lines', line: { color: K.purple, width: 0.8 } }].concat(
    R.names.map(k => ({ x, y: plotQ(R[k].q), name: k, mode: 'lines', line: { color: COL[k], width: 1.7 } }))),
  lay({ xaxis: AX('', { type: 'date', tickformat: '%b %Y', dtick: 'M6', tick0: '2021-07-01', tickangle: 0, hoverformat: '%d %b %Y' }),
    yaxis: AX(`Threshold, hour ${hh(h)} (EUR/MWh)`, { range: [0, quantile(R.sc, 0.997)] }) }));
  const v = k => R[k];
  out('pi-out', T.pid(hh(h), dfmt(PD[WA]), dfmt(PD[WB - 1]), { f: nf(f, 2), eta: nf(R.eta, 1), up: nf((1 - AL) * R.eta, 1), down: nf(AL * R.eta, 2),
    cr: p1(v('Rolling window').cover), ca: p1(v('ACI').cover), cq: p1(v('Quantile tracking').cover), cp: p1(v('Conformal PID').cover),
    mq: nf(v('Quantile tracking').med, 0), mp: nf(v('Conformal PID').med, 0), mr: nf(v('Rolling window').med, 0), xa: nf(v('ACI').max, 0), xp: nf(v('Conformal PID').max, 0) }));
}

// ---------------------------------------------------------------- German case study (Germany-Luxembourg), from daily aggregates
const GE = D.de, GT0 = Date.parse(GE.first), gday = i => new Date(GT0 + i * 864e5).toISOString().slice(0, 10), gyr = i => +gday(GE.n0 + i).slice(0, 4);
const GDAYS = GE.m['ACI'].hit.map((_, i) => gday(GE.n0 + i));
// centred rolling coverage of w days (pandas rolling(w, center=True)): window [i - w/2, i + w/2 - 1] for even w
function gLocal(k, w) { const h = GE.m[k].hit, cs = [0], a0 = Math.floor(w / 2), out = [];
  for (let i = 0; i < h.length; i++) cs.push(cs[i] + h[i]);
  for (let i = 0; i < h.length; i++) { const a = i - a0, b = a + w; out.push(a >= 0 && b <= h.length ? (cs[b] - cs[a]) / (24 * w) : null); }
  return out; }
function gEval(k, year) { const M = GE.m[k]; let s = 0, n = 0, w = 0, nf = 0;
  for (let i = 0; i < M.hit.length; i++) if (!year || gyr(i) === year) { s += M.hit[i]; n += 24; w += M.w[i]; nf += M.nf[i]; }
  return { cover: s / n, width: w / nf, days: n / 24 }; }
const gmin = a => Math.min(...a.filter(v => v !== null)), gmax = a => Math.max(...a.filter(v => v !== null));
function deDrift(w) { const lc = gLocal('Split conformal', w), i = lc.indexOf(gmin(lc));
  return { lc, min: gmin(lc), max: gmax(lc), day: GDAYS[i], years: [2021, 2022, 2023, 2024, 2025, 2026].map(y => gEval('Split conformal', y).cover) }; }
function drawDeDrift() {
  const w = +$('gd-w').value, R = deDrift(w), all = GE.pm.map((_, i) => gday(i)), sm = GE.pm.map((_, i) => i < 3 || i > GE.pm.length - 4 ? null : (GE.pm.slice(i - 3, i + 4).reduce((a, b) => a + b, 0) / 7));
  plot('gd-a', [{ x: all, y: sm, mode: 'lines', line: { color: K.blue, width: 1.3 }, name: 'Daily mean price, 7-day average', hovertemplate: '%{x}: %{y:.0f} EUR/MWh<extra></extra>' }],
    lay({ showlegend: false, shapes: [{ type: 'rect', xref: 'x', yref: 'paper', x0: all[0], x1: all[GE.n0 - 1], y0: 0, y1: 1, fillcolor: K.amber, opacity: 0.3, line: { width: 0 } }],
      xaxis: yearAx(1), yaxis: AX('Price (EUR/MWh)') }));
  plot('gd-b', [{ x: GDAYS, y: R.lc.map(v => v === null ? null : 100 * v), mode: 'lines', line: { color: K.red, width: 1.8 }, name: 'Split conformal, calibrated on 2020', hovertemplate: '%{x}: %{y:.1f}%<extra></extra>' }],
    lay({ shapes: [hline(90, K.navy, 'dash')], xaxis: yearAx(1, { range: [all[0], all[all.length - 1]] }), yaxis: AX('Local coverage (%)', { range: [0, 100] }) }));
  out('gd-out', T.deDrift(w, R.years.map((c, i) => `${2021 + i} ${nf(100 * c, 1)}%`).join(', '), nf(100 * R.min, 1), dfmt(R.day), nf(100 * R.max, 1), nf(100 * gEval('Split conformal', 0).cover, 1)));
}
function deCompare(year) { return GE.names.map(k => gEval(k, year)); }
function drawDeCompare() {
  const year = +$('gc-y').value, R = deCompare(year), nm = GE.names, c = R.map(r => 100 * r.cover), w = R.map(r => r.width), colr = nm.map(k => COL[k]);
  plot('gc-a', [{ type: 'bar', orientation: 'h', y: nm, x: c, marker: { color: colr }, hovertemplate: '%{y}: %{x:.1f}%<extra></extra>' }, barText(nm, c.map(v => Math.max(v, 90) + 1), c.map(v => nf(v, 1) + '%'))],
    lay({ showlegend: false, margin: { l: 120, r: 14, t: 14, b: 44 }, shapes: [vref(90)],
      xaxis: AX('Coverage of the 90% interval (%)', { range: [Math.min(...c) < 45 ? 0 : 40, 112] }), yaxis: AX('', { autorange: 'reversed' }) }));
  plot('gc-b', [{ type: 'bar', orientation: 'h', y: nm, x: w, marker: { color: colr }, text: w.map(v => nf(v, 0)), textposition: 'outside', cliponaxis: false }],
    lay({ showlegend: false, xaxis: AX('Mean width of the finite intervals (EUR/MWh)', { range: [0, 1.18 * Math.max(...w)] }), yaxis: AX('', { autorange: 'reversed', showticklabels: false }) }));
  out('gc-out', T.deCompare(year ? String(year) : '2021 to 2026', big(R[0].days), nm.map((k, i) => `${low(k)} ${nf(c[i], 1)}%`).join(', '), nm.map((k, i) => `${low(k)} ${nf(w[i], 0)}`).join(', ')));
}
const GLOC = ['Rolling window', 'ACI', 'Quantile tracking', 'Conformal PID', 'EnbPI'];
function deLocal(w) { return GLOC.map(k => { const lc = gLocal(k, w); return { k, lc, min: gmin(lc), max: gmax(lc) }; }); }
function drawDeLocal() {
  const w = +$('gl-w').value, R = deLocal(w);
  plot('gl-c', R.map(r => ({ x: GDAYS, y: r.lc.map(v => v === null ? null : 100 * v), mode: 'lines', name: r.k, line: { color: COL[r.k], width: 1.5 }, hovertemplate: r.k + ', %{x}: %{y:.1f}%<extra></extra>' })),
    lay({ shapes: [hline(90, K.navy, 'dash')], xaxis: yearAx(1), yaxis: AX(`Local coverage, ${w} days (%)`) }));
  out('gl-out', T.deLocal(w, R.map(r => `${low(r.k)} ${nf(100 * r.min, 1)}%`).join(', '), R.map(r => `${low(r.k)} ${nf(100 * r.max, 1)}%`).join(', ')));
}

// ---------------------------------------------------------------- 11-13. all methods on the prices
const NAMES = ['Split conformal', 'Rolling window', 'Weighted', 'ACI', 'Quantile tracking', 'Conformal PID', 'EnbPI'];
const low = k => (k === 'ACI' || k === 'EnbPI' ? k : k === 'Conformal PID' ? 'conformal PID' : k.toLowerCase());
function comparePrice(year) {
  const keep = year ? d => PYR[N0 + d] === year : null, R = NAMES.map(k => evalM(priceM(k), keep));
  return { R, days: R[0].n / 24 };
}
function drawComparePrice() {
  const year = +$('cp-y').value, { R, days } = comparePrice(year), c = R.map(r => 100 * r.cover), w = R.map(r => r.width), colr = NAMES.map(k => COL[k]);
  plot('cp-a', [{ type: 'bar', orientation: 'h', y: NAMES, x: c, marker: { color: colr }, hovertemplate: '%{y}: %{x:.1f}%<extra></extra>' }, barText(NAMES, c.map(v => Math.max(v, 90) + 1), c.map(v => nf(v, 1) + '%'))],
    lay({ showlegend: false, margin: { l: 120, r: 14, t: 14, b: 44 }, shapes: [vref(90)],
      xaxis: AX('Coverage of the 90% interval (%)', { range: [Math.min(...c) < 45 ? 0 : 40, 112] }), yaxis: AX('', { autorange: 'reversed' }) }));
  plot('cp-b', [{ type: 'bar', orientation: 'h', y: NAMES, x: w, marker: { color: colr }, text: w.map(v => nf(v, 0)), textposition: 'outside', cliponaxis: false }],
    lay({ showlegend: false, xaxis: AX('Mean width of the finite intervals (EUR/MWh)', { range: [0, 1.18 * Math.max(...w)] }), yaxis: AX('', { autorange: 'reversed', showticklabels: false }) }));
  out('cp-out', T.comparePrice(year ? String(year) : `${TYEARS[0]} to ${TYEARS[TYEARS.length - 1]}`, big(days),
    NAMES.map((k, i) => `${low(k)} ${nf(c[i], 1)}%`).join(', '), NAMES.map((k, i) => `${low(k)} ${nf(w[i], 0)}`).join(', ')));
}
const LNAMES = ['Rolling window', 'ACI', 'Quantile tracking', 'Conformal PID', 'EnbPI'];
function localRun(w) { return LNAMES.map(k => { const lc = localOf(priceM(k), w); return { k, lc, min: lo(lc), max: hi(lc) }; }); }
function drawLocal() {
  const w = +$('lo-w').value, R = localRun(w);
  $('lo-w-v').textContent = w;
  plot('lo-c', R.map(r => ({ x: PT, y: r.lc, name: r.k, mode: 'lines', line: { color: COL[r.k], width: 1.6 } })),
    lay({ shapes: [hline(90, K.navy, 'dash')], xaxis: yearAx(1, { range: padX(PT) }), yaxis: AX(`Local coverage, ${w} days (%)`) }));
  out('lo-out', T.local(w, R.map(r => `${low(r.k)} ${nf(r.min, 1)}%`).join(', '), R.map(r => `${low(r.k)} ${nf(r.max, 1)}%`).join(', ')));
}
const RNAMES = ['Split conformal', 'Rolling window', 'ACI', 'Quantile tracking', 'Conformal PID', 'EnbPI'];
function regime(k) {               // terciles of the mean absolute error of the previous k days, known at the issue
  const ds = new Float64Array(NP); for (let d = 0; d < NP; d++) { let s = 0; for (let h = 0; h < 24; h++) s += PS[h][d]; ds[d] = s / 24; }
  const vol = []; for (let d = N0; d < NP; d++) { let s = 0; for (let i = d - k; i < d; i++) s += ds[i]; vol.push(s / k); }
  const cut = [quantile(vol, 1 / 3), quantile(vol, 2 / 3)], reg = vol.map(v => (v < cut[0] ? 0 : v < cut[1] ? 1 : 2));
  return { cut, cov: RNAMES.map(nm => [0, 1, 2].map(r => evalM(priceM(nm), d => reg[d] === r).cover)) };
}
function drawRegime() {
  const k = +$('rg-k').value, r = regime(k), x = ['Calm third', 'Middle third', 'Volatile third'];
  $('rg-k-v').textContent = k;
  plot('rg-c', RNAMES.map((nm, i) => ({ type: 'bar', x, y: r.cov[i].map(v => 100 * v), name: nm, marker: { color: COL[nm] }, hovertemplate: nm + ': %{y:.1f}%<extra></extra>' })),
    lay({ barmode: 'group', bargap: 0.22, shapes: [hline(90, K.navy, 'dash')], yaxis: AX('Coverage (%)', { range: [0, 105] }) }));
  out('rg-out', T.regime(k, nf(r.cut[0], 1), nf(r.cut[1], 1), RNAMES.map((nm, i) => ({ k: nm, c: r.cov[i].map(p1) }))));
}

// ---------------------------------------------------------------- 14. the Romanian load: scores of day d-1 not yet known
const LD = D.load, LS = cols(LD.S, LD.n, 24), M0 = LD.m0, loadStore = {};
function loadRun(W) {
  return memo(loadStore, W, () => {
    const Q = { 'Split conformal': LS.map(s => onlineCP(s, AL, 'static', M0, { delay: 1 }).q),
      'Rolling window': LS.map(s => onlineCP(s, AL, 'rolling', M0, { window: W, delay: 1 }).q),
      'Weighted': memo(loadStore, 'w', () => LS.map(s => weightedCP(s, AL, M0, P.rho, 1))),
      'ACI': LS.map(s => onlineCP(s, AL, 'aci', M0, { window: W, delay: 1 }).q),
      'Quantile tracking': LS.map(s => onlineCP(s, AL, 'qt', M0, { delay: 1 }).q) };
    const names = Object.keys(Q), n = LD.n - M0, R = { names, n, m: {} };
    names.forEach(k => { const M = summary(LS, Q[k], M0); R.m[k] = Object.assign(evalM(M), { hour: M.hit.map(h => sum(h) / n) }); });
    // one threshold for the 24 hours: the scores of the W days before day t - 1, all hours pooled
    const win = new SortedWin(24 * LD.n), ph = new Float64Array(24); let b = 0, e = 0, wsum = 0;
    for (let t = M0; t < LD.n; t++) {
      while (e < t - 1) { for (let h = 0; h < 24; h++) win.add(LS[h][e]); e++; }
      while (b < Math.max(0, t - 1 - W)) { for (let h = 0; h < 24; h++) win.del(LS[h][b]); b++; }
      const q = win.cq(AL); wsum += 2 * q;
      for (let h = 0; h < 24; h++) ph[h] += LS[h][t] <= q;
    }
    R.pooled = { hour: Array.from(ph, v => v / n), cover: sum(ph) / (24 * n), width: wsum / n };
    return R;
  });
}
function drawLoad() {
  const W = +$('cl-w').value, R = loadRun(W), c = R.names.map(k => 100 * R.m[k].cover), hr = range(0, 23, 1);
  plot('cl-a', [{ type: 'bar', orientation: 'h', y: R.names, x: c, marker: { color: R.names.map(k => COL[k]) }, hovertemplate: '%{y}: %{x:.1f}%<extra></extra>' },
    barText(R.names, c.map(v => Math.max(v, 90) + 0.6), R.names.map((k, i) => `${nf(c[i], 1)}%, ${nf(R.m[k].width, 0)} MW`))],
  lay({ showlegend: false, margin: { l: 120, r: 14, t: 14, b: 44 }, shapes: [vref(90)],
    xaxis: AX('Coverage (%) and mean width', { range: [70, 116], tickvals: [70, 80, 90, 100] }), yaxis: AX('', { autorange: 'reversed' }) }));
  const per = R.m['Rolling window'].hour, po = R.pooled.hour;
  plot('cl-b', [{ x: hr, y: po.map(v => 100 * v), name: 'One threshold for all hours', mode: 'lines+markers', marker: { size: 5 }, line: { color: K.red, width: 1.7 } },
    { x: hr, y: per.map(v => 100 * v), name: 'One threshold per hour', mode: 'lines+markers', marker: { size: 5 }, line: { color: K.amber, width: 1.7 } }],
  lay({ shapes: [hline(90, K.navy, 'dash')], xaxis: AX('Hour of the forecast day', { tickvals: HT }), yaxis: AX('Coverage (%)') }));
  const kmin = po.indexOf(Math.min(...po)), kmax = po.indexOf(Math.max(...po));
  out('cl-out', T.load(W, R.n, R.names.map((k, i) => `${low(k)} ${nf(c[i], 1)}% and ${nf(R.m[k].width, 0)} MW`).join(', '),
    { pc: p1(R.pooled.cover), pmin: p1(po[kmin]), hmin: hh(kmin), pmax: p1(po[kmax]), hmax: hh(kmax), h0: p1(Math.min(...per)), h1: p1(Math.max(...per)) }));
}

// ---------------------------------------------------------------- 15-16. conformalised quantiles of foundation models
const FM = D.fm, FMD = dates(FM.first, FM.n), FA = FM.alpha, fmStore = {};
const FMS = {}; FM.names.forEach(k => { FMS[k] = cols(FM.S[k], FM.n, 24); });
function fmRun(W) {                // rolling CQR and ACI with a calibration window of W days; evaluation from day FM.cal
  return memo(fmStore, W, () => {
    const R = {}, ev = d => d >= FM.cal, after = d => d >= FM.cal && FMD[d] >= FM.after;
    FM.names.forEach(k => {
      const S = FMS[k], Wd = FM.W[k], raw = k in FM.W;
      const Q = { cqr: S.map(s => onlineCP(s, FA, 'rolling', FM.cal, { window: W, delay: 1 }).q), aci: S.map(s => onlineCP(s, FA, 'aci', FM.cal, { window: W, delay: 1 }).q) };
      const ev1 = (keep, q) => { let c = 0, is = 0, nfin = 0, n = 0, qs = 0, w = 0;
        for (let d = 0; d < FM.n; d++) if (keep(d)) for (let h = 0; h < 24; h++) {
          const s = S[h][d], t = q ? q[h][d] : 0, wd = raw ? Wd[d * 24 + h] : 0; n++; c += s <= t; qs += t; w += wd;
          if (Number.isFinite(t)) { nfin++; is += wd + 2 * t + 2 / FA * Math.max(s - t, 0); }
        } return { cover: c / n, is: is / nfin, q: qs / n, w: w / n + 2 * qs / n, n: n / 24 }; };
      const hour = q => S.map((s, h) => { let c = 0, n = 0; for (let d = FM.cal; d < FM.n; d++) { n++; c += s[d] <= (q ? q[h][d] : 0); } return c / n; });
      R[k] = { raw, all: { raw: raw ? ev1(ev, null) : null, cqr: ev1(ev, Q.cqr), aci: ev1(ev, Q.aci) },
        after: { raw: raw ? ev1(after, null) : null, cqr: ev1(after, Q.cqr), aci: ev1(after, Q.aci) }, hraw: raw ? hour(null) : null, hcqr: hour(Q.cqr) };
    });
    return R;
  });
}
function drawFmHour() {
  const W = +$('fh-w').value, R = fmRun(W), names = FM.names.slice(0, 4), hr = range(0, 23, 1);
  [['fh-a', 'hraw', 'Raw quantiles'], ['fh-b', 'hcqr', 'After conformal calibration']].forEach(([id, key, t], i) =>
    plot(id, names.map(k => ({ x: hr, y: R[k][key].map(v => 100 * v), name: k, mode: 'lines+markers', marker: { size: 5 }, line: { color: FM_COL[k], width: 1.7 } })),
      lay({ title: ttl(t), margin: { l: 50, r: 8, t: 28, b: 44 }, shapes: [hline(80, K.navy, 'dash')],
        xaxis: AX('Hour of the forecast day', { tickvals: HT }), yaxis: AX(i ? '' : 'Coverage (%)', { range: [15, 100] }) })));
  out('fh-out', T.fmHour(W, R[names[0]].all.cqr.n, names.map(k => `${k} ${p1(R[k].all.raw.cover)}`).join(', '),
    names.map(k => ({ k, r3: p1(R[k].hraw[3]), r12: p1(R[k].hraw[12]), c3: p1(R[k].hcqr[3]), c12: p1(R[k].hcqr[12]) }))));
}
function drawFmCover() {
  const W = +$('fc-w').value, meth = $('fc-m').value, per = $('fc-p').value, R = fmRun(W), names = FM.names, colr = names.map(k => FM_COL[k]);
  const v = (k, key, f) => (R[k][per][key] ? f(R[k][per][key]) : null);
  const bars = (f, fmt, ref, pad) => [{ type: 'bar', orientation: 'h', y: names, x: names.map(k => v(k, 'raw', f)), name: 'Raw quantiles (light shade)', marker: { color: colr.map(c => rgba(c, 0.45)) }, hovertemplate: '%{x:.1f}<extra>raw</extra>' },
    { type: 'bar', orientation: 'h', y: names, x: names.map(k => v(k, meth, f)), name: 'After conformal calibration (full shade)', marker: { color: colr }, hovertemplate: '%{x:.1f}<extra>calibrated</extra>' },
    barText(names, names.map(k => Math.max(v(k, 'raw', f) || 0, v(k, meth, f), ref) + pad), names.map(k => (R[k].raw ? fmt(v(k, 'raw', f)) + ' to ' : '') + fmt(v(k, meth, f))))];
  plot('fc-a', bars(e => 100 * e.cover, x => nf(x, 1) + '%', 80, 1), lay({ barmode: 'group', margin: { l: 135, r: 14, t: 14, b: 44 },
    shapes: [vref(80)],
    xaxis: AX('Coverage of the 80% interval (%)', { range: [40, 124], tickvals: [40, 60, 80, 100] }), yaxis: AX('', { autorange: 'reversed' }) }));
  const mx = Math.max(...names.map(k => Math.max(v(k, 'raw', e => e.is) || 0, v(k, meth, e => e.is))));
  plot('fc-b', bars(e => e.is, x => nf(x, 0), 0, 0.015 * mx), lay({ barmode: 'group', xaxis: AX('Interval score (MW)', { range: [0, 1.6 * mx] }), yaxis: AX('', { autorange: 'reversed', showticklabels: false }) }));
  out('fc-out', T.fmCover(W, meth === 'cqr' ? 'rolling CQR' : 'ACI', R[names[0]][per][meth].n, per === 'after' ? dfmt(FM.after) : null,
    names.map(k => ({ k, raw: R[k].raw ? p1(R[k][per].raw.cover) : null, cal: p1(R[k][per][meth].cover), israw: R[k].raw ? nf(R[k][per].raw.is, 0) : null,
      iscal: nf(R[k][per][meth].is, 0), q: nf(R[k][per].cqr.q, 0) }))));
}

// ---------------------------------------------------------------- 17. monthly coverage of ACI on the prices
function mini(g) {
  const M = priceM('ACI', g), mo = {}, e = evalM(M);
  for (let d = 0; d < NT; d++) { const m = PT[d].slice(0, 7), v = mo[m] || (mo[m] = [0, 0]); v[0] += M.hits[d]; v[1] += 24; }
  const months = Object.keys(mo).sort(), c = months.map(m => mo[m][0] / mo[m][1]), k = c.indexOf(Math.min(...c));
  return { months, c, long: e.cover, ninf: e.ninf, min: c[k], minName: months[k], max: Math.max(...c), b85: c.filter(v => v < 0.85).length, b80: c.filter(v => v < 0.8).length,
    bound: (1 - AL + g) / (NT * g), bound30: (1 - AL + g) / (30 * g) };
}
function drawMini() {
  const g = +$('mi-g').value, r = mini(g);
  plot('mi-c', [{ type: 'bar', x: r.months.map(m => m + '-15'), y: r.c.map(v => 100 * v), width: 24 * 864e5, name: 'ACI, monthly coverage', marker: { color: K.blue }, hovertemplate: '%{x|%B %Y}: %{y:.1f}%<extra></extra>' },
    { x: [PT[0], PT[NT - 1]], y: [90, 90], mode: 'lines', name: 'Nominal 90%', line: { color: K.navy, width: 1.2, dash: 'dash' }, hoverinfo: 'skip' }],
  lay({ xaxis: yearAx(1, { range: padX(PT) }), yaxis: AX('Coverage (%)', { range: [Math.min(60, 10 * Math.floor(10 * r.min)) - 2, 100] }) }));
  out('mi-out', T.mini(g, big(NT), { long: p1(r.long), bound: nf(r.bound, 3), min: p1(r.min), minName: mfmt(r.minName), max: p1(r.max), n: r.months.length, b85: r.b85, b80: r.b80,
    b30: nf(r.bound30, 1), ninf: big(r.ninf) }));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const Pl = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const G8 = [0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1], G7 = [0, 0.001, 0.002, 0.005, 0.01, 0.02, 0.03];
  on(['sp-n'], drawSplit); Pl('sp-play', 'sp-n', [28, 56, 91, 182, 273, 364], 1100);
  on(['dr-y'], drawDrift); Pl('dr-play', 'dr-y', [2020, 2021, 2022, 2023, 2024], 1500);
  on(['sy-h', 'sy-q'], drawScoresYear); Pl('sy-play', 'sy-h', range(-1, 23, 1), 700);
  on(['we-r'], drawWeighted); Pl('we-play', 'we-r', [0.85, 0.95, 0.98, 0.99, 0.995, 0.999], 1800);
  on(['en-l', 'en-t'], drawEnbpi); Pl('en-play', 'en-l', [0, 1, 2, 3, 4], 1100);
  on(['el-w'], drawEnbpiLocal); Pl('el-play', 'el-w', [7, 14, 21, 30, 45, 60], 1100);
  on(['ac-g'], drawAci); Pl('ac-play', 'ac-g', G7, 1300);
  on(['aa-g'], drawAciAlpha); Pl('aa-play', 'aa-g', G7, 1300);
  on(['ga-g', 'ga-h'], drawGamma); Pl('ga-play', 'ga-g', G8, 1500);
  on(['pi-h', 'pi-e'], drawPid); Pl('pi-play', 'pi-e', [0.01, 0.02, 0.05, 0.1, 0.2], 1300);
  on(['cp-y'], drawComparePrice); Pl('cp-play', 'cp-y', [0].concat(TYEARS), 1400);
  on(['gd-w'], drawDeDrift); Pl('gd-play', 'gd-w', [30, 60, 90, 120, 180], 1200);
  on(['gc-y'], drawDeCompare); Pl('gc-play', 'gc-y', [0, 2021, 2022, 2023, 2024, 2025, 2026], 1400);
  on(['gl-w'], drawDeLocal); Pl('gl-play', 'gl-w', [30, 60, 90, 120, 180], 1200);
  on(['lo-w'], drawLocal); Pl('lo-play', 'lo-w', [30, 60, 90, 120, 180], 1200);
  on(['rg-k'], drawRegime); Pl('rg-play', 'rg-k', [1, 3, 7, 14, 28], 1300);
  on(['cl-w'], drawLoad); Pl('cl-play', 'cl-w', [28, 56, 91, 182, 364], 1500);
  on(['fh-w'], drawFmHour); Pl('fh-play', 'fh-w', [7, 14, 28, 56, 91, 182], 1400);
  on(['fc-w', 'fc-m', 'fc-p'], drawFmCover); Pl('fc-play', 'fc-w', [7, 14, 28, 56, 91, 182], 1400);
  on(['mi-g'], drawMini); Pl('mi-play', 'mi-g', G8, 1400);
  [drawSplit, drawDrift, drawScoresYear, drawWeighted, drawEnbpi, drawEnbpiLocal, drawAci, drawAciAlpha, drawGamma, drawPid, drawComparePrice, drawLocal,
    drawRegime, drawDeDrift, drawDeCompare, drawDeLocal, drawLoad, drawFmHour, drawFmCover, drawMini].forEach(f => f());
  // the pinned side menu narrows <main> without a window resize: redraw the charts at the new width
  const main = document.querySelector('main');
  if (main && typeof ResizeObserver !== 'undefined') {
    let w = main.clientWidth, tm = null;
    new ResizeObserver(() => { if (Math.abs(main.clientWidth - w) < 2) return; w = main.clientWidth; clearTimeout(tm);
      tm = setTimeout(() => document.querySelectorAll('.chart.js-plotly-plot').forEach(c => Plotly.Plots.resize(c)), 150); }).observe(main);
  }
}
window.CH5 = { deDrift, deCompare, deLocal, cq, onlineCP, weightedCP, aciGC, rollCentre, split, drift, scoresYear, weighted, enbpi, enbpiLocal, aciRun, gammaRun, pidRun, comparePrice, localRun,
  regime, loadRun, fmRun, mini, priceQ, priceM, evalM, byYear };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('split')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
