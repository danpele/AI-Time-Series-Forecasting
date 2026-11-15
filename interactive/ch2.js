// Chapter 2 interactive page (statistical benchmarks at scale and the M competitions): one block per data chart of the
// lecture, computed in the browser from interactive/ch2_data.js (Quantlets/Ch_02/export_interactive.py).
(function () {
'use strict';
const D = window.CH2_DATA, T = window.CH2_TEXT;
const { mean, median, nf, $, AX, layout, plot, out, hline, Player, range, rng } = window.AITSI;

// ---------------------------------------------------------------- colours of generate_all_charts.py / aits_style.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44', light: '#7EA6E0' };
const lay = extra => { const t = extra && extra.xaxis && extra.xaxis.title && extra.xaxis.title.text;
  return layout(Object.assign({ legend: { orientation: 'h', x: 0, xanchor: 'left', y: t ? -0.3 : -0.14, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } },
    margin: { l: 60, r: 14, t: 14, b: 44 } }, extra)); };
const M4 = D.m4, NS = M4.ids.length;
const HSEL = ['horizons 1–48', 'horizons 1–24', 'horizons 25–48'];
const sum = a => a.reduce((s, v) => s + v, 0);

// ---------------------------------------------------------------- M4 scores from per-series means (horizons 1-24, 25-48)
// met[k] = [sMAPE 1-24, sMAPE 25-48, |e|/scale 1-24, |e|/scale 25-48] per series; the totals are means over series and
// horizons, so with equal horizon counts the mean of the two halves is the mean over all 48 horizons
function totals(k, hs, subset) {
  const m = M4.met[k]; if (!m) return null;
  const pick = (a, b) => (hs === 0 ? (a + b) / 2 : hs === 1 ? a : b);
  const idx = subset || range(0, NS - 1, 1);
  return { sMAPE: mean(idx.map(i => pick(m[0][i], m[1][i]))), MASE: mean(idx.map(i => pick(m[2][i], m[3][i]))) };
}
function owa(k, hs, ref, subset) {
  const a = totals(k, hs, subset), b = totals(ref || 'Naive2', hs, subset);
  return a ? { ...a, OWA: 0.5 * (a.sMAPE / b.sMAPE + a.MASE / b.MASE) } : null;
}

// ---------------------------------------------------------------- 1. scale of the M competitions
function drawScale() {
  const v = +$('sc-v').value, L = D.comp.list.filter(c => v === 0 || c[3] !== null);
  const lab = c => c[0] + (v === 0 && D.comp.entries[c[0]] ? ` (${D.comp.entries[c[0]]})` : '');
  plot('sc-c', [{ x: L.map(c => c[1]), y: L.map(c => (v === 0 ? c[2] : c[3])), mode: 'markers+text', text: L.map(lab), textposition: L.map(c => (c[1] >= 2010 ? 'bottom left' : 'top right')),
    textfont: { size: 11, color: K.navy }, cliponaxis: false, marker: { size: 11, color: L.map(c => (c[0].startsWith('M') ? K.red : K.blue)) },
    hovertemplate: '%{text}: %{y:,}<extra></extra>' }],
  lay({ showlegend: false, xaxis: AX('Year of the competition', { range: [1975, 2030] }),
    yaxis: AX(v === 0 ? 'Number of series (log scale)' : 'Methods or teams (log scale)', { type: 'log', exponentformat: 'power', dtick: 1 }) }));
  const C = Object.fromEntries(D.comp.list.map(c => [c[0], c]));
  out('sc-out', T.scale(v, { mh: C['Makridakis and Hibon'][2], m3: C.M3[2], m4: C.M4[2], m5t: C.M5[3], m1: C.M1[3], m4m: C.M4[3], m6: C.M6[3],
    ratio: nf(Math.log10(C.M4[2] / C['Makridakis and Hibon'][2]), 1) }));
}

// ---------------------------------------------------------------- 2. official M4 results
const PUBN = ['Comb', 'Theta', 'Damped', 'SES', 'Holt', 'Naive2', 'MLP', 'RNN'];
function drawM4res() {
  const f = $('mr-f').value, top = Object.entries(D.pub.top), ix = f === 'Total' ? 1 : 0;
  const names = top.map(t => t[0]).concat(PUBN), vals = top.map(t => t[1][ix]).concat(PUBN.map(k => D.pub.bench[k][f]));
  const col = names.map((k, i) => (i < 3 ? K.red : ['MLP', 'RNN'].includes(k) ? K.purple : K.blue));
  plot('mr-c', [{ type: 'bar', orientation: 'h', y: names.slice().reverse(), x: vals.slice().reverse(), marker: { color: col.slice().reverse() },
    text: vals.slice().reverse().map(v => ' ' + nf(v, 3)), textposition: 'outside', cliponaxis: false, textfont: { color: K.navy, size: 10 },
    hovertemplate: '%{y}: %{x:.3f}<extra></extra>' }],
  lay({ showlegend: false, shapes: [{ type: 'line', xref: 'x', yref: 'paper', x0: 1, x1: 1, y0: 0, y1: 1, line: { color: K.navy, width: 1, dash: 'dash' } }],
    xaxis: AX(f === 'Total' ? 'OWA, all 100,000 series (Naive2 = 1)' : 'OWA, 414 hourly series (Naive2 = 1)', { range: [0, 1.15 * Math.max(...vals)] }),
    yaxis: AX('', { automargin: true }), margin: { l: 60, r: 30, t: 10, b: 44 } }));
  const below = PUBN.filter(k => D.pub.bench[k][f] < 1);
  out('mr-out', T.m4res(f, { top: top.map(t => nf(t[1][ix], 3)), theta: nf(D.pub.bench.Theta[f], 3), comb: nf(D.pub.bench.Comb[f], 3),
    holt: nf(D.pub.bench.Holt[f], 3), mlp: nf(D.pub.bench.MLP[f], 3), rnn: nf(D.pub.bench.RNN[f], 3), below: below.join(', ') || 'none' }));
}

// ---------------------------------------------------------------- 3. ETS forms selected by AICc
const subsetOf = s => range(0, NS - 1, 1).filter(i => s === 0 || M4.len[i] === s);
const countBy = a => { const c = {}; a.forEach(x => { c[x] = (c[x] || 0) + 1; }); return Object.entries(c).sort((p, q) => q[1] - p[1] || (p[0] < q[0] ? -1 : 1)); };
function etsForms(s) {
  const idx = subsetOf(s), lab = idx.map(i => M4.ets[i]), c = countBy(lab);
  const has = re => lab.filter(x => re.test(x)).length;
  return { n: idx.length, c, noSeas: has(/,N\)$/), flat: has(/^ETS\([AM],N,N\)$/), trend: has(/,A(d)?,/), damped: has(/Ad/), mult: has(/^ETS\(M/) };
}
function drawEtsForms() {
  const s = +$('ef-s').value, r = etsForms(s);
  plot('ef-c', [{ type: 'bar', x: r.c.map(p => p[0]), y: r.c.map(p => p[1]), marker: { color: K.blue }, text: r.c.map(p => String(p[1])),
    textposition: 'outside', cliponaxis: false, textfont: { color: K.navy, size: 10 }, hovertemplate: '%{x}: %{y} series<extra></extra>' }],
  lay({ showlegend: false, xaxis: AX('', { tickangle: -35 }), yaxis: AX('Number of series'), margin: { l: 60, r: 14, t: 14, b: 90 } }));
  out('ef-out', T.etsForms(s, { n: r.n, k: r.c.length, first: r.c[0][0], fn: r.c[0][1], second: r.c[1][0], sn: r.c[1][1], noSeas: r.noSeas,
    flat: r.flat, trend: r.trend, damped: r.damped, mult: r.mult }));
}

// ---------------------------------------------------------------- 4. SES, Holt and damped trend on one series
function drawTrend3() {
  const e = D.ex[+$('t3-i').value], n = e.des.length, tt = range(n - 96, n - 1, 1), tf = range(n, n + 47, 1);
  plot('t3-c', [
    { x: tt, y: tt.map(t => e.des[t]), name: 'Seasonally adjusted series', mode: 'lines', line: { color: K.light, width: 1 } },
    { x: tf, y: e.ses, name: 'SES', mode: 'lines', line: { color: K.blue, width: 2.5 } },
    { x: tf, y: e.holt, name: 'Holt', mode: 'lines', line: { color: K.orange, width: 2.5 } },
    { x: tf, y: e.damp, name: 'Damped', mode: 'lines', line: { color: K.green, width: 2.5, dash: 'dash' } }
  ], lay({ xaxis: AX('Hour index'), yaxis: AX('') }));
  const p = e.par;
  out('t3-out', T.trend3(e.id, { n, a: nf(p.ses_a, 3), ha: nf(p.holt_a, 3), hb: nf(p.holt_b, 4), da: nf(p.damp_a, 3), db: nf(p.damp_b, 4), phi: nf(p.damp_phi, 3),
    aicc: p.aicc.map(v => nf(v, 1)), h48: [e.ses[47], e.holt[47], e.damp[47]].map(v => nf(v, 1)), last: nf(e.des[n - 1], 1),
    best: ['SES', 'Holt', 'damped trend'][p.aicc.indexOf(Math.min(...p.aicc))] }));
}

// ---------------------------------------------------------------- 5. ARIMA orders selected on M4 Hourly
function drawArima() {
  const nTop = +$('ao-n').value, s = +$('ao-s').value, idx = subsetOf(s), lab = idx.map(i => M4.arima[i]), c = countBy(lab).slice(0, nTop);
  $('ao-n-v').textContent = nTop;
  plot('ao-c', [{ type: 'bar', x: c.map(p => p[0]), y: c.map(p => p[1]), marker: { color: K.green }, text: c.map(p => String(p[1])),
    textposition: 'outside', cliponaxis: false, textfont: { color: K.navy, size: 10 }, hovertemplate: '%{x}: %{y} series<extra></extra>' }],
  lay({ showlegend: false, xaxis: AX('', { tickangle: -35 }), yaxis: AX('Number of series'), margin: { l: 60, r: 14, t: 14, b: 100 } }));
  const parse = x => x.match(/\d+/g).map(Number);                     // p, d, q, P, D, Q
  const o = lab.map(parse), share = sum(c.map(p => p[1])) / idx.length;
  out('ao-out', T.arima(s, nTop, { n: idx.length, distinct: countBy(lab).length, D1: o.filter(v => v[4] === 1).length, d0: o.filter(v => v[1] === 0).length,
    d1: o.filter(v => v[1] === 1).length, seasArma: o.filter(v => v[3] + v[5] > 0).length, top: c[0][0], tn: c[0][1], share: nf(100 * share, 1),
    medpq: nf(median(o.map(v => v[0] + v[2])), 0) }));
}

// ---------------------------------------------------------------- 6. ETS against ARIMA, series by series
function seriesSmape(k, hs) { const m = M4.met[k]; return range(0, NS - 1, 1).map(i => (hs === 0 ? (m[0][i] + m[1][i]) / 2 : hs === 1 ? m[0][i] : m[1][i])); }
function corr(a, b) { const ma = mean(a), mb = mean(b); let s = 0, sa = 0, sb = 0; a.forEach((v, i) => { s += (v - ma) * (b[i] - mb); sa += (v - ma) ** 2; sb += (b[i] - mb) ** 2; }); return s / Math.sqrt(sa * sb); }
function etsArima(hs) {
  const e = seriesSmape('ETS', hs), a = seriesSmape('ARIMA', hs);
  return { e, a, better: mean(a.map((v, i) => (v < e[i] ? 1 : 0))), ratio: median(a.map((v, i) => v / e[i])), corr: corr(e.map(Math.log), a.map(Math.log)),
    owaE: owa('ETS', hs).OWA, owaA: owa('ARIMA', hs).OWA };
}
function drawEtsArima() {
  const hs = +$('ea-h').value, r = etsArima(hs), all = r.e.concat(r.a), lo = Math.max(0.3, Math.min(...all)), hi = 1.1 * Math.max(...all);
  plot('ea-c', [
    { x: r.e, y: r.a, text: M4.ids, mode: 'markers', name: 'One M4 hourly series', marker: { color: K.blue, size: 5 }, hovertemplate: '%{text}: ETS %{x:.2f}, ARIMA %{y:.2f}<extra></extra>' },
    { x: [lo, hi], y: [lo, hi], mode: 'lines', name: 'Equal accuracy', line: { color: K.red, width: 1.2, dash: 'dash' } }
  ], lay({ xaxis: AX('sMAPE of ETS (%)', { type: 'log' }), yaxis: AX('sMAPE of ARIMA (%)', { type: 'log' }) }));
  out('ea-out', T.etsArima(HSEL[hs], { better: nf(100 * r.better, 1), ratio: nf(r.ratio, 3), corr: nf(r.corr, 3), owaE: nf(r.owaE, 3), owaA: nf(r.owaA, 3) }));
}

// ---------------------------------------------------------------- 7. theta lines of one series
// Z(theta) = theta y + (1 - theta)(A + B t); forecast = (1 - 1/theta) x line 0 + (1/theta) x SES of Z(theta);
// theta = 2 is the classic method (weights 1/2, 1/2); alpha and the initial level are those estimated for theta = 2
function thetaFc(e, th) {
  const y = e.des, n = y.length, A = e.theta.a, B = e.theta.b, al = e.theta.alpha;
  const Z = y.map((v, j) => th * v + (1 - th) * (A + B * (j + 1)));
  let l = A + B + (th / 2) * (e.theta.l0 - A - B);
  for (let j = 0; j < n; j++) l = al * Z[j] + (1 - al) * l;
  const line0 = range(1, n + 48, 1).map(t => A + B * t), f = range(1, 48, 1).map(h => Math.max(0, (1 - 1 / th) * line0[n + h - 1] + (1 / th) * l));
  return { Z, line0, ses: l, f, slope: (1 - 1 / th) * B };
}
function drawTheta() {
  const e = D.ex[+$('tl-i').value], th = +$('tl-t').value, r = thetaFc(e, th), n = e.des.length, w = range(n - 240, n - 1, 1), tf = range(n + 1, n + 48, 1);
  $('tl-t-v').textContent = nf(th, 2);
  plot('tl-c', [
    { x: w.map(t => t + 1), y: w.map(t => e.des[t]), name: 'Seasonally adjusted series', mode: 'lines', line: { color: K.blue, width: 1 } },
    { x: w.map(t => t + 1).concat(tf), y: w.map(t => r.line0[t]).concat(tf.map(t => r.line0[t - 1])), name: 'Theta line 0 (least-squares line)', mode: 'lines', line: { color: K.green, width: 1.6 } },
    { x: w.map(t => t + 1), y: w.map(t => r.Z[t]), name: `Theta line ${nf(th, 2)}`, mode: 'lines', line: { color: K.orange, width: 0.9 } },
    { x: tf, y: tf.map(() => r.ses), name: `SES of theta line ${nf(th, 2)}`, mode: 'lines', line: { color: K.orange, width: 2, dash: 'dash' } },
    { x: tf, y: r.f, name: 'Theta forecast', mode: 'lines', line: { color: K.red, width: 2.5 } }
  ], lay({ xaxis: AX('Hour index'), yaxis: AX('') }));
  out('tl-out', T.theta(e.id, th, { B: nf(e.theta.b, 4), slope: nf(r.slope, 4), alpha: nf(e.theta.alpha, 3), w0: nf(1 - 1 / th, 3), w1: nf(1 / th, 3),
    f1: nf(r.f[0], 1), f48: nf(r.f[47], 1) }));
}

// ---------------------------------------------------------------- 8. Theta variants
const TV = [['Theta', 'Classic (M4)'], ['STM', 'STM'], ['OTM', 'OTM'], ['DOTM', 'DOTM']];
function drawThetaVar() {
  const hs = +$('tv-h').value, r = TV.map(([k]) => owa(k, hs)), b = totals('Naive2', hs);
  plot('tv-c', [
    { type: 'bar', x: TV.map(t => t[1]), y: r.map(x => x.sMAPE / b.sMAPE), name: 'sMAPE relative to Naive2', marker: { color: K.blue } },
    { type: 'bar', x: TV.map(t => t[1]), y: r.map(x => x.MASE / b.MASE), name: 'MASE relative to Naive2', marker: { color: K.red } }
  ], lay({ barmode: 'group', shapes: [hline(1, K.navy, 'dash')], xaxis: AX(''), yaxis: AX('Ratio to Naive2', { range: [0.85, 1.08] }) }));
  out('tv-out', T.thetaVar(HSEL[hs], { o: r.map(x => nf(x.OWA, 3)), arima: nf(owa('ARIMA', hs).OWA, 3) }));
}

// ---------------------------------------------------------------- 9. equal-weight combinations
const POOL = D.comb.pool;
function combStats(ex) {
  const rows = D.comb.rows.filter(([m]) => ex < 0 || !(m & (1 << ex))).map(([m, o]) => ({ m, o, k: POOL.filter((_, j) => m & (1 << j)).length }));
  const ks = [...new Set(rows.map(r => r.k))].sort((a, b) => a - b), by = k => rows.filter(r => r.k === k).map(r => r.o);
  const best1 = Math.min(...by(1)), multi = rows.filter(r => r.k >= 2), best = rows.reduce((a, b) => (b.o < a.o ? b : a));
  return { rows, ks, med: ks.map(k => median(by(k))), max: ks.map(k => Math.max(...by(k))), best1, bestName: POOL[Math.log2(rows.find(r => r.k === 1 && r.o === best1).m)],
    share: mean(multi.map(r => (r.o < best1 ? 1 : 0))), best, n: rows.length };
}
const members = m => POOL.filter((_, j) => m & (1 << j)).join(' + ');
function drawComb() {
  const ex = +$('cb-x').value, r = combStats(ex), z = rng(2026), jit = r.rows.map(() => 0.24 * (z.u() - 0.5));
  plot('cb-c', [
    { x: r.rows.map((x, i) => x.k + jit[i]), y: r.rows.map(x => x.o), text: r.rows.map(x => members(x.m)), mode: 'markers', name: 'One equal-weight combination',
      marker: { color: K.blue, size: 5 }, hovertemplate: '%{text}: OWA %{y:.3f}<extra></extra>' },
    { x: r.ks, y: r.med, mode: 'lines+markers', name: 'Median over the combinations of that size', line: { color: K.red, width: 2 } },
    { x: [0.7, Math.max(...r.ks) + 0.3], y: [r.best1, r.best1], mode: 'lines', name: 'Best single method', line: { color: K.green, width: 1.4, dash: 'dash' } }
  ], lay({ xaxis: AX('Number of methods combined', { dtick: 1 }), yaxis: AX('OWA, M4 Hourly') }));
  const at = (a, k) => (r.ks.includes(k) ? nf(a[r.ks.indexOf(k)], 3) : '–');
  out('cb-out', T.comb(ex < 0 ? null : POOL[ex], { n: r.n, max1: at(r.max, 1), max2: at(r.max, 2), max4: at(r.max, 4), med1: at(r.med, 1), med2: at(r.med, 2),
    medAll: nf(r.med[r.med.length - 1], 3), kAll: Math.max(...r.ks), best1: nf(r.best1, 3), bestName: r.bestName, share: nf(100 * r.share, 1),
    best: members(r.best.m), bestO: nf(r.best.o, 3) }));
}

// ---------------------------------------------------------------- 10. the combination puzzle
const PZ = D.puzzle, PT = [10, 20, 30, 50, 100, 200, 500];
const mseW = (w, s1, s2, r) => w * w * s1 * s1 + (1 - w) ** 2 * s2 * s2 + 2 * w * (1 - w) * r * s1 * s2;
const wOpt = (s1, s2, r) => (s2 * s2 - r * s1 * s2) / (s1 * s1 + s2 * s2 - 2 * r * s1 * s2);
function puzzle(rho, reps) {
  const s1 = PZ.s1, s2 = PZ.s2, wo = wOpt(s1, s2, rho), eq = mseW(0.5, s1, s2, rho);
  if (Math.abs(rho - PZ.rho) < 1e-9) return { wo, opt: mseW(wo, s1, s2, rho) / eq, est: PT.map(t => PZ.ratio[String(t)]), reps: PZ.reps };
  const z = rng(2026), c = Math.sqrt(1 - rho * rho);
  const est = PT.map(T => {
    let acc = 0;
    for (let r = 0; r < reps; r++) {
      let v1 = 0, v2 = 0, c12 = 0;
      for (let t = 0; t < T; t++) { const a = z(), b = z(), e1 = s1 * a, e2 = s2 * (rho * a + c * b); v1 += e1 * e1; v2 += e2 * e2; c12 += e1 * e2; }
      const w = (v2 - c12) / (v1 + v2 - 2 * c12);
      acc += mseW(w, s1, s2, rho);
    }
    return acc / reps / eq;
  });
  return { wo, opt: mseW(wo, s1, s2, rho) / eq, est, reps };
}
function drawPuzzle() {
  const rho = +$('pz-r').value, r = puzzle(rho, 3000);
  $('pz-r-v').textContent = nf(rho, 2);
  plot('pz-c', [
    { x: PT, y: r.est, name: 'Estimated optimal weight', mode: 'lines+markers', line: { color: K.red, width: 2 } },
    { x: PT, y: PT.map(() => 1), name: 'Equal weights (1/2, 1/2)', mode: 'lines', line: { color: K.blue, width: 2 } },
    { x: PT, y: PT.map(() => r.opt), name: 'True optimal weight', mode: 'lines', line: { color: K.green, width: 2, dash: 'dash' } }
  ], lay({ xaxis: AX('Number of past errors used to estimate the weight (T)', { type: 'log', tickvals: PT, ticktext: PT.map(String) }), yaxis: AX('MSE relative to equal weights') }));
  const cross = PT.find((t, i) => r.est[i] < 1);
  out('pz-out', T.puzzle(nf(rho, 2), { wo: nf(r.wo, 3), gain: nf(100 * (1 - r.opt), 1), t10: nf(100 * (r.est[0] - 1), 1), t500: nf(100 * (1 - r.est[6]), 1),
    cross: cross || null, reps: r.reps, exact: Math.abs(rho - PZ.rho) < 1e-9 }));
}

// ---------------------------------------------------------------- 11. hourly series of M4
function m4Plot(id, i) {
  const n = M4.len[i], w = M4.win[i], tr = range(n - 336, n - 1, 1), te = range(n, n + 47, 1);
  plot(id, [
    { x: tr, y: w.slice(0, 336), name: 'Training data (last two weeks)', mode: 'lines', line: { color: K.blue, width: 1 } },
    { x: te, y: w.slice(336), name: 'Test period (48 hours)', mode: 'lines', line: { color: K.red, width: 1.4 } }
  ], lay({ title: { text: `${M4.ids[i]} (${M4.cat[i]}, length ${n})`, font: { size: 12, color: K.navy }, x: 0.02 }, margin: { l: 60, r: 14, t: 34, b: 44 },
    xaxis: AX('Hour index'), yaxis: AX('') }));
}
function drawM4data() {
  const a = +$('md-a').value, b = +$('md-b').value;
  $('md-a-v').textContent = M4.ids[a]; $('md-b-v').textContent = M4.ids[b];
  m4Plot('md-a-c', a); m4Plot('md-b-c', b);
  const desc = i => { const w = M4.win[i].slice(0, 336); return { id: M4.ids[i], n: M4.len[i], lo: nf(Math.min(...w), 0), hi: nf(Math.max(...w), 0) }; };
  out('md-out', T.m4data(desc(a), desc(b), { n700: M4.len.filter(v => v === 700).length, n960: M4.len.filter(v => v === 960).length }));
}

// ---------------------------------------------------------------- 12. seasonality test
function seas(z) {
  const f = z / 1.645, lim = M4.lim.map(v => v * f), s = M4.r24.map((r, i) => r > lim[i]);
  return { lim, s, n: s.filter(Boolean).length };
}
function drawSeas() {
  const z = +$('ss-z').value, r = seas(z), I = range(0, NS - 1, 1), yes = I.filter(i => r.s[i]), no = I.filter(i => !r.s[i]);
  const lo = 0.9 * Math.min(...r.lim), hi = 1.05 * Math.max(...r.lim);
  plot('ss-c', [
    { x: yes.map(i => r.lim[i]), y: yes.map(i => M4.r24[i]), text: yes.map(i => M4.ids[i]), mode: 'markers', name: 'Seasonal (test rejects)', marker: { color: K.blue, size: 5 }, hovertemplate: '%{text}: limit %{x:.3f}, |r24| %{y:.3f}<extra></extra>' },
    { x: no.map(i => r.lim[i]), y: no.map(i => M4.r24[i]), text: no.map(i => M4.ids[i]), mode: 'markers', name: 'Not seasonal', marker: { color: K.red, size: 8, symbol: 'x' }, hovertemplate: '%{text}: limit %{x:.3f}, |r24| %{y:.3f}<extra></extra>' },
    { x: [lo, hi], y: [lo, hi], mode: 'lines', name: '|r<sub>24</sub>| = critical limit', line: { color: K.navy, width: 1, dash: 'dash' } }
  ], lay({ xaxis: AX(`Critical limit ${nf(z, 3)} [(1 + 2 Σ<sub>k &lt; 24</sub> r<sub>k</sub><sup>2</sup>)/n]<sup>1/2</sup>`), yaxis: AX('|r<sub>24</sub>|') }));
  const lv = { '1.282': '80%', '1.645': '90%', '1.96': '95%', '2.576': '99%' }[String(z)];
  out('ss-out', T.seas(lv, nf(z, 3), { n: r.n, no: no.map(i => M4.ids[i]).join(', ') || 'none', minR: nf(Math.min(...M4.r24), 3), maxLim: nf(Math.max(...r.lim), 3) }));
}

// ---------------------------------------------------------------- 13. classical decomposition
function decomp(i) {
  const n = M4.len[i], w = M4.win[i].slice(0, 336), s = M4.idx[i], t0 = n - 336, wk = [0.5].concat(new Array(23).fill(1), [0.5]).map(v => v / 24);
  const tt = range(n - 168, n - 1, 1), trend = tt.map(t => { const j = t - t0; if (t + 12 > n - 1) return null; let a = 0; for (let k = -12; k <= 12; k++) a += wk[k + 12] * w[j + k]; return a; });
  return { tt, y: tt.map(t => w[t - t0]), trend, adj: tt.map(t => w[t - t0] / s[t % 24]), s };
}
function drawDecomp() {
  const i = +$('dc-i').value, r = decomp(i), pos = range(1, 24, 1);
  $('dc-i-v').textContent = M4.ids[i];
  plot('dc-a', [
    { x: r.tt, y: r.y, name: 'Series', mode: 'lines', line: { color: K.blue, width: 1 } },
    { x: r.tt, y: r.trend, name: 'Centred 2x24 moving average', mode: 'lines', line: { color: K.green, width: 1.6 } },
    { x: r.tt, y: r.adj, name: 'Seasonally adjusted series', mode: 'lines', line: { color: K.red, width: 1 } }
  ], lay({ xaxis: AX('Hour index (last week of the training data)'), yaxis: AX('') }));
  plot('dc-b', [{ type: 'bar', x: pos, y: r.s, name: 'Seasonal index', marker: { color: K.amber } }],
    lay({ shapes: [hline(1, K.navy, 'dash')], xaxis: AX('Position in the 24-hour cycle', { dtick: 4 }), yaxis: AX('') }));
  const mn = Math.min(...r.s), mx = Math.max(...r.s);
  out('dc-out', T.decomp(M4.ids[i], { n: M4.len[i], min: nf(mn, 3), max: nf(mx, 3), pmin: r.s.indexOf(mn) + 1, pmax: r.s.indexOf(mx) + 1, seas: M4.seas[i] }));
}

// ---------------------------------------------------------------- 14. replicated and official M4 Hourly results
const RM = ['Naive1', 'sNaive', 'SES', 'Holt', 'Damped', 'Theta', 'Comb', 'ETS', 'ARIMA', 'MLP'];
function repl(hs) {
  const rep = RM.map(k => owa(k, hs).OWA);
  const off = RM.map(k => {
    if (hs === 0) { if (['ETS', 'ARIMA'].includes(k)) return owa('off:' + k, 0, 'off:Naive2').OWA; return D.m4.published[k] ? D.m4.published[k].OWA : null; }
    if (k === 'MLP') return null;
    if (k === 'Naive1' || k === 'sNaive') return owa(k, hs).OWA;                     // the same forecasts as the replication
    return owa('off:' + k, hs, 'off:Naive2').OWA;
  });
  return { rep, off };
}
function drawRepl() {
  const hs = +$('rp-h').value, r = repl(hs);
  plot('rp-c', [
    { type: 'bar', x: RM, y: r.rep, name: 'Replication', marker: { color: K.blue }, hovertemplate: '%{x}: %{y:.3f}<extra></extra>' },
    { type: 'bar', x: RM, y: r.off, name: 'Official M4 results', marker: { color: K.red }, hovertemplate: '%{x}: %{y:.3f}<extra></extra>' }
  ], lay({ barmode: 'group', shapes: [hline(1, K.navy, 'dash')], xaxis: AX(''), yaxis: AX('OWA, M4 Hourly (Naive2 = 1)') }));
  const g = k => RM.indexOf(k);
  out('rp-out', T.repl(HSEL[hs], hs, { sn: nf(r.rep[g('sNaive')], 3), th: [r.rep[g('Theta')], r.off[g('Theta')]].map(v => nf(v, 3)),
    holt: [r.rep[g('Holt')], r.off[g('Holt')]].map(v => nf(v, 3)), damp: [r.rep[g('Damped')], r.off[g('Damped')]].map(v => nf(v, 3)),
    comb: [r.rep[g('Comb')], r.off[g('Comb')]].map(v => nf(v, 3)), arima: [r.rep[g('ARIMA')], r.off[g('ARIMA')]].map(v => nf(v, 3)),
    ets: [r.rep[g('ETS')], r.off[g('ETS')]].map(v => nf(v, 3)), agree: D.numbers.m4bench_agree }));
}

// ---------------------------------------------------------------- 15-16. M4 benchmarks on the Romanian load
const LD = D.load, LN = LD.names, ND = LD.days.length;
const DSEL = ['all forecast days', 'Monday to Friday', 'Saturday and Sunday', 'forecast days in 2025', 'forecast days in 2026'];
const inSel = (s, d) => { const x = new Date(d + 'T00:00:00Z'), w = (x.getUTCDay() + 6) % 7, y = x.getUTCFullYear();
  return s === 0 || (s === 1 && w < 5) || (s === 2 && w >= 5) || (s === 3 && y === 2025) || (s === 4 && y === 2026); };
function loadScores(s) {
  const days = range(0, ND - 1, 1).filter(i => inSel(s, LD.days[i]));
  const dayMae = nm => days.map(i => mean(LD.err[nm].slice(24 * i, 24 * i + 24)) / 10);
  const ref = dayMae('Seasonal naive (168)');
  return { days, rows: LN.map(nm => { const m = dayMae(nm);
    return { nm, mae: mean(m), mase: mean(m.map((v, j) => v / LD.scale[days[j]])), gm: Math.exp(mean(m.map((v, j) => Math.log(v / ref[j])))),
      hour: range(0, 23, 1).map(h => mean(days.map(i => LD.err[nm][24 * i + h] / 10))) }; }) };
}
const LCOL = nm => (nm.startsWith('Seasonal') ? K.blue : /ETS|ARIMA/.test(nm) ? K.green : /168/.test(nm) ? K.red : K.amber);
function drawLoad() {
  const s = +$('lb-d').value, r = loadScores(s), rv = r.rows.slice().reverse();
  plot('lb-c', [{ type: 'bar', orientation: 'h', y: rv.map(x => x.nm), x: rv.map(x => x.mase), marker: { color: rv.map(x => LCOL(x.nm)) },
    text: rv.map(x => nf(x.mase, 3)), textposition: 'inside', insidetextanchor: 'end', textfont: { color: '#fff', size: 10 }, hovertemplate: '%{y}: MASE %{x:.3f}<extra></extra>' }],
  lay({ showlegend: false, xaxis: AX('MASE (seasonal naive scale, m = 24)', { range: [0, 1.05 * Math.max(...r.rows.map(x => x.mase))] }),
    yaxis: AX('', { automargin: true }), margin: { l: 60, r: 10, t: 10, b: 44 } }));
  const R = Object.fromEntries(r.rows.map(x => [x.nm, x])), best = r.rows.reduce((a, b) => (b.mase < a.mase ? b : a));
  const m4 = r.rows.filter(x => !x.nm.startsWith('Seasonal')), bm4 = m4.reduce((a, b) => (b.mase < a.mase ? b : a));
  out('lb-out', T.load(DSEL[s], { n: r.days.length, sn: nf(R['Seasonal naive (168)'].mase, 3), snMae: nf(R['Seasonal naive (168)'].mae, 0), best: best.nm,
    bm4: bm4.nm, bm4m: nf(bm4.mase, 3), bm4a: nf(bm4.mae, 0), tha: nf(R['Theta (m = 24)'].mase, 3), thb: nf(R['Theta (m = 168)'].mase, 3),
    ets: nf(R['ETS (m = 24)'].mase, 3), gm: nf(R['Theta (m = 168)'].gm, 3) }));
}
const LH = [['Seasonal naive (168)', K.blue, 'dash'], ['Theta (m = 24)', K.amber, 'solid'], ['Theta (m = 168)', K.red, 'solid'],
  ['Comb (m = 168)', K.crimson, 'solid'], ['ETS (m = 24)', K.green, 'solid'], ['ARIMA (m = 24)', K.purple, 'solid']];
function drawLoadHour() {
  const s = +$('lh-d').value, r = loadScores(s), R = Object.fromEntries(r.rows.map(x => [x.nm, x])), hrs = range(0, 23, 1);
  plot('lh-c', LH.map(([nm, c, d]) => ({ x: hrs, y: R[nm].hour, name: nm, mode: 'lines+markers', marker: { size: 4 }, line: { color: c, width: 1.8, dash: d } })),
    lay({ xaxis: AX('Hour of the target day (issued at 12:00 of the day before)', { tickvals: [0, 4, 8, 12, 16, 20, 23] }), yaxis: AX('MAE (MW)') }));
  const at = (nm, h) => nf(R[nm].hour[h], 0);
  out('lh-out', T.loadHour(DSEL[s], { n: r.days.length, th0: at('Theta (m = 168)', 0), sn0: at('Seasonal naive (168)', 0), th23: at('Theta (m = 168)', 23),
    sn23: at('Seasonal naive (168)', 23), s24: at('Seasonal naive (24)', 0), ar0: at('ARIMA (m = 24)', 0), chg11: nf(LD.chg11, 1), chg23: nf(LD.chg23, 1) }));
}

// ---------------------------------------------------------------- 17. local and global networks
const GS = M4.global_sizes;
function drawMl() {
  const hs = +$('ml-h').value, g = GS.map(k => owa('Global ' + k, hs).OWA);
  const H = [['Local network', 'Local network, one per series', K.purple, 'solid'], ['MLP', 'MLP (M4 benchmark)', K.amber, 'dot'], ['Theta', 'Theta', K.blue, 'dash'],
    ['ETS', 'ETS', K.green, 'dash'], ['ARIMA', 'ARIMA', K.teal, 'dashdot']].map(([k, nm, c, d]) => ({ k, nm, c, d, v: owa(k, hs).OWA }));
  plot('ml-c', [{ x: GS, y: g, name: 'Global network (one model, windows of k series)', mode: 'lines+markers', line: { color: K.red, width: 2.2 } }]
    .concat(H.map(h => ({ x: [GS[0], GS[GS.length - 1]], y: [h.v, h.v], name: h.nm, mode: 'lines', line: { color: h.c, width: 1.6, dash: h.d } }))),
  lay({ xaxis: AX('Number of series in the training set of the global network (k)', { type: 'log', tickvals: GS, ticktext: GS.map(String) }), yaxis: AX('OWA, M4 Hourly (all 414 series)') }));
  const first = GS.find((k, i) => g[i] < H[0].v);
  out('ml-out', T.ml(HSEL[hs], { g: g.map(v => nf(v, 3)), loc: nf(H[0].v, 3), mlp: nf(H[1].v, 3), arima: nf(H[4].v, 3), first: first || null,
    w10: M4.n_windows['10'], w414: M4.n_windows['414'] }));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  on(['sc-v'], drawScale); P('sc-play', 'sc-v', [0, 1], 1800);
  on(['mr-f'], drawM4res); P('mr-play', 'mr-f', ['Total', 'Hourly'], 1800);
  on(['ef-s'], drawEtsForms); P('ef-play', 'ef-s', [0, 700, 960], 1600);
  on(['t3-i'], drawTrend3); P('t3-play', 't3-i', range(0, D.ex.length - 1, 1), 1600);
  on(['ao-n', 'ao-s'], drawArima); P('ao-play', 'ao-n', range(5, 20, 1), 500);
  on(['ea-h'], drawEtsArima); P('ea-play', 'ea-h', [0, 1, 2], 1600);
  on(['tl-t', 'tl-i'], drawTheta); P('tl-play', 'tl-t', range(1, 5, 0.25), 450);
  on(['tv-h'], drawThetaVar); P('tv-play', 'tv-h', [0, 1, 2], 1600);
  on(['cb-x'], drawComb); P('cb-play', 'cb-x', range(-1, POOL.length - 1, 1), 1300);
  on(['pz-r'], drawPuzzle); P('pz-play', 'pz-r', range(-0.2, 0.9, 0.1), 900);
  on(['md-a', 'md-b'], drawM4data); P('md-play', 'md-a', range(0, NS - 1, 23), 700);
  on(['ss-z'], drawSeas); P('ss-play', 'ss-z', ['1.282', '1.645', '1.96', '2.576'], 1400);
  on(['dc-i'], drawDecomp); P('dc-play', 'dc-i', range(0, NS - 1, 23), 700);
  on(['rp-h'], drawRepl); P('rp-play', 'rp-h', [0, 1, 2], 1600);
  on(['lb-d'], drawLoad); P('lb-play', 'lb-d', [0, 1, 2, 3, 4], 1500);
  on(['lh-d'], drawLoadHour); P('lh-play', 'lh-d', [0, 1, 2, 3, 4], 1500);
  on(['ml-h'], drawMl); P('ml-play', 'ml-h', [0, 1, 2], 1600);
  [drawScale, drawM4res, drawEtsForms, drawTrend3, drawArima, drawEtsArima, drawTheta, drawThetaVar, drawComb, drawPuzzle, drawM4data, drawSeas,
    drawDecomp, drawRepl, drawLoad, drawLoadHour, drawMl].forEach(f => f());
}
window.CH2 = { totals, owa, etsForms, etsArima, thetaFc, combStats, puzzle, seas, decomp, repl, loadScores };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('scale')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
