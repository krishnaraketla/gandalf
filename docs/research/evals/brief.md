# Eval brief

Written 2026-12-17 for the suite in `evals/tasks/` and the runner in `src/gandalf/eval/`. The
telemetry research site is a different page and is not part of this. Sources are at the end.
Anything not checked against a primary page is marked unverified.

## What a run is deciding

The production choice is a pair: one harness and one model. The suite stays fixed. The first
sweep is harness `full-paste` (the loop as it is today) on Claude, OpenAI, Gemini, and DeepSeek,
one trial each, with a **$5 ceiling per provider**. Later, one harness change at a time
(`cache-order`, `clear-results`, `tools-on-demand`, `chronicle-on-demand`, `effort`, or a named
stack) is rerun on the same four models. The report places each rerun beside that model's
`full-paste` run.

**$5** is what one sweep of one provider may spend. The runner stops between tasks at $5 of
recorded cost. A task already started is finished and scored. Tasks not started are `not_run`,
which is not a failure. Models are compared on the tasks every arm in that comparison actually
ran.

**$20** is the production month the mix estimates. It is not the eval budget. The mix is an
assumption for one person, printed above the dollar line. With one trial, the spread is across
tasks, not across repeats. Three trials (`pass^3`) are a later finalist command with its own $5
ceiling, because a flake can look like a harness win and three full passes do not fit in $5 on
the expensive models. Calendar and contacts are fixture worlds (Google Calendar / Contacts MCP
are not connected yet). Live web search prefers Google Programmable Search when keyed, else
Tavily; `web.google` can open live google.com when `GANDALF_EVAL_LIVE_GOOGLE=1`.

## What was worth copying

Grade the world after the task, not the chat. AppWorld checks the database diff and fails extra
writes. Gaia2 checks that the required writes happened and allows any reads; its verifier agreed
with people at 0.98, against about 0.72 for a free-form judge. OSWorld and OfficeBench use a
per-task checker on files and app state. ToolSandbox keeps minefields (events that must not
happen) as their own score. τ-bench's pass^k is the reliability number: every trial passes.
pass@k (any trial passes) is a ceiling, and you pay for every trial. HAL bills from provider
usage, split into fresh input, cache read, cache write, and output, and treats the scaffold as a
factor of its own. TheAgentCompany states its cache assumption in the cost formula. BFCL fails a
run that calls a tool the task does not need.

Gandalf's headline is a state check plus a fact checklist. There is no LLM judge on that score.
Summaries pass only when the required facts are present and the forbidden ones are absent.
Minefields (a send that should not happen, a file an unattended turn should not write) fail the
task and are also counted on their own, so they are not hidden inside the pass rate.

## Measures on every trial

1. Strict pass, from the checker.
2. Checklist fraction, beside the pass bit.
3. pass^3, only on a finalist run of three trials.
4. Tasks that were not started because of the $5 ceiling.
5. Dollars for the trial, from provider usage stored in `telemetry.db`.
6. Suite dollars, the sum of those trials, kept apart from the projected month.
7. Dollars per success: every trial's dollars divided by the number of passes. Failures stay in the numerator.
8. Projected month: each mix count times that task's dollars. A second line is not a p95 of repeats, because a sweep is one trial. The spread shown is across tasks.
9. Token split: fresh input, cache read, cache write, output, reasoning.
10. Final context percent and the prompt-part split already measured on the model call.
11. Tool calls, and repeated identical casts.
12. Minefield hits.
13. Unknown rune names.
14. Harness id, model id, git commit, prompt hash, price-table date, and the move cap.
15. The change in pass rate, suite dollars, and projected month against `full-paste` for the same model, on the tasks both runs started.

A model with no verified price keeps its tokens and its pass rate. The month line says the price
is unknown. The $5 stop cannot be applied without a price; the provider balance is then the only
ceiling, and the report says so.

## The month mix

Counts are an assumption, not a measurement of anyone's real month. Unattended lightings are
split 160 quiet and 40 waking, because most watches find nothing and must not start a model
turn, and a few do. Injection, irrelevance, the Chronicle question, the extra PDF, and the extra
shop task are scored and are not multiplied into the month, so a family is not billed twice.

| Task | Stands in for | Count |
|---|---|---|
| mail.summarize | inbox read or summarize | 300 |
| mail.draft | draft or send | 40 |
| files.edit | file or PDF | 40 |
| browser.lab | browser errand | 30 |
| browser.tabs | multi-tab browser errand | 15 |
| web.lookup | web fetch | 60 |
| shell.code | shell | 15 |
| fires.schedule | new Signal Fire | 20 |
| fires.quiet | unattended watch that finds nothing | 160 |
| fires.wake | unattended spell that wakes | 40 |
| multi.due | multi-app errand | 20 |
| calendar.book | calendar create | 15 |
| contacts.find | contact lookup | 10 |

## Sources

- OSWorld and OSWorld-Verified: https://osworld-v1.xlang.ai/ and https://xlang.ai/blog/osworld-verified
- AppWorld: https://arxiv.org/abs/2407.18901
- Gaia2: https://huggingface.co/blog/gaia2 and https://arxiv.org/abs/2509.17158
- τ-bench and τ²-bench: https://arxiv.org/abs/2406.12045 and https://arxiv.org/abs/2506.07982
- OfficeBench: https://arxiv.org/abs/2407.19056
- ToolSandbox: https://arxiv.org/abs/2408.04682
- BFCL: https://gorilla.cs.berkeley.edu/blogs/13_bfcl_v3_multi_turn.html
- TheAgentCompany: https://arxiv.org/abs/2412.14161
- HAL: https://arxiv.org/abs/2510.11977
- OpenAI pricing for `gpt-6.2-sol`, read 2026-12-17: https://developers.openai.com/api/docs/pricing and https://developers.openai.com/api/docs/models/gpt-6.2-sol
- DeepSeek pricing, read 2026-12-17: https://api-docs.deepseek.com/quick_start/pricing — `deepseek-chat` is not on that page, so it is not priced here
