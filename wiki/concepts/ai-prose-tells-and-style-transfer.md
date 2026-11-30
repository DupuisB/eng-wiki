---
topic: AI Prose Tells, Stylometry, and Style Transfer
confidence: high
last_verified: 2026-11-30
sources:
  - raw/research/2025-07-10-wikipedia-signs-of-ai-writing.md
  - raw/research/2025-09-28-how-well-do-llms-imitate-human-writing-style-thanks-the-paper-is-accepted-for-pu.md
  - raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md
  - raw/research/2026-01-18-github-blader-humanizer-agent-skill-that-removes-signs-of-ai-generated-writing-f.md
  - raw/research/2026-06-25-there-are-no-lossless-transformations-of-natural-language-text.md
---

# AI Prose Tells, Stylometry, and Style Transfer

## Why LLM Prose Regresses to "AI Slop"
- **Statistical regression + RLHF preference collapse**: Next-token prediction regresses toward high-probability, widely applicable phrasing, and RLHF binary preference pairs (`edited` not separated from two flawed candidates) amplify verbosity, safe hedging, and generic positive framing—producing cross-family **algorithmic monoculture** (`raw/research/2025-07-10-wikipedia-signs-of-ai-writing.md`, `raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md`).
- **Cross-family parity (LAMP Corpus)**: Across **1,057** paragraphs (avg 205 words) edited by **18** MFA writers (**8,035** edits, ~8/paragraph), GPT-4o, Claude 3.5 Sonnet, and Llama 3.1 70B showed **no statistically significant difference** in initial writing quality (IWQS **5.2** non-fiction vs. **4.5** fiction; Pearson $r=-0.31$ vs. Levenshtein edit distance) (`raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md`).

## Empirical Taxonomies of AI Writing Tells

### 1. LAMP 7-Category Edit Taxonomy (Professional Writers)
- **Operation split**: **74%** replacements, **18%** deletions ($\ge 40$ chars removed), **8%** insertions ($\ge 40$ chars added); **70%** of non-deletion edits preserve meaning (BERTScore $> 0.6$) (`raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md`).
- **Category frequencies**: Awkward Word Choice & Phrasing (**28%**—e.g., `"seemed to amplify"` vs. `"amplified"`, `"unspoken"` appearing in ~15% of LLM outputs), Poor Sentence Structure (**20%**), Unnecessary/Redundant Exposition (**18%**—"telling instead of showing"), Clichés (**17%**), plus Purple Prose, Lack of Specificity & Detail, and Tense Inconsistency (`raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md`).
- **Over-represented POS templates** (absent or rare in human seed paragraphs): `DT NN IN NN CC` (**54%** edited: `"a mix of pride and"`, `"a sense of wonder and"`), `IN DT NN IN NN CC` (**45%** edited: `"with a mix of wariness and"`), `DT JJ NN IN PRP$` (**40%** edited: `"the intricate tapestry of its"`), `NN IN NN CC NN` (**35%** edited), and `DT NN IN JJ NN` (**27%** edited: `"the fabric of daily life"`) (`raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md`).

### 2. Wikipedia & `humanizer` Structural Field Guide
- **Puffery & significance inflation**: `"serves as a testament"`, `"marking a pivotal moment"`, `"evolving landscape"`, `"broader discussions"`, and shallow `-ing` participle clauses (`"symbolizing..."`, `"reflecting..."`) (`raw/research/2025-07-10-wikipedia-signs-of-ai-writing.md`).
- **Machine cadences**: Negative parallelisms (`"It's not just X, it's Y"`), forced rule-of-three triads, staged run-ups (`"Here's the thing."`), one-line dramatic closers (`"Let that sink in."`), decorative bolding/title-case headings, and em-dash overuse (`raw/research/2026-01-18-github-blader-humanizer-agent-skill-that-removes-signs-of-ai-generated-writing-f.md`).
- **Non-tells (false-positive traps)**: Perfect grammar and formal transition words (`"furthermore"`, `"consequently"`) are **not** reliable AI indicators; human detection without LLM familiarity performs near chance (**57%** AI / **64%** human on German theses), though expert LLM users reached **90%** TPR at **3.3%** FPR in one 2025 preprint (`raw/research/2025-07-10-wikipedia-signs-of-ai-writing.md`).

## Style Transfer Benchmarks & Perplexity Separability
Evaluated across 5 models (Llama 3.3 70B, Llama 4 Scout 17B, Mixtral 8x7B, Qwen 2.5 14B/32B) on 1,000 held-out authors using a training-free TF-IDF character 3–5-gram + `all-MiniLM-L6-v2` cosine verifier (**97.5%** in-domain accuracy, AUC **0.997**) (`raw/research/2025-09-28-how-well-do-llms-imitate-human-writing-style-thanks-the-paper-is-accepted-for-pu.md`):
- **Prompting strategy dominates model size**:
  - **Zero-shot** (statistical style profile only): **< 7%** style-match accuracy across all 5 models (3.1%–6.9%).
  - **One-shot** (1 longest paragraph on a different topic): **67.6%–94.7%** (high variance).
  - **Few-shot** (2 anchor paragraphs): **91%–100%** (up to **23.5×** zero-shot).
  - **Text completion** (continuing first half of essay): **99.9%–100%** on 4/5 models (96.9% on Qwen 2.5 32B).
- **Fidelity vs. detectability separability**: Even when style-matched at 99.9%, LLM outputs remain algorithmically regular—human essays averaged **29.5** perplexity vs. **16.07** across LLM outputs (~90% of AI texts $\le 20$ vs. ~15% of human texts), with no correlation between style fidelity and perplexity (`raw/research/2025-09-28-how-well-do-llms-imitate-human-writing-style-thanks-the-paper-is-accepted-for-pu.md`).

## Tensions & Trade-offs
- **Surface de-slopping vs. detector evasion (2026-01-18)**: `humanizer` achieves **16/16** blind human-preference wins over raw AI prose, yet AI detectors still flag most of its output because surface pattern removal does not raise token-level perplexity (`raw/research/2026-01-18-github-blader-humanizer-agent-skill-that-removes-signs-of-ai-generated-writing-f.md`, `raw/research/2025-09-28-how-well-do-llms-imitate-human-writing-style-thanks-the-paper-is-accepted-for-pu.md`).
- **Automatic rewriting vs. semantic drift (2024–2026)**: LAMP's 2-step detect-and-rewrite improves preference rank from **2.55** (raw) to **1.99** (still behind **1.47** writer-edited, Kendall's $W=0.505$), and Alpert warns there are **no lossless transformations** of natural-language text—every LLM rewrite alters the author's mental model (`raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md`, `raw/research/2026-06-25-there-are-no-lossless-transformations-of-natural-language-text.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Humanizing Agent Prose and Writing Style Instructions](../playbooks/humanizing-agent-prose-and-style-guides.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [Docs-as-Code Linting and Code-First Design Systems](../playbooks/docs-as-code-and-design-systems.md)
