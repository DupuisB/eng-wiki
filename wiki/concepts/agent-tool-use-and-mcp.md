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
---

# Agent Tool Use, MCP Design, and Code Mode

Stuffing dozens of 1:1 REST-wrapped MCP tools into context consumes **55K–134K tokens** upfront and forces large intermediate payloads through the model twice (`raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`, `raw/articles/2025-11-04-code-execution-with-mcp-building-more-efficient-agents.md`).

## Core Mechanisms

### 1. On-Demand Discovery & Programmatic Code Mode
- **Tool Search Tool**: Mark non-core tools `defer_loading: true`; load only a ~500-token search tool + 3–5 core tools upfront, preserving prompt cache prefixes (`raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`).
- **Code Execution / Programmatic Tool Calling (PTC)**: Expose MCP tools as filesystem code APIs (`./servers/...`) or allow `code_execution` callers so agents filter/join large datasets (e.g., 10,000-row sheets) in a sandbox without round-tripping raw rows through LLM context, with client-side PII tokenization (`raw/articles/2025-11-04-code-execution-with-mcp-building-more-efficient-agents.md`, `raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`).
- **Tool Use Examples**: Embed 1–5 concrete call examples in tool schemas to teach ID formats and optional-field correlations that JSON Schema cannot express (`raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`).

### 2. MCP Server & Web Discovery Ergonomics
- **Consolidate & shape responses**: Merge multi-step calls (`schedule_event` instead of `list_users`+`create_event`); return semantic names instead of UUIDs; offer `concise` vs. `detailed` formats; use CSV/TSV for tabular data and YAML for nested data; paginate by **token budget** rather than row count; return actionable error hints (`"unknown field 'stauts' – did you mean 'status'?"`) (`raw/articles/2025-09-11-writing-effective-tools-for-agents-with-agents.md`, `raw/articles/2026-03-04-designing-mcp-tools-for-agents-lessons-from-building-datadogs-mcp-server.md`).
- **SQL over raw fetch**: Exposing a SQL query tool lets agents `SELECT`/`COUNT`/`LIMIT` in-engine rather than brute-force fetching raw logs (`raw/articles/2026-03-04-designing-mcp-tools-for-agents-lessons-from-building-datadogs-mcp-server.md`).
- **Packaging (`.mcpb`)**: Bundles local MCP servers + deps + `manifest.json` with OS keychain secret storage and MDM/GPO enterprise controls (`raw/articles/2025-06-26-desktop-extensions-one-click-mcp-server-installation-for-claude-desktop.md`).
- **Agent-native web & browser interfaces**: Cloudflare **Search for Agents** exposes `/.well-known/search` (via `GET` or HTTP `QUERY` RFC 10008) returning ranked Markdown chunks rather than pre-generated answers (`raw/articles/2026-11-25-introducing-search-for-agents.md`); **Kitesurf** compiles Rust browser engines (Blitz/Stylo/Linebender) to Wasm + Dynamic Workers exposing CDP/WebMCP without Chromium containers (`raw/articles/2026-11-13-kitesurf-is-now-open-source.md`).

### 3. Secret Isolation, Context Segregation, and Fast Apply
- **Local Stdio Secret Exposure**: Stdio MCPs store plaintext tokens in `claude_desktop_config.json` / `settings.json`, exposing them to any other local MCP server; prefer remote isolated VMs behind OAuth (`mcp.fly.io`, 5-Sprite cap, `read-only`/`destructive` annotations, MCP resource refs instead of raw file dumps) (`raw/articles/2025-06-12-what-are-mcp-servers.md`, `raw/articles/2026-09-03-your-agent-speaks-mcp-give-it-a-computer.md`, `raw/articles/2026-10-23-feng-shui-for-robots-the-fly-mcp-server.md`).
- **Segregated Context Arrays vs. MCP Bloat**: Custom ~30-line agent loops can segregate sub-agent toolsets and token budgets directly (`raw/articles/2025-11-06-you-should-write-an-agent.md`).
- **Semantic Edit Merging (`Morph Fast Apply`)**: Vendor-reported **98% accuracy in ~6 s/file** (>4,500 tok/s) vs. **86% in ~35 s** for search-and-replace (`raw/articles/2025-08-25-build-better-agents-with-morphllm.md`).

## Quantitative Benchmarks
- **Tool Search Tool**: Cut initial context **77K $\rightarrow$ 8.7K tokens (-85%)** and raised MCP eval accuracy on Opus 4 (**49% $\rightarrow$ 74%**) and Opus 4.5 (**79.5% $\rightarrow$ 88.1%**) (`raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`).
- **Code Mode / PTC**: Cut Google Drive $\rightarrow$ Salesforce tokens **150K $\rightarrow$ 2K (-98.7%)** (`raw/articles/2025-11-04-code-execution-with-mcp-building-more-efficient-agents.md`); cut research tokens **37%** and eliminated **19+ inference passes** (`raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`).
- **Tool Use Examples**: Raised complex parameter accuracy **72% $\rightarrow$ 90%** (`raw/articles/2025-11-24-introducing-advanced-tool-use-on-the-claude-developer-platform.md`).
- **Datadog MCP wire formats**: CSV cut tokens **~50%** vs. JSON, YAML **~20%**; field trimming yielded **~5×** more records/budget; SQL tool cut eval cost **~40%** (`raw/articles/2026-03-04-designing-mcp-tools-for-agents-lessons-from-building-datadogs-mcp-server.md`).

## Tensions & Trade-offs
- **Code Mode sandboxing vs. direct tool calls (2025-11-04, 2025-11-24)**: PTC requires OS sandboxes and hurts single-lookup latency; reserve for $\ge 3$ dependent calls or large data aggregation (`raw/articles/2025-11-04-code-execution-with-mcp-building-more-efficient-agents.md`).
- **One-click `.mcpb` vs. enterprise risk (2025-06-26)**: Easy local server installation widens local execution attack surfaces, requiring keychain isolation and MDM blocklists (`raw/articles/2025-06-26-desktop-extensions-one-click-mcp-server-installation-for-claude-desktop.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [Long-Running Agent Harnesses and Multi-Agent Coordination](../concepts/long-running-agent-harnesses.md)
- [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](../concepts/agent-containment-and-sandboxing.md)
- [Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks](../playbooks/datasette-and-streaming-analytics-tools.md)
