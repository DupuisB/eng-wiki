---
topic: Observability Statistics, Algorithmic Alerting, and Semantic Translation
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2012-01-10-the-benefits-of-having-data.md
  - raw/articles/2017-07-11-piecewise-regression-when-one-line-simply-isnt-enough.md
  - raw/articles/2017-09-06-robust-statistical-distances-for-machine-learning.md
  - raw/articles/2017-12-28-is-the-mean-really-useless.md
  - raw/articles/2019-01-22-rethinking-ux-for-ai-driven-alerting.md
  - raw/articles/2022-09-02-histogram-vs-ecdf.md
  - raw/articles/2023-10-27-engineering-spotlight-jeromy-carriere.md
  - raw/articles/2026-11-19-how-datadog-resolves-evolving-opentelemetry-semantics-at-query-time.md
---

# Observability Statistics, Algorithmic Alerting, and Semantic Translation

## Core Mechanisms

### 1. Statistical Primitives for Telemetry
- **Automated piecewise regression (`DataDog/piecewise`)**: Bottom-up greedy OLS merge starting from $n/2$ segments, stopping when a merge's SSE jump exceeds all prior merges AND is $\ge 3\%$ of single-segment total SSE (runs hundreds of regressions/sec without DP overhead) (`raw/articles/2017-07-11-piecewise-regression-when-one-line-simply-isnt-enough.md`).
- **Distribution distances**: Kolmogorov-Smirnov (bounded $[0,1]$, blind to tail shifts outside max CDF gap, spikes +100% on local point-masses) vs. **Earth Mover's Distance / Wasserstein** (+14× on heavy tails, +71% on tail-bump shifts) vs. **Cramér-von Mises** ($L_2$ middle ground) (`raw/articles/2017-09-06-robust-statistical-distances-for-machine-learning.md`).

### 2. Algorithmic Alerting & Active Observability
- Replace static warning thresholds (~2/3 of alerts) with forecasting, seasonal anomaly detection, and peer outlier detection, plus shared team-level feeds (Watchdog) rather than per-user personalized feeds (`raw/articles/2019-01-22-rethinking-ux-for-ai-driven-alerting.md`, `raw/articles/2023-10-27-engineering-spotlight-jeromy-carriere.md`).

### 3. Query-Time OTel Semantic Translation (`Semantic Core`)
- Knowledge graph encoding conditional and transitive equivalences (e.g., `system.cpu.utilization` `[0,1]` $\leftrightarrow$ `system.cpu.user` `[0,100]` with `state:user` filter + `100×` scale; `http.server.request.duration` valid for percentiles, **invalid** for raw count/sum). Pushes compiled config dynamically to `Semantics SDK` (`OR` query expansion) and validates via an external E2E comparator across OTel-only, Datadog-only, and hybrid setups (`raw/articles/2026-11-19-how-datadog-resolves-evolving-opentelemetry-semantics-at-query-time.md`).

### 4. Mean vs. Percentiles, eCDF, and Empirical Telemetry
- **Empirical vs. Accelerated Aging (2007/2012)**: Increasing drive temp 25°C $\to$ 30°C predicted **+27%** failures in Seagate's lab Arrhenius/Weibull model vs. **-10%** empirically across >100k Google production drives (`raw/articles/2012-01-10-the-benefits-of-having-data.md`).
- **Where the Mean Is Required**: Percentiles fail for (1) throughput ($1/\text{mean latency}$: 1 ms 99% + 1 s 1% = 10.99 ms $\to$ 91 rps), (2) Little's Law ($L = \lambda W$), and (3) total storage/bandwidth sums; unjittered wall-clock sampling also creates 100%/0% cron aliasing (`raw/articles/2017-12-28-is-the-mean-really-useless.md`).
- **eCDF vs. Histogram**: Histograms hide bimodal cache modes (e.g., 70% local hit vs. 2–3 ms remote) and lose intra-bucket detail; eCDFs expose exact mode share and percentiles directly (`raw/articles/2022-09-02-histogram-vs-ecdf.md`).

## Tensions & Trade-offs
- **Explainability vs. adaptability (2019-01-22)**: Static thresholds are transparent when they fire; algorithmic alerts adapt to growth/seasonality but fail adoption if black-box (`raw/articles/2019-01-22-rethinking-ux-for-ai-driven-alerting.md`).
- **Bounded KS vs. tail-sensitive EMD (2017-09-06)**: Unbounded EMD captures tail mass shifts that KS misses completely (`raw/articles/2017-09-06-robust-statistical-distances-for-machine-learning.md`).

## Related Pages
- [Guide: Runtimes, Hardware Performance, & Observability](../guides/systems-performance-and-observability.md)
- [Quantile Sketches and Relative-Error Percentiles](../concepts/quantile-sketches.md)
- [High-Scale Data Visualization (DDSketch Heatmaps and SwiftUI DogGraphs)](../concepts/high-scale-data-visualization.md)
- [Timeseries Indexing, Storage, and Stream Aggregation](../concepts/timeseries-and-stream-aggregation.md)
