---
topic: Distributed Coordination Bounds and Physical Clocks
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2014-10-25-ice-cream-and-distributed-systems.md
  - raw/articles/2014-11-30-two-farmers-and-common-knowledge.md
  - raw/articles/2023-10-18-optimism-vs-pessimism-in-distributed-systems.md
  - raw/articles/2023-11-27-it-s-about-time.md
---

# Distributed Coordination Bounds and Physical Clocks

Distributed coordination protocols are governed by message lower bounds, impossibility of simultaneous common knowledge, and bounded physical clock uncertainty (`raw/articles/2014-10-25-ice-cream-and-distributed-systems.md`, `raw/articles/2023-11-27-it-s-about-time.md`).

## Fundamental Coordination Bounds
- **Common Knowledge Impossibility**: Under any non-zero message-loss probability or unbounded delivery latency, exact simultaneous agreement (Two Generals / Coordinated Attack) is impossible (Halpern & Moses 1984). Guaranteeing delivery within $\epsilon$ time makes **$\epsilon$-Coordinated Attack** solvable within an $\epsilon$ window (`raw/articles/2014-11-30-two-farmers-and-common-knowledge.md`).
- **2PC Lower Bound**: Atomic commitment requires at least $2(n - 1)$ messages in the failure-free case (`raw/articles/2014-10-25-ice-cream-and-distributed-systems.md`).
- **CRDTs vs. Non-Commutative Invariants**: Commutative updates (e.g., OR-Set) scale coordination-free, whereas non-commutative invariants ("decrement only if $> 0$") require coordination (`raw/articles/2014-10-25-ice-cream-and-distributed-systems.md`).

## Optimistic vs. Pessimistic Coordination & Leases
- **Optimism vs. Pessimism**: Pessimistic caches (strict TTL) bound staleness but drop to **0% hit rate** if an authority outage outlasts the TTL; optimistic stale-while-revalidate tolerates partitions with unbounded staleness (`raw/articles/2023-10-18-optimism-vs-pessimism-in-distributed-systems.md`). OCC coordinates less than 2PL when conflicts are rare, but *more* when conflicts spike (`raw/articles/2023-10-18-optimism-vs-pessimism-in-distributed-systems.md`).
- **Leases**: Combine pessimistic exclusion with optimistic bounded duration; require shortening the holder's lease by clock-drift/skew bound $E$ plus GC/IO-pause safety margins $\Delta_{\text{safety}}$ (`raw/articles/2014-10-25-ice-cream-and-distributed-systems.md`, `raw/articles/2023-11-27-it-s-about-time.md`).

## Physical Clock Uncertainty (`clock-bound` 6-Level Taxonomy)
Never assume $\epsilon = 0$; treat timestamps as intervals $[T_{\text{low}}, T_{\text{high}}]$ (`raw/articles/2023-11-27-it-s-about-time.md`):
- **Level 0 (Logs)**: $T\langle A\rangle_{\text{high}} < T\langle B\rangle_{\text{low}} \Rightarrow A \to B$ (powerful when $\epsilon < \text{1 RTT}$).
- **Level 1–2 (TTLs & Leases)**: Absolute TTLs eliminate hop-by-hop decrement bugs.
- **Level 3–4 (Consistent Reads & Snapshots)**: Clients pass $T\langle\text{start}\rangle$ to any replica ("wait until writes $\le T$ apply"), scaling reads horizontally without read-time coordination.
- **Level 5 (LWW)**: $\epsilon < \text{client RTT}$ prevents client-visible LWW causality anomalies, though it cannot prevent split-brain invariant loss (`raw/articles/2023-11-27-it-s-about-time.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Distributed Consistency and Tradeoff Models](../concepts/distributed-consistency-and-tradeoff-models.md)
- [Journal Composition and Leader Fencing](../concepts/journal-composition-and-fencing.md)
- [Aurora DSQL Architecture](../concepts/aurora-dsql-architecture.md)
- [Database Scalability, Coordination Avoidance, and Sharding](../concepts/database-scalability-and-sharding.md)
