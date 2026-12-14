// ============================================================
// Chapter 8 quiz bank: Attention and Transformers for forecasting (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['transformers'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "Scaled dot-product attention",
                "text": "In Attention(Q, K, V) = softmax(Q K^T / sqrt(d_k)) V, what does one row of the softmax matrix contain?",
                "options": [
                    "The values of one token",
                    "The weights that one query gives to all keys, summing to one",
                    "The weights that one key gives to all queries",
                    "The positional encoding of one token"
                ],
                "correctExplanation": "The softmax is taken over each row of Q K^T: row i holds the non-negative weights of query i over all keys, and they sum to one. The output of token i is the weighted mean of the values.",
                "incorrectExplanation": "Each row of the score matrix belongs to one query; the softmax turns it into weights over the keys, and these weights average the value vectors."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The scaling factor",
                "text": "Why are the scores divided by sqrt(d_k) in the Transformer of Vaswani et al. (2017)?",
                "options": [
                    "To make the attention causal",
                    "To normalise the values to unit variance",
                    "To keep the variance of the dot products from growing with the width d_k, so that the softmax does not saturate",
                    "To reduce the number of weights"
                ],
                "correctExplanation": "With independent unit-variance components a dot product of length d_k has variance d_k; dividing by its standard deviation keeps the scores in a range where the softmax still has useful gradients.",
                "incorrectExplanation": "The factor rescales the scores only. Large dot products would push the softmax to a near one-hot output with tiny gradients; masks, values and weight counts are unaffected."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Causal mask",
                "text": "What does a causal mask do in self-attention?",
                "options": [
                    "It sets the scores of later tokens to minus infinity before the softmax, so token i attends only to tokens j <= i",
                    "It removes the first token of the window",
                    "It multiplies the values by a lower-triangular matrix after the softmax",
                    "It drops a random share of the attention weights during training"
                ],
                "correctExplanation": "A score of minus infinity becomes a weight of zero after the softmax, so no information flows from later positions; the TFT decoder uses such a mask.",
                "incorrectExplanation": "The mask acts on the scores before the softmax. Dropping random weights is dropout, which is a different regularisation."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Weights of multi-head attention",
                "text": "A multi-head attention layer has width D = 128. How does the number of weights of W^Q, W^K, W^V and W^O change from 1 head to 16 heads?",
                "options": [
                    "It grows 16 times",
                    "It falls 16 times",
                    "It grows with the square of the number of heads",
                    "It stays 4 (D^2 + D): only the width of each head, D divided by the number of heads, changes"
                ],
                "correctExplanation": "The heads split the D dimensions into groups of d_k = D / m_H; the four projection matrices keep their size, 4 (D^2 + D) weights with biases.",
                "incorrectExplanation": "More heads means narrower heads, not more weights: each projection is still D x D in total."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Positions",
                "text": "Why does a Transformer need positional information?",
                "options": [
                    "Because attention can only process one token at a time",
                    "Because attention is permutation equivariant: reordering the tokens only reorders the outputs",
                    "Because the softmax needs positive inputs",
                    "Because the feed-forward network mixes the tokens"
                ],
                "correctExplanation": "Without positions the model cannot tell a rising series from a falling one with the same values. Sinusoidal or learned position vectors, calendar features, or an LSTM (as in the TFT) supply the order.",
                "incorrectExplanation": "Attention treats the tokens as a set; the order of time must be added to the tokens, for example by sinusoidal encodings or learned position vectors."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Cost of attention",
                "text": "PatchTST uses patches of length P = 16 with stride S = 8 on a look-back of L = 336. How many attention scores per layer and head does it compute, against time-step tokens?",
                "options": [
                    "336 against 112,896",
                    "21 squared against 336 squared",
                    "42 squared = 1,764 against 336 squared = 112,896",
                    "The same number: patching changes the inputs, not the attention"
                ],
                "correctExplanation": "N = floor((336 - 16) / 8) + 2 = 42 patches, so 1,764 scores instead of 112,896: 64 times fewer, the square of the stride.",
                "incorrectExplanation": "The number of tokens is N = floor((L - P) / S) + 2 = 42, and attention costs the square of the number of tokens."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "ProbSparse attention",
                "text": "What does the ProbSparse attention of Informer (Zhou et al. 2021) compute in full?",
                "options": [
                    "Only the u = c ln L queries whose attention is most peaked; the others output the mean of the values",
                    "Only the keys within a fixed local window",
                    "Attention between channels instead of time steps",
                    "Attention on the Fourier coefficients of the series"
                ],
                "correctExplanation": "The sparsity measure M(q, K), log-sum-exp minus the mean score, ranks the queries; only the top u are computed, which brings the cost to O(L ln L).",
                "incorrectExplanation": "ProbSparse selects active queries by the measure M(q, K); local windows, channel tokens and Fourier attention belong to other designs."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Auto-correlation of Autoformer",
                "text": "How does Autoformer (Wu et al. 2021) compute the correlation between queries and keys at all lags?",
                "options": [
                    "By L separate dot products, one per lag, in O(L^2)",
                    "By a recurrent network over the lags",
                    "By sampling a few lags at random",
                    "By the Wiener-Khinchin theorem: the inverse FFT of the product of the FFT of one series and the conjugate FFT of the other, in O(L log L)"
                ],
                "correctExplanation": "The power spectrum is the Fourier transform of the auto-correlation, so one forward and one inverse fast Fourier transform give R(tau) for every lag.",
                "incorrectExplanation": "Autoformer uses the spectrum: R = IFFT(F(Q) conj(F(K))), which costs O(L log L) for all lags at once."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Time-delay aggregation",
                "text": "After selecting the top k lags, what does the auto-correlation block of Autoformer aggregate?",
                "options": [
                    "The single values at the k lags",
                    "The whole value series rolled by each selected lag, weighted by the softmax of their correlations",
                    "The trend components of the k lags",
                    "The k most similar windows of the training set"
                ],
                "correctExplanation": "Roll(V, tau_i) shifts the value series by tau_i steps; the weighted sum combines sub-series one period apart instead of single points.",
                "incorrectExplanation": "The aggregation works on sub-series: each selected lag rolls the whole value series, and the rolled series are averaged with softmax weights."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Series decomposition",
                "text": "What does the decomposition block of Autoformer compute?",
                "options": [
                    "An STL decomposition with a LOESS smoother",
                    "A Fourier filter that keeps the five largest frequencies",
                    "A moving-average trend (25 steps, ends padded) and the remainder as seasonal part, after every attention and feed-forward block",
                    "A wavelet decomposition into three scales"
                ],
                "correctExplanation": "X_t = AvgPool(Padding(X)) and X_s = X - X_t; the encoder keeps the seasonal part, the decoder accumulates the trend parts.",
                "incorrectExplanation": "The block is a plain moving average inside the network, applied repeatedly; STL, Fourier filters and wavelets are not used."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Inputs of the TFT",
                "text": "Which three kinds of inputs does the Temporal Fusion Transformer (Lim et al. 2021) distinguish?",
                "options": [
                    "Static covariates, past-observed inputs, and known future inputs",
                    "Trend, seasonality and remainder",
                    "Queries, keys and values",
                    "Training, validation and test inputs"
                ],
                "correctExplanation": "Static covariates (such as the identity of a customer) give context; past-observed inputs are known only up to the origin; known future inputs (calendar, day-ahead forecasts) are available over the horizon.",
                "incorrectExplanation": "The TFT is built around the availability of each input over time: static, observed only in the past, or known in advance for the horizon."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Gated residual network",
                "text": "What happens in a gated residual network (GRN) of the TFT when the sigmoid gate of its GLU is close to zero?",
                "options": [
                    "The output is zero",
                    "The block doubles its input",
                    "The gradient explodes",
                    "The block passes its input almost unchanged (after layer normalisation): the extra depth is skipped"
                ],
                "correctExplanation": "GRN(a) = LN(a + GLU(eta_1)); with a closed gate the GLU contributes nothing and only the residual path a remains.",
                "incorrectExplanation": "The gate multiplies the non-linear branch, not the residual path; a closed gate leaves LN(a), so the network can switch off blocks it does not need."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Variable selection weights",
                "text": "What are the variable selection weights of the TFT?",
                "options": [
                    "Regression coefficients with standard errors",
                    "Softmax weights over the inputs at each time step, computed by a GRN from all inputs and the static context",
                    "The attention weights over past time steps",
                    "Shapley values of each input"
                ],
                "correctExplanation": "v_chi_t = softmax(GRN(Xi_t, c_s)); each input is processed by its own GRN and the outputs are combined with these weights. Their mean over a test set ranks the inputs inside one fitted model.",
                "incorrectExplanation": "The weights come from a softmax inside the network; they are neither coefficients with standard errors nor Shapley values, and they act over inputs, not over time."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Interpretable multi-head attention",
                "text": "What makes the multi-head attention of the TFT interpretable?",
                "options": [
                    "It has a single head",
                    "It uses no softmax",
                    "All heads share one value projection, so the mean of the head weights is one attention pattern over time",
                    "It attends only to static covariates"
                ],
                "correctExplanation": "With a shared W_V the averaged attention matrix multiplies the same values for all heads, and it can be read as the importance of each past position.",
                "incorrectExplanation": "The TFT keeps several heads and the softmax; sharing the value projection lets the averaged attention weights be read as one pattern."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Quantile loss",
                "text": "The observed price is 50 and the 0.9 quantile forecast is 58. What is the quantile loss QL(y, y_hat, 0.9)?",
                "options": [
                    "0.8",
                    "7.2",
                    "8",
                    "0.9"
                ],
                "correctExplanation": "QL = q (y - y_hat)_+ + (1 - q)(y_hat - y)_+ = 0.1 x 8 = 0.8: a high quantile above the observation is penalised lightly.",
                "incorrectExplanation": "The forecast lies above y, so only the term (1 - q)(y_hat - y) = 0.1 x 8 = 0.8 counts."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "q-Risk",
                "text": "How is the P50 q-Risk of Lim et al. (2021) related to familiar measures?",
                "options": [
                    "It equals the mean squared error divided by the variance",
                    "It equals the coverage of the median",
                    "It equals the MASE",
                    "It equals the sum of absolute errors over the sum of absolute observations, the normalised deviation of DeepAR"
                ],
                "correctExplanation": "With q = 0.5 the quantile loss is half the absolute error, and the factor 2 in q-Risk cancels it; the result is the ND of Salinas et al. (2020).",
                "incorrectExplanation": "q-Risk = 2 sum QL / sum |y|; at q = 0.5 this is sum |e| / sum |y|, a scale-free absolute error."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Patching",
                "text": "Why does PatchTST (Nie et al. 2023) group the look-back window into patches?",
                "options": [
                    "To remove the trend",
                    "A patch carries a short local pattern rather than one noisy value, and fewer tokens make attention cheaper, so longer windows fit",
                    "To make the model multivariate",
                    "To replace the softmax by a linear map"
                ],
                "correctExplanation": "Patches of P steps are the tokens: they carry local meaning, as image patches in the vision Transformer, and the number of tokens falls from L to about L / S.",
                "incorrectExplanation": "Patching changes what a token is: a segment of P steps of one channel. It reduces the number of tokens and gives each token local semantics."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Channel independence",
                "text": "What does channel independence mean in PatchTST?",
                "options": [
                    "Each channel has its own separately trained network",
                    "The channels are first decorrelated by PCA",
                    "Each channel is a separate univariate sample, and all channels share the weights of one Transformer",
                    "Only the target channel is used"
                ],
                "correctExplanation": "The model never mixes channels internally; the shared weights see more samples and the network cannot overfit to spurious cross-channel correlations.",
                "incorrectExplanation": "There is one network with shared weights; channels are processed separately but all are used, without decorrelation."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "The flatten head",
                "text": "PatchTST maps the encoder output of a channel (D = 128, N = 42 patches) to H = 720 steps with one linear layer. How many weights does this head have, with bias?",
                "options": [
                    "720 x 128 x 42 + 720 = 3,871,440",
                    "128 x 42 = 5,376",
                    "720 x 128 + 720 = 92,880",
                    "720 x 42 = 30,240"
                ],
                "correctExplanation": "The head flattens D x N = 5,376 features and maps them to H outputs: H x D N + H weights, the largest part of the model at long horizons.",
                "incorrectExplanation": "The input of the head is the flattened D x N matrix, so the weight matrix is H x (D N), plus H biases."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Inverted tokens",
                "text": "What is a token in iTransformer (Liu et al. 2024)?",
                "options": [
                    "One time step with all channels",
                    "One patch of one channel",
                    "One LSTM state",
                    "The whole look-back window of one variate, embedded by a linear map from R^L to R^D"
                ],
                "correctExplanation": "Attention runs between variates (and calendar tokens), so it models cross-channel relations; the feed-forward network models time within each variate token.",
                "incorrectExplanation": "iTransformer inverts the roles: one token per variate, so attention mixes channels and the feed-forward network handles the temporal pattern."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Reversible instance normalisation",
                "text": "Which statistics does reversible instance normalisation (RevIN) use?",
                "options": [
                    "The mean and standard deviation of the whole training set",
                    "The mean and standard deviation of the current look-back window of each channel, added back to the forecast",
                    "The median of the test period",
                    "The mean of the forecast horizon"
                ],
                "correctExplanation": "Each window is standardised with its own moments, and the forecast is de-normalised with the same moments, which removes level shifts between periods.",
                "incorrectExplanation": "RevIN is computed per window and per channel from the look-back only; the test period and the horizon are never used."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Comparing two published rows",
                "text": "A table lists PatchTST with look-back 336 and iTransformer with look-back 96 on ETTh1. What does the difference in MSE measure?",
                "options": [
                    "The effect of the architecture alone",
                    "The effect of the look-back alone",
                    "The joint effect of the architecture and the window, which a fair comparison separates by running both at the same window",
                    "Nothing: published numbers cannot be compared"
                ],
                "correctExplanation": "Two factors change at once. Running both models at the same look-back, with a test on the loss differentials, separates them.",
                "incorrectExplanation": "The rows differ in model and window; only a design that fixes the window (or varies it for both models) attributes the gap."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Interpretation of selection weights",
                "text": "In a TFT for prices the load forecast receives a larger mean selection weight than the generation forecast. Which conclusion is justified?",
                "options": [
                    "The fitted network relies more on the load forecast; its value for forecasting is tested by refitting without it",
                    "The load causes the price more than generation does",
                    "The generation forecast can be dropped without loss",
                    "The load forecast is statistically significant at 5 per cent"
                ],
                "correctExplanation": "Selection weights describe one fit and can move between correlated inputs; a refit without the input, with a forecast comparison, measures its value.",
                "incorrectExplanation": "The weights are not causal effects, not tests and not a guarantee that another input is redundant; they describe how one fitted network combines its inputs."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer",
                "text": "An AI assistant writes: \"Autoformer is cheaper than the vanilla Transformer because it attends only to the most recent k time points.\" What is wrong?",
                "options": [
                    "Autoformer is more expensive than the vanilla Transformer",
                    "Autoformer does not use attention of any kind",
                    "Nothing: the statement is correct",
                    "Autoformer computes the correlation at all lags by FFT and aggregates whole sub-series rolled by the top k lags, not the most recent points"
                ],
                "correctExplanation": "The saving comes from the FFT, O(L log L) for all lags, and the selected lags can be far in the past, for example one daily period back.",
                "incorrectExplanation": "The top k lags are those with the largest auto-correlation, not the most recent ones, and the aggregation rolls whole value series by these lags."
            }
        }
    ]
};
