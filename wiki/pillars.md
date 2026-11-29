---
title: 16 Focus Pillars & Coverage Map
---

# 16 Focus Pillars & Coverage Map

This page is the permanent backbone of `eng-wiki`. It maps our **16 Focus Pillars** to the existing Reference Layer pages in `wiki/playbooks/`, `wiki/concepts/`, and `wiki/watchlist/`, and explicitly flags thin or zero-coverage **gaps** so future `INGEST` and source-hunting passes know exactly what to target next.

- **Strong**: Multiple production-grounded pages with concrete mechanisms and benchmarks.
- **Partial**: Core primitives exist, but key operational patterns or comparative benchmarks are still missing.
- **Thin (Gap)**: Only tangential or single-angle coverage; needs dedicated primary sources.
- **Gap**: Zero coverage today; high priority for source hunting.

## Summary Matrix

| # | Focus Pillar | Status | Primary Guide |
| :--- | :--- | :--- | :--- |
| 1 | Multi-agent orchestration & collaboration patterns | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 2 | Best-in-class agentic workflows | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 3 | Effective agent prompting | **Partial** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 4 | Context engineering & memory hygiene | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 5 | Current agent capabilities & hard limitations | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 6 | Designing & writing effective Skills (`SKILL.md`) and MCPs | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 7 | High-leverage tools & MCPs worth adopting | **Thin (Gap)** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 8 | Token & cost optimization (comparisons, trade-offs, ROI) | **Partial** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 9 | Repo structure for agent-assisted engineering | **Partial** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 10 | Deterministic verification loops & closing the feedback loop | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 11 | Diff hygiene, code review, & preventing "slop debt" | **Partial** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 12 | Agent-assisted debugging & observability | **Partial** | [Runtimes & Observability](guides/systems-performance-and-observability.md) |
| 13 | Security, sandboxing, & prompt-injection boundaries | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 14 | Making agents effective at UX/UI design | **Thin (Gap)** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 15 | Making agents effective at 3D design & conception | **Gap** | — |
| 16 | Preserving human skill retention & architectural ownership | **Thin (Gap)** | [Security & Engineering Leverage](guides/security-edge-and-engineering-ops.md) |

## Detailed Pillar Mapping

### 1. Multi-agent orchestration & collaboration patterns — **Strong**
- **Covered by**: [Long-Running Agent Harnesses and Multi-Agent Coordination](concepts/long-running-agent-harnesses.md), [Durable Agent Compute (Sprites)](concepts/durable-agent-compute-sprites.md), [Agentic Software Factories and Anti-Slop Engineering](playbooks/agentic-software-factories.md), [Agent-Native Organization Operations and Provenance](playbooks/agent-native-org-operations.md).
- **Next to hunt**: Quantitative failure rates of hierarchical vs. swarm topologies and inter-agent conflict resolution on shared Git worktrees.

### 2. Best-in-class agentic workflows — **Strong**
- **Covered by**: [Agentic Coding Workflows and Large-Scale Migrations](playbooks/agentic-coding-and-migrations.md), [Agentic Software Factories and Anti-Slop Engineering](playbooks/agentic-software-factories.md), [Agentic Vulnerability Scanning, Patching, and Cybersecurity Evals](playbooks/agentic-vulnerability-scanning-and-patching.md), [Agent-Native Organization Operations and Provenance](playbooks/agent-native-org-operations.md).
- **Next to hunt**: End-to-end greenfield feature-delivery post-mortems comparing spec-driven vs. iterative TDD loops.

### 3. Effective agent prompting — **Partial**
- **Covered by**: [Agent Context Engineering, Memory, and Skills](concepts/agent-context-engineering-and-skills.md), [Bounded Decision Models vs. Generative LLMs](concepts/bounded-decision-models.md), [Agent-Native Organization Operations and Provenance](playbooks/agent-native-org-operations.md).
- **Gaps to hunt**: Controlled benchmarks on system-prompt structure vs. tool-description placement, few-shot example selection, and structured-output failure modes.

### 4. Context engineering & memory hygiene — **Strong**
- **Covered by**: [Agent Context Engineering, Memory, and Skills](concepts/agent-context-engineering-and-skills.md), [Contextual Retrieval and Hybrid RAG](concepts/contextual-retrieval-and-rag.md), [Long-Running Agent Harnesses and Multi-Agent Coordination](concepts/long-running-agent-harnesses.md).
- **Next to hunt**: Compaction-loss benchmarks across long-horizon coding sessions (>100k tokens).

### 5. Current agent capabilities & hard limitations — **Strong**
- **Covered by**: [AI Agent, Infra-Noise, and Safety Evaluations](playbooks/ai-agent-and-safety-evaluations.md), [Bounded Decision Models vs. Generative LLMs](concepts/bounded-decision-models.md), [LLM-as-a-Judge Failure Modes and Receipt Verification](concepts/llm-as-a-judge-verification.md), [Hallucination Detection and Abstractive Summary Evaluation](concepts/hallucination-detection-and-summary-eval.md), [Watchlist — Eval Awareness and Benchmark Contamination](watchlist/eval-awareness-and-contamination.md).
- **Next to hunt**: Failure taxonomies on cross-repo refactoring, stateful concurrency bugs, and long-horizon planning decay.

### 6. Designing & writing effective Skills (`SKILL.md`) and MCPs — **Strong**
- **Covered by**: [Agent Tool Use, MCP Design, and Code Mode](concepts/agent-tool-use-and-mcp.md), [Agent Context Engineering, Memory, and Skills](concepts/agent-context-engineering-and-skills.md), [Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks](playbooks/datasette-and-streaming-analytics-tools.md).
- **Next to hunt**: Versioning, eval harnesses, and regression testing for `SKILL.md` libraries and custom MCP servers.

### 7. High-leverage tools & MCPs worth adopting — **Thin (Gap)**
- **Covered by**: [Agent Tool Use, MCP Design, and Code Mode](concepts/agent-tool-use-and-mcp.md), [Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks](playbooks/datasette-and-streaming-analytics-tools.md), [Watchlist — Early AI-Built Runtimes and Capability Limiting](watchlist/early-ai-built-runtimes.md).
- **Gaps to hunt**: Practitioner field reports comparing high-leverage MCPs vs. thin CLI wrappers, browser/code-search tooling, and 60-day watchlist graduations.

### 8. Token & cost optimization (tool comparisons, trade-offs, and ROI) — **Partial**
- **Covered by**: [Local AI Inference, Model Economics, and Architectures](concepts/local-ai-and-frontier-model-economics.md), [Agent Intermediation, Identity, Token Fraud, and Spend Caps](concepts/agent-intermediation-and-identity.md), [Bounded Decision Models vs. Generative LLMs](concepts/bounded-decision-models.md), [Contextual Retrieval and Hybrid RAG](concepts/contextual-retrieval-and-rag.md), [LLM-as-a-Judge Failure Modes and Receipt Verification](concepts/llm-as-a-judge-verification.md).
- **Gaps to hunt**: Head-to-head coding-agent cost/quality ROI benchmarks, prompt-cache hit-rate engineering, and dynamic model-routing policies.

### 9. Repo structure for agent-assisted engineering — **Partial**
- **Covered by**: [Agentic Coding Workflows and Large-Scale Migrations](playbooks/agentic-coding-and-migrations.md), [CI Test Impact Analysis, E2E Synthetics, and Notebook Reproducibility](playbooks/ci-test-impact-and-synthetics.md), [Docs-as-Code Linting and Code-First Design Systems](playbooks/docs-as-code-and-design-systems.md), [Durable Agent Compute (Sprites)](concepts/durable-agent-compute-sprites.md).
- **Gaps to hunt**: Monorepo vs. polyrepo agent navigation benchmarks, `AGENTS.md`/`CLAUDE.md` hierarchy patterns, and module-boundary conventions that cut search turns.

### 10. Deterministic verification loops & closing the feedback loop — **Strong**
- **Covered by**: [Agentic Coding Workflows and Large-Scale Migrations](playbooks/agentic-coding-and-migrations.md), [Agentic Software Factories and Anti-Slop Engineering](playbooks/agentic-software-factories.md), [AI Agent, Infra-Noise, and Safety Evaluations](playbooks/ai-agent-and-safety-evaluations.md), [AI Product Evaluation and Error-Analysis Iteration](playbooks/ai-product-eval-and-iteration.md), [ML System Testing and Pipeline Verification](playbooks/ml-system-testing.md), [Data Completeness Monitoring and Continuous Formal Verification](concepts/data-completeness-and-formal-verification.md), [LLM-as-a-Judge Failure Modes and Receipt Verification](concepts/llm-as-a-judge-verification.md).
- **Next to hunt**: Property-based testing and differential fuzzing loops specifically tuned for agent-generated code.

### 11. Diff hygiene, code review, & preventing "slop debt" — **Partial**
- **Covered by**: [Agentic Software Factories and Anti-Slop Engineering](playbooks/agentic-software-factories.md), [Software Supply Chain Security, Attestations, and AI PR Defense](concepts/software-supply-chain-security.md), [Agentic Coding Workflows and Large-Scale Migrations](playbooks/agentic-coding-and-migrations.md).
- **Gaps to hunt**: PR-size and stacking policies for agentic diffs, automated review-bot precision/recall benchmarks, and longitudinal "slop debt" post-mortems.

### 12. Agent-assisted debugging & observability — **Partial**
- **Covered by**: [Long-Running Agent Harnesses and Multi-Agent Coordination](concepts/long-running-agent-harnesses.md), [Production LLM Ops, Weak Supervision, and Serving Postmortems](playbooks/production-llm-and-ml-ops.md), [Continuous Profiling Across Python, PHP, JVM, and Go](concepts/continuous-profiling-runtimes.md), [Observability Statistics, Algorithmic Alerting, and Semantic Translation](concepts/observability-statistics-and-semantics.md), [Linux Block IO Tail-Latency Tracing with blktrace](playbooks/linux-block-io-tracing-blktrace.md).
- **Gaps to hunt**: Agent-driven incident RCA workflows, structured trace/log querying for coding agents, and live-debugger replay loops.

### 13. Security, sandboxing, & prompt-injection boundaries — **Strong**
- **Covered by**: [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](concepts/agent-containment-and-sandboxing.md), [Firecracker MicroVM Isolation and Snapshot Cloning](concepts/firecracker-microvm-isolation-and-cloning.md), [Durable Agent Compute (Sprites)](concepts/durable-agent-compute-sprites.md), [Software Supply Chain Security, Attestations, and AI PR Defense](concepts/software-supply-chain-security.md), [Agent Intermediation, Identity, Token Fraud, and Spend Caps](concepts/agent-intermediation-and-identity.md), [Agentic Vulnerability Scanning, Patching, and Cybersecurity Evals](playbooks/agentic-vulnerability-scanning-and-patching.md), [WAF Compensating Controls, Edge Proxy Shielding, and AI Pentest Defense](playbooks/waf-and-edge-cve-mitigation.md).
- **Next to hunt**: Indirect prompt-injection benchmarks in multi-agent tool pipelines and MCP privilege-escalation post-mortems.

### 14. Making agents effective at UX/UI design — **Thin (Gap)**
- **Covered by**: [AI Trust Calibration and Defensive UX](concepts/ai-trust-calibration-ux.md), [Browser UI Rendering and Task Scheduling](concepts/browser-ui-rendering-and-scheduling.md), [AI Product Evaluation and Error-Analysis Iteration](playbooks/ai-product-eval-and-iteration.md).
- **Gaps to hunt**: Screenshot/DOM visual-feedback loops (Playwright/CDP), design-system token enforcement, component-library grounding, and automated accessibility/layout verification.

### 15. Making agents effective at 3D design & conception — **Gap**
- **Covered by**: *None yet.*
- **Gaps to hunt**: Programmatic CAD workflows (`OpenSCAD`, `CadQuery`, `Build123d`), procedural Blender/USD/Three.js generation, multi-view visual/geometric verification loops, and spatial/tolerance constraints.

### 16. Preserving human skill retention & architectural ownership — **Thin (Gap)**
- **Covered by**: [Agent-Native Organization Operations and Provenance](playbooks/agent-native-org-operations.md), [System Safety, Operations Gradients, and Kind Environments](concepts/system-safety-and-operations-gradients.md), [Engineering Org Scaling, Self-Serve Analytics, and DevEx](playbooks/engineering-org-scaling-and-devex.md).
- **Gaps to hunt**: Empirical studies on developer skill atrophy, deliberate-practice rituals with coding agents, architectural ownership boundaries, and junior-engineer onboarding in AI-native teams.
