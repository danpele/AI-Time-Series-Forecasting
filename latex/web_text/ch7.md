<!--
Course text of the web version, Chapter 7 (EN). Inserted into the page by latex/build_web_lecture.py.
Format: # section title (introduction), ## slide title {h=hash} (text), @after (text after the live block), ## @end (summary).
Numbered equations: $$ ... $$ {#eq:label}, reference @eq:label. Citations: @Key -> Author (year), [@Key] -> (Author, year).
Current hashes: python3 latex/build_web_lecture.py 7 --hashes
-->

## @intro

@epigraph OreshkinEtAl2020
> The first configuration of our model does not employ any time-series-specific components and its performance on heterogeneous datasets strongly suggests that, contrarily to received wisdom, deep learning primitives such as residual blocks are by themselves sufficient to solve a wide range of forecasting problems.

@text
The recurrent and convolutional networks of Chapter 6 read the input window in temporal order, one step or one filter at a time. The models of this chapter discard that order as an architectural principle. They treat the window of past values as a single vector and map it, through stacks of fully connected layers, to the whole forecast horizon at once. Until 2019 the evidence from the forecasting competitions suggested that such generic machine learning models lose to well-tuned statistical methods. N-BEATS, the neural basis expansion analysis of @OreshkinEtAl2020, was the first model of dense layers reported to beat both the statistical benchmarks and the winner of the M4 competition on the M4 data.

The chapter studies three architectures of this family. N-BEATS organises the network into blocks that each output a backcast, which is removed from the input of the next block, and a forecast, which is added to the total; with fixed polynomial and Fourier bases the forecast splits into a trend and a seasonal component. N-HiTS, the neural hierarchical interpolation of @ChalluEtAl2023, adapts the design to long horizons by pooling the input at several rates and by forecasting a few knots that are interpolated to the full horizon. TiDE, the time-series dense encoder of @DasEtAl2023, adds covariates known for the horizon and a linear residual to a dense encoder and decoder.

Two published experiments are replicated on real data. On the 414 hourly series of M4 the median of 36 N-BEATS networks has an overall weighted average (OWA) of 0.374, against 0.440 published for the M4 winner and 0.500 for the global LightGBM of Chapter 3. On the electricity transformer data ETTm2, with the rows, splits and settings of the published long-horizon experiment, N-HiTS needs 19 to 43 per cent fewer weights than a generic N-BEATS of the same depth, but its test mean squared error is lower only at the shortest horizon of 96 quarter-hours; at 192, 336 and 720 steps N-BEATS has the lower error, and the published ranking at long horizons is not reproduced. TiDE, with the published settings, reproduces the reported test errors on ETTm2 within 0.003 at every horizon and lies slightly above them on ETTh1. On 681 days of the day-ahead Romanian load, N-HiTS and the interpretable N-BEATS are not separated from the LightGBM of Chapter 3 by the Diebold–Mariano test, and TiDE is significantly less accurate. The replications also show how much a single reported number depends on the ensemble, the seed and the search over configurations.

@chart aits_ch7_m4_scores
Overall weighted average (OWA) relative to Naive2 on the 414 hourly series of M4, 48 test hours per series: the N-BEATS ensembles of this chapter, the statistical benchmarks of Chapter 2, the global LightGBM of Chapter 3 and the published result of the M4 winner.

@goals
- **State** the N-BEATS block, its backcast and forecast heads, and the doubly residual stacking of blocks.
- **Write** the polynomial trend basis and the Fourier seasonality basis, and explain what the interpretable stacks identify and what they do not.
- **Compute** the number of weights of a generic block, of N-BEATS and of N-HiTS for a given look-back and horizon.
- **Explain** multi-rate sampling and hierarchical interpolation, and the saving of N-HiTS against N-BEATS at long horizons.
- **Specify** TiDE: feature projection, dense encoder and decoder, temporal decoder, global linear residual and reversible instance normalisation.
- **Replicate** a published benchmark with its exact specification, select configurations on validation data only and compare models with paired tests and the spread over draws.
- **Test** the three networks against LightGBM on the rolling origins of the day-ahead load with Diebold–Mariano tests, and read the stacks of the interpretable network on the load.

@plan
- Fully connected forecasters | A dense network from the look-back window to the whole horizon, the evidence that motivated N-BEATS and global training on windows of many series.
- N-BEATS: blocks and doubly residual stacking | The block with backcast and forecast heads, basis expansion, residual stacking, the generic configuration, its weights and its training on M4.
- Interpretable N-BEATS: trend and seasonality bases | Polynomial and Fourier bases, the interpretable architecture and what its decomposition of a forecast identifies.
- Case study: N-BEATS on the M4 hourly series | The published experiment replicated on 414 series, the role of the ensemble and paired comparisons with the benchmarks.
- N-HiTS: multi-rate sampling and hierarchical interpolation | Pooled inputs, interpolated outputs, stacks at several time scales and the weights saved at long horizons.
- Case study: N-HiTS against N-BEATS on ETTm2 | The long-horizon protocol on the transformer data, scores by horizon, the configuration search and the cost.
- TiDE: dense encoder and decoder with covariates | Residual blocks, feature projection, the dense and temporal decoders, reversible instance normalisation and the linear special case.
- Case study: TiDE on ETTh1 and ETTm2 | The published long-horizon settings of TiDE on two transformer data sets, the spread over seeds and the comparison with N-HiTS.
- N-BEATS, N-HiTS and TiDE on the Romanian load | 681 day-ahead forecasts against LightGBM and the networks of Chapter 6, Diebold–Mariano tests and the stacks of N-BEATS-I.
- Interpretation of long-horizon benchmark tables | What one number per cell hides, and the rules for a fair comparison of architectures.
- AI for scientific discovery | When the basis of a network matters, how an assistant can help with the research and what the human has to check.

## Acronyms used in this material (1/2) {h=4e29f7fc}
The chapter uses the abbreviations of the earlier chapters together with the names of the three architectures and of the transformer data. Each is spelled out in the text at its first use; this list collects them for reference. The first part contains model names inherited from Chapters 1 to 3, such as ARIMA (autoregressive integrated moving average) and ETS (error, trend, seasonality), the Diebold–Mariano (DM) test with its heteroskedasticity and autocorrelation consistent (HAC) variance, and the names of the data sources: the Electricity Transformer Temperature (ETT) data with its hourly transformer-1 version ETTh1 and its 15-minute transformer-2 version ETTm2, and ENTSO-E, the European Network of Transmission System Operators for Electricity.

Two abbreviations concern the architecture: FC denotes a fully connected (dense) layer, the only kind of layer in N-BEATS and N-HiTS, and LN the layer normalisation used in TiDE. GPU denotes the graphics processing unit on which the networks are trained, and ICLR and AAAI are the conferences at which N-BEATS and N-HiTS were published.

## Acronyms used in this material (2/2) {h=4fa6a15c}
The second part lists the accuracy measures and the remaining components of the models. The M4 measures are the symmetric mean absolute percentage error (sMAPE), the mean absolute scaled error (MASE) and their overall weighted average (OWA) relative to the Naive2 benchmark; the long-horizon benchmark uses the mean squared error (MSE) and the mean absolute error (MAE) on standardised data, and the load backtest the MAE and the root mean squared error (RMSE) in megawatts (MW). MIMO, multiple-input multiple-output, is the direct strategy in which one model produces all steps of the horizon.

The component names belong to the later sections: MLP for the multilayer perceptron inside each block, ReLU for the rectified linear unit, and RevIN for reversible instance normalisation. RNN denotes the recurrent neural network of Chapter 6, a benchmark on the load. N-HiTS and TiDE are spelled out where they are introduced, and the oil temperature (OT) is the target channel of the ETT data.

## Today's question {h=cf092cc5}
Chapter 6 built networks that respect the order of the window: a recurrent network updates a state step by step, a temporal convolutional network slides causal filters along time. The question of this chapter is whether that inductive bias is needed at all. A stack of dense layers sees the window as an unordered vector, with one weight for each pair of input position and hidden unit, and it has to learn from the data alone that neighbouring values are related and that the daily cycle repeats. If such a network forecasts well, the gain comes from its depth, its training on many series and its output structure, and not from a model of time.

The chapter answers with three architectures. N-BEATS stacks blocks whose outputs are expansions in a basis, N-HiTS adapts the blocks to long horizons, and TiDE adds covariates through a dense encoder and decoder. Every model is tested on real data: the 414 hourly series of the M4 competition, the transformer data of the long-horizon benchmark and the Romanian electricity load. The comparisons always include the statistical benchmarks of Chapter 2 and the LightGBM of Chapter 3.

## Roadmap of the chapter {h=79d2411f}
The chapter moves from architecture to evidence and back. Sections 1 to 3 build N-BEATS: the dense forecaster in general, the block with its doubly residual stacking, and the interpretable version with trend and seasonality bases. Section 4 replicates the M4 hourly experiment of @OreshkinEtAl2020. Section 5 introduces N-HiTS, and Section 6 replicates its comparison with N-BEATS on ETTm2 at horizons up to 720 steps.

The second row of the roadmap turns to TiDE: Section 7 specifies it and Section 8 replicates its published long-horizon results on ETTh1 and ETTm2. Section 9 evaluates the three networks on the rolling origins of the Romanian load, with Diebold–Mariano tests against LightGBM. The chapter closes with the reading of long-horizon benchmark tables, where one number per cell hides the choices of protocol and search, and with the place of AI assistants in research on these questions.

## Prerequisites for Today (1/2) {h=81b6ab16}
The networks of this chapter are built from the feed-forward layers of Chapter 6: an affine map followed by the rectified linear unit (ReLU), trained by stochastic gradient descent on windows cut from the series, with early stopping or a fixed budget of steps checked on validation windows. Nothing in N-BEATS goes beyond this toolkit; the novelty lies in how the layers are arranged and in what the output layers mean.

The output strategy is the direct multi-output strategy of Chapter 3, in which one model emits all $H$ steps of the horizon together. The accuracy measures are those of the M4 competition in Chapter 2: sMAPE, MASE and the OWA, which divides each by its value for the Naive2 benchmark and averages the two ratios.

## Prerequisites for Today (2/2) {h=217226cd}
The interpretable N-BEATS borrows from classical decomposition. A series is viewed as a slowly varying trend plus a periodic seasonal component, as in the seasonal–trend decomposition of TSA, Chapter 2, and the seasonal component is written as a sum of sines and cosines, the Fourier terms used as regressors in Chapter 3. In N-BEATS the same functions describe the forecast over the horizon instead of the observed past.

For the load, the chapter keeps the day-ahead protocol of Chapter 1: a forecast is issued at 12:00 of day $d-1$ for the 24 hours of day $d$, on rolling origins with a sliding window of 364 days and a refit every 28 days. Forecasts are compared through their loss differentials and the Diebold–Mariano (DM) test, so that a difference between two models is reported together with the evidence that separates it from noise.

## Learning outcomes {h=8fd8d5b1}
The outcomes follow the three architectures. For N-BEATS the reader should be able to write a block, its backcast and its forecast, and the doubly residual connections that join the blocks, and to write the polynomial and Fourier bases of the interpretable version together with an account of what the trend and seasonality stacks do and do not identify. For N-HiTS the reader should be able to explain pooling of the input and interpolation of the output, and to compute the weights it saves against N-BEATS at a long horizon.

For TiDE the outcome is a full specification: feature projection of the covariates, dense encoder and decoder, temporal decoder, global linear residual and reversible instance normalisation (RevIN). The last outcome is methodological. Replicating a published benchmark means reading the exact specification from the paper, selecting every configuration on validation data only, and comparing the result with a statistical test or with the spread over random draws.

## Data used in this chapter {h=f0e94bd8}
Each architecture is tested on the data set on which it was published. The M4 Hourly data [@MakridakisSpiliotisAssimakopoulos2020] contain 414 series of 700 or 960 hours each, with a horizon of 48 hours; it is the hourly subset of the competition on which N-BEATS was first evaluated. The ETT data of @ZhouEtAl2021 record six load channels and the oil temperature (OT) of two electricity transformers; the long-horizon benchmark uses the first 20 months of each file, which for ETTm2 are 57,600 of its 69,680 quarter-hourly observations of seven channels, from 1 July 2016 to 20 February 2018, and for ETTh1 14,400 hourly observations of seven channels.

The Romanian hourly electricity load from 1 January 2023, from Energy-Charts (Fraunhofer ISE) and the ENTSO-E transparency data, links this chapter to the backtests of Chapters 1 to 6; its 681 forecast days run from 1 January 2025 to 12 November 2026. The three data sets differ in what they demand of a network: many short series with a strong daily cycle in M4, long multichannel records with level shifts in ETT, and a single long series with calendar effects in the load.

# Fully connected forecasters
A forecaster built from dense layers is a function from a window of past values to the vector of future values. This section states that function, recalls the fully connected layer, and places N-BEATS in the history of the forecasting competitions, where machine learning methods had been behind the statistical benchmarks. It ends with global training, in which one network learns from windows of all series of a data set, and with the limits of what such a network can use.

## An hourly M4 series and two N-BEATS forecasts {h=17452568}
The chart shows series H344 of M4 Hourly, one of the series with 960 training hours, followed by the 48 test hours and two forecasts issued once, at the end of the training part. The forecasts come from the generic network N-BEATS-G and from the interpretable network N-BEATS-I, which are defined in the next two sections. The series has a pronounced daily profile with two peaks per day, and the test period contains a second peak higher than in the preceding days.

The example shows the kind of object the networks produce: a whole path of 48 values computed in one forward pass, with no recursion over the steps. Each point of the path depends on the full window of past hours, and the shape of the path is whatever the output layer of the network can represent. The next frame reads the two forecasts against the observed values.

## Interpretation of the example forecasts {h=9b3794bb}
Both networks reproduce the daily profile, including the higher second peak of the test period. On this series the sMAPE of N-BEATS-G is 17.5, that of N-BEATS-I is 17.7 and that of the Naive2 benchmark is 19.3. Naive2 applies the naive forecast to the seasonally adjusted series and restores the seasonal indices estimated from the history, so its daily profile is the average profile of the past and cannot rise above it in one particular day; the networks combine the shape of the recent window with patterns learned from the other series.

The networks never saw this series alone. One model of each kind is trained on windows of all 414 hourly series, and H344 contributes only a fraction of the training windows. One series, however, ranks nothing: a difference of 0.2 sMAPE points on 48 hours of one series is well within the variation from one series to the next. Section 4 scores all series against the M4 benchmarks.

## A dense network for the whole horizon {h=9160a8eb}
The forecaster of this chapter is a map from the look-back window to the horizon,

$$ \hat{\mathbf{y}} = \left(\hat y_{T+1}, \dots, \hat y_{T+H}\right) = g_\theta\left(y_{T-L+1}, \dots, y_T\right), $$ {#eq:map}

where $T$ is the forecast origin, $L$ the length of the look-back window, $H$ the horizon and $g_\theta$ a stack of fully connected layers with weights $\theta$. Each layer applies an affine map followed by the rectified linear unit,

$$ \mathrm{FC}(\mathbf{x}) = \mathrm{ReLU}\left(W \mathbf{x} + \mathbf{b}\right), \qquad \mathrm{ReLU}(u) = \max(u, 0), $$ {#eq:fc}

with the maximum taken element by element.

Because all $H$ outputs come from one forward pass, the map @eq:map is the direct multi-output (MIMO) strategy of Chapter 3. A recursive forecaster feeds its own one-step forecasts back as inputs and accumulates their errors along the horizon; the direct map avoids this, at the price of a larger output layer and of training targets that are whole vectors. A dense layer also ignores the order of its inputs: permuting the $L$ inputs and the columns of $W$ together leaves the output unchanged. Any notion of neighbouring hours or of the daily cycle has to be learned from the data or imposed through the structure of the output.

## Motivation for fully connected forecasters {h=6f5c531a}
Before 2019 the forecasting literature had strong reasons to doubt such networks. @MakridakisSpiliotisAssimakopoulos2018 compared statistical and machine learning methods on the monthly series of the M3 competition and found the statistical methods ahead of most machine learning methods in accuracy, at a fraction of the computational cost. In M4 the winning method of @Smyl2020 was a hybrid: exponential smoothing supplied the level and the seasonality of each series, and a long short-term memory (LSTM) network modelled what remained. The conclusion drawn by many was that a network needs time-series components to compete.

@OreshkinEtAl2020 claimed the opposite. Their generic network contains no exponential smoothing, no seasonal adjustment and no time-series-specific layer, and on M4, M3 and the tourism data it was reported to beat both the statistical benchmarks and the M4 winner. Their stated aims were a simple and generic architecture, and an optional variant whose output decomposes into trend and seasonality, so that the forecast can be read as a classical forecaster would read it.

## The research group behind N-BEATS {h=776c510f}
N-BEATS was developed at Element AI and Mila in Montréal by Boris Oreshkin, Dmitri Carpov, Nicolas Chapados and Yoshua Bengio, and published at the International Conference on Learning Representations (ICLR) in 2020. The paper brought a deep learning group to the forecasting competitions, whose leading entries until then had been statistical or hybrid methods.

The design proved extensible. @OlivaresEtAl2023 added exogenous inputs, in N-BEATSx, and applied it to electricity price forecasting, where calendar and load forecasts are known in advance. @ChalluEtAl2023, with Oreshkin among the authors, adapted the blocks to long horizons in N-HiTS, the subject of Section 5.

## Global training on many series {h=5fadd6d8}
A network with tens of millions of weights cannot be fitted to one series of 700 hours. N-BEATS is therefore trained globally, as the global models of Chapter 3: one network for all series of a data set, with weights shared across series. A training example is a pair of a window of $L$ past values and the $H$ values that follow it, cut from one series. Windows are drawn at random: a series $i$ is drawn uniformly, then a cut point $T$ in its history, and the input is the $L$ values before $T$ and the target the $H$ values from $T+1$.

Series of different scale enter the same network, and the scale has to be handled somewhere. On M4 the networks are trained directly on the scale-free losses of the competition, sMAPE, MAPE or MASE, without normalising the inputs; since these losses divide the errors by the level or by the in-sample variation of the window, a series of thousands and a series of tens contribute comparably. On ETT and on the load each series is standardised with the mean and standard deviation of its training part, and the loss is computed on the standardised scale.

## Question for the room {h=eb8e26b6}
A multilayer perceptron maps 336 inputs to 48 outputs and is trained on windows of the 414 hourly series of M4. The question is which information about a series this network cannot use.

## Answer {h=57b44b4b}
Three kinds of information are out of reach. Anything older than the window is lost: the look-back $L$ fixes the memory, here 336 hours, or 14 days. The identity of the series is unknown: there is no series embedding, so two series with identical windows receive identical forecasts. Calendar information and other covariates are absent as well, since N-BEATS uses past values only.

The last point marks the boundary between the models of the chapter. A holiday or a known event in the horizon cannot enter N-BEATS unless it has left a trace in the window; TiDE, in Section 7, adds covariates known for every step of the horizon.

## Recap: fully connected forecasters {h=cdf43e1d}
A dense network maps $L$ inputs to $H$ outputs in one forward pass and is trained globally on windows of many series. The scale of the series is handled either by a scale-free loss or by standardisation with training statistics.

The next section gives N-BEATS its structure: blocks with two outputs, joined by residual connections, whose outputs are expansions in a basis.

## @end
The dense forecaster @eq:map is the simplest deep model for a horizon: it has no recursion and no notion of order, and everything it knows about time comes from the training windows. Global training supplies the number of windows that such a network needs, and the scale-free losses of M4 or standardisation keep series of different size comparable. What distinguishes N-BEATS from a plain perceptron is the way the layers are organised, which the next section describes.

# N-BEATS: blocks and doubly residual stacking
N-BEATS is built from identical units, the blocks. Each block reads a vector, passes it through dense layers and emits two outputs: a backcast, its reconstruction of the input, and a forecast, its contribution to the horizon. The section opens with the partial forecasts of a trained network, then defines the block, the expansion of its outputs in a basis and the doubly residual connections between blocks. It ends with the generic configuration used on M4, a count of its weights, the losses and the training procedure.

## Partial forecasts of the generic N-BEATS {h=ef1d4d4d}
The chart opens the trained generic network on series H344. Its forecast is the last observed value plus the sum of the forecasts of 30 stacks, so it can be cut after any stack. The left panel shows the forecast after the first $s$ stacks, starting from the last observed value; the right panel shows, for each of the 30 stacks, the mean absolute value of its forecast over the 48 hours. All quantities are medians over the 18 generic networks of the ensemble of Section 4.

The chart answers a question that the equations leave open: how a network of 30 interchangeable stacks divides the work. If every stack contributed equally, the partial forecasts would approach the final one in 30 small steps. If one stack did most of the work, the first partial forecasts would already resemble the final path.

## Interpretation of the partial forecasts {h=e1544ee7}
The first stack draws most of the daily profile. Its mean absolute contribution is 0.79, against 0.22 for stack 30, and the five largest stacks together carry 38 per cent of the total contribution. The remaining 25 stacks add smaller corrections that refine the amplitude and the timing of the peaks.

No stack has a fixed role. In the generic network all stacks have the same structure and learned bases, and the division of labour is a result of training; another initialisation could divide the work differently and still produce a similar final forecast. The structure that makes this progressive refinement possible is the block with two outputs and the residual connections between blocks, defined in the following frames.

## The N-BEATS block {h=516621c0}
Block $\ell$ receives a vector $\mathbf{x}_\ell \in \mathbb{R}^L$ and passes it through four fully connected layers of width $n$,

$$ \mathbf{h}_\ell = \mathrm{FC}_{\ell,4}\left(\mathrm{FC}_{\ell,3}\left(\mathrm{FC}_{\ell,2}\left(\mathrm{FC}_{\ell,1}(\mathbf{x}_\ell)\right)\right)\right), \qquad \boldsymbol\theta^b_\ell = W^b_\ell \mathbf{h}_\ell, \qquad \boldsymbol\theta^f_\ell = W^f_\ell \mathbf{h}_\ell, $$ {#eq:block}

where $\mathbf{h}_\ell \in \mathbb{R}^n$ is the hidden vector and the two linear heads $W^b_\ell$ and $W^f_\ell$, without activation, produce the expansion coefficients of the backcast, $\boldsymbol\theta^b_\ell$, and of the forecast, $\boldsymbol\theta^f_\ell$. The diagram shows the same chain: four dense layers with ReLU, then a fork into two linear maps, each followed by a basis $V$ that turns coefficients into a path.

The hidden part is an ordinary perceptron; what is particular is the pair of outputs. The forecast head serves the objective, the horizon. The backcast head serves the architecture: it states which part of the input the block has accounted for, so that the next block can work on the remainder. The coefficients are a compressed description of each output, whose meaning depends on the basis into which they are expanded.

## Basis expansion of the block outputs {h=9958c57e}
The outputs of a block are linear in its coefficients,

$$ \hat{\mathbf{y}}_\ell = \sum_{i=1}^{\dim \theta^f} \theta^f_{\ell,i}\, \mathbf{v}^f_i = V^f_\ell\, \boldsymbol\theta^f_\ell, \qquad \hat{\mathbf{x}}_\ell = V^b_\ell\, \boldsymbol\theta^b_\ell, $$ {#eq:basis}

where the columns $\mathbf{v}^f_i \in \mathbb{R}^H$ of $V^f_\ell$ are forecast basis vectors, waveforms over the horizon, and the columns $\mathbf{v}^b_i \in \mathbb{R}^L$ of $V^b_\ell$ are backcast basis vectors over the window. The forecast of a block is thus a weighted sum of fixed shapes, and the network decides only the weights.

Two choices of basis define the two versions of N-BEATS. In the generic version $V^f_\ell$ and $V^b_\ell$ are learned weight matrices with a bias; the composition of the linear head and the basis is then just a linear layer, and the network chooses its own waveforms. In the interpretable version of Section 3 the bases are fixed: polynomials for the trend and Fourier terms for seasonality. The coefficients then acquire a meaning, as a level, a slope or the amplitude of a harmonic, and the forecast of a block can be read as a component of the series.

## Doubly residual stacking {h=48c7dc45}
Blocks are joined by two residual paths. On the input side each block removes what it has explained,

$$ \mathbf{x}_{\ell+1} = \mathbf{x}_\ell - \hat{\mathbf{x}}_\ell, \qquad \mathbf{x}_1 = \left(y_{T-L+1}, \dots, y_T\right), $$ {#eq:backres}

so that the next block sees only the part of the window that the earlier blocks have not reconstructed. On the output side the forecasts of all blocks are added,

$$ \hat{\mathbf{y}} = y_T\, \mathbf{1}_H + \sum_{\ell=1}^{B} \hat{\mathbf{y}}_\ell, $$ {#eq:forsum}

where $B$ is the number of blocks and $\mathbf{1}_H$ the vector of $H$ ones; the term $y_T \mathbf{1}_H$ starts the forecast at the last observed value, so that the blocks model departures from it.

The two paths have different purposes. The backcast residual @eq:backres implements a sequential decomposition, similar to the successive fitting of residuals in boosting: each block is fed what the previous ones left unexplained. The forecast sum @eq:forsum gives every block a direct connection to the loss, so the gradient reaches the first block through one addition instead of through all later blocks. This is the property that makes a network of 30 blocks, 120 dense layers in all, trainable with plain stochastic gradient methods.

## Blocks, stacks and the generic configuration {h=80cef2b4}
A stack is a sequence of blocks of one kind, with the same type of basis. The forecast of a stack is the sum of the forecasts of its blocks, and the forecast of the network is the sum of the stack forecasts, so the stack is the unit of interpretation and of weight sharing, while the block is the unit of computation. In the interpretable network of Section 3 there are two stacks of three blocks each; in the generic network each stack contains one block.

The generic configuration N-BEATS-G of @OreshkinEtAl2020 has 30 stacks of one block, four layers of 512 units in every block, generic bases and no weights shared between blocks. On M4 Hourly, with $H = 48$, the look-back takes six values, $L = 2H, 3H, \dots, 7H$, that is 96 to 336 hours, and one network is trained for each value. The networks are not alternatives among which one is chosen: they form an ensemble, studied in Section 4.

## Worked example: weights of the generic network {h=04c9fdd2}
The number of weights of one generic block follows from its layers. With $L = 7 \times 48 = 336$, $H = 48$ and $n = 512$,

$$ \underbrace{L n + n}_{\text{layer 1}} + \underbrace{3\,(n^2 + n)}_{\text{layers 2--4}} + \underbrace{n L + L}_{\text{backcast}} + \underbrace{n H + H}_{\text{forecast}} = 172\,544 + 787\,968 + 172\,368 + 24\,624 = 1\,157\,504. $$ {#eq:nparblock}

The backcast and forecast terms are the generic bases, linear maps from the hidden vector to the window and to the horizon. Thirty such blocks give $30 \times 1\,157\,504 = 34\,725\,120$ weights, the count of the network trained in Section 4. For the shortest look-back, $L = 2H = 96$, the input and backcast layers shrink and the network has 27,345,120 weights.

The decomposition shows where the size comes from. The three inner layers hold 787,968 of the 1,157,504 weights of a block, about two thirds, and do not depend on the dimensions of the data. The input and backcast layers grow linearly with $L$ and the forecast layer with $H$. At $H = 48$ the forecast layer is small; Section 5 shows that at long horizons, with a look-back that grows with the horizon, the layers tied to $L$ and $H$ dominate.

## Training losses of the M4 networks {h=4d4a7dca}
The networks are trained on the measures of the competition itself. For a target window of $H$ values the three losses are

$$ \mathrm{sMAPE} = \frac{200}{H} \sum_{h=1}^{H} \frac{|y_{T+h} - \hat y_{T+h}|}{|y_{T+h}| + |\hat y_{T+h}|}, \qquad \mathrm{MAPE} = \frac{100}{H} \sum_{h=1}^{H} \frac{|y_{T+h} - \hat y_{T+h}|}{|y_{T+h}|}, $$ {#eq:smape}

$$ \mathrm{MASE} = \frac{1}{H} \sum_{h=1}^{H} \frac{|y_{T+h} - \hat y_{T+h}|}{\frac{1}{n - m} \sum_{t=m+1}^{n} |y_t - y_{t-m}|}, $$ {#eq:mase}

with season $m = 24$ for hourly data and $n$ the number of past values used for the scale, the input window in training.

The three losses weight errors differently. MAPE divides by the actual value and penalises errors on small values heavily; sMAPE divides by the sum of actual and forecast and is bounded by 200; MASE divides by the mean absolute seasonal difference, the in-sample error of the seasonal naive forecast, and is insensitive to the level. A network trained on one loss learns a slightly different forecaster from one trained on another, and this diversity is one of the sources of the ensemble: each network is trained on one of the three losses. Averaged over the six look-backs, the generic networks trained on sMAPE, MAPE and MASE have an OWA of 0.457, 0.463 and 0.460, so no loss dominates.

## The training procedure of N-BEATS on M4 {h=4220206b}
@OreshkinEtAl2020 sample each batch of 1,024 windows independently: every window comes from a series drawn at random, and its cut point is drawn among the last $L_H \cdot H$ points of the training part, with $L_H = 10$, so among the last 480 hours of each series. The restriction to recent history makes the training windows resemble the test window at the end of the series. The weights are fitted by Adam [@KingmaBa2015] with a learning rate of 0.001, for 5,000 batches per network on M4 Hourly.

Short series need care. When the cut point is close to the start of a series, part of the input window lies before the first observation; these inputs are set to zero and masked. A masked point enters neither the loss nor the backcast residual, so the network is not asked to reconstruct values that do not exist. The same mechanism lets one network handle series of 700 and of 960 hours.

## Question for the room #2 {h=8fac0856}
A block outputs a backcast equal to its input, $\hat{\mathbf{x}}_\ell = \mathbf{x}_\ell$. The question is what the next block receives.

## Answer #2 {h=8e60d029}
A vector of zeros: by @eq:backres, $\mathbf{x}_{\ell+1} = \mathbf{x}_\ell - \hat{\mathbf{x}}_\ell = \mathbf{0}$. Every later block then computes its outputs from a zero input, so its forecast reduces to a function of its biases, the same vector for every series and every window. The later blocks become constants, and all the information of the window has to pass through the forecasts of block $\ell$ and of the blocks before it.

The backcast is therefore an instrument of the architecture. It is not scored, and a perfect reconstruction of the input is not desirable; its role is to decide what the next block still has to explain. Training finds backcasts that leave the later blocks a useful residual.

## Recap: N-BEATS blocks {h=c7d30d80}
A block is a stack of dense layers with two linear heads, which produce the backcast coefficients $\boldsymbol\theta^b$ and the forecast coefficients $\boldsymbol\theta^f$. Blocks are joined by doubly residual stacking: the inputs are reduced by the backcasts and the forecasts are summed. The generic network has 30 stacks with learned bases and 34,725,120 weights for $L = 336$.

The next section replaces the learned bases by fixed ones, which makes the stacks interpretable.

## @end
N-BEATS combines three simple ideas: dense blocks @eq:block, outputs that are linear expansions in a basis @eq:basis, and two residual paths, @eq:backres and @eq:forsum. The backcast path makes the blocks work on successive residuals of the window, and the forecast path gives each block a direct route to the loss. The generic network leaves the bases to training, has more than 34 million weights at the longest look-back, and is trained on the competition losses with batches of windows drawn from all series.

# Interpretable N-BEATS: trend and seasonality bases
The generic network forecasts well, but its stacks have no meaning. This section fixes the bases: polynomials of low degree for a trend stack and Fourier terms for a seasonality stack. It presents the two families of functions with their mathematical background, writes the bases, describes the interpretable architecture N-BEATS-I and applies it to the example series. The section ends with a discussion of what the resulting decomposition identifies, which is less than its labels suggest.

## Trend and seasonality bases of N-BEATS-I {h=342ddff1}
The chart shows columns of the forecast basis $V^f$ for $H = 48$. The left panel contains the polynomial basis of degree 2: a constant, a line and a parabola over the 48 steps of the horizon. The right panel shows three of the 47 Fourier vectors, cosines and sines that complete a whole number of cycles over the horizon.

These curves are the only shapes that the interpretable blocks can output. A trend block returns a combination of the three polynomials, a seasonality block a combination of the 47 Fourier vectors. Whatever the hidden layers compute, the forecast of a block lies in the space spanned by its basis.

## Interpretation of the bases {h=0646bf3d}
The trend basis contains only slow shapes: over the horizon, a combination of a constant, a line and a parabola can rise, fall or bend once, but it cannot oscillate. The seasonality basis contains periodic shapes: harmonic $i$ completes $i$ cycles over the $H = 48$ steps, so its period is $48/i$ steps. Harmonic 2 has a period of 24 steps, the daily cycle of hourly data, and the higher even harmonics, 4, 6 and so on, shape the daily profile within the day.

The network outputs only the coefficients of these shapes. For a trend block that is a level, a slope and a curvature; for a seasonality block, the cosine and sine weights of each harmonic, which together fix its amplitude and its phase. The interpretation of the forecast thus reduces to the interpretation of a few numbers per block.

## Polynomials as a basis {h=a796c782}
The theoretical justification for polynomial trends is the approximation theorem of Karl Weierstrass (1885): every continuous function on a closed interval is the uniform limit of a sequence of polynomials. Any smooth path over a finite horizon can therefore be approximated as closely as desired by a polynomial of sufficiently high degree.

N-BEATS uses the theorem in the opposite direction. It keeps the degree low, so that the polynomial can describe only a smooth trend over the horizon. A high degree would let the trend stack approximate any shape, the daily cycle included, and the separation between trend and seasonality would disappear. The restriction is what gives the trend stack its meaning, and it is a choice of the modeller that the data do not impose.

## The trend basis {h=508a0ac8}
The trend block expands its forecast in a polynomial of small degree $p$ over the horizon,

$$ \hat{\mathbf{y}}^{\,tr}_{\ell} = T\, \boldsymbol\theta^f_{\ell}, \qquad T = \left[\mathbf{1}, \mathbf{t}, \mathbf{t}^2, \dots, \mathbf{t}^p\right], \qquad \mathbf{t} = \frac{1}{H}\left(0, 1, \dots, H - 1\right)^{\top}, $$ {#eq:trend}

where $T \in \mathbb{R}^{H \times (p+1)}$ is the trend basis, the powers are taken element by element and the time grid $\mathbf{t}$ runs from 0 to just below 1. The coefficients $\theta^f_{\ell,0}, \dots, \theta^f_{\ell,p}$ are the level at the start of the horizon, the slope and the curvature, in units of the series per horizon length.

The M4 networks use degree $p = 2$ [@OreshkinEtAl2020], so a trend block has 3 forecast coefficients, whatever the horizon. The backcast uses the same polynomial on the grid of the $L$ past steps, so that the trend stack removes from the window a smooth component of the same kind as the one it forecasts. Scaling the grid to $[0, 1)$ keeps the columns of $T$ of comparable size and the coefficients of comparable magnitude.

## Fourier series as a basis {h=840c3e29}
Joseph Fourier, in his analytical theory of heat of 1822, represented a periodic function as a sum of sines and cosines of integer multiples of a base frequency. The representation has two properties that make it useful for seasonality: the functions are orthogonal over a full period, so each coefficient measures one frequency, and a periodic pattern of smooth shape needs only a few low harmonics.

Forecasting has long used Fourier terms. In Chapter 3 they enter LightGBM as regressors for the daily and weekly cycles, with coefficients estimated once for the whole series. N-BEATS-I uses them as the basis of the output of its seasonality stack; the coefficients are then produced by the network for each window, so the amplitude and phase of each harmonic can change from one forecast to the next.

## The seasonality basis {h=560b772d}
The seasonality block expands its forecast in a Fourier series over the horizon,

$$ \hat{\mathbf{y}}^{\,s}_{\ell} = S\, \boldsymbol\theta^f_{\ell}, \qquad S = \left[\mathbf{1}, \cos(2\pi \mathbf{t}), \dots, \cos(2\pi K \mathbf{t}), \sin(2\pi \mathbf{t}), \dots, \sin(2\pi K \mathbf{t})\right], $$ {#eq:season}

with $K = \lfloor H/2 - 1 \rfloor$ harmonics and the grid $\mathbf{t}$ of the trend. Harmonic $i$ has a period of $H/i$ steps. For $H = 48$ there are $K = 23$ harmonics and $S$ has $1 + 2 \times 23 = 47$ columns; the periods range from 48 hours for harmonic 1 to 48/23, about 2 hours, for harmonic 23.

The resulting forecast is periodic and differs from a seasonal naive forecast. A seasonal naive forecast copies the last observed cycle; the seasonality block chooses the amplitude and the phase of every harmonic from the whole window through its hidden layers, so the projected daily profile can differ from the last day in height and timing. The basis is tied to the horizon, not to the seasonal period of the data: only periods of the form $H/i$ are represented exactly.

## The interpretable architecture N-BEATS-I {h=e4e542ae}
N-BEATS-I has two stacks [@OreshkinEtAl2020]. The trend stack contains 3 blocks of 4 layers with 256 units and the polynomial basis @eq:trend; the seasonality stack contains 3 blocks of 4 layers with 2,048 units and the Fourier basis @eq:season. The seasonality stack is the wider one, and its output has 47 coefficients against 3 for the trend stack.

Inside each stack the three blocks share their weights. They are not redundant, because each block receives a different residual input: the second block works on what the first has left, and so on. The order of the stacks is part of the design. The trend stack comes first and removes the slow part of the window; the seasonality stack models what is left. For $L = 336$ the interpretable network has 13,756,928 weights, against 34,725,120 for the generic network.

## Decomposition of an hourly forecast by N-BEATS-I {h=827d9fbb}
The chart applies N-BEATS-I to series H344. The left panel shows the forecast, the middle panel the output of the level and trend stack, the right panel the output of the seasonality stack. Each curve is the median over 18 interpretable networks, one for each of the three losses and six look-backs.

Within one network the forecast is the sum of the starting level and the two stack outputs, so the decomposition is a property of the forecast itself rather than an approximation fitted after the fact. The interest lies in how the network distributes the forecast over the two stacks.

## Interpretation of the decomposition {h=e9a1e54a}
The seasonality stack carries the daily profile: its output has a range of 58 units over the 48 hours. The trend stack is almost flat, with a range of 0.30 units: it supplies a level and almost no trend. Over all 414 series the median share of the forecast variance that comes from the seasonality stack is 99.9 per cent. For hourly data with a strong daily cycle and a horizon of two days the result is plausible, since two days leave little room for a trend to show.

The labels of the stacks must still be read with care. The split between trend and seasonality depends on the order of the stacks and on the bases, and both are choices of the architecture. The next frame states which parts of the decomposition are identified by the design and which are not.

## Identification of trend and seasonality in N-BEATS-I {h=6bdda32f}
The bases restrict the shapes each stack can produce; they do not fix the split between the stacks. The constant vector belongs to both bases, so the level of the forecast can sit in either stack. Over a short horizon a slow harmonic can mimic a trend: half a cycle of harmonic 1 rises or falls much like a polynomial. The split is learned for accuracy, and no constraint in the loss makes the trend stack equal to a smooth trend in any statistical sense.

The comparison with classical decomposition clarifies the difference. STL, the seasonal and trend decomposition using Loess, and X-13 decompose the observed past by smoothing rules (TSA, Chapter 2). N-BEATS-I decomposes the forecast, and its components are whatever the network found useful for predicting the horizon. The decomposition is nevertheless a useful diagnostic: a trend stack whose output swings within one day signals that the network uses it to model seasonality, and that its labels should not be trusted on that series.

## Worked example: coefficients of a block {h=97165d4c}
For a trend block with $p = 2$ and $H = 48$, the forecast coefficients $\theta^f_0, \theta^f_1, \theta^f_2$ give, at step $h = 1, \dots, 48$,

$$ \hat y_{T+h} = \theta^f_0 + \theta^f_1 \frac{h-1}{48} + \theta^f_2 \left(\frac{h-1}{48}\right)^2. $$

The first step of the horizon equals $\theta^f_0$, and over the horizon the path changes by almost $\theta^f_1 + \theta^f_2$, its increment at $t$ close to 1.

A seasonality block with $H = 48$ has 47 coefficients: a constant, 23 cosine and 23 sine weights. A pure daily cycle uses only harmonic 2, $a \cos(4\pi t) + b \sin(4\pi t)$, two coefficients out of 47. The pair of weights of harmonic $i$ is equivalent to an amplitude and a phase,

$$ a \cos(2\pi i t) + b \sin(2\pi i t) = \sqrt{a^2 + b^2}\, \cos\left(2\pi i t - \varphi\right), \qquad \tan \varphi = b / a, $$ {#eq:ampphase}

which is the form in which the seasonal profile is read: $\sqrt{a^2+b^2}$ is the half-range of the cycle and $\varphi$ fixes the time of its peak.

## Question for the room #3 {h=43c7aafc}
An interpretable network is trained with $H = 7$ on daily data with a weekly cycle. The question is how many harmonics its seasonality basis has.

## Answer #3 {h=73ded186}
$K = \lfloor 7/2 - 1 \rfloor = 2$ harmonics, with periods of 7 and 3.5 days. Together with the constant the basis $S$ has $1 + 2 \times 2 = 5$ columns. The weekly cycle is represented, but only by two harmonics, so a weekly profile with a sharp weekend drop can be approximated only roughly.

A longer horizon gives a richer basis. With $H = 14$ the same data would get $K = 6$ harmonics, and harmonic 2 would have the weekly period. The basis is tied to $H$ and not to the seasonal period of the data, which is a reason to choose the horizon of an interpretable network with the seasonality in mind.

## Recap: interpretable N-BEATS {h=a5da6223}
Fixed bases turn coefficients into components: a polynomial trend of degree 2 and a Fourier seasonality with $\lfloor H/2 - 1 \rfloor$ harmonics. The interpretable network has two stacks with weights shared inside each, trend first and seasonality second. On M4 Hourly the seasonality stack dominates and the trend stack is nearly a constant level.

The next section tests both versions of N-BEATS in the published M4 experiment.

## @end
The interpretable N-BEATS restricts the outputs of its stacks to the polynomial space @eq:trend and the Fourier space @eq:season. The restriction makes the forecast readable as a level, a trend and a set of harmonics with amplitudes and phases @eq:ampphase. The split between the stacks, however, is learned and not identified: the bases overlap in the constant and nearly overlap in slow shapes, and the order of the stacks decides which one claims them. On hourly data with a two-day horizon almost the entire forecast variance falls on the seasonality stack.


# Case study: N-BEATS on the M4 hourly series
The claim of @OreshkinEtAl2020 rests on the M4 competition, and its hourly subset is small enough to replicate with the published settings. This section scores the generic and the interpretable ensembles on the 414 hourly series against the statistical benchmarks of Chapter 2, the global LightGBM of Chapter 3 and the published result of the M4 winner. It then examines the two ingredients of the result that a single number hides: the size of the ensemble and the look-back of its members. A paired comparison over the series closes the case.

## Accuracy of the N-BEATS ensembles on M4 Hourly {h=4647bcb9}
The chart reports the OWA relative to Naive2 of every method on the 414 hourly series, each forecast once for its 48 test hours. The statistical benchmarks are those of Chapter 2: Naive2, the seasonal naive forecast (sNaive), the Theta method, exponential smoothing (ETS) and ARIMA, each fitted to every series separately. The global LightGBM of Chapter 3 is trained on all series together, like N-BEATS. The M4 winner is the published result of @Smyl2020 on the hourly series, not a replication.

An OWA below 1 means that the method beats Naive2 on average over sMAPE and MASE, and the distance between two bars is a relative improvement on the same scale. The bars for N-BEATS are ensembles: the generic one (18 networks), the interpretable one (18 networks) and their union (36 networks), with the forecast taken as the median over the members at each step.

## Interpretation of the accuracy (1/2) {h=610904c6}
The ensembles have the lowest OWA of all methods: 0.371 for N-BEATS-G, 0.393 for N-BEATS-I and 0.374 for both together. The published M4 winner has 0.440, the global LightGBM 0.500 and ARIMA, the best statistical benchmark, 0.562. The union of the two ensembles is slightly behind the generic ensemble alone; adding the interpretable networks, which are weaker on this data, does not improve the median.

The two components of the OWA tell a more detailed story. The sMAPE of the combined ensemble is 8.371, against 9.573 for LightGBM and 13.498 for ARIMA. Its MASE is 0.700, against 1.150 for LightGBM and 0.931 for ARIMA. LightGBM is thus second on sMAPE but behind ARIMA on MASE. The two measures weight the series differently, sMAPE by the level of the series and MASE by its in-sample seasonal variation, so a method can rank differently on the two; N-BEATS leads on both.

## Interpretation of the accuracy (2/2) {h=707cf0ef}
Single networks are much weaker than the ensembles. The 18 generic networks have OWA values from 0.431 to 0.503, with a median of 0.453; the 18 interpretable networks range from 0.445 to 0.601, with a median of 0.494. Even the best single generic network, at 0.431, is closer to the M4 winner than to its own ensemble.

The ensemble is therefore a central part of the method. The median of 18 networks is better than each of its members, which happens when the members make errors that are partly independent: different losses and look-backs lead the networks to different mistakes, and the median cancels a large part of them. Interpretability costs little here: the interpretable ensemble has an OWA of 0.393 against 0.371 for the generic one, with 13.8 million instead of 34.7 million weights per network at the longest look-back.

## The published experiment {h=6af5c837}
@OreshkinEtAl2020 evaluate on the M4 data of @MakridakisSpiliotisAssimakopoulos2020 with the protocol of the competition: one forecast origin per series, at the end of its training part, the 48 test hours as the target, and sMAPE, MASE and OWA as the scores. The hourly settings are given in Table 18 of the paper: $L_H = 10$, batches of 1,024 windows, 5,000 batches, Adam with a learning rate of 0.001, and the generic and interpretable networks with the sizes of Sections 2 and 3.

The published forecast is the median of an ensemble of 180 networks (Section 3.4 of the paper), which vary in three respects: the training loss (sMAPE, MAPE, MASE), the look-back ($L = 2H, \dots, 7H$) and the random initialisation, with several initialisations for each combination. The ensemble is part of the specification, and a replication that drops it does not test the published method.

## The replication on M4 Hourly {h=6f195b3d}
The ensemble of this chapter has 3 losses times 6 look-backs, 18 networks of each kind, with one random initialisation for each combination. The published ensemble is ten times larger. The paper reports that an ensemble of 18 loses less than 0.5 per cent in OWA against the full one (Figure 3 of the paper), and the size curve of this section shows directly what additional members add.

The training cost of one network is 5.1 minutes for the generic and 3.4 minutes for the interpretable version on one graphics processing unit, so the 36 networks are a modest computation. The benchmarks are scored on the same test hours: Naive2, sNaive, Theta, ETS and ARIMA from Chapter 2 and the global LightGBM from Chapter 3. Every method therefore faces the same 414 targets.

## Overall weighted average {h=408480e5}
The OWA measures accuracy relative to Naive2, as in M4,

$$ \mathrm{OWA} = \frac{1}{2}\left(\frac{\overline{\mathrm{sMAPE}}}{\overline{\mathrm{sMAPE}}_{\mathrm{Naive2}}} + \frac{\overline{\mathrm{MASE}}}{\overline{\mathrm{MASE}}_{\mathrm{Naive2}}}\right), $$ {#eq:owa}

where the bars denote means over all series and the 48 horizons. On M4 Hourly Naive2 has an sMAPE of 18.383 and a MASE of 2.395; these two numbers are the denominators of every OWA in the section.

For evaluation the scale of MASE is computed from the whole training part of each series with $m = 24$, not from the input window as in training. An OWA below 1 means a method is better than Naive2 on average over the two measures. Since the OWA averages ratios of means, it is not a mean over series, and a method can improve the OWA by doing well on a few series with large errors; the paired comparison at the end of the section looks at the series one by one.

## Ensemble size, look-back and accuracy {h=4ba4dea7}
The left panel draws $k$ networks at random from the 36 of both kinds, forecasts with their median and records the OWA; the mean and the spread over 200 draws are shown for each $k$. The panel separates the effect of the number of members from the effect of which members are chosen. The right panel shows the OWA of single networks against the look-back $L$, averaged over the three losses, for each kind of network.

The two panels address the two design choices that the published ensemble fixes: how many networks to combine and which look-backs to include. Together they show which part of the accuracy of the ensemble comes from size and which from diversity of the inputs.

## Interpretation of the ensemble experiment {h=a18b9e14}
The first members bring most of the gain. The mean OWA is 0.478 for one network, 0.424 for 3, 0.396 for 6 and 0.378 for 18; the full set of 36 reaches 0.374. The step from one to six networks removes about 0.08 of OWA, the step from 18 to 36 only 0.004. The spread of the draws shrinks with size: a single network gives anything from 0.445 to 0.534 depending on which one is drawn, while 18 networks give 0.372 to 0.386. A small ensemble is thus both more accurate and more reproducible than one network.

Short look-backs are worse. The generic networks have an OWA of 0.494 at $L = 2H$ and 0.443 at $L = 6H$; the interpretable ones 0.578 at $L = 2H$ and 0.474 at $L = 7H$. A window of two days gives the network only two daily cycles to read, while a window of a week or more also contains the weekly pattern. The curves are not monotone at the long end, and the published design combines the look-backs instead of selecting one.

## Paired comparison over the series {h=1e5a9d0e}
The OWA compares aggregates. A paired comparison asks, series by series, whether N-BEATS has the lower error. For each series $i$ the difference is $d_i = \mathrm{sMAPE}_i(\text{N-BEATS}) - \mathrm{sMAPE}_i(\text{benchmark})$, and the table reports its mean $\bar d$ with a 95 per cent percentile bootstrap interval over the 414 series, the mean difference in MASE and the share of series on which N-BEATS has the lower sMAPE.

Against ARIMA the mean sMAPE difference is $-5.13$ points with interval $[-6.22, -4.12]$, and N-BEATS is better on 65 per cent of the series. Against ETS the difference is $-8.81$ with interval $[-10.21, -7.48]$, on 88 per cent of the series. Against LightGBM it is $-1.20$ with interval $[-1.55, -0.87]$, on 75 per cent; the MASE difference is $-0.450$, with an interval from $-0.949$ to $-0.181$. All intervals lie below zero, so the advantage of N-BEATS is separated from the variation across series. With one forecast origin the series are the units of the comparison: the inference concerns series like these, at this test window, and not other periods.

## Question for the room #4 {h=44448033}
The N-BEATS ensemble beats ARIMA on M4 Hourly. The question is whether the same result should be expected on 414 new hourly series.

## Answer #4 {h=9202d9ae}
Only for series like those of M4. The bootstrap of the paired comparison resamples these 414 series, so it describes the uncertainty for new series drawn from the same population, not for a different data set. The test hours are also one window at the end of each series; a change in behaviour at another time is not covered by the interval.

Two further checks would extend the claim: a second test window in time for the same series, and series from another domain, such as the Romanian load with its rolling origins. Each tests a different kind of generalisation, over time and over data sets.

## Recap: the M4 case study {h=6f81db80}
The N-BEATS ensemble leads on M4 Hourly with an OWA of 0.374, against 0.440 for the published M4 winner and 0.500 for the global LightGBM. The median of many networks is essential: single networks range from 0.431 to 0.601. The interpretable network is nearly as accurate as the generic one.

The next section turns to long horizons, where the output and input layers of N-BEATS become costly.

## @end
The replication confirms the published result on the hourly data: with 36 networks instead of 180, the N-BEATS ensemble has a lower OWA @eq:owa than all statistical benchmarks, the global LightGBM and the published M4 winner, and its advantage over each benchmark holds on most series, with bootstrap intervals below zero. The result belongs to the ensemble: a single network is less accurate and less reproducible, and the gain comes mostly from the first few members and from look-backs longer than two days.

# N-HiTS: multi-rate sampling and hierarchical interpolation
N-BEATS was designed for the short horizons of the M4 competition. On the long-horizon benchmark, with forecasts of up to 720 steps, its forecast layer grows with the horizon, its input layers grow with the look-back, and nothing in the architecture keeps a long path smooth. N-HiTS addresses these points with two changes to the block: the input is pooled at a block-specific rate, and the forecast is a small set of knots interpolated to the full horizon. The section presents both changes, the configuration of stacks at several time scales, and the resulting saving in weights.

## Multi-rate sampling and interpolation on ETTm2 {h=f0f8410c}
The chart illustrates both ideas on a window of the test part of ETTm2, the standardised oil temperature. The left panel shows the $L = 480$ inputs and their max-pooled versions, in which each run of $k$ consecutive values is replaced by its maximum. The right panel shows the next $H = 96$ values and linear interpolations through a few knots placed on the true path.

The chart contains no model; it asks how much information is lost when the input is coarsened and when the output is described by a few values. If both losses are small, a network can work with fewer inputs and produce fewer outputs without giving up much accuracy.

## Interpretation of the sampling and the interpolation {h=ea127a39}
Pooling keeps the shape of the input. With kernel 8 the window shrinks from 480 to 60 values, and the daily cycle remains clearly visible; what is lost is the variation within each two-hour block, which matters little for the slow part of the forecast.

Few knots describe the target well. The mean absolute error of a linear interpolation through the true values, in standardised units, is 0.065 with 4 knots over the 96 steps and 0.012 with 12 knots. This is the idea of N-HiTS: let each block see the input at one rate, and let it forecast a few knots at one time scale, leaving the fine detail to a block that works at full resolution.

## The research group behind N-HiTS {h=1f7beeda}
N-HiTS is the work of @ChalluEtAl2023, from the Auton Lab of Carnegie Mellon University and from Nixtla, with Boris Oreshkin, the first author of N-BEATS, among the authors. It was published at the 2023 conference of the Association for the Advancement of Artificial Intelligence (AAAI).

The model is implemented in NeuralForecast, the open-source library of Nixtla, which is also used in the seminar of this chapter. The same group published N-BEATSx [@OlivaresEtAl2023], so the two extensions of N-BEATS, to exogenous inputs and to long horizons, come from one line of work.

## Long horizons and N-BEATS {h=d1094a87}
The output layer of a generic N-BEATS block has $n \times H$ weights, and on the long-horizon benchmark the look-back is set to $L = 5H$, so the input and backcast layers grow with the horizon as well. For $H = 720$ the look-back is $L = 3\,600$. With two hidden layers of 512 units, as in the long-horizon configuration, one generic block has 4,322,528 weights and three blocks 12,967,584. Almost all of them sit in the input and backcast layers, each with about 1.8 million weights, and in the forecast layer, with about 0.37 million; the hidden layer has 262,656.

Size is not the only problem. Each of the 720 outputs is a free function of the hidden vector, so nothing prevents the long path from being jagged; and since all blocks see the same input at the same rate and output at the same resolution, nothing makes a block specialise on one time scale. The long-horizon benchmark, with horizons of 96, 192, 336 and 720 steps, has been standard since @ZhouEtAl2021.

## Multi-rate signal sampling {h=9ae5f2ec}
Each block of N-HiTS first pools its input [@ChalluEtAl2023],

$$ \mathbf{x}^{(p)}_\ell = \mathrm{MaxPool}\left(\mathbf{x}_\ell, k_\ell\right), \qquad x^{(p)}_{\ell,j} = \max_{(j-1)k_\ell < i \le j k_\ell} x_{\ell,i}, $$ {#eq:pool}

where $k_\ell$ is the kernel size of block $\ell$ and $\mathbf{x}^{(p)}_\ell \in \mathbb{R}^{\lceil L/k_\ell \rceil}$. A large kernel gives a short, coarse input that keeps the slow components; it also reduces the first layer of the block from $L \times n$ to $\lceil L/k_\ell \rceil \times n$ weights.

The pooled input then enters an ordinary N-BEATS block,

$$ \mathbf{h}_\ell = \mathrm{MLP}_\ell\left(\mathbf{x}^{(p)}_\ell\right), \qquad \boldsymbol\theta^b_\ell = W^b_\ell \mathbf{h}_\ell, \qquad \boldsymbol\theta^f_\ell = W^f_\ell \mathbf{h}_\ell. $$

The backcast still has $L$ values, so the residual input of the next block stays at full rate. Pooling changes what a block reads and leaves unchanged what it passes on; a later block with a small kernel can still see the fine structure that an earlier block left in the residual.

## Hierarchical interpolation {h=ffd5fc9f}
The forecast head of an N-HiTS block outputs few knots: $\boldsymbol\theta^f_\ell \in \mathbb{R}^{m_\ell}$ with $m_\ell = \max(\lfloor H / r_\ell \rfloor, 1)$, where $r_\ell$ is the downsampling factor of block $\ell$: the ratio is rounded down, and a stack has at least one knot. The paper writes the number of knots with an expressiveness ratio, the inverse of the factor used here. The knots are placed evenly over the horizon, and the forecast at step $\tau$ is the linear interpolation between the two neighbouring knots $\tau_1 \le \tau \le \tau_2$,

$$ \hat y_{\ell}(\tau) = \theta^f_{\ell}[\tau_1] + \frac{\theta^f_{\ell}[\tau_2] - \theta^f_{\ell}[\tau_1]}{\tau_2 - \tau_1}\,\left(\tau - \tau_1\right), $$ {#eq:interp}

where $\theta^f_{\ell}[\tau_j]$ is the value of the forecast at knot $\tau_j$.

Interpolation is linear in $\boldsymbol\theta^f_\ell$. The forecast can therefore be written as $V \boldsymbol\theta^f_\ell$, where the column of $V$ for knot $j$ is a hat function that equals 1 at the knot and falls linearly to 0 at the neighbouring knots. N-HiTS is thus a basis expansion in the sense of @eq:basis, with a fixed basis of hat functions whose number and width are set by $r_\ell$.

## Stacks at several time scales {h=18d29da5}
The long-horizon configuration of @ChalluEtAl2023 has 3 stacks of 1 block, 2 layers of 512 units in each block, and a look-back $L = 5H$. Kernels and downsampling factors are chosen per data set. The stacks are ordered from coarse to fine: the first stack has a large kernel and a large factor and forecasts the slow part of the path; the last has $k = 1$ and $r = 1$, reads the full input and outputs all $H$ steps, the details.

The candidate sets of the paper (Table A3) are five triples of kernels, (2,2,2), (4,4,4), (8,8,8), (8,4,1) and (16,8,1), and five triples of factors, (168,24,1), (24,12,1), (180,60,1), (40,20,1) and (64,8,1). The interpolation acts as a regularisation: a stack with $r_\ell > 1$ outputs a piecewise linear path with knots $r_\ell$ steps apart and cannot produce variation faster than that spacing. High-frequency noise in the forecast can only come from the last stack.

## Worked example: weights at H = 720 {h=170a4293}
The N-HiTS chosen on the validation split of ETTm2 at $H = 720$ has kernels (8, 8, 8) and downsampling factors (64, 8, 1), with $L = 3\,600$ and $n = 512$. Every stack reads $3\,600 / 8 = 450$ pooled inputs. The first stack forecasts 11 knots, since $720/64 = 11.25$ is rounded down; the second forecasts $720/8 = 90$ knots; the third outputs all 720 steps. The three blocks have 2,346,011, 2,386,538 and 2,709,728 weights, 7,442,277 in total, against 12,967,584 for three generic blocks.

The saving comes from two layers. The first layer has $\lceil L / k_\ell \rceil \times 512$ weights instead of $L \times 512$, here 230,912 instead of 1,843,712, and the forecast head $512 \times m_\ell$ instead of $512 \times H$. The backcast head is not reduced: it still maps to all $L$ input positions, with $512 \times L$ weights in every block, about 1.8 million at $L = 3\,600$. This term accounts for most of the weights of each N-HiTS block and limits the saving to 43 per cent.

## Stack outputs of N-HiTS on a long horizon {h=0afd82e5}
The chart shows a forecast of the oil temperature of ETTm2 from the origin of 19 December 2017, in the test part. The left panel compares the 720 steps of N-HiTS and N-BEATS with the observations; the right panel decomposes the N-HiTS forecast into the outputs of its three stacks, in degrees.

Since each stack outputs a piecewise linear path through its own knots, the decomposition is by time scale. The first stack has 11 knots over 720 quarter-hours, one every 16 hours, and cannot follow the daily cycle; the second has 90 knots, one every 2 hours, enough to draw the daily cycle; the third has no restriction.

## Interpretation of the stack outputs {h=096cf440}
The stacks split the forecast by time scale. Stack 1, with 11 knots, has a range of 2.6 degrees and supplies a level; stack 2, with 90 knots, has a range of 12.6 degrees and carries the daily cycle; stack 3, with all 720 steps, has a range of 4.9 degrees and adds corrections within the day. The coarse-to-fine design thus gives each stack a recognisable role on this forecast: level, daily cycle, detail.

Both networks follow the daily cycle over the 7.5 days, with daily peaks somewhat lower than the observed ones. The decomposition, like that of N-BEATS-I, is learned and not imposed: only the number of knots of each stack is fixed, and the network decides how much of the path each stack draws.

## Question for the room #5 {h=3b17bbad}
N-HiTS is configured with $H = 96$ and a first downsampling factor $r_1 = 168$. The question is how many knots the first stack forecasts.

## Answer #5 {h=f5a26c62}
One: $m_1 = \max(\lfloor 96/168 \rfloor, 1) = 1$. A single knot makes the output of the stack a constant over the horizon, a level. Whenever a factor is larger than the horizon, the stack can forecast the level only.

The candidate factors of the paper are the same for all horizons, so at short horizons some of them collapse in this way. The factors (180, 60, 1), selected on ETTm2 at the horizons 96 to 336, give a first stack with a single knot at $H = 96$, a level.

## Recap: N-HiTS {h=5cec68c1}
N-HiTS adds input pooling, $\mathrm{MaxPool}(\mathbf{x}, k_\ell)$, so that each block reads one time scale, and output interpolation, $m_\ell = \max(\lfloor H / r_\ell \rfloor, 1)$ knots interpolated to $H$ steps. At long horizons it needs fewer weights: 7,442,277 against 12,967,584 at $H = 720$.

The next section replicates the published long-horizon comparison of N-HiTS and N-BEATS on ETTm2.

## @end
N-HiTS keeps the block and the doubly residual stacking of N-BEATS and changes the two ends of each block: the input is pooled @eq:pool and the forecast is interpolated from a few knots @eq:interp, which is a basis expansion in hat functions. Ordered from coarse to fine, the stacks decompose the forecast by time scale, the coarse stacks cannot produce high-frequency noise, and the weights of the first layer and the forecast head shrink. The backcast head, which maps back to the full look-back, keeps a large share of the weights. Whether the smaller network is also more accurate is an empirical question, examined in the next section.

# Case study: N-HiTS against N-BEATS on ETTm2
The long-horizon claim of @ChalluEtAl2023 is that N-HiTS forecasts more accurately than N-BEATS with fewer weights. This section tests the claim on ETTm2 with the published rows, splits and settings: the data and their splits, the published experiment, the scores at the four horizons, the search over configurations on the validation split and the cost. The baseline is a generic N-BEATS of the same depth, so that the comparison isolates pooling and interpolation.

## Splits of the ETTm2 data {h=9d2830a9}
The chart shows the oil temperature of transformer 2 as daily means of the quarter-hourly values, with the training, validation and test parts marked. The long-horizon benchmark uses the first 20 months of the file, from 1 July 2016 to 20 February 2018: 57,600 observations of seven channels, six load measurements and the oil temperature.

Daily means are shown for readability; the models work with the quarter-hours, so a horizon of 96 steps is one day and a horizon of 720 steps is 7.5 days. The chart shows what a model trained on the first part has to extrapolate to in the last.

## Interpretation of the ETTm2 data {h=6ec52efb}
The oil temperature has an annual cycle and level shifts, with values between −2.6 and 58.9 degrees. The splits are chronological, with 12, 4 and 4 months: training to 26 June 2017, validation to 24 October 2017, and the test part to 20 February 2018, that is 34,560, 11,520 and 11,520 observations; the file itself has 69,680, and the last months are not used.

One test period serves all horizons, from late October 2017 to February 2018, autumn and winter. The training part covers one full year, the validation part the summer and early autumn of 2017, and the test part autumn and winter, so the model is selected on a different season from the one on which it is tested. Every score in the section depends on these choices, which are those of the benchmark and are shared by N-HiTS, N-BEATS and TiDE in this chapter.

## Electricity transformer temperature {h=b9463c60}
The oil of a power transformer cools the windings, and its temperature reflects the thermal load of the transformer. Overheating accelerates the ageing of the insulation and shortens the life of the unit, so a forecast of the oil temperature helps an operator decide how much load a transformer can safely carry in the coming hours and days.

@ZhouEtAl2021 published the ETT data with two transformers, each in an hourly (ETTh) and a quarter-hourly (ETTm) version, together with the long-horizon benchmark. The data have since become a standard test set of long-horizon forecasting, and N-HiTS, TiDE and many other architectures report results on them.

## The long-horizon protocol {h=ecdefb2d}
The rows and splits follow @ZhouEtAl2021: the first 20 months of the data, split into 12, 4 and 4 months. Each channel is forecast on its own: one network serves all 7 channels, but its input is the past of one channel and its output the future of the same channel. Each channel is standardised with the mean and standard deviation of its training part. Test windows roll with stride 1: every test origin with a complete target window is scored.

The scores are computed on the standardised scale,

$$ \mathrm{MSE} = \frac{1}{|\mathcal{W}|\, H\, C} \sum_{w \in \mathcal{W}} \sum_{c=1}^{C} \sum_{h=1}^{H} \left(z_{c, w+h} - \hat z_{c, w+h}\right)^2, $$ {#eq:lhmse}

where $\mathcal{W}$ is the set of test origins, $C = 7$ the number of channels and $z$ the standardised values; the MAE is the same average of absolute errors. With stride 1 neighbouring windows overlap almost entirely, so the number of origins overstates the amount of independent evidence; the score is an average over one test period, not over independent experiments.

## The published experiment #2 {h=7abd8ef4}
The settings of @ChalluEtAl2023 (Table A3) are a look-back $L = 5H$, 3 stacks of 1 block with 2 layers of 512 units, 1,000 training steps with batches of 256 windows, the MAE loss, and Adam with a learning rate of 0.001, halved three times during training. The kernels, the downsampling factors and the seed are drawn 20 times from the candidate sets, and the draw with the lowest validation MAE is kept.

The baseline in this chapter is the same network with $k_\ell = r_\ell = 1$ in every block, that is a generic N-BEATS of three blocks with the same depth, width, look-back and training. Its seed is chosen on validation among 10 draws. The difference between the two networks is then exactly the pooling and the interpolation.

## N-HiTS and N-BEATS on ETTm2 by horizon {h=0d022951}
The chart reports the test MSE and MAE of the two networks at the four horizons, averaged over all channels and rolling test windows on the standardised scale. The open markers are the values reported in Table 1 of @ChalluEtAl2023 for the same models and data.

Both errors rise with the horizon, as expected: a forecast 720 steps ahead is harder than one 96 steps ahead. The questions are which network is lower at each horizon, whether the gap changes with the horizon, and how the replicated values compare with the published ones.

## Interpretation of the long-horizon scores {h=3fb25555}
N-HiTS is more accurate only at the shortest horizon. At 96 steps its MSE is 0.181 against 0.186 for N-BEATS, 3.1 per cent lower. At 192, 336 and 720 steps N-BEATS has the lower MSE, and the MSE of N-HiTS is higher by 2.5, 3.2 and 7.8 per cent; at 720 steps the values are 0.468 for N-HiTS and 0.434 for N-BEATS. These are single selected networks on one test period, and no test of the gaps is available; the next frames show that the variation between draws of the search is of the same size.

Table 1 of @ChalluEtAl2023 reports for N-HiTS an MSE of 0.176 at 96 steps and 0.401 at 720, and for N-BEATS 0.184 and 0.411. The replicated values differ from the published ones by at most 0.023, except N-HiTS at 720 steps, where 0.468 is 0.067 above 0.401. The published ranking, with N-HiTS ahead at every horizon, is therefore reproduced at 96 steps and reversed at the three longer horizons.

## Scores by horizon {h=8f26dc5b}
The table collects the scores. The MSE of N-HiTS is 0.181, 0.265, 0.308 and 0.468 at the four horizons, against 0.186, 0.259, 0.298 and 0.434 for N-BEATS; the MAE values follow the same pattern, from 0.256 against 0.262 at 96 steps to 0.473 against 0.454 at 720. The column of reported N-HiTS values, 0.176, 0.245, 0.295 and 0.401, is below the replicated N-HiTS values at every horizon.

The last column is the share of the N-BEATS weights that N-HiTS saves: 19 per cent at 96 steps, 37 at 192, 27 at 336 and 43 at 720. The saving does not grow steadily with the horizon because the selected configuration changes: the kernels are (2, 2, 2) at 96 steps, (8, 8, 8) at 192, (8, 4, 1) at 336 and (8, 8, 8) at 720, and the downsampling factors (180, 60, 1) at 96 to 336 and (64, 8, 1) at 720. Larger kernels in every stack shrink every first layer, which is why the two configurations with kernels (8, 8, 8) save the most.

## Configuration search on the validation split {h=dd53dbcc}
Each point of the chart is one draw of the configuration search, a triple of kernels, a triple of downsampling factors and a seed, plotted with its validation MAE on the horizontal axis and its test MSE on the vertical axis. The star marks the draw kept, the one with the lowest validation MAE.

If validation ranked the draws perfectly, the points would lie on an increasing curve and the star would be the lowest point. The chart shows how far the validation split is from this ideal, and therefore how much of the reported score is due to the luck of the selection.

## Interpretation of the configuration search {h=07ac4eb0}
Validation ranks the draws only roughly. The Spearman rank correlation between validation MAE and test MSE over the 20 draws is 0.47 at 96 steps, 0.19 at 192, 0.57 at 336 and 0.40 at 720. At no horizon does a better validation score reliably predict a better test score, and at 192 steps the ranking on validation carries little information about the test.

The spread of the draws is wide at 720 steps, with test MSE from 0.434 to 0.557; the best N-HiTS draw on test matches N-BEATS, at 0.434, while the selected one does not. The chosen draw is not always the best on test either: at 96 steps the validation choice is also the best test draw, with 0.181 among draws from 0.181 to 0.193, but at 192 steps the chosen draw has a test MSE of 0.265 and the best draw on test 0.246. Reporting the best test draw would amount to selecting on the test set; the chosen value is the only valid out-of-sample number.

## Size and training time by horizon {h=9a7666cc}
The chart shows the number of weights and the training time of the selected networks at each horizon, for 1,000 training steps with batches of 256 on the graphics processing unit of a laptop (Apple M-series). Both quantities matter for deployment: the weights determine memory, the training time determines how often a model can be retrained or searched.

The number of weights grows roughly linearly with the horizon for both networks, since $L = 5H$; the question is how fast. The training time also depends on the batch and on the hardware, so it is comparable across the two networks but not with other studies.

## Interpretation of the cost {h=48a107c7}
N-HiTS grows more slowly with the horizon. At 720 steps it has 7,442,277 weights against 12,967,584 for N-BEATS; at 96 steps the counts are 1,947,138 and 2,413,248. Training is short for both: 12.3 seconds for N-HiTS against 14.4 seconds for N-BEATS at 720 steps.

The search costs more than one network: 20 draws per horizon for N-HiTS and 10 for N-BEATS, each a full training. At these sizes the search is cheap, but the asymmetry of the budgets matters for the comparison, as the next question shows.

## Question for the room #6 {h=e163e690}
A paper reports N-HiTS against N-BEATS, with N-HiTS the best of 20 configurations and N-BEATS a single configuration. The question is whether the comparison is fair.

## Answer #6 {h=9280d968}
Not without care. A larger search gives a better validation score by selection alone, even when the candidates are no better on average, and part of that advantage carries over to the test score when validation and test are correlated. In this chapter N-BEATS received 10 draws of its seed and N-HiTS 20 draws of its settings, so the budgets are unequal as well.

A fair design gives both models the same search budget, the same number of configurations and seeds, and chooses each on validation only. The gap at 96 steps, about 0.006 in MSE, is smaller than the spread of the N-HiTS draws at that horizon, from 0.181 to 0.193, which is the scale on which the effect of the budget operates. In this chapter the larger budget went to N-HiTS, and N-BEATS still has the lower error at three of the four horizons.

## Recap: the ETTm2 case study {h=ed8944f3}
On ETTm2, with the rows, splits and settings of the published experiment, N-HiTS is ahead of N-BEATS only at 96 steps; N-BEATS has the lower MSE at 192, 336 and 720 steps, so the published advantage at long horizons is not reproduced. N-HiTS uses fewer weights, 43 per cent fewer at $H = 720$. Selection on validation is noisy: the test MSE of the N-HiTS draws at 720 steps ranges from 0.434 to 0.557.

The next section adds covariates and a dense encoder, in TiDE.

## @end
On ETTm2 the replication confirms one part of the published claim and not the other. With the same depth, look-back and training, pooling and interpolation save between 19 and 43 per cent of the weights; the test MSE, however, is lower only at 96 steps, and higher by 2.5 to 7.8 per cent at the three longer horizons. The differences in either direction are of the same order as the variation between draws of the configuration search. A long-horizon comparison is therefore a statement about one protocol and one search, and it has to be reported with both.


# TiDE: dense encoder and decoder with covariates
N-BEATS and N-HiTS forecast from the past of the target alone. Many forecasting problems have covariates that are known for the whole horizon, such as the hour, the weekday or a holiday flag, and an architecture that ignores them has to infer the calendar from the window. TiDE, the time-series dense encoder of @DasEtAl2023, keeps the dense layers of N-BEATS and adds these covariates in two places. This section opens with a forecast of TiDE on ETTm2 and then describes its residual block, the feature projection and the dense encoder, the dense and temporal decoders, reversible instance normalisation, the linear model contained in it as a special case, and the published settings.

## A long-horizon forecast of TiDE {h=e784c4cc}
The chart shows a forecast of the oil temperature of ETTm2 over $H = 720$ quarter-hours, 7.5 days, from a look-back of $L = 720$ steps, by the TiDE network of the case study in Section 8. Three curves correspond to three random seeds of the same network, trained with the same data and settings; the observed path is shown for comparison. The forecast origin is 19 December 2017, the origin of the N-HiTS example of Section 5.

The chart is shown before the architecture is defined, so that the structure in the following frames can be related to its output. Two features deserve attention: how closely the three seeds agree, and how the forecast represents the daily cycle over a horizon that contains seven and a half of them.

## Interpretation of the TiDE forecast {h=0228b8a5}
The forecast is a smooth path with a clear daily cycle. TiDE receives calendar features for every step of the horizon, among them the time of day, so the network knows at which hour each of the 720 steps falls and does not have to infer the phase of the cycle from the look-back alone. The three seeds give almost the same path: the randomness of initialisation and batch order changes the forecast very little, in contrast to the wide spread between draws of the N-HiTS search in Section 6.

The forecast is not uniformly accurate. In the second half of the horizon the observed daily peaks are higher than the forecast ones, and the network does not anticipate their rise. The following frames describe the network behind the chart: covariates enter the dense encoder and, step by step, the temporal decoder.

## The TiDE architecture {h=5e9d89b9}
The diagram shows the data flow of TiDE [@DasEtAl2023]. The look-back $\mathbf{y}_{1:L}$ and the covariates $\mathbf{x}_{1:L+H}$, known for the past and for the horizon, enter at the left. The covariates of each step pass through a feature projection; the look-back, the projected covariates and the static attributes are stacked into one vector and encoded by a dense encoder; a dense decoder maps the encoding to one vector per future step; a temporal decoder combines each of these vectors with the projected covariates of the same step and outputs the forecast. A linear map from the look-back to the horizon is added at the end.

Every box of the diagram is built from the same unit, a residual block of dense layers. The covariates known for the horizon enter twice: flattened, in the encoder, where they can influence the whole forecast, and step by step, in the temporal decoder, where the covariate of step $t$ acts directly on the forecast of step $t$.

## The residual block of TiDE {h=5c94effa}
The residual block maps an input $\mathbf{u}$ to

$$ \mathrm{RB}(\mathbf{u}) = \mathrm{LN}\left(\mathrm{Dropout}\left(W_2\, \mathrm{ReLU}(W_1 \mathbf{u} + \mathbf{b}_1) + \mathbf{b}_2\right) + W_s \mathbf{u} + \mathbf{b}_s\right), $$ {#eq:rb}

where $W_1$ is a hidden layer with ReLU, $W_2$ an output layer, $W_s$ a linear skip connection from input to output, LN the layer normalisation of @BaKirosHinton2016, which standardises the output vector across its components, and Dropout the random zeroing of units in training. A block is defined by four hyperparameters: input size, hidden size, output size and dropout rate.

Compared with an N-BEATS block, the TiDE block is shallow, with two layers instead of four, and has a skip connection inside every block. The skip makes the block a perturbation of a linear map: with the hidden path switched off, $\mathrm{RB}$ reduces to a normalised affine function of its input. Depth is obtained by chaining blocks, as in N-BEATS, but the residual path runs through each block rather than through a backcast.

## Feature projection and dense encoder {h=d581c073}
The covariates of each step are first projected to a small dimension,

$$ \tilde{\mathbf{x}}_t = \mathrm{RB}_{\mathrm{proj}}\left(\mathbf{x}_t\right) \in \mathbb{R}^{\tilde r}, \qquad t = 1, \dots, L + H, $$ {#eq:proj}

where $\mathbf{x}_t \in \mathbb{R}^{r}$ are the covariates at step $t$ and $\tilde r < r$ the projected size. The same block is applied at every step, so the projection has the same number of weights whatever the length of the window. The encoder then reads the stacked inputs,

$$ \mathbf{e} = \mathrm{Encoder}\left(\mathbf{y}_{1:L};\, \tilde{\mathbf{x}}_{1:L+H};\, \mathbf{a}\right), $$ {#eq:enc}

where $\mathbf{a}$ are the static attributes of the series, $[\,\cdot\,;\,\cdot\,]$ denotes stacking into one vector, and the encoder is a chain of $n_e$ residual blocks of hidden size $d$.

The projection keeps the input of the encoder small. Without it the encoder would receive $(L + H)\, r$ covariate values; with it, $(L + H)\, \tilde r$. The difference grows with $L + H$ and with the number of covariates, and with it the size of the first layer of the encoder. The encoder itself is the analogue of the hidden part of an N-BEATS block: it compresses the window and the covariates into one vector $\mathbf{e}$.

## Dense decoder and temporal decoder {h=ebda09aa}
The dense decoder maps the encoding to one vector for each step of the horizon,

$$ \mathbf{g} = \mathrm{Decoder}(\mathbf{e}) \in \mathbb{R}^{p H}, \qquad D = \mathrm{Reshape}(\mathbf{g}) = [\mathbf{d}_1, \dots, \mathbf{d}_H] \in \mathbb{R}^{p \times H}, $$ {#eq:dec}

where $p$ is the decoder output size per step. The temporal decoder applies the same residual block at every step and adds a linear map of the look-back,

$$ \hat y_{L+t} = \mathrm{RB}_{\mathrm{temp}}\left(\mathbf{d}_t;\, \tilde{\mathbf{x}}_{L+t}\right) + \left(A\, \mathbf{y}_{1:L}\right)_t, \qquad t = 1, \dots, H, $$ {#eq:tdec}

with $\tilde{\mathbf{x}}_{L+t}$ the projected covariates of step $t$ and $A \in \mathbb{R}^{H \times L}$ the global linear residual.

The two decoders divide the work. The dense decoder produces a description of each future step from the whole window, comparable to the forecast coefficients of an N-BEATS block, with $p$ numbers per step instead of one. The temporal decoder gives the covariates of step $t$ a direct path to the forecast of step $t$: a calendar effect such as the hour of day does not have to pass through the encoder and the decoder, where it would be mixed with all other steps. The linear residual $A\,\mathbf{y}_{1:L}$ provides a baseline that the network corrects.

## Reversible instance normalisation {h=6876c873}
Each input window is standardised by its own statistics,

$$ \tilde y_t = \gamma\, \frac{y_t - \mu}{\sigma} + \beta, \qquad \mu = \frac{1}{L}\sum_{t=1}^{L} y_t, \qquad \sigma^2 = \frac{1}{L}\sum_{t=1}^{L} (y_t - \mu)^2 + \epsilon, $$ {#eq:revin}

where $\gamma$ and $\beta$ are a learned scale and shift and $\epsilon$ a small constant that keeps $\sigma$ away from zero. The network forecasts on this scale, and its output is mapped back with the same statistics,

$$ \hat y_{L+t} = \mu + \sigma\, \frac{\hat{\tilde y}_{L+t} - \beta}{\gamma}. $$

The operation is reversible instance normalisation (RevIN): an instance is one window, and the normalisation is undone at the output. Its purpose is to remove level shifts between training and test windows. A series whose level drifts, such as the oil temperature of ETT, presents the test windows at levels rarely seen in training; after RevIN every window has mean $\beta$ and scale $\gamma$, the network forecasts the shape, and the window supplies the level. The price is that the forecast cannot depart in level from the window unless the shape it predicts does so.

## A linear model as a special case {h=872ce317}
Without hidden layers TiDE is linear. If every residual block is reduced to its skip connection, only the global residual $A\, \mathbf{y}_{1:L}$ and linear maps of the covariates remain, and the forecast is a linear function of the look-back and the covariates. The full network can thus be seen as this linear model plus nonlinear corrections from the dense layers.

@DasEtAl2023 (Appendix A) give a theoretical reason why the linear part is a strong base. For a linear dynamical system, a linear map of a long enough look-back reaches the optimal forecast error as $L$ grows. In practice the dense layers model what the linear part misses, the nonlinear effects and the interactions with covariates, and a linear model of the look-back is the natural benchmark for any network of this family; Chapter 9 examines how often such baselines match deep models.

## The published TiDE settings {h=36c8c8a0}
On the long-horizon benchmark @DasEtAl2023 (Table 8) use a look-back $L = 720$, batches of 512, the MSE loss and a cosine decay of the learning rate, with RevIN and calendar covariates for each step. The hyperparameters differ by data set. For ETTm2 the hidden size is 512, with 2 encoder and 2 decoder blocks, a decoder output size $p = 16$, a temporal decoder with hidden size 128, no dropout and a learning rate of $2.52 \times 10^{-4}$. For ETTh1 the hidden size is 256, with 2 encoder and 2 decoder blocks, $p = 8$, dropout 0.3 and a learning rate of $3.82 \times 10^{-5}$.

The splits for these data sets are 12, 4 and 4 months of 30 days for training, validation and test, the row boundaries of the authors' code. They are the splits of the N-HiTS case study on ETTm2 as well, so that scores of TiDE, N-HiTS and N-BEATS on that data set refer to the same rows and the same test period. The learning rates, which differ by a factor of almost seven between the two data sets, indicate that the settings are the result of a separate search for each data set.

## Question for the room #7 {h=9564ff93}
TiDE receives the hour of day of every target step, N-HiTS only the past values. The question is which of the two can forecast a holiday.

## Answer #7 {h=80db56fe}
Only a model with a holiday covariate. TiDE can, if a holiday flag is among its covariates; the temporal decoder then sees the flag of each target step and can lower the forecast of exactly those steps. The hour of day alone does not help, since a holiday has the same hours as any other day. N-HiTS can only repeat patterns present in its look-back, so a holiday that falls in the horizon is forecast as an ordinary day.

The ETT data have no holiday covariate. Their calendar features are the time of day, the weekday, the day of the month, the month and the week of the year, which describe regular cycles but no irregular events.

## Recap: TiDE {h=5906ec5b}
TiDE is a dense encoder and decoder built from residual blocks. Covariates enter twice: flattened in the encoder, and step by step in the temporal decoder. RevIN lets the window supply the level, and a global linear residual makes a linear model the base of the network.

The next section tests TiDE on the long-horizon benchmark with the published settings of this section.

## @end
TiDE assembles known parts: the residual block @eq:rb, a per-step projection of covariates @eq:proj, a dense encoder and decoder, a temporal decoder @eq:tdec with a direct path for the covariates of each step, the global linear residual and RevIN @eq:revin. Among the three architectures of the chapter it is the only one that can use information about the horizon that the past does not contain, and the only one with a linear model as an explicit special case. Its published settings were tuned separately for each data set, and the forecast of the opening chart hardly depends on the random seed.

# Case study: TiDE on ETTh1 and ETTm2
@DasEtAl2023 report TiDE on the long-horizon benchmark with settings tuned for each data set. This section replicates the experiment on two of their data sets, ETTh1 and ETTm2, with the published hyperparameters, the same rows and splits as the N-HiTS case study, and three random seeds per horizon. It compares the scores with Table 2 of the paper, measures the spread over seeds, and discusses what can and cannot be concluded from a comparison of TiDE with the N-HiTS and N-BEATS results of Section 6.

## TiDE on ETTh1 and ETTm2 by horizon {h=667acc52}
The chart reports the test MSE of TiDE on the standardised scale at the four horizons, 96, 192, 336 and 720 steps, for ETTh1 (hourly, transformer 1) and ETTm2 (quarter-hourly, transformer 2). Each value is the mean over three random seeds; the bars mark the smallest and the largest of the three, and the open markers are the values reported in Table 2 of @DasEtAl2023.

The two data sets differ in difficulty. ETTh1 has larger errors at every horizon, and a horizon of 720 steps covers 30 days on ETTh1 but 7.5 days on ETTm2. The chart asks whether the replication lands on the published values, and whether the seed bars are wide enough to cover the differences.

## Interpretation of the TiDE scores {h=8a7061c3}
On ETTm2 the replication matches Table 2. The MSE is 0.162 at 96 steps against 0.161 reported, and 0.352 at 720 steps against 0.352 reported; at every horizon the difference is at most 0.003. On ETTh1 the replicated values are slightly above the published ones: 0.378 against 0.375 at 96 steps and 0.467 against 0.454 at 720, with differences from +0.003 at 96 steps to +0.013 at 336 and 720.

Seeds move the score little. On ETTm2 at 720 steps the three seeds give an MSE between 0.351 and 0.353, a range of 0.002, much smaller than the differences between architectures discussed below. For TiDE with fixed hyperparameters the seed is therefore a minor source of variation; the larger sources are the protocol and the search, which the replication holds fixed at the published values.

## Scores of TiDE by horizon {h=14f88b0a}
The table collects the scores. On ETTh1 the MSE is 0.378, 0.416, 0.448 and 0.467 at the four horizons, against 0.375, 0.412, 0.435 and 0.454 reported. On ETTm2 the MSE is 0.162, 0.217, 0.270 and 0.352 against 0.161, 0.215, 0.267 and 0.352, and the MAE is 0.252, 0.291, 0.327 and 0.379 against 0.251, 0.289, 0.326 and 0.383. All values are means of three seeds on the standardised scale.

The networks are large. At $H = 720$ the TiDE for ETTm2 has 21,111,574 weights and the one for ETTh1 7,342,090; the difference reflects the hidden size of 512 against 256 and the decoder output per step, $p = 16$ against 8. The rows and splits are those of the N-HiTS case study: the first 20 months, split into 12, 4 and 4 months.

## Comparing TiDE with N-HiTS {h=9a937bf9}
Within one paper, @DasEtAl2023 report N-HiTS on their own splits and look-back, and on ETTm2 at 720 steps their table gives an MSE of 0.401 for N-HiTS against 0.352 for TiDE. Across the two replications of this chapter, on the same rows and the same test months, the MSE at 720 steps is 0.468 for N-HiTS, 0.434 for N-BEATS and 0.352 for TiDE.

The ordering is clear, but it is a comparison under different budgets and specifications and not a test. TiDE uses a look-back of 720 steps, N-HiTS and N-BEATS one of $5H$, which at $H = 720$ is 3,600 steps; TiDE uses calendar covariates and the MSE loss, the other two neither covariates nor the MSE loss; TiDE was run with three seeds of a published configuration, N-HiTS with 20 draws of a search. Benchmark tables routinely mix such protocols: splits, look-back and the handling of the last incomplete batch differ between papers, and a difference between two rows of a table can come from any of them.

## Question for the room #8 {h=5570a00a}
TiDE beats N-HiTS by 0.01 in MSE at one horizon, with three seeds on one data set. The question is what would make the claim credible.

## Answer #8 {h=263a5ee6}
A test with a known error rate. The loss differentials of the two models on the same test windows can be tested as in Chapter 1, with a variance that accounts for the strong serial dependence of overlapping windows; the seed spread of both models has to be reported, not only that of TiDE.

More than one data set is needed as well. The ranking of long-horizon models changes between data sets, so a difference of 0.01 on one data set says little about the architectures in general; the same comparison on several data sets, with a test over data sets, is the stronger design.

## Recap: the TiDE case study {h=e2a20a41}
TiDE is accurate on both ETT data sets. On ETTm2 at 720 steps its MSE is 0.352, exactly the reported value, and on ETTh1 it lies slightly above the reported values. The seed matters little for this dense network. Benchmark numbers depend on the protocol, so splits and look-back must match before two models are compared.

The next section evaluates the three networks on the Romanian load.

## @end
The published TiDE results are reproduced on ETTm2 within 0.003 at every horizon and approached on ETTh1, with differences of up to 0.013, and the spread over seeds is small. On the rows and test months of Section 6, TiDE has a much lower MSE than this chapter's N-HiTS and N-BEATS at 720 steps, but with a different look-back, covariates, loss and search, so the comparison describes two protocols rather than two architectures. A ranking of TiDE against N-HiTS requires the same protocol, a test of the loss differentials and several data sets.

# N-BEATS, N-HiTS and TiDE on the Romanian load
The benchmarks so far are those on which the architectures were published. This section places the three networks in the day-ahead protocol of the course and compares them, on 681 forecast days of the Romanian load, with LightGBM of Chapter 3, the networks of Chapter 6 and the seasonal naive forecast. It reports the accuracy, the setting of the backtest, Diebold–Mariano tests against LightGBM and the stack outputs of the interpretable N-BEATS.

## Day-ahead accuracy on the Romanian load {h=f6e75337}
The chart reports the mean absolute error (MAE) and the root mean squared error (RMSE), in megawatts (MW), of the three networks of this chapter and of the benchmarks over 681 forecast days, from 1 January 2025 to 12 November 2026. Every forecast is issued at 12:00 of the previous day for the 24 hours of the target day. The benchmarks come from Chapters 3 and 6 and are computed on the same origins, so every bar refers to the same 16,344 target hours.

The two measures weight errors differently. The MAE treats all errors proportionally, the RMSE weights large errors more, so a method with rare large misses can be good in MAE and poor in RMSE. A ranking that holds in both measures is more robust than one that holds in one.

## Interpretation of the load accuracy {h=6a3d60cd}
The three networks of this chapter have an MAE of 300 MW for N-BEATS-I, 288 MW for N-HiTS and 348 MW for TiDE. The benchmarks have 292 MW for LightGBM, 295 MW for the RNN of Chapter 6 and 414 MW for the seasonal naive forecast. All three networks beat the seasonal naive forecast; N-HiTS has the lowest MAE of all single models, and TiDE the highest among the networks. In RMSE N-HiTS has 411 MW and LightGBM 414 MW, while the RNN has the lowest RMSE of these models, 393 MW.

The differences between N-HiTS, LightGBM and N-BEATS-I are a few megawatts on an average error near 300 MW. By the Diebold–Mariano test on the daily MAE, N-HiTS and N-BEATS-I are not separated from LightGBM, with $p = 0.679$ and $p = 0.419$; TiDE is less accurate than LightGBM, by 56.2 MW on average, with $p < 0.001$. The average of the three networks has an MAE of 280 MW, 11.5 MW below LightGBM, with $p = 0.137$, so this gain too is not separated from noise by the test.

## The Romanian transmission grid {h=b8839724}
The load is the electricity demand served by the transmission grid, measured hourly and published in the ENTSO-E transparency data. It reflects the activity of households, services and industry and has a strong daily and weekly pattern, with a level that changes with the season and the weather.

Day-ahead load forecasts are operational inputs. The transmission system operator uses them to schedule generation and cross-border exchanges for the next day, and market participants use them to plan their bids. An error of a few hundred megawatts has to be covered by balancing energy, so forecast errors translate into operating costs.

## Setting of the load backtest {h=8791bff0}
The backtest follows the protocol of Chapters 3 to 6. Forecasts are issued at 12:00 of day $d - 1$, so the 24 hours of day $d$ are steps 13 to 36 after the last observation; the networks forecast $H = 48$ steps from a look-back of $L = 168$ hours, one week. The training window slides with a length of 364 days and the networks are refitted every 28 days, 25 refits over the backtest. They are trained on batches of 256 windows, and the last 28 days of each training window serve for validation and early stopping.

N-BEATS-I and N-HiTS forecast from the load alone, with the MAE loss. TiDE receives the calendar covariates of Chapter 6 and is trained with the MSE loss, as in its published setting, while the evaluation uses the MAE. The networks differ widely in size: N-BEATS-I has 13,369,856 weights, N-HiTS 1,194,030 and TiDE 1,268,874.

## Statistical comparison with LightGBM {h=66d0a706}
The comparison uses the loss differential of the daily MAE, $d_t = \mathrm{MAE}_t(\text{network}) - \mathrm{MAE}_t(\text{LightGBM})$, over the 681 days. The Diebold–Mariano statistic divides the mean $\bar d$ by its standard error, estimated with a heteroskedasticity and autocorrelation consistent (HAC) variance with 6 lags, and applies the small-sample correction of @HarveyLeybourneNewbold1997. Since three networks are compared with the same benchmark, the table also reports Bonferroni-corrected $p$-values.

N-BEATS-I has $\bar d = +8.0$ MW, a statistic of +0.81 and $p = 0.419$; N-HiTS $\bar d = -3.3$ MW, $-0.41$ and $p = 0.679$. Neither difference is separated from noise by the test, which does not mean that the networks and LightGBM are equally accurate: a difference of a few megawatts would need a much longer backtest to be detected. TiDE has $\bar d = +56.2$ MW, a statistic of +7.00 and $p < 0.001$, also after the Bonferroni correction, so its lower accuracy is clearly established. The last column compares with the RNN of Chapter 6: N-BEATS-I is 4.4 MW above it, N-HiTS 6.9 MW below and TiDE 52.7 MW above.

## Stack outputs of N-BEATS-I on the load {h=176315c4}
The left panel shows the outputs of the trend and the seasonality stack of N-BEATS-I for the 24 target hours of every forecast day; the right panel shows one week of forecasts from 5 October 2026, with the observed load and the forecasts of the networks and LightGBM.

On the load the decomposition of Section 3 has a natural reading: the seasonality stack should carry the daily profile and the trend stack the level of each day, which moves with the weekday and the season. The chart shows whether the trained network divides the forecast in this way.

## Interpretation of the load stacks {h=77d0f66e}
The seasonality stack draws the daily profile. Its output has a mean range of 1,872 MW over the 24 target hours, with the lowest value at hour 3 and the highest at hour 20, the evening peak of the Romanian load. The trend stack moves the level of the day: averaged over all days its output varies by only 15 MW across the 24 target hours, but the standard deviation of its daily mean across days is 416 MW. Unlike on M4 Hourly, where the trend stack was nearly a constant, here it carries the weekly and seasonal movements of the level.

The week of 5 October 2026 shows how little one week says. Its MAE is 249 MW for LightGBM, 229 MW for N-BEATS-I, 204 MW for N-HiTS and 194 MW for TiDE; TiDE, the least accurate network over 681 days, is the most accurate in this week. A chart of one week illustrates the forecasts; the evidence is the test over all days.

## Question for the room #9 {h=9f27abb0}
TiDE has calendar covariates and N-HiTS has none. The question is on which days TiDE should have the advantage.

## Answer #9 {h=acbc849b}
On days whose profile differs from that of the past week: public holidays and the days around them, and the days of the change between summer and winter time, when the profile shifts by one hour. On such days the look-back of N-HiTS shows a pattern that does not apply, while TiDE can use the calendar of the target day, if the covariate is among its inputs.

The check is simple: compare the daily errors of the two networks on those days only. Since such days are few, a difference on them can be large without moving the average over 681 days much.

## Recap: the load backtest {h=d1463450}
On a single long series the dense networks have MAE values of 300 MW for N-BEATS-I, 288 MW for N-HiTS and 348 MW for TiDE, against 292 MW for LightGBM. None is significantly better than LightGBM, and TiDE is significantly less accurate. The stacks of N-BEATS-I are readable: the daily profile sits in the seasonality stack, the level of the day in the trend stack.

The next section turns to the reading of long-horizon benchmark tables.

## @end
On the day-ahead load the networks of this chapter join the benchmarks of the earlier chapters without overtaking them. N-HiTS has the lowest MAE of the single models, 288 MW, and N-BEATS-I 300 MW, but neither is separated from LightGBM by the Diebold–Mariano test; the average of the three networks, at 280 MW, is not separated either. TiDE, with covariates, is significantly less accurate than LightGBM on this series. The interpretable network decomposes the load forecast into a daily profile and a daily level, and a single week can rank the models in the opposite order of the full backtest.

# Interpretation of long-horizon benchmark tables
Long-horizon architectures are compared in tables with one number per model, data set and horizon. The case studies of this chapter show what such a number contains: a protocol, a search and a draw. This section states what a benchmark table compares and what it hides, and gives rules for a comparison that supports a claim about architectures.

## Content of a benchmark table {h=70fd4657}
A typical table has one number per model, data set and horizon, usually from a single training run on one test split, with no interval. Behind each cell are choices that the table does not show: the splits, the look-back, the standardisation, the test windows, the treatment of the last incomplete batch, and the search budget of each model. Two papers that report the same model on the same data can differ in any of them.

The case study of Section 6 gives a measure of the resulting noise. For N-HiTS on ETTm2 at 96 steps, the test MSE of the 20 draws of the configuration search ranges from 0.181 to 0.193. The gap between the selected N-HiTS and N-BEATS at that horizon, 0.181 against 0.186, is smaller than this range, and the 10 draws of N-BEATS, from 0.181 to 0.191, overlap it. A table that reports one draw of each model cannot show whether such a gap reflects the architecture or the draw.

## Reproduction of a published ranking {h=e19f2eb5}
Table 1 of @ChalluEtAl2023 places N-HiTS ahead of N-BEATS on ETTm2 at all four horizons, with an MSE of 0.401 against 0.411 at 720 steps. The case study of Section 6 follows the protocol of Table A3 of the same paper, with the same rows and splits, and finds N-HiTS ahead only at 96 steps, with 0.181 against 0.186, and behind at 720 steps, with 0.468 against 0.434.

The difference has a plausible source in the structure of the experiment. Each published cell is the result of one configuration search per model and horizon, evaluated on one test period, without a test of the gap. The draws of the search alone produce a wide range: for N-HiTS at 720 steps the test MSE of the 20 draws runs from 0.434 to 0.557, a range several times larger than the published gap of 0.010. Another search under the same protocol can therefore land on either side of N-BEATS.

A ranking in one paper is one outcome of a noisy experiment. It becomes evidence about the architectures when it survives replication under the same protocol, with the spread over draws reported and the differences tested; this replication confirms it at the shortest horizon and does not confirm it at the three longer ones.

## Rules for a fair comparison {h=def0d106}
Four rules follow. First, the same protocol for every model: splits, look-back, scaling and test windows fixed in advance. Second, the same search budget: the same number of configurations and seeds for each model, with the choice made on validation data only. Third, the uncertainty of the score is reported: the spread over seeds, and a test of the loss differentials such as the Diebold–Mariano test of Chapter 1.

Fourth, the comparison spans several data sets, with a correction for multiple comparisons when many cells are tested, and includes simple baselines: a linear model of the look-back and a seasonal naive forecast. Chapter 9 shows how often such baselines match deep models. A claim that one architecture is better than another needs all four; a single table usually provides none of them explicitly.

## Question for the room #10 {h=5df04158}
A table shows model A ahead of model B in 20 of 28 cells, 7 data sets times 4 horizons, one run each. The question is whether A is better than B.

## Answer #10 {h=d69fd64b}
The table does not settle it, because the cells are not independent. The four horizons of one data set share the network design, the training data and the test period, so a model that suits one data set tends to win all its horizons. Counting 20 of 28 as if they were 28 independent trials overstates the evidence; the effective number of independent comparisons is closer to the number of data sets.

A stronger design trains several seeds per cell, tests the loss differentials within each data set, and applies a sign test over the data sets, not over the cells. With seven data sets a sign test can separate A from B only if A wins on nearly all of them, which is one reason why claims of general superiority need many data sets.

## Recap: interpretation of benchmark tables {h=0fa1331e}
A cell of a benchmark table is one draw of a noisy experiment. Protocol and search budget have to be fixed before testing, and seeds, intervals and tests have to be reported with the scores.

The last section asks how AI tools fit into research on these questions.

## @end
A long-horizon benchmark table compresses a protocol, a search and a random draw into one number. On ETTm2 the variation between draws of one model is as large as the gap between two architectures at the shortest horizon. A claim about architectures therefore requires a common protocol, a common search budget, the spread over seeds, tests within and across data sets, and simple baselines, and a table that lacks them supports at most a claim about the reported runs.

# AI for scientific discovery
The chapter closes with an open question raised by its own results and with the place of AI assistants in research on it. The section states the question and the candidate explanations, describes how an assistant can help at each stage of the research, lists what the human has to check, and illustrates the most common error with a constructed example. A project idea and the key takeaways of the chapter follow.

## Open research question {h=4480af3f}
When does the basis of a network matter? The evidence of the chapter is mixed. On M4 Hourly the generic ensemble, with learned bases, has an OWA of 0.371 and the interpretable ensemble, with fixed polynomial and Fourier bases, 0.393: the fixed basis costs a little. On ETTm2 the interpolated outputs of N-HiTS, a fixed basis of hat functions, are ahead of the free outputs of N-BEATS at 96 steps and behind at 192 to 720 steps, with fewer weights at every horizon. On the Romanian load N-HiTS and N-BEATS-I are not separated from LightGBM by the test.

Three candidate explanations are available: the smoothness of the target path over the horizon, which decides whether a basis of slow functions loses information; the number of series and windows available for training, which decides whether a free basis can be learned; and the size of the search over configurations, which differed between the models. An answer requires the same protocol and search budget for each architecture, several seeds and data sets, and a test of each difference.

## AI assistants in the research process {h=d3894244}
An assistant can help at each stage of such a study. In the literature stage a prompt such as "List replications of N-HiTS on ETT with their splits and look-back" produces a candidate list, in which every DOI and arXiv number is checked on Crossref or arXiv, since invented references are a known failure of language models. In the hypothesis and code stage prompts such as "Write N-HiTS with a Fourier forecast head instead of interpolation" and "Add a check that no test window is used for model selection" produce code that tests a variant of the basis and guards the protocol.

In the robustness stage a prompt such as "Which settings of this benchmark could favour N-HiTS?" turns the assistant into a critic of the design, listing choices that a sceptical reader would question. In the report the numbers come from the code and its output files, never from the text of the assistant, which can state a plausible number that no experiment produced.

## Checks by the researcher {h=bf5e1f8e}
Four things remain the responsibility of the researcher. The published specification: layers, widths, kernels, factors and losses are read from the tables of the paper, not from a summary. The data protocol: the splits, and standardisation statistics computed from the training part only. The benchmark: a seasonal naive forecast and a tuned tree model on the same origins.

The fourth is the randomness and the search. The seeds and the draws of the configuration search are reported together with the chosen configuration, so that a reader can judge how much of the result is due to the selection. Each of the four checks corresponds to a difference that the case studies of the chapter found between a published number and its replication or between two draws.

## Exercise: model selection on the test set {h=c97d0f64}
A constructed example shows the most frequent error. An assistant runs the 20 N-HiTS draws on ETTm2 at $H = 192$ and reports the lowest test MSE, 0.246. The check shows that the draw chosen on validation scores 0.265, and that the reported number is the minimum over 20 test scores, a quantity that is biased downwards by construction.

The consequence is a reversed conclusion. N-BEATS, with an MSE of 0.259, would appear beaten by 0.013, while the valid comparison puts it ahead by 0.006. Only the validation choice is a valid out-of-sample number; the minimum over test scores uses the test set for selection and is no longer a test.

## Project idea {h=dc1368b4}
A project can compare interpretable stacks on European loads: N-BEATS-I and N-HiTS on the hourly load of several countries from Energy-Charts, against LightGBM with calendar features on the same rolling origins. The interpretable stacks give a decomposition of each forecast into level, trend and daily cycle that can be compared across countries.

A doctoral extension can design a holiday-aware basis, an extra stack driven by the calendar, and test whether the stack outputs agree with a classical decomposition of the same series. The data are public: the Energy-Charts load, M4 Hourly and ETT.

## Key takeaways {h=019d1b46}
N-BEATS forecasts with dense blocks whose outputs are expansions in a basis, joined by doubly residual stacking of backcasts and forecasts. Fixed polynomial and Fourier bases make its stacks interpretable, but the split between the stacks is learned and not identified. Ensembles are part of the method: on M4 Hourly the median of 36 networks has an OWA of 0.374, and single networks range from 0.431 to 0.601.

N-HiTS adds input pooling and output interpolation for long horizons and needs fewer weights than N-BEATS; on ETTm2, under the published protocol, it is more accurate only at the shortest horizon. TiDE is a dense encoder and decoder that uses covariates known for the horizon, with a linear residual and RevIN as its base; its published results on ETTm2 are reproduced within 0.003. On the day-ahead load none of the three networks is significantly better than LightGBM, and in every comparison the protocol, the search and the draw are part of the result.

## @end
The chapter has shown that stacks of dense layers forecast well when they are given structure: residual stacking, a basis for the output and an ensemble; for long horizons, pooling and interpolation reduce the size of the network. The replications confirm the published results of N-BEATS on M4 Hourly and of TiDE on ETTm2, and the saving in weights of N-HiTS, but not the published advantage of N-HiTS at long horizons; on the day-ahead load none of the networks is significantly better than LightGBM. The replications show how much each number depends on the ensemble, the seed and the configuration search. Whether a fixed basis helps on a given problem remains an empirical question, to be answered with a common protocol, equal search budgets and tests.
