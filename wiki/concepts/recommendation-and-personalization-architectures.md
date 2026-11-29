---
topic: Two-Stage Recommendation, Sequential Ranking, and Push Volume Control
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2021-01-10-real-time-machine-learning-for-recommendations.md
  - raw/articles/2021-06-13-patterns-for-personalization-in-recommendations-and-search.md
  - raw/articles/2021-06-27-system-design-for-recommendations-and-search.md
  - raw/articles/2021-09-05-reinforcement-learning-for-recommendations-and-search.md
  - raw/articles/2023-12-24-push-notifications-what-to-push-what-not-to-push-and-how-often.md
---

# Two-Stage Recommendation, Sequential Ranking, and Push Volume Control

Production discovery systems decouple **Retrieval** (narrowing millions $\to$ hundreds, a 99.99% reduction) from **Ranking** across offline and online planes (`raw/articles/2021-06-27-system-design-for-recommendations-and-search.md`).

## Batch vs. Real-Time & Retrieval Serving
- **When Batch Wins**: Daily batch recs cached in Redis/DynamoDB decouple compute from serving (~100% uptime, batch economies); real-time ML is justified for mission-centric, context-sensitive, or cold-start journeys (`raw/articles/2021-01-10-real-time-machine-learning-for-recommendations.md`).
- **Incremental i2i (`Swing`)**: Alibaba's `Swing` weights user pairs by shared-item intersection to suppress "Harry Potter" popularity herding while supporting incremental KV updates (`raw/articles/2021-01-10-real-time-machine-learning-for-recommendations.md`).
- **Serving Benchmarks**: At `batch=1`, Google `ScaNN` beat `hnswlib` and `FAISS` on recall/latency; 30 $\times$ `m5.xlarge` SageMaker instances served **1,200 QPS** at **25 ms p50 / 65 ms p99** (~$5.5k/28d) (`raw/articles/2021-01-10-real-time-machine-learning-for-recommendations.md`). JD cut training data **90%** via in-memory lookup dicts, eliminated skew via a shared C++ tokenizer, and halved network latency by co-locating query encoders with ANN indexes (`raw/articles/2021-06-27-system-design-for-recommendations-and-search.md`).

## Sequential, Graph, and RL Rankers
- **Sequential Attention**: Alibaba's DIN (local attention over history) lifted CTR **+10%**; Behavioral Sequence Transformer (single encoder block—2–3 blocks overfit) lifted CTR **+4.5%** over WDL+Seq (+33% latency) (`raw/articles/2021-06-13-patterns-for-personalization-in-recommendations-and-search.md`).
- **Graph & User Embeddings**: Uber Eats `GraphSAGE` used 2-part hinge loss; Airbnb user-type skip-gram embeddings raised feature coverage from **8% to 86%** (`raw/articles/2021-06-13-patterns-for-personalization-in-recommendations-and-search.md`).
- **RL in Production**: JD encoded dual `State+`/`State-` MDPs; YouTube REINFORCE used Chaos-Free RNN + Boltzmann exploration + a gradient-blocked $\beta$ head (`raw/articles/2021-09-05-reinforcement-learning-for-recommendations-and-search.md`).

## Push Notification Volume Control
Push notifications have no query context, strict daily caps, and permanent channel loss (uninstalls/OS mute) (`raw/articles/2023-12-24-push-notifications-what-to-push-what-not-to-push-and-how-often.md`):
- **Survivorship Bias Fix**: Pinterest assigned randomized weekly caps $k_u$ (naive sent-count models falsely link fewer pushes to higher unsubscribes) + 4-week delayed XGBoost marginal-value allocation (**-6–24% volume, +11–31% CTR, +1–3% engagement**) (`raw/articles/2023-12-24-push-notifications-what-to-push-what-not-to-push-and-how-often.md`).
- **Delayed Utility**: Twitter 6-state HMM + 2-month delayed-label NN lifted DAU **+0.62% iOS / +0.39% Android** (`raw/articles/2023-12-24-push-notifications-what-to-push-what-not-to-push-and-how-often.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [Item-to-Item Recommender Embeddings and Beyond-Accuracy Evaluation](../concepts/item-to-item-recommender-embeddings.md)
- [Search Query Matching, Semantic IDs, and LLM-Augmented Retrieval](../concepts/search-query-matching-and-retrieval.md)
- [Contextual Bandits in Production Recommender Systems](../concepts/contextual-bandits-in-recsys.md)
- [Counterfactual Evaluation (IPS/SNIPS) and Position-Bias Debiasing](../concepts/counterfactual-evaluation-ips.md)
