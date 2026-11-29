---
topic: "Guide: Databases, Storage Engines, & Data Pipelines"
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2021-01-22-the-fundamental-mechanism-of-scaling.md
  - raw/articles/2022-05-17-introducing-husky-datadogs-third-generation-event-store.md
  - raw/articles/2024-01-23-pat-s-big-deal-and-transaction-coordination.md
  - raw/articles/2024-04-25-memorydb-speed-durability-and-composition.md
  - raw/articles/2024-12-03-dsql-vignette-aurora-dsql-and-a-personal-story.md
  - raw/articles/2025-06-17-breaking-up-a-monolith-how-were-unwinding-a-shared-database-at-scale.md
  - raw/articles/2025-10-05-locality-and-temporal-spatial-hypothesis.md
  - raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md
---

# Guide: Databases, Storage Engines, & Data Pipelines

Modern high-scale storage converges on a single architectural pattern: **unbundle stateless compute, durable consensus logs, and cheap object storage**, while respecting physical locality, isolation-level coordination costs, and hardware IO parallelism (`raw/articles/2024-04-25-memorydb-speed-durability-and-composition.md`, `raw/articles/2024-12-03-dsql-vignette-aurora-dsql-and-a-personal-story.md`).

## Recurring Invariants

1. **Journal & Object-Storage Disaggregation**: Composing services around a durable replicated Journal (DSQL, MemoryDB) or object storage + metadata coordinator (Husky, Litestream LTX, `sbd`) decouples durability from compute scaling and simplifies failover (`raw/articles/2022-05-17-introducing-husky-datadogs-third-generation-event-store.md`, `raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md`).
2. **Coordinate Only on Write-Write Conflicts When Possible**: Snapshot Isolation scales with $O(1)$ write-set checks whereas full Serializability adds $O(N)$ read-set tracking; surgical `FOR UPDATE` locks close read-only anomalies without paying global serialization overhead (`raw/articles/2024-01-23-pat-s-big-deal-and-transaction-coordination.md`).
3. **Key Locality and Caching Govern Real-World Throughput**: Random keys thrash B-trees and caches; keyed-hash `UUIDv7` preserves temporal-spatial locality while avoiding hot-shard cliffs, and zero-reorder SIEVE eviction outperforms complex LRU variants (`raw/articles/2025-10-05-locality-and-temporal-spatial-hypothesis.md`).
4. **Never Trust Averaged IO Metrics on Parallel SSDs**: `iostat` `%util` and `svctm` mislead on NVMe/parallel queues; trace individual `Q2C`/`D2C` latencies with `blktrace` to expose tail stalls.

## Curated Reading Path

### 1. Distributed Transactions, Scaling, & Disaggregated Architecture
Understand why modern OLTP systems split query processors, adjudicators, and logs:
- [Database Scalability, Coordination Avoidance, and Sharding](../concepts/database-scalability-and-sharding.md) — 4-tier coordination spectrum, 2PC $s/k$ cliff, Zipf skew, and $\sim\sqrt{N}$ multi-tenancy (`raw/articles/2021-01-22-the-fundamental-mechanism-of-scaling.md`).
- [Snapshot Isolation vs. Serializability](../concepts/snapshot-isolation-vs-serializability.md) — $O(1)$ write-write vs. $O(N)$ read-set coordination, Fekete's read-only anomaly, and `FOR UPDATE` mitigations.
- [Journal Composition and Leader Fencing](../concepts/journal-composition-and-fencing.md) — Decoupling MemoryDB and Lambda Worker Manager via multi-AZ Journals and fenced `leader_uuid` writes.
- [Aurora DSQL Architecture](../concepts/aurora-dsql-architecture.md) — Active-active Firecracker QPs, EC2 physical clocks, OCC adjudicators, and multi-region Journal.
- [Database Locality and Key Design](../concepts/database-locality-and-key-design.md) — Temporal-spatial locality, forward/reverse scan asymmetry, and keyed-hash `UUIDv7`.
- [Splitting Shared Monolith Databases at Scale](../playbooks/splitting-shared-databases.md) — Three-phase logical/proxy/physical database splits with <5 s downtime (`raw/articles/2025-06-17-breaking-up-a-monolith-how-were-unwinding-a-shared-database-at-scale.md`).

### 2. Core Engines, Object-Storage Virtualization, & Caching
Deep dives into PostgreSQL, SQLite-over-S3, columnar stores, block devices, and eviction:
- [PostgreSQL Internals, High Availability, Replication, and CDC](../concepts/postgresql-internals-ha-and-cdc.md) — Patroni HA, PG 19 `WAIT FOR LSN`, no-op upsert WAL traps, Debezium+Temporal CDC, and Aurora Serverless V2.
- [SQLite LTX Replication and Object-Storage VFS](../concepts/sqlite-ltx-replication-and-pitr.md) — Litestream LTX hierarchical compaction, CASAAS S3 conditional-write leases, and `LiteVFS`.
- [Object-Storage Block Devices (SBD vs. JuiceFS)](../concepts/object-storage-block-devices.md) — Why multi-ledger split-brain drove the shift to single-source-of-truth NBD over object storage.
- [Husky Columnar Event Store Architecture](../concepts/husky-columnar-event-store.md) — Unbundled S3+FoundationDB event store with OCC dedup, streaming k-way compaction, and 0.6% scan funnel.
- [SIEVE Cache Eviction and Bélády's Anomaly](../concepts/sieve-cache-eviction.md) — FIFO+hand+visited zero-reorder eviction, `SIEVE-k` scan resistance, and Bélády's anomaly rarity.

### 3. Hardware Storage IO, Streaming Logs, & Data Pipelines
From raw SSD queues up through Kafka, batch orchestration, and interactive analytics:
- [Storage Hardware Scaling, SSD Parallelism, and IO Sweet Spots](../concepts/storage-hardware-scaling-and-io.md) — Patterson's Law, the 30-second Five-Minute Rule, `iostat` traps, and 32 kB / 8 kB IO sweet spots.
- [Linux Block IO Tail-Latency Tracing with blktrace](../playbooks/linux-block-io-tracing-blktrace.md) — Using `blktrace`/`blkparse`/`btt` (`Q2C` vs. `D2C`) to catch multi-second disk stalls.
- [Kafka at Scale, Partition Placement, and Multi-Tenant Log Delivery](../concepts/kafka-at-scale-and-log-delivery.md) — `Kafka-Kit` placement, `libstreaming` multi-cluster control planes, and object-storage slice files.
- [Fault-Tolerant Batch Data Pipelines](../playbooks/fault-tolerant-batch-pipelines.md) — Ephemeral clusters, S3 checkpointing, Airflow period-end semantics, and swim-lane isolation.
- [Data Discovery Platforms and Metadata Catalogs](../concepts/data-discovery-and-metadata-catalogs.md) — Query-log usage ranking and OSS trade-offs (`DataHub`, `Amundsen`, `Metacat`, `Marquez`, `Atlas`).
- [Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks](../playbooks/datasette-and-streaming-analytics-tools.md) — Arrow IPC streaming, SQL-aggregated D3 charts, and `datasette-agent` hooks.

### 4. Cross-Domain Bridges
- **Distributed Systems**: Pair storage isolation with [Distributed Consistency and Tradeoff Models](../concepts/distributed-consistency-and-tradeoff-models.md) and [Distributed Coordination Bounds](../concepts/distributed-coordination-bounds-and-leases.md).
- **Observability & ML**: Pair columnar/log stores with [Timeseries Indexing and Stream Aggregation](../concepts/timeseries-and-stream-aggregation.md) and [ML Feature Stores](../concepts/ml-feature-stores.md).

## Key Tensions & Trade-offs
- **Single-Ledger Simplicity vs. POSIX Richness (2026-11-29)**: Object-storage block devices (`sbd`) trade shared multi-writer POSIX semantics for crash-safe single-source-of-truth leases after JuiceFS multi-ledger split-brain outages (`raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md`).
- **Temporal Locality vs. Write Hotspots (2026-11-29)**: Pure monotonic keys (`UUIDv7`) maximize B-tree cache locality on single nodes but create hot range-shard cliffs in distributed KV stores unless salted with a keyed hash prefix (`raw/articles/2025-10-05-locality-and-temporal-spatial-hypothesis.md`).
