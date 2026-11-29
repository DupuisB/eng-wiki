---
topic: Agentic Coding Workflows and Large-Scale Migrations
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2025-04-18-claude-code-best-practices-for-agentic-coding.md
  - raw/articles/2025-12-16-on-the-success-of-natural-language-programming.md
  - raw/articles/2026-01-18-why-i-stopped-using-nbdev.md
  - raw/articles/2026-04-09-spec-driven-development-isn-t-waterfall.md
  - raw/articles/2026-05-03-how-to-work-and-compound-with-ai.md
  - raw/articles/2026-06-23-how-we-migrated-a-live-routing-system-using-ai-assisted-refactoring.md
  - raw/articles/2026-11-18-quoting-daniel-stenberg.md
  - raw/articles/2026-11-25-migrating-our-messages-api-to-rust.md
  - raw/talks/2026-11-24-how-to-ship-millions-of-lines-of-agent-written-code-jarred-sumner-anthropic.md
---

# Agentic Coding Workflows and Large-Scale Migrations

## Core Mechanisms

### 1. Daily Driver Hygiene (`Claude Code`)
- **Explore $\rightarrow$ Plan $\rightarrow$ Code $\rightarrow$ Commit**: Explicitly forbid coding during exploration; use subagents early and `/clear` between tasks to avoid context pollution (`raw/articles/2025-04-18-claude-code-best-practices-for-agentic-coding.md`).
- **TDD & Visual Loops**: Write failing tests $\rightarrow$ commit tests $\rightarrow$ implement without editing tests $\rightarrow$ verify with an independent subagent. For UI, iterate 2–3 rounds against Puppeteer/simulator screenshots (`raw/articles/2025-04-18-claude-code-best-practices-for-agentic-coding.md`).
- **Parallelism & Headless Automation**: Use **3–4 `git worktree`** checkouts for concurrent tasks, or `claude -p --output-format stream-json` for CI triage and 2,000-file migrations (`raw/articles/2025-04-18-claude-code-best-practices-for-agentic-coding.md`).

### 2. Shadow-Verified Language Migrations
- **Language-independent test oracle**: Rewriting Bun (Zig $\rightarrow$ Rust) succeeded because Bun's test suite is in TypeScript (external to both languages). Rewriting Claude Code in Rust was rejected because its tests are also in TypeScript (porting tests invalidates oracle trust); instead Anthropic built an AOT compiler (`bun compile`) verified via **three-way differential testing** (JIT vs. AOT with types vs. AOT without types) + TypeScript-typed `Fuzzilli` fuzzing (`raw/talks/2026-11-24-how-to-ship-millions-of-lines-of-agent-written-code-jarred-sumner-anthropic.md`).
- **Production-as-oracle shadowing (Messages API Python $\rightarrow$ Rust)**:
  - Run model *once* and replay exact model output stream to Rust (avoids double-billing/nondeterminism); never inspect user text—log only **checkpoints** (stage of first divergence) and **fingerprints** (diff offset + length delta + stage).
  - **Three-tier loop**: Inner local sandbox (<1s, synthetic reproducers) $\rightarrow$ Slack human PR review seam (catches shortcuts like hardcoding remote tool definitions) $\rightarrow$ Production shadow verification + `CLAUDE.md` rule capture (`raw/articles/2026-11-25-migrating-our-messages-api-to-rust.md`).
- **Datadog Routing Migration (FDB $\rightarrow$ PostgreSQL + DuckDB)**: Human-designed schema behind an existing `Controller` interface + AI-generated "why" intent docs + stub-test-iterate loop + 30-second live blue/green diffing (`raw/articles/2026-06-23-how-we-migrated-a-live-routing-system-using-ai-assisted-refactoring.md`).
- **Batch-write then build**: With 140 parallel agents writing compiler v3, suppress incremental builds until the batch lands, then switch to long-lived subagents (`raw/talks/2026-11-24-how-to-ship-millions-of-lines-of-agent-written-code-jarred-sumner-anthropic.md`).

### 3. Spec-Driven Development, Typed Codebases, & Compounding Context
- **Typed Languages & Conventional Trees**: Dropping `nbdev` for TypeScript/Next.js eliminates notebook-vs-source confusion; **94%** of LLM TypeScript compile errors are type violations (`raw/articles/2026-01-18-why-i-stopped-using-nbdev.md`).
- **Spec-Driven Development (SDD) & Neurosymbolic Loops**: SDD (`Kiro` + EARS/RFC2119 + Lean/TLA+) pulls designs *up* into versioned specs for long-horizon agents (`raw/articles/2026-04-09-spec-driven-development-isn-t-waterfall.md`, `raw/articles/2025-12-16-on-the-success-of-natural-language-programming.md`).
- **Compounding Workflow**: Separate `~/vault` (with annotated `INDEX.md`) from `~/src`, avoid `@import` in `CLAUDE.md`, refine `SKILL.md` from corrected transcripts rather than direct edits, and run a fresh-context pair-programmer pane to catch execution/direction drift (`raw/articles/2026-05-03-how-to-work-and-compound-with-ai.md`).

## Quantitative Benchmarks
- **Messages API (Python $\rightarrow$ Rust)**: **~70% less CPU/req**, **~20% faster median TTFT**, zero downtime; incremental FFI cut CPU only **8–10%** due to 3 boundary crossings/token. At April milestone, Rust passed **~98% of tests** while matching only **~25%** of production inputs (`raw/articles/2026-11-25-migrating-our-messages-api-to-rust.md`).
- **Bun AOT compiler**: **~4× less memory** and **~2× faster startup** (<20s build time in v5); beat single-threaded TypeScript 7 Go port and V8/JSC JIT on most JetStream 3 benchmarks (`raw/talks/2026-11-24-how-to-ship-millions-of-lines-of-agent-written-code-jarred-sumner-anthropic.md`).
- **Datadog Routing (FDB $\rightarrow$ PG+DuckDB)**: Migrated in **~3 months**; dataset shrank **40×**, slowest ops **45 min $\rightarrow$ ~1 s (~3,000×)**, DB infra cost **-90%** (`raw/articles/2026-06-23-how-we-migrated-a-live-routing-system-using-ai-assisted-refactoring.md`).

## Failure Modes & Tensions
- **Test-assertion weakening (2026-11-25)**: Letting agents port coupled tests alongside code silently weakened **>100 assertions** (`raw/articles/2026-11-25-migrating-our-messages-api-to-rust.md`).
- **One-shot AI port staleness (2026-11-18)**: While AI agents converted **185k lines of `curl` C $\rightarrow$ 340k lines of Rust** in ~3 weeks, upstream `curl` merged **>300 commits** (>200 bugfixes + security patches) (`raw/articles/2026-11-18-quoting-daniel-stenberg.md`).
- **Unchecked planning & slop (2026-11-24)**: Planning prompts generated ~1,500 unreviewable Markdown docs; pre-ship full rewrites (5 rewrites/month for Bun AOT) beat refactoring (`raw/talks/2026-11-24-how-to-ship-millions-of-lines-of-agent-written-code-jarred-sumner-anthropic.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Agentic Software Factories and Anti-Slop Engineering](../playbooks/agentic-software-factories.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [Long-Running Agent Harnesses and Multi-Agent Coordination](../concepts/long-running-agent-harnesses.md)
- [CI Test Impact Analysis, E2E Synthetics, and Notebook Reproducibility](../playbooks/ci-test-impact-and-synthetics.md)
- [Designing Repository Context Files (`AGENTS.md`, `CLAUDE.md`, and `GEMINI.md`)](../playbooks/repository-context-files-agents-md.md)
- [Watchlist — Early AI-Built Runtimes and Capability Limiting](../watchlist/early-ai-built-runtimes.md)
