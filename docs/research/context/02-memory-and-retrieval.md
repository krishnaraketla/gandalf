# Long-term memory and retrieval for agents

Research notes for Gandalf's Chronicle. Written 2026-12-15. Sources are at the end. Claims from vendors are their
own and not independently checked; "(unverified)" marks things taken from secondary sources or memory.

## Summary

- **The big players mostly do not use vector RAG for personal memory.** ChatGPT, Claude, Claude Code, Windsurf and
  Devin all keep a small, always-loaded layer (saved facts, an index, rules) and fetch the rest on demand with tools
  (search past chats, read a file). ChatGPT's memory, by reverse engineering, puts saved facts plus short summaries
  of recent chats into the prompt and uses no vector search over history (unverified, not from OpenAI).
- **Coding agents disagree.** Claude Code dropped its early local vector index for grep/glob ("agentic search"),
  citing staleness, security and simplicity. Cursor keeps embeddings and reports a 12.5% average accuracy gain from
  semantic search *on top of* grep, and says the combination works best. Both agree that grep is the backbone.
- **Anthropic's own rule of thumb:** under about 200k tokens (about 500 pages), skip RAG and put the whole
  knowledge base in the prompt with prompt caching. Above that, contextual retrieval (contextual embeddings plus
  BM25 plus reranking) cuts top-20 retrieval failures by 67%.
- **Memory frameworks** (Letta/MemGPT, Mem0, Zep, LangMem) all claim 90% token and latency savings against
  "full context". Their benchmark numbers come from the vendors and fight each other. Letta showed that a plain
  filesystem agent with grep scored 74% on LoCoMo, above Mem0's published graph score at the time (68.5%).
- **For Gandalf:** keep markdown scrolls as the source of truth. Next, load only the `user` scroll plus an index of
  scroll names and one-line summaries, and let the model read scrolls and search them. Add SQLite FTS5 (built in,
  no dependency) when grep gets slow or noisy. Add embeddings (sqlite-vec plus a small local model) only if recall
  misses show up in practice. Use prompt caching on the stable prefix before building any retrieval cache.

## Per-product notes

### ChatGPT (OpenAI)
- Two layers since 10 April 2025: **saved memories** (explicit facts the user asked for, or the model chose to keep)
  and **reference chat history** (draws on past conversations). Free users got a lighter version on 3 June 2025.
- Controls: view, edit, delete memories; turn either layer off; Temporary Chat neither reads nor writes memory.
  Deleting a chat does not delete memories drawn from it. OpenAI says it steers away from saving sensitive data such
  as health details unless asked.
- How it works under the hood (reverse engineered by Manthan Gupta, unverified): session metadata, the saved-facts
  list, about a dozen short summaries of recent chats, and the current chat window are all injected into the prompt.
  No vector search over history was found. A 2026 arXiv study of 2,050 memory entries from 80 users found that the
  model, not the user, started 96% of saved memories (unverified details).

### Claude (claude.ai)
- Memory is stored as **topics that build up during chats**, editable in Settings > Memory, rather than summaries
  written after each chat. Each **project has its own memory**, with optional account memory; project memory does
  not leak into other projects.
- **Search past chats** is a tool the model calls visibly, and it links back to the cited chat. This is retrieval on
  demand, not preloading. Plan availability has changed over time and support pages disagree.
- Memory can be turned off per chat; incognito chats are kept out of memory and history.

### Claude Code
- **CLAUDE.md** files (user, project, directory) are loaded at launch; subdirectory files and path-scoped rules in
  `.claude/rules/` load on demand when matching files are touched. Advice: keep each under 200 lines.
- **Auto memory**: Claude writes notes into a per-repo memory folder: a `MEMORY.md` index (one line per memory) plus
  one topic file per memory. Only the first 200 lines or 25KB of the index load at session start; topic files are
  read on demand with normal file tools. Claude Code warns the model to shorten the index near the limit and to merge
  or drop stale entries. This is exactly the "small always-loaded index, full scroll on demand" pattern.
- **Agentic search**: glob, grep and head/tail instead of an index. Boris Cherny (Claude Code's creator) has said
  early versions used RAG with a local vector database, and that agentic search worked better and avoided stale
  indexes, permission complexity and privacy issues (via secondary reports and a podcast summary).

### Anthropic memory tool (API)
- A client-side tool (`memory_20250818`): Claude asks to `view`, `create`, `str_replace`, `insert`, `delete`,
  `rename` files under `/memories`; the application runs the operation against its own storage. The API adds a
  system instruction telling Claude to check memory first and to record progress, assuming the context may reset.
- Pairs with **context editing** (clearing old tool results) and **compaction** (server-side summary of the chat).
- Docs' safety advice: validate paths against traversal, cap file sizes and `view` output, expire files not read
  in a long time, and strip sensitive data before writing.
- Anthropic's context-engineering post frames this as **just-in-time context**: keep lightweight references
  (paths, queries, links) and load data with tools at runtime; use file names, folders, sizes and timestamps as
  signals; the hybrid of "preload a little, explore the rest" is the recommended default.

### Cursor
- **Codebase indexing**: files are split into syntactic chunks and embedded; a Merkle tree of file hashes finds
  changed files so only those are re-embedded; embeddings are cached by chunk content; teammates can reuse an index
  (time to first query from hours to seconds on large repos, per Cursor).
- **Semantic search research (Nov 2025)**: 12.5% average gain in answer accuracy (6.5% to 23.5% by model) on its
  internal benchmark, and a 2.6% gain in code retention on repos with 1,000+ files in an A/B test. Cursor trained its
  own embedding model on agent sessions. The agent uses grep for exact symbols and semantic search for concepts.
- **Rules** (`.cursor/rules`, `AGENTS.md`, user rules) are the durable layer. The auto-generated **Memories**
  feature was removed in 2.1.x; staff pointed users to export memories into rules (forum posts).

### Windsurf and Devin (Cognition)
- Windsurf Cascade auto-generates **memories** per workspace, stored locally (`~/.codeium/windsurf/memories/`), and
  suggests promoting durable, team-wide knowledge into rules (`.windsurf/rules/`, `AGENTS.md`). Rule files are capped
  at 12,000 characters each.
- Devin's **Knowledge** items each have a required **trigger description**; Devin pulls an item in when the trigger
  looks relevant, not all at the start. Items pinned to a repo are always used in that repo. Devin suggests new
  items from user feedback. Knowledge is being migrated to **Skills**, loaded by their description the same way.

### Gemini (Google)
- **Personal context / past chats** (Aug 2025, on by default, free users worldwide from Feb 2026): Gemini remembers
  details and preferences from past chats. Temporary Chats are excluded.
- **Personal Intelligence** (beta, 2026, not in EEA/UK/Switzerland): connects Gmail, Photos, Search and YouTube.
  Google's paper describes "context packing" of personal sources into Gemini's 1M-token window rather than classic
  RAG (from search summary; I did not read the paper in full).

### Meta AI
- Since Jan 2025, remembers details shared in one-to-one chats (not group chats) and uses Facebook and Instagram
  activity (for example home location, recently watched reels) to personalize. Users are notified when a memory is
  saved and can delete memories. Reports say there was no opt-out from the profile-based personalization at launch
  (unverified). Privacy critics and EU regulators raised concerns.

### Manus
- Treats the **file system as unlimited external memory**: big observations (web pages, PDFs) go to files and are
  replaced in context by a path or URL, so compression is restorable.
- **KV-cache hit rate** is its key metric: stable prompt prefix, append-only context, deterministic serialization.
  Cached input on Claude Sonnet costs about $0.30 vs $3 per million tokens, a tenfold difference.
- Rewrites a `todo.md` near the end of context to keep the goal in attention; keeps errors in context.

## Agentic search vs embedding RAG

| | Agentic search (grep, glob, read) | Embedding RAG (vector index) |
|---|---|---|
| Freshness | Always current; reads the files | Index can go stale; needs re-embedding on change |
| Exact terms (names, ids, dates) | Very good | Weak unless paired with BM25 |
| Paraphrase, concepts ("my health stuff") | Weak; model must guess words | Good |
| Cost | More tool calls and latency per question | Upfront embedding; cheap queries |
| Infra and privacy | None; no copies of data | Extra store, model, sync; embeddings leak meaning |
| Scale | Fine to tens of thousands of files | Needed when the corpus is far bigger than context |

- **Who argues what.** Anthropic (Claude Code, context-engineering post): agentic search is simpler, fresher and
  safer, and good models search well. Cursor: on large codebases semantic search adds measurable accuracy, but only
  together with grep. Letta: a filesystem agent with grep was competitive with dedicated memory layers on LoCoMo.
- **When each wins.** Small corpus (under ~200k tokens): just load it, cached. Medium corpus with good names and
  structure: index plus agentic search. Large or messy corpus, or queries that paraphrase: add hybrid retrieval.
- **Hybrid (BM25 plus embeddings).** BM25 catches exact words, embeddings catch meaning; results are merged (often
  by reciprocal rank fusion) then reranked.
- **Contextual retrieval (Anthropic, Sept 2024).** Before embedding, an LLM prepends 50-100 tokens of context to each
  chunk explaining where it sits in its document. Top-20 retrieval failure rate: 5.7% baseline; 3.7% with contextual
  embeddings (-35%); 2.9% adding contextual BM25 (-49%); 1.9% adding a reranker (-67%). One-time cost about $1.02 per
  million document tokens with prompt caching.
- **Reranking.** A cross-encoder or LLM scores the top ~150 candidates and keeps the best ~20. Adds latency and cost
  per query but was the largest single step in Anthropic's numbers.
- **Relevance to Gandalf.** Scrolls are short, human-named, dated lines. Today's Chronicle is far below 200k tokens,
  so whole-Chronicle loading is affordable if cached; the problem is attention and cost growth, not capacity.

## Memory frameworks

| Framework | Model of memory | Writes | Benchmarks claimed (vendor) | Notes |
|---|---|---|---|---|
| **MemGPT / Letta** | OS analogy: in-context **core memory blocks** (persona, human) the agent edits with tools; **recall** (chat history) and **archival** (searchable store) outside context | Agent self-edits (`memory_insert`, `memory_replace`, `memory_rethink`); **sleep-time agent** rewrites blocks in the background | Filesystem agent 74.0% on LoCoMo (GPT-4o mini) | Closest to Gandalf's design. Server-based; heavy to adopt whole. |
| **Mem0** | Extracted facts in a vector store, optional graph variant | LLM extracts, then adds/updates/deletes facts per turn | +26% vs OpenAI memory on LoCoMo (LLM judge), 91% lower p95 latency, 90%+ fewer tokens vs full context; graph +2% | Later claims of 92.5% on LoCoMo after a 2026 rewrite (unverified). |
| **Zep / Graphiti** | **Temporal knowledge graph**: entities and facts with validity times (bi-temporal: when true, when learned), old facts invalidated not deleted | LLM extraction into graph (Neo4j or similar) | DMR 94.8% vs MemGPT 93.4%; LongMemEval up to +18.5% accuracy, 90% lower latency | Best story for staleness and "what was true when". Heavy infra. |
| **LangMem** (LangChain) | Semantic (facts), episodic (past events), procedural (prompt rules) | Hot path (tools during chat) or background manager after a chat goes quiet; prompt optimizer rewrites the system prompt | None prominent | Ideas are portable; library ties into LangGraph stores. |

- **Benchmarks.** LoCoMo: long multi-session dialogues with QA; its method has been criticized and scores vary
  with the judge. LongMemEval (ICLR 2025): 500 questions over five abilities (extraction, multi-session reasoning,
  temporal reasoning, knowledge updates, abstention); ~115k-token (S) and ~1.5M-token (M) histories; reports long-context
  models and commercial assistants drop about 30% when memory must span sessions.
- **Token savings.** The "90% fewer tokens" claims compare against pasting the entire history every turn. Any
  index-plus-on-demand design gets most of that saving without a framework.
- **Sleep-time compute (Letta, Apr 2025).** Precompute while idle: same accuracy with about 5x less test-time
  compute, up to 13-18% higher accuracy when scaled, 2.5x lower cost per query when several questions share a context.

## Local storage options (single user)

| Option | Dependencies | Effort | Pros | Cons |
|---|---|---|---|---|
| **Markdown + grep** (today) | None | Done | Human-readable, diffable, no sync | Linear scan; no ranking; misses paraphrase |
| **SQLite FTS5** | None: built into Python's `sqlite3` (checked: works on this machine, SQLite 3.50.4) | Low (a table, a trigger or rebuild on write) | BM25 ranking, phrase and prefix queries, snippets, highlights; millisecond queries | Words only; index must be kept in sync with files |
| **sqlite-vec** | One small extension (pip `sqlite-vec`) plus an embedding model | Medium | Same SQLite file as FTS5, so hybrid in one query; tiny | Brute-force scan only (fine to ~100k vectors: about 3.5 ms at 10k); needs an embedder |
| **LanceDB** | `lancedb` + `pyarrow` + `numpy` (over 100 MiB of wheels, per one write-up) | Medium | Embedded, columnar, ANN indexes, built-in full text | Heavy deps for a tiny corpus; another file format |
| **Chroma** | `chromadb` with onnxruntime, grpcio and many more | Medium | Popular, batteries included (default embedder) | Heaviest dependency tree; install failures reported on some platforms |
| **DuckDB** (+ `vss`, `fts` extensions) | `duckdb` (one wheel, tens of MB, unverified) | Medium | Great for analytics over the audit log and chats | Extensions are less mature for search; overkill for scrolls |

**Local embedding models** (for when embeddings are needed):
- **EmbeddingGemma** (Google, ~308M params): on-device, under 200MB RAM quantized, 768 dims, truncatable to 128-512.
- **Static embeddings** such as model2vec, and ONNX runners such as fastembed, avoid PyTorch entirely and run in
  milliseconds on CPU (unverified details; check sizes before adopting).
- **API embeddings** (OpenAI, Voyage, Gemini): no local weight, but personal text leaves the machine.

## Caching, indexes and consolidation

- **Prompt caching first.** Put stable content (system prompt, soul, `user` scroll, scroll index) at the front and
  mark a cache breakpoint. Anthropic charges cache reads at about 10% of normal input price, with writes slightly
  above normal and a 5-minute default lifetime (1 hour optional) (from my knowledge of the docs; confirm current
  pricing). Never put timestamps or per-turn data before the breakpoint (Manus lesson).
- **Always-loaded index.** Claude Code's `MEMORY.md` (200 lines / 25KB cap) and Devin's trigger descriptions show
  the pattern: one line per scroll with a summary and "when to read it", the model reads the full scroll on demand.
- **Caching retrievals.** Cache embeddings by content hash (Cursor), so unchanged notes are never re-embedded.
  Caching query results is rarely worth it at single-user scale; caching the *prompt prefix* is.
- **Consolidation.** Run a background pass when idle (Letta sleep-time agents, LangMem background manager, Claude
  Code's prompt to merge or drop stale index entries): merge duplicates, rewrite a scroll into a clean summary,
  refresh each scroll's one-line summary, move detail out of the always-loaded layer.
- **Decay and pruning.** Time-bound scrolls expire by date (Gandalf already does this for today/soon/ahead). For
  lasting facts, prefer superseding over deleting: Zep marks a fact invalid as of a date instead of erasing it, which
  keeps "what was true when" and gives an audit trail. Anthropic's docs suggest expiring files not read in a long time.
- **Conflicts and staleness.** Store a date on every note (Gandalf does), prefer the newest on conflict, and let the
  consolidation pass flag contradictions to the user rather than silently choosing. LongMemEval's "knowledge updates"
  category tests exactly this.

## Privacy

- Memory makes **prompt injection persistent**. Johann Rehberger's "SpAIware" (2024) planted an instruction into
  ChatGPT's memory from a web page that kept exfiltrating chats in later sessions; OpenAI closed the exfiltration path
  but untrusted content could still write memory. Gandalf's "unconfirmed: came after outside content" mark is the right
  defence; keep it, and never load unconfirmed facts as instructions.
- **Users need to see and edit memory.** Every major product exposes a memory page, per-chat off switches and
  incognito modes. ChatGPT, Claude and Gemini all scope or exclude temporary chats.
- **Model-initiated memory surprises people** (96% of ChatGPT memories were model-initiated in one study).
  Notify when something is saved, as Meta AI does.
- **Sensitive categories** (health, finances, credentials): OpenAI and Anthropic both steer models away from saving
  them; Anthropic's docs recommend stripping sensitive data in the handler. Gandalf's Strong Box should never feed
  the Chronicle.
- **Embeddings are personal data.** Text can be partly reconstructed from embeddings (unverified for current
  models); sending scrolls to an API embedder sends the user's life to a third party. Prefer local models.
- **Isolation on a per-user VM.** Path-traversal checks (memory tool docs), one store per user, encryption at rest,
  and deletion that also removes derived indexes and embeddings.

## Recommended approach for Gandalf (simplest first)

**Stage 0: cache what is pasted now (hours).** Order the prompt as: system, soul, Chronicle, then chat. Add a
cache breakpoint after the Chronicle. Cost per call drops sharply while the Chronicle is small. Measure Chronicle
tokens per call in the audit log so the next step is triggered by data.

**Stage 1: index plus on-demand scrolls (a day).** Always load: the `user` scroll, `today`, and the near part of
`soon` (small, high value), plus a **scroll index**: one line per other scroll with name, note count, last date and a
one-line summary. Give the model the existing `recall` (read a scroll) and `search` runes and tell it to read before
answering about a topic. Keep summaries fresh by regenerating a scroll's line when it is written (cheap model call or
first lines). Cap the index like Claude Code does (about 200 lines). This alone removes most of the scaling problem.

**Stage 2: consolidation while idle (a day or two).** A background "sleep" job, on a schedule or after a chat goes
quiet: merge duplicate notes, mark superseded facts (keep the old line, append "(replaced YYYY-MM-DD)"), flag
contradictions for the user to confirm, keep the `user` scroll short by moving topic detail into topic scrolls, and
summarize old chat histories into a dated digest scroll. Log each rewrite in the audit log so it can be undone.

**Stage 3: SQLite FTS5 search (a day).** When grep-style search is slow or returns too much: one `chronicle.db`
with an FTS5 table of notes (scroll, date, text, confirmed), rebuilt from the markdown on change (markdown stays the
source of truth). Search returns ranked snippets with BM25. Index chats, spells and the soul in the same table with a
`kind` column. No new dependency.

**Stage 4: hybrid semantic search, only if misses show up (days).** Add sqlite-vec in the same database and a
local embedder (EmbeddingGemma or a static model). Embed per note, cache by content hash, fuse BM25 and vector ranks.
Optionally add a one-line context prefix per note (contextual retrieval) and a rerank step with a cheap model. Skip
vector databases (Chroma, LanceDB) and memory frameworks (Mem0, Zep, Letta) unless Gandalf outgrows a single user;
borrow their ideas (Letta's self-edited blocks and sleep-time agent, Zep's validity dates, LangMem's procedural
memory for spells) instead of their infrastructure.

**What to avoid.** Do not build embedding RAG before the index plus on-demand reading is measured; do not let
retrieved text from outside sources become memory without confirmation; do not put changing data before the cache
breakpoint.

## Sources

- Anthropic, Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Anthropic, Introducing Contextual Retrieval: https://www.anthropic.com/news/contextual-retrieval
- Anthropic, Memory tool docs: https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool
- Anthropic, Effective harnesses for long-running agents: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Claude Code memory docs: https://code.claude.com/docs/en/memory
- Claude help, using memory: https://support.claude.com/en/articles/11817273
- Pragmatic Engineer, Building Claude Code with Boris Cherny: https://newsletter.pragmaticengineer.com/p/building-claude-code-with-boris-cherny
- Zenn (Japanese) quoting Cherny on RAG vs agentic search: https://zenn.dev/knowledgesense/articles/d015f1b810c05a
- OpenAI, Memory and new controls for ChatGPT: https://openai.com/index/memory-and-new-controls-for-chatgpt/
- Reverse engineering ChatGPT memory (secondary): https://llmrefs.com/blog/reverse-engineering-chatgpt-memory and https://www.gigazine.net/gsc_news/en/20251226-reverse-engineered-chatgpt-memory-system
- Study of ChatGPT memory entries: https://arxiv.org/pdf/2602.01450
- Cursor, Securely indexing large codebases: https://cursor.com/blog/secure-codebase-indexing
- Cursor, Improving agent with semantic search: https://cursor.com/blog/semsearch
- Cursor forum, Memories removed: https://forum.cursor.com/t/are-my-memories-gone/144057
- Windsurf, Cascade memories: https://docs.windsurf.com/windsurf/cascade/memories
- Devin, Knowledge: https://docs.devin.ai/product-guides/knowledge
- Google, Gemini past chats: https://support.google.com/gemini/answer/16598469 ; Temporary chats: https://blog.google/products/gemini/temporary-chats-privacy-controls/ ; Building personal intelligence: https://ai.google/static/documents/building_personal_intelligence.pdf ; 9to5Google: https://9to5google.com/2026/02/26/gemini-past-chats-free/
- Meta, Building toward a smarter assistant: https://about.fb.com/news/2025/01/building-toward-a-smarter-more-personalized-assistant/ ; TechCrunch: https://techcrunch.com/2025/01/27/meta-ai-can-now-use-your-facebook-and-instagram-data-to-personalize-its-responses
- Manus, Context engineering lessons: https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus
- MemGPT paper: https://arxiv.org/abs/2310.08560 ; Letta memory blocks: https://letta.com/blog/memory-blocks ; Letta agent memory: https://www.letta.com/blog/agent-memory ; Letta architecture docs: https://docs.letta.com/guides/agents/architectures/memgpt
- Letta, Sleep-time compute: https://letta.com/blog/sleep-time-compute ; paper: https://arxiv.org/abs/2504.13171
- Letta, Benchmarking AI agent memory (filesystem): https://www.letta.com/blog/benchmarking-ai-agent-memory
- Mem0 paper: https://arxiv.org/abs/2504.19413
- Zep paper: https://arxiv.org/abs/2501.13956
- LangMem SDK launch: https://blog.langchain.com/langmem-sdk-launch
- LongMemEval: https://arxiv.org/abs/2410.10813v2 ; repo: https://github.com/xiaowu0162/LongMemEval
- SQLite FTS5: https://sqlite.org/fts5.html ; Simon Willison on SQLite search relevance: https://simonwillison.net/2019/Jan/7/exploring-search-relevance-algorithms-sqlite/
- sqlite-vec (brute force, competitor benchmarks): https://github.com/1yefuwang1/vectorlite and https://marcobambini.substack.com/p/the-state-of-vector-search-in-sqlite
- LanceDB install footprint (secondary): https://effloow.com/articles/lancedb-multimodal-vector-search-production-benchmark-2026
- Chroma dependencies: https://www.piwheels.org/project/chromadb
- EmbeddingGemma: https://developers.googleblog.com/en/introducing-embeddinggemma/
- SpAIware coverage: https://thehackernews.com/2024/09/chatgpt-macos-flaw-couldve-enabled-long.html ; https://www.schneier.com/blog/archives/2024/10/hacking-chatgpt-by-planting-false-memories-into-its-data.html
