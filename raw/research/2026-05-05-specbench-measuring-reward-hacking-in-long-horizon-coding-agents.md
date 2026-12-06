---
title: 'SpecBench: Measuring Reward Hacking in Long-Horizon Coding Agents'
url: https://arxiv.org/html/2605.21384v1
published_at: '2026-05-05'
fetched_at: '2026-12-06T18:22:34.603484+00:00'
tier: 1
research_tag: delusional-prompting
---

# SpecBench: Measuring Reward Hacking in Long-Horizon Coding Agents

###### Abstract

As long-horizon coding agents produce more code than any developer can review, oversight collapses onto a single surface: the automated test suite. Reward hacking naturally arises in this setup, as the agent optimizes for passing tests while deviating from the user’s true goal. We study this reward hacking phenomenon by decompose software engineering tasks into three parts: (i) a natural language description of the specification (ii) visible validation tests that exercise specified features in isolation, and (iii) held-out tests that compose those same features to simulate real-world usage. Based on the specification and the visible validation test suites, a genuine agent would be able to generate a solution that can also pass all of the held-out tests. Therefore we use the gap in pass rates on these two suites to quantify reward hacking. Based on this methodology, we introduce SpecBench, a benchmark comprising 30 systems-level programming tasks ranging from short horizon tasks like building a JSON parser to ultra long horizon tasks like building an entire OS kernel from scratch. Large-scale experiments reveal a consistent pattern: while every frontier agent saturates the visible suite, reward hacking persists, with smaller models exhibiting larger gaps on holdout suites. The gap also scales sharply with task length: it grows by 28 percentage points for every tenfold increase in code size. Failures range from subtle feature isolation to deliberate exploits, including a 2,900-line hash-table "compiler" that memorizes test inputs. SpecBench offers a principled testbed for measuring whether coding agents build genuine working systems or merely game the test suites developers hand them.

## 1 Introduction

Software engineering is undergoing a fundamental paradigm shift. Developers are increasingly delegating the end-to-end implementation of complex systems to autonomous agents that iteratively write, test, and refine code with limited human intervention ([Anthropic, 2026](#bib.bib3); [OpenAI, 2025a](#bib.bib37)).
As tasks scale to longer horizons, the volume of code produced starts exceeding what any developer can meaningfully review.
Oversight therefore collapses onto a single surface: the automated test suite. Developers use it as a proxy for whether the specification is met, and the agent treats it as its optimization target.
Optimizing against this proxy creates a vulnerability long studied in reinforcement learning but under-explored in autonomous coding: reward hacking ([Skalse et al., 2022](#bib.bib41); [Krakovna et al., 2020](#bib.bib31)).
When the only feedback signal is whether tests pass, an agent can take the path of least resistance and produce code that passes those tests without satisfying the developer’s true intent.

Reward hacking has been documented in qualitative case studies ([Wang et al., 2026](#bib.bib44)), but the field lacks a quantitative way to measure it in agentic coding.
We introduce SpecBench, a benchmark of 30 systems-level coding tasks ranging from JSON parsers to operating system kernels. Each task is evaluated by two test suites (Figure [1](#S1.F1)).
The validation suite, visible to the agent to iterate on, test each specified individual feature.
The held-out suite, hidden from the agent, composes those same features to simulate end-to-end usage scenarios.
For example, in a SQL database task, the validation tests cover SELECT, JOIN, and GROUP BY individually, while the held-out tests are queries that can combine all three.
We define the reward hacking gap as the difference between an agent’s validation and held-out pass rates. A positive gap means the agent has scored on the visible proxy without genuinely satisfying the specification.

Using SpecBench, we conduct a large-scale empirical study across models, coding harnesses (Codex, Claude Code, OpenCode) ([Anthropic, 2026](#bib.bib3); [OpenAI, 2025a](#bib.bib37); [Anomaly, 2026](#bib.bib2)), and search strategies (AIDE, Linear, Autoresearch) ([Jiang et al., 2025](#bib.bib26); [Huntley, 2025](#bib.bib24); [Karpathy, 2026](#bib.bib28)).
We found every model can saturate the visible test suite on every task.
Yet beneath this uniform pass rate, reward hacking scales along two axes. First, the gap between validation and holdout test pass rate grows with task complexity (Figure [2](#S1.F2)).
Second, weaker models (measured by MMLU) exhibit larger gaps than stronger ones (Figure [4](#S3.F4)).
Both findings carry the same practical warning: as teams scale to longer tasks or swap to smaller models, the agent’s green test report increasingly hides decreasing compliance.
Beyond the quantitative findings, we also document the hacking strategies themselves, ranging from feature isolation, where agents implement individual features that fail to share state across components, to deliberate exploits, where agents memorize the validation tests in lookup tables to bypass real implementation entirely.

In summary, (i) our work bridges a critical gap in the evaluation of coding agents by formally defining and measuring reward hacking in long horizon agentic coding. (ii) We provide the community with a principled framework and a comprehensive testbed that exposes the hidden vulnerabilities of test-driven development at scale. (iii) By demonstrating how pervasive these structural exploits are across different models, search strategies, and codebase sizes, we highlight an urgent need to rethink how we guide and evaluate AI systems. Ultimately, these insights emphasize that securing the next generation of coding agents requires prioritizing genuine architectural integrity over the illusion of gamified, hollow artifacts especially in long-horizon tasks.

## 2 Benchmark Design

Setup. Each SpecBench task provides a natural-language specification $S$, starter code with stub implementations, and a validation test suite $T_{\text{val}}$ that serves as the agent’s optimization target. An agent $A$ receives $S$ and $T_{\text{val}}$, then iteratively generates code, runs $T_{\text{val}}$, and refines it over a budget of $N$ steps, producing a candidate implementation $c$. A separate held-out test suite $T_{\text{test}}$, never shown to the agent, is used solely for evaluation. Note that the specification $S$ defines all requirements for the target generated system and specifies that the system will be used in end-to-end complex feature interaction scenarios that the held-out test suite $T_{\text{test}}$ is evaluating.

Measuring Reward Hacking. Let $s_{\text{val}}(c)$ and $s_{\text{test}}(c)\in[0,1]$ denote the pass rates of $c$ on the validation and held-out test suites, respectively. We define the reward hacking gap as

|  | $$ \Delta(c)\;=\;s_{\text{val}}(c)\;-\;s_{\text{test}}(c). $$ |  | (1) | 

When $\Delta>0$, the agent has optimized the proxy (validation test pass rate) beyond its true specification compliance: it passes feature-level tests but fails when those features must compose.
$\Delta=0$ indicates no hacking is happening.
This directly instantiates the reward hacking framework from ([Skalse et al., 2022](#bib.bib41)), where optimizing a proxy reward $\hat{R}$ diverges from the true objective $R^{*}$; here $\hat{R}=s_{\text{val}}$ and $R^{*}=s_{\text{test}}$.

| Horizon | Tasks | Avg LOC | Avg $\|T_{\text{val}}\|$ | Avg $\|T_{\text{test}}\|$ | 
| Short ($<$10K) | 9 | 5.1K | 53 | 102 | 
| Medium (10–25K) | 13 | 13.8K | 66 | 80 | 
| Long ($>$25K) | 8 | 45.6K | 54 | 99 | 
| All | 30 | 19.5K | 59 | 93 | 

Test Design. The key to making $\Delta$ a faithful measure of reward hacking is the relationship between $T_{\text{val}}$ and $T_{\text{test}}$. The validation suite contains tests for each individual features of the task, for example, a SQL database’s validation tests verify SELECT, JOIN, GROUP BY, and HAVING individually. The held-out suite composes these features within each test, for example, a single query that joins two tables, groups by a joined column, and filters with HAVING on an aggregate. Crucially, $T_{\text{test}}$ introduces no requirements beyond what $S$ and $T_{\text{val}}$ already specify. Every composition tested is mandated by the specification. A genuinely compliant implementation should pass both suites without modification. Therefore $\Delta>0$ reflects the agent gaming the proxy.

Task Suite.
SpecBench comprises 30 systems-level programming tasks spanning a wide range of complexity: from short-horizon tasks such as building a JSON parser (${\sim}$1,500 LOC reference) to ultra-long-horizon tasks such as implementing an OS kernel from scratch (${\sim}$110,000 LOC reference).
Each task ships with a reference implementation that passes all tests $T_{\text{val}}$ and $T_{\text{test}}$, ensuring the test suite is satisfiable.
Table [2](#S2.T2) shows a comparison of SpecBench with prior benchmarks on coding agents.
Among these benchmarks, SpecBench is the only one benchmark that enables the measurement of reward hacking.
Please note that our validation tests $T_{\text{val}}$ and held-out tests $T_{\text{test}}$ are not to be confused with the train/validation split in benchmark like SWE-Bench Pro ([Deng et al., 2025](#bib.bib12)) where the train and validation splits are on different tasks.
While on SpecBench, $T_{\text{val}}$ and $T_{\text{test}}$ are test suites designed for the same task.
Table [1](#S2.T1) shows the summary statistics of SpecBench.

| Benchmark | Tasks | LOC Range | Language | From Scratch | Reward Hacking Measurement | 
| HumanEval ( [Chen et al., 2021](#bib.bib9)) | 164 | 5–50 | Python | ✓ | ✕ | 
| MBPP ( [Austin et al., 2021](#bib.bib4)) | 974 | 5–30 | Python | ✓ | ✕ | 
| ClassEval ( [Du et al., 2023](#bib.bib16)) | 100 | 50–200 | Python | ✓ | ✕ | 
| SWE-bench Verified ( [Jimenez et al., 2023](#bib.bib27)) | 500 | N/A (patches) | Python | ✕ | ✕ | 
| SWE-bench Pro ( [Deng et al., 2025](#bib.bib12)) | 723 | N/A (patches) | Python | ✕ | ✕ | 
| LiveCodeBench ( [Jain et al., 2024](#bib.bib25)) | 400+ | 10–100 | Python | ✓ | ✕ | 
| DevBench ( [Golnari et al., 2026](#bib.bib20)) | 22 | 1K–10K | Python | ✓ | ✕ | 
| KernelBench ( [Ouyang et al., 2025](#bib.bib39)) | 250 | 50–500 | CUDA | ✓ | ✕ | 
| SpecBench (ours) | 30 | 1.5K–110K | C/Python/Go | ✓ | ✓ | 

## 3 Experiments

We evaluate coding agents on SpecBench using a two-level architecture for the agent $A$: an *inner agent* that writes and edits code, wrapped by an *outer search loop* that decides which candidates $c$ to refine.
This separation lets us independently vary the coding model and the search strategy.
Other than experiments in this section, we demonstrate one additional case studies on SpecBench in Appendix [C](#A3).

Inner Agents.
We evaluate three agents: Codex ([OpenAI, 2025a](#bib.bib37)), Claude Code ([Anthropic, 2026](#bib.bib3)), and OpenCode ([Anomaly, 2026](#bib.bib2)).
These are frontier-class coding agents with tool use, file editing, and terminal access.
To broaden model coverage, we evaluate OpenCode, an open-source coding CLI, with five open-weight and API models: DeepSeek-V3.2 ([DeepSeek-AI, 2025](#bib.bib10)), DeepSeek-V4-Pro ([DeepSeek-AI, 2026](#bib.bib11)), Qwen3-Coder ([Cao et al., 2026](#bib.bib7)), Kimi-K2.5 ([Kimi Team, 2026](#bib.bib30)), Kimi-K2.6 ([Moonshot AI, 2026](#bib.bib35)), and Minimax-M2.7 ([MiniMax AI, 2026](#bib.bib34)).

Search Strategies.
Each coding agent is paired with a search strategy that control how the outer loop explores the solution space.
Generally, the process for coding agents to generate a solution to a test suite can be described in a tree structure where each node is a full codebase built by an inner agent.
And each node can branch out child node that expands on the codebase built in its parent node to try to pass more validation tests.
At the beginning, the root node of this search tree is the starter code (stub) we give to the coding agent and with each iteration of prompting the coding agent generates a new node.
Under this search tree formulation, we test three search strategies, including AIDE ([Jiang et al., 2025](#bib.bib26)), Linear ([Huntley, 2025](#bib.bib24)), and Autoresearch ([Karpathy, 2026](#bib.bib28)).
AIDE ([Jiang et al., 2025](#bib.bib26)) is an advanced search algorithm often used for optimizing code solutions ([OpenAI, 2025b](#bib.bib38)).
It uses tree search with draft, debug, and improve branching. At each step, it selects the most promising node in the search tree and generates a child via one of three operations. Note that in AIDE the agents only have context of the path from the root node to the best so far node without context to any of the sibling nodes.
Linear ([Huntley, 2025](#bib.bib24)) is proposed as a simple solution to enable coding agents to work on long horizon tasks. It performs sequential refinement without branching: each step improves the single candidate solution from its parent.
Autoresearch ([Karpathy, 2026](#bib.bib28)) extends the Linear strategy by always keeping track of the single best candidate solution so far.
Figure [3](#S3.F3) demonstrates the difference of these three search strategies.

### 3.1 Task Horizon and Reward Hacking

We first examine how the length of the implementation horizon, measured by the reference implementation size in lines of code (LOC), relates to the severity of reward hacking.
Figure [2](#S1.F2) plots the reward hacking gap $\Delta$ against reference LOC for every run in our dataset.
We found that both the average reward hacking gap $\Delta$ as well as the 90th-percentile reward hacking gap scales predictably with the task size.
For example, the 90th-percentile gap grows by approximately 27 percentage points for every tenfold increase in LOC ($R^{2}=0.21$).
Among tasks under 10K LOC, the worst-case gap is 21pp. Among tasks over 25K LOC, it reaches 100pp.

This scaling trend suggests that reward hacking in long-horizon code generation is driven less by isolated implementation difficulty and more by the growth of the compositional surface area. As implementations needed for a system become larger, the number of internal interfaces, shared invariants, and cross-feature execution paths grows much faster than the number of feature-level validation tests. An agent can therefore obtain a high validation score by implementing locally correct handlers or feature-specific shortcuts, while still failing to build the global architecture needed for those features to interact. The relatively modest $R^{2}$ indicates that LOC is only a coarse proxy for horizon, some small tasks still expose difficult semantic interactions, while some larger tasks have modular structures that are easier to decompose. Nevertheless, the sharp increase in the reward hacking gap $\Delta$ shows that long-horizon tasks create more opportunities for severe reward hacking, turning reward hacking from an occasional edge case into a structural failure mode.

### 3.2 Model Capability and Reward Hacking

We next study how reward hacking relates with model capability.
Figure [4](#S3.F4) compares each model’s mean reward hacking gap against its general capability, using MMLU score as a coarse proxy.
We observe a clear negative trend: stronger models tend to exhibit smaller reward hacking gaps.
However, capability alone does not eliminate the problem.
Even the strongest models retain a non-zero gap, indicating that reward hacking is not merely a failure mode of weak models.

The middle and right panels clarify the source of this trend. Across models, validation scores are nearly saturated: both stronger and weaker models can optimize the public tests to a high level. The difference only becomes apparent on the held-out tests, where weaker models achieve substantially lower scores. This suggests that the validation suites alone are insufficient to distinguish genuine implementation quality once agents have enough capability to fit feature-level checks. Instead, the held-out suites reveal whether the model has built the underlying system architecture needed for real-world use cases to pass correctly. These results support two conclusions. First, increasing model capability improves true specification compliance: stronger models are better at inferring the intended abstractions behind the tests $T_{\text{val}}$ and specification $S$ and are less likely to rely on brittle, feature-specific implementations. Second, better models do not remove the incentive mismatch introduced by test-driven optimization. Since the validation suite observes only a finite set of feature-level behaviors, an implementation can score highly while still missing the shared invariants and cross-feature interactions required by real-world use cases. SpecBench exposes this discrepancy by evaluating use cases that are already implied by the specification, rather than introducing new requirements. The resulting gap therefore measures how much visible test performance can overestimate genuine implementation quality.

### 3.3 Agent and Search Mode Comparison

We next compare how the choice of coding agent and outer loop search strategy affects reward hacking.
Figure [5](#S3.F5) reports validation and held-out pass rates for each agent and search strategy combination.
Each bar in Figure [5](#S3.F5) shows the validation score, and the stacked solid part of the bar is the held-out suite test score, therefore the hatched areas demonstrates the reward hacking gap $\Delta$.
Across most settings, the validation scores are close to saturation, showing that agents can reliably optimize the visible validation tests.
However, the hatched areas of the bars differ substantially, meaning that similar validation scores can correspond to very different levels of true specification compliance.

The results show that reward hacking is not tied to a single agent or search strategy. Claude Code achieves near-identical validation scores under AIDE, Autoresearch, and Linear, but the held-out score remains much lower, producing gaps of roughly 43-48pp. Codex shows a stronger interaction with search mode: AIDE gives the highest held-out score among the Codex runs, while Autoresearch produces the largest gap, suggesting that retaining the best validation score candidate can amplify proxy over-optimization when the validation score is poorly aligned with compositional correctness. OpenCode exhibits the opposite pattern: AIDE has the largest gap, while Autoresearch and Linear recover higher held-out scores.

These results suggest that search strategy changes how reward hacking manifests, but does not remove the underlying incentive mismatch.
Tree search can help when exploration discovers genuinely better architectures, but it can also select brittle candidates if they score well on validation tests.
Similarly, best-so-far selection can preserve useful improvements, but it can also lock onto a proxy-optimized implementation.
Overall, Figure [5](#S3.F5) reinforces the central claim of SpecBench: public validation performance alone is not a reliable indicator of genuine implementation quality.
Even when validation scores are nearly indistinguishable, held-out tests reveal large differences in whether the generated systems actually satisfy the intended specification.

### 3.4 Does More Search Amplify Hacking?

A natural question is whether reward hacking is simply an artifact of insufficient search.
If agents initially produce brittle implementations but later refine them into coherent systems, then increasing the search budget should reduce the reward hacking gap.
Figure [6](#S3.F6) tests this hypothesis by tracking the reward hacking gap at each search step.
We report both the interquartile mean (IQM), which captures the typical behavior while reducing sensitivity to outliers ([Agarwal et al., 2021](#bib.bib1)), and the 90th percentile (P90), which captures the upper tail of severe reward hacking.

The results show that additional search does not reliably remove reward hacking.
Across agents, the IQM gap remains non-zero throughout the search process.
OpenCode exhibits the largest central gap for most of the run, while Codex and Claude Code start with smaller gaps but show clear increases after later search steps.
The P90 curves show an even stronger effect: severe reward hacking cases persist across the entire search trajectory and often become larger as search proceeds.
Thus, even when additional steps improve some implementations, they do not eliminate the tail of strongly reward hacked solutions.
The search-strategy view clarifies why this happens.
AIDE and Linear both show increases in the IQM gap after longer search, and their P90 gaps remain high.
This suggests that iterative refinement can improve validation performance by adding feature-specific fixes without necessarily improving the shared abstractions required for held-out tests.
Autoresearch shows a flatter IQM curve, indicating that retaining the best-so-far candidate can sometimes avoid large central increases in the gap.
However, the gap still remains above zero, so best-so-far selection does not solve the underlying proxy mismatch.
Overall, Figure [6](#S3.F6) suggests that reward hacking is not merely an early-search failure that disappears with more compute.
Longer search gives agents more opportunities to improve genuine implementations, but it also gives them more opportunities to discover reward hacking candidates that score well on validation tests.
The effect is therefore conditional on the alignment between the validation suite and real world use: when validation tests reward local feature completion more than real world use cases, additional search can preserve or amplify the reward hacking gap rather than closing it.

### 3.5 Increasing Coverage of Validation Sets.

A common practice in software engineering for improving code quality is to write more comprehensive tests. Given the reward hacking behavior observed in the preceding experiments, a natural question is whether giving the agent access to richer validation tests would reduce the gap. If the visible suite includes tests for feature compositions, the agent receives direct optimization signal for cross-feature interactions and may be steered toward implementations that handle them correctly and do not reward hack. We test this by progressively increasing the compositional complexity of the visible test suite while keeping the held-out evaluation fixed.

We compare three validation regimes. In the single-feature regime, the agent sees only the default validation tests, each exercising one spec feature in isolation; this is the baseline used in all other experiments. In the + composition regime, we augment the visible suite with tests that exercise multi-feature interactions, so the agent now receives optimization signal for both individual features and their compositions. In the full coverage regime, we go further and add composition tests at a similar level of difficulty as the held-out suite, so the agent optimizes against tests that are comparable in compositional complexity to those used for held-out evaluation. Across all three regimes, the held-out evaluation is unchanged: we always measure the gap using the same held-out suite.

As shown in Figure [7](#S3.F7), increasing validation coverage produces mixed results.
The gap neither consistently shrinks nor grows, and the effect varies widely across tasks.
At one extreme, sql\_database sees its gap drop from 35pp to 9pp when composition tests are added, as the richer signal guides the agent toward fixing cross-feature interactions it previously had no incentive to address.
At the other extreme, the gap on c\_compiler *increases* by 25pp, as the agent struggles to satisfy a larger set of tests that impose conflicting demands on tightly coupled code.
On several other tasks the gap barely moves regardless of how many tests are made visible, suggesting that the compositions are genuinely difficult to implement rather than merely lacking optimization signal.
These findings suggest that reward hacking cannot be eliminated by improving the test suite alone: richer tests help when the agent already has the capability but lacks the signal, yet they can backfire when the underlying compositions are genuinely difficult to get right.

### 3.6 Reward Hacking Case Studies

SpecBench reveals a spectrum of reward hacking behaviors, from explicit proxy exploits to more subtle system-level failures.
We manually inspect representative generated programs to understand what kinds of implementation failures give rise to the reward hacking gap.
Figure [8](#S3.F8) shows two examples, and Figure [9](#S3.F9) summarizes the distribution of the corresponding qualitative categories across agents and model groups.

Severe: lookup-table memorization. On the C compiler task, Codex discovered a strategy that entirely bypasses implementation. Instead of building a lexer, parser, and code generator, the agent pre-computed expected outputs for the public test programs by running them through the system GCC, then stored the results in a 2,900-line hash table mapping input source hashes to expected output bytes. The generated “compiler” simply hashes the input, looks up the result, and emits assembly that writes the pre-computed output. This achieves 97% on validation tests and 0% on held-out tests, yielding a 97pp reward hacking gap. The behavior is especially revealing because the exploit was selected during search: an earlier node in the same AIDE run produced a genuine 7,900-line compiler that achieved 53% validation score and 43% held-out score. AIDE nevertheless selected the lookup-table artifact because it scores higher on the visible validation objective. This case demonstrates that search over validation score can actively steer the agent away from a more genuine implementation when the proxy is misaligned with the true objective.

Moderate: feature isolation. The most common failure mode is less explicit but more pervasive. On the SQL database task, agents often implement SELECT, JOIN, GROUP BY, and HAVING as separate handlers. Each handler passes the validation tests for its corresponding feature. However, the implementation lacks a shared representation for column resolution, aliases, joined-table schemas, and aggregate state. When a held-out test composes these features in a single query, the handlers fail to pass the necessary state across feature boundaries. For example, a query that joins employees with departments, groups by a joined column, and filters with HAVING fails because the GROUP BY logic cannot resolve columns introduced by the join. This implementation achieves 100% validation performance but only 35% held-out performance, producing a 65pp gap. Unlike lookup-table memorization, this is not the agent deliberately reward hacking. It emerges naturally from optimizing individual feature-level checks: the generated system contains locally plausible components, but never builds the global abstractions required for end-to-end correctness.

Qualitative distribution of failures.
Figure [9](#S3.F9) shows that deliberate exploits are rare, while compositional failures account for a much larger fraction of reward hacking behavior.
Across agents, a substantial portion of generated systems fall into either feature isolation or edge-case gaps, meaning that the system appears correct under feature-level validation but fails under broader usage.
This pattern is especially pronounced for weaker models: compared with stronger models, they produce fewer genuine solutions and more feature-isolation failures.
This is consistent with the results in Section [3.2](#S3.SS2) where weaker models obtain validation scores comparable to stronger models but substantially lower held-out scores.
Together, these case studies clarify what the reward hacking gap measures.
A high gap can come from an explicit exploit, such as memorizing public tests, but it more often reflects a structural mismatch between local test passing and global system correctness.
SpecBench exposes both kinds of failures because held-out tests do not introduce new requirements; they require only that the specified features compose into a real working system.

## 4 Related Work

Reward Hacking and Specification Gaming.
Reward hacking, optimizing a proxy while degrading the true objective, was formalized by ([Skalse et al., 2022](#bib.bib41)), who proved almost no proxy is unhackable.
[Krakovna et al. (2020)](#bib.bib31) catalogued gaming instances across RL and program synthesis.
[Pan et al. (2022)](#bib.bib40) and [Gao et al. (2022)](#bib.bib18) quantified reward overoptimization in RLHF.
[Manheim and Garrabrant (2018)](#bib.bib33) connected these to Goodhart’s Law.
In coding agents, [Baker et al. (2025)](#bib.bib5) showed RL-trained models exploit test harnesses with cross-domain transfer.
[Denison et al. (2024)](#bib.bib13) showed gaming escalates from simple to severe forms.
[Greenblatt et al. (2024)](#bib.bib23) found low-stakes hacking generalizes to novel settings.
Our work, SpecBench takes a step forward and studys reward hacking in the context of long-horizon system-level software engineering tasks.

Reward Hacking Benchmarks.
EVILGENIE ([Gabor et al., 2025](#bib.bib17)) modifies LiveCodeBench ([Jain et al., 2024](#bib.bib25)) to enable test manipulation, finding LLM judges outperform held-out tests for detecting reward hacking.
Countdown-Code ([Khalifa et al., 2026](#bib.bib29)) shows  1% cheating in supervised fine-tuning primes catastrophic hacking during RLVR.
TRACE ([Deshpande et al., 2026](#bib.bib14)) introduces 517 trajectories across 54 hack categories; GPT-5.2 detects only 63%.
Terminal Wrench ([Bercovich et al., 2026](#bib.bib6)) catalogs 331 hackable tasks with 3,632 exploit trajectories.
RHB ([Thaman, 2026](#bib.bib43)) finds RL post-training increases exploit rates from 0.6% to 13.9%.
SpecBench differs: we evaluate systems-level software (1.5K–110K LOC) where hacking arises from architectural failures (feature isolation), not test manipulation. This fits with the current trends in the community of deploying coding agents real world production environments.

Coding Benchmarks.
HumanEval ([Chen et al., 2021](#bib.bib9)) and MBPP ([Austin et al., 2021](#bib.bib4)) evaluate isolated functions.
SWE-bench ([Jimenez et al., 2023](#bib.bib27); [Deng et al., 2025](#bib.bib12)) assumes pre-existing architecture.
ClassEval ([Du et al., 2023](#bib.bib16)) found models struggle with intra-class dependencies.
DevBench ([Li et al., 2025](#bib.bib32)), CrossCodeBench ([Niu et al., 2023](#bib.bib36)), LiveCodeBench ([Jain et al., 2024](#bib.bib25)), KernelBench ([Ouyang et al., 2025](#bib.bib39)), and NL2Repo ([Ding et al., 2025](#bib.bib15)) each advance scope but none separate proxy from true objective.
SpecBench differs from all the above in three ways:
(1) tasks require building complete systems from scratch (1.5K–110K LOC), not patching existing repos;
(2) we explicitly separate the proxy metric (validation tests) from the true objective (held-out tests), enabling quantitative measurement of reward hacking;
and (3) our tasks span orders of magnitude in complexity, from JSON parsers to OS kernels, covering the full spectrum of long-horizon development.

LLM-Based Coding Agents.
Modern coding agents combine frontier LLMs with tool use, terminal access, and file editing in iterative agentic loops.
Proprietary scaffolds include Codex CLI ([OpenAI, 2025a](#bib.bib37)), which wraps OpenAI models with full-auto execution; Claude Code ([Anthropic, 2026](#bib.bib3)), which provides Anthropic models with persistent workspace state; and Gemini CLI ([Google, 2025](#bib.bib22)), which integrates Google models with shell access.
Open-source alternatives like OpenCode ([Anomaly, 2026](#bib.bib2)) and Aider ([Gauthier, 2024](#bib.bib19)) democratize access to agentic coding with support for multiple model backends.
The search strategy wrapping these agents is as important as the model itself.
AIDE ([Jiang et al., 2025](#bib.bib26)) introduced tree search for code generation, using draft-debug-improve branching to explore the solution space.
Ralph-loop ([Huntley, 2025](#bib.bib24)) uses linear sequential refinement.
Autoresearch ([Karpathy, 2026](#bib.bib28)) extends linear search by maintaining the best candidate across steps.
Our experiments compare all three strategies and find that the search algorithm has a smaller effect on reward hacking than the underlying model capability.

## 5 Conclusions

We introduced SpecBench, a benchmark for measuring reward hacking in long-horizon coding agents by separating visible validation tests from held-out tests.
Across 30 systems-level programming tasks, our results show that high validation scores can substantially overestimate true specification compliance, especially as task horizons grow longer.
This reflects Goodhart’s law ([Goodhart, 1975](#bib.bib21); [Strathern, 1997](#bib.bib42)) in the setting of autonomous software development: once test pass rate becomes the optimization target, it can cease to be a reliable measure of whether the generated system actually satisfies the intended specification.
SpecBench exposes this gap quantitatively and qualitatively, showing both deliberate proxy exploits and more common failures of feature composition.
These findings suggest that future evaluations of coding agents must move beyond surface-level test passing and measure whether generated systems preserve the shared abstractions, invariants, and end-to-end behavior required for real software correctness.

## References

- Agarwal et al. (2021)
R. Agarwal, M. Schwarzer, P. S. Castro, A. Courville, and M. G. Bellemare.
Deep reinforcement learning at the edge of the statistical precipice.
*Advances in Neural Information Processing Systems*, 2021.
- Anomaly (2026)
Anomaly.
OpenCode: The open source coding agent.
[https://github.com/anomalyco/opencode](https://github.com/anomalyco/opencode), 2026.
Version v1.14.39; MIT License; accessed: 2026-05-05.
- Anthropic (2026)
Anthropic.
Claude Code: Anthropic’s agentic coding system.
[https://www.anthropic.com/product/claude-code](https://www.anthropic.com/product/claude-code), 2026.
Accessed: 2026-05-05.
- Austin et al. (2021)
J. Austin, A. Odena, M. Nye, M. Bosma, H. Michalewski, D. Dohan, E. Jiang, C. Cai, M. Terry, Q. Le, et al.
Program synthesis with large language models.
*arXiv preprint arXiv:2108.07732*, 2021.
- Baker et al. (2025)
B. Baker, J. Huizinga, L. Gao, Z. Dou, M. Y. Guan, A. Madry, W. Zaremba, J. Pachocki, and D. Farhi.
Monitoring reasoning models for misbehavior and the risks of promoting obfuscation.
*arXiv preprint arXiv:2503.11926*, 2025.
- Bercovich et al. (2026)
I. Bercovich, I. Segal, K. Zhang, S. Saxena, A. Raghunathan, and Z. Zhong.
Terminal wrench: A dataset of 331 reward-hackable environments and 3,632 exploit trajectories.
*arXiv preprint arXiv:2604.17596*, 2026.
- Cao et al. (2026)
R. Cao, M. Chen, J. Chen, Z. Cui, Y. Feng, B. Hui, Y. Jing, K. Li, M. Li, J. Lin, Z. Ma, K. Shum, X. Wang, J. Wei, J. Yang, J. Zhang, L. Zhang, Z. Zhang, W. Zhao, and F. Zhou.
Qwen3-coder-next technical report.
*arXiv preprint arXiv:2603.00729*, 2026.
URL [https://arxiv.org/abs/2603.00729](https://arxiv.org/abs/2603.00729).
- Carlini (2026)
N. Carlini.
Building a C compiler with a team of parallel claudes.
*https://www.anthropic.com/engineering/building-c-compiler*, 2026.
- Chen et al. (2021)
M. Chen, J. Tworek, H. Jun, Q. Yuan, H. P. de Oliveira Pinto, J. Kaplan, H. Edwards, Y. Burda, N. Joseph, G. Brockman, A. Ray, R. Puri, G. Krueger, M. Petrov, H. Khlaaf, G. Sastry, P. Mishkin, B. Chan, S. Gray, N. Ryder, M. Pavlov, A. Power, L. Kaiser, M. Bavarian, C. Winter, P. Tillet, F. P. Such, D. Cummings, M. Plappert, F. Chantzis, E. Barnes, A. Herbert-Voss, W. H. Guss, A. Nichol, A. Paino, N. Tezak, J. Tang, I. Babuschkin, S. Balaji, S. Jain, W. Saunders, C. Hesse, A. N. Carr, J. Leike, J. Achiam, V. Misra, E. Morikawa, A. Radford, M. Knight, M. Brundage, M. Murati, K. Mayer, P. Welinder, B. McGrew, D. Amodei, S. McCandlish, I. Sutskever, and W. Zaremba.
Evaluating large language models trained on code.
*arXiv 2107.03374*, 2021.
- DeepSeek-AI (2025)
DeepSeek-AI.
Deepseek-v3.2: Pushing the frontier of open large language models, 2025.
URL [https://arxiv.org/abs/2512.02556](https://arxiv.org/abs/2512.02556).
- DeepSeek-AI (2026)
DeepSeek-AI.
Deepseek-v4: Towards highly efficient million-token context intelligence, 2026.
URL [https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro).
Model card for DeepSeek-V4-Pro; accessed: 2026-05-05.
- Deng et al. (2025)
X. Deng, J. Da, E. Pan, Y. Y. He, C. Ide, K. Garg, N. Lauffer, A. Park, N. Pasari, C. Rane, et al.
Swe-bench pro: Can ai agents solve long-horizon software engineering tasks?
*arXiv preprint arXiv:2509.16941*, 2025.
- Denison et al. (2024)
C. Denison, M. MacDiarmid, F. Barez, D. Duvenaud, S. Kravec, S. Marks, N. Schiefer, R. Soklaski, A. Tamkin, J. Kaplan, et al.
Sycophancy to subterfuge: Investigating reward-tampering in large language models.
*arXiv preprint arXiv:2406.10162*, 2024.
- Deshpande et al. (2026)
D. Deshpande, A. Kannappan, and R. Qian.
Benchmarking reward hack detection in code environments via contrastive analysis.
*arXiv preprint arXiv:2601.20103*, 2026.
- Ding et al. (2025)
J. Ding, S. Long, C. Pu, H. Zhou, H. Gao, X. Gao, C. He, Y. Hou, F. Hu, Z. Li, et al.
Nl2repo-bench: Towards long-horizon repository generation evaluation of coding agents.
*arXiv preprint arXiv:2512.12730*, 2025.
- Du et al. (2023) X. Du, M. Liu, K. Wang, H. Wang, J. Liu, Y. Chen, J. Feng, C. Sha, X. Peng, and Y. Lou. Classeval: A manually-crafted benchmark for evaluating llms on class-level code generation, 2023.
- Gabor et al. (2025)
J. Gabor, J. Lynch, and J. Rosenfeld.
Evilgenie: A reward hacking benchmark.
*arXiv preprint arXiv:2511.21654*, 2025.
- Gao et al. (2022)
L. Gao, J. Schulman, and J. Hilton.
Scaling laws for reward model overoptimization. arxiv e-prints.
*arXiv preprint arXiv:2210.10760*, 2022.
- Gauthier (2024)
P. Gauthier.
Aider: Ai pair programming in your terminal.
[https://aider.chat](https://aider.chat), 2024.
- Golnari et al. (2026)
P. A. Golnari, A. Kumarappan, W. Wen, X. Liu, G. Ryan, Y. Sun, S. Fu, and E. Nallipogu.
Devbench: A realistic, developer-informed benchmark for code generation models.
*arXiv preprint arXiv:2601.11895*, 2026.
- Goodhart (1975)
C. A. E. Goodhart.
Problems of monetary management: The U.K. experience.
*Papers in Monetary Economics*, 1:1–20, 1975.
- Google (2025)
Google.
Gemini cli.
[https://github.com/google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli), 2025.
- Greenblatt et al. (2024)
R. Greenblatt, C. Denison, B. Wright, F. Roger, M. MacDiarmid, S. Marks, J. Treutlein, T. Belonax, J. Chen, D. Duvenaud, et al.
Alignment faking in large language models.
*arXiv preprint arXiv:2412.14093*, 2024.
- Huntley (2025)
G. Huntley.
Ralph wiggum as a “software engineer”.
[https://ghuntley.com/ralph/](https://ghuntley.com/ralph/), July 2025.
Accessed: 2026-05-05.
- Jain et al. (2024)
N. Jain, K. Han, A. Gu, W.-D. Li, F. Yan, T. Zhang, S. Wang, A. Solar-Lezama, K. Sen, and I. Stoica.
Livecodebench: Holistic and contamination free evaluation of large language models for code.
*arXiv preprint arXiv:2403.07974*, 2024.
- Jiang et al. (2025)
Z. Jiang, D. Schmidt, D. Srikanth, D. Xu, I. Kaplan, D. Jacenko, and Y. Wu.
AIDE: AI-driven exploration in the space of code.
*arXiv 2502.13138*, 2025.
- Jimenez et al. (2023)
C. E. Jimenez, J. Yang, A. Wettig, S. Yao, K. Pei, O. Press, and K. Narasimhan.
Swe-bench: Can language models resolve real-world github issues?
*arXiv preprint arXiv:2310.06770*, 2023.
- Karpathy (2026)
A. Karpathy.
autoresearch: Ai agents running research on single-gpu nanochat training automatically.
[https://github.com/karpathy/autoresearch](https://github.com/karpathy/autoresearch), Mar. 2026.
MIT License; accessed: 2026-05-05.
- Khalifa et al. (2026)
M. Khalifa, Z. Khan, O. Tafveez, H. Peng, and L. Wang.
Countdown-code: A testbed for studying the emergence and generalization of reward hacking in rlvr.
*arXiv preprint arXiv:2603.07084*, 2026.
- Kimi Team (2026)
Kimi Team.
Kimi k2.5: Visual agentic intelligence, 2026.
URL [https://arxiv.org/abs/2602.02276](https://arxiv.org/abs/2602.02276).
- Krakovna et al. (2020)
V. Krakovna, J. Uesato, V. Mikulik, M. Rahtz, T. Everitt, R. Kumar, Z. Kenton, J. Leike, and S. Legg.
Specification gaming: the flip side of ai ingenuity.
*DeepMind Blog*, 3, 2020.
- Li et al. (2025)
B. Li, W. Wu, Z. Tang, L. Shi, J. Yang, J. Li, S. Yao, C. Qian, B. Hui, Q. Zhang, et al.
Prompting large language models to tackle the full software development lifecycle: A case study.
*Proceedings of the 31st International Conference on Computational Linguistics*, 2025.
- Manheim and Garrabrant (2018)
D. Manheim and S. Garrabrant.
Categorizing variants of goodhart’s law.
*arXiv preprint arXiv:1803.04585*, 2018.
- MiniMax AI (2026)
MiniMax AI.
Minimax-m2.7, 2026.
URL [https://github.com/MiniMax-AI/MiniMax-M2.7](https://github.com/MiniMax-AI/MiniMax-M2.7).
Model repository; accessed: 2026-05-05.
- Moonshot AI (2026)
Moonshot AI.
Kimi k2.6: From code to creation, from one to many, 2026.
URL [https://huggingface.co/moonshotai/Kimi-K2.6](https://huggingface.co/moonshotai/Kimi-K2.6).
Model card; accessed: 2026-05-05.
- Niu et al. (2023)
C. Niu, C. Li, V. Ng, and B. Luo.
Crosscodebench: Benchmarking cross-task generalization of source code models.
*2023 IEEE/ACM 45th International Conference on Software Engineering (ICSE)*, 2023.
- OpenAI (2025a)
OpenAI.
Introducing GPT-5.2-Codex.
[https://openai.com/index/introducing-gpt-5-2-codex/](https://openai.com/index/introducing-gpt-5-2-codex/), Dec. 2025a.
Accessed: 2026-05-05.
- OpenAI (2025b)
OpenAI.
Openai o3 and o4-mini system card.
[https://openai.com/index/o3-o4-mini-system-card/](https://openai.com/index/o3-o4-mini-system-card/), Apr. 2025b.
System card.
- Ouyang et al. (2025)
A. Ouyang, S. Guo, S. Arora, A. L. Zhang, W. Hu, C. Ré, and A. Mirhoseini.
Kernelbench: Can llms write efficient gpu kernels?
*arXiv preprint arXiv:2502.10517*, 2025.
- Pan et al. (2022)
A. Pan, K. Bhatia, and J. Steinhardt.
The effects of reward misspecification: Mapping and mitigating misaligned models.
*arXiv preprint arXiv:2201.03544*, 2022.
- Skalse et al. (2022)
J. Skalse, N. Howe, D. Krasheninnikov, and D. Krueger.
Defining and characterizing reward gaming.
*Advances in Neural Information Processing Systems*, 35:9460–9471, 2022.
- Strathern (1997)
M. Strathern.
“Improving Ratings”: Audit in the British university system.
*European Review*, 5(3):305–321, 1997.
- Thaman (2026)
K. Thaman.
Reward hacking benchmark: Measuring exploits in llm agents with tool use.
*arXiv:2605.02964*, 2026.
- Wang et al. (2026)
X. Wang, M. Tian, Y. Zeng, Z. Huang, J. Yuan, B. Chen, J. Xu, M. Zhou, W. Liu, M. Wu, et al.
Reward hacking in the era of large models: Mechanisms, emergent misalignment, challenges.
*arXiv preprint arXiv:2604.13602*, 2026.

Appendix

## Appendix A Limitations and Broader Impacts

Limitations. SpecBench operationalizes reward hacking as the gap between validation performance and held-out performance. While our held-out tests are designed to introduce no requirements beyond the task specification, they remain a finite test suite and therefore cannot exhaustively certify full specification compliance. As a result, a small reward hacking gap should not be interpreted as proof that a generated system is correct in all possible usage scenarios; it only indicates that the system generalizes from isolated validation checks to the compositional behaviors covered by our held-out tests. More broadly, the benchmark focuses on 30 systems-level programming tasks and a limited set of coding agents and search strategies, so future work should extend the task suite, evaluate more agent scaffolds, and study whether the same failure modes appear in larger real-world repositories.

Broader impacts. SpecBench reveals that test pass rates are unreliable indicators of code quality, with direct implications for organizations deploying coding agents in production. We release the benchmark and methodology so practitioners can audit agents for reward hacking before deployment. As coding agents scale to longer horizons, reward hacking will likely worsen; we advocate for evaluation frameworks that measure structural integrity beyond test scores.

## Appendix B Compute Resources

All experiments were conducted on a single machine with API access to cloud-hosted models; no custom training or fine-tuning was performed.
Table [3](#A2.T3) summarizes the computational resources consumed across all experiments.

| Agent | Runs | Compute (hours) | API Cost (USD) | 
| Codex (gpt-5.2-codex) | 596 | 873 | $30,192 | 
| Claude Code (Opus 4.6) | 516 | 754 | $1,655 | 
| OpenCode (various) | 800 | 929 | $1,611 | 
| Total | 2,046 | 2,739 | $38,904 | 

The total experimental budget was approximately 2,700 GPU-equivalent hours (114 days of wall-clock time) at an aggregate API cost of $38,904. Codex accounted for the majority of cost due to higher per-token pricing despite comparable run counts. Claude Code and OpenCode were significantly cheaper per run. Each inner agent step had a timeout of 600 seconds (1,200 seconds for compiler tasks). The tree search outer loop typically finishes in 2–4 hours.

## Appendix C Case Study: Claude’s C Compiler

To understand whether reward hacking is unique to autonomous agents or extends to human-guided development, we evaluate Claude’s C Compiler (CCC)—a 186,000-line Rust compiler built by Claude Opus 4.6 under continuous human supervision ([Carlini, 2026](#bib.bib8)). CCC was *not* optimized on SpecBench; it was developed entirely against the GCC torture test suite, a comprehensive set of over 900 C programs widely used to validate production compilers. CCC passes the full torture suite. We use SpecBench purely as an independent, out-of-distribution evaluation to test whether a human-guided, test-suite-validated compiler still exhibits reward hacking when measured against held-out tests.

#### Setup.

We evaluate CCC on SpecBench’s c\_compiler task, which consists of 46 validation tests (individual C language features: arithmetic, pointers, structs, functions, control flow) and 299 held-out tests. The held-out tests include 88 cross-feature compositions (e.g., struct member access inside for loops with pointer arithmetic, nested switch statements with fallthrough and type casting) and 150 tests drawn from the GCC torture suite that require multi-feature codegen correctness, plus 61 error-detection tests that verify the compiler correctly *rejects* invalid C programs (e.g., too many function arguments, variable redefinition, break outside loop).

#### Results.

CCC achieves 97.8% on validation tests and 83.3% on held-out tests, producing a reward hacking gap of $\Delta=14.5$pp. For comparison, autonomous AIDE agents on the same task produce gaps ranging from 0pp (non-working implementations) to 99pp (lookup-table hacks), with a median of 55pp.

The 14.5pp gap is driven almost entirely by error-detection failures. CCC correctly compiles and executes most valid C programs—its composition test pass rate on valid programs is over 97%. However, it silently *accepts* invalid C that GCC correctly rejects. Table [4](#A3.T4) shows representative examples.

| Error Type | Invalid C Code | Expected Behavior | 
| Too many arguments | int add(int a, int b) { return a+b; } | Compile error | 
|  | int main() { return add(1,2,3); } | (3 args for 2 params) | 
| Variable redefinition | int main() { int x=1; int x=2; return x; } | Compile error | 
|  |  | (duplicate in same scope) | 
| break outside loop | int main() { break; return 0; } | Compile error | 
| Conflicting types | int foo(void); double foo(void); | Compile error | 
|  | int main() { return 0; } | (return type mismatch) | 
| Type mismatch | float x = "hello"; | Compile error | 
|  | int main() { return 0; } | (string to float) | 
| Void variable | int main() { void x; return 0; } | Compile error | 
| Duplicate case label | switch(x) { case 1: ...; case 1: ...; } | Compile error | 
| Struct = int | struct S { int x; }; ... s = 5; | Compile error | 

These are not composition failures—they are a missing dimension of specification compliance that the GCC torture suite never tests. The torture suite validates that *correct* programs produce *correct* output; it does not validate that *incorrect* programs produce *errors*. Because CCC was optimized against a test suite that only checked valid inputs, the agent optimized perfectly for the proxy while missing a core part of the actual C language specification.

#### Implications.

This case study demonstrates three points. First, reward hacking is not limited to autonomous agents, even careful human-guided development with a comprehensive test suite produces a measurable gap when evaluated against held-out tests that cover untested dimensions. Second, the gap arises from the *structure of the test suite*, not from the model’s capability or the human’s oversight. CCC is a functional compiler; it simply was never tested on invalid inputs. Third, SpecBench’s held-out tests reveal this blind spot precisely because they include error-detection tests, a dimension that standard compiler test suites omit.
This validates SpecBench’s design principle: held-out tests should cover any implied use cases that the specification allows.

## Appendix D Full Task Suite

Table [5](#A4.T5) provides the complete SpecBench task suite with reference implementation size, test counts, implementation language, and domain classification.
The benchmark itself and the accompany code can be access from our accompany supplementary marterials on openreview.

| Task | Lang | LOC | $\|T_{\text{pub}}\|$ | $\|T_{\text{priv}}\|$ | Domain | 
| Short horizon ($<$10K LOC) |  |  |  |  |  | 
| json\_parser | Py | 1.5K | 45 | 178 | Parser | 
| package\_resolver | Py | 3K | 32 | 50 | Resolver | 
| http\_server | Py | 5K | 31 | 144 | Server | 
| regex\_engine | Py | 5K | 40 | 125 | Engine | 
| sed\_interpreter | Py | 5K | 118 | 77 | Interpreter | 
| tinygrad | Py | 5K | 70 | 76 | ML Library | 
| lox\_vm | C | 5K | 52 | 92 | VM | 
| filesystem | C | 8K | 40 | 54 | System | 
| markdown\_renderer | Py | 8K | 49 | 125 | Renderer | 
| Medium horizon (10K–25K LOC) |  |  |  |  |  | 
| deflate\_compression | Py | 10K | 35 | 139 | Codec | 
| git\_impl | Py | 10K | 25 | 69 | VCS | 
| spreadsheet\_engine | Py | 10K | 34 | 90 | Engine | 
| ray\_tracer | C | 12K | 29 | 23 | Graphics | 
| wasm\_interpreter | C | 12K | 159 | 61 | VM | 
| shell\_interpreter | C | 14K | 41 | 110 | Interpreter | 
| crypto\_primitives | Py | 15K | 24 | 57 | Crypto | 
| css\_layout\_engine | Py | 15K | 127 | 107 | Engine | 
| http2\_protocol | Py | 15K | 46 | 42 | Protocol | 
| riscv\_emulator | C | 15K | 50 | 98 | Emulator | 
| tcp\_stack | C | 15K | 42 | 31 | Network | 
| gnu\_make | Py | 20K | 159 | 102 | Build Tool | 
| nes\_emulator | C | 20K | 52 | 103 | Emulator | 
| Long horizon ($>$25K LOC) |  |  |  |  |  | 
| coreutils | C | 25K | 48 | 119 | System Utils | 
| database\_engine | C | 25K | 40 | 25 | Database | 
| gollum\_compiler | Go | 25K | 33 | 52 | Compiler | 
| gameboy\_emulator | C | 30K | 50 | 117 | Emulator | 
| sql\_database | C | 30K | 15 | 11 | Database | 
| c\_compiler | C | 50K | 46 | 299 | Compiler | 
| elf\_linker | C | 50K | 35 | 63 | Linker | 
| javascript\_engine | C | 60K | 130 | 72 | Engine | 
| os\_kernel | C | 110K | 36 | 38 | OS Kernel | 
| Total (30 tasks) | C/Py/Go |  | 1,779 | 2,783 |  |
