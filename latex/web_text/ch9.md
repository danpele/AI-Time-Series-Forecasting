<!--
Course text of the web version, Chapter 9 (EN). Inserted into the page by latex/build_web_lecture.py.
Format: # section title (introduction), ## slide title {h=hash} (text), @after (text after the live block), ## @end (summary).
Numbered equations: $$ ... $$ {#eq:label}, reference @eq:label. Citations: @Key -> Author (year), [@Key] -> (Author, year).
Current hashes: python3 latex/build_web_lecture.py 9 --hashes
-->

## @intro

@epigraph ZengEtAl2023
> Surprisingly, our results show that LTSF-Linear outperforms existing complex Transformer-based models in all cases, and often by a large margin (20% ∼ 50%).

@text
Chapters 7 and 8 built increasingly elaborate networks for the long horizon: stacks of dense blocks with basis expansions, then Transformers whose tokens are time steps, patches or whole channels. Each of these models was published with a results table on the same handful of benchmark data sets, and each table showed the new model ahead. In 2023 @ZengEtAl2023 asked a simple question of this literature: what does a single linear map from the input window to the forecast horizon achieve on the same benchmark? Their answer, that a one-layer linear model beat the Transformers of 2021 on nine data sets, started a debate that this chapter follows.

The debate has two sides, and the chapter replicates the main contributions of both. On the side of simple models stand Linear, NLinear and DLinear, and the observation of @TonerDarlow2024 that all three are the same affine function of the window and can be solved in closed form by least squares. On the side of new architectures stand TSMixer of @ChenEtAl2023, which keeps the linear map along time and adds mixing across channels, and TimesNet of @WuEtAl2023, which folds the series at its dominant periods and applies two-dimensional convolutions. Each model is specified with its formulas, trained with the settings of its paper and scored on the windows of Chapters 7 and 8, so that the results of N-BEATS, N-HiTS, TiDE, PatchTST, iTransformer and Autoformer enter the same table.

The second half of the chapter turns from the models to the benchmark. A result on the long-horizon benchmark depends on choices that are rarely the subject of a paper: the look-back window given to each model, the normalisation of the window, the test loader, the file that holds the data and the random seed. Each of these choices is varied on real data, and each moves a published ranking.

@chart aits_ch9_debate
Test MSE on ETTm2 against the horizon: DLinear with a look-back of 336 steps (mean of five seeds), the Autoformer of Chapter 8 with a look-back of 96 steps, and Repeat, the last value carried forward; dashed lines are Table 2 of Zeng et al. (2023).

@goals
- **Write** Linear, NLinear and DLinear and show that each is an affine map of the input window.
- **Solve** the linear forecaster in closed form through the normal equations, with and without the last value removed.
- **Explain** reversible instance normalisation and its effect under the level shift of the ETT test period.
- **Specify** TSMixer (time mixing, feature mixing, the temporal head) and TimesNet (Fourier periods, two-dimensional folds, Inception convolutions).
- **Replicate** a published long-horizon result with its exact specification and several seeds.
- **Audit** a benchmark comparison: look-back windows, the test loader, the data file, seeds and a test of every gap.

@plan
- The long-horizon benchmark | The forecasting task, the ETT data and its splits, scores on standardised data, the naive benchmarks and the claim of 2023.
- LTSF-Linear: Linear, NLinear and DLinear | The three linear models, the decomposition of DLinear, the replication of Table 2 with five seeds and the learned weights.
- Least squares and the linear family | Why the three models are one function class and how least squares solves it in closed form.
- Normalisation: RevIN and distribution shift | Reversible instance normalisation, its relatives and what it buys on the ETT test period.
- TSMixer: mixing time and channels | The mixer block, the replication of Table 3 and the role of normalisation.
- TimesNet: periods and 2D variation | Periods from the Fourier transform, the folded sequence, the replication of Table 13 and a forecast that depends on its test batch.
- Benchmark pathologies | The look-back window, the dropped last test batch, sentinel codes in the Weather data, and seeds.
- Case study: joint comparison of the models of Chapters 7 to 9 | Every forecaster of three chapters on the same windows, Diebold–Mariano tests against least squares, cost.
- AI for scientific discovery | The open research question, AI assistants in the research process and the checks by the researcher.

## Acronyms used in this material (1/2) {h=b10f5b9e}
The chapter uses the vocabulary of forecasting benchmarks and of the network architectures of Chapters 6 to 8. The data sets are the Electricity Transformer Temperature (ETT) data, with its hourly series ETTh1 and its 15-minute series ETTm2, whose target is the oil temperature (OT), and the Weather data of the Max Planck Institute in Jena, whose variables include carbon dioxide (CO$_2$) and photosynthetically active radiation (PAR). The task is long-term series forecasting (LTSF), carried out with direct multi-step (DMS) forecasts rather than iterated multi-step (IMS) forecasts.

The models are built from a few components: the multilayer perceptron (MLP), batch normalisation (BN), the rectified linear unit (ReLU), reversible instance normalisation (RevIN), and the fast Fourier transform (FFT) of TimesNet. OLS denotes ordinary least squares; OLS-N is the same estimator on windows from which the last value has been subtracted, the closed-form counterpart of NLinear.

## Acronyms used in this material (2/2) {h=a93f2777}
The second part lists the names of the evaluation tools. Forecasts are compared with the mean squared error (MSE) and the mean absolute error (MAE), and paired comparisons use the Diebold–Mariano (DM) test with the small-sample correction of Harvey, Leybourne and Newbold (HLN) and a heteroskedasticity and autocorrelation consistent (HAC) variance. TFB is the time series forecasting benchmark of @QiuEtAl2024, which documented the dropped last test batch.

The remaining entries are institutions and venues: IDEA, the International Digital Economy Academy in Shenzhen, where part of the LTSF-Linear team worked, and the conferences where the models appeared, among them the International Conference on Learning Representations (ICLR) and the conference of the Association for the Advancement of Artificial Intelligence (AAAI).

## Today's question {h=7cce6048}
The question of the chapter is whether the complex models of the last two chapters win on the benchmark on which they were published. The answer is less a verdict on any single architecture than a statement about what the benchmark can resolve. A linear map of the window, fitted by least squares after removing the last value of the window, needs no training loop, no seed and no tuning, and it matches the trained networks on the ETT data. TSMixer and TimesNet reproduce their published tables closely, which shows that the replications are faithful, but on the same windows neither separates itself clearly from the least-squares baseline.

The chapter also shows why published tables disagree with one another. The look-back window given to a baseline, the normalisation inside each window, the way the test loader treats the last batch, the codes for missing values in a data file and the random seed of a single run each move the scores by amounts comparable to the gaps between published models. Every number in the chapter comes from models trained on real data with the specification of their papers.

## Roadmap of the chapter {h=b021e29d}
The first row of the roadmap moves from the benchmark to the simplest models and their analysis: the long-horizon task and its data, the three linear models of @ZengEtAl2023, their closed-form solution by least squares, the normalisation that makes them work under a shifting level, and TSMixer, the first model that adds capacity on top of the linear map. The second row starts with TimesNet, a model built on periods rather than on a linear map, and then turns to the benchmark itself.

The two sections in red are the empirical core. The pathologies section varies one protocol choice at a time on the replicated models, and the case study puts the forecasters of Chapters 7, 8 and 9 into one table with paired tests on identical windows. The chapter closes with the open research question that the debate leaves and with the role of an assistant in studying it.

## Prerequisites for Today (1/2) {h=af3a986a}
The chapter builds directly on the long-horizon protocol of Chapters 7 and 8: the ETT data split into 12 months of training, 4 of validation and 4 of test, standardised with the mean and standard deviation of the training part, and scored on every rolling test window. The reference rows of the comparison table, N-BEATS, N-HiTS, TiDE, PatchTST, iTransformer and Autoformer, were trained on exactly these windows, which makes their forecasts directly comparable with those of this chapter.

From Chapter 8 the chapter takes one finding in particular. The ablation of PatchTST showed that channel independence, a single model applied to every channel separately, carried most of its gain over the earlier Transformers, while patching mainly reduced the cost. All linear models of this chapter are channel-independent in the same sense, so the question becomes how much of the accuracy of the channel-independent Transformer a channel-independent linear map already achieves. Linear regression with its normal equations is the only other prerequisite.

## Prerequisites for Today (2/2) {h=776436d5}
Forecasts are compared as in Chapter 1, through loss differentials on the same targets and the Diebold–Mariano test. Because consecutive test windows overlap in $H - 1$ of their $H$ targets, the window losses are autocorrelated, and the variance of their mean must be estimated with a HAC estimator; the HLN correction adjusts the statistic for the small effective sample. A difference that the test does not separate from noise is reported as such and never as equal accuracy.

TimesNet chooses its periods with the discrete Fourier transform, whose amplitudes at frequency $f$ measure how strongly a cycle of $T/f$ steps is present in a sequence of $T$ steps. The training vocabulary of Chapter 6, mini-batches, the Adam optimiser, early stopping on a validation split, batch normalisation, dropout and residual connections, is used throughout.

## Learning outcomes {h=1c4de0b7}
The outcomes follow the order of the chapter. The first two are analytical: writing the three LTSF-Linear models and showing that they are the same class of affine maps, then computing the best member of that class directly by least squares. The third concerns normalisation: reversible instance normalisation (RevIN) removes the level and scale of each window and restores them at the output, and its effect is largest when the test period sits at a different level from the training period, as it does on ETT.

The fourth outcome is the specification of two published architectures, TSMixer and TimesNet, down to the shapes of their weight matrices. The last outcome is the one the debate is really about: given a benchmark result, identify the protocol choices behind it and test whether the reported gap is larger than what seeds, windows and loaders produce on their own.

## Data used in this chapter {h=bd16193f}
Two data sets are used. The ETT data of @ZhouEtAl2021 contain six load channels and the oil temperature of two electricity transformers; ETTh1 is hourly and ETTm2 is sampled every 15 minutes. The chapter uses the first 14,400 hours of ETTh1 and the first 57,600 quarter-hours of ETTm2, from 1 July 2016 to 20 February 2018, with the splits of Chapters 7 and 8. The forecasts of the models of those chapters on the same test windows are the reference rows of the comparison.

The second data set is the Weather benchmark. Instead of the copy of the file distributed with the benchmark code, the chapter reads the 2020 records of the roof station of the Max Planck Institute for Biogeochemistry in Jena [@MaxPlanckInstituteForBiogeochemistry2020], 21 meteorological variables every 10 minutes, under a CC BY 4.0 licence. Reading the source makes visible how missing values are coded in the benchmark, which becomes one of the pathologies of Section 7.

## A linear map against a Transformer on ETTm2 {h=553d0faa}
The chart repeats the comparison that opened the debate. DLinear, a linear model with a look-back of 336 quarter-hours, is set against the Autoformer of Chapter 8, a Transformer with series decomposition and auto-correlation attention trained with its published look-back of 96 steps. Repeat, which carries the last observed value forward over the whole horizon, marks the level of a forecast that uses no model at all. Solid lines are the forecasts of this course on the ETT protocol; the dashed lines show Table 2 of @ZengEtAl2023.

The three lines separate clearly. DLinear lies below Autoformer at every horizon, and both lie below Repeat. The published values of DLinear lie on top of the replication, which shows that the comparison is not an artefact of the protocol of this course.

## Interpretation of the opening comparison {h=d2a671b6}
At the shortest horizon of 96 quarter-hours the test MSE of DLinear is 0.169 against 0.241 for Autoformer, a reduction of 30%. At 720 quarter-hours, seven and a half days, the two are closer, 0.407 against 0.424, a reduction of 4%. The replicated values agree with the published ones at the short horizon: 0.169 against 0.167 for DLinear and 0.266 against 0.266 for Repeat.

The chart does not say why the linear model wins. It differs from Autoformer in at least three ways at once: its look-back is three and a half times longer, it treats every channel separately, and it has no attention. The rest of the chapter separates these factors. Section 3 shows that the linear model itself can be computed without training, Section 4 that the treatment of the level of each window matters more than the architecture, and Section 7 that the look-back given to each model can reverse a ranking.

# The long-horizon benchmark
This section states the forecasting task of the benchmark, the ETT data and the way it is split and scored, and the naive forecasts that any model has to beat. It ends with the claim of @ZengEtAl2023, which set the agenda for the rest of the chapter. The section is short because the protocol is the one of Chapters 7 and 8; what is new is the attention to the properties of the test period, which explain much of what follows.

## The ETT data and the level of each split {h=821ffc76}
The chart shows the daily mean of the oil temperature of the two transformers over the 20 months used by the benchmark, with the mean of each split marked as a horizontal bar. Both series follow the seasons: high temperatures in the summers of 2016 and 2017, low temperatures in the winters. The splits are contiguous blocks in time, 8,640, 2,880 and 2,880 hours for ETTh1 and 34,560, 11,520 and 11,520 quarter-hours for ETTm2.

Because the splits are contiguous, the test period is a single autumn and winter, 23 October 2017 to 20 February 2018, while the training period covers a full year from July 2016 to June 2017. The bars make the consequence visible: the test months sit well below the training level, and on ETTm2 the validation months, a late summer, sit well above it.

## Interpretation of the splits {h=83afa0e9}
The mean oil temperature of ETTh1 is 17.1 degrees Celsius in the training split and 4.8 degrees in the test split; for ETTm2 it is 26.9 and 14.4 degrees. After standardisation with the training mean and standard deviation, the test values of ETTh1 have a mean of $-1.34$ and a standard deviation of 0.34: the whole test period lies more than one training standard deviation below the training mean, in a narrow band.

This shift has a direct consequence for any model that carries a level learned in training. A forecast that reverts towards the training mean is systematically too high on the test months. Models that measure the level from the input window itself, by subtracting the last value or by normalising each window, are insulated from the shift. The benchmark therefore rewards a specific property, robustness to a level shift between training and test, and part of every published ranking on ETT is a ranking on this property.

## The long-horizon forecasting task {h=1ecf6503}
A multivariate series with $C$ channels is observed at regular steps. At a forecast origin $t$ the model receives the window of the last $L$ observations of all channels and returns the next $H$ values of all channels. With $\mathbf{y}_s \in \mathbb{R}^C$ the standardised channels at step $s$, the input and target are

$$ \mathbf{X}_t = \left(\mathbf{y}_{t-L+1}, \dots, \mathbf{y}_{t}\right) \in \mathbb{R}^{C \times L}, \qquad \mathbf{Y}_t = \left(\mathbf{y}_{t+1}, \dots, \mathbf{y}_{t+H}\right) \in \mathbb{R}^{C \times H}, $$ {#eq:task}

and every model of the chapter is a direct multi-step (DMS) forecaster $\hat{\mathbf{Y}}_t = f_\theta(\mathbf{X}_t)$ that emits all $H$ steps in one pass.

The alternative, iterated multi-step (IMS) forecasting, produces one step at a time and feeds each forecast back as an input for the next. IMS needs only a one-step model, but its errors compound along the horizon, and the horizons of the benchmark, 96 to 720 steps, are long. @ZengEtAl2023 argued that the gains of the Transformers of 2021 over older recurrent models came largely from switching to DMS, which motivated their own DMS linear baseline.

## Scores on standardised data {h=64663967}
Each channel $c$ is standardised with the mean $\bar y_c$ and standard deviation $s_c$ of its training split, and the forecasts are scored in these units. The test MSE averages the squared error over the $N$ test windows, the $C$ channels and the $H$ steps,

$$ \mathrm{MSE} = \frac{1}{N C H} \sum_{j=1}^{N} \sum_{c=1}^{C} \sum_{h=1}^{H} \left(z_{c, t_j + h} - \hat z_{c, t_j + h}\right)^2, $$ {#eq:mse}

and the MAE replaces the square by the absolute value. Every channel counts equally in units of its own training standard deviation, so a channel with a large training spread contributes errors that are shrunk accordingly. This property becomes important for the Weather data in Section 7.

The test windows start at every step of the test split, so their number is $N = T_{\mathrm{test}} - H + 1$: 2,785 windows for ETTh1 at $H = 96$. Two consecutive windows share $H - 1$ of their targets. The window losses are therefore strongly autocorrelated, the effective number of independent observations is much smaller than $N$, and any test of a difference between two models must account for the overlap.

## Origin of the ETT data {h=f2c97483}
The ETT data were published by @ZhouEtAl2021 with Informer and record two transformers of the electricity grid in China between July 2016 and June 2018. The six load channels distinguish high, middle and low voltage load, each split into useful and useless load, and the seventh channel is the oil temperature. The 1 and 2 in the names refer to the two transformers, the h and m to hourly and 15-minute sampling.

The oil temperature is the operational target. Transformer insulation degrades quickly when the oil runs hot, and an operator who knows the oil temperature ahead of time can set the safe load of the transformer. In the benchmark, however, the multivariate setting is the default: all seven channels are forecast and scored, so the reported MSE is dominated by the load channels as much as by the oil temperature.

## Naive benchmarks of the long horizon {h=57e0b8e9}
Two naive forecasts frame the scores. Repeat carries the last value of the window forward, $\hat z_{c,t+h} = z_{c,t}$, and appears as a column of Table 2 of @ZengEtAl2023. The seasonal naive forecast repeats the last observed cycle of length $m$, here one day: $m = 24$ hours for ETTh1 and $m = 96$ quarter-hours for ETTm2. Both need no estimation and both use only the window.

At $H = 96$ the test MSE of Repeat is 1.294 on ETTh1 and 0.266 on ETTm2, and that of the seasonal naive forecast 0.512 and 0.263. On ETTh1 the daily cycle is strong, and copying the last day reduces the error of Repeat by more than half; on ETTm2 the two are close. Any trained model on these data should clear the seasonal naive forecast by a margin, and the size of that margin is a more informative score than the MSE alone.

## The claim of Zeng et al. (2023) {h=decbf668}
@ZengEtAl2023, from the Chinese University of Hong Kong and the International Digital Economy Academy in Shenzhen, questioned the use of Transformers for long-horizon forecasting. Their argument was structural: self-attention is permutation invariant, so the order of the time steps enters only through positional encodings, while the order is the main information in a time series. They proposed a family of one-layer linear models, LTSF-Linear, as a baseline.

On nine benchmark data sets, including ETT, Weather, electricity and traffic, the linear models outperformed the Transformers of 2021, Informer, Autoformer and FEDformer, in most settings. The paper changed the field in two ways. The next generation of architectures, PatchTST and iTransformer of Chapter 8 and the TSMixer and TimesNet of this chapter, were designed in response, and every results table since includes the linear models as a reference.

## Recap: the benchmark {h=8a912066}
The benchmark asks for direct forecasts of all channels over horizons of 96 to 720 steps, from windows of $L$ steps, scored by MSE and MAE on data standardised with training moments. The ETT test months lie far below the training level, which rewards models that read the level from the window. The naive forecasts set the floor: the seasonal naive forecast is far better than Repeat on ETTh1 and close to it on ETTm2. The next section takes the linear models of the 2023 claim and replicates them.

# LTSF-Linear: Linear, NLinear and DLinear
The three models of @ZengEtAl2023 share one structure: a linear map from the $L$ values of a channel's window to its $H$ future values, with the same weights for every channel. They differ in what is done to the window before the map. This section defines the three, works through the decomposition of DLinear by hand and on a real window, replicates Table 2 of the paper with five seeds per cell and reads the learned weights.

## Linear, NLinear and DLinear: replicated and published {h=b7dd6925}
The chart compares the replications with the published table on both data sets. For every model and horizon the circles show the mean test MSE of five training runs with different seeds and the bars their range; the dashed lines with open squares are Table 2 of @ZengEtAl2023, which reports a single run per cell.

Two patterns are visible before any formula. On ETTm2 the three models are close at short horizons and NLinear pulls ahead at long ones. On ETTh1 the bars of Linear and DLinear grow wide at 336 and 720 hours, while those of NLinear stay narrow: the first two depend on the seed, NLinear hardly does.

## Content of the replication chart {h=de2bf07f}
The comparison has three dimensions, models, data sets and horizons, and the chart puts the published value next to the distribution of the replication in each cell. A published value inside the seed range is reproduced within the noise of training; a published value outside it reflects a difference in settings, in code, or a single run that landed at the edge of the distribution.

The width of the bars is a result of its own. It measures how much the test score of a model depends on the random initialisation and the order of the mini-batches. When the range of one model is wider than the gap between two models in a published table, a single run cannot rank them.

## Linear: one weight matrix for all channels {h=500dcd9d}
Linear maps the window $\mathbf{x}_c \in \mathbb{R}^L$ of channel $c$ to its forecast $\hat{\mathbf{y}}_c \in \mathbb{R}^H$ by one affine map,

$$ \hat{\mathbf{y}}_c = W \mathbf{x}_c + \mathbf{b}, \qquad W \in \mathbb{R}^{H \times L},\ \mathbf{b} \in \mathbb{R}^H. $$ {#eq:linear}

Row $h$ of $W$ holds the weights that the $L$ past values receive in the forecast of step $h$, so each step of the horizon has its own linear autoregression on the window. The model has no hidden layer and no activation function; it is a multi-output linear regression with $LH + H$ parameters, 32,352 for $L = 336$ and $H = 96$.

The same $W$ and $\mathbf{b}$ are used for every channel. This is channel independence in its simplest form: the seven channels of ETT are treated as seven samples of one univariate problem, and no channel can use the history of another. @ZengEtAl2023 fit the model by Adam on the MSE, as for a network; Section 3 shows that this is unnecessary.

## NLinear: removing the last value {h=f1d16252}
NLinear subtracts the last value of the window before the linear map and adds it back afterwards,

$$ \hat{\mathbf{y}}_c = W\left(\mathbf{x}_c - x_{c,L} \mathbf{1}_L\right) + \mathbf{b} + x_{c,L} \mathbf{1}_H, $$ {#eq:nlinear}

where $\mathbf{1}_L$ is a vector of $L$ ones. The map sees only the changes of the window relative to its last value, and the forecast is anchored at that value. A shift of the whole window by a constant $a$ shifts the forecast by exactly $a$.

This is the property that the ETT splits reward. A window from the cold test months has a low last value, and NLinear forecasts around it; a model that maps raw levels has learned weights and a bias on training windows at a higher level and pulls its forecasts towards that level. In the example of the slide, the window $(2, 4, 3, 5, 4, 6, 8)$ enters the map as $(-6, -4, -5, -3, -4, -2, 0)$.

## DLinear: trend and remainder {h=b34e47a4}
DLinear splits the window into a smooth trend and a remainder, the decomposition used inside Autoformer in Chapter 8. The trend is a centred moving average over $k = 25$ steps, with the window padded at both ends by repeating its first and last values so that the trend has the same length as the window:

$$ \mathbf{t}_c = \mathrm{MA}_k\left(\mathbf{x}_c\right), \qquad \mathbf{s}_c = \mathbf{x}_c - \mathbf{t}_c, \qquad \hat{\mathbf{y}}_c = W_s \mathbf{s}_c + W_t \mathbf{t}_c + \mathbf{b}_s + \mathbf{b}_t. $$ {#eq:dlinear}

Each part has its own $H \times L$ weight matrix, so DLinear has twice the parameters of Linear, 64,704 for $L = 336$ and $H = 96$.

The motivation of @ZengEtAl2023 was interpretability and the handling of trends: the trend part can carry the level and slope of the window, the remainder part the periodic pattern. The decomposition does not add expressive power, as Section 3 shows, but it changes the parametrisation in which Adam searches, and with it the solution that training reaches.

## Worked example: a DLinear decomposition by hand {h=51556d28}
The example uses a window of seven values, $\mathbf{x} = (2, 4, 3, 5, 4, 6, 8)$, and a moving average of $k = 3$ steps. Padding repeats the first value once at the start and the last value once at the end, so the first trend value is the mean of $(2, 2, 4)$, which is 2.67, and the last is the mean of $(6, 8, 8)$, which is 7.33. The full trend is $(2.67, 3.00, 4.00, 4.00, 5.00, 6.00, 7.33)$.

The remainder is what the trend leaves: $(-0.67, 1.00, -1.00, 1.00, -1.00, 0.00, 0.67)$. It alternates in sign in the middle of the window, the pattern of a cycle of two steps, while the trend rises steadily. The last remainder value is positive because the window ends on a rise that the centred average, padded with a repeated end value, only partly follows. With $k = 25$ on hourly data the same mechanism separates the daily cycle from the slower movement of the level.

## The decomposition of one ETTh1 window {h=6ba6a50f}
The chart applies the decomposition to a real window of the oil temperature of ETTh1 with the published settings, $L = 336$ hours and $k = 25$, at the forecast origin of 21 December 2017. The left panel shows the standardised window, its moving-average trend and the remainder; the right panel shows the forecast of the trained DLinear for the next 96 hours, the observed values, and the two parts of the forecast, $W_t \mathbf{t}$ and $W_s \mathbf{s}$, separately.

The trend follows the slow movements of the level over the two weeks of the window; the remainder oscillates around zero with the daily cycle and a few sharp moves. In the forecast the trend part carries the level, close to that of the last days of the window, while the remainder part adds a small periodic correction.

## Interpretation of the decomposition {h=45991ef1}
Over the 336 hours of the window the trend moves within a range of 0.57 training standard deviations, and the remainder has a standard deviation of 0.10. The decomposition thus separates a component that changes the level by more than half a standard deviation from one whose daily swings are an order of magnitude smaller. The trend part of the forecast sits at the level of the window, near $-1.3$ standard deviations, which is the level of the cold test months rather than the training mean.

The forecast misses the peaks of the following days, and its mean absolute error on this window is 0.12 standard deviations. One window illustrates the mechanism but says nothing about accuracy, which the next frames measure on all test windows.

## Replication: the published settings {h=64fedea4}
The settings are those of @ZengEtAl2023 and of the scripts in their repository. The look-back is $L = 336$ for every model and horizon, and the weights are shared by the channels. Training uses batches of 32 windows, the Adam optimiser and the MSE loss, for at most 10 epochs with early stopping after three epochs without improvement of the validation loss. The learning rate is halved after every epoch from the second one on, and it is set per data set and horizon: 0.005 on ETTh1 at every horizon, 0.001 on ETTm2 for $H = 96$ and 192, and 0.01 for $H = 336$ and 720.

The data, splits and test windows are those of Chapters 7 and 8. The paper reports one run with seed 2021 per cell; the replication trains five seeds, 2021 to 2025, for every model, data set and horizon, and reports their mean and range. The linear models train in seconds on a CPU, so the extra seeds cost little.

## Linear, NLinear and DLinear on ETTh1 {h=ac4b3407}
The table sets the mean test MSE of the five seeds next to Table 2 for each model and horizon on ETTh1. At $H = 96$ all three replications lie within 0.008 of the published values. NLinear stays close at every horizon: 0.436 against 0.440 at 720 hours. DLinear lies above the table from 192 hours on, by 2% to 6%. Linear lies above the table at 96 and 192 hours and below it at 336 and 720 hours.

The seed ranges explain the drift. DLinear at 720 hours gives test MSEs from 0.474 to 0.564 over the five seeds, a range of 0.09, while NLinear stays between 0.436 and 0.439. The published DLinear value of 0.472 lies just below the best seed. For Linear the situation is reversed at 720 hours: Table 2 reports 0.624, while the five seeds range from 0.475 to 0.538 with a mean of 0.506, so the published run lies far above the replicated range.

## Linear, NLinear and DLinear on ETTm2 {h=2bc58bd7}
On ETTm2 the replication is closer overall. The mean absolute gap between the replicated means and Table 2 is 1.0% for Linear, 0.3% for NLinear and 2.9% for DLinear, averaged over the four horizons. NLinear reproduces the table to the third decimal at every horizon, for example 0.369 against 0.368 at 720 quarter-hours.

DLinear is again the model that depends most on the seed: at 336 quarter-hours the five seeds range from 0.286 to 0.308 around the published 0.281. The authors use a learning rate of 0.01 at the two long horizons of ETTm2, ten times the rate at the short horizons, and large steps make the end point of a ten-epoch run sensitive to the order of the mini-batches.

## Interpretation of the replication {h=f16f5020}
NLinear is reproduced closely and is stable: its seed ranges are a few thousandths, and its replicated means match Table 2 in every cell to within about 0.01. Linear and DLinear are reproduced at short horizons, but at long horizons their test errors depend on the seed by amounts of 0.02 to 0.09. Over the 24 cells of the three models and the two data sets, the published value lies inside the replicated seed range in 16.

The two unstable models are exactly the two that map raw levels. NLinear's subtraction of the last value removes the dependence of the forecast on the level that the training split builds into the weights, and with it most of the variation between runs. The single published run of Linear on ETTh1 at 720 hours, 0.624 against a replicated mean of 0.506, shows how far one run with a large learning rate can land from the centre of the distribution.

## The weights of DLinear {h=2e115f80}
The heat maps show the two learned weight matrices of DLinear on ETTh1 for $L = 336$ and $H = 96$, from the run with seed 2021. Each row is one forecast step $h$, each column one input step, counted in hours before the forecast origin; red cells are positive weights and blue cells negative ones. Reading a row from left to right shows how the forecast of step $h$ combines the past 336 hours.

The remainder weights $W_s$ form diagonal stripes, while the trend weights $W_t$ look noisy except for a band of positive weights at the most recent hours. The two matrices are read separately on the next frame.

## Interpretation of the weights {h=f2f2d6cb}
The stripes of $W_s$ run parallel to the diagonal at distances of 24 hours: the forecast for step $h$ puts weight on the inputs at the same hour of the day one, two, three and more days back. The weight of the same hour one day back is 0.043, more than three times the mean absolute weight of 0.012. This is a learned seasonal profile, the pattern that a seasonal autoregression would impose by construction.

The trend weights concentrate near the origin. The rows of $W_t$ sum on average to 0.91, close to one, so the trend part of the forecast is approximately a weighted mean of the recent trend values, a level that the forecast carries forward. The rows of $W_s$ sum to $-0.46$ on average, a small correction around that level. These are the visualisations of Figure 5 of @ZengEtAl2023, reproduced on ETTh1.

## Question for the room {h=2757b9c9}
DLinear and Linear receive the same window, use the same loss and are trained with the same optimiser and schedule. Yet the replications give them different test errors, with different seed ranges. Is there a forecast that DLinear can produce and Linear cannot, and if not, where does the difference come from?

## Answer {h=2652b2c6}
There is no such forecast. The moving average is a linear operation, $\mathbf{t} = M \mathbf{x}$ with a fixed $L \times L$ matrix $M$, so DLinear computes $W_s (I - M)\mathbf{x} + W_t M \mathbf{x} = \left(W_s + (W_t - W_s) M\right)\mathbf{x}$, a single $H \times L$ matrix applied to the window. Every forecast of DLinear is a forecast of Linear with that matrix.

The difference lies in the optimisation. The two models are two parametrisations of the same set of functions, and Adam with a few epochs, a decaying learning rate and early stopping follows a different path in each. The end point depends on the parametrisation, the seed and the stopping rule, and so does the test error. The next section removes the optimisation altogether.

## Recap: LTSF-Linear {h=21b38472}
Linear, NLinear and DLinear are maps from the $L$ values of a window to its $H$ forecasts, shared by all channels. NLinear anchors the forecast at the last value; DLinear splits the window into a moving-average trend and a remainder. With five seeds per cell, NLinear reproduces Table 2 of @ZengEtAl2023 closely and hardly depends on the seed, while Linear and DLinear spread widely at long horizons. The learned weights of DLinear contain a daily seasonal profile and a level.

# Least squares and the linear family
All three models of the previous section are affine maps of the window, trained by minimising a squared loss. A squared loss of an affine map is a least-squares problem, and least-squares problems have closed-form solutions. This section, following @TonerDarlow2024, writes the solution down, computes it on the benchmark and compares it with the trained models.

## Least squares against the trained linear models {h=afbbc845}
The chart compares two closed-form solutions with the three trained models on both data sets. The diamonds are least squares: OLS fits the affine map on the raw windows, and OLS-N fits it on windows from which the last value has been subtracted, with the last value added back to the forecast. The circles are the means over seeds of Linear, NLinear and DLinear from Section 2.

OLS-N lies at or below the best trained model in every cell. Plain OLS behaves like the trained Linear on ETTh1 but falls behind at the long horizons of ETTm2, where the curves of the models that remove the level separate from those that do not.

## The linear models as one function class {h=80b0a7b1}
NLinear subtracts $x_L \mathbf{1}_L$ from the window and adds $x_L \mathbf{1}_H$ to the output. With $\mathbf{e}_L$ the unit vector that picks the last element of the window, $x_L = \mathbf{e}_L^\top \mathbf{x}$, and

$$ W\left(\mathbf{x} - x_L \mathbf{1}_L\right) + \mathbf{b} + x_L \mathbf{1}_H = \left(W + (\mathbf{1}_H - W \mathbf{1}_L)\, \mathbf{e}_L^\top\right) \mathbf{x} + \mathbf{b}, $$ {#eq:nlin_affine}

an affine map of the window with the matrix in brackets. For DLinear, with $M$ the matrix of the padded moving average,

$$ W_s (I - M) \mathbf{x} + W_t M \mathbf{x} + \mathbf{b} = \left(W_s + (W_t - W_s) M\right) \mathbf{x} + \mathbf{b}. $$ {#eq:dlin_affine}

Both are of the form $\mathbf{x} \mapsto A \mathbf{x} + \mathbf{b}$, the form of Linear.

@TonerDarlow2024 make the argument in general: Linear, NLinear, DLinear and several of their variants span the same set of affine maps, and the training loss, a squared error of an affine function of the parameters $(A, \mathbf{b})$, is convex with a single global minimum (unique when the windows span the input space). What differs between the published variants is only how close gradient training gets to that minimum and from which direction.

## Least squares in closed form {h=9d58065a}
Stack every training window of every channel as a row, with a column of ones for the intercept, into the design matrix $\tilde X \in \mathbb{R}^{n \times (L+1)}$, and the corresponding targets into $Y \in \mathbb{R}^{n \times H}$. Pooling the channels in one regression is what shared weights mean: $n$ is the number of training windows times $C$. The coefficients that minimise the training MSE over all affine maps solve the normal equations,

$$ \left[\hat{A}, \hat{\mathbf{b}}\right]^\top = \left(\tilde{X}^\top \tilde{X}\right)^{-1} \tilde{X}^\top Y. $$ {#eq:normal}

The cost is one $(L+1) \times (L+1)$ system per horizon, a few seconds on a CPU for all horizons of the benchmark; the matrix $\tilde X^\top \tilde X$ can be accumulated channel by channel without forming $\tilde X$.

OLS-N is the same computation on transformed data: every window has its last value subtracted, $\mathbf{x} - x_L \mathbf{1}_L$, and so has its target, $\mathbf{y} - x_L \mathbf{1}_H$. It is the closed-form counterpart of NLinear. Neither estimator has a seed, a learning rate or a number of epochs; the training optimum is computed rather than approached.

## Least squares and the trained models {h=0bcb679a}
The table lists the test MSE of the two closed-form solutions and of the three trained models for every data set and horizon. On ETTh1, OLS gives 0.370, 0.404, 0.433 and 0.471 at the four horizons, below the trained Linear and DLinear in every cell. OLS-N gives 0.370, 0.403, 0.428 and 0.434, the lowest value in each row, tied with OLS at 96 hours.

On ETTm2 the picture separates the two closed forms. OLS-N gives 0.165, 0.220, 0.273 and 0.367, again at or below the best trained model. Plain OLS gives 0.172, 0.241, 0.319 and 0.458, which at 720 quarter-hours is worse than every trained model.

## Interpretation of least squares {h=4d7fca38}
OLS-N matches or beats every trained linear model: at 720 hours on ETTh1 it reaches 0.434 against 0.436 for NLinear and 0.498 for DLinear, and at 720 quarter-hours on ETTm2 0.367 against 0.369 for NLinear. Since OLS-N is the exact training optimum of the NLinear class, the small advantage over NLinear shows how close Adam gets, and the larger advantage over DLinear how far the DLinear parametrisation stops short of the optimum of its own class.

Plain OLS fails where the level shift is large. Its intercept and weights are fitted on training windows at the training level, and on ETTm2 at 720 quarter-hours its test MSE of 0.458 is 25% above that of OLS-N. Removing the last value repairs it, which shows that the decisive ingredient on this benchmark is normalisation, not the estimator or the architecture. The strongest linear baseline on ETT thus needs no training, no seed and no tuning, and it serves as the reference of the comparison in Section 8.

## Recap: least squares {h=5d43e198}
Linear, NLinear and DLinear are one class of affine maps with a convex training loss. Least squares computes its optimum directly, and OLS-N, the closed form of NLinear, matches or beats every trained linear model on ETT without a seed. Removing the level of the window matters more than any of the architectural differences between the three models, which leads to the general form of this idea, normalisation inside each window.

# Normalisation: RevIN and distribution shift
NLinear removes one number from each window, its last value. Reversible instance normalisation removes two, the mean and the standard deviation of the window, and restores them at the output. This section defines the method of @KimEtAl2022, relates it to the normalisations used by the other models of the chapter and measures its effect on the linear model.

## Normalisation of the window {h=f801be3c}
The chart compares three linear models that differ only in how the window is normalised: Linear with no normalisation, NLinear with the last value removed, and RLinear, the Linear model placed between the normalising and the denormalising step of RevIN. All three use $L = 336$ and the training settings of Section 2, and each point is the mean of five seeds.

At short horizons the three lines nearly coincide. At long horizons Linear separates upwards, while NLinear and RLinear stay together, on both data sets.

## Reversible instance normalisation (RevIN) {h=03e968a5}
RevIN normalises the window of each channel with its own mean and standard deviation, then applies a learned affine map per channel:

$$ \tilde x_{c,i} = \gamma_c \frac{x_{c,i} - \mu_c}{\sqrt{\sigma_c^2 + \varepsilon}} + \beta_c, \qquad \mu_c = \frac{1}{L} \sum_{i=1}^{L} x_{c,i}, \quad \sigma_c^2 = \frac{1}{L} \sum_{i=1}^{L} \left(x_{c,i} - \mu_c\right)^2. $$ {#eq:revin}

The network forecasts in these units, and the output is mapped back with the same moments and parameters, $\hat y_{c,h} = \mu_c + \sqrt{\sigma_c^2 + \varepsilon}\, (\tilde y_{c,h} - \beta_c)/\gamma_c$, with $\varepsilon = 10^{-5}$ for numerical stability.

The network in between therefore always sees windows with mean zero and unit variance (up to $\gamma_c$ and $\beta_c$), whatever the level and scale of the window. A model that has learned the shape of the dynamics in training can apply it unchanged to a window at a new level. @KimEtAl2022 introduced the method for distribution shift in time series, and it has since become a standard first and last layer of forecasting networks.

## Comparison of window normalisations {h=70091560}
The three normalisations used in this chapter differ in what they remove. NLinear removes the location only, measured by the last value. RevIN removes location and scale, measured by the window mean and standard deviation, and adds a learned affine map; PatchTST of Chapter 8 and TSMixer use it. The series stationarisation of @LiuEtAl2022 is RevIN without the learned affine map; TimesNet and iTransformer use it.

What they share is equivariance to the level. If the whole window is shifted by a constant $a$, the forecast is shifted by $a$; RevIN and stationarisation are also equivariant to a positive rescaling of the window. A model with any of these normalisations cannot carry the training level into its forecasts, which is the failure of plain OLS and Linear on the ETT test months.

## Interpretation of normalisation {h=7ce752e0}
At long horizons normalisation lowers the error of the linear model substantially. On ETTh1 at 720 hours RLinear has a test MSE 10.6% below that of Linear, and on ETTm2 at 720 quarter-hours 9.0% below; at 336 quarter-hours on ETTm2 the reduction is 14.0%. At $H = 96$ the reductions are 2.3% on ETTh1 and 3.2% on ETTm2: a short horizon stays close to the window, and the level learned in training matters less.

NLinear and RLinear are close in every cell. Removing the level is the main part of the gain, and scaling by the window's standard deviation adds little on ETT. The shift between training and test on these data is a shift in level much more than in variability, so the location term does most of the work.

## Question for the room #2 {h=255de8b9}
The ETT test months are much colder than the training year, and RevIN improves the forecasts most on exactly these months. Does RevIN use information from the test period that a forecaster at the origin would not have? Is the improvement a form of leakage?

## Answer #2 {h=4c880e47}
RevIN uses the mean and standard deviation of the input window only, the $L$ values observed up to the forecast origin. A forecaster standing at the origin has these values, so the normalisation is legitimate and the improvement is not leakage: the model simply reads the level from the data it is given instead of from its training memory.

Leakage would arise if the moments came from anywhere after the origin: from the whole test split, from the target window $\mathbf{Y}_t$, or from a scaler fitted on the full series before splitting. The last case is a common error in practice, because a scaler fitted once on all data looks harmless but encodes the level of the test period into the training inputs.

## Recap: normalisation {h=d0405eaf}
RevIN normalises each window with its own moments and maps the forecast back with the same moments; NLinear is its location-only special case, and the stationarisation of TimesNet and iTransformer its version without learned parameters. On ETT most of the long-horizon gain of normalisation comes from removing the level. The next section turns to a deeper model that keeps a linear map along time at its core and adds capacity around it.

# TSMixer: mixing time and channels
The linear models map the window of each channel to its forecast with one matrix. TSMixer keeps that matrix as the core of a deeper network: it stacks linear maps along time, adds a small network that mixes the channels and normalises the window with RevIN. This section defines the model of @ChenEtAl2023, replicates it on the ETT protocol with three seeds and removes its normalisation to see what the mixer gains from RevIN.

## Linear models and mixer models {h=d5d63e71}
TSMixer was proposed by a team at Google Cloud AI Research and published in Transactions on Machine Learning Research [@ChenEtAl2023]. The paper starts from the result of @ZengEtAl2023. Its Section 3 argues that a linear map whose weights depend on the time step fits periodic and smooth patterns well, which explains the strength of the linear models on the long-horizon benchmark, and that such maps can be stacked, with nonlinear mixing across channels in between, to add capacity without losing that strength.

The design follows the MLP-Mixer of @TolstikhinEtAl2021, an image model built only from multilayer perceptrons that alternate between mixing across image patches and mixing across features. In TSMixer the patches become time steps and the features become channels.

## TSMixer: the block {h=83919373}
The input of a block is a matrix $X \in \mathbb{R}^{C \times L}$, one row per channel. Time mixing applies one linear map along time, shared by the channels, inside a residual connection:

$$ U = X + \operatorname{Drop}\!\left(\operatorname{ReLU}\!\left(\operatorname{BN}(X)\, A^\top + \mathbf{1}_C \mathbf{a}^\top\right)\right), \qquad A \in \mathbb{R}^{L \times L}, $$ {#eq:tsm-time}

where $\operatorname{BN}$ is batch normalisation of every cell of the $C \times L$ matrix, $\mathbf{a} \in \mathbb{R}^{L}$ a bias, $\mathbf{1}_C$ a vector of ones and $\operatorname{Drop}$ dropout. Feature mixing then applies a two-layer perceptron across the channels at every time step:

$$ Z = U + \operatorname{Drop}\!\left(W_2\, \operatorname{Drop}\!\left(\operatorname{ReLU}\!\left(W_1 \operatorname{BN}(U) + \mathbf{b}_1 \mathbf{1}_L^\top\right)\right) + \mathbf{b}_2 \mathbf{1}_L^\top\right), $$ {#eq:tsm-feat}

with $W_1 \in \mathbb{R}^{F \times C}$, $W_2 \in \mathbb{R}^{C \times F}$, biases $\mathbf{b}_1 \in \mathbb{R}^F$ and $\mathbf{b}_2 \in \mathbb{R}^C$, and a hidden size $F$. After $N_b$ blocks, a temporal projection $\hat Y = Z P^\top + \mathbf{1}_C \mathbf{p}^\top$ with $P \in \mathbb{R}^{H \times L}$ maps the $L$ steps to the $H$ steps of the horizon. RevIN normalises the input before the first block and restores the moments after the projection.

## Roles of time mixing and feature mixing {h=70bad74c}
Time mixing is the linear map of Section 2, applied inside a residual block. With a single block and no feature mixing, TSMixer reduces to a linear map between RevIN steps, close to RLinear of Section 4. Feature mixing is the only place where the channels interact. Chapter 8 found that channel mixing hurt PatchTST on ETTh1, so this is the component whose value the replication has to show.

The size of the model is set by the look-back. With $L = 512$, each time-mixing matrix has $512^2$ weights, and these matrices dominate the count: TSMixer for ETTh1 at $H = 96$, with six blocks and $F = 512$, has 1,757,336 weights, against 32,352 for Linear at $L = 336$.

## Replication: TSMixer, the published settings {h=42ffc392}
The settings are those of Section 5 and Table 8 of @ChenEtAl2023: look-back $L = 512$, RevIN, batch normalisation and ReLU activations, the Adam optimiser on the MSE with batches of 32, at most 100 epochs and early stopping after five epochs without improvement of the validation loss. The number of blocks, the hidden size, the dropout rate and the learning rate are tuned per data set and horizon in Table 8: on ETTh1 learning rates from $10^{-4}$ to $10^{-3}$, two to six blocks and a dropout of 0.9; on ETTm2 one to eight blocks, a hidden size of 256 or 512 and a dropout of 0.9 or 0.1.

The paper and the code disagree in one cell. For ETTm2 at $H = 96$ the authors' tuned script uses two blocks and a hidden size of 64, while Table 8 gives eight blocks and a hidden size of 256. The replication follows the table, the specification that the paper reports. Each cell is trained with three seeds, 2021 to 2023, on the splits and test windows of Chapters 7 and 8.

## TSMixer on ETTh1 and ETTm2: replicated and published {h=797c0c1b}
The chart plots the mean test MSE of the three seeds with their range against Table 3 of @ChenEtAl2023, and adds DLinear of Section 2 for reference. On ETTh1 the replicated curve lies on the published one at every horizon. On ETTm2 the two agree at short horizons and separate at 336 and 720 quarter-hours, where the replication lies above the table.

## TSMixer: table of scores {h=4147f4c2}
On ETTh1 the replicated MSE differs from Table 3 by at most 1.1% in each cell, above it at 96 and 336 hours and below it at 192 and 720 hours, with a mean relative gap of $-0.1\%$. On ETTm2 the gap is 2% to 3% at the short horizons and 5% to 6% at the long ones, with a mean of $+3.9\%$; the mean absolute errors follow the same pattern.

Training is cheap for a deep model but far from the seconds of the linear ones. On ETTh1 at $H = 96$ the model with 1,757,336 weights trains for 67.7 epochs on average over the seeds and takes 3.9 minutes.

## Interpretation of the TSMixer replication {h=eef73ef0}
TSMixer is reproduced closely: 0.364 against 0.361 on ETTh1 at 96 hours, and the largest gap, 0.445 against 0.420 on ETTm2 at 720 quarter-hours, remains within six per cent. Its seed ranges are small, from 0.362 to 0.365 on ETTh1 at 96 hours, because RevIN and early stopping on a long run leave little room for the end point to wander.

Against the linear baselines the picture is less favourable. At the longest horizon the least-squares map of Section 3 with the last value removed is ahead on both data sets: 0.434 against 0.458 on ETTh1 and 0.367 against 0.445 on ETTm2. The case study of Section 8 tests these gaps.

## TSMixer without RevIN {h=7a2fda73}
The table repeats the training of TSMixer with the same settings and seed 2021 but without RevIN. The paper reports TSMixer with RevIN only, so this is an ablation of the replication, not of a published row. Without normalisation the test MSE rises in every cell: on ETTh1 from 0.458 to 0.850 at 720 hours, and on ETTm2 from 0.445 to 3.622 at 720 quarter-hours.

The mixer without normalisation fails for the reason plain least squares failed in Section 3. The ETT test months lie far below the training level, and a network that maps raw levels carries the training level into its forecasts. The nonlinear layers do not remove the problem; at the longest horizon of ETTm2 they make it worse than the linear map.

## Recap: TSMixer {h=bff7d849}
TSMixer stacks the linear map along time in residual blocks and adds feature mixing, the only interaction between channels, with RevIN around the network. Trained with the settings of Table 8 and three seeds, it reproduces Table 3 of @ChenEtAl2023 to within about one per cent on ETTh1 and six per cent on ETTm2, with small seed ranges. Without RevIN it fails at long horizons, as the unnormalised linear map does.

# TimesNet: periods and 2D variation
TimesNet of @WuEtAl2023 approaches the long horizon from the periodicity of the series rather than from a linear map. It finds the dominant periods of a sequence with the Fourier transform, folds the sequence into a two-dimensional table at each period, and applies image-style convolutions that see variation within a cycle and across cycles at once. This section works through the folding on a real window, specifies the block, replicates Table 13 of the paper and examines a property of its period selection.

## Periods of a window and the 2D fold {h=5806cdaa}
The left panel shows the amplitude spectrum of a 96-hour window of ETTh1, from 19 to 22 November 2017, averaged over the seven channels; the five largest amplitudes, the frequencies that TimesNet would select with $k = 5$, are marked in red. The right panel takes the oil temperature of the same window and folds it at the first period, 24 hours, into a table with one row per day and one column per hour.

In the folded table a column holds the same hour on consecutive days and a row holds the hours of one day. A daily pattern appears as a vertical structure, a trend across days as a change from row to row. A two-dimensional convolution over this table therefore combines information from neighbouring hours and from the same hour on neighbouring days in one operation.

## Periods from the Fourier transform {h=3f6d852d}
For an embedded sequence $\mathbf{X}_{1D} \in \mathbb{R}^{T \times d}$, TimesNet computes the amplitude of each frequency, averaged over the $d$ features, and keeps the $k$ largest,

$$ \mathbf{A} = \mathrm{Avg}\left(\left|\mathrm{FFT}(\mathbf{X}_{1D})\right|\right), \qquad \{f_1, \dots, f_k\} = \underset{f \in \{1, \dots, \lfloor T/2 \rfloor\}}{\arg\mathrm{Topk}}\left(A_f\right), \qquad p_i = \left\lfloor \frac{T}{f_i} \right\rfloor. $$ {#eq:periods}

A frequency $f$ counts the number of complete cycles in the $T$ steps, so the period of a cycle is $T/f$ steps, rounded down; the zero frequency, the mean, is excluded. In the paper $k = 5$ periods are kept.

The selection is data-driven and adapts to each input: a window dominated by the daily cycle yields a period of 24 hours, a window with a strong half-day component a period of 12. The amplitudes also weight the contributions of the different periods in the output of the block, so a period with a large amplitude has a larger say in the forecast.

## Interpretation of the spectrum {h=1c348ff0}
The five largest amplitudes of the window are at frequencies 4, 8, 1, 12 and 2 cycles per 96 hours, which correspond to periods of 24, 12, 96, 8 and 48 hours. The daily cycle comes first, with an amplitude of 23.0, followed by its first harmonic, the half-day cycle, with 16.3. The other three are a cycle over the whole window and two further harmonics of the day.

The folded table at the first period has 4 rows, one per day, and 24 columns. Its columns show the inter-period variation, how the temperature at a given hour changes from day to day; its rows show the intra-period variation, the shape of the day. TimesNet's thesis is that these two kinds of variation are easier to model jointly in two dimensions than along one time axis.

## TimesNet: the block {h=d172e2ab}
A TimesBlock takes the sequence $\mathbf{X}_{1D}$ and processes it once for each selected period. For period $p_i$ with frequency $f_i$ it pads the sequence with zeros to a multiple of $p_i$, reshapes it into a table of $\lceil T / p_i \rceil$ rows and $p_i$ columns, applies an Inception block of two-dimensional convolutions, reshapes the result back to one dimension and truncates it to $T$ steps:

$$ \mathbf{X}^{i}_{2D} = \mathrm{Reshape}_{p_i, f_i}\left(\mathrm{Padding}(\mathbf{X}_{1D})\right), \qquad \hat{\mathbf{X}}^{i}_{1D} = \mathrm{Trunc}\left(\mathrm{Reshape}\left(\mathrm{Inception}(\mathbf{X}^{i}_{2D})\right)\right). $$ {#eq:timesblock}

The $k$ results are combined with softmax weights of their amplitudes and added to the input through a residual connection,

$$ \mathbf{X}^{l} = \sum_{i=1}^{k} \frac{\exp(A_{f_i})}{\sum_{j=1}^{k} \exp(A_{f_j})}\, \hat{\mathbf{X}}^{i}_{1D} + \mathbf{X}^{l-1}. $$ {#eq:timesagg}

The Inception block of @SzegedyEtAl2015 averages two-dimensional convolutions with square kernels of sizes 1, 3, 5, 7, 9 and 11, so the same layer sees short and long neighbourhoods within and across cycles. The weights of the convolutions are shared across the $k$ periods.

## TimesNet for forecasting {h=b8eebc5e}
For forecasting, each window is first stationarised (its mean and standard deviation removed, as in Section 4) and embedded into $d$ features from the values, the position and calendar marks. A linear map along time extends the embedded sequence from the $L$ input steps to $T = L + H$ steps, so the TimesBlocks operate on a sequence that already covers the horizon. With $L = 96$ and $H = 96$, $T = 192$, and the frequencies 1, 2, 3, 4 and 8 would give periods of 192, 96, 64, 48 and 24 steps; a period of 48 folds the sequence into 4 rows of 48 columns.

After two TimesBlocks, each followed by layer normalisation, a linear projection maps the $d$ features back to the $C$ channels, the last $H$ steps are kept, and the window moments are added back. The architecture is therefore a convolutional network over folded sequences inside the same normalisation that makes the linear models of Section 4 robust to the level shift.

## The group behind TimesNet {h=fbd5bae6}
TimesNet comes from the School of Software of Tsinghua University in Beijing, the group that also produced Autoformer, studied in Chapter 8, and iTransformer. The paper presents TimesNet as a general model for time-series analysis and evaluates it on five tasks, long- and short-horizon forecasting, imputation, classification and anomaly detection.

The group maintains the Time-Series-Library, an open code base with implementations and run scripts of many forecasters on the standard benchmarks. Many later papers take their baselines from it, which makes its scripts a de facto reference for the settings of the models it contains, including TimesNet itself.

## Replication: TimesNet, the published settings {h=d29deb8f}
Table 7 of @WuEtAl2023 gives the settings for long-horizon forecasting: a look-back of $L = 96$, $k = 5$ periods, two layers, an Inception block with six kernels, dropout of 0.1, the Adam optimiser with a learning rate of $10^{-4}$ halved after each epoch, MSE loss, batches of 32 and 10 training epochs. The width of the model is set by a rule, $d = \min\{\max\{2^{\lceil \log C \rceil}, 32\}, 512\}$, which gives $d = 32$ for the seven channels of ETT.

The run scripts of the Time-Series-Library differ from the table. They use $d = 16$ for ETTh1 and, for ETTm2, stop the training after a single epoch at the horizons of 192 and 720. The replication follows Table 7, with $d = 32$, up to 10 epochs and early stopping after three epochs without improvement on validation; the inner width of the convolutions, $d_{ff} = 32$, is taken from the scripts, since the table does not state it. One seed is trained per cell.

## TimesNet on ETTh1 and ETTm2: replicated and published {h=046b5861}
The chart shows the test MSE of TimesNet against the horizon, with Table 13 of @WuEtAl2023 dashed. The same table reports DLinear with the look-back of TimesNet, $L = 96$, and that column is drawn too, together with DLinear at its own look-back of $L = 336$ from Section 2.

On ETTm2 the replication lies on the published values at short horizons; on ETTh1 it lies above them throughout. The position of DLinear relative to TimesNet depends on which DLinear line one reads.

## TimesNet: table of scores {h=ea746791}
On ETTh1 the replicated test MSE is 0.414, 0.451, 0.513 and 0.549 at the four horizons, against 0.384, 0.436, 0.491 and 0.521 in Table 13: on average 5.2% above the table. On ETTm2 the replication gives 0.187, 0.255, 0.317 and 0.428 against 0.187, 0.249, 0.321 and 0.408, on average 1.5% above, and within 1.2% at 96 and 336 quarter-hours.

The model has about 1.2 million weights. With early stopping it trained for 4 to 10 epochs; on ETTm2 at $H = 720$ the five epochs took 24 minutes on a laptop graphics processor, compared with seconds for the linear models on a CPU.

## Interpretation of the TimesNet replication {h=ef74f3fb}
The replication is close to Table 13 on ETTm2 and somewhat above it on ETTh1, where the scripts use a narrower model than the table and a single run can differ from the published one by several percent. The comparison that matters for the debate is with the linear models. In Table 13, with DLinear run at $L = 96$, TimesNet is ahead on ETTm2 at 720 quarter-hours by a wide margin, 0.408 against 0.554.

With DLinear at the look-back of its own paper the order reverses: on ETTm2 at $H = 720$ TimesNet reaches 0.428 on the windows of this course and DLinear at $L = 336$ 0.407, the mean of five seeds. Whether TimesNet beats DLinear thus depends on the look-back given to the baseline, which Section 7 examines across all cells.

## Dependence of the forecast on the test batch {h=1a6e4ae8}
In the code of TimesNet, the amplitude vector $\mathbf{A}$ of @eq:periods is averaged over all windows of the mini-batch before the top $k$ frequencies are chosen. In principle the forecast of one window therefore depends on which other windows share its batch, and a test score can change with the test batch size. To measure the effect, every test window is forecast again with sequential test batches of one window and of 32 windows.

On ETT the effect is negligible: on ETTh1 at $H = 96$ the test MSE is 0.414 with both batch sizes, and over the eight cells the largest relative difference is 0.005%. The daily period and its harmonics dominate the spectrum of almost every window and every batch, so the selected set of periods rarely changes. The property remains a point of the protocol to check: on data whose windows have different dominant periods, the same code would give batch-dependent forecasts.

## Recap: TimesNet {h=1846e7f5}
TimesNet selects periods with the Fourier transform, folds the sequence into two-dimensional tables at those periods and applies Inception convolutions, inside per-window normalisation. Replicated with the settings of Table 7, it lies close to Table 13 on ETTm2 and a few percent above it on ETTh1. Its period selection is computed per batch, which on ETT changes the scores by a negligible amount. Its advantage over DLinear in the published table rests on running DLinear with a short window.

# Benchmark pathologies
The previous sections replicated each model with the protocol of its paper. This section holds the models fixed and varies the protocol, one choice at a time: the look-back window, the treatment of the last test batch, the data file and the random seed. Each of these choices is made, often implicitly, in every published table, and each moves the scores by amounts comparable to the gaps between published models.

## The look-back window {h=cc63d414}
The chart shows the test MSE of DLinear and NLinear as a function of the look-back $L$, from 24 to 720 steps, at a short horizon ($H = 96$) and the longest one ($H = 720$), on both data sets. Each point is one training run with seed 2021 and the settings of Section 2; only the window changes.

On ETTh1 the curves fall from $L = 24$ to $L = 336$ and are flat or slightly rising beyond. On ETTm2 they fall over the whole range at $H = 96$, and NLinear keeps improving up to $L = 720$ at $H = 720$. One point stands out: DLinear on ETTm2 at $H = 720$ with $L = 192$, where the single run ends far above its neighbours, an instance of the instability of DLinear at the large learning rate of that horizon.

## Interpretation of the look-back study {h=d75929b1}
A longer window helps the linear models substantially. On ETTm2 at $H = 720$ the test MSE of DLinear falls from 0.454 with $L = 96$ to 0.411 with $L = 336$; on ETTh1 at $H = 720$ that of NLinear falls from 0.470 to 0.439. A window of 24 quarter-hours, six hours of data, gives DLinear a test MSE of 0.512 on ETTm2 at $H = 720$.

This is the observation of Figure 4 of @ZengEtAl2023: the linear models improve as the look-back grows, while the Transformers of 2021 did not, which the authors read as a failure of those Transformers to extract information from long windows. For the benchmark the consequence is practical. A linear model needs a window that covers several cycles of the series, and a comparison that runs it with a short window compares windows as much as models.

## Look-back window of the baseline {h=a45f4c4b}
The table compares two ways of running DLinear with TimesNet, one seed each. Table 13 of @WuEtAl2023 runs every model, DLinear included, with the look-back of TimesNet, $L = 96$; Table 2 of @ZengEtAl2023 runs DLinear with $L = 336$. The replication trains DLinear with both windows on the ETT protocol and sets the results next to the two published columns and to the replicated TimesNet.

With $L = 96$ TimesNet is ahead of DLinear in six of the eight cells: on ETTm2 at $H = 720$, 0.428 against 0.454. With $L = 336$ DLinear is ahead in all eight, so the order reverses in six cells: on ETTm2 at $H = 720$ DLinear reaches 0.411. A ranking of TimesNet against DLinear therefore depends on the window given to the baseline more than on either model.

## Mechanism of the drop-last bug {h=f154cc7a}
A data loader that serves the test windows in order in batches of $B$ has $\lfloor N/B \rfloor$ full batches and, unless $B$ divides $N$, one incomplete batch at the end. With the option `drop_last=True` of PyTorch, that last batch is discarded, so only

$$ N_B = B \left\lfloor N / B \right\rfloor $$ {#eq:nb}

windows are scored, and the $N \bmod B$ windows at the end of the test split never enter the reported MSE. The option is useful in training, where a small last batch gives a noisy gradient; in testing it silently changes the test set.

The dropped windows are not a random subset. They are the last in time, so the change in the score depends on how forecastable the end of the test period is. On ETTh1 at $H = 336$ there are 2,545 test windows: a batch of 32 drops 17 of them, a batch of 128 drops 113, and a batch of 512 drops 497, which is 19.5% of the test set.

## Discovery of the drop-last bug {h=6e05c7c3}
@QiuEtAl2024, in the TFB benchmark published in the Proceedings of the VLDB Endowment, documented the dropped last batch in the test phase of several widely used forecasting codes. Their Table 2 scores PatchTST, DLinear and FEDformer on ETTh2 with $L = 512$ and $H = 336$ for test batch sizes from 1 to 512. The test MSE of PatchTST falls from 0.4203 with a batch of one to 0.3483 with a batch of 512, and that of DLinear from 0.4874 to 0.4251: the same forecasts, scored on fewer windows, show a test MSE 13% to 17% lower.

The LTSF-Linear repository of @ZengEtAl2023 used `drop_last=True` in its test loader until a change of 15 March 2023 [@TheLTSFLinearRepository2023]; the scores of its Table 2 were computed before. All scores in this course are computed on every test window, with forecasts that do not depend on the batch, which is the only setting in which models with different batch sizes can be compared.

## Test scores with the last batch dropped {h=c1685ec2}
The left panel scores the test forecasts of six models on ETTh1 at $H = 336$ again, each time dropping the last incomplete batch for a batch size $B$ from 32 to 512; the short marks give the score on every window. The forecasts themselves do not change, only the set of windows that enters the mean. The right panel plots Table 2 of @QiuEtAl2024 for three models on ETTh2, where the same effect was first documented.

All curves fall as the batch grows. On ETTh1 the test MSE of DLinear goes from 0.487 on every window to 0.448 with $B = 512$, that of NLinear from 0.429 to 0.386 and that of PatchTST from 0.443 to 0.397.

## Interpretation of the drop-last study {h=0666329a}
With the batch of 32 used by most codes the effect is small on ETTh1: the test MSE of DLinear is 0.487 on every window and 0.487 with $B = 32$, and over all models and cells the largest change at $B = 32$ is 0.4%. With large batches the effect is of the size of the gaps between published models. The dropped windows are the last of the test split, which ends in February 2018, and they are harder to forecast than the average window, so dropping them lowers every score.

The decrease is not the same for every model, so rankings can change. Over all cells and pairs of the six models, 4 of 168 pairs change order between scoring every window and $B = 512$. A fair table scores every model on every test window, with `drop_last=False` and forecasts that do not depend on the batch.

## The Weather benchmark at its source {h=61c64b54}
The Weather data set of the benchmark is the 2020 record of the weather station on the roof of the Max Planck Institute for Biogeochemistry in Jena: 21 variables, among them air pressure, temperature, humidity, wind, radiation, rain and carbon dioxide, every 10 minutes. The institute publishes the records in half-year files under a CC BY 4.0 licence. The two files of 2020 together contain 52,696 records, exactly the number of rows of the benchmark file, from 1 January 2020 00:10 to 1 January 2021 00:00.

The station archive codes missing measurements as $-9999$. In 2020 there are 81 such codes: one in wind speed, 30 in the maximum of photosynthetically active radiation (PAR) and 50 in CO$_2$, and all of them fall in the first 70% of the rows, the training split of the benchmark. The benchmark file keeps them. The Repeat score of Table 2 of @ZengEtAl2023 on Weather is reproduced only with the codes kept: 0.259 at $H = 96$, against 0.326 with the codes replaced by linear interpolation.

## Sentinel codes in the Weather benchmark {h=2006bf1c}
The left panel shows the CO$_2$ record of 2020 with the codes replaced by linear interpolation; the markers at the lower edge give the times of the 50 records coded $-9999$ in the published file. The right panel compares the test MSE of DLinear (one seed) and of the least-squares map with $L = 336$ on the benchmark file, with the codes kept, and on the same file with the codes interpolated, with the 70/10/20 splits of the benchmark; the squares are Table 2 of @ZengEtAl2023.

DLinear and least squares give almost the same scores on each version. The version with the codes lies below the interpolated one at every horizon, and it is the version that matches the published values.

## Interpretation of the Weather data {h=8dd325be}
The codes enter the training moments of the standardisation. With them, the training standard deviation of CO$_2$ is 384.0 ppm; without them it is 18.3 ppm, 21 times smaller. Every CO$_2$ error is divided by the inflated deviation, so its squared standardised error shrinks by a factor of about 440, and the same happens to wind speed and maximum PAR. The average over the 21 variables falls accordingly: DLinear at $H = 96$ scores 0.174 with the codes and 0.220 with the codes interpolated, and the published value, 0.176, matches the version with the codes.

The benchmark scores on Weather are therefore not scores of the cleaned series. Comparisons between models on the same file remain internally consistent, since every model faces the same standardisation, but the level of the scores, and any comparison with work that cleaned the data, depend on the file.

## Seed variation and differences between models {h=8fa583c7}
The chart shows one dot per seed for NLinear and DLinear (five seeds) and TSMixer (three seeds) at every horizon of both data sets, on the protocol of the course. The dots of NLinear and TSMixer form tight clusters; those of DLinear spread vertically, most at the long horizons of ETTh1.

## Interpretation of the seeds {h=129877d4}
DLinear spreads and NLinear does not: on ETTh1 at $H = 720$ the five DLinear seeds span 0.090, those of NLinear 0.003; on ETTm2 at $H = 336$ the DLinear range is 0.022. TSMixer, with RevIN and long early-stopped runs, stays within about 0.01.

Many published tables separate models by about 0.01 in test MSE on one run per cell. The seed spread of a single model can exceed that, so a table of single runs cannot rank such models. The practice that follows is to report the mean and range over several seeds and to test the differences on the window losses.

## A reproducibility checklist for the benchmark {h=14742aec}
The pathologies of this section translate into a short list of what a long-horizon result needs to state. For the data: the source file and its version, how missing values are coded and treated, and the splits as row indices, with the normalisation moments computed on the training split only. For the protocol: the look-back of every model in the table, stated in the table itself, and a test loader that scores every window, with forecasts that do not depend on which other windows share their batch.

For the estimation: several seeds, the rule used to choose settings, and every difference between the settings in the paper and those in the released code. For the comparison: the naive forecasts and a closed-form linear baseline on exactly the same windows, and a test of every reported gap that accounts for the overlap of the windows, such as the Diebold–Mariano test with a HAC variance. A table that meets these conditions can be read as evidence about models; one that does not mixes models with protocol.

## Question for the room #3 {h=db80dbcc}
A new paper reports that its model beats DLinear on ETTh1 by 0.005 in test MSE at every horizon, with one run per cell and the scores of DLinear copied from Table 2 of @ZengEtAl2023. Before believing the claim, which three things would you check first?

## Answer #3 {h=6f67fd67}
The first check is the look-back of both models: a new model run with a long window against a baseline run with a short one, or the reverse, compares windows. The second is the spread over seeds: DLinear on ETTh1 varies by up to 0.09 between seeds in this chapter, far more than 0.005, so one run of each model cannot separate them. The third is the test loader: both models must be scored on every test window, the same windows, and copied scores computed with a different loader do not qualify.

Only then does a test make sense. The Diebold–Mariano test on the window losses, with a HAC variance of $H - 1$ lags for the overlapping windows, decides whether the gap is separated from noise. The baseline for that test should be the strongest cheap model, here the least-squares map with the last value removed, not the weakest published one.

## Recap: the pathologies {h=099d086c}
The look-back given to a baseline can decide a ranking; dropping the last test batch and forecasts that depend on their batch change the score without changing the model; the Weather benchmark file carries sentinel codes that shrink the standardised errors of three variables; and the seed of a single run moves the score of DLinear by more than the gaps between many published models. The next section applies the protocol of the course, with all of these choices fixed, to every forecaster of Chapters 7 to 9.

# Case study: joint comparison of the models of Chapters 7 to 9
Chapters 7, 8 and 9 trained their forecasters on the same splits, with the same standardisation and the same test windows. This section puts all of them in one table, adds the least-squares map with the last value removed as the reference, and tests every gap with the Diebold–Mariano test on the window losses.

## All models on the ETT benchmark {h=3180d4db}
The chart plots the test MSE against the horizon for eleven forecasters on ETTh1 and ETTm2: the least-squares map with the last value removed (OLS-N), NLinear, DLinear, TSMixer and TimesNet of this chapter as solid lines, and the models of Chapters 7 and 8 as dashed lines. Each model uses the look-back of its paper. On ETTh1 most curves lie in a narrow band, with TimesNet and iTransformer above it at the long horizons; on ETTm2 the band is narrower still up to 336 quarter-hours and widens at 720.

## The comparison on ETTh1 {h=df6fe327}
The table gives the test MSE of every model on ETTh1, with its look-back in brackets, and Repeat as the naive reference. TSMixer has the lowest error at 96, 192 and 336 hours, and OLS-N at 720 hours. The first four rows, all linear in the window except for TSMixer, are within 0.03 of each other up to 336 hours. Repeat, at 1.29 to 1.34, is far behind every trained model.

## The comparison on ETTm2 {h=9eacb8f1}
On ETTm2 TiDE of Chapter 7 has the lowest test MSE at every horizon, from 0.162 at 96 quarter-hours to 0.352 at 720. OLS-N, NLinear and PatchTST follow closely: at $H = 720$ PatchTST scores 0.365 and OLS-N 0.367. Autoformer is the weakest trained model at the shortest horizon, 0.241 at 96 quarter-hours, and N-HiTS at the longest, 0.468 at 720; Repeat is again far behind.

## Interpretation of the two tables {h=f48bdd47}
On ETTh1 TSMixer is lowest up to 336 hours, but its lead is small: at $H = 96$ it scores 0.364 against 0.370 for OLS-N and 0.378 for PatchTST. At 720 hours OLS-N is ahead, 0.434 against 0.458 for TSMixer. On ETTm2 TiDE is lowest in every column; it reads $L = 720$ steps, the longest window of all models, and its window losses were not stored in Chapter 7, so it does not enter the tests of the next table.

TimesNet, run with its published look-back of 96 steps, trails the linear map at every horizon: on ETTm2 at 720 quarter-hours it scores 0.428 against 0.367 for OLS-N. As the look-back study of Section 7 showed, part of that gap belongs to the window rather than to the architecture.

## Tests against the least-squares baseline {h=d9580fc5}
Every model with stored window losses is tested against OLS-N with the test of @DieboldMariano1995. For test window $j$ the loss differential is

$$ d_j = \ell_j^{\text{model}} - \ell_j^{\text{OLS-N}}, \qquad j = 1, \dots, N, $$ {#eq:dm-d}

where $\ell_j$ is the MSE of window $j$ over its $H$ steps and $C$ channels, averaged over the seeds of the model. The statistic divides the mean differential $\bar d$ by a heteroskedasticity and autocorrelation consistent (HAC) standard error with $H - 1$ lags, because consecutive windows share $H - 1$ targets, and applies the small-sample correction of @HarveyLeybourneNewbold1997:

$$ t_{\text{HLN}} = \sqrt{\frac{N + 1 - 2H + H(H-1)/N}{N}}\; \frac{\bar d}{\sqrt{\hat V_{\text{HAC}} / N}}, $$ {#eq:dm-hln}

compared with a Student $t$ distribution with $N - 1$ degrees of freedom. A positive $t$ means that OLS-N has the lower error. NLinear, DLinear, TimesNet and iTransformer have positive statistics in every cell, and so does Autoformer in the four ETTm2 cells, the only ones trained in Chapter 8. TSMixer has negative statistics on ETTh1 up to 336 hours, $-0.67$ at $H = 96$, and PatchTST one at ETTm2 720, $-0.57$.

## Interpretation of the tests {h=7a85f66b}
Of the 52 tests, 39 are significant at 5%, all 39 with a larger error than OLS-N; no model is significantly better than the least-squares map in any cell. The negative statistics of TSMixer and PatchTST are far from significance.

A test that is not significant does not show that two models are equal. The window losses overlap, so the effective sample is much smaller than the number of windows, and the test only fails to separate the two models from noise. Read with Chapter 8, the result is consistent: channel independence carried PatchTST there, a channel-independent linear map matches it here, and the feature mixing of TSMixer does not separate itself from that map.

## Size and training time {h=96fa6624}
The table gives the number of weights and the training time on ETTm2 at $H = 96$ and $H = 720$. DLinear has 64,704 weights at $H = 96$ and trains in about five seconds. TSMixer has 2.3 to 2.6 million weights and trains in four to five minutes, TimesNet 1.2 million and up to 24 minutes, and Autoformer 10.5 million and up to three hours. The linear models train on the CPU and the networks on an Apple M-series graphics processor; OLS-N needs one linear solve, a few seconds on the CPU.

## Example forecasts of the oil temperature {h=f90aa404}
The chart shows one test window of ETTm2 with $H = 336$ quarter-hours, three and a half days from the forecast origin of 21 December 2017, in degrees Celsius. Before the origin the observed oil temperature follows its daily cycle; after it the forecasts of DLinear, TSMixer, TimesNet and PatchTST, each trained for $H = 336$ with the first seed, are drawn against the observed values.

## Interpretation of the example forecasts {h=29ad207a}
On this window the mean absolute errors are 4.36 degrees for DLinear, 5.48 for TSMixer, 4.24 for TimesNet and 5.89 for PatchTST. All four carry the daily cycle forward; they differ in the level they assume and in the amplitude of the cycle. One window illustrates the forecasts but cannot rank the models: TimesNet is best here and behind the linear map on the whole test split. The tables and tests above score every test window.

## Recap: the comparison {h=438dd7ed}
One protocol scores eleven forecasters from three chapters on the same windows. The least-squares map with the last value removed, which needs no training, is the reference: no model is significantly better than it in any cell, and most gaps between the strong models lie within noise by the Diebold–Mariano test. The rankings of published tables mix the model with its window and with the protocol.

# AI for scientific discovery
The debate of this chapter leaves an open research question, and this section states it, describes how an assistant can help to study it and lists what the researcher has to check personally. The worked example shows a plausible assistant answer that a single protocol check overturns.

## Open research question {h=2a59780f}
On ETT, the least-squares map with the last value removed is matched by the trained networks but rarely beaten in a way a test can separate from noise. Other benchmarks, including the broader TFB collection of @QiuEtAl2024, report data sets on which deep models are clearly ahead. The open question is when, and why, a nonlinear model beats least squares on a long-horizon problem.

Several explanations are candidates, and they lead to different experiments. The length of the training set relative to the size of the model matters, since ETT offers one year of training data for models with up to millions of weights. Nonlinear regimes such as spikes, saturation or switching are invisible to an affine map. Informative interactions between channels and covariates known in advance are excluded by channel-independent models by construction. An answer needs the same protocol and look-back rule for every model, seeds and tests, and data sets chosen before the results are seen.

## AI assistants in the research process {h=be993bda}
An assistant can shorten each stage of such a study. In the literature stage it can collect benchmarks and results where a linear model was beaten, with their identifiers, every one of which is then checked on Crossref or arXiv. In the coding stage it can write the closed-form least-squares baseline for a given set of windows, or audit a data loader for the dropped last batch and for normalisation moments computed after the split. In the critique stage it can list the settings of a results table that favour the new model.

The report stage is where the division of labour is strictest. The numbers of a study come from its code, run on the data, and never from the text of an assistant, which can reproduce a figure from a paper with the wrong look-back, data version or loader.

## Checks by the researcher {h=96425dd3}
The researcher checks four things that the assistant cannot settle. The first is the published specification: the table of the paper and the run script of the code, and every difference between them. In this chapter Table 8 of @ChenEtAl2023 and the tuned script of TSMixer disagree for ETTm2 at $H = 96$, and Table 7 of @WuEtAl2023 and the scripts of the Time-Series-Library disagree on the width of TimesNet and on its number of epochs; a replication must choose and say which source it follows.

The second is the data file: its source, its length and how missing values are coded, as the Weather data showed. The third is the test loader, which must score every window with forecasts independent of the batch. The fourth is the set of baselines: the closed-form linear map and the naive forecasts, on the same windows as the new model.

## Exercise: a baseline with a short look-back window {h=dfb229de}
The example is constructed for this chapter. An assistant asked to summarise the evidence on TimesNet writes that "TimesNet beats DLinear on ETTm2 at $H = 720$", and supports it with Table 13 of @WuEtAl2023: 0.408 for TimesNet against 0.554 for DLinear. The numbers are quoted correctly, and the conclusion still does not follow.

Table 13 runs DLinear with $L = 96$, the window of TimesNet, while @ZengEtAl2023 use $L = 336$. On the windows of this course TimesNet scores 0.428 and DLinear with $L = 336$ scores 0.407. The claim holds for one look-back of the baseline only; a fair table states the window of every row and gives each model the window it is designed for, or tunes it on the validation split.

## Project idea {h=e6bff9ba}
A master's project can take the comparison of this chapter to more data. The closed-form baselines, OLS-N and RLinear solved by least squares on normalised windows, are set against TSMixer, PatchTST and TimesNet on the ETT data, on the Weather data read from its source, and on one data set of the student's choice, with the protocol checklist of Section 7.

A doctoral extension can go in two directions. One is a test across many data sets with a correction for multiple comparisons, which turns a table of wins and losses into a statement with a controlled error rate. The other is a regime-switching linear baseline with closed-form fits in each regime, a model that keeps the speed and stability of least squares while capturing some of the nonlinearity that deep models exploit. The ETT data, the Jena weather archive under CC BY 4.0 and the ENTSO-E transparency data are open sources for both.

## Key takeaways {h=3f679b66}
Linear, NLinear and DLinear are one convex problem, solved in closed form by least squares without a seed; the closed form with the last value removed is the strongest linear baseline on ETT. Normalising the window, by subtracting its last value or by RevIN, accounts for most of the gain at long horizons, because the ETT test months sit far below the training level.

TSMixer and TimesNet reproduce their published tables closely, and in most cells neither is separated from the least-squares baseline by a Diebold–Mariano test. Published rankings on the benchmark combine the model with protocol choices, the look-back, the dropped last batch, forecasts that depend on their batch, sentinel codes in the data file and single seeds, and a benchmark result needs the audit of Section 7 and a test of every gap.

## Checks (1/2) {h=d3a2f6bc}
The first check asks for DLinear as one matrix: with $M$ the moving-average matrix including the padding rows, the forecast is $\left(W_s + (W_t - W_s) M\right)\mathbf{x} + \mathbf{b}$, so DLinear is Linear with a constrained parametrisation. The second asks why OLS-N needs no seed: its training loss is a convex quadratic with a unique minimiser, which a linear solve finds exactly, so no initialisation or batch order enters.

The third check concerns RevIN at the forecast origin. It uses the mean and standard deviation of the observed input window only, which are known when the forecast is made; moments of the test split or of the target window would be leakage.

## Checks (2/2) {h=4223c882}
A sequential test loader with batch size $B$ and the last batch dropped removes $N \bmod B$ windows, the last ones of the test split; on ETTh1 at $H = 336$ with $B = 128$ that is 113 of 2,545 windows. TimesNet's score can change with the batch because its periods are selected from Fourier amplitudes averaged over all windows of the batch, so each forecast depends on its neighbours in the batch.

The Weather scores are flattered because the $-9999$ codes in the training split inflate the training standard deviation of wind speed, maximum PAR and CO$_2$; standardised by that deviation, the errors of these variables shrink and so does the average over the 21 variables.

## @end
The chapter replicated the main contributions on both sides of the debate about simple and complex long-horizon forecasters. Linear, NLinear and DLinear reproduce Table 2 of @ZengEtAl2023 within their seed ranges, and all three are the same affine map of the window, which least squares solves in closed form without a seed. Normalising the window accounts for most of the gain at long horizons. TSMixer and TimesNet reproduce their published tables to within a few per cent, and on the common protocol of Chapters 7 to 9 no model is significantly better than the least-squares map with the last value removed in any cell where it was tested.

The benchmark itself moved the scores as much as the architectures did. The look-back given to the baseline, the dropped last test batch, the sentinel codes of the Weather file and the seed of a single run each change published rankings, and a benchmark result needs the checklist of Section 7 and a test of every gap before it can be read as evidence about models.
