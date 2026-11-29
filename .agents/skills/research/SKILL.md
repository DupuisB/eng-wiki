---
name: research
description: Run the reusable RESEARCH workflow to investigate an engineering topic or wiki/pillars.md coverage gap, scout 5–10 high-signal primary sources, archive verbatim Markdown into raw/research/ via scripts/fetch_url.py, and compile into wiki/ without violating epistemic rules.
---

# RESEARCH Workflow (`research`)

Use this skill when investigating a specific engineering topic or closing a `Thin (Gap)` / `Gap` item in `wiki/pillars.md`. It enforces a strict boundary between **primary source acquisition** (`raw/research/` via deterministic tooling) and **knowledge compilation** (`wiki/` via `INGEST` + `CONNECT`).

## Epistemic Rules (Non-Negotiable)
- **`raw/research/` is immutable, verbatim primary text only.** Never write LLM-generated summaries, paraphrases, or search snippets into `raw/`. Every file in `raw/research/` must be produced by `scripts/fetch_url.py`.
- **Honor the Signal Filter** (`AGENTS.md`):
  - **Accept**: Production post-mortems, peer-reviewed or arXiv systems papers, conference engineering talks (YouTube), maintainer deep-dives, and benchmarked case studies.
  - **Reject**: SEO listicles, generic "getting started" tutorials, vendor marketing announcements lacking benchmarks, and AI-rewritten aggregator blogs.
- **Preserve the Two-Layer Voice** when compiling into `wiki/`:
  - Reference Layer (`concepts/`, `playbooks/`, `watchlist/`): dense mechanisms, exact numbers/formulas, failure modes, and inline `raw/research/...` citations.
  - Human Synthesis Layer (`guides/`, `home.md`): narrative prose with end-of-paragraph `raw/...` citations.

## Step-by-Step Procedure

### Step 1: Scout Primary Sources
1. Read `wiki/pillars.md` and `wiki/index.md` to confirm the exact gap, existing terminology, and what is already covered.
2. Search for **5–10 high-signal primary engineering sources** (articles, papers, or YouTube engineering talks) that address the topic or pillar gap with concrete mechanisms, benchmarks, or failure modes.
3. Filter candidates strictly against the Signal Filter above; discard SEO listicles, generic tutorials, and vendor fluff before archiving.

### Step 2: Archive Verbatim via `fetch_url.py`
Run the deterministic archiver with a concise topic `--tag <slug>`:

```bash
uv run python scripts/fetch_url.py --tag <slug> <url_1> <url_2> ...
```

- `scripts/fetch_url.py` extracts web articles/papers via `trafilatura` and YouTube talk transcripts via `yt-dlp` + `youtube-transcript-api`, enforces the `min_words` threshold (`400` by default), writes `raw/research/<YYYY-MM-DD>-<slug>.md` with standard YAML frontmatter (`title`, `url`, `published_at`, `fetched_at`, `tier`, `research_tag`), and records URLs in `state.json` to prevent duplicates.
- Inspect the `written` / `skipped_filter` / `skipped_unavailable` output. If a URL is rejected as too short or unavailable, replace it with another primary source rather than lowering standards.

### Step 3: Compile & Connect
1. **INGEST**: Run the standard `INGEST` workflow (`AGENTS.md`) on the newly archived `raw/research/*.md` files:
   - Update existing `wiki/concepts/` or `wiki/playbooks/` pages where mechanisms belong, or create new atomic pages following the Single-Mechanism Rule (<= 250 lines, YAML frontmatter with `topic`, `confidence`, `last_verified`, `sources`, and `## Tensions & Trade-offs` for conflicting claims).
   - Update `wiki/index.md` (1:1 parity) and append an entry to `wiki/log.md`.
2. **Update `wiki/pillars.md`**: Update the relevant pillar status (`Gap` → `Thin (Gap)` / `Partial` / `Strong`) and add the new or updated `wiki/` page links under `## Detailed Pillar Mapping`.
3. **CONNECT**: If new cross-domain links emerge or a new atomic page needs a parent guide link, weave `## Related Pages` links and update the corresponding `wiki/guides/*.md` narrative (or run the full `synthesize-site` skill for larger batches).
4. **Validate**: Run all checks until green:
   ```bash
   uv run python scripts/lint_wiki.py
   uv run ty check
   uv run ruff check .
   uv run pytest
   ```
5. Commit and push all changes using atomic conventional commits (e.g., `docs(research): archive and ingest <topic> primary sources`).
