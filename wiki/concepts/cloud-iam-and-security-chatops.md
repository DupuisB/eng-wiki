---
topic: Cloud IAM Delegation and Security ChatOps
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2017-08-15-improving-cloud-security-visibility-with-chatops.md
  - raw/articles/2017-09-20-secure-and-usable-multi-aws-account-iam-setup.md
  - raw/articles/2025-10-08-kurt-got-got.md
  - raw/articles/2026-11-20-petsem-sometimes-dead-is-better.md
---

# Cloud IAM Delegation and Security ChatOps

## Core Mechanisms

### 1. Multi-AWS Account IAM Delegation
- **Centralized identity + MFA `AssumeRole`**: Keep IAM users *only* in identity account `M` (base `users` group = self-service only), requiring `sts:AssumeRole` + `aws:MultiFactorAuthPresent: true` (1h TTL) into workload accounts `A`/`B`. Capped at **10 groups/user** by AWS IAM limits (`raw/articles/2017-09-20-secure-and-usable-multi-aws-account-iam-setup.md`).

### 2. Serverless Security ChatOps
- **Event-driven verification**: Route CloudTrail via Event Rules $\rightarrow$ SNS $\rightarrow$ central SQS $\rightarrow$ 2-minute Lambda $\rightarrow$ Komand. Classify calls into *Log*, *Notify* (Slack prompt + Duo 2FA push to initiating engineer; timeout fails closed to PagerDuty), and *Alert* (`raw/articles/2017-08-15-improving-cloud-security-visibility-with-chatops.md`).

### 3. Phishing-Resistant Auth & Multi-Region Secrets (`Petsem`)
- **ATO Post-Mortem (`@flydotio`, Oct 2025)**: Shared credentials in 1Password without FIDO2/Passkeys outside Google SSO IdP fell to a targeted `alerts-x.com` phishing email; only origin-bound FIDO2/Passkeys stop credential proxies (`raw/articles/2025-10-08-kurt-got-got.md`).
- **Petsem vs. Single-Region Vault**: Replacing Raft-clustered `iad` Vault (**10 s p99** boot latency, global SPOF) with `iad` write master + multi-region read replicas cut p99 to **300 ms**. Workers authenticate via **Macaroon 3rd-party discharge tokens** scoped to apps actually placed on that worker (`raw/articles/2026-11-20-petsem-sometimes-dead-is-better.md`).

## Tensions & Trade-offs
- **2-minute ChatOps batching vs. sub-second alerting (2017-08-15)**: Batching prevents Terraform burst alert fatigue at a 2-minute detection delay (`raw/articles/2017-08-15-improving-cloud-security-visibility-with-chatops.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [Agent Intermediation, Identity, Token Fraud, and Spend Caps](../concepts/agent-intermediation-and-identity.md)
- [Software Supply Chain Security, Attestations, and AI PR Defense](../concepts/software-supply-chain-security.md)
- [Engineering Org Scaling, Self-Serve Analytics, IT Automation, and OSS Sustainability](../playbooks/engineering-org-and-developer-experience.md)
