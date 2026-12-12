// Readouts of the Chapter 7 interactive page, written by latex/build_interactive_ch7.py.
window.CH7_TEXT = {
  example: (id, n, o) => [
    `Series ${id}: ${n.toLocaleString('en')} training hours, forecasts of the 48 test hours issued at the end of the training part`,
    `sMAPE (symmetric mean absolute percentage error) on this series: ${o.smape}`,
    `MASE (mean absolute scaled error, seasonal naive scale with m = 24) on this series: ${o.mase}`,
    `Lowest sMAPE on this series: ${o.best}`],
  stacks: (id, s, o) => [
    `Series ${id}, median over the 18 generic networks: ${s === 0 ? 'the last observed value only' : 'forecast after ' + s + ' stack' + (s > 1 ? 's' : '')}; sMAPE against the test data ${o.sm} (after all 30 stacks: ${o.sm30})`,
    `Mean absolute stack forecast: stack 1 ${o.c1}, stack 30 ${o.c30}; the five largest stacks carry ${o.top5}% of the total`,
    `Stacks 1 to ${s} carry ${o.upto}% of the total mean absolute stack forecast`],
  bases: (H, p, i, o) => [
    `H = ${H}: trend basis of ${p + 1} row${p ? 's' : ''} (powers 0 to ${p} of t = (h − 1)/H); seasonality basis of 2K + 1 = ${o.ns} rows, K = ⌊H/2 − 1⌋ = ${o.K}`,
    `Harmonic ${i}: ${i} cycle${i > 1 ? 's' : ''} over the ${H} steps, period ${o.per} steps` + (o.day ? ' (one day of hourly data)' : ''),
    `Coefficients output by one block for the forecast: ${p + 1} (trend), ${o.ns} (seasonality), ${H} (generic block)`],
  decomp: (id, o) => [
    `Series ${id}, median over the 18 interpretable networks: level ${o.level}; range of level + trend over the 48 hours ${o.trend}, range of the seasonality stack ${o.season}`,
    `Variance of the seasonality stack relative to the variance of the forecast: ${o.share}% on this series (above 100% when the level and trend stack moves against it); median over the 414 series ${o.med}%`],
  scores: (h, o) => [
    `${h === 48 ? 'All 48 test hours' : 'First ' + h + ' of the 48 test hours'}, 414 series, ${o.meas}: ${o.list}`,
    h === 48 ? 'OWA (overall weighted average) relative to the published Naive2 values on M4 Hourly: sMAPE 18.383, MASE 2.395'
             : `OWA relative to Naive2 on the same ${h} hours: ${o.n2}`,
    `Ensemble of the 36 networks: ${o.gi}; LightGBM (light gradient boosting machine, Chapter 3): ${o.lgb}; ARIMA (autoregressive integrated moving average): ${o.arima}`]
    .concat(h === 48 ? [] : ['The M4 winner (Smyl, ES-RNN) is published only for the 48 hours']),
  ensemble: (k, o) => [
    k === 36 ? 'Median of all 36 networks: OWA ' + o.m : `Median of ${k} networks drawn at random from the 36, ${o.n} new draws: OWA from ${o.lo} to ${o.hi}, mean ${o.m}`,
    o.ex ? `Experiment of the chapter, 200 draws of ${k}: mean OWA ${o.ex.m}, 5% to 95% of the draws ${o.ex.lo} to ${o.ex.hi}` : `The experiment of the chapter uses 1, 2, 3, 6, 9, 12, 18, 24 and 36 networks`,
    `OWA of single networks by look-back L, ${o.loss}: generic ${o.g}; interpretable ${o.i}`],
  pool: (d, o) => [
    `Window ending ${d}: ${o.L} inputs before the origin, ${o.H} target steps of 15 minutes`,
    `MaxPool with kernel ${o.k1}: ${o.n1} values; kernel ${o.k2}: ${o.n2} values`,
    `MAE (mean absolute error) of the linear interpolation through the true values, standardised units: ${o.m1} knots ${o.e1}, ${o.m2} knots ${o.e2}`,
    `Same error for 4, 8, 12, 24 and 96 knots: ${o.all}`],
  nhits: (h, s, o) => [
    `Horizon ${h}, forecast origin ${o.start}; N-HiTS chosen on validation: kernels (${o.k}), downsampling factors (${o.r})`,
    `Stack outputs (degrees): ${o.st}`,
    `MAE over the ${h} steps of this window (degrees): N-HiTS ${o.a}, N-BEATS ${o.b}` + (s < 3 ? `; N-HiTS with stack${s > 1 ? 's 1 to ' + s : ' 1'} only ${o.p}` : '')],
  ettData: (c, name, o) => [
    `${c} (${name}): quarter-hourly values from ${o.min} to ${o.max}${o.unit}, ${o.first} to ${o.last}, ${o.n} observations`,
    `Mean in the training, validation and test parts: ${o.tr}, ${o.va} and ${o.te}`,
    `First 20 months of the file, split into 12, 4 and 4 months: ${o.ntr}, ${o.nva} and ${o.nte} observations; training to ${o.et}, validation to ${o.ev}`],
  ettScores: (rule, o) => [
    `Draw ${rule === 'mean over the draws' ? 'scores: ' + rule : 'reported: ' + rule}`,
    `Test MSE (mean squared error), N-HiTS: ${o.nh}; N-BEATS: ${o.nb}`,
    `MSE reduction of N-HiTS against N-BEATS (negative: N-BEATS lower): ${o.gain}; mean over the four horizons ${o.avg}%`,
    `N-HiTS reported in Table 1 of Challu et al. (2023): ${o.pub}`],
  search: (n, nb, o) => [
    `First ${n} draw${n > 1 ? 's' : ''} of N-HiTS (kernels, downsampling factors, seed) and first ${nb} seed${nb > 1 ? 's' : ''} of N-BEATS, the draw kept has the lowest validation MAE`,
    `Test MSE of the N-HiTS draw kept: ${o.ch}`,
    `Test MSE of these N-HiTS draws, lowest to highest: ${o.rng}`,
    o.rho === null ? 'Spearman correlation of validation MAE and test MSE: needs at least three draws' : `Spearman correlation of validation MAE and test MSE over these draws: ${o.rho}`],
  cost: (w, m, o) => [
    `Width ${w}, look-back L = ${m}H, two hidden layers per block; weights at H = 96, 192, 336 and 720: N-HiTS ${o.nh}; N-BEATS ${o.nb}`,
    `Weights saved by N-HiTS: ${o.save}; its three stacks at H = 720: ${o.st}`,
    `Training time of the trained networks (width 512, L = 5H, 1,000 steps), N-HiTS and N-BEATS in seconds: ${o.secs}` + (o.trained ? '' : ' (measured for the trained networks, not for this width and look-back)')],
  tideScores: (m, seed, o) => [
    `Test ${m} of TiDE (${seed < 0 ? 'mean of three seeds' : 'seed ' + (seed + 1)}), ETTh1: ${o.h1}; ETTm2: ${o.m2}`,
    `Reported by Das et al. (2023), ETTh1: ${o.p1}; ETTm2: ${o.p2}`],
  tideExample: (d, o) => [
    `ETTm2, oil temperature, forecast origin ${d}; MAE over the 720 steps (degrees): ${o.mae}`,
    `Mean range of the three forecasts at each step: ${o.spread} degrees`],
  loadScores: (m, n, o) => [
    `${n} forecast days to ${m}, MAE (MW): ${o.mae}`,
    `RMSE (root mean squared error, MW): ${o.rmse}`,
    `Network of this chapter with the lowest MAE: ${o.best}; with a lower MAE than LightGBM: ${o.under.length ? o.under.join(', ') : 'none'}`],
  loadStacks: (w, o) => [
    `Week from ${w}, MAE (MW): ${o.mae}`,
    `Mean seasonality stack: range ${o.sr} MW, peak at ${o.peak}:00, trough at ${o.trough}:00; mean trend stack: range ${o.tr} MW`],
};
