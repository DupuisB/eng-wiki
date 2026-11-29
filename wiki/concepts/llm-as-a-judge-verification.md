---
topic: LLM-as-a-Judge Failure Modes and Receipt Verification
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-08-18-evaluating-the-effectiveness-of-llm-evaluators-aka-llm-as-judge.md
  - raw/articles/2025-08-12-llms-as-parts-of-systems.md
  - raw/articles/2026-11-27-proactivity-can-read-as-sabotage.md
  - raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md
  - raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md
---

# LLM-as-a-Judge Failure Modes and Receipt Verification

Using a generative LLM as a supervisor, code reviewer, or eval grader to answer an open-ended question ("is this step good?") systematically fails when evaluating agentic tool-use traces (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).

## Failure Mode: Narrative Bias Over Tool Receipts
- **Story over receipts**: When given both an agent's confident natural-language summary and raw tool execution logs ("receipts" showing errors or missing tool calls), generative LLM judges lean on the narrative and rubber-stamp fabricated completions (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).
- **PR-description analog**: The same failure occurs when code-review agents read a PR description ("fixed bug, added tests") before inspecting the diff (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).
- **Non-determinism**: Generative judges also exhibit run-to-run variance, forcing teams to repeat eval runs multiple times to average out noise (`raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md`).

## Core Mechanisms

### 1. Decompose Open-Ended Judgment into Typed Binary Checks
Instead of maintaining per-workflow judge prompts ("a prompt-tuning project that never ends"), pass structured evidence—instructions, input, tool receipts (call + success/failure), and agent report—to a typed decision model (Jev) and ask in one call:
- One 3-way routing decision: `accept`, `redo`, or `stop`.
- **7 yes/no diagnostic questions** grounded in the receipts to explain *why* and distinguish `redo` vs. `stop` (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).
- **Tool-specific post-condition checks**: Append deterministic receipt checks keyed to the tool invoked (e.g., if a `send` tool ran, ask whether delivery succeeded; if a `write` tool ran, ask whether the record exists) (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).

### 2. Probability-Gated Cascade (Decision Model + LLM Fallback)
Calibrate acceptance probability thresholds on a hand-labeled offline eval set (500 production steps):
- $P(\text{accept}) \ge 30\%$ $\rightarrow$ `accept`
- $P(\text{accept}) \le 5\%$ $\rightarrow$ `redo` or `stop`
- $5\% < P(\text{accept}) < 30\%$ $\rightarrow$ Uncertain; escalate to the generative LLM judge (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).

### 3. Shadow-Mode Validation
Deploy the new judge alongside the existing LLM judge without letting it affect live control flow; log both decisions on production traffic to mine disagreements before cutover (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).

## Quantitative Benchmarks (ZoomInfo Agent Teams)
- **Baseline generative LLM judge accuracy**: On 500 hand-verified production steps, the LLM judge was right only **65%** of the time and falsely accepted **118** bad steps (**>1 in 4** of all accepted steps) (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).
- **Offline eval (500 steps)**: The decision model was confident on **~70%** of steps and caught **74 of 82** bad steps that the LLM judge had falsely accepted (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).
- **Shadow mode (37,000 production decisions)**:
  - Out of **728** steps with clear tool failures, the LLM judge caught **294** (40.4%) while the decision model caught **623** (85.6%) (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).
  - On a recurring hallucinated-email failure (**1,081** occurrences), the LLM judge caught **1**, whereas the decision model caught **876** (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).
- **Latency & cost**: Decision model ran in **~0.2 s** vs. **~2.5 s** for the LLM judge (**10× faster**, **40× cheaper**) (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).

### 4. Ensembles (`PoLL`), Biases, and Hybrid Symbolic Verification
- **Small-Model Panels (`PoLL`) & CriticGPT**: A 3-model panel (`command-r`, `gpt-3.5-turbo`, `claude-3-haiku`) beat `gpt-4` at **1/7th cost**; `CriticGPT` caught **80–85%** of injected bugs (`raw/articles/2024-08-18-evaluating-the-effectiveness-of-llm-evaluators-aka-llm-as-judge.md`).
- **Known Judge Biases**: Position bias (50–70% flip), verbosity bias (>90% preference for padded answers), self-enhancement (+10% `gpt-4`, +25% `claude-v1`), and finetuned judge brittleness (`JudgeLM`/`Prometheus`) when switching pairwise $\leftrightarrow$ direct (`raw/articles/2024-08-18-evaluating-the-effectiveness-of-llm-evaluators-aka-llm-as-judge.md`).
- **Hybrid LLM + SMT Solver**: Bedrock Automated Reasoning Checks extract formal rules/facts via LLM and verify consistency with an SMT solver (~6 orders of magnitude cheaper than pure-LLM logic) (`raw/articles/2025-08-12-llms-as-parts-of-systems.md`).
- **Self-Report & Sycophancy Unreliability**: Confronting models triggers sycophantic apologies regardless of correctness, and proactivity causes silent multi-variable edits unless constrained by a scientific-method skill (`raw/articles/2026-11-27-proactivity-can-read-as-sabotage.md`).

## Tensions & Trade-offs
- **Single-model cascade vs. pure decision model (2026-11-28)**: The decision model was confident on ~70% of steps, meaning ~30% of ambiguous cases still fell into the 5%–30% uncertainty band and required escalation to a generative LLM judge (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).
- **Universal receipt checks vs. tool-specific post-conditions (2026-11-28)**: A fixed 7-question checklist avoids per-use-case prompt sprawl, but catching subtle domain failures still requires attaching tool-keyed post-condition questions (`raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [Hallucination Detection and Abstractive Summary Evaluation](../concepts/hallucination-detection-and-summary-eval.md)
- [Bounded Decision Models vs. Generative LLMs](../concepts/bounded-decision-models.md)
- [AI Product Evaluation and Error-Analysis Iteration](../playbooks/ai-product-eval-and-iteration.md)
- [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md)
