---
topic: Tool Description Placement and Prefix Caching
confidence: high
last_verified: 2026-12-07
sources:
  - raw/research/2025-06-30-mcpverse-an-expansive-real-world-benchmark-for-agentic-tool-use.md
  - raw/research/2025-07-18-context-engineering-for-ai-agents-lessons-from-building-manus.md
  - raw/research/2026-09-15-prompt-caching.md
---

# Tool Description Placement and Prefix Caching

Where tool schemas live—in the native `tools` API parameter versus injected into the `system` prompt—directly governs both function-calling accuracy and KV-cache economics. Because agent loops have heavily skewed prefill-to-decode ratios (around **100:1** in Manus), preserving a deterministic `tools -> system -> messages` prefix is the single highest-leverage optimization for latency and token cost (`raw/research/2025-07-18-context-engineering-for-ai-agents-lessons-from-building-manus.md`, `raw/research/2026-09-15-prompt-caching.md`).

## Core Mechanisms

### 1. Native `tools` Parameter vs. System-Prompt Injection
- **API Tool Caps vs. Prompt-Based Function Calling**: Native `tools` parameters impose hard count caps—**128 tools** on `GPT-4o-20241120` and `Kimi-K2-0711`, and **512 tools** on `Gemini-2.5-Pro`—which large MCP pools exceed (MCPVerse Standard mode: **218 tools / 32 MCPs / ~44K tokens**; Max-Scale mode: **552 tools / 65 MCPs / ~140K–147K tokens**) (`raw/research/2025-06-30-mcpverse-an-expansive-real-world-benchmark-for-agentic-tool-use.md`).
- **Template Mismatch & Context Collapse**: Moving tool schemas into a custom system prompt bypasses tool-count caps but conflicts with models' pre-trained native tool-calling templates. In constrained Oracle mode (only required MCPs), non-Claude models matched native calling closely, but in Standard mode their accuracy collapsed as context length weakened instruction following; models tightly trained on native tool tokens hallucinated tool responses when forced into prompt-based calling (`raw/research/2025-06-30-mcpverse-an-expansive-real-world-benchmark-for-agentic-tool-use.md`).

### 2. KV-Cache Prefix Order & Invalidations
- **Strict Prefix Hierarchy**: Claude prompt caching hashes prefixes in **`tools` $\to$ `system` $\to$ `messages`** order (`raw/research/2026-09-15-prompt-caching.md`). Modifying any block invalidates that level and all downstream levels:
  - Changing **tool definitions** invalidates `tools`, `system`, and `messages`.
  - Toggling **web search**, **citations**, or `speed: "fast"` invalidates `system` and `messages`.
  - Changing **`tool_choice`** or adding **images** invalidates `messages` only (`raw/research/2026-09-15-prompt-caching.md`).
- **Breakpoints, Lookback, and TTL**: Claude supports **4 explicit `cache_control` breakpoints** (or top-level automatic caching on the last cacheable block) with a **20-block lookback window** (consecutive `tool_use` or `tool_result` blocks each count as 1 position). Cache entries last **5 minutes** (1.25× input price to write) or **1 hour** (2× to write), measured from request *start*, and require exact prefix matches above model-specific minimums (**512 to 4,096 tokens**) (`raw/research/2026-09-15-prompt-caching.md`).
- **Prefix Hygiene & Deterministic Serialization**: Never place per-request timestamps at the start of `system` or set a breakpoint on a varying suffix block (`raw/research/2025-07-18-context-engineering-for-ai-agents-lessons-from-building-manus.md`, `raw/research/2026-09-15-prompt-caching.md`). Keep `messages` append-only and enforce deterministic JSON key ordering—languages such as Swift and Go randomize map keys during JSON serialization, silently breaking cache hashes (`raw/research/2025-07-18-context-engineering-for-ai-agents-lessons-from-building-manus.md`, `raw/research/2026-09-15-prompt-caching.md`).

### 3. "Mask, Don't Remove" & Mid-Conversation Tool Additions
- **Why Dynamic Tool Removal Fails**: Adding or removing tools mid-loop invalidates the entire `tools` KV-cache prefix and confuses models when earlier `messages` still reference removed tools, causing schema violations or hallucinations (`raw/research/2025-07-18-context-engineering-for-ai-agents-lessons-from-building-manus.md`).
- **Logit-Masking State Machine (Manus)**: Keep `tools` static and mask token logits at decoding time via response prefill—e.g., Hermes `Auto` (`<|im_start|>assistant`), `Required` (`...<tool_call>`), and `Specified` (`...<tool_call>{"name": "browser_`). Naming tools with consistent prefixes (`browser_`, `shell_`) lets the state machine restrict entire tool groups without stateful logit processors (`raw/research/2025-07-18-context-engineering-for-ai-agents-lessons-from-building-manus.md`).
- **Mid-Conversation `tool_addition` (Claude)**: When tools must be added mid-session, the `inline-tools-2026-09-15` beta header accepts `tool_addition` blocks inside a mid-conversation `system` message while leaving the top-level `tools` array unchanged, preserving the cached prefix (`raw/research/2026-09-15-prompt-caching.md`).

## Quantitative Benchmarks
- **MCPVerse (250 real-world tasks, 552 tools)**:
  - **Prompt-based vs. Native (Oracle $\to$ Standard)**: `Claude-4-Sonnet` dropped from **57.81** (native) to **18.33** (prompt) in Oracle mode and **61.01** to **16.65** in Standard mode (**>70%** hallucinated tool responses). `GPT-4o-20241120` dropped **24.49 pts** (**51.32** native Oracle $\to$ **26.83** prompt Standard), and `Kimi-K2-0711` dropped **39.50 pts** (**55.84** $\to$ **16.34**) (`raw/research/2025-06-30-mcpverse-an-expansive-real-world-benchmark-for-agentic-tool-use.md`).
  - **Expanded Action Space with Native `tools`**: Moving from Oracle to Standard mode (218 tools), `Claude-4-Sonnet` *improved* **57.77 $\to$ 61.01** (**+5.61%** relative, **+9.38%** on L3 tasks) by pivoting to alternative tools after errors; `Gemini-2.5-Pro` (**48.25 $\to$ 47.33**) and `DeepSeek-R1-0528` (**50.77 $\to$ 50.28**) stayed stable (`raw/research/2025-06-30-mcpverse-an-expansive-real-world-benchmark-for-agentic-tool-use.md`).
- **KV-Cache Economics**: Cache hits cost **0.1×** base input price on Claude Sonnet 4/4.5 (**$0.30 vs. $3.00 / MTok**) and **0.025×–0.05×** on Claude 5.x models (`raw/research/2025-07-18-context-engineering-for-ai-agents-lessons-from-building-manus.md`, `raw/research/2026-09-15-prompt-caching.md`).

## Tensions & Trade-offs
- **Static `tools` Prefix vs. Context Bloat (2025-06-30, 2025-07-18)**: Keeping all tools in `tools` preserves KV-cache hits and enables alternative-tool discovery, but consumes tens of thousands of prefill tokens and hits 128/512 API tool caps unless paired with deferred loading or logit masking (`raw/research/2025-06-30-mcpverse-an-expansive-real-world-benchmark-for-agentic-tool-use.md`, `raw/research/2025-07-18-context-engineering-for-ai-agents-lessons-from-building-manus.md`).
- **Automatic Caching vs. Varying Suffixes (2026-09-15)**: Automatic caching puts the breakpoint on the last cacheable block, causing a 100% cache miss if a varying suffix (e.g., per-request timestamp) sits at the end; explicit breakpoints on the last static block are required (`raw/research/2026-09-15-prompt-caching.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [System Prompt Structure and Instruction Hierarchy](../concepts/system-prompt-structure-and-instruction-hierarchy.md)
- [Agent Tool Use, MCP Design, and Code Mode](../concepts/agent-tool-use-and-mcp.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
