// ============================================================
// Chapter 9 quiz bank: Simple beats complex? Linear and mixer models and the long-horizon benchmark debate (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['linear-debate'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "The linear forecaster",
                "text": "Linear of Zeng et al. (2023) forecasts H steps of one channel from its last L values. Which statement describes it?",
                "options": [
                    "A separate weight matrix for every channel, fitted jointly",
                    "One map y = W x + b with W of size H x L, shared by all channels",
                    "A recurrent network with a linear output layer",
                    "A seasonal naive forecast with learned seasonal period"
                ],
                "correctExplanation": "Linear is a single affine map from the window to the horizon; the same W and b serve every channel, which is channel independence.",
                "incorrectExplanation": "There is no hidden layer and no recurrence: one H x L matrix plus a bias, applied to each channel's window separately with shared weights."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "NLinear",
                "text": "What does NLinear do with the last value x_L of the window?",
                "options": [
                    "Drops it from the input",
                    "Uses it as the seasonal period",
                    "Subtracts it from the window before the linear map and adds it back to the forecast",
                    "Replaces the bias by it"
                ],
                "correctExplanation": "NLinear maps x - x_L 1 to the forecast and adds x_L back, so the model sees only changes relative to the last value and the forecast follows the level of the window.",
                "incorrectExplanation": "The last value is removed and restored: the forecast moves with the level of the window, which protects against a level shift between training and test."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "DLinear decomposition",
                "text": "How does DLinear split the input window?",
                "options": [
                    "Into a moving-average trend (kernel 25, ends padded by repetition) and the remainder, each mapped by its own linear layer",
                    "Into Fourier components of the top five frequencies",
                    "Into patches of 16 steps with stride 8",
                    "Into the channels with the highest and lowest variance"
                ],
                "correctExplanation": "The trend is a centred moving average of 25 steps; the remainder is the window minus the trend; two linear maps W_s and W_t are summed.",
                "incorrectExplanation": "DLinear uses the series decomposition of Autoformer: moving-average trend plus remainder, one linear map each."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "The linear models as one function class",
                "text": "Why can DLinear not represent a forecast that Linear cannot?",
                "options": [
                    "Because DLinear has fewer parameters",
                    "Because the moving average discards the last value",
                    "Because both are trained with Adam",
                    "Because W_s (I - M) x + W_t M x equals (W_s + (W_t - W_s) M) x, one linear map of the window"
                ],
                "correctExplanation": "The moving average is a linear operator M, so DLinear is the linear map W_s + (W_t - W_s) M of the window; the two models span the same affine maps (Toner and Darlow 2024).",
                "incorrectExplanation": "The decomposition is linear: summing two linear maps of linear transforms of x gives one linear map of x."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Least squares in closed form",
                "text": "The training MSE of an affine map of the window, pooled over windows and channels, is minimised by",
                "options": [
                    "Adam with early stopping only",
                    "The normal equations: [A, b]^T = (X^T X)^{-1} X^T Y",
                    "A grid search over the learning rate",
                    "The seasonal naive forecast"
                ],
                "correctExplanation": "The loss is convex and quadratic in (A, b); its unique minimiser solves the normal equations, one (L+1) x (L+1) solve per horizon.",
                "incorrectExplanation": "A linear model with squared loss has a closed-form solution; gradient training approximates it and depends on the seed and the stopping rule."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "OLS against OLS-N",
                "text": "On ETTm2 at H = 720 plain least squares has a test MSE of 0.458 and least squares on windows minus their last value (OLS-N) 0.367. What explains the gap?",
                "options": [
                    "OLS-N has more parameters",
                    "OLS overfits because it has no intercept",
                    "OLS builds the training level into its intercept; the test months sit far below it, and OLS-N removes the level of each window",
                    "OLS-N uses the test data for scaling"
                ],
                "correctExplanation": "Removing the last value makes the forecast follow the level of the window, which matters when the test period is much colder than the training year.",
                "incorrectExplanation": "Both have the same number of parameters and an intercept; the difference is the normalisation of the window under a level shift."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "RevIN",
                "text": "Reversible instance normalisation (RevIN) standardises each input window with",
                "options": [
                    "The mean and standard deviation of that window, and maps the output back with the same moments",
                    "The mean and standard deviation of the training split",
                    "The mean and standard deviation of the test split",
                    "The moments of the target window"
                ],
                "correctExplanation": "RevIN uses only the observed window, known at the forecast origin, then denormalises the forecast with the same moments and learned affine parameters.",
                "incorrectExplanation": "The training-split moments are the global standardisation; test-split or target moments would leak information from the future."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "RevIN and leakage",
                "text": "The ETT test months are colder than the training year. Does RevIN use information from the test period it should not?",
                "options": [
                    "Yes: it uses the mean of the test split",
                    "Yes: it uses the target window",
                    "Yes: the learned scale gamma is fitted on test data",
                    "No: it uses the moments of the input window only, which are known at the origin"
                ],
                "correctExplanation": "The window before the origin is observed when the forecast is made; using its mean and deviation is legitimate.",
                "incorrectExplanation": "A leak would require moments of the test split or of the target window, for example a scaler fitted on the whole series."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "TSMixer: time mixing",
                "text": "In a TSMixer block, the time-mixing layer",
                "options": [
                    "Mixes the channels at each time step",
                    "Applies one map across the L time steps, shared by the channels, inside a residual block",
                    "Computes attention between patches",
                    "Selects the top-k periods by FFT"
                ],
                "correctExplanation": "Time mixing is a dense layer of size L x L applied along time to every channel with shared weights; feature mixing is the MLP across channels.",
                "incorrectExplanation": "The roles are split: time mixing works along the steps, feature mixing across the channels; there is no attention or FFT."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "TSMixer: channel interaction",
                "text": "Which component of TSMixer lets the channels interact?",
                "options": [
                    "The temporal projection head",
                    "RevIN",
                    "The feature-mixing MLP across the C channels",
                    "Batch normalisation"
                ],
                "correctExplanation": "Only the feature-mixing MLP combines different channels; time mixing and the head are shared across channels and act on each separately.",
                "incorrectExplanation": "RevIN and batch normalisation act cell by cell or window by window; the head maps L steps to H steps per channel."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "TimesNet periods",
                "text": "TimesNet picks periods from the FFT amplitudes. With T = 192 steps and top frequencies f = 4 and f = 1, the periods are",
                "options": [
                    "48 and 192",
                    "4 and 1",
                    "96 and 24",
                    "192 and 48 rows"
                ],
                "correctExplanation": "p_i = floor(T / f_i): 192/4 = 48 and 192/1 = 192, so the sequence is folded into 4 rows of 48 and 1 row of 192.",
                "incorrectExplanation": "A frequency counts cycles in the sequence; the period is the length T divided by it."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Dependence of TimesNet on the test batch",
                "text": "Why can the test MSE of TimesNet change with the test batch size?",
                "options": [
                    "Because batch normalisation uses test statistics",
                    "Because dropout stays active at test time",
                    "Because RevIN uses the batch mean",
                    "Because the top-k periods are chosen from the amplitudes averaged over all windows of the batch"
                ],
                "correctExplanation": "The periods, and with them the 2D folds, are selected per batch, so the forecast of one window depends on the other windows in its batch.",
                "incorrectExplanation": "TimesNet uses layer normalisation and per-window stationarisation; the batch dependence comes from the FFT period selection."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "The drop-last bug",
                "text": "A sequential test loader with batch size B and drop_last=True scores how many of N test windows?",
                "options": [
                    "N - B",
                    "B floor(N / B): the last N mod B windows are dropped",
                    "A random subset of N - B windows",
                    "All N windows"
                ],
                "correctExplanation": "The last incomplete batch is discarded; with N = 2,545 windows (ETTh1, H = 336) and B = 512, 497 windows are lost.",
                "incorrectExplanation": "drop_last discards the trailing incomplete batch, and in a sequential loader those are the last windows in time, not a random subset."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Windows dropped by drop-last",
                "text": "On ETTh1 at H = 336, why does dropping the last batch tend to lower the reported MSE?",
                "options": [
                    "Because the dropped windows are chosen at random",
                    "Because the first windows of the test split are the hardest",
                    "Because the dropped windows are the last in time, which fall in the coldest weeks, far from the training level",
                    "Because it removes the windows with missing values"
                ],
                "correctExplanation": "The ETT test split ends in winter, the period furthest from the training level; dropping the trailing windows removes some of the hardest cases.",
                "incorrectExplanation": "The windows removed are the final ones of the test split, not random ones, so the effect depends on what happens at the end of the test period."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Discovery of the drop-last bug",
                "text": "Which benchmark study documented the drop-last trick in the test phase of several forecasting codes?",
                "options": [
                    "TFB, Qiu et al. (2024), Proceedings of the VLDB Endowment",
                    "Zeng et al. (2023)",
                    "The M4 competition",
                    "Chen et al. (2023), TSMixer"
                ],
                "correctExplanation": "Table 2 of Qiu et al. (2024) shows the test MSE of PatchTST, DLinear and FEDformer on ETTh2 falling as the batch size grows.",
                "incorrectExplanation": "The TFB benchmark paper reported it; the LTSF-Linear code itself changed its test loader on 15 March 2023."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "The look-back of a baseline",
                "text": "Table 13 of Wu et al. (2023) shows TimesNet ahead of DLinear on ETTm2 at H = 720 (0.408 against 0.554). What must be checked first?",
                "options": [
                    "The number of parameters of TimesNet",
                    "Whether TimesNet uses RevIN",
                    "The learning rate of TimesNet",
                    "The look-back window: the table runs DLinear at L = 96, while Zeng et al. use L = 336"
                ],
                "correctExplanation": "With L = 336 DLinear reaches about 0.40 on ETTm2 at 720 on the same windows; the ranking in the table depends on the window given to the baseline.",
                "incorrectExplanation": "Rankings across rows with different look-back windows compare windows as much as models."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Sentinel codes in Weather",
                "text": "The Weather benchmark file keeps -9999 codes for missing values (one in wind speed, 50 in CO2). What happens to the standardised scores?",
                "options": [
                    "They are unaffected, because standardisation is robust",
                    "The codes inflate the training standard deviation, so the standardised errors of those variables shrink and the overall MSE is lower",
                    "The codes make the MSE much larger",
                    "The codes are removed by the data loader"
                ],
                "correctExplanation": "One -9999 value multiplies the training deviation of wind speed by about 30; its errors are divided by that deviation, so the variable contributes almost nothing to the MSE.",
                "incorrectExplanation": "The loaders standardise with the training mean and deviation; extreme codes inflate the deviation and flatter the score."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Seeds",
                "text": "DLinear on ETTh1 at H = 720 gives test MSEs from about 0.47 to 0.56 over five seeds. What follows for a published single-run table?",
                "options": [
                    "The published value is wrong",
                    "Seeds do not matter for linear models",
                    "A single run is one draw; differences between models of a few hundredths can be seed noise",
                    "Only the best seed should be reported"
                ],
                "correctExplanation": "Report the mean and range over seeds and test the differences; NLinear, by contrast, varies by a few thousandths.",
                "incorrectExplanation": "A linear model trained by Adam with early stopping still depends on the seed; the closed-form solution does not."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Diebold-Mariano on overlapping windows",
                "text": "Why does the DM test of two forecasters on rolling test windows use a HAC variance with H - 1 lags?",
                "options": [
                    "Consecutive windows share H - 1 targets, so the window losses are autocorrelated",
                    "Because the loss is squared",
                    "Because there are H channels",
                    "To correct for the number of models"
                ],
                "correctExplanation": "Overlapping windows make the loss differentials serially dependent up to lag H - 1; the HAC estimator accounts for it, and HLN corrects the small-sample size.",
                "incorrectExplanation": "The lags reflect the overlap of the windows, not the loss function, the channels or multiple testing."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Non-significant differences",
                "text": "DLinear minus OLS-N on ETTm2 at H = 720 gives p = 0.06 in a DM test. The correct reading is",
                "options": [
                    "DLinear and OLS-N are equally accurate",
                    "DLinear is better",
                    "The test is invalid",
                    "The difference is not separated from noise by this test at the 5% level"
                ],
                "correctExplanation": "Failing to reject means the evidence is insufficient; it never establishes equality.",
                "incorrectExplanation": "A p-value above 0.05 does not show equal accuracy, and the sign of the mean differential (here DLinear worse) is not tested away."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Direct multi-step",
                "text": "The models of this chapter produce all H steps in one pass. This strategy is called",
                "options": [
                    "Iterated multi-step (IMS)",
                    "Direct multi-step (DMS)",
                    "Recursive filtering",
                    "Teacher forcing"
                ],
                "correctExplanation": "DMS forecasts the whole horizon from the window at once; IMS feeds one-step forecasts back as inputs, and errors accumulate.",
                "incorrectExplanation": "In IMS forecasts are fed back; in DMS no forecast is an input, which is what Linear, TSMixer and TimesNet do."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "A fair comparison",
                "text": "Which design choice is required for a fair comparison of TSMixer and OLS-N?",
                "options": [
                    "Use the published table of each paper",
                    "Use the look-back that gives TSMixer its best test score",
                    "Choose each model's look-back on the validation split, score every test window, and test the differences",
                    "Report the best of the seeds"
                ],
                "correctExplanation": "Selection on validation, every window scored with batch-independent forecasts, seeds and DM tests with a correction for several cells.",
                "incorrectExplanation": "Choosing anything on the test split, or picking the best seed, biases the comparison toward the model with more choices."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Parameters of DLinear",
                "text": "How many weights and biases does DLinear have for L = 336 and H = 96 with channel-shared weights?",
                "options": [
                    "64,704 = 2 (336 x 96 + 96)",
                    "32,352 = 336 x 96 + 96",
                    "7 x 64,704",
                    "336 + 96"
                ],
                "correctExplanation": "Two linear maps (remainder and trend), each 336 x 96 weights plus 96 biases, shared by the seven channels.",
                "incorrectExplanation": "One map has L H + H parameters; DLinear has two; sharing across channels means no factor of 7."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer",
                "text": "An AI assistant writes: \"Least squares needs several seeds because, like DLinear, its solution depends on the random initialisation.\" What is wrong?",
                "options": [
                    "Least squares cannot be used for multi-step forecasts",
                    "Least squares needs more seeds than DLinear",
                    "Nothing: the statement is correct",
                    "Least squares has a unique minimiser found by one linear solve; there is no initialisation and no seed"
                ],
                "correctExplanation": "The normal equations give the global optimum of the convex training loss directly; only gradient-trained models depend on the seed.",
                "incorrectExplanation": "No random initialisation enters a closed-form solution; the seed spread belongs to Adam with early stopping, not to the estimator."
            }
        }
    ]
};
