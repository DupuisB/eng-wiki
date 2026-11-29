---
topic: Correlated Global Outages, Incident Response, and Graceful Degradation
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2012-01-22-the-properties-of-crash-only-software.md
  - raw/articles/2016-01-03-why-must-systems-be-operated.md
  - raw/articles/2021-02-22-incident-response-isn-t-enough.md
  - raw/articles/2023-05-24-2023-03-08-incident-a-deep-dive-into-the-platform-level-impact.md
  - raw/articles/2023-06-01-2023-03-08-incident-a-deep-dive-into-our-incident-response.md
  - raw/articles/2023-06-16-2023-03-08-incident-a-deep-dive-into-the-platform-level-recovery.md
  - raw/articles/2025-05-28-parking-lot-ffffffffffffffff.md
  - raw/articles/2025-10-15-failure-is-inevitable-learning-from-a-large-outage-and-building-for-reliability.md
---

# Correlated Global Outages, Incident Response, and Graceful Degradation

## Anatomy of the March 8, 2023 Global Outage
- **Correlated trigger**: Ubuntu `unattended-upgrades` (at default 06:00 UTC schedule) applied `systemd` v249 security patch `USN-5928-1` globally across **90%+** of Datadog's fleet. Restarting `systemd-networkd` flushed Cilium's foreign IP routing rules (`lookup local` at priority 100 and secondary-ENI rules), disconnecting **>60%** of instances globally (`raw/articles/2023-05-24-2023-03-08-incident-a-deep-dive-into-the-platform-level-impact.md`).
- **Cloud divergence**: GCP/Azure VMs stayed up offline (rebooting preserved local ephemeral disks); AWS ASGs terminated **>8%/10 min (~60% of US1)**, wiping local ephemeral disks (`raw/articles/2023-05-24-2023-03-08-incident-a-deep-dive-into-the-platform-level-impact.md`).
- **Recovery cascades**: EU1 hit GCP's **15,500-VM** VPC peering cap and subnet IP exhaustion; US1 hit Cilium Operator's rate-limiter bypass (`cilium#24413`: **7k–8k `CreateNetworkInterface`/min**, >99% throttled) and Vault node-auth overload (`vault#19364`, mitigated with **20 max concurrent requests**) (`raw/articles/2023-06-16-2023-03-08-incident-a-deep-dive-into-the-platform-level-recovery.md`).

## Incident Command & Graceful Degradation Playbook
- **Out-of-band monitoring**: External synthetic monitors alerted in **5 min** even while internal incident tooling degraded (`raw/articles/2023-06-01-2023-03-08-incident-a-deep-dive-into-our-incident-response.md`).
- **Scaling command**: 1 IC + Comms Lead + paged exec + ~100 workstreams (**500–750** engineers, **8-hour max shift** over 48h; support tickets spiked **25×**) (`raw/articles/2023-06-01-2023-03-08-incident-a-deep-dive-into-our-incident-response.md`).
- **"Failing better" (post-2023)**: Eliminated square-wave 100% blackouts by (1) persisting to disk at intake before downstream acks, (2) skip-forward + QoS `PriorityClass` + DLQs, (3) removing shared-fate Cassandra/global Vault dependencies, and (4) chaos testing—cutting significant monitor incidents **30%** and p95 time-to-mitigate **~50%** (`raw/articles/2025-10-15-failure-is-inevitable-learning-from-a-large-outage-and-building-for-reliability.md`).

## Crash-Only Invariants, Correlated Risk, and Lock Deadlocks
- **Crash-Only Software (HotOS '03)**: Dedicated state stores, externally enforced APIs, universal timeouts + bounded retries, leased resources, and self-describing idempotent requests (`raw/articles/2012-01-22-the-properties-of-crash-only-software.md`).
- **Correlated & Latent Risk**: Naive Markov RAID models miss common-cause failures, overload cascades, and latent sector errors (`raw/articles/2016-01-03-why-must-systems-be-operated.md`). Frequency-driven postmortems starve rare, high-blast-radius SPOFs (e.g., 1 shared well = 0.33% of incidents) (`raw/articles/2021-02-22-incident-response-isn-t-enough.md`).
- **Rust `RwLock` Fleet Deadlocks (`fly-proxy`)**: `if let` temporary `RwLockReadGuard` across an `else` branch deadlocked the global fleet via Corrosion broadcast (2024); `parking_lot::RwLock::try_write_for` timeout race caused a bitwise underflow (`0xFFFFFFFFFFFFFFFF`, `parking_lot#465`) wedging Europe proxies (May 2025) (`raw/articles/2025-05-28-parking-lot-ffffffffffffffff.md`).

## Tensions & Trade-offs
- **Correctness vs. partial availability (2025-10-15)**: Waiting for 100% tag completeness prevents false alerts in normal operation, but causes total blackouts during partial outages (`raw/articles/2025-10-15-failure-is-inevitable-learning-from-a-large-outage-and-building-for-reliability.md`).
- **50% burst testing vs. 100% cold-start (2023-06-16)**: Designing for 50% scale headroom left hidden cloud quotas and rate-limiter bugs unexposed until mass replacement (`raw/articles/2023-06-16-2023-03-08-incident-a-deep-dive-into-the-platform-level-recovery.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [System Safety, Operations Gradients, and Kind Environments](../concepts/system-safety-and-operations-gradients.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
- [Incremental Deployments, Crash-vs-Continue, and Blast-Radius Control](../playbooks/incremental-deployments-and-blast-radius.md)
- [Distributed System Design Review (CALISDO & Logical Redundancy)](../playbooks/distributed-system-design-review-calisdo.md)
