---
topic: Database Locality and Key Design
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2025-10-05-locality-and-temporal-spatial-hypothesis.md
  - raw/articles/2025-10-22-fixing-uuidv7-for-database-use-cases.md
---

# Database Locality and Key Design

Primary key ordering determines B-tree insert locality, cache efficiency, write-time latch contention, and scan performance (`raw/articles/2025-10-05-locality-and-temporal-spatial-hypothesis.md`, `raw/articles/2025-10-22-fixing-uuidv7-for-database-use-cases.md`).

## Temporal-Spatial Locality & Scan Asymmetry
- **Temporal-Spatial Hypothesis**: Data written nearby in time ($\omega_i$ ordered by write time $K^W$) exhibits correlated read probability $P_r(\omega_i) \sim P_r(\omega_{i\pm j})$—strongly in streaming/time-series workloads and weakly in OLTP (where recent keys are hotter) (`raw/articles/2025-10-05-locality-and-temporal-spatial-hypothesis.md`).
- **Forward vs. Reverse Scan Asymmetry**: OS/PostgreSQL 18 async IO read-ahead prefetches *forward* in files, not backward; reverse index scans (`ORDER BY id DESC`) block on IO and underperform forward scans (`raw/articles/2025-10-05-locality-and-temporal-spatial-hypothesis.md`).

## Surrogate Key Trade-offs (`SERIAL` vs. `UUIDv4` vs. Keyed `UUIDv7`)
- **Monotonic `SERIAL` / `AUTO_INCREMENT`**: Maximizes B-tree right-edge locality, but creates write-time hot spots and latch/sequence contention in distributed DBs, forcing weakened sequence visibility (`nextval` / `CACHE`) (`raw/articles/2025-10-05-locality-and-temporal-spatial-hypothesis.md`).
- **Random `UUIDv4`**: Eliminates write hot spots across hash-partitioned shards, but destroys spatial locality, shrinks effective buffer-pool hit rates, and requires secondary timestamp indexes for range queries (`raw/articles/2025-10-05-locality-and-temporal-spatial-hypothesis.md`).
- **RFC 9562 `UUIDv7`**: Gives $\ge 1$ order of magnitude faster inserts than `UUIDv4` via time-ordered prefixes, but leaks server timestamps, reduces entropy, and correlates failure/hot-key boundaries across regions (`raw/articles/2025-10-22-fixing-uuidv7-for-database-use-cases.md`).
- **Keyed-Hash `UUIDv7` Fix**: Replace `unix_ts_ms` with `unix_ts_ms ^ H(id, unix_ts_ms >> N)` where `H` is a keyed hash (e.g., HMAC), `id` is an isolation scope (tenant, cluster, AZ), and $2^N$ ms is the locality window (`N >= 12`, ~4 s, preserves full B-tree cache/insert locality while restoring leading entropy and breaking cross-scope correlation) (`raw/articles/2025-10-22-fixing-uuidv7-for-database-use-cases.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Database Scalability, Coordination Avoidance, and Sharding](../concepts/database-scalability-and-sharding.md)
- [SIEVE Cache Eviction and Bélády's Anomaly](../concepts/sieve-cache-eviction.md)
- [Storage Hardware Scaling, SSD Parallelism, and IO Sweet Spots](../concepts/storage-hardware-scaling-and-io.md)
