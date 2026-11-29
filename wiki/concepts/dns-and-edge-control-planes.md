---
topic: DNS Control Planes, Synthetic Probing, and Git Serving at Scale
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-10-21-why-i-switched-from-netlify-back-to-github-pages.md
  - raw/articles/2026-08-19-20-the-ci-traffic-without-getting-slower-how-we-rebuilt-git-serving-at-datadog.md
  - raw/articles/2026-10-13-redesigning-source-control-at-anthropic.md
  - raw/articles/2026-11-02-how-we-halved-dns-build-delay-and-cut-memory-use-by-85.md
  - raw/articles/2026-11-17-quad9s-withdrawal-from-france-a-canary-in-the-coal-mine.md
  - raw/articles/2026-11-23-probing-dns-at-cloudflare.md
---

# DNS Control Planes, Synthetic Probing, and Git Serving at Scale

## Core Mechanisms & Benchmarks

### 1. Targeted DNS Zone Builds (Cloudflare)
- Replaced frequent full-zone builds (~700 record + ~100 setting events/s, mega-zones >20M records) with a **Targeted Build Planner** (5 build types, byte-for-byte identical to full builds), two-phase plan+verify against fresh DB snapshots, unified per-zone scheduler with Kafka soft-committing, and dark-Quicksilver mirror validation. **92.95%** avoided full builds; peak memory fell **85%** (79 $\rightarrow$ 12 GiB), p99 delay fell **12×** (14.6 $\rightarrow$ 1.21 min), median **halved** (7.7 $\rightarrow$ 3.3 s) (`raw/articles/2026-11-02-how-we-halved-dns-build-delay-and-cut-memory-use-by-85.md`).

### 2. Synthetic Edge Probing & SLO Burn-Rate Gating (`Flamingo`)
- Rust bare-metal synthetic runner (**hundreds of millions of tests/day**) using a 5-line declarative DSL + `ActionHandlerLUT` to verify DNS `TXT` propagation within **90 s** (authoritative) and **600 s** (`1.1.1.1`), gating canary rollouts on error-budget burn rate (`raw/articles/2026-11-23-probing-dns-at-cloudflare.md`).

### 3. Coordination-Free Git Mirroring (`gitretriever`) & Centralized Agent VCS (`Scion`)
- **Datadog `gitretriever`**: AI coding agents hit Git ~10× harder than humans, breaking replicated Gitaly/Praefect. Two-tier **Mirrors + Relays** (gRPC signaling + plain HTTP packfiles dropped directly into place without re-indexing), pack cache (**~50%** hit rate), and HTTP Query API (**ms** vs. **~75 s** shallow clone) handled **20×** traffic growth (>1B reqs/4 mo) at **~40 ms** median latency and **3–4×** lower Gitaly CPU (`raw/articles/2026-08-19-20-the-ci-traffic-without-getting-slower-how-we-rebuilt-git-serving-at-datadog.md`).
- **Anthropic `Scion` + `Antique`**: Built in 5 months (7 engineers) as merge rates jumped **2,500 $\rightarrow$ >30,000/day** (~25M CI checkouts/day, 100 GB history). Replaces offline git clones with always-online server-side diffs/blame/rebases, changeset WALs in Spanner + cloud storage, recursive derived data, 3-tier content-addressed caching (**>99%** hit rate, **200×** smaller infra footprint, **25%** fleet CI CPU win), and post-merge testing (`raw/articles/2026-10-13-redesigning-source-control-at-anthropic.md`).

### 4. DNS-Layer Blocking Failures (`Quad9` France Withdrawal)
- Court-ordered copyright DNS blocking forced Quad9 (`9.9.9.9`) out of France; because Quad9 doesn't log users, hardcoded IoT/hospitals suffer silent outages while users bypass blocks in <1 min (`raw/articles/2026-11-17-quad9s-withdrawal-from-france-a-canary-in-the-coal-mine.md`).

### 5. DNS Migration Pitfalls
- Nameserver cuts to hosts that don't auto-migrate MX records (e.g., Netlify) silently bounce email for days; pairing external proxy Origin certs with another host's TLS can trigger `Peer's Certificate issuer is not recognized` errors (`raw/articles/2020-10-21-why-i-switched-from-netlify-back-to-github-pages.md`).

## Tensions & Trade-offs
- **Correctness vs. OOM on mega-zones (2026-11-02)**: "Never turn uncertainty into less work" holds everywhere except >20M-record zones that OOM on full builds, requiring a bounded targeted fallback (`raw/articles/2026-11-02-how-we-halved-dns-build-delay-and-cut-memory-use-by-85.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [WAF Compensating Controls, Edge Proxy Shielding, and AI Pentest Defense](../playbooks/waf-and-edge-cve-mitigation.md)
- [Static Stability, Constant Work, and Control/Data Plane Separation](../concepts/static-stability-and-constant-work.md)
- [Testing, CI Acceleration, Docs-as-Code, and Instrumentation Tooling](../playbooks/testing-ci-and-docs-automation.md)
