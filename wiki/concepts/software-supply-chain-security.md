---
topic: Software Supply Chain Security, Attestations, and AI PR Defense
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2019-06-03-secure-publication-of-datadog-agent-integrations-with-tuf-and-in-toto.md
  - raw/articles/2025-10-21-detecting-malicious-pull-requests-at-scale-with-llms.md
  - raw/articles/2026-03-09-when-an-ai-agent-came-knocking-catching-malicious-contributions-in-datadogs-open.md
  - raw/articles/2026-06-02-from-single-pull-requests-to-full-software-packages-detecting-malicious-code-at.md
  - raw/articles/2026-10-20-beyond-container-image-signing-how-we-enforce-software-supply-chain-policies-at.md
  - raw/articles/2026-11-18-the-psf-end-of-year-fundraiser.md
---

# Software Supply Chain Security, Attestations, and AI PR Defense

## Core Mechanisms

### 1. Compromise-Resilient Signing & Deployment Policy (`TUF`, `in-toto`, `Turnstile`)
- **TUF + `in-toto` + Yubikey**: `in-toto` links 4 supply-chain steps from Yubikey-signed developer commits to wheel/image builds, while TUF distributes the root of trust and enables key revocation (`raw/articles/2019-06-03-secure-publication-of-datadog-agent-integrations-with-tuf-and-in-toto.md`).
- **`Turnstile` (`dd-attest` + OPA/Rego + SLSA VSA)**: Keyless OIDC-bound `in-toto` attestations stored in DynamoDB (AMS) are evaluated at deploy time against TUF-distributed Rego policies (audit $\rightarrow$ warn $\rightarrow$ block), memoizing SLSA VSAs (**92.8%** policy cache hit, **36 ms** p50) (`raw/articles/2026-10-20-beyond-container-image-signing-how-we-enforce-software-supply-chain-policies-at.md`).
- **Ecosystem security**: PSF employs **3 dedicated security developers** for Python/PyPI (`raw/articles/2026-11-18-the-psf-end-of-year-fundraiser.md`).

### 2. Two-Stage LLM Supply-Chain Scanning (`BewAIre`) & CI Hardening
- **PRs & packages**: Stage 1 fast LLM + domain-typosquatting preprocessor filters benign items (95% gated); Stage 2 tool-using agent (`codemap + read_file` + GitHub/OSV tools) investigates suspicious diffs/npm/PyPI upgrades—hitting **99.86%** PR accuracy (**0** FPs on 690 diffs) (`raw/articles/2025-10-21-detecting-malicious-pull-requests-at-scale-with-llms.md`, `raw/articles/2026-06-02-from-single-pull-requests-to-full-software-packages-detecting-malicious-code-at.md`), **$0.025** p50/package, and detecting `node-ipc` in **5 min** (`raw/articles/2026-06-02-from-single-pull-requests-to-full-software-packages-detecting-malicious-code-at.md`).
- **Defending CI against AI worms (`hackerbot-claw`)**: Caught within seconds by `BewAIre` after exploiting Bash filename interpolation (`${IFS}`) and targeting `claude-code-action` via prompt injection (Opus 4.6 **21.7%** injection rate vs. Haiku 4.5 **58.4%**). Mitigations: OIDC `octo-sts`, ban `pull_request_target`/`workflow_run`, `zizmor` linting, file-based untrusted inputs, and zero secrets in LLM steps (`raw/articles/2026-03-09-when-an-ai-agent-came-knocking-catching-malicious-contributions-in-datadogs-open.md`).

## Tensions & Trade-offs
- **Filter recall vs. escalation cost (2026-06-02)**: Stage 1 must bias toward high recall (false negatives exit uninspected, while 5% escalation is cheap) (`raw/articles/2026-06-02-from-single-pull-requests-to-full-software-packages-detecting-malicious-code-at.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [Agentic Vulnerability Scanning, Patching, and Cybersecurity Evals](../playbooks/agentic-vulnerability-scanning-and-patching.md)
- [WAF Compensating Controls, Edge Proxy Shielding, and AI Pentest Defense](../playbooks/waf-and-edge-cve-mitigation.md)
- [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](../concepts/agent-containment-and-sandboxing.md)
- [OSS Sustainability Under AI PR Floods](../playbooks/oss-sustainability-and-ai-prs.md)
- [Watchlist — Embedded WebView CA Patching Lag](../watchlist/embedded-webview-ca-patching-lag.md)
- [Skill Packaging, Versioning, and Lockfile Integrity](../concepts/skill-packaging-versioning-and-lockfiles.md)
