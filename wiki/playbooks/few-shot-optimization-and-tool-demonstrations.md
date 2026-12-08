---
topic: Few-Shot Optimization and Tool-Calling Demonstrations
confidence: high
last_verified: 2026-12-07
sources:
  - raw/research/2024-06-17-optimizing-instructions-and-demonstrations-for-multi-stage-language-model-progra.md
  - raw/research/2024-07-24-few-shot-prompting-to-improve-tool-calling-performance.md
  - raw/research/2024-08-01-deepseek-r1-incentivizing-reasoning-capability-in-llms-via-reinforcement-learnin.md
  - raw/research/2025-07-01-exploring-the-role-of-diversity-in-example-selection-for-in-context-learning.md
  - raw/research/2005-01-01-calibrate-before-use-improving-few-shot-performance-of-language-models.md
---

# Few-Shot Optimization and Tool-Calling Demonstrations

Hand-tuning demonstrations across multi-stage agent pipelines fails to scale because module-level labels are unavailable and prompt formatting interacts strongly with model family. Production systems combine automated joint prompt optimization (`MIPRO`), dynamic semantic retrieval with structured message turns for tool calling, and explicit rules for when to drop few-shot examples altogether.

## 1. Joint Instruction + Demonstration Optimization (`MIPRO` / DSPy)
Multi-stage LM programs chain modular calls where credit assignment is indirect—there are no intermediate gradients or module-level ground-truth labels (`raw/research/2024-06-17-optimizing-instructions-and-demonstrations-for-multi-stage-language-model-progra.md`). `MIPRO` (released in DSPy) solves this by factorizing optimization into each module's free-form instructions and bootstrapped few-shot demonstrations:
1. **Program- and data-aware proposals**: Generate candidate instructions grounded in the program's control flow and training data characteristics.
2. **Stochastic mini-batch surrogate evaluation**: Evaluate instruction + demonstration combinations on mini-batches to fit a surrogate model of the downstream metric without full-dataset sweeps on every candidate.
3. **Meta-optimization**: Refine how the proposer LM constructs future instruction candidates over optimization rounds (`raw/research/2024-06-17-optimizing-instructions-and-demonstrations-for-multi-stage-language-model-progra.md`).

- **Benchmark**: On Llama-3-8B, `MIPRO` outperforms baseline optimizers on **5 of 7** diverse multi-stage LM programs by up to **+13% accuracy** (`raw/research/2024-06-17-optimizing-instructions-and-demonstrations-for-multi-stage-language-model-progra.md`).

## 2. Tool-Calling Few-Shot Architecture (LangChain Benchmarks)
LangChain evaluated few-shot techniques across OpenAI and Anthropic models on two tool-use suites (`raw/research/2024-07-24-few-shot-prompting-to-improve-tool-calling-performance.md`):
- **Query Analysis** (single-call routing across `DocQuery` / `BlogQuery` search indexes; 13 hand-crafted examples).
- **Multiverse Math** (multi-turn ReAct trajectories with altered math tools such as an identity `negate` function to test instruction adherence over parametric priors; 9 trajectory examples).

### Operational Patterns
1. **Use alternating message turns, not system-prompt strings**: Pass each demonstration as an alternating sequence of `user`, `assistant` (`tool_calls`), and `tool` messages between the system prompt and the live user query—rather than serializing examples into a single ChatML string inside the system prompt (`raw/research/2024-07-24-few-shot-prompting-to-improve-tool-calling-performance.md`).
   - On **Multiverse Math**, Claude 3 Haiku jumps from **11%** (zero-shot) to **75%** with $k = 3$ message-turn examples (matching zero-shot Claude 3.5 Sonnet and GPT-4o), whereas string-formatted examples in the system prompt produce little or no improvement on Claude 3 (`raw/research/2024-07-24-few-shot-prompting-to-improve-tool-calling-performance.md`).
2. **Retrieve $k = 3$ semantically similar examples dynamically**: On Query Analysis, selecting $k = 3$ examples by semantic similarity to the incoming question beats $k = 3$ static examples and matches or beats stuffing all **13** examples—raising Claude 3 Sonnet from **16%** (zero-shot) to **52%** (`raw/research/2024-07-24-few-shot-prompting-to-improve-tool-calling-performance.md`).
3. **Cap example count at diminishing returns**: On Multiverse Math, $k = 3$ message examples achieve performance comparable to all $k = 9$ trajectories (`raw/research/2024-07-24-few-shot-prompting-to-improve-tool-calling-performance.md`).
4. **Include corrective trajectories when overriding model priors**: Five of the 9 Multiverse Math examples were recorded by prodding a zero-shot Claude Sonnet agent after it called a tool correctly (`negate(-100) -> -100`) yet ignored the output in favor of innate math priors (`"So the answer is 100."`), demonstrating how correction turns teach strict tool-output grounding (`raw/research/2024-07-24-few-shot-prompting-to-improve-tool-calling-performance.md`).

## 3. Decision Rules: When to Use vs. Omit Few-Shot Examples
- **Use dynamic few-shot messages ($k = 3$–$7$)** when:
  - Routing tools with nuanced domain boundaries or non-standard semantics (`raw/research/2024-07-24-few-shot-prompting-to-improve-tool-calling-performance.md`).
  - Anchoring writing voice or output structure (2–3 voice-anchor paragraphs lift style fidelity from `<7%` to `91%–100%`; see [Humanizing Agent Prose and Writing Style Instructions](../playbooks/humanizing-agent-prose-and-style-guides.md)).
  - Inputs span diverse topics on 7B–8B+ models—rerank a $3k$ candidate pool with `MMR` ($\alpha \ge 0.5, k \ge 7$) to avoid topical redundancy (`raw/research/2025-07-01-exploring-the-role-of-diversity-in-example-selection-for-in-context-learning.md`).
- **Omit few-shot CoT examples (use zero-shot)** when:
  - Prompting RL-trained reasoning models such as DeepSeek-R1: few-shot CoT consistently degrades accuracy, so specify the problem and required output format directly in zero-shot (`raw/research/2024-08-01-deepseek-r1-incentivizing-reasoning-capability-in-llms-via-reinforcement-learnin.md`). (Reserve few-shot long-CoT prompting for offline cold-start SFT data collection prior to RL.)
- **Guard classification/extraction prompts against label bias**: Balance class counts, avoid placing one class at the end of the prompt (recency bias), or apply Contextual Calibration (`raw/research/2005-01-01-calibrate-before-use-improving-few-shot-performance-of-language-models.md`).

## Tensions & Trade-offs
- **Model-family sensitivity to few-shot formatting (2024-07)**: Anthropic Claude 3 models gain dramatically from message-formatted tool examples (Haiku 11% $\to$ 75%, Sonnet 16% $\to$ 52%) while stalling on ChatML system-prompt strings, whereas OpenAI models show much smaller gains from few-shotting overall—requiring model-specific evals rather than one-size-fits-all templates (`raw/research/2024-07-24-few-shot-prompting-to-improve-tool-calling-performance.md`).
- **First-pass vs. self-correcting trajectories (2024-07)**: Including user-corrected trajectories in Multiverse Math helped overcome parametric math priors, but whether first-pass-clean or error-and-correction trajectories generalize better across broader agentic workloads remains an open empirical question (`raw/research/2024-07-24-few-shot-prompting-to-improve-tool-calling-performance.md`).
- **Joint optimization vs. zero-shot reasoning models (2024-06 vs. 2025-01)**: Automated demonstration + instruction search (`MIPRO`) boosts multi-stage standard-LLM pipelines by up to +13% (`raw/research/2024-06-17-optimizing-instructions-and-demonstrations-for-multi-stage-language-model-progra.md`), whereas RL-trained reasoning models penalize few-shot CoT examples at inference time (`raw/research/2024-08-01-deepseek-r1-incentivizing-reasoning-capability-in-llms-via-reinforcement-learnin.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Few-Shot Example Selection, Ordering, and Calibration](../concepts/few-shot-example-selection-and-ordering.md)
- [Agent Tool Use, MCP Design, and Code Mode](../concepts/agent-tool-use-and-mcp.md)
- [Humanizing Agent Prose and Writing Style Instructions](../playbooks/humanizing-agent-prose-and-style-guides.md)
