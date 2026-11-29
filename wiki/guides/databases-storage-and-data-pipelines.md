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

For decades, building a database meant bolting query parsing, transaction locking, caching, and disk durability together into one tightly coupled binary. Whenever you wanted to scale reads, survive a zone outage, or upgrade storage, you fought the whole monolith at once.

Over the last few years, high-scale storage systems have quietly converged on a much cleaner mental model: **separate stateless compute from a durable replicated log, and lean on cheap object storage for bulk state.** Once you see that disaggregation pattern—whether in active-active OLTP, columnar observability stores, or single-file SQLite replication—dozens of seemingly different architectures suddenly look like cousins. *(Sources: `raw/articles/2024-04-25-memorydb-speed-durability-and-composition.md`, `raw/articles/2024-12-03-dsql-vignette-aurora-dsql-and-a-personal-story.md`.)*

## Scaling Databases by Removing Coordination

Why is scaling a database so much harder than scaling a stateless web tier? Because transactions force nodes to agree. Every extra round-trip of cross-node coordination shrinks your throughput ceiling and magnifies skew when one hot key gets hammered.

[Database Scalability, Coordination Avoidance, and Sharding](../concepts/database-scalability-and-sharding.md) lays out that coordination spectrum clearly—from embarrassingly parallel single-key operations to the cliff where distributed two-phase commit stalls under contention. One of the biggest levers in that spectrum is isolation level. Many teams assume they need full Serializability everywhere, without realizing that tracking read sets across nodes scales poorly, whereas strong Snapshot Isolation only checks write-write conflicts and can be patched surgically with `FOR UPDATE` where read-only anomalies actually matter. That trade-off is explained in [Snapshot Isolation vs. Serializability](../concepts/snapshot-isolation-vs-serializability.md). *(Sources: `raw/articles/2021-01-22-the-fundamental-mechanism-of-scaling.md`, `raw/articles/2024-01-23-pat-s-big-deal-and-transaction-coordination.md`.)*

Putting disaggregation and coordination avoidance together gives you modern journal-based architectures. [Journal Composition and Leader Fencing](../concepts/journal-composition-and-fencing.md) shows how extracting a multi-AZ replicated log lets systems like MemoryDB and Lambda separate durability from in-memory serving while fencing stale leaders cleanly. [Aurora DSQL Architecture](../concepts/aurora-dsql-architecture.md) pushes that idea all the way to active-active SQL: Firecracker query processors, bounded physical clocks, optimistic adjudicators, and a multi-region Journal working as independent pieces.

Of course, most of us do not start from a blank whiteboard—we inherit a massive shared monolith database that everyone writes to. If you need to unwind one live without taking an outage, [Splitting Shared Monolith Databases at Scale](../playbooks/splitting-shared-databases.md) walks through the three-phase logical, proxy, and physical cutover playbook, pairing nicely with practical operational traps in [PostgreSQL Internals, High Availability, Replication, and CDC](../concepts/postgresql-internals-ha-and-cdc.md). *(Source: `raw/articles/2025-06-17-breaking-up-a-monolith-how-were-unwinding-a-shared-database-at-scale.md`.)*

## Locality, Caching, and Object-Storage Virtualization

Even with a clean distributed architecture, physical layout still decides whether your database flies or thrashes. Random UUID primary keys scatter inserts across every B-tree page and blow out buffer pools, yet purely monotonic timestamps create hot-shard cliffs on distributed range partitions. [Database Locality and Key Design](../concepts/database-locality-and-key-design.md) explains why temporal-spatial locality works and how a keyed-hash `UUIDv7` gets the best of both worlds. Right alongside key layout sits cache eviction: [SIEVE Cache Eviction and Bélády's Anomaly](../concepts/sieve-cache-eviction.md) shows why a remarkably simple FIFO-with-visited-bit design beats heavier LRU structures without pointer-reordering lock contention. *(Source: `raw/articles/2025-10-05-locality-and-temporal-spatial-hypothesis.md`.)*

Meanwhile, object storage like S3 has quietly become the foundation for engines that never used to belong there. Three pages in this wiki capture how teams make object storage feel fast and safe:
- [Husky Columnar Event Store Architecture](../concepts/husky-columnar-event-store.md) separates S3 columnar files from a FoundationDB metadata tier so massive log queries prune away over 99% of data before scanning. *(Source: `raw/articles/2022-05-17-introducing-husky-datadogs-third-generation-event-store.md`.)*
- [SQLite LTX Replication and Object-Storage VFS](../concepts/sqlite-ltx-replication-and-pitr.md) turns embedded SQLite into a continuously replicated, point-in-time-recoverable database backed directly by S3 conditional-write leases.
- [Object-Storage Block Devices (SBD vs. JuiceFS)](../concepts/object-storage-block-devices.md) shares a hard-won lesson from split-brain metadata outages: trading multi-writer POSIX complexity for a single-source-of-truth block device over object storage makes crash recovery dramatically simpler. *(Source: `raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md`.)*

## Beneath the Filesystem: Hardware IO and Parallel SSDs

Sooner or later, a storage mystery forces you down to the Linux block layer—and the classic tools can actively lie to you. Metrics like `iostat`'s `%util` were invented for spinning disks that handled one request at a time; on a modern NVMe SSD with deep parallel queues, a drive can report 100% utilization while barely breaking a sweat, or hide a one-second stall inside a calm-looking average.

[Storage Hardware Scaling, SSD Parallelism, and IO Sweet Spots](../concepts/storage-hardware-scaling-and-io.md) resets your intuition around modern flash parallelism and IO request sizes. When you actually have to catch a live storage stall in production, follow [Linux Block IO Tail-Latency Tracing with blktrace](../playbooks/linux-block-io-tracing-blktrace.md) to inspect where requests sit between queue insertion and device completion.

## Moving Data Reliably: Streams, Batches, and Discovery

Data rarely stays inside one database. Moving high-volume event streams without letting one noisy tenant stall everyone else is the heart of [Kafka at Scale, Partition Placement, and Multi-Tenant Log Delivery](../concepts/kafka-at-scale-and-log-delivery.md), which covers balanced partition placement and breaking strict FIFO head-of-line blocking with object-storage slice files.

Downstream, batch pipelines fail in quiet, infuriating ways—duplicate backfills, jobs running a day late because of Airflow's period-end execution dates, or shared clusters tipping over from one bad query. [Fault-Tolerant Batch Data Pipelines](../playbooks/fault-tolerant-batch-pipelines.md) shows how ephemeral per-pipeline clusters, S3 checkpointing, and swim lanes keep batch jobs boring and repeatable. As datasets multiply across teams, finding trustworthy tables becomes its own challenge—explored in [Data Discovery Platforms and Metadata Catalogs](../concepts/data-discovery-and-metadata-catalogs.md). And for lightweight, interactive exploration over SQLite and Arrow streams (complete with agent hooks), check out [Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks](../playbooks/datasette-and-streaming-analytics-tools.md).

## Where This Track Connects Next

For the distributed theory underneath consensus logs and isolation trade-offs, pair this guide with [Distributed Consistency and Tradeoff Models](../concepts/distributed-consistency-and-tradeoff-models.md) and [Distributed Coordination Bounds and Physical Clocks](../concepts/distributed-coordination-bounds-and-leases.md) in the [Distributed Systems Guide](distributed-systems-and-resilience.md). If you are building real-time metrics storage or ML training datasets on top of these storage primitives, continue to [Timeseries Indexing, Storage, and Stream Aggregation](../concepts/timeseries-and-stream-aggregation.md) and [ML Feature Stores and Point-in-Time Correctness](../concepts/ml-feature-stores.md).
