# AGENTS.md — Engineering Knowledge Compiler

## Architecture & Invariants
- Storage is plain Markdown + Git only. Never add vector DBs, SQLite/ORM layers, or external memory MCPs.
- `raw/` is immutable ground truth. Never edit, rename, or delete files inside `raw/`.
- `wiki/` holds synthesized teachings organized by concept/playbook, never by source.
- Run `uv run ty check`, `uv run ruff check .`, and `uv run pytest` before finishing any code change.
- Always commit and push all changes to the remote repository after finishing any task, using atomic conventional commits.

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
- **Single-Mechanism Rule**: One atomic mechanism or workflow per wiki page—never bundle unrelated topics into "X-and-Y" grab-bag files.

### 2. QUERY
- Read `wiki/index.md`, open only the relevant `wiki/` pages, and answer with inline citations to `raw/` paths.

### 3. LINT
- Run `uv run python scripts/lint_wiki.py` first for all structural checks (frontmatter schema, `raw/` citation paths, `high` confidence source count >= 2, <= 260-line limit, `wiki/index.md` 1:1 parity, and 60-day `wiki/watchlist/` TTL).
- Reserve LLM review strictly for semantic contradictions (`## Tensions & Trade-offs`) and topic-splitting (enforcing the Single-Mechanism Rule).

