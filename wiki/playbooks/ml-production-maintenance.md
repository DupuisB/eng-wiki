---
topic: Production ML Maintenance, Drift, and Rollback
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-03-15-simpler-experimentation-with-jupyter-papermill-and-mlflow.md
  - raw/articles/2020-05-18-6-little-known-challenges-after-deploying-machine-learning.md
  - raw/articles/2020-05-25-a-practical-guide-to-maintaining-machine-learning-in-production.md
  - raw/articles/2021-02-07-datatalksclub-building-an-ml-system-behind-the-scenes.md
  - raw/articles/2021-05-02-the-metagame-of-applying-machine-learning.md
---

# Production ML Maintenance, Drift, and Rollback

Production ML failures stem primarily from silent upstream data drift, training-serving skew, feedback loops, and pipeline entanglement rather than model architecture (`raw/articles/2020-05-18-6-little-known-challenges-after-deploying-machine-learning.md`, `raw/articles/2020-05-25-a-practical-guide-to-maintaining-machine-learning-in-production.md`).

## Six Post-Deployment Failure Modes
1. **Silent Structural Drift**: Upstream enum changes (`male` $\to$ `Male`, new `Other`) silently encode to `null`, degrading accuracy without crashing (`raw/articles/2020-05-18-6-little-known-challenges-after-deploying-machine-learning.md`).
2. **Semantic Drift & Leakage**: Column meaning shifts without schema change (e.g., `hospitalization_days` changing from *estimated* at admission to *actual* length of stay) (`raw/articles/2020-05-18-6-little-known-challenges-after-deploying-machine-learning.md`).
3. **Temporal Leakage**: Random k-fold CV on multi-visit patient data leaked future visits to predict past visits; production forecasting requires **time-based validation splits** (`raw/articles/2021-02-07-datatalksclub-building-an-ml-system-behind-the-scenes.md`).
4. **Global vs. Per-Entity Models**: Pooling all hospitals into one model increased error vs. **per-hospital models** due to sharp tier/practice variance (`raw/articles/2021-02-07-datatalksclub-building-an-ml-system-behind-the-scenes.md`).
5. **Feedback Loops & Entanglement**: Overstock-penalized inventory models underestimate $\to$ stockouts $\to$ lower sales $\to$ self-reinforcing underestimation; unknown downstream consumers block feature pruning (`raw/articles/2020-05-18-6-little-known-challenges-after-deploying-machine-learning.md`).
6. **Multi-Model Interference**: Page-level rankers shift traffic away from a recommender, confounding attribution (`raw/articles/2020-05-18-6-little-known-challenges-after-deploying-machine-learning.md`, `raw/articles/2021-05-02-the-metagame-of-applying-machine-learning.md`).

## Operational Safeguards
- **Train on Logged Served Features** to eliminate training-serving skew and shrink ETL; validate UTF-8, row counts, null spikes, IQR, and feature-target correlation jumps (leak) vs. drops (drift) (`raw/articles/2020-05-25-a-practical-guide-to-maintaining-machine-learning-in-production.md`).
- **Pre-Deploy Gating & Rollback**: Gate retraining on the latest $\ge 7$ days against a naive baseline + rank/probability deltas vs. the prior model; keep **$\ge 7$ previous Docker images** for instant rollback; audit 1–5% of predictions periodically (`raw/articles/2020-05-25-a-practical-guide-to-maintaining-machine-learning-in-production.md`).
- **DRY Experimentation**: Parameterize notebooks via `papermill` (`parameters` cell tag) and log params, metrics, ROC/PR PNGs, and artifacts to `mlflow` (`raw/articles/2020-03-15-simpler-experimentation-with-jupyter-papermill-and-mlflow.md`).
- **Team-Sized Simplicity**: Match component count to team size (e.g., 3 components for 3 engineers) and reframe requests with 5 Whys before modeling (`raw/articles/2021-05-02-the-metagame-of-applying-machine-learning.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [ML Feature Stores and Point-in-Time Correctness](../concepts/ml-feature-stores.md)
- [ML System Testing and Pipeline Verification](../playbooks/ml-system-testing.md)
- [Production LLM Ops, Weak Supervision, and Serving Postmortems](../playbooks/production-llm-and-ml-ops.md)
- [Observability Statistics, Algorithmic Alerting, and Semantic Translation](../concepts/observability-statistics-and-semantics.md)
