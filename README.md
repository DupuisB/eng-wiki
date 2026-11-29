<img src="assets/icon.svg" width="64" height="64" alt="">

# eng-wiki

An automated R&D and doctrine compiler that turns raw primary engineering sources (`raw/`) into compounding, falsifiable playbooks (`wiki/`).

It exists to separate durable system-design invariants, quantitative benchmarks, and production failure modes from short-lived AI hype. Storage is plain Markdown + Git—no vector DBs, SQLite/ORM layers, or external memory MCPs.

## Epistemic Rules

1. **Immutable ground truth & mandatory citations**: `raw/` is append-only and never edited, renamed, or deleted. Every claim in `wiki/` must cite its `raw/...` source path inline and in YAML frontmatter (`topic`, `confidence`, `last_verified`, `sources`).
2. **Preserve disagreement**: Conflicting production findings are never averaged into false consensus. Divergent results are recorded side-by-side in `## Tensions & Trade-offs` with dates and operating context.
3. **60-day watchlist TTL**: Unproven tools, MCPs, and contested claims land in `wiki/watchlist/` with `last_verified` (YYYY-MM-DD). Entries older than 60 days are flagged by `LINT` and only graduate to `wiki/playbooks/` after surviving real codebase use.
4. **Source tiering by skin-in-the-game** (`sources.yaml`):
   - **Tier 1**: Direct practitioner talks and primary lab engineering (`AI Engineer`, `Anthropic Engineering`, `Simon Willison`).
   - **Tier 2**: Large-scale production infrastructure and incident post-mortems (`Cloudflare Blog`, `Datadog Engineering`).

## Directory Layout

```text
.
├── AGENTS.md           # Compiler invariants, Signal Filter, and INGEST/QUERY/LINT specs
├── sources.yaml        # Tiered RSS and YouTube feeds
├── state.json          # Ingestion cursor state for fetch_sources.py
├── scripts/
│   └── fetch_sources.py
├── tests/
│   └── test_fetch_sources.py
├── raw/                # Immutable primary sources (never edit)
│   ├── articles/       # Markdown articles with frontmatter
│   └── talks/          # YouTube talk transcripts with frontmatter
└── wiki/               # Compiled knowledge organized by concept/playbook
    ├── index.md        # 1-line summary per page
    ├── log.md          # Append-only ingestion & maintenance log
    ├── concepts/       # Mechanisms, architectures, and benchmarks
    ├── playbooks/      # Operational procedures and decision frameworks
    └── watchlist/      # Unproven tools and contested claims (60-day TTL)
```

## Operational Workflows

### 1. Fetch New Sources (`fetch_sources.py`)

Preview new items without writing files:

```bash
uv run python scripts/fetch_sources.py --dry-run
```

Fetch new RSS articles and YouTube transcripts into `raw/` (updates `state.json`):

```bash
uv run python scripts/fetch_sources.py
```

Backfill YouTube channels via `yt-dlp` (with optional per-source cap):

```bash
uv run python scripts/fetch_sources.py --backfill --limit 20
```

Run checks after any script/test edit:

```bash
uv run ty check && uv run ruff check . && uv run pytest
```

### 2. INGEST (Compile `raw/` → `wiki/`)

Copy-paste prompt for an agent session:

```text
Follow AGENTS.md (including Signal Filter) and run INGEST on all unindexed files in raw/ (everything not yet listed in wiki/log.md). Read wiki/index.md first, update existing wiki/concepts/ or wiki/playbooks/ pages rather than creating duplicates, preserve disagreements in ## Tensions & Trade-offs, keep pages under ~250 lines, and update wiki/index.md and wiki/log.md.
```

### 3. LINT (Audit `wiki/` Integrity)

Copy-paste prompt for an agent session:

```text
Follow AGENTS.md and run LINT across wiki/: flag any orphan pages missing from wiki/index.md, any raw/ files missing from wiki/ sources, any pages exceeding ~250 lines or missing required YAML frontmatter, any contradicted claims not captured in ## Tensions & Trade-offs, and any wiki/watchlist/ entries with last_verified older than 60 days.
```
