Raw results of three public forecasting benchmarks, saved once on 11 December 2026 (all under the Apache 2.0 licence).
Used in Chapter 11 (Quantlets/Ch_11/tsfm_models.py) and Chapter 13 (Quantlets/Ch_13/leaderboards.py).

fev_bench/: fev-bench (Shchur et al. 2025, arXiv:2509.26468), https://github.com/autogluon/fev, folder benchmarks/fev_bench.
- <model>.csv: one row per task (100 tasks) with the scores SQL, MASE, WAPE, WQL, the inference time and the flag
  trained_on_this_dataset (the model saw the task's data in training, as declared by the submission).
- _models.yaml: organisation, model type, Hugging Face link, zero-shot, commercial use allowed; _tasks.yaml: task definitions.
- _params.json: number of parameters of each open model, from the safetensors metadata of its Hugging Face repository.

gift_eval/: GIFT-Eval (Aksu et al. 2024, arXiv:2410.10393), https://huggingface.co/spaces/Salesforce/GIFT-Eval, folder results.
- <model>/all_results.csv: one row per dataset/horizon configuration (97), with MASE, CRPS (mean weighted quantile loss)
  and other scores; <model>/config.json: model type and the declared test-data leakage.

boom/: BOOM (Cohen et al. 2025, arXiv:2505.14766), https://huggingface.co/spaces/Datadog/BOOM, folder results.
- leaderboards/BOOM_leaderboard.csv: MASE and CRPS relative to seasonal naive (geometric means) and average rank of 23 models;
  the other files split the same scores by domain, metric type and horizon.
