# Telemetry principles from top engineering orgs

Research angle: what principles mature engineering organizations follow, and which of them
matter for Gandalf (a single-developer Python agent: agent loop, LLM calls, MCP tools, browser
automation, a Starlette + websocket web app, scheduled tasks).

## Summary

- The field has converged on a few ideas that recur across Google, Stripe, Honeycomb, Meta,
  Uber, Netflix and the OpenTelemetry project:
  1. **Measure what the user experiences** (golden signals, RED, SLOs), and alert only on that.
  2. **Emit one wide, structured event per unit of work** (Stripe's canonical log line,
     Honeycomb's wide events, Meta's Scuba rows), carrying many high-cardinality fields.
  3. **Tie everything together with a trace/correlation ID** propagated across every hop
     (Google Dapper, Uber Jaeger, Netflix Edgar, OTel context propagation).
  4. **Instrument once with an open standard** (OpenTelemetry API + semantic conventions) and
     keep the backend swappable.
  5. **Derive metrics from events, not the other way round**, and control cost with sampling
     and retention tiers rather than by not instrumenting.
- "Measure everything" is right about *dimensions* (record lots of context per event) and wrong
  about *volume* (keep every byte forever). Mature orgs keep 100% of interesting events (errors,
  slow requests, rare paths), sample the boring ones, and expire raw data quickly.
- For an agent, the unit of work is the **turn / task run**, and its natural wide event carries
  model, tokens, cost, tool calls, latency, outcome and error type. OTel's GenAI semantic
  conventions already name most of these fields, and they treat prompt/response content as
  opt-in because of privacy.

---

## 1. Google SRE: four golden signals, SLIs/SLOs, error budgets, symptom alerting

- **Four golden signals**: latency, traffic, errors, saturation. If you can only measure four
  things about a user-facing system, measure these. Track latency of failed requests
  separately from successful ones (fast errors distort averages).
- **Use distributions, not averages**: bucket latencies into histograms and look at tail
  percentiles (p95/p99); the mean hides the slow requests users actually feel.
- **SLI -> SLO -> error budget**: an SLI is a ratio of good events to total events; an SLO is a
  target for it over a window (e.g. 99% of turns succeed over 28 days). The remaining 1% is the
  error budget, which tells you when to stop shipping features and fix reliability.
- **Alert on symptoms, not causes**: page on what hurts users (error rate, latency SLO burn),
  not on CPU or a single failed dependency. Every page should be urgent, actionable and need
  human judgment; anything else is a ticket or a dashboard.
- **Burn-rate alerting** (SRE Workbook): alert when the budget is being consumed too fast, using
  a long and a short window together (e.g. 1h and 5m) so alerts are both significant and reset
  quickly. This replaces brittle static thresholds.
- **Keep monitoring simple**: rules that rarely fire should be pruned; signals collected but
  never shown or alerted on are candidates for removal.

## 2. RED (Tom Wilkie) and USE (Brendan Gregg)

- **RED, for request-driven services**: Rate (requests/s), Errors (failed requests/s),
  Duration (latency distribution). Same three for every service gives uniform dashboards and
  lets anyone read any service. It is essentially the golden signals minus saturation.
- **USE, for resources**: for every resource (CPU, memory, disk, network, connection pool,
  queue, thread pool), check Utilization, Saturation (queued work) and Errors. It is a
  checklist for finding bottlenecks quickly rather than guessing.
- **They are complementary**: RED tells you the user is suffering; USE tells you which
  resource is the cause. Wilkie recommends both, and alerting on RED symptoms.
- **Agent mapping**: RED fits LLM calls, tool calls, HTTP routes, websocket messages and
  scheduled jobs. USE fits the less obvious "resources" an agent owns: LLM rate-limit headroom,
  token/context window usage, browser instances, MCP server processes, the task queue, and
  the spend budget.

## 3. Honeycomb / Charity Majors: observability 2.0 and wide events

- **Observability 1.0 = three pillars** (metrics, logs, traces) in separate tools, each a
  separate source of truth, joined by a human eyeballing timestamps.
  **Observability 2.0 = one source of truth**: arbitrarily wide structured events, from which
  metrics, traces and dashboards are derived.
- **Wide events**: one event per unit of work per service, with dozens to hundreds of fields
  (IDs, versions, feature flags, user, inputs, timings, outcome). Add fields freely; width is
  cheap, extra events are not.
- **High cardinality and dimensionality are the point**: the fields most useful in debugging
  (user ID, request ID, build SHA, model name, tool name) are exactly the ones metrics systems
  forbid as labels. Being able to group and filter by any of them, in any combination, is what
  lets you answer questions you did not predict ("unknown unknowns").
- **Why metrics-only fails**: pre-aggregated metrics discard the context at write time; you can
  see that p99 rose but not which users, inputs or versions caused it. Each new question
  requires new instrumentation and a deploy.
- **Cost model**: since events are the source of truth, control cost by sampling events (with
  the sample rate recorded on each event so counts can be re-weighted), not by stripping
  fields.
- **Dynamic sampling**: keep rare and failing events at 100%, sample common successful ones
  heavily, adjusting rates per key (route, status, customer) to hit a target volume.

## 4. Stripe: canonical log lines

- At the end of every request, middleware emits **one extra log line** that summarizes the
  whole request as key=value pairs: method, path, status, user/account, auth type, request ID,
  rate-limit state, durations, counts of DB queries and time spent in them, and so on.
- It is **canonical** because it is the single authoritative record for that request; the
  ordinary chatty logs still exist but are rarely needed.
- The emitter is **hardened to fire even when the request crashes**, so failures are never
  missing from the record (the failures are what you most want).
- Because the lines are uniform and dense, they power ad hoc queries during incidents
  (e.g. "error rate by API version for this account"), dashboards, and cheap long-term
  archival in a warehouse for product analytics.
- Lesson: you can get most of the value of wide events with a plain structured logger and one
  well-designed line per unit of work. No vendor needed.

## 5. Meta (Scuba), Google (Dapper), Uber, Netflix, Shopify, Cloudflare

- **Meta Scuba**: an in-memory store of raw rows with arbitrary columns, queried ad hoc in
  under a second, used for regression analysis, performance debugging and revenue monitoring.
  Data is expired aggressively (short retention) and sampled at ingest, with sample weights so
  aggregates stay correct. This is the original "wide events + sampling + short retention"
  design; the 2022 Kraken redesign kept the model and added a durable source of truth.
- **Google Dapper**: tracing must be ubiquitous and low overhead to be useful, so it is built
  into shared RPC libraries (instrument the framework, not every call site) and uses sampling
  (as low as 1 in 1024) at Google scale, while still catching common problems.
- **Uber (Jaeger, M3)**: tracing grew out of the need to follow a request through thousands of
  microservices; context propagation in shared libraries made it pervasive. On the metrics
  side, Uber's M3 work documents that unbounded tag cardinality is the main cost and stability
  threat to a metrics system, which led to cardinality limits and aggregation tiers.
- **Netflix Edgar**: traces alone are not enough for troubleshooting; Edgar joins traces with
  logs, account metadata and service context into one view keyed by session/request ID, and
  biases capture toward 100% of "interesting" traces instead of uniform random sampling.
- **Shopify**: after years of ad hoc structured logging, it built first-class structured events
  into Rails itself, and consolidated metrics, logs, traces and exceptions onto one columnar
  store (ClickHouse). Pattern: standardize the event shape in the framework, then one store.
- **Cloudflare**: reports that more than 99% of logs written are never read, yet the fraction
  that is read is critical. Its answers: columnar storage (ClickHouse), and **ABR analytics**,
  which stores data at several sample resolutions (100%, 10%, 1%) and picks one per query so
  queries stay fast; reservoir sampling for live log tails while preserving statistics.

## 6. OpenTelemetry: the open standard

- **Signals**: traces (spans with parent/child structure), metrics (counters, histograms,
  gauges), logs, events (named, structured log records), and profiles (newest signal).
  They share one context, so a log or metric exemplar can point at the span that produced it.
- **Context propagation**: a trace ID and span ID flow across process and network boundaries
  (W3C `traceparent` header) and across async tasks (Python `contextvars`). Without it, the
  signals cannot be correlated; this is the single most important thing to get right.
- **Resource attributes**: describe *who* emitted the telemetry once, not on every record:
  `service.name`, `service.version`, `deployment.environment`, host, process. Version on every
  event is what makes "did my last change break this?" answerable.
- **Semantic conventions**: standard attribute names (`http.request.method`,
  `http.response.status_code`, `error.type`, `db.*`, and `gen_ai.*`) so tools understand your
  data without custom mapping. Use the standard name whenever one exists.
- **GenAI conventions (still Development status)**: spans for inference, embeddings, tool
  execution and agent invocation; attributes such as `gen_ai.operation.name`,
  `gen_ai.provider.name`, `gen_ai.request.model`, `gen_ai.usage.input_tokens` /
  `output_tokens` (plus cache and reasoning tokens), `gen_ai.conversation.id`. Prompt, output,
  system-instruction and tool-definition content is **opt-in** because it may contain PII.
- **Instrument once, export anywhere**: code depends only on the vendor-neutral API; the SDK and
  exporters (OTLP to a collector, console, file, any vendor) are configuration. You can start
  with a local file or SQLite and move to a hosted backend without touching call sites.
- **Head vs tail sampling**: head sampling decides at trace start (cheap, but blind to
  outcome); tail sampling decides after the trace completes in a collector (can keep all
  errors and slow traces, but needs buffering). Common practice layers both.

## 7. The counter-argument: why not literally "measure everything"

- **Cost**: telemetry volume grows faster than traffic; vendors bill per GB or per series, and
  high-cardinality metric labels can multiply series count combinatorially. Industry
  practitioners regularly report observability bills that rival the infrastructure itself.
- **Noise**: dashboards and alerts nobody reads train people to ignore all of them. Google's
  guidance is to delete rarely used signals and alerts; Cloudflare's 99%-unread finding says
  the same about logs.
- **Privacy and security**: telemetry is a data store like any other. Prompts, page contents,
  emails, tool arguments and credentials leak easily into logs and traces. OTel makes GenAI
  content opt-in; mature orgs redact at the source, allow-list fields, and keep sensitive
  telemetry on shorter retention.
- **Performance**: synchronous logging and per-call metric updates in hot paths add latency;
  Dapper's rule is that overhead must be negligible or teams turn it off.
- **How mature orgs decide what to keep**:
  - Keep **wide context, few events**: add fields generously to one event per unit of work
    instead of emitting many small logs.
  - **Sample by value**: 100% of errors, slow and rare events; a fraction of routine success,
    with the sample rate stored so counts can be reconstructed.
  - **Derive metrics from events** (or keep a small set of low-cardinality RED counters),
    rather than inventing a metric per question.
  - **Retention tiers**: raw events for days to weeks, aggregates for months to years,
    archives (warehouse/object storage) for audit or analytics.
  - **Cardinality budgets** for metrics: never put unbounded values (user ID, prompt text,
    URL with IDs) in metric labels; put them in events/spans instead.
  - **Every alert maps to an SLO** and every dashboard to a question someone actually asks.

---

## Distilled principles for a single-developer personal agent (ranked)

1. **One wide event per unit of work.** For Gandalf the units are: agent turn, LLM call, tool
   call (MCP or native), browser action, HTTP request / websocket message, scheduled task run.
   Emit one structured record at the end of each with everything known: IDs, model, tokens,
   cost, duration, outcome, `error.type`, tool name, version. Harden it to emit on exceptions
   (Stripe). This alone answers most questions.
2. **Correlate everything with one trace/session ID.** Turn ID -> LLM calls -> tool calls ->
   browser steps should nest as spans under one trace, propagated through `asyncio` with
   `contextvars`, including into scheduled jobs and websocket handlers. Uncorrelated telemetry
   is mostly useless.
3. **Use the OpenTelemetry API and its semantic conventions (especially `gen_ai.*`) from day
   one,** but export to something trivial (JSONL or SQLite locally). Instrument once; the
   backend can change later without touching code.
4. **Privacy by default.** Prompt/response text, page content, emails, Strong Box values and
   tool arguments are opt-in, redacted or hashed, and never in metric labels. A personal agent
   sees the owner's whole life; its telemetry must not become the leakiest store in it.
5. **Measure what you experience: RED per operation plus cost.** Rate, errors, duration (as
   histograms with p50/p95/p99) for turns, LLM calls and tools, plus tokens and dollars per
   turn/day. For an LLM agent, cost and token usage are first-class golden signals.
6. **Define two or three SLOs and alert only on them.** E.g. "95% of turns finish without
   error", "scheduled tasks run on time", "daily spend under budget". Notify on burn, not on
   individual failures. One person cannot triage noise.
7. **High cardinality in events, low cardinality in metrics.** Events/spans may hold
   conversation ID, URL, tool arguments (redacted); counters/histograms get only bounded labels
   (model, tool name, outcome).
8. **Derive metrics and dashboards from the events** instead of maintaining a parallel metrics
   pipeline. At personal scale, a SQL query over a week of events beats a metrics stack.
9. **Keep it cheap: sample by value, expire by tier.** At personal volume you can likely keep
   100% of events; still set retention (e.g. raw 30 days, daily rollups forever) and keep
   errors longer than successes. Write telemetry asynchronously so it never slows the agent.
10. **Stamp every event with resource context:** `service.version` (git SHA), environment,
    host, and config such as active model/mind. "What changed?" is the first debugging question.
11. **Prune ruthlessly.** If a field, chart or alert has not helped answer a question in a few
    months, delete it. Measuring everything is only valuable if someone can still find the
    signal.

---

## Sources

- Google SRE Book, Monitoring Distributed Systems (golden signals, symptom alerting):
  https://sre.google/sre-book/monitoring-distributed-systems/
- Google SRE Book, Service Level Objectives: https://sre.google/sre-book/service-level-objectives/
- Google SRE Workbook, Implementing SLOs: https://sre.google/workbook/implementing-slos/
- Google SRE Workbook, Alerting on SLOs (burn rate, multiwindow): https://sre.google/workbook/alerting-on-slos/
- Tom Wilkie, The RED Method: https://grafana.com/blog/the-red-method-how-to-instrument-your-services/
- Brendan Gregg, The USE Method: https://www.brendangregg.com/usemethod.html
- Honeycomb, Why Observability 2.0 is a gamechanger: https://www.honeycomb.io/blog/why-observability-2-0-gamechanger
- Charity Majors, Is it time to version observability?: https://charity.wtf/p/is-it-time-to-version-observability-signs-point-to-yes
- Charity Majors, There is only one key difference between observability 1.0 and 2.0: https://charity.wtf/2024/11/
- Honeycomb, Dynamic Sampling by Example: https://www.honeycomb.io/blog/dynamic-sampling-by-example
- Honeycomb Refinery sampling methods: https://docs.honeycomb.io/manage-data-volume/sample/honeycomb-refinery/sampling-methods
- Stripe (Brandur Leach), Fast and flexible observability with canonical log lines:
  https://stripe.com/blog/canonical-log-lines
- Meta, Scuba: Diving into Data at Facebook (VLDB 2013): https://research.fb.com/publications/scuba-diving-into-data-at-facebook/
- Meta, Next-generation Realtime Monitoring and Analytics Platform (VLDB 2022): https://www.vldb.org/pvldb/vol15/p3522-mo.pdf
- Google, Dapper, a Large-Scale Distributed Systems Tracing Infrastructure:
  https://research.google/pubs/dapper-a-large-scale-distributed-systems-tracing-infrastructure/
- Uber, Evolving Distributed Tracing at Uber Engineering: https://www.uber.com/blog/distributed-tracing/
- Uber, M3: Uber's open source, large-scale metrics platform: https://www.uber.com/blog/m3/
- Netflix, Edgar: Solving Mysteries Faster with Observability (InfoQ write-up and talk):
  https://www.infoq.com/articles/observability-edgar-netflix/
- Netflix, Lessons from Building Observability Tools at Netflix:
  https://medium.com/netflix-techblog/lessons-from-building-observability-toolss-at-netflix-7cfafed6ab17
- Shopify observability at global scale (ClickHouse case study): https://clickhouse.com/blog/shopify-observability-at-global-scale
- Shopify, structured event reporting in Rails (talk): https://speakerdeck.com/adriannachang/from-chaos-to-clarity-structured-event-reporting-in-rails
- Cloudflare, Log analytics using ClickHouse: https://blog.cloudflare.com/log-analytics-using-clickhouse
- Cloudflare, Explaining Cloudflare's ABR Analytics: https://blog.cloudflare.com/explaining-cloudflares-abr-analytics/
- Cloudflare docs, Sampling: https://developers.cloudflare.com/analytics/sampling/
- OpenTelemetry, Signals: https://opentelemetry.io/docs/concepts/signals/
- OpenTelemetry, Context propagation: https://opentelemetry.io/docs/concepts/context-propagation/
- OpenTelemetry, Resources: https://opentelemetry.io/docs/concepts/resources/
- OpenTelemetry, Semantic conventions: https://opentelemetry.io/docs/concepts/semantic-conventions/
- OpenTelemetry, Sampling: https://opentelemetry.io/docs/concepts/sampling/
- OpenTelemetry blog, Tail Sampling: https://opentelemetry.io/blog/2022/tail-sampling/
- OpenTelemetry GenAI semantic conventions (spans, agent spans):
  https://github.com/open-telemetry/semantic-conventions-genai and
  https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-agent-spans/
- Prometheus, Instrumentation best practices (label cardinality): https://prometheus.io/docs/practices/instrumentation/
