// ============================================================
// Chapter 13 quiz bank: Evaluating AI forecasters: benchmarks, leakage, contamination and statistical comparison (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['evaluation'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "Geometric mean of relative scores",
                "text": "Why do fev-bench and GIFT-Eval aggregate error ratios to the seasonal naive with a geometric mean?",
                "options": [
                    "It always gives a lower number than the arithmetic mean, so models look better",
                    "The ratio of two models' aggregates then does not depend on the baseline",
                    "It removes the need for a baseline model",
                    "It weights the tasks by their number of series"
                ],
                "correctExplanation": "The baseline cancels in the ratio of two geometric means of ratios (Fleming and Wallace 1986).",
                "incorrectExplanation": "Being lower than the arithmetic mean is a by-product, not the reason; the reason is invariance to the baseline."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Clipping in the skill score",
                "text": "The fev-bench skill score clips every ratio to [0.01, 100] and counts a failed task as ratio 1. What does the clipping do?",
                "options": [
                    "It limits the weight of a single extreme task in the aggregate",
                    "It turns the skill score into a win rate",
                    "It removes tasks with covariates",
                    "It makes the score scale-dependent"
                ],
                "correctExplanation": "Clipping bounds each log-ratio, so one task cannot dominate the geometric mean.",
                "incorrectExplanation": "The clipping acts on each task ratio; it does not change which tasks are included or the nature of the score."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Win rate and average rank",
                "text": "On the fev-bench matrix of 65 entries with all tasks, the rankings by average rank and by win rate have Kendall tau 1.000. Why?",
                "options": [
                    "Both use the size of the errors",
                    "With one result per task, the win rate is a linear function of the average rank",
                    "Both are geometric means",
                    "The two rules use different tasks"
                ],
                "correctExplanation": "With one result per task and M entries, the share of opponents beaten on a task is (M - rank)/(M - 1); averaging over tasks gives a linear map.",
                "incorrectExplanation": "Neither rule uses the size of the errors: both only use their order on each task."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Arithmetic mean of ratios",
                "text": "The largest clipped SQL ratio in the fev-bench matrix is 28.5. What happens to an arithmetic mean of ratios?",
                "options": [
                    "Nothing: one task out of 100 cannot matter",
                    "It is dominated by the few largest ratios",
                    "It becomes equal to the geometric mean",
                    "It ignores the task"
                ],
                "correctExplanation": "An arithmetic mean adds the ratio itself; the geometric mean adds only its logarithm.",
                "incorrectExplanation": "A single large ratio adds about as much as many ordinary tasks to an arithmetic mean."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Kendall tau",
                "text": "What does Kendall's tau between two rankings of n models count?",
                "options": [
                    "The share of models with the same rank",
                    "Concordant minus discordant pairs, divided by the number of pairs",
                    "The correlation of the raw scores",
                    "The largest rank difference"
                ],
                "correctExplanation": "tau = (n_c - n_d) / C(n, 2).",
                "incorrectExplanation": "Kendall tau works on pairs of models, not on single ranks or raw scores."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Rank agreement and stability of the top ranks",
                "text": "fev-bench and GIFT-Eval rank 46 common models with Kendall tau 0.867, yet Chronos-2 moves 8 places. How can both be true?",
                "options": [
                    "The tau is wrong",
                    "Most pairs are far apart (baselines against leaders), so tau is high even if close models reorder",
                    "Kendall tau ignores the top of the ranking only",
                    "The two benchmarks use the same tasks"
                ],
                "correctExplanation": "Tau averages over all pairs; the many easy pairs dominate it.",
                "incorrectExplanation": "A high tau does not certify a stable order among close models."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Benchmarks of model makers",
                "text": "Toto models rank better on BOOM than on fev-bench or GIFT-Eval. BOOM was built by Datadog, maker of Toto. What do the numbers show?",
                "options": [
                    "That BOOM is biased",
                    "That Toto is overfitted",
                    "Each family ranks best on its maker's benchmark; a domain effect and a home effect cannot be separated here",
                    "Nothing, since ranks are noisy"
                ],
                "correctExplanation": "Toto was trained on observability data, the domain of BOOM; a third-party observability benchmark would be needed to separate the explanations.",
                "incorrectExplanation": "The chapter states what the numbers show without attributing intent."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Task bootstrap",
                "text": "What does a task bootstrap of a leaderboard assume?",
                "options": [
                    "That the origins are independent",
                    "That the tasks are exchangeable draws from a population of tasks",
                    "That the models are independent",
                    "That the errors are normal"
                ],
                "correctExplanation": "Resampling tasks with replacement treats them as exchangeable; related tasks make the intervals too narrow.",
                "incorrectExplanation": "The resampling unit is the task."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Lead of the fev-bench leader",
                "text": "Chronos-3 large leads Chronos-3 base by 0.38 skill points, 95% interval [0.16, 0.61], Holm-adjusted p = 0.002. Which statement is correct?",
                "options": [
                    "The lead is significant for the population of fev-bench tasks, not for your data",
                    "The lead is too small to matter, so it is not significant",
                    "Chronos-3 large is better on every task",
                    "The lead proves Chronos-3 large is best on any data"
                ],
                "correctExplanation": "The test treats the 100 tasks as the sample; the leader wins 69 of them.",
                "incorrectExplanation": "Significance concerns the task population of the benchmark; a small lead can be significant, and it does not transfer to other data."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Leakage flags",
                "text": "What does the GIFT-Eval test-data leakage flag of an entry certify?",
                "options": [
                    "That the benchmark verified the training data",
                    "Only a declaration by the submitter",
                    "That the model never saw any public data",
                    "That the entry is zero-shot on every configuration"
                ],
                "correctExplanation": "Both GIFT-Eval and fev-bench flags are written by the submitter and not verified.",
                "incorrectExplanation": "The flag is a declaration."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Contamination audit",
                "text": "TimesFM 2.5 flags 10% of the fev-bench tasks as seen in training. It ranks 37 on all tasks and 50 on the tasks it did not see. What does this suggest?",
                "options": [
                    "The seen tasks were among its best tasks",
                    "Its flags are false",
                    "It is better on unseen data",
                    "The audit is not informative"
                ],
                "correctExplanation": "Re-ranking all entries on the unseen tasks removes a gain that came from the tasks seen in training.",
                "incorrectExplanation": "A fall in rank on the unseen tasks means the seen tasks helped its published rank."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Library defaults",
                "text": "A backtest sends eight consecutive daily origins of one market in one batched call to a model with cross-learning on. Why is this leakage?",
                "options": [
                    "The batch is too large for the GPU",
                    "A later origin's history contains the outcome of an earlier origin, and the model reads all inputs jointly",
                    "The model forgets the covariates",
                    "The quantiles are clipped at zero"
                ],
                "correctExplanation": "Joint attention across inputs lets an earlier forecast use realised values present in a later history (Chapter 1).",
                "incorrectExplanation": "The issue is the information set of the forecast, not memory or clipping."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Coexisting claims of first place",
                "text": "TimesFM-3, t0-gamma, Timestral and Chronos-3 each announced first place on public leaderboards in 2026. Which explanation is consistent with the announcements?",
                "options": [
                    "Three of them are false",
                    "They differ in date, comparison set (e.g. pretrained only, agents excluded) and summary (average rank, skill score)",
                    "The leaderboards use random seeds",
                    "The benchmarks were changed after each announcement"
                ],
                "correctExplanation": "Each claim holds for its release day, its filtered set and its summary.",
                "incorrectExplanation": "The chapter states what is declared and what the numbers show, without calling claims false."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Differences in the third decimal",
                "text": "t0-gamma's GIFT-Eval MASE is 0.6580 on its model card, 0.6608 in its maker's announcement and 0.661 in the Timestral card. What follows?",
                "options": [
                    "The model card is wrong",
                    "A first place that rests on the third decimal needs a test of the gap",
                    "MASE is not a valid score",
                    "GIFT-Eval changed its data"
                ],
                "correctExplanation": "Differences of this size are within the variation of published numbers and of the benchmark.",
                "incorrectExplanation": "The point is the size of the difference relative to noise, not which number is right."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Diebold-Mariano test",
                "text": "In the DM test of two forecasters on a few dozen rolling origins, why is the HLN correction used?",
                "options": [
                    "To make the test one-sided",
                    "To correct the small-sample size of the test, with t(T-1) critical values",
                    "To remove the overlap of the windows",
                    "To convert MASE into SQL"
                ],
                "correctExplanation": "Harvey, Leybourne and Newbold (1997) scale the DM statistic and use the t distribution with T-1 degrees of freedom.",
                "incorrectExplanation": "HLN is a finite-sample correction of size; the lags of the HAC variance handle overlapping windows."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Holm adjustment",
                "text": "Among the four 2026 claimants on seven series, 4 of 21 DM tests are significant at 5% before adjustment and 0 after Holm. Why adjust?",
                "options": [
                    "To control the probability of at least one false rejection over all tests",
                    "To make tests more powerful",
                    "Because DM tests are biased",
                    "To remove the effect of the seasonal naive"
                ],
                "correctExplanation": "With 21 tests at 5% each, about one false rejection is expected by chance; Holm controls the family-wise error rate.",
                "incorrectExplanation": "Holm makes each test stricter, not more powerful."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Forecasters not separated by the test",
                "text": "Timestral 209M has the lower mean loss in 13 of 21 comparisons with the other claimants, none significant after Holm. Which wording is accurate?",
                "options": [
                    "It is the best model on these series",
                    "It is as good as the others",
                    "The tests cannot separate the four claimants on these data",
                    "It is worse than the others"
                ],
                "correctExplanation": "Not significant means not separated from noise by this test, never \"equal\" or \"best\".",
                "incorrectExplanation": "Neither \"best\" nor \"as good as\" follows from non-significant tests."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Model confidence set",
                "text": "On the seven series, the 90% model confidence sets contain on average 9.0 of 15 models. What does a large set mean?",
                "options": [
                    "Many models are equally accurate",
                    "The data cannot exclude many models from the set of the best ones at this level",
                    "The MCS failed",
                    "The seasonal naive is in every set"
                ],
                "correctExplanation": "The MCS contains the best models with probability at least 1 - alpha; a large set reflects limited information.",
                "incorrectExplanation": "Membership does not mean equal accuracy."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "MCS elimination",
                "text": "How does the model confidence set procedure eliminate models?",
                "options": [
                    "It drops the model with the largest standardised mean loss relative to the set, while equal predictive ability is rejected",
                    "It drops the model with the largest variance",
                    "It keeps the model with the lowest in-sample error",
                    "It drops all models with p < alpha in pairwise DM tests"
                ],
                "correctExplanation": "T_max = max of t_i; if H0 is rejected, the argmax is removed and the test repeated.",
                "incorrectExplanation": "The MCS uses a joint test of equal predictive ability with sequential elimination, not separate pairwise tests."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Calibration",
                "text": "The 10%-90% band of LLMTime (Qwen3-8B) covers 63.8% of the outcomes, Chronos-2 75.6%. What does this say about LLMTime?",
                "options": [
                    "Its bands are too narrow",
                    "Its bands are too wide",
                    "It is better calibrated",
                    "Coverage says nothing about calibration"
                ],
                "correctExplanation": "Nominal coverage is 80%; much lower coverage means too narrow bands.",
                "incorrectExplanation": "Coverage below the nominal level means too narrow intervals."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Latency",
                "text": "LLMTime takes 14.1 s per forecast on one laptop, about 444 times Chronos-2, with a larger error. What is the lesson?",
                "options": [
                    "Latency is irrelevant for evaluation",
                    "Cost is part of the result; a leaderboard without it hides a trade-off",
                    "LLMTime should run on more threads",
                    "Chronos-2 is a language model"
                ],
                "correctExplanation": "A forecaster is chosen on accuracy and cost together.",
                "incorrectExplanation": "The chapter treats latency as a result, not a detail."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Run-to-run variation",
                "text": "Two runs of LLMTime with 10 sampled paths each give MASE ranges up to 12.1% of the full-sample MASE. What should a report state?",
                "options": [
                    "Nothing: sampling is noise",
                    "The seed and the number of samples, and the run-to-run spread",
                    "Only the best run",
                    "Only the median run"
                ],
                "correctExplanation": "Two runs of the same forecaster can differ by more than some gaps between models.",
                "incorrectExplanation": "Reporting only one run hides the variation."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Find the error in the AI answer (1)",
                "text": "An AI assistant writes: \"I ranked the fev-bench entries by the arithmetic mean of their SQL ratios to the seasonal naive; this is the fev-bench skill score.\" What is the error?",
                "options": [
                    "Nothing: both are the same",
                    "The skill score is 1 minus the geometric mean of clipped ratios, not an arithmetic mean",
                    "The skill score uses MASE, not SQL",
                    "fev-bench has no baseline"
                ],
                "correctExplanation": "The two rankings have Kendall tau 0.968: the leader stays, close entries move.",
                "incorrectExplanation": "Check the formula: geometric mean with clipping, failed task = 1."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Find the error in the AI answer (2)",
                "text": "An AI assistant writes: \"Timestral 209M is the best model on our seven series because it has the lowest geometric mean of relative SQL; the DM tests are not significant, so the four 2026 models are equally accurate.\" What is the error?",
                "options": [
                    "The geometric mean is not a valid aggregate",
                    "Non-significant DM tests do not mean equal accuracy, and the lowest mean alone does not make it the best",
                    "DM tests cannot be used on SQL",
                    "The seasonal naive must be excluded"
                ],
                "correctExplanation": "Its probability of rank 1 under a series bootstrap is 0.424; not separated is not equal.",
                "incorrectExplanation": "Two errors: reading a point estimate as a verdict, and reading non-significance as equality."
            }
        }
    ]
};
