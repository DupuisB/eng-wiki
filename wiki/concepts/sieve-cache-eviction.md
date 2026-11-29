---
topic: SIEVE Cache Eviction and Bélády's Anomaly
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2023-06-23-belady-s-anomaly-doesn-t-happen-often.md
  - raw/articles/2023-12-15-why-aren-t-we-sieve-ing.md
---

# SIEVE Cache Eviction and Bélády's Anomaly

Modern web/KV cache eviction prioritizes low read-time synchronization overhead alongside miss ratio (`raw/articles/2023-12-15-why-aren-t-we-sieve-ing.md`, `raw/articles/2023-06-23-belady-s-anomaly-doesn-t-happen-often.md`).

## SIEVE Algorithm (NSDI '24)
- **Mechanism**: Maintains a FIFO queue, a moving `hand` pointer, and a 1-bit `visited` flag per object (`raw/articles/2023-12-15-why-aren-t-we-sieve-ing.md`). On a cache hit, SIEVE only sets `obj.visited = true` (atomic bool write, **zero queue reordering**, eliminating LRU lock contention). On eviction, `hand` scans tail-to-head, clearing `visited` and skipping visited entries until evicting the first unvisited item (`raw/articles/2023-12-15-why-aren-t-we-sieve-ing.md`).
- **Benchmarks**: Achieved lower miss ratios than 9 SOTA algorithms on **>45%** of 1,559 traces (next best won 15%) (`raw/articles/2023-12-15-why-aren-t-we-sieve-ing.md`).
- **Scan Resistance & `SIEVE-k` Trade-off**: SIEVE is not scan-resistant. Testing `SIEVE-k` (saturating counter) in `libCacheSim` beat `SIEVE-1` on synthetic Zipf + linear scans at 16 MiB, but performed **worse across the board on web KV traces** and mixed on block workloads (`raw/articles/2023-12-15-why-aren-t-we-sieve-ing.md`).
- **Implementation**: Copying the tail entry into the evicted slot preserves SIEVE's new-left-of-hand / old-right-of-hand invariant inside a fixed circular array without linked-list pointers (`raw/articles/2023-12-15-why-aren-t-we-sieve-ing.md`).

## Bélády's Anomaly in Practice
- Non-stack policies (FIFO, LFU, ARC) can suffer worse hit rates when capacity grows from $N$ to $N+1$, unlike LRU (`raw/articles/2023-06-23-belady-s-anomaly-doesn-t-happen-often.md`).
- Simulations at worst-case cardinality ($N+2$ unique pages) show Bélády's anomaly in **<0.175%** of uniform random sequences (and rarer under Zipf). LFU *does* exhibit it, and **ARC** exhibits a higher anomaly rate than FIFO (`raw/articles/2023-06-23-belady-s-anomaly-doesn-t-happen-often.md`). FIFO's low synchronization cost generally outweighs this rare anomaly in multi-tenant caches.

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Database Locality and Key Design](../concepts/database-locality-and-key-design.md)
- [Metastable Failures in Distributed Systems](../concepts/metastable-failures-in-distributed-systems.md)
