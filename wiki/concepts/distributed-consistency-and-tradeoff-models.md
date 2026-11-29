---
topic: Distributed Consistency and Tradeoff Models
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2014-07-16-cap-and-pacelc-thinking-more-clearly-about-consistency.md
  - raw/articles/2014-10-12-harvest-and-yield-not-a-natural-cure-for-tradeoff-confusion.md
  - raw/articles/2015-09-26-is-there-a-cap-theorem-for-durability.md
  - raw/articles/2018-02-25-availability-and-availability.md
  - raw/articles/2024-07-25-let-s-consign-cap-to-the-cabinet-of-curiosities.md
  - raw/articles/2025-08-15-dynamo-dynamodb-and-aurora-dsql.md
---

# Distributed Consistency and Tradeoff Models

Formal impossibility results (CAP, FLP) apply strictly to their exact mathematical assumptions and routinely mislead cloud architecture decisions (`raw/articles/2014-07-16-cap-and-pacelc-thinking-more-clearly-about-consistency.md`, `raw/articles/2024-07-25-let-s-consign-cap-to-the-cabinet-of-curiosities.md`).

## CAP Availability vs. Client Availability
- **CAP Misconception**: Gilbert & Lynch's `A` requires *every* non-failing node to respond, classifying a quorum-available system as "unavailable" if a minority partition rejects writes. In cloud systems, DNS/load balancers route clients to the healthy majority quorum, achieving **both strong consistency and high client availability** during datacenter partitions (`raw/articles/2018-02-25-availability-and-availability.md`, `raw/articles/2024-07-25-let-s-consign-cap-to-the-cabinet-of-curiosities.md`).
- **Where CAP Applies**: Intermittently connected mobile/IoT/edge nodes that must locally accept or reject writes while disconnected (`raw/articles/2024-07-25-let-s-consign-cap-to-the-cabinet-of-curiosities.md`).
- **AP Is Not Free Availability**: Multi-shard requests, modal leader-election failovers, gray-failure detection, and stale client routing cause request loss in both AP and CP systems (`raw/articles/2018-02-25-availability-and-availability.md`).

## PACELC, PADELD, and Harvest & Yield
- **PACELC**: If Partition (`P`), trade `A` vs. `C`; Else (`E`), trade normal-case Latency (`L`) vs. Consistency (`C`) (`raw/articles/2014-07-16-cap-and-pacelc-thinking-more-clearly-about-consistency.md`).
- **PADELD (Durability)**: $t$-resilient durability needs $N \ge t+1$ replicas (vs. $2t+1$ for consensus). Under `P`, trade Availability vs. Durability; Else (`E`), trade Latency vs. Durability (RPO) (`raw/articles/2015-09-26-is-there-a-cap-theorem-for-durability.md`).
- **Harvest & Yield**: *Yield* = request completion probability; *Harvest* = fraction of data reflected (`raw/articles/2014-10-12-harvest-and-yield-not-a-natural-cure-for-tradeoff-confusion.md`). Works for human UIs, but automated API callers break on partial data (`raw/articles/2018-02-25-availability-and-availability.md`).

## Tensions & Evolution (2007 vs. 2025)
- **Eventual vs. Strong Consistency**: Dynamo (2007) traded consistency for `N/R/W` availability; by 2025, NVMe SSDs, fast DC networks, and multi-AZ Paxos/Journal logs let DynamoDB and [[concepts/aurora-dsql-architecture]] deliver *lower* latency and high availability with strong consistency (`raw/articles/2025-08-15-dynamo-dynamodb-and-aurora-dsql.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Distributed Coordination Bounds and Physical Clocks](../concepts/distributed-coordination-bounds-and-leases.md)
- [Aurora DSQL Architecture](../concepts/aurora-dsql-architecture.md)
- [Snapshot Isolation vs. Serializability](../concepts/snapshot-isolation-vs-serializability.md)
