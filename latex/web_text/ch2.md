<!--
Course text of the web version, Chapter 2 (EN). Inserted into the page by latex/build_web_lecture.py.
Format: # section title (introduction), ## slide title {h=hash} (text), @after (text after the live block), ## @end (summary).
Numbered equations: $$ ... $$ {#eq:label}, reference @eq:label. Citations: @Key -> Author (year), [@Key] -> (Author, year).
Current hashes: python3 latex/build_web_lecture.py 2 --hashes
-->

## @intro

@epigraph Hyndman2020
Forecasting competitions are now so widespread that it is often forgotten how controversial they were when first held, and how influential they have been over the years.

@text
Every method in this course is a candidate replacement for something that already works. Before a neural network or a foundation model can claim progress, it must be compared with forecasts that run automatically on thousands of series, have a published specification and a documented record: exponential smoothing, ARIMA with automatic order selection, the Theta method and simple combinations of them. These are the benchmarks of the M competitions, the large forecasting experiments that started with 111 series in 1979 and reached 100,000 series in M4.

The chapter reads the evidence of these competitions, writes down the benchmark models and the algorithms that select them, and explains why averaging forecasts with equal weights is so hard to improve on. It then replicates the benchmark row of M4 on the 414 hourly series with the specification of the competition: the naive methods reproduce the official numbers exactly and SES and Theta series by series, while Holt and the damped trend depend on the optimiser. The same benchmarks, run on the Romanian load with the day-ahead protocol of Chapter 1, do not beat the weekly seasonal naive forecast.

The last part asks why machine learning lost in M3 and M4 and won in M5. The answer of the chapter is that the early comparisons fitted flexible models to one short series at a time; trained across series, the same network improves with every series added. Global models are the subject of Chapter 3.

@chart repl
OWA (overall weighted average of sMAPE and MASE relative to Naive2) of the replicated and the official M4 benchmarks on the 414 hourly series of M4.

@goals
- **Read** the design, the error measures and the findings of the M competitions, from M1 to M6.
- **Write** and estimate the exponential smoothing state space models, seasonal ARIMA and the Theta method, and explain their automatic selection at scale.
- **Derive** optimal combination weights and explain the forecast combination puzzle by the estimation error of the weights.
- **Replicate** a published benchmark exactly from its specification, and transfer it to new data under a fixed protocol.
- **Explain** why local machine-learning models lost to statistical benchmarks and what changes when one model is trained across series.

@plan
- The M competitions and empirical forecasting research | Scale, design, error measures (sMAPE, MASE, OWA, WRMSSE) and main findings of M1 to M6.
- Exponential smoothing at scale | SES, Holt, the damped trend and Holt–Winters; ETS state space models, likelihood and selection by AICc.
- ARIMA at scale | Seasonal ARIMA, unit-root tests for the differences and the stepwise search of Hyndman and Khandakar.
- The Theta method | Theta lines, the M3 implementation, Theta as SES with drift, optimised and dynamic Theta models.
- Forecast combinations | Optimal weights for two and many forecasts, the combination puzzle, the Comb benchmark and FFORMA.
- Case study: the M4 benchmarks on M4 Hourly | Seasonality test, decomposition and benchmarks replicated, then run on the Romanian load.
- Early results of machine learning in forecasting competitions | Local and global networks on M4 Hourly: data per series, overfitting and cross-learning.
- AI for scientific discovery | What an AI assistant can contribute to a replication, and what the human has to check.

## Today's question {h=a9d7cb06}
The question of the chapter is which forecast a new method has to beat. A benchmark in the sense used here is more than a method: it is a method together with a complete specification and a score obtained on public data, so that anyone can run it again and obtain the same numbers. It must also run without an analyst, because the comparison has to be made on thousands of series rather than on one.

The answer is the set of benchmarks of the M competitions: exponential smoothing, ARIMA, the Theta method and their combinations. They were selected by decades of competition results rather than by theory, and their code has been published since M4. The quotation of @BatesGranger1969 at the top of the slide states the finding that runs through the whole chapter: a combination of forecasts can have a lower mean squared error than either of its members. Global machine-learning models, which use the same benchmarks as their reference, follow in Chapter 3.

## Roadmap of the chapter {h=bc8e96bb}
The chapter moves from evidence to methods, then to a replication. The first section reads the M competitions as experiments: what was compared, on which data, with which error measures, and what was found. Sections 2 to 5 write down the methods that won: exponential smoothing and ARIMA with automatic selection, the Theta method, and forecast combinations.

Section 6 replicates the benchmark row of M4 on the hourly series and transfers the same benchmarks to the Romanian load under the protocol of Chapter 1. Section 7 uses the same hourly data to explain why machine learning lost in M3 and M4 and won in M5, and the last section asks what an AI assistant can and cannot do in such a replication.

## Prerequisites for Today (1/2) {h=968f303a}
The ARIMA models of TSA, Chapter 2 are written with the backshift operator $B$, defined by $By_t = y_{t-1}$. An ARMA($p$, $q$) process satisfies $\phi(B)y_t = c + \theta(B)\varepsilon_t$, with polynomials $\phi$ and $\theta$ of degrees $p$ and $q$; an ARIMA($p$, $d$, $q$) process is an ARMA process after $d$ differences $(1-B)^d y_t$. The number of differences is chosen by the unit-root tests of TSA, Chapter 3, the augmented Dickey–Fuller (ADF) test and the KPSS test.

Seasonality enters through the period $m$, the number of observations in one cycle: 24 for hourly data with a daily cycle. Seasonal differences $(1-B^m)y_t$ remove a stable seasonal pattern, and exponential smoothing and the Holt–Winters method appear in TSA, Chapter 4 as recursions. This chapter adds their statistical models.

## Prerequisites for Today (2/2) {h=91140604}
The error measures are those of Chapter 1. The symmetric mean absolute percentage error over a horizon $h$ is $\text{sMAPE} = \frac1h\sum_{j=1}^h 200|y_{n+j}-\hat y_{n+j}|/(|y_{n+j}|+|\hat y_{n+j}|)$, and the mean absolute scaled error (MASE) divides the mean absolute error by the in-sample mean absolute error of the seasonal naive forecast. The backtest protocol of Chapter 1, with origins fixed in advance, baselines and scaled measures aggregated by geometric means of relative errors, is used again in the case study.

Model selection relies on the likelihood. Maximum likelihood estimates the parameters, and Akaike's information criterion $\text{AIC} = -2\log L + 2k$, with $k$ the number of estimated parameters, trades the fit against the number of parameters. Section 2 uses its small-sample correction.

## Learning outcomes {h=e4e6ebde}
The first outcome is the ability to read the evidence of the M competitions: their data, horizons and findings, and the measures sMAPE, MASE, OWA and WRMSSE on which their rankings rest. The second is to write and estimate the benchmark models: the ETS state space models with the damped trend, seasonal ARIMA and the Theta method.

The remaining outcomes concern methods at scale. A reader of the chapter can explain how a model is selected automatically on each of thousands of series, by AICc over the ETS family and by the Hyndman–Khandakar algorithm for ARIMA; can combine forecasts and explain why estimated weights often lose to equal weights; and can replicate a published benchmark exactly, first on M4 Hourly and then on new data.

## Data used in this chapter {h=acff94b9}
The case study uses the 414 hourly series of M4, each with 48 test hours, from the official M4 repository, together with the official forecasts of the benchmarks and the official results by frequency from the file "Evaluation and Ranks.xlsx". These are the data on which the benchmark row of the competition was computed, so a replication can be compared with it number by number.

The transfer to new data uses the hourly electricity load of Romania from 1 January 2023, from Energy-Charts (Fraunhofer ISE) and the ENTSO-E transparency platform, the series of Chapter 1. The combination puzzle is studied on two simulated forecasts with correlated errors. All sources are public and need no account or key.

## Reading and tools {h=bdc59371}
@Hyndman2020 tells the history of forecasting competitions, and the two papers of @MakridakisSpiliotisAssimakopoulos2020 and @MakridakisSpiliotisAssimakopoulos2022 describe M4 and M5. On methods, @HyndmanEtAl2008 is the reference for exponential smoothing in state space form, @HyndmanKhandakar2008 for automatic ETS and ARIMA, and @WangEtAl2023 review forecast combinations. Chapters 8 and 9 of @HyndmanAthanasopoulos2021 cover exponential smoothing and ARIMA at textbook level.

The code of the chapter is in the Quantlets folder Ch_02. It uses the Python package statsforecast, whose ETS and AutoARIMA are ports of the functions ets and auto.arima of the R package forecast, and the lecture notebook runs the same computations in Google Colab.

# The M competitions and empirical forecasting research
The first section treats forecasting competitions as experiments. Theory ranks methods under assumed data-generating processes; a competition ranks them on held-out data from many real series, and its result is a distribution of errors rather than a theorem. The section describes the scale and the design of the M competitions, the error measures on which their rankings rest, and the findings that every later chapter of the course takes as its starting point.

## Motivation and scope of the M competitions {h=6ac459e5}
Which forecasting methods are accurate on real data is an empirical question. A theoretical result states that a method is optimal if the data follow a given model; whether the data of a company or of an economy follow that model cannot be settled by the theorem. A competition answers the question directly: many methods forecast the same held-out data, and their errors are compared.

Chapter 1 fixed the protocol for one series: origins, horizons, baselines and error measures registered before the models are fitted. The M competitions apply such a protocol to thousands of series at once, so their result is a distribution of errors over series, summarised by averages of scaled measures. The section covers the scale of the competitions, their design and error measures, and their main findings.

## Scale of the M competitions {h=cbe26902}
The chart plots the number of series of each competition against its year on a logarithmic scale, with the number of submitted methods or teams in the labels. The first study, by @MakridakisHibon1979, used 111 series; M1 [@MakridakisEtAl1982] used 1001, M3 [@MakridakisHibon2000] 3003 and M4 [@MakridakisSpiliotisAssimakopoulos2020] 100,000. For M6 the count is of financial assets rather than series.

@after
Switching the plot to the number of entries shows a second change: M1 and M3 compared 24 methods each, many of them run by the organisers, while M5 was run on Kaggle and attracted 5,507 teams [@MakridakisPetropoulosSpiliotis2022]. Makridakis and Hibon (1979) and M2 have no comparable count of entries.

## Interpretation of the competition scale {h=8e849214}
The number of series grew by about three orders of magnitude in four decades, from 111 series in 1979 to 3003 in M3 and 100,000 in M4. With 100,000 series, differences of a few percent in average accuracy are well determined, and a method can no longer be tuned by hand for each series: the comparison is between automatic procedures.

The nature of the entries changed as well. In M1 and M3, 24 methods were compared, many of them run by the organisers; in M5, 5,507 teams competed on Kaggle. Two competitions are small by design: M2 forecast 29 series in real time, with information from the companies, and M6 forecast and traded 100 financial assets in real time. Their purpose was realism, not statistical power.

## Forecasting accuracy before the M competitions {h=4203a421}
Before the M competitions, the comparison of forecasting methods rested on small studies. @NewboldGranger1974 compared Box–Jenkins models, exponential smoothing and their combination on a set of economic series. @MakridakisHibon1979 extended the comparison to 111 series and read their results before the Royal Statistical Society: simple methods were about as accurate as Box–Jenkins models.

The discussion that followed was critical, and several discussants, among them Priestley, objected on theoretical grounds. Makridakis and Hibon replied that the empirical evidence disagreed with the theoretical arguments. @Hyndman2020 recalls how controversial competitions were at the time and how influential they became. The controversy is the reason the later competitions were designed as experiments open to every method.

## The M1 competition (1982) {h=08730253}
M1 [@MakridakisEtAl1982] compared 24 methods on 1001 yearly, quarterly and monthly series, with horizons of 6, 8 and 18 periods; the Box–Jenkins method, which required the identification of a model for every series, was run on a subsample of 111 series. The competition was organised by Spyros Makridakis at INSEAD, and experts ran their own methods on the same series.

Among its conclusions is the one quoted on the slide: combining the forecasts of a few methods improves accuracy beyond that of the individual methods combined. This finding has been confirmed by every later competition and is the subject of Section 5.

## The M2 and M3 competitions {h=e5f5b6c7}
M2 [@MakridakisEtAl1993] tested the realism of the earlier results. Twenty-nine series, 23 from four companies and 6 macroeconomic series, were forecast in real time, and the forecasters could ask the companies for additional information. The question was whether judgement and inside information would change the conclusions drawn from the earlier, purely statistical comparisons.

M3 [@MakridakisHibon2000] returned to scale with 3003 series: 645 yearly, 756 quarterly, 1428 monthly and 174 other, with horizons of 6, 8, 18 and 8. Of its 24 entries the most accurate overall was the Theta method of @AssimakopoulosNikolopoulos2000 [@Hyndman2020]. For two decades M3 was the reference data set on which new methods were tested, among them the machine-learning comparison of @MakridakisSpiliotisAssimakopoulos2018a and the Theta models of @FiorucciEtAl2016.

## The M4 competition (2018) {h=630e952d}
M4 [@MakridakisSpiliotisAssimakopoulos2020] used 100,000 series at six frequencies: 23,000 yearly, 24,000 quarterly, 48,000 monthly, 359 weekly, 4,227 daily and 414 hourly, with horizons of 6, 8, 18, 13, 14 and 48. Sixty-one methods were ranked, 49 submissions and 10 benchmarks, with automatic ETS and ARIMA added as standards of comparison. The competition ran from 1 January to 31 May 2018 and was organised by the University of Nicosia with the Forecasting and Strategy Unit of the National Technical University of Athens.

M4 asked for prediction intervals as well as point forecasts, and it published the code of its benchmarks. This makes the benchmark row reproducible, which Section 6 tests on the hourly series.

## The M5 competition (2020) {h=e67fea6b}
M5 [@MakridakisSpiliotisAssimakopoulos2022] used 42,840 series of Walmart unit sales: 3,049 products in 10 stores in California, Texas and Wisconsin, organised in 12 levels of aggregation, from single products in single stores to total sales, with a horizon of 28 days. It ran on Kaggle from March to June 2020, with 5,507 teams in the accuracy track and 892 in the uncertainty track [@MakridakisPetropoulosSpiliotis2022].

The data differed from those of M4 in ways that matter for machine learning: many related series, calendar and price information, and a hierarchy. The winning entry was based on multiple direct and recursive LightGBM models, gradient-boosted trees trained across series. M5 is the first M competition won by a pure machine-learning method.

## The M6 competition (2022–2023) {h=efb49e3b}
M6 [@MakridakisEtAl2025] combined forecasting with investment decisions. From February 2022 to February 2023, in 12 monthly rounds, participants forecast the returns of 50 S&P 500 stocks and 50 international exchange-traded funds and formed portfolios. Forecasts were scored by the ranked probability score of the return quintiles, decisions by a variant of the information ratio of the portfolio.

Financial returns have low predictability, so the ranking of participants over one year is noisy, and the evaluation design matters more than the identity of the winners. M6 is the exception among the M competitions: its targets are close to unpredictable, and its lessons concern the scoring of probabilistic forecasts and decisions, the subject of Chapter 4.

## Design of the M competitions {h=654b7e73}
The table summarises the competitions: series, horizons, main measures and entries. The measures changed with the data. M1 ranked methods by MAPE, ranks and other measures; M3 used sMAPE; M4 used sMAPE, MASE and their combination, OWA; M5, with many intermittent sales series, used the weighted root mean squared scaled error; M6 used the ranked probability score and the information ratio.

Two rules are common to all of them. The test data are hidden until the submission deadline, so no method can be tuned on them, and from M4 onwards the benchmarks are published with their code. The first rule is the competition version of the protocol of Chapter 1; the second makes the benchmarks reusable outside the competition.

## Error measures of M4 (1/2) {h=343804d8}
For one series with $n$ training observations, test values $y_{n+j}$ and forecasts $\hat y_{n+j}$, $j = 1,\dots,h$, the symmetric MAPE is

$$ \text{sMAPE} = \frac1h \sum_{j=1}^{h} \frac{200\,|y_{n+j}-\hat y_{n+j}|}{|y_{n+j}|+|\hat y_{n+j}|}. $$ {#eq:smape}

It is bounded by 200 and defined whenever the actual value and the forecast are not both zero; Chapter 1 showed that it is not symmetric in the sense of treating over- and under-forecasts alike.

The mean absolute scaled error of @HyndmanKoehler2006 divides the mean absolute error by the in-sample mean absolute error of the seasonal naive forecast:

$$ \text{MASE} = \frac{\frac1h\sum_{j=1}^{h}|y_{n+j}-\hat y_{n+j}|}{\frac{1}{n-m}\sum_{t=m+1}^{n}|y_t-y_{t-m}|}, $$ {#eq:mase}

with $m$ = 1 for yearly, 4 for quarterly, 12 for monthly and 24 for hourly series. A MASE below 1 means a smaller error than the seasonal naive forecast achieved in sample, one step ahead.

## Error measures of M4 (2/2) {h=db29d282}
The overall weighted average combines the two measures relative to the Naive2 benchmark, the naive forecast of the seasonally adjusted series:

$$ \text{OWA} = \frac12\left(\frac{\overline{\text{sMAPE}}}{\overline{\text{sMAPE}}_{\text{Naive2}}} + \frac{\overline{\text{MASE}}}{\overline{\text{MASE}}_{\text{Naive2}}}\right), $$ {#eq:owa}

where the bars denote means over all series and horizons. An OWA of 0.9 means an average improvement of 10% over Naive2 in the two measures, and an OWA below 1 means better than Naive2.

The OWA is a ratio of means, computed once from the totals, not a mean of ratios per series. A few series with very large errors therefore move the totals, and through them the OWA; Section 6 shows this for the official Holt forecasts on the hourly series.

## Worked example: OWA of Theta on M4 Hourly {h=3c8dc1ef}
On the 414 hourly series, with 48 horizons each, the official totals are sMAPE 18.138 and MASE 2.455 for Theta, and sMAPE 18.383 and MASE 2.395 for Naive2. The two ratios are 18.138/18.383 = 0.9867 and 2.455/2.395 = 1.0251, and their average gives

$$ \text{OWA}_{\text{Theta}} = \tfrac12(0.9867 + 1.0251) = 1.006. $$

Theta is slightly better than Naive2 in sMAPE and slightly worse in MASE; on hourly data it does not beat Naive2 overall. On all 100,000 series, by contrast, its OWA is 0.897. The example shows that a benchmark row depends on the frequency, a point the case study returns to.

## Weighted scaled error of M5 (WRMSSE) {h=f77f233f}
M5 scored each series by the root mean squared scaled error [@MakridakisSpiliotisAssimakopoulos2022]:

$$ \text{RMSSE}_i = \left(\frac{\frac1h\sum_{j=1}^{h}(y_{i,n+j}-\hat y_{i,n+j})^2}{\frac{1}{n-1}\sum_{t=2}^{n}(y_{i,t}-y_{i,t-1})^2}\right)^{1/2}, $$ {#eq:rmsse}

where the denominator is the in-sample mean squared error of the one-step naive forecast, counted from the first non-zero sale so that a long run of zeros before the launch of a product does not shrink the scale.

The 42,840 series were combined into $\text{WRMSSE} = \sum_i w_i\,\text{RMSSE}_i$ with weights summing to one: $w_i$ is proportional to the dollar sales of series $i$ in the last 28 training days, and each of the 12 aggregation levels receives the same total weight. Because the errors are squared, the measure rewards forecasts of the mean of sales; with many zeros, the median forecast that minimises absolute error would often be zero.

## Official M4 results of leading submissions and benchmarks {h=1b00cd34}
The chart shows the official OWA over all 100,000 series of the three best submissions (red), the statistical benchmarks (blue) and the two machine-learning benchmarks (purple), relative to Naive2, from the M4 repository and @MakridakisSpiliotisAssimakopoulos2020. The dashed line marks Naive2.

@after
Switching to the 414 hourly series changes the picture: Theta (1.006), Damped (1.141), Comb (1.556) and Holt (2.749) are worse than Naive2, SES is barely better (0.990), and the MLP benchmark (0.921) beats them all. The leading submissions remain far ahead on the hourly series, with OWA 0.440 for Smyl's hybrid.

## Interpretation of the M4 results {h=90f14278}
The winner of M4 was a hybrid: the method of @Smyl2020 combines exponential smoothing, with states local to each series, with a recurrent neural network trained across all series. Its OWA is 0.821. The second place went to FFORMA [@MonteroMansoEtAl2020], a learned combination of nine statistical methods, with OWA 0.838.

The statistical benchmarks are close behind: Theta 0.897, Comb 0.898 and Damped 0.907. The two machine-learning benchmarks, an MLP and a recurrent network fitted to each series separately, are worse than Naive2, with OWA 1.642 and 1.482. Section 7 explains this result by the way the networks were fitted.

## Main findings of the M competitions (1/2) {h=b62cfa9b}
Three findings recur. The first is that simple methods are hard to beat: @MakridakisEtAl1982, summarising earlier studies, state that more complex or statistically sophisticated methods are not necessarily more accurate than simpler ones. The second is that combinations rank high: in M4, 12 of the 17 most accurate methods were combinations, mostly of statistical approaches [@MakridakisSpiliotisAssimakopoulos2018b].

The third finding is that rankings depend on the measure and on the horizon. A method that ranks first by sMAPE at short horizons may rank lower by MASE at long ones. A competition result is therefore a statement about a measure, a set of series and a set of horizons, not about a method in general.

## Main findings of the M competitions (2/2) {h=e152be93}
In M4, pure machine learning lost: none of the six pure ML methods was more accurate than the combination benchmark, and only one was more accurate than Naive2 [@MakridakisSpiliotisAssimakopoulos2018b]. The best method was a hybrid of statistical preprocessing of each series and a neural network trained across series [@Smyl2020].

In M5, machine learning won with gradient-boosted trees (LightGBM) [@MakridakisPetropoulosSpiliotis2022]. The data were different: many related series, calendar and price inputs, and a hierarchy. The contrast between M4 and M5 does not show that one class of methods is better; it shows that what was fitted, and on which data, decides the outcome.

## Question for the room {h=3514fb0b}
The question is whether the ranking of 61 methods on 100,000 series tells a company which method to use. The ranking is the most extensive evidence available, and it is tempting to take its winner as the default.

## Answer {h=9c76de7e}
Only partly. The ranking applies to series similar to those of M4: positive, mostly business and macroeconomic data, of the lengths and frequencies of the competition. It also applies only under the competition measure, OWA, which averages sMAPE and MASE; a company deciding on stocks or capacity may need a quantile or a cost function instead, as Chapter 1 showed.

What transfers are the benchmarks, not the ranking. A company can rerun the same benchmarks, with their published specification, under the protocol of Chapter 1 on its own data, and compare them with its candidate methods. Section 6 does this for the Romanian load and finds a different ranking.

## Recap: the M competitions {h=b64894e9}
The M competitions test claims about forecasting methods on held-out data, with hidden test sets and, from M4 on, published benchmarks. M4 scored methods by sMAPE, MASE and OWA; M5 by the weighted RMSSE over a hierarchy of sales series.

Combinations and simple methods ranked high in every competition. Pure machine learning lost in M4 and won in M5, where many related series and exogenous inputs were available. The next section writes down the first family of benchmarks, exponential smoothing.

## @end
The competitions supply the reference methods and the measures; they do not supply a ranking that holds on other data. The sections that follow write the benchmark methods as statistical models, so that they can be estimated, selected and rerun under any protocol.

# Exponential smoothing at scale
Exponential smoothing is the oldest of the benchmark families and the one that won most often in the M competitions. This section starts from the forms that automatic selection chooses on the M4 hourly series, then builds the methods from simple exponential smoothing to Holt–Winters, writes them as state space models with a likelihood, and shows how one model per series is chosen by the corrected Akaike criterion.

## Motivation and scope of exponential smoothing at scale {h=a18dc0fb}
A forecasting system that serves thousands of series cannot rely on an analyst inspecting each of them. It needs one method per series, chosen automatically and reproducibly from a family of candidates. Exponential smoothing provides such a family, and four of the M4 benchmarks belong to it: SES, Holt, the damped trend, and automatic ETS, the selection over the whole family.

The section first shows which forms are selected on the 414 hourly series of M4. It then defines the methods, writes them as state space models (ETS: error, trend, seasonality), and explains estimation by maximum likelihood and selection by AICc.

## ETS forms selected by AICc on M4 Hourly {h=3cef5a3c}
The chart counts the ETS forms chosen by automatic selection with period 24 on the 414 hourly series. Each label ETS(error, trend, seasonality) gives the type of each component: A additive, M multiplicative, Ad additive damped, N none. The forms are defined on the following slides; here the point is how dispersed the choices are.

@after
Restricting the count to the 169 series with 700 training hours changes the order: the most frequent form becomes ETS(A,N,N), a flat forecast (41 series), and seasonality is dropped on 87 of these series, against 35 of the 245 longer series. With fewer observations, the 24 initial seasonal states cost more in the criterion.

## Interpretation of the selected forms {h=718dfcc9}
Fourteen different forms are selected. The most frequent is ETS(A,A,A), additive error, trend and season, on 111 series, followed by ETS(M,N,M) on 67 series. Trend enters 235 forms, damped in 85 of them, and the error is multiplicative in 191.

The striking result concerns seasonality. Although 413 of the 414 series pass the seasonality test of Section 6, the selected form has no seasonal component on 122 series, and 69 of them receive a flat forecast from ETS(A,N,N) or ETS(M,N,N). For hourly data with a strong daily cycle, a flat forecast for 48 hours is a poor choice; the question for the room at the end of the section asks why the criterion makes it.

## Exponential smoothing in history {h=132136cb}
Exponential smoothing was developed for practical forecasting problems in the 1950s. Robert G. Brown used it for the spare-parts inventories of the US Navy and published a book on it in 1959 [@Gardner2006]. Charles C. Holt extended it to trends in ONR Memorandum 52, written at the Carnegie Institute of Technology in 1957 and reprinted in 2004. Peter R. Winters added seasonality [@Winters1960], giving the Holt–Winters method.

The statistical foundation came later. @Muth1960 showed that simple exponential smoothing is the optimal forecast for a random walk observed with noise. @OrdKoehlerSnyder1997 and @HyndmanEtAl2002 wrote the methods as state space models with a single source of error, which provides a likelihood, prediction intervals and a criterion for choosing among them.

## Simple exponential smoothing (SES) {h=52daa71d}
Simple exponential smoothing tracks a level $\ell_t$ and corrects it by a share of each new error:

$$ \ell_t = \alpha y_t + (1-\alpha)\ell_{t-1} = \ell_{t-1} + \alpha e_t, \qquad \hat y_{t+h|t} = \ell_t, $$ {#eq:ses}

where $\alpha \in (0,1)$ is the smoothing parameter and $e_t = y_t - \ell_{t-1}$ the one-step error. The forecast is the same for every horizon.

Substituting the recursion repeatedly gives $\ell_t = \sum_{j=0}^{t-1}\alpha(1-\alpha)^j y_{t-j} + (1-\alpha)^t\ell_0$: a weighted average of the past with geometrically declining weights, plus a term in the initial level $\ell_0$, which is estimated together with $\alpha$. The two limits explain the role of $\alpha$. As $\alpha \to 1$ the level is the last observation and SES becomes the naive forecast; as $\alpha \to 0$ the level stays at its initial value for ever.

## Worked example: SES recursion {h=966a9ab0}
With the series $y = (10, 12, 11, 13, 12, 14)$, $\alpha = 0.3$ and $\ell_0 = 10$, the first level is $\ell_1 = 0.3\cdot 10 + 0.7\cdot 10 = 10.000$ and the second $\ell_2 = 0.3\cdot 12 + 0.7\cdot 10.000 = 10.600$. Continuing gives $\ell_3 = 10.720$, $\ell_4 = 11.404$, $\ell_5 = 11.583$ and $\ell_6 = 12.308$.

The forecast for every horizon is $\hat y_{6+h|6} = 12.308$. The weights $\alpha(1-\alpha)^j$ of the last four observations are 0.300, 0.210, 0.147 and 0.103: the most recent value counts most, but older values still contribute, which is why the level lags behind a rising series.

## Holt's linear trend method {h=a8a30610}
Holt's method smooths a slope $b_t$ as well as the level:

$$ \ell_t = \alpha y_t + (1-\alpha)(\ell_{t-1}+b_{t-1}), \qquad b_t = \beta^*(\ell_t-\ell_{t-1}) + (1-\beta^*)b_{t-1}, $$ {#eq:holt}

where $\beta^* \in (0,1)$ is the smoothing parameter of the slope. The level is updated towards the new observation from the previous level plus the previous slope, and the slope towards the latest change of the level.

The forecast is a straight line, $\hat y_{t+h|t} = \ell_t + h b_t$. Its risk lies at long horizons: the last estimated slope is extrapolated without limit, so a slope estimated on a short local movement is carried for the whole horizon. On the 48 hours of M4 Hourly this matters, as the official Holt results show.

## Damped trend {h=31395a87}
@GardnerMcKenzie1985 multiplied the slope by a damping parameter $\phi$:

$$ \ell_t = \alpha y_t + (1-\alpha)(\ell_{t-1}+\phi b_{t-1}), \qquad b_t = \beta^*(\ell_t-\ell_{t-1}) + (1-\beta^*)\phi b_{t-1}, $$ {#eq:damped}

with $\phi \in (0,1)$; R and statsforecast restrict it to $[0.8, 0.98]$. The forecast function is

$$ \hat y_{t+h|t} = \ell_t + (\phi + \phi^2 + \dots + \phi^h)\,b_t \;\longrightarrow\; \ell_t + \frac{\phi}{1-\phi}\,b_t \quad (h\to\infty), $$

so the trend flattens out and the forecast converges to a finite limit. With $\phi = 1$ the method is Holt's, with $\phi = 0$ it is SES. The method was designed, in the words of its abstract, to damp erratic trends.

## Worked example: damped trend forecasts {h=d302feec}
With final states $\ell_n = 100$ and $b_n = 2$ and damping $\phi = 0.9$, the one-step forecast is $100 + 0.9\cdot 2 = 101.80$ and the two-step forecast $100 + (0.9+0.81)\cdot 2 = 103.42$. At $h = 5$ the forecast is 107.37, at $h = 10$ it is 111.72, and at $h = 48$ it is 117.89.

The long-run limit is $100 + 2\cdot 0.9/0.1 = 118.0$. Holt's method with the same states would forecast $100 + 10\cdot 2 = 120.0$ at $h = 10$ and keep rising by 2 per step; the damped trend has almost reached its limit by $h = 48$.

## Holt–Winters seasonal methods {h=04634dd2}
The additive Holt–Winters method adds a seasonal component $s_t$ with period $m$:

$$ \ell_t = \alpha(y_t - s_{t-m}) + (1-\alpha)(\ell_{t-1}+b_{t-1}), \qquad s_t = \gamma(y_t-\ell_{t-1}-b_{t-1}) + (1-\gamma)s_{t-m}, $$ {#eq:hw}

with the slope updated as in Holt's method and $\gamma$ the smoothing parameter of the season. The forecast $\hat y_{t+h|t} = \ell_t + h b_t + s_{t+h-m(k+1)}$, with $k = \lfloor (h-1)/m\rfloor$, adds to the trend line the last estimated seasonal effect of the target's position in the cycle.

The multiplicative version of @Winters1960 uses $y_t/s_{t-m}$ in place of $y_t - s_{t-m}$, so the seasonal swings are proportional to the level. For the hourly series of M4, with $m = 24$, the method has 24 seasonal states to initialise and update.

## The ETS taxonomy {h=8ba3ea83}
The table crosses five trend types (none, additive, additive damped, multiplicative, multiplicative damped) with three seasonal types (none, additive, multiplicative). Fifteen methods result, and each has two versions, with additive or multiplicative errors: 30 state space models [@HyndmanKhandakar2008; @HyndmanEtAl2008]. SES is the cell (N,N), Holt's method the cell (A,N), additive Holt–Winters (A,A), and the damped trend with additive errors is the model ETS(A,Ad,N).

What turns the methods into models is the error specification. Each model has a likelihood, so models with different components can be compared by an information criterion on the same data, and each implies a distribution of future values, hence prediction intervals.

## State space form of ETS (1/2) {h=f747be6e}
SES with additive errors is the model ETS(A,N,N):

$$ y_t = \ell_{t-1} + \varepsilon_t, \qquad \ell_t = \ell_{t-1} + \alpha\varepsilon_t, \qquad \varepsilon_t \sim \text{NID}(0,\sigma^2). $$ {#eq:etsann}

One error drives both the observation and the state equation [@OrdKoehlerSnyder1997]; the one-step error of the method, $e_t$, is the innovation $\varepsilon_t$ of the model.

The damped trend with additive errors, ETS(A,Ad,N), is $y_t = \ell_{t-1} + \phi b_{t-1} + \varepsilon_t$, $\ell_t = \ell_{t-1} + \phi b_{t-1} + \alpha\varepsilon_t$ and $b_t = \phi b_{t-1} + \beta\varepsilon_t$. Its slope parameter $\beta = \alpha\beta^*$ is the product of the two smoothing parameters of the method; the point forecasts are those of @eq:damped.

## State space form of ETS (2/2) {h=90bc4db1}
With multiplicative errors and seasonality, ETS(M,A,M) reads

$$ y_t = (\ell_{t-1}+b_{t-1})s_{t-m}(1+\varepsilon_t), \qquad \ell_t = (\ell_{t-1}+b_{t-1})(1+\alpha\varepsilon_t), $$

$$ b_t = b_{t-1} + \beta(\ell_{t-1}+b_{t-1})\varepsilon_t, \qquad s_t = s_{t-m}(1+\gamma\varepsilon_t), $$

where $\varepsilon_t$ is now a relative error. Its point forecasts are those of the multiplicative Holt–Winters method.

Additive and multiplicative errors give the same point forecasts for the same method but different likelihoods and different prediction intervals: with multiplicative errors the uncertainty grows with the level. The choice of error type is therefore made by the likelihood, not by the point forecasts.

## Estimation by maximum likelihood {h=ec33b26f}
The parameters $\theta$ (the smoothing parameters and $\phi$) and the initial states $x_0$ are estimated by minimising

$$ L^*(\theta, x_0) = n\log\Big(\sum_{t=1}^{n}\varepsilon_t^2\Big) + 2\sum_{t=1}^{n}\log|r(x_{t-1})| $$ {#eq:etslik}

[@HyndmanKhandakar2008, Section 2.4], twice the negative log-likelihood up to a constant. Here $x_t$ is the state vector of level, slope and seasonal states, and $r(x_{t-1}) = 1$ for additive errors, while for multiplicative errors it is the one-step forecast, so that the criterion accounts for the scale of the relative errors.

The parameter space is restricted: $0<\alpha<1$, $0<\beta<\alpha$, $0<\gamma<1-\alpha$ and $0<\phi<1$, and the seasonal states sum to 0 (additive) or to $m$ (multiplicative). The minimisation is numerical, so a different optimiser or starting point can give a different optimum; Section 6 shows that this is what separates the replicated from the official Holt results.

## Information criteria {h=2a540867}
Akaike's criterion and its correction for small samples are

$$ \text{AIC} = -2\log L + 2k, \qquad \text{AICc} = \text{AIC} + \frac{2k(k+1)}{n-k-1}, \qquad \text{BIC} = \text{AIC} + k(\log n - 2), $$ {#eq:aic}

where $\log L$ is the maximised log-likelihood, $k$ the number of estimated quantities (parameters, initial states and the error variance) and $n$ the number of observations [@Akaike1974; @HurvichTsai1989]. AIC estimates the expected out-of-sample loss of the fitted model; AICc corrects its bias when $k$ is not small relative to $n$.

The count $k$ explains the behaviour on hourly data. A seasonal model with $m = 24$ adds 24 initial seasonal states and the parameter $\gamma$, so the penalty $2k$ grows by about 50; the seasonal model is chosen only if its fit improves by more than that.

## Automatic ETS selection {h=38cc4bf3}
The algorithm of @HyndmanEtAl2002 and @HyndmanKhandakar2008 is simple: fit every admissible model by maximum likelihood, choose the one with the smallest AICc and forecast with it. Some models are excluded: additive errors combined with a multiplicative trend or season, the numerically unstable model (M,M,A), and multiplicative models for data that are not strictly positive.

The selection is local: one model per series, chosen on that series only. This is what makes it feasible at scale, but it also means that each series must carry enough information to estimate its own model; with 700 hours and 24 seasonal states, that is not always the case.

## SES, Holt and damped-trend forecasts of one hourly series {h=31803390}
The chart shows the last four days of the seasonally adjusted series H330 and the forecasts of SES, Holt and the damped trend for the next 48 hours, all computed on the adjusted series as in the M4 benchmarks. The three forecasts start at almost the same level; they differ in slope.

@after
The other example series show the same pattern in different degrees: where the estimated slope is small, the three forecasts nearly coincide; where it is not, Holt's line moves away from the other two within 48 hours, while the damped trend flattens out.

## Interpretation of the three trend forecasts {h=a8d98230}
The estimates on H330 are $\alpha = 0.508$ for SES, $\alpha = 0.516$ and $\beta = 0.0006$ for Holt, and $\alpha = 0.509$, $\beta = 0.0001$ and $\phi = 0.806$ for the damped trend. The AICc values are 10663.2, 10669.5 and 10669.3: the slope and the damping parameter do not improve the fit enough to pay for themselves, and SES has the smallest criterion.

Across all 414 series, at the last horizon $h = 48$, the sMAPE is 18.12 for SES, 19.40 for Holt and 18.08 for the damped trend. Damping protects the long horizon: it keeps most of the benefit of a trend when the trend is real and limits the damage when it is not.

## Evidence on the damped trend {h=7103ec39}
@Gardner2006, reviewing the state of the art, concluded that progress in identifying and selecting exponential smoothing methods had been inconclusive, and that it was still difficult to beat the application of a damped trend to every time series. The M4 results support this. Over all 100,000 series the official OWA is 0.907 for Damped, 0.971 for Holt and 0.975 for SES.

On the hourly series the official OWA is 1.141 for Damped and 2.749 for Holt. An undamped trend extrapolated for 48 hours is costly, and the damped trend, although worse than Naive2 here, limits that cost.

## Question for the room #2 {h=7f728598}
The seasonality test of Section 6 finds a seasonal pattern in 413 of the 414 hourly series, yet automatic ETS, selecting by AICc, drops the seasonal component on 122 of them. The question is why a criterion that estimates out-of-sample loss chooses a non-seasonal model for clearly seasonal data.

## Answer #2 {h=951ee324}
The first reason is the penalty. A seasonal model with $m = 24$ has 24 more initial states to estimate, plus $\gamma$, and the penalty $2k$ grows by about 50. The second is numerical: with 25 or more parameters found by numerical search, the optimiser may stop at a poor optimum of the seasonal model, which then loses to a simple model that is easy to fit.

The remedies follow from the diagnosis. The M4 benchmarks remove the seasonality first, by classical decomposition (Section 6), and smooth the adjusted series; alternatively, models with fewer seasonal parameters avoid estimating 24 states.

## Recap: exponential smoothing at scale {h=264c1904}
SES, Holt, the damped trend and Holt–Winters are recursions with state space models behind them. The 30 ETS models are estimated by maximum likelihood and selected by AICc, automatically and separately for each series.

The damped trend is the robust default for trended data. On hourly series, the many seasonal states make automatic ETS unreliable; ARIMA, the other automatic family, is the subject of the next section.

## @end
Exponential smoothing turns a few recursions into a family of 30 models with a common likelihood, so that one model per series can be selected without an analyst. The cost of this automation shows on the hourly data: the criterion penalises the 24 seasonal states, and the optimiser does not always find the best fit of the seasonal models.

# ARIMA at scale
ARIMA models are the second automatic family. The section shows which orders are selected on the hourly series, writes the seasonal ARIMA model, and explains how the Hyndman–Khandakar algorithm replaces the identification by eye of the Box–Jenkins cycle with unit-root tests and a stepwise search over orders.

## Motivation and scope of ARIMA at scale {h=92d59477}
The Box–Jenkins cycle identifies a model by inspecting autocorrelation plots, which does not scale to 100,000 series. Automatic ARIMA replaces the eye by tests and criteria, so that it can run as a benchmark in a competition.

ETS and ARIMA overlap: every linear ETS model is an ARIMA model, while the nonlinear ETS models, with multiplicative components, have no ARIMA form [@HyndmanKhandakar2008]. The two families are therefore different but related approximations of the same data. The section covers the orders chosen on M4 Hourly, the seasonal ARIMA model, the unit-root tests and the stepwise search.

## Seasonal ARIMA orders selected on M4 Hourly {h=873ed4b8}
The chart counts the ten most frequent orders $(p,d,q)(P,D,Q)_{24}$ chosen by the Hyndman–Khandakar algorithm on the 414 hourly series. The labels give the ordinary orders first, then the seasonal ones.

@after
Showing more orders makes the dispersion visible: the most frequent order covers only 18 series, and the ten most frequent together 106. What the orders share is the seasonal difference $D = 1$.

## Interpretation of the selected orders {h=2af437eb}
Seasonal differencing is chosen almost everywhere: $D = 1$ for 400 of the 414 series, and seasonal AR or MA terms appear in 399 series. Ordinary differences are rarer: $d = 0$ for 281 series and $d = 1$ for 133.

The most frequent order, $(2,0,0)(2,1,0)_{24}$, is selected for 18 series. Low orders dominate, with a median of $p+q$ equal to 3. The selection is unanimous on the seasonal structure, the difference of each hour from the same hour of the previous day, and dispersed on the short-run dynamics around it.

## The Box–Jenkins cycle {h=26c43435}
Box and Jenkins (1970) proposed a cycle of four steps: identification of the model, estimation of its parameters, diagnostic checks of the residuals and forecasting, repeated until the checks are passed (TSA, Chapter 3). Identification was done by eye, from the autocorrelation and partial autocorrelation plots of the differenced series.

Automatic versions replace the eye. Unit-root tests decide the number of differences, and an information criterion decides the orders. Part of the diagnostic checks survives as restrictions that exclude models with roots near the unit circle.

## Seasonal ARIMA model {h=e163b62c}
The seasonal ARIMA$(p,d,q)(P,D,Q)_m$ model is

$$ \phi(B)\Phi(B^m)(1-B)^d(1-B^m)^D y_t = c + \theta(B)\Theta(B^m)\varepsilon_t, $$ {#eq:sarima}

where $\phi$ and $\theta$ are polynomials of degrees $p$ and $q$ in $B$, $\Phi$ and $\Theta$ polynomials of degrees $P$ and $Q$ in $B^m$, $d$ and $D$ the numbers of ordinary and seasonal differences, $c$ a constant and $\varepsilon_t$ white noise.

The example ARIMA$(1,0,0)(0,1,1)_{24}$ is $(1-\phi_1 B)(y_t - y_{t-24}) = (1+\Theta_1 B^{24})\varepsilon_t$: the change of the series from the same hour of the previous day follows an AR(1) process, and a seasonal moving-average term corrects the copy of yesterday by yesterday's error at that hour.

## Choosing the number of differences {h=b286b05f}
The number of ordinary differences $d$ is chosen by successive KPSS tests [@KwiatkowskiEtAl1992]. The statistic

$$ \eta = \frac{1}{n^2\hat\sigma^2_\infty}\sum_{t=1}^{n} S_t^2, \qquad S_t = \sum_{s=1}^{t}\hat u_s, $$ {#eq:kpss}

uses the partial sums $S_t$ of the deviations $\hat u_s$ from the mean and the long-run variance $\hat\sigma^2_\infty$. Its null hypothesis is stationarity, so the series is differenced while the null is rejected at the 5% level, up to $d = 2$.

The seasonal difference $D \in \{0,1\}$ is chosen by a seasonal unit-root test: @HyndmanKhandakar2008 used an extended Canova–Hansen test [@CanovaHansen1995], later software the OCSB test [@OsbornEtAl1988] or a measure of the strength of the seasonal component. On the hourly series of M4 the result is $D = 1$ for 400 of 414 series.

## Stepwise search of Hyndman and Khandakar {h=c2bb3e0e}
With $d$ and $D$ fixed, the algorithm [@HyndmanKhandakar2008, Section 3.2] starts from four models: ARIMA$(2,d,2)(1,D,1)$, $(0,d,0)(0,D,0)$, $(1,d,0)(1,D,0)$ and $(0,d,1)(0,D,1)$, with a constant if $d+D \le 1$. The best of them by the criterion becomes the current model.

It then examines up to 13 neighbours of the current model: one of $p, q, P, Q$ changed by $\pm 1$, $p$ and $q$ changed together, $P$ and $Q$ changed together, and the constant switched on or off. The search moves to a neighbour while one improves the criterion. Orders are limited to $p, q \le 5$ and $P, Q \le 2$, and models with roots of modulus below 1.001 are rejected, as too close to non-stationarity or non-invertibility.

## Criterion and size of the search {h=b0164b2b}
The criterion is the corrected AIC,

$$ \text{AICc} = -2\log L + 2K + \frac{2K(K+1)}{n-K-1}, \qquad K = p+q+P+Q+k, $$

with $k = 1$ when a constant is included and 0 otherwise. The paper uses AIC; the software uses AICc.

The search is small compared with the model space. With $p, q \le 5$, $P, Q \le 2$ and $p+q+P+Q \le 5$ there are 96 orders, and 192 models with and without a constant for given $d$ and $D$; the stepwise search visits only a small part of them. For long seasonal series the likelihood is approximated by conditional sums of squares during the search, and the exact likelihood is used only for the final model.

## ETS against ARIMA on the M4 hourly series {h=a6f98421}
Each point of the chart is one hourly series: the sMAPE of automatic ETS on the horizontal axis and that of automatic ARIMA on the vertical axis, over the 48 test hours, on logarithmic axes. Points below the dashed line are series on which ARIMA is more accurate.

@after
Scoring only the first or only the second day of the horizon shows where the difference comes from: ARIMA is more accurate on 73.4% of the series for horizons 1–24 and on 66.9% for horizons 25–48, with OWA 0.522 and 0.598 against 0.767 and 0.836 for ETS.

## Interpretation of ETS against ARIMA {h=8f5b0cd8}
ARIMA is more accurate on 71.0% of the series, and the median ratio of sMAPE, ARIMA over ETS, is 0.713. The errors of the two families are strongly related: the correlation of their log sMAPE is 0.946, so a series that is hard for one is hard for the other.

In total, the OWA on M4 Hourly is 0.562 for ARIMA and 0.803 for ETS. The seasonal difference copies the daily profile of the previous day directly, whereas ETS has to estimate 24 seasonal states and often drops them. On hourly data the simpler seasonal structure of ARIMA wins.

## Recap: ARIMA at scale {h=f6ab7ebf}
Automatic ARIMA chooses the differences $d$ and $D$ by tests and the orders by AICc, with a stepwise search that keeps the computation feasible for thousands of series. On the hourly series of M4, seasonal differencing is chosen almost everywhere and gives ARIMA a clear advantage over ETS.

The next section turns to a method without any selection, Theta, which nevertheless won M3.

## @end
Automatic ARIMA scales the Box–Jenkins cycle by replacing the inspection of plots with tests and a stepwise search. On hourly data its seasonal difference is the decisive feature: a copy of yesterday's profile, corrected by a few estimated terms, beats the estimated seasonal states of exponential smoothing.

# The Theta method
The Theta method won M3 with a fixed structure and a single smoothing parameter, while ETS and ARIMA select among many models. This section shows its theta lines on an hourly series, defines the method as it was implemented in M3 and M4, shows that it is simple exponential smoothing with drift, and compares the optimised and dynamic versions on M4 Hourly.

## Motivation and scope of the Theta method {h=233b1dc7}
The success of Theta in M3 is a puzzle for the view that accuracy comes from careful model selection. The method has one smoothing parameter and a fixed structure; ETS and ARIMA choose among dozens of models. If Theta can match them, either the value of selection is smaller than it seems, or Theta is a good model in disguise.

The section supports the second explanation. It defines the theta lines and the M3 implementation, shows the result of @HyndmanBillah2003 that Theta is SES with drift, and compares the optimised and dynamic Theta models of @FiorucciEtAl2016.

## Theta lines of one hourly series {h=35d36397}
The chart shows the last ten days of the seasonally adjusted series H375 with its two theta lines: line 0, the least-squares line, and line 2, twice the series minus line 0. Line 0 is extrapolated as a straight line, line 2 by SES as a flat line, and the Theta forecast for the next 48 hours is their average.

@after
The slider changes the coefficient $\theta$ of the second line. The forecast is $(1-1/\theta)$ times line 0 plus $1/\theta$ times the smoothed line, so the combination identity holds for every $\theta$; with $\theta = 1$ the forecast is SES of the data, and as $\theta$ grows the forecast follows the least-squares trend more closely. The smoothing parameter estimated for $\theta = 2$ is kept for the other values.

## Interpretation of the theta lines {h=6bbe8e32}
Line 0 has a slope of 0.015 per hour: it is the long-run trend of the adjusted series. Line 2 is twice the series minus line 0, so its deviations from the trend are twice those of the data; it doubles the local curvature. SES with $\alpha = 0.482$ extrapolates it as a flat line at its current level.

The Theta forecast averages a trend and a level. Its slope is half the slope of line 0, about 0.0077 per hour, and its starting point is pulled towards the recent level of the data by the smoothed line. The method thus combines a global trend with a local level.

## The theta line {h=fe6e5f1e}
@AssimakopoulosNikolopoulos2000 defined the theta line $Z_t(\theta)$ through its second differences:

$$ \nabla^2 Z_t(\theta) = \theta\,\nabla^2 y_t, \qquad t = 3,\dots,n, $$ {#eq:thetaline}

where $\nabla^2 y_t = y_t - 2y_{t-1} + y_{t-2}$, with the first two values $Z_1, Z_2$ chosen to minimise $\sum_t (y_t - Z_t(\theta))^2$. The coefficient $\theta$ scales the local curvature: $\theta = 0$ removes it, $\theta = 2$ doubles it.

@HyndmanBillah2003 showed that the solution is $Z_t(\theta) = \theta y_t + (1-\theta)(A_n + B_n t)$, where $A_n$ and $B_n$ are the intercept and slope of the least-squares line of $y$ on $t$. Line 0 is the least-squares line itself, and every theta line is a weighted combination of the data and that line.

## The Theta method of M3 and M4 {h=3b19ec56}
The method, as implemented in M3 and in the M4 code, has six steps. A seasonality test at lag $m$ is run at the 90% level; if the series is seasonal, it is divided by multiplicative seasonal indices. Theta line 0 is extrapolated as the least-squares line; theta line 2, $Z_t(2) = 2y_t - (A_n + B_n t)$, is extrapolated by SES. The two extrapolations are averaged with weights 1/2, and the result is multiplied by the seasonal indices.

The weights follow from a combination identity: $\frac12 Z_t(0) + \frac12 Z_t(2) = y_t$, so the two lines decompose the data exactly. The method extrapolates each component by the rule that suits it, a trend by a line and the remaining local behaviour by smoothing, and puts them back together.

## Worked example: theta lines of a short series {h=76c6c184}
For $y = (20, 23, 22, 26, 25, 28)$ at $t = 1,\dots,6$, least squares gives $A_n = 19.00$ and $B_n = 1.429$. Theta line 0 takes the values 20.43, 21.86, 23.29, 24.71, 26.14 and 27.57, and its extrapolation to $t = 7$ is 29.00.

Theta line 2, $2y_t - Z_t(0)$, takes the values 19.57, 24.14, 20.71, 27.29, 23.86 and 28.43: the deviations of the data from the trend are doubled. SES applied to this line gives the level part of the forecast, which is averaged with the extrapolated line 0, 29.00 at $t = 7$.

## Theta as SES with drift {h=d3238f0f}
@HyndmanBillah2003 derived the forecast function of the method:

$$ \hat y_{n+h|n} = \tilde y_{n+h|n} + \tfrac12 \hat b_0\left(h - 1 + \frac1\alpha - \frac{(1-\alpha)^n}{\alpha}\right), $$ {#eq:thetases}

where $\tilde y_{n+h|n}$ is the SES forecast of $y$ with parameter $\alpha$ and $\hat b_0 = B_n$ is the slope of the least-squares line. For large $n$ the last term vanishes, and the forecast is SES plus a constant drift of $\hat b_0/2$ per step.

This is the forecast of SES with drift, the model $y_t = \ell_{t-1} + b + \varepsilon_t$, $\ell_t = \ell_{t-1} + b + \alpha\varepsilon_t$, which is also ARIMA(0,1,1) with drift. The equivalence explains the success of Theta: it is a well-specified model for series with a level that moves and a modest trend.

## Optimised and dynamic Theta models {h=2e9e228b}
@FiorucciEtAl2016 wrote Theta as a state space model with $\theta$ as a parameter. The optimised Theta model (OTM) is $y_t = \mu_t + \varepsilon_t$, with

$$ \mu_t = \ell_{t-1} + \left(1-\frac1\theta\right)\left[(1-\alpha)^{t-1}A_n + \frac{1-(1-\alpha)^t}{\alpha}B_n\right], \qquad \ell_t = \alpha y_t + (1-\alpha)\ell_{t-1}, $$

and $\theta \ge 1$ estimated together with $\alpha$ and $\ell_0$; with $\theta = 2$ it is the standard Theta model (STM), the classic method in state space form.

The dynamic optimised Theta model (DOTM) replaces the fixed coefficients $A_n, B_n$ by $A_{t-1}, B_{t-1}$, the least-squares coefficients updated with each new observation, so the trend can change over time. On M3 the dynamic version had the lowest sMAPE and MASE of the family (their Table 4).

## Theta variants on M4 Hourly {h=7c8556f0}
The chart compares the classic Theta of M4 with the standard, optimised and dynamic optimised Theta models on the 414 hourly series, all with the same seasonal adjustment. The bars show sMAPE and MASE relative to Naive2; values below 1 are better than Naive2.

@after
Scoring the two days of the horizon separately shows that optimising $\theta$ gains about 1% in each: OWA 0.989 against 1.000 for horizons 1–24 and 0.995 against 1.011 for horizons 25–48, while ARIMA has 0.522 and 0.598.

## Interpretation of the Theta variants {h=c07e5abb}
The classic Theta of M4 has OWA 1.006, and the standard Theta model 1.005: the same method in state space form gives the same result. Estimating $\theta$ helps a little, with OWA 0.992 for OTM and 0.990 for DOTM.

All four remain far from ARIMA, at 0.562. The limitation is not $\theta$ but the seasonal adjustment: fixed multiplicative indices, estimated once from the whole training sample, miss daily profiles that change over time. The equivalence with SES with drift holds on every series: the largest relative difference between the classic forecast and SES with drift is $4\times 10^{-16}$, a rounding error.

## Recap: the Theta method {h=59758718}
The Theta method averages a least-squares line and a smoothed level; @HyndmanBillah2003 showed that it is SES with half the least-squares slope as drift. The optimised and dynamic versions of @FiorucciEtAl2016 estimate $\theta$ and let the trend change, with small gains on M4 Hourly.

Theta is itself a combination of two extrapolations. The next section studies combinations of whole methods.

## @end
Theta won M3 without model selection because it is a sensible model, SES with drift, written in an unusual way. On hourly data its weakness is shared with the other M4 benchmarks: a fixed seasonal profile estimated once.

# Forecast combinations
Combinations ranked high in every M competition, and two of the benchmarks are combinations themselves: Theta averages two extrapolations, Comb averages three smoothing methods. This section measures what equal-weight combinations achieve on M4 Hourly, derives the optimal weights, and explains why estimated weights so often lose to equal ones.

## Motivation and scope of forecast combinations {h=a70d338d}
Averaging forecasts works for a simple reason: errors that are not perfectly correlated partly cancel. Combinations ranked high in every M competition, Theta averages two extrapolations, and the Comb benchmark of M4 averages SES, Holt and the damped trend. The open question is how to choose the weights.

There are three candidates: the optimal weights, which minimise the error variance but depend on unknown error moments; weights estimated from past errors; and equal weights. The section compares combinations on M4 Hourly, derives the optimal weights, explains the combination puzzle and describes FFORMA, which learns weights across series.

## Equal-weight combinations on M4 Hourly {h=6c56c70a}
The chart shows the OWA of all 127 non-empty subsets of seven methods, SES, Holt, Damped, Theta, ETS, ARIMA and the seasonal naive, each combined with equal weights, plotted against the number of members. The red line is the median over the combinations of each size, the dashed line the best single method.

@after
Leaving one method out of the pool shows where the gains come from. Without ARIMA the best single method is the seasonal naive (0.627) and no combination beats it; without the seasonal naive, ARIMA (0.562) is the best single method and again no combination beats it. Only the pair of the two methods that copy the daily profile, in different ways, improves on both.

## Interpretation of the combinations {h=40818b5f}
Combinations reduce the risk of a bad outcome. The largest OWA is 1.045 among single methods, 1.024 among pairs and 1.005 among combinations of four. The median improves as well: 0.989 for single methods, 0.739 for pairs and 0.770 for the combination of all seven.

The best single method is nevertheless hard to beat: only 0.8% of the combinations beat ARIMA (0.562), and the best of all, ARIMA with the seasonal naive, reaches 0.558. The Comb benchmark of M4, the average of SES, Holt and Damped, has OWA 1.005 here: its members are similar, so their errors are highly correlated and there is little to diversify.

## Combination of forecasts {h=8a108f1f}
@BatesGranger1969 combined two forecasts of airline passenger data with weights computed from their past errors, and concluded that the composite forecast can have a lower mean squared error than either of the original forecasts. Twenty years later, @Granger1989 described the combination of forecasts as a simple, pragmatic and sensible way to possibly produce better forecasts.

The literature since then is large; @Clemen1989 and @WangEtAl2023 review it. The common finding is that combinations are rarely the best forecast in a single case but are rarely far from it, which makes them a robust choice when the best method cannot be identified in advance.

## Optimal weights for two forecasts {h=7d8e3ece}
For two unbiased forecasts $\hat y_1, \hat y_2$ with error standard deviations $\sigma_1, \sigma_2$ and error correlation $\rho$, the combination $\hat y_c = w\hat y_1 + (1-w)\hat y_2$ has error variance

$$ \text{Var}(e_c) = w^2\sigma_1^2 + (1-w)^2\sigma_2^2 + 2w(1-w)\rho\sigma_1\sigma_2. $$ {#eq:combvar}

Setting the derivative with respect to $w$ to zero gives the optimal weight

$$ w^* = \frac{\sigma_2^2 - \rho\sigma_1\sigma_2}{\sigma_1^2 + \sigma_2^2 - 2\rho\sigma_1\sigma_2}. $$ {#eq:wstar}

The better forecast receives more weight, and $w^* = 1/2$ when $\sigma_1 = \sigma_2$. With $\sigma_1 \le \sigma_2$, the optimal combination improves on the better forecast unless $\rho \ge \sigma_1/\sigma_2$; above that correlation, $w^* \ge 1$ and the second forecast receives a zero or negative weight.

## Worked example: two-forecast weights {h=ba5b0b13}
With $\sigma_1 = 2$, $\sigma_2 = 3$ and $\rho = 0.3$, @eq:wstar gives $w^* = (9 - 0.3\cdot 6)/(4 + 9 - 2\cdot 0.3\cdot 6) = 7.2/9.4 = 0.766$. The error variance is 4 for the first forecast alone and 9 for the second, 3.485 for the optimal combination and 4.150 for equal weights.

The optimal combination beats the better forecast, but equal weights do not: with standard deviations this different, weighting the two forecasts equally gives too much weight to the worse one. The gain from combining depends on knowing the weights, which in practice must be estimated.

## Weights for many forecasts {h=596d3ae9}
For $K$ unbiased forecasts with error covariance matrix $\Sigma$, the weights that sum to one and minimise the error variance are

$$ w^* = \frac{\Sigma^{-1}\iota}{\iota'\Sigma^{-1}\iota}, \qquad \text{Var}(e_c) = \frac{1}{\iota'\Sigma^{-1}\iota}, $$ {#eq:wmany}

where $\iota$ is a vector of ones [@ClaeskensEtAl2016]. @GrangerRamanathan1984 proposed instead to regress the target on the past forecasts, $y_t = \beta_0 + \sum_k \beta_k\hat y_{k,t} + u_t$, by least squares; the free weights and the intercept also correct biases of the members.

Either way, the weights depend on the second moments of the errors: $K(K+1)/2$ variances and covariances, estimated from a limited number of past errors. With seven methods that is 28 moments, and the estimation error grows with $K$.

## The forecast combination puzzle {h=b4a4cc12}
@SmithWallis2009 define the forecast combination puzzle as the repeated empirical finding that simple combinations of point forecasts outperform sophisticated weighted combinations. The term goes back to @StockWatson2004, as attributed by @WangEtAl2023.

The explanation is the estimation error of the weights. @SmithWallis2009 show that in finite samples this error can offset the gain of the optimal weights, and @ClaeskensEtAl2016 show that estimated weights are random variables, which makes the combined forecast biased and more variable than the theory of fixed weights assumes.

## Sampling variability of estimated weights {h=52a52603}
In practice the weight is estimated from $T$ past errors:

$$ \hat w = \frac{\hat\sigma_2^2 - \hat\sigma_{12}}{\hat\sigma_1^2 + \hat\sigma_2^2 - 2\hat\sigma_{12}}, \qquad \hat\sigma_{12} = \frac1T\sum_{t=1}^{T} e_{1,t}e_{2,t}, $$

with $\hat\sigma_k^2$ the sample error variances [@ClaeskensEtAl2016]. If the weight is independent of the new errors, the expected squared error of the combination is

$$ \mathbb{E}\,e_c^2 = \text{Var}(e_c)\big|_{w=\mathbb{E}\hat w} + \text{Var}(\hat w)\,\mathbb{E}(e_1-e_2)^2. $$ {#eq:estw}

The second term is the price of estimation; it falls like $1/T$.

Equal weights pay no such price. They win when the optimal weight is close to 1/2, so that the gain of optimal weighting is small, and when $T$ is small, so that the price of estimation is large. The two conditions together are common in practice.

## Estimated and equal combination weights {h=046edbce}
The chart simulates two unbiased forecasts with $\sigma_1 = 1$, $\sigma_2 = 1.15$ and $\rho = 0.6$, with 20,000 replications for each number $T$ of past errors. It plots the expected squared error of three combinations relative to equal weights: with the estimated weight (red), with equal weights (the reference line at 1) and with the true optimal weight (dashed).

@after
Moving $\rho$ changes the size of the optimal gain. At $\rho = 0.9$ the optimal weight is 1.139, a negative weight on the second forecast, the gain is 9.4% and the estimated weight wins from $T = 20$; at $\rho = 0$ the optimal weight is 0.569, the gain 1.9%, and the estimate needs $T = 100$. For values other than 0.6 the page simulates 3,000 replications per $T$.

## Interpretation of the combination puzzle {h=8f64153a}
The optimal weight is 0.671, and it reduces the expected squared error by only 3.0% relative to equal weights. With few past errors the estimate loses: with $T = 10$ the estimated weight is 9.2% worse than equal weights, with $T = 20$ still 2.4% worse.

From $T = 50$ the estimated weight wins, and with $T = 500$ it is 2.8% better than equal weights, close to the 3.0% of the true optimal weight. The same price is paid by any method that estimates many parameters from one short series; Section 7 returns to it for neural networks fitted locally.

## The Comb benchmark of M4 {h=d33c462c}
The Comb benchmark averages three smoothing methods with equal weights,

$$ \hat y^{\text{Comb}}_{n+h} = \tfrac13\left(\hat y^{\text{SES}}_{n+h} + \hat y^{\text{Holt}}_{n+h} + \hat y^{\text{Damped}}_{n+h}\right), $$

all three computed on the seasonally adjusted series and then reseasonalised. Over all 100,000 series its official OWA is 0.898, better than each member: SES 0.975, Holt 0.971 and Damped 0.907.

On the hourly series its official OWA is 1.556. An equal-weight average inherits the errors of its worst member, and here the official Holt forecasts contain explosive trends (Section 6); a third of a very large error is still a large error.

## Feature-based forecast model averaging (FFORMA) {h=4cc638db}
@MonteroMansoEtAl2020 learn the weights instead of estimating them series by series. For each series $n$ they compute 42 features $f_n$, such as the strength of trend and seasonality and the spectral entropy, and train gradient-boosted trees [@ChenGuestrin2016] that map the features to weights over nine methods, among them Theta, ARIMA, ETS and TBATS:

$$ w_m(f_n) = \frac{e^{p_m(f_n)}}{\sum_{j=1}^{9} e^{p_j(f_n)}}, \qquad \bar L_n = \sum_{m=1}^{9} w_m(f_n)\,L_{nm}, $$ {#eq:fforma}

where $p_m$ is the tree output for method $m$ and $L_{nm}$ the OWA contribution of method $m$ on series $n$; training minimises the weighted loss $\bar L_n$ over the series.

FFORMA finished second in M4, with OWA 0.838. It is a meta-learner across series on top of local base methods: the weights are learned from thousands of series, so the estimation error that afflicts weights estimated on one series is avoided.

## Recap: forecast combinations {h=e7dd0062}
Combinations limit the risk of choosing a bad method. Optimal weights reduce the error further, but they must be estimated, and the estimation error explains why equal weights often win: the combination puzzle.

FFORMA avoids that error by learning the weights across series. The next section puts the benchmarks of Sections 2 to 5 to a test: can their published results be reproduced?

## @end
Equal weights are hard to beat because the gain of optimal weights is usually small and their estimation error is not. Weights learned across many series, as in FFORMA, are the way around the puzzle, an early instance of the cross-learning of Section 7.

# Case study: the M4 benchmarks on M4 Hourly
The case study asks whether the benchmark row of M4 can be reproduced from its published specification. It works through the specification on the 414 hourly series, the seasonality test, the classical decomposition and the benchmarks, compares the replicated scores with the official ones, and then runs the same benchmarks on the Romanian load with the day-ahead protocol of Chapter 1.

## Motivation and scope of the case study {h=9fd23d3a}
A benchmark is useful only if it can be reproduced. The M4 benchmarks have a written specification, in the section "The Benchmarks" of the M4 Competitor's Guide (2018, pp. 6–7), code in the file "Benchmarks and Evaluation.R" of the M4 repository, and official results [@MakridakisSpiliotisAssimakopoulos2020]. The case study tests whether the three agree.

The hourly series are chosen because they are the M4 frequency closest to the Romanian load: 414 series with 48 horizons and a strong daily cycle. The section covers the data, the seasonality test, the decomposition, the benchmarks and their scores, and then transfers the benchmarks to the load.

## The hourly series of M4 {h=b03aaa21}
The chart shows the last two weeks of training data and the 48 test hours of two of the 414 series, H1 and H121, both in the category "Other" with 700 training hours. Both have a strong daily cycle; their levels differ by three orders of magnitude.

@after
Stepping through the series shows the variety of the set: levels from 10 to about 700,000, daily profiles of different shapes and amplitudes, and in some series weekly patterns or trends within the last two weeks.

## Interpretation of the M4 hourly data {h=65e26d1d}
All 414 hourly series belong to the category "Other": 169 have 700 training hours and 245 have 960, and each is followed by 48 test hours. The series share a daily cycle, but its shape and level differ from series to series, and some series also show weekly patterns and trends.

All values are positive, so sMAPE and the multiplicative models of exponential smoothing are defined on every series. The length of the series matters for the benchmarks: 700 hours are 29 days, enough for the daily cycle but only four weeks of any weekly pattern.

## Specification (1/3): the seasonality test {h=d1e1230f}
The M4 benchmarks first decide whether a series is seasonal by a 90% test on the autocorrelation at lag $m$, as specified in the M4 Competitor's Guide (2018):

$$ \text{seasonal} \iff |r_m| > 1.645\sqrt{\frac{1 + 2\sum_{k=1}^{m-1} r_k^2}{n}}, $$ {#eq:seastest}

where $r_k$ is the sample autocorrelation at lag $k$, $m = 24$ and $n$ the length of the series. The bound is the Bartlett standard error of $r_m$ under the null of an MA($m-1$) process, the same test as in @FiorucciEtAl2016, Section 2.1. Series shorter than $3m$ are treated as not seasonal.

For H121, with $n = 700$, the autocorrelations give $r_1 = 0.969$ and $\sum_{k<24} r_k^2 = 7.639$, so the critical limit is $1.645\sqrt{(1 + 2\cdot 7.639)/700} = 0.251$. Since $r_{24} = 0.917$ exceeds it, the series is seasonal.

## Seasonality test on the M4 hourly series {h=396388ed}
Each point of the chart is one series: $|r_{24}|$ on the vertical axis against its critical limit on the horizontal axis. Points above the dashed diagonal are seasonal by the test; the single point below it, marked by a cross, is the only series that is not.

@after
Changing the level of the test hardly changes the result: 413 series are seasonal at the 80%, 90% and 95% levels, and 411 at the 99% level. On hourly data the daily cycle is so strong that the choice of level does not matter.

## Interpretation of the seasonality test {h=7ab6a8fa}
The test finds 413 of the 414 series seasonal; one series is not. Most series lie far above the limit, because the daily cycle dominates their autocorrelations.

The test decides the pipeline. Seasonal series are decomposed, and all benchmarks except Naive1 and the seasonal naive forecast are computed on the seasonally adjusted series and then reseasonalised. The one non-seasonal series is forecast from its raw values.

## Specification (2/3): classical decomposition {h=b75a32ab}
The seasonal indices come from a classical multiplicative decomposition. The trend is a centred $2\times 24$ moving average,

$$ T_t = \frac{1}{24}\left(\tfrac12 y_{t-12} + y_{t-11} + \dots + y_{t+11} + \tfrac12 y_{t+12}\right), $$ {#eq:ma224}

and the seasonal index of each position $j = 1,\dots,24$ of the daily cycle is the mean of the ratios $y_t/T_t$ at that position, normalised so that the 24 indices average to one: $\bar s_j = \text{mean}\{y_t/T_t : t \equiv j \bmod 24\}$ and $s_j = \bar s_j / (\frac1{24}\sum_i \bar s_i)$.

The adjusted series is $y_t/s_{j(t)}$. The benchmarks forecast it, and the forecasts are multiplied by the last 24 indices, repeated over the 48 test hours. The indices are estimated once from the whole training sample and do not change over time.

## Classical decomposition of one hourly series {h=740602b3}
The left panel shows the last week of training data of H121 with the centred moving average and the seasonally adjusted series; the right panel shows the 24 seasonal indices. The moving average follows the level through the week; the adjusted series removes most of the daily cycle but not all of it.

@after
Stepping through the series shows how different the daily profiles are: the ratio of the largest to the smallest index ranges from 1.01 to 126 across the 414 series, with a median of 1.80. Every series gets its own indices, but each uses one fixed profile for all days.

## Interpretation of the decomposition {h=897a036f}
For H121 the indices range from 0.777 to 1.200, with the minimum at position 11 and the maximum at position 23 of the cycle; the positions are counted from the first observation of the series, not from midnight. The adjusted series is smooth but not flat, and it is this series that Naive2, SES, Holt, Damped and Theta extrapolate.

The decomposition assumes one fixed profile: weekdays and weekends share the same 24 indices. Where the daily profile differs between days of the week, the adjusted series keeps a weekly pattern that the smoothing methods cannot forecast, and the reseasonalised forecast applies the same profile to every day.

## Specification (3/3): the benchmarks {h=c9cddd37}
The table lists the benchmarks. Naive1 forecasts the last value of the raw series, and the seasonal naive copies the value 24 hours earlier, $y_{n+h-24\lceil h/24\rceil}$. Naive2 forecasts the last adjusted value, reseasonalised. SES, Holt and Damped are ETS(A,N,N), ETS(A,A,N) and ETS(A,Ad,N) with optimised initial states on the adjusted series; Theta is the classic method of Section 4, with negative forecasts set to zero; Comb is the average of SES, Holt and Damped. Automatic ETS and ARIMA are fitted to the raw series as standards of comparison, and the MLP uses three lags of the adjusted, detrended series with six linear hidden units.

The scores follow the guide: sMAPE and MASE with $m = 24$ for each series, averaged over series and horizons, and OWA from the totals, @eq:owa.

## Replicated and official M4 Hourly results {h=1f1d3a2c}
The table compares the replicated sMAPE, MASE and OWA with the official values, from the sheet "Point Forecasts-Frequency" of the M4 repository; for ETS and ARIMA the official values are computed from the official forecasts. The naive methods agree to the third decimal: Naive1 has sMAPE 43.003 and MASE 11.608 in both columns, Naive2 18.383 and 2.395.

SES and Theta agree closely (OWA 0.990 and 1.006 in both), and so do ETS and ARIMA in total (0.803 and 0.562 replicated, 0.852 and 0.577 official). Holt, Damped and Comb do not: the replicated OWA is 1.045, 0.989 and 1.005, the official 2.749, 1.141 and 1.556. The MLP has OWA 0.850 in the replication and 0.921 officially.

## OWA of the replicated and official M4 Hourly benchmarks {h=b953c50c}
The chart shows the OWA of the table, replicated in blue and official in red, relative to Naive2 (dashed line at 1). Where the bars match, the replication reproduces the benchmark; where they do not, something in the specification was left open.

@after
Scoring the two days of the horizon separately shows where the official Holt fails: OWA 1.024 replicated against 1.878 official for horizons 1–24, and 1.065 against 3.571 for horizons 25–48. A steep slope extrapolated for 48 hours produces errors that grow with the horizon.

## Interpretation of the replication (1/2) {h=43f819c7}
The replication is exact where nothing is optimised: Naive1, the seasonal naive and Naive2 reproduce the official totals. SES and Theta agree series by series: their forecasts are within 1% of the official forecasts on 410 (SES) and 411 (Theta) of the 414 series, and the OWA of Theta is 1.006 in both.

The seasonal naive forecast beats all the smoothing benchmarks, with OWA 0.628. Copying the previous day is better than applying a fixed multiplicative profile to a smoothed level, because the profile of the previous day contains the current shape of the cycle.

## Interpretation of the replication (2/2) {h=19df4e15}
Holt and Damped differ. Their replicated forecasts are within 1% of the official ones on only 155 (Holt) and 231 (Damped) series, and the official forecasts have a MASE above 10 on 119 series for Holt and 11 for Damped, against 6 and 6 in the replication. The largest gap in MASE for a single series is 91.0.

The models are the same; the optima differ. The trend parameters come from a numerical search, and many official fits extrapolate a steep slope that the replication does not find. ETS and ARIMA, also optimised, are close in total: OWA 0.803 and 0.562 in the replication, 0.852 and 0.577 officially. A benchmark that depends on an optimiser is reproducible only together with its optimiser.

## M4 benchmarks on the Romanian load {h=20e77400}
The transfer uses the protocol of Chapter 1. Forecasts are issued at 12:00 for the 24 hours of the next day, so the targets lie 13 to 36 hours after the last observation, on 137 forecast days, one in five, from 1 January 2025 to 12 November 2026. Each method is refitted at every issue on the last 28 days, 672 hours, the length of a short M4 series.

The methods are the seasonal naive forecasts with lags 24 and 168, the M4 benchmarks with $m = 24$ as the M4 rule prescribes for hourly data, the same benchmarks with $m = 168$, one week, and automatic ETS and ARIMA with $m = 24$. They are scored by MAE, sMAPE and MASE, the last scaled by the seasonal naive with $m = 24$ over the 364 days before the issue, and by the geometric mean of relative MAE against the lag-168 naive.

## M4 benchmarks on the Romanian hourly load {h=923fbd16}
The chart shows the MASE of the twelve methods over the 137 forecast days: the baselines of Chapter 1 in blue, the M4 benchmarks with $m = 24$ in amber and with $m = 168$ in red, automatic ETS and ARIMA in green. The seasonal naive with lag 168 has the shortest bar.

@after
Restricting the forecast days does not change the conclusion. On Monday to Friday ARIMA comes closest to the weekly naive (MASE 1.045 against 0.993), on Saturday and Sunday Naive2 and SES with $m = 168$ (1.305 against 0.785); in 2025 and in 2026 separately the weekly naive also has the lowest MASE.

## Interpretation of the load benchmarks {h=0daa6e73}
No M4 benchmark beats the weekly seasonal naive, which has MASE 0.933 and MAE 399 MW. The closest is ARIMA, with MASE 1.141 and MAE 486 MW. Theta has MASE 1.616 with $m = 24$ and 1.402 with $m = 168$: the weekly period helps, but not enough.

The reason lies in the issue time. Naive2, SES and Theta start from the last deseasonalised value, which at the 12:00 issue is the load of 11:00. That hour is volatile: the mean absolute change of the load from one day to the next is 13.7% at 11:00, against 4.0% at 23:00. Automatic ETS fails here as it did on M4 Hourly, with MASE 2.162, because AICc chooses non-seasonal forms.

## Day-ahead errors by hour on the Romanian load {h=de1a37f8}
The chart shows the MAE of six methods by hour of the target day, for forecasts issued at 12:00 of the previous day. The seasonal naive with lag 168 (dashed) is lowest at most hours; the level methods, Theta and Comb, stay high at every hour.

@after
On Saturday and Sunday the gap between the weekly naive and the other methods widens: it copies the profile of the same weekday one week earlier, hour by hour, while the level methods scale a fixed profile by the level of 11:00 on a working day.

## Interpretation of the load horizons {h=4cc180d6}
The level methods are poor at every hour. At 00:00 the MAE of Theta with $m = 168$ is 585 MW against 220 MW for the weekly naive; at 23:00 it is 642 MW against 245 MW.

Copies of observed hours do best early in the day: at 00:00 the seasonal naive with lag 24 has MAE 194 MW and ARIMA 208 MW, because the hours before noon of the previous day are already observed at the issue time. The issue time belongs to the specification of the task. M4 forecasts start right after the last observation; day-ahead bids are due around noon of the previous day, and a benchmark that ignores this difference is tested on a different task.

## Recap: the case study {h=fb35b15d}
The M4 benchmark row is reproducible: exactly for the naive methods, series by series for SES and Theta. Trend estimation is fragile: Holt and Damped depend on the optimiser, and the official forecasts contain explosive slopes.

On the Romanian load, issued at 12:00 for the next day, no M4 benchmark beats the weekly seasonal naive. The next section returns to M4 Hourly to ask why the machine-learning benchmarks lost.

## @end
A benchmark transfers with its specification, not with its ranking. On M4 Hourly the published specification reproduces most of the row; on the Romanian load the same specification, applied with the issue time of a real day-ahead task, loses to the simplest seasonal baseline.

# Early results of machine learning in forecasting competitions
The machine-learning benchmarks of M4 were worse than Naive2, and in M3 a study of ten ML methods found them dominated by statistical ones. M5 was won by machine learning. This section uses one network architecture on M4 Hourly, fitted locally to each series or globally across series, to show that the difference lies in how the models were fitted, and states the reasons.

## Motivation and scope of the machine-learning results {h=1568f973}
Machine learning lost in M3 and M4 and won in M5. If the reason were the method class, the M5 result would be an exception; if it is the way the models were fitted, the M5 result is what one should expect once the fitting changes. The two explanations can be separated on the same data.

The section fits one network architecture in two ways: locally, one network per series as the M4 MLP benchmark does with three lags, and globally, one network for many series. It then states three reasons for the early results and the link to Chapter 3.

## Local and global neural networks on M4 Hourly {h=2a16b0a2}
The chart shows the OWA on all 414 series of a global network trained on the windows of $k$ series, for $k$ from 10 to 414, against horizontal lines for the same network fitted to each series separately, the M4 MLP benchmark, Theta, ETS and ARIMA. The network takes the last 168 hours divided by their mean as input and returns 48 outputs, with one hidden layer of 256 units, averaged over five random starts.

@after
Scoring the two days of the horizon separately keeps the ranking: ARIMA is best on both (OWA 0.522 and 0.598), the global network trained on 200 series second (0.595 and 0.602) and the local networks third (0.693 and 0.696). The global network gains on ARIMA in the second day.

## Interpretation of local and global networks {h=bd552f01}
The local network, one per series, has OWA 0.694: better than the M4 MLP benchmark (0.850), which uses only three lags, but worse than ARIMA (0.562). The global network improves with the number of series in its training set: OWA 0.763 with 10 series, 0.680 with 50, 0.598 with 200 and 0.614 with all 414. From 50 series on it beats the local networks.

The architecture is the same in all cases; only the data differ. A series of 700 hours provides 485 training windows, while the global network trained on all series sees 66,433 windows, and the network has 55,600 weights. Fitted locally, the network has far more weights than examples; fitted globally, it has more examples than weights.

## Evidence before M4 {h=51508e04}
@MakridakisSpiliotisAssimakopoulos2018a compared eight statistical methods with ten ML methods on 1045 monthly M3 series with horizon 18: MLP, Bayesian neural network, radial basis functions, kernel regression, $k$-nearest neighbours, CART, support vector regression, Gaussian processes, a recurrent network and an LSTM. In their words, the ML methods were dominated across both accuracy measures used and for all forecasting horizons examined.

Earlier competitions had compared neural and statistical methods as well: the NN3 competition for neural networks and computational intelligence [@CroneHibonNikolopoulos2011] and the tourism forecasting competition [@AthanasopoulosEtAl2011]. In all of them the neural networks were fitted to each series separately.

## Small samples per series {h=73e7ee70}
A series of length $n$ provides

$$ N_{\text{win}} = n - L - H + 1 $$ {#eq:nwin}

training windows of $L$ inputs and $H$ targets. With $n = 700$, $L = 168$ and $H = 48$ that is 485 windows; with $n = 960$, 745 windows. A network with $u$ hidden units has $k = (L+1)u + (u+1)H$ weights, which for $u = 256$ is 55,600, far more than the number of windows.

The hourly series are long by M4 standards. The minimum lengths are 13 for yearly, 16 for quarterly and 42 for monthly series, against 700 for hourly ones (M4 Competitor's Guide, 2018). On the yearly and quarterly series of M4, a network fitted to one series has only a handful of windows to learn from.

## Local fitting and overfitting {h=ba7ef75c}
The expected squared error of a fitted forecast $\hat f$ at a new point decomposes as

$$ \mathbb{E}(y - \hat f)^2 = \sigma^2 + \big(f - \mathbb{E}\hat f\big)^2 + \text{Var}(\hat f), $$ {#eq:biasvar}

where $f$ is the best predictor and $\sigma^2$ the noise variance; the second term is the squared bias and the third the variance of the estimate. A flexible model fitted to few windows has a small bias but a large variance, and the variance term dominates.

Averaging five random starts reduces the variance only partly, because all five networks are fitted to the same few windows. The statistical benchmarks have few parameters, SES two, and a small bias costs less than a large variance; the combination puzzle of Section 5 is the same trade-off.

## Absence of cross-learning {h=03a18c0e}
A global model, introduced in Chapter 1, estimates one parameter vector from all series:

$$ \hat\theta = \arg\min_\theta \sum_{i=1}^{N}\sum_t L\left(\frac{y_{i,t+1:t+H}}{s_{i,t}},\; f\Big(\frac{y_{i,t-L+1:t}}{s_{i,t}};\theta\Big)\right), $$ {#eq:global}

where $s_{i,t}$ is the scale of series $i$ at origin $t$, here the mean of the inputs, and $N$ the number of series. Scaling puts the series on a common footing, so that a pattern learned on one series applies to the others.

@MonteroMansoHyndman2021 show that a global model can match any set of local models in approximation, and @SemenoglouEtAl2021 and @JanuschowskiEtAl2020 report the empirical advantage of global models. The M4 winner [@Smyl2020] combined a global network with local states, and the M5 winners were global LightGBM models.

## Statistical and machine-learning methods {h=aa6d7006}
@MakridakisSpiliotisAssimakopoulos2018a, Section 5, found it upsetting from a scientific point of view that a sophisticated method requiring academic expertise and computer time could be less accurate than a much simpler one. Their comparison, however, fitted every ML method to one series at a time.

After M5, the evidence points to local fitting, not to the method class. Machine learning wins when there are many related series and exogenous inputs, and when one model is trained on all of them. Chapter 3 develops global models, features and gradient boosting.

## Recap: early results of machine learning {h=db7d6303}
Local ML models have many weights and few windows. Global ML learns one model from all series, and the same network improves with every series added.

ARIMA still leads a simple global network on M4 Hourly; better architectures are the subject of Chapters 6 to 8. The last section asks what an AI assistant can contribute to answering such questions.

## @end
The early losses of machine learning are explained by small data per series, high variance of local fits and the absence of cross-learning. The same network that loses when fitted to one series improves when trained across many, which is the starting point of Chapter 3.

# AI for scientific discovery
The last section returns to the question of the chapter, when a benchmark row transfers to new data, and asks how an AI assistant can help answer it. The assistant speeds up the search of the literature and the coding of a specification; the human checks the specification, the scores and the reference values.

## Open research question {h=e036c560}
A benchmark row is not a property of the methods alone. The M4 row depends on the seasonal period, on the optimiser that fits the trend models and on the measure; on the Romanian load, issued at 12:00 for the next day, no M4 benchmark beats the weekly seasonal naive. When a published row transfers to new data is therefore an open question for every new data set.

An answer requires the exact specification, rerun under a fixed protocol. An AI assistant can write the code faster than a human; the human has to check that the code implements the specification and not a plausible variant of it.

## AI assistants in the research process {h=9865daff}
The assistant can contribute at every step of the loop. For the literature, it can list papers that replicate the M4 benchmarks on hourly data; every reference it returns is checked on Crossref, because a plausible but non-existent reference is a known failure. For hypotheses and code, it can translate the function Theta.classic of the M4 code into Python and write a test that Theta equals SES with drift on simulated series.

For robustness, it can compare the settings of the R function ets in the forecast package with those of statsforecast, the kind of difference that separates the replicated from the official Holt results. In the report, the numbers come from the code and the references from Crossref, never from the assistant's memory.

## Checks by the researcher {h=e397fb68}
The human checks the specification line by line: the seasonality test, the decomposition, the reseasonalisation and the truncation of negative forecasts. Each is a place where a plausible implementation differs from the M4 code.

The human also checks the scores, OWA computed from the mean sMAPE and the mean MASE, with the MASE scale computed on the training data with the period of the frequency, and the reference values, which must be the official results and forecasts, not numbers remembered by the assistant.

## Exercise: verification of an AI assistant's summary of M4 {h=e25aa816}
The mini-case is a constructed example: an assistant states that Holt is a strong benchmark on M4 Hourly and that Comb improves on it. The official results contradict both statements for the hourly series: Holt has OWA 2.749 and Comb 1.556, while Naive2 has 1.000 and the seasonal naive 0.627.

The replication explains the error. The replicated Holt has OWA 1.045; the official Holt has explosive trends on 119 series. A summary that treats Holt as a method with one well-defined result ignores the optimiser, and a statement that is true on all 100,000 series is false on the hourly ones.

## Project idea {h=37825065}
A project can replicate one row of M4 benchmarks with the exact specification from the M4 code and the official numbers as reference, and then run the same benchmarks on a new data set under the AITS protocol. The data are available: M4 from its official repository, the Romanian load and electricity prices from Energy-Charts.

A doctoral extension can design a test choosing between the periods 24 and 168, calibrated by simulation, or compare Theta with two seasonal periods against ARIMA and a global network. Both questions arise directly from the case study.

## Key takeaways {h=73f2045f}
The M competitions are the experiments of forecasting, scored by sMAPE, MASE and OWA, and in M5 by WRMSSE. ETS and ARIMA select one model per series by AICc; Theta and combinations need no selection; equal weights are hard to beat because estimated weights carry estimation error.

A benchmark transfers with its specification: on the Romanian load, issued at 12:00, the weekly seasonal naive stays the best. Local machine learning lacked data per series; global models, which learn across series, are the subject of Chapter 3.

## @end
The chapter has fixed the reference that later methods must beat: automatic ETS and ARIMA, Theta, equal-weight combinations and the seasonal naive, run with their published specification under the protocol of Chapter 1. Every claim of progress in the following chapters is a comparison with this set.
