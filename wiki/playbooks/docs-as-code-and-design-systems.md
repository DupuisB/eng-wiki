---
topic: Docs-as-Code Linting and Code-First Design Systems
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2022-09-29-druids-the-design-system-that-powers-datadog.md
  - raw/articles/2024-02-14-how-we-use-vale-to-improve-our-documentation-editing-process.md
  - raw/articles/2026-05-31-what-do-humans-need-from-docs.md
---

# Docs-as-Code Linting & Code-First Design Systems

## Core Mechanisms
- **Vale prose linting**: Codified style rules (`datadog-vale`) in GitHub Actions + IDE plugins to scale a **200:1** dev-to-writer ratio (>20,000 PRs/yr, >40 PRs/day); LLM drafts violate house style without Vale enforcement (`raw/articles/2024-02-14-how-we-use-vale-to-improve-our-documentation-editing-process.md`).
- **`DRUIDS` design system**: Code (React/TS) is source of truth over Figma; auto-generates API tables for 150+ components + in-app `DRUIDS Loupe` overlay (`raw/articles/2022-09-29-druids-the-design-system-that-powers-datadog.md`).
- **Human-centric docs (`scaffold-docs`)**: Optimize human docs for mental models and deliberate non-goals (3-tier: Getting Started / Diving Deeper / Reference; 3 human-approved passes) rather than exhaustive `SKILL.md`-style specs (`raw/articles/2026-05-31-what-do-humans-need-from-docs.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [CI Test Impact Analysis, E2E Synthetics, and Notebook Reproducibility](../playbooks/ci-test-impact-and-synthetics.md)
- [Agentic Coding Workflows and Large-Scale Migrations](../playbooks/agentic-coding-and-migrations.md)
- [Design-System Contracts (`DESIGN.md`) and Figma MCP Grounding](../concepts/design-md-and-figma-mcp-grounding.md)
- [Humanizing Agent Prose and Writing Style Instructions](../playbooks/humanizing-agent-prose-and-style-guides.md)
