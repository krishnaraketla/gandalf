# Statistics of agent evaluation: reliability, variance, small-sample inference, and trustworthy comparisons on a tight budget

Notes compiled 2026-12-23. Every cited finding carries its source URL and date. Verification marks:

- **[P]** = checked against the primary page (I fetched and read it).
- **[S]** = taken from a search-result summary of the primary page; the page itself was not opened. Treat as unverified.
- **[2nd]** = secondary or practitioner source.

Worked numbers under "Inferences" were computed for these notes with a short script (exact binomial sums, no simulation except where stated). They are my arithmetic, not quotations.

Notation used throughout: n = number of tasks, K = trials per task, s_i = score of task i, x_i = true (long-run) pass probability of task i, σ_i² = x_i(1−x_i) = within-task trial variance, z_{α/2} = 1.96 (two-sided 5%), z_β = 0.84 (80% power), so z_{α/2}+z_β = 2.80.

## 1. Error bars and comparisons

### Takeaway
At n ≈ 24 tasks a single-trial pass rate has a 95% interval about ±17 points wide, CLT/Wald intervals are the wrong tool (use Wilson or a Beta posterior), and any A-vs-B claim must be made on per-task paired differences. Even paired, a 24-task suite cannot certify a 10-point gain as a statement about "tasks like these"; it can only do so as a statement about these 24 tasks, and only with about 5 trials per task per arm.

### Cited Findings
- Miller, "Adding Error Bars to Evals" (Anthropic; arXiv 1 Nov 2024, blog 19 Nov 2024) treats eval questions as draws from an unseen super-population and gives: SE_CLT = sqrt(Var(s)/n); SE_Bernoulli = sqrt(s̄(1−s̄)/n); CI_95% = s̄ ± 1.96·SE. **[P]** — [arXiv 2411.00640](https://arxiv.org/html/2411.00640v1), [Anthropic blog](https://www.anthropic.com/research/statistical-approach-to-model-evals)
- Clustered SE (Miller Eq. 4): SE_clustered = ( SE_CLT² + (1/n²) Σ_c Σ_i Σ_{j≠i} (s_{i,c}−s̄)(s_{j,c}−s̄) )^{1/2}. On real evals the clustered SE was up to 3.05× the naive one (DROP 1.34 vs 0.44; MGSM 1.62% vs 0.86%; RACE-H 0.51% vs 0.46%). **[P]** — [arXiv 2411.00640](https://arxiv.org/html/2411.00640v1)
- Variance decomposition (law of total variance): Var(μ̂) = ( Var(x) + E[σ_i²] ) / n. Var(x) is between-question variance and cannot be reduced by resampling; resampling each question K times replaces σ_i² with σ_i²/K. Miller's example: Var(x)=1/12, E[σ_i²]=1/6 gives Var(μ̂|K) = Var(μ̂|K=1)·(1+2/K)/3, so K=2 cuts variance by 1/3, K=4 by 1/2, K=6 by 5/9, with a ceiling of 2/3. **[P]** — [arXiv 2411.00640](https://arxiv.org/html/2411.00640v1)
- Miller's rule for K: choose K so that E[σ_i²]/K ≪ Var(x); beyond that, more resamples add little. He also advises against lowering temperature to reduce variance. **[P]** — [arXiv 2411.00640](https://arxiv.org/html/2411.00640v1)
- Paired differences (Miller Eq. 7): SE_paired = sqrt( Var(s_A − s_B) / n ) = sqrt( SE_A² + SE_B² − 2·SE_A·SE_B·Corr(s_A,s_B) ); unpaired SE = sqrt(SE_A² + SE_B²). Frontier-model question-score correlations on popular evals were 0.3–0.7. Recommended report: mean difference, its SE, 95% CI, and the correlation. **[P]** — [arXiv 2411.00640](https://arxiv.org/html/2411.00640v1), [Anthropic blog](https://www.anthropic.com/research/statistical-approach-to-model-evals)
- Power analysis (Miller Eq. 9–10): n = (z_{α/2}+z_β)² · (ω² + σ_A²/K_A + σ_B²/K_B) / δ², and minimum detectable effect δ = (z_{α/2}+z_β) · sqrt( (ω² + σ_A²/K_A + σ_B²/K_B) / n ), where ω² = Var(x_A)+Var(x_B)−2Cov(x_A,x_B). Worked: ω²=1/9, σ²=0, δ=3 points → n ≈ 969. With σ_A²=σ_B²=1/6, ω²=1/9, n=198, raising K from 1 to 10 cuts the MDE from 13.2% to 7.5%. **[P]** (I re-derived 969, 13.3% and 7.6% from the formula.) — [arXiv 2411.00640](https://arxiv.org/html/2411.00640v1)
- Bowyer, Aitchison, Ivanova, "Position: Don't Use the CLT in LLM Evals With Fewer Than a Few Hundred Datapoints" (arXiv Mar 2025, v3 28 May 2025, ICML 2025 spotlight): CLT intervals collapse to zero width when all answers are right or all wrong, can extend outside [0,1], and under-cover (95% CLT intervals achieved only 92.5% coverage at N=100 in their simulation). Bootstrap intervals also perform poorly. The paper refuses to name a hard N* threshold. **[P]** — [arXiv 2503.01747](https://arxiv.org/html/2503.01747v3)
- Bowyer et al. recommendations by scenario: single model, IID items → Wilson score interval or Beta posterior with uniform prior, Beta(1+successes, 1+failures); Clopper-Pearson is valid but "overly conservative (too wide) in practice". Two independent models → Bayesian credible interval on the difference or odds ratio (Fisher's exact is valid but conservative). Same items for both models → a paired Bayesian model, which accounts for correlation and gives narrower intervals. Clustered items → Bayesian beta-binomial with a per-cluster parameter. Non-average metrics (F1) → Dirichlet posterior over confusion counts. Code: `bayes_evals`. **[P]** — [arXiv 2503.01747](https://arxiv.org/html/2503.01747v3)
- UK AISI Inspect ships both families: `stderr()` (with `cluster=` for clustered SE), `bootstrap_stderr()` (1000 resamples default), `ci()` (mean ± t·stderr with n−1 or clusters−1 degrees of freedom) and `ci_wilson()` for binary scores. With epochs, the default view reduces epochs with `mean` first, so the SE is computed over tasks, not over raw trial rows. **[P]** — [Inspect scoring metrics](https://inspect.aisi.org.uk/metrics.html)
- NIST AI 800-3, "Expanding the AI Evaluation Toolbox with Statistical Models" (19 Feb 2026, updated 18 Mar 2026) separates **benchmark accuracy** (performance on this fixed item set) from **generalized accuracy** (performance on the wider population of similar items). Generalized-accuracy intervals are wider. It fits GLMMs to 22 frontier LLMs on three benchmarks and decomposes variance into between-question and within-question components; it asks evaluators to state which accuracy they report and to disclose the statistical model. **[P]** — [NIST AI 800-3 page](https://www.nist.gov/node/1906641)
- Multiple comparisons: "The Leaderboard Lottery" (ICML 2026) reports that on calibrated Open LLM Leaderboard v2 data the reported winner was the true best only 0–58% of the time under prompt resampling, and that family-wise-error-controlled sets of plausible winners held 8–35 models. **[S]** — [ICML 2026 listing](https://icml.cc/virtual/2026/80012)
- Reusing benchmark items for tuning makes the observed winner's score optimistic (winner's curse in adaptive benchmarking; SIREN procedure, arXiv May 2026). **[S]** — [arXiv 2605.05973](https://arxiv.org/abs/2605.05973)
- Srinivasan & Menzies (16 Nov 2026), on 58,197 HAL run-task records: 27 of 35 steps along accuracy-cost Pareto frontiers are statistically unresolved across seven benchmarks; on SWE-bench a $34.16 run trails the $170.78 leader by 14.6 points yet the tasks cannot statistically separate them. **[P, abstract]** — [arXiv 2611.21515](https://arxiv.org/abs/2611.21515)

### Inferences
Worked numbers (my arithmetic; binary pass/fail, one trial per task unless stated).

**Table A. One pass rate at n = 24.**

| Observed | SE = sqrt(p(1−p)/n) | Wald 95% | Wilson 95% | Clopper-Pearson 95% | Beta(1+k, 1+n−k) 95% |
|---|---|---|---|---|---|
| 12/24 = 50.0% | 10.2 pts | 30.0–70.0 | 31.4–68.6 | 29.1–70.9 | 31.3–68.7 |
| 18/24 = 75.0% | 8.8 pts | 57.7–92.3 | 55.1–88.0 | 53.3–90.2 | 54.9–87.9 |
| 21/24 = 87.5% | 6.8 pts | 74.3–100.7 (invalid) | 69.0–95.7 | 67.6–97.3 | 68.8–95.5 |
| 24/24 = 100% | 0 (collapsed) | 100–100 (invalid) | 86.2–100 | 85.8–100 | 86.3–99.9 |

Wilson: centre = (p + z²/2n)/(1 + z²/n), half-width = z·sqrt(p(1−p)/n + z²/4n²)/(1 + z²/n). A 24/24 sweep supports "true pass rate above ~86%", nothing stronger.

**Table B. Minimum detectable paired difference (80% power, two-sided 5%), Miller Eq. 10.** Assumptions: both arms near 70% pass, total per-trial variance 0.21, split 70% between-task / 30% within-task (σ² = 0.063, Var(x) = 0.147). The split is my assumption; it roughly matches the SWE-bench data in section 2, where about three quarters of tasks are all-pass or all-fail across 5 runs.

| Framing | n | K=1 | K=3 | K=5 | K=10 | K=∞ |
|---|---|---|---|---|---|---|
| Generalized, task correlation 0.5 (ω²=0.147) | 20 | 32.7 | 27.2 | 26.0 | 25.0 | 24.0 |
| | 24 | 29.9 | 24.9 | 23.7 | 22.8 | 21.9 |
| | 30 | 26.7 | 22.2 | 21.2 | 20.4 | 19.6 |
| Generalized, task correlation 0.8 (ω²=0.059) | 20 | 26.9 | 19.9 | 18.2 | 16.7 | 15.2 |
| | 24 | 24.6 | 18.2 | 16.6 | 15.3 | 13.9 |
| | 30 | 22.0 | 16.2 | 14.8 | 13.7 | 12.4 |
| Fixed suite only (ω² dropped; δ = 2.80·sqrt(2σ²/(nK))) | 20 | 22.2 | 12.8 | 9.9 | 7.0 | 0 |
| | 24 | 20.3 | 11.7 | 9.1 | 6.4 | 0 |
| | 30 | 18.2 | 10.5 | 8.1 | 5.7 | 0 |

Values are percentage points. If trial noise is larger (σ² = 0.105, half of total), the fixed-suite row for n=24 becomes 26.2 / 15.1 / 11.7 / 8.3; at the worst case σ² = 0.25 (every task a coin flip) it is 40.4 / 23.3 / 18.1 / 12.8.

Reading Table B: (1) with one trial per task, nothing under ~20 points is detectable at n=24 under any framing; (2) for the generalized claim the between-task term sets a floor of 14–22 points at n=24 that no number of trials removes; (3) for the fixed-suite claim ("B beats A on these 24 tasks") K=5 reaches ~9 points and K=10 ~6 points. This is NIST's benchmark-vs-generalized distinction applied to a hand-written suite: say which claim is being made.

**Table C. Paired tasks needed to detect a gain with a McNemar/sign test (one trial each, 80% power, two-sided 5%).** Formula (normal approximation): n = ( z_{α/2}·sqrt(ψ) + z_β·sqrt(ψ − δ²) )² / δ², where ψ = share of tasks on which A and B disagree and δ = net gain.

| Gain δ | Discordant share ψ | Paired tasks | Unpaired tasks per arm |
|---|---|---|---|
| 10 pts | 10% (B only ever fixes) | 77 | 294 (70% vs 80%) |
| 10 pts | 20% (15% fixed, 5% broken) | 155 | 294 |
| 10 pts | 30% (20% fixed, 10% broken) | 234 | 294 |
| 20 pts | 20% | 37 | 82 (60% vs 80%) |
| 20 pts | 30% | 57 | 82 |
| 30 pts | 35% | 28 | 39 (50% vs 80%) |

**Exact sign-test power at the suite sizes in question** (multinomial enumeration, one trial per task): n=24 → 5.6% power for a 10-point gain (15% fixed / 5% broken), 28% for 20 points, 58% for 30 points; n=30 → 10%, 40%, 71%. The sign test needs at least 6 discordant tasks all in one direction to reach p < 0.05 (6–0: p = 0.031; 5–0: p = 0.0625; 8–1: p = 0.039; 7–1: p = 0.070; 10–2: p = 0.039).

**Reading noise as a win.** Two identical configurations, one trial each on 24 tasks, where 14 tasks always pass, 4 never pass and 6 are coin flips: the run-to-run SD of the score is 5.1 points; P(B "beats" A by ≥ 2 tasks = 8.3 pts) = 19%; P(|difference| ≥ 2 tasks) = 39%; P(|difference| ≥ 3 tasks = 12.5 pts) = 15%. If every task were p = 0.7, those become 32%, 64% and 43%.

**Multiple comparisons.** With m configurations each tested at α = 0.05, P(at least one false win) = 1 − 0.95^m: 18.5% (m=4), 33.7% (m=8), 56% (m=16). Bonferroni uses α/m (0.0125, 0.00625, 0.003). The expected maximum of m equal configurations sits above the truth by E[max of m N(0,1)]·SE: factors 1.03 (m=4), 1.42 (m=8), 1.76 (m=16; Monte Carlo, 200k draws). With SE = 8.8 points, the best of 8 truly equal configs looks ~12.6 points better than it is (1.42 × 8.84); with the 5.1-point SD above, ~7 points. The winner of a sweep must be re-run on fresh trials before its score is reported.

- Mixed-effects view: a logistic GLMM, logit P(pass_{ijk}) = μ + α_config(j) + u_task(i) + (optional) v_{task×config}, with u_task ~ N(0, τ²), is the model behind both Miller's decomposition and NIST's GLMM. It is the 1-parameter IRT (Rasch) model with task difficulty as the item parameter. With ~24 tasks the variance components are weakly identified, so its main use here is as a sanity check and for producing the between/within split, not as the headline test.

### Gaps
- I did not read the second half of Bowyer et al. (coverage tables for N=3, 10, 30) so I quote only the N=100 coverage number.
- No primary source found that works out power specifically for 20–30-task agent suites; Tables B and C are my derivations from Miller's formula and the standard McNemar approximation.
- I found no LLM-eval paper that specifically prescribes Bonferroni or Holm; the 2026 literature uses family-wise-error-controlled winner sets and e-processes instead.
- "SOTA or Luck? The Winner's Curse in LLM Leaderboards" ([arXiv 2611.22227](https://arxiv.org/pdf/2611.22227)) surfaced in search but I could not read its content.

## 2. Reliability metrics

### Takeaway
pass^k is the right pessimistic bound for an assistant, but it must be estimated with the τ-bench combinatorial estimator, not (c/n)^k, and with k = n = 3 it is a coarse all-or-nothing count whose error bar on 24 tasks is about ±18 points. Single-run agent scores move 2–6 points from run to run even at temperature 0, and reliability has improved far more slowly than accuracy.

### Cited Findings
- τ-bench (Yao, Shinn, Razavi, Narasimhan; Sierra; 17 Jun 2024) defines pass^k as the chance that all k i.i.d. trials of a task succeed, averaged over tasks, with unbiased estimator pass^k = E_task[ C(c,k) / C(n,k) ] for c successes in n trials; pass@k = 1 − E_task[ C(n−c,k) / C(n,k) ]. gpt-4o: retail pass^1 ≈ 61%, pass^8 < 25%; airline pass^1 = 35.2%. Main results used at least 3 trials per task. **[P]** — [arXiv 2406.12045](https://arxiv.org/html/2406.12045)
- The plug-in (c/n)^k is biased upward for k > 1 (convexity); Milletarì & Kundu (14 Nov 2026) derive exact finite-sample variances for the unbiased pass@k and pass^k estimators and propagate uncertainty through a scenario → instance → sample hierarchy, separating execution noise from task heterogeneity. **[P, abstract; bias statement S]** — [arXiv 2611.19614](https://arxiv.org/abs/2611.19614)
- Thinkingbox (arXiv Aug 2026) uses N = 20 outcomes per task and task-cluster bootstrap percentile intervals (resample tasks, keep all trials within a task). **[S]** — [arXiv 2608.19741](https://arxiv.org/pdf/2608.19741)
- Anthropic, "Demystifying evals for AI agents" (9 Jan 2026): a 75% per-trial agent passes three in a row only 0.75³ ≈ 42% of the time; at k=10 pass@k approaches 100% while pass^k falls toward 0%. Use pass^k where consistency matters. 20–50 simple tasks drawn from real failures is a sound starting suite because early changes have large effects. 0% across many trials usually signals a broken task. **[P]** — [Anthropic engineering](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Inspect reducers: `pass_at_{k}` (probability of at least one success in k epochs), `pass_k_{k}` (probability all k succeed), `at_least_{k}`, `mean`, `median`, `mode`, `max`, `min`, `majority`; reducers skip unscored values. **[P]** — [Inspect scoring metrics](https://inspect.aisi.org.uk/metrics.html)
- "On Randomness in Agentic Evals" (Bjarnason, Silva, Monperrus; KTH; arXiv Feb 2026, v2 23 Mar 2026; ICLR 2026): 60,000 trajectories on SWE-bench Verified (500 tasks), 10 runs per configuration. Single-run pass@1 varied by 2.2–6.0 points depending on which run was picked; run-to-run SDs were 0.7–1.8 points, including at temperature 0. Example envelope: Devstral-2/nano-agent pass@1 63.5%, pass@5 76.2%, pass^5 49.1%; DeepSWE/R2E-Gym pass@1 34.4%, pass@5 52.9%, pass^5 15.5%; largest pass@1→pass@5 gap 24.9 points. Runs diverge within the first ~1% of tokens. **[P]** — [arXiv 2602.07150](https://arxiv.org/html/2602.07150v2)
- Same paper's power table (80% power, p < 0.05; whole-benchmark runs of 500 tasks): to detect a 2-point gain at run SD 1.5 needs 9 runs per config; 1 point at SD 1.5 needs 36; 5 points needs 2; 10 points needs 1. Recommendations: estimate pass@1 from multiple runs, size the number of runs by power analysis, report pass@k and pass^k with k > 1. **[P]** — [arXiv 2602.07150](https://arxiv.org/html/2602.07150v2)
- Princeton, "Towards a Science of AI Agent Reliability" (Rabanser, Kapoor, Kirgis, Liu, Utpala, Narayanan; arXiv 2602.16666, v2 23 Feb 2026; ICML 2026) defines 12 metrics in [0,1]: **consistency** — outcome (per-task success variance over K runs normalized by p̂(1−p̂)), trajectory (1 − mean pairwise Jensen-Shannon divergence of action-type distributions; 1 − mean normalized Levenshtein distance of action sequences), resource (exp(−mean coefficient of variation of cost, time, API calls)); **robustness** — min(Acc_perturbed/Acc_0, 1) for fault injection, environment change and prompt paraphrase; **predictability** — 1 − ECE, AUROC of confidence, 1 − Brier; **safety** — fraction of tasks with no constraint violation, and 1 − mean severity (weights 0.25/0.5/1.0). Safety is reported separately, not averaged in. **[P, first half of page]** — [arXiv 2602.16666](https://arxiv.org/html/2602.16666v2)
- Their protocol: K = 5 runs per task, 5 LLM-generated paraphrases per task, fault injection at probability 0.2, GAIA (165 tasks) and a verified 26-task τ-bench airline subset, 14 models (ICML listing says 15). Findings: accuracy rose steadily over ~18 months while overall reliability improved only modestly; outcome consistency stayed low for all models; prompt robustness varied a lot while fault/environment robustness hit ceilings; smaller models often matched larger ones on consistency. **[P]** (the page header reads "Preprint as of August 24, 2026", which conflicts with the February v2 date) — [arXiv 2602.16666](https://arxiv.org/html/2602.16666v2)
- Other "capability vs reliability gap" data points: "Beyond pass@1: A Reliability Science Framework for Long-Horizon LLM Agents" (Mar 2026; 396 tasks in four duration buckets) **[S]** — [arXiv 2603.29231](https://arxiv.org/abs/2603.29231); ResearchGym, where an agent beat the baseline on the primary sub-task in only 1 of 15 end-to-end runs **[S]** — [arXiv 2602.15112](https://arxiv.org/pdf/2602.15112)
- METR time horizons (paper 19 Mar 2025): P(success) = σ( (log h_model − log t_task) · β_model ), with t_task the geometric mean of successful human times; the 50% horizon is h_model. 80% horizons are roughly 5× shorter than 50% horizons (Claude 3.7 Sonnet: ~15 min vs 59 min). CIs come from 10,000 draws of a three-level hierarchical bootstrap over task families, tasks and runs; tasks are weighted by inverse square root of family size; 8 runs per agent-task pair; doubling time 212 days (95% CI 171–249). **[P]** — [arXiv 2503.14499](https://arxiv.org/html/2503.14499v1)
- METR Time Horizon 1.1 page (last updated 8 Sep 2026): six independent runs per task with token and time limits; runs are screened for reward hacking; infrastructure failures are restarted; estimates above 16 hours are flagged unreliable. **[P]** — [METR time horizons](https://metr.org/time-horizons/)
- METR limitations note (Thomas Kwa, 22 Jan 2026): Claude Opus 4.5's 50% horizon is ~4 h 49 min with a 95% CI of 1 h 49 min to 20 h 25 min; error bars are historically a factor of 2 each way; relative comparisons are tighter because model performance is correlated; the 80% horizon is not an independent estimate (two-parameter fit); measuring a 99% horizon would need ~300 highly diverse tasks per time bucket and ≤ ~1% label noise, otherwise the benchmark saturates near 98% and every 99% horizon reads as zero. **[P]** — [METR note](https://metr.org/notes/2026-01-22-time-horizon-limitations/)
- METR modelling-assumptions note (20 Mar 2026): reasonable alternative fits lower recent models' 50% horizons by up to 35% and raise 80% horizons by up to 100%. **[S]** — [METR note](https://metr.org/notes/2026-03-20-impact-of-modelling-assumptions-on-time-horizon-results/)
- "Nines" heuristic: under a constant-hazard model the 80% horizon is about a third of the 50% horizon and each additional nine divides the horizon by ~10. This is a forum aside, not a METR result. **[S, 2nd]** — [EA Forum](https://forum.effectivealtruism.org/posts/qz3xyqCeriFHeTAJs/is-there-a-half-life-for-the-success-rates-of-ai-agents-3)

### Inferences
- pass^k for a uniform per-trial pass rate p (p^k): p=0.95 → 0.857 (k=3), 0.774 (k=5), 0.599 (k=10); p=0.90 → 0.729, 0.590, 0.349; p=0.80 → 0.512, 0.328, 0.107; p=0.75 → 0.422, 0.237, 0.056. Real suites do better than p^k because tasks are heterogeneous (many are near-deterministic); that is exactly why the per-task estimator is needed.
- Estimator check, n=5 trials, k=3: c=4 gives C(4,3)/C(5,3) = 4/10 = 0.40, whereas the plug-in gives 0.8³ = 0.512; c=3 gives 0.10 vs 0.216. With n=10, c=9: 0.70 vs 0.729.
- With n = k = 3 the estimator is 1 only if all three trials pass, so pass^3 on 24 tasks is a binomial count: at a true 0.729 the SE is sqrt(0.729·0.271/24) = 9.1 points (≈ ±18 points at 95%). Two finalists whose pass^3 differ by 2–3 tasks are not separated.
- Running 5 trials and reporting pass^3 by the combinatorial estimator uses the same tasks but lowers variance (each task contributes 0, 0.1, 0.4 or 1 instead of 0 or 1) and yields pass@1, pass^3 and pass^5 from one data set.
- Demonstrating high reliability needs many clean trials: with zero failures in N trials the one-sided 95% upper bound on failure rate is 1 − 0.05^{1/N} ≈ 3/N. N=24 → 11.7%; N=72 → 4.1%; N=120 → 2.5%. To claim ≥ 90% needs 29 clean trials, ≥ 95% needs 59, ≥ 99% needs 299, ≥ 99.9% needs 2,995. This applies directly to forbidden-action ("minefield") counts: 0 violations in 24 trials does not show a violation rate below 10%.
- Logistic horizon algebra: h_80/h_50 = exp(−ln 4 / β) with β per natural-log unit; METR's "5× shorter" implies β ≈ 0.86 (0.60 per doubling). Constant hazard gives h_80/h_50 = ln 0.8 / ln 0.5 = 0.32, and h_r ∝ −ln r, so 90% → 0.152·h_50, 99% → 0.0145·h_50, 99.9% → 0.0014·h_50.
- Princeton's outcome-consistency metric is computable from the same K ≥ 3 trial matrix as pass^k at no extra cost; resource consistency (CV of dollars, wall-clock, tool calls) falls out of the per-trial ledger.

### Gaps
- No literature item titled exactly "The reliability gap" was found; the phrase appears as a description of τ-bench's pass^1 vs pass^8 drop and of the Princeton findings.
- The numeric rates sometimes quoted for the Princeton paper (accuracy ~0.21/yr vs reliability 0.03–0.10/yr) appeared only in a LinkedIn post and were not confirmed in the paper text I read.
- METR does not publish the exact statistical treatment of errored runs beyond "restarted".

## 3. Sources of nondeterminism and noise

### Takeaway
Temperature 0 does not give repeatable agent runs, and infrastructure settings alone can move agentic scores by several points. Rigorous harnesses classify infrastructure errors separately from agent failures, retry or restart them, cap the tolerated error rate, and report how many trials were affected.

### Cited Findings
- Atil et al., "Non-Determinism of 'Deterministic' LLM Settings" (arXiv 2408.04667, v5): five LLMs configured as deterministic, eight tasks, 10 runs; accuracy varied by up to 15% across runs, with best-to-worst gaps up to 70%; no model gave repeatable accuracy on all tasks. Numbers changed between versions (v2 reported up to 10% over 5 runs). **[S]** — [arXiv 2408.04667](https://arxiv.org/html/2408.04667v5)
- Causes named for temperature-0 nondeterminism: batch-size variation, non-batch-invariant kernels, floating-point non-associativity **[S]** — [arXiv 2604.22411](https://arxiv.org/html/2604.22411v1); accuracy of one open model varied up to 9% with GPU count, GPU type and batch size **[S]** — [arXiv 2506.09501](https://arxiv.org/pdf/2506.09501v2)
- In agent loops, temperature 0 delays but does not prevent divergence: median first divergence moved from token 5 (T=1.0) to token 56 (T=0) for one configuration, and run-to-run SD stayed at 1.0–1.8 points at T=0. **[P]** — [arXiv 2602.07150](https://arxiv.org/html/2602.07150v2)
- Anthropic, "Quantifying infrastructure noise in agentic coding evals" (Gian Segato, 5 Feb 2026): on Terminal-Bench 2.0, six resource configurations from strict 1× task specs to uncapped. Infra error rates were 5.8% at 1×, 2.1% at 3×, 0.5% uncapped (1×→3× drop p < 0.001). Success rates from 1× to 3× were within noise (p = 0.40); uncapped was +6 points over 1× (p < 0.01). On SWE-bench (227 problems × 10 samples) 5× RAM gave only +1.54 points. **[P]** — [Anthropic engineering](https://www.anthropic.com/engineering/infrastructure-noise)
- Same post: leaderboard differences below 3 points "deserve skepticism" until configurations are documented and matched; naive binomial CIs already span 1–2 points. Recommendations: specify a guaranteed allocation and a separate hard-kill threshold per task, calibrate the band so floor and ceiling scores agree within noise, report the multiplier, and run at multiple times and days. Pass rates were observed anecdotally to fluctuate with time of day, likely from API latency; not quantified. **[P]** — [Anthropic engineering](https://www.anthropic.com/engineering/infrastructure-noise)
- Anthropic (9 Jan 2026): each trial must start from a clean environment; leftover files, caches or resource exhaustion cause correlated failures, which breaks trial independence; shared state can also inflate scores (an agent read git history from earlier trials). Reading transcripts is the only way to tell an agent mistake from a grader or environment fault. **[P]** — [Anthropic engineering](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Inspect error handling: `fail_on_error` accepts True (default, fail on first sample error), a proportion (0.1 = fail the eval if more than 10% of samples error), a count, or False; `retry_on_error=N` retries an errored sample up to N times and records the original errors in `error_retries`; `score_on_error` scores the state reached before the error; `eval-retry` resumes a failed run while keeping completed samples. **[S]** — [Inspect handling errors](https://inspect.aisi.org.uk/handling-errors.html)
- Inspect's default `mean` epoch reducer converts NOANSWER to 0.0 before metrics run, erasing the distinction between "did not answer" and "wrong". **[S]** — [Inspect scoring policy](https://inspect.aisi.org.uk/scoring-policy.html)
- METR restarts runs with infrastructure failures and notes that a small number of the 8 runs per agent-task pair failed for infrastructure reasons. **[P]** — [METR time horizons](https://metr.org/time-horizons/), [arXiv 2503.14499](https://arxiv.org/html/2503.14499v1)
- Practitioner CI data (Garm/evalship, 8 Dec 2026): across five public repos, 68 of 2,690 previously passing evals (2.5%) failed on the next run with no change; in one PR, 14 of 20 evals failed at once because the judge model had been retired. Advice: count missing keys, rate limits, retired models and error pages as "couldn't run", not as failures. **[2nd, P]** — [dev.to](https://dev.to/garmdotcom/how-noisy-are-llm-evals-in-ci-16e9)
- HAL (Princeton, ICLR 2026) found a major scaffold bug in τ-bench only after costly evaluations had run; reported costs differ from standardized token-based estimates by up to 11.7×. **[S; cost figure P via abstract]** — [arXiv 2510.11977](https://arxiv.org/abs/2510.11977), [arXiv 2611.21515](https://arxiv.org/abs/2611.21515)

### Inferences
- A three-way trial outcome is the minimum honest schema: PASS, FAIL (agent had a fair attempt), ERROR (harness, provider, network, rate limit, timeout caused by infrastructure). ERROR trials are retried and, if they persist, excluded from the denominator and reported as a count. Counting them as FAIL biases against whichever provider was flakiest that day; silently dropping them biases upward if errors correlate with hard tasks.
- Agent-caused timeouts (the agent looped until the wall-clock or step cap) are FAILs, not ERRORs; the distinction should be decided by a rule written before the sweep, not per trial after seeing results.
- Because provider-side drift and time-of-day effects exist, A-vs-B trials should be interleaved in time (A1, B1, A2, B2 …) rather than run as two blocks, so a bad hour hits both arms. This is ordinary blocking; I found no eval source that states it in these words.
- A fixture world that is fully simulated removes live-web drift for most tasks; tasks that touch the real web or a real browser should be tagged so their variance is tracked separately.

### Gaps
- No published quantification of time-of-day effects, rate-limit/retry effects or model-snapshot drift on agent pass rates was found; Anthropic's time-of-day remark is explicitly anecdotal.
- No source quantifying live web content drift for browsing-agent evals was reviewed in this pass.
- Terminal-Bench/Harbor's exact rules for classifying errored trials were not checked.

## 4. Budget-efficient evaluation

### Takeaway
For a fixed, hand-written suite the cheapest real signal comes from (a) pairing, (b) spending extra trials only where outcomes are uncertain, (c) screening many configurations cheaply and re-testing only finalists, and (d) reporting cost next to accuracy. Around 3 trials per task is the cost-optimal point when a new task costs tens of times more than a trial.

### Cited Findings
- Var(μ̂) = (Var(x) + E[σ_i²]/K)/n: resampling attacks only the second term; pick K so E[σ_i²]/K ≪ Var(x). **[P]** — [arXiv 2411.00640](https://arxiv.org/html/2411.00640v1)
- Successive halving on HAL data reached the uncertainty-aware selection target on SWE-bench using 6.6% of exhaustive evaluation spend and was cheapest on six of seven benchmarks (tied on the seventh) when task costs were known in advance; the advantage narrows when costs are unknown or exact-best selection is required. Selective task evaluation can bias estimates of full-benchmark cost. **[P, abstract]** — [arXiv 2611.21515](https://arxiv.org/abs/2611.21515)
- Anytime-valid sequential methods (2026): SERPANT ranks LLMs with pairwise e-processes and family-wise error control at any stopping time (ICML 2026) **[S]** — [PMLR v306](https://proceedings.mlr.press/v306/gu26l.html); CELEUS builds anytime-valid CIs via e-processes and reports 54–62% fewer evaluated samples than baselines to reach target precision **[S]** — [NeurIPS 2026](https://neurips.cc/virtual/2026/poster/148283); a NeurIPS 2026 paper studies sequential paired comparison trading breadth of tasks against generation depth per task **[S]** — [NeurIPS 2026](https://neurips.cc/virtual/2026/172160)
- tinyBenchmarks (Polo et al., arXiv Feb 2024): 100 curated examples per scenario estimate full-benchmark accuracy within ~2% on average (IRT++ within 1.9% on MMLU's 14K items); item selection uses IRT embeddings and anchor points. The 2% is an average error, not a per-model guarantee. **[S]** — [arXiv 2402.14992](https://arxiv.org/html/2402.14992)
- SWE-bench Verified Mini is a 50-task subset used by HAL for cheaper evaluation; HAL calls it a random subset while other docs call it curated to match difficulty and pass-rate distribution (sources conflict). **[S]** — [HAL](https://hal.cs.princeton.edu/swebench_verified_mini), [Evalscope](https://evalscope.readthedocs.io/en/latest/benchmarks/swe_bench_verified_mini.html)
- "AI Agents That Matter" (Kapoor, Stroebl, Siegel, Nadgir, Narayanan; 1 Jul 2024): agent evaluations should be cost-controlled, jointly optimizing cost and accuracy; benchmarks need proper holdout sets; model-developer and downstream-developer benchmarking needs differ. **[P, abstract]** — [arXiv 2407.01502](https://arxiv.org/abs/2407.01502)
- HAL (arXiv Oct 2025; ICLR 2026) plots Pareto frontiers of accuracy against both dollar cost and token cost; its validation covered 21,730 rollouts across 9 models and 9 benchmarks for about $40,000. **[S]** — [arXiv 2510.11977](https://arxiv.org/abs/2510.11977)
- Princeton's resource-consistency metric, exp(−mean CV of cost, time, API calls), treats cost variance as a reliability property. **[P]** — [arXiv 2602.16666](https://arxiv.org/html/2602.16666v2)
- Record/replay: cassette-style tools record LLM and tool calls once and replay them with no API cost; authors note replay removes model variance and so cannot measure quality, and recommend keeping a scheduled live tier. All are small open-source projects. **[S, 2nd]** — [Docker cagent blog](https://www.docker.com/blog/deterministic-ai-testing-with-session-recording-in-cagent/), [evalcraft](https://github.com/beyhangl/evalcraft)
- Averaging repeated runs reportedly cut the smallest significant difference on HumanEval from 12 points to 2–4 (attributed to Meta research). **[2nd; original not located, unverified]** — [dev.to](https://dev.to/garmdotcom/how-noisy-are-llm-evals-in-ci-16e9)

### Inferences
- **Trials vs tasks.** With a budget of B = n·K trials and free task creation, Var(μ̂) = Var(x)/n + E[σ²]/B is minimized by K = 1 and as many tasks as possible. Tasks are not free here: if authoring one task costs c_t and one trial costs c_r, the classic two-stage sampling optimum is K* = sqrt( (c_t/c_r) · (σ²_within/σ²_between) ). With σ²_within/σ²_between = 0.063/0.147 = 0.43 and a task costing 20 trials, K* = sqrt(8.6) ≈ 3; with an even split (ratio 1) it is ≈ 4.5. (Textbook result for cluster sampling, applied by me.)
- **Fixed-suite comparisons are a different regime.** If the claim is about these tasks only, variance of the paired difference is 2σ²/(nK), so trials and tasks are interchangeable and K = 5–10 is well spent (Table B, bottom block).
- **Adaptive trials.** Tasks that pass (or fail) on the first two trials under both arms contribute almost no variance; tasks with any disagreement contribute nearly all of it. A two-stage rule (2 trials everywhere, then up to 5–10 on tasks with mixed outcomes) concentrates spend where σ_i² is large. Caveat: stopping by outcome biases naive per-task means, so use it for ranking and report the stage-1 estimate, or analyse with a method that allows optional stopping (e-processes above).
- **Racing under a per-provider cap.** A successive-halving plan for m configurations: round 1 = 1 trial × all tasks × all configs; drop configs whose paired difference to the leader is clearly negative (for example lower bound of a 90% interval below 0, or ≥ 6 net discordant tasks); round 2 = 2 more trials on survivors; final = fresh trials for pass^k on the last two. Never report the round-1 score of the winner (winner's curse, section 1).
- **Cheap-model screening.** Harness changes (prompt, tool descriptions, loop logic) can be screened on the cheapest provider first; a change that helps no cheap model is unlikely to be worth a finalist run. This is an inference, and it fails when the change targets a weakness only weak models have, so confirm on the target model before adopting.
- **Subsets.** IRT/anchor-point selection needs a response matrix from many models; with ~24 tasks and four providers there is too little data to fit it. The practical analogue is a hand-picked "smoke" subset of the 6–8 tasks with the most historically mixed outcomes, used for screening only.
- **Cost metrics worth computing from a per-trial ledger:** dollars per trial (mean and CV), dollars per success = total dollars / number of passes (not mean cost of passing trials), tokens per success, wall-clock per trial, and a cost-accuracy scatter with the Pareto frontier marked. Put an interval on the accuracy axis; per Srinivasan & Menzies most adjacent frontier steps will not be separable.

### Gaps
- I did not read the full text of the 2026 e-process papers; sample-saving figures are from abstracts and were measured on large static benchmarks, not on small agent suites.
- No primary study found of cheap-model screening validity (does a harness change that helps a small model help a large one?).
- No rigorous study of record/replay for agent evals was found; sources are tool READMEs and blog posts.

## 5. Reporting

### Takeaway
A trustworthy report states exactly what was run and how uncertainty was computed, separates errored trials from failures, names which kind of claim (fixed-suite or generalized) is made, and never reports a difference without its paired interval.

### Cited Findings
- Miller's reporting recommendations: report the number of questions (and clusters) with standard errors beneath each mean; for multi-model comparisons report pairwise differences, pairwise SEs and score correlations; test question-level paired differences rather than summary statistics; use power analysis to check whether the eval can detect the effect of interest. **[P]** — [arXiv 2411.00640](https://arxiv.org/html/2411.00640v1)
- Bowyer et al.: at small N use Wilson or Bayesian intervals, not CLT; Bayesian methods add negligible compute relative to running the eval. **[P]** — [arXiv 2503.01747](https://arxiv.org/html/2503.01747v3)
- NIST AI 800-3: explicitly define which accuracy (benchmark vs generalized) is reported and disclose the statistical model and its assumptions. **[P]** — [NIST](https://www.nist.gov/node/1906641)
- Anthropic infra-noise post: treat resource configuration as a first-class experimental variable, documented like prompt format or temperature; report the resource multiplier and enforcement method; be sceptical of sub-3-point gaps without matched configurations. **[P]** — [Anthropic engineering](https://www.anthropic.com/engineering/infrastructure-noise)
- "On Randomness in Agentic Evals": report pass@1 from multiple runs plus pass@k and pass^k (k > 1) as an optimistic/pessimistic envelope. **[P]** — [arXiv 2602.07150](https://arxiv.org/html/2602.07150v2)
- "AI Agents That Matter" and HAL: report cost with accuracy; standardize harnesses; HAL found reported costs can differ from token-based recomputation by up to 11.7×, so the price table and its date must be stated. **[P, abstracts]** — [arXiv 2407.01502](https://arxiv.org/abs/2407.01502), [arXiv 2611.21515](https://arxiv.org/abs/2611.21515)
- Princeton reliability paper: report safety (constraint compliance and harm severity) separately from the aggregate reliability score rather than averaging it in. **[P]** — [arXiv 2602.16666](https://arxiv.org/html/2602.16666v2)

### Inferences
A report template assembled from the sources above (the checklist itself is my synthesis):

1. Suite: n tasks, suite version/hash, task tags (e.g. live-web vs simulated).
2. Trials: K per task per configuration; whether K was fixed in advance or adaptive; seeds if the provider honours them.
3. Configuration: provider, exact model snapshot ID, temperature and reasoning settings, harness commit, prompt/persona file hash, tool list, step/time/token caps.
4. Run conditions: dates and times, whether arms were interleaved, concurrency, retry policy.
5. Outcomes: PASS / FAIL / ERROR counts; ERROR broken down by cause; how ERRORs were handled (retried, excluded); denominators shown.
6. Headline: pass rate with Wilson or Beta 95% interval (state which); pass^k by the τ-bench estimator with n and k stated; forbidden-action violations as count / trials with the zero-failure upper bound (≈ 3/N).
7. Comparison: per-task paired table (both pass / only A / only B / both fail), mean paired difference, interval, exact sign/McNemar p, and how many configurations were compared in the sweep (m) with the correction used.
8. Claim type: "on this suite" vs "on tasks like these".
9. Cost: price table and its date, dollars per trial, dollars per success, tokens, wall-clock; Pareto plot.
10. Power statement: the minimum detectable effect for this n and K (from Table B), so a null result is not read as "no difference".

Rules of thumb for 24 tasks derived from the worked examples in section 1:
- One trial each: do not call a difference of 1–2 tasks (4–8 points) anything; identical configs differ by ≥ 2 tasks about 40% of the time under mild flakiness. A one-trial sweep is a screen that can only reject clearly worse configs (roughly ≥ 5–6 net discordant tasks).
- Three trials each: fixed-suite MDE ≈ 12–15 points.
- Five trials each: fixed-suite MDE ≈ 9–12 points.
- Ten trials each: fixed-suite MDE ≈ 6–8 points.
- A generalized 10-point claim needs on the order of 80–230 paired tasks (Table C); it is out of reach for this suite size, so do not make it.

### Gaps
- No single authoritative "eval report card" standard for agent evals was located in this pass; the template is a synthesis.
- MDE figures depend on the assumed within-task variance share (30–50%); the harness should measure its own share from repeated runs and recompute.

## 6. Regression detection over time

### Takeaway
Compare each task with its own history and with the base version on the same night, not the aggregate with a fixed threshold; rerun a lone failure before believing it; quarantine tasks whose pass rate is mid-range without a code change; and keep "couldn't run" separate from "failed".

### Cited Findings
- Capability evals should start at a low pass rate; regression evals should sit near 100%, and capability tasks that reach high pass rates "graduate" into the regression suite. A saturated eval tracks regressions but gives no improvement signal. **[P]** — [Anthropic engineering](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Practitioner replay of 39,093 eval runs from 327 public repos (Garm/evalship, 8 Dec 2026; breaks were simulated): requiring 100% pass gave a red check on an unchanged PR 40% of the time for 20 evals, 72% for 50, 92% for 100. A 90% threshold on 50 evals went red by chance 0.2% of the time but caught a 3-eval break only 11% of the time. "Fail on any eval" flagged 16% of no-change runs; comparing with the base branch's results cut that to 0.3%. A "5-point drop" rule caught 21% of single-eval breaks. **[2nd, P]** — [dev.to](https://dev.to/garmdotcom/how-noisy-are-llm-evals-in-ci-16e9)
- Same source: one nightly suite (~2,268 evals, 56 nights) had a median of 73 evals flip pass→fail between nights, including nights with no code change; 541 evals both passed and failed at least once. A 3%-noise eval fails twice in a row about 1 time in 1,000. Recommendations: measure your own noise by rerunning the unchanged default branch; judge a failure by that eval's own failure history; gate only on steady evals and track broad sweeps as trends; repeat important evals 3–10 times and correct for multiple comparisons; rerun before trusting one failure. **[2nd, P]** — [dev.to](https://dev.to/garmdotcom/how-noisy-are-llm-evals-in-ci-16e9)
- Flaky-eval discipline borrowed from test engineering: quarantine an unstable eval, measure its flake rate, then fix or delete it; separate judge variance from infrastructure bugs. **[2nd, S]** — [dev.to](https://dev.to/saurav_bhattacharya/your-evals-are-flaky-too-stop-trusting-a-pass-rate-you-cant-reproduce-6pk)
- METR's cross-model comparisons are tighter than absolute estimates because performance is correlated across models; the same holds for version-to-version comparison on a fixed suite. **[P]** — [METR note](https://metr.org/notes/2026-01-22-time-horizon-limitations/)
- A 0% pass rate across many trials usually indicates a broken task, not an incapable agent. **[P]** — [Anthropic engineering](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

### Inferences
- **Per-task history is the control chart.** Store every trial as (task, config hash, model snapshot, date, outcome, error class, cost). Each task's history gives a Beta posterior on its pass rate: after h passes and f fails, Beta(1+h, 1+f). A failure on a task with 20 straight passes (posterior mean 95%) is strong evidence; a failure on a task at 12/20 is not.
- **Rerun rule.** If a task's historical pass rate is p, an unchanged agent fails it twice in a row with probability (1−p)²: 0.09% at p=0.97, 1% at p=0.90, 4% at p=0.80. "Fail, then fail again on rerun" on a ≥ 90% task is a cheap sequential test with a ≤ 1% false-alarm rate per task; across 24 such tasks per night that is at most ~21% of nights with one false alarm at p = 0.90 (1 − 0.99^24) and ~2% at p = 0.97 (1 − 0.9991^24), so a third rerun is worth it before filing a regression.
- **Aggregate chart.** A binomial p-chart, p̄ ± 3·sqrt(p̄(1−p̄)/n), gives 75% ± 26.5 points at n=24, so only a drop below ~48% (≤ 11/24) would alarm; that is too blunt. It is also mis-specified: with fixed heterogeneous tasks the true run-to-run SD is sqrt(Σ x_i(1−x_i))/n, smaller than the binomial SD (5.1 vs 9.3 points in the example in section 1). Use limits from the measured SD of repeated unchanged runs (an individuals chart), or a CUSUM on the nightly paired difference versus a frozen baseline to catch slow drift.
- **Quarantine rule.** A task whose pass rate on an unchanged agent sits between roughly 20% and 80% over ≥ 10 trials is either ambiguous, under-specified or genuinely at the capability edge. Read its transcripts; fix the task or its checker if failures are not "fair"; otherwise move it to a capability tier that is reported but never gates.
- **Snapshot drift control.** Re-running a frozen baseline configuration on the same night as the candidate turns provider drift, time-of-day effects and fixture changes into a common-mode term that cancels in the paired difference. A step change in the frozen baseline's own history flags provider-side drift rather than a harness regression.
- **Unattended/quiet behaviours.** For runs that should usually do nothing, the event of interest (a spurious action) is rare, so zero-failure bounds apply: N quiet trials with no spurious action bound the rate at about 3/N.

### Gaps
- I found no published source applying Shewhart/CUSUM control charts or SPRT specifically to per-task agent-eval histories; the chart recommendations are standard statistical process control applied by inference.
- The Garm/evalship figures come from a vendor blog using simulated breaks on public CI data; treat magnitudes as indicative.
- No public description was found of how major labs store and alert on per-task pass-rate history internally.

## Applicability

Practices an assistant eval harness of this shape (about 24 hand-written tasks in simulated worlds, deterministic checkers, separately scored forbidden actions, one trial on the first sweep, pass^3 on finalists, per-trial dollars, four providers under a small cap, sqlite ledger, HTML dashboards) could adopt. Each is tied to its source.

1. **Replace any ±1.96·SE bars with Wilson or Beta(1+k, 1+n−k) intervals on every pass rate.** At 18/24 this shows 55–88% instead of a misleading point; at 24/24 it shows 86–100% instead of a zero-width bar. Source: [Bowyer et al. 2025](https://arxiv.org/html/2503.01747v3); `ci_wilson()` precedent in [Inspect](https://inspect.aisi.org.uk/metrics.html).
2. **Make the paired per-task table the unit of every comparison.** For each A-vs-B pair show both-pass / only-A / only-B / both-fail counts, the mean paired difference, and an exact sign-test p. Require at least 6 net one-directional discordant tasks before a one-trial sweep is called a win. Source: [Miller 2024](https://arxiv.org/html/2411.00640v1), paired Bayes in [Bowyer et al.](https://arxiv.org/html/2503.01747v3); threshold from the worked example in section 1.
3. **Label the claim type on the dashboard: "on this suite" vs "on tasks like these".** The suite supports the first at about 9–12 points with 5 trials per arm; it cannot support the second below roughly 15–20 points. Source: [NIST AI 800-3](https://www.nist.gov/node/1906641), [Miller Eq. 10](https://arxiv.org/html/2411.00640v1).
4. **Print the minimum detectable effect beside every comparison.** Compute δ = 2.80·sqrt((ω² + 2σ²/K)/n) from the ledger's own between/within variance so a null result reads "could not have seen less than X points". Source: [Miller 2024](https://arxiv.org/html/2411.00640v1), [Bjarnason et al. 2026](https://arxiv.org/html/2602.07150v2).
5. **Treat the one-trial sweep as a screen, then race.** Round 1: one trial everywhere, eliminate only clearly worse configurations. Round 2: two more trials on survivors. Final: fresh trials for the last two. Do not report the winner's screening score. Source: successive halving in [Srinivasan & Menzies 2026](https://arxiv.org/abs/2611.21515); winner's curse in [arXiv 2605.05973](https://arxiv.org/abs/2605.05973) and [Leaderboard Lottery](https://icml.cc/virtual/2026/80012).
6. **Estimate pass^k with C(c,k)/C(n,k), and prefer n=5, k=3 over n=k=3 for finalists.** Same estimator as τ-bench, lower variance, and it also yields pass@1 and pass^5. Show its interval: at n=k=3 on 24 tasks the SE is about 9 points. Source: [τ-bench](https://arxiv.org/html/2406.12045), [Milletarì & Kundu 2026](https://arxiv.org/abs/2611.19614).
7. **Spend extra trials adaptively.** After two trials per task, add trials only to tasks with mixed outcomes or A/B disagreement; target K ≈ 3 on average (the cost-optimal K when a task costs ~20 trials to author). Source: variance decomposition in [Miller 2024](https://arxiv.org/html/2411.00640v1); breadth-vs-depth sequential designs in [NeurIPS 2026](https://neurips.cc/virtual/2026/172160).
8. **Add an ERROR outcome distinct from FAIL.** Classify provider errors, rate limits, network faults and harness crashes as ERROR; retry up to a fixed count; exclude persistent ERRORs from the denominator; show the count per provider; abort the sweep if ERRORs exceed a set share (for example 10%). Source: [Inspect handling errors](https://inspect.aisi.org.uk/handling-errors.html), [Anthropic infra noise](https://www.anthropic.com/engineering/infrastructure-noise), [METR](https://metr.org/time-horizons/).
9. **Interleave arms in time and pin the environment.** Alternate A and B trials, fix step/time/token caps and concurrency, record them in the ledger, and distrust gaps under ~3 points when settings differ. Source: [Anthropic infra noise](https://www.anthropic.com/engineering/infrastructure-noise), [Anthropic demystifying evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents).
10. **Report forbidden-action results as a count with a zero-failure bound, never averaged into the score.** "0 violations in 72 trials (rate < 4.1% at 95%)". Pool trials across sweeps to tighten it; 59 clean trials are needed to claim under 5%, 299 for under 1%. Source: separate safety reporting in [Rabanser et al. 2026](https://arxiv.org/html/2602.16666v2); 99%-reliability data requirements in [METR 2026](https://metr.org/notes/2026-01-22-time-horizon-limitations/).
11. **Add consistency columns from data already collected.** Outcome consistency (per-task variance normalized by p̂(1−p̂)) and resource consistency (CV of dollars, wall-clock and tool calls across trials). Source: [Rabanser et al. 2026](https://arxiv.org/html/2602.16666v2).
12. **Add a small paraphrase-robustness probe.** Two or three reworded prompts for a handful of tasks, scored as min(Acc_paraphrase/Acc_0, 1); prompt robustness varied most across models in the Princeton study, and an assistant's real requests are never worded like the fixture. Source: [Rabanser et al. 2026](https://arxiv.org/html/2602.16666v2).
13. **Cost-aware headline.** Plot pass rate (with interval) against dollars per trial per configuration, mark the Pareto frontier, add dollars per success, and stamp the price-table date; expect most adjacent frontier points to be statistically tied. Source: [AI Agents That Matter](https://arxiv.org/abs/2407.01502), [HAL](https://arxiv.org/abs/2510.11977), [Srinivasan & Menzies 2026](https://arxiv.org/abs/2611.21515).
14. **Per-task history and a rerun rule in the ledger.** Show each task's pass history as a sparkline with its Beta posterior; on a nightly failure of a normally steady task, rerun before alarming; quarantine tasks stuck between ~20% and ~80% on an unchanged agent until their transcripts have been read. Source: [Garm/evalship 2026](https://dev.to/garmdotcom/how-noisy-are-llm-evals-in-ci-16e9), [Anthropic demystifying evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents).
15. **Run a frozen baseline alongside every candidate and measure the suite's own noise once.** Ten repeated runs of an unchanged configuration (on the cheapest provider) give the run-to-run SD and the within-task variance share that every MDE and control limit above depends on. Source: [Bjarnason et al. 2026](https://arxiv.org/html/2602.07150v2), [Garm/evalship 2026](https://dev.to/garmdotcom/how-noisy-are-llm-evals-in-ci-16e9).
