---
topic: Targeted DNS Zone Builds and DNS Failure Modes
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-10-21-why-i-switched-from-netlify-back-to-github-pages.md
  - raw/articles/2026-11-02-how-we-halved-dns-build-delay-and-cut-memory-use-by-85.md
  - raw/articles/2026-11-17-quad9s-withdrawal-from-france-a-canary-in-the-coal-mine.md
---

# Targeted DNS Zone Builds & DNS Failure Modes

## Core Mechanisms & Benchmarks

### 1. Targeted DNS Zone Builds (Cloudflare)
- Replaced frequent full-zone builds (~700 record + ~100 setting events/s, mega-zones >20M records) with a **Targeted Build Planner** (5 build types, byte-for-byte identical to full builds), two-phase plan+verify against fresh DB snapshots, unified per-zone scheduler with Kafka soft-committing, and dark-Quicksilver mirror validation. **92.95%** avoided full builds; peak memory fell **85%** (79 $\rightarrow$ 12 GiB), p99 delay fell **12×** (14.6 $\rightarrow$ 1.21 min), median **halved** (7.7 $\rightarrow$ 3.3 s) (`raw/articles/2026-11-02-how-we-halved-dns-build-delay-and-cut-memory-use-by-85.md`).

### 2. DNS-Layer Blocking & Migration Failure Modes
- **DNS-layer blocking (`Quad9` France withdrawal)**: Court-ordered copyright DNS blocking forced Quad9 (`9.9.9.9`) out of France; because Quad9 doesn't log users, hardcoded IoT/hospitals suffer silent outages while users bypass blocks in <1 min (`raw/articles/2026-11-17-quad9s-withdrawal-from-france-a-canary-in-the-coal-mine.md`).
- **DNS migration pitfalls**: Nameserver cuts to hosts that don't auto-migrate MX records (e.g., Netlify) silently bounce email for days; pairing external proxy Origin certs with another host's TLS can trigger `Peer's Certificate issuer is not recognized` errors (`raw/articles/2020-10-21-why-i-switched-from-netlify-back-to-github-pages.md`).

## Tensions & Trade-offs
- **Correctness vs. OOM on mega-zones (2026-11-02)**: "Never turn uncertainty into less work" holds everywhere except >20M-record zones that OOM on full builds, requiring a bounded targeted fallback (`raw/articles/2026-11-02-how-we-halved-dns-build-delay-and-cut-memory-use-by-85.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [Synthetic Edge Probing and SLO Burn-Rate Gating](../concepts/synthetic-edge-probing.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
