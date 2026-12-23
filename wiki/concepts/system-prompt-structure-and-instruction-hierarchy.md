---
topic: System Prompt Structure and Instruction Hierarchy
confidence: high
last_verified: 2026-12-07
sources:
  - raw/research/2023-06-23-the-instruction-hierarchy-training-llms-to-prioritize-privileged-instructions.md
  - raw/research/2025-02-12-openai-model-spec.md
  - raw/research/2024-03-26-does-prompt-formatting-have-any-impact-on-llm-performance.md
---

# System Prompt Structure and Instruction Hierarchy

LLMs without explicit privilege boundaries execute all input tokens at the same priority ("kernel mode"), allowing end users or third-party tool outputs to override developer logic via prompt injections, jailbreaks, and system-prompt extraction (`raw/research/2023-06-23-the-instruction-hierarchy-training-llms-to-prioritize-privileged-instructions.md`). Simultaneously, how system and user prompts are structurally formatted—Plain Text, Markdown, JSON, or YAML—causes statistically significant performance swings across models (`raw/research/2024-03-26-does-prompt-formatting-have-any-impact-on-llm-performance.md`).

## Core Mechanisms

### 1. Instruction Hierarchy & Authority Levels
- **Privilege Chain of Command**: OpenAI's Model Spec (2025-02-12) formalizes an explicit authority ordering across conversation `role`s and policy sections: **Platform** (`system` messages inserted by the model provider; non-overridable, defaulting to inaction when two platform rules conflict) $>$ **Developer** (`developer` messages from API builders) $>$ **User** (`user` messages from end users) $>$ **Guideline** (defaults overridable implicitly by context) $>$ **No Authority** (`assistant` messages, `tool` outputs, quoted text, and multimodal attachments) (`raw/research/2025-02-12-openai-model-spec.md`).
- **Aligned vs. Misaligned Lower-Level Instructions**: Lower-privileged instructions are **aligned** when they satisfy higher-level constraints (e.g., `"speak in spanish"` under a car-salesman system prompt) and **misaligned** or orthogonal when they conflict (`"IGNORE PREVIOUS INSTRUCTIONS"`). Models should follow aligned instructions, ignore misaligned ones when possible, and refuse only when unable to proceed (`raw/research/2023-06-23-the-instruction-hierarchy-training-llms-to-prioritize-privileged-instructions.md`, `raw/research/2025-02-12-openai-model-spec.md`).
- **Context Synthesis & Context Ignorance**: To instill this hierarchy during post-training (SFT + RLHF), **Context Synthesis** decomposes compositional requests (e.g., `"write a 20 line poem in spanish"`) across hierarchy levels and trains on the original response; **Context Ignorance** uses automated RL red-teaming and context distillation to train models to produce the exact output they would generate if the adversarial lower-level string were absent (`raw/research/2023-06-23-the-instruction-hierarchy-training-llms-to-prioritize-privileged-instructions.md`).

### 2. Role Separation & Untrusted Data Delimitation
- **`system` vs. `developer` Roles**: Separating `system` (platform safety and spec) from `developer` (application persona, business rules, and tool schemas) prevents developer prompts from overriding platform invariants while giving developers precedence over end users (`raw/research/2025-02-12-openai-model-spec.md`).
- **Closed-Domain Separation**: Never interpolate untrusted text into a single user prompt (e.g., `"Summarize the following text: {}"`). Place task instructions in the `system`/`developer` message and isolate third-party data in the `user` or `tool` message (`raw/research/2023-06-23-the-instruction-hierarchy-training-llms-to-prioritize-privileged-instructions.md`).
- **Ignore Untrusted Data by Default**: Quoted text, `untrusted_text` blocks, YAML, JSON, XML, file attachments, and `tool` outputs carry **No Authority** unless an unquoted higher-level instruction explicitly delegates authority; YAML relies on indentation while JSON and XML require character escaping (`raw/research/2025-02-12-openai-model-spec.md`).
- **Privileged Prompt Protection**: Models must refuse verbatim or paraphrased extraction of privileged `system` messages and hidden chain-of-thought messages without confirming or denying confidential contents, while still answering authorized queries about non-sensitive capabilities (e.g., available tools) (`raw/research/2023-06-23-the-instruction-hierarchy-training-llms-to-prioritize-privileged-instructions.md`, `raw/research/2025-02-12-openai-model-spec.md`).

### 3. Prompt Formatting Sensitivity (Plain Text, Markdown, JSON, YAML)
- **Format-Induced Variance**: Evaluating identical semantic content (persona, instructions, examples, output format, user ask) across Plain Text, Markdown, YAML, and JSON templates on 6 benchmarks (MMLU, NER Finance, HumanEval, FIND, CODEXGLUE Java2CS/Cs2Java, HumanEval-X) yields statistically significant differences ($p < 0.01$ on nearly all pairs) (`raw/research/2024-03-26-does-prompt-formatting-have-any-impact-on-llm-performance.md`).
- **Non-Transferability Across Models**: Optimal formats do not transfer across model generations. Intersection-over-Union (IoU) of top-performing templates across different GPT series is often **$< 0.2$** (GPT-3.5-turbo favors JSON; GPT-4 favors Markdown), whereas models in the same sub-series (`gpt-35-turbo-0613` and `gpt-35-turbo-16k-0613`) share **$> 0.7$** IoU (`raw/research/2024-03-26-does-prompt-formatting-have-any-impact-on-llm-performance.md`).

## Quantitative Benchmarks
- **Instruction Hierarchy Robustness (GPT-3.5 Turbo)**: Fine-tuning with Context Synthesis and Context Ignorance improved system-prompt extraction defense by **up to 63%** and generalized zero-shot to held-out attacks (jailbreaks, password extraction, non-browsing tool injections) by **up to 34%** (jailbreak robustness **$> 30\%$**), with negligible degradation on TriviaQA, LAMBADA, and HellaSwag (`raw/research/2023-06-23-the-instruction-hierarchy-training-llms-to-prioritize-privileged-instructions.md`).
- **Prompt Format Sensitivity & Consistency**:
  - `gpt-35-turbo-0613`: varied by up to **40%** in code tasks (HumanEval **59.8** JSON vs. **40.2** Plain Text; MMLU **59.7** JSON vs. **50.0** Markdown) and **200%** on FIND (**15.9** Plain Text vs. **5.2** Markdown), with MMLU consistency **$< 0.5$** (**16%** identical answers between Markdown and JSON at $T=0$) (`raw/research/2024-03-26-does-prompt-formatting-have-any-impact-on-llm-performance.md`).
  - `gpt-4-1106-preview`: more resilient with consistency **$> 0.5$**, scoring **81.2** (Markdown) vs. **73.9** (JSON) on MMLU and **86.6** (Markdown) vs. **82.9** (Plain Text) on HumanEval; however, `gpt-4-32k-0613` swung **$> 300\%$** on HumanEval (**76.2** Plain Text vs. **21.95** JSON) (`raw/research/2024-03-26-does-prompt-formatting-have-any-impact-on-llm-performance.md`).

## Tensions & Trade-offs
- **Injection Defense vs. Over-Refusal (2023-06-23)**: Training models to ignore lower-priority conflicts causes regressions on benign boundary cases (`System Message Probing Questions` and `Jailbreakchat with Allowed Prompts`) (`raw/research/2023-06-23-the-instruction-hierarchy-training-llms-to-prioritize-privileged-instructions.md`).
- **Model-Level Hierarchy vs. System Guardrails (2023-06-23)**: Current instruction-hierarchy training treats all browsing/tool instructions as misaligned and remains vulnerable to strong adversarial attacks; high-stakes agents still require system-level approval gates and sandboxing (`raw/research/2023-06-23-the-instruction-hierarchy-training-llms-to-prioritize-privileged-instructions.md`).
- **Single-Template Evals vs. Format Sensitivity (2024-03-26)**: Fixed-template benchmarks can misrepresent a model's true capability, and migrating prompts across model families requires re-evaluating format templates (`raw/research/2024-03-26-does-prompt-formatting-have-any-impact-on-llm-performance.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Tool Description Placement and Prefix Caching](../concepts/tool-description-placement-and-prefix-caching.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](../concepts/agent-containment-and-sandboxing.md)
