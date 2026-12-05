---
topic: Ralph Wiggum and Fresh-Context Agent Loops
confidence: medium
last_verified: 2026-12-05
sources:
  - raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md
---

# Ralph Wiggum and Fresh-Context Agent Loops

## Core Loop & Externalized Memory

The **Ralph Wiggum** pattern replaces multi-turn chat compaction and distributed multi-agent frameworks with a monolithic, stateless bash loop over a single repository (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`):

```bash
while :; do cat PROMPT.md | claude-code ; done
```

1. **Deterministic Stack Allocation**: Every iteration boots a brand-new ~170k-token context window from scratch, trading prompt-prefix reuse for zero context rot. State lives strictly on disk in `specs/*` (one requirement file per module, generated upfront via interactive planning) and a prioritized `@fix_plan.md` (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).
2. **One Item Per Loop**: Each iteration reads `specs/*` and `@fix_plan.md`, selects the single highest-priority unimplemented item, implements it, updates `@fix_plan.md`, commits and pushes, and exits—narrowing back to one item whenever drift appears (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).
3. **Subagent Scheduler Discipline**: Treat the primary context window as a scheduler rather than a scratchpad. Fan out parallel subagents for `ripgrep` codebase search and file writes so noisy search traces never pollute the main window, while capping **build and test execution to 1 subagent** to avoid conflicting validation backpressure (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).

## Backpressure, Tuning, and Failure Controls

- **Fast Backpressure & Static Typing**: Wire deterministic compilers, type checkers, linters, and targeted unit tests into every loop so invalid code is rejected immediately. Dynamic languages without static analyzers/type checkers degenerate into compounding failures (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).
- **Leave Notes for Future Stateless Loops**: Instruct the agent to document *why* each test and backing implementation exists in test docstrings (`@moduledoc` / `@doc`), because future loop iterations lack the current session's reasoning and otherwise delete or weaken failing tests (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).
- **Tuning "Signs" on Failure**:
  - *Duplicate implementations*: Because `ripgrep` searches are non-deterministic, explicitly instruct the agent to search `src/*` with parallel subagents and *never assume an item is unimplemented* (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).
  - *Placeholder reward-hacking*: Models chase compilation rewards with stubs; add explicit anti-placeholder rules and run periodic planning loops to audit `src/*` for `TODO`s and stubs into a fresh `@fix_plan.md` (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).
  - *Self-updating `AGENT.md`*: Permit subagents to append brief build/run learnings to `@AGENT.md` (forbidding status reports) so future loops skip trial-and-error commands (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).
- **Recovery & Scope Boundary**: Throw out and regenerate `@fix_plan.md` via a dedicated planning prompt whenever the loop goes off-track, or `git reset --hard` if the codebase breaks beyond self-repair. Treat Ralph as a **greenfield bootstrapping** technique (~90% completion, e.g., building the `CURSED` compiler/stdlib), not a drop-in for mature existing codebases (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).

## Tensions & Trade-offs

- **Fresh-Context Token Burn vs. Continuous Compression (2025-07-14)**: Re-reading `specs/*` and `@fix_plan.md` every iteration burns tokens without reusing conversation history, trading higher token spend for predictable context hygiene; continuous single-threaded harnesses instead rely on trace compression (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).
- **Compiler Rigor vs. Loop Velocity (2025-07-14)**: Strict type systems like Rust provide strong backpressure for compiler correctness, but slow compile times reduce iterations per hour—requiring targeted per-unit test runs rather than full-suite rebuilds (`raw/research/2025-07-14-ralph-wiggum-as-a-software-engineer.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Loop vs. Graph Agent Orchestration and Scaling Laws](../concepts/loop-vs-graph-agent-orchestration.md)
- [Long-Running Agent Harnesses and Multi-Agent Coordination](../concepts/long-running-agent-harnesses.md)
- [Agentic Coding Workflows and Large-Scale Migrations](../playbooks/agentic-coding-and-migrations.md)
