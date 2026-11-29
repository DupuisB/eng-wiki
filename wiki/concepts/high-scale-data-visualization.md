---
topic: High-Scale Data Visualization (DDSketch Heatmaps and SwiftUI DogGraphs)
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-04-18-how-we-brought-datadogs-data-visualization-to-ios-a-focus-on-performance.md
  - raw/articles/2024-05-01-how-we-built-the-datadog-heatmap-to-visualize-distributions-over-time-at-arbitra.md
---

# High-Scale Data Visualization (DDSketch Heatmaps and SwiftUI DogGraphs)

## Core Mechanisms & Benchmarks
- **Heatmaps (>470T datapoints)**: Align time buckets to source reporting intervals (avoiding aliasing), blend linear + histogram-equalized color scales (skipping red), switch `<canvas>` from `fillRect` to `setImageData` above **~4 raw pixels/bin**, and decouple coarse hover grids (`raw/articles/2024-05-01-how-we-built-the-datadog-heatmap-to-visualize-distributions-over-time-at-arbitra.md`).
- **SwiftUI `DogGraphs` (iOS 14+)**: Eliminated 3× reentrant `body` evaluations by reducing `coordinateSpace` in `@resultBuilder` *before* View construction, batched identical-style shapes into `O(distinct_styles)` `Path`s, and scoped View dependencies to hit `memcmp`/`Equatable` fast paths (`raw/articles/2024-04-18-how-we-brought-datadogs-data-visualization-to-ios-a-focus-on-performance.md`).

## Related Pages
- [Guide: Runtimes, Hardware Performance, & Observability](../guides/systems-performance-and-observability.md)
- [Quantile Sketches and Relative-Error Percentiles](../concepts/quantile-sketches.md)
- [Browser UI Rendering and Task Scheduling](../concepts/browser-ui-rendering-and-scheduling.md)
- [Observability Statistics, Algorithmic Alerting, and Semantic Translation](../concepts/observability-statistics-and-semantics.md)
