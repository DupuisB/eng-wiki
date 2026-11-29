---
topic: AI Agent, Infra-Noise, and Safety Evaluations
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2026-01-09-demystifying-evals-for-ai-agents.md
  - raw/articles/2026-01-21-designing-ai-resistant-technical-evaluations.md
  - raw/articles/2026-02-05-quantifying-infrastructure-noise-in-agentic-coding-evals.md
  - raw/articles/2026-04-07-how-we-built-a-real-world-evaluation-platform-for-autonomous-sre-agents-at-scale.md
  - raw/articles/2026-11-13-building-strong-safety-evaluations.md
---

# AI Agent, Infra-Noise, and Safety Evaluations

## Core Mechanisms

### 1. Agent Eval Design (`pass@k` vs. `pass^k`)
- **Grade outcomes, not rigid trajectories**: Checking exact tool-call paths punishes valid creative solutions; verify final environment state + transcript invariants (`raw/articles/2026-01-09-demystifying-evals-for-ai-agents.md`).
- **Consistency metrics**: `pass@k` (at least 1 of $k$ succeeds; for coding tools) vs. `pass^k` (all $k$ succeed, e.g. $0.75^3 \approx 42\%$; for customer reliability). Graduate saturated capability evals into regression suites (`raw/articles/2026-01-09-demystifying-evals-for-ai-agents.md`).
- **0-to-1 roadmap**: Start with **20–50 tasks** from real failures; isolate trials; test both triggering and non-triggering inputs; read transcripts (`raw/articles/2026-01-09-demystifying-evals-for-ai-agents.md`).

### 2. Noisy World-Snapshots for SRE Evals (Datadog)
- Pair ground-truth RCAs with **world-snapshots** preserving incident-time *telemetry queries* (since raw telemetry TTLs expire) expanded to include related noisy services/red herrings. Collect labels in-product from user feedback and pre-validate with an agentic judge routing low-confidence cases to humans (`raw/articles/2026-04-07-how-we-built-a-real-world-evaluation-platform-for-autonomous-sre-agents-at-scale.md`).

### 3. Infrastructure Noise & Headroom Calibration
- Setting container guaranteed RAM == hard OOM ceiling (`1x`) causes spurious OOM kills; decouple floor from ceiling so infra errors collapse while extra compute stays within noise (`raw/articles/2026-02-05-quantifying-infrastructure-noise-in-agentic-coding-evals.md`).

### 4. Multi-Turn Safety & AI-Resistant Hiring Evals
- **Safety evals (Inspect + Petri)**: Pair *harmless response rate* with *over-refusal rate* on dual-use/crisis prompts. Simulate multi-turn attackers; score transcripts with an atomic binary rubric (**1 bad turn fails the conversation**) using a *different* model family as grader; preregister with $\ge 100$ multi-turn / $\ge 1,000$ single-turn items (`raw/articles/2026-11-13-building-strong-safety-evaluations.md`).
- **AI-resistant hiring**: Standard realistic take-homes (TPU bank-conflict transpose) were solved by Opus 4.5; Anthropic shifted to out-of-distribution Zachtronics-style puzzles (*Shenzhen I/O*) with **no provided debugger** (`raw/articles/2026-01-21-designing-ai-resistant-technical-evaluations.md`).

## Quantitative Benchmarks
- **CORE-Bench grader bug**: Rigid float grading caused Opus 4.5 to score **42%**; fixing harness/grader jumped it to **95%** (`raw/articles/2026-01-09-demystifying-evals-for-ai-agents.md`).
- **Terminal-Bench 2.0 infra noise**: `1x` $\rightarrow$ `uncapped` RAM dropped infra errors **5.8% $\rightarrow$ 0.5%** and lifted score **+6 pp** ($p < 0.01$). Combined with 1–2 pp binomial CIs, leaderboard gaps **<3 pp** are unreliable without matched infra (`raw/articles/2026-02-05-quantifying-infrastructure-noise-in-agentic-coding-evals.md`).
- **Datadog SRE evals**: In-product collection boosted labels **~10×**; agentic pre-validation cut human review time **>95%**; adding realistic snapshot noise cut pass rate **~11%** (`raw/articles/2026-04-07-how-we-built-a-real-world-evaluation-platform-for-autonomous-sre-agents-at-scale.md`).
- **API vs. product safety gap**: Claude Fable 5.1 showed a **34 pp** gap (**60% raw API vs. 94% `claude.ai`**) on self-harm due to system-prompt instructions (`raw/articles/2026-11-13-building-strong-safety-evaluations.md`).

## Tensions & Trade-offs
- **Clean-room vs. noisy evals (2026-04-07)**: Noisy snapshots lower headline pass rates (-11%) and drop expired legacy labels (-35%), but are required for production predictiveness (`raw/articles/2026-04-07-how-we-built-a-real-world-evaluation-platform-for-autonomous-sre-agents-at-scale.md`).
- **Realism vs. AI-resistance in hiring (2026-01-21)**: Out-of-distribution puzzles resist LLMs at the cost of job realism (`raw/articles/2026-01-21-designing-ai-resistant-technical-evaluations.md`).
