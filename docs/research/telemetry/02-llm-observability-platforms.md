# 02 — LLM / agent observability platforms: what they measure and how they model it

Research date: 2026-12-15. Products covered: Langfuse, LangSmith, Arize Phoenix (OpenInference),
Helicone, Braintrust, W&B Weave, Pydantic Logfire, Traceloop OpenLLMetry, Datadog LLM Observability.
Facts are from vendor docs (see Sources). Items marked *(unverified)* come from general knowledge and
were not confirmed on a fetched page this round.

## Summary

- Every product has the same model underneath: a **trace** (one request or agent turn) made of
  nested **spans** (LLM call, tool call, retrieval, custom step). A **session/thread** groups traces
  into a conversation. **Scores/feedback** attach to a span or trace afterwards. The names change
  (run, call, observation, span) but the structure does not.
- The span "kind" vocabulary has settled on roughly **llm, tool, agent, chain/workflow/task,
  retrieval, embedding**, plus eval/score/guardrail kinds in some products.
- The default metrics are the same everywhere: **tokens split by type** (input, output, cache read,
  cache write, reasoning), **cost** (from a model price table, or reported by the caller),
  **latency** (span, trace, and TTFT for streaming), **error rate**, and counts by model and provider.
  Datadog has the fullest published metric list, including TTFT and time per output token.
- **OpenTelemetry has won as the transport.** Langfuse, Phoenix, Logfire, OpenLLMetry and Datadog
  are OTel-native or accept OTLP. Braintrust accepts OTLP too. Helicone is the outlier: it is a
  proxy or gateway that sits in front of the provider API.
- How they differ: **evals on production traces** (Braintrust, Langfuse, Phoenix, Datadog, Weave),
  **prompt versioning**, **datasets built from traces**, **cost dashboards per user or feature**,
  **conversation-level (thread) scoring**, and how they handle **content and PII**: client-side
  masking hooks, turning content capture off, Presidio redaction, or server-side scanners.
- For Gandalf: emit OTel GenAI-style spans from the agent loop, record usage split by type and cost
  ourselves, key everything by a session id, and keep content local with a capture switch. Then any of
  these backends can be used (Langfuse or Phoenix self-hosted locally), or none.

## Comparison table

| Product | Core entities | Default metrics | Content / PII | Hosting | Python integration |
|---|---|---|---|---|---|
| Langfuse | Trace, Observation (span, generation, event, plus agent/tool types), Session, User, Score, Environment | Tokens per usage type, cost (ingested or inferred), latency, per user/session/model dashboards | `mask` / `mask_otel_spans` hooks on the client; retention policies | Cloud, or self-host (MIT core; Postgres + ClickHouse + Redis + S3) | OTel-native SDK; `@observe`; OpenAI/Anthropic wrappers; any OTLP |
| LangSmith | Run (typed), Trace, Thread, Project/Environment, Feedback, Dataset | Tokens, cost (auto for major providers), latency, errors, prebuilt project dashboard | Hide inputs/outputs options *(unverified detail)*; retention tiers | Cloud; self-host is Enterprise only | `@traceable`, `trace` context manager, RunTree; LangChain auto; OTel ingest |
| Arize Phoenix | OTel span with OpenInference kind (LLM, CHAIN, TOOL, AGENT, RETRIEVER, EMBEDDING, RERANKER, GUARDRAIL, EVALUATOR, PROMPT); Project; Session; Annotation | Latency, tokens (incl. cache read/write), errors, cost *(unverified detail)* | `OPENINFERENCE_HIDE_INPUTS/OUTPUTS` and similar env switches | Free self-host (ELv2), one container on SQLite or Postgres; Arize AX for cloud | OTel-native; `openinference-instrumentation-*` packages (openai, anthropic, mcp, ...) |
| Helicone | Request (log row), Session (id + path + name), User, Custom properties, Feedback/Scores | Cost, latency, tokens, TTFT, cache hits, per user and per property | `Helicone-Omit-Request/Response` headers keep metrics, drop bodies | Cloud; self-host OSS *(unverified: Docker/Helm)* | Change the SDK `base_url` to its gateway; headers for metadata. Not OTel-first |
| Braintrust | Span with type (`task`, `llm`, `tool`, `function`, `eval`, `score`, `classifier`); Logs vs Experiments; Scores; Datasets | Duration, prompt/completion tokens, `prompt_cached_tokens`, `prompt_cache_creation_tokens`, `estimated_cost` (computed at query time), TTFT | *(unverified)* masking function in SDK | Cloud; hybrid (data plane in your cloud) for enterprise | `wrap_openai`/`wrap_anthropic`, `@traced`; accepts OTLP and maps OpenInference |
| W&B Weave | Op (versioned function), Call, Trace, Thread/Turn, Feedback, Evaluation | Tokens, cost (`query_costs`, `add_cost` for custom models), latency | `redact_pii=True` in `weave.init` (Presidio), field include/exclude lists | Cloud; dedicated/self-managed for enterprise | `@weave.op`; auto-patches OpenAI/Anthropic; OTel ingest *(unverified)* |
| Pydantic Logfire | Plain OTel spans, logs, metrics; LLM spans get a dedicated view | Everything OTel: LLM tokens from the response, durations, plus full app/HTTP/DB spans; SQL over all data | Built-in regex scrubbing (best effort) with `extra_patterns` and callback; docs say leave content out if it may be sensitive | Cloud; enterprise self-host | `logfire.configure()` + `instrument_anthropic/openai/httpx/starlette/pydantic_ai` |
| Traceloop OpenLLMetry | OTel spans per GenAI semconv; `@workflow/@task/@agent/@tool` decorators | Whatever the backend shows; emits tokens, model, latency, finish reasons | `TRACELOOP_TRACE_CONTENT=false` turns off prompt capture *(unverified on fetched page)* | Library (Apache-2.0); sends to 24+ backends or an OTel Collector | `Traceloop.init()`; instruments Anthropic, OpenAI, MCP, LangChain, ... |
| Datadog LLM Obs | Trace; spans of kind llm, workflow, agent, tool, task, embedding, retrieval; sessions; evaluations | `ml_obs.span.llm.{input,output,total,reasoning,cache_read,cache_write,non_cached}.tokens`, matching cost metrics (nanodollars), duration, TTFT, TPOT, span/trace error | Sensitive Data Scanner built in; prompt-injection checks | SaaS only; billed per LLM span | `ddtrace` auto-instruments OpenAI/Anthropic/LangChain/Bedrock; supports OTel GenAI semconv |

## Per-product notes

### Langfuse
- **Model.** Observations nest inside a trace (shared `trace_id`). Observation types include `span`,
  `generation` (LLM call) and `event`; newer SDKs add agent, tool, retriever, embedding and similar
  types. Trace-level attributes (user_id, session_id, tags, metadata) are copied onto every
  observation row so queries stay fast. Sessions group the traces of one conversation. Environments,
  releases and versions are labels for filtering.
- **Usage and cost.** `usage_details` holds buckets that must not overlap (input, output, plus things
  like cached or reasoning). Each token is counted in exactly one bucket, and the total is the sum.
  `cost_details` sent by the caller wins. Otherwise cost is inferred by matching the model name against
  a regex in a price table (project, then org, then Langfuse defaults). Price tiers can switch on
  conditions such as input above 200k tokens. Price changes are not applied to past data.
- **Scores.** Numeric, categorical or boolean values on a trace, observation or session. Sources are
  the API (user feedback), annotation queues, or LLM-as-judge evaluators run on live traces.
- **Also.** Prompt management with versions and labels (prompts link to generations), datasets and
  experiments, a playground, and a usage/cost dashboard by user, model and tag.
- **PII.** Client-side `mask_otel_spans` runs at export time and can rewrite any span attribute,
  including spans from third-party instrumentation. The legacy `mask` only covers SDK-set fields.
- **Integration.** The SDK is built on OTel, so other instrumentation (for example OpenInference)
  shows up too. Short-lived processes must `flush()`.

### LangSmith
- **Model.** A run is a span. A trace is the runs of one operation (limit 25k runs). A thread is the
  traces of a multi-turn session, linked by a `thread_id` metadata key. A trajectory flattens a
  thread into human/AI/tool messages. Projects are tied to environments. `user_id` goes on the
  root run.
- **Metrics.** Token usage and cost are recorded automatically for major providers. For custom models
  you set `ls_provider` and `ls_model_name`, or report `usage_metadata`. The prebuilt dashboard splits
  cost into input and output and shows latency, errors and feedback over time.
- **Feedback.** A key plus a score (continuous or categorical) per run. Sources are users, annotators
  or online evaluators. Datasets keep data beyond trace retention.
- **Hosting.** Cloud with retention tiers. Self-host is an enterprise license, and it still sends
  billing telemetry unless offline.

### Arize Phoenix (OpenInference)
- **Model.** Plain OTel spans with an `openinference.span.kind` attribute. Attributes include
  `input.value`/`output.value`, `llm.model_name`, `llm.token_count.{prompt,completion,total}`,
  `llm.token_count.prompt_details.cache_read/cache_write`, `llm.input_messages.*`,
  `tool.name`/`tool.parameters`, `session.id`, `user.id`, `metadata`, `tag.tags`.
- **What it shows.** Per-span latency, tokens, exceptions (rate limits), retrieved documents with
  scores, prompt templates and their variables, tool schemas, and messages. Projects separate apps.
  Sessions show the conversation view. Annotations (human or LLM-judge) attach labels and scores.
  It also has evals, datasets/experiments, prompt versioning and a playground.
- **Privacy.** Environment switches on the instrumentors hide inputs, outputs, messages and images.
- **Hosting.** Free to self-host with no feature limits (ELv2: you just cannot resell it as a
  service). One container, SQLite or Postgres. This makes it the easiest local backend.

### Helicone
- **Model.** Each proxied request is a log row. Sessions come from headers: session id, a
  slash-separated **path** that encodes parent/child steps (for example `/agent/tool/search`), and a
  name. `Helicone-User-Id` enables per-user cost. `Helicone-Property-*` headers become filterable
  columns.
- **Metrics.** Cost, latency, TTFT, tokens, cache hit rate, by model, user and property. It also offers
  gateway features: response caching, fallbacks, rate limits.
- **PII.** Omit-logs headers drop request bodies, response bodies or both while keeping cost, latency
  and usage. The docs warn against putting PII in property values.
- **Fit.** Not much work for a single LLM call (change the base URL), but it only sees LLM HTTP
  traffic, not tool calls or browser steps, unless you log those yourself.

### Braintrust
- **Model.** Spans with a type: `task` (the root in logs), `llm`, `function`, `tool`, `eval`
  (root in experiments), `score`, `classifier`. Each span carries input, output, metadata, metrics and
  scores. **Logs** are production. **Experiments** are offline eval runs with the same span shapes.
- **Metrics.** Duration, `prompt_tokens`, `completion_tokens`, `prompt_cached_tokens`,
  `prompt_cache_creation_tokens` (cache hit rate = cached / prompt), TTFT for streaming.
  `estimated_cost` is computed at query time from `metadata.model` and a pricing registry.
- **Differentiator.** Online scorers run on live logs and write `score` spans, so production traffic
  and offline evals share one schema. It has strong dataset and experiment comparison. Accepts OTLP
  and maps OpenInference.

### W&B Weave
- **Model.** `@weave.op` makes a versioned function (code + inputs + outputs captured). Each
  invocation is a Call (a span). Calls form Traces. Threads/turns group traces into a conversation so
  it can be scored as a whole.
- **Metrics.** Token and cost per call and roll-ups (`query_costs`). `add_cost` sets pricing for
  custom models. Feedback is emoji reactions, notes or structured scores on calls.
- **PII.** `redact_pii=True` runs Presidio before data leaves the process, with lists of fields to
  include or exclude.
- **Differentiator.** Op versioning: every code change to a traced function is tracked, so a trace
  links to the exact code that produced it. Evaluations are first-class objects.

### Pydantic Logfire
- **Model.** General OTel (spans, logs, metrics) with an LLM-aware view for model calls. It is not
  an LLM-only product. Agent, HTTP, DB and app spans all live in one trace.
- **Metrics.** Anthropic/OpenAI instrumentation records the model, token counts and full
  conversation. Everything is queryable with SQL. Dashboards and alerts are built on top.
- **PII.** Regex scrubbing before export is on by default, with `extra_patterns` and a callback to
  allow over-redacted values through. Docs say regexes cannot reliably catch sensitive data in LLM
  output and advise leaving content out instead. `instrument_anthropic` always captures content
  (Pydantic AI has `include_content=False`). Server-side scrubbing works through an OTel Collector
  with `send_to_logfire=False`.
- **Fit.** Very close to Gandalf's stack (Python, Starlette, httpx). It can also export to any OTLP
  backend.

### Traceloop OpenLLMetry
- **What.** Apache-2.0 OTel instrumentations plus a thin SDK (`Traceloop.init()`). Covers Anthropic,
  OpenAI, Bedrock, Gemini, Ollama, and others, plus vector DBs, frameworks and **MCP**. Its
  conventions were contributed to the OTel GenAI semantic conventions.
- **Model.** Spans per LLM call, plus `@workflow`, `@task`, `@agent`, `@tool` decorators for app
  structure. Association properties (user, session) propagate down the trace.
- **Destinations.** 24+ backends (Datadog, Honeycomb, Grafana, New Relic, Sentry, an OTel Collector,
  and others). Use `disable_batch=True` for local runs. It no longer sends its own telemetry
  (v0.49.2+).

### Datadog LLM Observability
- **Model.** Seven span kinds: llm, workflow, agent (these three can be roots), tool, task,
  embedding, retrieval. Spans carry name, duration, error, inputs/outputs, metadata, metrics and tags.
  Spans are grouped by app (`ml_app`) and session.
- **Metrics.** The most complete published list: tokens split into input/output/total/reasoning/
  cache_read/cache_write/non_cached, a matching cost metric for each (in nanodollars), span and trace
  duration, **TTFT**, **time per output token**, span/trace errors, span/trace counts. Tool calls are
  counted by filtering spans on kind.
- **Evals.** Managed quality evaluators (failure to answer, topic relevance), intent clustering
  ("Patterns"), security checks (prompt injection, the Sensitive Data Scanner redacts PII), and
  custom evals sent through the API. "Insights" finds cost and reliability problems automatically.
- **Fit.** SaaS, priced per LLM span. Supports the OTel GenAI semconv natively. Too heavy for a
  personal agent, but its metric list is a good checklist.

## Common denominator (every product tracks these)

1. **Trace → span tree** with ids, parent ids, start/end time, status/error, and exception details.
2. **Span kind**: at least llm vs tool vs generic step. Most also have agent and retrieval kinds.
3. **LLM call attributes**: provider, requested and returned model, parameters (temperature, max
   tokens), finish/stop reason.
4. **Token usage split by type**: input, output, and increasingly cache read, cache write and
   reasoning, kept in buckets that do not overlap.
5. **Cost**: computed from a model price table (versioned, matched by regex or name) or reported
   by the caller. Broken down by input/output/cache.
6. **Latency**: per span and per trace. TTFT (and sometimes tokens/sec or TPOT) for streaming.
7. **Errors**: rate and type (rate limit, timeout, provider error, tool exception).
8. **Session/thread id and user id** to group traces into conversations and attribute cost.
9. **Tags/metadata**: environment, release/version, feature, free-form key/values for filtering.
10. **Input/output content**: messages, tool arguments and results. Always with a way to mask or
    turn off.
11. **Scores/feedback** attached afterwards (human thumbs, annotations, automated evals).
12. **Dashboards**: cost, tokens, latency, errors over time, broken down by model and by user or
    session.

## Worth copying for Gandalf

- **Usage buckets that do not overlap** (Langfuse) plus **cost stored at write time with the price
  version** (Langfuse: price changes leave past data alone). Then cost totals never double-count
  cached tokens, and history stays stable when prices change.
- **Datadog's metric list** as a checklist: tokens and cost per bucket, TTFT, time per output token,
  span/trace error.
- **Session/conversation view** (Phoenix, LangSmith threads, Weave threads): replay a conversation
  turn by turn with tool calls inline. Gandalf already has threads; give trace ids the thread id.
- **Helicone's session path** (`/turn/tool/browser.click`): a cheap way to show where in the agent a
  cost or failure happened, even in a flat log.
- **Feedback as a score on a trace** (all products): a thumbs up/down in the web app writes a score
  row joined to the trace id.
- **Evals on live traces** (Braintrust online scorers, Langfuse evaluators, Datadog managed evals):
  scorers run asynchronously over stored traces and write score spans/rows. Start with simple ones
  (tool error, loop length, task finished?).
- **Prompt/version linkage** (Langfuse prompts, Weave op versioning): record a hash of the system
  prompt + tool list + git sha on each trace, so regressions can be tied to a change.
- **Content capture switch + masking hook at export** (Langfuse `mask_otel_spans`, OpenInference
  hide flags, Helicone omit): metrics always, content optional, secrets always masked.
- **Datasets from traces** (Braintrust, LangSmith, Langfuse): promote an interesting trace to a test
  case. Gandalf's fixtures could be seeded this way.
- **SQL over telemetry** (Logfire): a local SQLite/DuckDB store lets the owner ask any question
  without building a dashboard for each one.

## What this means for Gandalf

1. **Instrument once, in OTel GenAI semconv terms.** One `invoke_agent` span per turn, a `chat`
   span per model call (Claude/OpenAI/DeepSeek), an `execute_tool` span per MCP or native tool,
   and child spans for Playwright actions. Set `gen_ai.provider.name`, `gen_ai.request.model`,
   `gen_ai.response.model`, `gen_ai.usage.input_tokens` / `output_tokens`, cache and reasoning
   counts, finish reasons, and `gen_ai.conversation.id` = Gandalf thread id. This shape loads into
   Langfuse, Phoenix, Logfire, Datadog or Braintrust without changes.
2. **Do usage and cost ourselves, in the mind adapters.** Each provider reports cache and reasoning
   tokens differently (Anthropic: cache_creation/cache_read separate from input; OpenAI: cached
   tokens included in prompt tokens; DeepSeek: cache hit/miss). Normalize to buckets that do not
   overlap in `minds/`, price them from a small versioned table, and store cost on the span.
3. **Measure TTFT and output tokens/sec** in the streaming path. Every serious product shows them.
4. **Content stays local by default.** A `capture_content` setting, plus an export-time masker that
   always removes Strong Box values and anything that looks like a secret, before data reaches any
   exporter.
5. **Local first, backend optional.** Write spans to a local store (SQLite) for a built-in "usage"
   page. Optionally add an OTLP exporter so the owner can point it at a self-hosted Phoenix (one
   container) or Langfuse when they want rich UIs, evals and prompt management.
6. **Add scores early**: thumbs up/down in the web app, plus automatic scores (turn finished without
   error, number of tool calls, retries). These are cheap and make later evals possible.
7. **Skip Helicone-style proxying.** Gandalf talks to three providers and has many non-LLM steps.
   Proxying would only see the LLM calls.

## Sources

- Langfuse data model: https://langfuse.com/docs/observability/data-model
- Langfuse token and cost tracking: https://langfuse.com/docs/observability/features/token-and-cost-tracking
- Langfuse masking: https://langfuse.com/docs/observability/features/masking
- Langfuse self-hosting: https://langfuse.com/self-hosting
- Langfuse open source handbook: https://langfuse.com/handbook/chapters/open-source
- LangSmith observability concepts: https://docs.langchain.com/langsmith/observability-concepts
- LangSmith cost tracking: https://docs.langchain.com/langsmith/cost-tracking
- LangSmith self-host egress: https://docs.langchain.com/langsmith/self-host-egress
- Phoenix tracing overview: https://arize.com/docs/phoenix/tracing/llm-traces
- OpenInference span kinds: https://arize.com/docs/phoenix/tracing/concepts-tracing/otel-openinference/span-kinds
- OpenInference semantic conventions: https://raw.githubusercontent.com/Arize-ai/openinference/main/spec/semantic_conventions.md
- Phoenix license: https://arize.com/docs/phoenix/self-hosting/license
- Helicone quick start: https://docs.helicone.ai/getting-started/quick-start
- Helicone sessions: https://docs.helicone.ai/features/sessions
- Helicone custom properties: https://docs.helicone.ai/features/advanced-usage/custom-properties
- Helicone omit logs: https://docs.helicone.ai/features/advanced-usage/omit-logs
- Braintrust traces: https://docs.braintrust.dev/guides/traces
- Braintrust cache-hit-rate metrics: https://braintrust.dev/docs/kb/ui-cache-hit-rate-shows-zero-with-raw-metrics
- Braintrust TTFT: https://www.braintrust.dev/encyclopedia/time-to-first-token-ttft
- W&B Weave tracing: https://docs.coreweave.com/weave/guides/tracking/tracing
- W&B Weave PII redaction: https://docs.wandb.ai/weave/guides/tracking/redact-pii
- W&B Weave online monitoring (costs, feedback): https://docs.wandb.ai/weave/cookbooks/online_monitoring
- Pydantic Logfire docs: https://pydantic.dev/docs/logfire/
- Logfire scrubbing: https://pydantic.dev/docs/logfire/instrument/python/scrubbing/
- Logfire LLM content capture: https://pydantic.dev/docs/logfire/instrument/python/llm-content-capture/
- Logfire Anthropic integration: https://pydantic.dev/docs/logfire/integrations/llms/anthropic/
- OpenLLMetry repository: https://github.com/traceloop/openllmetry
- Datadog LLM Observability overview: https://docs.datadoghq.com/llm_observability/
- Datadog terms and span kinds: https://docs.datadoghq.com/llm_observability/terms/
- Datadog LLM Observability metrics: https://docs.datadoghq.com/llm_observability/monitoring/metrics/
- OTel GenAI semantic conventions (moved repo): https://github.com/open-telemetry/semantic-conventions-genai
