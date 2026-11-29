---
topic: Static-Stability Configuration Distribution
confidence: medium
last_verified: 2026-11-29
sources:
  - raw/articles/2025-06-17-how-we-scaled-fast-reliable-configuration-distribution-to-thousands-of-workload.md
---

# Static-Stability Configuration Distribution

## Core Mechanism (`context-publisher`)
- For small (MBs), slow-moving (thousands of edits/day) metadata, embed a mutable local **RocksDB** in every container fed by two always-exercised paths: (1) **~10-min** full RocksDB snapshot blobs in S3 (required at startup) + (2) real-time Kafka updates (`<1 ms` local reads, `<1%` publisher overhead, zero runtime DB dependency) (`raw/articles/2025-06-17-how-we-scaled-fast-reliable-configuration-distribution-to-thousands-of-workload.md`).

## Tensions & Trade-offs
- **Always-exercised dual paths vs. bimodal fallbacks (2025-06-17)**: Untested "fall back to central DB" paths DDoS the DB during outages; S3 + Kafka dual paths stay continuously tested (`raw/articles/2025-06-17-how-we-scaled-fast-reliable-configuration-distribution-to-thousands-of-workload.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
- [Journal Composition and Leader Fencing](../concepts/journal-composition-and-fencing.md)
