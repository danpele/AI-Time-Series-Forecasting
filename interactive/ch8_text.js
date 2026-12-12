// Readouts of the Chapter 8 interactive page, written by latex/build_interactive_ch8.py.
window.CH8_TEXT = {
  ettData: (c, name, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, ${c} (${name}): values from ${o[d].min} to ${o[d].max}${c === 'OT' ? ' degrees' : ''}; mean ${o[d].tr} (training), ${o[d].va} (validation), ${o[d].te} (test)`)
    .concat([`Rows ${o.ETTh1.first} to ${o.ETTh1.last}: ETTh1 ${o.ETTh1.ntr}, ${o.ETTh1.nva} and ${o.ETTh1.nte} hours; ETTm2 ${o.ETTm2.ntr}, ${o.ETTm2.nva} and ${o.ETTm2.nte} quarter-hours`,
             `Training to ${o.ETTh1.et}, validation to ${o.ETTh1.ev}, test to ${o.ETTh1.last}`]),
  attn: (q, map, o) => [
    `${map}; the window on the left has its forecast origin on ${o.start}`,
    `Query patch ${q} (${o.span}): weight on itself ${o.self}` + (o.prev ? `, on the previous patch ${o.prev}` : '') + (o.back3 ? `, on the patch 24 hours earlier ${o.back3}` : '') + `; uniform weights ${o.uni}`,
    `Largest keys of this row: patches ${o.rtop}`,
    `Mean over all rows: patch itself ${o.p0}, next patch back ${o.p1}, 3 patches back (24 hours) ${o.p3}; most attended keys: patches ${o.top}; patch 42 receives ${o.last}`],
  cost: (L, P, S, o) => [
    `L = ${L}: time-step tokens give L² = ${o.point} scores per layer and head`,
    `Patches of length ${P} with stride ${S}: N = ⌊(L − P)/S⌋ + 2 = ${o.n} patches, N² = ${o.patch} scores, ${o.ratio} times fewer`,
    `ProbSparse attention of Informer: u = 5⌈ln L⌉ = ${o.u} active queries times L keys, ${o.prob} scores`,
    `Variate tokens of iTransformer on ETTh1: ${o.tok} tokens, ${o.vari} scores at every L`],
  acorr: (from, to, o) => [
    `ETTh1 oil temperature, standardised with the training moments: input window ${from} to ${to}`,
    `Range of the trend (moving average of 25 hours) ${o.tr}, of the seasonal part ${o.se}`,
    `R(24) = ${o.r24}, R(12) = ${o.r12}`,
    `Top k = ⌊ln 96⌋ = ${o.k} lags: ${o.top}, with R = ${o.rtop} and softmax weights ${o.w}` + (o.daily ? '' : '; the daily lag is not among them')],
  scores: (model, src, o) => o.sets.map(s => `${s.d}, test ${o.mt} by horizon (in brackets: ${src}): ${s.list}` + (s.gap !== null && s.gap !== undefined ? `; mean relative gap ${s.gap}% over ${s.n} horizons` : ''))
    .concat(o.sets.filter(s => s.first).map(s => `${s.d}, H = ${o.H}: MSE ${s.first} over the first ${s.n10} steps, ${s.lastv} over the last ${s.n10}; by channel: ${s.chan}`))
    .concat(o.sets.filter(s => s.npar).map(s => `${s.d}, H = ${o.H}, ${model} with look-back L = ${s.L}: ${s.npar} weights, ${s.mins} minutes, ${s.ep} epochs (best ${s.best})`)),
  informer: (H, a, b) => `H = ${H}: Autoformer ${a} (this chapter) against Informer ${b} (reported in the same table)`,
  example: (H, c, name, o) => [
    `ETTm2, ${c} (${name}), forecast origin ${o.start}, ${o.steps} steps of 15 minutes (${o.days} day${o.days === '1' ? '' : 's'})`,
    `MAE over this window: ${o.mae}${o.unit}`,
    `Test MSE of this channel over all windows (standardised): ${o.test}`],
  look: (L, mt, o, dm, abl, ab) => [
    `ETTh1, H = 96, test ${mt}: PatchTST ${o.patchtst.list}; iTransformer ${o.itrans.list}`,
    `Lowest ${mt}: PatchTST at L = ${o.patchtst.best}, iTransformer at L = ${o.itrans.best}`,
    `L = ${L}: PatchTST ${o.patchtst.here ?? '—'}` + (o.patchtst.secs ? ` (${o.patchtst.secs} minutes)` : '') + `, iTransformer ${o.itrans.here ?? '—'}` + (o.itrans.secs ? ` (${o.itrans.secs} minutes)` : '')]
    .concat(dm ? [`L = ${L}, Diebold–Mariano test of PatchTST against iTransformer on the squared error of every test window (HAC with 95 lags, HLN correction): ${dm}; negative t: PatchTST has the smaller loss`] : [])
    .concat(abl ? [`Ablation of PatchTST at L = 336, test MSE and training time: ${abl}`] : [])
    .concat(ab ? [`Time steps against patches, both channel-independent, same test: ${ab}; negative t: time steps have the smaller loss`] : []),
  variates: (d, H, tok, o) => [
    `${d}, H = ${H}, test window with forecast origin ${o.start}; row of ${tok}: largest weight on ${o.top} (${o.topv}), on itself ${o.self}; uniform ${o.uni} over ${o.n} tokens`,
    `Next largest: ${o.next}`,
    `Weights of ${tok} on the load channels: ${o.loads}`,
    `Measured channels: mean share of attention on the 4 calendar tokens ${o.time}`],
  all: (o, a, b) => o.sets.map(s => `${s.d}, H = ${o.H}, test ${o.mt}: ${s.list}; lowest: ${s.best}`)
    .concat(o.sets.map(s => s.dm ? `${s.d}, H = ${o.H}, Diebold–Mariano test of ${a} against ${b} on the squared error of ${s.dm.T} test windows (HAC with H − 1 lags, HLN correction): t = ${s.dm.t}, ${s.dm.p}; negative t: ${a} has the smaller loss`
      : `${s.d}: ${s.miss || a + ' or ' + b} is evaluated on ETTm2 only`)),
  tftElec: (days, hourly, o) => [
    `${hourly ? 'Every hourly origin' : 'Daily origins at 00:00'}, ${o.from} to ${o.to}: ${o.n} windows of 24 hours, ${o.ids} customers`,
    `q-Risk of the TFT: P10 ${o.p10}, P50 ${o.p50}, P90 ${o.p90}; coverage of the 0.1 to 0.9 interval ${o.cover} (nominal 80%)`,
    hourly ? `Reported for the test week (Lim et al., Table 2), P50 and P90: ${o.pub}` : `Same daily origins, P50 and P90 q-Risk: ${o.daily}`],
  interp: (fit, mx, o) => [
    `Prices, ${fit === 'mean' ? 'mean of the 2015 and 2016 fits' : 'fit for ' + fit}: past selection weights ${o.past}`,
    `Known future inputs: ${o.fut}`,
    `Attention by lag, prices: 24 hours ${o.p.a24}` + (o.p.a168 ? `, 168 hours ${o.p.a168}` : '') + `, mean over lags 1 to 168 ${o.p.m}; largest at lags ${o.p.top} (up to ${mx})`]
    .concat(o.e ? [`Electricity customers: 24 hours ${o.e.a24}` + (o.e.a168 ? `, 168 hours ${o.e.a168}` : '') + `, mean ${o.e.m}; largest at lags ${o.e.top}; past weights ${o.ep.past}; future weights ${o.ep.fut}`] : []),
  epfData: (period, o) => [
    `${period}: ${o.n} hourly prices per market; correlation of the French and Belgian prices ${o.corr}`,
    `Highest hour (EUR/MWh): ${o.max}; lowest: ${o.min}; mean: ${o.mean}`,
    `Correlation with the French price: French load forecast ${o.ce}, French generation forecast ${o.cc}`],
  epfScores: (mt, hours, nd, L) => L.map(r => `${r.m}, ${mt} over ${hours} of ${nd} test days (EUR/MWh): ${r.all}; by year ${r.y}`)
    .concat(L.map(r => `${r.m}, Diebold–Mariano test on the daily sum of absolute errors: TFT against LEAR ${r.dl}, against the naive forecast ${r.dn}; mean loss difference TFT minus LEAR ${r.diff} EUR/MWh per hour`)),
  fan: (m, a, b, o) => [
    `${m}, ${a} to ${b}: share of hours inside the 0.1 to 0.9 quantiles ${o.ins}; MAE of the TFT median ${o.maeT}, of LEAR ${o.maeL} EUR/MWh`,
    `All ${o.nd} test days: coverage ${o.cover} (nominal 80%), mean width ${o.width} EUR/MWh`,
    `Share of prices below the 0.1, 0.5 and 0.9 quantiles: ${o.below}`],
};
