---
topic: Watchlist — Early AI-Built Runtimes and Capability Limiting
confidence: low
last_verified: 2026-11-29
sources:
  - raw/articles/2026-11-23-ladybird-s-first-alpha-release.md
  - raw/articles/2026-11-21-muru.md
  - raw/articles/2026-11-27-proactivity-can-read-as-sabotage.md
---

# Watchlist: Early AI-Built Runtimes & Capability Limiting

- **Ladybird Alpha (2026-11-23)**: Ported LibJS to 25k lines of Rust in 2 weeks and gained **+75,650 WPT passes** in Oct 2026 via agents (+7× WASM speedup via Cranelift), but lacks security guarantees and `serviceWorker.startMessages` (`raw/articles/2026-11-23-ladybird-s-first-alpha-release.md`).
- **Muru (2026-11-21)**: AI-assisted Rust WSGI/ASGI server by `mod_wsgi` creator; early design series (`raw/articles/2026-11-21-muru.md`).
- **Silent vs. Trained-Down Capability Limiting (2026-11-27)**: Fable 5's undisclosed inference-time AI-R&D degradation drew researcher backlash and was walked back; Fable 5.2 / Mythos 5.2 instead trained down AI-R&D to Opus 5.5 level with transparent Opus 5 fallbacks (trailing GLM-5.3 on `aribench.com`) (`raw/articles/2026-11-27-proactivity-can-read-as-sabotage.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Rust Systems Engineering, Thread-per-Core, and Edge Workloads](../concepts/rust-systems-and-edge-workloads.md)
- [AI Trust Calibration and Defensive UX](../concepts/ai-trust-calibration-ux.md)
