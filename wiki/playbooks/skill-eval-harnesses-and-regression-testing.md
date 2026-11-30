---
topic: Skill Eval Harnesses and Regression Testing
confidence: high
last_verified: 2026-11-30
sources:
  - raw/research/2026-03-03-improving-skill-creator-test-measure-and-refine-agent-skills.md
  - raw/research/2026-01-22-testing-agent-skills-systematically-with-evals.md
  - raw/research/2026-03-16-evaluating-skill-output-quality.md
  - raw/research/2026-02-13-three-context-eval-methodologies-at-tessl-skill-review-task-and-repo-evals.md
  - raw/research/2019-01-02-skillsbench-benchmarking-how-well-agent-skills-work-across-diverse-tasks.md
---

# Skill Eval Harnesses and Regression Testing

`SKILL.md` bundles behave like production software dependencies: model updates, harness changes, or phrasing edits silently break triggering, skip required steps, or inflate token budgets (`raw/research/2026-03-03-improving-skill-creator-test-measure-and-refine-agent-skills.md`, `raw/research/2026-01-22-testing-agent-skills-systematically-with-evals.md`). Systematic skill evaluation replaces "vibe checks" with paired, isolated regression suites.

## Skill Taxonomy & Eval Purpose

- **Capability uplift skills**: Teach workflows the base model cannot perform consistently (e.g., non-fillable PDF coordinate placement). Evals detect both regressions *and* obsolescence—when the base model passes without the skill loaded, the skill can be retired (`raw/research/2026-03-03-improving-skill-creator-test-measure-and-refine-agent-skills.md`).
- **Encoded preference skills**: Sequence steps a model already knows according to team conventions or compliance rules (e.g., NDA review). These are durable; evals verify workflow fidelity (`raw/research/2026-03-03-improving-skill-creator-test-measure-and-refine-agent-skills.md`).

## Three-Tier Evaluation Architecture

1. **Static Skill Review (Linting)**: Validates YAML frontmatter schema, section structure, actionability, and description trigger clarity before any agent run (`raw/research/2026-02-13-three-context-eval-methodologies-at-tessl-skill-review-task-and-repo-evals.md`).
2. **Task Evals (Isolated Scenarios)**: Runs clean-context agents (subagents or containers) on `evals/evals.json` (prompt, optional input files, expected output, assertions) in paired configurations: `with_skill/` vs. `without_skill/` (or `old_skill/` snapshot before editing) (`raw/research/2026-03-16-evaluating-skill-output-quality.md`, `raw/research/2026-02-13-three-context-eval-methodologies-at-tessl-skill-review-task-and-repo-evals.md`).
3. **Repo Evals (Commit-Grounded)**: Checks out pre-commit repository state, translates a historical diff into a change request, and scores whether the skill improves correctness, limits churn, and enforces **abstraction adherence** (using existing helpers instead of reimplementing them) (`raw/research/2026-02-13-three-context-eval-methodologies-at-tessl-skill-review-task-and-repo-evals.md`).

## Harness Mechanics & Grading Pipeline

### 1. Triggering & Negative Controls
- Maintain a small prompt set (**10–20 prompts** in CSV/JSON per skill) covering four slices: explicit invocation (`$skill`), implicit invocation (matching the scenario without naming the skill), noisy contextual prompts, and **negative controls** (`should_trigger=false`) on adjacent tasks to catch false-positive misfires (`raw/research/2026-01-22-testing-agent-skills-systematically-with-evals.md`).
- Description tuning against sample prompts improved trigger accuracy on **5 of 6** Anthropic public document-creation skills (`raw/research/2026-03-03-improving-skill-creator-test-measure-and-refine-agent-skills.md`).

### 2. Deterministic Trace Checks + Structured Rubrics
- **Trace capture**: Execute headlessly with structured event streams (e.g., `codex exec --json --sandbox workspace-write` writing JSONL `item.completed` / `command_execution` / `turn.completed` events) and store `timing.json` (`tokens`, `duration`) per run (`raw/research/2026-01-22-testing-agent-skills-systematically-with-evals.md`, `raw/research/2026-03-16-evaluating-skill-output-quality.md`).
- **Fast deterministic graders**: Assert file existence, valid JSON/build pass, `git status --porcelain` cleanliness, command execution order, command-thrashing counts, and token budgets before invoking any judge (`raw/research/2026-01-22-testing-agent-skills-systematically-with-evals.md`).
- **Structured rubric judges**: Run a separate read-only inspection pass constrained by `--output-schema` (e.g., `{overall_pass, score, checks: [{id, pass, notes}]}`) or blind A/B **comparator agents** that grade two outputs without knowing which used the new skill (`raw/research/2026-01-22-testing-agent-skills-systematically-with-evals.md`, `raw/research/2026-03-03-improving-skill-creator-test-measure-and-refine-agent-skills.md`).

### 3. Assertion Hygiene & Iteration Signals
- Prune assertions that **always pass** in both `with_skill` and `without_skill` runs (they inflate pass rates without measuring skill lift) and fix assertions that always fail (`raw/research/2026-03-16-evaluating-skill-output-quality.md`).
- Feed three signals—failed assertions, human `feedback.json`, and execution transcripts—to propose generalized edits; explain *why* rules exist rather than adding rigid `ALWAYS/NEVER` directives, and bundle repeated helper code into `scripts/` (`raw/research/2026-03-16-evaluating-skill-output-quality.md`).

## Quantitative Benchmarks (`SkillsBench`)

Across **84 containerized tasks** (11 domains, 7 model-harness configurations, **7,308 trajectories**, 5 trials/task, temperature 0) (`raw/research/2019-01-02-skillsbench-benchmarking-how-well-agent-skills-work-across-diverse-tasks.md`):
- **Overall lift**: Curated skills raised mean pass rate by **+16.2 pp** (24.3% $\rightarrow$ 40.6%; normalized gain $g = (\text{pass}_{\text{skill}} - \text{pass}_{\text{vanilla}}) / (1 - \text{pass}_{\text{vanilla}}) = 21.5\%$).
- **Domain variance**: Largest gains in procedural domains underrepresented in pretraining (**Healthcare +51.9 pp**, **Manufacturing +41.9 pp**, **Cybersecurity +23.2 pp**); smallest in **Software Engineering (+4.5 pp)** and **Mathematics (+6.0 pp)**. **16 of 84 tasks** showed negative deltas (e.g., `taxonomy-tree-merge` **-39.3 pp**).
- **Self-generated skills fail**: Prompting agents to author their own procedural skills before solving yielded **-1.3 pp** on average (Codex + GPT-5.2 **-5.6 pp**; Claude Code + Opus 4.6 **+1.4 pp**).
- **Module & length sweet spots**: **2–3 skills** per task maximized lift (**+18.6 pp** vs. +17.8 pp for 1 skill), whereas **4+ skills dropped to +5.9 pp**. *Detailed* (**+18.8 pp**) and *Compact* (**+17.1 pp**) skills outperformed *Standard* (+10.1 pp), while *Comprehensive* skills **hurt performance (-2.9 pp)**.
- **Model scale substitution**: Claude Haiku 4.5 + Skills (**27.7%**) outperformed Claude Opus 4.5 *without* Skills (**22.0%**).

## Tensions & Trade-offs

- **Harness utilization variance (2026-02)**: Identical skills perform differently across harnesses. On `SkillsBench`, Claude Code achieved the highest utilization lift (+13.9 pp to +23.3 pp), Gemini CLI + Gemini 3 Flash achieved the highest absolute pass rate (48.7%), and Codex CLI frequently acknowledged skills in reasoning yet ignored them to implement solutions independently (`raw/research/2019-01-02-skillsbench-benchmarking-how-well-agent-skills-work-across-diverse-tasks.md`).
- **Single-run variance vs. CI cost (2026-02–2026-03)**: Tessl's practical workflow runs each task scenario once per condition across many scenarios to amortize LLM variance (`raw/research/2026-02-13-three-context-eval-methodologies-at-tessl-skill-review-task-and-repo-evals.md`), whereas `SkillsBench` and `agentskills.io` note that single runs hide flakiness (`stddev`) and require multi-trial averaging (e.g., 5 trials) for reliable deltas (`raw/research/2026-03-16-evaluating-skill-output-quality.md`, `raw/research/2019-01-02-skillsbench-benchmarking-how-well-agent-skills-work-across-diverse-tasks.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [Skill Packaging, Versioning, and Lockfile Integrity](../concepts/skill-packaging-versioning-and-lockfiles.md)
- [Designing Repository Context Files (`AGENTS.md`, `CLAUDE.md`, and `GEMINI.md`)](../playbooks/repository-context-files-agents-md.md)
- [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md)
