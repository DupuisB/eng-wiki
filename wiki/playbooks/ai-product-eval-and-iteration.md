---
topic: AI Product Evaluation and Error-Analysis Iteration
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-10-27-aligneval-building-an-app-to-make-evals-easy-fun-and-automated.md
  - raw/articles/2024-10-29-using-llm-as-a-judge-for-evaluation-a-complete-guide.md
  - raw/articles/2025-03-24-a-field-guide-to-rapidly-improving-ai-products.md
  - raw/articles/2025-04-20-an-llm-as-judge-won-t-save-the-productfixing-your-process-will.md
  - raw/articles/2025-10-01-selecting-the-right-ai-evals-tool.md
  - raw/articles/2025-11-23-product-evals-in-three-simple-steps.md
  - raw/articles/2026-03-02-evals-skills-for-coding-agents.md
  - raw/articles/2026-03-26-the-revenge-of-the-data-scientist.md
  - raw/articles/2026-06-29-its-hard-to-eval-is-a-product-smell.md
  - raw/articles/2026-09-18-ai-evals-everything-you-need-to-know.md
  - raw/articles/2026-09-30-claudes-new-auto-eval-tool.md
---

# AI Product Evaluation and Error-Analysis Iteration

Teaching 5,000+ engineers/PMs, Husain & Shankar report spending **60–80%** of AI development time on error analysis and evaluation (`raw/articles/2026-09-18-ai-evals-everything-you-need-to-know.md`). Generic off-the-shelf dashboards (hallucination/toxicity scores) and auto-generated rubrics mask real defects (`raw/articles/2025-03-24-a-field-guide-to-rapidly-improving-ai-products.md`, `raw/articles/2025-10-01-selecting-the-right-ai-evals-tool.md`).

## Bottom-Up Error Analysis & Criteria Drift
1. **Open-Code First**: Sample ~100 diverse traces, manually **open-code** the first ~30 into open-ended failure notes, then **axial-code** into a failure taxonomy until saturation (`raw/articles/2026-09-18-ai-evals-everything-you-need-to-know.md`). Fix pervasive bugs first (NurtureBoss fixed 3 top issues, lifting success **33% $\to$ 95%**) (`raw/articles/2025-03-24-a-field-guide-to-rapidly-improving-ai-products.md`).
2. **One "Benevolent Dictator" Expert**: Assign one principal domain expert to set quality standards and write **binary Pass/Fail** labels + detailed critiques (never 1–5 Likert scales); outsourcing labeling severs the **criteria drift** discovery loop (`raw/articles/2024-10-29-using-llm-as-a-judge-for-evaluation-a-complete-guide.md`, `raw/articles/2026-03-26-the-revenge-of-the-data-scientist.md`).
3. **Custom Trace Viewers (~10× Speed)**: Build a domain-tailored trace viewer (FastHTML/Next.js) with 1-click Pass/Fail, critique box, and hotkeys (`raw/articles/2025-03-24-a-field-guide-to-rapidly-improving-ai-products.md`, `raw/articles/2026-09-18-ai-evals-everything-you-need-to-know.md`).

## Judge Validation, Sizing, and Multi-Turn Debugging
- **Treat Judges as Classifiers**: Use 1 evaluator per failure mode (avoid "God Evaluators"), split **10–20% train (few-shot critiques) / 40–45% dev / 40–45% untouched test** (100–200 samples; 30–50 Pass and Fail each), and track **TPR/TNR** (`raw/articles/2024-10-29-using-llm-as-a-judge-for-evaluation-a-complete-guide.md`, `raw/articles/2026-09-18-ai-evals-everything-you-need-to-know.md`). Critique few-shots raise human-LLM agreement **15–20%** (Honeycomb hit **>90%** in 3 iterations) (`raw/articles/2025-03-24-a-field-guide-to-rapidly-improving-ai-products.md`).
- **Statistical Sizing**: At 3% defect rate, 200 samples gives $\pm 2.4\%$ 95% CI; halving margin of error to $\pm 1.7\%$ requires 400 samples (4× for half) (`raw/articles/2025-11-23-product-evals-in-three-simple-steps.md`).
- **Multi-Turn & Synthetic**: Generate `Features × Scenarios × Personas` input tuples (never outputs); debug multi-turn traces via **N-1 prefix testing** and **transition failure matrices** (`raw/articles/2026-09-18-ai-evals-everything-you-need-to-know.md`).

## Anti-Patterns & Verification-First UX
- **"Hard to Eval" = Product Smell**: Refactor end-to-end generators into verification-first UIs (exposed SQL + `"What I could not verify"`, scoped diffs, page-linked fact extraction) (`raw/articles/2026-06-29-its-hard-to-eval-is-a-product-smell.md`).
- **Tooling Traps**: Avoid rubric-stacking ("Loop" AI scorers) (`raw/articles/2025-10-01-selecting-the-right-ai-evals-tool.md`) and auto-eval plugins that push evaluator selection before raw trace review (`raw/articles/2026-09-30-claudes-new-auto-eval-tool.md`); prefer structured skills (`evals-skills`) that enforce trace review first (`raw/articles/2026-03-02-evals-skills-for-coding-agents.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [LLM-as-a-Judge Failure Modes and Receipt Verification](../concepts/llm-as-a-judge-verification.md)
- [Hallucination Detection and Abstractive Summary Evaluation](../concepts/hallucination-detection-and-summary-eval.md)
- [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md)
- [AI Trust Calibration and Defensive UX](../concepts/ai-trust-calibration-ux.md)
