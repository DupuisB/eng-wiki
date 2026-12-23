---
topic: Few-Shot Example Selection, Ordering, and Calibration
confidence: high
last_verified: 2026-12-07
sources:
  - raw/research/2021-01-17-what-makes-good-in-context-examples-for-gpt-3.md
  - raw/research/2025-07-01-exploring-the-role-of-diversity-in-example-selection-for-in-context-learning.md
  - raw/research/2021-04-18-fantastically-ordered-prompts-and-where-to-find-them-overcoming-few-shot-prompt.md
  - raw/research/2005-01-01-calibrate-before-use-improving-few-shot-performance-of-language-models.md
  - raw/research/2020-01-01-contrastive-chain-of-thought-prompting.md
  - raw/research/2024-08-01-deepseek-r1-incentivizing-reasoning-capability-in-llms-via-reinforcement-learnin.md
---

# Few-Shot Example Selection, Ordering, and Calibration

In-context learning (ICL) performance depends heavily on *which* demonstrations are retrieved, *how* they are ordered, and *whether* autoregressive output biases are corrected. Across standard and reasoning LLMs, naive random or top-$k$ similarity selection leaves substantial accuracy on the table—or actively degrades performance on RL-trained reasoning models.

## Core Mechanisms

### 1. Semantic Similarity Retrieval vs. Diversity Reranking (`DICL`)
- **Per-query semantic retrieval**: Retrieving training examples semantically similar to each test input consistently outperforms random sampling on GPT-3, and fine-tuning sentence encoders on task-related datasets further improves retrieval—reaching **41.9%** on ToTTo table-to-text generation and **45.5%** on Natural Questions (NQ) (`raw/research/2021-01-17-what-makes-good-in-context-examples-for-gpt-3.md`).
- **Topical redundancy & `DICL` via MMR**: Pure similarity retrieval creates topical bias by selecting examples that are also similar to one another, producing a "hit or miss" context. Diversity-based ICL (`DICL`) first retrieves an expanded neighborhood of $K = nk$ candidates (using $n = 3$) and greedily selects $k$ examples using Maximal Marginal Relevance (`MMR`) (`raw/research/2025-07-01-exploring-the-role-of-diversity-in-example-selection-for-in-context-learning.md`):
  $$\theta_{\text{MMR}}(\mathbf{x}, \mathbf{u}, S_{i-1}; \alpha) = \alpha\,\theta(\mathbf{x}, \mathbf{u}) - (1 - \alpha)\max_{\mathbf{s} \in S_{i-1}}\theta(\mathbf{u}, \mathbf{s})$$
  where $\alpha \in [0, 1]$ weights query relevance against inter-example diversity ($\alpha = 1$ reduces to standard ICL).

### 2. Prompt Order Sensitivity & Entropy-Based Probing
- **Extreme permutation variance**: Left-to-right hidden-state updates make few-shot prompts highly order-sensitive. On 4-shot SST-2 with GPT-3 2.7B, permuting the exact same four examples swings accuracy from near chance (**54.3%**) to near state-of-the-art (**93.4%**) (`raw/research/2005-01-01-calibrate-before-use-improving-few-shot-performance-of-language-models.md`).
- **Persistence & non-transferability**: Order sensitivity persists across model scales and up to $k = 16$ examples, is not tied to a single bad subset, and a winning permutation on one model does **not** transfer to another (`raw/research/2021-04-18-fantastically-ordered-prompts-and-where-to-find-them-overcoming-few-shot-prompt.md`, `raw/research/2005-01-01-calibrate-before-use-improving-few-shot-performance-of-language-models.md`).
- **Entropy-based probing**: Rather than burning labeled validation data, Lu et al. use the LM itself to generate an artificial development set and rank candidate permutations via entropy statistics, yielding a **13% relative improvement** across 11 text classification tasks on GPT-family models (`raw/research/2021-04-18-fantastically-ordered-prompts-and-where-to-find-them-overcoming-few-shot-prompt.md`).

### 3. Autoregressive Label Biases & Contextual Calibration
Zhao et al. (arXiv:2102.09690) trace prompt instability to three biases that shift the model's output distribution (`raw/research/2005-01-01-calibrate-before-use-improving-few-shot-performance-of-language-models.md`):
1. **Majority label bias**: Repeating answers frequent in the prompt (driving 0-shot $\to$ 1-shot accuracy drops; on 4-shot LAMA, **50.2%** of GPT-3 2.7B predictions repeat a training answer vs. **24.7%** ground truth).
2. **Recency bias**: Overpredicting answers near the end of the prompt (`P P P N` yields ~**90%** Negative predictions despite 3/4 Positive examples; on 4-shot LAMA, positions 1–4 are overpredicted by **+8.5%**, **+8.3%**, **+14.3%**, and **+16.1%**).
3. **Common token bias**: Preferring labels frequent in pretraining data (on balanced 14-way DBPedia, GPT-3 predicts `"book"` **11×** more often than `"artist"`; $r = 0.67$ correlation with Google Ngrams frequency).

**Contextual Calibration** estimates the combined shift $\hat{\mathbf{p}}_{\text{cf}}$ by querying the prompt with content-free dummy inputs (averaging `"N/A"`, `"[MASK]"`, and `""`) and applies an affine correction $\hat{\mathbf{q}} = \text{softmax}(\mathbf{W}\hat{\mathbf{p}} + \mathbf{b})$:
- *Classification*: $\mathbf{W} = \text{diag}(\hat{\mathbf{p}}_{\text{cf}})^{-1}$, $\mathbf{b} = \mathbf{0}$.
- *Generation (first token)*: $\mathbf{W} = \mathbf{I}$, $\mathbf{b} = -\hat{\mathbf{p}}_{\text{cf}}$ (`raw/research/2005-01-01-calibrate-before-use-improving-few-shot-performance-of-language-models.md`).

### 4. Contrastive Chain-of-Thought (Positive + Negative Rationales)
Conventional CoT does not show models which reasoning mistakes to avoid. Contrastive CoT augments each demonstration with both valid and invalid rationales, $E_j = (Q_j, T_{j,+}, A_{j,+}, T_{j,-}, A_{j,-})$ (`raw/research/2020-01-01-contrastive-chain-of-thought-prompting.md`). To avoid manual annotation of negative chains, object spans (numbers, equations, entities) are extracted from $T_{j,+}$ with spaCy (`en_core_web_trf`) and randomly shuffled to construct an **Incoherent Objects** rationale $T_{j,-}$ (`raw/research/2020-01-01-contrastive-chain-of-thought-prompting.md`).

### 5. Reasoning-Model Few-Shot Degradation (`DeepSeek-R1`)
Reinforcement-learning-trained reasoning models break the classic few-shot assumption: in DeepSeek-R1 evaluations (arXiv:2501.12948), few-shot CoT demonstrations **consistently degraded** performance, leading the authors to convert MMLU-Pro, C-Eval, and CLUE-WSC from few-shot to **zero-shot** prompts that directly describe the problem and output format (`raw/research/2024-08-01-deepseek-r1-incentivizing-reasoning-capability-in-llms-via-reinforcement-learnin.md`).

## Quantitative Benchmarks
- **`DICL` (`MMR` reranking)**: Across Phi-2 (2.7B), Mistral-7B-v0.3, and LLaMA-3.1-8B (4-bit quantized) on RTE, CoLA, SST-2, and TREC, MMR matches or outperforms similarity-only baselines in **17 of 24 (~70%)** configurations, peaking with $\alpha \ge 0.5$ and $k \ge 7$ (`raw/research/2025-07-01-exploring-the-role-of-diversity-in-example-selection-for-in-context-learning.md`).
- **Contextual Calibration**: Improves GPT-3 (2.7B, 13B, 175B) and GPT-2 (1.5B) mean and worst-case accuracy by up to **+30.0% absolute**, cuts variance across prompt permutations/formats, and removes 0-to-1-shot drops in **3 of 4** datasets; calibrated GPT-3 2.7B beats uncalibrated 175B by up to **19.3%** (`raw/research/2005-01-01-calibrate-before-use-improving-few-shot-performance-of-language-models.md`).
- **Contrastive CoT (GPT-3.5-Turbo 0301, 4-shot)**: Outperforms standard CoT by **+9.8** on GSM8K (69.2 $\to$ 79.0), **+16.0** on Bamboogle (40.8 $\to$ 56.8), **+14.4** on SVAMP, **+13.6** on ASDiv, and **+10.4** on GSM-Hard and StrategyQA; combined with self-consistency (SC), gains over CoT-SC reach **+15.2** (GSM8K), **+15.7** (AQuA), and **+17.6** (Bamboogle) (`raw/research/2020-01-01-contrastive-chain-of-thought-prompting.md`).

## Tensions & Trade-offs
- **Lexical vs. dense similarity under `DICL` (2025-07)**: On TREC open-domain question classification, `TFIDF-MMR` beats `SBERT-MMR` on Mistral-7B (+3.2% vs. +0.5%) and LLaMA-3.1-8B (+8.8% vs. -4.2%) because exact term overlap matters, whereas `SBERT-MMR` wins on CoLA grammaticality (+9.7% Phi-2, +2.7% Mistral) and helps smaller Phi-2 2.7B resolve ambiguity (`raw/research/2025-07-01-exploring-the-role-of-diversity-in-example-selection-for-in-context-learning.md`).
- **Small vs. large $k$ and model capacity (2025-07 vs. 2021-02)**: Larger models (7B–8B) benefit from $k \ge 7$ with moderate diversity ($\alpha \ge 0.5$), whereas smaller models (Phi-2 2.7B) show mid-range dips on RTE/CoLA (`raw/research/2025-07-01-exploring-the-role-of-diversity-in-example-selection-for-in-context-learning.md`); meanwhile, adding uncalibrated examples can hurt accuracy (DBPedia 0-shot 36.0% $\to$ 1-shot 25.9% on GPT-3 2.7B) (`raw/research/2005-01-01-calibrate-before-use-improving-few-shot-performance-of-language-models.md`).
- **Few-shot CoT helps standard LMs, hurts RL reasoning models (2023-11 vs. 2025-01)**: Contrastive CoT yields double-digit gains on GPT-3.5-Turbo (`raw/research/2020-01-01-contrastive-chain-of-thought-prompting.md`), yet DeepSeek-R1 degrades when given few-shot CoT prompts at inference time (using few-shot long-CoT only offline to generate cold-start SFT data before RL) (`raw/research/2024-08-01-deepseek-r1-incentivizing-reasoning-capability-in-llms-via-reinforcement-learnin.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Few-Shot Optimization and Tool-Calling Demonstrations](../playbooks/few-shot-optimization-and-tool-demonstrations.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
