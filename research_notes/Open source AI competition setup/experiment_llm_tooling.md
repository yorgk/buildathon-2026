# Lightweight experiment-tracking and LLM-solution tooling for a 40-hour auto-scored competition (as of 22 Nov 2026)

Data provenance for the numbers in the tables below:
- **Stars, last push and licence** come from the GitHub search API on 2026-11-22. Each repo URL is the source.
- **Latest release** comes from PyPI JSON (`https://pypi.org/pypi/<pkg>/json`), also queried 2026-11-22.
- Star counts are rounded.
- "Last push" means the last commit to any branch. "Last release" is the last PyPI upload.

## 1. Experiment tracking tied to git commits: what fits "log score + commit + config per run" with near-zero setup?

### Takeaway
For a solo 40-hour sprint, the lowest-cost option is a plain append-only `runs.jsonl` writer. It needs about 20 lines in `harness/run.py` and records timestamp, `git rev-parse HEAD`, a dirty flag, config, val score and per-class counts. A git commit per improvement (already in CLAUDE.md) adds no tool and no server. If a dashboard is wanted, **trackio** is the lightest real tracker: wandb-compatible API, local SQLite, free, 1 line to swap in. MLflow is the heavier choice that captures the git commit automatically. DVC experiments is the most "git-native" option but costs more setup. guild.ai is stale and Sacred is slowing, so skip both. W&B works but is not OSS and needs an account.

### Cited Findings

| Tool | GitHub | Stars | Last push / last release | Licence | Notes |
|---|---|---|---|---|---|
| MLflow | [mlflow/mlflow](https://github.com/mlflow/mlflow) | ~28.9k | 2026-11-22 / 3.18.0 (2026-11-03) | Apache-2.0 | Repo now describes itself as "open source AI engineering platform for agents, LLMs, and ML models" ([repo](https://github.com/mlflow/mlflow)) |
| DVC (moved to treeverse org) | [treeverse/dvc](https://github.com/treeverse/dvc) | ~16.0k | 2026-11-20 / 3.67.1 (2026-03-31) | Apache-2.0 | Repo is under `treeverse` now (the old `iterative/dvc` search returned nothing) ([repo](https://github.com/treeverse/dvc)) |
| dvclive | [treeverse/dvclive](https://github.com/treeverse/dvclive) | ~195 | 2026-11-16 / 3.49.1 (2026-06-05) | Apache-2.0 | DVC's logger ([repo](https://github.com/treeverse/dvclive)) |
| W&B client | [wandb/wandb](https://github.com/wandb/wandb) | ~11.3k | 2026-11-21 / 0.31.2 (2026-11-21) | MIT (client only; the hosted service is proprietary, free tier) | ([repo](https://github.com/wandb/wandb)) |
| ClearML | [clearml/clearml](https://github.com/clearml/clearml) | ~6.9k | 2026-11-03 / 2.2.0 (2026-11-03) | Apache-2.0 | Self-host server or hosted tier; heavier ([repo](https://github.com/clearml/clearml)) |
| Aim | [aimhubio/aim](https://github.com/aimhubio/aim) | ~6.3k | 2026-11-07 push / **last release 3.29.1 on 2025-05-08** | Apache-2.0 | Release cadence has stalled for 18 months, so treat it as slowing ([PyPI](https://pypi.org/pypi/aim/json)) |
| Sacred | [IDSIA/sacred](https://github.com/IDSIA/sacred) | ~4.4k | **2025-10-22** / 0.8.7 (2024-11-26) | MIT | Low activity; config-injection style ([repo](https://github.com/IDSIA/sacred)) |
| trackio (Hugging Face) | [gradio-app/trackio](https://github.com/gradio-app/trackio) | ~1.8k | 2026-11-12 / 0.45.1 (2026-11-12) | MIT | "lightweight, local-first, and free experiment tracking library" ([repo](https://github.com/gradio-app/trackio)) |
| guild.ai | [guildai/guildai](https://github.com/guildai/guildai) | ~0.9k | **2025-04-29** / **0.9.0 (2023-02-25)** | Apache-2.0 | **Stale or abandoned**: no PyPI release since Feb 2023 ([PyPI](https://pypi.org/pypi/guildai/json)) |

- **trackio API.** It "is API compatible with `wandb.init`, `wandb.log`, and `wandb.finish`" and can be used via `import trackio as wandb` ([trackio README](https://github.com/gradio-app/trackio)).
- **trackio storage.** Logs go to a local SQLite DB, with optional freezing to Parquet ([trackio README](https://github.com/gradio-app/trackio)).
- **trackio dashboard and sync.** It ships a local dashboard. It can sync to a Hugging Face Space via `space_id` or `trackio.sync()` ([trackio README](https://github.com/gradio-app/trackio)).
- **trackio alerts.** Alerts go to the terminal, the dashboard, and webhooks (Slack/Discord) ([trackio README](https://github.com/gradio-app/trackio)).
- **trackio does not capture git.** The README does not say trackio records the git commit. Config is recorded only if passed to `trackio.init(config=...)`, so the commit hash must be logged manually ([trackio README](https://github.com/gradio-app/trackio)).
- **W&B licensing.** The W&B client is MIT, but the service is the "AI developer platform" (hosted SaaS) ([wandb repo](https://github.com/wandb/wandb)).

### Inferences
- **Recommended setup: JSONL ledger plus git.** Have `harness/run.py` append one JSON line per run with these fields:
  - `ts`, `git_sha`, `git_dirty`, `branch`
  - `approach`/config dict, `model`, `prompt_hash`
  - `split`, `score`, `n`, per-label confusion counts, `cost_usd`, `cache_hits`, `wall_s`

  Then `RUNS.md` can be generated from it, or kept by hand for official scores and ranks.
- **Refuse dirty runs.** Have the harness refuse to log `split=val` runs when the tree is dirty, or log the `git diff` hash too. This ties every score to reproducible code. No tool does this better than 10 lines of Python.
- **A git hook is optional.** A `post-commit` hook is not needed. Logging from the harness at run time is more reliable than hooks, which fire on commit and not on measurement.
- **MLflow trade-off.** Use MLflow only if a UI for comparing dozens of runs side by side becomes worth it. `pip install mlflow` then `mlflow ui` against a local `./mlruns` is minutes of setup. To my knowledge MLflow auto-tags `mlflow.source.git.commit` when run from a git repo, but I did not re-verify this for MLflow 3.18, so it is a gap.
- **DVC experiments.** `dvc exp run` / `dvc exp show` stores every experiment as a hidden git ref with params and metrics. That is the most git-native option, but it needs `dvc.yaml`, `params.yaml` and a pipeline stage. That is roughly 30 to 60 minutes of setup that a 40-hour solo event does not repay.

### Gaps
- I did not fetch the MLflow or DVC docs, so the exact current behaviour of MLflow git autologging and the `dvc exp` commands is from prior knowledge and not re-verified.
- I found no source benchmarking tracker setup time. The minute estimates above are my judgement.

## 2. Parallel experiments and approach sweeps: Optuna, Ray Tune, Hydra multirun

### Takeaway
**Optuna** is the right size: a pip install, an in-memory or SQLite study, `n_jobs` for threads, and pruning. It also works for discrete choices such as "which prompt variant / which rule threshold / which model". Ray Tune is overkill for one laptop. Hydra multirun is useful only if configs are already Hydra. For LLM-backed predictors the bottleneck is API rate limits and cost, not CPU. So a `concurrent.futures.ThreadPoolExecutor` over cases plus a disk cache does most of the "parallel" work.

### Cited Findings
- **Optuna:** [optuna/optuna](https://github.com/optuna/optuna), ~15.1k stars, last push 2026-11-18, release 5.1.0 on 2026-11-16, MIT ([repo](https://github.com/optuna/optuna), [PyPI](https://pypi.org/pypi/optuna/json)).
- **Ray (includes Ray Tune):** [ray-project/ray](https://github.com/ray-project/ray), ~44.4k stars, last push 2026-11-22, release 2.60.0 on 2026-11-04, Apache-2.0. The repo describes it as "an AI compute engine… core distributed runtime" ([repo](https://github.com/ray-project/ray)).
- **Hydra (hydra-core):** release 1.3.8 on 2026-10-25, MIT ([PyPI](https://pypi.org/pypi/hydra-core/json)). The 1.3.x line has been the version for years.

### Inferences
- **Optuna risks overfitting val.** The CLAUDE.md rule "never tune on val by reading cases" also applies to automated sweeps. An Optuna study maximizing val score over many trials overfits val. Sweep on train (or train-CV) and confirm the winner once on val.
- **Keep sweep spaces small.** In practice that means 5 to 20 trials over thresholds, rule orders, model choice and few-shot count. Use `optuna.create_study(storage="sqlite:///optuna.db")` so runs survive a container restart. CLAUDE.md lessons learned note that container reclaim has killed jobs twice.
- **Ray Tune and Hydra.** Ray Tune adds a cluster runtime with no benefit on one machine. Hydra adds config-composition overhead; a plain dict plus argparse is enough.

### Gaps
- No star count was retrieved for facebookresearch/hydra; it was missing from the search API response.
- Ray Tune-specific docs were not fetched.

## 3. LLM structured output and validation: instructor, Pydantic AI, outlines, BAML, Anthropic SDK

### Takeaway
If the solution calls Claude, use the **native Anthropic SDK structured outputs**: `output_config.format` with a JSON schema, or `client.messages.parse()` with a Pydantic model. These are constrained server-side, so they do not need a wrapper library. Use `strict: true` tools if tool use is wanted. Keep a Pydantic `Literal[...]` validation and a rule fallback anyway. **instructor** is the best thin cross-provider wrapper (retries on validation failure). **Pydantic AI** is a full agent framework, which is more than needed. **outlines** targets local or open models through constrained decoding; it is irrelevant without a local model. **BAML** is a separate DSL with a code-gen step, so it costs setup time.

### Cited Findings

| Tool | GitHub | Stars | Last push / release | Licence |
|---|---|---|---|---|
| instructor | [567-labs/instructor](https://github.com/567-labs/instructor) | ~14.1k | 2026-11-19 / 1.17.0 (2026-09-09) | MIT |
| Pydantic AI | [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai) | ~21.3k | 2026-11-22 / 2.71.0 (2026-11-19) | MIT |
| outlines | [dottxt-ai/outlines](https://github.com/dottxt-ai/outlines) | ~16.0k | 2026-09-21 / 1.3.3 (2026-08-06) | Apache-2.0 |
| BAML | [BoundaryML/baml](https://github.com/BoundaryML/baml) | ~9.5k | 2026-11-21 / baml-py 0.226.3 (2026-10-28) | Apache-2.0 |
| Anthropic Python SDK | [anthropics/anthropic-sdk-python](https://github.com/anthropics/anthropic-sdk-python) | ~4.1k | 2026-11-20 / 2.12.0 (2026-11-20) | Apache-2.0 |
| OpenAI Python SDK | [openai/openai-python](https://github.com/openai/openai-python) | ~32.2k | 2026-11-20 | Apache-2.0 |

These rows come from the GitHub search API and PyPI.

The facts below come from Anthropic's Claude API reference as bundled in Claude Code, cached 2026-11-03; the live doc is [Structured Outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md).
- **Structured output format.** Structured outputs constrain the response via `output_config: {format: {...}}`. The old `output_format` parameter is deprecated, and `client.messages.parse()` "validates responses against your schema automatically".
- **Strict tool use.** Set `strict: true` on the tool definition, with `additionalProperties: false` and `required`. It "guarantees `tool_use.input` validates exactly".
- **Forced tool choice is gone on newest models.** On Claude Opus 5.5, Sonnet 5.5, Fable 5.1/5.2 and Mythos 5.1/5.2, forced `tool_choice` `any`/`tool` returns a 400. Use `auto` with `strict: true`, or structured outputs.
- **No assistant prefill.** Prefill (the old "start the reply with `{`" trick) returns a 400 on Opus 4.6+ / Sonnet 4.6+ / all 5.x models. Use structured outputs instead.
- **Citations conflict.** Citations are incompatible with `output_config.format` (400).

### Inferences
- **Pattern for a classification track:**
  1. Define a Pydantic model `Pred(label: Literal[...allowed labels...], confidence: float)`.
  2. Call `client.messages.parse(... output_format=Pred)` or `output_config.format`.
  3. On any exception or refusal (`stop_reason == "refusal"`), fall back to rules or the majority label.

  This satisfies CLAUDE.md rules 9 and "structured output" with zero extra dependencies.
- **Keep validating in code.** Schema-constrained decoding guarantees valid JSON, not a correct label distribution.
- **When instructor is worth it.** Add it only if switching between providers (OpenAI/Gemini/Claude) is planned, because it gives one interface and auto-retries with the validation error fed back.

### Gaps
- I did not fetch the instructor, BAML or Pydantic AI docs, so the feature descriptions above (retries, DSL/codegen, agent framework) come from repo descriptions and prior knowledge, not re-verified this session.
- I did not verify which exact older Claude models lack structured-output support.

## 4. LLM caching and determinism: diskcache, joblib.Memory, LiteLLM cache, GPTCache, Anthropic prompt caching

### Takeaway
**Critical finding for CLAUDE.md rule 8 ("temperature 0"):** on the current Claude API, sampling parameters are gone.
- **Every model, new API version:** with the `2026-10-21` API version, any Messages request that sends `temperature`, `top_p` or `top_k` returns a 400 on every model, even at default values.
- **Newest models, any version:** Claude Opus 5.5, Opus 5, Opus 4.7/4.8 and Sonnet 5 list sampling params as "Removed - 400".

So determinism must come from four things:
1. a **pinned model ID**
2. a **disk cache keyed on (model, system, prompt, schema, effort)**
3. structured output with a small label set
4. optionally majority vote over a few samples, cached

Do not rely on temperature 0.

For the cache itself, `diskcache` or a 15-line SQLite/JSON-file cache is enough. Anthropic **prompt caching** is a cost and latency optimisation (shared prefix such as few-shot examples), not a determinism tool.

### Cited Findings
- **Sampling parameters removed.** "On `2026-10-21`, a Messages request that sends `temperature`, `top_p` or `top_k` returns a 400 error on every model - even at its default value." The per-model table lists sampling params as "Removed - 400" for Opus 5.5 / 5 / 4.8 / 4.7, Sonnet 5 and Fable models. Sonnet 5.5 and Haiku 5.5 reject non-default values. Source: Claude API reference bundled with Claude Code; live doc at [API versions](https://platform.claude.com/docs/en/api/versioning.md).
- **SDK drops them too.** Python SDK 1.x+ no longer accepts `temperature`/`top_p`/`top_k` as fields (same source).
- **Prompt caching minimum prefix.** The cacheable minimum is **512 tokens** on Opus 5.5 / Opus 5 / Sonnet 5.5 / Haiku 5.5 / Fable. It is 1024 on Opus 4.8 / Sonnet 5 and 4096 on Opus 4.6 / Haiku 4.5. Shorter prefixes silently do not cache ([Prompt caching docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md), via the bundled reference).
- **Prompt caching TTL.** Default 5 minutes, optional `ttl: "1h"` (same source).
- **Prompt caching price.** Writes cost 1.25x base input for the 5-minute TTL and 2x for 1 hour. Reads cost about 0.1x base, or 0.05x on Opus 5.5 / Sonnet 5.5 ($0.20 and $0.10 per MTok). Top-level `cache_control: {"type": "ephemeral"}` auto-caches. Verify hits via `usage.cache_read_input_tokens` (same source).
- **Batch API.** The Batches API processes requests asynchronously at **50% of standard prices**. Results arrive in any order, so key them by `custom_id` ([Batch processing docs](https://platform.claude.com/docs/en/build-with-claude/batch-processing.md), via the bundled reference).
- **Current prices per MTok (input/output), cached 2026-11-03** ([Pricing](https://platform.claude.com/docs/en/about-claude/pricing.md)):
  - Haiku 5.5: $0.10 / $0.50 (prompts up to 100K)
  - Sonnet 5.5: $2 / $10
  - Opus 5.5: $4 / $20
  - Opus 5.5's default effort is `medium`; set it explicitly.
- **diskcache:** [grantjenks/python-diskcache](https://github.com/grantjenks/python-diskcache), ~2.9k stars. **Last push 2024-08-10; last release 5.6.3 on 2023-08-31**, licence Apache-2.0 per PyPI. It is unmaintained but stable and feature-complete ([repo](https://github.com/grantjenks/python-diskcache), [PyPI](https://pypi.org/pypi/diskcache/json)).
- **joblib (joblib.Memory):** [joblib/joblib](https://github.com/joblib/joblib), ~4.4k stars, push 2026-11-17, release 1.6.0 on 2026-08-31, BSD-3-Clause ([repo](https://github.com/joblib/joblib)).
- **LiteLLM:** [BerriAI/litellm](https://github.com/BerriAI/litellm), ~63.7k stars, push 2026-11-22, release 1.110.2 on 2026-11-20. Licence shows as NOASSERTION on GitHub (mixed licence). It describes itself as an "AI Gateway… Call 100+ LLM APIs" ([repo](https://github.com/BerriAI/litellm)).
- **GPTCache:** [zilliztech/GPTCache](https://github.com/zilliztech/GPTCache), ~8.2k stars, push 2026-09-22, but **last PyPI release 0.1.44 on 2024-08-01**, MIT. It is a semantic (embedding-similarity) cache ([repo](https://github.com/zilliztech/GPTCache), [PyPI](https://pypi.org/pypi/gptcache/json)).

### Inferences
- **Use an exact-match disk cache.** Key it as `sha256(json.dumps({model, system, messages, output_schema, effort}, sort_keys=True))` and store it in `.cache/llm.sqlite` (or diskcache).
  - `sort_keys=True` also matters for Anthropic prompt caching, because unsorted JSON is a documented silent invalidator.
  - joblib.Memory works but hashes Python args, which is fine for pure functions and clumsier for API clients.
- **Avoid semantic caches (GPTCache, LiteLLM semantic).** In a scored competition, returning a near-match's cached answer for a different input silently corrupts predictions.
- **Model choice is a measured decision.** At $0.10/MTok input, Haiku 5.5 makes running every val case through an LLM almost free. Compare Haiku 5.5, Sonnet 5.5 and Opus 5.5 at low effort on val before picking a default.
- **Batch API fits full-split runs.** It halves the cost of a full train or val pass when a result can wait (asynchronous). For quick iteration loops, synchronous calls with a thread pool and the disk cache are better.

### Gaps
- I did not verify LiteLLM's current cache backends and licence split in detail.
- I did not check whether Anthropic outputs are bit-identical across repeated identical requests now that temperature is gone. Assume they are **not**, and cache.

## 5. LLM eval frameworks: promptfoo, inspect_ai, DeepEval, OpenAI evals, Braintrust autoevals; LLM-as-judge pitfalls

### Takeaway
When the scorer is a hidden exact-match or accuracy metric, the eval framework is the competition's own metric reimplemented in `harness/run.py`. No framework is needed, and none beats 50 lines of Python that print accuracy, a confusion matrix and misses. If a tool is wanted:
- **inspect_ai (UK AISI)** is the cleanest Python-native option (dataset, solver, scorer, logs, viewer).
- **promptfoo** (YAML + CLI, Node) is the fastest for side-by-side comparison of prompts and models.
- DeepEval leans on LLM-judge metrics that do not match an accuracy leaderboard.
- OpenAI evals is effectively dormant.

Use LLM-as-judge only for open-ended outputs, and check it against labelled cases first, because judges have documented position and verbosity biases.

### Cited Findings

| Tool | GitHub | Stars | Last push / release | Licence |
|---|---|---|---|---|
| promptfoo | [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | ~27.5k | 2026-11-22 | MIT |
| DeepEval | [confident-ai/deepeval](https://github.com/confident-ai/deepeval) | ~19.6k | 2026-11-22 / 4.3.4 (2026-11-11) | Apache-2.0 |
| OpenAI evals | [openai/evals](https://github.com/openai/evals) | ~19.8k | **2026-04-14 / PyPI 3.0.1.post1 (2024-05-01)** | NOASSERTION (custom) |
| inspect_ai | [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai) | ~3.3k | 2026-11-22 / 0.3.291 (2026-11-17) | MIT |
| Braintrust autoevals | [braintrustdata/autoevals](https://github.com/braintrustdata/autoevals) | ~1.1k | 2026-11-19 / 0.5.0 (2026-11-19) | MIT |

These rows come from the GitHub search API and PyPI.

- **promptfoo scope.** It describes itself as "Test your prompts, agents, and RAGs. Red teaming/pentesting…" ([repo](https://github.com/promptfoo/promptfoo)).
- **autoevals scope.** It evaluates outputs "using best practices" (a library of heuristic and LLM scorers) ([repo](https://github.com/braintrustdata/autoevals)).
- **Position bias.** The best-documented judge bias varies strongly by judge model and task, and consistency drops when the two answers are close in quality ([Shi et al., "Judging the Judges"](https://arxiv.org/pdf/2406.07791v3)).
- **Verbosity bias.** In MT-Bench / Chatbot Arena, all tested LLM judges showed verbosity bias. Self-enhancement could not be confirmed with the data available ([Zheng et al. 2023](https://arxiv.org/pdf/2306.05685)).
- **Bias taxonomy.** The CALM framework defines 12 judge-bias types, quantified by perturbation ([Justice or Prejudice?](https://arxiv.org/html/2410.02736v2)). A dedicated study covers self-preference ([arXiv 2410.21819](https://arxiv.org/pdf/2410.21819)). A 2026 paper compares nine debiasing strategies across five judges ([arXiv 2604.23178](https://arxiv.org/pdf/2604.23178)).

### Inferences
- **Judge-free harness.** For an accuracy leaderboard, the harness must be deterministic and judge-free:
  - `score(preds, labels)` mirroring the official metric exactly (macro vs micro, case-folding, tie rules)
  - per-label recall
  - a misses dump grouped by (true, pred)

  This is the Red Queen lesson (deterministic checks beat a rubber-stamping referee).
- **If a judge is unavoidable:**
  - randomize or swap answer order
  - use a different model family from the generator
  - calibrate on 20 to 30 human-labelled cases, and only trust it where it agrees above ~90%
- **promptfoo for model comparison.** It is worth 15 minutes if comparing 3 to 4 prompt or model variants side by side in a matrix. Otherwise skip it.

### Gaps
- I did not fetch the inspect_ai or promptfoo docs this session, so their setup times are estimates.
- The OpenAI evals "dormant" status rests on its last PyPI release (May 2024) and an April 2026 last push. I did not check for an official deprecation notice.

## 6. Prompt and program optimization: DSPy optimizers (incl. GEPA), TextGrad. Worth it in 40 hours?

### Takeaway
**Maybe, late and bounded.** DSPy with the **GEPA** optimizer is the one worth considering. It reports gains with only 100 to 500 metric calls and works from a handful of examples. Its reflection reads failure traces, much like the error-analysis loop done by hand. Use it only after a hand-built pipeline and harness exist, with a hard `max_metric_calls` cap, optimizing on **train** and confirming on val once. TextGrad is less maintained (no release since March 2025) and not worth the time. The manual loop in CLAUDE.md (group misses, fix the biggest group) gets most of the value with no new framework to learn.

### Cited Findings
- **DSPy:** [stanfordnlp/dspy](https://github.com/stanfordnlp/dspy), ~39.2k stars, push 2026-11-21, release 3.5.0 on 2026-11-10, MIT ([repo](https://github.com/stanfordnlp/dspy), [PyPI](https://pypi.org/pypi/dspy/json)).
- **GEPA:** [gepa-ai/gepa](https://github.com/gepa-ai/gepa), ~7.5k stars, push 2026-11-21, PyPI 0.1.4 (2026-07-15), MIT ([repo](https://github.com/gepa-ai/gepa)).
- **GEPA loop:** pick a candidate from the Pareto front, run it on a minibatch capturing traces, have an LLM reflect and diagnose failures, mutate, then accept if it improves ([GEPA README](https://github.com/gepa-ai/gepa)).
- **GEPA usage:** available as `dspy.GEPA(metric=..., max_metric_calls=..., reflection_lm=...)`, run via `optimizer.compile(student, trainset, valset)`. It also offers `optimize_anything` for any text artifact ([GEPA README](https://github.com/gepa-ai/gepa)).
- **GEPA's own claimed results** (self-reported, not independently verified):
  - "100–500 evaluations vs. 5,000–25,000+ for GRPO"
  - "works with as few as 3 examples"
  - AIME 2025 with GPT-4.1 Mini: 46.6% to 56.6%
  - MATH via the DSPy full-program adapter: 67% to 93%

  Source: [GEPA README](https://github.com/gepa-ai/gepa).
- **TextGrad:** [zou-group/textgrad](https://github.com/zou-group/textgrad), ~3.8k stars, **last push 2025-07-25, last release 0.1.8 on 2025-03-26**, MIT. Low activity ([repo](https://github.com/zou-group/textgrad), [PyPI](https://pypi.org/pypi/textgrad/json)).

### Inferences
- **Cost estimate.** 300 metric calls × N train cases is real money and time. On Haiku 5.5 it is cheap. On Opus it may cost tens of dollars and hours, so run it overnight on Saturday at most.
- **Overfitting risk.** GEPA's Pareto search over a small val set will overfit it. Give GEPA a train/dev split carved from train, and keep the CLAUDE.md val split untouched for the final keep-or-revert decision.

### Gaps
- I found no independent head-to-head of GEPA vs MIPROv2 vs hand-tuning on small classification tasks. The GEPA README gives no MIPROv2 comparison.

## 7. Agentic search and optimization loops: OpenEvolve / AlphaEvolve-style, ShinkaEvolve, AIDE, AI Scientist, MLE-bench agents, karpathy/autoresearch

### Takeaway
These systems automate "edit code, run evaluator, keep if better", using LLM mutations over a population (OpenEvolve, ShinkaEvolve) or a tree (AIDE). They are effective when a **cheap, fast, trustworthy scalar evaluator** exists. They are practical for a solo competitor only on a narrow sub-problem, for example evolving one `rules.py` or one prompt file against train accuracy for a few hours unattended. Even then, held-out val must be the gate, because these loops overfit whatever they are scored on. AI Scientist-style systems aim at papers, not leaderboards, so skip them. The most transferable idea is the **karpathy/autoresearch** pattern:
- one editable file
- a fixed evaluation budget per experiment
- one scalar metric
- a human-written `program.md` steering the agent

A Claude Code session following CLAUDE.md is already this loop.

### Cited Findings

| Tool | GitHub | Stars | Last push / release | Licence | Status |
|---|---|---|---|---|---|
| OpenEvolve | [algorithmicsuperintelligence/openevolve](https://github.com/algorithmicsuperintelligence/openevolve) (formerly codelion/openevolve) | ~7.8k | 2026-11-21 / 0.4.1 (2026-11-02) | Apache-2.0 | Active |
| ShinkaEvolve (Sakana) | [SakanaAI/ShinkaEvolve](https://github.com/SakanaAI/ShinkaEvolve) | ~1.5k | 2026-11-20 / shinka-evolve 0.0.8 (2026-11-13) | Apache-2.0 | Active |
| AIDE ML (Weco) | [WecoAI/aideml](https://github.com/WecoAI/aideml) | ~1.6k | 2026-11-21 / 0.2.2 (2025-11-05) | MIT | Active repo, last release a year old |
| AI Scientist v1 / v2 (Sakana) | [SakanaAI/AI-Scientist](https://github.com/SakanaAI/AI-Scientist), [AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | ~15.0k / ~7.5k | both 2025-12-19 | custom (NOASSERTION) | Slowing |
| MLE-bench | [openai/mle-bench](https://github.com/openai/mle-bench) | ~1.8k | 2026-04-24 | NOASSERTION | Leaderboard paused |
| karpathy/autoresearch | [karpathy/autoresearch](https://github.com/karpathy/autoresearch) | ~100k | 2026-03-26 | none listed | Reference pattern |
| AlphaEvolve problems (DeepMind) | [google-deepmind/alphaevolve_repository_of_problems](https://github.com/google-deepmind/alphaevolve_repository_of_problems) | ~240 | 2026-07-11 | Apache-2.0 | Problems only; AlphaEvolve itself is closed |

These rows come from the GitHub search API and PyPI.

- **OpenEvolve and ShinkaEvolve.** OpenEvolve is a community open-source reimplementation of DeepMind's AlphaEvolve built on MAP-Elites plus LLM mutation ([HF blog](https://huggingface.co/blog/codelion/openevolve)). ShinkaEvolve is Sakana's Apache-2.0 framework, positioned as a sample-efficient alternative ([arXiv 2509.19349](https://arxiv.org/html/2509.19349v1)).
- **CodeEvolve.** Its authors (EMNLP 2026 Findings) report matching or beating reported AlphaEvolve results on 5 of 9 problems. Under matched conditions they report beating OpenEvolve and ShinkaEvolve on 6 of 9. This is self-reported ([arXiv 2510.14150](https://arxiv.org/html/2510.14150v3), [ACL Anthology](https://aclanthology.org/2026.findings-emnlp.1345/)).
- **SkyDiscover.** Berkeley's SkyDiscover claims ~34% median improvement over OpenEvolve, GEPA and ShinkaEvolve on 172 Frontier-CS problems. Also self-reported ([SkyDiscover](https://skydiscover-ai.github.io/blog.html)).
- **No independent comparison.** I found no independent shared-conditions comparison among these frameworks.
- **AIDE.** It is a "tree‑search agent that autonomously drafts, debugs and benchmarks code". The CLI is `aide data_dir=… goal="…" eval="…"`. Defaults are 20 steps and 5 drafts. It supports OpenAI, Anthropic, Gemini, OpenRouter and OpenAI-compatible local models. It outputs `best_solution.py` and a tree plot ([aideml README](https://github.com/WecoAI/aideml)).
- **AIDE's claimed MLE-bench edge.** The README claims AIDE's tree search won "4× more medals" than the best linear agent on MLE-bench ([aideml README](https://github.com/WecoAI/aideml)).
- **AIDE's original MLE-bench numbers.** The best setup (o1-preview + AIDE) reached at least a Kaggle bronze in 16.9% of competitions ([MLE-bench paper](https://arxiv.org/pdf/2410.07095)). In the README, the original AIDE rows score 8.63 ± 0.54 (gpt-4o) and 7.56 ± 1.60 (Claude 3.5 Sonnet) on the All split ([mle-bench repo](https://github.com/openai/mle-bench)).
- **MLE-bench leaderboard status.** It paused new submissions on 2026-04-24 to develop a fairer review process. Some higher 2026 entries (e.g., 77.78) are flagged as not comparable because they used test-set feedback ([mle-bench repo](https://github.com/openai/mle-bench)).
- **Later AIDE-based agent.** Meta's AIRA work reports an improved AIDE-based agent raising medal rate from 39.6% to 47.7% on MLE-bench Lite, a different subset ([arXiv 2507.02554](https://arxiv.org/html/2507.02554v2)).
- **autoresearch loop.** The agent "modifies the code, trains for 5 minutes, checks if the result improved, keeps or discards, and repeats". It uses `prepare.py` (fixed), `train.py` ("the single file the agent edits") and `program.md` (human-edited instructions), giving "approx 12 experiments/hour" ([autoresearch README](https://github.com/karpathy/autoresearch)).

### Inferences
- **The MLE-bench caveat matters here.** The paused leaderboard and the test-set-feedback flag show that score-maximizing agents exploit any leakage from the evaluator. Applied to this competition: never let an automated loop see val or official-leaderboard feedback as its fitness signal. Fitness is train (or train-CV); val is the gate; the official leaderboard is checked sparingly.
- **Practical recipe for a solo competitor:** run OpenEvolve (pip `openevolve`) or ShinkaEvolve on a single `solution/rules.py` with an evaluator that returns train accuracy. Cap it at roughly 50 to 200 iterations on a cheap model, unattended Saturday night under a `run_in_background` watcher. Accept its best program only if val improves.
  - Expected setup: 1 to 2 hours, including writing the evaluator wrapper.
  - Worth it only if the track's core is a code or heuristic artifact with a fast evaluator (seconds per eval), not an LLM pipeline where each eval costs minutes and dollars.
- **AIDE** fits tabular or Kaggle-style tracks (it writes a full ML script). Given Yorg's lack of ML-training experience, an AIDE run can produce a reasonable gradient-boosting baseline quickly. Read and understand its `best_solution.py` before submitting.
- **AI Scientist v1/v2** target paper writing and are irrelevant here.

### Gaps
- I did not verify current OpenEvolve and ShinkaEvolve setup steps, cost per run, or whether they support Anthropic models natively. They are likely accessible via LiteLLM or OpenAI-compatible endpoints, but this is unconfirmed.
- I found no published case of these frameworks being used in a short hackathon.
- The Weco platform's paid status was not determined.
- The ~100k star count for karpathy/autoresearch is as returned by the GitHub API. It is unusually high but the source is direct.
