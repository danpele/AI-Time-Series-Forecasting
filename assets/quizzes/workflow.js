// ============================================================
// Chapter 1 quiz bank: Forecasting workflow, baselines and validation (EN)
// 25 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['workflow'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "The information set of a forecast",
                "text": "A day-ahead load model uses, as a feature for every target hour, the regional temperature of that hour as recorded by the weather service. The recorded temperatures are published the morning after. Under the definition of the information set used in the chapter, what is wrong?",
                "options": [
                    "Nothing: the temperature carries the time stamp of the target hour, so it belongs to the information set of that hour",
                    "The information set at the origin contains only data published by the origin; the recorded temperature of the target hour is published after it, so a forecast must use a temperature forecast instead",
                    "Temperatures are exogenous, and exogenous variables never cause leakage",
                    "The problem is only one of scaling: the temperature must be standardised with the training-window mean"
                ],
                "correctExplanation": "The information set F_t contains all data published up to the origin t. Publication time, not the time stamp, defines it; a value recorded for the target hour and published later is future information.",
                "incorrectExplanation": "The time stamp of a value does not say when it became known. Being exogenous does not make a variable available in advance. Scaling is a separate issue and does not cure the use of information published after the origin."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Recursive or direct?",
                "text": "On the Romanian day-ahead load, the direct autoregressions have MAE 310 MW and the recursive model 342 MW, and the direct models are better at 19 of the 24 horizons. Which explanation is consistent with the theory of the chapter?",
                "options": [
                    "The recursive forecast is always less efficient, whatever the model",
                    "The direct models use information after the origin, which the recursive model does not",
                    "The linear one-step model is misspecified for hour-specific dynamics, so iterating it accumulates bias, while each direct model estimates the best h-step linear predictor itself",
                    "Direct forecasts have independent errors across horizons, so they are always more accurate"
                ],
                "correctExplanation": "With a correct one-step model the recursive forecast is efficient (Chevillon 2007); with a misspecified one, its bias is fed back and can grow with h, while the direct forecast remains the best h-step predictor of its class.",
                "incorrectExplanation": "Under correct specification the recursive forecast is the efficient one. Both strategies use only data up to 23:00 of the previous day. The h-step errors of a direct model are MA(h-1), not independent, and accuracy is not guaranteed by the error structure."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "MIMO and direct strategies",
                "text": "A forecaster fits one linear least-squares model that maps the same p lags to all H horizons at once (MIMO) and compares it with H separate linear least-squares regressions (direct) on the same inputs. What should the comparison show?",
                "options": [
                    "Identical forecasts: the multivariate least-squares problem separates by column, and each column is the direct estimate",
                    "MIMO is more accurate because the horizons share hidden layers",
                    "MIMO equals the recursive forecast, since both use one model",
                    "Direct is more accurate because it has H times as many parameters"
                ],
                "correctExplanation": "With the same regressors in every equation, least squares on the H outputs jointly gives the same coefficients as H separate regressions; MIMO coincides with direct for linear least squares.",
                "incorrectExplanation": "Shared hidden layers exist only in nonlinear models such as neural networks. One model does not imply feedback of forecasts. The two specifications have exactly the same number of parameters."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "The seasonal naive formula",
                "text": "Hourly data, seasonal period m = 24, origin t. Which observation does the seasonal naive forecast use for horizon h = 30?",
                "options": [
                    "y_{t+6}, the value 24 hours before the target",
                    "y_{t+30-24} = y_{t+6}, since the seasonal naive always looks back exactly m steps",
                    "y_t, the last observation",
                    "y_{t-18}, the last observed value of the same hour, from y_{t+h-m*ceil(h/m)} with ceil(30/24) = 2"
                ],
                "correctExplanation": "The seasonal naive forecast is y_{t+h-m*ceil(h/m)}. For h = 30, ceil(30/24) = 2, so the forecast is y_{t+30-48} = y_{t-18}, the last observed value of the same hour of the day.",
                "incorrectExplanation": "The value 24 hours before the target, y_{t+6}, is in the future at the origin; looking back exactly m steps is valid only for h no larger than m. The last observation is the non-seasonal naive forecast."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Regimes behind an average",
                "text": "On the Romanian load, the seasonal naive with lag 24 is more accurate than lag 168 on 52.3% of the forecast days, yet lag 168 has the lower MAE over all 681 days (414 against 434 MW). How is this possible?",
                "options": [
                    "It is not possible: the method that wins more days must have the lower MAE",
                    "The MAE is computed on a different set of days for the two forecasts",
                    "Lag 24 wins narrowly on most working days but fails badly after a change of day type (949 MW on Mondays), and those large errors dominate the mean",
                    "Lag 168 is fitted on more data and therefore has a lower variance"
                ],
                "correctExplanation": "The share of days won and the average error are different summaries. Lag 24 is better from Tuesday to Friday but copies Sunday into Monday; a few large errors outweigh many small advantages in the mean.",
                "incorrectExplanation": "Winning more days says nothing about the size of the losses on the other days. Both forecasts are scored on the same 681 days. The seasonal naive forecasts involve no estimation at all."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "A foundation model against a weak baseline",
                "text": "A LinkedIn post reports that a time series foundation model beats a rolling 7-day mean on the daily load of one site and concludes that foundation models have solved local load forecasting. On the Romanian daily load, the rolling 7-day mean has MAE 10.63 GWh, the seasonal naive (lag 7) 8.57 and a calendar regression 8.55. What follows?",
                "options": [
                    "Little: the rolling mean ignores the weekly cycle, and copying last week already beats it by 24.5% (geometric mean of relative MAE); the claim also has no error measure, origins or test period, so it must be tested against the seasonal naive and a calendar regression",
                    "The claim is established, since any win against a baseline rejects the null hypothesis",
                    "The claim is established for daily data, because a rolling weekly mean is the standard null for daily load",
                    "The claim is false, because foundation models cannot beat a calendar regression"
                ],
                "correctExplanation": "A rolling weekly mean averages the weekly cycle away and is the weakest of the three comparators; beating it requires only knowledge of the weekday. The relevant null is the seasonal naive with lag 7 and a calendar regression, on stated origins, measures and test period.",
                "incorrectExplanation": "A win against a weak baseline answers a weak question, and one site without stated origins or measures is not evidence. The null for daily load is the seasonal naive and calendar regression, not a rolling mean. The chapter does not show that foundation models lose; it shows that this comparison cannot decide."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer: MAPE on a macro panel",
                "text": "An AI assistant is asked to rank four one-step forecasters on the 88 transformed FRED-MD series and answers: 'Use the mean MAPE across series; it is unit-free, so it compares series with different scales fairly.' What is the error?",
                "options": [
                    "There is no error: unit-free measures are always appropriate across series",
                    "The MAPE should be replaced by the mean MAE, which is also unit-free",
                    "The error is only that the median should be used instead of the mean; the median MAPE gives a reliable ranking",
                    "The transformed series contain exact zeros (432 target values in 21 series), so the mean MAPE is infinite for every forecaster, and percentage errors reward forecasts small in absolute value; scaled measures such as MASE should be used"
                ],
                "correctExplanation": "Percentage errors divide by the actual value. With zeros the mean MAPE is infinite, and even the median MAPE ranks the historical mean first (227% against 597% for the naive) because it favours forecasts near zero; MASE, RMSSE and the geometric mean of relative MAE agree on AR(1) first.",
                "incorrectExplanation": "Being unit-free does not help when the denominator is zero. The MAE is scale-dependent, not unit-free. The median MAPE is finite but still rewards forecasts close to zero and gives a misleading ranking."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Asymmetry of the sMAPE",
                "text": "The actual value is y = 100. Compare the sAPE of the forecasts 150 and 50, which both miss by 50.",
                "options": [
                    "Both have sAPE 50, since the sMAPE is symmetric",
                    "40.0 for the over-forecast and 66.7 for the under-forecast: the sMAPE is symmetric in ratios but penalises under-forecasts more for the same absolute error",
                    "66.7 for the over-forecast and 40.0 for the under-forecast: the sMAPE penalises over-forecasts more",
                    "Both have sAPE 200, the upper bound"
                ],
                "correctExplanation": "sAPE = 200|y - f|/(|y| + |f|): 200*50/250 = 40.0 and 200*50/150 = 66.7. The forecast f = 200 has the same sAPE as f = 50 (symmetry in ratios), as Goodwin and Lawton (1999) note.",
                "incorrectExplanation": "The APE, not the sAPE, is 50 in both cases. The under-forecast makes the denominator smaller and costs more, not less. The bound 200 is reached only when the actual value or the forecast is zero, or in the limit."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Find the error in the AI answer: the MASE scale",
                "text": "An AI assistant writes a backtest in which the MASE denominator, the MAE of the seasonal naive forecast, is computed once on the whole sample, including the test period, 'so that all origins share the same scale'. What is wrong?",
                "options": [
                    "Nothing: a common scale makes the origins comparable",
                    "The MASE needs no denominator when all series have the same unit",
                    "The scale must be computed on the training window of each origin; a scale computed on the test period puts test information into the measure",
                    "The scale must use the non-seasonal naive forecast, never the seasonal one"
                ],
                "correctExplanation": "The denominator of the MASE is the in-sample error of the seasonal naive forecast on the n training observations of each origin; computing it on data that include the test period is a leak in the measure itself.",
                "incorrectExplanation": "Comparability does not justify using future data. The scale is what makes the measure unit-free across series, so it is needed in general. The period m is chosen for the data; m = 24 for hourly load is the seasonal naive scale."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Arithmetic and geometric means of relative MAE",
                "text": "On 88 FRED-MD series, the arithmetic mean of the relative MAE of AR(1) against the naive forecast is 0.826, and the arithmetic mean of naive against AR(1) is 1.293. The geometric mean of AR(1)/naive is 0.799. What is the geometric mean of naive/AR(1)?",
                "options": [
                    "1.251, exactly 1/0.799, because the geometric mean averages log ratios, which change sign when the methods are exchanged",
                    "1.293, the same as the arithmetic mean",
                    "1.210, the reciprocal of the arithmetic mean 0.826",
                    "It cannot be computed without the per-series values"
                ],
                "correctExplanation": "The geometric mean is exp(mean ln rel_i), and ln(1/rel_i) = -ln rel_i, so the geometric mean of naive/AR(1) is 1/0.799 = 1.251. The arithmetic means are not reciprocal: their product is at least 1 by the AM-HM inequality.",
                "incorrectExplanation": "The arithmetic mean in the reverse direction is a different number from the geometric mean. The reciprocal of the arithmetic mean is not the reverse geometric mean. The symmetry of the geometric mean makes the per-series values unnecessary."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "When the aggregation reverses the comparison",
                "text": "For the mean of the last 12 months against the naive forecast on FRED-MD, the arithmetic mean of the relative MAE is 1.011 and the geometric mean 0.909. Which method should be reported as more accurate across series, and why?",
                "options": [
                    "The naive forecast, because the arithmetic mean is above 1",
                    "Neither: when the two means disagree, no conclusion is possible in principle",
                    "The naive forecast, because the arithmetic mean is the unbiased estimator of the average ratio",
                    "The 12-month mean, according to the geometric mean; the arithmetic mean of ratios is biased against the method in the numerator (Davydenko and Fildes 2013)"
                ],
                "correctExplanation": "By the AM-HM inequality the arithmetic means of the ratio and of its reciprocal cannot both be below 1, so the arithmetic mean penalises the numerator. The geometric mean is symmetric and is the course default; the 12-month mean also has the smaller MAE on most series.",
                "incorrectExplanation": "An arithmetic mean slightly above 1 can arise from its upward bias alone. The disagreement has a known cause, so the symmetric summary decides. The arithmetic mean of ratios is not unbiased for a comparison of two methods: exchanging their roles changes the conclusion."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Consistent scoring functions",
                "text": "Which functional of the predictive distribution does a forecaster have the incentive to report when evaluated by the MAE, and which when evaluated by the MAPE on positive data?",
                "options": [
                    "The mean under both",
                    "The median under the MAE, and a 'median of order -1', below the median, under the MAPE (Gneiting 2011)",
                    "The median under both, since both are absolute errors",
                    "The mean under the MAE and the median under the MAPE"
                ],
                "correctExplanation": "The absolute error is consistent for the median: the derivative F(x) - (1 - F(x)) vanishes at F(x) = 1/2. The MAPE is consistent for the median of order -1, which lies below the median for positive data, hence its downward bias.",
                "incorrectExplanation": "The mean is rewarded by squared error, not by absolute error. Dividing by the actual value changes the optimal functional, so the MAPE does not reward the median. The MAE rewards the median, not the mean."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The pinball loss",
                "text": "Under the pinball loss at tau = 0.9, how much does a forecast pay per unit of under-forecast and per unit of over-forecast, and which point forecast minimises the expected loss?",
                "options": [
                    "0.1 for under-forecasts and 0.9 for over-forecasts; the 0.1-quantile",
                    "0.9 for both; the mean",
                    "0.9 for under-forecasts and 0.1 for over-forecasts; the 0.9-quantile",
                    "0.5 for both; the median"
                ],
                "correctExplanation": "rho_tau(y, q) = (tau - 1{y < q})(y - q): an outcome above the forecast costs tau per unit, one below costs 1 - tau. The minimiser is F^{-1}(tau); on the load, the 0.9-quantile correction wins under this loss while the mean and median corrections lose 95.8% and 96.0%.",
                "incorrectExplanation": "The weights are tau on under-forecasts and 1 - tau on over-forecasts, not the reverse. Equal weights give the absolute loss, which is minimised by the median, not the mean; only tau = 0.5 makes the two weights equal."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "A consistent loss that does not pick its functional",
                "text": "On 16 344 load hours, the seasonal naive (lag 168) is corrected by the mean or by the median of its past eight errors at the same hour of the week. Under absolute loss, consistent for the median, the median correction loses 1.4% to the mean correction. The errors have skewness -0.08. Why?",
                "options": [
                    "With nearly symmetric errors the mean and median estimate almost the same centre, and with only eight observations the sample median is the noisier estimator",
                    "Absolute loss is in fact consistent for the mean",
                    "The median correction uses information after the origin",
                    "Consistency fails because the load is not stationary, so the theory does not apply"
                ],
                "correctExplanation": "Consistency concerns the expected loss under the true distribution. When mean and median nearly coincide, the estimation error of the correction decides, and the median of eight values has a larger variance than their mean.",
                "incorrectExplanation": "The absolute loss is consistent for the median. Both corrections use only errors known at the origin. The result is explained by estimation error; it does not require any failure of the theory."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "A single holdout",
                "text": "The 681 forecast days are split into 24 four-week holdout blocks. The ratio of the MAE of lag 168 to that of lag 24 ranges from 0.62 to 1.30 across blocks; over all origins it is 0.953. What does this show?",
                "options": [
                    "That four-week holdouts are too short, but a one-week holdout would be stable",
                    "That the seasonal naive forecasts are unreliable and should not be used as baselines",
                    "That the rolling origin is biased, since it disagrees with most blocks",
                    "That a single holdout is one draw from a wide distribution, and the ranking can reverse with the block (the January 2025 block contains the New Year holidays); a rolling origin averages over many draws"
                ],
                "correctExplanation": "Lag 168 wins on 54% of the blocks only. The block starting 1 January 2025 has ratio 1.30, the block starting 9 September 2026 ratio 0.62. One unusual month decides a single holdout; the average over 681 origins is far less sensitive.",
                "incorrectExplanation": "Shorter blocks increase the spread, they do not reduce it. The variability concerns the evaluation design, not the quality of the baselines. The rolling-origin value is the average over all blocks, not a biased outlier."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "When K-fold CV is valid",
                "text": "Bergmeir, Hyndman and Koo (2018) show that K-fold cross-validation of an autoregression y_t = g(x_t, theta) + e_t on its embedded rows gives a consistent estimate of the prediction error. Under which condition?",
                "options": [
                    "When the series is longer than 200 observations",
                    "When the errors e_t form a martingale difference sequence, i.e. the model has enough lags to leave the errors uncorrelated with the past; checked by a Ljung-Box test on the CV residuals",
                    "When h rows on each side of every test row are removed",
                    "When the folds are contiguous blocks"
                ],
                "correctExplanation": "Theorem 1 of the paper requires E(e_t | past errors and observations) = 0. Under this condition the dependence between neighbouring rows does not bias the estimate, and plain K-fold CV is valid.",
                "incorrectExplanation": "The result does not depend on a sample length threshold. Removing neighbouring rows is the h-block remedy, which the theorem shows to be unnecessary under its condition. Blocked folds are needed for overlapping targets, not for the theorem."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Replication of the Monte Carlo study",
                "text": "In the replication of Bergmeir, Hyndman and Koo (2018), on the AR(3) DGP with an AR(3) model, the MAPAE of the RMSE estimate is 0.094 for 5-fold CV, 0.137 for OOS and 0.441 for nonDepCV. Why is nonDepCV the least precise?",
                "options": [
                    "Because it uses the test rows for training",
                    "Because it evaluates only on the last 20% of the in-set",
                    "Because removing every training row within lag 5 of a test row leaves few rows to estimate the model; with an AR(5) its MAPAE reaches 0.838",
                    "Because the AR(3) DGP violates the martingale difference condition"
                ],
                "correctExplanation": "nonDepCV purges all training rows near each test row; with shuffled folds this removes most of the in-set, the estimated models are poor and their errors overstate the out-set error (bias 0.435).",
                "incorrectExplanation": "nonDepCV never trains on test rows. Evaluating on the last 20% is the OOS procedure. A correctly specified AR(3) satisfies the condition of the theorem; that is why 5-fold CV performs well here."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Overlapping targets and shuffled CV",
                "text": "The target is the mean daily load of the next 7 days, and a random forest is evaluated by shuffled 5-fold CV. Its MAE is 122 MW, against 299 MW for a rolling-origin evaluation on the last in-set year. Why is the shuffled estimate so low?",
                "options": [
                    "Neighbouring rows share 6 of their 7 target days, so a test row has training neighbours with almost the same target and inputs; the condition of Bergmeir, Hyndman and Koo fails by construction",
                    "Random forests overfit, and CV always underestimates the error of an overfitted model",
                    "Shuffled CV uses more training rows than the rolling origin, which always improves accuracy",
                    "The rolling-origin evaluation is too pessimistic because it uses an embargo"
                ],
                "correctExplanation": "With overlapping targets the errors of even a correct model are MA(h-1); the model can score well by reproducing its neighbours. Purging reduces the optimism (191 MW with a 1-day gap, 273 MW with 3 days) but quickly removes almost all training rows.",
                "incorrectExplanation": "The optimism comes from the overlap, not from overfitting as such. More training rows alone cannot explain a 59% gap; the training rows are near-duplicates of the test rows. The embargo in the rolling evaluation is a correction for overlap, not a source of pessimism."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Choice of the purge and embargo gap",
                "text": "A model forecasts the mean load of the next 7 days from the 7-day and 28-day trailing moving averages of the load. Folds are contiguous blocks. What gap g should be purged before and embargoed after each test fold?",
                "options": [
                    "g = 0: blocked folds need no gap",
                    "g = 1, since only the adjacent row shares information",
                    "g = 7, the horizon, which is enough in every case",
                    "At least g = 7 for the targets plus the length of the longest input window, 28 days, so that no training target or input overlaps the test period"
                ],
                "correctExplanation": "g >= h removes target overlap; inputs built from moving averages reach back further, so the longest input window is added. Rows right after the fold carry test observations in their inputs, which is why the embargo is needed.",
                "incorrectExplanation": "Blocked folds still overlap at their edges. Adjacent rows are not the only ones sharing target days: with h = 7, six neighbours on each side do. The horizon alone handles targets, not moving-average inputs."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Find the error in the AI answer: a smoothed feature",
                "text": "An assistant asked for 'a strong day-ahead model for the Romanian load' adds the feature df['load'].rolling(3, center=True).mean() to a ridge regression and reports MAE 34 MW, 91.8% below the seasonal naive (414 MW). The same pipeline without the feature has MAE 279 MW. What is the error?",
                "options": [
                    "None: smoothing removes noise and is a legitimate feature",
                    "The window is centred on the target hour, so it contains the target and the following hour, information not available at the origin; the trailing mean y_t, ..., y_{t-2} would be legitimate",
                    "A 3-hour window is too short; a 24-hour centred window would be valid",
                    "The error is in the scaling of the feature, not in the feature itself"
                ],
                "correctExplanation": "center=True attaches to each hour the mean of the hour before, the hour itself and the hour after. As a feature for the target it encodes the target; the 34 MW is a false gain. The legitimate gain of the clean pipeline is 32.6%.",
                "incorrectExplanation": "Smoothing with future values is leakage, not denoising. A centred 24-hour window also contains the target and still gives a false gain (256 MW). Full-sample scaling changes the MAE by only 0.0003% here; the leak is the feature."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The sign of a leak",
                "text": "Diffusion-index forecasts of industrial production with factors from a full-sample PCA have relative MSE (to the AR benchmark) of 1.42, 1.70 and 1.61 at h = 1, 6 and 12 months; with factors re-estimated at each origin, 1.43, 1.73 and 1.58. What is the right conclusion?",
                "options": [
                    "Full-sample factors are legitimate, since they do not improve the forecasts at every horizon",
                    "The leak always makes results look better; the h = 12 value must be a computing error",
                    "A leak is a bias of unknown sign: it moves the result by a few per cent in either direction, so its absence cannot be inferred from the results and it must be prevented by construction",
                    "The full-sample factors are better because they are estimated on more data"
                ],
                "correctExplanation": "The full-sample loadings and standardisation use data up to 2026; the forecasts look slightly better at 1 and 6 months and slightly worse at 12. The audit is of time stamps, not of results.",
                "incorrectExplanation": "A leak that does not improve the result is still a leak. There is no reason for a leak to be favourable at every horizon. Using more data is precisely the problem when the additional data lie after the origin."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Real-time vintages",
                "text": "An AR(3) forecast of monthly industrial production growth is evaluated on 84 ALFRED vintages. Before 2020, its RMSE is 9.61 when fitted on the real-time vintage and 9.31 when fitted on the latest data. What does the comparison show?",
                "options": [
                    "A pseudo-out-of-sample evaluation on revised data overstates the accuracy a forecaster could have achieved, here by 3.3%; revisions of the last published month average 3.77 points",
                    "Real-time data are less accurate measurements, so real-time evaluation should be avoided",
                    "The two evaluations are equivalent, since the same model is used",
                    "The latest data are worse because revisions add noise"
                ],
                "correctExplanation": "A forecast at date t can use only the vintage of date t (Croushore and Stark 2001). The latest vintage contains revisions the forecaster could not see; over all vintages the 2020 shock dominates (15.66 against 15.65), but before 2020 the real-time error is clearly larger.",
                "incorrectExplanation": "The real-time vintage is exactly the information set of the forecaster, so it defines a valid evaluation. The same model gives different forecasts on different vintages. The latest data give the smaller error, not the larger one."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer: selecting on the test set",
                "text": "An assistant reports: 'I tried 40 combinations of lags and regularisation, evaluated each on the 2025-2026 test period, and the best of them clearly beats the seasonal naive. Its test MAE is the out-of-sample accuracy of the model.' Under the AITS protocol, what is wrong?",
                "options": [
                    "Nothing, as long as the test period was not used to fit the parameters",
                    "Only the baseline: the gain should be computed against the naive forecast instead",
                    "40 combinations are too few to find a good model",
                    "The choice among 40 variants was made on the test period, so the best test MAE is biased downwards; hyper-parameters must be chosen on training data, the number of models tried must be reported, and the claim needs a period that played no role in selection"
                ],
                "correctExplanation": "Model selection on the test set is a leak of choices: the minimum of many noisy test errors is optimistic. The protocol decides hyper-parameters on training data only, records the number of models tried and uses a statistical comparison (Chapter 13).",
                "incorrectExplanation": "Selecting among models with the test errors uses the test period even if no parameter is fitted on it. The seasonal naive with the right period is the stronger and correct null. The problem is the selection procedure, not the number of candidates being too small."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Registered before fitting",
                "text": "Which of the following belongs to the elements that the AITS backtest protocol registers before any model is fitted, rather than deciding on training data?",
                "options": [
                    "The hyper-parameters of the model and the scaling of the features",
                    "The target, horizons, origins, test period, baselines (at least naive and seasonal naive) and error measures with their aggregation",
                    "The window type and the refit frequency only",
                    "The choice of the best model among the candidates"
                ],
                "correctExplanation": "Task, origins, horizons, test period, baselines and measures define the comparison and are fixed in advance; features, scaling, hyper-parameters, model choice, window, refit frequency and gap are decided on training data only.",
                "incorrectExplanation": "Hyper-parameters, scaling, window type and refit frequency are decided on training data, not registered as part of the comparison. Choosing the best model is a training-data decision; on the test set it would be selection bias."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Cross-learning in a batched backtest",
                "text": "To save time, a foundation model forecasts 8 consecutive days of the same day-ahead price in one call, with 720 hours of history per day and cross-learning switched on, so that the inputs of a call attend to each other. With Chronos-2 on the French and Belgian prices of 2016, this design gives MAE 4.40 EUR/MWh against 4.33 without cross-learning, a difference that is not significant. What follows for the backtest?",
                "options": [
                    "Nothing: the design does not lower the error, so it cannot contain a leak",
                    "Cross-learning is legitimate here because all 8 days belong to the test period",
                    "The design is leaky whatever its result: the history of a later day holds the realised prices of an earlier day of the call, so cross-learning must be off or each call must hold one forecast origin",
                    "The problem disappears if the 8 days are forecast in random order within the call"
                ],
                "correctExplanation": "With cross-learning, the forecast of day d_i may read the history of a later day d_j, which contains the realised prices of d_i. A leak is defined by the information set, not by its effect: another model or another market may exploit it. Rule: cross-learning off in backtests, or one origin per call; check the library default.",
                "incorrectExplanation": "A leak is a violation of the information set at the origin, whether or not it lowers the error. Belonging to the test period is exactly what makes the realised prices illegitimate. The order of the inputs inside the call does not change what each history contains."
            }
        }
    ]
};
