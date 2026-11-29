---
topic: Snapshot Isolation vs. Serializability
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2023-01-30-nosql-the-baby-and-the-bathwater.md
  - raw/articles/2024-01-23-pat-s-big-deal-and-transaction-coordination.md
  - raw/articles/2024-12-17-snapshot-isolation-vs-serializability.md
  - raw/articles/2025-02-05-what-fekete-s-anomaly-can-teach-us-about-isolation.md
---

# Snapshot Isolation vs. Serializability

Transaction isolation cost is governed by whether concurrency control tracks only write sets or both read and write sets (`raw/articles/2023-01-30-nosql-the-baby-and-the-bathwater.md`, `raw/articles/2024-12-17-snapshot-isolation-vs-serializability.md`).

## Conflict Asymmetry ($O(1)$ vs. $O(N)$ Coordination)
For concurrent committed transaction $T_1$ and validating transaction $T_2$ (`raw/articles/2024-01-23-pat-s-big-deal-and-transaction-coordination.md`, `raw/articles/2024-12-17-snapshot-isolation-vs-serializability.md`):
- **Snapshot Isolation (SI)**: Checks only write-write conflicts ($W_2 \cap W_1 = \emptyset$). Updating a single row (`UPDATE stock ... WHERE id = X`) coordinates with **1 shard** (`raw/articles/2024-01-23-pat-s-big-deal-and-transaction-coordination.md`).
- **Serializability**: Must also prevent read-write conflicts ($R_2 \cap W_1 = \emptyset$), tracking all read keys and predicate ranges. A predicate query (`SELECT id FROM stock WHERE type='chair' ... LIMIT 1`) places *every* matching row in the read set, requiring $O(\text{chairs})$ cross-shard coordination and aborting on any concurrent chair write (`raw/articles/2024-01-23-pat-s-big-deal-and-transaction-coordination.md`).

Because OLTP read sets vastly exceed write sets ($|R| \gg |W|$), Pat Helland's CIDR'24 "BIG DEAL" frames SI as the practical sweet spot: apps avoid concurrent writes to the same key, and DBs avoid cross-shard coordination across disjoint writes (`raw/articles/2024-01-23-pat-s-big-deal-and-transaction-coordination.md`, `raw/articles/2024-12-17-snapshot-isolation-vs-serializability.md`).

## Write Skew & Fekete's Read-Only Anomaly
- **Write Skew**: Two concurrent transactions read overlapping sets, write disjoint keys ($W_{T1} \cap W_{T2} = \emptyset$), and violate a cross-row invariant (e.g., double-selling warehouse stock) (`raw/articles/2024-01-23-pat-s-big-deal-and-transaction-coordination.md`).
- **Fekete's Read-Only Anomaly**: Under SI, even a pure read-only transaction `P2` can observe a non-serializable state produced by concurrent read-write transactions `P1` ($W_{P1}=\{0\}$) and `B1` ($W_{B1}=\{1\}$, which read `{0, 1}` before `P1` committed) (`raw/articles/2025-02-05-what-fekete-s-anomaly-can-teach-us-about-isolation.md`).
- **Surgical Mitigations in SI**: When an invariant must prevent write skew without global `SERIALIZABLE` overhead, issue `SELECT ... FOR UPDATE` on read rows or force a dummy write-write conflict (`UPDATE ... SET col = col WHERE id = ...`) (`raw/articles/2025-02-05-what-fekete-s-anomaly-can-teach-us-about-isolation.md`).

## Tensions & Trade-offs
- **OCC Backward Validation Advantage**: Checking $W_2 \cap W_1$ requires only already-committed transaction records, allowing stateless OCC adjudicators to reconstruct state from a commit log without false aborts (`raw/articles/2024-12-17-snapshot-isolation-vs-serializability.md`).
- **Dropping Below SI**: In MVCC + precision-clock architectures like [[concepts/aurora-dsql-architecture]], relaxing SI to `READ COMMITTED` saves zero distributed coordination (`raw/articles/2024-12-17-snapshot-isolation-vs-serializability.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Aurora DSQL Architecture](../concepts/aurora-dsql-architecture.md)
- [Database Scalability, Coordination Avoidance, and Sharding](../concepts/database-scalability-and-sharding.md)
- [Distributed Consistency and Tradeoff Models](../concepts/distributed-consistency-and-tradeoff-models.md)
