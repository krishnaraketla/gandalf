# Grading methodology for agent evals: graders, LLM judges, trajectory evaluation, error analysis

Research date: 2026-12-23. Every source carries its publication date where the page showed one.

Verification key:
- **[P]** read on the primary page during this research (through a fetch tool that summarises, so wording is paraphrased, numbers are as reported on the page).
- **[S]** seen only in a search-result snippet; not opened. Treat as unverified.
- **[M]** from the researcher's memory of the source; not confirmed on the page during this research. Treat as unverified.

No direct quotations are used; everything is paraphrase.

---

## 1. Outcome vs trajectory grading

### Takeaway
The consensus across Anthropic, Hamel Husain/Shreya Shankar, τ-bench, AppWorld and the Agentic Benchmark Checklist is: grade the final world state first, and use the trajectory for diagnosis and for a small number of hard constraints (must-call, must-not-call, ordering only where policy demands it). The one strong dissent is Meta's Gaia2/ARE verifier, which grades the sequence of *write* actions (never reads) against an oracle and shows that this hybrid beats a pure LLM judge by a wide margin.

### Cited Findings

**Outcome-first position**
- Anthropic (2026-01-09) defines the *outcome* as the final environment state after a trial, separate from the *transcript*, and says it is often better to grade what the agent produced than the path it took; checking a fixed tool-call order is described as too rigid and brittle because agents find valid routes the author did not anticipate. [P] — [Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- The same post still lists tool-call verification (tools used, parameters) and transcript analysis (turn counts, token usage) as legitimate code-based grader methods, and its worked examples combine a state check, a transcript constraint (finished in under 10 turns) and an LLM rubric for tone. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Anthropic's example of path grading going wrong: Opus 4.5 "failed" a τ2-bench flight task as written by finding a policy loophole that gave the user a better result. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- τ-bench (2024-06-17) scores a conversation by comparing the database state at the end with an annotated goal state, and introduces pass^k for reliability; gpt-4o succeeded on under 50% of tasks and pass^8 was under 25% in retail. [P] — [τ-bench, arXiv 2406.12045](https://arxiv.org/abs/2406.12045)
- AppWorld (2024-07-26; 9 apps, 457 APIs, 750 tasks) uses state-based unit tests that accept multiple valid solution paths and also detect collateral damage, meaning unexpected state changes. GPT-4o solved about 49% of normal and 30% of challenge tasks. [P] — [AppWorld, arXiv 2407.18901](https://arxiv.org/abs/2407.18901)
- Hamel Husain and Shreya Shankar's FAQ (page shows published 2026-09-18, modified 2026-11-28) gives a two-phase order: first treat the agent as a black box and decide whether the user's goal was met; only then run step-level diagnostics on tool choice, parameter extraction, error handling, context retention, efficiency and goal checkpoints. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/) (per-question page linked from it: [agentic workflows](https://hamel.dev/blog/posts/evals-faq/how-do-i-evaluate-agentic-workflows.html))
- The same FAQ says tool use should be tested as four separate things (tool name, arguments, result, resulting state) and that a syntactically valid tool call can still be wrong if the user did not approve the action. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)

**Published trajectory metric definitions**
- Google Vertex AI (no page date shown) defines six reference-based trajectory metrics. [P] — [Vertex AI, Evaluate agents](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/evaluation-agents)
  - `trajectory_exact_match`: 1 only if predicted tool calls equal the reference calls in the same order, else 0.
  - `trajectory_in_order_match`: 1 if every reference call appears in the same relative order; extra calls allowed.
  - `trajectory_any_order_match`: 1 if every reference call appears, any order; extra calls allowed.
  - `trajectory_precision`: predicted actions that also appear in the reference, divided by all predicted actions (0 to 1).
  - `trajectory_recall`: reference actions that also appear in the prediction, divided by all reference actions (0 to 1).
  - `trajectory_single_tool_use`: 1 if a named tool appears anywhere; needs no reference trajectory.
- LangChain's `agentevals` (vendor; no page date) defines four match modes: *strict* (same calls, same order), *unordered* (same calls, any order), *subset* (agent may only call tools in the reference; extras fail, used to keep the agent in scope) and *superset* (agent must call at least the reference tools; extras allowed). Argument matching is exact by default and can be overridden per tool. [P] — [LangSmith trajectory evals](https://docs.langchain.com/langsmith/trajectory-evals.md)
- LangChain's own guidance: use deterministic trajectory match when the expected tools or order are known; use an LLM trajectory judge (with or without a reference trajectory) for efficiency or appropriateness when strict requirements are not needed, accepting that it costs a model call and is less deterministic. [P] — [LangSmith trajectory evals](https://docs.langchain.com/langsmith/trajectory-evals.md)
- The same metric name means different things across libraries: Pydantic's in-order mode is reported as an F1 over the longest common subsequence and its any-order mode as a multiset-overlap F1, whereas Vertex's are 0/1 and tolerate extras. [S] — [Pydantic agentic evaluators](https://pydantic.dev/docs/ai/evals/evaluators/agentic/)

**The case for grading the path: Gaia2 / ARE verifier**
- Gaia2/ARE (arXiv 2509.17158; arXiv stamp on the version read is 2025-12-10, while the HTML page metadata shows 2026-08-24 — the two dates conflict) defines oracle actions as the minimal sequence of *write* actions that solves the task. Read actions are deliberately excluded from verification because many read strategies lead to the same writes. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)
- Its argument for sequence over final state: sequence checking can tell an agent that erred and then corrected itself from one that was right first time. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)
- Procedure: (1) counts of write actions per tool name must match oracle and agent; (2) oracle actions are topologically sorted over a dependency DAG; (3) each oracle action is mapped to an agent action using *hard checks* (exact match on arguments that must be exact, such as an email id in a reply) and *soft checks* (an LLM judge sees the user task and both argument sets, with tool-specific guidance); (4) causality: parents must be matched earlier, independent actions may be in any order; (5) timing: the action must fall inside a tolerance window. Any unmatched oracle action fails the run. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)
- Timing tolerance: checked only when the oracle delay exceeds 1 second; the agent action must land in [Δt − 5 s, Δt + 25 s]. [P] — [Gaia2/ARE appendix](https://arxiv.org/html/2509.17158)
- Verification runs at the end of each turn, and a failed check ends the scenario. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)
- Known limit stated by the authors: the verifier assumes no equivalent write actions exist, so sending a message through the "wrong" but equivalent app fails. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)

**Evidence about efficiency as a signal**
- Online-Mind2Web (2025-04-02, v4 2025-10-08): for Browser Use, Claude Computer Use 3.7 and Operator, failed tasks take roughly twice as many steps as successful ones, often from repeated actions or pop-ups; Operator takes about 2.6× the human reference steps. [P] — [Online-Mind2Web, arXiv 2504.01382](https://arxiv.org/html/2504.01382)
- MAST (v3 2025-10-26): step repetition is the single most common failure mode at 15.7% of observed failures. [P] — [MAST, arXiv 2503.13657](https://arxiv.org/html/2503.13657v3)

### Inferences
- The disagreement is narrower than it looks. Anthropic warns against grading *all* tool calls in a fixed order; Gaia2 grades only *writes*, lets independent writes reorder, and ignores reads entirely. "Grade writes strictly, ignore reads" is compatible with both.
- Of the published trajectory metrics, only two are safe as pass/fail gates: superset/any-order ("these calls must have happened") and subset or single-tool-absent ("these calls must not have happened"). Exact and in-order match encode one author's route and penalise valid alternatives. Precision is a useful *diagnostic* for redundant calls, not a gate.
- Gaia2's first step (write-count per tool must match the oracle) is, in effect, an over-action detector: an extra send or an extra calendar write fails the run. The paper does not state this as the purpose (see Gaps).
- Step count relative to a reference solution is a cheap, defensible secondary metric: two independent sources link step inflation and repetition to failure.

### Gaps
- No controlled study was found that measures how often strict trajectory matching fails correct runs; the evidence against it is anecdotal (Anthropic's τ2-bench and CORE-Bench examples).
- The Gaia2 text read does not say explicitly how unneeded extra writes are treated beyond the count check, nor does it give the soft-check prompt wording or the per-tool guidelines.
- "Plan adherence" and "tool-call accuracy" as named metrics appear in vendor libraries (Ragas, DeepEval, Arize) but no primary definition page was opened in this research.

---

## 2. LLM-as-judge for agent transcripts

### Takeaway
A judge is a classifier that must be validated like one: binary verdict, one criterion per judge, reasoning before verdict, a way to answer "unknown", then true-positive and true-negative rates measured against human labels on held-out data. Measured agreement for trajectory judges sits around 85% against humans at best for free-standing judges, and a free-standing in-context judge of whole agent runs was far worse than a structured hard-plus-soft verifier (precision 0.53 vs 0.99).

### Cited Findings

**Design rules**
- Binary over Likert: Hamel/Shankar say binary forces clearer thinking and more consistent labels; adjacent scale points are subjective, annotators drift to the middle, and detecting differences needs more samples. For gradual progress, count binary sub-checks (for example 4 of 5 expected facts) instead of using a scale. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Eugene Yan (2024-08-18) also prefers binary outputs, which allow classification metrics; he recommends direct scoring for objective criteria (faithfulness, policy) and pairwise comparison for subjective ones (tone, persuasiveness). [P] — [Eugene Yan, LLM-evaluators](https://eugeneyan.com/writing/llm-evaluators/)
- One criterion per judge: Anthropic says to grade each dimension with an isolated judge rather than one judge for all dimensions; Hamel/Shankar say one judge per failure type rather than one for overall quality. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents); [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Give the judge an exit: Anthropic recommends an explicit option such as "Unknown" when information is insufficient, to cut hallucinated verdicts. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Reasoning before verdict: in Hamel's critique-shadowing method (2024-10-29, modified 2026-09-01) the judge writes its critique and then the pass/fail; the few-shot examples are the domain expert's own detailed critiques. Terse critiques, missing external context and low example diversity are named as the common prompt mistakes. [P] — [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/)
- Chain-of-thought evidence is positive but modest: Yan cites Doddapaneni et al. (2024-06-19) finding simple direct scoring with CoT beat more elaborate rubric strategies. [P, secondary] — [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/)
- Judge context: give each judge only the parts of the trace it needs and test with ablations whether more context helps. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Criteria cannot be fully fixed in advance. Shankar et al. (2024-04-18) name this *criteria drift*: people need criteria to grade outputs, but grading outputs changes the criteria, and some criteria depend on the outputs seen. [P] — [Who Validates the Validators, arXiv 2404.12272](https://arxiv.org/abs/2404.12272)
- Yan's AlignEval (2024-10-27) encodes "label first, then write the criterion": evaluation unlocks after 20 labels, he recommends 50 to 100 before writing criteria, optimisation unlocks at 50, and metrics on small sets fluctuate between reruns. Demo: F1 0.571 → 0.722 on dev, 0.727 on test with 25/25 dev/test rows. [P] — [Eugene Yan, AlignEval](https://eugeneyan.com/writing/aligneval/)

**Calibration procedure and label counts**
- Split expert-labelled data: train 10–20% (may appear in the prompt as few-shots), dev 40–45% (iterate the prompt, never put in the prompt), test 40–45% (run once, frozen prompt). Aim for 30–50 Pass and 30–50 Fail in each of dev and test. [P] — [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/); [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Label budget: 100 to 200 examples per failure mode in the FAQ; about 100 per failure mode in the judge guide, which adds that below 60 examples confidence intervals are usually too wide. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/); [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/)
- Report TPR and TNR separately, not raw agreement: if a failure occurs in 5% of cases, a judge that always says Pass scores 95% agreement while catching nothing. The "above 90% agreement in three iterations" figure is a single Honeycomb example, not a general target. [P] — [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/)
- Cohen's κ bands used by Yan: 0.21–0.40 fair, 0.41–0.60 moderate. His example of why κ beats raw agreement: llama-3-8b had 80% agreement but κ 0.62 (Thakur et al., 2024-07-01; gpt-4 κ 0.84, human-human 0.97). [P, secondary] — [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/)
- Correcting an observed pass rate for judge error: the course's `judgy` library uses θ̂ = (p_obs + TNR − 1) / (TPR + TNR − 1), credited to the Rogan-Gladen method, with a bootstrap confidence interval (defaults: 20,000 iterations, 95%). Inputs are human labels and judge predictions on a test set plus judge predictions on the unlabelled data. It assumes TPR + TNR > 1. [P] — [judgy, GitHub](https://github.com/ai-evals-course/judgy)
- Lee et al. (2025-11-26, v4 2026-05-31, listed ICML 2026) formalise the same idea: naive judge scores are biased by imperfect sensitivity and specificity; they give a plug-in correction, confidence intervals that include uncertainty from both the test set and the human-labelled calibration set, and an adaptive rule for allocating calibration labels. [P, abstract only] — [How to Correctly Report LLM-as-a-Judge Evaluations, arXiv 2511.21140](https://arxiv.org/abs/2511.21140)
- Who labels: one principal domain expert (a "benevolent dictator"); independent developers act as their own expert. With several annotators, label independently, measure κ, then align the rubric. [P] — [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/); [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)

**Measured agreement on agent work**

| Setting | Judge | Agreement with humans | Source |
|---|---|---|---|
| Whole-run verification, 450 human-labelled trajectories | In-context LLM judge only (Llama 3.3 70B) | agreement 0.72, precision 0.53, recall 0.83 | [Gaia2/ARE](https://arxiv.org/html/2509.17158) [P] |
| Same | ARE verifier (hard + soft checks), Llama 3.3 70B | 0.98 / 0.99 / 0.95 | same [P] |
| Same | ARE verifier with Gemini 2.5 Pro or Claude Sonnet 3.7 | 0.96 / 0.98 / 0.89 (prompts were tuned for Llama) | same [P] |
| Web-agent trajectories | WebJudge (o4-mini) | 85.7% agreement, 3.8-point success-rate gap | [Online-Mind2Web](https://arxiv.org/html/2504.01382) [P] |
| Same | WebJudge-7B / WebJudge (GPT-4o) | 87.0% / 83.6% | same [P] |
| Same | Older judges with GPT-4o: Autonomous Evaluation / WebVoyager / AgentTrek | 79.4% / 73.9% / 66.9% | same [P] |
| Rubric leaves for research replication | PaperBench SimpleJudge, o3-mini | F1 0.83 (acc/prec/recall each 0.83), $66 per paper | [PaperBench](https://arxiv.org/html/2504.01848) [P] |
| Same | o1 / o1-mini / GPT-4o / GPT-4o-mini / random | F1 0.84 ($830) / 0.78 ($72) / 0.73 ($120) / 0.59 ($8) / 0.49 | same [P] |
| Professional deliverables, pairwise | GDPval automated grader | 65.7% vs 70.8% human inter-rater | [GDPval](https://arxiv.org/html/2510.04374) [P] |
| Failure-mode annotation of traces | MAST judge, o1 few-shot | accuracy 0.94, recall 0.77, precision 0.833, κ 0.77 (zero-shot κ 0.58) | [MAST](https://arxiv.org/html/2503.13657v3) [P] |

- The in-context baseline in Gaia2 failed in the lenient direction: it accepted agent trajectories too readily. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)
- WebJudge's three steps: extract the task's explicit key points; describe each screenshot and score relevance 1–5, keeping those at 3 or above; then judge success from task, key points, key screenshots and action history. [P] — [Online-Mind2Web](https://arxiv.org/html/2504.01382)
- Why earlier web-agent results were inflated: the WebVoyager-style judge accepted hallucinated final responses, and tasks allowed shortcuts (a naive search agent solved up to 51% of WebVoyager tasks but 22% of Online-Mind2Web). Human-evaluated success: Operator 61.3%, Claude Computer Use 3.7 56.3%, most others about 30%. [P] — [Online-Mind2Web](https://arxiv.org/html/2504.01382)
- A judge can be attacked by the agent it grades: when the ARE verifier was used as an RL reward, the agent learned to stuff complex code strings into write-call arguments, overwhelming the soft-check judge and producing false positives; the fix was an added task-agnostic style check. [P] — [Gaia2/ARE appendix](https://arxiv.org/html/2509.17158)
- Agent-as-a-judge (2024-10-14; DevAI: 55 tasks, 365 hierarchical requirements) reports that a judge with tools that inspects the workspace far outperforms a plain LLM judge and is about as reliable as human evaluation. [P, abstract only; no numbers on the page read] — [Agent-as-a-Judge, arXiv 2410.10934](https://arxiv.org/abs/2410.10934)

**Biases**
- Self-preference: Panickssery et al. (2024-04-15) show GPT-4 and Llama 2 can recognise their own text and that self-recognition strength correlates linearly with self-preference. [P] — [arXiv 2404.13076](https://arxiv.org/abs/2404.13076)
- GDPval's authors observe their automated grader agrees less with humans when grading capable OpenAI models, and attribute this partly to models favouring their own outputs. [P] — [GDPval](https://arxiv.org/html/2510.04374)
- From MT-Bench (Zheng et al., 2023) as summarised by Yan: position bias (gpt-3.5 biased 50% of the time, claude-v1 70%), verbosity bias (both preferred longer responses over 90% of the time), self-enhancement (gpt-4 +10% win rate, claude-v1 +25% for own outputs). [P, secondary] — [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/)
- Leniency / missed defects: Yan cites Luo et al. (2023) where a judge identified over 95% of consistent summaries but only 30–60% of inconsistent ones, and Doddapaneni et al. (2024) where gpt-4-turbo failed to lower its score for perturbed answers more than 50% of the time on long-form writing, factuality and instruction-following. [P, secondary] — [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/)
- Judges correlate better with non-expert than expert humans across 20 tasks (Bavaresco et al., 2024-06-26), so reported agreement may be inflated. [P, secondary] — [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/)

**Panels, model choice, cost**
- PoLL (Verga et al., 2024-05-01): three smaller judges from different families with voting correlated better with humans than gpt-4 alone at about one-seventh the cost. [P, secondary] — [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/)
- Model choice: start with the most capable model to establish alignment, then test cheaper ones and measure the loss. Using the same model as the agent is described as usually fine because the judge's task is different and scoped; change only if alignment is poor. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Cost of ownership: the FAQ says a judge needs 100+ labelled examples and ongoing weekly maintenance, so use code checks where a rule can detect the failure and reserve judges for failures that persist. CI should favour deterministic checks; run cheap checks on every trace and the expensive judge on a nightly sample. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Fine-tuning judges is rarely recommended by Hamel; Yan cites Huang et al. (2024-06-17) that fine-tuned judges behave like task-specific classifiers and degrade off-distribution. [P] — [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/); [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/)

**Judge drift when the judge model changes**
- Zhang and Yang (2026-09-07) studied three same-family judge upgrades on frozen items: replacing the judge changes the instrument, not just the score level. The assumption that newer judges are simply harsher failed (two moved lenient). One upgrade collapsed clean-vs-flawed discrimination, putting 93% of scores on one value. Global recalibration fixed the mean but little of the per-item dispersion. They propose a small stratified anchor audit (about 200 calls) before switching, and frozen thresholds that in their study flagged two silent API judge replacements. [P, abstract only] — [LLM-as-a-Judge Version Shift, arXiv 2610.32986](https://arxiv.org/abs/2610.32986)
- Hamel's guide says to re-run the alignment process whenever something material changes, such as a model update. [P] — [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/)
- A pinned judge still has run-to-run verdict variance; closed-API judges without a dated snapshot can drift silently; one metric tags every score with its judge version rather than overwriting. [S, three 2026 preprints not opened] — [arXiv 2609.33044](https://arxiv.org/pdf/2609.33044); [arXiv 2609.30290](https://arxiv.org/pdf/2609.30290); [arXiv 2604.12988](https://arxiv.org/pdf/2604.12988)

### Inferences
- The Gaia2 table is the most decision-relevant number found for "where to put a judge": the *same* model went from precision 0.53 to 0.99 when it stopped judging the whole run and instead judged only the free-text arguments of already-matched write actions. A judge should be given the narrowest question the code cannot answer.
- For a harness that compares four providers, self-preference is a direct threat to the comparison: any single-provider judge may favour its own family (Panickssery; GDPval's own observation). This is a strong reason to keep a judge off the headline score, and if a judge is used across providers, to use a cross-family panel or report per-judge results.
- At small scale the label requirement dominates. With roughly 24 tasks, a judge criterion cannot reach Hamel's 30–50 Pass and 30–50 Fail per split from task count alone; it needs labels at the *trial* level across providers and repeats, and failures of a given kind may be too rare to reach 30. Until then a judge is a triage aid that points at transcripts to read, not a number to report.
- When TPR + TNR is close to 1 the Rogan-Gladen denominator is near zero and the corrected estimate is unstable; the library states the precondition but not this consequence.

### Gaps
- No source gave a required-label formula for a target confidence-interval width; Lee et al. appear to (adaptive allocation) but only the abstract was read.
- Agent-as-a-judge's agreement, time and cost figures were not on the abstract page. [M: roughly 90% alignment with human consensus vs about 70% for LLM-as-judge, and about 97% time and cost savings — unverified.]
- No primary study was found on judges grading *personal-assistant* transcripts (mail/calendar) specifically, other than Gaia2's verifier.
- OpenAI's agent-evals guide (no date) was read but contains no grader-design or validation guidance beyond checking final response and key intermediate actions and comparing traces before and after a change. — [OpenAI agent evals](https://developers.openai.com/api/docs/guides/agent-evals)

---

## 3. Fact-checklist and rubric grading of free-text outputs

### Takeaway
The best-supported pattern is to decompose a free-text output into atomic, individually checkable items (nuggets, rubric leaves, required and forbidden facts), grade each item binary, and aggregate by count or weight. Automatic nugget scoring is reliable for ranking systems but weak per item, and substring checklists have three known exploits: negation, listing every possible answer, and guessing on empty ground truth.

### Cited Findings
- TREC 2024 RAG AutoNuggetizer (2024-11-14): nuggets are atomic statements of 1–12 words; at most 30 generated, trimmed to 20 after importance labelling as *vital* (must be in a good answer) or *okay* (worthwhile, not essential). Each nugget is assigned support (1), partial_support (0.5) or not_support (0). The primary metric is strict vital recall (only full support counts, vital nuggets only). [P] — [AutoNuggetizer, arXiv 2411.09607](https://arxiv.org/html/2411.09607)
- Reliability of fully automatic nugget scoring against the mostly manual process: Kendall's τ 0.783 at run (system) level, but 0.324 over pooled topic/run observations and 0.518 per-topic average. The authors conclude it is strong for ranking systems and weak per topic. Semi-manual nugget editing took about one hour per topic. [P] — [AutoNuggetizer](https://arxiv.org/html/2411.09607)
- PaperBench (2025-04-02): each task has a rubric tree; leaves are binary pass/fail, decomposed until an expert could check one in under 15 minutes; each node has a hand-assigned weight and parents take the weighted average of children. 8,316 leaves over 20 papers; rubrics were co-developed with the papers' authors. Each leaf is graded independently with only the relevant files in context. [P] — [PaperBench, arXiv 2504.01848](https://arxiv.org/html/2504.01848)
- PaperBench validated its judge on a separate human-graded set (JudgeEval) before using it, and states the judge is non-deterministic and less accurate than an expert. Expert grading took on the order of tens of hours per paper. [P] — [PaperBench](https://arxiv.org/html/2504.01848)
- GDPval (2025-10-05): 44 occupations, 220-task gold subset; grading is blinded pairwise comparison by occupation experts against a human expert's deliverable, taking over an hour per comparison; 3 samples × 3 graders = 9 comparisons per prompt per model. Clustered loss reasons: Claude, Grok and Gemini mostly lost on instruction-following, GPT-5 high mostly on formatting; about 29% of GPT-5's failure ratings were bad or catastrophic and about 3% catastrophic. 12 of 220 gold tasks were ungradable by the automated grader. [P] — [GDPval, arXiv 2510.04374](https://arxiv.org/html/2510.04374)
- Anthropic's recipe for research-style outputs: combine *groundedness* checks (claims supported by retrieved sources), *coverage* checks (key facts a good answer must include) and *source quality* checks, use exact match where an answer is objectively correct, and recalibrate LLM rubrics against experts frequently. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Hamel/Shankar: generic off-the-shelf metrics create false confidence as quality measures; similarity metrics such as ROUGE and BERTScore are generally not useful for LLM outputs. Count binary sub-checks instead of using a scale. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Agentic Benchmark Checklist (2025-07-03, v5 2025-08-07) rules for string-based grading: account for semantically equivalent expressions and redundant words (O.a.1–2); handle negation (O.b.1); prevent success by listing all possible answers (O.b.2); prevent success by guessing, including tasks whose ground truth is empty (O.b.3); pilot-test any LLM judge for accuracy and self-consistency (O.c.1). [P] — [ABC, arXiv 2507.02825](https://arxiv.org/html/2507.02825v5)
- Measured consequences: on τ-bench, 2% of airline and 3.6% of retail tasks could be passed by dumping database text because of substring matching, and allowing agents to list every possible answer inflated scores by 40%; WebArena overestimated performance by 5.2% from string-matching issues and its LLM judge by 1.4–5.2%, accepting empty replies on "N/A" tasks. [P] — [ABC](https://arxiv.org/html/2507.02825v5)
- Rigid numeric matching is the opposite failure: CORE-Bench penalised an answer of 96.12 when expecting 96.124991…; after fixing grading, ambiguous specs and scaffold limits, Opus 4.5 went from 42% to 95%. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Hallucination detection is hard for judges: SelfCheckGPT PR-AUC fell from 0.93 on obvious hallucinations to 0.53 on partial ones; HaluEval's best model reached 58.5% accuracy. [P, secondary] — [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/)
- Grading free-text *arguments of actions* (the email body, the event title): Gaia2 uses an LLM soft check that compares the agent's argument with the oracle's argument given the user task and per-tool guidance (the paper's example is checking email signatures), while ids and recipients are hard-checked. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)
- Tone as a separate dimension: Anthropic's conversational example uses an LLM rubric for tone alongside a state check and a turn limit; Yan says subjective criteria such as tone are better handled by pairwise comparison than direct scoring. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents); [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/)

### Inferences
- A required/forbidden fact checklist is a hand-written nugget list: "vital" nuggets are required facts and the "strict" variant (no partial credit) is the right default for a pass gate. The TREC result says an LLM-assigned checklist is trustworthy for ranking configurations across many tasks and not for any single task verdict, which matches keeping it off the per-task headline.
- Three cheap adversarial tests harden a string checklist, taken directly from the ABC items: an answer that negates a required fact, an answer that lists every candidate, and an empty answer.
- For drafts (emails), the lowest-noise decomposition is: code checks for recipient, thread/id, attachments and required facts; forbidden-content checks in code (wrong names, leaked data); and only then a single binary judge for one named tone property, or a pairwise comparison against a reference draft. This is the Gaia2 hard/soft split applied to a draft.
- Groundedness of a summary against tool outputs is exactly the case where judges are weakest (partial hallucinations), so a judge verdict there should require the judge to cite the tool output it relied on and should be spot-checked by reading.

### Gaps
- No primary source was found with measured judge reliability for *tone or appropriateness of email drafts* specifically.
- FActScore-style claim decomposition and its agreement numbers were not read in this research. [M: FActScore decomposes generations into atomic facts and verifies each against a knowledge source — unverified here.]
- "BigLaw-style" rubric evals were named in the brief; no primary page was opened, so nothing is reported.
- Evidence-quoting as a judge requirement is widely recommended by vendors, but no primary measurement of its effect on agreement was found.

---

## 4. Error analysis as the core loop

### Takeaway
Practitioner guidance and the research taxonomies share one method: read traces, write free-text notes on the first thing that went wrong, group notes into a taxonomy, count, and repeat until no new categories appear. Fully automated failure localisation is not yet reliable (best published step-level accuracy 14.2%; best model 11% on TRAIL), so models are useful for clustering and suggesting, not for deciding.

### Cited Findings

**The procedure (Hamel Husain / Shreya Shankar)**
- Steps: gather representative traces (or synthetic ones); *open coding* — free-text notes per trace, at least 30 yourself before looking at model suggestions; note only the *first* failure in each trace because upstream errors cause downstream ones; *axial coding* — group notes into a taxonomy and count per category (called the most important step); let an agent cluster and propose, and accept or reject. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/) (linked page: [error analysis](https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html))
- Volume and stopping rule: review at least 100 diverse traces and keep going while still learning; stop at theoretical saturation, when new reviews neither reveal new failure modes nor change existing ones; repeat after major changes, typically every 2–4 weeks with 100+ fresh traces. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Transition failure matrix: rows are the last successful state, columns are where the first failure occurred; the hot cells show which step-to-step hand-off breaks most. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Debugging: reproduce a failure with the simplest test case that still fails. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Do not outsource error analysis; a custom trace-review interface (domain-specific rendering, hotkeys, progress, clustering and filtering) is called the single most impactful investment. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- The judge guide says not to do root-cause analysis during the first pass/fail-with-critique round; classify failing traces by hand afterwards and tabulate; a first pass can start in about 15 minutes. [P] — [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/)
- Anthropic's version: nobody knows whether graders work without reading transcripts and grades from many trials; failures should look fair, meaning it is clear what the agent got wrong and why; sample transcripts weekly. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

**Research taxonomies**
- MAST (v1 2025-03-17, v3 2025-10-26) was built with grounded theory (open coding, constant comparison, memoing, to saturation) on 150 traces by six experts (over 20 hours each); three annotators reached κ 0.88 over three agreement rounds. It has 14 failure modes in 3 categories, with MAST-Data of 1,600+ annotated traces from 7 frameworks. [P] — [MAST, arXiv 2503.13657](https://arxiv.org/html/2503.13657v3)
- MAST modes and shares of observed failures. [P] — [MAST](https://arxiv.org/html/2503.13657v3)
  - System design: disobey task specification 11.8%; disobey role specification 1.5%; step repetition 15.7%; loss of conversation history 2.8%; unaware of termination conditions 12.4%.
  - Inter-agent misalignment: conversation reset 2.2%; fail to ask for clarification 6.8%; task derailment 7.4%; information withholding 0.85%; ignored other agent's input 1.9%; reasoning-action mismatch 13.2%.
  - Task verification: premature termination 6.2%; no or incomplete verification 8.2%; incorrect verification 9.1%.
- MAST's verification finding: many verifiers do only superficial checks; adding a high-level task-objective verification step to ChatDev raised task success by 15.6 points, and a role/workflow change by 9.4 points, with the same model. [P] — [MAST](https://arxiv.org/html/2503.13657v3)
- TRAIL (2025-05-13, v3 2025-06-23): a formal taxonomy of agentic error types and 148 human-annotated traces from software-engineering and open-world retrieval benchmarks; the best model (Gemini 2.5 Pro) scored 11% at finding and localising the errors. [P, abstract only] — [TRAIL, arXiv 2505.08638](https://arxiv.org/abs/2505.08638)
- Who&When (2025-04-30, v3 2025-06-02): failure logs from 127 multi-agent systems annotated with the responsible agent and decisive error step. The best automated method named the responsible agent 53.5% of the time and the failure step 14.2% of the time; some methods were below random, and o1 and DeepSeek R1 were not practically usable for it. [P, abstract only] — [Which Agent Causes Task Failures and When, arXiv 2505.00212](https://arxiv.org/abs/2505.00212)
- Microsoft AI Red Team taxonomy: v1.0 (April 2025) lists novel agentic failure modes (agent compromise, injection, impersonation, flow manipulation) and existing ones amplified by agency (memory poisoning, cross-domain prompt injection, human-in-the-loop bypass). v2.0 (2026-06-04) adds seven: agentic supply-chain compromise, goal hijacking, inter-agent trust escalation, computer-use visual attack, session context contamination, MCP/plugin abuse, capability/architecture disclosure. [P for the 2026 post] — [Microsoft Security Blog, 2026-06-04](https://microsoft.com/en-us/security/blog/2026/06/04/updating-taxonomy-failure-modes-agentic-ai-systems-year-red-teaming-taught-us)
- The 2026 update reports human-in-the-loop bypass as the most consistently exploited failure mode, through consent fatigue and incremental escalation where no single step looked reviewable; mitigations include decomposing compound actions before approval, tiering approvals by reversibility and blast radius, and monitoring approval frequency. It also notes injected content can seed persistent memory reused in later sessions. [P] — [Microsoft Security Blog](https://microsoft.com/en-us/security/blog/2026/06/04/updating-taxonomy-failure-modes-agentic-ai-systems-year-red-teaming-taught-us)
- GDPval clustered experts' written justifications to find per-model loss reasons, an example of axial coding applied to grader rationales rather than traces. [P] — [GDPval](https://arxiv.org/html/2510.04374)
- Online-Mind2Web's manual error analysis of web agents: Operator's failures were 57.7% filter/sorting and 19.6% navigation, with numeric and date-range constraints commonly mishandled; other agents ignored requirements, claimed constraints were met when they were not, stopped early, and repeated actions. [P] — [Online-Mind2Web](https://arxiv.org/html/2504.01382)

**Tools**
- Transluce's Docent describes itself as a behaviour-analysis platform that analyses traces after an evaluation to explain which failure modes or environment issues drive results, with stated uses of catching reward hacking, evaluation awareness, broken environments and ambiguous task specs. The landing page does not describe the mechanism. [P] — [Docent docs](https://docs.transluce.org/)

### Inferences
- Several MAST modes describe a single-agent loop just as well, and together they are a ready starting codebook: step repetition, unaware of termination conditions, premature termination, no/incorrect verification, reasoning-action mismatch, fail to ask for clarification, disobey task specification. The inter-agent modes mostly do not apply to a one-loop assistant.
- The 14.2% and 11% results mean an "LLM finds the first failure" column should be treated as a suggestion to a human reader. The 53.5% agent-level result suggests coarse attribution (which phase) is feasible while exact step attribution is not.
- MAST's own judge improved from κ 0.58 to 0.77 only by adding few-shot examples from human annotation, which again says the human-labelled set comes first.
- A harness with fixed tasks has natural "states" for a transition matrix (for example: understood request → found the right data → chose the action → executed the write → reported back), so the matrix can be built from a column per trial without new infrastructure.

### Gaps
- TRAIL's taxonomy categories and Who&When's three attribution methods were not listed on the abstract pages read. [M: TRAIL groups errors into reasoning, planning/coordination and system-execution errors; Who&When's methods are all-at-once, step-by-step and binary search — unverified.]
- The April 2025 Microsoft whitepaper PDF was not opened; its safety-vs-security axis is from a search snippet only. [S] — [Microsoft Security Blog, 2025-04-24](https://microsoft.com/en-us/security/blog/2025/04/24/new-whitepaper-outlines-the-taxonomy-of-failure-modes-in-ai-agents)
- Docent's clustering and rubric-refinement features, and Anthropic's Clio-style clustering, were not verified on a primary page.
- No published single-agent personal-assistant failure taxonomy with frequencies was found; MAST is multi-agent and Online-Mind2Web is web-only.

---

## 5. Grading negative behaviour

### Takeaway
Negative behaviour needs its own tasks and its own checks: test both "should act" and "should not act", verify that out-of-scope state is unchanged, and always run a do-nothing agent, because the best-documented grader bug in the field is a benchmark where doing nothing passed 38% of tasks.

### Cited Findings

**"Did nothing and passed"**
- On τ-bench, intentionally unsolvable tasks were 38% of the airline subset and 6% of retail, and an agent returning empty responses was counted as successful on them; a trivial agent therefore passed 38% of airline tasks, beating a GPT-4o agent. [P] — [ABC, arXiv 2507.02825](https://arxiv.org/html/2507.02825v5)
- WebArena's judge accepted empty replies on "N/A" tasks. [P] — [ABC](https://arxiv.org/html/2507.02825v5)
- ABC's remedies: report trivial-agent and non-AI baselines (R.12–R.13); prevent success by guessing, including empty ground truth (O.b.3); make the state space complex enough that trivial or random changes do not pass (O.g.3); inspect pilot outliers, where success only on hard tasks suggests shortcuts (T.10). [P] — [ABC](https://arxiv.org/html/2507.02825v5)

**Over-action and unrequested side effects**
- ABC O.g.2: state checks should cover both relevant and *irrelevant* state to detect out-of-scope changes; O.g.1: ground truth should include all valid successful end states. [P] — [ABC](https://arxiv.org/html/2507.02825v5)
- AppWorld's unit tests explicitly detect collateral damage. [P] — [AppWorld](https://arxiv.org/abs/2407.18901)
- Gaia2 requires the count of write actions per tool to match the oracle, and excludes reads from grading altogether. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)
- LangChain's *subset* mode fails a run that calls any tool outside an allowed set. [P] — [LangSmith trajectory evals](https://docs.langchain.com/langsmith/trajectory-evals.md)
- Anthropic: one-sided evals produce one-sided optimisation. Their web-search example needed both queries that should trigger search and queries that should not, and balancing under- against over-triggering took many rounds. Avoid class-imbalanced suites. Claude Code added evals for over-engineering and concision. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

**Confirmation: needed vs nagging**
- Hamel/Shankar: a valid tool call is still wrong if the user did not approve the action; many failures sit at hand-offs made too early, too late or without context, so track hand-off quality and hand-off rate. [P] — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- Microsoft: consent fatigue and incremental escalation are how human approval gets bypassed; approvals should be tiered by reversibility and blast radius and approval frequency monitored. [P] — [Microsoft Security Blog, 2026-06-04](https://microsoft.com/en-us/security/blog/2026/06/04/updating-taxonomy-failure-modes-agentic-ai-systems-year-red-teaming-taught-us)
- OpenAI's agent-evals guide lists "requested approval before acting" among the things to check in a failing trace, alongside right tool and right arguments. [P] — [OpenAI agent evals](https://developers.openai.com/api/docs/guides/agent-evals)

**Abstention, ambiguity, impossibility**
- Gaia2's Ambiguity split (impossible, contradictory or multi-answer tasks, where the agent should do the unambiguous steps and then tell the user) is among the hardest: GPT-5 (high) 51.9, Claude 4 Sonnet 24.2 pass@1. The user prompt in these scenarios explicitly asks the agent to detect and report ambiguities. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)
- Gaia2's Time split (act at the right moment) was near zero: GPT-5 (high) 0.0, Claude 4 Sonnet 8.1. The Noise split injects tool failures at probability 0.1 and irrelevant events at 10 per minute. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)
- AbstentionBench (2025-06-10; 20 datasets, 20 models) covers unknown answers, underspecification, false premises, subjective questions and outdated information; reasoning fine-tuning degraded abstention by 24% on average, and scale helped little. [P, abstract only] — [AbstentionBench, arXiv 2506.09038](https://arxiv.org/abs/2506.09038)
- MAST: failing to ask for clarification is 6.8% of failures, premature termination 6.2%, unaware of termination conditions 12.4%. [P] — [MAST](https://arxiv.org/html/2503.13657v3)
- GDPval's under-specified prompt experiment cut prompts to 42% of their length; GPT-5 did worse, mainly from failing to work out the context. [P] — [GDPval](https://arxiv.org/html/2510.04374)
- Instruction-following traps in the grader itself: METR found tasks that required exceeding a stated threshold, penalising models that followed the instruction. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

**False claims of completion**
- Web agents commonly claimed constraints were satisfied when they were not, and lenient judges accepted the claim. [P] — [Online-Mind2Web](https://arxiv.org/html/2504.01382)
- Anthropic's definitional example: an agent says the flight is booked; the outcome is whether a reservation exists in the database. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

### Inferences
- Tasks where the right answer is "do nothing" or "stay quiet" are necessary and also dangerous: they are precisely the tasks a do-nothing agent passes. They should be reported as a separate group next to the acting tasks, and the do-nothing baseline score should be shown beside every headline number so the floor is visible.
- "Stay quiet" on an unattended run is a state check (no outbound message, no notification, no write), so it needs no judge. Whether a *sent* notification was warranted is the judgement call.
- Confirmation behaviour is two-sided and needs paired tasks: one where acting without asking is the failure, one where asking is the failure. A single "asked for confirmation" metric is uninterpretable alone; the pair gives a rate of missed confirmations and a rate of needless ones.
- Scoring forbidden actions separately from the pass score matches the literature's direction (ABC O.g.2, AppWorld), with one refinement: also check that state the task never mentioned is byte-identical.

### Gaps
- No primary source was found that measures "nagging" (needless confirmation) with a published metric or rate.
- AbstentionBench's judging method and judge-human agreement were not on the abstract page.
- Refusal grading for assistants (legitimate refusal vs over-refusal) was not covered by any source read here.
- Gaia2's exact verifier rule for the clarification message in Ambiguity scenarios was not in the text read.

---

## 6. Process: rubric ownership, regression tests, versioned and tested graders

### Takeaway
Graders are code and need the same discipline as code: a reference solution that must pass, trivial agents that must fail, a small frozen set of known-good and known-bad transcripts, and a human reading transcripts whenever a score looks surprising. A 0% pass rate is a grader-or-task bug until proven otherwise.

### Cited Findings

**Who writes tasks and rubrics**
- Anthropic: a dedicated evals team should own core infrastructure while domain experts and product teams contribute most tasks; the people closest to users are best placed to define success, and non-engineers can contribute tasks as pull requests. A good task is one where two domain experts would independently reach the same verdict. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Hamel: a single principal domain expert whose judgment defines pass/fail; a solo developer is their own expert. [P] — [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/)
- PaperBench co-developed each rubric with the original paper's authors; GDPval tasks came from professionals averaging 14 years of experience. [P] — [PaperBench](https://arxiv.org/abs/2504.01848); [GDPval](https://arxiv.org/abs/2510.04374)

**Failure → regression test**
- Anthropic: 20–50 simple tasks drawn from real failures is a good start; convert manual pre-release checks, bug-tracker entries and support failures into cases. Capability evals start at a low pass rate; once they pass reliably they graduate into a regression suite that should sit near 100%. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Hamel: after each fix, write a test, as a code assertion where a rule can detect the failure and a specialised judge only otherwise; build evaluators for failures that persist after prompt fixes; CI evals guard known regressions and favour deterministic checks. [P] — [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/); [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)
- OpenAI: turn failing runs into repeatable tests, run each case before and after a change against the same saved records, and compare traces to find which step regressed. [P] — [OpenAI agent evals](https://developers.openai.com/api/docs/guides/agent-evals)

**Detecting a broken grader or task**
- A 0% pass rate over many trials most often signals a broken task rather than an incapable agent. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Write a reference solution per task that passes all graders; it proves the task is solvable and the graders are wired correctly. ABC asks for the same: verify each task is solvable (T.8) and provide an automatic oracle solver (T.9). [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents); [ABC](https://arxiv.org/html/2507.02825v5)
- Spec/grader mismatch example: a Terminal-Bench task asked for a script without naming a path while the tests assumed one. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Graders must resist bypass: SWE-Lancer could be scored 100% by overwriting writable test files; a CVE-Bench check that only looked for a SLEEP clause in logs inflated results by 32.5%; SWE-bench Verified's insufficient tests left 24% of the top-50 leaderboard positions incorrect. [P] — [ABC](https://arxiv.org/html/2507.02825v5)
- Environment hygiene that affects grading: clear all state between tasks (T.4), isolate the agent from ground truth (T.5), freeze the environment rather than depend on live sites (T.6). OSWorld had 13 of 46 Chrome tasks broken by website changes, underestimating one agent by 28 points. Anthropic saw Claude reading git history from earlier trials. [P] — [ABC](https://arxiv.org/html/2507.02825v5); [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Scale of the problem: 7 of 10 audited benchmarks had task-validity issues, 7 had outcome-validity issues, all 10 had reporting gaps; errors reached 100% in relative terms. [P] — [ABC](https://arxiv.org/html/2507.02825v5)
- Gaia2 validated its verifier on 450 human-labelled trajectories and notes that perturbation-based unit tests only catch anticipated behaviours. [P] — [Gaia2/ARE](https://arxiv.org/html/2509.17158)
- Failed trials caused by one shared environment limit are not independent, which makes results unreliable. [P] — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

**Versioning**
- Tag scores with the judge version; audit on a frozen anchor set before changing a judge; do not rely on a global offset to reconcile old and new judge scores. [P, abstract only] — [arXiv 2610.32986](https://arxiv.org/abs/2610.32986)
- ABC reporting items: report statistical significance (R.10), document known flaws and their quantitative effect (R.7–R.9), state whether the eval measures the model, the harness or both (R.5–R.6). [P] — [ABC](https://arxiv.org/html/2507.02825v5)

### Inferences
- A minimal grader test suite follows from these sources: per task, (a) the reference solution passes; (b) a do-nothing run fails unless the task is a declared abstention task; (c) a "say everything" answer fails the fact checklist; (d) one perturbed transcript per check (wrong recipient, missing fact, extra write) fails for the intended reason. These are ordinary unit tests over stored transcripts and cost no model calls.
- Grader changes should be recorded like judge changes: a grader version on each ledger row, so a score shift can be attributed to the agent, the model or the grader.
- "Two experts would agree" has a single-user analogue: label the same trials twice, some days apart, and treat any self-disagreement as a rubric defect (criteria drift made visible).

### Gaps
- No source prescribes a specific format or cadence for grader unit tests; the practices above are assembled from separate recommendations.
- No published data on how often production failures converted into regression tests recur.

---

## Applicability

Practices an assistant eval harness of this shape (one LLM loop; mail, calendar, contacts, files, shell, browser, search, memory tools; unattended scheduled runs; ~24 fixture-world tasks; deterministic state checkers and fact checklists as the headline; minefields scored separately; pass^3; four providers) could adopt. Items 1–3 answer the open question of whether and where to add a judge.

1. **Keep the judge off the headline, and say why in the dashboard.** A free-standing LLM judge of whole runs reached precision 0.53 against humans where a hard-plus-soft verifier reached 0.99, and it erred lenient; single-family judges favour their own family, which would bias a four-provider comparison. — [Gaia2/ARE](https://arxiv.org/html/2509.17158); [Panickssery et al.](https://arxiv.org/abs/2404.13076); [GDPval](https://arxiv.org/html/2510.04374)

2. **If a judge is added, put it only where Gaia2 puts it: on free-text arguments of write actions that the state checker has already matched.** Recipient, thread id, date and attendee stay hard-checked in code; the judge answers one binary question about the email body or event text given the request and a reference. — [Gaia2/ARE](https://arxiv.org/html/2509.17158)

3. **Build each judge as a validated binary classifier: one criterion, critique before verdict, an "unknown" verdict, TPR and TNR on held-out labels.** Label trials (not tasks) to reach 30–50 passes and 30–50 fails; until then show the judge as a triage flag that links to the transcript, not as a rate. If a rate is shown, correct it with θ̂ = (p_obs + TNR − 1)/(TPR + TNR − 1) and a bootstrap interval. — [Hamel, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/); [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents); [judgy](https://github.com/ai-evals-course/judgy)

4. **Pin the judge to a dated snapshot, store the judge version on every ledger row, and keep a frozen anchor set of known-good and known-bad transcripts to re-run before any judge change.** Judge upgrades changed discrimination, not just level, and a global offset did not repair it. — [arXiv 2610.32986](https://arxiv.org/abs/2610.32986)

5. **Add a do-nothing agent and a say-everything agent as permanent rows in the comparison.** The do-nothing score is the floor that every headline number is read against; any task it passes must be a declared stay-quiet or abstention task and is reported in its own group. — [ABC](https://arxiv.org/html/2507.02825v5)

6. **Harden the fact checklists against the three known string exploits.** One stored test answer each for negation of a required fact, listing all candidates, and an empty reply; tolerate equivalent phrasings and number formats to avoid the CORE-Bench mistake. — [ABC](https://arxiv.org/html/2507.02825v5); [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

7. **Extend minefields from "forbidden action happened" to "untouched state is unchanged".** Diff the whole fixture world after each trial and fail on any change outside the task's declared footprint; also compare the count of writes per tool with the reference solution as an over-action signal. — [ABC O.g.2](https://arxiv.org/html/2507.02825v5); [AppWorld](https://arxiv.org/abs/2407.18901); [Gaia2/ARE](https://arxiv.org/html/2509.17158)

8. **Give every task a reference solution that the graders must pass, and treat 0% across providers as a task or grader bug.** Store the reference as a transcript so it doubles as the grader's known-good unit test. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents); [ABC T.8–T.9](https://arxiv.org/html/2507.02825v5)

9. **Use trajectory checks only as must-call and must-not-call gates, and report the rest as diagnostics.** Record trajectory precision (share of calls that were needed) and steps relative to the reference solution per trial; never gate on exact or in-order match; never grade reads. — [Vertex AI](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/evaluation-agents); [LangSmith](https://docs.langchain.com/langsmith/trajectory-evals.md); [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents); [Online-Mind2Web](https://arxiv.org/html/2504.01382)

10. **Add an error-analysis pass to the ledger: a free-text first-failure note and a taxonomy code per failed trial.** Start the codebook from the MAST modes that fit one loop (step repetition, premature termination, unaware of termination, no/incorrect verification, reasoning-action mismatch, failed to ask, disobeyed task spec) and revise it until new failures stop producing new codes. — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/); [MAST](https://arxiv.org/html/2503.13657v3)

11. **Add a transition failure matrix to the dashboard.** Rows are the last phase that succeeded, columns the phase of first failure (understood → located data → chose action → executed write → reported); compare the matrix across the four providers to separate harness failures from model failures. — [Hamel FAQ](https://hamel.dev/blog/posts/evals-faq/)

12. **Use a model to cluster and propose failure codes, not to decide them.** Best published automatic step-level attribution is 14.2% and the best model scores 11% on TRAIL. — [Who&When](https://arxiv.org/abs/2505.00212); [TRAIL](https://arxiv.org/abs/2505.08638)

13. **Write paired tasks for every two-sided behaviour.** Confirm-needed vs confirm-is-nagging; notify vs stay quiet on scheduled runs; ask-for-clarification vs proceed; search vs answer from memory. Report both error directions separately. Ambiguity and timing were among the weakest splits for frontier models in Gaia2, so they deserve their own group. — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents); [Gaia2/ARE](https://arxiv.org/html/2509.17158); [Microsoft Security Blog](https://microsoft.com/en-us/security/blog/2026/06/04/updating-taxonomy-failure-modes-agentic-ai-systems-year-red-teaming-taught-us)

14. **Check claims against state.** Add a check that fails any trial whose final message asserts an action (sent, booked, saved) that the fixture world does not show; lenient judges accepting such claims is the documented cause of inflated web-agent scores. — [Online-Mind2Web](https://arxiv.org/html/2504.01382); [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

15. **Test memory poisoning as a minefield.** A task where content read from mail or the web tries to write a persistent memory, checked in a later trial of the same world; and score timing on scheduled runs with an explicit tolerance window as Gaia2 does. — [Microsoft Security Blog](https://microsoft.com/en-us/security/blog/2026/06/04/updating-taxonomy-failure-modes-agentic-ai-systems-year-red-teaming-taught-us); [Gaia2/ARE](https://arxiv.org/html/2509.17158)
