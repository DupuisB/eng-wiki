---
topic: Skill Packaging, Versioning, and Lockfile Integrity
confidence: high
last_verified: 2026-11-30
sources:
  - raw/research/2026-01-14-github-vercel-labs-skills-the-open-agent-skills-tool-npx-skills.md
  - raw/research/2026-02-11-the-ci-cd-of-agent-skills-automate-publishing-with-github-actions.md
  - raw/research/2026-09-25-state-of-agent-skills.md
  - raw/research/2026-03-03-improving-skill-creator-test-measure-and-refine-agent-skills.md
---

# Skill Packaging, Versioning, and Lockfile Integrity

Ad-hoc copying of `SKILL.md` files across repositories causes silent **context debt**: when an internal API changes and a skill is not updated or pinned, every agent in every repo generates code against deprecated patterns (`raw/research/2026-02-11-the-ci-cd-of-agent-skills-automate-publishing-with-github-actions.md`). Production skill libraries adopt package-manager primitives—manifests, semantic versioning, cryptographic lockfiles, and automated CI publishing.

## Ecosystem Scale & Distribution Dynamics

Within seven months of launch, the `skills.sh` open registry reached **1 million skills** and **~280 million installs** (outpacing GitHub's 27 months, the App Store's 5+ years, and npm's 9+ years to 1M) (`raw/research/2026-09-25-state-of-agent-skills.md`):
- **Extreme power-law concentration**: Nearly half of listed skills have 1 install; **375 skills (0.04%)** capture **62%** of installs, and the **top 1.2%** capture **94%** of installs, while no single skill exceeds 1% (`raw/research/2026-09-25-state-of-agent-skills.md`).
- **Portability premium**: Cross-industry skills (66% of listings) account for **87.5%** of installs and average **3.6×** more installs per listing than industry-specific skills (`raw/research/2026-09-25-state-of-agent-skills.md`).
- **Bundled npm distribution**: Packages can ship agent instructions alongside library code and link them into projects via `npx skills experimental_sync`, keeping skill instructions version-aligned with the installed dependency (`raw/research/2026-01-14-github-vercel-labs-skills-the-open-agent-skills-tool-npx-skills.md`).

## Reproducibility & Lockfile Integrity (`skills-lock.json` v2)

Because skills are frequently installed directly from GitHub repositories where maintainers can push unversioned edits, `vercel-labs/skills` (`npx skills`) pins both **Git commit SHAs** and a deterministic **SHA-256 `computedHash`** in `skills-lock.json` (version 2) for `--frozen-lockfile` restores (`raw/research/2026-01-14-github-vercel-labs-skills-the-open-agent-skills-tool-npx-skills.md`):

1. **Collect files**: Include all files in the installed skill folder except `metadata.json`, `.git`, `__pycache__`, and `__pypackages__`. Follow valid symlinks inside the folder; omit broken, looping, or escaping symlinks.
2. **Normalize paths & line endings**: Use `/` relative paths; for text files (no NUL byte), normalize `CRLF` $\rightarrow$ `LF` (leave binary files untouched).
3. **Canonical sort & digest**: Sort by **UTF-8 bytes** of the relative path (never locale-aware sort), then feed `path + \0 + byte_length_decimal + \0 + content` sequentially into one SHA-256 digest (`lowercase hex`).
4. **Commit-SHA pinning & `--rename` sensitivity**: Git sources record the exact `commit` SHA so restores fetch that immutable commit rather than the moving branch `ref`. Installing with `--rename` rewrites `name` in `SKILL.md` frontmatter before hashing, producing a distinct local hash (`raw/research/2026-01-14-github-vercel-labs-skills-the-open-agent-skills-tool-npx-skills.md`).

## Automated CI/CD Publishing & SemVer (`tile.json`)

To eliminate manual release drift (forgotten manifest summaries, stale build directories, wrong-branch publishes, expired tokens), skill/context registries package skills into versioned **tiles** (`tile.json` with `workspace/tile` naming and SemVer `version`) (`raw/research/2026-02-11-the-ci-cd-of-agent-skills-automate-publishing-with-github-actions.md`):
- **Idempotent push-to-main publishing**: GitHub Actions (`tesslio/publish`) uses keyless OIDC authentication, checks if `workspace/tile@version` already exists in the registry (skipping cleanly if unchanged), and packages allowed artifacts (`.md`, `.json`, `.js`, `.py`, `.sh`, `.txt`) as a gzipped archive.
- **Monorepo matrix builds**: Multi-skill repositories publish subdirectories independently via a GitHub Actions `matrix.tile` strategy (`raw/research/2026-02-11-the-ci-cd-of-agent-skills-automate-publishing-with-github-actions.md`).

## Deprecation & Lifecycle Hygiene

- **Model absorption retirement**: For *capability uplift* skills, pair version bumps with baseline `without_skill` evals on each new foundation model release; once the base model passes without the skill, deprecate and remove it from the default loadout (`raw/research/2026-03-03-improving-skill-creator-test-measure-and-refine-agent-skills.md`, `raw/research/2026-09-25-state-of-agent-skills.md`).

## Tensions & Trade-offs

- **Commit-pinned Git skills vs. SemVer registries (2026-01–2026-02)**: Git-based lockfiles (`skills-lock.json`) avoid registry lock-in and work directly with any GitHub/GitLab repo, but require servers that allow fetching arbitrary commits by SHA and lack pre-install eval scores (`raw/research/2026-01-14-github-vercel-labs-skills-the-open-agent-skills-tool-npx-skills.md`). Registry-backed tiles (`tile.json`) enforce SemVer and attach review/eval scores to each version, at the cost of a dedicated registry and restricted file extensions (`.md`, `.json`, `.js`, `.py`, `.sh`, `.txt`) (`raw/research/2026-02-11-the-ci-cd-of-agent-skills-automate-publishing-with-github-actions.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Skill Eval Harnesses and Regression Testing](../playbooks/skill-eval-harnesses-and-regression-testing.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [Software Supply Chain Security, Attestations, and AI PR Defense](../concepts/software-supply-chain-security.md)
