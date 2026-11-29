---
topic: Leaderless WAN Consensus and Classical Consensus Bounds
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2014-01-12-distributed-consensus-beating-impossibility-with-probability-one.md
  - raw/articles/2014-04-14-failure-detectors-and-non-blocking-atomic-commit.md
  - raw/articles/2014-05-19-viewstamped-replication-the-less-famous-consensus-protocol.md
  - raw/articles/2020-02-17-physalia-millions-of-tiny-databases.md
  - raw/articles/2020-10-05-consensus-is-harder-than-it-looks.md
  - raw/articles/2021-01-06-quorum-availability.md
  - raw/articles/2021-11-16-the-bug-in-paxos-made-simple.md
  - raw/articles/2026-11-11-choosing-quepaxa-an-unusual-consensus-algorithm.md
---

# Leaderless WAN Consensus & Classical Consensus Bounds

## Core Mechanisms

### 1. QuePaxa: Leaderless WAN Consensus (Cloudflare Meerkat)
- **Why Raft/Multi-Paxos fail on WANs**: Fault-detection timeouts (5–10× RTT, ~1 s+) cannot distinguish latency spikes from crashes, causing metastable election storms (`raw/articles/2026-11-11-choosing-quepaxa-an-unusual-consensus-algorithm.md`).
- **Constructive interference + client hedging**: QuePaxa replaces leader elections with an *optional* leader (exclusive max priority $\rightarrow$ **1 RTT** fast path) and 4-phase rounds with randomized priorities + client-side hedge timeouts (e.g., **5 ms** on a 100 ms WAN only adds proposers, never stalls) (`raw/articles/2026-11-11-choosing-quepaxa-an-unusual-consensus-algorithm.md`).

### 2. Classical Consensus, Failure Detectors, & RSM Pitfalls
- **Randomized & passive consensus**: Ben-Or (1983) circumvents FLP using coin flips + unanimity validity (`raw/articles/2014-01-12-distributed-consensus-beating-impossibility-with-probability-one.md`). Viewstamped Replication (1988) uses passive primary execution (isolating Synod consensus to view changes) vs. Paxos active execution (`raw/articles/2014-05-19-viewstamped-replication-the-less-famous-consensus-protocol.md`). Uniform consensus works with $\Diamond W$ ($t < N/2$), whereas Non-Blocking Atomic Commit cannot tolerate even 1 failure with $\Diamond W$ (`raw/articles/2014-04-14-failure-detectors-and-non-blocking-atomic-commit.md`).
- **Prose bugs & non-determinism**: Implementing *Paxos Made Simple* literally breaks safety unless acceptors also promise not to accept earlier proposals on `accept` (or store highest accepted) (`raw/articles/2021-11-16-the-bug-in-paxos-made-simple.md`). RSMs also fail via concurrency, FP divergence (omitted in AWS **Physalia**, which shards into millions of tiny topology-aware KV DBs (`raw/articles/2020-02-17-physalia-millions-of-tiny-databases.md`)), and rolling upgrades (`raw/articles/2020-10-05-consensus-is-harder-than-it-looks.md`). Majority quorums beat singletons only when $p < 0.5$ (`raw/articles/2021-01-06-quorum-availability.md`).

## Quantitative Benchmarks
- **QuePaxa**: **>95%** of multi-continent decisions take the **1 RTT** fast path; slow path drops throughput at most to **1/3** (3 RTTs) with **zero full stalls** (`raw/articles/2026-11-11-choosing-quepaxa-an-unusual-consensus-algorithm.md`).

## Tensions & Trade-offs
- **Hedge timeout vs. bandwidth (2026-11-11)**: Aggressive 5 ms hedge timeouts eliminate WAN stalls at higher broadcast traffic (`raw/articles/2026-11-11-choosing-quepaxa-an-unusual-consensus-algorithm.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Distributed Consistency and Tradeoff Models](../concepts/distributed-consistency-and-tradeoff-models.md)
- [Distributed Coordination Bounds and Physical Clocks](../concepts/distributed-coordination-bounds-and-leases.md)
- [Journal Composition and Leader Fencing](../concepts/journal-composition-and-fencing.md)
