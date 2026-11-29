---
topic: Splitting Shared Monolith Databases at Scale
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2022-11-22-amazon-s-distributed-computing-manifesto.md
  - raw/articles/2025-06-17-breaking-up-a-monolith-how-were-unwinding-a-shared-database-at-scale.md
---

# Splitting Shared Monolith Databases at Scale

Shared monolith databases fail via single-machine replication limits, noisy neighbors, connection exhaustion, and implicit "schema is the API" coupling (`raw/articles/2025-06-17-breaking-up-a-monolith-how-were-unwinding-a-shared-database-at-scale.md`).

## Core Mechanisms: Three-Phase Playbook
Prerequisites: an opinionated service framework (`Rapid`), managed DB platform (`OrgStore`), and a connection-layer proxy (`PG Proxy`) for auth and transparent traffic shifting:
1. **Phase 1 — Logical separation**: Cluster tables via DBM query samples + 30+ team interviews; create private schemas, remove cross-domain FKs, adopt CDC, and define `schema_ro_group` / `schema_rw_group` ACLs (tracked via `postgresql.table.count` in default schema $\rightarrow$ 0) (`raw/articles/2025-06-17-breaking-up-a-monolith-how-were-unwinding-a-shared-database-at-scale.md`).
2. **Phase 2 — Access reduction**: Route traffic through `PG Proxy`; replace cross-domain `JOIN`s with owning-team APIs; progressively tighten ACLs (fast rollback on incidents) (`raw/articles/2025-06-17-breaking-up-a-monolith-how-were-unwinding-a-shared-database-at-scale.md`).
3. **Phase 3 — Physical separation**: Continuous replication to `OrgStore` $\rightarrow$ switch reads $\rightarrow$ revoke old writes $\rightarrow$ switch writes (**<5 s downtime**) $\rightarrow$ reverse replication for rollback $\rightarrow$ delete old data (`raw/articles/2025-06-17-breaking-up-a-monolith-how-were-unwinding-a-shared-database-at-scale.md`).

## Quantitative Impact
- Created **30+ domain schemas**, deleted **>70 dead tables**, and completed full datacenter migrations with **<5 seconds** write-cutover downtime (`raw/articles/2025-06-17-breaking-up-a-monolith-how-were-unwinding-a-shared-database-at-scale.md`).

## Historical Context: Amazon's 1997–1998 Manifesto
- Direct client-to-DB access ($147M $\to$ >$600M sales) coupled schemas to app deployments and bottlenecked the central DB; Amazon's Distributed Computing Manifesto encapsulated data behind three-tier SOA APIs—a warning against reintroducing tight schema coupling in modern two-tier/embedded-DB apps (`raw/articles/2022-11-22-amazon-s-distributed-computing-manifesto.md`).

## Tensions & Trade-offs
- **Architectural purity vs. adoption (2025-06-17)**: Allowing teams to add new tables to restricted schemas and migrate table-by-table (or via table-level ACLs for Auth) avoided a feature freeze; upfront platform cost (`Rapid` + `OrgStore` + `PG Proxy`) is only justified once shared-DB pain is severe (`raw/articles/2025-06-17-breaking-up-a-monolith-how-were-unwinding-a-shared-database-at-scale.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Database Scalability, Coordination Avoidance, and Sharding](../concepts/database-scalability-and-sharding.md)
- [PostgreSQL Internals, High Availability, Replication, and CDC](../concepts/postgresql-internals-ha-and-cdc.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
