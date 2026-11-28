<!--
Course text of the web version, Chapter 5 (EN). Inserted into the page by latex/build_web_lecture.py.
Format: # section title (introduction), ## slide title {h=hash} (text), @after (text after the live block), ## @end (summary).
Numbered equations: $$ ... $$ {#eq:label}, reference @eq:label. Citations: @Key -> Author (year), [@Key] -> (Author, year).
Current hashes: python3 latex/build_web_lecture.py 5 --hashes
-->

## @intro

@epigraph GibbsCandEs2021
> While previous conformal inference methods rely on the assumption that the data points are exchangeable, our adaptive approach provably achieves the desired coverage frequency over long-time intervals irrespective of the true data generating process.

@portrait photos/ch5_candes.jpg | Emmanuel Candès | Photo: Cmichel67 (2026); CC BY-SA 4.0; Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Emmanuel_Cand%C3%A8s_in_2026_02.jpg

@text
Chapter 4 ended with a result on calibration. The 90% interval of quantile LightGBM, a flexible model trained with the correct loss, covered far fewer than 90% of the hourly loads out of sample, while a much simpler construction, the point forecast combined with the quantiles of its own past out-of-sample errors, came close to the nominal level. A forecast interval is used to size reserves, to set risk limits and to trigger alarms, and an interval whose stated level cannot be trusted is of little use for any of these.

Conformal prediction turns the simple construction into a method with a theorem. It takes any forecaster, measures its errors on cases the forecaster has not seen, and widens the forecast by a quantile of those errors. If the past cases and the new case are exchangeable, the resulting interval covers the outcome with probability at least $1-\alpha$, whatever the law of the data and whatever the quality of the forecaster. No model of the data is required.

Time series are the setting in which the assumption is least plausible. Errors drift when the market changes, they cluster in volatile periods, and the forecaster itself is refitted. On the Romanian day-ahead electricity prices, a 90% interval calibrated once on the errors of 2020 covered 41.1% of the hourly prices between 2021 and 2026. The chapter explains why the guarantee fails, presents the repairs proposed in the literature (weighted calibration, the ensemble method EnbPI, adaptive conformal inference, quantile tracking and conformal PID control), states what each of them guarantees, and compares them on Romanian electricity prices and load, NVIDIA and Bitcoin.

@chart drift
Daily mean Romanian day-ahead price, 7-day average, with the calibration year 2020 shaded (top), and coverage of the 90% split conformal interval calibrated on 2020, in a centred 90-day window (bottom). The interval covers 60.4% of the hours in 2021, 21.7% in 2022 and 41.1% over the whole test period from 2021 to 2026.

@goals
- **State** the split conformal guarantee, with its assumption, its proof and its limits: marginal, conditional and training-conditional coverage.
- **Explain** why forecast errors of time series are not exchangeable, and bound the coverage gap of weighted conformal prediction by total variation distances.
- **Apply** EnbPI, adaptive conformal inference, quantile tracking and conformal PID control with the specifications of Xu and Xie (2021), Gibbs and Candès (2021) and Angelopoulos, Candès and Tibshirani (2023).
- **Evaluate** intervals under drift with local coverage, coverage by group, width, the interval score and the Kupiec and Christoffersen tests of the misses.
- **Calibrate** the zero-shot quantiles of a foundation model with online conformalized quantile regression, and compare the result with a trained model.

@plan
- Split conformal prediction | Scores, the conformal quantile, the coverage theorem and its proof, conformalized quantile regression, marginal and conditional coverage.
- Exchangeability and its failure | A fixed calibration set on electricity prices through the energy crisis, weighted conformal prediction and the coverage-gap bound.
- Case study: EnbPI | The bootstrap ensemble with leave-one-out residuals of Xu and Xie, replicated on the Romanian hourly load.
- Case study: adaptive conformal inference | The update of the miscoverage level of Gibbs and Candès, its long-run bound, and the replication on NVIDIA and Bitcoin.
- Quantile tracking and conformal PID control | Feedback applied to the threshold itself, with an integrator and a forecaster of the scores.
- Case study: Romanian day-ahead prices | Seven methods on the same scores: coverage, width, interval score, local coverage, regimes, tests of the misses.
- Case study: German–Luxembourg day-ahead prices | The same design on a second market, and a comparison of the two markets.
- Day-ahead load and foundation-model quantiles | Delayed feedback and thresholds by hour on the load; zero-shot deciles of Chronos-2, TimesFM 2.5 and TiRex, calibrated by hour.
- AI for scientific discovery | Which guarantee matters for a decision, and what the human checks in an assistant's claim of coverage.

## Today's question {h=d54a43a1}
The question of the chapter is whether a forecast interval can be trusted, that is, whether an interval announced at 90% contains the outcome in about 90% of the cases. Chapter 4 showed that the answer depends on how the interval was built. The spread that quantile LightGBM learned on its training rows was too small for new days, whereas the past out-of-sample errors of the point forecast described the new errors well.

Conformal prediction formalises the second route. The forecaster is treated as given, its errors on cases outside the training set are collected, and a quantile of these errors calibrates the interval. The reward is a coverage guarantee that requires no model of the data. Its single assumption is exchangeability, a symmetry condition on the calibration cases and the new case.

Forecast errors of time series violate that condition, and most of the chapter is about what can be done then. Weighted, adaptive and ensemble versions of conformal prediction restore coverage under drift, each with a guarantee of a different kind. All of them are tested on real series: Romanian day-ahead electricity prices, the Romanian load, and the volatility of NVIDIA and Bitcoin.

## Roadmap of the chapter {h=c630802e}
The chapter has three parts. The first section presents the guarantee and its assumption: split conformal prediction, exchangeability and the coverage theorem with its proof.

The next four sections treat the failure of the assumption in time series and the repairs. Section 2 documents the failure on electricity prices and introduces weighted calibration with the coverage-gap bound of @BarberEtAl2023. Sections 3 and 4 are case studies of two landmark papers, EnbPI of @XuXie2021 and adaptive conformal inference of @GibbsCandEs2021, each replicated with its published specification. Section 5 presents quantile tracking and conformal PID control.

The last part is evidence and application. Sections 6 and 7 are two case studies that run all methods on the same scores, first on the Romanian and then on the German–Luxembourg day-ahead prices. Section 8 treats the day-ahead load and calibrates the quantiles of three foundation models, and Section 9 discusses how AI tools fit into research on the open question of the chapter.

## Prerequisites for Today (1/2) {h=8d95c87a}
The load forecasts follow the day-ahead protocol of Chapter 1. A forecast is issued at 12:00 of day $d-1$ for the 24 hours of day $d$, the origins roll forward day by day, and no information from the test period enters the features, the scaling or the model selection. The same discipline will apply to calibration: every threshold of this chapter is computed from scores that were known at the issue time.

Two forecasters are taken from earlier chapters. The pooled LightGBM of Chapter 3 gives the point forecast, and the 19 quantile models of Chapter 4 give the quantile forecast; both are fitted on a sliding window of 364 days and refitted every 28 days. Foundation models, introduced in Chapter 1, are networks pretrained on many series and applied to the target series without any training on it.

## Prerequisites for Today (2/2) {h=8fca37ff}
From Chapter 4 the chapter uses the central $(1-\alpha)$ interval $[q_{\alpha/2}, q_{1-\alpha/2}]$, the notions of coverage and sharpness, the pinball loss and the interval score. Coverage is the share of outcomes inside the interval, and sharpness is the narrowness of the interval; a good interval forecast is as narrow as possible among those with the correct coverage.

The proofs rest on order statistics. The $k$-th smallest of $n$ values is written $s_{(k)}$. If $n$ values are independent draws from a continuous law, the rank of any one of them among all $n$ is uniform on $\{1,\dots,n\}$, because no position is privileged. Conformal prediction needs only this symmetry.

The case study of Section 4 uses the GARCH(1,1) model of TSA, Chapter 5, and its one-step forecast of the conditional variance.

## Learning outcomes {h=8116cc93}
The first two outcomes are theoretical. A reader should be able to state the split conformal guarantee with its assumption, reproduce its proof and name its limits, and should be able to explain why time series violate exchangeability and how the coverage gap of weighted conformal prediction is bounded.

The other outcomes are applied. They cover the use of EnbPI, adaptive conformal inference (ACI), quantile tracking and conformal PID control with the specifications of @XuXie2021 and @GibbsCandEs2021; the evaluation of intervals under drift by local coverage, width, the interval score and tests of the sequence of misses; and the calibration of the zero-shot quantiles of a foundation model on the Romanian load.

## Data used in this chapter {h=ba58508f}
Four data sets carry the chapter. The hourly Romanian day-ahead electricity price, from 1 October 2018 to 12 November 2026, is published by Energy-Charts (Fraunhofer ISE) from the ENTSO-E transparency data. It contains the energy crisis of 2021 to 2023 and serves to study drift with every method. The hourly day-ahead price of the Germany–Luxembourg bidding zone over the same period, published by Energy-Charts from the data of Bundesnetzagentur, SMARD.de, is the subject of a second case study with the same design. The hourly Romanian load from 1 January 2023, from Energy-Charts and the ENTSO-E transparency data, is used for split conformal prediction, EnbPI and the foundation models. The daily open prices of NVIDIA, from 22 January 1999, and of Bitcoin, from 17 September 2014, come from EODHD and are used for adaptive conformal inference.

Every interval in the chapter is evaluated out of sample. The scores that calibrate the interval of a target day come from days before that day, and for the day-ahead load from days whose outcomes were already observed when the forecast was issued.

## Origins of conformal prediction {h=d6012007}
Conformal prediction was developed from the late 1990s by Vovk, Gammerman and Shafer at Royal Holloway, University of London, whose Founder's Building is shown in the photograph. Their monograph [@VovkGammermanShafer2005] constructs prediction sets with a guaranteed error rate.

The split, or inductive, version of @PapadopoulosEtAl2002 is the one used in this chapter. The data are divided once into a training set and a calibration set, the guarantee is obtained from the calibration set alone, and the model is not refitted. @LeiEtAl2018 analysed this version for regression. Two tutorials give accessible introductions: @ShaferVovk2008 and @AngelopoulosBates2023.

# Split conformal prediction
The first section answers the question of how a 90% interval can be made to cover 90% of the time. It starts from the interval of quantile LightGBM that failed in Chapter 4, calibrates it on the Romanian load, and then develops the theory behind the calibration: exchangeability, nonconformity scores, the conformal quantile, the coverage theorem with its proof, and the distinction between marginal and conditional coverage.

## Calibration of an interval forecast {h=8a2d2808}
The starting point is the interval $[\hat q_{0.05}, \hat q_{0.95}]$ of quantile LightGBM for the day-ahead load. Chapter 4 showed that it is too narrow out of sample: the model learns its spread on rows it has already fitted, and the spread of its errors on new days is larger.

The idea of calibration is to measure this deficit on past forecasts. For each past forecast one records by how much the outcome fell outside the interval, or how far inside it stayed. A quantile of these recorded distances is then added to both bounds of every new interval. If the new forecasts miss in the same way as the past ones, the widened interval has the required coverage. The rest of the section makes "in the same way" precise and proves the claim.

## Quantile LightGBM intervals before and after split conformal {h=50ebffb0}
The chart shows the 90% interval of quantile LightGBM for the day-ahead load before and after calibration. The left panel displays one week of October 2026: the inner band is the raw interval, the outer band the calibrated one, and the line is the observed load. The right panel gives the coverage of both intervals for each month of the test period, with the nominal 90% as a dashed line.

The calibration uses 182 days, and the test period runs from 2 July 2025 to 12 November 2026. On the left, the reader should look at how often the observed load leaves each band; on the right, at the distance of each monthly coverage from the dashed line and at its variation from month to month.

## Interpretation of the calibration {h=029eaf44}
The raw interval covers 67.5% of the test hours, with monthly coverage between 56.6% and 79.7%, and has a mean width of 708 MW. In no month does it approach the nominal level. After calibration each bound is moved outwards by 339 MW, the coverage rises to 92.9%, and the monthly coverage lies between 85.6% and 98.2%.

Coverage is obtained at the price of width: the mean width of the calibrated interval is 1387 MW, almost twice that of the raw interval. Whether the exchange is worthwhile is decided by a proper score. The interval score of Chapter 4 charges the width and, with a penalty, every miss. It falls from 2142 MW for the raw interval to 1725 MW for the calibrated one, so the wider interval is the better forecast. The apparent sharpness of the raw interval is more than offset by the penalties for its misses.

## Prediction sets and the coverage target {h=9fe816d4}
The formal setting uses pairs $Z_i = (X_i, Y_i)$, $i = 1, \dots, n+1$, where $X_i$ collects the inputs of forecast $i$ and $Y_i$ is its target. The first $n$ pairs are observed, and $Y_{n+1}$ is to be predicted from $X_{n+1}$. A prediction set $\hat C_n(x)$ is a set of candidate values for $Y_{n+1}$ built from the first $n$ pairs; in this chapter it is always an interval.

The target property is marginal coverage at level $1-\alpha$,

$$ P\left(Y_{n+1} \in \hat C_n(X_{n+1})\right) \ge 1 - \alpha , $$ {#eq:marginal}

where $\alpha$ is the miscoverage level, $\alpha = 0.1$ for a 90% interval. The probability in @eq:marginal is taken over all $n+1$ pairs: the calibration data are random, and so is the new case. The statement is therefore about the procedure averaged over the data it may receive and the cases it may be asked about. It does not say that the coverage is $1-\alpha$ for a particular input $x$ or for a particular calibration set, a distinction taken up at the end of the section.

## Exchangeability {h=06a82225}
The pairs $Z_1, \dots, Z_{n+1}$ are exchangeable if their joint law is invariant under every permutation $\pi$ of the indices, $(Z_1, \dots, Z_{n+1}) \overset{d}{=} (Z_{\pi(1)}, \dots, Z_{\pi(n+1)})$. The order in which the pairs are listed then carries no information. Independent draws from one law are exchangeable, but the condition is weaker than independence: draws without replacement from a finite population are dependent and still exchangeable.

The consequence used by conformal prediction is a statement about ranks. If the pairs are exchangeable, any fixed function of them yields exchangeable values, and among $n+1$ exchangeable values each is equally likely to be the smallest, the second smallest, and so on. The rank of the last value among all $n+1$ is therefore uniform, apart from ties. The whole theory rests on this fact. No assumption is made on the law of $Z_i$, and none on the forecasting model.

## Nonconformity scores {h=58c98c47}
A nonconformity score $s_i = s(X_i, Y_i)$ measures how badly a forecast fits its outcome; a larger score means a worse fit. The simplest choice for a point forecast $\hat f$ is the absolute residual $s(x,y) = |y - \hat f(x)|$. A scaled residual $s(x,y) = |y - \hat f(x)|/\hat\sigma(x)$ divides by a forecast $\hat\sigma(x)$ of the error scale, so that a given absolute error counts for less where large errors are expected. The choice of the score determines the shape of the prediction set, constant width for the absolute residual and width proportional to $\hat\sigma(x)$ for the scaled one.

One condition is essential. The score function must be fixed before the calibration scores are computed, which means that $\hat f$ and $\hat\sigma$ are fitted on data that are not used for the scores. If they were fitted on the calibration cases, the score of a calibration case would be computed by a model that has seen its outcome, while the score of the new case would not, and the symmetry between them would be lost.

## Split conformal prediction {h=c441eb11}
Split conformal prediction has four steps. The forecaster is fitted on a training set, which fixes the score function $s$. The scores $s_i = s(X_i, Y_i)$ are then computed on $n$ calibration cases that were not used in the fit. The third step takes the conformal quantile of these scores,

$$ \hat q = s_{(k)}, \qquad k = \lceil (n+1)(1-\alpha) \rceil , $$ {#eq:cq}

the $k$-th smallest calibration score, with $\hat q = +\infty$ when $k > n$. The fourth step defines the prediction set of a new case as the set of values whose score does not exceed $\hat q$,

$$ \hat C_n(x) = \{y : s(x,y) \le \hat q\} = [\hat f(x) - \hat q,\ \hat f(x) + \hat q] , $$ {#eq:splitset}

where the interval form holds for the absolute residual.

The rank in @eq:cq is computed with $n+1$, one more than the number of calibration scores. The extra unit accounts for the new case: the new score is one of $n+1$ exchangeable scores, and the set must be large enough for it to rank among the $k$ smallest of all $n+1$ with probability at least $1-\alpha$. The convention $\hat q = +\infty$ covers the situation in which the calibration set is too small to support the requested level.

## Worked example: the conformal quantile {h=e46f4a01}
The example takes $n = 19$ calibration scores, the absolute errors in MW of the pooled LightGBM at 12:00 on the first 19 forecast days of 2025. Sorted, they are 0, 142, 174, 176, 250, 271, 272, 280, 387, 460, 467, 573, 593, 597, 647, 1023, 1082, 1428 and 1800. For $\alpha = 0.1$ the rank is $k = \lceil 20 \times 0.9 \rceil = 18$, so $\hat q = s_{(18)} = 1428$ MW and the interval of the next day is $[\hat f - 1428,\ \hat f + 1428]$ MW.

The example also shows the role of $n+1$. Here the empirical 0.9 quantile of the 19 scores would use the rank $\lceil 19 \times 0.9 \rceil = 18$ as well, so the two rules coincide. They differ for small samples: with $n = 9$ the conformal rank is $\lceil 10 \times 0.9 \rceil = 9$, the largest score. The conformal rule is always at least as conservative as the empirical quantile, and the difference vanishes as $n$ grows.

## Marginal coverage of split conformal prediction {h=9b2298b2}
The coverage theorem, due to @VovkGammermanShafer2005 and stated for regression by @LeiEtAl2018 as their Theorem 2.2, has two assumptions: the calibration pairs and the new pair $Z_1, \dots, Z_{n+1}$ are exchangeable, and the score function $s$ does not depend on these pairs. Under them the split conformal set satisfies the marginal coverage @eq:marginal. If in addition the scores are almost surely distinct, the coverage is also bounded from above,

$$ 1 - \alpha \ \le\ P\left(Y_{n+1} \in \hat C_n(X_{n+1})\right) \ \le\ 1 - \alpha + \frac{1}{n+1} . $$ {#eq:twosided}

The lower bound is the guarantee. The upper bound says that the method does not achieve it by being needlessly wide: the over-coverage is at most $1/(n+1)$.

The theorem makes no assumption on the law of the data or on $\hat f$. A poor forecaster produces large scores, a large $\hat q$ and wide intervals, which remain valid. Validity comes from the calibration, and the usefulness of the interval, its width, comes from the forecaster.

## Proof of the coverage theorem {h=1c0c4bc1}
The proof has three steps. First, the scores $s_1, \dots, s_{n+1}$ are exchangeable, because a fixed function is applied to exchangeable pairs. Second, by the rank argument, the probability that $s_{n+1}$ is among the $k$ smallest of the $n+1$ scores is at least $k/(n+1)$, that is, $P(s_{n+1} \le s_{(k)}^{\,n+1}) \ge k/(n+1)$, where $s_{(k)}^{\,n+1}$ is the $k$-th smallest of all $n+1$ scores. Equality holds when there are no ties; ties can only increase the probability.

The third step rewrites the event in terms of the calibration scores alone, since $s_{(k)}^{\,n+1}$ involves the unknown $s_{n+1}$. The event $s_{n+1} \le s_{(k)}^{\,n+1}$ holds exactly when $s_{n+1} \le s_{(k)}$, with $s_{(k)}$ the $k$-th smallest of the $n$ calibration scores. If $s_{n+1} \le s_{(k)}$, at most $k-1$ calibration scores lie strictly below $s_{n+1}$, so it is among the $k$ smallest of all; if $s_{n+1} > s_{(k)}$, at least $k$ calibration scores lie strictly below it, and it is not.

With $k = \lceil (n+1)(1-\alpha) \rceil$ and $\hat q = s_{(k)}$ this gives

$$ P(s_{n+1} \le \hat q) \ \ge\ \frac{\lceil (n+1)(1-\alpha) \rceil}{n+1} \ \ge\ 1 - \alpha , $$ {#eq:proof}

and the event $s_{n+1} \le \hat q$ is the event $Y_{n+1} \in \hat C_n(X_{n+1})$ by @eq:splitset. Without ties the first inequality is an equality, and since the ceiling exceeds its argument by less than one, the upper bound in @eq:twosided follows.

## Size of the calibration set {h=e8b5daf9}
A finite interval requires $k \le n$ in @eq:cq, which holds when $n \ge (1-\alpha)/\alpha$. At $\alpha = 0.1$ at least 9 scores are needed, and at $\alpha = 0.01$ at least 99. High coverage levels therefore need long calibration sets, a constraint that returns when old scores are down-weighted.

The upper bound of @eq:twosided limits the over-coverage to $1/(n+1)$. The load calibration used $n = 4368$ scores, so under exchangeability the coverage is at most 90.02%. The realised coverage was 92.9%. The excess indicates that the test errors were smaller than the calibration errors: the two periods are not exactly exchangeable, here in the favourable direction.

@eq:marginal averages over calibration sets. @Vovk2012 describes the coverage for the calibration set actually drawn: for independent cases with continuous scores, the coverage conditional on $Z_1, \dots, Z_n$ follows a $\mathrm{Beta}(n+1-l,\ l)$ law with $l = \lfloor (n+1)\alpha \rfloor$. This training-conditional coverage is centred near $1-\alpha$ and concentrates as $n$ grows. For $n = 100$ its 5% to 95% range is 84.8% to 94.5%, and for $n = 1000$ it is 88.4% to 91.5%. A small calibration set can thus deliver an interval whose coverage, for all future cases, is several points away from the nominal level. ATS, Chapter 13 shows the distributions.

## Conformalized quantile regression {h=902f3578}
Conformalized quantile regression (CQR), proposed by @RomanoPattersonCandEs2019, starts from two quantile forecasts $\hat q_{lo}(x)$ and $\hat q_{hi}(x)$ at the levels $\alpha/2$ and $1-\alpha/2$. Its score is the signed distance of the outcome to the interval,

$$ s(x,y) = \max\left\{\hat q_{lo}(x) - y,\ y - \hat q_{hi}(x)\right\} , $$ {#eq:cqr}

which is positive when $y$ lies outside the interval, by the amount of the miss, and negative when it lies inside, by the distance to the nearer bound. The calibrated interval is $\hat C_n(x) = [\hat q_{lo}(x) - \hat q,\ \hat q_{hi}(x) + \hat q]$, with $\hat q$ the conformal quantile @eq:cq of the calibration scores.

Because the score can be negative, so can $\hat q$. A positive $\hat q$ widens an interval that is too narrow, as on the load, and a negative $\hat q$ shrinks one that is too wide. In both cases the same amount is applied to every case, so the calibrated interval keeps the shape learned by the quantile model: it remains wider where the model expects more uncertainty. The coverage theorem applies unchanged, since CQR is split conformal prediction with the score @eq:cqr.

## Point forecast and quantile forecast as starting points {h=35970782}
Two calibrated 90% intervals of the load can be compared, both calibrated on the same 182 days with the scores of the 24 hours pooled. The first uses the absolute residual around the pooled LightGBM point forecast. Its threshold is $\hat q = 730$ MW, its width is constant at 1461 MW, its coverage is 91.5% and its interval score is 1916 MW. The second is CQR around quantile LightGBM, with $\hat q = 339$ MW, a mean width of 1387 MW, coverage 92.9% and interval score 1725 MW.

Both intervals are valid, and the second is the better forecast. The width of CQR follows the hour and the day, narrower at night and wider at midday, where the load is harder to forecast, while the absolute-residual interval has the same width at every hour. An interval that places its width where the errors are large achieves a lower interval score at the same coverage. The quantile model, although badly calibrated in its raw form, has learned a useful shape, and calibration corrects only its level.

## Marginal and conditional coverage {h=e70604a7}
The coverage theorem is marginal: it is an average over all cases and all calibration sets. A user usually wants more, namely conditional coverage,

$$ P\left(Y_{n+1} \in \hat C_n(X_{n+1}) \mid X_{n+1} = x\right) \ge 1 - \alpha \quad \text{for all } x , $$ {#eq:conditional}

which requires the stated level for every input: at midday as well as at night, on holidays as well as on working days. A marginally valid interval may over-cover the easy cases and under-cover the difficult ones while the average is correct.

@BarberEtAl2021 proved that @eq:conditional cannot be guaranteed without assumptions. For continuous inputs, no method achieves it for every law of the data unless its intervals are infinite. An intuition for the result is that a given value $x$ of a continuous input is not observed repeatedly, so a finite sample carries no direct information about the conditional law at $x$ unless that law is assumed to vary smoothly.

The practical route lies between the two notions. Coverage within groups is obtained by giving each group, an hour of the day or a volatility regime, its own calibration set; the theorem then applies within each group. Section 6 examines on the load and on the prices how far coverage by group departs from the marginal figure.

## Question for the room {h=0f3c3505}
A colleague calibrates the interval on the training rows: the scores are the residuals of the rows that were used to fit LightGBM. The question is whether the coverage theorem applies to the resulting interval.

## Answer {h=058c35bd}
It does not. The second assumption of the theorem fails, because the score function depends on the calibration pairs: $\hat f$ was fitted to them. Training residuals are systematically smaller than the residuals of new cases, so the calibration scores and the new score are not exchangeable, and the conformal quantile is too small.

Chapter 4 measured the consequence: the in-sample coverage of quantile LightGBM was far above its out-of-sample coverage. The calibration cases must be new to the fitted model. This requirement is what the calibration split provides, and Section 3 presents a way to meet it without setting data aside.

## Recap: split conformal prediction {h=7333be7e}
Split conformal prediction widens a forecast by a quantile of past scores, the score of rank $\lceil (n+1)(1-\alpha) \rceil$ among $n$ calibration scores. Under exchangeability the coverage is at least $1-\alpha$, marginally, for any forecaster and any law of the data. On the load, the coverage of the quantile LightGBM interval rose from 67.5% to 92.9%.

The result was favourable because the calibration set was close in time to the test days, and the errors of the two periods were similar. The next section moves the calibration set far from the test days, on electricity prices before and during an energy crisis.

## @end
Split conformal prediction separates two tasks. The forecaster determines the centre and the shape of the interval; the calibration determines its level. The guarantee is marginal and rests on the exchangeability of the calibration scores and the new score, which is an assumption about the data, and the next section tests it on a series where it is violated.

# Exchangeability and its failure
The second section asks what happens to the guarantee when the data drift. It calibrates a split conformal interval once on the day-ahead electricity prices of 2020 and follows its coverage through the energy crisis, then identifies in the scores the two violations of exchangeability, drift and dependence. The remedy studied here is weighted conformal prediction, with the theorem of @BarberEtAl2023 that bounds the loss of coverage for arbitrary data.

## Day-ahead electricity prices {h=dc048ee0}
The day-ahead auction of the Romanian bidding zone fixes, on day $d-1$, the 24 hourly prices of day $d$. The series has features that make interval forecasting difficult. Prices fall below zero in 1.0% of the hours since 2021, and the energy crisis of 2021 to 2023 changed the level of the market: the mean price was 39 EUR/MWh in 2020 and 265 EUR/MWh in 2022.

The series is a natural test for the exchangeability assumption, since a calibration set from before the crisis and a test set during it are visibly different. Conformal intervals for electricity prices have been studied by @KathZiel2021 and by @ZaffranEtAl2022.

## A fixed calibration set on day-ahead electricity prices {h=a64841e7}
The top panel shows the daily mean price as a 7-day average, with the calibration year 2020 shaded. The bottom panel shows the coverage of the 90% split conformal interval in a centred 90-day window. The interval is built from the absolute errors of a point forecast, the expert model defined below, on the days of 2020; one threshold is computed for each hour of the day and then kept fixed for the whole test period.

The reader should compare the two panels in time. Where the price level and its variability resemble those of 2020, the local coverage should be near 90%; the question is what happens to it when the price series leaves the range of the calibration year.

## Interpretation of the local coverage {h=72a89594}
The interval is valid where it was calibrated. The thresholds $\hat q$ lie between 4.2 and 17.6 EUR/MWh depending on the hour, an adequate size for the errors of 2020. With the crisis the coverage collapses: 60.4% in 2021 and 21.7% in 2022, and the lowest 90-day window, around 30 August 2022, has a coverage of 14.2%. In that window a nominal 90% interval contained fewer than one price in five.

The coverage does not recover after the crisis. It is 44.9% in 2024 and 38.0% in 2026, years in which prices had fallen far below their peak. The errors of 2020 do not describe any later year: the market after the crisis remained more variable than before it. A calibration set is a sample of the past, and its guarantee extends only to a future that resembles that sample.

## The expert model of the day-ahead price {h=68836a38}
The point forecast is an expert model with the structure of @ZielWeron2018, the benchmark family of the price forecasting literature reviewed by @LagoEtAl2021. For each hour $h$ a separate regression explains the price $p_{d,h}$ by the prices of the same hour one, two and seven days earlier, $p_{d-1,h}$, $p_{d-2,h}$ and $p_{d-7,h}$; by the price of the last hour of the previous day, $p_{d-1,24}$, the most recent information at the time of the auction; by the highest and lowest price of the previous day, $p^{\max}_{d-1}$ and $p^{\min}_{d-1}$; and by six weekday indicators $D_{j,d}$.

The coefficients are estimated by least squares on the last 364 days and re-estimated every day, so the model follows the level of the market with a short delay. Its mean absolute error since 2021 is 25.4 EUR/MWh. The scores of this section and of the comparison in Section 6 are the absolute errors $s = |p - \hat p|$ of this model, one stream of scores per hour.

## Forecast errors by year and their autocorrelation {h=3971625d}
The chart examines the scores of the expert model directly. The left panel gives the 0.9 quantile of the absolute errors for each year, with the calibration year 2020 in amber. Under exchangeability these quantiles would differ only by sampling variation, and the 2020 value would be a valid threshold for every other year.

The right panel shows the autocorrelation function of the daily mean score from 2021 to 2026, with the band within which the autocorrelations of an independent series would fall. Bars outside the band indicate that a day with large errors tends to be followed by further days with large errors.

## Interpretation of the scores {h=ead85cc2}
The law of the scores changes over time. The 0.9 quantile of the absolute errors is 13 EUR/MWh in 2020 and 95 EUR/MWh in 2022, a factor of 7.5 in two years. A threshold calibrated on 2020 is then far too small, which explains the coverage of 21.7% in 2022.

The scores are also dependent. The autocorrelation of the daily mean score is 0.58 at lag 1 and 0.47 at lag 7, against a band of $\pm 0.04$ for an independent series. Large errors arrive in clusters.

Both facts contradict exchangeability. Under drift the last score is drawn from a different law than the calibration scores, and under dependence it resembles the most recent scores more than the older ones. In either case the new score is not a typical member of the calibration set, its rank among the calibration scores is not uniform, and the proof of the coverage theorem breaks at its second step.

## Sources of non-exchangeability in forecasting {h=21e88191}
Four mechanisms break exchangeability in forecasting. Distribution drift changes the level and the scale of the errors, through crises or new technology. Serial dependence makes large errors cluster, in volatile markets or persistent weather regimes. Model updates change the score function itself: when the forecaster is refitted, earlier and later scores are computed by different functions. Seasonality makes errors differ by hour, weekday and season, so that the scores of a calibration set from one season do not represent another.

The common consequence is that the rank of the new score among the calibration scores is not uniform. The direction of the error is not determined. When the new scores are larger than the calibration scores, as on the prices in the crisis, coverage falls below $1-\alpha$; when they are smaller, as on the load in Section 1, coverage rises above it and the intervals are wider than necessary.

## Weighted conformal prediction {h=03377377}
@BarberEtAl2023 propose to weight the calibration scores. Each score receives a weight $w_i \in [0,1]$, fixed in advance and larger for cases believed to be more relevant to the new one. The weights are normalised with an additional unit for the new case, $\tilde w_i = w_i/(w_1 + \dots + w_n + 1)$ and $\tilde w_{n+1} = 1/(w_1 + \dots + w_n + 1)$, and the threshold is the weighted conformal quantile

$$ \hat q = \inf\Big\{q : \sum_{i=1}^{n} \tilde w_i\, \mathbf{1}\{s_i \le q\} \ge 1 - \alpha\Big\} . $$ {#eq:wq}

The new case carries the weight $\tilde w_{n+1}$ at $+\infty$, since its score is unknown and could be arbitrarily large. The weighted quantile is therefore the $1-\alpha$ quantile of a discrete law that puts mass $\tilde w_i$ on each calibration score and mass $\tilde w_{n+1}$ at infinity. When the calibration scores together carry less than $1-\alpha$ of the mass, the threshold is infinite.

With equal weights $w_i = 1$ every mass is $1/(n+1)$, and @eq:wq reduces to the conformal quantile @eq:cq. Weighted conformal prediction is thus a generalisation of the split method, and the mass at infinity is the weighted form of the "$+1$" in the conformal rank.

## Coverage without exchangeability {h=2a477feb}
Theorem 2 of @BarberEtAl2023 states what weighted conformal prediction guarantees when exchangeability fails. Its assumptions are fixed weights $w_i \in [0,1]$ and a score function fitted on other data; nothing is assumed about the joint law of $Z = (Z_1, \dots, Z_{n+1})$. The claim is

$$ P\left(Y_{n+1} \in \hat C_n(X_{n+1})\right) \ \ge\ 1 - \alpha - \sum_{i=1}^{n} \tilde w_i\, d_{\mathrm{TV}}\!\left(S(Z), S(Z^i)\right) , $$ {#eq:gap}

where $Z^i$ is the sequence $Z$ with the pairs $i$ and $n+1$ swapped, $S(Z)$ is the vector of the $n+1$ scores and $d_{\mathrm{TV}}$ is the total variation distance between two laws.

The sum in @eq:gap is the coverage gap, the amount by which coverage can fall below the nominal level. Each term asks how much the law of the score vector changes when the calibration case $i$ and the new case trade places. For exchangeable data a swap leaves the joint law unchanged, every distance is zero, and the bound returns the classical guarantee whatever the weights. For other data the swap of a case that differs from the new one changes the law, and the term measures by how much. The theorem replaces a yes-or-no assumption by a quantitative statement: coverage degrades in proportion to the weighted departure from exchangeability.

## Reading the coverage-gap bound {h=56295e0c}
The total variation distance between two laws is $d_{\mathrm{TV}}(P,Q) = \sup_A |P(A) - Q(A)|$, the largest difference in the probability that the two laws assign to any event. It lies between 0, for identical laws, and 1, for laws with disjoint supports. For independent pairs, Lemma 1 of @BarberEtAl2023 simplifies the bound to

$$ \text{coverage gap} \ \le\ 2 \sum_{i=1}^{n} \tilde w_i\, d_{\mathrm{TV}}(Z_i, Z_{n+1}) , $$ {#eq:gapind}

so each calibration case contributes its weight times the distance of its law from the law of the new case.

@eq:gapind exposes a trade-off. Old cases are far from the new one under drift, and small weights on them reduce the gap. Small weights also leave few effective scores: the weighted quantile is then estimated from a short sample, it is noisier, and the mass at infinity is larger, so the intervals are wider. The choice of weights balances the bias of old scores against the variance of few scores.

The bound cannot be computed from the data, because the distances involve the unknown laws of the cases. It guides the choice of the weights and explains when weighting helps; it does not certify the coverage of a given interval.

## Choice of the weights {h=483be731}
The standard choice for time series is geometric weights, $w_i = \rho^{\,n+1-i}$ with $0 < \rho < 1$, which decay with the age of the score. @BarberEtAl2023 use $\rho = 0.99$ in the experiments of their Section 5. For daily scores the weight then halves every 69 days. A rolling window of $m$ cases is the other common choice, with $w_i = 1$ for the last $m$ cases and 0 before; it treats all recent scores alike and forgets older ones abruptly.

The effective size of the calibration set under $\rho = 0.99$ is modest. After one year of daily scores the weights sum to 96, and the last 30 days carry 26.4% of the mass. The weighted quantile at $\rho = 0.99$ therefore behaves like a quantile of roughly the last few months, with a gradual transition.

Weights that depend on age address drift over time. Covariate shift, a change in the law of the inputs with an unchanged relation between inputs and target, requires a different construction: @TibshiraniEtAl2019 weight each calibration case by the likelihood ratio of its inputs under the test and the training laws.

## Worked example: the weighted quantile {h=46d01350}
Take nine scores, oldest first, 4, 9, 3, 12, 6, 5, 15, 7, 8, with $\alpha = 0.2$ and weights $w_i = 0.9^{\,10-i}$. The most recent score has weight 0.9 and each older one is multiplied by a further 0.9. After normalisation the new case has mass $\tilde w_{10} = 0.154$ at infinity.

The scores are sorted and their normalised weights accumulated. Up to the score 9 the cumulative weight is 0.653, and up to the score 12 it is 0.735, still below $1-\alpha = 0.8$. The score 15 adds 0.112 and carries the cumulative weight past 0.8, so the weighted quantile is 15. The unweighted conformal quantile of the same scores is 12, the score of rank $\lceil 10 \times 0.8 \rceil = 8$.

The difference comes from the position of the large scores in time. The score 15 is the third most recent, so it has a large weight, and recent large scores count for more than old ones. Had the same score been the oldest, it would have weighed much less in the quantile.

## Fixed, rolling and weighted calibration on the prices {h=668e8369}
The chart compares three calibrations on the price scores. The fixed calibration is the split conformal interval of 2020. The rolling calibration takes, for each day and hour, the conformal quantile of the scores of the last 364 days. The weighted calibration uses all past scores with geometric weights, $\rho = 0.99$.

The top panel gives the local coverage in a 90-day window, and the bottom panel the mean width of the 90% interval as a 7-day average. The two panels should be read together: a method restores coverage by letting its width follow the scores, and the bottom panel shows how quickly each width rises when the crisis begins and how quickly it falls afterwards.

## Interpretation of the three calibrations {h=e33035c1}
An updated calibration set restores most of the coverage. Over 2021 to 2026 the fixed calibration covers 41.1% of the hours, the rolling window 86.6% and the weighted calibration 89.6%.

The rolling window reacts slowly. Its coverage in 2021 is 72.7%, and its lowest 90-day window has 57.5%. At the start of the crisis the window still contains almost a year of calm scores, which outweigh the first weeks of large errors with equal weights. The geometric weights react faster, with 82.7% in 2021 and a lowest window of 73.6%, because the newest scores carry the most mass. The faster reaction shows in the width of 2022, 177 EUR/MWh for the weighted calibration against 144 EUR/MWh for the rolling window.

Both methods over-cover after the crisis, with 96.9% for the rolling window and 94.8% for the weights in 2023. The large scores of 2022 remain in the calibration set while the errors have already fallen, so the intervals are wider than needed. The delay works in both directions, as under-coverage after an increase of the errors and over-coverage after a decrease.

## Question for the room #2 {h=350a5e55}
A smaller decay $\rho$ forgets old scores faster, and the weighted calibration with $\rho = 0.99$ still needed months to adapt to the crisis. The question is why one should not take $\rho = 0.9$ for electricity prices.

## Answer #2 {h=43d05fea}
The effective calibration set becomes too small. With $\rho = 0.9$ the weights sum to less than $\rho/(1-\rho) = 9$, however long the history. The new case then has a mass above $1/10$ at $+\infty$, the scores together carry less than 0.9 of the mass, and the 90% weighted quantile @eq:wq is infinite.

The example is extreme, but the effect is general. A small $\rho$ gives fast adaptation at the cost of unstable and wide intervals, since the quantile is estimated from very few effective scores. The condition $n \ge (1-\alpha)/\alpha$ of Section 1 applies to the effective number of scores.

## Recap: exchangeability and its failure {h=793a7f08}
A fixed calibration set failed under drift, with 41.1% coverage instead of 90% on the prices. The scores drifted, with a 0.9 quantile that rose by a factor of 6.7, and they were serially dependent. @BarberEtAl2023 bound the resulting coverage gap by the weights times total variation distances, which motivates giving recent scores more weight.

Rolling and weighted calibration raised the coverage to 86.6% and 89.6%, with a delay after each break in the error law. Both still require a stream of out-of-sample scores, obtained here from a forecaster that is refitted every day. The next section presents a method that obtains such scores without a calibration split, the ensemble method EnbPI.

## @end
Exchangeability is an assumption about the future resembling the calibration sample, and forecast errors of economic series violate it through drift, dependence, model updates and seasonality. Updating the calibration set, by a window or by weights, repairs most of the damage on the prices, and the bound of @BarberEtAl2023 explains the trade-off between old, biased scores and few, noisy ones. What these methods do not have is a mechanism that reacts to the misses themselves; Sections 4 and 5 add one.

# Case study: EnbPI
Split conformal prediction sets part of the data aside for calibration, and in a short series those observations are missed by the model. @XuXie2021 asked whether all the data can train the model and still calibrate it. Their method, Ensemble batch Prediction Intervals (EnbPI), is replicated in this section on the Romanian hourly load with their Algorithm 1 and the settings of their Section 5.1.

## Motivation and scope of the case study {h=f37211d8}
EnbPI combines three ideas. A bootstrap ensemble of models is fitted on the training data; the residual of each training point is computed from the models whose bootstrap sample did not contain it, which gives leave-one-out residuals without a calibration split; and at test time the models are kept fixed while the set of residuals is updated with every new outcome.

In the experiments of @XuXie2021 on hourly solar and wind data, split conformal prediction lost coverage and EnbPI kept it. The replication applies their Algorithm 1 and the settings of their Section 5.1 to the Romanian hourly load of 2025, a series with strong daily and seasonal patterns of the kind handled in a control room such as the one in the photograph. The question is whether the published finding carries over to this series.

## Coverage and width of EnbPI and split conformal {h=d1873c97}
The chart reports the replication. The target is the Romanian hourly load of 2025, forecast one hour ahead. The models are trained on the first 20% of the year and tested on the remaining 6989 hours, for five target coverages. The results of EnbPI are averaged over 10 trials, which differ in the bootstrap samples.

One panel gives the realised coverage against the target and the other the mean width, for EnbPI and split conformal prediction, each with a ridge regression and a random forest. A valid method lies on the diagonal of the coverage panel, where realised and target coverage coincide; points below the diagonal are under-coverage.

## Interpretation of the replication {h=1543316d}
EnbPI stays close to every target. At the 90% target it covers 89.3% with ridge and 89.4% with the random forest, and at the 95% target 94.7% with both. Split conformal prediction under-covers: 85.2% with ridge and 84.1% with the random forest at the 90% target. It fits the model on half of the training hours, calibrates on the other half, and never updates its scores during the test period.

The finding of the paper is reproduced. Figure 2 of @XuXie2021 shows EnbPI near the target and split conformal prediction below it, and the same pattern appears on the Romanian load.

The width is determined mainly by the model. At 90% the mean width is 360 MW with ridge and 2205 MW with the random forest. Both intervals have nearly the same coverage, and the second is far wider, because the specified forest is a much weaker forecaster of this series. Conformal calibration guarantees neither a good forecast nor a narrow interval.

## EnbPI: ensemble and leave-one-out residuals {h=6906eb22}
The first part of Algorithm 1 of @XuXie2021, lines 1 to 10, builds the ensemble and the residuals. From the training data $(x_i, y_i)$, $i = 1, \dots, T$, the method draws $B$ bootstrap samples $S_b$ of size $T$ with replacement and fits one model $\hat f^{\,b}$ on each. A bootstrap sample drawn with replacement omits some of the training points, so for every training point there are, as a rule, models that have not seen it.

The leave-one-out ensemble predictor of point $i$ is the mean of exactly those models, $\hat f_{-i}(x) = |\{b : i \notin S_b\}|^{-1} \sum_{b:\, i \notin S_b} \hat f^{\,b}(x)$, and the residual of the training point is

$$ \hat\varepsilon_i = |y_i - \hat f_{-i}(x_i)|, \qquad i = 1, \dots, T . $$ {#eq:enbpires}

Each residual in @eq:enbpires is an out-of-sample error, since none of the models averaged in $\hat f_{-i}$ was fitted to point $i$. The requirement of Section 1, that the calibration cases be new to the model that scores them, is thus met for all $T$ training points, and no observation is withheld from the fit. The cost is that $B$ models are trained once.

## EnbPI: intervals and sliding residuals {h=e2f63409}
At a test time $t > T$ the centre of the interval, $\hat f_{-t}(x_t)$, is the $(1-\alpha)$ quantile of the $T$ leave-one-out predictions $\{\hat f_{-i}(x_t)\}_{i=1}^{T}$, as in line 12 of Algorithm 1. The interval is

$$ \hat C_t(x_t) = \left[\hat f_{-t}(x_t) - w_t,\ \hat f_{-t}(x_t) + w_t\right] , $$ {#eq:enbpiint}

where $w_t$ is the $(1-\alpha)$ quantile of the last $T$ residuals.

The restriction to the last $T$ residuals makes the interval adaptive. After every batch of $s$ test points, the new residuals $|y_t - \hat f_{-t}(x_t)|$ enter the set and the oldest ones leave it. With $s = 1$ the residual of each hour is known before the next forecast. The set of residuals is a sliding window of fixed length, which follows changes in the size of the errors, as the rolling calibration of Section 2 does.

The models are never refitted. Only the residual window moves, which makes the method cheap at test time. The interval can adapt its width to errors that grow, but its centre comes from models that age with the training sample.

## Approximate coverage of EnbPI {h=215d2269}
Theorem 1 of @XuXie2021 replaces exchangeability by two assumptions. Assumption 1 concerns the errors $\varepsilon_t = y_t - f(x_t)$ of the true regression function $f$: they are stationary and strongly mixing, with summable mixing coefficients bounded by $M$, and their distribution function is Lipschitz with constant $L$. Assumption 2 concerns the quality of estimation: the residuals approximate the true errors, $\frac{1}{T}\sum_{t \le T}(\hat\varepsilon_t - \varepsilon_t)^2 \le \delta_T^2$ with $\delta_T \to 0$. The claim is

$$ \left|P\left(Y_{T+1} \in \hat C_{T+1}\right) - (1-\alpha)\right| \ \le\ 12\left(\tfrac{M}{2}\right)^{1/3}\left(\frac{\log T}{T}\right)^{1/3} + 2(L+1)\,\delta_T^{2/3} . $$ {#eq:enbpibound}

The bound in @eq:enbpibound has two terms with distinct sources. The first is the error of estimating a quantile from $T$ dependent errors; mixing means that errors far apart in time are nearly independent, so the empirical quantile of a long sample converges, at the rate $(\log T/T)^{1/3}$. The second is the cost of using residuals in place of the true errors, and it vanishes only if the ensemble estimates $f$ consistently.

The guarantee differs in kind from that of Section 1. Dependence is allowed, but the errors must be stationary, and the coverage is approximate, exact only as $T \to \infty$. The statement is two-sided, so it also limits over-coverage. A break in the law of the errors, such as the energy crisis in the prices, lies outside Assumption 1.

## Specification of the replication {h=9f39b429}
The table sets the specification of Section 5.1 of @XuXie2021 next to the replication. The paper uses hourly solar and wind series of one year, 8760 hours; the replication uses the Romanian hourly load of 2025. In the univariate case the inputs $x_t$ are the history of $y_t$, here the last 24 hourly values. The training set is the first 20% of the hours, 1747 hours up to 15 March 2025. The ensemble has $B = 30$ models with mean aggregation, the feedback arrives with $s = 1$, and the comparison method is split conformal prediction with a 50:50 split of the training hours. Each configuration is run in 10 trials.

The regression models keep the settings of the paper. The ridge regression chooses its penalty by generalised cross-validation among ten values in $[0.0001, 10]$. The random forest has ten trees of depth 2 without row resampling, a deliberately small model. The two models differ greatly in accuracy on the load, and this difference turns out to matter for the stationarity of the residuals.

## Local coverage of EnbPI through the test period {h=79f15086}
The chart follows the coverage at the 90% target through the test period, from 15 March 2025 to 31 December 2025, in a centred window of 30 days. Solid lines are EnbPI and dashed lines split conformal prediction, for each of the two models.

The average coverages of the previous chart say nothing about when the misses occur. A method whose line stays near 90% is valid throughout the period; a line that wanders indicates that the residual law changes faster than the method can follow, or, for split conformal prediction, that the fixed calibration scores have aged.

## Interpretation of the local coverage of EnbPI {h=d33413ac}
EnbPI with ridge stays within a few points of the target, with a 30-day coverage between 84.3% and 93.8%. Split conformal prediction with ridge drifts below it, between 78.9% and 88.8%: its calibration scores come from the winter, and it does not update them.

The random forest shows the limit of the method. Its mean absolute error is 550 MW, against 86 MW for ridge, and the local coverage of EnbPI with the forest ranges from 68.6% to 99.2%. A weak model misses the seasonal level of the load, so its residuals change systematically as the year advances from the training months to summer and back to winter. The residuals are then non-stationary, and Assumption 1 of the theorem fails.

The sliding window repairs the average coverage, which is 89.4% for the forest, while single months still deviate strongly. The accuracy of the forecaster therefore matters for the validity of EnbPI as well as for its width, because the stationarity assumption concerns the residuals that the forecaster leaves.

## Design choices of EnbPI {h=86ff3587}
Three design choices were varied in the replication with ridge at the 90% target. With a batch size of $s = 24$, feedback once a day, the coverage is 89.3% and the width 361 MW, against 89.3% and 360 MW with $s = 1$. For this series hourly feedback adds little over daily feedback. With the mean of the leave-one-out predictions as the centre of the interval, the form used in the later version of the method by @XuXie2023, the coverage is 89.4%.

The absence of refitting is the choice with the largest consequences. It makes EnbPI cheap at test time, since only quantiles of stored numbers are computed. It also means that the point forecast ages: when the series moves away from the training period, the centre of the interval deteriorates, and only the width adapts. For the number of models, @XuXie2021 recommend $B$ between 20 and 30.

## Recap: EnbPI {h=d3ee585c}
EnbPI computes leave-one-out residuals from a bootstrap ensemble, so all the training data both fit the model and calibrate it. A sliding window of residuals follows the errors during the test period. On the Romanian load it covered 89.3% at the 90% target, against 85.2% for split conformal prediction.

Its guarantee is approximate and holds for stationary, mixing errors. It offers no protection against a break in the error law. The next section presents a method whose guarantee holds under any drift, adaptive conformal inference.

## @end
EnbPI answers the question of the section positively: with out-of-bag residuals, no data need be set aside for calibration. Its coverage theorem trades exchangeability for stationarity of the errors, an assumption that depends on the forecaster as much as on the data, as the contrast between ridge and the random forest showed.

# Case study: adaptive conformal inference
Every guarantee so far has assumed something about the data: exchangeability, small total variation distances, or stationary errors. @GibbsCandEs2021 asked whether coverage can be controlled without any assumption. Their answer, adaptive conformal inference (ACI), treats the miscoverage level as a parameter that is updated after every outcome. This section replicates their Section 2.2 on NVIDIA and Bitcoin, states and proves the long-run bound, and examines what the bound does and does not promise.

## Motivation and scope of the case study #2 {h=6a5b0e9e}
The methods of Sections 2 and 3 adapt by changing the set of scores from which a quantile is taken. ACI keeps the scores and changes the level at which the quantile is read. After a miss the level is lowered, so that the next interval is wider; after a covered outcome it is raised slightly. The observed misses themselves drive the correction, in a feedback loop that needs no model of the drift.

The example of @GibbsCandEs2021, co-authored by Emmanuel Candès, shown in the photograph, is stock-market volatility: GARCH(1,1) forecasts for four stocks, Nvidia among them. Volatility drifts over years and clusters over weeks, so a fixed conformal level is exposed to both violations of exchangeability. The replication follows their Section 2.2 on NVIDIA and adds Bitcoin.

## Local coverage of fixed and adaptive levels on volatility {h=9e212f49}
The chart shows the coverage of 90% intervals of the squared daily return, in a centred window of 500 days, for NVIDIA and Bitcoin. The scores are computed from GARCH(1,1) variance forecasts. One line uses a fixed level $\alpha = 0.1$ and the other the adaptive level of ACI.

The amber line is a reference: the local coverage of an independent Bernoulli(0.1) sequence of misses. It shows how much a 500-day coverage fluctuates when the intervals are perfectly calibrated and the misses are independent. A method whose line stays within the range of the amber line cannot be distinguished from ideal behaviour at this window length; excursions beyond it indicate periods of systematic under- or over-coverage.

## Interpretation of the local coverage #2 {h=f59432fd}
On NVIDIA the fixed level drifts. Its local coverage ranges from 84.8% to 93.8%, with the lowest values around 2016, while the local coverage of ACI stays between 88.0% and 92.8%. The Bernoulli sequence ranges from 87.6% to 92.8%, so ACI remains within the range of independent misses and the fixed level leaves it on both sides.

On Bitcoin both methods stay near 90%, the fixed level between 88.2% and 93.0% and ACI between 88.2% and 92.0%. In this sample the rolling quantile of the scores was already adequate, and the adaptation had little to correct.

The overall coverage hides the difference between the methods. On NVIDIA it is 90.1% for the fixed level and 90.1% for the adaptive one. The periods of under-coverage and over-coverage of the fixed level cancel in the average, which is why the local coverage, equation (4) of @GibbsCandEs2021, is needed to see them.

## Specification of the case study {h=baeddc21}
The specification follows Section 2.2 of @GibbsCandEs2021. The returns are $R_t = (P_t - P_{t-1})/P_{t-1}$ of the daily open prices $P_t$, and the target is the squared return $V_t = R_t^2$, a noisy measure of the variance of day $t$. The forecaster is the GARCH(1,1) model of @Bollerslev1986, $\hat\sigma_t^2 = \hat\omega + \hat\tau V_{t-1} + \hat\beta \hat\sigma_{t-1}^2$, estimated by Gaussian maximum likelihood on the last 1250 days and refitted every day.

The score is the relative error of the variance forecast, $S_t = |V_t - \hat\sigma_t^2|/\hat\sigma_t^2$, a scaled residual in the sense of Section 1, so the interval for $V_t$ has a width proportional to the forecast variance. The quantile $\hat Q_t(p)$ is the empirical $p$-quantile of the last 1250 scores. The settings are $\alpha = 0.1$ and the step $\gamma = 0.005$, and the local coverage is computed over 500 days as in their equation (4).

## Adaptive conformal inference {h=35af11d5}
ACI builds the prediction set with a time-varying level $\alpha_t$, $\hat C_t(\alpha_t) = \{y : S_t(y) \le \hat Q_t(1-\alpha_t)\}$, where $\hat Q_t(p)$ is a quantile of the stored scores, with the conventions $\hat Q_t(p) = +\infty$ for $p > 1$ and $-\infty$ for $p < 0$. The miss indicator is $\mathrm{err}_t = \mathbf{1}\{Y_t \notin \hat C_t(\alpha_t)\}$, and the level is updated by equation (2) of @GibbsCandEs2021,

$$ \alpha_{t+1} = \alpha_t + \gamma\,(\alpha - \mathrm{err}_t) , $$ {#eq:aci}

with step size $\gamma > 0$ and target miscoverage $\alpha$.

The update in @eq:aci is a feedback rule. A miss, $\mathrm{err}_t = 1$, lowers the level by $\gamma(1-\alpha)$, so the next interval uses a higher quantile of the scores and is wider. A covered outcome raises the level by $\gamma\alpha$, a much smaller step, and the next interval is slightly narrower. If the stored scores understate the current errors, misses occur more often than at the rate $\alpha$, and the level drifts down until the miss rate returns to $\alpha$.

The conventions at the ends matter for the theory. The level $\alpha_t$ is a working parameter and can leave $[0,1]$. Below zero the method outputs the whole line, which cannot miss; above one it outputs the empty set, which always misses.

## Worked example: the update of the level {h=fddb7784}
Start at $\alpha_t = 0.1$ with $\gamma = 0.005$. After a miss, $\alpha_{t+1} = 0.1 + 0.005 \times (0.1 - 1) = 0.0955$, and the next interval uses the $1 - 0.0955$ quantile of the scores instead of the 0.9 quantile. After a covered outcome, $\alpha_{t+1} = 0.1 + 0.005 \times 0.1 = 0.1005$.

The downward step after a miss is nine times the upward step after a covered outcome, so one miss is offset by nine covered outcomes. The level has no systematic drift exactly when misses occur in one case out of ten, when the miss rate equals $\alpha$. Any other miss rate pushes the level in the direction that corrects it.

## Long-run coverage of ACI {h=5181ef3e}
Proposition 4.1 of @GibbsCandEs2021 states the guarantee. It makes no assumption on the data or on the forecaster, and requires only the conventions $\hat Q_t(p) = +\infty$ for $p > 1$ and $-\infty$ for $p < 0$. With probability one, for every $T$,

$$ \left|\frac{1}{T}\sum_{t=1}^{T} \mathrm{err}_t - \alpha\right| \ \le\ \frac{\max\{\alpha_1, 1-\alpha_1\} + \gamma}{T\,\gamma} , $$ {#eq:acibound}

where $\alpha_1$ is the initial level.

The statement is deterministic: it holds for every sequence of outcomes, including sequences chosen by an adversary, and the probability plays no role. The realised miss rate over $T$ periods differs from $\alpha$ by at most a constant divided by $T\gamma$, so it converges to $\alpha$ at the rate $1/T$.

The size of the bound depends strongly on the horizon. With $\alpha_1 = 0.1$ and $\gamma = 0.005$ it is 0.724 for $T = 250$ and 0.036 for $T = 5000$. On NVIDIA, with $T = 4456$ days, the bound is 0.041 and the realised gap is 0.0015. The realised gap is much smaller than the bound because the data are far from adversarial.

## Proof of the long-run bound {h=8ca331a1}
The proof has two steps. Lemma 4.1 of @GibbsCandEs2021 shows that the level stays in a bounded range, $\alpha_t \in [-\gamma,\ 1+\gamma]$ for all $t$. If $\alpha_t < 0$, the interval is infinite, there is no miss, and the update @eq:aci increases the level. If $\alpha_t > 1$, the set is empty, there is a miss, and the update decreases the level. The level can therefore step outside $[0,1]$ by at most one step, which is smaller than $\gamma$, before it is pushed back.

The second step unrolls the update. Summing @eq:aci from 1 to $T$ gives $\alpha_{T+1} = \alpha_1 + \gamma \sum_{t=1}^{T}(\alpha - \mathrm{err}_t)$, and solving for the miss rate,

$$ \frac{1}{T}\sum_{t=1}^{T} \mathrm{err}_t - \alpha = \frac{\alpha_1 - \alpha_{T+1}}{T\,\gamma} . $$ {#eq:aciunroll}

The level is an accumulator of the coverage errors: its displacement from the start equals $\gamma$ times the accumulated excess of covers over misses. Since $\alpha_{T+1}$ lies in $[-\gamma, 1+\gamma]$, the numerator of @eq:aciunroll is at most $\max\{\alpha_1, 1-\alpha_1\} + \gamma$ in absolute value, which gives @eq:acibound. A bounded accumulator implies a vanishing average error; nothing about the data is used.

## Scope of the long-run guarantee {h=a3f3905b}
The guarantee is an average over time. It makes no statement about a given day, month or regime, and it does not say that the intervals are informative. A trivial rule achieves it: an infinite interval on 9 days of 10 and an empty set on the tenth has a miss rate of exactly 10%, the bound holds, and the forecast is useless. Long-run coverage is a weaker property than the marginal coverage of Section 1, which concerns each individual case, and far weaker than conditional coverage.

The method can also produce infinite intervals, whenever $\alpha_t \le 0$, which happens after a run of misses. The proof relies on them, since they are what bounds the level from below.

The usefulness of ACI therefore comes from the score and the forecaster. With a good forecaster and a sensible score, the quantile of the stored scores is nearly right, $\alpha_t$ stays near $\alpha$, and the intervals are short. ACI then corrects the drift that remains. The guarantee protects against the periods in which the forecaster and the score fail.

## The adaptive level on NVIDIA and Bitcoin {h=3079358b}
The chart shows the path of the level $\alpha_t$ of ACI with $\gamma = 0.005$ on the two series, with the target $\alpha = 0.1$ as a dashed line. The level is the internal state of the method, and its path records what the method has learned about the stored scores.

A level below 0.1 means that ACI is reading a quantile higher than the 0.9 quantile, because the stored scores have recently been too small. A level above 0.1 means the opposite. A level at or below zero would indicate an infinite interval.

## Interpretation of the adaptive level {h=9a9573c5}
The level moves away from 0.1 for years at a time. On NVIDIA it ranges between 0.045 and 0.149, and on Bitcoin between 0.076 and 0.137. At its lowest point on NVIDIA the method reads a quantile well above the 0.9 quantile of the scores in order to obtain 90% coverage.

The periods have a clear reading. The level is low on NVIDIA around 2016 to 2019, the years in which the fixed level under-covers: the quantile of the last 1250 scores was too small for the current errors, and ACI compensated. The level is high in calm periods that follow volatile ones, when the stored scores are too large and the 0.9 quantile would over-cover.

The level never reached zero, so no interval was infinite in either series. With a competent forecaster and a small step, ACI stays in the range in which its sets are ordinary intervals.

## The step size of ACI on electricity prices {h=9d667729}
The step size $\gamma$ is the one tuning parameter of ACI. The chart applies ACI to the price scores of Section 2 from 2021 to 2026, a harder case than volatility because of the break in the error law, with several values of $\gamma$. The left panel shows the local coverage in a 90-day window, and the right panel the level $\alpha_t$ of the hour 12:00.

The two panels show the two sides of the choice. On the left, a good step keeps the local coverage close to 90% through the crisis. On the right, the price paid is the amplitude of the swings of the level, and in particular how often it reaches zero, where the interval is infinite.

## Interpretation of the step size {h=d52e110a}
A small step adapts too slowly. With $\gamma = 0.0005$ the lowest 90-day coverage is 62.6%, not far from the 57.5% of the rolling window without feedback. A large step tracks the target closely: with $\gamma = 0.05$ the lowest window is 85.9%. The level then swings between $-0.040$ and 0.54, and 5.6% of the intervals are infinite, against 0.0% for $\gamma = 0.005$.

The bound @eq:acibound favours large steps, since it decreases in $\gamma$, and a user does not, because an infinite interval carries no information and counts as covered. The theory is silent on this trade-off, since it measures only the miss rate. The value $\gamma = 0.005$ of @GibbsCandEs2021 gives a lowest window of 75.3%.

No fixed step is right for all periods: a break calls for a large step and a stable period for a small one. Methods with adaptive step sizes address this problem; they are developed by @GibbsCandEs2024 and @ZaffranEtAl2022.

## Question for the room #3 {h=a94a4727}
A report states that ACI achieved 90% coverage over 2000 days. The question is whether the coverage of each calendar year is then also 90%.

## Answer #3 {h=729821f1}
It is not guaranteed. The bound @eq:acibound controls the average over all $T$ days. Applied to a single year, with $T = 250$, it equals 0.724 and gives no information.

The prices provide an example. ACI covered 85.2% of the hours in 2021 and 92.6% in 2022, while its coverage over 2021 to 2026 was 89.6%. The under-coverage at the start of the crisis was compensated by over-coverage later. A report of ACI should therefore give the local coverage next to the average.

## Recap: adaptive conformal inference {h=bde6b188}
ACI updates the miscoverage level after every outcome, $\alpha_{t+1} = \alpha_t + \gamma(\alpha - \mathrm{err}_t)$. The long-run miss rate converges to $\alpha$ for any data, with a bound of order $1/(T\gamma)$ and without exchangeability. On NVIDIA its local coverage stayed within 88.0% to 92.8%, while the fixed level fell to 84.8%.

ACI acts on the level and reads the threshold from stored scores, which is the source of its infinite intervals. The next section applies the same feedback to the threshold itself, which leads to quantile tracking and conformal PID control.

## @end
ACI changes the kind of guarantee. Split conformal prediction promises coverage for each case under an assumption on the data; ACI promises a long-run frequency under no assumption at all. The proof needs only that the level, an accumulator of coverage errors, stays bounded. The guarantee does not extend to months or regimes, and the informativeness of the intervals still depends on the forecaster and the score.

# Quantile tracking and conformal PID control
ACI steers a level and obtains the threshold indirectly, as a quantile of stored scores. @AngelopoulosCandEsTibshirani2023 steer the threshold itself and place the problem in the framework of feedback control. This section presents quantile tracking, its long-run guarantee, and the two terms that turn it into a conformal PID controller, an integrator and a forecaster of the scores.

## Feedback control of the threshold {h=9cfc2967}
In the control view of @AngelopoulosCandEsTibshirani2023, a conformal method is a controller. The signal to be regulated is the coverage error, the difference between the observed misses and the target rate $\alpha$, and the control input is the threshold $q_t$ of the interval. A classical controller combines three terms, proportional, integral and derivative (PID), which react to the current error, to the accumulated error, and to the anticipated change. The centrifugal governor of a steam engine in the photograph is a mechanical feedback controller of this type: it measures the deviation of the speed and acts on the steam valve.

The difference from ACI lies in the variable that is moved. ACI moves a level and reads a quantile of stored scores, so a level at or below zero yields an infinite interval, and a jump of the level can produce a jump of the threshold of any size. The controller moves the threshold directly, in the units of the score. The threshold is then always finite, and its path is under direct control.

## Thresholds of the online methods during the energy crisis {h=3387f487}
The chart shows the thresholds of four online methods for the 90% interval of the price at 18:00, from 1 July 2021 to 30 June 2023, the two years around the peak of the crisis. The thin line is the score, the absolute error of the expert model, and the four thicker lines are the thresholds of the rolling window, ACI, quantile tracking and the PID controller.

An outcome is covered on a day when the score lies below the threshold. An ideal threshold stays just above most scores: high in the months with large errors and low again once they subside. The chart shows how each method approaches this path, and in particular how quickly each threshold rises in the autumn of 2021 and falls in 2023.

## Interpretation of the thresholds {h=fdec58e3}
The rolling quantile lags behind the scores, since each new score changes a 364-day window only slightly, and its coverage in this period is 81.4%. ACI compensates by moving its level, which makes the threshold jump to high quantiles of the stored scores. Its largest threshold is 167 EUR/MWh and its coverage 91.6%, above the target, obtained with thresholds that exceed what the scores required.

Quantile tracking moves by a fixed step governed by a learning rate of 2.4 EUR/MWh at this hour, and covers 87.1%. Its path is smooth and its speed is limited: after a jump of the scores it climbs at a constant rate per miss.

The PID controller adds a forecast of the scores to the tracker. Its median threshold is 83 EUR/MWh and its largest 173 EUR/MWh, with a coverage of 87.3%. The forecaster of the scores raises the threshold when large scores are expected and lowers it when they are not, so the threshold moves with the level of the scores.

## Quantile tracking {h=2a807f9c}
Quantile tracking, equation (7) of @AngelopoulosCandEsTibshirani2023, updates the threshold by

$$ q_{t+1} = q_t + \eta\,(\mathrm{err}_t - \alpha), \qquad \mathrm{err}_t = \mathbf{1}\{s_t > q_t\} , $$ {#eq:qt}

with a learning rate $\eta > 0$ expressed in the units of the score. A miss raises the threshold by $\eta(1-\alpha)$ and a covered outcome lowers it by $\eta\alpha$. As in ACI, one miss is offset by $(1-\alpha)/\alpha$ covered outcomes, and the threshold is stationary when the miss rate is $\alpha$.

The rule @eq:qt is online gradient descent on the pinball loss of Chapter 4. The quantity $\mathrm{err}_t - \alpha$ is minus a subgradient of $\rho_{1-\alpha}(s_t - q)$ with respect to $q$ at $q_t$, so each step moves the threshold in the direction that reduces the pinball loss of the last score. Since the pinball loss at level $1-\alpha$ is minimised by the $1-\alpha$ quantile, the threshold tracks the $1-\alpha$ quantile of the scores as it changes over time, without storing any scores.

Quantile tracking is the proportional term of the controller. Its threshold changes by a bounded amount at each step and is therefore always finite.

## Long-run coverage of quantile tracking {h=c9600d2c}
Proposition 1 of @AngelopoulosCandEsTibshirani2023 gives the guarantee of quantile tracking. The only assumption is that the scores lie in $[-b, b]$ for some finite $b$. Then, for every learning rate $\eta > 0$ and every $T$,

$$ \left|\frac{1}{T}\sum_{t=1}^{T}(\mathrm{err}_t - \alpha)\right| \ \le\ \frac{b + \eta}{\eta\,T} . $$ {#eq:qtbound}

The argument parallels the proof for ACI. The threshold accumulates the coverage errors, $q_{T+1} - q_1 = \eta\sum_{t}(\mathrm{err}_t - \alpha)$, and it cannot leave a bounded range: once it exceeds the largest score, no miss occurs and it decreases, and once it falls below the smallest score, every outcome is a miss and it increases. The bound $b$ need not be known to run the method; it appears only in the guarantee.

For the prices at 18:00 the largest score is 531 EUR/MWh, so the bound @eq:qtbound evaluates to 0.104, and the realised gap over 2142 days is 0.010. The learning rate is set here to 5% of the largest calibration score of each hour. The choice of $\eta$ mirrors the choice of $\gamma$ in ACI: a small $\eta$ gives a slow threshold, and a large $\eta$ gives a volatile one that moves by a large amount after each miss.

## Conformal PID control {h=44dc19df}
The conformal PID controller of @AngelopoulosCandEsTibshirani2023, their equations (3) and (5), adds two terms to quantile tracking,

$$ q_{t+1} = q_{t+1}^{\mathrm{P}} + r_t\Big(\sum_{i=1}^{t}(\mathrm{err}_i - \alpha)\Big) + g_{t+1} , $$ {#eq:pid}

where $q_{t+1}^{\mathrm{P}} = q_t^{\mathrm{P}} + \eta(\mathrm{err}_t - \alpha)$ is the quantile-tracking state, $r_t$ is the integrator and $g_{t+1}$ is the scorecaster.

The integrator acts on the accumulated coverage error through a saturation function, $r_t(x) = K_I \tan\!\left(x \log t/(t\,C_{\mathrm{sat}})\right)$, with a gain $K_I$ and a saturation constant $C_{\mathrm{sat}}$. For a small accumulated error the tangent is nearly linear and the correction is modest. When the accumulated error persists and approaches the limit set by $C_{\mathrm{sat}}$, the tangent grows without bound, so the correction becomes as large as needed to stop the error from accumulating further.

The scorecaster $g_{t+1}$ is a forecast of the next score from past scores. Here it is an AR(1) model fitted on the last 364 scores. It supplies the part of the threshold that can be predicted, and leaves to the two feedback terms the correction of what it fails to predict.

## Roles of the terms of the controller {h=861fd7d3}
Each term of @eq:pid has a role. The proportional term, quantile tracking, reacts to the last miss. The integral term corrects a miss rate that stays above or below $\alpha$ over a long stretch, which the proportional term handles only at its fixed speed. By Theorem 1 of @AngelopoulosCandEsTibshirani2023 the integrator gives long-run coverage for any scorecaster, so the guarantee does not depend on the quality of the score forecast.

The derivative term, the scorecaster, anticipates predictable changes of the scores: trend, seasonality and volatility clusters. On the prices the scores are strongly autocorrelated, as Section 2 showed, so yesterday's score is informative about today's, and a scorecaster can exploit this. The risk is symmetric: a poor forecast of the scores adds variance to the threshold, which the feedback terms must then undo.

ACI appears in this framework as a special case. It is quantile tracking applied to the level instead of the threshold, the update @eq:aci having the same form as @eq:qt with $\alpha_t$ in the place of $q_t$ and the sign reversed, since a miss lowers the level and raises the threshold.

## Recap: quantile tracking and PID control {h=955bf3a3}
Quantile tracking applies the feedback to the threshold instead of the level, $q_{t+1} = q_t + \eta(\mathrm{err}_t - \alpha)$. For bounded scores the long-run miss rate converges to $\alpha$ with the bound $(b+\eta)/(\eta T)$, under no distributional assumption, and the threshold is always finite. The integrator and the scorecaster refine the tracker, with faster recovery after a break and thresholds that follow the scores.

The methods of the chapter have so far been shown on different data. The next section runs all of them on the same scores, of the prices and of the load, and compares coverage and width.

## @end
The control view unifies the online methods. ACI, quantile tracking and the PID controller are feedback rules driven by the same signal, $\mathrm{err}_t - \alpha$, and they share the same type of guarantee, a long-run miss rate obtained from the boundedness of an accumulator. They differ in the variable they move and in how much structure of the scores they use.

# Case study: Romanian day-ahead prices
The previous sections introduced the methods one at a time, each on the data of its own study. This section asks which method keeps coverage under drift at the lowest width, on the same streams of scores. It is the first of two case studies on day-ahead prices: it defines the measures and tests used for the comparison and applies seven methods to the Romanian prices, the series on which the failure of a fixed calibration set was documented in Section 2.

## The Romanian market and the design of the comparison {h=2fae5ce2}
The Romanian market went through the regime change described in Section 2. The mean price was 39 EUR/MWh in 2020, 265 EUR/MWh in 2022 and 104 EUR/MWh in 2024, and the 0.9 quantile of the errors of the expert model moved from 13 to 95 and then 48 EUR/MWh. Neither the level nor the scale of the errors returned to the values of the calibration year.

The comparison on the Romanian prices uses 2142 test days from 2021 to 2026. All methods receive the same scores, the absolute errors of the expert model, as one stream per hour of the day, and every method is initialised on the scores of 2020. Differences in the results are then due to the calibration method alone, since the point forecast and the score are common.

Seven methods are compared: split conformal prediction with the fixed calibration of 2020, the rolling window, the weighted calibration, ACI, quantile tracking, conformal PID control and EnbPI. EnbPI is the exception to the common design, because it brings its own forecaster: 30 ridge models with the regressors of the expert model, fitted on bootstrap samples of the days before 2021 and never refitted. Its results therefore combine the effect of the sliding residual window with the effect of a point forecast that is not updated.

## Coverage and width of seven methods on the Romanian prices {h=952a6c62}
The chart summarises the comparison for the 90% intervals of the price over 2021 to 2026. The left panel gives the coverage of all hours for each method, with the nominal level as a reference, and the right panel the mean width of the intervals.

The two panels have to be read jointly. A method is acceptable when its coverage is close to 90%, and among acceptable methods the narrower interval is preferred. The fixed calibration has by far the narrowest interval and a coverage far below the target, so its width cannot be compared with the others. The widths are means over the finite intervals.

## Interpretation of the comparison {h=56bac196}
The feedback methods reach the target on average: ACI covers 89.8%, quantile tracking 89.1% and the PID controller 89.1%, and the weighted calibration reaches 89.6%. The methods that rely on an equal-weight window fall short, with 86.6% for the rolling window and 82.2% for EnbPI, and split conformal prediction covers 41.1%.

Among the methods near the target the widths are similar, from 107 EUR/MWh for the PID controller to 120 EUR/MWh for ACI. The controller is the narrowest of them at nearly the same coverage, in line with its lower thresholds in the previous section.

EnbPI pays for the absence of refitting. Its ensemble, fitted before 2021, has a mean absolute error of 31.1 EUR/MWh against 25.4 EUR/MWh for the expert model with a daily refit, and its coverage in 2021 is 66.7%. On a series with a break in the level, an interval whose centre is not updated loses both accuracy and coverage until the residual window has filled with the new errors.

## Measures of interval quality {h=8f2b6e66}
Four measures are used. For intervals $\hat C_t = [l_t, u_t]$ over $T$ test targets, the coverage is $\widehat{\mathrm{cov}} = \frac{1}{T}\sum_t \mathbf{1}\{y_t \in \hat C_t\}$ and the mean width is $\bar w = \frac{1}{T}\sum_t (u_t - l_t)$. The local coverage in a window of $m$ periods,

$$ \mathrm{cov}_t^{(m)} = \frac{1}{m}\sum_{r = t - m/2 + 1}^{t + m/2} \mathbf{1}\{y_r \in \hat C_r\} , $$ {#eq:localcov}

is the coverage of the $m$ periods centred at $t$. It shows when the misses occur, which the overall coverage averages away.

Coverage and width are two criteria, and a comparison needs a single one that trades them off correctly. The interval score of Chapter 4,

$$ \mathrm{IS}_\alpha = (u - l) + \tfrac{2}{\alpha}(l - y)\,\mathbf{1}\{y < l\} + \tfrac{2}{\alpha}(y - u)\,\mathbf{1}\{y > u\} , $$ {#eq:is}

charges the width and adds, for each miss, the distance of the outcome from the interval multiplied by $2/\alpha$. It is a proper score [@GneitingRaftery2007]: its expected value is minimised by the true $\alpha/2$ and $1-\alpha/2$ quantiles, so it ranks intervals by width and misses together and cannot be improved by an interval that is deliberately too narrow or too wide.

## Tests of the sequence of misses {h=81d6f28a}
Two likelihood ratio tests examine the sequence of misses. The test of unconditional coverage of @Kupiec1995 asks whether the miss probability is $\alpha$. With $x$ misses in $T$ periods and $\hat\pi = x/T$, the statistic

$$ \mathrm{LR}_{uc} = -2\log\frac{\alpha^{x}(1-\alpha)^{T-x}}{\hat\pi^{x}(1-\hat\pi)^{T-x}} $$ {#eq:kupiec}

compares the binomial likelihood at the nominal rate with the likelihood at the observed rate, and is distributed as $\chi^2(1)$ under the null hypothesis.

The independence test of @Christoffersen1998 asks whether a miss changes the probability of the next miss. It models the miss sequence as a first-order Markov chain with miss rates $\hat\pi_{01}$ after a cover and $\hat\pi_{11}$ after a miss, and compares the likelihood $L(\hat\pi)$ with a single rate to the likelihood $L(\hat\pi_{01}, \hat\pi_{11})$ with two rates, $\mathrm{LR}_{ind} = -2\log\{L(\hat\pi)/L(\hat\pi_{01}, \hat\pi_{11})\}$, also $\chi^2(1)$ under the null hypothesis.

The two tests address different failures. An interval can have the correct number of misses and still deliver them in clusters, which matters for a user who must survive a run of bad days. Under drift the cluster is the typical failure: the misses concentrate in the weeks after a change of the error law. In the comparison the tests are applied to each of the 24 hourly streams, and the result is the number of hours in which the null hypothesis is rejected at the 5% level.

## Local coverage of the adaptive methods on the Romanian prices {h=50183e78}
The chart shows the local coverage @eq:localcov of five methods on the prices, in a centred window of 90 days with all hours pooled. Split conformal prediction and the weighted calibration were shown in Section 2; the lines here are those of the rolling window, EnbPI and the three feedback methods.

The reader should look at three periods: the onset of the crisis in the second half of 2021, when the errors rise; the year 2023, when they fall; and the calmer years after it. A method with good local coverage has a line that stays near 90% in all three.

## Interpretation of the local coverage of the methods {h=0e8ef57a}
Every method has windows far below 90%. The lowest 90-day window has a coverage of 75.3% for ACI, 75.6% for the PID controller and 74.2% for quantile tracking. For quantile tracking it lies around November 2021, at the start of the crisis; for ACI it lies around July 2024, long after it. Feedback needs misses in order to react, so some under-coverage after a break is the cost of learning about it. The window methods dip much deeper, to 57.5% for the rolling window and 37.8% for EnbPI.

Over-coverage follows. In 2023 the thresholds learned in the crisis stay too wide for the falling errors, and the local coverage of all methods rises above the target.

A count of months summarises the paths. Of the 71 months of the test period, the coverage is below 85% in 18 months for ACI, 18 for the PID controller, 25 for the rolling window and 68 for split conformal prediction. Even the feedback methods are thus below 85% in a substantial share of the months, although their average coverage is within a point of the target.

## Coverage by volatility regime {h=f694c663}
The chart conditions the coverage on a volatility regime. Each test day is assigned to one of three regimes according to the mean score of the previous 7 days, with cut points at 19 and 26 EUR/MWh: calm, intermediate and volatile. The regime is known when the forecast is issued, so it is a legitimate conditioning variable, a property of the input in the sense of the conditional coverage @eq:conditional.

For each method the chart gives the coverage within each regime. Marginal validity only constrains the average of the three bars. A method that is valid conditionally on the regime has three bars near 90%; a method that over-covers in calm periods and under-covers in volatile ones has bars that decrease from left to right.

## Interpretation of the regimes {h=e1b632b7}
Coverage depends on the regime. The rolling window covers 90.1% of the hours on calm days and 80.3% on volatile days, and split conformal prediction covers 58.2% and 26.2%. The shortfall is concentrated on the days when the interval matters most.

The feedback methods are more even. ACI covers 90.6%, 90.6% and 88.1% in the three regimes, and the PID controller 91.6%, 90.4% and 85.3%. Their reaction to recent misses gives them a degree of conditional validity with respect to recent volatility, although none of their guarantees promises it.

The tests of the misses complete the picture. The test of unconditional coverage is rejected in 0 of 24 hours for ACI and in all 24 for the rolling window, so the miss rate of ACI is not separated from 10% by this test in any hourly stream. Independence is rejected at the 5% level in 24 of 24 hours for ACI and in 9 of 24 for the PID controller. The misses of ACI still cluster: its long-run rate is correct, and its misses arrive in runs. The scorecaster of the PID controller, which anticipates persistent scores, reduces this dependence without removing it: independence is still rejected in 9 of the 24 hours.

## Question for the room #4 {h=1a889cfd}
A paper reports a coverage of 90.1% for a conformal method on a test set of five years. The question is which further numbers decide whether the intervals are usable.

## Answer #4 {h=eaf432b1}
Coverage over time, coverage within groups, and width. The local coverage shows the lowest window in addition to the mean; on the prices a method with 89.8% on average had a window at 75.3%. Coverage by hour, season or volatility regime shows whether the average hides groups with far lower coverage, as the pooled threshold on the load did at midday.

The mean width and the interval score, compared with a baseline, show whether the coverage was obtained with informative intervals. The share of infinite or empty sets belongs to the same check, since an adaptive method can reach its long-run rate with sets that carry no information.

## Recap: the Romanian case study {h=dab245b3}
Static calibration failed on the Romanian prices and the feedback methods held: 41.1% for split conformal prediction against 89.8% for ACI and 89.1% for the PID controller. No method was valid in every window, and the lowest 90-day coverage of ACI was 75.3%.

Coverage also depends on the volatility regime, and the misses of every method cluster. The next section repeats the design on a second market, the day-ahead prices of Germany–Luxembourg.

## @end
On common scores, the ranking of the methods under drift is clear. A fixed calibration set fails, equal-weight windows adapt with a long delay, and weights and feedback restore the average coverage at similar widths. The remaining differences appear in the local coverage, in the coverage by regime and in the clustering of the misses, where the methods that use the dependence of the scores do best. An average coverage near the nominal level is a necessary property of a usable interval, and the section has shown how much it can leave undetected.

# Case study: German–Luxembourg day-ahead prices
A result obtained on one series may reflect the particular history of that series. This section is a second case study with the design of the first one, on the day-ahead prices of the Germany–Luxembourg bidding zone. It presents the market and its regime change, the failure of a fixed calibration set, the comparison of the seven methods and their local coverage, and then compares the two markets.

## The German–Luxembourg market {h=e4e07c15}
The second series is the hourly day-ahead price of the Germany–Luxembourg bidding zone over the same period as the Romanian one. Prices fall below zero in 3.9% of the hours since 2021, against 1.0% in Romania, and the hourly price ranges from -500 to 936 EUR/MWh.

The market went through the same regime change. The mean price was 30 EUR/MWh in 2020, 235 EUR/MWh in 2022 and 79 EUR/MWh in 2024. The design is that of the Romanian case study: the expert model refitted every day on 364 days, calibration on 2020, 2142 test days from 2021 to 2026 and the same seven methods with the same settings. Any difference in the results is then due to the market.

## A fixed calibration set on the German prices {h=26c699d5}
The chart has the layout of the Romanian one in Section 2. The top panel shows the daily mean price as a 7-day average, with the calibration year 2020 shaded. The bottom panel shows the coverage, in a centred 90-day window, of the 90% split conformal interval whose thresholds, one per hour, are computed on the scores of 2020 and then kept fixed.

## Interpretation of the German drift {h=4b3cc905}
The scores drift as in Romania. The 0.9 quantile of the absolute errors is 15 EUR/MWh in 2020 and 97 EUR/MWh in 2022, a factor of 6.7, against a factor of 7.5 in Romania.

The fixed interval fails in the same way. It covers 64.7% of the hours in 2021, 24.9% in 2022 and 53.1% in 2024, and its lowest 90-day window has a coverage of 18.3%.

Its thresholds are slightly larger than the Romanian ones, between 6.2 and 21.7 EUR/MWh by hour against 4.2 to 17.6, because the errors of 2020 were larger. This is why the coverage over the test period, 47.4%, is somewhat higher than the 41.1% of Romania, although both are far from the nominal level.

## Coverage and width of seven methods on the German prices {h=a35fcd7d}
The chart gives, for the seven methods, the coverage of the 90% intervals over all hours from 2021 to 2026 on the left and the mean width of the finite intervals on the right, as in the Romanian case study.

## Interpretation of the German comparison {h=c7f33fb8}
The feedback methods and the weighted calibration reach the target: ACI covers 89.6%, quantile tracking 89.1%, the PID controller 89.2% and the weighted calibration 89.5%. The window methods fall short, with 86.8% for the rolling window, 82.1% for EnbPI without refit and 47.4% for split conformal prediction.

The widths of the valid methods lie between 104 EUR/MWh for the PID controller and 114 EUR/MWh for ACI. The interval score, which combines width and misses, is 157 EUR/MWh for the PID controller, 161 for quantile tracking, 162 for the weighted calibration and 164 for ACI, against 174 for the rolling window, 228 for EnbPI and 305 for split conformal prediction.

## Local coverage of the adaptive methods on the German prices {h=fd6fda47}
The chart shows the coverage of five methods in a centred window of 90 days, with all hours pooled, over the test period.

## Interpretation of the German local coverage {h=eb7d81d8}
On this market the lowest windows come at the start of the crisis: 76.0% for ACI around September 2021 and 74.8% for the PID controller around October 2021. The window methods dip much deeper, to 47.0% for the rolling window and 31.8% for EnbPI.

Of the 71 months of the test period, the coverage is below 85% in 20 months for ACI, 16 for the PID controller, 22 for the rolling window and 67 for split conformal prediction. The test of unconditional coverage rejects in 0 of the 24 hourly streams for ACI and in 24 for the rolling window; the independence test rejects in 24 of 24 for ACI and in 7 for the PID controller. The misses cluster here as they do in Romania.

## The two markets compared {h=c97eb3de}
The table sets the two case studies next to each other: for each method, the coverage of the 90% interval from 2021 to 2026, the mean width in EUR/MWh and the lowest coverage of a 90-day window, in Romania and in Germany–Luxembourg.

## Interpretation of the two markets {h=ff13448f}
The ranking of the methods is the same in both markets: the feedback methods and the weights are near 90%, the equal-weight windows are below, and the fixed calibration set is far below.

Three things differ. The fixed set fails more in Romania, 41.1% against 47.4%, because the errors of the calibration year were smaller there: the 0.9 quantile of 2020 is 13 EUR/MWh against 15. The intervals are wider in Romania, 120 against 114 EUR/MWh for ACI, in line with the larger error of the point model, 25.4 against 24.5 EUR/MWh. And the worst period of ACI differs: 75.3% around July 2024 in Romania, 76.0% around September 2021 in Germany–Luxembourg, which points to a second break in the Romanian errors after the crisis.

## Recap: the German case study {h=3e0f84ce}
The findings do not depend on one market: on the German prices the fixed set covers 47.4%, ACI 89.6% and the PID controller 89.2%. What differs with the market is the level: the width of the intervals, the size of the failure of the fixed set and the date of the worst window.

Both markets show long-run validity with local shortfalls, with a lowest 90-day coverage of ACI of 75.3% and 76.0%. The next section turns to the day-ahead load, where the feedback is delayed, and to the quantiles of pretrained models.

## @end
Two markets with different price levels, different shares of negative prices and different errors of the same point model give the same conclusions about the methods. The differences between them are differences of degree, and each can be traced to a number: the size of the calibration errors, the error of the point forecast, the timing of the breaks in the scores.

# Day-ahead load and foundation-model quantiles
The last empirical section moves from prices to the Romanian day-ahead load. It first treats two practical points that the prices did not raise, the delay of the feedback in day-ahead forecasting and the choice between one pooled threshold and one threshold per hour. It then asks whether the zero-shot quantiles of three foundation models are calibrated on the load: it examines the coverage by hour, checks the overlap between the pretraining data and the evaluation period, applies online conformalized quantile regression per hour, and compares the calibrated intervals with those of a trained model.

## Intervals for the day-ahead load {h=1d231211}
The section has two questions: what changes when the last outcome is not yet known at the time of the forecast, and whether zero-shot quantiles are calibrated on the Romanian load. For the first, the online methods are applied to the absolute errors of the pooled LightGBM of Chapter 3, with scores from 10 January 2024 for calibration and 681 test days from 1 January 2025. For the second, the quantiles of three foundation models are examined by hour and then calibrated by hour.

## Online conformal methods on the Romanian load {h=fedbf71e}
The comparison on the load uses the Romanian day-ahead load, with the absolute errors of the pooled LightGBM as scores, over 681 forecast days from 1 January 2025. The left panel gives the coverage and the mean width of the 90% intervals of five methods: split conformal prediction, the rolling window, the weighted calibration, ACI and quantile tracking, each with one stream of scores per hour.

The right panel addresses a design choice. It shows the coverage by hour of the day of a rolling-window calibration in two versions, one threshold pooled over the 24 hours and one threshold per hour. The pooled version has 24 times as many scores per threshold; the per-hour version calibrates each hour on its own errors.

## Interpretation of the load comparison {h=bd70cf9c}
The load is a calmer series than the prices, and every method is close to the target. Split conformal prediction covers 85.7%, the rolling window 88.7%, the weighted calibration 90.3%, and ACI and quantile tracking 89.9% each. The widths of the updating methods differ by a few per cent, from 1157 MW for the rolling window to 1203 MW for quantile tracking. Without a break in the error law, the choice among the online methods matters little.

The choice between a pooled and a per-hour threshold matters much more. One threshold for all hours covers 88.3% overall, close to the nominal level, but 64.8% at 12:00 and 99.9% at 01:00. The errors of the load forecast are much larger at midday than at night, so a single threshold is too small for the midday hours and far too large for the night hours. The marginal guarantee holds for the pool and fails within each group. With one threshold per hour the coverage lies between 86.3% and 91.0% across the hours.

The result illustrates the practical route to conditional coverage described in Section 1. When a known grouping variable, here the hour, is related to the size of the errors, each group needs its own calibration set.

## Delayed feedback in day-ahead forecasting {h=df3d398a}
The online methods assume that the outcome of forecast $t$ is known before forecast $t+1$ is issued. In day-ahead forecasting of the load this fails. The forecast of day $d$ is issued at 12:00 of day $d-1$, when the load of $d-1$ has been observed only until 11:00. The scores available at the issue are $\{s_{j,h} : j \le d-2\}$, and the scores of day $d-1$ arrive one day late.

Every update must be shifted accordingly. ACI becomes $\alpha_d = \alpha_{d-1} + \gamma(\alpha - \mathrm{err}_{d-2})$, and the same shift applies to rolling windows and to quantile tracking. The delay slows the reaction by one day; the load results above were obtained with it.

The prices need no delay, because the prices of day $d-1$ are published on day $d-2$ and are known when the forecast of day $d$ is made. The distinction has to be checked for every application. Using the score of day $d-1$ for the load is an information leak: it produces intervals that could not have been issued, with a coverage that flatters the method.

## Quantile forecasts of foundation models {h=e17d9b92}
Three pretrained models are used: Chronos-2 [@AnsariEtAl2025], TimesFM 2.5 [@DasEtAl2024] and TiRex [@AuerEtAl2025]. Each returns the deciles 0.1 to 0.9 of every forecast horizon. The protocol is that of Chapter 1: the forecast is issued at 12:00 of day $d-1$ with a context of the last 56 days, and the horizons 13 to 36 hours ahead are the 24 hours of day $d$.

The interval studied is $[\hat q_{0.1}, \hat q_{0.9}]$, with a nominal coverage of 80%, the widest central interval that the deciles provide. The models have never been fitted to the Romanian load, so their quantiles reflect patterns learned from other series and the 56 days of context. Whether such quantiles are calibrated is an empirical question; the calibration of such models is studied by @AdlerEtAl2025.

## Coverage by hour of the zero-shot quantiles {h=bc47d2f3}
The chart shows the coverage of the 80% interval by target hour of the day, over 590 forecast days from 2 April 2025 to 12 November 2026. The left panel uses the raw quantiles of the models, and the right panel the intervals after conformal calibration by hour.

A calibrated forecast gives a flat profile at 80% in the left panel. A profile that is high at some hours and low at others indicates that the model spreads its uncertainty wrongly over the day, even if its average coverage is correct.

## Interpretation of the coverage by hour {h=ccabf825}
The overall coverage of the raw intervals is close to 80%: 78.6% for Chronos-2, 80.6% for TimesFM 2.5 and 82.7% for TiRex. The 80% interval of quantile LightGBM, the model trained on the series, covers 52.6%. On average the zero-shot quantiles are much better calibrated than the trained quantile model.

The average hides a pattern by hour. TimesFM 2.5 covers 92.4% at 03:00 and 60.5% at 12:00, TiRex 92.9% and 69.2%, and Chronos-2 81.0% and 70.5%. The intervals are too wide at night and too narrow at midday. The midday load depends on solar output, which the models do not observe: they receive only the past load, and the variability that the weather adds around noon is larger than the history of the series suggests.

Calibration by hour flattens the profile. At 12:00 the calibrated coverage is 80.3% for TimesFM 2.5 and 79.3% for TiRex.

## Pretraining overlap and the evaluation period {h=355fb5c8}
A zero-shot test is meaningful only on data the model has not seen. If the target series, or the evaluation period, was part of the pretraining corpus, the accuracy is inflated. The errors on such data would also be too small, so intervals calibrated on them would be optimistic. For a calibration study the overlap is therefore a threat to the coverage figures as well as to the accuracy figures.

The check used here relies on dates. The weights of TiRex were first released on 26 May 2025, those of TimesFM 2.5 on 2 September 2025 and those of Chronos-2 on 30 October 2025. Targets after all three releases cannot have been seen by any of the released models. There are 377 such days, from 1 November 2025.

On these days the raw coverage is 78.0% for Chronos-2, 80.4% for TimesFM 2.5 and 82.5% for TiRex, the same picture as on all 590 days. The findings of the section do not depend on the days that precede the releases.

## Online conformalized quantile regression {h=a446f40b}
The calibration combines three elements of the chapter: the CQR score of Section 1, a rolling window, and one stream per hour with delayed feedback. The score of each target hour is $s_{d,h} = \max\{\hat q_{0.1,d,h} - y_{d,h},\ y_{d,h} - \hat q_{0.9,d,h}\}$, as in @eq:cqr. The threshold of hour $h$ on day $d$ is the conformal quantile of the scores of that hour over a window of $m = 91$ days,

$$ \hat q_{d,h} = \text{conformal quantile of } \{s_{j,h} : d - 1 - m \le j \le d - 2\} , $$ {#eq:onlinecqr}

at the level $\alpha = 0.2$, and the calibrated interval is $[\hat q_{0.1,d,h} - \hat q_{d,h},\ \hat q_{0.9,d,h} + \hat q_{d,h}]$. The window ends at day $d-2$ because of the one-day delay of the load scores.

The thresholds learned show what the calibration does. At 03:00 and 12:00 they are $-86$ MW and $+285$ MW for TimesFM 2.5, and $-95$ MW and $+172$ MW for TiRex. The negative thresholds at night narrow intervals that were too wide, and the positive thresholds at midday widen intervals that were too narrow. A single pooled threshold could not do both; the correction requires the signed score of CQR and the grouping by hour.

## Coverage and interval score before and after calibration {h=668ff959}
The chart reports the coverage and the interval score of the 80% intervals of the day-ahead load over the 590 forecast days. Light bars refer to the raw quantiles and full bars to the calibrated intervals, for the three foundation models and for quantile LightGBM. A fifth entry, LightGBM + conformal, is the trained point forecast with absolute-residual scores calibrated in the same way; it has no raw version.

The coverage panel shows whether calibration brings each model to 80%. The interval-score panel shows whether the calibrated interval is a better forecast than the raw one, and how the models rank once all are calibrated to the same level.

## Interpretation of the calibrated intervals {h=2bcb48d2}
All calibrated intervals cover about 80%: 79.9% for Chronos-2, 80.3% for TimesFM 2.5, 79.5% for TiRex, and 81.1% for quantile LightGBM, up from 52.6% raw.

Calibration lowers the interval score. It falls from 1518 to 1462 MW for TimesFM 2.5 and from 1337 to 1301 MW for TiRex. These two models already had an average coverage near 80%, so the gain comes from the redistribution of width across the hours. The largest gain is that of quantile LightGBM, from 1577 to 1292 MW, whose raw interval was far too narrow.

The order of the three foundation models is unchanged by calibration. Chronos-2 remains first with 1197 MW, and the trained point forecast with conformal intervals scores 1309 MW. Calibration corrects the level and the hourly profile of each interval; the differences that remain reflect the quality of the underlying forecasts.

## Comparison with the trained model {h=04bc8085}
The differences in interval score are tested against LightGBM + conformal with the Diebold–Mariano test of Chapter 1, applied to the daily interval score with a HAC variance with 6 lags. The mean difference is in MW, and a negative value favours the model named.

The mean difference is $-112$ MW for Chronos-2, with $p = 0.061$; $-8$ MW for TiRex, with $p = 0.902$; $+153$ MW for TimesFM 2.5, with $p = 0.034$; and $-17$ MW for quantile LightGBM, with $p = 0.594$. TimesFM 2.5 is significantly worse than the trained model at the 5% level. The advantage of Chronos-2 is not separated from noise by this test at the 5% level, and neither are the small differences of TiRex and quantile LightGBM. The test does not establish that these three are equivalent to the trained model; with 590 daily scores it cannot distinguish their differences from sampling variation.

The comparison concerns one series under one protocol. Benchmarks over many series are the subject of Chapters 10, 11 and 13.

## Limits of conformal calibration {h=cb452085}
Calibration shifts the bounds of an interval. It cannot reorder the forecasts or sharpen their centre, so the width of the calibrated interval inherits the quality of the model: a poor quantile model gives valid but wide intervals.

Calibration also acts on one level at a time. A calibrated 80% interval says nothing about the 95% interval, which needs its own scores and its own threshold. For the foundation models used here the deciles do not reach beyond 0.1 and 0.9, so a wider interval has no raw counterpart to start from.

Finally, calibration acts on one horizon at a time. Twenty-four hourly intervals, each calibrated at 80%, do not form an 80% band for the whole day: the probability that all 24 hours fall inside their intervals is lower and depends on the dependence between the hours. Joint coverage requires that dependence, which was treated with sample paths in Chapter 4.

## Recap: load and foundation-model quantiles {h=71162310}
The zero-shot intervals are near 80% on average and far from it by hour, from 60.5% to 92.4% for TimesFM 2.5. Online CQR by hour, with a rolling window of 91 days and a one-day delay, repairs the profile.

The calibration is cheap and model-free. It needs only past forecasts and outcomes, and neither access to the model nor any retraining. The last section considers how AI tools fit into research on the questions that the chapter leaves open.

## @end
Pretrained models produce quantiles of reasonable average coverage on a series they were never fitted to, and the conformal layer corrects their systematic errors by hour at negligible cost. The division of labour of Section 1 holds here as well: the model supplies the centre and the shape of the interval, and the calibration supplies the level, for each group in which the errors differ.

# AI for scientific discovery
The last section takes the open question of the chapter, which coverage guarantee matters for a decision, and describes how an AI assistant can contribute to research on it and what the human must check. A constructed mini-case applies the checks to a claim about ACI.

## The open question of the chapter {h=c318bdff}
The guarantees of the chapter differ in what they promise. Long-run coverage holds for ACI on any data, yet its lowest 90-day coverage on the prices was 75.3%. A decision maker who is exposed during those 90 days is not protected by an average over 2142 days. The open question is which guarantee matters for a decision, and how it can be obtained.

Three directions are candidates. The first is coverage within regimes known in advance, the group-conditional route. The second is faster feedback, with step sizes that adapt to the drift. The third is better scores, built with a forecaster of the error scale, so that less is left for the feedback to correct.

An answer requires a common design: the same streams of scores for every method, and an evaluation by local and conditional coverage, width and tests of the misses, as in Sections 6 and 7.

## What AI can contribute: the discovery loop {h=8efd7937}
An assistant can contribute at each step of the discovery loop. For the literature, a prompt such as "List conformal methods with guarantees under distribution shift" returns candidates quickly; every DOI and every theorem number it returns is then checked against the source.

For hypotheses and code, the assistant can be asked to "Implement ACI with delayed feedback for day-ahead forecasts" and to "Write a test that fails if a threshold uses a future score". The second prompt matters as much as the first, because a leak in the feedback is the most likely error in an implementation and the hardest to see in the results.

For robustness and critique, a useful prompt is "Which assumption of each coverage theorem fails on these data?". In the report, the numbers come from the code and never from the assistant.

## What the human checks {h=15c86e3e}
The human checks three things. The first is the statement of each guarantee: whether it is marginal, conditional or long-run, and under which assumptions it holds. The theorems of this chapter are easily confused, and a claim that attaches the guarantee of one method to another is the typical error.

The second is the information set. Scores, weights and step sizes must be fixed with past data only, and the delay between a forecast and its outcome must be respected, as for the day-ahead load.

The third is the evaluation. Coverage is reported over time and by group, in addition to the average, and width and the interval score are reported next to the coverage.

## Mini-case: monthly coverage of ACI on the prices {h=012d2051}
The mini-case is a constructed example. An assistant states that "ACI guarantees 90% coverage, so every month is covered at 90%". The claim attaches a property of fixed periods to a guarantee about the long run.

The check computes the coverage of the 90% interval of ACI on the prices in each of the 71 months of the test period. The chart shows the coverage of each month as a bar, with the nominal level as a reference; the claim holds if all the bars are near 90%.

## Interpretation of the mini-case {h=bb5bf408}
The long-run coverage is as stated: 89.8% over 2142 days, with a bound of 0.085 on the gap from @eq:acibound. The monthly coverage is not. It ranges from 61.7% in July 2024 to 99.9%, with 18 of the 71 months below 85% and 5 below 80%.

The theorem explains the difference. For $T = 30$ days the bound @eq:acibound is 6.0, larger than any possible gap, so it places no constraint at all on a single month. The guarantee becomes informative only for horizons much longer than $1/\gamma$.

The correct statement is that the average miss rate converges to 10%, and that no period of fixed length is guaranteed. The assistant's sentence is a plausible paraphrase of the theorem, and only a reading of the bound together with a computation on the data shows that it is wrong.

## Project idea {h=18ea6c32}
A project can build conformal intervals for a European series, a price or a load, under the day-ahead protocol with the correct delay, and compare split conformal prediction, the weighted calibration, ACI, quantile tracking and EnbPI on the same scores. A replication target gives the project an anchor: @ZaffranEtAl2022 on French prices, or @GibbsCandEs2021 on other assets.

A doctoral extension can construct intervals for the 24 hours jointly, or study conditional coverage by regime with a proof or a counterexample. The data are public: Energy-Charts for prices and load, and the EODHD series of the course.

## Key takeaways {h=792d2dba}
Split conformal prediction calibrates any forecast and gives marginal coverage $1-\alpha$ under exchangeability. Time series are not exchangeable, and a fixed calibration set covered 41.1% on the prices. Weights bound the coverage gap by weighted total variation distances [@BarberEtAl2023].

Feedback gives long-run coverage for any data, with bounds of order $1/T$ for ACI and quantile tracking. Long-run coverage is a weaker property than local or conditional coverage, so coverage has to be reported over time and by group, together with the width. Zero-shot quantiles of foundation models need calibration by hour.

## @end
The chapter has given the intervals of Chapter 4 a guarantee and has shown the conditions under which the guarantee holds. Under exchangeability a quantile of past scores suffices; under drift the calibration must be updated, by weights or by feedback, and the guarantee changes from a statement about each case to a statement about the long run. In every application the method has to be judged by its coverage over time and within groups, and by the width at which that coverage is obtained.
