# Keeping tokens down inside a session: caching, compaction, tool results, tool lists, routing

Research date: 2026-12-15. Scope: how leading agent builders (Anthropic, OpenAI, Google, DeepSeek,
Claude Code, Cursor, Manus, Cognition, Aider) keep per-session token use and context size down, and
what that means for Gandalf's move loop (`src/gandalf/agent/gandalf.py`, `src/gandalf/minds/*.py`).
Figures are paraphrased from primary sources listed at the end. "(unverified)" marks anything not
confirmed against a primary source; "(inference)" marks my own reasoning.

## Summary

1. **Prompt caching is the biggest, cheapest lever, and Gandalf currently defeats it.** All three
   providers bill a cached prefix at a small fraction of normal input (Claude Opus 5.5: 0.05x;
   OpenAI: 0.1x or less; DeepSeek: about 2-3% of the miss price). Caching only matches an
   *unchanged prefix*. Gandalf puts `Now: <minute>` at the very top of the user message, then
   lists that can change, then the conversation, all inside one text block rebuilt on every move. So
   nothing after the system prompt can ever be reused. Twelve moves per request means the same
   tokens are paid for at full price up to twelve times.
2. **Fix the order first, then the structure.** Stable first (soul, rules, rune list), slow-changing
   next (spells, fires, Chronicle), the append-only conversation after that, and the clock last. Better still:
   send the conversation as real multi-turn messages (or at least as separate content blocks), so
   each move only adds to the end. Manus calls the KV-cache hit rate the single most important
   production metric for an agent.
3. **Then bound growth.** Clear or stub old tool results (Anthropic context editing: -84% tokens
   in a 100-turn eval), offload big results to files the agent can re-read (Manus, Cursor:
   -46.9% tokens in MCP runs), and compact long chats into a summary (Claude Code, Anthropic and
   OpenAI server-side compaction).
4. **Shrink fixed overhead.** Defer rune definitions behind a search (Anthropic tool search: -85%
   of definition tokens; Cursor does the same for MCP). Load the Chronicle on demand (just-in-time
   retrieval) instead of pasting all of it.
5. **Spend output tokens carefully.** Output costs 5x input on Claude, and thinking is billed as
   output. Gandalf asks Opus 5.5 for `effort: "high"` on every move, including trivial ones.
   Lower effort, or send simple work (titles, classification) to a cheap model.

## 1. Prompt caching

### How it works (shared idea)
The provider stores the attention KV state for a prompt prefix. A later request reuses it only if
every token up to that point is byte-identical. One changed token invalidates everything after
it. Consequences that every vendor repeats: stable content first, volatile content last, append
new turns and never rewrite earlier ones, keep tool definitions identical, serialize JSON
deterministically (sorted keys).

### Anthropic (Claude)
- **Explicit or automatic.** Mark blocks with `cache_control: {"type": "ephemeral"}` (max 4
  breakpoints), or set one top-level `cache_control` and the API puts the breakpoint on the last
  cacheable block and moves it forward as the conversation grows. Render order is
  tools -> system -> messages.
- **Lookback.** Each breakpoint looks back at most 20 block positions for an earlier entry.
  Entries are written only at breakpoints. Put the breakpoint on the last block that is identical
  across requests. A breakpoint on a block that holds a timestamp pays a write every time and
  never gets a read.
- **TTL.** 5 minutes by default, refreshed free on each hit. 1 hour is optional. The lifetime is
  measured from the start of the request, so a long generation eats into it.
- **Price.** Writes cost 1.25x base input (5 min) or 2x (1 h). Reads cost 0.1x on most models,
  **0.05x on Opus 5.5 and Sonnet 5.5**, and 0.025x on Fable/Mythos 5.1-5.2. With a 5-minute
  TTL, two requests already break even.
- **Minimum.** 512 tokens on current models (Opus 5.5, Sonnet 5.5, Haiku 5.5). 1024-4096 on older
  ones. Below the minimum nothing is cached and no error is raised. Check
  `usage.cache_read_input_tokens`.
- **Invalidators.** Changing tool definitions invalidates everything. Changing `tool_choice`,
  images, thinking settings or effort invalidates messages (and on some models system). Caches are
  per workspace. Mid-conversation `{"role": "system"}` messages (Opus 5.5 and others, not Sonnet
  5) let you add instructions without touching the cached prefix. Cache diagnostics
  (`diagnostics.previous_message_id`) report where two requests diverged.
- **Granularity (inference).** Reads land only at block boundaries where an earlier request wrote
  an entry. One giant text block that changes on every move therefore gives no hits past the last
  stable block, even if most of its text is the same. Gandalf has to split its prompt into blocks.

### OpenAI
- On by default for supported models. Up to 95% off cached reads (0.1x, or 0.05x on some models).
- GPT-5.6 and later: minimum 1,024 tokens. Implicit mode puts a breakpoint at the end of the
  latest message. Explicit `prompt_cache_breakpoint` keeps changing suffixes out of the cache.
  `prompt_cache_options.ttl` is `30m` (1.25x write) or `12h` (2.5x write).
- Earlier models: automatic only, `prompt_cache_retention` of `in_memory` or `24h`, and a stable
  `prompt_cache_key` helps requests reach the same machine. Above about 15 requests per minute,
  traffic spills to other machines.
- OpenAI's advice matches Anthropic's: stable instructions first, append-only, keep tools stable
  and limit them with `tool_choice`/`allowed_tools` instead of removing them. It also warns that
  compaction changes the prefix.
- `previous_response_id` saves resending the history but **not money**: all earlier input is
  still billed.

### DeepSeek
- Disk-based context caching is on for everyone automatically. Usage reports
  `prompt_cache_hit_tokens` and `prompt_cache_miss_tokens`.
- Prefix units are stored at the end of each user input and each model output, at prefixes that
  requests share, and at fixed intervals in long inputs. Entries are cleared after hours to days of
  disuse. Best effort.
- Price (current pricing page): deepseek-flash input costs $0.006/M on a hit vs $0.30/M on a
  miss at peak (about 2%). v4-pro costs $0.044 vs $1.32 (about 3%). Off-peak halves both.
  Gandalf's default DeepSeek model id `deepseek-chat` does not appear on that page (unverified:
  it may be an alias).

### Google Gemini (for reference; not a Gandalf provider)
- Implicit caching is on by default for 2.5 and later, with no storage fee. The minimum is 4,096
  tokens on Gemini 3.x/4 and 2,048 on 2.5. The discount is 90-95% depending on the model.
  Retention is best effort, up to 24 h.
- Explicit cache objects with a custom TTL exist for Gemini 3/2.5 only. Gemini 4 cache writes will
  cost 1.25x from 2027-01-12.
- Same rules again: tools, system instruction and config first and identical, timestamps and
  the question last, sorted JSON keys, same-prefix requests close together in time.

### Who does it, and how
- **Manus**: about 100:1 input-to-output tokens per agent step, so cached input dominates cost. On
  Claude Sonnet a cached token costs a tenth of an uncached one. Its rules: no second-precision
  timestamp at the start of the system prompt, append-only context, deterministic serialization,
  a breakpoint at the end of the system prompt.
- **Claude Code**: caching on by default. `/usage` shows the share of input served from cache and
  the reason for each miss. It counts compaction and tool-result clearing as "expected
  rebuilds". The docs say a long session re-reads all its history at the cached rate on every
  request, and the first message after an idle gap longer than the TTL pays full price.
- **Aider**: orders the prompt as system, read-only files, repo map, editable files, then chat, so
  the front is cacheable. `--cache-keepalive-pings N` pings every 5 minutes to keep the Anthropic
  cache warm between messages.

## 2. Multi-turn messages vs one re-sent user message

- Every provider's caching guide assumes an append-only message list: the previous request
  appears unchanged as a prefix of the next. Automatic caching (Anthropic) and implicit caching
  (OpenAI, Gemini) put the breakpoint at the end of the latest message. DeepSeek stores prefix
  units at the end of each user input and each model output. All of these reward real turns.
- Gandalf re-renders one `user` string per move and starts it with the clock, so no provider can
  find a stable boundary after the system prompt (inference).
- Manus extras that bear on Gandalf: keep failed actions in context so the model learns from them,
  and don't remove tools mid-task. Removing a tool breaks the cache and leaves past calls pointing
  at a tool that no longer exists, so restrict choices (logit masking or `allowed_tools`)
  instead. Restating the plan ("todo.md recitation") near the end keeps the goal in view across
  about 50 tool calls.
- Anthropic message threads (beta) make each request smaller by keeping the conversation
  server-side, but bill **the same price**. They help latency, not cost, and don't work with
  compaction.

## 3. Compaction and summarisation

| Who | Trigger | What is kept |
|---|---|---|
| Claude Code auto-compact | Context nears the configurable auto-compact window. `/compact <focus>` runs it by hand. CLAUDE.md can hold "compact instructions" | A summary of architectural decisions, unresolved bugs and implementation details, plus the five most recently accessed files. Redundant tool output is dropped |
| Anthropic server-side compaction (beta) | On demand (`compact-2026-09-04`, recommended) or at a token threshold (the skill reference gives a 150K default for the threshold variant) | Claude writes a summary block that replaces the older turns. Options keep recent turns word for word, run in the background, or use a custom summary prompt |
| OpenAI | `context_management` with `compact_threshold` on `/responses`, or the stateless `/responses/compact` endpoint | An encrypted, opaque compaction item that carries state and reasoning, plus some retained recent items. Pass it back unmodified |
| Cognition (Devin) | Long histories | A separate model, fine-tuned and smaller, condenses actions and decisions. They say it only delays the context limit and is hard to get right |
| Manus | Large observations | "Restorable" compression: drop a page's body but keep its URL, drop a document but keep its path |

Costs to remember: compaction is itself a large request (it reads everything it summarizes).
It also resets the cache prefix, so do it rarely and in big steps, at a natural boundary such as a
new user message. Claude Code notes that `/clear` costs nothing when continuity isn't needed.

## 4. Tool-result handling

- **Clearing old results (Anthropic context editing, beta `context-management-2025-06-27`).**
  `clear_tool_uses_20250919` starts at a trigger (default 100K input tokens). It keeps the last N
  tool pairs (default 3) and swaps older results for a placeholder. `clear_at_least` makes each
  clear worth its cache rewrite, `exclude_tools` protects chosen tools, and `clear_tool_inputs`
  also clears the call arguments. Published result: **-84% tokens** in a 100-turn web-search
  eval. Agentic search scores rose +29% with clearing alone and +39% with the memory tool added.
- **Lightest compaction.** Anthropic's context-engineering post calls clearing raw tool results
  deep in history the safest first step.
- **Offload to files.** Cursor writes long shell or MCP outputs to a file. The agent reads the
  tail and pulls more only if needed, because truncation can lose information. Manus treats the
  filesystem as unlimited memory and keeps only a path or URL in context.
- **Filter before the model sees it.** Claude Code's docs suggest hooks that grep logs or keep the
  last 100 lines of test output, turning tens of thousands of tokens into hundreds.
  Programmatic tool calling lets the model's code read the raw results: -37% tokens on research
  tasks, and about 200 KB of data reduced to 1 KB in Anthropic's example. "Code execution with MCP"
  reports 150K -> 2K tokens (-98.7%) on one workflow.
- **Just-in-time loading.** Keep identifiers such as paths, queries and links, and fetch content
  through tools when needed. Claude Code uses glob/grep/head/tail instead of loading files whole,
  and loads only CLAUDE.md up front.

## 5. Tool-list bloat

- **Size of the problem.** Five MCP servers (58 tools) take about 55K tokens before any work.
  GitHub alone is about 26K and Slack about 21K, and Anthropic has seen 134K. Selection accuracy
  drops past roughly 30-50 tools.
- **Anthropic tool search.** Send every tool with `defer_loading: true` plus a regex or BM25
  search tool. Claude sees only non-deferred tools until it searches. Each search returns up to 5
  `tool_reference`s by default, and the API expands them into full definitions, appended so the
  cached prefix survives. Result: about 77K -> 8.7K tokens up front (-85%). MCP-eval accuracy went
  49% -> 74% on Opus 4 and 79.5% -> 88.1% on Opus 4.5. A custom client-side search can return
  `tool_reference` blocks too. Recommended at 10+ tools or 10K+ definition tokens. Keep the 3-5
  most-used tools loaded. Prefix tool names by service (`github_`, `slack_`).
- **Claude Code.** MCP tool definitions are deferred by default (only names and server
  instructions enter context). The docs prefer CLI tools such as `gh` over MCP where possible, and
  move rarely used instructions from CLAUDE.md into skills that load on demand (aim for under 200
  lines).
- **Cursor.** Syncs MCP tool descriptions into a folder. The agent sees names only and reads a
  description when needed. Combined with file offload: -46.9% total tokens in runs that called an
  MCP tool.
- **Manus.** Prefixes tool names consistently so a whole group can be enabled or masked without
  changing the definitions.

## 6. Model routing and sub-agents

- **Cheaper model or lower effort.** Claude Code tells users to pick Sonnet for lighter tasks and
  `model: haiku` for simple sub-agents, and to lower effort, since thinking tokens bill as output.
  Anthropic's skill guidance: try the main model at lower effort before building a multi-model
  cascade, because caches are per model and a cascade loses cache reuse. Claude Code using Haiku
  for chores like session titles is widely reported (unverified in current docs).
- **Sub-agents isolate context.** A sub-agent may burn tens of thousands of tokens exploring but
  returns a 1-2K summary (Anthropic). The total spend goes up, not down: agents use about 4x the
  tokens of chat, multi-agent systems about 15x, and Claude Code agent teams about 7x. Use them to
  keep the *main* context small, or for high-value parallel work. Cognition argues against splitting
  work that needs shared context.

## 7. Techniques ranked for Gandalf (savings vs effort)

Savings are rough input-cost estimates for a 12-move request (inference, not measured).

| # | Technique | Likely savings | Effort | Notes |
|---|---|---|---|---|
| 1 | Reorder: clock and changing lists after the stable part; deterministic rendering | Enables everything below | Very low | Moving `Now:` alone unlocks caching of runes/spells/fires/Chronicle |
| 2 | Split prompt into cacheable blocks + breakpoints (Claude); `prompt_cache_key` (OpenAI); nothing needed for DeepSeek beyond order | 60-85% of input cost on multi-move requests | Low | Opus 5.5 reads at 0.05x; see worked example below |
| 3 | Lower `effort` (medium/low) for routine moves | Large share of output cost | Very low | Opus 5.5 defaults to medium; Gandalf forces high |
| 4 | Conversation as real multi-turn messages (append-only) | Makes cache hits robust across moves *and* across user turns | Medium | Required for DeepSeek/OpenAI implicit hits on the history |
| 5 | Stub old tool results; keep last ~3 in full; full text saved to a file/record with an id the agent can re-open | 30-80% on long chats | Low-medium | Do it in batches at user-turn boundaries to avoid constant cache rewrites |
| 6 | Compact long chats (own summary or provider compaction) at a threshold | Caps growth; large on long-lived chats | Medium | `kept` events currently grow without limit |
| 7 | Chronicle on demand (index in prompt + read rune) | Proportional to Chronicle size | Medium | Less urgent once cached at 0.05x |
| 8 | Rune search / deferred runes | Proportional to rune list size; matters past ~30 runes or ~10K tokens | Medium | Anthropic tool search needs native tool use; a client-side "find rune" works on any provider |
| 9 | Cheap model for side jobs (titles, classification, summaries) | Small per call, adds up | Low | Keep the main loop on one model to keep its cache |
| 10 | Native tool calling instead of a JSON "move" schema | Indirect (enables 8, parallel calls, context editing) | High | Larger refactor |

**Worked example (inference, illustrative).** Assume 8K stable tokens (soul, rules, runes,
Chronicle), a conversation averaging 10K over 12 moves, and Opus 5.5 at $4/M input. Today that is
about 216K input tokens at full price, roughly $0.86 per request. With items 1-2, the first move
writes about 10K tokens at 1.25x. Each later move reads about 17K at 0.05x and writes about 1.6K of
new text at 1.25x. That comes to about 45K token-equivalents, roughly $0.18: **about 80% less input
cost**, before any trimming.

## 8. What this means for Gandalf

### `agent/gandalf.py`
1. **Move `Now:` to the end** of the prompt, just before "Your next move:", and drop it to date
   plus hour, or keep it as is but last. Never put it near the top. On Claude it can go in a
   trailing block, or in a mid-conversation `role: "system"` message.
2. **Order sections by how often they change:** soul + rules (system) -> runes -> spells -> fires
   -> Chronicle -> conversation -> now. Render each list in sorted order so the same state always
   yields the same bytes. `runes()` walks `self.threads` in dict order; sort by app and tool name.
3. **Stop flattening the conversation into one string.** Pass `decide()` a structured prompt: a
   list of parts (stable context, then one part per talk line or per move, then the volatile tail)
   instead of one formatted string. Let each mind map the parts to its provider: content blocks
   with breakpoints for Claude, `input` items for OpenAI, messages for DeepSeek. Easiest first
   step: two parts, `context` (runes ... Chronicle) and `talk + now`, with a breakpoint after
   `context`, plus top-level automatic caching for the growing tail.
4. **Tool results:** keep the latest 2-3 at up to `SHOWN` characters. Older ones become a one-line
   stub that names where the full text lives (the record already keeps it). Add a rune to re-read
   it. Apply the stubbing only when a new user message starts, so the prefix changes once per
   request and not once per move (cache-friendly).
5. **Compaction:** when `self.talk` passes a size threshold at the start of `hear()`, summarise the
   older lines once with a cheap model or the provider's compaction, and keep the last few turns
   word for word. Store the summary as a kept event so reloads (`recall`) don't rebuild the long
   form.
6. **Chronicle:** if it grows past a few thousand tokens, include a short index plus the scrolls
   most often used, and add a read rune for the rest (just-in-time). Until then, caching makes it
   cheap.
7. **Runes:** when the list grows past about 30 runes or 10K tokens, show names and one-line
   summaries and add a `find_rune`/`describe_rune` step (client-side tool search, works on every
   provider).
8. **Retry path:** the rejection retry appends `problem` to the end, so the cached prefix holds.
   Keep it that way.

### `minds/claude.py`
- Send `system` as a block list with `cache_control` on the last stable block (soul + rules). If
  the mind gets a structured prompt (item 3), add `cache_control` on the stable context block and
  top-level `cache_control={"type": "ephemeral"}` for the tail. Both 5-minute TTL by default. Use a
  1-hour TTL only if moves in one chat are often more than 5 minutes apart (start to start).
- Log `usage.cache_read_input_tokens` / `cache_creation_input_tokens` / `input_tokens` per move. A
  read count of zero after the first move means something early in the prompt is still changing.
  Optionally send `diagnostics` to get the miss reason.
- Make effort configurable and default to `medium` (Opus 5.5's own default) or `low` for routine
  moves. Changing top-level effort mid-conversation invalidates the messages cache, so pick one
  value per chat or use per-message effort (beta).
- Note: `output_format=` is the deprecated name. The skill reference says use
  `output_config.format`. Keep the schema byte-stable either way.

### `minds/gpt.py`
- Pass `prompt_cache_key=<chat id>` so the requests of one chat reach the same cache machine. Send
  stable instructions first and the clock last, as above. Prompts under 1,024 tokens don't cache.
  On GPT-5.6 or later, consider `prompt_cache_options.ttl` and explicit breakpoints. Read
  `usage.input_tokens_details.cached_tokens` to verify (field name per OpenAI usage objects,
  unverified for the newest models).
- `previous_response_id` would shorten requests but not the bill. Server-side compaction
  (`compact_threshold`) is the OpenAI-native answer to long chats.

### `minds/deepseek.py`
- Caching is automatic, so only the order matters. The JSON schema appended to the system
  instructions is stable, which is good. Moving the clock out of the head of the user message is the
  whole fix. Splitting talk into real alternating messages lets DeepSeek's per-turn prefix units hit.
  Log `prompt_cache_hit_tokens` / `prompt_cache_miss_tokens`.

### Measure first
Add a per-move usage line (input, cached read, cache write, output) to the record before and after
item 1. It is the cheapest way to confirm the savings, and it matches the hit-rate metric that
Manus and Claude Code track.

## Sources

- Anthropic, Prompt caching docs: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Anthropic, Compaction overview: https://platform.claude.com/docs/en/build-with-claude/compaction
- Anthropic, Context editing: https://platform.claude.com/docs/en/build-with-claude/context-editing
- Anthropic, Tool search tool: https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool
- Anthropic, Managing context on the Claude Developer Platform (context editing + memory, -84%): https://claude.com/blog/context-management
- Anthropic Engineering, Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Anthropic Engineering, Advanced tool use (tool search, programmatic tool calling): https://www.anthropic.com/engineering/advanced-tool-use
- Anthropic Engineering, Code execution with MCP: https://www.anthropic.com/engineering/code-execution-with-mcp
- Anthropic Engineering, How we built our multi-agent research system: https://www.anthropic.com/engineering/multi-agent-research-system
- Claude Code, Manage costs effectively: https://code.claude.com/docs/en/costs
- OpenAI, Prompt caching: https://developers.openai.com/api/docs/guides/prompt-caching
- OpenAI, Conversation state: https://developers.openai.com/api/docs/guides/conversation-state
- OpenAI, Compaction: https://developers.openai.com/api/docs/guides/compaction
- DeepSeek, Context caching: https://api-docs.deepseek.com/guides/kv_cache
- DeepSeek, Pricing: https://api-docs.deepseek.com/quick_start/pricing
- Google, Gemini context caching: https://aistudio.google.com/docs/caching
- Manus, Context Engineering for AI Agents: Lessons from Building Manus: https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus
- Cursor, Dynamic context discovery: https://cursor.com/blog/dynamic-context-discovery
- Cognition, Don't build multi-agents: https://cognition.com/blog/dont-build-multi-agents
- Aider, Prompt caching: https://aider.chat/docs/usage/caching.html
- Anthropic `claude-api` skill reference (bundled with Claude Code; pricing, cache minimums, compaction defaults), consulted locally
