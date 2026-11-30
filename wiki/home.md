---
title: Engineering Knowledge Wiki
---

# Engineering Knowledge Wiki

Welcome. This wiki is a living synthesis of hundreds of production post-mortems, systems architecture papers, ML field notes, and engineering talks—distilled for builders who care about shipping fast, reliable, verifiable software in the age of coding agents.

Everything we ingest and synthesize is anchored on our **[16 Focus Pillars](pillars.md)**—the core disciplines that separate durable, high-leverage agentic engineering from hype: multi-agent orchestration, context hygiene, Skills and MCP design, token and cost ROI, deterministic verification loops, anti-slop diff hygiene, sandboxing, debugging, UX/UI and 3D design loops, and preserving human architectural ownership.

Because humans and AI agents read very differently, this site is intentionally built in **two layers**:

- **Start here with the seven Synthesis Guides** below. They are written as readable narratives—focused on intuition, real-world failure stories, and how ideas fit together—so you can get oriented over a cup of coffee before diving into the weeds.
- **Drop into the Reference Layer** whenever you need exact numbers, formulas, or runbooks. Every [Playbook](playbooks/agentic-coding-and-migrations.md), [Concept](concepts/metastable-failures-in-distributed-systems.md), and [Watchlist](watchlist/eval-awareness-and-contamination.md) page is deliberately tight and mechanism-dense, with verified citations back to the immutable primary sources in `raw/`.

## Seven Ways Into the Wiki

Not sure where to start? Pick the problem currently on your desk:

- **Building or wrangling coding agents?** Start with [Agentic Systems & AI-Native Engineering](guides/agentic-systems-and-ai-engineering.md)—the primary home for our core agentic focus pillars, covering orchestration and always-on autonomous agents, context engineering, `SKILL.md` evals and lockfiles, MCP/token ROI, external verification oracles, anti-slop code and prose review seams, and OS/VM sandboxes.
- **Teaching agents to design UIs or 3D/CAD models?** Open [Agentic UI, 3D/CAD, & Visual Verification](guides/agentic-ui-3d-and-visual-verification.md) for anti-slop frontend skills, `DESIGN.md` and Figma MCP grounding, browser verification loops, VLM visual judges, calibrated trust UX, parametric `CadQuery` generation, and scaling 3D visual verifiers.
- **Chasing a strange outage or tail-latency cliff?** Read [Distributed Systems & Operational Resilience](guides/distributed-systems-and-resilience.md) for the mental models behind metastable collapse, static stability, adaptive retries, and safe rollouts.
- **Designing or splitting stateful storage?** Open [Databases, Storage Engines, & Data Pipelines](guides/databases-storage-and-data-pipelines.md) to trace how modern systems unbundle compute, logs, and object storage—down to NVMe queues and `blktrace`.
- **Trying to make ML, search, or LLM evals trustworthy?** Head to [Applied ML, Search/RecSys, & Evaluation Rigor](guides/applied-ml-recsys-and-evaluation.md) for heuristics-first baselines, point-in-time features, counterfactual debiasing, and receipt-grounded verification.
- **Squeezing performance out of hardware or telemetry?** Explore [Runtimes, Hardware Performance, & Observability](guides/systems-performance-and-observability.md) for x86 cache lines, Rust/Go/Firecracker trade-offs, continuous profiling, and DDSketch percentiles.
- **Hardening security or scaling an engineering org?** Visit [Security, Edge Defense, & Engineering Leverage](guides/security-edge-and-engineering-ops.md) for eBPF, supply-chain attestations, edge CVE shielding, CI acceleration, and preserving human skill and ownership as teams scale.

## Browse Deeper

If you already know the exact topic you want, press **⌘K / Ctrl+K** to search locally across every page, inspect our [16 Focus Pillars & Coverage Map](pillars.md) to see where coverage is strong and where gaps remain, browse the [Full Catalog](index.md) for one-line summaries of every page, or check recent ingestion and synthesis passes in the [Knowledge Log](log.md).
