---
topic: Automated SaaS Account Auditing and Spend Control
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2021-04-30-how-datadogs-it-team-automated-monitoring-third-party-accounts.md
  - raw/articles/2022-05-12-how-datadogs-it-team-automated-account-inactivity-and-saas-spend-management.md
---

# Automated SaaS Account Auditing & Spend Control (`Clarity` / `CLM`)

## Core Mechanism
- Lambda + DynamoDB/RDS pipeline comparing Workday HRIS against SaaS APIs + SAML logs; enforces granular activity rules (e.g., Zoom Pro = hosted $\ge 3$-person or $\ge 40$-min meeting in 90d), auto-deactivates inactive accounts, and restores roles **in seconds** via Freshservice (`raw/articles/2021-04-30-how-datadogs-it-team-automated-monitoring-third-party-accounts.md`, `raw/articles/2022-05-12-how-datadogs-it-team-automated-account-inactivity-and-saas-spend-management.md`).

## Tensions & Trade-offs
- **Commercial SaaS license tools vs. in-house `CLM` (2022-05-12)**: Rejected vendors over excessive permissions, employee-activity privacy, headcount-scaled pricing, and SAML-only activity blind spots (`raw/articles/2022-05-12-how-datadogs-it-team-automated-account-inactivity-and-saas-spend-management.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [Cloud IAM Delegation and Security ChatOps](../concepts/cloud-iam-and-security-chatops.md)
- [Engineering Org Scaling, Self-Serve Analytics, and DevEx](../playbooks/engineering-org-scaling-and-devex.md)
