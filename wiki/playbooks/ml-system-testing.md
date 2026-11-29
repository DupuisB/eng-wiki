---
topic: ML System Testing and Pipeline Verification
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-09-06-how-to-test-machine-learning-code-and-systems.md
  - raw/articles/2022-09-04-writing-robust-tests-for-data-machine-learning-pipelines.md
  - raw/articles/2024-02-25-don-t-mock-machine-learning-models-in-unit-tests.md
---

# ML System Testing and Pipeline Verification

Testing ML systems requires separating deterministic code invariants from learned model behavior, avoiding brittle exact-value pipeline assertions and mocked-model blind spots (`raw/articles/2020-09-06-how-to-test-machine-learning-code-and-systems.md`, `raw/articles/2024-02-25-don-t-mock-machine-learning-models-in-unit-tests.md`).

## 4-Tier ML Unit Testing (Never Mock Models)
Mocking ML models hides silent label-mapping bugs—e.g., Google `t5_11b_trueteacher_and_anli` uses **`class = 1`** for factual consistency while Meta `bart-large-mnli` uses **`class = 2`** (`raw/articles/2024-02-25-don-t-mock-machine-learning-models-in-unit-tests.md`):
1. **Inline Small Fixtures**: Put minimal fixtures directly in tests for splits, metrics, pre/post-processing, and malformed inputs.
2. **Random / Empty Weights**: Use `AutoConfig.from_pretrained` + `from_config` or `accelerate.init_empty_weights()` to test tensor shapes, CPU/GPU movement, and `int8` `device_map` without downloading multi-GB weights.
3. **Slow Real-Model Checks (`@pytest.mark.slow`)**: Assert loss decreases on a tiny batch, verify class-index semantics, and test batch serving.
4. **Skip Library Internals**: Do not unit-test standard tokenizers, data loaders, or optimizers (`raw/articles/2024-02-25-don-t-mock-machine-learning-models-in-unit-tests.md`).

## Pre-Train, Post-Train, and Latency SLO Checks
- **Pre-Train (White-Box)**: Unit-test math primitives (`gini_impurity`), output shapes/probability bounds `[0, 1]`, train/test duplicate-row leakage, intentional memorization (100% accuracy on a 10-row synthetic fixture), and monotonic accuracy across depths `1..9` (`raw/articles/2020-09-06-how-to-test-machine-learning-code-and-systems.md`).
- **Post-Train (Black-Box)**: CheckList **invariance** (perturb `Name`/`Ticket`, assert identical probability), **directional expectation** (`Sex`: female $\to$ male, `Pclass`: 1 $\to$ 3 lowers survival), and latency SLOs (`p95` train `< 1.0 s`, `p99` inference `< 0.004 s`) (`raw/articles/2020-09-06-how-to-test-machine-learning-code-and-systems.md`).

## Additive vs. Retroactive Pipeline Tests
Adding valid `impressions_visible` filtering broke **4 of 6** column/table/exact-value integration tests (`raw/articles/2022-09-04-writing-robust-tests-for-data-machine-learning-pipelines.md`). Push logic into **additive** row-level unit tests + schema checks (`Pandera`/`Hypothesis`) and use coarse-grained counts in integration tests (`raw/articles/2022-09-04-writing-robust-tests-for-data-machine-learning-pipelines.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [Production ML Maintenance, Drift, and Rollback](../playbooks/ml-production-maintenance.md)
- [Applied ML System Design Patterns and Heuristics-First Baselines](../playbooks/ml-system-design-patterns.md)
- [ML Feature Stores and Point-in-Time Correctness](../concepts/ml-feature-stores.md)
