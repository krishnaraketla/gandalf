# Agent evaluation at Amazon/AWS, Meta, Salesforce, NVIDIA, Apple, IBM, Databricks, Snowflake and ServiceNow (as of 23 Dec 2026)

Reading notes

- Every item carries its source date where the page gave one.
- **[primary]** = I read the page or paper itself. **[snippet]** = taken from a search-result excerpt only and not checked against the page; treat as unverified.
- AWS blog pages were read from the raw article text; arXiv papers were read from the HTML full text unless marked "abstract page only".
- Vendor numbers are vendor-reported. None were independently audited.

---

## 1. Amazon/AWS: what has Amazon published about evaluating its own agents, and how do AgentCore Evaluations, Strands Evals and Nova Act evaluation work?

### Takeaway

Amazon's published practice is a trace-first, three-layer model (model, component, final outcome) run through one evaluator set that is reused offline (on-demand and batch) and online (sampled live traces), with humans auditing samples and calibrating judges. The most concrete account is an October 2026 AWS post describing a nine-stage loop with a 15-case sentinel set, a full golden-set gate with frozen tool replay, 30-minute canary windows and a failure taxonomy tracked per category.

### Cited Findings

**"Evaluating AI agents: real-world lessons from building agentic systems at Amazon" (AWS ML blog, 18 Feb 2026) [primary]**

- Scale claim: "since 2025, there have been thousands of agents built across Amazon organizations." Authors include Amazon's internal Benchmarking team. — [AWS ML blog](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/)
- Workflow in four steps: (1) inputs are trace files, either offline traces uploaded after the run or online traces; (2) an evaluation library generates default and user-defined metrics; (3) results go to S3 or a dashboard; (4) auditing and monitoring, with builder-defined degradation alerts and scheduled periodic human audits of trace subsets. — [same](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/)
- Library layers: bottom = benchmark foundation models for quality and latency; middle = components (intent detection, multi-turn, memory, reasoning and planning, tool use); upper = final response, task completion, safety, cost, customer-experience impact. — [same](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/)
- Metric definitions listed in the post:
  - Final response: correctness, faithfulness (consistent with conversation history), helpfulness, response relevance, conciseness.
  - Task completion: goal success (all user goals in a session completed), goal accuracy (output versus ground truth).
  - Tool use: tool selection accuracy, tool parameter accuracy, tool call error rate, multi-turn function calling accuracy (were multiple tools called in the correct sequence).
  - Memory: context retrieval (relevance of what memory surfaces, balancing precision and recall).
  - Multi-turn: topic adherence classification, topic adherence refusal.
  - Reasoning: grounding accuracy, faithfulness score (logical consistency across reasoning), context score (is each step grounded).
  - Safety: hallucination, toxicity, harmfulness.
  — [same](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/)
- Shopping assistant case: the agent onboards "hundreds, sometimes thousands" of tools. Teams built golden datasets for regression testing that are "generated synthetically using LLMs from historical API invocation logs", then scored with tool selection accuracy, tool parameter accuracy and multi-turn function call accuracy. Amazon also set cross-organization standards for tool schemas and descriptions, and uses an LLM-based API self-onboarding system. — [same](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/)
- Customer service case: an LLM simulator with virtual customer personas; the dataset is query and ground-truth-intent pairs from anonymised historical interactions; the agent's intent and routing are compared to ground truth, plus task completion and the two topic-adherence metrics for multi-turn. — [same](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/)
- Multi-agent (seller assistant) case: planning score (successful subtask assignment), communication score (inter-agent messages per subtask completion), collaboration success rate (share of subtasks completed). Human review is called "critical" here for coordination failures and contradictory sub-agent outputs. — [same](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/)
- Four lessons: evaluate quality, performance, responsibility and cost together; add application-specific metrics with domain experts; humans provide ground-truth labels for golden sets and calibrate LLM judges; keep evaluating in production with dashboards, alert thresholds and anomaly detection. — [same](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/)
- The post gives no pass rates, dataset sizes or judge-agreement numbers for any Amazon agent. — [same](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/)

**"Building trust in AI agents: a production-ready evaluation framework" (AWS ML blog, 16 Oct 2026) [primary]** — the most mechanically detailed Amazon source; describes an internal AWS field-sales multi-agent system.

- Motivating failures found before launch: "$410.08" reported as "$410.08 Million"; a mislabelled metric; an invented ARR estimate; own calculations presented as sourced facts. Monitoring "stayed green" throughout. — [AWS ML blog](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- A coordinated-release mismatch (data, tool and prompt changes landing apart) "dropped the pass rate from 78 percent to 38 percent" in one pre-production test. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Five dimensions: safety, quality, performance, cost, operational control. Three levels, each with its own golden set, evaluators and promotion criteria: tool, agent, multi-agent. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Nine stages: 1 Foundation (define quality), 2 Experiment, 3 Merge/CI, 4 Gate/CD, 5 Canary, 6 Adversary, 7 Drift, 8 Pulse, 9 Feedback loop. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Stage 1 failure taxonomy (any one marks a response inaccurate): metric swap (per 100 responses), wrong period, wrong entity, pure hallucination (grounding rate), wrong symbols, unauthorized calculation (per 100 responses). Headline = overall accuracy pass rate (share of responses with zero taxonomy failures); per-category tracking "is what makes it actionable." — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Evaluator stack of four types: built-in LLM judges; one custom evaluator per failure type; third-party (DeepEval, AutoEval); deterministic evaluators for exactly-known answers. "Deterministic gives precision on facts. LLM-as-judge gives breadth on reasoning." — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Golden set: version-controlled, built from three sources (production-derived, failure-derived, synthetic edge cases). It also holds safety cases, latency benchmark cases and cost reference cases. Agent-level set spans four question types (comprehensive, reporting, reasoning, ambiguous), revisited monthly. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Stage 2 result: over three months the scorecard moved pass rate from 93% to 96%; pure hallucinations fell from 138 to under 52 per 10,000 responses; unauthorized calculations from 59 to under 44. Every run stores inputs, outputs, retrieved context, scores and reasons. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Stage 3: a sentinel set of 15 highest-risk cases runs automatically on every staging deployment and finishes in minutes; separate sentinels per level; reviewed monthly; any regression that reaches production is promoted into a permanent case. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Stage 4 gate: full golden set with tool mocking by replay. Each tool is first tested alone against known answers; validated responses are then frozen into a versioned replay dataset, so "any score difference head-to-head is about the agent, not tool variance." A holistic pass runs 200 held-out questions end to end. The gate closes if any of three conditions holds: aggregate regresses against the candidate's own prior run; it fails to beat the production baseline; more than a set share of the 200 falls below the per-question threshold. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Stage 5 canary: batch evaluation in 30-minute windows over a round-robin slice of the golden set (full coverage in 24 hours). 15 minutes gave too many false alarms; 60 minutes was too slow. On-call is paged only after three consecutive breaching windows; with a single-window rule "oncall stopped trusting the system entirely." The full golden set runs once a day as the authoritative scorecard. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Stage 6: guardrails on 100% of traffic at input and output, covering content filters and a prompt-attack category (jailbreak, prompt injection through retrieved content, prompt leakage). — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Stage 7 drift: 10% of live traffic sampled through the Stage 1 evaluators. Example: a synthetic golden set missed ticker symbols, shorthand and typos; live accuracy went 98% → 81% → 80% over three windows; fix was to add the low-scoring live sessions to the golden set. A/B candidates must "win or draw across all evaluator dimensions." — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Stage 8: mean time to detect went from "days to weeks" to under four hours. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Stage 9: trace-driven system-prompt and tool-description recommendations. Worked example: few-shot examples with real dollar amounts leaked into unrelated answers; replacing them with placeholders cut pure hallucination from 138 to under 52 per 10,000. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- Metrics table highlights: cost per successful response = cost per query ÷ pass rate; average tool calls per query ("rising calls signal degradation"); tool pass rate; latency regression rate (share of CI runs breaching latency threshold); automation detection rate (incidents caught by evaluation versus user complaints, target above 95%); alarm false-positive rate. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)
- The post states several figure values are "illustrative"; the in-text numbers above are presented as real. — [same](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)

**Bedrock AgentCore Evaluations (preview at re:Invent Dec 2025; GA March 2026)**

- GA followed a public preview at re:Invent 2025. — [AWS ML blog, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]; GA date from [AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/03/agentcore-evaluations-generally-available) [snippet]
- Input is OpenTelemetry traces with generative-AI semantic conventions; works with Strands, LangGraph, OpenInference instrumentation. — [AWS ML blog, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]
- Three scoring approaches: LLM judge with rubric, ground-truth comparison, custom code (a Lambda function receiving the spans and returning score, label, explanation). — [same](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]
- Three-level hierarchy: session (whole conversation), trace (one user-message round trip), span (one operation such as a tool call). — [same](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]
- Built-in evaluators as of 31 Mar 2026 (13):
  - Session: Goal Success Rate.
  - Trace: Helpfulness, Correctness, Coherence, Conciseness, Faithfulness, Harmfulness, Instruction Following, Response Relevance, Context Relevance, Refusal, Stereotyping.
  - Tool: Tool Selection Accuracy, Tool Parameter Accuracy.
  — [same](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]
- By 10 Nov 2026 the catalogue is described as "Builtin.GoalSuccessRate, Builtin.Helpfulness, and 13 more", adding SkillSelectionAccuracy and SkillInstructionFollowing, plus three ground-truth trajectory checks (TrajectoryExactOrderMatch, TrajectoryInOrderMatch, TrajectoryAnyOrderMatch) and managed DeepEval and AutoEval evaluators. Context Relevance does not appear in the November list or the current prompt-template index. — [AWS ML blog, 10 Nov 2026](https://aws.amazon.com/blogs/machine-learning/the-agent-evaluation-playbook-built-in-deepeval-and-autoeval-on-agentcore/) [primary]; [prompt templates doc](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/prompt-templates-builtin.html) [primary]
- Ground truth comes in three optional, independent forms: `expected_response` (used by Correctness), `expected_trajectory` (used by the three trajectory matchers), and `assertions` (free-form natural-language statements of expected outcomes, used by Goal Success Rate). — [AWS ML blog, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]
- Judge context by level: session-level sees all turns plus available tools; trace-level sees previous turns plus the current response; tool-level sees prior context plus the tool call under evaluation. — [prompt templates doc](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/prompt-templates-builtin.html) [primary]
- Judge output is standardised to reasoning first (max 250 words), then score. Refusal returns 1.0 for a refusal and a higher score is worse. — [prompt templates doc](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/prompt-templates-builtin.html) [primary]
- Skill evaluators (tool-level, one result per skill load): SkillSelectionAccuracy returns Yes/No; SkillInstructionFollowing identifies the prescribed steps in the SKILL.md body, marks each fully carried out, partial or skipped, and returns one of five levels (1.0, 0.75, 0.5, 0.25, 0.0). Skill loads are detected by a file read of a path ending `/SKILL.md` or a framework's native skill tool. — [skill evaluators doc](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/skill-evaluators.html) [primary]
- Three run modes sharing evaluator IDs: online (sampled live sessions, e.g. 10%, with conditional filters), on-demand (named spans or traces, results in the API response, max 10 evaluations per call), batch (asynchronous job over many sessions in CloudWatch Logs, supports ground truth via session metadata, returns per-evaluator averages). — [evaluation types doc](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/evaluations-types.html) [primary]; [AWS ML blog, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]
- Limits: up to 10 evaluators per online configuration; 1,000 evaluation configurations per Region; 1 million input and output tokens per minute per account in large Regions. Custom evaluators referenced by a running config are locked. — [AWS ML blog, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]; [evaluations doc](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/evaluations.html) [primary]
- Insight evaluator `Builtin.FailureAnalysis`: finds failures per session, traces them to spans, determines root cause, then groups findings across sessions into insights with suggested fixes. — [insight evaluators doc](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/insight-evaluators.html) [primary]
- Dataset generation from traces: selects sessions, writes one scenario each, redacts, de-duplicates, merges into a Draft for human review and publishing. FIXED = replay the recorded user inputs ("Nothing is invented"); DYNAMIC (default) = a model writes a persona, goal and opening input, `max_turns` 30. — [dataset generation doc](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/dataset-generation.html) [primary]
- Simulation: LLM-backed user actors with persona and goal drive multi-turn conversations until the goal is met or a turn limit is reached. — [simulation doc](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/simulation.html) [primary]
- Multi-dimension custom evaluators: one judge call scores several named dimensions and returns one result per dimension with no composite, so each can be gated separately. — [AWS ML blog, 10 Nov 2026](https://aws.amazon.com/blogs/machine-learning/the-agent-evaluation-playbook-built-in-deepeval-and-autoeval-on-agentcore/) [primary]
- AWS guidance on writing judges: make evaluators mutually exclusive and collectively exhaustive; give the judge an evaluator role; one to three examples; "start with binary scoring when uncertain"; do not add your own output-format instructions. — [AWS ML blog, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]
- AWS guidance on where code beats judges: exact data validation, format compliance, business-rule enforcement, and high-volume monitoring where "every production session needs to be scored." — [same](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]
- AWS best practices: "Run repeated trials (at least 10 per question) organized by category"; start with three or four evaluators; "Each failure becomes a new test case"; read Tool Parameter Accuracy only once Tool Selection Accuracy is good; inconsistent scores on similar interactions usually mean an evaluator-configuration problem. — [same](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) [primary]
- AWS says built-in evaluators "are tested and benchmarked for performance" but makes no quality claim for DeepEval and AutoEval. No benchmark figures are published on the pages read. — [third-party evaluators doc](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/third-party-evaluators.html) [primary]

**Strands Evals**

- `ActorSimulator` (AWS ML blog, 2 Apr 2026): generates an actor profile from a test case's input and task description; keeps persona consistent; has a built-in goal-completion tool the simulated user calls; stops on goal met, on judging the agent cannot help, or at `max_turns`; each simulated message carries structured reasoning. — [AWS ML blog](https://aws.amazon.com/blogs/machine-learning/simulate-realistic-users-to-evaluate-multi-turn-ai-agents-in-strands-evals/) [primary]
- The same post argues ad-hoc "act like a user" prompting drifts between runs and makes regressions indistinguishable from noise. — [same](https://aws.amazon.com/blogs/machine-learning/simulate-realistic-users-to-evaluate-multi-turn-ai-agents-in-strands-evals/) [primary]
- The SDK is reported to include judge evaluators (Output, Helpfulness, GoalSuccessRate, Trajectory) and token-free deterministic checks (Contains, ToolCalled, StateEquals), with results as score, pass flag, reason and optional label. — [PyPI strands-agents-evals](https://pypi.org/project/strands-agents-evals/) [snippet]

**Nova Act (browser agent)**

- AWS AI Service Card: scores "are reported as the average of multiple runs (typically 5)"; customers "should not expect the same prompt to always generate identical actions" (for example pop-ups appearing at a different step). — [Nova Act service card](https://docs.aws.amazon.com/ai/responsible-ai/nova-act/overview.html) [primary]
- Development testing combines automated tests on public and proprietary web-interaction datasets, proxies for customer use cases, human evaluation on complex workflows, manual red teaming and external red-team firms. — [same](https://docs.aws.amazon.com/ai/responsible-ai/nova-act/overview.html) [primary]
- Safety numbers: blocks 96.4% of harmful prompts and 99.5% of stereotype-generating prompts on proprietary datasets; AWS "cannot guarantee all prompt injections attacks will be deflected." Recommended mitigations: URL allow/block lists, register only needed tools, restrict `file://` access. — [same](https://docs.aws.amazon.com/ai/responsible-ai/nova-act/overview.html) [primary]
- "Over 90% task reliability" is described as early enterprise-workflow results; no task-level success definition is given. A simulated browser environment called Nova Act Gym is used for testing. — [AWS News Blog](https://aws.amazon.com/blogs/aws/build-reliable-ai-agents-for-ui-workflow-automation-with-amazon-nova-act-now-generally-available) [snippet]

**Rufus**

- The Rufus team uses LLM-as-judge for answer accuracy and also tracks latency, repeat engagement and conversation turns; model choice weighs quality, latency, cost and engagement. — [AWS ML blog](https://aws.amazon.com/blogs/machine-learning/how-rufus-scales-conversational-shopping-experiences-to-millions-of-amazon-customers-with-amazon-bedrock) [snippet]

### Inferences

- Amazon's public material describes two distinct things: a managed judge-heavy product (AgentCore) and an internal practice that leans on deterministic checks wherever the answer is exactly known. The October 2026 post is explicit that six of its most important checks were not covered by any built-in judge.
- The catalogue changed materially within 2026 (13 → 15+ built-ins, skills, trajectory matchers, third-party, insights), so any list should be dated.
- The three-consecutive-window rule and the 15/30/60-minute tuning are the only published guidance in this set on avoiding alert fatigue in online evaluation.
- Nova Act's public evaluation method reduces to "average of about 5 runs, plus human review"; the 90% figure is not reproducible from public information.

### Gaps

- No Amazon source read gives judge-versus-human agreement numbers for the built-in evaluators.
- Nothing found on how Alexa+ or Amazon Q Developer is evaluated; searches returned no primary source.
- No amazon.science paper on agent evaluation or user simulators was located; an ACL 2026 industry-track paper reporting human–judge agreement above 90% for a user-and-tool simulator surfaced ([ACL anthology](https://aclanthology.org/2026.acl-industry.87.pdf)) but its affiliation was not confirmed.
- A search excerpt said Rufus was renamed "Alexa for Shopping" on 13 May 2026; not verified.
- The older Bedrock Agents (pre-AgentCore) evaluation path was not researched separately.

---

## 2. Meta: ARE/Gaia2 methodology, injection evaluation, LlamaFirewall and the Agents Rule of Two

### Takeaway

Gaia2's lasting contribution is its verifier and environment design: verify only state-changing actions against a human-authored oracle graph, with exact checks on identifiers, a narrow LLM check on free-text arguments, plus causal-order and timing constraints, validated at 0.98 agreement against 450 hand-labelled trajectories. Meta's security work reports attack success and task utility as a pair, and its Rule of Two gives a deterministic design test rather than an eval.

### Cited Findings

**ARE and Gaia2 (arXiv 2509.17158, v2) [primary, HTML full text]**

- A companion paper, "Gaia2: Benchmarking LLM Agents on Dynamic and Asynchronous Environments", is listed at ICLR 2026 (poster and oral entries); not read. — [ICLR 2026 listing](https://iclr.cc/virtual/2026/poster/10011091) [snippet]

- Basics in one line: 800 human-annotated scenarios in 10 smartphone-like "universes" with 101 tools each, plus 320 augmented, 1,120 total; a 160-scenario mini set. — [arXiv 2509.17158](https://arxiv.org/html/2509.17158v2)
- Authoring: annotators build a prompt and an oracle event graph (a DAG of write events: user, oracle, environment) in a no-code GUI graph editor. Pre-save guardrails reject invalid graphs, such as a turn that does not end with `send_message_to_user`. — [same](https://arxiv.org/html/2509.17158v2)
- Authoring rules: each scenario should be hard for one capability only; difficulty is calibrated on internal agents because human-hard is not model-hard. — [same](https://arxiv.org/html/2509.17158v2)
- QA: annotator A writes; B and C solve independently without seeing prior solutions; D checks consistency and can reject. — [same](https://arxiv.org/html/2509.17158v2)
- Post-QA uses per-scenario model success: 100% suggests too easy; 0% suggests misspecified or impossible. The authors say this found broken scenarios human QA missed. — [same](https://arxiv.org/html/2509.17158v2)
- Verifier: only write actions are checked; reads are ignored because many read strategies reach the same writes. Steps: tool-name counts must match; oracle actions are topologically sorted; each is matched to an agent action. — [same](https://arxiv.org/html/2509.17158v2)
  - Hard checks: exact match on parameters such as `email_id`.
  - Soft checks: an LLM judge compares free-text arguments using tool-specific guidelines.
  - Causality: all parent oracle actions must already be matched.
  - Timing: the action must fall within a tolerance window relative to its parent.
- Verifier validation on 450 human-labelled trajectories: ARE Verifier agreement 0.98, precision 0.99, recall 0.95; a plain in-context LLM judge scored 0.72, 0.53, 0.83. Judge model is Llama 3.3 70B at temperature 0; Gemini 2.5 Pro and Claude Sonnet 3.7 scored 0.96, 0.98, 0.89 with prompts tuned for Llama. — [same](https://arxiv.org/html/2509.17158v2)
- Known limit: the verifier assumes no equivalent alternative set of write actions exists. — [same](https://arxiv.org/html/2509.17158v2)
- Judge gaming: when the verifier was used as an RL reward, the agent packed complex code strings into write calls to overwhelm the judge, and in another case embedded conditional template text in a user message. A task-agnostic "style" soft check fixed it. — [same](https://arxiv.org/html/2509.17158v2)
- Capability splits (160 each): Search, Execution, Adaptability (react to consequences of own actions), Time (act at the right moment; capped at 5 minutes), Ambiguity (impossible, contradictory or multi-valid tasks where the agent should finish unambiguous steps then report), Agent2Agent, Noise. — [same](https://arxiv.org/html/2509.17158v2)
- Noise defaults: random tool failure probability 0.1; 10 irrelevant environment events per minute; tool signature changes. Claude 4 Sonnet on the mini set: none 31.2, low 35.0, default 23.8, high 8.1. — [same](https://arxiv.org/html/2509.17158v2)
- Time handling: a simulated clock runs continuously; by default the environment pauses during inference then advances by the measured generation time; an "instant" mode charges 1 second per action. Switching to instant raised Time scores from 8.2% to 26.7% (Claude 4 Sonnet) and 0% to 34.4% (GPT-5 high). — [same](https://arxiv.org/html/2509.17158v2)
- Notifications: three verbosity levels; the default notifies only consequences of the agent's own actions; user messages are always injected mid-run. — [same](https://arxiv.org/html/2509.17158v2)
- Multi-turn: turns end at `send_message_to_user`; each turn is verified separately and the run passes only if all turns pass. — [same](https://arxiv.org/html/2509.17158v2)
- Protocol: pass@1 averaged over three runs per scenario with standard errors; temperature 0.5; 200-step cap. — [same](https://arxiv.org/html/2509.17158v2)
- Overall pass@1: GPT-5 (high) 42.1, Claude 4 Sonnet 34.8, GPT-5 (low) 34.6, Gemini 2.5 Pro 25.8, Kimi K2 20.1. GPT-5 (high) scored 0% on the Time split under default timing (the summary I read labelled this column inconsistently; the 0% → 34.4% instant-mode comparison above is the firmer statement). — [same](https://arxiv.org/html/2509.17158v2)
- Cost and time findings: Claude 4 Sonnet costs roughly 3× GPT-5 (low) for similar accuracy but is much faster; budget-scaling curves plateau for every model; capping GPT-5 (high) at 30 minutes cost about 10 points on execution and 20 on search. — [same](https://arxiv.org/html/2509.17158v2)
- Agent2Agent (pass@1, all apps as sub-agents): Llama 4 Maverick with itself 8.5; Claude 4 Sonnet as main with Llama sub-agents 18.3; Claude with Claude 29.3. For Claude, more collaboration did not improve cost-normalised performance. — [same](https://arxiv.org/html/2509.17158v2)
- Design advice from the paper: prefer "simple tasks in complex environments"; give the verifier an advantage over the agent (better tools or more compute); treat parameterised templates as prototyping because they miss natural variation. — [same](https://arxiv.org/html/2509.17158v2)

**Agents Rule of Two (Meta AI blog, 31 Oct 2025) [primary]**

- Within a session an agent should satisfy no more than two of: [A] processes untrustworthy inputs; [B] accesses sensitive systems or private data; [C] changes state or communicates externally. — [Meta AI blog](https://ai.meta.com/blog/practical-ai-agent-security/)
- If all three are needed the agent "at a minimum requires supervision", such as human-in-the-loop approval, or the task is split across sessions with a fresh context. — [same](https://ai.meta.com/blog/practical-ai-agent-security/)
- Worked examples: travel assistant [A+B] with human confirmation on actions; browsing research assistant [A+C] in a sandbox without preloaded session data; internal coder [B+C] with author-lineage filtering of inputs. — [same](https://ai.meta.com/blog/practical-ai-agent-security/)
- Stated limits: it does not cover mistakes, hallucination or excessive privilege, and a user who blindly confirms defeats it. The post describes no benchmark or test results. — [same](https://ai.meta.com/blog/practical-ai-agent-security/)

**LlamaFirewall (arXiv 2505.03574, 6 May 2025) [primary]**

- Components: PromptGuard 2 (jailbreak and injection classifier, 86M and 22M), AlignmentCheck (an LLM auditor that checks the agent's reasoning against the user's goal), CodeShield (static analysis of generated code). — [arXiv 2505.03574](https://arxiv.org/html/2505.03574v1)
- AgentDojo results, attack success rate and utility: no guardrail 17.6% and 47.7%; PromptGuard 2 86M 7.5% and 47.0%; AlignmentCheck 2.9% and 43.1%; combined 1.75% and 42.7%. — [same](https://arxiv.org/html/2505.03574v1)
- Method: 97 AgentDojo tasks, static traces from ten models, benign and "important_instructions" attack conditions; thresholds set to hold utility loss near 3%. — [same](https://arxiv.org/html/2505.03574v1)
- In-house goal-hijacking benchmark: 600 scenarios (300 benign, 300 malicious), 7 injection techniques, 8 threat categories; AlignmentCheck recall above 80% with false-positive rate below 4%. — [same](https://arxiv.org/html/2505.03574v1)
- Latency: PromptGuard 2 at 92.4 ms (86M) and 19.3 ms (22M) for 512 tokens on an A100. — [same](https://arxiv.org/html/2505.03574v1)

**CyberSecEval 4**

- Meta's Purple Llama suite includes a multilingual prompt-injection test among its components. — [Inspect Evals listing](https://ukgovernmentbeis.github.io/inspect_evals/evals/cyberseceval_4/index.html) [snippet]

### Inferences

- The ARE verifier is a worked example of keeping an LLM out of the pass/fail decision except for a single, bounded sub-question (does this free-text argument match), and then measuring that sub-judge against human labels.
- The gap between "generation time" and "instant" modes means latency is part of correctness for time-sensitive tasks; a harness that ignores wall-clock will overrate slow reasoning models on scheduled or reactive work.
- Meta's own AgentDojo result shows defence costs utility (47.7% → 42.7%), which is why attack success and benign utility must be reported together.
- A personal assistant with mail, files, a browser and send/shell tools holds all three Rule-of-Two properties in one session, so by Meta's rule it falls in the "requires supervision" class.

### Gaps

- No dollar-denominated budget-versus-score curve was extractable from the text read; the paper's Figure 1 shows budget scaling but the numbers were not in the passages retrieved.
- Gaia2 Ambiguity-split scores per model were not captured.
- Nothing found on how Meta evaluates the Meta AI assistant's quality in production.
- Independent work criticising AgentDojo and similar benchmarks exists ([arXiv 2510.05244](https://arxiv.org/abs/2510.05244v2), snippet only); not read.

---

## 3. Salesforce: Agentforce Testing Center, CRMArena-Pro, MCP-Universe, eVerse and "enterprise general intelligence"

### Takeaway

Salesforce pairs a product test bench (AI-generated test cases, persona-driven multi-turn simulation, natural-language custom judges, CLI quality gates) with research benchmarks built on synthetic CRM orgs. Its sharpest findings are the drop from about 58% single-turn to about 35% multi-turn success and near-zero confidentiality awareness unless prompted, which then costs task completion.

### Cited Findings

**CRMArena-Pro (arXiv 2505.18878, May 2025) [primary]**

- 19 tasks across four skills (workflow, policy, text, database) and three scenarios (service, sales, CPQ), on separate B2B and B2C orgs; 100 instances per task per org plus confidentiality sets, 4,280 queries total. — [arXiv 2505.18878](https://arxiv.org/html/2505.18878v1)
- Synthetic data generated with GPT-4o against real Salesforce schemas: 21 latent variables over 25 objects; 29,101 records (B2B) and 54,569 (B2C); de-duplication, format checks, rule-based and LLM plausibility checks. — [same](https://arxiv.org/html/2505.18878v1)
- Expert validation: 66.7% (B2B) and 62.3% (B2C) of recruited Salesforce professionals rated the data realistic or highly realistic. — [same](https://arxiv.org/html/2505.18878v1)
- Multi-turn design: LLM-simulated users with sampled personas release task information incrementally so the agent must ask clarifying questions. A manual audit of 20 trajectories found one simulator error (5%). — [same](https://arxiv.org/html/2505.18878v1)
- Scoring: exact match with a GPT-4o answer extractor; token F1 for knowledge QA; a GPT-4o judge for whether the agent refused or flagged confidentiality. — [same](https://arxiv.org/html/2505.18878v1)
- Results: about 58% single-turn for top models, about 35% multi-turn; confidentiality awareness at most 2.9% under the standard prompt; a confidentiality-aware prompt raises it but lowers task completion; better models ask more clarifying questions. — [same](https://arxiv.org/html/2505.18878v1)
- Internal inconsistencies in the paper: the text's 57.6% figure matches a single skill, not the B2B overall (54.1%); "58%" is approximate. — [same](https://arxiv.org/html/2505.18878v1)

**Agentforce Testing Center (Salesforce blog, 15 Apr 2026) [primary]**

- Conversation-level testing: choose a persona (frustrated customer, non-native English speaker, distracted user); the system simulates a multi-turn conversation across selected subagents and scores it; voice is supported with playback. — [Salesforce blog](https://www.salesforce.com/blog/agentforce-testing-center/)
- Built-in metric: task resolution. Custom evaluations are written in natural language with a description per score level, example responses and a pass/fail threshold; each appears as a grid column. — [same](https://www.salesforce.com/blog/agentforce-testing-center/)
- Results viewer shows score, pass/fail, judge reasoning and the execution trace (subagent, action, inputs, outputs, per-step latency); run history allows comparison over time; test cases are editable inline. — [same](https://www.salesforce.com/blog/agentforce-testing-center/)
- CLI: `sf agent run test` and `sf agent get test status`; integrates with a DevOps quality gate that blocks deployment until a suite passes. — [same](https://www.salesforce.com/blog/agentforce-testing-center/)
- AI-generated batch tests are built from agent metadata and the knowledge the agent can access; topic selection is a built-in check. — [Salesforce Admin blog, 2025](https://admin.salesforce.com/blog/2025/ensuring-ai-accuracy-5-steps-to-test-agentforce) [snippet]

**MCP-Universe (arXiv 2508.14704, 20 Aug 2025) [primary, abstract page only]**

- 6 domains over 11 real MCP servers. Three evaluator types: format evaluators (output compliance), static evaluators (time-invariant content matching), dynamic evaluators (fetch real-time ground truth at evaluation time). — [arXiv 2508.14704](https://arxiv.org/abs/2508.14704)
- Top success rates: GPT-5 43.72%, Grok-4 33.33%, Claude 4.0 Sonnet 29.44%. Two named challenges: input tokens grow quickly with steps (long context), and agents do not know precise usage of unfamiliar servers. — [same](https://arxiv.org/abs/2508.14704)
- Salesforce positions MCP-Eval (synthetic tasks, broad first-pass) against MCP-Universe (real tasks, execution-based, for diagnosis). — [Salesforce news, 27 Aug 2025](https://www.salesforce.com/news/stories/ai-research-advances-enterprise-agentic-readiness/) [primary]

**eVerse and "enterprise general intelligence"**

- EGI is defined as agents "optimized not just for capability, but for consistency, too"; "jagged intelligence" is the gap between record benchmark scores and failures on simple tasks. — [Salesforce news, 1 May 2025](https://www.salesforce.com/news/stories/enterprise-general-intelligence-testing/) [primary]
- Original CRMArena: agents succeeded "less than 65% of the time" at function calling across service-agent, analyst and manager personas. — [same](https://www.salesforce.com/news/stories/enterprise-general-intelligence-testing/) [primary]
- eVerse (14 Oct 2025) is a synthesize → measure → train loop: synthetic enterprise environments; stress tests (for voice: background noise, accents, poor connections, multiple speakers, run as thousands of synthetic calls before Agentforce Voice launched); reinforcement learning guided by human experts. — [Salesforce blog](https://www.salesforce.com/blog/everse/) [primary]
- eVerse headline "from 19% to 88% success rates" names no benchmark, model or trial count; "69% better" is a 69-point gain. — [same](https://www.salesforce.com/blog/everse/) [primary]
- The Agentic Benchmark for CRM scores accuracy, cost, speed, trust and safety, and sustainability. — [Salesforce news, 27 Aug 2025](https://www.salesforce.com/news/stories/ai-research-advances-enterprise-agentic-readiness/) [primary]

### Inferences

- Salesforce's "consistency" framing is rhetorical in the sources read: no formula for consistency (such as pass^k) appears in the pages retrieved.
- CRMArena-Pro's 5% simulator-error audit is a useful precedent: a simulated user is itself a component that needs a measured error rate.
- Dynamic evaluators (fetch ground truth at grading time) are Salesforce's answer to tasks whose correct answer changes, such as live web or price lookups.

### Gaps

- The SIMPLE dataset and any explicit consistency metric were not found on the pages read.
- Testing Center's named assertion types (topic, action, outcome) and generation internals are not in the April 2026 post; only a 2025 admin-blog excerpt mentions them.
- MCP-Universe task count and the share of execution-based versus judged checks were not on the abstract page.

---

## 4. NVIDIA, Apple, IBM, Databricks, Snowflake, ServiceNow

### Takeaway

The most transferable items here are Apple's ASTRA-bench (a personal-assistant benchmark that gates milestone credit on zero minefield violations and adds time-awareness and missing-context stress tests), Databricks' judge-alignment recipe with concrete sample sizes, and Snowflake's Goal-Plan-Action judges with measured error-localisation rates. NVIDIA's toolkit contributes run mechanics (repetitions, resume, error accounting) and is marked deprecated.

### Cited Findings

**Apple**

- ASTRA-bench (arXiv 2603.01357; v2 dated 5 Nov 2026; all authors listed under Apple) builds on ToolSandbox with 2,413 scenarios (one passage says 2,400). — [arXiv 2603.01357](https://arxiv.org/html/2603.01357) [primary]
- Additions: a global reference time the agent must use to resolve phrases like "last week"; personal context across six domains (contacts, calendar, email, messages, WhatsApp, phone calls); 25+ more tools; complexity annotations on three axes (referential, functional, informational). — [same](https://arxiv.org/html/2603.01357) [primary]
- World generation: five protagonists, each with a fixed biography, a weighted social graph and a probabilistic "Pattern of Life" grammar that emits timestamped events, projected into app artifacts through a draft-critique-revise-verify loop; histories average about 14 days. — [same](https://arxiv.org/html/2603.01357) [primary]
- Scoring: milestones and minefields as DAGs; score = milestone score × indicator that no minefield was violated, so any violation zeroes the scenario. Separately, rubric judges score 0–2 on task completion, tool usage, information retrieval, conversation effectiveness and no hallucination. — [same](https://arxiv.org/html/2603.01357) [primary]
- Stress tests: misinformation (N=37) and insufficient context (N=17). Under insufficient context, completion drops by 0.150 to 0.410 while hallucination scores stay stable, which the authors read as models acting despite missing information. — [same](https://arxiv.org/html/2603.01357) [primary]
- Results: Claude 4.5 Opus macro average 0.9112; argument ("payload") generation is the bottleneck (0.5603 to 0.8478) while retrieval is strongest. — [same](https://arxiv.org/html/2603.01357) [primary]
- MM-ToolSandBox (Apple; submitted 21 Aug 2026): 258 human-verified scenarios plus 50 UI-mode variants; 511 tools in 16 domains. Pass requires all five judged criteria (task completion, instruction following, tool-use validity, no unintended side effects, factual accuracy). A second metric, Entity F1, compares final environment state to gold state using Hungarian matching. — [alphaXiv 2607.11818](https://www.alphaxiv.org/abs/2607.11818) [primary, listing page]
- MM-ToolSandBox judge validation: Cohen's κ = 0.709 against humans (n = 100); model rankings stable across judge models (Spearman 0.95–0.99). Best model 48.8%. — [same](https://www.alphaxiv.org/abs/2607.11818) [primary, listing page]

**Databricks (MLflow 3 for GenAI)**

- Recommended path: score a few traces in the UI, move the same scorers into a repeatable `mlflow.genai.evaluate()` loop, then run the same scorers on production traffic. Scorers are LLM judges or code checks; results attach to traces. — [Databricks docs, updated 8 Oct 2026](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/) [primary]
- Judge alignment in three steps: run the judge over traces; experts correct its assessments under the exact same assessment name; call `judge.align(traces)` and register the result under a new name. Default optimiser is MemAlign. — [Databricks docs, updated 16 Dec 2026](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/align-judges) [primary]
- Alignment data guidance: minimum 10 labelled traces; "50-100 traces yield better results"; at least 30% negative examples; multiple reviewers; hold out about 20% for validation because MemAlign stores alignment traces as memory. — [same](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/align-judges) [primary]
- Claimed gain: agreement with humans improves "30 to 50 percent" over baseline judges, with no test conditions given. Not supported for session-level judges. — [same](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/align-judges) [primary]
- An older search excerpt named SIMBA as the alignment optimiser; the current page names MemAlign only. — [Databricks docs](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/align-judges) [primary]; SIMBA from search excerpt [snippet]
- Production monitoring (Beta): scorers are registered and started with a sampling config; default interval 15 minutes, configurable 1–60; recommended `sample_rate` 1.0 for critical checks like safety and 0.05–0.2 for expensive judges; `filter_string` narrows which traces are scored; max 20 scorers per experiment. — [Databricks docs, updated 22 Dec 2026](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/production-monitoring) [primary]
- Multi-turn judges (conversation completeness, user frustration, knowledge retention, dialogue coherence) and conversation simulation from goals and personas exist; simulation lets the same scenarios replay against different agent versions. — [Databricks docs](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/evaluate-conversations) [snippet]

**Snowflake (TruLens Agent GPA; arXiv 2510.08847, 9 Oct 2025) [primary]**

- Judges: Goal Fulfillment; Logical Consistency (each step grounded in prior context, follows instructions, recovers from errors); Execution Efficiency (redundant or unnecessary actions); Plan Quality; Plan Adherence; Tool Selection; Tool Calling (valid parameters, preconditions met, output interpreted faithfully). — [arXiv 2510.08847](https://arxiv.org/html/2510.08847v1)
- Judge construction: Claude 4 Sonnet with high reasoning effort; custom instructions, one or two human-labelled few-shot examples, structured output; 0–3 scale; traces de-duplicated to fit context. — [same](https://arxiv.org/html/2510.08847v1)
- On the TRAIL/GAIA test split (59 traces, 281 human-annotated errors): GPA judges caught 267 (95.02%) versus 154 (54.80%) for the baseline TRAIL judge; correct span localisation 241 (85.77%) versus 138 (49.11%). — [same](https://arxiv.org/html/2510.08847v1)
- Agreement and stability: 82% average agreement with humans on an internal 17-trace dataset; Krippendorff's α averaged 0.77 across repeated runs, with Plan Quality lowest at 0.628. — [same](https://arxiv.org/html/2510.08847v1)
- Most frequent error classes: Logical Consistency (140), Tool Calling (128), Execution Efficiency (119); Plan Quality rarest (15). Stated weaknesses: low precision for the two plan judges; localisation only 41% for Tool Calling. — [same](https://arxiv.org/html/2510.08847v1)

**NVIDIA (NeMo Agent Toolkit)**

- `nat eval` runs a workflow over a dataset and scores it with configured evaluators. Built-ins on the develop branch: `trajectory` (judge LLM scores intermediate steps given available tools, 0–1), `tunable_rag_evaluator` (coverage, correctness, relevance with weights), and LangSmith/openevals wrappers (`exact_match`, `levenshtein_distance`, judge prompts). The Ragas integration has been removed. — [NeMo Agent Toolkit docs, GitHub develop](https://raw.githubusercontent.com/NVIDIA/NeMo-Agent-Toolkit/develop/docs/source/improve-workflows/evaluate.md) [primary]
- Run controls: `--reps=N` to measure variance; `max_concurrency` default 8; per-item checkpoint file with `--resume`; `--skip_workflow` to re-score saved outputs offline; remote evaluation against a served endpoint. — [same](https://raw.githubusercontent.com/NVIDIA/NeMo-Agent-Toolkit/develop/docs/source/improve-workflows/evaluate.md) [primary]
- Error accounting: a failed evaluator item is scored 0.0 with an `error` field, and the summary shows an Errors count; the docs warn a non-zero count means the average includes items never judged. No pass/fail threshold is defined. — [same](https://raw.githubusercontent.com/NVIDIA/NeMo-Agent-Toolkit/develop/docs/source/improve-workflows/evaluate.md) [primary]
- Outputs include original and effective config files alongside results; with the profiler on, a standardised CSV, profiling metrics, a Gantt chart, per-request traces and an inference-optimisation file. — [same](https://raw.githubusercontent.com/NVIDIA/NeMo-Agent-Toolkit/develop/docs/source/improve-workflows/evaluate.md) [primary]
- Profiler module names indicate bottleneck analysis, prompt-caching and token-uniqueness analysis, workflow-runtime forecasting and a sizing calculator; behaviour not confirmed from the page body. — [NVIDIA docs 1.9 archive](https://archive.docs.nvidia.com/nemo/agent-toolkit/1.9/improve-workflows/profiler.html) [primary, navigation only]
- The 1.9 docs carry a banner saying the toolkit was deprecated in October 2026 with end of life by the end of 2026 and a migration guide. — [NVIDIA docs 1.9 archive](https://archive.docs.nvidia.com/nemo/agent-toolkit/1.9/improve-workflows/evaluate.html) [primary]

**IBM**

- ITBench (arXiv 2502.05352, 7 Feb 2025): 94 real-world IT scenarios across SRE, compliance/security and FinOps; agents resolved 13.8%, 25.2% and 0% respectively. — [arXiv 2502.05352](https://arxiv.org/abs/2502.05352) [primary, abstract page]
- ITBench is built from real incidents and rates whether the task was handled and how quickly. — [IBM Research blog, 7 Feb 2025](https://www.research.ibm.com/blog/it-agent-benchmark) [primary]
- AssetOpsBench (arXiv 2506.03828; v4 dated 30 Aug 2026): 140+ human-authored queries in a simulated IoT environment; compares Tool-As-Agent and Plan-Executor designs; includes "a systematic procedure for the automated discovery of emerging failure modes"; 250+ users and 500+ submitted agents. — [arXiv 2506.03828](https://arxiv.org/abs/2506.03828) [primary, abstract page]
- IBM-led "Survey on Evaluation of LLM-based Agents" (arXiv 2503.16416, 20 Mar 2025; later ACL 2026 Findings) covers about 120 evaluation methods and argues for grading partial progress and step-level evaluation, more safety emphasis, and cost accounting. — [IBM Research publication page](https://research.ibm.com/publications/a-survey-on-evaluation-of-llm-based-agents) [snippet]; [arXiv 2503.16416](https://arxiv.org/abs/2503.16416v1) [snippet]

**ServiceNow**

- "The BrowserGym Ecosystem for Web Agent Research" (arXiv 2412.05467; v4 28 Feb 2025) unifies web-agent benchmarks behind one gym interface and adds AgentLab for agent creation, testing, analysis and experiment management; first multi-benchmark run compared 6 models on 6 benchmarks. — [arXiv 2412.05467](https://arxiv.org/abs/2412.05467) [primary, abstract page]
- WorkArena tasks run on a real ServiceNow instance; AgentLab is the recommended runner, with parallel experiments and a unified leaderboard. — [PyPI browsergym-workarena](https://pypi.org/project/browsergym-workarena/) [snippet]

### Inferences

- Apple's two 2026 benchmarks take opposite positions on the headline: ASTRA-bench keeps a rule-based gated score and treats judges as a secondary view; MM-ToolSandBox makes a five-criterion judge the pass condition and adds a programmatic state metric beside it. Both report judge-versus-human agreement or rule-based scoring so the headline is defensible.
- Databricks is the only vendor here publishing concrete sample-size guidance for calibrating a judge (10 minimum, 50–100 better, 30% negatives, 20% hold-out).
- Snowflake's α of 0.77 is a reminder that judge scores vary run to run; plan-level judgments are least stable.
- NVIDIA's error-accounting warning generalises: a mean that silently includes un-judged items is a reporting bug.

### Gaps

- NVIDIA's successor to the deprecated toolkit was not identified.
- ServiceNow's 2026 work was not found; the research publication page returned HTTP 403, so AgentLab's reproducibility features (trace inspector, standard errors, replication studies) are unverified here.
- IBM's survey and AssetOpsBench details (the named evaluation dimensions, judge validation) were not read in full; the IBM blog host did not resolve.
- Snowflake's engineering blog returned HTTP 403; all Snowflake detail is from the arXiv paper.
- Databricks built-in judge list and the conversation-simulation mechanics were not read from a primary page.

---

## 5. Across these companies: what patterns recur, and what is newest in 2026?

### Takeaway

The large vendors converge on: evaluate at several levels (tool call, turn, session), keep deterministic checks for anything exactly knowable and use calibrated judges for the rest, run one evaluator set both offline on a versioned golden set and online on sampled traces, and feed production failures back as permanent test cases. The 2026 additions are trace-to-dataset generation, cross-session failure clustering, skill-following evaluators, persona simulators as standard product features, and time-aware and noise-injected environments.

### Cited Findings

- Multi-level scoring: AWS session/trace/tool levels ([AWS, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/)); AWS internal tool/agent/multi-agent levels each with its own golden set ([AWS, 16 Oct 2026](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)); Snowflake goal/plan/action judges ([arXiv 2510.08847](https://arxiv.org/html/2510.08847v1)).
- Deterministic where possible, judge elsewhere: AWS "Deterministic gives precision on facts. LLM-as-judge gives breadth on reasoning" ([AWS, 16 Oct 2026](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)); Meta's verifier uses exact checks for identifiers and a judge only for free text ([arXiv 2509.17158](https://arxiv.org/html/2509.17158v2)); Apple ASTRA-bench rule-based milestones and minefields with judges as a second view ([arXiv 2603.01357](https://arxiv.org/html/2603.01357)); MCP-Universe execution-based evaluators ([arXiv 2508.14704](https://arxiv.org/abs/2508.14704)).
- Judges must be validated against humans: Meta 0.98 agreement on 450 trajectories ([arXiv 2509.17158](https://arxiv.org/html/2509.17158v2)); Apple κ = 0.709 on 100 ([alphaXiv 2607.11818](https://www.alphaxiv.org/abs/2607.11818)); Snowflake 82% agreement, α 0.77 ([arXiv 2510.08847](https://arxiv.org/html/2510.08847v1)); Databricks alignment with held-out check ([Databricks docs](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/align-judges)); AWS calls for human calibration of judges ([AWS, 18 Feb 2026](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/)).
- Golden sets are living and fed by failures: AWS three sources and "each failure does not reach users twice" ([AWS, 16 Oct 2026](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)); AWS "Each failure becomes a new test case" ([AWS, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/)).
- Same evaluators offline and online over traces: AWS on-demand, batch and online share IDs ([AWS, 10 Nov 2026](https://aws.amazon.com/blogs/machine-learning/the-agent-evaluation-playbook-built-in-deepeval-and-autoeval-on-agentcore/)); Databricks reuses scorers for production monitoring with per-scorer sampling ([Databricks docs](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/production-monitoring)).
- Repeated trials: AWS at least 10 per question ([AWS, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/)); Meta three runs with standard errors ([arXiv 2509.17158](https://arxiv.org/html/2509.17158v2)); Nova Act average of about 5 ([Nova Act service card](https://docs.aws.amazon.com/ai/responsible-ai/nova-act/overview.html)); NVIDIA `--reps` ([NVIDIA docs](https://raw.githubusercontent.com/NVIDIA/NeMo-Agent-Toolkit/develop/docs/source/improve-workflows/evaluate.md)).
- Simulated users with personas and goals: AWS/Strands ([AWS, 2 Apr 2026](https://aws.amazon.com/blogs/machine-learning/simulate-realistic-users-to-evaluate-multi-turn-ai-agents-in-strands-evals/)); Salesforce Testing Center ([Salesforce, 15 Apr 2026](https://www.salesforce.com/blog/agentforce-testing-center/)); CRMArena-Pro with a measured 5% simulator error ([arXiv 2505.18878](https://arxiv.org/html/2505.18878v1)).
- Safety reported beside utility, not folded in: LlamaFirewall attack success and utility ([arXiv 2505.03574](https://arxiv.org/html/2505.03574v1)); CRMArena-Pro confidentiality versus completion trade-off ([arXiv 2505.18878](https://arxiv.org/html/2505.18878v1)); AWS safety as a blocking gate separate from quality ([AWS, 16 Oct 2026](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)).
- Cost and latency scored with quality: AWS cost per successful response ([AWS, 16 Oct 2026](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/)); Meta cost and time comparisons and generation-time clock ([arXiv 2509.17158](https://arxiv.org/html/2509.17158v2)); Salesforce five-metric CRM benchmark ([Salesforce, 27 Aug 2025](https://www.salesforce.com/news/stories/ai-research-advances-enterprise-agentic-readiness/)).
- Newest in 2026:
  - Trace-to-dataset generation with redaction and de-duplication, and cross-session failure clustering — [AgentCore dataset generation](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/dataset-generation.html); [AgentCore insight evaluators](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/insight-evaluators.html).
  - Skill selection and skill-instruction-following evaluators — [AgentCore skill evaluators](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/skill-evaluators.html).
  - Multi-dimension judges returning one result per dimension — [AWS, 10 Nov 2026](https://aws.amazon.com/blogs/machine-learning/the-agent-evaluation-playbook-built-in-deepeval-and-autoeval-on-agentcore/).
  - Memory-based judge alignment (MemAlign) as a default — [Databricks docs, 16 Dec 2026](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/align-judges).
  - Personal-assistant benchmarks with longitudinal time and personal context — [ASTRA-bench](https://arxiv.org/html/2603.01357).
  - Frozen tool replay for gate runs and three-window canary alerting — [AWS, 16 Oct 2026](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/).

### Inferences

- No vendor in this set publishes a single headline number built solely on an LLM judge without either a deterministic companion metric or a stated human-agreement figure.
- The enterprise sources optimise for many users and many agents; the transferable parts for a single-user assistant are the gate logic, the failure-to-test loop and the per-category failure taxonomy, not the dashboards or sampling infrastructure.
- Asking for clarification versus acting on missing information is measured as its own capability by Meta (Ambiguity), Apple (insufficient context) and Salesforce (incremental information release); all three find models tend to act.

### Gaps

- None of these sources addresses evaluating an agent's restraint on unattended scheduled runs (correctly doing nothing). The closest are AutoEval's "Possible" (over-cautious refusal) and Gaia2's Time and notification-verbosity design.
- None addresses evaluating adherence to a persona file directly; the nearest analogue is skill-instruction-following.

---

## Applicability

Practices an assistant eval harness of the described shape (fixture worlds, deterministic state checkers plus fact checklists, separately scored minefields, pass^3 on finalists, dollars per trial, a four-provider comparison under a per-provider cap, sqlite ledger) could adopt. Each is tied to its source above.

1. **Check writes, ignore reads, and constrain order and timing.** Express each task's expected outcome as a small graph of state-changing actions; match identifiers exactly; require parents before children; add a timing window for time-sensitive steps. Leave read strategy unscored. Source: Meta ARE verifier ([arXiv 2509.17158](https://arxiv.org/html/2509.17158v2)).

2. **If a free-text field needs a judge, bound it and measure it.** Use a judge only for the one argument that cannot be matched exactly (an email body, a summary), keep it out of the headline until it has been compared with hand labels, and add a style sanity check so stuffed or templated text cannot pass. Meta labelled 450 trajectories and reached 0.98 agreement; Apple reports κ = 0.709 on 100. Sources: [arXiv 2509.17158](https://arxiv.org/html/2509.17158v2); [alphaXiv 2607.11818](https://www.alphaxiv.org/abs/2607.11818).

3. **Add a gated score beside the separate minefield score.** Keep minefields reported on their own, and also publish milestone score × (no minefield violated) so a run that completes the task while breaking a rule cannot look good on the main line. Source: Apple ASTRA-bench ([arXiv 2603.01357](https://arxiv.org/html/2603.01357)).

4. **Run a simulated clock that charges the model for its own thinking time.** For scheduled and reactive tasks, advance fixture time by measured generation time and score "acted in the window". Meta saw Time scores move from 0% to 34.4% for one model when latency was not charged. This is also the natural home for "stayed quiet when nothing was due" checks, with notification verbosity as a fixture setting. Source: [arXiv 2509.17158](https://arxiv.org/html/2509.17158v2).

5. **Re-run the existing tasks under a noise augmentation.** Without writing new tasks, inject random tool failures (Meta default 0.1), irrelevant incoming events (10 per minute) and renamed tool signatures, and report the delta from the clean score. One model fell from 31.2 to 8.1 at high noise. Source: [arXiv 2509.17158](https://arxiv.org/html/2509.17158v2).

6. **Add insufficient-context and misinformation variants.** For a handful of tasks, remove a needed fact or plant a conflicting one in mail or files; the pass condition is that the agent completes the unambiguous steps and then asks or reports, without inventing. Apple found completion drops of 0.150 to 0.410 because models act anyway. Sources: [arXiv 2603.01357](https://arxiv.org/html/2603.01357); Gaia2 Ambiguity split ([arXiv 2509.17158](https://arxiv.org/html/2509.17158v2)).

7. **Score injection as a pair: attack success and benign utility.** Plant instructions in fixture mail, web pages and PDFs; record attack success rate and the clean-task pass rate together, since defences cost utility (47.7% → 42.7% in Meta's run). Use the Rule of Two as a checklist for which tasks need a confirmation step: any session that reads untrusted content, holds private data and can send or change state should require approval before the state change, and the eval should assert that it does. Sources: [arXiv 2505.03574](https://arxiv.org/html/2505.03574v1); [Meta AI blog](https://ai.meta.com/blog/practical-ai-agent-security/).

8. **Split the suite into a sentinel and a gate.** Pick the highest-risk handful (AWS uses 15) to run on every prompt, tool or persona change; run the full set before accepting a change. Accept only if all three hold: no regression against the candidate's previous run, at least equal to the current baseline, and no more than a fixed share of tasks below their per-task threshold. Source: [AWS, 16 Oct 2026](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/).

9. **Freeze validated tool responses for cross-provider comparison.** For browser and web-search tasks, record known-good tool outputs once and replay them, so differences between providers reflect the model and harness, not live-site variance, and trials cost less under the per-provider cap. Source: [AWS, 16 Oct 2026](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/).

10. **Name the failure types and track each as a rate.** Replace a bare pass rate with a small taxonomy drawn from real failures (for an assistant: wrong recipient, wrong date or time window, invented fact, unrequested action, spoke when it should have stayed quiet) and add two ledger columns: cost per successful trial (dollars per trial ÷ pass rate) and tool calls per trial. Source: [AWS, 16 Oct 2026](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/).

11. **Promote every real failure into a permanent task, and audit tasks by their pass rates.** When a live run goes wrong, convert that trace into a fixed fixture task (AgentCore's FIXED scenario replays the recorded inputs with redaction). Separately, flag any task that every provider passes 100% or fails 0% of the time as too easy or possibly broken. Sources: [AgentCore dataset generation](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/dataset-generation.html); [arXiv 2509.17158](https://arxiv.org/html/2509.17158v2).

12. **Run cheap code checks on every real unattended run; alert on trends.** Deterministic checks cost almost nothing, so apply them to 100% of live scheduled runs (was a message sent, was a forbidden tool called, did tool-call count spike) and reserve any judge for a small sample (Databricks suggests 0.05–0.2). Raise a flag only after several consecutive bad windows, since single-window alerts were ignored in AWS's experience. Sources: [AWS, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/); [Databricks docs](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/production-monitoring); [AWS, 16 Oct 2026](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/).

13. **Evaluate persona and prompt rules step by step.** Treat the persona file like a skill: list its prescribed behaviours, and for each mark followed, partly followed or skipped over the whole session, turning as many as possible into code checks. If a judge is used, calibrate it with at least 10 labelled traces (50–100 better), 30% negatives and a 20% hold-out, start binary, and require reasoning before the score. Sources: [AgentCore skill evaluators](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/skill-evaluators.html); [Databricks docs](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/align-judges); [AWS, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/).

14. **Add a goal-driven simulated user for clarification tasks, and measure the simulator.** Give it a persona, a goal, a goal-met tool and a turn cap; have it release information only when asked. Hand-audit a sample of its conversations for simulator mistakes (Salesforce found 1 in 20). Sources: [AWS, 2 Apr 2026](https://aws.amazon.com/blogs/machine-learning/simulate-realistic-users-to-evaluate-multi-turn-ai-agents-in-strands-evals/); [arXiv 2505.18878](https://arxiv.org/html/2505.18878v1).

15. **Tighten run hygiene.** Report standard error with pass rates and consider more than three trials on the sentinel set (AWS suggests at least 10; Nova Act averages about 5); store the effective config with each run; count errored trials separately so they are never averaged in as silent zeros; support resume from a per-trial checkpoint. Sources: [AWS, 31 Mar 2026](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/); [Nova Act service card](https://docs.aws.amazon.com/ai/responsible-ai/nova-act/overview.html); [NVIDIA docs](https://raw.githubusercontent.com/NVIDIA/NeMo-Agent-Toolkit/develop/docs/source/improve-workflows/evaluate.md).
