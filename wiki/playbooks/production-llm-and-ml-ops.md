---
topic: Production LLM Ops, Weak Supervision, and Serving Postmortems
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-09-23-how-we-optimized-llm-use-for-cost-quality-and-safety-to-facilitate-writing-postm.md
  - raw/articles/2025-06-03-detecting-faulty-deployments-our-journey-from-unlabeled-data-to-supervised-learn.md
  - raw/articles/2025-09-17-a-postmortem-of-three-recent-issues.md
---

# Production LLM Ops, Weak Supervision, and Serving Postmortems

## Core Mechanisms

### 1. Parallel Sectioning & Secret Scrubbing (`Bits AI` Postmortems)
- Scrub suspected secrets with placeholders before LLM calls and rehydrate afterward; split postmortem generation into parallel per-section calls routed by complexity (GPT-3.5 Turbo vs. GPT-4, **50×** cost/speed spread), followed by a deduplication pass—cutting latency from **>12 min to <1 min** (`raw/articles/2024-09-23-how-we-optimized-llm-use-for-cost-quality-and-safety-to-facilitate-writing-postm.md`).
- Replaced ROUGE/BLEU (poor correlation with factual accuracy) with 5-axis human surveys (Accuracy, Conciseness, Coherence, Coverage, Objectivity) and clickable Slack citations (`raw/articles/2024-09-23-how-we-optimized-llm-use-for-cost-quality-and-safety-to-facilitate-writing-postm.md`).

### 2. Weak Supervision for Unlabeled Observability ML
- Deployments cause **~70%** of incidents, but lack ground-truth labels. Combining unsupervised statistical rules (60m/180m) + external APM signals (rollbacks, short-lived versions) via maximum-likelihood weak supervision and training sequential Random Forests at **10 min / 20 min / 60 min** improved label precision **+11%** and recall **+31%** (on disagreements) and cut median detection time by **45%** (`raw/articles/2025-06-03-detecting-faulty-deployments-our-journey-from-unlabeled-data-to-supervised-learn.md`).

### 3. LLM Serving Postmortem Patterns (Anthropic Aug–Sep 2025)
- **Context-window misrouting**: Short-context Sonnet 4 requests routed to 1M-context servers (spiking to **16%** worst hour, hitting **~30%** of Claude Code users via sticky routing).
- **TPU output corruption & XLA `approx_max_k`**: TPU runtime misconfig boosted rare tokens (Thai/Chinese in English); `bf16`/`fp32` auto-promotion + XLA `approx_max_k` dropped top tokens at `temp=0` until replaced with **exact top-k** in explicit `fp32` (`raw/articles/2025-09-17-a-postmortem-of-three-recent-issues.md`).

## Tensions & Trade-offs
- **Privacy vs. debugging speed (2025-09-17)**: Strict privacy controls barring prompt inspection delayed root-causing overlapping serving bugs (`raw/articles/2025-09-17-a-postmortem-of-three-recent-issues.md`).
- **Detection speed vs. recall (2025-06-03)**: 10m/20m models only catch obvious failures, trading early recall for 45% faster detection (`raw/articles/2025-06-03-detecting-faulty-deployments-our-journey-from-unlabeled-data-to-supervised-learn.md`).
