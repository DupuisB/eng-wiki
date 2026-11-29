---
topic: Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2026-11-18-datasette-arrows-0-1a0.md
  - raw/articles/2026-11-23-datasette-charts-0-1a0.md
  - raw/articles/2026-11-24-datasette-agent-0-7a1.md
  - raw/articles/2026-11-24-datasette-charts-0-2a0.md
  - raw/articles/2026-11-24-datasette-charts-0-2a1.md
  - raw/articles/2026-11-25-datasette-charts-0-3a0.md
  - raw/articles/2026-11-27-datasette-charts-0-4a0.md
  - raw/articles/2026-11-27-datasette-mcp-0-4.md
  - raw/articles/2026-11-28-datasette-charts-pie-0-1a0.md
---

# Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks

## Core Mechanisms
- **Streaming output renderers (`datasette-arrows`)**: Datasette `1.0a43` added `register_output_renderer()` for chunked streaming exports (used by `datasette-arrows` for Apache Arrow IPC without loading millions of rows into RAM) (`raw/articles/2026-11-18-datasette-arrows-0-1a0.md`).
- **SQL-aggregated client charting (`datasette-charts`)**: Compiles chart specs into server-side `GROUP BY` / window SQL queries capped at **5,000 rows** for D3/Observable Plot rendering, with sampled heuristic suggestions, Copy TSV/CSV, declarative JSON annotations (`point`, `range`, `line`, `text`), and extensible chart-type plugin hooks (`datasette-charts-pie` for Pie/Donut/Sunburst/Rose) (`raw/articles/2026-11-23-datasette-charts-0-1a0.md`, `raw/articles/2026-11-24-datasette-charts-0-2a1.md`, `raw/articles/2026-11-25-datasette-charts-0-3a0.md`, `raw/articles/2026-11-27-datasette-charts-0-4a0.md`, `raw/articles/2026-11-28-datasette-charts-pie-0-1a0.md`).
- **URL fragment state + Agent iframe driving (`datasette-agent`, `datasette-mcp`)**: Storing chart JSON in `#chart=...` URL fragments lets `datasette-agent` `0.7a1` drive plugin UIs directly from natural-language chat inside an iframe side panel (`raw/articles/2026-11-24-datasette-agent-0-7a1.md`, `raw/articles/2026-11-24-datasette-charts-0-2a0.md`, `raw/articles/2026-11-27-datasette-mcp-0-4.md`).

## Tensions & Trade-offs
- **Agent-driven API ergonomics testing (2026-11-27)**: Having Claude Opus 5.5 build experimental plugins (`datasette-charts-pie`) against a new plugin hook before publishing docs surfaced API friction early (`raw/articles/2026-11-27-datasette-charts-0-4a0.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [SQLite LTX Replication and Object-Storage VFS](../concepts/sqlite-ltx-replication-and-pitr.md)
- [Agent Tool Use, MCP Design, and Code Mode](../concepts/agent-tool-use-and-mcp.md)
- [High-Scale Data Visualization (DDSketch Heatmaps and SwiftUI DogGraphs)](../concepts/high-scale-data-visualization.md)
