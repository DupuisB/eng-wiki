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

## Procedure

### 1. Select the Queue & Find Existing Pages

Run the queue command for standalone ingestion. When called by `research`, use its exact batch tag.

```bash
uv run python scripts/wiki_queue.py queue
uv run python scripts/wiki_queue.py queue --tag "$research_batch"
```

The queue lists explicitly pending entries with an existing file in `raw/`. Keep the returned item IDs and work only on those entries. If the queue is empty, finish without editing the wiki or ledger.

Find likely existing pages by topic or pillar before opening them.

```bash
uv run python scripts/wiki_queue.py search "<keyword>"
uv run python scripts/wiki_queue.py search --pillar 6
```

### 2. Triage & Compile Each `raw/` File
For each pending `raw/` file:
1. **Read & Triage**: Evaluate against the Signal Filter and the 16 Focus Pillars in `wiki/pillars.md`. Record each intended outcome for the final ledger update. Skip creating wiki content for a source that fails the filter.
2. **Extract Concrete Substance**: Pull exact mechanisms, formulas, quantitative benchmarks, failure modes, and operational trade-offs—never generic summaries. Cite the `raw/...` path inline.
3. **Update or Create Atomic Pages**:
   - Prefer updating an existing `wiki/concepts/` or `wiki/playbooks/` page when the mechanism belongs there.
   - Use `wiki/watchlist/` (60-day TTL) for promising early tools/patterns lacking production maturity.
   - **Preserve Disagreements**: Never silently overwrite conflicting claims. Record disagreements in a `## Tensions & Trade-offs` section with dates, context, and both `raw/` citations.
   - **Split Overgrown Pages**: If an updated page exceeds ~250 lines, extract a sub-mechanism into its own atomic page and link it cleanly.
4. **Add Cross-Links**: Ensure every new or updated atomic page has a `## Related Pages` section with >= 2 relative links (including its parent guide in `../guides/`).

### 3. Link From the Guide & Update the Catalog

1. Add an incoming link from the appropriate `wiki/guides/` page for every new atomic page. Weave the link into the guide's prose. For a large batch, follow Steps 1–3 of [synthesize-site](../synthesize-site/SKILL.md) here.
2. Update `wiki/index.md` with one summary per cataloged page. Update `wiki/pillars.md` if coverage changed and append counts and changed pages to `wiki/log.md`.

### 4. Validate & Finish

1. Run all checks until green:
   ```bash
   uv run python scripts/lint_wiki.py
   uv run ty check
   uv run ruff check .
   uv run pytest
   ```
2. Run `npm --prefix site run docs:build` when the wiki or site changed.
3. After validation, use `wiki_queue.py mark` for each group of selected item IDs. The command acquires the ledger lock. Omit a group when it has no items.

   ```bash
   uv run python scripts/wiki_queue.py mark ingested <item-id> [<item-id> ...]
   uv run python scripts/wiki_queue.py mark rejected_signal <item-id> [<item-id> ...]
   ```

4. When called by `research`, return to its source-review and publication step. For standalone ingestion, commit and push according to `AGENTS.md`.
