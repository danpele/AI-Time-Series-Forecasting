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

The running example is the day-ahead forecast of the Romanian hourly electricity load, issued at noon of the previous day. A ridge regression on lagged load and calendar dummies has a mean absolute error (MAE) of 311 MW over 16 333 target hours, 24.9% below the 414 MW of the seasonal naive forecast that copies the same hour one week earlier. Adding a moving average of three hours centred on the target hour lowers the error to 34 MW, a gain of 91.8%. The second number is produced by the same model class, the same forecast days and the same error measure; it is false because the centred average contains the target. Nothing in the reported accuracy distinguishes the two pipelines; only an audit of the information used at each issue time does.

The chapter therefore treats evaluation as part of the method. It defines the forecasting task, the baselines that form the null hypothesis, the error measures and their aggregation, the validation designs that are valid for dependent data and the forms of leakage that invalidate them, and it ends with the backtest protocol that every later chapter, seminar and project uses. The statistical comparison of forecasters, Diebold–Mariano tests and model confidence sets, is left to Chapter 13 and to ATS, Chapter 1.

@chart leak-load
Day-ahead MAE of the seasonal naive forecast (lag 168 hours), a clean ridge pipeline and three leaky variants on the Romanian load, forecasts issued at 12:00 of the previous day for 1 January 2025 to 12 November 2026: full-sample scaling and moving averages of 24 and 3 hours centred on the target hour.

@goals
- **Specify** a forecasting task completely: target, information set, issue time, horizon, frequency and type of forecast.
- **Choose** between recursive, direct and multiple-output multi-step strategies and explain the bias–variance trade-off.
- **Compute** seasonal and non-seasonal baselines and scaled and relative error measures, and aggregate relative errors with geometric means.
- **Evaluate** forecasts on dependent data with rolling origins, decide when $K$-fold cross-validation is valid, and purge and embargo overlapping targets.
- **Audit** a pipeline for leakage through features, pre-processing, model selection and data vintages, and apply the course protocol.

@plan
- The forecasting task | The weekly cycle and the autocorrelation of the load; information set, issue time and horizon; point, quantile and density targets; recursive, direct and MIMO strategies.
- Baselines as the null hypothesis | Mean, naive, seasonal naive and drift forecasts on the hourly and daily load, and what beating a weak baseline shows.
- Definitions and pathologies of error measures | Scale-dependent, percentage, relative and scaled measures, the rankings they produce, their aggregation, and the functional each loss rewards.
- Validation for dependent data | Holdout and rolling origin, the validity of $K$-fold CV for autoregressions, purging and embargo of overlapping targets.
- Leakage | Definition and taxonomy, a leaky load pipeline and real-time data vintages.
- The AITS backtest protocol | The rules registered before fitting, decided on training data and reported in every chapter.
- AI for scientific discovery | Re-evaluation of published forecasting gains under the protocol, with an AI assistant and a human audit.
- Conclusions | The answers of the chapter, section by section, and the link to Chapter 2.

## Today's question {h=61e16d66}
The question of the chapter is when a forecasting result counts as evidence. A table of accuracy numbers becomes evidence about a method only when four elements are fixed before the model is fitted: the task, which states what is forecast from which information and for which horizons; the baseline, the simple forecast the method must beat; the loss, which states how an error is measured and aggregated; and the validation design, which states on which observations the loss is computed. If any of the four is chosen after the results are seen, the reported number is conditional on that choice and its sampling properties are unknown.

The answer the chapter develops is a backtest protocol. Origins, horizons, baselines and error measures are registered in advance; every other choice, from the features to the hyper-parameters, is made on training data only. The protocol does not by itself decide whether one forecaster is significantly better than another. That question, which needs the Diebold–Mariano test and the model confidence set, is treated in ATS, Chapter 1 and in Chapter 13 of this course; this chapter uses only one confidence interval of a mean loss difference, in the application of Section 6. Here the concern is that the numbers entering such a test are valid in the first place.

## Roadmap of the chapter {h=6eb3d72c}
The chapter follows the order in which a forecasting claim is constructed. The task comes first, because every later element is defined relative to it: the baselines are computed on the task's issue times and horizons, the loss is evaluated on its targets, and the validation design reproduces its information set. The null hypothesis, the loss and the validation design then form the comparison itself.

The next two steps protect the comparison. Leakage is the general name for information from after the forecast origin entering a pipeline, and it can invalidate an otherwise correct design. The protocol of Section 6 collects the rules of the previous sections into a list applied in every chapter. The seventh section asks how the same rules apply when an AI assistant writes the pipeline, and the conclusions close the chapter.

## Prerequisites for Today (1/2) {h=8717756a}
The chapter assumes the forecast-error notation of TSA, Chapter 4. The error of the forecast made at origin $t$ for time $t+h$ is $e_{t+h} = y_{t+h} - \hat y_{t+h|t}$; the mean absolute error, the root mean squared error and the mean absolute percentage error summarise these errors, and the mean absolute scaled error divides the MAE by the in-sample error of a naive forecast. Section 3 revisits all of them, with their failure modes.

The autoregressive and moving-average processes of TSA, Chapter 2 appear as data-generating processes in the cross-validation study of Section 4 and as the processes for which simple baselines are optimal in Section 2. An AR($p$) process regresses $y_t$ on its own $p$ lags plus white noise; an MA(1) process adds the previous shock with weight $\theta$ and is invertible if $|\theta| < 1$.

## Prerequisites for Today (2/2) {h=d007668c}
The machine-learning tools are those of scikit-learn: pipelines, $K$-fold splitters, ridge regression and random forests. A `Pipeline` fits its pre-processing steps and its model on the same training rows; this property is what makes it the natural guard against the pre-processing leaks of Section 5, provided the training rows themselves respect time.

$K$-fold cross-validation (CV) splits the rows into $K$ folds, fits on $K-1$ of them and scores on the remaining fold; leave-one-out CV (LOOCV) is the case in which every row is its own fold.

## Learning outcomes {h=8342d3a3}
The outcomes are operational. A reader who has worked through the chapter can write down a forecasting task with all of its elements, choose a multi-step strategy and justify the choice by the bias–variance argument, and report baselines and error measures that are defined for the data at hand and aggregated without bias.

On the validation side, the reader can design a rolling-origin evaluation, state the condition under which $K$-fold CV is valid for an autoregression, and choose a purge and embargo gap for overlapping targets. Finally, the reader can audit a pipeline for leakage by checking the time stamp of every input, every pre-processing step, every model choice and every data vintage against the forecast origin.

## Data used in this chapter {h=94fa8992}
The main series is the hourly electricity load of Romania from 1 January 2023 to 12 November 2026, published on the ENTSO-E transparency platform and redistributed by Energy-Charts (Fraunhofer ISE). The source reports quarter-hour values; they are averaged within each local hour, and the days of the daylight-saving changes are mapped to 24 hours, so that every day has exactly 24 values. The load is used for the baselines, the multi-step strategies, the validation designs and the leakage experiments. The day-ahead load forecast of the system operator, from the same source, covers 1 January 2025 to 12 November 2026 and is the comparator of the foundation models in Section 6.

The macroeconomic examples use FRED-MD, the monthly US panel of @McCrackenNg2016, in its vintage of October 2026, and the real-time vintages of US industrial production from ALFRED. The Monte Carlo study of Section 4 simulates AR(3), MA(1) and seasonal AR(12) series with the design of @BergmeirHyndmanKoo2018. All sources are public and need no account or key.

## Reading and tools {h=c7941e39}
Two surveys frame the chapter. @PetropoulosEtAl2022 review the forecasting process from problem definition to deployment, and @HewamalageAckermannBergmeir2023 list the pitfalls of forecast evaluation that the protocol of Section 6 is designed to avoid. @Tashman2000 remains the reference for out-of-sample tests of forecasting accuracy, including the rolling origin.

Chapter 5 of @HyndmanAthanasopoulos2021, the forecaster's toolbox, covers the baselines and accuracy measures at textbook level. The code of the chapter is in the Quantlets folder Ch_01, and the lecture notebook runs the same computations in Google Colab.

## History of forecasting and forecast verification (1/2) {h=b6fe4cf8}
Public forecasting began as a response to a loss. In October 1859 a gale off Anglesey sank the steam clipper *Royal Charter* together with many other ships, and the disaster led Robert FitzRoy, head of the Meteorological Department of the Board of Trade, to organise a storm-warning service based on observations sent by telegraph. The warnings started in February 1861, and from 1 August 1861 FitzRoy's daily forecasts were printed in *The Times*.

The forecasts were judged by their errors. Wrong forecasts were criticised in the press and in Parliament, and the public forecasts ended in May 1866, a year after FitzRoy's death. The episode shows the point of view of this chapter: a forecasting service is judged by its record rather than by its method, and a record is informative only when it is compared with a stated alternative, such as the forecast that tomorrow resembles today.

## History of forecasting and forecast verification (2/2) {h=5a54af29}
In 1922 @Richardson1922 computed a forecast by integrating the equations of motion by hand for a single six-hour step. The predicted change in surface pressure was far larger than any change ever observed. The diagnosis came later: the initial data were not balanced, so errors in the observed winds dominated the computed tendency. The method was sound; the inputs and the verification of the output exposed the problem.

The first forecast computed by a machine followed in 1950, when @CharneyFjortoftVonNeumann1950 integrated a filtered barotropic model on the ENIAC computer. In the preface to his book Richardson had already anticipated this development, writing that one day it might be possible to advance the computations faster than the weather advances, "But that is a dream."

# The forecasting task
The first section defines what is being forecast. A task consists of a target variable at a given frequency, a set of horizons, the information available at each forecast origin and the form of the forecast. Everything that follows in the chapter, from the baselines to the leakage audit, refers back to these elements, so they are fixed first.

## Elements of a forecasting task {h=4533decb}
A forecasting task answers three questions: which variable is forecast, at which frequency and for which horizons; what information is available at the moment the forecast is made; and whether the forecast is a single number, a quantile or a whole distribution. A claim that a method "forecasts load well" is untestable until all three are stated, because the same method can be excellent one hour ahead and poor one day ahead, or accurate for the median and poorly calibrated for the upper quantiles.

The running example of the chapter is the day-ahead forecast of the Romanian hourly load: 24 hourly values of the next day, produced once a day. This is the standard task of transmission system operators and of participants in the day-ahead electricity market, and its errors have a direct economic cost.

## Romanian hourly electricity load {h=e9a8dfd1}
The figure summarises 1 412 days of the series. The left panel shows the daily mean load from 1 January 2023 to 12 November 2026, with the public holidays marked in red; the right panel shows the average hourly profile of three types of day: working days, Saturdays, and Sundays together with public holidays. The live version lets the profile be computed for each year separately.

Three features are visible before any model is fitted: an annual cycle with winter maxima and spring and autumn minima, a level that drifts between years, and holidays that fall below the surrounding working days. The daily profiles differ in level and in shape, which means that a forecast must know the type of the target day.

@after
Moving the year changes the profiles only slightly: the shape of the working-day profile, with a morning rise and an evening peak, is stable, while the level follows the annual means. The autocorrelations in the readout are computed on the whole hourly sample and do not depend on the selected year.

## Interpretation of the load data {h=e67024b7}
The mean load over the sample is 6.06 GW. The maximum, 9.21 GW, occurred on 21 January 2026 at 09:00, and the minimum, 2.55 GW, on 20 April 2025 at 14:00. The annual means fall from 6.09 GW in 2023 to 5.82 GW in 2026 so far, so the level is not constant and a training window that is too long carries an outdated level into the forecast.

Three seasonal cycles overlap. The daily cycle of working days has two peaks, the evening peak reaching 7.37 GW on average. The weekly cycle separates working days from the weekend: Sunday and holiday load is 16% below working-day load. The annual cycle has a winter maximum and minima in spring and autumn. A baseline that ignores any of these cycles leaves a predictable part of the variation in its errors.

## Weekly pattern of the load {h=c45257d5}
The figure averages the load by hour of the week over 159 weeks that contain no public holiday, so that the calendar effects of holidays do not blur the regular cycle. The line is the mean for each of the 168 hours of the week, from Monday 00:00 to Sunday 23:00, and the shaded band covers the 10% to 90% quantiles of the same hour across weeks.

The five working days repeat almost the same daily profile, with a night minimum, a rise in the morning and a peak in the evening. Saturday is lower, and Sunday lower still, with a midday trough. The width of the band shows how much a single week can differ from the average one; the band contains winter and summer weeks alike.

@after
Restricting the weeks to one year moves the level of the profile with the annual mean while its shape hardly changes. The weekly maximum stays on a working-day evening at 20:00, while the weekly minimum moves between Sunday around noon and, in 2023, the night after Sunday.

## Mean load by day of the week {h=6b13d4f5}
The table turns the weekly profile into one number per day. For weekday $j$, the mean $\bar y_j$ averages the load over $\mathcal{D}_j$, all hours of that weekday that are not public holidays, and the difference $\Delta_j$ expresses it in per cent of the working-day mean $\bar y_{\mathrm{wd}} = 6.32$ GW, the mean of Monday to Friday. Public holidays form a separate row.

The working days lie between 6.22 GW on Monday and 6.37 GW on Thursday. Saturday is 8.8% and Sunday 16.4% below the working-day mean, and a public holiday, at 5.29 GW, is 16.3% below it: in terms of load a holiday is a Sunday, whatever the day of the week on which it falls.

## Interpretation of the weekly pattern {h=9aff8776}
Tuesday to Friday are within 1% of the working-day mean, so for a forecaster they are interchangeable: the load of one of them is a good guide to the load of the next. Monday is 1.5% lower, and the reason is visible in the profile: its night hours continue the low level of Sunday, and the morning rise starts from there.

The weekend and the holidays form a second regime, 8.8% below the working days on Saturday and 16.4% below on Sunday and 16.3% on public holidays. The average week reaches its highest value, 7.44 GW, on Wednesday at 20:00 and its lowest, 4.72 GW, on Sunday at 12:00. A forecast that copies a value from a different regime, a Sunday into a Monday or an ordinary Thursday into a holiday, starts with an error of the order of the gap between the two.

## Sample autocorrelation {h=2f536969}
The sample autocovariance at lag $k$ averages the products of deviations from the mean $k$ hours apart,

$$ \hat\gamma_k = \frac{1}{n}\sum_{t=k+1}^{n}(y_t - \bar y)(y_{t-k} - \bar y), \qquad r_k = \frac{\hat\gamma_k}{\hat\gamma_0}, $$

and the sample autocorrelation $r_k$ divides it by the sample variance $\hat\gamma_0$. The divisor is $n$ at every lag, as in TSA, Chapter 1, which keeps the sequence of autocorrelations positive semi-definite.

On the Romanian load $n = 33\,888$ hours, $\bar y = 6.060$ GW and $\hat\gamma_0 = 1.057$ GW². The autocovariance one day apart is 0.867 GW², so $r_{24} = 0.867/1.057 = 0.82$; one week apart it is 0.898 GW², so $r_{168} = 0.85$. For white noise the sample autocorrelations lie within $\pm 1.96/\sqrt{n} = \pm 0.011$ with probability of about 95%; the band is so narrow here that almost every lag of the load lies outside it.

## Autocorrelation of the hourly load {h=72f37e06}
The left panel shows $r_k$ of the load for lags from 1 to 504 hours, three weeks; the right panel shows the same for the weekly difference $d_t = y_t - y_{t-168}$, the error of the seasonal naive forecast with lag 168. The red dots mark the lags 24, 168 and 336, and the shaded band is the white-noise band of the previous frame.

The left panel is a wave with peaks at every multiple of 24 hours and higher peaks at the multiples of 168. The right panel shows what remains after the weekly copy: dependence at short lags, which decays over the first days, and a negative value at lag 168.

@after
Switching to the daily difference $y_t - y_{t-24}$ shows the complementary picture: the daily copy leaves a strong weekly structure in its errors, because it copies Sunday into Monday and Friday into Saturday.

## Interpretation of the autocorrelations {h=7c5059b8}
The load is strongly persistent from one hour to the next, $r_1 = 0.96$, and the dependence oscillates with the day: $r_{24} = 0.82$ and $r_{48} = 0.67$ at the daily peaks, $r_6 = 0.37$ and $r_{12} = 0.42$ in the troughs between them, where the hours compared lie in different parts of the daily cycle.

Among the daily peaks the weekly lag is the highest: $r_{168} = 0.85$, above its neighbours $r_{167} = r_{169} = 0.81$. The value one week earlier comes from the same hour and from the same type of day, while the value one day earlier comes from a different type of day on Mondays and Saturdays. The weekly peaks decay slowly, $r_{336} = 0.77$ and $r_{504} = 0.74$, following the drift of the level over the year.

The weekly difference removes the weekly cycle but not the short-term dependence: its autocorrelation is $+0.97$ at lag 1 and $+0.65$ at lag 24, so the errors of the seasonal naive forecast come in long runs of the same sign. At lag 168 it is $-0.24$. The sign follows from the construction: a shock at time $t$ enters $d_t$ with a positive sign and $d_{t+168}$, through the term $-y_t$, with a negative one.

## Implications for the forecast {h=a006f9b1}
The autocorrelations point to two seasonal lags as candidate forecasts: lag 24, which copies yesterday, and lag 168, which copies the same hour of the previous week. The first is more recent, the second matches the type of day; which effect dominates is an empirical question, and Section 2 answers it with both lags as baselines.

The calendar breaks the weekly pattern. The sample contains 61 public holidays, on which the load resembles a Sunday whatever the weekday. A forecast that copies the previous week fails on a holiday, and fails again one week later, when it copies the holiday into an ordinary day. Since the weekday and the holiday status of the target day are known in advance, they belong to the information set, and a forecast can condition on them.

## The Romanian transmission grid {h=3f09de41}
The series measures the total electricity consumption covered by the grid. It is published per quarter-hour on the ENTSO-E transparency platform, the common reporting platform of European transmission system operators, and collected and redistributed by Energy-Charts of Fraunhofer ISE.

The economic reason for forecasting it is the organisation of the market. Generation is scheduled one day ahead in the day-ahead market, and the deviations between scheduled and actual load are balanced in real time at a cost. A long, clean and strongly seasonal series whose errors carry a direct cost makes the hourly load a good benchmark for the methods of the course.

## Information set, origin and horizon {h=dbb42f7f}
A point forecast is a function of the information available at the origin:

$$ \hat y_{t+h|t} = f\left(\mathcal{F}_t\right), \qquad h = 1, \dots, H. $$ {#eq:task}

Here $t$ is the forecast origin, $h$ the horizon, $H$ the largest horizon and $\mathcal{F}_t$ the information set: all data *published* up to time $t$. The forecasting rule $f$ is the object being evaluated, and @eq:task makes explicit that its input is the set of values published by the origin; the final data file may contain later revisions.

The distinction between publication time and time stamp is the source of most leakage in Section 5. A day-ahead load forecast is issued at 12:00 of the previous day. The last complete hour is then 11:00–12:00, and the load of the afternoon and evening of that day is not yet observed. The origin of the day-ahead task is therefore the issue time, and the 24 target hours of the next day lie 13 to 36 hours ahead of it. Macroeconomic data are harder still: they are published with a lag and revised afterwards, so the value of a month stored in today's database is not the value that was known at the time.

## Forecast targets: point, quantile, density {h=8651eed4}
A forecast reports a functional of the predictive distribution

$$ F_{t+h|t}(y) = P\left(y_{t+h} \le y \mid \mathcal{F}_t\right), $$ {#eq:predictive}

the conditional distribution of the target given the information set. A point forecast reports one number from this distribution, usually the conditional mean $\mathbb{E}(y_{t+h}\mid\mathcal{F}_t)$ or the median $F^{-1}_{t+h|t}(0.5)$. A quantile forecast reports $q_\tau = F^{-1}_{t+h|t}(\tau)$ for a level $\tau \in (0,1)$, and a prediction interval is a pair of quantiles. A density forecast reports the whole of $F_{t+h|t}$.

The choice of functional is part of the task, because different losses reward different functionals; Section 3 makes this precise. This chapter treats point forecasts. Probabilistic forecasts and their proper scoring rules are the subject of Chapter 4, and conformal prediction intervals of Chapter 5.

## Recursive multi-step strategy {h=41762373}
When $H > 1$, a one-step model can be used for every horizon by feeding its own forecasts back as inputs:

$$ \hat y_{t+h|t} = g\left(\tilde y_{t+h-1}, \dots, \tilde y_{t+h-p}; \hat\theta\right), \qquad \tilde y_s = \begin{cases} y_s, & s \le t,\\ \hat y_{s|t}, & s > t. \end{cases} $$ {#eq:recursive}

The model $g$ has $p$ lags and parameters $\theta$ estimated by minimising one-step errors. At horizon $h$, the inputs $\tilde y_s$ are observations where they are known and earlier forecasts where they are not. The recursive forecast is therefore the $h$-step forecast implied by the one-step model.

Its weakness follows from the construction. If $g$ is misspecified, its one-step error is not only noise but also a systematic component, and that component is fed back as an input at the next step. The bias can compound with the horizon, so that a model with a good one-step fit produces poor forecasts at the end of the day.

## Direct multi-step strategy {h=065752df}
The direct strategy fits a separate model to each horizon:

$$ y_{t+h} = g_h\left(y_t, \dots, y_{t-p+1}; \theta_h\right) + u_{t+h}, \qquad h = 1, \dots, H. $$ {#eq:direct}

Each $g_h$ is estimated by minimising $h$-step errors on the training sample, and it uses only observed values as inputs. The error $u_{t+h}$ is the $h$-step forecast error, which is a moving average of order $h-1$ even when the model is correct, because consecutive $h$-step targets share $h-1$ future shocks. This affects the standard errors of $\theta_h$, not the consistency of the estimates.

The direct forecast is the best $h$-step predictor within the model class, whatever the one-step dynamics; no forecast is fed back, so a misspecified one-step model does not propagate its bias. The cost is $H$ separate estimations, each of which ignores the restrictions that a correct dynamic model would impose across horizons; with a correct model these restrictions carry information, and ignoring them raises the variance of the forecasts.

## Multiple-output strategy (MIMO) {h=b82909d3}
A multiple-input multiple-output (MIMO) model returns the whole vector of horizons at once:

$$ \left(\hat y_{t+1|t}, \dots, \hat y_{t+H|t}\right) = G\left(y_t, \dots, y_{t-p+1}; \Theta\right). $$ {#eq:mimo}

The map $G$ takes $p$ lags to $H$ outputs with a shared parameter set $\Theta$. For linear least squares with the same inputs at every horizon, the multivariate least-squares problem separates by column: each column of $\hat\Theta$ is the direct estimate $\hat\theta_h$ of @eq:direct, and MIMO coincides with the direct strategy.

The distinction matters for nonlinear models. In a neural network the horizons share hidden layers, so the output at one horizon is estimated jointly with the others and the shared representation acts as a restriction across horizons. @BenTaiebEtAl2012 also describe hybrids: DirRec, which fits one model per horizon and gives the model of horizon $h$ the forecasts of horizons $1, \dots, h-1$ as additional inputs, and DIRMO, which fits multiple-output models to blocks of horizons.

## Recursive, direct and MIMO strategies {h=abeb9083}
The diagram puts the three strategies on the same inputs $y_t, \dots, y_{t-p+1}$. In the recursive row a single model $g$ is applied three times, and the red arrows carry each forecast into the next application; this feedback is the channel through which a misspecification bias accumulates. In the direct row three separate models $g_1, g_2, g_3$ receive the same observed inputs and never see each other's output.

The MIMO row has one model $G$ with three outputs. The strategies therefore differ in two dimensions: whether forecasts are fed back (recursive) or not (direct and MIMO), and whether the horizons share parameters (recursive and MIMO) or not (direct). The bias–variance trade-off of the next two frames follows from these two dimensions.

## Recursive and direct estimation: theory and evidence {h=5be04457}
When the one-step model is correctly specified, the recursive forecast is efficient. It uses the restrictions that the dynamics impose across horizons: the $h$-step coefficients are known functions of the one-step coefficients, and estimating the one-step model once uses all the information in the sample. Direct estimation ignores these restrictions and pays a variance cost for doing so, as @Chevillon2007 shows in his survey of direct multi-step estimation.

When the one-step model is misspecified, the ranking reverses. The iterated forecast inherits the bias of the one-step model, and the bias can grow with the horizon. The direct forecast estimates the best linear $h$-step predictor itself, so it remains the best forecast within its class whatever the true dynamics. The choice between the two is a bias–variance trade-off whose terms depend on how well the one-step model fits.

The empirical evidence is mixed, as the theory leads one to expect. @MarcellinoStockWatson2006 compare iterated and direct autoregressive forecasts on 170 US monthly macroeconomic series and find that iterated forecasts tend to be more accurate. On the daily cash withdrawals of the NN5 competition, @BenTaiebEtAl2012 find that multiple-output strategies perform best. There is no general winner; the choice is made on the task at hand, in the backtest.

## Recursive, direct and MIMO forecasts of the day-ahead load {h=774a99dd}
The figure compares the three strategies on the day-ahead task: 681 forecast days from 1 January 2025 to 12 November 2026, each forecast issued at 12:00 of the previous day for the 24 hours of the next day. Both models are linear autoregressions re-estimated every 28 days on the last 364 days. The recursive model uses lags 1 to 24 and lag 168 and is iterated from the issue time to the end of the forecast day; the direct models use the last 24 observed hours and the value of the same hour one week earlier, with one regression per target hour. The MIMO model is a single linear model with 36 outputs, the hours from the issue time to the end of the forecast day; its inputs, common to all outputs, are the last 24 observed hours and the 36 values one week before the targets, so for every target hour it sees the whole profile of the same day a week earlier.

The curves show the MAE by hour of the forecast day, from midnight, the first target hour, 13 hours after the issue time, to 23:00, 36 hours after it. Each hour is a different horizon, so the axis also orders the targets by distance from the information set. The seasonal naive forecast with lag 168 is drawn for reference.

@after
Moving the forecast day shows individual days behind the averages. On some days the recursive forecast is closer to the load than the direct one, and on holidays both models and the seasonal naive miss by several hundred megawatts; the ranking in the readout is an average over 681 such days.

## Interpretation of the multi-step comparison {h=2563da59}
The direct strategy is more accurate on average: MAE 340 MW against 402 MW for the recursive model and 414 MW for the seasonal naive forecast with lag 168. Both estimated models improve on the seasonal naive forecast, and the direct models also improve on the recursive one.

The gap depends on the hour. At midnight, 13 hours ahead, the MAEs are 107, 187 and 230 MW for the direct, recursive and seasonal naive forecasts; at 23:00, 36 hours ahead, they are 222, 277 and 253 MW, so at the longest horizon the recursive forecast is worse than copying last week. The direct models are better at 22 of the 24 hours.

The interpretation follows the theory of the previous frame. A single linear one-step model has the same coefficients at every hour of the day and cannot represent dynamics that differ by hour; iterating it over more than a day accumulates this specification bias. The direct models estimate a separate relation for each target hour and avoid it.

The MIMO model is the most accurate, with MAE 312 MW, and it beats the direct models at 21 of the 24 hours. With least squares this is not an effect of the joint estimation: the multivariate problem separates by column, so the MIMO forecast equals 24 direct regressions on the MIMO inputs. The gain comes from the inputs, the whole target day one week earlier instead of the single hour, which lets each regression use the shape of last week's profile around its target hour.

## Recap: the forecasting task {h=2059b873}
The load has a daily and a weekly cycle: its autocorrelation peaks at multiples of 24 hours, highest at the weekly lag, and the weekend and holidays form a regime of their own. A forecast is a function of the information set at the origin, @eq:task, and data enter that set on their publication dates; for the day-ahead load the origin is the issue time, 12:00 of the previous day, which places the targets 13 to 36 hours ahead.

The recursive, direct and MIMO strategies differ in whether forecasts are fed back and whether horizons share parameters, and hence in bias and variance; MIMO coincides with direct for linear least squares with the same inputs; on the day-ahead load the direct models beat the recursive one at 22 of 24 hours, and MIMO, with the whole day a week earlier as input, is the most accurate. A well-specified task still lacks a reference point: an MAE of 340 MW is good or poor only relative to what a simple forecast achieves on the same forecast days. The next section supplies that reference.

## @end
The task fixes the target, the horizons, the origins and the information set; the strategy for multi-step forecasts is chosen by evidence from the backtest. These elements are the frame on which the baselines, the losses and the validation designs of the next sections are defined.

# Baselines as the null hypothesis
A forecasting claim is a comparison. The second section defines the simple forecasts against which every method of the course is compared, shows how they perform on the hourly and the daily load, and states the comparison as a null hypothesis.

## Role of baselines in forecast evaluation {h=fdf613f3}
The statement "model A forecasts well" has content only as a comparison with an alternative. The alternative must be strong enough that beating it is informative, cheap enough that it can always be computed, and fixed before the results are seen, so that it cannot be chosen to flatter the model.

The baselines are computed on the issue times and horizons defined by the task of Section 1. The section first defines them and the processes for which they are optimal, then measures their day-ahead accuracy on the load, on average, by hour and by weekday, and finally uses the evidence of the literature and a claim about foundation models on daily load to show what a weak comparator does to a result.

## Mean and naive baselines {h=249b20c2}
The mean baseline forecasts every horizon by the average of the training window:

$$ \hat y_{t+h|t} = \bar y_t = \frac{1}{n}\sum_{s=t-n+1}^{t} y_s, $$ {#eq:mean}

where $n$ is the length of the window. It is the optimal forecast under squared loss for white noise around a constant mean, $y_t = \mu + \varepsilon_t$, because the past then carries no information beyond the level.

The naive baseline forecasts every horizon by the last observation, $\hat y_{t+h|t} = y_t$. It is optimal under squared loss for a random walk $y_t = y_{t-1} + \varepsilon_t$, whose conditional mean at any horizon is the current value. In weather forecasting the same rule is called persistence: tomorrow's weather will be today's. It is the reference that the forecasts of 1861 lacked: their errors were criticised without a comparison with the forecast that tomorrow resembles today.

## Seasonal naive and drift baselines {h=02461e0b}
The seasonal naive forecast with period $m$ copies the last observed value of the same season:

$$ \hat y_{t+h|t} = y_{t+h-m\lceil h/m\rceil}, $$ {#eq:snaive}

where $\lceil h/m\rceil$ is the smallest integer not below $h/m$. For $h \le m$ this is the value exactly $m$ steps before the target; for longer horizons the rule goes back by whole periods until it reaches an observed value. It is optimal for the seasonal random walk $y_t = y_{t-m} + \varepsilon_t$. For the hourly load the natural periods are $m = 24$ and $m = 168$.

The drift forecast adds the average change of the window to the naive forecast:

$$ \hat y_{t+h|t} = y_t + h\,\frac{y_t - y_{t-n+1}}{n-1}, $$ {#eq:drift}

which is the line through the first and last observations of the window, extrapolated [@HyndmanAthanasopoulos2021]. It is optimal for the random walk with drift, $y_t = c + y_{t-1} + \varepsilon_t$, the natural baseline for trending series; on a series with a daily cycle it inherits the weakness of the naive forecast.

## Day-ahead backtest design {h=afe48f12}
The issue times of the day-ahead backtest are fixed in advance: 12:00 of the day before every forecast day,

$$ \mathcal{O} = \left\{ t : t \text{ is 12:00 of day } d-1,\; d \ge \text{1 January 2025} \right\}, \qquad |\mathcal{O}| = 681. $$ {#eq:origins}

Each issue time produces forecasts of the 24 hours of day $d$, at horizons $h = 13, \dots, 36$. The set does not depend on any result; it is determined by the data period and the task. The last observation is the hour 11:00–12:00 of day $d-1$, so the seasonal naive forecast with lag 24 cannot copy the previous day for the hours 12 to 23; by @eq:snaive it copies the value 48 hours before the target.

The mean and drift baselines are estimated on a sliding window of the last 28 days before the issue time; the seasonal naive forecasts need no estimation. Accuracy is reported with the two measures of the prerequisites, the MAE and the root mean squared error (RMSE); the other measures are defined in Section 3, where the same forecasts are scored with them.

## Worked example: one forecast day {h=33bc3508}
On Wednesday 5 March 2025, at the target hour 18:00, the observed load was 7748 MW. At the issue time, 12:00 on Tuesday, the load of Tuesday at 18:00 was not yet known, so the seasonal naive forecast with lag 24 copies Monday at 18:00, $\hat y = y_{T-48} = 8062$ MW, and its error $e = y - \hat y$ is −314 MW. The forecast with lag 168 copies the previous Wednesday at 18:00, 8333 MW, with error −585 MW.

Over the 24 hours of that day, the MAE of the day,

$$ \mathrm{MAE}_d = \frac{1}{24}\sum_{h=13}^{36}\left|y_{t+h} - \hat y_{t+h|t}\right|, $$ {#eq:maeday}

with the sum over the 24 target hours of day $d$, is 373 MW for lag 24 and 646 MW for lag 168. On this Wednesday the recent working days were the better guide. The next frame shows that, averaged over 681 days, the ranking is the opposite: one forecast day is one draw from the distribution of daily errors and says little about the average.

## Day-ahead baseline accuracy on the Romanian load {h=90d1f8e2}
The table reports the MAE and the RMSE of the five baselines over the 681 forecast days of 24 hours. The seasonal naive forecast with lag 168 has the lowest error, 414 MW in MAE and 599 MW in RMSE, followed by lag 24 with 537 and 746 MW. The 28-day mean reaches 766 and 943 MW, and the naive and drift forecasts are the worst, with MAEs of 924 and 935 MW.

The ranking follows from the issue time. The naive and drift forecasts extrapolate one value, the load at 11:00, a single point of the daily cycle, into all 24 hours of the next day, including the night hours, where it is far too high; the 28-day mean at least averages over day and night. Lag 168 roughly halves the error of the naive forecast, because it copies the whole daily profile of a day of the same type.

## Baseline errors by hour of the day {h=9623a704}
The figure reports the MAE of the five baselines by target hour, over the 681 forecast days, on a logarithmic scale. Three of them are non-seasonal: the mean of the last 28 days, the naive forecast and the drift forecast. Two are seasonal naive forecasts, which copy the value 24 or 168 hours before the target, or 48 hours before it when the previous day's value is not yet observed at the issue time.

The logarithmic scale separates the two groups. The errors of the non-seasonal baselines vary strongly over the day, while the seasonal ones stay within a narrower range and follow the shape of the daily profile.

@after
Shortening the window raises the error of the drift forecast sharply, because its slope is then estimated from a part of the daily cycle; lengthening it changes the errors of both baselines little. No window brings them near the seasonal forecasts: a level, however it is averaged, cannot reproduce the daily profile. The seasonal naive forecasts involve no estimation and do not depend on the window.

## Interpretation of the error by hour {h=66565cf0}
The non-seasonal baselines copy one level into the whole day. The naive and drift forecasts copy the load at 11:00 of day $d-1$ into all 24 hours of the next day: their error is smallest around midday, where the copied value comes from, and large both in the night, when the load is far below its late-morning value, and at the evening peak, when it is far above it. The mean of the last 28 days copies the average level, which lies between night and day; averaged over the day it is clearly better than the naive forecast, 766 against 924 MW, although neither follows the profile.

The seasonal baselines follow the daily profile. The seasonal naive with lag 168 is most accurate at hour 3, in the stable night load, and least accurate at hour 12, where the load of one week differs most from that of the next. A model for this load must therefore be compared with the seasonal naive forecast hour by hour, not only on its daily average.

## Seasonal naive errors by day of the week {h=57fd3794}
The figure splits the MAE of the two seasonal naive forecasts by weekday of the target day, over 1 January 2025 to 12 November 2026. Lag 24 copies the previous day and lag 168 the same day of the previous week; the weekday pattern of their errors shows where each assumption fails. The last group, set apart, collects the target days that are public holidays, whatever their weekday.

@after
Moving the lag through multiples of 24 hours shows that only multiples of 168 copy the same type of day. Lag 336, the same weekday two weeks earlier, is still worse than lag 168, because it carries two weeks of change in level; lags that are not multiples of 168 copy a different weekday and are worse than both.

## Interpretation of the weekday pattern {h=617753cf}
The previous-day forecast wins from Wednesday to Friday, when the days it copies, observed up to the issue time, are working days of the same type: on Wednesdays its MAE is 273 MW against 386 MW for lag 168. It fails after a change of day type. On Mondays it copies Sunday for the morning hours and Saturday for the afternoon, with an MAE of 741 MW; on Tuesdays the afternoon hours are copied from Sunday, because Monday afternoon is not yet observed at the issue time, and the MAE is 785 MW. On Saturdays and Sundays it also copies a different type of day.

Both forecasts fail on public holidays. The weekly lag has an MAE of 700 MW on holidays against 401 MW on other days, because it copies an ordinary day into a holiday and a holiday into the following week; the previous-day forecast has 728 MW, because it copies a working day into a day whose load resembles a Sunday. Overall, lag 24 is more accurate on 40.2% of the days. The issue time shapes this result: with the afternoon of the previous day unobserved, the previous-day forecast reaches back two days for half of the hours, and a change of day type then affects two forecast days instead of one.

## Baselines as the null hypothesis {h=73a2af77}
A forecasting claim is a test against a baseline. The null hypothesis is

$H_0$: the method is not more accurate than the baseline on the same origins and under the same loss,

and the evidence against it is the out-of-sample loss difference with its test, as developed in ATS, Chapter 1. Stating the claim this way makes the baseline part of the hypothesis: a result against a weak baseline answers a weaker question.

Large-scale evidence shows why the baselines matter. @MakridakisSpiliotisAssimakopoulos2018 compare popular machine-learning (ML) methods with eight traditional statistical methods on 1045 monthly series of the M3 competition and find the ML methods less accurate. A new method therefore cannot be assumed to beat simple statistical forecasts; it has to be shown to.

A baseline also tests the pipeline. A model that is less accurate than the seasonal naive forecast on a strongly seasonal series usually has an error in its pipeline: misaligned targets, a wrong time zone, features shifted in the wrong direction. A model that is far better than every baseline at the first attempt calls for a leakage audit, as in Section 5.

## Question for the room {h=772da948}
A practitioner post on LinkedIn, from November 2026, shows a time series foundation model, a neural network pretrained on many series and applied to new ones without re-estimation, that beats a rolling weekly average on the load of one industrial site and concludes that foundation models "have solved local load forecasting". The evidence is one chart covering four days.

The elements of the previous frames apply directly: which baseline was used, whether it is a strong null for this task, and whether the comparison has the task, origins, error measure and test period that make a claim checkable.

## Answer {h=2a1e5a09}
The comparator is not defined. "Rolling weekly average" does not state the averaging rule, and on the chart the comparator overshoots both weekday peaks by about 20 kW. For hourly site load the null hypothesis is the seasonal naive forecast with lag 168 hours, which reproduces the weekly cycle without any learning; a method that beats an unspecified average has not been compared with it.

The comparison also lacks the elements of a test: it concerns one site, reports no error measure, and states no origins and no test period. Four days cannot support a claim about all sites; in the sense of this chapter the post is not evidence, and Section 6 lists what such a claim would need and then tests it on the Romanian load. The next frames show on the Romanian daily load how much the choice of comparator decides the apparent gain, with one weak and two strong baselines.

## Calendar regression for daily load {h=f0b2ce72}
The calendar regression explains the daily load by variables known in advance:

$$ y_d = \beta_0 + \sum_{j=2}^{7}\beta_j D_{j,d} + \gamma H_d + \sum_{k=1}^{2}\left[a_k \sin\frac{2\pi k\,\mathrm{doy}_d}{365.25} + b_k\cos\frac{2\pi k\,\mathrm{doy}_d}{365.25}\right] + u_d. $$ {#eq:calendar}

Here $y_d$ is the load of day $d$ in GWh, $D_{j,d}$ are weekday dummies with Monday as the reference, $H_d$ is a public-holiday dummy, $\mathrm{doy}_d$ is the day of the year, and the two Fourier pairs with coefficients $a_k, b_k$ describe the annual cycle. Estimated by least squares, @eq:calendar computes the expected load of a calendar day and uses no load information from after the origin, since the calendar of the target day is known.

Its competitors are the rolling 7-day mean, $\hat y_{d+h} = \frac{1}{7}\sum_{j=0}^{6} y_{d-j}$, and the seasonal naive forecast with period 7, $\hat y_{d+h} = y_{d+h-7\lceil h/7\rceil}$, the daily version of @eq:snaive.

## Rolling-mean, seasonal naive and calendar baselines for daily load {h=5c0126e6}
The figure compares the three baselines on the Romanian daily load in GWh, over 675 origins from 1 January 2025 to 6 November 2026, at horizons of one to seven days. The calendar regression is estimated on an expanding window and refitted every 28 days; the rolling mean and the seasonal naive forecast need no estimation.

The rolling mean is the only baseline whose error grows with the horizon: its forecast is a level, and the further ahead the target, the more the weekly cycle and the change of level separate it from that level. The two seasonal baselines have errors that are almost flat in the horizon.

@after
The window of the rolling mean matters in a specific way: the MAE is smallest with exactly seven days and larger with shorter or longer windows. A window of one full week contains each weekday once, so the weekly cycle averages out of the level; the cycle does not come back into the forecast, which is why no window approaches the seasonal naive forecast or the calendar regression.

## Interpretation of the daily baselines {h=78db0917}
The rolling mean is the weakest comparator. Its MAE is 10.63 GWh, against 8.57 GWh for the seasonal naive forecast and 8.55 GWh for the calendar regression, with a mean daily load of 143.5 GWh. Relative to the rolling mean, the seasonal naive forecast lowers the MAE by 19.3% and the calendar regression by 19.6%. Seven days ahead the gap is largest: 11.55 GWh against 8.56 and 8.57 GWh.

The gain comes from the weekly structure alone: neither competitor learns anything beyond the calendar or last week's values. A foundation model that beats the rolling weekly mean may therefore have done no more than copy last week, which already reduces the MAE by 19.3%. Whether it does more is answered only by comparing it with the seasonal naive forecast and the calendar regression on the same origins.

## Recap: baselines {h=f9bfc7ca}
The mean, naive, seasonal naive and drift forecasts are optimal forecasts of simple processes, and together they form the null hypothesis of every forecasting claim in the course. For the hourly load the seasonal period matters: lag 168 has the lowest average error, lag 24 wins from Wednesday to Friday, and each fails on calendar changes that the other handles.

Baselines are reported on the same origins, horizons and measures as the model they test. The comparison between a model and a baseline, however, depends on how errors are measured and aggregated, so far with the MAE and the RMSE only. The next section defines the other measures and examines how they rank the same forecasts.

## @end
The baselines turn an accuracy number into a comparison, and a strong seasonal baseline makes the comparison informative. The daily-load example shows how much of an apparent gain a weak comparator can create: copying last week is already 19.3% more accurate than the rolling weekly mean, in MAE.

# Definitions and pathologies of error measures
The third section turns to the loss. It classifies the error measures by their unit of error, gives their formulas and failure modes, shows on the load and on a macroeconomic panel how far the rankings of the same forecasts depend on the measure and its aggregation, and states which point forecast each loss rewards.

## Role of error measures in forecast evaluation {h=6e220190}
Errors have to be summarised across hours, origins and series, often with different scales and units. A summary that is meaningful for one series can be meaningless across many: an average of errors in megawatts and in percentage points has no unit. The choice of measure and of aggregation is therefore part of the claim, not a reporting detail.

The section first gives the four classes of measures with their formulas and failure modes. It then scores the day-ahead load baselines and four one-step forecasters of the FRED-MD panel under several measures, which shows when the choice of measure changes the ranking and when it does not, and it ends with the link between a loss and the functional of the predictive distribution that it rewards.

## Classes of error measures {h=23c0fb34}
@HyndmanKoehler2006 classify the measures by the unit in which the error is expressed. Scale-dependent measures use the error $e_t$ itself; MAE and RMSE belong here, and they cannot be averaged across series with different scales. Percentage measures use $p_t = 100\,e_t/y_t$; MAPE and sMAPE belong here, and they are undefined or explosive near $y_t = 0$.

Relative measures divide by the error of a benchmark forecast at the same time, $r_t = e_t/e^*_t$, and are unstable when $e^*_t$ is close to zero. Scaled measures divide by an in-sample scale $s$ computed on training data, $q_t = e_t/s$; MASE and RMSSE belong here, and their only requirement is a training window that is not constant. The following frames take the four classes in turn.

## Scale-dependent measures {h=952b6271}
The two scale-dependent measures over $T$ forecasts are

$$ \mathrm{MAE} = \frac{1}{T}\sum_{t=1}^{T}|e_t|, \qquad \mathrm{RMSE} = \Big(\frac{1}{T}\sum_{t=1}^{T} e_t^2\Big)^{1/2}, $$ {#eq:maermse}

with $e_t = y_t - \hat y_t$. The MAE is the average absolute error in the unit of the data; the RMSE weights large errors more heavily, and by the inequality between the quadratic and the arithmetic mean it is never smaller than the MAE.

Both are natural on one series and misleading across series. An average of MAEs or RMSEs across series is dominated by the series with the largest scale; the rankings on FRED-MD later in this section show a case in which a few series with large values decide the mean RMSE for all 88.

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

## Absolute and symmetric percentage errors {h=78ae5baf}
The figure draws both errors as functions of the forecast $f$ for the actual value $y = 100$. The APE is linear in the forecast with the same slope on both sides of 100 and unbounded above; as the forecast falls to zero it tends to 100. The sAPE is bounded by 200 and steeper below the actual value than above it, approaching its bound only as the forecast grows without limit. At $\hat y = 300$, three times the actual value, the APE is 200 while the sAPE is 100.0.

The consequence concerns training more than reporting. Large over-forecasts are cheap under the sMAPE, so a model trained to minimise it is pushed towards over-forecasting, and the measure is unsuitable as a training loss. As a reporting measure its rankings must be read with its asymmetry in mind.

@after
Moving the forecast shows the symmetry in ratios: every forecast $f$ has a twin $y^2/f$ with the same sAPE, so $f = 50$ is paired with $f = 200$. The twin of an under-forecast by a given factor is the over-forecast by the same factor, whose absolute error is much larger.

## Scaled errors: MASE {h=ec452b23}
The mean absolute scaled error of @HyndmanKoehler2006 divides the MAE of the forecasts by an in-sample scale:

$$ \mathrm{MASE} = \frac{\frac{1}{T}\sum_t |e_t|}{\frac{1}{n-m}\sum_{i=m+1}^{n}|y_i - y_{i-m}|}. $$ {#eq:mase}

The denominator is the in-sample MAE of the one-step seasonal naive forecast with period $m$ on the $n$ training observations; $m = 1$ gives the non-seasonal naive scale. A MASE below 1 means that the forecasts are more accurate than that naive benchmark was in sample.

The measure is defined unless the training data are constant, and since it is unit-free its average across series is meaningful. The scale is computed on data before each origin. In this chapter the day-ahead scale uses the 364 days before the issue time, the same window for every model, so that two models are divided by the same number on the same day. A scale computed on the test period puts test information into the measure itself; it is a small leak, but a leak.

## Scaled errors: RMSSE {h=1217c2e3}
The root mean squared scaled error scales the mean squared error of the forecasts by the in-sample mean squared error of the one-step seasonal naive forecast:

$$ \mathrm{RMSSE} = \left(\frac{\frac{1}{T}\sum_t e_t^2}{\frac{1}{n-m}\sum_{i=m+1}^{n}(y_i - y_{i-m})^2}\right)^{1/2}. $$ {#eq:rmsse}

It is the measure of the M5 competition [@MakridakisEtAl2022], which uses $m = 1$. The root is taken after the squared errors are averaged over the forecasts; averaging roots computed origin by origin would give a different number.

Because it is a squared-error measure, it rewards forecasts of the conditional mean, as the end of this section shows. This makes it suited to intermittent sales with many zeros: under absolute errors a forecast of zero can be optimal for such series, while under squared errors the optimal forecast is the mean demand.

## Worked example: MASE of one forecast day {h=a98021b2}
The seasonal naive forecasts of Wednesday 5 March 2025 had a daily MAE of 373 MW for lag 24 and 646 MW for lag 168. The scale is the in-sample error of the one-step seasonal naive forecast with $m = 24$ on the 364 days before the issue time,

$$ s = \frac{1}{n-24}\sum_{i=25}^{n}|y_i - y_{i-24}| = 422\ \text{MW}. $$

The MASE of the day is then $373/422 = 0.884$ for lag 24 and $646/422 = 1.532$ for lag 168. On that day the forecast from the recent working days was below the in-sample scale and the previous-week forecast well above it. The averages over all 681 days follow later in the section.

## The M forecasting competitions {h=216c3105}
The M competitions, organised by Spyros Makridakis, are open forecasting competitions: participants submit forecasts for a common set of series, and the organisers compute the accuracy on data held back from them. Because the test data are unknown to the participants, the competitions are out-of-sample comparisons by construction, and their choice of measures has shaped what the field reports.

The M3 competition [@MakridakisHibon2000] used 3003 yearly, quarterly, monthly and other series and measured accuracy mainly by the sMAPE. The M4 competition [@MakridakisEtAl2020] used 100 000 series from yearly to hourly and ranked the methods by the sMAPE, the MASE and their combination, the overall weighted average (OWA). The M5 competition [@MakridakisEtAl2022] used hierarchical daily unit sales of Walmart and measured accuracy by a weighted RMSSE. Chapter 2 treats the design, the results and the replication of the competitions.

## Day-ahead baselines under six measures {h=1881cd4f}
The table scores the five day-ahead baselines of Section 2 under all six measures: the MAE and RMSE in MW, the MAPE and sMAPE in per cent, and the MASE and RMSSE, scaled by the seasonal naive with $m = 24$ on the 364 days before each issue time. The ranking is the same under every measure: lag 168 first, then lag 24, the 28-day mean, the naive and the drift forecast.

The agreement has a reason. The load is positive and far from zero, so the percentage measures do not explode, and the MAPE and sMAPE of lag 168, 7.23% and 7.14%, are close to each other. The scaled measures divide all five baselines by the same scale on each day, so they keep the order of the MAE and the RMSE. Lag 168 is the only baseline with a MASE below 1, 0.969: the only one more accurate out of sample than the in-sample one-step seasonal naive forecast with lag 24. The next frames show a panel on which the measures disagree.

## One-step forecasters of the FRED-MD series {h=f7eea6f9}
The second experiment uses FRED-MD, the monthly US macroeconomic panel of @McCrackenNg2016, after the transformations to stationarity that the panel prescribes, mostly growth rates and differences. Four one-step forecasters are applied to every series. The historical mean $\bar y_t$ averages all observations up to the origin, and the naive forecast copies the last one.

The AR(1) model $y_s = c + \phi y_{s-1} + \varepsilon_s$ is estimated by least squares on $y_1, \dots, y_t$ and forecasts $\hat c_t + \hat\phi_t y_t$; it nests the mean, with $\phi = 0$, and the naive forecast, with $c = 0$ and $\phi = 1$. The mean of the last 12 months lies between the two extremes. The forecasters are simple on purpose: the question is not which of them is best but whether the answer depends on the summary.

## Rankings of one-step forecasters under alternative summaries {h=d69fcaea}
The figure shows the ranks of the four forecasters under seven summaries, for 88 FRED-MD series observed from 1960 without gaps and 321 monthly origins from January 2000 to September 2026, with an expanding estimation window and one-step forecasts. Each row is a summary: the mean MAE, RMSE, MASE and RMSSE across series; the arithmetic and the geometric mean of the relative MAE against the naive forecast; and the share of series on which a forecaster does not have the smallest MAE.

Rank 1 is the best, and the value of the summary is in brackets. Green cells are first places and red cells last places, so a column of one colour is a forecaster ranked the same way by every summary.

@after
Stepping through the summaries highlights one row at a time. The historical mean is last in six of the seven rows; the order of the other three changes with the summary.

## Interpretation of the rankings {h=41f919b9}
The scale-dependent summaries disagree with each other. The mean MAE ranks AR(1) first, while the mean RMSE ranks the naive forecast first and AR(1) third. Both are averages of numbers in the units of each series, and both are dominated by the few series with the largest scale; the RMSE, which weights large errors more, is decided by the largest errors of those series.

The scaled and relative summaries agree. The mean MASE, the mean RMSSE and the geometric mean of the relative MAE all rank AR(1) first, with a mean MASE of 0.931, then the mean of the last 12 months, then the naive forecast. The arithmetic mean of the relative MAE also puts AR(1) first but exchanges the naive forecast and the 12-month mean, a consequence of its bias examined below.

No percentage measures are used on this panel. Growth rates and differences have no natural zero and change sign, and 432 target values, in 21 series, are exactly zero. The lesson is procedural: with seven summaries and four forecasters there is room to choose the summary after seeing the results, so the summary is fixed before.

## Aggregation of relative measures {h=de3a44d2}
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

## Squared, absolute and pinball losses {h=7d58ba16}
The figure draws three losses as functions of the error $e = y - x$, the outcome minus the point forecast. The squared error is symmetric and grows quadratically, so one large error weighs as much as many small ones. The absolute error is symmetric and grows linearly.

The pinball loss at $\tau = 0.9$ is asymmetric: a unit of under-forecast, $e > 0$, costs 0.9, and a unit of over-forecast costs 0.1, nine times less. The next frames show that each of the three losses is minimised in expectation by a different property of the predictive distribution: the mean, the median and the 0.9-quantile.

## Normal law of errors {h=166e0e07}
The figure shows the density of normal errors, $\varphi(e) = \frac{1}{\sigma\sqrt{2\pi}}e^{-e^2/(2\sigma^2)}$, the law of errors proposed by Gauss in 1809. For $n$ independent errors the log-likelihood is a constant minus $\sum_i e_i^2/(2\sigma^2)$, so maximising the likelihood is the same as minimising the sum of squared errors.

Normal errors therefore lead to least squares, and least squares to the mean: the value that minimises the sum of squared deviations from a sample is its mean. The squared loss and the normal law are two descriptions of the same choice.

## Squared loss and the mean {h=959071a1}
The squared error is consistent for the mean. Setting the derivative of the expected loss to zero,

$$ \frac{d}{dx}\,\mathbb{E}(Y-x)^2 = -2\,\mathbb{E}(Y-x) = 0 \;\Rightarrow\; x^* = \mathbb{E}Y, $$

gives the mean as the optimal point forecast $x^*$. This is the principle of least squares, the estimation method of Gauss and Legendre, which minimises the sum of squared residuals.

For evaluation, the RMSE and the RMSSE reward forecasts of the conditional mean. All losses that are consistent for the mean form one family, the Bregman losses, discussed in ATS, Chapter 1; the squared error is its best-known member.

## Laplace law of errors {h=3d6bf860}
The figure shows the density of Laplace errors, $f(e) = \frac{1}{2b}e^{-|e|/b}$, the law of errors that Laplace proposed in 1774. It has a sharp peak at zero and heavier tails than the normal density. For $n$ independent errors the log-likelihood is a constant minus $\sum_i |e_i|/b$, so maximising it is the same as minimising the sum of absolute errors.

Laplace errors therefore lead to least absolute deviations, and least absolute deviations to the median: the value that minimises the sum of absolute deviations from a sample is its median. The absolute loss and the Laplace law correspond in the same way as the squared loss and the normal law.

## Interpretation of the two laws of errors {h=99c12310}
The two laws are compared at the same variance. The Laplace density is more concentrated: its value at zero is 0.707 against 0.399 for the normal density. It also has heavier tails. The probability of an error beyond three standard deviations is 0.27% under the normal law and 1.44% under the Laplace law, 5.3 times as much.

The law determines which estimator of the centre is efficient. For normal errors the variance of the sample median is 1.57 times that of the sample mean in large samples, so the mean is the more precise estimate. For Laplace errors the ratio is 0.50, and the median is twice as precise. Least squares is optimal under the first law and least absolute deviations under the second.

For forecasting, the implication concerns the loss. With heavy-tailed errors a few large errors dominate the squared loss, and the absolute loss is the more robust choice. The loss must still match the functional to be forecast: the squared loss is consistent for the mean and the absolute loss for the median, as the next frames show.

## Absolute loss and the median {h=b2246b4e}
The absolute error is consistent for the median:

$$ \frac{d}{dx}\,\mathbb{E}|Y-x| = F(x) - \left(1 - F(x)\right) = 0 \;\Rightarrow\; F(x^*) = \tfrac12, $$

where $F$ is the distribution function of $Y$. Laplace studied estimation by minimising absolute deviations, the method of least absolute deviations. The MAE and the MASE therefore reward forecasts of the conditional median, which for skewed errors is a different target from the mean.

The MAPE is consistent for a less familiar functional. @Gneiting2011 shows that it rewards the "median of order −1", which for positive data lies below the median. This is the formal version of the downward bias of the MAPE noted earlier in the section.

## Pinball loss and quantiles {h=aeffad1b}
The pinball loss of a forecast $q$ at level $\tau$ is

$$ \rho_\tau(y, q) = \left(\tau - \mathbf{1}\{y < q\}\right)(y - q), \qquad \tau \in (0, 1), $$ {#eq:pinball}

where $\mathbf{1}\{y < q\}$ equals 1 if the forecast lies above the outcome. An under-forecast costs $\tau$ per unit of error and an over-forecast $1 - \tau$; for $\tau = 0.9$ a unit of under-forecast costs nine times as much as a unit of over-forecast.

The expected pinball loss is minimised by the $\tau$-quantile $F^{-1}(\tau)$, so the loss is consistent for that quantile. For $\tau = 0.5$ it is half the absolute error. Interval scores, quantile scores and the continuous ranked probability score (CRPS) are built from it; they are the scores of probabilistic forecasting in Chapter 4.

## Mean, median and quantile corrections of the seasonal naive forecast {h=b22ef2b4}
The figure tests consistency on the load. Each of 16 344 day-ahead hours is forecast by the seasonal naive forecast with lag 168 plus a correction computed from its own past errors at the same hour of the week over the previous eight weeks: the mean of these errors, their median, or their 0.9-quantile. The three forecasts thus estimate the mean, the median and the 0.9-quantile of the predictive distribution, using only information available at the origin.

They are scored under three losses: squared, absolute and pinball at $\tau = 0.9$. The bars show, for each loss, how much each forecast loses relative to the best one under that loss.

@after
Moving the quantile level changes both the third correction and the level of the pinball loss. At $\tau = 0.5$ the quantile correction becomes the median correction, and under the pinball loss, which is then half the absolute loss, the mean correction wins by the same margin as under absolute loss.

## Interpretation of the corrections {h=9e7a8478}
Each loss rewards the functional it is consistent for, with one exception that has a statistical reason. Under the pinball loss at $\tau = 0.9$ the quantile correction wins, and the mean and median corrections lose 95.8% and 96.0%. Under squared and absolute loss the quantile correction loses 98.0% and 48.4%. The choice of loss reverses the ranking, and the margins are large.

The mean and median corrections are almost tied, because the errors are nearly symmetric, with skewness −0.08; mean and median then estimate almost the same centre. With only eight past errors, however, the sample median is the noisier estimate, and the median correction loses 1.4% to the mean correction even under absolute loss, the loss that is consistent for the median. Consistency is a property of the expected loss under the true distribution; a forecast built from eight observations also carries estimation error. The loss used in evaluation is part of the forecasting claim.

## Question for the room #2 {h=76b14f60}
Two papers compare the same two methods on the M4 data and report opposite rankings. One reports the sMAPE, the other the MASE. The question is which of the two is right.

The previous frames give the elements of the answer: what each measure computes, which functional it rewards, and how its failure modes affect a comparison between methods.

## Answer #2 {h=3aa87044}
The two measures answer different questions. The MASE scales absolute errors by an in-sample naive error and rewards the conditional median; the sMAPE scales each error by the actual value and the forecast together, and its bound and its asymmetry in differences distort comparisons, especially near zero. Neither paper need be wrong in its arithmetic; they measure different things.

The decision that the forecast serves defines the loss. For a point forecast of the mean, a scaled squared-error measure such as the RMSSE is consistent. A ranking that changes with the measure is weak evidence in either direction; a credible comparison reports several measures, fixed in advance, together with a statistical comparison of the kind developed in Chapter 13.

## Recap: error measures {h=933d8cff}
The measures fall into the four classes of @HyndmanKoehler2006: scale-dependent, percentage, relative and scaled, each with its own failure mode. Percentage measures fail near zero, and the sMAPE is bounded and asymmetric. Relative errors are aggregated with the geometric mean [@DavydenkoFildes2013], and the scales of MASE and RMSSE are computed on training data only.

The loss defines the optimal functional [@Gneiting2011], so the loss is part of the claim. With the task, the baseline and the loss fixed, one question remains before a comparison can be made: how the expected loss on new data is estimated from one dependent series.

## @end
On the load, where the data are positive and far from zero, the six measures give one ranking; on the FRED-MD panel the mean RMSE ranks the naive forecast first while the scaled and relative summaries rank AR(1) first, and on the load the three losses give two different winners among the corrections. The measure and its aggregation are fixed before the results are seen; the course uses scaled measures and geometric means of relative errors as its defaults.

# Validation for dependent data
With the task, the baseline and the loss fixed, the unknown is the expected loss of a forecaster on data it has not seen. The fourth section asks how that expectation is estimated from one autocorrelated series: by a single holdout, by a rolling origin, or by cross-validation, and with which corrections when the targets overlap.

## Out-of-sample error from one dependent series {h=da350caa}
Cross-validation was developed for exchangeable observations, where any subset of rows is as good a test set as any other. A time series violates both premises behind that practice: neighbouring observations are correlated, so a test row is partly predictable from its training neighbours, and the future is not exchangeable with the past, so a model validated on a random subset of rows is not validated on what comes next.

The quantity to estimate is the expected value of the fixed error measure on new data. The section compares a single holdout with the rolling origin on the load, then states when $K$-fold CV is nevertheless valid, following @BergmeirHyndmanKoo2018, replicates their Monte Carlo study, and finally treats overlapping targets, for which purging and embargo are needed.

## Holdout and rolling-origin designs {h=1eb9a39a}
A holdout uses one origin $t_0$ and one test block of length $P$:

$$ \mathcal{T}_{\mathrm{train}} = \{1, \dots, t_0\}, \qquad \mathcal{T}_{\mathrm{test}} = \{t_0+1, \dots, t_0+P\}. $$

@Tashman2000 points out a second weakness besides its variance: if the block is used repeatedly while the model is developed, it turns into a validation block, and the final accuracy on it is no longer out of sample.

The rolling origin fixes origins $t_1 < \dots < t_J$ in advance and averages the errors over them, horizon by horizon:

$$ \widehat{\mathrm{MAE}}(h) = \frac{1}{J}\sum_{j=1}^{J}\left|y_{t_j+h} - \hat y_{t_j+h|t_j}\right|. $$ {#eq:rolling}

There is one error per origin and horizon; TSA, Chapter 4 calls the procedure time-series cross-validation. @CerqueiraEtAl2020 compare such estimation schemes empirically on real series. The rolling origin is the default of the course, and @eq:rolling is the quantity reported per horizon.

## Single holdouts and the rolling origin {h=7b88c351}
The figure divides the 681 forecast days into 24 consecutive holdout blocks of four weeks and computes, on each block, the ratio of the MAE of the seasonal naive forecast with lag 168 to that with lag 24. A ratio below 1, in green, means that lag 168 wins on that block; above 1, in red, that lag 24 wins. The dashed line is the same ratio over all origins of the period.

Each bar is the answer a single four-week holdout would give to the question "which seasonal lag is better?". The spread of the bars is the sampling variability of a holdout estimate.

@after
Lengthening the blocks narrows the spread of the ratios around the rolling-origin value, but even blocks of a quarter of a year still disagree with each other. Shortening them to one week widens the spread considerably.

## Interpretation of the holdout blocks {h=ba6ef7bd}
The ranking depends on the block. Lag 168 wins on 88% of the four-week blocks, and the MAE ratio ranges from 0.53, on the block starting 9 September 2026, to 1.03, on the block starting 26 March 2025. Over the whole period the rolling origin gives 0.770: the average over 681 forecast days is far less sensitive to one unusual month, because each month enters with its share of the days.

The block starting 26 March 2025 contains Easter, 20 and 21 April 2025. On the holidays and in the week after them the weekly copy carries a holiday into an ordinary day or an ordinary day into a holiday, and on this block the previous-day forecast is more accurate. A researcher who happened to hold out this block alone would reverse the ranking of the whole period. A single holdout is one draw from the distribution shown in the figure.

## Expanding and sliding training windows {h=b47608a8}
At each origin the model is estimated on a training window. An expanding window uses all observations up to the origin, $\mathcal{T}_j = \{1, \dots, t_j\}$; a sliding window uses the last $n$ of them, $\mathcal{T}_j = \{t_j - n + 1, \dots, t_j\}$. The diagram shows three consecutive origins of each type, with the training window in blue and the test block of horizons $1, \dots, H$ in red. The choice is a bias–variance trade-off of its own: a sliding window adapts to structural change, because old observations leave the window, at the cost of a higher variance of the estimates, because fewer observations remain. The day-ahead models of this chapter use a sliding window of 364 days; the daily calendar regression uses an expanding one.

Re-estimating a model at every origin can be expensive. With refit frequency $k$, the parameters are re-estimated at every $k$-th origin only; in between, the model is applied to the new data with the old parameters, so it conditions on the latest observations but does not learn from them. The day-ahead models of the chapter are refitted every 28 days.

A gap $g$ removes the last $g$ observations before the origin from the training data. It models a publication lag, when the most recent values are not yet available at the origin, or an embargo between training and test data, which the end of this section uses for overlapping targets. The day-ahead backtests of the chapter use a gap that ends the data at the issue time, 12:00 of the day before the forecast day.

## Validity of K-fold CV for time series {h=5f5664c6}
For an autoregression the data are embedded in rows $(\mathbf{x}_t', y_t)$ with $\mathbf{x}_t = (y_{t-1}, \dots, y_{t-p})'$, and $K$-fold CV leaves out whole rows of this matrix. @BergmeirBenitez2012 state the concern: a test row has training neighbours on both sides, which share observations with it. Proposed remedies remove the neighbours: $h$-block CV removes $h$ rows on each side of a test row [@BurmanEtAl1994], and $hv$-block CV extends the idea [@Racine2000].

@BergmeirHyndmanKoo2018, Section 3, show that the remedy is unnecessary for a broad class of models. Write

$$ y_t = g(\mathbf{x}_t, \theta) + \varepsilon_t, \qquad \mathbb{E}\left(\varepsilon_t \mid \varepsilon_{t-1}, y_{t-1}, \varepsilon_{t-2}, \dots\right) = 0. $$ {#eq:mds}

Their Theorem 1 states that if the errors are a martingale difference sequence, as in @eq:mds, the $K$-fold CV estimate of the prediction error is consistent. The condition holds when the model contains enough lags to leave the errors uncorrelated with the past. It can be checked in practice by testing the CV residuals for autocorrelation with a Ljung–Box test.

## Case study: design of Bergmeir, Hyndman and Koo (2018) (1/2) {h=655cfcfa}
The Monte Carlo study of @BergmeirHyndmanKoo2018, Section 4, is replicated with its specification. Each series has length 200 (Section 4.1). The first 140 values form the in-set, on which every procedure estimates the prediction error; the last 60 values form the out-set, on which the true prediction error is measured. All series are shifted to be positive by subtracting the minimum and adding one.

Four procedures run on the in-set (Section 4.3): 5-fold CV and LOOCV on the embedded rows; nonDepCV, a 5-fold CV that removes every training row within lag $p = 5$ of a test row; and OOS, an out-of-sample evaluation on the last 20% of the in-set. The models (Section 4.4) are linear autoregressions of orders 1 to 5 estimated by least squares, and a multilayer perceptron (MLP) with up to 5 lags, 5 hidden units and weight decay 0.00316.

## Case study: design of Bergmeir, Hyndman and Koo (2018) (2/2) {h=3fa9bda5}
Three data-generating processes (DGP) are simulated (Section 4.5). The stationary AR(3) and the invertible MA(1) receive new coefficients in every trial: the roots of their characteristic polynomials are real, with modulus uniform on [1.1, 5] and a random sign, and the noise is Gaussian with unit variance. The third DGP is a seasonal AR(12) fitted by least squares to the US accidental deaths of 1973–1978, with Gaussian noise whose standard deviation equals the residual standard deviation, 381; autoregressions of order at most 5 are misspecified for it. The linear models are evaluated on 1000 trials per DGP, as in the paper, and the MLP on 100 trials.

The criterion is the error of the error estimate. With $PE_j$ the RMSE of the in-set model on the out-set of trial $j$ and $\widehat{PE}_j$ its estimate by a procedure,

$$ \mathrm{MAPAE} = \frac{1}{M}\sum_{j=1}^{M}\left|\widehat{PE}_j - PE_j\right|, \qquad \mathrm{MPAE} = \frac{1}{M}\sum_{j=1}^{M}\left(\widehat{PE}_j - PE_j\right), $$ {#eq:mapae}

over $M$ trials. The MAPAE measures the precision of the estimate and the MPAE its bias.

## Precision of cross-validation and out-of-sample error estimates {h=9409701d}
The figure shows the MAPAE of the RMSE estimate as a function of the order of the fitted AR model, for the three DGPs, with linear models, series of length 200 and 1 000 trials per DGP. Solid lines are the replication and dashed lines the values of Table 1 of @BergmeirHyndmanKoo2018. Lower is better.

In the AR(3) and MA(1) panels, 5-fold CV and LOOCV lie below OOS at every order, in the replication as in the paper. In the AR(12) panel the curves are close together and the levels are in the units of the accidental-deaths series.

@after
Raising the order of the fitted model shows the cost of nonDepCV in the readout: its MAPAE on the AR(3) DGP rises with the order, because removing every row within lag $p$ of a test row leaves fewer rows to estimate more coefficients. The MPAE criterion shows the bias instead of the precision.

## Replicated Table 1 of Bergmeir, Hyndman and Koo (2018) {h=dea81cbc}
The table compares the replication with the paper for the AR(3) model in every row, using the RMSE columns. On the AR(3) DGP the replication gives MAPAE 0.094 for 5-fold CV and for LOOCV, against 0.090 in the paper; 0.441 for nonDepCV against 0.630; and 0.137 for OOS against 0.158. The biases are 0.010, 0.006, 0.435 and 0.001, against 0.006, 0.002, 0.628 and −0.002. On the MA(1) DGP, 5-fold CV gives 0.089 against 0.102 and OOS 0.131 against 0.173.

The ordering of the procedures by precision (MAPAE) is reproduced in every panel: CV is more precise than OOS, and nonDepCV is the least precise and strongly biased upwards. The levels differ somewhat, as expected from independent simulations with randomly drawn coefficients. The conclusion of the paper (Section 7) is that CV is preferable to OOS when the models fit the data well.

## Interpretation of the replication {h=98ef5054}
For well-specified models, CV is more precise than OOS. On the AR(3) DGP with an AR(3) model, the MAPAE is 0.094 for 5-fold CV against 0.137 for OOS, and the bias of both is small. CV uses every in-set row both for estimation and for evaluation, whereas OOS evaluates on 20% of the in-set only, so its estimate has a larger variance. nonDepCV is the least precise procedure: removing the training rows within lag 5 of a test row leaves few rows, and with an AR(5) model its MAPAE reaches 0.838.

Under misspecification the bias differs between the replication and the paper. On the seasonal AR(12) DGP the replication gives an MPAE of −3 for CV and −4 for OOS, both small relative to the level of about 100. The paper reports a larger negative bias for CV, −60 against −34. The AR(12) coefficients of the replication are re-estimated on the accidental-deaths series, so the levels differ from the paper. The ordering by bias is reversed: in the replication CV is the less biased procedure, in the paper the more biased one.

A nonlinear model, estimated on 100 trials, gives the same ordering: an MLP with 3 lags on the AR(3) DGP has MAPAE 0.205 for CV against 0.230 for OOS, with biases 0.088 and 0.041. The practical rule is to use $K$-fold CV for autoregressions whose errors are uncorrelated, and to check that condition on the residuals.

## Overlapping targets {h=033666d3}
The condition of @BergmeirHyndmanKoo2018 fails by construction when the targets overlap. Take as target the mean load of the next $h$ days,

$$ y^{(h)}_t = \frac{1}{h}\sum_{j=1}^{h} y_{t+j}, \qquad \mathrm{Cov}\left(y^{(h)}_t, y^{(h)}_{t+1}\right) \ne 0. $$ {#eq:overlap}

Neighbouring rows share $h - 1$ of their $h$ target days, so their targets are strongly correlated and the forecast errors of a correct model follow an MA($h-1$) process, not a martingale difference sequence.

Under random $K$-fold CV a test row then has training neighbours with almost the same target and almost the same inputs. The model can score well on the test row by reproducing its neighbours, and the CV error underestimates the error on genuinely new data.

## Purging and embargo around one test fold {h=329c829b}
Purging, as described by @LopezDePrado2018, Chapter 7, removes from the training set every row whose target overlaps a test target. For a contiguous test fold $\mathcal{V}_k$, with first row $\min\mathcal{V}_k$ and last row $\max\mathcal{V}_k$, the training set is

$$ \mathcal{T}_k = \left\{ t : t < \min\mathcal{V}_k - g \right\} \cup \left\{ t : t > \max\mathcal{V}_k + g \right\}, $$ {#eq:purge}

where $g$ is the gap in rows around the fold. Purging removes the training rows within $g$ rows before the fold; the embargo removes the training rows within $g$ rows after it. The diagram shows the training rows in blue on both sides, the purged and embargoed rows in amber and the test fold in red.

The embargo is needed because the rows right after a test fold have inputs computed from observations inside the test period, so they carry test information into training even when their targets do not overlap. The gap is chosen from the construction of the data: for $h$-step targets, $g \ge h$ ensures that no training target overlaps a test target, and when the inputs are moving averages the length of the longest input window is added, so that no training input contains an observation of the test period.

## Cross-validation of a 7-day-ahead model with overlapping targets {h=fc4792d9}
The figure applies these designs to the daily mean load. The development sample runs from 25 February 2023 to 24 December 2024, 669 rows, and the target of each row is the mean load of the next 7 days, so neighbouring targets share six days. The model is a random forest on the 7- and 28-day moving averages of the load and the load of the last day.

The red curve is the MAE estimated by shuffled 5-fold CV and the blue curve by blocked 5-fold CV, both as functions of the purge and embargo gap; the dashed green line is the error of a rolling-origin evaluation on the last year of the in-set, and the dotted line marks the gap equal to the horizon. The shuffled curve stops at a gap of 3 days, after which purging leaves too few training rows to fit the model.

@after
The strip on the right shows the rows of the first fold. Under shuffled folds the test rows are scattered over the whole sample, so even a small gap purges most of the training data; under blocked folds the test rows form one block and the gap removes only its edges. The readout gives the training rows that remain in each case.

## Interpretation of purging and embargo {h=37399485}
Shuffled 5-fold CV without a gap is far too optimistic: its MAE is 122 MW, 59% below the rolling-origin error on the last in-set year, 299 MW. Purging corrects it partly: a 1-day gap gives 191 MW and a 3-day gap 273 MW. But purging a shuffled CV removes almost all training rows: 535 rows per fold remain without a gap, 135 with a 3-day gap and 16 in the first fold with a 7-day gap, too few to fit the forest.

Blocked folds with a 7-day purge and embargo give an MAE of 253 MW with 524 training rows per fold. The remaining gap to the rolling-origin error, and the much larger error of the in-set model in 2025–2026, 358 MW, are not caused by overlap. They come from change over time, which no resampling of the development sample can reveal; only evaluation on later data does.

## Question for the room #3 {h=968681bb}
A practitioner tunes the hyper-parameters of a random forest for the load by random 5-fold CV. The question is whether this is legitimate.

The answer depends on the target and the inputs, and the previous frames give both cases: the theorem of @BergmeirHyndmanKoo2018 for one-step targets and the purging experiment for overlapping ones.

## Answer #3 {h=1253eaf3}
For one-step targets with uncorrelated errors, random 5-fold CV is legitimate: this is the result of @BergmeirHyndmanKoo2018, and the condition is checked by a Ljung–Box test on the CV residuals. For multi-day targets, or for inputs that overlap through moving averages, it is not: the folds must be blocked, with purging and embargo of at least $h$ rows plus the length of the longest input window.

In both cases tuning by CV is a model-selection step on the development sample. The final claim about the tuned model needs later test data: a rolling-origin evaluation on a period that played no role in tuning, as the 358 MW error of the in-set model on 2025–2026 illustrates.

## Recap: validation for dependent data {h=4a6ead66}
One holdout is one draw; on the load, four-week holdouts give MAE ratios from 0.53 to 1.03 around a rolling-origin value of 0.770, and the block with Easter reverses the ranking. A rolling origin with origins fixed in advance averages over many draws. $K$-fold CV is valid for autoregressions with uncorrelated errors [@BergmeirHyndmanKoo2018], and the replication reproduces the ordering of their Table 1.

Overlapping targets require purging and embargo of at least the horizon [@LopezDePrado2018], preferably with blocked folds. A valid scheme still fails if information from after the origin enters the features, the pre-processing or the modelling choices; that is the subject of the next section.

## @end
The validation design determines which rows train the model and which rows score it. Rolling origins are the default; $K$-fold CV is a valid alternative for well-specified autoregressions, and blocked folds with purging and embargo are required when targets or inputs overlap. None of these designs removes the effect of change over time, which only later data reveal.

# Leakage
A correct validation design controls which rows train the model; it does not control what those rows contain. The fifth section defines leakage as the use of information that is not available at the forecast origin, shows a leaky pipeline on the load, classifies the forms leakage takes in time series, and examines a subtler case on macroeconomic data: revised data and real-time vintages.

## Channels of leakage into a forecast {h=adab9e1c}
Information from after the origin can enter a forecast through four channels: the features, which may be computed from future observations; the pre-processing, which may be fitted on the whole sample; the modelling choices, which may be made on the test results; and the data themselves, which may be revised after the origin. Each channel bypasses the validation design of Section 4, because the rows used for training are correct while their content is not.

The section starts with a leaky version of a day-ahead load pipeline, then gives the definition and the taxonomy of leakage, and ends with real-time vintages of US industrial production, a case in which the leak is hard to see and its effect has no predictable sign.

## Clean and leaky day-ahead pipelines {h=246ae15f}
The figure compares five day-ahead forecasts of the load over 16 333 target hours from 1 January 2025 to 12 November 2026; the last 11 hours of the sample are dropped because their centred 24-hour mean would need hours that are not yet in the data. The clean pipeline is a ridge regression for each target hour on inputs available at the issue time, 12:00 of the previous day: the latest observed load at the same hour, which is 24 hours before the target for the hours up to 11:00 and 48 hours before it for the later hours; the load 48 and 168 hours before the target; the load at 11:00 of the previous day, the last complete hour; hour and weekday dummies and a holiday flag. Its inputs are standardised with the mean and standard deviation of the training window.

The three leaky variants change one element each. The first standardises the inputs with the mean and standard deviation of the whole sample. The second and third add a moving average of 24 or 3 hours centred on the target hour, a feature that looks like smoothing but contains the target and the hours after it. The seasonal naive forecast with lag 168 is the reference.

@after
Widening the centred window from one to 24 hours dilutes the leak without removing it: at one hour the feature is the target itself and the error vanishes, and at every width up to 24 hours the leaky pipeline stays more accurate than the clean one. A wider window does not make the feature legitimate; it only makes the false gain smaller and therefore harder to recognise.

## Interpretation of the load pipelines {h=b1e11236}
The clean pipeline is a real improvement: its MAE is 311 MW against 414 MW for the seasonal naive forecast, 24.9% lower, with every input available at the issue time.

The centred moving averages produce false gains. With a 24-hour window the MAE falls to 267 MW, a further improvement that looks plausible; with a 3-hour window it falls to 34 MW, 91.8% below the seasonal naive forecast, because the 3-hour window contains the target itself. Full-sample scaling changes the MAE by 0.0001%. The leak is almost invisible here because a linear model with stable inputs is nearly invariant to the scaling constants; it is still invalid, and with drifting inputs or nonlinear models the effect can be large.

## Definition of leakage {h=db49f3a8}
@KaufmanEtAl2012 define leakage as the use of information about the target that would not be legitimately available at prediction time. In the notation of Section 1, a leaky forecast is

$$ \hat y_{t+h|t} = f\left(\mathcal{F}_{t'}\right) \text{ with } t' > t \qquad \text{instead of} \qquad f\left(\mathcal{F}_t\right), $$ {#eq:leak}

where $\mathcal{F}_{t'}$ is an information set from after the origin, often the full sample $\mathcal{F}_T$. They distinguish two channels: leaking features, inputs that encode the target, and leaking training examples, test rows used for training.

@KapoorNarayanan2023 survey leakage across the sciences that use machine learning. They find 294 papers in 17 fields affected and organise the cases in a taxonomy of eight types. The next frame translates that taxonomy into the forms it takes in time-series forecasting.

## Taxonomy of leakage in time series {h=50f29901}
Each of the eight types of @KapoorNarayanan2023 has a time-series counterpart. The absence of a clean train–test split corresponds to using the test period during development. Pre-processing on training and test data together corresponds to full-sample scaling, detrending, decomposition or imputation. Feature selection on training and test data corresponds to choosing lags or variables on the whole sample. Duplicates correspond to overlapping windows that appear in both training and test data.

Illegitimate features correspond to centred moving averages and to aggregates of the target day. Temporal leakage corresponds to training data from after the cut-off, for example when the series of a panel are cut at different dates. Non-independence between training and test data corresponds to overlapping targets without purging. Sampling bias in the test set corresponds to a test period chosen after seeing the results. Every row of the table is a check in the protocol of Section 6.

## Leakage as an information-set violation (1/2) {h=eb1f3233}
Two of the most common leaks can be written as violations of @eq:task. Full-sample scaling standardises an input with the statistics of the whole sample,

$$ \tilde x_s = \frac{x_s - \hat\mu_T}{\hat\sigma_T} \quad \text{instead of} \quad \tilde x_s = \frac{x_s - \hat\mu_t}{\hat\sigma_t}, \qquad s \le t, $$

where $\hat\mu_T$ and $\hat\sigma_T$ include the test period. The scaled input at time $s$ then depends on observations after the origin $t$.

A centred moving average of width $w$,

$$ \bar y^{c}_t = \frac{1}{w}\sum_{j=-\lfloor w/2\rfloor}^{\lceil w/2\rceil - 1} y_{t+j}, $$ {#eq:centred}

uses $y_{t+1}, \dots$, values after the time to which it is attached. Used as a feature for the target at $t$, it contains the target and its successors. The trailing average $\frac{1}{w}\sum_{j=0}^{w-1} y_{t-j}$ smooths the same series with legitimate information only; in pandas the difference is the argument `center=True`.

## Leakage as an information-set violation (2/2) {h=55d42590}
Model selection on the test set is a leak of choices rather than of data:

$$ \hat m = \arg\min_m \mathrm{MAE}_{\mathrm{test}}(m) \;\Rightarrow\; \mathrm{MAE}_{\mathrm{test}}(\hat m) \text{ is biased downwards}, $$

where $m$ ranges over candidate models or hyper-parameters. The minimum of many noisy test errors is smaller than the expected error of the selected model, and the bias grows with the number of candidates.

Revised data leak through the vintage. With $y_s^{(v)}$ the value of period $s$ as published at date $v$, a real-time forecast uses $v \le t$, while a pseudo-out-of-sample forecast on today's database uses the latest vintage, which contains revisions published after $t$. Foundation models add a further channel: benchmark series may be part of the pretraining corpus. GIFT-Eval provides a pretraining set from which its test series are excluded [@AksuEtAl2024]; contamination checks of this kind are the subject of Chapters 10 and 13.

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

## Cross-learning in batched foundation-model calls {h=16aed5db}
Foundation models are usually called on many inputs at once, to save time. In a backtest the inputs of one call are often consecutive forecast days of the same series. Without cross-learning, each forecast depends only on its own input, $\hat y_i = f(x_i)$. With cross-learning, the model attends across all inputs of the call, $\hat y_i = f(x_i; x_1, \dots, x_B)$, through the group attention of @AnsariEtAl2025. This helps when the inputs are related series, such as the sales of many products.

In a rolling-origin backtest the same mechanism opens a leak. If day $d_i$ and a later day $d_j$ share a call, the history of $d_j$ contains the realised prices of $d_i$ whenever the two days are less than the length of the history apart. With 720 hours of history, every earlier day of an 8-day call is exposed. The default matters: in the library of @Amazon2026, cross-learning is off for Chronos-2, while Chronos-3 (December 2026) switches it on and also clips forecasts at zero, which is wrong for prices that can be negative.

## Cross-learning and the day-ahead price forecast {h=d994897a}
The experiment uses the open benchmark of @LagoEtAl2021: the day-ahead prices of France and Belgium, with the French generation and load forecasts, their difference and a holiday flag as covariates known for the forecast day. Chronos-2 forecasts each day of 2016 from 720 hours of history, zero-shot. Three designs differ only in what shares a call: no cross-learning; cross-learning with 8 consecutive days of one market per call; and cross-learning with 8 days that are 46 days apart, so that no history contains another day of the call. The bars show the change in MAE against the design without cross-learning, by the number of later days of the call whose history contains the prices of the forecast day.

## Interpretation of the cross-learning experiment (1/2) {h=d50825e4}
Cross-learning changes the forecasts: an hourly forecast moves by 1.94 EUR/MWh on average, and by up to 191 EUR/MWh. The forecast of a day therefore depends on which other days happen to share its call, a property that a forecast should not have.

For Chronos-2 on these prices the change does not pay. The MAE is 4.33 without cross-learning, 4.40 with consecutive calls and 4.53 with spaced calls. The consecutive design is 1.7% worse, with a mean daily difference of 0.07 EUR/MWh and a 95% interval of [−0.06, 0.21]. The spaced design is 4.7% worse, a significant difference of 0.20 [0.06, 0.34]. The intervals use a Bartlett HAC variance of the daily differences, as in the rest of the chapter.

## Interpretation of the cross-learning experiment (2/2) {h=b1f29dea}
If Chronos-2 read the leaked prices, the days whose prices sit in many later histories would gain most. They do not: these days change by 0.2% ($p$ = 0.938), the days whose prices sit in three or fewer later histories by 3.0% ($p$ = 0.188), and the slope of the daily difference on the number of later days is −0.038 ($p$ = 0.33).

An undetected leak is still a leak. Another model, another market or a longer history may exploit it, and a backtest that lets one forecast read realised values of the test period is no longer a pseudo-out-of-sample forecast, whatever its result. The rule of the course follows: switch cross-learning off in backtests, or put a single forecast origin in each call, and read the defaults of a library before the first run.

## Recap: leakage {h=1ab4764f}
Leakage, in the definition of @KaufmanEtAl2012 and the survey of @KapoorNarayanan2023, is the use of information not available at prediction time. It enters through features, training rows, pre-processing, modelling choices and data vintages. Centred features produce spectacular false gains: on the load, a real gain of 24.9% becomes 91.8% with a centred 3-hour mean.

Other leaks are small or hard to see: full-sample scaling changed the MAE very little here, and revised data make the errors look smaller than they are in real time. Such leaks cannot be detected from the results and must be prevented by construction. Library defaults can leak as well: with cross-learning, a batched call lets one forecast day read the realised prices of another. The protocol of the next section turns Sections 1 to 5 into rules that do this.

## @end
Every leak in this section is a violation of @eq:task: a feature, a scaling constant, a model choice or a data value that depends on information after the origin. The audit that finds them is an audit of time stamps, carried out on the pipeline rather than on its results.

# The AITS backtest protocol
The sixth section writes the answers of the previous sections as a protocol. It lists what is registered before any model is fitted, what is decided on training data only, and what is reported; every chapter, seminar and project of the course follows it.

## Purpose of the backtest protocol {h=cff9d078}
A forecasting claim is checkable when another researcher can reproduce the comparison and verify that no choice depended on the test results. The protocol collects the conditions that make this possible: the task of Section 1, the baselines of Section 2, the measures of Section 3, the validation design of Section 4 and the leakage rules of Section 5.

The protocol is applied throughout the course. Every chapter reports its results under it, every seminar exercise that evaluates a forecaster uses it, and the projects are pre-registered with it. The section ends with an application: the claim of Section 2 about foundation models is tested on the Romanian load.

## The AITS backtest protocol (1/2) {h=2afff8df}
Before any model is fitted, the following are registered: the target, its frequency and the information set; the horizons $1, \dots, H$ and the set of origins $\mathcal{O}$; the test period; the baselines, at least the naive forecast and the seasonal naive forecast for every relevant period; and the error measures together with their aggregation across series. These choices define the comparison and cannot be revised after the results are seen.

Everything else is decided on training data only: features, scaling, imputation, hyper-parameters and the choice of model, including the scales of MASE and RMSSE. The validation design is part of this group: the window type, the refit frequency and the gap, which covers both publication lags and the purging and embargo of overlapping targets.

## The AITS backtest protocol (2/2) {h=db0db55b}
The report gives per-horizon tables and averages over origins, relative errors against the baselines aggregated by geometric means, and the number of models tried. The number of models matters because selection among many candidates biases the best test error downwards, as Section 5 showed; a statistical comparison, with the Diebold–Mariano test and the model confidence set of Chapter 13, accounts for it.

Foundation models add one rule. Before any zero-shot comparison, the overlap between the evaluation data and the pretraining data is checked, following Chapters 10 and 13; a zero-shot result on series the model has seen during pretraining is not out of sample.

## Common pitfalls in forecast evaluation {h=315e71a6}
@HewamalageAckermannBergmeir2023 list the pitfalls that recur in published forecast evaluations: benchmarks that are missing or too weak; error measures that are undefined for the data, or summaries that mix scales; leakage through pre-processing, features or overlapping windows; a single test split, or non-stationary test periods summarised by one number; and conclusions drawn from many comparisons without a statistical test.

Each pitfall corresponds to one line of the protocol: the registered baselines, the registered measures and aggregation, the training-only decisions, the rolling origin with per-horizon reporting, and the report of the number of models together with a statistical comparison.

## Zero-shot foundation models on the Romanian day-ahead load {h=92a69c3f}
The protocol is now applied to the claim met in Section 2: that pretrained models forecast the load without any training on it. The post quoted there gave one site and four days; here the claim receives a design. The design is the day-ahead design of Section 2, unchanged: the forecast is issued at 12:00 of day $d-1$ and its targets are the 24 hours of day $d$, for 681 origins from 1 January 2025 to 12 November 2026.

Three foundation models are evaluated zero-shot, which means that no parameter is fitted on the target series: Chronos-2 (Amazon), TimesFM 2.5 (Google) and TiRex (NX-AI). Each receives the last 56 days of load, a length fixed before the evaluation, and its point forecast is the median of its predictive distribution, the consistent forecast under absolute loss (Section 3). A fourth variant gives Chronos-2 two calendar inputs, a holiday flag and a weekend flag, for the past and for the target day.

There are two comparators. The seasonal naive forecast with lag 168 hours is the null of Section 2. The day-ahead forecast of the transmission system operator, published by ENTSO-E, is the forecast actually used to run the system.

## Day-ahead errors of foundation models and of the system operator {h=7f141440}
The chart gives the mean absolute error of each forecast, separately for the 652 target days that are not public holidays and for the 29 public holidays of the sample.

## Interpretation of the day-ahead comparison {h=0c195420}
The foundation models beat the seasonal naive. Chronos-2 has a mean absolute error of 247 MW against 414 MW, which is 40% lower, without any training on the Romanian load; TiRex reaches 283 MW and TimesFM 2.5 304 MW. Against the null of Section 2 the claim holds.

Against the system operator it does not. The operator forecast has a mean absolute error of 127 MW, and the error of Chronos-2 is 1.94 times higher. The mean daily difference is 120 MW, with a 95% interval of [104, 135] computed from a standard error that is robust to autocorrelation over 7 days; the interval, the mean plus and minus 1.96 standard errors, is far from zero. The comparator decides the conclusion, as it did for the daily load in Section 2.

Public holidays double the errors of the models. Chronos-2 has 233 MW on the other days and 546 MW on holidays, while the operator has 126 MW and 156 MW. The calendar inputs change little: on holidays Chronos-2 has 528 MW with the two flags and 546 MW without them.

## Protocol check of the day-ahead comparison {h=a5f8c9f6}
The comparison is read against the protocol. The origins, the measure and the 56-day input of the models were fixed before the evaluation, and four model forecasts were tried, all four reported.

The information sets differ, and the report must say so. The models use the past load and the calendar flags only; temperature, a main driver of the load, is not among their inputs. The operator forecast is the published product, built with the operator's own inputs.

The protocol also asks for a pretraining-overlap check. The weights of TiRex were first released in May 2025, those of TimesFM 2.5 in September 2025 and those of Chronos-2 in October 2025, so the first part of the test period precedes the releases. The 377 target days from 1 November 2025 come after all three. On these days Chronos-2 has a mean absolute error of 246 MW, against 129 MW for the operator and 406 MW for the seasonal naive. The ranking of the full sample is unchanged, so the result does not rest on days the models could have seen during pretraining.

## Evidence from the Belgian load {h=751af69e}
A public benchmark gives a second country. @Hamataj2026 forecasts the Belgian load, published at 15-minute steps, for the 365 days of 2025, with the forecast issued at 18:00 of the previous day. The models receive the past load, the calendar, a holiday flag and a temperature forecast, and the comparator is the day-ahead forecast published by the operator Elia.

The benchmark reports the weighted absolute percentage error,

$$ \mathrm{WAPE} = 100 \, \frac{\sum_{t} |y_t - \hat y_t|}{\sum_{t} |y_t|}, $$

the total absolute error divided by the total load over all scored periods $t$. In Belgium Chronos-2 has 2.96% and Elia 3.04%, a difference inside its 95% interval; on the Romanian load Chronos-2 has 4.13% and the operator 2.12%. The two designs differ in the issue time and in the temperature input, so the two gaps are not directly comparable.

One finding is common to both countries. On the 9 Belgian public holidays that fall on a weekday the models have a WAPE between 7.1% and 7.8%, against 3.4% for Elia.

The author states two limits. The context length and the inputs of each model were chosen on the 2025 test year, and two of the three models were released after 2025.

## Recap: the backtest protocol {h=c5bc6ab8}
The protocol fixes the task, the origins, the horizons, the baselines and the measures first; makes every other choice on training data; and reports per horizon, against the baselines, with the number of models tried. It is short because each rule answers one failure mode documented in the previous sections.

Applied to zero-shot foundation models on the Romanian load, the protocol gives a two-sided answer: the models are ahead of the seasonal naive and behind the system operator, and public holidays double their errors.

The same rules apply when the pipeline is not written by the researcher. The last section asks how they apply when an AI assistant writes the code.

## @end
The protocol is the operational form of the chapter's question. A result produced under it can be checked; a result that violates one of its rules may still be correct, but it is not evidence until the violation is removed.

# AI for scientific discovery
The last section applies the chapter to its own open question: how large published machine-learning gains in forecasting are once they are re-evaluated without leakage, and how an AI assistant can speed up such a re-evaluation without becoming a new source of error.

## Open research question: ML gains without leakage {h=9f9083dd}
How large are published machine-learning forecasting gains under leakage-free evaluation? Outside forecasting the question has been studied systematically: @KapoorNarayanan2023 found leakage that invalidates results in hundreds of papers. In forecasting the forms of leakage are temporal, a centred window or a full-sample scaling step, and they are often invisible in the paper, which reports the accuracy but not the time stamps of the inputs.

An answer requires re-running published pipelines under the protocol of Section 6. This is laborious work of reconstruction and replication; an AI assistant can speed it up, provided the human checks every step.

## AI assistants in the research process {h=43e6e119}
The loop has four stages. For the literature, an assistant can be asked to "list papers that forecast hourly electricity load with ML and report MAPE below 2%; give DOIs", and every DOI it returns is checked on Crossref for title, authors and year.

For hypotheses and code, prompts such as "mark every feature in this list that uses data after the forecast origin" and "write a scikit-learn pipeline with the paper's split and a second one with rolling origins" produce a first audit and a first implementation. For robustness and critique, "which choices in this pipeline were made on the test data?" directs the assistant at the choices of Section 5. For the report, the assistant drafts and the researcher verifies every claim, number and reference line by line.

## Checks by the researcher {h=27818615}
The human checks the time stamp of every input. The patterns to look for in code are concrete: `center=True` in a rolling window, `fit_transform` applied to the full data frame, `shuffle=True` in a splitter, and backward-fill imputation, which copies future values into the past. Each of them is a leak of Section 5 in one line of code.

The human also checks the numbers and the design. Every reported number is reproduced by code, never taken from the assistant's text. The origins, horizons and baselines must have been fixed before the results, and the number of variants tried must be recorded: asking an assistant for many variants and keeping the best is selection on the test set.

## Project idea {h=8191e55a}
The project re-evaluates a published machine-learning study of load or price forecasting under the AITS protocol. The pipeline is reconstructed and the time stamp of every input is listed; the model is re-evaluated on rolling origins, against seasonal naive baselines, with MASE and the geometric mean of the relative MAE per horizon; and the gain is reported before and after removing each leak.

The doctoral extension develops a leakage test: a comparison of errors on shuffled folds and on blocked, purged folds, with its distribution under the null of no leakage calibrated by simulation, as in the Monte Carlo design of @BergmeirHyndmanKoo2018. The data are the Romanian load and prices from Energy-Charts, and FRED-MD with ALFRED vintages for macroeconomic targets.

# Conclusions
The last section collects the answers of the chapter. Each section answered one part of the question of when a forecasting result counts as evidence, and the answers together are the protocol used in the rest of the course.

## Conclusions (1/2) {h=15461e27}
A forecast is a function of the information set at the origin, and data enter that set on their publication date; for the day-ahead load the origin is the issue time at noon, not the end of the day. The recursive, direct and MIMO strategies trade bias against variance, and on the load the direct models were more accurate at most hours because a single linear one-step model cannot represent hour-specific dynamics.

The seasonal naive forecast with the right period is a strong null: on the Romanian load, lag 168 has a MASE of 0.969, and lag 24 wins only from Wednesday to Friday. A rolling weekly mean, by contrast, is a weak comparator for daily load. Among the error measures, the loss fixes the functional that is rewarded, the mean, the median or a quantile; percentage measures need positive data with a natural zero; and relative errors are aggregated with the geometric mean.

## Conclusions (2/2) {h=1ecedc0a}
On validation, a single holdout can reverse a ranking, as the Easter block of 2025 did on the load, while rolling origins average over many test periods. $K$-fold CV is valid for autoregressions with uncorrelated errors, and overlapping targets need purging and embargo. On leakage, a centred 3-hour mean turned a real gain of 24.9% into a false one of 91.8%, while other leaks, such as full-sample scaling and revised data, move results in either direction and cannot be detected from the results.

The protocol fixes the task, the origins, the baselines and the measures before any fit and makes every other choice on training data; the same rules apply in every chapter. Applied to zero-shot foundation models on the Romanian load, it places them ahead of the seasonal naive and behind the system operator. Chapter 2 applies them at scale: statistical benchmarks on the thousands of series of the M competitions.
