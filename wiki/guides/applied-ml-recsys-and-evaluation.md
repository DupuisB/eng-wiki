---
topic: "Guide: Applied ML, Search/RecSys, & Evaluation Rigor"
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-09-06-how-to-test-machine-learning-code-and-systems.md
  - raw/articles/2021-01-10-real-time-machine-learning-for-recommendations.md
  - raw/articles/2021-02-21-feature-stores-a-hierarchy-of-needs.md
  - raw/articles/2022-04-10-counterfactual-evaluation-for-recommendation-systems.md
  - raw/articles/2022-05-08-bandits-for-recommender-systems.md
  - raw/articles/2023-09-03-evaluation-hallucination-detection-for-abstractive-summaries.md
  - raw/articles/2024-10-29-using-llm-as-a-judge-for-evaluation-a-complete-guide.md
  - raw/articles/2025-03-16-improving-recommendation-systems-search-in-the-age-of-llms.md
---

# Guide: Applied ML, Search/RecSys, & Evaluation Rigor

Production ML fails far more often from **data leakage, silent drift, position bias, and uncalibrated evaluation** than from model architecture choice. Across classical RecSys, search retrieval, and LLM products, the winning workflow is **heuristics first, point-in-time logged features, debiased offline evaluation, and decomposed verification** (`raw/articles/2020-09-06-how-to-test-machine-learning-code-and-systems.md`, `raw/articles/2022-04-10-counterfactual-evaluation-for-recommendation-systems.md`).

## Recurring Invariants

1. **Exhaust Simple Baselines & Point-in-Time Features First**: Ship 99%-recall heuristics, weak supervision, and logged point-in-time features before training deep rankers or buying GPUs (`raw/articles/2021-02-21-feature-stores-a-hierarchy-of-needs.md`).
2. **Close the Offline–Online Divergence Gap**: Offline PR-AUC/NDCG routinely disagrees with online CTR/revenue due to position bias, survivorship bias, and exploration cold start; log impression propensities for SNIPS counterfactuals and pair conservative recall with stochastic bandits (`raw/articles/2022-04-10-counterfactual-evaluation-for-recommendation-systems.md`, `raw/articles/2022-05-08-bandits-for-recommender-systems.md`).
3. **Never Trust Monolithic LLM Judges or Reference Metrics**: ROUGE/BLEU miss factual hallucinations, and unconstrained LLM judges exhibit narrative bias and sycophancy; decompose into binary criteria checked against tool receipts or sentence-level NLI (`raw/articles/2023-09-03-evaluation-hallucination-detection-for-abstractive-summaries.md`, `raw/articles/2024-10-29-using-llm-as-a-judge-for-evaluation-a-complete-guide.md`).
4. **Test ML Like Systems Software**: Validate empty-weight shapes, additive data pipelines, invariance tests (CheckList), and reproducible rollbacks (>=7 container versions) to survive silent semantic drift (`raw/articles/2020-09-06-how-to-test-machine-learning-code-and-systems.md`).

## Curated Reading Path

### 1. Applied ML Foundations, Testing, & Maintenance Playbooks
Build the engineering discipline that keeps models debuggable and rollback-safe in production:
- [Applied ML System Design Patterns and Heuristics-First Baselines](../playbooks/ml-system-design-patterns.md) — Heuristics before ML, weak supervision (`Snorkel`/`SEALS`), cascades, and 100:1 negative sampling.
- [ML Feature Stores and Point-in-Time Correctness](../concepts/ml-feature-stores.md) — 5-tier feature store hierarchy, `Zipline` segment trees, `Feast`, DoorDash Redis, and Netflix `Prana` time-travel.
- [ML System Testing and Pipeline Verification](../playbooks/ml-system-testing.md) — 4-tier ML unit testing (no mocking, index traps), CheckList invariance, and additive pipeline checks.
- [Production ML Maintenance, Drift, and Rollback](../playbooks/ml-production-maintenance.md) — Silent structural/semantic drift, temporal splits, train-on-logged-features, and Docker rollback discipline.
- [Production LLM Ops, Weak Supervision, and Serving Postmortems](../playbooks/production-llm-and-ml-ops.md) — Secret-scrubbed postmortems, XLA `approx_max_k`, Pilot/Co-pilot UX, and "No GPUs before PMF".

### 2. Retrieval, Search, & Recommendation Architectures
From candidate generation and embeddings through sequential ranking and exploration:
- [Two-Stage Recommendation, Sequential Ranking, and Push Volume Control](../concepts/recommendation-and-personalization-architectures.md) — `Swing` i2i, `ScaNN` vs. `FAISS`, DIN/BST/GraphSAGE/RL, and survivorship-debiased push caps (`raw/articles/2021-01-10-real-time-machine-learning-for-recommendations.md`).
- [Item-to-Item Recommender Embeddings and Beyond-Accuracy Evaluation](../concepts/item-to-item-recommender-embeddings.md) — PyTorch MF vs. random-walk SGNS, dot-product vs. MLP revival, and serendipity offline-online inversion.
- [Search Query Matching, Semantic IDs, and LLM-Augmented Retrieval](../concepts/search-query-matching-and-retrieval.md) — `SymSpell` fallback, two-tower impressed-negative tension, RQ-VAE Semantic IDs, and one-epoch overfitting (`raw/articles/2025-03-16-improving-recommendation-systems-search-in-the-age-of-llms.md`).
- [Contextual Bandits in Production Recommender Systems](../concepts/contextual-bandits-in-recsys.md) — Delayed-feedback Thompson Sampling vs. UCB, pessimistic `Beta(1,99)` priors, and Apple LCB+TS two-stage bandits.
- [Counterfactual Evaluation (IPS/SNIPS) and Position-Bias Debiasing](../concepts/counterfactual-evaluation-ips.md) — IPS vs. CIPS vs. parameter-free SNIPS, propensity logging, and EM/Boltzmann position-bias estimation.

### 3. RAG, Synthetic Data, & Verification Mechanics
Modern LLM retrieval, data bootstrapping, and factual/judge verification:
- [Contextual Retrieval and Hybrid RAG](../concepts/contextual-retrieval-and-rag.md) — 200k-token prompt-cache threshold, chunk contextualization, BM25+embedding fusion, and Lost-in-the-Middle.
- [Synthetic Data Generation for LLM Training and Evaluation](../concepts/synthetic-data-for-llm-training.md) — Distillation vs. self-improvement (`Self-Instruct`, `ReST^EM`, `CAI`, `AlphaGeometry`, `WRAP`), SPIN retraction, and input tuples.
- [Hallucination Detection and Abstractive Summary Evaluation](../concepts/hallucination-detection-and-summary-eval.md) — Reference metric failures, sentence-level NLI (`SummaC`, `TrueTeacher`), and USB $\to$ FIB QLoRA bootstrapping.
- [LLM-as-a-Judge Failure Modes and Receipt Verification](../concepts/llm-as-a-judge-verification.md) — Narrative bias over tool receipts, decomposed binary checks, `PoLL`, CriticGPT, and hybrid SMT.

### 4. Cross-Domain Bridges
- **Agentic Engineering**: Connect judge verification and eval error analysis directly to [AI Product Evaluation and Error-Analysis Iteration](../playbooks/ai-product-eval-and-iteration.md), [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md), and [Bounded Decision Models](../concepts/bounded-decision-models.md).
- **Data Infrastructure**: Connect feature stores and training splits to [Fault-Tolerant Batch Data Pipelines](../playbooks/fault-tolerant-batch-pipelines.md) and [Data Discovery Platforms](../concepts/data-discovery-and-metadata-catalogs.md).

## Key Tensions & Trade-offs
- **Impressed Negatives vs. Retrieval Recall (2026-11-29)**: Training two-tower retrievers purely on in-batch random negatives misses hard near-misses, while heavy impressed negatives introduce popularity/selection bias that hurts recall (`raw/articles/2025-03-16-improving-recommendation-systems-search-in-the-age-of-llms.md`).
- **On-Policy Exploration vs. UX Protection (2026-11-29)**: Pure Thompson Sampling degrades short-term UX and amplifies popularity bias under delayed feedback; production teams pair conservative LCB recall or off-policy IPW bandits with semi-personalized user clusters (`raw/articles/2022-05-08-bandits-for-recommender-systems.md`).
