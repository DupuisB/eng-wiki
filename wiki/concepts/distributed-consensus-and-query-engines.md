---
topic: Leaderless WAN Consensus, Distributed Query Execution, and Config Distribution
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2025-06-17-how-we-scaled-fast-reliable-configuration-distribution-to-thousands-of-workload.md
  - raw/articles/2026-10-01-how-we-extended-apache-datafusion-to-execute-one-query-across-many-machines.md
  - raw/articles/2026-11-11-choosing-quepaxa-an-unusual-consensus-algorithm.md
---

# Leaderless WAN Consensus, Distributed Query Execution, and Config Distribution

## Core Mechanisms

### 1. QuePaxa: Leaderless WAN Consensus (Cloudflare Meerkat)
- **Why Raft/Multi-Paxos fail on WANs**: Fault-detection timeouts (5–10× RTT, ~1 s+) cannot distinguish latency spikes from crashes, causing metastable election storms (`raw/articles/2026-11-11-choosing-quepaxa-an-unusual-consensus-algorithm.md`).
- **Constructive interference + client hedging**: QuePaxa replaces leader elections with an *optional* leader (exclusive max priority $\rightarrow$ **1 RTT** fast path) and 4-phase rounds with randomized priorities + client-side hedge timeouts (e.g., **5 ms** on a 100 ms WAN only adds proposers, never stalls) (`raw/articles/2026-11-11-choosing-quepaxa-an-unusual-consensus-algorithm.md`).

### 2. Physical-Plan Query Distribution (`datafusion-distributed`)
- Operates exclusively on Apache DataFusion's **physical plan** (leaving SQL/logical planning untouched), splitting at network boundaries into Stages/Tasks (`DistributedLeafExec`, `NetworkCoalesceExec`, `NetworkShuffle`) over **Arrow Flight** zero-copy streams, with cost-based single-node fallback (`raw/articles/2026-10-01-how-we-extended-apache-datafusion-to-execute-one-query-across-many-machines.md`).

### 3. Static-Stability Config Distribution (`context-publisher`)
- For small (MBs), slow-moving (thousands of edits/day) metadata, embed a mutable local **RocksDB** in every container fed by two always-exercised paths: (1) **~10-min** full RocksDB snapshot blobs in S3 (required at startup) + (2) real-time Kafka updates (`<1 ms` local reads, `<1%` publisher overhead, zero runtime DB dependency) (`raw/articles/2025-06-17-how-we-scaled-fast-reliable-configuration-distribution-to-thousands-of-workload.md`).

## Quantitative Benchmarks
- **QuePaxa**: **>95%** of multi-continent decisions take the **1 RTT** fast path; slow path drops throughput at most to **1/3** (3 RTTs) with **zero full stalls** (`raw/articles/2026-11-11-choosing-quepaxa-an-unusual-consensus-algorithm.md`).
- **`datafusion-distributed` (12× `c5n.2xlarge`)**: Heavy queries run **up to 10× faster** at equal compute cost vs. single-node DataFusion (`raw/articles/2026-10-01-how-we-extended-apache-datafusion-to-execute-one-query-across-many-machines.md`).

## Tensions & Trade-offs
- **Hedge timeout vs. bandwidth (2026-11-11)**: Aggressive 5 ms hedge timeouts eliminate WAN stalls at higher broadcast traffic (`raw/articles/2026-11-11-choosing-quepaxa-an-unusual-consensus-algorithm.md`).
- **Always-exercised dual paths vs. bimodal fallbacks (2025-06-17)**: Untested "fall back to central DB" paths DDoS the DB during outages; S3 + Kafka dual paths stay continuously tested (`raw/articles/2025-06-17-how-we-scaled-fast-reliable-configuration-distribution-to-thousands-of-workload.md`).
