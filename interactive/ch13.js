// Chapter 13 interactive page (evaluating AI forecasters): one block per data chart of the lecture. The leaderboard
// results (fev-bench, GIFT-Eval, BOOM), the re-computed leaderboard row and the forecasts of the fifteen forecasters of
// Chapters 10-12 come from interactive/ch13_data.js (Quantlets/Ch_13/export_interactive.py); skill scores, ranks,
// aggregation rules, Kendall tau, task and series bootstraps, sign-flip tests, Diebold–Mariano tests with the HLN
// correction, Holm adjustments, coverage and latency summaries are computed in the browser. No forecast is recomputed.
(function () {
'use strict';
const { mean, sum, nf, $, AX: AX0, layout, plot, out, Player, range, quantile, rng } = window.AITSI;
const D = window.CH13_DATA, T = window.CH13_TEXT;
const AX = (t, e) => AX0(t, Object.assign({ zeroline: false }, e));

// ---------------------------------------------------------------- colours of aits_style.py and ch13_compare.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44', light: '#7EA6E0' };
const GCOL = { stat: K.red, fm25: K.blue, fm26: K.green, llm: K.purple };
const LEG = { orientation: 'h', x: 0, xanchor: 'left', y: -0.22, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 }, traceorder: 'normal' };
const lay = extra => layout(Object.assign({ legend: LEG, margin: { l: 60, r: 14, t: 26, b: 44 } }, extra));
const has = id => typeof document !== 'undefined' && document.getElementById && !!document.getElementById(id);
const narrowOf = id => ($(id).clientWidth || 800) < 560;
const setH = (id, h) => { $(id).style.height = h + 'px'; return h; };
const legDot = (name, color, symbol = 'circle') => ({ x: [null], y: [null], mode: 'markers', name, marker: { color, size: 9, symbol }, hoverinfo: 'skip' });
const legBar = (name, color, opacity = 0.45) => ({ x: [null], y: [null], mode: 'lines', name, line: { color, width: 8 }, opacity, hoverinfo: 'skip' });
const legLine = (name, color, width = 2) => ({ x: [null], y: [null], mode: 'lines+markers', name, line: { color, width }, marker: { color, size: 6 }, hoverinfo: 'skip' });
const big = v => Math.round(v).toLocaleString('en');
const setV = (id, s) => { const e = $(id + '-v'); if (e) e.textContent = s; };
const clip = v => Math.min(100, Math.max(0.01, v));
const SUP = { '-': '⁻', 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
function pTxt(p, B) {
  if (!Number.isFinite(p)) return 'no test';
  if (B && p === 0) return `p < ${nf(1 / B, 4)}`;
  if (p >= 0.001) return `p = ${nf(p, 3)}`;
  if (p >= 1e-4) return `p = ${nf(p, 4)}`;
  const e = Math.floor(Math.log10(p)), m = Math.round(p / 10 ** e);
  return `p = ${m} × 10${String(e).split('').map(c => SUP[c]).join('')}`;
}

// ---------------------------------------------------------------- ranks, Kendall tau-b (scipy.stats.kendalltau), Holm, DM
function rankAvg(v, desc) {                                 // pandas rank(method='average')
  const o = v.map((x, i) => i).sort((a, b) => desc ? v[b] - v[a] : v[a] - v[b]), r = new Array(v.length);
  for (let i = 0; i < o.length;) {
    let j = i; while (j + 1 < o.length && v[o[j + 1]] === v[o[i]]) j++;
    for (let k = i; k <= j; k++) r[o[k]] = (i + j) / 2 + 1;
    i = j + 1;
  }
  return r;
}
function erfc(x) {
  const z = Math.abs(x), t = 1 / (1 + 0.5 * z);
  const r = t * Math.exp(-z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (0.27886807
    + t * (-1.13520398 + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277)))))))));
  return x >= 0 ? r : 2 - r;
}
function tieSums(v) {
  const c = {}; v.forEach(x => { c[x] = (c[x] || 0) + 1; });
  let a = 0, b = 0, d = 0, n1 = 0;
  Object.values(c).forEach(t => { a += t * (t - 1); b += t * (t - 1) * (t - 2); d += t * (t - 1) * (2 * t + 5); n1 += t * (t - 1) / 2; });
  return { tie: a, t0: b, t1: d, n1 };
}
function kendall(x, y) {
  const n = x.length; let C = 0, Dc = 0;
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
    const s = Math.sign(x[i] - x[j]) * Math.sign(y[i] - y[j]);
    if (s > 0) C++; else if (s < 0) Dc++;
  }
  const tx = tieSums(x), ty = tieSums(y), n0 = n * (n - 1) / 2, m = n * (n - 1);
  const tau = (C - Dc) / Math.sqrt((n0 - tx.n1) * (n0 - ty.n1));
  const v = (m * (2 * n + 5) - tx.t1 - ty.t1) / 18 + 2 * tx.tie * ty.tie / m + tx.t0 * ty.t0 / (9 * m * (n - 2));
  return { tau, p: erfc(Math.abs((C - Dc) / Math.sqrt(v)) / Math.SQRT2) };
}
function holm(p) {                                          // fm_core.holm
  const m = p.length, o = p.map((x, i) => i).sort((a, b) => p[a] - p[b]), adj = new Array(m);
  let run = 0; o.forEach((i, k) => { run = Math.max(run, (m - k) * p[i]); adj[i] = Math.min(1, run); });
  return adj;
}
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
function dmTest(d, h = 1) {                                 // fm_core.dm_test: HLN correction, t(T - 1)
  const n = d.length, m = sum(d) / n, dc = d.map(v => v - m);
  const hac = (q, bart) => { let v = 0; for (let t = 0; t < n; t++) v += dc[t] * dc[t]; v /= n;
    for (let k = 1; k <= q; k++) { const w = bart ? 1 - k / (q + 1) : 1; let s = 0; for (let t = k; t < n; t++) s += dc[t] * dc[t - k]; v += 2 * w * s / n; }
    return v; };
  let v = hac(h - 1, false); if (v <= 0) v = hac(Math.max(h - 1, 1), true);
  const dm = m / Math.sqrt(v / n), hln = Math.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n) * dm;
  return { T: n, dbar: m, hln, p: v > 0 ? 2 * tsf(Math.abs(hln), n - 1) : NaN };
}
const gmean = a => Math.exp(mean(a.map(Math.log)));

// ================================================================ FEV-BENCH, GIFT-EVAL, BOOM
const F = D.fev, G = D.gift, LB = D.lb, NT = F.tasks.length, ALLT = range(0, NT - 1, 1);
const FN = k => F.names[k] || k;
const LOGR = {};                                            // log of the clipped ratio, fev-bench rule (missing task = 1)
['sql', 'mase'].forEach(m => { LOGR[m] = {}; F.keys.forEach(k => { LOGR[m][k] = F.r[m][k].map(v => v === null ? 0 : Math.log(clip(v))); }); });
const skillOn = (k, met, idx) => { const L = LOGR[met][k]; let s = 0; idx.forEach(i => { s += L[i]; }); return 1 - Math.exp(s / idx.length); };
const skills = (keys, met, idx = ALLT) => keys.map(k => skillOn(k, met, idx));
const GI = Object.fromEntries(G.keys.map((k, i) => [k, i]));
const giftVal = (k, met) => G[met === 'sql' ? 'crps' : 'mase'][GI[k]];
const MET = { sql: ['SQL', 'CRPS'], mase: ['MASE', 'MASE'] };
const PRE = new Set(G.keys.filter((k, i) => G.type[i] === 'pretrained' || G.type[i] === 'zero-shot'));
const CLEAN = new Set([...PRE].filter(k => G.leak[GI[k]] !== 'Yes'));
const rankOf = (keys, vals, key, desc) => Math.trunc(rankAvg(vals, desc)[keys.indexOf(key)]);

// ---------------------------------------------------------------- claims of first place
const CLN = Object.keys(LB.claims);
function claimRanks(met) {
  const sAll = skills(F.keys, met), zs = F.zs, sZs = skills(zs, met);
  const gAll = G.keys, gv = gAll.map(k => giftVal(k, met)), gp = gAll.filter(k => PRE.has(k)), gc = gAll.filter(k => CLEAN.has(k));
  const R = {};
  CLN.forEach(n => { const [f, g] = LB.claims[n];
    R[n] = { fev_all: rankOf(F.keys, sAll, f, true), fev_zs: rankOf(zs, sZs, f, true), gift_all: rankOf(gAll, gv, g, false),
      gift_pre: rankOf(gp, gp.map(k => giftVal(k, met)), g, false), gift_clean: CLEAN.has(g) ? rankOf(gc, gc.map(k => giftVal(k, met)), g, false) : null,
      fev_skill: sAll[F.keys.indexOf(f)], gift: giftVal(g, met) }; });
  const top = (keys, v, desc) => keys[v.indexOf(desc ? Math.max(...v) : Math.min(...v))];
  return { R, n: { fev: F.keys.length, zs: zs.length, gift: gAll.length, pre: gp.length, clean: gc.length },
    top: { fev: FN(top(F.keys, sAll, true)), zs: FN(top(zs, sZs, true)), gift: top(gAll, gv, false), pre: top(gp, gp.map(k => giftVal(k, met)), false) } };
}
function drawClaims() {
  const met = $('cl-m').value, sel = $('cl-k').value, C = claimRanks(met), narrow = narrowOf('cl-c');
  const yv = CLN.map((n, i) => CLN.length - 1 - i), tr = [];
  const P = [[['fev_all', `All ${C.n.fev} entries`, K.red], ['fev_zs', `${C.n.zs} pretrained zero-shot`, K.blue]],
    [['gift_all', `All ${C.n.gift} entries`, K.red], ['gift_pre', `${C.n.pre} pretrained`, K.blue], ['gift_clean', `${C.n.clean} pretrained, no declared leakage`, K.green]]];
  const L = { annotations: [] };
  P.forEach((cols, j) => {
    const a = j ? '2' : '', ya = narrow && j ? 'y2' : 'y';
    cols.forEach(([c, lab, col], q) => {
      const off = 0.18 * (1 - q), x = CLN.map(n => C.R[n][c]);
      tr.push({ x, y: yv.map(y => y + off), xaxis: 'x' + a, yaxis: ya, mode: 'markers+text', type: 'scatter', name: (j ? 'GIFT-Eval: ' : 'fev-bench: ') + lab,
        marker: { color: col, size: CLN.map(n => n === sel ? 11 : 8), line: { color: K.navy, width: CLN.map(n => n === sel ? 1.5 : 0) } },
        text: x.map(v => v === null ? '' : String(v)), textposition: 'middle right', textfont: { size: 10, color: K.navy }, cliponaxis: false,
        hovertemplate: `%{customdata}: rank %{x}<extra>${lab}</extra>`, customdata: CLN });
    });
    L['xaxis' + a] = AX('Rank (1 = best, log scale)', { type: 'log', tickvals: [1, 2, 5, 10, 20, 50, 100], ticktext: ['1', '2', '5', '10', '20', '50', '100'],
      range: [-0.15, Math.log10(Math.max(60, ...CLN.flatMap(n => cols.map(c => C.R[n][c[0]] || 1))) * 1.6)],
      domain: narrow ? [0, 1] : j ? [0.56, 1] : [0, 0.44], anchor: ya });
    L.annotations.push({ text: j ? `GIFT-Eval (relative ${MET[met][1]})` : `fev-bench (skill score, ${MET[met][0]})`, xref: `x${a} domain`, yref: 'paper',
      x: 0.5, y: narrow ? (j ? 0.47 : 1.05) : 1.08, showarrow: false, font: { size: 12, color: K.navy } });
  });
  const yax = d => AX('', { tickvals: yv, ticktext: CLN, range: [-0.6, CLN.length - 0.5], domain: d });
  L.yaxis = yax(narrow ? [0.62, 1] : [0, 1]);
  if (narrow) L.yaxis2 = Object.assign(yax([0.12, 0.44]), { anchor: 'x2' });
  else L.yaxis.anchor = 'x';
  const h = setH('cl-c', narrow ? 640 : 420);
  plot('cl-c', tr, lay(Object.assign(L, { height: h, margin: { l: 10, r: 20, t: 34, b: 30 }, legend: Object.assign({}, LEG, { y: narrow ? -0.04 : -0.2 }) })));
  const r = C.R[sel];
  out('cl-out', T.claims(sel, MET[met], r, C.n, CLN.map(n => `${n} ${C.R[n].fev_all}`).join(', '), CLN.map(n => `${n} ${C.R[n].gift_all}`).join(', '), C.top));
}

// ---------------------------------------------------------------- four aggregation rules
const FULL = F.full, NFULL = FULL.length;
const EXTREME = ALLT.slice().sort((a, b) => Math.max(...FULL.map(k => clip(F.r.sql[k][b]))) - Math.max(...FULL.map(k => clip(F.r.sql[k][a]))));
const RULES = ['Skill score (geometric mean)', 'Arithmetic mean of ratios', 'Average rank', 'Win rate'];
function aggRules(idx) {
  const n = idx.length, m = NFULL;
  const gm = FULL.map(k => skillOn(k, 'sql', idx));
  const am = FULL.map(k => 1 - mean(idx.map(i => clip(F.r.sql[k][i]))));
  const rs = new Array(m).fill(0);
  idx.forEach(i => { const rk = rankAvg(FULL.map(k => F.r.sql[k][i]), false); rk.forEach((v, j) => { rs[j] += v; }); });
  const ar = rs.map(v => v / n), wr = rs.map(v => (m * n - v) / (n * (m - 1)));
  const R = [rankAvg(gm, true), rankAvg(am, true), rankAvg(ar, false), rankAvg(wr, true)];
  const tau = {};
  for (let a = 0; a < 4; a++) for (let b = a + 1; b < 4; b++) tau[`${a}|${b}`] = kendall(R[a], R[b]).tau;
  const first = R.map(r => FN(FULL[r.indexOf(Math.min(...r))]));
  return { gm, R, tau, first };
}
const AGG0 = aggRules(ALLT);
const TOP12 = FULL.map((k, j) => j).sort((a, b) => AGG0.gm[b] - AGG0.gm[a]).slice(0, 12);
const PAL12 = [K.blue, K.red, K.green, K.amber, K.purple, K.orange, K.teal, K.light, K.crimson, K.green, K.blue, K.red];
function drawAgg() {
  const x = +$('ag-x').value, idx = ALLT.filter(i => !EXTREME.slice(0, x).includes(i)), A = aggRules(idx), narrow = narrowOf('ag-c');
  setV('ag-x', x ? `${x} (${idx.length} tasks)` : `none (${NT} tasks)`);
  const xs = [0, 1, 2, 3], tr = [], ann = [];
  TOP12.forEach((j, q) => {
    const c = PAL12[q], y = A.R.map(r => r[j]), nm = FN(FULL[j]);
    tr.push({ x: xs, y, mode: 'lines+markers', line: { color: c, width: 1.6 }, marker: { color: c, size: 6 }, name: nm, showlegend: false,
      hovertemplate: `${nm}<br>%{text}: rank %{y}<extra></extra>`, text: RULES });
    ann.push({ x: 3, y: y[3], text: nm, xanchor: 'left', xshift: 6, showarrow: false, font: { size: narrow ? 9 : 10, color: c } });
    if (!narrow) ann.push({ x: 0, y: y[0], text: nm, xanchor: 'right', xshift: -6, showarrow: false, font: { size: 10, color: c } });
  });
  const ymax = Math.max(...TOP12.flatMap(j => A.R.map(r => r[j])));
  const h = setH('ag-c', narrow ? 460 : 420);
  plot('ag-c', tr, lay({ height: h, annotations: ann, margin: { l: narrow ? 40 : 60, r: narrow ? 92 : 20, t: 16, b: 50 },
    xaxis: AX('', { tickvals: xs, ticktext: narrow ? ['Skill<br>score', 'Mean of<br>ratios', 'Average<br>rank', 'Win<br>rate'] : ['Skill score<br>(geometric mean)', 'Arithmetic mean<br>of ratios', 'Average rank', 'Win rate'],
      range: narrow ? [-0.3, 3.2] : [-1.25, 4.25] }),
    yaxis: AX(`Rank among the ${NFULL} entries with all tasks`, { autorange: false, range: [ymax + 1, 0.4], dtick: 2, tick0: 1 }) }));
  const sh = TOP12.map(j => { const v = A.R.map(r => r[j]); return [Math.max(...v) - Math.min(...v), FN(FULL[j])]; }).sort((a, b) => b[0] - a[0])[0];
  const lt = EXTREME[0], lmax = Math.max(...FULL.map(k => clip(F.r.sql[k][lt])));
  out('ag-out', T.agg(idx.length, NFULL, Object.entries(A.tau).map(([p, v]) => { const [a, b] = p.split('|'); return `${RULES[a].split(' (')[0].toLowerCase()} | ${RULES[b].toLowerCase()} ${nf(v, 3)}`; }).join('; '),
    RULES.map((r, i) => `${r.split(' (')[0].toLowerCase()} ${A.first[i]}`).join(', '), sh[0], sh[1], x ? EXTREME.slice(0, x).map(i => F.tasks[i]).join(', ') : null, F.tasks[lt], nf(lmax, 1)));
}

// ---------------------------------------------------------------- fev-bench against GIFT-Eval
const AGN = LB.agree, FMSET = new Set(LB.fm);
const LABELS = ['Chronos-3 large', 'Chronos-2', 'TimesFM-2.5', 'ChakraTS-OS-10M', 'Seasonal naive', 'TimesFM-3'];
function agreeOn(met, nmax) {
  const fs = AGN.map(n => skillOn(LB.same[n][0], met, ALLT));
  const order = AGN.map((n, i) => i).sort((a, b) => fs[b] - fs[a]).slice(0, nmax);
  const names = AGN.filter((n, i) => order.includes(i)), f = names.map(n => fs[AGN.indexOf(n)]), g = names.map(n => giftVal(LB.same[n][1], met));
  const rf = rankAvg(f, true), rg = rankAvg(g, false), kt = kendall(rf, rg);
  let mx = -1, mm = '';
  names.forEach((n, i) => { const d = Math.abs(rf[i] - rg[i]); if (d > mx) { mx = d; mm = n; } });
  return { names, rf, rg, tau: kt.tau, p: kt.p, top1f: names[rf.indexOf(1)], top1g: names[rg.indexOf(Math.min(...rg))], mx, mm };
}
function drawAgree() {
  const met = $('ar-m').value, nmax = +$('ar-n').value, A = agreeOn(met, nmax), n = A.names.length, narrow = narrowOf('ar-c');
  setV('ar-n', `${nmax} of ${AGN.length}`);
  const grp = fm => A.names.map((nm, i) => i).filter(i => FMSET.has(A.names[i]) === fm);
  const pts = (fm, col, name) => { const ii = grp(fm);
    return { x: ii.map(i => A.rf[i]), y: ii.map(i => A.rg[i]), mode: 'markers', name, marker: { color: col, size: 8 }, text: ii.map(i => A.names[i]),
      hovertemplate: '%{text}<br>fev-bench rank %{x}, GIFT-Eval rank %{y}<extra></extra>' }; };
  const ann = A.names.map((nm, i) => [nm, i]).filter(([nm]) => LABELS.includes(nm)).map(([nm, i]) => ({ x: A.rf[i], y: A.rg[i], text: nm, showarrow: false,
    xanchor: A.rf[i] > n * 0.7 ? 'right' : 'left', xshift: A.rf[i] > n * 0.7 ? -7 : 7, yshift: 7, font: { size: 10, color: K.navy } }));
  const h = setH('ar-c', narrow ? 430 : 400);
  plot('ar-c', [{ x: [1, n], y: [1, n], mode: 'lines', name: 'Same rank on both benchmarks', line: { color: K.navy, width: 1, dash: 'dash' } },
    pts(false, K.red, 'Statistical and deep baselines'), pts(true, K.blue, 'Pretrained foundation models')],
  lay({ height: h, annotations: ann, xaxis: AX(`Rank on fev-bench (skill score, ${MET[met][0]})`, { range: [0, n + 2] }),
    yaxis: AX(`Rank on GIFT-Eval (relative ${MET[met][1]})`, { range: [0, n + 2] }), legend: Object.assign({}, LEG, { y: narrow ? -0.24 : -0.17 }) }));
  out('ar-out', T.agree(n, MET[met], nf(A.tau, 3), pTxt(A.p), A.top1f, A.top1g, A.mx, A.mm));
}

// ---------------------------------------------------------------- three benchmarks
const BN = LB.bump, BCOL = n => n.startsWith('Toto') ? K.purple : ['Chronos-2', 'Chronos-Bolt', 'TimesFM-2.5', 'Moirai-2'].includes(n) ? K.blue : K.red;
function bumpRanks(met) {
  const f = BN.map(n => -skillOn(LB.same[n][0], met, ALLT)), g = BN.map(n => giftVal(LB.same[n][1], met));
  const o = met === 'sql' ? ['crps', 'mase'] : ['mase', 'crps'], b = BN.map(n => LB.boom[n][o[0]] + 1e-6 * LB.boom[n][o[1]]);
  const R = [rankAvg(f, false), rankAvg(g, false), rankAvg(b, false)];
  const tau = [[0, 1], [0, 2], [1, 2]].map(([a, c]) => kendall(R[a], R[c]).tau);
  return { R, tau, top: R.map(r => BN[r.indexOf(1)]) };
}
function drawBump() {
  const met = $('bp-m').value, sel = $('bp-k').value, B = bumpRanks(met), narrow = narrowOf('bp-c'), tr = [], ann = [];
  BN.forEach((n, i) => {
    const y = B.R.map(r => r[i]), on = sel === 'all' || sel === n, c = BCOL(n);
    tr.push({ x: [0, 1, 2], y, mode: 'lines+markers', line: { color: c, width: sel === n ? 3.2 : 1.6 }, marker: { color: c, size: sel === n ? 9 : 6 },
      opacity: on ? 1 : 0.3, showlegend: false, hovertemplate: `${n}<br>rank %{y}<extra></extra>` });
    ann.push({ x: 2, y: y[2], text: n, xanchor: 'left', xshift: 6, showarrow: false, font: { size: narrow ? 9 : 10, color: c }, opacity: on ? 1 : 0.4 });
    if (!narrow) ann.push({ x: 0, y: y[0], text: n, xanchor: 'right', xshift: -6, showarrow: false, font: { size: 10, color: c }, opacity: on ? 1 : 0.4 });
  });
  const h = setH('bp-c', narrow ? 460 : 440);
  plot('bp-c', tr.concat([legLine('Toto family (Datadog, publisher of BOOM)', K.purple), legLine('Other foundation models', K.blue), legLine('Statistical baselines', K.red)]),
    lay({ height: h, annotations: ann, margin: { l: narrow ? 40 : 56, r: narrow ? 90 : 20, t: 16, b: 40 },
      xaxis: AX('', { tickvals: [0, 1, 2], ticktext: ['fev-bench', 'GIFT-Eval', 'BOOM'], range: narrow ? [-0.25, 2.2] : [-0.95, 2.95] }),
      yaxis: AX(`Rank by ${met === 'sql' ? 'probabilistic' : 'point'} score (1 = best)`, { autorange: false, range: [BN.length + 0.6, 0.4], dtick: 2, tick0: 1 }),
      legend: Object.assign({}, LEG, { y: narrow ? -0.12 : -0.1 }) }));
  out('bp-out', T.bump(BN.length, met === 'sql' ? 'probabilistic' : 'point', B.tau.map(v => nf(v, 3)), B.top,
    sel === 'all' ? null : [sel, ...B.R.map(r => r[BN.indexOf(sel)])]));
}

// ---------------------------------------------------------------- task bootstrap of the ranking
const BOOT_B = 2000, TOPK = 10;
const SK_FULL = FULL.map(k => skillOn(k, 'sql', ALLT));
const TOP10 = FULL.map((k, j) => j).sort((a, b) => SK_FULL[b] - SK_FULL[a]).slice(0, TOPK).map(j => FULL[j]);
function bootRanks(nt, B = BOOT_B, seed = 2026) {
  const u = rng(seed).u, L = TOP10.map(k => LOGR.sql[k]), ranks = TOP10.map(() => []), p1 = new Array(TOPK).fill(0);
  for (let b = 0; b < B; b++) {
    const s = new Array(TOPK).fill(0);
    for (let t = 0; t < nt; t++) { const i = Math.floor(u() * NT); for (let j = 0; j < TOPK; j++) s[j] += L[j][i]; }
    for (let j = 0; j < TOPK; j++) { let r = 1; for (let q = 0; q < TOPK; q++) if (s[q] < s[j]) r++; ranks[j].push(r); if (r === 1) p1[j]++; }
  }
  return TOP10.map((k, j) => ({ k, p1: p1[j] / B, lo: Math.trunc(quantile(ranks[j], 0.05)), hi: Math.trunc(quantile(ranks[j], 0.95)) }));
}
function drawBoot() {
  const nt = +$('bt-n').value, R = bootRanks(nt), narrow = narrowOf('bt-c'), y = R.map((r, j) => TOPK - 1 - j);
  setV('bt-n', `${nt}`);
  const tr = R.map((r, j) => ({ x: [r.lo - (r.lo === r.hi ? 0.06 : 0), r.hi + (r.lo === r.hi ? 0.06 : 0)], y: [y[j], y[j]], mode: 'lines', line: { color: K.blue, width: 8 }, opacity: 0.45,
    showlegend: false, hovertemplate: `${FN(r.k)}: 90% interval of the rank ${r.lo}–${r.hi}<extra></extra>` }));
  tr.push({ x: R.map((r, j) => j + 1), y, mode: 'markers', marker: { color: K.red, size: 9 }, showlegend: false, text: R.map(r => FN(r.k)), hovertemplate: '%{text}: rank %{x} on the 100 tasks<extra></extra>' });
  const ann = R.filter(r => r.p1 > 0).map(r => ({ x: r.hi, y: y[R.indexOf(r)], text: `P(rank 1) = ${nf(r.p1, 3)}`, xanchor: 'left', xshift: 9, showarrow: false, font: { size: 10.5, color: K.navy } }));
  const h = setH('bt-c', narrow ? 420 : 380);
  plot('bt-c', tr.concat([legBar('90% bootstrap interval of the rank', K.blue), legDot(`Rank on the ${NT} tasks`, K.red)]),
    lay({ height: h, annotations: ann, margin: { l: 10, r: 14, t: 16, b: 44 }, xaxis: AX('Rank by fev-bench skill score (SQL)', { range: [0.5, TOPK + 2.2], tickvals: range(1, TOPK, 1) }),
      yaxis: AX('', { tickvals: y, ticktext: R.map(r => FN(r.k)), range: [-0.6, TOPK - 0.4] }), legend: Object.assign({}, LEG, { y: narrow ? -0.2 : -0.17 }) }));
  out('bt-out', T.boot(nt, BOOT_B, FN(TOP10[0]), nf(SK_FULL[FULL.indexOf(TOP10[0])], 4), FN(TOP10[1]), nf(SK_FULL[FULL.indexOf(TOP10[1])], 4),
    nf(100 * (SK_FULL[FULL.indexOf(TOP10[0])] - SK_FULL[FULL.indexOf(TOP10[1])]), 2), nf(100 * (SK_FULL[FULL.indexOf(TOP10[0])] - SK_FULL[FULL.indexOf(TOP10[TOPK - 1])]), 2),
    R.filter(r => r.p1 > 0).map(r => `${FN(r.k)} ${nf(r.p1, 3)}`).join(', '), R.map(r => `${FN(r.k)} ${r.lo}–${r.hi}`).join(', ')));
}

// ---------------------------------------------------------------- lead of the leader: paired task bootstrap, sign-flip test, Holm
const PERM = (() => { const u = rng(13).u, p = ALLT.slice(); for (let i = p.length - 1; i > 0; i--) { const j = Math.floor(u() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } return p; })();
function gapTests(nt) {
  const idx = nt >= NT ? ALLT : PERM.slice(0, nt), n = idx.length, lead = TOP10[0], rest = TOP10.slice(1);
  const Ll = idx.map(i => LOGR.sql[lead][i]), u = rng(2026).u, B = 2000, BS = 10000;
  const bi = Array.from({ length: B }, () => Array.from({ length: n }, () => Math.floor(u() * n)));
  const sg = Array.from({ length: BS }, () => Array.from({ length: n }, () => u() < 0.5 ? -1 : 1));
  const R = rest.map(k => {
    const Lk = idx.map(i => LOGR.sql[k][i]), d = Lk.map((v, i) => v - Ll[i]);
    const gap = Math.exp(mean(Lk)) - Math.exp(mean(Ll));
    const bs = bi.map(ii => { let a = 0, c = 0; ii.forEach(i => { a += Lk[i]; c += Ll[i]; }); return Math.exp(a / n) - Math.exp(c / n); });
    const tobs = Math.abs(mean(d)); let cnt = 0;
    sg.forEach(s => { let m = 0; for (let i = 0; i < n; i++) m += s[i] * d[i]; if (Math.abs(m / n) >= tobs - 1e-15) cnt++; });
    return { k, gap, lo: quantile(bs, 0.025), hi: quantile(bs, 0.975), p: cnt / BS, wins: d.filter(v => v > 0).length };
  });
  holm(R.map(r => r.p)).forEach((a, i) => { R[i].ph = a; });
  const sk = TOP10.map(k => skillOn(k, 'sql', idx));
  return { R, n, lead, BS, leadFirst: sk[0] === Math.max(...sk) };
}
function drawGap() {
  const nt = +$('gp-n').value, G2 = gapTests(nt), R = G2.R, y = R.map((r, j) => R.length - 1 - j), narrow = narrowOf('gp-c');
  setV('gp-n', nt >= NT ? `all ${NT}` : `${nt} (random subset)`);
  const tr = R.map((r, j) => ({ x: [100 * r.lo, 100 * r.hi], y: [y[j], y[j]], mode: 'lines', line: { color: K.blue, width: 8 }, opacity: 0.45, showlegend: false,
    hovertemplate: `${FN(r.k)}: 95% interval ${nf(100 * r.lo, 2)} to ${nf(100 * r.hi, 2)} points<extra></extra>` }));
  tr.push({ x: R.map(r => 100 * r.gap), y, mode: 'markers', marker: { color: R.map(r => r.ph < 0.05 ? K.red : K.blue), size: 9 }, showlegend: false,
    text: R.map(r => `${FN(r.k)}: lead ${nf(100 * r.gap, 2)} points, Holm-adjusted ${pTxt(r.ph, G2.BS)}`), hovertemplate: '%{text}<extra></extra>' });
  const h = setH('gp-c', narrow ? 430 : 380);
  plot('gp-c', tr.concat([legBar('95% task-bootstrap interval', K.blue), legDot('Difference significant (Holm, 5%)', K.red), legDot('Not significant (Holm, 5%)', K.blue)]),
    lay({ height: h, margin: { l: 10, r: 14, t: 16, b: 44 }, shapes: [{ type: 'line', xref: 'x', yref: 'paper', x0: 0, x1: 0, y0: 0, y1: 1, line: { color: K.navy, width: 1, dash: 'dash' } }],
      xaxis: AX(narrow ? `Lead of ${FN(G2.lead)} (points of skill)` : `Skill-score lead of ${FN(G2.lead)} (points of SQL skill)`, { range: [Math.min(-0.25, ...R.map(r => 100 * r.lo)) - 0.1, Math.max(...R.map(r => 100 * r.hi)) + 0.15] }), yaxis: AX('', { tickvals: y, ticktext: R.map(r => FN(r.k)), range: [-0.6, R.length - 0.4] }),
      legend: Object.assign({}, LEG, { y: narrow ? -0.24 : -0.17 }) }));
  const r0 = R[0];
  out('gp-out', T.gap(G2.n, FN(G2.lead), FN(r0.k), nf(100 * r0.gap, 2), nf(100 * r0.lo, 2), nf(100 * r0.hi, 2), pTxt(r0.p, G2.BS), pTxt(r0.ph, G2.BS), r0.wins,
    R.filter(r => r.ph < 0.05).length, R.length, R.filter(r => r.ph >= 0.05).map(r => FN(r.k)).join(', '), G2.leadFirst));
}

// ---------------------------------------------------------------- re-computed leaderboard row
const RP = D.rep, RPT = RP.tasks;
const RPM = { sql: ['sql_pub', 'sql_rep', 'SQL of Chronos-Bolt (base) on the task', 3], mase: ['mase_pub', 'mase_rep', 'MASE of Chronos-Bolt (base) on the task', 3],
  sn: ['sn_mase_pub', 'sn_mase_rep', 'MASE of the seasonal naive forecast on the task', 3], secs: ['secs_pub', 'secs_rep', 'Seconds of inference on the task', 2] };
const relSkill = (a, b) => 1 - gmean(a.map((v, i) => clip(v / b[i])));
function repStats() {
  const V = RPT.map(t => RP.v[t]), dif = V.map(v => Math.abs(v.sql_rep / v.sql_pub - 1));
  const imax = dif.indexOf(Math.max(...dif));
  return { skRep: relSkill(V.map(v => v.sql_rep), V.map(v => v.sn_sql_pub)), skPub: relSkill(V.map(v => v.sql_pub), V.map(v => v.sn_sql_pub)),
    smRep: relSkill(V.map(v => v.mase_rep), V.map(v => v.sn_mase_rep)), smPub: relSkill(V.map(v => v.mase_pub), V.map(v => v.sn_mase_pub)),
    mad: mean(dif), max: dif[imax], tmax: RP.short[RPT[imax]], nfc: sum(V.map(v => v.n_fc)), sRep: sum(V.map(v => v.secs_rep)), sPub: sum(V.map(v => v.secs_pub)) };
}
function drawRep() {
  const m = $('rp-m').value, t = $('rp-t').value, [kp, kr, xl, dd] = RPM[m], narrow = narrowOf('rp-c');
  const lab = RPT.map(x => RP.short[x]), y = RPT.map((x, i) => RPT.length - 1 - i);
  const bar = (k, name, col, off) => ({ type: 'bar', orientation: 'h', x: RPT.map(x => RP.v[x][k]), y: y.map(v => v + off), width: 0.38, name,
    marker: { color: col, line: { color: K.navy, width: RPT.map(x => x === t ? 1.6 : 0) } }, hovertemplate: `%{customdata}: %{x:.${dd}f}<extra>${name}</extra>`, customdata: lab });
  const h = setH('rp-c', narrow ? 420 : 380);
  plot('rp-c', [bar(kp, 'Published (fev-bench, 11 December 2026)', K.blue, 0.2), bar(kr, 'Re-computed on one laptop', K.red, -0.2)],
    lay({ height: h, margin: { l: 10, r: 14, t: 16, b: 44 }, bargap: 0, xaxis: AX(xl), yaxis: AX('', { tickvals: y, ticktext: lab, range: [-0.6, RPT.length - 0.4] }),
      legend: Object.assign({}, LEG, { y: narrow ? -0.2 : -0.17 }) }));
  const v = RP.v[t], S = repStats();
  out('rp-out', T.rep(RP.short[t], xl.split(' on the task')[0], nf(v[kp], dd), nf(v[kr], dd), nf(100 * (v[kr] / v[kp] - 1), 2), v.n_fc,
    nf(100 * S.mad, 2), nf(100 * S.max, 1), S.tmax, nf(100 * S.skRep, 1), nf(100 * S.skPub, 1), nf(100 * S.smRep, 1), nf(100 * S.smPub, 1), S.nfc, RPT.length,
    nf(S.sRep, 1), nf(S.sPub, 1)));
}

// ---------------------------------------------------------------- leakage: ranks on the tasks not seen in training
const LEAKED = Object.keys(F.share).filter(k => F.share[k] >= 0.05).sort((a, b) => F.share[b] - F.share[a]);
function leakRanks(met, mode) {
  const sAll = skills(F.keys, met), out_ = {};
  LEAKED.forEach(k => {
    const seen = new Set(F.seen[k]), keep = ALLT.filter(i => !seen.has(i)), rAll = rankOf(F.keys, sAll, k, true);
    if (mode === 'seen') { out_[k] = { all: rAll, clean: rankOf(F.keys, skills(F.keys, met, keep), k, true), n: keep.length }; return; }
    const u = rng(7).u, rr = [];
    for (let b = 0; b < 200; b++) {
      const p = ALLT.slice(); for (let i = p.length - 1; i > 0; i--) { const j = Math.floor(u() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; }
      const idx = p.slice(0, keep.length); rr.push(rankOf(F.keys, skills(F.keys, met, idx), k, true));
    }
    out_[k] = { all: rAll, clean: mean(rr), lo: quantile(rr, 0.05), hi: quantile(rr, 0.95), n: keep.length };
  });
  return out_;
}
const LEAK_CACHE = {};
function drawLeak() {
  const met = $('lk-m').value, mode = $('lk-r').value, sel = $('lk-k').value, key = met + mode;
  const R = LEAK_CACHE[key] || (LEAK_CACHE[key] = leakRanks(met, mode)), narrow = narrowOf('lk-c'), y = LEAKED.map((k, i) => LEAKED.length - 1 - i);
  const ann = LEAKED.map((k, i) => ({ x: R[k].clean, y: y[i], ax: R[k].all, ay: y[i], axref: 'x', ayref: 'y', showarrow: true, arrowhead: 2, arrowsize: 1, arrowwidth: 1.3, arrowcolor: K.navy, text: '' }));
  if (!narrow) LEAKED.forEach((k, i) => ann.push({ x: Math.max(R[k].all, R[k].hi || R[k].clean, R[k].clean), y: y[i], text: `${Math.round(100 * F.share[k])}% of tasks seen in training`, xanchor: 'left', xshift: 10, showarrow: false, font: { size: 10.5, color: K.navy } }));
  const tr = [];
  if (mode === 'random') LEAKED.forEach((k, i) => tr.push({ x: [R[k].lo, R[k].hi], y: [y[i], y[i]], mode: 'lines', line: { color: K.blue, width: 8 }, opacity: 0.35, showlegend: false, hoverinfo: 'skip' }));
  const sz = LEAKED.map(k => k === sel ? 12 : 9);
  tr.push({ x: LEAKED.map(k => R[k].all), y, mode: 'markers', name: `All ${NT} tasks (as published)`, marker: { color: K.red, size: sz }, text: LEAKED.map(FN), hovertemplate: '%{text}: rank %{x}<extra></extra>' });
  tr.push({ x: LEAKED.map(k => R[k].clean), y, mode: 'markers', name: mode === 'seen' ? 'Only the tasks the model did not see' : 'Same number of random tasks removed (mean of 200 draws)',
    marker: { color: K.blue, size: sz }, text: LEAKED.map(FN), hovertemplate: '%{text}: rank %{x:.1f}<extra></extra>' });
  if (mode === 'random') tr.push(legBar('5%–95% of the 200 draws', K.blue, 0.35));
  const h = setH('lk-c', narrow ? 380 : 340);
  plot('lk-c', tr, lay({ height: h, annotations: ann, margin: { l: 10, r: 14, t: 16, b: 44 },
    xaxis: AX(`Rank among the ${F.keys.length} fev-bench entries (1 = best)`, { range: [narrow ? 25 : 30, F.keys.length + (narrow ? 4 : 14)] }),
    yaxis: AX('', { tickvals: y, ticktext: LEAKED.map(FN), range: [-0.6, LEAKED.length - 0.4] }), legend: Object.assign({}, LEG, { y: narrow ? -0.26 : -0.22 }) }));
  const r = R[sel], ng = G.leak.filter(v => v === 'Yes').length;
  out('lk-out', T.leak(FN(sel), Math.round(100 * F.share[sel]), MET[met][0], r.all, mode === 'seen' ? String(r.clean) : nf(r.clean, 1), r.n, mode,
    mode === 'random' ? `${nf(r.lo, 0)}–${nf(r.hi, 0)}` : null, LEAKED.map(k => `${FN(k)} ${R[k].all} → ${mode === 'seen' ? R[k].clean : nf(R[k].clean, 1)}`).join(', '), ng, G.keys.length));
}

// ================================================================ THE FIFTEEN FORECASTERS OF CHAPTERS 10-12
const CM = D.cmp, SER = CM.series, MK = CM.models, SH = CM.short, NM = CM.names, SM = CM.shortm;
const meanPo = (met, s, k) => mean(CM.po[met][s][k]);
const relS = (met, s, k) => meanPo(met, s, k) / meanPo(met, s, 'snaive');
const relAgg = (met, ss) => MK.map(k => gmean(ss.map(s => relS(met, s, k))));
function boardBoot(met, ss, B = 2000) {
  const u = rng(2026).u, L = ss.map(s => MK.map(k => Math.log(relS(met, s, k)))), gb = MK.map(() => []), p1 = new Array(MK.length).fill(0), n = ss.length;
  for (let b = 0; b < B; b++) {
    const g = new Array(MK.length).fill(0);
    for (let t = 0; t < n; t++) { const i = Math.floor(u() * n); for (let j = 0; j < MK.length; j++) g[j] += L[i][j]; }
    let best = 0; for (let j = 0; j < MK.length; j++) { g[j] = Math.exp(g[j] / n); gb[j].push(g[j]); if (g[j] < g[best]) best = j; }
    p1[best]++;
  }
  return MK.map((k, j) => ({ k, lo: quantile(gb[j], 0.05), hi: quantile(gb[j], 0.95), p1: p1[j] / B }));
}
const MLAB = { sql: 'SQL', mase: 'MASE' };
function drawBoard() {
  const met = $('cb-m').value, x = $('cb-x').value, ss = SER.filter(s => s !== x), A = relAgg(met, ss), Bt = boardBoot(met, ss), narrow = narrowOf('cb-c');
  const order = MK.map((k, j) => j).sort((a, b) => A[a] - A[b]), y = order.map((j, i) => order.length - 1 - i);
  const tr = order.map((j, i) => ({ x: [Bt[j].lo, Bt[j].hi], y: [y[i], y[i]], mode: 'lines', line: { color: GCOL[CM.group[MK[j]]], width: 8 }, opacity: 0.4, showlegend: false,
    hovertemplate: `${NM[MK[j]]}: 90% interval ${nf(Bt[j].lo, 3)}–${nf(Bt[j].hi, 3)}<extra></extra>` }));
  tr.push({ x: order.map(j => A[j]), y, mode: 'markers', marker: { color: order.map(j => GCOL[CM.group[MK[j]]]), size: 9 }, showlegend: false, text: order.map(j => NM[MK[j]]),
    hovertemplate: '%{text}: %{x:.3f}<extra></extra>' });
  Object.keys(GCOL).forEach(g => tr.push(Object.assign(legLine(CM.glab[g].replace('-', '–'), GCOL[g], 6), { marker: { color: GCOL[g], size: 8 } })));
  const h = setH('cb-c', narrow ? 560 : 470);
  plot('cb-c', tr, lay({ height: h, margin: { l: 10, r: 14, t: 16, b: 44 }, shapes: [{ type: 'line', xref: 'x', yref: 'paper', x0: 1, x1: 1, y0: 0, y1: 1, line: { color: K.navy, width: 1, dash: 'dash' } }],
    xaxis: AX(narrow ? `Relative ${MLAB[met]}, geometric mean, ${ss.length} series` : `${MLAB[met]} relative to the seasonal naive, geometric mean over ${ss.length} series`), yaxis: AX('', { tickvals: y, ticktext: order.map(j => NM[MK[j]]), range: [-0.6, MK.length - 0.4] }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.14 : -0.13 }) }));
  const best = ss.map(s => { const r = MK.map(k => relS(met, s, k)); return NM[MK[r.indexOf(Math.min(...r))]]; });
  out('cb-out', T.board(MLAB[met], ss.length, x === 'none' ? null : SH[x], order.slice(0, 6).map(j => `${NM[MK[j]]} ${nf(A[j], 3)}`).join(', '),
    nf(A[MK.indexOf('llmtime')], 3), nf(A[MK.indexOf('arima')], 3),
    MK.map((k, j) => j).filter(j => Bt[j].p1 > 0).sort((a, b) => Bt[b].p1 - Bt[a].p1).map(j => `${NM[MK[j]]} ${nf(Bt[j].p1, 3)}`).join(', '),
    new Set(best).size, ss.map((s, i) => `${SH[s]} ${best[i]}`).join(', ')));
}

// ---------------------------------------------------------------- DM tests against the best model of each series
function dmSeries(met, s) {
  const m = MK.map(k => meanPo(met, s, k)), bi = m.indexOf(Math.min(...m)), best = MK[bi], others = MK.filter(k => k !== best);
  const R = {}; others.forEach(k => { R[k] = dmTest(CM.po[met][s][k].map((v, i) => v - CM.po[met][s][best][i]), CM.lags[s]); });
  holm(others.map(k => R[k].p)).forEach((a, i) => { R[others[i]].ph = a; });
  const second = others.slice().sort((a, b) => m[MK.indexOf(a)] - m[MK.indexOf(b)])[0];
  return { best, R, second, T: CM.po[met][s][best].length };
}
function claimTests(met) {
  const A = relAgg(met, SER), lead = CM.claimants.slice().sort((a, b) => A[MK.indexOf(a)] - A[MK.indexOf(b)])[0];
  const t = []; SER.forEach(s => CM.claimants.forEach(k => { if (k !== lead) t.push(dmTest(CM.po[met][s][k].map((v, i) => v - CM.po[met][s][lead][i]), CM.lags[s])); }));
  const adj = holm(t.map(r => r.p));
  return { lead: NM[lead], n: t.length, raw: t.filter(r => r.p < 0.05).length, holm: adj.filter(a => a < 0.05).length, lower: t.filter(r => r.dbar > 0).length };
}
function heat(id, Z, txt, bold, rowLab, colLab, zmax, scale, narrow, title, short) {
  // rows = series, columns = models on wide screens; transposed on phones
  const tz = a => a[0].map((_, j) => a.map(r => r[j]));
  const z = narrow ? tz(Z) : Z, t = narrow ? tz(txt) : txt, b = narrow ? tz(bold) : bold, yl = narrow ? colLab : rowLab, xl = narrow ? rowLab : colLab;
  const ann = []; t.forEach((r, i) => r.forEach((s, j) => ann.push({ x: j, y: i, text: b[i][j] ? `<b>${s}</b>` : s, showarrow: false,
    font: { size: narrow ? 9 : 9.5, color: s === 'best' ? K.red : (z[i][j] > 0.6 * zmax ? '#FFFFFF' : K.navy) } })));
  const h = setH(id, narrow ? 600 : 330);
  plot(id, [{ type: 'heatmap', z, x: xl.map((_, j) => j), y: yl.map((_, i) => i), zmin: 0, zmax, colorscale: scale, showscale: false, xgap: 1, ygap: 1,
    hovertemplate: '%{text}<extra></extra>', text: z.map((r, i) => r.map((v, j) => `${yl[i]} · ${xl[j]}: ${t[i][j]}`)) }],
  lay({ height: h, annotations: ann.concat([{ text: narrow ? short : title, xref: 'paper', yref: 'paper', x: 0, y: 1.02, yanchor: 'bottom', xanchor: 'left', showarrow: false, font: { size: 11, color: K.navy } }]),
    margin: { l: 10, r: 10, t: narrow ? 50 : 34, b: 10 }, xaxis: AX('', { tickvals: xl.map((_, j) => j), ticktext: xl, tickangle: narrow ? -40 : -40, side: 'bottom' }),
    yaxis: AX('', { tickvals: yl.map((_, i) => i), ticktext: yl, autorange: 'reversed' }) }));
}
const BLUES = [[0, '#F7FBFF'], [0.25, '#C6DBEF'], [0.5, '#6BAED6'], [0.75, '#2171B5'], [1, '#08306B']];
function drawDm() {
  const met = $('cd-m').value, sel = $('cd-s').value, narrow = narrowOf('cd-c');
  const S = SER.map(s => dmSeries(met, s));
  const vals = S.flatMap(r => Object.values(r.R).map(x => Math.abs(x.hln))).sort((a, b) => a - b), lim = quantile(vals, 0.95);
  const Z = S.map(r => MK.map(k => k === r.best ? 0 : Math.min(lim, Math.max(0, r.R[k].hln))));
  const txt = S.map(r => MK.map(k => k === r.best ? 'best' : nf(r.R[k].hln, 1) + (r.R[k].ph < 0.05 ? '*' : '')));
  const bold = S.map(r => MK.map(k => k === r.best));
  heat('cd-c', Z, txt, bold, SER.map(s => SH[s]), MK.map(k => SM[k]), lim, BLUES, narrow, `DM statistic against the best model of the series (${MLAB[met]}); * Holm-adjusted p < 0.05`,
    `DM statistic against the best model (${MLAB[met]});<br>* Holm-adjusted p < 0.05`);
  const r = S[SER.indexOf(sel)], q = r.R[r.second], ns = Object.keys(r.R).filter(k => r.R[k].ph >= 0.05), C = claimTests(met);
  out('cd-out', T.dm(SH[sel], r.T, MLAB[met], NM[r.best], NM[r.second], nf(q.hln, 2), pTxt(q.p), pTxt(q.ph), ns.length, MK.length - 1, ns.map(k => NM[k]).join(', '),
    C, CM.lags[sel]));
}

// ---------------------------------------------------------------- model confidence sets
function drawMcs() {
  const met = $('cm-m').value, a = +$('cm-a').value, narrow = narrowOf('cm-c');
  setV('cm-a', nf(a, 2));
  const P = SER.map(s => MK.map(k => CM.mcs[met][s][k]));
  heat('cm-c', P.map(r => r.map(p => p >= a ? 1 : 0)), P.map(r => r.map(p => nf(p, 2))), P.map(r => r.map(p => p >= a)), SER.map(s => SH[s]), MK.map(k => SM[k]), 1,
    [[0, 'rgba(0,0,0,0)'], [0.5, 'rgba(0,0,0,0)'], [0.5, K.light], [1, K.light]], narrow, `Shaded: in the ${nf(100 * (1 - a), 0)}% model confidence set; number: MCS p-value (${MLAB[met]})`,
    `Shaded: in the ${nf(100 * (1 - a), 0)}% MCS;<br>number: MCS p-value (${MLAB[met]})`);
  const size = P.map(r => r.filter(p => p >= a).length), all = MK.filter((k, j) => P.every(r => r[j] >= a)).map(k => NM[k]);
  out('cm-out', T.mcs(nf(a, 2), MLAB[met], SER.map((s, i) => `${SH[s]} ${size[i]}`).join(', '), nf(mean(size), 1), all.length ? all.join(', ') : 'none',
    MK.filter((k, j) => P.every(r => r[j] < a)).map(k => NM[k]).join(', ') || 'none'));
}

// ---------------------------------------------------------------- calibration
const TAUS = range(0.1, 0.9, 0.1);
const CAL_SHOW = { slide: ['ets', 'chronos2', 'timesfm3', 'tirex2', 't0gamma', 'c3_base', 'ts_209m', 'toto_1b', 'llmtime'],
  stat: ['snaive', 'ets', 'theta', 'arima'], fm25: ['bolt', 'timesfm25', 'moirai2', 'chronos2'], fm26: ['timesfm3', 'tirex2', 't0gamma', 'c3_base', 'ts_209m', 'toto_1b'],
  llm: ['llmtime', 'chronos2', 'snaive'] };
const CAL_COL = { ets: K.red, chronos2: K.blue, timesfm3: K.green, tirex2: K.amber, t0gamma: K.orange, c3_base: K.teal, ts_209m: K.crimson, toto_1b: K.light, llmtime: K.purple,
  snaive: K.amber, theta: K.teal, arima: K.purple, bolt: K.light, timesfm25: K.green, moirai2: K.orange };
function covOf(k, s) {
  if (s !== 'all') return CM.cov[s][k];
  const n = sum(SER.map(x => CM.ncov[x]));
  return TAUS.map((t, j) => sum(SER.map(x => CM.cov[x][k][j] * CM.ncov[x])) / n);
}
const maceOf = (k, s) => mean(covOf(k, s).map((c, j) => Math.abs(c - TAUS[j])));
function drawCalib() {
  const s = $('cc-s').value, g = $('cc-g').value, ks = CAL_SHOW[g], narrow = narrowOf('cc-c');
  const tr = ks.map(k => ({ x: TAUS, y: covOf(k, s).map((c, j) => c - TAUS[j]), mode: 'lines+markers', name: NM[k], line: { color: CAL_COL[k], width: 1.8 }, marker: { color: CAL_COL[k], size: 5 },
    hovertemplate: `${NM[k]}<br>τ = %{x:.1f}: %{y:+.3f}<extra></extra>` }));
  const h = setH('cc-c', narrow ? 470 : 420);
  plot('cc-c', tr, lay({ height: h, shapes: [{ type: 'line', xref: 'paper', yref: 'y', x0: 0, x1: 1, y0: 0, y1: 0, line: { color: K.navy, width: 1, dash: 'dash' } }],
    xaxis: AX('Quantile level τ', { tickvals: TAUS, ticktext: TAUS.map(t => nf(t, 1)) }), yaxis: AX(narrow ? 'Share below the quantile minus τ' : 'Share of outcomes below the τ-quantile minus τ'),
    legend: Object.assign({}, LEG, { y: narrow ? -0.2 : -0.17 }) }));
  const mc = MK.map(k => maceOf(k, s)), lo = mc.indexOf(Math.min(...mc)), hi = mc.indexOf(Math.max(...mc));
  out('cc-out', T.calib(s === 'all' ? 'pooled over the seven series' : SH[s], s === 'all' ? sum(SER.map(x => CM.ncov[x])) : CM.ncov[s],
    NM[MK[lo]], nf(mc[lo], 3), NM[MK[hi]], nf(mc[hi], 3), ks.map(k => { const c = covOf(k, s); return `${NM[k]} ${nf(100 * (c[8] - c[0]), 1)}%`; }).join(', ')));
}

// ---------------------------------------------------------------- latency and accuracy
const median = a => { const b = [...a].sort((x, y) => x - y); return (b[(b.length - 1) >> 1] + b[b.length >> 1]) / 2; };
const secTxt = s => s < 0.1 ? `${nf(1000 * s, 1)} ms` : `${nf(s, 2)} s`;
const LAT_LAB = { snaive: [6, 4], ets: [6, 4], theta: [-6, -12], arima: [6, 4], bolt: [6, 4], llmtime: [-6, 6], ts_209m: [-8, -12], c3_base: [6, 8], toto_1b: [6, -10], timesfm25: [-6, 8] };
function drawLatency() {
  const s = $('lt-s').value, narrow = narrowOf('lt-c');
  const sec = MK.map(k => s === 'med' ? median(SER.map(x => CM.secs[x][k])) : CM.secs[s][k]);
  const acc = s === 'med' ? relAgg('sql', SER) : MK.map(k => relS('sql', s, k));
  const tr = Object.keys(GCOL).map(g => { const ii = MK.map((k, j) => j).filter(j => CM.group[MK[j]] === g);
    return { x: ii.map(j => sec[j]), y: ii.map(j => acc[j]), mode: 'markers', name: CM.glab[g].replace('-', '–'), marker: { color: GCOL[g], size: 10 }, text: ii.map(j => NM[MK[j]]),
      hovertemplate: '%{text}<br>%{x:.4f} s per forecast, relative SQL %{y:.3f}<extra></extra>' }; });
  const ann = Object.keys(LAT_LAB).map(k => { const j = MK.indexOf(k), [dx, dy] = LAT_LAB[k];
    return { x: Math.log10(sec[j]), y: acc[j], text: NM[k], xanchor: dx > 0 ? 'left' : 'right', xshift: dx, yshift: dy, showarrow: false, font: { size: narrow ? 9 : 10, color: K.navy } }; });
  const h = setH('lt-c', narrow ? 440 : 400);
  plot('lt-c', tr, lay({ height: h, annotations: ann, xaxis: AX(narrow ? 'Seconds per forecast (log scale)' : `Seconds per forecast (${s === 'med' ? 'median over the seven series' : SH[s]}, log scale)`, { type: 'log', tickvals: [0.0001, 0.001, 0.01, 0.1, 1, 10, 100], ticktext: ['0.0001', '0.001', '0.01', '0.1', '1', '10', '100'] }),
    yaxis: AX(`Relative SQL (${s === 'med' ? 'geometric mean' : SH[s]})`), legend: Object.assign({}, LEG, { y: narrow ? -0.24 : -0.17 }) }));
  const iL = MK.indexOf('llmtime'), iC = MK.indexOf('chronos2'), best = acc.indexOf(Math.min(...acc));
  const near = MK.map((k, j) => j).filter(j => acc[j] <= 1.05 * acc[best]).sort((a, b) => sec[a] - sec[b])[0];
  out('lt-out', T.latency(s === 'med' ? 'median over the seven series' : SH[s], secTxt(sec[iL]), nf(acc[iL], 3), secTxt(sec[iC]), nf(acc[iC], 3), big(sec[iL] / sec[iC]),
    NM[MK[best]], nf(acc[best], 3), secTxt(sec[best]), NM[MK[near]], nf(acc[near], 3), secTxt(sec[near])));
}

// ---------------------------------------------------------------- run-to-run variation of LLMTime
function drawRuns() {
  const k = $('rn-k').value, R = CM.runs[k], narrow = narrowOf('rn-c'), y = SER.map((s, i) => SER.length - 1 - i);
  const c2 = SER.map(s => meanPo('mase', s, 'chronos2'));
  const tr = SER.map((s, i) => ({ x: [R[s].p05 / R[s].full, R[s].p95 / R[s].full], y: [y[i], y[i]], mode: 'lines', line: { color: K.purple, width: 9 }, opacity: 0.45, showlegend: false,
    hovertemplate: `${SH[s]}: ${nf(R[s].p05, 3)} to ${nf(R[s].p95, 3)} (MASE)<extra></extra>` }));
  tr.push({ x: SER.map(() => 1), y, mode: 'markers', name: 'LLMTime, 20 paths', marker: { color: K.purple, size: 8 }, text: SER.map(s => `${SH[s]}: MASE ${nf(R[s].full, 3)}`), hovertemplate: '%{text}<extra></extra>' });
  tr.push({ x: SER.map((s, i) => c2[i] / R[s].full), y, mode: 'markers', name: 'Chronos-2', marker: { color: K.blue, size: 8, symbol: 'diamond' }, text: SER.map((s, i) => `${SH[s]}: Chronos-2 MASE ${nf(c2[i], 3)}`), hovertemplate: '%{text}<extra></extra>' });
  tr.splice(SER.length, 0, legBar(`5%–95% range over runs of ${k} path${k === '1' ? '' : 's'}`, K.purple));
  const h = setH('rn-c', narrow ? 400 : 360);
  plot('rn-c', tr, lay({ height: h, margin: { l: 10, r: 14, t: 16, b: 44 }, shapes: [{ type: 'line', xref: 'x', yref: 'paper', x0: 1, x1: 1, y0: 0, y1: 1, line: { color: K.navy, width: 1, dash: 'dash' } }],
    xaxis: AX(narrow ? 'MASE relative to LLMTime, 20 paths' : 'MASE relative to the LLMTime forecast from all 20 paths'), yaxis: AX('', { tickvals: y, ticktext: SER.map(s => SH[s]), range: [-0.6, SER.length - 0.4] }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.24 : -0.19 }) }));
  const sp = SER.map(s => (R[s].p95 - R[s].p05) / R[s].full), im = sp.indexOf(Math.max(...sp));
  out('rn-out', T.runs(k, CM.n_splits, nf(100 * sp[im], 1), SH[SER[im]], SER.map((s, i) => `${SH[s]} ${nf(100 * sp[i], 1)}%`).join(', '),
    SER.filter(s => R[s].flip > 0).map(s => `${SH[s]} ${nf(R[s].flip, 3)}`).join(', ') || null));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const first = [];
  if (has('lb_claims')) { on(['cl-m', 'cl-k'], drawClaims); P('cl-play', 'cl-k', CLN, 1600); first.push(drawClaims); }
  if (has('lb_agg')) { on(['ag-x'], drawAgg); P('ag-play', 'ag-x', range(0, 10, 1), 1100); first.push(drawAgg); }
  if (has('lb_agree')) { on(['ar-m', 'ar-n'], drawAgree); P('ar-play', 'ar-n', range(10, 46, 4), 1000); first.push(drawAgree); }
  if (has('lb_bump')) { on(['bp-m', 'bp-k'], drawBump); P('bp-play', 'bp-k', ['all'].concat(BN), 1300); first.push(drawBump); }
  if (has('lb_boot')) { on(['bt-n'], drawBoot); P('bt-play', 'bt-n', range(10, 100, 10), 1000); first.push(drawBoot); }
  if (has('lb_gap')) { on(['gp-n'], drawGap); P('gp-play', 'gp-n', range(20, 100, 10), 1300); first.push(drawGap); }
  if (has('rep')) { on(['rp-m', 'rp-t'], drawRep); P('rp-play', 'rp-t', RPT, 1300); first.push(drawRep); }
  if (has('lb_leak')) { on(['lk-m', 'lk-r', 'lk-k'], drawLeak); P('lk-play', 'lk-k', LEAKED, 1500); first.push(drawLeak); }
  if (has('cmp_board')) { on(['cb-m', 'cb-x'], drawBoard); P('cb-play', 'cb-x', ['none'].concat(SER), 1500); first.push(drawBoard); }
  if (has('cmp_dm')) { on(['cd-m', 'cd-s'], drawDm); P('cd-play', 'cd-s', SER, 1500); first.push(drawDm); }
  if (has('cmp_mcs')) { on(['cm-m', 'cm-a'], drawMcs); P('cm-play', 'cm-a', [0.01, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5], 1200); first.push(drawMcs); }
  if (has('cmp_calib')) { on(['cc-s', 'cc-g'], drawCalib); P('cc-play', 'cc-s', ['all'].concat(SER), 1500); first.push(drawCalib); }
  if (has('cmp_latency')) { on(['lt-s'], drawLatency); P('lt-play', 'lt-s', ['med'].concat(SER), 1500); first.push(drawLatency); }
  if (has('cmp_runs')) { on(['rn-k'], drawRuns); P('rn-play', 'rn-k', Object.keys(CM.runs).sort((a, b) => a - b), 1300); first.push(drawRuns); }
  first.forEach(f => f());
}
window.CH13 = { claimRanks, aggRules: () => aggRules(ALLT), TOP12, agreeOn, bumpRanks, bootRanks, gapTests, repStats, leakRanks, relAgg, boardBoot,
  dmSeries, claimTests, maceOf, covOf, kendall, holm, dmTest, skills, FULL, TOP10, LEAKED };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('lb_claims')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
