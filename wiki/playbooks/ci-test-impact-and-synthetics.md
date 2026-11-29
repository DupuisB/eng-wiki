---
topic: CI Test Impact Analysis, E2E Synthetics, and Notebook Reproducibility
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-07-19-why-you-need-to-follow-up-after-your-data-science-project.md
  - raw/articles/2023-06-30-how-we-migrated-our-acceptance-tests-to-use-synthetic-monitoring.md
  - raw/articles/2024-11-01-how-we-built-a-ruby-library-that-saves-50-in-testing-time.md
---

# CI Test Impact Analysis, E2E Synthetics, & Notebook Reproducibility

## Core Mechanisms & Benchmarks
- **Ruby VM C-extension coverage (`datadog_cov.c`)**: Uses `rb_add_event_hook2` (`RUBY_EVENT_LINE`) + pointer-cached `rb_profile_frames` + `RUBY_INTERNAL_EVENT_NEWOBJ` (for "code-less" Rails models), cutting overhead to **25% median** (vs. **300%** `Coverage.resume`, **200–400%** `TracePoint`) and **halving CI test time (-50%)** (`raw/articles/2024-11-01-how-we-built-a-ruby-library-that-saves-50-in-testing-time.md`).
- **Migrating flaky Puppeteer E2E to Synthetics**: Replaced 565 flaky Puppeteer tests (35 min machine time/commit) across 300 frontend devs via `datadog-ci` using a non-blocking PR-comment rollout over ~1 year (`raw/articles/2023-06-30-how-we-migrated-our-acceptance-tests-to-use-synthetic-monitoring.md`).
- **Notebook reproducibility**: Convert `.ipynb` to `.py` at milestones (or use `jupytext`/`nbdime`), fix RNG seeds, and assert deterministic `jupyter nbconvert --execute` inside clean Docker (`raw/articles/2020-07-19-why-you-need-to-follow-up-after-your-data-science-project.md`).

## Tensions & Trade-offs
- **Big-bang vs. progressive CI migration (2023-06-30)**: Non-blocking PR comments took ~1 year but prevented developer revolt (`raw/articles/2023-06-30-how-we-migrated-our-acceptance-tests-to-use-synthetic-monitoring.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [Git Serving and Source Control at Agent Scale](../concepts/git-serving-at-agent-scale.md)
- [Agentic Coding Workflows and Large-Scale Migrations](../playbooks/agentic-coding-and-migrations.md)
- [Developer Tooling, Local Caching, and Support Sandboxes](../playbooks/dev-tooling-caching-and-sandboxes.md)
