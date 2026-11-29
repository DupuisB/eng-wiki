---
topic: Synthetic Edge Probing and SLO Burn-Rate Gating
confidence: medium
last_verified: 2026-11-29
sources:
  - raw/articles/2026-11-23-probing-dns-at-cloudflare.md
---

# Synthetic Edge Probing & SLO Burn-Rate Gating (`Flamingo`)

## Core Mechanism
- Rust bare-metal synthetic runner (**hundreds of millions of tests/day**) using a 5-line declarative DSL + `ActionHandlerLUT` to verify DNS `TXT` propagation within **90 s** (authoritative) and **600 s** (`1.1.1.1`), gating canary rollouts on error-budget burn rate (`raw/articles/2026-11-23-probing-dns-at-cloudflare.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [Targeted DNS Zone Builds and DNS Failure Modes](../concepts/targeted-dns-zone-builds.md)
- [WAF Compensating Controls, Edge Proxy Shielding, and AI Pentest Defense](../playbooks/waf-and-edge-cve-mitigation.md)
