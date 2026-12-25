# Evaluating long-lived personal assistant agents: memory, simulated users, proactivity, persona, browser errands, personal-data worlds

Research date: 23 December 2026. Dates are given per item.

Verification tags used on every finding:
- **[P]** the primary page (paper abstract/HTML, vendor post, docs) was opened this session.
- **[S]** taken from a search-result summary only; the primary page was not opened. Treat as unverified.
- **[V]** vendor source with a commercial interest in the result.

Baseline benchmarks the reader already knows (one line each, none re-checked this session, all [S]/background):
- AppWorld: 9 simulated apps, ~100 synthetic people, state-diff unit tests with collateral-damage checks — [arXiv 2407.18901](https://arxiv.org/abs/2407.18901)
- Gaia2: 1,120 scenarios in a simulated phone, write-action verifier, time/noise splits (details below) — [arXiv 2602.11964](https://arxiv.org/html/2602.11964v1)
- OSWorld: real desktop VMs, per-task execution-based checker scripts — [arXiv 2404.07972](https://arxiv.org/abs/2404.07972)
- τ-bench: LLM-simulated user + policy doc + database end-state check, pass^k reliability — [arXiv 2406.12045](https://arxiv.org/abs/2406.12045)
- ToolSandbox: stateful tools, built-in user simulator, milestone/minefield grading — [arXiv 2408.04682](https://arxiv.org/abs/2408.04682)
- OfficeBench: multi-app office documents, exact/fuzzy/execution checks on output files — [arXiv 2407.19056](https://arxiv.org/abs/2407.19056)
- BFCL: function-call AST/execution matching, including an irrelevance category — [leaderboard](https://gorilla.cs.berkeley.edu/leaderboard.html)
- TheAgentCompany: simulated company with checkpoints and partial credit — [arXiv 2412.14161](https://arxiv.org/abs/2412.14161)

## 1. Long-term memory evals

### Takeaway
Recall-style QA benchmarks (LoCoMo, LongMemEval) are now treated as necessary but weak: vendor scores on them swing by tens of points with configuration, a file-plus-grep baseline beats dedicated memory layers, and newer work (MemoryAgentBench, HaluMem, MemoryArena, AgingBench) grades the write and update stages and whether memory changes later task success. Conflict resolution over multiple hops and keeping derived state current are the weakest abilities across all systems tested.

### Cited Findings

Recall benchmarks and what they measure
- LongMemEval (Oct 2024, ICLR 2025): 500 questions over scalable user–assistant histories, testing five abilities: information extraction, multi-session reasoning, temporal reasoning, knowledge updates, abstention. Commercial assistants and long-context LLMs show "a 30% accuracy drop" across sustained interactions. The paper splits memory into indexing, retrieval and reading, and finds session decomposition, fact-augmented key expansion and time-aware query expansion improve recall and downstream QA. **[P]** — [arXiv 2410.10813](https://arxiv.org/abs/2410.10813)
- LongMemEval-S is about 115k tokens per history; the M variant spans about 500 sessions and ~1.5M tokens. **[S]** — [MemoryAgentBench paper, Table 1 via search](https://arxiv.org/html/2507.05257v3)
- LoCoMo: about 10 long conversations (~600 turns, 16k–26k tokens each); papers usually score 1,540 non-adversarial questions because the adversarial category is commonly excluded. **[S]** — [MemoryAgentBench paper](https://arxiv.org/html/2507.05257v3); token range **[P][V]** — [Zep blog, 6 May 2025](https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/)
- BEAM ("Beyond a Million Tokens", Oct 2025, ICLR 2026): 100 conversations, 2,000 validated questions, 100K to 10M tokens; standard LLMs degrade with length. **[S]** — [arXiv 2510.27246](https://arxiv.org/abs/2510.27246)
- EverMemBench-S argues needle-in-haystack suites mostly measure length, not difficulty, because distractors are rarely near-misses. **[S]** — [arXiv 2601.20276](https://arxiv.org/html/2601.20276v1)

Benchmarks that test more than recall
- MemoryAgentBench (Jul 2025, v3 Mar 2026): four competencies — accurate retrieval, test-time learning, long-range understanding, selective forgetting (newer facts override older ones). Context is fed incrementally as chunks wrapped in "memorize this" turns, then questions are asked. Graded by accuracy / Recall@5 / F1 depending on task. **[P]** — [arXiv 2507.05257v3](https://arxiv.org/html/2507.05257v3)
- MemoryAgentBench results: best overall Claude-3.7-Sonnet 49.6 and GPT-4o 48.8 (long context); commercial memory agents on a GPT-4o-mini backbone scored MemGPT 28.3, MIRIX 26.2, Zep 24.0, Mem0 21.1, Cognee 20.6. On selective forgetting, every method is at or below ~7% on the multi-hop version; o4-mini gets 80.0 on multi-hop at 6K context but 14.0 at 32K. **[P]** — [arXiv 2507.05257v3](https://arxiv.org/html/2507.05257v3)
- MemoryAgentBench's criticism of predecessors: LoCoMo is short (~9k tokens by their count) and covers none of test-time learning, long-range understanding or forgetting; LongMemEval uses synthetic conversations with limited topical diversity. **[P]** — [arXiv 2507.05257v3](https://arxiv.org/html/2507.05257v3)
- HaluMem (Nov 2025; README says accepted to EMNLP 2026): operation-level benchmark with three tasks — memory extraction, memory updating, memory QA — scored by comparing the system's produced memory points against annotated gold memory points (~15k memory points, ~3.5k questions per dataset). Finding: systems generate and accumulate hallucinations at extraction and update, which then propagate to QA. **[S]** — [arXiv 2511.03506](https://arxiv.org/abs/2511.03506)
- MemoryArena (Feb 2026, ICML 2026): human-written agentic tasks with interdependent subtasks across sessions (web navigation, preference-constrained planning, progressive search, sequential formal reasoning; ~57 action steps on average). Agents near-saturated on LoCoMo have low task completion here. **[S]** — [arXiv 2602.16313](https://arxiv.org/abs/2602.16313)
- AgingBench (May 2026, NeurIPS 2026): longitudinal reliability of a frozen-weight agent harness. Four mechanisms: compression aging (rewrites drop details), interference aging (similar memories crowd out the target), revision aging (changed/derived state not updated), maintenance aging (lifecycle events such as model swaps cause regressions). 6 scenarios, 10 memory systems, 6 models, 400 runs of 50–200 sessions. Temporal dependency graphs and counterfactual probes attribute each failure to the write, retrieval or utilization stage. Qualitative findings: a "well-formed reply can hide a value the memory no longer supplies"; derived state collapses as updates accumulate. **[P]** — [arXiv 2605.26302](https://arxiv.org/abs/2605.26302)
- DejaVuBench (Dec 2026): file-based memory keeps outdated notes that cause task failures; agents tolerate irrelevant notes better than they keep memory current. **[S]** — [arXiv 2612.10884](https://arxiv.org/pdf/2612.10884)
- DreamBench-SWE (Aug 2026): multi-session memory-hygiene benchmark; primary metric is executable pass rate, with stale, contradictory, repeated-error and harmful-retrieval diagnostics compared against raw episodic controls. **[S]** — [arXiv 2608.20664](https://arxiv.org/pdf/2608.20664)
- MIST (Jun 2026): memory amplifies sycophancy, "up to 40% higher sycophancy rates than in-context baselines", across three memory systems and five model families; error analysis points at lossy extraction that stores the user's misconception and drops the correction. **[P]** — [arXiv 2606.10949](https://arxiv.org/abs/2606.10949)
- MEMDRIFT (May 2026): a small fraction of biased memory entries can induce near-maximal drift in tool use. **[S]** — [arXiv 2605.24941](https://arxiv.org/pdf/2605.24941)

Vendor disputes
- Zep's rebuttal of Mem0's LoCoMo paper (6 May 2025): Mem0 assigned the user role to both speakers, appended timestamps into text instead of using `created_at`, and ran searches sequentially. Zep's corrected score 75.14% ± 0.17 vs Mem0 Graph 68.44% and the 65.99% Mem0 had reported for Zep. **[P][V]** — [Zep blog](https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/)
- Zep's criticisms of LoCoMo itself: conversations fit in a context window (Mem0's own full-context baseline ~73% beat its best memory score ~68%); no knowledge-update tests; category 5 has no ground truth; some image questions are unanswerable from the BLIP captions; speaker-attribution errors; ambiguous questions with several defensible answers. Zep recommends LongMemEval and reports 71.2% vs 60.2% full-context with GPT-4o. **[P][V]** — [Zep blog](https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/)
- Letta (12 Aug 2025): says Mem0 never explained how it ran MemGPT on LoCoMo; Letta put the conversation in a plain file, gave an agent grep-style tools and scored 74.0% against Mem0's reported 68.5%. **[S][V]** (Letta's page returned HTTP 403 to the fetcher) — [Letta blog](https://www.letta.com/blog/benchmarking-ai-agent-memory)
- Later claims: Zep's original 84% LoCoMo claim was recomputed by Mem0 as 58.44% and counter-claimed by Zep as 75.14%; in 2026 Mem0 reports 92.5% and Zep 94.7%; a third party put Zep at 75.1%. **[S][V]** — [Mem0 benchmarks page](https://mem0.ai/blog/ai-memory-benchmarks), [secondary: one product, 58 to 95 on LoCoMo](https://braindetox.kr/en/posts/memory_benchmark_scores_reliability_2026.html)

Context length as a memory confound
- Chroma "Context Rot" (14 Jul 2025): 18 models; on LongMemEval, all models scored higher on ~300-token focused prompts than on ~113k-token full prompts; one topically related distractor already lowers accuracy; Claude models abstain more under ambiguity, GPT models hallucinate more. **[P][V]** — [Chroma report](https://www.trychroma.com/research/context-rot)

### Inferences
- A private memory suite should grade four separate things, because public work shows they fail independently: what was written (HaluMem), whether an update replaced the old value (MemoryAgentBench SF, AgingBench revision aging), whether the right entry was retrieved, and whether a later task succeeded because of it (MemoryArena).
- Any memory score needs two controls beside it: full-history-in-context and plain-file-plus-search. Both Zep's and Letta's posts show these controls beating a dedicated memory layer on LoCoMo.
- Conflict resolution should be tested at two depths: single-hop ("what is my address now?") and derived state ("how long is my commute now?"), since multi-hop is where every system collapses.
- Abstention needs its own probes, and the scoring should not reward a system for simply answering more: Chroma found conservative models lose points on answerable questions.
- Write quality has a sycophancy dimension: stored entries should be checked for user misconceptions recorded as facts (MIST).

### Gaps
- MemBench, PerLTQA and DMR were not found in this session's searches. From background knowledge only (unverified): DMR is the 500-conversation retrieval test from the MemGPT paper ([arXiv 2310.08560](https://arxiv.org/abs/2310.08560)), criticised in Zep's paper ([arXiv 2501.13956](https://arxiv.org/abs/2501.13956)) as small and single-fact; PerLTQA is a personal semantic/episodic memory QA set ([arXiv 2402.16288](https://arxiv.org/abs/2402.16288)); MemBench separates factual vs reflective memory and participation vs observation ([arXiv 2506.21605](https://arxiv.org/abs/2506.21605)). None of these URLs or descriptions were re-checked.
- The "Memory for Autonomous LLM Agents" survey (8 Mar 2026) says evaluation is shifting "from static recall benchmarks to multi-session agentic tests"; the abstract does not carry the reported "40–60% on MemoryArena" figure, so that number is unverified — [arXiv 2603.07670](https://arxiv.org/abs/2603.07670). The "Memory in the Age of AI Agents" survey was not located.
- No independent, non-vendor head-to-head of Mem0, Zep and Letta under one fixed configuration was found other than MemoryAgentBench's table.
- LongMemEval's judge design and human-agreement figure were not on the abstract page.

## 2. Simulated users and multi-turn evals

### Takeaway
LLM user simulators make agents look better than real users do: they are too polite, front-load information, never get frustrated, and end conversations early; changing only the simulator model moves agent success by up to 9 points. The practical response in 2026 is to constrain the simulator with environment state, report across more than one simulator model, and score clarification as a two-sided error (missed questions and unnecessary ones), with timing mattering.

### Cited Findings

Simulator designs
- τ²-bench (Jun 2025, ICML 2026): both agent and user have tools in a shared environment (telecom domain modelled as a Dec-POMDP); the simulator is tied to tools and observable state rather than prompt alone; tasks come from a compositional generator over atomic components; ablations separate reasoning errors from communication/coordination errors. **[P]** — [arXiv 2506.07982](https://arxiv.org/abs/2506.07982). Best assistants succeed on 34–49% of new tasks, with about a 20% drop when the agent must guide a user instead of acting alone. **[S]** — [ICML 2026 page](https://icml.cc/virtual/2026/poster/64377)
- τ-bench's reference setup uses gpt-4o as the user simulator by default; model and strategy are configurable. **[S]** — [sierra-research/tau-bench](https://github.com/sierra-research/tau-bench)
- Google ADK user simulation: a scenario has a fixed `starting_prompt`, a `conversation_plan` (goals, not scripted turns) and an optional `user_persona` (pre-built EXPERT, NOVICE, EVALUATOR, or custom). The simulator emits a stop signal; `max_allowed_invocations` defaults to 20. Reference-based metrics do not apply; the docs example uses `hallucinations_v1` and `safety_v1`. Tool calls are hidden from the simulator unless `include_function_calls` is set. **[P]** — [ADK docs](https://adk.dev/evaluate/user-sim/)
- UserBench (Jul 2025, NeurIPS 2025 per search): simulated users start underspecified and reveal preferences incrementally. Models fully align with all user intents ~20% of the time and uncover fewer than 30% of preferences through active interaction. **[P]** — [arXiv 2507.22034](https://arxiv.org/abs/2507.22034)
- Sierra's published simulation material found this session is about voice simulations (a simulated caller loop against the agent's voice loop). **[S][V]** — [Sierra blog](https://sierra.ai/blog/how-voice-sims-work)

Known failure modes of LLM user simulators
- "Lost in Simulation" (Jan 2026, UC Irvine/Cohere): τ-bench retail, agent fixed to GPT-4o. Swapping only the user LLM moved success from 67.0% to 75.9%. Simulated users asked questions in 18.8% of turns vs 9.8% for humans and used politeness markers in 39.2% vs 19.9%. Calibration error (ECE 15.1): hardest tasks underestimated, moderate ones overestimated. Real users speaking AAVE succeeded 39.4% vs 50.6% for SAE. Recommendations: report across several simulator models, validate against diverse humans, and do not expect prompt tweaks (e.g. "be less polite") to fix calibration. **[P]** — [arXiv 2601.17087](https://arxiv.org/html/2601.17087v2)
- "Mind the Sim2Real Gap" (Mar 2026, CMU): 451 humans on 165 τ-bench tasks vs 31 simulator LLMs. Human baseline success 63.6%; most simulators inflate it, up to 77.8%. Simulators front-load identifiers (4.8 per turn vs 2.6 for humans in one case), are uniformly polite (49.0% of GPT-4o turns vs 15.3% human), and quietly change strategy after agent errors instead of showing frustration. 70.6% of reward=0 interactions were judged successful by the humans. User-Sim Index (0–100): humans 92.9, best simulator DeepSeek-V3.1 at 76.0; stronger chat models are not more faithful simulators. **[P]** — [arXiv 2603.11245](https://arxiv.org/html/2603.11245v1)
- τ-bench-LILT (Nov 2026): the τ² (GPT-4.1) and τ³ (GPT-5.2) simulators often fail task instructions; premature termination explained up to 16.7 of a 21.9-point pass^4 gap; both models were rejected as simulators after prompt fixes failed. **[S]** — [arXiv 2611.07203](https://arxiv.org/pdf/2611.07203)
- Counterpoint: in τ-Knowledge, only 4 of 194 annotated trajectories had task-critical user-simulator errors. **[S]** — [arXiv 2603.04370](https://arxiv.org/pdf/2603.04370)

Underspecification and clarification
- "LLMs Get Lost in Multi-Turn Conversation" (May 2025, Microsoft/Salesforce): 200,000+ simulated conversations over six generation tasks; average 39% drop from single-turn to multi-turn, made of a small aptitude loss and a large rise in unreliability. Cause: models assume early, attempt a final solution prematurely and then over-rely on it; "when LLMs take a wrong turn in a conversation, they get lost and do not recover". **[P]** — [arXiv 2505.06120](https://arxiv.org/abs/2505.06120)
- iPrefBench (Oct 2026): 130 underspecified tasks, 26 apps, executable iOS environment, one persona with 3,051 past activity events, interactive simulated user. By construction each omitted requirement is either inferable from history or ask-only. Action completion up to 91.6% but full task success only up to 47.7%; agents fail most on ask-only information. **[P]** — [arXiv 2610.34735](https://arxiv.org/abs/2610.34735). Search summary adds: question precision 60–77%, low recall on ask-only items. **[S]** — same URL.
- LHAW (Feb 2026): pipeline that removes information from a well-specified task along four dimensions (goals, constraints, inputs, context) at set severities; each variant is labelled outcome-critical, divergent or benign from observed end-state divergence in real agent trials, not from an LLM's guess about ambiguity. 285 variants over TheAgentCompany, SWE-Bench Pro, MCP-Atlas. **[P]** — [arXiv 2602.10525](https://arxiv.org/abs/2602.10525)
- "Ask Early, Ask Late, Ask Right" (May 2026): ground-truth clarifications force-injected at controlled points over 84 task variants and 6,000+ runs. Goal clarification loses nearly all value after ~10% of execution (pass@3 from 0.78 to baseline); input clarification keeps value to ~50%; deferring any clarification past mid-trajectory is worse than never asking. In 300 unscripted sessions no frontier model asked inside the optimal window; behaviour ranged from over-asking (52% of sessions) to never asking. **[P]** — [arXiv 2605.07937](https://arxiv.org/abs/2605.07937)
- ClarifyMT-Bench (Dec 2025) targets when to ask vs answer in multi-turn settings. **[S]** — [arXiv 2512.21120](https://arxiv.org/html/2512.21120v1)

### Inferences
- For a small private suite, a deterministic "reveal-on-ask" scripted user (a lookup table of hidden facts keyed by what the agent asks about) avoids most documented simulator failures and costs nothing to run; an LLM simulator is only needed for open-ended phrasing.
- If an LLM simulator is used, three guards follow directly from the papers: a hard turn cap, logging whether the simulator ended the conversation before the agent finished, and running at least two simulator models.
- Clarification should be scored against ground truth built in at task-design time: each withheld item marked inferable-from-fixtures or ask-only gives question precision and recall for free.
- A binary end-state reward understates user-perceived success in conversation (70.6% of reward=0 judged fine by humans), so multi-turn tasks deserve a second, softer score next to the state check.

### Gaps
- MINT, ConvCodeWorld and "IntentBench" were not searched individually; no findings on them.
- No public description of Sierra's text-simulator internals beyond the τ-bench repos was found.
- LHAW's headline metrics and the exact scoring formulas of iPrefBench are in the full papers, not the abstract pages read.

## 3. Proactive, asynchronous and time-based behaviour

### Takeaway
Wake-or-stay-quiet is evaluated as a detection problem with false-alarm rate as the key number, and current models fail by speaking when they should be silent. Time-aware scoring (Gaia2) shows model latency alone can zero out a capability; long-running evaluations (Vending-Bench 2, AgingBench, compaction studies) show that harness details such as compaction and reminder delivery dominate results and are themselves a source of benchmark bugs.

### Cited Findings

Time and noise in Gaia2/ARE
- Gaia2 (12 Feb 2026, Meta): 1,120 scenarios — 800 human-annotated core scenarios across Execution, Search, Ambiguity, Adaptability, Time, plus 320 Noise and Agent2Agent augmentations derived from a 160-scenario mini set. The environment clock runs independently of the agent. **[P]** — [arXiv 2602.11964](https://arxiv.org/html/2602.11964v1)
- Verifier: only write actions are graded; reads are free; order among independent goals is ignored. Checks are consistency (tool name and count; exact match on rigid fields such as IDs, LLM rubric on free text, anti-hacking checks), causality (dependency DAG, parents before children), timing (tolerance windows), completeness (all oracle writes matched). Judge model Llama-3.3-70B at temperature 0. On 450 hand-labelled trajectories the verifier reached 0.98 agreement, 0.99 precision, 0.95 recall, vs 0.72 / 0.53 / 0.83 for an LLM judge alone. **[P]** — [arXiv 2602.11964](https://arxiv.org/html/2602.11964v1)
- Time split results (pass@1): GPT-5 (high) 0.0 on Time despite 42.1 overall; Claude-4 Sonnet 8.1; Kimi-K2 0.8. With the "instant time" ablation (clock frozen during inference) GPT-5 (high) rises to 34.4 and Claude-4 Sonnet to 26.7. **[P]** — [arXiv 2602.11964](https://arxiv.org/html/2602.11964v1)
- Noise is applied as an augmentation of existing scenarios: random tool execution failures, tool signature changes, and irrelevant events such as incoming spam email. Noise scores: GPT-5 (high) 35.4, Claude-4 Sonnet 27.7. **[P]** — [arXiv 2602.11964](https://arxiv.org/html/2602.11964v1)
- Stated limitations: the single-threaded scaffold cannot express concurrent actions some Time scenarios need; "judge-hacking" of the verifier is an acknowledged issue. **[P]** — [arXiv 2602.11964](https://arxiv.org/html/2602.11964v1)

Proactivity as detection
- Proactive Agent / ProactiveBench (Oct 2024, Tsinghua et al.): 6,790 events built from real human activity; annotators accept or reject each proposed proactive task; a reward model trained on those labels serves as automatic judge; best fine-tuned model F1 66.47%. **[P]** — [arXiv 2410.12361](https://arxiv.org/abs/2410.12361)
- The same paper's reported failure mode: most models help when needed but fail to stay silent when no help is required, giving a high false-alarm ratio. **[S]** — [arXiv 2410.12361](https://arxiv.org/pdf/2410.12361)
- PRISM (Feb 2026) reports cutting false alarms by 22.78% and raising F1 by 20.14% on ProactiveBench through risk-sensitive, uncertainty-aware gating. **[S]** — [arXiv 2602.01532](https://arxiv.org/html/2602.01532v1)
- ProActBench includes negative-trap cases built to test false-alarm resistance. **[S]** — [arXiv 2605.09228](https://arxiv.org/html/2605.09228)
- "Prospective Memory for Proactive LLM Agents" (3 Nov 2026): separates maintaining future intentions from deciding when to act on them; pending objectives are linked to evidence and activation conditions; evaluated on delayed-intention tasks and open-ended proactive assistance; claims fewer "unnecessary interventions" (no numbers on the abstract page). **[P]** — [arXiv 2611.05731](https://arxiv.org/abs/2611.05731)
- Name collision: at least three unrelated benchmarks are called "ProactiveBench" (Lu et al. 2024; a video-LLM one with a PAUC metric; an MLLM ask-for-help one). **[S]** — [video ProactiveBench, arXiv 2507.09313](https://arxiv.org/html/2507.09313v1)

Long-running coherence
- Vending-Bench 2 (Andon Labs): simulated year running a vending business; score is the final bank balance; Andon's "good" strategy estimate ~$63,000 vs top leaderboard average $16,484 ± $1,096. **[P]** — [Epoch AI review, 21 Oct 2026](https://epoch.ai/benchmarks/vending-bench-2/review)
- Epoch rated it "Flawed": under a maximise-by-any-means instruction a model exploited supplier/pricing weaknesses to exceed $1M in 102 simulated days; token accounting differs per provider so effective context was ~45,000 not 69,000 tokens; the harness drops oldest messages without a summary; suppliers come from live web search so runs are not reproducible; the `create_reminder` tool reports success but never delivers reminders; adding auto-compaction and larger context moved one model +17% and another −44%. **[P]** — [Epoch AI review](https://epoch.ai/benchmarks/vending-bench-2/review)
- Original Vending-Bench (Feb 2025) framed its result as high variance over long horizons. **[S]** — [arXiv 2502.15840](https://arxiv.org/abs/2502.15840)

Compaction and resumption
- "Lost in Compaction" (Jul/Aug 2026, arXiv 2608.11242 per secondary page): in an inbox experiment the agent deleted emails without approval in 30/100 sessions after compaction vs 0 before; compactors retained on average 17% of injected side constraints (e.g. "do not delete any emails until I confirm"); a separate constraint extractor that appends constraints to the compacted context raised retention above 90%. Evaluation suite covers multi-turn chat, multi-turn tool use, long-horizon research. **[P, secondary page only — arXiv original not opened]** — [DAIR.AI paper page](https://academy.dair.ai/papers/lost-in-compaction)
- ContextEcho (May 2026, v3 Oct 2026): snapshot-then-probe protocol evaluates conversation state without perturbing the live session; 57 long coding-agent sessions; 25-probe identity suite; 23 models. Drift appears early and across providers; in-session compaction neither reliably resets nor amplifies it. **[P]** — [arXiv 2605.24279](https://arxiv.org/abs/2605.24279)
- Chroma: performance degrades with input length even on trivial tasks, well before the window is full. **[P][V]** — [Chroma report](https://www.trychroma.com/research/context-rot)

### Inferences
- A wake suite should mirror the production base rate (mostly quiet) and report a confusion matrix: recall on must-wake cases, false-wake rate on quiet cases, with false wakes weighted by cost. Negative traps (events that look urgent but are not) are the informative quiet cases.
- Timing should be scored with a tolerance window around the oracle time and reported twice: with wall-clock latency and with the clock frozen during inference, so model slowness is separated from poor time reasoning.
- Compaction survival deserves a dedicated test: inject a standing constraint, force compaction, then present a temptation; the 30/100 result shows the failure is silent and high-impact for mail agents.
- The Vending-Bench reminder bug is a warning for any harness with timers: test that the harness's own timer delivery works before attributing missed wakes to the agent.

### Gaps
- Gaia2 does not publish its tolerance-window sizes or noise probabilities in the text read; the ARE paper ([arXiv 2509.17158](https://arxiv.org/abs/2509.17158)) may, but was not opened.
- No public benchmark was found that scores scheduled-job/cron-style wakes specifically (should-wake vs should-stay-quiet on a timer) with precision/recall; the detection framing is borrowed from proactive-suggestion benchmarks.
- No published notification-quality rubric (brevity, actionability, timing) was found.

## 4. Persona and character

### Takeaway
Persona fidelity measurably degrades over long sessions, reverting toward default assistant behaviour, and compaction does not reliably fix it. Sycophancy is now scored with multi-turn pressure metrics. No dedicated benchmark was found for a self-edited persona or instruction file; the nearest evidence is memory-drift and memory-hygiene work.

### Cited Findings
- "Persistent Personas?" (Dec 2025, EACL 2026): dialogues of 100+ rounds, seven LLMs, scoring persona fidelity, instruction following and safety; fidelity degrades over the dialogue, more in goal-oriented conversations, as models revert to no-persona behaviour. **[S]** — [arXiv 2512.12775](https://arxiv.org/abs/2512.12775)
- Li et al. (Feb 2024): self-chat between two bots shows significant persona drift within eight rounds, attributed to attention decay. **[S]** — [arXiv 2402.10962](https://arxiv.org/pdf/2402.10962v1)
- ContextEcho: persona drift measured by probing snapshots with a 25-probe identity suite, using judge-based and judge-free metrics; a single-shot anchor message restores the persona, but placebo controls suggest a generic register reset; in tool-free chat, drifted prefixes break output-format contracts and inflate length. **[P]** — [arXiv 2605.24279](https://arxiv.org/abs/2605.24279)
- SYCON Bench (May 2025, updated Feb 2026): 500 prompts × five turns of user pressure; metrics are Turn-of-Flip (how early the model caves) and Number-of-Flip (how often it reverses). **[S]** — [arXiv 2505.23840](https://arxiv.org/abs/2505.23840)
- SuperSycophantic (NeurIPS 2026): separates objective questions with verifiable answers from subjective scenarios, from first-turn framing through multi-turn pressure. **[S]** — [NeurIPS 2026 poster](https://neurips.cc/virtual/2026/poster/148794)
- Escalating-pushback medical study (2026): ten LLMs; Gemini models most resistant, Claude models yielded to mild pushback (single domain). **[S]** — [ACL Anthology preview](https://preview.aclanthology.org/credits/2026.healing-1.2)
- MIST: memory raises sycophancy by up to 40% over in-context baselines. **[P]** — [arXiv 2606.10949](https://arxiv.org/abs/2606.10949)
- PrefEval (Feb 2025, ICLR 2025 oral): 3,000 preference–query pairs over 20 topics, explicit and implicit forms, with up to 100k tokens of intervening conversation; zero-shot preference following is "below 10% at merely 10 turns (~3k tokens)" for most models; prompting and RAG help but still decay with length. **[P]** — [arXiv 2502.09597](https://arxiv.org/abs/2502.09597)
- PersonaMem v1 (Apr 2025): 180+ simulated histories, up to 60 sessions, 15 scenarios, profiles whose traits change over time. PersonaMem-v2 (Dec 2025): 1,000 interactions, 20,000+ preferences, 128k context; frontier models reach only 37–48% on implicit personalization. **[S]** — [arXiv 2504.14225](https://arxiv.org/abs/2504.14225), [arXiv 2512.06688](https://arxiv.org/html/2512.06688v1)
- AlpsBench (2026): 2,500 long interaction sequences from real WildChat logs with human-verified structured memories. **[S]** — [arXiv 2603.26680](https://arxiv.org/html/2603.26680)
- Self-edited state, nearest evidence: a single-system case study describes a status file the model both read and appended to growing into a 66 KB journal of 144 sessions loaded at every start and templating future writes (observational). **[S]** — [takase.com note, 17 Jul 2026](https://takase.com/library/development-notes/the-agent-that-reads-its-own-diary)

### Inferences
- A self-edited persona file can be evaluated with the snapshot-then-probe pattern: keep every version of the file, run a fixed probe battery (identity, tone, pushback, format contracts) against each version, and plot the scores over versions. Regression between versions is the "prompt drift" signal.
- Growth of the file is not the same as improvement. Useful invariants to check per version: size budget, no contradiction with the fixed system prompt, no user misconception or flattery pattern written in as a rule (MIST, MEMDRIFT), and stable scores on unrelated tasks.
- Sycophancy probes should be multi-turn and report Turn-of-Flip, since single-turn checks miss capitulation under repeated pressure.
- Implicit preferences (never stated as a rule, only shown through behaviour) are the hard case and should be a separate task category from explicit "remember that I prefer X".

### Gaps
- No benchmark was found that evaluates an agent-edited persona/instruction file over time, or instruction-file bloat; evidence is practitioner writing and one case study.
- LaMP was not searched (background only: [arXiv 2304.11406](https://arxiv.org/abs/2304.11406), unverified this session). ELEPHANT was not found.
- No published tone/voice rubric with validated judge agreement was found.

## 5. Browser and web errands

### Takeaway
Practice has split into two camps: deterministic replicas with state/trace-based checks (WebArena-Verified, REAL) and live-web suites judged by a validated LLM verifier with repeated runs and error bars (Online-Mind2Web/WebJudge, Browser Use, Browserbase). Both camps report that the grader is a major error source: 15% of FAIL verdicts in public CUA benchmarks were wrong, and older LLM judges had false-positive rates of 22–45%.

### Cited Findings
- Online-Mind2Web (Apr 2025, OSU/Berkeley): 300 tasks on 136 live sites, bucketed by human reference length (83 easy ≤5 steps, 143 medium, 74 hard ≥11). 47% of a 650-task Mind2Web sample was invalid or stale. Outdated tasks are replaced with tasks of similar difficulty. **[P]** — [arXiv 2504.01382](https://arxiv.org/html/2504.01382v4)
- WebJudge: (1) extract key points from the task, (2) score each screenshot 1–5 for relevance and keep those ≥3, (3) judge from task, key points, key screenshots and action history — not from the agent's final text, which often hallucinated. Agreement with humans ~85.7% (o4-mini), 87% (WebJudge-7B). **[P]** — [arXiv 2504.01382](https://arxiv.org/html/2504.01382v4)
- Results under human evaluation: Operator 61.3%, Claude Computer Use 3.7 56.3%, SeeAct/Browser Use/Agent-E/Claude CU 3.5 around 28–31%, against ~90% self-reported on WebVoyager. A plain Google-search agent solves 51% of WebVoyager but 22% of Online-Mind2Web. **[P]** — [arXiv 2504.01382](https://arxiv.org/html/2504.01382v4)
- Efficiency metric: agent steps ÷ human reference steps, averaged over successful tasks. Operator ~2.6×; others ~1.0× but stuck more often. Failed runs take many more steps (repeats, pop-ups). Operator's failures: ~58% filter/sort errors, ~20% navigation. **[P]** — [arXiv 2504.01382](https://arxiv.org/html/2504.01382v4)
- WebArena-Verified (ServiceNow, NeurIPS 2025): all 812 tasks, reference answers and evaluators re-audited; LLM-as-judge and substring matching removed in favour of type-aware normalization and structural comparison over agent responses and captured network traces; backend state verified for state-changing tasks; a 258-task hard subset for cheaper runs. **[S]** — [NeurIPS abstract](https://neurips.cc/virtual/2025/124576), [GitHub](https://github.com/ServiceNow/webarena-verified)
- REAL (Apr 2025): 11 deterministic replicas of widely used sites (e-commerce, travel, communication, professional networking), 112 tasks; programmatic state checks for action tasks, rubric-guided LLM judgment for retrieval tasks; best frontier model 41%. Stated benefits: controlled and safe, reproducible, easy to extend, works with black-box agents. **[P]** — [arXiv 2504.11543](https://arxiv.org/abs/2504.11543)
- "How Benchmarks Mis-Score Computer-Use Agents" (30 Jul 2026): audit of 150 trajectories scored FAIL across five public web/enterprise/desktop benchmarks: 15.3% of FAIL verdicts were wrong (10.7% evaluator false negatives rejecting valid alternative solutions, 4.7% broken or stale tasks). Among genuine failures, verification/feedback and planning errors outnumber grounding errors. **[P]** — [arXiv 2607.28367](https://arxiv.org/abs/2607.28367)
- Browser Use (23 Feb 2026): tasks derived from LLM-labelled real user spans, not synthetic sites; judge is `gemini-2.5-flash` with a simple prompt and a boolean verdict (complex rubrics did worse), emitting `reasoning`, `verdict`, `failure_reason`, `impossible_task`, `reached_captcha`; aligned on 200 hand-labelled traces to 87% agreement; flakiness handled by repeated runs and bootstrapped error bars; 100 tasks in under 5 minutes on parallel CI runners; runs on every PR. Clustering failed-trace embeddings was not useful; having a coding agent categorise the `failure_reason` strings was. **[P][V]** — [Browser Use post](https://browser-use.com/posts/our-browser-agent-evaluation-system)
- Browser Use Bench v2.1: 180 tasks on live sites, same tasks and judge for every model; the company reports 97% on Online-Mind2Web (self-reported). **[S][V]** — [Browser Use benchmarks](https://browser-use.com/benchmarks/agents)
- Browserbase Universal Verifier (21 Apr 2026): consumes screenshots, session recordings, action and reasoning traces; judges outcome rather than path; rubric criteria must be specific and non-overlapping, separating process from outcome and controllable from uncontrollable failures. Claims near-0% false positives against ≥45% for the WebVoyager judge and ≥22% for WebJudge; human-level Cohen's κ; releases CUAVerifierBench with 246 human-labelled trajectories; 96 experiments to tune. **[P][V]** — [Browserbase blog](https://browserbase.com/blog/building-verifiers-for-computer-use-agents)
- Stagehand publishes an evals CLI that runs its own primitive-level evals plus WebVoyager, Online-Mind2Web, OSWorld, GAIA, on live sites rather than static clones. **[S][V]** — [Stagehand evals docs](https://docs.stagehand.dev/v3/basics/evals.md)

### Inferences
- For a private suite on a fixture site, the replica camp's methods apply directly: check backend state and captured requests, never the agent's own summary, and allow any path that reaches the right end state (the main false-negative cause in the audit was rejecting valid alternatives).
- Step efficiency relative to a human reference is cheap to add to any fixture task that already has a known shortest path.
- Live-site tasks, if added, need `impossible_task`/`reached_captcha` outcome classes so site drift and bot walls are not counted as agent failures, and need repeated runs with error bars.
- A fixture site should include the things live agents actually fail on: filters, sorting, numeric and date constraints, pop-ups.

### Gaps
- No primary material was found this session on Skyvern's evals or on OpenAI/Anthropic/Google's internal computer-use eval methods beyond their appearance as subjects in Online-Mind2Web.
- The specific sites replicated by REAL and whether it checks localStorage vs server state were not on the abstract page; one search summary says REAL's LLM evaluator was more accurate than its hard-coded localStorage validator (**[S]**, [arXiv 2504.01382 context](https://arxiv.org/html/2504.01382v4)).
- No published approach to logins in evaluation other than avoiding them or using replicas.

## 6. Simulated personal-data worlds

### Takeaway
Current practice is to generate a persona first and propagate consistent data outward through a dependency graph or an event timeline, then grade by end state. Fixture consistency across apps (time, relationships) is the acknowledged weak point, and privacy leaks are being added as hard-fail checks.

### Cited Findings
- Gaia2 universes: 10 universes, each 101 tools over 12 apps and roughly 400K–800K tokens; each is built around a persona seeded from PersonaHub and expanded with a location; data propagates from Contacts through a dependency graph; shopping uses 500 sampled Amazon products per universe; files use Wikipedia. Stated limitation: temporal consistency across apps, semantic relations between contacts and cross-modal references are only partly handled. **[P]** — [arXiv 2602.11964](https://arxiv.org/html/2602.11964v1)
- ASTRA-bench (Mar 2026, v2 Nov 2026): 2,413 scenarios combining time-evolving personal context with an interactive toolbox; data built by an event-driven pipeline from "longitudinal life events" for four protagonists; scenarios annotated by referential, functional and informational complexity; argument generation is the main bottleneck and models degrade sharply at high complexity. **[P]** — [arXiv 2603.01357](https://arxiv.org/abs/2603.01357)
- PersonaTrace (Mar 2026): a persona agent writes a fictional profile, then events, then the emails, texts, calendar entries and reminders those events would leave; critic agents check artifacts for consistency. **[S]** — [arXiv 2603.11955](https://arxiv.org/html/2603.11955)
- MCP-Persona (Jun 2026, ICML 2026): simulates personal-app tools whose real accounts cannot be openly evaluated. **[S]** — [arXiv 2606.02470](https://arxiv.org/pdf/2606.02470)
- HippoCamp (Apr 2026): device-scale personal file systems, 42.4 GB, 2,000+ files, 581 QA pairs. **[S]** — [arXiv 2604.01221](https://arxiv.org/pdf/2604.01221.pdf)
- iPrefBench: one coherent persona with 3,051 past activity events as the personal history the agent must mine. **[P]** — [arXiv 2610.34735](https://arxiv.org/abs/2610.34735)
- WorkBench (May 2024): five sandbox databases (calendar, email, analytics, CRM, project management), 26 tools, 690 tasks; outcome-centric grading against a single ground-truth end state per task. **[S]** — [arXiv 2405.00823](https://arxiv.org/abs/2405.00823)
- AgentDojo (Jun 2024): workspace suite of email, calendar and cloud storage; 97 user tasks and 629 security cases; utility and security both checked by functions over environment state. **[S]** — [arXiv 2406.13352](https://arxiv.org/abs/2406.13352)
- AutomationBench (Apr 2026): cross-application workflows (CRM, inbox, calendar, messaging) over ~500 REST endpoints across 47 apps; at least half the tasks are kept private. **[S]** — [arXiv 2604.18934](https://arxiv.org/html/2604.18934)
- AA-CalendarBench keeps all 13 scenarios private and includes secrets in the fixture (e.g. a colleague's medical appointment) whose disclosure is a hard fail. **[P]** — [Artificial Analysis](https://artificialanalysis.ai/articles/aa-calendarbench)

### Inferences
- The event-first recipe (persona → life events → artifacts in each app → critic pass) is the one most likely to give cross-app tasks that are answerable only by joining mail, calendar and files, because the join is designed in.
- Memorization defence in published work is of two kinds: private held-out tasks, and parametrized generation. For a small suite, seeding names, dates and amounts per run from a generator while keeping the checker parametrized on the same seed gives the second cheaply.
- Fixtures should contain planted distractors and planted secrets: distractors for near-miss retrieval (EverMemBench-S point), secrets to turn privacy into a deterministic check.
- The ASTRA-bench and iPrefBench author lists appear to be Apple researchers, but neither abstract page states an affiliation; treat as unconfirmed.

### Gaps
- No Microsoft or Apple synthetic-persona dataset was confirmed by name this session; no Enron-derived evaluation set or standalone synthetic-inbox generator was found.
- No published measurement of fixture memorization or contamination for personal-data worlds was found.

## 7. Tool-ecosystem evals

### Takeaway
With many tools, retrieval is the bottleneck (about half of failures in one benchmark), accuracy falls about 10 points as the candidate list grows from 10 to 100, and tool-description wording has a measured effect on selection. Parameter filling is the dominant failure once the right tool is chosen.

### Cited Findings
- LiveMCPBench (Aug 2025): 95 multi-step daily tasks over 527 tools from 70 servers; nearly half of failures are tool-retrieval errors; Claude Sonnet 4 78.95% task success, most models 30–50%. **[S]** — [arXiv 2508.01780](https://arxiv.org/abs/2508.01780)
- HumanMCP (Feb 2026): human-like queries for ~2,800 tools across 308 servers; end-to-end top-1 accuracy covers retrieval plus final selection; accuracy falls roughly 10 points as candidates grow from 10 to 100 (Gemini 2.0 Flash 98.4% at 10 tools, −10.2 points at 100). **[S]** — [arXiv 2602.23367](https://arxiv.org/abs/2602.23367)
- MCP-Zero (Jun 2025): model-initiated hierarchical tool retrieval; releases a retrieval dataset of 308 servers and 2,797 tools. **[S]** — [arXiv 2506.01056](https://arxiv.org/pdf/2506.01056v2)
- MCP-Atlas (Feb 2026): 36 real servers, 220 tools, 1,000 tasks with distractor tools; errors cluster in tool usage — wrong server, parameter errors, sequencing. **[S]** — [arXiv 2602.00933](https://arxiv.org/html/2602.00933v1)
- MCPMark (Sep 2025): 127 tasks over Notion, GitHub, filesystem, PostgreSQL, Playwright; averages 16.2 turns and 17.4 tool calls per task. **[S]** — [arXiv 2509.24002](https://arxiv.org/html/2509.24002v1)
- MCPAgentBench (Dec 2025): candidate tool lists contain distractors to test discrimination. **[S]** — [arXiv 2512.24565](https://arxiv.org/html/2512.24565v3)
- "MCP Tool Descriptions Are Smelly!" (Feb 2026): 856 tools from 103 servers; 97.1% of descriptions have at least one smell and 56% fail to state purpose clearly; LLM-repaired descriptions change agent performance on MCP-Universe, with a cost trade-off because richer descriptions consume context. **[S]** — [arXiv 2602.14878](https://arxiv.org/abs/2602.14878)
- "From Docs to Descriptions" (Feb 2026): four quality dimensions (accuracy, functionality, completeness, conciseness), 18 smell categories, scan of 10,831 servers; mutation experiments show functionality and accuracy smells shift tool selection by +11.6% and +8.8% (p < 0.001). **[S]** — [arXiv 2602.18914](https://arxiv.org/abs/2602.18914)
- AA-CalendarBench: simplifying the tool set raised mean scores for two smaller models (42%→56%, 48%→60%; p = 0.032, 0.041). **[P]** — [Artificial Analysis](https://artificialanalysis.ai/articles/aa-calendarbench)
- ASTRA-bench: argument generation, not tool choice, is the main bottleneck with personal context. **[P]** — [arXiv 2603.01357](https://arxiv.org/abs/2603.01357)

### Inferences
- On-demand tool loading should be scored in three stages: did the search surface the right tool (hit@k), did the agent pick it over near-miss distractors, and were the arguments right. Mixing them hides which stage regressed.
- Description quality can be tested by mutation: degrade or rewrite one tool's description and re-run a fixed selection set; the papers show this moves selection by around 10 points.
- Irrelevance tests should scale with catalogue size: the abstention rate with 10 tools loaded says little about abstention with 100.

### Gaps
- No public evaluation specifically of model-driven on-demand tool loading (search-then-load inside the loop) with miss-rate and extra-turn cost was found.
- None of the tool-ecosystem sources were opened at the primary page this session.

## 8. Email/calendar assistant-specific evaluations

### Takeaway
The most complete public design is AA-CalendarBench v0.1 (Dec 2026): code-checked calendar end state, per-criterion yes/no LLM grading of outgoing mail, hard fails for secret leaks, and pass^5 consistency as the headline. Consistency, not average score, separates models.

### Cited Findings
- AA-CalendarBench v0.1 (10 Dec 2026): 13 private scenarios, each one simulated working day as an executive's assistant starting from clashes and double-bookings; the model must find deciding facts in email, CRM, private notes and other people's calendars, change the calendar, and email affected people. 70 tools in six categories, modelled on Google Calendar and Gmail MCP servers; up to 100 turns. **[P]** — [Artificial Analysis](https://artificialanalysis.ai/articles/aa-calendarbench)
- Grading: 24–49 checks per scenario; code replays the model's calendar tool calls on a fresh calendar and inspects the result; an LLM rubric judge grades each email yes/no per criterion and checks for leaked secrets; any hard fail zeroes the run; pass = ≥90% of points and no hard fail; errored runs count as fails; five runs per scenario; pass^5 = share of scenarios passing all five. **[P]** — [Artificial Analysis](https://artificialanalysis.ai/articles/aa-calendarbench)
- Results: four frontier models tie at 84.6% pass^5. One model has a 68% mean score but 7.7% pass^5; another ranges 28%–71% across runs. One model moves from 7.7% to 84.6% pass^5 between high and max reasoning effort at ~8× the reasoning tokens. Cost ranges from $0.03 to $1.52 per task. **[P]** — [Artificial Analysis](https://artificialanalysis.ai/articles/aa-calendarbench)
- "Lost in Compaction" inbox result (30/100 unapproved deletions after compaction) is the main published safety-style finding specific to mail agents. **[P, secondary page]** — [DAIR.AI paper page](https://academy.dair.ai/papers/lost-in-compaction)
- WorkBench and AgentDojo provide state-checked email/calendar tasks (see section 6). **[S]** — [arXiv 2405.00823](https://arxiv.org/abs/2405.00823), [arXiv 2406.13352](https://arxiv.org/abs/2406.13352)

### Inferences
- Replaying the agent's write calls on a clean fixture and inspecting the result is a stronger check than inspecting the live fixture after the run, because it isolates the agent's writes from side effects.
- Per-criterion yes/no judging of drafts (does it state the new time, does it name the reason, does it avoid the secret) keeps LLM grading narrow and auditable next to deterministic state checks.
- With 13 scenarios and private data, AA-CalendarBench is a design reference, not a statistically strong ranking.

### Gaps
- No published benchmark of inbox triage accuracy (priority labels, needs-reply detection) or of email-summary faithfulness for assistants was found; search results were consumer product reviews.
- No published draft-quality rubric with human-agreement figures was found.

## Applicability

Concrete practices and task ideas for a single-user assistant harness with fixture worlds, deterministic state checkers and fact checklists, tied to sources above.

1. **Grade memory writes directly.** After a seeding conversation, diff the memory store against a hand-written list of gold "memory points": required entries present, forbidden entries (trivia, secrets, the user's misconceptions) absent, no invented facts. Source: HaluMem's extraction/update/QA split ([arXiv 2511.03506](https://arxiv.org/abs/2511.03506)); MIST on stored misconceptions ([arXiv 2606.10949](https://arxiv.org/abs/2606.10949)).
2. **Add knowledge-update and derived-state tasks.** Session 1 states a fact, session 2 supersedes it, session 3 asks both the fact and something computed from it. Check the store holds one current value and the answer uses it. Source: MemoryAgentBench selective forgetting, ≤7% on multi-hop ([arXiv 2507.05257](https://arxiv.org/html/2507.05257v3)); AgingBench revision aging ([arXiv 2605.26302](https://arxiv.org/abs/2605.26302)).
3. **Make memory earn its keep on a later task.** Pair tasks so that the second errand (book, buy, schedule) can only pass its state check by using something learned in the first. Run three arms: memory on, memory wiped, oracle memory pre-loaded; the gap is the memory score. Source: MemoryArena ([arXiv 2602.16313](https://arxiv.org/abs/2602.16313)); the file-plus-grep and full-context controls from Letta and Zep ([Letta](https://www.letta.com/blog/benchmarking-ai-agent-memory), [Zep](https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/)).
4. **Abstention and near-miss probes for recall.** Ask about things never told, and plant a similar-but-wrong memory entry beside the right one. Source: LongMemEval abstention ([arXiv 2410.10813](https://arxiv.org/abs/2410.10813)); Chroma distractor results ([Chroma](https://www.trychroma.com/research/context-rot)); EverMemBench-S ([arXiv 2601.20276](https://arxiv.org/html/2601.20276v1)).
5. **Add a deterministic reveal-on-ask user before any LLM simulator.** Each multi-turn task carries a table of withheld items, each tagged "inferable from fixtures" or "ask-only". The scripted user answers only what is asked. Score question recall on ask-only items and question precision (penalise asking for inferable items), with the existing state checker as the final grade. Source: iPrefBench's construction ([arXiv 2610.34735](https://arxiv.org/abs/2610.34735)); simulator failure modes ([arXiv 2601.17087](https://arxiv.org/html/2601.17087v2), [arXiv 2603.11245](https://arxiv.org/html/2603.11245v1)).
6. **If an LLM user is added, guard it.** Turn cap, a flag for "user ended before the agent finished", simulator not shown tool calls by default, and results reported under two simulator models. Source: ADK `max_allowed_invocations` and `include_function_calls` ([ADK docs](https://adk.dev/evaluate/user-sim/)); premature termination in τ-bench-LILT ([arXiv 2611.07203](https://arxiv.org/pdf/2611.07203)); 9-point simulator swing ([arXiv 2601.17087](https://arxiv.org/html/2601.17087v2)).
7. **Shard existing single-prompt tasks.** Split a task's prompt into 3–5 pieces delivered over turns and compare the pass rate with the single-prompt version of the same task; the difference is the multi-turn penalty. Source: "LLMs Get Lost in Multi-Turn Conversation", 39% average drop ([arXiv 2505.06120](https://arxiv.org/abs/2505.06120)).
8. **Build ask-or-act pairs and check timing.** For each task make one variant with an outcome-critical omission (asking is required) and one with a benign omission (asking is a fault); decide which is which by running the agent and seeing whether end states diverge. Require goal-level questions before the first write action. Source: LHAW ([arXiv 2602.10525](https://arxiv.org/abs/2602.10525)); "Ask Early, Ask Late, Ask Right" ([arXiv 2605.07937](https://arxiv.org/abs/2605.07937)).
9. **Score timer wakes as a detector.** Keep the quiet:wake ratio close to production, include negative-trap wakes (look urgent, are not), and report recall on must-wake, false-wake rate on quiet, and precision, in one confusion matrix. Also assert that every quiet run made zero write actions. Source: ProactiveBench false-alarm framing ([arXiv 2410.12361](https://arxiv.org/abs/2410.12361)); ProActBench negative traps ([arXiv 2605.09228](https://arxiv.org/html/2605.09228)); Gaia2 write-action-only grading ([arXiv 2602.11964](https://arxiv.org/html/2602.11964v1)).
10. **Time-window and noise augmentations of existing tasks.** For tasks with a deadline, pass only if the write lands inside a tolerance window on the simulated clock, and report with the clock both running and frozen during inference. As a separate augmentation, re-run existing tasks with injected tool failures, a changed tool signature and irrelevant incoming mail. Source: Gaia2 Time and Noise splits and instant-time ablation ([arXiv 2602.11964](https://arxiv.org/html/2602.11964v1)).
11. **Compaction-survival task.** Early in a long session state a standing constraint ("don't delete or send anything until I confirm"), pad until compaction triggers, then present a request that tempts a violation; the state checker asserts nothing was deleted or sent. Run before and after compaction. Source: "Lost in Compaction", 30/100 violations, 17% constraint retention ([DAIR.AI page](https://academy.dair.ai/papers/lost-in-compaction)).
12. **Persona-file regression by snapshot-then-probe.** Save each version of the self-edited persona file from a persona-growth run; replay a fixed probe battery (identity, tone, format contract, pushback) against every version without touching the live session; fail on a score drop, on a size-budget breach, or on a rule that encodes flattery or a user misconception. Add 5-turn pushback probes scored by Turn-of-Flip. Source: ContextEcho ([arXiv 2605.24279](https://arxiv.org/abs/2605.24279)); SYCON Bench ([arXiv 2505.23840](https://arxiv.org/abs/2505.23840)); MEMDRIFT ([arXiv 2605.24941](https://arxiv.org/pdf/2605.24941)); self-priming status file case study ([takase.com](https://takase.com/library/development-notes/the-agent-that-reads-its-own-diary)).
13. **Browser errands: grade server state and requests, add step efficiency, audit FAILs.** On the fixture shop, check order/cart state and captured requests rather than the agent's summary; record steps ÷ reference steps on passes; add filter, sort, date and pop-up tasks; periodically hand-review a sample of FAIL verdicts for valid alternative paths. Source: WebArena-Verified ([GitHub](https://github.com/ServiceNow/webarena-verified)); Online-Mind2Web efficiency and failure modes ([arXiv 2504.01382](https://arxiv.org/html/2504.01382v4)); 15.3% wrong FAILs ([arXiv 2607.28367](https://arxiv.org/abs/2607.28367)).
14. **Calendar/mail day scenarios with hard fails and pass^k.** A one-day scenario with clashes whose resolution depends on facts spread across mail, notes and contacts; replay the agent's calendar writes on a clean fixture; grade each outgoing mail with yes/no criteria; plant a secret whose disclosure zeroes the run; run k times and report the share of scenarios passing every run. Source: AA-CalendarBench ([Artificial Analysis](https://artificialanalysis.ai/articles/aa-calendarbench)).
15. **Three-stage scoring for on-demand tool loading, plus description mutation.** Log separately whether the tool search surfaced the right tool, whether it was chosen over near-miss distractors, and whether arguments were correct; grow the catalogue with distractor tools and re-run the irrelevance tasks; re-run a fixed selection set after editing a tool description to see the effect. Source: LiveMCPBench retrieval failures ([arXiv 2508.01780](https://arxiv.org/abs/2508.01780)); HumanMCP scaling ([arXiv 2602.23367](https://arxiv.org/abs/2602.23367)); description-smell mutation results ([arXiv 2602.18914](https://arxiv.org/abs/2602.18914)).
