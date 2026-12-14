// ============================================================
// Chapter 6 quiz bank: Neural networks for sequences: RNN, LSTM, TCN and DeepAR (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['neural-seq'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "The recurrent network",
                "text": "In the recurrent network h_t = tanh(W x_t + U h_{t-1} + b), how does the number of weights change when the input window grows from 24 to 168 steps?",
                "options": [
                    "It grows sevenfold",
                    "It does not change",
                    "It grows by 144 n weights",
                    "It doubles"
                ],
                "correctExplanation": "W, U and b are applied at every step, so the number of weights depends on the number of units and inputs per step, not on the window length.",
                "incorrectExplanation": "The weights are shared across time: only the number of steps of the recursion changes. An MLP on the stacked window is the model whose first layer grows with the window."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The MLP on a window",
                "text": "Why is a multilayer perceptron on the stacked window not a sequence model?",
                "options": [
                    "It cannot be trained by gradient descent",
                    "It has no activation function",
                    "Each lag has its own column of weights, so nothing learned at one lag is shared with another",
                    "It cannot produce more than one output"
                ],
                "correctExplanation": "Permuting the inputs together with the columns of the first weight matrix gives the same model: the order of the window is not used.",
                "incorrectExplanation": "The MLP is trained like any network and can have many outputs. What it lacks is weight sharing across time and any notion of the order of its inputs."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Backpropagation through time",
                "text": "In backpropagation through time, the derivative of the last hidden state with respect to the state k steps earlier is",
                "options": [
                    "a product of k Jacobian matrices diag(1 - h_s^2) U",
                    "a sum of k Jacobian matrices",
                    "the k-th power of the learning rate",
                    "the identity matrix, because the weights are shared"
                ],
                "correctExplanation": "Each step contributes one factor diag(1 - h_s^2) U, so the derivative over k steps is their product.",
                "incorrectExplanation": "The chain rule over the unrolled recursion multiplies one Jacobian per step. Sharing the weights does not make the product an identity."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Vanishing gradients",
                "text": "With tanh units, which condition on the recurrent matrix U is sufficient for the gradient through time to vanish?",
                "options": [
                    "U is symmetric",
                    "The largest singular value of U is above 1",
                    "U has full rank",
                    "The largest singular value of U is below 1"
                ],
                "correctExplanation": "The norm of the product is bounded by (gamma sigma_max(U))^k with gamma = 1 for tanh, which decays geometrically when sigma_max(U) < 1.",
                "incorrectExplanation": "The bound is (gamma sigma_max(U))^k. A largest singular value above 1 is necessary for explosion, not sufficient, and says nothing about vanishing being impossible."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Worked example: the scalar recursion",
                "text": "A scalar recursion h_t = 0.9 h_{t-1} + x_t is unrolled over 24 steps. By what factor is the gradient with respect to the first state scaled?",
                "options": [
                    "About 0.9",
                    "About 0.46",
                    "About 0.08",
                    "About 2 x 10^-8"
                ],
                "correctExplanation": "0.9^24 = 0.080. Over 168 steps the factor would be 2 x 10^-8.",
                "incorrectExplanation": "The factor is w^k = 0.9^24 = 0.080. The value 2 x 10^-8 belongs to 168 steps."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Gradient clipping",
                "text": "What does clipping the gradient norm at a threshold c do?",
                "options": [
                    "It repairs vanishing gradients by enlarging small gradients",
                    "It rescales the gradient to length c when its norm exceeds c, keeping its direction",
                    "It sets every coordinate above c to zero",
                    "It removes the last layers from the backward pass"
                ],
                "correctExplanation": "g is multiplied by min(1, c / ||g||): the step is limited when the gradient explodes, and the direction is unchanged.",
                "incorrectExplanation": "Clipping only limits large gradients. It does nothing for vanishing gradients, and it does not zero coordinates."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "The LSTM cell state",
                "text": "Which equation updates the cell state of an LSTM?",
                "options": [
                    "c_t = f_t * c_{t-1} + i_t * c~_t",
                    "c_t = tanh(W x_t + U c_{t-1})",
                    "c_t = o_t * tanh(h_t)",
                    "c_t = z_t * c_{t-1} + (1 - z_t) * x_t"
                ],
                "correctExplanation": "The old memory is kept in the share f_t and the candidate is written in the share i_t; the update is additive.",
                "incorrectExplanation": "The cell state is updated additively through the forget and input gates. The output gate acts on the hidden state h_t = o_t * tanh(c_t)."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Gradient along the cell state",
                "text": "Why can an LSTM keep a gradient over many steps?",
                "options": [
                    "Its weights are larger than those of a recurrent network",
                    "It uses no activation function",
                    "Along the cell state the derivative is a product of forget gates, with no weight matrix and no tanh derivative",
                    "It is trained without backpropagation"
                ],
                "correctExplanation": "dc_t/dc_{t-1} contains diag(f_t) on the direct path; with forget gates near 1 the product stays near 1.",
                "incorrectExplanation": "The LSTM is trained by backpropagation through time. Its advantage is the additive path through the cell state, gated by f_t."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Worked example: the forget gate",
                "text": "A cell has a constant forget gate f = sigma(2) = 0.881. What share of a stored value is left after 168 steps?",
                "options": [
                    "About 88%",
                    "About 32%",
                    "About 1%",
                    "About 5 x 10^-10"
                ],
                "correctExplanation": "0.881^168 = 5.5 x 10^-10: such a cell forgets a week-old value completely. With f = sigma(5) = 0.9933 the share is 0.32.",
                "incorrectExplanation": "The share is f^168. Only a forget gate very close to 1 keeps information for a week of hourly steps."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Number of weights",
                "text": "An LSTM layer and a recurrent layer have the same number of units n and inputs p. How do their numbers of weights compare?",
                "options": [
                    "They are equal",
                    "The LSTM has four times as many",
                    "The LSTM has twice as many",
                    "The LSTM has n times as many"
                ],
                "correctExplanation": "Each gate and the candidate have a block of n(n + p) + n weights: four blocks for the LSTM, three for the GRU, one for the recurrent network.",
                "incorrectExplanation": "The LSTM has three gates and one candidate, each with its own W, U and bias: four blocks against one."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "The GRU",
                "text": "Which statement about the gated recurrent unit is correct?",
                "options": [
                    "It has an update gate and a reset gate and no separate cell state",
                    "It has the same three gates as the LSTM",
                    "It has no gates",
                    "It replaces the recursion by a convolution"
                ],
                "correctExplanation": "h_t = z_t * h_{t-1} + (1 - z_t) * h~_t: the update gate plays the roles of the forget and input gates.",
                "incorrectExplanation": "The GRU has two gates (update and reset) and merges the cell state and the hidden state."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Causal convolutions",
                "text": "What makes a convolution causal?",
                "options": [
                    "Its kernel has an odd size",
                    "It is followed by a ReLU",
                    "The output at time t uses only inputs at time t and earlier",
                    "It has dilation 1"
                ],
                "correctExplanation": "A causal filter sees x_t, x_{t-d}, ..., x_{t-(k-1)d}: no future value enters the output at t.",
                "incorrectExplanation": "Causality is about the inputs used: none after t. Kernel size, dilation and activation do not decide it."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Receptive field of a TCN",
                "text": "A temporal convolutional network has 6 residual blocks, each with two convolutions of kernel size 3 and dilation 2^i in block i. What is its receptive field?",
                "options": [
                    "25 time steps",
                    "253 time steps",
                    "127 time steps",
                    "729 time steps"
                ],
                "correctExplanation": "R = 1 + 2(k - 1)(2^n - 1) = 1 + 4 x 63 = 253. Without dilation the same depth sees 1 + 4 x 6 = 25 steps.",
                "incorrectExplanation": "Each block i adds 2(k - 1)2^i inputs; summing over 6 blocks gives 1 + 4 x 63 = 253."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Depth and memory",
                "text": "A TCN with kernel size 3 must see one week of hourly data (168 steps). How many residual blocks with doubling dilation are needed at least?",
                "options": [
                    "3",
                    "4",
                    "5",
                    "6"
                ],
                "correctExplanation": "Five blocks see 1 + 4 x 31 = 125 steps, six blocks 253 steps.",
                "incorrectExplanation": "R = 1 + 4(2^n - 1): n = 5 gives 125 < 168, n = 6 gives 253."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "The adding problem",
                "text": "In the replication of the adding problem (sequence length 200, about 70,000 weights each), which networks reached a test error below 0.01 within 7,000 iterations?",
                "options": [
                    "The TCN and the GRU",
                    "The LSTM and the recurrent network",
                    "All four",
                    "Only the LSTM"
                ],
                "correctExplanation": "The GRU crossed 0.01 after 800 iterations and the TCN after 1,200; the LSTM (0.168) and the recurrent network (0.171) stayed at the error of always predicting 1.",
                "incorrectExplanation": "The LSTM and the recurrent network stayed near 0.17, the error of always predicting 1; the TCN and the GRU solved the task."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Teacher forcing",
                "text": "What is the exposure bias of a decoder trained with teacher forcing?",
                "options": [
                    "The decoder sees the test data during training",
                    "The encoder forgets the beginning of the window",
                    "In training the decoder receives the true previous value, at forecast time its own forecast, whose errors it never saw",
                    "The decoder is biased towards the mean of the training data"
                ],
                "correctExplanation": "The inputs of the decoder have a different distribution at forecast time, so errors can accumulate along the horizon.",
                "incorrectExplanation": "Teacher forcing does not leak test data. The issue is the mismatch between the true inputs of training and the forecast inputs of the rollout."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "The DeepAR likelihood",
                "text": "What does the network of DeepAR output at each time step?",
                "options": [
                    "A point forecast of the next value",
                    "The parameters of the law of the next value, for example mean and standard deviation",
                    "The 19 quantiles of the next value",
                    "A sample path of the whole horizon"
                ],
                "correctExplanation": "h_t gives theta(h_t), the parameters of a fixed likelihood (Gaussian or negative binomial); training maximises the log-likelihood.",
                "incorrectExplanation": "Quantiles and paths are obtained afterwards by sampling. The network itself outputs the parameters of the likelihood."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Scale handling in DeepAR",
                "text": "How does DeepAR handle series of very different scales?",
                "options": [
                    "It trains one network per scale group",
                    "It takes logarithms of every series",
                    "It standardises all series with the pooled mean and variance",
                    "It divides the inputs of each series by nu_i = 1 + its mean over the conditioning range and multiplies the output back"
                ],
                "correctExplanation": "The scale nu_i is computed from the conditioning range of each window; windows are also sampled with probability proportional to nu_i.",
                "incorrectExplanation": "The scaling is per series and uses only the conditioning range. A pooled standardisation would leave the series on different scales."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Ancestral sampling",
                "text": "Why does DeepAR feed a random draw, not the mean, back into the network at forecast time?",
                "options": [
                    "To obtain sample paths from the joint law of the horizon, from which quantiles of sums and maxima follow",
                    "Because the mean is not defined for a Gaussian law",
                    "To regularise the weights",
                    "To speed up the forecast"
                ],
                "correctExplanation": "Each draw is fed back as the next input; repeating this 200 times gives 200 paths of the joint predictive law.",
                "incorrectExplanation": "Feeding the mean gives one deterministic path and no joint distribution. Sampling is how the dependence between steps enters the forecast."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The electricity experiment",
                "text": "In the replication of the electricity experiment of Salinas et al. (2020), what normalised deviation (ND) did DeepAR reach on the seven test days?",
                "options": [
                    "0.091",
                    "0.160",
                    "0.074",
                    "0.007"
                ],
                "correctExplanation": "ND = 0.074, close to the 0.07 of the paper; the seasonal naive forecast has 0.091.",
                "incorrectExplanation": "The replication gives 0.074 for DeepAR (0.07 in the paper); 0.16 is the published value of matrix factorisation and 0.091 the seasonal naive."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Leakage-free training",
                "text": "A network is refitted every 28 days in a rolling-origin backtest. Which data may its early stopping use?",
                "options": [
                    "The forecast days that follow the refit",
                    "The last part of the training window, before the issue time",
                    "A random sample of the whole series",
                    "The forecast days of the previous year only"
                ],
                "correctExplanation": "The stopping epoch is a fitted quantity: like the weights and the scaling constants it must be chosen on data available at the issue time.",
                "incorrectExplanation": "Validation on the forecast days, or on a random sample that contains later data, selects the model with information from the test period."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Find the error in the AI answer: one seed",
                "text": "An AI assistant trains an LSTM once, finds a backtest MAE slightly below LightGBM and writes: \"The LSTM is the better model.\" What is wrong?",
                "options": [
                    "Nothing: a lower MAE settles the comparison",
                    "The MAE cannot be used for networks",
                    "The LSTM should have been trained without early stopping",
                    "One run is one draw: the result varies with the random seed, and the difference must be tested"
                ],
                "correctExplanation": "Across five seeds the backtest MAE of the LSTM ranged from 310 to 322 MW; a claim needs several seeds and a test of the loss differential.",
                "incorrectExplanation": "The initial weights and the batch order are random. The spread across seeds can be as large as the gap to the benchmark, so one run supports no ranking."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Find the error in the AI answer: the LSTM memory",
                "text": "An AI assistant writes: \"An LSTM remembers arbitrarily long histories, so the input window can be as long as we like without any cost.\" What is wrong?",
                "options": [
                    "The gates make a long memory possible, not automatic: the forget gates are learned and the gradient still decays",
                    "An LSTM cannot read more than 24 steps",
                    "LSTMs have no memory at all",
                    "Nothing: the statement is correct"
                ],
                "correctExplanation": "On the load the gradient of the trained LSTM 167 steps back was a tiny fraction of its last-step norm; in the adding problem the LSTM failed at 200 steps.",
                "incorrectExplanation": "Long memory is a property to be checked empirically. A longer window also costs computation and does not guarantee that distant inputs are used."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Find the error in the AI answer: the benchmark",
                "text": "An AI assistant reports: \"DeepAR beats the seasonal naive forecast on the load, so deep learning is the right choice.\" What is missing?",
                "options": [
                    "A larger network",
                    "A longer forecast horizon",
                    "A strong benchmark on the same origins, such as the LightGBM of Chapter 3, and a test of the difference",
                    "A different activation function"
                ],
                "correctExplanation": "A claim is tested against the strongest available benchmark, on origins fixed in advance, with a Diebold-Mariano test of the loss differential.",
                "incorrectExplanation": "Beating a naive forecast shows only that the model learned something. The decision needs the comparison with the best simple alternative."
            }
        }
    ]
};
