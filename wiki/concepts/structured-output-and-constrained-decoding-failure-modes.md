---
topic: Structured-Output and Constrained Decoding Failure Modes
confidence: high
last_verified: 2026-12-07
sources:
  - raw/research/2024-03-07-let-me-speak-freely-a-study-on-the-impact-of-format-restrictions-on-performance.md
  - raw/research/2024-03-07-say-what-you-mean-a-response-to-let-me-speak-freely.md
  - raw/research/2025-02-13-crane-reasoning-with-constrained-llm-generation.md
  - raw/research/2020-12-01-constrained-decoding-eliminates-structural-failures-in-small-llms-but-reveals-a.md
  - raw/research/2024-01-01-constrained-decoding-harmful-or-beneficial-revisiting-its-impact-on-llm-performa.md
---

# Structured-Output and Constrained Decoding Failure Modes

Enforcing structured output (JSON, XML, YAML, or formal grammars) via constrained decoding (CD) guarantees syntactic validity, but does not uniformly improve—and can appear to degrade—task accuracy depending on how format constraints interact with reasoning space, prompt alignment, and model scale.

## 1. Format Restrictions vs. Prompt & Parser Confounds

### Observed Degradation Under Format Restrictions
In *Let Me Speak Freely?* (`raw/research/2024-03-07-let-me-speak-freely-a-study-on-the-impact-of-format-restrictions-on-performance.md`), evaluating `gpt-3.5-turbo-0125`, `claude-3-haiku-20240307`, `gemini-1.5-flash`, `LLaMA-3-8B-Instruct`, and `Gemma-2-9B-Instruct` across reasoning and classification tasks showed sharp reasoning drops under stricter format constraints:
- **Key-ordering collapse**: On Last Letter Concatenation, 100% of `gpt-3.5-turbo-0125` JSON-mode responses placed `"answer"` before `"reason"`, collapsing zero-shot chain-of-thought into zero-shot direct answering.
- **Schema-constraint penalty on GSM8K**: Removing explicit schema constraints (instructing only `"Reply your answer in JSON format"`) restored `claude-3-haiku-20240307` from 23.44% to 86.99% and `gpt-3.5-turbo-0125` from 49.25% to 74.70% (`LLaMA-3-8B`: 48.90% to 64.67%).
- **Not caused by parsing errors**: `LLaMA-3-8B` had only a 0.148% JSON parsing error rate on Last Letter yet exhibited a 38.15% accuracy gap, while classification tasks (e.g., DDXPlus) often *improved* under JSON-mode by restricting the answer space.

### Rebuttal & Causal Ablations on Prompt Equivalence
Re-examining the 12 GB experiment logs from *Let Me Speak Freely?*, `.txt` (*Say What You Mean*, `raw/research/2024-03-07-say-what-you-mean-a-response-to-let-me-speak-freely.md`) identified two major experimental confounds:
1. **Non-equivalent prompts**: The JSON-mode prompt for Last Letter (`struct_llama-3-8b-instruct_shots_0.jsonl`) omitted both JSON and the target schema, instructing `"You must use the tool"` without defining any tools; the 1-shot NL prompt also used 2-name examples for 4-name test questions.
2. **Parser asymmetry ("AI parser")**: Using `claude-3-haiku-20240307` as a "Perfect Text Parser" recovered 0.57 accuracy vs. 0.35 for a strict regex, but a hand-tuned flexible regex achieved 0.61—showing the AI parser was neither perfect nor an apples-to-apples baseline.

Under matched chat-templated prompts and schemas on `Meta-Llama-3-8B-Instruct`, structured generation outperformed unstructured generation across all three reasoning tasks: GSM8K (0.78 vs. 0.77), Last Letter (0.77 vs. 0.73; structured JSON 0.77 vs. unstructured JSON 0.73 vs. structured NL 0.68), and Shuffle Object (0.44 vs. 0.41) (`raw/research/2024-03-07-say-what-you-mean-a-response-to-let-me-speak-freely.md`).

### Constraint Taxonomy: Format, Validity, and Reasoning
Causal ablations across 11 open-source models (1.7B–32B, Qwen3/3.5, Gemma2, Llama3, SmolLM3) on GSM8K, Last Letter, AIME 2026, and LastLetter-Extended (`raw/research/2024-01-01-constrained-decoding-harmful-or-beneficial-revisiting-its-impact-on-llm-performa.md`) formalize three constraint classes:
- **Format Constraints (FC)**: Enforce syntactic structure. Under a matched prompt and expected output format containing the ground-truth answer $Y^* \in \mathcal{Y}_C$, token-masking renormalization $\mathbb{E}_{P_C}[g(Y)] = P_\theta(Y^* \mid x, R) / Z^* \ge P_\theta(Y^* \mid x, R)$ cannot hurt expected accuracy and strictly improves it when invalid syntax tokens had positive probability mass ($Z^* < 1$).
- **Validity Constraints (VC)**: Mask semantically invalid answer values (e.g., types, bounds, allowed sets), yielding the most consistent gains (up to **+17.4%**) across matched-prompt runs (`+FC+VC`).
- **Reasoning Constraints (RC)**: Restrict intermediate reasoning trajectories. Gains are model- and task-dependent: forcing `"Let's think step by step"` generally helped on GSM8K and AIME 2026, but caused a **6.6% degradation** on AIME 2026 with `Qwen3.5-4B` by excluding alternative valid reasoning paths.

## 2. Grammar-Induced Reasoning Collapse & Decoupling Patterns

When a strict formal grammar permits only syntactically valid final answers—without room for intermediate natural-language or scratchpad reasoning—model expressivity and reasoning accuracy drop (`raw/research/2025-02-13-crane-reasoning-with-constrained-llm-generation.md`):
- **CRANE (Reasoning-Augmented Constrained Decoding)**: Proves theoretically that restrictive final-answer grammars shrink reasoning capability, and resolves this by augmenting the output grammar with auxiliary reasoning rules that alternate free-form reasoning with grammar-constrained generation. Across open-source LLMs, CRANE improves accuracy by up to **10 percentage points** over constrained and unconstrained baselines on `GSM-symbolic` and `FOLIO` (`raw/research/2025-02-13-crane-reasoning-with-constrained-llm-generation.md`).
- **Two-Step `NL-to-Format`**: Generates unconstrained natural-language reasoning first, then converts to the target schema in a second pass (`raw/research/2024-03-07-let-me-speak-freely-a-study-on-the-impact-of-format-restrictions-on-performance.md`). This preserves reasoning quality but nearly doubles token usage and requires a second LLM call (`raw/research/2024-01-01-constrained-decoding-harmful-or-beneficial-revisiting-its-impact-on-llm-performa.md`).
- **Trigger-Token Mode Switching (`InWriting`)**: Allows free-form reasoning in a single pass and activates constrained decoding (e.g., via `Litelines`) only after a trigger token, adding fewer than 15 overhead tokens while avoiding full-generation masking cost (`raw/research/2024-01-01-constrained-decoding-harmful-or-beneficial-revisiting-its-impact-on-llm-performa.md`).

## 3. Scale-Dependent Semantic Gaps in Small LLMs (0.6B–4B)

A controlled size-ladder benchmark of five dense small models (`Qwen3-0.6B`, `Llama-3.2-1B`, `Llama-3.2-3B`, `Phi-4-mini` 3.8B, `Qwen3-4B`) across 14 structured-output tasks and 3 decoders (native greedy, Outlines, XGrammar; 210 evaluations) separates **structural correctness** (Draft 2020-12 JSON Schema validity) from **semantic correctness** (content accuracy / function-call score) (`raw/research/2020-12-01-constrained-decoding-eliminates-structural-failures-in-small-llms-but-reveals-a.md`):

- **Universal structural rescue**: Native schema validity ranged from 78.6% (`Llama-3.2-1B`/`3B`) to 92.9% (`Qwen3-0.6B`, `Phi-4-mini`) and 100% (`Qwen3-4B`). Both Outlines and XGrammar raised all five models to **100%** schema validity.
- **CD-rescuable type coercion**: On `extract_receipt`, `Qwen3-0.6B` and `Phi-4-mini` natively emitted prices as strings (`"4.98"` or `"$4.98"`). CD forced numeric token paths, lifting content accuracy from **0.000 to 1.000**.
- **CD-resistant instruction-semantic failures**: On `funcall_search_multi` (requiring both `search_web` and `send_email`, where the schema permitted `minItems: 1`), `Qwen3-0.6B` emitted only `search_web` across all decoders (function-call score **0.200** native $\to$ **0.200** CD). Token masking cannot inject missing task intent.
- **"Hollow rescue"**: On `funcall_search_multi`, `Llama-3.2-1B` under XGrammar achieved a **1.000** structural function-call score (both calls and all required parameters present), yet generated an email body of `"1. 2. 3. 4. 5."`—passing presence checks with semantically empty content.
- **Flattening vs. closing the scaling curve**: Under XGrammar, `Llama-3.2-1B` reached **0.986** content accuracy, exceeding unconstrained `Llama-3.2-3B` (**0.777**), but XGrammar also lifted `Llama-3.2-3B` to **0.991** (and `Qwen3-0.6B` topped out at **0.943**). Constrained decoding rescues form, not scale.

## Tensions & Trade-offs

- **Is Constrained Decoding Harmful to Reasoning? (2024–2026)**: *Let Me Speak Freely?* (`raw/research/2024-03-07-let-me-speak-freely-a-study-on-the-impact-of-format-restrictions-on-performance.md`) reported severe reasoning drops under JSON-mode, whereas *Say What You Mean* (`raw/research/2024-03-07-say-what-you-mean-a-response-to-let-me-speak-freely.md`) and causal ablations across 11 models (`raw/research/2024-01-01-constrained-decoding-harmful-or-beneficial-revisiting-its-impact-on-llm-performa.md`) demonstrate that under matched prompts and expected output formats, decoder masking preserves or improves accuracy—except when the grammar itself excludes reasoning traces (`raw/research/2025-02-13-crane-reasoning-with-constrained-llm-generation.md`) or enforces a counterproductive reasoning trajectory (`raw/research/2024-01-01-constrained-decoding-harmful-or-beneficial-revisiting-its-impact-on-llm-performa.md`).
- **In-Schema Reasoning vs. Decoupled Reasoning**: Embedding `"reasoning"` before `"answer"` in a JSON schema enforces grammar overhead on every token and fails if the model reorders keys (`raw/research/2024-03-07-let-me-speak-freely-a-study-on-the-impact-of-format-restrictions-on-performance.md`); `NL-to-Format` avoids this at ~2× token cost, while `CRANE` and `InWriting` trigger-token switching preserve free reasoning in a single pass (`raw/research/2025-02-13-crane-reasoning-with-constrained-llm-generation.md`, `raw/research/2024-01-01-constrained-decoding-harmful-or-beneficial-revisiting-its-impact-on-llm-performa.md`).
- **Cheap Small Models + CD vs. Larger Models**: Pairing XGrammar with a 1B model beats an unconstrained 3B model on field-level content accuracy (0.986 vs. 0.777), but still exhibits hollow/missing-intent failures; a 3–4B model with XGrammar is the smallest reliable configuration (`raw/research/2020-12-01-constrained-decoding-eliminates-structural-failures-in-small-llms-but-reveals-a.md`).

## Related Pages

- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Constrained Decoding Engines and JSON Schema Coverage](constrained-decoding-engines-and-json-schema-coverage.md)
- [Agent Tool Use, MCP Design, and Code Mode](agent-tool-use-and-mcp.md)
- [Bounded Decision Models vs. Generative LLMs](bounded-decision-models.md)
