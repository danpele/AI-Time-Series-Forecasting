// Readouts of the Chapter 2 interactive page, written by latex/build_interactive_ch2.py.
window.CH2_TEXT = {
  scale: (v, o) => (v === 0 ? [
    `Series: ${o.mh} (Makridakis and Hibon 1979), ${o.m3} (M3), ${o.m4.toLocaleString('en')} (M4): ${o.ratio} orders of magnitude`,
    `M2 (29 series) and M6 (100 assets) were run in real time` ] : [
    `Entries: ${o.m1} methods in M1 and M3, ${o.m4m} in M4, ${o.m5t.toLocaleString('en')} teams in M5, ${o.m6} in M6`,
    `Makridakis and Hibon (1979) and M2 had no comparable count of entries`]),
  m4res: (f, o) => [
    `${f === 'Total' ? 'All 100,000 series' : '414 hourly series'}: Smyl ${o.top[0]}, FFORMA ${o.top[1]}, Pawlikowski et al. ${o.top[2]}`,
    `Theta ${o.theta}, Comb ${o.comb}, Holt ${o.holt}; MLP ${o.mlp}, RNN ${o.rnn}`,
    `Benchmarks with OWA below 1 (better than Naive2): ${o.below}`],
  etsForms: (s, o) => [
    `${s ? o.n + ' series with ' + s + ' training hours' : 'All ' + o.n + ' series'}: ${o.k} different forms; most frequent ${o.first} (${o.fn}), then ${o.second} (${o.sn})`,
    `Seasonality dropped on ${o.noSeas} series, ${o.flat} of them with a flat forecast, ETS(A,N,N) or ETS(M,N,N)`,
    `Trend in ${o.trend} series, damped in ${o.damped}; multiplicative error in ${o.mult}`],
  trend3: (id, o) => [
    `${id} (${o.n} hours), seasonally adjusted: SES α = ${o.a}; Holt α = ${o.ha}, β = ${o.hb}; damped α = ${o.da}, β = ${o.db}, φ = ${o.phi}`,
    `AICc: SES ${o.aicc[0]}, Holt ${o.aicc[1]}, damped ${o.aicc[2]}; smallest: ${o.best}`,
    `Forecast at h = 48: ${o.h48[0]}, ${o.h48[1]} and ${o.h48[2]}; last adjusted value ${o.last}`],
  arima: (s, k, o) => [
    `${s ? o.n + ' series with ' + s + ' training hours' : 'All ' + o.n + ' series'}: ${o.distinct} different orders; the ${k} shown cover ${o.share}% of the series`,
    `Most frequent: ${o.top} (${o.tn} series); median p + q: ${o.medpq}`,
    `D = 1 for ${o.D1} series, seasonal AR or MA terms in ${o.seasArma}; d = 0 for ${o.d0}, d = 1 for ${o.d1}`],
  etsArima: (h, o) => [
    `${h}: ARIMA has the lower sMAPE on ${o.better}% of the series; median ratio of sMAPE (ARIMA/ETS) ${o.ratio}`,
    `Correlation of log sMAPE: ${o.corr}; OWA: ARIMA ${o.owaA}, ETS ${o.owaE}`],
  theta: (id, th, o) => [
    `${id}: slope of theta line 0 ${o.B} per hour; SES of the second line with α = ${o.alpha} (estimated for θ = 2)`,
    `θ = ${th}: weights ${o.w0} on line 0 and ${o.w1} on the smoothed line; forecast slope ${o.slope} per hour`,
    `Forecast at h = 1: ${o.f1}; at h = 48: ${o.f48}`],
  thetaVar: (h, o) => [
    `OWA over ${h}: classic Theta ${o.o[0]}, STM ${o.o[1]}, OTM ${o.o[2]}, DOTM ${o.o[3]}`,
    `ARIMA over the same horizons: ${o.arima}`],
  comb: (ex, o) => [
    `${ex ? 'Pool without ' + ex : 'All seven methods'}: ${o.n} equal-weight combinations`,
    `Largest OWA: ${o.max1} (single methods), ${o.max2} (pairs), ${o.max4} (four methods); median ${o.med1}, ${o.med2} and ${o.medAll} (${o.kAll} methods)`,
    `Best single method: ${o.bestName} (${o.best1}); ${o.share}% of the combinations beat it; best overall: ${o.best} (${o.bestO})`],
  puzzle: (rho, o) => [
    `ρ = ${rho}: optimal weight ${o.wo}, ${o.gain}% lower MSE than equal weights`,
    `Estimated weight: ${o.t10}% ${+o.t10 >= 0 ? 'worse' : 'better'} than equal weights with T = 10; ${o.t500}% ${+o.t500 >= 0 ? 'better' : 'worse'} with T = 500`,
    `${o.cross ? 'The estimate beats equal weights from T = ' + o.cross : 'The estimate does not beat equal weights for any T up to 500'} (${o.reps.toLocaleString('en')} replications per T${o.exact ? ', as on the slide' : ', computed in the browser'})`],
  m4data: (a, b, o) => [
    `${a.id}: ${a.n} training hours, last two weeks between ${a.lo} and ${a.hi}`,
    `${b.id}: ${b.n} training hours, last two weeks between ${b.lo} and ${b.hi}`,
    `${o.n700} series with 700 and ${o.n960} with 960 training hours; 48 test hours each`],
  seas: (lv, z, o) => [
    `Level ${lv} (z = ${z}): ${o.n} of 414 series seasonal; not seasonal: ${o.no}`,
    `Smallest |r24|: ${o.minR}; largest critical limit at this level: ${o.maxLim}`],
  decomp: (id, o) => [
    `${id} (${o.n} training hours): seasonal indices from ${o.min} (position ${o.pmin}) to ${o.max} (position ${o.pmax})`,
    `${o.seas ? 'Seasonal by the 90% test: the benchmarks extrapolate the adjusted series' : 'Not seasonal by the 90% test: the benchmarks use the raw series'}`],
  repl: (h, hs, o) => [
    `OWA over ${h}, replication against official: Theta ${o.th[0]} and ${o.th[1]}, Holt ${o.holt[0]} and ${o.holt[1]}, Damped ${o.damp[0]} and ${o.damp[1]}, Comb ${o.comb[0]} and ${o.comb[1]}`,
    `ETS ${o.ets[0]} and ${o.ets[1]}, ARIMA ${o.arima[0]} and ${o.arima[1]}; seasonal naive ${o.sn}`,
    hs === 0 ? `Official column: published results (ETS and ARIMA from the official forecasts); forecasts within 1% of the official ones: SES ${o.agree.SES}, Theta ${o.agree.Theta}, Holt ${o.agree.Holt}, Damped ${o.agree.Damped} of 414 series`
             : `Official column: computed from the official forecasts (MLP: published total only); Naive1 and sNaive have the same forecasts in both columns`],
  load: (d, o) => [
    `${o.n} forecast days (${d}), issued at 12:00 of the previous day: seasonal naive (168) MASE ${o.sn}, MAE ${o.snMae} MW; lowest MASE: ${o.best}`,
    `Best M4 benchmark: ${o.bm4}, MASE ${o.bm4m}, MAE ${o.bm4a} MW; Theta ${o.tha} (m = 24) and ${o.thb} (m = 168); ETS ${o.ets}`,
    `Geometric mean of the daily MAE of Theta (m = 168) relative to the seasonal naive (168): ${o.gm}`],
  loadHour: (d, o) => [
    `${o.n} forecast days (${d}); 00:00: Theta (m = 168) ${o.th0} MW, seasonal naive (168) ${o.sn0} MW, seasonal naive (24) ${o.s24} MW, ARIMA ${o.ar0} MW`,
    `23:00: Theta (m = 168) ${o.th23} MW, seasonal naive (168) ${o.sn23} MW`,
    `Mean day-to-day change of the load at 11:00, the last observed hour: ${o.chg11}%; at 23:00: ${o.chg23}%`],
  ml: (h, o) => [
    `OWA over ${h}, global network trained on 10, 25, 50, 100, 200 and 414 series: ${o.g.join(', ')}`,
    `Local networks ${o.loc}, MLP benchmark ${o.mlp}, ARIMA ${o.arima}; ${o.first ? 'the global network beats the local ones from ' + o.first + ' series' : 'the global network does not beat the local ones'}`,
    `Training windows of the global network: ${o.w10.toLocaleString('en')} (10 series) to ${o.w414.toLocaleString('en')} (414 series)`],
};
