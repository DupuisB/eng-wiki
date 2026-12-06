---
topic: Agentic Dead Code and Stale Feature Flag Cleanup
confidence: high
last_verified: 2026-12-05
sources:
  - raw/research/2026-12-05-using-ai-to-delete-code-agentic-tech-debt-cleanup-at-uber.md
  - raw/research/2026-09-22-dead-code-removal-with-coding-agents.md
---

# Agentic Dead Code and Stale Feature Flag Cleanup

## Core Mechanisms

### 1. Hybrid Deterministic + Agentic Cleanup (`Uber AutoClean`)
Stale feature flags and dead branches bloat human cognitive load and force coding agents to waste context tokens parsing unreachable paths (`raw/research/2026-12-05-using-ai-to-delete-code-agentic-tech-debt-cleanup-at-uber.md`). Yet deletion is rarely a simple regex: inlining a rolled-out boolean flag propagates through struct fields, call sites, helper parameters, and tests (`raw/research/2026-12-05-using-ai-to-delete-code-agentic-tech-debt-cleanup-at-uber.md`).

Uber’s **AutoClean** splits deterministic rewriting from contextual judgment across three stages (`raw/research/2026-12-05-using-ai-to-delete-code-agentic-tech-debt-cleanup-at-uber.md`):
1. **Scoped rewrite + `PolyglotPiranha` MCP**: The agent traces callers and config propagation, but delegates boolean algebra and conditional simplification to **PolyglotPiranha** via MCP so the LLM never silently flips a production branch condition.
2. **Scoped CI fixers**: Monorepo CI surfaces cross-target breakage. Cheap deterministic fixers run first (unused defaults, lint); agentic fixers handle test rewrites/deletions and are **strictly restricted to editing test files** so they cannot make a failing test pass by altering production code.
3. **Static checks + `CodeCourt` parallel property judges**: Because an agent can pass CI by deleting a test that still protects live behavior or by stopping cleanup halfway, **CodeCourt** runs independent, single-property reviewer agents in parallel—**No additions**, **Preserves semantics**, **No intent drift**, **No agent artifacts**—and drops the diff before a human sees it if any judge fails.

### 2. Multi-Signal Reachability & Reviewable Slices (`Factory`)
Static analysis alone misses code reachable via reflection, dynamic imports, framework conventions, dependency injection, plugins, or external package consumers (`raw/research/2026-09-22-dead-code-removal-with-coding-agents.md`). Safe agentic deletion requires:
- **Independent corroborating signals**: Combine compiler diagnostics (e.g., TypeScript `noUnusedLocals`), grep/string/config-key searches, ownership/VCS history (rollback flags, DR migration scripts), and runtime registration checks; `"no text matches"` alone is weak evidence (`raw/research/2026-09-22-dead-code-removal-with-coding-agents.md`).
- **One coherent path per diff**: Delete one path at a time without mixing in formatting or redesigns, regenerate lockfiles/snapshots via repo commands, and mark uncertain consumers as blockers—leaving questionable code is safer than breaking a hidden contract (`raw/research/2026-09-22-dead-code-removal-with-coding-agents.md`).

## Quantitative Benchmarks
- **Uber `AutoClean` production impact**: Cleaned up **>16,000 feature flags** and deleted **>1,000,000 lines of code** across Uber’s monorepos (`raw/research/2026-12-05-using-ai-to-delete-code-agentic-tech-debt-cleanup-at-uber.md`).

## Tensions & Trade-offs
- **Single end-to-end reviewer vs. decomposed property judges (2026-12-05)**: Uber found that a single reviewer agent checking all cleanup constraints end-to-end underperformed decomposing into parallel, single-property reviewer sub-agents (`CodeCourt`) (`raw/research/2026-12-05-using-ai-to-delete-code-agentic-tech-debt-cleanup-at-uber.md`).
- **Aggressive deletion vs. hidden runtime contracts (2026-09-22)**: Over-eager pruning can remove reflection-bound handlers or disaster-recovery utilities; requiring multiple independent signals and blocking on uncertain consumers trades raw deletion velocity for revertability (`raw/research/2026-09-22-dead-code-removal-with-coding-agents.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Agentic Software Factories and Anti-Slop Engineering](../playbooks/agentic-software-factories.md)
- [Agentic Coding Workflows and Large-Scale Migrations](../playbooks/agentic-coding-and-migrations.md)
