// ============================================================
// Chapter 12 quiz bank: Large language models for time series: prompting, reprogramming, multimodal context and agents (EN)
// 24 questions, 20 drawn per attempt.
// correct = index (0-3) of the right option in the original order.
// incorrectExplanation must not name a letter: the engine prepends
// "The correct answer is X) ..." after shuffling the options.
// ============================================================
window.AITS_DATA.quizzes['llm-ts'] = {
    "draw": 20,
    "questions": [
        {
            "correct": 1,
            "en": {
                "title": "LLMTime scaling",
                "text": "LLMTime subtracts an offset b below the minimum of the history before writing the digits. Why?",
                "options": [
                    "To remove the trend of the series",
                    "To make every scaled value positive, so no minus sign is needed",
                    "To normalise the series to unit variance",
                    "To align the series with the tokeniser vocabulary"
                ],
                "correctExplanation": "With b below the minimum, all scaled values are positive and the model only has to generate digits and commas.",
                "incorrectExplanation": "The offset is a shift, not a detrending or a standardisation; its purpose is the sign of the scaled values."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Digits and tokens",
                "text": "Why did LLMTime insert spaces between digits for GPT-3 but not for LLaMA or Qwen3?",
                "options": [
                    "Spaces lower the temperature of the sampling",
                    "LLaMA cannot read spaces",
                    "GPT-3's tokeniser merges digits into multi-digit tokens; LLaMA and Qwen3 already split every digit",
                    "Spaces make the strings shorter"
                ],
                "correctExplanation": "The aim is one token per digit; tokenisers that already split digits do not need the spaces, and spaces then hurt.",
                "incorrectExplanation": "Think of how byte-pair encoding cuts a number such as 1234 into pieces."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "The density of a value",
                "text": "LLMTime turns the probability P(s) of the digits of a value into a log-density of the value x. Which term accounts for the scaling x = a z + b?",
                "options": [
                    "minus log a",
                    "plus k log 10",
                    "plus log b",
                    "minus log P(s)"
                ],
                "correctExplanation": "The Jacobian of z = (x - b)/a is 1/a, so log p_x(x) = log P(s) + k log 10 - log a.",
                "incorrectExplanation": "The k log 10 term turns a bin probability into a density in z; the change of variables to x adds another term."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The context window",
                "text": "On the Romanian hourly load, LLMTime with a 4,096-token window read fewer than 1,000 hours of history. Why?",
                "options": [
                    "The model was told to ignore older values",
                    "Qwen3 forgets values older than 1,000 tokens",
                    "Each value costs about four tokens and space is reserved for the output",
                    "The data start only 1,000 hours before the origin"
                ],
                "correctExplanation": "Three digits and a comma per value, plus 1.2 times the expected output, must fit in 4,096 tokens.",
                "incorrectExplanation": "Count the tokens one value needs in the encoding."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Base and instruction-tuned models",
                "text": "Why does LLMTime use base models rather than chat (instruction-tuned) models?",
                "options": [
                    "Base models are always larger",
                    "Gruver et al. found alignment made GPT-4 worse calibrated than GPT-3 for this task",
                    "Chat models cannot generate digits",
                    "Base models have longer context windows"
                ],
                "correctExplanation": "The authors attribute part of GPT-4's weaker results to alignment (and tokenisation); base models continue a string without a chat format.",
                "incorrectExplanation": "The issue is calibration of the next-token probabilities after alignment."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "PromptCast",
                "text": "What distinguishes PromptCast from LLMTime?",
                "options": [
                    "PromptCast uses no language model",
                    "PromptCast samples 20 paths per origin",
                    "PromptCast scales the series with an offset",
                    "The history and the question are written as sentences, and the language models are fine-tuned"
                ],
                "correctExplanation": "PromptCast poses forecasting as question answering with sentence templates and trains the models on those prompts.",
                "incorrectExplanation": "Compare the input format and whether the model is trained."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "One Fits All",
                "text": "Which weights of GPT-2 are trained in One Fits All (OFA)?",
                "options": [
                    "The layer norms and the positional embeddings, besides the new input layer and head",
                    "All attention and feed-forward weights",
                    "Only the token embeddings",
                    "None: OFA is used zero-shot"
                ],
                "correctExplanation": "OFA freezes self-attention and feed-forward layers and fine-tunes the layer norms and positions; the patch embedding and the head are new.",
                "incorrectExplanation": "OFA keeps the body of GPT-2 frozen and trains only a small part plus the new layers."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The ablation without the LLM",
                "text": "In the ablation 'without the LLM' of Tan et al. (2024), what is removed?",
                "options": [
                    "The patching of the input",
                    "The output head",
                    "The language model: the patch embeddings go straight to the head",
                    "The instance normalisation"
                ],
                "correctExplanation": "Everything else is kept and trained; only the LLM body is removed.",
                "incorrectExplanation": "An ablation changes one part and keeps the rest fixed."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Interpretation of an ablation",
                "text": "OFA has a lower MSE than DLinear on one horizon. What does this show about GPT-2?",
                "options": [
                    "That GPT-2 has learned the physics of transformers",
                    "Nothing by itself: only the ablation that removes the LLM isolates its effect",
                    "That pretrained text knowledge transfers to time series",
                    "That DLinear is a weak baseline"
                ],
                "correctExplanation": "OFA and DLinear differ in many parts; the controlled comparison is OFA against OFA without the LLM.",
                "incorrectExplanation": "Ask which comparison changes only the language model."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Context-aided forecasting",
                "text": "In the Context is Key benchmark, what makes a task suitable?",
                "options": [
                    "The series is longer than 10,000 points",
                    "The series has no seasonality",
                    "The forecast is scored with MSE",
                    "The text contains information needed for a good forecast that the history does not show"
                ],
                "correctExplanation": "Tasks are built so that the context (future events, constraints, causes) is essential.",
                "incorrectExplanation": "The benchmark tests the use of the text, not the length of the series."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "The RCRPS",
                "text": "What does the region-of-interest CRPS of Context is Key add to the CRPS?",
                "options": [
                    "More weight on the steps the text is about, and a penalty for violated constraints",
                    "A correction for the length of the series",
                    "A scaling by the seasonal naive MAE",
                    "The likelihood of the text"
                ],
                "correctExplanation": "RCRPS weighs the region of interest separately and adds a penalty when a forecast breaks a stated constraint.",
                "incorrectExplanation": "Think of what the text refers to: specific steps and constraints."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "The modality gap",
                "text": "Which statement describes the modality gap of the lecture?",
                "options": [
                    "LLMs cannot read numbers at all",
                    "Time series models cannot be fine-tuned",
                    "An LLM reads text well but writes numbers worse than a time series model, which cannot read text",
                    "Text and series must have the same length"
                ],
                "correctExplanation": "Hence the split of work: the LLM parses the text, the time series model produces the numbers.",
                "incorrectExplanation": "The two kinds of model have complementary skills."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Observances",
                "text": "A planner flags 'Constitution Day' (a working day in Romania) as a non-working day. What happens to the Chronos-2 forecast?",
                "options": [
                    "Nothing: Chronos-2 ignores covariates",
                    "It lowers the load on a working day, so the error rises",
                    "It raises the load",
                    "The forecast becomes a seasonal naive forecast"
                ],
                "correctExplanation": "The flag tells Chronos-2 to expect a holiday profile; on a working day this moves the forecast in the wrong direction.",
                "incorrectExplanation": "A wrong input to a correct model gives a wrong forecast."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Scoring a planner",
                "text": "Why does the case study also run Chronos-2 with the true calendar flag?",
                "options": [
                    "To have a seasonal naive baseline",
                    "To train the planner",
                    "To measure the time of the planner",
                    "To separate the error of the planner (the flag) from the error of the forecaster"
                ],
                "correctExplanation": "With the true flag, the remaining error belongs to Chronos-2; the difference to the planner's flag is the planner's error.",
                "incorrectExplanation": "It plays the role of an ideal parser."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "Chronos-3 text steering",
                "text": "How does the text reach the forecast in Chronos-3?",
                "options": [
                    "An LLM translates it into templated statements, a frozen text encoder embeds them as prefix tokens",
                    "The LLM writes the 24 forecast values",
                    "The text is converted into a holiday dummy by a regular expression",
                    "The text replaces the context of the series"
                ],
                "correctExplanation": "The statement vocabulary is restricted; Qwen3-Embedding-0.6B embeds the statements, a projection makes them prefix tokens.",
                "incorrectExplanation": "The translator, the encoder and the series model have separate roles."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "STRIDE",
                "text": "What does STRIDE add to Chronos-2?",
                "options": [
                    "A longer context window",
                    "A second quantile head",
                    "A prefix token from the hidden state of a small LLM distilled to reason about the series",
                    "A covariate for holidays"
                ],
                "correctExplanation": "The mean-pooled hidden state of a distilled Gemma-3-4B is projected and prefixed to the series tokens.",
                "incorrectExplanation": "Look for where the reasoning of the LLM enters the time series model."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Time-series language models",
                "text": "What is a time-series language model (TSLM) such as ChatTS?",
                "options": [
                    "A time series model with a text-only output head",
                    "An LLM with an encoder that turns patches of a series into tokens among the words",
                    "A tokeniser for digits",
                    "A benchmark of questions about series"
                ],
                "correctExplanation": "ChatTS encodes patches with a small network and inserts them among the text tokens of Qwen2.5-14B.",
                "incorrectExplanation": "The series enters as tokens of a language model."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "GRPO",
                "text": "In group relative policy optimisation, how is the advantage of an answer computed?",
                "options": [
                    "From a learned value network",
                    "From the length of the answer",
                    "From the KL divergence to the reference model",
                    "As its reward minus the mean reward of the group of answers to the same prompt, divided by their standard deviation"
                ],
                "correctExplanation": "GRPO needs no value network: the rewards of G answers to one prompt are standardised within the group.",
                "incorrectExplanation": "The name says it: relative within a group."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "A verifiable reward",
                "text": "Why can a forecasting LLM be trained with reinforcement learning from verifiable rewards?",
                "options": [
                    "Because the realised values give a score for every forecast",
                    "Because forecasts are always correct",
                    "Because the reward is given by a human rater",
                    "Because time series have no noise"
                ],
                "correctExplanation": "Once the target is observed, a score such as an error or a likelihood is a reward that needs no human judgement.",
                "incorrectExplanation": "Ask where the reward comes from."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "An agent loop",
                "text": "In a ReAct-style forecasting agent, what is an observation?",
                "options": [
                    "The next value of the series",
                    "The system prompt",
                    "The result of a tool call, returned to the model as text",
                    "The final forecast"
                ],
                "correctExplanation": "The model alternates reasoning, a tool call and its result, until it answers.",
                "incorrectExplanation": "The loop passes the output of each tool back to the model."
            }
        },
        {
            "correct": 1,
            "en": {
                "title": "Auditing an agent",
                "text": "Which baseline best shows whether an LLM agent that picks a forecaster adds anything?",
                "options": [
                    "The seasonal naive forecast alone",
                    "A fixed rule that picks the lowest validation error from the same backtests",
                    "A larger LLM",
                    "The agent without its system prompt"
                ],
                "correctExplanation": "If the agent only follows its backtests, the rule does the same without the LLM and its cost.",
                "incorrectExplanation": "Compare the agent with what its tools already decide."
            }
        },
        {
            "correct": 3,
            "en": {
                "title": "Leakage in an agent",
                "text": "An agent's backtest tool evaluates models on origins inside the test period. What is the consequence?",
                "options": [
                    "None, as long as the agent does not see the values",
                    "The agent becomes slower",
                    "The DM test is no longer needed",
                    "The choice uses test information: its test score is optimistic"
                ],
                "correctExplanation": "Validation origins must end before the first test origin; otherwise the selection leaks the test period.",
                "incorrectExplanation": "Ask what the tool saw when the choice was made."
            }
        },
        {
            "correct": 0,
            "en": {
                "title": "MCP",
                "text": "What does the Model Context Protocol (MCP) standardise?",
                "options": [
                    "How a server exposes tools (and resources, prompts) that an LLM host can call",
                    "The architecture of a time series model",
                    "The format of the forecast quantiles",
                    "The licence of open weights"
                ],
                "correctExplanation": "MCP is a protocol between hosts, clients and servers (JSON-RPC 2.0); a forecasting tool could be one of its tools.",
                "incorrectExplanation": "It is an interface for tools, not a model."
            }
        },
        {
            "correct": 2,
            "en": {
                "title": "Find the error in the AI answer",
                "text": "An AI assistant writes: \"TSFM.ai runs a public MCP forecasting server, so any agent can call Chronos through it.\" What is wrong?",
                "options": [
                    "Nothing: the statement is correct",
                    "MCP cannot call forecasting models",
                    "TSFM.ai states that it offers no public forecasting MCP server; it publishes design guidance",
                    "Chronos is not open source"
                ],
                "correctExplanation": "TSFM.ai's own pages say it does not offer a public forecasting MCP endpoint; a server must call your own provider or local model.",
                "incorrectExplanation": "Check the claim on the provider's own page."
            }
        }
    ]
};
