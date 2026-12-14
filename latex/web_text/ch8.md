<!--
Course text of the web version, Chapter 8 (EN). Inserted into the page by latex/build_web_lecture.py.
Format: # section title (introduction), ## slide title {h=hash} (text), @after (text after the live block), ## @end (summary).
Numbered equations: $$ ... $$ {#eq:label}, reference @eq:label. Citations: @Key -> Author (year), [@Key] -> (Author, year).
Current hashes: python3 latex/build_web_lecture.py 8 --hashes
-->

## @intro

@epigraph VaswaniEtAl2017
> We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely.

@text
The recurrent networks of Chapter 6 carry information along the window through a state that is updated one step at a time, and the dense networks of Chapter 7 map the whole window to the whole horizon through fixed weights for each input position. Attention offers a third way to relate the positions of a window. Every position computes a weighted mean of all the others, and the weights are not fixed parameters: they are recomputed for each window from the similarity between the positions. The Transformer of @VaswaniEtAl2017 is built from this operation alone, and within a few years it replaced recurrent networks in machine translation and language modelling.

For forecasting, the transfer of the architecture raised two questions that this chapter follows. The first is cost: the number of attention scores grows with the square of the number of tokens, and a window of hundreds of hourly or quarter-hourly values gives hundreds of thousands of scores per layer and head. The second is what a token should be. A single time step carries little information on its own, and a vector of all channels at one time step mixes series of different scale and behaviour. Informer and Autoformer keep time-step tokens and change the attention; the Temporal Fusion Transformer (TFT) builds its tokens with a recurrent network and adds covariates and quantile outputs; PatchTST takes short segments of one channel as tokens; iTransformer takes the whole window of one channel as a token.

Each design is studied with its formulas and then replicated on real data with the specification of the paper: Autoformer, PatchTST and iTransformer on the Electricity Transformer Temperature (ETT) data with the splits of Chapter 7, and the TFT on the electricity consumption of the customers of its paper and on the day-ahead prices of France and Belgium, where it is compared with the LEAR benchmark.

The replications reproduce the published tables closely. The test MSE of Autoformer on ETTm2 lies within 0.014 of the published values at every horizon, that of PatchTST exceeds them by 1.2% on ETTh1 and 0.9% on ETTm2 on average over the horizons, that of iTransformer by 1.7% and 1.0%, and the P50 q-Risk of the TFT on the electricity data is 0.059 against 0.055 published. The comparisons are less flattering to attention. On day-ahead prices the TFT beats the naive forecast but not LEAR, which is recalibrated every day; its mean absolute error is 4.92 EUR/MWh in France against 3.99 for LEAR. PatchTST is ahead of iTransformer in seven of eight cells with a test that separates the difference from noise, but with a common look-back of 96 hours the two cannot be ranked on ETTh1, and an ablation attributes the accuracy of PatchTST to channel independence rather than to patches.

@chart aits_ch8_cost
Number of attention scores per layer and head against the look-back window $L$, on a log scale: time-step tokens ($L^2$), the ProbSparse attention of Informer, patches of 16 steps with stride 8 (PatchTST) and the 11 variate tokens of iTransformer on ETTh1.

@goals
- **Write** scaled dot-product attention, multi-head attention and a causal mask, and compute the attention weights and outputs of a small example by hand.
- **Count** the attention scores of time-step, patch and variate tokens for a given look-back window, and explain how the choice of token changes the cost.
- **Explain** the ProbSparse attention of Informer and the auto-correlation mechanism of Autoformer, with the decomposition block and time-delay aggregation.
- **Specify** the Temporal Fusion Transformer: gated residual networks, variable selection, static context, interpretable multi-head attention and quantile outputs trained with the pinball loss.
- **Explain** patching and channel independence in PatchTST, and the inverted variate tokens of iTransformer.
- **Replicate** a published long-horizon result with its exact specification and compare models with Diebold–Mariano tests on the same test windows.

@plan
- Review of attention and the Transformer | Queries, keys and values, scaled dot-product and multi-head attention, positions, the encoder layer, normalisation and the cost of attention for different tokens.
- Informer and Autoformer: attention for long sequences | Sparse queries and distilling in Informer, decomposition and auto-correlation in Autoformer, and the replication of Autoformer on ETTm2.
- Temporal Fusion Transformer (TFT) | Inputs of three kinds, gating, variable selection, static context, interpretable attention, the quantile loss and the q-Risk measure.
- Case study: TFT on the electricity data | The published electricity experiment replicated, compared with DeepAR and the models of Chapter 6, and the weights the network assigns.
- Case study: TFT with covariates on day-ahead prices | The TFT with French load and generation forecasts on the open price benchmark, against LEAR and the naive forecast.
- PatchTST: patches and channel independence | Patch tokens, shared weights across channels, instance normalisation, the replication on ETTh1 and ETTm2, the look-back study and an ablation.
- iTransformer: attention across variates | One token per channel, attention between channels, the replication and the attention map between the ETTh1 variates.
- Case study: the Transformers on the ETT benchmark | All models of the chapter and of Chapter 7 on the same test windows, paired tests and the cost of each model.
- AI for scientific discovery | When channel interactions help, how an assistant can support the research and what the human checks.

## Acronyms used in this material (1/2) {h=a50f766e}
The chapter combines the vocabulary of deep learning with that of electricity markets and forecast evaluation. The first part of the list contains the building blocks of the networks: batch normalisation (BN), the feed-forward network (FFN) inside each Transformer layer, the activation functions ELU (exponential linear unit) and GELU (Gaussian error linear unit), the gated linear unit (GLU) and the gated residual network (GRN) of the TFT, and the fast Fourier transform (FFT) on which the auto-correlation of Autoformer relies.

The data names are the Electricity Transformer Temperature (ETT) data, with its hourly series of transformer 1 (ETTh1) and its 15-minute series of transformer 2 (ETTm2), and the electricity price forecasting (EPF) benchmark; ENTSO-E, the European Network of Transmission System Operators for Electricity, runs the transparency platform for European load, generation and price data. HUFL, the high useful load, is one of the six load channels of the ETT data. For forecast comparison the list contains the Diebold–Mariano (DM) test, its small-sample correction by Harvey, Leybourne and Newbold (HLN) and the heteroskedasticity and autocorrelation consistent (HAC) variance estimator. DNN denotes the deep neural network used as a price model by @LagoEtAl2021.

## Acronyms used in this material (2/2) {h=f2c62846}
The second part lists the model names and the accuracy measures. LEAR, the lasso estimated autoregressive model, is the statistical benchmark of the price case study; LSTM is the long short-term memory network of Chapter 6, which the TFT uses for local processing; LN is layer normalisation, RevIN reversible instance normalisation and ReLU the rectified linear unit, the activation of the feed-forward sub-layer. TFT, PatchTST (patch time series Transformer), N-HiTS (neural hierarchical interpolation for time series) and TiDE (time-series dense encoder) are the architectures compared on the ETT data.

The accuracy measures are the mean squared error (MSE) and the mean absolute error (MAE), and the normalised deviation (ND), the sum of absolute errors divided by the sum of absolute values, which reappears as a special case of the q-Risk of the TFT. The remaining entries name the oil temperature (OT), the target channel of the ETT data, the further load channels LUFL, LULL and MUFL, the International Conference on Learning Representations (ICLR), where PatchTST and iTransformer were published, the Conference on Neural Information Processing Systems (NeurIPS), where Autoformer appeared, and the University of California, Irvine (UCI) repository, which hosts the electricity consumption data.

## Today's question {h=47860001}
The question of the chapter is whether attention helps forecasting. The two previous chapters gave two answers to the problem of relating the positions of a window. In Chapter 6 a recurrent or convolutional network reads the window step by step, so a value 168 hours back reaches the forecast only through 168 updates of a state or through a deep stack of filters. In Chapter 7 a dense network sees all positions at once, but with a fixed weight for each input position, the same for every window. Attention lets every position of the window look at every other position, with weights that depend on the content of the window.

The answer developed in the chapter has three parts. Attention over single time steps is expensive, because the number of scores grows with the square of the window, and it mixes all channels into one token. On the ETT data, tokens that keep the channels apart, patches of one channel in PatchTST or the whole window of one channel in iTransformer, give the lowest errors; the ablation of this chapter shows that the gain comes from channel independence, while patches mainly cut the cost of a long window. The TFT shows a different use of attention, in a model that combines covariates known in advance and quantile forecasts; on day-ahead prices it remains behind the daily recalibrated LEAR model. Every model is replicated with its published specification, on the ETT protocol of Chapter 7, on electricity consumption and on day-ahead prices.

## Roadmap of the chapter {h=7c647119}
The chapter follows five Transformer designs for forecasting in the order of their publication: Informer and Autoformer (2021), the TFT (2021), PatchTST (2023) and iTransformer (2024). The first row of the roadmap starts from a refresher on attention, turns to Informer and Autoformer, the attention mechanisms for long windows, with Autoformer replicated on ETTm2, and specifies the TFT, which the next two sections apply to electricity consumption and to day-ahead prices. The second row presents the two token designs, PatchTST and iTransformer, each replicated on ETTh1 and ETTm2, brings all models together on the ETT benchmark and ends with the section on AI-assisted research.

The case studies, in red, compare models on real data, and every replication uses the settings of the paper and its official code, with its result shown next to the published number. The evaluation follows Chapters 1 to 7: the splits of Chapter 7 for the ETT data, Diebold–Mariano (DM) tests for paired comparisons, and statistical benchmarks wherever one exists.

## Prerequisites for Today (1/2) {h=ad3ad4d6}
The chapter builds on the sequence models of Chapter 6. The LSTM cell, the encoder that reads a window and the decoder that emits a horizon reappear inside the TFT, and DeepAR on the electricity data is the benchmark against which the TFT was published. From Chapter 7 come the direct multi-output strategy, in which one model emits all steps of the horizon in one pass, reversible instance normalisation, and the long-horizon protocol on the ETT data, together with the N-HiTS and TiDE results that the Transformers are compared with.

The mathematics needed is linear algebra: matrix products, dot products as measures of similarity, and the softmax function, which turns a vector of real scores into a vector of positive weights that sum to one.

## Prerequisites for Today (2/2) {h=cf65e9ff}
The TFT produces quantile forecasts and is trained with the pinball loss of Chapter 4; the coverage of an interval between two quantiles is the measure of calibration used in its evaluation. The price case study relies on the setting of Chapter 5: in the day-ahead auction the 24 hourly prices of day $d$ are fixed on day $d-1$, so a forecast of day $d$ can use information available on day $d-1$ only. The LEAR model and the open benchmark of @LagoEtAl2021 supply the statistical reference.

Forecasts are compared as in Chapter 1, through the loss differential of two forecasts on the same targets and the Diebold–Mariano test with the HLN small-sample correction. A difference that the test does not separate from noise is reported as such, and never as equality of the two forecasts.

## Learning outcomes {h=391dd558}
The outcomes follow the order of the chapter. The first is the attention mechanism itself: the formula of scaled dot-product attention, its extension to several heads, the masks that restrict which positions may be used, and the cost of attention as a function of the number of tokens. The second concerns the two designs that attacked the cost of long windows: the ProbSparse attention of Informer, which computes full attention only for the most informative queries, and the auto-correlation of Autoformer, which replaces the attention between points by an aggregation over lags.

The third outcome is a full specification of the TFT, a model of a different kind, whose components are gating, the selection of variables, interpretable attention and quantile outputs. The fourth concerns the token: patches and channel independence in PatchTST, and the inverted variate tokens of iTransformer. The last outcome is methodological: a published result is replicated with its exact specification, compared with the published table, and the gap between two models is tested on the same test windows.

## Data used in this chapter {h=677a6c36}
Three data sets are used, each the one on which a model was published. The ETT data of @ZhouEtAl2021 record six load channels and the oil temperature (OT) of two electricity transformers from 1 July 2016 to 20 February 2018; ETTh1 is hourly and ETTm2 is sampled every 15 minutes. They serve as the long-horizon benchmark for Autoformer, PatchTST and iTransformer, with the same splits as in Chapter 7, so that the Transformers can be compared directly with N-HiTS.

The electricity data [@Trindade2015] contain the hourly consumption of 370 customers from 2011 to 2014, from the UCI repository; it is the data set of the TFT and of DeepAR. The day-ahead prices of France and Belgium, from 9 January 2011 to 31 December 2016, come from the open benchmark of @LagoEtAl2021, together with the French day-ahead forecasts of generation and load. They test the TFT in a setting where covariates are known for the whole horizon and where the statistical benchmark, LEAR, is strong.

## The ETT data and the splits {h=4970b88f}
The chart shows the daily mean of the oil temperature of the two transformers. The series follow the seasons, with high temperatures in the summer of 2016 and of 2017 and low ones in the winters, and the summer peak of ETTm2 is higher than that of ETTh1. The dashed lines mark the splits of the long-horizon benchmark: 12 months of training, then 4 months of validation and 4 months of test, which for ETTh1 are 8,640, 2,880 and 2,880 hours and for ETTm2 34,560, 11,520 and 11,520 quarter-hours.

The splits put the test period in autumn and winter, after a training period that covers a full year. The level of the target therefore shifts between the parts: the mean oil temperature of ETTh1 is 17.1 degrees Celsius in the training part and 4.8 degrees in the test part, and that of ETTm2 26.9 and 14.4 degrees. Every series is standardised with the mean and standard deviation of its training part, so the test windows lie mostly below the training mean. This shift is one reason why the models of the chapter normalise each input window separately before forecasting.

# Review of attention and the Transformer
This section states the attention mechanism and the layer of the Transformer in the form in which the forecasting models of the chapter use them. It starts from attention as a soft look-up in a table of keys and values, derives scaled dot-product attention and works it out by hand, then adds several heads, positions, the residual encoder layer and the two kinds of normalisation. It closes with the question that separates the forecasting Transformers from one another, what a token is, and with the cost that each choice of token implies.

## Attention weights of a forecasting Transformer {h=27f7d712}
The chart opens a trained PatchTST on ETTh1, with a look-back of $L = 336$ hours and a horizon of $H = 96$ hours. The left panel shows one test window of the oil temperature: the 336 input hours, which the model cuts into 42 overlapping patches of 16 hours, and the forecast of the next 96 hours next to the observed values. The right panel shows the attention matrix of the last encoder layer between the 42 patches, averaged over 512 test windows: row $i$ holds the weights with which query patch $i$ draws on every key patch $j$, and darker cells mean larger weights.

In the example window the forecast continues the level of the last days and a regular daily oscillation, with a smaller amplitude than the observed peaks of the following days. The matrix does not show the pattern that one might expect from a series with a daily cycle, such as dark diagonals at a distance of three patches, which with a stride of 8 hours correspond to 24 hours. Instead the diagonal itself is light, the weights grow with the distance between query and key, and the column of the last key patch is darker than its neighbours. The structure that produces such a matrix, queries, keys and values, is the subject of the rest of this section; the next frame quantifies what the map shows.

## Interpretation of the attention map {h=15eb7b0a}
Each row of the matrix is a softmax over 42 keys and sums to one, so uniform weights would give $1/42 = 2.4\%$ to each patch. The largest cell of the mean map is 3.6%: on average no patch dominates any other. The weights are smallest near the diagonal, 1.3% for the patch itself, 1.5% for the next patch and 1.8% for the patch three steps back, and largest at the ends of the window, where the first patch receives 2.8% and the last patch, which ends at the forecast origin, 2.7% of all weight.

The low weight of a patch on itself does not mean that its own content is lost. Each encoder layer adds the attention output to its input through the residual connection, so the information of a patch passes to the next layer whatever weight it gives itself, and the attention is free to collect information from elsewhere. A mean over 512 windows and over the heads can also hide sharp but variable patterns: if different windows attend to different patches, their average is close to uniform even though no single window attends uniformly. The mean map therefore shows what the model uses on average, and its lack of a daily structure says nothing about how a single forecast is formed. The frames that follow define the quantities behind such a map.

## Attention as a soft look-up {h=64e8fae6}
A dictionary returns the value stored under the key that matches a query exactly. Attention replaces the exact match by a similarity and the single answer by a weighted mean. A query $\mathbf{q}$ is compared with each of $n$ keys $\mathbf{k}_j$ through a score $s(\mathbf{q}, \mathbf{k}_j)$, the scores are turned into weights by the softmax, and the output is the weighted mean of the values $\mathbf{v}_j$,

$$ \mathbf{o} = \sum_{j=1}^{n} \alpha_j \mathbf{v}_j, \qquad \alpha_j = \frac{\exp\left(s(\mathbf{q}, \mathbf{k}_j)\right)}{\sum_{l=1}^{n} \exp\left(s(\mathbf{q}, \mathbf{k}_l)\right)}. $$ {#eq:softlookup}

The weights are positive and sum to one, so the output lies in the convex hull of the values. The softmax is a smooth version of the maximum: if one score exceeds the others by a wide margin, its weight approaches one and the look-up becomes exact; if all scores are equal, the output is the plain mean of the values. Because every step is differentiable, the scores, and through them the representations of queries and keys, can be learned by gradient descent.

The mechanism was introduced for machine translation by @BahdanauChoBengio2015. A recurrent encoder compressed a sentence into a single final state, which became a bottleneck for long sentences; their decoder instead computed, for each output word, a weighted mean of all encoder states, with weights from the similarity between the decoder state and each encoder state. In a forecasting model the same operation lets the representation of one time step draw directly on any other step of the window.

## Origins of attention {h=a9b16799}
@BahdanauChoBengio2015 used an additive score, $s(\mathbf{q}, \mathbf{k}) = \mathbf{w}^\top \tanh(W_1 \mathbf{q} + W_2 \mathbf{k})$: a small network with one hidden layer of $\tanh$ units that takes the query and the key and returns a scalar. Attention sat on top of a recurrent encoder and decoder; it improved how the decoder used the encoder states, but the states themselves were still computed one step after another. The work was done in Montréal, with Yoshua Bengio among the authors.

@VaswaniEtAl2017 removed the recurrence. In the Transformer the representation of each position is computed from the representations of all positions by attention alone, and the score is a scaled dot product, which for all pairs of positions is a single matrix product. This change made the whole sequence computable in parallel on graphics processors, and it is the form of attention in every model of this chapter.

## Scaled dot-product attention {h=8a950fee}
Let the $n$ tokens be stacked as the rows of a matrix $X \in \mathbb{R}^{n \times d}$, where $d$ is the model width. Queries, keys and values are three linear maps of the same tokens, $Q = X W^Q$, $K = X W^K$ and $V = X W^V$, with learned matrices $W^Q, W^K \in \mathbb{R}^{d \times d_k}$ and $W^V \in \mathbb{R}^{d \times d_v}$. The three roles are separated because a token should be able to ask for something different from what it offers: the query encodes what the position looks for, the key what it can be found by, and the value what it passes on when it is attended to. Equation (1) of @VaswaniEtAl2017 then computes all outputs at once,

$$ \mathrm{Attention}(Q, K, V) = \mathrm{softmax}\left(\frac{Q K^\top}{\sqrt{d_k}}\right) V, $$ {#eq:sdpa}

with the softmax applied to each row. Entry $(i, j)$ of $QK^\top$ is the dot product of query $i$ with key $j$; row $i$ of the softmax holds the weights of query $i$ over all keys, and row $i$ of the result is the soft look-up @eq:softlookup for that query.

The factor $1/\sqrt{d_k}$ controls the size of the scores. If the components of a query and a key are independent with mean zero and variance one, their dot product $\sum_{m=1}^{d_k} q_m k_m$ has mean zero and variance $d_k$. Without scaling, a wide model would produce scores with a standard deviation of several units, the softmax would put almost all weight on one key, and its gradients with respect to the other scores would be close to zero. Dividing by $\sqrt{d_k}$ returns the scores to unit variance whatever the width.

## Worked example: attention by hand (1/2) {h=9965e9a6}
The example uses three tokens whose queries, keys and values are given directly in two dimensions, so that $d_k = 2$ and the scaling factor is $\sqrt{2}$. Each entry of $S = QK^\top/\sqrt{2}$ is a dot product divided by $\sqrt 2 \approx 1.414$: the first query $(1, 0)$ has dot products 1, 1 and 0 with the three keys, which become 0.71, 0.71 and 0.00. The third query $(1, 1)$ has dot products 1, 2 and 1, and its scores are 0.71, 1.41 and 0.71.

The softmax of each row gives the weights. In the first row $e^{0.71} \approx 2.03$ appears twice and $e^{0} = 1$ once, so the weights are $2.03/5.06 = 0.401$ for the first two keys and $1/5.06 = 0.198$ for the third. The first query matches keys 1 and 2 equally, and the third key still receives almost a fifth of the weight although its score is zero: the softmax never assigns a weight of exactly zero. In the third row the score of key 2 is larger by 0.71 than the others, and its weight 0.503 is about twice the weight 0.248 of each of the other two keys, since $e^{0.71} \approx 2$. A difference in score acts on the weights multiplicatively.

## Worked example: attention by hand (2/2) {h=49d6c7ae}
Each output is the weighted mean of the value rows with the weights of its row of $A$. For the first token, $0.401 \cdot (2, 0) + 0.401 \cdot (0, 2) + 0.198 \cdot (4, 4) = (1.59, 1.59)$. The second token puts its weight on keys 2 and 3 and obtains $(2.00, 2.41)$, pulled towards the large third value $(4, 4)$. The outputs are new representations of the tokens, each a mixture of the values of all tokens.

A forecasting decoder may not use positions that lie after the position being computed. The causal mask enforces this by setting the scores of all keys $j > i$ to $-\infty$ before the softmax, so that their weights $e^{-\infty} = 0$ vanish and the remaining weights are renormalised over $j \le i$. The first token can then attend only to itself and copies its own value $(2, 0)$. The second token compares scores 0 and 0.71 for keys 1 and 2, and obtains weights 0.330 and 0.670. The third token sees all three keys, so its row is unchanged. The mask changes which information is used, not the formula.

## Multi-head attention {h=6dfb6796}
One attention produces one set of weights per query, a single pattern of relevance. Multi-head attention computes $m_H$ attentions in parallel, each with its own projections, and combines them:

$$ \mathrm{head}_h = \mathrm{Attention}\left(X W^Q_h, X W^K_h, X W^V_h\right), $$

$$ \mathrm{MultiHead}(X) = \left[\mathrm{head}_1, \dots, \mathrm{head}_{m_H}\right] W^O. $$ {#eq:multihead}

Each head works in a subspace of width $d_k = d_v = d/m_H$; the $m_H$ outputs are concatenated into a vector of width $d$ and mixed by $W^O \in \mathbb{R}^{d \times d}$. Splitting the width keeps the cost of the layer close to that of a single head of full width, while allowing several different weightings of the same tokens.

The reason for several heads is that one softmax averages. A single head that needs to draw on the value 24 hours back and on the value 168 hours back must split its weight between them and returns their mixture; two heads can each select one and pass both to the next layer. In a forecasting model the heads can follow different relations, such as the last day, the same hour a week earlier or another channel, although nothing in the training forces a head to specialise. The original model used $d = 512$ and $m_H = 8$ heads of width 64 (Section 3.2.2 of @VaswaniEtAl2017).

## Positional encoding and the order of the inputs {h=6efbbe55}
Attention has no notion of order. If the rows of $X$ are permuted by a permutation matrix $P$, the queries, keys and values are permuted in the same way, the score matrix becomes $P\,QK^\top P^\top$, the softmax acts on its rows unchanged, and the output becomes $P \cdot \mathrm{Attention}(Q, K, V)$. The layer is permutation equivariant: it would treat a time series and the same values in shuffled order identically, apart from the order of its outputs. For a time series this is unacceptable, so the position of each token has to be written into the token itself.

@VaswaniEtAl2017 (Section 3.5) add to each token a fixed vector of sines and cosines,

$$ \mathrm{PE}_{(t, 2i)} = \sin\left(t / 10000^{2i/d}\right), \qquad \mathrm{PE}_{(t, 2i+1)} = \cos\left(t / 10000^{2i/d}\right), $$ {#eq:posenc}

where $t$ is the position and $i = 0, \dots, d/2 - 1$ indexes pairs of dimensions. Each pair is a sinusoid of its own frequency, from one cycle per $2\pi$ positions down to very slow ones, so the vector identifies the position at several resolutions. For a fixed offset $k$, the pair at $t + k$ is a rotation of the pair at $t$ by an angle that depends on $k$ only; the authors chose this form so that the model could learn to attend by relative position.

The forecasting models use other encodings. PatchTST learns a free vector for each of its patch positions. Informer adds calendar features, such as the hour and the day of the week, to the embedding of each time step, and iTransformer gives the calendar stamps their own tokens. In a time series the calendar carries information that a pure index of position does not: two windows that start at different hours have the same positions but different daily phases.

## The encoder layer {h=7907a6ba}
An encoder layer has two sub-layers, each wrapped in a residual connection and a normalisation:

$$ Z = \mathrm{Norm}\left(X + \mathrm{MultiHead}(X)\right), \qquad X' = \mathrm{Norm}\left(Z + \mathrm{FFN}(Z)\right), $$ {#eq:encoder}

$$ \mathrm{FFN}(\mathbf{z}) = W_2\, \phi\left(W_1 \mathbf{z} + \mathbf{b}_1\right) + \mathbf{b}_2. $$

The two sub-layers divide the work. Attention mixes information across tokens, but for each token it only forms weighted means of linear maps of the tokens. The feed-forward network (FFN) supplies the non-linearity: it applies the same two-layer network, with the activation $\phi$ (the rectified linear unit, ReLU, or GELU) and an inner width $d_{ff}$, to each token separately, transforming the features of the token without looking at the others. In the original model $d_{ff} = 2048$, four times the width $d = 512$.

The residual connections make each sub-layer compute a correction to its input rather than a new representation. A stack of $N$ layers, $N = 6$ in @VaswaniEtAl2017, can therefore be trained by gradient descent even when deep, since the gradient reaches the lower layers through the identity paths. The output $X'$ has the same shape as $X$, $n$ tokens of width $d$, which allows layers to be stacked and a linear head to read the final tokens.

## Layer and batch normalisation {h=895bc619}
Layer normalisation (LN) of @BaKirosHinton2016 standardises each token over its own features,

$$ \mathrm{LN}(\mathbf{z}) = \boldsymbol\gamma \odot \frac{\mathbf{z} - \mu(\mathbf{z})}{\sigma(\mathbf{z})} + \boldsymbol\beta, $$ {#eq:layernorm}

where $\mu(\mathbf{z})$ and $\sigma(\mathbf{z})$ are the mean and standard deviation of the $d$ entries of $\mathbf{z}$, and $\boldsymbol\gamma$, $\boldsymbol\beta$ are learned scale and shift vectors. The statistics depend on one token only, so the operation is the same in training and in forecasting and does not depend on the batch.

Batch normalisation (BN) of @IoffeSzegedy2015 standardises along the other axis: each feature is standardised with its mean and variance over all tokens of the mini-batch, and running averages of these statistics replace them at test time. PatchTST uses BN in place of LN, motivated by the outliers that appear in the embeddings of time series. iTransformer keeps LN, but its tokens are whole channels, so LN over the features of a variate token removes the differences in level and scale between channels, an effect that in the other models is left to a separate normalisation of the input.

## The Transformer of 2017 {h=dacc4f76}
The figure is Figure 1 of @VaswaniEtAl2017: on the left the encoder, a stack of the layers of @eq:encoder, and on the right the decoder. The decoder has three sub-layers: masked self-attention over the outputs produced so far, cross-attention in which the queries come from the decoder and the keys and values from the encoder, and an FFN. The model was built for machine translation from English to German and to French.

Its decisive property was parallelism. A recurrent network must compute its states in order, while all positions of a Transformer layer are computed together by matrix products. In forecasting the roles translate directly: the encoder reads the window of past values, and the decoder emits the values of the horizon, either one step at a time as in translation, or, in most models of this chapter, all steps in one pass.

## Aidan Gomez, co-author of the Transformer {h=3d272513}
Aidan N. Gomez, one of the eight authors of @VaswaniEtAl2017, was an undergraduate intern at Google Brain in 2017 and later co-founded the language-model company Cohere. The paper became the common root of large language models and of the forecasting Transformers alike.

For this chapter the paper matters because its encoder layer is the layer of every model that follows. Informer, Autoformer, PatchTST and iTransformer keep its structure of attention, FFN, residual connections and normalisation; they differ in what a token is and in how the attention is computed. These two choices organise the rest of the chapter.

## Tokens of a time series {h=b65bf3a2}
A sentence comes already divided into words; a multivariate time series has no natural unit, and every forecasting Transformer has to choose one. With time-step tokens, as in Informer and Autoformer, a token is the vector of all channels at one time step. Attention then relates time points, the number of tokens equals the look-back $L$, and the cost grows with $L^2$. One time step carries little information, and channels of different nature are mixed in one vector from the first layer on.

Patch tokens, introduced for time series by PatchTST [@NieEtAl2023], take a segment of $P$ consecutive steps of one channel, much as the vision Transformer of @DosovitskiyEtAl2021 takes a square patch of pixels as a token. A token then holds a short local pattern, and the number of tokens falls roughly by the stride. Variate tokens, in iTransformer [@LiuEtAl2024], invert the roles: the whole window of one channel is a token, attention relates channels, and the number of tokens no longer depends on $L$. The TFT [@LimEtAl2021] builds mixed tokens: an LSTM processes the window and the horizon, and attention operates on its outputs, so each token already summarises its local neighbourhood. The choice of token sets both the cost and the inductive bias of the model.

## Cost of attention against the look-back window {h=28fce21f}
The chart counts the attention scores that one layer and one head must compute, as a function of the look-back window $L$ from 96 to 1,440 steps, on a log scale. Time-step tokens require $L^2$ scores. Patches of length $P = 16$ with stride $S = 8$ give $N = \lfloor (L - P)/S \rfloor + 2$ tokens and $N^2$ scores. The ProbSparse attention of Informer, defined in the next section, needs about $5 \lceil \ln L \rceil L$ scores. Variate tokens on ETTh1 give $11^2$ scores whatever $L$ is.

On a log scale a power law is a straight line whose slope is its exponent. The lines of time-step tokens and of patches are parallel, both quadratic in $L$, and the vertical distance between them is a constant factor. The ProbSparse line is flatter, since $L \ln L$ grows more slowly than $L^2$, and the line of variate tokens is flat.

## Interpretation of the cost of attention {h=c3e6be0e}
At the look-back of PatchTST, $L = 336$, time-step tokens produce $336^2 = 112{,}896$ scores per layer and head. The same window cut into patches of 16 with stride 8 gives $N = \lfloor 320/8 \rfloor + 2 = 42$ tokens and 1,764 scores, 64 times fewer. Since $N \approx L/S$, the ratio is close to $S^2 = 64$ for every window, which is why the two lines of the chart are parallel. With variate tokens, ETTh1 has 7 measured channels and 4 calendar tokens, 11 tokens and 121 scores.

ProbSparse attention lowers the cost of the time-step design to about $5 \lceil \ln 336 \rceil \cdot 336 = 10{,}080$ scores at $L = 336$, still several times more than the 1,764 scores of patches. Cost, however, decides only what fits in memory and how long training takes. Whether the cheaper tokens also forecast better is an empirical question, which the PatchTST, iTransformer and benchmark sections test on the ETT data.

## Question for the room {h=6d93ff46}
A Transformer reads 720 hourly values of one series, either as 720 time-step tokens or as patches of 16 values with stride 8. The question is which design has the cheaper attention, and by what factor.

## Answer {h=be68d736}
The patches. With $L = 720$, $P = 16$ and $S = 8$ the number of tokens is $N = \lfloor (720 - 16)/8 \rfloor + 2 = 88 + 2 = 90$, and attention computes $90^2 = 8{,}100$ scores per layer and head, against $720^2 = 518{,}400$ for time-step tokens, 64 times fewer.

The factor follows from the formula. For a long window $N \approx L/S$, so $N^2 \approx L^2/S^2$, and the saving is close to the square of the stride whatever the length of the window. Doubling the stride would cut the cost by about four, at the price of patches that no longer overlap.

## Recap: attention {h=111ea2d6}
Attention computes, for each token, a weighted mean of the values of all tokens, with weights from the softmax of scaled query–key products @eq:sdpa. Several heads allow several weightings at once, positions have to be added because attention ignores order, and the encoder layer combines attention, an FFN applied to each token, residual connections and LN or BN.

The choice of token sets the cost and the inductive bias: time steps, patches, whole channels or the outputs of an LSTM. The next section examines the first family, which keeps time-step tokens and changes the attention to make long windows affordable.

## @end
The refresher has fixed the notation of the chapter: queries, keys and values as linear maps of the tokens, the scaled dot-product attention @eq:sdpa, multi-head attention @eq:multihead and the encoder layer @eq:encoder with its normalisations. All forecasting Transformers that follow keep this layer and change two things: the token, which determines the number of scores and what one attention weight relates, and the way the weights are computed. The worked example and the cost chart give the scale of the problem: with time-step tokens the attention of a window of a few hundred steps already requires more than $10^5$ scores per layer and head.

# Informer and Autoformer: attention for long sequences
The first Transformers for long-horizon forecasting kept one token per time step and changed the attention so that long windows became affordable. This section presents the two designs that defined the long-horizon benchmark on the ETT data: Informer [@ZhouEtAl2021], which computes full attention only for the few queries whose weights are far from uniform, and Autoformer [@WuEtAl2021], which places a series decomposition inside the network and replaces attention between points by an aggregation of sub-series over the lags of highest auto-correlation. Autoformer is then replicated on ETTm2 with its published settings.

## Long sequence time-series forecasting {h=9fa84a74}
@ZhouEtAl2021 named the setting of these models long sequence time-series forecasting: input windows and horizons of hundreds of steps, and multivariate series in which all channels enter one model. Two obstacles stood in the way of the Transformer of 2017. The first is the quadratic cost of self-attention in time and memory, which grows with $L^2$ in each layer, and which a stack of layers over long inputs multiplies. The second is the decoder: a decoder that emits one step at a time, feeding each forecast back as input, needs $H$ passes for a horizon of $H$ steps and accumulates the errors of its own forecasts, as the recursive strategy of Chapter 3 does.

An earlier answer to the first obstacle was the LogSparse attention of @LiEtAl2019, in which each token attends only to positions at exponentially growing distances, $1, 2, 4, 8, \dots$ steps back, so that each token computes about $\log L$ scores and the cost of a layer is of order $L \log L$. The sparsity pattern is fixed in advance. Informer instead selects the queries that receive full attention from the data.

## Informer: ProbSparse attention {h=bba27c4c}
Informer starts from an observation about trained attention maps: most queries spread their weight almost uniformly over the keys, and only a few concentrate it on particular keys. A query with uniform weights returns approximately the mean of the values, so computing its scores in full is wasted effort. To find the informative queries, @ZhouEtAl2021 measure how far the weights of query $i$ are from uniform by

$$ M(\mathbf{q}_i, K) = \ln \sum_{j=1}^{L_K} e^{\mathbf{q}_i \mathbf{k}_j^\top / \sqrt{d}} - \frac{1}{L_K} \sum_{j=1}^{L_K} \frac{\mathbf{q}_i \mathbf{k}_j^\top}{\sqrt{d}}, $$ {#eq:probsparse}

the log-sum-exp of the scores of the query minus their mean, with $L_K$ the number of keys. Writing $p_j$ for the attention weights of the query and $u_j = 1/L_K$ for the uniform weights, a direct computation gives the Kullback–Leibler divergence $\mathrm{KL}(u \,\|\, p) = M(\mathbf{q}_i, K) - \ln L_K$. Hence $M \ge \ln L_K$, with equality exactly when the weights are uniform, and a large $M$ marks a query with a peaked distribution. The constant $\ln L_K$ does not affect the ranking of the queries.

Only the $u = c \ln L_Q$ queries with the largest $M$ compute full attention; the others output the mean of the values, which is what uniform weights would give. Computing $M$ exactly would itself need all scores, so it is approximated by the maximum minus the mean of the scores on $L_K \ln L_Q$ randomly sampled query–key pairs. Both steps cost of order $L \ln L$ (equations (2) to (4) of @ZhouEtAl2021); with the factor $c = 5$ of the paper the number of scores is about $5 \lceil \ln L \rceil L$, the green line of the cost chart.

## Informer: distilling and a one-pass decoder {h=ab5666d8}
Between two encoder layers Informer shortens the sequence by self-attention distilling,

$$ X_{j+1} = \mathrm{MaxPool}\left(\mathrm{ELU}\left(\mathrm{Conv1d}\left(\left[X_j\right]_{\mathrm{AB}}\right)\right)\right), $$

where $[X_j]_{\mathrm{AB}}$ is the output of attention block $j$, a one-dimensional convolution over time mixes neighbouring tokens, ELU is the exponential linear unit, and max-pooling with stride 2 halves the length. Each layer thus works on half as many tokens as the one below, the deeper layers are cheaper, and the pooling keeps the dominant features of each pair of neighbouring tokens.

The decoder is generative: its input consists of the last $L_{\text{token}}$ known values, the start token, followed by $H$ placeholders set to zero for the steps to forecast. Masked attention and cross-attention fill in the placeholders, and all $H$ steps are emitted in one forward pass, with no recursion and no accumulation of the model's own errors. Every input token is the sum of three embeddings: the projected values, a learned position and the calendar stamps of its time step.

## Autoformer: series decomposition inside the network {h=dcbf92c9}
@WuEtAl2021 build the classical decomposition of a series into trend and seasonal components into the network itself. The decomposition block (equation (1) of the paper) separates a window $\mathcal{X}$ of all channels into a trend, a moving average, and a seasonal part, the remainder:

$$ \mathcal{X}_t = \mathrm{AvgPool}\left(\mathrm{Padding}(\mathcal{X})\right), \qquad \mathcal{X}_s = \mathcal{X} - \mathcal{X}_t. $$ {#eq:decomp}

The moving average spans 25 steps, and the window is padded at each end with copies of its first and last values so that the trend has the same length as the window. The block has no parameters.

The block is applied after every attention and every FFN sub-layer, not only to the input. In the encoder the trend part of each block is discarded and only the seasonal part goes on, so the attention of the encoder works on series without slow movements. In the decoder the trend parts extracted by successive blocks are accumulated into a trend forecast. The idea is that of the classical decomposition into trend, seasonal component and remainder, but the separation is repeated on the hidden representations at every depth, so that the network can refine it as the representation changes.

## Autoformer: attention by auto-correlation {h=e978aac6}
Autoformer replaces the attention between time points by a dependence between sub-series one lag apart. For a stationary series the auto-correlation at lag $\tau$ is

$$ \mathcal{R}_{\mathcal{X}\mathcal{X}}(\tau) = \lim_{L \to \infty} \frac{1}{L} \sum_{t=1}^{L} \mathcal{X}_t \mathcal{X}_{t - \tau}, $$

and a high value of $\mathcal{R}(\tau)$ indicates that the series one lag $\tau$ earlier resembles the current one, as at the period of a seasonal cycle. Computing $\mathcal{R}$ directly for all $L$ lags costs $L^2$ products.

The Wiener–Khinchin theorem gives all lags at once. The auto-correlation is the inverse Fourier transform of the power spectrum,

$$ \mathcal{S}_{\mathcal{X}\mathcal{X}}(f) = \mathcal{F}(\mathcal{X}_t)\, \mathcal{F}^*(\mathcal{X}_t), \qquad \mathcal{R}_{\mathcal{X}\mathcal{X}}(\tau) = \mathcal{F}^{-1}\left(\mathcal{S}_{\mathcal{X}\mathcal{X}}(f)\right), $$ {#eq:wk}

where $\mathcal{F}$ is the fast Fourier transform (FFT) and $^*$ the complex conjugate. Two FFTs and one inverse FFT cost of order $L \log L$ (equation (8) of @WuEtAl2021). On a finite window the transform treats the window as periodic, so the auto-correlation computed in this way is circular: the window is wrapped around, and lag $\tau$ and lag $L - \tau$ give the same value. In the network the input series is replaced by its projections: $\mathcal{R}_{Q,K}(\tau)$ is the cross-correlation between the query series and the key series, so the lags at which the correlation is high are learned through the projections.

## Autoformer: time-delay aggregation {h=a610cd28}
Once the correlations are computed for all lags, Autoformer keeps the $k = \lfloor c \ln L \rfloor$ lags with the largest values, normalises their correlations by a softmax and aggregates the value series shifted by those lags:

$$ \mathrm{AutoCorrelation}(Q, K, V) = \sum_{i=1}^{k} \mathrm{Roll}(V, \tau_i)\, \hat{\mathcal{R}}(\tau_i), $$ {#eq:autocorr}

$$ \hat{\mathcal{R}}(\tau_1), \dots, \hat{\mathcal{R}}(\tau_k) = \mathrm{softmax}\left(\mathcal{R}_{Q,K}(\tau_1), \dots, \mathcal{R}_{Q,K}(\tau_k)\right). $$

$\mathrm{Roll}(V, \tau)$ shifts the value series by $\tau$ steps, circularly, so that the values that leave the window at one end re-enter at the other.

The comparison with attention clarifies the design. Dot-product attention weighs single tokens: each output time step is a mixture of other time steps. Auto-correlation weighs whole shifted copies of the series: the output is a mixture of the series as it was one period earlier, two periods earlier, and so on. If the series has period 24, a lag of 24 aligns each hour with the same hour of the previous day, and the aggregation transfers the shape of a whole cycle. With $c = 1$ and $L = 96$ the number of lags is $k = \lfloor \ln 96 \rfloor = 4$ (equation (6) of @WuEtAl2021).

## Decomposition and auto-correlation of one window {h=63119425}
The chart applies the two operations of Autoformer to one window of 96 hours of the ETTh1 oil temperature, ending on 25 December 2017, standardised with the training statistics. The left panel shows the input window, its trend, the moving average of 25 hours from @eq:decomp, and the seasonal part, the remainder. The right panel shows the circular auto-correlation $\mathcal{R}(\tau)$ of the seasonal part for the lags 0 to 95, computed by FFT as in @eq:wk, with the four lags of largest correlation in red.

The window lies in the test period, where the oil temperature is low, so the whole window lies below the training mean. The trend is almost flat over the four days and moves within a range of 0.29 standard deviations, while the seasonal part ranges over 0.53. The auto-correlation alternates between positive and negative values with a period of about 24 hours, with peaks near 24, 48 and 72 hours, and its pattern is symmetric about the middle of the lag axis, as a circular auto-correlation must be.

## Interpretation of the auto-correlation {h=47389fa3}
The seasonal part has a clear daily cycle: its auto-correlation is 0.61 at a lag of 24 hours and −0.53 at 12 hours, where the series is in opposite phase. Yet the four lags with the largest correlation are 0, 1, 2 and 95. Lag 0 always has correlation one, and the neighbouring lags 1 and 2 are high because the series is smooth from hour to hour. Lag 95 appears because the correlation is circular: lag $L - \tau$ equals lag $\tau$, so lag 95 is lag 1 seen from the other end of the window and has the same correlation. After the softmax the four weights are 0.302 for lag 0, 0.244 each for lags 1 and 95 and 0.209 for lag 2: the aggregation is close to an average of the series and its shifts by one or two hours, a smoothing, and the daily lag of 24 hours, with a correlation of 0.61, is not among the four selected lags.

The example shows when aggregation by lags works as intended: when the correlation at the period exceeds the correlation at the short lags, which in a smooth series requires either a sharp seasonal pattern or a selection rule that excludes the first lags. In the trained network the correlations are computed between learned projections of the queries and keys, not between the raw series, and the projections can suppress the short-lag correlation and sharpen the peaks at the period. The chart shows the mechanism on the input, not what a trained model selects.

## Autoformer: the architecture {h=045622f9}
The encoder has $N = 2$ layers. Each layer applies auto-correlation with a residual connection, decomposes the result, applies the FFN with a residual connection and decomposes again:

$$ \mathcal{S}^{1} = \mathrm{Decomp}\left(\mathrm{AutoCorr}(\mathcal{X}) + \mathcal{X}\right), \qquad \mathcal{S}^{2} = \mathrm{Decomp}\left(\mathrm{FFN}(\mathcal{S}^{1}) + \mathcal{S}^{1}\right), $$

where $\mathrm{Decomp}$ returns the seasonal part of @eq:decomp and discards the trend. The encoder thus passes on a representation of the seasonal pattern of the window.

The decoder, with $M = 1$ layer, starts from the last $L/2$ steps of the window followed by $H$ placeholders, and runs two paths. The seasonal path applies auto-correlation within the decoder input and cross auto-correlation with the output of the encoder, where the decoder supplies the queries and the encoder the keys and values. The trend path collects the trend parts removed by each decomposition block of the decoder, projects them to the channels and adds them to an initial trend. The forecast is the sum of the seasonal and trend paths over the $H$ steps of the horizon. The design mirrors a classical forecast that projects the trend and the seasonal pattern separately and adds them.

## Replication: Autoformer on ETTm2 {h=87beb886}
The replication uses the specification of Section 4 of @WuEtAl2021 and of the official script for ETTm2: an input window of 96 steps, a decoder start of 48 steps, width $d = 512$ with 8 heads and an inner FFN width $d_{ff} = 2048$, 2 encoder layers and 1 decoder layer, a moving average of 25 steps, the factor $c = 1$ in the number of lags and dropout 0.05. Training uses Adam with a learning rate of $10^{-4}$, halved after each epoch, batches of 32 windows and the MSE loss, for at most 10 epochs with early stopping after 3 epochs without improvement on the validation split.

The data are those of Chapter 7: ETTm2 with 12 months of training, 4 of validation and 4 of test, every channel standardised with the mean and standard deviation of its training part. The result is compared with the column ETTm2 of Table 1 of @WuEtAl2021, input length 96, which reports the MSE and MAE on standardised data at the horizons 96, 192, 336 and 720 steps, together with the result of Informer on the same data. With quarter-hourly data the input of 96 steps covers exactly one day.

## Autoformer on ETTm2: replicated and published {h=f0125211}
The chart compares, on a log scale, the test MSE of the replicated Autoformer at the four horizons of the benchmark, 96, 192, 336 and 720 quarter-hours, with the values published in Table 1 of @WuEtAl2021, shown as dashed lines for Autoformer and for Informer. All errors are computed on the standardised data, over the rolling windows of the test split, one window for every admissible origin, so each point is an average over several thousand forecasts.

The vertical axis is logarithmic, so equal vertical distances correspond to equal ratios of errors. The replicated line of Autoformer lies on its published line from 192 steps on, where the dashed line is hidden behind it, and slightly below it at 96 steps; it rises slowly from 96 to 720 steps. The published line of Informer lies above Autoformer at every horizon and rises steeply from 192 steps on. The distance between the two designs at long horizons is far larger than the distance between the replication and the published Autoformer, which the next frame quantifies.

## Autoformer on ETTm2: table of scores {h=2340f81c}
The replicated MSE of Autoformer on ETTm2 is 0.241, 0.282, 0.340 and 0.424 at 96, 192, 336 and 720 steps, against 0.255, 0.281, 0.339 and 0.422 in Table 1 of @WuEtAl2021; the MAE is 0.324, 0.341, 0.374 and 0.420, against 0.339, 0.340, 0.372 and 0.419. The largest absolute gap in MSE over the four horizons is 0.014, at 96 steps, where the replication is the more accurate; at the three longer horizons the two agree to within 0.002. Early stopping ended training after 4 epochs at the first three horizons and after 5 at 720 steps, within the budget of 10.

Table 10 of @WuEtAl2021 reports a standard deviation of about 0.02 in MSE over repeated runs at $H = 96$. The gap of 0.014 is smaller than this spread, so the replicated and published results are consistent with each other as two runs of the same specification. Informer, reported in the same table, has an MSE of 0.365 at 96 steps, 0.533 at 192, 1.363 at 336 and 3.379 at 720: its error grows much faster with the horizon, while that of Autoformer grows by less than a factor of two over the same range.

## The group behind Autoformer and iTransformer {h=a14eb5ac}
Autoformer and iTransformer come from the same group, the group of Mingsheng Long at the School of Software of Tsinghua University in Beijing. Autoformer [@WuEtAl2021] appeared at NeurIPS 2021, and iTransformer [@LiuEtAl2024] at ICLR 2024. The first paper proposes a new attention mechanism over time steps; the second keeps the standard attention and changes the token.

The group also maintains the Time-Series-Library, an open code base that implements many long-horizon models on the same data loaders and splits. Shared code of this kind makes results comparable across papers, because the splits, the standardisation and the scoring are identical; the replications of Autoformer and iTransformer in this chapter use its scripts.

## Question for the room #2 {h=580eb43d}
With $c = 1$, Autoformer selects $k = \lfloor \ln 96 \rfloor = 4$ lags from a window of 96 steps. On hourly data with a daily cycle the window covers four days. The question is what happens when the window is 96 quarter-hours, as in the ETTm2 setting of the replication.

## Answer #2 {h=72a1d0d3}
Ninety-six quarter-hours are 24 hours, so the daily period equals the length of the window. A lag of 96 steps is not available within the window, and the circular auto-correlation at lag 96 is simply lag 0. The lags with the largest correlations are then the short ones, a few quarter-hours, where a smooth series correlates highly with itself, and the aggregation reduces to a local smoothing.

The period aggregation, the central idea of the mechanism, therefore has little to work with on a window of one period. The daily cycle has to be carried by other parts of the model, such as the trend path and the decoder input, or by a longer window that contains several periods.

## Recap: Informer and Autoformer {h=7f5af57c}
Informer keeps time-step tokens and cuts the cost of attention by computing full attention only for the most peaked queries, shortens the sequence between layers by distilling, and emits the whole horizon in one pass; its published error on ETTm2 grows quickly with the horizon. Autoformer decomposes every intermediate representation into trend and seasonal parts and replaces attention between points by an aggregation of whole sub-series over the lags of highest auto-correlation, computed by FFT.

Autoformer is replicated on ETTm2 with its published settings: the replicated MSE lies within 0.014 of Table 1 of @WuEtAl2021 at every horizon, inside the spread of about 0.02 over runs reported in Table 10. Both designs change how attention is computed while keeping one token per time step; the models of the following sections change the tokens themselves.

## @end
The two models of this section answer the cost of attention over long windows while keeping time-step tokens. ProbSparse attention @eq:probsparse keeps the queries whose weights are far from uniform, and auto-correlation @eq:autocorr replaces point-wise attention by an aggregation over lags computed through @eq:wk. The example window of ETTh1 showed the limit of the lag selection: in a smooth series the short lags dominate the correlation, and the daily period enters the top lags only if it stands out. The published table shows the gap between the two designs at long horizons, and the replication with the exact specification reproduces the Autoformer column, from an MSE of 0.241 at 96 steps to 0.424 at 720 steps against 0.255 and 0.422 published.

# Temporal Fusion Transformer (TFT)
The Temporal Fusion Transformer of @LimEtAl2021 addresses a different problem from the long-horizon models. Its targets are many related series, its horizon is a day or a week, and its inputs are of three kinds: attributes of each series that do not change, quantities observed only up to the forecast origin, and quantities known in advance for the whole horizon, such as the calendar or a published load forecast. Its outputs are quantiles, and its design aims at weights that can be read. This section specifies the model component by component, with the equations of the paper, and defines the loss and the accuracy measure with which it was published.

## Multi-horizon forecasting with mixed inputs {h=a969bae3}
@LimEtAl2021 forecast, for each series $i$ and origin $t$, the quantile $q$ of the target $\tau$ steps ahead,

$$ \hat y_i(q, t, \tau) = f_q\left(\tau, y_{i, t-k:t}, \mathbf{z}_{i, t-k:t}, \mathbf{x}_{i, t-k:t+\tau}, \mathbf{s}_i\right), $$ {#eq:tftforecast}

for $\tau = 1, \dots, \tau_{\max}$, from the last $k$ observations of the target $y$, of the past-observed inputs $\mathbf{z}$ and of the known inputs $\mathbf{x}$, the values of $\mathbf{x}$ up to the target time $t + \tau$, and the static covariates $\mathbf{s}_i$.

The distinction between the three kinds of input is the point of the formula. Static covariates, such as the identity of a customer or of a market, do not change over time and condition the whole model. Past-observed inputs, such as the realised load, are available only up to the origin $t$. Known inputs, such as the hour, the day of the week, holidays and the forecasts of generation and load published before the auction, are available for the whole horizon, and their indices in @eq:tftforecast run to $t + \tau$. A model that cannot tell the kinds apart must either drop the future values of the known inputs or risk using values that are not available at the origin.

## The TFT architecture {h=df1cae05}
The diagram simplifies Figure 2 of @LimEtAl2021 and is read from top to bottom. Each kind of input has its own entry point: the static covariates feed static encoders, which produce context vectors; the past and the known future inputs each pass through a variable selection network, which weights the inputs at each time step. An LSTM encoder reads the selected past inputs and an LSTM decoder continues over the horizon with the selected known inputs. The states of both are enriched with the static context, passed to an interpretable multi-head attention over all positions, and turned by a final gated block into the quantile forecasts.

The red boxes mark the components that use the static context or select inputs; these are the parts that distinguish the TFT from an encoder–decoder LSTM with attention on top. Not drawn are the gated skip connections around each block, through which the network can bypass a component it does not need, and the context vectors that initialise the LSTM. The following frames give the equations of each component.

## Gating: GLU and the gated residual network {h=5b2dca5f}
The basic unit of the TFT is the gated linear unit (GLU) of @DauphinEtAl2017,

$$ \mathrm{GLU}_\omega(\boldsymbol\gamma) = \sigma\left(W_{4,\omega} \boldsymbol\gamma + \mathbf{b}_{4,\omega}\right) \odot \left(W_{5,\omega} \boldsymbol\gamma + \mathbf{b}_{5,\omega}\right), $$

a linear map of the input multiplied, element by element, by a gate between 0 and 1, the logistic function $\sigma$ of a second linear map. The index $\omega$ identifies the block, since every block has its own weights. Where the gate is near zero, the corresponding output is suppressed whatever the linear part computes.

The gated residual network (GRN) wraps a small non-linear network in a GLU and a residual connection (equations (2) to (4) of @LimEtAl2021):

$$ \boldsymbol\eta_2 = \mathrm{ELU}\left(W_{2,\omega} \mathbf{a} + W_{3,\omega} \mathbf{c} + \mathbf{b}_{2,\omega}\right), \qquad \boldsymbol\eta_1 = W_{1,\omega} \boldsymbol\eta_2 + \mathbf{b}_{1,\omega}, $$

$$ \mathrm{GRN}_\omega(\mathbf{a}, \mathbf{c}) = \mathrm{LN}\left(\mathbf{a} + \mathrm{GLU}_\omega(\boldsymbol\eta_1)\right). $$ {#eq:grn}

Here $\mathbf{a}$ is the input and $\mathbf{c}$ an optional context vector, such as a static context, which shifts the hidden layer $\boldsymbol\eta_2$. If the gate closes, the GLU outputs zero and the GRN returns $\mathrm{LN}(\mathbf{a})$, a normalised copy of its input: the block is switched off. The network can therefore learn how much non-linear processing each component should apply, from none to the full transformation, and depth that the data do not support is skipped. On small or noisy data sets this is a form of regularisation built into the architecture.

## Variable selection networks {h=911daaf7}
Every input $j$ is first embedded into $d$ dimensions, by a linear map if it is real-valued and by an embedding table if it is categorical, giving $\boldsymbol\xi^{(j)}_t$ at time $t$. The variable selection network computes one weight per input and time step and forms a weighted sum of the processed inputs (equations (6) to (8) of @LimEtAl2021):

$$ \mathbf{v}_{\chi_t} = \mathrm{softmax}\left(\mathrm{GRN}_{v_\chi}\left(\Xi_t, \mathbf{c}_s\right)\right), \qquad \tilde{\boldsymbol\xi}_t = \sum_{j=1}^{m_\chi} v^{(j)}_{\chi_t}\, \mathrm{GRN}_{\xi(j)}\left(\boldsymbol\xi^{(j)}_t\right), $$ {#eq:vsn}

where $\Xi_t$ is the vector of all $m_\chi$ embedded inputs at time $t$ and $\mathbf{c}_s$ the selection context from the static covariates. Each input is processed by its own GRN, with weights shared over time, and the softmax weights decide how much of each enters the combined input $\tilde{\boldsymbol\xi}_t$.

The weights depend on the time step and, through $\mathbf{c}_s$, on the series, so the network can rely on the calendar for one customer and on the recent load for another. Because they are softmax weights, they are positive and sum to one at each time step, and their mean over a test set gives a ranking of the inputs by the share of the combined input they supply. This ranking is the variable importance reported by @LimEtAl2021. It describes the use of each input by a fitted network; it is not a test of whether the input improves the forecast, a point taken up in the price case study.

## Static context, LSTM and enrichment {h=16f248b6}
Four GRNs turn the embedded static covariates into four context vectors with four roles: $\mathbf{c}_s$ conditions the variable selection, $\mathbf{c}_e$ enriches the temporal features, and $\mathbf{c}_c$ and $\mathbf{c}_h$ initialise the cell state and the hidden state of the LSTM encoder. The identity of a series thus influences which inputs are used, where the LSTM starts and how the temporal features are read.

Local processing is done by an LSTM encoder over the $k$ past steps and an LSTM decoder over the $\tau_{\max}$ steps of the horizon. Its outputs $\boldsymbol\phi(t, n)$, for positions $n$ from $-k$ to $\tau_{\max}$ around the origin $t$, are combined with the selected inputs through a gated skip connection,

$$ \tilde{\boldsymbol\phi}(t, n) = \mathrm{LN}\left(\tilde{\boldsymbol\xi}_{t+n} + \mathrm{GLU}_{\tilde\phi}\left(\boldsymbol\phi(t, n)\right)\right). $$

The LSTM plays the role of the positional encoding: it processes the steps in order, so each of its outputs carries the position and the local pattern around it, such as the shape of the last few hours. Static enrichment, $\boldsymbol\theta(t, n) = \mathrm{GRN}_\theta\left(\tilde{\boldsymbol\phi}(t, n), \mathbf{c}_e\right)$, then adds the static context to every position, since the importance of a temporal pattern can depend on the series. The enriched features are the tokens of the attention layer.

## Interpretable multi-head attention {h=4cd2f873}
In standard multi-head attention each head has its own value projection, so the weights of different heads multiply different values, and averaging the weights across heads does not describe what the layer computes. The TFT shares the value projection $W_V$ across heads and averages the heads (equations (13) to (16) of @LimEtAl2021):

$$ \tilde H = \frac{1}{m_H} \sum_{h=1}^{m_H} \mathrm{softmax}\left(\frac{Q W^{(h)}_Q \left(K W^{(h)}_K\right)^\top}{\sqrt{d_{\mathrm{attn}}}}\right) V W_V, $$ {#eq:imha}

$$ \mathrm{InterpretableMultiHead}(Q, K, V) = \tilde H\, W_H. $$

Since $V W_V$ is common to all heads, the sum can be rearranged as $\tilde H = \bar A\, V W_V$, with $\bar A = \frac{1}{m_H}\sum_h A_h$ the mean of the attention matrices of the heads. The layer is therefore exactly one attention with weights $\bar A$, and row $\bar A_{i\cdot}$ states how much each position contributes to position $i$.

The heads still differ in their query and key projections, so they can attend to different patterns, but they combine into one pattern over time. Averaged over many forecasts, the weights by distance between query and key show which past positions the model uses, for instance peaks at 24 and 168 hours for a daily and weekly cycle. The decoder positions are masked so that each attends only to itself and earlier positions, which keeps the forecast of each step free of information from later steps.

## Quantile outputs and the training loss {h=4d3c108c}
The output layer is linear, with one set of weights for each quantile level:

$$ \hat y(q, t, \tau) = W_q\, \tilde{\boldsymbol\psi}(t, \tau) + b_q, \qquad q \in \{0.1, 0.5, 0.9\}, $$

where $\tilde{\boldsymbol\psi}(t, \tau)$ is the output of the last gated block at lead time $\tau$. The three quantiles share the whole network and differ only in the final projection. The training loss (equations (24) and (25) of @LimEtAl2021) averages the quantile loss over the training windows $\Omega$, the quantile levels and the lead times:

$$ \mathcal{L}(\Omega, W) = \sum_{y_t \in \Omega} \sum_{q} \sum_{\tau=1}^{\tau_{\max}} \frac{\mathrm{QL}\left(y_t, \hat y(q, t - \tau, \tau), q\right)}{M\, \tau_{\max}}, $$

$$ \mathrm{QL}(y, \hat y, q) = q\, (y - \hat y)_+ + (1 - q)\, (\hat y - y)_+, $$ {#eq:ql}

with $M$ the number of windows and $(u)_+ = \max(u, 0)$.

QL is the pinball loss of Chapter 4. Its expected value is minimised by the true $q$-quantile: for a target with distribution function $F$, the derivative of $\E[\mathrm{QL}(Y, \hat y, q)]$ with respect to $\hat y$ is $-q\,(1 - F(\hat y)) + (1 - q)\,F(\hat y) = F(\hat y) - q$, which vanishes at $F(\hat y) = q$. Training on the sum of three pinball losses therefore pushes each output towards the corresponding conditional quantile, without any assumption on the shape of the distribution, in contrast with DeepAR, which fits the parameters of a chosen likelihood. Nothing in the loss prevents two quantiles from crossing.

## The q-Risk measure {h=e967f727}
The accuracy measure of @LimEtAl2021 (equation (26)) normalises the total quantile loss on the test windows $\tilde\Omega$ by the total absolute value of the targets:

$$ q\text{-Risk} = \frac{2 \sum_{y_t \in \tilde\Omega} \sum_{\tau=1}^{\tau_{\max}} \mathrm{QL}\left(y_t, \hat y(q, t - \tau, \tau), q\right)}{\sum_{y_t \in \tilde\Omega} \sum_{\tau=1}^{\tau_{\max}} |y_t|}. $$ {#eq:qrisk}

Because numerator and denominator are sums over all series, the measure is scale-free in the aggregate: a customer with a large consumption contributes more to both sums, and the ratio does not depend on the unit. It is reported separately for each level, as P50 for $q = 0.5$ and P90 for $q = 0.9$.

The factor 2 sets the scale. At $q = 0.5$ the quantile loss is $\mathrm{QL}(y, \hat y, 0.5) = \frac{1}{2}|y - \hat y|$, so the P50 q-Risk equals $\sum |y_t - \hat y_t| / \sum |y_t|$, the normalised deviation (ND) used for DeepAR in Chapter 6. The q-Risk is the same measure as the $\rho$-risk of @SalinasEtAl2020, so the TFT and DeepAR tables can be compared directly, provided they are computed on the same test windows.

## Worked example: the quantile loss {h=0154dea2}
Take one hour with an observed day-ahead price of $y = 50$ EUR/MWh and forecasts $\hat y(0.1) = 42$, $\hat y(0.5) = 47$ and $\hat y(0.9) = 58$. The 0.1 quantile lies 8 below the price, so only the first term of @eq:ql is active and $\mathrm{QL} = 0.1 \cdot 8 = 0.8$. The median lies 3 below, and $\mathrm{QL} = 0.5 \cdot 3 = 1.5$. The 0.9 quantile lies 8 above, so only the second term is active and $\mathrm{QL} = (1 - 0.9) \cdot 8 = 0.8$. The three terms sum to 3.1.

The asymmetry of the weights is what makes the loss elicit quantiles. For the 0.9 quantile an error of one unit costs 0.1 when the forecast lies above the price and 0.9 when it lies below, nine times more. A forecaster minimising the expected loss therefore places $\hat y(0.9)$ high enough that the price exceeds it only one time in ten. In the example the 0.1 and 0.9 quantiles are both 8 away from the price and receive the same loss, 0.8, because each lies on the side where its weight is small.

## The published TFT specification {h=d27d1ae0}
For the electricity data, Table 1 of @LimEtAl2021 gives a look-back of $k = 168$ hours, one week, and a horizon of $\tau_{\max} = 24$ hours; a state size of 160, 4 attention heads and dropout 0.1; batches of 64 windows, a learning rate of 0.001 and a maximum gradient norm of 0.01. Appendix A and the authors' code complete the training: Adam for at most 100 epochs with early stopping after 5 epochs without improvement, on 450,000 training and 50,000 validation windows drawn at random. The known inputs are the hour, the day of the week and a time index, and the only static input is the identity of the customer.

Table 2 of the paper reports on this data set a P50 q-Risk of 0.055 and a P90 q-Risk of 0.027 for the TFT, against 0.075 and 0.040 for DeepAR. These are the numbers that the replication in the next section is compared with. The published values are single numbers, without an interval over seeds or test periods, so a replication that lands near them is consistent with them but cannot be tested against them.

## Recap: the TFT {h=d70246c8}
The TFT separates three kinds of input, static, past-observed and known in the future, and gives each its own path. Gated residual networks let the model switch off components it does not need, and variable selection networks weight the inputs at each time step, with weights that rank the inputs inside the fitted model.

An LSTM encoder and decoder handle local patterns and positions, and interpretable multi-head attention, with one value projection shared by the heads, relates positions far apart with a single readable pattern of weights. The outputs are quantiles trained with the pinball loss and scored by the q-Risk. The next two sections apply the model to the electricity data of the paper and to day-ahead prices with covariates.

## @end
The TFT is the most elaborate model of the chapter, and each of its components answers a specific need: the GRN @eq:grn controls complexity, the variable selection network @eq:vsn handles many heterogeneous inputs, the static context lets one global model treat each series differently, the interpretable attention @eq:imha gives one pattern of weights over time, and the quantile loss @eq:ql produces calibrated intervals without a parametric likelihood. The q-Risk @eq:qrisk connects its results with those of DeepAR. The published specification fixes the settings for the electricity data, and the replication that follows uses them.

# Case study: TFT on the electricity data
The first case study replicates the electricity experiment of @LimEtAl2021 with the specification of the previous section. The model is trained on the hourly consumption of the UCI customers [@Trindade2015], scored by the P50 and P90 q-Risk on the test week, compared with Table 2 of the paper and with DeepAR and the other models of Chapter 6 on the same forecast origins, and opened up through its selection weights and attention by lag.

## Replication: TFT on the electricity data {h=5613aab4}
The data follow Appendix A of @LimEtAl2021: the 369 customers of the UCI data that have consumption in 2014, in kW per hour, with validation from 8 August 2014 and a test week from 1 to 7 September 2014; training uses the earlier hours of 2014. The model is the TFT of the previous section, written in PyTorch with the settings of Table 1. The authors' implementation is written in Keras, and two of its defaults are kept because they affect training: the Glorot initialisation of the weights and gradient clipping applied to each weight tensor separately, rather than to the norm of all gradients together.

The training budget departs from the paper: at most 8 epochs instead of 100, on the published 450,000 training and 50,000 validation windows. Training stopped early after 6 epochs, and the weights kept are those of epoch 1, since no later epoch lowered the validation loss. The test set contains 53,505 windows: every hourly origin of the test week whose 24-hour horizon lies inside the week, which gives $168 - 24 + 1 = 145$ origins for each of the 369 customers.

## TFT on the electricity data: q-Risk {h=df832fac}
The chart compares the P50 and P90 q-Risk of the replicated TFT on the test week, 1 to 7 September 2014, with the values reported in Table 2 of @LimEtAl2021 for the TFT and for DeepAR. The replicated TFT has a P50 q-Risk of 0.059 against 0.055 reported, and a P90 q-Risk of 0.029 against 0.027. The reported DeepAR values are 0.075 and 0.040.

The q-Risk @eq:qrisk divides the summed quantile loss by the summed absolute consumption, so the bars read as relative errors: a P50 of 0.059 means that the absolute errors of the median forecasts add up to 5.9% of the total consumption of the test week. On both quantiles the replicated bar lies between the reported TFT and the reported DeepAR, closer to the TFT.

## Interpretation of the electricity replication {h=85bc7b42}
The replication comes close to the published values without matching them: 0.059 against 0.055 for the P50 q-Risk and 0.029 against 0.027 for the P90. The coverage of the interval between the 0.1 and 0.9 quantiles is 76.5% on the test windows, against a nominal 80%: the intervals are slightly too narrow, and more observations fall outside them than the quantile levels imply.

Two sources of the gap are visible in the design. The network was trained for 6 epochs, with the weights of the first, against a budget of up to 100 epochs in the paper, and with one seed; the authors in addition selected their hyperparameters by a random search on the validation data, and the replication uses the selected values without a search. The result is also a single test week. The published number is itself a point estimate for one week with no interval, so the gap of 0.004 in the P50 cannot be tested against it, and a replication that lies this close is consistent with the published result rather than a confirmation of its exact value.

## TFT against the models of Chapter 6 {h=b62341b4}
The table places the TFT on the evaluation design of Chapter 6: the 7 daily origins at 00:00 of the test week, each with a forecast of the next 24 hours, for the 369 customers, scored by the q-Risk on kW. On these windows the TFT has a P50 q-Risk of 0.064 and a P90 of 0.030, DeepAR 0.074 and 0.035, the median of LightGBM 0.062, and the seasonal naive forecast, which repeats the consumption of one week earlier, 0.091. The TFT values differ from those of the previous frame because only the midnight origins are scored here.

The TFT has a lower q-Risk than DeepAR on both quantiles, and all models are clearly ahead of the seasonal naive forecast. The lowest P50 belongs to LightGBM, 0.062 against 0.064 for the TFT, but LightGBM produces point forecasts only, so its P90 is not defined and it offers no interval. With 7 origins and no test of the differences reported, a gap of 0.002 in the P50 is not evidence that one model is more accurate than the other on this data; it shows that a gradient-boosted tree with calendar and lag features remains a strong benchmark for the median.

## Variable importance on the electricity data {h=6097caa9}
The table compares the mean selection weights of the replicated TFT with Table B.4 of @LimEtAl2021. For the past inputs the replication gives 0.471 to the hour, 0.093 to the day of the week, 0.081 to the time index and 0.354 to the past power usage, against medians of 0.462, 0.099, 0.077 and 0.359 in the paper. For the known future inputs it gives 0.695 to the hour, 0.211 to the day of the week and 0.093 to the time index, against 0.738, 0.124 and 0.137. The replication reports means over the test windows and the paper medians, so the comparison is approximate, but the ranking is the same in both: the hour dominates, followed by the past usage among the past inputs.

The attention by lag shows the cycles of consumption. The mean attention weight at a lag of 24 hours is 29.39% and at 168 hours 13.18%, against a mean of 0.58% over all lags, and the largest weights fall at lags of 24, 168 and 48 hours. The decoder steps therefore draw mostly on the same hour one day and one week earlier, the daily and weekly cycles that the seasonal naive forecasts of Chapter 1 exploit.

## @end
The electricity replication reproduces the published TFT result to within a few thousandths of q-Risk, with a training budget far below that of the paper, and the selection weights and attention by lag agree with the published reading: the hour of the day dominates the inputs, and the attention concentrates on lags of one day and one week. On the daily origins of Chapter 6 the TFT is ahead of DeepAR on both quantiles, while LightGBM has a slightly lower P50 for the median forecast. The next section moves the model to a market where covariates known in advance should matter more.

# Case study: TFT with covariates on day-ahead prices
The second case study moves the TFT to a setting where its handling of known inputs should matter: day-ahead electricity prices, for which forecasts of load and generation for the next day are published before the auction. The open benchmark of @LagoEtAl2021 supplies the prices of France and Belgium, the French forecasts and a strong statistical reference, the LEAR model recalibrated every day. The section describes the data, the design of the comparison, the accuracy and calibration of the forecasts, and what the weights of the network can and cannot tell.

## Day-ahead prices of France and Belgium {h=9a627a78}
The chart shows the daily mean of the hourly day-ahead prices of France and Belgium, in EUR/MWh, from 9 January 2011 to 31 December 2016, the data of the open benchmark of @LagoEtAl2021; the shaded area marks the test years 2015 and 2016. The benchmark also provides the French day-ahead forecasts of total generation and of load, published before the auction and therefore known for every hour of the day being forecast.

The two series move together for most of the period, around a level of a few tens of EUR/MWh, but they separate at times: the largest French spike, in February 2012, has no Belgian counterpart of the same size, and several Belgian spikes, two of them in the autumn of 2015, stand far above the French prices. Daily means smooth the hourly extremes, which are larger than the chart shows.

## Interpretation of the price data {h=146716aa}
The two markets are coupled through interconnectors, but the coupling is partial: the correlation of the hourly prices of France and Belgium is 0.60. Both series have spikes in both directions. The highest hourly price is 1,938 EUR/MWh in France and 2,999 EUR/MWh in Belgium, and the lowest is −200 EUR/MWh in both markets; negative prices occur when inflexible generation exceeds demand and producers pay to keep running. A squared-error loss would be dominated by such hours, which is one reason why the benchmark scores forecasts by the absolute error.

The covariates are informative but far from sufficient. The French load forecast has a correlation of 0.49 with the French price, and the French generation forecast 0.41. These correlations come from the daily and seasonal cycles that price and load share, and the remaining variation must come from the price history, the calendar and the non-linear effects that a model can learn.

## Difficulty of forecasting Belgian prices {h=19636011}
Nuclear plants supply about half of Belgian electricity output, and several Belgian reactors were offline for long periods between 2014 and 2016. With less domestic supply, Belgian prices depended more on imports and at times rose above the French ones, a situation in which the Belgian spikes of the test years occur.

The benchmark makes this harder to model. Its covariates are French only, also for the Belgian market, so a shortage of Belgian supply is not announced by any input; the model sees it only once it has appeared in the past prices. Belgian forecast errors are therefore expected to be larger than French ones for every model, and a comparison of models has to be made within each market.

## Design of the price experiment {h=602b7a5a}
The comparison follows the open benchmark of @LagoEtAl2021. The test years are 2015 and 2016, and on each day the 24 hourly prices of the next day are forecast. The statistical reference is LEAR, a linear autoregression of the price on its lags and on the covariates, estimated with a lasso penalty and recalibrated every day on the latest data; as in Section 5.1 of the paper, its forecast is the average of the forecasts from four calibration windows of different lengths, which reduces the dependence on a single choice of window.

The TFT receives the three kinds of input it was designed for. The past input is the price of the market over the 168 hours up to midnight before the delivery day, all of which are known when the forecast is made on the day before. The known future inputs are the French day-ahead forecasts of generation and load, the hour, the day of the week and public holidays. The static input is the market, so one model serves France and Belgium together. The settings are those of the electricity TFT, without a search for prices; the model is fitted once for each test year, with the last 91 days before the year as validation, for at most 20 epochs, and both fits stopped after 6 epochs. The network has 2,970,463 weights, while LEAR estimates a sparse linear model each day.

## TFT, LEAR and the naive forecast by year {h=d18950d1}
The chart shows the mean absolute error (MAE), in EUR/MWh, of the median of the TFT, of LEAR and of the naive forecast in each market and each test year; together the two years have 731 test days of 24 hours. The naive forecast repeats the price of the same hour one day earlier, and one week earlier on Mondays, Saturdays and Sundays, whose profiles differ from that of the preceding day.

In France LEAR has the lowest error in both years and the TFT lies between LEAR and the naive forecast, further from LEAR in 2016. In Belgium the errors are larger for all three forecasts, in line with the scarcity episodes described earlier, and the ranking changes with the year: in 2015 the TFT bar is slightly below that of LEAR, while in 2016 LEAR is clearly ahead. The naive forecast is the least accurate in every panel.

## Accuracy and tests on the prices {h=09b3dfb1}
Over both test years the MAE in France is 4.92 EUR/MWh for the TFT, 3.99 for LEAR and 5.97 for the naive forecast; in Belgium it is 6.67, 6.27 and 8.20. The differences are tested with the Diebold–Mariano test as applied by @LagoEtAl2021: the loss of a day is the sum of the 24 absolute errors of that day, so that the 24 hours, whose errors are strongly correlated, form one observation, and the test statistic is computed on the 731 daily loss differentials, TFT minus the other forecast. A negative statistic means that the TFT has the smaller loss.

Against LEAR the statistics are $t = +11.57$ in France and $t = +3.93$ in Belgium, both with $p < 0.001$: LEAR is more accurate in both markets, and the difference is clearly separated from noise. Per hour, the TFT loses 0.94 EUR/MWh to LEAR in France and 0.40 EUR/MWh in Belgium. Against the naive forecast the statistics are $-5.89$ in France and $-5.36$ in Belgium, also with $p < 0.001$: the TFT is more accurate than the naive forecast in both markets.

## Interpretation of the price comparison {h=51643e66}
The gap to LEAR is largest in 2016: in France the MAE of the TFT is 5.24 against 4.02 for LEAR, and in Belgium 6.16 against 5.14. Part of the explanation lies in the two recalibration schemes. LEAR is re-estimated every day on the most recent data, so a change in the level or in the dynamics of prices enters its coefficients within days. The TFT is fitted once before each test year and then used unchanged for the whole year; a shift during the year reaches it only through its inputs, not through its weights.

The result places a global network with covariates as one candidate among many for day-ahead prices. With the settings of a different data set, no hyperparameter search and no update during the year, it beats the naive forecast but not the recalibrated linear benchmark. The published benchmark of @LagoEtAl2021 is the reference that a new price model has to beat on the same days with a test, and the comparison here does not show the TFT doing so.

## Quantile forecasts for one week of Belgian prices {h=3b0913f9}
The chart shows the Belgian prices from Monday 14 to Sunday 20 November 2016, the median of the TFT with the band between its 0.1 and 0.9 quantiles, and the point forecast of LEAR. The week contains a spike of about 700 EUR/MWh on the evening of 14 November and a second spike of over 200 EUR/MWh on 15 November, followed by quiet days.

Both forecasts follow the daily profile on the quiet days, where the TFT band is narrow and contains most observed prices. Neither forecast reaches the first spike. The TFT median and its 0.9 quantile rise only moderately on the evenings of 14 and 15 November and stay well below both spikes, while LEAR rises further. The covariates are French and say nothing about Belgian supply, and the band, which reflects the spread of prices the network learned from the training years, stays far below the spikes.

## Interpretation of the quantile forecasts {h=b4d146cc}
Over both test years the interval between the 0.1 and 0.9 quantiles covers 81.1% of the hourly prices in France and 78.2% in Belgium, against a nominal 80%, with a mean width of 15.6 EUR/MWh in France and 17.8 EUR/MWh in Belgium. Calibration can be checked quantile by quantile: in Belgium 10.3% of the prices lie below the 0.1 quantile, 53.4% below the median and 88.6% below the 0.9 quantile. The lower quantile is well calibrated, the median lies slightly high, and the upper quantile is exceeded somewhat more often than one hour in ten, which is where the spikes fall.

In the week of the chart the coverage is only 68%, and the MAE of the TFT median is 15.36 EUR/MWh against 12.47 for LEAR: one week with spikes is far from the average behaviour of the year, and a calibration assessed over two years can coexist with long runs of misses. The P50 q-Risk of the TFT is 0.131 in France and 0.164 in Belgium, more than twice the 0.059 of the electricity data: relative to the size of the target, prices are much harder to forecast than the consumption of customers.

## Variable selection of the TFT on the prices {h=de046e93}
The table gives the mean selection weights of the two price fits over their test days. Among the past inputs the past price of the market receives 40.1%, followed by the French generation forecast with 18.8%, the hour with 15.1%, the French load forecast with 11.1%, public holidays with 8.3% and the day of the week with 6.6%. Among the known future inputs, where the price itself is not available, the generation forecast receives 30.0%, the hour 26.1%, the load forecast 14.9%, the day of the week 14.6% and holidays 14.3%. The generation forecast thus carries more weight than the load forecast in both parts of the model.

The attention by lag is much flatter than on the electricity data. The mean weight at 24 hours is 1.30% and at 168 hours 1.37%, against a mean of 0.54% over all lags, and the largest weights fall at lags of 168, 167 and 24 hours. The model still finds the weekly and daily lags, but it spreads its attention over many positions instead of concentrating it, which is consistent with prices whose daily profile is less regular than that of consumption.

## Inputs and lags used by the TFT {h=28b234e2}
The left panel shows the mean selection weights on the prices as bars, separately for the past inputs and for the known future inputs, the numbers of the previous frame. The right panel shows the mean attention of the 24 decoder steps as a function of the lag between query and key, for the electricity data and for the prices.

The contrast between the two curves is the main message of the chart. On the electricity data the attention is close to zero at most lags and has sharp peaks at multiples of 24 hours, the largest at 24 hours and another at 168 hours: the model reads the same hour on previous days and on the same day a week before. On the prices the curve is almost flat, with small bumps at the same lags. The same architecture with the same settings thus learns very different patterns of attention on the two data sets, and the patterns follow the regularity of the series.

## Interpretation of the TFT weights {h=17f23da7}
The selection weights rank the inputs inside one fitted model. They state how much of the combined input at each time step comes from each variable, which is a property of the parameters the optimiser found, not a causal effect of the variable on the price and not a test of whether it improves the forecast. A weight of a few per cent does not show that an input is useless, and a large weight does not show that the forecast would be worse without it.

The weights also depend on the fit. In the 2015 fit the past generation forecast receives 22.5% of the selection weight, in the 2016 fit 15.1%. Correlated inputs, such as the French load forecast and the French generation forecast, carry overlapping information, and the network can route it through either of them, so that the weight can move from one to the other between two fits with different data or seeds. Attention weights by lag are read in the same spirit: a peak at 24 or 168 hours matches the daily and weekly cycles of prices and shows where the model looks, which is a useful check of plausibility, but not a proof of the mechanism by which prices are formed.

## Question for the room #3 {h=786313cc}
A colleague reads the selection weights of the price model and observes that the French generation forecast receives more weight than the French load forecast. The colleague concludes that generation drives Belgian prices more than the load does. The question is whether the conclusion is justified.

## Answer #3 {h=5b14b958}
It is not. The weights describe what one network uses to fit the data, and the two forecasts are correlated, so weight can move between them without any change in the forecasts. A statement about what drives prices is a causal claim, and it requires a design that identifies the effect, not the internal weights of a predictive model; Chapter 14 treats such designs.

What can be said concerns forecasting. Removing an input, refitting the model and comparing the forecasts on the same test days with a Diebold–Mariano test measures the value of that input for the forecast, given the other inputs.

## Recap: TFT on electricity and prices {h=69d2f5cb}
On the electricity data of its paper the TFT is replicated close to the published q-Risk, 0.059 against 0.055 for the P50, and on the daily origins of Chapter 6 it is ahead of DeepAR on both quantiles. On the day-ahead prices of France and Belgium, with French covariates known for the delivery day, it beats the naive forecast but not LEAR, with Diebold–Mariano tests that separate both differences from noise, and its intervals cover close to their nominal 80%.

The selection weights and the attention by lag help to read what the network uses: the hour and the daily and weekly lags on the electricity data, the past price and the generation forecast on prices. They do not prove which input matters; that requires refitting without the input and testing the difference.

## @end
The two case studies show the TFT in its two roles. As a replication, it lands close to the published electricity result with a fraction of the training budget. As a candidate model for a new problem, day-ahead prices with covariates, it is a reasonable probabilistic forecaster that improves on the naive forecast, but a linear model recalibrated every day remains more accurate in both markets. The interpretability of the TFT is real but limited: its weights describe one fitted network and differ between data sets and between fits.

# PatchTST: patches and channel independence
PatchTST [@NieEtAl2023] changed the token rather than the attention. A univariate series is cut into overlapping segments, each segment becomes a token, and each channel of a multivariate series is processed separately with the same weights. This section derives the number of patches, states the embedding, the prediction head and the loss, adds instance normalisation and the details of the encoder, and replicates the published results on ETTh1 and ETTm2.

## Patching a univariate series {h=494fb41f}
Let $\mathbf{x}^{(i)} \in \mathbb{R}^{L}$ be the window of channel $i$. PatchTST cuts it into patches of length $P$ that start every $S$ steps, the stride. Before cutting, the last value of the window is repeated $S$ times at its end, so the padded series has length $L + S$ and contains $\lfloor (L + S - P)/S \rfloor + 1 = \lfloor (L - P)/S \rfloor + 2$ patches:

$$ \mathbf{x}^{(i)}_p \in \mathbb{R}^{P \times N}, \qquad N = \left\lfloor \frac{L - P}{S} \right\rfloor + 2, $$ {#eq:npatch}

(Section 3.1 of @NieEtAl2023). The padding ensures that the most recent values, which matter most for the forecast, end up in a full patch. With $L = 336$, $P = 16$ and $S = 8$ the window gives 42 patches, each overlapping its neighbours by half.

Each patch is mapped to the model width $D$ by a shared linear map, and a learned position vector is added:

$$ \mathbf{x}^{(i)}_d = W_p\, \mathbf{x}^{(i)}_p + W_{\text{pos}}, \qquad W_p \in \mathbb{R}^{D \times P}, \; W_{\text{pos}} \in \mathbb{R}^{D \times N}. $$

Two gains follow. A token now holds a short pattern, such as the rise of the oil temperature over two hours, rather than one noisy value, so a single attention score compares two local shapes. And the number of scores falls from $L^2$ to $N^2$, roughly by the square of the stride, which allows a longer look-back within the same memory.

## Channel independence {h=34f1d8e7}
In PatchTST each of the $M$ channels of a multivariate series is a separate univariate input. The channels share all weights, the patch embedding, the Transformer and the head, but the model never mixes them: channel $i$ is forecast from the window of channel $i$ alone. The encoder output $\mathbf{z}^{(i)} \in \mathbb{R}^{D \times N}$ is flattened and mapped linearly to the horizon,

$$ \hat{\mathbf{x}}^{(i)} = W_h\, \mathrm{Flatten}\left(\mathbf{z}^{(i)}\right) + \mathbf{b}_h, \qquad W_h \in \mathbb{R}^{H \times D N}, $$

and the loss is the MSE averaged over the channels,

$$ \mathcal{L} = \frac{1}{M} \sum_{i=1}^{M} \left\| \mathbf{x}^{(i)}_{L+1:L+H} - \hat{\mathbf{x}}^{(i)} \right\|_2^2. $$

Two arguments support this restriction. First, every window of every channel is a training sample for the same shared model, so the number of samples is $M$ times larger than with channel-mixing tokens, and the model is less prone to over-fit. Second, a model that mixes channels can fit correlations between them that hold in the training period and not later, whereas a channel-independent model cannot use them at all. Each channel also gets its own attention map, since the attention is computed separately on its patches. The flatten head has $H \times DN$ weights, which makes it the largest part of the model at long horizons.

## Instance normalisation and the encoder {h=53ca965b}
Before patching, each window is normalised with its own statistics by reversible instance normalisation (RevIN) of @KimEtAl2022:

$$ \tilde{\mathbf{x}}^{(i)} = \frac{\mathbf{x}^{(i)} - \mu^{(i)}}{\sigma^{(i)}}, \qquad \hat{\mathbf{x}}^{(i)} \leftarrow \sigma^{(i)} \hat{\mathbf{x}}^{(i)} + \mu^{(i)}, $$

where $\mu^{(i)}$ and $\sigma^{(i)}$ are the mean and standard deviation of the window of channel $i$. The network forecasts the normalised series, and the forecast is returned to the original scale with the same statistics. Since the statistics come from the input window only, the operation uses no future information. It removes the shift in level between training and test periods that the ETT data exhibit: a test window with a mean far below the training mean reaches the network with mean zero, like every training window.

The encoder consists of standard Transformer layers with two changes: BN in place of LN, and residual attention, in which the attention scores of layer $\ell$ are added to the scores of layer $\ell + 1$ before the softmax, so that each layer refines the pattern of the previous one. There is no decoder: the linear head maps the patch representations directly to all $H$ steps of the horizon, the direct multi-output strategy of Chapter 7.

## Replication: PatchTST, the published settings {h=5a6f3368}
The replication uses PatchTST/42, the configuration of Section 4.1 and Appendix A.1.4 of @NieEtAl2023: a look-back of $L = 336$, patch length $P = 16$ and stride $S = 8$, hence $N = 42$ patches by @eq:npatch, 3 encoder layers and the MSE loss, trained by Adam with a learning rate of $10^{-4}$ on batches of 128 windows. The widths depend on the data set. For ETTm2 the model has $D = 128$, 16 heads, $d_{ff} = 256$ and dropout 0.2, with a one-cycle learning rate schedule whose warm-up takes 40 per cent of training, as in the official script; the replication trains for 20 epochs instead of 100 with the same shape of the schedule.

For ETTh1 the model is much smaller, with $D = 16$, 4 heads and $d_{ff} = 128$. The dropout is 0.3 as in the official script, while the appendix of the paper gives 0.2; the replication follows the script and states the difference. Training runs for 100 epochs, with the learning rate kept for 3 epochs and then multiplied by 0.9 after each epoch. In both cases the model of the epoch with the lowest validation MSE is the one scored on the test split.

## The group behind PatchTST {h=126b8297}
PatchTST was developed by Yuqi Nie, Nam H. Nguyen, Phanwadee Sinthong and Jayant Kalagnanam, at IBM Research and Princeton University, and published at ICLR 2023. The photograph shows the IBM Thomas J. Watson Research Center.

The title of the paper, "A time series is worth 64 words", echoes the title of the vision Transformer of @DosovitskiyEtAl2021, "An image is worth 16x16 words", which introduced image patches as tokens. The number refers to the larger configuration, PatchTST/64, whose look-back $L = 512$ gives $\lfloor (512 - 16)/8 \rfloor + 2 = 64$ patches.

## PatchTST on ETTh1 and ETTm2: replicated and published {h=0e2e2f80}
The chart shows the test MSE of the replicated PatchTST/42 at the four horizons on ETTh1 and on ETTm2, on standardised data over the rolling windows of the test split, together with the values of PatchTST/42 in Table 3 of @NieEtAl2023 as dashed lines. The two data sets differ in scale: errors on the smoother quarter-hourly ETTm2 are less than half of those on the hourly ETTh1 at every horizon.

On ETTm2 the two lines are almost indistinguishable at all horizons. On ETTh1 they coincide at 96 and 192 steps and separate at 336 steps, where the replicated error lies above the published one, before coming closer again at 720 steps. The next frame gives the numbers.

## PatchTST: table of scores {h=5b160369}
On ETTh1 the replicated MSE is 0.378, 0.413, 0.443 and 0.455 at the four horizons, against 0.375, 0.414, 0.431 and 0.449 in Table 3; on ETTm2 it is 0.169, 0.225, 0.276 and 0.365, against 0.165, 0.220, 0.278 and 0.367. The MAE follows the same pattern, for instance 0.400 against 0.399 on ETTh1 at 96 steps. Averaged over the four horizons, the replicated MSE exceeds the published one by 1.2% on ETTh1 and by 0.9% on ETTm2; the largest single gap is on ETTh1 at 336 steps.

The size of the models differs by an order of magnitude between the data sets. At $H = 96$ the ETTh1 model has 81,728 weights and the ETTm2 model 921,184, a consequence of the widths $D = 16$ and $D = 128$ of the published settings, since both the encoder and the flatten head, with $H \times DN$ weights, scale with $D$. Training took 5.6 minutes on ETTh1 and 17.3 minutes on ETTm2 at this horizon.

## Interpretation of the PatchTST replication {h=a96fb07d}
The published numbers are reproduced closely: 0.378 against 0.375 on ETTh1 at $H = 96$, and 0.365 against 0.367 on ETTm2 at $H = 720$, where the replication is slightly better. Gaps of about one per cent are small compared with the differences between models in the benchmark section, so the replication confirms the published results within the precision that a single run allows.

Two differences of protocol remain. The replication scores all test windows, whereas the official data loader drops the last incomplete batch and therefore a few windows at the end of the test period. And both the replication and the paper report a single run with one seed. The overall MSE is a mean over the 7 channels, and the channels differ widely: on ETTh1 at 96 steps the error is 0.053 for the oil temperature, 0.119 for the low useless load (LULL) and 0.781 for the high useful load (HUFL). The smooth target is easy to forecast, the volatile load channels dominate the average, and a table that reports the mean over channels says little about the accuracy for the oil temperature itself.

## A PatchTST forecast of the oil temperature {h=55185c17}
The chart shows one window of ETTm2: the last 336 quarter-hours, three and a half days, before the forecast origin of 21 December 2017, and the forecasts of the next 336 quarter-hours by PatchTST and by iTransformer, each trained for $H = 336$. The observed oil temperature has a clear daily cycle, a rise to a peak in the first part of each day and a slow decline, with peaks between about 18 and 27 degrees Celsius.

Both models carry the daily cycle forward, with peaks and troughs at the right times. PatchTST reproduces the amplitude of the cycle better, while the iTransformer forecast is flatter and noisier. Both forecasts lie below the observed values for most of the horizon, because the observed peaks after the origin are higher than those before it.

## Interpretation of the example forecast {h=172828f6}
On this window the MAE of PatchTST is 5.89 degrees Celsius, mainly because the forecast misses the rise in level after the origin. A model that forecasts from the window alone has no information about what raised the temperature in the following days, and RevIN, which centres the forecast on the mean of the input window, makes the level of the window the default level of the forecast.

Errors grow with the lead time. For PatchTST trained with $H = 720$, the MSE over all test windows is 0.171 for the first 96 steps of the horizon and 0.498 for the last 96 steps. A single window shows the shape of a forecast, here a well-placed daily cycle at the wrong level, but not its accuracy; the tables score all test windows.

## Longer look-back windows {h=1ced9af6}
The chart repeats the design of Figure 2 of @NieEtAl2023 on ETTh1: the horizon is fixed at $H = 96$ and the look-back $L$ is varied over 96, 192, 336 and 720 hours, with PatchTST and iTransformer retrained for each value. The question is whether a model makes use of a longer history: a model that uses it well should not get worse when more of the past is available, since it could ignore what it does not need.

The two models behave differently. The PatchTST line falls steadily from $L = 96$ to $L = 720$, with most of the gain between 96 and 336 hours. The iTransformer line is flat from 96 to 192 hours, rises at 336 hours and falls back at 720 hours.

## Interpretation of the look-back study {h=5dc3f7f0}
PatchTST has a lower error with a longer window: its MSE is 0.394 at $L = 96$, 0.378 at $L = 336$ and 0.376 at $L = 720$. iTransformer does not gain beyond $L = 96$: 0.391 at $L = 96$, 0.405 at $L = 336$ and 0.395 at $L = 720$. At the shortest window the two models differ by 0.003 in MSE, far below the 0.01 that this study has to treat as noise, so the models cannot be ranked at $L = 96$ on this evidence; the advantage of PatchTST appears only once it is given the longer window for which it was designed.

The result is in line with the claim of @NieEtAl2023 and @ZengEtAl2023 that Transformers with point tokens do not gain from a longer window, and with the motivation of patching, which was designed so that a longer window can be used. iTransformer embeds the whole window of each channel by one linear map, so a longer window enlarges the embedding without giving attention more tokens to relate, and the evidence here shows no gain from it. The study uses one data set and one seed per point, so differences of about 0.01 are within noise, and only the overall pattern of the two curves should be read.

## Ablation of patching and channel independence {h=756b396d}
The ablation separates the two ideas of PatchTST on ETTh1 at $H = 96$, with $L = 336$ and the ETTh1 settings of the replication. The four variants cross patches against time-step tokens, and channel independence against mixed channels, in which one token holds the patch or the time step of all 7 channels. The published values come from Table 10 of @NieEtAl2023, the full version in the appendix of the ablation of Table 7.

The replicated MSE is 0.378 for PatchTST, 0.370 for time-step tokens with channel independence, 0.421 for patches with mixed channels and 0.458 for time steps with mixed channels, against 0.375, 0.365, 0.416 and 0.455 published. Each variant is within 0.006 of its published value, and the order of the four is the same. The training times are 5.6, 91.8, 1.7 and 12.8 minutes respectively.

## Interpretation of the ablation {h=7c80ba54}
Channel independence carries the gain in accuracy. With patches, the MSE is 0.378 with independent channels and 0.421 with mixed channels; with time steps, 0.370 and 0.458. Mixing the channels into one token raises the error in both cases, by a margin several times larger than the differences between the replicated and the published values. Patches, by contrast, do not lower the error here: with independent channels, time-step tokens reach 0.370 against 0.378 for patches, and Table 10 of the paper shows the same order on ETTh1 at 96 steps.

What patches buy is cost. With independent channels, training takes 5.6 minutes with patches and 91.8 with time steps, since attention over 336 time-step tokens computes 64 times as many scores as attention over 42 patches. Patching makes the long window affordable, and channel independence makes it accurate. The study covers one data set, one horizon and one seed, so it shows a pattern consistent with the paper rather than a proof of the general claim.

## Question for the room #4 {h=e8b5cb20}
PatchTST uses no interactions between channels, yet the ETT channels are loads that heat the oil of the transformer. The question is why a channel-independent model can still forecast the oil temperature well.

## Answer #4 {h=c4c47028}
The history of the oil temperature already reflects the loads. The effect of a load on the temperature arrives with a delay, through the thermal inertia of the oil, so by the forecast origin the recent loads have left their trace in the recent temperatures, and the window of OT carries much of the information that the load channels would add.

Mixing channels has a cost: more parameters per token, and correlations between channels that a short training set may estimate poorly or that may change between training and test. Interactions should help most when another channel is known for the horizon, as with the load and generation forecasts in the TFT price model, because then it carries information that the past of the target cannot contain.

## Recap: PatchTST {h=820228a1}
PatchTST cuts each channel into overlapping patches, which gives tokens with local meaning and an attention cost lower by about the square of the stride. Channels are processed independently with shared weights, the input window is normalised by RevIN, the encoder uses BN, and a linear flatten head maps the patch states to the horizon.

The replication with the published settings reproduces Table 3 of @NieEtAl2023 to within about one per cent on ETTh1 and ETTm2. PatchTST gains from a longer look-back, and the ablation attributes the gain in accuracy to channel independence and the gain in training time to patches.

## @end
PatchTST showed that the token matters more than the attention mechanism. Its two ideas play different roles on ETTh1: channel independence lowers the error, and patching lowers the cost enough to use a window of 336 hours or more, which the model then turns into accuracy. The replicated numbers agree with the published table, and the channel-by-channel errors show how much a mean over channels hides about the target series.

# iTransformer: attention across variates
iTransformer [@LiuEtAl2024] inverts the roles of time and channel. Each channel becomes a single token that holds its whole window, attention operates between channels, and the feed-forward network models the time pattern of each channel. The section states the model, its published settings and the replication on ETTh1 and ETTm2, and reads the attention map between the variates of ETTh1.

## Inverting the tokens {h=39cd3048}
For a window $\mathbf{X} \in \mathbb{R}^{L \times N}$ of $N$ variates, iTransformer embeds the whole series of each variate as one token, applies $\ell_{\max}$ Transformer blocks to the $N$ tokens, and projects each final token to the horizon (equations (1) and (2) of @LiuEtAl2024):

$$ \mathbf{h}^0_n = \mathrm{Embedding}\left(\mathbf{X}_{:,n}\right), \qquad \mathbf{H}^{\ell+1} = \mathrm{TrmBlock}\left(\mathbf{H}^{\ell}\right), $$ {#eq:itrans}

$$ \hat{\mathbf{Y}}_{:,n} = \mathrm{Projection}\left(\mathbf{h}^{\ell_{\max}}_n\right). $$

The embedding maps $\mathbb{R}^L$ to $\mathbb{R}^D$ and the projection is a linear map from $\mathbb{R}^D$ to $\mathbb{R}^H$. The block is the encoder layer of @eq:encoder, unchanged; only the meaning of its parts is new.

Each part takes a different role. Attention now relates variates: the map is $N \times N$, its entry $(n, m)$ says how much variate $n$ draws on variate $m$, and its cost does not depend on the length of the window. The FFN, applied to each token separately, transforms the representation of the whole window of one variate, so the temporal pattern is learned there, shared across variates. LN over the features of each variate token standardises each channel separately, which removes the differences of level and scale between channels. The calendar stamps, hour, weekday, day of month and day of year, enter as extra tokens, 4 on ETTh1, so the 7 measured channels and the calendar give 11 tokens.

## Replication: iTransformer, the published settings {h=49d7ac2f}
The settings follow Section 4 of @LiuEtAl2024 and the official scripts: a look-back of $L = 96$ for every data set and horizon, 2 layers, 8 heads, dropout 0.1, Adam with a learning rate of $10^{-4}$ and batches of 32 windows. The width is $D = d_{ff} = 256$ on ETTh1 and $D = d_{ff} = 128$ on ETTm2. Training lasts at most 10 epochs, with the learning rate halved after each epoch and early stopping after 3 epochs without improvement on validation.

The published results are those of Table 10 of the paper, the full results with $L = 96$. The same table lists PatchTST at $L = 96$, which differs from the PatchTST/42 setting with $L = 336$ of the previous section. A comparison of the two models therefore has to state which window each used, since the published numbers of PatchTST at $L = 336$ and of iTransformer at $L = 96$ come from different look-backs.

## iTransformer on ETTh1 and ETTm2: replicated and published {h=acd70b0c}
The chart shows the test MSE of the replicated iTransformer at the four horizons on ETTh1 and ETTm2, against the values of Table 10 of @LiuEtAl2024 as dashed lines, on standardised data over the rolling windows of the test split. On ETTm2 the two lines coincide at all horizons. On ETTh1 the replicated line lies slightly above the published one at every horizon, with the largest distance at 720 steps.

The errors of iTransformer, with its look-back of 96 steps, are higher than those of PatchTST with 336 steps at every horizon and on both data sets; whether that difference comes from the model or from the window is the question of the benchmark section.

## iTransformer: table of scores {h=9ebf2cbe}
On ETTh1 the replicated MSE is 0.391, 0.448, 0.492 and 0.517 at the four horizons, against 0.386, 0.441, 0.487 and 0.503 published; on ETTm2 it is 0.185, 0.251, 0.314 and 0.412, against 0.180, 0.250, 0.311 and 0.412. Averaged over the horizons the replicated MSE exceeds the published one by 1.7% on ETTh1 and by 1.0% on ETTm2, a replication as close as that of PatchTST.

The cost profile is the reverse of PatchTST's. On ETTh1 at $H = 96$ the model has 841,568 weights, ten times the 81,728 of PatchTST on the same data, yet it trains in 0.5 minutes. Its attention relates only 11 tokens, so each layer consists of a few small matrix products, while PatchTST computes attention over 42 patches for each of the 7 channels separately.

## Attention between the variates of ETTh1 {h=e7344da0}
The chart shows the attention matrix of the last layer of iTransformer on ETTh1, with the heads averaged, for one test window with forecast origin 21 December 2017 and $H = 96$. The rows are query tokens and the columns key tokens: the 7 measured channels, six loads and the oil temperature, followed by the 4 calendar tokens of hour, weekday, day of month and day of year. Each row sums to one.

Three structures are visible. The load channels attend mostly among themselves: the useful loads of the high and middle levels attend to each other, as do the useless loads of the same two levels, while the two low-level loads attend mostly to themselves. The oil temperature and the hour token attend strongly to each other and to themselves, forming a separate block. The calendar tokens other than the hour spread their weight more evenly.

## Interpretation of the variate attention {h=a9482872}
In the row of the oil temperature, OT gives 32.0% of its weight to itself and the next largest share, 19.6%, to the hour token; uniform weights over 11 tokens would give 9.1% each. The weights of OT on the load channels are small: 2.2% on the high useful load (HUFL), 2.3% on the middle useful load (MUFL) and 3.9% on the low useful load (LUFL). In this window the representation of the oil temperature is built mainly from its own history and the time of day, not from the loads, which agrees with the answer to the question on channel independence in the PatchTST section: the history of OT already reflects the loads.

Across the measured channels, 21.6% of the attention goes to the 4 calendar tokens, less than the share of 4 in 11 that uniform weights would give them: the measured channels draw mostly on one another. The map shows which channels the model combines in this window; it does not show why, and one window is a single example of a map that changes from window to window.

## Recap: iTransformer {h=7335bb11}
iTransformer turns each channel into one token, so attention relates channels and the feed-forward network models the time pattern within each channel; the number of tokens, and with it the cost of attention, does not depend on the look-back, which is 96 steps by default.

The replication reproduces Table 10 of @LiuEtAl2024 to within 1.7% on ETTh1 and 1.0% on ETTm2, with a model that trains in a fraction of the time of PatchTST. In the example window the oil temperature attends mostly to itself and to the hour token, and little to the loads.

## @end
iTransformer is the opposite of PatchTST in the use of channels: PatchTST forbids interactions between channels, iTransformer models nothing else in its attention. Both replications agree closely with their published tables. The look-back study showed that iTransformer does not gain from windows longer than 96 steps on ETTh1, while PatchTST does, which makes the look-back a part of any comparison between the two models.

# Case study: the Transformers on the ETT benchmark
The last case study puts the models of the chapter and the dense models of Chapter 7 on the same footing: the same ETTh1 and ETTm2 splits, the same standardisation and the same test windows. It compares their test errors by horizon, tests the difference between PatchTST and iTransformer with the Diebold–Mariano test, reports the cost of each model, and closes with the rules for reading the published tables of Transformer forecasters.

## All models on the ETT benchmark {h=e6d162b1}
The chart collects the test MSE of the models of this chapter and of Chapter 7 by horizon, on the same splits and test windows: PatchTST and iTransformer on ETTh1 and ETTm2, and on ETTm2 in addition N-BEATS and N-HiTS from Chapter 7. Each model uses its published look-back, 336 steps for PatchTST and 96 for iTransformer.

On both data sets the PatchTST line is the lowest at every horizon. On ETTh1 the gap to iTransformer widens with the horizon. On ETTm2 iTransformer, N-BEATS and N-HiTS lie close to one another up to 336 steps and separate at 720 steps, where N-HiTS has the highest error.

## Table of the ETT benchmark {h=a23142f4}
The table gives the numbers behind the chart. On ETTh1 PatchTST has an MSE of 0.378, 0.413, 0.443 and 0.455 at the four horizons and iTransformer 0.391, 0.448, 0.492 and 0.517. On ETTm2 PatchTST has 0.169, 0.225, 0.276 and 0.365, iTransformer 0.185, 0.251, 0.314 and 0.412, Autoformer 0.241, 0.282, 0.340 and 0.424, and N-HiTS of Chapter 7 0.181, 0.265, 0.308 and 0.468. Autoformer and N-HiTS were run on ETTm2 only.

The table answers how the models rank on these splits, but not whether the ranking is reliable: each cell is one training run, and two cells can differ by less than the variation between runs. The next frame tests the most important comparison.

## Comparison of PatchTST and iTransformer {h=7ac794e2}
The two models are compared with the Diebold–Mariano test on the same test windows. The loss of a window is its squared error averaged over the $H$ steps and the 7 channels, and the test is applied to the series of loss differentials, PatchTST minus iTransformer, across consecutive test windows. Consecutive windows share $H - 1$ of their $H$ target steps, so the differentials are strongly autocorrelated, and the variance of their mean is estimated by a HAC estimator with $H - 1$ lags, with the HLN correction for small samples. A negative statistic means that PatchTST has the smaller loss.

All eight statistics are negative. On ETTh1 at 96 steps $t = -0.97$ with $p = 0.331$: the difference of 0.378 against 0.391 is not separated from noise by the test. In the other seven cells the $p$-values range from 0.001 to 0.024, so PatchTST has a significantly smaller loss at the 5% level; for instance on ETTm2 at 720 steps $t = -2.94$ with $p = 0.003$. The test compares the two models as published, with $L = 336$ for PatchTST and $L = 96$ for iTransformer, so it tests the combination of model and window, not the architecture alone.

## Interpretation of the benchmark {h=02ce392d}
On these two data sets PatchTST with $L = 336$ has the lower MSE than iTransformer with $L = 96$ in all 8 cells, and the tests separate the difference from noise at the 5% level in 7 of them. Part of the gap is the window: with $L = 96$ for both, on ETTh1 at 96 steps, PatchTST has an MSE of 0.394 and iTransformer 0.391, the look-back study of the PatchTST section. The published comparison of two architectures thus mixes the architecture with the look-back that each paper chose.

Against the dense models of Chapter 7, PatchTST has the lower MSE on ETTm2 at both ends of the horizon: 0.169 against 0.181 for N-HiTS at 96 steps, and 0.365 against 0.468 at 720 steps; no paired test across the two chapters is reported, so these are differences of single runs. Autoformer has the largest MSE of the three Transformers on ETTm2 at all 4 horizons, from 0.241 at 96 steps to 0.424 at 720, against 0.169 to 0.365 for PatchTST and 0.185 to 0.412 for iTransformer. Its tokens mix the 7 channels at each time step and its look-back is 96 steps, so it combines the two choices that the later designs changed: no channel independence and, unlike PatchTST, a short window. The gap to iTransformer, which uses the same look-back, narrows with the horizon, from 0.056 at 96 steps to 0.012 at 720 steps, and no test of these differences is reported.

## Cost of the models {h=2a87ddf7}
The table lists the number of weights and the training time of each model at the shortest and the longest horizon. PatchTST has 81,728 weights on ETTh1 at $H = 96$ and 501,680 at $H = 720$; on ETTm2, 921,184 and 4,276,432. iTransformer has 841,568 and 1,001,936 weights on ETTh1 and 224,224 and 304,720 on ETTm2. Autoformer has 10,536,967 weights at both horizons, more than ten times any other model of the table. The training times include early stopping: 5.6 and 5.4 minutes for PatchTST on ETTh1, 17.3 and 17.5 on ETTm2, between 0.4 and 0.8 minutes for iTransformer, and 50.3 and 185.3 minutes for Autoformer, which was trained on the central processor while the other models used the graphics processor.

The growth of PatchTST with the horizon comes from its flatten head, which has $H \times DN$ weights. On ETTm2, with $D = 128$ and $N = 42$, the head has $720 \cdot 128 \cdot 42 = 3{,}870{,}720$ weights at $H = 720$, most of the 4,276,432 of the model. In iTransformer the projection to the horizon has only $D \times H$ weights, so the model grows little with $H$. Autoformer does not grow at all: its decoder emits one value per channel at each of the $H$ placeholder positions through the same projection, so the horizon changes the length of the sequence, and with it the training time, but not the number of weights. The training time depends more on the number of tokens than on the number of weights: iTransformer, with 11 tokens, trains fastest even where it has more weights than PatchTST.

## Interpretation of the Transformer tables {h=48d0b174}
In 2023 @ZengEtAl2023 asked whether Transformers are effective for time series forecasting, and answered with a single linear layer from the look-back window to the horizon. On the long-horizon benchmarks this linear model matched or beat the Transformers of 2021, Informer and Autoformer among them. The result indicated that the reported gains of these models had been measured against weak baselines. Chapter 9 replicates this comparison.

The Transformers published after 2022 incorporated the lesson: patches and channel independence, normalisation of each window by RevIN, and look-back windows long enough to be used, with models whose accuracy does not deteriorate as the window grows. What stays open is the strength of the evidence for the ranking among recent models. Most papers report one run with one seed, on one split of a few data sets, and the differences between the leading models are often of the size of the spread across seeds. A table cell is a single draw; a ranking requires several seeds, the same windows for every model and a test of each difference.

## Recap: the ETT benchmark {h=04fab5a3}
All models are evaluated on the same splits and test windows with their published settings. PatchTST and iTransformer reproduce their published tables to within about two per cent, and PatchTST with its longer window has the lower error in every cell, with Diebold–Mariano tests that separate the difference from noise in seven of the eight cells.

The dense models of Chapter 7 remain close competitors on ETTm2: N-HiTS is close to iTransformer up to 336 steps, and N-BEATS, also shown in the chart, is between the two Transformers at 336 steps. A ranking requires the same windows, a statement of the look-back of every model, several seeds and a test of each difference.

## @end
The benchmark brings the chapter's evidence together. The token designs of 2023 and 2024 reproduce their published results and are accurate on long horizons, but the ranking between them depends on the look-back: at a common window of 96 hours PatchTST and iTransformer cannot be separated on ETTh1, and PatchTST's advantage appears with the longer window that patching makes affordable. Published tables compare models together with their windows, seeds and search budgets, and they have to be read with that in mind.

# AI for scientific discovery
The chapter closes with an open question that its models leave unresolved, the value of interactions between channels, and with the place of AI assistants in research on it. The section states the question and the candidate explanations, describes how an assistant can help at each stage of the research, lists what the human has to check, and ends with a project idea and the key takeaways.

## Open research question {h=7c293ee6}
When do interactions between channels help a forecast? The models of the chapter take opposite positions. PatchTST ignores the other channels entirely, iTransformer models nothing else in its attention, and the TFT uses covariates of another market that are known for the whole horizon. Each design is supported by published results on its own data sets, so the question cannot be answered by the architecture alone.

Three candidate explanations can be tested. The first is the strength of the lagged cross-correlations: interactions can help only if other channels predict the target beyond its own past. The second is the length of the training set relative to the number of channels, which decides whether the interactions can be estimated without over-fitting. The third is whether future values of the other channels are known at the origin, as for a published load forecast, in which case they carry information that no past window contains. An answer requires the same protocol, window and training budget for each design, several seeds and data sets, and a test of each difference.

## AI assistants in the research process {h=05a2c591}
An assistant can help at each stage of such a study. In the literature stage a prompt such as "List replications of PatchTST on ETT with their look-back" produces a candidate list, in which every digital object identifier (DOI) and arXiv number is checked on Crossref or arXiv, since invented references are a known failure of language models. In the hypothesis and code stage, "Add a channel-mixing layer after the patch encoder" produces a variant that tests the first candidate explanation, and "Write a check that the scaler uses training rows only" produces a guard against leakage of test information through the standardisation.

In the robustness stage a prompt such as "Which settings of this benchmark favour long windows?" turns the assistant into a critic of the design, listing the choices that a sceptical reader would question. In the report the numbers come from the code and its output, never from the text of the assistant, which can state a plausible number that no experiment produced.

## Checks by the researcher {h=1cfc73e0}
Four things remain the responsibility of the researcher. The first is the published specification: layers, widths, windows and dropout are read from the paper and from the official script, and a difference between the two is reported, as for the dropout of PatchTST on ETTh1, 0.2 in the appendix and 0.3 in the script. The second is the data protocol: the splits, and standardisation statistics computed from the training part only.

The third is the benchmark: a naive forecast and a tuned model scored on the same windows, without which no gain can be judged. The fourth is the interpretation of weights. Attention maps and selection weights show what a fitted model uses; they are not explanations of the data by themselves, and a claim about which input matters requires refitting without it and testing the difference.

## Exercise: different look-back windows in one table {h=7a543408}
A constructed example shows a frequent error in comparisons produced with the help of an assistant. The assistant reports PatchTST and iTransformer on ETTh1 at $H = 96$ in one table, with an MSE of 0.378 for PatchTST and 0.391 for iTransformer, and concludes that PatchTST is the better architecture. The check of the settings shows that PatchTST used a look-back of 336 hours and iTransformer one of 96 hours, each as published.

With $L = 96$ for both models, PatchTST has an MSE of 0.394 and iTransformer 0.391, and the order is reversed, by a margin too small to rank them. The ranking in the first table mixed the model with its window. A fair table states the look-back of every row, compares models at a common window or at the best window of each, and tests the differences.

## Project idea {h=7d15d820}
A project can study Transformers for European day-ahead prices: the TFT with cross-border covariates against LEAR and a DNN, on the open benchmark of @LagoEtAl2021 extended to recent years with public ENTSO-E transparency data. The comparison follows the protocol of the price case study, with daily forecasts of 24 hours, the absolute error and Diebold–Mariano tests.

A doctoral extension can design a patch Transformer that accepts known covariates, combining the tokens of PatchTST with the known inputs of the TFT, and test the calibration of its quantiles and the value of each covariate by refitting the model without it.

## Key takeaways {h=fb6f22c1}
Attention computes, for each token, a weighted mean of values with weights learned from query–key similarities, and its cost grows with the square of the number of tokens. Informer and Autoformer reduced this cost for time-step tokens, by computing full attention only for the most peaked queries and by aggregating sub-series over the lags of highest auto-correlation. The TFT uses attention inside a model built for covariates, gating and quantile outputs. It is replicated close to its published electricity result, a P50 q-Risk of 0.059 against 0.055, and on day-ahead prices it beats the naive forecast but is less accurate than the daily recalibrated LEAR in both markets.

PatchTST and iTransformer changed the token: short patches of one channel processed with shared weights, or one token per channel with attention between channels. Both reproduce their published tables to within about two per cent. On ETTh1 the accuracy of PatchTST comes from channel independence and from its longer window, while patches mainly reduce the cost. Across the chapter, a replication needs the exact published specification and a statement of every departure from it, and a ranking of models needs the same windows, the same look-back, several seeds and a test of each difference.

## @end
The chapter has followed attention from its definition to five forecasting designs and tested each against its published result and against strong benchmarks. The replications agree with the published tables to within a few per cent, which makes the published numbers credible as single runs. The comparisons qualify the claims made for attention: a daily recalibrated linear model remains ahead of the TFT on day-ahead prices, the ranking of PatchTST and iTransformer depends on the look-back, and on ETTh1 the gain of PatchTST comes from treating channels separately. Whether and when interactions between channels help remains the open question of the chapter.
