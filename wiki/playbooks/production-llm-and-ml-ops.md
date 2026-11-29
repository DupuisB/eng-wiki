---
topic: Production LLM Ops, Weak Supervision, and Serving Postmortems
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2019-03-06-datax-a-production-ml-system-for-sea-s-biggest-hospital-group.md
  - raw/articles/2020-06-15-what-i-do-before-a-data-science-project-to-ensure-success.md
  - raw/articles/2023-01-22-mechanisms-for-effective-machine-learning-projects.md
  - raw/articles/2023-08-13-how-to-match-llm-patterns-to-problems.md
  - raw/articles/2023-10-15-reflections-on-ai-engineer-summit-2023.md
  - raw/articles/2024-05-12-what-we-ve-learned-from-a-year-of-building-with-llms.md
  - raw/articles/2024-05-26-prompting-fundamentals-and-how-to-apply-them-effectively.md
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

### 4. Production ML Scoping, Prompting, & "No GPUs Before PMF"
- **Constraint-Budgeted Scoping & Pilot/Co-Pilot**: Modeling is ~20% of prod ML effort; Parkway Pantai's bill estimator cut MAE **55%** / RMSE **60%** via asymmetric overestimation bias and zero-UI-friction API swap (`raw/articles/2019-03-06-datax-a-production-ml-system-for-sea-s-biggest-hospital-group.md`). Reaching 99% accuracy costs 10–100× 90% (`raw/articles/2020-06-15-what-i-do-before-a-data-science-project-to-ensure-success.md`); pair a Pilot with a 10%-effort Co-pilot and multiply research timeboxes by **1.5–3×** (`raw/articles/2023-01-22-mechanisms-for-effective-machine-learning-projects.md`).
- **Prompting & Cost-Effective LLM Systems**: Split "God Object" prompts (`AlphaCodium`: **19% $\to$ 44%** `pass@5`), use XML tags + assistant prefill + `stop_sequences`, cache by deterministic IDs (not semantic similarity), use `VCR.py` for component evals, and obey **"No GPUs before PMF"** (`BloombergGPT`, 363B tokens, was outclassed by `gpt-3.5-turbo`/`gpt-4` within a year; a prod LLM support replacement caused **12× more losses** in a 2-week A/B test) (`raw/articles/2023-08-13-how-to-match-llm-patterns-to-problems.md`, `raw/articles/2023-10-15-reflections-on-ai-engineer-summit-2023.md`, `raw/articles/2024-05-12-what-we-ve-learned-from-a-year-of-building-with-llms.md`, `raw/articles/2024-05-26-prompting-fundamentals-and-how-to-apply-them-effectively.md`).

## Tensions & Trade-offs
- **Privacy vs. debugging speed (2025-09-17)**: Strict privacy controls barring prompt inspection delayed root-causing overlapping serving bugs (`raw/articles/2025-09-17-a-postmortem-of-three-recent-issues.md`).
- **Detection speed vs. recall (2025-06-03)**: 10m/20m models only catch obvious failures, trading early recall for 45% faster detection (`raw/articles/2025-06-03-detecting-faulty-deployments-our-journey-from-unlabeled-data-to-supervised-learn.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [Production ML Maintenance, Drift, and Rollback](../playbooks/ml-production-maintenance.md)
- [Local AI Inference, Model Economics, and Architectures](../concepts/local-ai-and-frontier-model-economics.md)
- [AI Trust Calibration and Defensive UX](../concepts/ai-trust-calibration-ux.md)
- [AI Product Evaluation and Error-Analysis Iteration](../playbooks/ai-product-eval-and-iteration.md)
