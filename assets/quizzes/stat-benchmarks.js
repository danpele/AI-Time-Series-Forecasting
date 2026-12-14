// ============================================================
// Chapter 2 quiz bank: Statistical benchmarks at scale and the M competitions (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['stat-benchmarks'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 2,
            "en": {
                "title": "Ratio of means",
                "text": "On the 414 hourly series of M4, the official totals are sMAPE 18.138 and MASE 2.455 for Theta, and 18.383 and 2.395 for Naive2. What is the OWA of Theta, and what does it say?",
                "options": [
                    "0.986: Theta is 1.4% better than Naive2 overall",
                    "1.025: Theta is worse than Naive2 in both measures",
                    "1.006: Theta is slightly better in sMAPE, slightly worse in MASE, and not better than Naive2 overall",
                    "0.897: the OWA of Theta does not depend on the frequency"
                ],
                "correctExplanation": "OWA = (18.138/18.383 + 2.455/2.395)/2 = (0.9867 + 1.0251)/2 = 1.006. The ratios are computed from the totals over all series and horizons; above 1 means worse than Naive2.",
                "incorrectExplanation": "Using one ratio only ignores half of the definition. Theta is better in sMAPE, so it is not worse in both. The value 0.897 is the OWA of Theta on all 100,000 series; on the hourly series it is 1.006, so the OWA depends on the frequency."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Totals and series averages",
                "text": "Why can a few hourly series with very large errors change the official OWA of a method on M4 Hourly?",
                "options": [
                    "OWA is a ratio of means computed once from the totals, so series with large errors dominate the mean sMAPE and MASE",
                    "OWA is the median of the series-level ratios, which is sensitive to outliers",
                    "OWA uses the RMSE, which squares the large errors",
                    "OWA weights each series by its sales in the last 28 days"
                ],
                "correctExplanation": "OWA = (mean sMAPE / mean sMAPE of Naive2 + mean MASE / mean MASE of Naive2)/2. The means are over all series and horizons, so a few series with MASE above 10, as in the official Holt forecasts, move the totals.",
                "incorrectExplanation": "A median would be robust to outliers, and OWA is not a median. OWA uses sMAPE and MASE, not RMSE. Dollar-sales weights belong to the WRMSSE of M5, not to OWA."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "The scale of M5",
                "text": "The RMSSE of M5 divides the mean squared forecast error of a series by an in-sample quantity. Which one, and why is it counted from the first non-zero sale?",
                "options": [
                    "The variance of the series, so that series with high variance count less",
                    "The mean squared error of the seasonal naive forecast with m = 7, because sales have a weekly cycle",
                    "The mean absolute error of the naive forecast, as in MASE",
                    "The in-sample mean squared error of the one-step naive forecast; leading zeros before a product is launched would otherwise shrink the scale"
                ],
                "correctExplanation": "RMSSE_i = [ (1/h) Σ (y - ŷ)² / ((1/(n-1)) Σ (y_t - y_{t-1})²) ]^{1/2}, with the denominator counted from the first non-zero sale. The M5 measure then weights the series by dollar sales.",
                "incorrectExplanation": "The scale is the one-step naive error, not the variance and not the seasonal naive error. MASE uses absolute errors; RMSSE uses squared errors, consistent with forecasting the mean of sales."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Incentives of the M5 score",
                "text": "The WRMSSE of M5 weights the RMSSE of 42,840 series by dollar sales. Which point forecast does a squared-error measure reward on intermittent sales series?",
                "options": [
                    "The median, which is often zero for intermittent series",
                    "The conditional mean of sales",
                    "The 0.9-quantile, to avoid stock-outs",
                    "Any forecast, because the measure is scale-free"
                ],
                "correctExplanation": "Squared error is minimised in expectation by the conditional mean. On intermittent series the median is often zero, which squared errors do not reward.",
                "incorrectExplanation": "The median is rewarded by absolute error, not squared error. A quantile is rewarded by the pinball loss. Being scale-free does not make a measure indifferent to the functional it rewards."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Machine learning in M4 and M5",
                "text": "Pure machine-learning methods lost in M4 and won in M5. Which explanation does the chapter give?",
                "options": [
                    "Neural networks are less accurate than statistical methods on business data in general",
                    "M5 used a measure that favours machine learning",
                    "In M4 the ML methods were mostly fitted to one series at a time; in M5 the winners were global LightGBM models trained on many related series with calendar and price inputs",
                    "M5 had longer horizons, where machine learning is always better"
                ],
                "correctExplanation": "The evidence points to local fitting, not to the method class: with few windows per series a flexible model has high variance; trained across many related series with exogenous inputs, machine learning wins.",
                "incorrectExplanation": "The same networks improve with the number of series they are trained on, so the method class is not the cause. The measure of M5, WRMSSE, is not designed for ML. The horizon of M5 was 28 days and is not the reason."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Transfer of a ranking",
                "text": "A company wants to adopt the winner of the M4 ranking for its daily sales. What does the chapter recommend?",
                "options": [
                    "Adopt the winner: 100,000 series guarantee that the ranking transfers",
                    "Rerun the published benchmarks with the protocol of Chapter 1 on the company data and compare candidates there; the benchmarks transfer, the ranking may not",
                    "Use the method with the lowest OWA on the M4 hourly series",
                    "Avoid all benchmarks, because the M4 series are not company data"
                ],
                "correctExplanation": "The ranking applies to series like those of M4 and to the OWA measure; a decision may need a quantile or a cost. The benchmarks, with their specification, can be rerun on new data under a fixed protocol.",
                "incorrectExplanation": "A large number of series does not make the M4 ranking valid for other data or other measures. The hourly results are a different frequency. Benchmarks are precisely what transfers; dropping them removes the null hypothesis."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "SES as a weighted average",
                "text": "With α = 0.3, what weight does SES give to the observation three periods before the last one?",
                "options": [
                    "0.103 = 0.3 · 0.7³",
                    "0.3, the same as the last observation",
                    "0.7³ = 0.343",
                    "0.027 = 0.3³"
                ],
                "correctExplanation": "The level is ℓ_t = Σ α(1 − α)^j y_{t−j} + (1 − α)^t ℓ_0, so the weights are 0.300, 0.210, 0.147 and 0.103 for j = 0, 1, 2, 3.",
                "incorrectExplanation": "The weights decline geometrically, so older observations do not receive the same weight. The factor (1 − α)^j must be multiplied by α. α^j would make the weights decline far too fast and not sum to one."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Damped trend",
                "text": "A damped-trend model has final states ℓ_n = 100, b_n = 2 and φ = 0.9. What is the long-run limit of its forecasts, and what does Holt forecast at h = 10?",
                "options": [
                    "120.0 and 118.0",
                    "101.8 and 120.0",
                    "118.0 and 111.72",
                    "118.0 and 120.0"
                ],
                "correctExplanation": "The damped forecast converges to ℓ_n + b_n φ/(1 − φ) = 100 + 2 · 0.9/0.1 = 118.0. Holt extrapolates the slope without damping: 100 + 10 · 2 = 120.0 at h = 10.",
                "incorrectExplanation": "101.8 is the one-step damped forecast. 111.72 is the damped forecast at h = 10, not Holt. Swapping the two numbers confuses the damped limit with the undamped line."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Seasonality dropped by AICc",
                "text": "413 of the 414 M4 hourly series pass the seasonality test, yet automatic ETS drops the seasonal component on 122 of them. Which explanation is given in the chapter?",
                "options": [
                    "The seasonality test is wrong on hourly data",
                    "A seasonal model with m = 24 adds 24 initial states and γ, so the penalty grows by about 50, and the numerical search can stop at a poor optimum of the seasonal model",
                    "AICc always prefers models without seasonality",
                    "ETS cannot represent a daily cycle"
                ],
                "correctExplanation": "The penalty 2k grows by about 50 with the seasonal states, and with 25 or more parameters found numerically a poor optimum of the seasonal model can lose to a simple model. Remedies: seasonal adjustment first, or fewer seasonal parameters.",
                "incorrectExplanation": "The test is not the issue: most series are far above its critical limit. AICc selects seasonal forms on most series, so it does not always reject them. Holt–Winters models in ETS do represent a daily cycle."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Same point forecasts",
                "text": "ETS(A,A,N) and ETS(M,A,N) produce the same point forecasts. What differs?",
                "options": [
                    "Nothing: they are two names for the same model",
                    "Only the number of parameters",
                    "The likelihood and the prediction intervals: with multiplicative errors the uncertainty grows with the level",
                    "Only the initial states"
                ],
                "correctExplanation": "Additive and multiplicative error versions of a method share the point forecasts but imply different distributions, hence different likelihoods (and AICc values) and different prediction intervals.",
                "incorrectExplanation": "They are different statistical models, so they are not two names for one model. Their numbers of parameters are the same. The error type, not the initial states, distinguishes them."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Differences in automatic ARIMA",
                "text": "How does the Hyndman–Khandakar algorithm choose the number of ordinary differences d?",
                "options": [
                    "By successive KPSS tests with stationarity as the null, differencing while the null is rejected at 5%, up to d = 2",
                    "By the ADF test with a unit root as the null, differencing while the null is not rejected",
                    "By AICc, comparing models with d = 0, 1 and 2",
                    "By inspecting the autocorrelation plot of the series"
                ],
                "correctExplanation": "The KPSS statistic η = (1/(n² σ²_∞)) Σ S_t² tests stationarity; the series is differenced while H0 is rejected at 5%, at most twice. The seasonal difference D is chosen by a seasonal unit-root test.",
                "incorrectExplanation": "The algorithm uses KPSS, not ADF. AICc cannot compare models with different differencing because the likelihoods refer to different data. Inspecting plots is the manual Box–Jenkins step that the algorithm replaces."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Size of the ARIMA search",
                "text": "With p, q ≤ 5, P, Q ≤ 2 and p + q + P + Q ≤ 5, there are 96 orders for given d and D, and 192 models with and without a constant. How does the stepwise search proceed?",
                "options": [
                    "It fits all 192 models and keeps the one with the smallest AICc",
                    "It fits the 96 orders without a constant only",
                    "It starts from ARIMA(0,d,0)(0,D,0) and adds one term at a time until AICc stops falling",
                    "It starts from four models and moves to one of up to 13 neighbours while the criterion improves, visiting only a small part of the space"
                ],
                "correctExplanation": "The four starting models are (2,d,2)(1,D,1), (0,d,0)(0,D,0), (1,d,0)(1,D,0) and (0,d,1)(0,D,1); the neighbours change one of p, q, P, Q by ±1, p and q together, P and Q together, or the constant.",
                "incorrectExplanation": "Fitting all models is what the stepwise search avoids. The constant is part of the search. The search starts from four models, not one, and can also remove terms."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "ETS against ARIMA on hourly data",
                "text": "On M4 Hourly ARIMA has OWA 0.562 and ETS 0.803, ARIMA is better on 71.0% of the series, and the correlation of log sMAPE is 0.946. What does the chapter conclude?",
                "options": [
                    "ARIMA is better on every series",
                    "Hard series are hard for both, and the seasonal difference, which copies the daily profile, gives ARIMA the advantage on hourly data",
                    "The errors of ETS and ARIMA are unrelated",
                    "ETS is better because it is more flexible"
                ],
                "correctExplanation": "The strong correlation means the difficulty of a series is shared; the seasonal difference (D = 1 for 400 of 414 series) copies yesterday’s profile, whereas ETS must estimate 24 seasonal states and often drops them.",
                "incorrectExplanation": "ARIMA wins on 71.0% of the series, not all of them. A correlation of 0.946 is far from unrelated. ETS has the larger OWA here, so its flexibility does not help."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Theta as SES with drift",
                "text": "Hyndman and Billah (2003) showed that the classic Theta forecast is equivalent to which model?",
                "options": [
                    "SES with drift equal to half the slope of the least-squares line, i.e. ARIMA(0,1,1) with drift",
                    "Holt’s linear trend with β = 1/2",
                    "A damped trend with φ = 1/2",
                    "A linear regression on time"
                ],
                "correctExplanation": "The forecast function is the SES forecast plus ½ b̂₀ (h − 1 + 1/α − (1 − α)^n/α); for large n this is SES plus a drift of b̂₀/2 per step. On M4 Hourly the largest relative difference is 4 × 10⁻¹⁶.",
                "incorrectExplanation": "Holt and the damped trend smooth the slope; Theta keeps the least-squares slope fixed and halves it. A regression on time ignores the smoothed level."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The theta lines",
                "text": "For the classic Theta method, which identity explains the weights 1/2 and 1/2?",
                "options": [
                    "Z_t(2) = 2 Z_t(0)",
                    "The two lines have the same slope",
                    "½ Z_t(0) + ½ Z_t(2) = y_t, so lines 0 and 2 decompose the data exactly",
                    "SES gives weight 1/2 to the last observation"
                ],
                "correctExplanation": "Z_t(θ) = θ y_t + (1 − θ)(A_n + B_n t). With θ = 0 and θ = 2, the average of the two lines is the data, so averaging their extrapolations puts the components back together.",
                "incorrectExplanation": "Line 2 is 2y − line 0, not twice line 0. Line 2 has the same slope as line 0 but twice its curvature around it; that is not why the weights are 1/2. The weight of SES on the last observation is α, not 1/2."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Optimised Theta on hourly data",
                "text": "On M4 Hourly the classic Theta has OWA 1.006, OTM 0.992, DOTM 0.990 and ARIMA 0.562. What limits the Theta variants?",
                "options": [
                    "The value of θ, which should be larger",
                    "The SES parameter α, which is estimated badly",
                    "The number of series",
                    "The fixed multiplicative seasonal indices, estimated once, which miss daily profiles that change over time"
                ],
                "correctExplanation": "Optimising θ gains about 1%; the large gap to ARIMA comes from the seasonal treatment: one fixed profile against a seasonal difference that follows the latest day.",
                "incorrectExplanation": "Estimating θ is exactly what OTM and DOTM do, with small gains. α is estimated by maximum likelihood. The number of series is the same for all methods."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Optimal weight for two forecasts",
                "text": "Two unbiased forecasts have σ₁ = 2, σ₂ = 3 and error correlation ρ = 0.3. What is the optimal weight on the first forecast, and do equal weights beat the better forecast?",
                "options": [
                    "0.766; no: equal weights give error variance 4.150, above the 4 of the first forecast",
                    "0.5; yes: equal weights are always optimal",
                    "0.692; yes: equal weights give 3.485",
                    "0.766; yes: any combination beats both forecasts"
                ],
                "correctExplanation": "w* = (σ₂² − ρσ₁σ₂)/(σ₁² + σ₂² − 2ρσ₁σ₂) = 7.2/9.4 = 0.766, with error variance 3.485. Equal weights give 4.150, worse than the first forecast alone (4).",
                "incorrectExplanation": "Equal weights are optimal only when σ₁ = σ₂. 3.485 is the variance of the optimal, not the equal-weight combination. A combination with poor weights can be worse than the better member."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "The combination puzzle",
                "text": "Why do estimated combination weights often lose to equal weights?",
                "options": [
                    "Equal weights are the optimal weights in most applications",
                    "The weights are estimated from few past errors: their variance adds a term that falls like 1/T, and when the optimal weight is close to 1/2 the gain is too small to pay for it",
                    "Estimated weights are biased towards the worse forecast",
                    "Equal weights use more information"
                ],
                "correctExplanation": "E e_c² = Var(e_c) at w = E ŵ + Var(ŵ) E(e₁ − e₂)². In the simulation with σ₁ = 1, σ₂ = 1.15 and ρ = 0.6, the optimal gain is 3.0%, and the estimated weight loses with T = 10 (9.2% worse) and wins from T = 50.",
                "incorrectExplanation": "Optimal weights are rarely exactly equal; the point is that the gain is small. The issue is variance of the estimate, not a systematic bias towards the worse forecast. Equal weights use less information, which is why they pay no estimation price."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Combinations on M4 Hourly",
                "text": "Among all 127 equal-weight combinations of seven methods on M4 Hourly, what share beats the best single method, ARIMA (OWA 0.562)?",
                "options": [
                    "About half",
                    "All combinations with four or more members",
                    "0.8%: only ARIMA with the seasonal naive (0.558)",
                    "None"
                ],
                "correctExplanation": "Combinations reduce bad outcomes (largest OWA 1.045 for single methods, 1.005 for four) and improve the median, but only 0.8% beat ARIMA; the best is ARIMA + sNaive at 0.558.",
                "incorrectExplanation": "The median combination is far above 0.562. Larger combinations add weaker members. One combination does beat ARIMA, so \"none\" is wrong."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Comb on the hourly series",
                "text": "Over all 100,000 series the official OWA of Comb is 0.898, better than SES, Holt and Damped. On the hourly series it is 1.556. Why?",
                "options": [
                    "An equal-weight average inherits the explosive trends of the official Holt forecasts (OWA 2.749)",
                    "Comb is not defined for hourly data",
                    "The hourly series are too long for combinations",
                    "Comb uses different members on the hourly series"
                ],
                "correctExplanation": "Comb averages SES, Holt and Damped with weights 1/3. On the hourly series the official Holt has MASE above 10 on 119 series; a third of a very large error is still large.",
                "incorrectExplanation": "Comb is defined and computed for all frequencies with the same members. The length of the series does not prevent combination."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "The seasonality test of M4",
                "text": "For H121, n = 700, r₂₄ = 0.917 and Σ_{k<24} r_k² = 7.639. What does the 90% test of the M4 benchmarks decide?",
                "options": [
                    "Not seasonal: r₂₄ must exceed 1.645",
                    "Not seasonal: the series is shorter than 3m",
                    "Seasonal only if r₁ < r₂₄",
                    "Seasonal: the critical limit is 1.645 √((1 + 2 · 7.639)/700) = 0.251 < 0.917"
                ],
                "correctExplanation": "The test compares |r_m| with 1.645 √((1 + 2 Σ_{k<m} r_k²)/n), the Bartlett bound under an MA(m − 1) null; 413 of the 414 hourly series are seasonal.",
                "incorrectExplanation": "The critical value 1.645 multiplies the standard error; it is not compared with r₂₄ directly. 3m = 72 hours, far below 700. The test does not compare r₁ with r₂₄."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Replication of Holt",
                "text": "The replicated Holt on M4 Hourly has OWA 1.045, the official 2.749; the official forecasts have MASE above 10 on 119 series. What is the reason given?",
                "options": [
                    "The replication uses a different model",
                    "Same model, different optimum: the trend parameters come from a numerical search, and many official fits extrapolate a steep slope",
                    "The official results contain a typing error",
                    "The replication uses fewer series"
                ],
                "correctExplanation": "Naive1, sNaive and Naive2 agree exactly and SES and Theta series by series; Holt and Damped agree on 155 and 231 series. A benchmark that depends on an optimiser is reproducible only together with that optimiser.",
                "incorrectExplanation": "The specification is the same ETS(A,A,N) on the adjusted series. The official numbers are consistent with the official forecasts. Both use all 414 series."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "M4 benchmarks on the Romanian load",
                "text": "On the Romanian load, issued at 12:00 for the next day, no M4 benchmark beats the seasonal naive with lag 168 (MASE 0.933). Why do Naive2, SES and Theta do so badly (MASE 1.40–1.62)?",
                "options": [
                    "The load has no daily cycle",
                    "MASE is not defined for the load",
                    "They start from the last deseasonalised value, the load of 11:00, an hour whose day-to-day change averages 13.7% (4.0% at 23:00)",
                    "The training window of 28 days is too long"
                ],
                "correctExplanation": "The level of these methods comes from the last observation before the issue time; at 11:00 it is volatile. With the issue time of a day-ahead market, the weekly copy of the same hour is the stronger forecast.",
                "incorrectExplanation": "The load has a strong daily and weekly cycle. MASE is defined with the seasonal naive scale over 364 days. 28 days is the length of a short M4 series and is not the cause."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Local and global networks",
                "text": "On M4 Hourly the same network has OWA 0.694 when fitted to each series and 0.598 when trained on the windows of 200 series. What explains the difference?",
                "options": [
                    "A series of 700 hours gives 485 training windows for a network with 55,600 weights; trained across series, the network sees tens of thousands of windows and its variance falls",
                    "The global network uses a different architecture",
                    "The global network sees the test data of other series",
                    "Local networks are trained for fewer epochs"
                ],
                "correctExplanation": "N_win = n − L − H + 1 = 700 − 168 − 48 + 1 = 485, and k = (L + 1)u + (u + 1)H = 55,600 for u = 256. The global network beats the local ones from 50 series on.",
                "incorrectExplanation": "The architecture is identical in both cases. Training uses training windows only, never test data. The number of epochs is not the issue; the number of examples per weight is."
            }
        }
    ]
};
