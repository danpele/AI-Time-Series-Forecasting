// Readouts of the Chapter 11 interactive page, written by latex/build_interactive_ch11.py.
window.CH11_TEXT = {
  opening: (n, s, u, c, chg, dcu, tso, mC, dct, mU, dut, on, om, dco, nsig, nm) => [
    `${n}, ${s} over 73 origins: ${u} without covariates, ${c} with temperature, price and holiday`,
    `MASE reduction with covariates: ${chg}%; Diebold–Mariano test on the origin MASE, with minus without: ${dcu}`,
    `Operator day-ahead forecast: MASE ${tso}; ${n} with covariates ${mC} (${dct}), without ${mU} (${dut})`,
    `Best model of Chapter 10, ${on}: MASE ${om}; ${n} with covariates against it: ${dco}`,
    `Covariate gain significant at 5% for ${nsig} of ${nm} models`],
  frontier: (n, nnc, nf, list, f0, fl, st, B, nin, best, bestC) => [
    `${n} pretrained models with published times, ${nnc} flagged non-commercial; ${nf} on the front: ${list}`,
    `Fastest on the front: ${f0.n}, skill ${f0.s} in ${f0.t}; best: ${fl.n}, skill ${fl.s} in ${fl.t}`]
    .concat(st ? [`Statistical ensemble: skill ${st.s} in ${st.t}`] : [])
    .concat([`Budget ${B}: ${nin} models; highest skill ${best}; highest among weights allowing commercial use ${bestC}`]),
  covData: (per, n, ct, tmin, cph, cpd) => [`${n} daily means, ${per}`,
    `Temperature: correlation with the load ${ct}; ` + (tmin === null ? 'the quadratic fit has its minimum at the edge of the temperature range' : `fitted minimum of the load at ${tmin} °C`),
    `Price: correlation with the load ${cph} hour by hour, ${cpd} in daily means`],
  ablation: (s, rows) => [`${s}, 73 origins, nested covariate sets:`]
    .concat(rows.map(r => `${r.n}: ${r.vals}`))
    .concat(rows.map(r => `${r.n}, Diebold–Mariano tests on the origin losses: temperature added to the holiday ${r.th}; price added to temperature ${r.ct}; price added to the holiday ${r.ph}`)),
  day: (n, o, N, day, hol, u, c, t, vs, best) => [`${n}, origin ${o} of ${N}, forecast day ${day}${hol ? ' (public holiday)' : ''}${best ? '; the origin with the largest covariate gain' : ''}`,
    `MAE: ${u} MW without covariates, ${c} MW with temperature, price and holiday` + (t === null ? '' : `, operator forecast ${t} MW`)]
    .concat(vs ? [`Nested sets: ${vs}`] : []),
  epfMae: (per, mk, nd, list, g2, g3, r) => [`MAE (EUR/MWh), ${per}, ${mk}, ${nd} days, lowest first: ${list}`,
    `Gain over LEAR: Chronos-2 ${g2}%, Chronos-3 base joint ${g3}%`,
    `LEAR on the ${r.n} test days of Lago et al. (2021): France ${r.fr} (published ${r.pfr}), Belgium ${r.be} (published ${r.pbe})`],
  epfDm: (per, mk, nd, sig, np, a, b, jo) => [`One-sided Diebold–Mariano tests on the daily sums of absolute errors, ${per}, ${mk}, ${nd} days: ${sig} of ${np} ordered pairs significant at 5%`,
    `Chronos-2 against LEAR: ${a}; Chronos-3 base joint against Chronos-2: ${b}`,
    'Joint against separate targets, change in the sum of absolute errors (two-sided test):'].concat(jo),
  size: (drop, rows) => [`Slope of the fev-bench skill on log10 of the number of parameters, ${['all members', 'without the largest member', 'without the two largest members'][drop]}:`]
    .concat(rows.map(r => `${r.f}: ${r.b} per tenfold size (${r.n} of ${r.N} members); ${r.lo} to ${r.hi}`)),
  ser: (set, list, bm, bmv, bw, bwv) => [`Geometric means over ${set}, relative MASE / relative WQL: ${list}`,
    `Lowest relative MASE: ${bm} ${bmv}; lowest relative WQL: ${bw} ${bwv}`],
  scale: (set, M, rows) => [`Log–log slope of relative ${M} on the number of parameters, ${set}:`]
    .concat(rows.map(r => `${r.f}: slope ${r.b}, factor ${r.fac} per tenfold size (change ${r.pct}%), ${r.n} sizes`)),
  cost: (front, f0, f1, ratio, times, B, nin, best, nfc) => [`Models on the front: ${front}`,
    `Fastest: ${f0}, slowest: ${f1}, a range of ${ratio} times; ${nfc} forecasts per model on the laptop processor, 4 threads`,
    `Processor time per forecast: ${times}`, `Budget ${B} per forecast: ${nin} models; lowest relative WQL ${best}`],
  ft: (s, rows) => rows.map(r => `${r.n}: MASE ${r.mase} (zero-shot ${r.zs}); ${s} ${r.s} (zero-shot ${r.zss}), Diebold–Mariano test against zero-shot: MASE ${r.dmM}, ${s} ${r.dm}; against Moirai 2.0 (MASE) ${r.dmm}; ${r.min} minutes of training, ${r.par} trainable parameters`),
};
