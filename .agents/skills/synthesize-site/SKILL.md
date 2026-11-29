---
name: synthesize-site
description: Run the reusable CONNECT + SYNTHESIZE pass over wiki/ to re-evaluate human entry-point synthesis guides, weave cross-links across atomic concepts and playbooks, enforce structural lint invariants, and verify the VitePress web portal build.
---

# CONNECT + SYNTHESIZE Workflow (`synthesize-site`)

Use this skill after one or more `INGEST` batches (or whenever the wiki grows significantly) to keep the human-facing synthesis layer (`wiki/guides/`), cross-link graph, and VitePress portal (`site/`) cohesive, accurate, and warning-free.

## Invariants
- **Never edit `raw/`** (immutable ground truth).
- **Zero Markdown duplication**: `site/` builds directly from `srcDir: '../wiki'`. Never copy `.md` files into `site/`.
- **Keep every page <= 260 lines** with valid YAML frontmatter (`topic`, `confidence`, `last_verified`, `sources` listing verified `raw/...` paths, and `>= 2` sources for `confidence: high`).
- **Prefer relative Markdown links** (`../guides/...`, `../concepts/...`, `../playbooks/...`, `../watchlist/...`) so links work identically in GitHub, local editors, `scripts/lint_wiki.py`, and VitePress.

## Step-by-Step Procedure

### 1. Audit Coverage & Link Density
Run a quick inventory over `wiki/` to find:
1. Any atomic page in `wiki/concepts/`, `wiki/playbooks/`, or `wiki/watchlist/` not yet linked from at least one guide in `wiki/guides/`.
2. Any atomic page with fewer than 2 outgoing cross-links (missing or stale `## Related Pages` section).
3. Any guide approaching the 260-line limit or accumulating unrelated sub-domains that warrant splitting.

```bash
uv run python -c "
from pathlib import Path
import re
wiki = Path('wiki')
atomic = {p.relative_to(wiki).as_posix() for sub in ('concepts', 'playbooks', 'watchlist') for p in (wiki / sub).glob('*.md')}
guided = set()
for g in (wiki / 'guides').glob('*.md'):
    guided.update(re.findall(r'\]\(\.\./((?:concepts|playbooks|watchlist)/[^)\s]+\.md)\)', g.read_text(encoding='utf-8')))
print('Uncovered by guides:', sorted(atomic - guided))
sparse = []
for rel in sorted(atomic):
    txt = (wiki / rel).read_text(encoding='utf-8')
    n = len(re.findall(r'\]\(\.\./(?:guides|concepts|playbooks|watchlist)/[^)\s]+\.md\)', txt))
    if n < 2:
        sparse.append((rel, n))
print('Under-connected pages (<2 links):', sparse)
"
```

### 2. Re-Evaluate & Update Synthesis Guides (`wiki/guides/`)
- Inspect newly added concepts, playbooks, and watchlist items.
- Update the matching domain guide(s) in `wiki/guides/`:
  - Refresh **Recurring Invariants** and **Key Tensions & Trade-offs** if new sources shift a trade-off or add concrete benchmarks (cite `raw/...` paths inline and in frontmatter `sources`).
  - Place every new atomic page into the guide's **Curated Reading Path** in logical conceptual order (foundations → mechanisms → execution playbooks → cross-domain bridges).
- Only create a new guide in `wiki/guides/` if a genuine new cluster emerges (typically >= 6 atomic pages with distinct recurring invariants); avoid artificial buckets.
- Update `wiki/index.md` if any guide was added, renamed, or summarized differently (maintaining 1:1 parity).

### 3. Run the CONNECT Pass Across Atomic Pages
- For every new or under-connected page in `wiki/concepts/`, `wiki/playbooks/`, and `wiki/watchlist/`:
  - Ensure it ends with a concise `## Related Pages` section linking to its primary parent guide (`../guides/...`) plus 2–4 directly related mechanisms/playbooks.
  - Add reciprocal links on existing closely related pages when a new mechanism directly extends, constrains, or operationalizes them (e.g., a new playbook operationalizing an existing concept).
- Verify no page exceeds 260 lines after adding cross-links.

### 4. Verify Portal, Linter, & Tests
1. Append a dated entry to `wiki/log.md` summarizing guide updates and cross-links added.
2. Run all structural, static, unit, and site-build checks until **all pass with zero warnings or broken links**:
   ```bash
   uv run python scripts/lint_wiki.py
   uv run ty check
   uv run ruff check .
   uv run pytest
   npm --prefix site run docs:build
   ```
3. Spot-check that `site/.vitepress/dist/` renders the landing-page guide cards, article metadata badges, MathJax equations, and `Referenced By` backlinks cleanly.
4. Commit and push all changes using atomic conventional commits (e.g., `docs(wiki): run CONNECT + SYNTHESIZE pass for new ingestion batch`).
