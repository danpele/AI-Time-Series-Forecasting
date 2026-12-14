<!--
Course text of the web version, Chapter 6 (EN). Inserted into the page by latex/build_web_lecture.py.
Format: # section title (introduction), ## slide title {h=hash} (text), @after (text after the live block), ## @end (summary).
Numbered equations: $$ ... $$ {#eq:label}, reference @eq:label. Citations: @Key -> Author (year), [@Key] -> (Author, year).
Current hashes: python3 latex/build_web_lecture.py 6 --hashes
-->

## @intro

@epigraph HochreiterSchmidhuber1997
> Learning to store information over extended time intervals by recurrent backpropagation takes a very long time, mostly because of insufficient, decaying error backflow.

@portrait photos/ch6_hochreiter.jpg | Sepp Hochreiter | Photo: Eulenreich (2015); CC BY-SA 4.0; Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Sepp_Hochreiter.JPG

@text
The LightGBM of Chapter 3 forecasts from a table that the analyst builds by hand: lags, rolling means and calendar fields of each target. A sequence network takes the window of past values itself as input and learns which features of it to use. The choice of lags is thereby removed from the analyst. Networks of this kind include the long short-term memory of @HochreiterSchmidhuber1997 and DeepAR of @SalinasEtAl2020. Whether such a network forecasts better than boosted trees on a given data set is an empirical claim, and this chapter treats it as one.

The first half of the chapter presents the architectures with their equations. A recurrent network applies the same weights at every time step, and its gradient is a product of one Jacobian matrix per step, which shrinks or grows geometrically with the distance in time. The LSTM and the gated recurrent unit replace the recursion by a gated, additive update of a memory; the temporal convolutional network replaces it by dilated causal convolutions whose reach is fixed by the depth. Encoder–decoder models and DeepAR produce a whole horizon step by step, and DeepAR attaches a likelihood to every step, so that its forecasts are sample paths.

The second half tests the models on three data sets, and the results differ by data set. On the Romanian day-ahead load, over 681 forecast days, the pooled LightGBM has a mean absolute error of 292 MW and the three closest networks 295 to 297 MW; no network is significantly better than LightGBM by the Diebold–Mariano test. On the hourly load of 370 electricity customers, DeepAR with the specification of @SalinasEtAl2020 reaches a normalised deviation of 0.074, against the published 0.07, while a global LightGBM reaches 0.062. On the daily sales of 823 M5 products DeepAR has the lowest WRMSSE, 0.910 against 0.962 for the global LightGBM. On the adding problem, a published test of long memory, the temporal convolutional network and the GRU solve the task and the LSTM and the plain recurrent network do not.

@chart load_scores
Mean absolute error (left) and root mean squared error (right), in MW, of nine methods for the Romanian day-ahead load: the seasonal naive forecast, the pooled LightGBM of Chapter 3 and seven networks, over 681 forecast days of 24 hours from 1 January 2025 to 12 November 2026.

@goals
- **Write** the recursion of a recurrent network and derive backpropagation through time.
- **Explain** vanishing and exploding gradients from the product of Jacobian matrices and its bound.
- **State** the LSTM, GRU and TCN equations: gates, cell state, dilated causal convolutions and the receptive field.
- **Specify** DeepAR: the likelihood, the handling of scale, the covariates and ancestral sampling.
- **Test** deep models against strong benchmarks with rolling origins, Diebold–Mariano tests and the spread across random seeds.

@plan
- Neural networks for sequences | The window as input, the multilayer perceptron, training on windows and the limits of a network without a notion of order.
- Recurrent networks and backpropagation through time | The recursion, its gradient as a product of Jacobian matrices, vanishing and exploding gradients, clipping and truncation.
- Gated recurrent networks: LSTM and GRU | Gates, the additive cell state, the gradient along the cell, the GRU and the number of weights.
- Temporal convolutional networks | Causal and dilated convolutions, the receptive field, residual blocks and the comparison with recurrent models.
- Case study: long memory in the adding problem | The stress test of Hochreiter and Schmidhuber with the settings of Bai, Kolter and Koltun, for sequences of 200 steps.
- Encoder–decoder models | A decoder that unrolls the horizon, teacher forcing, exposure bias and the comparison with a direct output layer.
- DeepAR: an autoregressive recurrent network | The factorised likelihood, Gaussian and negative binomial outputs, the scale of each series, covariates and sampled paths.
- Case study: DeepAR on the electricity data | The experiment of Salinas et al. on 370 customers, with a seasonal naive forecast and a global LightGBM as additional benchmarks.
- Deep models against the benchmarks on the Romanian load | Seven networks over 681 forecast days: accuracy, tests against LightGBM, random seeds and the calibration of DeepAR.
- Global deep models: DeepAR on the M5 sales | A count likelihood on 823 products, WRMSSE, the scaled pinball loss and the randomised PIT.
- AI for scientific discovery | The conditions under which a sequence network beats boosted trees, and what the human checks in a claim from a single training run.

## Today's question {h=7a7843ef}
Chapter 3 turned each series into a table of lags, rolling means and calendar features and fitted LightGBM to it. The features were chosen by the analyst, and the quality of the forecast depended on that choice. A sequence network removes this step: it reads the recent history of the series as an ordered sequence and learns its own features from it. The question of the chapter is whether networks of this kind forecast better than the feature table with boosted trees.

The chapter answers in two stages. It first presents the architectures, each with its equations: recurrent networks, gated cells, temporal convolutions and DeepAR. It then tests every model on real data, the Romanian load, the load of 370 electricity customers and the M5 sales, against the two benchmarks of the earlier chapters, the seasonal naive forecast and the LightGBM of Chapter 3.

## Roadmap of the chapter {h=0c56577a}
Sections 1 to 4 build the architectures for sequences. Section 1 defines the problem and shows where the multilayer perceptron falls short; Section 2 introduces the recurrent network and the gradient problem of backpropagation through time; Section 3 presents the LSTM and the GRU, and Section 4 the temporal convolutional network. Section 5 is a case study that compares these architectures on the adding problem, a task built to test long memory, and Section 6 turns to encoder–decoder models, which produce a whole horizon.

Sections 7 and 8 treat a probabilistic global model. DeepAR is specified in Section 7 through its likelihood, its handling of scale, its covariates and its sampling scheme, and Section 8 replicates its electricity experiment. Sections 9 and 10 evaluate the models with the protocols of Chapters 1 to 4, on the rolling origins of the Romanian load and on the M5 test period. Section 11 discusses the open question of the chapter and the place of AI tools in research on it.

## Prerequisites for Today (1/2) {h=19a4724d}
The load forecasts follow the day-ahead protocol of Chapter 1: a forecast is issued at 12:00 of day $d-1$ for the 24 hours of day $d$, at rolling origins, with a sliding training window of 364 days and a refit every 28 days. The networks of this chapter are placed in the same protocol, so that their errors are comparable, origin by origin, with those of the earlier chapters.

Two models of Chapter 3 serve as benchmarks: the pooled LightGBM, one model for the 24 target hours of the load, and the global LightGBM, one model for all products of the M5 data. From Chapter 4 the chapter uses the tools for probabilistic forecasts, quantiles, sample paths, the CRPS, coverage and PIT histograms, as well as networks with a distributional output and the negative binomial law for counts.

## Prerequisites for Today (2/2) {h=6e3fc09d}
The chapter assumes the basics of feed-forward networks: layers, activation functions, backpropagation, stochastic gradient descent, validation and early stopping. They are recalled briefly in Section 1, in the notation used later. On the statistical side it assumes maximum likelihood estimation, with the negative log-likelihood used as a training loss.

Forecasts are compared as in Chapter 1, through loss differentials and the Diebold–Mariano (DM) test. The chapter covers the recurrent and convolutional architectures and DeepAR in detail; a wider survey of deep forecasters is given in ATS, Chapter 12.

## Learning outcomes {h=4c38a7c1}
The first outcomes concern the models. A reader should be able to write the recursion of a recurrent network, derive its gradient by backpropagation through time, and explain from the product of Jacobian matrices why that gradient vanishes or explodes. The LSTM, GRU and TCN equations follow: gates, the cell state, dilated causal convolutions and the receptive field.

The remaining outcomes concern DeepAR and evaluation. DeepAR is specified by its likelihood, its scale handling, its covariates and ancestral sampling. A deep model is then tested against strong benchmarks on rolling origins, with DM tests and with the spread of the results across random seeds, since a network trained twice gives two different forecasts.

## Data used in this chapter {h=237d43dd}
Four data sets carry the chapter. The Romanian hourly electricity load from 1 January 2023, from Energy-Charts (Fraunhofer ISE) and the ENTSO-E transparency data, is used for every network and for the backtest, with 681 forecast days from 1 January 2025 to 12 November 2026. The hourly load of 370 customers in 2014, from the UCI Machine Learning Repository [@Trindade2015], is the data set of the DeepAR case study.

The M5 sales of store CA_1 and department FOODS_3, 823 products with daily unit sales, serve DeepAR on counts. The adding problem, with sequences of 200 steps in the design of @HochreiterSchmidhuber1997, is simulated; it isolates one property, the length of the memory of a network.

# Neural networks for sequences
The section states the forecasting problem of a sequence network, a map from a window of past values to the forecasts of the horizon, and recalls the simplest network that can be used for it, the multilayer perceptron. It describes how training examples are cut from one series and which rules keep the training free of leakage. The section ends with the reasons why a perceptron on a stacked window is a poor model of a sequence, which motivate the architectures of the following sections.

## Feature tables and sequence models {h=38111637}
In Chapter 3 each row of the training table described one target by its lags, rolling means and calendar fields, and the analyst decided which lags entered. A sequence network receives the window itself,

$$ \hat{\mathbf{y}}_{t+1:t+H} = g_\theta\left(\mathbf{x}_{t-L+1}, \dots, \mathbf{x}_t\right), $$ {#eq:seqmap}

where $\mathbf{x}_s$ contains the series and its covariates at time $s$, $L$ is the length of the input window, $H$ the forecast horizon and $g_\theta$ a network with weights $\theta$.

The window is an ordered object: the value one hour ago and the value one week ago play different roles, and neighbouring values are strongly related. The question of the section is which form $g_\theta$ must have to make use of this order. The answer determines how many weights the network needs, how far back it can relate the forecast to the input, and how its gradient behaves in training.

## A week of day-ahead forecasts by neural networks {h=116b6f73}
The chart shows one week of day-ahead forecasts of the Romanian load, from 5 October 2026 to 11 October 2026, together with the observed load. Each day is forecast at 12:00 of the previous day. The forecasts come from the LightGBM of Chapter 3 and from three networks, the LSTM, the TCN and DeepAR, which are defined in Sections 3, 4 and 7.

The chart is an illustration of what the models produce before any of them is defined. It shows whether the forecasts reproduce the daily profile and the difference between working days and the weekend, and at which hours they depart from the observations.

## Interpretation of the week of forecasts {h=b50a514e}
All forecasts follow the daily and the weekly cycle of the load, which ranges between 3803 and 6982 MW in this week. The mean absolute error (MAE) of the week is 249 MW for LightGBM, 320 MW for the LSTM, 308 MW for the TCN and 278 MW for DeepAR. The seasonal naive forecast, the load of the same hour one week earlier, has the lowest error of the week, 224 MW.

A single week cannot rank the models. Its 168 hours are strongly dependent, and a week that resembles the previous one favours the seasonal naive forecast. Section 9 compares the models on 681 forecast days, where the seasonal naive forecast is far behind every other method.

## Recurrent networks in forecasting {h=46fece92}
The models of the chapter have a long history. Backpropagation, the algorithm that computes the gradient of a network, was popularised by @RumelhartHintonWilliams1986, and the simple recurrent network was introduced by @Elman1990. The long short-term memory of @HochreiterSchmidhuber1997, co-authored by Jürgen Schmidhuber, shown in the photograph, addressed the difficulty of learning dependences over many time steps.

In forecasting, recurrent networks became prominent with two results. The winning method of the M4 competition combined exponential smoothing with an LSTM [@Smyl2020], and DeepAR of @SalinasEtAl2020 was developed for retail demand. The surveys of @HewamalageBergmeirBandara2021 and @BenidisEtAl2022 review recurrent networks and deep learning for time series forecasting.

## The multilayer perceptron {h=78c0088e}
A network with one hidden layer of $n$ units maps an input $\mathbf{x} \in \mathbb{R}^d$ to a forecast through

$$ \mathbf{h} = \varphi\left(W^{(1)} \mathbf{x} + \mathbf{b}^{(1)}\right), \qquad \hat{\mathbf{y}} = W^{(2)} \mathbf{h} + \mathbf{b}^{(2)}, $$

where $\mathbf{h} \in \mathbb{R}^n$ are the hidden units, $W^{(1)}, W^{(2)}$ the weight matrices, $\mathbf{b}^{(1)}, \mathbf{b}^{(2)}$ the bias vectors, and $\varphi$ an activation applied to each unit, here $\varphi(u) = \max(u, 0)$. The multilayer perceptron (MLP) composes several hidden layers in the same way.

The hidden layer computes $n$ nonlinear features of the input, and the output layer is a linear regression on them. To forecast with an MLP, the $L$ values of the window are stacked in one vector $\mathbf{x}$. Each position of the window then becomes a separate input coordinate, and the network treats the stacked window as it would treat any other vector of features.

## Training a network {h=540ed0cc}
The weights are estimated by minimising the empirical risk over the $N$ training windows,

$$ \hat\theta = \arg\min_\theta \frac{1}{N} \sum_{i=1}^{N} \ell\left(\mathbf{y}_i, g_\theta(\mathbf{x}_i)\right), $$

where the loss $\ell$ is the squared error for the point networks of this chapter and a negative log-likelihood for DeepAR. Stochastic gradient descent replaces the full sum by a batch $B$ of examples and moves the weights against the gradient of the batch, $\theta \leftarrow \theta - \eta\, |B|^{-1} \sum_{i \in B} \nabla_\theta\, \ell(\mathbf{y}_i, g_\theta(\mathbf{x}_i))$, with learning rate $\eta$.

Adam [@KingmaBa2015] rescales each coordinate of the step by running moments of the gradient, so that weights with small or noisy gradients are not updated at the same rate as the others. Early stopping ends the training when the loss on a set of validation windows stops falling. The number of passes over the data is therefore a fitted quantity, chosen on data, and it is subject to the same leakage rules as the weights.

## Windows as training examples {h=8c8e9ab1}
One series gives many training examples: every origin $t$ of the training range defines an input $(\mathbf{x}_{t-L+1}, \dots, \mathbf{x}_t)$ and a target $(y_{t+1}, \dots, y_{t+H})$. In the load backtest of this chapter the window has $L = 168$ hours, and the targets are the steps 13 to 36 after the last observed hour, which are the 24 hours of the next day when the last observation is that of 11:00 to 12:00. Each fit uses 7 826 training windows and 672 validation windows.

The validation windows are the latest ones: their targets lie in the last 28 days of the training window, and the training targets end before the first validation target. A random split would place neighbouring, overlapping windows on both sides and make the validation loss look better than the loss on new data. The inputs are standardised with the mean and the standard deviation of the training window only.

## Limits of the MLP on a window {h=af337678}
In the first layer of an MLP each lag has its own column of weights: with $p$ covariates per step, $W^{(1)}$ has $n \times L(1+p)$ entries. The MLP of the load backtest of Section 9 has 188 568 weights, most of them in $W^{(1)}$. The number of weights grows in proportion to the window length.

The MLP also has no notion of order. Permuting the inputs and the columns of $W^{(1)}$ in the same way gives the same model, so nothing in the architecture says that adjacent hours are related, and a pattern learned at one lag is not transferred to another. The input length is fixed as well; a longer window requires a new and larger network. Sequence models avoid these limits by sharing weights across time: recurrent networks in Section 2 and convolutions in Section 4.

## Question for the room {h=925abcf3}
A network is trained on the windows of 2025, and its inputs are standardised with the mean of 2025 and 2026 together. The question is whether the backtest of 2026 is still valid.

## Answer {h=ea58c45d}
No. The mean of 2026 is not known at the forecast origins of 2026, so a standardisation that uses it gives the network information from the test period. The scaling constants are parameters of the model, and like the weights they have to be fitted on the training window.

The same rule holds for early stopping and for model selection: the stopping epoch and the chosen architecture are fitted quantities, and they may use only data that precede the forecast origin.

## Recap: neural networks for sequences {h=4bb16665}
A sequence network maps a window of the series to a forecast of the horizon and is trained on all windows of the training range. The MLP can do this only by treating the window as an unordered vector, with one column of weights per lag.

The next section introduces a model that shares its weights across time, the recurrent network, and examines the gradient through which it learns.

## @end
The forecasting problem of this chapter is the map @eq:seqmap from a window to a horizon. Its training is ordinary empirical risk minimisation, with the additional rule that scaling constants, the stopping epoch and the architecture are fitted before each forecast origin. The MLP solves the problem with a separate weight for every lag and hidden unit, and the remaining architectures differ in how they share weights across time.

# Recurrent networks and backpropagation through time
A recurrent network reads the window one step at a time and keeps a state that summarises what it has read. This section opens with a measurement on the load, the size of the gradient that reaches earlier states, then defines the network and derives the gradient by backpropagation through time. The derivation explains the measurement: the gradient is a product of one Jacobian matrix per step and changes geometrically with the distance.

## Gradient norms through time {h=b9d39664}
The chart measures how strongly the training loss depends on the earlier states of a recurrent network. For networks of 64 units on the load, with a window of 168 hours, it plots the norm of the gradient of the loss with respect to the hidden state $k$ steps before the end of the window, divided by the norm at the last state. The left panel is computed at initialisation and the right panel after training; the three curves are the plain recurrent network (RNN), the LSTM and the GRU, defined in this section and the next.

The vertical axis is logarithmic, so a geometric decay appears as a straight line and its slope is the rate of decay per step. A value of $10^{-4}$ at a given lag means that a change of the state at that lag moves the loss ten thousand times less than the same change at the last step, and the weights receive a correspondingly small learning signal from that part of the window.

## Interpretation of the gradient norms {h=1185db8e}
The gradient shrinks geometrically with the distance, as the straight lines on the logarithmic scale show. At initialisation the decay is fast for all three networks: 24 steps back, the relative norm is $8.2 \times 10^{-7}$ for the RNN, $7.7 \times 10^{-6}$ for the LSTM and $1.2 \times 10^{-5}$ for the GRU. An untrained network of any of the three kinds starts with a memory of a few hours.

Training lengthens the reach. After training, the relative norm 24 steps back is $5.3 \times 10^{-2}$ for the RNN, $2.2 \times 10^{-2}$ for the LSTM and $3.6 \times 10^{-1}$ for the GRU, so the previous day contributes to the gradient. At 167 steps back the values are $2.6 \times 10^{-11}$, $2.1 \times 10^{-9}$ and $1.3 \times 10^{-4}$: the inputs of a week ago barely influence the weights, also for the gated networks. The rest of the section derives where the geometric decay comes from.

## The recurrent network {h=1549c177}
The recurrent neural network (RNN) of @Elman1990 processes the window by the recursion

$$ \mathbf{h}_t = \tanh\left(W \mathbf{x}_t + U \mathbf{h}_{t-1} + \mathbf{b}\right), \qquad \mathbf{h}_0 = \mathbf{0}, $$ {#eq:rnn}

where $\mathbf{x}_t \in \mathbb{R}^p$ is the input at step $t$ and $\mathbf{h}_t \in \mathbb{R}^n$ the hidden state. The matrices $W \in \mathbb{R}^{n \times p}$ and $U \in \mathbb{R}^{n \times n}$ and the bias $\mathbf{b} \in \mathbb{R}^n$ are the same at every step.

Two consequences follow from the sharing of weights. The state $\mathbf{h}_t$ summarises the inputs $\mathbf{x}_1, \dots, \mathbf{x}_t$ in $n$ numbers, and the number of weights does not depend on the length of the window, in contrast to the MLP. A reader familiar with state-space models will recognise the structure: @eq:rnn is a nonlinear state equation, with a deterministic state and no innovation term. All the information about the past that the forecast can use must pass through $\mathbf{h}_t$.

## Forecasting with a recurrent encoder {h=0f831318}
To forecast, the state after the $L$ steps of the window is passed to an output layer,

$$ \hat{\mathbf{y}} = V\, \varphi\left(A\, [\mathbf{h}_L;\, \mathbf{c}] + \mathbf{a}\right) + \mathbf{v}, $$

where $\mathbf{c}$ contains the covariates of the target hours, which are known in advance, $[\,\cdot\,;\,\cdot\,]$ denotes stacking, and $A, \mathbf{a}, V, \mathbf{v}$ are the weights of the output layers. The recurrent part acts as an encoder of the window, and the output layer combines the encoded past with what is known about the target day.

The output has 24 components, one for each target hour, so the network follows the direct multi-output strategy of Chapter 3: all hours are forecast in one pass, without feeding forecasts back. The covariates in this chapter are the hour of the day, as a sine and a cosine, the weekday, a public holiday indicator and annual Fourier terms, the calendar information that the LightGBM of Chapter 3 also receives.

## Backpropagation through time (1/2) {h=35273cb7}
The loss $\ell = \ell(\mathbf{y}, \hat{\mathbf{y}})$ is computed at the end of the window and depends on the weights through $\mathbf{h}_L$. Since the same matrix $U$ acts at every step, its gradient collects one contribution per step,

$$ \frac{\partial \ell}{\partial U} = \sum_{t=1}^{L} \frac{\partial \ell}{\partial \mathbf{h}_L}\, \frac{\partial \mathbf{h}_L}{\partial \mathbf{h}_t}\, \frac{\partial^{+} \mathbf{h}_t}{\partial U}, $$ {#eq:bptt}

where $\partial^{+} \mathbf{h}_t / \partial U$ is the derivative of step $t$ with $\mathbf{h}_{t-1}$ held fixed. Term $t$ of the sum is the effect that the use of $U$ at step $t$ has on the final loss.

The computation is called backpropagation through time (BPTT). It is ordinary backpropagation applied to the network unrolled over the $L$ steps, a deep network with $L$ layers that share their weights [@Werbos1990]. The factor that distinguishes the terms of @eq:bptt is $\partial \mathbf{h}_L / \partial \mathbf{h}_t$, the sensitivity of the last state to the state at step $t$; the chart at the opening of the section plotted the norm of the gradient that this factor carries back.

## Backpropagation through time (2/2) {h=18fca7d6}
By the chain rule the state-to-state derivative is a product of the Jacobian matrices of the single steps,

$$ \frac{\partial \mathbf{h}_L}{\partial \mathbf{h}_t} = \prod_{s=t+1}^{L} J_s, \qquad J_s = \frac{\partial \mathbf{h}_s}{\partial \mathbf{h}_{s-1}} = \mathrm{diag}\left(1 - \mathbf{h}_s^{2}\right) U . $$ {#eq:jac}

The diagonal factor is the derivative of $\tanh$ evaluated at each unit, $1 - h^2$, which lies between 0 and 1.

The norm of a product is at most the product of the norms, which gives the bound

$$ \left\| \frac{\partial \mathbf{h}_L}{\partial \mathbf{h}_t} \right\| \le \prod_{s=t+1}^{L} \|J_s\| \le \left(\gamma\, \sigma_{\max}(U)\right)^{L - t}, $$ {#eq:bound}

where $\sigma_{\max}(U)$ is the largest singular value of $U$ and $\gamma$ bounds the derivative of the activation, with $\gamma = 1$ for $\tanh$. The bound is geometric in the distance $L - t$: each additional step multiplies it by the same factor.

## Vanishing and exploding gradients {h=af057f03}
If $\gamma\, \sigma_{\max}(U) < 1$, the bound @eq:bound decays exponentially in $L - t$, and the terms of @eq:bptt that belong to distant steps become negligible. The gradient is then dominated by the recent steps, and distant inputs stop influencing the weights. This is the vanishing gradient analysed by @BengioSimardFrasconi1994. The opposite case, an exploding gradient, is possible only when $\gamma\, \sigma_{\max}(U) > 1$ [@PascanuMikolovBengio2013]; the update then jumps and the loss diverges. Yoshua Bengio, shown in the photograph, is a co-author of both analyses.

The condition for vanishing is sufficient and not necessary. In the RNN of the load, $\sigma_{\max}(U)$ is 1.10 at initialisation and 1.50 after training, above 1 in both cases, and the gradient still decays geometrically. The reason is the diagonal factor of @eq:jac: units that are saturated, with $h$ close to $\pm 1$, have $1 - h^2 \approx 0$ and shrink the product whatever the size of $U$.

## Worked example: the scalar recursion {h=d93789c9}
The mechanism is visible in one unit without activation, $h_t = w\, h_{t-1} + x_t$, for which $\partial h_L / \partial h_t = w^{L-t}$. With $w = 0.9$ the factor is $0.9^{24} = 0.080$ after 24 steps and $0.9^{168} = 2.1 \times 10^{-8}$ after 168 steps. With $w = 1.1$ it is $1.1^{24} = 9.8$ after 24 steps and $1.1^{168} = 9.0 \times 10^{6}$ after 168 steps.

Only $w = 1$ keeps a gradient of constant size. A weight slightly below 1 erases the dependence on distant inputs and a weight slightly above 1 amplifies it without limit. For hourly data the weekly dependence lies 168 steps away, a distance at which both effects are extreme. The LSTM of the next section is built around a recursion whose factor can stay close to 1.

## Gradient clipping and truncation {h=589aa284}
Two standard techniques deal with the practical side of the problem. Gradient clipping [@PascanuMikolovBengio2013] rescales the gradient of the batch when its norm exceeds a threshold $c$,

$$ \mathbf{g} \leftarrow \mathbf{g}\, \min\left(1, \frac{c}{\|\mathbf{g}\|}\right), $$

which leaves the direction of the step unchanged and limits its length when the gradient explodes. The point networks of this chapter use $c = 1$. Truncated BPTT cuts the product of Jacobians after $\tau$ steps; it is cheaper, and it makes the network blind to dependences longer than $\tau$.

Neither technique repairs vanishing gradients. Clipping acts only on gradients that are too large, and truncation removes distant terms altogether. A learning signal from distant steps requires a different recursion, which is the subject of Section 3.

## Question for the room #2 {h=b9adf679}
A recurrent network has $\sigma_{\max}(U) = 0.8$, and the task depends on an input 50 steps back. The question is by what factor, at most, the gradient of that input is scaled.

## Answer #2 {h=237561ec}
By $0.8^{50} \approx 1.4 \times 10^{-5}$, the bound $(\gamma\, \sigma_{\max})^{L-t}$ of @eq:bound with $\gamma = 1$. A contribution of this size is lost in the noise of the batch gradient, which is dominated by the recent steps.

A larger learning rate does not help. It multiplies all terms of the gradient by the same factor, so the contributions of the recent steps would make the training diverge long before the distant one became effective.

## Recap: recurrent networks {h=71cdc638}
A recurrent network applies one set of weights at every step, and its state $\mathbf{h}_t$ carries the past. BPTT multiplies one Jacobian per step, so gradients vanish or explode geometrically with the distance. On the load the gradient is local: after training, the gradient of the RNN 167 steps back is $2.6 \times 10^{-11}$ of its norm at the last step.

The next section presents a recursion with an additive memory, the LSTM, and its simplification, the GRU.

## @end
The recurrent network solves the two structural problems of the MLP, the number of weights and the missing notion of order, and introduces a new one. Its gradient with respect to an input $k$ steps back contains a product of $k$ Jacobian matrices, @eq:jac, bounded by @eq:bound, and in practice the product decays. The memory of a trained recurrent network is therefore an empirical quantity that has to be measured, as in the chart of this section.

# Gated recurrent networks: LSTM and GRU
The LSTM changes the recursion so that the memory is updated by addition and controlled by gates. This section opens with an experiment on the length of the input window, then gives the equations of the LSTM, shows why the gradient along its cell state avoids the product of weight matrices, and presents the GRU as a cell with two gates. A count of weights closes the section, because comparisons between architectures depend on it.

## Validation error against the length of the input window {h=06006c0d}
The experiment asks how much history a recurrent network needs for the day-ahead load. The RNN, the LSTM and the GRU are trained with input windows of 24, 48, 96, 168 and 336 hours, and the chart gives their day-ahead MAE on 56 validation days, the 56 days before the first forecast origin of the backtest. The training targets are the same for every window length, so only the input changes.

Each point is the mean over three random seeds, and the bars mark the smallest and the largest of the three values. The bars matter for the reading: a difference between two window lengths is informative only if it is large relative to the spread across seeds at each length.

## Interpretation of the input-length experiment {h=19f06ad7}
The input length changes the error little. With a window of 24 hours the mean validation MAE is 307 MW for the RNN, 331 MW for the LSTM and 311 MW for the GRU. With 168 hours, when the load of the same weekday enters the window, the values are 304, 321 and 316 MW, and with 336 hours they are 303, 319 and 319 MW. The lowest mean error is reached at 96 hours by the RNN and the LSTM and at 24 hours by the GRU. These differences are within the spread of the seeds: the bars of neighbouring window lengths overlap, so the experiment does not separate one window length from the next.

The explanation lies in the calendar inputs, which carry the weekly pattern. The weekday and the hour of each target are given to the network, and with them a window of one day is nearly as informative as a window of a week. The result agrees with the gradient measurements of Section 2, where the inputs at the far end of a week-long window received little learning signal. The spread across seeds visible in this chart returns as a theme in Section 9.

## The long short-term memory {h=54a94918}
@HochreiterSchmidhuber1997 proposed a memory cell whose state is carried forward by addition, so that the error can flow back through the cell without decay. Sepp Hochreiter, shown in the photograph, is a co-author of the cell. The forget gate, added by @GersSchmidhuberCummins2000, lets the cell reset its state when the stored information is no longer needed.

The long short-term memory (LSTM) used today is the version with the forget gate, studied in a large comparison of variants by @GreffEtAl2017. Its principle is that gates, vectors of numbers between 0 and 1 computed from the current input and the previous state, decide what is stored in the memory, what is kept and what is read out.

## LSTM: the gates (1/2) {h=25b98362}
The LSTM has three gates, each a vector in $(0,1)^n$:

$$ \mathbf{i}_t = \sigma\left(W_i \mathbf{x}_t + U_i \mathbf{h}_{t-1} + \mathbf{b}_i\right), \quad \mathbf{f}_t = \sigma\left(W_f \mathbf{x}_t + U_f \mathbf{h}_{t-1} + \mathbf{b}_f\right), \quad \mathbf{o}_t = \sigma\left(W_o \mathbf{x}_t + U_o \mathbf{h}_{t-1} + \mathbf{b}_o\right), $$ {#eq:gates}

where $\sigma(u) = 1/(1 + e^{-u})$ is the logistic function applied to each unit. The vector $\mathbf{i}_t$ is the input gate, $\mathbf{f}_t$ the forget gate and $\mathbf{o}_t$ the output gate, and each gate has its own weights $W_\cdot$, $U_\cdot$ and $\mathbf{b}_\cdot$.

Each gate has the form of the recursion @eq:rnn with the logistic function in place of $\tanh$, so it is a small recurrent layer of its own. A gate is used by multiplying another vector unit by unit: where the gate is near 0 the unit is blocked, and where it is near 1 the unit passes. Since the gates depend on $\mathbf{x}_t$ and $\mathbf{h}_{t-1}$, the network decides at every step, and for every unit, how to treat its memory.

## LSTM: cell state and output (2/2) {h=3357352e}
The cell first computes candidate values, $\tilde{\mathbf{c}}_t = \tanh(W_c \mathbf{x}_t + U_c \mathbf{h}_{t-1} + \mathbf{b}_c)$, again a recurrent layer of the form @eq:rnn. The cell state is then updated additively and read out through the output gate:

$$ \mathbf{c}_t = \mathbf{f}_t \odot \mathbf{c}_{t-1} + \mathbf{i}_t \odot \tilde{\mathbf{c}}_t, \qquad \mathbf{h}_t = \mathbf{o}_t \odot \tanh(\mathbf{c}_t), \qquad \mathbf{c}_0 = \mathbf{0}, $$ {#eq:lstm}

where $\odot$ is the product unit by unit.

The three gates have distinct roles. The forget gate $\mathbf{f}_t$ is the share of the old memory that is kept, the input gate $\mathbf{i}_t$ the share of the candidate that is written, and the output gate $\mathbf{o}_t$ the share of the memory shown to the next layer. The LSTM thus has two states: the cell state $\mathbf{c}_t$, which is the memory, and the hidden state $\mathbf{h}_t$, which is its gated read-out and the input of the gates at the next step.

## Gradient flow through the cell state {h=ac3f33a4}
The update @eq:lstm contains a direct path from $\mathbf{c}_{t-1}$ to $\mathbf{c}_t$, with

$$ \frac{\partial \mathbf{c}_t}{\partial \mathbf{c}_{t-1}} = \mathrm{diag}(\mathbf{f}_t) + \text{terms through } \mathbf{h}_{t-1} . $$ {#eq:cellgrad}

On this path there is no weight matrix and no derivative of an activation, the two factors that made the product @eq:jac shrink. Over $k$ steps along the direct path the gradient is multiplied by $\prod_{s=t+1}^{t+k} \mathrm{diag}(\mathbf{f}_s)$, so a unit whose forget gate stays near 1 keeps its gradient over many steps.

The cell of 1997 had no forget gate, which corresponds to $\mathbf{f}_t = \mathbf{1}$; its gradient along the cell was constant, the constant error carousel of @HochreiterSchmidhuber1997. With a forget gate the factor is learned. A long memory is therefore possible in an LSTM, and it is not guaranteed: it requires that training drives the forget gates of some units close to 1, and the measurements of Section 2 show that on the load this happens only to a limited extent.

## Worked example: the forget gate and the memory {h=15dfa0ee}
Consider a unit with a constant forget gate $f$: after $k$ steps the stored value, and the gradient along the cell, is scaled by $f^k$. If the input of the forget gate is 2, then $f = \sigma(2) = 0.881$ and $f^{168} = 5.5 \times 10^{-10}$, so nothing of a value stored a week earlier is left. If the input is 5, then $f = \sigma(5) = 0.9933$ and $f^{168} = 0.32$: a third of the value survives the week.

The example shows how sensitive the length of the memory is to the forget gate near 1, and why the initialisation matters. A positive bias of the forget gate starts the cell with a long memory [@GersSchmidhuberCummins2000], which training can shorten where the data require it. DeepAR sets this bias to 1 [@SalinasEtAl2020].

## The gated recurrent unit {h=895e6ab1}
The gated recurrent unit (GRU) of @ChoEtAl2014 has two gates and no separate cell:

$$ \begin{aligned} \mathbf{z}_t &= \sigma\left(W_z \mathbf{x}_t + U_z \mathbf{h}_{t-1} + \mathbf{b}_z\right), \qquad \mathbf{r}_t = \sigma\left(W_r \mathbf{x}_t + U_r \mathbf{h}_{t-1} + \mathbf{b}_r\right), \\ \tilde{\mathbf{h}}_t &= \tanh\left(W_h \mathbf{x}_t + U_h (\mathbf{r}_t \odot \mathbf{h}_{t-1}) + \mathbf{b}_h\right), \qquad \mathbf{h}_t = \mathbf{z}_t \odot \mathbf{h}_{t-1} + (1 - \mathbf{z}_t) \odot \tilde{\mathbf{h}}_t . \end{aligned} $$ {#eq:gru}

Here $\mathbf{z}_t$ is the update gate, $\mathbf{r}_t$ the reset gate and $\tilde{\mathbf{h}}_t$ the candidate state.

The update gate plays the roles of the forget and input gates of the LSTM together: the share $\mathbf{z}_t$ of the old state is kept and the share $1 - \mathbf{z}_t$ is replaced by the candidate, so the two shares are tied. The reset gate controls how much of the old state enters the candidate. The state update is additive as in the LSTM, with the direct path $\partial \mathbf{h}_t / \partial \mathbf{h}_{t-1} = \mathrm{diag}(\mathbf{z}_t) + \dots$, and the argument of @eq:cellgrad applies with $\mathbf{z}_t$ in place of $\mathbf{f}_t$.

## Number of weights {h=67ca9a9f}
Each gate or candidate of a recurrent cell has one block of weights, a matrix $W$ of size $n \times p$, a matrix $U$ of size $n \times n$ and a bias of length $n$, in total

$$ n\,(n + p) + n $$

weights for $n$ hidden units and $p$ inputs per step. The RNN has one block, the GRU three and the LSTM four, so with the same $n$ the LSTM has four times the weights of the RNN.

With $n = 64$ and $p = 15$, one block has 5 120 weights; the GRU cell has $3 \times 5\,120 = 15\,360$ and the LSTM cell $4 \times 5\,120 = 20\,480$. A comparison of architectures at the same number of units therefore favours the gated cells in capacity. Comparisons at equal size give the simpler cells more units, as in the case study of Section 5.

## Question for the room #3 {h=14c9c006}
An LSTM is trained on windows of 168 hours, and its forget gates settle near 0.9. The question is how far back its memory reaches.

## Answer #3 {h=74c22bc3}
About 20 to 40 steps. Since $0.9^{22} \approx 0.1$, a tenth of a stored value is left after 22 steps, and since $0.9^{168} \approx 2 \times 10^{-8}$, nothing of last week is left at the end of the window.

The length of the window does not determine the length of the memory. An LSTM of this kind can represent the weekly pattern only through its calendar inputs, the weekday and the hour, which are given at every step.

## Recap: LSTM and GRU {h=212f22f9}
The cell state of the LSTM is updated by addition, gated by $\mathbf{f}_t$ and $\mathbf{i}_t$, and the gradient along the cell is a product of forget gates. The memory is long when the forget gate stays near 1. The GRU obtains the same additive path with two gates and three blocks of weights.

The next section presents a model without recursion, built from causal convolutions.

## @end
Gating replaces the multiplicative recursion @eq:rnn by the additive update @eq:lstm, whose direct gradient path, @eq:cellgrad, contains only the forget gates. The length of the memory becomes a learned quantity. On the day-ahead load, where the calendar inputs carry the weekly pattern, the length of the input window changed the validation error little for all three recurrent networks. Whether gates help on a given task is tested in Sections 5 and 9.

# Temporal convolutional networks
A temporal convolutional network reads the window with filters that slide along time and look only backwards. Its memory is the receptive field, the number of past steps that can influence an output, and it is set by the architecture. The section opens with the growth of the receptive field with depth, then defines causal and dilated convolutions, derives the receptive field, describes the residual block and compares the model with recurrent networks.

## Receptive field of causal convolutions {h=ee73a06f}
The chart plots the number of past steps seen by the last output of a convolutional network against the number of residual blocks, each block containing two convolutions of kernel size $k$. The solid lines are networks whose dilation, the spacing between the inputs of a filter, doubles in each block; the dashed lines are networks without dilation.

The vertical axis is the receptive field in time steps. Reference levels such as a week or a year of hourly data show how deep a network must be to relate an output to an input that far back, and the difference between the solid and dashed lines is the effect of dilation.

## Interpretation of the receptive field {h=50448bf7}
Without dilation the receptive field grows linearly with the depth. With kernel size 3, 42 blocks are needed to see one week of hours and 2 190 blocks to see one year. A network of that depth is impractical, so plain convolutions are confined to short memories.

With dilation the field grows exponentially. With kernel size 3, 6 blocks see 253 hours, more than a week, and 12 blocks see 16 381 hours, more than a year. In a TCN the depth sets the memory, and it is chosen before training from the longest dependence the model is meant to capture. This is a structural difference from recurrent networks, whose effective memory results from training.

## Causal and dilated convolutions {h=b4b0fc2f}
A filter of size $k$ applied to a sequence $\mathbf{x}$ with dilation $d$ computes

$$ (\mathbf{x} \ast_d f)(t) = \sum_{i=0}^{k-1} f(i)\, \mathbf{x}_{t - d\,i}, $$ {#eq:dilconv}

where $f(0), \dots, f(k-1)$ are the weights of the filter and $d$ is the spacing between the inputs that it uses; $d = 1$ gives an ordinary convolution.

The convolution is causal: the output at $t$ uses $\mathbf{x}_t, \mathbf{x}_{t-d}, \dots, \mathbf{x}_{t-(k-1)d}$ only, so no future value enters and the operation is valid for forecasting. The same filter is applied at every $t$, which shares the weights across time as a recurrent network does. Unlike a recursion, the outputs at different time steps do not depend on one another and are computed in parallel.

## Receptive field of a temporal convolutional network {h=2a123e30}
The farthest input used by one convolution lies $(k-1)d$ steps back, so each convolution widens the receptive field by $(k-1)d$. In the temporal convolutional network (TCN) of @BaiKolterKoltun2018, block $i = 0, \dots, n-1$ contains two convolutions with dilation $d = 2^i$. Summing over the $n$ blocks gives

$$ R = 1 + \sum_{i=0}^{n-1} 2\,(k - 1)\, 2^{i} = 1 + 2\,(k - 1)\left(2^{n} - 1\right), $$ {#eq:rf}

the number of inputs that influence the last output.

The output at $t$ is thus a function of $\mathbf{x}_{t-R+1}, \dots, \mathbf{x}_t$, a nonlinear autoregression of order $R - 1$ with weights shared across the lags in a structured way. Dilated causal convolutions were used earlier in WaveNet, a generative model for audio [@VanDenOordEtAl2016]. The formula @eq:rf is the basis of the design: given the dependence to be captured, it returns the number of blocks.

## Residual blocks and weight normalisation {h=5c1a7a99}
The TCN stacks residual blocks of the form

$$ \mathbf{o} = \varphi\left(\mathbf{x} + \mathcal{F}(\mathbf{x})\right), $$

where $\mathcal{F}$ consists of two dilated causal convolutions, each followed by the activation $\varphi(u) = \max(u, 0)$. When the input and the output of the block have different widths, a $1 \times 1$ convolution is applied to $\mathbf{x}$ on the identity path.

The identity path carries the gradient from the output to any block in at most $n$ steps, where $n$ is the number of blocks, so the gradient of a distant input does not pass through a long product of Jacobians. Weight normalisation [@SalimansKingma2016] writes each filter as $\mathbf{w} = g\, \mathbf{v}/\|\mathbf{v}\|$ and learns its length $g$ and its direction $\mathbf{v}$ separately.

## Worked example: a network for a week of hourly data {h=40f6ca61}
Suppose the last output must see $L = 168$ hours and the kernel size is $k = 3$. By @eq:rf, 5 blocks give $R = 1 + 2 \times 2 \times 31 = 125$, which is too short, and 6 blocks give $R = 1 + 2 \times 2 \times 63 = 253$. The TCN of the load backtest therefore has $k = 3$ and 6 blocks; with 32 channels it has 61 688 weights.

The TCN of the adding problem of Section 5 has $k = 6$ and 7 blocks, hence $R = 1 + 2 \times 5 \times 127 = 1\,271$, for sequences of length 200. Its receptive field covers the whole sequence several times over, so every input can reach the output.

## Recurrent and convolutional models {h=0e6f0cc6}
The table compares the two families on five properties. The memory of a recurrent network is its state, unbounded in principle, whereas that of a TCN is the receptive field $R$, which is fixed. The gradient path to an input $k$ steps back has $k$ steps in a recurrent network and at most the number of blocks in a TCN. Computation over time is sequential in the first and parallel in the second.

The recurrent network has an advantage when forecasts are updated: a new point needs one step from the stored state, while the TCN processes the last $R$ inputs again. Both families share their weights over time. @BaiKolterKoltun2018 compare them on a set of sequence tasks, one of which is the subject of the next section.

## Recap: temporal convolutional networks {h=d7f924ab}
Causal filters see the past only, and dilation doubles the reach of each block, which gives the receptive field $R = 1 + 2(k-1)(2^n - 1)$ of @eq:rf. The TCN has short gradient paths and computes all time steps in parallel.

The next section asks which model keeps information longest, with a published stress test.

## @end
The TCN replaces the learned memory of a recurrent network by a designed one. The dilated convolution @eq:dilconv and the receptive field @eq:rf make the reach of the network a quantity that is computed before training, and the residual blocks keep the gradient path short. The price is a memory that ends at $R$ steps and a forecast that needs the last $R$ inputs.

# Case study: long memory in the adding problem
The previous sections gave three ways to carry information across time steps: a state, a gated cell and a receptive field. The adding problem tests them on a task in which the required memory is known by construction. The section replicates the experiment of @BaiKolterKoltun2018 for sequences of 200 steps and compares the result with the published one.

## Motivation and scope of the case study {h=688f98d2}
The adding problem was introduced by @HochreiterSchmidhuber1997 as a test of long memory: two marked numbers in a long sequence must be added, and the marks can be far apart. A model that cannot hold a value over many steps cannot solve it.

@BaiKolterKoltun2018 use the task in Section 5.2 of their paper to compare a generic TCN with an LSTM, a GRU and an RNN of equal size, and claim that the TCN converges faster and to a lower error. The replication uses a sequence length of $T = 200$ and the settings of their supplement, and reports the test error against the training iteration, as their Figure 2 does.

## The adding problem {h=a7a0bb66}
The input is a sequence of $T$ pairs. The first coordinate of each pair is an independent uniform draw on $[0,1]$; the second coordinate is 1 at two positions and 0 elsewhere. The target is the sum of the two values marked by 1.

A model has to store the first marked value until the second one arrives and ignore the other $T - 2$ values. The reference is the constant forecast: always predicting 1 has a mean squared error (MSE) equal to the variance of the sum of two uniform draws, $1/6 \approx 0.167$; it is 0.1678 on the test set used here, and the paper quotes 0.1767. A model whose error stays at this level has learned the mean of the target and nothing about the marks.

## Specification of the replication {h=6a3a8ecb}
The table lists the five networks. The TCN has kernel size 6, 7 blocks and 27 channels, with weights drawn from $N(0, 0.01)$ and weight normalisation, and is trained with Adam at learning rate 0.002; it has 58 051 weights. The LSTM has 2 layers of 77 units and 73 074 weights, a forget-gate bias of 5, and is trained with SGD at rate 0.001 and gradient clipping at 50. These two specifications are those of Tables 2 and 3 of the supplement of @BaiKolterKoltun2018.

The paper lists no GRU or RNN settings for this task. They are set here at about 70,000 weights: a GRU with 2 layers of 87 units, 69 775 weights, and an RNN with 2 layers of 152 units, 70 377 weights, both trained with Adam at learning rate 0.002. A fifth row trains the same LSTM with Adam, to separate the effect of the optimiser from that of the architecture. Every network is trained on 50,000 sequences in batches of 32 for 7,000 iterations and evaluated on 1,000 test sequences.

## Test error on the adding problem {h=3c903941}
The chart plots the mean squared error on the 1,000 test sequences of length $T = 200$ against the training iteration, one curve per network. The dotted line is the error of always predicting 1.

A curve that leaves the dotted line and falls towards zero belongs to a network that has learned to find and add the two marked values. A curve that stays on the line belongs to a network that has not learned it within the 7,000 iterations. The iteration at which a curve drops measures the speed of learning.

## Interpretation of the adding problem (1/2) {h=59800ada}
The TCN and the GRU solve the task. Their MSE falls below 0.01 after 800 iterations for the GRU and after 1 200 for the TCN, and after 7,000 iterations it is $1.2 \times 10^{-5}$ for the GRU and $2.2 \times 10^{-4}$ for the TCN.

The LSTM and the RNN stay at the reference error. The final MSE is 0.168 for the LSTM with SGD, 0.168 for the LSTM with Adam and 0.171 for the RNN, no better than always predicting 1. The optimiser is not the cause of the failure of the LSTM, since it fails with both of its optimisers.

## Interpretation of the adding problem (2/2) {h=0fe4cd15}
The result agrees with the paper in its main finding. Table 1 of @BaiKolterKoltun2018 reports, for $T = 600$, an MSE of $5.8 \times 10^{-5}$ for the TCN, $5.3 \times 10^{-5}$ for the GRU, 0.164 for the LSTM and 0.177 for the RNN. The same split into two groups appears at $T = 200$. One claim is not reproduced: the paper finds the TCN faster than the GRU, and here the GRU crosses 0.01 first, with GRU settings chosen in this chapter because the paper does not list them.

The networks have about the same number of weights, and equal size does not mean equal memory. The gates of the LSTM had to learn to hold a value for up to 200 steps, and within 7,000 iterations they did not, despite a forget-gate bias of 5. The TCN sees 1 271 steps by construction, so the marked values reach its output from the first iteration.

## Recap: the adding problem {h=66943961}
The published stress test is replicated in its main result: the TCN and the GRU succeed, and the LSTM and the RNN fail within 7,000 iterations. Long memory is an empirical property of an architecture together with its initialisation and its training, and the equations alone do not settle it.

The architectures so far produce a forecast from the final state or the last output. The next section turns to models that produce a whole horizon step by step, the encoder–decoder models.

## @end
On a task that requires holding one value for up to 200 steps, two of the four architectures learn it and two do not, and the LSTM, the cell designed for long memory, is among those that do not. The case study shows that a property proved possible for an architecture has to be demonstrated for the trained network, on the task at hand, against a reference error.

# Encoder–decoder models
The networks of the load backtest so far forecast the 24 target hours with one output layer. An encoder–decoder model produces the horizon recursively, one step at a time, with a second recurrent network. The section opens with the error by hour of both kinds of model, defines the architecture, and explains teacher forcing and the exposure bias that follows from it.

## Error by hour of the forecast day {h=80d8f717}
The chart plots the mean absolute error of each target hour, from 00:00 to 23:00, over the 681 forecast days. The LSTM and the TCN have a direct output layer for the 24 hours. The encoder–decoder LSTM and DeepAR forecast one step at a time and run 36 steps from the issue time, of which the last 24 are the targets. LightGBM is shown for reference.

The comparison by hour shows two things: at which hours of the day the load is hard to forecast for every model, and whether models that roll forward through unobserved hours lose accuracy relative to models that forecast each hour directly.

## Interpretation of the error by hour {h=1c033a02}
The error peaks at midday for every model. At 12:00 the MAE is 549 MW for LightGBM, 512 MW for the LSTM and 505 MW for the TCN. The midday load depends on rooftop solar output, as noted in Chapter 3, and no input of these models describes tomorrow's sunshine. At night LightGBM is ahead: at 03:00 its MAE is 128 MW, against 192 MW for the LSTM and 169 MW for the TCN.

The two step-by-step decoders have a profile closer to that of LightGBM, with lower errors at night and higher errors at midday than the direct networks. The encoder–decoder LSTM has 145 MW at 03:00 and 542 MW at 12:00, and DeepAR has 158 and 570 MW. Their forecasts of the target day pass through 12 unobserved hours first, the afternoon and evening of the issue day, before the first target hour is reached.

## The encoder–decoder architecture {h=b18a319a}
The encoder is a recurrent network over the window, $\mathbf{h}_t = f_{\mathrm{enc}}(\mathbf{h}_{t-1}, \mathbf{x}_t)$ for $t = 1, \dots, L$, whose final state $\mathbf{h}_L$ summarises the window. The decoder is a second recurrent network over the horizon,

$$ \mathbf{s}_j = f_{\mathrm{dec}}\left(\mathbf{s}_{j-1},\, \hat y_{j-1},\, \mathbf{c}_j\right), \qquad \hat y_j = \mathbf{v}^{\top} \mathbf{s}_j + a, \qquad \mathbf{s}_0 = \mathbf{h}_L, $$ {#eq:dec}

where $\mathbf{s}_j$ is the decoder state at forecast step $j = 1, \dots, H$, $\mathbf{c}_j$ the covariates of step $j$, $\hat y_0$ the last observation, and $\mathbf{v}, a$ the output weights. The functions $f_{\mathrm{enc}}$ and $f_{\mathrm{dec}}$ are LSTM or GRU steps.

The decoder starts from the encoder's summary of the past and advances by feeding each forecast back as the next input. Models of this form are called sequence-to-sequence models [@SutskeverVinyalsLe2014; @ChoEtAl2014]; they were developed for translation, where the input and output sequences have different lengths, and the same property lets a forecaster use a window of length $L$ for a horizon of any length $H$.

## Teacher forcing and exposure bias {h=604bacf7}
In training, the decoder receives the true value $y_{j-1}$ in place of its own forecast, a scheme called teacher forcing [@BengioEtAl2015]. Every step is then a one-step forecast from correct inputs, and the training is fast and stable. At forecast time the truth is unknown and the decoder receives its own forecast $\hat y_{j-1}$, as in @eq:dec. This is the recursive strategy of Chapter 3, carried out inside the network.

The difference between the two regimes is called exposure bias. The decoder never saw its own errors during training, so it has not learned to correct them, and errors can accumulate along the horizon. For the day-ahead load the decoder runs 36 steps: 12 hours from the issue time to midnight, then the 24 target hours.

## Direct output layer and recursive decoder {h=1790dd01}
The two designs make opposite choices. A direct output layer gives the $H$ forecasts in one forward pass, and the horizon is fixed by the size of the layer. A recursive decoder produces any horizon from the same weights, and the covariates of each future step enter at the step to which they apply. If a value is sampled at each step in place of feeding the mean, the decoder produces sample paths, which is the construction of DeepAR in Section 7.

The trade-off of Chapter 3 between the direct and the recursive strategy returns. The direct layer has no error accumulation and imposes no coherence between the steps of its forecast. The recursive decoder produces coherent paths, in which each step is conditioned on the previous ones, and pays with accumulated errors.

## Recap: encoder–decoder models {h=98d29a06}
An encoder summarises the window and a decoder unrolls the horizon step by step. Teacher forcing trains one-step forecasts, and the rollout at forecast time feeds forecasts back, which creates the exposure bias. Over the 681 forecast days the MAE of the encoder–decoder LSTM is 303 MW and that of the LSTM with a direct output layer 310 MW.

The next section presents a decoder that samples, DeepAR.

## @end
The encoder–decoder model moves the recursive forecasting strategy inside the network. On the load the step-by-step decoder has an MAE of 303 MW and the direct output layer of the LSTM 310 MW, so the rollout over 36 steps did not make the recursive design the less accurate of the two here. Its main use in this chapter is as the structure on which a probabilistic model is built.

# DeepAR: an autoregressive recurrent network
DeepAR combines three elements of the previous sections and chapters: a recursive LSTM decoder, a distributional output trained by maximum likelihood, and a single model for many series. The section opens with a DeepAR forecast of the load, then gives the model, its likelihoods, its training, its handling of scale and covariates, and the sampling scheme that produces forecasts. Section references are to @SalinasEtAl2020.

## DeepAR forecast of one week of the load {h=ef0210ef}
The left panel shows the DeepAR forecast of the Romanian load for the week from 5 October 2026 to 11 October 2026, issued each day at 12:00 of the previous day. The forecast consists of 200 sample paths per day; the panel shows their quantiles as a median and central intervals, with the observed load. The right panel shows 30 of the 200 paths of the first day.

The two panels show the two forms of the same forecast. The quantiles of the left panel are marginal, hour by hour. Each curve of the right panel is one joint draw of the 24 hours, the form of forecast that Chapter 4 obtained from whole-day error paths.

## Interpretation of the DeepAR forecast {h=56b4c196}
The paths are smooth and coherent. Each path is one possible day whose hours move together: a path that lies above the median in the morning tends to stay above it. The dependence is produced by the model itself, because each draw is fed back as the input of the next step.

The spread changes with the hour. The mean width of the 90% interval is 313 MW at 00:00, 984 MW at 12:00 and 388 MW at 23:00, so the model has learned the daily pattern of uncertainty from the data, with the widest intervals at the hours identified as the hardest in Section 6. In this week 58.3% of the 168 hours fall inside the 90% interval, well below the nominal level; the calibration over the 681 forecast days is assessed in Section 9.

## Probabilistic demand forecasting at scale {h=7f00782d}
@SalinasEtAl2020 developed DeepAR for retail demand, where forecasts are needed for hundreds of thousands of products. The series are many, short and intermittent, and their scales differ by orders of magnitude; the photograph shows an Amazon fulfilment centre, the setting of the problem. A separate model for each series is not feasible and would waste the similarity between products.

DeepAR is one model for all series, a global model in the sense of Chapter 3, so a new product can be forecast from the behaviour of similar ones. Its output is a full predictive distribution. Stock decisions need quantiles, as the newsvendor problem of Chapter 4 showed, and replenishment depends on the demand summed over a lead time, whose law is obtained from sample paths.

## The DeepAR model {h=058d878a}
For series $i$, let $z_{i,t}$ be its value at time $t$ and $\mathbf{x}_{i,t}$ its covariates. The time axis is divided into a conditioning range $[1, t_0 - 1]$ and a prediction range $[t_0, T]$. DeepAR models the law of the future given the past as a product of one-step laws,

$$ Q_\Theta\left(\mathbf{z}_{i, t_0:T} \mid \mathbf{z}_{i, 1:t_0 - 1}, \mathbf{x}_{i, 1:T}\right) = \prod_{t = t_0}^{T} \ell\left(z_{i,t} \mid \theta(\mathbf{h}_{i,t}, \Theta)\right), $$ {#eq:deepar}

with the state given by an autoregressive recurrent network,

$$ \mathbf{h}_{i,t} = h\left(\mathbf{h}_{i,t-1},\, z_{i,t-1},\, \mathbf{x}_{i,t},\, \Theta\right). $$ {#eq:deeparh}

Here $h$ is a multi-layer LSTM with weights $\Theta$, and $\ell(z \mid \theta)$ is a fixed law whose parameters $\theta$ are computed from $\mathbf{h}_{i,t}$ (Section 3 of the paper).

The factorisation @eq:deepar is the chain rule of probability, with the conditioning on the whole past replaced by conditioning on the state. The network is autoregressive because the previous value $z_{i,t-1}$ is an input of the step, and recurrent because the state carries the earlier values. The weights $\Theta$ are shared by all series and all time steps.

## Likelihood models {h=de6690ce}
For real-valued data the law is Gaussian, with

$$ \mu = \mathbf{w}_\mu^{\top} \mathbf{h}_{i,t} + b_\mu, \qquad \sigma = \log\left(1 + \exp\left(\mathbf{w}_\sigma^{\top} \mathbf{h}_{i,t} + b_\sigma\right)\right). $$

The map $u \mapsto \log(1 + e^u)$, the softplus, keeps $\sigma$ positive. For counts the law is negative binomial, with mean $\mu$ and shape $\alpha$ both obtained through a softplus of a linear function of $\mathbf{h}_{i,t}$, and with variance $\mu + \mu^2 \alpha$.

The negative binomial law is that of Chapter 4 with size $r = 1/\alpha$: a larger $\alpha$ means more overdispersion relative to the Poisson law. Section 3.1 of the paper states the principle that Chapter 4 also followed: the law is chosen to match the statistical properties of the data, and the network supplies its parameters at each step.

## Training by maximum likelihood {h=8694d494}
The weights are estimated by maximising the log-likelihood of the training windows,

$$ \mathcal{L}(\Theta) = \sum_{i=1}^{N} \sum_{t = t_0}^{T} \log \ell\left(z_{i,t} \mid \theta(\mathbf{h}_{i,t})\right), $$ {#eq:deeparlik}

over the $N$ series, by stochastic gradient descent. The state $\mathbf{h}_{i,t}$ is a deterministic function of observed values, so the model has no latent state and the likelihood needs no filtering or integration. In training the recursion uses the observed $z_{i,t-1}$, which is teacher forcing (Section 3.2).

The training windows have a fixed length $T$, and their starting points are spread over each series. A window may start before the first observation of the series; the missing values are then set to zero. The encoder and the decoder are the same network with the same weights, and the likelihood terms of the conditioning range are included in the sum as well, so that every step of a window contributes to @eq:deeparlik.

## Scale handling {h=c364ae50}
When series of very different sizes share one network, its inputs and outputs would span orders of magnitude. DeepAR computes a scale for each series from its conditioning range,

$$ \nu_i = 1 + \frac{1}{t_0} \sum_{t=1}^{t_0} z_{i,t}, $$ {#eq:scale}

divides the input $z_{i,t-1}$ by $\nu_i$ and multiplies the output back. For the Gaussian law $\mu = \nu_i\, o_\mu$ and $\sigma = \nu_i\, \mathrm{softplus}(o_\sigma)$; for the negative binomial law $\mu = \nu_i\, \mathrm{softplus}(o_\mu)$ and $\alpha = \mathrm{softplus}(o_\alpha)/\sqrt{\nu_i}$, where $o_\mu, o_\sigma, o_\alpha$ are the outputs of the network.

The second device concerns the sampling of training windows (Section 3.3). In data of this kind the large series are few, and a uniform draw of windows would present them rarely, so the model would underfit them. A window of series $i$ is therefore drawn with probability proportional to $\nu_i$. The two devices together are called scale handling in this chapter, and Section 8 measures what happens without them.

## Covariates {h=f2fe754b}
A covariate is any input known over the prediction range: calendar fields, prices and promotions, planned events. The features of the paper (Section 3.4) are the age of the series, the distance to its first observation, and, for hourly data, the hour of the day and the day of the week. They are encoded as increasing numbers and standardised.

Each series also has one categorical feature, its identity, represented by an embedding, a vector of learned numbers for each series; series with similar behaviour obtain nearby vectors. The covariates carry the absolute time. The position of a time point inside a training window is random by construction, so without calendar inputs the network could not know which hour or weekday it is forecasting.

## Ancestral sampling {h=1c348e89}
The forecast is produced by simulation. The recursion @eq:deeparh is first run over the conditioning range with the observed values, which gives the state at the forecast origin. Then, for $t = t_0, \dots, T$,

$$ \tilde z_{i,t} \sim \ell\left(\cdot \mid \theta(\tilde{\mathbf{h}}_{i,t})\right), \qquad \tilde{\mathbf{h}}_{i,t} = h\left(\tilde{\mathbf{h}}_{i,t-1},\, \tilde z_{i,t-1},\, \mathbf{x}_{i,t},\, \Theta\right), $$

and each draw $\tilde z_{i,t}$ is fed back as the next input. The scheme is called ancestral sampling, because each variable is drawn after the variables on which it depends.

Repeating the procedure $M$ times gives $M$ sample paths from the joint law @eq:deepar of the prediction range; $M = 200$ in the paper and in this chapter. Quantiles are then computed from the paths, for each time point or for any function of the path, such as a sum or a maximum. These are the path forecasts of Chapter 4, generated by a model in place of resampled past errors.

## Worked example: the scale of two series {h=5e1488fc}
Two of the electricity customers of Section 8 illustrate @eq:scale. The median customer has a mean hourly load of 123 kW and the largest one 48 727 kW, so their scales are about $1 + 123$ and $1 + 48\,727$. After division by $\nu_i$ both inputs are of order 1, and the same network output applies to both: $o_\mu = 1.2$ means 1.2 times the recent mean of the customer. The weights describe shapes, and the scale is restored by $\nu_i$.

For a single series the scale varies from window to window and acts as a local level. In the first training window of the Romanian load the mean of the conditioning week is 6076 MW, so $\nu = 7.08$ with the load expressed in GW.

## Question for the room #4 {h=360f7f00}
A DeepAR model is trained with teacher forcing, and at forecast time it is fed the mean $\mu_t$ in place of a draw. The question is what is lost.

## Answer #4 {h=f1764c9f}
The joint distribution. Feeding the mean leaves one deterministic path of conditional means, and the standard deviations $\sigma_t$ computed along it assume that the past equals the mean path.

Each $\sigma_t$ is then the uncertainty of one step given an exact past, so the uncertainty of later steps and of sums over the horizon is understated. Sampling propagates the uncertainty of each step into the following ones.

## Recap: DeepAR {h=904bf684}
DeepAR is an autoregressive LSTM with a likelihood output, Gaussian or negative binomial. It is trained by maximum likelihood on windows of all series, scaled by $\nu_i$, and its forecasts are sample paths drawn step by step, 200 per series.

The next section replicates the electricity experiment of the paper, with 370 customers.

## @end
DeepAR is specified by four elements: the factorised likelihood @eq:deepar with the recursion @eq:deeparh, a law matched to the data, the scale @eq:scale with weighted sampling of windows, and ancestral sampling of paths. Each element answers a property of large collections of demand series, and the two case studies that follow test the model on such collections and on a single long series.

# Case study: DeepAR on the electricity data
The electricity data set is one of the benchmarks on which @SalinasEtAl2020 report the accuracy of DeepAR. This section replicates the experiment with the settings of the paper and adds two benchmarks that the paper does not report, the seasonal naive forecast and a global LightGBM. It also removes the scale handling to measure its contribution, and examines the calibration of the quantiles.

## Motivation and scope of the case study #2 {h=0d3e8da7}
Section 4 of @SalinasEtAl2020 evaluates DeepAR on the hourly load of 370 customers [@Trindade2015], recorded by meters of the kind shown in the photograph, against the matrix factorisation method of @YuRaoDhillon2016. The published result is a normalised deviation of 0.07 for DeepAR against 0.16 for matrix factorisation, and a normalised root mean squared error of 1.00 against 1.15; both measures are defined later in this section.

The replication applies the settings of the paper to the same data. A published comparison is informative only relative to its benchmark, so two benchmarks are added on the same test days: the seasonal naive forecast and a global LightGBM, one model for all customers.

## Scale of the 370 customers {h=5170e8c0}
The left panel shows the mean hourly load of each of the 370 customers over the training range, from 1 January 2014 to 31 August 2014. The right panel shows the last training week of two customers, each divided by its mean.

The left panel shows the problem that scale handling addresses, the range of sizes that one network has to serve. The right panel shows what remains after division by the mean, which is the part of the data that the network models.

## Interpretation of the customer scales {h=df87f35b}
The scales span four orders of magnitude. The smallest active customer has a mean load of 1.7 kW, the median customer 123 kW and the largest 48 727 kW. A few customers carry the total: the ten largest account for 54% of the load, so an accuracy measure summed over customers is driven by them.

After scaling the shapes are comparable. The two customers of the right panel have daily and weekly cycles of similar relative size, although their levels differ greatly. This common shape is what one network can share across customers, and the scale $\nu_i$ of @eq:scale is the device that exposes it.

## Specification of the experiment {h=3a545f37}
The experiment follows the settings of @SalinasEtAl2020. The training range runs from 1 January to 31 August 2014, hourly, for the 370 customers. The test consists of 7 rolling windows of 24 hours, from 1 to 7 September 2014, forecast by one model without refitting. The conditioning range is 168 hours and the prediction range 24 hours.

The network has 3 LSTM layers of 40 cells and a customer embedding of size 20, with a Gaussian likelihood, the scale $\nu_i$ and weighted sampling of windows. The covariates are the age, the hour of the day and the day of the week. Training uses 500,000 windows, Adam with learning rate 0.001 and batches of 64, with early stopping; here 10% of the windows are held out for it, and the remaining windows are passed at most 6 times. The forecast is the median and the quantiles of 200 sample paths.

## Accuracy measures of the experiment {h=bf284c86}
The paper reports two measures of the point forecast $\hat z_{i,t}$, the median of the predictive law. The normalised deviation (ND) is the sum of the absolute errors divided by the sum of the absolute values,

$$ \mathrm{ND} = \frac{\sum_{i,t} |z_{i,t} - \hat z_{i,t}|}{\sum_{i,t} |z_{i,t}|}, $$ {#eq:nd}

and the normalised root mean squared error (NRMSE) is

$$ \mathrm{NRMSE} = \frac{\sqrt{\frac{1}{n} \sum_{i,t} (z_{i,t} - \hat z_{i,t})^{2}}}{\frac{1}{n} \sum_{i,t} |z_{i,t}|}, $$ {#eq:nrmse}

where $n$ is the number of customer-hours in the test period. Both sums run over all customers and hours together, so the large customers dominate them, and the NRMSE, which squares the errors, more so.

The quantile forecasts are assessed by the $\rho$-risk, a normalised quantile loss: the sum over customers and hours of $2\,\rho_\rho(z_{i,t} - \hat z^{\rho}_{i,t})$, divided by the sum of $z_{i,t}$, where $\rho_\rho$ is the pinball loss of Chapter 4 at level $\rho$ and $\hat z^{\rho}$ the quantile forecast. At $\rho = 0.5$ twice the pinball loss is the absolute error, so the 0.5-risk of the median forecast coincides with the ND.

## Accuracy on the seven test days {h=1187eb3c}
The chart gives the ND (left) and the NRMSE (right) over the 370 customers and the 168 hours from 1 September 2014 to 7 September 2014. The four bars are the seasonal naive forecast, the global LightGBM, DeepAR, and DeepAR without scale handling. The dashed line in each panel is the value published for DeepAR.

The chart answers three questions: whether the replication reaches the published value, where the published value lies relative to benchmarks that the paper does not include, and how much of the accuracy of DeepAR depends on its handling of scale.

## Interpretation of the accuracy (1/2) {h=2b9de586}
The published ND is reproduced: DeepAR reaches 0.074, against 0.07 in the paper. Its NRMSE is 0.622, below the published 1.00.

The two additional benchmarks place this result. The seasonal naive forecast has an ND of 0.091 and an NRMSE of 0.951, and the global LightGBM an ND of 0.062 and an NRMSE of 0.465. Matrix factorisation was a weak benchmark: its published ND of 0.16 is above that of the seasonal naive forecast of this replication. The margin of DeepAR over the benchmark of the paper therefore says little about its margin over a simple seasonal forecast.

## Interpretation of the accuracy (2/2) {h=dfbcefe6}
The global LightGBM is more accurate than DeepAR, with an ND of 0.062 against 0.074. A DM test on the 168 hourly losses gives a statistic of $+4.42$ with a $p$-value below 0.001 for the differential of DeepAR minus LightGBM. DeepAR in turn beats the seasonal naive forecast: the difference in ND is $-0.017$, with a statistic of $-2.70$ and $p = 0.008$.

Scale handling is essential. Without it the ND is 0.762 and the NRMSE 6.796; for the largest third of the customers the ND is 0.821, against 0.070 with scaling, so the unscaled network fails on the customers that dominate the measure. Small customers are harder for every model: for the smallest third the ND is 0.196 for DeepAR, 0.124 for LightGBM and 0.158 for the seasonal naive forecast.

## Calibration and the forecasts of one customer {h=74db4a5b}
The left panel is a reliability diagram of the DeepAR quantiles, as in Chapter 4: for each quantile level it plots the share of observations below the forecast quantile, over all customers and test hours, for DeepAR and for the variant without scale handling. The dashed diagonal is perfect reliability.

The right panel shows the seven day-ahead forecasts for one customer, number 208, with the median, the 80% interval and the observed load. It illustrates what the pooled measures summarise for a single series.

## Interpretation of the calibration {h=1729f5e6}
The DeepAR quantiles are close to the diagonal. The share of observations below the 0.1, 0.5 and 0.9 quantiles is 0.14, 0.53 and 0.87, and the 80% interval covers 72.7% of the observations, somewhat below the nominal level. Without scale handling the shares are 0.11, 0.47 and 0.77 and the coverage of the 80% interval is 66.4%. The quantile losses of DeepAR are a 0.5-risk of 0.074 and a 0.9-risk of 0.205.

Seven days are a short test period for a statement about calibration; the paper evaluates the same seven days. The backtest of the next section examines the calibration of DeepAR on a much longer sample.

## Recap: DeepAR on the electricity data {h=c2704a88}
The published accuracy is reproduced, with an ND of 0.074 from the settings of the paper. Strong benchmarks change the assessment: the global LightGBM has an ND of 0.062 and the seasonal naive forecast 0.091. Without scale handling the ND of DeepAR is 0.762.

The electricity experiment has many series and one week of forecasts. The next section turns to one series with many forecast origins, the Romanian load.

## @end
The replication supports two statements at once. DeepAR reproduces its published normalised deviation and is clearly better than the seasonal naive forecast, and a global LightGBM on the same data is more accurate still, with a significant difference on the seven test days. A published result is reproduced when the number is recovered; whether the method is the best available is a separate question that depends on the benchmarks.

# Deep models against the benchmarks on the Romanian load
This section tests the claim that a sequence network forecasts the load better than LightGBM. Seven networks are placed in the day-ahead protocol of the earlier chapters and compared with the seasonal naive forecast and the pooled LightGBM over 681 forecast days. The comparison covers accuracy, significance tests with a correction for multiple comparisons, the spread across random seeds and the calibration of the DeepAR quantiles.

## Claim and protocol of the load comparison {h=f837d588}
The claim to be tested is that a sequence network forecasts the load better than LightGBM. The protocol is that of Chapters 1, 3 and 4: forecasts are issued at 12:00 of day $d-1$ for the 24 hours of day $d$, with a sliding window of 364 days and a refit every 28 days, over 681 forecast days from 1 January 2025 to 12 November 2026. The photograph shows a transmission line in the Predeluș pass.

Two benchmarks are evaluated on the same origins: the seasonal naive forecast, the load of the same hour a week earlier, and the pooled LightGBM of Chapter 3. Keeping the protocol and the origins fixed means that any difference in the results comes from the forecasting model.

## Networks of the backtest {h=ee5e7ff8}
The table lists the seven networks. The MLP takes the stacked window and has one hidden layer of 64 units and 188 568 weights. The RNN, the LSTM and the GRU have 64 units and a direct output layer, with 32 408, 47 960 and 42 776 weights. The TCN has kernel size 3, 6 blocks and 32 channels, with 61 688 weights. The encoder–decoder LSTM has 64 units in each part and a decoder over 36 steps, with 41 537 weights, and DeepAR has 3 LSTM layers of 40 cells and a Gaussian likelihood, with 35 442 weights.

All networks use a window of 168 hours, Adam, at most 30 passes over the training windows and early stopping. The point networks minimise the squared error, the loss of the LightGBM benchmark, so the comparison is not affected by a difference in the training objective. The point forecast of DeepAR is the median of 200 paths, and it receives the covariates of the other networks. DeepAR is trained for 80 passes at the first fit with learning rate 0.001, and each refit continues from the previous weights for at most 20 passes.

## Leakage-free training of the networks {h=6c2c8882}
Everything is fitted before the issue time: the weights, the scaling constants and the stopping epoch. At each refit the training window is the 364 days before 12:00 of $d-1$, and the validation windows are its last 28 days, never the forecast days. Each refit starts from a new random initialisation, except for DeepAR. Between refits the weights are frozen and only the input window moves forward.

The architectures were fixed in advance: 64 units, 168 hours and one learning rate, with no setting tuned on the forecast days. The rule matters for the interpretation of the results. A network whose size or window had been chosen by its error on the 681 days would have an advantage that LightGBM, taken unchanged from Chapter 3, does not have.

## Accuracy of the nine methods {h=7ea53aaf}
The chart gives the mean absolute error (left) and the root mean squared error (right) of the nine methods over the 681 forecast days of 24 hours, from 1 January 2025 to 12 November 2026, in MW.

The two measures weight the errors differently. The MAE treats all errors in proportion to their size, while the RMSE gives more weight to the large ones, so a method can rank differently in the two panels if its errors have a different distribution. The first two bars are the benchmarks against which the seven networks are read.

## Interpretation of the accuracy (1/2) #2 {h=3901a99f}
Every network beats the seasonal naive forecast, whose MAE is 414 MW; the networks range from 295 MW for the RNN to 323 MW for the MLP. No network beats LightGBM in MAE: LightGBM has 292 MW, and the closest networks are the RNN with 295 MW, the GRU with 296 MW and the TCN with 297 MW.

In RMSE four networks are below LightGBM, which has 414 MW: the RNN has 393 MW, the GRU 399 MW, the TCN 402 MW and the LSTM 412 MW. The two measures therefore order LightGBM and these networks differently. None of these differences is separated from the noise of the sample by the test two frames below.

## Interpretation of the accuracy (2/2) #2 {h=54f6ef0f}
The plain RNN matches the gated networks on this series, with an MAE of 295 MW against 296 MW for the GRU and 310 MW for the LSTM. With a window of 168 hours and calendar inputs, gates bring no gain here. The MLP is the weakest network, with 323 MW from 188 568 weights, the largest number in the table.

The step-by-step decoders are behind the best direct outputs: the encoder–decoder LSTM has 303 MW and DeepAR 318 MW. On the 29 forecast days that are public holidays the MAE is 394 MW for LightGBM, 379 MW for the RNN and 700 MW for the seasonal naive forecast; both learned models use the holiday indicator, and the seasonal naive forecast repeats an ordinary day.

## Statistical comparison with LightGBM {h=b5544a6f}
The table tests each network against LightGBM. The loss differential of day $t$ is $d_t = \mathrm{MAE}_t(\text{network}) - \mathrm{MAE}_t(\text{LightGBM})$, over the 681 days, so a positive mean $\bar d$ means that the network has the larger error. The test is the DM test of Chapter 1 with the small-sample correction of @HarveyLeybourneNewbold1997 and a HAC variance with 6 lags. Since seven networks are compared with the same benchmark, the Bonferroni correction multiplies each $p$-value by 7, capped at 1.

All seven mean differentials are positive. For the RNN, the GRU and the TCN they are $+3.6$, $+4.4$ and $+5.3$ MW, with $p$-values of 0.747, 0.654 and 0.579: these networks are not separated from LightGBM by the test. The MLP, with $\bar d = +30.9$ MW and $p = 0.009$, and DeepAR, with $\bar d = +26.6$ MW and $p = 0.047$, are worse than LightGBM at the 5% level before the correction; after it their $p$-values are 0.063 and 0.329.

No network is significantly better than LightGBM. The last column repeats the test on the daily mean squared error, the loss in which three networks were ahead: the $p$-values are 0.236 for the RNN, 0.328 for the GRU and 0.441 for the TCN, so their lower RMSE is not separated from noise either.

## Spread across random seeds {h=b68cda05}
A network depends on its random initialisation and on the random order of its batches, both controlled by the seed. The chart shows the MAE of the whole backtest for five random seeds of the RNN, the LSTM and the TCN, one point per seed. The diamond is the MAE of the forecast averaged over the five runs, and the dashed line is LightGBM.

The horizontal spread of the points of one network is the uncertainty that a single training run hides. It has to be compared with the differences between architectures and with the distance to the dashed line.

## Interpretation of the spread across seeds {h=9e7ad595}
The same architecture gives different backtests. The MAE of the RNN ranges from 291 to 311 MW over the five seeds, that of the LSTM from 310 to 322 MW and that of the TCN from 288 to 308 MW. The range within one architecture is as large as the differences between architectures. Two runs of one model can even differ significantly: for the first two seeds of the RNN the mean differential is $-16.0$ MW with a DM $p$-value of 0.006.

Averaging the forecasts of the five runs lowers the error, to 281 MW for the RNN, 280 MW for the TCN and 298 MW for the LSTM, against 292 MW for LightGBM. The averaged RNN and TCN have a lower MAE than LightGBM. The DM $p$-values against LightGBM are 0.279 for the RNN, 0.231 for the TCN and 0.559 for the LSTM, so the averaged networks are not separated from LightGBM by the test.

## Probabilistic forecasts of DeepAR {h=7e38f8f5}
The chart evaluates the DeepAR quantiles over the 681 forecast days against the two past-error methods of Chapter 4, the seasonal naive forecast and LightGBM, each combined with the empirical quantiles of its past out-of-sample errors. The left panel gives the mean CRPS computed from 19 quantiles, the middle panel the coverage of the interval $[\hat q_{0.05}, \hat q_{0.95}]$ with the nominal 90% as a dashed line, and the right panel the PIT histogram of DeepAR.

The three panels are the diagnostics of Chapter 4: a proper score for overall quality, coverage for the width of the intervals, and the PIT histogram for the shape of the miscalibration.

## Interpretation of the probabilistic forecasts of DeepAR {h=dace2e1f}
DeepAR has the higher CRPS, 260 MW against 217 MW for LightGBM with past errors. The DM test on the daily CRPS gives a statistic of $+3.67$ with a $p$-value below 0.001, so the difference is significant.

The intervals of DeepAR are too narrow. Its 90% interval covers 53.8% of the observations with a mean width of 574 MW, while the interval from past errors covers 88.2% with a mean width of 1126 MW. The PIT histogram is U-shaped, and 46.2% of the observations fall outside the 90% interval. The finding of Chapter 4 holds for DeepAR as well: a spread learned on the training window understates the out-of-sample forecast error.

## Question for the room #5 {h=710ef59d}
A report states that an LSTM beats LightGBM by 2%, from one training run and one test year. The question is which three items the report must add.

## Answer #5 {h=91ca9a09}
Seeds, a test and the validation rule. The report needs the spread over several seeds, which in this backtest reaches a standard deviation of 7.8 MW across five runs of the same network. It needs a DM test of the loss differential on origins fixed in advance.

It also needs evidence that early stopping and tuning used only data before each origin. A 2% difference is of the size that any of the three, an unusually good seed, sampling noise or leakage through validation, can produce.

## Recap: deep models on the Romanian load {h=2d287c3c}
The best networks come close to LightGBM: the RNN, the GRU and the TCN are within 5.3 MW in MAE, differences that the DM test does not separate from noise. No network is significantly better, so the claim of the section is not supported on this series. Seeds matter as much as architectures, and averaging several runs is the cheapest improvement.

The load is one long series. The next section turns to many related series, the setting of global deep models.

## @end
On one long hourly series with strong calendar structure, seven networks trained with a leakage-free protocol did not improve on the feature table with boosted trees. The closest ones were not separated from it by the test, two were worse before the correction for multiple comparisons, and the probabilistic forecast of DeepAR was too narrow. The spread across seeds was as large as the differences between architectures, which makes a single training run an unreliable basis for a claim.

# Global deep models: DeepAR on the M5 sales
DeepAR was designed for many related series of counts, and the M5 sales are data of that kind. This section applies DeepAR with a negative binomial likelihood to the 823 products of Chapters 3 and 4 and compares its point forecasts and quantiles with the global LightGBM and the count laws of Chapter 4. It ends with the evidence from the literature on when global deep models work.

## Count data and many series {h=b7fd5942}
The 823 products of store CA_1 and department FOODS_3 form the setting DeepAR was built for: intermittent counts, with scales from near zero to hundreds of units per day. The benchmark is the global LightGBM with the Tweedie loss of Chapter 3, and, for quantiles, the negative binomial law placed around its mean in Chapter 4.

DeepAR is used here with a negative binomial likelihood and a product embedding, a conditioning range of 56 days and a prediction range of 28 days. Its covariates are the calendar, the SNAP days, the events, the relative price of the product and the age of the series. The scale $\nu_i$ of @eq:scale and the weighted sampling of windows are applied as in Section 7.

## Point and quantile accuracy on M5 {h=ab55a29d}
The left panel gives the WRMSSE of the point forecasts, the measure of the M5 accuracy competition defined in Chapter 3: the root mean squared scaled error of each product, weighted by its revenue. The right panel gives the WSPL of the quantile forecasts, the weighted scaled pinball loss of Chapter 4 over the nine quantile levels of the M5 uncertainty competition. The test period is the 28 days from 23 May 2016 to 19 June 2016.

Lower values are better in both panels. The left panel compares DeepAR with the seasonal naive forecast, the 28-day moving average and the global LightGBM; the right panel compares it with the empirical quantiles of the last 28 days and the two negative binomial laws of Chapter 4.

## Interpretation of the accuracy on M5 {h=8806e313}
DeepAR has the lowest WRMSSE, 0.910, against 0.962 for LightGBM and 0.942 for the 28-day moving average. The difference to LightGBM is $-0.052$, with a bootstrap 95% interval of $[-0.108, -0.010]$ that excludes zero. The gain comes from the fast-selling products: the mean RMSSE of the faster half is 0.810 for DeepAR against 0.833 for LightGBM, and that of the slower half 0.737 against 0.739.

For the quantiles, DeepAR and the simplest count law are level. The WSPL of DeepAR is 0.2809, that of the negative binomial law around the 28-day mean 0.2814, and that of the negative binomial law around the LightGBM mean 0.2961. The difference between DeepAR and the last of these is $-0.015$, with an interval of $[-0.057, +0.022]$ that contains zero, so it is not separated from noise. The evidence comes from one forecast origin, and the interval resamples the 823 products; it measures the uncertainty over products for this one test period and says nothing about variation over time.

## Randomised PIT on M5 {h=fc766c6f}
The chart shows the randomised PIT histograms of Chapter 4 over all products and test days, with 10 bins. The left panel is the negative binomial law around the LightGBM mean; the right panel is DeepAR, whose PIT is computed from the 200 sample paths. A calibrated count law gives a flat histogram at height 1.

The first and the last bin are read first: a first bin above 1 means more low outcomes than the law predicts, and a last bin above 1 more high outcomes.

## Interpretation of the randomised PIT {h=ab911591}
Both laws put too much mass in the first bin, 1.35 for DeepAR and 1.37 for the law around LightGBM: there are more low outcomes than forecast. The upper tail is close to uniform, with a last bin of 1.14 for DeepAR and 1.08 for the law around LightGBM.

The coverage of the 95% interval is 95.8% for DeepAR and 96.9% for the law around LightGBM, both close to the nominal level. On these counts the calibration of DeepAR is comparable to that of the two-stage construction of Chapter 4, in contrast to the load, where its intervals were far too narrow.

## Global deep models in the literature {h=a3c7ec59}
A global deep model is one network for many series, with weights shared across series, as in Chapter 3 for trees, and with series-specific inputs: the scale, the embedding and the covariates [@BenidisEtAl2022]. The evidence from competitions is mixed. In M4 the winner combined exponential smoothing with an LSTM [@Smyl2020]; in M5 tree ensembles won, and an ensemble of DeepAR-type models ranked third [@MakridakisSpiliotisAssimakopoulos2022].

@HewamalageBergmeirBandara2021 report the conditions under which recurrent models are competitive: many series of similar behaviour, enough history per series, and careful preprocessing, in particular scaling and deseasonalisation. The results of this chapter are consistent with these conditions. On one long series the networks did not improve on LightGBM; on 370 customers LightGBM was ahead; on 823 products DeepAR was ahead.

## Recap: global deep models {h=e9799718}
DeepAR on counts combines the scale, the embedding and a count law. On M5 it is at least as accurate as LightGBM, with a WRMSSE of 0.910 against 0.962. The ranking depends on the data set: on the electricity data the ND of DeepAR was 0.074 against 0.062 for LightGBM.

The last section asks how AI tools fit into research on the question that these rankings leave open.

## @end
On the M5 products DeepAR gives the most accurate point forecasts of the chapter's comparison and quantiles on a level with the best count law of Chapter 4, with reasonable calibration. Together with the electricity and the load results, this makes the ranking of deep and tree models a property of the data set, and the conditions listed in the literature, many similar series and careful scaling, describe where the deep model gained.

# AI for scientific discovery
The last section takes the open question of the chapter, when a sequence network beats boosted trees, and describes how an AI assistant can contribute to research on it and what the human has to check. A constructed mini-case applies the checks to a claim made from a single training run.

## Open research question {h=519fd93b}
The chapter leaves open when a sequence network beats boosted trees. On the load the RNN has an MAE of 295 MW and LightGBM 292 MW; on M5 DeepAR has a WRMSSE of 0.910 and LightGBM 0.962. Three explanations are candidates: the number of related series and their length, covariates that neither model has, such as weather, and the match between the training loss and the accuracy measure.

The explanations call for different experiments, and an answer requires that each be tested on the same origins and against the same benchmarks, with several seeds and a significance test, as in Section 9.

## AI assistants in the research process {h=cf0e7aa8}
An assistant can contribute at each step of the loop. For the literature it can list comparisons of DeepAR with gradient boosting on public data, and every DOI it returns is checked on Crossref. For hypotheses and code it can write a TCN with a receptive field of 336 hours together with a test of causality, and add a check that no validation window ends after the forecast origin.

For robustness and critique it can be asked which settings of a backtest could favour the network; each answer becomes a variant to run. In the report the numbers come from the code, never from the assistant.

## Checks by the researcher {h=8c30da6f}
The human checks the published specification: the number of layers and cells, the likelihood and the scaling are read from the paper, since an assistant that reconstructs them from memory can produce a plausible and different model. The human also checks the information set, that is, that the scaling constants, the stopping epoch and the tuning use only data before each origin.

Two further checks concern the comparison. The benchmark must include a seasonal naive forecast and a tuned tree model on the same origins, and the randomness must be reported: several seeds, with the spread given next to the mean.

## Exercise: a claim based on a single training run {h=bb777e17}
The mini-case is a constructed example. An assistant trains the TCN once, reports an MAE of 288 MW, and concludes that the TCN beats LightGBM at 292 MW. The check of the randomness shows that the five seeds of the same TCN range from 288 to 308 MW, and that the reported run is the best of the five.

A second check uses a test. The average of the five runs has an MAE of 280 MW, with a DM $p$-value of 0.231 against LightGBM, so the difference is not separated from noise. A claim that a network beats a benchmark needs the spread across seeds and a test on origins fixed in advance.

## Project idea {h=b62035d8}
A project can compare deep and tree models across European loads: the hourly load of several countries from Energy-Charts, with one global network against one global LightGBM. The design moves the load from the setting of one long series to that of several related series, in which the global models of this chapter were built to work.

A doctoral extension can add weather covariates known at the issue time, or calibrate the DeepAR quantiles by the conformal methods of Chapter 5. The data are public: the Energy-Charts load, the UCI electricity data and M5.

## Key takeaways {h=f2470168}
Recurrent networks share weights across time, and their gradient is a product of Jacobians. Gates and dilations lengthen the memory; on the adding problem the GRU and the TCN succeed and the LSTM and the RNN fail. DeepAR combines a likelihood, a scale for each series and sampled paths, and its published ND on the electricity data is reproduced, at 0.074.

LightGBM remains a strong benchmark: it is ahead on the electricity data, not separated from the best networks on the load, and behind DeepAR on M5. A deep model is reported with its seeds and tested on origins fixed in advance.

## @end
The chapter has added the main sequence architectures to the forecasters of the course and placed each of them in the evaluation framework of Chapters 1 to 4. Their equations explain what each can represent; the replications and the backtest show what each achieves on given data. The answer to the question of the chapter depends on the data set, and the evidence for any single answer has to include the benchmarks, the seeds and a test.
