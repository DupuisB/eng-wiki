---
topic: Journal Composition and Leader Fencing
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-04-25-memorydb-speed-durability-and-composition.md
  - raw/articles/2024-11-14-ten-years-of-aws-lambda.md
---

# Journal Composition and Leader Fencing

Decoupling an in-memory data engine (such as Redis/Valkey or AWS Lambda's Worker Manager) from a multi-AZ synchronous transaction **Journal** delivers microsecond reads, low-millisecond durable writes, and strong failover consistency without rewriting the core engine (`raw/articles/2024-04-25-memorydb-speed-durability-and-composition.md`, `raw/articles/2024-11-14-ten-years-of-aws-lambda.md`).

## Five Roles of a Shared Journal
In AWS MemoryDB (`raw/articles/2024-04-25-memorydb-speed-durability-and-composition.md`):
1. **Multi-AZ Durability**: Writes append synchronously to the Journal before acknowledging clients.
2. **Replication Fan-Out**: Read replicas tail the ordered Journal stream.
3. **Leader Fencing**: Enforces single-writer safety on failover without split-brain.
4. **Safe Reconfiguration**: Coordinates resharding and membership changes.
5. **Off-Box Snapshotting**: Eliminates on-box `fork()` snapshotting (`BGSave`), which clones page tables at **~12 ms/GB** (**67 ms P100** latency spikes) and triggers copy-on-write swap collapse (**>1 s tail latency**, forcing **2× DRAM** reservations) (`raw/articles/2024-04-25-memorydb-speed-durability-and-composition.md`).

## Fencing API Evolution
- `write(payload, last_seq)`: Prevents stale writes but blocks write pipelining and consistent local reads (`raw/articles/2024-04-25-memorydb-speed-durability-and-composition.md`).
- **Lease-Only (`renew_lease`)**: Unsafe under GC/scheduler/swap pauses (`if current_time < deadline: <pause> write()`).
- **Fenced Writes (`write(payload, leader_uuid)`)**: `set_leader_uuid(new_uuid, old_uuid)` + `write(payload, leader_uuid)` enforces single-writer safety server-side in the Journal while allowing deep write pipelining (`raw/articles/2024-04-25-memorydb-speed-durability-and-composition.md`).

## Production Adoption
AWS Lambda's 2014 in-memory `worker manager` lost state on host failure; redesigning it to persist state via the internal **Journal** across AZs simultaneously improved durability and *reduced* median invocation latency (`raw/articles/2024-11-14-ten-years-of-aws-lambda.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Aurora DSQL Architecture](../concepts/aurora-dsql-architecture.md)
- [Distributed Coordination Bounds and Physical Clocks](../concepts/distributed-coordination-bounds-and-leases.md)
- [Leaderless WAN Consensus, Distributed Query Execution, and Config Distribution](../concepts/distributed-consensus-and-query-engines.md)
