---
topic: Agent Tool Use, MCP Design, and Code Mode
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2025-06-12-what-are-mcp-servers.md
  - raw/articles/2025-06-26-desktop-extensions-one-click-mcp-server-installation-for-claude-desktop.md
  - raw/articles/2025-08-25-build-better-agents-with-morphllm.md
  - raw/articles/2025-09-11-writing-effective-tools-for-agents-with-agents.md
  - raw/articles/2025-11-04-code-execution-with-mcp-building-more-efficient-agents.md
  - raw/articles/2025-11-06-you-should-write-an-agent.md
  - raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md
  - raw/articles/2026-03-04-designing-mcp-tools-for-agents-lessons-from-building-datadogs-mcp-server.md
  - raw/articles/2026-09-03-your-agent-speaks-mcp-give-it-a-computer.md
  - raw/articles/2026-10-23-feng-shui-for-robots-the-fly-mcp-server.md
  - raw/articles/2026-11-13-kitesurf-is-now-open-source.md
  - raw/articles/2026-11-25-introducing-search-for-agents.md
  - raw/research/2025-11-02-what-if-you-don-t-need-mcp-at-all.md
  - raw/research/2025-08-18-your-mcp-doesnt-need-30-tools-it-needs-code.md
  - raw/research/2026-03-11-mcp-is-up-to-32-more-expensive-than-cli-heres-why-we-still-use-it.md
  - raw/research/2026-03-16-mcp-is-a-primitive-not-a-strategy-cli-vs-mcp-benchmark.md
  - raw/research/2026-02-12-playwright-cli-the-token-efficient-alternative-to-playwright-mcp-for-ai-coding-a.md
---

# Agent Tool Use, MCP Design, and Code Mode

Stuffing dozens of 1:1 REST-wrapped MCP tools into context consumes **55K–134K tokens** upfront and forces large intermediate payloads through the model twice (`raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`, `raw/articles/2025-11-04-code-execution-with-mcp-building-more-efficient-agents.md`). Choosing the right tool interface—raw MCP, CLI + `SKILL.md`, stateful `eval()` MCP, or Code Mode—depends on task cardinality, execution environment, and multi-tenant auth requirements.

## Core Mechanisms

### 1. On-Demand Discovery & Programmatic Code Mode
- **Tool Search Tool**: Mark non-core tools `defer_loading: true`; load only a ~500-token search tool + 3–5 core tools upfront, preserving prompt cache prefixes (`raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`).
- **Code Execution / Programmatic Tool Calling (PTC)**: Expose MCP tools as filesystem code APIs (`./servers/...`) or allow `code_execution` callers so agents filter/join large datasets (e.g., 10,000-row sheets) in a sandbox without round-tripping raw rows through LLM context, with client-side PII tokenization (`raw/articles/2025-11-04-code-execution-with-mcp-building-more-efficient-agents.md`, `raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`).
- **Stateful Single-Tool `eval()` MCPs & Script-Dump Replay**: Instead of wrapping 30–36 SDK methods as individual tools, expose **one** MCP tool (`pexpect_tool`, `playwrightess-mcp`) backed by a persistent Python/JS `eval()` interpreter with the library pre-imported (`dir()`, `repr()` introspection). After interactive debugging, dump the session commands into a standalone script for `<5 s` MCP-free replay (`raw/research/2025-08-18-your-mcp-doesnt-need-30-tools-it-needs-code.md`).

### 2. CLI + Skills vs. Raw MCP vs. Disk-First Browser Tools
- **CLI + Skills (`~800 tokens`)**: For single-step lookups in shell-capable environments, native CLIs (`gh`, `stripe`) eliminate upfront schema bloat; adding an ~800-token `SKILL.md` of flags and formatting tips cuts CLI tool calls and latency by **1/3** (`raw/research/2026-03-11-mcp-is-up-to-32-more-expensive-than-cli-heres-why-we-still-use-it.md`).
- **Disk-First Browser CLIs vs. Inline-Tree MCPs**: `@playwright/cli` writes compact YAML element trees and PNGs to `.playwright-cli/` on disk and returns one-line file paths rather than streaming full accessibility trees inline (`raw/research/2026-02-12-playwright-cli-the-token-efficient-alternative-to-playwright-mcp-for-ai-coding-a.md`). Minimal 4-script Puppeteer CDP CLIs (`start.js`, `nav.js`, `eval.js`, `screenshot.js`, `pick.js`) documented in a **225-token** `README.md` replace **13.7K–18.0K-token** browser MCPs with zero idle context cost (`raw/research/2025-11-02-what-if-you-don-t-need-mcp-at-all.md`).

### 3. MCP Server Ergonomics & Web Discovery
- **Consolidate & shape responses**: Merge multi-step calls (`schedule_event` instead of `list_users`+`create_event`); return semantic names instead of UUIDs; offer `concise` vs. `detailed` formats; use CSV/TSV for tabular data and YAML for nested data; paginate by **token budget** rather than row count; return actionable error hints (`raw/articles/2025-09-11-writing-effective-tools-for-agents-with-agents.md`, `raw/articles/2026-03-04-designing-mcp-tools-for-agents-lessons-from-building-datadogs-mcp-server.md`).
- **SQL over raw fetch**: Exposing a SQL query tool lets agents `SELECT`/`COUNT`/`LIMIT` in-engine rather than brute-force fetching raw logs (`raw/articles/2026-03-04-designing-mcp-tools-for-agents-lessons-from-building-datadogs-mcp-server.md`).
- **Packaging (`.mcpb`)**: Bundles local MCP servers + deps + `manifest.json` with OS keychain secret storage and MDM/GPO enterprise controls (`raw/articles/2025-06-26-desktop-extensions-one-click-mcp-server-installation-for-claude-desktop.md`).
- **Agent-native web & browser interfaces**: Cloudflare **Search for Agents** exposes `/.well-known/search` returning ranked Markdown chunks (`raw/articles/2026-11-25-introducing-search-for-agents.md`); **Kitesurf** compiles Rust browser engines to Wasm + Dynamic Workers exposing CDP/WebMCP without Chromium containers (`raw/articles/2026-11-13-kitesurf-is-now-open-source.md`).

### 4. Multi-Tenant Identity, Gateways, and Secret Isolation
- **Local Stdio & CLI Auth Risk**: Stdio MCPs store plaintext tokens in `claude_desktop_config.json`, while CLIs inherit ambient local credentials (`gh auth login`), breaking **Agent**, **User** (OAuth 2.1 + PKCE), and **Tenant** isolation in B2B products—exemplified by 10,000+ exposed OpenClaw instances and 12% malicious community skills (`raw/articles/2025-06-12-what-are-mcp-servers.md`, `raw/research/2026-03-11-mcp-is-up-to-32-more-expensive-than-cli-heres-why-we-still-use-it.md`).
- **MCP Gateway Triad**: Remote isolated VMs (`mcp.fly.io`, 5-Sprite cap) or an MCP Gateway restore CLI-like efficiency with governance via: (1) **schema filtering** (injecting 2–3 tools instead of 43, cutting **44K $\to$ ~3K tokens**), (2) **connection pooling**, and (3) **centralized OAuth/audit** (`raw/articles/2026-10-23-feng-shui-for-robots-the-fly-mcp-server.md`, `raw/research/2026-03-11-mcp-is-up-to-32-more-expensive-than-cli-heres-why-we-still-use-it.md`).
- **Segregated Context Arrays & Fast Apply**: ~30-line custom loops segregate sub-agent toolsets (`raw/articles/2025-11-06-you-should-write-an-agent.md`); `Morph Fast Apply` reports **98% edit accuracy in ~6 s/file** vs. **86% in ~35 s** for search-and-replace (`raw/articles/2025-08-25-build-better-agents-with-morphllm.md`).

## Quantitative Benchmarks
- **Tool Search Tool & Code Mode (Anthropic)**: Tool Search cut initial context **77K $\to$ 8.7K tokens (-85%)** and raised Opus 4.5 accuracy **79.5% $\to$ 88.1%**; PTC cut Google Drive $\to$ Salesforce tokens **150K $\to$ 2K (-98.7%)** and Tool Use Examples raised parameter accuracy **72% $\to$ 90%** (`raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`, `raw/articles/2025-11-04-code-execution-with-mcp-building-more-efficient-agents.md`).
- **CLI vs. Raw MCP on Simple Reads (Scalekit, 75 runs on Sonnet 4)**: `gh` CLI was **10–32× cheaper** (**1,365 vs. 44,026 tokens** on repo language lookup; **$3.20 vs. $55.20** per 10k ops) and **100% reliable** (25/25) vs. **72%** (18/25) for unpooled remote MCP (`ConnectTimeout`), which an MCP Gateway reduces to **~1%** (`raw/research/2026-03-11-mcp-is-up-to-32-more-expensive-than-cli-heres-why-we-still-use-it.md`).
- **CLI vs. Raw MCP vs. Code Mode on Multi-Step Workflows (Port of Context, 12 Stripe tasks on Sonnet 4.6)**: All passed 12/12; aggregate cost was **$0.98 (Code Mode, 295K tokens)** vs. **$1.60 (Raw MCP, 507K)** vs. **$2.22 (CLI, 712K)**. On `create_invoice`, Code Mode needed **4 turns / $0.13 / 38.8K tokens** vs. Raw MCP **12 turns / $0.53 / 168.5K** vs. CLI **19 turns / $1.52 / 497.6K** (**12.8×** fewer tokens than CLI) (`raw/research/2026-03-16-mcp-is-a-primitive-not-a-strategy-cli-vs-mcp-benchmark.md`).
- **Browser Automation Token Overhead**: `@playwright/cli` used **~27K tokens** vs. `@playwright/mcp` **~114K tokens** (**~4× reduction**) (`raw/research/2026-02-12-playwright-cli-the-token-efficient-alternative-to-playwright-mcp-for-ai-coding-a.md`); Zechner's CDP CLI README is **225 tokens** vs. **13.7K** (Playwright MCP, 21 tools) and **18.0K** (Chrome DevTools MCP, 26 tools) (`raw/research/2025-11-02-what-if-you-don-t-need-mcp-at-all.md`).
- **Stateful `eval()` Replay & Wire Formats**: `pexpect-mcp` collapsed 36 APIs to 1 tool and dumped a 45 s / 7-call LLDB session to a **<5 s / 1-call** standalone script (`raw/research/2025-08-18-your-mcp-doesnt-need-30-tools-it-needs-code.md`); Datadog CSV cut tokens **~50%** vs. JSON and SQL cut eval cost **~40%** (`raw/articles/2026-03-04-designing-mcp-tools-for-agents-lessons-from-building-datadogs-mcp-server.md`).

## Tensions & Trade-offs
- **CLI vs. Code Mode vs. Raw MCP (2026-03-16)**: CLI wins on single-step lookups (**6.4×–32.3×** fewer tokens than un-filtered MCP), but loses badly on multi-step stateful workflows (**2.4×–12.8×** more tokens than Code Mode MCP) due to natural-language output parsing across many LLM turns (`raw/research/2026-03-16-mcp-is-a-primitive-not-a-strategy-cli-vs-mcp-benchmark.md`).
- **CLI Simplicity vs. Multi-Tenant Governance (2026-03-11)**: CLI ambient auth is optimal for local single-dev agents, whereas B2B multi-tenant products require an MCP Gateway for OAuth 2.1 scoping and auditability (`raw/research/2026-03-11-mcp-is-up-to-32-more-expensive-than-cli-heres-why-we-still-use-it.md`).
- **Stateful `eval()` MCP Caveats (2025-08-18)**: Exposing `eval()` removes per-tool guardrails, and early `playwrightess-mcp` JS generation did not yet beat Playwright MCP due to verbose script output (`raw/research/2025-08-18-your-mcp-doesnt-need-30-tools-it-needs-code.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Token Reduction vs. Billed Cost in Coding Agents](../concepts/token-reduction-vs-billed-cost.md)
- [Agentic Frontend Design and Browser Verification Loops](../playbooks/agentic-frontend-design-and-browser-loops.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](../concepts/agent-containment-and-sandboxing.md)
- [Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks](../playbooks/datasette-and-streaming-analytics-tools.md)
