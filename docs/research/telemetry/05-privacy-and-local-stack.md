# 05 — Privacy-safe telemetry and the right lightweight stack

Research angle: how to measure everything in Gandalf without leaking the person's mail, documents,
accounts or secrets, and which Python and backend pieces to use. Gathered December 2026.

## Summary

- **The industry default is metadata on, content off.** OTel GenAI instrumentations, OpenLLMetry
  (via a switch), OpenInference (via a switch), Claude Code and the Anthropic SDK all treat prompts,
  completions, tool arguments and tool output as an explicit opt-in. Counts, timings, token usage,
  model names, status and error types are the safe default.
- **The Anthropic Python SDK now emits OTel spans itself** (beta). It uses whatever tracer provider
  the app registers, and defaults to `metadata_only` content mode. Gandalf gets
  `anthropic.messages.create` spans with `gen_ai.usage.*` token counts without any third-party
  instrumentation package, provided `opentelemetry-sdk` is installed and a provider is set.
- **For a single user on one Mac, the right first store is a local SQLite file** next to the existing
  audit log, written by a small in-process module. Gandalf's own web app reads it for the dashboard.
  No Docker, no collector, no extra service. OTel is worth adopting as the *span model and API*, not
  as a mandatory pipeline.
- **The upgrade path is one exporter away**: keep a custom `SpanExporter` that writes to SQLite; later
  add an OTLP exporter pointed at a local Collector, Phoenix, otel-lgtm or Langfuse on the per-user VM.
- **Sampling is mostly unnecessary** at single-user volume. Keep 100% of agent/LLM/tool spans; drop
  or roll up noisy HTTP and health-check spans; cap stored content by size and age instead.

## Privacy rules for Gandalf telemetry

These follow from the sources below (OTel GenAI, Claude Code, Anthropic SDK, VS Code, Mozilla, Apple,
OWASP). They are written as rules the code should enforce, not aspirations.

1. **Content capture is off by default.** No prompt text, model output, mail bodies, document text,
   tool arguments or tool results in telemetry unless a local setting turns it on. Record lengths
   (`prompt_chars`, `result_bytes`) instead, as Claude Code does with `prompt_length`.
2. **Separate the flags, like Claude Code does.** Prompts, assistant responses, tool details (names of
   files, URLs, commands) and tool output are distinct switches. Turning one on must not silently
   turn on the others. A "raw bodies" mode, if ever added, should imply all of them and say so.
3. **Secrets never enter telemetry, in any mode.** Anything from the keychain / Strong Box, API keys,
   cookies, OAuth tokens, passwords, one-time codes and session ids is stripped before a span is
   recorded. OWASP and ASVS treat session tokens as loggable only in irreversible hashed form and
   credentials as never loggable. Enforce this with an allow-list of attribute keys (fail closed), the
   same model as the Collector's redaction processor, plus a value scrubber for token-shaped strings.
4. **Allow-list attributes, do not deny-list them.** A span attribute is stored only if its key is in
   a known set. New attributes need a code change, which acts as Mozilla-style data review in
   miniature (Mozilla requires every new collection to be documented and classified by sensitivity).
5. **Classify every field by sensitivity.** Borrow Mozilla's four tiers: technical (latency, errors),
   interaction (which feature, which tool), activity (which site, which contact, which file) and
   highly sensitive (content, identities). Tiers 1–2 on by default; tier 3 hashed or opt-in; tier 4
   opt-in, local only, short retention.
6. **Hash identifiers with a per-install key.** Contact addresses, domains, file paths, thread ids and
   account names become `HMAC-SHA256(install_key, value)` truncated to ~16 hex chars. The key lives in
   the keychain, so hashes are stable for joins within one install but useless elsewhere. Plain
   unkeyed hashes of emails are reversible by dictionary and should not be used. VS Code's approach
   (hashed machine id, hashed git remotes) is the same idea.
7. **Opaque ids only in exported fields.** The Anthropic SDK warns that `conversation_id` is exported
   in every content mode, and the API drops a `user.id` that contains an email address. Gandalf should
   use random ids (ULIDs) for sessions, turns and users, never names or addresses.
8. **Local only by default.** Telemetry stays on the machine (and later on the person's own VM). No
   network exporter is configured unless the owner sets an endpoint. Apple's model is the strong form
   of this: data stays on-device, has no device id or exact timestamps when it does leave, and is
   opt-in.
9. **Retention limits per tier.** Raw spans: days to weeks. Rollups: months. Content (if enabled):
   hours to a few days. Enforce with a scheduled delete, not a promise. Phoenix and SigNoz both expose
   retention as a first-class setting; Gandalf should too.
10. **Let the owner see exactly what is recorded.** VS Code can trace every telemetry event to a local
    output channel and log file; Apple shows collected analytics entries in Settings. Gandalf's
    telemetry page should show raw recent rows, the active flags and the retention policy.
11. **Telemetry is not the audit log.** The audit log is the complete, append-only record of tool calls
    and approvals and must not be sampled, truncated or expired by telemetry policy. Telemetry may
    reference audit entries by id instead of copying their content.
12. **Do not let config files from untrusted places turn telemetry on.** Claude Code refuses to let a
    repository's settings enable telemetry, choose its destination or capture content. For Gandalf,
    only the owner's own settings (or env) can enable content capture or a remote endpoint.
13. **Exceptions leak content.** Logfire's docs note that hiding content does not remove exception
    messages that quote the input. Record exception *type* and a scrubbed, length-capped message.
14. **Child processes do not inherit telemetry config.** Claude Code does not pass `OTEL_*` variables
    to subprocesses. Gandalf's shell runes and MCP servers should not inherit exporter endpoints or
    capture flags.

### How OTel GenAI handles content

- Message content is not captured unless `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` is set.
  On the newer experimental conventions it takes `span_only`, `event_only` or `span_and_event`.
- The newer conventions put content in `gen_ai.input.messages`, `gen_ai.output.messages` and
  `gen_ai.system_instructions` as JSON strings, enabled by
  `OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental`.
- `opentelemetry-util-genai` adds an **upload hook** (`OTEL_INSTRUMENTATION_GENAI_COMPLETION_HOOK=upload`
  with a base path): content is written to a separate store and the span carries only a reference
  (`gen_ai.input.messages.ref`). This is the pattern to copy if Gandalf ever keeps content: put it in
  a separate, short-lived table or file, and keep only a pointer on the span.
- The GenAI conventions are still in development and moved to their own repository in 2026; attribute
  names can change. Pin versions and keep Gandalf's own attribute names behind one module.

### Anthropic SDK specifics (relevant because Gandalf depends on `anthropic`)

- Default `traces.content_mode` is `metadata_only`; `content` adds prompts and responses
  (env `ANTHROPIC_OPEN_TELEMETRY_TRACES_CONTENT_MODE`). Content per span is capped at 0.75 MB.
- `ANTHROPIC_OPEN_TELEMETRY=false` or `Anthropic(open_telemetry=False)` turns spans off per client.
- The SDK sends W3C `traceparent` (and baggage, if a baggage propagator is registered) to the API.
  Gandalf should register only the trace-context propagator, never put personal data in baggage.
- Token counting: sum `gen_ai.usage.input_tokens` / `output_tokens` on SDK `CLIENT` spans; input
  already includes cache reads/writes. The schema is beta and may change between SDK versions.

## Implementation options (Python)

| Option | Extra deps | Effort | Pros | Cons |
|---|---|---|---|---|
| **Plain stdlib: `logging`/`json` → JSONL** | none | very low | Zero deps; trivially greppable; DuckDB can query it later | No span tree or context propagation unless hand-built; dashboard queries need parsing; rotation and retention are DIY |
| **structlog → JSONL** | `structlog` | low | Nice processors pipeline (a natural place for redaction); contextvars binding works with asyncio | Still logs, not spans; another dep that mostly duplicates stdlib |
| **Direct SQLite writer (own module)** | none (`sqlite3` is stdlib) | low–medium | Queryable at once by the web app; rollups and retention in SQL; one file; matches the audit-log style | Must design schema, batching and WAL; no ecosystem viewers |
| **`opentelemetry-api` + `opentelemetry-sdk` with a custom SQLite `SpanExporter`** | `opentelemetry-api`, `-sdk`, `-semantic-conventions`, `typing-extensions` (small, pure Python) | medium | Standard span model, contextvars-based propagation across `asyncio`; Anthropic SDK spans land in the same trace for free; swap or add OTLP later with no call-site changes | OTel SDK is more API than Gandalf needs; GenAI semconv unstable; metrics/logs SDKs add surface |
| **+ OTLP HTTP exporter** | adds `opentelemetry-exporter-otlp-proto-http`, `opentelemetry-proto`, `protobuf`, `googleapis-common-protos`, `requests` | low (config) | Talks to every backend in the next table | Pulls protobuf and requests; only worth it once a backend exists |
| **+ contrib instrumentations** (`-asgi`/`-starlette`, `-httpx`, `-asyncio`) | one package each, plus `opentelemetry-instrumentation` and `wrapt` | low | Server spans per request for Starlette/uvicorn; client spans for every httpx call; `OTEL_PYTHON_EXCLUDED_URLS` to skip noisy routes | httpx spans record full URLs (may include query strings with personal data) — needs a hook to scrub; asyncio instrumentation is noisy and rarely worth it |
| **OpenLLMetry** (`opentelemetry-instrumentation-anthropic`, `-openai`) | per-provider package + OTel SDK; `traceloop-sdk` if using the wrapper | low | Broad coverage (providers, MCP, frameworks); Apache-2.0 | **Logs prompts and completions by default**; must set `TRACELOOP_TRACE_CONTENT=false`; tool arguments may still be recorded; duplicates the Anthropic SDK's own spans |
| **OpenInference** (`openinference-instrumentation-anthropic`, `-openai`) | per-provider package + `openinference-instrumentation` + OTel SDK | low | `TraceConfig(hide_inputs=..., hide_outputs=...)` and `OPENINFERENCE_HIDE_*` env; native fit with Phoenix | Own attribute schema (not pure GenAI semconv); masking reported inconsistent by some users — verify; duplicates SDK spans |
| **OTel contrib GenAI** (`opentelemetry-instrumentation-genai-openai`) | one package + `opentelemetry-util-genai` | low | Content off by default; follows official conventions; upload hook | Covers OpenAI side only; Anthropic uses its own SDK spans; beta |
| **Pydantic Logfire SDK** | `logfire` (pulls the OTel SDK, OTLP exporter, protobuf, rich, etc.) | low | Polished one-call setup (`instrument_httpx`, `instrument_starlette`, etc.); built-in scrubbing of sensitive patterns; can export to any OTLP endpoint with `send_to_logfire=False` | Heaviest dep tree; docs say `instrument_anthropic`/`instrument_openai` record full conversations with no off switch; product pull toward the hosted SaaS |

Notes on async and web serving:

- OTel Python carries the current span in `contextvars`, so spans nest correctly across `await` and
  `asyncio.create_task` without extra work. Thread pools need explicit context copying.
- For Starlette/uvicorn, the ASGI middleware gives one server span per request (route, status,
  duration). Exclude `/health`, static assets and websocket keep-alives. A hand-written 15-line
  middleware that records the same fields into SQLite is a reasonable no-dependency alternative.
- For httpx, an event hook (`event_hooks={"request": ..., "response": ...}`) can time each call and
  record host + method + status without the path or query, which is the privacy-safe granularity.

## Local backends

| Backend | How to run | Weight | Good for | Trade-offs |
|---|---|---|---|---|
| **SQLite file (Gandalf-owned)** | nothing; stdlib | ~0 | Built-in dashboard, retention in SQL, single file to back up or delete | No trace waterfall viewer unless built; concurrent writers serialized (fine for one process, WAL on) |
| **JSONL + DuckDB** | `duckdb` CLI or Python package on demand | small, on demand | Ad hoc analysis; `read_ndjson` with globs reads rotated files in parallel; DuckDB can `ATTACH` the SQLite file directly | Not a live store; DuckDB as a runtime dep is ~tens of MB |
| **OTel Collector** (contrib binary) | single binary or container, OTLP on 4317/4318 | small | Fan-out, redaction processor (allow-list keys, mask values), tail sampling, file exporter | Another process and YAML; only useful once there are ≥2 destinations |
| **Jaeger v2 all-in-one** | one container, UI on 16686, OTLP 4317/4318 | small | Best quick trace waterfall; built on the Collector | In-memory store by default (lost on restart); traces only, no metrics; Badger for persistence |
| **Arize Phoenix** | `pip install arize-phoenix` then `phoenix serve`, or one container; UI 6006, OTLP HTTP on 6006 and gRPC 4317 | medium (pip pulls many deps — run in its own venv/pipx, not in Gandalf's) | LLM-native trace UI, evals, prompt views; SQLite by default under `~/.phoenix` or `PHOENIX_WORKING_DIR`; retention setting in days | Python service of its own; best with OpenInference attributes; Elastic License 2.0 |
| **Grafana `otel-lgtm`** | `docker run -p 3000:3000 -p 4317:4317 -p 4318:4318 grafana/otel-lgtm` | heavy-ish (Collector + Prometheus + Tempo + Loki + Pyroscope + Grafana, ~2 GB RAM suggested) | All three signals with real dashboards in one command | Documented as for dev/demo/testing, not production; Docker on the Mac; mount `/data` to persist |
| **SigNoz** | Foundry-generated docker compose; UI 8080, OTLP 4317/4318 | heavy (ClickHouse; at least 4 GB RAM for Docker) | Full APM, logs, metrics, alerts in one product | Too much for one user on a laptop; sensible only on a VM if ever |
| **Langfuse self-host** | docker compose: web, worker, Postgres, ClickHouse, Redis, MinIO; OTLP over HTTP at `/api/public/otel` | heavy (third-party guides cite 4 cores / 16 GiB for a VM) | LLM-specific: sessions, costs, prompt management, evals, scores | Six services; compose setup has no HA or backups; overkill locally |

## Store and query for the built-in dashboard

Pattern used by small self-hosted tools: one SQLite file in WAL mode, raw tables written in small
batches by a background task, rollup tables updated on a timer, and deletes by age.

Suggested tables (all ids random, all hashes keyed):

- `spans(trace_id, span_id, parent_id, name, kind, start_ns, end_ns, status, attrs_json)` —
  raw, allow-listed attributes only. Indexes on `start_ns` and `name`.
- `llm_calls(span_id, model, input_tokens, output_tokens, cache_read, cache_write, cost_usd,
  latency_ms, ttft_ms, stop_reason)` — a typed projection of LLM spans, so the dashboard never parses
  JSON for its hottest queries.
- `tool_calls(span_id, rune, outcome, latency_ms, approval_wait_ms, audit_id)` — links to the audit
  log by id.
- `rollup_hour(bucket, metric, labels_key, count, sum, min, max, p50, p95)` and `rollup_day(...)` —
  computed from raw rows; percentiles computed in Python at rollup time (SQLite has no percentile
  function), stored as values.
- `content(span_id, kind, body, expires_at)` — only when content capture is on; separate table so it
  can be purged or encrypted on its own.

Practices:

- **Batch writes** (e.g. flush every 1–2 s or 100 rows) from one writer task to keep the event loop
  and SQLite lock free; `PRAGMA journal_mode=WAL`, `synchronous=NORMAL`.
- **Low-cardinality labels in rollups** (model, rune, outcome, provider), never hashes or ids. Claude
  Code exposes switches to drop session ids from metrics for the same cardinality reason.
- **Retention job** once an hour: delete raw spans older than N days, content older than M hours,
  hourly rollups older than ~90 days; keep daily rollups. Run `PRAGMA incremental_vacuum` or a
  periodic `VACUUM` off-peak.
- **Dashboard queries hit rollups**; drill-down to a single trace hits `spans` by `trace_id`.
- **DuckDB for analysis only**: `ATTACH 'telemetry.db' (TYPE sqlite)` lets the owner run heavier
  analytical SQL without adding DuckDB to the running app.
- **Cost** is computed at write time from a small price table keyed by model, and stored, so later
  price changes do not rewrite history.

## Sampling and cost control (single user)

- **Default to keep everything** for agent turns, LLM calls, tool calls and approvals. Volume is a few
  thousand spans a day at most; SQLite handles this with ease.
- **Drop rather than sample** low-value spans: health checks, static files, websocket pings, and
  per-chunk streaming events. Use `OTEL_PYTHON_EXCLUDED_URLS` or the equivalent filter in the
  in-house middleware.
- **If head sampling is ever needed** (e.g. browser automation creating huge span counts), use
  `ParentBased(TraceIdRatioBased(r))` so traces stay whole, and keep error traces by recording errors
  as separate always-on rows. Remember to scale sampled counts back up in the dashboard.
- **Tail sampling** (keep errors and slow traces) belongs in a Collector; not needed until a VM
  deployment with a remote backend.
- **Cap content**, not spans: size limit per field (the Anthropic SDK defaults to 0.75 MB per span)
  and short expiry.
- **Avoid double instrumentation**: the Anthropic SDK already emits LLM spans; adding OpenLLMetry or
  OpenInference for Anthropic doubles rows and token totals. Disable one.

## Recommended stack for Gandalf

**Stage 1 — now (local Mac, zero new services)**

- Add `opentelemetry-api` and `opentelemetry-sdk` only (small, pure Python). Use the OTel tracer API
  in Gandalf's own code for turn, rune/tool, approval and browser-step spans.
- Register a `TracerProvider` with a `BatchSpanProcessor` feeding a **custom `SqliteSpanExporter`**
  (one small module) that applies the key allow-list and value scrubber, then writes `spans`,
  `llm_calls` and `tool_calls`.
- Let the **Anthropic SDK's native spans** (metadata-only) supply LLM timing and token usage. For the
  OpenAI/DeepSeek path, either add `opentelemetry-instrumentation-genai-openai` (content off by
  default) or wrap calls in a hand-made span that records usage from the response — the latter keeps
  deps at zero.
- Starlette: a tiny own ASGI middleware (or `opentelemetry-instrumentation-asgi`) with excluded routes.
  httpx: an event hook recording host, method, status, duration.
- A `telemetry` settings block: `content: off|prompts|full`, `tool_details: off|on`,
  `retention_days`, `export_endpoint: null`. Content flags off by default.
- The web app gets a Telemetry page that reads rollups, shows recent raw rows and the active
  privacy flags. Nothing leaves the machine.

**Stage 2 — when deeper trace viewing is wanted**

- Add `opentelemetry-exporter-otlp-proto-http` as an optional extra (`gandalf[otlp]`) and point it at
  Jaeger (traces only, lightest) or Phoenix (LLM-aware, runs in its own venv). Keep the SQLite
  exporter running in parallel; the dashboard does not change.

**Stage 3 — per-user VM**

- Run an OTel Collector beside Gandalf on the VM: redaction processor as a second line of defence,
  tail sampling for errors/slow traces, and fan-out to the local SQLite (via Gandalf) plus an optional
  backend (otel-lgtm for full dashboards, or Langfuse if LLM evals and prompt management become a
  need). Keep the "local only, owner opts in" rule: the Collector exports nowhere off the VM unless the
  owner configures it.

What to avoid: Logfire's provider instrumentations (no content off switch), OpenLLMetry with default
settings (content on), SigNoz/Langfuse on a laptop, and any design where telemetry is the only record
of a tool call (that is the audit log's job).

## Sources

- OTel GenAI semantic conventions repository: https://github.com/open-telemetry/semantic-conventions-genai
- Old OTel GenAI spans page (moved notice): https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-spans/
- OTel Python GenAI util (capture modes, upload hook): https://opentelemetry-python-contrib.readthedocs.io/en/latest/instrumentation-genai/util.html
- `opentelemetry-util-genai` on PyPI: https://pypi.org/project/opentelemetry-util-genai
- OTel Python OpenAI instrumentation: https://opentelemetry-python-contrib.readthedocs.io/en/latest/instrumentation-genai/openai.html
- Anthropic OTel overview, content modes, token counting: https://platform.claude.com/docs/en/manage-claude/opentelemetry
- Anthropic SDK OTel setup: https://platform.claude.com/docs/en/manage-claude/opentelemetry/sdk
- Anthropic OTel span reference: https://platform.claude.com/docs/en/api/opentelemetry/spans
- Claude Code monitoring and privacy flags: https://code.claude.com/docs/en/monitoring-usage
- VS Code telemetry: https://code.visualstudio.com/docs/configure/telemetry
- VS Code extension telemetry guide: https://code.visualstudio.com/api/extension-guides/telemetry
- Mozilla data collection categories: https://wiki.mozilla.org/Data_Collection
- Firefox data collection (source docs): https://firefox-source-docs.mozilla.org/contributing/data-collection.html
- Mozilla Glean data reviews: https://blog.mozilla.org/data/2021/09/07/this-week-in-glean-data-reviews-are-important-glean-parser-makes-them-easy/
- Apple Differential Privacy overview: https://www.apple.com/privacy/docs/Differential_Privacy_Overview.pdf
- Apple, Learning with privacy at scale: https://machinelearning.apple.com/research/learning-with-privacy-at-scale
- Apple Intelligence aggregate trends with DP: https://machinelearning.apple.com/research/differential-privacy-aggregate-trends
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- OWASP ASVS 4.0 V7 logging: https://github.com/OWASP/ASVS/blob/master/4.0/en/0x15-V7-Error-Logging.md
- OTel Collector redaction processor: https://pkg.go.dev/github.com/open-telemetry/opentelemetry-collector-contrib/processor/redactionprocessor
- opentelemetry-sdk on PyPI: https://pypi.org/project/opentelemetry-sdk/
- opentelemetry-sdk pyproject (deps): https://github.com/open-telemetry/opentelemetry-python/blob/main/opentelemetry-sdk/pyproject.toml
- OTLP HTTP exporter pyproject (deps): https://github.com/open-telemetry/opentelemetry-python/blob/main/exporter/opentelemetry-exporter-otlp-proto-http/pyproject.toml
- OTel Python agent configuration (excluded URLs, samplers): https://opentelemetry.io/docs/zero-code/python/configuration/
- OTel Starlette instrumentation: https://opentelemetry-python-contrib.readthedocs.io/en/latest/instrumentation/starlette/starlette.html
- OpenLLMetry: https://github.com/traceloop/openllmetry
- OpenLLMetry privacy (TRACELOOP_TRACE_CONTENT): https://traceloop.com/docs/openllmetry/privacy/traces
- OpenLLMetry Anthropic package: https://pypi.org/project/opentelemetry-instrumentation-anthropic/
- OpenInference: https://github.com/Arize-ai/openinference
- OpenInference configuration spec (hide flags): https://arize-ai.github.io/openinference/spec/configuration.html
- Phoenix masking span attributes: https://arize.com/docs/phoenix/tracing/how-to-tracing/advanced/masking-span-attributes
- Logfire LLM content capture: https://pydantic.dev/docs/logfire/instrument/python/llm-content-capture/
- Logfire alternative backends: https://pydantic.dev/docs/logfire/how-to-guides/alternative-backends/
- Logfire scrubbing: https://pydantic.dev/docs/logfire/instrument/python/scrubbing/
- Grafana docker-otel-lgtm: https://github.com/grafana/docker-otel-lgtm
- Jaeger getting started (v2): https://www.jaegertracing.io/docs/getting-started
- Jaeger v2 release (CNCF): https://www.cncf.io/blog/2024/11/12/jaeger-v2-released-opentelemetry-in-the-core/
- Phoenix self-hosting configuration: https://arize.com/docs/phoenix/self-hosting/configuration
- Phoenix persistence: https://arize.com/docs/phoenix/deployment/persistence
- SigNoz Docker install: https://signoz.io/docs/install/docker/
- Langfuse self-hosting: https://langfuse.com/self-hosting
- Langfuse Docker Compose: https://langfuse.com/self-hosting/deployment/docker-compose
- DuckDB SQLite extension: https://duckdb.org/docs/current/core_extensions/sqlite
- DuckDB loading JSON: https://duckdb.org/docs/data/json/loading_json
- OTel sampling, head vs tail (Uptrace): https://uptrace.dev/opentelemetry/sampling
- Phoenix sampling concepts: https://arize.com/docs/phoenix/tracing/concepts-tracing/otel-openinference/sampling
