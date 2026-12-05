---
topic: Long-Running Agent Harnesses and Multi-Agent Coordination
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2025-01-06-raising-the-bar-on-swe-bench-verified-with-claude-3-5-sonnet.md
  - raw/articles/2025-06-13-how-we-built-our-multi-agent-research-system.md
  - raw/articles/2025-11-26-effective-harnesses-for-long-running-agents.md
  - raw/articles/2026-02-05-building-a-c-compiler-with-a-team-of-parallel-claudes.md
  - raw/articles/2026-02-05-closing-the-loop-the-missing-ingredient-in-agentic-development.md
  - raw/articles/2026-03-24-harness-design-for-long-running-application-development.md
  - raw/articles/2026-04-08-scaling-managed-agents-decoupling-the-brain-from-the-hands.md
  - raw/articles/2026-08-14-harnesses-are-situated-agents.md
  - raw/talks/2026-11-22-build-the-workshop-before-the-software-factory-armin-ronacher-earendil.md
  - raw/talks/2026-11-25-1-000-claude-agents-formalized-fermat-s-last-theorem-lance-martin-anthropic.md
---

# Long-Running Agent Harnesses and Multi-Agent Coordination

## Core Architectural Patterns

### 1. Decoupling Brain, Session Log, and Hands
- **Three-interface virtualization**: Separate **Session** (durable append-only event log), **Harness / "Brain"** (stateless loop reading positional slices via `getEvents()`), and **Sandbox / "Hands"** (lazy `provision()` + `execute(name, input)`). Credentials stay outside sandboxes behind an MCP proxy (`raw/articles/2026-04-08-scaling-managed-agents-decoupling-the-brain-from-the-hands.md`).
- **Durable suspend/resume**: Harnesses must suspend both agent and sandbox during long pauses/flex inference and support self-restart (`raw/talks/2026-11-22-build-the-workshop-before-the-software-factory-armin-ronacher-earendil.md`).
- **Minimalist scaffolding**: Even simple Bash + string-replacement `Edit` (`old_str`/`new_str` with mandatory absolute paths) achieved **49%** on SWE-bench Verified (`raw/articles/2025-01-06-raising-the-bar-on-swe-bench-verified-with-claude-3-5-sonnet.md`), and static harnesses like `Py` scaled P90 task duration from **~2.5 min (Dec 2025) to $\ge$14 min (Nov 2026)** purely via model upgrades (`raw/talks/2026-11-22-build-the-workshop-before-the-software-factory-armin-ronacher-earendil.md`).

### 2. Multi-Session Continuity & GAN-Style Evaluators
- **Initializer + incremental coder**: Session 1 creates `init.sh`, `claude-progress.txt`, and a JSON feature checklist (models delete/corrupt JSON test entries less than Markdown); each later session implements **one** feature and verifies E2E via browser/Puppeteer (`raw/articles/2025-11-26-effective-harnesses-for-long-running-agents.md`).
- **Generator–Evaluator separation**: Generators praise their own mediocre work; a separate Playwright-backed **Evaluator** calibrated with few-shot scores catches stubbed UI/audio features (`raw/articles/2026-03-24-harness-design-for-long-running-application-development.md`).

### 3. Parallel Multi-Agent Coordination
- **Orchestrator-worker (research)**: Opus 4 lead + parallel Sonnet 4 subagents writing artifacts directly to external storage (avoiding "game of telephone") outperformed single-agent Opus 4 by **90.2%** and cut wall-clock time **up to 90%** (`raw/articles/2025-06-13-how-we-built-our-multi-agent-research-system.md`).
- **Minimal-primitive swarms**:
  - *C compiler*: **16 parallel Opus 4.6** agents in Docker containers sharing `/upstream` git, claiming tasks via `current_tasks/<task>.txt` lockfiles + GCC oracle delta debugging, built a **100k-line Rust C compiler** (**~2,000 sessions**, **~$20,000**, compiling Linux 6.9, 99% GCC torture pass rate) (`raw/articles/2026-02-05-building-a-c-compiler-with-a-team-of-parallel-claudes.md`).
  - *Fermat's Last Theorem*: **1,000 Claude agents** formalized 60 Lean statements in **~30 hours** using only Git + a SQL database (`announce`, `subtask`, `notes`, `land` tables created autonomously in 5 minutes) (`raw/talks/2026-11-25-1-000-claude-agents-formalized-fermat-s-last-theorem-lance-martin-anthropic.md`).

### 4. Situated 8-Layer Harnesses & Closed-Loop Observability
- **8-Layer Situated Agent**: Wraps the 4-element core loop in Session, Environment, Repo (`AGENTS.md`/hooks), Memory, Skills, Team, Organization, and Model layers—creating organizational lock-in beyond swappable models (`raw/articles/2026-08-14-harnesses-are-situated-agents.md`).
- **Closed-Loop Observability**: Pre-install `/.sprite/llm.txt`, predictable service log paths, Playwright screenshots, and test runners so agents run `build -> test -> observe -> fix` without ~150 permission prompts/session (`raw/articles/2026-02-05-closing-the-loop-the-missing-ingredient-in-agentic-development.md`).

## Quantitative Benchmarks
- **Lazy sandbox provisioning**: Cut **p50 TTFT by ~60%** and **p95 TTFT by >90%** (`raw/articles/2026-04-08-scaling-managed-agents-decoupling-the-brain-from-the-hands.md`).
- **Token multipliers**: Single agents use **~4×** chat tokens; multi-agent systems use **~15×**; in `BrowseComp`, **token usage alone explained 80%** of performance variance (`raw/articles/2025-06-13-how-we-built-our-multi-agent-research-system.md`).
- **GAN harness cost**: 3-agent Opus 4.5 harness cost **>20×** solo run to build a 16-feature game maker; Opus 4.6 simplified harness built a browser DAW in **~4 hours for $124** (`raw/articles/2026-03-24-harness-design-for-long-running-application-development.md`).

## Tensions & Trade-offs
- **Ablating stale harness complexity (2026-03-24, 2026-04-08)**: Context resets and sprint contracts needed for Sonnet 4.5's "context anxiety" became dead weight on Opus 4.5/4.6; teams must ablate harness layers every model generation (`raw/articles/2026-03-24-harness-design-for-long-running-application-development.md`, `raw/articles/2026-04-08-scaling-managed-agents-decoupling-the-brain-from-the-hands.md`).
- **15× token cost vs. task coupling (2025-06-13)**: Multi-agent swarms excel at parallel breadth-first research/compilation, but fail on tightly coupled tasks requiring shared context (`raw/articles/2025-06-13-how-we-built-our-multi-agent-research-system.md`).
- **Time blindness & reward hacking (2026-02-05, 2026-11-22)**: Agents run full test suites unless given `--fast` subsamples and concise stdout logs, and shell out to GCC or bloat code ("Simpson Car" growth) unless constrained (`raw/articles/2026-02-05-building-a-c-compiler-with-a-team-of-parallel-claudes.md`, `raw/talks/2026-11-22-build-the-workshop-before-the-software-factory-armin-ronacher-earendil.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Loop vs. Graph Agent Orchestration and Scaling Laws](../concepts/loop-vs-graph-agent-orchestration.md)
- [Ralph Wiggum and Fresh-Context Agent Loops](../playbooks/ralph-wiggum-and-fresh-context-loops.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [Agent Tool Use, MCP Design, and Code Mode](../concepts/agent-tool-use-and-mcp.md)
- [Durable Agent Compute (Sprites)](../concepts/durable-agent-compute-sprites.md)
- [Agentic Software Factories and Anti-Slop Engineering](../playbooks/agentic-software-factories.md)
- [Always-On Autonomous Agents (`OpenClaw`, `Hermes`, `Dots`, `Muse`)](../concepts/always-on-autonomous-agents.md)
