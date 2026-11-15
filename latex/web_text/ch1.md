<!--
Course text of the web version, Chapter 1 (EN). Inserted into the page by latex/build_web_lecture.py.
Format: # section title (introduction), ## slide title {h=hash} (text), @after (text after the live block), ## @end (summary).
Numbered equations: $$ ... $$ {#eq:label}, reference @eq:label. Citations: @Key -> Author (year), [@Key] -> (Author, year).
Current hashes: python3 latex/build_web_lecture.py 1 --hashes
-->

## @intro

@epigraph Box1979
All models are wrong but some are useful.
@portrait photos/ch1_box.jpg | George E. P. Box | Photo: DavidMCEddy (2011), CC BY-SA 3.0, Wikimedia Commons | https://commons.wikimedia.org/wiki/File:GeorgeEPBox_(cropped).jpg

@text
An accuracy number is a claim about a method, and a claim can be checked only if the conditions under which it was produced are stated: what was forecast, from which information, against which alternative, with which loss and on which observations. When any of these is chosen after the results are seen, the number describes the analyst's choices as much as the method. This chapter fixes the four elements once, for the whole course, and studies how each of them fails in practice.

The running example is the day-ahead forecast of the Romanian hourly electricity load. A ridge regression on lagged load and calendar dummies has a mean absolute error (MAE) of 279 MW over 16 333 target hours, 32.6% below the 414 MW of the seasonal naive forecast that copies the same hour one week earlier. Adding a moving average of three hours centred on the target hour lowers the error to 34 MW, a gain of 91.8%. The second number is produced by the same model class, the same origins and the same error measure; it is false because the centred average contains the target. Nothing in the reported accuracy distinguishes the two pipelines; only an audit of the information used at each origin does.

The chapter therefore treats evaluation as part of the method. It defines the forecasting task, the baselines that form the null hypothesis, the error measures and their aggregation, the validation designs that are valid for dependent data and the forms of leakage that invalidate them, and it ends with the backtest protocol that every later chapter, seminar and project uses. The statistical comparison of forecasters, Diebold–Mariano tests and model confidence sets, is left to Chapter 13 and to ATS, Chapter 1.

@chart leak-load
Day-ahead MAE of the seasonal naive forecast (lag 168 hours), a clean ridge pipeline and three leaky variants on the Romanian load, 1 January 2025 to 12 November 2026: full-sample scaling and moving averages of 24 and 3 hours centred on the target hour.

@goals
- **Specify** a forecasting task completely: target, information set, origin, horizon, frequency and type of forecast.
- **Choose** between recursive, direct and multiple-output multi-step strategies and explain the bias–variance trade-off.
- **Compute** seasonal and non-seasonal baselines and scaled and relative error measures, and aggregate relative errors with geometric means.
- **Evaluate** forecasts on dependent data with rolling origins, decide when $K$-fold cross-validation is valid, and purge and embargo overlapping targets.
- **Audit** a pipeline for leakage through features, pre-processing, model selection and data vintages, and apply the course protocol.

@plan
- The forecasting task | Information set, origin and horizon; point, quantile and density targets; recursive, direct and MIMO strategies; local and global models.
- Baselines as the null hypothesis | Mean, naive, seasonal naive and drift forecasts on the hourly and daily load, and what beating a weak baseline shows.
- Error measures and their pathologies | Scale-dependent, percentage, relative and scaled measures, their aggregation, and the functional each loss rewards.
- Validation for dependent data | Holdout and rolling origin, the validity of $K$-fold CV for autoregressions, purging and embargo of overlapping targets.
- Leakage | Definition and taxonomy, a leaky load pipeline, diffusion indexes with full-sample factors and real-time data vintages.
- The AITS backtest protocol | The rules registered before fitting, decided on training data and reported in every chapter.
- AI for scientific discovery | Re-evaluation of published forecasting gains under the protocol, with an AI assistant and a human audit.

## Today's question {h=aacec9e4}
The question of the chapter is when a forecasting result counts as evidence. A table of accuracy numbers becomes evidence about a method only when four elements are fixed before the model is fitted: the task, which states what is forecast from which information and for which horizons; the baseline, the simple forecast the method must beat; the loss, which states how an error is measured and aggregated; and the validation design, which states on which observations the loss is computed. If any of the four is chosen after the results are seen, the reported number is conditional on that choice and its sampling properties are unknown.

The answer the chapter develops is a backtest protocol. Origins, horizons, baselines and error measures are registered in advance; every other choice, from the features to the hyper-parameters, is made on training data only. The protocol does not by itself decide whether one forecaster is significantly better than another. That question, which needs the Diebold–Mariano test and the model confidence set, is treated in ATS, Chapter 1 and in Chapter 13 of this course; here the concern is that the numbers entering such a test are valid in the first place.

## Roadmap of the chapter {h=a44f17b7}
The chapter follows the order in which a forecasting claim is constructed. The task comes first, because every later element is defined relative to it: the baselines are computed on the task's origins and horizons, the loss is evaluated on its targets, and the validation design reproduces its information set. The null hypothesis, the loss and the validation design then form the comparison itself.

The last two steps protect the comparison. Leakage is the general name for information from after the forecast origin entering a pipeline, and it can invalidate an otherwise correct design. The protocol of Section 6 collects the rules of the previous sections into a list applied in every chapter; the final section asks how the same rules apply when an AI assistant writes the pipeline.

## Prerequisites for Today (1/2) {h=8e57203a}
The chapter assumes the forecast-error notation of TSA, Chapter 4. The error of the forecast made at origin $t$ for time $t+h$ is $e_{t+h} = y_{t+h} - \hat y_{t+h|t}$; the mean absolute error, the root mean squared error and the mean absolute percentage error summarise these errors, and the mean absolute scaled error divides the MAE by the in-sample error of a naive forecast. Section 3 revisits all of them, with their failure modes.

The autoregressive and moving-average processes of TSA, Chapter 0 appear as data-generating processes in the cross-validation study of Section 4 and as the processes for which simple baselines are optimal in Section 2. An AR($p$) process regresses $y_t$ on its own $p$ lags plus white noise; an MA(1) process adds the previous shock with weight $\theta$ and is invertible if $|\theta| < 1$.

## Prerequisites for Today (2/2) {h=b9626892}
The machine-learning tools are those of scikit-learn: pipelines, $K$-fold splitters, ridge regression and random forests. A `Pipeline` fits its pre-processing steps and its model on the same training rows; this property is what makes it the natural guard against the pre-processing leaks of Section 5, provided the training rows themselves respect time.

$K$-fold cross-validation (CV) splits the rows into $K$ folds, fits on $K-1$ of them and scores on the remaining fold; leave-one-out CV (LOOCV) is the case in which every row is its own fold. Principal components, used for the diffusion-index forecasts of Section 5, project a standardised panel on the leading eigenvectors of its correlation matrix.

## Learning outcomes {h=8342d3a3}
The outcomes are operational. A reader who has worked through the chapter can write down a forecasting task with all of its elements, choose a multi-step strategy and justify the choice by the bias–variance argument, and report baselines and error measures that are defined for the data at hand and aggregated without bias.

On the validation side, the reader can design a rolling-origin evaluation, state the condition under which $K$-fold CV is valid for an autoregression, and choose a purge and embargo gap for overlapping targets. Finally, the reader can audit a pipeline for leakage by checking the time stamp of every input, every pre-processing step, every model choice and every data vintage against the forecast origin.

## Data used in this chapter {h=126c4701}
The main series is the hourly electricity load of Romania from 1 January 2023 to 12 November 2026, published on the ENTSO-E transparency platform and redistributed by Energy-Charts (Fraunhofer ISE). The source reports quarter-hour values; they are averaged within each local hour, and the days of the daylight-saving changes are mapped to 24 hours, so that every day has exactly 24 values. The load is used for the baselines, the multi-step strategies, the validation designs and the leakage experiments.

The macroeconomic examples use FRED-MD, the monthly US panel of @McCrackenNg2016, in its vintage of October 2026, and the real-time vintages of US industrial production from ALFRED. The Monte Carlo study of Section 4 simulates AR(3), MA(1) and seasonal AR(12) series with the design of @BergmeirHyndmanKoo2018. All sources are public and need no account or key.

## Reading and tools {h=c7941e39}
Two surveys frame the chapter. @PetropoulosEtAl2022 review the forecasting process from problem definition to deployment, and @HewamalageAckermannBergmeir2023 list the pitfalls of forecast evaluation that the protocol of Section 6 is designed to avoid. @Tashman2000 remains the reference for out-of-sample tests of forecasting accuracy, including the rolling origin.

Chapter 5 of @HyndmanAthanasopoulos2021, the forecaster's toolbox, covers the baselines and accuracy measures at textbook level. The code of the chapter is in the Quantlets folder Ch_01, and the lecture notebook runs the same computations in Google Colab.

## Forecasting and its verification in history (1/2) {h=b90defe4}
Public forecasting began as a response to a loss. In October 1859 a gale off Anglesey sank the steam clipper *Royal Charter* together with many other ships, and the disaster led Robert FitzRoy, head of the Meteorological Department of the Board of Trade, to organise a storm-warning service based on observations sent by telegraph. The warnings started in February 1861, and from 1 August 1861 FitzRoy's daily forecasts were printed in *The Times*.

The forecasts were judged by their errors. Wrong forecasts were criticised in the press and in Parliament, and the public forecasts ended in May 1866, a year after FitzRoy's death. The episode shows the point of view of this chapter: a forecasting service is judged by its record rather than by its method, and a record is informative only when it is compared with a stated alternative, such as the forecast that tomorrow resembles today.

## Forecasting and its verification in history (2/2) {h=2f5cb894}
In 1922 @Richardson1922 computed a forecast by integrating the equations of motion by hand for a single six-hour step. The predicted change in surface pressure was far larger than any change ever observed. The diagnosis came later: the initial data were not balanced, so errors in the observed winds dominated the computed tendency. The method was sound; the inputs and the verification of the output exposed the problem.

The first forecast computed by a machine followed in 1950, when @CharneyFjortoftVonNeumann1950 integrated a filtered barotropic model on the ENIAC computer. In the preface to his book Richardson had already anticipated this development, writing that one day it might be possible to advance the computations faster than the weather advances, "But that is a dream."

# The forecasting task
The first section defines what is being forecast. A task consists of a target variable at a given frequency, a set of horizons, the information available at each forecast origin and the form of the forecast. Everything that follows in the chapter, from the baselines to the leakage audit, refers back to these elements, so they are fixed first.

## Motivation and scope of the forecasting task {h=47828638}
A forecasting task answers three questions: which variable is forecast, at which frequency and for which horizons; what information is available at the moment the forecast is made; and whether the forecast is a single number, a quantile or a whole distribution. A claim that a method "forecasts load well" is untestable until all three are stated, because the same method can be excellent one hour ahead and poor one day ahead, or accurate for the median and poorly calibrated for the upper quantiles.

The running example of the chapter is the day-ahead forecast of the Romanian hourly load: 24 hourly values of the next day, produced once a day. This is the standard task of transmission system operators and of participants in the day-ahead electricity market, and its errors have a direct economic cost.

## Romanian hourly electricity load {h=e9a8dfd1}
The figure summarises 1 412 days of the series. The left panel shows the daily mean load from 1 January 2023 to 12 November 2026, with the public holidays marked in red; the right panel shows the average hourly profile of three types of day: working days, Saturdays, and Sundays together with public holidays. The live version lets the profile be computed for each year separately.

Three features are visible before any model is fitted: an annual cycle with winter maxima and spring and autumn minima, a level that drifts between years, and holidays that fall below the surrounding working days. The daily profiles differ in level and in shape, which means that a forecast must know the type of the target day.

@after
Moving the year changes the profiles only slightly: the shape of the working-day profile, with a morning rise and an evening peak, is stable, while the level follows the annual means. The autocorrelations in the readout are computed on the whole hourly sample and do not depend on the selected year.

## Interpretation of the load data (1/2) {h=842c4186}
The mean load over the sample is 6.06 GW. The maximum, 9.21 GW, occurred on 21 January 2026 at 09:00, and the minimum, 2.55 GW, on 20 April 2025 at 14:00. The annual means fall from 6.09 GW in 2023 to 5.82 GW in 2026 so far, so the level is not constant and a training window that is too long carries an outdated level into the forecast.

Three seasonal cycles overlap. The daily cycle of working days has two peaks, the evening peak reaching 7.37 GW on average. The weekly cycle separates working days from the weekend: Sunday and holiday load is 16% below working-day load. The annual cycle has a winter maximum and minima in spring and autumn. A baseline that ignores any of these cycles leaves a predictable part of the variation in its errors.

## Interpretation of the load data (2/2) {h=dbb095ff}
The serial dependence is strong at the seasonal lags. The sample autocorrelation of the hourly load is 0.96 at lag 1, 0.82 at lag 24 and 0.85 at lag 168, one week. The weekly lag is more informative than the daily one because the value one week earlier comes from the same hour and from the same type of day; the value one day earlier comes from a different type of day on Mondays and Saturdays.

Calendar events interrupt this pattern. The sample contains 61 public holidays, on which the load resembles a Sunday whatever the weekday. A forecast that copies the previous week fails on a holiday and again one week later, when it copies the holiday into an ordinary day. Since the calendar of the target day is known in advance, it belongs to the information set and the forecast must condition on it.

## The Romanian transmission grid {h=3f09de41}
The series measures the total electricity consumption covered by the grid. It is published per quarter-hour on the ENTSO-E transparency platform, the common reporting platform of European transmission system operators, and collected and redistributed by Energy-Charts of Fraunhofer ISE.

The economic reason for forecasting it is the organisation of the market. Generation is scheduled one day ahead in the day-ahead market, and the deviations between scheduled and actual load are balanced in real time at a cost. A long, clean and strongly seasonal series whose errors carry a direct cost makes the hourly load a good benchmark for the methods of the course.

## Information set, origin and horizon {h=c274ad03}
A point forecast is a function of the information available at the origin:

$$ \hat y_{t+h|t} = f\left(\mathcal{F}_t\right), \qquad h = 1, \dots, H. $$ {#eq:task}

Here $t$ is the forecast origin, $h$ the horizon, $H$ the largest horizon and $\mathcal{F}_t$ the information set: all data *published* up to time $t$. The forecasting rule $f$ is the object being evaluated, and @eq:task makes explicit that its input is the set of values published by the origin; the final data file may contain later revisions.

The distinction between publication time and time stamp is the source of most leakage in Section 5. A day-ahead load forecast is due around noon of the previous day, when the load of the afternoon and evening is not yet known; this chapter uses the end of that day, 23:00, as the origin, a simplification that gives the forecaster the load of the afternoon and evening, which an operator does not yet have. Macroeconomic data are worse: they are published with a lag and revised afterwards, so the value of a month stored in today's database is not the value that was known at the time.

## Forecast targets: point, quantile, density {h=7b42372f}
A forecast reports a functional of the predictive distribution

$$ F_{t+h|t}(y) = P\left(y_{t+h} \le y \mid \mathcal{F}_t\right), $$ {#eq:predictive}

the conditional distribution of the target given the information set. A point forecast reports one number from this distribution, usually the conditional mean $\mathbb{E}(y_{t+h}\mid\mathcal{F}_t)$ or the median $F^{-1}_{t+h|t}(0.5)$. A quantile forecast reports $q_\tau = F^{-1}_{t+h|t}(\tau)$ for a level $\tau \in (0,1)$, and a prediction interval is a pair of quantiles. A density forecast reports the whole of $F_{t+h|t}$.

The choice of functional is part of the task, because different losses reward different functionals; Section 3 makes this precise. This chapter treats point forecasts. Probabilistic forecasts and their proper scoring rules are the subject of Chapter 4, and conformal prediction intervals of Chapter 5.

## Recursive multi-step strategy {h=41762373}
When $H > 1$, a one-step model can be used for every horizon by feeding its own forecasts back as inputs:

$$ \hat y_{t+h|t} = g\left(\tilde y_{t+h-1}, \dots, \tilde y_{t+h-p}; \hat\theta\right), \qquad \tilde y_s = \begin{cases} y_s, & s \le t,\\ \hat y_{s|t}, & s > t. \end{cases} $$ {#eq:recursive}

The model $g$ has $p$ lags and parameters $\theta$ estimated by minimising one-step errors. At horizon $h$, the inputs $\tilde y_s$ are observations where they are known and earlier forecasts where they are not. The recursive forecast is therefore the $h$-step forecast implied by the one-step model.

Its weakness follows from the construction. If $g$ is misspecified, its one-step error is not only noise but also a systematic component, and that component is fed back as an input at the next step. The bias can compound with the horizon, so that a model with a good one-step fit produces poor forecasts at the end of the day.

## Direct multi-step strategy {h=b617d88a}
The direct strategy fits a separate model to each horizon:

$$ y_{t+h} = g_h\left(y_t, \dots, y_{t-p+1}; \theta_h\right) + u_{t+h}, \qquad h = 1, \dots, H. $$ {#eq:direct}

Each $g_h$ is estimated by minimising $h$-step errors on the training sample, and it uses only observed values as inputs. The error $u_{t+h}$ is the $h$-step forecast error, which is a moving average of order $h-1$ even when the model is correct, because consecutive $h$-step targets share $h-1$ future shocks. This affects the standard errors of $\theta_h$, not the consistency of the estimates.

The direct forecast is the best $h$-step predictor within the model class, whatever the one-step dynamics; no forecast is fed back, so a misspecified one-step model does not propagate its bias. The cost is $H$ separate estimations, each of which ignores the restrictions that a correct dynamic model would impose across horizons; with a correct model these restrictions carry information, and ignoring them raises the variance of the forecasts.

## Multiple-output strategy (MIMO) {h=ad10979c}
A multiple-input multiple-output (MIMO) model returns the whole vector of horizons at once:

$$ \left(\hat y_{t+1|t}, \dots, \hat y_{t+H|t}\right) = G\left(y_t, \dots, y_{t-p+1}; \Theta\right). $$ {#eq:mimo}

The map $G$ takes $p$ lags to $H$ outputs with a shared parameter set $\Theta$. For linear least squares with the same inputs at every horizon, the multivariate least-squares problem separates by column: each column of $\hat\Theta$ is the direct estimate $\hat\theta_h$ of @eq:direct, and MIMO coincides with the direct strategy.

The distinction matters for nonlinear models. In a neural network the horizons share hidden layers, so the output at one horizon is estimated jointly with the others and the shared representation acts as a restriction across horizons. @BenTaiebEtAl2012 also describe hybrids: DirRec, a direct model at each horizon that receives the forecasts of the earlier horizons as inputs, and DIRMO, which fits multiple-output models to blocks of horizons.

## Recursive, direct and MIMO strategies {h=abeb9083}
The diagram puts the three strategies on the same inputs $y_t, \dots, y_{t-p+1}$. In the recursive row a single model $g$ is applied three times, and the red arrows carry each forecast into the next application; this feedback is the channel through which a misspecification bias accumulates. In the direct row three separate models $g_1, g_2, g_3$ receive the same observed inputs and never see each other's output.

The MIMO row has one model $G$ with three outputs. The strategies therefore differ in two dimensions: whether forecasts are fed back (recursive) or not (direct and MIMO), and whether the horizons share parameters (recursive and MIMO) or not (direct). The bias–variance trade-off of the next two frames follows from these two dimensions.

## Recursive and direct estimation: theory (1/2) {h=5b0bb07f}
When the one-step model is correctly specified, the recursive forecast is efficient. It uses the restrictions that the dynamics impose across horizons: the $h$-step coefficients are known functions of the one-step coefficients, and estimating the one-step model once uses all the information in the sample. Direct estimation ignores these restrictions and pays a variance cost for doing so, as @Chevillon2007 shows in his survey of direct multi-step estimation.

When the one-step model is misspecified, the ranking reverses. The iterated forecast inherits the bias of the one-step model, and the bias can grow with the horizon. The direct forecast estimates the best linear $h$-step predictor itself, so it remains the best forecast within its class whatever the true dynamics. The choice between the two is a bias–variance trade-off whose terms depend on how well the one-step model fits.

## Recursive and direct estimation: theory (2/2) {h=8f29734e}
The empirical evidence is mixed, as the theory leads one to expect. @MarcellinoStockWatson2006 compare iterated and direct autoregressive forecasts on 170 US monthly macroeconomic series and find that iterated forecasts tend to be more accurate, with an advantage that grows with the horizon when long lags are allowed. On these series a well-specified linear autoregression is a reasonable approximation.

On the daily cash withdrawals of the NN5 competition, @BenTaiebEtAl2012 find that multiple-output strategies perform best. The conclusion is that the choice is an empirical question to be answered on the task at hand, horizon by horizon, in the backtest; it is not settled by a general argument.

## Recursive and direct autoregressions for the day-ahead load {h=a87ceaf4}
The figure compares the two strategies on the day-ahead task: 681 daily origins at 23:00, from 1 January 2025 to 12 November 2026, each producing the 24 hours of the next day. Both models are linear autoregressions re-estimated every 28 days on the last 364 days. The recursive model uses lags 1 to 24 and lag 168 and is iterated 24 times; the direct models use the last 24 hours and the value of the same hour one week earlier, with one regression per horizon.

The curves show the MAE by horizon. The horizon $h = 1$ is midnight and $h = 24$ is 23:00 of the forecast day, so the horizon axis is also the hour of the day. The seasonal naive forecast with lag 168 is drawn for reference.

@after
Moving the forecast day shows individual days behind the averages. On some days the recursive forecast is closer to the load than the direct one, and on holidays both models and the seasonal naive miss by several hundred megawatts; the ranking in the readout is an average over 681 such days.

## Interpretation of the multi-step comparison {h=eec43d9b}
The direct strategy is more accurate on average: MAE 310 MW against 342 MW for the recursive model and 414 MW for the seasonal naive forecast with lag 168. In units of the in-sample seasonal naive error, the mean absolute scaled errors (MASE) are 0.726, 0.801 and 0.969. Both estimated models improve on the seasonal naive forecast, and the direct models also improve on the recursive one.

The gap depends on the horizon. At $h = 1$, midnight, the MAEs are 45, 58 and 230 MW; at $h = 24$ they are 194, 204 and 253 MW. The direct models are better at 19 of the 24 horizons. The interpretation follows the theory of the previous frames: a single linear one-step model cannot represent dynamics that differ by hour of the day, so its iterated forecasts carry a specification bias, while the direct models estimate a separate relation for each hour.

## Local and global models {h=d64d0f37}
When a task contains many series, the parameters can be estimated series by series or jointly. A local model estimates one parameter vector per series:

$$ \hat y_{i,t+h|t} = f\left(\mathcal{F}_{i,t}; \hat\theta_i\right), \qquad \hat\theta_i \text{ estimated on series } i \text{ only}, $$ {#eq:local}

with $i = 1, \dots, N$ indexing the series; ARIMA and exponential smoothing (ETS) models, as fitted in TSA, Chapters 3 and 4, are local. A global model estimates one parameter vector on all series:

$$ \hat\theta = \arg\min_\theta \sum_{i=1}^{N}\sum_{t} L\left(y_{i,t+h}, f(\mathcal{F}_{i,t};\theta)\right), $$ {#eq:global}

where $L$ is the loss. @MonteroMansoHyndman2021 show that, for any collection of series, a global model can reproduce the forecasts of local models, at the price of higher complexity; global models are the basis of the machine-learning methods of Chapter 3.

Pooling has a consequence for evaluation. If the train–test cut-off differs across series, a global model can learn, from the training part of one series, a period that is in the test part of another; information from the test period then enters the parameters. The cut-off must therefore be one calendar date for all series.

## Model building as an iterative workflow {h=e1e7ff83}
The Box–Jenkins cycle of TSA, Chapter 3 iterates identification, estimation, diagnostic checking and forecasting until the residuals pass the checks. @PetropoulosEtAl2022 describe the wider forecasting process: problem definition, data, model, evaluation, deployment and monitoring. Both are iterative, and iteration is where evaluation can go wrong, because every pass through the cycle can use the test data a little.

The chapter separates the decisions into two groups. The target, horizons, origins, information set, baselines, error measures and test period are fixed before any model is fitted. Features, transformations, scaling, imputation, hyper-parameters and the choice of model are made on training data only. Iterating on the second group is legitimate; iterating on the first after seeing test results turns the test period into a validation period.

@Box1976 states the same principle for model building in general: "Since all models are wrong the scientist cannot obtain a 'correct' one by excessive elaboration" (p. 792). Box's advice is to ask where a model is importantly wrong; adding parameters until it fits the sample at hand does not improve it.

## Recap: the forecasting task {h=c318a128}
A forecast is a function of the information set at the origin, @eq:task, and data enter that set on their publication dates. The recursive, direct and MIMO strategies differ in whether forecasts are fed back and whether horizons share parameters, and hence in bias and variance; on the day-ahead load the direct models are more accurate at 19 of 24 horizons. MIMO coincides with direct for linear least squares.

Global models pool series and require one calendar cut-off for all of them. A well-specified task still lacks a reference point: an accuracy of 310 MW is good or poor only relative to what a simple forecast achieves on the same origins. The next section supplies that reference.

## @end
The task fixes the target, the horizons, the origins and the information set; the strategy for multi-step forecasts is chosen by evidence from the backtest. These elements are the frame on which the baselines, the losses and the validation designs of the next sections are defined.

# Baselines as the null hypothesis
A forecasting claim is a comparison. The second section defines the simple forecasts against which every method of the course is compared, shows how they perform on the hourly and the daily load, and states the comparison as a null hypothesis.

## Motivation and scope of the baselines {h=71bb326e}
The statement "model A forecasts well" has content only as a comparison with an alternative. The alternative must be strong enough that beating it is informative, cheap enough that it can always be computed, and fixed before the results are seen, so that it cannot be chosen to flatter the model.

The baselines are computed on the origins and horizons defined by the task of Section 1. The section first shows their errors on the day-ahead load by hour of the day, then gives their definitions and the processes for which they are optimal, and finally uses them to judge a claim about foundation models on daily load.

## Baseline errors by hour of the day {h=b3564bee}
The figure reports the MAE of five baselines by target hour, over 681 forecast days from 1 January 2025 to 12 November 2026, on a logarithmic scale. Three of them are non-seasonal: the mean of the last 28 days, the naive forecast and the drift forecast. Two are seasonal naive forecasts, which copy the value 24 or 168 hours before the target. The definitions follow on the next frames; the figure comes first because the pattern it shows motivates them.

The logarithmic scale separates the two groups. The non-seasonal baselines have errors that vary strongly over the day; the seasonal ones have errors that rise during the day and fall again in the evening.

@after
Lengthening or shortening the window of the mean and drift baselines moves their errors only a little, and no window brings them near the seasonal forecasts: a level, however it is averaged, cannot reproduce the daily profile. The seasonal naive forecasts involve no estimation and do not depend on the window.

## Interpretation of the error by hour {h=8113784f}
The non-seasonal baselines copy one level into the whole day. The naive forecast copies the load at 23:00, which is close to the night load, so its error is small at night and large at the morning and evening peaks. The mean of the last 28 days copies the average level, which is too high at night and too low at the peaks. Averaged over the day, the 28-day mean is barely better than the naive forecast: 762 against 773 MW.

The seasonal baselines follow the daily profile. The seasonal naive with lag 168 is most accurate at hour 3 and least accurate at hour 12. Midday is the least stable part of the day, because it depends on weather and on solar generation behind the meter, which lowers the load measured by the grid on sunny days. The consequence for model evaluation is that a model for this load must be judged hour by hour against the seasonal naive forecast, not only on its daily average.

## Mean and naive baselines {h=c1e8d8fe}
The mean baseline forecasts every horizon by the average of the training window:

$$ \hat y_{t+h|t} = \bar y_t = \frac{1}{n}\sum_{s=t-n+1}^{t} y_s, $$ {#eq:mean}

where $n$ is the length of the window. It is the optimal forecast under squared loss for white noise around a constant mean, $y_t = \mu + \varepsilon_t$, because the past then carries no information beyond the level.

The naive baseline forecasts every horizon by the last observation, $\hat y_{t+h|t} = y_t$. It is optimal under squared loss for a random walk $y_t = y_{t-1} + \varepsilon_t$, whose conditional mean at any horizon is the current value. The two baselines are the extreme cases of a training window: infinite memory with no dynamics, and no memory beyond the last value.

## Seasonal naive and drift baselines {h=d8d5be87}
The seasonal naive forecast with period $m$ copies the last observed value of the same season:

$$ \hat y_{t+h|t} = y_{t+h-m\lceil h/m\rceil}, $$ {#eq:snaive}

where $\lceil h/m\rceil$ is the smallest integer not below $h/m$. For $h \le m$ this is the value exactly $m$ steps before the target. For the hourly load the natural periods are $m = 24$ and $m = 168$; with $m = 24$ and the day-ahead horizons $h = 1, \dots, 24$, each hour of the next day is forecast by the same hour of the current day.

The drift forecast adds the average change of the window to the naive forecast:

$$ \hat y_{t+h|t} = y_t + h\,\frac{y_t - y_{t-n+1}}{n-1}, $$ {#eq:drift}

which is the line through the first and last observations of the window, extrapolated [@HyndmanAthanasopoulos2021]. It is the natural baseline for trending series; on a series with a daily cycle it inherits the weakness of the naive forecast.

## Baselines as optimal forecasts of simple processes {h=55052f8e}
Each baseline is the conditional mean of a simple process, and hence its optimal forecast under squared loss at every horizon. The mean is optimal for $y_t = \mu + \varepsilon_t$, a stationary series without dynamics; the naive forecast for the random walk, typical of prices and exchange rates; the seasonal naive forecast for the seasonal random walk $y_t = y_{t-m} + \varepsilon_t$; and the drift forecast for the random walk with drift $y_t = c + y_{t-1} + \varepsilon_t$. In all cases $\varepsilon_t$ is white noise.

This reading gives the baselines their role. A model that does not beat a baseline has not shown that it learned more than the simple process for which the baseline is optimal. Beating the baseline is the minimum evidence that the model captures structure beyond that process; how much beyond is the subject of the error measures and statistical tests.

## Day-ahead backtest design {h=2e548872}
The origins of the day-ahead backtest are fixed in advance: the last hour of every day before a forecast day,

$$ \mathcal{O} = \left\{ t : t \text{ is 23:00 of day } d-1,\; d \ge \text{1 January 2025} \right\}, \qquad |\mathcal{O}| = 681. $$ {#eq:origins}

Each origin produces forecasts of the 24 hours of day $d$, at horizons $h = 1, \dots, 24$. The set of origins does not depend on any result; it is determined by the data period and the task.

The mean and drift baselines are estimated on a sliding window of the last 28 days before the origin; the seasonal naive forecasts need no estimation. Accuracy is reported with the MAE and the root mean squared error (RMSE), and, for completeness, with the percentage and scaled measures defined in Section 3: MAPE, sMAPE, MASE and RMSSE.

## Worked example: one forecast day {h=cd8a1a03}
On Wednesday 5 March 2025, at the target hour 18:00, the observed load was 7748 MW. The seasonal naive forecast with lag 24 copies the load of Tuesday at 18:00, 7833 MW, so its error $e = y - \hat y$ is −86 MW. The forecast with lag 168 copies the load of the previous Wednesday at 18:00, 8333 MW, with error −586 MW.

Over the 24 hours of that day, the MAE of the day,

$$ \mathrm{MAE}_d = \frac{1}{24}\sum_{h=1}^{24}\left|y_{t+h} - \hat y_{t+h|t}\right|, $$ {#eq:maeday}

is 131 MW for lag 24 and 646 MW for lag 168. On this Wednesday the previous day was the better guide. The next frame shows that, averaged over 681 days, the ranking is the opposite: one forecast day is one draw from the distribution of daily errors and says little about the average.

## Day-ahead baseline accuracy on the Romanian load {h=144cd4bb}
The table reports six measures for the five baselines over the 681 forecast days. The seasonal baselines roughly halve the error of the non-seasonal ones: the MAE is 762 MW for the 28-day mean, 773 MW for the naive and 771 MW for the drift forecast, against 434 MW for the seasonal naive with lag 24 and 414 MW for lag 168. The RMSE gives the same picture, 938 MW for the mean against 599 MW for lag 168.

The seasonal naive with lag 168 has the lowest MAE on average, and its MASE of 0.953 is the only one below 1. The MAPE and sMAPE are close to each other here, 7.23% and 7.14% for lag 168, because the load is far from zero and the errors are small relative to the level; Section 3 shows data on which the two diverge. The percentage and scaled measures are defined there and reported here so that the table is complete.

## Seasonal naive errors by day of the week {h=22ac5640}
The figure splits the MAE of the two seasonal naive forecasts by weekday of the target day, over 1 January 2025 to 12 November 2026. Lag 24 copies the previous day and lag 168 the same day of the previous week; the weekday pattern of their errors shows where each assumption fails.

@after
Moving the lag through multiples of 24 hours shows that only multiples of 168 copy the same type of day. Lag 336, the same weekday two weeks earlier, is still worse than lag 168, because it carries two weeks of change in level; lags that are not multiples of 168 copy a different weekday and are worse than both.

## Interpretation of the weekday pattern {h=fa71cdc9}
The previous-day forecast wins from Tuesday to Friday, when the previous day is a working day of the same type: on Wednesdays its MAE is 219 MW against 386 MW for lag 168. It fails after a change of day type. On Mondays it copies Sunday and its MAE is 949 MW; on Saturdays and Sundays it copies a different type of day as well, and its error is again worse than that of lag 168.

The weekly lag fails on holidays, where its MAE is 700 MW against 401 MW on other days, because it copies an ordinary day into a holiday and a holiday into the following week. The average ranking hides two regimes: lag 24 is more accurate on 52.3% of the days, although lag 168 has the lower MAE on average. The large errors of lag 24 on Mondays outweigh its small advantage on more than half of the days.

## Baselines as the null hypothesis (1/2) {h=f23575a5}
A forecasting claim is a test against a baseline. The null hypothesis is

$H_0$: the method is not more accurate than the baseline on the same origins and under the same loss,

and the evidence against it is the out-of-sample loss difference with its test, as developed in ATS, Chapter 1. Stating the claim this way makes the baseline part of the hypothesis: a result against a weak baseline answers a weaker question.

Large-scale evidence shows why the baselines matter. @MakridakisSpiliotisAssimakopoulos2018 compare popular machine-learning (ML) methods with eight traditional statistical methods on 1045 monthly series of the M3 competition and find the ML methods less accurate. A new method therefore cannot be assumed to beat simple statistical forecasts; it has to be shown to.

## Baselines as the null hypothesis (2/2) {h=1e0d3d87}
A baseline also tests the pipeline. A model that is less accurate than the seasonal naive forecast on a strongly seasonal series usually has an error in its pipeline: misaligned targets, a wrong time zone, features shifted in the wrong direction. A model that is far better than every baseline at the first attempt calls for a leakage audit, as in Section 5.

A baseline can itself be engineered. On the load, a rule that uses lag 24 from Tuesday to Friday and lag 168 otherwise exploits the weekday pattern of the previous frames. Such a rule is legitimate as a baseline only if it is fixed before the test period; designed after seeing the test errors, it is a model selected on the test set.

## Question for the room {h=62d2964f}
A practitioner post on LinkedIn, from November 2026, reports that a time series foundation model beats a rolling weekly average on the daily load of one site and concludes that foundation models have "solved" local load forecasting. It is worth asking what a comparison of this kind can establish.

The elements of the previous frames apply directly: which baseline was used, whether it is a strong null for daily load, and whether the comparison has the task, origins, error measure and test period that make a claim checkable.

## Answer {h=38f020fc}
The comparator is weak. A rolling 7-day mean averages the weekly cycle away: it forecasts the same value for a Monday and a Sunday. The null hypothesis for daily load is the seasonal naive forecast with lag 7 together with a calendar regression, which both reproduce the weekly cycle without any learning. Beating a rolling weekly mean requires no more than knowledge of the weekday, which both of these baselines already use.

The comparison also lacks the elements of a test: it concerns one site, reports no error measure, and states no origins and no test period. In the sense of this chapter it is not evidence; Section 6 lists what such a claim would need. The next frames quantify the gap between the rolling mean and the stronger nulls on the Romanian daily load.

## Calendar regression for daily load {h=f0b2ce72}
The calendar regression explains the daily load by variables known in advance:

$$ y_d = \beta_0 + \sum_{j=2}^{7}\beta_j D_{j,d} + \gamma H_d + \sum_{k=1}^{2}\left[a_k \sin\frac{2\pi k\,\mathrm{doy}_d}{365.25} + b_k\cos\frac{2\pi k\,\mathrm{doy}_d}{365.25}\right] + u_d. $$ {#eq:calendar}

Here $y_d$ is the load of day $d$ in GWh, $D_{j,d}$ are weekday dummies with Monday as the reference, $H_d$ is a public-holiday dummy, $\mathrm{doy}_d$ is the day of the year, and the two Fourier pairs with coefficients $a_k, b_k$ describe the annual cycle. Estimated by least squares, @eq:calendar computes the expected load of a calendar day and uses no load information from after the origin, since the calendar of the target day is known.

Its competitors are the rolling 7-day mean, $\hat y_{d+h} = \frac{1}{7}\sum_{j=0}^{6} y_{d-j}$, and the seasonal naive forecast with period 7, $\hat y_{d+h} = y_{d+h-7\lceil h/7\rceil}$, the daily version of @eq:snaive.

## Rolling-mean, seasonal naive and calendar baselines for daily load {h=e191fa10}
The figure compares the three baselines on the Romanian daily load in GWh, over 675 origins from 1 January 2025 to 6 November 2026, at horizons of one to seven days. The calendar regression is estimated on an expanding window and refitted every 28 days. The MASE in the legend is scaled by the in-sample error of the seasonal naive forecast with lag 7, computed on the training data of each origin.

The rolling mean is the only baseline whose error grows with the horizon: its forecast is a level, and the further ahead the target, the more the weekly cycle and the level change separate it from that level. The two seasonal baselines have errors that are almost flat in the horizon.

@after
The window of the rolling mean matters in a specific way: the MAE is smallest with exactly seven days and larger with shorter or longer windows. A window of one full week contains each weekday once, so the weekly cycle averages out of the level; the cycle does not come back into the forecast, which is why no window approaches the seasonal naive forecast or the calendar regression.

## Interpretation of the daily baselines {h=dfdd3a70}
The rolling mean is the weakest comparator. Its MAE is 10.63 GWh, against 8.57 GWh for the seasonal naive forecast and 8.55 GWh for the calendar regression, with a mean daily load of 143.5 GWh; the MASEs are 1.337, 1.079 and 1.072. The geometric mean of the relative MAE over origins puts the seasonal naive forecast 24.5% and the calendar regression 23.0% ahead of the rolling mean. Seven days ahead the gap is largest: 11.55 GWh against 8.56 and 8.57 GWh.

The gain comes from the weekly structure alone: neither competitor learns anything beyond the calendar or last week's values. A foundation model that beats the rolling weekly mean may therefore have done no more than copy last week. Whether it does more is answered only by comparing it with the seasonal naive forecast and the calendar regression on the same origins.

## Recap: baselines {h=dc7b21d0}
The mean, naive, seasonal naive and drift forecasts are optimal forecasts of simple processes, and together they form the null hypothesis of every forecasting claim in the course. For the hourly load the seasonal period matters: lag 168 has the lowest average error, lag 24 wins on most working days, and both fail on calendar changes that the other handles.

Baselines are reported on the same origins, horizons and measures as the model they test. The comparison between a model and a baseline, however, depends on how errors are measured and aggregated: the table of baselines already contained six measures. The next section examines them.

## @end
The baselines turn an accuracy number into a comparison, and a strong seasonal baseline makes the comparison informative. The daily-load example shows how much of an apparent gain a weak comparator can create: copying last week is already 24.5% more accurate than the rolling weekly mean, in the geometric mean of the relative MAE.

# Error measures and their pathologies
The third section turns to the loss. The same forecasts can be ranked differently by different error measures and by different ways of aggregating them across series; the section shows how large the differences are on a macroeconomic panel, classifies the measures by their unit of error, and states which point forecast each loss rewards.

## Motivation and scope of the error measures {h=fb927d9b}
Errors have to be summarised across hours, origins and series, often with different scales and units. A summary that is meaningful for one series can be meaningless across many: an average of errors in megawatts and in percentage points has no unit. The choice of measure and of aggregation is therefore part of the claim, not a reporting detail.

The baseline table of Section 2 already contained six measures, and they did not all rank the baselines in the same order. This section starts with the rankings of four forecasters on the FRED-MD panel under ten summaries, then gives the four classes of measures with their formulas and failure modes, and ends with the link between a loss and the functional of the predictive distribution that it rewards.

## Forecasters and summaries in the ranking {h=381254c3}
The experiment uses four one-step forecasters on every series of FRED-MD, the monthly US macroeconomic panel of @McCrackenNg2016, after the transformations to stationarity that the panel prescribes: the historical mean, the naive forecast, an AR(1) estimated by least squares and the mean of the last 12 months. The forecasters are simple on purpose; the question is not which of them is best but whether the answer depends on the summary.

The same forecasts are summarised in ten ways: the mean MAE and the mean RMSE across series, which are scale-dependent; the mean and median MAPE and the mean sMAPE, which are percentage measures; the mean MASE and RMSSE, which are scaled; the arithmetic and geometric means of the relative MAE against the naive forecast; and the share of series on which a forecaster does not have the smallest MAE. In each row the forecasters are ranked, rank 1 being the best, with the value of the summary in brackets.

## Rankings of one-step forecasters under alternative summaries {h=ad08ef73}
The figure shows the ranks of the four forecasters under the ten summaries, for 88 FRED-MD series observed from 1960 without gaps and 321 monthly origins from January 2000 to September 2026, with an expanding estimation window. Green cells are first places and red cells last places; the row without ranks contains an infinite summary.

Read row by row, the figure shows how much the conclusion depends on the summary: the historical mean is ranked first under one summary and last under most of the others, and each of three forecasters is ranked first somewhere.

@after
Stepping through the summaries highlights one row at a time. The scaled and relative summaries agree with each other, while the scale-dependent and percentage summaries each tell a different story.

## Interpretation of the rankings (1/2) {h=91c1397c}
The mean MAPE is infinite for every forecaster. The transformed panel contains 432 target values that are exactly zero, in 21 series, and at each of them the absolute percentage error divides by zero. The median MAPE across series is finite, but it reaches 597% for the naive forecast, a value that says more about the denominator than about the forecasts.

The median MAPE ranks the historical mean first. Percentage errors reward forecasts that are small in absolute value, because an under-forecast of a positive value costs at most 100% while an over-forecast is unbounded; the historical mean of a series transformed to stationarity is close to zero and benefits from this asymmetry. The mean sMAPE ranks the naive forecast first, with 110.0 against 110.6 for AR(1), a difference too small to carry a conclusion.

## Interpretation of the rankings (2/2) {h=50a36bef}
Scale-dependent averages are dominated by the series with the largest scale. The mean RMSE across series ranks the naive forecast first; the ranking is decided by a few series whose errors are large in absolute terms, and the typical series has little influence.

The scaled and relative summaries agree with each other. The mean MASE, the mean RMSSE and the geometric mean of the relative MAE all rank AR(1) first, with a mean MASE of 0.931, then the 12-month mean, then the naive forecast. The lesson is procedural: the measure must be chosen before the results are seen. A measure chosen afterwards is a free parameter of the claim, and with these ten summaries to choose from, three of the four forecasters could be reported as the best.

## Classes of error measures {h=23c0fb34}
@HyndmanKoehler2006 classify the measures by the unit in which the error is expressed. Scale-dependent measures use the error $e_t$ itself; MAE and RMSE belong here, and they cannot be averaged across series with different scales. Percentage measures use $p_t = 100\,e_t/y_t$; MAPE and sMAPE belong here, and they are undefined or explosive near $y_t = 0$.

Relative measures divide by the error of a benchmark forecast at the same time, $r_t = e_t/e^*_t$, and are unstable when $e^*_t$ is close to zero. Scaled measures divide by an in-sample scale $s$ computed on training data, $q_t = e_t/s$; MASE and RMSSE belong here, and their only requirement is a training window that is not constant. The following frames take the four classes in turn.

## Scale-dependent measures {h=952b6271}
The two scale-dependent measures over $T$ forecasts are

$$ \mathrm{MAE} = \frac{1}{T}\sum_{t=1}^{T}|e_t|, \qquad \mathrm{RMSE} = \Big(\frac{1}{T}\sum_{t=1}^{T} e_t^2\Big)^{1/2}, $$ {#eq:maermse}

with $e_t = y_t - \hat y_t$. The MAE is the average absolute error in the unit of the data; the RMSE weights large errors more heavily, and by the inequality between the quadratic and the arithmetic mean it is never smaller than the MAE.

Both are natural on one series and misleading across series. An average of MAEs or RMSEs across series is dominated by the series with the largest scale, as the mean RMSE row of the ranking figure showed: on FRED-MD a few series with large values decide the ranking for all 88.

## Percentage errors {h=e4289068}
The mean absolute percentage error is

$$ \mathrm{MAPE} = \frac{100}{T}\sum_{t=1}^{T}\left|\frac{y_t - \hat y_t}{y_t}\right|. $$ {#eq:mape}

It is unit-free, which makes it popular, but it is meaningful only for data with a natural zero: a percentage error of a temperature in degrees Celsius or of a growth rate depends on an arbitrary origin of the scale.

@HyndmanKoehler2006 list its failure modes. It is undefined for $y_t = 0$ and explosive for $y_t$ near zero. For positive data it is asymmetric: an under-forecast costs at most 100%, since $\hat y_t \ge 0$, whereas an over-forecast has no upper bound. Minimising the MAPE therefore favours forecasts that are biased downwards.

## Symmetric percentage error (sMAPE) {h=c09fc185}
The symmetric MAPE used in the M3 and M4 competitions [@MakridakisEtAl2020] divides by the sum of the absolute actual value and forecast:

$$ \mathrm{sMAPE} = \frac{1}{T}\sum_{t=1}^{T}\frac{200\,|y_t - \hat y_t|}{|y_t| + |\hat y_t|}. $$ {#eq:smape}

Each term, the sAPE, lies between 0 and 200. The measure was meant to remove the asymmetry of the MAPE.

@GoodwinLawton1999 show that it does not. The sMAPE is symmetric in ratios: $\hat y = 2y$ and $\hat y = y/2$ receive the same sAPE. It is not symmetric in differences: for the same absolute error, an under-forecast costs more than an over-forecast, because it makes the denominator smaller. And for $y_t = 0$ every non-zero forecast receives the maximum value 200, so at zero the measure carries no information about the size of the error.

## Worked example: APE and sAPE for y = 100 {h=1e853181}
Take an actual value $y = 100$ and two forecasts that miss it by 50 in opposite directions. The over-forecast $\hat y = 150$ has absolute percentage error (APE) $100\,|100-150|/100 = 50$ and sAPE $200\cdot 50/(100+150) = 40.0$. The under-forecast $\hat y = 50$ has the same APE, 50, but sAPE $200\cdot 50/(100+50) = 66.7$.

The APE, one term of the MAPE, treats the two errors alike, since both are measured relative to the actual value. The sAPE penalises the under-forecast more, because the forecast enters its denominator. The "symmetric" measure is thus asymmetric exactly where the MAPE is symmetric.

## Absolute and symmetric percentage errors {h=cbf73d84}
The figure draws both errors as functions of the forecast $f$ for the actual value $y = 100$. The APE is a V with its vertex at 100 and the same slope on both sides; the sAPE is steeper below the actual value and flattens above it, approaching its bound of 200 only as the forecast grows without limit.

@after
Moving the forecast shows the symmetry in ratios: every forecast $f$ has a twin $y^2/f$ with the same sAPE, so $f = 50$ is paired with $f = 200$. The twin of an under-forecast by a given factor is the over-forecast by the same factor, whose absolute error is much larger.

## Interpretation of the two percentage errors {h=c1b78eaa}
The APE is linear in the forecast and unbounded above; as the forecast falls to zero it tends to 100. The sAPE is bounded by 200 and steeper below the actual value than above it. At $\hat y = 300$, three times the actual value, the APE is 200 while the sAPE is 100.0.

The consequence concerns training more than reporting. Large over-forecasts are cheap under the sMAPE, so a model trained to minimise it is pushed towards over-forecasting, and the measure is a poor training loss. As a reporting measure its rankings must be read with its asymmetry in mind.

## Scaled errors: MASE {h=660ac84d}
The mean absolute scaled error of @HyndmanKoehler2006 divides the MAE of the forecasts by an in-sample scale:

$$ \mathrm{MASE} = \frac{\frac{1}{T}\sum_t |e_t|}{\frac{1}{n-m}\sum_{i=m+1}^{n}|y_i - y_{i-m}|}. $$ {#eq:mase}

The denominator is the in-sample MAE of the one-step seasonal naive forecast with period $m$ on the $n$ training observations; $m = 1$ gives the non-seasonal naive scale. A MASE below 1 means that the forecasts are more accurate than that naive benchmark was in sample.

The measure is defined unless the training data are constant, and since it is unit-free its average across series is meaningful. The scale must be computed on the training window of each origin. A scale computed on the test period puts test information into the measure itself; it is a small leak, but a leak.

## Scaled errors: RMSSE {h=c8fc25da}
The root mean squared scaled error, the measure of the M5 competition [@MakridakisEtAl2022], scales squared errors by the in-sample mean squared error of the one-step naive forecast:

$$ \mathrm{RMSSE} = \left(\frac{\frac{1}{T}\sum_t e_t^2}{\frac{1}{n-1}\sum_{i=2}^{n}(y_i - y_{i-1})^2}\right)^{1/2}. $$ {#eq:rmsse}

Because it is a squared-error measure, it rewards forecasts of the conditional mean, as the end of this section shows. This makes it suited to intermittent sales with many zeros: under absolute errors a forecast of zero can be optimal for such series, while under squared errors the optimal forecast is the mean demand.

## Worked example: MASE of one forecast day {h=65147b37}
The seasonal naive forecasts of Wednesday 5 March 2025 had a daily MAE of 131 MW for lag 24 and 646 MW for lag 168. The scale is the in-sample error of the one-step seasonal naive forecast with $m = 24$ on the 28 training days,

$$ s = \frac{1}{n-24}\sum_{i=25}^{n}|y_i - y_{i-24}| = 429\ \text{MW}. $$

The MASE of the day is then $131/429 = 0.306$ for lag 24 and $646/429 = 1.508$ for lag 168. On that day the previous-day forecast was well below the in-sample scale and the previous-week forecast well above it. The averages over all 681 days are in the baseline table of Section 2.

## Relative measures and their aggregation {h=b5a02594}
The relative MAE of method A against benchmark B on series $i$, and its geometric mean over $N$ series, are

$$ \mathrm{rel}_i = \frac{\mathrm{MAE}_{A,i}}{\mathrm{MAE}_{B,i}}, \qquad \mathrm{GM} = \exp\Big(\frac{1}{N}\sum_{i=1}^{N}\ln \mathrm{rel}_i\Big). $$ {#eq:gm}

A value $\mathrm{rel}_i = 0.8$ means 20% less absolute error than the benchmark on series $i$. The geometric mean is the AvgRelMAE of @DavydenkoFildes2013, and it is symmetric in the two methods: $\mathrm{GM}(A/B) = 1/\mathrm{GM}(B/A)$.

The ratios are formed from MAEs over many forecasts, not from single errors. The relative error of a single observation, $e_t/e^*_t$, is unstable whenever the benchmark error $e^*_t$ happens to be close to zero.

## Bias of arithmetic means of ratios {h=c6cb41c9}
The arithmetic mean of the ratios is not symmetric. By the inequality between the arithmetic and the harmonic mean,

$$ \frac{1}{N}\sum_i \mathrm{rel}_i \cdot \frac{1}{N}\sum_i \frac{1}{\mathrm{rel}_i} \ge 1, $$ {#eq:amhm}

with equality only if all ratios are equal. The arithmetic mean of A/B and the arithmetic mean of B/A therefore cannot both be below 1, and they can both be above 1.

@DavydenkoFildes2013 draw the consequence: under the arithmetic mean, A can look worse than B and, with the roles exchanged, B worse than A. The bias is against the method in the numerator. The geometric mean has no such bias because it averages $\ln \mathrm{rel}_i$, which changes sign when the two methods are exchanged.

## Arithmetic and geometric means of relative MAE {h=4de1cbbf}
The figure shows the distribution of the relative MAE of AR(1) against the naive forecast over the 88 FRED-MD series, on a log2 scale on which equal ratios in the two directions lie at equal distances from zero. Three vertical lines summarise it: the log2 of the arithmetic mean of AR(1)/naive, minus the log2 of the arithmetic mean of naive/AR(1), and the log2 of the geometric mean.

If the arithmetic mean were symmetric, the first two lines would coincide. They do not, and the geometric mean lies between them.

@after
Replacing AR(1) by the mean of the last 12 months, a method closer to the naive forecast, shows the reversal described on the previous frame: the arithmetic mean of the ratios is then above 1 and the geometric mean below 1.

## Interpretation of the aggregation {h=5a45a708}
The arithmetic means in the two directions are 0.826 for AR(1)/naive and 1.293 for naive/AR(1); the second is not the reciprocal of the first. The geometric mean is 0.799 for AR(1)/naive, hence exactly 1.251 for naive/AR(1).

Here both summaries point the same way, since AR(1) has the smaller MAE on 79.5% of the series; they differ only in the size of the advantage. For methods that are close to each other, the bias of the arithmetic mean can reverse the sign of the comparison, so the course reports geometric means of relative errors.

## Loss functions and consistent point forecasts {h=1c5f0bbb}
@Gneiting2011 formalises the link between a loss and a point forecast. A scoring function $S(x, y)$, which assigns a loss to the point forecast $x$ when the outcome is $y$, is consistent for a functional $T$ if

$$ \mathbb{E}_F\, S\left(T(F), Y\right) \le \mathbb{E}_F\, S(x, Y) \quad \text{for all } x \text{ and } F, $$ {#eq:consistency}

where $Y \sim F$ and $T(F)$ is a property of the distribution such as its mean, its median or a quantile. It is strictly consistent if equality holds only for $x = T(F)$.

Consistency means that reporting $T(F)$ is optimal whatever the true distribution. The recommendation of @Gneiting2011 is to specify the scoring function ex ante, or to ask for a specific functional and evaluate it with a scoring function consistent for it. A forecast evaluated with a loss that is not consistent for the functional it reports is judged on the wrong target.

## Squared loss and the mean {h=959071a1}
The squared error is consistent for the mean. Setting the derivative of the expected loss to zero,

$$ \frac{d}{dx}\,\mathbb{E}(Y-x)^2 = -2\,\mathbb{E}(Y-x) = 0 \;\Rightarrow\; x^* = \mathbb{E}Y, $$

gives the mean as the optimal point forecast $x^*$. This is the principle of least squares, the estimation method of Gauss and Legendre, which minimises the sum of squared residuals.

For evaluation, the RMSE and the RMSSE reward forecasts of the conditional mean. All losses that are consistent for the mean form one family, the Bregman losses, discussed in ATS, Chapter 1; the squared error is its best-known member.

## Absolute loss and the median {h=b2246b4e}
The absolute error is consistent for the median:

$$ \frac{d}{dx}\,\mathbb{E}|Y-x| = F(x) - \left(1 - F(x)\right) = 0 \;\Rightarrow\; F(x^*) = \tfrac12, $$

where $F$ is the distribution function of $Y$. Laplace studied estimation by minimising absolute deviations, the method of least absolute deviations. The MAE and the MASE therefore reward forecasts of the conditional median, which for skewed errors is a different target from the mean.

The MAPE is consistent for a less familiar functional. @Gneiting2011 shows that it rewards the "median of order −1", which for positive data lies below the median. This is the formal version of the downward bias of the MAPE noted earlier in the section.

## Pinball loss and quantiles {h=0ce7c56c}
The pinball loss of a forecast $q$ at level $\tau$ is

$$ \rho_\tau(y, q) = \left(\tau - \mathbf{1}\{y < q\}\right)(y - q), \qquad \tau \in (0, 1), $$ {#eq:pinball}

where $\mathbf{1}\{y < q\}$ equals 1 if the forecast lies above the outcome. An under-forecast costs $\tau$ per unit of error and an over-forecast $1 - \tau$; for $\tau = 0.9$ a unit of under-forecast costs nine times as much as a unit of over-forecast.

The expected pinball loss is minimised by the $\tau$-quantile $F^{-1}(\tau)$, so the loss is consistent for that quantile. For $\tau = 0.5$ it is half the absolute error. Interval scores, quantile scores and the continuous ranked probability score (CRPS) are built from it; they are the scores of probabilistic forecasting in Chapter 4.

## Mean, median and quantile corrections of the seasonal naive forecast {h=b22ef2b4}
The figure tests consistency on the load. Each of 16 344 day-ahead hours is forecast by the seasonal naive forecast with lag 168 plus a correction computed from its own past errors at the same hour of the week over the previous eight weeks: the mean of these errors, their median, or their 0.9-quantile. The three forecasts thus estimate the mean, the median and the 0.9-quantile of the predictive distribution, using only information available at the origin.

They are scored under three losses: squared, absolute and pinball at $\tau = 0.9$. The bars show, for each loss, how much each forecast loses relative to the best one under that loss.

@after
Moving the quantile level changes both the third correction and the level of the pinball loss. At $\tau = 0.5$ the quantile correction becomes the median correction, and under the pinball loss, which is then half the absolute loss, the mean correction wins by the same margin as under absolute loss.

## Interpretation of the corrections {h=e4d867f8}
Each loss rewards the functional it is consistent for, with one exception that has a statistical reason. Under the pinball loss at $\tau = 0.9$ the quantile correction wins, and the mean and median corrections lose 95.8% and 96.0%. Under squared and absolute loss the quantile correction loses 98.0% and 48.4%. The choice of loss reverses the ranking, and the margins are large.

The mean and median corrections are almost tied, because the errors are nearly symmetric, with skewness −0.08; mean and median then estimate almost the same centre. With only eight past errors, however, the sample median is the noisier estimate, and the median correction loses 1.4% to the mean correction even under absolute loss, the loss that is consistent for the median. Consistency is a property of the expected loss under the true distribution; a forecast built from eight observations also carries estimation error. The loss used in evaluation is part of the forecasting claim.

## Question for the room #2 {h=76b14f60}
Two papers compare the same two methods on the M4 data and report opposite rankings. One reports the sMAPE, the other the MASE. The question is which of the two is right.

The previous frames give the elements of the answer: what each measure computes, which functional it rewards, and how its failure modes affect a comparison between methods.

## Answer #2 {h=4844802e}
The two measures answer different questions. The MASE scales absolute errors by an in-sample naive error and rewards the conditional median; the sMAPE scales each error by the actual value and the forecast together, and its bound and its asymmetry in differences distort comparisons, especially near zero. Neither paper need be wrong in its arithmetic; they measure different things.

The decision that the forecast serves defines the loss. For a point forecast of the mean, a scaled squared-error measure such as the RMSSE is consistent. A ranking that changes with the measure is weak evidence in either direction; a credible comparison reports several measures, fixed in advance, together with a statistical comparison of the kind developed in Chapter 13.

## Recap: error measures {h=44e622e0}
The measures fall into the four classes of @HyndmanKoehler2006: scale-dependent, percentage, relative and scaled, each with its own failure mode. Percentage measures fail near zero, and the sMAPE is bounded and asymmetric. Relative errors are aggregated with the geometric mean [@DavydenkoFildes2013], and the scales of MASE and RMSSE are computed on training data only.

The loss defines the optimal functional [@Gneiting2011], so the loss is part of the claim. With the task, the baseline and the loss fixed, one question remains before a comparison can be made: how the expected loss on new data is estimated from one dependent series.

## @end
On the FRED-MD panel the ten summaries of the same forecasts give three different winners, and on the load the three losses give two. The measure and its aggregation are fixed before the results are seen; the course uses scaled measures and geometric means of relative errors as its defaults.

# Validation for dependent data
With the task, the baseline and the loss fixed, the unknown is the expected loss of a forecaster on data it has not seen. The fourth section asks how that expectation is estimated from one autocorrelated series: by a single holdout, by a rolling origin, or by cross-validation, and with which corrections when the targets overlap.

## Motivation and scope of validation for dependent data {h=00b63716}
Cross-validation was developed for exchangeable observations, where any subset of rows is as good a test set as any other. A time series violates both premises behind that practice: neighbouring observations are correlated, so a test row is partly predictable from its training neighbours, and the future is not exchangeable with the past, so a model validated on a random subset of rows is not validated on what comes next.

The section compares a single holdout with the rolling origin on the load, then states when $K$-fold CV is nevertheless valid, following @BergmeirHyndmanKoo2018 and replicating their Monte Carlo study, and finally treats overlapping targets, for which purging and embargo are needed.

## Single holdouts and the rolling origin {h=7b88c351}
The figure divides the 681 forecast days into 24 consecutive holdout blocks of four weeks and computes, on each block, the ratio of the MAE of the seasonal naive forecast with lag 168 to that with lag 24. A ratio below 1, in green, means that lag 168 wins on that block; above 1, in red, that lag 24 wins. The dashed line is the same ratio over all origins of the period.

Each bar is the answer a single four-week holdout would give to the question "which seasonal lag is better?". The spread of the bars is the sampling variability of a holdout estimate.

@after
Lengthening the blocks narrows the spread of the ratios around the rolling-origin value, but even blocks of a quarter of a year still disagree with each other. Shortening them to one week widens the spread considerably.

## Interpretation of the holdout blocks {h=f7798208}
The ranking depends on the block. Lag 168 wins on 54% of the blocks, and the ratio ranges from 0.62, on the block starting 9 September 2026, to 1.30, on the block starting 1 January 2025. A researcher who happened to hold out the first block would find the MAE of lag 168 30% above that of lag 24; one who held out the block of September 2026 would reach the opposite conclusion with a larger margin.

Over the whole period the rolling origin gives 0.953. The average over 681 origins is far less sensitive to one unusual month, because each month enters with its share of the origins. The January 2025 block contains the New Year holidays, on which lag 168 copies ordinary days into holidays; this single calendar event reverses the ranking of the block. A single holdout is one draw from the distribution shown in the figure.

## Holdout and rolling origin {h=6e081d8a}
A holdout uses one origin $t_0$ and one test block of length $P$:

$$ \mathcal{T}_{\mathrm{train}} = \{1, \dots, t_0\}, \qquad \mathcal{T}_{\mathrm{test}} = \{t_0+1, \dots, t_0+P\}. $$

@Tashman2000 points out a second weakness besides its variance: if the block is used repeatedly while the model is developed, it turns into a validation block, and the final accuracy on it is no longer out of sample.

The rolling origin fixes origins $t_1 < \dots < t_J$ in advance and averages the errors over them, horizon by horizon:

$$ \widehat{\mathrm{MAE}}(h) = \frac{1}{J}\sum_{j=1}^{J}\left|y_{t_j+h} - \hat y_{t_j+h|t_j}\right|. $$ {#eq:rolling}

There is one error per origin and horizon; TSA, Chapter 4 calls the procedure time-series cross-validation. @CerqueiraEtAl2020 compare such estimation schemes empirically on real series. The rolling origin is the default of the course, and @eq:rolling is the quantity reported per horizon.

## Expanding and sliding training windows {h=57dd058a}
At each origin the model is estimated on a training window. An expanding window uses all observations up to the origin, $\mathcal{T}_j = \{1, \dots, t_j\}$; a sliding window uses the last $n$ of them, $\mathcal{T}_j = \{t_j - n + 1, \dots, t_j\}$. The diagram shows three consecutive origins of each type, with the training window in blue and the test block of horizons $1, \dots, H$ in red.

The choice is a bias–variance trade-off of its own. A sliding window adapts to structural change, because old observations leave the window, at the cost of a higher variance of the estimates, because fewer observations remain. The day-ahead models of this chapter use a sliding window of 364 days; the daily calendar regression uses an expanding one.

## Refit frequency and gap {h=88a287be}
Re-estimating a model at every origin can be expensive. With refit frequency $k$, the parameters are re-estimated at every $k$-th origin only:

$$ \hat\theta_j = \hat\theta\left(\mathcal{T}_{k\lfloor (j-1)/k\rfloor + 1}\right), \qquad \hat y_{t_j+h|t_j} = f\left(y_{1:t_j}; \hat\theta_j\right), $$

where $\lfloor\cdot\rfloor$ is the integer part. Between refits the model is applied to the new data with the old parameters; it conditions on the latest observations but does not learn from them. The day-ahead models of the chapter are refitted every 28 days.

A gap $g$ removes the last $g$ observations before the origin from the training data, $\mathcal{T}^{(g)}_j = \{\dots, t_j - g\}$. It models a publication lag, when the most recent values are not yet available at the origin, or an embargo between training and test data, which the end of this section uses for overlapping targets.

## Validity of K-fold CV for time series {h=5f5664c6}
For an autoregression the data are embedded in rows $(\mathbf{x}_t', y_t)$ with $\mathbf{x}_t = (y_{t-1}, \dots, y_{t-p})'$, and $K$-fold CV leaves out whole rows of this matrix. @BergmeirBenitez2012 state the concern: a test row has training neighbours on both sides, which share observations with it. Proposed remedies remove the neighbours: $h$-block CV removes $h$ rows on each side of a test row [@BurmanEtAl1994], and $hv$-block CV extends the idea [@Racine2000].

@BergmeirHyndmanKoo2018, Section 3, show that the remedy is unnecessary for a broad class of models. Write

$$ y_t = g(\mathbf{x}_t, \theta) + \varepsilon_t, \qquad \mathbb{E}\left(\varepsilon_t \mid \varepsilon_{t-1}, y_{t-1}, \varepsilon_{t-2}, \dots\right) = 0. $$ {#eq:mds}

Their Theorem 1 states that if the errors are a martingale difference sequence, as in @eq:mds, the $K$-fold CV estimate of the prediction error is consistent. The condition holds when the model contains enough lags to leave the errors uncorrelated with the past. It can be checked in practice by testing the CV residuals for autocorrelation with a Ljung–Box test.

## Case study: design of Bergmeir, Hyndman and Koo (2018) (1/2) {h=655cfcfa}
The Monte Carlo study of @BergmeirHyndmanKoo2018, Section 4, is replicated with its specification. Each series has length 200 (Section 4.1). The first 140 values form the in-set, on which every procedure estimates the prediction error; the last 60 values form the out-set, on which the true prediction error is measured. All series are shifted to be positive by subtracting the minimum and adding one.

Four procedures run on the in-set (Section 4.3): 5-fold CV and LOOCV on the embedded rows; nonDepCV, a 5-fold CV that removes every training row within lag $p = 5$ of a test row; and OOS, an out-of-sample evaluation on the last 20% of the in-set. The models (Section 4.4) are linear autoregressions of orders 1 to 5 estimated by least squares, and a multilayer perceptron (MLP) with up to 5 lags, 5 hidden units and weight decay 0.00316.

## Case study: design of Bergmeir, Hyndman and Koo (2018) (2/2) {h=b8f85c1f}
Three data-generating processes (DGP) are simulated, 1000 trials each (Section 4.5). The stationary AR(3) and the invertible MA(1) receive new coefficients in every trial: the roots of their characteristic polynomials are real, with modulus uniform on [1.1, 5] and a random sign, and the noise is Gaussian with unit variance. The third DGP is a seasonal AR(12) fitted by least squares to the US accidental deaths of 1973–1978, with Gaussian noise whose standard deviation equals the residual standard deviation, 381; autoregressions of order at most 5 are misspecified for it.

The criterion is the error of the error estimate. With $PE_j$ the RMSE of the in-set model on the out-set of trial $j$ and $\widehat{PE}_j$ its estimate by a procedure,

$$ \mathrm{MAPAE} = \frac{1}{M}\sum_{j=1}^{M}\left|\widehat{PE}_j - PE_j\right|, \qquad \mathrm{MPAE} = \frac{1}{M}\sum_{j=1}^{M}\left(\widehat{PE}_j - PE_j\right), $$ {#eq:mapae}

over $M$ trials. The MAPAE measures the precision of the estimate and the MPAE its bias.

## Precision of cross-validation and out-of-sample error estimates {h=9409701d}
The figure shows the MAPAE of the RMSE estimate as a function of the order of the fitted AR model, for the three DGPs, with linear models, series of length 200 and 1 000 trials per DGP. Solid lines are the replication and dashed lines the values of Table 1 of @BergmeirHyndmanKoo2018. Lower is better.

In the AR(3) and MA(1) panels, 5-fold CV and LOOCV lie below OOS at every order, in the replication as in the paper. In the AR(12) panel the curves are close together and the levels are in the units of the accidental-deaths series.

@after
Raising the order of the fitted model shows the cost of nonDepCV in the readout: its MAPAE on the AR(3) DGP rises with the order, because removing every row within lag $p$ of a test row leaves fewer rows to estimate more coefficients. The MPAE criterion shows the bias instead of the precision.

## Interpretation of the replication (1/2) {h=5e29a50e}
For well-specified models, CV is more precise than OOS. On the AR(3) DGP with an AR(3) model, the MAPAE is 0.094 for 5-fold CV against 0.137 for OOS, and the bias of both is small. CV uses every in-set row both for estimation and for evaluation, whereas OOS evaluates on 20% of the in-set only, so its estimate has a larger variance.

nonDepCV is the least precise procedure. Removing the training rows within lag 5 of a test row leaves few rows, and with an AR(5) model its MAPAE reaches 0.838. For models that underfit, the advantage of CV almost vanishes: on the seasonal AR(12) DGP with autoregressions of order at most 5, the MAPAE is 100 for CV and 105 for OOS.

## Replicated Table 1 of Bergmeir, Hyndman and Koo (2018) {h=dea81cbc}
The table compares the replication with the paper for the AR(3) model in every row, using the RMSE columns. On the AR(3) DGP the replication gives MAPAE 0.094 for 5-fold CV and for LOOCV, against 0.090 in the paper; 0.441 for nonDepCV against 0.630; and 0.137 for OOS against 0.158. The biases are 0.010, 0.006, 0.435 and 0.001, against 0.006, 0.002, 0.628 and −0.002. On the MA(1) DGP, 5-fold CV gives 0.089 against 0.102 and OOS 0.131 against 0.173.

The ordering of the procedures is reproduced in every panel: CV is more precise than OOS, and nonDepCV is the least precise and strongly biased upwards. The levels differ somewhat, as expected from independent simulations with randomly drawn coefficients. The conclusion of the paper (Section 7) is that CV is preferable to OOS when the models fit the data well.

## Interpretation of the replication (2/2) {h=724cf8cd}
Under misspecification the bias differs between the replication and the paper. On the seasonal AR(12) DGP the replication gives an MPAE of −3 for CV and −4 for OOS, both small relative to the level of about 100. The paper reports a larger negative bias for CV, −60 against −34; it describes its seasonal DGP only qualitatively, so the difference may come from the process rather than from the procedures.

A nonlinear model, estimated on 100 trials, gives the same ordering: an MLP with 3 lags on the AR(3) DGP has MAPAE 0.205 for CV against 0.230 for OOS, with biases 0.088 and 0.041. The practical rule is to use $K$-fold CV for flexible autoregressions whose errors are uncorrelated, and to check that condition on the residuals.

## Overlapping targets {h=033666d3}
The condition of @BergmeirHyndmanKoo2018 fails by construction when the targets overlap. Take as target the mean load of the next $h$ days,

$$ y^{(h)}_t = \frac{1}{h}\sum_{j=1}^{h} y_{t+j}, \qquad \mathrm{Cov}\left(y^{(h)}_t, y^{(h)}_{t+1}\right) \ne 0. $$ {#eq:overlap}

Neighbouring rows share $h - 1$ of their $h$ target days, so their targets are strongly correlated and the forecast errors of a correct model follow an MA($h-1$) process, not a martingale difference sequence.

Under random $K$-fold CV a test row then has training neighbours with almost the same target and almost the same inputs. The model can score well on the test row by reproducing its neighbours, and the CV error underestimates the error on genuinely new data.

## Purging and embargo {h=df85ee84}
Purging, as described by @LopezDePrado2018, Chapter 7, removes from the training set every row whose target overlaps a test target. With $\mathcal{V}_k$ the rows of test fold $k$ and $g$ a gap in days, the training set of fold $k$ is

$$ \mathcal{T}^{(g)}_k = \left\{ s \notin \mathcal{V}_k : \min_{t\in\mathcal{V}_k} |s - t| > g \right\}. $$ {#eq:purge}

A gap $g \ge h$ removes all target overlap between training and test rows.

The embargo removes, in addition, the rows right after each test block. Their inputs are computed from observations that lie in the test period, so they carry test information into training even when their targets do not overlap; inputs built from moving averages reach further back and need a larger gap. With blocked folds, contiguous test blocks, purging removes only rows at the edges of each block; with shuffled folds every test row has neighbours to remove.

## Purging and embargo around one test fold {h=f8265cfd}
For a contiguous test fold the training set of @eq:purge takes a simple form:

$$ \mathcal{T}_k = \left\{ t : t < \min\mathcal{V}_k - g \right\} \cup \left\{ t : t > \max\mathcal{V}_k + g \right\}, $$

where $\min\mathcal{V}_k$ and $\max\mathcal{V}_k$ are the first and last rows of the fold and $g$ is the gap in rows. The $g$ rows before the fold are purged and the $g$ rows after it are embargoed; the diagram shows the training rows in blue on both sides, the purged and embargoed rows in amber and the test fold in red.

The gap is chosen from the construction of the data. For $h$-step targets, $g \ge h$ ensures that no training target overlaps a test target. When the inputs are moving averages, the length of the longest input window is added, so that no training input contains an observation of the test period.

## Cross-validation of a 7-day-ahead model with overlapping targets {h=fc4792d9}
The figure applies these designs to the daily mean load. The development sample runs from 25 February 2023 to 24 December 2024, 669 rows, and the target of each row is the mean load of the next 7 days, so neighbouring targets share six days. The model is a random forest on the 7- and 28-day moving averages of the load and the load of the last day.

The red curve is the MAE estimated by shuffled 5-fold CV and the blue curve by blocked 5-fold CV, both as functions of the purge and embargo gap; the dashed green line is the error of a rolling-origin evaluation on the last year of the in-set, and the dotted line marks the gap equal to the horizon. The shuffled curve stops at a gap of 3 days, after which purging leaves too few training rows to fit the model.

@after
The strip on the right shows the rows of the first fold. Under shuffled folds the test rows are scattered over the whole sample, so even a small gap purges most of the training data; under blocked folds the test rows form one block and the gap removes only its edges. The readout gives the training rows that remain in each case.

## Interpretation of purging and embargo {h=63afc43a}
Shuffled 5-fold CV without a gap is far too optimistic: its MAE is 122 MW, 59% below the rolling-origin error on the last in-set year, 299 MW. Purging corrects it partly: a 1-day gap gives 191 MW and a 3-day gap 273 MW. But purging a shuffled CV removes almost all training rows: 535 rows per fold remain without a gap, 135 with a 3-day gap and 16 in the first fold with a 7-day gap, too few to fit the forest.

Blocked folds with a 7-day purge and embargo give an MAE of 253 MW with 524 training rows per fold. The remaining gap to the rolling-origin error, and the much larger error of the in-set model in 2025–2026, 358 MW, are not caused by overlap. They come from change over time, which no resampling of the development sample can reveal; only evaluation on later data does.

## Question for the room #3 {h=968681bb}
A practitioner tunes the hyper-parameters of a random forest for the load by random 5-fold CV. The question is whether this is legitimate.

The answer depends on the target and the inputs, and the previous frames give both cases: the theorem of @BergmeirHyndmanKoo2018 for one-step targets and the purging experiment for overlapping ones.

## Answer #3 {h=1253eaf3}
For one-step targets with uncorrelated errors, random 5-fold CV is legitimate: this is the result of @BergmeirHyndmanKoo2018, and the condition is checked by a Ljung–Box test on the CV residuals. For multi-day targets, or for inputs that overlap through moving averages, it is not: the folds must be blocked, with purging and embargo of at least $h$ rows plus the length of the longest input window.

In both cases tuning by CV is a model-selection step on the development sample. The final claim about the tuned model needs later test data: a rolling-origin evaluation on a period that played no role in tuning, as the 358 MW error of the in-set model on 2025–2026 illustrates.

## Recap: validation for dependent data {h=d6718889}
One holdout is one draw; on the load, four-week holdouts give MAE ratios from 0.62 to 1.30 around a rolling-origin value of 0.953. A rolling origin with origins fixed in advance averages over many draws. $K$-fold CV is valid for autoregressions with uncorrelated errors [@BergmeirHyndmanKoo2018], and the replication reproduces the ordering of their Table 1.

Overlapping targets require purging and embargo of at least the horizon [@LopezDePrado2018], preferably with blocked folds. A valid scheme still fails if information from after the origin enters the features, the pre-processing or the modelling choices; that is the subject of the next section.

## @end
The validation design determines which rows train the model and which rows score it. Rolling origins are the default; $K$-fold CV is a valid alternative for well-specified autoregressions, and blocked folds with purging and embargo are required when targets or inputs overlap. None of these designs removes the effect of change over time, which only later data reveal.

# Leakage
A correct validation design controls which rows train the model; it does not control what those rows contain. The fifth section defines leakage as the use of information that is not available at the forecast origin, shows a leaky pipeline on the load, classifies the forms leakage takes in time series, and examines two subtler cases on macroeconomic data: factors estimated on the full sample and revised data.

## Motivation and scope of the leakage analysis {h=4594b5df}
Information from after the origin can enter a forecast through four channels: the features, which may be computed from future observations; the pre-processing, which may be fitted on the whole sample; the modelling choices, which may be made on the test results; and the data themselves, which may be revised after the origin. Each channel bypasses the validation design of Section 4, because the rows used for training are correct while their content is not.

The section starts with a leaky version of a day-ahead load pipeline, then gives the definition and the taxonomy of leakage, and ends with two cases on FRED-MD and ALFRED data in which the leak is hard to see and its effect has no predictable sign.

## Clean and leaky day-ahead pipelines {h=7821ae31}
The figure compares five day-ahead forecasts of the load over 16 333 target hours from 1 January 2025 to 12 November 2026. The clean pipeline is a ridge regression for each target hour on inputs available at 23:00 of the previous day: the load 24, 48 and 168 hours before the target, the last observed load, hour and weekday dummies and a holiday flag. Its inputs are standardised with the mean and standard deviation of the training window.

The three leaky variants change one element each. The first standardises the inputs with the mean and standard deviation of the whole sample. The second and third add a moving average of 24 or 3 hours centred on the target hour, a feature that looks like smoothing but contains the target and the hours after it. The seasonal naive forecast with lag 168 is the reference.

@after
Widening the centred window from one to 24 hours dilutes the leak without removing it: at one hour the feature is the target itself and the error vanishes, and at every width up to 24 hours the leaky pipeline stays more accurate than the clean one. A wider window does not make the feature legitimate; it only makes the false gain smaller and therefore harder to recognise.

## Interpretation of the load pipelines {h=48b1feb1}
The clean pipeline is a real improvement: its MAE is 279 MW against 414 MW for the seasonal naive forecast, 32.6% lower, with every input available at the origin.

The centred moving averages produce false gains. With a 24-hour window the MAE falls to 256 MW, a further improvement that looks plausible; with a 3-hour window it falls to 34 MW, 91.8% below the seasonal naive forecast, because the 3-hour window contains the target itself. Full-sample scaling changes the MAE by 0.0003%. The leak is invisible here because a linear model with stable inputs is almost invariant to the scaling constants; it is still invalid, and with drifting inputs or nonlinear models it can matter.

## Definition of leakage {h=db49f3a8}
@KaufmanEtAl2012 define leakage as the use of information about the target that would not be legitimately available at prediction time. In the notation of Section 1, a leaky forecast is

$$ \hat y_{t+h|t} = f\left(\mathcal{F}_{t'}\right) \text{ with } t' > t \qquad \text{instead of} \qquad f\left(\mathcal{F}_t\right), $$ {#eq:leak}

where $\mathcal{F}_{t'}$ is an information set from after the origin, often the full sample $\mathcal{F}_T$. They distinguish two channels: leaking features, inputs that encode the target, and leaking training examples, test rows used for training.

@KapoorNarayanan2023 survey leakage across the sciences that use machine learning. They find 294 papers in 17 fields affected and organise the cases in a taxonomy of eight types. The next frame translates that taxonomy into the forms it takes in time-series forecasting.

## Taxonomy of leakage and its time-series forms {h=8d0c6968}
Each of the eight types of @KapoorNarayanan2023 has a time-series counterpart. The absence of a clean train–test split corresponds to using the test period during development. Pre-processing on training and test data together corresponds to full-sample scaling, detrending, decomposition or imputation. Feature selection on training and test data corresponds to choosing lags or variables on the whole sample. Duplicates correspond to overlapping windows that appear in both training and test data.

Illegitimate features correspond to centred moving averages and to aggregates of the target day. Temporal leakage corresponds to training data from after the cut-off, the risk of global models with different cut-offs across series. Non-independence between training and test data corresponds to overlapping targets without purging. Sampling bias in the test set corresponds to a test period chosen after seeing the results. Every row of the table is a check in the protocol of Section 6.

## Leakage as an information-set violation (1/2) {h=eb1f3233}
Two of the most common leaks can be written as violations of @eq:task. Full-sample scaling standardises an input with the statistics of the whole sample,

$$ \tilde x_s = \frac{x_s - \hat\mu_T}{\hat\sigma_T} \quad \text{instead of} \quad \tilde x_s = \frac{x_s - \hat\mu_t}{\hat\sigma_t}, \qquad s \le t, $$

where $\hat\mu_T$ and $\hat\sigma_T$ include the test period. The scaled input at time $s$ then depends on observations after the origin $t$.

A centred moving average of width $w$,

$$ \bar y^{c}_t = \frac{1}{w}\sum_{j=-\lfloor w/2\rfloor}^{\lceil w/2\rceil - 1} y_{t+j}, $$ {#eq:centred}

uses $y_{t+1}, \dots$, values after the time to which it is attached. Used as a feature for the target at $t$, it contains the target and its successors. The trailing average $\frac{1}{w}\sum_{j=0}^{w-1} y_{t-j}$ smooths the same series with legitimate information only; in pandas the difference is the argument `center=True`.

## Leakage as an information-set violation (2/2) {h=97e5389b}
Model selection on the test set is a leak of choices rather than of data:

$$ \hat m = \arg\min_m \mathrm{MAE}_{\mathrm{test}}(m) \;\Rightarrow\; \mathrm{MAE}_{\mathrm{test}}(\hat m) \text{ is biased downwards}, $$

where $m$ ranges over candidate models or hyper-parameters. The minimum of many noisy test errors is smaller than the expected error of the selected model, and the bias grows with the number of candidates.

Revised data leak through the vintage. With $y_s^{(v)}$ the value of period $s$ as published at date $v$, a real-time forecast uses $v \le t$, while a pseudo-out-of-sample forecast on today's database uses the latest vintage $v = T$. Foundation models add a further channel: benchmark series may be part of the pretraining corpus. GIFT-Eval provides a pretraining set from which its test series are excluded [@AksuEtAl2024]; contamination checks of this kind are the subject of Chapters 10 and 13.

## Diffusion indexes and industrial production {h=962143f1}
The first macroeconomic case uses the diffusion-index model of @StockWatson2002:

$$ y^{h}_{t+h} = \alpha_h + \beta_h'\hat F_t + \sum_{j=0}^{p-1}\gamma_{hj}\,\Delta y_{t-j} + u_{t+h}. $$ {#eq:di}

The target $y^h_{t+h} = \frac{1200}{h}\ln(\mathrm{IP}_{t+h}/\mathrm{IP}_t)$ is the annualised growth of industrial production (IP) over $h$ months; $\hat F_t$ are $k$ principal-component factors of a large panel and $\Delta y_t$ is monthly IP growth. @eq:di is a direct forecast in the sense of Section 1, one regression per horizon.

The benchmark is the same regression without factors, an autoregression. Here the panel is FRED-MD with 88 series, with $k = 3$ factors and $p = 3$ lags, estimated on an expanding window.

## Recursive and full-sample factors {h=a6b0c294}
The clean version estimates the factors at each origin from data up to that origin:

$$ \hat F_s^{(t)} = \hat\Lambda_t'\tilde X_s, \quad s \le t, \qquad \hat\Lambda_t = \text{first } k \text{ eigenvectors of } \tfrac{1}{t}\textstyle\sum_{s\le t}\tilde X_s\tilde X_s', $$

where $\tilde X_s$ is the panel standardised with means and variances up to $t$ and $\hat\Lambda_t$ are the loadings. The leaky version runs one principal component analysis (PCA) on the full sample, $\hat F_s^{(T)} = \hat\Lambda_T'\tilde X_s^{(T)}$, so that the loadings and the standardisation use data up to 2026.

The full-sample version is simpler and gives one set of factors for all origins. The forecasts are evaluated for targets from January 2000 to September 2026, at horizons of 1, 6 and 12 months.

## Diffusion-index forecasts of industrial production {h=d1f65957}
The figure reports the mean squared error (MSE) of the factor model relative to the autoregressive benchmark, over 321 targets from January 2000 to September 2026. Values above 1 mean that the factors make the forecast worse. Green bars use factors re-estimated at each origin, red bars factors from the full-sample PCA.

@after
Moving the end of the evaluation sample shows how much the result depends on the period. Up to 2019 the factor model is close to the benchmark at one month; once the pandemic months enter the sample, the relative MSE jumps at every horizon. The two versions of the factors move together, and their order is not the same at every horizon.

## Interpretation of the diffusion indexes {h=b5ee39f5}
The recursive and full-sample factors give similar numbers. Over the whole sample the relative MSE is 1.43, 1.73 and 1.58 with recursive factors and 1.42, 1.70 and 1.61 with full-sample factors, at $h = 1$, 6 and 12 months. For targets up to 2019 the values are 0.99, 1.24 and 1.22, and 0.98, 1.20 and 1.28.

In this setting the factors at best tie with the autoregressive benchmark: at $h = 1$ up to 2019; they are worse at longer horizons and once the pandemic months enter the evaluation. The leak moves the result by a few per cent, and not in one direction: the full-sample factors look better at 1 and 6 months and worse at 12. A leak is a bias of unknown sign. A pipeline that does not improve when leaked information is added has not thereby been shown to be clean.

## Revised data and real-time vintages {h=63f5859a}
Macroeconomic data are published with a lag and revised later. @CroushoreStark2001 organise them as a real-time data set,

$$ y_s^{(v)}: \text{ value of period } s \text{ as published at date } v, \qquad v \ge s, $$ {#eq:vintage}

so that a forecast made at $t$ can only use $\{y_s^{(t)}: s \le t\}$, the vintage of date $t$. A pseudo-out-of-sample evaluation instead uses $y_s^{(T)}$, the latest vintage, which contains revisions the forecaster could not see.

The exercise compares the two for an AR(3) model of monthly IP growth. At each of 84 quarterly vintage dates from ALFRED, from 1 January 2005 to 1 October 2025, the model is estimated on the vintage of that date and forecasts the first month not yet published; the same model is estimated on the latest data up to the same month. Both forecasts are scored against the latest value of the target month.

## Real-time and pseudo-out-of-sample forecast errors {h=2800aad2}
The figure plots the errors of the two forecasts by vintage date. The real-time forecast, in red, uses the data as they were published at the vintage date; the pseudo-out-of-sample forecast, in blue, uses the latest data for the same months. The two series of errors are close to each other almost everywhere; the large spikes belong to the 2020 shock.

@after
Moving the last vintage included in the RMSE shows that the conclusion depends on whether the 2020 shock is in the sample: with vintages up to 2019 the real-time error is clearly the larger one, and once 2020 enters, the shock dominates both RMSEs and the difference disappears.

## Interpretation of the real-time exercise {h=38f9f19d}
The 2020 shock dominates both error series. Over all vintages the RMSE is 15.66 for the real-time forecasts and 15.65 for the forecasts on the latest data, in percentage points of annualised growth. Before 2020 the real-time error is larger: 9.61 against 9.31, 3.3% larger. A pseudo-out-of-sample evaluation therefore overstates the accuracy that a forecaster could have achieved.

The revisions are large relative to the signal. The last published monthly growth rate is revised by 3.77 points on average, and by 13.1 points at most, for February 2021, while the standard deviation of monthly growth is 15.0. A model evaluated on revised data is evaluated on a cleaner series than the one it would have to forecast.

## Recap: leakage {h=b06ff06e}
Leakage, in the definition of @KaufmanEtAl2012 and the survey of @KapoorNarayanan2023, is the use of information not available at prediction time. It enters through features, training rows, pre-processing, modelling choices and data vintages. Centred features produce spectacular false gains: on the load, a real gain of 32.6% becomes 91.8% with a centred 3-hour mean.

Other leaks move results in either direction and by small amounts, as the full-sample factors and the revised data show; they cannot be detected from the results and must be prevented by construction. The protocol of the next section turns the four previous sections into rules that do this.

## @end
Every leak in this section is a violation of @eq:task: a feature, a scaling constant, a factor loading, a model choice or a data value that depends on information after the origin. The audit that finds them is an audit of time stamps, carried out on the pipeline rather than on its results.

# The AITS backtest protocol
The sixth section writes the answers of the previous sections as a protocol. It lists what is registered before any model is fitted, what is decided on training data only, and what is reported; every chapter, seminar and project of the course follows it.

## Motivation and scope of the backtest protocol {h=2d52e328}
A forecasting claim is checkable when another researcher can reproduce the comparison and verify that no choice depended on the test results. The protocol collects the conditions that make this possible: the task of Section 1, the baselines of Section 2, the measures of Section 3, the validation design of Section 4 and the leakage rules of Section 5.

The protocol is applied throughout the course. Every chapter reports its results under it, every seminar exercise that evaluates a forecaster uses it, and the projects are pre-registered with it.

## The AITS backtest protocol (1/2) {h=2afff8df}
Before any model is fitted, the following are registered: the target, its frequency and the information set; the horizons $1, \dots, H$ and the set of origins $\mathcal{O}$; the test period; the baselines, at least the naive forecast and the seasonal naive forecast for every relevant period; and the error measures together with their aggregation across series. These choices define the comparison and cannot be revised after the results are seen.

Everything else is decided on training data only: features, scaling, imputation, hyper-parameters and the choice of model, including the scales of MASE and RMSSE. The validation design is part of this group: the window type, the refit frequency and the gap, which covers both publication lags and the purging and embargo of overlapping targets.

## The AITS backtest protocol (2/2) {h=679a6763}
The report gives per-horizon tables and averages over origins, relative errors against the baselines aggregated by geometric means, and the number of models tried. The number of models matters because selection among many candidates biases the best test error downwards, as Section 5 showed; a statistical comparison, with the Diebold–Mariano test and the model confidence set of Chapter 13, accounts for it.

Foundation models add one rule. Before any zero-shot comparison, the overlap between the evaluation data and the pretraining data is checked, following Chapters 10 and 13; a zero-shot result on series the model has seen during pretraining is not out of sample.

## The backtest harness of the course {h=73a2c3ab}
The protocol is implemented in the backtest harness of the course. The function `origins(n, first, step, H)` fixes the origins in advance, and `backtest(y, models, origins, H, window, size, refit_every, gap, m)` evaluates any set of models on them, with an expanding or sliding window, a refit frequency and a gap. A model is any object with the methods `fit(y_train)` and `predict(history, H)`, so baselines, statistical models and neural networks are evaluated by the same code.

The harness provides the baselines `Mean`, `Naive`, `SeasonalNaive(m)` and `Drift`, the summaries `summary` and `per_horizon` with MAE, RMSE, MAPE, sMAPE, MASE and RMSSE, and `relative`, which returns the geometric and arithmetic means of the relative MAE. Its output has one row per model, origin and horizon, with the target, the forecast and the training-window scales of MASE and RMSSE, so every number in a report can be recomputed from it.

## Common pitfalls in forecast evaluation {h=315e71a6}
@HewamalageAckermannBergmeir2023 list the pitfalls that recur in published forecast evaluations: benchmarks that are missing or too weak; error measures that are undefined for the data, or summaries that mix scales; leakage through pre-processing, features or overlapping windows; a single test split, or non-stationary test periods summarised by one number; and conclusions drawn from many comparisons without a statistical test.

Each pitfall corresponds to one line of the protocol: the registered baselines, the registered measures and aggregation, the training-only decisions, the rolling origin with per-horizon reporting, and the report of the number of models together with a statistical comparison.

## Recap: the backtest protocol {h=42fd0fac}
The protocol fixes the task, the origins, the horizons, the baselines and the measures first; makes every other choice on training data; and reports per horizon, against the baselines, with the number of models tried. It is short because each rule answers one failure mode documented in the previous sections.

The same rules apply when the pipeline is not written by the researcher. The last section asks how they apply when an AI assistant writes the code.

## @end
The protocol is the operational form of the chapter's question. A result produced under it can be checked; a result that violates one of its rules may still be correct, but it is not evidence until the violation is removed.

# AI for scientific discovery
The last section applies the chapter to its own open question: how large published machine-learning gains in forecasting are once they are re-evaluated without leakage, and how an AI assistant can speed up such a re-evaluation without becoming a new source of error.

## Open question: ML gains without leakage {h=5ae6346e}
How large are published machine-learning forecasting gains under leakage-free evaluation? Outside forecasting the question has been studied systematically: @KapoorNarayanan2023 found leakage that invalidates results in hundreds of papers. In forecasting the forms of leakage are temporal, a centred window or a full-sample scaling step, and they are often invisible in the paper, which reports the accuracy but not the time stamps of the inputs.

An answer requires re-running published pipelines under the protocol of Section 6. This is laborious work of reconstruction and replication; an AI assistant can speed it up, provided the human checks every step.

## AI assistants in the research workflow {h=f418ca41}
The loop has four stages. For the literature, an assistant can be asked to "list papers that forecast hourly electricity load with ML and report MAPE below 2%; give DOIs", and every DOI it returns is checked on Crossref for title, authors and year.

For hypotheses and code, prompts such as "mark every feature in this list that uses data after the forecast origin" and "write a scikit-learn pipeline with the paper's split and a second one with rolling origins" produce a first audit and a first implementation. For robustness and critique, "which choices in this pipeline were made on the test data?" directs the assistant at the choices of Section 5. For the report, the assistant drafts and the researcher verifies every claim, number and reference line by line.

## Checks done by the researcher {h=5f2ebba6}
The human checks the time stamp of every input. The patterns to look for in code are concrete: `center=True` in a rolling window, `fit_transform` applied to the full data frame, `shuffle=True` in a splitter, and backward-fill imputation, which copies future values into the past. Each of them is a leak of Section 5 in one line of code.

The human also checks the numbers and the design. Every reported number is reproduced by code, never taken from the assistant's text. The origins, horizons and baselines must have been fixed before the results, and the number of variants tried must be recorded: asking an assistant for many variants and keeping the best is selection on the test set.

## Mini-case: audit of an assistant-written pipeline {h=89509791}
The mini-case is a constructed example. Suppose an assistant, asked for "a strong day-ahead model for the Romanian load", returns a pipeline that adds a centred smoothed load feature and scales all data at once. The audit on the course data quantifies both leaks: with a centred 3-hour mean the MAE is 34 MW, against 279 MW for the clean pipeline and 414 MW for the seasonal naive forecast; the full-sample scaling changes the MAE by 0.0003%, invisible in the result and still a leak.

The validation scheme is audited in the same way. If the pipeline tunes a 7-day-ahead model by shuffled 5-fold CV, the estimated error is 122 MW; blocked CV with a 7-day purge and embargo gives 253 MW. The two leaks and the invalid scheme together would turn a modest model into a spectacular one, and the results alone would not reveal it; the audit of time stamps does.

## Project idea {h=8191e55a}
The project re-evaluates a published machine-learning study of load or price forecasting under the AITS protocol. The pipeline is reconstructed and the time stamp of every input is listed; the model is re-evaluated on rolling origins, against seasonal naive baselines, with MASE and the geometric mean of the relative MAE per horizon; and the gain is reported before and after removing each leak.

The doctoral extension develops a leakage test: a comparison of errors on shuffled folds and on blocked, purged folds, with its distribution under the null of no leakage calibrated by simulation, as in the Monte Carlo design of @BergmeirHyndmanKoo2018. The data are the Romanian load and prices from Energy-Charts, and FRED-MD with ALFRED vintages for macroeconomic targets.

## Key takeaways {h=47562a2a}
A forecasting claim needs a task, a baseline, a loss and a validation design, all fixed in advance. The seasonal naive forecast with the right period is a strong null: on the Romanian load, lag 168 has a MASE of 0.953. Scaled measures and geometric means of relative errors are the defaults; percentage measures fail near zero, and the sMAPE is bounded and asymmetric.

$K$-fold CV suits well-specified autoregressions, while overlapping targets need purging and embargo, preferably with blocked folds. Leakage is a bias of unknown sign: a centred feature produced a false gain of 91.8% on the load, while full-sample factors moved the macroeconomic results by a few per cent in either direction. The time stamp of every input is audited.
