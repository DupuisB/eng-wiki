---
title: How we scaled metrics aggregation by moving durable state into storage
url: https://www.datadoghq.com/blog/engineering/how-we-scaled-metrics-aggregation/
published: '2026-11-17'
source: Datadog Engineering
tier: 2
---

Khayyam Guliyev

Manager II, Engineering

Each new generation of Datadog’s metrics aggregation system had to support roughly 10× the metrics volume of the generation before it. As volume grew, managing and recovering aggregation state became the system’s main scaling constraint.

Metrics aggregation must keep results correct even when data arrives late, data is delivered more than once, or processing is interrupted. Our original approach met that requirement by keeping historical state close to the processing work. It worked well at its initial scale, but continued growth made recovery, horizontal scaling, and day-to-day operations increasingly difficult.

We redesigned the system over three generations, moving from fixed partition ownership to transferable state and finally to a design in which storage reconciles partial aggregates, duplicate deliveries, and late data. This post explains how moving responsibility for durable correctness changed the system’s scaling and recovery model, why each architecture eventually reached its limit, and how the third-generation design allows the streaming layer to resume at the live edge without first restoring hours of historical aggregation state.

## [**Why metrics aggregation becomes a state-management problem**](#why-metrics-aggregation-becomes-a-state-management-problem)

Metrics arrive with many tags that describe where and how each measurement was produced. Those tags are useful, but customers do not always need every dimension to remain queryable.

Datadog lets customers [choose which tags remain queryable](https://docs.datadoghq.com/metrics/metrics-without-limits/) for a metric. Removing unnecessary tag dimensions reduces the volume of indexed custom metrics, which can lower costs and improve query performance while preserving mathematically accurate results across the dimensions that remain.

Consider a service running on 100 pods. Each pod reports a `service.request.duration` distribution with tags such as `env`, `region`, `service`, `endpoint`, and `pod_name`. Users may want to analyze service latency by region or endpoint without retaining a separate queryable series for every pod. By retaining only `env`, `region`, `service`, and `endpoint`, Datadog can merge the pod-level distributions into fewer indexed metric series while still calculating [globally accurate percentiles](https://docs.datadoghq.com/metrics/distributions/).

| Stage | Tags | Distribution sketch or result | 
|---|---|---|
| Before aggregation | `env:prod`, `region:us-east-1`, `service:api` ,`endpoint:/requests`, `pod_name:A` | Pod A distribution sketch containing many latency measurements | 
| Before aggregation | `env:prod`, `region:us-east-1`, `service:api`, `endpoint:/requests`, `pod_name:B` | Pod B distribution sketch containing many latency measurements | 
| After aggregation | `env:prod`, `region:us-east-1`, `service:api`, `endpoint:/requests` | One merged distribution containing the measurements from both pods | 

For distribution metrics, each source sends a compact [DDSketch](https://www.datadoghq.com/blog/engineering/computing-accurate-percentiles-with-ddsketch/) representing its observed values. These sketches can be merged without storing every individual measurement while preserving accurate percentile calculations.

The backend aggregation service must:

- Reduce timestamped data from N dimensions to M dimensions, where M is smaller than N.
- Aggregate data over short time windows, such as 10 seconds.
- Incorporate late-arriving data and safely handle duplicate messages by updating previously calculated results without double-counting.

Together, these requirements make the service stateful. For each aggregation window, it must remember which data it has already incorporated and track message identifiers so retries do not produce duplicate results. After a restart or failure, that state must remain available or be reconstructed before processing can continue correctly.

These requirements turn dimension reduction into a distributed systems problem. The aggregation service sits between metrics intake and storage:

The three designs that follow were neither one-to-one replacements nor limited to a single metric type. Static partitioning, for example, appeared in both point- and distribution-metric systems. We present the designs as three generations because they illustrate a broader architectural progression from fixed ownership to transferable state and, finally, to a streaming layer that delegates durable reconciliation to storage. Each addressed the same underlying problem: reducing metric dimensions while preserving correctness through retries, late data, failures, and recovery.

## [**The first generation: Stateful aggregation with static assignment**](#the-first-generation-stateful-aggregation-with-static-assignment)

Our first distributed aggregation service grew out of our experience operating [Kafka](https://kafka.apache.org/43/design/design/). It followed a familiar pattern: Consume payloads from a message broker, aggregate them, and pass the results to downstream storage.

Incoming payloads were partitioned deterministically so that payloads with the same key always landed on the same partition. The deployment topology was static, with a fixed set of partitions assigned to specific nodes.

For each payload, the service decoded and deduplicated the data, selected the configured tags, and merged the DDSketch into the corresponding aggregation bucket. Recent buckets were kept in memory, while [RocksDB](https://github.com/facebook/rocksdb) retained several hours of buckets and deduplication identifiers so late data could still be incorporated. The service periodically flushed the latest version of each bucket to downstream storage.

This design made every aggregation instance stateful. The system accepted late-arriving data within a bounded time window. After restarting without usable local state, an instance had to consume one full interval of data before it could begin flushing results. This warm-up period made restarts operationally disruptive.

Each statically assigned partition group had a leader and a follower. Both instances performed the aggregation work, but under normal conditions, only the leader wrote results downstream. If the leader failed, the follower could take over with minimal interruption because its state was nearly up to date. Rebuilding an instance from scratch, however, still required a full warm-up period. The resulting static ownership model looked like this:

The leader-follower model provided high availability, but both nodes performed the same aggregation work even though only the leader normally wrote downstream. This effectively doubled aggregation compute and made horizontal scaling difficult. Because partitions were assigned to specific deployments and instance sizes, adding replicas did not automatically redistribute the work.

When a partition became too large, engineers had to split its assignment manually. This required creating new partition ranges, updating configuration, deploying replacement leaders and followers, coordinating the cutover, verifying Kafka offsets and downstream output, and removing the old deployment. One documented split required approximately 1.5 hours of coordinated engineering work. The number of coordinated steps made the procedure brittle and introduced correctness risks.

This architecture provided a workable starting point and supported the platform through significant growth. Eventually, duplicated compute, manual scaling work, and the correctness risks of static assignment became the main constraints. The next generation had to separate partition ownership from individual instances and make aggregation state transferable.

## [**The second generation: Stateful aggregation with dynamic assignment**](#the-second-generation-stateful-aggregation-with-dynamic-assignment)

The second generation separated partition ownership from individual instances.

Instead of assigning fixed partition ranges to fixed deployments, Kafka could dynamically reassign partitions as cluster membership changed during restarts and scaling events. We used [sticky assignment](https://kafka.apache.org/36/javadoc/org/apache/kafka/clients/consumer/CooperativeStickyAssignor.html) to minimize unnecessary partition movement during restarts and short-lived disruptions.

Dynamic assignment removed the need to split partition assignments across fixed aggregation nodes, but it introduced a new problem. When a partition moved to another node, the new owner had to reconstruct its aggregation state before it could continue processing.

Each node maintained its local state in RocksDB. That state contained the aggregation buckets and deduplication information needed to incorporate late data and safely handle messages spanning several hours. Unlike the first-generation architecture, however, the local database was no longer the only copy. Each node continuously [uploaded incremental SSTable changes](https://github.com/facebook/rocksdb/wiki/How-to-backup-RocksDB) to blob storage, allowing another node to reconstruct the state after a reassignment.

Downloading the entire state after every reassignment would have been too expensive and slow. Because most data arrived on time, a node usually needed only the most recent state to resume processing current data. We divided the RocksDB state into time windows so that a new node could restore the most recent window first and load older windows only when late data required them. This allowed current processing to resume quickly while historical state was recovered on demand.

This design improved recovery performance and reduced overall costs. It also allowed us to adopt an [autoscaling model](https://www.datadoghq.com/blog/watermark-pod-autoscaler/) for capacity provisioning. The autoscaler had to consider more than CPU usage. It also needed to account for how much state would move, how long recovery would take, and whether the remaining nodes could continue processing while partitions were reassigned.

We tuned this behavior using heuristics developed through experiments. Scaling too slowly could leave the service unable to catch up with incoming data. Scaling too aggressively could trigger many simultaneous state restorations, increasing load instead of relieving it.

After the migration, we could support approximately 10× higher metrics volumes with minimal operational intervention.

As our customer workloads grew, state management became the system’s dominant source of complexity. Local databases, remote snapshots, recovery windows, and partition reassignment all had to work together correctly. Upstream incidents and large backfills could force many nodes to recover or expand their state simultaneously, making state recovery the next scaling bottleneck.

## [**Third generation: Best-effort streaming with storage-side reconciliation**](#third-generation-best-effort-streaming-with-storage-side-reconciliation)

The third generation began with a different premise: The streaming aggregation service did not need to own the final durable aggregate.

We had previously considered moving durable aggregation state into storage, but the earlier architecture worked well enough that the added storage complexity was difficult to justify. Once state recovery became a scaling and cost constraint, the trade-off changed.

We designed the new service so that aggregation and deduplication in the streaming layer were best-effort. During normal operation, it combined as much on-time data as possible and discarded retries it could recognize within its active window. Late data, backfills, and work that could not be completed immediately continued to storage instead of blocking the live pipeline. Durable correctness could no longer depend on the streaming layer remembering every prior input.

Our storage system has two tiers: one optimized for recent, real-time data and another for long-term storage. Both storage tiers had to understand a format that represents partial aggregates rather than individual points. Each partial aggregate identifies its series and time bucket, specifies how it should be combined with other contributions, and includes enough information to detect duplicate deliveries. The storage system groups contributions for the same series and bucket, removes duplicates, and combines the remaining results. It applies these rules whenever records are merged, both during reads across storage levels and during background compaction. Compaction progressively consolidates the results, while the same process incorporates late or out-of-order data without replaying the original stream or recovering the aggregation worker’s previous state. The representation is preserved as data moves from recent to long-term storage, keeping reconciliation consistent across both tiers.

This design changed the system’s correctness boundary. The aggregation service could prioritize current traffic without retaining several hours of durable state. Storage became responsible for combining results from the fast path with data arriving through slower paths.

This responsibility was not entirely new to the storage layer. Even before we introduced streaming pre-aggregation, [Datadog’s timeseries storage engine](https://www.datadoghq.com/blog/engineering/rust-timeseries-engine/) had to reconcile late and out-of-order writes. Extending that purpose-built reconciliation path allowed us to move durable aggregation state out of the streaming service instead of reproducing the same responsibility in each worker’s RocksDB database.

Retries and partial failures still had to be handled correctly. Reprocessing the same input could not change the final result, and query results could not depend on whether data was aggregated in the streaming layer or deferred to storage. The system remained stateful, but its durable state moved to a layer designed to retain and reconcile it.

Moving durable correctness into storage also changed the recovery model. The streaming layer could reset to the live edge while storage reconciled the deferred data outside the live processing path.

Removing durable local state changed the system’s cost model as well. Streaming workers no longer needed disks sized for several hours of RocksDB state, continuously uploaded incremental state, or downloaded large snapshots whenever partitions moved. This allowed us to provision the streaming fleet for current traffic rather than for the worst-case cost of restoring many stateful workers simultaneously.

This generation also marked our first use of [Datadog’s Streaming Platform](https://www.datadoghq.com/blog/engineering/streaming-platform-kafka-custom-abstractions/) for an aggregation service. Operating Kafka directly required custom tooling for recovery, consumer-group management, state inspection, overload handling, and resetting consumers to the live edge. These capabilities were necessary, but maintaining them was not where the aggregation team wanted to spend its time. Moving to a platform that provided them eliminated much of that operational work and allowed the team to focus on the aggregation system itself.

The rollout validated the new recovery model in production. During one incident, we needed to reset processing to the live edge. An operator performed the reset directly through the Streaming Platform UI while storage handled the deferred aggregation work.

That incident demonstrated the architecture’s main benefit: Restoring current traffic no longer required reconstructing all historical aggregation state first. Across the three generations, durable state moved from fixed consumers to dynamically assigned consumers and, finally, into storage for reconciliation.

## [**How the architecture evolved**](#how-the-architecture-evolved)

| Generation | Partition ownership | Durable state location | Recovery model | Main limitation | 
|---|---|---|---|---|
| First | Static | Local RocksDB | Follower takeover or, when rebuilding, process one late-arrival window before flushing | Disruptive restarts, manual partition splitting, and duplicated compute | 
| Second | Kafka-managed dynamic assignment | Local RocksDB backed up to blob storage | Restore recent state first and load older windows on demand | Recovery cost and state-management complexity | 
| Third | Platform-managed dynamic assignment | Timeseries storage | Resume at the live edge and reconcile deferred data in storage | Reconciliation complexity in storage and query paths | 

No design was universally better. Each matched the scale and operational constraints the system faced at the time.

## [**Moving state out of the critical recovery path**](#moving-state-out-of-the-critical-recovery-path)

Across three generations, the central challenge was deciding where state should live and how much had to be recovered before processing could continue. Static ownership kept correctness local, but scaling required engineers to change the deployment topology manually. **A correctness constraint had become a scaling constraint.** Making state transferable enabled dynamic scaling, but moving and reconstructing it eventually became the next bottleneck.

The third architecture changed the recovery model. The streaming layer can resume at the live edge without first restoring hours of historical state, while storage reconciles partial aggregates, duplicate deliveries, late data, and backfills. We can now provision the streaming fleet for current traffic instead of the worst-case cost of restoring many stateful workers at once.

The broader lesson is that state does not have to disappear for a processing layer to become easier to scale. When recovery becomes a bottleneck, moving state between workers may not be enough. Placing durable state in a layer designed to retain and reconcile it can preserve correctness while keeping historical state out of the critical path for current work.

If you’re interested in building distributed systems that process metrics at scale, [**we’re hiring**](https://careers.datadoghq.com/all-jobs/?s=distributed%20systems&parent_department_Engineering%5B0%5D=Engineering&utm_source=engblog&utm_medium=corpsite&utm_campaign=engcommunity-2026-storage-tags&gh_src=hm4uekgj1us).

## [Acknowledgments](#acknowledgments)

This post reflects the collective expertise and work of current and former members of the metrics aggregation team. Although I wrote the final draft, many others shaped the technical direction, contributed code, drove the implementation, and operated these systems in production.

Special thanks to Artem Krylysov, Christian Damianidis, David Dos Santos, and Dmitriy Gromov for reviewing the post, and to Cecil Gregg, Chelsea Liu, Edward Farber, Evan Bender, Ivy Cao, Javier Arguello Sosa, Joel Barciauskas, Justin Jaffray, Mathias Thomas, Pawel Knap, Quentin François, Rohan Pillai, Shang Wang, Stefan Karaivanov, Vivek Nelamangala, and the many others who helped design, build, migrate, and operate these systems over the years.
