---
topic: Contextual Retrieval and Hybrid RAG
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2023-04-09-experimenting-with-llms-to-research-reflect-and-plan.md
  - raw/articles/2023-06-11-obsidian-copilot-an-assistant-for-writing-reflecting.md
  - raw/articles/2023-10-09-ai-engineer-2023-keynote-building-blocks-for-llm-systems.md
  - raw/articles/2024-09-19-introducing-contextual-retrieval.md
  - raw/articles/2025-06-22-evaluating-long-context-question-answer-systems.md
---

# Contextual Retrieval and Hybrid RAG

Standard chunking destroys local context (e.g., *"revenue grew by 3%"* without company or quarter). Before building RAG, check the **200,000-token threshold** (~500 pages): if the entire corpus fits, put it directly in the prompt with **prompt caching** (>2× lower latency, up to 90% lower cost) (`raw/articles/2024-09-19-introducing-contextual-retrieval.md`).

## Core Mechanisms
1. **Contextualized chunking**: Use a fast model (Claude 3 Haiku) to prepend a **50–100 token** document-situating explanation to each chunk *before* indexing. Load the full document into prompt cache once to amortize cost across all its chunks (**$1.02 per million document tokens** assuming 800-token chunks and 8k-token docs) (`raw/articles/2024-09-19-introducing-contextual-retrieval.md`).
2. **Dual indexing (Contextual Embeddings + Contextual BM25)**: Combine dense semantic similarity with exact-term BM25 lexical matching via rank fusion, retrieving top-150 candidates (`raw/articles/2024-09-19-introducing-contextual-retrieval.md`).
3. **Reranking**: Score the top-150 candidates with a reranker (e.g., Cohere Rerank) and pass the top-20 chunks to the LLM (`raw/articles/2024-09-19-introducing-contextual-retrieval.md`).

## Quantitative Benchmarks (`1 - recall@20`, Gemini Text 004)
- **Baseline embeddings**: **5.7%** failure rate (`raw/articles/2024-09-19-introducing-contextual-retrieval.md`).
- **Contextual Embeddings alone**: **3.7%** (**-35%**) (`raw/articles/2024-09-19-introducing-contextual-retrieval.md`).
- **Contextual Embeddings + Contextual BM25**: **2.9%** (**-49%**) (`raw/articles/2024-09-19-introducing-contextual-retrieval.md`).
- **Contextual Embeddings + Contextual BM25 + Reranking**: **1.9%** (**-67%**) (`raw/articles/2024-09-19-introducing-contextual-retrieval.md`).

## Failure Modes & Long-Context Trade-offs
- **Untuned ANN & Chunking Traps**: Untuned cloud ANN indexes can drop recall to **~50%** (vs. ~95% tuned); 1,500-token chunks blur vectors—use section/bullet-level chunks with title/header boosts (`5×`/`2×` BM25) (`raw/articles/2023-04-09-experimenting-with-llms-to-research-reflect-and-plan.md`, `raw/articles/2023-06-11-obsidian-copilot-an-assistant-for-writing-reflecting.md`).
- **Lost in the Middle & Irrelevance Blindness**: In 20-doc QA, middle-positioned answers plunge below no-RAG (even position 1 peaks at 75%), and helpful-tuned LLMs fail to abstain on irrelevant context without distance gating (`raw/articles/2023-10-09-ai-engineer-2023-keynote-building-blocks-for-llm-systems.md`).
- **Multi-Doc Synthesis (`Loong`, 2024)**: Using RAG *reduced* performance vs. long-context baselines on dispersed cross-document comparison/clustering tasks, though `NovelQA` (>200k) shows sharp degradation past **100k tokens** (`raw/articles/2025-06-22-evaluating-long-context-question-answer-systems.md`).

## Tensions & Trade-offs
- **Reranking depth vs. runtime latency (2024-09-19)**: Reranking 150 candidates and passing top-20 (outperforming top-10/top-5) maximizes recall at higher runtime API cost and latency; generic document summaries prepended to chunks yielded minimal gains (`raw/articles/2024-09-19-introducing-contextual-retrieval.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [Search Query Matching, Semantic IDs, and LLM-Augmented Retrieval](../concepts/search-query-matching-and-retrieval.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [Hallucination Detection and Abstractive Summary Evaluation](../concepts/hallucination-detection-and-summary-eval.md)
