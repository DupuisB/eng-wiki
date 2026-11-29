<img src="assets/icon.svg" width="64" height="64" alt="">

# eng-wiki

An automated R&D and doctrine compiler that turns raw primary engineering sources (`raw/`) into compounding, falsifiable playbooks (`wiki/`).

It exists to separate durable system-design invariants, quantitative benchmarks, and production failure modes from short-lived AI hype. Storage is plain Markdown + Git—no vector DBs, SQLite/ORM layers, or external memory MCPs.

## Epistemic Rules

1. **Immutable ground truth & mandatory citations**: `raw/` is append-only and never edited, renamed, or deleted. Every claim in `wiki/` must cite its `raw/...` source path inline and in YAML frontmatter (`topic`, `confidence`, `last_verified`, `sources`).
2. **Single-Mechanism Rule**: One atomic mechanism or workflow per wiki page—never bundle unrelated topics into "X-and-Y" grab-bag files.
3. **Preserve disagreement**: Conflicting production findings are never averaged into false consensus. Divergent results are recorded side-by-side in `## Tensions & Trade-offs` with dates and operating context.
4. **60-day watchlist TTL**: Unproven tools, MCPs, and contested claims land in `wiki/watchlist/` with `last_verified` (YYYY-MM-DD). Entries older than 60 days are flagged by `LINT` and only graduate to `wiki/playbooks/` after surviving real codebase use.
5. **Source tiering by skin-in-the-game** (`sources.yaml`):
   - **Tier 1**: Direct practitioner talks and primary lab engineering (`AI Engineer`, `Anthropic Engineering`, `Simon Willison`).
   - **Tier 2**: Large-scale production infrastructure and incident post-mortems (`Cloudflare Blog`, `Datadog Engineering`).

## 16 Focus Pillars

All source ingestion (`INGEST`), human-facing synthesis (`SYNTHESIZE`), and gap tracking (`wiki/pillars.md`) are anchored on 16 permanent focus pillars:

1. Multi-agent orchestration and collaboration patterns
2. Best-in-class agentic workflows
3. Effective agent prompting
4. Context engineering and memory hygiene
5. Current agent capabilities and hard limitations
6. Designing and writing effective Skills (`SKILL.md`) and MCPs
7. High-leverage tools and MCPs worth adopting
8. Token and cost optimization (tool comparisons, trade-offs, and ROI)
9. Repo structure for agent-assisted engineering
10. Deterministic verification loops and closing the feedback loop
11. Diff hygiene, code review, and preventing "slop debt"
12. Agent-assisted debugging and observability
13. Security, sandboxing, and prompt-injection boundaries
14. Making agents effective at UX/UI design
15. Making agents effective at 3D design and conception
16. Preserving human skill retention and architectural ownership

See [`wiki/pillars.md`](wiki/pillars.md) for the live Coverage & Gap Map showing which wiki pages cover each pillar and where thin/zero-coverage gaps remain.

## Directory Layout

```text
.
├── AGENTS.md           # Compiler invariants, 16 Focus Pillars, and INGEST/QUERY/LINT/SYNTHESIZE specs
├── sources.yaml        # Tiered RSS and YouTube feeds
├── state.json          # Ingestion cursor state for fetch_sources.py
├── scripts/
│   ├── fetch_sources.py
│   └── lint_wiki.py
├── site/               # VitePress web portal (srcDir: ../wiki)
├── tests/
│   └── test_fetch_sources.py
├── raw/                # Immutable primary sources (never edit)
│   ├── articles/       # Markdown articles with frontmatter
│   └── talks/          # YouTube talk transcripts with frontmatter
└── wiki/               # Compiled knowledge (Reference + Human Synthesis layers)
    ├── home.md         # Human-facing landing page (rewritten to / in VitePress)
    ├── pillars.md      # 16 Focus Pillars Coverage & Gap Map
    ├── index.md        # 1-line summary per page
    ├── log.md          # Append-only ingestion & maintenance log
    ├── guides/         # Narrative synthesis guides for human reading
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
Follow AGENTS.md (including Signal Filter) and run INGEST on all uncompiled files in raw/ (entries in state.json with compilation_status "pending" or unset). Read wiki/index.md first, update existing wiki/concepts/ or wiki/playbooks/ pages rather than creating duplicates, preserve disagreements in ## Tensions & Trade-offs, keep pages under ~250 lines, update compilation_status in state.json ("ingested" or "rejected_signal"), and update wiki/index.md and wiki/log.md.
```

### 3. LINT (Audit `wiki/` Integrity)

Run deterministic structural checks first:

```bash
uv run python scripts/lint_wiki.py
```

Then run LLM review strictly for semantic contradictions and topic-splitting:

```text
Follow AGENTS.md and run LINT across wiki/: run `uv run python scripts/lint_wiki.py` first for structural checks, then review pages strictly for contradicted claims not captured in ## Tensions & Trade-offs and any multi-topic grab-bag pages that violate the Single-Mechanism Rule.
```
