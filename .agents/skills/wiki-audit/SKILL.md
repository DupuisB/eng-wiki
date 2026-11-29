---
name: wiki-audit
description: Run the reusable LINT + semantic audit pass over wiki/ to enforce structural invariants via lint_wiki.py, split overgrown or multi-mechanism pages, reconcile contradictions into Tensions & Trade-offs, and graduate or prune 60-day watchlist items.
---

# Semantic Audit & Maintenance Workflow (`wiki-audit`)

Use this skill periodically (or after heavy `ingest` / `research` passes) to pair deterministic structural linting (`scripts/lint_wiki.py`) with LLM semantic hygiene reserved by `AGENTS.md`.

## Scope & Rules
- **Never edit `raw/`** (immutable ground truth).
- **Single-Mechanism Rule**: Each page in `wiki/concepts/`, `wiki/playbooks/`, or `wiki/watchlist/` must cover one atomic mechanism or workflow—never an "X-and-Y" grab-bag.
- **Line Budget**: Every `wiki/` page must stay **<= 260 lines** (split before hitting the ceiling).
- **Epistemic Honesty**: Conflicting claims across sources must be preserved in `## Tensions & Trade-offs` with dates and context, never silently overwritten.
- **Confidence Calibration**: `confidence: high` requires `>= 2` distinct `raw/` sources in frontmatter; `low` or `medium` should reflect single-source or early evidence.

## Step-by-Step Procedure

### 1. Run Deterministic Structural Linter
Run the linter first to catch mechanical issues (frontmatter schema, missing `raw/` citations, broken relative links or `[[...]]` wikilinks, `confidence: high` source counts, `> 260` line limit, `wiki/index.md` 1:1 parity, `< 2` outgoing links, and expired 60-day `watchlist/` TTLs):

```bash
uv run python scripts/lint_wiki.py
```

Fix any reported structural issues before semantic review.

### 2. Audit Page Size & Single-Mechanism Hygiene
Inspect pages approaching the line ceiling (e.g., `>= 220` lines) or bundling multiple mechanisms:

```bash
uv run python -c "
from pathlib import Path
for sub in ('guides', 'concepts', 'playbooks', 'watchlist'):
    for p in sorted((Path('wiki') / sub).glob('*.md')):
        n = len(p.read_text(encoding='utf-8').splitlines())
        if n >= 220:
            print(f'{n:3d} lines  {p.as_posix()}')
"
```

- For any page > 220 lines or covering unrelated mechanisms:
  - Split out distinct sub-mechanisms into dedicated atomic pages in `wiki/concepts/` or `wiki/playbooks/`.
  - Keep the parent page as a crisp overview linking to the extracted pages, and update `wiki/index.md` and `wiki/guides/` to preserve 1:1 parity and reachability.

### 3. Reconcile Contradictions & Confidence
Review recently updated or overlapping pages within the same Focus Pillar (`wiki/pillars.md`):
1. Look for competing benchmarks, tool-cost claims, or architectural recommendations that contradict each other across pages without cross-referencing.
2. Add or update `## Tensions & Trade-offs` sections with explicit dates, workload context, and `raw/` citations on both sides.
3. Verify `confidence` (`low` | `medium` | `high`) and `last_verified` accurately reflect the underlying `sources`.

### 4. Audit `wiki/watchlist/` (60-Day TTL)
List all pages in `wiki/watchlist/` and check their `last_verified` dates:
- **Graduate**: If a watchlist tool/pattern now has >= 2 high-signal production sources or benchmarks, move/merge it into `wiki/concepts/` or `wiki/playbooks/`, upgrade `confidence`, and remove the watchlist file.
- **Refresh or Prune**: If `last_verified` is approaching or past 60 days without new signal, either run `research` to verify current production status or remove/archive the stale watchlist entry and update `wiki/index.md`.

### 5. Verify & Commit
1. If any pages were split, graduated, or removed, update `wiki/index.md` (1:1 parity), `wiki/pillars.md` mappings, and `wiki/guides/` links (or run `synthesize-site` if guides need prose updates).
2. Append a dated summary entry to `wiki/log.md`.
3. Run all checks until green:
   ```bash
   uv run python scripts/lint_wiki.py
   uv run ty check
   uv run ruff check .
   uv run pytest
   npm --prefix site run docs:build
   ```
4. Commit and push all changes using atomic conventional commits (e.g., `docs(wiki): run wiki-audit and split overgrown pages`).
