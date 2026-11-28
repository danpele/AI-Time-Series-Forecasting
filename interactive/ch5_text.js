// Readouts of the Chapter 5 interactive page, written by latex/build_interactive_ch5.py.
window.CH5_TEXT = {
  split: (nc, o) => [
    `Calibration on the first ${nc} forecast days (${o.n} scores): each bound is moved outwards by ${o.q} MW`,
    `${o.nt} test days: coverage ${o.raw} for the quantile LightGBM interval, ${o.cqr} after calibration`,
    `Mean width ${o.wraw} MW and ${o.wcqr} MW; interval score ${o.israw} MW and ${o.iscqr} MW`,
    `Monthly coverage from ${o.mr0}% to ${o.mr1}% before calibration, from ${o.mc0}% to ${o.mc1}% after`,
    `Week from ${o.week}: ${o.wkraw} of the 168 hours inside the quantile LightGBM interval, ${o.wkcqr} inside the calibrated one`],
  drift: (y, o) => [
    `Calibration on the ${o.n} days of ${y}: threshold by hour between ${o.q0} and ${o.q1} EUR/MWh`,
    `Coverage of the 90% interval by year: ${o.years}`,
    `Coverage in a centred window of ${o.w} days: lowest ${o.min}%, around ${o.day}; highest ${o.max}%`],
  scoresYear: (hrs, lv, o) => [
    `${lv} quantile of the absolute error, ${hrs}: ${o.qc} EUR/MWh in ${o.cal}, largest in ${o.ymax} with ${o.qmax} EUR/MWh, a factor of ${o.fac}`,
    `Autocorrelation of the daily mean absolute error, ${o.y0} to ${o.y1}: ${o.a1} at lag 1, ${o.a7} at lag 7; band of an independent series ±${o.band}`],
  weighted: (rho, o) => [
    `Coverage of the 90% interval, 2021 to 2026: fixed calibration set ${o.fixed}, rolling window ${o.roll}, weights with ρ = ${rho} ${o.wt}`,
    `2021: rolling window ${o.r21}, weighted ${o.w21}; lowest ${o.w}-day window: rolling window ${o.rmin}%, weighted ${o.wmin}%`,
    o.ww22 === null ? `Every weighted interval is infinite: the new case carries a mass of at least ${o.mass} at +∞, more than α = 0.1`
      : `Mean width in 2022: rolling window ${o.rw22}, weighted ${o.ww22} EUR/MWh; coverage in 2023: ${o.r23} and ${o.w23}`,
    `ρ = ${rho}: half-life of a weight ${o.half} days; the weights sum to at most ρ/(1 − ρ) = ${o.wsum}; infinite weighted intervals ${o.inf}%`],
  enbpi: (lv, nt, n, o) => [
    `Target coverage ${lv}%, ${n} test hours, mean of ${nt} ${nt > 1 ? 'trials' : 'trial'}: EnbPI with ridge ${o.er}, EnbPI with the random forest ${o.ef}`,
    `Split conformal prediction: ${o.sr} with ridge, ${o.sf} with the random forest`,
    `Mean width: EnbPI ${o.wer} MW (ridge) and ${o.wef} MW (random forest); split conformal ${o.wsr} MW and ${o.wsf} MW`],
  enbpiLocal: (w, R) => [`Target coverage 90%, coverage in a centred window of ${w} days:`].concat(R.map(r => `${r.k}: from ${r.a}% to ${r.b}%`)),
  aci: (g, w, R) => [].concat(...R.map(r => [
    `${r.name}, ${r.n} days from ${r.first}: coverage ${r.cf} at the fixed level, ${r.ca} with ACI (γ = ${g})`,
    `${r.name}, coverage in a centred window of ${w} days: fixed level from ${r.f0}% to ${r.f1}%, ACI from ${r.a0}% to ${r.a1}%, Bernoulli(0.1) sequence from ${r.b0}% to ${r.b1}%`])),
  aciAlpha: (g, R) => R.map(r =>
    `${r.name}, γ = ${g}: level α<sub>t</sub> between ${r.a0} and ${r.a1}, mean ${r.am}; infinite intervals on ${r.ninf} of ${r.n} days; ` +
    (r.bound === null ? `the level stays at α = 0.1; distance of the miss rate from α ${r.gap}` : `distance of the miss rate from α ${r.gap}, bound ${r.bound}`)),
  gamma: (g, w, o) => [
    `γ = ${g}: coverage ${o.cover}, mean width of the finite intervals ${o.width} EUR/MWh; coverage in a ${w}-day window from ${o.min}% to ${o.max}%`,
    `Level α<sub>t</sub> over the 24 hours between ${o.a0} and ${o.a1}; infinite intervals: ${o.ninf} of ${o.n}${o.inf}`,
    `Bound on the long-run coverage gap, (1 − α + γ)/(Tγ): ${o.bound}`,
    `Lowest ${w}-day coverage: ${o.mins}`],
  pid: (h, a, b, o) => [
    `Hour ${h}, ${a} to ${b}, coverage: rolling window ${o.cr}, ACI ${o.ca}, quantile tracking ${o.cq}, conformal PID ${o.cp}`,
    `Median threshold (EUR/MWh): rolling window ${o.mr}, quantile tracking ${o.mq}, conformal PID ${o.mp}; largest threshold: ACI ${o.xa}, conformal PID ${o.xp}`,
    `Quantile tracking: η = ${o.f} × the largest calibration score = ${o.eta} EUR/MWh; the threshold rises by ${o.up} after a miss and falls by ${o.down} after a covered hour`],
  deDrift: (w, years, mn, day, mx, all) => [
    `Germany-Luxembourg, calibration on the 366 days of 2020. Coverage of the 90% interval by year: ${years}; 2021 to 2026: ${all}%`,
    `Coverage in a centred window of ${w} days: lowest ${mn}%, around ${day}; highest ${mx}%`],
  deCompare: (period, days, cov, wid) => [
    `Germany-Luxembourg, ${period}, ${days} days. Coverage of the 90% interval: ${cov}`,
    `Mean width of the finite intervals (EUR/MWh): ${wid}`],
  deLocal: (w, mins, maxs) => [
    `Germany-Luxembourg, lowest coverage of a centred window of ${w} days: ${mins}`,
    `Highest: ${maxs}`],
  comparePrice: (period, days, cov, wid) => [
    `${period}, ${days} days. Coverage of the 90% interval: ${cov}`,
    `Mean width of the finite intervals (EUR/MWh): ${wid}`],
  local: (w, mins, maxs) => [
    `Lowest coverage of a centred window of ${w} days: ${mins}`,
    `Highest: ${maxs}`],
  regime: (k, c0, c1, R) => [`Regime of a test day: mean absolute error of the previous ${k} ${k > 1 ? 'days' : 'day'}; cut points ${c0} and ${c1} EUR/MWh`].concat(
    R.map(r => `${r.k}: ${r.c[0]} calm, ${r.c[1]} middle, ${r.c[2]} volatile`)),
  load: (W, n, list, o) => [
    `${n} forecast days, rolling window of ${W} days, coverage and mean width: ${list}`,
    `One threshold for all hours: coverage ${o.pc}; by hour from ${o.pmin} at ${o.hmin} to ${o.pmax} at ${o.hmax}`,
    `One threshold per hour: coverage by hour from ${o.h0} to ${o.h1}`],
  fmHour: (W, n, raw, R) => [
    `${n} forecast days, coverage of the raw 80% interval: ${raw}`,
    `Raw coverage at 03:00 and at 12:00: ${R.map(r => `${r.k} ${r.r3} and ${r.r12}`).join('; ')}`,
    `After calibration on the last ${W} days, by hour, at 03:00 and at 12:00: ${R.map(r => `${r.k} ${r.c3} and ${r.c12}`).join('; ')}`],
  fmCover: (W, meth, n, after, R) => [
    `${n} forecast days${after ? ' from ' + after : ''}, ${meth} with a window of ${W} days. Coverage of the 80% interval: ` +
      R.map(r => `${r.k} ${r.raw ? r.raw + ' raw, ' : ''}${r.cal} calibrated`).join('; '),
    `Interval score (MW): ` + R.map(r => `${r.k} ${r.israw ? r.israw + ' raw, ' : ''}${r.iscal} calibrated`).join('; '),
    `Mean threshold of rolling CQR, added to each bound (MW): ` + R.map(r => `${r.k} ${r.q}`).join(', ')],
  mini: (g, n, o) => [
    `ACI with γ = ${g}, ${n} days: long-run coverage ${o.long}; bound on the gap, (1 − α + γ)/(Tγ): ${o.bound}`,
    `Coverage by month from ${o.min} (${o.minName}) to ${o.max}; ${o.b85} of the ${o.n} months below 85%, ${o.b80} below 80%`,
    `Bound for T = 30 days: ${o.b30}; infinite intervals in ${o.ninf} of the hours of the test period`],
};
