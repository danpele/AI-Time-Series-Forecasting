// Chapter 12 interactive page (large language models for time series): one block per data chart of the lecture. The
// forecasts, decisions and training results come from interactive/ch12_data.js (Quantlets/Ch_12/export_interactive.py,
// from the cached runs of the chapter's code); relative MASE and WQL, geometric means over series, Diebold–Mariano
// tests with the HLN correction, log–log slopes, MAE by group of days and the planner's accuracy are computed in the
// browser. A block is drawn only when its block exists on the page.
(function () {
'use strict';
const { mean, sum, nf, $, AX: AX0, layout, plot, out, Player, range } = window.AITSI;
const D = window.CH12_DATA, T = window.CH12_TEXT;
const AX = (t, e) => AX0(t, Object.assign({ zeroline: false }, e));

// ---------------------------------------------------------------- colours and names of generate_all_charts.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44', light: '#7EA6E0', dark: '#7A0000' };
const COL = { snaive: K.amber, ets: K.green, theta: K.teal, arima: K.purple, comb: K.orange, c2: K.blue, chronos2: K.light,
  q17: K.crimson, q4: K.red, q8: K.dark };
const CTX_COL = { snaive: K.amber, U2: K.light, U8: K.blue, F2: K.teal, F8: K.green, P8: K.purple, R8: K.orange, notext: K.crimson,
  text: K.red, C3U: K.light, C3T: K.teal };
const OFA_COL = { ori: K.red, removeLLM: K.green, llm2attn: K.blue, llm2trsf: K.purple };
const AG_COL = { snaive: K.amber, ets: K.green, theta: K.teal, chronos2: K.blue };
const SER_COL = [K.blue, K.red, K.green, K.amber, K.purple, K.teal, K.orange];
const LEG = { orientation: 'h', x: 0, xanchor: 'left', y: -0.3, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 }, traceorder: 'normal' };
const lay = extra => layout(Object.assign({ legend: LEG, margin: { l: 60, r: 14, t: 26, b: 44 } }, extra));
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const dfmt = s => { const [y, m, d] = s.slice(0, 10).split('-'); return `${+d} ${MON[+m - 1]} ${y}`; };
const addMin = (s, k) => new Date(Date.parse(s.replace(' ', 'T').slice(0, 19) + 'Z') + k * 6e4).toISOString().slice(0, 19).replace('T', ' ');
const gmean = a => Math.exp(mean(a.map(Math.log)));
const p3 = p => !Number.isFinite(p) ? 'no test (identical forecasts)' : p < 0.001 ? 'p < 0.001' : `p = ${nf(p, 3)}`;
const has = id => typeof document !== 'undefined' && document.getElementById && !!document.getElementById(id);
const big = v => Math.round(v).toLocaleString('en');
const dash = (c, d, w = 1.3) => ({ color: c, width: w, dash: d });
const legLine = (name, line) => ({ x: [null], y: [null], mode: 'lines', name, line, hoverinfo: 'skip' });
const legBox = (name, color, opacity = 1) => ({ x: [null], y: [null], type: 'bar', name, marker: { color, opacity }, hoverinfo: 'skip' });
const narrowOf = id => ($(id).clientWidth || 800) < 560;
const secTxt = s => s < 0.1 ? `${nf(1000 * s, 1)} ms` : s < 100 ? `${nf(s, 2)} s` : `${big(s)} s`;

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
  return { T: n, dbar: m, hln, p: v > 0 ? 2 * tsf(Math.abs(hln), n - 1) : NaN };
}
const minus = (a, b) => a.map((v, i) => (v === null || b[i] === null) ? null : v - b[i]);
const dmTxt = r => Number.isFinite(r.p) ? `t = ${nf(r.hln, 2)}, ${p3(r.p)}` : p3(r.p);
function olsSlope(x, y) { const mx = mean(x), my = mean(y); let a = 0, b = 0; x.forEach((v, i) => { a += (v - mx) * (y[i] - my); b += (v - mx) ** 2; }); return { b: a / b, a: my - a / b * mx }; }

// two horizontal bar panels sharing the model axis (one above the other on phones)
function twoBars(id, rows, panels, colOf, legend) {
  const tr = [], L = { annotations: [], shapes: [] }, narrow = narrowOf(id);
  panels.forEach((P, j) => {
    const x = rows.map(P.f), a = j ? '2' : '', ya = narrow && j ? 'y2' : 'y';
    tr.push({ type: 'bar', orientation: 'h', x, y: rows.map(P.lab), xaxis: 'x' + a, yaxis: ya, marker: { color: rows.map(colOf) }, text: x.map(z => nf(z, P.d)),
      textposition: 'inside', insidetextanchor: 'end', textfont: { color: '#FFFFFF', size: 11 }, cliponaxis: false, showlegend: false, hovertemplate: `%{y}: %{x:.${P.d}f}<extra></extra>` });
    L['xaxis' + a] = AX(P.title, { domain: narrow ? [0, 1] : j ? [0.55, 1] : [0, 0.45], range: [0, 1.1 * Math.max(...x, P.ref || 0)], anchor: ya });
    L.annotations.push({ text: P.head, xref: `x${a} domain`, yref: 'paper', x: 0.5, y: narrow ? (j ? 0.45 : 1.04) : 1.06, showarrow: false, font: { size: 12, color: K.navy } });
    if (P.ref) L.shapes.push({ type: 'line', xref: 'x' + a, yref: narrow ? (j ? 'y2 domain' : 'y domain') : 'paper', x0: P.ref, x1: P.ref, y0: 0, y1: 1, layer: 'below', line: dash(K.navy, 'dash', 1) });
  });
  L.yaxis = AX('', { autorange: 'reversed', tickfont: { size: 10, color: K.navy } });
  if (narrow) {
    L.yaxis.domain = [0.6, 1];
    L.yaxis2 = AX('', { autorange: 'reversed', tickfont: { size: 10, color: K.navy }, domain: [0, 0.4] });
    L.height = 600;
    $(id).style.height = '600px';
  }
  plot(id, tr.concat(legend || []), lay(Object.assign(L, { margin: { l: 10, r: 40, t: 26, b: 44 }, legend: Object.assign({}, LEG, { y: narrow ? -0.12 : -0.2 }) })));
}

// ================================================================ LLMTIME ON THE SEVEN SERIES
const LT = D.lt, SER = LT.series, NM = LT.names, SH = LT.short, LLMK = ['q17', 'q4', 'q8'];
const subsetOf = v => v === 'all' ? SER : [v];
const subsetName = v => v === 'all' ? 'geometric mean over the seven series' : SH[v];
const maseOf = (k, s) => mean(LT.mo[s][k]);
const rel1 = (k, s, m) => m === 'mase' ? maseOf(k, s) / maseOf('snaive', s) : LT.wql[s][k] / LT.wql[s].snaive;
const rel = (k, ss, m) => gmean(ss.map(s => rel1(k, s, m)));
const secsOf = (k, ss) => mean(ss.map(s => LT.secs[s][k]));
const LT_SHOW = ['comb', 'ets', 'chronos2', 'c2', 'q17', 'q4', 'q8'];
const avail = (ks, ss) => ks.filter(k => ss.every(s => LT.mo[s][k]));        // models with forecasts on every series of the subset
function ltDm(s, a, b) { return dmTest(minus(LT.mo[s][a], LT.mo[s][b]), LT.lag[s]); }
function ltCounts() {
  const r = { better: 0, sigWorse: 0, sigBetter: 0, betterEts: 0, betterSn: 0 };
  SER.forEach(s => { const t = ltDm(s, 'q8', 'c2');
    if (maseOf('q8', s) < maseOf('c2', s)) r.better++;
    if (t.p < 0.05 && t.hln > 0) r.sigWorse++;
    if (t.p < 0.05 && t.hln < 0) r.sigBetter++;
    if (maseOf('q8', s) < maseOf('ets', s)) r.betterEts++;
    if (maseOf('q8', s) < maseOf('snaive', s)) r.betterSn++; });
  return r;
}
function drawScores() {
  const v = $('ls-s').value, ss = subsetOf(v), show = avail(LT_SHOW, ss);
  twoBars('ls-c', show, [['mase', 'MASE'], ['wql', 'WQL']].map(([m, lab]) => ({ f: k => rel(k, ss, m), lab: k => NM[k], d: 3, ref: 1,
    title: v === 'all' ? 'Geometric mean over 7 series' : SH[v], head: `Relative ${lab} (seasonal naive = 1)` })), k => COL[k]);
  const list = show.map(k => `${NM[k]} ${nf(rel(k, ss, 'mase'), 3)} / ${nf(rel(k, ss, 'wql'), 3)}`).join(', ');
  if (v === 'all') { const c = ltCounts(); out('ls-out', T.scoresAll(list, c, SER.length)); return; }
  out('ls-out', T.scoresOne(SH[v], list, LT.n_orig[v], LT.lag[v] - 1, dmTxt(ltDm(v, 'q8', 'c2')), dmTxt(ltDm(v, 'q8', 'ets')), dmTxt(ltDm(v, 'q8', 'snaive')),
    nf(maseOf('q8', v), 3), nf(maseOf('c2', v), 3)));
}

// ================================================================ ONE LLMTIME FORECAST OF THE ROMANIAN LOAD
const EX = D.ex, NEX = EX.t.length;
function exAt(k, o) {
  const M = EX.m[k], y = EX.Y[o], md = M.q[1][o], c2 = EX.c2[o], sc = EX.sc[o];
  const mae = a => mean(y.map((v, i) => Math.abs(v - a[i])));
  const inb = y.filter((v, i) => v >= M.q[0][o][i] && v <= M.q[2][o][i]).length;
  return { y, md, c2, mLT: mae(md) / sc, mC2: mae(c2) / sc, inb, nctx: M.n_ctx[o], ntok: M.n_tok[o] };
}
function drawExample() {
  const k = $('le-k').value, o = +$('le-o').value, M = EX.m[k], R = exAt(k, o), t0 = EX.t[o];
  $('le-o-v').textContent = `${o + 1} of ${NEX}, ${dfmt(t0)}`;
  const xh = range(-72, -1, 1).map(i => addMin(t0, 60 * i)), xf = range(0, 23, 1).map(i => addMin(t0, 60 * i));
  const tr = [{ x: xh, y: EX.hist[o], mode: 'lines', name: 'History (last 72 hours shown)', line: { color: K.blue, width: 1.4 } },
    { x: xf, y: M.q[2][o], mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' },
    { x: xf, y: M.q[0][o], mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: 'rgba(205,0,0,0.3)', name: 'LLMTime 10%–90%' }];
  M.S[o].forEach((p, j) => tr.push({ x: xf, y: p, mode: 'lines', line: { color: K.orange, width: 0.8 }, opacity: 0.9, name: `LLMTime samples (5 of ${M.n_samp})`,
    showlegend: j === 0, legendgroup: 'samp', hovertemplate: `Sample ${j + 1}: %{y:,.0f} MW<extra></extra>` }));
  tr.push({ x: xf, y: R.y, mode: 'lines', name: 'Realised load', line: { color: K.navy, width: 1.8 } },
    { x: xf, y: R.md, mode: 'lines', name: `LLMTime median (${LT.llm[k].replace('-Base', '')})`, line: { color: K.red, width: 1.8 } },
    { x: xf, y: R.c2, mode: 'lines', name: 'Chronos-2 median, same history', line: { color: K.green, width: 1.6, dash: 'dash' } });
  plot('le-c', tr, lay({ xaxis: AX('', { tickformat: narrowOf('le-c') ? '%d %b<br>%Y' : '%d %b %Y', dtick: 86400000, tickangle: 0 }), yaxis: AX('MW'), legend: Object.assign({}, LEG, { y: narrowOf('le-c') ? -0.24 : -0.16 }),
    margin: { l: 60, r: 14, t: 16, b: 40 } }));
  out('le-out', T.example(LT.llm[k], o + 1, NEX, dfmt(t0), o === EX.i0, nf(R.mLT, 3), nf(R.mC2, 3), R.inb, big(R.nctx), big(R.ntok)));
}

// ================================================================ SIZE OF THE LANGUAGE MODEL
function sizeFit(ss, m) {
  const ks = avail(LLMK, ss), x = ks.map(k => Math.log10(LT.size[k])), y = ks.map(k => Math.log10(rel(k, ss, m)));
  const f = olsSlope(x, y); return { b: f.b, fac: 10 ** f.b, n: ks.length };
}
function drawSize() {
  const m = $('lz-m').value, v = $('lz-s').value, ss = subsetOf(v), M = m.toUpperCase(), ks = avail(LLMK, ss), xs = ks.map(k => LT.size[k]), xa = LLMK.map(k => LT.size[k]);
  const tr = [{ x: xs, y: ks.map(k => rel(k, ss, m)), mode: 'lines+markers', name: 'LLMTime (Qwen3 base)', line: { color: K.red, width: 2 }, marker: { size: 8, color: K.red },
    text: ks.map(k => LT.llm[k]), hovertemplate: `%{text}: relative ${M} %{y:.3f}<extra></extra>` }];
  const c2 = rel('c2', ss, m), ets = rel('ets', ss, m);
  tr.push({ x: [xa[0], xa[2]], y: [c2, c2], mode: 'lines', name: 'Chronos-2, same history', line: dash(K.blue, 'dash', 1.4), hovertemplate: `Chronos-2: ${nf(c2, 3)}<extra></extra>` },
    { x: [xa[0], xa[2]], y: [ets, ets], mode: 'lines', name: 'AutoETS', line: dash(K.green, 'dot', 1.6), hovertemplate: `AutoETS: ${nf(ets, 3)}<extra></extra>` });
  const nllS = SER.filter(s => LLMK.every(k => LT.nll[s][k] !== undefined));
  SER.forEach((s, i) => {
    if (!nllS.includes(s)) return;
    const on = v === 'all' || v === s;
    tr.push({ x: xa, y: LLMK.map(k => LT.nll[s][k] - LT.nll[s].q17), mode: 'lines+markers', name: SH[s], xaxis: 'x2', yaxis: 'y2',
      line: { color: SER_COL[i], width: on ? 1.8 : 1 }, marker: { size: on ? 6 : 4, color: SER_COL[i] }, opacity: on ? 1 : 0.3,
      hovertemplate: `${SH[s]}, %{x:.2f} billion: %{y:.3f}<extra></extra>` });
  });
  const narrow = narrowOf('lz-c'), tv = { type: 'log', tickvals: xa, ticktext: xa.map(x => nf(x, 1)) };
  const L = { xaxis: AX('Parameters (billions, log scale)', Object.assign({ domain: narrow ? [0, 1] : [0, 0.44], anchor: 'y' }, tv)),
    yaxis: AX(`Relative ${M}`, { domain: narrow ? [0.6, 1] : [0, 1] }),
    xaxis2: AX('Parameters (billions, log scale)', Object.assign({ domain: narrow ? [0, 1] : [0.58, 1], anchor: 'y2' }, tv)),
    yaxis2: AX('NLL per value minus NLL of 1.7B', { domain: narrow ? [0, 0.4] : [0, 1], anchor: 'x2' }),
    shapes: [{ type: 'line', xref: 'x2', yref: 'y2', x0: xa[0], x1: xa[2], y0: 0, y1: 0, line: dash(K.navy, 'solid', 0.8) }],
    legend: Object.assign({}, LEG, { y: narrow ? -0.12 : -0.24 }), margin: { l: 60, r: 14, t: 16, b: 44 } };
  if (narrow) { L.height = 640; $('lz-c').style.height = '640px'; }
  plot('lz-c', tr, lay(L));
  const f = sizeFit(ss, m);
  out('lz-out', T.size(subsetName(v), M, ks.map(k => `${LT.llm[k]} ${nf(rel(k, ss, m), 3)}`).join(', '), nf(c2, 3), nf(ets, 3), nf(f.b, 3), nf(f.fac, 3), f.n,
    nllS.map(s => `${SH[s]} ${nf(LT.nll[s].q8 - LT.nll[s].q17, 3)}`).join(', '), SER.filter(s => !nllS.includes(s)).map(s => SH[s]).join(', ')));
}

// ================================================================ TIME PER FORECAST
const COST_K = ['snaive', 'ets', 'theta', 'arima', 'c2', 'q17', 'q4', 'q8'];
function drawCost() {
  const m = $('lc-m').value, v = $('lc-s').value, ss = subsetOf(v), M = m.toUpperCase(), CK = avail(COST_K, ss);
  const tr = CK.map(k => ({ x: [secsOf(k, ss)], y: [rel(k, ss, m)], mode: 'markers', name: NM[k], marker: { size: 11, color: COL[k] },
    hovertemplate: `${NM[k]}: %{x:.3g} s per forecast, relative ${M} %{y:.3f}<extra></extra>` }));
  plot('lc-c', tr, lay({ xaxis: AX('Seconds per forecast (one laptop, log scale)', { type: 'log', exponentformat: 'power' }),
    yaxis: AX(`Relative ${M}, ${v === 'all' ? 'geometric mean' : SH[v]}`), legend: Object.assign({}, LEG, { y: narrowOf('lc-c') ? -0.3 : -0.24 }),
    height: narrowOf('lc-c') ? 520 : undefined }));
  if (narrowOf('lc-c')) $('lc-c').style.height = '520px';
  const best = CK.slice().sort((a, b) => rel(a, ss, m) - rel(b, ss, m))[0];
  out('lc-out', T.cost(subsetName(v), CK.map(k => `${NM[k]} ${secTxt(secsOf(k, ss))}`).join(', '), nf(secsOf('q8', ss) / secsOf('c2', ss), 0),
    CK.includes('q17') ? nf(secsOf('q8', ss) / secsOf('q17', ss), 1) : null, M, NM[best], nf(rel(best, ss, m), 3)));
}

// ================================================================ ONE FITS ALL AND THE ABLATIONS ON ETTh1
const OF = D.ofa, OFM = OF.methods, OFH = OF.H, OFR = OF.R;
const runOf = (m, H) => OFR[`${m}_${H}`];
const nRuns = Object.keys(OFR).length;
const sdOf = a => a.length > 1 ? Math.sqrt(sum(a.map(x => (x - mean(a)) ** 2)) / (a.length - 1)) : 0;
function ofaVal(m, H, met, seed) {
  const R = runOf(m, H); if (!R) return null;
  if (seed === 'mean') return mean(R[met]);
  const i = R.seed.indexOf(seed); return i < 0 ? null : R[met][i];
}
const ofaSeeds = () => { const s = new Set(); Object.values(OFR).forEach(R => R.seed.forEach(x => s.add(x))); return [...s].sort(); };
function drawOfaMse() {
  const met = $('om-m').value, Hs = $('om-h').value, seed = $('om-seed').value, MET = met.toUpperCase(), tr = [];
  const xl = OFH.map(H => `H = ${H}`);
  OFM.forEach(m => {
    const y = OFH.map(H => ofaVal(m, H, met, seed));
    if (y.every(v => v === null)) return;
    tr.push({ type: 'bar', x: xl, y, name: OF.names[m], marker: { color: OFA_COL[m], opacity: OFH.map(H => +Hs === H ? 1 : 0.55) },
      error_y: seed === 'mean' ? { type: 'data', array: OFH.map(H => runOf(m, H) ? sdOf(runOf(m, H)[met]) : 0), color: K.navy, thickness: 0.8, width: 2 } : undefined,
      hovertemplate: `${OF.names[m]}, %{x}: %{y:.3f}<extra></extra>` });
  });
  [['dlinear', 'diamond', K.amber], ['patchtst', 'square', K.teal]].forEach(([k, sym, c]) => {
    const R = OF.ref[k] && OF.ref[k][met]; if (!R) return;
    tr.push({ x: xl, y: OFH.map(H => R[String(H)]), mode: 'markers', name: OF.ref_names[k], marker: { symbol: sym, size: 10, color: c },
      hovertemplate: `${OF.ref_names[k]}, %{x}: %{y:.3f}<extra></extra>` });
  });
  const ys = tr.flatMap(t => t.y).filter(v => v !== null && v !== undefined);
  plot('om-c', tr, lay({ barmode: 'group', xaxis: AX(''), yaxis: AX(`Test ${MET} (standardised data)`, { range: [0.9 * Math.min(...ys), 1.05 * Math.max(...ys)] }),
    legend: Object.assign({}, LEG, { y: -0.16 }), margin: { l: 60, r: 14, t: 16, b: 40 } }));
  const H = +Hs, refs = ['dlinear', 'patchtst'].filter(k => OF.ref[k] && OF.ref[k][met]).map(k => `${OF.ref_names[k]} ${nf(OF.ref[k][met][String(H)], 3)}`).join(', ');
  if (!nRuns) { out('om-out', T.ofaPending(MET, H, refs)); return; }
  const rows = OFM.filter(m => runOf(m, H)).map(m => { const R = runOf(m, H);
    return `${OF.names[m]} ${nf(ofaVal(m, H, met, seed), 3)}` + (seed === 'mean' ? (R[met].length > 1 ? ` (${R[met].length} seeds, standard deviation ${nf(sdOf(R[met]), 3)})` : ' (1 seed)') : ''); });
  const done = OFH.filter(h => OFM.every(m => runOf(m, h)));
  let nb = 0; done.forEach(h => OFM.slice(1).forEach(m => { if (mean(runOf(m, h).mse) < mean(runOf('ori', h).mse)) nb++; }));
  out('om-out', T.ofaMse(MET, H, seed === 'mean' ? 'mean over seeds' : `seed ${seed}`, rows.length ? rows.join(', ') : null, refs, done.length, nb, 3 * done.length,
    OFH.filter(h => !OFM.every(m => runOf(m, h))).length));
}
function drawOfaCost() {
  const H = +$('oc-h').value, ks = OFM.filter(m => runOf(m, H)), narrow = narrowOf('oc-c');
  if (!ks.length) {
    plot('oc-c', [], lay({ xaxis: AX('', { visible: false }), yaxis: AX('', { visible: false }), height: 260,
      annotations: [{ text: `One Fits All, H = ${H}: results pending`, xref: 'paper', yref: 'paper', x: 0.5, y: 0.5, showarrow: false, font: { size: 13, color: K.navy } }] }));
    $('oc-c').style.height = '260px';
    out('oc-out', T.ofaCostPending(H));
    return;
  }
  $('oc-c').style.height = narrow ? '600px' : '';
  const lab = ks.map(m => OF.names[m]), tr = [
    { type: 'bar', orientation: 'h', x: ks.map(m => runOf(m, H).n_params / 1e6), y: lab, marker: { color: ks.map(m => OFA_COL[m]), opacity: 0.35 }, showlegend: false,
      hovertemplate: '%{y}: %{x:.2f} million parameters in all<extra></extra>' },
    { type: 'bar', orientation: 'h', x: ks.map(m => runOf(m, H).n_train / 1e6), y: lab, marker: { color: ks.map(m => OFA_COL[m]) }, showlegend: false,
      hovertemplate: '%{y}: %{x:.3f} million trained parameters<extra></extra>' },
    { type: 'bar', orientation: 'h', x: ks.map(m => mean(runOf(m, H).secs_epoch)), y: lab, xaxis: 'x2', yaxis: narrow ? 'y2' : 'y', marker: { color: ks.map(m => OFA_COL[m]) },
      showlegend: false, hovertemplate: '%{y}: %{x:.1f} s per epoch<extra></extra>' },
    legBox('All parameters (light)', OFA_COL.ori, 0.35), legBox('Trained parameters (dark)', OFA_COL.ori)];
  const L = { barmode: 'overlay', xaxis: AX(narrow ? 'Parameters (millions)' : 'Millions of parameters', { domain: narrow ? [0, 1] : [0, 0.45], anchor: 'y' }),
    xaxis2: AX(narrow ? 'Seconds per epoch' : `Seconds per epoch (H = ${H})`, { domain: narrow ? [0, 1] : [0.58, 1], anchor: narrow ? 'y2' : 'y' }),
    yaxis: AX('', { autorange: 'reversed', domain: narrow ? [0.6, 1] : [0, 1] }), legend: Object.assign({}, LEG, { y: narrow ? -0.12 : -0.22 }), margin: { l: 10, r: 14, t: 16, b: 44 } };
  if (narrow) { L.yaxis2 = AX('', { autorange: 'reversed', domain: [0, 0.4], anchor: 'x2' }); L.height = 600; }
  plot('oc-c', tr, lay(L));
  out('oc-out', T.ofaCost(H, ks.map(m => { const R = runOf(m, H);
    return { n: OF.names[m], all: nf(R.n_params / 1e6, 2), tr: nf(R.n_train / 1e6, 3), se: nf(mean(R.secs_epoch), 1), ep: nf(mean(R.epochs), 1), k: R.seed.length }; })));
}

// ================================================================ CALENDAR TEXT: MAE BY GROUP OF DAYS
const CX = D.ctx, GR = ['H', 'O', 'N'], CTX_M = ['snaive', 'U8', 'F8', 'P8', 'R8', 'C3U', 'C3T', 'notext', 'text'].filter(k => CX.ae[k]);
const NDAY = CX.date.length;
const daysOf = (grp, yr) => range(0, NDAY - 1, 1).filter(i => CX.group[i] === grp && (yr === 'all' || CX.date[i].startsWith(yr)));
const errOf = (k, i, s) => s === 'mase' ? CX.ae[k][i] / CX.sc[i] : CX.ae[k][i];
const grpScore = (k, idx, s) => mean(idx.map(i => errOf(k, i, s)));
const ctxDm = (a, b, idx) => dmTest(idx.map(i => (CX.ae[a][i] - CX.ae[b][i]) / CX.sc[i]), 1);
const YEARS = [...new Set(CX.date.map(d => d.slice(0, 4)))];
function drawCtxMae() {
  const s = $('cm-s').value, yr = $('cm-y').value, I = {}; GR.forEach(g => { I[g] = daysOf(g, yr); });
  const nar = narrowOf('cm-c'), gs = GR.filter(g => I[g].length), x = gs.map(g => `${nar ? CX.groups[g].replace(' (', '<br>(') : CX.groups[g]}<br>${I[g].length} days`);
  const tr = CTX_M.map(k => ({ type: 'bar', x, y: gs.map(g => grpScore(k, I[g], s)), name: CX.names[k], marker: { color: CTX_COL[k] },
    hovertemplate: `${CX.names[k]}, %{x}: %{y:.${s === 'mase' ? 3 : 0}f}<extra></extra>` }));
  plot('cm-c', tr, lay({ barmode: 'group', xaxis: AX('', { tickangle: 0, tickfont: { size: nar ? 10 : 11, color: K.navy } }), yaxis: AX(s === 'mase' ? 'MASE over 24 hours' : 'MAE over 24 hours (MW)'),
    legend: Object.assign({}, LEG, { y: narrowOf('cm-c') ? -0.14 : -0.18 }), height: narrowOf('cm-c') ? 720 : 560, margin: { l: 60, r: 14, t: 16, b: 50 } }));
  $('cm-c').style.height = narrowOf('cm-c') ? '720px' : '560px';
  const d = s === 'mase' ? 3 : 0, fmt = v => s === 'mase' ? nf(v, d) : big(v);
  out('cm-out', T.ctxMae(yr === 'all' ? `${dfmt(CX.date[0])} to ${dfmt(CX.date[NDAY - 1])}` : yr, s === 'mase' ? 'MASE' : 'MAE (MW)', gs.map(g => {
    const best = CTX_M.slice().sort((a, b) => grpScore(a, I[g], s) - grpScore(b, I[g], s))[0];
    const t = (a, b) => I[g].length > 2 ? dmTxt(ctxDm(a, b, I[g])) : 'too few days';
    return { g: CX.groups[g], n: I[g].length, best: CX.names[best], bv: fmt(grpScore(best, I[g], s)), u: fmt(grpScore('U8', I[g], s)), f: fmt(grpScore('F8', I[g], s)),
      fu: t('F8', 'U8'), nt: fmt(grpScore('notext', I[g], s)), tx: fmt(grpScore('text', I[g], s)), tn: t('text', 'notext'),
      c3u: CX.ae.C3U ? fmt(grpScore('C3U', I[g], s)) : null, c3t: CX.ae.C3T ? fmt(grpScore('C3T', I[g], s)) : null, c3: CX.ae.C3T ? t('C3T', 'C3U') : null };
  })));
}

// ================================================================ CALENDAR TEXT: ONE DAY
const GSING = { H: 'public holiday', O: 'observance, a working day', N: 'ordinary day' };
const DAY_SETS = { slide: [['U8', 'dash'], ['F8', 'solid'], ['text', 'dashdot'], ['notext', 'dot']],
  c2: [['U8', 'dash'], ['F8', 'solid'], ['P8', 'dashdot'], ['R8', 'dot']], c3: [['C3U', 'dash'], ['C3T', 'solid']], llm: [['notext', 'dot'], ['text', 'dashdot']] };
function exampleDay() {                                   // the median gain of the calendar flag among the public holidays
  const ih = range(0, NDAY - 1, 1).filter(i => CX.group[i] === 'H');
  const gain = ih.map(i => CX.ae.U8[i] - CX.ae.F8[i]), ord = ih.map((_, j) => j).sort((a, b) => gain[a] - gain[b]);
  return ih[ord[Math.floor(ih.length / 2)]];
}
function drawCtxDay() {
  const i = +$('cd-d').value, set = $('cd-k').value, t0 = CX.t[i];
  const xh = range(-48, -1, 1).map(k => addMin(t0, 60 * k)), xf = range(0, 23, 1).map(k => addMin(t0, 60 * k));
  const tr = [{ x: xh, y: CX.hist[i], mode: 'lines', name: 'History (last 48 hours shown)', line: { color: K.blue, width: 1.4 } },
    { x: xf, y: CX.Y[i], mode: 'lines', name: 'Realised load', line: { color: K.navy, width: 2 } }];
  DAY_SETS[set].filter(([k]) => CX.med[k]).forEach(([k, d]) => tr.push({ x: xf, y: CX.med[k][i], mode: 'lines', name: CX.names[k], line: { color: CTX_COL[k], width: 1.6, dash: d },
    hovertemplate: `${CX.names[k]}: %{y:,.0f} MW<extra></extra>` }));
  plot('cd-c', tr, lay({ xaxis: AX('', { tickformat: narrowOf('cd-c') ? '%d %b<br>%Y' : '%d %b %Y', dtick: 86400000, tickangle: 0 }), yaxis: AX('MW'), legend: Object.assign({}, LEG, { y: narrowOf('cd-c') ? -0.24 : -0.16 }),
    margin: { l: 60, r: 14, t: 16, b: 40 } }));
  const ks = CTX_M.slice().sort((a, b) => CX.ae[a][i] - CX.ae[b][i]);
  out('cd-out', T.ctxDay(CX.text[i], GSING[CX.group[i]], i === exampleDay(), ks.map(k => `${CX.names[k]} ${big(CX.ae[k][i])}`).join(', ')));
}

// ================================================================ THE PLANNER
const PL = D.plan, MODES = ['nothink', 'think'].filter(m => PL[m]);
const MODE_NAME = { nothink: 'Planner without reasoning', think: 'Planner with reasoning' }, MODE_COL = { nothink: K.purple, think: K.orange };
const truth = i => CX.group[i] === 'H' ? 1 : 0;
const planAcc = (m, g) => { const idx = daysOf(g, 'all'); return mean(idx.map(i => PL[m].flag[i] === truth(i) ? 1 : 0)); };
const planWrong = (m, g) => range(0, NDAY - 1, 1).filter(i => (g === 'all' || CX.group[i] === g) && PL[m].flag[i] !== truth(i));
const flagTxt = f => f < 0 ? 'no answer' : f === 1 ? 'flagged non-working' : 'flagged working';
function drawPlan() {
  const g = $('pl-g').value, m = $('pl-m').value, narrow = narrowOf('pl-c');
  const xl = GR.map(x => CX.groups[x].split(' (')[0]);
  const tr = MODES.map(mm => ({ type: 'bar', x: xl, y: GR.map(x => 100 * planAcc(mm, x)), name: MODE_NAME[mm], marker: { color: MODE_COL[mm], opacity: GR.map(x => g === 'all' || g === x ? 1 : 0.4) },
    hovertemplate: `${MODE_NAME[mm]}, %{x}: %{y:.1f}% correct<extra></extra>` }));
  tr.push({ type: 'bar', x: MODES.map(mm => MODE_NAME[mm].replace('Planner ', '')), y: MODES.map(mm => mean(PL[mm].secs)), xaxis: 'x2', yaxis: 'y2', showlegend: false,
    marker: { color: MODES.map(mm => MODE_COL[mm]) }, hovertemplate: '%{x}: %{y:.2f} s per decision<extra></extra>' });
  const L = { barmode: 'group', xaxis: AX('', { domain: narrow ? [0, 1] : [0, 0.55], anchor: 'y' }), yaxis: AX('Correct non-working flag (%)', { range: [0, 105], domain: narrow ? [0.6, 1] : [0, 1] }),
    xaxis2: AX('', { domain: narrow ? [0, 1] : [0.68, 1], anchor: 'y2' }), yaxis2: AX('Seconds per decision', { domain: narrow ? [0, 0.4] : [0, 1], anchor: 'x2' }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.1 : -0.18 }), margin: { l: 60, r: 14, t: 16, b: 44 } };
  if (narrow) { L.height = 600; $('pl-c').style.height = '600px'; }
  plot('pl-c', tr, lay(L));
  const W = planWrong(m, g);
  out('pl-out', T.plan(MODES.map(mm => ({ n: MODE_NAME[mm], acc: GR.map(x => `${CX.groups[x].split(' (')[0].toLowerCase()} ${nf(100 * planAcc(mm, x), 1)}% (${planWrong(mm, x).length} wrong of ${daysOf(x, 'all').length})`).join(', '),
    secs: nf(mean(PL[mm].secs), 2), tok: nf(mean(PL[mm].ntok), 0) })), MODE_NAME[m], g === 'all' ? 'all groups' : CX.groups[g].toLowerCase(), W.length,
  [1, 0, -1].map(fl => [flagTxt(fl), W.filter(i => PL[m].flag[i] === fl || (fl < 0 && PL[m].flag[i] < 0)).map(i => { const t = CX.text[i].split(': '); return `${dfmt(CX.date[i])}, ${t.slice(1).join(': ')}`; })])
    .filter(r => r[1].length).map(r => `${r[0][0].toUpperCase() + r[0].slice(1)}: ${r[1].join('; ')}`)));
}

// ================================================================ THE AGENT
const AG = D.agent, AGM = AG.models, AGS = AG.series;
const agRel = (s, k) => AG.test[s][k] / AG.test[s].snaive;
const valBest = s => AGM.slice().sort((a, b) => AG.val[s][a] - AG.val[s][b])[0];
const testBest = s => AGM.slice().sort((a, b) => AG.test[s][a] - AG.test[s][b])[0];
function agRules() {
  const r = { 'Chronos-2 on every series': s => 'chronos2', 'lowest validation MASE': valBest, 'lowest test MASE (chosen after the fact)': testBest };
  ['nothink', 'think'].filter(m => AG.runs[m]).forEach(m => { r[m === 'think' ? 'agent with reasoning' : 'agent without reasoning'] = s => AG.runs[m][s].choice || 'snaive'; });
  const o = {}; Object.entries(r).forEach(([n, f]) => { o[n] = gmean(AGS.map(s => agRel(s, f(s)))); }); return o;
}
function drawAgent() {
  const s = $('ag-s').value, v = $('ag-v').value, br = t => t.length > 10 ? t.replace(' ', '<br>') : t, xl = AGS.map(x => x === s ? `<b>${br(SH[x])}</b>` : br(SH[x])), w = 0.2;
  const tr = AGM.map((k, j) => ({ type: 'bar', x: AGS.map((_, i) => i + (j - 1.5) * w), y: AGS.map(x => agRel(x, k)), width: w, name: AG.names[k], marker: { color: AG_COL[k] },
    customdata: AGS.map(x => SH[x]), textposition: 'none', hovertemplate: `%{customdata}, ${AG.names[k]}: %{y:.3f}<extra></extra>` }));
  [['nothink', 'triangle-down', 'Agent choice'], ['think', 'star', 'Agent choice with reasoning']].forEach(([m, sym, name]) => {
    if (!AG.runs[m] || (v !== 'both' && v !== m)) return;
    const c = AGS.map(x => AG.runs[m][x].choice || 'snaive');
    tr.push({ x: AGS.map((x, i) => i + (AGM.indexOf(c[i]) - 1.5) * w), y: AGS.map((x, i) => agRel(x, c[i]) + 0.06), mode: 'markers', name,
      marker: { symbol: sym, size: 11, color: K.red }, text: AGS.map((x, i) => `${SH[x]}: ${AG.names[c[i]]}`), hovertemplate: `${name}, %{text}<extra></extra>` });
  });
  plot('ag-c', tr, lay({ shapes: [{ type: 'line', xref: 'paper', yref: 'y', x0: 0, x1: 1, y0: 1, y1: 1, line: dash(K.navy, 'dash', 1) }],
    xaxis: AX('', { tickvals: AGS.map((_, i) => i), ticktext: xl, tickangle: narrowOf('ag-c') ? -45 : 0, tickfont: { size: 10, color: K.navy } }),
    yaxis: AX('Test MASE / seasonal naive'), legend: Object.assign({}, LEG, { y: narrowOf('ag-c') ? -0.42 : -0.2 }), margin: { l: 60, r: 14, t: 16, b: 50 },
    height: narrowOf('ag-c') ? 560 : undefined }));
  if (narrowOf('ag-c')) $('ag-c').style.height = '560px';
  const G = agRules();
  out('ag-out', T.agent(Object.entries(G).map(([n, g]) => `${n} ${nf(g, 3)}`).join(', '), SH[s],
    AGM.map(k => `${AG.names[k]} ${nf(AG.test[s][k], 3)} (validation ${nf(AG.val[s][k], 3)})`).join(', '),
    ['nothink', 'think'].filter(m => AG.runs[m]).map(m => { const R = AG.runs[m][s];
      return { n: m === 'think' ? 'With reasoning' : 'Without reasoning', c: R.choice ? AG.names[R.choice] : 'no valid choice (seasonal naive used)', nbt: R.nbt,
        bt: R.bt.map(b => `${AG.names[b[0]] || b[0]} ${nf(+b[1], 3)}`).join(', '), secs: nf(R.secs, 1), tok: big(R.ntok) }; })));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const first = [], subs = ['all'].concat(SER);
  if (has('lt_scores')) { on(['ls-s'], drawScores); P('ls-play', 'ls-s', subs, 1500); first.push(drawScores); }
  if (has('lt_example')) { const s = $('le-o'); s.max = NEX - 1; s.value = EX.i0; on(['le-k', 'le-o'], drawExample); P('le-play', 'le-o', range(0, NEX - 1, 1), 700); first.push(drawExample); }
  if (has('lt_size')) { on(['lz-m', 'lz-s'], drawSize); P('lz-play', 'lz-s', subs, 1500); first.push(drawSize); }
  if (has('lt_cost')) { on(['lc-m', 'lc-s'], drawCost); P('lc-play', 'lc-s', subs, 1500); first.push(drawCost); }
  if (has('ofa_mse')) {
    const sd = $('om-seed'); ofaSeeds().forEach(x => { const o = document.createElement('option'); o.value = x; o.textContent = `Seed ${x}`; sd.appendChild(o); });
    on(['om-m', 'om-h', 'om-seed'], drawOfaMse); P('om-play', 'om-h', OFH.map(String), 1500); first.push(drawOfaMse);
  }
  if (has('ofa_cost')) { on(['oc-h'], drawOfaCost); P('oc-play', 'oc-h', OFH.map(String), 1500); first.push(drawOfaCost); }
  if (has('ctx_mae')) { on(['cm-s', 'cm-y'], drawCtxMae); P('cm-play', 'cm-y', ['all'].concat(YEARS), 1600); first.push(drawCtxMae); }
  if (has('ctx_day')) {
    const sd = $('cd-d');
    CX.date.forEach((d, i) => { const o = document.createElement('option'); o.value = i; o.textContent = `${dfmt(d)}: ${CX.text[i].split(': ').slice(1).join(': ')} (${GSING[CX.group[i]]})`; sd.appendChild(o); });
    sd.value = exampleDay(); on(['cd-d', 'cd-k'], drawCtxDay); P('cd-play', 'cd-d', range(0, NDAY - 1, 1).map(String), 900); first.push(drawCtxDay);
  }
  if (has('plan') && MODES.length) { on(['pl-g', 'pl-m'], drawPlan); P('pl-play', 'pl-g', ['all'].concat(GR), 1800); first.push(drawPlan); }
  if (has('agent')) { on(['ag-s', 'ag-v'], drawAgent); P('ag-play', 'ag-s', AGS, 1600); first.push(drawAgent); }
  first.forEach(f => f());
}
window.CH12 = { rel: (k, m) => rel(k, SER, m), rel1, ltCounts, ltDm, exAt, sizeFit: m => sizeFit(SER, m), secsOf: k => secsOf(k, SER), ofaVal,
  grpScore: (k, g, s) => grpScore(k, daysOf(g, 'all'), s), ctxDm: (a, b, g) => ctxDm(a, b, daysOf(g, 'all')), exampleDay, planAcc, planWrong, agRules, dmTest };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('lt_scores')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
