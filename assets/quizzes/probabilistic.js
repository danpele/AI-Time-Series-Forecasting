// ============================================================
// Chapter 4 quiz bank: Probabilistic forecasting: quantiles, distributions and proper scoring rules (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['probabilistic'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "The pinball loss and the quantile",
                "text": "For which forecast q is the expected pinball loss E rho_tau(Y - q) of level tau minimal?",
                "options": [
                    "At the mean of Y, for every tau",
                    "At the tau-quantile of Y, where F(q) = tau",
                    "At the median of Y, for every tau",
                    "At the point where the density of Y equals tau"
                ],
                "correctExplanation": "The derivative of the expected loss is -tau(1 - F(q)) + (1 - tau)F(q) = F(q) - tau, which vanishes at the tau-quantile; the loss is convex in q.",
                "incorrectExplanation": "Only the level 0.5 gives the median, and no level gives the mean in general. The first-order condition is F(q) = tau."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "The newsvendor level",
                "text": "A shortfall of reserve costs 4 per MWh and a surplus costs 1 per MWh. Which quantile of the load forecast minimises the expected cost?",
                "options": [
                    "The 0.8 quantile",
                    "The 0.2 quantile",
                    "The median",
                    "The mean plus one standard deviation"
                ],
                "correctExplanation": "The optimal amount is the quantile c_u / (c_u + c_o) = 4 / 5 = 0.8 of the predictive distribution.",
                "incorrectExplanation": "The level is c_u / (c_u + c_o), with c_u the cost of under-provision: 4 / (4 + 1) = 0.8. The median ignores the asymmetry of the costs."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Worked example of the pinball loss",
                "text": "Observations y = (3, 5, 4, 8, 6), level 0.9. What is the average pinball loss of the forecast q = 7?",
                "options": [
                    "0.78",
                    "0.90",
                    "1.20",
                    "0.38"
                ],
                "correctExplanation": "Four observations lie below 7 and cost 0.1(7 - y) each; y = 8 costs 0.9. The average is 0.38, against 0.78 for the median forecast 5.",
                "incorrectExplanation": "Apply max{tau u, (tau - 1)u} with u = y - q to each observation and average: the losses are 0.40, 0.20, 0.30, 0.90 and 0.10."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Proper scoring rules",
                "text": "What makes a scoring rule proper?",
                "options": [
                    "It has the same units as the observations",
                    "It equals zero for a perfect point forecast",
                    "The expected score is minimised by reporting the true distribution",
                    "It rewards the narrowest forecast"
                ],
                "correctExplanation": "S(G, G) <= S(F, G) for all F: a forecaster minimises the expected score by reporting the true belief G (Gneiting and Raftery, 2007).",
                "incorrectExplanation": "Units and a zero for perfect forecasts are convenient, not the definition. A score that rewards narrowness, such as the linear score, is improper."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "The linear score",
                "text": "Truth N(0, 1), forecast N(0, s^2). The expected linear score -f(y) is -0.282 at s = 1 and -0.391 at s = 0.2. What does this show?",
                "options": [
                    "The linear score is proper and favours s = 0.2",
                    "The linear score is improper: it rewards a forecast that is too sharp",
                    "The CRPS is improper",
                    "Sharper forecasts are always better"
                ],
                "correctExplanation": "A proper score is lowest at the true s = 1. The linear score keeps falling as s shrinks, so it rewards overconfidence.",
                "incorrectExplanation": "The CRPS and the log score are minimised at s = 1; the linear score is not, which makes it improper. Sharpness only helps subject to calibration."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "CRPS of a point forecast",
                "text": "What does the CRPS of a point forecast y_hat (a step distribution function) reduce to?",
                "options": [
                    "The absolute error |y_hat - y|",
                    "The squared error",
                    "Zero",
                    "The pinball loss of level 0.9"
                ],
                "correctExplanation": "With F(z) = 1{z >= y_hat}, the integrand of the CRPS is 1 between y and y_hat and 0 elsewhere: the CRPS is |y_hat - y|.",
                "incorrectExplanation": "The integral of (F(z) - 1{y <= z})^2 over z equals the length of the interval between y and y_hat."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "CRPS and quantiles",
                "text": "How is the CRPS computed from a set of quantile forecasts?",
                "options": [
                    "The mean squared error of the median",
                    "The width of the 90% interval",
                    "The coverage of the central interval",
                    "Twice the average pinball loss over the levels"
                ],
                "correctExplanation": "CRPS = 2 times the integral over tau of the pinball loss; with K equally spaced levels it is approximated by 2/K times the sum of the pinball losses.",
                "incorrectExplanation": "The quantile decomposition CRPS = 2 int rho_tau(y - F^{-1}(tau)) d tau links the CRPS to the pinball loss of every level."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The interval score",
                "text": "What does the interval score of a central (1 - alpha) interval [l, u] add to its width?",
                "options": [
                    "The coverage of the interval",
                    "The squared error of the midpoint",
                    "A penalty 2/alpha times the distance by which y falls outside",
                    "Nothing: it is the width"
                ],
                "correctExplanation": "IS = (u - l) + (2/alpha)(l - y)1{y < l} + (2/alpha)(y - u)1{y > u} (Winkler, 1972): narrow intervals pay for misses.",
                "incorrectExplanation": "The score rewards narrow intervals but charges 2/alpha per unit of miss, which makes the quantiles alpha/2 and 1 - alpha/2 optimal."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "The case of Gneiting, Balabdaoui and Raftery",
                "text": "In their simulation study the ideal, climatological, unfocused and Hamill's forecasters are compared. What do their PIT histograms show?",
                "options": [
                    "Only the ideal forecaster has a flat histogram",
                    "All four are essentially flat",
                    "The climatological histogram is U-shaped",
                    "Hamill's histogram is hump-shaped"
                ],
                "correctExplanation": "All four histograms are essentially flat (bin heights between 0.95 and 1.04 in our replication with 10,000 cases): a flat PIT is necessary, not sufficient.",
                "incorrectExplanation": "The point of the study is that four different forecasters, only one of them ideal, all pass the PIT check."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Scores of the four forecasters",
                "text": "Which ranking of the mean CRPS of the four forecasters of Gneiting, Balabdaoui and Raftery (2007) is correct?",
                "options": [
                    "Ideal < Hamill's < unfocused < climatological",
                    "Climatological < ideal < unfocused < Hamill's",
                    "All four have the same CRPS",
                    "Unfocused < ideal < climatological < Hamill's"
                ],
                "correctExplanation": "Replication: ideal 0.567, Hamill's 0.616, unfocused 0.639, climatological 0.801; Table 5 of the paper: 0.56, 0.61, 0.63, 0.78.",
                "incorrectExplanation": "Proper scores separate the forecasters that the PIT histograms cannot: the ideal one is calibrated and the sharpest."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "The sharpness principle",
                "text": "What does the sharpness principle of Gneiting, Balabdaoui and Raftery (2007) ask for?",
                "options": [
                    "Minimise the width of every interval",
                    "Maximise the coverage of every interval",
                    "Choose the forecast with the flattest PIT histogram",
                    "Maximise the sharpness of the predictive distribution subject to calibration"
                ],
                "correctExplanation": "Sharpness is a property of the forecast alone, calibration a joint property of forecasts and observations; the principle combines them.",
                "incorrectExplanation": "Narrowness without calibration is overconfidence, and a flat PIT alone does not identify the ideal forecaster."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Probabilistic methods on the load",
                "text": "On 681 forecast days of the Romanian load, which method has the lowest mean CRPS?",
                "options": [
                    "Quantile LightGBM (229 MW)",
                    "The Student-t network (228 MW)",
                    "LightGBM with the empirical quantiles of its past errors (217 MW)",
                    "Seasonal naive with past errors (316 MW)"
                ],
                "correctExplanation": "LightGBM + past errors: 217 MW; the four learned laws are close (226 to 229 MW); the seasonal naive is far behind.",
                "incorrectExplanation": "The point model plus its own past out-of-sample errors gives the best distribution on this data."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Coverage of quantile LightGBM",
                "text": "Quantile LightGBM covers 90.5% of its training rows with the 90% interval. What is its coverage on the 681 forecast days?",
                "options": [
                    "90.0%",
                    "65.8%",
                    "88.2%",
                    "99.5%"
                ],
                "correctExplanation": "Only 65.8%: its spread is learned from rows it has already fitted, so the intervals are too narrow on new days.",
                "incorrectExplanation": "In-sample coverage says nothing about new days. Out of sample the intervals of quantile LightGBM are much too narrow."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Under-coverage of the learned intervals",
                "text": "Which explanation of the narrow intervals of quantile LightGBM does the chapter give?",
                "options": [
                    "Flexible learners fit the training noise, so in-sample errors understate the out-of-sample spread",
                    "The pinball loss is improper",
                    "The quantiles were not sorted",
                    "LightGBM cannot use the hour of the day"
                ],
                "correctExplanation": "The point model has an MAE of 64 MW on its training rows and 354 MW on the next 28 forecast days.",
                "incorrectExplanation": "The pinball loss is proper and the quantiles are sorted; the problem is that the spread is learned in-sample."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "PIT histograms on the load",
                "text": "What does a U-shaped PIT histogram of a load forecast indicate?",
                "options": [
                    "The predictive distribution is too wide",
                    "The forecasts are unbiased and calibrated",
                    "The forecasts are biased upwards",
                    "The predictive distribution is too narrow"
                ],
                "correctExplanation": "Too many observations fall in the extreme bins: 34.2% outside the 90% interval of quantile LightGBM.",
                "incorrectExplanation": "A hump means too wide, a slope means bias, a U-shape means too narrow."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Quantile crossing",
                "text": "Quantile LightGBM fits one model per level. What happens before the quantiles are sorted?",
                "options": [
                    "Crossings are impossible with the pinball loss",
                    "Only the linear quantile regression crosses",
                    "Every forecast has at least one crossing (100.0%)",
                    "Crossings raise the CRPS after sorting"
                ],
                "correctExplanation": "Sorting (rearrangement, Chernozhukov et al. 2010) removes them and lowers the CRPS from 235.6 to 229.4 MW.",
                "incorrectExplanation": "Separate models are not tied together; rearrangement never moves the curve farther from the truth."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Gaussian and Student-t outputs",
                "text": "The Student-t network has a much better log score than the Gaussian one, but almost the same CRPS. Why?",
                "options": [
                    "The CRPS is improper",
                    "The log score punishes misses in the tails heavily; the CRPS is less sensitive to the tails",
                    "The Student-t network has a narrower law",
                    "The log score ignores the tails"
                ],
                "correctExplanation": "Log score with the load in MW: 10.05 (Gaussian) against 7.95 (Student-t); CRPS 229 against 228 MW.",
                "incorrectExplanation": "A miss far outside a narrow Gaussian law costs a squared distance in the log score; the Student-t law pays only logarithmically."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Count laws on M5",
                "text": "Around the same mean forecast, which law gives the lower WSPL for the M5 products of store CA_1, department FOODS_3?",
                "options": [
                    "Negative binomial",
                    "Poisson",
                    "Gaussian",
                    "Both are identical"
                ],
                "correctExplanation": "Around the LightGBM mean: 0.296 against 0.356; 98.7% of the products are overdispersed.",
                "incorrectExplanation": "The variance of the sales exceeds the mean; a Poisson law is too narrow in the tails."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Accuracy of the mean and choice of the count law",
                "text": "On M5, does the global LightGBM mean give the lower WSPL than the 28-day mean when both use the negative binomial?",
                "options": [
                    "Yes, always",
                    "They are identical",
                    "The question cannot be answered with the SPL",
                    "No: the 28-day mean gives 0.281 against 0.296"
                ],
                "correctExplanation": "The quality of a probabilistic forecast depends on the whole law, not only on its mean.",
                "incorrectExplanation": "The lowest WSPL comes from the negative binomial around the 28-day mean."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Sample paths and the daily energy",
                "text": "Paths drawn hour by hour and paths of whole past days have the same hourly margins. Which covers the daily energy better?",
                "options": [
                    "Independent hours",
                    "Both cover it equally",
                    "Whole-day paths (87.5% against 36.0%)",
                    "Neither covers it"
                ],
                "correctExplanation": "The errors of adjacent hours have a correlation of 0.93; independent draws cancel in the sum and make the interval far too narrow.",
                "incorrectExplanation": "The marginal laws are the same; the joint law differs, and a sum depends on the correlation."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Multivariate scores",
                "text": "Which score is designed to detect a wrong correlation between the hours of a sample path?",
                "options": [
                    "The CRPS of each hour",
                    "The variogram score",
                    "The pinball loss of the median",
                    "The coverage of each hourly interval"
                ],
                "correctExplanation": "The variogram score compares the differences between hours (Scheuerer and Hamill, 2015): 14.67 for independent hours against 12.24 for whole days.",
                "incorrectExplanation": "Scores of the margins cannot see the dependence between hours."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Find the error in the AI answer: the PIT",
                "text": "An AI assistant writes: \"The PIT histogram of my forecasts is flat, so they are ideal.\" What is wrong?",
                "options": [
                    "A flat PIT is necessary but not sufficient: the climatological forecaster has one too",
                    "Nothing: a flat PIT proves the forecast is ideal",
                    "PIT histograms must be U-shaped",
                    "The PIT applies only to count data"
                ],
                "correctExplanation": "Gneiting, Balabdaoui and Raftery (2007): four forecasters with flat PIT histograms, only one of them ideal; a proper score is needed.",
                "incorrectExplanation": "Calibration does not imply sharpness or the use of the information."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer: in-sample coverage",
                "text": "An AI assistant computes the coverage of 90% intervals on the training rows of quantile LightGBM, finds about 90% and concludes that the intervals are calibrated. What is wrong?",
                "options": [
                    "The coverage should be computed with squared errors",
                    "Nothing: training coverage equals forecast coverage",
                    "Coverage must be 100% to be calibrated",
                    "Calibration must be judged on out-of-sample forecasts"
                ],
                "correctExplanation": "Out of sample the coverage is 65.8%, not 90.5%.",
                "incorrectExplanation": "Fitted values are not forecasts; the flexible model fits its training noise."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Find the error in the AI answer: Poisson sales",
                "text": "An AI assistant writes: \"Retail sales are counts, so a Poisson law is the natural choice for their quantiles.\" What is wrong?",
                "options": [
                    "Counts need a Gaussian law",
                    "Nothing: Poisson is always adequate for counts",
                    "Sales are overdispersed: the variance exceeds the mean, and a negative binomial fits better",
                    "Quantiles of counts cannot be scored"
                ],
                "correctExplanation": "The randomised PIT of Poisson is U-shaped (end bins 1.92 and 1.59).",
                "incorrectExplanation": "The Poisson variance equals the mean, which is too small for overdispersed sales."
            }
        }
    ]
};
