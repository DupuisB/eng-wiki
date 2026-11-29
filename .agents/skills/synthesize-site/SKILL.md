---
name: synthesize-site
description: Run the reusable CONNECT + SYNTHESIZE pass over wiki/ to re-evaluate human entry-point synthesis guides and home.md in readable narrative prose, weave cross-links across atomic concepts and playbooks, enforce structural lint invariants, and verify the VitePress web portal build.
---

# CONNECT + SYNTHESIZE Workflow (`synthesize-site`)

Use this skill after one or more `INGEST` batches (or whenever the wiki grows significantly) to keep the Human Synthesis Layer (`wiki/home.md` and `wiki/guides/`), the Reference Layer cross-link graph, and the VitePress portal (`site/`) cohesive, readable, and warning-free.

## Two-Layer Voice Contract (Critical)
Never let the two layers blur into the same style:

1. **Reference Layer (`wiki/concepts/`, `wiki/playbooks/`, `wiki/watchlist/`, `wiki/index.md`)**
   - Audience: LLM agents during `QUERY`/`INGEST` and engineers looking up exact mechanisms.
   - Style: Concise, mechanism-dense, packed with exact formulas, quantitative benchmarks, failure-mode edge cases, and inline `raw/` citations.

2. **Human Synthesis Layer (`wiki/home.md` rewritten to `/`, and `wiki/guides/*.md`)**
   - Audience: Human engineers reading linearly to build intuition and mental models.
   - Style: **Write like a thoughtful senior engineer explaining things over coffee—not a compressed spec sheet.**
     - Lead sections with real-world failure stories, intuitive mental models, and why a problem matters before naming mechanisms.
     - Use natural, flowing paragraphs and clear narrative transitions between topics.
     - **Avoid** telegraphic bullet-point dumps, dense jargon chains, and stacked parenthetical `raw/...` citations mid-sentence.
     - Keep `raw/` citations clean at the end of a paragraph (e.g., `*(Source: `raw/...`.)*`) and in YAML frontmatter, while weaving natural inline links (`../concepts/...`, `../playbooks/...`) to the deeper Reference Layer when the reader wants exact numbers or formulas.

## Structural Invariants
- **Never edit `raw/`** (immutable ground truth).
- **Zero Markdown duplication**: `site/` builds directly from `srcDir: '../wiki'` (`rewrites` maps `home.md` → `/` and `index.md` → `/catalog`). Never copy `.md` files into `site/`.
- **Keep every page <= 260 lines** with valid YAML frontmatter (`topic`, `confidence`, `last_verified`, `sources` listing verified `raw/...` paths, and `>= 2` sources for `confidence: high` on every `guides/`, `concepts/`, `playbooks/`, and `watchlist/` page).
- **Prefer relative Markdown links** (`../guides/...`, `../concepts/...`, `../playbooks/...`, `../watchlist/...`) so links work identically in GitHub, local editors, `scripts/lint_wiki.py`, and VitePress.

## Step-by-Step Procedure

### 1. Audit Coverage & Link Density
Inspect `wiki/` to find:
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

### 2. Re-Evaluate & Update the Human Synthesis Layer (`wiki/guides/` & `wiki/home.md`)
- Inspect newly added concepts, playbooks, and watchlist items.
- Weave new atomic pages naturally into the narrative prose of their matching guide(s) in `wiki/guides/`:
  - Refresh opening intuition, narrative transitions, and trade-offs when new production stories shift how we think about a domain.
  - Keep dense numbers and exhaustive edge cases in the linked Reference Layer pages; only quote a figure in a guide when it anchors intuition.
  - Place `raw/...` citations cleanly at paragraph ends and in frontmatter `sources`.
- Only create a new guide in `wiki/guides/` if a genuine new cluster emerges (typically >= 6 atomic pages with distinct mental models); avoid artificial buckets.
- Update `wiki/home.md` if the set of guides or entry-point framing changed, and keep `wiki/index.md` in 1:1 parity across `guides/`, `concepts/`, `playbooks/`, and `watchlist/`.

### 3. Run the CONNECT Pass Across Atomic Pages
- For every new or under-connected page in `wiki/concepts/`, `wiki/playbooks/`, and `wiki/watchlist/`:
  - Ensure it ends with a concise `## Related Pages` section linking to its primary parent guide (`../guides/...`) plus 2–4 directly related mechanisms/playbooks.
  - Add reciprocal links on existing closely related pages when a new mechanism directly extends, constrains, or operationalizes them.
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
3. Spot-check that `site/.vitepress/dist/` renders `index.html` (from `wiki/home.md`), `catalog.html` (from `wiki/index.md`), guide cards, article metadata badges, MathJax equations, and `Referenced By` backlinks cleanly.
4. Commit and push all changes using atomic conventional commits (e.g., `docs(wiki): run CONNECT + SYNTHESIZE pass for new ingestion batch`).
