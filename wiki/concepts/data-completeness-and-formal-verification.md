---
topic: Data Completeness Monitoring and Continuous Formal Verification
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-11-20-how-we-use-formal-modeling-lightweight-simulations-and-chaos-testing-to-design-r.md
  - raw/articles/2026-07-01-how-we-measure-data-completeness-at-scale.md
  - raw/articles/2026-11-05-how-we-continuously-validate-formal-specifications-in-production.md
---

# Data Completeness Monitoring and Continuous Formal Verification

## Core Mechanisms

### 1. Segment-Based Data Completeness at Scale
- **Create/Ack in 60s buckets**: Decompose pipelines into intra/inter-service segments; emit `create` on entry and `ack` on exit indexed by ingestion time (watermarks fail on late data, loops, and replays). Combine sequential segments multiplicatively and parallel branches via **volume-weighted averages** (`raw/articles/2026-07-01-how-we-measure-data-completeness-at-scale.md`).
- **Zero-dependency storage**: Lock-free worker-per-shard in-memory storage (dozens of TB) + two-stage adaptive load-shedding bulletins + per-AZ differing sharding schemes (survived a major Kafka outage) (`raw/articles/2026-07-01-how-we-measure-data-completeness-at-scale.md`).

### 2. TLA+ + SimPy + Chaos Testing (Courier Queue)
- Multi-cluster FoundationDB sharding (8 FDB clusters, 4 per tenant = `8C4 = 70` tenants) verified via **TLA+/TLC** (5,515,710 states), **SimPy** discrete-event simulation (caught failover CPU oscillations), and `chaos-controller` staging fault injection (`raw/articles/2024-11-20-how-we-use-formal-modeling-lightweight-simulations-and-chaos-testing-to-design-r.md`).

### 3. Production Trace Checking (`FETCh`)
- Transpiles observable TLA+ specs (`TypeOK`, `\* fetch:u32`) into Rust monitors checking full state transitions (catching forbidden transitions that invariant-only checkers like PObserve miss). Decomposes global checks into process-local sidecars (`Router.tla`) + out-of-band RocksDB batch validators (`PlacementStorage.tla`) (`raw/articles/2026-11-05-how-we-continuously-validate-formal-specifications-in-production.md`).

## Quantitative Benchmarks
- **Completeness monitor**: Monitors **billions of payloads/sec**, stores hundreds of millions of unique IDs/sec, detects incidents in **<1 minute** (`raw/articles/2026-07-01-how-we-measure-data-completeness-at-scale.md`).
- **`FETCh` overhead**: `Router.tla` sidecar uses **p90 ~2% CPU, <0.2% RAM** across thousands of pods; `PlacementStorage.tla` validates millions of placements in **~1 hour on 1 CPU** and uncovered a **<0.01%** conflicting-placement bug that would have crashed backfill recovery (`raw/articles/2026-11-05-how-we-continuously-validate-formal-specifications-in-production.md`).

## Tensions & Trade-offs
- **Model sync cost vs. drift (2024-11-20, 2026-11-05)**: Updating TLA+/SimPy for every routine PR is prohibitive; update models only on architectural shifts and use `FETCh` to catch implementation drift in production (`raw/articles/2024-11-20-how-we-use-formal-modeling-lightweight-simulations-and-chaos-testing-to-design-r.md`, `raw/articles/2026-11-05-how-we-continuously-validate-formal-specifications-in-production.md`).
