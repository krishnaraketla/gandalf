# Observability: the plan

Written 2026-12-15 from the research in `docs/research/telemetry/` (five reports; their
README says which covers what). Steps 1 to 6 are built (2026-12-15); step 7 is not. `plan.md` says what was built and where.

Krishna asked to see everything Gandalf does that can be measured: tokens, context window, and the
rest, with each measure explained. This plan lists every measure, says what question it answers,
and lays out how to build it in small steps.

## 1. Where things stand

- **Every model call's usage is thrown away.** `minds/claude.py`, `gpt.py` and `deepseek.py` each
  get a usage block back (input, output, cache, reasoning tokens) and return only the parsed answer.
  Gandalf cannot say what anything costs.
- **Context grows with no limit and no gauge.** `agent/gandalf.py` rebuilds one big prompt on every
  move: soul, rules, every rune, spells, fires, the whole Chronicle and the whole conversation. A
  long chat sends more each move until it hits the model's window, and nothing shows it coming.
- **No prompt caching.** The soul and rules are the same on every move but are paid in full each
  time. Telemetry will put a number on this before anyone changes it.
- **The Seeing-stone Record is an audit log, not telemetry.** `seeing_stone.py` appends
  JSON lines for ~25 kinds of event (casting, rune_cast, approval, thread_cast, proved…), with no
  timings, no ids linking a turn to its casts, and no tokens. It stays as it is: the audit log is
  never sampled or expired. Telemetry sits beside it and links to it.
- **No timings anywhere:** not for a model call, a rune, a browser step, a page load or a fire.

## 2. Principles (from report 03, ranked for a one-person agent)

1. **One wide event per unit of work.** A turn, a model call, a rune, a browser step, a web
   request, a fire: each writes one record carrying everything known about it, written even when
   the code throws (Stripe's canonical log lines, Honeycomb's wide events).
2. **One trace id links them.** A turn is the root; its model calls and casts hang under it.
   Carried through asyncio by `contextvars`, which OpenTelemetry does for us (Google's Dapper).
3. **Metrics are derived from events, not kept separately.** Dashboards are SQL over the event
   table, so a new question never needs new instrumentation.
4. **Use OpenTelemetry's names** (`invoke_agent`, `chat {model}`, `execute_tool {rune}`,
   `gen_ai.usage.*`), pinned to semconv-genai v0.1.0, so the data can be sent to any tool later
   without renaming.
5. **Private by default.** Counts, timings, ids and names are kept; prompts, replies, mail, pages
   and rune inputs are not, unless switched on. Strong Box values are never kept in any mode.
6. **Measure what the user feels first.** Did the turn work, how long did it take, what did it
   cost. Alert only on those (Google SRE's golden signals, RED).
7. **Stamp every event with its version and config:** git commit, mind, model, soul and prompt
   hash, so a change in behaviour can be traced to a change in code.
8. **Prune.** A field, chart or alert nobody has looked at in a month is deleted. Cloudflare
   found that over 99% of the logs it writes are never read.

## 3. Everything that will be measured

Grouped by area. "Tells you" is why each one is worth having.

### Model calls (every `Mind.ask`)

| Measure | Tells you |
|---|---|
| Input tokens, split into fresh, cache read and cache write | What each call really sends, and whether caching works |
| Output tokens, and reasoning tokens inside them | How much the model writes and how much it "thinks" |
| Cost in dollars, worked out when the call is made | Spend per call, turn, chat, spell, day; stored at write time so price changes never rewrite history |
| Duration; time to first token (once streaming exists) | Whether slowness is the model or Gandalf |
| Requested model vs the model that answered | Claude's `fallbacks="default"` may switch models; the bill follows the one that answered |
| Stop reason (end, max tokens, refusal) | Cut-off answers and refusals, counted |
| Rejected replies and retries (`decide()` tries twice) | How often the model gives an unusable move |
| Who asked: agent move, chat titling, Forge, Explorer | Spend split between chat and background work |
| Errors by kind (rate limit, overloaded, timeout, auth) | Provider trouble, separate from Gandalf's bugs |

Provider differences are evened out in one place (report 01): Anthropic's `input_tokens` leaves
out cached tokens, so they are added back; OpenAI's already includes them; DeepSeek reports
`prompt_cache_hit_tokens` and `prompt_cache_miss_tokens`.

### Context window

| Measure | Tells you |
|---|---|
| Context used %: the last call's total input plus output, over the model's window | How close a chat is to the wall; the same formula Claude Code uses |
| The prompt split by part: soul, rules, runes, spells, fires, Chronicle, conversation | **What fills the window.** Worked out as each part's share of the characters times the real input count, so it is free |
| Growth per move and per turn | How fast a chat fills up, so trimming can be planned before it breaks |
| Rune results cut at `SHOWN` (4000 characters) | How often Gandalf works from a clipped result |

The model's window comes from the Models API (`max_input_tokens`) and is cached once per model.

### Agent turns (`Gandalf.hear`)

| Measure | Tells you |
|---|---|
| Turn duration, split into model time, rune time and waiting for approval | Where a slow answer spent its time |
| Moves used out of 12; turns that ran out of moves | Turns that stalled or looped |
| Outcome: answered, out of moves, stopped by user, failed | Task success rate |
| Repeated casts (same rune and inputs twice in a turn) | Loops, caught early (report 04) |
| Tokens and cost per turn and per chat | What a request actually cost |
| Reactions, soul growth, memories written | How Gandalf's own moves are used |
| Feedback (a thumbs up or down on an answer, if Krishna wants one) | The only direct measure of quality |

### Runes (native, Mithril thread, forged)

| Measure | Tells you |
|---|---|
| Calls, errors and duration per rune | Which runes are slow or broken |
| Result size | Which runes flood the context |
| Read vs write; outside content (the `heard` flag) | How much untrusted content reaches the mind |
| Unknown rune names asked for | The model inventing tools |

### Approval gate and Keyhole

| Measure | Tells you |
|---|---|
| Asked, approved, denied, per rune | Which writes Krishna trusts and which he refuses |
| Time waiting for the user | How much of a turn is human time (Claude Code's `blocked_on_user`) |
| Writes refused because no one was there (unattended fires) | Fires that needed a person |
| Keyhole asks, typed or cancelled (never the value) | Secrets Gandalf lacked |

### Mithril threads (MCP servers)

| Measure | Tells you |
|---|---|
| Up, down, reconnects, startup time per thread | Flaky connections |
| `list_tools` time (called on every move today) | Overhead paid before any work |
| Call errors per thread; sign-in success and failure | Which app is the problem |

### Incantation Engine (Explorer, Forge, Proving Grounds, Caster)

| Measure | Tells you |
|---|---|
| Pages explored, steps, time, failures | What exploring an app costs |
| Runes forged, forge retries, tokens and cost per forge | What a new rune costs |
| Proof pass and fail per rune; repairs tried and fixed | Rune health over time |
| Per browser step: action, locator found or missed, page load time, screenshots | Where browser runs break; no standard exists, so these are ours (report 04) |

### Signal Fires and spells

| Measure | Tells you |
|---|---|
| Each firing: on time or late, duration, outcome, cost | Whether scheduled work works unattended |
| Cost per spell, per fire, per day | What standing work costs |

### Web app

| Measure | Tells you |
|---|---|
| Request rate, errors and duration per route (RED) | The app's health |
| Open websockets, messages, disconnects | Live chat health |
| Time from the user pressing send to the first event shown | Speed as the user feels it |

### The process

| Measure | Tells you |
|---|---|
| Memory, CPU, open files, started Playwright browsers and MCP processes | Leaks and stray processes |
| Size of the home folder, the Record and the telemetry store | Disk growth |
| Start time, git commit, version | Which build produced which numbers |

## 4. Privacy rules (report 05)

1. Off by default: prompts, replies, rune inputs and results, page text, mail. One switch each,
   in the home's settings, shown on the dashboard page.
2. Strong Box and Keyhole values never enter telemetry, switch or no switch. A last-step scrubber
   drops any value the Strong Box holds, and any attribute not on an allow-list.
3. Stored only on this machine. Sending anywhere else is a separate opt-in.
4. Retention: raw events 30 days, captured content 7 days, hourly and daily rollups a year. The
   Record keeps its own rules (never expires).
5. Krishna can see exactly what is kept: the dashboard links to the raw events.

## 5. How it is built

**Stack (report 05, stage 1):** `opentelemetry-api` and `opentelemetry-sdk` only, both small and
pure Python. A small exporter writes spans to `<home>/telemetry.db` (SQLite, WAL mode). No
Docker, no collector, no third-party instrumentation libraries. Of these, OpenLLMetry records
prompts by default and the others would count tokens twice.

**A new package, `src/gandalf/watch/`**, one small file each:

| File | Does |
|---|---|
| `__init__.py` | `start(home)`: sets up the tracer and exporter; `span(name, **attrs)` helper |
| `usage.py` | Turns each provider's usage block into one shape (OTel meanings) |
| `prices.py` | Price table per model, dated; cost of one usage |
| `context.py` | Window size per model; used %; the split by prompt part |
| `store.py` | The SQLite exporter: span table plus model-call and rune-call views |
| `scrub.py` | Allow-list and Strong Box scrubber |
| `rollup.py` | Hourly and daily rollups and the retention sweep, run by an internal fire |

**Where the hooks go** (each a few lines; no call site changes shape):

- `minds/*.py`: wrap the call in a `chat {model}` span; record usage from the reply. The `Mind`
  protocol stays as it is.
- `agent/gandalf.py`: `hear` is the `invoke_agent` root span; `cast` is `execute_tool`; `decide`
  records the prompt parts' sizes.
- `gate.py`: approval and Keyhole spans.
- `mithril/thread.py`: connect, `list_tools` and call spans.
- `engine/` (Explorer, Forge, Caster, Proving Grounds): spans per page, forge and browser step.
- `spellbook.py` / Signal Fire runner: one root span per firing.
- `web/app.py`: one span per request and per websocket message.
- `seeing_stone.py`: each Record entry carries the current trace id, so an audit line opens its trace.

**The page:** a "Watch" page in the sidebar showing today's and this month's spend; tokens by type;
cost by mind, by chat and by spell; a live context gauge in each chat's bar; a turn waterfall
(model, runes, approval waits); rune error and speed tables; fire history. All of it SQL over
`telemetry.db`, served as JSON to one small ES module, like the other pages.

**Alerts (few, all shown as Gandalf notices, nothing external):** a daily spend cap passed; a chat
past 80% context; a rune failing three times in a row; a fire that failed.

## 6. Steps

Each step ships with tests, using the scripted mind and the fixture apps.

1. **Model calls (built 2026-12-15).** `watch/` with `usage.py`, `prices.py`, `store.py` (the allow-list lives in
   `store.KEPT`, so no `scrub.py` yet); spans in the three minds. Done when: a scripted turn writes a model-call row with normalized tokens and cost,
   and a test proves a Strong Box value never reaches the store.
2. **Turns and runes.** Root span in `hear`, tool spans in `cast`, gate and Keyhole spans, the trace
   id in the Record. Done when: one turn's model calls, casts and approval wait share one trace.
3. **Context.** `context.py`: used % and the split by part, sent live to the chat bar. Done when:
   the gauge rises across a long scripted chat and the split adds up to the input total.
4. **The Watch page.** Spend, tokens, context, waterfall, rune table. Done when: the page shows a
   fixture day's numbers and matches the store.
5. **Engine, threads, fires, web, process.** The remaining spans and the rollup and retention fire.
6. **Alerts and feedback.** The four notices; thumbs up or down if wanted.
7. **Later, only if wanted:** OTLP export to a local Jaeger or Arize Phoenix; streaming for time to
   first token; evals run on kept traces.

## 7. For Krishna to decide

- The name. "Watch" is a placeholder; the plan's word list may want a Middle-earth one.
- A daily spend cap, and its amount. (Built as a monthly budget, `GANDALF_BUDGET`, default $20, Krishna's stated goal.)
- Whether answers get a thumbs up or down. (Yes: built.)
- Whether any content is ever kept (say, prompts for 7 days to debug a bad turn).

## 8. Not verified

Marked in the reports and worth checking when building: the Anthropic SDK's own OTel spans
(beta; if used, Gandalf must not count those tokens twice), OpenAI's cache-write pricing on
newer models, whether DeepSeek's cache hit plus miss always equals `prompt_tokens`, and
Anthropic's beta `usage.iterations` field.
