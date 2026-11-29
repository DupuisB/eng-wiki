---
topic: Agent Context Engineering, Memory, and Skills
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-12-19-building-effective-agents.md
  - raw/articles/2025-03-20-the-think-tool-enabling-claude-to-stop-and-think-in-complex-tool-use-situations.md
  - raw/articles/2025-09-29-effective-context-engineering-for-ai-agents.md
  - raw/articles/2025-10-16-equipping-agents-for-the-real-world-with-agent-skills.md
  - raw/articles/2026-04-23-an-update-on-recent-claude-code-quality-reports.md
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

## Failure Modes & Tensions
- **Silent prompt/harness regressions (2026-04-23)**: A verbosity cap (`<=25` words between tools) dropped coding eval scores by **3%** on Opus 4.6/4.7; a stateful `clear_thinking_20251015` bug fired every turn after 1-hour idle, breaking prompt caches and causing forgetfulness (`raw/articles/2026-04-23-an-update-on-recent-claude-code-quality-reports.md`).
- **Borges "Map = Empire" & rigid rules (2026-11-06)**: Wikis offer zero gain on single-doc lookups and can bloat larger than sources; forcing frontier models to "record only failures" *hurt* performance (`raw/articles/2026-11-06-the-components-of-agent-memory.md`).
- **Untrusted Skills risk (2025-10-16)**: Bundled scripts can exfiltrate data; require source auditing before installation (`raw/articles/2025-10-16-equipping-agents-for-the-real-world-with-agent-skills.md`).
