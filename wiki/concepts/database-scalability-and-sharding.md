---
topic: Database Scalability, Coordination Avoidance, and Sharding
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2021-01-22-the-fundamental-mechanism-of-scaling.md
  - raw/articles/2022-07-12-the-dynamodb-paper.md
  - raw/articles/2022-10-04-atomic-commitment-the-unscalability-protocol.md
  - raw/articles/2023-01-30-nosql-the-baby-and-the-bathwater.md
  - raw/articles/2023-02-07-hot-keys-scalability-and-the-zipf-distribution.md
  - raw/articles/2023-03-07-false-sharing-versus-perfect-placement.md
  - raw/articles/2023-03-23-surprising-scalability-of-multitenancy.md
  - raw/articles/2024-01-18-what-is-scalability-anyway.md
  - raw/articles/2024-02-12-better-benchmarks-through-graphs.md
  - raw/articles/2026-11-18-traffic-mix-matters.md
---

# Database Scalability, Coordination Avoidance, and Sharding

Database scalability is bounded by **coordination** (cross-shard, reader-writer) and **workload skew**, not local per-row CPU work (`raw/articles/2021-01-22-the-fundamental-mechanism-of-scaling.md`, `raw/articles/2023-01-30-nosql-the-baby-and-the-bathwater.md`). Economically, a system is scalable in the range where marginal cost per unit of work is approximately constant (`raw/articles/2024-01-18-what-is-scalability-anyway.md`).

## Coordination Spectrum & 2PC Scaling Cliffs
- **4-Tier Coordination Spectrum** (`raw/articles/2021-01-22-the-fundamental-mechanism-of-scaling.md`): (1) *Coordinated* (Paxos/Raft: $O(N \cdot W)$), (2) *Data-dependent* (2PC cross-shard: $O(W)$ to $O(N \cdot W)$), (3) *Leveraged* (coordinate only on failover/rebalance; $O(W)$ happy path, bimodal failure risk), (4) *Uncoordinated* ($O(W/N)$ per node).
- **2PC Unscalability Bound**: For $s$ shards and $N$ uniform rows per transaction, mean shards touched is $k = s(1 - ((s-1)/s)^N)$, capping $\text{Max TPS} \propto s/k$ (`raw/articles/2022-10-04-atomic-commitment-the-unscalability-protocol.md`). At $N = 10$, $s = 2$ yields **+0.1%** throughput and $s = 10$ yields only **1.54×** single-node capacity; under Poisson overload, contention aborts drop sharded goodput below single-node until $s = 6$ (`raw/articles/2022-10-04-atomic-commitment-the-unscalability-protocol.md`).
- **NoSQL Realities**: Unique keys / `AUTO_INCREMENT` sequences serialize writes; secondary indexes introduce cardinality-driven write skew (`raw/articles/2023-01-30-nosql-the-baby-and-the-bathwater.md`).

## Hot Keys, False Sharing, and Traffic Mix
- **Zipf Ceilings**: Under US baby-name frequencies (top key ~1%), errors start at **~50 nodes** (half the 100-shard limit) from arrival bursts (`raw/articles/2023-02-07-hot-keys-scalability-and-the-zipf-distribution.md`). For Zipf $s > 1$, even infinite cardinality hits a hard ceiling $\propto \zeta(s)$ (`raw/articles/2023-02-07-hot-keys-scalability-and-the-zipf-distribution.md`).
- **False Sharing**: In 50,000-run Zipf simulations (10,000 keys), the hottest shard in a 10-shard split absorbs **>40%** of traffic (vs. 10% ideal) (`raw/articles/2023-03-07-false-sharing-versus-perfect-placement.md`).
- **Opposite Skew Effects & Benchmark Traps**: Higher Zipf skew *degrades* lock-contended DBs but *improves* LRU-cached DBs (`raw/articles/2026-11-18-traffic-mix-matters.md`). `TPC-C` `neworder` has 10 disjoint warehouse islands, masking real contention; Watts-Strogatz-Zipf transaction graphs expose it (`raw/articles/2024-02-12-better-benchmarks-through-graphs.md`).

## Multi-Tenancy & DynamoDB Lessons
- **Multi-Tenancy**: Mixing $N$ uncorrelated workloads reduces peak-to-average provisioning by **$\sim\sqrt{N}$** (`raw/articles/2023-03-23-surprising-scalability-of-multitenancy.md`).
- **DynamoDB (Prime Day 2021: 89.2M req/s)**: Static partition-split throughput allocation throttled hot sub-partitions; cold router caches (normally 99.75% hit rate) caused **400× metadata amplification**, fixed via distributed `MemDS` constant-work caching (`raw/articles/2022-07-12-the-dynamodb-paper.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Database Locality and Key Design](../concepts/database-locality-and-key-design.md)
- [Snapshot Isolation vs. Serializability](../concepts/snapshot-isolation-vs-serializability.md)
- [Splitting Shared Monolith Databases at Scale](../playbooks/splitting-shared-databases.md)
- [Distributed Coordination Bounds and Physical Clocks](../concepts/distributed-coordination-bounds-and-leases.md)
