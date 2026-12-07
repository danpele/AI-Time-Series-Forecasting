// Readouts of the Chapter 1 interactive page, written by latex/build_interactive_ch1.py.
window.CH1_TEXT = {
  overview: (yr, o) => [
    `${yr ? 'Year ' + yr : 'Whole sample'}: mean load ${o.mean} GW; maximum ${o.max} GW (${o.tmax}); minimum ${o.min} GW (${o.tmin})`,
    `Evening peak of the working-day profile: ${o.peak} GW; Sunday and holiday load ${o.below}% below working-day load; public holidays: ${o.nh}`],
  week: (yr, o) => [
    `${yr ? 'Year ' + yr : 'Whole sample'}: ${o.nw} weeks without public holidays; highest mean ${o.max} GW (${o.maxAt}), lowest ${o.min} GW (${o.minAt})`,
    `Mean load relative to the working-day mean (${o.wd} GW): ${o.rel.join(', ')}; public holidays ${o.hol}`],
  acf: (k, dn, o) => [
    `Load (${o.n} hours): r_${k} = ${o.rk}; r_24 = ${o.r24}, r_168 = ${o.r168}, r_336 = ${o.r336}; white-noise band ±${o.band}`,
    `Right panel, ${dn}: r_${k} = ${o.dk}; r_1 = ${o.d1}, r_24 = ${o.d24}, r_168 = ${o.d168}`],
  multistep: (o) => [
    `MAE over 681 forecast days issued at 12:00 of the day before: MIMO ${o.mae[2]} MW, direct ${o.mae[1]} MW, recursive ${o.mae[0]} MW, seasonal naive (lag 168) ${o.mae[3]} MW`,
    `Midnight: direct ${o.h1[1]}, recursive ${o.h1[0]} MW; 23:00: direct ${o.h24[1]}, recursive ${o.h24[0]} MW; direct beats recursive at ${o.better} of 24 hours, MIMO beats direct at ${o.betterMimo}`,
    `MAE on ${o.day}: MIMO ${o.dmae[2]} MW, direct ${o.dmae[1]} MW, recursive ${o.dmae[0]} MW, seasonal naive ${o.dmae[3]} MW`],
  baseHour: (n, o) => [
    `MAE over 681 forecast days issued at 12:00, window of ${n} days: mean ${o.mae[0]} MW, naive ${o.mae[1]} MW, drift ${o.mae[2]} MW`,
    `Seasonal naive: lag 24 ${o.mae[3]} MW, lag 168 ${o.mae[4]} MW (no estimation, independent of the window)`,
    `Lag 168 is most accurate at hour ${o.best} and least accurate at hour ${o.worst}`],
  baseDow: (m, o) => [
    `MAE over 681 forecast days: lag 24 ${o.maeA} MW, lag ${m} ${o.maeB} MW`,
    `Wednesdays: lag 24 ${o.wedA} MW, lag ${m} ${o.wedB} MW; lag 24 on Mondays ${o.monA} MW, on Tuesdays ${o.tueA} MW`,
    `Public holidays: lag ${m} ${o.hol} MW (other days ${o.non} MW), lag 24 ${o.holA} MW`,
    `Lag 24 is more accurate on ${o.share}% of the days`],
  daily: (w, o) => [
    `MAE over 675 origins, horizons 1–7 days: rolling ${w}-day mean ${o.mae[0]}, seasonal naive (lag 7) ${o.mae[1]}, calendar regression ${o.mae[2]} GWh; mean daily load ${o.md} GWh`,
    `MAE relative to the rolling mean: seasonal naive ${o.gain[1]}% lower, calendar regression ${o.gain[2]}% lower`,
    `Seven days ahead: ${o.h7[0]}, ${o.h7[1]} and ${o.h7[2]} GWh`],
  ranks: (name, ord, s) => [
    `${name}: ${ord.join('; ')}`,
    `First place: ${s.slice(0, 4).map(r => r.name + ': ' + window.CH1_DATA.metrics.models[r.rank.indexOf(1)]).join('; ')}`,
    `${s.slice(4).map(r => r.name + ': ' + window.CH1_DATA.metrics.models[r.rank.indexOf(1)]).join('; ')}`],
  smape: (f, o) => [
    `Actual value y = 100, forecast f = ${f}: APE ${o.ape}, sAPE ${o.sape}`,
    o.twin === null ? (f === 0 ? `f = 0 reaches the bound 200, which no over-forecast reaches` : `The forecast equals the actual value`) :
      `The forecast f = ${o.twin} has the same sAPE ${o.sape}: the sAPE is symmetric in ratios, not in differences`],
  relmae: (a, o) => [
    `Relative MAE of ${a} against the naive forecast on 88 FRED-MD series: arithmetic mean ${o.am}, geometric mean ${o.gm}`,
    `Naive against ${a}: arithmetic mean ${o.amInv} (the reciprocal of ${o.am} is ${o.recip}); geometric mean ${o.gmInv}, exactly the reciprocal of ${o.gm}`,
    `${a} has the smaller MAE on ${o.share}% of the series`],
  elicit: (tau, o) => [
    `Squared loss: winner ${o.win[0]}; the others lose ${o.rel[0].filter(v => v !== '0.0').join('% and ')}%`,
    `Absolute loss: winner ${o.win[1]}; the others lose ${o.rel[1].filter(v => v !== '0.0').join('% and ')}%`,
    `Pinball loss at τ = ${tau}: winner ${o.win[2]}; losses above the best: mean ${o.rel[2][0]}%, median ${o.rel[2][1]}%, quantile ${o.rel[2][2]}%`,
    `${o.n} day-ahead hours; skewness of the seasonal naive errors ${o.skew}`],
  holdout: (w, o) => [
    `${o.nb} consecutive ${w}-week blocks; lag 168 wins on ${o.share}% of them`,
    `MAE ratio (lag 168 / lag 24) from ${o.min} (block starting ${o.minB}) to ${o.max} (block starting ${o.maxB})`,
    `Rolling origin over all 681 forecast days: ${o.full}`],
  bhkRow: (g, p, cells) => `${g} DGP, AR(${p}) model, MAPAE and bias (MPAE) of the RMSE estimate: ${cells.join('; ')}`,
  bhkMlp: (p, cv, oos, bcv, boos, reps) => `MLP with ${p} lags on the AR(3) DGP (${reps} trials): MAPAE ${cv} (5-fold CV) against ${oos} (OOS); bias ${bcv} against ${boos}`,
  purge: (g, o) => [
    o.shuf === null ? `Gap ${g} days: shuffled 5-fold CV not computed (a fold has fewer than 50 training rows); blocked 5-fold CV ${o.blk} MW` :
      `Gap ${g} days: shuffled 5-fold CV ${o.shuf} MW (${o.below}% below the rolling-origin error); blocked 5-fold CV ${o.blk} MW`,
    `Training rows of fold 1: shuffled ${o.n1S}, blocked ${o.n1B}; mean over the five folds: shuffled ${o.ntrS}, blocked ${o.ntrB} (of ${o.n} daily rows, ${o.first} to ${o.last})`,
    `Rolling origin on the last in-set year: ${o.roll} MW; in-set model on 2025–2026: ${o.oos} MW`],
  leakLoad: (w, o) => [
    `MAE over ${o.n} target hours: seasonal naive ${o.sn} MW, clean pipeline ${o.clean} MW (${o.gClean}% lower)`,
    `Centred ${w}-hour mean: ${o.cw} MW, ${o.gW}% below the seasonal naive; the window covers ${o.past} hour${o.past === 1 ? '' : 's'} before the target, the target and ${o.fut} hour${o.fut === 1 ? '' : 's'} after it`,
    `Full-sample scaling changes the MAE of the clean pipeline by ${o.scale}%`],
  leakXl: (mk, L, o) => [
    `${mk}, ${o.n} forecast days of 2016 held by at least ${L} later histor${L === 1 ? 'y' : 'ies'} of an 8-day call: MAE ${o.off} without cross-learning, ${o.cons} with it (${o.chg}%)`,
    `Mean daily difference ${o.d} EUR/MWh, 95% interval [${o.lo}, ${o.hi}] (Bartlett HAC, ${o.hac} lags)`,
    `All 366 days: ${o.allOff} without cross-learning, ${o.allCons} with consecutive calls, ${o.allSp} with days 46 days apart`],
  fm: (day, o) => [
    `Target days from ${day}: ${o.n}, of which ${o.nh} public holiday${o.nh === 1 ? '' : 's'}`,
    `MAE: operator forecast ${o.mae[5]} MW, Chronos-2 ${o.mae[3]} MW (with calendar inputs ${o.mae[4]} MW), TiRex ${o.mae[2]} MW, TimesFM 2.5 ${o.mae[1]} MW, seasonal naive (lag 168) ${o.mae[0]} MW`,
    `Chronos-2 against the operator: MAE ${o.ratio} times higher; mean daily difference ${o.d} MW, 95% interval [${o.lo}, ${o.hi}]`,
    o.nh ? `Public holidays: Chronos-2 ${o.hol[3]} MW, with calendar inputs ${o.hol[4]} MW, operator ${o.hol[5]} MW, seasonal naive ${o.hol[0]} MW` :
      `No public holiday among these target days`],
  realtime: (end, o) => [
    `Vintages 1 January 2005 to ${end} (${o.n}): RMSE ${o.rt} (real time) and ${o.ps} (latest data), percentage points of annualised growth; ${o.diff === null ? 'they differ by less than 0.1%' : 'the real-time RMSE is ' + o.diff + '% ' + o.dir}`,
    `Revision of the last published monthly growth: ${o.rev} points on average, largest ${o.max} (${o.maxM}); standard deviation of monthly growth ${o.sd}`]
};
window.CH1_TEXT.predict = {"load": {"key": 1, "opts": ["2023: the annual mean falls from 2023 to 2026.", "2024.", "2026: the most recent year carries the highest demand."], "veil": {"out": true}}, "week": {"key": 1, "opts": ["Yes: the weekend minimum is fixed by the calendar.", "No: in one year it falls in the night after Sunday.", "No: in most years it falls on Saturday."], "veil": {"out": true}}, "acf": {"key": 1, "opts": ["Smaller: autocorrelation decays as the lag grows.", "Larger: the value one week earlier matches both the hour and the type of day.", "Equal: both lags are multiples of the daily period."], "veil": {"out": true, "charts": true}}, "rec-direct": {"key": 2, "opts": ["At none: the recursive forecast uses the restrictions that link the horizons, so it is always more efficient.", "At every hour: a model fitted to each horizon cannot be worse than an iterated one.", "At most of them, but not at every hour."], "veil": {"out": true, "charts": true}}, "base-hour": {"key": 0, "opts": ["About 731 MW, far above the 414 MW of the seasonal naive with lag 168.", "Below 414 MW: a long enough window averages the noise away.", "Exactly the MAE of the naive forecast at a 1-day window, since a one-day mean is the last value."], "veil": {"out": true}}, "base-dow": {"key": 1, "opts": ["24 hours: the most recent day carries the most information.", "168 hours.", "Any multiple of 168 hours gives the same MAE, since every multiple is the same weekday."], "veil": {"out": true}}, "daily": {"key": 2, "opts": ["One day: the most recent value tracks the level best.", "28 days: a longer average has less noise.", "Seven days."], "veil": {"out": true}}, "ranks": {"key": 0, "opts": ["The mean RMSE across series.", "The mean MAE across series.", "The arithmetic mean of relative MAE."], "veil": {"out": true, "charts": true}}, "smape": {"key": 1, "opts": ["f = 150: the same absolute error gives the same sAPE.", "f = 200.", "None: the sAPE of an over-forecast never exceeds 40."], "veil": {"out": true}}, "relmae": {"key": 2, "opts": ["Yes: both are below 1.", "Yes: both are above 1.", "No: the arithmetic mean is above 1 and the geometric mean below 1."], "veil": {"out": true}}, "elicit": {"key": 0, "opts": ["The mean correction.", "The 0.5-quantile correction, because the pinball loss at τ = 0.5 is consistent for the median.", "All three tie, because at τ = 0.5 every correction estimates the centre of the same errors."], "veil": {"out": true}}, "holdout": {"key": 1, "opts": ["It stays as wide: every block is still one draw.", "It narrows; with 13-week blocks lag 168 wins everywhere, but the ratio still ranges from 0.66 to 0.95.", "It collapses to 0.770: a 13-week holdout reproduces the rolling-origin estimate."], "veil": {"out": true}}, "bhk": {"key": 2, "opts": ["It falls to the level of 5-fold CV once the order reaches the true order 3.", "It stays close to 5-fold CV: removing dependent rows only removes bias.", "It rises, because fewer training rows are left to estimate more coefficients."], "veil": {"out": true}}, "purge": {"key": 0, "opts": ["It stays near 250–255 MW, below the rolling-origin error of 299 MW.", "It rises to the rolling-origin error once the gap reaches the horizon of 7 days.", "It rises steeply, like the shuffled CV error."], "veil": {"out": true}}, "leak-load": {"key": 2, "opts": ["Yes: beyond about 12 hours the window averages the target away.", "Yes: windows of even width do not contain the target hour.", "No: every width up to 24 hours stays below 311 MW."], "veil": {"out": true}}, "realtime": {"key": 0, "opts": ["The real-time forecast, by about 3%.", "The forecast on the latest data, because revised data are noisier.", "Neither: the same AR(3) gives the same forecast on any vintage."], "veil": {"out": true}}, "leak-xl": {"key": 1, "opts": ["Yes: the days held by all 7 later histories gain significantly.", "No: the change is negative for the most exposed Belgian days, but every interval contains zero.", "No: with cross-learning the error rises on every subset, for both markets."], "veil": {"out": true}}, "fm-dayahead": {"key": 0, "opts": ["No: the operator stays first and Chronos-2 stays ahead of the seasonal naive.", "Yes: on days the models cannot have seen, they lose their lead over the seasonal naive.", "Yes: on the most recent days the models catch up with the operator."], "veil": {"out": true}}};
