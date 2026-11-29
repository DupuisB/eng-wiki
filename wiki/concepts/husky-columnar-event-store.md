---
topic: Husky Columnar Event Store Architecture
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2022-05-17-introducing-husky-datadogs-third-generation-event-store.md
  - raw/articles/2023-02-22-husky-exactly-once-ingestion-and-multi-tenancy-at-scale.md
  - raw/articles/2025-01-29-husky-efficient-compaction-at-datadog-scale.md
  - raw/articles/2025-10-01-inside-huskys-query-engine-real-time-access-to-100-trillion-events.md
---

# Husky Columnar Event Store Architecture

Husky is Datadog's third-generation schemaless columnar event store (Logs, NPM, RUM, Profiles) built on commodity object storage (S3) and **FoundationDB** (for strictly serializable metadata transactions), decoupling compute from storage across **100+ trillion events/day** (`raw/articles/2022-05-17-introducing-husky-datadogs-third-generation-event-store.md`, `raw/articles/2025-10-01-inside-huskys-query-engine-real-time-access-to-100-trillion-events.md`).

## Core Mechanisms

### 1. Unbundled Roles & Exactly-Once Ingestion
- **Writers, Compactors, Readers**: Stateless Writers buffer Kafka events and upload custom columnar fragments (hundreds of thousands of sparse columns) to S3, committing visibility atomically in FoundationDB. Readers never contact Writers (`raw/articles/2022-05-17-introducing-husky-datadogs-third-generation-event-store.md`).
- **Deterministic shard routing + OCC dedup**: `Shard Router` maps `(tenant_id, event_id, timestamp)` to time-bounded shard placements (allocated via salted consistent hashing on byte throughput). Writers store event IDs in per-shard Husky ID tables and commit data + IDs in the **same atomic FoundationDB transaction** with versioned optimistic concurrency control (`raw/articles/2023-02-22-husky-exactly-once-ingestion-and-multi-tenancy-at-scale.md`).

### 2. Streaming Compaction & FSA Pruning
- **Streaming k-way merge**: Reads sorting columns first, then streams non-sorting columns one adaptive row group at a time (`<1` CPU RAM, `1 GET`/input). Lazy size-tiering waits for dozens of fragments before merging; best-effort LSM locality compaction merges overlapping lexical ranges (`raw/articles/2025-01-29-husky-efficient-compaction-at-datadog-scale.md`).
- **FSA regex pruning**: Builds a trimmed finite-state automaton (superset regex, zero false negatives) per sort column in metadata to prune values inside `[min, max]` (`raw/articles/2025-01-29-husky-efficient-compaction-at-datadog-scale.md`).

### 3. Multi-Layer Query Pruning & Caching
- **Immutable caches**: Fragment immutability eliminates cache invalidation across Result Cache (**~80%** hit rate), RocksDB Blob Range Cache (**~70%** hit rate, bypassed on disk throttling), and Predicate Bitset Cache (**~3%** hit rate, **10×** CPU ROI) (`raw/articles/2025-10-01-inside-huskys-query-engine-real-time-access-to-100-trillion-events.md`).
- **Shuffle sharding + streaming partial results**: Isolates noisy neighbors and returns partial aggregates without OOM buffering (`raw/articles/2025-10-01-inside-huskys-query-engine-real-time-access-to-100-trillion-events.md`).

## Quantitative Benchmarks
- **Pruning funnel (per 1,000 queries)**: `300` pruned at metadata (FSA regexes), `560` hit result cache, `78` pruned by column min/max, `28` pruned by posting lists/predicate cache $\rightarrow$ **only 34 (3.4%) scan fragment data** (**4 (0.4%) hit blob storage**); averages **0.6%** of data scanned (`raw/articles/2025-10-01-inside-huskys-query-engine-real-time-access-to-100-trillion-events.md`).
- **Compaction impact**: Lazy batching cut CPU/S3 API costs by **10×**; locality compaction cut query worker pool spend by **30%** (`raw/articles/2025-01-29-husky-efficient-compaction-at-datadog-scale.md`).
- **Tail latency**: `p95`/`p99`/`max` latencies dropped by seconds/tens/hundreds of seconds vs. Gen 2, while median latency rose a few hundred ms due to S3 floor (`raw/articles/2022-05-17-introducing-husky-datadogs-third-generation-event-store.md`).

## Tensions & Trade-offs
- **Median vs. tail latency (2022-05-17)**: Remote object storage raises median latency slightly (+few hundred ms) vs. local SSDs, in exchange for massive tail-latency drops and elastic Reader scaling (`raw/articles/2022-05-17-introducing-husky-datadogs-third-generation-event-store.md`).
- **Write-time dedup vs. compaction dedup (2023-02-22)**: Write-time OCC dedup adds Writer complexity, chosen because observability write volume dwarfs query volume (`raw/articles/2023-02-22-husky-exactly-once-ingestion-and-multi-tenancy-at-scale.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Timeseries Indexing, Storage, and Stream Aggregation](../concepts/timeseries-and-stream-aggregation.md)
- [Kafka at Scale, Partition Placement, and Multi-Tenant Log Delivery](../concepts/kafka-at-scale-and-log-delivery.md)
- [Object-Storage Block Devices (SBD vs. JuiceFS)](../concepts/object-storage-block-devices.md)
- [Distributed Query Execution and Join Cost Models](../concepts/distributed-query-execution.md)
