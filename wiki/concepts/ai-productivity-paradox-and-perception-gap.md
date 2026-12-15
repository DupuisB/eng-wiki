---
topic: AI Productivity Paradox and Perception Gap
confidence: high
last_verified: 2026-12-15
sources:
  - raw/research/2025-07-10-measuring-the-impact-of-early-2025-ai-on-experienced-open-source-developer-produ.md
  - raw/research/2026-01-29-how-ai-assistance-impacts-the-formation-of-coding-skills.md
  - raw/research/2026-01-01-coding-on-copilot-2023-data-suggests-downward-pressure-on-code-quality.md
  - raw/research/2026-12-07-can-coding-agents-accelerate-social-science.md
---

# AI Productivity Paradox and Perception Gap

Controlled randomized trials in realistic software settings consistently refute headline self-reported AI speedups: experienced maintainers on mature repositories slowed down by **19%** while *believing* they were **20% faster**, and engineers learning a new library achieved **no significant speedup** while losing **17 percentage points** of mastery (`raw/research/2025-07-10-measuring-the-impact-of-early-2025-ai-on-experienced-open-source-developer-produ.md`, `raw/research/2026-01-29-how-ai-assistance-impacts-the-formation-of-coding-skills.md`).

## Core Mechanisms

### 1. The Perception-Reality Gap (`METR` RCT)
- **Within-developer RCT ($N=16$, 246 real issues)**: Experienced open-source maintainers working on their own mature repositories (averaging **22K+ stars** and **1M+ LOC**) using Cursor Pro + Claude 3.5/3.7 Sonnet took **19% longer** when AI tools were allowed (`raw/research/2025-07-10-measuring-the-impact-of-early-2025-ai-on-experienced-open-source-developer-produ.md`).
- **Inverted self-assessment**: Before the study, developers forecasted a **+24%** speedup; even *after* experiencing the **19% slowdown**, they still estimated AI had sped them up by **+20%** (`raw/research/2025-07-10-measuring-the-impact-of-early-2025-ai-on-experienced-open-source-developer-produ.md`).
- **Drivers of slowdown**: Prompting/review overhead, low token/trajectory sampling in standard IDE usage, $>50$-hour tool learning curves, and high-standard codebases with implicit requirements (docs, test coverage, linting) that models miss (`raw/research/2025-07-10-measuring-the-impact-of-early-2025-ai-on-experienced-open-source-developer-produ.md`).

### 2. Prompt-Composition Overhead & Familiarity Split
- **Prompting tax**: In Anthropic's $N=52$ RCT (`Trio`), AI-assisted participants finished only ~2 minutes faster (not statistically significant) because several spent up to **11 minutes (30% of allotted time)** composing up to **15 queries** (`raw/research/2026-01-29-how-ai-assistance-impacts-the-formation-of-coding-skills.md`).
- **Skill-familiarity regime**: Anthropic's observational `Claude.ai` study saw up to **80% speedup** when users *already possessed* the underlying skills, whereas the `Trio` RCT showed that when *acquiring a new skill*, AI yielded no significant speedup and a **-17 pp** quiz drop (`raw/research/2026-01-29-how-ai-assistance-impacts-the-formation-of-coding-skills.md`).

### 3. Typing Velocity vs. Churn-Adjusted Output
- **Line-generation illusion**: Headline claims of **55% faster** coding mask rising short-term churn (lines reverted/updated $<2$ weeks projected to **2× in 2024** across 153M changed LOC) and declining reuse (`raw/research/2026-01-01-coding-on-copilot-2023-data-suggests-downward-pressure-on-code-quality.md`).

### 4. Non-Coding Bottlenecks in Knowledge Work (`Social Science RCT`)
- **6-month randomized trial ($N=960$ randomized: 400 treated with 2 months free Claude Code/Max, 560 control; +248 early adopters)**: Treated researchers used AI more for data cleaning (**34% vs. 25%**), analysis (**42% vs. 35%**), and robustness checks (**39% vs. 28%**), paid for Claude Max afterward at **31% vs. 14%**, and started **14% more** empirical projects—yet showed **no increase in submitted/posted papers or LLM-graded paper quality** after 6 months (`raw/research/2026-12-07-can-coding-agents-accelerate-social-science.md`).
- **Why output didn't budge**: The CLI harness narrowed usage to coding/cleaning rather than broader workflow redesign (unlike early adopters), leaving the binding constraints—**data availability and writing**—untouched (`raw/research/2026-12-07-can-coding-agents-accelerate-social-science.md`).

## Tensions & Trade-offs
- **Scope Boundary of Slowdown (2025-07-10)**: METR's 19% slowdown applies to early-2025 IDE workflows on deeply familiar 1M+ LOC repositories; it does not claim slowdowns for unfamiliar codebases, boilerplate tasks, or high-sampling autonomous harnesses, and notes late-2025/2026 tools may shift the curve (`raw/research/2025-07-10-measuring-the-impact-of-early-2025-ai-on-experienced-open-source-developer-produ.md`).

## Related Pages
- [Epistemic and Comprehension Debt](../concepts/epistemic-and-comprehension-debt.md)
- [Metacognitive Friction and Deliberate Practice with Coding Agents](../playbooks/metacognitive-friction-and-deliberate-practice.md)
- [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md)
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
