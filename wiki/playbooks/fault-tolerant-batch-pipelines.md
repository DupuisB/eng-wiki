---
topic: Fault-Tolerant Batch Data Pipelines
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md
  - raw/articles/2020-06-17-why-are-my-airflow-jobs-running-one-day-late.md
  - raw/articles/2020-07-05-my-notes-from-spark-ai-summit-2020-application-specific-talks.md
---

# Fault-Tolerant Batch Data Pipelines

Reliability in batch pipelines is defined by **meeting downstream latency SLAs consistently**, not by zero intermediate crashes (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).

## Core Mechanisms

### 1. Ephemeral Per-Pipeline Clusters
Instead of a single multi-tenant Hadoop/Spark cluster, isolate each pipeline onto its own short-lived cluster orchestrated by Luigi (workflow management) and Spark workers (compilation/submission):
- **Hardware & version isolation**: Tune instance families per job (CPU-optimized vs. memory-optimized) and roll out Hadoop/Spark upgrades gradually per pipeline without cross-job breakage (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).
- **Continuous monitoring across ephemeral infra**: Pass persistent job tags at EMR cluster creation so monitoring agents attach the same job identity to metrics even as underlying clusters spin up and tear down (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).

### 2. Vertical & Horizontal Job Decomposition
Avoid long-running monolithic jobs where a late node failure discards hours of compute:
- **Vertical splitting (S3 checkpointing)**: Separate transformations into discrete jobs that persist intermediate state to object storage (e.g., high-resolution aggregation checkpointed to S3 as Parquet, followed by a second job writing the query-optimized custom format) (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).
- **Horizontal sharding**: Partition inputs into shards (groups of Kafka partitions) processed by separate jobs. Dynamically adjust shard-to-job ratios or isolate large/sensitive customer shards into dedicated jobs to bound blast radius (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).

### 3. Three-Layer Observability
1. **System metrics**: Track node disk usage (nodes filling disk fail jobs) and per-executor memory heatmaps (identify sudden drops from OOM kills) (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).
2. **Job metrics**: Alert on Spark failed-task counts (catches jobs stuck in retry loops) and emit stage-specific custom metrics to localize stalls (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).
3. **Data latency metrics**: Run a scheduled check every **5 minutes** inspecting S3 output timestamps to report lag against SLA deadlines (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).

### 4. Graceful Degradation on SLA Miss
When pre-aggregation pipelines miss a deadline, route queries to raw underlying data rather than failing dashboards—trading slightly higher query latency for continued availability (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).

### 5. Airflow Scheduling Semantics, `Sputnik` Schema Safety, & Swim-Lane Testing
- **Airflow Period-End Triggering**: Airflow runs *one `schedule_interval` after `start_date`* (unlike cron's period-start), causing operators to misread normal `2020-06-14` runs starting `2020-06-15 00:00` as a 1-day lag (`raw/articles/2020-06-17-why-are-my-airflow-jobs-running-one-day-late.md`).
- **Airbnb `Sputnik` & Netflix Swim Lanes**: `Sputnik` normalizes DataFrame schemas to fix Spark `HiveWriter`'s positional-column corruption bug (`SPARK-14543`); Netflix runs `dev` vs. `master` in parallel swim lanes + KS drift checks, catching **80%** of issues proactively and cutting **15%** unused column storage (`raw/articles/2020-07-05-my-notes-from-spark-ai-summit-2020-application-specific-talks.md`).

## Quantitative Benchmarks & Scale
- **Throughput**: Trillions of data points processed daily (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).
- **Cluster lifecycle**: Dozens of concurrent clusters at peak with an average lifespan of **~3 hours** (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).
- **Decomposition impact**: Splitting the rollup pipeline avoided a monolithic **>14-hour** single job (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).
- **Spot savings**: AWS Spot instances reduce compute cost by **up to 80%** vs. on-demand (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).

## Failure Modes
- **Spot preemption / hardware loss**: Mid-job node termination wipes uncheckpointed local state.
- **Resource exhaustion**: Disk-full nodes and Spark executor OOMs.
- **Silent retry stalls**: Spark task retries masking a permanently wedged stage until an SLA is breached.
- **Upstream/code regressions**: Delayed or corrupted input data, unexpected volume spikes, or bad code deployments (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).

## Tensions & Trade-offs
- **Performance vs. fault tolerance (2019-04-02)**: Splitting jobs and checkpointing intermediate Parquet data to S3 incurs job startup latency and object-store I/O overhead compared to caching intermediates locally on a single cluster (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).
- **Cost vs. availability (2019-04-02)**: Spot instances deliver up to 80% savings but act like chaos monkeys; pipelines must be decomposed to survive preemption, with operational runbooks to fall back to on-demand clusters or scale up cluster size when spot capacity tightens (`raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Kafka at Scale, Partition Placement, and Multi-Tenant Log Delivery](../concepts/kafka-at-scale-and-log-delivery.md)
- [Data Completeness Monitoring and Continuous Formal Verification](../concepts/data-completeness-and-formal-verification.md)
- [ML Feature Stores and Point-in-Time Correctness](../concepts/ml-feature-stores.md)
