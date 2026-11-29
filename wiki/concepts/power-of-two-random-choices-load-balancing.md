---
topic: Power-of-Two Random Choices & Stateless Load Balancing
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2012-01-17-the-power-of-two-random-choices.md
  - raw/articles/2018-01-01-balls-into-bins-in-distributed-systems.md
  - raw/articles/2024-03-25-finding-needles-in-a-haystack-with-best-of-k.md
  - raw/articles/2026-02-25-sfq-simple-stateless-stochastic-fairness.md
---

# Power-of-Two Random Choices & Stateless Load Balancing

Stateless distributed dispatchers avoid centralized bottlenecks and coordination overhead, but naive random placement suffers balls-into-bins hotspotting while naive "pick-the-best" suffers stale-state herding (`raw/articles/2012-01-17-the-power-of-two-random-choices.md`, `raw/articles/2018-01-01-balls-into-bins-in-distributed-systems.md`).

## Balls-into-Bins Skew
- Throwing $M$ requests randomly into $N$ bins yields expected max load $\Theta(\log N / \log \log N)$ when $M = N$ (`raw/articles/2018-01-01-balls-into-bins-in-distributed-systems.md`).
- For $N = 100$ bins: at $M = 100$, expected max is **4.2** ($>4\times$ mean); at $M = 1,000$, **18.8** (+88%); at $M = 100,000$, skew drops to **+8%** (`raw/articles/2018-01-01-balls-into-bins-in-distributed-systems.md`).

## Best-of-2 vs. Pick-the-Best & Stale State
- **Herding Failure Mode**: Picking the least-loaded server from cached load snapshots causes all clients to herd onto the quietest server until the next refresh (`raw/articles/2012-01-17-the-power-of-two-random-choices.md`).
- **Best-of-2 ($k=2$)**: Sampling $k=2$ workers without replacement and picking the less-loaded one runs in $O(1)$ time with zero inter-dispatcher coordination. Across cached refresh intervals $N \in [10, 70]\text{ s}$ (10 servers, 1 req/s, 8 s service), best-of-2 beats random, best-of-3, and pick-the-best (`raw/articles/2012-01-17-the-power-of-two-random-choices.md`).

## Capacity-Limit Breakdown & SFQ Composition
- **Hard Capacity Ceiling ($c$)**: When workers have hard concurrency limit $c$ and utilization $U = m/(nc) \to 1$, the chance of 0 free slots in $k$ samples is $\binom{nU}{k}/\binom{n}{k}$ (`raw/articles/2024-03-25-finding-needles-in-a-haystack-with-best-of-k.md`). For $c = 10$, best-of-2 beats random with zero retries; for $c = 1$, best-of-2 is only ~30% better than random and degrades to $O(m)$ retries near full utilization (`raw/articles/2024-03-25-finding-needles-in-a-haystack-with-best-of-k.md`).
- **SFQ + Shuffle Sharding + Best-of-2**: Used in AWS Lambda's shared event-invoke queues (`raw/articles/2024-11-14-ten-years-of-aws-lambda.md`), Stochastic Fairness Queuing (SFQ, McKenney 1990) hashes `customer_id` into $O(1)$ round-robin queues, maps each tenant to 2 queues, enqueues to the shorter one, and periodically perturbs the hash to break persistent noisy-neighbor collisions (`raw/articles/2026-02-25-sfq-simple-stateless-stochastic-fairness.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Tail Latency and Queuing Dynamics](../concepts/tail-latency-and-queuing-dynamics.md)
- [Metastable Failures in Distributed Systems](../concepts/metastable-failures-in-distributed-systems.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
