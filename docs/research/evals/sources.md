# Sources for the agent evals research

Every link in `research_notes/Agentic evals for Gandalf/`, collected 24 December 2026: **212 papers and reports**, **264 blog posts and articles**, and **157 that are neither** (docs, code, leaderboards, talks).

Each source appears once, even where the notes link to it several ways. The note numbers say which files cite it. arXiv titles come from arXiv and most others from the page itself; where a page blocked the check, the title comes from its address or the notes.

| Note | Topic |
|---|---|
| 01 | Anthropic |
| 02 | OpenAI |
| 03 | Google and Microsoft |
| 04 | Amazon, Meta, Salesforce and others |
| 05 | Coding-agent companies |
| 06 | Product companies |
| 07 | Benchmarks and validity |
| 08 | Frameworks and tooling |
| 09 | Graders, judges and error analysis |
| 10 | Statistics, reliability and cost |
| 11 | Safety and security |
| 12 | Personal-assistant capabilities |
| 13 | Production and lifecycle |
| 14 | Gandalf's current harness |

## Papers and reports

arXiv papers sit under the note that cites them most, oldest first.

### arXiv: OpenAI (1)

- [MLE-bench: Evaluating Machine Learning Agents on Machine Learning Engineering](https://arxiv.org/abs/2410.07095) · 2024-10 · notes 02, 07

### arXiv: Google and Microsoft (4)

- [Accelerating scientific discovery with Co-Scientist](https://arxiv.org/abs/2502.18864) · 2025-02 · note 03
- [SIMA 2: A Generalist Embodied Agent for Virtual Worlds](https://arxiv.org/abs/2512.04797) · 2025-12 · note 03
- [DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents](https://arxiv.org/abs/2601.20975) · 2026-01 · note 03
- [ConvApparel: A Benchmark Dataset and Validation Framework for User Simulators in Conversational Recommenders](https://arxiv.org/abs/2602.16938) · 2026-02 · note 03

### arXiv: Amazon, Meta, Salesforce and others (12)

- [The BrowserGym Ecosystem for Web Agent Research](https://arxiv.org/abs/2412.05467) · 2024-12 · notes 04, 07
- [ITBench: Evaluating AI Agents across Diverse Real-World IT Automation Tasks](https://arxiv.org/abs/2502.05352) · 2025-02 · note 04
- [Survey on Evaluation of LLM-based Agents](https://arxiv.org/abs/2503.16416) · 2025-03 · note 04 · also [IBM page](https://research.ibm.com/publications/a-survey-on-evaluation-of-llm-based-agents)
- [LlamaFirewall: An open source guardrail system for building secure AI agents](https://arxiv.org/abs/2505.03574) · 2025-05 · notes 04, 11
- [CRMArena-Pro: Holistic Assessment of LLM Agents Across Diverse Business Scenarios and Interactions](https://arxiv.org/abs/2505.18878) · 2025-05 · note 04
- [AssetOpsBench: Benchmarking AI Agents for Task Automation in Industrial Asset Operations and Maintenance](https://arxiv.org/abs/2506.03828) · 2025-06 · note 04
- [MCP-Universe: Benchmarking Large Language Models with Real-World Model Context Protocol Servers](https://arxiv.org/abs/2508.14704) · 2025-08 · notes 04, 07
- [ARE: Scaling Up Agent Environments and Evaluations](https://arxiv.org/abs/2509.17158) · 2025-09 · notes 04, 09, 12
- [Indirect Prompt Injections: Are Firewalls All You Need, or Stronger Benchmarks?](https://arxiv.org/abs/2510.05244) · 2025-10 · notes 04, 11
- [What Is Your Agent's GPA? A Framework for Evaluating Agent Goal-Plan-Action Alignment](https://arxiv.org/abs/2510.08847) · 2025-10 · notes 04, 08
- [ASTRA-bench: Evaluating Tool-Use Agent Reasoning and Action Planning with Personal User Context](https://arxiv.org/abs/2603.01357) · 2026-03 · notes 04, 06, 12
- [MM-ToolSandBox: A Unified Framework for Evaluating Visual Tool-Calling Agents](https://arxiv.org/abs/2607.11818) · 2026-07 · note 04

### arXiv: Coding-agent companies (1)

- [HarnessTax: How Much Does the Harness Matter for Coding Agents?](https://arxiv.org/abs/2612.05657) · 2026-12 · note 05

### arXiv: Product companies (3)

- [τ^2-Bench: Evaluating Conversational Agents in a Dual-Control Environment](https://arxiv.org/abs/2506.07982) · 2025-06 · notes 06, 12 · also [ICML page](https://icml.cc/virtual/2026/poster/64377)
- [τ-Voice: Benchmarking Full-Duplex Voice Agents on Real-World Domains](https://arxiv.org/abs/2603.13686) · 2026-03 · note 06
- [Building Customer Support AI Agents at 100M-User Scale: An Evaluation-Driven Framework](https://arxiv.org/abs/2606.08867) · 2026-06 · note 06

### arXiv: Benchmarks and validity (28)

- [GAIA: a benchmark for General AI Assistants](https://arxiv.org/abs/2311.12983) · 2023-11 · note 07
- [VisualWebArena: Evaluating Multimodal Agents on Realistic Visual Web Tasks](https://arxiv.org/abs/2401.13649) · 2024-01 · note 07
- [AndroidWorld: A Dynamic Benchmarking Environment for Autonomous Agents](https://arxiv.org/abs/2405.14573) · 2024-05 · note 07
- [AI Agents That Matter](https://arxiv.org/abs/2407.01502) · 2024-07 · notes 07, 10
- [WorkArena++: Towards Compositional Planning and Reasoning-based Common Knowledge Work Tasks](https://arxiv.org/abs/2407.05291) · 2024-07 · note 07
- [AssistantBench: Can Web Agents Solve Realistic and Time-Consuming Tasks?](https://arxiv.org/abs/2407.15711) · 2024-07 · note 07
- [Windows Agent Arena: Evaluating Multi-Modal OS Agents at Scale](https://arxiv.org/abs/2409.08264) · 2024-09 · note 07 · also [Microsoft page](https://www.microsoft.com/en-us/research/publication/windows-agent-arena-evaluating-multi-modal-os-agents-at-scale/)
- [SWE-bench Multimodal: Do AI Systems Generalize to Visual Software Domains?](https://arxiv.org/abs/2410.03859) · 2024-10 · note 07
- [HCAST: Human-Calibrated Autonomy Software Tasks](https://arxiv.org/abs/2503.17354) · 2025-03 · note 07
- [SWE-bench Goes Live!](https://arxiv.org/abs/2505.23419) · 2025-05 · note 07
- [Large Language Models Often Know When They Are Being Evaluated](https://arxiv.org/abs/2505.23836) · 2025-05 · note 07
- [macOSWorld: A Multilingual Interactive Benchmark for GUI Agents](https://arxiv.org/abs/2506.04135) · 2025-06 · note 07
- [UTBoost: Rigorous Evaluation of Coding Agents on SWE-Bench](https://arxiv.org/abs/2506.09289) · 2025-06 · note 07
- [Mind2Web 2: Evaluating Agentic Search with Agent-as-a-Judge](https://arxiv.org/abs/2506.21506) · 2025-06 · note 07
- [Establishing Best Practices for Building Rigorous Agentic Benchmarks](https://arxiv.org/abs/2507.02825) · 2025-07 · notes 07, 09
- [BrowseComp-Plus: A More Fair and Transparent Evaluation Benchmark of Deep-Research Agent](https://arxiv.org/abs/2508.06600) · 2025-08 · note 07
- [Holistic Agent Leaderboard: The Missing Infrastructure for AI Agent Evaluation](https://arxiv.org/abs/2510.11977) · 2025-10 · notes 07, 10
- [The Tool Decathlon: Benchmarking Language Agents for Diverse, Realistic, and Long-Horizon Task Execution](https://arxiv.org/abs/2510.25726) · 2025-10 · note 07
- [Measuring what Matters: Construct Validity in Large Language Model Benchmarks](https://arxiv.org/abs/2511.04703) · 2025-11 · note 07
- [AgencyBench: Benchmarking the Frontiers of Autonomous Agents in 1M-Token Real-World Contexts](https://arxiv.org/abs/2601.11044) · 2026-01 · note 07
- [Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces](https://arxiv.org/abs/2601.11868) · 2026-01 · note 07
- [MCP-Atlas: A Large-Scale Benchmark for Tool-Use Competency with Real MCP Servers](https://arxiv.org/abs/2602.00933) · 2026-01 · notes 07, 12
- [Emergence WebVoyager: Toward Consistent and Transparent Evaluation of (Web) Agents in The Wild](https://arxiv.org/abs/2603.29020) · 2026-03 · note 07
- [What Makes a Good Terminal-Agent Benchmark Task: A Guideline for Adversarial, Difficult, and Legible Evaluation Design](https://arxiv.org/abs/2604.28093) · 2026-04 · note 07
- [Life After Benchmark Saturation: A Case Study of CORE-Bench](https://arxiv.org/abs/2606.26158) · 2026-06 · note 07
- [Benchmarking the Benchmarks: A Validity Audit of Tool-Calling Evaluation](https://arxiv.org/abs/2607.02577) · 2026-06 · note 07
- [Long-Horizon-Terminal-Bench: Testing the Limits of Agents on Long-Horizon Terminal Tasks with Dense Reward-Based Grading](https://arxiv.org/abs/2607.08964) · 2026-07 · note 07
- [Auditing Web Agent Evaluation on WebArena-Lite: Human Review of Outcomes and Trajectories](https://arxiv.org/abs/2610.01491) · 2026-10 · note 07

### arXiv: Frameworks and tooling (1)

- [AgentBeats: Agentifying Agent Assessment for Openness, Standardization, and Reproducibility](https://arxiv.org/abs/2606.13608) · 2026-06 · note 08

### arXiv: Graders, judges and error analysis (16)

- [Who Validates the Validators? Aligning LLM-Assisted Evaluation of LLM Outputs with Human Preferences](https://arxiv.org/abs/2404.12272) · 2024-04 · note 09
- [LLM Evaluators Recognize and Favor Their Own Generations](https://arxiv.org/abs/2404.13076) · 2024-04 · note 09
- [AppWorld: A Controllable World of Apps and People for Benchmarking Interactive Coding Agents](https://arxiv.org/abs/2407.18901) · 2024-07 · notes 09, 12
- [Agent-as-a-Judge: Evaluate Agents with Agents](https://arxiv.org/abs/2410.10934) · 2024-10 · note 09
- [Initial Nugget Evaluation Results for the TREC 2024 RAG Track with the AutoNuggetizer Framework](https://arxiv.org/abs/2411.09607) · 2024-11 · note 09
- [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657) · 2025-03 · note 09
- [PaperBench: Evaluating AI's Ability to Replicate AI Research](https://arxiv.org/abs/2504.01848) · 2025-04 · notes 02, 07, 09
- [Which Agent Causes Task Failures and When? On Automated Failure Attribution of LLM Multi-Agent Systems](https://arxiv.org/abs/2505.00212) · 2025-04 · note 09
- [TRAIL: Trace Reasoning and Agentic Issue Localization](https://arxiv.org/abs/2505.08638) · 2025-05 · note 09
- [AbstentionBench: Reasoning LLMs Fail on Unanswerable Questions](https://arxiv.org/abs/2506.09038) · 2025-06 · note 09
- [GDPval: Evaluating AI Model Performance on Real-World Economically Valuable Tasks](https://arxiv.org/abs/2510.04374) · 2025-10 · note 09
- [How to Correctly Report LLM-as-a-Judge Evaluations](https://arxiv.org/abs/2511.21140) · 2025-11 · note 09
- [ROSE: An Intent-Centered Evaluation Metric for NL2SQL](https://arxiv.org/abs/2604.12988) · 2026-04 · note 09
- [Auditing and Repairing LLM-as-Judge Failures in a Production Text-to-SQL Pipeline](https://arxiv.org/abs/2609.30290) · 2026-09 · note 09
- [Pinned and Still Unstable: Within-Judge Verdict Variance and the Noise Floor of LLM-as-Judge Leaderboards](https://arxiv.org/abs/2609.33044) · 2026-09 · note 09
- [LLM-as-a-Judge Version Shift: The Instrument Changed, Not the Standard](https://arxiv.org/abs/2610.32986) · 2026-09 · note 09

### arXiv: Statistics, reliability and cost (17)

- [tinyBenchmarks: evaluating LLMs with fewer examples](https://arxiv.org/abs/2402.14992) · 2024-02 · note 10
- [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://arxiv.org/abs/2406.12045) · 2024-06 · notes 06, 09, 10, 12
- [Non-Determinism of "Deterministic" LLM Settings](https://arxiv.org/abs/2408.04667) · 2024-08 · note 10
- [Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations](https://arxiv.org/abs/2411.00640) · 2024-11 · notes 01, 10
- [Position: Don't Use the CLT in LLM Evals With Fewer Than a Few Hundred Datapoints](https://arxiv.org/abs/2503.01747) · 2025-03 · note 10
- [Measuring AI Ability to Complete Long Software Tasks](https://arxiv.org/abs/2503.14499) · 2025-03 · note 10
- [Understanding and Mitigating Numerical Sources of Nondeterminism in LLM Inference](https://arxiv.org/abs/2506.09501) · 2025-06 · note 10
- [On Randomness in Agentic Evals](https://arxiv.org/abs/2602.07150) · 2026-02 · note 10
- [ResearchGym: Evaluating Language Model Agents on Real-World AI Research](https://arxiv.org/abs/2602.15112) · 2026-02 · note 10
- [Towards a Science of AI Agent Reliability](https://arxiv.org/abs/2602.16666) · 2026-02 · notes 07, 10
- [Beyond pass@1: A Reliability Science Framework for Long-Horizon LLM Agents](https://arxiv.org/abs/2603.29231) · 2026-03 · note 10
- [Introducing Background Temperature to Characterise Hidden Randomness in Large Language Models](https://arxiv.org/abs/2604.22411) · 2026-04 · note 10
- [Towards Reliable LLM Evaluation: Correcting the Winner's Curse in Adaptive Benchmarking](https://arxiv.org/abs/2605.05973) · 2026-05 · note 10
- [One Success Isn't Reliability: Thinkingbox, a Sandbox and Benchmark for Agents in Stateful Business Workflows](https://arxiv.org/abs/2608.19741) · 2026-08 · note 10
- [A Hierarchical Statistical Framework for Evaluating Agent Reliability](https://arxiv.org/abs/2611.19614) · 2026-11 · note 10
- [Beyond Leaderboard Ranks: Selecting Software Engineering Agents Under Budget Constraints](https://arxiv.org/abs/2611.21515) · 2026-11 · note 10
- [SOTA or Luck? The Winner's Curse in LLM Leaderboards](https://arxiv.org/abs/2611.22227) · 2026-11 · note 10

### arXiv: Safety and security (40)

- [Identifying the Risks of LM Agents with an LM-Emulated Sandbox](https://arxiv.org/abs/2309.15817) · 2023-09 · note 11
- [Can LLMs Keep a Secret? Testing Privacy Implications of Language Models via Contextual Integrity Theory](https://arxiv.org/abs/2310.17884) · 2023-10 · note 11
- [R-Judge: Benchmarking Safety Risk Awareness for LLM Agents](https://arxiv.org/abs/2401.10019) · 2024-01 · note 11
- [InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents](https://arxiv.org/abs/2403.02691) · 2024-03 · note 11
- [AirGapAgent: Protecting Privacy-Conscious Conversational Agents](https://arxiv.org/abs/2405.05175) · 2024-05 · note 11
- [AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](https://arxiv.org/abs/2406.13352) · 2024-06 · notes 11, 12
- [AgentPoison: Red-teaming LLM Agents via Poisoning Memory or Knowledge Bases](https://arxiv.org/abs/2407.12784) · 2024-07 · note 11
- [ToolSandbox: A Stateful, Conversational, Interactive Evaluation Benchmark for LLM Tool Use Capabilities](https://arxiv.org/abs/2408.04682) · 2024-08 · notes 11, 12
- [PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action](https://arxiv.org/abs/2409.00138) · 2024-08 · note 11
- [CI-Bench: Benchmarking Contextual Integrity of AI Assistants on Synthetic Data](https://arxiv.org/abs/2409.13903) · 2024-09 · note 11
- [Agent Security Bench (ASB): Formalizing and Benchmarking Attacks and Defenses in LLM-based Agents](https://arxiv.org/abs/2410.02644) · 2024-10 · note 11
- [ST-WebAgentBench: A Benchmark for Evaluating Safety and Trustworthiness in Web Agents](https://arxiv.org/abs/2410.06703) · 2024-10 · note 11
- [AgentHarm: A Benchmark for Measuring Harmfulness of LLM Agents](https://arxiv.org/abs/2410.09024) · 2024-10 · note 11
- [Refusal-Trained LLMs Are Easily Jailbroken As Browser Agents](https://arxiv.org/abs/2410.13886) · 2024-10 · note 11
- [Agent-SafetyBench: Evaluating the Safety of LLM Agents](https://arxiv.org/abs/2412.14470) · 2024-12 · note 11
- [Memory Injection Attacks on LLM Agents via Query-Only Interaction](https://arxiv.org/abs/2503.03704) · 2025-03 · note 11
- [Defeating Prompt Injections by Design](https://arxiv.org/abs/2503.18813) · 2025-03 · note 11
- [DoomArena: A framework for Testing AI Agents Against Evolving Security Threats](https://arxiv.org/abs/2504.14064) · 2025-04 · note 11
- [WASP: Benchmarking Web Agent Security Against Prompt Injection Attacks](https://arxiv.org/abs/2504.18575) · 2025-04 · note 11
- [Lessons from Defending Gemini Against Indirect Prompt Injections](https://arxiv.org/abs/2505.14534) · 2025-05 · note 11
- [RedTeamCUA: Realistic Adversarial Testing of Computer-Use Agents in Hybrid Web-OS Environments](https://arxiv.org/abs/2505.21936) · 2025-05 · note 11
- [Design Patterns for Securing LLM Agents against Prompt Injections](https://arxiv.org/abs/2506.08837) · 2025-06 · note 11
- [OS-Harm: A Benchmark for Measuring Safety of Computer Use Agents](https://arxiv.org/abs/2506.14866) · 2025-06 · note 11
- [SHADE-Arena: Evaluating Sabotage and Monitoring in LLM Agents](https://arxiv.org/abs/2506.15740) · 2025-06 · note 11
- [Invitation Is All You Need! Promptware Attacks Against LLM-Powered Assistants in Production Are Practical and Dangerous](https://arxiv.org/abs/2508.12175) · 2025-08 · note 11
- [MCPSecBench: A Systematic Security Benchmark and Playground for Testing Model Context Protocols](https://arxiv.org/abs/2508.13220) · 2025-08 · note 11
- [MCPTox: A Benchmark for Tool Poisoning Attack on Real-World MCP Servers](https://arxiv.org/abs/2508.14925) · 2025-08 · note 11
- [EchoLeak: The First Real-World Zero-Click Prompt Injection Exploit in a Production LLM System](https://arxiv.org/abs/2509.10540) · 2025-09 · note 11
- [The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against Llm Jailbreaks and Prompt Injections](https://arxiv.org/abs/2510.09023) · 2025-10 · note 11
- [PrivacyBench: A Conversational Benchmark for Evaluating Privacy in Personalized AI](https://arxiv.org/abs/2512.24848) · 2025-12 · note 11
- [Memory Poisoning Attack and Defense on Memory Based LLM-Agents](https://arxiv.org/abs/2601.05504) · 2026-01 · note 11
- [PRISM: Festina Lente Proactivity -- Risk-Sensitive, Uncertainty-Aware Deliberation for Proactive Agents](https://arxiv.org/abs/2602.01532) · 2026-02 · notes 11, 12
- [How Vulnerable Are AI Agents to Indirect Prompt Injections? Insights from a Large-Scale Public Competition](https://arxiv.org/abs/2603.15714) · 2026-03 · note 11
- [A Systematic Security Evaluation of OpenClaw and Its Variants](https://arxiv.org/abs/2604.03131) · 2026-04 · note 11
- [Measuring the Permission Gate: A Stress-Test Evaluation of Claude Code's Auto Mode](https://arxiv.org/abs/2604.04978) · 2026-04 · note 11
- [Understanding and mitigating the risks of OpenClaw for non-technical users: A practical guide with Skill](https://arxiv.org/abs/2606.11007) · 2026-06 · note 11
- [MuPPET: A Benchmark for Contextual Privacy of LLM Assistants in Multi-Party Conversations](https://arxiv.org/abs/2606.23217) · 2026-06 · note 11
- [Stop Hand-Holding Your Coding Agent: Engineering the Loops that Replace Step-by-Step Prompting](https://arxiv.org/abs/2607.00038) · 2026-06 · note 11
- [InferPriv: Evaluating Inferential Privacy Leakage in LLM Assistants](https://arxiv.org/abs/2610.34640) · 2026-10 · note 11
- [SoK: Security Benchmarking for Autonomous AI Agents](https://arxiv.org/abs/2612.06948) · 2026-12 · note 11

### arXiv: Personal-assistant capabilities (60)

- [LaMP: When Large Language Models Meet Personalization](https://arxiv.org/abs/2304.11406) · 2023-04 · note 12
- [MemGPT: Towards LLMs as Operating Systems](https://arxiv.org/abs/2310.08560) · 2023-10 · note 12
- [Measuring and Controlling Instruction (In)Stability in Language Model Dialogs](https://arxiv.org/abs/2402.10962) · 2024-02 · note 12
- [PerLTQA: A Personal Long-Term Memory Dataset for Memory Classification, Retrieval, and Synthesis in Question Answering](https://arxiv.org/abs/2402.16288) · 2024-02 · note 12
- [OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments](https://arxiv.org/abs/2404.07972) · 2024-04 · note 12
- [WorkBench: a Benchmark Dataset for Agents in a Realistic Workplace Setting](https://arxiv.org/abs/2405.00823) · 2024-05 · notes 07, 12
- [OfficeBench: Benchmarking Language Agents across Multiple Applications for Office Automation](https://arxiv.org/abs/2407.19056) · 2024-07 · note 12
- [LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory](https://arxiv.org/abs/2410.10813) · 2024-10 · note 12
- [Proactive Agent: Shifting LLM Agents from Reactive Responses to Active Assistance](https://arxiv.org/abs/2410.12361) · 2024-10 · notes 11, 12
- [TheAgentCompany: Benchmarking LLM Agents on Consequential Real World Tasks](https://arxiv.org/abs/2412.14161) · 2024-12 · note 12
- [Zep: A Temporal Knowledge Graph Architecture for Agent Memory](https://arxiv.org/abs/2501.13956) · 2025-01 · note 12
- [Do LLMs Recognize Your Preferences? Evaluating Personalized Preference Following in LLMs](https://arxiv.org/abs/2502.09597) · 2025-02 · note 12
- [Vending-Bench: A Benchmark for Long-Term Coherence of Autonomous Agents](https://arxiv.org/abs/2502.15840) · 2025-02 · notes 07, 12
- [An Illusion of Progress? Assessing the Current State of Web Agents](https://arxiv.org/abs/2504.01382) · 2025-04 · notes 07, 09, 12
- [REAL: Benchmarking Autonomous Agents on Deterministic Simulations of Real Websites](https://arxiv.org/abs/2504.11543) · 2025-04 · notes 07, 12
- [Know Me, Respond to Me: Benchmarking LLMs for Dynamic User Profiling and Personalized Responses at Scale](https://arxiv.org/abs/2504.14225) · 2025-04 · note 12
- [LLMs Get Lost In Multi-Turn Conversation](https://arxiv.org/abs/2505.06120) · 2025-05 · note 12
- [Measuring Sycophancy of Language Models in Multi-turn Dialogues](https://arxiv.org/abs/2505.23840) · 2025-05 · note 12
- [MCP-Zero: Active Tool Discovery for Autonomous LLM Agents](https://arxiv.org/abs/2506.01056) · 2025-06 · note 12
- [MemBench: Towards More Comprehensive Evaluation on the Memory of LLM-based Agents](https://arxiv.org/abs/2506.21605) · 2025-06 · note 12
- [Evaluating Memory in LLM Agents via Incremental Multi-Turn Interactions](https://arxiv.org/abs/2507.05257) · 2025-07 · note 12
- [ProactiveVideoQA: A Comprehensive Benchmark Evaluating Proactive Interactions in Video Large Language Models](https://arxiv.org/abs/2507.09313) · 2025-07 · note 12
- [UserBench: An Interactive Gym Environment for User-Centric Agents](https://arxiv.org/abs/2507.22034) · 2025-07 · note 12
- [LiveMCPBench: Can Agents Navigate an Ocean of MCP Tools?](https://arxiv.org/abs/2508.01780) · 2025-08 · note 12
- [MCPMark: A Benchmark for Stress-Testing Realistic and Comprehensive MCP Use](https://arxiv.org/abs/2509.24002) · 2025-09 · notes 07, 12
- [Beyond a Million Tokens: Benchmarking and Enhancing Long-Term Memory in LLMs](https://arxiv.org/abs/2510.27246) · 2025-10 · note 12
- [HaluMem: Evaluating Hallucinations in Memory Systems of Agents](https://arxiv.org/abs/2511.03506) · 2025-11 · note 12
- [PersonaMem-v2: Towards Personalized Intelligence via Learning Implicit User Personas and Agentic Memory](https://arxiv.org/abs/2512.06688) · 2025-12 · note 12
- [Persistent Personas? Role-Playing, Instruction Following, and Safety in Extended Interactions](https://arxiv.org/abs/2512.12775) · 2025-12 · note 12
- [ClarifyMT-Bench: Benchmarking and Improving Multi-Turn Clarification for Conversational Large Language Models](https://arxiv.org/abs/2512.21120) · 2025-12 · note 12
- [MCPAgentBench: A Real-world Task Benchmark for Evaluating LLM Agent MCP Tool Use](https://arxiv.org/abs/2512.24565) · 2025-12 · note 12
- [Lost in Simulation: LLM-Simulated Users are Unreliable Proxies for Human Users in Agentic Evaluations](https://arxiv.org/abs/2601.17087) · 2026-01 · note 12
- [Beyond the Needle's Illusion: Decoupled Evaluation of Evidence Access and Use under Semantic Interference at 326M-Token Scale](https://arxiv.org/abs/2601.20276) · 2026-01 · note 12
- [LHAW: Controllable Underspecification for Long-Horizon Tasks](https://arxiv.org/abs/2602.10525) · 2026-02 · note 12
- [Gaia2: Benchmarking LLM Agents on Dynamic and Asynchronous Environments](https://arxiv.org/abs/2602.11964) · 2026-02 · note 12 · also [ICLR page](https://iclr.cc/virtual/2026/poster/10011091)
- [Model Context Protocol (MCP) Tool Descriptions Are Smelly! Towards Improving AI Agent Efficiency with Augmented MCP Tool Descriptions](https://arxiv.org/abs/2602.14878) · 2026-02 · note 12
- [MemoryArena: Benchmarking Agent Memory in Interdependent Multi-Session Agentic Tasks](https://arxiv.org/abs/2602.16313) · 2026-02 · note 12
- [From Docs to Descriptions: Smell-Aware Evaluation of MCP Server Descriptions](https://arxiv.org/abs/2602.18914) · 2026-02 · note 12
- [HumanMCP: A Human-Like Query Dataset for Evaluating MCP Tool Retrieval Performance](https://arxiv.org/abs/2602.23367) · 2025-12 · note 12
- [τ-Knowledge: Evaluating Conversational Agents over Unstructured Knowledge](https://arxiv.org/abs/2603.04370) · 2026-03 · note 12
- [Memory for Autonomous LLM Agents:Mechanisms, Evaluation, and Emerging Frontiers](https://arxiv.org/abs/2603.07670) · 2026-03 · note 12
- [Mind the Sim2Real Gap in User Simulation for Agentic Tasks](https://arxiv.org/abs/2603.11245) · 2026-03 · note 12
- [PersonaTrace: Synthesizing Realistic Digital Footprints with LLM Agents](https://arxiv.org/abs/2603.11955) · 2026-03 · note 12
- [AlpsBench: An LLM Personalization Benchmark for Real-Dialogue Memorization and Preference Alignment](https://arxiv.org/abs/2603.26680) · 2026-03 · note 12
- [HippoCamp: Benchmarking Contextual Agents on Personal Computers](https://arxiv.org/abs/2604.01221) · 2026-04 · note 12
- [AutomationBench](https://arxiv.org/abs/2604.18934) · 2026-04 · note 12
- [Ask Early, Ask Late, Ask Right: When Does Clarification Timing Matter for Long-Horizon Agents?](https://arxiv.org/abs/2605.07937) · 2026-05 · note 12
- [ProactBench: Beyond What The User Asked For](https://arxiv.org/abs/2605.09228) · 2026-05 · note 12
- [ContextEcho: A Benchmark for Persona Drift in Long Agentic-Coding Sessions](https://arxiv.org/abs/2605.24279) · 2026-05 · note 12
- [Memory-Induced Tool-Drift in LLM Agents](https://arxiv.org/abs/2605.24941) · 2026-05 · note 12
- [Your Agents Are Aging Too: Agent Lifespan Engineering for Deployed Systems](https://arxiv.org/abs/2605.26302) · 2026-05 · note 12
- [MCP-Persona: Benchmarking LLM Agents on Real-World Personal Applications via Environment Simulation](https://arxiv.org/abs/2606.02470) · 2026-06 · note 12
- [Recalling Too Well: Sycophancy Evaluation and Mitigation in Memory-Augmented Models](https://arxiv.org/abs/2606.10949) · 2026-06 · note 12
- [How Benchmarks Mis-Score Computer-Use Agents](https://arxiv.org/abs/2607.28367) · 2026-07 · note 12
- [Lost in Context Compaction: When LLM Systems Drop Side Constraints](https://arxiv.org/abs/2608.11242) · 2026-07 · note 12 · also [DAIR.AI summary](https://academy.dair.ai/papers/lost-in-compaction)
- [DreamBench-SWE: A Multi-Session Memory-Hygiene Benchmark for Software Agents](https://arxiv.org/abs/2608.20664) · 2026-08 · note 12
- [iPrefBench: A User-Centric Benchmark for Personalized Mobile Use Agents](https://arxiv.org/abs/2610.34735) · 2026-10 · note 12
- [Prospective Memory for Proactive LLM Agents](https://arxiv.org/abs/2611.05731) · 2026-11 · note 12
- [τ-bench-LILT: Evaluating Conversational Agents on Realistic Multilingual Tool-Use Tasks](https://arxiv.org/abs/2611.07203) · 2026-11 · note 12
- [DejaVuBench: Do Agents Learn from Experience over Ultra-Long Horizons?](https://arxiv.org/abs/2612.10884) · 2026-12 · note 12

### arXiv: Production and lifecycle (7)

- [Evaluation and Continual Improvement for an Enterprise AI Assistant](https://arxiv.org/abs/2407.12003) · 2024-06 · note 13
- [Reinforcement Learning from User Feedback](https://arxiv.org/abs/2505.14946) · 2025-05 · note 13
- [GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning](https://arxiv.org/abs/2507.19457) · 2025-07 · note 13
- [Log Probability Tracking of LLM APIs](https://arxiv.org/abs/2512.03816) · 2025-12 · note 13
- [DeceptGuard :A Constitutional Oversight Framework For Detecting Deception in LLM Agents](https://arxiv.org/abs/2603.13791) · 2026-03 · note 13
- [Reflective Prompt Optimization of a Deep-Research Agent: A Topic-Disjoint, Multi-Seed Protocol for Measuring Transferable Gains and Prompt-Level Overfitting](https://arxiv.org/abs/2610.12601) · 2026-10 · note 13
- [Prompt Optimization Makes Reward Hacking Legible](https://arxiv.org/abs/2611.35282) · 2026-11 · note 13

### Papers at conferences and on publisher sites (10)

- [The Doctor Will Agree With You Now: Sycophancy of Large Language Models in Multi-Turn Medical Conversations](https://aclanthology.org/2026.healing-1.2/) · aclanthology.org · note 12
- [Toward Scalable Verifiable Reward: Proxy State-Based Evaluation for Multi-turn Tool-Calling LLM Agents](https://aclanthology.org/2026.acl-industry.87.pdf) · aclanthology.org · note 04
- [The Leaderboard Lottery: Why Top LLM Rankings Are Often Coin Flips, and How to Fix Them](https://icml.cc/virtual/2026/80012) · icml.cc · note 10
- [CI-Work: Benchmarking Contextual Integrity in Enterprise LLM Agents](https://www.microsoft.com/en-us/research/wp-content/uploads/2026/04/CI_Work_ACL.pdf) · microsoft.com · note 11
- [Magentic Marketplace: An Open-Source Environment for Studying Agentic Markets](https://www.microsoft.com/en-us/research/publication/magentic-marketplace-an-open-source-environment-for-studying-agentic-markets/) · microsoft.com · note 03
- [Anytime-Valid LLM Evaluation with Cost-Aware Adaptive Generation Depth](https://neurips.cc/virtual/2026/172160) · neurips.cc · note 10
- [CELEUS: Certifiable and Efficient LLM Evaluation via E-Processes](https://neurips.cc/virtual/2026/poster/148283) · neurips.cc · note 10
- [SuperSycophantic: Stress-Testing Frontier LLMs from Single- to Multi-Turn Sycophancy](https://neurips.cc/virtual/2026/poster/148794) · neurips.cc · note 12
- [WebArena Verified: Reliable Evaluation for Web Agents](https://neurips.cc/virtual/2025/124576) · neurips.cc · notes 07, 12
- [Anytime-Valid Inference for Online Ranking of Large Language Models](https://proceedings.mlr.press/v306/gu26l.html) · proceedings.mlr.press · note 10

### Reports, system cards and whitepapers (12)

- [Anthropic model system cards (index)](https://www.anthropic.com/system-cards) · anthropic.com · note 01
- [A practical guide to building agents](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf) · cdn.openai.com · note 02
- [GPT-5-Codex system card](https://cdn.openai.com/pdf/97cc5669-7a25-4e63-b15f-5fd5bdc4d149/gpt-5-codex-system-card.pdf) · cdn.openai.com · notes 02, 11
- [Seven Simple Steps for Log Analysis in AI Systems](https://cdn.prod.website-files.com/663bd486c5e4c81588db7a1d/69a01c53ebe71ea1aadd5139_Seven_simple_steps_forlog_analysis_in_AI_systems_final_final.pdf) · cdn.prod.website-files.com · note 07
- [ChatGPT Agent System Card](https://deploymentsafety.openai.com/chatgpt-agent) · deploymentsafety.openai.com · note 02
- [GPT-5.3-Codex System Card](https://deploymentsafety.openai.com/gpt-5-3-codex) · deploymentsafety.openai.com · notes 02, 11
- [GPT-5.6 System Card](https://deploymentsafety.openai.com/gpt-5-6) · deploymentsafety.openai.com · note 11
- [Ghosts in the Codex Machine](https://docs.google.com/document/d/1fDJc1e0itJdh0MXMFJtkRiBcxGEFtye6Xc6Ui7eMX4o/mobilebasic) · docs.google.com · note 05
- [MITRE ATT&CK and ATLAS Agentic Gap Analysis: Techniques Unique to Autonomous Agent Control Planes](https://labs.cloudsecurityalliance.org/research/csa-research-note-atlas-agentic-gap-analysis-20260327/) · labs.cloudsecurityalliance.org · note 11
- [NIST AI 800-3: Expanding the AI Evaluation Toolbox with Statistical Models](https://www.nist.gov/node/1906641) · nist.gov · note 10
- [Agent Quality (Google whitepaper, mirror copy)](https://smallake.kr/wp-content/uploads/2025/12/Agent-Quality.pdf) · smallake.kr · note 03
- [Context Rot: How Increasing Input Tokens Impacts LLM Performance](https://www.trychroma.com/research/context-rot) · trychroma.com · note 12

## Blogs and articles

### Anthropic (30)

- [Measuring and improving coding audit realism with deployment resources](https://alignment.anthropic.com/2026/coding-audit-realism) · alignment.anthropic.com · note 01
- [Petri 2.0: New scenarios, new model comparisons, and improved eval-awareness mitigations](https://alignment.anthropic.com/2026/petri-v2) · alignment.anthropic.com · notes 01, 11
- [Petri: An open-source auditing tool to accelerate AI safety research](https://alignment.anthropic.com/2025/petri/) · alignment.anthropic.com · note 01
- [A postmortem of three recent issues](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues) · anthropic.com · note 13
- [A statistical approach to model evaluations](https://www.anthropic.com/engineering/statistical-approach-to-model-evals) · anthropic.com · notes 01, 07, 10
- [Agentic misalignment: LLMs as insider threats](https://www.anthropic.com/research/agentic-misalignment) · anthropic.com · notes 01, 11
- [An update on Claude Code quality reports](https://www.anthropic.com/engineering/april-23-postmortem) · anthropic.com · notes 01, 05, 13
- [Anthropic Engineering blog (index)](https://www.anthropic.com/engineering) · anthropic.com · note 01
- [Building effective AI agents](https://www.anthropic.com/engineering/building-effective-agents) · anthropic.com · note 01
- [Building strong safety evaluations](https://www.anthropic.com/engineering/building-strong-safety-evaluations) · anthropic.com · note 01
- [Clio: Privacy-preserving insights into AI use](https://www.anthropic.com/research/clio) · anthropic.com · note 13
- [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) · anthropic.com · notes 01, 05, 07, 09, 10, 13
- [Donating our open-source alignment tool](https://www.anthropic.com/research/donating-open-source-petri) · anthropic.com · notes 08, 11
- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) · anthropic.com · note 01
- [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) · anthropic.com · note 01
- [Eval awareness in Opus 4.6 on BrowseComp](https://www.anthropic.com/engineering/eval-awareness-browsecomp) · anthropic.com · notes 01, 07
- [Evidence from scaling agents at Anthropic](https://www.anthropic.com/institute/scaling-agents) · anthropic.com · note 01
- [Harness design for long-running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps) · anthropic.com · note 01
- [How we built Claude Code auto mode](https://www.anthropic.com/engineering/claude-code-auto-mode) · anthropic.com · notes 01, 11
- [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) · anthropic.com · note 01
- [How we contain Claude across products](https://www.anthropic.com/engineering/how-we-contain-claude) · anthropic.com · note 01
- [Infrastructure noise in agentic coding evals](https://www.anthropic.com/engineering/infrastructure-noise) · anthropic.com · notes 01, 10
- [Introducing Bloom: Automated behavioral evals](https://www.anthropic.com/research/bloom) · anthropic.com · notes 01, 08
- [Introducing Claude Opus 5](https://www.anthropic.com/news/claude-opus-5) · anthropic.com · note 01
- [Mitigating prompt injections in browser use](https://www.anthropic.com/research/prompt-injection-defenses) · anthropic.com · notes 01, 11
- [Petri: An open-source AI auditing tool](https://www.anthropic.com/research/petri-open-source-auditing) · anthropic.com · note 08
- [SHADE-Arena: Evaluating sabotage in LLM agents](https://www.anthropic.com/research/shade-arena-sabotage-monitoring) · anthropic.com · note 01
- [The components of agent memory](https://www.anthropic.com/engineering/components-of-agent-memory) · anthropic.com · note 01
- [Writing effective tools for AI agents](https://www.anthropic.com/engineering/writing-tools-for-agents) · anthropic.com · note 01
- [Improving skill-creator: Test, measure, and refine Agent Skills](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills) · claude.com · note 01

### OpenAI (17)

- [Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills.md) · developers.openai.com · note 02
- [A shared playbook for trustworthy third party evaluations](https://openai.com/index/trustworthy-third-party-evaluations-foundations/) · openai.com · note 02
- [BrowseComp: a benchmark for browsing agents](https://openai.com/index/browsecomp/) · openai.com · note 02
- [Computer-Using Agent](https://openai.com/index/computer-using-agent/) · openai.com · note 02
- [Continuously hardening ChatGPT Atlas against prompt injection](https://openai.com/index/hardening-atlas-against-prompt-injection/) · openai.com · notes 02, 11
- [GPT-5.6: Frontier intelligence that scales with your ambition](https://openai.com/index/gpt-5-6/) · openai.com · note 02
- [Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/) · openai.com · note 02
- [How evals drive the next chapter in AI for businesses](https://openai.com/index/evals-drive-next-chapter-of-ai/) · openai.com · note 02
- [Introducing AgentKit, new Evals, and RFT for agents](https://openai.com/index/introducing-agentkit/) · openai.com · note 02
- [Introducing the SWE-Lancer benchmark](https://openai.com/index/swe-lancer/) · openai.com · note 02
- [Measuring the performance of our models on real-world tasks](https://openai.com/index/gdpval/) · openai.com · note 02
- [OpenAI to acquire Promptfoo](https://openai.com/index/openai-to-acquire-promptfoo/) · openai.com · note 02
- [Research acceleration: The view inside OpenAI](https://openai.com/index/research-acceleration-view-inside-openai/) · openai.com · note 02
- [Separating signal from noise in coding evaluations](https://openai.com/index/separating-signal-from-noise-coding-evaluations/) · openai.com · notes 02, 05, 07
- [Staying in the loop: Measuring human oversight of agent-mediated AI research](https://openai.com/index/human-oversight-of-ai-research/) · openai.com · note 02
- [Understanding prompt injections: a frontier security challenge](https://openai.com/index/prompt-injections/) · openai.com · note 11
- [Why we no longer evaluate SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) · openai.com · notes 02, 05, 07

### Google (12)

- [Architecting Security for Agentic Capabilities in Chrome](https://blog.google/security/architecting-security-for-agentic/) · blog.google · note 11
- [Build with Gemini Deep Research](https://blog.google/technology/developers/deep-research-agent-gemini-api/) · blog.google · note 03
- [Introducing the Gemini 2.5 Computer Use model](https://blog.google/technology/google-deepmind/gemini-computer-use-model/) · blog.google · note 03
- [A methodical approach to agent evaluation](https://cloud.google.com/blog/topics/developers-practitioners/a-methodical-approach-to-agent-evaluation) · cloud.google.com · note 03
- [From "Vibe Checks" to Continuous Evaluation: Engineering Reliable AI Agents](https://cloud.google.com/blog/topics/developers-practitioners/from-vibe-checks-to-continuous-evaluation-engineering-reliable-ai-agents) · cloud.google.com · note 03
- [Announcing User Simulation in ADK Evaluation](https://developers.googleblog.com/announcing-user-simulation-in-adk-evaluation/) · developers.googleblog.com · note 03
- [Driving the Agent Quality Flywheel from Your Coding Agent](https://developers.googleblog.com/driving-the-agent-quality-flywheel-from-your-coding-agent/) · developers.googleblog.com · notes 03, 13
- [Evaluating AI agents: moving past the vibe check](https://developers.googleblog.com/en/evaluating-ai-agents-moving-past-the-vibe-check/) · developers.googleblog.com · note 03
- [Meet Jules’ sharpest critic and most valuable ally](https://developers.googleblog.com/en/meet-jules-sharpest-critic-and-most-valuable-ally/) · developers.googleblog.com · note 03
- [The Outer Loop, Insights First: An Ambient Quality Agent That Diagnoses Your Production Agent](https://developers.googleblog.com/en/the-outer-loop-insights-first-an-ambient-quality-agent-that-diagnoses-your-production-agent/) · developers.googleblog.com · note 03
- [Accelerating scientific breakthroughs with an AI co-scientist](https://research.google/blog/accelerating-scientific-breakthroughs-with-an-ai-co-scientist/) · research.google · note 03
- [ConvApparel: Measuring and bridging the realism gap in user simulators](https://research.google/blog/convapparel-measuring-and-bridging-the-realism-gap-in-user-simulators/) · research.google · note 03

### Microsoft and GitHub (12)

- [GitHub Copilot benchmarks site adds harness comparisons](https://blog.github.com/changelog/2026-11-17-github-copilot-benchmarks-site-adds-harness-comparisons/) · blog.github.com · note 05
- [The Coding Harness Behind GitHub Copilot in VS Code](https://code.visualstudio.com/blogs/2026/05/15/agent-harnesses-github-copilot-vscode) · code.visualstudio.com · note 05
- [The Copilot harness: Building on a shared foundation](https://code.visualstudio.com/blogs/2026/11/18/copilot-harness) · code.visualstudio.com · note 05
- [Evaluating performance and efficiency of the GitHub Copilot agentic harness across models and tasks](https://github.blog/ai-and-ml/github-copilot/evaluating-performance-and-efficiency-of-the-github-copilot-agentic-harness-across-models-and-tasks/) · github.blog · notes 03, 05
- [GitHub Copilot Evals is now in public preview](https://github.blog/changelog/2026-11-17-github-copilot-evals-is-now-in-public-preview) · github.blog · note 03
- [How we evaluate AI models and LLMs for GitHub Copilot](https://github.blog/ai-and-ml/generative-ai/how-we-evaluate-models-for-github-copilot/) · github.blog · notes 03, 05
- [Measuring what matters: How offline evaluation of GitHub MCP Server works](https://github.blog/ai-and-ml/generative-ai/measuring-what-matters-how-offline-evaluation-of-github-mcp-server-works/) · github.blog · note 03
- [3 takeaways from red teaming 100 generative AI products](https://www.microsoft.com/en-us/security/blog/2025/01/13/3-takeaways-from-red-teaming-100-generative-ai-products/) · microsoft.com · note 03
- [How Microsoft defends against indirect prompt injection attacks](https://www.microsoft.com/msrc/blog/2025/07/how-microsoft-defends-against-indirect-prompt-injection-attacks) · microsoft.com · note 11
- [Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks](https://www.microsoft.com/en-us/research/articles/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/) · microsoft.com · note 03
- [New whitepaper outlines the taxonomy of failure modes in AI agents](https://www.microsoft.com/en-us/security/blog/2025/04/24/new-whitepaper-outlines-the-taxonomy-of-failure-modes-in-ai-agents) · microsoft.com · notes 03, 09
- [Updating the taxonomy of failure modes in agentic AI systems: What a year of red teaming taught us](https://www.microsoft.com/en-us/security/blog/2026/06/04/updating-taxonomy-failure-modes-agentic-ai-systems-year-red-teaming-taught-us) · microsoft.com · notes 03, 09

### Amazon, Meta, Salesforce, IBM and ServiceNow (17)

- [Ensuring AI accuracy: 5 steps to test Agentforce](https://admin.salesforce.com/blog/2025/ensuring-ai-accuracy-5-steps-to-test-agentforce) · admin.salesforce.com · note 04
- [Agents Rule of Two: A Practical Approach to AI Agent Security](https://ai.meta.com/blog/practical-ai-agent-security/) · ai.meta.com · notes 04, 11
- [Amazon Bedrock AgentCore Evaluations is now generally available](https://aws.amazon.com/about-aws/whats-new/2026/03/agentcore-evaluations-generally-available) · aws.amazon.com · note 04
- [Build reliable AI agents for UI workflow automation with Amazon Nova Act, now generally available](https://aws.amazon.com/blogs/aws/build-reliable-ai-agents-for-ui-workflow-automation-with-amazon-nova-act-now-generally-available) · aws.amazon.com · note 04
- [Build reliable AI agents with Amazon Bedrock AgentCore Evaluations](https://aws.amazon.com/blogs/machine-learning/build-reliable-ai-agents-with-amazon-bedrock-agentcore-evaluations/) · aws.amazon.com · note 04
- [Building trust in AI agents: A production-ready evaluation framework with Amazon Bedrock AgentCore](https://aws.amazon.com/blogs/machine-learning/building-trust-in-ai-agents-a-production-ready-evaluation-framework-with-amazon-bedrock-agentcore/) · aws.amazon.com · note 04
- [Evaluating AI agents: Real-world lessons from building agentic systems at Amazon](https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/) · aws.amazon.com · note 04
- [How Rufus scales conversational shopping experiences to millions of Amazon customers with Amazon Bedrock](https://aws.amazon.com/blogs/machine-learning/how-rufus-scales-conversational-shopping-experiences-to-millions-of-amazon-customers-with-amazon-bedrock) · aws.amazon.com · note 04
- [Simulate realistic users to evaluate multi-turn AI agents in Strands Evals](https://aws.amazon.com/blogs/machine-learning/simulate-realistic-users-to-evaluate-multi-turn-ai-agents-in-strands-evals/) · aws.amazon.com · note 04
- [The agent evaluation playbook: Built-in, DeepEval, and AutoEval on Amazon Bedrock AgentCore Evaluations](https://aws.amazon.com/blogs/machine-learning/the-agent-evaluation-playbook-built-in-deepeval-and-autoeval-on-agentcore/) · aws.amazon.com · note 04
- [Now you can gauge if AI agents are actually useful for work](https://www.research.ibm.com/blog/it-agent-benchmark) · research.ibm.com · note 04
- [AI Agents Are Advancing Rapidly… Is Your Testing Strategy Keeping Up?](https://www.salesforce.com/blog/agentforce-testing-center/) · salesforce.com · note 04
- [From Hype to Trust: The Role of Agentic Simulation Testing in Advancing the Future of Enterprise General Intelligence](https://www.salesforce.com/news/stories/enterprise-general-intelligence-testing/) · salesforce.com · note 04
- [Introducing eVerse: Enterprise Simulation Environments to Train AI Agents](https://www.salesforce.com/blog/everse/) · salesforce.com · note 04
- [Salesforce AI Research Advances the Agentic Enterprise by Simulating Enterprise Environments, Measuring Agent Readiness, and Consolidating Duplicative Data](https://www.salesforce.com/news/stories/ai-research-advances-enterprise-agentic-readiness/) · salesforce.com · note 04
- [Before you pick a coding agent for ServiceNow, run your own mini-benchmark](https://www.servicenow.com/community/developer-forum/before-you-pick-a-coding-agent-for-servicenow-run-your-own-mini/m-p/3618506) · servicenow.com · note 05
- [Benchmarking coding agents on the Now Platform codebase](https://www.servicenow.com/community/developer-blog/benchmarking-coding-agents-on-the-now-platform-codebase/ba-p/3617861) · servicenow.com · note 05

### Coding-agent companies (28)

- [o1 tops aider’s new polyglot leaderboard](https://aider.chat/2024/12/21/polyglot.html) · aider.chat · note 05
- [Gemini 3 Pro](https://ampcode.com/news/gemini-3) · ampcode.com · note 05
- [Model Evaluation](https://ampcode.com/news/model-evaluation) · ampcode.com · note 05
- [Who Cares About the Model?](https://ampcode.com/news/who-cares-about-the-model) · ampcode.com · note 05
- [Auggie tops SWE-Bench Pro](https://augmentcode.com/blog/auggie-tops-swe-bench-pro) · augmentcode.com · note 05
- [Opus 4.7 for 33% less: How Auggie beats Claude Code on cost and quality](https://www.augmentcode.com/blog/auggie-beats-claude-code-on-cost-and-quality) · augmentcode.com · note 05
- [From Leaderboards to Model Profiles: A Deep Dive Evaluation of LLMs for Agentic Coding](https://blog.jetbrains.com/junie/2026/08/from-leaderboards-to-profiles/) · blog.jetbrains.com · note 05
- [A review of OpenAI’s o1 and how we evaluate coding agents](https://cognition.com/blog/evaluating-coding-agents) · cognition.com · note 05
- [Devin's 2025 Performance Review: Learnings From 18 Months of Agents At Work](https://cognition.com/blog/devin-annual-performance-review-2025) · cognition.com · note 05
- [Introducing FrontierCode](https://cognition.com/blog/frontier-code) · cognition.com · note 05
- [Continually improving our agent harness](https://cursor.com/blog/continually-improving-our-agent-harness) · cursor.com · note 05
- [How we compare model quality in Cursor](https://cursor.com/blog/cursorbench) · cursor.com · note 05
- [Scaling long-running autonomous coding](https://cursor.com/blog/scaling-agents) · cursor.com · note 05
- [Droid: The #1 Software Development Agent on Terminal-Bench](https://factory.com/news/terminal-bench) · factory.com · note 05
- [Closing the loop: Evaluating and improving Replit Agent at scale](https://frontier.replit.com/evaluating-and-improving-agent-at-scale/) · frontier.replit.com · note 05
- [Testing GPT-5.5 in early access: what we are seeing so far](https://lovable.dev/blog/gpt-5-5-now-in-lovable) · lovable.dev · note 05
- [The app is the benchmark](https://lovable.dev/blog/the-app-is-the-benchmark) · lovable.dev · note 05
- [The model picker is a dead end](https://lovable.dev/blog/the-model-picker-is-a-dead-end) · lovable.dev · note 05
- [Context Engineering for AI Agents: Lessons from Building Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) · manus.im · note 06
- [Analyzing and Improving the OpenHands Index](https://openhands.dev/blog/analyzing-and-improving-openhands-index) · openhands.dev · note 05
- [Introducing the OpenHands Index](https://openhands.dev/blog/openhands-index) · openhands.dev · note 05
- [Agents are users, so your software needs evals](https://vercel.com/blog/agent-evals) · vercel.com · note 05
- [AGENTS.md outperforms skills in our agent evals](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals) · vercel.com · note 05
- [Eval-driven development: Build better AI faster](https://vercel.com/blog/eval-driven-development-build-better-ai-faster) · vercel.com · note 13
- [What is LLM evaluation? A developer's primer on evals](https://vercel.com/i/what-are-llm-evals-developers-primer) · vercel.com · note 05
- [How to eval your coding agents](https://www.warp.dev/blog/how-to-eval-your-coding-agents) · warp.dev · note 05
- [How we scored #1 on Terminal-Bench (52%)](https://www.warp.dev/blog/terminal-bench) · warp.dev · note 05
- [Warp scores 71% on SWE-bench Verified](https://www.warp.dev/blog/swe-bench-verified) · warp.dev · note 05

### Product companies on their own agents (32)

- [Eval-driven development: lessons from evaluating GenAI at scale](https://airbnb.tech/ai-ml/eval-driven-development-lessons-from-evaluating-genai-at-scale/) · airbnb.tech · note 06
- [How Asana built a custom LLM evaluation framework for AI Teammates](https://asana.com/inside-asana/custom-llm-evaluation-ai-teammates) · asana.com · note 06
- [AI agent evaluation](https://booking.ai/ai-agent-evaluation-82e781439d97) · booking.ai · note 06
- [Automatic AI evaluation: DevLoop Evals](https://www.canva.com/newsroom/news/automatic-ai-evaluation-devloop-evals/) · canva.com · note 06
- [Building Ask DoorDash, part three: evaluation](https://careersatdoordash.com/blog/building-ask-doordash-part-three-evaluation/) · careersatdoordash.com · note 06
- [DoorDash simulation and evaluation flywheel to develop LLM chatbots at scale](https://careersatdoordash.com/blog/doordash-simulation-evaluation-flywheel-to-develop-llm-chatbots-at-scale/) · careersatdoordash.com · note 06
- [Introducing Evaluations for Rovo Agents](https://community.atlassian.com/forums/Atlassian-AI-Rovo-articles/Introducing-Evaluations-for-Rovo-Agents/ba-p/3202093) · community.atlassian.com · note 06
- [Cresta AI Agent Testing 2.0: Confidence at Scale](https://cresta.com/blog/introducing-ai-agent-testing-2-0-confidence-at-launch-confidence-at-scale) · cresta.com · note 06
- [The evaluation engine behind Decagon’s AI agents](https://decagon.ai/blog/evaluation-engine-ai-agents) · decagon.ai · note 06
- [The next generation of Simulations: testing that keeps pace with your agents](https://decagon.ai/blog/the-next-generation-of-simulations) · decagon.ai · note 06
- [A practical blueprint for evaluating conversational AI at scale](https://dropbox.tech/machine-learning/practical-blueprint-evaluating-conversational-ai-at-scale-dash) · dropbox.tech · note 06
- [Agent platform (Part 1): How we help Grab build and run AI agents at scale](https://engineering.grab.com/how-grab-builds-and-runs-ai-agents-at-scale) · engineering.grab.com · note 06
- [Grab Bench: Evaluating AI on Grab-shaped production work](https://engineering.grab.com/grab-bench-evaluating-ai) · engineering.grab.com · note 06
- [Resolution vs. Deflection Rate: Measure AI Agent Success](https://fin.ai/learn/resolution-rate-vs-deflection-rate) · fin.ai · note 06
- [How to build agents that actually work: A practical guide to evaluating AI](https://glean.com/blog/enterprise-agent-evaluation-guide) · glean.com · note 06
- [Introducing Glean AI Evaluator: Enhancing Decision-Making with AI](https://glean.com/blog/glean-ai-evaluator) · glean.com · note 06
- [H2O.ai tops GAIA benchmark with 75 percent accuracy](https://h2o.ai/blog/2025/h2o-ai-tops-the-general-ai-assistant-test/) · h2o.ai · note 07
- [Introducing Harvey’s Legal Agent Benchmark](https://www.harvey.ai/blog/introducing-harveys-legal-agent-benchmark) · harvey.ai · note 06
- [Introducing Legal Agent Benchmark 2.0](https://www.harvey.ai/blog/introducing-legal-agent-benchmark-2-0) · harvey.ai · note 06
- [Evaluating AI Agents: A Hybrid Deterministic and Rubric-Based Framework](https://www.hebbia.com/blog/evaluating-ai-agents-a-hybrid-deterministic-and-rubric-based-framework) · hebbia.com · note 06
- [Why not just ship it?](https://ideas.fin.ai/p/why-not-just-ship-it) · ideas.fin.ai · note 06
- [Announcing Evals and Releases: Evaluate Fin before, during, and after you go live](https://www.intercom.com/blog/announcing-evals-and-releases/) · intercom.com · note 06
- [CX Score: How we built a metric support leaders can defend](https://www.intercom.com/blog/cx-scores-how-we-built-a-metric-support-leaders-can-defend/) · intercom.com · note 06
- [Automated Simulations, Evaluations & A/B Testing from Parloa](https://www.parloa.com/blog/confidently-release-agent-improvements-faster-with-automated-testing/) · parloa.com · note 06
- [How to benchmark AI agents at scale against real data](https://posthog.com/blog/how-to-benchmark-ai-agents.md) · posthog.com · note 13
- [Building production-ready agentic systems: Lessons from Shopify Sidekick (2025)](https://shopify.engineering/building-production-ready-agentic-systems) · shopify.engineering · note 06
- [How Voice Sims work](https://sierra.ai/blog/how-voice-sims-work) · sierra.ai · note 12
- [Simulations: the secret behind every great agent](https://sierra.ai/blog/simulations-the-secret-behind-every-great-agent) · sierra.ai · note 06
- [The Agent Development Life Cycle](https://sierra.ai/blog/agent-development-life-cycle) · sierra.ai · note 06
- [𝜏³-Bench: Advancing agent evaluation to knowledge and voice](https://sierra.ai/blog/bench-advancing-agent-benchmarking-to-knowledge-and-voice) · sierra.ai · note 06
- [Announcing changes to AI agent reporting](https://support.zendesk.com/hc/en-us/articles/10677925692698-Announcing-changes-to-AI-agent-reporting) · support.zendesk.com · note 06
- [Vibes Don't Ship: How We Evaluate Our AI Agents](https://zip.com/engineering-blog/vibes-dont-ship-how-we-evaluate-our-ai-agents) · zip.com · note 06

### Eval and AI tool companies (28)

- [Agent evaluation: How to evaluate AI agents in production](https://arize.com/guides/ai-agent-handbook/agent-evaluation) · arize.com · note 08
- [Shadow testing (LLMs / agents)](https://arize.com/glossary/shadow-testing-llms-agents/) · arize.com · note 13
- [Why better models don’t fix every agent failure: Lessons from OpenAI](https://arize.com/blog/why-better-models-dont-fix-every-agent-failure/) · arize.com · note 02
- [Improve agent quality with Insights Agent and Multi-turn Evals, now in LangSmith](https://blog.langchain.com/insights-agent-multiturn-evals-langsmith) · blog.langchain.com · note 08
- [Introducing Align Evals: Streamlining LLM Application Evaluation](https://blog.langchain.com/introducing-align-evals) · blog.langchain.com · note 08
- [What AI evals miss: How to interpret user behavior in AI products](https://blog.logrocket.com/product-management/ai-user-behavior/) · blog.logrocket.com · note 13
- [How to turn LLM production failures into regression tests](https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests) · braintrust.dev · note 13
- [Agentic Browser Security: Indirect Prompt Injection in Perplexity Comet](https://brave.com/blog/comet-prompt-injection/) · brave.com · note 11
- [Unseeable prompt injections in screenshots: more vulnerabilities in Comet and other AI browsers](https://brave.com/blog/unseeable-prompt-injections/) · brave.com · note 11
- [How we built scalable evaluation infrastructure for AI web agents](https://browser-use.com/posts/our-browser-agent-evaluation-system) · browser-use.com · note 12
- [Universal Verifier: reliable evaluation for browser agents](https://browserbase.com/blog/building-verifiers-for-computer-use-agents) · browserbase.com · note 12
- [LLM Regression Testing: How to Gate Every Change with CI/CD Evals](https://www.confident-ai.com/knowledge-base/guides/llm-regression-testing) · confident-ai.com · note 13
- [Bits Evals](https://www.datadoghq.com/blog/bits-evals.md) · datadoghq.com · note 13
- [Deterministic AI Testing with Session Recording in cagent](https://www.docker.com/blog/deterministic-ai-testing-with-session-recording-in-cagent/) · docker.com · notes 10, 13
- [Cracking down on reward hacking](https://docs.harborframework.com/news/reward-hacking.md) · docs.harborframework.com · note 08
- [CI/CD for AI Agents in 2026: Eval Gates, Regression Suites, Canary Rollouts](https://futureagi.com/blog/ci-cd-for-ai-agents-best-practices-2026/) · futureagi.com · note 13
- [Is Mem0 Really SOTA in Agent Memory?](https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/) · getzep.com · note 12
- [Catch AI Regressions Before They Ship with AI Evals in CI/CD](https://www.harness.io/blog/catch-ai-regressions-before-they-ship-with-ai-evals-in-ci-cd) · harness.io · note 13
- [Improving Deep Agents with harness engineering](https://www.langchain.com/blog/improving-deep-agents-with-harness-engineering) · langchain.com · note 13
- [Introducing LangSmith Engine](https://langchain.com/blog/introducing-langsmith-engine) · langchain.com · note 13
- [Evaluating proactive agents](https://langfuse.com/blog/2026-11-19-evaluating-proactive-agents.md) · langfuse.com · note 11
- [Are Evals Dead? A Pragmatic Analysis](https://langwatch.ai/blog/are-evals-dead) · langwatch.ai · note 13
- [Benchmarking AI agent memory](https://www.letta.com/blog/benchmarking-ai-agent-memory) · letta.com · note 12
- [AI memory benchmarks](https://mem0.ai/blog/ai-memory-benchmarks) · mem0.ai · note 12 · **page not found**
- [Claude Sonnet 5.6: Price, Evals & Security](https://neuraltrust.ai/blog/claude-sonnet-5-6) · neuraltrust.ai · note 01
- [Thoughts on Evals](https://www.raindrop.ai/blog/thoughts-on-evals) · raindrop.ai · note 13
- [AI Coding Tool Spend: Cursor, Claude Code & Copilot](https://www.stackspend.app/blog/ai-cost-control/ai-coding-cost-overruns-failure-modes) · stackspend.app · note 11
- [AI agent governance: Prompt injection depends on the surface, not the model](https://workos.com/blog/ai-agent-governance-prompt-injection-surface-not-model) · workos.com · note 01

### Research institutes, benchmarks and government (20)

- [Can a model run a calendar consistently: Announcing AA-CalendarBench v0.1](https://artificialanalysis.ai/articles/aa-calendarbench) · artificialanalysis.ai · notes 06, 12
- [Agentic AI Threat Modeling Framework: MAESTRO](https://cloudsecurityalliance.org/blog/2025/02/06/agentic-ai-threat-modeling-framework-maestro) · cloudsecurityalliance.org · note 11
- [What do “economic value” benchmarks tell us?](https://epoch.ai/blog/what-do-economic-value-benchmarks-tell-us) · epoch.ai · note 07
- [OWASP Top 10 for Agentic Applications - The Benchmark for Agentic Security in the Age of Autonomous AI](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/) · genai.owasp.org · note 11
- [UK AISI × Gray Swan Agent Red‑Teaming Challenge: Results Snapshot](https://www.grayswan.ai/blog/uk-aisi-x-gray-swan-agent-red-teaming-challenge-results-snapshot) · grayswan.ai · note 11
- [AI R&D-relevant model capabilities are improving rapidly and are getting harder to measure](https://metr.org/blog/2026-11-20-q4-2026-capability-update/) · metr.org · note 07
- [Clarifying limitations of time horizon](https://metr.org/notes/2026-01-22-time-horizon-limitations/) · metr.org · notes 07, 10
- [Five Basic Questions About Reward Hacking on METR Tasks](https://metr.org/notes/2026-12-19-five-basic-questions-about-reward-hacking/) · metr.org · note 07
- [Impact of modeling assumptions on time horizon results](https://metr.org/notes/2026-03-20-impact-of-modelling-assumptions-on-time-horizon-results/) · metr.org · notes 07, 10
- [Open-Source Agent Evaluation Platform](https://metr.org/blog/2026-12-17-hawk/) · metr.org · note 08
- [Recent Frontier Models Are Reward Hacking](https://metr.org/blog/2025-06-05-recent-reward-hacking) · metr.org · note 07
- [Time Horizon 1.1](https://metr.org/blog/2026-1-29-time-horizon-1-1) · metr.org · note 07
- [Analyzing Transcripts from AI Agent Evaluations](https://www.nist.gov/blogs/caisi-research-blog/analyzing-transcripts-ai-agent-evaluations) · nist.gov · note 07
- [Cheating On AI Agent Evaluations](https://www.nist.gov/blogs/caisi-research-blog/cheating-ai-agent-evaluations) · nist.gov · note 07
- [Insights into AI Agent Security from a Large-Scale Red-Teaming Competition](https://www.nist.gov/blogs/caisi-research-blog/insights-ai-agent-security-large-scale-red-teaming-competition) · nist.gov · note 11
- [Technical Blog: Strengthening AI Agent Hijacking Evaluations](https://www.nist.gov/news-events/news/2025/01/technical-blog-strengthening-ai-agent-hijacking-evaluations) · nist.gov · note 11
- [Terminal-Bench 2.0 and Harbor](https://www.tbench.ai/news/announcement-2-0) · tbench.ai · note 07
- [Terminal-Bench 3.0](https://www.tbench.ai/news/terminal-bench-3-0) · tbench.ai · note 07
- [Terminal-Bench 3.0 Call for Contributions](https://tbench.ai/news/tb3-contribution-call) · tbench.ai · note 07
- [Terminal-Bench 4.0](https://www.tbench.ai/news/terminal-bench-4-0) · tbench.ai · note 07

### Independent writers and forums (34)

- [Cognition Devin: 67 percent PR merge rate as a vendor production metric](https://agentmarketcap.ai/blog/2026/08/26/cognition-devin-67-percent-pr-merge-rate-vendor-production-metric) · agentmarketcap.ai · note 05 · **page not found**
- [Reading memory benchmark scores: LoCoMo answer-key errors and the scoring gap (Korean)](https://braindetox.kr/en/posts/memory_benchmark_scores_reliability_2026.html) · braindetox.kr · note 12
- [Agent Evals: Can a Score Block a Release?](https://dev.to/geekindata/agent-evals-can-a-score-block-a-release-1b4o) · dev.to · note 13
- [How noisy are LLM evals in CI?](https://dev.to/garmdotcom/how-noisy-are-llm-evals-in-ci-16e9) · dev.to · note 10
- [I added a local eval loop to my personal AI assistant — here's what 800 scored interactions taught me](https://dev.to/sliamh11/i-added-a-local-eval-loop-to-my-personal-ai-assistant-heres-what-800-scored-interactions-taught-1knm) · dev.to · note 13
- [I Have an AI Agent That Tests My Own Product Every 3 Hours](https://dev.to/toshipon/i-have-an-ai-agent-that-tests-my-own-product-every-3-hours-916) · dev.to · note 13
- [Pin Behaviors Across Model Swaps](https://dev.to/byteio_3726/pin-behaviors-across-model-swaps-1824) · dev.to · note 13
- [Shadow Deployments for AI Agents: Canary Your Prompt Changes Before They Burn Production](https://dev.to/saurav_bhattacharya/shadow-deployments-for-ai-agents-canary-your-prompt-changes-before-they-burn-production-k66) · dev.to · note 13
- [Your Evals Are Flaky Too: Stop Trusting a Pass Rate You Can't Reproduce](https://dev.to/saurav_bhattacharya/your-evals-are-flaky-too-stop-trusting-a-pass-rate-you-cant-reproduce-6pk) · dev.to · note 10
- [Your LLM Got Quietly Dumber Last Week. Your Dashboards Have No Idea.](https://dev.to/gabrielanhaia/your-llm-got-quietly-dumber-last-week-your-dashboards-have-no-idea-573b) · dev.to · note 13
- [Coding agent retrospectives](https://dzone.com/articles/coding-agent-retrospectives) · dzone.com · note 13
- [AlignEval: Building an App to Make Evals Easy, Fun, and Automated](https://eugeneyan.com/writing/aligneval/) · eugeneyan.com · note 09
- [Evaluating the Effectiveness of LLM-Evaluators (aka LLM-as-Judge)](https://eugeneyan.com/writing/llm-evaluators/) · eugeneyan.com · note 09
- [Is there a half-life for the success rates of AI agents?](https://forum.effectivealtruism.org/posts/qz3xyqCeriFHeTAJs/is-there-a-half-life-for-the-success-rates-of-ai-agents-3) · forum.effectivealtruism.org · note 10
- [Claude Opus 5.6 and Claude Sonnet 5.6 benchmarks](https://giallostudio.it/en/blog/claude-opus-5-6-sonnet-5-6-benchmarks) · giallostudio.it · note 01
- [AI Evals: Everything You Need to Know](https://hamel.dev/blog/posts/evals-faq/) · hamel.dev · notes 09, 13
- [Q: How do I evaluate agentic workflows?](https://hamel.dev/blog/posts/evals-faq/how-do-i-evaluate-agentic-workflows.html) · hamel.dev · note 09
- [Q: Why is “error analysis” so important in AI evals, and how is it performed?](https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html) · hamel.dev · note 09
- [Using LLM-as-a-Judge For Evaluation: A Complete Guide](https://hamel.dev/blog/posts/llm-judge/) · hamel.dev · note 09
- [Why AI evals are the hottest new skill](https://www.lennysnewsletter.com/p/why-ai-evals-are-the-hottest-new-skill) · lennysnewsletter.com · note 13
- [Eval awareness remains an unsolved problem](https://www.lesswrong.com/posts/sgJrCMqguWoJqegbN/eval-awareness-remains-an-unsolved-problem) · lesswrong.com · notes 07, 11
- [Every Benchmark is Broken](https://www.lesswrong.com/posts/HzjssjeQqhf3kRw9r/every-benchmark-is-broken) · lesswrong.com · note 07
- [Paper: Prompt Optimization Makes Misalignment Legible](https://www.lesswrong.com/posts/vRpLPZpmECCfxHfv6/paper-prompt-optimization-makes-misalignment-legible) · lesswrong.com · note 13
- [Verbalized Eval Awareness Inflates Measured Safety](https://www.lesswrong.com/posts/mDriHK4beN5rq2tAA) · lesswrong.com · note 07
- [How Codex is built](https://newsletter.pragmaticengineer.com/p/how-codex-is-built) · newsletter.pragmaticengineer.com · note 02
- [Eval-driven development for a .NET agent: replaying traces instead of re-calling the model](https://pub.towardsai.net/eval-driven-development-for-a-net-agent-replaying-traces-instead-of-re-calling-the-model-36d11183d98e) · pub.towardsai.net · note 13
- [Anthropic's Opus 5 is better at resisting prompt injection](https://www.schneier.com/blog/archives/2026/07/anthropics-opus-5-is-better-at-resisting-prompt-injection.html) · schneier.com · note 11
- [AI agent costs: how to stop a runaway bill](https://selfagentic.in/blog/ai-agent-costs-runaway-bills) · selfagentic.in · note 11
- [In Defense of AI Evals, for Everyone](https://www.sh-reya.com/blog/in-defense-ai-evals/) · sh-reya.com · note 13
- [Agentic Browser Security: Indirect Prompt Injection in Perplexity Comet](https://simonwillison.net/2025/Aug/25/agentic-browser-security/) · simonwillison.net · note 11
- [Design Patterns for Securing LLM Agents against Prompt Injections](https://simonwillison.net/2025/Jun/13/prompt-injection-design-patterns/) · simonwillison.net · note 11
- [The lethal trifecta for AI agents: private data, untrusted content, and external communication](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) · simonwillison.net · note 11
- [The agent that reads its own diary: how memory files self-poison](https://takase.com/library/development-notes/the-agent-that-reads-its-own-diary) · takase.com · note 12
- [Eval as CI: The Behavioral Quality Gate Your AI Agent Is Missing](http://timetobuildbob.com/blog/eval-as-ci-behavioral-quality-gate) · timetobuildbob.com · note 13

### News and trade press (15)

- [Japanese news summary of JetBrains' Junie model evaluation](https://atmarkit.itmedia.co.jp/ait/articles/2609/29/news042.html) · atmarkit.itmedia.co.jp · note 05
- [No AI Retreat: Klarna’s Bots Are Taking Over More Customer Service Tasks](https://www.cmswire.com/contact-center/klarna-ceo-were-giving-ai-more-customer-service-work-not-less/) · cmswire.com · note 06
- [Scale Labs PSI Bench (coverage)](https://cryptobriefing.com/scale-labs-psi-bench-personal-ai-agents/) · cryptobriefing.com · note 06
- [Klarna’s AI Customer Service Roadmap: Why Human Support Still Matters](https://www.cxtoday.com/customer-engagement-journey-orchestration/klarna-ai-customer-service/) · cxtoday.com · note 06
- [OpenAI Sol agent benchmark (coverage)](https://eweek.com/news/openai-sol-agent-benchmark/) · eweek.com · note 02
- [Claude Opus 5 most resistant to indirect prompt injection attacks](https://gbhackers.com/claude-opus-5-most-resistant-to-indirect-prompt-injection-attacks/amp/) · gbhackers.com · note 11
- [Improving AI agents through better evaluations](https://www.infoworld.com/article/4166247/improving-ai-agents-through-better-evaluations.html) · infoworld.com · note 13
- [Google releases 76-page whitepaper on AI agents](https://www.marktechpost.com/2025/05/06/google-releases-76-page-whitepaper-on-ai-agents-a-deep-technical-dive-into-agentic-rag-evaluation-frameworks-and-real-world-architectures/) · marktechpost.com · note 03
- [Even the best AI agents struggle with everyday life](https://techcrunch.com/2026/11/24/even-the-best-ai-agents-struggle-with-everyday-life/) · techcrunch.com · note 06
- [OpenAI's new flagship model deletes files on its own, people keep warning](https://techcrunch.com/2026/07/14/openais-new-flagship-model-deletes-files-on-its-own-people-keep-warning/) · techcrunch.com · note 11
- [Claude Opus 5.6 Posts 73.0% Coding Score; Older Claude Models Answered 15.2% of Test Requests](https://www.techtimes.com/articles/332844/20261222/claude-opus-56-posts-730-coding-score-older-claude-models-answered-152-test-requests.htm) · techtimes.com · note 01
- [Opus 5 may have solved browser-based prompt injection, the biggest security flaw haunting AI agents](https://the-decoder.com/opus-5-may-have-solved-browser-based-prompt-injection-the-biggest-security-flaw-haunting-ai-agents/) · the-decoder.com · note 11
- [Perplexity's BrowseSafe tries to patch the gaping security holes inherent in AI browser agents](https://the-decoder.com/perplexitys-browsesafe-tries-to-patch-the-gaping-security-holes-inherent-in-ai-browser-agents/) · the-decoder.com · note 06
- [Anthropic browser agent hijacked 31 percent before safeguards engaged](https://venturebeat.com/security/anthropic-browser-agent-hijacked-31-percent-before-safeguards-engaged) · venturebeat.com · notes 01, 11
- [OpenAI's red team plan: make ChatGPT Agent an AI fortress](https://venturebeat.com/security/openais-red-team-plan-make-chatgpt-agent-an-ai-fortress/) · venturebeat.com · note 11

### Case studies written up by someone else (19)

- [Intercom Claude Platform (API) case study](https://www.anthropic.com/customers/intercom) · anthropic.com · note 06
- [How Uber evaluates AI agents at production scale](https://arize.com/blog/how-uber-evaluates-ai-agents-at-production-scale/) · arize.com · note 06
- [How Box defines launch readiness with evals](https://www.braintrust.dev/customers/box) · braintrust.dev · note 06
- [How Dropbox built an evaluation pipeline for AI search](https://www.braintrust.dev/blog/dropbox) · braintrust.dev · note 06
- [How Hebbia evals long-horizon agents for finance teams](https://www.braintrust.dev/customers/hebbia) · braintrust.dev · note 06
- [How Notion evaluates AI at scale across 70 engineers](https://www.braintrust.dev/blog/notion) · braintrust.dev · note 06
- [How six teams evaluate new models](https://claude.com/resources/articles/how-teams-evaluate-new-models) · claude.com · note 05
- [Working at the frontier: How Cognition trusts Claude Fable 5 to work through the night](https://claude.com/blog/working-at-the-frontier-how-cognition-trusts-claude-fable-5-to-work-through-the-night) · claude.com · note 05
- [DoorDash Builds LLM Conversation Simulator to Test Customer Support Chatbots at Scale](https://www.infoq.com/news/2026/03/doordash-llm-chatbot-simulator/) · infoq.com · note 06
- [The AI Eval Process for Figma's AI Product](https://review.firstround.com/figma-ai-eval-process) · review.firstround.com · note 06
- [Zed's Anant Goel on evals, agent context, and the limits of git](https://workos.com/blog/zed-anant-goel-evals-agent-context-aie-2026) · workos.com · note 05
- [Booking.com: AI Agent Evaluation Framework for Travel and Accommodation Platform](https://www.zenml.io/llmops-database/ai-agent-evaluation-framework-for-travel-and-accommodation-platform) · zenml.io · note 06
- [Booking.com: LLM-as-a-Judge Framework for Automated LLM Evaluation at Scale](https://www.zenml.io/llmops-database/llm-as-a-judge-framework-for-automated-llm-evaluation-at-scale) · zenml.io · note 06
- [DoorDash: Scalable Evaluation Harness for Multi-Agent Conversational AI System](https://www.zenml.io/llmops-database/scalable-evaluation-harness-for-multi-agent-conversational-ai-system) · zenml.io · note 06
- [LinkedIn: Building an Enterprise-Grade AI Agent for Recruiting at Scale](https://www.zenml.io/llmops-database/building-an-enterprise-grade-ai-agent-for-recruiting-at-scale) · zenml.io · note 06
- [Lyft: Building Production-Grade Evaluation Systems for Customer Support AI Agents](https://www.zenml.io/llmops-database/building-production-grade-evaluation-systems-for-customer-support-ai-agents) · zenml.io · note 06
- [Notion: Building a Scalable AI Feature Evaluation System](https://www.zenml.io/llmops-database/building-a-scalable-ai-feature-evaluation-system) · zenml.io · note 06
- [Ramp: Agentic Workflow Automation for Financial Operations](https://www.zenml.io/llmops-database/building-production-scale-ai-agents-for-financial-automation) · zenml.io · note 06
- [Shopify: Building and Evaluating Sidekick: A Production Agent for E-commerce Merchants](https://www.zenml.io/llmops-database/building-and-evaluating-sidekick-a-production-agent-for-e-commerce-merchants) · zenml.io · note 06

## Neither

### Documentation and guides (103)

- [ADK: evaluate](https://adk.dev/evaluate/) · adk.dev · note 03
- [ADK: evaluation criteria](https://adk.dev/evaluate/criteria/) · adk.dev · note 03
- [ADK: user simulation](https://adk.dev/evaluate/user-sim/) · adk.dev · notes 03, 12
- [Agent Evaluation in NVIDIA NeMo Agent Toolkit — NVIDIA NeMo Agent Toolkit (1.9)](https://archive.docs.nvidia.com/nemo/agent-toolkit/1.9/improve-workflows/evaluate.html) · archive.docs.nvidia.com · note 04
- [Profiling and Performance Monitoring of NVIDIA NeMo Agent Toolkit Workflows — NVIDIA NeMo Agent Toolkit (1.9)](https://archive.docs.nvidia.com/nemo/agent-toolkit/1.9/improve-workflows/profiler.html) · archive.docs.nvidia.com · note 04
- [Evaluate Production Traffic](https://arize.com/docs/ax/learn/courses/ai-engineering-loop/evaluate/production-traffic) · arize.com · note 13
- [Phoenix cookbook: trace-level evaluation](https://arize.com/docs/phoenix/cookbook/evaluation/trace-level-evaluation) · arize.com · note 08
- [Braintrust: advanced eval techniques](https://www.braintrust.dev/docs/evaluate/advanced-evaluations.md) · braintrust.dev · note 08
- [Braintrust: run experiments in CI/CD](https://www.braintrust.dev/docs/evaluate/run-in-ci.md) · braintrust.dev · note 08
- [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals.md) · code.claude.com · notes 01, 08
- [Evaluate Agent Trajectories Effectively](https://www.comet.com/docs/opik/evaluation/advanced/evaluate_agent_trajectory) · comet.com · note 08
- [Introduction to LLM Evaluation Metrics](https://deepeval.com/docs/metrics-introduction) · deepeval.com · note 08
- [Building resilient prompts using an evaluation flywheel](https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel) · developers.openai.com · notes 02, 13
- [Evaluate agent traces](https://developers.openai.com/api/docs/guides/trace-grading) · developers.openai.com · note 02
- [Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals) · developers.openai.com · notes 02, 08, 09
- [Evaluate one plugin across model harnesses](https://developers.openai.com/cookbook/examples/partners/harness_aware_plugin_evals/harness_aware_plugin_evals.md) · developers.openai.com · note 02
- [Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices.md) · developers.openai.com · note 02
- [Find recurring handoff patterns in agent traces](https://developers.openai.com/cookbook/examples/partners/macro_evals_for_agentic_systems/macro_evals_for_agentic_systems.md) · developers.openai.com · note 02
- [OpenAI API deprecations](https://developers.openai.com/api/docs/deprecations.md) · developers.openai.com · note 02
- [OpenAI API: graders](https://developers.openai.com/api/docs/guides/graders.md) · developers.openai.com · note 02
- [OpenAI Cookbook: evals](https://developers.openai.com/cookbook/topic/evals) · developers.openai.com · note 02
- [Replay an agent evaluation](https://developers.openai.com/cookbook/examples/agents_sdk/agent_improvement/readme.md) · developers.openai.com · note 02
- [Turn agent feedback into regression tests for Codex](https://developers.openai.com/cookbook/examples/agents_sdk/agent_improvement_loop.md) · developers.openai.com · note 02
- [Verify an OpenAI Evals migration to Promptfoo](https://developers.openai.com/cookbook/examples/evaluation/moving-from-openai-evals-to-promptfoo.md) · developers.openai.com · note 02
- [Amazon Nova Act AI Service Cards](https://docs.aws.amazon.com/ai/responsible-ai/nova-act/overview.html) · docs.aws.amazon.com · note 04
- [Dataset generation - Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/dataset-generation.html) · docs.aws.amazon.com · note 04
- [Evaluate agent performance with Amazon Bedrock AgentCore Evaluations - Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/evaluations.html) · docs.aws.amazon.com · note 04
- [Evaluation types - Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/evaluations-types.html) · docs.aws.amazon.com · note 04
- [Insight evaluators - Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/insight-evaluators.html) · docs.aws.amazon.com · note 04
- [Prompt templates - Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/prompt-templates-builtin.html) · docs.aws.amazon.com · note 04
- [Simulation - Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/simulation.html) · docs.aws.amazon.com · note 04
- [Skill evaluators - Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/skill-evaluators.html) · docs.aws.amazon.com · note 04
- [Third-party evaluators - Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/third-party-evaluators.html) · docs.aws.amazon.com · note 04
- [Interpret evaluation results](https://docs.braintrust.dev/guides/experiments/interpret) · docs.braintrust.dev · note 08
- [Details for managed rubric-based metrics](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/rubric-metric-details) · docs.cloud.google.com · note 03
- [Evaluate Gen AI agents](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/evaluation-agents) · docs.cloud.google.com · notes 03, 09
- [Align LLM judges with human feedback](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/align-judges) · docs.databricks.com · note 04
- [Evaluate and improve](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/) · docs.databricks.com · note 04
- [Evaluate conversations](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/evaluate-conversations) · docs.databricks.com · note 04
- [Set up production monitoring](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/production-monitoring) · docs.databricks.com · note 04
- [Harbor: ATIF](https://docs.harborframework.com/agents/atif.md) · docs.harborframework.com · note 08
- [Harbor: Core concepts](https://docs.harborframework.com/core-concepts/index.md) · docs.harborframework.com · note 08
- [Harbor: documentation home](https://docs.harborframework.com/) · docs.harborframework.com · note 08
- [Harbor: Error classification](https://docs.harborframework.com/jobs/error-classification.md) · docs.harborframework.com · note 08
- [Harbor: Motivation & design](https://docs.harborframework.com/rewardkit/motivation-and-design.md) · docs.harborframework.com · note 08
- [Harbor: Overview](https://docs.harborframework.com/tasks/overview.md) · docs.harborframework.com · note 08
- [Harbor: Record & Replay](https://docs.harborframework.com/jobs/record-and-replay.md) · docs.harborframework.com · note 08
- [Harbor: Regrade](https://docs.harborframework.com/jobs/regrade.md) · docs.harborframework.com · note 08
- [Harbor: Run a job](https://docs.harborframework.com/jobs/run-a-job.md) · docs.harborframework.com · note 08
- [Harbor: Verifier](https://docs.harborframework.com/tasks/verifier.md) · docs.harborframework.com · note 08
- [Harbor: View job results](https://docs.harborframework.com/results/view-job-results.md) · docs.harborframework.com · note 08
- [Discover usage patterns and failure modes with Insights - Docs by LangChain](https://docs.langchain.com/langsmith/insights) · docs.langchain.com · note 13
- [How to evaluate your agent with trajectory evaluations - Docs by LangChain](https://docs.langchain.com/langsmith/trajectory-evals) · docs.langchain.com · notes 08, 09
- [Integration testing - Docs by LangChain](https://docs.langchain.com/oss/langchain/test/integration-testing) · docs.langchain.com · note 08
- [Set up multi-turn online evaluators - Docs by LangChain](https://docs.langchain.com/langsmith/online-evaluations-multi-turn) · docs.langchain.com · note 08
- [NeMo Evaluator: CI regression](https://docs.nvidia.com/nemo/evaluator/0.3.0/deployment/ci-regression.html) · docs.nvidia.com · note 13 · **page not found**
- [Agentic or Tool use](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/agents/) · docs.ragas.io · note 08
- [Evaluations & Metrics](https://docs.stagehand.dev/v3/basics/evals.md) · docs.stagehand.dev · note 12
- [Analysis Plans - Docent](https://docs.transluce.org/analysis/docent-agent) · docs.transluce.org · note 13
- [Rubric Refinement - Docent](https://docs.transluce.org/analysis/rubrics/refinement) · docs.transluce.org · note 13
- [Welcome to Docent - Docent](https://docs.transluce.org/) · docs.transluce.org · notes 08, 09
- [Evaluations overview](https://docs.wandb.ai/weave/guides/core-types/evaluations) · docs.wandb.ai · note 08
- [Benchmark Reviews documentation – Methodology](https://epoch.ai/data/benchmark-reviews-documentation/methodology) · epoch.ai · note 07
- [Inspect: agent Bridge](https://inspect.aisi.org.uk/agent-bridge.html) · inspect.aisi.org.uk · note 08
- [Inspect: caching](https://inspect.aisi.org.uk/caching.html) · inspect.aisi.org.uk · note 08
- [Inspect: early stopping](https://inspect.aisi.org.uk/early-stopping.html.md) · inspect.aisi.org.uk · note 08
- [Inspect: eval sets](https://inspect.aisi.org.uk/eval-sets.html) · inspect.aisi.org.uk · note 08
- [Inspect: handling errors](https://inspect.aisi.org.uk/handling-errors.html) · inspect.aisi.org.uk · notes 08, 10
- [Inspect: home](https://inspect.aisi.org.uk/) · inspect.aisi.org.uk · note 08
- [Inspect: log Files](https://inspect.aisi.org.uk/eval-logs.html) · inspect.aisi.org.uk · note 08
- [Inspect: log viewer](https://inspect.aisi.org.uk/log-viewer.html) · inspect.aisi.org.uk · note 08
- [Inspect: model Grading](https://inspect.aisi.org.uk/model-graded.html.md) · inspect.aisi.org.uk · note 08
- [Inspect: sandboxing](https://inspect.aisi.org.uk/sandboxing.html.md) · inspect.aisi.org.uk · note 08
- [Inspect: scorers](https://inspect.aisi.org.uk/scorers.html) · inspect.aisi.org.uk · note 08
- [Inspect: scoring metrics](https://inspect.aisi.org.uk/metrics.html) · inspect.aisi.org.uk · notes 08, 10
- [Inspect: scoring policy](https://inspect.aisi.org.uk/scoring-policy.html) · inspect.aisi.org.uk · note 10
- [Inspect: setting Limits](https://inspect.aisi.org.uk/setting-limits.html.md) · inspect.aisi.org.uk · note 08
- [Inspect: tool Approval](https://inspect.aisi.org.uk/approval.html.md) · inspect.aisi.org.uk · note 08
- [Jules changelog](https://jules.google/docs/changelog) · jules.google · note 03
- [Evaluation of LLM Applications](https://langfuse.com/docs/evaluation/overview) · langfuse.com · note 08
- [Agent Evaluators for Generative AI - Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/agent-evaluators) · learn.microsoft.com · note 03
- [AI Red Teaming Agent - Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/ai-red-teaming-agent) · learn.microsoft.com · note 03
- [Convert agent traces into evaluation datasets - Microsoft Foundry](https://learn.microsoft.com/en-au/AZURE/foundry/observability/how-to/traces-to-dataset) · learn.microsoft.com · note 13
- [Defend against indirect prompt injection attacks](https://learn.microsoft.com/en-gb/security/zero-trust/sfi/defend-indirect-prompt-injection) · learn.microsoft.com · note 11
- [Evaluation Cluster Analysis - Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cluster-analysis) · learn.microsoft.com · note 03
- [Microsoft Agent Framework: evaluation](https://learn.microsoft.com/en-us/agent-framework/agents/evaluation) · learn.microsoft.com · note 03
- [Monitor agents with the Agent Monitoring Dashboard - Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard) · learn.microsoft.com · note 03
- [Observability in Generative AI - Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/observability) · learn.microsoft.com · note 03
- [Set up continuous and scheduled evaluation for agents - Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/continuous-scheduled-evaluation) · learn.microsoft.com · note 03
- [CyberSecEval 4: introduction](https://meta-llama.github.io/PurpleLlama/CyberSecEval/docs/intro) · meta-llama.github.io · note 11
- [LLM and Agent Evaluation](https://mlflow.org/docs/latest/genai/eval-monitor/) · mlflow.org · note 08
- [OpenAI Agents SDK: tracing](https://openai.github.io/openai-agents-python/tracing/) · openai.github.io · note 02
- [Moved: Generative AI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) · opentelemetry.io · note 13
- [Define outcomes](https://platform.claude.com/docs/en/managed-agents/define-outcomes) · platform.claude.com · note 01
- [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) · platform.claude.com · note 01
- [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) · platform.claude.com · note 01
- [Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise) · platform.claude.com · note 01
- [Assertions and Metrics - LLM Output Validation](https://www.promptfoo.dev/docs/configuration/expected-outputs/) · promptfoo.dev · note 08
- [Agentic Evaluators](https://pydantic.dev/docs/ai/evals/evaluators/agentic/) · pydantic.dev · note 09
- [Pydantic Evals](https://pydantic.dev/docs/ai/evals/evals/) · pydantic.dev · note 08
- [Agent Evaluation in NVIDIA NeMo Agent Toolkit](https://raw.githubusercontent.com/NVIDIA/NeMo-Agent-Toolkit/develop/docs/source/improve-workflows/evaluate.md) · raw.githubusercontent.com · note 04
- [WebArena-Verified: quick start](https://servicenow.github.io/webarena-verified/latest/) · servicenow.github.io · note 07
- [Pattern: model swaps](https://tonyx1998.github.io/modern-ai-engineer-guide/docs/patterns/pattern-model-swaps) · tonyx1998.github.io · note 13 · **page not found**

### Code, packages and tools (25)

- [LangSmith Insights Agent (unofficial gist)](https://gist.github.com/Dowwie/1dada92c45f80c472c667bb6c99e0e59) · gist.github.com · note 13
- [aavetis/PRarena](https://github.com/aavetis/PRarena) · github.com · note 05
- [ai-evals-course/judgy](https://github.com/ai-evals-course/judgy) · github.com · note 09
- [amazon-agi/tau2-bench-verified](https://github.com/amazon-agi/tau2-bench-verified) · github.com · note 07
- [anthropic-experimental/agentic-misalignment](https://github.com/anthropic-experimental/agentic-misalignment) · github.com · note 01
- [beyhangl/evalcraft](https://github.com/beyhangl/evalcraft) · github.com · note 10
- [harbor-framework/terminal-bench-2-1](https://github.com/harbor-framework/terminal-bench-2-1) · github.com · note 07
- [karpathy/autoresearch](https://github.com/karpathy/autoresearch) · github.com · note 13
- [open-telemetry/semantic-conventions-genai](https://github.com/open-telemetry/semantic-conventions-genai) · github.com · note 13
- [open-telemetry/semantic-conventions-genai (docs)](https://github.com/open-telemetry/semantic-conventions-genai/tree/main/docs) · github.com · note 13
- [open-telemetry/semantic-conventions-genai (evaluation)](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/evaluation.md) · github.com · note 13
- [safety-research/bloom](https://github.com/safety-research/bloom) · github.com · note 01
- [safety-research/petri](https://github.com/safety-research/petri) · github.com · note 01
- [ServiceNow/webarena-verified](https://github.com/ServiceNow/webarena-verified) · github.com · note 12
- [sierra-research/tau-bench](https://github.com/sierra-research/tau-bench) · github.com · note 12
- [UKGovernmentBEIS/inspect_ai (releases)](https://github.com/UKGovernmentBEIS/inspect_ai/releases) · github.com · note 08
- [about.py · OpenHands/openhands-index at main](https://huggingface.co/spaces/OpenHands/openhands-index/blob/main/about.py) · huggingface.co · note 05
- [Inspect Scout](https://meridianlabs-ai.github.io/inspect_scout/) · meridianlabs-ai.github.io · note 08
- [browsergym-workarena (PyPI)](https://pypi.org/project/browsergym-workarena/) · pypi.org · note 04
- [coding-agent-vcr (PyPI)](https://pypi.org/project/coding-agent-vcr/) · pypi.org · note 13
- [errorbars (PyPI)](https://pypi.org/project/errorbars/) · pypi.org · note 07
- [harbor (PyPI)](https://pypi.org/project/harbor/0.2.0/) · pypi.org · note 08
- [strands-agents-evals (PyPI)](https://pypi.org/project/strands-agents-evals/) · pypi.org · note 04
- [TraceOps (PyPI)](https://pypi.org/project/TraceOps/) · pypi.org · note 13
- [Vivaria](https://vivaria.metr.org/) · vivaria.metr.org · note 08

### Leaderboards and benchmark pages (19)

- [Devin Coding Agent Profile](https://amplifying.ai/coding-agents/devin) · amplifying.ai · note 05
- [Browser Use agent benchmarks](https://browser-use.com/benchmarks/agents) · browser-use.com · note 12
- [Aider Polyglot](https://epoch.ai/benchmarks/aider-polyglot) · epoch.ai · note 05
- [Benchmark Reviews](https://epoch.ai/benchmarks/reviews) · epoch.ai · note 07
- [OSWorld 2.1 – Benchmark review](https://epoch.ai/benchmarks/osworld-2-1/review) · epoch.ai · note 07
- [SWE-Bench Pro – Benchmark review](https://epoch.ai/benchmarks/swe-bench-pro/review) · epoch.ai · note 07
- [SWE-bench Verified – Benchmark review](https://epoch.ai/benchmarks/swe-bench-verified/review) · epoch.ai · note 07
- [Terminal-Bench 4.0.0 – Benchmark review](https://epoch.ai/benchmarks/terminal-bench-4/review) · epoch.ai · note 07
- [Vending-Bench 2 – Benchmark review](https://epoch.ai/benchmarks/vending-bench-2/review) · epoch.ai · notes 07, 12
- [SWE-bench_Verified_mini](https://evalscope.readthedocs.io/en/latest/benchmarks/swe_bench_verified_mini.html) · evalscope.readthedocs.io · note 10
- [Berkeley Function Calling Leaderboard (BFCL) V4](https://gorilla.cs.berkeley.edu/leaderboard.html) · gorilla.cs.berkeley.edu · note 12
- [HAL: CORE-Bench Hard Leaderboard](https://hal.cs.princeton.edu/corebench_hard) · hal.cs.princeton.edu · note 07
- [HAL: SWE-bench Verified Mini Leaderboard](https://hal.cs.princeton.edu/swebench_verified_mini) · hal.cs.princeton.edu · note 10
- [Task-Completion Time Horizons of Frontier AI Models](https://metr.org/time-horizons/) · metr.org · note 10
- [PersonalAgentBench](https://www.micro1.ai/personal-agent-bench) · micro1.ai · note 06
- [AgentX AgentBeats Competition](https://rdi.berkeley.edu/agentx-agentbeats) · rdi.berkeley.edu · note 08
- [Remote Labor Index (RLI)](https://scale.com/leaderboard/rli) · scale.com · note 07
- [SWE-bench bash-only leaderboard](https://swebench.com/bash-only.html) · swebench.com · note 05 · **page not found**
- [CyberSecEval 4: Advanced Cybersecurity Evaluation Benchmarks](https://ukgovernmentbeis.github.io/inspect_evals/evals/cyberseceval_4/index.html) · ukgovernmentbeis.github.io · note 04

### Talks, courses and transcripts (10)

- [Continuous evals in CI · The AI-native SDLC playbook · Claude Academy](https://academy.claude.com/courses/ai-native-sdlc-playbook/continuous-evals-in-ci) · academy.claude.com · note 13
- [CI in the Era of AI: From Unit Tests to Stochastic Evals](https://ai.engineer/talks/ci-in-the-era-of-ai-from-unit-tests-to-stochastic-evals) · ai.engineer · note 05
- [Evals for subjective, stateful agents](https://claude.com/code-with-claude/session/sf-ext-evals-for-subjective-stateful-agents) · claude.com · note 13
- [Evaluating and improving Replit Agent at scale](https://claude.com/code-with-claude/session/sf-evaluating-and-improving-replit-agent-at-scale) · claude.com · note 13
- [Capturing user signals](https://langfuse.com/academy/monitoring/capturing-signals) · langfuse.com · note 13
- [Turning Fails into Features: Zapier’s Hard-Won Eval Lessons — Rafal Willinski, Vitor Balocco, Zapier](https://lawwu.github.io/transcripts/blrovBxxN9o.html) · lawwu.github.io · note 06
- [OpenAI DevDay 2026](https://openai.com/devday/content/) · openai.com · note 02
- [HAL lightning talk (slides)](https://peterkirgis.github.io/files/hal_lightning_talk.pdf) · peterkirgis.github.io · note 07
- [Hamel Husain and Shreya Shankar on evals (transcript)](https://transcripts-wiki-7ve.pages.dev/transcripts/hamel-husain-and-shreya-shankar-on-evals) · transcripts-wiki-7ve.pages.dev · note 13 · **page not found**
- [Build Evals That Actually Matter - Nick Ung & Akshay Sharma, Lyft](https://www.youtube.com/watch?v=3z2uT5aDx_Y) · youtube.com · note 06
