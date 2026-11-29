---
topic: Quantile Sketches and Relative-Error Percentiles
confidence: medium
last_verified: 2026-11-29
sources:
  - raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md
---

# Quantile Sketches and Relative-Error Percentiles

## Why Exact Percentiles Fail at Scale
Unlike `min`, `max`, `sum`, `count`, and `mean`, percentiles are neither $O(1)$-memory streaming aggregates nor trivially mergeable across distributed partitions:
- **Memory bound**: Exact quantile computation without a priori stream size requires retaining and sorting all ingested values.
- **Non-mergeability of raw percentiles**: The $p_{99}$ of individual host partitions cannot be combined to compute the global $p_{99}$ without shipping raw samples over the network (`raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md`).

## Core Mechanism: Exponential Bucketing in DDSketch
To achieve **scale-invariant relative-error guarantees** ($\alpha$) with lossless distributed mergeability:
1. **Exponential bucket boundaries**: Partition the value domain into buckets whose relative width is $2\alpha$ (twice the target relative-error tolerance). Every value falling into a bucket is mapped to the bucket's midpoint representative (`raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md`).
2. **Counter array**: Maintain a counter per bucket rather than storing raw observations.
3. **Lossless merging**: Because every distributed node uses identical bucket boundaries, sketches merge by summing corresponding bucket counters without introducing additional approximation error (`raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md`).

## Quantitative Benchmarks & Sizing
- **2% relative error ($\alpha = 0.02$) over 1 ms to 1 minute**: 275 buckets (~2 kB using 64-bit counters) (`raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md`).
- **2% relative error ($\alpha = 0.02$) over 1 ns to 1 day**: 802 buckets (~3× the bucket count for a $8.64 \times 10^{13}$ range, due to exponential bucket growth) (`raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md`).
- **Throughput & footprint**: In Datadog benchmarks, DDSketch ingests values **10× faster** than Greenwald-Khanna (GK) and matches HDR Histogram speed, while using memory comparable to GK and **multiple times smaller** than HDR Histogram (`raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md`).

## Failure Modes
- **Rank-error explosion on fat-tailed distributions**: Rank-error sketches (such as GK) bound error in rank space (e.g., $\pm 1\%$ rank means reported $p_{95}$ lies between true $p_{94}$ and $p_{96}$). On heavily skewed latency distributions with long tails, it is not uncommon for rank-error sketches to output $p_{99}$ values more than twice the true latency (**>100% relative error**), injecting spurious spikes into monitoring plots (`raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md`).

## Tensions & Trade-offs
- **Rank-error vs. relative-error guarantees (2019-09-23)**: Rank-error sketches waste memory maintaining excessive precision in dense, low-latency regions while failing on sparse tails. Relative-error sketches (DDSketch, HDR Histogram) adapt error to output scale, but memory scales with $\log(\text{max}/\text{min})$ rather than strictly with $1/\varepsilon$, requiring bounded or dynamically indexed bucket ranges (`raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md`).
- **Accuracy vs. memory footprint (2019-09-23)**: Tightening $\alpha$ shrinks bucket width and increases bucket count linearly with $1/\alpha$; tuning GK to match DDSketch's $p_{99}$ accuracy requires a memory footprint too large for distributed agent pre-aggregation (`raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md`).

## Related Pages
- [Guide: Runtimes, Hardware Performance, & Observability](../guides/systems-performance-and-observability.md)
- [Observability Statistics, Algorithmic Alerting, and Semantic Translation](../concepts/observability-statistics-and-semantics.md)
- [High-Scale Data Visualization (DDSketch Heatmaps and SwiftUI DogGraphs)](../concepts/high-scale-data-visualization.md)
- [Tail Latency and Queuing Dynamics](../concepts/tail-latency-and-queuing-dynamics.md)
