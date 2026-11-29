---
topic: Kubernetes Job Overhead, KSM Scaling, and Network Latency Debugging
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2021-02-22-how-we-minimized-the-overhead-of-kubernetes-in-our-job-system.md
  - raw/articles/2021-10-15-our-journey-taking-kubernetes-state-metrics-to-the-next-level.md
  - raw/articles/2022-04-13-its-always-dns-except-when-its-not-a-deep-dive-through-grpc-kubernetes-and-aws-n.md
  - raw/articles/2023-05-26-not-just-another-network-latency-issue-how-we-unraveled-a-series-of-hidden-bottl.md
  - raw/articles/2024-05-09-it-s-always-tcp-nodelay-every-damn-time.md
---

# Kubernetes Job Overhead, KSM Scaling, and Network Latency Debugging

## Core Mechanisms & Benchmarks

### 1. Minimizing K8s Worker-Coordinator Overhead
- **Measure Idle CPU %, not load average**: Microsecond K8s daemon polling inflates Linux load average; `containerd-shim` costs only **10 ms CPU/pod/s** and **1–5 MB RAM/pod**. Lowering `requests` (`1 core` $\rightarrow$ `100m`, `500mb` RAM) for 6 pods/node and halving parent-worker polling delay cut cluster size from **200 $\rightarrow$ 138 nodes** (38% overhead vs. raw VMs, ~15–20% from kernel 5.0 CPU mitigations) (`raw/articles/2021-02-22-how-we-minimized-the-overhead-of-kubernetes-in-our-job-system.md`).

### 2. Embedding `kube-state-metrics` (KSM v2)
- Refactored KSM into a vendored Go library inside Datadog Cluster Agent / Cluster Check Runners, eliminating HTTP `/metrics` text serialization and Python check overhead. Cut Pods collection (**~1M metrics**) by **15×** (**~3 min $\rightarrow$ 12 s**) while **halving CPU/RAM** (`raw/articles/2021-10-15-our-journey-taking-kubernetes-state-metrics-to-the-next-level.md`).

### 3. Multi-Layer Network Latency & Conntrack Cascades
- **gRPC + Cilium RPF + VPC Conntrack (`node-local-dns` outage)**: Switching gRPC to `round_robin` exposed a 300 ms reconnect backoff; ~900 clients flooded deleted pod IPs with **30,000 SYN/sec** during the 30–60 s DNS window. Because Cilium's `ens6` had no host IP (`no_addr`), Linux RPF loose mode (`rpf=2`) fell back to strict mode (`-EXDEV`) and silently dropped SYNs—exhausting **AWS VPC hypervisor conntrack** (`conntrack_allowance_exceeded`) while host `conntrack` stayed `<60k`. Fix: default gRPC backoff + Cilium `unreachable` route (`cilium#18505`) (`raw/articles/2022-04-13-its-always-dns-except-when-its-not-a-deep-dive-through-grpc-kubernetes-and-aws-n.md`).
- **Four layered rollout latency bottlenecks**: Fixing (1) Envoy 2-core CPU throttling, (2) Linux ENA single-queue kernel bug (`cilium#18311`), (3) EC2 hypervisor `bw_*_allowance_exceeded` (network-optimized instances), and (4) `preStop` maintenance-mode draining cut remote-cache `p99` from **>1 s to <100 ms** and allowed scaling down the cache **6×** (`raw/articles/2023-05-26-not-just-another-network-latency-issue-how-we-unraveled-a-series-of-hidden-bottl.md`).

### 4. `TCP_NODELAY` vs. Nagle + Delayed ACK Stalls
- Nagle's algorithm + Delayed ACK deadlock pipelined request-response protocols for 1 RTT (~500 µs intra-DC, ms cross-AZ); enable `TCP_NODELAY` by default in latency-sensitive distributed systems and avoid non-portable `TCP_QUICKACK` (`raw/articles/2024-05-09-it-s-always-tcp-nodelay-every-damn-time.md`).

## Tensions & Trade-offs
- **Standalone HTTP KSM vs. embedded Go library (2021-10-15)**: Embedding eliminates serialization bottlenecks at scale, requiring the Agent runner to support long-running stateful threads (`raw/articles/2021-10-15-our-journey-taking-kubernetes-state-metrics-to-the-next-level.md`).

## Related Pages
- [Guide: Distributed Systems & Operational Resilience](../guides/distributed-systems-and-resilience.md)
- [Gossip/CRDT State Synchronization and Lazy Overlay Routing](../concepts/gossip-crdt-state-synchronization.md)
- [Tail Latency and Queuing Dynamics](../concepts/tail-latency-and-queuing-dynamics.md)
- [Correlated Global Outages, Incident Response, and Graceful Degradation](../concepts/correlated-global-outages-and-recovery.md)
