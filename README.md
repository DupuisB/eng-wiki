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
   - **Tier 1**: Direct practitioner talks, primary lab engineering, and systems/ML deep-dives (`AI Engineer`, `Anthropic Engineering`, `Simon Willison`, `Eugene Yan`, `Hamel Husain`, `Drew Breunig`, `Marc Brooker`, `Jepsen`).
   - **Tier 2**: Large-scale production infrastructure and incident post-mortems (`Fly.io Blog`, `Cloudflare Blog`, `Datadog Engineering`).

## 16 Focus Pillars

All source ingestion (`INGEST`), human-facing synthesis (`SYNTHESIZE`), and gap tracking (`wiki/pillars.md`) are anchored on 16 permanent focus pillars:

1. Multi-agent orchestration and collaboration patterns
2. Best-in-class agentic workflows
3. Effective agent prompting
4. Context engineering and memory hygiene
5. Current agent capabilities and hard limitations
6. Designing and writing effective Skills (`SKILL.md`) and `AGENTS.md`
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
├── AGENTS.md           # Compiler invariants, 16 Focus Pillars, and workflow specs
├── .agents/skills/     # Reusable agent workflows (research, ingest, wiki-audit, synthesize-site)
├── sources.yaml        # Tiered RSS and YouTube feeds
├── state.json          # Ingestion cursor state for fetch_sources.py and fetch_url.py
├── scripts/
│   ├── fetch_sources.py
│   ├── fetch_url.py           # Targeted primary-source archiver for raw/research/
│   ├── lint_wiki.py           # Structural linter for wiki/
│   ├── verify_diff_claims.py  # Diff claim & archive evidence extractor for PR review
│   ├── wiki_ledger.py         # Atomic JSON ledger locking and staged writes
│   └── wiki_queue.py          # Pending queue, status marking, and catalog search
├── site/               # VitePress web portal (srcDir: ../wiki)
├── tests/
│   ├── test_fetch_sources.py
│   ├── test_fetch_url.py
│   ├── test_wiki_lint.py
│   └── test_workflow_evals.py
├── raw/                # Immutable primary sources (never edit)
│   ├── articles/       # Markdown articles with frontmatter
│   ├── research/       # Verbatim primary sources archived via fetch_url.py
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

## Agent Skills & Operational Workflows

All multi-step maintenance loops live in `.agents/skills/`, so you can trigger them with a short natural-language request instead of pasting long prompts:

| Skill | When to use | Example prompt |
| :--- | :--- | :--- |
| [`research`](.agents/skills/research/SKILL.md) | Investigate a topic or close a `wiki/pillars.md` gap | *"Research \<topic\>"* |
| [`ingest`](.agents/skills/ingest/SKILL.md) | Compile pending `raw/` files in `state.json` into `wiki/` | *"Run ingest on pending sources"* |
| [`wiki-audit`](.agents/skills/wiki-audit/SKILL.md) | Split overgrown pages, reconcile contradictions, audit 60-day `watchlist/` TTLs | *"Run a wiki-audit pass"* |
| [`synthesize-site`](.agents/skills/synthesize-site/SKILL.md) | Refresh `wiki/guides/` narrative prose, weave cross-links, and verify `site/` | *"Run synthesize-site"* |

### 1. Fetch New Sources (`fetch_sources.py` & `fetch_url.py`)

Preview new feed items without writing files:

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

Archive specific primary URLs into `raw/research/` (used by the `research` skill):

```bash
uv run python scripts/fetch_url.py --tag <slug> <url_1> <url_2> ...
```

### 2. RESEARCH (Scout → Archive → Compile)

Ask an agent *"Research \<topic\>"* (or *"Close the gap in Pillar N"*). The research skill archives and compiles a tagged batch on a research branch. It runs the checks, verifies claims against the archives, and prepares the branch for PR review. GitHub Pages publishes from `main` after review.

### 3. INGEST (Compile `raw/` → `wiki/`)

After running `fetch_sources.py`, ask an agent to *"Run ingest"*. The ingest skill lists pending archives, compiles reference pages, links new pages from a guide, and validates the wiki before updating the ledger.

```bash
uv run python scripts/wiki_queue.py queue
uv run python scripts/wiki_queue.py search "context engineering"
uv run python scripts/wiki_queue.py search --pillar 6
```

### 4. LINT & Audit (`lint_wiki.py` + `wiki-audit`)

Run deterministic structural checks anytime:

```bash
uv run python scripts/lint_wiki.py
```

Periodically ask an agent to *"Run a wiki-audit pass"* (`.agents/skills/wiki-audit/SKILL.md`) to split pages approaching 260 lines, reconcile unlinked contradictions into `## Tensions & Trade-offs`, and graduate or prune 60-day `wiki/watchlist/` items.

### 5. CONNECT + SYNTHESIZE & Build Site

After major ingestion batches, ask an agent to *"Run synthesize-site"* (`.agents/skills/synthesize-site/SKILL.md`) to keep 100% of atomic pages reachable from `wiki/guides/` in narrative prose and verify the VitePress build:

```bash
uv run python scripts/lint_wiki.py
uv run ty check && uv run ruff check . && uv run pytest
npm --prefix site run docs:build
```
