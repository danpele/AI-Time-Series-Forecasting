// Readouts of the Chapter 10 interactive page, written by latex/build_interactive_ch10.py.
window.CH10_TEXT = {
  opening: (set, rows, b) => [`Geometric means over ${set} of the scores relative to the seasonal naive forecast`]
    .concat(rows.map(r => `${r.n}: relative MASE ${r.m}, relative WQL ${r.w}`))
    .concat([`Best benchmark: ${b.bm} (MASE ${b.bmv}), ${b.bw} (WQL ${b.bwv})`]),
  sizes: (set, bolts, other) => [`Geometric means over ${set}`]
    .concat(bolts.map(r => `${r.n} (${r.p} million parameters): relative WQL ${r.w}, relative MASE ${r.m}`))
    .concat(other.map(r => `${r.n} (${r.p} million parameters): relative WQL ${r.w}, relative MASE ${r.m}`)),
  mix: (draw, w, mx, mv) => [`Weights of ${draw} (Dirichlet with α = 1.5, k = 3): ${w}`,
    `Largest weight: ${mx}, ${mv}; windows of 512 hours, each divided by its mean absolute value`],
  ks: (draw, labels) => [`Kernel compositions of ${draw} (1024 steps, J = 5):`].concat(labels),
  tokens: (B, o) => [`B = ${B} bins on [−15, 15], bin width ${o.w} in scaled units, ${o.wmw} MW at the scale s = ${o.s} MW`,
    `Tokens used: ${o.used} distinct, ids ${o.lo} to ${o.hi}`,
    `Quantisation error: mean ${o.me} MW, largest ${o.mx} MW`,
    `First four hours: load ${o.first} MW, tokens ${o.ids}`],
  playground: (day, o) => [`Chronos-Bolt tiny, ${day}, context of 672 hours: MAE ${o.mae} MW, weekly seasonal naive ${o.maesn} MW, MASE ${o.mase}`,
    `${o.lab}: covers ${o.cov} of the 24 hours (nominal ${o.nom})`,
    `Hour ${o.h}:00: quantiles 0.1, 0.5, 0.9 = ${o.q1}, ${o.q5}, ${o.q9} MW; actual ${o.y} MW`],
  series: list => list.map(r => `${r.n} (${r.unit}): ${r.vals} values, ${r.no} origins, H = ${r.H}, forecast targets from ${r.a} to ${r.b}`),
  serAll: (M, below) => [`Relative ${M}: series on which each pretrained model is below every benchmark of Chapter 2`]
    .concat(below.map(r => `${r.n}: ${r.c} of 7`)),
  serOne: (M, s, list, best, dm, n) => [`${s}, relative ${M}, lowest first: ${list}`,
    `Diebold–Mariano tests on the MASE of ${n} origins against the best benchmark (${best}), HLN correction; negative t: lower error than the benchmark: ${dm}`],
  fan: (day, k, n, list, ets, mase) => [`Origin ${k} of ${n}, forecast day ${day}`,
    `MAE (MW): ${list}; AutoETS ${ets}`, `MASE of this origin: ${mase}`],
  ctx: (s, list, gm, sn) => [`${s}, MASE against the context length:`].concat(list)
    .concat([`Seasonal naive MASE on ${s}: ${sn}`, `Seven series, relative MASE: ${gm}`]),
  b2: (n, agg, diff) => [`${n} data sets of Chronos Benchmark II; geometric means of the scores relative to the published seasonal naive scores:`]
    .concat(agg).concat(diff),
  ett: (H, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, H = ${H}, zero-shot (every stride-th test window, ${o[d].n} windows): ${o[d].fm}`)
    .concat(['ETTh1', 'ETTm2'].map(d => `${d}, H = ${H}, trained (all test windows): ${o[d].ref}; OLS-N on the same subset ${o[d].sub}, on all windows ${o[d].full}`))
    .concat(['ETTh1', 'ETTm2'].map(d => `${d}, H = ${H}, Diebold–Mariano tests against OLS-N (negative t: lower loss than OLS-N): ${o[d].dm}`)),
};
