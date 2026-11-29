---
topic: Git Serving and Source Control at Agent Scale
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2026-08-19-20-the-ci-traffic-without-getting-slower-how-we-rebuilt-git-serving-at-datadog.md
  - raw/articles/2026-10-13-redesigning-source-control-at-anthropic.md
---

# Git Serving & Source Control at Agent Scale

## Core Mechanisms & Benchmarks

### 1. Coordination-Free Git Mirroring (`gitretriever`, Datadog)
- AI coding agents hit Git ~10× harder than humans, breaking replicated Gitaly/Praefect. Two-tier **Mirrors + Relays** (gRPC signaling + plain HTTP packfiles dropped directly into place without re-indexing), pack cache (**~50%** hit rate), and HTTP Query API (**ms** vs. **~75 s** shallow clone) handled **20×** traffic growth (>1B reqs/4 mo) at **~40 ms** median latency and **3–4×** lower Gitaly CPU (`raw/articles/2026-08-19-20-the-ci-traffic-without-getting-slower-how-we-rebuilt-git-serving-at-datadog.md`).

### 2. Centralized Agent VCS (`Scion` + `Antique`, Anthropic)
- Built in 5 months (7 engineers) as merge rates jumped **2,500 $\rightarrow$ >30,000/day** (~25M CI checkouts/day, 100 GB history). Replaces offline git clones with always-online server-side diffs/blame/rebases, changeset WALs in Spanner + cloud storage, recursive derived data, 3-tier content-addressed caching (**>99%** hit rate, **200×** smaller infra footprint, **25%** fleet CI CPU win), and post-merge testing (`raw/articles/2026-10-13-redesigning-source-control-at-anthropic.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [CI Test Impact Analysis and E2E Synthetics](../playbooks/ci-test-impact-and-synthetics.md)
- [Agentic Coding Workflows and Large-Scale Migrations](../playbooks/agentic-coding-and-migrations.md)
