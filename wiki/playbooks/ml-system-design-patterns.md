---
topic: Applied ML System Design Patterns and Heuristics-First Baselines
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-09-04-mailbag-parsing-fields-from-pdfswhen-to-use-machine-learning.md
  - raw/articles/2021-08-01-bootstrapping-labels-via-supervision-human-in-the-loop.md
  - raw/articles/2021-09-19-the-first-rule-of-machine-learning-start-without-machine-learning.md
  - raw/articles/2023-02-26-content-moderation-fraud-detection-patterns-in-industry.md
  - raw/articles/2023-03-12-how-to-write-data-labeling-annotation-guidelines.md
  - raw/articles/2023-04-23-more-design-patterns-for-machine-learning-systems.md
---

# Applied ML System Design Patterns and Heuristics-First Baselines

Production ML teams consistently ship deterministic heuristics first, bootstrap labels via weak supervision and LLM/HITL cascades, and structure classifiers to isolate skew and failure (`raw/articles/2021-09-19-the-first-rule-of-machine-learning-start-without-machine-learning.md`, `raw/articles/2023-02-26-content-moderation-fraud-detection-patterns-in-industry.md`).

## Heuristics Before ML & Transition Criteria
- **99% Recall Rule**: When regex + deterministic recovery (Levenshtein + shared-character ratio for label typos; value/date cross-check + HITL for ID collisions) already hits **99% recall** on PDF parsing, ML adds error and ops cost without reliably beating 99% (`raw/articles/2020-09-04-mailbag-parsing-fields-from-pdfswhen-to-use-machine-learning.md`).
- **When to Switch**: Transition from handcrafted rules (~195 rules) to ML only when rule maintenance exceeds ML pipeline maintenance *and* clean pipelines + uncorrupted golden labels exist (`raw/articles/2021-09-19-the-first-rule-of-machine-learning-start-without-machine-learning.md`).

## Label Bootstrapping & Annotation Guidelines
- **Weak Supervision & Seed Expansion**: Google `Snorkel DryBell` matched **80k** topic / **12k** product hand-labeled samples using 10 / 8 labeling functions; Facebook `SEALS` matched full ImageNet supervision with **5% of data** (2,000 labels/concept) via kNN seed filtering (`raw/articles/2021-08-01-bootstrapping-labels-via-supervision-human-in-the-loop.md`).
- **LLM + Augmentation**: `gpt-3.5-turbo` beat MTurk on 4/5 tweet tasks at **<$0.003/label** (5% MTurk cost) (`raw/articles/2023-04-23-more-design-patterns-for-machine-learning-systems.md`). DoorDash augmented text **100:1** synthetic-to-real (`raw/articles/2023-02-26-content-moderation-fraud-detection-patterns-in-industry.md`).
- **Labeling Guidelines**: Use binary objective questions + `"Unsure"` escape + golden-set onboarding, and track **Cohen's $\kappa$** across iterations (`raw/articles/2023-03-12-how-to-write-data-labeling-annotation-guidelines.md`). Avoid training on immature labels (e.g., 14-day return/chargeback windows) (`raw/articles/2021-08-01-bootstrapping-labels-via-supervision-human-in-the-loop.md`).

## Cascades, MBCs, and Hard Negative Mining
- **Cascades**: Cloudflare runs ~20 ms heuristics (filtering 15–30% traffic) before ~50 ms ML; Stack Exchange gates with 429 + regex before ML auto-flags (`raw/articles/2023-02-26-content-moderation-fraud-detection-patterns-in-industry.md`).
- **Multiple Binary Classifiers (MBC) > Single Multi-Class**: DoorDash, Airbnb, Meta, and LinkedIn prefer MBCs for skewed class calibration and modular additions ($N\times$ inference cost trade-off) (`raw/articles/2023-02-26-content-moderation-fraud-detection-patterns-in-industry.md`).
- **Hard Negative Mining**: Meta EBR search found *hardest* negatives hurt recall; sampling rank **101–500** at **100:1 easy:hard** worked best (`raw/articles/2023-04-23-more-design-patterns-for-machine-learning-systems.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [ML System Testing and Pipeline Verification](../playbooks/ml-system-testing.md)
- [Production LLM Ops, Weak Supervision, and Serving Postmortems](../playbooks/production-llm-and-ml-ops.md)
- [Bounded Decision Models vs. Generative LLMs](../concepts/bounded-decision-models.md)
