---
topic: Contextual Bandits in Production Recommender Systems
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2022-05-08-bandits-for-recommender-systems.md
  - raw/articles/2022-10-02-recsys-2022-recap-favorite-papers-and-lessons.md
---

# Contextual Bandits in Production Recommender Systems

Contextual bandits balance explore/exploit under cold start and non-stationarity, but naive on-policy exploration degrades UX and fails under delayed feedback (`raw/articles/2022-05-08-bandits-for-recommender-systems.md`, `raw/articles/2022-10-02-recsys-2022-recap-favorite-papers-and-lessons.md`).

## Exploration Algorithms & Delayed Feedback
- **Delayed Feedback Crossover**: In Yahoo simulations (10, 30, 60 min delays), UCB beat Thompson Sampling at 10 min, but **Thompson Sampling beat UCB at 30 and 60 min** because stochastic sampling keeps exploring while deterministic UCB repeats stale arms (`raw/articles/2022-05-08-bandits-for-recommender-systems.md`). Booking.com found delayed rewards converge after ~10k steps (`raw/articles/2022-10-02-recsys-2022-recap-favorite-papers-and-lessons.md`).
- **Penultimate Dropout Thompson Sampling**: Twitter replaced costly multi-headed bootstrapping by running parallel dropout masks over the penultimate layer (`raw/articles/2022-05-08-bandits-for-recommender-systems.md`).
- **Apple App Store Two-Stage Bandit**: Pure Thompson Sampling caused popularity bias and negative A/B tests; fixed via conservative **Lower Confidence Bound (LCB)** recall + Thompson Sampling ranking + uniform cold-item sampling + k-means cohort aggregation (`raw/articles/2022-10-02-recsys-2022-recap-favorite-papers-and-lessons.md`).

## Priors, Dimensionality, and Metric Divergence
- **Pessimistic Priors & Semi-Personalization**: Deezer found `Beta(1, 99)` beat `Beta(1, 1)` (matching real CTRs) and **100 k-means user clusters** beat full 97-dim MF personalization due to denser feedback per bandit (`raw/articles/2022-05-08-bandits-for-recommender-systems.md`).
- **Offline-Online Divergence**: Twitter observed greedy policies winning on PR-AUC while losing on online CTR against UCB/Thompson Sampling (`raw/articles/2022-05-08-bandits-for-recommender-systems.md`). Booking.com preferred off-policy IPW bandits over on-policy TS to avoid exploration UX drops (`raw/articles/2022-10-02-recsys-2022-recap-favorite-papers-and-lessons.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [Counterfactual Evaluation (IPS/SNIPS) and Position-Bias Debiasing](../concepts/counterfactual-evaluation-ips.md)
- [Two-Stage Recommendation, Sequential Ranking, and Push Volume Control](../concepts/recommendation-and-personalization-architectures.md)
- [Item-to-Item Recommender Embeddings and Beyond-Accuracy Evaluation](../concepts/item-to-item-recommender-embeddings.md)
