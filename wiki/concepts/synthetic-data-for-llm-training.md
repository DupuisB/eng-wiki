---
topic: Synthetic Data Generation for LLM Training and Evaluation
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2023-07-30-patterns-for-building-llm-based-systems-products.md
  - raw/articles/2024-02-11-how-to-generate-and-use-synthetic-data-for-finetuning.md
  - raw/articles/2025-03-24-a-field-guide-to-rapidly-improving-ai-products.md
---

# Synthetic Data Generation for LLM Training and Evaluation

Synthetic data scales instruction tuning, preference alignment, and pretraining when human data is scarce, but distillation carries ToS/copyright limits and self-improvement risks error amplification (`raw/articles/2024-02-11-how-to-generate-and-use-synthetic-data-for-finetuning.md`).

## Distillation vs. Self-Improvement
- **Instruction Distillation**: *Unnatural Instructions* (68k from `text-davinci-002`, 56.5% audited accuracy) still improved `t5-lm` 11B; *Alpaca* (52k for <$500); *Phi-1/1.5* (1B–20B synthetic textbook tokens); *Orca 2* (817k reasoning-strategy traces) (`raw/articles/2024-02-11-how-to-generate-and-use-synthetic-data-for-finetuning.md`). Note OpenAI/Llama 2 license clauses restricting competing-model distillation (`raw/articles/2023-07-30-patterns-for-building-llm-based-systems-products.md`).
- **Self-Improvement**: *Self-Instruct* (54% valid $\to$ **+33%** on Super-NaturalInstructions); *$\text{ReST}^{EM}$* (EM loop with binary reward filter: math improved across iterations while code saturated after 1); *Self-Rewarding LMs* ($M_1 \to M_3$ DPO beat `gpt-4-0613` on AlpacaEval); *Constitutional AI* (16 principles $\to$ harmless + non-evasive) (`raw/articles/2024-02-11-how-to-generate-and-use-synthetic-data-for-finetuning.md`).
- **Pretraining & Deduction**: *AlphaGeometry* generated **100M** synthetic proofs (solving **25/30** IMO-AG-30); *WRAP* rephrased $\le 300$-token C4 chunks 1:1 for **3× faster pretraining** and **-10% perplexity** (`raw/articles/2024-02-11-how-to-generate-and-use-synthetic-data-for-finetuning.md`).

## Tensions & Eval Synthetic Data
- **SPIN Retraction (2024-03-16)**: Despite paper claims of GAN self-play gains on `zephyr-7b`, practitioners found SPIN underperforms in practice and isn't worth the complexity (`raw/articles/2024-02-11-how-to-generate-and-use-synthetic-data-for-finetuning.md`).
- **Zero-User Eval Inputs**: For product evals, generate *user inputs* (never expected outputs) across `Features × Scenarios × Personas` grounded in a test DB, and assert that queries actually trigger intended scenarios (`raw/articles/2025-03-24-a-field-guide-to-rapidly-improving-ai-products.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [Hallucination Detection and Abstractive Summary Evaluation](../concepts/hallucination-detection-and-summary-eval.md)
- [Applied ML System Design Patterns and Heuristics-First Baselines](../playbooks/ml-system-design-patterns.md)
- [AI Product Evaluation and Error-Analysis Iteration](../playbooks/ai-product-eval-and-iteration.md)
