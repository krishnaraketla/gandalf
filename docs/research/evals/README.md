# Eval research

| File | What it is |
|---|---|
| `brief.md` | The first eval brief (2026-12-17): what a run decides, the measures, the month mix |
| `cost-and-next-harness.html` | Cost findings and the next harness (2026-12-20) |
| `reports/Agentic evals for Gandalf.md` | How the top companies evaluate agents, and 18 changes for Gandalf's harness in order of value for cost (2026-12-24) |
| `site/walkthrough.html` | The same research as a 112-slide deck with ten working figures; open it in a browser, with its folder intact (2026-12-24) |
| `sources.md` | Every link in the notes, sorted into papers, blogs and neither (2026-12-24) |
| `site/explorer.html` | Evalgram: every source as a swipeable post in a social-style feed, in one self-contained file (2026-12-24) |
| `explorer/` | What that page is built from: posts as text files, figures, styles and scripts; `node explorer/build.mjs` rebuilds it |
| `research_notes/Agentic evals for Gandalf/` | The notes behind that report, gathered 2026-12-23 by fourteen research agents, one angle each |

## The notes

| File | Angle |
|---|---|
| `01-anthropic.md` | Anthropic's eval guide, infrastructure noise, postmortems, statistics, Petri, Bloom, plugin evals |
| `02-openai.md` | OpenAI's guides and cookbook, the retired Evals product, its benchmarks and reversals, system cards |
| `03-google-microsoft.md` | Google ADK and Vertex criteria, the outer loop; Microsoft Foundry evaluators, red teaming, GitHub |
| `04-amazon-meta-salesforce-others.md` | AWS gates and AgentCore, Meta's Gaia2 verifier and Rule of Two, Salesforce, Apple, Databricks, Snowflake |
| `05-coding-agent-companies.md` | Cognition, Cursor, Vercel, OpenHands, Factory, Augment: harness against model, online signals |
| `06-product-companies.md` | Sierra, Intercom, Dropbox, Shopify, Glean, Harvey and others: simulations, judges, release gates |
| `07-benchmarks-and-validity.md` | Benchmarks of 2025–2026, audits that found them broken, rules for a small private suite |
| `08-frameworks-and-tooling.md` | Inspect AI, Harbor, Claude Code plugin evals and the commercial platforms: design ideas to copy |
| `09-graders-judges-error-analysis.md` | Outcome against trajectory, LLM judges and calibration, fact checklists, error analysis |
| `10-statistics-reliability-cost.md` | Intervals at 24 tasks, paired comparisons, pass^k, noise, spending trials on a small budget |
| `11-safety-and-security.md` | Prompt injection suites, adaptive attacks, permission gates, privacy, unattended runs |
| `12-personal-assistant-capabilities.md` | Memory, simulated users, clarification, timers, persona, browser, mail and calendar |
| `13-production-and-lifecycle.md` | Starting and growing a suite, gating, model upgrades, online signals, trace to task |
| `14-gandalf-current-harness.md` | A code-level survey of Gandalf's own harness and ledger as of 2026-12-23 (not web research) |

Each notes file tags every finding by how it was checked: primary page read, vendor, secondary, or
search summary only. Pages were read through a summarising fetch tool, so nothing in the notes or
the report is a verbatim quote.
