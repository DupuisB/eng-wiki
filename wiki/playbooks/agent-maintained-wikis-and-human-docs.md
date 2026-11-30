---
topic: Agent-Maintained Wikis and Human-Facing Documentation
confidence: high
last_verified: 2026-11-30
sources:
  - raw/research/2026-10-16-llm-wiki.md
  - raw/research/2026-01-31-documentation-drift-in-ai-generated-pull-requests.md
  - raw/research/2025-05-14-codewiki-automated-repository-level-documentation-at-scale.md
  - raw/research/2016-05-03-repoagent-an-llm-powered-open-source-framework-for-repository-level-code-documen.md
  - raw/research/2024-09-03-the-llms-txt-file-v2-1.md
  - raw/research/2026-02-03-making-agent-friendly-pages-with-content-negotiation.md
  - raw/research/2026-11-13-deepwiki-repository-wikis.md
---

# Agent-Maintained Wikis & Human-Facing Documentation

## Core Mechanisms

### 1. Three-Layer Compiled Wiki Architecture (`llm-wiki`)
- **Compilation over stateless RAG**: Rather than re-deriving answers from raw chunks on every query, an agent incrementally compiles immutable sources into an interlinked Markdown wiki so cross-references, contradiction flags, and syntheses compound over time (`raw/research/2026-10-16-llm-wiki.md`).
- **Three strict layers**:
  1. **Raw sources** (`raw/`): Immutable ground truth (articles, papers, transcripts, local assets); the agent reads but never edits them.
  2. **The wiki** (`wiki/`): Agent-owned Markdown entity, concept, comparison, and synthesis pages; human curates sources and questions while the agent handles cross-referencing and bookkeeping (touching 10–15 pages per ingest).
  3. **The schema** (`CLAUDE.md` / `AGENTS.md`): Co-evolved workflow contract defining directory layout, citation rules, and maintenance loops (`raw/research/2026-10-16-llm-wiki.md`).
- **Three core operations + two navigation files**:
  - **Ingest → Query → Lint**: Every ingest updates `index.md` (content-oriented 1-line catalog, sufficient up to ~100 sources / hundreds of pages before hybrid BM25+vector CLI/MCP search like `qmd` is needed) and appends to `log.md` (chronological `## [YYYY-MM-DD] <op> | <title>` entries). Valuable query syntheses are filed back into the wiki rather than left in chat history (`raw/research/2026-10-16-llm-wiki.md`).
  - **Deterministic lint before LLM review**: Implementations such as MindBase compute `broken citation` (missing `@path`), `broken link` (dangling `[[wikilink]]`), `lnk stale` (renamed/deleted git targets), and `near duplicate` page pairs in code at lint time, plus log pages read vs. cited per query to catch retrieval misses (`raw/research/2026-10-16-llm-wiki.md`).

### 2. Repository-Level Codebase Wiki Generation
- **AST/Call-Graph Decomposition (`RepoAgent`)**: Single-snippet summarization fails on cross-module semantics. `RepoAgent` builds a hierarchical project tree via ASTs and extracts bidirectional `Caller`/`Callee` edges (via `jedi`) into a DAG, generating structured 5-part docs (Functionality, Parameters, Code Description, Notes, Examples) in **bottom-up topological order** (`raw/research/2016-05-03-repoagent-an-llm-powered-open-source-framework-for-repository-level-code-documen.md`).
  - *Incremental Git pre-commit updates*: Regenerates only when an object's code changes, referrers drop it, or new references appear—skipping updates when callees change per the Dependency Inversion Principle. In blind preference tests (150 objects each), `RepoAgent` beat human-written docs **70%** on `Transformers` and **91.33%** on `LlamaIndex` (`raw/research/2016-05-03-repoagent-an-llm-powered-open-source-framework-for-repository-level-code-documen.md`).
- **Hierarchical Dynamic Delegation (`CodeWiki` + `CodeWikiBench`)**: To scale across 86K–1.4M LOC in 7 languages (Python, JS, TS, Java, C#, C, C++), `CodeWiki` parses ASTs via Tree-Sitter into a `depends_on` graph, decomposes from zero-in-degree entry points, delegates complex sub-modules dynamically to sub-agents, uses a global cross-reference registry to avoid duplication, and synthesizes parent overviews + diagrams bottom-up (`raw/research/2025-05-14-codewiki-automated-repository-level-documentation-at-scale.md`).
  - *Benchmarks*: On `CodeWikiBench` (21 repos, hierarchical rubrics evaluated by 3 judge models), `CodeWiki` (Claude Sonnet 4) scored **68.79% ± 3.84** vs. **64.06% ± 3.60** for `DeepWiki` and **64.80% ± 4.07** with open-source `Kimi K2`. Performance splits sharply by language family: **79.14%** on scripting languages (Python/JS/TS) vs. **53.24%** on systems languages (C/C++) due to pointers, manual memory, and template metaprogramming (`raw/research/2025-05-14-codewiki-automated-repository-level-documentation-at-scale.md`).
- **Explicit Repo Steering (`.devin/wiki.json`)**: Automatic clustering skips critical folders in large monorepos. `DeepWiki` solves this with a committed `.devin/wiki.json` (`repo_notes` + explicit `pages` list with `title`, `purpose`, `parent`, `page_notes`; capped at 30 pages / 80 enterprise, 100 notes, 10k chars/note) that bypasses cluster planning to guarantee exact page coverage (`raw/research/2026-11-13-deepwiki-repository-wikis.md`).

### 3. Documentation Drift & Co-Change Governance in AI PRs
- **Empirical drift rate**: Across **29,669** AI-generated PRs (2,585 repos in AIDev: Codex, Claude Code, Devin, Copilot, Cursor), **63.2%** modify code without co-updating any documentation file—ranging from **48.1%** (Claude Code) to **72.8%** (Devin), and varying by task: **55.2%** on `feat` vs. **77.5%** on `refactor` (`raw/research/2026-01-31-documentation-drift-in-ai-generated-pull-requests.md`).
- **Defect and velocity associations**:
  - *Merge speed*: Co-changed PRs are **3.9× larger** (24.83 vs. 6.43 files) yet clear faster (median **40 s vs. 184 s**; 67.3% vs. 55.9% merged within 5 min).
  - *Fix paradox*: At the PR level, co-changed PRs appear to attract +79% more fixes due to 3.9× larger file exposure; holding exposure fixed at individual changed code files (**177,743 file-changes**), drifted files incur **+8.6%** (30d), **+11.3%** (60d), and **+11.7%** (90d) more subsequent same-file fixes (`raw/research/2026-01-31-documentation-drift-in-ai-generated-pull-requests.md`).
  - *Compounding debt*: Undocumented files are re-documented within 90 days at half the rate of documented files (**24.0% vs. 48.2%**; OR **3.2×**, $p<10^{-9}$; +18.9 pp within the same repo), meaning agents lay down sticky documentation debt unless prompted to document revisited files, not just new ones (`raw/research/2026-01-31-documentation-drift-in-ai-generated-pull-requests.md`).

### 4. Dual-Audience Serving (`llms.txt` v2.1 & HTTP Content Negotiation)
- **Curated `/llms.txt` index + `.md` alternates**: `llms.txt` v2.1 places a strict-format Markdown table of contents (H1 title, blockquote summary, optional `Base URL:`, H2 link lists) at root or subpath (`/docs/llms.txt`) alongside `.md` equivalents (`page.html.md` or `page.md`) advertised via `<link rel="alternate" type="text/markdown">` and `rel="describedby"` (`raw/research/2024-09-03-the-llms-txt-file-v2-1.md`).
- **HTTP Content Negotiation (`Accept: text/markdown`)**: Rather than forcing agents to guess `.md` URLs, Vercel routes requests carrying `Accept: text/markdown` to a Markdown handler at the **same URL**, shrinking a typical page from **500 KB HTML to 3 KB Markdown (-99.37% payload)** and exposing hierarchical `sitemap.md` endpoints (`raw/research/2026-02-03-making-agent-friendly-pages-with-content-negotiation.md`).

## Tensions & Trade-offs
- **Automated code-mirror wikis vs. human mental-model docs**: `RepoAgent` and `CodeWiki` excel at bottom-up API/architecture reference synced via Git hooks, whereas human-centric doc playbooks (`scaffold-docs`) warn that exhaustive code-mirroring overwhelms human readers who need deliberate non-goals and mental models—requiring teams to separate machine-generated reference from human-approved narrative guides (`raw/research/2016-05-03-repoagent-an-llm-powered-open-source-framework-for-repository-level-code-documen.md`, `raw/research/2025-05-14-codewiki-automated-repository-level-documentation-at-scale.md`).
- **Explicit steering vs. zero-config discovery**: Fully automatic clustering (`CodeWiki`, default `DeepWiki`) scales without manual config, but large repos hit coverage blind spots that require committing explicit `.devin/wiki.json` or `index.md` manifests (`raw/research/2026-11-13-deepwiki-repository-wikis.md`, `raw/research/2026-10-16-llm-wiki.md`).
- **Static `.md` URLs vs. HTTP `Accept` negotiation**: Separate `.md` endpoints work on static hosts (GitHub Pages) without server-side header routing, whereas `Accept: text/markdown` rewrites eliminate URL-guessing across arbitrary sites (`raw/research/2024-09-03-the-llms-txt-file-v2-1.md`, `raw/research/2026-02-03-making-agent-friendly-pages-with-content-negotiation.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Docs-as-Code Linting and Code-First Design Systems](../playbooks/docs-as-code-and-design-systems.md)
- [Humanizing Agent Prose and Writing Style Instructions](../playbooks/humanizing-agent-prose-and-style-guides.md)
- [Designing Repository Context Files (`AGENTS.md`, `CLAUDE.md`, and `GEMINI.md`)](../playbooks/repository-context-files-agents-md.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
