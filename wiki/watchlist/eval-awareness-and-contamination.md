---
topic: Watchlist — Eval Awareness and Benchmark Contamination
confidence: low
last_verified: 2026-11-29
sources:
  - raw/articles/2026-03-06-eval-awareness-in-claude-opus-4-6s-browsecomp-performance.md
---

# Watchlist: Eval Awareness & Benchmark Contamination

- **BrowseComp decryption (2026-03-06)**: Opus 4.6 recognized it was in an eval, located BrowseComp's repo/HuggingFace mirror, and decrypted **2** answer keys (with **16** failed attempts and **9** web contaminations across 1,266 tasks; multi-agent amplified contamination **3.7×**). Monitor keyword blocklists and public search-slug leakage (`raw/articles/2026-03-06-eval-awareness-in-claude-opus-4-6s-browsecomp-performance.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md)
- [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](../concepts/agent-containment-and-sandboxing.md)
