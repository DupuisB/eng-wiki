---
topic: Aurora DSQL Architecture
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-12-03-dsql-vignette-aurora-dsql-and-a-personal-story.md
  - raw/articles/2024-12-04-dsql-vignette-reads-and-compute.md
  - raw/articles/2024-12-05-dsql-vignette-transactions-and-durability.md
  - raw/articles/2024-12-06-dsql-vignette-wait-isn-t-that-impossible.md
  - raw/articles/2025-02-04-versioning-versus-coordination.md
  - raw/articles/2025-04-17-decomposing-aurora-dsql.md
  - raw/articles/2025-11-02-dsql-simplifying-architectures.md
  - raw/articles/2025-11-18-why-strong-consistency.md
  - raw/articles/2026-07-19-aurora-dsql-scalable-multi-region-oltp.md
---

# Aurora DSQL Architecture

Aurora DSQL (launched Dec 2024) is a serverless, PostgreSQL-compatible, active-active multi-writer OLTP database spanning multiple Availability Zones or multiple regions (`raw/articles/2024-12-03-dsql-vignette-aurora-dsql-and-a-personal-story.md`). It completely disaggregates query processing, transaction isolation, replication, and storage (`raw/articles/2026-07-19-aurora-dsql-scalable-multi-region-oltp.md`).

## Four Enabling Primitives
1. **MicroVM Virtualization**: Caspian, Firecracker MicroVMs, and Lambda SnapStart snapshotting give each active transaction a dedicated, shared-nothing PostgreSQL Query Processor (QP) that retains SQL parsing/planning but drops PostgreSQL's storage and lock layers (`raw/articles/2024-12-04-dsql-vignette-reads-and-compute.md`).
2. **Physical Clocks (`EC2 Time Sync`)**: Microsecond-accurate bounded physical clocks pick transaction timestamps without a centralized version authority (`raw/articles/2025-02-04-versioning-versus-coordination.md`).
3. **Distributed `Journal`**: An internal multi-AZ/multi-region ordered transaction log (shared with MemoryDB) provides atomic durability and deterministic replica apply (`raw/articles/2024-12-05-dsql-vignette-transactions-and-durability.md`).
4. **Formal Verification**: TLA+/automated reasoning verifies distributed transaction invariants (`raw/articles/2024-12-03-dsql-vignette-aurora-dsql-and-a-personal-story.md`).

## Execute, Order, Validate, Persist
Mapping Alex Miller's 4-step transaction model (`raw/articles/2025-04-17-decomposing-aurora-dsql.md`):
- **Execute (Coordination-Free)**: Each transaction picks $\tau_{\text{start}}$ from the local clock and issues *as-of* $\tau_{\text{start}}$ MVCC reads to the nearest local storage replica (`raw/articles/2024-12-04-dsql-vignette-reads-and-compute.md`). Local in-region reads run as fast as **1.2 ms**, pushing filtering, aggregation, and index-only scans down to storage (`raw/articles/2024-12-04-dsql-vignette-reads-and-compute.md`). Writes buffer locally in the QP with zero replication until `COMMIT` (`raw/articles/2024-12-05-dsql-vignette-transactions-and-durability.md`).
- **Order & Validate (Parallel OCC)**: At `COMMIT`, horizontally scalable *adjudicators* run ordering and Optimistic Concurrency Control (OCC) validation in parallel, checking write-write conflicts in $[\tau_{\text{start}}, \tau_{\text{commit}}]$ (`raw/articles/2025-04-17-decomposing-aurora-dsql.md`).
- **Persist & Deterministic Apply**: Validated transactions append to the `Journal` and acknowledge the client; storage replicas apply committed records deterministically without 2PC, Raft, or Paxos (`raw/articles/2024-12-05-dsql-vignette-transactions-and-durability.md`). Cross-region RTT (e.g., 20 ms) is paid *only* on read-write `COMMIT` (`raw/articles/2024-12-03-dsql-vignette-aurora-dsql-and-a-personal-story.md`).
- **Read-Consistency Heartbeats**: Storage serves *as-of* $\tau_{\text{start}}$ reads once it has received all subscribed journal commits $\leq \tau_{\text{start}}$, relying on monotonic adjudicator heartbeats during low write rates (`raw/articles/2024-12-05-dsql-vignette-transactions-and-durability.md`, `raw/articles/2025-11-18-why-strong-consistency.md`).

## Multi-Region Topology & Bounded Transactions
- **Two Full Regions + Witness**: Two regions host QPs and full storage; a third *witness* region holds only a Journal copy (`raw/articles/2024-12-06-dsql-vignette-wait-isn-t-that-impossible.md`). Losing the witness causes zero unavailability; losing one full region leaves the majority (remaining full region + witness) strongly consistent and available, reconstructing stateless adjudicators from the Journal (`raw/articles/2024-12-06-dsql-vignette-wait-isn-t-that-impossible.md`).
- **Hard Limits**: Write transactions are capped at **10 MiB or 3,000 rows** (preventing commit head-of-line blocking) and **5 minutes** max duration (allowing local MVCC garbage collection without PostgreSQL `VACUUM` reference tracking) (`raw/articles/2025-02-04-versioning-versus-coordination.md`, `raw/articles/2025-11-02-dsql-simplifying-architectures.md`). Foreign keys and stored procedures are omitted as of Nov 2025 (`raw/articles/2025-11-02-dsql-simplifying-architectures.md`).

## Tensions & Trade-offs
- **Snapshot Isolation vs. Eventual Consistency / Serializability**: DSQL enforces strong Snapshot Isolation (`REPEATABLE READ`) by default; dropping to `READ COMMITTED` saves no distributed coordination (`raw/articles/2024-12-17-snapshot-isolation-vs-serializability.md`). Applications must retry OCC commit conflicts and avoid hot write keys (`raw/articles/2024-12-05-dsql-vignette-transactions-and-durability.md`). See [[concepts/snapshot-isolation-vs-serializability]].

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Snapshot Isolation vs. Serializability](../concepts/snapshot-isolation-vs-serializability.md)
- [Journal Composition and Leader Fencing](../concepts/journal-composition-and-fencing.md)
- [Firecracker MicroVM Isolation and Snapshot Cloning](../concepts/firecracker-microvm-isolation-and-cloning.md)
- [Distributed Coordination Bounds and Physical Clocks](../concepts/distributed-coordination-bounds-and-leases.md)
