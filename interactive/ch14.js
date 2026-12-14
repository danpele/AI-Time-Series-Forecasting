// Chapter 14 interactive page (forecasting in practice): one block per data chart of the lecture. Data in
// interactive/ch14_data.js (Quantlets/Ch_14/export_interactive.py): tourism series and the RMSE of every reconciliation
// method by level and horizon, M5 scores per product and per demand class, newsvendor costs, daily battery profits and
// MAE of every price forecaster, hourly prices, forecasts and schedules of the last 60 days, the daily log MAE of the
// expert model, daily errors in the test period and seconds per forecast. Percentage changes, demand classes, capture
// ratios, Kendall tau, Diebold-Mariano tests, CUSUM paths, tracking signals and energy are computed in the browser;
// no forecast and no battery schedule is recomputed.
(function () {
'use strict';
const { mean, sum, median, nf, $, AX: AX0, layout, plot, out, Player, range, rng } = window.AITSI;
const D = window.CH14_DATA, T = window.CH14_TEXT;
const AX = (t, e) => AX0(t, Object.assign({ zeroline: false }, e));

// ---------------------------------------------------------------- colours of aits_style.py and the chapter scripts
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', crimson: '#DC3545', navy: '#1F2A44', light: '#7EA6E0' };
const LEG = { orientation: 'h', x: 0, xanchor: 'left', y: -0.2, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 }, traceorder: 'normal' };
const lay = extra => layout(Object.assign({ legend: LEG, margin: { l: 60, r: 14, t: 26, b: 44 } }, extra));
const has = id => typeof document !== 'undefined' && document.getElementById && !!document.getElementById(id);
const narrowOf = id => ($(id).clientWidth || 800) < 560;
const setH = (id, h) => { $(id).style.height = h + 'px'; return h; };
const setV = (id, s) => { const e = $(id + '-v'); if (e) e.textContent = s; };
const sgn = (x, d = 1) => (x >= 0 ? '+' : '') + nf(x, d);
const k1 = x => nf(x / 1000, 1);
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const monLab = ym => `${MON[+ym.slice(5, 7) - 1]} ${ym.slice(0, 4)}`;
const dayLab = d => `${+d.slice(8, 10)} ${MON[+d.slice(5, 7) - 1]} ${d.slice(0, 4)}`;
const hline0 = (yref, y, dash = 'dash', xref = 'paper') => ({ type: 'line', xref, yref, x0: 0, x1: 1, y0: y, y1: y, line: { color: K.navy, width: 1, dash } });
const legBox = (name, color) => ({ x: [null], y: [null], type: 'bar', name, marker: { color }, hoverinfo: 'skip' });

// ---------------------------------------------------------------- Kendall tau-b (scipy.stats.kendalltau), DM test (fm_core.dm_test)
function kendall(x, y) {
  const n = x.length; let C = 0, Dc = 0, tx = 0, ty = 0;
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
    const a = Math.sign(x[i] - x[j]), b = Math.sign(y[i] - y[j]);
    if (a === 0 && b === 0) continue;
    if (a === 0) tx++; else if (b === 0) ty++; else if (a * b > 0) C++; else Dc++;
  }
  return (C - Dc) / Math.sqrt((C + Dc + tx) * (C + Dc + ty));
}
function betacf(a, b, x) {
  const FP = 1e-300, qab = a + b, qap = a + 1, qam = a - 1; let c = 1, d = 1 - qab * x / qap;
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
function dmTest(d) {                                       // h = 1: variance of d, HLN correction, t(T - 1)
  const n = d.length, m = sum(d) / n, v = sum(d.map(x => (x - m) ** 2)) / n;
  const hln = Math.sqrt((n - 1) / n) * m / Math.sqrt(v / n);
  return { dbar: m, hln, p: 2 * tsf(Math.abs(hln), n - 1) };
}
const pTxt = p => p < 0.001 ? 'p < 0.001' : `p = ${nf(p, 3)}`;

// ================================================================ OPENING CHART: FRANCE AND BELGIUM, 2016
const FB = D.bat.frbe;
const FB_COL = { 'Naive (Lago et al.)': K.navy, LEAR: K.purple, LightGBM: K.orange, 'Chronos-2': K.blue, 'Chronos-3 base': K.teal,
  'TimesFM 2.5': K.green, TiRex: K.red };
const FB_K = Object.keys(FB_COL);
function batStats(B, idx, keys) {                          // MAE, profit, capture over the days idx; Kendall tau of MAE and profit
  const pf = sum(idx.map(i => B.profit['Perfect foresight'][i])), R = {};
  keys.forEach(k => { const p = sum(idx.map(i => B.profit[k][i])); R[k] = { mae: mean(idx.map(i => B.mae[k][i])), profit: p, capture: p / pf }; });
  const best = keys.reduce((a, b) => R[a].mae <= R[b].mae ? a : b), top = keys.reduce((a, b) => R[a].profit >= R[b].profit ? a : b);
  return { R, pf, tau: kendall(keys.map(k => R[k].mae), keys.map(k => -R[k].profit)), best, top, n: idx.length };
}
function frbeStats(m0, m1) {
  const o = {};
  ['FR', 'BE'].forEach(mk => { const B = FB[mk], idx = B.days.map((d, i) => i).filter(i => { const m = +B.days[i].slice(5, 7); return m >= m0 && m <= m1; });
    o[mk] = batStats(B, idx, FB_K); });
  return o;
}
function drawFrbe() {
  let a = +$('bf-a').value, b = +$('bf-b').value;
  if (b < a) { b = a; $('bf-b').value = b; }
  setV('bf-a', MON[a - 1]); setV('bf-b', MON[b - 1]);
  const S = frbeStats(a, b), narrow = narrowOf('bf-c'), tr = [], ann = [];
  const per = a === 1 && b === 12 ? '2016' : a === b ? `${MON[a - 1]} 2016` : `${MON[a - 1]}–${MON[b - 1]} 2016`;
  [['FR', 'France'], ['BE', 'Belgium']].forEach(([mk, nm], j) => {
    const R = S[mk].R, xa = j ? 'x2' : 'x', ya = narrow && j ? 'y2' : 'y';
    FB_K.forEach(k => tr.push({ x: [R[k].mae], y: [100 * R[k].capture], xaxis: xa, yaxis: ya, mode: 'markers', name: k, legendgroup: k, showlegend: j === 0,
      marker: { color: FB_COL[k], size: 11, symbol: k.startsWith('Naive') ? 'square' : 'circle' },
      hovertemplate: `${k}, ${nm}<br>MAE %{x:.2f} EUR/MWh<br>captured %{y:.1f}% of the perfect-foresight profit<extra></extra>` }));
    ann.push({ text: `${nm}, ${per}`, xref: `${xa} domain`, yref: narrow ? `${ya} domain` : 'paper', x: 0.5, y: narrow ? 1.08 : 1.07, showarrow: false, font: { size: 12, color: K.navy } });
  });
  const L = { annotations: ann, xaxis: AX('MAE (EUR/MWh)', { domain: narrow ? [0, 1] : [0, 0.47], anchor: 'y' }),
    xaxis2: AX('MAE (EUR/MWh)', { domain: narrow ? [0, 1] : [0.53, 1], anchor: narrow ? 'y2' : 'y' }),
    yaxis: AX(narrow ? 'Profit captured (%)' : 'Profit captured<br>(% of perfect foresight)', { domain: narrow ? [0.6, 1] : [0, 1] }) };
  if (narrow) L.yaxis2 = AX('Profit captured (%)', { domain: [0, 0.4], anchor: 'x2' });
  const h = setH('bf-c', narrow ? 640 : 420);
  plot('bf-c', tr, lay(Object.assign(L, { height: h, margin: { l: 66, r: 14, t: 30, b: 40 }, legend: Object.assign({}, LEG, { y: narrow ? -0.1 : -0.2 }) })));
  const f = S.FR, be = S.BE, fr = f.R;
  out('bf-out', T.frbe(per, f.n, f.best, nf(fr[f.best].mae, 2), nf(100 * fr[f.best].capture, 1), k1(f.pf),
    nf(fr.LightGBM.mae, 2), nf(100 * fr.LightGBM.capture, 1), nf(fr['Naive (Lago et al.)'].mae, 2), nf(100 * fr['Naive (Lago et al.)'].capture, 1),
    nf(be.R.LightGBM.mae, 2), nf(100 * be.R.LightGBM.capture, 1), nf(be.R['Naive (Lago et al.)'].mae, 2), nf(100 * be.R['Naive (Lago et al.)'].capture, 1),
    nf(f.tau, 3), nf(be.tau, 3), f.top, be.top));
}

// ================================================================ TOURISM
const TO = D.tour, LV = TO.levels, METH = ['BU', 'TD', 'OLS', 'WLSs', 'WLSv', 'MinT(Shrink)'];
const MCOL = { BU: K.amber, TD: K.purple, OLS: K.teal, WLSs: K.orange, WLSv: K.green, 'MinT(Shrink)': K.red };
const LVL = l => l.replace(' x ', ' × ');
const PUR = [['Bus', 'Business', K.red], ['Hol', 'Holiday', K.green], ['Oth', 'Other', K.amber], ['Vis', 'Visiting friends and relatives', K.purple]];
const MDATES = TO.months.map(m => m + '-01');
function tourData(st) {
  const S = TO.series[st], tot = TO.months.map((m, i) => PUR.reduce((s, [p]) => s + S[p][i], 0)), n = tot.length, last = range(n - 12, n - 1, 1);
  const t16 = sum(last.map(i => tot[i])), sh = PUR.map(([p]) => sum(last.map(i => S[p][i])) / t16);
  const jan = [], yrs = [];
  for (let y = 0; y < n / 12; y++) { const s = sum(tot.slice(12 * y, 12 * y + 12)); jan.push(tot[12 * y] / s); yrs.push(s); }
  const mshare = range(0, 11, 1).map(m => mean(range(0, n / 12 - 1, 1).map(y => tot[12 * y + m] / yrs[y])));
  const pk = mshare.indexOf(Math.max(...mshare));
  return { tot, t16, sh, pk, pks: mshare[pk], ymin: yrs.indexOf(Math.min(...yrs)) + 1998, ymax: yrs.indexOf(Math.max(...yrs)) + 1998, yrs };
}
function drawTour() {
  const st = $('td-s').value, R = tourData(st), S = TO.series[st], narrow = narrowOf('td-c');
  const tr = [{ x: MDATES, y: R.tot, mode: 'lines', name: st, line: { color: K.blue, width: 1.4 }, hovertemplate: `${st}, %{x|%B %Y}: %{y:.2f} million<extra></extra>` }];
  PUR.forEach(([p, nm, c]) => tr.push({ x: MDATES, y: S[p], xaxis: 'x2', yaxis: 'y2', mode: 'lines', name: nm, line: { color: c, width: 1.1 },
    hovertemplate: `${nm}, %{x|%B %Y}: %{y:.2f} million<extra></extra>` }));
  const xa = d => AX('', { type: 'date', tickformat: '%Y', dtick: 'M48', domain: d });
  const L = { xaxis: Object.assign(xa(narrow ? [0, 1] : [0, 0.46]), { anchor: 'y' }), xaxis2: Object.assign(xa(narrow ? [0, 1] : [0.56, 1]), { anchor: 'y2' }),
    yaxis: AX('Visitor nights (millions)', { domain: narrow ? [0.58, 1] : [0, 1] }),
    yaxis2: AX('Visitor nights (millions)', { domain: narrow ? [0, 0.42] : [0, 1], anchor: 'x2' }) };
  const h = setH('td-c', narrow ? 560 : 380);
  plot('td-c', tr, lay(Object.assign(L, { height: h, margin: { l: 60, r: 14, t: 16, b: 40 }, legend: Object.assign({}, LEG, { y: narrow ? -0.08 : -0.14 }) })));
  out('td-out', T.tour(st, nf(R.t16, 1), PUR.map(([, nm], j) => `${nm} ${nf(100 * R.sh[j], 1)}%`).join(', '), MON[R.pk], nf(100 * R.pks, 1), R.ymin, nf(Math.min(...R.yrs), 1), R.ymax, nf(Math.max(...R.yrs), 1)));
}

// change of the average RMSE against the ETS base (hier.pct): column h = 1, 2, 3, 6, 12 or the mean over h = 1-6, 1-12
const HCOLS = [['h1', 'h = 1'], ['h2', 'h = 2'], ['h3', 'h = 3'], ['h6', 'h = 6'], ['h12', 'h = 12'], ['1-6', 'horizons 1–6'], ['1-12', 'horizons 1–12']];
const HLAB = Object.fromEntries(HCOLS);
function colOf(a, c) { return c[0] === 'h' ? a[+c.slice(1) - 1] : mean(a.slice(0, c === '1-6' ? 6 : 12)); }
const pctOf = (k, li, c, base = 'Base') => 100 * (colOf(TO.rmse[k][li], c) / colOf(TO.rmse[base][li], c) - 1);
function levelTable(c) {
  const P = {}; METH.forEach(k => { P[k] = LV.map((l, i) => pctOf(k, i, c)); });
  const best = LV.map((l, i) => METH.reduce((a, b) => P[a][i] <= P[b][i] ? a : b));
  return { P, best };
}
function drawLevels() {
  const c = $('tl-h').value, R = levelTable(c), narrow = narrowOf('tl-c'), top = 8;
  const x = LV.map(l => narrow ? LVL(l).replace(' × ', ' ×<br>') : LVL(l).replace(' × ', ' ×<br>'));
  const tr = METH.map(k => ({ x, y: R.P[k].map(v => Math.max(-top, Math.min(top, v))), type: 'bar', name: k, marker: { color: MCOL[k] },
    text: R.P[k].map(v => v > top ? sgn(v, 0) : ''), textposition: 'outside', cliponaxis: false, textfont: { size: narrow ? 8 : 10, color: MCOL[k] },
    customdata: R.P[k], hovertemplate: `${k}, %{x}: %{customdata:+.2f}%<extra></extra>` }));
  const h = setH('tl-c', narrow ? 460 : 420);
  plot('tl-c', tr, lay({ height: h, barmode: 'group', bargap: 0.18, shapes: [hline0('y', 0, 'solid')], margin: { l: 66, r: 10, t: 24, b: 40 },
    xaxis: AX('', { tickfont: { size: narrow ? 8 : 11, color: K.navy }, tickangle: narrow ? -45 : 0 }),
    yaxis: AX(narrow ? 'Change of RMSE (%)' : 'Change of average RMSE<br>against ETS base (%)', { range: [-5, top + 4] }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.32 : -0.2 }) }));
  const nm = R.best.filter(b => b === 'MinT(Shrink)').length;
  out('tl-out', T.levels(HLAB[c], LV.map((l, i) => `${LVL(l)} ${sgn(R.P['MinT(Shrink)'][i])}%`).join(', '),
    nm, LV.map((l, i) => `${LVL(l)} ${R.best[i]} (${sgn(R.P[R.best[i]][i])}%)`).join(', '),
    sgn(R.P.BU[0]), sgn(R.P.BU[4]), sgn(R.P.TD[3]), sgn(R.P.TD[7])));
}
function drawHorizon() {
  const a = +$('th-a').value, b = +$('th-b').value, narrow = narrowOf('th-c'), H = range(1, 12, 1), tr = [], ann = [];
  [a, b].forEach((li, j) => {
    const xa = j ? 'x2' : 'x', ya = j ? 'y2' : 'y';
    METH.forEach(k => tr.push({ x: H, y: H.map(h => pctOf(k, li, 'h' + h)), xaxis: xa, yaxis: ya, mode: 'lines+markers', name: k, legendgroup: k, showlegend: j === 0,
      line: { color: MCOL[k], width: 1.5 }, marker: { color: MCOL[k], size: 5 }, hovertemplate: `${k}, ${LVL(LV[li])}, h = %{x}: %{y:+.2f}%<extra></extra>` }));
    ann.push({ text: LVL(LV[li]) + (li === 7 ? ' (bottom level)' : ''), xref: `${xa} domain`, yref: `${ya} domain`, x: 0.5, y: 1.1, showarrow: false, font: { size: 12, color: K.navy } });
  });
  const xa = d => AX('Horizon (months)', { tickvals: [1, 3, 6, 9, 12], domain: d });
  const L = { annotations: ann, shapes: [hline0('y', 0), Object.assign(hline0('y2', 0), { xref: 'x2 domain' })],
    xaxis: Object.assign(xa(narrow ? [0, 1] : [0, 0.46]), { anchor: 'y' }), xaxis2: Object.assign(xa(narrow ? [0, 1] : [0.56, 1]), { anchor: 'y2' }),
    yaxis: AX('Change of average RMSE (%)', { domain: narrow ? [0.6, 1] : [0, 1] }), yaxis2: AX(narrow ? 'Change of average RMSE (%)' : '', { domain: narrow ? [0, 0.4] : [0, 1], anchor: 'x2' }) };
  L.shapes[0].xref = 'x domain';
  const h = setH('th-c', narrow ? 620 : 400);
  plot('th-c', tr, lay(Object.assign(L, { height: h, margin: { l: 60, r: 14, t: 34, b: 40 }, legend: Object.assign({}, LEG, { y: narrow ? -0.1 : -0.2 }) })));
  const row = li => ({ l: LVL(LV[li]), m1: sgn(pctOf('MinT(Shrink)', li, 'h1')), m12: sgn(pctOf('MinT(Shrink)', li, 'h12')), bu: sgn(pctOf('BU', li, 'h1')),
    td: sgn(pctOf('TD', li, 'h1')), nb: H.filter(h => pctOf('MinT(Shrink)', li, 'h' + h) < 0).length });
  out('th-out', T.horizon(row(a), row(b)));
}
const FM_SETS = { slide: [['Base', 'ETS base', K.blue], ['MinT(Shrink)', 'ETS + MinT(Shrink)', K.red], ['TSFM base', 'Chronos-2 base', K.teal],
  ['TSFM OLS', 'Chronos-2 + OLS', K.green], ['TSFM WLSs', 'Chronos-2 + WLSs', K.orange]] };
FM_SETS.bu = FM_SETS.slide.concat([['TSFM BU', 'Chronos-2 bottom-up', K.purple]]);
FM_SETS.ols = [['Base', 'ETS base', K.blue], ['OLS', 'ETS + OLS', K.amber], ['TSFM base', 'Chronos-2 base', K.teal], ['TSFM OLS', 'Chronos-2 + OLS', K.green]];
function drawFm() {
  const c = $('tf-h').value, set = FM_SETS[$('tf-m').value], narrow = narrowOf('tf-c');
  const rel = k => LV.map((l, i) => colOf(TO.rmse[k][i], c) / colOf(TO.rmse.Base[i], c));
  const x = LV.map(l => LVL(l).replace(' × ', ' ×<br>'));
  const tr = set.map(([k, nm, col]) => ({ x, y: rel(k), type: 'bar', name: nm, marker: { color: col }, hovertemplate: `${nm}, %{x}: %{y:.3f}<extra></extra>` }));
  const v = set.flatMap(([k]) => rel(k));
  const h = setH('tf-c', narrow ? 460 : 400);
  plot('tf-c', tr, lay({ height: h, barmode: 'group', bargap: 0.18, shapes: [hline0('y', 1)], margin: { l: 66, r: 10, t: 20, b: 40 },
    xaxis: AX('', { tickfont: { size: narrow ? 8 : 11, color: K.navy }, tickangle: narrow ? -45 : 0 }),
    yaxis: AX(narrow ? 'RMSE relative to ETS base' : `Average RMSE, ${HLAB[c]}<br>(relative to ETS base)`, { range: [Math.floor(20 * Math.min(...v) - 0.5) / 20, Math.ceil(20 * Math.max(...v) + 0.5) / 20] }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.32 : -0.2 }) }));
  const p = (k, i) => sgn(pctOf(k, i, c));
  out('tf-out', T.fm(HLAB[c], p('TSFM base', 0), p('TSFM base', 3), p('TSFM base', 7), p('TSFM OLS', 0), p('TSFM OLS', 3), p('TSFM OLS', 7),
    p('TSFM WLSs', 0), p('TSFM BU', 0), p('MinT(Shrink)', 7)));
}

// ================================================================ M5: INTERMITTENT DEMAND
const M5 = D.m5, NP = M5.n, CLS = ['Smooth', 'Erratic', 'Intermittent', 'Lumpy'];
const CCOL = { Smooth: K.green, Erratic: K.amber, Intermittent: K.blue, Lumpy: K.red };
const classify = (a, c) => M5.adi.map((x, i) => x < a ? (M5.cv2[i] < c ? 'Smooth' : 'Erratic') : (M5.cv2[i] < c ? 'Intermittent' : 'Lumpy'));
function classCounts(a, c) { const L = classify(a, c); return { L, n: Object.fromEntries(CLS.map(k => [k, L.filter(x => x === k).length])), moved: L.filter((x, i) => x !== M5.cls[i]).length }; }
function drawClasses() {
  const a = +$('mc-a').value, c = +$('mc-v').value, R = classCounts(a, c), narrow = narrowOf('mc-c');
  setV('mc-a', nf(a, 2)); setV('mc-v', nf(c, 2));
  const tr = CLS.map(k => { const ii = R.L.map((x, i) => i).filter(i => R.L[i] === k);
    return { x: ii.map(i => Math.min(Math.max(M5.adi[i], 1), 60)), y: ii.map(i => Math.min(Math.max(M5.cv2[i], 0.005), 10)), mode: 'markers', type: 'scatter',
      name: `${k} (${R.n[k]})`, marker: { color: CCOL[k], size: 5, opacity: 0.75 },
      hovertemplate: `${k}<br>ADI %{x:.2f} days, CV² %{y:.3f}<extra></extra>` }; });
  const h = setH('mc-c', narrow ? 440 : 420);
  plot('mc-c', tr, lay({ height: h, margin: { l: 66, r: 14, t: 16, b: 44 },
    shapes: [{ type: 'line', xref: 'x', yref: 'paper', x0: a, x1: a, y0: 0, y1: 1, line: { color: K.navy, width: 1, dash: 'dash' } }, hline0('y', c)],
    xaxis: AX(narrow ? 'ADI (days, log scale)' : 'Average inter-demand interval ADI (days, log scale)', { type: 'log', tickvals: [1, 2, 5, 10, 20, 50], ticktext: ['1', '2', '5', '10', '20', '50'] }),
    yaxis: AX('CV² of non-zero sales (log scale)', { type: 'log', tickvals: [0.01, 0.1, 1, 10], ticktext: ['0.01', '0.1', '1', '10'] }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.24 : -0.18 }) }));
  out('mc-out', T.classes(nf(a, 2), nf(c, 2), NP, CLS.map(k => `${k.toLowerCase()} ${R.n[k]}`).join(', '), nf(median(M5.adi), 2), nf(median(M5.cv2), 2), R.moved));
}
const PT_BASE = ['Zero', 'Moving average (28 days)', 'Seasonal naive (7 days)', 'SES', 'Croston', 'SBA', 'TSB'];
const PT_NETS = ['DeepAR (NB output)', 'Chronos-2', 'Chronos-3 base', 'TimesFM-3', 'TiRex-2'];
const ptKey = (k, w) => PT_NETS.includes(k) ? (k.includes(')') ? k.replace(')', `, ${w})`) : `${k} (${w})`) : k;
const ptLab = k => k.replace(' (NB output)', ' (NB)');
const ptCol = k => k === 'Zero' ? K.purple : k.startsWith('DeepAR') ? K.teal : PT_NETS.includes(k) ? K.blue : K.red;
const inCls = c => M5.cls.map((x, i) => i).filter(i => c === 'All' || M5.cls[i] === c);
const meanOn = (a, idx) => sum(idx.map(i => a[i])) / idx.length;
function pointScores(c, mode) {
  const idx = inCls(c), wa = mode === 'mean' ? 'mean' : 'median', wr = mode === 'median' ? 'median' : 'mean', R = {};
  PT_BASE.concat(PT_NETS).forEach(k => { R[k] = { mase: meanOn(M5.mase[ptKey(k, wa)], idx), rmsse: meanOn(M5.rmsse[ptKey(k, wr)], idx) }; });
  const c2 = w => ({ mase: meanOn(M5.mase[`Chronos-2 (${w})`], idx), rmsse: meanOn(M5.rmsse[`Chronos-2 (${w})`], idx) });
  return { R, n: idx.length, wa, wr, c2m: c2('median'), c2a: c2('mean') };
}
function drawPoint() {
  const c = $('mp-k').value, mode = $('mp-f').value, S = pointScores(c, mode), narrow = narrowOf('mp-c');
  const keys = PT_BASE.concat(PT_NETS), y = keys.map(ptLab);
  const tr = [['mase', 'x', 'y'], ['rmsse', 'x2', 'y2']].map(([m, xa, ya]) => ({ y, x: keys.map(k => S.R[k][m]), xaxis: xa, yaxis: ya, type: 'bar', orientation: 'h',
    marker: { color: keys.map(ptCol) }, showlegend: false, hovertemplate: `%{y}: ${m.toUpperCase()} %{x:.3f}<extra></extra>` }));
  [['Zero forecast', K.purple], ['Statistical methods', K.red], ['DeepAR (Chapter 6)', K.teal], ['Foundation models', K.blue]].forEach(([n, col]) => tr.push(legBox(n, col)));
  const yax = d => AX('', { autorange: 'reversed', domain: d, tickfont: { size: narrow ? 9 : 11, color: K.navy } });
  const L = { xaxis: AX(`MASE (networks: ${S.wa} forecast)`, { domain: narrow ? [0, 1] : [0, 0.47], anchor: 'y' }),
    xaxis2: AX(`RMSSE (networks: ${S.wr} forecast)`, { domain: narrow ? [0, 1] : [0.53, 1], anchor: 'y2' }),
    yaxis: yax(narrow ? [0.56, 1] : [0, 1]), yaxis2: Object.assign(yax(narrow ? [0, 0.44] : [0, 1]), { anchor: 'x2', showticklabels: narrow }) };
  const h = setH('mp-c', narrow ? 720 : 440);
  plot('mp-c', tr, lay(Object.assign(L, { height: h, margin: { l: 10, r: 14, t: 12, b: 40 }, legend: Object.assign({}, LEG, { y: narrow ? -0.08 : -0.2 }) })));
  const by = m => keys.reduce((a, b) => S.R[a][m] <= S.R[b][m] ? a : b);
  const bm = by('mase'), br = by('rmsse');
  out('mp-out', T.point(c === 'All' ? 'all' : c.toLowerCase(), S.n, S.wa, S.wr, ptLab(bm), nf(S.R[bm].mase, 3), nf(S.R.TSB.mase, 3), nf(S.R.Croston.mase, 3), nf(S.R.Zero.mase, 3),
    ptLab(br), nf(S.R[br].rmsse, 3), nf(S.R.TSB.rmsse, 3), nf(S.c2m.mase, 3), nf(S.c2m.rmsse, 3), nf(S.c2a.mase, 3), nf(S.c2a.rmsse, 3)));
}
const PQ = ['TSB + Poisson', 'TSB + NB', 'ZINB', 'DeepAR (NB output)', 'Chronos-2', 'Chronos-3 base', 'TimesFM-3', 'TiRex-2'];
const PQ_COL = [K.amber, K.orange, K.crimson, K.teal, K.blue, K.green, K.purple, K.red];
const DEC = range(0.1, 0.9, 0.1);
const splOf = (k, g, q) => q === 'avg' ? mean(M5.spl_dec[k][g]) : M5.spl_dec[k][g][Math.round(10 * q) - 1];
function drawProb() {
  const q = $('mq-q').value, qq = q === 'avg' ? 'avg' : +q, narrow = narrowOf('mq-c');
  const tr = PQ.map((k, j) => ({ x: CLS, y: CLS.map(c => splOf(k, c, qq)), type: 'bar', name: k, marker: { color: PQ_COL[j], pattern: j < 3 ? { shape: '/', fillmode: 'overlay', fgcolor: '#ffffff', size: 6, solidity: 0.3 } : undefined },
    hovertemplate: `${k}, %{x}: %{y:.4f}<extra></extra>` }));
  const v = PQ.flatMap(k => CLS.map(c => splOf(k, c, qq)));
  const lab = qq === 'avg' ? 'mean of the nine deciles' : `τ = ${nf(qq, 1)}`;
  const h = setH('mq-c', narrow ? 460 : 400);
  plot('mq-c', tr, lay({ height: h, barmode: 'group', bargap: 0.15, margin: { l: 66, r: 10, t: 16, b: 40 }, xaxis: AX(''),
    yaxis: AX(narrow ? `Scaled pinball loss (${qq === 'avg' ? 'mean' : lab})` : `Scaled pinball loss,<br>${lab}`, { range: qq === 'avg' ? [0.3, Math.max(...v) * 1.03] : [0, Math.max(...v) * 1.05] }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.14 : -0.12 }) }));
  const all = PQ.map(k => [k, splOf(k, 'All', qq)]).sort((a, b) => a[1] - b[1]);
  out('mq-out', T.prob(lab, NP, all.map(([k, s]) => `${k} ${nf(s, 3)}`).join(', '),
    CLS.map(c => { const b = PQ.reduce((a, k) => splOf(k, c, qq) < splOf(a, c, qq) ? k : a); return `${c.toLowerCase()} ${b} (${nf(splOf(b, c, qq), 3)})`; }).join(', '),
    ['Chronos-2', 'Chronos-3 base', 'TSB + NB', 'TSB + Poisson', 'DeepAR (NB output)'].map(k => `${k} ${nf(100 * M5.cov[k].All, 1)}%`).join(', ')));
}
const NV_PT = [['TSB', 'TSB (point)'], ['Chronos-2 (median)', 'Chronos-2 median (point)'], ['Chronos-2 (mean)', 'Chronos-2 mean (point)']];
function drawNews() {
  const t = +$('nv-t').value, g = $('nv-k').value, pts = $('nv-p').value === 'on', narrow = narrowOf('nv-c');
  setV('nv-t', nf(t, 1));
  const taus = DEC.filter(x => x >= Math.min(0.5, t) - 1e-9), ts = taus.map(x => nf(x, 1));
  const tr = PQ.map((k, j) => ({ x: taus, y: ts.map(s => M5.nvc[k][g][s] / 1000), mode: 'lines+markers', name: k, line: { color: PQ_COL[j], width: 1.6, dash: j < 3 ? 'dash' : 'solid' },
    marker: { color: PQ_COL[j], size: 6 }, hovertemplate: `${k}, τ = %{x:.1f}: %{y:.1f} thousand USD<extra></extra>` }));
  if (pts) NV_PT.forEach(([k, nm], j) => tr.push({ x: taus, y: ts.map(s => M5.nvpc[k][g][s] / 1000), mode: 'lines+markers', name: nm,
    line: { color: [K.red, K.blue, K.light][j], width: 1.4, dash: 'dot' }, marker: { color: [K.red, K.blue, K.light][j], size: 5, symbol: 'diamond' },
    hovertemplate: `${nm}, τ = %{x:.1f}: %{y:.1f} thousand USD<extra></extra>` }));
  const h = setH('nv-c', narrow ? 480 : 420);
  plot('nv-c', tr, lay({ height: h, margin: { l: 66, r: 14, t: 16, b: 44 },
    shapes: [{ type: 'line', xref: 'x', yref: 'paper', x0: t, x1: t, y0: 0, y1: 1, line: { color: K.navy, width: 1, dash: 'dot' } }],
    xaxis: AX('Critical fractile τ = c_u / (c_u + c_o)', { tickvals: taus, ticktext: ts }),
    yaxis: AX(narrow ? 'Cost, 28 days (thousand USD)' : 'Cost, 28 days<br>(thousand USD)'), legend: Object.assign({}, LEG, { y: narrow ? -0.22 : -0.18 }) }));
  const s = nf(t, 1), c = k => M5.nvc[k][g][s], best = PQ.reduce((a, b) => c(a) <= c(b) ? a : b), n = g === 'All' ? NP : M5.cls.filter(x => x === g).length;
  out('nv-out', T.news(s, g === 'All' ? 'all' : g.toLowerCase(), n, best, k1(c(best)), k1(c('TSB + NB')), k1(c('TSB + Poisson')),
    k1(M5.nvpc.TSB[g][s]), k1(M5.nvpc['Chronos-2 (median)'][g][s]), k1(M5.nvpc['Chronos-2 (mean)'][g][s]), k1(c('Chronos-2')), g === 'All' ? nf(M5.rev / 1000, 0) : null));
}

// ================================================================ BATTERY, ROMANIA
const RO = D.bat.ro, RK = RO.keys.filter(k => k !== 'Perfect foresight');
const RCOL = { 'Perfect foresight': K.navy, 'Daily naive': K.amber, 'Weekly naive': K.orange, 'Expert model': K.purple, 'Chronos-2': K.blue,
  'Chronos-3 base': K.teal, 'TimesFM-3': K.green, 'TiRex-2': K.red };
const LD = RO.last, HRS = range(0, 23, 1);
function dayStats(i) {
  const p = LD.price[i], pr = k => sum(HRS.map(h => p[h] * LD.sched[k][i][h]));
  const rk = a => { const o = a.map((v, j) => j).sort((x, y) => a[x] - a[y]), r = new Array(24); o.forEach((j, q) => { r[j] = q; }); return r; };
  const sp = f => { const a = rk(p), b = rk(f), ma = mean(a), mb = mean(b); return sum(a.map((v, j) => (v - ma) * (b[j] - mb))) / Math.sqrt(sum(a.map(v => (v - ma) ** 2)) * sum(b.map(v => (v - mb) ** 2))); };
  const fc = k => LD.fc[k][i];
  return { pf: pr('Perfect foresight'), ex: pr('Expert model'), c2: pr('Chronos-2'), lo: Math.min(...p), hi: Math.max(...p),
    bex: mean(HRS.map(h => fc('Expert model')[h] - p[h])), bc2: mean(HRS.map(h => fc('Chronos-2')[h] - p[h])), rex: sp(fc('Expert model')), rc2: sp(fc('Chronos-2')) };
}
function drawDay() {
  const i = +$('bd-d').value, d = LD.days[i], S = dayStats(i), narrow = narrowOf('bd-c');
  setV('bd-d', dayLab(d));
  const tr = [{ x: HRS, y: LD.price[i], mode: 'lines', name: 'Realised price', line: { color: K.navy, width: 2.4 }, hovertemplate: 'Hour %{x}: %{y:.2f} EUR/MWh<extra>Realised</extra>' }];
  ['Expert model', 'Chronos-2'].forEach(k => tr.push({ x: HRS, y: LD.fc[k][i], mode: 'lines', name: `${k} forecast`, line: { color: RCOL[k], width: 1.6 },
    hovertemplate: `Hour %{x}: %{y:.2f} EUR/MWh<extra>${k}</extra>` }));
  const SC = [['Perfect foresight', K.green], ['Expert model', K.purple], ['Chronos-2', K.blue]];
  SC.forEach(([k, c]) => tr.push({ x: HRS, y: LD.sched[k][i], xaxis: 'x2', yaxis: 'y2', type: 'bar', name: `${k} schedule`, marker: { color: c },
    hovertemplate: `Hour %{x}: %{y:.2f} MW<extra>${k} schedule</extra>` }));
  const h = setH('bd-c', narrow ? 560 : 460);
  plot('bd-c', tr, lay({ height: h, barmode: 'group', bargap: 0.15, margin: { l: 66, r: 14, t: 12, b: 44 }, shapes: [Object.assign(hline0('y2', 0, 'solid'), { xref: 'x2 domain' })],
    xaxis: AX('', { domain: [0, 1], anchor: 'y', matches: 'x2', showticklabels: false, range: [-0.6, 23.6] }),
    xaxis2: AX(`Hour of ${dayLab(d)}`, { domain: [0, 1], anchor: 'y2', tickvals: range(0, 21, 3), range: [-0.6, 23.6] }),
    yaxis: AX('EUR/MWh', { domain: [0.47, 1] }), yaxis2: AX(narrow ? 'Net discharge (MW)' : 'Net discharge<br>(MW)', { domain: [0, 0.4], anchor: 'x2' }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.16 : -0.14 }) }));
  out('bd-out', T.day(dayLab(d), nf(S.lo, 1), nf(S.hi, 1), nf(S.pf, 1), nf(S.ex, 1), nf(S.c2, 1), nf(100 * S.ex / S.pf, 1), nf(100 * S.c2 / S.pf, 1),
    sgn(S.bex, 1), sgn(S.bc2, 1), nf(S.rex, 3), nf(S.rc2, 3), d === RO.example));
}
const RMON = [...new Set(RO.days.map(d => d.slice(0, 7)))];
const roIdx = (a, b) => RO.days.map((d, i) => i).filter(i => { const m = RMON.indexOf(RO.days[i].slice(0, 7)); return m >= a && m <= b; });
const roStats = (a, b) => batStats(RO, roIdx(a, b), RK);
const winLab = (a, b, idx) => `${dayLab(RO.days[idx[0]])} – ${dayLab(RO.days[idx[idx.length - 1]])}`;
function drawRo() {
  let a = +$('br-a').value, b = +$('br-b').value;
  if (b < a) { b = a; $('br-b').value = b; }
  setV('br-a', monLab(RMON[a])); setV('br-b', monLab(RMON[b]));
  const idx = roIdx(a, b), S = batStats(RO, idx, RK), narrow = narrowOf('br-c');
  const tr = RK.map(k => ({ x: [S.R[k].mae], y: [100 * S.R[k].capture], mode: 'markers', name: k, marker: { color: RCOL[k], size: 12, symbol: k === 'Weekly naive' ? 'square' : 'circle' },
    hovertemplate: `${k}<br>MAE %{x:.2f} EUR/MWh<br>captured %{y:.1f}% of the perfect-foresight profit<extra></extra>` }));
  const h = setH('br-c', narrow ? 440 : 400);
  plot('br-c', tr, lay({ height: h, margin: { l: 66, r: 14, t: 16, b: 44 }, xaxis: AX('MAE of the hourly price forecast (EUR/MWh)'),
    yaxis: AX(narrow ? 'Profit captured (%)' : 'Profit captured<br>(% of perfect foresight)'), legend: Object.assign({}, LEG, { y: narrow ? -0.22 : -0.18 }) }));
  out('br-out', T.ro(winLab(a, b, idx), S.n, RK.map(k => `${k} ${nf(100 * S.R[k].capture, 1)}%`).join(', '), nf(S.tau, 3), S.best, nf(S.R[S.best].mae, 2), S.top, k1(S.pf)));
}
function cumStats(a) {
  const idx = roIdx(a, RMON.length - 1), S = batStats(RO, idx, RK), best = S.top;
  const dm = RK.filter(k => k !== best).map(k => [k, dmTest(idx.map(i => RO.profit[best][i] - RO.profit[k][i]))]);
  return { idx, S, best, dm };
}
function drawCum() {
  const a = +$('bc-a').value, C = cumStats(a), narrow = narrowOf('bc-c');
  setV('bc-a', monLab(RMON[a]));
  const x = C.idx.map(i => RO.days[i]);
  const cs = k => { let s = 0; return C.idx.map(i => (s += RO.profit[k][i]) / 1000); };
  const tr = RO.keys.map(k => ({ x, y: cs(k), mode: 'lines', name: k, line: { color: RCOL[k], width: k === 'Perfect foresight' ? 2.2 : 1.5, dash: k === 'Perfect foresight' ? 'dash' : k === 'Weekly naive' ? 'dot' : 'solid' },
    hovertemplate: `${k}, %{x|%d %b %Y}: %{y:.1f} thousand EUR<extra></extra>` }));
  const h = setH('bc-c', narrow ? 460 : 400);
  plot('bc-c', tr, lay({ height: h, margin: { l: 66, r: 14, t: 16, b: 44 }, xaxis: AX('', { type: 'date', tickformat: '%b %Y', dtick: narrow ? 'M6' : 'M3' }),
    yaxis: AX(narrow ? 'Cumulative profit (thousand EUR)' : 'Cumulative profit<br>(thousand EUR)'), legend: Object.assign({}, LEG, { y: narrow ? -0.18 : -0.14 }) }));
  out('bc-out', T.cum(winLab(a, RMON.length - 1, C.idx), C.S.n, k1(C.S.pf), RK.map(k => `${k} ${k1(C.S.R[k].profit)}`).join(', '), C.best,
    C.dm.map(([k, t]) => `${k} d̄ = ${nf(t.dbar, 2)} EUR, HLN ${nf(t.hln, 2)}, ${pTxt(t.p)}`).join('; ')));
}

// ================================================================ MONITORING
const MO = D.mon, MD = MO.days, X = MO.logmae, REF0 = MO.ref[0], REF1 = MO.ref[1];
const REFI = MD.map((d, i) => i).filter(i => MD[i] >= REF0 && MD[i] <= REF1), START = MD.findIndex(d => d > REF1);
const MU0 = mean(REFI.map(i => X[i])), SD0 = Math.sqrt(sum(REFI.map(i => (X[i] - MU0) ** 2)) / (REFI.length - 1));
function cusumPath(k, h, recal, win = 364) {                // monitor.cusum_recal (recal) or monitor.cusum on z from the 2020 reference
  let mu = MU0, sd = SD0, s = 0; const S = [], al = [];
  for (let t = START; t < X.length; t++) {
    s = Math.max(0, s + (X[t] - mu) / sd - k); S.push(s);
    if (s > h) {
      al.push(t);
      if (recal) { const w = X.slice(Math.max(0, t - win + 1), t + 1); mu = mean(w); sd = Math.sqrt(sum(w.map(v => (v - mu) ** 2)) / (w.length - 1)); }
      s = 0;
    }
  }
  return { S, al };
}
const ARL = {};
function arl0(k, h) {                                       // in-control ARL of the upper CUSUM under N(0, 1), by simulation
  const key = `${k}|${h}`;
  if (k === MO.k && h === MO.h) return { v: MO.arl0, src: 'chapter' };
  if (!ARL[key]) {
    const z = rng(2026); let tot = 0;
    for (let r = 0; r < 2000; r++) { let s = 0, t = 0; for (; t < 5000; t++) { s = Math.max(0, s + z() - k); if (s > h) break; } tot += Math.min(t + 1, 5000); }
    ARL[key] = tot / 2000;
  }
  return { v: ARL[key], src: 'browser' };
}
const MAE7 = (() => { const m = X.map(Math.exp); return m.map((v, i) => i < 3 || i > m.length - 4 ? null : mean(m.slice(i - 3, i + 4))); })();
function drawCusum() {
  const k = +$('cu-k').value, h = +$('cu-h').value, recal = $('cu-r').value === 'yes', narrow = narrowOf('cu-c');
  setV('cu-k', nf(k, 2)); setV('cu-h', nf(h, 1));
  const C = cusumPath(k, h, recal), xs = MD.slice(START), top = Math.max(h * 1.6, ...C.S.map(v => Math.min(v, 3 * h)));
  const ax = [], ay = [];
  C.al.forEach(t => { ax.push(MD[t], MD[t], null); ay.push(0, top, null); });
  const tr = [{ x: MD, y: MAE7, mode: 'lines', name: 'Daily MAE of the expert model (7-day mean)', line: { color: K.blue, width: 1.1 }, hovertemplate: '%{x|%d %b %Y}: %{y:.2f} EUR/MWh<extra></extra>' },
    { x: [null], y: [null], mode: 'lines', name: 'Reference year 2020', line: { color: K.amber, width: 10 }, opacity: 0.4, hoverinfo: 'skip' },
    { x: ax, y: ay, xaxis: 'x2', yaxis: 'y2', mode: 'lines', name: recal ? 'Alarm (reference re-estimated)' : 'Alarm (reference of 2020 kept)', line: { color: K.purple, width: 0.6 }, opacity: 0.7, hoverinfo: 'skip' },
    { x: xs, y: C.S, xaxis: 'x2', yaxis: 'y2', mode: 'lines', name: 'CUSUM statistic Sₜ', line: { color: K.red, width: 1.1 }, hovertemplate: '%{x|%d %b %Y}: S = %{y:.2f}<extra></extra>' },
    { x: [MD[0], MD[MD.length - 1]], y: [h, h], xaxis: 'x2', yaxis: 'y2', mode: 'lines', name: `Threshold h = ${nf(h, 1)}`, line: { color: K.navy, width: 1, dash: 'dash' }, hoverinfo: 'skip' }];
  const hh = setH('cu-c', narrow ? 560 : 460);
  plot('cu-c', tr, lay({ height: hh, margin: { l: 66, r: 14, t: 12, b: 40 },
    shapes: [{ type: 'rect', xref: 'x', yref: 'y domain', x0: REF0, x1: REF1, y0: 0, y1: 1, fillcolor: K.amber, opacity: 0.3, line: { width: 0 }, layer: 'below' }],
    xaxis: AX('', { type: 'date', domain: [0, 1], anchor: 'y', matches: 'x2', showticklabels: false }),
    xaxis2: AX('', { type: 'date', domain: [0, 1], anchor: 'y2', tickformat: '%Y', dtick: 'M12' }),
    yaxis: AX('MAE, log scale', { type: 'log', domain: [0.54, 1], tickvals: [2, 5, 10, 20, 50, 100], ticktext: ['2', '5', '10', '20', '50', '100'] }), yaxis2: AX('Sₜ', { domain: [0, 0.46], anchor: 'x2', range: [0, top] }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.12 : -0.1 }) }));
  const yrs = [...new Set(MD.slice(START).map(d => d.slice(0, 4)))], A = arl0(k, h);
  const first = C.al.length ? MD[C.al[0]] : null;
  const dd = first ? Math.round((Date.parse(first) - Date.parse(MD[START])) / 864e5) : null;
  const my = y => mean(MD.map((d, i) => i).filter(i => MD[i].startsWith(y)).map(i => Math.exp(X[i])));
  out('cu-out', T.cusum(nf(k, 2), nf(h, 1), recal, first ? dayLab(first) : null, dd, C.al.length, yrs.map(y => `${y}: ${C.al.filter(t => MD[t].startsWith(y)).length}`).join(', '),
    Math.round(A.v).toLocaleString('en'), A.src, nf(my('2020'), 1), nf(my('2022'), 1)));
}
const TE = MO.test;
function rollMean(a, w) { const o = []; let s = 0; a.forEach((v, i) => { s += v; if (i >= w) s -= a[i - w]; o.push(i >= w - 1 ? s / w : null); }); return o; }
function trigg(e, g) { let E = 0, M = 0; return e.map(v => { E = g * v + (1 - g) * E; M = g * Math.abs(v) + (1 - g) * M; return M > 0 ? E / M : 0; }); }
function monTest(w, g) {
  const re = rollMean(TE.a_exp, w), rc = rollMean(TE.a_c2, w), te = trigg(TE.e_exp, g), tc = trigg(TE.e_c2, g);
  const ok = re.map((v, i) => i).filter(i => re[i] !== null);
  return { re, rc, te, tc, share: ok.filter(i => rc[i] < re[i]).length / ok.length, ne: te.filter(v => Math.abs(v) > 0.5).length, nc: tc.filter(v => Math.abs(v) > 0.5).length,
    me: Math.max(...te.map(Math.abs)), mc: Math.max(...tc.map(Math.abs)) };
}
function drawMonTest() {
  const w = +$('mt-w').value, g = +$('mt-g').value, R = monTest(w, g), narrow = narrowOf('mt-c');
  setV('mt-w', `${w} days`); setV('mt-g', nf(g, 2));
  const x = TE.days;
  const tr = [{ x, y: R.re, mode: 'lines', name: 'Expert model', legendgroup: 'e', line: { color: K.purple, width: 1.5 }, hovertemplate: '%{x|%d %b %Y}: %{y:.2f} EUR/MWh<extra>Expert model</extra>' },
    { x, y: R.rc, mode: 'lines', name: 'Chronos-2', legendgroup: 'c', line: { color: K.blue, width: 1.5 }, hovertemplate: '%{x|%d %b %Y}: %{y:.2f} EUR/MWh<extra>Chronos-2</extra>' },
    { x, y: R.te, xaxis: 'x2', yaxis: 'y2', mode: 'lines', legendgroup: 'e', showlegend: false, line: { color: K.purple, width: 1.2 }, hovertemplate: '%{x|%d %b %Y}: TS = %{y:.2f}<extra>Expert model</extra>' },
    { x, y: R.tc, xaxis: 'x2', yaxis: 'y2', mode: 'lines', legendgroup: 'c', showlegend: false, line: { color: K.blue, width: 1.2 }, hovertemplate: '%{x|%d %b %Y}: TS = %{y:.2f}<extra>Chronos-2</extra>' }];
  const hl = y => Object.assign(hline0('y2', y), { xref: 'x2 domain' });
  const h = setH('mt-c', narrow ? 520 : 460);
  plot('mt-c', tr, lay({ height: h, margin: { l: 66, r: 14, t: 12, b: 40 }, shapes: [hl(-0.5), hl(0.5)],
    xaxis: AX('', { type: 'date', domain: [0, 1], anchor: 'y', matches: 'x2', showticklabels: false }),
    xaxis2: AX('', { type: 'date', domain: [0, 1], anchor: 'y2', tickformat: '%b %Y', dtick: narrow ? 'M6' : 'M3' }),
    yaxis: AX(narrow ? `${w}-day MAE` : `${w}-day MAE<br>(EUR/MWh)`, { domain: [0.54, 1] }), yaxis2: AX('Tracking signal', { domain: [0, 0.46], anchor: 'x2', range: [-1, 1] }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.12 : -0.1 }) }));
  const n = TE.days.length - w + 1;
  out('mt-out', T.montest(w, nf(100 * R.share, 1), n, nf(g, 2), R.ne, R.nc, nf(R.me, 3), nf(R.mc, 3), nf(mean(TE.a_exp), 2), nf(mean(TE.a_c2), 2), TE.days.length));
}

// ================================================================ COST
const CO = D.cost, GC = { Statistical: K.red, 'Foundation model': K.blue, 'Language model': K.purple };
const SHOW = ['Seasonal naive', 'TSB (M5)', 'Croston (M5)', 'Chronos-2 (tourism)', 'Chronos-Bolt base', 'AutoTheta', 'TiRex-2', 'AutoETS (tourism)', 'Chronos-2',
  'AutoETS', 'TimesFM-3', 'Chronos-3 base', 'AutoARIMA', 'LLMTime (Qwen3-8B)'];
const yearKwh = (k, P, n) => CO.rows[k].secs * n * 365 * P / 3.6e6;
function drawCost() {
  const P = +$('ce-p').value, n = +$('ce-n').value, narrow = narrowOf('ce-c');
  setV('ce-p', `${P} W`);
  const keys = SHOW.filter(k => CO.rows[k]).sort((a, b) => CO.rows[a].secs - CO.rows[b].secs);
  const y = keys.map(k => yearKwh(k, P, n)), lo = Math.floor(Math.log10(Math.min(...y))) - 0.1, hi = Math.log10(Math.max(...y)) + 0.3;
  const sh = Math.log10(CO.ci / 1000);
  const lb = k => narrow ? k : k.replace(' (', '<br>(');
  const tr = [{ x: keys.map(lb), y, type: 'bar', marker: { color: keys.map(k => GC[CO.rows[k].group]) }, showlegend: false,
    customdata: keys.map((k, j) => [1000 * CO.rows[k].secs, y[j] * CO.ci / 1000]), width: 0.7,
    hovertemplate: '%{x}<br>%{customdata[0]:.2f} ms per forecast<br>%{y:.3g} kWh, %{customdata[1]:.3g} kg CO₂e per year<extra></extra>' },
  { x: [lb(keys[0])], y: [null], yaxis: 'y2', showlegend: false, hoverinfo: 'skip', type: 'scatter', mode: 'markers' }];
  Object.entries(GC).forEach(([g, c]) => tr.push(legBox(g, c)));
  const h = setH('ce-c', narrow ? 520 : 470);
  plot('ce-c', tr, lay({ height: h, margin: { l: 66, r: 66, t: 12, b: 40 }, barmode: 'overlay',
    xaxis: AX('', { tickangle: -90, tickfont: { size: narrow ? 8 : 11, color: K.navy } }),
    yaxis: AX(narrow ? 'kWh per year (log)' : 'kWh per year<br>(log scale)', { type: 'log', range: [lo, hi], dtick: 1, exponentformat: 'power' }),
    yaxis2: AX(narrow ? 'kg CO₂e per year (log)' : 'kg CO₂e per year<br>(log scale)', { type: 'log', range: [lo + sh, hi + sh], overlaying: 'y', side: 'right', dtick: 1, exponentformat: 'power', showgrid: false }),
    legend: Object.assign({}, LEG, { y: narrow ? -0.5 : -0.42 }) }));
  const r = CO.rows, L = 'LLMTime (Qwen3-8B)', kw = k => yearKwh(k, P, n);
  out('ce-out', T.cost(P, n.toLocaleString('en'), nf(1000 * r[L].secs, 1), nf(kw(L), 0), nf(kw(L) * CO.ci / 1000, 0), nf(1000 * r['Chronos-2'].secs, 1), nf(kw('Chronos-2'), 1),
    nf(1000 * r.AutoETS.secs, 1), nf(kw('AutoETS'), 1), Math.round(r[L].secs / r['Seasonal naive'].secs).toLocaleString('en'), Math.round(r[L].secs / r['Chronos-2'].secs),
    nf(1000 * r['TSB (M5)'].secs, 2), nf(CO.ci, 2)));
}

// ---------------------------------------------------------------- wiring
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => new Player(id, $(input), values, ms);
  const first = [];
  if (has('bat_frbe')) { on(['bf-a', 'bf-b'], drawFrbe); P('bf-play', 'bf-b', range(1, 12, 1), 900); first.push(drawFrbe); }
  if (has('tour_data')) { on(['td-s'], drawTour); P('td-play', 'td-s', Object.keys(TO.series), 1400); first.push(drawTour); }
  if (has('tour_levels')) { on(['tl-h'], drawLevels); P('tl-play', 'tl-h', HCOLS.map(c => c[0]), 1300); first.push(drawLevels); }
  if (has('tour_horizon')) { on(['th-a', 'th-b'], drawHorizon); P('th-play', 'th-b', range(0, 7, 1).map(String), 1300); first.push(drawHorizon); }
  if (has('tour_fm')) { on(['tf-h', 'tf-m'], drawFm); P('tf-play', 'tf-h', HCOLS.map(c => c[0]), 1300); first.push(drawFm); }
  if (has('m5_classes')) { on(['mc-a', 'mc-v'], drawClasses); P('mc-play', 'mc-a', range(1, 3, 0.1), 700); first.push(drawClasses); }
  if (has('m5_point')) { on(['mp-k', 'mp-f'], drawPoint); P('mp-play', 'mp-k', ['All'].concat(CLS), 1400); first.push(drawPoint); }
  if (has('m5_prob')) { on(['mq-q'], drawProb); P('mq-play', 'mq-q', ['avg'].concat(DEC.map(x => nf(x, 1))), 1200); first.push(drawProb); }
  if (has('m5_newsvendor')) { on(['nv-t', 'nv-k', 'nv-p'], drawNews); P('nv-play', 'nv-t', DEC, 1000); first.push(drawNews); }
  if (has('bat_day')) { on(['bd-d'], drawDay); P('bd-play', 'bd-d', range(0, LD.days.length - 1, 1), 900); first.push(drawDay); }
  if (has('bat_ro')) { on(['br-a', 'br-b'], drawRo); P('br-play', 'br-b', range(0, RMON.length - 1, 1), 900); first.push(drawRo); }
  if (has('bat_cum')) { on(['bc-a'], drawCum); P('bc-play', 'bc-a', range(0, RMON.length - 2, 1), 1000); first.push(drawCum); }
  if (has('mon_cusum')) { on(['cu-k', 'cu-h', 'cu-r'], drawCusum); P('cu-play', 'cu-h', range(2, 10, 0.5), 900); first.push(drawCusum); }
  if (has('mon_test')) { on(['mt-w', 'mt-g'], drawMonTest); P('mt-play', 'mt-w', range(7, 91, 7), 900); first.push(drawMonTest); }
  if (has('cost_energy')) { on(['ce-p', 'ce-n'], drawCost); P('ce-play', 'ce-p', range(10, 300, 10), 700); first.push(drawCost); }
  first.forEach(f => f());
}
window.CH14 = { frbeStats, tourData, levelTable, pctOf, colOf, classCounts, pointScores, splOf, dayStats, roStats, cumStats, cusumPath, arl0, monTest, yearKwh,
  kendall, dmTest, MU0, SD0, START, RMON, LD };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('bat_frbe')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
