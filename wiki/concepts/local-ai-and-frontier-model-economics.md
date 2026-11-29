---
topic: Local AI Inference, Model Economics, and Architectures
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-06-28-my-notes-from-spark-ai-summit-2020-application-agnostic-talks.md
  - raw/articles/2020-08-16-nlp-for-supervised-learning-a-brief-survey.md
  - raw/articles/2024-05-12-what-we-ve-learned-from-a-year-of-building-with-llms.md
  - raw/articles/2025-06-18-confidential-inference-via-trusted-virtual-machines.md
  - raw/articles/2026-03-16-run-a-local-llm-on-a-cpu-with-bitnet-and-a-sprite.md
  - raw/articles/2026-11-17-gpt6-2-astra-and-gpt6-2-sol.md
  - raw/articles/2026-11-18-llm-gemini-0-38.md
  - raw/articles/2026-11-20-llm-gemini-0-38-1.md
  - raw/articles/2026-11-23-glm-5-4-toward-generalized-coding-with-our-first-loop-transformer.md
  - raw/articles/2026-11-24-gpt-6-2-astra-solves-a-historical-mystery.md
  - raw/articles/2026-11-24-three-llm-inflection-points-in-twelve-months.md
  - raw/articles/2026-11-25-quoting-scott-aaronson.md
  - raw/articles/2026-11-28-code-driven-ai-illustrations-are-more-useful-than-images-from-dedicated-image-mo.md
  - raw/talks/2026-11-21-what-runs-where-local-ai-in-production-ahmad-osman-osmantic.md
---

# Local AI Inference, Model Economics, and Architectures

## Core Mechanisms & Inflections

### 1. Local Inference & Hardware Matching (Osmantic)
- **Prefill vs. decode**: Prefill is **compute-bound**; decode is **memory-bandwidth-bound**. Discrete CUDA GPUs (RTX Pro 6000) scale to **50 concurrent requests (~1,300 tok/s)**, whereas Apple Silicon degrades to sequential execution due to kernel/software gaps despite ~1.2 TB/s bandwidth (`raw/talks/2026-11-21-what-runs-where-local-ai-in-production-ahmad-osman-osmantic.md`).
- **Dynamic quantization & KV compression**: Keep hot layers at 16/8-bit and compress 0.01%-used layers to 1-bit via QAT; **DeepSeek V4.1 Flash** shrank KV cache **437×** (13 GB/400k tok $\rightarrow$ 29 MB/1k tok). **Flash Data** scheduling preserves turn boundaries for **1.5×–3.14×** tok/min (`raw/talks/2026-11-21-what-runs-where-local-ai-in-production-ahmad-osman-osmantic.md`).
- **Distillation & continual learning**: Airbnb's **2B** distilled specialist matched frontier quality at **1% cost**, though heavily RL'd specialists fail on novel OOD tasks (`raw/talks/2026-11-21-what-runs-where-local-ai-in-production-ahmad-osman-osmantic.md`).
- **Loop Transformers (`GLM-5.4`, `Inkling 2 Mini`)**: Run weight-shared middle layers multiple times per token (3× in Inkling 2 Mini) to increase reasoning density without adding parameters (`raw/articles/2026-11-23-glm-5-4-toward-generalized-coding-with-our-first-loop-transformer.md`).

### 2. Confidential Inference
- **Split-trust CVM**: Keep the fast-iterating inference server untrusted and isolate only the minimal model loader/invoker + keyserver-attested TPM decryption inside a Confidential VM (`raw/articles/2025-06-18-confidential-inference-via-trusted-virtual-machines.md`).

### 3. 2025–2026 Capability Inflections & Pricing
- **Three inflections**: (1) Nov 2025 reliable coding (Opus 4.5, GPT-5.1); (2) Jun/Jul 2026 relentless proactivity (`Fable 5`, audio-triangulating a beep to ~40 cm); (3) Sep/Oct 2026 3D spatial reasoning & optimizing for *fun* (Opus 5.5 playtested an RTS for 12h) (`raw/articles/2026-11-24-three-llm-inflection-points-in-twelve-months.md`).
- **Autonomous synthesis & code-driven visuals**: GPT-6.2 Astra solved an 1808 sketchbook attribution in **22 min** (`raw/articles/2026-11-24-gpt-6-2-astra-solves-a-historical-mystery.md`); Scott Aaronson compares AI in math/TCS to the microscope (`raw/articles/2026-11-25-quoting-scott-aaronson.md`). Code-driven visual generation (SVG/HTML/Blender) beats bitmap image models on editable diagrams/UI (`raw/articles/2026-11-28-code-driven-ai-illustrations-are-more-useful-than-images-from-dedicated-image-mo.md`).
- **Pricing & reasoning effort**: `gpt-6.2-astra` ($8/$40 MTok, **$0.40/MTok** cached input) and `gpt-6.2-sol` ($2/$10) (`raw/articles/2026-11-17-gpt6-2-astra-and-gpt6-2-sol.md`); `Gemini 4 Neon` ($3/$15) temporarily priced above promo `Carbon` ($2/$10) (`raw/articles/2026-11-18-llm-gemini-0-38.md`). Raising `Gemini 4 Hydrogen` from `high` to `xhigh` matched `Neon` quality at **~5.9×** token/cost ($0.0399 $\rightarrow$ $0.2361) (`raw/articles/2026-11-20-llm-gemini-0-38-1.md`).

### 4. CPU 1.58-Bit Inference, Compression, and Token Cost Scaling
- **BitNet CPU Inference (`BitNet-b1.58-2B-4T`)**: Runs at **~50 tok/s** in **1.3 GB RAM** (1.1 GB disk, ~1.2 s cold wake) via SIMD `i2_s` ternary kernels, though highly sensitive to chat templates (`raw/articles/2026-03-16-run-a-local-llm-on-a-cpu-with-bitnet-and-a-sprite.md`).
- **Token Cost Halving**: Equivalent MMLU 5-shot cost fell from **$20/1M (`davinci`) to <$0.10/1M** in 4 years (**~6-month halving time**); `LLaMA 3 8B` ($0.20/1M) matched `text-davinci-003` in 18 months (`raw/articles/2024-05-12-what-we-ve-learned-from-a-year-of-building-with-llms.md`).
- **Compression & Pretraining Ablations**: ~50% weight pruning preserves InceptionV3/MobileNetV1 accuracy, and QAT beats PTQ (70.9% vs. 63.7% at 16-bit) (`raw/articles/2020-06-28-my-notes-from-spark-ai-summit-2020-application-agnostic-talks.md`). `Big Bird` sparse attention ($r=2, w=3, g=2$) scales context 8× (512 $\to$ 4,096) linearly, and `T5` ablations favor encoder-decoder denoising over prefix LMs (`raw/articles/2020-08-16-nlp-for-supervised-learning-a-brief-survey.md`).

## Failure Modes & Tensions
- **Amdahl's Law in local serving (2026-11-21)**: A 100× faster Rust/asm tokenizer yielded only **1.1%** end-to-end speedup (`raw/talks/2026-11-21-what-runs-where-local-ai-in-production-ahmad-osman-osmantic.md`).
- **Cheap API bait-and-switch & agent blocking (2026-11-17, 2026-11-21)**: Unverified $0.30/MTok APIs silently route to smaller MoEs (`raw/talks/2026-11-21-what-runs-where-local-ai-in-production-ahmad-osman-osmantic.md`); `gpt-6.2-astra` blocked 2 hours into a task asking an unanswerable internal filename (`raw/articles/2026-11-17-gpt6-2-astra-and-gpt6-2-sol.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Bounded Decision Models vs. Generative LLMs](../concepts/bounded-decision-models.md)
- [Contextual Retrieval and Hybrid RAG](../concepts/contextual-retrieval-and-rag.md)
- [Production LLM Ops, Weak Supervision, and Serving Postmortems](../playbooks/production-llm-and-ml-ops.md)
