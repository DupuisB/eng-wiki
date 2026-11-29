---
topic: Static Stability, Constant Work, and Control/Data Plane Separation
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2019-03-17-control-planes-vs-data-planes.md
  - raw/articles/2019-05-01-some-risks-of-coordinating-only-sometimes.md
  - raw/articles/2019-06-20-when-redundancy-actually-helps.md
  - raw/articles/2022-01-19-dynamodb-s-best-feature-predictability.md
  - raw/articles/2024-06-04-not-just-scale.md
---

# Static Stability, Constant Work, and Control/Data Plane Separation

Reliable cloud services separate request-path data planes ($O(N)$ scaling) from control planes ($O(N/M)$ or $O(dN/dt)$), and eliminate failure-time traffic spikes via static stability and constant work (`raw/articles/2019-03-17-control-planes-vs-data-planes.md`, `raw/articles/2019-05-01-some-risks-of-coordinating-only-sometimes.md`).

## Sometimes-Coordinated Bistability & Constant Work
- **Failure Mode**: Uncoordinated clusters that fall back to central coordination only during rare events (failover, scaling) suffer **1,000×+ controller traffic spikes** during correlated faults, lack spare headroom to scale up while overloaded, and make worse placement decisions on stale state (`raw/articles/2019-05-01-some-risks-of-coordinating-only-sometimes.md`).
- **AWS Mitigations**: Perform **constant work** (fixed steady-state coordination regardless of faults), enforce strict blast-radius bounds, and design for **static stability** (keep operating when the control plane is unreachable) (`raw/articles/2019-05-01-some-risks-of-coordinating-only-sometimes.md`).

## Degraded-Mode Redundancy & Predictable Work
- **Four Rules for Redundancy** (lessons from 2011 EBS >2-day outage: *"Don't be weird; modality is bad"*): (1) respect complexity budget, (2) ensure failover targets survive full load with **cold caches/empty buffers**, (3) avoid failing over toward unhealthy nodes under partial-failure fog, (4) automate return to full redundancy (`1 -> 2`, `N -> N+1`) (`raw/articles/2019-06-20-when-redundancy-actually-helps.md`).
- **Predictable Cost APIs (DynamoDB)**: Replacing MySQL replication trees with DynamoDB eliminated bimodal collapse because DynamoDB enforces **clean overload rejection** (flat goodput curve) and **bounded unit-of-work APIs** independent of table size (`raw/articles/2022-01-19-dynamodb-s-best-feature-predictability.md`).
- **Beyond Scale**: Even with 32 TiB / 896-vCPU single boxes (`u7i`), distribution is required for availability, durability, isolation, zero-impact drain-and-replace deploys, and API-bounded org scaling (`raw/articles/2024-06-04-not-just-scale.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Metastable Failures in Distributed Systems](../concepts/metastable-failures-in-distributed-systems.md)
- [Correlated Global Outages, Incident Response, and Graceful Degradation](../concepts/correlated-global-outages-and-recovery.md)
- [Distributed System Design Review (CALISDO & Logical Redundancy)](../playbooks/distributed-system-design-review-calisdo.md)
- [Static-Stability Configuration Distribution](../concepts/static-stability-config-distribution.md)
