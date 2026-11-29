---
topic: Circuit Breakers and Adaptive Retries
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2015-03-21-jitter-making-things-better-with-randomness.md
  - raw/articles/2022-02-16-will-circuit-breakers-solve-my-problems.md
  - raw/articles/2022-02-28-fixing-retries-with-token-buckets-and-circuit-breakers.md
  - raw/articles/2022-08-11-what-is-backoff-for.md
---

# Circuit Breakers and Adaptive Retries

Retries improve single-request success under transient faults ($x^N$ failure rate for $N$ retries) but amplify offered load up to $(1+N)\times$ during sustained overload (`raw/articles/2022-02-28-fixing-retries-with-token-buckets-and-circuit-breakers.md`).

## Backoff + Jitter Limits
- **Breaking Synchronization**: Exponential backoff alone synchronizes independent clients into periodic contention spikes (Floyd & Jacobson 1994); adding random **jitter** decorrelates retries (`raw/articles/2015-03-21-jitter-making-things-better-with-randomness.md`).
- **Bounded vs. Unbounded Clients**: Backoff + jitter spreads *short* spikes, but under *sustained* overload it reduces total load only for **bounded sequential clients** (e.g., queue workers where delaying a retry delays the next first try). For **unbounded/async clients**, per-request backoff has near-zero effect on traffic amplification (`raw/articles/2022-08-11-what-is-backoff-for.md`).

## Retry Token Buckets vs. Retry Circuit Breakers
Discrete-event simulations (100 clients, 1 service) comparing retry-only policies (first attempts always sent) (`raw/articles/2022-02-28-fixing-retries-with-token-buckets-and-circuit-breakers.md`):
- **Retry Circuit Breaker**: Trips retries off above a failure threshold. Produces 0 extra load at 100% failure, but suffers **modality** (oscillating on/off) and **premature tripping** (~half the target failure rate) from local sampling variance.
- **Adaptive Retry (Token Bucket)**: Each success deposits fractional tokens (e.g., `0.1`) into a capped bucket; each retry consumes `1` token. Matches $N$ retries below ~10% failure and smoothly degrades to ~`0.1` retries above 10% without modal oscillation.
- **Serverless / High-Client-Count Pathology**: As fixed RPS splits across more short-lived clients (10 $\to$ 1,000), per-client estimates diverge: circuit breakers trip too early (collapsing to 0 retries), while full-initialized token buckets deplete too slowly (converging to $N$ retries) (`raw/articles/2022-02-28-fixing-retries-with-token-buckets-and-circuit-breakers.md`).

## Partial Failure & Circuit-Breaker Blast Radius
Scale-out sharded DBs (`A–H`, `I–R`, `S–Z`) and cell architectures are built to fail *partially* (`raw/articles/2022-02-16-will-circuit-breakers-solve-my-problems.md`). A client-side circuit breaker aggregating errors across all keys either trips globally—turning a single hot-key shard outage into a **total outage**—or never trips. Per-shard client breakers break resharding encapsulation; server-returned per-prefix overload hints work but add protocol complexity (`raw/articles/2022-02-16-will-circuit-breakers-solve-my-problems.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Metastable Failures in Distributed Systems](../concepts/metastable-failures-in-distributed-systems.md)
- [Tail Latency and Queuing Dynamics](../concepts/tail-latency-and-queuing-dynamics.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
