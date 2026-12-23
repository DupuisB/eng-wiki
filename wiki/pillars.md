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
| 3 | Effective agent prompting | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 4 | Context engineering & memory hygiene | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 5 | Current agent capabilities & hard limitations | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 6 | Designing & writing effective Skills (`SKILL.md`) and `AGENTS.md` | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 7 | High-leverage tools & MCPs worth adopting | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 8 | Token & cost optimization (comparisons, trade-offs, ROI) | **Partial** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 9 | Repo structure for agent-assisted engineering | **Partial** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 10 | Deterministic verification loops & closing the feedback loop | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 11 | Diff hygiene, code review, & preventing "slop debt" | **Partial** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 12 | Agent-assisted debugging & observability | **Partial** | [Runtimes & Observability](guides/systems-performance-and-observability.md) |
| 13 | Security, sandboxing, & prompt-injection boundaries | **Strong** | [Agentic Systems](guides/agentic-systems-and-ai-engineering.md) |
| 14 | Making agents effective at UX/UI design | **Strong** | [Agentic UI & 3D](guides/agentic-ui-3d-and-visual-verification.md) |
| 15 | Making agents effective at 3D design & conception | **Strong** | [Agentic UI & 3D](guides/agentic-ui-3d-and-visual-verification.md) |
| 16 | Preserving human skill retention & architectural ownership | **Strong** | [Security & Engineering Leverage](guides/security-edge-and-engineering-ops.md) |

## Detailed Pillar Mapping

### 1. Multi-agent orchestration & collaboration patterns — **Strong**
- **Covered by**: [Long-Running Agent Harnesses and Multi-Agent Coordination](concepts/long-running-agent-harnesses.md), [Loop vs. Graph Agent Orchestration and Scaling Laws](concepts/loop-vs-graph-agent-orchestration.md), [Multi-Agent Team Scaling and Political-Economy Governance](concepts/multi-agent-team-scaling-and-governance.md), [Always-On Autonomous Agents (OpenClaw, Hermes, Dots, Muse)](concepts/always-on-autonomous-agents.md), [Durable Agent Compute (Sprites)](concepts/durable-agent-compute-sprites.md), [Agentic Software Factories and Anti-Slop Engineering](playbooks/agentic-software-factories.md), [Agent-Native Organization Operations and Provenance](playbooks/agent-native-org-operations.md).
- **Next to hunt**: Inter-agent conflict resolution on shared Git worktrees and longitudinal production postmortems on checkpointed cyclic graphs.

### 2. Best-in-class agentic workflows — **Strong**
- **Covered by**: [Agentic Coding Workflows and Large-Scale Migrations](playbooks/agentic-coding-and-migrations.md), [Ralph Wiggum and Fresh-Context Agent Loops](playbooks/ralph-wiggum-and-fresh-context-loops.md), [Agentic Software Factories and Anti-Slop Engineering](playbooks/agentic-software-factories.md), [Agentic Vulnerability Scanning, Patching, and Cybersecurity Evals](playbooks/agentic-vulnerability-scanning-and-patching.md), [Agent-Native Organization Operations and Provenance](playbooks/agent-native-org-operations.md).
- **Next to hunt**: End-to-end greenfield feature-delivery post-mortems comparing spec-driven vs. iterative TDD loops.

### 3. Effective agent prompting — **Strong**
- **Covered by**: [Agent Context Engineering, Memory, and Skills](concepts/agent-context-engineering-and-skills.md), [System-Prompt Structure and Instruction Hierarchy](concepts/system-prompt-structure-and-instruction-hierarchy.md), [Tool-Description Placement and Prefix Caching](concepts/tool-description-placement-and-prefix-caching.md), [Few-Shot Example Selection and Ordering](concepts/few-shot-example-selection-and-ordering.md), [Few-Shot Optimization and Tool Demonstrations](playbooks/few-shot-optimization-and-tool-demonstrations.md), [Structured-Output and Constrained-Decoding Failure Modes](concepts/structured-output-and-constrained-decoding-failure-modes.md), [Constrained Decoding Engines and JSON Schema Coverage](concepts/constrained-decoding-engines-and-json-schema-coverage.md), [Delusional Prompting and Verification Bounds](concepts/delusional-prompting-and-verification-bounds.md), [Bounded Decision Models vs. Generative LLMs](concepts/bounded-decision-models.md), [Agent-Native Organization Operations and Provenance](playbooks/agent-native-org-operations.md), [AI Prose Tells, Stylometry, and Style Transfer](concepts/ai-prose-tells-and-style-transfer.md), [Humanizing Agent Prose and Writing Style Instructions](playbooks/humanizing-agent-prose-and-style-guides.md).
- **Next to hunt**: Controlled production benchmarks on prompt-cache hit-rate decay under multi-turn compaction and cross-provider structured-output schema portability.

### 4. Context engineering & memory hygiene — **Strong**
- **Covered by**: [Agent Context Engineering, Memory, and Skills](concepts/agent-context-engineering-and-skills.md), [Contextual Retrieval and Hybrid RAG](concepts/contextual-retrieval-and-rag.md), [Long-Running Agent Harnesses and Multi-Agent Coordination](concepts/long-running-agent-harnesses.md).
- **Next to hunt**: Compaction-loss benchmarks across long-horizon coding sessions (>100k tokens).

### 5. Current agent capabilities & hard limitations — **Strong**
- **Covered by**: [AI Agent, Infra-Noise, and Safety Evaluations](playbooks/ai-agent-and-safety-evaluations.md), [AI R&D Automation and Frontier Pacing Metrics](concepts/ai-rd-automation-and-frontier-pacing-metrics.md), [Bounded Decision Models vs. Generative LLMs](concepts/bounded-decision-models.md), [LLM-as-a-Judge Failure Modes and Receipt Verification](concepts/llm-as-a-judge-verification.md), [Hallucination Detection and Abstractive Summary Evaluation](concepts/hallucination-detection-and-summary-eval.md), [Watchlist — Eval Awareness and Benchmark Contamination](watchlist/eval-awareness-and-contamination.md), [Watchlist — Silent vs. Trained-Down Capability Limiting](watchlist/silent-capability-limiting.md), [Watchlist — Contested AI Math Proofs](watchlist/contested-ai-math-proofs.md).
- **Next to hunt**: Failure taxonomies on cross-repo refactoring, stateful concurrency bugs, and long-horizon planning decay.

### 6. Designing & writing effective Skills (`SKILL.md`) and `AGENTS.md` — **Strong**
- **Covered by**: [Agent Context Engineering, Memory, and Skills](concepts/agent-context-engineering-and-skills.md), [Skill Eval Harnesses and Regression Testing](playbooks/skill-eval-harnesses-and-regression-testing.md), [Skill Packaging, Versioning, and Lockfile Integrity](concepts/skill-packaging-versioning-and-lockfiles.md), [Designing Repository Context Files (`AGENTS.md`, `CLAUDE.md`, and `GEMINI.md`)](playbooks/repository-context-files-agents-md.md), [Agent Tool Use, MCP Design, and Code Mode](concepts/agent-tool-use-and-mcp.md), [Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks](playbooks/datasette-and-streaming-analytics-tools.md).
- **Next to hunt**: Cross-skill composition interference benchmarks and automated skill-retirement policies across model upgrades.

### 7. High-leverage tools & MCPs worth adopting — **Strong**
- **Covered by**: [Agent Tool Use, MCP Design, and Code Mode](concepts/agent-tool-use-and-mcp.md), [Token Reduction vs. Billed Cost in Coding Agents](concepts/token-reduction-vs-billed-cost.md), [Agentic Frontend Design and Browser Verification Loops](playbooks/agentic-frontend-design-and-browser-loops.md), [Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks](playbooks/datasette-and-streaming-analytics-tools.md), [Watchlist — Early AI-Built Runtimes](watchlist/early-ai-built-runtimes.md).
- **Next to hunt**: Head-to-head practitioner benchmarks on AST/LSP code-search MCPs vs. native CLI wrappers and 60-day watchlist graduations.

### 8. Token & cost optimization (tool comparisons, trade-offs, and ROI) — **Partial**
- **Covered by**: [Token Reduction vs. Billed Cost in Coding Agents](concepts/token-reduction-vs-billed-cost.md), [Agent Tool Use, MCP Design, and Code Mode](concepts/agent-tool-use-and-mcp.md), [Local AI Inference, Model Economics, and Architectures](concepts/local-ai-and-frontier-model-economics.md), [Agent Intermediation, Identity, Token Fraud, and Spend Caps](concepts/agent-intermediation-and-identity.md), [Bounded Decision Models vs. Generative LLMs](concepts/bounded-decision-models.md), [Contextual Retrieval and Hybrid RAG](concepts/contextual-retrieval-and-rag.md), [LLM-as-a-Judge Failure Modes and Receipt Verification](concepts/llm-as-a-judge-verification.md).
- **Gaps to hunt**: Prompt-cache hit-rate engineering across long-horizon multi-agent runs and dynamic model-routing policies.

### 9. Repo structure for agent-assisted engineering — **Partial**
- **Covered by**: [Agentic Coding Workflows and Large-Scale Migrations](playbooks/agentic-coding-and-migrations.md), [Designing Repository Context Files (`AGENTS.md`, `CLAUDE.md`, and `GEMINI.md`)](playbooks/repository-context-files-agents-md.md), [CI Test Impact Analysis, E2E Synthetics, and Notebook Reproducibility](playbooks/ci-test-impact-and-synthetics.md), [Docs-as-Code Linting and Code-First Design Systems](playbooks/docs-as-code-and-design-systems.md), [Agent-Maintained Wikis and Human-Facing Documentation](playbooks/agent-maintained-wikis-and-human-docs.md), [Durable Agent Compute (Sprites)](concepts/durable-agent-compute-sprites.md).
- **Gaps to hunt**: Monorepo vs. polyrepo agent navigation benchmarks and module-boundary conventions that cut search turns.

### 10. Deterministic verification loops & closing the feedback loop — **Strong**
- **Covered by**: [Agentic Coding Workflows and Large-Scale Migrations](playbooks/agentic-coding-and-migrations.md), [Agentic Software Factories and Anti-Slop Engineering](playbooks/agentic-software-factories.md), [Agentic Property-Based Testing and Solver Loops](playbooks/agentic-property-based-testing.md), [LLM-Scaled Formal Verification and Proof Synthesis](concepts/llm-formal-verification-and-proof-synthesis.md), [Provable Inference with zkSNARKs (FlashProve)](concepts/provable-inference-zksnarks.md), [AI Agent, Infra-Noise, and Safety Evaluations](playbooks/ai-agent-and-safety-evaluations.md), [AI Product Evaluation and Error-Analysis Iteration](playbooks/ai-product-eval-and-iteration.md), [ML System Testing and Pipeline Verification](playbooks/ml-system-testing.md), [Data Completeness Monitoring and Continuous Formal Verification](concepts/data-completeness-and-formal-verification.md), [LLM-as-a-Judge Failure Modes and Receipt Verification](concepts/llm-as-a-judge-verification.md).
- **Next to hunt**: Differential fuzzing loops tuned for agent-generated code and cross-module invariant synthesis benchmarks.

### 11. Diff hygiene, code review, & preventing "slop debt" — **Partial**
- **Covered by**: [Agentic Software Factories and Anti-Slop Engineering](playbooks/agentic-software-factories.md), [Agentic Dead Code and Stale Feature Flag Cleanup](playbooks/agentic-dead-code-and-flag-cleanup.md), [Software Supply Chain Security, Attestations, and AI PR Defense](concepts/software-supply-chain-security.md), [Agentic Coding Workflows and Large-Scale Migrations](playbooks/agentic-coding-and-migrations.md).
- **Gaps to hunt**: PR-size and stacking policies for agentic diffs, automated review-bot precision/recall benchmarks, and longitudinal "slop debt" post-mortems.

### 12. Agent-assisted debugging & observability — **Partial**
- **Covered by**: [Long-Running Agent Harnesses and Multi-Agent Coordination](concepts/long-running-agent-harnesses.md), [Production LLM Ops, Weak Supervision, and Serving Postmortems](playbooks/production-llm-and-ml-ops.md), [Continuous Profiling Across Python, PHP, JVM, and Go](concepts/continuous-profiling-runtimes.md), [Observability Statistics, Algorithmic Alerting, and Semantic Translation](concepts/observability-statistics-and-semantics.md), [Linux Block IO Tail-Latency Tracing with blktrace](playbooks/linux-block-io-tracing-blktrace.md).
- **Gaps to hunt**: Agent-driven incident RCA workflows, structured trace/log querying for coding agents, and live-debugger replay loops.

### 13. Security, sandboxing, & prompt-injection boundaries — **Strong**
- **Covered by**: [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](concepts/agent-containment-and-sandboxing.md), [Always-On Autonomous Agents (OpenClaw, Hermes, Dots, Muse)](concepts/always-on-autonomous-agents.md), [Firecracker MicroVM Isolation and Snapshot Cloning](concepts/firecracker-microvm-isolation-and-cloning.md), [Durable Agent Compute (Sprites)](concepts/durable-agent-compute-sprites.md), [Software Supply Chain Security, Attestations, and AI PR Defense](concepts/software-supply-chain-security.md), [Agent Intermediation, Identity, Token Fraud, and Spend Caps](concepts/agent-intermediation-and-identity.md), [Agentic Vulnerability Scanning, Patching, and Cybersecurity Evals](playbooks/agentic-vulnerability-scanning-and-patching.md), [WAF Compensating Controls, Edge Proxy Shielding, and AI Pentest Defense](playbooks/waf-and-edge-cve-mitigation.md), [Watchlist — Embedded WebView CA Patching Lag](watchlist/embedded-webview-ca-patching-lag.md).
- **Next to hunt**: Indirect prompt-injection benchmarks in multi-agent tool pipelines and MCP privilege-escalation post-mortems.

### 14. Making agents effective at UX/UI design — **Strong**
- **Covered by**: [Agentic Frontend Design and Browser Verification Loops](playbooks/agentic-frontend-design-and-browser-loops.md), [Design-System Contracts (`DESIGN.md`) and Figma MCP Grounding](concepts/design-md-and-figma-mcp-grounding.md), [UI-to-Code Visual Optimization and Layout Grounding](concepts/ui-to-code-visual-optimization.md), [VLM Visual Judges and UI Evaluation Metrics](concepts/vlm-visual-judges-and-ui-evals.md), [AI Trust Calibration and Defensive UX](concepts/ai-trust-calibration-ux.md), [Browser UI Rendering and Task Scheduling](concepts/browser-ui-rendering-and-scheduling.md), [AI Product Evaluation and Error-Analysis Iteration](playbooks/ai-product-eval-and-iteration.md).
- **Next to hunt**: Multi-viewport responsive regression benchmarks and automated WCAG contrast/keyboard-trap verification suites.

### 15. Making agents effective at 3D design & conception — **Strong**
- **Covered by**: [Parametric CAD Code Generation](concepts/parametric-cad-code-generation.md), [Visual Program Search and Verifier Scaling in 3D Graphics](concepts/visual-program-search-and-verifier-scaling.md), [CAD and 3D Visual Verification Loops](playbooks/cad-and-3d-visual-verification-loops.md), [3D and CAD Evaluation Metrics](concepts/3d-and-cad-evaluation-metrics.md).
- **Next to hunt**: Multi-part assembly tolerance/clearance verification and production KCL/STEP manufacturing post-mortems.

### 16. Preserving human skill retention & architectural ownership — **Strong**
- **Covered by**: [Epistemic and Comprehension Debt](concepts/epistemic-and-comprehension-debt.md), [Metacognitive Friction and Deliberate Practice with Coding Agents](playbooks/metacognitive-friction-and-deliberate-practice.md), [AI Productivity Paradox and Perception Gap](concepts/ai-productivity-paradox-and-perception-gap.md), [AI-Native Apprenticeship and Team Topology](playbooks/ai-native-apprenticeship-and-team-topology.md), [Agent-Native Organization Operations and Provenance](playbooks/agent-native-org-operations.md), [System Safety, Operations Gradients, and Kind Environments](concepts/system-safety-and-operations-gradients.md), [Engineering Org Scaling, Self-Serve Analytics, and DevEx](playbooks/engineering-org-scaling-and-devex.md).
- **Next to hunt**: Longitudinal (>6 month) skill-retention cohort studies and adaptive gate-fading telemetry in production IDEs.

## Foundational Systems & ML Tracks (Outside the 16 Agent Pillars)

Recurring feeds in `sources.yaml` (e.g., Jepsen, Marc Brooker, Fly.io, Cloudflare, Datadog, Eugene Yan, Hamel Husain) also populate durable distributed-systems, storage-engine, hardware-performance, and applied-ML reference pages organized under [Distributed Systems & Operational Resilience](guides/distributed-systems-and-resilience.md), [Databases, Storage Engines, & Data Pipelines](guides/databases-storage-and-data-pipelines.md), [Applied ML, Search/RecSys, & Evaluation Rigor](guides/applied-ml-recsys-and-evaluation.md), [Runtimes, Hardware Performance, & Observability](guides/systems-performance-and-observability.md), and [Security, Edge Defense, & Engineering Leverage](guides/security-edge-and-engineering-ops.md). Browse the [Full Catalog](index.md) for the complete 1:1 index.
