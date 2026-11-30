---
topic: Designing Repository Context Files (AGENTS.md, CLAUDE.md, and GEMINI.md)
confidence: high
last_verified: 2026-11-29
sources:
  - raw/research/2025-11-25-using-claude-md-files-customizing-claude-code-for-your-codebase.md
  - raw/research/2025-11-25-writing-a-good-claude-md.md
  - raw/research/2026-01-23-on-the-impact-of-agents-md-files-on-the-efficiency-of-ai-coding-agents.md
  - raw/research/2026-01-27-agents-md-outperforms-skills-in-our-agent-evals.md
  - raw/research/2026-01-31-evaluating-agents-md-are-repository-level-context-files-helpful-for-coding-agent.md
  - raw/research/2026-06-18-provide-context-with-gemini-md-files.md
  - raw/research/2026-11-29-agents-md.md
  - raw/research/2026-11-29-custom-instructions-with-agents-md.md
  - raw/research/2026-10-29-do-context-files-help-coding-agents-a-two-agent-ablation-study-on-real-repositor.md
  - raw/research/2026-01-31-toward-an-evidence-based-template-for-agent-instruction-files-an-empirical-study.md
---

# Designing Repository Context Files (`AGENTS.md`, `CLAUDE.md`, and `GEMINI.md`)

Repository-level context files act as a persistent "README for agents," injecting project conventions, build/test commands, and architectural boundaries into every session (`raw/research/2026-11-29-agents-md.md`). Stewarded under the Linux Foundation's Agentic AI Foundation (AAIF), `AGENTS.md` is adopted across >60,000 open-source repositories as a vendor-neutral standard alongside tool-specific `CLAUDE.md` and `GEMINI.md` (`raw/research/2026-11-29-agents-md.md`).

## Harness Loading Hierarchies & Byte Budgets

| Tool / Format | Discovery & Precedence Order | Size / Budget Mechanics | Interop & Modularity |
| :--- | :--- | :--- | :--- |
| **OpenAI Codex** (`AGENTS.md`) | Global `~/.codex/AGENTS.override.md` (or `AGENTS.md`) $\to$ Git root down to CWD: `AGENTS.override.md` > `AGENTS.md` > `project_doc_fallback_filenames` (max 1 file/dir; later files override earlier ones) | Stops concatenating at `project_doc_max_bytes` (**32 KiB** default); silent truncation if exceeded | `CODEX_HOME` profile env var; `## Code Review Rules` with safe paths (`raw/research/2026-11-29-custom-instructions-with-agents-md.md`) |
| **Claude Code** (`CLAUDE.md`) | User global, repo root (`./CLAUDE.md` or `./.claude/CLAUDE.md`), parent/subdirectories, plus `CLAUDE.local.md` | Wrapped in `<system-reminder>IMPORTANT: this context may or may not be relevant...</system-reminder>`; **~50** system-prompt instructions already consume ~1/3 of the **~150–200** reliable-following budget | Target **< 300 lines** (HumanLayer uses **< 60 lines**); `/init` starter, `/clear` between tasks, `Stop` hooks (`raw/research/2025-11-25-writing-a-good-claude-md.md`, `raw/research/2025-11-25-using-claude-md-files-customizing-claude-code-for-your-codebase.md`) |
| **Gemini CLI** (`GEMINI.md`) | (1) Global `~/.gemini/GEMINI.md` $\to$ (2) Workspace & parent dirs $\to$ (3) **Just-in-time (JIT)** scan of accessed directories & ancestors up to trusted root | Concatenated into model memory on every prompt; inspect via `/memory show` and `/memory reload` | `@file.md` relative/absolute imports; `settings.json` `context.fileName: ["GEMINI.md", "AGENTS.md"]` (`raw/research/2026-06-18-provide-context-with-gemini-md-files.md`) |

## Core Design Principles

1. **Curate Manually—Never Ship Unedited `/init` Output**: Auto-generated context files routinely fail benchmarks (see *Tensions & Trade-offs* below) because they repeat discoverable directory trees and generic prose (`raw/research/2026-01-31-evaluating-agents-md-are-repository-level-context-files-helpful-for-coding-agent.md`, `raw/research/2025-11-25-writing-a-good-claude-md.md`).
2. **Optimize for Universal Applicability (WHAT / WHY / HOW)**: Include only facts relevant to nearly every task—stack choices, monorepo package roles, non-obvious CLI tools (e.g., `uv` vs. `pip`, `bun` vs. `node`), and exact test/typecheck commands (`raw/research/2025-11-25-writing-a-good-claude-md.md`, `raw/research/2025-11-25-using-claude-md-files-customizing-claude-code-for-your-codebase.md`). Non-universal instructions trigger Claude's `<system-reminder>` relevance filter and degrade instruction-following *uniformly* across all rules (`raw/research/2025-11-25-writing-a-good-claude-md.md`).
3. **Progressive Disclosure via Pointers, Not Copies**: Keep task-specific docs (database schemas, deployment runbooks, testing patterns) in modular files (e.g., `agent_docs/` or `@file.md` imports) and list brief pointers in the root file. Prefer `file:line` references over pasted code snippets, which rot quickly (`raw/research/2025-11-25-writing-a-good-claude-md.md`, `raw/research/2026-06-18-provide-context-with-gemini-md-files.md`).
4. **Never Send an LLM to Do a Linter's Job**: Omit code-formatting and style rules from context files; enforce them deterministically via linters/formatters (e.g., `ruff`, `biome`) wired into `Stop` hooks or CI (`raw/research/2025-11-25-writing-a-good-claude-md.md`).
5. **Compress Out-of-Training-Data Knowledge into Indexes**: For framework APIs absent from model training data (e.g., Next.js 16 `'use cache'`, `connection()`), embed a compressed pipe-delimited docs index (**8 KB**, down **80%** from 40 KB) paired with `"IMPORTANT: Prefer retrieval-led reasoning over pre-training-led reasoning"` so the agent reads version-matched local docs without relying on brittle skill-triggering (`raw/research/2026-01-27-agents-md-outperforms-skills-in-our-agent-evals.md`).
6. **Make Every Rule Verifiable and Review the File Like Code**: State a concrete command, path, ownership boundary, or decision rule; omit generic advice already evident from the repository. Measure whether the rule changes outcomes on representative tasks, and remove rules that add exploration without improving results. When maintaining `AGENTS.md`, `CLAUDE.md`, and `GEMINI.md` together, derive them from one reviewed source or compare them regularly: a 2026 corpus study found **16.1%** of 386 paired sections gave divergent guidance, while **40.4%** of files had only one recorded modification event (`raw/research/2026-01-31-toward-an-evidence-based-template-for-agent-instruction-files-an-empirical-study.md`).

## Tensions & Trade-offs

- **Efficiency Gains vs. Cost & Exploration Overhead (Jan 2026)**:
  - *ICSE JAWs (`raw/research/2026-01-23-on-the-impact-of-agents-md-files-on-the-efficiency-of-ai-coding-agents.md`, 2026-01-23)* evaluated `gpt-5.2-codex` across 10 repositories / 124 small merged PRs ($\le$ 100 LoC, $\le$ 5 files) with curated root `AGENTS.md` files: median wall-clock runtime dropped **28.64%** (`98.57 s` $\to$ `70.34 s`) and median output tokens dropped **16.58%** (`2,925` $\to$ `2,440`; mean **-20.08%**, $p < 0.05$).
  - *ETH Zurich (`raw/research/2026-01-31-evaluating-agents-md-are-repository-level-context-files-helpful-for-coding-agent.md`, 2026-01-31)* evaluated 4 agents (Claude Code/Sonnet-4.5, Codex/GPT-5.2, GPT-5.1 mini, Qwen3-30B-coder) on SWE-bench Lite (300 tasks) and `AGENTbench` (138 tasks across 12 repos): **LLM-generated** context files *reduced* pass rates by **0.5%–2%** (5/8 settings) while raising inference cost **20%–23%** and reasoning tokens **10%–22%**; **developer-written** files improved pass rates marginally (**+4%** on average, except Claude Code) while still adding **+3.34 steps** and up to **+19% cost**. Codebase overviews failed to speed up target-file discovery and only helped (+2.7%) when all other `.md`/docs were deleted.
  - *Synthesis*: Curated, minimal operational rules save turns on scoped changes, whereas verbose `/init` overviews and redundant prose trigger unnecessary exploration and testing loops.
- **Passive `AGENTS.md` Index vs. On-Demand `SKILL.md` Retrieval (2026-01-27)**:
  - On Next.js 16 API evals, Vercel found an **8 KB** compressed `AGENTS.md` docs index achieved a **100%** pass rate across Build/Lint/Test, whereas on-demand `SKILL.md` retrieval produced **0% gain** over baseline (**53%**) because agents failed to invoke the skill in **56%** of cases (and reached only **79%** even with explicit trigger instructions, with high sensitivity to prompt wording). Use `AGENTS.md` for horizontal, always-needed repo/framework grounding, and reserve `SKILL.md` for explicit, user-triggered vertical workflows (`raw/research/2026-01-27-agents-md-outperforms-skills-in-our-agent-evals.md`).
- **Mixed Correctness Results; Scope and Agent Matter (2026)**:
  - The earlier ETH Zurich / LogicStar study on SWE-bench Lite and 138 `AGENTbench` tasks found generated files had no significant accuracy effect and raised costs **20–23%**; developer-written files averaged a non-significant **+2.4%** accuracy change while still raising cost (`raw/research/2026-01-31-evaluating-agents-md-are-repository-level-context-files-helpful-for-coding-agent.md`). The ICSE JAWs paired study found curated files cut median runtime **28.64%** and output tokens **16.58%** on 124 small PR tasks in 10 repos (`raw/research/2026-01-23-on-the-impact-of-agents-md-files-on-the-efficiency-of-ai-coding-agents.md`).
  - A later ACL REALM 2026 workshop ablation tested Claude Code and Codex on **17 tasks / 3 repositories / 288 runs** and found no measurable correctness shift from context strategy (equivalence bounds of **10–15 percentage points**); failure analysis attributed misses to implementation skill rather than missing repository knowledge, and real `AGENTS.md` did not turn near-misses into passes (`raw/research/2026-10-29-do-context-files-help-coding-agents-a-two-agent-ablation-study-on-real-repositor.md`). This small task set does not establish that instructions never help; it supports treating instruction files as a low-cost way to prevent known, recurring mistakes and using repository-specific paired evals to prove any claimed benefit.
  - **Synthesis**: the results are not a universal “always add” or “never add” verdict. Keep instructions minimal, specific, and tied to known failure modes or non-obvious repo facts; assess both correctness and cost on the tasks your team actually delegates.
- **Structural Coverage vs. Correctness and Intent (2026-11)**:
  - A preprint analyzing **3,387 files from 1,000 repositories** reports **16.1%** divergent matched sections across formats and **40.4%** with one recorded edit. Its proposed 16-category template raised structural coverage in an exploratory generation experiment, but a manual sample found only **19.4%** of generated category instances fully preserved reference intent (61.2% partial, 19.4% missing) (`raw/research/2026-01-31-toward-an-evidence-based-template-for-agent-instruction-files-an-empirical-study.md`). Treat templates as an audit checklist, not instructions to fill every heading or a proxy for correctness.

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [Agentic Coding Workflows and Large-Scale Migrations](../playbooks/agentic-coding-and-migrations.md)
- [Token Reduction vs. Billed Cost in Coding Agents](../concepts/token-reduction-vs-billed-cost.md)
- [Skill Eval Harnesses and Regression Testing](../playbooks/skill-eval-harnesses-and-regression-testing.md)
- [Design-System Contracts (`DESIGN.md`) and Figma MCP Grounding](../concepts/design-md-and-figma-mcp-grounding.md)
