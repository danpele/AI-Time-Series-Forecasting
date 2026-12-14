// Readouts of the Chapter 12 interactive page, written by latex/build_interactive_ch12.py.
window.CH12_TEXT = {
  scoresAll: (list, c, n) => [`Relative MASE / relative WQL, geometric mean over the ${n} series (seasonal naive = 1): ${list}`,
    `LLMTime with Qwen3-8B against Chronos-2 with the same history: lower MASE on ${c.better} of ${n} series; DM test at 5%: significantly worse on ${c.sigWorse}, significantly better on ${c.sigBetter}`,
    `Qwen3-8B has a lower MASE than AutoETS on ${c.betterEts} and than the seasonal naive forecast on ${c.betterSn} of ${n} series`],
  scoresOne: (s, list, no, lag, dc, de, dn, mq, mc) => [`${s}, relative MASE / relative WQL (seasonal naive = 1): ${list}`,
    `MASE over ${no} origins: LLMTime with Qwen3-8B ${mq}, Chronos-2 with the same history ${mc}`,
    `DM tests on the origin MASE (${lag} lag${lag === 1 ? '' : 's'} for overlapping windows), Qwen3-8B minus: Chronos-2 ${dc}; AutoETS ${de}; seasonal naive ${dn}`],
  example: (m, o, N, day, med, ml, mc, inb, nctx, ntok) => [`LLMTime with ${m}, Romanian load, origin ${o} of ${N}, ${day}${med ? '; the origin with the median MASE of Qwen3-8B' : ''}`,
    `MASE at this origin: LLMTime median ${ml}, Chronos-2 median with the same history ${mc}`,
    `Realised hours inside the 10%–90% band: ${inb} of 24; context of ${nctx} values written as ${ntok} tokens`],
  size: (set, M, list, c2, ets, b, fac, n, nll, miss) => [`Relative ${M}, ${set}: ${list}; Chronos-2 with the same history ${c2}, AutoETS ${ets}`,
    `Log–log slope of relative ${M} on the number of parameters, ${n} sizes: ${b}, a factor ${fac} per tenfold size`,
    `NLL per value of the 8B model minus NLL of the 1.7B model: ${nll}` + (miss ? `; no 1.7B run for ${miss}` : '')],
  cost: (set, list, rc, r17, M, best, bv) => [`Seconds per forecast, ${set}: ${list}`,
    `LLMTime with Qwen3-8B is ${rc} times slower than Chronos-2 with the same history` + (r17 === null ? '' : ` and ${r17} times slower than Qwen3-1.7B`),
    `Lowest relative ${M}: ${best} ${bv}`],
  ofaPending: (M, H, refs) => [`One Fits All and the ablations: results pending`, `Test ${M} at H = ${H}: ${refs}`],
  ofaMse: (M, H, sd, rows, refs, nd, nb, na, np) => [`Test ${M} at H = ${H}, ${sd}: ` + (rows || 'results pending'), `References: ${refs}`]
    .concat(nd ? [`Horizons with all four networks: ${nd}; an ablation has a lower mean MSE than OFA in ${nb} of ${na} comparisons`] : [])
    .concat(np ? [`Horizons with runs pending: ${np}`] : []),
  ofaCostPending: H => [`One Fits All, H = ${H}: results pending`],
  ofaCost: (H, rows) => [`H = ${H}, parameters and training time:`].concat(rows.map(r => `${r.n}: ${r.all} million parameters, ${r.tr} million trained; ${r.se} seconds per epoch, ${r.ep} epochs on average (${r.k} seed${r.k === 1 ? '' : 's'})`)),
  ctxMae: (per, S, rows) => [`${S} over 24 hours, target days from ${per}:`]
    .concat(rows.map(r => `${r.g}, ${r.n} days: lowest ${r.best} ${r.bv}; Chronos-2 ${r.u} without the flag, ${r.f} with it (DM test ${r.fu}); Qwen3-8B direct ${r.nt} without the text, ${r.tx} with it (${r.tn})`
      + (r.c3t !== null ? `; Chronos-3 ${r.c3u} without the text, ${r.c3t} with it (${r.c3})` : ''))),
  ctxDay: (text, g, ex, list) => [`${text} (${g})${ex ? '; the public holiday with the median gain of the calendar flag' : ''}`,
    `MAE over the 24 hours (MW), lowest first: ${list}`],
  plan: (rows, m, g, nw, list) => rows.map(r => `${r.n}: ${r.acc}; ${r.secs} seconds and ${r.tok} tokens per decision`)
    .concat([`Wrong decisions of the ${m.toLowerCase()}, ${g}: ${nw}`]).concat(list),
  agent: (rules, s, cand, runs) => [`Geometric mean of the test MASE relative to the seasonal naive forecast over the seven series: ${rules}`,
    `${s}, test MASE of the candidates: ${cand}`]
    .concat(runs.map(r => `${r.n}: choice ${r.c}; ${r.nbt} backtest${r.nbt === 1 ? '' : 's'}` + (r.bt ? ` (validation MASE: ${r.bt})` : '') + `; ${r.secs} seconds, ${r.tok} tokens`)),
};
