// ============================================================
// Chapter 14 quiz bank: Forecasting in practice: hierarchies, intermittent demand, decisions and deployment (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['practice'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "Summing matrix",
                "text": "In a hierarchy with n series and m bottom-level series, what does the summing matrix S do?",
                "options": [
                    "It maps the n base forecasts to the m bottom forecasts",
                    "It maps the m bottom-level values to all n series",
                    "It contains the error covariances of the n series",
                    "It sums the forecast errors over the horizons"
                ],
                "correctExplanation": "y_t = S b_t: each row of S adds up the bottom series that make one aggregate (or picks one bottom series).",
                "incorrectExplanation": "S has n rows and m columns of zeros and ones: it aggregates the bottom level, it does not reconcile."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Unbiased reconciliation",
                "text": "Reconciled forecasts are S G times the base forecasts. Which condition keeps them unbiased when the base forecasts are unbiased?",
                "options": [
                    "G S = I_n",
                    "G is diagonal",
                    "S G S = S",
                    "G sums to one in every row"
                ],
                "correctExplanation": "S G S = S makes S G a projection onto the coherent subspace (Panagiotelis et al. 2021).",
                "incorrectExplanation": "The condition involves S on both sides of G; top-down forecasts violate it."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "MinT formula",
                "text": "What is the MinT reconciliation matrix G for an error covariance W?",
                "options": [
                    "(S' W⁻¹ S)⁻¹ S' W⁻¹",
                    "S (S' S)⁻¹ S'",
                    "W S (S' W S)⁻¹",
                    "(0  I_m)"
                ],
                "correctExplanation": "Minimising the trace of S G W G' S' subject to S G S = S gives the GLS form (Wickramasuriya et al. 2019).",
                "incorrectExplanation": "S (S'S)⁻¹ S' is the OLS projection of all series, (0 I_m) is bottom-up."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Shrinkage of the covariance",
                "text": "The tourism hierarchy has 555 series and windows of 96 months. Why does MinT use a shrinkage estimator of W?",
                "options": [
                    "To make the forecasts non-negative",
                    "Because the errors are not normal",
                    "To give bottom series more weight than aggregates",
                    "The sample covariance is singular when n exceeds the number of observations"
                ],
                "correctExplanation": "With n = 555 > T = 96 the sample covariance cannot be inverted; the shrinkage intensity averaged 0.76 here.",
                "incorrectExplanation": "The problem is invertibility of a 555 x 555 matrix estimated from 96 months."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Bottom-up at the top",
                "text": "With ETS base forecasts, bottom-up changes the average RMSE of the national tourism total by +5.8% (horizons 1–12). Why?",
                "options": [
                    "Bottom-up is biased",
                    "Noisy bottom series add their errors, and the clear signal of the total is ignored",
                    "The national total has no seasonality",
                    "The bottom series are coherent"
                ],
                "correctExplanation": "MinT(Shrink), which uses all base forecasts, changes it by -0.8%.",
                "incorrectExplanation": "Bottom-up is unbiased when the bottom forecasts are; its problem is variance at the top."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Top-down below the top",
                "text": "Top-down with average historical proportions changes the bottom-level RMSE by +12.5%. What is the reason?",
                "options": [
                    "It uses too many base forecasts",
                    "It needs the covariance of the errors",
                    "Fixed historical shares cannot follow the different trends and seasons of the bottom series",
                    "It is the same as OLS"
                ],
                "correctExplanation": "Each bottom forecast is a fixed share of the total forecast; diverging bottom series are missed.",
                "incorrectExplanation": "Top-down uses one base forecast only, the total."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "MinT on the tourism data",
                "text": "On how many of the 8 levels of the tourism structure is MinT(Shrink) the most accurate method over horizons 1–12?",
                "options": [
                    "7",
                    "0",
                    "1",
                    "4"
                ],
                "correctExplanation": "Bottom level: -1.8%, national level: -0.8% against the ETS base forecasts.",
                "incorrectExplanation": "Read the table of percentage changes by level."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Demand classes",
                "text": "A product sells on average every 3 days (ADI = 3) with a CV² of non-zero sizes of 0.2. Which class of Syntetos, Boylan and Croston (2005)?",
                "options": [
                    "Smooth",
                    "Erratic",
                    "Lumpy",
                    "Intermittent"
                ],
                "correctExplanation": "ADI ≥ 1.32 and CV² < 0.49: intermittent.",
                "incorrectExplanation": "The cut-offs are ADI 1.32 and CV² 0.49."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Bias of Croston",
                "text": "Why does the Croston forecast z/p overestimate the mean demand?",
                "options": [
                    "The size z is biased",
                    "The expectation of the ratio exceeds the ratio of the expectations (Jensen)",
                    "Croston ignores zeros",
                    "The smoothing constant is too small"
                ],
                "correctExplanation": "E[1/p̂] > 1/E[p̂]; SBA multiplies by (1 − α/2) (Syntetos and Boylan 2001, 2005).",
                "incorrectExplanation": "The bias comes from dividing by a smoothed, random interval."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "TSB and obsolescence",
                "text": "A product stops selling. What does TSB do that Croston does not?",
                "options": [
                    "It raises the size estimate",
                    "It switches to a Poisson model",
                    "It lowers the probability of demand in every period without a sale",
                    "It stops forecasting"
                ],
                "correctExplanation": "TSB updates the demand probability every period, so the forecast decays (Teunter, Syntetos and Babai 2011).",
                "incorrectExplanation": "Croston only updates after a demand, so its forecast stays at the last rate."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "The zero forecast and MAE",
                "text": "For a product with P(demand = 0) above one half, which point forecast minimises the expected absolute error?",
                "options": [
                    "Zero",
                    "The mean demand",
                    "The Croston forecast",
                    "The 0.9 quantile"
                ],
                "correctExplanation": "The MAE is minimised by the median, which is zero here (Kolassa 2016); such a forecast never triggers an order.",
                "incorrectExplanation": "Absolute error → median; squared error → mean."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Foundation models on M5",
                "text": "On the 823 M5 products, which point forecast had the lowest MASE?",
                "options": [
                    "TSB",
                    "Chronos-3 base (median)",
                    "The zero forecast",
                    "Seasonal naive"
                ],
                "correctExplanation": "MASE: Chronos-3 base 0.907, TSB 1.017, zero 1.194.",
                "incorrectExplanation": "Compare the MASE values on the point-forecast chart."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Over-dispersion",
                "text": "Which count distribution had the worst log score on the M5 products in every demand class?",
                "options": [
                    "Zero-inflated negative binomial",
                    "Negative binomial by maximum likelihood",
                    "Negative binomial with the TSB rate",
                    "Poisson with the TSB rate"
                ],
                "correctExplanation": "Log score: Poisson 2.48, ZINB 1.80 (lower is better). Poisson has variance equal to the mean.",
                "incorrectExplanation": "Retail counts are over-dispersed: the variance exceeds the mean."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Critical fractile",
                "text": "A unit short costs 4 EUR of lost margin, a unit left over 1 EUR. Which quantile of the demand forecast is the optimal order?",
                "options": [
                    "0.2",
                    "0.5",
                    "0.8",
                    "0.25"
                ],
                "correctExplanation": "τ = c_u / (c_u + c_o) = 4/5 = 0.8 (Arrow, Harris and Marschak 1951).",
                "incorrectExplanation": "The fractile is the cost of a shortage over the sum of both costs."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Newsvendor and pinball loss",
                "text": "The newsvendor cost of an order q equals which score of the quantile forecast q?",
                "options": [
                    "(c_u + c_o) times the pinball loss at τ = c_u/(c_u + c_o)",
                    "The squared error",
                    "The MASE",
                    "The log score"
                ],
                "correctExplanation": "c_u (y − q)⁺ + c_o (q − y)⁺ = (c_u + c_o) ρ_τ(y − q).",
                "incorrectExplanation": "The cost is linear on both sides with different slopes: a pinball loss."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Point forecast as an order",
                "text": "At τ = 0.9, ordering the rounded TSB point forecast cost 49.9 thousand USD over 28 days. Ordering the Chronos-3 base 0.9 quantile cost 28.8 thousand. Why the gap?",
                "options": [
                    "TSB is biased upwards",
                    "A mean forecast is not the quantile the costs require",
                    "Chronos-3 base saw the test data",
                    "Rounding errors"
                ],
                "correctExplanation": "The order must be the 0.9 quantile; a mean forecast orders too little when shortages are expensive.",
                "incorrectExplanation": "The gap comes from the target of the forecast, not from rounding."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Inputs of a battery schedule",
                "text": "A battery charges in the cheapest hours and discharges in the dearest. What property of the day-ahead forecast matters most?",
                "options": [
                    "The mean level of the day",
                    "The forecast of the first hour",
                    "The MAE over the year",
                    "The ranking of the hours within the day"
                ],
                "correctExplanation": "A forecast shifted by a constant gives the same schedule: the order of the hours decides the profit.",
                "incorrectExplanation": "The schedule is invariant to a common shift of all hourly prices."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Accuracy against value",
                "text": "In France 2016, LightGBM had a lower MAE than the naive forecast (4.97 against 5.96 EUR/MWh). Its battery captured 77.2% of the perfect-foresight profit. What did the naive capture?",
                "options": [
                    "67.2%",
                    "50.0%",
                    "88.7%",
                    "100%"
                ],
                "correctExplanation": "The naive copies yesterday’s shape; a model that flattens the daily shape can be accurate and earn less.",
                "incorrectExplanation": "Lower MAE did not give more profit for this model."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Testing profit differences",
                "text": "Chronos-3 base earned the most in Romania; against Chronos-2 the HLN-corrected DM test on daily profits gave p = 0.44. What follows?",
                "options": [
                    "The two are not separated by this test on these days",
                    "They are equally profitable",
                    "Chronos-2 is better",
                    "The DM test cannot be applied to profits"
                ],
                "correctExplanation": "Not significant means not separated from noise, not equal.",
                "incorrectExplanation": "A non-significant test does not establish equality."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "CUSUM allowance",
                "text": "In S_t = max(0, S_{t−1} + z_t − k), what does the allowance k set?",
                "options": [
                    "The false-alarm threshold",
                    "Half the shift in the mean (in standard deviations) the chart is tuned to detect",
                    "The smoothing constant",
                    "The reference period"
                ],
                "correctExplanation": "k is usually half the shift to detect; h is the threshold (Page 1954).",
                "incorrectExplanation": "h is the threshold; k is subtracted at each step."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Re-estimating the reference",
                "text": "Without re-estimating the 2020 reference after an alarm, the CUSUM on the Romanian expert model raised 688 alarms. Why is that useless?",
                "options": [
                    "The chart was too slow",
                    "The ARL₀ is too short",
                    "After a lasting change every day exceeds the old reference, so alarms no longer carry information",
                    "The model was retrained every day"
                ],
                "correctExplanation": "With re-estimation after each alarm the monitor raised 69 alarms, grouped in 2021–2022 and 2026.",
                "incorrectExplanation": "A permanent level shift makes the old reference irrelevant."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Carbon of a forecast",
                "text": "How is the carbon cost of running a forecaster estimated in this chapter?",
                "options": [
                    "From the number of model parameters",
                    "From the size of the training data",
                    "From the price of the cloud instance",
                    "Run time × assumed power × carbon intensity of the grid"
                ],
                "correctExplanation": "Power 40 W (assumption), carbon intensity 250.75 gCO2e/kWh, Romania 2025 (Ember via Our World in Data).",
                "incorrectExplanation": "Energy = time × power, emissions = energy × grid intensity (Lacoste et al. 2019)."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Find the error in the AI answer (1)",
                "text": "An AI assistant writes: \"For products that rarely sell, use a forecast of zero: it has the lowest MAE, so it is the best forecast for stock control.\" What is the error?",
                "options": [
                    "The MAE rewards the median, which is zero; a zero forecast never places an order, so the score does not match the decision",
                    "A zero forecast has the highest MAE",
                    "MAE cannot be computed with zeros",
                    "Stock control uses the RMSSE only"
                ],
                "correctExplanation": "On M5 the zero forecast even has MASE 1.194; for orders, compare quantiles at the critical fractile.",
                "incorrectExplanation": "Check which statistic the MAE rewards and what an order needs."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Find the error in the AI answer (2)",
                "text": "An AI assistant writes: \"TimesFM-3 has the lowest error on our data, so we will deploy it in our trading product.\" What is missing?",
                "options": [
                    "Nothing",
                    "Its licence: the TimesFM Non-Commercial License does not allow commercial use",
                    "TimesFM-3 cannot forecast prices",
                    "A larger context window"
                ],
                "correctExplanation": "Chronos-2, Chronos-3 and TiRex-2 are Apache 2.0; TimesFM-3 rows are research results only.",
                "incorrectExplanation": "Read the model card and the licence before deployment."
            }
        }
    ]
};
