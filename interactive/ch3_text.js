// Readouts of the Chapter 3 interactive page, written by latex/build_interactive_ch3.py.
window.CH3_TEXT = {
  strategies: (d, o) => [
    `${o.n} forecast days (${d}), issued at 12:00 of the previous day: MAE recursive ${o.rec} MW, pooled direct ${o.pool} MW, direct ${o.dir} MW, seasonal naive (168) ${o.sn} MW`,
    `MASE: recursive ${o.mase[0]}, direct ${o.mase[1]}, pooled direct ${o.mase[2]}, seasonal naive ${o.mase[3]}`,
    `Recursive: ${o.h0} MW at 0:00, ${o.h12} MW at 12:00; pooled direct better than direct at ${o.better} of 24 hours`,
    o.all ? `Linear MIMO of Chapter 1 on the same days: ${o.mimo} MW; the recursive LightGBM is ${o.gain}% lower` : `Linear MIMO of Chapter 1 (all forecast days): ${o.mimo} MW`],
  features: (d, o) => [
    `${o.n} forecast days (${d}), ${o.nh} of them public holidays`,
    `MAE, all days: lags only ${o.all[0]}, + calendar ${o.all[1]}, + holidays ${o.all[2]}, + Fourier terms ${o.all[3]}, + rolling means ${o.all[4]} MW; lowest: ${o.best}`,
    `Holiday MAE from ${o.h0} MW (+ calendar) to ${o.h1} MW (+ holidays)`],
  fourier: (k, o) => [
    `Daily mean load, ${o.n} days of 2023 and 2024: R² = ${o.r1} (K = 1), ${o.r2} (K = 2), ${o.rk} (K = ${k})`,
    `K = ${k}: ${o.par} coefficients (a constant and ${k} sine-cosine pairs), fitted by least squares`],
  extrap: (h, o) => [
    `Horizon ${h} month${h > 1 ? 's' : ''} (to ${o.last}): index ${o.act}; level model ${o.lv}, log-difference model ${o.df}`,
    `MAE over the first ${h} month${h > 1 ? 's' : ''}: level ${o.maeL}, log differences ${o.maeD} index points`,
    `Largest forecast of the level model ${o.lvMax}; largest training value ${o.max}`],
  boostSteps: (r, o) => [
    `Mean distance to the weekly profile: ${o.d1} MW after 1 round, ${o.d10} MW after 10, ${o.dr} MW after ${r}`,
    `Starting value F0 = ${o.f0} GW, the mean load of 2024; learning rate 0.1, trees with 8 leaves`],
  boostCurve: (n, r, N) => [
    `${n} trees: validation MAE ${r.map(x => x.at + ' MW (rate ' + x.lr + ')').join(', ')}`,
    `Training MAE: ${r.map(x => x.tr + ' MW (rate ' + x.lr + ')').join(', ')}`,
    `Minimum up to ${n} trees: ${r.map(x => x.best + ' MW after ' + x.bi + ' trees (rate ' + x.lr + ')').join(', ')}`,
    `Training on the 364 days before 1 January 2025, validation from ${N.val_first} to ${N.val_last}`],
  mmh: (L, o) => [
    `L = ${L}: global AR, MASE ${o.g1} one step ahead and ${o.g48} at 48 steps, ${o.rows} training rows`,
    o.l1 ? `Local AR: MASE ${o.l1} one step ahead and ${o.l48} at 48 steps` : `Local AR: not fitted for orders above 336 (the short series have 700 observations)`,
    `Coefficients: ${o.pg} in the global model, ${o.pl} in the 414 local models together`],
  mmhCoef: (L, o) => [
    `Global AR(${L}): lag 1 ${o.c1}, lag 24 ${o.c24}${o.c168 ? ', lag 168 ' + o.c168 : ''}${o.c336 ? ', lag 336 ' + o.c336 : ''}`,
    `Sum of the lag coefficients ${o.sum}; intercept ${o.ic} (series divided by their MASE scale)`],
  m4global: (h, s, o) => [
    `${s ? o.n + ' series with ' + s + ' training hours' : 'All ' + o.n + ' series'}, ${h}: global LightGBM OWA ${o.lgb} (MASE scale), ${o.wm} (window mean), ${o.ns} (no scaling)`,
    `ARIMA ${o.arima}, global network of Chapter 2 ${o.net}, global linear AR(336) ${o.ar}; lowest: ${o.best}`,
    `Global LightGBM (MASE scale) beats ARIMA on ${o.share}% of these series; ${o.rows} training rows`],
  m5data: (z, o) => [
    `${o.above} of ${o.n} products have no sale on more than ${z}% of the days`,
    `Median product: ${o.med}% days without a sale; all products and days: ${o.all}% zeros`,
    `Daily sales from ${o.first}; smallest daily total ${o.minTot} units`],
  m5scores: (n, eq, o) => [
    `${n} largest products (${o.w}% of the revenue), ${eq ? 'equal weights' : 'revenue weights'}: lowest score ${o.best} (${o.bv})`,
    `Moving average ${o.ma}, ETS ${o.ets}, global LightGBM ${o.sq} (squared loss) and ${o.tw} (Tweedie), local LightGBM ${o.loc}`,
    `Department total: global Tweedie ${o.tTw}, ETS ${o.tEts}, moving average ${o.tMa}; evaluation days ${o.first} to ${o.last}`],
  m5item: (id, o) => `${id} (revenue rank ${o.rank}, ${o.zero}% zero days): RMSSE global Tweedie ${o.tw}, ETS ${o.ets}, moving average ${o.ma}; mean sales ${o.mt} in the evaluation days, ${o.mh} in the last 28 training days`,
  shapBar: (h, o) => [
    `${h < 0 ? 'All target hours' : 'Target hour ' + h + ':00'}: ${o.rows} rows of the last 91 training days (${o.first} to ${o.last}), ${o.n} features`,
    `Largest mean |SHAP value|: ${o.top.join(', ')}`,
    `y(T-168) ${o.w} MW, y(T-48) ${o.h48} MW, weekday ${o.wd} MW, hour ${o.hr} MW`],
  shapWaterfall: (h, o) => [
    `1 May 2026, ${h}:00: base value ${o.base} MW, forecast ${o.f} MW, actual load ${o.y} MW; a week earlier ${o.y168} MW`,
    `Largest contributions: ${o.top.join('; ')}; other features ${o.rest} MW`,
    `Base value plus the 36 contributions minus the forecast: ${o.check} MW`],
  shapDep: (f, o) => [
    `SHAP values of ${f} over ${o.n} rows: from ${o.lo} to ${o.hi} MW; least-squares slope ${o.sl} ${o.unit}`].concat(o.mid !== null ?
    [`Midday hours (10:00 to 14:00) with y(T-168) below 4.5 GW: ${o.mid} rows, on average ${o.midRes} MW from the line`] : []),
};
