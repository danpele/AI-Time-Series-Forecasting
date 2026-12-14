<!--
Course text of the web version, Chapter 3 (EN). Inserted into the page by latex/build_web_lecture.py.
Format: # section title (introduction), ## slide title {h=hash} (text), @after (text after the live block), ## @end (summary).
Numbered equations: $$ ... $$ {#eq:label}, reference @eq:label. Citations: @Key -> Author (year), [@Key] -> (Author, year).
Current hashes: python3 latex/build_web_lecture.py 3 --hashes
-->

## @intro

@epigraph MonteroMansoHyndman2021
The local approach to this problem considers each time series separately and fits a function or model to each series. The global approach fits a single function to all series.

@text
Chapter 2 ended with a puzzle. Neural networks fitted to one series at a time lost to ARIMA on the 414 hourly series of M4, while a single network trained on the windows of many series came close to it. The difference between the two lies in how the model is estimated: from the few hundred windows of one series, or from all windows of a group of related series. This chapter develops the second route with the learner that has dominated tabular prediction and recent forecasting competitions, gradient-boosted regression trees.

The first half of the chapter turns a forecasting task into a regression table: a target, features that are known at the time the forecast is issued, and a strategy that fixes how many models are trained for the steps of the horizon. On the Romanian hourly load, with the day-ahead protocol of Chapter 1, LightGBM lowers the mean absolute error from 312 MW for the linear MIMO autoregression to 272 MW. The second half asks when one model for many series can match models fitted series by series. It replicates the global autoregressions of @MonteroMansoHyndman2021 on M4 Hourly, runs a global LightGBM on M4 Hourly and on the M5 sales of one Walmart store and department, and explains single forecasts with Shapley values.

@chart aits_ch3_m4_global
OWA (overall weighted average of sMAPE and MASE relative to Naive2) on the 414 hourly series of M4: local statistical methods of Chapter 2, the global network of Chapter 2, a global linear autoregression and global LightGBM models with three choices of scaling.

@goals
- **Write** a forecasting task as a supervised regression, with targets, features and the information set at the issue time.
- **Build** lag, calendar, Fourier and rolling-window features without leakage, and test each family by ablation.
- **Explain** gradient boosting as functional gradient descent, and derive the leaf values and split gain of XGBoost.
- **State** when a global model can match local ones, and replicate the global autoregressions of Montero-Manso and Hyndman on M4 Hourly.
- **Evaluate** and **explain** a global LightGBM on M4 Hourly, M5 sales and the Romanian load, with scaled errors and SHAP values.

@plan
- Forecasting as supervised regression | The table of a forecast, recursive, direct and pooled direct strategies with LightGBM on the load.
- Features for forecasting | Lags indexed by the issue time, calendar and holidays, Fourier terms, rolling means; a feature ablation.
- Target transforms and scaling | Extrapolation by regression trees, differences and logarithms, scaling the series of a global model.
- Gradient boosting with trees | Regression trees, boosting as gradient descent, XGBoost and LightGBM, early stopping, losses.
- Case study: locality and globality | The equivalence and the bounds of Montero-Manso and Hyndman, global and local autoregressions on M4 Hourly.
- Global LightGBM on M5 sales | 823 intermittent products of one store and department, local and global models, WRMSSE.
- Explaining forecasts with SHAP values | Shapley values, TreeSHAP, the decomposition of a holiday forecast of the load.
- AI for scientific discovery | What an AI assistant can contribute to building features, and what the human has to check.

## Today's question {h=57646eb6}
The question of the chapter is when a learned model beats ARIMA. In Chapter 2, networks fitted to each hourly series of M4 separately lost to ARIMA, and one network trained on the windows of all series came close without overtaking it. The comparison suggested that the obstacle was the amount of data available to each model, more than the model class.

The chapter answers in three steps. Forecasting is rewritten as a regression on features; one model is trained for many series; the learner is gradient boosting with trees. The answer is tested on three data sets, the Romanian hourly load, M4 Hourly and M5 sales, and every gain is measured with the backtest, the baselines and the scaled errors of Chapters 1 and 2, so that the numbers of the three chapters can be compared directly.

## Roadmap of the chapter {h=78d70834}
The chapter is built as a chain. Sections 1 to 3 go from a series to a table: the targets and the multi-step strategy, the features that a tree needs because it has no notion of time, and the transforms of the target that let a tree forecast beyond the range of its training data. Section 4 describes the learner, regression trees combined by gradient boosting, with the second-order variants XGBoost and LightGBM.

Sections 5 to 7 concern global models. The case study states the theory of @MonteroMansoHyndman2021 and replicates their global autoregressions on M4 Hourly; Section 6 applies a global LightGBM to 823 intermittent products of the M5 data; Section 7 explains the forecasts of the load model with SHAP values. The last section asks what an AI assistant can contribute to such work and what the human has to check.

## Prerequisites for Today (1/2) {h=36779149}
The load models of this chapter use the day-ahead protocol of Chapter 1 without change. A forecast is issued at 12:00 of day $d-1$ for the 24 hours of day $d$; the last observed hour is 11:00–12:00, so the targets lie 13 to 36 hours after the last observation. The forecasts are evaluated at rolling origins, with a sliding estimation window of 364 days and a refit every 28 days.

Chapter 1 also compared three multi-step strategies with linear autoregressions: recursive, direct and MIMO. The MIMO model, one least-squares regression with 36 outputs, had a mean absolute error of 312 MW and is the linear reference of this chapter. The error measures are those of Chapters 1 and 2: MAE, the scaled measures MASE and RMSSE, and on M4 the sMAPE and the OWA.

## Prerequisites for Today (2/2) {h=aab4aaa2}
M4 Hourly, used in Chapter 2, consists of 414 series with a horizon of 48 hours and a seasonal period of 24; the local benchmarks ETS, ARIMA, Theta and the equal-weight combination Comb were fitted to each series. Chapter 2 also introduced the distinction on which this chapter rests: a local model has its own parameters for each series, a global model one set of parameters estimated from the windows of all series.

From regression the chapter assumes least squares, regularisation and the bias–variance trade-off, together with the division of the data into training, validation and test samples. In a time series context the three samples are blocks in time order, as in the backtests of Chapter 1.

## Learning outcomes {h=bb5b5dd3}
The first two outcomes concern the table. A reader should be able to write a forecasting task as a regression, with targets, features and the information set at the issue time, and to build lags, calendar variables, Fourier terms and rolling statistics that use only information available at that time.

The other outcomes concern the learner and global models: to explain gradient boosting with trees as functional gradient descent and the second-order variants XGBoost and LightGBM; to state when a global model can match local ones and replicate the global autoregressions of @MonteroMansoHyndman2021; and to evaluate and explain a global LightGBM on M4 Hourly, M5 sales and the Romanian load, using SHAP values for the explanation.

## Data used in this chapter {h=1d47a8af}
The Romanian hourly electricity load from 1 January 2023, from Energy-Charts (Fraunhofer ISE) and the ENTSO-E transparency data, is the series of Chapter 1; here it carries the strategies, the features, the boosting examples and the SHAP values. M4 Hourly, 414 series with 48 test hours each from the official competition data, is the data set of the case study.

Two further series serve specific purposes. The M5 sales of store CA_1 and department FOODS_3, 823 products with daily sales from the Walmart data of the M5 competition, test a global LightGBM on many short and intermittent series. The monthly US consumer price index (CPIAUCSL) from FRED-MD of the St. Louis Fed shows what a tree does with a trending target. All sources are public and need no account or key.

## Reading and tools {h=397e2ebd}
@MonteroMansoHyndman2021 is the reference on locality and globality, @JanuschowskiEtAl2022 review forecasting with trees, and @MakridakisSpiliotisAssimakopoulos2022 report the results of M5. Gradient boosting goes back to @Friedman2001; XGBoost is described by @ChenGuestrin2016 and LightGBM by @KeEtAl2017. Chapter 10 of @HastieTibshiraniFriedman2009 and the tutorial of @NatekinKnoll2013 give the statistical background.

The code of the chapter is in the Quantlets folder Ch_03. It uses the Python package LightGBM, and the lecture notebook runs the same computations in Google Colab.

# Forecasting as supervised regression
A machine-learning method does not forecast a series; it predicts a target from a row of features. The first section writes a forecast as such a prediction, fixes what the row may contain at the time the forecast is issued, and compares three ways of covering the 24 hours of the next day with LightGBM on the Romanian load.

## Motivation and scope of the reduction to regression {h=64b5c927}
Machine-learning methods need a table. Each row is a forecast situation, the columns are features known at the time the forecast is issued, and the target is the value to be forecast. Turning a series into such a table is the first modelling decision, and it already fixes the multi-step strategy: which targets are predicted, which features each row contains and how many models are trained.

The section compares three strategies with LightGBM on the Romanian load: recursive, direct and pooled direct. The protocol is the one used for the linear models of Chapter 1, so the error of the linear MIMO model, 312 MW, is a direct reference.

## LightGBM strategies for the day-ahead load {h=6419325d}
The chart plots the mean absolute error by hour of the forecast day for three LightGBM strategies and the weekly seasonal naive forecast, over 681 forecast days from 1 January 2025 to 12 November 2026. Each forecast is issued at 12:00 of the previous day, and the models are refitted every 28 days on a sliding window of 364 days. The dashed line is the linear MIMO autoregression of Chapter 1, averaged over the hours.

All four curves have the same shape: small errors at night, a peak around midday and a second rise in the evening. The vertical distance between the curves is the gain of a strategy at a given hour, and the dashed line shows at which hours a LightGBM strategy is below the linear model.

## Interpretation of the LightGBM strategies {h=69cfefb9}
Every LightGBM strategy beats the linear models. Averaged over the hours, the mean absolute error is 272 MW for the recursive strategy, 287 MW for the pooled direct one and 295 MW for the direct one, against 312 MW for the linear MIMO and 414 MW for the weekly seasonal naive forecast. The recursive model is the most accurate, 12.8% below the linear MIMO. Its calendar features describe the target hour of each step, so every step of the recursion is anchored by the hour, the weekday and the holiday indicator.

The errors depend strongly on the hour. The recursive model has a mean absolute error of 119 MW at 0:00 and of 490 MW at 12:00. The midday load seen by the grid falls when rooftop solar output is high, and the model sees neither the weather nor the solar generation, so the midday hours carry most of the error. The pooled direct model beats the direct one at 17 of the 24 hours: one model trained on all hours has more rows than 24 models trained on one hour each.

## Supervised regression for a forecast {h=f48eabbc}
Let $e$ be the issue time, the index of the last observation. The information set $\mathcal{I}_e$ contains the observations $y_1, \dots, y_e$ and calendar data, which are known for any date. A forecast of the target $y_{e+k}$, $k$ steps after the last observation, is written as

$$ \hat y_{e+k} = f(\mathbf{x}_{e,k}), \qquad \mathbf{x}_{e,k} = \phi(\mathcal{I}_e, e+k), $$ {#eq:fmap}

where the feature map $\phi$ uses only $\mathcal{I}_e$ and the target time, and $f$ is the learner.

The learner is chosen by empirical risk minimisation over past issues,

$$ \hat f = \arg\min_{f \in \mathcal{F}} \sum_{e \in \mathcal{E}} \ell\big(y_{e+k}, f(\mathbf{x}_{e,k})\big), $$

with $\ell$ a loss, $\mathcal{F}$ the model class and $\mathcal{E}$ the set of training issues. Leakage, in this notation, is a feature map that uses anything outside $\mathcal{I}_e$; the restriction applies to every feature, whatever learner is used.

## Worked example: rows of the load table {h=02c4f5d8}
Take a forecast issued on day $d-1$ at 12:00. The last observation $e$ is the hour 11:00–12:00 of day $d-1$, and the target is the hour 18:00 of day $d$, which lies $k = 31$ hours after $e$. The row contains the last 24 observed hours $y_e, \dots, y_{e-23}$, the load at the target hour two days and a week before, $y_{T-48}$ and $y_{T-168}$ with $T = e + k$, and the hour, weekday and holiday indicator of the target.

The load a day before the target, $y_{T-24}$, is not in the row. It is the hour 18:00 of day $d-1$, six hours after the issue time, and is therefore unknown when the forecast is made. A model that uses it reports an error that cannot be achieved in operation, the leakage discussed in Chapter 1.

## Recursive strategy with a learner {h=73a980c1}
The recursive strategy trains one one-step model,

$$ \hat y_{t+1} = f\big(y_t, \dots, y_{t-23},\, y_{t+1-48},\, y_{t+1-168},\, \mathbf{c}_{t+1}\big), $$

where $\mathbf{c}_{t+1}$ is the calendar of the target hour, and iterates it 36 times from $e$. At each step the forecast replaces the unknown lag, so errors of early steps enter the inputs of later steps.

The model is trained on every hour of the window, about $364 \times 24$ rows, the largest training set of the three strategies. Error feedback is its cost; its benefit is that each row is a one-step problem with many examples.

## Direct and pooled direct strategies {h=409961bd}
The direct strategy fits one model for each step,

$$ \hat y_{e+k} = f_k(\mathbf{x}_{e,k}), \qquad k = 13, \dots, 36, $$

that is 24 models, each trained on one row per day, 364 rows. No forecast is fed back, but each model sees only a small sample.

The pooled direct strategy fits one model with the step as a feature, $\hat y_{e+k} = f(\mathbf{x}_{e,k}, k)$, on $364 \times 24$ rows; with a fixed issue time the hour of the target identifies $k$. A MIMO model with trees would need multi-output trees; LightGBM fits one output per model, and multi-output trees exist but are rarely used, so MIMO remains the linear model of Chapter 1.

## Trade-offs between the strategies {h=cf325f1e}
The table summarises the strategies by the number of models, the number of rows per model and error feedback. The recursive model is one model on about $364 \times 24$ rows with feedback; the direct strategy has 24 models of 364 rows each without feedback; the pooled direct strategy is one model on $364 \times 24$ rows without feedback; the linear MIMO of Chapter 1 is one model on 364 rows.

A direct tree is fitted on 364 targets, which is little for a model with 31 leaves per tree and hundreds of trees. Pooling shares the structure across hours: a tree can split on the hour where the hours differ and ignore it where they behave alike. @BenTaiebEtAl2012 compared the strategies on the NN5 competition and found no general winner, so the choice is made by the backtest, as in Chapter 1.

## Gradient boosting for electricity load {h=d6889c7a}
Gradient boosting has a history in load forecasting. The load track of the Global Energy Forecasting Competition 2012 (GEFCom2012), a public Kaggle competition described by @HongPinsonFan2014, asked for the hourly load of 20 zones of a US utility. @BenTaiebHyndman2014 obtained one of the winning entries with one boosted model per hour of the day, built by component-wise boosting of additive models with temperature and calendar effects.

The models of this chapter replace the additive models by trees and use no weather data. Temperature could enter the load models only through the weather forecast archived at each issue time, since its realised values are unknown when the forecast is made.

## Question for the room {h=cdcdcb52}
The recursive model feeds its own forecasts back into its inputs, so its errors can accumulate over the 36 steps. The question is why it is nevertheless the most accurate of the three LightGBM strategies on the load.

## Answer {h=68a6b480}
Most of its inputs are observed. The lags of the last 24 hours become forecasts only for the later steps, and the week-earlier lag $y_{T-168}$ is always observed, because 168 hours exceed the largest step of 36. The error feedback therefore affects only part of the inputs.

The model also sees the most training rows, every hour of the year instead of one row per day, and its calendar features describe each target hour. The hour, the weekday and the holiday indicator anchor every step of the recursion, which limits the drift that feedback could cause.

## Recap: forecasting as regression {h=d0c35360}
A forecast is a regression on features available at the issue time $e$, and the strategy fixes the targets, the rows and the number of models. On the Romanian load all three LightGBM strategies beat the linear models; the recursive one has a mean absolute error of 272 MW against 312 MW for the linear MIMO.

The learner sees only the columns of its table. The next section asks which features to give it.

## @end
Writing a forecast as a regression makes the information set explicit: every column must be computable at the issue time. Within that constraint the strategy is an empirical choice, and on the load the recursive LightGBM model is the most accurate.

# Features for forecasting
A tree has no notion of time, order or seasonality; it knows only the columns of its table. This section describes four families of features, lags, calendar and holidays, Fourier terms and rolling statistics, and measures the contribution of each by adding them one at a time to the pooled direct model.

## Motivation and scope of feature engineering {h=1245fbdf}
A tree sees only its features. A linear autoregression is defined by its lags, and a seasonal ARIMA by its seasonal period; a tree has neither unless they are supplied as columns. Feature engineering is therefore where knowledge of the series enters a machine-learning forecast.

The section considers four families: lags of the target, calendar variables and public holidays, Fourier terms of the annual cycle and rolling statistics. It adds them in turn to the pooled direct model on the load and measures the error of each version with the same backtest.

## Feature ablation of the pooled LightGBM {h=516cace1}
The chart shows the mean absolute error of the pooled direct model in MW, separately for ordinary days and for public holidays; 29 of the target days are public holidays. Each pair of bars adds one family of features to the model on its left: lags only, then calendar, holidays, Fourier terms and rolling means.

The two groups of days answer different questions. The ordinary days show the general effect of a family; the holidays show whether the model can recognise days whose load departs from the usual weekly pattern.

## Interpretation of the feature ablation {h=0bcd2476}
The calendar features give the largest gain: the mean absolute error over all days falls from 366 MW with lags only to 296 MW. The holiday indicators then repair the holidays. On the 29 holiday target days the error falls from 563 MW to 362 MW, and over all days the error becomes 277 MW, the lowest of the ablation.

Fourier terms and rolling means do not help: with them the error over all days is 287 MW, and 287 MW again after the rolling means. With a training window of one year, the annual cycle is seen only once, and the Fourier terms let the trees isolate weeks of the training year instead of describing a cycle. A feature is a hypothesis about the series, and it is kept only if the backtest error falls; the model with all features, the one used in the rest of the chapter, has 287 MW.

## Lag features and the issue time {h=6f9b09fd}
Lag $j$ of the target $T$ is $\text{lag}_j(T) = y_{T-j}$, and it is known at the issue time $e$ if and only if $T - j \le e$. For the day-ahead load, $T - e$ ranges from 13 to 36, so whether a lag is admissible depends on the target hour.

The lag $y_{T-24}$ is known only for $T - e \le 24$, which are the hours 0 to 11 of the forecast day; for the afternoon and evening hours it lies after the issue time. The lags $y_{T-48}$ and $y_{T-168}$ are known for every hour. The general rule is to index every feature by the issue time $e$ and never by the target; a feature defined relative to the target must be checked against $e$ for each step of the horizon.

## Calendar features and public holidays {h=f9a07987}
Calendar features are known in advance for any target: the hour of the day, the weekday, the month and the day of the year. Public holidays are known too, both the fixed dates and the movable Orthodox Easter and Pentecost of the Romanian calendar.

The encoding depends on the learner. Integer codes are enough for trees, which split them into groups; linear models need one-hot indicators; LightGBM can also treat a variable as categorical and split it into groups of levels directly. Two holiday features are used here: the holiday indicator of the target day, and the indicator of the day a week earlier, which tells the model when the lag $y_{T-168}$ comes from a holiday and is therefore a poor guide to an ordinary day.

## Fourier terms of the annual cycle {h=5110fc8c}
A smooth annual cycle can be written with $K$ pairs of sines and cosines [@HyndmanAthanasopoulos2021]:

$$ s_t = \sum_{k=1}^{K} \left[a_k \sin\!\left(\frac{2\pi k\, \tau_t}{365.25}\right) + b_k \cos\!\left(\frac{2\pi k\, \tau_t}{365.25}\right)\right], $$ {#eq:fourier}

where $\tau_t$ is the day of the year of time $t$ and $a_k$, $b_k$ are coefficients estimated by least squares.

The number of pairs sets the smoothness: $K = 1$ is one wave per year, larger $K$ allows sharper seasonal shapes at the cost of more parameters. Fourier terms handle any period, including periods that are not integers such as 365.25 days, which a seasonal dummy for each day of the year cannot do.

## Annual Fourier terms fitted to the daily mean load {h=2a902838}
The chart shows the daily mean load of 2023 and 2024, 731 days, with least-squares fits of @eq:fourier for $K = 1, 2$ and 4 pairs. The fits show the winter maximum and a lower level in spring and autumn; the daily series around them moves with the weekdays and the holidays.

## Interpretation of the Fourier fits {h=1ba066f6}
The annual cycle explains a small share of the variation of the daily mean load: the coefficient of determination $R^2$ is 0.23 for $K = 1$, 0.32 for $K = 2$ and 0.38 for $K = 4$. The weekly cycle and the holidays dominate; the daily mean moves more within a week than over the year.

For a linear model the Fourier terms are a smooth seasonal component. For a tree they are coded dates: splits on the sine and cosine columns isolate intervals of the year, and with one year of training data each interval contains a single occurrence. The splits then fit the noise of that year, which explains why the terms did not lower the backtest error of the ablation.

## Rolling-window features {h=415c3824}
A rolling mean at the issue time is

$$ \bar y_e^{(w)} = \frac{1}{w} \sum_{i=0}^{w-1} y_{e-i}, $$

with $w = 24$ for the level of the last day and $w = 168$ for the level of the last week. The window ends at $e$, so the feature is admissible for every target.

A window that ends at the target $T$ would use future values, and so would a centred window; both are forms of the leakage of Chapter 1. Other statistics of the same window are common: the standard deviation, the minimum and maximum, exponentially weighted means. The M5 models of Section 6 use rolling means of lagged values, windows that end 28 days before the target.

## Known and observed covariates {h=03254f74}
Covariates fall into two groups. Some are known in advance: the calendar, the holidays, the prices set by a retailer and its promotions. Others are observed only up to the issue time: the temperature, the generation of the power system, the prices on other markets. In the future they exist only as forecasts.

Using the realised values of an observed covariate in a backtest is leakage, because at the issue time only a forecast of the covariate was available. A valid backtest uses the forecast archived at each issue time, which is why weather forecasts are archived for this purpose. The load models of this chapter use no weather data.

## Question for the room #2 {h=ef407977}
Adding the Fourier terms raised the mean absolute error of the pooled model from 277 MW to 287 MW. The question is what would change if the training window contained ten years of data instead of one.

## Answer #2 {h=a624596f}
With ten years the annual cycle would be seen ten times. A split on the Fourier terms would then average the load of the same weeks over ten years, and the noise of a single year would largely cancel.

A window of 364 days cannot learn an annual pattern, because each date of the year appears only once in training. The result of the ablation is a statement about this window length; it does not show that annual terms are useless for the load.

## Recap: features for forecasting {h=361279f6}
Features encode what the tree cannot see: time, order and seasonality. Every feature is indexed by the issue time, so that the table contains only information available when the forecast is made.

On the load, the calendar and the holidays gave the gains, from 366 MW with lags only to 277 MW. The next section turns to the target itself.

## @end
The ablation treats each family of features as a hypothesis tested by the backtest. Calendar and holiday information pass the test on the load; annual Fourier terms do not, with one year of training data.

# Target transforms and scaling
A tree predicts averages of training targets, so it cannot forecast outside their range. This section shows the consequence on a trending series, the US consumer price index, and the two remedies: modelling growth rates instead of levels, and dividing each series of a global model by its own scale.

## Motivation and scope of target transforms {h=88a5939b}
A regression tree predicts averages of training targets, so its forecasts stay within the range of the targets it was trained on. A trend moves the target out of that range: prices, the sales of a growing product, the load after a structural change.

The section treats two transforms. Differences and logarithms make the target a growth rate, which stays in a stable range when the level trends. Per-series scaling makes the targets of different series comparable, which a global model needs.

## LightGBM on the level and on the log differences of the CPI {h=49bfbad0}
The chart shows the monthly US consumer price index with two LightGBM forecasts. Both models are trained up to December 2016 and forecast the next 36 months recursively, with the last 12 values of the modelled series as inputs. One model is trained on the level of the index, the other on its log differences, the monthly inflation rate; the second forecast is integrated back to the level.

The dashed horizontal line marks the largest value of the index in the training sample. A forecast that cannot exceed this line cannot follow a rising price level.

## Interpretation of the extrapolation {h=322cbfb4}
The tree on the level forecasts a flat line at 239.1, below the largest training value of 242.6, while the index reached 258.6 in December 2019. The tree on the log differences follows the trend: its last forecast is 261.8. Over the 36 months, the mean absolute error is 1.85 index points for the model on log differences against 11.48 for the model on the level.

The transform carries the extrapolation. The tree forecasts monthly inflation, a quantity that stays in a stable range, and the integration step turns stable growth rates into a rising level. The learner is the same in both cases; only the target differs.

## Extrapolation by regression trees {h=b943a45a}
A regression tree is piecewise constant:

$$ f(\mathbf{x}) = \sum_{j=1}^{J} w_j\, \mathbf{1}\{\mathbf{x} \in R_j\}, $$ {#eq:tree}

where $R_1, \dots, R_J$ are disjoint regions of the feature space, the $J$ leaves, and under squared loss $w_j$ is the mean of the training targets in $R_j$. Every forecast of a single tree therefore lies between the smallest and the largest training target, $\min_i y_i \le f(\mathbf{x}) \le \max_i y_i$.

A boosted sum of trees is not bound exactly by this range, but with shrinkage it stays close to it, as the CPI forecast shows. A linear model extrapolates the relation between features and target beyond the training data, which helps when the relation continues and hurts when it does not.

## Differencing and log transforms {h=cf62e493}
The remedy is to model the change and integrate it:

$$ z_t = \log y_t - \log y_{t-1}, \qquad \hat y_{e+k} = y_e \exp\Big(\sum_{j=1}^{k} \hat z_{e+j}\Big), $$

where $z_t$ is the log difference, approximately the growth rate. The Box–Cox family [@BoxCox1964] generalises the logarithm:

$$ y_t^{(\lambda)} = \begin{cases} (y_t^{\lambda} - 1)/\lambda, & \lambda \neq 0, \\ \log y_t, & \lambda = 0, \end{cases} $$

with $\lambda$ a transformation parameter that is estimated or chosen.

A forecast back-transformed from the log scale is a median of the original variable. If the forecast on the log scale is the conditional mean of a symmetric distribution, the exponential of it is the median, and the mean requires a correction that depends on the variance on the log scale.

## Scaling the series of a global model {h=47ad8087}
A global model shares one function across series of very different size. Each series is divided by a scale and the forecast multiplied back,

$$ \tilde y_{i,t} = y_{i,t} / s_i, \qquad \hat y_{i,t} = s_i\, \hat{\tilde y}_{i,t}, $$ {#eq:scale}

where $s_i$ is the scale of series $i$, computed from data known at the issue time.

Two scales are common. The MASE scale, the in-sample mean absolute error of the seasonal naive forecast, is the one of @MonteroMansoHyndman2021; the window mean, the mean of the inputs of each window, was used by the global network of Chapter 2. Without scaling, the large series dominate the squared loss, and trees split on the level of the series instead of its shape. Section 5 measures the effect on M4 Hourly.

## Recap: target transforms and scaling {h=7749c71c}
Trees forecast within the range of their training targets. Modelling growth rates restores the ability to extrapolate: on the CPI the mean absolute error falls from 11.48 to 1.85 index points.

Global models need a scale for each series. The next section describes the learner itself, gradient boosting.

## @end
A tree is a good learner for a stationary target and a poor one for a trending level. The target transform and the scale are part of the model specification, chosen before the learner.

# Gradient boosting with trees
Gradient-boosted trees are the method behind most winning models on tabular data, including the M5 competition. This section writes a regression tree, describes boosting as gradient descent in a space of functions, derives the leaf values and split gains of XGBoost, and shows how the number of trees is chosen on time-ordered validation data.

## Motivation and scope of gradient boosting {h=03fd6851}
Gradient boosting is the method behind most winning tabular models. It won M5 [@MakridakisSpiliotisAssimakopoulos2022] and many Kaggle forecasting competitions [@BojerMeldgaard2021]; @GrinsztajnOyallonVaroquaux2022 found tree-based models ahead of deep networks on medium-sized tabular benchmarks, and @ElsayedEtAl2021 found windowed gradient boosting competitive with deep forecasting networks.

A boosted model is a sum of small trees, each fitted to the errors left by the previous ones. The section covers regression trees and boosting as gradient descent, the second-order versions XGBoost and LightGBM, the hyperparameters of the chapter and early stopping.

## Gradient boosting of the weekly load profile {h=65d7b70d}
The chart uses a single feature, the hour of the week, and the hours of 2024 as training data. The blue line is the mean load by hour of the week. The step functions are the fits of a boosted model after 1, 10 and 200 rounds, with learning rate 0.1 and trees of 8 leaves.

The example is small enough to see what each round does. A tree with 8 leaves can only cut the week into 8 intervals, and the learning rate shrinks each tree to a tenth of its fitted values, so the profile emerges only through the accumulation of many trees.

## Interpretation of the boosting rounds {h=9c5f1344}
After one round the fit is one small tree, shrunk by the learning rate, and its mean distance to the profile is 602 MW. The starting value is the mean load of 2024, 6.18 GW, and the first tree moves it only a tenth of the way towards the leaf means.

After 10 rounds the fit separates day and night and weekdays from the weekend, at a mean distance of 404 MW from the profile. After 200 rounds it reproduces the profile step by step, at 20 MW. Each round adds a tree fitted to the remaining error, which is the residual in the case of squared loss.

## Regression trees {h=43f4b9f2}
A regression tree is grown by recursive binary splits [@HastieTibshiraniFriedman2009]. A split on feature $j$ at threshold $s$ divides the data into $\{x_j < s\}$ and $\{x_j \ge s\}$, and each final region, a leaf, predicts a constant. Under squared loss the best split solves

$$ \min_{j,\, s} \Big[\sum_{x_{ij} < s} (y_i - \bar y_L)^2 + \sum_{x_{ij} \ge s} (y_i - \bar y_R)^2\Big], $$

with $\bar y_L$ and $\bar y_R$ the means of the targets to the left and right of the threshold.

Trees have useful properties for features of mixed kind. A split depends only on the order of the feature values, so a tree is invariant to monotone transforms of each feature; successive splits on different features model interactions without specifying them. A single deep tree, however, has high variance; it is averaged in random forests [@Breiman2001] or combined sequentially in boosting.

## Gradient boosting as gradient descent {h=a144804b}
Gradient boosting [@Friedman2001] builds an additive model of $M$ trees,

$$ F_M(\mathbf{x}) = F_0 + \eta \sum_{m=1}^{M} h_m(\mathbf{x}), $$ {#eq:boost}

where $F_0$ is a constant, $h_m$ is tree $m$ and $\eta$ the learning rate. In round $m$ the pseudo-residuals

$$ r_{im} = -\left.\frac{\partial \ell(y_i, F)}{\partial F}\right|_{F = F_{m-1}(\mathbf{x}_i)} $$

are computed, and the tree $h_m$ is fitted to them. For squared loss $\ell = \tfrac12(y - F)^2$ the pseudo-residual is the ordinary residual $y_i - F_{m-1}(\mathbf{x}_i)$.

The procedure is gradient descent in a space of functions. The vector of pseudo-residuals is the negative gradient of the loss with respect to the values of $F$ at the training points; the tree approximates this direction by a function defined everywhere, and the learning rate is the step size. A small $\eta$ makes each step short and requires more trees.

## Worked example: one boosting step {h=90d29c48}
Take six points with $x = 1, \dots, 6$ and $y = 3, 4, 5, 9, 10, 11$. Under squared loss the initial constant is the mean, $F_0 = 7$, and the residuals are $r = -4, -3, -2, 2, 3, 4$. Among the stumps on $x$, the best split is $x < 3.5$, with leaf means $-3$ and $3$; it reduces the sum of squared residuals from 58 to 4.

With learning rate $\eta = 0.5$ the update is $F_1 = 7 + 0.5 \times (\pm 3)$, which gives 5.5 for the first three points and 8.5 for the last three. The mean squared error falls from 9.67 to 2.92. The shrinkage leaves half of the fitted correction for later rounds; a second stump on the new residuals would continue from there.

## Second-order boosting (XGBoost) {h=e9d5bb87}
XGBoost [@ChenGuestrin2016] chooses tree $m$ by a second-order approximation of the loss with a penalty on the tree:

$$ \mathcal{L}^{(m)} = \sum_i \big[g_i\, h_m(\mathbf{x}_i) + \tfrac12 H_i\, h_m(\mathbf{x}_i)^2\big] + \gamma J + \tfrac{\lambda}{2} \sum_{j=1}^{J} w_j^2, $$ {#eq:xgb}

where $g_i$ and $H_i$ are the first and second derivatives of the loss at $F_{m-1}(\mathbf{x}_i)$, $\gamma$ is a cost per leaf and $\lambda$ a ridge penalty on the leaf values $w_j$.

For a fixed tree the objective is a sum of quadratics in the leaf values, minimised by $w_j^{*} = -G_j/(H_j + \lambda)$, with $G_j$ and $H_j$ the sums of $g_i$ and $H_i$ over the points in leaf $j$. Substituting back gives the gain of a split into a left and a right leaf,

$$ \text{Gain} = \frac12\left[\frac{G_L^2}{H_L + \lambda} + \frac{G_R^2}{H_R + \lambda} - \frac{(G_L + G_R)^2}{H_L + H_R + \lambda}\right] - \gamma, $$

the reduction of the objective; a split is made only if its gain is positive.

## Worked example: leaf values and gain {h=bba194f1}
The same six points with the loss $\tfrac12 (y - F)^2$ give $g_i = F_0 - y_i$ and $H_i = 1$; take $\lambda = 1$ and $\gamma = 0$. For the split $x < 3.5$ the left leaf has $G_L = 9$ and $H_L = 3$, the right leaf $G_R = -9$ and $H_R = 3$.

The optimal leaf values are $w_L^{*} = -9/(3 + 1) = -2.25$ and $w_R^{*} = 2.25$, shrunk towards zero relative to the leaf means $\mp 3$ of the plain residual fit; the ridge penalty acts like one additional point with residual zero in each leaf. The gain of the split is $\tfrac12 [81/4 + 81/4 - 0] = 20.25$; the last term is zero because the gradients of the two leaves sum to zero.

## LightGBM {h=53155ba2}
LightGBM [@KeEtAl2017] uses the objective of XGBoost and speeds up training. Each feature is binned into at most 255 values, so that split search runs over histograms instead of sorted values, and trees are grown leaf-wise: at each step the leaf with the largest gain is split, which gives deep, unbalanced trees for a given number of leaves.

Two sampling devices reduce the work further. Gradient-based one-side sampling (GOSS) keeps the rows with large gradients and samples those with small ones; exclusive feature bundling (EFB) merges features that are rarely non-zero at the same time. For forecasting, LightGBM handles categorical features and missing values natively and offers squared, absolute, Tweedie, Poisson and quantile losses.

## Hyperparameters of the chapter {h=db4607e1}
All load models use the same settings: learning rate $\eta = 0.05$, 500 trees, 31 leaves per tree, at least 20 rows per leaf, and a subsample of 0.8 of the rows and of the features for each tree. The learning rate and the number of trees act together, as the next chart shows; the number of leaves sets the size of each tree and the depth of the interactions it can represent.

Row and feature subsampling make the boosting stochastic, which reduces the correlation between successive trees and the variance of the ensemble. The values are the same for every load model and were not tuned on the test period, so the differences between strategies and feature sets are not the result of tuning.

## Validation error against the number of trees {h=a94ae10e}
The chart shows the mean absolute error of the pooled direct model against the number of trees, on a logarithmic axis, for learning rates 0.3, 0.05 and 0.01. The model is trained on the 364 days before 1 January 2025 and validated on the forecasts from 1 January to 1 April 2025; solid lines are validation errors, dotted lines training errors, and the dots mark the minimum of each validation curve.

## Interpretation of the validation curves {h=6bac2b08}
A smaller learning rate needs more trees. With rate 0.3 the validation error reaches its minimum of 326 MW after 414 trees; with rate 0.05 the minimum, 325 MW, is reached after 1,993 trees; with rate 0.01 the error is still falling at 2,000 trees, where it is 320 MW.

The training error goes towards zero: with rate 0.3 it is 4 MW after 2,000 trees. The validation error, by contrast, stays nearly flat after its minimum. Shrinkage and subsampling slow the overfit, so that many trees beyond the optimum cost little here, but the number of trees is still a parameter to be chosen on validation data.

## Early stopping with time-ordered validation {h=8574c0b9}
Early stopping chooses the number of trees

$$ \hat M = \arg\min_{M} \sum_{t \in \mathcal{V}} \ell\big(y_t, F_M(\mathbf{x}_t)\big), $$

where $\mathcal{V}$ is a set of validation targets that lie after the training targets. Training stops when the validation loss has not fallen for a given number of rounds.

The validation block must follow the training block in time. A random split leaks information, because the lags of a validation row overlap with the targets of neighbouring training rows [@HewamalageAckermannBergmeir2023]; a gap between the blocks, as in Chapter 1, removes the overlap. Inside a backtest the validation block lies before each forecast origin, and the test period is never used to choose $M$.

## Losses for forecasting {h=2955d91a}
The loss determines what the model estimates. Squared loss leads to the conditional mean, absolute loss to the conditional median. For sales, which are counts with many zeros, the Tweedie loss [@JORgensen1987] with power $1 < p < 2$ is common:

$$ \ell(y, \mu) = -\frac{y\, \mu^{1-p}}{1-p} + \frac{\mu^{2-p}}{2-p}, $$

where $\mu = \exp F(\mathbf{x})$ is the mean of the sales. It is the negative log-likelihood, up to terms that do not depend on $\mu$, of a compound Poisson–gamma distribution, which has a mass at zero and a continuous part on the positive values. Quantile losses, which give forecasts of quantiles, are the subject of Chapter 4.

## Recap: gradient boosting {h=e56d6d65}
A boosted model is a sum of shrunk trees, and each tree is fitted to the negative gradient of the loss at the current fit. XGBoost and LightGBM add a second-order approximation of the loss and regularised leaf values.

The number of trees and the learning rate are chosen together on time-ordered validation data. The next section uses such models, and linear ones, for many series at once.

## @end
Gradient boosting fits trees to loss gradients, one round at a time; its regularisation is in the learning rate, the size of the trees, the penalties on the leaves and the subsampling. Its hyperparameters are fixed in advance or chosen on validation blocks that precede the test period.

# Case study: locality and globality
@MonteroMansoHyndman2021 ask when one model for a group of series can be as accurate as models fitted series by series. The case study states their two propositions, an equivalence and a generalisation bound, and replicates their main experiment, global linear autoregressions of growing order, on the 414 hourly series of M4. It then adds a global LightGBM.

## Motivation and scope of the case study {h=452d7ff1}
@MonteroMansoHyndman2021 study the question of the chapter in its general form: when is one model for a group of series as accurate as local models? Their answer has a theoretical part, an equivalence between local and global methods and generalisation bounds, and an empirical part, global linear autoregressions of growing order fitted to all series of a data set at once.

The replication uses the 414 hourly series of M4 from Chapter 2 and compares the global autoregressions with the same autoregressions fitted to each series and with the local benchmarks ETS, ARIMA and Theta.

## Local and global models {h=bfe21377}
A local model has one function for each series $i$,

$$ \hat y_{i,t+1} = f_i(y_{i,t}, \dots, y_{i,t-L+1}), \qquad i = 1, \dots, N, $$

where $N$ is the number of series and $L$ the number of lags. A global model has one function for all series,

$$ \hat y_{i,t+1} = f(y_{i,t}, \dots, y_{i,t-L+1}), $$ {#eq:global}

trained on the stacked windows of all series.

The global model learns across series: a pattern estimated on the windows of one series is applied to the others. The cost is that the model cannot use the identity of the series unless it is given as a feature; it must recognise the series from its recent values.

## Equivalence of local and global methods {h=4f44b4e1}
Proposition 1 of @MonteroMansoHyndman2021 states that for every local method there is a global one that produces the same forecasts, and for every global method a local one. A global method is therefore not more restrictive than a local one, whatever the similarity of the series.

The global model pays with memory. To reproduce the forecasts of different local models it must recognise each series from its recent values, which requires longer input windows than any of the local models uses. The consequence is that globality costs no accuracy in principle; whether a global model is as accurate in practice depends on how well it can be estimated from the data.

## Complexity and generalisation {h=645039e8}
Proposition 2 of @MonteroMansoHyndman2021 bounds the out-of-sample error for losses in $[0, 1]$. With probability at least $1 - \delta$,

$$ E_{\text{out}} \le E_{\text{in}} + \sqrt{\frac{\log |\mathcal{H}| + \log(2/\delta)}{2NK}}, $$ {#eq:bound}

where $E_{\text{in}}$ and $E_{\text{out}}$ are the in-sample and out-of-sample errors, $\mathcal{H}$ is a finite set of candidate models and $NK$ the number of observations of $N$ series of length $K$.

For a set of local methods the candidate set is a product, $|\mathcal{H}| = \prod_i |\mathcal{H}_i|$, so its logarithm grows with the number of series; for a global method the set $\mathcal{J}$ does not depend on $N$. The penalty term of a global model therefore shrinks as series are added, and a richer global model can be afforded on a large group.

## Specification of the replication {h=39c76a50}
The replication follows the paper. The data are the 414 hourly series of M4 with 700 or 960 training hours and 48 test hours. Each series is divided by its MASE scale before pooling, and a linear autoregression of order $L$ is fitted by least squares on the stacked lag matrices of all series, for orders from 1 to 672, below the length 700 of the shortest series.

Forecasts are made one step ahead with the observed lags and 48 steps ahead by recursion, and evaluated by the MASE with the seasonal naive scale and $m = 24$. The local comparison fits the same autoregression to each series and uses ETS, ARIMA and Theta from Chapter 2. As in the paper, the model has no seasonal period and no tuning.

## Global and local autoregressions on M4 Hourly {h=26697cfc}
The chart plots the MASE against the order $L$ on a logarithmic axis. The left panel shows one-step forecasts of the 48 test hours with the observed lags; the right panel shows 48-step recursive forecasts, with horizontal lines for the local methods of Chapter 2. Red is the global autoregression, one model for the 414 series; purple is the local autoregression, one model per series, computed up to order 336.

## Interpretation of the autoregression orders (1/2) {h=a02a014b}
Both errors drop once the daily lag enters the model. The global one-step MASE is 1.189 at $L = 18$ and 0.512 at $L = 25$, once the lags 24 and 25 are included. At moderate orders the local models are better: one step ahead with $L = 48$, the local MASE is 0.430 and the global one 0.508, and order 48 is the best local order for one-step forecasts.

At long orders the local models overfit. With $L = 336$ the local one-step MASE rises to 0.908, because a local AR(336) is estimated from about 364 rows for the shortest series. The global AR(336) is estimated from 214,396 rows and has a one-step MASE of 0.451.

## Interpretation of the autoregression orders (2/2) {h=471ce7b9}
The global model needs a longer memory. Over 48 steps the best global order is 504, with MASE 0.908, while the best local order is 168, with MASE 0.852. The global autoregression matches the local ones only with many more lags, as Proposition 1 implies, and on M4 Hourly it does not overtake the best local autoregression.

Both linear models beat ARIMA in MASE: ARIMA has 0.931, ETS 1.605 and Theta 2.454. The comparison is in MASE only; on the OWA, which also includes the sMAPE, the ranking can differ, as the chart of the global models shows.

## Coefficients of the global AR(336) on M4 Hourly {h=6cbc588d}
The chart shows the 336 least-squares coefficients of the global autoregression of order 336, estimated on all 414 series after each was divided by its MASE scale. The labelled bars mark the lags 1, 24, 168 and 336.

## Interpretation of the global coefficients {h=1b0c12e9}
The largest weights are on the last hour and on the daily lag: the coefficient of lag 1 is 0.664 and that of lag 24 is 0.316. The weekly lag also carries information, with a coefficient of 0.193 at lag 168.

The model was given no seasonal period. The daily and weekly structure is learned from the data, because the lags 24 and 168 predict the next hour across the group of series. A seasonal ARIMA would impose this structure through its seasonal period; the global autoregression estimates it.

## Global models on M4 Hourly {h=c1bd8fc2}
The chart ranks the OWA on the 414 series at horizon 48 for the local statistical methods of Chapter 2, the global network of Chapter 2, the global linear AR(336) and three global LightGBM models. The LightGBM models use 168 lags in a one-step model iterated 48 times, and differ only in the scaling of the series: none, the MASE scale and the window mean.

## Interpretation of the global models {h=9d843946}
The global LightGBM with the MASE scale is the most accurate model, with OWA 0.500, ahead of ARIMA at 0.562 and the global network of Chapter 2 at 0.614. The global linear AR(336) has OWA 0.614 as well; its MASE is lower than that of ARIMA, but its sMAPE is higher.

Scaling decides the result. Without scaling, the same LightGBM has OWA 1.610, worse than Naive2, because the large series dominate the loss and the trees split on the level; with the window mean it has 0.521. The global LightGBM with the MASE scale beats ARIMA on 47.6% of the series, so its lower average error goes together with a loss to ARIMA on more than half of the series. It is trained on 283,948 rows from the 414 series.

## Sources of the advantage of global models {h=a93d027b}
A global model has more rows per parameter: one model is estimated from all windows instead of 414 small samples. It can use patterns shared across series, here the daily and weekly cycles of hourly data of the same kind.

The approach has limits [@HewamalageBergmeirBandara2022]. Heterogeneous groups need more memory or more features; a series identifier or separate models for clusters of similar series [@BandaraBergmeirSmyl2020] are the usual remedies, and a shared scaling hides differences in level that may matter. Global deep models such as DeepAR [@SalinasEtAl2020] are the subject of Chapter 6.

## Question for the room #3 {h=7f523f5c}
Proposition 1 states that every local method has an equivalent global method, and the reverse. The question is why the local AR(336) still failed on M4 Hourly.

## Answer #3 {h=d86c080e}
The equivalence concerns what can be represented; what can be estimated from the data is a separate question. A local AR(336) has 337 coefficients, including the intercept, estimated from about 364 rows of the shortest series; the estimates have a large variance and the forecasts degrade.

The global AR(336) estimates the same 337 coefficients from 214,396 rows. The equivalence of the two classes of methods is a statement about functions; the difference between them in the data is a statement about estimation.

## Recap: locality and globality {h=a30112c9}
A global model can match any local method, and its complexity does not grow with the number of series. On M4 Hourly the global autoregression needs a longer memory than the local ones, and the best local autoregression stays ahead in MASE.

The global LightGBM has the best OWA, 0.500, against 0.562 for ARIMA and 0.614 for the network of Chapter 2. The next section moves to many short, intermittent series in M5.

## @end
The replication confirms both propositions in the data: the global autoregression needs more lags than the local ones, and it can afford them because it is estimated from all series. With a nonlinear learner and a per-series scale, a global model overtakes ARIMA on M4 Hourly.

# Global LightGBM on M5 sales
M5 was won by global LightGBM models. This section applies a global LightGBM to the 823 products of one store and department of the M5 data, under the official evaluation period of 28 days, and compares it with simple baselines, ETS and local LightGBM models at the level of single products and of the department total.

## Motivation and scope of the M5 application {h=bc72962b}
M5 [@MakridakisSpiliotisAssimakopoulos2022] used 42,840 Walmart sales series, 3,049 products in 10 stores aggregated over 12 levels, with a horizon of 28 days, and 5,507 teams took part [@MakridakisPetropoulosSpiliotis2022]. The winning entry, in the words of @MakridakisPetropoulosSpiliotis2022, was based on multiple direct and recursive LightGBM models.

The section uses one store and department, CA_1 and FOODS_3, with 823 products, and the official evaluation period of 28 days. The subset keeps the features of M5 that matter here, many short and intermittent series with prices and calendar events, at a size that can be computed on a laptop.

## Sales of store CA_1, department FOODS_3 {h=b94f1fd1}
The chart describes the 823 products with daily sales from 29 January 2011. The left panel shows the total units sold per day in the department; the right panel is a histogram of the share of days without a sale, product by product.

## Interpretation of the M5 data {h=52e9451a}
Most product-days have no sale: over all products and training days, 53.0% of the values are zeros, and the median product has no sale on 55.2% of the days. 459 of the 823 products have no sale on more than half of the days, so each single series carries little signal.

The department total is smooth, with a clear weekly pattern; the store sells on every day of the year except Christmas. The contrast between the noisy products and the regular total is the reason why the results of this section depend on the level at which they are measured.

## Features of the M5 models {h=6eb1ac9f}
All lags are at least 28 days: the sales 28, 35, 42, 49 and 56 days before the target. With these lags one model forecasts all 28 days of the horizon without recursion, because every lag is known at the forecast origin. Rolling means of the sales lagged by 28 days, over windows of 7, 28 and 56 days, give the level of each product.

The remaining features are known in advance: the price and the price relative to its maximum, the weekday, the month and the day of the month, the SNAP days on which food-stamp purchases are allowed in California, and the event days (holidays, sports and religious events). The product identifier enters as a categorical feature, so the global model can learn a level for each product.

## Models of the M5 comparison {h=1d490bc8}
Six models are compared. The seasonal naive forecast repeats the last week; the moving average forecasts the mean of the last 28 days; ETS is selected automatically for each product with period 7, from the first sale. The local LightGBM fits one model per product with the Tweedie loss and 300 trees; the two global LightGBM models fit one model for all products, with squared loss and with the Tweedie loss with $p = 1.1$.

The scores follow M5. The RMSSE of each product divides the root mean squared error by the in-sample mean squared one-step naive error, and the WRMSSE weights the RMSSE of the products by their dollar sales in the last 28 training days, within the department. The 82 products with the largest weights, a tenth of the products, carry 46.6% of the weight.

## Scores of the M5 models by level {h=6f5a145c}
The chart shows the scores of the six models over the evaluation days from 23 May 2016 to 19 June 2016. The left panel is the WRMSSE over the 823 products; the right panel is the RMSSE of their sum, the department total.

## Interpretation of the M5 scores (1/2) {h=8fa80951}
At the level of products no model beats a 28-day mean. The WRMSSE is 0.942 for the moving average and 0.953 for ETS; the global LightGBM has 0.960 with squared loss and 0.962 with the Tweedie loss. Noise dominates single products: 459 of 823 products sell on fewer than half of the days, and a point forecast near the mean is close to the best a point forecast can do under squared error.

With the same features, the global model beats the local one: the local LightGBM has WRMSSE 1.015, and the seasonal naive forecast 1.149. A model fitted to one intermittent product has little data; trained on all products, the same learner moves close to the simple baselines.

## Interpretation of the M5 scores (2/2) {h=90755f25}
At the level of the department total the global Tweedie model leads, with RMSSE 0.392 against 0.444 for ETS; the moving average has 0.822 and the global model with squared loss 0.437. The errors of the products partly cancel in the sum, while shared weekly and price effects remain, and the global model learns them from all products.

The M5 score weighs its 12 levels of aggregation equally, and the aggregate levels reward the global models [@MakridakisSpiliotisAssimakopoulos2022]. One level alone can reverse the ranking, as the two panels show: the moving average is the best model for the products and the worst for the total.

## Forecasts of three products {h=7edec5b1}
The chart shows the last 56 training days and the 28 evaluation days of three products: FOODS_3_120, the product with the largest dollar sales, FOODS_3_168, the product with the median dollar sales, and FOODS_3_262, an intermittent product. Each panel shows the sales, the forecast of the global Tweedie LightGBM and the forecast of ETS.

## Interpretation of the product forecasts {h=1a56b26f}
The global model forecasts a weekly pattern, which it learns from all products through the weekday feature. ETS forecasts a smoother path, because the weekly pattern is weak in a single noisy series.

For the intermittent product both forecasts are a small mean. A point forecast cannot reproduce zeros and spikes; forecasting such series requires distributions of the sales, which are the subject of Chapter 4.

## Gain importance in the global M5 model {h=db36eb48}
The gain importance of a feature is its share of the total reduction of the loss over all splits. For the global Tweedie model, the mean of the sales over 56 days, lagged by 28 days, has 46.7% of the total gain, the 28-day mean 26.4%, the product identifier 15.0% and the 7-day mean 3.3%. The level of each product, measured over different windows, dominates.

Gain importance is a training statistic. It measures how often and how well a feature splits the training data, and it is biased towards features with many distinct values. It says nothing about a single forecast; contributions to single forecasts are given by the SHAP values of the next section.

## Recap: global LightGBM on M5 {h=2a06841e}
One model is trained for 823 products, and lags of at least 28 days avoid recursion. At the level of products a 28-day mean is hard to beat, with WRMSSE 0.942 against 0.962 for the global Tweedie model.

At the level of the department total the global model leads, with RMSSE 0.392 against 0.444 for ETS. The next section explains single forecasts.

## @end
On M5 the value of a global model depends on the level of evaluation. For noisy single products a mean is as good as any point forecast; for the department total the patterns that the global model learns from all products give the best score.

# Explaining forecasts with SHAP values
A boosted model has thousands of splits and no coefficient to read off. This section explains the pooled direct LightGBM of the load with Shapley values: which features drive its forecasts on average, and how a single forecast for a public holiday is built from the contributions of its features.

## Motivation and scope of the explanations {h=a1a42413}
A boosted model has thousands of splits and no coefficient that can be read off. Two questions are asked of it: which features drive the forecasts on average, and why a particular forecast is high or low.

Shapley values answer both. The section computes them for the pooled direct LightGBM on the load, ranks the features by their average contribution and decomposes one forecast, for a public holiday, into the contributions of its features.

## Mean absolute SHAP values of the load model {h=77b8b7f2}
The chart ranks the 12 features with the largest mean absolute SHAP value $|\phi_j|$, in MW, for the pooled direct LightGBM trained for the issue of 30 April 2026. The mean is taken over the target hours of the last 91 training days, 2,184 rows.

## Interpretation of the mean SHAP values {h=ee1c08f3}
The week-earlier load dominates: the lag $y_{T-168}$ contributes 510 MW on average. It is followed by the load two days before the target, $y_{T-48}$, with 251 MW, the weekday with 146 MW, the hour with 114 MW and the last observed load $y_e$ with 79 MW.

The two lags of the target hour lead, a week and two days before the target; together with the calendar they describe the daily and weekly pattern of the load. The ranking orders contributions to the model's forecasts; it does not identify causes of the load.

## The Shapley value {h=cc243414}
The Shapley value [@Shapley1953] divides a payout among the players of a cooperative game. For a model with $p$ features, the contribution of feature $j$ is

$$ \phi_j = \sum_{S \subseteq \mathcal{N} \setminus \{j\}} \frac{|S|!\,(p - |S| - 1)!}{p!}\big[v(S \cup \{j\}) - v(S)\big], $$ {#eq:shapley}

where $\mathcal{N}$ is the set of the $p$ features, $S$ a coalition of features without $j$, and $v(S)$ the expected forecast when the features in $S$ are known.

The weights are the probabilities of the coalitions when the features are added in a random order: $\phi_j$ is the marginal contribution of feature $j$ averaged over all orders in which the features can be added. The number of coalitions grows as $2^p$, so the formula cannot be evaluated directly for 36 features without structure in the model.

## SHAP values of a forecast {h=5ac7eb81}
SHAP values [@LundbergLee2017] write a forecast as an additive explanation,

$$ \hat y = f(\mathbf{x}) = \phi_0 + \sum_{j=1}^{p} \phi_j(\mathbf{x}), $$

where the base value $\phi_0$ is the mean forecast on the background data, here the training rows, and $\phi_j(\mathbf{x})$ is the contribution of feature $j$ to this forecast.

The Shapley values are the only additive attribution with three properties: local accuracy, the contributions add up to the forecast; missingness, a feature that is absent gets zero; and consistency, a larger marginal effect of a feature never lowers its value. TreeSHAP [@LundbergEtAl2020] computes the values exactly for trees in polynomial time, by following the splits of each tree, and is built into LightGBM and XGBoost.

## Decomposition of the forecast for 1 May 2026, 12:00 {h=64f2ee55}
The chart decomposes the forecast for 1 May 2026, Labour Day, a public holiday, at 12:00, issued on 30 April at 12:00. The first bar is the base value; the following bars are the six largest contributions, positive to the right and negative to the left, and the last bar groups the other features. The dashed line marks the forecast and the dotted line the actual load.

## Interpretation of the holiday forecast {h=7cdef64c}
The forecast starts from the base value of 6122 MW and ends at 4704 MW; the actual load was 3742 MW. The largest contributions are the week-earlier load, $y_{T-168} = 4.29$ GW, with $-636$ MW, the holiday indicator with $-459$ MW, and the load two days before, $y_{T-48} = 4.68$ GW, with $-309$ MW. The contributions add up exactly: the model has 36 features, and the other features together contribute $-6$ MW.

The forecast is still too high by almost 1 GW. A week earlier, on 24 April, the load at 12:00 was already low, 4290 MW, and the model carries this low level into its forecast. One holiday indicator for all public holidays cannot tell Labour Day from other holidays, whose effects on the load differ.

## Dependence of the forecast on the week-earlier load {h=def06fad}
The chart plots the SHAP value of $y_{T-168}$ against its value for the target hours of the last 91 training days, coloured by the hour of the target. A point above zero is a forecast that the week-earlier load raises above the base value.

## Interpretation of the dependence plot {h=2267147b}
The effect is increasing and nearly linear: a higher load a week earlier raises the forecast. Low midday values are discounted. Below 4.5 GW the points of the midday hours lie above the line formed by the other hours: the model lowers the forecast less for these hours than the low lag alone would suggest.

The effect of the lag therefore depends on the hour, an interaction that the trees learned without being told. The tree ensemble recovers a seasonal autoregressive term, a forecast that rises with the load a week earlier, without a seasonal period in the specification.

## Limits of SHAP explanations {h=1286d74b}
Correlated features share credit in a way that depends on the trees. The last observed load $y_e$ and the 24-hour mean carry much of the same information, and how the credit is split between them depends on which of them the trees happened to split on.

SHAP values explain the model of the load: a large $\phi_j$ is not a causal effect of the feature on electricity demand. The base value depends on the background data, here the training rows, never the test period. The main practical use is auditing: a leak shows up as a dominant feature that should not be known at the issue time.

## Question for the room #4 {h=aa0a4ada}
In a new version of the load model, the lag $y_{T-24}$ has the largest mean absolute SHAP value. The question is what this suggests about the model.

## Answer #4 {h=f6ffd930}
It suggests a leak. At 12:00 of the issue day, $y_{T-24}$ is unknown for the target hours 12 to 23, so a model that relies on it most probably reads values that would not be available in operation. The feature map has to be checked against the issue time, hour by hour.

The backtest is then rerun with the corrected features. A leak-free model loses this feature for the late hours, and its error rises to what can actually be achieved.

## Recap: SHAP values {h=5ae2b8ff}
Shapley values split a forecast additively into the contributions of its features, and TreeSHAP computes them exactly for trees. The load model rests on the week-earlier load and on the calendar features.

The explanations describe the model and serve as an audit of its features. The last section asks how an AI assistant can help with such research.

## @end
SHAP values make a boosted forecast readable: the holiday forecast of 1 May 2026 is the base value lowered by the week-earlier load, the holiday indicator and the load two days before. They explain the model, and their most reliable use is to detect features that should not be there.

# AI for scientific discovery
The last section returns to the question of the chapter, when a global model beats local ones, and asks how an AI assistant can help answer it. The assistant can search the literature and write feature code quickly; the human checks the information set of every feature, the validation design and the comparison.

## Open research question {h=8a712264}
When a global model beats local ones is open. On M4 Hourly the global LightGBM is ahead of ARIMA; on the Romanian load, a single series, the gain of LightGBM comes from the features; on M5 the answer depends on the level of aggregation.

An answer requires the same backtest for every model, a measure of similarity between the series of a group, and a test of the differences in accuracy, which is the subject of Chapter 13.

## AI assistants in the research process {h=c6ee674c}
An assistant can contribute at every step of the loop. For the literature, it can list studies comparing global and local models on M4; every DOI it returns is checked on Crossref. For hypotheses and code, it can write a lag matrix whose rows use only data up to 12:00, and a unit test that fails if a feature uses the target day.

For robustness and critique, it can list the LightGBM defaults that changed between versions 3 and 4, the kind of difference that changes results without any change in the code of the study. In the report, the numbers come from the code, never from the assistant.

## Checks by the researcher {h=a20fc73d}
The human checks the information set of every feature: the lags, the rolling windows and the covariates against the issue time, hour by hour of the horizon. An error here is invisible in the code and visible only as a backtest error that is too good.

The human also checks the validation design, time-ordered blocks without tuning on the test period, and the comparison: the same origins, scales and baselines as in Chapters 1 and 2.

## Exercise: verification of an AI assistant's feature code {h=9c2cdaa2}
The mini-case is a constructed example: an assistant adds $y_{T-24}$ and a centred 24-hour mean to the load model. Both features fail the check. The lag $y_{T-24}$ is unknown at 12:00 for the target hours 12 to 23, and the centred mean uses 12 future hours.

The leak-free models of this chapter have mean absolute errors of 287 MW for the pooled direct and 272 MW for the recursive strategy. A lower error obtained with the two added features is no evidence of skill, because the model would not have these values when the forecast is issued.

## Project idea {h=23f5bbf3}
A project can train a global LightGBM on the hourly load of several European countries from Energy-Charts and compare one model for all countries with one model per country, under the day-ahead protocol of Chapter 1.

A doctoral extension can construct a measure of similarity between series that predicts the gain of the global model, or estimate the bounds of @MonteroMansoHyndman2021 on real groups of series. The data are public: the Energy-Charts load, M4 and M5.

## Key takeaways {h=965992ee}
Forecasting reduces to a regression on features, and every feature is indexed by the issue time. On the load, calendar and holiday features carried the gains; trees need transforms of the target to extrapolate; boosting fits trees to the gradients of the loss.

Global models gain from many related series: on M4 Hourly the global LightGBM has OWA 0.500 and on the M5 department total RMSSE 0.392, while a global linear autoregression needs a longer memory than local ones. SHAP values make the forecasts of a boosted model auditable.

## @end
The chapter has replaced the local machine-learning models of Chapter 2 by global gradient-boosted trees on carefully indexed features. They beat the linear models on the load and ARIMA on M4 Hourly; on the single products of M5 they do not beat a 28-day mean. Neural networks trained in the same global way are the subject of Chapter 6.
