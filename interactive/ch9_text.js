// Readouts of the Chapter 9 interactive page, written by latex/build_interactive_ch9.py.
window.CH9_TEXT = {
  ettData: (c, name, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, ${c} (${name}): mean ${o[d].tr} (training), ${o[d].va} (validation), ${o[d].te} (test); test mean in training standard deviations ${o[d].z}`)
    .concat([`Splits: ETTh1 ${o.ETTh1.ntr}, ${o.ETTh1.nva} and ${o.ETTh1.nte} hours; ETTm2 ${o.ETTm2.ntr}, ${o.ETTm2.nva} and ${o.ETTm2.nte} quarter-hours`,
             `Training to ${o.ETTh1.et}, validation to ${o.ETTh1.ev}, test to ${o.ETTh1.last}`]),
  debate: (mt, seed, R) => [`ETTm2, test ${mt}, DLinear ${seed} (L = 336), Autoformer of Chapter 8 (L = 96)`]
    .concat(R.map(r => `H = ${r.h}: DLinear ${r.dl} (Table 2: ${r.pdl}), Autoformer ${r.af}, Repeat ${r.rep}; DLinear lower by ${r.gain}%`)),
  lin: (mt, k, o) => o.rows.map(r => `${r.m}, test ${mt}, mean of ${k} seed${k > 1 ? 's' : ''}: ${r.v}; Table 2: ${r.p}`)
    .concat([`Table 2 inside the range of the seeds: ${o.inside} of ${o.n} cells` + (k === 1 ? ' (one seed: the range is a point)' : ''),
             `Widest range: ${o.wide[0]} on ${o.wide[1]} at H = ${o.wide[2]}, ${o.wr} (from ${o.wmin} to ${o.wmax})`]),
  decomp: (when, o) => [`ETTh1, oil temperature, forecast origin ${when}, L = 336, H = 96`,
    `Range of the trend over the window ${o.tr}, standard deviation of the remainder ${o.rsd} (standardised units)`,
    `Mean of the trend part of the forecast ${o.pt}, standard deviation of the remainder part ${o.ps}`,
    `MAE of this forecast ${o.mae} standard deviations`],
  weights: (h, o) => [`Forecast step h = ${h}: row sums W_s ${o.rs}, W_t ${o.rt}; largest remainder weights at input steps ${o.top}`,
    `Mean same-hour weight one day back (h = 1 to 24): ${o.same}`,
    `Mean row sum over all steps: W_t ${o.ts}, W_s ${o.ss}`],
  ols: (mt, seed, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, test ${mt}: ` + o[d].map(r => `H = ${r.h} OLS ${r.ols}, OLS-N ${r.olsn}, best trained ${r.best} ${r.bv}`).join('; '))
    .concat([`Trained models: ${seed}; OLS-N at or below the best trained linear model in ${['ETTh1', 'ETTm2'].reduce((s, d) => s + o[d].filter(r => r.win).length, 0)} of 8 cells`]),
  revin: (seed, o) => ['ETTh1', 'ETTm2'].map(d => `${d} (${seed}): ` + o[d].map(r => `H = ${r.h} Linear ${r.l}, NLinear ${r.n}, RLinear ${r.r} (${r.g}% below Linear)`).join('; ')),
  tsm: (seed, nr, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, TSMixer ${seed}: ` + o[d].map(r => `H = ${r.h} ${r.v} (Table 3: ${r.p}; seeds ${r.lo} to ${r.hi})` + (nr ? `, without RevIN ${r.nr}` : '')).join('; ')),
  fft: (a, b, o) => [`ETTh1, seven channels standardised, window ${a} to ${b}`,
    `Top 5 frequencies (cycles per 96 hours): ${o.f}; periods ${o.per} hours; amplitudes ${o.amp}`,
    `Fold of the oil temperature at the first period: ${o.rows} rows of ${o.p} columns`],
  tnet: (b, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, TimesNet with test batch ${b}: ` + o[d].map(r => `H = ${r.h} ${r.v} (Table 13: ${r.p})`).join('; '))
    .concat(['ETTh1', 'ETTm2'].map(d => `${d}, batch 1 against 32: ` + o[d].map(r => `${r.b1} / ${r.b32}`).join(', ') + `; DLinear L = 96 (Table 13): ` + o[d].map(r => r.d96).join(', ') + `; DLinear L = 336: ` + o[d].map(r => r.d336).join(', '))),
  look: (L, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, L = ${L}: ` + o[d].map(r => `${r.m} H = ${r.h} ${r.v} (lowest ${r.bv} at L = ${r.best})`).join('; ')),
  drop: (h, B, o) => [`ETTh1, H = ${h}: ${o.N} test windows; with B = ${B} the last ${o.drop} (${o.share}%) are dropped`,
    `Test MSE, every window → last batch dropped: ${o.rows}`,
    `Ranking with every window: ${o.ordA}; with B = ${B}: ${o.ordB}; ${o.flips} of ${o.pairs} pairs change order`],
  weather: (v, o) => [`${v}: ${o.codes} codes of −9999, ${o.ct} of them in the training split (70% of the rows)`,
    `Training standard deviation ${o.sdR} with the codes, ${o.sdC} with the codes interpolated (${o.ratio} times larger)`,
    `Least squares, H = 96, test MSE of ${v}: ${o.oR} with the codes, ${o.oC} interpolated`,
    `All 21 variables, H = 96: DLinear ${o.dR} with the codes, ${o.dC} interpolated (Table 2: ${o.pub}); least squares ${o.olR} and ${o.olC}`],
  seeds: (k, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, ${k} seed${k > 1 ? 's' : ''}: ` + o[d].map(r => `H = ${r.h} DLinear range ${r.dr}, NLinear range ${r.nr}, DLinear lower in ${r.w} of ${r.n}`).join('; ')),
  all: (mt, H, o) => ['ETTh1', 'ETTm2'].map(d => `${d}, H = ${H}, test ${mt}: ${o[d].list}; lowest: ${o[d].best}`)
    .concat(['ETTh1', 'ETTm2'].map(d => `${d}, H = ${H}, Diebold–Mariano tests against OLS-N (window MSE, HAC with H − 1 lags, HLN correction; negative t: smaller loss than OLS-N): ${o[d].dm}`)),
  example: (c, name, when, list) => [`ETTm2, ${c} (${name}), forecast origin ${when}, H = 336 quarter-hours (3.5 days)`,
    `MAE over this window: ${list}${c === 'OT' ? ' degrees' : ''}`],
};
