---
topic: Cloud IAM Delegation and Security ChatOps
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2017-08-15-improving-cloud-security-visibility-with-chatops.md
  - raw/articles/2017-09-20-secure-and-usable-multi-aws-account-iam-setup.md
---

# Cloud IAM Delegation and Security ChatOps

## Core Mechanisms

### 1. Multi-AWS Account IAM Delegation
- **Centralized identity + MFA `AssumeRole`**: Keep IAM users *only* in identity account `M` (base `users` group = self-service only), requiring `sts:AssumeRole` + `aws:MultiFactorAuthPresent: true` (1h TTL) into workload accounts `A`/`B`. Capped at **10 groups/user** by AWS IAM limits (`raw/articles/2017-09-20-secure-and-usable-multi-aws-account-iam-setup.md`).

### 2. Serverless Security ChatOps
- **Event-driven verification**: Route CloudTrail via Event Rules $\rightarrow$ SNS $\rightarrow$ central SQS $\rightarrow$ 2-minute Lambda $\rightarrow$ Komand. Classify calls into *Log*, *Notify* (Slack prompt + Duo 2FA push to initiating engineer; timeout fails closed to PagerDuty), and *Alert* (`raw/articles/2017-08-15-improving-cloud-security-visibility-with-chatops.md`).

## Tensions & Trade-offs
- **2-minute ChatOps batching vs. sub-second alerting (2017-08-15)**: Batching prevents Terraform burst alert fatigue at a 2-minute detection delay (`raw/articles/2017-08-15-improving-cloud-security-visibility-with-chatops.md`).
