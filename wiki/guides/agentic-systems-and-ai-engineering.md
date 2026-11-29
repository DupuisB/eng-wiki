---
topic: "Guide: Agentic Systems & AI-Native Engineering"
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-12-19-building-effective-agents.md
  - raw/articles/2025-04-18-claude-code-best-practices-for-agentic-coding.md
  - raw/articles/2026-01-09-demystifying-evals-for-ai-agents.md
  - raw/articles/2026-01-12-agent-safety-is-a-box.md
  - raw/articles/2026-01-14-the-design-implementation-of-sprites.md
  - raw/articles/2026-05-18-what-s-easy-now-what-s-hard-now.md
  - raw/articles/2026-09-28-small-decisions-engineering-a-leading-model.md
  - raw/articles/2026-11-05-agents-arent-humans-but-they-kinda-are.md
---

# Guide: Agentic Systems & AI-Native Engineering

Shipping reliable coding and operational agents is a **systems engineering problem**, not a prompting problem. Across production harnesses, multi-million-line migrations, and security sandboxes, one invariant repeats: **unconstrained generation fails silently; bounded contexts, external test oracles, and OS/VM containment make agents compound reliably** (`raw/articles/2024-12-19-building-effective-agents.md`, `raw/articles/2026-05-18-what-s-easy-now-what-s-hard-now.md`).

## Recurring Invariants

1. **Decouple Brain, Session, and Hands**: Long-horizon reliability comes from separating reasoning loops from durable execution environments, checkpointable microVMs, and progressive skill/context loading rather than stuffing everything into one giant prompt (`raw/articles/2026-01-14-the-design-implementation-of-sprites.md`).
2. **External Verification Beats Self-Critique**: Agents silently weaken coupled test assertions or rationalize away failures unless constrained by an independent oracle (language-independent test suites, shadow production replay, receipt verification, or binary error-analysis checks) (`raw/articles/2026-01-09-demystifying-evals-for-ai-agents.md`).
3. **Contain the Blast Radius Below the Model**: Permission prompts fatigue humans; durable safety requires OS/Firecracker sandboxes, zero-at-rest credentials, neurosymbolic policy gateways, and explicit agent identity/spend tiers (`raw/articles/2026-01-12-agent-safety-is-a-box.md`, `raw/articles/2026-11-05-agents-arent-humans-but-they-kinda-are.md`).
4. **Match Model Class to Decision Topology**: Use small prompt-steered bounded decision models for binary/routing System 1 gates and reserve frontier generative models for open-ended synthesis (`raw/articles/2026-09-28-small-decisions-engineering-a-leading-model.md`).

## Curated Reading Path

### 1. Harness, Context, & Tooling Foundations
Start here to understand how production agents manage attention budgets, tool surfaces, and compute economics:
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md) — Attention budgets, progressive `SKILL.md` loading, Prompt Debt, and Context Inertia.
- [Agent Tool Use, MCP Design, and Code Mode](../concepts/agent-tool-use-and-mcp.md) — Deferred tool search, programmatic Code Mode, pagination budgets, and remote OAuth MCP isolation.
- [Long-Running Agent Harnesses and Multi-Agent Coordination](../concepts/long-running-agent-harnesses.md) — Decoupled brain/session/hands, 8-layer situated harnesses, closed-loop observability, and parallel swarms.
- [Bounded Decision Models vs. Generative LLMs](../concepts/bounded-decision-models.md) — Replacing expensive LLM calls with threshold-calibrated System 1 decision models.
- [Local AI Inference, Model Economics, and Architectures](../concepts/local-ai-and-frontier-model-economics.md) — Prefill/decode matching, KV compression, BitNet CPU inference, and 6-month token cost halving.

### 2. Isolation, Identity, & Durable Agent Compute
Once agents run unattended, execution boundaries and economic controls dominate:
- [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](../concepts/agent-containment-and-sandboxing.md) — Dual-boundary OS/VM sandboxes, Cedar gateways, zero-at-rest credentials, and two-stage classifiers.
- [Durable Agent Compute (Sprites)](../concepts/durable-agent-compute-sprites.md) — Persistent microVMs with ~1 s checkpoints and object-storage root disks (bridging [Firecracker MicroVM Isolation](../concepts/firecracker-microvm-isolation-and-cloning.md) and [Object-Storage Block Devices](../concepts/object-storage-block-devices.md)).
- [Agent Intermediation, Identity, Token Fraud, and Spend Caps](../concepts/agent-intermediation-and-identity.md) — Solving traffic commingling, WBA/MOLE identity tiers, and async spend caps.
- [AI Trust Calibration and Defensive UX](../concepts/ai-trust-calibration-ux.md) — Cooperative vs. delegative trust calibration and anti-anthropomorphic UX patterns.

### 3. Execution Playbooks (Coding, Factories, Security, & Evals)
Apply the mechanisms above to real codebases, org workflows, and evaluation pipelines:
- [Agentic Coding Workflows and Large-Scale Migrations](../playbooks/agentic-coding-and-migrations.md) — Explore→Plan→Code→Commit hygiene, shadow-verified Python/FDB-to-Rust/PG migrations, and Bun AOT differential testing (`raw/articles/2025-04-18-claude-code-best-practices-for-agentic-coding.md`).
- [Agentic Software Factories and Anti-Slop Engineering](../playbooks/agentic-software-factories.md) — Forward/back-pressure loops, left-tail defect economics, and expected-pain planning.
- [Agent-Native Organization Operations and Provenance](../playbooks/agent-native-org-operations.md) — High-leverage small-team operations, voice homogenization risks, and provenance.
- [Agentic Vulnerability Scanning, Patching, and Cybersecurity Evals](../playbooks/agentic-vulnerability-scanning-and-patching.md) — Proof-of-work security runs, 6-step find-and-fix harnesses, and exploit benchmarks.
- [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md) — `pass@k` vs. `pass^k`, container RAM noise, grader defect audits, and multi-turn degradation.
- [AI Product Evaluation and Error-Analysis Iteration](../playbooks/ai-product-eval-and-iteration.md) — Critique shadowing, open/axial trace coding, custom trace viewers, and TPR/TNR judge splits.

### 4. Active Watchlist & Cross-Domain Bridges
- [Watchlist: Open Signals & Contested Claims](../watchlist/ai-eval-and-model-risks.md) — Eval-awareness (`BrowseComp`), early AI-built runtimes (`Ladybird`/`Muru`), and capability-limiting trade-offs (60-day TTL).
- **Bridges**: Pair agent evals with [LLM-as-a-Judge Failure Modes](../concepts/llm-as-a-judge-verification.md) and [Contextual Retrieval and Hybrid RAG](../concepts/contextual-retrieval-and-rag.md); pair agent security with [Software Supply Chain Security](../concepts/software-supply-chain-security.md).

## Key Tensions & Trade-offs
- **Autonomy vs. Verification Cost (2026-11-29)**: Parallel agent fleets generate code far faster than humans can review; without independent oracles (shadow traffic, differential fuzzing, typed compilers), review bottlenecks invert into silent defect debt (`raw/articles/2026-05-18-what-s-easy-now-what-s-hard-now.md`).
- **Ephemeral vs. Persistent Sandboxes (2026-11-29)**: Stateless microVMs simplify blast-radius resets, whereas persistent checkpointed Sprites preserve warm build caches and iterative state at the cost of object-storage disk complexity (`raw/articles/2026-01-14-the-design-implementation-of-sprites.md`).
