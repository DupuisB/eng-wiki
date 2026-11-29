# AGENTS.md — Engineering Knowledge Compiler

## Architecture & Invariants
- Storage is plain Markdown + Git only. Never add vector DBs, SQLite/ORM layers, or external memory MCPs.
- `raw/` is immutable ground truth. Never edit, rename, or delete files inside `raw/`.
- `wiki/` holds synthesized teachings organized by concept/playbook, never by source.
- Run `uv run ty check`, `uv run ruff check .`, and `uv run pytest` before finishing any code change.
- Commit changes regularly using atomic conventional commits, and push all changes to the remote repository.

## Signal Filter
- Prioritize production post-mortems, failure modes, quantitative benchmarks, context/verification architectures, and concrete trade-offs.
- Discard vendor announcements lacking benchmarks and generic tutorial fluff.
- Optimize extraction for a systems-minded ML/Software Engineer shipping high-throughput, verifiable code.

## Workflows
### 1. INGEST
- Read `wiki/index.md` first to see existing pages.
- Process unindexed files in `raw/`. Extract concrete mechanisms, quantitative claims, and failure modes—never generic summaries.
- Update existing `wiki/concepts/` or `wiki/playbooks/` pages rather than creating duplicate topics.
- Every wiki page must include YAML frontmatter: `topic`, `confidence` (`low` | `medium` | `high`), `last_verified` (YYYY-MM-DD), and `sources` (list of `raw/...` paths).
- Preserve disagreements in a `## Tensions & Trade-offs` section with dates and context; never silently overwrite conflicting claims.
- Update `wiki/index.md` (1-line summary per page) and append an entry to `wiki/log.md`.
- Keep individual wiki/ pages under ~250 lines; if a page grows larger, split out sub-mechanisms into linked pages ([[concepts/...]]) and keep the parent page as a crisp overview.

### 2. QUERY
- Read `wiki/index.md`, open only the relevant `wiki/` pages, and answer with inline citations to `raw/` paths.

### 3. LINT
- Flag orphan pages, contradicted claims, and `wiki/watchlist/` entries older than 60 days without validation.

