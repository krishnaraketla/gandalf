# Context and token-use research

Gathered 2026-12-15 by two research agents, to plan how Gandalf can use fewer tokens once
telemetry (`docs/observability-plan.md`) shows where they go. No plan yet: Krishna wants to discuss it first.

| File | Angle |
|---|---|
| `01-caching-and-compaction.md` | Prompt caching on each provider, prompt order, clearing old rune results, summarising long chats, loading tools on demand, effort and model choice |
| `02-memory-and-retrieval.md` | How ChatGPT, Claude, Cursor and others keep memory; agentic search vs RAG; memory frameworks; local storage (SQLite FTS5, sqlite-vec); staged approach for the Chronicle |

Each file ends with its sources and marks what could not be verified.
