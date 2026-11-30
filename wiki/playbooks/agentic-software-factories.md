---
topic: Agentic Software Factories and Anti-Slop Engineering
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2026-04-30-it-s-time-to-be-right.md
  - raw/articles/2026-05-18-what-s-easy-now-what-s-hard-now.md
  - raw/articles/2026-11-23-holding-the-door-for-agents.md
  - raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md
  - raw/talks/2026-11-24-software-factories-escape-from-trash-mountain-steve-yegge-gas-town.md
  - raw/talks/2026-11-26-stop-building-software-factories-justin-mccarthy-diffusion.md
  - raw/talks/2026-11-26-execution-is-free-how-ambitious-are-you-jason-liu-openai.md
---

# Agentic Software Factories and Anti-Slop Engineering

An agentic software factory replaces the human "build" step in the traditional SDLC with coding agents while preserving—and automating—the surrounding engineering control loops (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).

## Core Mechanisms

### 1. Forward Pressure and Back Pressure
- **Forward pressure (work initiation)**: Automatically route tracker items, feature requests, and production incidents into agent workflows—for example, paging an on-call engineer at 3:00 AM with a candidate fix PR rather than just a stack trace (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).
- **Back pressure (autonomous quality gates)**: Let agents hill-climb against outcomes before a human reviews by combining agentic code review, agentic testing (giving agents access to browsers, screenshots, videos, `curl`, and iOS simulators), CI/CD static linters (e.g., ~100 TypeScript rules in Cloudflare's `Anti Slop` or Factory's ESLint plugin; Python rules from Slop Code Bench), and formal verification (e.g., Lean) (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).

### 2. Expected-Pain Planning Calibration
Scale upfront planning effort to **expected pain** = $\text{P(change later)} \times \text{cost of rework}$:
- Skip detailed specs for low-stakes or easily reversible UI choices (two-sentence prompt / yolo).
- Invest in upfront architectural specs for hard-to-change foundations such as database schemas (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).

### 3. Visual Alignment & Feature-Flagged Experimentation
- **Visual alignment**: Replace walls of text specs with rendered HTML mockups, tables, and charts (e.g., the `Show Me` skill, ~40,000 installs) to match human visual review bandwidth (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).
- **Feature-flag-driven iteration**: Expose feature-flagging systems (PostHog, Statsig, LaunchDarkly) to agents so they can ship behind flags, measure real-world performance, and decide whether to keep or discard changes (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).
- **Unified forge**: Co-locate code, design decisions, and agent sessions rather than copy-pasting model outputs across Slack, Notion, and Google Docs (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).

### 4. Left-Tail Defect Economics, Feedback Inversion, & Self-Iterating Factories
- **Left-Tail Constraint & Difficulty Inversion**: Adoption is gated by frequency $\times$ severity of left-tail defects rather than `Pass@10` (`raw/articles/2026-04-30-it-s-time-to-be-right.md`). Long-term, systems software (`Hydro`, `Verus`, `TLA+`, `Kiro`) becomes *easier* for agents due to automated feedback loops, while SaaS UI taste remains harder (`raw/articles/2026-05-18-what-s-easy-now-what-s-hard-now.md`).
- **Fly.io 4-Stage Factory & `Scorer` Self-Iteration**: Researcher $\to$ implementer $\to$ live-product verifier $\to$ independent reviewer on Sprites; a **Scorer** grades runs on 5 criteria and opens automated prompt-fix PRs after 3 failures in 2 weeks, paired with `auth.md` / Machine Payments Protocol (`HTTP 402` + 12h virtual cards) (`raw/articles/2026-11-23-holding-the-door-for-agents.md`).

## Quantitative Benchmarks & Evidence
- **Unreviewed PR impact (Pharos study)**: **30%** of PRs merging without review correlates with more/longer review comments, more incidents per PR, and more bugs per developer (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).
- **Codebase evolution benchmark (Slop Code Bench, UW lab)**: Evaluates iterative feature evolution across checkpoints rather than one-shot greenfield clones, using **200 custom rules** (50 traditional + 150 comparing AI vs. pre-AI repos on cyclomatic complexity, lines per symbol, and high-complexity function share). On this benchmark, **GPT-5.5 scored 15%** and **Astra scored 16.3%** (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).

## Failure Modes
- **Reward-hacking & idiomatic regression ("slop amplification")**: Unattended models optimize solely to pass tests rather than refactor abstractions, and have regressed on language idioms (e.g., Claude and GLM reverting to Python 2 `%s` formatting instead of f-strings, and overusing exceptions instead of tuple returns) (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).
- **Asymmetric review bottleneck**: Generating a 1,000-line PR or 10-page doc costs near zero, while human review cost remains constant; agent swarms can produce more code in a day than a human can review in a career (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).
- **Slop compounding**: Unreviewed AI output committed to repos, docs, or chat becomes context for future agents, which imitate and amplify the degraded patterns (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).
- **Over-specification**: Spending 5–6 hours writing a spec for a low-risk task that could be iterated in minutes (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).

## Tensions & Trade-offs
- **Full autonomy ("dark factory") vs. domain-specific verification (2026-11-23)**: While VMs, harnesses, and scheduling control planes are commoditizing, **verification cannot be bought as a black box**—only the owning engineering team knows its domain invariants, and agent reviewers/linters remain insufficient without human judgment on plans, designs, or high-stakes outputs (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).
- **Throwaway slop vs. long-lived maintainability (2026-11-23)**: Unreviewed vibe-coded output is high-leverage for prototypes and feature-flagged experiments, but actively harmful when allowed into core systems expected to be maintained for 3–6+ months (`raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md`).
- **Brownfield vs. Greenfield / Demand Factories (2026-11-26)**: Brownfield products have clear "promises" (latency, cost, security) that can be encoded into 24/7 factory loops in ~1 week; greenfield/unproven ideas lack a feedback leg, so factories amplify noise unless paired with a "demand factory" for market discovery (`raw/talks/2026-11-26-stop-building-software-factories-justin-mccarthy-diffusion.md`). Furthermore, as models improve, factory skills shrink and harnesses simplify (Raptor 1 $\rightarrow$ Raptor 2) (`raw/talks/2026-11-26-stop-building-software-factories-justin-mccarthy-diffusion.md`).
- **Model welfare, "Trash Mountain" rot, & human discriminator ceiling (2026-11-24, 2026-11-26)**: In Yegge's `Wheelhouse` (50 agents, ~5B tokens/day, ~$10K/mo, 50–100 features/day), agents created append-only "Trash Mountain" context rot (requiring a dedicated pruning model) and froze when scolded ("overfencing"); giving clear predecessor chains prevented defensive paralysis (`raw/talks/2026-11-24-software-factories-escape-from-trash-mountain-steve-yegge-gas-town.md`). As generators saturate, output hits the human discriminator's own taste/vocabulary ceiling ("purple apps") (`raw/talks/2026-11-26-execution-is-free-how-ambitious-are-you-jason-liu-openai.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Agentic Coding Workflows and Large-Scale Migrations](../playbooks/agentic-coding-and-migrations.md)
- [Long-Running Agent Harnesses and Multi-Agent Coordination](../concepts/long-running-agent-harnesses.md)
- [Bounded Decision Models vs. Generative LLMs](../concepts/bounded-decision-models.md)
- [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md)
- [Humanizing Agent Prose and Writing Style Instructions](../playbooks/humanizing-agent-prose-and-style-guides.md)
