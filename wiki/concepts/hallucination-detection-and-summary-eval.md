---
topic: Hallucination Detection and Abstractive Summary Evaluation
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2023-09-03-evaluation-hallucination-detection-for-abstractive-summaries.md
  - raw/articles/2023-11-05-out-of-domain-finetuning-to-bootstrap-hallucination-detection.md
  - raw/articles/2024-03-31-task-specific-llm-evals-that-do-don-t-work.md
---

# Hallucination Detection and Abstractive Summary Evaluation

While modern LLMs rarely fail on fluency/coherence (~1 in 10k errors), factual consistency (negations, entity swaps, fabrications) remains the core failure mode—reaching **30–43%** on CNN/DailyMail and **92%** on XSum (`raw/articles/2023-09-03-evaluation-hallucination-detection-for-abstractive-summaries.md`, `raw/articles/2024-03-31-task-specific-llm-evals-that-do-don-t-work.md`).

## Reference Metrics & NLI Consistency
- **Reference Metric Failure**: CNN/DM and XSum gold references score *worse* than T5/BART/LLMs due to clickbait and naive bullet concatenation; using poor references as few-shots dropped XSum faithfulness from **0.97 to 0.77** (`raw/articles/2023-09-03-evaluation-hallucination-detection-for-abstractive-summaries.md`).
- **Sentence-Level NLI**: Document-level NLI misses localized hallucinations; sentence-pair matrices (`SummaC_ZS`, `TrueTeacher` distilling 1.4M FLAN-PaLM 540B examples into T5-11B for **87.8 ROC-AUC**) outperform document-level baselines (`raw/articles/2023-09-03-evaluation-hallucination-detection-for-abstractive-summaries.md`).
- **Two-Stage QLoRA Bootstrapping (USB $\to$ FIB)**: Dropping the `neutral` logit and applying softmax over `[contradiction, entailment]` on `bart-large-mnli` gave **0.56 PR-AUC** zero-shot on FIB news (`raw/articles/2023-11-05-out-of-domain-finetuning-to-bootstrap-hallucination-detection.md`). Pre-finetuning 3 epochs on noisy out-of-domain Wikipedia edits (USB) then 10 epochs on FIB jumped PR-AUC to **0.85** (+23% over FIB-only) and raised threshold-0.8 recall **25×** (`0.02 -> 0.50`) at **0.91 precision** (`raw/articles/2023-11-05-out-of-domain-finetuning-to-bootstrap-hallucination-detection.md`). *(Watch class-index differences: Google T5 NLI uses `1` for entailment; Meta BART uses `2` (`raw/articles/2024-03-31-task-specific-llm-evals-that-do-don-t-work.md`).)*

## Tensions & Production Reality
- **`SummaC_Conv` vs. `SummaC_ZS` (2021–2023)**: The SummaC paper reported `SummaC_Conv` > `SummaC_ZS`, whereas `QAFactEval` (2021) and `TrueTeacher` (2023) found `SummaC_ZS` and plain MNLI/ANLI RoBERTa-large/T5-11B outperformed `SummaC_Conv` (`raw/articles/2023-09-03-evaluation-hallucination-detection-for-abstractive-summaries.md`).
- **SOTA Ceiling**: Balanced inconsistency-detection accuracy on CNN/DM and XSum across SOTA methods sits at **60–75%** (`raw/articles/2023-09-03-evaluation-hallucination-detection-for-abstractive-summaries.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [LLM-as-a-Judge Failure Modes and Receipt Verification](../concepts/llm-as-a-judge-verification.md)
- [Contextual Retrieval and Hybrid RAG](../concepts/contextual-retrieval-and-rag.md)
- [AI Product Evaluation and Error-Analysis Iteration](../playbooks/ai-product-eval-and-iteration.md)
