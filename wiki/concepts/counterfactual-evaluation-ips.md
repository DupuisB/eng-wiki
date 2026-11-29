---
topic: Counterfactual Evaluation (IPS/SNIPS) and Position-Bias Debiasing
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2022-04-10-counterfactual-evaluation-for-recommendation-systems.md
  - raw/articles/2022-04-17-how-to-measure-and-mitigate-position-bias.md
---

# Counterfactual Evaluation (IPS/SNIPS) and Position-Bias Debiasing

Static observational logs measure $P(\text{view}_3 \mid \text{view}_1, \text{view}_2)$ rather than interventional policy impact $P(\text{click} \mid \text{recommend}=i, x)$, and position 1 receives ~10× the CTR of position 10 (`raw/articles/2022-04-10-counterfactual-evaluation-for-recommendation-systems.md`, `raw/articles/2022-04-17-how-to-measure-and-mitigate-position-bias.md`).

## IPS, CIPS, and SNIPS
- **Inverse Propensity Scoring (IPS)**: Reweights logged reward $r$ by $\pi_e(a|x)/\pi_0(a|x)$ using impression-count propensities (`raw/articles/2022-04-10-counterfactual-evaluation-for-recommendation-systems.md`).
- **Failure Modes**: Zero support ($\pi_0=0$, mitigated by small random exploration) and extreme variance (`0.001` $\to$ `0.1` yields `100×` weight on a single click).
- **Benchmark (Open Bandit Pipeline)**: Self-Normalized IPS (**SNIPS**, dividing by sum of weights) achieved the **lowest error** without hyperparameter tuning, beating IPS, Clipped IPS (CIPS), and Direct Method (`raw/articles/2022-04-10-counterfactual-evaluation-for-recommendation-systems.md`). Trade-off: SNIPS must store weights for *all* impressions (not just clicks), increasing storage $\ge 10\times$ when CTR $< 10\%$.

## Measuring & Mitigating Position Bias
- **Measurement**: *RandN* (UX cost), *Inherent randomness* (multiple rankers/widgets), *Expectation Maximization* ($\text{Click} = \text{Examined}(\text{pos}) \times \text{Relevant}(q, i)$), and *Bounded perturbations* (FairPairs, RandPair, **Boltzmann exploration** softmax sampling without replacement) (`raw/articles/2022-04-17-how-to-measure-and-mitigate-position-bias.md`).
- **Mitigation**: Train with inverse-propensity-weighted precision, or include `position` as a training feature and set `position=1` for all candidates at serving time (Google Rules of ML #36) (`raw/articles/2022-04-17-how-to-measure-and-mitigate-position-bias.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [Contextual Bandits in Production Recommender Systems](../concepts/contextual-bandits-in-recsys.md)
- [Two-Stage Recommendation, Sequential Ranking, and Push Volume Control](../concepts/recommendation-and-personalization-architectures.md)
- [Production ML Maintenance, Drift, and Rollback](../playbooks/ml-production-maintenance.md)
