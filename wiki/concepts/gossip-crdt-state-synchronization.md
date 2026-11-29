---
topic: Gossip/CRDT State Synchronization and Lazy Overlay Routing
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2025-10-22-corrosion.md
  - raw/articles/2026-11-13-throwing-out-the-phonebook.md
---

# Gossip/CRDT State Synchronization and Lazy Overlay Routing

Global service discovery via SWIM gossip, QUIC reconciliation, and CRDT SQLite (`Corrosion`) converges in seconds without Raft WAN bottlenecks, but global broadcast domains act as blast-radius amplifiers and eager dataplane maps hit scaling ceilings (`raw/articles/2025-10-22-corrosion.md`, `raw/articles/2026-11-13-throwing-out-the-phonebook.md`).

## Corrosion Architecture & Post-Mortems
- **Mechanism**: Rust-based `Corrosion` replaces WAN-fragile Consul/Raft with SWIM membership, QUIC state broadcast, and `cr-sqlite` (`crsql_changes` causal LWW logical timestamps) over WireGuard (`raw/articles/2025-10-22-corrosion.md`).
- **Global Blast-Amplifier Incidents**:
  - *Sep 2024 Deadlock*: A virtual-service config triggered a Rust `if let` `RwLock` deadlock, propagated globally in seconds (`raw/articles/2025-10-22-corrosion.md`).
  - *Nullable Column DDL*: Adding a nullable column forced global row backfills and a reconciliation storm (`raw/articles/2025-10-22-corrosion.md`).
  - *Consul + Corrosion Feedback Loop*: An expired mTLS cert caused reconnect backoff loops to re-write machine state into Corrosion, saturating uplinks (`raw/articles/2025-10-22-corrosion.md`).
- **Hardening**: Switched to full-state machine republishing (filtering no-ops on receipt), added Tokio event-loop watchdogs, and **regionalized** Corrosion into per-region clusters + a small global app-to-region map (`raw/articles/2025-10-22-corrosion.md`).

## Lazy VXLAN Netlink Routing vs. Eager eBPF Maps
- **Eager eBPF Map Failure**: Syncing every migrated VM into an eBPF map on every host hit map limits at hundreds of thousands of entries, silently diverged, and prevented routing around bad links (`raw/articles/2026-11-13-throwing-out-the-phonebook.md`).
- **Lazy Netlink Resolution**: `udp-xdp` validates org src/dst (fail-closed) and sets fwmark `0xfdaa`; `vxlan0` emits netlink "unknown address" events $\to$ `s6pnforwarderd` queries local Corrosion SQLite (<100 ms) and installs an on-demand `via` route (100–200 routes/host). First packet to a new peer drops (~1 s TCP SYN retry), rolled out zero-downtime via asymmetric VXLAN-out / WireGuard-in migration (`raw/articles/2026-11-13-throwing-out-the-phonebook.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
- [Correlated Global Outages, Incident Response, and Graceful Degradation](../concepts/correlated-global-outages-and-recovery.md)
- [Kubernetes Job Overhead, KSM Scaling, and Network Latency Debugging](../playbooks/kubernetes-scaling-and-networking.md)
