# 04 · How agent builders instrument agents

Research for Gandalf telemetry. Angle: what people who build agents actually measure,
and the span, metric and event names they use. Gathered December 2026.

## Summary

- Everyone converges on the same three-level tree: **one turn (root) → model calls →
  tool calls**. Claude Code, OpenAI Agents SDK, Google ADK, AutoGen, Semantic Kernel and
  the OpenTelemetry GenAI conventions all draw it that way, with different names.
- **Tokens are recorded per model call and split four ways**: fresh input, output, cache
  read, cache write. Totals and cost are derived from those. OpenTelemetry says the
  "input tokens" total should *include* cache reads and writes; Anthropic's API reports
  them separately, so you must add them up yourself.
- **Context-window use is not a span attribute anywhere**. Claude Code derives it from the
  last response's usage (input + cache read + cache write, over the window size) and shows
  it as `used_percentage`. Compaction is logged as its own event with tokens before/after.
- **Approval decisions are first-class telemetry** in Claude Code: every tool call gets an
  accept/reject event with *who* decided (config, hook, user), plus a separate span for
  time spent waiting on the human.
- Anthropic's eval guidance adds the quality layer: success rate per task, turns and
  tool calls per task, tokens and cost per task, latency (TTFT, tokens/s), tool errors,
  plus pass@k vs pass^k. Their research-agent post found token use alone explained about
  80% of performance variance on a browsing benchmark.
- Browser-agent tooling (Stagehand, Browserbase, Laminar) mostly gives tokens per
  operation plus session replay; per-step action success and selector failures are left
  to custom instrumentation, which is where Gandalf's forge and runes fit.

---

## 1. Claude Code (OpenTelemetry metrics, events, traces)

Opt-in with `CLAUDE_CODE_ENABLE_TELEMETRY=1`; standard `OTEL_*` exporter variables pick
OTLP, Prometheus or console. Content (prompts, tool args, tool output, raw API bodies) is
redacted unless separate `OTEL_LOG_*` flags are set. A good model for privacy defaults.

### Metrics (counters, meter `com.anthropic.claude_code`)

| Metric | Unit | Notable attributes |
|---|---|---|
| `claude_code.session.count` | count | `start_type` (fresh, resume, continue) |
| `claude_code.token.usage` | tokens | `type` = input / output / cacheRead / cacheCreation; `model`; `query_source` (main, subagent, compact…); agent/skill/MCP server/MCP tool names |
| `claude_code.cost.usage` | USD | same attribution as tokens; documented as an approximation |
| `claude_code.lines_of_code.count` | count | `type` added/removed |
| `claude_code.commit.count`, `claude_code.pull_request.count` | count | — |
| `claude_code.code_edit_tool.decision` | count | `tool_name`, `decision` accept/reject, `source`, `language` |
| `claude_code.active_time.total` | s | `type` user vs cli |

Design notes worth copying: `query_source` separates the main loop's spend from side
calls (compaction, subagents, classifiers). `prompt.id` is put on events but deliberately
*not* on metrics, to keep metric cardinality bounded.

### Events (OTel log records)

All carry `session.id`, `prompt.id` (ties everything in one user turn together),
`event.sequence` and a timestamp.

- `user_prompt`: prompt length (text only if opted in).
- `api_request`: model, `cost_usd`, `duration_ms`, `ttft_ms`, input/output/cache-read/
  cache-creation tokens (cache writes split 5-minute vs 1-hour), `query_source`.
- `api_error`: status code, error, `attempt`. Emitted only when retries are exhausted, so
  it is a terminal signal; the docs suggest checking whether a later `api_request` exists
  to tell a recovered session from a stalled one.
- `api_refusal`: model refused, with optional category.
- `assistant_response`: response length.
- `tool_result`: `tool_name`, `success`, `duration_ms`, `error_type`, decision type and
  source, `tool_input_size_bytes`, `tool_result_size_bytes`, MCP server scope.
- `tool_decision`: `decision` accept/reject, `source` (config rule, hook, user,
  classifier), `permission_mode`, `classifier_verdict`.
- `permission_mode_changed`: from/to mode and trigger.
- `compaction`: `trigger` (auto/manual), `pre_tokens`, `post_tokens`, error, whether a
  precomputed summary was reused.
- `subagent_completed`: agent type, `total_tool_uses`, `duration_ms`, model and whether
  the model was swapped mid-run (fallback).
- `mcp_server_connection`: connect / disconnect / failure, transport, error code.
- `hook_execution_start` / `hook_execution_complete` (`num_blocking` etc.),
  `skill_activated`, `api_retries_exhausted`, `internal_error`, `auth`.

### Traces (beta)

```
claude_code.interaction            one per user prompt; duration, sequence, prompt length
├── claude_code.llm_request        tokens (4 kinds), ttft_ms, first_content_ms, duration_ms
│                                  (incl. retries), success, status_code, attempt, stop_reason
├── claude_code.hook
└── claude_code.tool               tool_name, duration_ms, result_tokens
    ├── claude_code.tool.blocked_on_user   time waiting for a permission decision
    └── claude_code.tool.execution         success, duration_ms, error_class
```

Two ideas stand out for Gandalf: `result_tokens` on the tool span (how much context a tool
result costs) and the separate `blocked_on_user` span, which keeps human wait time out of
tool latency.

### Status line JSON (live context gauge)

The status-line feed exposes `context_window.context_window_size`,
`context_window.used_percentage`, `current_usage` (input, output, cache creation, cache
read from the most recent response), `cost.total_cost_usd`, `cost.total_duration_ms`,
`cost.total_api_duration_ms` (time waiting on the model), prompt-cache hit ratio and
rate-limit percentages. "Context used" is defined as input + cache creation + cache read
of the latest response. This is exactly the number Gandalf's owner is asking for.

## 2. OpenAI Agents SDK tracing

A **trace** is one workflow run (`workflow_name`, `trace_id`, optional `group_id` linking
traces from the same conversation, `metadata`). **Spans** have start/end, parent id and
typed `span_data`:

| Span type | Records |
|---|---|
| `agent` | agent name, tools, handoffs, output type |
| `task` / `turn` | runner invocation / each model turn, with `usage` (can be switched off for a flatter tree) |
| `generation` | model, model config, input, output, `usage`, tools offered |
| `response` | Responses API id and `usage` |
| `function` | tool name, input, output, `mcp_data` |
| `mcp_tools` | MCP server and the tool list it returned |
| `guardrail` | guardrail name, `triggered` boolean |
| `handoff` | from agent, to agent |
| `custom` | anything you add |
| transcription / speech | voice pipelines |

Sensitive capture (`trace_include_sensitive_data`) defaults on; when off, inputs and
outputs are dropped, and approval-gated function spans show only a generic rejection
text. Takeaways: a `turn` span per model step maps one-to-one to Gandalf's "move", and a
guardrail span with `triggered` maps to Gandalf's gate.

## 3. OpenTelemetry GenAI semantic conventions (the vendor-neutral target)

Status: Development, now in its own repo (`semantic-conventions-genai`).

- **Operations / span names**: `invoke_agent {agent}` (LLM drives control flow),
  `invoke_workflow` (app drives control flow), `create_agent`, `plan`, `execute_tool
  {tool}`, and the inference span (`chat {model}` / `generate_content`).
- **Key attributes**: `gen_ai.operation.name`, `gen_ai.provider.name`,
  `gen_ai.request.model`, `gen_ai.response.model`, `gen_ai.response.finish_reasons`,
  `gen_ai.conversation.id` (only if a real id exists), `gen_ai.agent.name` (low
  cardinality), `gen_ai.agent.invocation.root`, `gen_ai.tool.name`, `gen_ai.tool.call.id`,
  `gen_ai.tool.type`, `error.type`.
- **Usage**: `gen_ai.usage.input_tokens` (includes cached), `gen_ai.usage.output_tokens`
  (includes reasoning), `gen_ai.usage.cache_read.input_tokens`,
  `gen_ai.usage.cache_write.input_tokens` (older name `cache_creation`).
- **Content** (opt-in): `gen_ai.input.messages`, `gen_ai.output.messages`,
  `gen_ai.system_instructions`, `gen_ai.tool.definitions`.
- **Metrics (histograms)**: `gen_ai.client.operation.duration` (s),
  `gen_ai.server.time_to_first_token`, `gen_ai.server.time_per_output_token`,
  `gen_ai.invoke_agent.duration`, `gen_ai.invoke_agent.inference_calls`,
  `gen_ai.invoke_agent.tool_calls`, plus inference token counters and
  `gen_ai.execute_tool.duration` defined in sibling documents.

Using these names (even in a local JSONL store) means Gandalf traces could later be sent
to Langfuse, Phoenix, Honeycomb, Grafana Tempo etc. without remapping.

## 4. Google ADK / Vertex AI agents

ADK emits OTel spans itself, following the GenAI conventions:

```
invoke_agent {agent}            gen_ai.agent.name, description, conversation.id
├── generate_content {model}    request.model, finish_reasons, usage.input/output_tokens
├── execute_tool {tool}         tool.name, tool.description, tool.type, tool.call.id, error.type
└── invoke_workflow {workflow}
```

Older releases named the model span `call_llm`; check version. Message content is off by
default and gated behind an environment flag. Google Cloud Trace / Agent Engine render
these as waterfalls.

## 5. Microsoft Semantic Kernel and AutoGen

- **Semantic Kernel**: spans for each auto function-invocation loop, each kernel function
  and each model call. Metrics: `semantic_kernel.function.invocation.duration` and a
  streaming variant (histograms, seconds), plus prompt/completion token histograms for
  prompt functions. Emits GenAI-convention attributes where applicable.
- **AutoGen** (Microsoft): runtime instrumented; `create_agent`, `invoke_agent {name}`
  (kind CLIENT) and `execute_tool {name}` (kind INTERNAL) spans; disable with
  `AUTOGEN_DISABLE_RUNTIME_TRACING`. **AG2** fork: `invoke_agent` per reply, `chat` per
  LLM request, `execute_tool {func}`.

## 6. LangGraph / LangSmith

Tracing switches on by environment variable; each graph node becomes a run in a tree,
with tokens, latency and cost per run and rolled up to parents. Dashboards default to
token usage, P50/P99 latency, error rate, cost breakdown and feedback scores. Custom or
unpriced models need `usage_metadata` attached manually. LangGraph's `recursion_limit`
caps super-steps, the analogue of Gandalf's twelve-move cap; hitting it is worth counting.

## 7. Anthropic engineering guidance

**Effective context engineering for AI agents.** Context is a finite attention budget
with diminishing returns; recall degrades as the window fills ("context rot"), on every
model. Techniques: just-in-time retrieval (keep references, load on demand), compaction
(summarise near the limit and continue), tool-result clearing (lightest compaction),
structured note-taking outside the window (memory files), subagents returning condensed
1-2k-token summaries. For compaction prompts, tune for recall first, then precision.
Implied metrics: context fill over a turn, tokens per tool result, compaction count and
tokens reclaimed, what share of context is tool output vs instructions vs memory.

**Context editing API.** `clear_tool_uses_20250919` clears old tool results past a
trigger (default 100k input tokens) and reports `context_management.applied_edits` with
`cleared_tool_uses` and `cleared_input_tokens`. Clearing breaks the prompt-cache prefix,
so the docs advise clearing enough to be worth the cache miss: track cache hit rate
alongside clearing.

**Writing effective tools for agents.** Beyond accuracy, collect total runtime of each
tool call and task, number of tool calls, total tokens, and tool errors. Diagnostics:
many redundant calls suggest pagination/limits need resizing; many invalid-parameter
errors suggest unclear tool descriptions.

**Demystifying evals for AI agents.** Vocabulary: task, trial, grader, transcript,
outcome (the end state of the environment, which should be graded rather than the path).
Grader types: code, model (rubric), human. Capability evals start low; regression evals
should sit near 100%. pass@k (any of k succeed) vs pass^k (all k succeed; 75% per trial
gives about 42% for three). Track turns, tool calls, tokens, TTFT, output tokens/s, time
to last token, cost per task and error rate on a fixed task bank. Read transcripts to
check graders. Production monitoring catches what evals miss but is reactive and noisy.

**Multi-agent research system.** On BrowseComp, token usage explained about 80% of
performance variance; tool-call count and model choice were the other two factors (about
95% together). Multi-agent runs used roughly 15x the tokens of chat. Lesson: log tokens
and tool calls per task so quality can be explained, not just priced.

## 8. Loop and stuck detection (practice, mostly community sources)

Common pattern: keep a rolling window of recent tool calls; fingerprint each as tool name
plus normalised arguments; flag exact repeats, short cycles (A-B-A-B) and repeats with no
state change; raise a loop-risk score; respond with a corrective nudge, then a hard stop.
Example alert: more than N calls of one tool by one agent in five minutes. Iteration caps
are necessary because agents do not reliably stop themselves.

## 9. Browser / computer-use agents

- **Stagehand**: aggregate metrics per operation (act, observe, extract, agent): prompt,
  completion and cached tokens, inference time; plus a history of method calls.
- **Browserbase / Laminar**: session recordings linked to traces (actions, network,
  console logs), i.e. replay rather than numeric metrics.
- **Braintrust on Browserbase**: frames reliability as element identification,
  interaction, and trajectory.
- Nothing standard exists for per-step action success or selector failures; teams build
  it. Useful custom measures: screenshots/DOM snapshots per step and their token cost,
  action success per step, locator/selector misses and fallbacks, navigation errors and
  timeouts, retries per step, and pages visited per task.

---

## Agent metrics catalogue

| Metric | Type | Unit | Why it matters |
|---|---|---|---|
| Input tokens (fresh) per model call | counter | tokens | Cost driver; uncached share of the prompt |
| Cache-read tokens per call | counter | tokens | Prompt-cache effectiveness |
| Cache-write tokens per call | counter | tokens | Cache cost; spikes mean the prefix keeps changing |
| Output tokens per call | counter | tokens | Cost and latency driver; verbose moves |
| Context used (input + cache read + cache write of latest call) | gauge | tokens | The direct answer to "how much window am I using" |
| Context utilisation | gauge | % of window | Context-rot risk; trigger for compaction or clearing |
| Context growth per move | histogram | tokens | Shows which moves/tools bloat the window |
| Tool result size | histogram | tokens / bytes | Which tools flood context (Claude Code `result_tokens`) |
| Context composition | gauge | tokens by part | System prompt vs memory vs tool output vs chat history |
| Compactions / clearings | counter | count, tokens reclaimed | How often the window overflows; before/after tokens |
| Prompt-cache hit ratio | gauge | % | Cost and latency; regressions after prompt edits |
| Cost per call / turn / task | counter | USD | Spend attribution by model, tool, schedule |
| Model calls (moves) per turn | histogram | count | Efficiency; hitting the cap signals stuck work |
| Turns hitting move cap | counter | count | Direct stuck/overrun signal |
| Tool calls per turn, by tool | counter | count | Usage mix; redundant calls |
| Tool-call error rate | ratio | % by tool | Broken tools, bad descriptions, invalid params |
| Invalid-move / parse failures | counter | count | Model not following the JSON move format |
| Retries (model and tool) | counter | count, attempt # | Flaky providers or tools; hidden latency |
| Repeated-call / cycle detections | counter | count | Loop detection |
| Approval requests | counter | count by tool | How often writes need the human |
| Approval outcome | counter | approve / deny / timeout | Trust calibration; denied actions indicate misjudgment |
| Time blocked on approval | histogram | s | Keep human wait out of agent latency |
| Human interventions | counter | count | Corrections, stops, edits mid-turn |
| Turn latency | histogram | s | End-user experience |
| Model latency (TTFT, total, tokens/s) | histogram | ms, tok/s | Provider performance |
| Tool latency by tool | histogram | ms | Slow runes / MCP servers |
| Latency split model vs tool vs human | derived | % of turn | Where time goes |
| Model refusals / stop reasons | counter | count by reason | Truncation (max_tokens), refusals, normal end |
| Task success rate | ratio | % | Headline quality, from graders or user feedback |
| pass@k / pass^k on eval set | ratio | % | Capability vs reliability |
| Regression eval pass rate | ratio | % | Catch backsliding after prompt/model/tool changes |
| MCP server connection failures | counter | count | Tool availability |
| Scheduled-task runs, failures, duration | counter / histogram | count, s | Unattended reliability |
| Memory reads / writes, memory size | counter / gauge | count, tokens | Memory growth eats context |
| Browser steps per task | histogram | count | Trajectory length |
| Screenshots / snapshots per step and their tokens | counter | count, tokens | Usually the biggest context cost in browser agents |
| Browser action success / selector misses | ratio / counter | % / count | Element identification reliability |
| Forged-tool test pass rate and reuse | ratio / counter | % / count | Whether forged tools earn their keep |

---

## What this means for Gandalf

1. **Adopt the common tree.** One `turn` span per user message (or scheduled run), one
   `move` span per JSON move containing a `model_call` child and a `tool` child, with
   `approval_wait` as its own child of the tool span. Name operations after OTel GenAI
   (`invoke_agent gandalf`, `chat {model}`, `execute_tool {rune}`) so export stays cheap.
2. **Capture usage from every mind.** The minds (`src/gandalf/minds/*.py`) currently
   return text only; each provider response carries usage. Normalise to four fields
   (input, output, cache_read, cache_write) plus model, stop reason, TTFT and duration.
   DeepSeek and OpenAI report cache hits differently from Anthropic; normalise once in
   the mind layer.
3. **Context gauge = latest call's input + cache read + cache write, over the model's
   window.** Record it after every move, so a turn shows a fill curve across its (up to
   twelve) moves. Also store tokens added per move and per tool result; that tells the
   owner which rune bloats context.
4. **Treat the gate like Claude Code's `tool_decision`.** Log every gated write with
   decision (approve / deny / expired), decider (rule, user), and wait time. Approval
   rate per rune is the trust metric.
5. **Stuck signals for a capped loop.** Count turns that end at move twelve, invalid or
   unparseable moves, repeated (rune, args) fingerprints, and retries. These are cheap
   and catch most failure modes.
6. **Cost by source.** Tag every model call with a source (`chat`, `schedule`, `forge`,
   `title`, `summary`) like Claude Code's `query_source`, so background work such as
   forging and scheduled tasks shows up separately from interactive turns.
7. **Browser and forge.** Per browser step: action, success, locator used/fallback,
   snapshot tokens, duration. Per forged tool: tests run/passed, later reuse and failure
   rate. Nobody ships this off the shelf, so it is Gandalf-specific value.
8. **Quality on top of traces.** Keep a small regression task bank (fixture sites already
   exist under `tests/fixture/`) and record success, moves, tokens and cost per task per
   run; compare across model or prompt changes. Use pass^k for anything that writes.
9. **Privacy defaults.** Follow Claude Code: record lengths and counts by default; keep
   prompt text, tool arguments and outputs opt-in; never put Strong Box values in spans.
   Keep `turn_id` on events but off metric labels to bound cardinality.

---

## Sources

- Claude Code monitoring (OpenTelemetry): https://code.claude.com/docs/en/monitoring-usage
- Claude Code status line (context window fields): https://code.claude.com/docs/en/statusline
- Claude Code ROI / monitoring guide repo: https://github.com/anthropics/claude-code-monitoring-guide
- OpenAI Agents SDK tracing: https://openai.github.io/openai-agents-python/tracing/
- OpenAI Agents SDK span data reference: https://openai.github.io/openai-agents-python/ref/tracing/span_data/
- OTel GenAI agent spans: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md
- OTel GenAI metrics: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-metrics.md
- Google ADK traces: https://adk.dev/observability/traces/
- Instrument ADK apps with OpenTelemetry (Google Cloud): https://docs.cloud.google.com/stackdriver/docs/instrumentation/ai-agent-adk
- Semantic Kernel observability: https://learn.microsoft.com/en-us/semantic-kernel/concepts/enterprise-readiness/observability
- AutoGen OpenTelemetry: https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/telemetry.html
- AG2 OpenTelemetry tracing: https://docs.ag2.ai/latest/docs/user-guide/tracing/opentelemetry/
- LangSmith cost tracking: https://docs.langchain.com/langsmith/cost-tracking
- Anthropic, Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Anthropic, Context editing: https://platform.claude.com/docs/en/build-with-claude/context-editing
- Anthropic, Writing effective tools for agents: https://www.anthropic.com/engineering/writing-tools-for-agents
- Anthropic, Demystifying evals for AI agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Anthropic, How we built our multi-agent research system: https://www.anthropic.com/engineering/multi-agent-research-system
- Stagehand observability: https://docs.stagehand.dev/v3/configuration/observability
- Browserbase observability: https://www.browserbase.com/observability
- Braintrust on Browserbase: https://www.braintrust.dev/customers/browserbase
- Laminar + Stagehand: https://laminar.sh/blog/2025-12-08-stagehand-laminar
- Loop detection (community): https://dev.to/gabrielanhaia/your-agent-just-called-the-same-tool-47-times-heres-the-20-line-detector-59f1 ; https://www.lyzr.ai/blog/runaway-tool-loops-detection/
