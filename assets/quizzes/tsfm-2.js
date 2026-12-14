// ============================================================
// Chapter 11 quiz bank: Time series foundation models II: the 2026 generation (multivariate, covariates, scaling, fine-tuning) (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['tsfm-2'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "Known-future covariates",
                "text": "Which of these is a known-future covariate for a day-ahead load forecast issued at midnight?",
                "options": [
                    "The load measured tomorrow at noon",
                    "The public holiday calendar of tomorrow",
                    "The temperature measured tomorrow",
                    "The forecast error of yesterday"
                ],
                "correctExplanation": "The calendar is known years ahead, so it can enter the forecast over the whole horizon.",
                "incorrectExplanation": "A known-future covariate must be known at the issue time for every hour of the horizon; tomorrow's measurements are not."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The day-ahead price as a covariate",
                "text": "Why can the Romanian day-ahead price of day D be used as a covariate for a load forecast of day D issued at midnight before D?",
                "options": [
                    "Because prices and loads are perfectly correlated",
                    "Because the price is published one week ahead",
                    "Because the day-ahead auction clears at noon of day D-1, before the issue time",
                    "It cannot: it is a leak"
                ],
                "correctExplanation": "The auction result for every hour of day D is public at noon of D-1, so it is part of the information set at midnight.",
                "incorrectExplanation": "Check the timing: the day-ahead market clears on the day before delivery, before the forecast is issued."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Realised temperature",
                "text": "The lecture uses ERA5 temperature over the horizon as a covariate. How should the resulting gain be read?",
                "options": [
                    "As an upper bound: a real forecast would use a weather forecast with its own error",
                    "As the exact gain a utility would obtain",
                    "As a lower bound: weather forecasts are better than reanalysis",
                    "As a leak that invalidates every result of the case"
                ],
                "correctExplanation": "Reanalysis temperature is known only after the fact; with a day-ahead weather forecast the gain can only be smaller or equal.",
                "incorrectExplanation": "Realised weather is perfect information about the covariate; it measures the value of that information, an upper bound."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Group attention",
                "text": "In the group attention of Chronos-2, what does the mask M_ij = minus infinity achieve?",
                "options": [
                    "It removes the time dimension from attention",
                    "It forces equal weights on all series",
                    "It lets the model ignore the target series",
                    "It stops series of different groups from attending to each other"
                ],
                "correctExplanation": "Series i and j interact only when they belong to the same group: a target with its covariates or related targets.",
                "incorrectExplanation": "An infinite negative score gives a zero softmax weight: the masked pairs exchange no information."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Time and variate attention",
                "text": "A group of V series is cut into P patches. Why alternate time attention and variate attention instead of full attention over all V x P tokens?",
                "options": [
                    "Full attention cannot use covariates",
                    "The cost falls from O(V^2 P^2) to O(V P^2 + P V^2)",
                    "Alternating layers need no positional encoding",
                    "Variate attention replaces the quantile head"
                ],
                "correctExplanation": "Each layer attends along one axis only, which is much cheaper for long contexts and many series.",
                "incorrectExplanation": "The reason is computational: attention is quadratic in the number of tokens it compares."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Non-crossing quantiles",
                "text": "How does Chronos-3 guarantee that its 103 quantiles never cross?",
                "options": [
                    "It sorts the quantiles after the forward pass",
                    "It trains 103 separate models",
                    "Each quantile is the previous one plus a positive softplus increment",
                    "It forecasts only the median and adds a Gaussian band"
                ],
                "correctExplanation": "q_k = q_(k-1) + softplus(b_k) with softplus > 0, so the order holds by construction.",
                "incorrectExplanation": "The monotone order is built into the output layer through positive increments."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "The quantile of a sum",
                "text": "Why does Chronos-3 offer an aggregation head for the sum or the maximum over the horizon?",
                "options": [
                    "The quantile of a sum or a maximum is not, in general, the sum or maximum of the hourly quantiles",
                    "Summing hourly quantiles is too slow",
                    "The hourly quantiles are not available",
                    "Aggregates are needed only for the median"
                ],
                "correctExplanation": "Quantiles are not additive; the distribution of the aggregate depends on the dependence across hours.",
                "incorrectExplanation": "Adding or maximising marginal quantiles ignores the joint distribution of the hours."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Covariate support",
                "text": "On the Romanian load, TiRex-2 with temperature, price and holiday had MASE 0.521 against 0.504 without. What does this show?",
                "options": [
                    "TiRex-2 cannot read covariates",
                    "The covariates were wrong",
                    "Recurrent models never benefit from covariates",
                    "An interface that accepts covariates does not guarantee the network uses them well on given data"
                ],
                "correctExplanation": "The difference is not significant; covariate use must be tested model by model on the data at hand.",
                "incorrectExplanation": "The same covariates helped Chronos-2, Chronos-3 and TimesFM-3: the result is about this model on this series."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Comparison with the operator forecast",
                "text": "Chronos-3 base with covariates reached MASE 0.320 and the TSO day-ahead forecast 0.302, with a DM p-value of 0.48. What is the right conclusion?",
                "options": [
                    "The operator forecast is significantly better",
                    "No significant difference, and the model used realised rather than forecast temperature",
                    "Chronos-3 base beats the operator",
                    "MASE cannot compare the two forecasts"
                ],
                "correctExplanation": "The test cannot separate the two, and the comparison favours the model, which saw realised weather.",
                "incorrectExplanation": "Read the p-value and the information set together: no evidence of a difference, and an unfair advantage for the model."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The LEAR benchmark",
                "text": "What is LEAR in the benchmark of Lago et al. (2021)?",
                "options": [
                    "A deep neural network ensemble",
                    "A seasonal naive rule",
                    "24 Lasso regressions, one per hour, on asinh-transformed prices, averaged over four calibration windows",
                    "A gradient-boosted tree model"
                ],
                "correctExplanation": "Lasso Estimated AutoRegressive: price lags, covariates and weekday dummies, penalty chosen by an information criterion.",
                "incorrectExplanation": "LEAR is a regularised linear model, estimated separately for each hour of the day."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Multivariate DM test",
                "text": "In the price benchmark, the DM test is applied to the daily sums of absolute errors over 24 hours. Why?",
                "options": [
                    "It tests the 24-hour forecast vector as one, avoiding 24 separate tests",
                    "Hourly errors cannot be computed",
                    "It removes the need for a loss function",
                    "It makes the test one-sided"
                ],
                "correctExplanation": "One loss per day turns the 24 hourly forecasts into one series of daily differences.",
                "incorrectExplanation": "The aggregation is over the 24 hours of one forecast day; the question is which model is better for the whole day."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Prices of France and Belgium",
                "text": "In 2016, what was the mean absolute error of LEAR and of Chronos-3 base with both prices as one target, in EUR/MWh?",
                "options": [
                    "3.87 and 4.58",
                    "6.47 and 4.58",
                    "4.98 and 3.87",
                    "4.58 and 3.87"
                ],
                "correctExplanation": "Chronos-3 base joint was about 16% below LEAR; TimesFM 2.5 with the price alone reached 4.98.",
                "incorrectExplanation": "6.47 is the naive rule, 4.98 the univariate TimesFM 2.5; LEAR stands at 4.58."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Chinchilla scaling",
                "text": "In L(N, D) = E + A/N^alpha + B/D^beta, what does E stand for?",
                "options": [
                    "The number of experts",
                    "The irreducible loss, not removed by more parameters or data",
                    "The learning rate",
                    "The energy cost of training"
                ],
                "correctExplanation": "As N and D grow, the loss approaches E, the noise that no model can remove.",
                "incorrectExplanation": "The two power-law terms vanish with size and data; E is the floor that remains."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Mixture of experts",
                "text": "Timer-S1 has 8.3 billion parameters and about 0.75 billion active per token. Which statement is right?",
                "options": [
                    "Each token runs through all 8.3 billion parameters",
                    "It needs memory for 0.75 billion parameters only",
                    "Its compute per token is close to that of a 0.75 billion dense model, its memory to that of 8.3 billion",
                    "Its accuracy equals that of a 0.75 billion dense model"
                ],
                "correctExplanation": "The router sends each token to a few experts: compute follows the active parameters, memory the total.",
                "incorrectExplanation": "All experts must be stored, but only the selected ones run for each token."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Interpretation of a slope",
                "text": "A log-log fit of relative WQL on parameters has slope b = -0.05. By how much does WQL change for a model ten times larger?",
                "options": [
                    "It is multiplied by 10^(-0.05), about 0.89",
                    "It falls by 50%",
                    "It falls by 5 units",
                    "It does not change"
                ],
                "correctExplanation": "L(10N)/L(N) = 10^b: an 11% lower loss per tenfold increase.",
                "incorrectExplanation": "On log-log axes the slope is an elasticity: apply it as a power of ten."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Scaling on fev-bench",
                "text": "On fev-bench, Toto 2.0 1B and Toto 2.0 2.5B reach almost the same skill. What does this suggest?",
                "options": [
                    "The larger model was trained on less data",
                    "fev-bench cannot measure scaling",
                    "Toto 2.0 has no scaling at all",
                    "The gain from size flattens at the top of this family"
                ],
                "correctExplanation": "Skill rises from 4M to 313M, then barely moves: diminishing returns to size.",
                "incorrectExplanation": "Look at the whole family: the curve rises, then flattens."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Memory of the weights",
                "text": "About how much memory do the weights of a model with 1 billion parameters need in 32-bit floats?",
                "options": [
                    "1 GB",
                    "4 GB",
                    "32 GB",
                    "250 MB"
                ],
                "correctExplanation": "Memory is roughly parameters times bytes per parameter: 1e9 x 4 bytes.",
                "incorrectExplanation": "A 32-bit float takes 4 bytes; multiply by the number of parameters."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Inference times on fev-bench",
                "text": "Why does the lecture time all models on one laptop instead of using the fev-bench inference times?",
                "options": [
                    "fev-bench does not report times",
                    "The laptop is faster than any accelerator",
                    "Each fev-bench submitter ran on its own hardware, so the times are not comparable",
                    "Times do not matter for forecasting"
                ],
                "correctExplanation": "A cost comparison needs the same machine, threads and batch size for every model.",
                "incorrectExplanation": "The fev-bench times are an order of magnitude only: hardware differs across submissions."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "TabPFN-TS",
                "text": "How does TabPFN-TS turn a forecast into a tabular problem?",
                "options": [
                    "Each time step is a row with a running index, calendar and seasonal sine-cosine features and covariates; the horizon rows are predicted",
                    "It tokenises values into bins like Chronos",
                    "It fits an ARIMA model and feeds the residuals to TabPFN",
                    "It forecasts only one step ahead and iterates"
                ],
                "correctExplanation": "The time structure lives in the features; TabPFN predicts the distribution of y on the horizon rows in one pass.",
                "incorrectExplanation": "TabPFN-TS is a regression on time features: rows have no order for the network."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "LoRA parameters",
                "text": "LoRA adapts a 768 x 768 matrix with rank r = 8. How many parameters are trained for it?",
                "options": [
                    "589,824",
                    "64",
                    "6,144",
                    "12,288"
                ],
                "correctExplanation": "B is 768 x 8 and A is 8 x 768: 2 x 768 x 8 = 12,288, about 2.1% of the full matrix.",
                "incorrectExplanation": "Count both factors of the update W0 + BA."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "In-context fine-tuning",
                "text": "What distinguishes in-context fine-tuning (Das et al. 2024) from LoRA?",
                "options": [
                    "It trains more parameters than full fine-tuning",
                    "The adaptation comes from related examples placed in the input; the user updates no weights",
                    "It works only for language models",
                    "It replaces the context by a fixed prompt"
                ],
                "correctExplanation": "The model is trained to use extra series in its context; at use time, the user only changes the input.",
                "incorrectExplanation": "LoRA changes weights; in-context fine-tuning changes the input."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Revenue caps",
                "text": "The Timestral weights carry a Modified MIT licence with a revenue cap. Which use is allowed?",
                "options": [
                    "Any commercial use without condition",
                    "No commercial use at all",
                    "Commercial use by a company below the revenue threshold of the licence",
                    "Only use inside Mistral AI"
                ],
                "correctExplanation": "Use is permitted except for companies above the stated revenue, which need another licence.",
                "incorrectExplanation": "A revenue cap is neither fully permissive nor non-commercial: it depends on the user."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Cross learning",
                "text": "A rolling evaluation batches all 73 origins into one call of Chronos-3 with the library default cross_learning=True. What goes wrong?",
                "options": [
                    "Later origins share information with earlier ones, including their target values: a leak",
                    "Nothing, batching only speeds up inference",
                    "The quantiles cross",
                    "The covariates are dropped"
                ],
                "correctExplanation": "With cross learning, the series of a batch attend to each other; switch it off for a rolling evaluation.",
                "incorrectExplanation": "The default lets every series of the batch see the others, so a forecast can read the future of another origin."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer",
                "text": "An AI assistant writes: \"The fev-bench metadata flags TiRex and Timestral as not for commercial use, so no company may deploy them.\" What is wrong?",
                "options": [
                    "Nothing: the statement is correct",
                    "fev-bench does not list TiRex",
                    "Both models are Apache 2.0",
                    "Their licences allow commercial use below a revenue threshold; a yes/no flag loses that condition"
                ],
                "correctExplanation": "Read the LICENSE file of the revision: TiRex (NXAI community licence) and Timestral (Modified MIT) are revenue-capped.",
                "incorrectExplanation": "A catalogue flag is an index, not the licence; check the text on the model page."
            }
        }
    ]
};
