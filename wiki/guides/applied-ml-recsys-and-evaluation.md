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

Ask an experienced ML engineer why a shiny new model bombed in production, and the answer is almost never "we picked the wrong loss function." Far more often, the model quietly trained on future information that wasn't available at serving time, overfit to whatever happened to sit at slot #1 on the page, or passed an offline metric that had little to do with what users actually valued.

Across classical recommender systems, search engines, and modern LLM applications, the teams that ship durable improvements follow a grounded progression: **prove the problem with simple heuristics first, get point-in-time data right, debias offline evaluation, and treat verification as a first-class engineering discipline.** *(Sources: `raw/articles/2020-09-06-how-to-test-machine-learning-code-and-systems.md`, `raw/articles/2022-04-10-counterfactual-evaluation-for-recommendation-systems.md`.)*

## Boring Baselines, Clean Features, and Production Survival

The fastest way to waste a quarter in applied ML is training a deep neural network before you know whether a 30-line heuristic already gets 99% recall. Starting with rules, weak supervision, and simple cascades builds the data pipeline and evaluation harness early—and gives you an honest bar to beat. We collect those field-tested patterns in [Applied ML System Design Patterns and Heuristics-First Baselines](../playbooks/ml-system-design-patterns.md).

Once a model does earn its keep, its biggest enemy is **training-serving skew**. If your offline training job joins against today's updated user table instead of what the system knew at the exact millisecond an impression occurred, offline accuracy looks thrilling while live performance collapses. [ML Feature Stores and Point-in-Time Correctness](../concepts/ml-feature-stores.md) traces how feature stores evolve from simple batch tables to time-traveling architectures that keep offline and online views identical. *(Source: `raw/articles/2021-02-21-feature-stores-a-hierarchy-of-needs.md`.)*

Shipping the model is only half the story. ML code fails silently—tensor shapes broadcast the wrong way, upstream schemas drift, or an embedding index shifts by one—without ever throwing an exception. Two operational playbooks protect you here: [ML System Testing and Pipeline Verification](../playbooks/ml-system-testing.md) shows how to test real model mechanics and behavioral invariances without useless mocks, while [Production ML Maintenance, Drift, and Rollback](../playbooks/ml-production-maintenance.md) covers catching silent drift early and keeping reproducible container rollbacks ready. For teams running LLM and ML serving stacks together—from weak-supervision deploy checks to resisting premature GPU clusters—see [Production LLM Ops, Weak Supervision, and Serving Postmortems](../playbooks/production-llm-and-ml-ops.md).

## Search, Recommendations, and the Offline–Online Gap

At internet scale, you cannot score millions of items with a heavy neural ranker on every request. Almost every production recommender splits the job into a fast candidate-retrieval stage followed by a richer ranking and re-ranking stage, with careful volume caps so push notifications do not burn out users. That end-to-end architecture is mapped out in [Two-Stage Recommendation, Sequential Ranking, and Push Volume Control](../concepts/recommendation-and-personalization-architectures.md). *(Source: `raw/articles/2021-01-10-real-time-machine-learning-for-recommendations.md`.)*

Under the hood of retrieval sit two recurring design choices. First, how do you represent items and match messy user queries? [Item-to-Item Recommender Embeddings and Beyond-Accuracy Evaluation](../concepts/item-to-item-recommender-embeddings.md) compares factorization and graph-walk baselines and highlights a surprising trap: optimizing purely for offline accuracy often hurts user-perceived serendipity online. [Search Query Matching, Semantic IDs, and LLM-Augmented Retrieval](../concepts/search-query-matching-and-retrieval.md) brings that story into the LLM era, covering lexical fallbacks, the delicate tension around impressed negatives in two-tower models, and why Semantic IDs help generative recommenders generalize. *(Source: `raw/articles/2025-03-16-improving-recommendation-systems-search-in-the-age-of-llms.md`.)*

Second, how do you evaluate and explore without fooling yourself? Users click the top result largely because it is on top, not purely because it is best. If you ignore that position bias, your offline evaluator just rewards models that mimic your old system. [Counterfactual Evaluation (IPS/SNIPS) and Position-Bias Debiasing](../concepts/counterfactual-evaluation-ips.md) explains how logging impression propensities lets you estimate how a *new* policy would have performed without running an expensive A/B test for every idea. And when cold-start items need live traffic to learn, [Contextual Bandits in Production Recommender Systems](../concepts/contextual-bandits-in-recsys.md) shows why naive exploration hurts UX—and how delayed-feedback Thompson Sampling, pessimistic priors, and two-stage lower-confidence-bound recall keep exploration safe. *(Source: `raw/articles/2022-05-08-bandits-for-recommender-systems.md`.)*

## Retrieval, Synthetic Data, and Verification in the LLM Era

When you move from ranking items to generating text, the evaluation problem gets even trickier because fluent prose hides subtle lies.

On the grounding side, [Contextual Retrieval and Hybrid RAG](../concepts/contextual-retrieval-and-rag.md) cuts through RAG hype with practical thresholds: when a corpus fits inside prompt-cached context, skip chunking altogether; when it does not, contextualize chunks before indexing and fuse BM25 with embeddings so exact terms never vanish. On the training side, [Synthetic Data Generation for LLM Training and Evaluation](../concepts/synthetic-data-for-llm-training.md) separates what actually works—distillation from stronger teachers and verification-filtered self-improvement—from naive synthetic loops that collapse model diversity.

Finally, measuring faithfulness requires abandoning old NLP habits. Reference metrics like ROUGE routinely give high scores to summaries that invent facts, which is why sentence-level entailment checks and bootstrapped NLI verifiers matter—see [Hallucination Detection and Abstractive Summary Evaluation](../concepts/hallucination-detection-and-summary-eval.md). Just as importantly, asking a single LLM to "rate this output 1 to 5" invites sycophancy and narrative bias: judges get swayed by confident explanations even when the underlying tool calls failed. [LLM-as-a-Judge Failure Modes and Receipt Verification](../concepts/llm-as-a-judge-verification.md) explains why decomposing evaluations into crisp binary checks grounded in tool receipts—or pooling smaller diverse judges—beats monolithic scoring every time. *(Sources: `raw/articles/2023-09-03-evaluation-hallucination-detection-for-abstractive-summaries.md`, `raw/articles/2024-10-29-using-llm-as-a-judge-for-evaluation-a-complete-guide.md`.)*

## Where This Track Connects Next

If you are building evaluation loops specifically for multi-step AI products and coding agents, jump straight to [AI Product Evaluation and Error-Analysis Iteration](../playbooks/ai-product-eval-and-iteration.md), [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md), and [Bounded Decision Models vs. Generative LLMs](../concepts/bounded-decision-models.md) in the [Agentic Systems Guide](agentic-systems-and-ai-engineering.md). For the batch pipelines and catalogs that feed feature stores, see [Fault-Tolerant Batch Data Pipelines](../playbooks/fault-tolerant-batch-pipelines.md) and [Data Discovery Platforms and Metadata Catalogs](../concepts/data-discovery-and-metadata-catalogs.md).
