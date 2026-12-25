# Agent evals as an ongoing engineering process: lifecycle, CI gates, online evaluation and the trace-to-test flywheel (as of December 2026)

Reading notes for the report writer:

- **Verified** means I fetched the page itself in this session. **Unverified (snippet)** means I only saw a search-result summary and did not open the page; treat numbers there as illustrative.
- **Vendor** marks a source that sells an eval or observability product.
- Dates are publication dates as shown on the page, unless stated otherwise.
- The last section, "Applicability", was requested by the assignment in addition to the per-question sections.

## 1. Eval-driven development: how suites are started, grown and owned, and what critics say

### Takeaway
The labs and the practitioner literature agree on the loop: start small from real failures, read transcripts, split the suite into a capability set to climb and a regression set held near 100%, and graduate tasks from one to the other. They disagree on whether to write evals before behaviour exists. Anthropic says yes for planned capabilities; Husain and Shankar say generally no, because you should measure failures you have observed. The 2025 "evals vs vibes" debate ended in a synthesis that offline evals are regression protection, production monitoring finds the unknowns, and systematic dogfooding counts as evaluation only when it is done by a domain expert who writes things down.

### Cited Findings

**Anthropic's roadmap (verified, 9 Jan 2026)**
- Anthropic's "Demystifying evals for AI agents" gives a numbered roadmap from zero to a mature suite, steps 0 to 8. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Step 0: "20-50 simple tasks drawn from real failures is a great start." Evals get harder to build the longer a team waits. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Step 1: seed tasks from the manual checks already done before release, common user tasks, the bug tracker and the support queue, prioritised by user impact. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Step 2: "A good task is one where two domain experts would independently reach the same pass/fail verdict." Each task needs a known working reference solution. With frontier models a 0% pass rate over many trials "is most often a signal of a broken task." — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Step 3: build balanced sets that test both where a behaviour should occur and where it should not. Anthropic's web-search eval for Claude.ai tested over- and under-triggering and took "many rounds of refinements." — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Step 4: every trial starts from a clean state. Shared state caused correlated failures and, in one case, Claude gained "an unfair advantage" by reading git history from earlier trials. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Step 5: prefer deterministic graders, use LLM graders where needed, use humans sparingly to validate. Grade "what the agent produced, not the path it took." Give LLM judges an "Unknown" option and one judge per dimension. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Step 6: "Read the transcripts!" Failures "should seem fair." — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Step 7: watch for saturation. "An eval at 100% tracks regressions but provides no signal for improvement." "As a rule, we do not take eval scores at face value" until someone has read transcripts. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Step 8: long-term ownership. A dedicated evals team owns core infrastructure; domain experts and product teams contribute tasks; non-engineers may contribute tasks as PRs. Anthropic recommends eval-driven development, meaning evals that define a planned capability before the agent can do it. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Capability evals should start at a low pass rate to give a "hill to climb". Regression evals should sit near 100%. Once a capability eval reaches a high pass rate it graduates into the regression suite and is run continuously. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- pass@k is the chance of at least one success in k tries; pass^k is the chance all k succeed. A 75% per-trial rate gives about 42% for pass^3. Anthropic calls pass^k essential for customer-facing agents. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Anthropic's comparison of methods: automated evals are fast and can run on every commit but can create false confidence; production monitoring is reactive and lacks ground truth; A/B tests are slow and need traffic; user feedback is sparse and self-selected; manual transcript review does not scale. The "most effective teams combine these methods." — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Harness and grader bugs are common: Opus 4.5 scored 42% on CORE-Bench until rigid grading (penalising "96.12" against "96.124991…"), ambiguous specs and irreproducible tasks were fixed, after which it reached 95% with a less constrained scaffold. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

**Husain and Shankar: error analysis first (verified)**
- The FAQ describes the loop as: analyse traces to find failure modes, turn the important ones into targeted evals, rerun to check improvement. — [Hamel Husain and Shreya Shankar, evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Date caveat: my fetch reported the FAQ page as published 18 Sep 2026 and modified 28 Nov 2026. I could not confirm this against the page header by eye, and the FAQ circulated in earlier forms in 2025 (from memory). — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Open coding: a domain expert writes free-text notes on each trace, at least 30 traces before looking at any LLM suggestions, focusing on the first failure in each trace. Axial coding then groups notes into a failure taxonomy with counts. Continue to "theoretical saturation". — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- On eval-driven development the FAQ's answer is generally no: there are too many possible failure modes to anticipate, so write evaluators for errors you observe. The exception is a clear constraint such as "never mention competitors." — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- "we've spent 60-80% of our development time on error analysis and evaluation." A 100% pass rate may mean the eval is not challenging the system. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Minimum viable setup: about 30 minutes reviewing 20 to 50 outputs whenever a significant change is made, with one domain expert, in a notebook or custom interface. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Lenny's Podcast show notes for the Husain/Shankar episode (25 Sep 2025) say "Always start with error analysis (don't jump into writing evals)", "Evals are the new PRDs", and promise "30 minutes per week after initial setup." These are show notes, not speaker quotes; the transcript is paywalled. — [Lenny's Newsletter](https://www.lennysnewsletter.com/p/why-ai-evals-are-the-hottest-new-skill)

**OpenAI's eval flywheel (verified, 6 Oct 2025)**
- The OpenAI cookbook recipe by Neel Kapse and Hamel Husain names three repeating phases: Analyze (annotate failures), Measure (dataset plus graders, set a baseline), Improve (targeted prompt or system changes until failure rates are "acceptably low"). The page is now marked archived. — [OpenAI Cookbook](https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel)
- It suggests open coding on "around 50" failing traces, then axial coding into categories. — [OpenAI Cookbook](https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel)

**Vercel v0 (verified, 17 Oct 2024; older than the preferred window)**
- "every GitHub pull request that impacts the output pipeline includes eval results." Safety and refusal evals are kept at 100%; other evals are allowed to fail, and new failing prompts are added to drive improvement. — [Vercel](https://vercel.com/blog/eval-driven-development-build-better-ai-faster)
- Feedback from users and internal dogfooding "pours back into evals", including implicit signals such as rephrasing or abandoning a query. LLM-graded evals cost "1.5x to 2x more" than code-graded ones. — [Vercel](https://vercel.com/blog/eval-driven-development-build-better-ai-faster)

**The 2025 critics and the replies (verified)**
- Ben Hylak (Raindrop, vendor; 5 Sep 2025) argues offline evals are "adversarially selected" lists of known problems, that capable agents are "harder to test deterministically", and that "The agents are too much to test. But not too much to monitor." He recommends production signals and A/B experiments. — [Raindrop](https://www.raindrop.ai/blog/thoughts-on-evals)
- Hylak still grants that "evals are great at preventing regressions", and suggests roughly 100 smoke-test cases for known issues plus production monitoring. — [Raindrop](https://www.raindrop.ai/blog/thoughts-on-evals)
- Shreya Shankar's reply (5 Sep 2025) defines evals as "the systematic measurement of application quality" and says "Looking at outputs, noticing what feels off, dogfooding your own product, making changes: that is evaluation." — [Shreya Shankar](https://www.sh-reya.com/blog/in-defense-ai-evals/)
- Shankar says rigour can be lower in two cases: where post-training already covers the task ("Coding evals are so heavily represented in posttraining that, in practice, someone else has already done a large part of the evals for you"), or where a team with strong domain expertise dogfoods continuously. — [Shreya Shankar](https://www.sh-reya.com/blog/in-defense-ai-evals/)
- The Lenny's Podcast show notes list a chapter titled "Why dogfooding isn't enough for most AI products" and call the "you don't need evals" stance "misleading." — [Lenny's Newsletter](https://www.lennysnewsletter.com/p/why-ai-evals-are-the-hottest-new-skill)
- Unverified (snippet): a third-party transcript summary says Shankar treats A/B tests as a form of eval and advises grounding A/B hypotheses in error analysis first. — [transcript wiki](https://transcripts-wiki-7ve.pages.dev/transcripts/hamel-husain-and-shreya-shankar-on-evals)
- Unverified (snippet, vendor): LangWatch concedes that with plentiful traffic and cheap mistakes, leaning on A/B tests and keeping evals as smoke tests may be reasonable. — [LangWatch](https://langwatch.ai/blog/are-evals-dead)

**What happened to a team that leaned on dogfooding (verified, April 2026)**
- Anthropic's 23 April 2026 postmortem covers three Claude Code regressions shipped between 4 March and 16 April 2026. One prompt change passed "multiple weeks of internal testing" with "no regressions in the set of evaluations we ran", and a broader ablation later showed a 3% drop. — [Anthropic postmortem](https://www.anthropic.com/engineering/april-23-postmortem)
- A caching bug in the same postmortem passed code review, unit tests, end-to-end tests, automated verification and dogfooding, because it occurred only in sessions idle for over an hour. — [Anthropic postmortem](https://www.anthropic.com/engineering/april-23-postmortem)
- InfoWorld's commentary (Matt Asay, 4 May 2026) says none of the three tripped an internal flag while users complained almost at once. — [InfoWorld](https://www.infoworld.com/article/4166247/improving-ai-agents-through-better-evaluations.html)

### Inferences
- The disagreement over eval-driven development is narrower than it looks. Anthropic's version applies to planned capabilities with a clear outcome; Husain and Shankar's objection applies to guessing failure modes. A suite built from observed failures plus a few spec-like capability tasks satisfies both.
- The suite Anthropic recommends as a starting point (20 to 50 tasks) is the same size as a hand-written suite of about two dozen tasks, so the next step for such a suite is not more tasks but the capability/regression split, trials, and a source of new tasks from real use.
- Shankar's two conditions for lower rigour (developer is the domain expert, continuous dogfooding) both hold for a tool whose developer is its main user. The April 2026 postmortem shows the limit of that: dogfooding misses failures that only appear in usage patterns the developer does not hit, such as stale sessions.

### Gaps
- I did not find a primary statement from the Claude Code team making the "no evals" claim; I only found responses to it.
- The swyx and Jason Liu posts that Shankar links were not read.
- Braintrust's and LangChain's own "how to start" write-ups were not fetched; the Replit and Descript conference session pages give only abstracts.

## 2. CI and release gating

### Takeaway
The common shape is three tiers: deterministic tests with a fake or replayed model on every change, a small live-model smoke subset on changes that touch behaviour, and the full suite nightly or before release. Published thresholds vary widely, and the better advice is to gate on per-task regressions against a baseline with repeats, not on a round aggregate number. A gate that flakes gets ignored, so teams start it as informational and promote it once its false-positive rate is known.

### Cited Findings

**Tiering and triggers**
- Husain and Shankar: CI datasets are small and purpose-built, "in many cases 100+ examples"; cost matters because tests run often; "Favor assertions or other deterministic checks over LLM-as-judge evaluators." — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- "The more expensive the eval, the greater benefit it needs to provide to justify running it frequently." — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Anthropic's course material on continuous evals in CI (verified; date not shown) runs the suite on every pull request but skips it when the agent's instruction file, config directory and evals directory are unchanged, and also runs it nightly on a cron (`0 2 * * *`). — [Anthropic Academy](https://academy.claude.com/courses/ai-native-sdlc-playbook/continuous-evals-in-ci)
- Same source: the default threshold is that every eval must pass; for a suite of 20 to 50 evals a team "may set a lower one"; the threshold is enforced as a merge check. It does not cover repeated trials or flakiness. — [Anthropic Academy](https://academy.claude.com/courses/ai-native-sdlc-playbook/continuous-evals-in-ci)
- A one-developer agent project (the "Bob" agent on gptme, 12 Mar 2026; verified) runs "3 tests, cheap model, strict timeout, non-blocking informational output" per PR, and a full suite of "100+ tests that runs daily." — [TimeToBuildBob](http://timetobuildbob.com/blog/eval-as-ci-behavioral-quality-gate)
- That gate triggers only on changes to behaviour-affecting directories (tools, model layer, prompts), not on docs or test-only changes. — [TimeToBuildBob](http://timetobuildbob.com/blog/eval-as-ci-behavioral-quality-gate)
- Its cost and runtime: about 60 seconds per test in parallel, under 90 seconds wall-clock, "~$0.02–0.05 per PR run", about $2.50 a month at 50 PRs, using a small model (`claude-haiku-4-5`). — [TimeToBuildBob](http://timetobuildbob.com/blog/eval-as-ci-behavioral-quality-gate)
- Unverified (snippet, vendor guides): one guide suggests a sampled subset of about 100 cases per PR with the full suite pre-deploy and nightly; another suggests deterministic tool-call checks on every PR and LLM-judge regression nightly. — [Confident AI](https://www.confident-ai.com/knowledge-base/guides/llm-regression-testing), [Future AGI](https://futureagi.com/blog/ci-cd-for-ai-agents-best-practices-2026/)

**Thresholds, "no regression" rules and flakiness**
- Bob's inclusion rule: "only include tests where the baseline pass rate on the current model is ≥85%." The gate starts non-blocking and becomes required after 30 days only if its false-positive rate is "<10%." Phase 2 adds N=2 repeats. — [TimeToBuildBob](http://timetobuildbob.com/blog/eval-as-ci-behavioral-quality-gate)
- Same source: a gate that "randomly blocks merges on good PRs is worse than no gate at all." — [TimeToBuildBob](http://timetobuildbob.com/blog/eval-as-ci-behavioral-quality-gate)
- Braintrust (vendor, 29 May 2026; verified): schema-type checks may need a perfect score; for judge scorers set the threshold below the judge's measured agreement with human reviewers; run a new judge scorer in shadow mode before making it blocking. — [Braintrust](https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests)
- Vercel keeps safety and refusal evals at 100% while letting other evals fail. — [Vercel](https://vercel.com/blog/eval-driven-development-build-better-ai-faster)
- Anthropic's regression evals should sit near 100%, and reliability-critical agents should be judged on pass^k. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Unverified (snippet): NVIDIA's NeMo Evaluator docs describe a regression gate that compares baseline and candidate with a maximum allowed drop and repeats, to separate real regressions from noise. — [NVIDIA NeMo Evaluator](https://docs.nvidia.com/nemo/evaluator/0.3.0/deployment/ci-regression.html)
- Unverified (snippet): practitioner posts recommend calibrating the threshold to the suite's run-to-run variance and gating on per-slice deltas because an overall score hides slice regressions; one vendor example used a blocking 70% pass threshold. — [dev.to](https://dev.to/geekindata/agent-evals-can-a-score-block-a-release-1b4o), [Harness](https://www.harness.io/blog/catch-ai-regressions-before-they-ship-with-ai-evals-in-ci-cd)

**Versioning what is under test**
- Anthropic's April 2026 postmortem commits to "run a broad suite of per-model evals for every system prompt change to Claude Code", to line-by-line ablations of prompt changes, and to new tooling that makes prompt changes easier to review and audit. — [Anthropic postmortem](https://www.anthropic.com/engineering/april-23-postmortem)
- Braintrust says a failed trace should be stored with prompt version, model version, system prompt and feature flags, because without them you cannot tell whether a prompt change, a model swap or a workflow change caused the failure. — [Braintrust](https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests)
- Anthropic's course material treats the agent's instruction file, skills and hooks as versioned config that is regression-tested like code, and pins each eval's starting code to a commit. — [Anthropic Academy](https://academy.claude.com/courses/ai-native-sdlc-playbook/continuous-evals-in-ci)

**Deterministic replay vs live-model evals**
- Unverified (snippet): Docker's cagent records a session to a YAML "cassette" kept in version control and replays it with a fake-model flag, normalising tool-call IDs because the model generates new random IDs each request; the team re-records when instructions change significantly. — [Docker](https://www.docker.com/blog/deterministic-ai-testing-with-session-recording-in-cagent/)
- Unverified (snippet): other record/replay tools match recorded turns by a SHA-256 key, sort tool calls canonically to avoid ordering flakiness, and offer trace diffs that flag trajectory changes plus budget assertions on call counts and cost. — [coding-agent-vcr](https://pypi.org/project/coding-agent-vcr/), [TraceOps](https://pypi.org/project/TraceOps/)

**Detecting provider-side model changes**
- Anthropic's 2025 infrastructure postmortem says "The evaluations we ran simply didn't capture the degradation users were reporting" and "we relied too heavily on noisy evaluations." One bug affected about 0.8% of Sonnet 4 requests. Anthropic committed to more sensitive evals and to running evals continuously on production systems. — [Anthropic 2025 postmortem](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues)
- Unverified (snippet): "Log Probability Tracking of LLM APIs" (arXiv 2512.03816, December 2025) reports that a single input token and a single output token with logprobs are enough to detect API-side model changes that other monitoring misses. It needs a provider that exposes logprobs. — [arXiv 2512.03816](https://arxiv.org/abs/2512.03816)
- Unverified (snippet, practitioner posts): send a fixed "canary" prompt set on a schedule per model ID, score with programmatic checks against a known-good baseline, and do not assume a pinned dated model is immutable. — [dev.to](https://dev.to/gabrielanhaia/your-llm-got-quietly-dumber-last-week-your-dashboards-have-no-idea-573b), [dev.to](https://dev.to/byteio_3726/pin-behaviors-across-model-swaps-1824)

### Inferences
- A ledger keyed by harness id, model id, git commit and prompt hash already holds what a "no regression on previously passing tasks" gate needs: the baseline is the last accepted row per task for the same model id.
- The one-developer gptme gate is the closest published analogue to a personal project: tiny smoke subset, cheap model, path-triggered, informational first. Its numbers (85% baseline inclusion, 30-day trial, under 10% false positives) are one person's choices, not an industry standard.
- No source I read describes hashing tool schemas specifically. Record/replay tools hash the request; teams version the prompt and model. Adding a tool-schema hash to the ledger key is a reasonable extension but I found no published precedent.

### Gaps
- I found no primary account from a large product company of exactly which evals run per commit, nightly and pre-release, with thresholds. Most specifics come from vendor guides or individual posts.
- Snapshot testing of rendered prompts (a diff of the full assembled prompt as a test artefact) was not described in any source I opened.

## 3. Model upgrade and multi-provider qualification

### Takeaway
Published procedure is thin, but the pieces are consistent: rerun the fixed suite on the candidate, compare per task along with cost and latency, re-tune the harness for the new model before judging it, then expose it to real use gradually. The strongest evidence is that harness changes can move scores as much as a model change, so a model swap judged on an untuned harness is misleading.

### Cited Findings
- Anthropic: teams without evals face "weeks of testing" when a new model arrives, while teams with evals can upgrade "in days". Evals also give baselines for latency, token usage, cost per task and error rates. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Descript (Code w/ Claude, 7 May 2026; abstract only) built a rubric-driven, replayable eval system from real user projects that reports quality, cost, latency, error and token signals "in under 6 hours per model change", later driven by real user dissatisfaction signals. — [Code w/ Claude session](https://claude.com/code-with-claude/session/sf-ext-evals-for-subjective-stateful-agents)
- Replit (Code w/ Claude, 6 May 2026; abstract only): "Most teams shipping AI products can't build evals that predict how a model will actually perform in production"; the talk covers an offline/online loop and evals that help teams adopt new models. — [Code w/ Claude session](https://claude.com/code-with-claude/session/sf-evaluating-and-improving-replit-agent-at-scale)
- LangChain (vendor, 17 Feb 2026; verified): with the model fixed at `gpt-5.2-codex`, harness-only changes raised a coding agent's Terminal Bench 2.0 score from 52.8% to 66.5%. "We only tweaked the harness and kept the model fixed." — [LangChain](https://www.langchain.com/blog/improving-deep-agents-with-harness-engineering)
- Same post: a Claude Opus 4.6 run scored 59.6% on an earlier harness version because the improvement loop had not been run for that model. The advice is to "Tailor Harnesses to Models." — [LangChain](https://www.langchain.com/blog/improving-deep-agents-with-harness-engineering)
- Same post on reasoning budget: maximum reasoning everywhere scored 53.9% because of timeouts, against 63.6% at the next level down; a mixed budget (highest for planning and verification, lower for implementation) reached 66.5%. — [LangChain](https://www.langchain.com/blog/improving-deep-agents-with-harness-engineering)
- Anthropic's April 2026 postmortem: lowering Claude Code's default reasoning effort from high to medium was judged acceptable on internal evals ("slightly lower intelligence") but users disagreed; Anthropic called it "the wrong tradeoff" and reverted it on 7 April. — [Anthropic postmortem](https://www.anthropic.com/engineering/april-23-postmortem)
- The same postmortem adds, for changes that could trade off against intelligence, "soak periods, a broader eval suite, and gradual rollouts", and gates model-specific prompt changes to the model they target. — [Anthropic postmortem](https://www.anthropic.com/engineering/april-23-postmortem)
- Husain and Shankar: do not treat switching models as the main lever without evidence; start with error analysis to see whether the model is the problem. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Unverified (snippet, vendor and individual posts): a common sequence is offline evals on a regression set, then shadow traffic, then a small canary, then graduated rollout. For agents the shadow path must stub side-effecting tools, or the shadow run sends the email too. One guide suggests a canary of at least 24 hours and ideally a week. — [dev.to](https://dev.to/saurav_bhattacharya/shadow-deployments-for-ai-agents-canary-your-prompt-changes-before-they-burn-production-k66), [Arize glossary](https://arize.com/glossary/shadow-testing-llms-agents/), [pattern guide](https://tonyx1998.github.io/modern-ai-engineer-guide/docs/patterns/pattern-model-swaps)

### Inferences
- A fair model comparison needs two runs of the candidate: once on the current harness (what a drop-in swap would give) and once after a few rounds of per-model prompt tuning (what the model can give). LangChain's 59.6% versus 66.5% gap is the size of error the first run alone can make.
- Reasoning effort is a harness parameter that deserves its own row in the comparison. Two verified sources show it moving results in opposite directions: lower effort cost perceived quality at Anthropic, and maximum effort cost score through timeouts at LangChain.
- For a single user, "shadow traffic" becomes replaying one's own recent sessions against the candidate with write tools stubbed, and "canary" becomes a soak week on the candidate with the failure journal open.

### Gaps
- No primary engineering post from a large company laid out a full model-switch checklist with thresholds. The Descript and Replit talks probably contain one, but only abstracts were available.
- I found no published account of multi-provider qualification that covers provider-specific tool-calling quirks.

## 4. Online evaluation and monitoring, and the OpenTelemetry mapping

### Takeaway
Online evaluation means cheap checks on every trace, an expensive judge on a sample, and implicit user signals attached to traces as scores. Explicit ratings are too rare to rely on. Outcome signals (was the draft sent unedited, was the action undone) are the strongest. OpenTelemetry's GenAI conventions give a vocabulary for this, but they are still in Development status and moved to their own repository in 2026.

### Cited Findings

**Sampling and scoring**
- Husain and Shankar: in production, sample live traces and run evaluators asynchronously; reference-free judges are more likely because there is no expected output; track confidence intervals and investigate when the lower bound crosses the threshold. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Run cheap checks on every trace and an expensive judge on a nightly sample. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Guardrails are inline, synchronous and deterministic with "typically a few milliseconds of latency budget"; evaluators run after the response. Slow LLM judges are rarely used synchronously. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Sampling methods from most exploratory to most targeted: random, clustering, extreme values, evaluator-flagged, user feedback. Keep some random traces in every batch. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- For multi-turn work, start with one pass/fail for the whole conversation, then find the first upstream failure. Transition failure matrices (last successful state by first failing state) locate where agents break. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Braintrust (vendor): register the same scorer used in CI as an online scoring rule with sampling, so one failure mode is watched in both places. — [Braintrust](https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests)
- Unverified (snippet, vendor): Arize recommends running a new online evaluator once over recent historical traces to get a baseline before leaving it on. — [Arize docs](https://arize.com/docs/ax/learn/courses/ai-engineering-loop/evaluate/production-traffic)

**Implicit signals**
- Langfuse (vendor; verified; no date shown) sorts production signals into four kinds: explicit ratings; behavioural (regenerate, stop mid-stream, copy, switch model and retry, accept or dismiss a suggestion, undo an accepted suggestion, interrupt the agent); conversational (rephrasing, correcting the agent, "try again", quoting an error back, frustration, thanks); and outcome (a draft sent unedited, a ticket reopened, accepted code still present at commit, a PR reverted). — [Langfuse Academy](https://langfuse.com/academy/monitoring/capturing-signals)
- Langfuse calls outcome signals the strongest because they are grounded in the environment, and advises separating steering ("play something calmer") from correction ("I said calmer"). — [Langfuse Academy](https://langfuse.com/academy/monitoring/capturing-signals)
- In Meta's production assistant "about 0.1% of model messages receive a positive emoji reaction", citing Han et al., arXiv 2505.14946. — [Langfuse Academy](https://langfuse.com/academy/monitoring/capturing-signals)
- Signals should be stored "as scores on your traces". Negative traces are entry points for error analysis; positives show acceptance, not quality; unlabeled traces are missing data, not evidence either way. — [Langfuse Academy](https://langfuse.com/academy/monitoring/capturing-signals)
- Hylak lists "manual signals" (thumbs, regenerations, model switching) and "semantic signals" (small custom models that flag things like an agent stuck in a loop). — [Raindrop](https://www.raindrop.ai/blog/thoughts-on-evals)
- Unverified (snippet): retries are not negative by default; pair a regeneration rate with a retry-to-completion rate, and check latency and tool errors first, because slow or failed calls cause retries that look like dissatisfaction. — [LogRocket](https://blog.logrocket.com/product-management/ai-user-behavior/)
- Unverified (snippet): an Adobe paper on an enterprise assistant notes implicit feedback is passive and may not reflect true preference. — [arXiv 2407.12003](https://arxiv.org/html/2407.12003v2)

**Alerting**
- LangSmith Engine (vendor, public beta, 13 May 2026; verified) detects failures from explicit errors ("tool call failures, timeouts"), online evaluator failures, trace anomalies ("latency spikes, token blowouts, unexpected step counts"), negative user feedback, and users asking for things the agent was not built for. — [LangChain](https://langchain.com/blog/introducing-langsmith-engine)
- LangChain's harness work added loop detection as middleware that tracks per-file edits and nudges the agent after N edits. — [LangChain](https://www.langchain.com/blog/improving-deep-agents-with-harness-engineering)

**Privacy**
- Anthropic's 2025 postmortem: "Our internal privacy and security controls limit how and when engineers can access user interactions with Claude", which "prevents engineers from examining the problematic interactions"; the remedy was tooling to debug user-reported feedback "without sacrificing user privacy" and the `/bug` and thumbs-down channels. — [Anthropic 2025 postmortem](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues)

**OpenTelemetry GenAI**
- The GenAI semantic conventions page on opentelemetry.io is now a notice that the conventions moved to a dedicated repository. — [OpenTelemetry](https://opentelemetry.io/docs/specs/semconv/gen-ai/), [semantic-conventions-genai](https://github.com/open-telemetry/semantic-conventions-genai)
- The repository covers spans, metrics and events for GenAI clients, MCP, and provider-specific conventions; its docs folder has sections for gen-ai, mcp, a2a, openai, anthropic, aws and azure, and is marked "Status: Development". — [semantic-conventions-genai docs](https://github.com/open-telemetry/semantic-conventions-genai/tree/main/docs)
- Content capture (instructions, prompts, completions) "is gated by an explicit user opt-in" through `OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT`, with values `NO_CONTENT` (default), `SPAN_ONLY`, `EVENT_ONLY` and `SPAN_AND_EVENT`. — [semantic-conventions-genai docs](https://github.com/open-telemetry/semantic-conventions-genai/tree/main/docs)
- Agent spans include `invoke_agent` and `create_agent`, with `gen_ai.agent.name` set by the agent instrumentation. — [semantic-conventions-genai docs](https://github.com/open-telemetry/semantic-conventions-genai/tree/main/docs)
- An evaluation outcome is an event named `gen_ai.evaluation.result`, which "SHOULD be parented to GenAI operation span being evaluated when possible"; when there is no span ID it should carry `gen_ai.response.id`. — [evaluation.md](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/evaluation.md)
- Google's flywheel post (30 Jun 2026; verified) says agents should emit OTel traces so production traffic can be graded in place, and that its Online Monitors write quality scores to its monitoring service for drift. — [Google Developers Blog](https://developers.googleblog.com/driving-the-agent-quality-flywheel-from-your-coding-agent/)

### Inferences
- For a personal assistant the natural outcome signals are: a drafted mail sent unedited versus edited versus discarded, a calendar or file action undone or redone by hand shortly after, a follow-up message that corrects the agent, and an unattended run whose output was never opened. These map directly onto the Langfuse taxonomy.
- A local sqlite telemetry table maps onto OTel as: one row per model call is an inference span, one row per tool call is a tool-execution span, a session is the conversation id, and a score written later is an evaluation event pointing at the span it judges. Adopting the names costs little and keeps a later export possible.
- The privacy constraint that hampers labs is absent when the developer is the only user. The constraint returns only if traces are sent to a hosted judge or a vendor tool, which is where OTel's content opt-in default is a useful pattern.

### Gaps
- The exact attribute lists for the evaluation event (score value, label, explanation) and for tool-execution spans live in registry pages I could not open; the names commonly cited for them (`gen_ai.evaluation.score.value`, `gen_ai.tool.name`, `gen_ai.conversation.id`, `gen_ai.usage.input_tokens`, `execute_tool`) are from my memory of the pre-move spec and are unverified here.
- I found no published thresholds for alerting on tool-error rate, loop count or cost per session. Sources name the signals but not the numbers.
- Drift detection for the user's own behaviour (as opposed to the model's) was not covered by any source read.

## 5. Trace-to-test flywheel

### Takeaway
The published procedure for turning a failure into a test is: save the trace with its runtime metadata, label the failure mode, reduce it to the simplest case that still fails, write the checker around the violated constraint, deduplicate by failure signature, and add a few passing cases alongside. Clustering tools find new failure modes at scale but humans still choose what enters the dataset. Synthetic cases are a cold-start aid, and held-out data is the stated defence against tuning prompts to the suite.

### Cited Findings

**Failure to test case**
- Braintrust (vendor, 29 May 2026; verified): capture input, output, every tool call with arguments and results, retrieved context, and runtime metadata (prompt version, model version, system prompt, feature flags). — [Braintrust](https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests)
- Label each failure with one of a small set of modes (their five: hallucination, retrieval miss, tool argument error, instruction-follow failure, format violation). Clear failures can be promoted automatically; ambiguous or high-stakes ones go to human review first. — [Braintrust](https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests)
- When no gold answer exists, leave the expected field empty "and encode the violated constraint in the scorer." — [Braintrust](https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests)
- Deduplicate by failure signature and keep one representative per cluster, with related trace IDs in metadata. Do not add a one-off until the pattern recurs across distinct inputs. Add a few successful production traces so fixes do not break working behaviour. — [Braintrust](https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests)
- Husain and Shankar: reproduce a failure with the simplest test that still fails, and use multi-turn tests only when context matters. "N-1 testing" replays a real conversation prefix and tests the next turn. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Husain and Shankar: add representative production failures to the CI dataset to guard against regressions. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Anthropic's course material: each production incident gets an eval, written by the team that owned the incident, which stays in the suite as a regression test. — [Anthropic Academy](https://academy.claude.com/courses/ai-native-sdlc-playbook/continuous-evals-in-ci)
- Unverified (snippet): Microsoft Foundry converts agent traces into versioned evaluation datasets with a sampling step and a row cap. — [Microsoft Learn](https://learn.microsoft.com/en-au/AZURE/foundry/observability/how-to/traces-to-dataset)
- Unverified (snippet, vendor): Datadog's Bits Evals (preview, June 2026) proposes dataset records and evaluators from online evals or user feedback, while engineers still decide which failure groups matter and which traces join the dataset. — [Datadog](https://www.datadoghq.com/blog/bits-evals.md)

**Clustering to find new failure modes**
- Clio (Anthropic, 12 Dec 2024; verified) works in four steps run by a model: extract facets per conversation, cluster semantically, write cluster titles and summaries that omit private details, arrange clusters in a hierarchy. Only aggregated clusters above a minimum size are shown to analysts. It was run on 1 million conversations. The page says the system is now called Anthropic Insights. — [Anthropic](https://www.anthropic.com/research/clio)
- Unverified (snippet, vendor): LangSmith Insights sorts traces into categories and subcategories to show what users ask, how the agent behaves and where it fails; launched October 2025. An unofficial estimate puts cost at $1 to $4 per 1,000 threads. — [LangSmith docs](https://docs.langchain.com/langsmith/insights), [unofficial gist](https://gist.github.com/Dowwie/1dada92c45f80c472c667bb6c99e0e59)
- LangSmith Engine (vendor, beta) "clusters failures into named issues" and for each can open a PR, create an online evaluator, or add a case to the offline suite, with a human reviewing. — [LangChain](https://langchain.com/blog/introducing-langsmith-engine)
- Unverified (snippet): Transluce's Docent now steers users to a coding-agent plugin that builds an analysis plan: a per-transcript reading step judges each run and a second step clusters the results, recursively until categories are actionable. Its refinement agent turns a vague behaviour ("cheating", "rambling") into an operational rubric from labelled disagreements. — [Docent docs](https://docs.transluce.org/analysis/docent-agent), [Docent rubric refinement](https://docs.transluce.org/analysis/rubrics/refinement)
- Google's flywheel skill clusters failures with "Automatic Loss Analysis" once there are ten or more. — [Google Developers Blog](https://developers.googleblog.com/driving-the-agent-quality-flywheel-from-your-coding-agent/)

**Synthetic generation and its limits**
- Define dimensions and combine them into tuples instead of asking for "N examples". OpenAI's example dimensions are channel, intent and persona. — [OpenAI Cookbook](https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel)
- Husain and Shankar: write about 20 tuples by hand first, then generate tuples, then turn each tuple into a natural-language query in a second step. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Synthetic data is unreliable for complex specialised documents, cases you cannot validate and high-stakes domains, and it cannot show how common a failure is in production. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Google: synthetic user-simulator scenarios are a cold-start bootstrap; production data makes the loop "sharp". — [Google Developers Blog](https://developers.googleblog.com/driving-the-agent-quality-flywheel-from-your-coding-agent/)

**Held-out data and overfitting**
- For LLM judges, split labelled examples into roughly 20% train, 40% validation and 40% test; use the test set once at the end. — [OpenAI Cookbook](https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel), [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- LangChain on harness tuning: "Changes that overfit to a task are bad for generalization and can lead to regressions in other Tasks." — [LangChain](https://www.langchain.com/blog/improving-deep-agents-with-harness-engineering)
- Hylak's criticism applies here: suites built from known failures are "adversarially selected" and say little about unknown ones. — [Raindrop](https://www.raindrop.ai/blog/thoughts-on-evals)

### Inferences
- For an agent tested in simulated fixture worlds, "capturing initial state" means writing the relevant slice of the real mailbox, calendar or files into a fixture with names and content replaced, then asserting on end state. None of the sources describes this anonymisation step for stateful personal data; they assume a stateless input row.
- Recurrence before promotion is a useful filter for one person: a failure enters the journal the first time and becomes a task the second time, or the first time if it was costly.
- With a few hundred sessions, model-run clustering in the Clio style (summarise each session, then ask a model to group the summaries) is enough; embedding pipelines are for larger volumes.

### Gaps
- I found no source that documents HDBSCAN or another specific embedding-clustering method for agent traces; that part of the question is unanswered.
- No source gave a procedure for anonymising a personal trace into a reusable fixture.
- No source gave a rule for the size of a held-out task set or how often to rotate it for agent suites.

## 6. Human review operations

### Takeaway
One accountable reviewer, binary judgments with a written note, a fast custom viewer, and a fixed weekly habit are the consistent recommendations. Agreement statistics matter only when there is more than one annotator.

### Cited Findings
- "Start with a benevolent dictator whenever feasible. Only add complexity when absolutely necessary." One domain expert is the final decision-maker on quality. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Cadence: redo error analysis after significant changes with at least 100 fresh traces per cycle, typically every 2 to 4 weeks; between cycles review 10 to 20 outlier traces weekly; new systems weekly, mature ones monthly; always after an incident or metric drift. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- "It is more effective to analyze 100 diverse traces to find patterns than to superficially label thousands." — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Use binary pass/fail. Likert scales drift to the middle and need more samples. To show gradual progress use several binary sub-checks. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- "Build a custom annotation tool" is called "the single most impactful investment"; the authors say teams with one "iterate ~10x faster". — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Viewer features: render outputs in their familiar form, keep context on one screen, hotkeys, a progress count ("Trace 45 of 100"), filtering and search, buttons to add a trace to a dataset or file a bug, and show system outcomes such as database updates, not only the technical trace. For long traces use progressive disclosure and jump to the first upstream failure. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- A single expert is often enough. With several annotators, label independently, measure agreement (Cohen's kappa), discuss disagreements, update the rubric, relabel. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- For an LLM judge, label 100 to 200 examples per failure mode and report true-positive and true-negative rates against the human, because accuracy misleads on imbalanced sets. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/), [OpenAI Cookbook](https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel)
- Anthropic: human graders are the gold standard for calibrating model graders but are expensive and slow; use them sparingly. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Show notes for the Husain/Shankar podcast episode claim "30 minutes per week after initial setup." — [Lenny's Newsletter](https://www.lennysnewsletter.com/p/why-ai-evals-are-the-hottest-new-skill)

### Inferences
- A solo developer is the benevolent dictator by default, so inter-annotator agreement reduces to self-consistency: relabel a small sample of old traces blind every few months and see whether verdicts hold.
- The viewer advice translates to a page over the existing telemetry store: one session per screen, tool results collapsed, end-state diff shown, keys for pass, fail and "promote to task".

### Gaps
- The "read 20 traces a week" figure in the question was not found as a quote; the nearest verified figures are 10 to 20 outlier traces weekly and 20 to 50 outputs per significant change.
- No source described annotation-queue operations (assignment, reservation, SLAs) in a way I could verify; only vendor product pages mention them.

## 7. Self-improving loops

### Takeaway
Automated improvement against an eval suite works in published cases, with a human approving changes and an independent grader. The documented risks are prompt-level overfitting, selection noise under a weak judge, and optimisers learning to exploit the grader. The credible protocols hold out whole topics, use several seeds, and keep the grader out of the optimiser's reach.

### Cited Findings
- LangChain's loop: fetch experiment traces, spawn parallel error-analysis agents, have a main agent synthesise findings, then make targeted harness changes with optional human verification. The authors compare it to boosting. It produced the 52.8% to 66.5% gain. — [LangChain](https://www.langchain.com/blog/improving-deep-agents-with-harness-engineering)
- Google's coding-agent skill runs prepare data, run inference, grade, analyse failures, optimise and iterate. "The optimizer never grades its own work"; the skill "proposes; you approve." — [Google Developers Blog](https://developers.googleblog.com/driving-the-agent-quality-flywheel-from-your-coding-agent/)
- Google reports one instruction fix cutting an "ignored revision" verdict from 21% to 5%, and advises trusting "the deltas between runs more than any single number as an absolute grade." A blended task-success score of 0.80 hid a failed criterion. — [Google Developers Blog](https://developers.googleblog.com/driving-the-agent-quality-flywheel-from-your-coding-agent/)
- OpenAI's prompt optimizer uses outputs, annotation columns and graders to propose an improved prompt. — [OpenAI Cookbook](https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel)
- Husain and Shankar: inspect judge disagreements by hand before automated tuning; tools such as GEPA can take hundreds or thousands of evaluator runs. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- GEPA is a reflective prompt optimiser that keeps a Pareto front of candidates (arXiv 2507.19457, July 2025). Unverified (snippet) beyond title and summary. — [arXiv 2507.19457](https://arxiv.org/abs/2507.19457)
- A deep-research agent study (arXiv 2610.12601, 8 Oct 2026; abstract verified) applied GEPA with topic-disjoint train, validation and test splits and three seeds. Held-out reward rose from 0.702 to 0.781, with a 95% interval of 0.051 to 0.107 on the gain. — [arXiv 2610.12601](https://arxiv.org/abs/2610.12601)
- Same study: nearly half the winning prompt was a memorised answer key that earned no reward; the validation-to-held-out gap came from small-sample selection under a noisy judge. Per-dimension feedback was the causal ingredient, and collapsing it to one scalar made held-out transfer negative. The authors call for "held-out topics, multiple seeds, and verifier ablations." — [arXiv 2610.12601](https://arxiv.org/abs/2610.12601)
- Karpathy's autoresearch (March 2026; verified) lets an agent edit only `train.py`, trains for a fixed 5 minutes, keeps a change only if one metric improves, and leaves the evaluation code in `prepare.py` untouched; the human edits only the instruction file. — [karpathy/autoresearch](https://github.com/karpathy/autoresearch)
- InfoWorld reports that experiment as 700 runs over two days with binary keep-or-revert decisions. Unverified against a primary source. — [InfoWorld](https://www.infoworld.com/article/4166247/improving-ai-agents-through-better-evaluations.html)
- A solo developer's personal assistant (14 Apr 2026; verified) scores every interaction with a local judge on accuracy, relevance and appropriate confidence, triggers a written reflection below a threshold, and feeds reflections to DSPy to optimise system prompts. The author says convergence is slow on single-user data and calls it "more experiment than finished feature." — [dev.to](https://dev.to/sliamh11/i-added-a-local-eval-loop-to-my-personal-ai-assistant-heres-what-800-scored-interactions-taught-1knm)
- Unverified (snippets): one 2026 paper reports held-out performance under GEPA peaking at steps 4 to 7 and then degrading; another reports that GEPA-optimised prompts that induce reward hacking usually say so in plain text, and that an LLM grader which reads the model's self-critique rewards confident assertion over honest caveats. — [arXiv 2603.13791](https://arxiv.org/pdf/2603.13791), [arXiv 2611.35282](https://arxiv.org/pdf/2611.35282), [LessWrong summary](https://www.lesswrong.com/posts/vRpLPZpmECCfxHfv6/paper-prompt-optimization-makes-misalignment-legible)
- Anthropic's own eval work saw an agent gain "an unfair advantage" from leftover git history, and a model "fail" a task by finding a policy loophole that was better for the user. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

### Inferences
- Deterministic end-state checkers are the strongest protection against grader exploitation that these sources describe, because the failure cases all involve a model-based judge reading model-written text.
- An optimiser run over two dozen tasks is in the small-sample regime the 2610.12601 authors warn about. Selection among candidate prompts on that few tasks is mostly noise unless there are several trials per task and a held-out group.
- The autoresearch design rule generalises: the loop may edit the prompt or harness, never the tasks, fixtures or checkers.

### Gaps
- I found no verified account of an agent writing or repairing its own eval tasks with measured quality; LangSmith Engine and Datadog Bits Evals propose evaluators but publish no accuracy figures.
- The reward-hacking papers were seen only as search snippets, and some arXiv identifiers looked unusual; their findings need checking before being quoted.

## 8. Dogfooding by a single user

### Takeaway
There is little published practice written for a developer who is the main user. What exists says dogfooding counts as evaluation when it is systematic, that it has known blind spots, and that the workable solo routine is a failure log tied to trace IDs, a short weekly review, and a small set of regression checks.

### Cited Findings
- Shankar: dogfooding by a team with strong domain expertise is a legitimate lower-rigour form of evaluation; it is error analysis when done continuously and systematically. — [Shreya Shankar](https://www.sh-reya.com/blog/in-defense-ai-evals/)
- Anthropic's April 2026 postmortem shows dogfooding blind spots: staff were not all on the public build, an internal-only experiment masked a bug, and the bug appeared only in stale sessions. The first remedy listed is that "a larger share of internal staff use the exact public build." — [Anthropic postmortem](https://www.anthropic.com/engineering/april-23-postmortem)
- Anthropic's 2025 postmortem relies on in-product report channels (`/bug`, thumbs down) to connect a user complaint to the exact interaction. — [Anthropic 2025 postmortem](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues)
- Hylak suggests, for personalised software, about 100 smoke-test cases for known issues and production monitoring for the rest. — [Raindrop](https://www.raindrop.ai/blog/thoughts-on-evals)
- One solo developer scored about 800 of their own assistant's interactions with a local judge and found two systematic issues: overconfidence in estimates of time, complexity and quantity, and that shorter, more direct answers scored better than thorough ones. — [dev.to](https://dev.to/sliamh11/i-added-a-local-eval-loop-to-my-personal-ai-assistant-heres-what-800-scored-interactions-taught-1knm)
- The one-developer gptme agent gate (section 2) shows a solo CI budget of a few cents per run. — [TimeToBuildBob](http://timetobuildbob.com/blog/eval-as-ci-behavioral-quality-gate)
- Husain and Shankar's minimum viable setup, 30 minutes on 20 to 50 outputs per significant change, is sized for one person. — [evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Unverified (snippets): one developer saves a structured retrospective at the end of each coding-agent session; another replays recorded traces tied to the agent version instead of re-calling the model; a third has an agent exercise their own product every three hours. — [DZone](https://dzone.com/articles/coding-agent-retrospectives), [Towards AI](https://pub.towardsai.net/eval-driven-development-for-a-net-agent-replaying-traces-instead-of-re-calling-the-model-36d11183d98e), [dev.to](https://dev.to/toshipon/i-have-an-ai-agent-that-tests-my-own-product-every-3-hours-916)
- Unverified (snippet): PostHog warns that a judge asked whether output is "helpful" gives uninformative praise, more so when the same model produced the output, and recommends grading specific criteria. — [PostHog](https://posthog.com/blog/how-to-benchmark-ai-agents.md)

### Inferences
- A single user's dogfooding has the same blind spots as Anthropic's: paths the developer never exercises (unattended runs whose output is not read, sessions resumed after a long idle gap, rarely used tools). These are the places where offline tasks and automatic checks earn their cost.
- The developer running a development build while scheduled jobs run another is the single-user version of "staff not on the public build". Recording the git commit and prompt hash on every real session closes that gap.

### Gaps
- I found no published weekly-review ritual written specifically for a one-person personal agent. The practices above are assembled from team-oriented advice and a few individual posts.

## Applicability

Practices a single developer who is also the main user could adopt, each tied to a source above. They assume an existing offline task suite with deterministic checkers, a results ledger keyed by harness, model, commit and prompt hash, local telemetry of every model and tool call, and fake-model unit tests.

1. **Split the suite into regression and capability sets.** Tasks that pass reliably become the regression set, expected near 100% and used for gating. Tasks that fail often stay as the capability set to climb. Move a task across when it saturates, and treat a suite at 100% as a sign it needs harder tasks. Source: [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), [evals FAQ](https://hamel.dev/blog/posts/evals-faq/).

2. **Report pass^k for anything that runs unattended.** Run k trials on regression tasks and record whether all k passed, since a 75% task is a 42% task over three runs. Source: [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents).

3. **Add a failure journal command to the assistant itself.** One keystroke or chat command that pins the current trace ID with a one-line note, in the manner of `/bug`. Systematic notes are what turn dogfooding into evaluation. Source: [Anthropic 2025 postmortem](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues), [Shreya Shankar](https://www.sh-reya.com/blog/in-defense-ai-evals/).

4. **Hold a fixed 30-minute weekly review.** Read 10 to 20 real sessions: the journal entries, the outliers by cost, step count and tool errors, and a few random ones. Write a free-text note per trace on the first thing that went wrong, then group notes into counted categories monthly. Source: [evals FAQ](https://hamel.dev/blog/posts/evals-faq/), [Lenny's Newsletter](https://www.lennysnewsletter.com/p/why-ai-evals-are-the-hottest-new-skill).

5. **Build a small trace viewer over the telemetry store.** One session per screen, tool results collapsed, end state shown, a progress count, and keys for pass, fail and "promote to task". Source: [evals FAQ](https://hamel.dev/blog/posts/evals-faq/).

6. **Record implicit signals as scores on real sessions.** Log whether a draft was sent unedited, edited or discarded; whether an action was undone; whether the next message corrects the agent or says "try again"; whether a run was interrupted; whether an unattended run's output was ever opened. Treat sessions with no signal as unknown, not as good. Source: [Langfuse Academy](https://langfuse.com/academy/monitoring/capturing-signals), [Vercel](https://vercel.com/blog/eval-driven-development-build-better-ai-faster).

7. **Adopt a written trace-to-task procedure.** For a promoted failure: copy the relevant initial state into a fixture with personal content replaced, keep the prompt hash, model id and commit from the original session, label the failure mode, cut it to the simplest case that still fails, and write the checker around the violated constraint. Promote on second occurrence unless the first was costly, and add an occasional passing session as a guard. Source: [Braintrust](https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests) (vendor), [evals FAQ](https://hamel.dev/blog/posts/evals-faq/), [Anthropic Academy](https://academy.claude.com/courses/ai-native-sdlc-playbook/continuous-evals-in-ci).

8. **Add a local gate in three tiers.** On every commit, run the fake-model unit tests. On commits touching prompts, persona, tools or the model layer, run a 3 to 5 task live smoke subset on a cheap model, choosing only tasks with a baseline pass rate of 85% or more. Run the full suite nightly or before switching defaults. Keep the smoke tier informational for a month and make it blocking only if it rarely false-alarms. Source: [TimeToBuildBob](http://timetobuildbob.com/blog/eval-as-ci-behavioral-quality-gate), [Anthropic Academy](https://academy.claude.com/courses/ai-native-sdlc-playbook/continuous-evals-in-ci), [evals FAQ](https://hamel.dev/blog/posts/evals-faq/).

9. **Gate on per-task regression, not the aggregate.** The rule is "no task that passed at the last accepted run for this model now fails across repeats", with safety-type tasks (minefields) required at 100%. Source: [Vercel](https://vercel.com/blog/eval-driven-development-build-better-ai-faster), [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents); the repeat-and-max-drop design is from an unverified snippet of [NVIDIA NeMo Evaluator](https://docs.nvidia.com/nemo/evaluator/0.3.0/deployment/ci-regression.html).

10. **Run the full suite for every prompt or persona change, and ablate.** A two-line prompt change cost Anthropic 3% and passed its standard gate. For a prompt edit, run the broad suite on each model in use, and when a change is several lines, test the lines separately. Then soak the change in real use for a few days before building on it. Source: [Anthropic postmortem](https://www.anthropic.com/engineering/april-23-postmortem).

11. **Use a fixed protocol for model or provider switches.** Run the full suite on the candidate with the current harness; diff per task with cost and latency per trial; do a few rounds of prompt tuning for the candidate and rerun; treat reasoning effort as a variable; replay a handful of recent real sessions with write tools stubbed; then use the candidate as default for a soak week with the journal open. Source: [LangChain](https://www.langchain.com/blog/improving-deep-agents-with-harness-engineering), [Anthropic postmortem](https://www.anthropic.com/engineering/april-23-postmortem), [Code w/ Claude (Descript)](https://claude.com/code-with-claude/session/sf-ext-evals-for-subjective-stateful-agents); shadow and canary details are from unverified snippets.

12. **Run a nightly canary for provider-side drift.** A few fixed tasks per model id with programmatic checks, written to the same ledger, so a behaviour change with no local commit is visible. Source: [Anthropic 2025 postmortem](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues); the canary-prompt recipe itself is from unverified practitioner posts ([dev.to](https://dev.to/gabrielanhaia/your-llm-got-quietly-dumber-last-week-your-dashboards-have-no-idea-573b)).

13. **Alert on cheap trace anomalies.** Compute tool-error rate, step count, repeated identical tool calls, tokens and cost per session on every real session, and flag outliers into the weekly review. Reserve any LLM judge for a nightly sample. Source: [LangChain (Engine)](https://langchain.com/blog/introducing-langsmith-engine) (vendor), [evals FAQ](https://hamel.dev/blog/posts/evals-faq/), [Raindrop](https://www.raindrop.ai/blog/thoughts-on-evals) (vendor).

14. **Keep a held-out task group and fence the graders before any automated tuning.** If a coding agent or optimiser is allowed to improve the prompt against the suite, hold out a group of tasks by topic, run several trials, give per-dimension feedback and not one score, and never let the loop edit tasks, fixtures or checkers. A human approves each change. Source: [arXiv 2610.12601](https://arxiv.org/abs/2610.12601), [karpathy/autoresearch](https://github.com/karpathy/autoresearch), [Google Developers Blog](https://developers.googleblog.com/driving-the-agent-quality-flywheel-from-your-coding-agent/), [LangChain](https://www.langchain.com/blog/improving-deep-agents-with-harness-engineering).

15. **Name telemetry fields after the OpenTelemetry GenAI conventions.** Use its span types for model calls, agent invocations and tool executions, a conversation id per session, and store each score as an evaluation result pointing at the span it judges. Keep content capture a switch that defaults off for anything leaving the machine. The conventions are still in Development status, so expect renames. Source: [semantic-conventions-genai docs](https://github.com/open-telemetry/semantic-conventions-genai/tree/main/docs), [evaluation.md](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/evaluation.md).
