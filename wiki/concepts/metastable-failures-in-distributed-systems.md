---
topic: Metastable Failures in Distributed Systems
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2018-06-20-telling-stories-about-little-s-law.md
  - raw/articles/2021-05-24-metastability-and-distributed-systems.md
  - raw/articles/2021-08-27-caches-modes-and-unstable-systems.md
  - raw/articles/2023-05-10-open-and-closed-omission-and-collapse.md
  - raw/articles/2023-08-25-on-the-acoustics-of-cocktail-parties.md
  - raw/articles/2024-08-14-garbage-collection-and-metastability.md
  - raw/articles/2025-05-20-good-performance-for-bad-days.md
  - raw/articles/2026-10-23-animations-for-system-builders-metastability-and-lost-writes.md
---

# Metastable Failures in Distributed Systems

A metastable failure occurs in an open system when a transient trigger pushes the system past a tipping point into a self-sustaining degraded state (**goodput $\approx 0$**) that persists even after the trigger is removed (`raw/articles/2021-05-24-metastability-and-distributed-systems.md`, `raw/articles/2023-08-25-on-the-acoustics-of-cocktail-parties.md`).

## Sustaining Feedback Loops
The true root cause of a metastable outage is the *sustaining loop*, not the transient trigger (`raw/articles/2021-05-24-metastability-and-distributed-systems.md`):
- **Timeout-and-Retry Coupling**: By Little's Law ($L = \lambda W$), when contention raises residence time $W$ past timeout $\tau$, retries couple arrival rate to latency ($\lambda \propto W$), driving unbounded queue growth (`raw/articles/2018-06-20-telling-stories-about-little-s-law.md`, `raw/articles/2023-05-10-open-and-closed-omission-and-collapse.md`).
- **Cache Cold-Loop**: Open-loop caches exhibit two stable modes—a *happy* full-cache loop and a *sad* empty-cache loop where misses overload the backing DB, spiking latency and keeping the cache cold (`raw/articles/2021-08-27-caches-modes-and-unstable-systems.md`). Because caches *extract cacheability*, miss traffic is heavier-tailed than hit traffic (`raw/articles/2021-08-27-caches-modes-and-unstable-systems.md`).
- **GC & Page-Cache Pressure**: Under memory pressure, GC overhead rises **up to 70%** per unit work, slowing requests, retaining allocations longer, and locking collectors into collapse even near **2× minimum heap** (`raw/articles/2024-08-14-garbage-collection-and-metastability.md`). MicroVM traces reproduce this in single-node PostgreSQL 16 (12 MB query allocations evicting page cache) and `etcd` (1,000 reads/s spike starving read CPU via GC) (`raw/articles/2026-10-23-animations-for-system-builders-metastability-and-lost-writes.md`).
- **Hysteresis**: Like MacLean's 1959 cocktail-party acoustics model, once a system enters the degraded regime, simply dropping offered load back below the original threshold does not restore health; recovery requires a much larger load cut or explicit global reset (`raw/articles/2023-08-25-on-the-acoustics-of-cocktail-parties.md`).

## Load-Testing Blind Spots
- **Coordinated Omission**: Closed-loop benchmarks (`TPC-C`, `YCSB`, `while True: send; wait`) throttle arrivals when latency rises. Under $\rho = 0.8$ bimodal latency (0.1 ms 99.9%, 10 ms 0.1%), closed p99 read **<1 ms** while open-system p99 exceeded **25 ms** (>25× underestimation) (`raw/articles/2023-05-10-open-and-closed-omission-and-collapse.md`, `raw/articles/2025-05-20-good-performance-for-bad-days.md`).
- **Stationary Keys**: Synthetic benchmarks with uniform/stationary keys fail to trigger cache metastability caused by heavy-tailed key-frequency shifts (`raw/articles/2021-08-27-caches-modes-and-unstable-systems.md`).

## Tensions & Trade-offs
- **Modal Overload Policies (2021)**: Bronson et al. (HotOS '21) advocate switching system policies during overload, whereas Brooker warns *"modes are bad"* because unexercised fallback modes fail unpredictably under stress (`raw/articles/2021-05-24-metastability-and-distributed-systems.md`).
- **Mitigations**: Bound in-flight **concurrency** (arrival-rate limiting alone fails when latency spikes increase $L$), enforce fast error paths, and use adaptive retries ([[concepts/circuit-breakers-and-adaptive-retries]]) (`raw/articles/2024-08-14-garbage-collection-and-metastability.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Circuit Breakers and Adaptive Retries](../concepts/circuit-breakers-and-adaptive-retries.md)
- [Tail Latency and Queuing Dynamics](../concepts/tail-latency-and-queuing-dynamics.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
- [Correlated Global Outages, Incident Response, and Graceful Degradation](../concepts/correlated-global-outages-and-recovery.md)
