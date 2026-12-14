// ============================================================
// Chapter 3 quiz bank: Machine learning for forecasting: global models, features and gradient boosting (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['ml-global'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 2,
            "en": {
                "title": "LightGBM strategies on the load",
                "text": "On the Romanian load, with forecasts issued at 12:00 of the previous day over 681 days (1 January 2025 to 12 November 2026), which ordering of the MAE is correct?",
                "options": [
                    "Direct 272 MW, pooled direct 287 MW, recursive 295 MW, linear MIMO 312 MW",
                    "Linear MIMO 312 MW is below every LightGBM strategy",
                    "Recursive 272 MW, pooled direct 287 MW, direct 295 MW, linear MIMO 312 MW, seasonal naive 414 MW",
                    "Pooled direct 272 MW, recursive 287 MW, seasonal naive 295 MW, linear MIMO 312 MW"
                ],
                "correctExplanation": "Every LightGBM strategy beats the linear models of Chapter 1. The recursive model is the most accurate, 12.8% below the linear MIMO (272 against 312 MW); the seasonal naive with lag 168 has MAE 414 MW.",
                "incorrectExplanation": "The recursive model, not the direct one, has the lowest MAE. The linear MIMO is behind all three LightGBM strategies. The seasonal naive is the weakest model, with 414 MW."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Advantage of the recursive model on the load",
                "text": "Recursive forecasts feed their own errors back into later inputs, yet on the load the recursive LightGBM has the lowest MAE. Which explanation does the chapter give?",
                "options": [
                    "Most of its inputs are observed (the week-earlier lag y(T-168) always is), it is trained on every hour of the window, and the calendar features of each target hour enter every step",
                    "Recursive forecasts never accumulate errors when trees are used",
                    "The recursive model uses the load of the day before the target, y(T-24), which the direct models do not see",
                    "The recursive model is tuned on the test period, the direct models are not"
                ],
                "correctExplanation": "The one-step model is iterated 36 times, but the lags 24 hours back are forecasts only for the later steps, y(T-168) is always observed, the model sees about 364 x 24 rows instead of one row per day, and hour, weekday and holiday of each target hour anchor every step.",
                "incorrectExplanation": "Errors of early steps do enter later inputs; the point is that few inputs are affected. Using the observed y(T-24) for afternoon hours would be a leak, and the chapter's models do not do it. All load models share the same hyperparameters, with no tuning on the test period."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "A feature at the issue time",
                "text": "A forecast is issued at 12:00 of day d-1; the last observation is the hour 11:00-12:00 of d-1. The target is the hour 18:00 of day d (k = 31). Which feature cannot be used?",
                "options": [
                    "y(T-168), the load at 18:00 a week before the target",
                    "y(T-24), the load at 18:00 of day d-1",
                    "the holiday indicator of day d",
                    "the mean of the last 24 observed hours"
                ],
                "correctExplanation": "y(T-24) is the hour 18:00 of day d-1, six hours after the issue time; a model that uses it leaks the future. y(T-24) is known only for T - e <= 24, the hours 0 to 11 of day d.",
                "incorrectExplanation": "The week-earlier lag and the two-day lag are known for every target hour. Holidays are fixed calendar data known in advance. A rolling mean that ends at the last observation e is indexed by the issue time and is legitimate."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Direct and pooled direct",
                "text": "The direct strategy fits one LightGBM per target hour; the pooled direct strategy fits one model with the hour of the target as a feature. What distinguishes them on the load?",
                "options": [
                    "The pooled model cannot represent hour-specific effects, so the direct strategy is better at every hour",
                    "The direct models use more rows than the pooled model",
                    "Both use the same 364 rows, so they must give identical forecasts",
                    "Each direct model is fitted on 364 rows, the pooled model on 364 x 24 rows; the pooled model beats the direct models at 17 of the 24 hours"
                ],
                "correctExplanation": "Pooling shares the structure across hours: a tree can split on the hour, or not. Over all hours the pooled direct model has MAE 287 MW against 295 MW for the direct models; there is no general winner and the backtest decides.",
                "incorrectExplanation": "Splits on the hour let the pooled model represent hour-specific effects, and it wins at 17 hours, not at none. The direct models see one row per day each, fewer than the pooled model. The two strategies use different training tables and give different forecasts."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Feature ablation on the load",
                "text": "The feature families are added one at a time to the pooled LightGBM. What does the ablation show?",
                "options": [
                    "Calendar features give the largest gain (366 to 296 MW); holiday indicators cut the holiday MAE from 563 to 362 MW and the overall MAE to 277 MW",
                    "Fourier terms give the largest gain, from 366 to 277 MW",
                    "Holiday indicators improve ordinary days only; the holiday MAE stays at 563 MW",
                    "Rolling means reduce the overall MAE from 287 to 250 MW"
                ],
                "correctExplanation": "Lags only: 366 MW; with calendar features: 296 MW; with holidays: 277 MW. On the 29 holiday target days the MAE falls from 563 to 362 MW. A feature is a hypothesis, kept only if the backtest error falls.",
                "incorrectExplanation": "Fourier terms raised the overall MAE from 277 to 287 MW. The holiday indicators repair the holidays themselves (563 to 362 MW). Rolling means leave the overall MAE at 287 MW."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Fourier terms and one year of data",
                "text": "K annual Fourier pairs fitted to the daily mean load of 2023-2024 give R^2 = 0.23, 0.32 and 0.38 for K = 1, 2, 4, but in the pooled LightGBM they raise the MAE from 277 to 287 MW. Why?",
                "options": [
                    "Fourier terms are known only after the target day, so they leak",
                    "An R^2 of 0.38 shows that the annual cycle explains most of the load",
                    "With a 364-day training window each date appears once, so splits on the sine and cosine terms isolate weeks of one year and fit noise",
                    "Trees cannot use continuous features such as sines and cosines"
                ],
                "correctExplanation": "For a tree, the Fourier terms are coded dates. With one year of data the annual cycle is seen once; with ten years the splits would average over years and the noise of one year would cancel.",
                "incorrectExplanation": "The terms depend only on the day of the year and are known in advance. An R^2 of 0.38 is a small share: weekly and holiday effects dominate. Trees split continuous features at thresholds without difficulty."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Trees on the CPI",
                "text": "LightGBM is trained on the US CPI (CPIAUCSL) to December 2016 with the last 12 values as inputs and forecasts 36 months recursively, once on the level and once on the log differences. What happens?",
                "options": [
                    "Both forecasts follow the trend, because boosting adds trees without bound",
                    "The level model stays flat at 239.1, below the largest training value 242.6, while the index reached 258.6 in December 2019; the log-difference model ends at 261.8, with MAE 1.85 against 11.48",
                    "The level model has the lower MAE, because the log differences are noisy",
                    "The level model extrapolates the trend linearly, the difference model stays flat"
                ],
                "correctExplanation": "A tree predicts averages of training targets, so its forecasts stay in the training range. On log differences the tree forecasts monthly inflation, a stable quantity, and the cumulated growth rates carry the extrapolation.",
                "incorrectExplanation": "A sum of shrunk trees has bounded forecasts; it cannot leave the range of the training targets. The difference model has the much lower MAE (1.85 against 11.48 index points). It is the level model that stays flat."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Piecewise-constant regression trees",
                "text": "A regression tree with squared loss predicts f(x) = sum_j w_j 1{x in R_j}. What is w_j, and what follows for forecasting?",
                "options": [
                    "w_j is a slope estimated in leaf j, so the tree extrapolates linearly",
                    "w_j is the median of the features in R_j, so the tree is robust to outliers in the target",
                    "w_j is chosen by the user, so the forecast range is unrestricted",
                    "w_j is the mean of the training targets in R_j, so forecasts stay within the range of the training targets"
                ],
                "correctExplanation": "Each leaf predicts a constant, the mean of its training targets. A sum of trees, and boosting with shrinkage, stays close to the training range. Linear models extrapolate, for better or worse; trees need a transform of the target to follow a trend.",
                "incorrectExplanation": "Leaves hold constants, not slopes. The leaf value is computed from the targets, not from the features, and with squared loss it is the mean. The leaf values are estimated from the data, not set by the user."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "One boosting step by hand",
                "text": "Six points x = 1, ..., 6 with y = 3, 4, 5, 9, 10, 11. Boosting starts from F0 = 7, fits a stump to the residuals and updates with learning rate 0.5. What are the fitted values after one round?",
                "options": [
                    "5.5 for x < 3.5 and 8.5 for x >= 3.5; the mean squared error falls from 9.67 to 2.92",
                    "4 for x < 3.5 and 10 for x >= 3.5; the mean squared error falls to 0.67",
                    "7 everywhere, because the residuals sum to zero",
                    "3.5 for x < 3.5 and 10.5 for x >= 3.5"
                ],
                "correctExplanation": "Residuals r = -4, -3, -2, 2, 3, 4. The best split x < 3.5 gives leaf means -3 and 3 and cuts the sum of squares from 58 to 4. F1 = 7 + 0.5 x (-3) = 5.5 on the left and 7 + 0.5 x 3 = 8.5 on the right.",
                "incorrectExplanation": "Values 4 and 10 would be a full step without the learning rate. The residuals sum to zero over all points, but not within each leaf, so the stump moves the fit. The values 3.5 and 10.5 do not follow from the update formula."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "XGBoost leaf value and gain",
                "text": "On the same six points, with squared loss (1/2)(y - F)^2 at F0 = 7, lambda = 1 and gamma = 0, the split x < 3.5 has G_L = 9, H_L = 3, G_R = -9, H_R = 3. What are the optimal leaf values and the gain?",
                "options": [
                    "w_L = -3, w_R = 3, gain 27",
                    "w_L = 2.25, w_R = -2.25, gain 0",
                    "w_L = -2.25, w_R = 2.25, gain 20.25",
                    "w_L = -9, w_R = 9, gain 81"
                ],
                "correctExplanation": "w* = -G/(H + lambda): w_L = -9/(3 + 1) = -2.25 and w_R = 2.25, shrunk towards zero against the leaf means -3 and 3. Gain = (1/2)[81/4 + 81/4 - 0/(6 + 1)] = 20.25.",
                "incorrectExplanation": "The leaf means -3 and 3 are the values without the ridge penalty. The sign of w* is opposite to that of G, so the left leaf gets a negative value. The values -9 and 9 are the gradient sums, not leaf values."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Learning rate and number of trees",
                "text": "The pooled LightGBM is trained on the 364 days before 1 January 2025 and validated on 1 January to 1 April 2025. What do the validation curves show?",
                "options": [
                    "The validation MAE rises sharply after 100 trees at every learning rate",
                    "A smaller learning rate needs more trees: at rate 0.3 the minimum is 326 MW after 414 trees, at rate 0.01 it is 320 MW after 2000 trees; the training MAE at rate 0.3 falls to 4 MW",
                    "The training and validation MAE coincide at every number of trees",
                    "The learning rate 0.3 gives the lowest validation MAE, 320 MW"
                ],
                "correctExplanation": "The training error goes to zero while the validation error stays nearly flat: shrinkage and subsampling slow the overfit. The number of trees is still chosen on validation data, never on the test period.",
                "incorrectExplanation": "The validation curves stay flat after their minimum; they do not rise sharply. The training error falls far below the validation error. The lowest validation MAE, 320 MW, belongs to the learning rate 0.01."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Validation for early stopping",
                "text": "Early stopping chooses the number of trees M where the validation loss stops falling. How must the validation block be chosen for a forecasting model with lagged features?",
                "options": [
                    "A random 20% of the rows, so that validation covers all seasons",
                    "The test period, because it is the period of interest",
                    "Any block, as long as the learning rate is small",
                    "A time-ordered block after the training targets, with a gap, and before the forecast origin inside a backtest"
                ],
                "correctExplanation": "Rows with overlapping lags make a random split leak (Hewamalage, Ackermann and Bergmeir 2023). Validation follows the training block, with a gap as in Chapter 1, and the test period is never used to choose M.",
                "incorrectExplanation": "A random split puts rows that share lags into both samples. Choosing M on the test period is tuning on the test data. A small learning rate slows the overfit but does not make a leaking validation design valid."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Additions of LightGBM to gradient boosting",
                "text": "LightGBM uses the XGBoost objective. Which devices make its training faster?",
                "options": [
                    "Histogram splits with at most 255 bins per feature, leaf-wise growth, gradient-based one-side sampling (GOSS) and exclusive feature bundling (EFB)",
                    "Exact splits on every distinct value and depth-wise growth only",
                    "Training each tree on the full data without sampling, but with a larger learning rate",
                    "Replacing trees by linear models in each round"
                ],
                "correctExplanation": "Each feature is binned into at most 255 values; the leaf with the largest gain is split next; GOSS keeps the large gradients and samples the small ones; EFB bundles features that are rarely non-zero together.",
                "incorrectExplanation": "Exact splits on every value are what histogram splits avoid. GOSS is a sampling device, so training is not on the full data. LightGBM boosts trees, not linear models."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Tweedie loss for sales",
                "text": "The M5 global LightGBM uses the Tweedie loss with p = 1.1. Why is this loss used for daily product sales?",
                "options": [
                    "It forecasts the conditional median, which is zero for most products",
                    "It is the only loss that LightGBM supports for counts",
                    "It corresponds to a compound Poisson-gamma distribution with a mass at zero and positive values, with mean mu = exp F(x), suited to intermittent sales",
                    "It removes the need for a scale in the evaluation measure"
                ],
                "correctExplanation": "For 1 < p < 2 the Tweedie distribution has a point mass at zero and a continuous positive part. The model F(x) is on the log scale and mu = exp F(x) is the mean of the sales; 53.0% of the product-days have no sale.",
                "incorrectExplanation": "The absolute loss, not the Tweedie loss, targets the median. LightGBM also offers Poisson, squared, absolute and quantile losses. The evaluation by RMSSE still needs a scale per series."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Proposition 1 of Montero-Manso and Hyndman",
                "text": "Proposition 1 of Montero-Manso and Hyndman (2021) states that for every local method there is a global method with the same forecasts. What does it imply?",
                "options": [
                    "A global model is always more accurate than local models",
                    "Globality costs no accuracy in principle; the question is estimation, and the global model needs a longer memory to recognise each series from its recent values",
                    "Local models should never be used for groups of series",
                    "Global models need the series identifier as a feature to be equivalent"
                ],
                "correctExplanation": "The equivalence concerns what can be represented, not what can be estimated from the data. On M4 Hourly the global AR matches the local ones only with more lags.",
                "incorrectExplanation": "Equivalence of the forecasts does not rank accuracy: the best local AR stays ahead of the global AR at 48 steps on M4 Hourly. Nothing in the proposition rules out local models. The equivalence works through longer input windows, not through an identifier."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Global and local AR on M4 Hourly",
                "text": "In the replication on M4 Hourly, the one-step MASE of the local AR(336) is 0.908 and that of the global AR(336) is 0.451. What explains the gap?",
                "options": [
                    "The global model uses the test data of the other series",
                    "The local model has a seasonal period, the global model has none",
                    "The global model was tuned on the test period",
                    "A local AR(336) estimates 337 coefficients from about 364 rows of the shortest series; the global AR(336) estimates the same 337 coefficients from 214,396 rows"
                ],
                "correctExplanation": "At long orders the local models overfit. At moderate orders they are better (one step, L = 48: local 0.430, global 0.508). At 48 steps the best global order is 504 (MASE 0.908) and the best local order 168 (0.852), both below ARIMA (0.931).",
                "incorrectExplanation": "Both models are fitted on the training parts only. Neither model gets a seasonal period, and there is no tuning, as in the paper. The difference is the number of rows per coefficient."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Scaling of a global LightGBM",
                "text": "A global LightGBM with 168 lags is trained on the 414 M4 hourly series under three scalings. Which result is correct (OWA, Naive2 = 1)?",
                "options": [
                    "MASE scale 0.500, window mean 0.521, no scaling 1.610; ARIMA 0.562 and the global network of Chapter 2 0.614",
                    "No scaling 0.500, because trees are invariant to monotone transforms of the features",
                    "All three scalings give the same OWA, because trees only use the order of the inputs",
                    "MASE scale 0.614, behind ARIMA (0.562)"
                ],
                "correctExplanation": "Scaling decides the result: without it, large series dominate the squared loss and trees split on the level instead of the shape. With the MASE scale the global LightGBM has the best OWA and beats ARIMA on 47.6% of the series.",
                "incorrectExplanation": "Trees are invariant to monotone transforms of each feature, but the scaling also divides the target and puts series of different levels on a common scale; without it, large series dominate the squared loss. The three scalings give OWA 0.500, 0.521 and 1.610. The 0.614 belongs to the global network of Chapter 2."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "M5: products and the department total",
                "text": "On store CA_1, department FOODS_3 (823 products), over 23 May to 19 June 2016, which statement matches the scores?",
                "options": [
                    "The global Tweedie LightGBM has the lowest WRMSSE at the product level and the highest RMSSE for the total",
                    "The local LightGBM leads at both levels",
                    "At the product level a 28-day moving average has the lowest WRMSSE (0.942, ETS 0.953, global LightGBM 0.960 and 0.962); for the department total the global Tweedie model has the lowest RMSSE (0.392, ETS 0.444)",
                    "The seasonal naive (7) leads at the product level with WRMSSE 1.149"
                ],
                "correctExplanation": "Noise dominates single products (459 of 823 sell on fewer than half of the days), so a forecast near the mean is close to optimal. Errors of the products partly cancel in the sum, and the shared weekly and price effects learned by the global model remain.",
                "incorrectExplanation": "The ranking reverses between levels, and the global Tweedie model leads only for the total. The local LightGBM (WRMSSE 1.015) loses to the global model with the same features. The seasonal naive has the worst product-level WRMSSE, 1.149."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Decomposition of one forecast",
                "text": "For 1 May 2026, 12:00 (Labour Day), issued on 30 April at 12:00, TreeSHAP gives base value 6122 MW and the forecast 4704 MW; the actual load is 3742 MW. What is true of the SHAP values?",
                "options": [
                    "They sum to the actual load, 3742 MW",
                    "The base value plus the 36 contributions equals the forecast exactly; the largest are y(T-168) = 4.29 GW: -636 MW, holiday = 1: -459 MW, y(T-48): -309 MW, the other features together -6 MW",
                    "The holiday indicator has the largest contribution, which shows the model knows Labour Day",
                    "They measure the causal effect of each feature on the load"
                ],
                "correctExplanation": "Local accuracy: phi_0 + sum_j phi_j(x) = f(x). The forecast is still too high, since a week earlier, on 24 April, the load was already low (4290 MW) and one holiday indicator cannot tell Labour Day from other holidays.",
                "incorrectExplanation": "SHAP values explain the forecast, not the actual value. The week-earlier load, not the holiday indicator, has the largest contribution, and one indicator does not distinguish Labour Day. A large phi_j is a contribution to the model's output, not a causal effect."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Global SHAP picture of the load model",
                "text": "Over the target hours of the last 91 training days, the mean |SHAP| of the pooled load model is 510 MW for y(T-168), 251 MW for y(T-48), 146 MW for the weekday. What does the dependence plot of y(T-168) add?",
                "options": [
                    "y(T-168) has no effect below 4.5 GW",
                    "The effect of y(T-168) is decreasing: a higher load a week earlier lowers the forecast",
                    "The effect is identical for every hour, so there is no interaction",
                    "An increasing, nearly linear effect, with low midday values discounted: below 4.5 GW the midday hours lie above the line, an interaction between the lag and the hour"
                ],
                "correctExplanation": "The tree ensemble recovers a seasonal autoregressive term without a seasonal period in the specification, and the colour by target hour shows that the effect of the lag depends on the hour.",
                "incorrectExplanation": "Below 4.5 GW the lag still has an effect, adjusted at midday. The effect is increasing, not decreasing. The midday points depart from the line, which is an interaction with the hour."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Find the error in the AI answer: two new features",
                "text": "An AI assistant improves the pooled load model by adding y(T-24) and a centred 24-hour mean of the load around the target hour, and reports an MAE far below the 287 MW of the pooled direct model. What is the error?",
                "options": [
                    "Both features leak: y(T-24) is unknown at 12:00 for the hours 12 to 23 of the target day, and the centred mean uses 12 future hours; a lower error with these features is no evidence of skill",
                    "There is no error: more features always lower the error of a tree model",
                    "The only problem is that the centred mean should use 48 hours",
                    "The error is that LightGBM cannot use more than 36 features"
                ],
                "correctExplanation": "Every feature must be indexed by the issue time e. The leak-free models of the chapter have MAE 287 MW (pooled direct) and 272 MW (recursive); a gain obtained from information after 12:00 of day d-1 is a false gain.",
                "incorrectExplanation": "More features do not always help: Fourier terms raised the error. A centred window of any width still contains future hours. LightGBM has no such limit on the number of features."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Find the error in the AI answer: boosting a trending price index",
                "text": "Asked to forecast the US CPI 36 months ahead, an AI assistant answers: 'Fit LightGBM to the level of the index with 12 lags; gradient boosting captures any nonlinear trend.' What is the error?",
                "options": [
                    "There is no error: boosting with enough trees extrapolates any trend",
                    "The error is the number of lags; 24 lags would let the tree follow the trend",
                    "Trees forecast within the range of the training targets: on the level the forecast stays flat at 239.1 while the index reached 258.6; modelling the log differences and integrating them gives MAE 1.85 against 11.48",
                    "The error is the loss; the absolute loss would make the tree extrapolate"
                ],
                "correctExplanation": "A regression tree is piecewise constant with leaf values equal to means of training targets, so a sum of trees cannot leave the training range. The transform to growth rates carries the extrapolation.",
                "incorrectExplanation": "More trees do not remove the bound on the forecasts. More lags change the inputs, not the range of the leaf values. With the absolute loss the leaves hold medians of training targets, which are bounded in the same way."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Find the error in the AI answer: globality",
                "text": "An AI assistant summarises Montero-Manso and Hyndman (2021): 'Proposition 1 proves that a global model is always at least as accurate as local models, so on M4 Hourly the global AR must beat the local AR at every order.' What is the error?",
                "options": [
                    "There is no error",
                    "The proposition is about representation, not estimation: on M4 Hourly the local AR is better at moderate orders (one step, L = 48: 0.430 against 0.508), and at 48 steps the best local AR (0.852) stays ahead of the best global AR (0.908)",
                    "The proposition concerns only neural networks",
                    "The proposition states the opposite: local models are always more accurate"
                ],
                "correctExplanation": "For every local method a global method with the same forecasts exists, but it needs a longer memory and must be estimated. The global model wins at long orders, where the local models overfit (L = 336, one step: 0.451 against 0.908).",
                "incorrectExplanation": "The answer turns an equivalence into a ranking. The proposition covers any local and global method, linear autoregressions included. It ranks neither approach."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer: feature importance",
                "text": "For the global M5 model, the 56-day mean of the lag-28 sales has 46.7% of the total split gain and the product identifier 15.0%. An AI assistant concludes: 'The 56-day mean causes 46.7% of the sales, and SHAP values would show the same, since correlated features always get their fair share.' What is the error?",
                "options": [
                    "There is no error: gain importance is a causal measure",
                    "The only error is the percentage; the correct share is 26.4%",
                    "Gain importance is unbiased, so only the SHAP part is wrong",
                    "Gain importance is a training statistic, biased towards features with many values, and neither it nor a SHAP value is a causal effect; correlated features share credit arbitrarily, depending on the tree structure"
                ],
                "correctExplanation": "Gain importance measures how often and how well a feature splits during training. SHAP values explain the model, not the sales: a large phi_j is not a causal effect, and features that carry the same information split the credit according to the trees.",
                "incorrectExplanation": "No importance measure of the chapter is causal. The 26.4% is the share of the 28-day mean, not of the 56-day mean. Gain importance is biased towards features with many values."
            }
        }
    ]
};
