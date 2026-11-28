// Readouts of the Chapter 6 interactive page, written by latex/build_interactive_ch6.py.
window.CH6_TEXT = {
  week: (w, o) => [
    `Week from ${w}: observed load between ${o.trough} and ${o.peak} MW`,
    `MAE over the 168 hours (MW): ${o.list}`,
    `MAE of the seasonal naive forecast (lag 168) in this week: ${o.sn} MW`],
  bptt: (lag, o) => [
    `Gradient norm ${lag} steps back, relative to the norm at the last hidden state`,
    `At initialisation: ${o.init}`,
    `After training: ${o.trained}`],
  context: (L, seed, o) => [
    `Input window of ${L} hours, ${seed === null ? 'mean validation MAE of three seeds' : 'validation MAE of seed ' + seed} (MW): ${o.v}`,
    `Window with the lowest ${seed === null ? 'mean ' : ''}validation MAE (hours): ${o.best}`],
  tcn: (n, k, o) => [
    `${n} residual blocks, kernel size 3: receptive field R = 1 + 2(k − 1)(2<sup>n</sup> − 1) = ${o.r3} time steps; without dilation R = 1 + 2(k − 1)n = ${o.p3}`,
    `${n} residual blocks, kernel size ${k}: ${o.rk} time steps with dilation, ${o.pk} without`,
    `Blocks needed for one week (168 hours) with kernel size 3: ${o.w3} with dilation, ${o.wp3} without; for one year (8,760 hours): ${o.y3} and ${o.yp3}`,
    `Dilated blocks needed with kernel size ${k}: ${o.wk} for one week, ${o.yk} for one year`],
  adding: (it, o) => [
    `Test MSE after ${it} training iterations: ${o.list}`,
    `Networks with a test MSE below 0.01 at this iteration: ${o.solved}` + (o.first ? ` (first below 0.01: ${o.first})` : ''),
    `MSE of the constant forecast 1 on the 1,000 test sequences: ${o.base}`],
  hour: (m, n, o) => [
    `${n} forecast days to ${m}, MAE at 03:00 and at 12:00 (MW): ${o.direct}`,
    `Step-by-step decoders, MAE at 03:00 and at 12:00 (MW): ${o.dec}`,
    `Hour with the largest MAE: ${o.peak}`],
  fan: (w, d, o) => [
    `Week from ${w}: ${o.inside}% of the 168 hours inside the 90% interval of DeepAR; mean width ${o.width} MW`,
    `${d}: ${o.dayIn} of the 24 hours inside the 90% interval; width ${o.w0} MW at 00:00, ${o.w12} MW at 12:00, ${o.w23} MW at 23:00`,
    `Mean width of the 90% interval over the ${o.n} forecast days: ${o.a0} MW at 00:00, ${o.a12} MW at 12:00, ${o.a23} MW at 23:00`],
  elecData: o => [
    `${o.a}: rank ${o.ra} of ${o.n} by mean load; ${o.b}: rank ${o.rb}; ratio of the two mean loads ${o.ratio}`,
    `Largest hourly load of the week relative to the mean load of the customer: ${o.pa} and ${o.pb}`,
    `Mean load of the smallest active customer ${o.min} kW, of the median customer ${o.med} kW, of the largest ${o.max} kW; the ten largest customers carry ${o.top}% of the total load`],
  elecScores: (d, g, o) => [
    `${d === 7 ? 'Seven test days' : d === 1 ? 'First test day' : 'First ' + d + ' test days'}, ${g === 'all' ? 'all 370 customers' : ['smallest', 'middle', 'largest'][+g] + ' third of the customers by mean load'}`,
    `ND (summed absolute errors divided by the summed load): ${o.nd}`,
    `NRMSE (root mean squared error divided by the mean load): ${o.nrmse}`,
    `Lowest ND: ${o.best}`],
  elecCalib: o => [
    `Share of observations below the 0.1, 0.5 and 0.9 quantiles, 370 customers and seven days: DeepAR ${o.a}; without scale handling ${o.b}`,
    `Coverage of the 80% interval: DeepAR ${o.ca}%, without scale handling ${o.cb}%`,
    `${o.cust}, ${o.model}: ${o.inside} of the 168 hours inside the 80% interval; ND of the median forecast ${o.nd}`],
  loadScores: (m, n, o) => [
    `${n} forecast days to ${m}, MAE (MW): ${o.mae}`,
    `RMSE (MW): ${o.rmse}`,
    `Network with the lowest MAE: ${o.bm}; networks with a lower MAE than LightGBM: ${o.um.length ? o.um.join(', ') : 'none'}; with a lower RMSE: ${o.ur.length ? o.ur.join(', ') : 'none'}`],
  seeds: (k, m, n, o) => [
    `${n} forecast days to ${m}, MAE of the ${k === 1 ? 'first run (seed 2026)' : k === 5 ? 'forecast averaged over the five seeds' : 'forecast averaged over the first ' + k + ' seeds'} (MW): ${o.ens}; LightGBM ${o.lgb}`,
    `MAE of the five single runs (MW): ${o.rng}`,
    `Averaged forecasts with a lower MAE than LightGBM: ${o.below.length ? o.below.join(', ') : 'none'}`],
  prob: (m, n, o) => [
    `${n} forecast days to ${m}, mean CRPS: DeepAR ${o.cd} MW, LightGBM + past errors ${o.cl} MW, seasonal naive + past errors ${o.cs} MW`,
    `90% interval of DeepAR: coverage ${o.vd}%, mean width ${o.wd} MW; LightGBM + past errors: ${o.vl}% and ${o.wl} MW; seasonal naive + past errors: ${o.vs}% and ${o.ws} MW`,
    `Share of observations outside the 90% interval (first and last PIT bins): DeepAR ${o.td}%, LightGBM + past errors ${o.tl}%`],
  m5: (n, all, o) => [
    n === all ? `All ${n} products, weights proportional to the revenue of the last 28 training days`
      : `${n} products with the largest revenue (${o.share}% of the revenue of the ${all} products in the last 28 training days), weights proportional to revenue`,
    `WRMSSE: ${o.wr}`,
    `WSPL: ${o.ws}`,
    `Lowest WRMSSE: ${o.br}; lowest WSPL: ${o.bs}`],
  m5pit: (g, b, n, o) => [
    `Randomised PIT of ${g} (${n} products × 28 test days), ${b} bins; a calibrated law gives the density 1 in every bin`,
    `Negative binomial around LightGBM: first bin ${o.l0}, last bin ${o.l9}`,
    `DeepAR (negative binomial): first bin ${o.d0}, last bin ${o.d9}`],
};
