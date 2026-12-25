# Agent evaluation frameworks and tooling: design lessons for a small custom harness

Checked 2026-12-23. "Verified" means I read the primary page in this session. "Unverified (search snippet)" means the claim comes from a search result summary and the primary page was not opened. Versions seen: Inspect AI v0.3.298 (16 Dec 2026), ATIF v1.8 with v2.0 launched 18 Dec 2026, Claude Code plugin evals require v2.1.269+.

## Inspect AI (UK AI Security Institute and Meridian Labs)

### Takeaway
Inspect's core is four small nouns (Task = Dataset + Solver + Scorer) plus a very complete run-time layer: per-sample limits including dollars, errors kept separate from failures, resumable eval sets keyed by a log directory, and one self-contained log file per run that a static viewer can read. The parts worth copying are the run-time rules and the log record, not the plugin surface.

### Cited Findings

**Core model**
- "An Inspect evaluation is a Task that brings together three things": a dataset of samples (input and target), a solver (from a single `generate()` call to a full multi-turn agent) and a scorer. Inspect is "developed by the UK AI Security Institute and Meridian Labs" and ships "over 200 pre-built evaluations". — [Inspect home](https://inspect.aisi.org.uk/)
- Latest release at time of checking is v0.3.298, dated 16 December 2026. Recent releases added tamper-evident logs (v0.3.296), cost-limit hardening (v0.3.295 and v0.3.296), shard merging (v0.3.291 and v0.3.292), and checkpoint retention (v0.3.297). — [inspect_ai releases](https://github.com/UKGovernmentBEIS/inspect_ai/releases)
- The docs nav lists, beyond the basics: Caching, Compaction, Fallbacks, Batch Mode, Scoring Policy, Checkpointing, Intervention, Agent Bridge, Human Agent, Tool Approval, Tool Result Review, Sentinels, Eval Sets, Sharding, Early Stopping, Tamper-Evident Logs, Dataframes, Scanners, Task Views. — [Inspect home](https://inspect.aisi.org.uk/)

**Agents and the agent bridge**
- Inspect supports "the ability to run arbitrary external agents like Claude Code, Codex CLI, and Gemini CLI". — [Inspect home](https://inspect.aisi.org.uk/)
- The bridge routes a third-party agent's "native model calling functions ... through the current Inspect model provider". `agent_bridge()` runs the agent in-process; `sandbox_agent_bridge()` runs "a proxy server inside the sandbox container" on localhost port 13131 and the agent is pointed at it with `OPENAI_BASE_URL`, `ANTHROPIC_BASE_URL` or `GOOGLE_GEMINI_BASE_URL`. — [Agent Bridge](https://inspect.aisi.org.uk/agent-bridge.html)
- "All model calls are captured and produce the same transcript output as when using conventional agents." Tools the agent runs itself "appear only in the model calls, as reported by the agent". The model event's `requested_model` field records the name the agent sent. — [Agent Bridge](https://inspect.aisi.org.uk/agent-bridge.html)

**Sandboxing**
- Sandbox types: `docker` and `local` built in; `k8s`, `daytona`, `modal`, `proxmox`, `vagrant`, `openshell` via packages. `local` has no isolation. — [Sandboxing](https://inspect.aisi.org.uk/sandboxing.html.md)
- "Model tool calls are executed within the main process running the evaluation task"; only work sent through `sandbox()` runs in the container. Each sample gets its own sandbox instance. — [Sandboxing](https://inspect.aisi.org.uk/sandboxing.html.md)
- Per-sample world setup is declarative: `files` (copied into the sandbox) and `setup` (a bash script run after files are copied). The generated compose file defaults to `network_mode: none`. — [Sandboxing](https://inspect.aisi.org.uk/sandboxing.html.md)
- Timeouts are classified so a scorer can tell an agent overrun from broken infrastructure: `SandboxTimeoutError.reason` is `"command"`, `"no_response"` or `"unknown"`. The documented scorer pattern re-raises on `"no_response"`/`"unknown"` and records a failed result otherwise. — [Sandboxing](https://inspect.aisi.org.uk/sandboxing.html.md)
- Non-idempotent commands should set `timeout_retry=False` "to avoid repeating its side effects". — [Sandboxing](https://inspect.aisi.org.uk/sandboxing.html.md)

**Tool approval**
- Approval policies are a list of approvers with a `tools` glob and optional `arguments` match. Decisions are approve, modify, reject, escalate, terminate. Approval events are logged, except that "Automatic approvals by the `auto` approver are not shown at all." — [Tool Approval](https://inspect.aisi.org.uk/approval.html.md)
- Approvers may make their own model calls, which "do not count towards any token, turn or cost limit". — [Tool Approval](https://inspect.aisi.org.uk/approval.html.md)

**Limits and cost**
- Sample limits: `time_limit`, `working_limit` (excludes waits such as rate-limit backoff), `message_limit`, `token_limit`, `cost_limit`, `turn_limit`. When one is exceeded Inspect exits the sample early rather than raising. — [Setting Limits](https://inspect.aisi.org.uk/setting-limits.html.md)
- Samples that hit a limit are still scored, "albeit nearly always as 'incorrect'", using whatever output is in the state. — [Setting Limits](https://inspect.aisi.org.uk/setting-limits.html.md)
- Cost needs prices you supply (`set_model_cost()` or `--model-cost-config`), in dollars per million tokens for `input`, `output`, `input_cache_write`, `input_cache_read`. A task model with no cost data fails the eval before any sample runs; a call that reports no usage fails the sample. It is not a hard cap: in-flight calls can exceed it. — [Setting Limits](https://inspect.aisi.org.uk/setting-limits.html.md)
- Cost limits exclude sentinel, approver and reviewer spend (v0.3.291). — [inspect_ai releases](https://github.com/UKGovernmentBEIS/inspect_ai/releases)
- Usage is reported in four parts with provider caching, for example "13,684 tokens [I: 22, CW: 1,711, CR: 11,442, O: 509]". — [Caching](https://inspect.aisi.org.uk/caching.html)

**Errors vs failures**
- `fail_on_error` defaults to `True`; it also accepts `False`, a proportion (`0.1`) or a count (`5`). Errored samples are not scored by default. — [Handling Errors](https://inspect.aisi.org.uk/handling-errors.html.md)
- `retry_on_error` retries an errored sample; triggering errors are kept in the sample's `error_retries` field. The docs warn that retries can shift the distribution of results because error-triggering inputs get re-run more often. — [Handling Errors](https://inspect.aisi.org.uk/handling-errors.html.md)
- `score_on_error` scores errored samples from the partial state after retries are exhausted. Samples that fail during input or sandbox setup are never scored and are omitted from metrics. — [Handling Errors](https://inspect.aisi.org.uk/handling-errors.html.md)
- A crash leaves the log at status `"started"`; a sample buffer database kept for 3 days lets `inspect log recover` rebuild it. — [Handling Errors](https://inspect.aisi.org.uk/handling-errors.html.md)

**Eval sets and retries**
- The log directory is "the scope in which an eval set's completed work is tracked". Re-running the same command schedules only work not yet completed; re-running a finished directory is a no-op; adding a model or more epochs and re-running schedules only the additions. — [Eval Sets](https://inspect.aisi.org.uk/eval-sets.html)
- On retry Inspect "will attempt to re-use completed samples from the original task", which requires stable sample ids. — [Eval Sets](https://inspect.aisi.org.uk/eval-sets.html)
- `--retry-attempts` defaults to 10. Task identity for pairing with logs comes from the `@task` function and its captured arguments, which should be plain Python types. — [Eval Sets](https://inspect.aisi.org.uk/eval-sets.html)

**Scorers, metrics, epochs**
- Built-in scorers: `includes()`, `match()`, `pattern()`, `answer()`, `exact()`, `f1()`, `choice()`, `math()`, `model_graded_qa()`, `model_graded_fact()`, perplexity scorers. Most report `accuracy` and `stderr`. Scoring can be deferred and logs re-scored with `inspect score`. — [Scorers](https://inspect.aisi.org.uk/scorers.html)
- Model grading: the default pattern "matches the last `GRADE: X` in the grader's output". A list of grader models votes, and a grade wins only when "more than half of the panel returns it"; otherwise the sample is unscored. `ModelRole("grader", required=True)` stops silent fallback to the model being evaluated. — [Model Grading](https://inspect.aisi.org.uk/model-graded.html.md)
- Metrics: `accuracy()`, `mean()`, `var()`, `std()`, `stderr()`, `bootstrap_stderr()`. `stderr(cluster="category")` gives clustered standard errors; `grouped()` computes a metric per metadata group plus `"all"`. — [Scoring Metrics](https://inspect.aisi.org.uk/metrics.html.md)
- Epoch reducers: `mean` (default), `median`, `mode`, `max`, `pass_at_{k}` (probability of at least one correct in k), `at_least_{k}` (1 if at least k correct). A list of reducers computes metrics for each. — [Scoring Metrics](https://inspect.aisi.org.uk/metrics.html.md)
- Early stopping lets a task skip a sample's remaining epochs once results are consistent; skipped samples are recorded in an `EarlyStoppingSummary`. — [Early Stopping](https://inspect.aisi.org.uk/early-stopping.html.md)

**Caching**
- Model output cache key: model name and base URL, constructor arguments, message history, epoch number, generate config, active `tools` and `tool_choice`. Caching is per epoch by default, so repeated epochs still sample fresh. Default expiry is 1 week. Entries are `<key>.jsonl` files in a per-model directory. — [Caching](https://inspect.aisi.org.uk/caching.html)
- The docs recommend pinning a versioned model name because aliases can resolve to different versions over time. — [Caching](https://inspect.aisi.org.uk/caching.html)

**Logs and viewer**
- `.eval` is a binary format "optimised for size and speed"; since v0.3.206 repeated messages are deduplicated and zstd-compressed, with about 10:1 gains cited for agentic benchmarks. — [Log Files](https://inspect.aisi.org.uk/eval-logs.html)
- `EvalLog` fields: `version`, `status` (`"started"`, `"success"`, `"cancelled"`, `"error"`), `eval`, `plan`, `results`, `stats`, `error`, `samples`, `reductions`, `tags`, `metadata`, `log_updates`. Samples carry `input`, `output`, `target`, `scores`, `messages`, `events`, `error`, `id`, `epoch`; each score has `value`, `answer`, `explanation`, `reason`, `metadata`, `history`. — [Log Files](https://inspect.aisi.org.uk/eval-logs.html)
- `read_eval_log_sample_summaries` is "orders of magnitude" faster than reading full samples. Raw API requests are logged for the first few calls per model plus all errors. — [Log Files](https://inspect.aisi.org.uk/eval-logs.html)
- Viewer: filter by score, sort by score or by sample "so you see all of the results for a given sample across all epochs presented together"; an Answer column shows the extracted answer; per-sample Messages, Scoring and Metadata tabs; live view; the Info panel shows "dataset, solver, and scorer details, git revision, and model token usage". — [Log Viewer](https://inspect.aisi.org.uk/log-viewer.html)
- `inspect view bundle` produces "a self contained directory with the log viewer and a set of logs" for any static host that supports range requests. The viewer has no built-in run comparison; the docs point to the log API "to compare across runs". — [Log Viewer](https://inspect.aisi.org.uk/log-viewer.html)

**Inspect Scout**
- Scout is "a tool for in-depth analysis of AI agent transcripts". A scanner is a "Function that takes an input from a Transcript and returns a Result". It reads Inspect logs, Arize Phoenix, LangSmith, Logfire, MLflow, W&B Weave, Claude Code, Codex CLI and Harbor transcripts. `llm_scanner()` and `grep_scanner()` ship built in; results are parquet files under `./scans`; validation sets are labeled transcripts "compared against scan results". — [Inspect Scout](https://meridianlabs-ai.github.io/inspect_scout/)

**Adoption by labs**
- METR's Hawk platform (post dated 17 Dec 2026) is built on Inspect, runs `eval_set()` in a runner pod, uses Scout for scans, and is used by the EU AI Office, Trajectory Labs, SaferAI and SecureBio. METR left Vivaria because its architecture was "not well suited to our growing need to run agentic evaluations". — [METR Hawk](https://metr.org/blog/2026-12-17-hawk/)
- Hawk routes model calls through a gateway so the platform records them directly; self-reported task telemetry is merged in but treated as less trusted. — [METR Hawk](https://metr.org/blog/2026-12-17-hawk/)
- Unverified (search snippet): Vivaria is in maintenance mode and METR recommends Inspect for new projects. — [Vivaria](https://vivaria.metr.org/)
- Unverified (search snippet): Anthropic's Petri auditing agent is built on Inspect, binds separate models to auditor, target and judge roles, and has been handed to Meridian Labs. — [Petri](https://www.anthropic.com/research/petri-open-source-auditing), [Donating Petri](https://anthropic.com/research/donating-open-source-petri)

### Inferences
- Inspect is the de facto standard for labs because the ecosystem compounds: METR's platform, Petri, Scout and 200+ evals all read or write the same log format, so adopting the format buys the viewer, the scanner and other people's tasks at once.
- The most transferable ideas are rules, not code: limits are scored (not errored), setup failures are excluded from metrics, retries are recorded per sample, cost needs explicit prices and fails closed when usage is missing, and the cache key includes the epoch.
- Inspect's own viewer lacks a paired run diff. A small harness that has one is ahead on that point.

### Gaps
- Inspect Evals (the task collection), Inspect Viz, Task Views, Checkpointing and Sentinels pages were not opened; only their existence is confirmed from the nav and release notes.
- The Scoring Workflow and Multiple Scorers pages were not opened, so details of running several scorers per sample are not sourced here.
- I did not confirm how usage is attributed for bridged agents; the Agent Bridge page does not say.

## Harbor (from the Terminal-Bench team)

### Takeaway
Harbor's unit is a task directory (instruction, environment, verifier script, reference solution) and its runtime unit is a trial directory; the agent and model are separate flags. Its sharpest ideas are the three-flag error policy, regrading recorded outputs without rerunning the agent, and a 2026 hardening push against reward hacking.

### Cited Findings
- "Harbor is a framework for running any agent with any model on any task in any sandbox in parallel." — [Harbor docs](https://docs.harborframework.com/)
- Definitions: "A task defines one or more instructions, a sandbox environment, and a verifier." "A trial is one agent's attempt at completing one task." "A job is a collection of trials used to evaluate agents and models." "A verifier evaluates the agent's work and produces the task's reward." — [Core concepts](https://docs.harborframework.com/core-concepts/index.md)
- Task layout: `instruction.md`, `task.toml`, `environment/` (Dockerfile, `docker-compose.yaml` or `Apptainer.def`), `solution/solve.sh`, `tests/test.sh`. Multi-step tasks use `steps/step-N/` each with its own instruction, tests and solution. — [Task overview](https://docs.harborframework.com/tasks/overview.md)
- The verifier runs after the agent and writes `/logs/verifier/reward.txt` (one number) or `/logs/verifier/reward.json` (labeled numeric metrics); `reward.json` wins if both exist. — [Verifier](https://docs.harborframework.com/tasks/verifier.md)
- A separate verifier environment (`environment_mode = "separate"`) starts a fresh sandbox; declared artifacts are collected before verification and copied in at their original paths. Agent filesystem changes are not otherwise carried over. — [Verifier](https://docs.harborframework.com/tasks/verifier.md)
- CLI: `harbor run -p <task or dataset> -a <agent> -m <model>`, with `-n` concurrency, `-k` attempts, `-r` retries, `--effort`, and `--user-agent`/`--user-model` for a simulated user. Flags build a `JobConfig`, saved as `<job>/config.json`. — [Run a job](https://docs.harborframework.com/jobs/run-a-job.md)
- Error policy: every exception maps to three independent flags, `should_retry`, `should_grade`, `has_valid_reward`. Examples: `AgentTimeoutError` and `ContextWindowExceededError` are not retried, are graded, and count; `EnvironmentStartTimeoutError` and `SandboxBuildFailedError` are retried, not graded, and do not count; `ApiRateLimitError` is retried and graded but its reward is invalid; `AuthenticationError` gets none of the three. — [Error classification](https://docs.harborframework.com/jobs/error-classification.md)
- Invalid rewards "contribute to neither the numerator nor the denominator" of the mean. `retry.max_retries` defaults to 0. — [Error classification](https://docs.harborframework.com/jobs/error-classification.md)
- Regrade: "Run an updated verifier against recorded outputs without rerunning the agent", so it needs no agent credentials and adds no agent cost. It needs a completed trial with `result.json` and `artifacts/manifest.json`. — [Regrade](https://docs.harborframework.com/jobs/regrade.md)
- ATIF (Agent Trajectory Interchange Format) v1.8: top-level `schema_version`, `agent` (name, version, model), `steps`, `session_id`, `final_metrics`, `subagent_trajectories`, `extra`. Steps have sequential `step_id`, `source`, `message`, `tool_calls` (`tool_call_id`, `function_name`, `arguments`), `observation.results` (`source_call_id`, `content`), and per-step `metrics`. ATIF v2.0 launched 18 December 2026. The stated reason: without it "every viewer, dataset, and training pipeline needs an agent-specific parser." — [ATIF](https://docs.harborframework.com/agents/atif.md)
- Viewer: `harbor view jobs` serves on `127.0.0.1:8080`. A trial shows "its trajectory, reward, cost, and timing" with tabs Agent, Verifier, Artifacts, Config, Lock, Log, Exception, Analysis. Keyboard: `j`/`k` in lists, arrows between trials. — [View job results](https://docs.harborframework.com/results/view-job-results.md)
- Record & Replay records workspace file changes (not model calls); the viewer's Replay tab scrubs the workspace per trajectory step and shows diffs. — [Record & Replay](https://docs.harborframework.com/jobs/record-and-replay.md)
- Reward hacking post (28 Oct 2026) names three types: tampering, cheating, loopholes. Fixes include separate verifiers by default for new tasks, deleting stale reward files at the start of verification, `harbor lint` rules such as `agent-image-test-leak` and `shared-verifier`, neutral names for Harbor-branded paths to reduce eval awareness, and `harbor analyze` to classify trials for reward hacking. — [Reward hacking](https://docs.harborframework.com/news/reward-hacking.md)
- `harbor run --diff` with semantic versioning: "a patch bump reuses existing trials, a minor bump regrades them against the new verifier, and a major bump reruns them." — [Reward hacking](https://docs.harborframework.com/news/reward-hacking.md)
- Rewardkit exists because writing a verifier is "often the most tedious part" of a task. Built-in criteria cover files, commands, JSON, CSV, HTTP, images and trajectories; judges are reusable TOML files. — [Rewardkit design](https://docs.harborframework.com/rewardkit/motivation-and-design.md)
- Unverified (search snippet): Harbor is from the creators of Terminal-Bench, is the official harness for Terminal-Bench 2.0, and scales out through Daytona and Modal. — [harbor on PyPI](https://pypi.org/project/harbor/0.2.0/)

### Inferences
- Harbor grades the world, not the transcript: the verifier is a script over the final environment, and the trajectory is an optional extra input. That matches a state-checker design.
- The three-flag error policy is a cleaner model than a single error/fail split, because "should this be retried", "should the verifier still run" and "does this number count" are different questions.
- Harbor assumes containers and CLI agents. An in-process Python agent with fixture worlds gains little from its sandbox layer.

### Gaps
- `task.toml` keys (timeouts, resources) and the trial directory's `result.json` schema were not read.
- I did not confirm the full list of pre-integrated agents or sandbox providers, or whether Harbor reports dollars per trial from provider usage or from list prices.
- Adapters (converting other benchmarks into Harbor tasks) were not researched.

## Other frameworks and platforms

### Takeaway
The commercial platforms converge on the same loop (trace, dataset, experiment, scorer, compare) and differ mainly in hosting. Their agent-specific scorers are mostly LLM judges over a trace; the deterministic trajectory checks in promptfoo, agentevals and Claude Code plugin evals are the more useful models for a no-judge headline score.

### Cited Findings

**Claude Code plugin evals (`claude plugin eval`)** — verified
- Six grader types. `regex`, `tool_used`, `tool_order` and `file_exists` "are computed from the transcript and files and cost nothing"; `llm` and `baseline` call a judge. `tool_used` takes `min`/`max`, and "To assert a tool was never called, set both `min: 0` and `max: 0`". The `llm` grader passes when the judge "votes PASS on the rubric in at least two of three votes". — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)
- "One run of a non-deterministic agent tells you little, so each case runs three times by default." A run's score is the weighted fraction of graders passed; the case score is the mean across runs. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)
- Two-arm ablation: each case also runs without the plugin, giving `WITH`, `W/OUT` and `Δ`. "If a case scores 1.0 both with and without the plugin, the plugin isn't what made it pass." — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)
- Mock MCP tools are one Markdown file per tool; an `expect:` block guards the input and "If a call violates it, the run aborts with score 0 and records why". `type: agent` mocks are answered by a model, and their answers are saved to `mock-recordings/` so that "later runs answer the identical call from it with no model call". — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)
- `--max-cost-usd` is "Checked before each run starts"; exit code 2 means a partial run and the JSON carries `partial: true`. A run that ends on an API error "scores 0 with no grader results, and the command exits non-zero". The docs say to leave partial results out of trend charts. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)
- The HTML report is "a single self-contained file that makes no external requests"; its verdict line reads like "improved 2, flat 1, regressed 0 of 3 cases", and failed graders are already expanded. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)
- "The case definitions are hidden from the agent." Each run gets a temporary home, working directory and configuration. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)
- Advice: give each case one grader on the result and one on the steps taken; keep `llm` graders for short outputs with concrete PASS and FAIL conditions. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)

**promptfoo** — verified
- Deterministic trajectory assertions: `trajectory:tool-used`, `trajectory:tool-args-match`, `trajectory:tool-sequence`, `trajectory:step-count`; model-graded `trajectory:goal-success`. Also `cost`, `latency`, `skill-used`, `tool-call-f1`, and `not-` negation of any type. — [promptfoo assertions](https://www.promptfoo.dev/docs/configuration/expected-outputs/)
- `weight: 0` makes an assertion record its metric without affecting the score. `assert-set` groups assertions with their own threshold. A `metric` name groups scores into separate named metrics. — [promptfoo assertions](https://www.promptfoo.dev/docs/configuration/expected-outputs/)

**LangSmith / agentevals** — partly verified
- `create_trajectory_match_evaluator` modes: `strict` (same messages and tool calls in order), `unordered`, `subset` (only tools in the reference), `superset` (at least the reference tools). `tool_args_match_mode` and overrides tune argument equality. — [LangSmith trajectory evals](https://docs.langchain.com/langsmith/trajectory-evals)
- Unverified (search snippet): multi-turn evals run once per completed thread with an LLM judge; Insights Agent clusters traces into usage patterns and failure modes; Align Evals calibrates a judge against human labels. — [LangChain blog](https://blog.langchain.com/insights-agent-multiturn-evals-langsmith), [Align Evals](https://blog.langchain.com/introducing-align-evals), [multi-turn docs](https://docs.langchain.com/langsmith/online-evaluations-multi-turn)

**Braintrust** — partly verified
- The experiments table can "Order by regressions", which "sorts rows by regressions of a specific score relative to a comparison experiment". Data can be pulled to local NDJSON with `bt sync pull`; the page describes no local-only mode. — [Braintrust interpret](https://docs.braintrust.dev/guides/experiments/interpret)
- Unverified (search snippet): `trialCount` runs each input N times with per-case overrides; `braintrustdata/eval-action` posts comparisons on pull requests; Loop is a built-in agent for eval development. — [Braintrust advanced evaluations](https://www.braintrust.dev/docs/evaluate/advanced-evaluations.md), [run in CI](https://www.braintrust.dev/docs/evaluate/run-in-ci.md)

**Pydantic Evals** — verified
- `Dataset` of `Case`s (`name`, `inputs`, `expected_output`, `metadata`), dataset-wide and case-specific `Evaluator`s, and an `EvaluationReport`. Span-based evaluation uses OpenTelemetry traces to "Evaluate internal agent behavior (tool calls, execution flow)". Logfire is optional. — [Pydantic Evals](https://pydantic.dev/docs/ai/evals/evals/)

**DeepEval** — verified
- Trajectory metrics: Task Completion, Step Efficiency, Plan Adherence, Plan Quality. Component metrics: Tool Correctness, Argument Correctness. "Almost all predefined metrics on `deepeval` use LLM-as-a-judge". — [DeepEval metrics](https://deepeval.com/docs/metrics-introduction)

**Langfuse, MLflow 3, OpenAI, Docent** — verified at overview level only
- Langfuse covers online (production traffic) and offline (experiments) evaluation with LLM-as-a-Judge, code evaluators, annotation queues and CI/CD experiments. — [Langfuse evaluation](https://langfuse.com/docs/evaluation/overview)
- MLflow 3: `mlflow.genai.evaluate(data=..., predict_fn=..., scorers=[...])`, built-in judges such as `Correctness` and `Guidelines`, custom `@scorer`. — [MLflow GenAI eval](https://mlflow.org/docs/latest/genai/eval-monitor/)
- OpenAI's agent evals guide says to run each case before and after a change, "use the same saved test records" for lookups, compare traces to find which step regressed, and points to promptfoo for assertions. — [OpenAI agent evals](https://developers.openai.com/api/docs/guides/agent-evals)
- Docent "is a behavior analysis platform for agents" aimed at catching "reward hacking, evaluation awareness, broken environments, and ambiguous task specifications". — [Docent](https://docs.transluce.org/)

**Others** — unverified (search snippets)
- Ragas: `ToolCallAccuracy` scores sequence and argument accuracy; `AgentGoalAccuracy` has with- and without-reference variants. — [Ragas agent metrics](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/agents/)
- Opik: custom metrics read the trajectory through a `task_span` parameter; `TrajectoryAccuracy` is a 0.0–1.0 judge metric. — [Opik trajectories](https://www.comet.com/docs/opik/evaluation/advanced/evaluate_agent_trajectory)
- Weave: a `trials` parameter on the Evaluation object runs each example multiple times. — [Weave evaluations](https://docs.wandb.ai/weave/guides/core-types/evaluations)
- TruLens Agent GPA: Goal Fulfillment, Logical Consistency, Execution Efficiency, Plan Quality, Plan Adherence, all reference-free LLM judges. — [Agent GPA paper](https://arxiv.org/abs/2510.08847v1)
- Phoenix: trace-level evals rebuild ordered tool calls from TOOL spans and run a decision-path judge; path convergence scores step count against the optimal path on a 0–1 scale. — [Phoenix trace-level evaluation](https://arize.com/docs/phoenix/cookbook/evaluation/trace-level-evaluation), [Arize agent handbook](https://arize.com/guides/ai-agent-handbook/agent-evaluation)
- Bloom generates many scenarios for one specified behavior to measure how often it occurs. — [Bloom](https://www.anthropic.com/research/bloom)
- AgentBeats: a "green" evaluator agent assesses a "purple" agent under test over the A2A protocol, with MCP for tools. — [AgentX–AgentBeats](https://rdi.berkeley.edu/agentx-agentbeats), [arXiv 2606.13608](https://arxiv.org/abs/2606.13608)

### Inferences
- Vendor "agent metrics" (plan quality, step efficiency, path convergence) are almost all judge-based and reference-free. They suit diagnostics, not a headline score.
- The plugin-evals design is the closest published analogue to a small personal harness: deterministic graders are free, three runs by default, a with/without ablation, a hard cost ceiling, and a single-file report.
- promptfoo's `weight: 0` and the plugin-evals unscored graders are the same idea: record a signal without letting it move the score.

### Gaps
- Galileo, Patronus, Maxim, Vals AI, Hugging Face `smolagents` and OpenEnv evaluation were not researched; I found no primary pages in the time available.
- Langfuse self-hosting requirements, Phoenix local storage, and whether promptfoo and Phoenix run with no account were not confirmed against primary pages this session.
- OpenAI's Evals API graders and trace grading were not on the page fetched; current status unknown.
- No independent, non-vendor comparison of these platforms was found. Vendor "best eval tools" articles appeared in results and were not used.

## Cross-cutting design questions

### Takeaway
Across tools the trial record is the same shape: identity (task, agent, model, attempt), an ordered event list with tool calls paired to results, usage and cost, a status that separates infrastructure error from agent failure, and a list of named scores each with an explanation. The best cost savers are rescoring without rerunning and resumable sweeps, more than model-call replay.

### Cited Findings

**Trial record and trace schema**
- Inspect sample: `id`, `epoch`, `input`, `target`, `output`, `messages`, `events`, `scores` (each with `value`, `answer`, `explanation`, `metadata`), `error`. — [Log Files](https://inspect.aisi.org.uk/eval-logs.html)
- ATIF step: `step_id`, `source`, `message`, `tool_calls` with ids, `observation.results` keyed by `source_call_id`, per-step `metrics`, plus `final_metrics` and embedded `subagent_trajectories`. — [ATIF](https://docs.harborframework.com/agents/atif.md)
- Plugin evals JSON: `schemaVersion: 1`, `partial` and `partialReason`, `aggregates.casesPassed`, per-arm run entries with `error` and `skippedPaidGraders`, `costUsd`, `durationSeconds`, `claudeVersion`. Consumers are told to ignore unknown fields. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)

**World state vs transcript**
- World state: Harbor's verifier script runs against the environment after the agent and writes a reward file. — [Verifier](https://docs.harborframework.com/tasks/verifier.md)
- World state inside a scorer: Inspect scorers call the sandbox and distinguish command timeouts from infrastructure timeouts. — [Sandboxing](https://inspect.aisi.org.uk/sandboxing.html.md)
- Transcript: `tool_used`, `tool_order`, `trajectory:tool-sequence`, trajectory match modes. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md), [promptfoo assertions](https://www.promptfoo.dev/docs/configuration/expected-outputs/), [LangSmith trajectory evals](https://docs.langchain.com/langsmith/trajectory-evals)
- Side-effect assertions on mocks: a grader can target `mock_calls`, and a mock's `expect:` guard aborts the run on a bad call. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)

**Separating scaffold from model**
- Harbor takes agent (`-a`) and model (`-m`) as separate flags and stores both in the trial config. — [Run a job](https://docs.harborframework.com/jobs/run-a-job.md)
- Inspect's bridge lets an unmodified external agent run against whichever model the eval names, and records the name the agent requested. — [Agent Bridge](https://inspect.aisi.org.uk/agent-bridge.html)
- An eval set can be extended with another model by re-running the same command; only the new cells run. — [Eval Sets](https://inspect.aisi.org.uk/eval-sets.html)

**Caching, replay, mocks**
- Inspect caches model outputs keyed on model, messages, config, tools and epoch. — [Caching](https://inspect.aisi.org.uk/caching.html)
- Plugin evals replay recorded answers from model-backed mocks and recommend committing them so CI is repeatable. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)
- Harbor regrade and Inspect `inspect score` rescore stored runs with no agent cost. — [Regrade](https://docs.harborframework.com/jobs/regrade.md), [Scorers](https://inspect.aisi.org.uk/scorers.html)
- Unverified (search snippet): VCR.py and pytest-recording work at the HTTP layer and are reported to struggle with streaming; several small SDK-level recorders exist but their maturity is unknown. LangChain's testing docs show an HTTP-level `vcr` marker pattern. — [LangChain integration testing](https://docs.langchain.com/oss/langchain/test/integration-testing)

**Flaky trials, timeouts, error vs fail**
- Harbor: three flags per exception; invalid rewards leave both numerator and denominator. — [Error classification](https://docs.harborframework.com/jobs/error-classification.md)
- Inspect: limits are scored, setup failures are excluded, retries are recorded, and retrying is flagged as a possible source of bias. — [Setting Limits](https://inspect.aisi.org.uk/setting-limits.html.md), [Handling Errors](https://inspect.aisi.org.uk/handling-errors.html.md)
- Plugin evals: an API error scores 0 and forces a non-zero exit, so a pass cannot hide broken runs; partial runs are labelled. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)

**Comparing two runs**
- Plugin evals report improved, flat and regressed case counts and mark negative-delta cases in red. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)
- Braintrust sorts rows by regression against a comparison experiment. — [Braintrust interpret](https://docs.braintrust.dev/guides/experiments/interpret)
- Inspect offers `stderr(cluster=...)` and `bootstrap_stderr()` but no viewer-level diff. — [Scoring Metrics](https://inspect.aisi.org.uk/metrics.html.md), [Log Viewer](https://inspect.aisi.org.uk/log-viewer.html)
- Harbor ties rerun scope to a task's semantic version. — [Reward hacking](https://docs.harborframework.com/news/reward-hacking.md)

**What viewers show for fast reading**
- Inspect: score filter, group a sample's epochs together, extracted-answer column, per-sample tabs, info panel with git revision and token usage. — [Log Viewer](https://inspect.aisi.org.uk/log-viewer.html)
- Harbor: reward, cost and timing beside the trajectory; an Exception tab; keyboard navigation between trials. — [View job results](https://docs.harborframework.com/results/view-job-results.md)
- Plugin evals: failed graders pre-expanded with explanation, judge votes and the evidence shown to the judge. — [Plugin evals](https://code.claude.com/docs/en/plugin-evals.md)

**Local, no account**
- Inspect writes logs to `./logs` by default and bundles a static viewer. — [Log Files](https://inspect.aisi.org.uk/eval-logs.html), [Log Viewer](https://inspect.aisi.org.uk/log-viewer.html)
- Harbor's viewer serves local job directories on localhost. — [View job results](https://docs.harborframework.com/results/view-job-results.md)
- Scout writes parquet to `./scans` and its viewer binds to `127.0.0.1`. — [Inspect Scout](https://meridianlabs-ai.github.io/inspect_scout/)
- Pydantic Evals prints reports to the terminal or writes them to disk; Logfire is optional. — [Pydantic Evals](https://pydantic.dev/docs/ai/evals/evals/)

### Inferences
- No tool surveyed ships full deterministic record/replay of an agent's model calls as a first-class feature. Inspect's cache is the nearest, and it deliberately varies by epoch. Fake services with input guards are the common way to make tool calls deterministic.
- "Error", "limit hit" and "wrong" are three distinct outcomes in the mature tools, and each has a fixed rule for whether it enters the denominator.
- None of the viewers checked reports a paired significance test between two runs; they show per-case deltas and leave statistics to the user.

### Gaps
- Paired-difference statistics (for example McNemar or paired bootstrap on per-task deltas) were not found documented in any of these tools; that topic needs a statistics source.
- I did not verify any mature, maintained LLM record/replay library.
- sqlite as the primary store was not found in any tool read here; Inspect uses files, Scout uses parquet, Hawk loads into Postgres.

## Copy ideas or adopt a framework outright

### Takeaway
For a single in-process Python agent scored by deterministic state checkers in fixture worlds, a small custom harness that copies Inspect's and Harbor's rules is the better fit. Adoption pays when you need containers, other people's benchmarks, or the shared log ecosystem.

### Cited Findings
- Inspect "works well for a researcher on a laptop", but METR found its tasks needed native coding harnesses, multiple containers and mixed grading, and built a platform layer on top. — [METR Hawk](https://metr.org/blog/2026-12-17-hawk/)
- Inspect runs tool calls "within the main process running the evaluation task" unless they go through `sandbox()`, and the `local` sandbox has no isolation. — [Sandboxing](https://inspect.aisi.org.uk/sandboxing.html.md)
- Harbor's task unit assumes an environment definition such as a Dockerfile and a shell verifier. — [Task overview](https://docs.harborframework.com/tasks/overview.md)
- Scout can import transcripts from other sources through capture and import APIs, so Inspect's analysis tooling does not require running evals in Inspect. — [Inspect Scout](https://meridianlabs-ai.github.io/inspect_scout/)
- Inspect cost limits require a price file and fail when usage is missing; that is a few dozen lines of logic, not a framework feature. — [Setting Limits](https://inspect.aisi.org.uk/setting-limits.html.md)

### Inferences
- Adopt Inspect if: you want the agent bridge to benchmark third-party agents, need Docker isolation for shell or browser tasks, want to run public Inspect evals, or want Scout and the viewer without writing an exporter.
- Adopt Harbor if: the agent is packaged as a CLI in a container and tasks are filesystem outcomes, or you want Terminal-Bench-style public tasks.
- Stay custom if: tasks are fixture worlds with Python state checkers, the store is sqlite, and the comparison is harness-by-model under a small budget. A cheap middle path is to write an exporter to ATIF or the Inspect log format so that outside viewers and scanners can read the runs.

### Gaps
- I did not measure the dependency weight or install size of Inspect or Harbor.
- I did not test how hard it is to wrap an existing Python agent loop as an Inspect solver.

## Applicability

1. **Three-flag outcome policy.** Replace a single error/fail split with `should_retry`, `should_grade`, `has_valid_reward` per exception class, and drop invalid trials from both numerator and denominator. Agent timeouts and context overflows count as failures; provider rate limits and fixture setup faults do not. Source: [Harbor error classification](https://docs.harborframework.com/jobs/error-classification.md).
2. **Score limit hits; exclude setup failures.** A trial that hits its dollar, turn or time cap is scored on the state it reached. A trial whose fixture world failed to build is recorded with its error and left out of metrics. Source: [Inspect limits](https://inspect.aisi.org.uk/setting-limits.html.md), [Inspect errors](https://inspect.aisi.org.uk/handling-errors.html.md).
3. **Fail closed on cost.** Refuse to start a sweep for a model with no price entry, fail a trial whose provider response has no usage, and price cache writes and reads separately. Check the provider cap before each trial starts and label a capped sweep `partial` so it stays out of trend charts. Source: [Inspect limits](https://inspect.aisi.org.uk/setting-limits.html.md), [plugin evals](https://code.claude.com/docs/en/plugin-evals.md).
4. **Resumable sweeps keyed by a stable cell id.** Key each ledger row on (task id, harness, model, epoch) and make re-running the same command a no-op for finished cells, so adding a provider or raising pass^3 to more epochs only runs the new cells. Source: [Inspect eval sets](https://inspect.aisi.org.uk/eval-sets.html).
5. **Regrade without rerunning.** Store enough of the final world state and transcript per trial that an edited checker can be re-run over old trials at zero model cost. Version tasks so a checker-only change regrades and a world change reruns. Source: [Harbor regrade](https://docs.harborframework.com/jobs/regrade.md), [Harbor reward hacking post](https://docs.harborframework.com/news/reward-hacking.md).
6. **Record retries per trial and watch for bias.** Keep the errors that triggered a retry on the trial row, and compare retried against non-retried trials before trusting a headline number. Source: [Inspect errors](https://inspect.aisi.org.uk/handling-errors.html.md).
7. **Named reducers over epochs.** Compute mean, `at_least_k` (which is pass^3 when k=3 of 3) and `pass_at_k` from the same stored per-epoch scores, and report several side by side. Optionally stop a task's remaining epochs early once pass^3 is already lost, and log that it was skipped. Source: [Inspect metrics](https://inspect.aisi.org.uk/metrics.html.md), [Inspect early stopping](https://inspect.aisi.org.uk/early-stopping.html.md).
8. **Clustered standard errors.** With ~24 tasks and repeated epochs, report a standard error clustered by task (or by task family) rather than treating every trial as independent. Source: [Inspect metrics](https://inspect.aisi.org.uk/metrics.html.md).
9. **Fake services with input guards.** Give each simulated mail, calendar or contacts tool an `expect`-style guard so a forbidden or malformed call aborts the trial and records why. This turns a minefield into a property of the fixture rather than a post-hoc transcript search. Source: [plugin evals mocks](https://code.claude.com/docs/en/plugin-evals.md).
10. **Free transcript graders beside the state checker.** Add `tool_used` with `min`/`max` (including `max: 0` for "never called") and `tool_order` as zero-cost graders, one on the result and one on the steps. Use zero-weight graders to record signals such as "stayed quiet on an unattended run" without moving the headline score. Source: [plugin evals](https://code.claude.com/docs/en/plugin-evals.md), [promptfoo assertions](https://www.promptfoo.dev/docs/configuration/expected-outputs/).
11. **Ablation arms.** For the persona file, memory, or a tool, run the same task with and without it and report WITH, W/OUT and Δ per task. A task that passes both ways tells you the component did not earn the pass. Source: [plugin evals](https://code.claude.com/docs/en/plugin-evals.md).
12. **Diff view that leads with regressions.** Make the dashboard's comparison open on "improved N, flat N, regressed N", sort tasks by regression, colour regressed rows, and pre-expand the failing checker's explanation. Source: [plugin evals](https://code.claude.com/docs/en/plugin-evals.md), [Braintrust](https://docs.braintrust.dev/guides/experiments/interpret).
13. **Viewer conveniences.** Group a task's epochs together, show reward, cost and timing next to the transcript, add `j`/`k` and arrow-key navigation between trials, and show the git revision and pinned model id in a run header. Source: [Inspect log viewer](https://inspect.aisi.org.uk/log-viewer.html), [Harbor viewer](https://docs.harborframework.com/results/view-job-results.md).
14. **ATIF-shaped transcript export.** Store or export each trial's transcript as ordered steps with tool calls paired to observations by id and per-step token and cost metrics. That makes runs readable by Harbor's viewer and Inspect Scout without adopting either framework. Source: [ATIF](https://docs.harborframework.com/agents/atif.md), [Inspect Scout](https://meridianlabs-ai.github.io/inspect_scout/).
15. **Hide the eval from the agent.** Keep task definitions and checkers unreadable from inside the trial, clear any stale result files before checking, and use neutral names for fixture paths and environment variables so the agent is less likely to notice it is being tested. Source: [Harbor reward hacking post](https://docs.harborframework.com/news/reward-hacking.md), [plugin evals isolation](https://code.claude.com/docs/en/plugin-evals.md).
