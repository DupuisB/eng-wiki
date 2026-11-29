---
topic: Incremental Deployments, Crash-vs-Continue, and Blast-Radius Control
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2022-01-31-software-deployment-speed-and-safety.md
  - raw/articles/2025-11-20-what-now-handling-errors-in-large-systems.md
  - raw/articles/2026-11-06-well-that-wasn-t-fun-october-16-26.md
---

# Incremental Deployments, Crash-vs-Continue, and Blast-Radius Control

Deployments cut across AZ, cell, and region boundaries, turning independent hardware redundancy (e.g., 3 boxes @ 92% $\to$ 99.95%) into correlated failure vectors (collapsing back to 92%) (`raw/articles/2022-01-31-software-deployment-speed-and-safety.md`).

## Bake Time & Stateful Rollback Limits
- **Blast Radius vs. Probability**: Rolling out by host/cell/AZ/region bounds blast radius *only* when paired with active observability and representative bake time (wall-clock time misses zero-traffic bugs; request counts miss seasonal/latent triggers) (`raw/articles/2022-01-31-software-deployment-speed-and-safety.md`).
- **Stateful Rollback Impossibility**: Code rollback bounds TTR in stateless services, but cannot undo corrupted/lost database, cache, or queue state—and rolling back append-only logs creates DAG divergence (`raw/articles/2022-01-31-software-deployment-speed-and-safety.md`).

## Crash-vs-Continue Error Framework
Responding to Cloudflare's Nov 2025 `Result::unwrap` outage (`raw/articles/2025-11-20-what-now-handling-errors-in-large-systems.md`):
1. *Are failures correlated?* Crash on uncorrelated local bugs; reject-and-continue on correlated/adversarial inputs.
2. *Can higher layers absorb crashes?* Traditional autoscaled services fail under high crash rates due to slow instance replacement; fine-grained Lambda/Erlang architectures absorb them.
3. *Is continuing meaningful?* Serving stale last-known-good config is safe; skipping stateful/conditional DB updates causes silent state divergence.

## Fleet-Wide Emergency Patching (`CVE-2026-99999` Post-Mortem)
When an Oct 2026 Linux `virtio` IPv4 checksum-offload bug bypassed XDP filters and required host reboots across Fly.io's fleet (15–20 min/host), random VM placement forced **17-wave rollouts** in `iad` to keep Managed Postgres HA pairs in separate waves (`raw/articles/2026-11-06-well-that-wasn-t-fun-october-16-26.md`). Key lessons: move incident comms from on-call engineers to an exec-led comms plan, encrypt private overlay traffic, and never co-locate untrusted agents with prod secrets assuming zero VM boundary leakage (`raw/articles/2026-11-06-well-that-wasn-t-fun-october-16-26.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Correlated Global Outages, Incident Response, and Graceful Degradation](../concepts/correlated-global-outages-and-recovery.md)
- [System Safety, Operations Gradients, and Kind Environments](../concepts/system-safety-and-operations-gradients.md)
- [Distributed System Design Review (CALISDO & Logical Redundancy)](../playbooks/distributed-system-design-review-calisdo.md)
