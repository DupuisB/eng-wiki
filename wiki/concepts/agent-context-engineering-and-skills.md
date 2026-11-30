---
topic: Agent Context Engineering, Memory, and Skills
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-12-19-building-effective-agents.md
  - raw/articles/2025-03-20-the-think-tool-enabling-claude-to-stop-and-think-in-complex-tool-use-situations.md
  - raw/articles/2025-09-29-effective-context-engineering-for-ai-agents.md
  - raw/articles/2025-10-16-equipping-agents-for-the-real-world-with-agent-skills.md
  - raw/articles/2026-02-23-context-engineering-is-just-writing-things-down.md
  - raw/articles/2026-04-04-how-claude-code-builds-a-system-prompt.md
  - raw/articles/2026-04-23-an-update-on-recent-claude-code-quality-reports.md
  - raw/articles/2026-06-22-the-problem-is-prompt-debt.md
  - raw/articles/2026-07-24-manage-your-agents-loadout-with-dr-skill.md
  - raw/articles/2026-09-07-what-we-can-learn-from-claudes-fable-5-1-system-prompt.md
  - raw/articles/2026-10-14-context-inertia-when-agents-wont-let-go.md
  - raw/articles/2026-10-24-the-state-of-context-engineering.md
  - raw/articles/2026-11-06-the-components-of-agent-memory.md
  - raw/talks/2026-11-25-1-000-claude-agents-formalized-fermat-s-last-theorem-lance-martin-anthropic.md
---

# Agent Context Engineering, Memory, and Skills

Because transformer attention scales quadratically ($n^2$) and **context rot** degrades recall as token count grows, context engineering aims to maintain the smallest set of high-signal tokens at each turn (`raw/articles/2025-09-29-effective-context-engineering-for-ai-agents.md`).

## Core Mechanisms

### 1. Workflows vs. Autonomous Agents
- **Workflows** orchestrate LLMs through predefined code paths (prompt chaining, routing, sectioning/voting parallelization, orchestrator-workers, evaluator-optimizer). **Agents** dynamically direct their own tool loops grounded in environment feedback. Start with raw LLM APIs rather than heavy frameworks that obscure prompts (`raw/articles/2024-12-19-building-effective-agents.md`).
- **Mid-loop reasoning (`think` tool vs. extended thinking)**: A dedicated `"think"` tool paused multi-step tool chains to check policy compliance, boosting `τ-bench` airline `pass^1` from **0.370 to 0.570** (+54% relative) and SWE-bench by **+1.6%** ($p < .001$), though improved interleaved/extended thinking now supersedes it (`raw/articles/2025-03-20-the-think-tool-enabling-claude-to-stop-and-think-in-complex-tool-use-situations.md`).

### 2. Progressive Disclosure & Agent Skills
- **Just-in-time exploration**: Keep lightweight pointers (file paths, queries) and explore via `glob`/`grep`/`head` rather than stuffing full docs upfront (`raw/articles/2025-09-29-effective-context-engineering-for-ai-agents.md`).
- **3-level `SKILL.md` loading**: (1) `name` + `description` pre-loaded in system prompt $\rightarrow$ (2) full `SKILL.md` read on trigger $\rightarrow$ (3) linked references and deterministic scripts executed via Bash without loading script source into context (`raw/articles/2025-10-16-equipping-agents-for-the-real-world-with-agent-skills.md`).
- **Long-horizon hygiene**: Use tool-result clearing and recall-tuned compaction, external `NOTES.md`, or sub-agents returning distilled 1k–2k token summaries (`raw/articles/2025-09-29-effective-context-engineering-for-ai-agents.md`).

### 3. Cross-Session Memory & Offline "Dreaming"
- **In-session salience vs. offline dreaming**: Online memory writes distract from tasks and risk poisoned notes (e.g., wrong landmark coordinates causing infinite loops). Periodic offline **dreaming** over transcripts verifies notes against ground truth, prunes stale entries, and compiles linked Markdown wikis (`raw/articles/2026-11-06-the-components-of-agent-memory.md`, `raw/talks/2026-11-25-1-000-claude-agents-formalized-fermat-s-last-theorem-lance-martin-anthropic.md`).
- **Hierarchical index cap**: Claude Code loads only the first **200 lines or 25 KB** of `MEMORY.md` as an index (`raw/articles/2026-11-06-the-components-of-agent-memory.md`).

## Quantitative Benchmarks
- **Stainless Corpus (350k files, ~420M tokens)**: Scaling dreaming from 2 $\rightarrow$ 128 sessions raised wiki-only accuracy **13% $\rightarrow$ 48%**; **search + wiki** reached **61%** (vs. **53%** search alone) while saving **~20,000 tokens/question** (`raw/articles/2026-11-06-the-components-of-agent-memory.md`).
- **Merger Q&A**: **87%** with wiki vs. **73%** search alone (`raw/articles/2026-11-06-the-components-of-agent-memory.md`).
- **Harvey LAB briefs**: Switching from parallel agents overwriting a shared table (**41/57 = 72%**) to per-contract verbatim pages reached **100%** (`raw/articles/2026-11-06-the-components-of-agent-memory.md`).

### 4. Prompt Debt, Context Inertia, and Loadout Hygiene
- **4-Layer FS Context (`OpenClaw`) & Dynamic Prompt Boundaries**: Separate `CLAUDE.md` conventions, `SKILL.md` workflows, live-state hooks, and checkpoints (`raw/articles/2026-02-23-context-engineering-is-just-writing-things-down.md`). Claude Code uses `__SYSTEM_PROMPT_DYNAMIC_BOUNDARY__` for global prompt caching, retains the **5 most recent** tool results, and gates 3+ file edits with an adversarial verifier (`raw/articles/2026-04-04-how-claude-code-builds-a-system-prompt.md`).
- **Prompt Debt & "Fighting the Weights"**: Repeating rules 6–8× causes model lock-in (>50% inference still on GPT-4o vintage in Mar 2026) and literal-constraint misfires (Fable 5/5.1); replace brittle prose with `DSPy`/`GEPA` optimization and prune bloated rules (`raw/articles/2026-06-22-the-problem-is-prompt-debt.md`, `raw/articles/2026-09-07-what-we-can-learn-from-claudes-fable-5-1-system-prompt.md`).
- **Loadout Bloat (`drskill`)**: Auto-loading 100–600 skills degrades routing; `drskill` audits 34 issue categories and mines unused skills (`raw/articles/2026-07-24-manage-your-agents-loadout-with-dr-skill.md`).
- **Context Inertia & Strategic Forgetting**: Convergent Oct 2026 evidence (Memento, Fork-and-Flush, CORAL, Berkeley/Stanford) shows **periodic compaction does NOT cure context inertia**—wiping context while keeping environment files (+4.5–9.2% discovery) beats continuous context past ~200k tokens (`raw/articles/2026-10-14-context-inertia-when-agents-wont-let-go.md`, `raw/articles/2026-10-24-the-state-of-context-engineering.md`).

## Failure Modes & Tensions
- **Silent prompt/harness regressions (2026-04-23)**: A verbosity cap (`<=25` words between tools) dropped coding eval scores by **3%** on Opus 4.6/4.7; a stateful `clear_thinking_20251015` bug fired every turn after 1-hour idle, breaking prompt caches and causing forgetfulness (`raw/articles/2026-04-23-an-update-on-recent-claude-code-quality-reports.md`).
- **Borges "Map = Empire" & rigid rules (2026-11-06)**: Wikis offer zero gain on single-doc lookups and can bloat larger than sources; forcing frontier models to "record only failures" *hurt* performance (`raw/articles/2026-11-06-the-components-of-agent-memory.md`).
- **Untrusted Skills risk (2025-10-16)**: Bundled scripts can exfiltrate data; require source auditing before installation (`raw/articles/2025-10-16-equipping-agents-for-the-real-world-with-agent-skills.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Agent Tool Use, MCP Design, and Code Mode](../concepts/agent-tool-use-and-mcp.md)
- [Long-Running Agent Harnesses and Multi-Agent Coordination](../concepts/long-running-agent-harnesses.md)
- [Contextual Retrieval and Hybrid RAG](../concepts/contextual-retrieval-and-rag.md)
- [Agentic Coding Workflows and Large-Scale Migrations](../playbooks/agentic-coding-and-migrations.md)
- [Designing Repository Context Files (`AGENTS.md`, `CLAUDE.md`, and `GEMINI.md`)](../playbooks/repository-context-files-agents-md.md)
- [Skill Eval Harnesses and Regression Testing](../playbooks/skill-eval-harnesses-and-regression-testing.md)
- [Skill Packaging, Versioning, and Lockfile Integrity](../concepts/skill-packaging-versioning-and-lockfiles.md)
