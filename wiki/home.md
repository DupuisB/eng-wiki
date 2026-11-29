---
title: Engineering Knowledge Wiki
---

# Engineering Knowledge Wiki

Welcome. This wiki is a living synthesis of hundreds of production post-mortems, systems architecture papers, ML field notes, and engineering talks—distilled for builders who care about shipping fast, reliable, verifiable software.

Because humans and AI agents read very differently, this site is intentionally built in **two layers**:

- **Start here with the six Synthesis Guides** below. They are written as readable narratives—focused on intuition, real-world failure stories, and how ideas fit together—so you can get oriented over a cup of coffee before diving into the weeds.
- **Drop into the Reference Layer** whenever you need exact numbers, formulas, or runbooks. Every [Playbook](playbooks/agentic-coding-and-migrations.md), [Concept](concepts/metastable-failures-in-distributed-systems.md), and [Watchlist](watchlist/ai-eval-and-model-risks.md) page is deliberately tight and mechanism-dense, with verified citations back to the immutable primary sources in `raw/`.

## Six Ways Into the Wiki

Not sure where to start? Pick the problem currently on your desk:

- **Building or wrangling coding agents?** Start with [Agentic Systems & AI-Native Engineering](guides/agentic-systems-and-ai-engineering.md) to see why context budgets, external test oracles, and OS/VM sandboxes matter far more than clever prompts.
- **Chasing a strange outage or tail-latency cliff?** Read [Distributed Systems & Operational Resilience](guides/distributed-systems-and-resilience.md) for the mental models behind metastable collapse, static stability, adaptive retries, and safe rollouts.
- **Designing or splitting stateful storage?** Open [Databases, Storage Engines, & Data Pipelines](guides/databases-storage-and-data-pipelines.md) to trace how modern systems unbundle compute, logs, and object storage—down to NVMe queues and `blktrace`.
- **Trying to make ML, search, or LLM evals trustworthy?** Head to [Applied ML, Search/RecSys, & Evaluation Rigor](guides/applied-ml-recsys-and-evaluation.md) for heuristics-first baselines, point-in-time features, counterfactual debiasing, and receipt-grounded verification.
- **Squeezing performance out of hardware or telemetry?** Explore [Runtimes, Hardware Performance, & Observability](guides/systems-performance-and-observability.md) for x86 cache lines, Rust/Go/Firecracker trade-offs, continuous profiling, and DDSketch percentiles.
- **Hardening security or scaling an engineering org?** Visit [Security, Edge Defense, & Engineering Leverage](guides/security-edge-and-engineering-ops.md) for eBPF, supply-chain attestations, edge CVE shielding, CI acceleration, and high-leverage team design.

## Browse Deeper

If you already know the exact topic you want, press **⌘K / Ctrl+K** to search locally across every page, browse the [Full Catalog](index.md) for one-line summaries of all 90 pages, or inspect recent ingestion and synthesis passes in the [Knowledge Log](log.md).
