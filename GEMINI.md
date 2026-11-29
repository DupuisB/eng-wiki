# AGENTS.md — Engineering Knowledge Compiler

## Architecture & Invariants
- Storage is plain Markdown + Git only. Never add vector DBs, SQLite/ORM layers, or external memory MCPs.
- `raw/` is immutable ground truth. Never edit, rename, or delete files inside `raw/`.
- `wiki/` is intentionally split into two voices, served directly by `site/` (VitePress `srcDir: '../wiki'`, zero Markdown duplication):
  - **Reference Layer** (`concepts/`, `playbooks/`, `watchlist/`, `index.md`): concise, mechanism-dense, packed with exact formulas, quantitative benchmarks, edge cases, and inline `raw/` citations for fast agent retrieval and engineer lookup.
  - **Human Synthesis Layer** (`home.md` rewritten to `/` and `guides/`): agreeable, readable narrative prose written like a thoughtful senior engineer explaining things over coffee—leading with intuition, mental models, and real-world failure stories, avoiding telegraphic bullet dumps or mid-sentence citation clutter, and linking naturally into the Reference Layer for deep numbers.
- Run `uv run ty check`, `uv run ruff check .`, and `uv run pytest` before finishing any code change.
- Always commit and push all changes to the remote repository after finishing any task, using atomic conventional commits.

## Focus Pillars & Signal Filter
Every `INGEST`, `SYNTHESIZE`, and source-hunting pass prioritizes these **16 permanent Focus Pillars** (tracked for coverage and gaps in `wiki/pillars.md`):
1. **Multi-agent orchestration & collaboration patterns** (swarms, handoffs, coordination bounds)
2. **Best-in-class agentic workflows** (end-to-end coding, migration, and software-factory loops)
3. **Effective agent prompting** (prompt engineering, prompt debt, programmatic optimization)
4. **Context engineering & memory hygiene** (attention budgets, compaction, progressive loading, forgetting)
5. **Current agent capabilities & hard limitations** (multi-turn decay, evals, bounded decision models)
6. **Designing & writing effective Skills (`SKILL.md`) and `AGENTS.md`** (instruction hierarchy, progressive disclosure, evals)
7. **High-leverage tools & MCPs worth adopting** (vetted developer tooling, 60-day watchlist graduation)
8. **Token & cost optimization** (tool/model comparisons, trade-offs, spend caps, ROI)
9. **Repo structure for agent-assisted engineering** (layout, docs-as-code, harnesses, durable compute)
10. **Deterministic verification loops & closing the feedback loop** (external oracles, compilers, shadow traffic, evals)
11. **Diff hygiene, code review, & preventing "slop debt"** (back-pressure, review seams, defect economics)
12. **Agent-assisted debugging & observability** (closed-loop telemetry, tracing, profiling, incident triage)
13. **Security, sandboxing, & prompt-injection boundaries** (OS/VM containment, zero-at-rest creds, supply-chain defense)
14. **Making agents effective at UX/UI design** (visual feedback loops, trust calibration, defensive UX)
15. **Making agents effective at 3D design & conception** (CAD/mesh/scene generation, spatial verification)
16. **Preserving human skill retention & architectural ownership** (avoiding skill atrophy, org design, provenance)

Signal rules:
- Prioritize production post-mortems, failure modes, quantitative benchmarks, context/verification architectures, and concrete trade-offs.
- Discard vendor announcements lacking benchmarks and generic tutorial fluff.
- Optimize extraction for a systems-minded ML/Software Engineer shipping high-throughput, verifiable code.

## Workflows
### 1. INGEST
- Read `wiki/index.md` first to see existing pages, and check `state.json` for `raw/` files whose `compilation_status` is `"pending"` (or unset) rather than scanning `wiki/log.md`.
- Process uncompiled files in `raw/`. Extract concrete mechanisms, quantitative claims, and failure modes—never generic summaries.
- Update existing `wiki/concepts/` or `wiki/playbooks/` pages rather than creating duplicate topics.
- Every wiki page must include YAML frontmatter: `topic`, `confidence` (`low` | `medium` | `high`), `last_verified` (YYYY-MM-DD), and `sources` (list of distinct `raw/...` paths).
- Preserve disagreements in a `## Tensions & Trade-offs` section with dates and context; never silently overwrite conflicting claims.
- Update each triaged file's `compilation_status` in `state.json` to `"ingested"` or `"rejected_signal"`, update `wiki/index.md` (1-line summary per page), and append an entry to `wiki/log.md`.
- Keep individual wiki/ pages under ~250 lines; if a page grows larger, split out sub-mechanisms into linked pages ([[concepts/...]]) and keep the parent page as a crisp overview.
- **Single-Mechanism Rule**: One atomic mechanism or workflow per wiki page—never bundle unrelated topics into "X-and-Y" grab-bag files.

### 2. QUERY
- Read `wiki/index.md`, open only the relevant `wiki/` pages, and answer with inline citations to `raw/` paths.

### 3. LINT
- Run `uv run python scripts/lint_wiki.py` first for all structural checks (frontmatter schema, `raw/` citation paths, internal relative links & `[[...]]` wikilinks, `high` confidence source count >= 2, <= 260-line limit, `wiki/index.md` 1:1 parity across `guides/`, `concepts/`, `playbooks/`, and `watchlist/`, and 60-day `wiki/watchlist/` TTL).
- Reserve LLM review strictly for semantic contradictions (`## Tensions & Trade-offs`) and topic-splitting (enforcing the Single-Mechanism Rule).

### 4. CONNECT + SYNTHESIZE
- Run periodically after major INGEST batches (see `.agents/skills/synthesize-site/SKILL.md` for the full procedure).
- Audit coverage of `wiki/concepts/`, `wiki/playbooks/`, and `wiki/watchlist/` against the Human Synthesis Layer (`wiki/home.md` and `wiki/guides/`)—update existing guides (or split/add a guide if a new natural domain emerges) so 100% of atomic pages are reachable via a guide's narrative flow.
- **Preserve the two-layer voice**: write `wiki/home.md` and `wiki/guides/` in warm, flowing, senior-engineer narrative prose with clear transitions, intuitive mental models, and end-of-paragraph `raw/` citations; keep dense formulas, exact benchmarks, and exhaustive edge cases inside `concepts/` and `playbooks/`.
- Weave meaningful cross-links (`## Related Pages` using relative Markdown links `../guides/...`, `../concepts/...`, `../playbooks/...`) on any new or under-connected atomic pages so both human navigation and VitePress `Referenced By` backlinks stay dense and accurate.
- Keep `wiki/index.md` in 1:1 parity, append a summary entry to `wiki/log.md`, and verify zero warnings or broken links across `uv run python scripts/lint_wiki.py`, `uv run ty check`, `uv run ruff check .`, `uv run pytest`, and `npm --prefix site run docs:build`.

### 5. RESEARCH
- Investigate a specific engineering topic or coverage gap from `wiki/pillars.md` (see `.agents/skills/research/SKILL.md` for the full procedure).
- **Step 1 (Scout Primary Sources)**: Search for 5–10 high-signal primary engineering sources (engineering blog post-mortems, papers, conference talks, technical deep-dives). Explicitly reject SEO listicles, generic tutorials, and vendor fluff per the Signal Filter.
- **Step 2 (Archive Verbatim via `fetch_url.py`)**: Run `uv run python scripts/fetch_url.py --tag <slug> <urls...>` so `raw/research/` always holds immutable, verbatim primary text—never LLM-written summaries.
- **Step 3 (Compile & Connect)**: Run the standard `INGEST` workflow on the newly archived `raw/research/` files, update `wiki/pillars.md` coverage status, run `CONNECT` if new cross-domain links emerge, and validate with `uv run python scripts/lint_wiki.py` and `uv run pytest`.

