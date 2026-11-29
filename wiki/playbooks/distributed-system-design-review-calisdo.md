---
topic: Distributed System Design Review (CALISDO & Logical Redundancy)
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2015-06-20-calisdo-threat-modeling-for-distributed-designs.md
  - raw/articles/2021-04-14-redundant-against-what.md
---

# Distributed System Design Review (CALISDO & Logical Redundancy)

Structured design reviews prevent correlated, operational, and logical single points of failure before implementation (`raw/articles/2015-06-20-calisdo-threat-modeling-for-distributed-designs.md`, `raw/articles/2021-04-14-redundant-against-what.md`).

## The CALISDO Review Checklist
Modeled after STRIDE/DREAD (`raw/articles/2015-06-20-calisdo-threat-modeling-for-distributed-designs.md`):
- **C — Consistency**: Client-visible guarantees, concurrent updates, visibility of aborted/rolled-back transactions.
- **A — Availability**: CAP/PACELC tradeoffs, failover, infrastructure diversity, load balancing.
- **L — Latency**: Degraded-path latency under failed dependencies and packet loss.
- **I — Integrity**: End-to-end checksums/AEAD vs. local ECC/BER; extra protection for high-leverage metadata/indexes.
- **S — Scalability**: Goodput up to saturation *and* goodput collapse beyond saturation; hot-spotting.
- **D — Durability**: Prefer stateless/soft-state; blast radius, correlated enclosure failures, latent faults.
- **O — Operational Cost**: Human ops SPOFs (upgrades, outage recovery, RCA) alongside hardware cost.
*(Security is analyzed separately and interacts with Integrity, Scalability, and Operational Cost.)*

## Three Orthogonal Redundancy Dimensions
Hardware redundancy alone fails when software bugs or shared state correlate across replicas (`raw/articles/2021-04-14-redundant-against-what.md`):
1. **Infrastructure**: Multiple machines, racks, AZs, regions.
2. **Software**: Canary deployments isolating buggy releases.
3. **Logical / State**: Prevent identical state/configs/requests from reaching every host simultaneously—especially **poison pills** in deterministic replicated logs/RSMs, which force every replica to choose between data loss (skip) and write unavailability (halt) (`raw/articles/2021-04-14-redundant-against-what.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
- [Correlated Global Outages, Incident Response, and Graceful Degradation](../concepts/correlated-global-outages-and-recovery.md)
- [System Safety, Operations Gradients, and Kind Environments](../concepts/system-safety-and-operations-gradients.md)
- [Incremental Deployments, Crash-vs-Continue, and Blast-Radius Control](../playbooks/incremental-deployments-and-blast-radius.md)
