---
topic: Distributed Query Execution and Join Cost Models
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-06-28-my-notes-from-spark-ai-summit-2020-application-agnostic-talks.md
  - raw/articles/2026-10-01-how-we-extended-apache-datafusion-to-execute-one-query-across-many-machines.md
---

# Distributed Query Execution & Join Cost Models

## Core Mechanisms

### 1. Physical-Plan Query Distribution (`datafusion-distributed`)
- Operates exclusively on Apache DataFusion's **physical plan** (leaving SQL/logical planning untouched), splitting at network boundaries into Stages/Tasks (`DistributedLeafExec`, `NetworkCoalesceExec`, `NetworkShuffle`) over **Arrow Flight** zero-copy streams, with cost-based single-node fallback (`raw/articles/2026-10-01-how-we-extended-apache-datafusion-to-execute-one-query-across-many-machines.md`).

### 2. Spark Join I/O Cost Model (`SPARK-17556`)
- `sortMergeJoin` ($3(A/n + B/n)$) beats `broadcastHashJoin` ($A/n + B/n + 2B$) when $(A/B + 1)/n < 1$ (`raw/articles/2020-06-28-my-notes-from-spark-ai-summit-2020-application-agnostic-talks.md`).

## Quantitative Benchmarks
- **`datafusion-distributed` (12× `c5n.2xlarge`)**: Heavy queries run **up to 10× faster** at equal compute cost vs. single-node DataFusion (`raw/articles/2026-10-01-how-we-extended-apache-datafusion-to-execute-one-query-across-many-machines.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Husky Columnar Event Store Architecture](../concepts/husky-columnar-event-store.md)
- [Data Completeness Monitoring and Continuous Formal Verification](../concepts/data-completeness-and-formal-verification.md)
