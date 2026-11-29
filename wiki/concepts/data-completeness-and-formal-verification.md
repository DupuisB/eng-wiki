---
topic: Data Completeness Monitoring and Continuous Formal Verification
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2013-01-20-exploring-tla-with-two-phase-commit.md
  - raw/articles/2014-03-08-snark-chord-and-trust-in-algorithms.md
  - raw/articles/2020-06-23-code-only-says-what-it-does.md
  - raw/articles/2022-04-11-simple-simulations-for-system-builders.md
  - raw/articles/2022-06-02-formal-methods-only-solve-half-my-problems.md
  - raw/articles/2022-07-29-getting-into-formal-specification-and-getting-my-team-into-it-too.md
  - raw/articles/2023-07-28-invariants-a-better-debugger.md
  - raw/articles/2024-04-17-formal-methods-just-good-engineering-practice.md
  - raw/articles/2024-11-20-how-we-use-formal-modeling-lightweight-simulations-and-chaos-testing-to-design-r.md
  - raw/articles/2026-07-01-how-we-measure-data-completeness-at-scale.md
  - raw/articles/2026-11-05-how-we-continuously-validate-formal-specifications-in-production.md
---

# Data Completeness Monitoring and Continuous Formal Verification

## Core Mechanisms

### 1. Segment-Based Data Completeness at Scale
- **Create/Ack in 60s buckets**: Decompose pipelines into intra/inter-service segments; emit `create` on entry and `ack` on exit indexed by ingestion time (watermarks fail on late data, loops, and replays). Combine sequential segments multiplicatively and parallel branches via **volume-weighted averages** (`raw/articles/2026-07-01-how-we-measure-data-completeness-at-scale.md`).
- **Zero-dependency storage**: Lock-free worker-per-shard in-memory storage (dozens of TB) + two-stage adaptive load-shedding bulletins + per-AZ differing sharding schemes (survived a major Kafka outage) (`raw/articles/2026-07-01-how-we-measure-data-completeness-at-scale.md`).

### 2. TLA+ + SimPy + Chaos Testing (Courier Queue)
- Multi-cluster FoundationDB sharding (8 FDB clusters, 4 per tenant = `8C4 = 70` tenants) verified via **TLA+/TLC** (5,515,710 states), **SimPy** discrete-event simulation (caught failover CPU oscillations), and `chaos-controller` staging fault injection (`raw/articles/2024-11-20-how-we-use-formal-modeling-lightweight-simulations-and-chaos-testing-to-design-r.md`).

### 3. Production Trace Checking (`FETCh`)
- Transpiles observable TLA+ specs (`TypeOK`, `\* fetch:u32`) into Rust monitors checking full state transitions (catching forbidden transitions that invariant-only checkers like PObserve miss). Decomposes global checks into process-local sidecars (`Router.tla`) + out-of-band RocksDB batch validators (`PlacementStorage.tla`) (`raw/articles/2026-11-05-how-we-continuously-validate-formal-specifications-in-production.md`).

### 4. Design-Time Verification, DST, and Invariants
- **Why Specs Catch What Proofs Miss**: Hand proofs missed 2 safety bugs in 30 lines of *Snark* (caught by Spin/PlusCal) and protocol bugs in *Chord* (caught by Alloy) (`raw/articles/2014-03-08-snark-chord-and-trust-in-algorithms.md`). Mutation-test TLA+ specs so weak invariants don't pass buggy models (`raw/articles/2013-01-20-exploring-tla-with-two-phase-commit.md`).
- **Executable Docs & Hyrum's Law**: Physalia used TLA+ as executable protocol docs (`raw/articles/2020-06-23-code-only-says-what-it-does.md`), and AWS verified aggressive optimizations upfront to avoid Hyrum's Law API lock-in (`raw/articles/2024-04-17-formal-methods-just-good-engineering-practice.md`, `raw/articles/2022-07-29-getting-into-formal-specification-and-getting-my-team-into-it-too.md`).
- **DST & Missing Quantitative Half**: TLA+/P omit tail latency, cost, and overload knees—pair them with ~170-line discrete-event simulations (`raw/articles/2022-04-11-simple-simulations-for-system-builders.md`, `raw/articles/2022-06-02-formal-methods-only-solve-half-my-problems.md`) and Deterministic Simulation Testing (`turmoil`) checking global invariants (HNSW reachability, monotonic Lambda GC roots) (`raw/articles/2023-07-28-invariants-a-better-debugger.md`).

## Quantitative Benchmarks
- **Completeness monitor**: Monitors **billions of payloads/sec**, stores hundreds of millions of unique IDs/sec, detects incidents in **<1 minute** (`raw/articles/2026-07-01-how-we-measure-data-completeness-at-scale.md`).
- **`FETCh` overhead**: `Router.tla` sidecar uses **p90 ~2% CPU, <0.2% RAM** across thousands of pods; `PlacementStorage.tla` validates millions of placements in **~1 hour on 1 CPU** and uncovered a **<0.01%** conflicting-placement bug that would have crashed backfill recovery (`raw/articles/2026-11-05-how-we-continuously-validate-formal-specifications-in-production.md`).

## Tensions & Trade-offs
- **Model sync cost vs. drift (2024-11-20, 2026-11-05)**: Updating TLA+/SimPy for every routine PR is prohibitive; update models only on architectural shifts and use `FETCh` to catch implementation drift in production (`raw/articles/2024-11-20-how-we-use-formal-modeling-lightweight-simulations-and-chaos-testing-to-design-r.md`, `raw/articles/2026-11-05-how-we-continuously-validate-formal-specifications-in-production.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Leaderless WAN Consensus, Distributed Query Execution, and Config Distribution](../concepts/distributed-consensus-and-query-engines.md)
- [Distributed Coordination Bounds and Physical Clocks](../concepts/distributed-coordination-bounds-and-leases.md)
- [Distributed System Design Review (CALISDO & Logical Redundancy)](../playbooks/distributed-system-design-review-calisdo.md)
