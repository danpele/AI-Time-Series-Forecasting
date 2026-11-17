// Readouts of the Chapter 4 interactive page, written by latex/build_interactive_ch4.py.
window.CH4_TEXT = {
  fan: (w, iv, o) => [
    `Quantile LightGBM, week from ${w}: ${o.inside}% of the 168 hours inside the ${iv}`,
    `Width of the ${iv}: from ${o.wmin} to ${o.wmax} MW, mean ${o.wmean} MW`],
  pinball: (t, o) => [
    `Gamma law with shape 2 and scale 1 (mean 2): quantile of level ${t} = ${o.q}`,
    `Minimum of the expected pinball loss at q = ${o.arg} (grid step 0.01), value ${o.min}`,
    `An observation above the forecast costs ${o.w} times as much as one below it at this level`],
  crossing: (m, n, o) => [
    `${n} forecast days to ${m}: mean share of forecasts with a crossing, linear quantile regression ${o.ql}%, quantile LightGBM ${o.qg}%`,
    `Fewest crossings of the linear model at ${o.lo}:00`],
  proper: (s, o) => [
    `s = ${s}: log score ${o.log}, CRPS ${o.crps}, linear score ${o.lin}`,
    `At the truth, s = 1: log score ${o.log1}, CRPS ${o.crps1}, linear score ${o.lin1}`],
  gbrPit: (n, b, R) => [`${n} simulated cases, ${b} bins`].concat(R.map(r => `${r.nm}: bin heights from ${r.lo} to ${r.hi}`)),
  gbrScores: (n, R) => [`${n} simulated cases`].concat(R.map(r => `${r.nm}: mean CRPS ${r.crps}, mean width of the 90% interval ${r.w}`)),
  loadScores: (m, n, o) => [
    `${n} forecast days to ${m}: lowest CRPS ${o.best} (${o.bv} MW); LightGBM + past errors ${o.lg} MW, quantile LightGBM ${o.qg} MW`,
    `Coverage of the 90% interval: ${o.c.join(', ')}`,
    `Mean width of the 90% interval: past errors ${o.wl} MW, quantile LightGBM ${o.wq} MW`],
  loadPinball: (m, o) => [
    `To ${m}, LightGBM + past errors relative to quantile LightGBM: ${o.r05} at the level 0.05, ${o.r50} at 0.5, ${o.r95} at 0.95`,
    `Seasonal naive + past errors at the median: ${o.sn}`],
  loadPit: (m, R) => [`Share outside the 90% interval, to ${m}: ${R.join(', ')}`],
  loadRel: (m, R) => [`To ${m}, share below the 0.05 and 0.95 quantiles:`].concat(R.map(r => `${r.k}: ${r.a} and ${r.b}`)),
  loadHour: (m, o) => [
    `To ${m}, LightGBM + past errors: CRPS ${o.h3} MW at 03:00 and ${o.h12} MW at 12:00; peak at ${o.peak}:00`,
    `Quantile LightGBM at 03:00: ${o.q3} MW`],
  m5spl: (n, eq, o) => [
    `${n} largest products, ${eq ? 'equal weights' : 'revenue weights'}: lowest score ${o.best} (${o.bv})`,
    `Around the 28-day mean: Poisson ${o.pma}, negative binomial ${o.nma}; around LightGBM: Poisson ${o.p}, negative binomial ${o.nb}`],
  m5pit: (n, o) => [
    `${n} largest products, 28 test days: Poisson end bins ${o.p0} and ${o.p9}`,
    `Negative binomial end bins ${o.n0} and ${o.n9}`],
  pathsEx: (d, n, o) => [
    `${d}, ${n} paths of each kind; observed daily energy ${o.y} MWh`,
    `Standard deviation of the daily energy across the paths: independent hours ${o.sdi} MWh, whole-day paths ${o.sdd} MWh`,
    `Mean correlation of the errors of adjacent hours: ${o.corr}`],
  pathsScores: (m, n, o) => [
    `${n} forecast days to ${m}: energy score ${o.esi} (independent) against ${o.esd} MW (whole days)`,
    `Variogram score ${o.vsi} against ${o.vsd}`,
    `Coverage of the daily energy ${o.ci}% against ${o.cd}%; mean width ${o.wi} against ${o.wd} MWh`],
};
