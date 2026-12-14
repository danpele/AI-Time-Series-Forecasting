// ============================================================
// Chapter 10 quiz bank: Time series foundation models I: pretraining, tokenisation and zero-shot forecasting (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['tsfm-1'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "Zero-shot forecasting",
                "text": "What does zero-shot forecasting with a pretrained model mean?",
                "options": [
                    "The model is retrained on the target series at every origin",
                    "The weights fixed after pretraining are applied to the context of a new series, with no parameter updated on it",
                    "The model forecasts without any context from the target series",
                    "The model is fine-tuned on the training split of the target data"
                ],
                "correctExplanation": "The context is the only input from the target series; the pretrained weights stay fixed.",
                "incorrectExplanation": "Zero-shot means no training on the target: no fine-tuning, no refitting, but the recent history of the series is still read as context."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Chronos scaling",
                "text": "How does Chronos scale a context x_1, ..., x_C before quantisation?",
                "options": [
                    "Subtracts the mean and divides by the standard deviation",
                    "Divides by the maximum absolute value",
                    "Divides by the mean absolute value s = (1/C) sum |x_i|",
                    "Takes logarithms"
                ],
                "correctExplanation": "Mean scaling keeps zero at zero, which suits counts and intermittent demand, and removes the units.",
                "incorrectExplanation": "Chronos uses mean scaling without centring; standardisation is the choice of patch models with instance normalisation."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Chronos vocabulary",
                "text": "How are scaled values turned into tokens in Chronos?",
                "options": [
                    "By a learned codebook of 512 patterns",
                    "By 4094 uniform bins on [-15, 15], plus padding and end-of-sequence tokens",
                    "By rounding to one decimal",
                    "By the sign of the change from the previous value"
                ],
                "correctExplanation": "Uniform quantisation into 4094 bins gives a vocabulary of 4096 with the two special tokens.",
                "incorrectExplanation": "The tokeniser is a fixed uniform grid on [-15, 15], not a learned codebook or a sign code."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Quantisation error",
                "text": "On four weeks of Romanian hourly load (scale s of about 6168 MW), one Chronos bin is about 45 MW wide. What is the largest possible quantisation error of one value?",
                "options": [
                    "About 22.6 MW, half a bin",
                    "About 45 MW, one bin",
                    "About 6168 MW",
                    "Zero, quantisation is exact"
                ],
                "correctExplanation": "A value is replaced by the centre of its bin, so the error is at most half the bin width times the scale; on this context the maximum is 22.6 MW.",
                "incorrectExplanation": "The dequantised value is the bin centre: at most half a bin away from the true value."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Training loss of Chronos",
                "text": "Which loss trains Chronos (the T5-based models)?",
                "options": [
                    "Mean squared error of the point forecast",
                    "Cross-entropy over the bins of the next token",
                    "Negative log-likelihood of a Student t distribution",
                    "The pinball loss of nine quantiles"
                ],
                "correctExplanation": "Forecasting becomes classification over the vocabulary, as in a language model.",
                "incorrectExplanation": "Chronos-T5 is trained like a language model: categorical cross-entropy of the next token."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Chronos-Bolt",
                "text": "What distinguishes Chronos-Bolt from the original Chronos?",
                "options": [
                    "It uses a decoder-only architecture with a Student t head",
                    "It reads patches of 16 values and outputs nine quantiles for 64 steps directly, without sampling",
                    "It needs fine-tuning on every new series",
                    "It uses a larger vocabulary of bins"
                ],
                "correctExplanation": "Patches shorten the input sequence and direct quantile output removes the sampling of token paths.",
                "incorrectExplanation": "Chronos-Bolt keeps the T5 encoder-decoder but replaces single-value tokens and sampling with patches and direct quantiles."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Model calls for a long horizon",
                "text": "Chronos-Bolt predicts 64 steps per call. How many calls does it need for H = 720?",
                "options": [
                    "6",
                    "11",
                    "12",
                    "720"
                ],
                "correctExplanation": "ceil(720 / 64) = 12; after each call the medians are appended to the context.",
                "incorrectExplanation": "Divide the horizon by the native prediction length and round up."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "TimesFM patches",
                "text": "How does TimesFM (Das et al. 2024) organise input and output?",
                "options": [
                    "Input patches of 32 values, output patches of 128 values, a causal decoder-only Transformer",
                    "One token per value, encoder-decoder",
                    "Lags as tokens and a Student t output",
                    "Masked reconstruction of 30% of the patches"
                ],
                "correctExplanation": "Each output patch covers four input patches; every prefix of the context gives a training target.",
                "incorrectExplanation": "TimesFM is decoder-only with input patches of 32 and output patches of 128."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Any-variate attention",
                "text": "What makes the attention of Moirai invariant to the order of the variates?",
                "options": [
                    "Each variate has its own learned embedding",
                    "Two learned scalars added to the score, one for pairs of the same variate and one for different variates",
                    "The variates are sorted by variance",
                    "Attention is computed separately for each variate"
                ],
                "correctExplanation": "The bias depends only on whether two tokens belong to the same variate, so any number and order of variates works.",
                "incorrectExplanation": "A per-variate embedding would depend on the order; Moirai uses one bias for same and one for different variates, with RoPE for time."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Moirai 2.0 licence",
                "text": "Under which licence are the Moirai 2.0 weights released?",
                "options": [
                    "Apache 2.0",
                    "MIT",
                    "CC BY-NC 4.0, research use only",
                    "No licence is stated"
                ],
                "correctExplanation": "The model page states CC BY-NC 4.0: no commercial use.",
                "incorrectExplanation": "Read the model card: Chronos-Bolt and TimesFM 2.5 are Apache 2.0, MOMENT is MIT, Moirai 2.0 is non-commercial."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "TSMixup",
                "text": "What is a TSMixup series?",
                "options": [
                    "A Gaussian-process draw from a random kernel",
                    "A convex combination, with Dirichlet weights, of mean-scaled windows of up to three training series",
                    "The concatenation of two series",
                    "A series with injected outliers"
                ],
                "correctExplanation": "Mixing scaled windows yields new training contexts with familiar patterns.",
                "incorrectExplanation": "TSMixup mixes real series; KernelSynth is the Gaussian-process generator."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "KernelSynth",
                "text": "How does KernelSynth create a synthetic series?",
                "options": [
                    "By resampling blocks of real series",
                    "By drawing a Gaussian process whose kernel is a random sum or product of kernels from a bank",
                    "By fitting ARIMA models to real data",
                    "By adding noise to sine waves of random period"
                ],
                "correctExplanation": "Sums superpose patterns (trend plus season), products modulate them (a variance that grows).",
                "incorrectExplanation": "KernelSynth composes kernels (linear, RBF, periodic, rational quadratic, constant, white noise) and samples from the Gaussian process."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Leakage in pretraining",
                "text": "A model's pretraining corpus contains the ETTh1 training split. Is its score on the ETTh1 test months a zero-shot result?",
                "options": [
                    "Yes, because the test months were not seen",
                    "Not in the strict sense: the series was seen, so its overlap must be stated next to the score",
                    "Yes, if the model is small",
                    "No result on ETT is ever valid"
                ],
                "correctExplanation": "Seeing the series, even before the test period, can help the model; the overlap is part of the result.",
                "incorrectExplanation": "Zero-shot requires a test series absent from the corpus; a seen series turns part of the score into recall."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Overlap of the corpora with the seven series",
                "text": "On the seven series of the chapter, which model declares the most overlap with its pretraining data?",
                "options": [
                    "Chronos-Bolt",
                    "TimesFM 2.5",
                    "Moirai 2.0",
                    "None of the three"
                ],
                "correctExplanation": "Moirai 2.0 trains on the GIFT-Eval train splits and is flagged on fev-bench tasks: ETT, UCI electricity, Jena, M5 and FRED-MD; only the Romanian load and the German price remain unseen.",
                "incorrectExplanation": "Chronos-Bolt declares one (UCI electricity), TimesFM 2.5 two (M5, INDPRO), Moirai 2.0 five of seven."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "WQL",
                "text": "What does the weighted quantile loss (WQL) measure?",
                "options": [
                    "The squared error of the mean forecast",
                    "The pinball losses of nine quantiles, summed and scaled by the sum of |y|, averaged over the levels",
                    "The share of values inside the 80% band",
                    "The error of the median relative to the seasonal naive forecast"
                ],
                "correctExplanation": "WQL approximates the CRPS by quantiles and is scale-free through the division by the level of the series.",
                "incorrectExplanation": "WQL scores the whole set of quantiles; MASE scores the median only and coverage counts hits."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Geometric mean of relative scores",
                "text": "Relative MASE of a model on three series: 0.8, 1.25 and 0.5. Why aggregate with the geometric mean?",
                "options": [
                    "It is always lower than the arithmetic mean",
                    "Gains and losses count symmetrically: the geometric mean of 1/r is 1 over the geometric mean of r",
                    "It ignores the worst series",
                    "It is required by the Diebold-Mariano test"
                ],
                "correctExplanation": "With ratios, a halving and a doubling should cancel; only the geometric mean has that property.",
                "incorrectExplanation": "The arithmetic mean of ratios is not symmetric: the mean of r and the mean of 1/r are not reciprocals."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Seven-series result",
                "text": "Geometric mean of relative MASE over the seven series: TimesFM 2.5 0.664, Moirai 2.0 0.669, Chronos-Bolt base 0.714, combination of ETS, Theta and ARIMA 0.827. What can be concluded?",
                "options": [
                    "The pretrained models have lower errors on average; the per-series tests show where the gap is separated from noise",
                    "The combination is best",
                    "All four are equal",
                    "TimesFM 2.5 is significantly better than Moirai 2.0"
                ],
                "correctExplanation": "The aggregate favours the pretrained models; Diebold-Mariano tests against the best benchmark of each series are significant on 3 to 5 of the 7 series.",
                "incorrectExplanation": "An aggregate does not test differences between two pretrained models; the tests are against the best statistical benchmark, series by series."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Non-significant differences",
                "text": "On ETTh1 OT, Chronos-Bolt base against the combination: HLN t = -1.24, p = 0.219. How should this be read?",
                "options": [
                    "The two forecasts are equally accurate",
                    "Chronos-Bolt is significantly worse",
                    "The difference is not separated from noise by this test on 60 origins",
                    "The test is invalid"
                ],
                "correctExplanation": "Not significant means the test cannot distinguish the difference from sampling variation, not that the errors are equal.",
                "incorrectExplanation": "A large p-value is absence of evidence, not evidence of equality."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Unseen series",
                "text": "Restricted to the series each model did not see, is the lead over the combination still there?",
                "options": [
                    "No, it disappears for every model",
                    "Yes: the ratio to the combination on the unseen series is close to, or below, the ratio on all seven",
                    "Only for TimesFM 2.5",
                    "The question cannot be answered"
                ],
                "correctExplanation": "Ratios to the combination on unseen series: Chronos-Bolt 0.85, TimesFM 2.5 0.79, Moirai 2.0 0.59 (two series only).",
                "incorrectExplanation": "The subsets differ by model, so compare each model with the combination on its own subset."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Context length",
                "text": "What happens to the MASE of the pretrained models on the Romanian load when the context grows from 64 to 2048 hours?",
                "options": [
                    "It rises",
                    "It falls: 64 hours cannot show the weekly cycle",
                    "It stays the same",
                    "It cannot be computed"
                ],
                "correctExplanation": "Chronos-Bolt base: 0.851 with 64 hours and 0.494 with 2048; a context shorter than a week hides the weekly pattern.",
                "incorrectExplanation": "A context of 64 hours is shorter than one week of hourly data."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Browser against Python",
                "text": "The same Chronos-Bolt tiny forecast is run in the TSFM.ai playground and in Python. What does agreement of the quantiles check?",
                "options": [
                    "The accuracy of the model",
                    "The absence of leakage",
                    "That the implementation and the preprocessing give the same quantiles, within numerical tolerance",
                    "The calibration of the band"
                ],
                "correctExplanation": "It is an implementation check; accuracy and calibration need many origins and leakage needs the corpus.",
                "incorrectExplanation": "One forecast in two environments cannot say anything about accuracy, calibration or leakage."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Chronos Benchmark II",
                "text": "Why does Chronos-Bolt reproduce its published Benchmark II scores, while Chronos-T5 does not exactly?",
                "options": [
                    "Chronos-T5 was retrained",
                    "Chronos-Bolt outputs quantiles deterministically; Chronos-T5 samples token paths, so its quantiles depend on the random seed",
                    "The data sets changed",
                    "Chronos-Bolt uses a shorter context"
                ],
                "correctExplanation": "Same weights and same inputs give the same Bolt quantiles; sampled paths vary with the seed.",
                "incorrectExplanation": "The data and weights are fixed; the difference is sampling."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "ETT comparison",
                "text": "On ETTh1 and ETTm2, how do the zero-shot models compare with the best trained models of Chapters 7 to 9?",
                "options": [
                    "They are better at every horizon",
                    "The best trained models keep a lower test MSE in all but one of 16 cells; the zero-shot models need no training on ETT",
                    "They are identical",
                    "Zero-shot models cannot forecast 720 steps"
                ],
                "correctExplanation": "A model trained on the series has its specific information; the one exception, TimesFM 2.5 on ETTh1 at H = 720, is not significant. Zero-shot is a strong default, not a guaranteed winner.",
                "incorrectExplanation": "Training on the target data still pays on ETT; the zero-shot models forecast without it."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Find the error in the AI answer",
                "text": "An AI assistant writes: \"TimesFM 2.5 has the lowest relative MASE on INDPRO (0.453 against 0.530 for AutoETS), which proves its zero-shot transfer to macroeconomic data.\" What is wrong?",
                "options": [
                    "The numbers are wrong",
                    "MASE cannot be used on monthly data",
                    "FRED-MD tasks are flagged as seen by TimesFM 2.5 in the fev-bench files: the win is on a series from its corpus, not evidence of zero-shot transfer",
                    "Nothing: the statement is correct"
                ],
                "correctExplanation": "The numbers are right but the series overlaps with the pretraining data, so the claim does not follow.",
                "incorrectExplanation": "Check the declared overlap before reading a win as transfer."
            }
        }
    ]
};
