<!--
Course text of the web version, Chapter 4 (EN). Inserted into the page by latex/build_web_lecture.py.
Format: # section title (introduction), ## slide title {h=hash} (text), @after (text after the live block), ## @end (summary).
Numbered equations: $$ ... $$ {#eq:label}, reference @eq:label. Citations: @Key -> Author (year), [@Key] -> (Author, year).
Current hashes: python3 latex/build_web_lecture.py 4 --hashes
-->

## @intro

@epigraph GneitingBalabdaouiRaftery2007
paradigm of maximizing the sharpness of the predictive distributions subject to calibration

@text
Chapters 1 to 3 produced one number for each hour of the next day: the best point forecast of the Romanian load. A grid operator who buys reserves for that day needs more than one number. The reserve is set by the range the load may reach, and the cost of being short differs from the cost of holding unused capacity. Such decisions require the whole predictive distribution, or at least a set of its quantiles, and a forecast of that kind has to be evaluated differently from a point forecast.

The chapter develops the two halves of the problem. The first half concerns evaluation: the pinball loss, which is minimised by a quantile; proper scoring rules, which make the honest report of a belief optimal; and the distinction between calibration and sharpness, demonstrated by replicating the simulation study of @GneitingBalabdaouiRaftery2007. The second half concerns production: six probabilistic methods for the day-ahead load over 681 forecast days, distributional outputs for counts on the M5 sales, and sample paths that describe the joint law of the 24 hours of a day.

The main empirical result is that the simplest construction is the best one on the load. The LightGBM point forecast of Chapter 3, combined with the empirical quantiles of its own past out-of-sample errors, has the lowest CRPS, 217 MW, and a 90% interval that covers 88.2% of the observations. Quantile LightGBM and two networks with a distributional output learn their spread on the data they have already fitted, and their 90% intervals cover between 58.9% and 65.8% of the observations.

@chart load_scores
Mean CRPS from 19 quantile levels (left) and coverage of the central 90% interval (right) of six probabilistic methods for the Romanian day-ahead load, 681 forecast days from 1 January 2025 to 12 November 2026; the dashed line is the nominal 90%.

@goals
- **Define** the forms of a probabilistic forecast: distribution, quantiles, central intervals, densities and sample paths.
- **Derive** why the pinball loss is minimised by a quantile, and fit linear and boosted quantile models.
- **Evaluate** probabilistic forecasts with proper scoring rules: the log score, the CRPS, the interval score, the energy and variogram scores.
- **Separate** calibration from sharpness with PIT histograms and reliability diagrams, and replicate the simulation study of Gneiting, Balabdaoui and Raftery.
- **Compare** probabilistic methods for the day-ahead load and count laws for the M5 sales, with proper scores and the Diebold–Mariano test.

@plan
- Probabilistic forecasts | The predictive distribution, its forms, and the newsvendor decision that requires a quantile.
- Quantiles and the pinball loss | The loss that elicits a quantile, linear quantile regression, quantile LightGBM and quantile crossing.
- Proper scoring rules | Propriety, the log score, the CRPS and its quantile form, scores of benchmarks, an improper score.
- Case study: calibration and sharpness | The PIT, the four forecasters of Gneiting, Balabdaoui and Raftery, scores and the sharpness principle.
- Probabilistic forecasts of the Romanian load | Six methods over 681 forecast days: CRPS, coverage, PIT, reliability and significance.
- Distributional outputs and count laws | Gaussian and Student-t outputs, Poisson and negative binomial laws on the M5 sales.
- Sample paths and multivariate scores | Joint draws of the 24 hours, the energy and variogram scores, the daily energy.
- AI for scientific discovery | Why learned spreads are too narrow, and what the human checks in an assistant's claim of calibration.

## Today's question {h=d4492c2c}
Chapter 3 ended with the most accurate point forecast of the hourly load that the course has produced so far. A point forecast answers the question of the most likely value; it says nothing about how far the outcome may lie from it. For a system operator the second question matters as much as the first, because reserves have to be purchased in advance for the range of outcomes the system must withstand.

The answer of this chapter is to forecast a distribution, represented by quantiles, by a parametric density or by sample paths, and to judge it with proper scoring rules and with the two properties those rules reward, calibration and sharpness. Every method is tested on real data: the Romanian load, the M5 sales of one Walmart store and department, and the simulation design of a landmark paper on forecast evaluation.

## Roadmap of the chapter {h=e034bedf}
The chapter has three parts. The first three sections define what a probabilistic forecast is and how it is scored: quantiles and the pinball loss, then proper scoring rules for whole distributions. The case study of @GneitingBalabdaouiRaftery2007 then shows why a calibration check alone cannot rank forecasters and why proper scores can.

The second part applies these tools. Section 5 compares six methods for the day-ahead load; Section 6 turns to parametric output laws and to laws for counts; Section 7 moves from the marginal law of each hour to the joint law of the whole day. The last section asks how an AI assistant can help with the open question of the chapter, and what the human has to check.

## Prerequisites for Today (1/2) {h=f95af590}
The load forecasts use the day-ahead protocol of Chapter 1 without change. A forecast is issued at 12:00 of day $d-1$ for the 24 hours of day $d$; the models are refitted every 28 days on a sliding window of 364 days, and the forecasts are evaluated at rolling origins fixed in advance.

From Chapter 3 the chapter takes the pooled direct LightGBM, one model for all 24 target hours with the hour as a feature, and its feature set of lags, calendar and holiday indicators, Fourier terms and rolling means. It also takes the M5 sales of store CA_1 and department FOODS_3, with 28 test days, and the global LightGBM with the Tweedie loss fitted to them.

## Prerequisites for Today (2/2) {h=7eb38128}
The probability background is that of TSA, Chapter 1: the distribution function, the density and the quantile function of a random variable, and the normal, Student-$t$, Poisson and negative binomial laws. The networks of Section 5 are trained by maximum likelihood, so the negative log-likelihood is used as a loss.

Forecast comparison follows Chapter 1: a loss differential is computed for each forecast day, and the Diebold–Mariano test asks whether its mean differs from zero. The same test is applied in this chapter to the daily mean CRPS and to the multivariate scores of sample paths.

## Learning outcomes {h=deb9525e}
The first outcomes concern definitions and theory. A reader should be able to name the forms of a probabilistic forecast and the questions each can answer, to derive from the first-order condition why the pinball loss is minimised by a quantile, and to fit linear and boosted quantile models.

The remaining outcomes concern evaluation and models: scoring forecasts with the log score, the CRPS, the interval score and the energy and variogram scores; separating calibration from sharpness with PIT histograms and reliability diagrams, as in the replication of @GneitingBalabdaouiRaftery2007; and training networks with Gaussian, Student-$t$, Poisson and negative binomial outputs.

## Data used in this chapter {h=7a0ad407}
Three data sets carry the chapter. The Romanian hourly electricity load from 1 January 2023, from Energy-Charts (Fraunhofer ISE) and the ENTSO-E transparency data, is used for the quantile models, the scores and the sample paths. Its evaluation sample has 681 forecast days, from 1 January 2025 to 12 November 2026, with 24 hours each and 19 quantile levels.

The M5 sales of store CA_1 and department FOODS_3, 823 products with daily unit sales from the Walmart data of the M5 competition, serve the count laws. The case study uses 10 000 simulated cases from the design of @GneitingBalabdaouiRaftery2007, where the true law of every observation is known, so that calibration and sharpness can be measured against the truth.

# Probabilistic forecasts
The first section defines the object that the rest of the chapter forecasts and scores. A probabilistic forecast is a predictive distribution; quantiles, intervals, densities and sample paths are ways of representing it. The section also shows, with the newsvendor problem, why a decision with asymmetric costs needs a quantile and cannot be served by a point forecast.

## Point and distributional forecasts {h=ccd499d5}
A point forecast is a single functional of the conditional law of the target, usually its mean or median. A probabilistic forecast reports the law itself,

$$ F_{t+h|t}(y) = P\left(Y_{t+h} \le y \mid \mathcal{F}_t\right), $$ {#eq:pred}

where $\mathcal{F}_t$ is the information available at the issue time $t$ and $Y_{t+h}$ is the target $h$ steps ahead.

The predictive distribution contains every point forecast: the mean, the median and every quantile can be read from it. The converse fails, since a point forecast does not determine the spread or the shape of the law. Which functional is used as a point forecast depends on the loss of the user: squared error is minimised by the mean, absolute error by the median, and, as the next section shows, the pinball loss by a quantile.

## A week of probabilistic day-ahead load forecasts {h=d73c81d3}
The fan chart shows one week of quantile LightGBM forecasts for the Romanian load, from 5 October 2026 to 11 October 2026. Each day is forecast at 12:00 of the previous day. The line is the forecast median, and the three shaded bands are the central 50%, 70% and 90% intervals, bounded by the corresponding pairs of forecast quantiles; the observed load is drawn over them.

A fan chart is read band by band. The width of a band at a given hour is the forecast's statement of uncertainty for that hour, and a well-calibrated forecaster places about 90% of the observations inside the outer band over a long sample. The chart shows whether the width varies with the hour and where the observations leave the bands.

## Interpretation of the fan chart {h=29d0a369}
The width of the 90% interval varies considerably: in this week it ranges from 152 MW to 1462 MW, with a mean of 680 MW. The model has learned that some hours are harder to forecast than others, and its intervals widen and narrow with the daily cycle.

Of the 168 hours of the week, 83.9% fall inside the 90% interval. A single week cannot establish whether this deviation from 90% is systematic: hours within a week are strongly dependent, so the effective sample is much smaller than 168. Coverage and scores are assessed in Section 5 on all 681 forecast days, where the same model turns out to be clearly too narrow.

## Probabilistic forecasting in weather and energy {h=9da80fd2}
Weather services were the first to issue probabilistic forecasts routinely. An ensemble forecast runs the numerical model many times from perturbed initial states, and the spread of the runs measures the uncertainty of the forecast; the European Centre for Medium-Range Weather Forecasts (ECMWF) in Reading, shown in the photograph, is one of the main producers of such ensembles.

Energy forecasting followed. The Global Energy Forecasting Competition 2014 (GEFCom2014), described by @HongEtAl2016, had load, price, wind and solar tracks, and every track was scored by the pinball loss of quantile forecasts. The theory of evaluation used in this chapter comes mainly from @GneitingRaftery2007, @GneitingBalabdaouiRaftery2007 and the review of @GneitingKatzfuss2014.

## Forms of a probabilistic forecast {h=5252a655}
The quantile of level $\tau$ is defined through the generalised inverse, $q_\tau = F^{-1}(\tau) = \inf\{y : F(y) \ge \tau\}$, which exists also when $F$ has jumps or flat parts. A set of quantiles at chosen levels, 19 levels from 0.05 to 0.95 in this chapter, is the most common representation in practice, and pairs of quantiles give central intervals: $[q_{\alpha/2}, q_{1-\alpha/2}]$ has nominal coverage $1-\alpha$, so $[q_{0.05}, q_{0.95}]$ is the central 90% interval.

A parametric forecast outputs the parameters $\theta$ of a density $f(y \mid \theta)$, for example the mean and standard deviation of a normal law; every quantile and every probability then follows from $\theta$. Sample paths are $M$ joint draws of all horizons. They are the only one of the four forms that describes the dependence between horizons, and they are needed when a decision depends on a function of several targets, such as the daily total.

## The newsvendor decision and the predictive distribution {h=220917ef}
In the newsvendor problem an amount $q$ is chosen before the demand $Y$ is known. Each unit of shortfall costs $c_u$ and each unit of surplus costs $c_o$, so the expected cost is

$$ C(q) = c_u\, E(Y - q)^+ + c_o\, E(q - Y)^+ . $$

Differentiating gives $C'(q) = -c_u(1 - F(q)) + c_o F(q)$, which vanishes at $F(q^*) = c_u/(c_u + c_o)$. The optimal amount is the quantile of level $c_u/(c_u+c_o)$ of the predictive law.

The result shows why a point forecast is insufficient. With $c_u = 3$ and $c_o = 1$ the optimal amount is the 0.75 quantile; with other costs it is another quantile, and only the predictive distribution can supply all of them. The mean or the median is optimal only for the particular cost structures that make the critical ratio match them.

## Question for the room {h=9036b6a3}
A reserve is purchased for tomorrow's peak hour, and a shortfall costs four times as much as a surplus. The question is which quantile of the load forecast should be bought.

## Answer {h=023df73c}
The 0.8 quantile. With $c_u = 4$ and $c_o = 1$ the critical ratio of the newsvendor solution is $4/(4+1) = 0.8$, so the expected cost is minimised by buying the amount that the load exceeds with probability 0.2.

Buying the median would leave a 50% probability of a shortfall, the expensive outcome. The answer requires a forecast of the 0.8 quantile, which a point forecast does not provide.

## Recap: probabilistic forecasts {h=6760b853}
A probabilistic forecast is a predictive law, represented by quantiles, intervals, a density or sample paths. Decisions with asymmetric costs are solved by quantiles of that law, as the newsvendor problem shows with the critical ratio $c_u/(c_u+c_o)$.

To forecast a quantile, a model needs a loss whose minimiser is that quantile. The next section introduces it, the pinball loss.

## @end
The predictive distribution is the complete answer to a forecasting question, and the point forecast is one of its functionals. The newsvendor problem links the two: the decision fixes the level, and the distribution supplies the quantile.

# Quantiles and the pinball loss
Squared error leads to the mean and absolute error to the median. This section introduces the loss that leads to an arbitrary quantile, proves that it does, and uses it to fit two families of quantile models on the load: linear quantile regression and quantile LightGBM. Fitting each level separately creates a practical problem, quantile crossing, and the section ends with its remedy.

## Expected value of the pinball loss {h=3e4c50a7}
The left panel plots the pinball loss against the error $u = y - q$ for the levels 0.1, 0.5 and 0.9. Each curve is made of two straight lines meeting at zero, with slope $\tau$ for positive errors and $\tau - 1$ for negative ones; only the level 0.5 is symmetric.

The right panel plots the expected loss $E\,\rho_\tau(Y-q)$ as a function of the forecast $q$ when $Y$ follows a gamma law with shape 2 and scale 1. Each curve is convex and has a single minimum; the dotted vertical lines mark the true quantiles of the gamma law at the three levels, and the minimum of each curve lies on the corresponding line.

## Interpretation of the pinball loss {h=35be40d9}
At level 0.9 the slope for under-forecasts is 0.9 and that for over-forecasts is 0.1, so an under-forecast costs 9 times as much as an over-forecast of the same size. A forecaster minimising this loss pushes the forecast up until only 10% of the outcomes exceed it, which is the definition of the 0.9 quantile.

The expected losses are lowest at the quantiles of the gamma law: 0.53 at level 0.1, 1.68 at level 0.5 and 3.89 at level 0.9. The mean of the law is 2.0, so even the central quantile differs from the mean of a skewed law. The upper quantile is farther from the median than the lower one, the uneven spacing that characterises a right-skewed distribution and that a symmetric interval around the mean would miss.

## The pinball loss {h=78b72feb}
For a level $\tau \in (0,1)$, a quantile forecast $q$ and an observation $y$, the pinball loss is

$$ \rho_\tau(u) = u\,(\tau - \mathbf{1}\{u < 0\}) = \max\{\tau u,\, (\tau - 1) u\}, \qquad u = y - q . $$ {#eq:pinball}

It weights an observation above the forecast by $\tau$ and one below it by $1-\tau$.

At $\tau = 0.5$ the two weights are equal and $\rho_{0.5}(u) = |u|/2$, half the absolute error, so median forecasting with absolute error is a special case. The loss appears in the literature as the quantile loss, the check function of quantile regression and the quantile score of forecast evaluation; all three names denote @eq:pinball.

## Elicitation of the quantile by the pinball loss {h=be9f5e14}
Suppose $Y$ has distribution $F$ and consider the expected loss of a forecast $q$,

$$ L(q) = \tau \int_q^{\infty} (y - q)\, dF(y) + (1 - \tau) \int_{-\infty}^{q} (q - y)\, dF(y) . $$

Differentiating under the integral, the first term contributes $-\tau(1-F(q))$ and the second $(1-\tau)F(q)$, so $L'(q) = F(q) - \tau$. The derivative is non-decreasing in $q$, hence $L$ is convex, and its minimum is at $F(q^*) = \tau$, that is $q^* = F^{-1}(\tau)$.

A loss whose expected value is minimised by a given functional is said to elicit that functional. The consequence for estimation is direct: minimising the average pinball loss over a sample estimates the $\tau$-quantile, and minimising it over the parameters of a model estimates a conditional quantile. This is the basis of every quantile model in the chapter.

## Worked example: the pinball loss {h=11d227c9}
Take the five observations $y = (3, 5, 4, 8, 6)$, the level $\tau = 0.9$ and the forecast $q = 7$. Four observations lie below the forecast, so each costs $(1-0.9)(7-y)$: 0.40, 0.20, 0.30 and 0.10. The observation 8 lies above it and costs $0.9 \times (8-7) = 0.90$. The average loss is 0.38.

The sample median, $q = 5$, has an average loss of 0.78 at the same level, about twice as large. The observation 8 alone costs $0.9 \times 3$ against the median, while the over-forecasts of the observations below 7 are cheap. A forecast of the 0.9 quantile must therefore lie near the top of the sample, and the loss enforces this.

## Linear quantile regression (1/2) {h=64aa981f}
@KoenkerBassett1978 replaced the squared error of least squares by the pinball loss. For each level $\tau$ the coefficients solve

$$ \hat\beta_\tau = \arg\min_{\beta} \sum_{i=1}^{n} \rho_\tau\left(y_i - x_i^{\top}\beta\right), $$

and the conditional quantile forecast is $\hat q_\tau(x) = x^{\top}\hat\beta_\tau$. The objective is piecewise linear in $\beta$; splitting each residual into its positive and negative parts turns it into a linear programme, which is solved by the simplex or an interior-point method.

Quantile regression makes no assumption about the distribution of the errors. Each level has its own coefficients, so a feature can shift the lower and the upper quantiles by different amounts. Heteroscedasticity then appears as different slopes across levels, and skewness as uneven spacing between the fitted quantiles.

## Linear quantile regression (2/2) {h=8a2eb6c5}
Two properties make the estimator easy to interpret. It is equivariant: for $b > 0$, the $\tau$-quantile of $a + bY$ is $a + b\,\hat q_\tau$, so a change of units or a shift of the target carries through. At the solution, about $n\tau$ residuals are negative and $n(1-\tau)$ positive, the sample counterpart of $F(q^*) = \tau$.

On the load the model uses the features of Chapter 3, lags, rolling means, holiday indicators and Fourier terms, with the hour and the weekday as indicator variables and an intercept. Its limit is linearity: each quantile is a linear function of the features, so effects that depend on combinations of features, such as a holiday falling on a particular hour, are not represented unless they are built as explicit features.

## Quantile gradient boosting {h=be8759a3}
Gradient boosting, introduced in Chapter 3, fits each new tree to the gradients of the loss at the current prediction. With the pinball loss the gradient for case $i$ is

$$ g_i = \frac{\partial \rho_\tau(y_i - f_i)}{\partial f_i} = \mathbf{1}\{y_i < f_i\} - \tau, $$

where $f_i$ is the current prediction. It takes only two values and records the side of the error, not its size.

A tree fitted to such gradients finds the regions where the prediction is too high or too low, but its leaf values would carry no information about the magnitude of the errors. LightGBM therefore resets the value of each leaf to the $\tau$-quantile of the residuals of the cases in that leaf, according to the LightGBM documentation. In this chapter one model is fitted for each of the 19 levels $\tau = 0.05, 0.10, \dots, 0.95$, with the features and settings of the pooled model of Chapter 3.

## Crossing of separately estimated quantiles {h=f35b82d2}
The 19 quantile models are estimated independently, and nothing in their fitting enforces the order of the levels. For a given case the fitted 0.55 quantile can therefore lie below the fitted 0.50 quantile. Such a forecast is invalid, because the implied distribution function would decrease between the two levels.

@ChernozhukovFernAndezValGalichon2010 proposed the simplest remedy, rearrangement: sort the forecast quantiles of each case in increasing order and assign them to the levels in that order. The sorted curve is a valid quantile function, and they showed that it is never farther from the true quantile curve than the unsorted one. Rearrangement is therefore a correction without cost in accuracy.

## Quantile crossing in the day-ahead load forecasts {h=03afdc37}
The chart shows, for each target hour, the share of forecasts with at least one crossing among the 19 levels before sorting, over the 681 forecast days, for linear quantile regression and quantile LightGBM. A crossing anywhere in the set of 19 quantiles counts, so the measure is strict: one inverted pair of adjacent levels is enough.

The two curves differ in level more than in shape. The comparison shows which estimator produces crossings as a rule and which only occasionally, and the hour profile shows whether crossings concentrate at the hours where the forecasts are least certain.

## Interpretation of the crossings {h=dbed3e93}
Crossings are frequent for both models: 37.6% of the forecasts of linear quantile regression contain at least one, and every forecast of quantile LightGBM does, 100.0%. Boosted trees are piecewise constant in the features, and separate ensembles for neighbouring levels place their steps differently, so small inversions between adjacent levels are almost unavoidable.

The crossings are small, with a mean size of 14 MW for the linear model and 51 MW for LightGBM, but sorting them still improves the score. The CRPS of quantile LightGBM, defined in the next section, is 235.6 MW for the unsorted quantiles and 229.4 MW after sorting, as the result of @ChernozhukovFernAndezValGalichon2010 predicts. Every quantile forecast in the rest of the chapter is sorted before it is scored.

## Recap: quantiles and the pinball loss {h=5b1e5848}
The expected pinball loss is minimised where $F(q) = \tau$, so the pinball loss elicits the quantile. Linear quantile regression and quantile LightGBM both minimise it, one model per level, and the resulting quantiles are sorted to remove crossings.

The pinball loss scores one quantile at a time. The next section asks how to score a whole distribution, and introduces proper scoring rules.

## @end
The pinball loss turns quantile forecasting into loss minimisation, so any learner that accepts a custom loss becomes a quantile model. Fitting levels separately requires rearrangement afterwards, a step that only improves the forecast.

# Proper scoring rules
A probabilistic forecast is judged after the outcome is observed, by a score that compares the forecast law with the single realised value. This section asks which scores reward the forecaster for reporting the true belief. It opens with a chart in which two scores have this property and one does not, then defines propriety, the log score and the continuous ranked probability score, links the latter to the pinball loss, and lists the scores used by benchmarks.

## Expected scores of a Gaussian forecast {h=22d352b0}
The chart considers a target $Y \sim N(0,1)$ and a forecaster who always issues $N(0, s^2)$, with the correct centre and a standard deviation $s$ that may be wrong. For each $s$ it plots the expected value of three scores over the true law: the log score, the CRPS and the linear score. Lower values are better for all three.

The dot on each curve marks its minimum and the dashed vertical line marks the honest forecast $s = 1$. A score that rewards honesty has its minimum on the dashed line; a minimum elsewhere means the forecaster can lower the expected score by misreporting the spread.

## Interpretation of the expected scores {h=1a2e2628}
The log score and the CRPS are both minimised at $s = 1$. The expected CRPS is 0.564 at $s = 1$ and 0.656 at $s = 2$; the expected log score is 1.419 at $s = 1$ and 1.737 at $s = 2$. Both rise when the forecast is too wide or too narrow, so the forecaster gains nothing by misstating the uncertainty.

The linear score behaves differently. Its expected value is $-0.282$ at $s = 1$ and falls to $-0.391$ at $s = 0.2$, and it keeps falling as $s$ tends to zero. A forecaster scored by it would report a law that is too sharp. The requirement that the honest forecast be optimal in expectation is the definition of a proper scoring rule.

## Scoring rules and propriety {h=ddf1d26c}
A scoring rule $S(F, y)$ assigns a loss to the forecast distribution $F$ when $y$ is observed; in this chapter lower is better. When the observation follows a law $G$, the expected score is $S(F,G) = E_{Y\sim G} S(F,Y)$. Following @GneitingRaftery2007, the rule is proper if

$$ S(G, G) \le S(F, G) \quad \text{for all } F, G, $$ {#eq:proper}

and strictly proper if equality holds only for $F = G$.

Propriety is a statement about incentives. A forecaster whose belief is $G$ minimises the expected score by reporting $G$, so honesty is optimal; strict propriety adds that any other report is strictly worse. Proper scores are also the only sound basis for ranking forecasters, since an improper score can rank a dishonest forecaster above the one who knows the true law.

## The logarithmic score {h=307f8bcd}
The logarithmic score is the negative logarithm of the forecast density at the observation, $\mathrm{LogS}(F,y) = -\log f(y)$. Averaged over a sample it is the negative log-likelihood of the forecasts, so a model trained by maximum likelihood is trained to minimise its expected log score. It is strictly proper, and it is local: it depends on the forecast only through the density at the observed value.

The locality has two consequences. The score is very sensitive to the tails: when an observation falls where the forecast density is close to zero, the score becomes very large, without bound. And it is undefined for forecasts without a density, such as a finite set of quantiles, which is why the methods of Section 5 are compared by the CRPS instead.

## The continuous ranked probability score {h=3c7d57ab}
The continuous ranked probability score, introduced by @MathesonWinkler1976, compares the forecast distribution function with the step function of the observation,

$$ \mathrm{CRPS}(F, y) = \int_{-\infty}^{\infty} \left(F(z) - \mathbf{1}\{y \le z\}\right)^2 dz . $$ {#eq:crps}

It is small when $F$ rises steeply close to $y$, that is when the forecast is both concentrated and centred near the outcome.

@GneitingRaftery2007 give an equivalent kernel form, $\mathrm{CRPS}(F,y) = E|X-y| - \frac12 E|X-X'|$, with $X$ and $X'$ independent draws from $F$. The first term rewards closeness to the observation, and the second subtracts half the expected spread of the forecast. The CRPS is strictly proper for laws with a finite mean, is expressed in the units of $y$, MW for the load, and reduces to the absolute error $|\hat y - y|$ when the forecast puts all its mass on a point $\hat y$, so probabilistic and point forecasts can be compared on the same scale.

## CRPS of a Gaussian forecast {h=9ae022d8}
For a normal forecast $F = N(\mu,\sigma^2)$ the integral in @eq:crps has the closed form

$$ \mathrm{CRPS}(F, y) = \sigma \left[ z\,(2\Phi(z) - 1) + 2\varphi(z) - \frac{1}{\sqrt{\pi}} \right], \qquad z = \frac{y - \mu}{\sigma}, $$

where $\Phi$ and $\varphi$ are the standard normal distribution function and density. The score scales with $\sigma$ and otherwise depends only on the standardised error $z$.

For $\mu = 0$, $\sigma = 1$ and $y = 1$, the values $\Phi(1) = 0.8413$ and $\varphi(1) = 0.2420$ give $1 \times (2 \times 0.8413 - 1) + 2 \times 0.2420 - 0.5642 = 0.6024$, where $0.5642$ is $1/\sqrt{\pi}$. The same observation scored against a point forecast at 0 would have an absolute error of 1; the probabilistic forecast is penalised less because it assigned probability to values near 1.

## CRPS as an integral of pinball losses {h=6278e472}
@LaioTamea2007 and @GneitingRanjan2011 showed that the CRPS is twice the integral of the pinball losses over all levels,

$$ \mathrm{CRPS}(F, y) = 2 \int_0^1 \rho_\tau\left(y - F^{-1}(\tau)\right) d\tau . $$ {#eq:crpsq}

A forecast given by $K$ quantiles $\hat q_{\tau_1}, \dots, \hat q_{\tau_K}$ is therefore scored by the approximation $\frac{2}{K}\sum_k \rho_{\tau_k}(y - \hat q_{\tau_k})$, which needs no density and no distribution function between the levels.

The worked example shows the quality of the approximation. For $N(0,1)$ at $y = 1$ the exact CRPS is 0.6024; the 19 levels from 0.05 to 0.95 give 0.6317, and 999 levels give 0.6030. The 19-level grid leaves out the tails beyond 0.05 and 0.95, so it is a slightly biased estimate of the exact score; the bias is the same for every method scored on the same grid, which keeps the comparison of Section 5 fair.

## Scores used by benchmarks {h=74567717}
Forecasting benchmarks use normalised versions of these scores. The weighted quantile loss (WQL), used for example in the evaluation of Chronos by @AnsariEtAl2024, sums the quantile approximation of the CRPS over all targets and divides it by the sum of $|y_t|$. The normalisation makes series of different scale comparable and expresses the score as a fraction of the level of the series.

The interval score of @Winkler1972 evaluates a central $(1-\alpha)$ interval $[l,u]$ by its width plus a penalty for misses,

$$ \mathrm{IS}_\alpha = (u - l) + \tfrac{2}{\alpha}(l - y)\,\mathbf{1}\{y < l\} + \tfrac{2}{\alpha}(y - u)\,\mathbf{1}\{y > u\} . $$

The penalty grows with the distance of the observation from the interval and with the confidence of the interval, through the factor $2/\alpha$. Averaging interval scores over several levels gives the weighted interval score (WIS) of @BracherEtAl2021, used to evaluate epidemic forecasts in an interval format.

## The linear score as an improper score {h=ac14ea49}
The linear score $\mathrm{LinS}(F,y) = -f(y)$ rewards a high forecast density at the observation, which looks like a reasonable criterion. For $Y \sim N(0,1)$ and $F = N(0,s^2)$ its expected value is

$$ E\,\mathrm{LinS} = -\frac{1}{\sqrt{2\pi(1 + s^2)}}, $$

which decreases as $s$ tends to zero: the more overconfident the forecast, the better its expected score.

The example is the formal version of the chart that opened the section. A score that seems natural can reward dishonest forecasts, and the ranking it produces can reverse the ranking by quality. Propriety has to be checked before a score is used to rank probabilistic forecasts, and this chapter uses only proper scores for that purpose.

## Question for the room #2 {h=425741e5}
A forecaster is paid according to the coverage of the 90% interval: the pay rises as the coverage approaches 90%. The question is whether a useless forecast can earn the full pay.

## Answer #2 {h=4f35b22f}
Yes. An interval that is very wide on 90% of the days and empty on the remaining 10% reaches a coverage of exactly 90% without any information about the target. The climatological interval, the same on every day, also reaches the nominal coverage over a long sample while ignoring all information available at the issue time.

Coverage alone is therefore not a proper score: it measures one aspect of calibration and ignores sharpness. The interval score is proper for the quantiles at levels $\alpha/2$ and $1-\alpha/2$, because it adds the width of the interval to the penalty for misses.

## Recap: proper scoring rules {h=16f7fe94}
A proper score makes the true belief optimal in expectation. The log score, the CRPS, the pinball loss and the interval score are proper; the linear score and coverage alone are not. The CRPS links distributions and quantiles, as twice the integral of the pinball losses, so a set of quantiles can be scored directly.

A proper score summarises the quality of a forecast in one number. The next section decomposes that quality into calibration and sharpness.

## @end
Propriety is the minimal requirement for a score used to rank probabilistic forecasts. The CRPS is the main score of this chapter: it is proper, in the units of the target, and computable from quantiles.

# Case study: calibration and sharpness
@GneitingBalabdaouiRaftery2007 asked what it means for a probabilistic forecast to be good. Their simulation study showed that the standard check of the time, a flat histogram of the probability integral transform, is passed by forecasters of very different quality. This section defines the PIT, replicates the design of their Table 1 with 10 000 cases, and shows how proper scores and the sharpness of the forecasts rank the four forecasters.

## Motivation and scope of the case study {h=8fd4d442}
Before @GneitingBalabdaouiRaftery2007, calibration was commonly checked by the histogram of the PIT values: a flat histogram was taken as evidence of a good forecast. The authors constructed four forecasters of the same Gaussian process, all of which produce essentially flat PIT histograms, while only one of them uses all the information available. The paper, co-authored by Adrian Raftery, shown in the photograph, used this example to motivate a new criterion for probabilistic forecasts.

The replication follows the design of their Table 1 with 10 000 independent cases. In a simulation the true law of every observation is known, so the quality of each forecaster can be stated exactly and compared with what the PIT histograms, the scores and the interval widths reveal.

## Probability integral transform {h=d882e186}
The probability integral transform of an observation is the forecast distribution function evaluated at it,

$$ U_t = F_t(Y_t), $$ {#eq:pit}

as proposed by @Dawid1984 and applied to density forecasts by @DieboldGuntherTay1998. If $F_t$ is the true continuous law of $Y_t$, then $U_t$ is uniform on $[0,1]$, so the histogram of the PIT values over many forecasts should be flat.

Departures from flatness have characteristic shapes. A U-shaped histogram has too many observations in the outer bins: the forecast intervals are too narrow. A hump in the middle means the intervals are too wide, and a slope means the forecasts are biased. For counts, $F_t$ has jumps and the PIT is not uniform even for the true law; @CzadoGneitingHeld2009 restore uniformity with the randomised PIT, $U = F(y-1) + V(F(y) - F(y-1))$ with $V$ uniform on $[0,1]$, used in Section 6.

## Specification of the simulation study {h=bda9ade8}
Nature draws a mean $\mu_t \sim N(0,1)$ for each case and the observation from $G_t = N(\mu_t, 1)$. The ideal forecaster knows $\mu_t$ and issues the true law $N(\mu_t, 1)$. The climatological forecaster ignores $\mu_t$ and issues the unconditional law $N(0, 2)$, whose variance 2 is the sum of the variance of $\mu_t$ and of the noise.

The other two forecasters are deliberately imperfect. The unfocused forecaster issues an equal mixture of $N(\mu_t,1)$ and $N(\mu_t+\tau_t,1)$, where $\tau_t = \pm 1$ with probability one half each. Hamill's forecaster issues $N(\mu_t + \delta_t, \sigma_t^2)$ with $(\delta_t, \sigma_t^2)$ equal to $(\frac12, 1)$, $(-\frac12, 1)$ or $(0, \frac{169}{100})$, each with probability one third: it is biased up, biased down or too wide, at random.

## PIT histograms of the four forecasters {h=31bf97ee}
The chart shows the PIT histograms of the four forecasters over the 10 000 simulated cases, with 10 bins and the uniform density as a dashed line. Each histogram is computed from the forecast law of each case evaluated at its observation, @eq:pit.

The question the chart asks is whether the PIT histogram can tell the four forecasters apart. A histogram that departs from the dashed line identifies a miscalibrated forecaster; histograms that all lie on it give no ranking.

## Interpretation of the PIT histograms {h=63e2dac5}
All four histograms are essentially flat. The bin heights of the ideal forecaster range from 0.96 to 1.03 and those of Hamill's forecaster from 0.98 to 1.01, deviations of the size expected from sampling variation with 10 000 cases.

Yet only the ideal forecaster uses $\mu_t$ correctly. The climatological forecaster ignores it, and the unfocused and Hamill's forecasters add random biases or random excess spread to it. A flat PIT histogram is therefore a necessary condition for a good forecast, not a sufficient one. This is the central point of @GneitingBalabdaouiRaftery2007, and it motivates the search for a criterion that also accounts for the information in the forecast.

## Modes of calibration {h=e251c422}
@GneitingBalabdaouiRaftery2007 distinguish several modes of calibration. A sequence of forecasts $F_t$ is probabilistically calibrated relative to the true laws $G_t$ if

$$ \frac{1}{T}\sum_{t=1}^{T} G_t\left(F_t^{-1}(p)\right) \to p \quad \text{for all } p \in (0, 1), $$

which is equivalent to a uniform PIT in the limit. It is marginally calibrated if the average forecast law equals the average true law, so that the forecasts reproduce the unconditional distribution of the observations.

In the simulation, the ideal and the climatological forecasters are calibrated in both modes. The unfocused forecaster is probabilistically calibrated only, and Hamill's forecaster is probabilistically calibrated up to an error of at most 0.0032. Calibration in either mode is compatible with ignoring the conditional information entirely, as the climatological forecaster shows.

## Scores and sharpness of the four forecasters {h=2f8de38b}
The chart compares the four forecasters by two quantities over the 10 000 simulated cases: the mean CRPS, a proper score, and the mean width of the central 90% interval, a measure of sharpness. Shorter bars are better for both.

The two panels answer different questions. The CRPS assesses the forecast against the observations; the interval width depends on the forecast alone. Comparing them shows whether the forecaster with the best score is also the one with the narrowest intervals.

## Interpretation of the scores {h=ab702de2}
The CRPS ranks the ideal forecaster first: 0.567 for the ideal, 0.616 for Hamill's, 0.639 for the unfocused and 0.801 for the climatological forecaster. Table 5 of the paper reports 0.56, 0.61, 0.63 and 0.78, the same ranking. The ideal forecaster is also the sharpest, with a 90% interval width of 3.29, against 3.62, 3.68 and 4.65 for the others, the values of Table 4.

Coverage cannot separate them. The 90% intervals cover 89.9%, 89.4%, 89.8% and 90.0% of the observations, all close to the nominal level. Among calibrated forecasters, the one with narrower intervals has used more information, and the proper score detects this without being told which forecaster is calibrated.

## Interpretation of the log score {h=073311ec}
The log score produces the same ranking: 1.423 for the ideal, 1.523 for Hamill's, 1.542 for the unfocused and 1.770 for the climatological forecaster, against 1.41, 1.52, 1.53 and 1.75 in Table 5 of the paper. Two different strictly proper scores agree on the order, as they should when one forecaster issues the true law.

Proper scores reward calibration and sharpness together. The ideal forecaster is calibrated and the sharpest, and it is ranked first by both scores. The replication reproduces the ranking and the widths; the small differences in the scores come from the random draws of a finite simulation.

## The sharpness principle {h=afa4348f}
Section 2.4 of @GneitingBalabdaouiRaftery2007 states the principle that the chapter adopts: the goal of probabilistic forecasting is to maximise the sharpness of the predictive distributions subject to calibration. Sharpness is the concentration of the forecast law, a property of the forecast alone, measured for example by the mean width of central intervals. Calibration is the statistical consistency between forecasts and observations, a joint property of the forecast and the data.

The principle orders the two properties. Sharpness is desirable only among calibrated forecasts, since a narrow but miscalibrated interval misleads the user. Proper scores implement the principle without a separate weighting of the two: a forecast that is sharp but miscalibrated is penalised by the misses, and one that is calibrated but wide is penalised by its spread.

## Reliability diagram of quantile forecasts {h=74c26aea}
For quantile forecasts the PIT is replaced by its discrete counterpart. For each level $\tau_k$ the hit rate

$$ \hat p_k = \frac{1}{T} \sum_{t=1}^{T} \mathbf{1}\left\{y_t \le \hat q_{\tau_k, t}\right\} $$

is the share of observations at or below the forecast quantile. For calibrated quantiles $\hat p_k \approx \tau_k$, and the reliability diagram, which plots $\hat p_k$ against $\tau_k$, follows the diagonal.

The deviations are read by level. Points below the diagonal at high levels mean the upper quantiles are too low; points above it at low levels mean the lower quantiles are too high; both together describe intervals that are too narrow. The PIT histogram of a quantile grid follows from the same counts: the share of observations between $\hat q_{\tau_k}$ and $\hat q_{\tau_{k+1}}$ should equal $\tau_{k+1} - \tau_k$.

## Recap: calibration and sharpness {h=a7fea5ab}
The four forecasters of the simulation all have flat PIT histograms, so calibration alone cannot rank them. The CRPS and the log score rank them correctly, because proper scores reward sharpness subject to calibration.

The next section applies the same tools, the CRPS, coverage, PIT histograms and reliability diagrams, to six methods for the Romanian load over 681 forecast days.

## @end
Calibration is a property that a forecast can have without being useful, and sharpness is useful only under calibration. Proper scores combine the two, which is why they are the primary criterion and the PIT and reliability diagrams the diagnostic.

# Probabilistic forecasts of the Romanian load
This section asks which method gives the best predictive distribution of the day-ahead load. Six methods are compared over 681 forecast days by the CRPS, the coverage of the 90% interval, the PIT histogram and the reliability diagram, and the differences are tested with the Diebold–Mariano test. The result is that the spread obtained from past out-of-sample errors is better calibrated than any spread learned on the training data.

## Uncertainty in day-ahead load {h=9bc4a005}
The transmission system operator balances supply and load in real time, as in the control room in the photograph. Reserves are purchased in advance for the likely range of the forecast error, and an upper quantile of tomorrow's load is the quantity that determines their size. The quality of a probabilistic load forecast therefore has a direct cost.

The comparison uses the protocol of Chapters 1 and 3: forecasts issued at 12:00 of day $d-1$ for the 24 hours of day $d$, a sliding window of 364 days and a refit every 28 days. Every method produces 19 quantiles per hour, and all are scored on the same 681 forecast days by the CRPS, the coverage of the 90% interval and the PIT.

## Probabilistic methods of the comparison {h=c989492b}
The six methods differ in how they produce the spread of the forecast. Two methods start from a point forecast and add the empirical quantiles of its past errors: the seasonal naive forecast $y_{T-168}$, the load of the same hour one week earlier, and the pooled LightGBM of Chapter 3. Two methods estimate the quantiles directly with the pinball loss: linear quantile regression of @KoenkerBassett1978 and quantile LightGBM, both with the features of Chapter 3.

The last two methods are networks with a distributional output, two hidden layers of 64 units each, which output either the mean and standard deviation of a Gaussian law or the mean, scale and degrees of freedom of a Student-$t$ law. Every set of quantiles is sorted before scoring, and the network laws are evaluated at the same 19 levels from 0.05 to 0.95, so that all methods are scored on the same grid.

## Quantiles from past errors of a point forecast {h=7600a285}
The first construction turns a point forecast into a distribution by adding the empirical quantiles of its own past errors,

$$ \hat q_{\tau, d, h} = \hat y_{d,h} + Q_\tau\left\{e_{j,h} : d - 1 - 364 \le j \le d - 2\right\}, $$

where $\hat y_{d,h}$ is the point forecast for hour $h$ of day $d$, $e_{j,h} = y_{j,h} - \hat y_{j,h}$ are the out-of-sample errors of earlier forecasts of the same hour, and $Q_\tau$ is the empirical $\tau$-quantile.

Two details matter. The errors are out-of-sample: each $e_{j,h}$ is the error of a forecast made before day $j$ was observed, so it measures the uncertainty the model actually faces. And day $d-1$ is excluded, because at 12:00 of $d-1$ its afternoon hours are not yet observed. The method assumes that the errors are exchangeable over the past year, so it applies the same spread to calm and to volatile days; its intervals vary with the hour but not with the conditions of the day.

## Networks with a distributional output {h=93382de4}
A network with a distributional output maps the features $\mathbf{x}_i$ of Chapter 3 to the parameters of a chosen law $p$ and is trained by maximum likelihood, as in DeepAR of @SalinasEtAl2020:

$$ \hat\theta = \arg\min_{\theta} -\sum_{i} \log p\left(y_i \mid g_\theta(\mathbf{x}_i)\right) . $$

The loss is the log score of Section 3 summed over the training cases, so the network is trained by a proper score.

The output layer enforces the constraints of the parameters. The mean $\mu$ has an identity output, the scale is $\sigma = \mathrm{softplus}(\cdot) + 10^{-3}$, which keeps it positive, and for the Student-$t$ law the degrees of freedom are $\nu = 2 + \mathrm{softplus}(\cdot)$, which keeps the variance finite. Inputs and target are standardised on each training window; the network is trained with Adam for 60 epochs in batches of 256, and one network is trained at each refit.

## CRPS and coverage of the six methods {h=50bbcfa7}
The chart compares the six methods over the 681 forecast days of 24 hours, from 1 January 2025 to 12 November 2026. The left panel gives the mean CRPS computed from the 19 quantiles with @eq:crpsq, in MW; the right panel gives the coverage of the interval $[\hat q_{0.05}, \hat q_{0.95}]$, with the nominal 90% as a dashed line.

The two panels are read together. The CRPS ranks the methods by overall quality; the coverage shows whether a method's intervals have the width they claim. A method with a good CRPS and poor coverage is accurate in its centre and wrong about its uncertainty.

## Interpretation of the scores (1/2) {h=162ffe35}
LightGBM with past errors has the lowest CRPS, 217 MW, against 229 MW for quantile LightGBM; the seasonal naive forecast with past errors is far behind at 316 MW. The other learned distributions are close to quantile LightGBM: 226 MW for linear quantile regression, 229 MW for the Gaussian network and 228 MW for the Student-$t$ network.

The differences do not come from the centre of the forecasts. The mean absolute error of the forecast median is 285 MW for quantile LightGBM and 290 MW for LightGBM with past errors, so the medians are about as accurate as each other and as the point model. The advantage of past errors in CRPS must therefore come from the spread, which the coverage panel shows.

## Interpretation of the scores (2/2) {h=3ccd384b}
Coverage separates the methods clearly. The 90% intervals built from past errors cover 88.8% of the observations for the seasonal naive forecast and 88.2% for LightGBM, close to the nominal level; linear quantile regression covers 83.8%, quantile LightGBM 65.8%, and the Gaussian and Student-$t$ networks 58.9% and 60.8%.

The learned intervals are too narrow. The mean width of the 90% interval is 702 MW for quantile LightGBM against 1126 MW for LightGBM with past errors, and the interval score, which charges both width and misses, is 2277 MW against 1606 MW. The narrower interval is penalised more, because its misses are frequent and large. The cause is that these models learn their spread from training data they have already fitted, which the next frame examines.

## In-sample and out-of-sample spread {h=6c479ab5}
The first training window of the backtest has 8 496 rows. Quantile LightGBM for the levels 0.05 and 0.95, fitted on these rows and evaluated on the same rows, has a 90% coverage of 90.5% and a mean interval width of 565 MW. In sample the quantile models are calibrated, as the first-order condition of the pinball loss implies for the data over which it was minimised.

The point model shows why this does not carry over. Its mean absolute error on its own training rows is 64 MW, and on the next 28 forecast days it is 354 MW. A flexible learner fits part of the training noise, so its in-sample residuals are much smaller than its out-of-sample errors, and quantiles learned from the training data describe the in-sample residuals. Past out-of-sample errors measure the relevant spread directly; Chapter 5 builds on this idea.

## Pinball loss by quantile level {h=9da5588f}
The chart decomposes the CRPS by level. For each of the 19 levels it plots the mean pinball loss of each method divided by that of quantile LightGBM, over the 681 forecast days of 24 hours. A value below 1 means the method is better than quantile LightGBM at that level.

Since the CRPS is proportional to the average of the pinball losses over the levels, the chart shows where the differences in CRPS arise: at the centre of the distribution, where accuracy of the median matters, or in the tails, where the width of the intervals matters.

## Interpretation of the pinball loss by level {h=d0e765de}
Near the median the learned models are as good as the past-error construction. At level 0.5 LightGBM with past errors has 1.02 times the pinball loss of quantile LightGBM, a difference consistent with the similar mean absolute errors of their medians.

In the tails the past errors win clearly: at level 0.05 LightGBM with past errors has 0.66 times the loss of quantile LightGBM, and at level 0.95 0.76 times. Narrow intervals are punished at both ends, by observations below the lower quantile and above the upper one. The seasonal naive forecast with past errors loses at every level, most at the centre, where its point forecast is weakest; its calibrated tails cannot compensate for a poor centre.

## PIT histograms of the six methods {h=a2f6708e}
The chart shows the PIT histograms of the six methods with 20 bins. For the two networks the PIT is exact, the forecast distribution function at the observation. For the quantile methods the bins are those defined by the 19 quantiles, as in the reliability diagram of Section 4: the share of observations between adjacent forecast quantiles, rescaled so that a calibrated forecast gives height 1.

The dashed line is the uniform density. The two outer bins hold the observations below $\hat q_{0.05}$ and above $\hat q_{0.95}$; their heights say directly how often the 90% interval is missed on each side.

## Interpretation of the PIT histograms #2 {h=7d72789e}
The methods based on past errors give nearly flat histograms: 11.8% of the observations fall outside the 90% interval for LightGBM and 11.2% for the seasonal naive forecast, against a nominal 10%. Their calibration is close to the target.

The learned laws are U-shaped. Outside the 90% interval lie 34.2% of the observations for quantile LightGBM and 41.1% for the Gaussian network. The U-shape is the signature of a forecast law that is too narrow, as in Section 4. Linear quantile regression lies in between, with 16.2% outside: a less flexible model fits less of the training noise, so its in-sample spread is closer to the out-of-sample one.

## Reliability of the quantile forecasts {h=d0bcb495}
The reliability diagram plots, for each of the 19 levels, the share of observations below the forecast quantile against the level. The dashed diagonal is perfect reliability. Each method is one curve.

The slope of a curve is the quantity to read. A curve steeper than the diagonal means intervals that are too wide, and a curve flatter than the diagonal, above it at low levels and below it at high levels, means intervals that are too narrow. A parallel shift means bias.

## Interpretation of the reliability diagram {h=a9da2dd5}
LightGBM with past errors stays on the diagonal: 0.06 of the observations lie below its 0.05 quantile and 0.95 below its 0.95 quantile. The learned models are flatter than the diagonal; for quantile LightGBM the corresponding shares are 0.18 and 0.84, so its lower quantiles are too high and its upper quantiles too low.

The reliability diagram is read before the score because it says how a forecast should be repaired. Here the repair is to widen the learned intervals, at both ends, by a factor that the out-of-sample errors determine. The score says only that the forecast is worse; the diagram says in which direction.

## CRPS by hour of the forecast day {h=dda22ef0}
The chart plots the mean CRPS of each target hour, from 00:00 to 23:00, for the six methods, with all forecasts issued at 12:00 of the previous day. The CRPS is in MW, so the curves show both the difficulty of each hour and the differences between methods at that hour.

The comparison by hour shows whether the advantage of one method is uniform over the day or concentrated at the hours of greatest uncertainty.

## Interpretation of the CRPS by hour {h=a713b83d}
The uncertainty peaks at midday. For LightGBM with past errors the CRPS is 97 MW at 03:00 and 391 MW at 12:00. The midday load seen by the grid depends on rooftop solar output, which reduces the demand on the transmission system when the sun shines, and no feature of the model describes tomorrow's sunshine, as noted in Chapter 3.

At night the methods are close: at 03:00 the CRPS is 97 MW for LightGBM with past errors and 98 MW for quantile LightGBM. When the load is predictable, the forecast error is small and a narrow law costs little. The differences between the methods arise in the uncertain hours, where narrow intervals are missed most often and by the largest amounts.

## Significance of the score differences {h=69026eb7}
The differences in mean CRPS are tested with the Diebold–Mariano test of Chapter 1. For each forecast day $t$ the loss differential is the daily mean CRPS of a method minus that of quantile LightGBM, the reference, $d_t = \overline{\mathrm{CRPS}}_t(\text{method}) - \overline{\mathrm{CRPS}}_t(\text{quantile LightGBM})$. The test statistic divides the mean $\bar d$ by its standard error, estimated with a HAC variance with 6 lags, because the daily differentials are autocorrelated.

LightGBM with past errors has $\bar d = -12.3$ MW, a statistic of $-3.00$ and a $p$-value of 0.003, so it beats quantile LightGBM at the 1% level. The seasonal naive forecast with past errors is significantly worse, $\bar d = +86.5$ MW with a statistic of $+7.58$. Linear quantile regression, $\bar d = -3.0$ MW and $p = 0.584$, and the Student-$t$ network, $\bar d = -1.8$ MW and $p = 0.797$, are not separated from quantile LightGBM by the test; their small differences are within the noise of 681 days.

## Question for the room #3 {h=f5a8d012}
A colleague trains quantile LightGBM and reports that the in-sample coverage of its 90% interval is 90.5%. The question is whether the model is calibrated.

## Answer #3 {h=ed9488aa}
Not necessarily. In-sample coverage measures how well the quantile models fit the rows they were trained on, and says nothing about forecasts of new days. On the 681 forecast days the out-of-sample coverage of the same model is 65.8%.

Calibration is a property of forecasts, so it has to be judged on forecasts made before the outcome was observed. In-sample coverage close to the nominal level is what the pinball loss guarantees by construction and carries no evidence about calibration.

## Recap: probabilistic load forecasts {h=6d082a3f}
The LightGBM point forecast with the empirical quantiles of its past out-of-sample errors gave the best predictive distribution: the lowest CRPS, 217 MW, and a 90% coverage of 88.2%, close to the nominal level. Quantile LightGBM and the two networks have medians of similar accuracy but intervals that are too narrow, because their spread was learned on data they had already fitted.

The networks of this section assumed a Gaussian or a Student-$t$ law. The next section examines output laws in more detail, including laws for counts.

## @end
On the load, the spread of a probabilistic forecast is the harder part, and a spread learned in-sample is too narrow. Past out-of-sample errors give calibrated intervals, and the difference in CRPS is significant at the 1% level.

# Distributional outputs and count laws
A network with a distributional output is as good as the law it assumes. This section writes out the negative log-likelihoods of the common continuous laws and of the Poisson and negative binomial laws for counts, defines the scaled pinball loss of the M5 uncertainty competition, and compares the laws on the load and on the daily sales of 823 M5 products.

## Common output laws {h=f3a67483}
For a Gaussian output the loss of one observation is $-\log f(y) = \log\sigma + \frac12\log(2\pi) + (y-\mu)^2/(2\sigma^2)$. The last term grows quadratically in the standardised error, so a single large miss can dominate the loss and drive the estimated $\sigma$ upward.

The Student-$t$ law with $\nu$ degrees of freedom replaces the quadratic term by $\frac{\nu+1}{2}\log\left(1 + (y-\mu)^2/(\nu\sigma^2)\right)$, which grows only logarithmically in the error; large errors are treated as part of a heavy tail. A mixture $f(y) = \sum_k w_k f_k(y \mid \theta_k)$ with weights summing to one, produced by a softmax output, can represent multimodal or skewed laws that no single component fits.

## Laws for counts {h=74bb55f0}
Sales of single products are non-negative integers, often zero. The Poisson law with mean $\mu$ has variance equal to its mean, $\mathrm{Var}\,Y = \mu$. The negative binomial law with mean $\mu$ and size $r$ has variance $\mu + \mu^2/r$, larger than the mean: it allows overdispersion, and tends to the Poisson law as $r \to \infty$. DeepAR of @SalinasEtAl2020 uses the negative binomial law for count series.

Here the size of each product is estimated by the method of moments,

$$ \hat r_i = \frac{\overline{m^2}}{\overline{(y - m)^2} - \bar m}, $$

where $m$ is the mean of the 28 days before each training day and the averages run over the last 364 days. The denominator is the variance in excess of the Poisson variance; if it is not positive, the product has no overdispersion and the Poisson law is used.

## The scaled pinball loss of M5 Uncertainty {h=f89c764c}
The uncertainty track of the M5 competition, reported by @MakridakisEtAl2022, asked for nine quantiles, $u \in \{0.005, 0.025, 0.165, 0.25, 0.5, 0.75, 0.835, 0.975, 0.995\}$. The scaled pinball loss (SPL) of series $i$ at level $u$ is the mean pinball loss over the $h = 28$ test days, divided by the mean absolute one-day change of the series over its $n$ training days counted from the first sale:

$$ \mathrm{SPL}_{i,u} = \frac{\frac{1}{h}\sum_{t=n+1}^{n+h} \rho_u\left(y_{i,t} - \hat q_{u,i,t}\right)}{\frac{1}{n-1}\sum_{t=2}^{n} |y_{i,t} - y_{i,t-1}|} . $$

The scaling makes products of different volume comparable, as the MASE does for point forecasts.

The weighted scaled pinball loss (WSPL) averages the SPL over the nine levels and weights the products by their share $w_i$ in the revenue of the last 28 training days. The levels 0.005 and 0.995 lie far in the tails, so the WSPL is sensitive to the shape of the tails of the forecast law, which is where the Poisson and negative binomial laws differ most.

## Gaussian and Student-t outputs on the load {h=621eb8b3}
With the load in MW, the log score of the Gaussian network is 10.05 and that of the Student-$t$ network 7.95; the median of the fitted degrees of freedom of the Student-$t$ output is 11.3. The log score separates the two laws clearly, because it sees the tails: an observation far outside a narrow Gaussian law costs $(y-\mu)^2/2\sigma^2$, while the Student-$t$ law pays only logarithmically.

The CRPS barely separates them: 229 MW against 228 MW, and the Diebold–Mariano test gives $\bar d = +1.1$ MW with $p = 0.75$, so the difference is not separated from noise. Both laws are too narrow out of sample, as Section 5 showed. A heavier-tailed output law changes the score of the large misses, but it cannot repair a scale learned from in-sample residuals.

## Count data: the M5 sales {h=15c16f6b}
The M5 data of Chapter 3 provide the daily unit sales of 823 products of store CA_1 and department FOODS_3 of Walmart. Many days have zero sales and most of the others small counts, so no Gaussian law describes them; a count law is needed.

Two mean forecasts from Chapter 3 serve as centres: the 28-day moving average and the global LightGBM with the Tweedie loss. Around each mean the chapter places a Poisson and a negative binomial law, and evaluates the nine M5 quantiles of each. The benchmark is the empirical quantiles of the last 28 days of each product, a law that needs no model at all.

## Scaled pinball loss of the count forecasts {h=d757ecf3}
The left panel gives the WSPL over the nine levels for each combination of mean and law and for the empirical benchmark, on the 28 test days from 23 May 2016 to 19 June 2016. The right panel decomposes it by level, with the same colours, showing the weighted SPL at each of the nine levels.

The left panel ranks the forecasts. The right panel shows at which levels the ranking arises, in particular whether the differences between the Poisson and negative binomial laws come from the centre or from the extreme levels.

## Interpretation of the scaled pinball loss {h=03f63d94}
The negative binomial law beats the Poisson law around both means: the WSPL is 0.2814 against 0.3259 around the 28-day mean and 0.2961 against 0.3558 around the LightGBM mean. The gain comes from the tails. At level 0.995 the weighted SPL is 0.143 for the Poisson law and 0.035 for the negative binomial law: the Poisson quantile is far too low for products whose sales occasionally jump. 98.7% of the products are overdispersed, with a median estimated size $\hat r = 2.34$, a variance well above the mean.

The better mean does not give the better law. The negative binomial law around the 28-day mean has the lowest WSPL, 0.2814, while the same law around the LightGBM mean has 0.2961. The quantiles of a count law depend on the shape implied by the mean and the size, and a mean that is more accurate on average can still place the law less well at the extreme levels.

## Randomised PIT of the two count laws {h=70950501}
The chart shows the randomised PIT histograms of @CzadoGneitingHeld2009 for the Poisson and negative binomial laws around the global LightGBM (Tweedie) mean, over all products and test days, with 10 bins. The randomisation spreads the probability of each observed count uniformly over the jump of the distribution function, so a correct count law gives a uniform PIT.

The shapes are read as in Section 4: a U-shape means a law that is too narrow, a hump a law that is too wide.

## Interpretation of the randomised PIT {h=800eed83}
The Poisson histogram is U-shaped, with a first bin of 1.92 and a last bin of 1.59. Too many outcomes fall in the extreme tails of the forecast law: the Poisson variance, equal to the mean, is too small for the sales.

The negative binomial histogram is nearly flat, with a first bin of 1.38 and a last bin of 1.10. The coverage of the 95% interval confirms the reading: 89.9% for the Poisson law and 96.9% for the negative binomial law. Allowing the variance to exceed the mean is sufficient to bring the count forecasts close to calibration.

## Recap: distributional outputs and count laws {h=45a81e37}
The output law must match the data: heavy tails call for a Student-$t$ law and overdispersed counts for a negative binomial law. The log score rewards correct tails strongly; the CRPS is less sensitive to them. On the M5 sales the negative binomial law beats the Poisson law around both means, and the gain comes from the extreme levels.

All forecasts so far are marginal, one law for each target. The next section turns to the joint law of the 24 hours of a day, represented by sample paths and scored by multivariate scores.

## @end
A distributional output is a modelling assumption that can be tested with PIT histograms and proper scores. Overdispersion is the rule for product sales, and a law that ignores it misses the extreme quantiles that inventory decisions depend on.

# Sample paths and multivariate scores
The forecasts of the previous sections give a law for each hour separately. Many decisions depend on the whole day, through the total energy or the peak, and these quantities depend on the dependence between the hours. This section draws sample paths from past errors in two ways, scores them with the energy and variogram scores, and shows the consequence for the daily energy.

## Sample paths for functions of the day {h=b5de0c15}
The daily energy is the sum of the 24 hourly loads and the daily peak is their maximum. Their distributions are not determined by the 24 marginal laws: the variance of a sum depends on the covariances between its terms, and the same marginals are compatible with any degree of dependence between the hours.

A sample path is a joint draw of the 24 hours. With $M$ paths, the quantiles of any function of the day, a sum, a maximum or the number of hours above a threshold, are estimated from the $M$ values of the function. From past errors, paths can be drawn in two ways: independent hours, each hour receiving an error drawn from its own past errors, or whole-day paths, the 24 errors of one past day added together to the 24 point forecasts.

## Multivariate proper scores {h=edcd528c}
The energy score of @GneitingRaftery2007 extends the kernel form of the CRPS to vectors,

$$ \mathrm{ES}(F, \mathbf{y}) = E\|\mathbf{X} - \mathbf{y}\| - \tfrac12 E\|\mathbf{X} - \mathbf{X}'\|, $$

where $\mathbf{X}$ and $\mathbf{X}'$ are independent paths from $F$ and $\|\cdot\|$ is the Euclidean norm. It is proper and reduces to the CRPS for a single component.

The variogram score of order $p$ of @ScheuererHamill2015 compares differences between components,

$$ \mathrm{VS}_p(F, \mathbf{y}) = \sum_{i<j} \left(|y_i - y_j|^{p} - E|X_i - X_j|^{p}\right)^2 , $$

with $p = 0.5$ in this chapter. Since it depends only on the differences between hours, a shift of the whole day does not affect it, and it reacts directly to a wrong correlation structure. Both scores are estimated with the $M$ sample paths.

## Sample paths of one forecast day {h=f1fd498c}
The chart shows 30 of the 200 paths drawn for 5 October 2026, from the LightGBM forecast plus past errors. The left panel draws the errors hour by hour, independently; the right panel takes the errors of whole past days. The two panels use the same point forecast and the same pool of past errors.

The two panels differ in the shape of the individual paths, while the bands they cover are similar.

## Interpretation of the sample paths {h=84277e9d}
Independent hours give jagged paths: each hour moves on its own around the forecast, so a path may be high at one hour and low at the next. Whole-day paths are smooth: a past day on which the forecast was too high was too high for most of its hours, and the path keeps that pattern. The errors are strongly dependent; the mean correlation of the errors of adjacent hours is 0.93, and the correlation between the hours 0 and 23 is still 0.62.

The two constructions have the same marginal laws, since each hour draws from the same past errors. The CRPS of each hour is therefore the same in expectation, and no univariate score can distinguish them. The difference lies entirely in the joint law.

## Scores of the sample paths {h=ba0ab9e5}
The chart compares the two constructions over the 681 forecast days with 200 paths per day. The left panels give the energy score and the variogram score, lower being better; the right panel gives the coverage of the 90% interval of the daily energy, the sum of the 24 hours, against the nominal level.

The two scores test the joint law; the coverage of the daily energy shows what that law means for a decision that depends on the whole day.

## Interpretation of the path scores {h=0b56f548}
Both multivariate scores prefer the whole-day paths: the energy score is 1262 MW against 1324 MW, with a Diebold–Mariano statistic of 16.4, and the variogram score is 12.24 against 14.67, with a statistic of 17.8.

The daily energy shows the practical consequence. The 90% interval of the daily sum covers 87.5% of the days for the whole-day paths and 36.0% for the independent hours, with mean widths of 21940 MWh and 6218 MWh. Independent errors partly cancel in a sum, so the independent construction understates the spread of the total; positively correlated errors do not cancel, and the whole-day paths preserve this.

## Recap: sample paths {h=9dce09c9}
Marginal quantiles do not describe a day: sums and peaks need the joint law. Whole-day error paths keep the dependence between the hours, and the energy and variogram scores detect it, while the CRPS of each hour cannot.

The last section returns to the open question raised by the load results, why learned spreads are too narrow, and asks how AI tools fit into research on it.

## @end
A forecast for several horizons is incomplete without their dependence. On the load, drawing whole past days of errors gives a 90% interval of the daily energy with 87.5% coverage, against 36.0% when the hours are drawn independently.

# AI for scientific discovery
The last section takes the open question of the chapter, why spreads learned by flexible models are too narrow out of sample, and describes how an AI assistant can contribute to answering it and what the human must check. A constructed mini-case applies the checks to a claim of calibration.

## Open research question {h=f453286c}
Quantile LightGBM covers 90.5% of the training rows with its 90% interval and 65.8% of the forecast days. Three explanations are candidates: overfitting of a flexible learner to the training noise, a shift in the distribution of the load between the training year and the forecast days, and the mixing of horizons, since the training rows of the pooled model combine targets from 13 to 36 hours ahead.

The explanations predict different remedies, and an answer requires that each be tested with the same backtest, the same 681 forecast days, and the same criteria: coverage and proper scores, with the significance tests of Section 5.

## AI assistants in the research process {h=86f6053d}
An assistant can contribute at each step of the loop. For the literature it can list studies on the calibration of quantile gradient boosting, and every DOI it returns is checked on Crossref. For hypotheses and code it can write a cross-fitted version, in which the quantiles are learned from out-of-fold predictions, and a test that fails if a scoring rule is improper.

For robustness and critique it can propose the settings of LightGBM that shrink the in-sample fit, each of which becomes a variant in the backtest. In the report the numbers come from the code, never from the assistant.

## Checks by the researcher {h=120aa9b3}
The human checks the scoring rule: that it is proper, expressed in the units of the target, and computed on the same quantile grid for every method. A score on a different grid, or an improper score such as coverage alone, can reverse a ranking.

The human also checks the information set, that past errors come only from days fully observed at the issue time, and the evaluation sample: coverage and PIT are computed on forecasts, never on fitted values.

## Exercise: verification of an AI assistant's calibration claim {h=16f5df26}
The mini-case is a constructed example. An assistant reports a 90% coverage of 90.5% for quantile LightGBM and concludes that its intervals are calibrated. The check of the evaluation sample shows that the coverage was computed on the training rows; on the 681 forecast days the coverage is 65.8%.

A second check uses a proper score. The interval score of quantile LightGBM is 2277 MW against 1606 MW for LightGBM with past errors, so the narrower intervals are worse once misses are charged. A claim of calibration needs an out-of-sample PIT or coverage, supported by a proper score.

## Project idea {h=9356b8b0}
A project can calibrate learned quantiles with cross-fitted errors, with the conformal corrections of Chapter 5, or with both, on the load of several European countries from Energy-Charts, and compare them by CRPS, coverage and the Diebold–Mariano test.

A doctoral extension can build a joint model of the 24 hours, with copulas or multivariate outputs, and score it by the energy and variogram scores against the whole-day paths of this chapter. The data are public: the Energy-Charts load and M5.

## Key takeaways {h=49f6b51a}
A probabilistic forecast is a law, and its forms, quantiles, densities and paths, serve different decisions. The pinball loss elicits quantiles, and proper scores rank forecasts honestly, which calibration alone cannot do, as the replication of @GneitingBalabdaouiRaftery2007 shows.

On the load, out-of-sample errors gave calibrated laws and the learned spreads were too narrow. Counts need overdispersed laws, and paths carry the dependence between hours: the 90% interval of the daily energy covers 87.5% of the days with whole-day paths against 36.0% with independent hours.

## @end
The chapter has added a distribution to the point forecasts of Chapters 1 to 3 and a framework to evaluate it: proper scores, calibration and sharpness. The strongest distribution on the load came from the out-of-sample errors of a point model, and Chapter 5 builds on that construction.
