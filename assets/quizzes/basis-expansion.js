// ============================================================
// Chapter 7 quiz bank: Neural basis expansion and MLP forecasters: N-BEATS, N-HiTS and TiDE (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['basis-expansion'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 2,
            "en": {
                "title": "The N-BEATS block",
                "text": "In a block of N-BEATS (Neural Basis Expansion Analysis for Time Series), what do the two linear heads after the fully connected layers produce?",
                "options": [
                    "A mean and a variance of the next value",
                    "The hidden state passed to the next time step",
                    "Expansion coefficients of a backcast of the input window and of a forecast of the horizon",
                    "The attention weights of the input window"
                ],
                "correctExplanation": "Each block outputs coefficients theta^b and theta^f; multiplied by the basis matrices they give the backcast of the L inputs and the forecast of the H steps.",
                "incorrectExplanation": "N-BEATS has no recursion, no attention and no likelihood: a block maps the window to two coefficient vectors, one for the backcast and one for the forecast."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Doubly residual stacking",
                "text": "In doubly residual stacking, what does block l + 1 receive as input?",
                "options": [
                    "The input of block l minus the backcast of block l",
                    "The forecast of block l",
                    "The original window, unchanged",
                    "The sum of all earlier backcasts"
                ],
                "correctExplanation": "x_{l+1} = x_l - backcast_l: each block works on the part of the window that the earlier blocks did not explain, and the forecasts of all blocks are added.",
                "incorrectExplanation": "The backcasts are subtracted along the input path and the forecasts summed along the output path; every block after the first sees a residual, not the original window."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "The final forecast",
                "text": "How is the forecast of a stack of N-BEATS blocks formed in the chapter's implementation?",
                "options": [
                    "It is the forecast of the last block",
                    "It is the median of the block forecasts",
                    "It is the forecast of the block with the smallest backcast error",
                    "It is the last observed value plus the sum of the block forecasts"
                ],
                "correctExplanation": "The forecast starts from the last value y_T and adds the partial forecast of every block, as in the authors' code.",
                "incorrectExplanation": "Every block contributes: the partial forecasts are summed (and, in the chapter's code, added to the last observed value). The median appears only across networks of an ensemble."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "The trend basis",
                "text": "The trend basis of the interpretable N-BEATS uses the grid t = (0, 1, ..., H - 1)/H and degree p = 2. With coefficients (10, 4, -2) and H = 4, what is the forecast at the last step?",
                "options": [
                    "12.000",
                    "11.875",
                    "10.000",
                    "14.000"
                ],
                "correctExplanation": "At t = 0.75: 10 + 4(0.75) - 2(0.75)^2 = 10 + 3 - 1.125 = 11.875.",
                "incorrectExplanation": "The last grid point is (H - 1)/H = 0.75, not 1; evaluating the polynomial at t = 1 gives 12, a common slip."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The seasonality basis",
                "text": "The seasonality basis uses K = floor(H/2 - 1) harmonics. How many basis functions (rows) does it have for H = 48?",
                "options": [
                    "23",
                    "48",
                    "47",
                    "24"
                ],
                "correctExplanation": "K = floor(24 - 1) = 23 harmonics, each with a cosine and a sine, plus the constant: 2K + 1 = 47 rows.",
                "incorrectExplanation": "Count the constant and both the cosine and the sine of each of the K = 23 harmonics: 2 x 23 + 1 = 47."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Shared weights in the interpretable stacks",
                "text": "In the interpretable N-BEATS of Oreshkin et al. (2020), how are the weights of the three blocks of a stack set?",
                "options": [
                    "They are shared within the stack",
                    "Each block has its own weights",
                    "They are fixed at their initial values",
                    "They are copied from the generic network"
                ],
                "correctExplanation": "The trend stack (3 blocks of 256 units) and the seasonality stack (3 blocks of 2048 units) each share their weights across the blocks of the stack.",
                "incorrectExplanation": "The paper shares the weights inside each interpretable stack; only the bases are fixed, the weights are trained."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Number of weights of a generic block",
                "text": "A generic N-BEATS block has four fully connected layers of 512 units and identity bases. For M4 Hourly with H = 48 and L = 7H = 336, about how many weights does one block have?",
                "options": [
                    "About 0.3 million",
                    "About 35 million",
                    "About 4.3 million",
                    "About 1.16 million"
                ],
                "correctExplanation": "336 x 512 + 512 for the first layer, three layers of 512 x 512 + 512, and the heads 512 x 336 + 336 and 512 x 48 + 48: 1,157,504 weights.",
                "incorrectExplanation": "About 35 million is the whole network of 30 blocks, and about 4.3 million is one block at the horizon 720 with L = 3600; one M4 block has 1,157,504 weights."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "The ensemble of N-BEATS",
                "text": "On M4 Hourly, one generic N-BEATS network has an OWA (Overall Weighted Average) of 0.453 and the median of 18 generic networks 0.371; the M4 winner has 0.440. What follows?",
                "options": [
                    "The ensemble is an optional extra: one network already beats the M4 winner",
                    "The ensemble is part of the method: one network is behind the M4 winner and the median of many networks is ahead of it",
                    "The two are not comparable, because OWA depends on the ensemble size",
                    "One network is better, because a lower OWA is worse"
                ],
                "correctExplanation": "OWA is relative to Naive2, lower is better. 0.453 is above the winner's 0.440; only the median ensemble (0.371) is below it.",
                "incorrectExplanation": "A lower OWA is better. The single network (0.453) does not beat the M4 winner (0.440); the median of 18 networks does."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Size of the ensemble",
                "text": "The paper uses 180 networks per ensemble; the chapter uses 18 per kind. What does the OWA of the chapter's random sub-ensembles show as the number of members grows?",
                "options": [
                    "A fast fall up to about a dozen members, then a flat curve",
                    "A linear fall up to 180 members",
                    "No change after two members",
                    "A rise, because more members average out the good networks"
                ],
                "correctExplanation": "The mean OWA falls from 0.478 for one member to 0.382 for 12 and 0.376 for 24, consistent with Figure 3 of Oreshkin et al., where 18 models lose less than 0.5% OWA against 180.",
                "incorrectExplanation": "Most of the gain of the median comes from the first members; the curve flattens after about a dozen networks."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Losses of the M4 ensemble",
                "text": "Why does the N-BEATS ensemble on M4 train networks with sMAPE, MAPE and MASE losses?",
                "options": [
                    "Because only one of the three losses is differentiable",
                    "To make the training faster",
                    "The losses weight the series differently, and the mixture balances the two parts of OWA",
                    "To obtain prediction intervals"
                ],
                "correctExplanation": "Percentage losses and scaled losses favour different series; the median of networks trained on each balances sMAPE and MASE, the two terms of OWA.",
                "incorrectExplanation": "All three losses are used for diversity of the members. They produce point forecasts only; no interval comes from them."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Interpretation of the N-BEATS-I stacks",
                "text": "On M4 Hourly, the range of the trend stack is a median 0.015 of the range of the seasonality stack. How should the trend stack be read on these series?",
                "options": [
                    "As a statistical estimate of the trend, with its standard error",
                    "As proof that the hourly series have no trend",
                    "As the output of an unused stack that can be deleted without loss",
                    "As a level for the 48 hours; the split between stacks is learned for accuracy, not identified"
                ],
                "correctExplanation": "The bases constrain the shape of each stack's output, but nothing identifies a 'true' trend; on 48 hourly steps the trend stack mostly sets the level.",
                "incorrectExplanation": "The stacks are named by their bases. Their outputs are a decomposition the network found useful for the loss, not estimates with a statistical meaning."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Multi-rate sampling",
                "text": "In N-HiTS (Neural Hierarchical interpolation for Time Series), what does max-pooling with kernel k do to the input of a block?",
                "options": [
                    "It forecasts k steps at a time",
                    "It shrinks the window to ceil(L/k) values, keeping the largest value of each run of k",
                    "It removes the k largest values",
                    "It repeats each value k times"
                ],
                "correctExplanation": "MaxPool(x, k) replaces each run of k inputs by its maximum, so the block sees a coarser window of ceil(L/k) values and has fewer input weights.",
                "incorrectExplanation": "Pooling acts on the input, not on the output: it reduces the window to ceil(L/k) values. The forecast is coarsened by the interpolation, not by the pooling."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Hierarchical interpolation",
                "text": "An N-HiTS block with downsampling factor r = 24 forecasts a horizon of H = 96. How many knots does it output, and how is the horizon filled?",
                "options": [
                    "4 knots, interpolated linearly to 96 steps",
                    "96 values, one per step",
                    "24 knots, repeated four times",
                    "1 knot, held constant"
                ],
                "correctExplanation": "m = ceil(96/24) = 4 knots; linear interpolation gives the 96 steps.",
                "incorrectExplanation": "The block outputs ceil(H/r) points, here 4, and interpolates between them. Note that the paper's expressiveness ratio is the inverse 1/r."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Interpolation with a single knot",
                "text": "The N-HiTS chosen on ETTm2 at H = 96 has factors (180, 60, 1). What do the first two stacks forecast?",
                "options": [
                    "The daily cycle at two resolutions",
                    "Nothing, because their kernel is 1",
                    "A constant over the horizon: each has a single knot",
                    "The weekly cycle"
                ],
                "correctExplanation": "With r >= H the block has one knot, so its forecast is flat over the horizon; the last stack (r = 1) carries the shape.",
                "incorrectExplanation": "A factor larger than or equal to the horizon leaves a single knot: a constant. The detail must come from the stack with r = 1."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Saving of weights",
                "text": "At H = 720 (L = 3600), the chosen N-HiTS has 7,442,277 weights and the N-BEATS baseline 12,967,584. Where does the saving come from?",
                "options": [
                    "From fewer hidden units",
                    "From sharing weights across stacks",
                    "From a smaller backcast head",
                    "From the pooled inputs and the few knots of the first two stacks"
                ],
                "correctExplanation": "Pooling shrinks the first layer and the knots shrink the forecast head of the coarse stacks; the backcast head still has L outputs.",
                "incorrectExplanation": "Both networks use 2 layers of 512 units and full backcast heads of L outputs; the difference is in the pooled input layers and the forecast heads with few knots."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Selection on validation",
                "text": "At H = 192 on ETTm2, the N-HiTS draw chosen on validation has a test MSE of 0.265; the best of the 20 draws on the test part has 0.246; N-BEATS has 0.259. Which number may be reported as out-of-sample?",
                "options": [
                    "0.246, because it was measured on the test part",
                    "0.265, because the choice used the validation part only",
                    "The mean of 0.246 and 0.265",
                    "Any of them, if all 20 draws are shown"
                ],
                "correctExplanation": "The minimum over 20 test scores is chosen with the test data and is biased downwards; here it would even reverse the ranking against N-BEATS. Only the validation choice is an honest test result.",
                "incorrectExplanation": "Choosing the minimum on the test part turns the test set into a selection set. Showing all draws does not remove the bias of reporting the minimum."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Standardised scores",
                "text": "The ETT results of the chapter and of Challu et al. (2023) are MSE and MAE on standardised data. What does standardisation use?",
                "options": [
                    "The mean and standard deviation of each channel on the training part",
                    "The mean and standard deviation of the whole series",
                    "The mean and standard deviation of the test part",
                    "The minimum and maximum of each window"
                ],
                "correctExplanation": "Each of the seven channels is standardised with statistics of the training part, so no test information enters the scaling.",
                "incorrectExplanation": "Using the whole series or the test part leaks information from the evaluation period into the inputs."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Long-horizon settings of N-HiTS",
                "text": "Which setting belongs to the long-horizon experiments of Challu et al. (2023, Table A3)?",
                "options": [
                    "Look-back L = 2H and 30 stacks",
                    "An ensemble of 180 networks",
                    "Look-back L = 5H, three stacks of one block with two layers of 512 units, MAE loss",
                    "A Student-t likelihood"
                ],
                "correctExplanation": "Table A3: L = 5H, 3 stacks x 1 block, 2 layers of 512, MAE, 1,000 steps, batch 256, learning rate halved three times.",
                "incorrectExplanation": "30 stacks and 180 networks are the M4 settings of N-BEATS; N-HiTS on ETT uses three single-block stacks and the MAE loss."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "The TiDE encoder",
                "text": "What does the dense encoder of TiDE (Time-series Dense Encoder) take as input?",
                "options": [
                    "Only the last value of the series",
                    "The attention weights of a transformer",
                    "A recurrent hidden state",
                    "The look-back window, the projected covariates of the past and future steps, and static attributes"
                ],
                "correctExplanation": "The covariates of every step are projected to a low dimension and stacked with the look-back and the attributes, then passed through residual blocks.",
                "incorrectExplanation": "TiDE is built from multilayer perceptrons only: no attention and no recursion. Its encoder reads the whole look-back and the projected covariates."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "The global linear residual",
                "text": "TiDE adds a linear map from the look-back to the horizon to the output of its decoder. What does this give the model?",
                "options": [
                    "A linear forecaster as a special case, so the network only has to learn the non-linear part",
                    "Prediction intervals",
                    "A recurrent memory",
                    "A smaller look-back"
                ],
                "correctExplanation": "With the residual, a linear model of the look-back is contained in TiDE; Das et al. relate this to linear dynamical systems (their Appendix A).",
                "incorrectExplanation": "The skip connection is a linear map of the look-back. It makes linear forecasters a special case; it gives no intervals and no memory."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Reversible instance normalisation",
                "text": "RevIN (Reversible Instance Normalisation) normalises a look-back window (10, 12, 14, 16). The network outputs 1.5 on the normalised scale. What is the forecast on the original scale?",
                "options": [
                    "1.5",
                    "About 16.35",
                    "About 14.50",
                    "13"
                ],
                "correctExplanation": "mu = 13 and sigma = sqrt(5) = 2.236 (population standard deviation of the window); 13 + 2.236 x 1.5 = 16.35.",
                "incorrectExplanation": "The output is mapped back with the mean and standard deviation of the same window: mu + sigma x 1.5, with mu = 13 and sigma = 2.236."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Fully connected forecasters and the window",
                "text": "Why can a network of fully connected layers forecast a whole horizon of H steps in one pass?",
                "options": [
                    "Because it feeds each forecast back as input",
                    "Because it has a hidden state",
                    "Because its output layer has H units: the forecast is direct, with no recursion",
                    "Because it uses the H most recent values only"
                ],
                "correctExplanation": "N-BEATS, N-HiTS and TiDE are direct multi-output forecasters: one output per step of the horizon, so errors are not fed back.",
                "incorrectExplanation": "Feeding forecasts back is the recursive strategy of Chapter 3. These networks map the window to all H steps at once."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Comparing with published tables",
                "text": "On ETTm2 at H = 720, Table 1 of Challu et al. (2023) reports an MSE of 0.401 for N-HiTS and 0.411 for N-BEATS. With the same rows, splits and settings, the chapter obtains 0.468 for N-HiTS and 0.434 for N-BEATS. What is a sound reading?",
                "options": [
                    "N-BEATS is the better model for long horizons",
                    "The original paper contains an error",
                    "The chapter's replication is wrong, because it disagrees with the paper",
                    "The ranking of one paper is one outcome of a noisy experiment; here the N-HiTS draws at 720 range from 0.434 to 0.557"
                ],
                "correctExplanation": "Each number is one search with one test period and no test of the gap; the spread of the search draws is wider than the gap between the two models, so neither table settles the ranking.",
                "incorrectExplanation": "Neither the paper nor the replication tests the gap between the models. A ranking that changes under the same protocol is evidence that the gap is within the noise of the search, not that one side is wrong or that the other model is better."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Find the error in the AI answer",
                "text": "An AI assistant writes: \"N-HiTS has fewer weights than N-BEATS because it pools the backcast.\" What is wrong?",
                "options": [
                    "N-HiTS pools the input and interpolates the forecast; the backcast head keeps all L outputs",
                    "N-HiTS has more weights than N-BEATS",
                    "N-HiTS has no backcast",
                    "Nothing: the statement is correct"
                ],
                "correctExplanation": "The saving comes from the pooled input layer and the small forecast heads with few knots; the backcast still reconstructs the full window of L values.",
                "incorrectExplanation": "The backcast of an N-HiTS block has L outputs, as in N-BEATS, because it is subtracted from the full window. Pooling acts on the input and interpolation on the forecast."
            }
        }
    ]
};
