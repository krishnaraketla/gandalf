# Telemetry research

Gathered 2026-12-15 by five research agents, one angle each. The plan built from it is
`docs/observability-plan.md`.

| File | Angle |
|---|---|
| `01-otel-genai-conventions.md` | OpenTelemetry GenAI names (spans, attributes, metrics), each provider's usage fields, context % and cost formulas, prices |
| `02-llm-observability-platforms.md` | What Langfuse, LangSmith, Phoenix, Helicone, Braintrust, Weave, Logfire, OpenLLMetry and Datadog measure, and what is worth copying |
| `03-principles-from-top-companies.md` | Google SRE, RED/USE, Honeycomb wide events, Stripe canonical log lines, Dapper, sampling and the case against keeping everything |
| `04-agent-telemetry.md` | How Claude Code, OpenAI Agents SDK, Google ADK, Semantic Kernel and LangGraph trace agents; a catalogue of agent metrics |
| `05-privacy-and-local-stack.md` | Privacy rules for personal-data telemetry; Python libraries and local backends compared; a recommended stack |

Each file ends with its sources and marks what could not be verified. The GenAI conventions are
still experimental (semconv-genai v0.1.0, 2026-11-21), so expect renames.
