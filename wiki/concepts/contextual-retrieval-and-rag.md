---
topic: Contextual Retrieval and Hybrid RAG
confidence: medium
last_verified: 2026-11-29
sources:
  - raw/articles/2024-09-19-introducing-contextual-retrieval.md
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

## Tensions & Trade-offs
- **Reranking depth vs. runtime latency (2024-09-19)**: Reranking 150 candidates and passing top-20 (outperforming top-10/top-5) maximizes recall at higher runtime API cost and latency; generic document summaries prepended to chunks yielded minimal gains (`raw/articles/2024-09-19-introducing-contextual-retrieval.md`).
