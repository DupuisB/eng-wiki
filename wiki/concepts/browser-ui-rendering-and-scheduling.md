---
topic: Browser UI Rendering and Task Scheduling
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2023-04-17-making-fetch-happen-building-a-general-purpose-query-and-render-scheduler.md
  - raw/articles/2026-11-22-select-styling-specimens.md
---

# Browser UI Rendering and Task Scheduling

## Core Mechanisms & Benchmarks
- **Browser query & render scheduling (`scheduler.postTask`)**: Replaced ~20 coupled dashboard heuristics with a **6-parameter** FIFO query scheduler (visible immediately; offscreen capped at **10 tasks / 2000 ms**) + native `scheduler.postTask` (`"user-visible"` vs. `"background"`), cutting HTTP `429`s and main-thread long tasks (>50 ms) (`raw/articles/2023-04-17-making-fetch-happen-building-a-general-purpose-query-and-render-scheduler.md`).
- **Cross-browser `<select>` styling**: `appearance: none` + explicit padding + inline `data:image/svg+xml` chevron (`raw/articles/2026-11-22-select-styling-specimens.md`).

## Related Pages
- [Guide: Runtimes, Hardware Performance, & Observability](../guides/systems-performance-and-observability.md)
- [High-Scale Data Visualization (DDSketch Heatmaps and SwiftUI DogGraphs)](../concepts/high-scale-data-visualization.md)
- [Steganographic Screenshot Watermarking](../concepts/steganographic-screenshot-watermarking.md)
