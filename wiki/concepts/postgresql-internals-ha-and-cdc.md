---
topic: PostgreSQL Internals, High Availability, Replication, and CDC
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-07-29-resource-management-in-aurora-serverless.md
  - raw/articles/2025-01-15-unraveling-a-postgres-segfault-that-uncovered-an-arm64-jit-compiler-bug.md
  - raw/articles/2025-11-04-replication-redefined-how-we-built-a-low-latency-multi-tenant-data-replication-p.md
  - raw/articles/2026-03-23-when-upserts-dont-update-but-still-write-debugging-postgres-performance-at-scale.md
  - raw/articles/2026-06-04-when-failover-isnt-safe-building-high-availability-postgresql-on-kubernetes.md
  - raw/articles/2026-11-19-postgresql-19-released.md
  - raw/articles/2026-11-26-sqlite3-rsync-database-remote-copy-tool-for-sqlite.md
---

# PostgreSQL Internals, High Availability, Replication, and CDC

## Core Mechanisms & Failure Modes

### 1. Synchronous HA on Kubernetes (Patroni + ZooKeeper)
- **Hybrid topology**: 1 writer + 2 sync standbys (`synchronous_mode: true`, `synchronous_mode_strict: true`, `synchronous_commit: remote_apply`) + separate async read replicas excluded from failover. In async mode, zonal latency exceeding `maximum_lag_on_failover` deadlocks automatic failover; strict sync blocks writes (`synchronous_standby_names = '*'`) on total standby loss rather than risking silent data loss, and uses `pg_rewind` when an old leader rejoins (`raw/articles/2026-06-04-when-failover-isnt-safe-building-high-availability-postgresql-on-kubernetes.md`).
- **Read-your-writes on standbys (PostgreSQL 19)**: `SELECT pg_current_wal_insert_lsn()` on primary write + `WAIT FOR LSN '...' WITH (TIMEOUT '0.1s')` on standby read (`raw/articles/2026-11-19-postgresql-19-released.md`). (For SQLite on low-disk hosts, `sqlite3_rsync` syncs live DBs over SSH via page-hash diffs without needing >50% free disk like `VACUUM INTO` (`raw/articles/2026-11-26-sqlite3-rsync-database-remote-copy-tool-for-sqlite.md`).)

### 2. No-Op Upsert WAL Amplification
- `INSERT ... ON CONFLICT DO UPDATE ... WHERE ...` acquires a row lock *before* evaluating `WHERE`, writing a `Heap LOCK` + `Transaction COMMIT` WAL record and forcing `fsync` even on 0-row updates. Rewriting as a lock-free CTE (`INSERT ... ON CONFLICT DO NOTHING RETURNING ...` + outer `UPDATE ...`) with `fillfactor = 80` for HOT updates drops no-op WAL writes to **zero** (`raw/articles/2026-03-23-when-upserts-dont-update-but-still-write-debugging-postgres-performance-at-scale.md`).

### 3. Arm64 LLVM JIT Segfault Bug
- LLVM `RuntimeDyld` `SectionMemoryManager` issued separate `mmap` calls for `.text` and `.rodata` (placed **~10.3 GiB** apart, exceeding Arm64 `ADRP` **±4 GiB** range), silently miscompiling jump tables into segfaults (release) or 100% CPU loops (debug). Fixed in PG 17.1/16.5/etc. via a single-`mmap` `SectionMemoryManager` (`raw/articles/2025-01-15-unraveling-a-postgres-segfault-that-uncovered-an-arm64-jit-compiler-bug.md`).

### 4. Multi-Tenant CDC Pipeline (`Debezium` + `Temporal`)
- **Async CDC**: `Debezium` (`wal_level=logical` + heartbeat tables to prevent WAL bloat) $\rightarrow$ `Kafka` $\rightarrow$ `Kafka Connect` $\rightarrow$ Elasticsearch/Iceberg/Postgres, provisioned via **Temporal** and gated by a pre-migration SQL DDL analyzer + backward-compatible Avro Schema Registry (`raw/articles/2025-11-04-replication-redefined-how-we-built-a-low-latency-multi-tenant-data-replication-p.md`).

### 5. Aurora Serverless V2 Resource Management (VLDB '24)
- Co-optimizes DB page-value tracking + guest Linux **DAMON** cold-page detection + **Nitro** hypervisor memory reclamation, controlled by an on-host local `decider` (static stability when cluster CP is unreachable) and decorrelated cluster placement. Across **16,440,024 scale-up events**, **99.98%** completed in-place (only 2,923 live migrations) (`raw/articles/2024-07-29-resource-management-in-aurora-serverless.md`).

## Quantitative Benchmarks
- **Patroni `pgbench` vs. async**: `remote_apply` added **+53%** avg write latency (**-34%** TPS) in synthetic benchmarks, yet **zero measurable impact** in high-write production (`raw/articles/2026-06-04-when-failover-isnt-safe-building-high-availability-postgresql-on-kubernetes.md`).
- **Upsert WAL ceiling**: `gp3` EBS ceiling **~1,000 WAL syncs/sec** via `pg_test_fsync`; 500 no-op upserts/s quadrupled WAL syncs (`raw/articles/2026-03-23-when-upserts-dont-update-but-still-write-debugging-postgres-performance-at-scale.md`).
- **CDC search offload**: Cut search page load times **up to 97%** (`~30s` $\rightarrow$ `~1s`) at **~500 ms** replication lag (`raw/articles/2025-11-04-replication-redefined-how-we-built-a-low-latency-multi-tenant-data-replication-p.md`).

## Tensions & Trade-offs
- **Lock-free CTE race vs. WAL IOPS (2026-03-23)**: The CTE upsert drops a row update silently if a concurrent `DELETE` lands between `INSERT` and `UPDATE`—safe for TTL tracking, unsafe for financial invariants (`raw/articles/2026-03-23-when-upserts-dont-update-but-still-write-debugging-postgres-performance-at-scale.md`).
- **Durability vs. write availability (2026-06-04)**: Strict sync replication trades write stalls on total standby loss for zero-data-loss failover (`raw/articles/2026-06-04-when-failover-isnt-safe-building-high-availability-postgresql-on-kubernetes.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Splitting Shared Monolith Databases at Scale](../playbooks/splitting-shared-databases.md)
- [Snapshot Isolation vs. Serializability](../concepts/snapshot-isolation-vs-serializability.md)
- [Aurora DSQL Architecture](../concepts/aurora-dsql-architecture.md)
