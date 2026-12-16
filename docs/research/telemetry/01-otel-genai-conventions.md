# 01 - OpenTelemetry GenAI conventions and provider usage fields

Researched 2026-12-15. Primary sources only: the OpenTelemetry GenAI semantic-conventions
repository (cloned at commit `c88deb2`, the day of writing), the Anthropic API docs on
platform.claude.com, the generated `openai-python` types, and the OpenAI and DeepSeek guides.
Anything not verified against a primary source is marked **(unverified)**.

## Summary

- **The GenAI conventions moved.** The pages under opentelemetry.io/docs/specs/semconv/gen-ai/
  now just point to a new repository, `open-telemetry/semantic-conventions-genai`. Its first
  standalone release, **v0.1.0**, shipped on 2026-11-21 and builds on core semconv v1.45.0. Every
  signal is still **Development** (experimental), and names changed a lot between core v1.41 and v0.1.0.
- **Spans:** the conventions define `chat {model}` (kind CLIENT) for each model call,
  `execute_tool {tool}` (INTERNAL) for each tool run, and `invoke_agent {agent}` (INTERNAL, in
  process) for an agent run. `create_agent` is CLIENT. All of them carry `gen_ai.operation.name`
  and `gen_ai.provider.name`. (`gen_ai.system` is deprecated.)
- **Tokens:** `gen_ai.usage.input_tokens` **includes** cache reads and cache writes. Cache reads,
  cache writes and reasoning tokens get their own subset attributes. Anthropic's raw
  `usage.input_tokens` **excludes** cached tokens, so you have to add them back. OpenAI's
  already includes them.
- **Metrics:** the old `gen_ai.client.token.usage` histogram (with `gen_ai.token.type`) and the
  catch-all `gen_ai.client.operation.duration` were replaced. v0.1.0 has separate **counters**
  for total usage, `gen_ai.client.inference.usage.{input,output,cache_read.input,cache_write.input,reasoning.output}_tokens`,
  **histograms** for per-call distributions, and dedicated duration, time-to-first-chunk and
  time-per-chunk histograms.
- **Content** (prompts, responses, tool arguments and results) is opt-in. It is recorded as
  structured attributes on spans, or on a `gen_ai.client.inference.operation.details` event, and
  is controlled by `OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT`. The per-message log events of
  earlier versions are gone.

---

## 1. Spans

### 1.1 Span types (v0.1.0)

| Span type (registry id) | `gen_ai.operation.name` | Span name (first one whose attributes are all available) | Kind |
|---|---|---|---|
| `gen_ai.client.inference` | `chat`, `generate_content`, `text_completion`, `realtime_inference` | `{operation} {gen_ai.request.model}`, otherwise `{operation}` | CLIENT (INTERNAL no longer allowed) |
| `gen_ai.client.embeddings` | `embeddings` | `{operation} {model}` | CLIENT |
| `gen_ai.execute_tool` | `execute_tool` | `execute_tool {gen_ai.tool.name}` (frameworks may use their own format) | INTERNAL |
| `gen_ai.invoke_agent.internal` (in-process agent or workflow) | `invoke_agent` (the LLM drives the flow), `invoke_workflow` (the app drives it), `invoke_{entrypoint}` such as `invoke_runner` | `{operation} {gen_ai.agent.name}`, otherwise `{operation}` | INTERNAL |
| `gen_ai.client.invoke_agent` (remote agent service) | `invoke_agent` | `{operation} {agent.name}` | CLIENT |
| create agent | `create_agent` | `create_agent {agent.name}` | CLIENT |
| plan | `plan` | `plan ...` | INTERNAL |
| Specialised tool spans | `execute_tool` | agent-as-tool (adds `gen_ai.transfer.mode` / `.target.name`); skill load and skill read (add `gen_ai.skill.name`, `.description`, `.source.uri`) | INTERNAL |

Other well-known values of `gen_ai.operation.name` are `fetch_response`, `retrieval`, the
memory operations (`create_memory`, `search_memory`, `update_memory`, `upsert_memory`,
`delete_memory`, and the `*_memory_store` variants), and `user_speech`.

**Well-known values of `gen_ai.provider.name`:** `anthropic`, `openai`, **`deepseek`**,
`aws.bedrock`, `azure.ai.openai`, `azure.ai.inference`, `gcp.gemini`, `gcp.vertex_ai`,
`gcp.gen_ai`, `cohere`, `groq`, `mistral` (renamed from `mistral_ai`), `moonshot_ai`, `ollama`,
`perplexity`, `x_ai`, `ibm.watsonx.ai`. Core semconv v1.41 marks `gen_ai.system` as deprecated
and replaced by `gen_ai.provider.name`.

### 1.2 Inference span attributes (`gen_ai.client.inference`)

| Attribute | Type | Requirement | Notes |
|---|---|---|---|
| `gen_ai.operation.name` | string | Required | `chat` for Messages, Chat Completions and Responses |
| `gen_ai.provider.name` | string | Required | Set it when the span is created |
| `error.type` | string | Cond. required (on error) | Low-cardinality: a provider error code or exception class |
| `gen_ai.conversation.id` | string | Cond. required (if readily available) | The spec says SHOULD NOT invent one (no UUID, trace id or content hash as a fallback). An app that manages history MAY add its own id |
| `gen_ai.request.model` | string | Cond. required | The exact model id sent |
| `gen_ai.output.type` | string | Cond. required | `text`, `json`, `image`, `speech` |
| `gen_ai.request.stream` | bool | Cond. required (only if streaming) | |
| `gen_ai.request.service_tier` / `gen_ai.response.service_tier` | string | Cond. required | Replaces `openai.*.service_tier`. Anthropic: `usage.service_tier` |
| `gen_ai.request.seed`, `.choice.count`, `.top_k` (int) | | Cond. required | |
| `gen_ai.prompt.name`, `gen_ai.prompt.version` | string | Cond. required | Named prompt templates |
| `gen_ai.request.max_tokens`, `.temperature`, `.top_p`, `.frequency_penalty`, `.presence_penalty`, `.stop_sequences` | | Recommended | |
| `gen_ai.request.reasoning.level` | string | Recommended | The exact effort string sent, such as `low` or `high` |
| `gen_ai.request.previous_response.id` | string | Recommended | OpenAI `previous_response_id` |
| `gen_ai.conversation.compacted` | bool | Recommended | Set only to `true`, and only when compaction is known to have happened |
| `gen_ai.response.id`, `gen_ai.response.model` | string | Recommended | `response.model` can differ from the requested model (Claude fallbacks) |
| `gen_ai.response.finish_reasons` | string[] | Recommended | One per choice. The provider's own value, plus `interrupted` (caller closed the stream) and `error` |
| `gen_ai.response.time_to_first_chunk` | double (s) | Recommended (streaming) | Measured from operation start, **including auth, retries and backoff**. Chunks with no content (usage only, pings) do not count |
| `gen_ai.usage.input_tokens` | int | Recommended | **Includes cached tokens and all modalities.** Use the billed count when a provider reports both billed and consumed |
| `gen_ai.usage.output_tokens` | int | Recommended | **Includes reasoning tokens** |
| `gen_ai.usage.cache_read.input_tokens` | int | Recommended (if available and non-zero) | Subset of input_tokens |
| `gen_ai.usage.cache_write.input_tokens` | int | same | Subset of input_tokens. Renamed from `cache_creation.input_tokens` |
| `gen_ai.usage.reasoning.output_tokens` | int | same | Subset of output_tokens |
| `gen_ai.usage.{text,image,audio}.{input,output}_tokens`, `gen_ai.usage.{text,image,audio}.cache_read.input_tokens` | int | same | Breakdown by modality |
| `server.address`, `server.port` | | Recommended / cond. | |
| `gen_ai.input.messages`, `gen_ai.output.messages`, `gen_ai.system_instructions`, `gen_ai.tool.definitions`, `gen_ai.prompt.variables` | any (structured) | **Opt-In** | Must follow the JSON schemas. Record as AnyValue maps, not JSON strings |
| `*_ref` variants (`gen_ai.input.messages_ref`, ...) | string URI | Opt-In | Pointers to externally stored content |

Streaming: the span ends when the stream completes, fails or is closed. Record the usage
reported up to that point exactly once, even if the counts are partial.

### 1.3 Tool span attributes (`gen_ai.execute_tool`)

| Attribute | Requirement | Notes |
|---|---|---|
| `gen_ai.operation.name` = `execute_tool` | Required | |
| `gen_ai.tool.name` | Required | |
| `error.type` | Cond. required | Set it, plus span status Error, when the tool **result** says it failed (MCP `isError` gives `_OTHER`) |
| `gen_ai.tool.call.id` | Cond. required | The id the model supplied (`toolu_...`, `call_...`) |
| `gen_ai.agent.name`, `gen_ai.conversation.id` | Cond. required | |
| `gen_ai.tool.description`, `gen_ai.tool.type` (`function`, `extension`, `datastore`) | Recommended | |
| `gen_ai.tool.call.arguments`, `gen_ai.tool.call.result` | **Opt-In** | Content |

The repo also has a separate **MCP** convention (`docs/gen-ai/mcp.md`) with `mcp.*` attributes,
MCP client and server operation-duration metrics, and session-duration metrics. We did not
summarise it here.

### 1.4 Agent span (`gen_ai.invoke_agent.internal`)

Its attributes are `gen_ai.operation.name` (required), `error.type`, `gen_ai.agent.name`
(low-cardinality, not a framework type name), `gen_ai.agent.description`,
`gen_ai.agent.invocation.root` (true only on the outermost invocation), `gen_ai.conversation.id`,
`gen_ai.request.model`, the request parameters, `gen_ai.response.finish_reasons`,
`gen_ai.usage.input_tokens` and `gen_ai.usage.output_tokens` (totals for the whole run), plus
the opt-in content attributes. Cache-token attributes were **removed** from this span. Read them
from the inference spans.

**Avoid double counting.** The repo README warns against summing `gen_ai.usage.*` over every
span. Filter by `gen_ai.operation.name in (chat, generate_content, text_completion, realtime_inference)`,
because agent spans and inference spans report the same tokens. Better still, use the metrics,
which sampling does not affect.

---

## 2. Metrics

| Metric | Instrument | Unit | Bucket advice | Key attributes |
|---|---|---|---|---|
| `gen_ai.client.inference.duration` | Histogram | s | `[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10, 30, 60]` | operation.name, provider.name (req); error.type, agent.name, request.model, server.port (cond); response.model, response.service_tier, server.address |
| `gen_ai.client.inference.time_to_first_chunk` | Histogram | s | same as above | streaming calls only |
| `gen_ai.client.inference.time_per_output_chunk` | Histogram | s | same as above | One value per chunk after the first, measured from the end of the previous chunk |
| `gen_ai.client.inference.usage.input_tokens` | **Counter** | `{token}` | n/a | Includes cached tokens. Split by `gen_ai.token.modality` (text, image, audio, unknown). Has `error.type` |
| `gen_ai.client.inference.usage.output_tokens` | Counter | `{token}` | n/a | Includes reasoning |
| `gen_ai.client.inference.usage.cache_read.input_tokens` | Counter | `{token}` | n/a | Subset of input |
| `gen_ai.client.inference.usage.cache_write.input_tokens` | Counter | `{token}` | n/a | Subset of input |
| `gen_ai.client.inference.usage.reasoning.output_tokens` | Counter | `{token}` | n/a | Subset of output, no modality split |
| `gen_ai.client.inference.operation.input_tokens` | Histogram | `{token}` | `[1, 4, 16, 64, 256, 1024, 4096, 16384, 65536, 262144, 1048576, 4194304, 16777216, 67108864]` | One value per call, failed calls included (record 0 if there is no usage) |
| `gen_ai.client.inference.operation.output_tokens` | Histogram | `{token}` | same as above | The spec says use these for p95/p99 and outliers, **not** for totals or cost |
| `gen_ai.execute_tool.duration` | Histogram | s | `[0.01 ... 60]` (same as inference) | tool.name, error.type |
| `gen_ai.invoke_agent.duration` | Histogram | s | `[0.1, 0.25, 0.5, 1, 2.5, 5, 10, 30, 60, 120, 300, 600, 1800, 3600, 7200, 21600, 43200, 86400]` | agent.name, invocation.root |
| `gen_ai.invoke_agent.inference_calls` | Histogram | `{inference_call}` | (not captured) | Model calls per agent run |
| `gen_ai.invoke_agent.tool_calls` | Histogram | `{tool_call}` | (not captured) | Tool calls per agent run |
| `gen_ai.client.invoke_agent.duration` | Histogram | s | same as invoke_agent | remote agents |
| `gen_ai.client.embeddings.duration`, `gen_ai.client.embeddings.operation.input_tokens` | Histogram | s / `{token}` | | embeddings |
| `gen_ai.client.operation.duration` | Histogram | s | `[0.01 ... 60]` | **Now covers only** create_agent, fetch_response and the memory operations |
| `gen_ai.server.request.duration` | Histogram | s | `[0.01 ... 60]` | model **servers** only |
| `gen_ai.server.time_to_first_token` | Histogram | s | `[0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10]` | server side, includes queueing and prefill |
| `gen_ai.server.time_per_output_token` | Histogram | s | `[0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1]` | (duration - TTFT) / output tokens |

The `gen_ai.server.*` metrics are for people who run model servers. A client such as Gandalf
uses the `gen_ai.client.*` metrics.

**Legacy names you will still see.** Core semconv up to v1.41, and most instrumentation
libraries shipped before v0.1.0, emit `gen_ai.client.token.usage` (a histogram with
`gen_ai.token.type` = `input` or `output`, using the same power-of-4 buckets),
`gen_ai.client.operation.duration` for every operation, and
`gen_ai.client.operation.time_to_first_chunk` and `gen_ai.client.operation.time_per_output_chunk`.
Older Python contrib instrumentations used `OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental`
to switch to newer names **(unverified for current releases)**. The new repo removed that
transition guidance for v1.36 and earlier.

---

## 3. Events and content capture

| Event | Severity | Purpose |
|---|---|---|
| `gen_ai.client.inference.operation.details` | DEBUG (5) | Carries the same attributes as the inference span, including opt-in content. Use it to put content in logs instead of on spans |
| `gen_ai.client.inference.exception` (and `.embeddings.` / `.invoke_agent.` variants) | WARN (13) | The exception that made the operation fail |
| `gen_ai.evaluation.result` | | `gen_ai.evaluation.name`, `.score.value`, `.score.label`, `.explanation`, parented to the evaluated span or linked by `gen_ai.response.id` |

**Content capture rules:**
- Content is off by default. The env var is `OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT`, with
  values `NO_CONTENT` (the default, and the fallback for invalid values), `SPAN_ONLY`,
  `EVENT_ONLY` and `SPAN_AND_EVENT`. It gates `gen_ai.input.messages`, `.output.messages`,
  `.system_instructions`, `.tool.definitions`, `.tool.call.arguments`, `.tool.call.result`,
  `.prompt.variables`, `.retrieval.query.text`, `.memory.query.text` and `.memory.records`.
- The values are structured: `[{role, parts:[{type:"text"|"tool_call"|"tool_call_response"|"blob"|..., ...}]}]`,
  following JSON schemas in `model/gen-ai/*.json`. Omit fields that have no value rather than
  writing null. Undocumented part types use `type: "_OTHER"` plus `type_original`.
- External storage is the pattern recommended for production. A completion hook uploads the
  content and records a `*_ref` URI. The env vars are `OTEL_INSTRUMENTATION_GENAI_CONTENT_HOOK`,
  `..._UPLOAD_BASE_PATH` (a local directory or `s3://`, `gs://`, `az://`), `..._UPLOAD_FORMAT`
  (`json` or `jsonl`) and `..._UPLOAD_MAX_QUEUE_SIZE` (default 20).
- Stability: everything in the repo is **Development**, and the schema URL is still "TODO".
  Expect breaking renames. Pin the version of the conventions you code against.

---

## 4. Provider usage fields

### 4.1 Anthropic Messages API: the `usage` object

| Field | Meaning |
|---|---|
| `input_tokens` | Input tokens **after the last cache breakpoint** (uncached). The docs say total input = `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` |
| `cache_creation_input_tokens` | Tokens written to the cache |
| `cache_creation.ephemeral_5m_input_tokens` / `.ephemeral_1h_input_tokens` | Cache writes split by TTL (the 1h write is priced higher) |
| `cache_read_input_tokens` | Tokens read from the cache |
| `output_tokens` | All output, thinking included. This is the authoritative billed total |
| `output_tokens_details.thinking_tokens` | Reasoning tokens (raw, not the summarised text). Always <= output_tokens |
| `server_tool_use.web_search_requests`, `.web_fetch_requests` (the pricing page also shows `code_execution_requests`) | Server-tool call counts. Web search is billed per call |
| `service_tier` | `standard`, `priority` or `batch` |
| `inference_geo` | Where inference ran (`us` costs 1.1x) |
| `speed` | `standard` or `fast` |
| `iterations` | Per-model-call breakdown (fallbacks, server tools). Beta, and not listed in the GA response schema **(partly unverified)** |

- **`stop_reason` values:** `end_turn`, `max_tokens`, `stop_sequence`, `tool_use`,
  `pause_turn`, `refusal` (with `stop_details.category`), and `model_context_window_exceeded`.
- **Streaming:** `message_start` carries the initial usage. Every `message_delta.usage` field is
  **cumulative**, so take the last value and do not sum the deltas.
- Server tools can make one request run several model calls, so `output_tokens` can exceed
  `max_tokens`.
- **OTel mapping** (per `docs/gen-ai/anthropic.md`):
  `gen_ai.usage.input_tokens = input_tokens + cache_read_input_tokens + cache_creation_input_tokens`.
  `reasoning.output_tokens` comes from `output_tokens_details.thinking_tokens`.

**Token counting:** `POST /v1/messages/count_tokens` (`client.messages.count_tokens`) accepts the
same body as a Messages request (system, tools, base64 images and PDFs, thinking) and returns
`{input_tokens}`.
- It is free, with its own RPM limit (5k, 10k or 20k by tier).
- The result is an **estimate**. It may include tokens the system adds that are not billed, and
  it ignores caching.
- It rejects server tools, the MCP connector, and url- or file-sourced images and documents.
- Counts depend on the model. Claude 4.7 and later use a tokenizer that produces about 30% more
  tokens.

**Context windows:**
- 1M tokens (the default, no beta header) on Fable 5, 5.1 and 5.2, the Mythos models, Opus 4.6
  through 5.5, Sonnet 4.6, 5 and 5.5, and Haiku 5.5. Other models have 200k. Maximum output is 128k.
- Read the window from the Models API: `client.models.retrieve(id).max_input_tokens`. There is
  no `context_window` field.
- Everything counts toward the window: system, tools, messages, tool results, images, and the
  turn's output including thinking. Cached tokens still occupy the window.
- On newer models (Opus 4.5 and later, Sonnet 4.6 and later, Haiku 5.5, Fable and Mythos), thinking blocks from earlier turns are
  **kept** and count as input. Older models strip them.
- Overflow: if the input alone is too big, the API returns 400 "prompt is too long". If input
  plus `max_tokens` is too big, the request is accepted, and if generation then reaches the
  window, it stops with `stop_reason: model_context_window_exceeded` (Claude 4.5 and later).
- Only Sonnet 4.5 and Haiku 4.5 get the in-context token-budget tags ("context awareness").

### 4.2 OpenAI

| API | Field | Notes |
|---|---|---|
| Chat Completions (`CompletionUsage`) | `prompt_tokens`, `completion_tokens`, `total_tokens` | |
| | `prompt_tokens_details.cached_tokens`, `.cache_write_tokens`, `.audio_tokens`, `.image_tokens`, `.text_tokens` | |
| | `completion_tokens_details.reasoning_tokens`, `.audio_tokens`, `.text_tokens`, `.accepted_prediction_tokens`, `.rejected_prediction_tokens` | Rejected prediction tokens still count toward billing and the context window |
| Responses (`ResponseUsage`) | `input_tokens`, `output_tokens`, `total_tokens` | |
| | `input_tokens_details.cached_tokens`, `.cache_write_tokens`, `.cache_write_tokens_details.ttl_30m_tokens` / `.ttl_12h_tokens` | |
| | `output_tokens_details.reasoning_tokens` | |

- Cached tokens are **included** in `input_tokens` / `prompt_tokens`. Per OpenAI's caching
  guide, uncached input = `input_tokens - cached_tokens - cache_write_tokens`.
- Reasoning tokens are included in output.
- The OTel mapping for `openai` is direct: input_tokens maps to input_tokens, and cached_tokens
  maps to `cache_read`.
- The guide also says GPT-5.6 and later charge for cache writes (1.25x for the 30-minute TTL,
  2.5x for 12h) and bill cache reads at 0.1x, or 0.05x on some models. Earlier models have no
  write charge. **(Read through a summarising fetch. Confirm on the OpenAI pricing page before
  hard-coding.)**

### 4.3 DeepSeek (OpenAI-compatible Chat Completions)

- The usage object adds `prompt_cache_hit_tokens` and `prompt_cache_miss_tokens` alongside the
  standard `prompt_tokens`, `completion_tokens` and `total_tokens`.
- The guide does not say outright that hit + miss = `prompt_tokens`, though that is the obvious
  reading **(unverified)**.
- The OTel mapping is `cache_read = prompt_cache_hit_tokens` and `provider.name = deepseek`.
- Whether reasoning models return `completion_tokens_details.reasoning_tokens` is **unverified**.

---

## 5. Computing "context window used %" correctly

For one model call:

```
context_used = (all input tokens of this call) + output_tokens of this call
  Anthropic:  input_tokens + cache_read_input_tokens + cache_creation_input_tokens
  OpenAI:     input_tokens            (prompt_tokens on Chat Completions; cached already included)
  DeepSeek:   prompt_tokens
pct = context_used / max_input_tokens(model)
```

- Measure occupancy from the **latest** call in the loop. Each call resends the whole history,
  so summing input across the calls of a turn gives cumulative *spend*, not occupancy. Track two
  numbers: `context_tokens` (a gauge) and `tokens_spent` (a counter).
- Add `output_tokens`, because this turn's output becomes the next call's input. Before
  sending, the projected peak is `count_tokens(request) + max_tokens`. This is what triggers
  `model_context_window_exceeded`.
- On models that keep earlier thinking blocks, those blocks are part of the input and are
  already in the reported numbers. Do not try to estimate them separately.
- Never use `tiktoken` for Claude. Use `count_tokens`, or better, the actual `usage` from the
  last response.
- Read the window from the Models API (`max_input_tokens`) rather than hard-coding 1M or 200k.
  For OpenAI and DeepSeek, keep a small table, because their model endpoints may not expose the
  window **(unverified)**.
- Prompt caching changes **cost**, not occupancy.

## 6. Computing cost from tokens

Anthropic (prices per MTok from the pricing page; `b` = base input price, `o` = output price):

```
cost = input_tokens*b
     + ephemeral_5m_input_tokens*1.25*b + ephemeral_1h_input_tokens*2*b
     + cache_read_input_tokens*hit_mult*b
     + output_tokens*o                                  (thinking included)
     + web_search_requests*$0.01
then x1.1 if inference_geo == "us" (Claude 4.6+), x0.5 for batch; fast mode replaces b and o
```

| Model | b | o | hit_mult (cache read price) |
|---|---|---|---|
| claude-opus-5-5 | $4 | $20 | 0.05 ($0.20) |
| claude-sonnet-5-5 | $2 | $10 | 0.05 ($0.10) |
| claude-haiku-5-5 | $0.10 (prompts over 100k: $0.50) | $0.50 ($2.50) | 0.1 |
| claude-fable-5-2 | $8 | $40 | 0.025 ($0.20) |
| claude-opus-5 / 4.8 / 4.7 / 4.6 | $5 | $25 | 0.1 |
| claude-sonnet-4-6 | $3 | $15 | 0.1 |

- Fast mode prices: Opus 5.5 $8/$40, Fable 5.2 $16/$80. Cache multipliers stack on top of them.
- Haiku 5.5's tier depends on the request's whole prompt, cache reads and writes included.
- Using a single "cache write" price undercharges 1h writes, so use the `cache_creation`
  breakdown when it is present.
- Web fetch costs only tokens. Code execution is free alongside the web tools, otherwise billed
  per container-hour.

OpenAI: `(input - cached - cache_write)*in + cached*cached_rate + cache_write*write_rate + output*out`.
Reasoning is already inside output.

DeepSeek: `hit*hit_price + miss*miss_price + completion*out`.

Keep the price table in one data file with an "as of" date. Prices change often: Sonnet 5's
planned increase was cancelled, and Opus 5.5 cut cache reads to 0.05x.

---

## What this means for Gandalf

- **Instrument by hand around `Mind.ask`.** `minds/claude.py` uses `AsyncAnthropic`
  `messages.create`, `minds/gpt.py` uses `responses.parse`, and `minds/deepseek.py` uses
  `chat.completions.create`. Emit one `chat {model}` CLIENT span per call with
  `gen_ai.provider.name` set to `anthropic`, `openai` or `deepseek`.
- **Normalise usage into one record per call.** Use the v0.1.0 meanings: input includes cached,
  output includes reasoning, plus the cache_read, cache_write and reasoning subsets. Keep the
  Anthropic 5m/1h split and `server_tool_use` as `anthropic.*` extras.
- **Anthropic's `input_tokens` needs the cache fields added back.** Mapping it directly
  under-reports input heavily once caching works. Add the cache fields for both the OTel value
  and the context % (section 5).
- **Claude `fallbacks="default"` is on.** Record `gen_ai.response.model` (it may differ from
  `request.model`) and price the call at the model that served it. `stop_reason: refusal` should
  become `finish_reasons=["refusal"]` plus a counter.
- **Each agent turn:** one `invoke_agent gandalf` INTERNAL span (with `invocation.root=true`
  and `gen_ai.conversation.id` set to Gandalf's own chat id, which the spec explicitly allows),
  with children `chat ...` and `execute_tool {name}`. Tools from MCP servers can also carry the
  MCP attributes. Playwright actions are the tool span's children.
- **Metrics to emit:**
  - the five `gen_ai.client.inference.usage.*` counters, which are the source of truth for spend;
  - the two `operation.*_token` histograms with the advised buckets;
  - `inference.duration`, `time_to_first_chunk` and `time_per_output_chunk` once streaming
    exists;
  - `execute_tool.duration`;
  - `invoke_agent.duration`, `.inference_calls` and `.tool_calls`.
  Add a Gandalf-specific gauge, `gandalf.context.used_ratio`, computed per call (not in the
  spec), and a `gandalf.cost.usd` counter.
- **Content:** keep the default `NO_CONTENT`, and honour `OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT`.
  Gandalf handles mail and Strong Box secrets, so if prompts are kept at all, the
  external-storage hook (local `*_ref` files) is the safer pattern.
- **Anthropic SDK tracing.** The Anthropic SDK can emit its own `anthropic.messages.create`
  spans (beta). If enabled, do not also sum tokens from Gandalf's own `chat` span for the same
  call.
- **Pin to semconv-genai v0.1.0** in a constant. Development status means renames are likely.
  Off-the-shelf instrumentors may still emit `gen_ai.client.token.usage` / `gen_ai.system`.

## Sources

- OTel GenAI semconv repo: https://github.com/open-telemetry/semantic-conventions-genai (commit c88deb2; v0.1.0 released 2026-11-21)
  - Inference: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/client-inference.md
  - Token metrics: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-token-metrics.md
  - Other metrics: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-metrics.md
  - Tool spans: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/execute-tool.md
  - Agent spans: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md
  - Events: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-events.md
  - Anthropic mapping: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/anthropic.md
  - OpenAI mapping: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/openai.md
  - Content capture and aggregation: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/README.md
  - Changelog: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/CHANGELOG.md
- Old location (now a redirect notice): https://opentelemetry.io/docs/specs/semconv/gen-ai/
- Core semconv v1.41 registry (`gen_ai.system` deprecated, `gen_ai.token.type`): https://github.com/open-telemetry/semantic-conventions/blob/v1.41.0/docs/registry/attributes/gen-ai.md
- Anthropic Messages API (usage, stop_reason): https://platform.claude.com/docs/en/api/messages/create
- Anthropic pricing: https://platform.claude.com/docs/en/about-claude/pricing
- Anthropic token counting: https://platform.claude.com/docs/en/build-with-claude/token-counting
- Anthropic context windows: https://platform.claude.com/docs/en/build-with-claude/context-windows
- OpenAI usage types (generated from the OpenAPI spec): https://github.com/openai/openai-python/blob/main/src/openai/types/completion_usage.py and https://github.com/openai/openai-python/blob/main/src/openai/types/responses/response_usage.py
- OpenAI prompt caching: https://developers.openai.com/api/docs/guides/prompt-caching
- DeepSeek context caching: https://api-docs.deepseek.com/guides/kv_cache
