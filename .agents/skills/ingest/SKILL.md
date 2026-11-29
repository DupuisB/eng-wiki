---
name: ingest
description: Run the reusable INGEST workflow to triage pending raw/ files in state.json against the Signal Filter, compile concrete mechanisms and benchmarks into atomic wiki/ pages, preserve conflicting claims, and update state.json, wiki/index.md, and wiki/log.md.
---

# INGEST Workflow (`ingest`)

Use this skill to compile uncompiled files in `raw/` (from `fetch_sources.py` or `fetch_url.py`) into the Reference Layer (`wiki/concepts/`, `wiki/playbooks/`, `wiki/watchlist/`).

## Non-Negotiable Invariants
- **`raw/` is immutable ground truth.** Never edit, rename, or delete any file inside `raw/`.
- **Signal Filter** (`AGENTS.md`):
  - **Ingest**: Production post-mortems, failure modes, quantitative benchmarks, context/verification architectures, and concrete engineering trade-offs.
  - **Reject (`rejected_signal`)**: Vendor announcements lacking benchmarks, generic "getting started" tutorials, SEO listicles, and fluff.
- **Single-Mechanism Rule**: One atomic mechanism or workflow per `wiki/` page—never bundle unrelated topics into "X-and-Y" grab-bag files.
- **Size & Structure**:
  - Keep every `wiki/` page **<= 260 lines** (target ~250 lines max; split sub-mechanisms into linked pages if larger).
  - Required YAML frontmatter: `topic`, `confidence` (`low` | `medium` | `high`), `last_verified` (`YYYY-MM-DD`), and `sources` (list of distinct `raw/...` paths; `confidence: high` requires >= 2 distinct sources).
  - Use relative Markdown links (`../concepts/...`, `../playbooks/...`, `../guides/...`) and `## Related Pages` with >= 2 outgoing links per atomic page.

## Step-by-Step Procedure

### 1. Discover Pending Sources & Existing Pages
1. Read `wiki/index.md` first to see all existing `guides/`, `concepts/`, `playbooks/`, and `watchlist/` pages so you update existing topics instead of creating duplicates.
2. Check `state.json` for `raw/` entries whose `compilation_status` is `"pending"` or unset (rather than scanning `wiki/log.md`):
   ```bash
   uv run python -c "
   import json
   from pathlib import Path
   data = json.loads(Path('state.json').read_text(encoding='utf-8'))
   pending = [
       (k, v.get('path'), v.get('compilation_status'))
       for k, v in data.get('processed', {}).items()
       if v.get('compilation_status') in (None, 'pending')
   ]
   print(f'Pending: {len(pending)}')
   for k, p, s in pending:
       print(f'  {k}: {p} ({s})')
   "
   ```

### 2. Triage & Compile Each `raw/` File
For each pending `raw/` file:
1. **Read & Triage**: Evaluate against the Signal Filter and the 16 Focus Pillars in `wiki/pillars.md`. If it fails the Signal Filter, mark it `"rejected_signal"` in `state.json` and skip creating wiki content.
2. **Extract Concrete Substance**: Pull exact mechanisms, formulas, quantitative benchmarks, failure modes, and operational trade-offs—never generic summaries. Cite the `raw/...` path inline.
3. **Update or Create Atomic Pages**:
   - Prefer updating an existing `wiki/concepts/` or `wiki/playbooks/` page when the mechanism belongs there.
   - Use `wiki/watchlist/` (60-day TTL) for promising early tools/patterns lacking production maturity.
   - **Preserve Disagreements**: Never silently overwrite conflicting claims. Record disagreements in a `## Tensions & Trade-offs` section with dates, context, and both `raw/` citations.
   - **Split Overgrown Pages**: If an updated page exceeds ~250 lines, extract a sub-mechanism into its own atomic page and link it cleanly.
4. **Add Cross-Links**: Ensure every new or updated atomic page has a `## Related Pages` section with >= 2 relative links (including its parent guide in `../guides/`).

### 3. Update State, Catalog, & Log
1. Update each triaged entry's `compilation_status` in `state.json` to `"ingested"` or `"rejected_signal"`.
2. Update `wiki/index.md` so it stays in **1:1 parity** with all files in `guides/`, `concepts/`, `playbooks/`, and `watchlist/` (1-line summary per page; no hardcoded page-count claims).
3. Update `wiki/pillars.md` if any pillar status or page mapping changed.
4. Append a dated entry to `wiki/log.md` summarizing ingested/rejected counts and pages created or updated.

### 4. Validate & Finish
1. Run all checks until green:
   ```bash
   uv run python scripts/lint_wiki.py
   uv run ty check
   uv run ruff check .
   uv run pytest
   ```
2. If you added new atomic pages or a large batch, run the `synthesize-site` skill next to weave them into `wiki/guides/` and verify `npm --prefix site run docs:build`.
3. Commit and push all changes using atomic conventional commits (e.g., `docs(wiki): ingest pending raw sources`).
