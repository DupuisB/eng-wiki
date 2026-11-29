---
topic: Post-Quantum Anonymous Credentials (MOLE and VOLEitH)
confidence: medium
last_verified: 2026-11-29
sources:
  - raw/articles/2026-11-06-the-post-quantum-future-of-web-privacy.md
---

# Post-Quantum Anonymous Credentials (MOLE and VOLEitH)

## Core Mechanism
- Classical Privacy Pass (RSA/ECDSA) is quantum-forgeable and leaks issuer identity. **MOLE** adds *anchor-hiding endorsements* using **VOLE-in-the-Head (VOLEitH)** + **UOV/MAYO** signatures (`PoMFRIT`) + TurboSHAKE (12 Keccak rounds). Cloudflare's **VOLE-IHAT** (5.6 KB issue / 6.5 KB redeem) and **VOLE-ACT** (5.4 KB / 12.0 KB) execute in milliseconds (`raw/articles/2026-11-06-the-post-quantum-future-of-web-privacy.md`).

## Tensions & Trade-offs
- **Post-quantum adaptability vs. proof size (2026-11-06)**: VOLEitH+UOV decouples parameter tuning from protocol design at the cost of multi-KB proofs and 46.6 KB cached public keys (`raw/articles/2026-11-06-the-post-quantum-future-of-web-privacy.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [Agent Intermediation, Identity, Token Fraud, and Spend Caps](../concepts/agent-intermediation-and-identity.md)
- [Cloud IAM Delegation and Security ChatOps](../concepts/cloud-iam-and-security-chatops.md)
