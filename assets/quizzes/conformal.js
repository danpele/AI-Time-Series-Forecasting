// ============================================================
// Chapter 5 quiz bank: Conformal prediction for time series (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['conformal'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "Worked example of the conformal quantile",
                "text": "Ten calibration scores (absolute errors, in MW): 3, 8, 1, 14, 6, 10, 2, 21, 5, 12. What is the split conformal quantile for alpha = 0.2?",
                "options": [
                    "12, the 8th smallest score",
                    "14, the 9th smallest score",
                    "21, the largest score",
                    "3, the 3rd smallest score"
                ],
                "correctExplanation": "The rank is k = ceil((n + 1)(1 - alpha)) = ceil(11 x 0.8) = ceil(8.8) = 9. The sorted scores are 1, 2, 3, 5, 6, 8, 10, 12, 14, 21, so the quantile is 14 MW.",
                "incorrectExplanation": "The rank ceil(n(1 - alpha)) = 8 gives 12 and loses the guarantee: the new score is one of n + 1 exchangeable scores. The level 1 - alpha/2 gives rank 10, although the absolute error already treats both tails. The rank ceil((n + 1) alpha) = 3 confuses the miscoverage level with the coverage level."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Upper bound on the marginal coverage",
                "text": "Split conformal prediction uses n = 99 exchangeable calibration scores, almost surely distinct, and alpha = 0.1. Which statement about the marginal coverage of the next case is correct?",
                "options": [
                    "It lies between 0.90 and 0.91",
                    "It is at least 0.90 and approaches 1 when the forecaster is poor",
                    "It tends to 0.90 as n grows, and no statement holds for a finite n",
                    "It lies between 0.89 and 0.90, because the quantile is estimated from a finite sample"
                ],
                "correctExplanation": "The coverage is at least 1 - alpha and, for distinct scores, at most 1 - alpha + 1/(n + 1) = 0.90 + 1/100 = 0.91. Here k = ceil(100 x 0.9) = 90, so the coverage is exactly 90/100.",
                "incorrectExplanation": "The guarantee holds for every finite n and is a lower bound of 1 - alpha. A poor forecaster produces larger scores and therefore wider intervals with the same coverage: the over-coverage is at most 1/(n + 1) whatever the forecaster."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Minimum size of the calibration set",
                "text": "What is the smallest number n of calibration scores for which the split conformal interval at alpha = 0.05 is finite?",
                "options": [
                    "20",
                    "39",
                    "19",
                    "Any n >= 1, because the rank is capped at n"
                ],
                "correctExplanation": "A finite interval needs k = ceil((n + 1)(1 - alpha)) <= n, that is n >= (1 - alpha)/alpha = 0.95/0.05 = 19. For n = 19 the rank is ceil(20 x 0.95) = 19, the largest score; for n = 18 it is ceil(18.05) = 19 > 18 and the quantile is +infinity.",
                "incorrectExplanation": "The bound is (1 - alpha)/alpha, one less than 1/alpha = 20. The value 39 applies the formula to alpha/2, which the conformal quantile of a single score does not use. Capping the rank at n would return the largest score for small n and lose the coverage guarantee, so the quantile is set to +infinity when k > n."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Coverage given the calibration set",
                "text": "With n = 100 calibration scores and alpha = 0.1, the coverage conditional on the calibration set follows a Beta(n + 1 - l, l) law with l = floor((n + 1) alpha) (Vovk, 2012); its 5% to 95% range is 84.8% to 94.5%. What does this imply?",
                "options": [
                    "The marginal guarantee of 90% fails for n = 100",
                    "The coverage obtained from one calibration set may be, for example, 86%; the 90% is an average over calibration sets",
                    "For each value x of the inputs, the coverage lies between 84.8% and 94.5%",
                    "The range measures the drift between calibration and test data and vanishes for exchangeable data"
                ],
                "correctExplanation": "Here l = floor(10.1) = 10 and the Beta(91, 10) law has mean 91/101 = 0.901, in line with the marginal guarantee. The coverage obtained with one given calibration set is a draw from this law; for n = 1000 the range narrows to 88.4% to 91.5%.",
                "incorrectExplanation": "The Beta law holds under exchangeability and describes the randomness of the calibration set, so it is unrelated to drift and it does not contradict the marginal theorem, which averages over calibration sets. It conditions on the calibration set, which is different from conditioning on the inputs x of the new case."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "A negative threshold in conformalized quantile regression",
                "text": "CQR uses the score s(x, y) = max{q_lo(x) - y, y - q_hi(x)}. For the deciles 0.1 and 0.9 of TimesFM 2.5 on the Romanian load, the threshold learned for 03:00 is -86 MW; the raw interval covers 92.4% at that hour against a nominal 80%. What does the negative threshold do?",
                "options": [
                    "It moves each bound inwards by 86 MW, because the raw interval was too wide at that hour",
                    "It signals a failed calibration: a conformal quantile cannot be negative and is set to zero",
                    "It moves each bound outwards by 86 MW, since only the absolute value of the threshold matters",
                    "It shifts the whole interval down by 86 MW and leaves the width unchanged"
                ],
                "correctExplanation": "The score is negative when y lies inside the raw interval. A conformal quantile of -86 MW means that the required share of calibration outcomes lay at least 86 MW inside both bounds, so the interval [q_lo - q_hat, q_hi + q_hat] is narrowed by 86 MW on each side.",
                "incorrectExplanation": "The CQR score is a signed distance, so its quantile may be negative and the sign is kept: the same threshold is subtracted from the lower bound and added to the upper bound. The correction changes the width symmetrically and leaves the centre of the interval where it was."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer: coverage for every x",
                "text": "An AI assistant writes: \"Split conformal prediction needs exchangeability and no model of the data. With alpha = 0.1 the interval therefore contains the load with probability at least 90% at every hour and for every value x of the inputs.\" What is wrong?",
                "options": [
                    "Split conformal prediction also requires Gaussian forecast errors",
                    "The guaranteed level is 1 - alpha - 1/(n + 1), slightly below 90%",
                    "Exchangeability is insufficient: the theorem requires independent and identically distributed pairs",
                    "The guarantee is marginal; coverage given X = x for every x cannot be guaranteed for every law without infinite intervals"
                ],
                "correctExplanation": "The theorem bounds P(Y in C(X)) over all n + 1 pairs. Barber et al. (2021) show that no method guarantees conditional coverage for every law and continuous inputs without infinite intervals; the practical route is coverage within groups, such as one calibration set per hour.",
                "incorrectExplanation": "The first sentence of the answer is correct: no law is assumed for the errors, exchangeability is weaker than independence and suffices, and the lower bound is 1 - alpha. The error is the step from the marginal statement to a statement for every hour and every x."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Find the error in the AI answer: stationary scores",
                "text": "An AI assistant writes: \"The absolute errors of the price model form a stationary series, so the calibration scores and the new score are exchangeable and the split conformal guarantee applies.\" What is wrong?",
                "options": [
                    "Stationarity is more than is needed: the guarantee holds without any condition on the scores",
                    "Exchangeability also requires the scores to be Gaussian",
                    "Stationarity does not imply exchangeability: for serially dependent scores the joint law depends on their order",
                    "Exchangeability is a condition on the inputs X only, so the behaviour of the scores is irrelevant"
                ],
                "correctExplanation": "Exchangeability requires the joint law to be the same under every permutation; without it the rank of the newest score is not uniform. A stationary autocorrelated series fails it, since neighbouring scores are more alike than distant ones. For the expert model the daily mean score has autocorrelation 0.58 at lag 1 and 0.47 at lag 7, against a band of +/- 0.04 for an independent series.",
                "incorrectExplanation": "The coverage theorem assumes that the calibration pairs and the new pair are exchangeable; it makes no assumption on the marginal law, so Gaussianity plays no role. The scores are functions of the pairs (X, Y), and the proof needs the exchangeability of the scores themselves."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "A fixed calibration set on two markets",
                "text": "The same expert model and the same split conformal design (thresholds calibrated on 2020, kept fixed) are applied to the Romanian and the German-Luxembourg day-ahead prices. From 2021 to 2026 the 90% interval covers 41.1% of the Romanian hours and 47.4% of the German ones; the 0.9 quantile of the scores in 2020 is 13 EUR/MWh in Romania and 15 in Germany-Luxembourg, and 95 and 97 in 2022. Which reading is correct?",
                "options": [
                    "The coverage theorem is contradicted, since it holds for any data",
                    "The law of the scores changed after the calibration year, so calibration and test scores are not exchangeable and the theorem makes no claim",
                    "One year of calibration scores is too few for alpha = 0.1",
                    "The forecaster is misspecified; with a correctly specified model a fixed calibration set would keep its coverage"
                ],
                "correctExplanation": "The guarantee is distribution-free but it assumes exchangeability. In both markets a threshold equal to a quantile of the 2020 scores is far below the scores of the energy crisis, so the new score is no longer a typical member of the calibration set. The failure is larger in Romania because the calibration errors of 2020 were smaller there, while the errors of 2022 were about the same.",
                "incorrectExplanation": "The theorem needs at least (1 - alpha)/alpha = 9 scores for alpha = 0.1, far fewer than one year. It places no condition on the forecaster: a poor model gives wide, valid intervals under exchangeability. The failure comes from the drift of the score law, which violates the assumption of the theorem."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Mass at infinity in the weighted quantile",
                "text": "Weighted conformal prediction with geometric weights w_i = rho^(n + 1 - i) gives the new case the normalised mass 1/(w_1 + ... + w_n + 1), placed at +infinity. Why does rho = 0.9 produce infinite 90% intervals?",
                "options": [
                    "With rho = 0.9 the weights increase with the age of a score, so the oldest scores dominate the quantile",
                    "The coverage-gap bound of Barber et al. (2023) is infinite for every rho below 0.99",
                    "The weighted quantile is defined only when the weights of the scores sum to exactly 1 - alpha",
                    "The weights sum to less than rho/(1 - rho) = 9, so the mass at +infinity exceeds 1/10 and the scores carry less than 0.9 of the mass"
                ],
                "correctExplanation": "The sum 0.9 + 0.9^2 + ... is below 0.9/0.1 = 9, so the new case has mass above 1/(9 + 1) = 0.1. The cumulative weight of the finite scores never reaches 1 - alpha = 0.9 and the infimum in the definition is +infinity.",
                "incorrectExplanation": "Geometric weights decrease with age for any rho below 1. The bound of Theorem 2 is a sum of weights times total variation distances and is never infinite. The quantile is the smallest value at which the cumulative normalised weight reaches 1 - alpha; a small rho leaves too few effective scores for that level."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The coverage-gap bound without exchangeability",
                "text": "Theorem 2 of Barber et al. (2023) states that weighted conformal prediction covers with probability at least 1 - alpha - sum_i w~_i d_TV(S(Z), S(Z^i)), where Z^i is the sequence with the pairs i and n + 1 swapped and w~_i are the normalised weights. Which statement about this bound is correct?",
                "options": [
                    "It certifies the realised coverage, because the total variation distances can be computed from the calibration scores",
                    "It holds only when the pairs are independent",
                    "The gap is zero for exchangeable data whatever the weights, and the distances that enter it are unknown in practice",
                    "It shows that down-weighting old cases is free: smaller weights reduce the gap and leave the quantile unchanged"
                ],
                "correctExplanation": "Each calibration case contributes its weight times the distance between the score vector and the vector with that case swapped with the new one; swapping changes nothing in law under exchangeability, and under drift the gap is small when cases far from the new one have small weights. The bound cannot be evaluated from data, so it guides the choice of weights without certifying coverage.",
                "incorrectExplanation": "The theorem needs fixed weights and a score function fitted on other data, with no assumption on the joint law; independence is used only for the simpler form of Lemma 1. Small weights have a cost: fewer effective scores give a wider and noisier quantile."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Geometric weights and the rolling window",
                "text": "On the day-ahead prices, a rolling calibration window of 364 days covers 72.7% of the hours in 2021, and geometric weights with rho = 0.99 cover 82.7% (nominal 90%). What explains the difference?",
                "options": [
                    "With rho = 0.99 the weight halves every 69 days, so recent crisis scores gain mass faster than in a window with equal weights",
                    "The geometric weights use a larger effective calibration set than the window of 364 days",
                    "The weighted quantile has an exact 1 - alpha guarantee under drift, which the rolling quantile lacks",
                    "The rolling window excludes the most recent scores, which the weights include"
                ],
                "correctExplanation": "A rolling window is the special case with weight 1 on the last 364 scores, so a few weeks of large scores are outweighed by a year of calm ones. Geometric weights concentrate the mass on recent days: the lowest 90-day coverage is 73.6% against 57.5% for the window.",
                "incorrectExplanation": "The geometric weights sum to 96 after one year of daily scores, a smaller effective set than 364, which is the price of the faster reaction. Neither method has an exact guarantee under drift: Theorem 2 of Barber et al. (2023) gives a coverage gap for both. Both include the most recent available scores."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer: residuals of EnbPI",
                "text": "An AI assistant describes EnbPI: \"Fit B = 30 bootstrap models on the T training points. The residual of training point i is |y_i - f(x_i)|, where f is the mean of all 30 models. The (1 - alpha) quantile of the last T residuals gives the half-width, and after each batch of s test points the new residuals replace the oldest ones.\" What is wrong?",
                "options": [
                    "The residual window must stay fixed: replacing old residuals removes the calibration set",
                    "The 30 models must be refitted after every batch of s test points",
                    "EnbPI needs a separate calibration set, so residuals of training points cannot be used at all",
                    "The residual of point i must use only the models whose bootstrap sample did not contain i"
                ],
                "correctExplanation": "The leave-one-out ensemble predictor of point i averages the models fitted on samples without i, so its residual is an out-of-sample error although no calibration split is made. Residuals of models that saw the point understate the forecast errors, as training residuals do in split conformal prediction.",
                "incorrectExplanation": "The sliding residual window with feedback after each batch of s points is part of Algorithm 1 of Xu and Xie (2021), and the models are never refitted at test time. The leave-one-out construction is what allows all the training data to fit the models and to calibrate them."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "The comparison between the two markets",
                "text": "With the same design on both markets, ACI covers 89.8% of the Romanian and 89.6% of the German-Luxembourg hours (nominal 90%), with mean widths of 120 and 114 EUR/MWh; the mean absolute error of the expert model is 25.4 and 24.5 EUR/MWh. The lowest 90-day coverage of ACI is 75.3% in Romania and 76.0% in Germany-Luxembourg. What do the two case studies show together?",
                "options": [
                    "ACI is conditionally valid in the market with the narrower intervals, since its width is closer to the error of the point model",
                    "The long-run coverage of ACI does not depend on the market, while the width follows the error of the point forecast and local shortfalls occur in both",
                    "The agreement of the two coverages shows that the scores of the two markets are exchangeable with each other",
                    "The Romanian intervals are miscalibrated, because a valid 90% interval must have the same width in both markets"
                ],
                "correctExplanation": "Proposition 4.1 of Gibbs and Candes (2021) bounds the long-run miss rate for any data, so both coverages are near 90%. Conformal calibration fixes the coverage; the width reflects the scores, here the larger errors of the Romanian forecasts. In both markets the lowest 90-day window is far below 90%: the guarantee is an average over time.",
                "incorrectExplanation": "Equal coverage at different widths is what calibration produces when the forecast errors differ. No guarantee of ACI is conditional, and the low 90-day windows show local shortfalls in both markets. Similar results on two series say nothing about exchangeability, which concerns the order of the scores within a series."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The guarantee of EnbPI",
                "text": "Which statement describes the coverage result for EnbPI (Xu and Xie, 2021, Theorem 1)?",
                "options": [
                    "Exact finite-sample coverage of at least 1 - alpha for exchangeable data",
                    "Long-run coverage 1 - alpha for any sequence of data, without assumptions",
                    "Approximate coverage, with a gap that vanishes as T grows, for stationary and strongly mixing errors",
                    "Coverage conditional on the inputs, provided the ensemble has at least 30 models"
                ],
                "correctExplanation": "Exchangeability is replaced by stationary, strongly mixing errors and by an estimation error delta_T that tends to zero; the bound has terms of order (log T / T)^(1/3) and delta_T^(2/3). There is no protection against a break in the error law. In the replication on the 2025 load, EnbPI with ridge covers 89.3% at the 90% target and split conformal prediction 85.2%.",
                "incorrectExplanation": "The exact result under exchangeability belongs to split conformal prediction and the assumption-free long-run result to adaptive conformal inference. The theorem of EnbPI is marginal and approximate, exact only as T tends to infinity; the number of models B does not enter its assumptions."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "One update step of adaptive conformal inference",
                "text": "ACI with target alpha = 0.1 and step gamma = 0.01 is at the level alpha_t = 0.08. The outcome at time t falls outside the interval. What is alpha_{t+1}, and how does the next interval change?",
                "options": [
                    "0.071; the next interval uses a higher quantile of the stored scores and is wider",
                    "0.089; the next interval uses a lower quantile of the stored scores and is narrower",
                    "0.081; the level rises slightly after every outcome",
                    "0.070; the level falls by gamma after a miss"
                ],
                "correctExplanation": "alpha_{t+1} = alpha_t + gamma (alpha - err_t) = 0.08 + 0.01 x (0.1 - 1) = 0.071. The interval uses the 1 - alpha_t quantile of the scores, so a lower level widens it.",
                "incorrectExplanation": "A miss must lower the level, since the interval was too narrow; 0.089 reverses the sign. The value 0.081 is the update after a covered outcome, 0.08 + 0.01 x 0.1. The fall after a miss is gamma (1 - alpha) = 0.009, smaller than gamma, which is why one miss is offset by nine covered outcomes when alpha = 0.1."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Find the error in the AI answer: coverage in every month",
                "text": "An AI assistant writes: \"ACI with gamma = 0.005 and alpha_1 = 0.1 satisfies Proposition 4.1 of Gibbs and Candes (2021) without any assumption on the data, so the 90% interval covers about 90% of the days in every month.\" What is wrong?",
                "options": [
                    "Proposition 4.1 requires exchangeable scores, which prices violate",
                    "Proposition 4.1 holds in expectation only, so single sample paths may violate it",
                    "The bound concerns the average miss rate over all T periods and equals 6.0 for T = 30, which does not constrain a month",
                    "The bound applies only to steps gamma above 0.05"
                ],
                "correctExplanation": "The bound (max{alpha_1, 1 - alpha_1} + gamma)/(T gamma) decreases at rate 1/T; for T = 30 it is (0.9 + 0.005)/(30 x 0.005) = 6.0, larger than any possible gap. On the prices ACI covers 89.8% over 2142 days, while monthly coverage ranges from 61.7% to 99.9% and 18 of 71 months are below 85%.",
                "incorrectExplanation": "The proposition makes no assumption on the data or the forecaster, holds with probability one for every T and for every gamma > 0. The same long-run rate is reached by a useless rule, an infinite interval on nine days of ten and an empty set on the tenth, so local coverage must be reported next to the average."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "The step size of adaptive conformal inference",
                "text": "On the price scores, the lowest 90-day coverage of ACI is 62.6% for gamma = 0.0005, 75.3% for gamma = 0.005 and 85.9% for gamma = 0.05. Why is the largest step not simply preferred?",
                "options": [
                    "A larger gamma loosens the bound of Proposition 4.1, which grows in proportion to gamma",
                    "With a large step the long-run miss rate converges to a value different from alpha",
                    "With a large step the level alpha_t stops reacting to the misses",
                    "The level reaches alpha_t <= 0 after runs of misses, where the interval is infinite: 5.6% of the intervals for gamma = 0.05"
                ],
                "correctExplanation": "With gamma = 0.05 the level moves between -0.040 and 0.54. Whenever alpha_t <= 0 the required quantile level is at least 1 and the set is the whole line. The value gamma = 0.005 is the one used by Gibbs and Candes (2021).",
                "incorrectExplanation": "The bound (max{alpha_1, 1 - alpha_1} + gamma)/(T gamma) falls as gamma rises, so the theorem favours large steps and the long-run miss rate converges to alpha for every gamma > 0. The cost of a large step is unstable, at times uninformative intervals; a small step adapts too slowly."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "One update step of quantile tracking",
                "text": "Quantile tracking updates the threshold by q_{t+1} = q_t + eta (err_t - alpha), with err_t = 1{s_t > q_t}. With alpha = 0.1, eta = 4 EUR/MWh and q_t = 50 EUR/MWh, the score s_t = 80 EUR/MWh is observed. What is q_{t+1}?",
                "options": [
                    "80 EUR/MWh",
                    "53.6 EUR/MWh",
                    "49.6 EUR/MWh",
                    "54 EUR/MWh"
                ],
                "correctExplanation": "The score exceeds the threshold, so err_t = 1 and q_{t+1} = 50 + 4 x (1 - 0.1) = 53.6. The step does not depend on the size of the miss, and the threshold is always finite. For scores in [-b, b] the long-run miss rate differs from alpha by at most (b + eta)/(eta T).",
                "incorrectExplanation": "The threshold moves by a fixed step and does not jump to the observed score. A miss raises it by eta (1 - alpha) = 3.6, less than eta; the value 49.6 is the update after a covered outcome, 50 - 4 x 0.1."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Terms of the conformal PID controller",
                "text": "The conformal PID threshold is the sum of the quantile-tracking state, an integrator r_t applied to the accumulated error sum_i (err_i - alpha), and a scorecaster g_{t+1}. Which assignment of roles is correct?",
                "options": [
                    "The proportional term reacts to the last miss; the integrator corrects a miss rate that stays away from alpha and gives long-run coverage for any scorecaster; the scorecaster anticipates predictable changes of the scores",
                    "The proportional term forecasts the next score; the integrator reacts to the last miss; the scorecaster corrects a persistent miss rate",
                    "Long-run coverage comes from the scorecaster, which must therefore forecast the scores accurately; the other two terms are optional refinements",
                    "The integrator reads a quantile of the stored scores at an adaptive level, as ACI does; the other two terms keep that quantile finite"
                ],
                "correctExplanation": "Quantile tracking is the proportional term. The integrator grows without bound while the accumulated error persists, which gives long-run coverage whatever the scorecaster (Angelopoulos, Candes and Tibshirani, 2023, Theorem 1). The scorecaster, the derivative term, forecasts the next score from past scores.",
                "incorrectExplanation": "The scorecaster is not needed for coverage, and a poor forecast of the scores only adds variance to the threshold. The controller moves the threshold itself and reads no quantile of stored scores, which is why it produces no infinite intervals; ACI is quantile tracking applied to the level."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Tests of the sequence of misses",
                "text": "For ACI on the 24 hourly price streams, the test of unconditional coverage (Kupiec, 1995) rejects at the 5% level in 0 of 24 hours, and the independence test (Christoffersen, 1998) rejects in 24 of 24. What do the two results say together?",
                "options": [
                    "The miss rate differs from alpha in every hour, while the misses are serially independent",
                    "The results contradict each other, so one of the tests is misapplied",
                    "The intervals are valid in every period, since the unconditional test is the more demanding of the two",
                    "The overall miss rate is compatible with alpha, but a miss raises the probability of a miss on the next day: the misses cluster"
                ],
                "correctExplanation": "The null hypothesis of the first test is that the miss probability equals alpha; that of the second is that a miss does not change the probability of the next miss (equal miss rates after a cover and after a miss). Both statistics are chi-squared(1) under their null. The PID controller is rejected on independence in 9 of 24 hours.",
                "incorrectExplanation": "The two tests have different null hypotheses, so a correct frequency with dependent misses is a coherent outcome. Long-run coverage constrains the average only; clustered misses mean that coverage is poor in some periods, which the unconditional test cannot detect."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Pooled and hourly thresholds on the load",
                "text": "A rolling-window threshold pooled over the 24 hours covers 88.3% of the day-ahead load overall, but 64.8% at 12:00 and 99.9% at 01:00 (nominal 90%). One threshold per hour gives between 86.3% and 91.0% by hour. What does the comparison show?",
                "options": [
                    "Pooling the scores of different hours destroys the overall coverage",
                    "Calibration by hour achieves conditional coverage for every value of the inputs",
                    "Marginal coverage averages over hours with different error scales; calibration within each hour gives coverage by hour",
                    "The midday hours need a larger miscoverage level alpha than the night hours"
                ],
                "correctExplanation": "One threshold for all hours is too small for the large midday errors and too large for the small night errors; the two failures offset each other in the average. One calibration set per hour gives a marginal guarantee within each hour.",
                "incorrectExplanation": "The pooled overall coverage is close to the target, so the failure is hidden in the average and appears only by hour. Coverage within 24 groups is still weaker than coverage for every x, which no method can guarantee. The remedy keeps alpha and changes the calibration set."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Find the error in the AI answer: feedback for the day-ahead load",
                "text": "An AI assistant proposes for the day-ahead load: \"At 12:00 of day d - 1, issue the intervals for the 24 hours of day d with the ACI update alpha_d = alpha_{d-1} + gamma (alpha - err_{d-1}), where err_{d-1} are the misses of day d - 1.\" What is wrong?",
                "options": [
                    "At 12:00 of day d - 1 the load of that day is observed only until 11:00; the update must use err_{d-2}",
                    "ACI cannot be applied to day-ahead forecasts, because it requires feedback after every hour",
                    "The sign of the update is reversed: a miss should raise the level",
                    "The delay is required for prices only, because the load is observed in real time"
                ],
                "correctExplanation": "The scores available at the issue are those of days up to d - 2; the scores of day d - 1 arrive one day late. Using them gives intervals that cannot be issued and a coverage that is too favourable. The same shift applies to rolling windows and to quantile tracking.",
                "incorrectExplanation": "ACI works with delayed feedback once the update is shifted by one day, and the sign in the answer is correct: a miss lowers the level. The situation of prices is the reverse of the one stated: the prices of day d - 1 are published on day d - 2, so the price scores need no delay."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Pretraining overlap in the zero-shot evaluation",
                "text": "The zero-shot quantiles of Chronos-2, TimesFM 2.5 and TiRex are evaluated on 590 forecast days of the Romanian load and, separately, on the 377 days from 1 November 2025. What is the purpose of the second evaluation?",
                "options": [
                    "The conformal threshold needs 377 days of calibration scores",
                    "The weights of all three models were first released before that date, so none can have seen these targets in pretraining",
                    "The load changed regime on that date, and the earlier days must be excluded from calibration",
                    "Zero-shot models have to be fine-tuned on the earlier days before they are evaluated"
                ],
                "correctExplanation": "A series inside the pretraining corpus would inflate the accuracy and make the intervals optimistic. The last release is that of Chronos-2 on 30 October 2025. On the later targets the raw 80% intervals cover 78.0%, 80.4% and 82.5%, the same picture as on all 590 days (78.6%, 80.6% and 82.7%), so the results are not an artefact of overlap.",
                "incorrectExplanation": "The calibration uses a rolling window of 91 days per hour, unrelated to the 377 days. A zero-shot test uses the models without any training on the target series; the restriction of the period addresses what the published weights can have seen."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer: calibration and model quality",
                "text": "An AI assistant writes: \"After online CQR by hour, the 80% interval of TimesFM 2.5 covers 80.3% and its interval score falls from 1518 to 1462 MW. Since every calibrated model now covers about 80%, calibration has removed the differences between the models.\" What is wrong?",
                "options": [
                    "The interval score cannot fall when the overall coverage is already close to 80%",
                    "Conformal calibration cannot be applied to zero-shot models, which have no training data",
                    "A coverage of 80.3% is above the nominal level, so the calibration over-corrected and the raw interval should be kept",
                    "Equal coverage does not imply equal quality: calibration shifts the bounds and cannot reorder the forecasts"
                ],
                "correctExplanation": "Calibration cannot sharpen the centre, and the width inherits the quality of the quantile model. After calibration Chronos-2 stays first with an interval score of 1197 MW, against 1462 MW for TimesFM 2.5; a poor quantile model gives valid but wide intervals.",
                "incorrectExplanation": "The interval score of TimesFM 2.5 falls because the coverage by hour is repaired, from 60.5% at 12:00 and 92.4% at 03:00 before calibration, although the overall coverage was near 80% already. Calibration needs only past forecasts and outcomes, so it applies to zero-shot models."
            }
        }
    ]
};
