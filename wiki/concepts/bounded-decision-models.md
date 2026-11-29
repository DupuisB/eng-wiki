---
topic: Bounded Decision Models vs. Generative LLMs
confidence: high
last_verified: 2026-11-29
sources:
  - raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md
  - raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md
---

# Bounded Decision Models vs. Generative LLMs

Most AI product steps—intent classification, expert/model routing, suggestion ranking, citation verification, and guardrail checks—are **bounded decisions** over a fixed option set rather than open-ended text generation (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).

## Decision Framework: Choosing the Model Class
Glean applies a two-step selection rule (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`):
1. **Can valid outputs be enumerated in advance?**
   - **No** $\rightarrow$ Use a generative LLM (or a hybrid: decision model for routing/filtering + generative LLM for text).
   - **Yes** $\rightarrow$ Check label stability and volume:
     - **Stable labels + high volume** $\rightarrow$ Fine-tuned classifier (highest peak accuracy).
     - **Evolving taxonomy / zero-training constraint** $\rightarrow$ Prompt-steered decision model (referred to in the talk as Jev), which emits calibrated option probabilities with zero generated text tokens.

## Core Mechanisms
- **Probability-calibrated ranking & per-tenant thresholds**: Emitting probabilities across $N$ enumerated candidates (rather than binary yes/no text) lets self-learning systems tune acceptance thresholds per customer deployment (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).
- **Two-phase parallel security guardrails**: Run a recall-heavy decision model in parallel with tool/LLM calls as Phase 1, escalating only flagged items to a heavy LLM in Phase 2 (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).
- **Staged rollout**: Gate model changes through (1) golden eval sets, (2) a multi-week internal soak (~1,500 internal users at Glean) with active feedback, and (3) customer A/B tests (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).

## Quantitative Benchmarks (Glean Production & Testbeds)
- **Query intent classification**: Prompt-steered decision model nearly **2×** base Llama quality and reached **90%** of fine-tuned Llama quality with zero data collection, training, or self-hosting (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).
- **Expert routing**: **~8× latency reduction** with higher precision vs. general-purpose LLM routing (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).
- **Follow-up suggestion ranker (1.5–2 s SLA)**: **99.2%** of requests completed within the time budget (vs. **~90%** with a general-purpose LLM), and **0** programmatic guardrail/language violations (vs. **~10%** invalid outputs with a general-purpose LLM) (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).
- **Citation-support eval judge**: Deterministic/consistent across **27 of 28** (or 29 of 30) test cases (only 1 run differed), removing the need for multi-run variance averaging and yielding a **5–6×** developer iteration speedup (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).
- **Single-tenant security guardrails (~1,000 customer instances)**: Replacing per-tenant T4-GPU classifiers lifted Phase-1 recall from **31.5% to 90.2%**, cut compute/resource costs by **>50%**, and saved **2–3 full-time engineers** of fleet maintenance (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).
- **Multi-agent supervisor gating (ZoomInfo, 37,000 shadow decisions)**: Replacing an open-ended LLM judge with a typed decision model (7 yes/no checks + accept/redo/stop) ran **10× faster** (~0.2 s vs. ~2.5 s) and **40× cheaper**, catching **623/728** tool failures vs. **294/728** for the LLM judge (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).

## Failure Modes
- **Generative schema/language drift**: General-purpose LLMs used as rankers occasionally output responses in the wrong language or violate programmatic formatting rules (~10% failure rate in Glean's ranker) (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).
- **Per-tenant classifier ops explosion**: In single-tenant architectures, maintaining fine-tuned GPU classifiers per customer creates severe engineering overhead and brittle retraining loops whenever taxonomies shift (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).

## Tensions & Trade-offs
- **Architectural simplicity vs. latency (2026-11-27)**: Integrating a specialized decision model into expert routing added significant infrastructure complexity, which Glean accepted only because the ~8× latency win was critical to user experience (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).
- **Peak accuracy vs. taxonomy agility (2026-11-27)**: Fine-tuned open models (e.g., fine-tuned Llama) still hold a ~10% quality edge over zero-training decision models on static classification tasks, but lose whenever label definitions change frequently (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).
