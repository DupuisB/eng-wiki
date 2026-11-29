---
topic: Timeseries Indexing, Storage, and Stream Aggregation
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-06-28-timeseries-indexing-at-scale.md
  - raw/articles/2025-08-04-evolving-our-real-time-timeseries-storage-again-built-in-rust-for-performance-at.md
  - raw/articles/2025-08-12-scaling-down-to-speed-up-how-we-improved-efficiency-of-live-process-metrics-by-1.md
  - raw/articles/2026-11-17-how-we-scaled-metrics-aggregation-by-moving-durable-state-into-storage.md
---

# Timeseries Indexing, Storage, and Stream Aggregation

## Core Mechanisms

### 1. Unconditional Inverted Index + Intranode Sharding (Rust)
- **Eliminating full-scan fallbacks**: Replaced selective materialized indexes (Go + SQLite + RocksDB, which timed out on cache-miss full scans) with an **unconditional inverted index** indexing every `(metric;tag) -> [ts_ids]` in Rust + RocksDB, hashed across **8 isolated RocksDB shards** on 32-core nodes (`raw/articles/2024-06-28-timeseries-indexing-at-scale.md`).

### 2. Shard-per-Core Rust LSM Engine (`RTDB / Monocle`)
- **Zero-lock write path**: 24 of 32 cores run single-threaded Tokio storage shards owning private memtables, SST files, and tiered compaction (with Bloom filters + min/max timestamps), fed by `tachyonix` MPSC channels (`raw/articles/2025-08-04-evolving-our-real-time-timeseries-storage-again-built-in-rust-for-performance-at.md`).
- **Shared radix-tree DDSketch buffer**: Per-worker DDSketch buffers would need **~2,100 GiB**; a shared buffer with inline 4-bin storage (~75% of sketches) + 4-level radix tree + `u32` $\rightarrow$ `u64` overflow promotion boosted aggregation throughput **~70%** (`raw/articles/2025-08-04-evolving-our-real-time-timeseries-storage-again-built-in-rust-for-performance-at.md`).

### 3. Moving Durable Stream State into Storage (Gen 3 Aggregation)
- **Gen 1** (static partitions + local RocksDB, ~1.5h manual splits) and **Gen 2** (dynamic `CooperativeStickyAssignor` + incremental blob SSTables, bottlenecked on multi-node backfill state recovery) were replaced by **Gen 3**: streaming performs *best-effort* 10s-window aggregation and forwards late/backfill data as **partial aggregates** to timeseries storage, which deduplicates and merges on read/compaction. Operators can reset consumers straight to the live edge during incidents (`raw/articles/2026-11-17-how-we-scaled-metrics-aggregation-by-moving-durable-state-into-storage.md`).
- **Demand-driven live telemetry**: Host-subscription TTLs (max 50 hosts in view) activate 2s process-metric collection only for actively viewed hosts (`raw/articles/2025-08-12-scaling-down-to-speed-up-how-we-improved-efficiency-of-live-process-metrics-by-1.md`).

## Quantitative Benchmarks
- **Rust inverted index**: **6×** faster CPU ops, **20×** higher cardinality, **99%** fewer timeouts, **~50%** cheaper; Rust `BinaryHeap` k-way merge **33 ms** vs. Go `container/heap` **101 ms** (3× slower; Go spent ~30% CPU on GC) (`raw/articles/2024-06-28-timeseries-indexing-at-scale.md`).
- **Monocle (RTDB Gen 6)**: **60×** faster ingestion, **5×** faster high-cardinality queries, **2×** more cost-efficient (`raw/articles/2025-08-04-evolving-our-real-time-timeseries-storage-again-built-in-rust-for-performance-at.md`).
- **Host-subscription live metrics**: Cut peak volume **100×** (`500k` $\rightarrow$ `5k` msg/s) and scaled down live servers **98%** (**>600 cores**, **>1 TiB RAM** saved) (`raw/articles/2025-08-12-scaling-down-to-speed-up-how-we-improved-efficiency-of-live-process-metrics-by-1.md`).

## Tensions & Trade-offs
- **Write amplification vs. CPU/predictability (2024-06-28)**: Unconditional indexing writes >10× more `ts_id` entries to disk, worthwhile because the service was strictly CPU-bound and disk was underutilized (`raw/articles/2024-06-28-timeseries-indexing-at-scale.md`).
- **Storage reconciliation vs. streaming state (2026-11-17)**: Gen 3 eliminates stateful stream-recovery bottlenecks only if downstream storage already supports out-of-order partial-aggregate merging (`raw/articles/2026-11-17-how-we-scaled-metrics-aggregation-by-moving-durable-state-into-storage.md`).

## Related Pages
- [Guide: Runtimes, Hardware Performance, & Observability](../guides/systems-performance-and-observability.md)
- [Husky Columnar Event Store Architecture](../concepts/husky-columnar-event-store.md)
- [Rust Systems Engineering, Thread-per-Core, and Edge Workloads](../concepts/rust-systems-and-edge-workloads.md)
- [Observability Statistics, Algorithmic Alerting, and Semantic Translation](../concepts/observability-statistics-and-semantics.md)
