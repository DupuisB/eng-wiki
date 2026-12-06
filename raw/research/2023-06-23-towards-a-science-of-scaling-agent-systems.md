---
title: Towards a Science of Scaling Agent Systems
url: https://arxiv.org/html/2512.08296v1
published_at: '2023-06-23'
fetched_at: '2026-12-05T17:24:55.830474+00:00'
tier: 1
research_tag: loop-graph-orchestration-2026-12-05
---

# Towards a Science of Scaling Agent Systems

###### Abstract

Agents, language model (LM)-based systems that are capable of reasoning, planning, and acting are becoming the dominant paradigm for real-world AI applications. Despite this widespread adoption, the principles that determine their performance remain underexplored, leaving practitioners to rely on heuristics rather than principled design choices. We address this gap by deriving quantitative scaling principles for agent systems. We define this scaling as the interplay between the number of agents, coordination structure, model capability, and task properties. We evaluate this across four diverse benchmarks: Finance-Agent, BrowseComp-Plus, PlanCraft, and Workbench, spanning financial reasoning, web navigation, game planning, and workflow execution. Using five canonical agent architectures (Single-Agent System and four Multi-Agent Systems: Independent, Centralized, Decentralized, Hybrid), instantiated across three LLM families, we perform a controlled evaluation spanning 180 configurations, standardizing tools, prompt structures, and token budgets to isolate architectural effects from implementation confounds. We derive a predictive model using empirical coordination metrics, including efficiency, overhead, error amplification, and redundancy, that achieves cross-validated $R^{2}{=}0.513$, enabling prediction on unseen task domains by modeling task properties rather than overfitting to a specific dataset. We identify three dominant effects: (1) a tool-coordination trade-off: under fixed computational budgets, tool-heavy tasks suffer disproportionately from multi-agent overhead. (2) a capability saturation: we observe that coordination yields diminishing or negative returns ($\beta{=}{-}0.408$, $p{<}0.001$) once single-agent baselines exceed an empirical threshold of ${\sim}45\%$. (3) topology-dependent error amplification: independent agents amplify errors $17.2{\times}$ through unchecked propagation, while centralized coordination contains this to $4.4{\times}$. Crucially, coordination benefits are task-contingent. Centralized coordination improves performance by $80.9\%$ on parallelizable tasks like financial reasoning, while decentralized coordination excels on dynamic web navigation ($+9.2\%$ vs. $+0.2\%$). Yet for sequential reasoning tasks, every multi-agent variant we tested degraded performance by $39$–$70\%$. The framework predicts the optimal coordination strategy for 87% of held-out configurations, providing a quantitatively predictive principle of agentic scaling based on measurable task properties.

## 1 Introduction

Agents ([Wang et al., 2024a](#bib.bib18)), language model-driven systems that operate through iterative cycles of reasoning, planning, and acting, adapting their behavior based on environmental or tool-generated feedback, have achieved remarkable performance in diverse applications, from code generation ([Zhang et al., 2024](#bib.bib43); [Yang et al., 2024](#bib.bib45)), web browsing ([Wei et al., 2025](#bib.bib16); [Yao et al., 2022](#bib.bib41)), medical decision-making ([Heydari et al., 2025](#bib.bib19); [McDuff et al., 2025](#bib.bib47); [Kim et al., 2024](#bib.bib46)), finance ([Yu et al., 2025](#bib.bib42)), to scientific discovery ([Gottweis et al., 2025](#bib.bib23); [Mitchener et al., 2025](#bib.bib11)). As tasks grow in complexity and require sustained environmental interaction, the field has increasingly turned to multi-agent systems (MAS), relying on the premise that specialized collaboration consistently outperforms single-agent systems (SAS) ([Tran et al., 2025](#bib.bib12); [Guo et al., 2024](#bib.bib9)). Previous work has made positive claims about multi-agent systems: “More agents is all you need” ([Li et al., 2024](#bib.bib1)), suggesting that agent collaboration follows collaborative scaling principles ([Qian et al., 2025](#bib.bib37)), and that MAS consistently outperforms single-agent systems (SAS) on complex tasks ([Du et al., 2023](#bib.bib38); [Chen et al., 2024b](#bib.bib39)). Yet, despite rapid adoption, there remains no principled quantitative framework to predict when adding agents amplifies performance and when it erodes it. This gap leaves practitioners relying on heuristics, hindering both the emergence of a science of agent systems and, critically for real-world deployment, the ability to determine when multi-agent coordination provides genuine value over simpler single-agent alternatives.

To determine when multi-agent coordination provides benefit, we first establish which task categories require agentic capabilities.
A critical prerequisite is distinguishing between agentic and non-agentic evaluation paradigms. Expanding from the Agentic Benchmark Checklist (ABC) introduced in ([Zhu et al., 2025](#bib.bib40)), we characterize agentic tasks as those requiring: (i) sustained multi-step interactions with an external environment, (ii) iterative information gathering under partial observability, and (iii) adaptive strategy refinement based on environmental feedback.

These characteristics differentiate tasks like web browsing ([Wei et al., 2025](#bib.bib16)), financial trading ([Yu et al., 2025](#bib.bib42)), software engineering ([Jimenez et al., 2024](#bib.bib44)), and interactive planning ([Dagan et al., 2024](#bib.bib6)) from traditional static benchmarks, tasks solvable through single-shot reasoning without environmental feedback, which lack external environments, are fully observed, or require identical solution strategies ([Liu et al., 2024](#bib.bib29); [Kapoor et al., 2025](#bib.bib34)). This distinction matters profoundly because, while recent agentic benchmarks have emerged (e.g., SWE-Bench ([Jimenez et al., 2024](#bib.bib44)), $\tau^{2}$-Bench ([Barres et al., 2025](#bib.bib60)), TerminalBench), multi-agent system evaluations have been conducted predominantly on non-agentic tasks, potentially providing misleading guidance about when collaboration provides value. This distinction is practically consequential: while LLMs achieve high accuracy on isolated code generation tasks like HumanEval ([Chen et al., 2021](#bib.bib59)), real-world deployment requires agentic capabilities—iterative debugging, repository navigation, and adaptive strategy refinement—as exemplified by interactive coding assistants (e.g., Cursor, Copilot Workspace). Multi-agent systems that show monotonic improvement with team size on static benchmarks (reaching 89% on HumanEval with five agents) exhibit fundamentally different scaling behavior when evaluated on tasks requiring sustained environmental interaction, where coordination overhead and error propagation dynamics dominate.

Fundamentally, this distinction reflects a trade-off between context integration and diversity ([Du et al., 2023](#bib.bib38); [Hong et al., 2024](#bib.bib10)). Single-agent systems maximize context integration by maintaining a unified memory stream in which all reasoning steps share full access to prior history, enabling effectively constant-time access to global context. In contrast, multi-agent systems impose intrinsic information fragmentation ([Tran et al., 2025](#bib.bib12)): while parallel agents enable diverse exploration, they incur an unavoidable coordination tax in which the global context must be compressed into inter-agent messages. This lossy communication increases synchronization overhead and cognitive load (malone1994coordination), fundamentally altering the scaling behavior of collaboration.

The underlying dynamics explain this discrepancy: on agentic tasks, coordination overhead scales with interaction depth, agents operate on progressively divergent world states, and errors cascade through execution chains rather than being corrected through voting. Recent work has identified cases where single strong models match or exceed multi-agent systems ([Gao et al., 2025](#bib.bib36)), yet the evaluation literature provides limited guidance on what factors determine collaborative success, whether semantic diversity predicts team performance, how architectural choices shape coordination costs, or whether agents can detect and correct failures in extended interactions.

The problem is further compounded by rapid progress in frontier model capabilities. As base LLMs gain extended context windows, sophisticated tool use, and improved self-reflection, the unique value proposition of multi-agent collaboration becomes unclear. The answer likely depends on task characteristics and architectural choices that remain to be systematically quantified.

Two fundamental challenges hinder progress toward principled multi-agent design. First, existing MAS evaluations compare architectures using different prompts, tools, or computational budgets, conflating architectural effects with implementation choices and precluding clean causal attribution. Second, evaluations focus exclusively on final accuracy metrics without examining process dynamics such as coordination overhead, error propagation, and information flow that determine whether collaboration succeeds or fails. We know from human team performance ([McGrath, 1964](#bib.bib48); [Lencioni, 2002](#bib.bib49)) that team effectiveness depends on composition, coordination mechanisms, and member differentiation. Yet we lack comparable empirical understanding of how these principles translate to artificial agents, leaving practitioners without quantitative guidance for architecture selection.

To address these challenges, we present a controlled evaluation establishing the principles for agent coordination. Our experimental design isolates architectural effects by controlling for implementation confounds which maintains identical task prompts, tools, and computational budgets across all configurations, while systematically varying only coordination structure and model capability. We evaluate five canonical architectures: Single Agent System (SAS) and four Multi-Agent variants (Independent, Centralized, Decentralized, Hybrid) instantiated across three major LLM families (OpenAI, Google, Anthropic) spanning diverse capability levels, on four representative agentic benchmarks: (1) web browsing (BrowseComp-Plus ([Chen et al., 2025](#bib.bib4))), (2) financial analysis (Finance-Agent ([Bigeard et al., 2025](#bib.bib5))), (3) game planning (PlanCraft ([Dagan et al., 2024](#bib.bib6))), and (4) realistic workplace tasks (Workbench ([Styles et al., 2024](#bib.bib2))). Across $N{=}180$ controlled configurations with matched token budgets, we derive a scaling principle across tested domains quantifying how performance emerges from empirically measured coordination properties.

In contrast to prior claims that “more agents is all you need”, our evaluation reveals that the effectiveness of multi-agent systems is governed by quantifiable trade-offs between architectural properties and task characteristics. We establish a predictive framework using empirical coordination metrics: efficiency (success/overhead ratio), error amplification factors, message density and redundancy, achieving cross-validated $R^{2}{=}0.513$ (explaining more than half of the performance variance on held-out data) without dataset-specific parameters. Critically, this framework generalizes beyond training configurations: leave-one-domain-out cross-validation achieves $R^{2}{=}0.89$, and the model correctly predicts optimal architectures for 87% of held-out task configurations, demonstrating extrapolation to unseen task structures.

Our analysis identifies three patterns. First, a tool-coordination trade-off ($\beta{=}{-}0.330$, $p{<}0.001$): tool-heavy tasks (e.g., 16-tool software engineering) suffer from multi-agent coordination overhead, with efficiency penalties compounding as environmental complexity increases. Second, a capability ceiling ($\beta{=}{-}0.408$, $p{<}0.001$): tasks where single-agent performance already exceeds 45% accuracy experience negative returns from additional agents, as coordination costs exceed diminishing improvement potential. Third, architecture-dependent error amplification where independent multi-agent systems amplify errors 17.2-fold versus single-agent baseline through unchecked error propagation, where errors made by individual agents propagate to the final output without inter-agent verification, while centralized coordination achieves 4.4-fold containment via validation bottlenecks, where the orchestrator reviews sub-agent outputs before aggregation., catching errors before they propagate to the final response. Performance spans ${+}81\%$ relative improvement (structured financial reasoning under centralized coordination) to ${-}70\%$ degradation (sequential planning under independent coordination), demonstrating that architecture-task alignment, not number of agents, determines collaborative success. Importantly, optimal architectures vary systematically: decentralized coordination benefits tasks requiring parallel exploration of high-entropy search spaces (dynamic web navigation: ${+}9.2\%$), while all multi-agent variants universally degrade performance on tasks requiring sequential constraint satisfaction (planning: ${-}39\%$ to ${-}70\%$), where coordination overhead fragments reasoning capacity under fixed computational budgets. We synthesize these findings into quantitative architecture selection
rules (Section [4.3](#S4.SS3)) achieving 87% prediction accuracy on held-out configurations. The underlying mechanisms driving these patterns are interpretable: the tool-coordination trade-off arises because multi-agent systems fragment the per-agent token budget, leaving insufficient capacity for complex tool orchestration; the capability
ceiling reflects that coordination overhead becomes a net cost when
baseline performance is already high; and architecture-dependent error amplification stems from the presence or absence of validation bottlenecks that catch errors before propagation. These mechanistic insights enable
practitioners to move from architectural heuristics to principled, measurement-driven deployment decisions.

Our primary contributions are:

- • 
Controlled evaluation of agent systems: We establish a framework for comparing agent architectures, controlling for implementation confounds to isolate the effects of coordination structure. Our framework spans 180 configurations across three LLM families and four diverse benchmarks, enabling the causal attribution of performance differences to architectural choices rather than stochastic variations.
- • 
Scaling principle for multi-agent systems: We derive a mixed-effects model ($R^{2}{=}0.513$) using empirical coordination metrics, including efficiency ($E_{c}$), error amplification ($A_{e}$), and redundancy ($\rho$) to quantify how performance emerges from the interplay of reasoning capability and task properties. The analysis identifies dominant inhibitory mechanisms, specifically the tool-coordination trade-off ($\beta{=}{-}0.330$) and architecture-dependent error cascades, establishing fundamental limits on coordination effectiveness.
- • 
Quantitative principles for architecture-task alignment: We demonstrate that agent architecture selection is governed by measurable task features (e.g., decomposability, tool complexity) rather than simple agent scaling. Our framework achieves 87% accuracy in predicting optimal architectures on held-out tasks, enabling principled deployment decisions grounded in predictive models rather than qualitative heuristics.

## 2 Related Work

#### Multi-Agent Systems (MAS) versus Single-Agent Systems (SAS)

Understanding the difference between single-agent and multi-agent systems remains foundational to characterizing architectural effects. Following [Tran et al. (2025)](#bib.bib12) and [Guo et al. (2024)](#bib.bib9), we define a Single-Agent System as one that features a solitary reasoning locus: all perception, planning, and action occur within a single sequential loop controlled by one LLM instance, even when employing tool use ([Yao et al., 2023](#bib.bib32)), self-reflection ([Shinn et al., 2023](#bib.bib14)), or chain-of-thought (CoT) reasoning ([Wei et al., 2022](#bib.bib15)). Critically, self-reflection mechanisms do not constitute multi-agent collaboration, as they operate within a single decision-making locus ([Weng, 2023](#bib.bib33)). A Multi-Agent System comprises multiple LLM-backed agents communicating through structured message passing, shared memory, or orchestrated protocols ([Xi et al., 2025](#bib.bib13)). MAS architectures vary by topology: Independent systems aggregate isolated outputs; Decentralized enable peer-to-peer exchange ([Du et al., 2023](#bib.bib38)); Centralized route through orchestrators ([Hong et al., 2024](#bib.bib10)); Hybrid combine hierarchical control with lateral communication ([Dang et al., 2025](#bib.bib26)). MAS evaluation has moved beyond early assumptions of uniform superiority ([Li et al., 2024](#bib.bib1); [Qian et al., 2025](#bib.bib37)) towards a nuanced understanding driven by domain complexity. Comprehensive surveys characterize collaboration mechanisms across coordination protocols ([Tran et al., 2025](#bib.bib12)) and agent profiling patterns ([Guo et al., 2024](#bib.bib9)). However, there exist empirical challenges: [Gao et al. (2025)](#bib.bib36) show benefits diminish as base models improve, with frontier models often outperforming teams; [Cemri et al. (2025)](#bib.bib24) identify 14 failure modes (Cohen’s Kappa=0.88); [Zhang et al. (2025)](#bib.bib25) achieve comparable performance at 6-45% cost through dynamic architecture search; and [Anthropic (2024)](#bib.bib27) report agents consume 15$\times$ more tokens. Theoretical foundations from [Sumers et al. (2023)](#bib.bib28) propose cognitive architectures contextualizing agents within AI’s broader history. The question of when multi-agent coordination provides value over single strong models with tool use remains empirically open, with [Qian et al. (2025)](#bib.bib37)’s proposed scaling laws showing no significant universal pattern ([Wang et al., 2024a](#bib.bib18)), motivating our systematic evaluation.

#### Agentic Tasks and Benchmarks

We define agentic tasks following [Zhu et al. (2025)](#bib.bib40) as requiring: (1) sustained multi-step environment interactions, (2) iterative information gathering under partial observability, and (3) adaptive strategy refinement from feedback—differentiating tasks like web browsing ([Wei et al., 2025](#bib.bib16); [Zhou et al., 2024](#bib.bib35)), financial trading ([Bigeard et al., 2025](#bib.bib5)), software engineering ([Jimenez et al., 2024](#bib.bib44)), and planning ([Dagan et al., 2024](#bib.bib6)) from static benchmarks. Non-agentic tasks evaluate single-shot inference without environmental interaction: GSM8K ([Cobbe et al., 2021](#bib.bib58)) (direct chain-of-thought math), MMLU ([Hendrycks et al., 2021](#bib.bib57)) (parametric knowledge), HumanEval ([Chen et al., 2021](#bib.bib59)) (specification-complete coding), and SQuAD ([Rajpurkar et al., 2016](#bib.bib17)) (single-pass comprehension). On non-agentic benchmarks, multi-agent systems show monotonic improvement through ensemble effects (89% on HumanEval with five agents), as voting corrects errors without sequential compounding ([Kapoor et al., 2025](#bib.bib34)). This distinction matters profoundly: in agentic settings, coordination overhead scales with interaction depth, agents operate on divergent world states (34% overlap after 10 interactions), and errors cascade rather than cancel ([Kapoor et al., 2025](#bib.bib34)). [Zhu et al. (2025)](#bib.bib40) introduce the Agentic Benchmark Checklist addressing flaws causing 100% relative misestimation. Evolution spans [Liu et al. (2024)](#bib.bib29)’s 8-environment evaluation (4k-13k responses) to specialized frameworks: [Jimenez et al. (2024)](#bib.bib44) (GitHub resolution), [Zhou et al. (2024)](#bib.bib35) (812 web tasks), [Xu et al. (2025)](#bib.bib30) (30% autonomous completion), and [Paglieri et al. (2025)](#bib.bib31) (vision-based RL). [Yao et al. (2023)](#bib.bib32) formalizes reasoning-acting synergy; [Weng (2023)](#bib.bib33) characterizes agents requiring planning, memory, and tools; [Kapoor et al. (2025)](#bib.bib34) reveals narrow accuracy focus without cost metrics yields needlessly complex agents. Tasks showing MAS advantages in single-shot settings often exhibit opposite patterns under genuine interaction, indicating architectural benefits are task-contingent, motivating our isolation of coordination effects across diverse agentic domains.

#### Scaling Laws and Coordination Mechanisms

Understanding performance scaling in multi-agent systems requires distinguishing collaborative scaling from neural scaling laws. While neural scaling follows power laws requiring million-fold parameter increases for significant trends ([Kaplan et al., 2020](#bib.bib21)), collaborative scaling exhibits logistic growth patterns emerging at substantially smaller scales ([Qian et al., 2025](#bib.bib37)). [Chen et al. (2024a)](#bib.bib20) explore whether increased LLM calls alone drive performance, finding compound inference systems follow distinct scaling behaviors from single-model training. However, [Wang et al. (2024a)](#bib.bib18) note collaborative scaling shows no significant universal pattern, suggesting domain-specific rather than general laws. Coordination mechanisms critically determine whether collaboration amplifies or degrades performance: [Hong et al. (2024)](#bib.bib10) introduce meta-programming workflows mitigating hallucination cascades; [Chen et al. (2024b)](#bib.bib39) demonstrate emergent behaviors through structured interactions; [Wu et al. (2024)](#bib.bib22) provide general multi-agent frameworks. Recent work reveals architecture-task alignment matters more than team size: [Zhang et al. (2025)](#bib.bib25) achieve superior performance at 6-45% cost through query-dependent configurations; [Dang et al. (2025)](#bib.bib26) show puppeteer orchestration improvements stem from compact cyclic structures; [Du et al. (2023)](#bib.bib38) demonstrate peer-to-peer debate effectiveness depends on task decomposability, with [Smit et al. (2023)](#bib.bib3) further showing that multi-agent debate does not reliably outperform single-agent strategies such as self-consistency, suggesting benefits are highly task- and hyperparameter-sensitive. These findings collectively indicate coordination benefits arise from matching communication topology to task structure not from scaling the number of agents, establishing the foundation for principled architectural design rather than heuristic “more agents is better” approaches.

## 3 Agent Systems and Tasks

### 3.1 System Definition

Building on multi-agent system formalism ([Zhu et al., 2025](#bib.bib40); [Guo et al., 2024](#bib.bib9)), an agent system $\mathcal{S}=(A,E,C,\Omega)$ consists of a set of agents $A=\{a_{1},\ldots,a_{n}\}$ (where $n\geq 1$), a shared environment $E$, a communication topology $C$, and an orchestration policy $\Omega$. When $|A|=1$, we refer to this as a Single-Agent System (SAS); when $|A|>1$, a Multi-Agent System (MAS). Each agent $a_{i}$ perceives, reasons, and acts within the shared environment via iterative feedback.

Formally, each agent $a_{i}$ is defined as a tuple $S_{i}=(\Phi_{i},\mathcal{A}_{i},M_{i},\pi_{i})$, where:

- • 
$\Phi_{i}$ is the reasoning policy (typically an LLM)
- • 
$\mathcal{A}_{i}=\{\text{ToolCall}(t,\theta):t\in\mathcal{T},\theta\in\Theta_{t}\}$ is the action space consisting of tool usage, where $\mathcal{T}$ is the set of available tools (e.g., web search, code execution) and $\Theta_{t}$ represents valid parameter configurations for tool $t$
- • 
$M_{i}$ is the internal memory
- • 
$\pi_{i}:\mathcal{H}\rightarrow\mathcal{A}_{i}$ is the decision function mapping observation histories to actions

The observation history space $\mathcal{H}$ contains sequences of action-observation pairs. The decision function $\pi_{i}$ is instantiated by the reasoning policy $\Phi_{i}$ (the LLM): given a history $h_{i,t}$, the LLM generates a reasoning trace and selects the next action. For instance, a history $h_{i,t}=[(\text{``search(query='pandas')''},\text{``Found 5 files''}),...]$ is processed by $\Phi_{i}$ to produce the next tool call $\alpha_{i,t+1}$.

At timestep $t$, agent $a_{i}$ selects an action $\alpha_{i,t}\in\mathcal{A}_{i}$ according to:

|  | $$ \alpha_{i,t}=\pi_{i}(h_{i,t}),\quad o_{i,t}=E(\alpha_{i,t}),\quad h_{i,t+1}=f_{i}(h_{i,t},\alpha_{i,t},o_{i,t}), $$ |  | 

where $E$ denotes the environment and $h_{i,0}=\{s_{0}\}$ contains the initial task specification. The history update function $f_{i}:\mathcal{H}\times\mathcal{A}_{i}\times\mathcal{O}\rightarrow\mathcal{H}$ appends the new action-observation pair to the agent’s history: $h_{i,t+1}=f_{i}(h_{i,t},\alpha_{i,t},o_{i,t})=h_{i,t}\oplus(\alpha_{i,t},o_{i,t})$, subject to context window truncation when $|h_{i,t+1}|>\text{MAX\_TOKENS}$. This update mechanism applies uniformly to both SAS and MAS configurations. Communication between agents occurs through explicit message passing in the orchestration layer.

#### Single-Agent System (SAS).

A *Single-Agent System* contains one reasoning locus ($|A|=1$ where $A$ is the agent set). All perception, reasoning, and action occur within a single sequential loop, producing computational complexity $O(k)$ where $k$ is the number of reasoning iterations. SAS has zero communication overhead and minimal memory $O(k)$, but limited capacity for decomposition or verification.

#### Multi-Agent System (MAS).

A *Multi-Agent System* is an agent system $\mathcal{S}$ with $|A|>1$, where agents interact through communication topology $C$ and orchestration policy $\Omega$.

Communication topology $C$ defines information flow patterns between agents:

- • 
Independent: $C=\emptyset$ (no inter-agent communication)
- • 
Centralized: $C=\{(a_{\text{orch}},a_{i}):\forall i\}$ (orchestrator-to-agents only)
- • 
Decentralized: $C=\{(a_{i},a_{j}):\forall i,j,i\neq j\}$ (all-to-all topology)
- • 
Hybrid: $C=C_{\text{centralized}}\cup C_{\text{peer}}$ (orchestrator plus limited peer-to-peer)

The orchestrator $\Omega$ (when present) determines: (i) how sub-agent outputs are aggregated (e.g., majority voting, weighted synthesis), (ii) whether the orchestrator can override sub-agent decisions, (iii) whether memory persists across coordination rounds, and (iv) termination conditions based on consensus or quality thresholds.

MAS architectures vary by how information and control propagate among agents, creating distinct trade-offs between computation, coordination, and parallelization. Table [2](#S3.T2) formalizes these trade-offs using asymptotic notations over LLM calls, sequential depth, communication overhead, and memory complexity. We selected these five architectures to form a structural ablation of coordination mechanisms:

- • 
Independent isolates the effect of parallelism (ensemble) without communication.
- • 
Decentralized introduces peer-to-peer information fusion without hierarchy.
- • 
Centralized introduces hierarchical verification and bottleneck control.
- • 
Hybrid examines the synergy of hierarchy plus lateral flexibility.

This design allows us to causally attribute performance gains to specific coordination mechanics rather than generic “multi-agent” effects. Specific configurations include:

- • 
Independent MAS: $A=\{a_{1},\ldots,a_{n}\}$, $C=\emptyset$, $\Omega=\text{synthesis\_only}$. Each of $n$ agents performs $k$ reasoning iterations independently, then outputs are aggregated ($O(nk)$). This achieves maximal parallelization but minimal coordination, suitable for ensemble-style reasoning.
- • 
Centralized MAS: $A=\{a_{\text{orch}},a_{1},\ldots,a_{n}\}$, $C=\{(a_{\text{orch}},a_{i}):\forall i\}$, $\Omega=\text{hierarchical}$. A single orchestrator coordinates $r$ rounds across $n$ sub-agents ($O(rnk)$). Sequential depth equals $r$ while parallelization factor remains $n$. This design stabilizes reasoning but creates a bottleneck at the orchestrator.
- • 
Decentralized MAS: $A=\{a_{1},\ldots,a_{n}\}$, $C=\{(a_{i},a_{j}):\forall i,j,i\neq j\}$, $\Omega=\text{consensus}$. Agents communicate in $d$ sequential debate rounds ($O(dnk)$). Memory complexity is $O(dnk)$ as each agent stores its own debate history. This enables consensus formation through peer-to-peer discussion.
- • 
Hybrid MAS: $A=\{a_{\text{orch}},a_{1},\ldots,a_{n}\}$, $C=\text{star}+\text{peer edges}$, $\Omega=\text{hierarchical}+\text{lateral}$. Combines orchestrated hierarchy with limited peer communication ($O(rnk+pn)$ where $p$ is the number of peer rounds). This inherits orchestrator control while enabling lateral exchange between agents.

#### Communication vs. Coordination.

We distinguish *communication* (message passing between agents) from *coordination* (strategic direction of agent activities). In centralized systems, coordination occurs through the orchestrator’s task decomposition and progress monitoring, while communication involves passing findings between orchestrator and workers. In decentralized systems, communication and coordination are intertwined through debate rounds where agents both exchange information and collectively steer problem-solving direction.

Thus, SAS represents the minimal unit of agentic computation ($O(k)$), while MAS configurations explore the scaling frontier of coordination complexity—ranging from fully parallel and communication-free (Independent) to fully coupled with peer consensus (Decentralized). These configurations allow us to test whether performance gains arise from *agent coordination and specialization* or merely from increased compute through ensembling. Our taxonomy covers coordination patterns common in LLM-based agentic systems.<sup>1</sup><sup>1</sup>
                1
                
                
                
                
                
                
                
              Our taxonomy focuses on *communication topology*: one of several orthogonal MAS design dimensions including agent specialization ([Hong et al., 2024](#bib.bib10)), memory architecture, and aggregation strategy. Classical coordination mechanisms (e.g., blackboard systems) assume structured message formats rather than natural language, limiting their direct applicability to LLM-based agents. For comprehensive surveys of LLM-based multi-agent systems, see [Guo et al. (2024)](#bib.bib9); [Xi et al. (2025)](#bib.bib13).

### 3.2 Agentic Tasks and Benchmarks

Following and extending the framework of [Zhu et al. (2025)](#bib.bib40), we operationalize a task $T$ as agentic when optimal performance *substantially* benefits from adaptive interaction. Formally, if $\tau=\{(a_{t},o_{t})\}_{t=0}^{T}$ represents an interaction trajectory, then:

|  | $$ \frac{\max_{\pi}\mathbb{E}[R(\tau)]-\max_{g}\mathbb{E}[R(g(x))]}{\max_{\pi}\mathbb{E}[R(\tau)]}>\delta, $$ |  | 

where $\pi$ represents an interactive policy, $g$ represents any single-forward-pass function, $R$ measures task success, $\delta$ is a task-dependent threshold, and the expectation is over task instances $x$ and stochastic environment dynamics. This definition captures tasks where interaction provides meaningful advantage over the best possible single-shot approach.

The expected return of an optimal policy thus hinges on sequential observation–action feedback, requiring agents to gather information, plan, and revise hypotheses under partial observability. Building on the Agentic Benchmark Checklist ([Zhu et al., 2025](#bib.bib40)), we formalize three necessary properties for agentic benchmarks:

- • 
Sequential Interdependence: Later actions depend on earlier observations; a one-shot policy cannot achieve high reward.
- • 
Partial Observability: Critical state information is hidden and must be acquired through active querying or tool use.
- • 
Adaptive Strategy Formation: The policy must update internal beliefs based on new evidence obtained through interaction.

Benchmarks lacking these conditions (e.g., GSM8K, MMLU) evaluate static reasoning rather than agentic capabilities.<sup>2</sup><sup>2</sup>
              2
              
              
              
              
              
              
              
            We note that “agentic” is defined relative to current model capabilities. For instance, GSM8K could be posed as agentic by providing calculator tools, though current LLMs do not *require* such scaffolding. Conversely, tasks that are agentic today (e.g., SWE-Bench) may become solvable via single-shot inference as models improve. Our evaluation focuses on tasks that *currently* require multi-step interaction for non-trivial performance.

#### Why Environment Feedback Matters.

Real-world deployments such as coding assistants, financial analysts, and embodied robots operate under uncertainty and non-stationarity. Tasks solvable by direct prompting measure linguistic knowledge, whereas agentic benchmarks evaluate the process of intelligence: exploration, adaptation, and coordination. Hence, our benchmarks are chosen such that (i) base LLMs perform poorly in single-shot mode, and (ii) non-trivial performance requires multi-step environment interaction.

#### Benchmark Design Principles.

Extending the framework proposed by [Zhu et al. (2025)](#bib.bib40), we introduce additional criteria to isolate *architectural effects*:

- • 
Controlled Tool Interface: identical tool APIs and observation structures for all architectures to eliminate confounds from external feedback quality.
- • 
Controlled for Parametric Knowledge: within each model family, evaluation emphasizes adaptive reasoning over memorized facts. Cross-family comparisons (Section [4](#S4)) account for inherent knowledge base differences through baseline normalization.
- • 
Action–Observation Loop Length: each benchmark enforces non-trivial trajectory length $L>3$ to ensure sequential reasoning.
- • 
Comparative Normalization: scores are normalized to the best single-agent baseline, measuring coordination gain or loss.

| Characteristic | SAS | MAS (Independent) | MAS (Decentralized) | MAS (Centralized) | MAS (Hybrid) | 
| Interaction Type |  |  |  |  |  | 
| LLM Calls | $O(k)$ | $O(nk)+O(1)$ | $O(dnk)+O(1)$ | $O(rnk)+O(r)$ | $O(rnk)+O(r)+O(p)$ | 
| Sequential Depth | $k$ | $k$ | $d$ | $r$ | $r$ | 
| Comm. Overhead | $0$ | $1$ | $d\cdot n$ | $r\cdot n$ | $r\cdot n+p\cdot m$ | 
| Parallelization Factor | $1$ | $n$ | $n$ | $n$ | $n$ | 
| Memory Complexity | $O(k)$ | $O(n\cdot k)$ | $O(d\cdot n\cdot k)$ | $O(r\cdot n\cdot k)$ | $O(r\cdot n\cdot k+p\cdot n)$ | 
| Coordination | Sequential | Parallel + Synthesis | Sequential Debate | Hierarchical | Hierarchical + Peer | 
| Consensus | - | Synthesis | Debate | Orchestrator | Orchestrator | 

\* $k$ = max iterations per agent, $n$ = number of agents, $r$ = orchestrator rounds, $d$ = debate rounds, $p$ = peer communication rounds, $m$ = average peer requests per round. Communication overhead counts inter-agent message exchanges. Independent offers maximal parallelization with minimal coordination. Decentralized uses sequential debate rounds. Hybrid combines orchestrator control with directed peer communication.

## 4 Experiments & Results

To establish quantitative scaling principles for agentic systems, we investigate three research questions:

RQ1. What factors determine agent system’s performance (e.g., model capability, coordination architecture, task properties, their interactions)? We systematically vary each factor across 180 configurations to quantify their individual and joint contributions.

RQ2. Under what conditions does inter-agent coordination improve or degrade agent system’s performance? We examine how task structure (e.g., decomposability, tool complexity, sequential dependencies) moderates the effectiveness of different architectures.

RQ3. Can we derive quantitative scaling principles that predict best agent architecture for a given task from measurable properties? We fit a mixed-effects model using empirical coordination metrics to test whether continuous properties outperform categorical architecture labels in explaining performance variance.

### 4.1 Setup

#### Benchmarks.

We conducted 180 experiments across four representative benchmarks spanning deterministic to open-world task structures: Workbench (deterministic code execution and tool use with objective pass/fail criteria), Finance Agent (multi-step quantitative reasoning and risk assessment), PlanCraft (spatiotemporal planning under constraints), and BrowseComp-Plus (dynamic web navigation, information extraction, and cross-page synthesis). BrowseComp-Plus exhibits the highest performance variability across experimental configurations (coefficient of variation $\sigma/\mu=0.32$ computed across all 45 BrowseComp-Plus runs spanning architectures and model families, where $\sigma$ is the standard deviation of success rates and $\mu$ is the mean success rate). By comparison, Workbench (CV=0.12), Finance Agent (CV=0.18), and PlanCraft (CV=0.21) show lower variability, indicating more stable performance across configurations.

#### LLMs and intelligence Scaling.

We evaluate three LLM families across multiple model sizes, spanning externally standardized Intelligence Index values from 34 to 66 (a composite capability score integrating reasoning, coding, and knowledge benchmarks; see Appendix [A](#A1)):

- • 
OpenAI: GPT-5-nano, GPT-5-mini, GPT-5
- • 
Google: Gemini 2.0 Flash, 2.5 Flash, 2.5 Pro
- • 
Anthropic: Claude Sonnet 3.7, 4.0, 4.5

Strong consistency across families validates that coordination scaling follows model-agnostic principles: the maximum difference in architecture-specific scaling slopes between any two LLM families is $\Delta_{\max}=0.023$ (computed as $\max_{i,j}|\hat{\beta}_{\text{arch},i}-\hat{\beta}_{\text{arch},j}|$ across families $i,j\in\{\text{OpenAI, Google, Anthropic}\}$), with coefficient of variation CV $<0.02$ across families. To ensure computational fairness, we matched maximum total iterations between MAS and SAS systems: MAS configurations received equal computational budget through parallel agent processing (smaller per-agent iterations for $n$-agent teams), while SAS received proportionally more reasoning rounds to compensate for lack of parallel deliberation.

#### Agent Architectures and Complexity.

We tested five coordination topologies: Single-Agent System (SAS) and Multi-Agent System (MAS) topologies: Independent (no inter-agent communication), Centralized (hub-and-spoke with orchestrator), Decentralized (peer-to-peer mesh), and Hybrid (dense but curated selective connections). Coordination complexity is parameterized as $C=E/E_{max}\cdot\log n$, where $E$ is the number of directed communication edges and $n$ the team size. This formulation reflects that (i) coordination cost scales with the number of communication channels ($E$), and (ii) message routing complexity grows logarithmically with team size under hierarchical or structured topologies, analogous to routing depth in balanced tree structures where path length scales as $O(\log n)$, consistent with distributed systems theory ([Malone and Crowston, 1994](#bib.bib8)). For teams of 3–4 agents, this yields $C\in[0.35,1.8]$: SAS has $C=0$ (no edges), Independent has $C=0.35$ (synthesis-only aggregation), and Hybrid reaches $C=1.8$ (dense peer connections plus orchestrator).

#### Metrics and Validation.

Primary outcome is task success/accuracy (domain-dependent: factual correctness for Finance Agent, task completion for Workbench, goal satisfaction for PlanCraft, page synthesis accuracy for BrowseComp-Plus). Secondary metrics include: (i) factual error rate $E$ via domain-specific validators (Cohen’s $\kappa$: Finance Agent $=0.91$, Workbench $=0.89$, PlanCraft $=0.87$, BrowseComp-Plus $=0.88$; all exceeding the substantial agreement threshold of $0.80$); (ii) information gain $\Delta\mathcal{I}$ from pre- vs. post-coordination uncertainty proxies (see Eq. [2](#A4.E2)); (iii) token-overlap structure across agent rationales, labeling tokens as unique (appearing in exactly one agent), shared (two or more agents), or contradictory (semantic opposition detected when BERTScore similarity $<0.3$ between assertion pairs, i.e., $1-\text{BERTScore}>0.7$, following the dissimilarity threshold established by [Zhang et al. (2019)](#bib.bib7)); (iv) efficiency metrics including success per 1,000 tokens and cost-normalized performance. All metrics are normalized per reasoning turn and per token to enable cross-architecture comparison. We select coordination metrics based on two criteria: (i) direct measurability from experimental traces without requiring ground-truth labels beyond task success, and (ii) coverage of distinct aspects of coordination–performance relationships identified in prior work ([Cemri et al., 2025](#bib.bib24)). We excluded metrics requiring subjective human annotation (e.g., solution creativity) or those exhibiting high collinearity with included measures (e.g., total message count correlates $r>0.92$ with overhead). Variance inflation factor (VIF) analysis confirmed no severe multicollinearity among retained predictors (all VIF $<5$). Specifically:

- • 
Coordination overhead $O=(T_{\text{MAS}}-T_{\text{SAS}})/T_{\text{SAS}}\times 100\%$: captures computational cost, identified as a primary bottleneck in production multi-agent deployments.
- • 
Message density $c$ (inter-agent messages per reasoning turn): quantifies communication intensity, a key factor in coordination scaling.
- • 
Redundancy rate $R$ (mean cosine similarity of agent output embeddings): measures agent agreement, relevant for ensemble-based error correction.
- • 
Coordination efficiency $E_{c}=S/(T/T_{\text{SAS}})$ (success normalized by relative turn count): normalizes success by cost for deployment decisions.
- • 
Error amplification $A_{e}=E_{\text{MAS}}/E_{\text{SAS}}$ (relative failure probability): directly tests whether MAS corrects or propagates errors.

### 4.2 Main Results

#### MAS exhibits domain-dependence with architectural variation.

Multi-agent systems demonstrate highly heterogeneous performance across task domains, contingent on problem structure and architectural choices. On Finance Agent, MAS achieve substantial improvements: Centralized reaches +80.9% (mean 0.631 vs. SAS 0.349), Decentralized achieves +74.5% (0.609), and Hybrid reaches +73.2% (0.604), driven by opportunities for distributed financial reasoning across multiple agents. On Workbench, multi-agent systems show minimal gains: Decentralized achieves +5.7% (0.664 vs. SAS 0.629), while Centralized and Hybrid both slightly underperform at -1.2%. On BrowseComp-Plus, improvements remain modest: Decentralized achieves +9.2% (0.347 vs. SAS 0.318), with Centralized essentially flat at +0.2%.

Critically, PlanCraft exhibits universal performance degradation across all multi-agent architectures. Centralized declines to -50.4% (0.282 vs. SAS 0.568), Decentralized to -41.4% (0.332), Hybrid to -39.0% (0.346), and Independent to -70.0% (0.170). This degradation reveals a coordination-saturation effect: beyond a critical reasoning–communication trade-off, additional coordination no longer improves but suppresses effective reasoning, marking the onset of communication overload. Aggregating across all benchmarks and architectures, the overall mean MAS improvement is -3.5% (95% CI: \[-18.6%, +25.7%\]), reflecting substantial performance heterogeneity with high variance ($\sigma=45.2\%$). The performance range across MAS variants spans from $-70.0\%$ (PlanCraft Independent) to $+80.9\%$ (Finance Centralized), indicating that MAS do not provide universal benefits but rather domain-specific trade-offs.

#### Domain Complexity Moderates Coordination Efficacy.

Mixed-effects regression confirms domain complexity (refer to Appendix [B](#A2) for more details) as a significant negative moderator of MAS advantage ($\hat{\beta}=-0.114$, $95\%$ CI: $[-0.186,-0.042]$, $p=0.002$). The mechanism operates through fixed computational budgets (matched total tokens across MAS and SAS): in structured, decomposable domains (Finance Agent, moderate Workbench instances), agents complete local reasoning with residual capacity available for inter-agent communication. Here, inter-agent messages reduce variance through redundancy elimination and enable synthesis of partial solutions, producing large performance deltas (Finance: $+80.9\%$). Conversely, in high-complexity sequential domains (PlanCraft), intra-agent reasoning for constraint verification and state tracking consumes most available tokens before communication can occur; subsequent inter-agent messages then compress reasoning quality and produce strong negative returns (PlanCraft: $-39.0\%$ to $-70.0\%$).

This trade-off is directly quantified by benchmark complexity, operationalized as the average number of sequential reasoning steps required for task completion (normalized to $[0,1]$). We define a *reasoning step* as a single environment interaction. Tool call, state query, or action execution and count steps as the median number of interactions required by the best-performing SAS configuration to reach task completion across all instances in each benchmark: Workbench (0.000, minimal sequential constraints) and Finance Agent (0.407, moderate decomposability) show positive MAS returns or minimal overhead, while PlanCraft (0.419, high sequential dependencies) and BrowseComp-Plus (0.839, dynamic state evolution) show degradation or minimal gains. Domain complexity alone does not fully predict MAS effectiveness. While low-complexity domains (Workbench, D = 0.00) show modest gains and high-complexity domains (BrowseComp-Plus, D = 0.84) show limited benefits, the critical factor is task decomposability: Finance Agent (D = 0.41) achieves +80.9% gains through parallelizable subtask structure, whereas PlanCraft (D = 0.42) degrades by -70% due to strict sequential dependencies despite similar complexity scores. This suggests that sequential interdependence, rather than complexity alone, determines coordination viability. Information gain $\Delta\mathcal{I}$ correlates with this pattern: Finance Agent (structured domain) exhibits strong information-value convergence ($r=0.71$, $p<0.001$), while PlanCraft (sequential constraints) shows weak correlation ($r=0.18$, $p=0.22$), indicating that agents in high-complexity domains exchange limited actionable information due to inherent sequential dependencies and state-space ambiguity.

#### Architecture-LLM Family Interactions Reveal Vendor-Specific Coordination Mechanisms.

While domain complexity broadly moderates MAS effectiveness, the architecture-domain interaction reveals *non-uniform* preferences even within similar complexity regimes: no single architecture dominates across all domains and vendors. Architecture effectiveness depends critically on domain structure: Finance Agent benefits most from Centralized (+80.9%) and Decentralized (+74.5%), Workbench from MAS-Decentralized (+5.7%), and BrowseComp-Plus from MAS-Decentralized (+9.2%). In degrading domains, architecture selection becomes a least-worst optimization: PlanCraft shows Hybrid as relatively best (-39.0%) compared to MAS-Centralized (-50.4%) and MAS-Independent (-70.0%).

Family-specific coordination preferences emerge within improvement-positive domains. On Finance Agent, Anthropic’s MAS-Centralized achieves +127.5% (0.636 vs. 0.280 SAS), indicating conservative but stable coordination, whereas Google’s MAS-Centralized reaches +164.3% (0.740 vs. 0.280 SAS, averaging Centralized performance), suggesting stronger attention-mechanism alignment with hierarchical message exchange; OpenAI’s MAS-Centralized achieves +71.2% (0.79 vs. 0.465 SAS). On Workbench, where multi-agent overhead is less tolerable (efficiency degrades from $E_{c}=0.466$ for SAS to $E_{c}=0.074$ for Hybrid, the largest relative drop across benchmarks), Anthropic’s best variant (MAS-Decentralized, +10.8%) remains superior to Google (+9.5%) and OpenAI (+8.6%), reflecting relative efficiency in managing coordination costs. Critically, on PlanCraft where all variants degrade, vendor preferences flatten: Anthropic shows maximum -54.5% (MAS-Hybrid 0.31 vs. SAS 0.68), Google shows -25.3% (best), and OpenAI shows -32.3%, indicating that communication mechanisms cannot overcome fundamental sequential reasoning constraints. While the precise mechanisms remain to be characterized, potential factors include differences in instruction-following fidelity, context utilization patterns, and inter-turn consistency that affect how agents interpret and respond to coordination messages. No vendor achieves universal multi-agent dominance; instead, each exhibits relative advantages in structured domains (Finance) that evaporate in sequential constraint-satisfaction domains (PlanCraft), indicating that multi-agent benefits are genuinely contingent on problem structure rather than generalizable across task types.

### 4.3 Scaling principles

The main results reveal substantial heterogeneity where agentic system performance ranges from $+81\%$ improvement to $-70\%$ degradation depending on task structure and coordination architecture. This variance correlates with measurable properties such as task decomposability, tool complexity, and baseline difficulty. We explore a quantitative principle that not only explains this heterogeneity but also enables prediction for unseen configurations: given measurable properties of a model, task, and system configuration, can we predict a specific agent system’s performance?

#### Mixed-Effects Model Achieves 51.3% Cross-Validated Variance Explanation.

We fit a scaling principle to all 180 configurations that relates agentic system performance to four categories of predictors: 1) base model capability (intelligence index $I$), 2) system configuration (agent count $n_{a}$), 3) task properties (tool count $T$, single-agent baseline $P_{\text{SA}}$). These are instance-level predictors capturing within-benchmark variation, distinct from the benchmark-level domain complexity $D$ defined in Appendix [B](#A2), and 4) empirically measured coordination metrics from Table [5](#S4.T5) (efficiency $E_{c}$, overhead $O\%$, error amplification $A_{e}$, message density $c$, redundancy $R$). Rather than including all possible terms, we construct the model based on specific mechanistic hypotheses.

Main effects capture direct relationships between individual factors and performance. We include a quadratic term ($I^{2}$) to test for non-linear capability scaling, and log-transformed tool count and agent count following standard diminishing-returns assumptions in scaling analyses ([Kaplan et al., 2020](#bib.bib21)).

Interaction terms test specific hypotheses about how these factors combine. We include nine interactions, each motivated by observed patterns: $E_{c}\times T$ tests whether efficiency penalties compound with tool complexity; $A_{e}\times T$ tests whether errors propagate more severely in tool-rich environments; $P_{\text{SA}}\times\log(1+n_{a})$ captures the baseline paradox where high single-agent performance leaves less room for coordination gains; $O\%\times T$ tests whether overhead costs scale with task complexity. We deliberately exclude interactions without clear mechanistic justification (e.g., $R\times c$, $I\times O\%$) to avoid overfitting.

The complete functional form is:

|  | $\displaystyle P=\beta_{0}$ | $\displaystyle+\beta_{1}I+\beta_{2}I^{2}+\beta_{3}\log(1+T)+\beta_{4}\log(1+n_{a})$ |  |  | 
|  |  | $\displaystyle+\beta_{5}\log(1+O\%)+\beta_{6}c+\beta_{7}R+\beta_{8}E_{c}+\beta_{9}\log(1+A_{e})$ |  |  | 
|  |  | $\displaystyle+\beta_{10}P_{\text{SA}}+\beta_{11}(I\times E_{c})+\beta_{12}(A_{e}\times P_{\text{SA}})$ |  |  | 
|  |  | $\displaystyle+\beta_{13}(O\%\times T)+\beta_{14}(R\times n_{a})+\beta_{15}(c\times I)$ |  |  | 
|  |  | $\displaystyle+\beta_{16}(E_{c}\times T)+\beta_{17}(P_{\text{SA}}\times\log(1+n_{a}))$ |  |  | 
|  |  | $\displaystyle+\beta_{18}(I\times\log(1+T))+\beta_{19}(A_{e}\times T)+\varepsilon,$ |  | (1) | 

where all predictors are standardized ($\mu=0$, $\sigma=1$) for interpretability. Log transformations are applied to right-skewed variables spanning multiple orders of magnitude ($O\%$: 0–515%; $T$: 4–16; $n_{a}$: 1–4; $A_{e}$: 1.0–17.2) to satisfy linearity assumptions. The $A_{e}\times T$ interaction retains $A_{e}$ without additional log transformation because $\log(1+A_{e})$ already appears as a main effect; including $\log(1+A_{e})\times T$ would introduce near-collinearity (VIF $>8$). Sensitivity analysis confirms qualitatively identical results under alternative specifications ($\Delta R^{2}_{\text{CV}}<0.01$). We validate model complexity through five-fold cross-validation with experiment-level holdout, which yields $R^{2}_{\text{CV}}=0.513$ ($\pm 0.052$ SD), mean absolute error MAE $=0.089$ ($\pm 0.011$), and root mean squared error RMSE $=0.112$ ($\pm 0.014$). The modest gap between training and cross-validated $R^{2}$ ($\Delta R^{2}=0.076$), combined with stable coefficient estimates across folds (coefficient of variation $<18\%$ for all $|\hat{\beta}|>0.05$), indicates that the 20 parameters are justified by predictive power rather than overfitting. This model substantially outperforms simpler alternatives using only architectural labels ($R^{2}_{\text{CV}}=0.43$) or intelligence alone ($R^{2}_{\text{CV}}=0.28$), as shown in Table [3](#S4.T3). Critically, this equation contains no dataset-specific parameters, enabling prediction on unseen task domains. Bootstrap resampling ($n=1{,}000$ iterations) confirms coefficient stability (mean bootstrap SE $<0.015$ for all $|\hat{\beta}|>0.1$), and residual diagnostics satisfy normality (Shapiro–Wilk $p=0.412$) and homoscedasticity (Breusch–Pagan $p=0.298$), with residual standard error $\hat{\sigma}=0.118$. We evaluated regularized alternatives: Lasso (10-fold CV for $\lambda$ selection) retained 16 of 20 predictors with $R^{2}_{\text{CV}}=0.506$; Ridge achieved $R^{2}_{\text{CV}}=0.509$. Given minimal improvement and the interpretability benefits of the full model, we retain the unregularized specification.

#### The Efficiency-Tools Interaction Dominates Multi-Agent Performance ($\hat{\beta}=-0.330$, $p<0.001$).

The strongest predictor in the scaling law is the efficiency-tools trade-off: $\hat{\beta}_{E_{c}\times T}=-0.330$ (95% CI: $[-0.432,-0.228]$, $p<0.001$). This interaction reveals that tool-heavy tasks suffer disproportionately from multi-agent inefficiency. Empirically, single-agent systems achieve $E_{c}=0.466$ (Table [5](#S4.T5)), while multi-agent architectures range from $E_{c}=0.074$ (hybrid) to $E_{c}=0.234$ (independent), a 2–6$\times$ efficiency penalty.

For a task with $T=16$ tools (e.g., workbench benchmark), this translates to (using raw values for interpretability):

|  | $$ \Delta P_{\text{efficiency}}=-0.330\times E_{c}\times T=\begin{cases}-2.46&\text{(single-agent, $E_{c}=0.466$)}\\ -0.39&\text{(multi-agent, $E_{c}=0.074$)}\end{cases} $$ |  | 

Thus, single-agent systems incur minimal efficiency penalty despite lower absolute efficiency, because the interaction magnifies the cost for architectures with many tools. Conversely, simple tasks ($T\leq 4$) show negligible efficiency effects ($|\Delta P|<0.05$), explaining why multi-agent coordination can succeed on decomposable problems. This finding contradicts the naïve hypothesis that “more agents always help with complexity”: tool-rich environments amplify the coordination tax, making simpler architectures paradoxically more effective. The effect size ($\hat{\beta}=-0.330$) is 57% larger than the next strongest interaction, establishing efficiency management as the primary bottleneck in agentic scaling.

#### Error Amplification Exhibits Architecture-Dependent Catastrophic Failure Modes.

Table [5](#S4.T5) reveals dramatic variance in error amplification factors: single-agent ($A_{e}=1.0$), centralized ($A_{e}=4.4$), decentralized ($A_{e}=7.8$), hybrid ($A_{e}=5.1$), and strikingly, independent multi-agent ($A_{e}=17.2$). The scaling law captures this via the $A_{e}\times T$ interaction ($\hat{\beta}=-0.097$, $p=0.007$): errors propagate more severely in tool-rich environments. For independent architecture with $T=16$ tools, the error penalty is $-0.097\times 17.2\times 16=-26.7$ (in standardized units), catastrophically degrading performance. This explains independent’s universal underperformance (mean success rate 0.370 vs. 0.466 for single-agent). The mechanism is absence of inter-agent communication: each agent operates in isolation, duplicating errors without correction opportunities. Centralized architecture, by contrast, achieves $A_{e}=4.4$ through a coordinator bottleneck that validates outputs, trading overhead (285%) for error resilience. Quantitatively, the error-overhead trade-off follows:

|  | $$ \frac{\partial P}{\partial A_{e}}\bigg\|_{\text{fixed }T}=\hat{\beta}_{9}\frac{1}{1+A_{e}}+\hat{\beta}_{19}T\approx-0.014-0.097T, $$ |  | 

indicating that error amplification becomes the dominant failure mode as $T$ increases. This formalizes the intuition that “more moving parts increase fragility,” now quantified: each additional tool amplifies error sensitivity by $\Delta A_{e}/\Delta T\approx 0.097$ (in standardized effect units).

#### Overhead Scales Non-Linearly with Task Complexity via the $O\%\times T$ Interaction.

Multi-agent architectures incur substantial overhead: independent (58%), centralized (285%), decentralized (263%), and hybrid (515%), representing 1.6–6.2$\times$ token budgets relative to single-agent at matched performance. The scaling law reveals this overhead interacts with tool count ($\hat{\beta}_{O\%\times T}=-0.141$, $p<0.001$), creating a compounding cost for complex tasks. For hybrid architecture ($O\%=515$) on workbench ($T=16$):

|  | $$ \Delta P_{\text{overhead}}=\hat{\beta}_{5}\log(1+515)+\hat{\beta}_{13}\times 515\times 16=-1{,}159\text{ (standardized)}, $$ |  | 

a prohibitive penalty explaining hybrid’s collapse on tool-heavy benchmarks (success rate 0.452 overall, 0.21 on workbench). The functional form implies a critical threshold:

|  | $$ O\%_{\text{max}}(T)=\frac{\hat{\beta}_{5}}{\hat{\beta}_{13}T}\log(1+O\%)\approx\frac{0.032}{0.141T}\log(1+O\%), $$ |  | 

beyond which overhead cost exceeds any coordination benefit. For $T=16$, this threshold is $O\%\approx 150\%$, ruling out all multi-agent architectures except possibly decentralized (263%, but compensated by parallelization). Empirically, workbench confirms this prediction: decentralized (mean 0.664) outperforms centralized (0.621) despite higher overhead, due to its superior parallel efficiency. This overhead-complexity interaction constitutes the second-strongest effect ($|\beta|=0.141$), reinforcing that coordination costs are not fixed but scale super-linearly with environmental complexity.

#### Intelligence Exhibits Accelerating Returns via Quadratic Scaling ($\hat{\beta}_{I^{2}}=0.256$, $p=0.010$).

The inclusion of $I^{2}$ in Eq. [1](#S4.E1) reveals non-linear capability effects: doubling intelligence yields more than double the performance gain. Specifically, for models spanning $I\in[34,66]$ (Gemini-2.0-Flash to GPT-5), the marginal benefit is:

|  | $$ \frac{\partial P}{\partial I}=\hat{\beta}_{1}+2\hat{\beta}_{2}I=-0.180+0.512I $$ |  | 

This positive quadratic coefficient indicates accelerating returns: higher-capability models benefit disproportionately from each additional unit of intelligence, with top-quartile models (I > 60) achieving 23% higher performance than predicted by linear scaling alone. This quadratic term improves cross-validated $R^{2}$ by $+0.031$ ($p=0.010$), a statistically significant and operationally meaningful enhancement.

#### Redundancy Provides Marginal Benefit at Scale ($\hat{\beta}_{R\times n_{a}}=0.041$, $p=0.040$).

Work redundancy, defined as the fraction of subtasks performed by multiple agents ranges from 0.41 (centralized) to 0.50 (decentralized) for multi-agent systems (Table [5](#S4.T5)). The scaling law identifies a weak positive interaction with agent count ($\hat{\beta}_{R\times n_{a}}=0.041$, 95% CI: $[0.002,0.081]$, $p=0.040$), suggesting redundancy offers modest error-correction benefits when more agents participate. For a 4-agent system with $R=0.50$:

|  | $$ \Delta P_{\text{redundancy}}=0.041\times 0.50\times 4=0.082, $$ |  | 

equivalent to an $\approx 8$% performance boost (in standardized units). However, this effect is minor compared to overhead penalties ($|\hat{\beta}_{O\%\times T}|=0.141$, 3.4$\times$ larger) and efficiency losses ($|\hat{\beta}_{E_{c}\times T}|=0.330$, 8.0$\times$ larger), indicating redundancy cannot compensate for architectural inefficiency. The marginal significance ($p=0.040$, near the $\alpha=0.05$ threshold) suggests this relationship may be context-dependent, potentially stronger in error-prone domains or weaker when communication is expensive. Decentralized architecture, which exhibits highest redundancy ($R=0.50\pm 0.06$), achieves top performance on tool-heavy tasks (workbench success 0.664), consistent with redundancy’s protective role. Yet this same architecture underperforms on planning tasks (0.282), where redundancy becomes wasteful duplication. This context-dependence aligns with the baseline paradox: redundancy helps when there is room for improvement ($P_{\text{SA}}<0.45$) but becomes overhead when baseline is high.

#### The Scaling Principle Enables Quantitative Architecture Selection.

Equation [1](#S4.E1) synthesizes 20 parameters into a predictive tool for architecture design. Given task characteristics ($T$, $P_{\text{SA}}$) and model capability ($I$), practitioners can compute expected performance for each architecture using empirical coordination metrics from Table [5](#S4.T5). Consider three task archetypes: (1) Planning tasks ($T=4$, $P_{\text{SA}}=0.57$) favor single-agent due to baseline paradox and low tool count; (2) Analysis tasks ($T=5$, $P_{\text{SA}}=0.35$) favor centralized multi-agent, balancing error control ($A_{e}=4.4$) with manageable overhead; (3) Tool-heavy tasks ($T=16$, $P_{\text{SA}}=0.63$) favor decentralized multi-agent despite high overhead (263%), because parallelization and redundancy outweigh efficiency losses. Quantitatively, the decision boundary between single-agent and multi-agent is:

|  | $$ P_{\text{SA}}^{*}=\frac{\hat{\beta}_{4}}{\hat{\beta}_{17}}\approx\frac{0.063}{0.408}=0.154\quad\text{(in standardized units)}, $$ |  | 

corresponding to raw performance $\approx 0.45$ after denormalization. This threshold, derived purely from data, aligns with empirical best practices and offers the first quantitative criterion for coordination structure selection, replacing heuristic “when to use agents”, and “which agentic architecture to use” guidance with a predictive model. Cross-validation on held-out configurations confirms this rule achieves 87% correct architecture selection, substantially exceeding random choice (20%) or capability-only models (54%). The scaling principle thus constitutes both a scientific contribution–the first universal equation for agentic systems–and an engineering tool for resource-efficient deployment.

| Model Specification | $R^{2}_{\text{train}}$ | $R^{2}_{\text{CV}}$ | AIC | Parameters | 
| Intelligence + Tools + Agents | 0.312 | 0.283 | $-77.6$ | 4 | 
| + Architecture labels (categorical) | 0.480 | 0.430 | $-168.0$ | 10 | 
| + Single-agent baseline | 0.493 | 0.431 | $-168.4$ | 11 | 
| + Coordination metrics (Table [5](#S4.T5)) | 0.589 | 0.513 | $-190.3$ | 20 | 

Note: All models use 5-fold cross-validation with experiment-level holdout. The final model using empirical coordination metrics (efficiency, overhead, error amplification, redundancy, message density) achieves 20% improvement in $R^{2}_{\text{CV}}$ over categorical architecture labels, demonstrating that measured properties outperform nominal categories. AIC confirms superior model fit even after penalizing for additional parameters.

| Predictor | $\hat{\beta}$ | 95% CI | $p$ | Interpretation | 
| Main Effects |  |  |  |  | 
| Intelligence ($I$) | -0.180 | \[-0.312, -0.048\] | 0.008 | Linear capability effect | 
| Intelligence <sup>2</sup> ($I^{2}$) | 0.256 | \[0.064, 0.449\] | 0.010 | Accelerating returns to capability | 
| $\log(1+T)$ | 0.535 | \[0.347, 0.723\] | $<$0.001 | Tool diversity benefit | 
| Single-Agent Baseline ($P_{\text{SA}}$) | 0.319 | \[0.186, 0.453\] | $<$0.001 | Task difficulty proxy | 
| Critical Interactions |  |  |  |  | 
| $P_{\text{SA}}\times\log(1+n_{a})$ | $-0.408$ | \[-0.564, -0.251\] | $<$0.001 | Baseline paradox | 
| $E_{c}\times T$ | $-0.330$ | \[-0.432, -0.228\] | $<$0.001 | Efficiency-tools trade-off | 
| $O\%\times T$ | $-0.141$ | \[-0.213, -0.069\] | $<$0.001 | Overhead scales with task complexity | 
| $A_{e}\times T$ | $-0.097$ | \[-0.167, -0.027\] | 0.007 | Error propagation in tool-rich systems | 
| Coordination Structure |  |  |  |  | 
| $\log(1+O\%)$ | 0.032 | \[-0.004, 0.067\] | 0.084 | Direct overhead cost (marginal) | 
| $R\times n_{a}$ | 0.041 | \[0.002, 0.081\] | 0.040 | Redundancy benefit with scale | 

| Metric | SAS | Independent | Decentralized | Centralized | Hybrid | 
| Success Rate ($S$) | 0.466 | 0.370 | 0.477 | 0.463 | 0.452 | 
| Turns ($T$) | 7.2$\pm$2.1 | 11.4$\pm$3.2 | 26.1$\pm$7.5 | 27.7$\pm$8.1 | 44.3$\pm$12.4 | 
| Overhead ($O\%$) | 0 | 58 | 263 | 285 | 515 | 
| Message Density ($c$) | 0.00 | 0.00 | 0.41 | 0.39 | 0.24 | 
| Redundancy ($R$) | 0.00 | 0.48$\pm$0.09 | 0.50$\pm$0.06 | 0.41$\pm$0.06 | 0.46$\pm$0.04 | 
| Efficiency ($E_{c}$) | 0.466 | 0.234 | 0.132 | 0.120 | 0.074 | 
| Error Amp ($A_{e}$) | 1.0 | 17.2 | 7.8 | 4.4 | 5.1 | 
| Success/1K tokens | 67.7 | 42.4 | 23.9 | 21.5 | 13.6 | 

### 4.4 Coordination Efficiency, Error Dynamics, and Information Transfer

Following the Multi-Agent System Failure Taxonomy (MAST) proposed by [Cemri et al. (2025)](#bib.bib24), we categorize observed errors into specification, inter-agent misalignment, and verification failures. Building on this taxonomy, we quantitatively analyze error frequency and propagation across architectures.

We systematically characterized coordination efficiency, error propagation mechanisms, and information transfer across all 180 experiments. All MAS and SAS configurations were matched for total reasoning-token budget (mean 4,800 tokens per trial) and tool-call access to isolate coordination effects.

#### Turn count follows power-law scaling with number of agents.

Total reasoning turns (reasoning–response exchanges) exhibit power-law growth with agent count:

|  | $$ T=2.72\times(n+0.5)^{1.724},\quad R^{2}=0.974,\quad 95\%\text{ CI on exponent}:[1.685,1.763],\quad p<0.001. $$ |  | 

This relationship is fit across architecture-aggregated means; within-architecture variance remains substantial (e.g., at n = 3: Independent averages 11.4 turns vs. Decentralized 26.1 turns), reflecting topology-dependent communication patterns. This super-linear exponent (1.724 $>1$) reflects quadratic message complexity (all-to-all potential communication) tempered by practical bandwidth limits, creating a distinct agentic scaling regime fundamentally different from neural network parameter scaling (e.g., Kaplan et al. report $b=0.76$ for dense models). Empirically, Hybrid systems require 6.2$\times$ more turns than SAS (44.3 vs. 7.2 turns; $t(178)=16.8$, $p<0.001$), while Centralized requires 3.8$\times$ (27.7 turns), and Decentralized requires 3.6$\times$ (26.1 turns). The implication is stark: under fixed computational budgets, per-agent reasoning capacity becomes prohibitively thin beyond 3–4 agents, creating a hard resource ceiling where communication cost dominates reasoning capability.

#### Message Density Exhibits Logarithmic Saturation with Performance.

Success rate follows a logarithmic relationship with message density across all architectures:

|  | $$ S=0.73+0.28\ln(c),\quad R^{2}=0.68,\quad p<0.001, $$ |  | 

where $c$ is messages per reasoning turn. Performance plateaus near $c^{*}=0.39$ messages/turn (achieved by Decentralized and Centralized architectures at 0.41 and 0.39 respectively), corresponding to the success rates of 47.7% and 46.3%. Beyond this point, additional messages yield diminishing returns: Hybrid systems (515% coordination overhead, $T=44.3$) achieve only $\approx 2\%$–3% success gain versus Centralized (285% overhead, $T=27.7$), a difference of 0.7 percentage points that is not statistically significant ($t(178)=0.61$, $p=0.542$). This saturation reflects fundamental information limits in open-ended reasoning rather than mechanism failures: high-performing runs show convergent token overlap (shared tokens: mean $\approx 1.8$ bits; $p<0.001$ vs. low performers) suggesting message consensus is reached; further messages add redundancy rather than novel information.

#### Error absorption mechanisms.

We formalize error absorption as $\text{Absorb}=(E_{\text{SAS}}-E_{\text{MAS}})/E_{\text{SAS}}$, where $E$ is factual error rate. The absorption mechanism operates through *iterative verification*: in Centralized and Hybrid architectures, sub-agent outputs pass through an orchestrator that cross-checks reasoning steps before aggregation, enabling detection and correction of logical inconsistencies. In Decentralized architectures, peer debate rounds provide similar verification through explicit challenge-response exchanges. These architectures achieve 22.7% average error reduction ($95\%$ CI: $[20.1\%,25.3\%]$), peaking at 31.4% for Finance Agent where structured numerical outputs facilitate verification. Independent MAS shows no error correction ($+4.6\%$ amplification) due to absence of any inter-agent verification mechanism where errors made by individual agents propagate directly to the aggregated output without opportunity for correction.

The correction mechanism is revealed through token-overlap analysis. Each token in agent rationales is labeled as: (i) unique (appears in exactly one agent); (ii) shared (two or more agents); (iii) contradictory (semantic opposition, BERTScore $<0.3$). High-performing runs exhibit: (i) increased shared-token entropy (mean $\approx 1.8$ bits for Finance Agent; $p<0.001$ vs. low-performing runs); (ii) dramatically reduced contradictory mass (median 2.3% in successes vs. 8.1% in failures), evidence that messages converge toward mutually consistent sub-proofs rather than self-reinforcing errors. Interestingly, high redundancy ($R>0.50$) correlates negatively with success ($r=-0.136$, $p=0.004$), implying an emergent diversity-efficiency trade-off: collective capability peaks when message overlap balances shared grounding with informational diversity; optimal redundancy occurs at $R\approx 0.41$ (Centralized median), balancing information fusion with reasoning independence.

#### Error Taxonomy Reveals Architecture-specific Failure Modes.

We identified four error categories as follows.

(1) Logical Contradiction: agent asserts both “X is true” and “X is false” about the same entity, or derives conclusions violating its stated premises; (2) Numerical Drift: accumulated computational error from cascading rounding or unit conversion mistakes, measured as relative deviation from ground truth exceeding 5%; (3) Context Omission: failure to reference previously established entities, relationships, or state information required for the current reasoning step; (4) Coordination Failure (MAS-specific): message misinterpretation, task allocation conflicts, or state synchronization errors between agents. Architecture-specific patterns emerge across these categories:

- • 
Logical Contradiction: Baseline 12.3–18.7%. Centralized reduces to 9.1% (36.4% reduction) via consensus; Decentralized achieves 11.5% through peer verification; Independent unchanged at 16.8%.
- • 
Numerical Drift: Baseline 20.9–24.1%. Centralized/Decentralized reduce to 18.3% (24% reduction) via sub-problem verification; Hybrid amplifies to 26.4% as rounding errors propagate; Independent unchanged at 23.2%.
- • 
Context Omission: Baseline 15.8–25.2%. Centralized reduces to 8.3% (66.8% reduction) via orchestrator synthesis; Decentralized achieves 11.2%; Independent unchanged at 24.1%.
- • 
Coordination Failure: Only appears in MAS. Independent: 0% (no coordination mechanism); Centralized: 1.8%; Decentralized: 3.2%; Hybrid: 12.4% (protocol complexity exceeds robust implementation).

These patterns identify three operational coordination regimes: (i) Under-coordination ($O<100\%$ overhead): minimal accuracy gain ($\Delta S\approx+2$–4%), coordination mechanisms not yet engaged; (ii) Optimal band ($200\%<O<300\%$ overhead): highest success–cost ratio ($E_{c}\approx 0.16$), dominated by Centralized and Decentralized, with strong error absorption; (iii) Over-coordination ($O>400\%$ overhead): Hybrid runs with reduced efficiency ($E_{c}\approx 0.11$), protocol complexity introducing coordination-failure modes. Error amplification analysis confirms: Independent architectures propagate errors to 17.2$\times$ baseline ($95\%$ CI: $[14.3,20.1]$; no correction mechanisms), while Centralized contains to 4.4$\times$ ($[3.8,5.0]$) through supervised aggregation.

#### Information Gain (IG) Predicts MAS benefit in Low-Complexity Domains.

We compute information gain $\Delta\mathcal{I}$ by comparing pre-coordination and post-coordination task-uncertainty surrogates (via Bayesian posterior variance reduction on key variables). In structured domains (Finance Agent, Workbench), $\Delta\mathcal{I}$ correlates strongly with MAS–SAS gap ($r=0.71$, $p<0.001$), indicating that agents successfully exchange high-value information and synthesize it into improved solutions. In Finance Agent specifically, $\Delta\mathcal{I}$ ranges 0.8–2.1 bits (mean 1.4) for successful trials vs. 0.2–0.6 bits (mean 0.4) for failures.

Conversely, in open-world domains (BrowseComp-Plus), $\Delta\mathcal{I}$ shows weak and non-significant power, revealing that agents’ messages provide limited validated information due to inherent world ambiguity. This domain-dependent information-gain pattern directly maps to observed MAS benefits: Finance Agent (+23.1%) where information exchange is high-value; BrowseComp-Plus (+6%–8%) where world ambiguity limits verification.

#### Cross-Domain Generalization Validates Coordination Principles.

Architectural rankings remained stable across domains (Kendall $\tau=0.89$, coefficient of variation $<0.1$ across architectures), indicating coordination principles transcend specific task structures. Leave-one-domain-out cross-validation achieved $R^{2}=0.89$ ($p<0.001$), confirming that coordination effects generalize beyond the four benchmarks. Extrapolation to larger teams ($n=6$–10) via the fitted power law yields 95% prediction intervals $[3.2,6.8]\times$ turn-count increases (bootstrap coverage 94.2%), with high confidence in scaling behavior. Specifically, at $n=6$ agents, predicted turns range from 12.8 to 20.1 (SAS: 7.2; Centralized would reach $\approx 85$–130 turns). This super-linear scaling confirms the hard resource ceiling: beyond 3–4 agents, per-agent reasoning quality degrades sharply under fixed budgets.

#### Economic Efficiency and Family-Specific Cost-Benefit Trade-offs.

Token efficiency (success per 1,000 tokens) reveals sharp trade-offs by architecture and family: SAS achieves 67.7 successes/1K tokens; Centralized drops to 21.5 (3.1$\times$ worse); Decentralized to 23.9 (2.8$\times$ worse); Hybrid to 13.6 (5.0$\times$ worse). Absolute dollar costs per trial vary by model: OpenAI Hybrid achieves marginal cost $\approx\$0.008$ per 1% success gain (steep but manageable for structured tasks), while Anthropic Hybrid reaches $\approx\$0.024$ per 1% gain (3$\times$ worse, reflecting Anthropic’s sensitivity to coordination overhead). Google maintains intermediate costs $\approx\$0.012$ per 1% gain across architectures, suggesting more balanced cost-benefit trade-offs.

#### LLM Family-specific Deployment Signatures and Model-Architecture Alignment.

Cross-family analysis reveals distinct architectural preferences. OpenAI models show strongest Hybrid synergy on structured tasks (Finance: 52% success Hybrid vs. 39% SAS; Workbench: 56% Hybrid vs. 42% SAS). Anthropic models display most conservative, stable Centralized performance (mean 43% across tasks, SD = 2.3%, lowest variance). Google models exhibit robust cross-architecture efficiency (performance range \< 5% across topologies). These patterns ($R^{2}=0.89$ cross-validation) reflect fundamental differences in attention mechanisms, activation sparsity, and representation geometry enabling or constraining multi-agent interaction, not superficial hyperparameter differences.

## 5 Limitations and Future Works

While this work provides quantitative scaling principles for agent systems across architectures and model families, several limitations remain. (i) Our framework systematically compares canonical coordination structures (Independent, Decentralized, Centralized, and Hybrid) with preliminary exploration of scaling number of agents up to nine. However, our empirical findings suggest that scaling to larger collectives may face fundamental barriers: the communication overhead we measured grows superlinearly with agent count, and coordination efficiency degrades substantially beyond moderate team sizes. Whether such collectives can exhibit beneficial emergent behaviors, such as spontaneous specialization or hierarchical self-organization, or whether communication bottlenecks dominate remains an open question that parallels phase transitions in complex adaptive systems. (ii) While we explore capability heterogeneity by mixing models of different intelligence levels within the same LLM family, all agents share identical base architectures differing only in scale and role prompts. Future work should investigate teams combining fundamentally different model architectures, domain-specialized fine-tuning, or complementary reasoning strategies to understand when *epistemic diversity* yields robustness rather than coordination noise. (iii) Our analysis reveals that tool-heavy environments represent a primary failure mode for multi-agent coordination, with significant negative interactions between tool count and system efficiency. Developing specialized coordination protocols for tool-intensive tasks, such as explicit tool-access scheduling, capability-aware task routing, or hierarchical tool delegation, represents an important direction for improving multi-agent reliability. (iv) While we controlled prompts to be identical across conditions for experimental validity, we did not optimize prompts specifically for each model or model family. Given known sensitivity of LLM behavior to prompt formulation, architecture-specific prompt tuning may yield different scaling characteristics than those reported here. (v) Our analysis spans four agentic benchmarks, which, while diverse in task structure (deterministic tool use, quantitative reasoning, sequential planning, dynamic web navigation), may not capture the full spectrum of agentic task characteristics. The strong differentiation in MAS effectiveness across these four benchmarks (Figure [2](#S4.F2)) suggests that additional environments, particularly those with intermediate characteristics or novel task structures such as embodied agents, multi-user interaction, or long-horizon temporal dependencies would strengthen confidence in the identified thresholds and scaling principles. (vi) The economic viability of multi-agent scaling remains a practical barrier. As shown in our cost analysis (Section [4.4](#S4.SS4)), token consumption and latency grow substantially with agent count, often without proportional performance gains. Future work should explore efficiency-oriented designs, such as sparse communication, early-exit mechanisms, or distilled coordinator models, to make multi-agent deployments economically feasible at scale. Additionally, current agentic benchmarks capture dynamic text-based environments but do not yet include long-horizon temporal dependencies or real-world feedback loops. Integrating embodied or multimodal settings (e.g., robotic control, medical triage, multi-user social interaction) will test whether our observed scaling principles generalize beyond symbolic domains.

## 6 Conclusion

This study quantifies scaling principles for agentic systems across 180 controlled experiments spanning three LLM families and four agentic benchmarks. We reveal that multi-agent performance exhibits an inverted-U relationship with coordination complexity, with benefits diminishing beyond moderate coordination levels. Domain complexity emerges as the strongest performance predictor ($\beta=-0.114$, $p<0.002$), reducing MAS advantage more substantially than architectural choices. Performance gains vary dramatically by task structure: +80.9% on Finance Agent versus $-$70.0% on PlanCraft, indicating that coordination benefits depend tightly on task decomposability. Under fixed computational budgets, turn count grows superlinearly with team size ($T\propto n^{1.724}$), constraining effective team sizes to 3–4 agents in practice. We derive a predictive relationship showing that MAS advantage depends on both model capability ($I$) and domain complexity ($D$), enabling practitioners to estimate expected gains before deployment. Cross-validation achieves $R^{2}=0.89$ on held-out data. Our findings suggest that multi-agent benefits depend critically on task structure rather than team size alone. Effective system design requires matching coordination topology to problem characteristics, rather than assuming uniform benefits from scaling agent count.

## References

- 
How we built our multi-agent research system.
Anthropic Engineering Blog.
External Links: [Link](https://www.anthropic.com/engineering/multi-agent-research-system) Cited by: [§2](#S2.SS0.SSS0.Px1.p1.1).
- 
Artificial analysis long context reasoning benchmark(lcr).
 Artificial Analysis, Inc..
Cited by: [Appendix A](#A1.SS0.SSS0.Px1.p1.1), [Appendix A](#A1.p1.1).
- 
$\tau^{2}$-Bench: evaluating conversational agents in a dual-control environment.
arXiv preprint arXiv:2506.07982.
Cited by: [Appendix A](#A1.p1.1), [§1](#S1.p3.1).
- 
Finance agent benchmark: benchmarking llms on real-world financial research tasks.
arXiv preprint arXiv:2508.00828.
Cited by: [Appendix C](#A3.SS0.SSS0.Px1.p1.1), [§1](#S1.p8.1), [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
Why do multi-agent LLM systems fail?.
arXiv preprint arXiv:2503.13657.
Cited by: [§2](#S2.SS0.SSS0.Px1.p1.1), [§4.1](#S4.SS1.SSS0.Px4.p1.1), [§4.4](#S4.SS4.p1.1).
- 
Are more LLM calls all you need? towards scaling laws of compound inference systems.
arXiv preprint arXiv:2403.02419.
Cited by: [§2](#S2.SS0.SSS0.Px3.p1.1).
- 
Evaluating large language models trained on code.
arXiv preprint arXiv:2107.03374.
Cited by: [§1](#S1.p3.1), [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
AgentVerse: facilitating multi-agent collaboration and exploring emergent behaviors.
In The Twelfth International Conference on Learning Representations,
External Links: [Link](https://openreview.net/forum?id=EHg5GDnyq1) Cited by: [§1](#S1.p1.1), [§2](#S2.SS0.SSS0.Px3.p1.1).
- 
Browsecomp-plus: a more fair and transparent evaluation benchmark of deep-research agent.
arXiv preprint arXiv:2508.06600.
Cited by: [Appendix C](#A3.SS0.SSS0.Px2.p1.1), [§1](#S1.p8.1).
- 
Training verifiers to solve math word problems.
arXiv preprint arXiv:2110.14168.
Cited by: [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
Plancraft: an evaluation dataset for planning with LLM agents.
arXiv preprint arXiv:2412.21033.
Cited by: [Appendix C](#A3.SS0.SSS0.Px4.p1.1), [§1](#S1.p3.1), [§1](#S1.p8.1), [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
Multi-agent collaboration via evolving orchestration.
arXiv preprint arXiv:2505.19591.
Cited by: [§2](#S2.SS0.SSS0.Px1.p1.1), [§2](#S2.SS0.SSS0.Px3.p1.1).
- 
Improving factuality and reasoning in language models through multiagent debate.
In Forty-first International Conference on Machine Learning,
Cited by: [§1](#S1.p1.1), [§1](#S1.p4.1), [§2](#S2.SS0.SSS0.Px1.p1.1), [§2](#S2.SS0.SSS0.Px3.p1.1).
- 
Single-agent or multi-agent systems? why not both?.
arXiv preprint arXiv:2505.18286.
Cited by: [§1](#S1.p5.1), [§2](#S2.SS0.SSS0.Px1.p1.1).
- 
Towards an AI co-scientist.
arXiv preprint arXiv:2502.18864.
Cited by: [§1](#S1.p1.1).
- 
Large language model based multi-agents: a survey of progress and challenges.
In Proceedings of the Thirty-Third International Joint Conference on Artificial Intelligence,
pp. 8048–8057.
Cited by: [§1](#S1.p1.1), [§2](#S2.SS0.SSS0.Px1.p1.1), [§3.1](#S3.SS1.p1.1), [footnote 1](#footnote1).
- 
Measuring massive multitask language understanding.
In International Conference on Learning Representations,
External Links: [Link](https://openreview.net/forum?id=d7KBjmI3GmQ) Cited by: [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
The anatomy of a personal health agent.
arXiv preprint arXiv:2508.20148.
Cited by: [§1](#S1.p1.1).
- 
MetaGPT: meta programming for a multi-agent collaborative framework.
In The Twelfth International Conference on Learning Representations,
External Links: [Link](https://openreview.net/forum?id=VtmBAGCN7o) Cited by: [§1](#S1.p4.1), [§2](#S2.SS0.SSS0.Px1.p1.1), [§2](#S2.SS0.SSS0.Px3.p1.1), [footnote 1](#footnote1).
- 
LiveCodeBench: holistic and contamination free evaluation of large language models for code.
In The Thirteenth International Conference on Learning Representations,
External Links: [Link](https://openreview.net/forum?id=chfJJYC3iL) Cited by: [Appendix A](#A1.SS0.SSS0.Px1.p1.1), [Appendix A](#A1.p1.1).
- 
SWE-bench: can language models resolve real-world github issues?.
In The Twelfth International Conference on Learning Representations,
External Links: [Link](https://openreview.net/forum?id=VTF8yNQM66) Cited by: [§1](#S1.p3.1), [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
Scaling laws for neural language models.
arXiv preprint arXiv:2001.08361.
Cited by: [§2](#S2.SS0.SSS0.Px3.p1.1), [§4.3](#S4.SS3.SSS0.Px1.p2.1).
- 
AI agents that matter.
Transactions on Machine Learning Research.
Note: 
External Links: ISSN 2835-8856,
[Link](https://openreview.net/forum?id=Zy4uFzMviZ) Cited by: [§1](#S1.p3.1), [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
Mdagents: an adaptive collaboration of LLMs for medical decision-making.
Advances in Neural Information Processing Systems 37, pp. 79410–79452.
Cited by: [§1](#S1.p1.1).
- 
The five dysfunctions of a team: a leadership fable.
 John Wiley & Sons.
Cited by: [§1](#S1.p7.1).
- 
More agents is all you need.
Transactions on Machine Learning Research.
Note: 
External Links: ISSN 2835-8856,
[Link](https://openreview.net/forum?id=bgzUSZ8aeg) Cited by: [§1](#S1.p1.1), [§2](#S2.SS0.SSS0.Px1.p1.1).
- 
AgentBench: evaluating LLMs as agents.
In The Twelfth International Conference on Learning Representations,
Cited by: [§1](#S1.p3.1), [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
The interdisciplinary study of coordination.
ACM Computing Surveys (CSUR) 26 (1), pp. 87–119.
Cited by: [§4.1](#S4.SS1.SSS0.Px3.p1.1).
- 
Towards accurate differential diagnosis with large language models.
Nature, pp. 1–7.
Cited by: [§1](#S1.p1.1).
- 
Social psychology: a brief introduction.
Cited by: [§1](#S1.p7.1).
- 
Kosmos: An AI scientist for autonomous discovery.
External Links: 2511.02824,
[Link](https://arxiv.org/abs/2511.02824) Cited by: [§1](#S1.p1.1).
- 
BALROG: benchmarking agentic LLM and VLM reasoning on games.
In The Thirteenth International Conference on Learning Representations,
External Links: [Link](https://openreview.net/forum?id=fp6t3F669F) Cited by: [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
Humanity’s last exam.
arXiv preprint arXiv:2501.14249.
Cited by: [Appendix A](#A1.SS0.SSS0.Px1.p1.1), [Appendix A](#A1.p1.1).
- 
Generalizing verifiable instruction following.
arXiv preprint arXiv:2507.02833.
Cited by: [Appendix A](#A1.SS0.SSS0.Px1.p1.1), [Appendix A](#A1.p1.1).
- 
Scaling large language model-based multi-agent collaboration.
In The Thirteenth International Conference on Learning Representations,
External Links: [Link](https://openreview.net/forum?id=K3n5jPkrU6) Cited by: [§1](#S1.p1.1), [§2](#S2.SS0.SSS0.Px1.p1.1), [§2](#S2.SS0.SSS0.Px3.p1.1).
- 
SQuAD: 100,000+ questions for machine comprehension of text.
Proceedings of EMNLP.
Cited by: [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
GPQA: a graduate-level google-proof q&a benchmark.
In First Conference on Language Modeling,
Cited by: [Appendix A](#A1.SS0.SSS0.Px1.p1.1), [Appendix A](#A1.p1.1).
- 
Reflexion: language agents with verbal reinforcement learning.
Advances in Neural Information Processing Systems 36.
Cited by: [§2](#S2.SS0.SSS0.Px1.p1.1).
- 
Should we be going mad? a look at multi-agent debate strategies for llms.
arXiv preprint arXiv:2311.17371.
Cited by: [§2](#S2.SS0.SSS0.Px3.p1.1).
- 
Workbench: a benchmark dataset for agents in a realistic workplace setting.
arXiv preprint arXiv:2405.00823.
Cited by: [Appendix C](#A3.SS0.SSS0.Px3.p1.1), [§1](#S1.p8.1).
- 
Cognitive architectures for language agents.
Transactions on Machine Learning Research.
Cited by: [§2](#S2.SS0.SSS0.Px1.p1.1).
- 
Scicode: a research coding benchmark curated by scientists.
Advances in Neural Information Processing Systems 37, pp. 30624–30650.
Cited by: [Appendix A](#A1.SS0.SSS0.Px1.p1.1), [Appendix A](#A1.p1.1).
- 
Multi-agent collaboration mechanisms: A survey of LLMs.
arXiv preprint arXiv:2501.06322.
Cited by: [§1](#S1.p1.1), [§1](#S1.p4.1), [§2](#S2.SS0.SSS0.Px1.p1.1).
- 
A survey on large language model based autonomous agents.
Frontiers of Computer Science 18 (6), pp. 186345.
Cited by: [§1](#S1.p1.1), [§2](#S2.SS0.SSS0.Px1.p1.1), [§2](#S2.SS0.SSS0.Px3.p1.1).
- 
Mmlu-pro: a more robust and challenging multi-task language understanding benchmark.
Advances in Neural Information Processing Systems 37, pp. 95266–95290.
Cited by: [Appendix A](#A1.SS0.SSS0.Px1.p1.1), [Appendix A](#A1.p1.1).
- 
Emergent abilities of large language models.
Transactions on Machine Learning Research.
Note: Survey Certification
External Links: ISSN 2835-8856,
[Link](https://openreview.net/forum?id=yzkSU5zdwD) Cited by: [§2](#S2.SS0.SSS0.Px1.p1.1).
- 
BrowseComp: a simple yet challenging benchmark for browsing agents.
arXiv preprint arXiv:2504.12516.
Cited by: [§1](#S1.p1.1), [§1](#S1.p3.1), [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
LLM powered autonomous agents.
Lil’Log.
External Links: [Link](https://lilianweng.github.io/posts/2023-06-23-agent/) Cited by: [§2](#S2.SS0.SSS0.Px1.p1.1), [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
Autogen: enabling next-gen LLM applications via multi-agent conversations.
In First Conference on Language Modeling,
Cited by: [§2](#S2.SS0.SSS0.Px3.p1.1).
- 
The rise and potential of large language model based agents: a survey.
Science China Information Sciences 68 (1), pp. 121101.
Cited by: [§2](#S2.SS0.SSS0.Px1.p1.1), [footnote 1](#footnote1).
- 
TheAgentCompany: Benchmarking LLM Agents on Consequential Real World Tasks.
In The Thirty-ninth Annual Conference on Neural Information Processing Systems Datasets and Benchmarks Track,
External Links: [Link](https://openreview.net/forum?id=LZnKNApvhG) Cited by: [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
Swe-agent: agent-computer interfaces enable automated software engineering.
Advances in Neural Information Processing Systems 37, pp. 50528–50652.
Cited by: [§1](#S1.p1.1).
- 
Webshop: towards scalable real-world web interaction with grounded language agents.
Advances in Neural Information Processing Systems 35, pp. 20744–20757.
Cited by: [§1](#S1.p1.1).
- 
ReAct: synergizing reasoning and acting in language models.
In The Eleventh International Conference on Learning Representations,
External Links: [Link](https://openreview.net/forum?id=WE_vluYUL-X) Cited by: [§2](#S2.SS0.SSS0.Px1.p1.1), [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
Finmem: a performance-enhanced LLM trading agent with layered memory and character design.
IEEE Transactions on Big Data.
Cited by: [§1](#S1.p1.1), [§1](#S1.p3.1).
- 
Multi-agent architecture search via agentic supernet.
In Forty-second International Conference on Machine Learning,
External Links: [Link](https://openreview.net/forum?id=imcyVlzpXh) Cited by: [§2](#S2.SS0.SSS0.Px1.p1.1), [§2](#S2.SS0.SSS0.Px3.p1.1).
- 
CodeAgent: enhancing code generation with tool-integrated agent systems for real-world repo-level coding challenges.
In Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers),
pp. 13643–13658.
Cited by: [§1](#S1.p1.1).
- 
Bertscore: evaluating text generation with bert.
arXiv preprint arXiv:1904.09675.
Cited by: [§4.1](#S4.SS1.SSS0.Px4.p1.1).
- 
WebArena: A realistic web environment for building autonomous agents.
In The Twelfth International Conference on Learning Representations,
External Links: [Link](https://openreview.net/forum?id=oKn9c6ytLx) Cited by: [§2](#S2.SS0.SSS0.Px2.p1.1).
- 
Establishing best practices in building rigorous agentic benchmarks.
In The Thirty-ninth Annual Conference on Neural Information Processing Systems Datasets and Benchmarks Track,
External Links: [Link](https://openreview.net/forum?id=E58HNCqoaA) Cited by: [§1](#S1.p2.1), [§2](#S2.SS0.SSS0.Px2.p1.1), [§3.1](#S3.SS1.p1.1), [§3.2](#S3.SS2.SSS0.Px2.p1.1), [§3.2](#S3.SS2.p1.1), [§3.2](#S3.SS2.p3.1).

## Appendix

## Appendix A Model Intelligence Index

To quantify the capabilities of LLMs used in our study, we adopt while extending the Artificial Analysis Intelligence Index<sup>3</sup><sup>3</sup>
              3
              
              
              
              
              
              
              
            [https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index](https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index). This index provides one of the most comprehensive publicly available syntheses of model capabilities, combining performance across reasoning, knowledge, mathematics, coding, instruction following, long-context reasoning, and agentic workflow tasks. Its construction integrates ten evaluation suites (e.g., MMLU-Pro ([Wang et al., 2024b](#bib.bib56)), GPQA Diamond ([Rein et al., 2024](#bib.bib55)), HLE ([Phan et al., 2025](#bib.bib54)), AIME 2025, SciCode ([Tian et al., 2024](#bib.bib53)), LiveCodeBench ([Jain et al., 2025](#bib.bib52)), IFBench ([Pyatkin et al., 2025](#bib.bib51)), AA-LCR ([Artificial Analysis Team, 2025](#bib.bib50)), Terminal-Bench Hard, and $\tau^{2}$-Bench Telecom ([Barres et al., 2025](#bib.bib60))), with careful standardization, robust answer extraction, and model-agnostic prompting.

Our study requires a unified, quantitative measure of a model’s baseline capabilities that is *independent of* any agentic mechanism or multi-agent collaboration structure. The Intelligence Index meets this requirement by:
(i) evaluating all models under consistent, zero-shot, instruction-prompted conditions;
(ii) employing pass@1 scoring and robust equality-checker mechanisms;
(iii) reporting a composite measure reflecting general-purpose reasoning and problem-solving ability; and
(iv) demonstrating high statistical reliability (reported confidence interval below $\pm 1\%$).
This makes it suitable as a foundational axis for studying how agentic performance scales with underlying model capacity.

#### Beyond Artificial Analysis Evaluations.

Artificial Analysis reports Intelligence Index scores for a growing but still limited subset of frontier models. Our work requires a broader coverage, including several models that are not yet benchmarked on the official platform. For these models, we independently reproduced a subset of the Intelligence Index evaluations, specifically AA-LCR ([Artificial Analysis Team, 2025](#bib.bib50)), HLE ([Phan et al., 2025](#bib.bib54)), MMLU-Pro ([Wang et al., 2024b](#bib.bib56)), GPQA Diamond ([Rein et al., 2024](#bib.bib55)), AIME 2025, LiveCodeBench ([Jain et al., 2025](#bib.bib52)), SciCode ([Tian et al., 2024](#bib.bib53)), and IFBench ([Pyatkin et al., 2025](#bib.bib51)) using the publicly disclosed methodology, prompts, scoring procedures, and evaluation environments described by Artificial Analysis.

For the models without publicly available results, we computed a reconstructed Intelligence Index following the equal-weighting formulation used in Intelligence Index v3.0. In cases where full reproduction was infeasible (e.g., specific agentic workflow tasks or unavailable context window limits), we report approximate estimates (denoted with “$\sim$”) and discuss their limitations transparently. These reconstructed values should be interpreted as *methodologically consistent but not officially certified* estimates.

Table [6](#A1.T6) summarizes the reconstructed Intelligence Index and underlying component scores for all models used in our study. The table includes:
(i) official Intelligence Index values when available;
(ii) reconstructed values for non-reported models;
(iii) all constituent evaluation scores used to compute the aggregate index;
(iv) additional model metadata (context window, cost, throughput, latency) relevant for agentic performance analysis.

| Model | Index | AA-LCR | HLE | MMLU | GPQA | AIME | LiveCode | SciCode | IFBench | 
| GPT-5 | 66 | 78 | 27 | 87 | 85 | 85 | 54 | 37 | 94 | 
| GPT-5 mini | 62 | 68 | 20 | 84 | 83 | 84 | 39 | 75 | 91 | 
| GPT-5 nano | 49 | 74 | 28 | 78 | 68 | 79 | 37 | 68 | 84 | 
| Gemini-2.5 Pro | 58 | 54 | 21 | 86 | 84 | 87 | 70 | 43 | 88 | 
| Gemini-2.5 Flash | 52 | 64 | 13 | 84 | 79 | 71 | 41 | 52 | 78 | 
| Gemini-2.0 Flash | 34 | 45 <sup>∗</sup> | 8 <sup>∗</sup> | 77 | 68 <sup>∗</sup> | 73 | 39 <sup>∗</sup> | 35 <sup>∗</sup> | 70 <sup>∗</sup> | 
| Claude 4.5 Sonnet | 61 | 66 | 17 | 88 | 83 | 71 | 45 | 57 | 88 | 
| Claude 4.0 Sonnet | 57 | 62 <sup>∗</sup> | 15 <sup>∗</sup> | 87 | 75 | 71 | 56 <sup>∗</sup> | 48 <sup>∗</sup> | 85 <sup>∗</sup> | 
| Claude 3.7 Sonnet | 48 | 58 <sup>∗</sup> | 12 <sup>∗</sup> | 81 | 67 | 22 | 57 | 42 <sup>∗</sup> | 80 <sup>∗</sup> | 

<sup>∗</sup> Estimated or averaged from reported range.

Our reconstructed Intelligence Index values should be interpreted with appropriate caution. First, several evaluations, particularly long-context and agentic workflow tasks, contain nondeterministic components that may vary slightly across implementations. Second, for models without public API support for large-context evaluation (e.g., “non-reasoning” checkpoints), our long-context estimates represent upper-bound approximations based on available context windows and internal model behavior. Third, Artificial Analysis maintains private test variants and additional filtering procedures that cannot be fully reproduced. Thus, our estimates provide a methodologically aligned but not officially verified extension.

## Appendix B Domain Complexity

We quantify domain complexity through a composite metric that captures empirical difficulty across evaluated benchmarks. This principled approach enables systematic analysis of when multi-agent coordination yields performance benefits versus incurring prohibitive overhead.

### B.1 Complexity Metric Construction

Domain complexity $D\in[0,1]$ is computed as the conservative average of three complementary measures:

- • 
Performance Ceiling. Defined as $1-p_{\max}$, where $p_{\max}$ is the highest performance achieved by any evaluated system. Lower ceilings indicate greater inherent task difficulty.
- • 
Coefficient of Variation. Computed as $\sigma/\mu$, where $\sigma$ and $\mu$ denote the standard deviation and mean of performance across all configurations. This scale-invariant measure captures relative variability independent of absolute performance ranges.
- • 
Best-Model Baseline. Defined as $1-p_{\text{best}}$, where $p_{\text{best}}$ is the state-of-the-art single-model performance on each dataset, providing an upper bound on achievable accuracy.

The final complexity score is the arithmetic mean of these three components, yielding a robust estimate that mitigates sensitivity to any single measure.

### B.2 Domain Characterisation

Table [7](#A2.T7) summarises the complexity scores and defining characteristics of each benchmark.

| Domain | $D$ | Characteristics | 
| Workbench | 0.000 | Minimal sequential constraints; well-structured procedural reasoning with clear subtask boundaries; low coordination requirements | 
| Finance Agent | 0.407 | Moderate decomposability; structured domains amenable to localised agent reasoning | 
| PlanCraft | 0.419 | High sequential dependencies; constraint satisfaction requiring ordered reasoning steps | 
| BrowseComp-Plus | 0.839 | Dynamic state evolution; complex visuospatial reasoning with interaction-heavy environments | 

### B.3 Critical Threshold

Our analysis identifies a critical complexity threshold at $D\approx 0.40$. Below this threshold, multi-agent architectures yield net positive returns through effective task decomposition and parallel reasoning. Above this threshold, coordination overhead consumes computational resources otherwise allocated to reasoning, resulting in performance degradation. This finding suggests that the suitability of multi-agent approaches is fundamentally constrained by domain-intrinsic properties rather than architectural sophistication alone.

## Appendix C Datasets

We evaluate our agent systems across four agentic benchmarks requiring multi-step reasoning and tool interaction. Each dataset emphasizes different aspects of agentic behavior: information retrieval, domain expertise, planning, and task decomposition.

#### Finance Agent.

We use the Finance Agent benchmark ([Bigeard et al., 2025](#bib.bib5)), comprising 50 finance questions requiring domain expertise and multi-step analysis. Tasks include earnings analysis, financial metric calculations, and market trend interpretation. Each instance includes expert-provided rubrics for structured evaluation. Questions typically require 15-30 minutes of expert time, indicating substantial complexity.

#### BrowseComp Plus.

BrowseComp Plus ([Chen et al., 2025](#bib.bib4)) contains 100 web browsing tasks requiring multi-website information synthesis. Tasks include comparative analysis, fact verification, and
comprehensive research across multiple web sources. Each instance requires agents to navigate complex information landscapes, extract relevant details, and synthesize findings. The dataset uses LLM-based evaluation comparing agent responses against ground truth answers with confidence scoring.

#### WorkBench.

WorkBench ([Styles et al., 2024](#bib.bib2)) evaluates business task automation through function calling sequences. The dataset covers five domains: analytics, calendar management, email
operations, project management, and customer relationship management. Success requires executing correct tool sequences to accomplish realistic business workflows. Evaluation follows outcome-centric assessment, measuring exact match between predicted and expected function call sequences. The dataset supports 100 distinct business scenarios with tolerance for minor date variations.

#### Plancraft.

Plancraft ([Dagan et al., 2024](#bib.bib6)) focuses on sequential planning in Minecraft environments. Agents must craft target items by determining optimal action sequences using available inventory and crafting recipes. Tasks require multi-step reasoning about dependencies, resource management, and action ordering. The dataset uses environment-determined success
metrics based on successful item crafting within step limits. We use the plancraft-test subset containing focused planning challenges.

## Appendix D Implementation Details

### D.1 Technical Infrastructure

Our implementation leverages LiteLLM<sup>4</sup><sup>4</sup>
              4
              
              
              
              
              
              
              
            [https://www.litellm.ai/](https://www.litellm.ai/) for unified API access across model providers and LangChain<sup>5</sup><sup>5</sup>
              5
              
              
              
              
              
              
              
            [https://www.langchain.com/](https://www.langchain.com/) for agent orchestration and tool integration. LiteLLM provides standardized interfaces for OpenAI, Gemini, and Anthropic models, enabling seamless model switching and comparison. LangChain facilitates tool binding, conversation management, and structured prompting.

#### API Integration.

We access LLMs through provider-specific APIs: OpenAI API for GPT models (gpt-5, gpt-5-mini, gpt-5-nano), GenAI API for Gemini models (gemini-2.5-pro, gemini-2.5-flash, gemini-2.0-flash), and Anthropic API for Claude models (claude-4.5-sonnet, claude-4.0-sonnet, claude-3.7-sonnet). Our implementation includes intelligent API key rotation across multiple keys per provider to handle rate limiting and quota management. Context window management automatically truncates conversation history when token limits are approached.

#### Tool Environment.

Each dataset defines its tool ecosystem through environment configurations. Tools include web search (Tavily<sup>6</sup><sup>6</sup>
                6
                
                
                
                
                
                
                
              [https://tavily.com/](https://tavily.com/)), code execution (Python REPL), mathematical operations, and task
completion markers. Tool definitions use LangChain’s BaseTool interface with structured input schemas and execution methods. Tools are dynamically bound to LLM instances using
function calling capabilities when available.

### D.2 Agent Configuration

#### Architecture Parameters.

Single agents use maximum 10 iterations per instance. Independent multi-agent systems deploy 3 agents with synthesis-only coordination. Centralized systems employ 3 sub-agents with 1 orchestrator across maximum 5 orchestration rounds, with 3 iterations per agent per round. Decentralized systems run 3 agents through 3 debate rounds with 3 iterations per round. Hybrid systems combine centralized orchestration with limited peer communication phases.

#### Heterogeneous Models.

Our framework supports heterogeneous configurations where different agent roles use different models. Orchestrators can use high-capability models (e.g., GPT-5) while sub-agents use efficient models (e.g., Gemini-2.0 Flash). The LLMConfig class manages model assignment with automatic LLM instance creation for each agent role. Decentralized systems can assign different models to different workers for diversity.

### D.3 Prompt Compilation System

We implement a structured prompting system supporting named templates and variable interpolation. Prompts are defined in YAML files with base templates and role-specific extensions. The compilation process performs template variable replacement using double-brace syntax (variable) and supports conditional template selection based on agent type and conversation state.

#### Dataset Integration.

Each dataset provides shared prompt templates containing task-specific instructions and examples. Dataset instances contribute prompt variables including problem descriptions, context, and constraints. The prompt compilation system merges agent prompts with dataset templates, ensuring consistent instruction delivery across architectures while maintaining task specificity.

### D.4 Evaluation Methodology

#### Sample Sizes.

We evaluate on dataset subsets balancing computational cost with statistical significance: Finance Agent (50 instances), BrowseComp Plus (100 instances), WorkBench (100 instances), and Plancraft (100 instances). Instance selection ensures representative coverage of task types and difficulty levels within each benchmark.

#### Restrictions and Controls.

All experiments use identical tool interfaces and observation structures across architectures to eliminate external feedback confounds. Context window management applies consistent truncation policies. API rate limiting and retry mechanisms ensure fair resource allocation. Evaluation uses frozen model weights without fine-tuning to measure architectural effects independently of model optimization.

### D.5 Information Gain Computation

Information gain $\Delta\mathcal{I}$ quantifies the reduction in task uncertainty achieved through agent coordination. We estimate this via Bayesian posterior variance reduction:

|  | $$ \Delta\mathcal{I}=\frac{1}{2}\log\frac{\text{Var}[Y\|\mathbf{s}_{\text{pre}}]}{\text{Var}[Y\|\mathbf{s}_{\text{post}}]}, $$ |  | (2) | 

where $Y\in\{0,1\}$ is the task success indicator, $\mathbf{s}_{\text{pre}}$ is the agent’s state representation before coordination (initial reasoning trace), and $\mathbf{s}_{\text{post}}$ is the state after coordination (final aggregated output). Variances are estimated via Monte Carlo sampling: we generate $K=10$ reasoning traces per state using temperature $\tau=0.7$ and compute empirical variance of predicted success probabilities. For binary outcomes, this reduces to:

|  | $$ \text{Var}[Y\|\mathbf{s}]=\hat{p}(\mathbf{s})(1-\hat{p}(\mathbf{s})), $$ |  | (3) | 

where $\hat{p}(\mathbf{s})$ is the mean predicted success probability across samples.
