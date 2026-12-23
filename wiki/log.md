# Engineering Knowledge Log

## 2026-11-29 â€” Pilot INGEST (5 files)
- Ingested `raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md` â†’ created `wiki/concepts/quantile-sketches.md`.
- Ingested `raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md` â†’ created `wiki/playbooks/fault-tolerant-batch-pipelines.md`.
- Ingested `raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md` â†’ created `wiki/playbooks/agentic-software-factories.md`.
- Ingested `raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md` â†’ created `wiki/concepts/bounded-decision-models.md`.
- Ingested `raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md` â†’ created `wiki/concepts/llm-as-a-judge-verification.md` and updated `wiki/concepts/bounded-decision-models.md`.
- Initialized `wiki/index.md` and `wiki/log.md`.

## 2026-11-29 â€” Full Map-Reduce INGEST (190 files)
- Processed remaining 190 unindexed `raw/articles/` and `raw/talks/` files via 13 map-phase extraction batches (`.tmp/batch-1.md`..`batch-13.md`) and reduced them into 34 new/updated pages across `wiki/concepts/`, `wiki/playbooks/`, and `wiki/watchlist/` (total: 27 concepts, 12 playbooks, 1 watchlist = 40 pages covering all 195 `raw/` sources).
- Updated `wiki/concepts/bounded-decision-models.md` and `wiki/playbooks/agentic-software-factories.md` with System 1 (`Clef`/`Clairic`/Workday) and software-factory findings.
- Updated `wiki/index.md` and ran LINT verification.

## 2026-11-29 â€” Structural LINT Hardening & Grab-Bag Splits
- Added `scripts/lint_wiki.py` and `tests/test_wiki_lint.py` to enforce frontmatter schema, `raw/` citation paths, `confidence: high` >= 2 sources, <= 260-line limit, `wiki/index.md` 1:1 parity, and 60-day `wiki/watchlist/` TTL.
- Recalibrated single-source pages (`contextual-retrieval-and-rag.md`, `quantile-sketches.md`, `fault-tolerant-batch-pipelines.md`, `splitting-shared-databases.md`) from `confidence: high` to `medium`.
- Split `wiki/concepts/cloud-iam-chatops-and-post-quantum-privacy.md` into `cloud-iam-and-security-chatops.md` and `post-quantum-anonymous-credentials.md`.
- Split `wiki/concepts/high-scale-ui-and-data-visualization.md` into `browser-ui-rendering-and-scheduling.md`, `high-scale-data-visualization.md`, and `steganographic-screenshot-watermarking.md`.
- Updated `wiki/index.md` (total: 30 concepts, 12 playbooks, 1 watchlist = 43 pages).

## 2026-11-29 â€” Map-Reduce INGEST (409 unindexed files across 20 batches)
- Partitioned 409 unindexed `raw/articles/` files into 20 parallel map batches (`.tmp/batch-1.md`..`.tmp/batch-20.md`), extracting 243 high-signal sources and filtering 166 low-signal/career/tutorial files.
- Reduced into 33 new atomic single-mechanism pages and 18 updated existing pages across `wiki/concepts/`, `wiki/playbooks/`, and `wiki/watchlist/` (total: 63 concepts, 20 playbooks, 1 watchlist = 84 pages covering 438 high-signal `raw/` sources).
- Updated `wiki/index.md` and `wiki/log.md`, removed `.tmp/`, and verified green `lint_wiki.py` and `pytest`.

## 2026-11-29 â€” CONNECT + SYNTHESIZE (6 Domain Guides & Full Cross-Link Graph)
- Created 6 human entry-point synthesis guides in `wiki/guides/` covering 100% (84/84) of atomic pages across Agentic Systems, Distributed Systems & Resilience, Databases & Data Pipelines, Applied ML & Evaluation, Runtimes & Observability, and Security & Engineering Leverage.
- Executed a full CONNECT pass weaving curated `## Related Pages` cross-links across all 84 atomic pages in `wiki/concepts/`, `wiki/playbooks/`, and `wiki/watchlist/`.
- Extended `scripts/lint_wiki.py` and `tests/test_wiki_lint.py` to enforce `wiki/guides/` 1:1 index parity and validate all internal relative links and `[[...]]` wikilinks.
- Upgraded the VitePress portal (`site/`) with Synthesis Guides navigation, landing-page guide cards, article metadata badges, and auto-computed `Referenced By` backlinks.

## 2026-11-29 â€” Human Synthesis Voice Rewrite & `wiki/home.md`
- Rewrote all 6 synthesis guides in `wiki/guides/` in readable, senior-engineer narrative prose with intuitive mental models, real-world failure stories, clean paragraph-end `raw/` citations, and 100% (84/84) coverage of atomic pages.
- Added narrative landing page `wiki/home.md` (mapped to `/` via VitePress `rewrites`, with `wiki/index.md` mapped to `/catalog`), updated `scripts/lint_wiki.py` to validate `wiki/home.md`, and codified the Reference Layer vs. Human Synthesis Layer distinction in `AGENTS.md` and `.agents/skills/synthesize-site/SKILL.md`.

## 2026-11-29 â€” Audit Remediation, Single-Mechanism Splits, & Compilation State
- Hardened `scripts/fetch_sources.py` and `scripts/fetch_url.py` with exclusive file creation (`open(..., "x")`), strict YouTube host checks, arXiv PDF-to-HTML/abs rewriting, and Jepsen `/analyses/` link following.
- Backfilled `compilation_status` (`ingested` / `rejected_signal`) in `state.json` across all 604 archived `raw/` files and hardened `scripts/lint_wiki.py` with duplicate-source rejection, CONNECT link/reachability enforcement, and hardcoded page-count checks.
- Fixed DDSketch $p_{99}$ relative-error wording in `wiki/concepts/quantile-sketches.md` against `raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md`.
- Split `wiki/watchlist/ai-eval-and-model-risks.md` into 4 independent watchlist entries and split 4 multi-topic grab-bag pages (`distributed-consensus-and-query-engines.md`, `dns-and-edge-control-planes.md`, `testing-ci-and-docs-automation.md`, `engineering-org-and-developer-experience.md`) into 12 focused single-mechanism pages.

## 2026-11-29 â€” Parallel Map-Reduce RESEARCH Pass (Closing All 4 `wiki/pillars.md` Gaps)
- Scouted and archived 26 verbatim primary sources into `raw/research/` via `scripts/fetch_url.py` across Pillars 7 (`tools-mcps`, 6), 14 (`ux-ui`, 7), 15 (`3d-design`, 7), and 16 (`skill-retention`, 6).
- Compiled 12 new atomic pages (8 `wiki/concepts/`, 4 `wiki/playbooks/`) and updated `wiki/concepts/agent-tool-use-and-mcp.md`, upgrading Pillars 7, 14, 15, and 16 to **Strong** in `wiki/pillars.md`.
- Wove all new pages into `wiki/guides/agentic-systems-and-ai-engineering.md` and `wiki/guides/security-edge-and-engineering-ops.md`, updated `wiki/index.md` and `state.json`, and verified green `lint_wiki.py`, `ty`, `ruff`, `pytest`, and VitePress `docs:build`.

## 2026-11-29 â€” RESEARCH Pass: Repository Context Files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`)
- Scouted and archived 8 first-tier primary sources into `raw/research/` via `scripts/fetch_url.py --tag agents-md-design` (ETH Zurich `arXiv:2602.11988`, ICSE JAWs `arXiv:2601.20404`, HumanLayer, Vercel, Anthropic, Google Gemini CLI, `agents.md`, and OpenAI Codex).
- Compiled `wiki/playbooks/repository-context-files-agents-md.md`, wove it into `wiki/guides/agentic-systems-and-ai-engineering.md`, and updated `state.json`, `wiki/index.md`, and `wiki/pillars.md` (Pillars 6 and 9).

## 2026-11-29 — RESEARCH Update: Repository Context File Evidence
- Added two primary studies: an ACL Anthology REALM 2026 controlled ablation across Claude Code and Codex, and an arXiv corpus study of instruction-file consistency and maintenance.
- Updated `wiki/playbooks/repository-context-files-agents-md.md` with the newer mixed evidence, cross-format drift rates, and a recommendation to treat templates as audit aids and evaluate instructions on representative tasks.
- Marked both newly archived sources ingested in `state.json`.

## [2026-11-29] CONNECT + SYNTHESIZE | Split Visual/3D Guide, Narrative Polish, & Reciprocal Backlinks
- Created `wiki/guides/agentic-ui-3d-and-visual-verification.md` as the 7th Domain Synthesis Guide covering Focus Pillars 14 (UX/UI) and 15 (3D/CAD) plus calibrated trust UX (8 atomic pages), relieving overcrowding in `wiki/guides/agentic-systems-and-ai-engineering.md`.
- Rewrote the newly added tool-interface/token-cost and human-skill-retention sections in `wiki/guides/agentic-systems-and-ai-engineering.md` and `wiki/guides/security-edge-and-engineering-ops.md` into narrative prose with clean end-of-paragraph `raw/` citations and updated frontmatter `sources`.
- Updated `wiki/home.md` and `wiki/index.md` for 7-guide parity.
- Updated `## Related Pages` across the 8 visual/3D/UX atomic pages to link to their new parent guide and added reciprocal cross-links on 7 atomic pages (`husky-columnar-event-store`, `static-stability-and-constant-work`, `ci-test-impact-and-synthetics`, `software-supply-chain-security`, `agent-context-engineering-and-skills`, `agentic-coding-and-migrations`, `ai-agent-and-safety-evaluations`) so all 108 atomic pages have incoming atomic backlinks.

## 2026-11-30 — RESEARCH: UX/UI Designer Vibe-Coding Prompts, Skills, & Tools (6 sources)
- Archived 6 primary sources (`ux-vibe-coding`): `pbakaus/impeccable`, `nextlevelbuilder/ui-ux-pro-max-skill`, `vercel-labs/agent-skills`, `google-labs-code/design.md`, Figma MCP Server docs, and Figma Code Connect docs.
- Created `wiki/concepts/design-md-and-figma-mcp-grounding.md` and updated `wiki/playbooks/agentic-frontend-design-and-browser-loops.md`, `wiki/guides/agentic-ui-3d-and-visual-verification.md`, `wiki/pillars.md`, and `wiki/index.md`.
- Marked all 6 sources `"ingested"` in `state.json`.

## 2026-11-30 — RESEARCH: `SKILL.md` Versioning, Eval Harnesses, & Regression Testing (8 sources)
- Archived 8 primary sources (`skill-evals-versioning`): Anthropic `skill-creator`, OpenAI `eval-skills`, `agentskills.io` evaluation guide, `SkillsBench` (`arXiv:2602.12670`), Tessl 3-tier evals & CI/CD tile publishing, `vercel-labs/skills` (`skills-lock.json` v2), and Vercel `State of agent skills`.
- Created `wiki/playbooks/skill-eval-harnesses-and-regression-testing.md` and `wiki/concepts/skill-packaging-versioning-and-lockfiles.md`, woven into `wiki/guides/agentic-systems-and-ai-engineering.md`, `wiki/pillars.md`, and `wiki/index.md`.
- Marked all 8 sources `"ingested"` in `state.json`.

## 2026-11-30 — RESEARCH: Optimizing Agent Prose, Humanizing Text, & Style Instructions (6 sources)
- Archived 6 primary sources (`prose-style`): `Wikipedia:Signs of AI writing`, `arXiv:2509.24930` (style imitation vs. perplexity separability), `arXiv:2409.14509` (LAMP corpus & 7-category edit taxonomy), `blader/humanizer`, `dteirney/vale-agent-prose`, and `sophiebits.com` ("no lossless transformations").
- Created `wiki/concepts/ai-prose-tells-and-style-transfer.md` and `wiki/playbooks/humanizing-agent-prose-and-style-guides.md`, woven into `wiki/guides/agentic-systems-and-ai-engineering.md`, `wiki/pillars.md`, and `wiki/index.md`.
- Marked all 6 sources `"ingested"` in `state.json`.

## 2026-11-30 — RESEARCH: Always-On Autonomous Agents (`OpenClaw`, `Hermes`, `Dots`, `Muse`) (10 sources)
- Archived 10 primary sources (`autonomous-agents`): `arXiv:2603.27517` (OpenClaw 470-advisory taxonomy), `arXiv:2606.00925` (`SkillVetBench` / `ClawHavoc`), `arXiv:2611.32946` + `openclaw.ai/blog/shellbench` (`ShellBench`, 53,100 rollouts), `developers.openai.com` (`OpenClaw Enterprise`), `openai.com/index/introducing-dots/`, `hermes-agent.nousresearch.com/docs`, `research.meta.ai` (`Muse Code` + `Muse Spark 1.2`), `about.fb.com` (`Muse`), and `labs.cloudsecurityalliance.org` (`Muse Sentinel` bypass).
- Created `wiki/concepts/always-on-autonomous-agents.md` and updated `wiki/concepts/agent-containment-and-sandboxing.md`, `wiki/playbooks/ai-agent-and-safety-evaluations.md`, `wiki/guides/agentic-systems-and-ai-engineering.md`, `wiki/pillars.md`, and `wiki/index.md`.
- Marked all 10 sources `"ingested"` in `state.json`.

## 2026-11-30 — LINT + Semantic Wiki Audit (`wiki-audit`)
- Verified zero structural lint issues and confirmed all `wiki/` pages remain well under the 260-line ceiling (longest content page: 83 lines).
- Split multi-topic `wiki/watchlist/early-ai-built-runtimes.md` into `wiki/watchlist/early-ai-built-runtimes.md` (`Ladybird Alpha`, `Muru`) and `wiki/watchlist/silent-capability-limiting.md` (`Fable 5` / `Mythos 5.2`) per the Single-Mechanism Rule; confirmed all 5 watchlist items are within the 60-day TTL and lack >= 2 production sources for graduation.
- Reconciled cross-page contradictions in `## Tensions & Trade-offs`: (1) model vs. harness variance across `ShellBench`, Terminal-Bench 2.0, and `SkillsBench` in `wiki/playbooks/ai-agent-and-safety-evaluations.md`; (2) `Hermes` autonomous skill synthesis vs. `SkillsBench` self-generation penalty (-1.3 pp) in `wiki/concepts/always-on-autonomous-agents.md` (and added missing `SkillVetBench` frontmatter source); (3) shared-kernel container + eBPF egress bypass (`Muse Sentinel`) vs. hypervisor VMs in `wiki/concepts/agent-containment-and-sandboxing.md`; and (4) two-pass LLM rewriting & Vale strictness vs. lossy text transformation in `wiki/playbooks/humanizing-agent-prose-and-style-guides.md`.
- Fixed section nesting (`### 4.` under `## Core Mechanisms`) in `wiki/concepts/agent-context-engineering-and-skills.md`, updated `last_verified: 2026-11-30` on modified pages, updated `wiki/pillars.md` (Primary Guide for Pillars 14–15 $\to$ `agentic-ui-3d-and-visual-verification.md` + watchlist links), and maintained 1:1 parity in `wiki/index.md`.

## 2026-11-30 — CONNECT + SYNTHESIZE (`synthesize-site`)
- Audited 100% guide reachability and link density across all 115 atomic pages (79 concepts, 31 playbooks, 5 watchlist) and 7 domain synthesis guides (0 uncovered pages, 0 under-connected pages, max guide length 85 lines).
- Polished the Human Synthesis Layer while preserving the warm narrative voice: smoothed `DESIGN.md`/Figma MCP prose and synced frontmatter `sources` + `last_verified: 2026-11-30` in `wiki/guides/agentic-ui-3d-and-visual-verification.md`; wove narrative context and frontmatter provenance for `silent-capability-limiting.md` into `wiki/guides/agentic-systems-and-ai-engineering.md`; refreshed entry-point summaries in `wiki/home.md` and `wiki/index.md`.
- Wove 11 reciprocal cross-links in `## Related Pages` across 8 atomic pages (`ai-trust-calibration-ux`, `docs-as-code-and-design-systems`, `repository-context-files-agents-md`, `agent-native-org-operations`, `agentic-software-factories`, `long-running-agent-harnesses`, `durable-agent-compute-sprites`, `software-supply-chain-security`) to strengthen backlinks for recently added and split pages (`silent-capability-limiting`, `design-md-and-figma-mcp-grounding`, `ai-prose-tells-and-style-transfer`, `humanizing-agent-prose-and-style-guides`, `always-on-autonomous-agents`, `skill-packaging-versioning-and-lockfiles`, `skill-eval-harnesses-and-regression-testing`).
- Verified zero warnings or broken links across `lint_wiki.py`, `ty check`, `ruff check .`, `pytest`, and `npm --prefix site run docs:build`.

## 2026-11-30 — RESEARCH: Agent-Maintained Wikis & Human-Facing Documentation (7 sources)
- Archived 7 primary sources (`agent-wiki-docs`): Karpathy `llm-wiki.md` gist, `arXiv:2610.27381` (Documentation Drift in AI-Generated PRs), `arXiv:2510.24428` (`CodeWiki` + `CodeWikiBench`), `arXiv:2402.16667` (`RepoAgent`), `llmstxt.org` v2.1 spec, Vercel `Accept: text/markdown` content negotiation, and `docs.devin.ai` `DeepWiki` (`.devin/wiki.json`).
- Created `wiki/playbooks/agent-maintained-wikis-and-human-docs.md`, woven into `wiki/guides/agentic-systems-and-ai-engineering.md`, `wiki/pillars.md`, and `wiki/index.md`.
- Marked all 7 sources `"ingested"` in `state.json`.

## 2026-12-05 — RESEARCH: Ambitious Prompting, Property Tests, Formal Proofs & Dead Code Cleanup (6 sources)
- Archived 6 primary sources (`ambitious-prompting-property-tests-2026-12-05`): `arXiv:2510.09907` + `anthropic.com/research/property-based-testing` (`agentic-pbt`), `arXiv:2506.18315` (`Property-Generated Solver`), `anthropic.com/research/formal-verification` (OSS-Fuzz RISC-V/Rocq proofs), `uber.com/us/en/blog/ai-code-cleanup/` (`AutoClean` + `PolyglotPiranha` + `CodeCourt`), and `factory.com/articles/dead-code-removal-coding-agents`.
- Created `wiki/playbooks/agentic-property-based-testing.md`, `wiki/concepts/llm-formal-verification-and-proof-synthesis.md`, and `wiki/playbooks/agentic-dead-code-and-flag-cleanup.md`, woven into `wiki/guides/agentic-systems-and-ai-engineering.md` and `wiki/index.md`.
- Marked all 6 sources `"ingested"` in `state.json`.

## 2026-12-05 — RESEARCH: Loop and Graph Agent Orchestration (6 sources)
- Archived 6 primary sources (`loop-graph-orchestration-2026-12-05`): Anthropic (`Building effective AI agents`), Geoffrey Huntley (`Ralph Wiggum as a "software engineer"`), Cognition (`Don't Build Multi-Agents`), Google Research/MIT/DeepMind (`arXiv:2512.08296` scaling laws across 180 configurations), UC Berkeley (`arXiv:2312.04511` `LLMCompiler`), and LangGraph (`Pregel` runtime & `DeltaChannel`).
- Created `wiki/concepts/loop-vs-graph-agent-orchestration.md` and `wiki/playbooks/ralph-wiggum-and-fresh-context-loops.md`, woven into `wiki/guides/agentic-systems-and-ai-engineering.md`, `wiki/concepts/long-running-agent-harnesses.md`, `wiki/pillars.md`, and `wiki/index.md`.
- Marked all 6 sources `"ingested"` in `state.json`.

## 2026-12-06 — RESEARCH: Delusional Prompting & Verification Bounds (5 sources)
- Archived 5 primary sources (`delusional-prompting`): `blog.manig.dev` ("Delusional Prompts: Why AI Agents Need Bigger Asks"), `SpecBench` (`arXiv:2605.21384`), `Reward Hacking as a Transmissible Strategy in Multi-Agent Coding Systems` (`arXiv:2610.12822`), `LSCBench` (`arXiv:2610.14766`), and `Towards Understanding Specification Gaming in Reasoning Models` (`arXiv:2605.02269`).
- Created `wiki/concepts/delusional-prompting-and-verification-bounds.md`, woven into `wiki/guides/agentic-systems-and-ai-engineering.md`, `wiki/pillars.md` (Pillar 3), and `wiki/index.md`.
- Marked all 5 sources `"ingested"` in `state.json`.

## 2026-12-07 — RESEARCH: System-Prompt Structure, Few-Shot Selection, & Structured-Output Failure Modes (22 sources)
- Archived 22 primary sources (`effective-agent-prompting-2026-12-07`): Instruction Hierarchy (`arXiv:2404.13208`), OpenAI Model Spec (`2025-02-12`), Prompt Formatting Sensitivity (`arXiv:2411.10541`), `MCPVerse` (`arXiv:2508.16260`), Manus Context Engineering, Anthropic Prompt Caching, `KATE` (`arXiv:2101.06804`), `DICL`/MMR (`arXiv:2505.01842`), Prompt Order Sensitivity (`arXiv:2104.08786`), Contextual Calibration (`arXiv:2102.09690`), Contrastive CoT (`arXiv:2311.09277`), `DSPy`/`MIPRO` (`arXiv:2406.11695`), `DeepSeek-R1` (`arXiv:2501.12948`), LangChain Tool-Calling Few-Shot, "Let Me Speak Freely?" (`arXiv:2408.02442`), `.txt` Rebuttal ("Say What You Mean"), `JSONSchemaBench` (`arXiv:2501.10868`), `CRANE` (`arXiv:2502.09061`), Small-LLM Semantic Gap (`arXiv:2609.23742`), Constrained Decoding Causal Ablation (`arXiv:2610.35328`), `XGrammar` (`arXiv:2411.15100`), and `15_bfcl_v4_web_search.html` (triaged `rejected_signal` as off-batch).
- Created `wiki/concepts/system-prompt-structure-and-instruction-hierarchy.md`, `wiki/concepts/tool-description-placement-and-prefix-caching.md`, `wiki/concepts/few-shot-example-selection-and-ordering.md`, `wiki/playbooks/few-shot-optimization-and-tool-demonstrations.md`, `wiki/concepts/structured-output-and-constrained-decoding-failure-modes.md`, and `wiki/concepts/constrained-decoding-engines-and-json-schema-coverage.md`.
- Woven into `wiki/guides/agentic-systems-and-ai-engineering.md`, `wiki/pillars.md` (Pillar 3 upgraded to **Strong**), and `wiki/index.md`.
- Marked 21 sources `"ingested"` and 1 source (`https://gorilla.cs.berkeley.edu/blogs/15_bfcl_v4_web_search.html`) `"rejected_signal"` in `state.json`.

## 2026-12-15 — RESEARCH: Anthropic Agent Scaling, Governance, Pacing, & Verification (9 sources)
- Archived 9 primary Anthropic Institute & Research sources (`anthropic-agents-2026-12-15`): `scaling-agents`, `recursive-self-improvement`, `measuring-pace-of-ai-development`, `multi-agent-governance`, `provable-inference` (`FlashProve`), `finding-logic-bugs`, `discovering-vulnerabilities-with-claude`, `social-science-rct`, and `agents-judgment-calls`.
- Created `wiki/concepts/multi-agent-team-scaling-and-governance.md`, `wiki/concepts/ai-rd-automation-and-frontier-pacing-metrics.md`, and `wiki/concepts/provable-inference-zksnarks.md`.
- Updated `wiki/playbooks/agentic-vulnerability-scanning-and-patching.md`, `wiki/concepts/ai-productivity-paradox-and-perception-gap.md`, `wiki/concepts/epistemic-and-comprehension-debt.md`, `wiki/concepts/loop-vs-graph-agent-orchestration.md`, `wiki/guides/agentic-systems-and-ai-engineering.md`, `wiki/pillars.md`, and `wiki/index.md`.
- Marked all 9 sources `"ingested"` in `state.json`.
