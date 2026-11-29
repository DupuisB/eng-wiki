---
topic: Kafka at Scale, Partition Placement, and Multi-Tenant Log Delivery
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2018-08-13-introducing-kafka-kit-tools-for-scaling-kafka.md
  - raw/articles/2025-02-19-achieving-relentless-kafka-reliability-at-scale-with-the-streaming-platform.md
  - raw/articles/2025-06-23-how-we-built-reliable-log-delivery-to-thousands-of-unpredictable-endpoints.md
---

# Kafka at Scale, Partition Placement, and Multi-Tenant Log Delivery

## Core Mechanisms

### 1. Partition Placement & Throttling (`Kafka-Kit`)
- **Capacity units**: Couple topics with dedicated broker pools sized by the ceiling of ingest rate, consumer network, or retention storage (`raw/articles/2018-08-13-introducing-kafka-kit-tools-for-scaling-kafka.md`).
- **`topicmappr` & `autothrottle`**: Replaces `kafka-reassign-partitions.sh` with rack-aware, minimal-movement placement (`count` with seeded tier-shuffling to prevent 3-broker ISR clustering, and `storage` bin-packing). `autothrottle` dynamically allocates spare network bandwidth to replication throttles (`raw/articles/2018-08-13-introducing-kafka-kit-tools-for-scaling-kafka.md`).

### 2. Multi-Cluster Streaming Control Plane (`libstreaming`)
- **Logical `Streams` + `Assigner`**: Decouples producers/consumers from static Kafka topics/clusters, enabling seconds-long live failovers across clusters/AZs. Replaces Kafka's timeout-based group coordinator with health/CPU-aware `Assigner`, QoS lanes + DLQs, and commit-metadata hijacking to compute wall-clock lag directly from `__consumer_offsets` (`raw/articles/2025-02-19-achieving-relentless-kafka-reliability-at-scale-with-the-streaming-platform.md`).
- **Unified Rust client (`libstreaming`)**: Replaces `rdkafka` + per-language wrappers to enforce decompressed batch limits (preventing **"Zstd bombs"** where highly compressible logs decompress to multi-GB batches and OOM-crash consumers) (`raw/articles/2025-02-19-achieving-relentless-kafka-reliability-at-scale-with-the-streaming-platform.md`).

### 3. Breaking FIFO Blocking via Object-Storage Slice Files
- **Stager $\rightarrow$ Planner $\rightarrow$ Shipper**: Instead of per-endpoint Kafka topics (hot partitions) or shared partitions (slow endpoint blocks all tenants), *Stager* groups logs into compressed per-destination **slice files** in object storage, records byte offsets in a metadata store, and commits Kafka offsets immediately. *Planner* schedules tasks; *Shipper* fetches via **byte-range reads**, prioritizing **live logs first** and throttling backfills with **AIMD** (`raw/articles/2025-06-23-how-we-built-reliable-log-delivery-to-thousands-of-unpredictable-endpoints.md`).

## Quantitative Benchmarks
- **`Kafka-Kit` `storage` strategy**: Cut instance count by **~50%** on a >100-machine topic (`raw/articles/2018-08-13-introducing-kafka-kit-tools-for-scaling-kafka.md`).
- **Streaming Platform scale**: **Hundreds of trillions of events/day**, **TB/sec**, hundreds of clusters, millions of partitions; failovers cut from **hours to seconds** (`raw/articles/2025-02-19-achieving-relentless-kafka-reliability-at-scale-with-the-streaming-platform.md`).
- **Log delivery**: Handles **GB/sec** across thousands of endpoints (preventing 36M-record 2-hour outage backlogs from DDoSing recovering endpoints) (`raw/articles/2025-06-23-how-we-built-reliable-log-delivery-to-thousands-of-unpredictable-endpoints.md`).

## Tensions & Trade-offs
- **Strict FIFO ordering vs. isolation/availability (2025-02-19, 2025-06-23)**: Dropping strict per-partition ordering in Kafka eliminates head-of-line blocking and enables multi-cluster failover + live-first log recovery, pushing ordering responsibility downstream (`raw/articles/2025-02-19-achieving-relentless-kafka-reliability-at-scale-with-the-streaming-platform.md`, `raw/articles/2025-06-23-how-we-built-reliable-log-delivery-to-thousands-of-unpredictable-endpoints.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Fault-Tolerant Batch Data Pipelines](../playbooks/fault-tolerant-batch-pipelines.md)
- [Husky Columnar Event Store Architecture](../concepts/husky-columnar-event-store.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
