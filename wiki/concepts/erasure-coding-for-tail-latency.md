---
topic: Erasure Coding for Tail Latency
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2023-01-06-erasure-coding-versus-tail-latency.md
  - raw/articles/2023-05-23-container-loading-in-aws-lambda.md
---

# Erasure Coding for Tail Latency

$k$-of-$M$ Maximum Distance Separable (MDS) erasure coding cuts both tail and median read latency while avoiding the $2\times$ storage cost and traffic-amplification storms of hedged requests (`raw/articles/2023-01-06-erasure-coding-versus-tail-latency.md`, `raw/articles/2023-05-23-container-loading-in-aws-lambda.md`).

## Hedged Requests vs. $k$-of-$M$ Erasure Coding
- **Hedged Requests Trade-off**: Immediate hedging costs $2\times$ requests and $2\times$ storage; deferred hedging (at p95) risks $2\times$ load storms during correlated latency spikes unless gated by a token bucket (e.g., 5% cap) (`raw/articles/2023-01-06-erasure-coding-versus-tail-latency.md`).
- **MDS Erasure Coding**: Splitting an object into $M=5$ shards reconstructible from any $k=4$ incurs only **20% storage overhead** (vs. 100% for 2× replication) and **$\le 20\%$ extra bandwidth** (`raw/articles/2023-01-06-erasure-coding-versus-tail-latency.md`).
- **Production Benchmark (Lambda / SnapStart Storage)**: 4-of-5 erasure coding sharply cuts tail latency *and* reduces **median (p50) latency by ~20%** compared to 4-of-4 parallel fetches (`raw/articles/2023-01-06-erasure-coding-versus-tail-latency.md`).

## Cache Resilience & Load Spreading
- **L2 Cache Protection**: In AWS Lambda's 10 GiB container-loading L2 cache, splitting 512 KiB chunks into $M$ erasure-coded parts ($M - k \ge 1$) eliminates the 5× miss-rate spike (99%+ $\to$ 95% on 1/20 node loss) in consistent-hashed caches and enables zero-impact rolling deployments (`raw/articles/2023-05-23-container-loading-in-aws-lambda.md`).
- **Load Spreading**: Low-$k$, high-$M$ configurations (e.g., $k=2, M=10$) spread reads across more backends while delivering exponential availability gains at linear storage cost (`raw/articles/2023-01-06-erasure-coding-versus-tail-latency.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Tail Latency and Queuing Dynamics](../concepts/tail-latency-and-queuing-dynamics.md)
- [Circuit Breakers and Adaptive Retries](../concepts/circuit-breakers-and-adaptive-retries.md)
- [Firecracker MicroVM Isolation and Snapshot Cloning](../concepts/firecracker-microvm-isolation-and-cloning.md)
