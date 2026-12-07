// Chapter 1 interactive page (forecasting workflow, baselines and validation): one block per data chart of the lecture,
// computed in the browser from interactive/ch1_data.js (Quantlets/Ch_01/export_interactive.py).
(function () {
'use strict';
const D = window.CH1_DATA, T = window.CH1_TEXT;
const { sum, mean, median, quantile, acf, nf, pct, $, AX, layout, plot, out, vline, hline, Player, range, predict } = window.AITSI;

// ---------------------------------------------------------------- colours of generate_all_charts.py / aits_style.py
const K = { blue: '#1A3A6E', red: '#CD0000', green: '#2E7D32', amber: '#B5853F', orange: '#E67E22', purple: '#8E44AD',
  teal: '#17A2B8', navy: '#1F2A44', pale: '#9CCB9E', peach: '#F2C1A0' };

// ---------------------------------------------------------------- calendar of the hourly load
const Y = D.load.y, ND = D.load.n_days, HOL = new Set(D.load.hol);
const t0 = Date.UTC(+D.load.start.slice(0, 4), +D.load.start.slice(5, 7) - 1, +D.load.start.slice(8, 10));
const dayDate = d => new Date(t0 + d * 864e5);
const iso = d => dayDate(d).toISOString().slice(0, 10);
const dow = d => (dayDate(d).getUTCDay() + 6) % 7;                    // Monday = 0
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const longDate = d => { const x = dayDate(d); return `${x.getUTCDate()} ${MONTHS[x.getUTCMonth()]} ${x.getUTCFullYear()}`; };
const longIso = s => `${+s.slice(8, 10)} ${MONTHS[+s.slice(5, 7) - 1]} ${s.slice(0, 4)}`;
const monthName = s => `${MONTHS[+s.slice(5, 7) - 1]} ${s.slice(0, 4)}`;
const mw = x => nf(1000 * x, 0);
// legend outside at the bottom, below the x-axis title (layout() puts it at y = -0.2, which overlaps a title)
const lay = extra => { const t = extra && extra.xaxis && extra.xaxis.title && extra.xaxis.title.text;
  return layout(Object.assign({ legend: { orientation: 'h', x: 0, xanchor: 'left', y: t ? -0.3 : -0.14, yanchor: 'top', bgcolor: 'rgba(0,0,0,0)', font: { size: 11 } } }, extra)); };
const DOW = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

// day-ahead forecasts (day_ahead_origins): indexed by 23:00 of the day before each forecast day from 1 January 2025,
// issued at 12:00 of that day: the last observation seen (11:00) is GAP = 12 hours before the index, so the target hour h = 1..24
// (00:00..23:00) lies h + GAP hours after the issue time
const NO = D.multistep.n;                                             // 681 forecast days
const GAP = D.multistep.gap;
const orgOf = i => D.multistep.org0 + 24 * i;
const issueOf = i => orgOf(i) - GAP;
const snFc = (T, k, m) => Y[T - m * Math.ceil(k / m)];               // seasonal naive with period m for target T, k hours after the issue

// ---------------------------------------------------------------- 1. the load: level, profiles, autocorrelation
function overview(year) {
  const inY = d => !year || dayDate(d).getUTCFullYear() === year;
  const prof = { wd: new Array(24).fill(0), sa: new Array(24).fill(0), su: new Array(24).fill(0) }, cnt = { wd: 0, sa: 0, su: 0 };
  let s = 0, n = 0, mx = -Infinity, mn = Infinity, imx = 0, imn = 0, nh = 0;
  for (let d = 0; d < ND; d++) {
    if (!inY(d)) continue;
    const w = dow(d), h = HOL.has(d), k = (w === 6 || h) ? 'su' : w === 5 ? 'sa' : 'wd';
    cnt[k]++; if (h) nh++;
    for (let j = 0; j < 24; j++) {
      const v = Y[24 * d + j]; prof[k][j] += v; s += v; n++;
      if (v > mx) { mx = v; imx = 24 * d + j; } if (v < mn) { mn = v; imn = 24 * d + j; }
    }
  }
  Object.keys(prof).forEach(k => { prof[k] = prof[k].map(v => v / cnt[k]); });
  return { prof, mean: s / n, max: mx, min: mn, imax: imx, imin: imn, nh, peak: Math.max(...prof.wd),
    ratio: mean(prof.su) / mean(prof.wd) };
}
const hourStr = i => `${longDate(Math.floor(i / 24))}, ${String(i % 24).padStart(2, '0')}:00`;
function drawOverview() {
  const yr = +$('ov-y').value, o = overview(yr);
  const days = range(0, ND - 1, 1), dm = days.map(d => mean(Y.slice(24 * d, 24 * d + 24)));
  const hd = [...HOL].filter(d => !yr || dayDate(d).getUTCFullYear() === yr);
  plot('ov-a', [
    { x: days.map(iso), y: dm, name: 'Daily mean load', mode: 'lines', line: { color: K.blue, width: 1 } },
    { x: hd.map(iso), y: hd.map(d => dm[d]), name: 'Public holiday', mode: 'markers', marker: { color: K.red, size: 5 } }
  ], lay({ xaxis: AX('', { type: 'date', tickformat: '%Y', dtick: 'M12', range: yr ? [`${yr}-01-01`, `${yr}-12-31`] : undefined }),
    yaxis: AX('Daily mean load (GW)'), margin: { l: 56, r: 12, t: 12, b: 40 } }));
  const hrs = range(0, 23, 1);
  plot('ov-b', [
    { x: hrs, y: o.prof.wd, name: 'Working day (profile)', mode: 'lines', line: { color: K.green, width: 2 } },
    { x: hrs, y: o.prof.sa, name: 'Saturday (profile)', mode: 'lines', line: { color: K.orange, width: 2 } },
    { x: hrs, y: o.prof.su, name: 'Sunday or holiday (profile)', mode: 'lines', line: { color: K.purple, width: 2 } }
  ], lay({ xaxis: AX('Hour (local time)', { tickvals: [0, 6, 12, 18, 23] }), yaxis: AX('Mean load (GW)'), margin: { l: 56, r: 12, t: 12, b: 40 } }));
  out('ov-out', T.overview(yr, { mean: nf(o.mean, 2), max: nf(o.max, 2), tmax: hourStr(o.imax), min: nf(o.min, 2), tmin: hourStr(o.imin),
    peak: nf(o.peak, 2), below: nf(100 * (1 - o.ratio), 0), nh: o.nh }));
}


// ---------------------------------------------------------------- 1b. weekly pattern: mean load by hour of the week
const DOWL = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
function week(year) {                 // fig_week: Monday-based weeks without a public holiday; weekday means over non-holiday days
  const inY = d => !year || dayDate(d).getUTCFullYear() === year, bad = new Set();
  let nd = 0;
  for (let d = 0; d < ND; d++) if (HOL.has(d)) bad.add(d - dow(d));
  const how = range(0, 167, 1).map(() => []);
  for (let d = 0; d < ND; d++) {
    const w0 = d - dow(d);
    if (bad.has(w0) || !inY(d)) continue;
    nd++;
    for (let j = 0; j < 24; j++) how[24 * dow(d) + j].push(Y[24 * d + j]);
  }
  const m = how.map(mean), lo = how.map(a => quantile(a, 0.1)), hi = how.map(a => quantile(a, 0.9));
  const byD = range(0, 6, 1).map(() => []), hol = [];
  for (let d = 0; d < ND; d++) { if (!inY(d)) continue; const v = Y.slice(24 * d, 24 * d + 24); if (HOL.has(d)) hol.push(...v); else byD[dow(d)].push(...v); }
  const dm = byD.map(mean), wd = mean(dm.slice(0, 5));
  const iMax = m.indexOf(Math.max(...m)), iMin = m.indexOf(Math.min(...m));
  // nw: complete weeks, as n_weeks of fig_week
  return { m, lo, hi, nw: Math.floor(nd / 7), dm, wd, rel: dm.map(v => 100 * (v / wd - 1)), holRel: 100 * (mean(hol) / wd - 1),
    max: m[iMax], min: m[iMin], at: i => `${DOWL[Math.floor(i / 24)]} ${String(i % 24).padStart(2, '0')}:00`, iMax, iMin };
}
function drawWeek() {
  const yr = +$('wk-y').value, o = week(yr), x = range(0, 167, 1);
  plot('wk-c', [
    { x, y: o.lo, mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' },
    { x, y: o.hi, mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: 'rgba(26,58,110,0.3)', name: '10%–90% range across weeks' },
    { x, y: o.m, mode: 'lines', line: { color: K.blue, width: 2 }, name: 'Mean load by hour of the week' }
  ], lay({ xaxis: AX('', { tickvals: range(12, 156, 24), ticktext: DOW, range: [0, 167] }), yaxis: AX('Load (GW)'),
    shapes: range(24, 144, 24).map(v => vline(v, K.red, 'dot')) }));
  out('wk-out', T.week(yr, { nw: o.nw, max: nf(o.max, 2), maxAt: o.at(o.iMax), min: nf(o.min, 2), minAt: o.at(o.iMin), wd: nf(o.wd, 2),
    rel: o.rel.map((v, j) => `${DOW[j]} ${v >= 0 ? '+' : '−'}${nf(Math.abs(v), 1)}%`), hol: `${o.holRel >= 0 ? '+' : '−'}${nf(Math.abs(o.holRel), 1)}%` }));
}

// ---------------------------------------------------------------- 1c. sample autocorrelation of the load and of a seasonal difference
const ACFMAX = 504, ACFC = {};
function acfOf(kind) {                // 0: the load; 1: weekly difference y_t - y_{t-168}; 2: daily difference y_t - y_{t-24}
  if (ACFC[kind]) return ACFC[kind];
  const L = kind === 1 ? 168 : kind === 2 ? 24 : 0, x = L ? Y.slice(L).map((v, i) => v - Y[i]) : Y;
  ACFC[kind] = { r: acf(x, ACFMAX), n: x.length };
  return ACFC[kind];
}
function drawAcf() {
  const k = +$('ac-k').value, kind = +$('ac-s').value, a = acfOf(0), b = acfOf(kind), lags = range(1, ACFMAX, 1);
  $('ac-k-v').textContent = `${k} hours`;
  const panel = (id, o) => {
    const band = 1.96 / Math.sqrt(o.n), mk = [24, 168, 336];
    plot(id, [
      { x: lags, y: o.r, type: 'bar', marker: { color: K.blue }, width: 0.8, name: 'Sample autocorrelation r_k' },
      { x: [0, ACFMAX + 1], y: [band, band], mode: 'lines', line: { color: K.red, width: 1, dash: 'dash' }, name: `White-noise band ±${nf(band, 3)}` },
      { x: [0, ACFMAX + 1], y: [-band, -band], mode: 'lines', line: { color: K.red, width: 1, dash: 'dash' }, showlegend: false, hoverinfo: 'skip' },
      { x: mk, y: mk.map(L => o.r[L - 1]), mode: 'markers', marker: { color: K.red, size: 7 }, name: 'Lags 24, 168, 336' },
      { x: [k], y: [o.r[k - 1]], mode: 'markers', marker: { color: K.navy, size: 12, symbol: 'circle-open', line: { width: 2.5 } }, name: `Lag k = ${k}` }
    ], lay({ xaxis: AX('Lag k (hours)', { tickvals: [24, 168, 336, 504], tickangle: 0 }), yaxis: AX('Sample autocorrelation', { range: [-0.5, 1.02] }) }));
  };
  panel('ac-a', a); panel('ac-b', b);
  const dn = kind === 2 ? 'daily difference y(t) − y(t−24)' : 'weekly difference y(t) − y(t−168)';
  out('ac-out', T.acf(k, dn, { n: a.n, rk: nf(a.r[k - 1], 2), r24: nf(a.r[23], 2), r168: nf(a.r[167], 2), r336: nf(a.r[335], 2),
    dk: nf(b.r[k - 1], 2), d1: nf(b.r[0], 2), d24: nf(b.r[23], 2), d168: nf(b.r[167], 2), band: nf(1.96 / Math.sqrt(a.n), 3) }));
}

// ---------------------------------------------------------------- 2. recursive, direct and MIMO autoregressions
const MS = ['Recursive', 'Direct', 'MIMO', 'Seasonal naive (168)'];
const msFc = (k, i, h) => (k === 'Seasonal naive (168)' ? Y[orgOf(i) + h - 168] : D.multistep[k][24 * i + h - 1]);
function multistep() {
  const res = {};
  MS.forEach(k => {
    const ph = new Array(24).fill(0);
    for (let i = 0; i < NO; i++) for (let h = 1; h <= 24; h++) ph[h - 1] += Math.abs(Y[orgOf(i) + h] - msFc(k, i, h)) / NO;
    res[k] = { ph, mae: mean(ph) };
  });
  res.better = res.Direct.ph.filter((v, j) => v < res.Recursive.ph[j]).length;
  res.betterMimo = res.MIMO.ph.filter((v, j) => v < res.Direct.ph[j]).length;
  return res;
}
let MSR = null;
function drawMultistep() {
  const i = +$('rd-o').value, r = (MSR = MSR || multistep()), hs = range(1, 24, 1), col = { Recursive: K.orange, Direct: K.green, MIMO: K.red, 'Seasonal naive (168)': K.blue };
  $('rd-o-v').textContent = `${longDate(731 + i)} (${DOW[dow(731 + i)]})`;
  plot('rd-a', MS.map(k => ({ x: hs.map(h => h - 1), y: r[k].ph.map(v => 1000 * v), name: k, mode: 'lines+markers', marker: { size: 5 }, line: { color: col[k], width: 2 } })),
    lay({ xaxis: AX('Hour of the forecast day', { tickvals: [0, 3, 6, 9, 12, 15, 18, 21, 23] }), yaxis: AX('MAE (MW)', { rangemode: 'tozero' }) }));
  const d = hs.map(h => Y[orgOf(i) + h]);
  plot('rd-b', [{ x: hs.map(h => h - 1), y: d.map(v => 1000 * v), name: 'Observed load', mode: 'lines', line: { color: K.navy, width: 2.5 } }]
    .concat(MS.map(k => ({ x: hs.map(h => h - 1), y: hs.map(h => 1000 * msFc(k, i, h)), name: k, mode: 'lines', line: { color: col[k], width: 2, dash: 'dash' } }))),
  lay({ xaxis: AX('Hour of the forecast day (local time)', { tickvals: [0, 6, 12, 18, 23] }), yaxis: AX('Load (MW)') }));
  const day = MS.map(k => mean(hs.map(h => Math.abs(Y[orgOf(i) + h] - msFc(k, i, h)))));
  out('rd-out', T.multistep({ mae: MS.map(k => mw(r[k].mae)), h1: MS.map(k => mw(r[k].ph[0])),
    h24: MS.map(k => mw(r[k].ph[23])), better: r.better, betterMimo: r.betterMimo, day: longDate(731 + i), dmae: day.map(mw) }));
}

// ---------------------------------------------------------------- 3. five baselines by hour; window length of mean and drift
const BASE = ['Mean', 'Naive', 'Drift', 'Seasonal naive (24)', 'Seasonal naive (168)'];
const BCOL = { Mean: K.amber, Naive: K.purple, Drift: K.teal, 'Seasonal naive (24)': K.red, 'Seasonal naive (168)': K.blue };
let PY = null;
const prefixY = () => { if (PY) return PY; PY = new Float64Array(Y.length + 1); for (let i = 0; i < Y.length; i++) PY[i + 1] = PY[i] + Y[i]; return PY; };
function baseFc(k, s, kk, n) {       // forecast of y[s+kk] issued at s (12:00); sliding window of n days for mean and drift
  const size = 24 * n;
  if (k === 'Mean') { const P = prefixY(); return (P[s + 1] - P[s + 1 - size]) / size; }
  if (k === 'Naive') return Y[s];
  if (k === 'Drift') return Y[s] + kk * (Y[s] - Y[s + 1 - size]) / (size - 1);
  return snFc(s + kk, kk, k === 'Seasonal naive (24)' ? 24 : 168);
}
function byHour(n) {
  const r = {};
  BASE.forEach(k => {
    const ph = new Array(24).fill(0);
    for (let i = 0; i < NO; i++) for (let h = 1; h <= 24; h++) ph[h - 1] += Math.abs(Y[orgOf(i) + h] - baseFc(k, issueOf(i), h + GAP, n)) / NO;
    r[k] = { ph, mae: mean(ph) };
  });
  return r;
}
function drawBaseHour() {
  const n = +$('bh-n').value, r = byHour(n), hrs = range(0, 23, 1);
  $('bh-n-v').textContent = n;
  plot('bh-c', BASE.map(k => ({ x: hrs, y: r[k].ph.map(v => 1000 * v), name: k, mode: 'lines+markers', marker: { size: 4 }, line: { color: BCOL[k], width: 2 } })),
    lay({ xaxis: AX('Hour of the forecast day (local time)', { tickvals: [0, 3, 6, 9, 12, 15, 18, 21, 23] }), yaxis: AX('MAE (MW, log scale)', { type: 'log' }) }));
  const p = r['Seasonal naive (168)'].ph, best = p.indexOf(Math.min(...p)), worst = p.indexOf(Math.max(...p));
  out('bh-out', T.baseHour(n, { mae: BASE.map(k => mw(r[k].mae)), best, worst }));
}

// ---------------------------------------------------------------- 4. seasonal naive by weekday; seasonal lag
function snDays(m) {                 // per-day MAE of the seasonal naive with period m (hours), issued at 12:00 of the day before
  return range(0, NO - 1, 1).map(i => { let a = 0; for (let h = 1; h <= 24; h++) a += Math.abs(Y[orgOf(i) + h] - snFc(orgOf(i) + h, h + GAP, m)); return a / 24; });
}
function weekday(m) {
  const a = snDays(24), b = snDays(m), w = range(0, NO - 1, 1).map(i => dow(731 + i)), hol = range(0, NO - 1, 1).map(i => HOL.has(731 + i));
  const by = x => range(0, 6, 1).map(j => mean(x.filter((_, i) => w[i] === j)));
  return { a: by(a), b: by(b), maeA: mean(a), maeB: mean(b), holA: mean(a.filter((_, i) => hol[i])), holB: mean(b.filter((_, i) => hol[i])), nonB: mean(b.filter((_, i) => !hol[i])),
    share: mean(a.map((v, i) => (v < b[i] ? 1 : 0))) };
}
function drawBaseDow() {
  const k = +$('bd-k').value, m = 24 * k, r = weekday(m);
  $('bd-k-v').textContent = `${m} hours (${k} day${k > 1 ? 's' : ''})`;
  const XD = DOW.concat(['Holiday']);
  plot('bd-c', [{ x: XD, y: r.a.concat([r.holA]).map(v => 1000 * v), name: 'Seasonal naive (24)', type: 'bar', marker: { color: K.red } },
    { x: XD, y: r.b.concat([r.holB]).map(v => 1000 * v), name: `Seasonal naive (${m})`, type: 'bar', marker: { color: K.blue } }],
  lay({ barmode: 'group', xaxis: AX(''), yaxis: AX('MAE (MW)') }));
  out('bd-out', T.baseDow(m, { maeA: mw(r.maeA), maeB: mw(r.maeB), monA: mw(r.a[0]), tueA: mw(r.a[1]), wedA: mw(r.a[2]), wedB: mw(r.b[2]),
    hol: mw(r.holB), holA: mw(r.holA), non: mw(r.nonB), share: nf(100 * r.share, 1) }));
}

// ---------------------------------------------------------------- 5. daily load: rolling mean, seasonal naive, calendar regression
const DY = D.daily.y, DN = D.daily.n, DH = D.daily.H, DORG = i => D.daily.org0 + i;
const DM = w => `Rolling ${w}-day mean`;
function daily(w) {
  const names = [DM(w), 'Seasonal naive (7)', 'Calendar regression'];
  const fc = (k, i, h) => { const t = DORG(i); if (k === 0) return mean(DY.slice(t - w + 1, t + 1)); if (k === 1) return DY[t + h - 7]; return D.daily.cal[DH * i + h - 1]; };
  const r = names.map((nm, k) => {
    const ph = new Array(DH).fill(0);
    for (let i = 0; i < DN; i++) for (let h = 1; h <= DH; h++) ph[h - 1] += Math.abs(DY[DORG(i) + h] - fc(k, i, h)) / DN;
    return { name: nm, ph, mae: mean(ph) };
  });
  r.forEach(x => { x.gain = 1 - x.mae / r[0].mae; });
  return r;
}
function drawDaily() {
  const w = +$('dl-w').value, r = daily(w), hs = range(1, DH, 1), col = [K.amber, K.blue, K.green];
  $('dl-w-v').textContent = w;
  plot('dl-c', r.map((x, k) => ({ x: hs, y: x.ph, name: x.name, mode: 'lines+markers', line: { color: col[k], width: 2 } })),
    lay({ xaxis: AX('Horizon (days)', { dtick: 1 }), yaxis: AX('MAE (GWh per day)') }));
  const md = mean(DY.slice(DORG(0) + 1));
  out('dl-out', T.daily(w, { mae: r.map(x => nf(x.mae, 2)), md: nf(md, 1), gain: r.map(x => nf(100 * x.gain, 1)), h7: r.map(x => nf(x.ph[DH - 1], 2)) }));
}

// ---------------------------------------------------------------- 6. rankings of four forecasters under seven summaries (FRED-MD)
const MM = D.metrics.models, NSER = D.metrics.series.length;
const per = m => D.metrics.per[m].map(col => col.map(v => (v === 'inf' ? Infinity : v === null ? NaN : v)));
const gmean = a => Math.exp(mean(a.map(Math.log)));
function summaries() {
  const mae = per('MAE'), nv = mae[MM.indexOf('Naive')], rel = mae.map(c => c.map((v, i) => v / nv[i]));
  const rowMin = range(0, NSER - 1, 1).map(i => Math.min(...mae.map(c => c[i])));
  const rows = [
    ['Mean MAE (scale-dependent)', mae.map(mean)], ['Mean RMSE (scale-dependent)', per('RMSE').map(mean)],
    ['Mean MASE', per('MASE').map(mean)], ['Mean RMSSE', per('RMSSE').map(mean)],
    ['Rel. MAE, arithmetic mean', rel.map(mean)], ['Rel. MAE, geometric mean', rel.map(gmean)],
    ['Share of series lost (MAE)', mae.map(c => 1 - mean(c.map((v, i) => (v === rowMin[i] ? 1 : 0))))]];
  return rows.map(([name, v]) => ({ name, v, rank: v.map(x => (isFinite(x) ? 1 + v.filter(z => z < x).length : null)) }));
}
const fmt3g = v => { if (!isFinite(v)) return 'infinite'; const a = Math.abs(v); return a >= 100 ? nf(v, 0) : a >= 10 ? nf(v, 1) : a >= 1 ? nf(v, 2) : nf(v, Math.max(3, 2 - Math.floor(Math.log10(a)))).replace(/0+$/, ''); };
let SUMS = null;
function drawRanks() {
  const s = (SUMS = SUMS || summaries()), j = +$('rk-s').value, narrow = $('rk-c').clientWidth < 560;
  $('rk-c').style.height = '440px';
  const z = s.map(r => r.rank.map(x => (x === null ? null : x)));
  const ann = [];
  s.forEach((r, i) => r.v.forEach((v, c) => ann.push({ x: c, y: i, showarrow: false, font: { size: narrow ? 9 : 11, color: r.rank[c] === 1 || r.rank[c] === 4 ? '#FFFFFF' : K.navy },
    text: r.rank[c] === null ? (narrow ? '∞' : 'infinite: some y = 0') : `${r.rank[c]}${narrow ? '' : `  (${fmt3g(v)})`}` })));
  const cs = [[0, K.green], [0.25, K.green], [0.25, K.pale], [0.5, K.pale], [0.5, K.peach], [0.75, K.peach], [0.75, K.red], [1, K.red]];
  plot('rk-c', [{ type: 'heatmap', z, x: range(0, 3, 1), y: range(0, s.length - 1, 1), zmin: 0.5, zmax: 4.5, colorscale: cs, showscale: false, xgap: 2, ygap: 2,
    hovertemplate: '%{customdata}<extra></extra>', customdata: s.map(r => r.v.map((v, c) => `${r.name}<br>${MM[c]}: ${fmt3g(v)}`)) }],
  layout({ height: 440, margin: { l: narrow ? 150 : 200, r: 8, t: 8, b: 40 }, annotations: ann,
    xaxis: AX('', { tickvals: range(0, 3, 1), ticktext: MM, side: 'bottom', automargin: true }),
    yaxis: AX('', { tickvals: range(0, s.length - 1, 1), ticktext: s.map(r => r.name), autorange: 'reversed', automargin: true, tickfont: { size: narrow ? 9 : 11, color: K.navy } }),
    shapes: [{ type: 'rect', xref: 'paper', yref: 'y', x0: 0, x1: 1, y0: j - 0.5, y1: j + 0.5, line: { color: K.navy, width: 3 } }] }));
  $('rk-s-v').textContent = s[j].name;
  const ord = MM.map((m, c) => [m, s[j].v[c], s[j].rank[c]]).sort((a, b) => (a[2] ?? 9) - (b[2] ?? 9));
  out('rk-out', T.ranks(s[j].name, ord.map(([m, v, rk]) => (rk === null ? `${m}: infinite` : `${rk}. ${m} (${fmt3g(v)})`)), s));
}

// ---------------------------------------------------------------- 7. APE and sAPE of a forecast of y = 100
const ape = f => 100 * Math.abs(100 - f) / 100, sape = f => 200 * Math.abs(100 - f) / (100 + Math.abs(f));
function drawSmape() {
  const f0 = +$('sm-f').value, f = range(0, 400, 0.5);
  $('sm-f-v').textContent = f0;
  plot('sm-c', [
    { x: f, y: f.map(ape), name: 'APE = 100|y − f| / |y|', mode: 'lines', line: { color: K.blue, width: 2 } },
    { x: f, y: f.map(sape), name: 'sAPE = 200|y − f| / (|y| + |f|)', mode: 'lines', line: { color: K.red, width: 2 } },
    { x: [0, 400], y: [200, 200], name: 'Upper bound of sAPE (200)', mode: 'lines', line: { color: K.amber, width: 1.5, dash: 'dash' } },
    { x: [f0, f0], y: [ape(f0), sape(f0)], name: `Forecast f = ${f0}`, mode: 'markers', marker: { color: K.navy, size: 9 } }
  ], lay({ xaxis: AX('Forecast f (actual value y = 100)'), yaxis: AX('Error (%)', { range: [0, 310] }), shapes: [vline(100, K.navy, 'dot')] }));
  const s = sape(f0), twin = f0 > 0 && f0 !== 100 ? 10000 / f0 : null;          // sAPE is symmetric in ratios: f and y^2 / f
  out('sm-out', T.smape(f0, { ape: nf(ape(f0), 1), sape: nf(s, 1), twin: twin === null ? null : nf(twin, 1) }));
}

// ---------------------------------------------------------------- 8. arithmetic and geometric means of relative MAE
function relMae(a) {
  const mae = per('MAE'), A = mae[MM.indexOf(a)], B = mae[MM.indexOf('Naive')], r = A.map((v, i) => v / B[i]);
  return { r, am: mean(r), amInv: mean(r.map(v => 1 / v)), gm: gmean(r), share: mean(r.map(v => (v < 1 ? 1 : 0))) };
}
function drawRelmae() {
  const a = $('rm-a').value === '1' ? 'Mean of last 12' : $('rm-a').value === '2' ? 'Mean' : 'AR(1)', q = relMae(a);
  const lr = q.r.map(Math.log2), lo = Math.min(...lr), hi = Math.max(...lr), lab = a === 'AR(1)' ? 'AR(1)' : a.toLowerCase();
  plot('rm-c', [
    { x: lr, type: 'histogram', xbins: { start: lo, end: hi + 1e-9, size: (hi - lo) / 30 }, name: `Series (log2 of relative MAE, ${a} / naive)`, marker: { color: K.blue, opacity: 0.8 } },
    { x: [Math.log2(q.am), Math.log2(q.am)], y: [0, 1], yaxis: 'y2', mode: 'lines', name: `log2 of the arithmetic mean of ${lab} / naive`, line: { color: K.red, dash: 'dash', width: 2 } },
    { x: [-Math.log2(q.amInv), -Math.log2(q.amInv)], y: [0, 1], yaxis: 'y2', mode: 'lines', name: `minus log2 of the arithmetic mean of naive / ${lab}`, line: { color: K.orange, dash: 'dash', width: 2 } },
    { x: [Math.log2(q.gm), Math.log2(q.gm)], y: [0, 1], yaxis: 'y2', mode: 'lines', name: 'log2 of the geometric mean (symmetric)', line: { color: K.green, width: 3 } }
  ], lay({ bargap: 0.05, xaxis: AX(`log2 relative MAE (negative: ${lab} more accurate)`), yaxis: AX('Number of series'),
    yaxis2: { overlaying: 'y', range: [0, 1], visible: false, fixedrange: true }, legend: { orientation: 'h', x: 0, y: -0.3, yanchor: 'top', font: { size: 11 } } }));
  out('rm-out', T.relmae(a, { am: nf(q.am, 3), amInv: nf(q.amInv, 3), recip: nf(1 / q.am, 3), gm: nf(q.gm, 3), gmInv: nf(1 / q.gm, 3), share: nf(100 * q.share, 1) }));
}

// ---------------------------------------------------------------- 9. mean, median and quantile corrections of the seasonal naive
let EL = null;
function elicitData() {
  if (EL) return EL;
  const T_ = [], base = [], E = [];
  for (let i = 0; i < NO; i++) for (let h = 1; h <= 24; h++) {
    const t = orgOf(i) + h; T_.push(t); base.push(Y[t - 168]);
    E.push(range(1, 8, 1).map(k => Y[t - 168 * k] - Y[t - 168 * (k + 1)]).sort((a, b) => a - b));
  }
  const yt = T_.map(t => Y[t]), e = yt.map((v, i) => v - base[i]), m = mean(e), n = e.length;
  const m2 = mean(e.map(v => (v - m) ** 2)), m3 = mean(e.map(v => (v - m) ** 3));
  const skew = Math.sqrt(n * (n - 1)) / (n - 2) * m3 / m2 ** 1.5;            // pandas skew (adjusted Fisher-Pearson)
  EL = { yt, base, E, skew, n };
  return EL;
}
const qSorted = (b, p) => { const h = (b.length - 1) * p, k = Math.floor(h); return b[k] + (h - k) * ((b[k + 1] ?? b[k]) - b[k]); };
function elicit(tau) {
  const { yt, base, E } = elicitData();
  const fc = [base.map((v, i) => v + mean(E[i])), base.map((v, i) => v + qSorted(E[i], 0.5)), base.map((v, i) => v + qSorted(E[i], tau))];
  const L = [f => mean(yt.map((v, i) => (v - f[i]) ** 2)), f => mean(yt.map((v, i) => Math.abs(v - f[i]))),
    f => mean(yt.map((v, i) => { const e = v - f[i]; return Math.max(tau * e, (tau - 1) * e); }))];
  const tab = L.map(l => fc.map(l)), rel = tab.map(row => row.map(v => v / Math.min(...row)));
  return { tab, rel };
}
const tauLab = tau => nf(tau, tau * 100 % 10 ? 2 : 1);
function drawElicit() {
  const tau = +$('el-t').value, r = elicit(tau), names = ['Mean correction', 'Median correction', `${tauLab(tau)}-quantile correction`];
  const losses = ['Squared loss', 'Absolute loss', `Pinball loss, τ = ${tauLab(tau)}`], col = [K.blue, K.green, K.red];
  $('el-t-v').textContent = tauLab(tau);
  plot('el-c', names.map((nm, k) => ({ x: losses, y: r.rel.map(row => 100 * (row[k] - 1)), name: nm, type: 'bar', marker: { color: col[k] } })),
    lay({ barmode: 'group', xaxis: AX(''), yaxis: AX('Loss above the best forecast (%)') }));
  out('el-out', T.elicit(tauLab(tau), { rel: r.rel.map(row => row.map(v => nf(100 * (v - 1), 1))), win: r.rel.map(row => names[row.indexOf(1)]),
    skew: nf(elicitData().skew, 2), n: elicitData().n }));
}

// ---------------------------------------------------------------- 10. 4-week holdout blocks against the rolling origin
function holdout(weeks) {
  const a = snDays(24), b = snDays(168), L = 7 * weeks, nb = Math.floor(NO / L), rat = [], st = [];
  for (let k = 0; k < nb; k++) { rat.push(mean(b.slice(k * L, (k + 1) * L)) / mean(a.slice(k * L, (k + 1) * L))); st.push(731 + k * L); }
  return { rat, st, full: mean(b) / mean(a) };
}
function drawHoldout() {
  const w = +$('ho-w').value, r = holdout(w);
  $('ho-w-v').textContent = w;
  plot('ho-c', [
    { x: r.st.map(iso), y: r.rat, type: 'bar', name: 'Holdout block', showlegend: false, marker: { color: r.rat.map(v => (v < 1 ? K.green : K.red)) }, width: 864e5 * Math.min(20, 5 * w) },
    { x: [null], y: [null], type: 'bar', name: `${w}-week holdout, lag 168 better`, marker: { color: K.green } },
    { x: [null], y: [null], type: 'bar', name: `${w}-week holdout, lag 24 better`, marker: { color: K.red } },
    { x: [iso(731), iso(731 + NO)], y: [r.full, r.full], mode: 'lines', name: 'Rolling origin over the whole period', line: { color: K.blue, dash: 'dash', width: 2 } }
  ], lay({ xaxis: AX('', { type: 'date', range: [iso(726), iso(731 + NO + 5)] }), yaxis: AX('MAE ratio, lag 168 / lag 24'), shapes: [hline(1, K.navy)] }));
  const iMin = r.rat.indexOf(Math.min(...r.rat)), iMax = r.rat.indexOf(Math.max(...r.rat));
  out('ho-out', T.holdout(w, { nb: r.rat.length, share: nf(100 * mean(r.rat.map(v => (v < 1 ? 1 : 0))), 0), min: nf(r.rat[iMin], 2), minB: longDate(r.st[iMin]),
    max: nf(r.rat[iMax], 2), maxB: longDate(r.st[iMax]), full: nf(r.full, 3) }));
}

// ---------------------------------------------------------------- 11. Bergmeir, Hyndman and Koo (2018): replication of Table 1
const DGPS = ['AR(3)', 'MA(1)', 'AR(12)'];
function drawBhk() {
  const p = +$('bk-p').value, crit = +$('bk-c').value, el = $('bk-g'), narrow = el.clientWidth < 560;
  el.style.height = (narrow ? 900 : 400) + 'px';
  $('bk-p-v').textContent = `AR(${p})`;
  const cols = { '5-fold CV': K.blue, LOOCV: K.teal, OOS: K.red }, tr = [], L3 = layout({ height: narrow ? 900 : 400, margin: { l: 56, r: 10, t: 40, b: 40 }, annotations: [], shapes: [] });
  const gx = 0.07, w = narrow ? 1 : (1 - 2 * gx) / 3, gy = narrow ? 0.09 : 0;
  DGPS.forEach((g, k) => {
    const n = k ? k + 1 : '', x0 = narrow ? 0 : k * (w + gx), y1 = narrow ? 1 - k * (1 / 3 + gy / 2) : 1, y0 = narrow ? y1 - 1 / 3 + gy : 0;
    L3['xaxis' + n] = AX('Order of the fitted AR model', { domain: [x0, x0 + w], anchor: 'y' + n, dtick: 1, title: { text: 'Order of the fitted AR model', font: { size: 11, color: K.navy }, standoff: 4 } });
    L3['yaxis' + n] = AX(k === 0 || narrow ? (crit ? 'MPAE of the RMSE estimate' : 'MAPAE of the RMSE estimate') : '', { domain: [y0, y1], anchor: 'x' + n });
    L3.annotations.push({ xref: 'paper', yref: 'paper', x: x0, y: y1, xanchor: 'left', yanchor: 'bottom', yshift: 4, showarrow: false, font: { size: 12, color: K.navy },
      text: `DGP: ${g}` + (g === 'AR(12)' ? (narrow ? ' (misspecified models)' : '<br>(misspecified models)') : '') });
    L3.shapes.push({ type: 'line', xref: 'x' + n, yref: 'y' + n + ' domain', x0: p, x1: p, y0: 0, y1: 1, line: { color: K.amber, width: 1.5, dash: 'dot' } });
    ['5-fold CV', 'LOOCV', 'OOS'].forEach(pr => {
      tr.push({ x: range(1, 5, 1), y: D.bhk.linear[g][pr].map(v => v[crit]), xaxis: 'x' + n, yaxis: 'y' + n, mode: 'lines+markers', name: `${pr} (replication)`,
        legendgroup: pr + 'r', showlegend: k === 0, line: { color: cols[pr], width: 2 }, marker: { size: 6 } });
      tr.push({ x: range(1, 5, 1), y: D.bhk.paper[g][pr].map(v => v[crit]), xaxis: 'x' + n, yaxis: 'y' + n, mode: 'lines+markers', name: `${pr} (paper, Table 1)`,
        legendgroup: pr + 'p', showlegend: k === 0, line: { color: cols[pr], width: 1.5, dash: 'dash' }, marker: { size: 7, symbol: 'x' } });
    });
  });
  L3.legend = { orientation: 'h', x: 0, y: narrow ? -0.06 : -0.2, yanchor: 'top', font: { size: 11 } };
  plot('bk-g', tr, L3);
  const L = (g, pr, c) => D.bhk.linear[g][pr][p - 1][c], P = (g, pr, c) => D.bhk.paper[g][pr][p - 1][c];
  const f = (g, v) => (g === 'AR(12)' ? nf(v, 0) : nf(v, 3));
  const rows = [['AR(3)', ['5-fold CV', 'LOOCV', 'nonDepCV', 'OOS']], ['MA(1)', ['5-fold CV', 'OOS']], ['AR(12)', ['5-fold CV', 'OOS']]].map(([g, prs]) =>
    T.bhkRow(g, p, prs.map(pr => `${pr} ${f(g, L(g, pr, 0))} (paper ${f(g, P(g, pr, 0))}), bias ${f(g, L(g, pr, 1))} (paper ${f(g, P(g, pr, 1))})`)));
  const M = (pr, c) => D.bhk.mlp['AR(3)'][pr][p - 1][c];
  rows.push(T.bhkMlp(p, nf(M('5-fold CV', 0), 3), nf(M('OOS', 0), 3), nf(M('5-fold CV', 1), 3), nf(M('OOS', 1), 3), D.bhk.reps_mlp));
  out('bk-out', rows);
}

// ---------------------------------------------------------------- 12. purging and embargo of overlapping targets
const PG = D.purge;
const blockedFold = i => Math.floor(i * 5 / PG.n);
function trainRows(gap, shuffled) {   // training rows of each fold: rows farther than `gap` from every test row of the fold
  const fold = shuffled ? PG.fold : range(0, PG.n - 1, 1).map(blockedFold), res = [];
  for (let k = 0; k < 5; k++) {
    const te = fold.map(f => f === k), dl = new Array(PG.n).fill(Infinity), dr = new Array(PG.n).fill(Infinity);
    let last = -Infinity; for (let i = 0; i < PG.n; i++) { if (te[i]) last = i; dl[i] = i - last; }
    last = Infinity; for (let i = PG.n - 1; i >= 0; i--) { if (te[i]) last = i; dr[i] = last - i; }
    res.push(range(0, PG.n - 1, 1).map(i => (te[i] ? 0 : Math.min(dl[i], dr[i]) > gap ? 2 : 1)));     // 0 test, 1 purged, 2 training
  }
  return res;
}
function drawPurge() {
  const j = +$('pg-g').value, g = PG.gaps[j], S = trainRows(g, true), B = trainRows(g, false);
  const ntr = R => mean(R.map(r => r.filter(v => v === 2).length));
  $('pg-g-v').textContent = `${g} day${g === 1 ? '' : 's'}`;
  const sx = PG.gaps.filter((_, i) => PG.shuffled[i] !== null), sy = PG.shuffled.filter(v => v !== null);
  plot('pg-a', [
    { x: sx, y: sy, name: 'Shuffled 5-fold CV', mode: 'lines+markers', line: { color: K.red, width: 2 }, marker: { size: 7 } },
    { x: PG.gaps, y: PG.blocked, name: 'Blocked 5-fold CV', mode: 'lines+markers', line: { color: K.blue, width: 2 }, marker: { size: 7, symbol: 'square' } },
    { x: [0, 28], y: [PG.rolling, PG.rolling], name: 'Rolling origin on the last in-set year', mode: 'lines', line: { color: K.green, dash: 'dash', width: 2 } },
    { x: [7, 7], y: [0, 1], yaxis: 'y2', name: 'gap = h = 7', mode: 'lines', line: { color: K.amber, dash: 'dot', width: 1.5 } },
    { x: [g, g].concat(PG.shuffled[j] === null ? [] : [g]), y: [PG.blocked[j]].concat(PG.shuffled[j] === null ? [] : [PG.shuffled[j]]), name: `Selected gap g = ${g}`, mode: 'markers',
      marker: { color: K.navy, size: 13, symbol: 'circle-open', line: { width: 2.5 } } }
  ], lay({ xaxis: AX('Purge and embargo gap (days)'), yaxis: AX('MAE (MW)'), yaxis2: { overlaying: 'y', range: [0, 1], visible: false, fixedrange: true } }));
  const x = range(0, PG.n - 1, 1);
  plot('pg-b', [{ type: 'heatmap', z: [B[0], S[0]], y: ['Blocked', 'Shuffled'], x, zmin: 0, zmax: 2, showscale: false,
    colorscale: [[0, K.red], [0.33, K.red], [0.33, K.amber], [0.67, K.amber], [0.67, K.blue], [1, K.blue]],
    hovertemplate: 'row %{x}<extra></extra>' },
  { x: [null], y: [null], type: 'bar', name: 'Test fold 1', marker: { color: K.red } }, { x: [null], y: [null], type: 'bar', name: 'Purged or embargoed', marker: { color: K.amber } },
  { x: [null], y: [null], type: 'bar', name: 'Training', marker: { color: K.blue } }],
  lay({ xaxis: AX('Row of the development sample (day)', { range: [-0.5, PG.n - 0.5] }), yaxis: AX('', { type: 'category' }), barmode: 'overlay' }));
  const n1 = R => R[0].filter(v => v === 2).length;
  out('pg-out', T.purge(g, { shuf: PG.shuffled[j] === null ? null : nf(PG.shuffled[j], 0), blk: nf(PG.blocked[j], 0), ntrS: nf(ntr(S), 1), ntrB: nf(ntr(B), 1),
    n1S: n1(S), n1B: n1(B),
    roll: nf(PG.rolling, 0), first: longIso(PG.first), last: longIso(PG.last), below: PG.shuffled[j] === null ? null : nf(100 * (1 - PG.shuffled[j] / PG.rolling), 0), oos: nf(PG.oos, 0), n: PG.n }));
}

// ---------------------------------------------------------------- 13. clean and leaky day-ahead pipelines; width of the centred window
function drawLeakLoad() {
  const w = +$('ll-w').value, L = D.leak_load, cw = L.centred[L.widths.indexOf(w)];
  $('ll-w-v').textContent = `${w} hour${w > 1 ? 's' : ''}`;
  const names = ['Seasonal naive (168)', 'Clean pipeline', 'Full-sample scaling', 'Centred 24-hour mean', `Centred ${w}-hour mean`];
  const v = [L.snaive, L.clean, L.scale, L.centred[23], cw], col = [K.blue, K.green, K.amber, K.orange, K.red];
  plot('ll-c', [{ type: 'bar', orientation: 'h', y: names.slice().reverse(), x: v.slice().reverse(), marker: { color: col.slice().reverse() },
    text: v.slice().reverse().map(x => ' ' + nf(x, 0)), textposition: 'outside', cliponaxis: false, textfont: { color: K.navy }, hovertemplate: '%{y}: %{x:.1f} MW<extra></extra>' }],
  lay({ xaxis: AX('MAE of the day-ahead forecast (MW)', { range: [0, 1.15 * Math.max(...v)] }), yaxis: AX('', { automargin: true }), showlegend: false, margin: { l: 56, r: 30, t: 12, b: 44 } }));
  const fut = Math.ceil(w / 2) - 1;
  out('ll-out', T.leakLoad(w, { sn: nf(L.snaive, 0), clean: nf(L.clean, 0), cw: nf(cw, 0), gClean: nf(100 * (1 - L.clean / L.snaive), 1),
    gW: nf(100 * (1 - cw / L.snaive), 1), scale: nf(100 * Math.abs(1 - L.scale / L.clean), 4), past: Math.floor(w / 2), fut, n: L.n }));
}

// ---------------------------------------------------------------- 15. real-time and pseudo-out-of-sample errors
const RT = D.realtime;
function realtime(end) {
  const n = end + 1, rm = f => Math.sqrt(mean(RT.actual.slice(0, n).map((v, i) => (v - f[i]) ** 2)));
  const rev = RT.g_latest.slice(0, n).map((v, i) => Math.abs(v - RT.g_rt[i])), im = rev.indexOf(Math.max(...rev));
  return { rt: rm(RT.f_rt), ps: rm(RT.f_pseudo), rev: mean(rev), max: rev[im], maxM: RT.last[im], n };
}
function drawRealtime() {
  const e = +$('rt-e').value, r = realtime(e), x = RT.vintage;
  $('rt-e-v').textContent = longIso(x[e]);
  plot('rt-c', [
    { x, y: RT.actual.map((v, i) => v - RT.f_rt[i]), name: 'Real-time forecast error', mode: 'lines+markers', line: { color: K.red, width: 1.5 }, marker: { size: 5 } },
    { x, y: RT.actual.map((v, i) => v - RT.f_pseudo[i]), name: 'Pseudo-out-of-sample error (latest data)', mode: 'lines+markers', line: { color: K.blue, width: 1.5 }, marker: { size: 5, symbol: 'square' } }
  ], lay({ xaxis: AX('Vintage (forecast date)', { type: 'date' }), yaxis: AX('Error, growth (% annualised)'), shapes: [hline(0, K.navy), vline(x[e], K.amber, 'dot')] }));
  const df = 100 * (r.rt / r.ps - 1);
  out('rt-out', T.realtime(longIso(x[e]), { n: r.n, rt: nf(r.rt, 2), ps: nf(r.ps, 2), diff: Math.abs(df) < 0.05 ? null : nf(Math.abs(df), 1), dir: df > 0 ? 'larger' : 'smaller', rev: nf(r.rev, 2),
    max: nf(r.max, 1), maxM: monthName(r.maxM + '-01'), sd: nf(RT.sd_growth, 1) }));
}

// ---------------------------------------------------------------- 13. zero-shot foundation models and the operator forecast
const FM = D.fm;
function hacSe(d, lags) {              // standard error of the mean with the Bartlett (Newey-West) long-run variance
  const n = d.length, m = mean(d), x = d.map(v => v - m);
  let v = sum(x.map(u => u * u)) / n;
  for (let k = 1; k <= lags && k < n; k++) { let c = 0; for (let t = k; t < n; t++) c += x[t] * x[t - k]; v += 2 * (1 - k / (lags + 1)) * c / n; }
  return Math.sqrt(Math.max(v, 0) / n);
}
function fmStats(s) {                  // the comparison on the target days from index s on
  const idx = range(s, FM.days.length - 1, 1), h = idx.filter(i => FM.hol[i] === 1), w = idx.filter(i => FM.hol[i] === 0);
  const m = sel => FM.mae.map(a => (sel.length ? mean(sel.map(i => a[i])) : null));
  const d = idx.map(i => FM.mae[3][i] - FM.mae[5][i]), se = hacSe(d, FM.hac);
  return { n: idx.length, nh: h.length, all: m(idx), hol: m(h), work: m(w), d: mean(d), lo: mean(d) - 1.96 * se, hi: mean(d) + 1.96 * se };
}
function drawFm() {
  const s = +$('fm-s').value, r = fmStats(s);
  $('fm-s-v').textContent = longIso(FM.days[s]);
  const X = ['Seasonal naive<br>(lag 168)', 'TimesFM 2.5', 'TiRex', 'Chronos-2', 'Chronos-2,<br>calendar inputs', 'Operator<br>forecast'];
  plot('fm-c', [{ x: X, y: r.work, name: 'Days that are not public holidays', type: 'bar', marker: { color: K.blue } },
    { x: X, y: r.hol, name: 'Public holidays', type: 'bar', marker: { color: K.red } }],
  lay({ barmode: 'group', xaxis: AX(''), yaxis: AX('MAE (MW)') }));
  const f0 = a => a.map(v => (v === null ? '–' : nf(v, 0)));
  out('fm-out', T.fm(longIso(FM.days[s]), { n: r.n, nh: r.nh, mae: f0(r.all), hol: f0(r.hol), ratio: nf(r.all[3] / r.all[5], 2),
    d: nf(r.d, 0), lo: nf(r.lo, 0), hi: nf(r.hi, 0) }));
}

// ---------------------------------------------------------------- 16. cross-learning in batched foundation-model calls
const XL = D.leak_xl;
function xlDaily(m) {                  // daily MAE of each design for the selected market (2: mean of both)
  return XL.mae.map(a => (m === 2 ? a[0].map((v, i) => (v + a[1][i]) / 2) : a[m]));
}
function xlStats(m, L) {
  const A = xlDaily(m), idx = range(0, XL.later.length - 1, 1).filter(i => XL.later[i] >= L);
  const d = idx.map(i => A[1][i] - A[0][i]), se = hacSe(d, XL.hac), mo = mean(idx.map(i => A[0][i])), mc = mean(idx.map(i => A[1][i]));
  return { n: idx.length, off: mo, cons: mc, chg: 100 * (mc / mo - 1), d: mean(d), lo: mean(d) - 1.96 * se, hi: mean(d) + 1.96 * se,
    all: A.map(a => mean(a)) };
}
function drawXl() {
  const m = +$('xl-m').value, L = +$('xl-l').value, r = xlStats(m, L), A = xlDaily(m);
  $('xl-l-v').textContent = `${L}`;
  const X = range(0, XL.k - 1, 1), chg = X.map(k => { const ix = range(0, XL.later.length - 1, 1).filter(i => XL.later[i] === k);
    return 100 * (mean(ix.map(i => A[1][i])) / mean(ix.map(i => A[0][i])) - 1); });
  plot('xl-c', [{ x: X, y: chg, type: 'bar', name: '8 consecutive days per call', marker: { color: X.map(k => (k >= L ? K.red : K.peach)) } },
    { x: [-0.5, XL.k - 0.5], y: [1, 1].map(() => 100 * (r.all[2] / r.all[0] - 1)), mode: 'lines', name: 'Days 46 days apart (all days)',
      line: { color: K.blue, dash: 'dash', width: 2 } }],
  lay({ xaxis: AX('Later days holding the prices', { dtick: 1 }), yaxis: AX('MAE change against off (%)'),
    shapes: [hline(0, K.navy)] }));
  const MK = ['France', 'Belgium', 'France and Belgium'];
  out('xl-out', T.leakXl(MK[m], L, { n: r.n, off: nf(r.off, 2), cons: nf(r.cons, 2), chg: (r.chg > 0 ? '+' : '') + nf(r.chg, 1), d: nf(r.d, 2), lo: nf(r.lo, 2), hi: nf(r.hi, 2),
    hac: XL.hac, allOff: nf(r.all[0], 2), allCons: nf(r.all[1], 2), allSp: nf(r.all[2], 2) }));
}

// ---------------------------------------------------------------- wiring
const players = {};
function init() {
  const on = (ids, f) => ids.forEach(i => { $(i).addEventListener('input', f); $(i).addEventListener('change', f); });
  const P = (id, input, values, ms) => { players[id] = new Player(id, $(input), values, ms); };
  on(['ov-y'], drawOverview); P('ov-play', 'ov-y', [0, 2023, 2024, 2025, 2026], 1400);
  on(['wk-y'], drawWeek); P('wk-play', 'wk-y', [0, 2023, 2024, 2025, 2026], 1400);
  on(['ac-k', 'ac-s'], drawAcf); P('ac-play', 'ac-k', range(24, 504, 24), 600);
  on(['rd-o'], drawMultistep); P('rd-play', 'rd-o', range(0, NO - 1, 7), 400);
  on(['bh-n'], drawBaseHour); P('bh-play', 'bh-n', range(1, 56, 1), 250);
  on(['bd-k'], drawBaseDow); P('bd-play', 'bd-k', range(1, 14, 1), 700);
  on(['dl-w'], drawDaily); P('dl-play', 'dl-w', range(1, 28, 1), 350);
  on(['rk-s'], drawRanks); P('rk-play', 'rk-s', range(0, 6, 1), 1300);
  on(['sm-f'], drawSmape); P('sm-play', 'sm-f', range(0, 400, 10), 150);
  on(['rm-a'], drawRelmae); P('rm-play', 'rm-a', [0, 1, 2], 1800);
  on(['el-t'], drawElicit); P('el-play', 'el-t', range(0.05, 0.95, 0.05), 500);
  on(['ho-w'], drawHoldout); P('ho-play', 'ho-w', range(1, 13, 1), 700);
  on(['bk-p', 'bk-c'], drawBhk); P('bk-play', 'bk-p', range(1, 5, 1), 1200);
  on(['pg-g'], drawPurge); P('pg-play', 'pg-g', range(0, PG.gaps.length - 1, 1), 1100);
  on(['ll-w'], drawLeakLoad); P('ll-play', 'll-w', range(1, 24, 1), 450);
  $('rt-e').max = RT.vintage.length - 1; $('rt-e').value = RT.vintage.length - 1;
  on(['rt-e'], drawRealtime); P('rt-play', 'rt-e', range(3, RT.vintage.length - 1, 1), 200);
  on(['xl-m', 'xl-l'], drawXl); P('xl-play', 'xl-l', range(0, 7, 1), 1100);
  $('fm-s').max = FM.days.length - 28;
  on(['fm-s'], drawFm); P('fm-play', 'fm-s', range(0, FM.days.length - 28, 1).filter(i => FM.days[i].slice(8) === '01'), 900);
  const PFX = { load: 'ov', week: 'wk', acf: 'ac', 'rec-direct': 'rd', 'base-hour': 'bh', 'base-dow': 'bd', daily: 'dl', ranks: 'rk', smape: 'sm', relmae: 'rm', elicit: 'el',
    holdout: 'ho', bhk: 'bk', purge: 'pg', 'leak-load': 'll', realtime: 'rt', 'leak-xl': 'xl', 'fm-dayahead': 'fm' };
  if (T.predict && predict) Object.entries(T.predict).forEach(([b, sp]) => { if ($(b)) predict(b, Object.assign({ player: players[PFX[b] + '-play'] }, sp)); });
  [drawOverview, drawWeek, drawAcf, drawMultistep, drawBaseHour, drawBaseDow, drawDaily, drawRanks, drawSmape, drawRelmae, drawElicit, drawHoldout, drawBhk, drawPurge,
    drawLeakLoad, drawRealtime, drawXl, drawFm].forEach(f => f());
}
window.CH1 = { overview, week, acfOf, multistep, byHour, weekday, daily, summaries, ape, sape, relMae, elicit, elicitData, holdout, trainRows, realtime, fmStats, xlStats };
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('load')) {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
}
})();
