---
topic: Agentic Property-Based Testing and Solver Loops
confidence: high
last_verified: 2026-12-05
sources:
  - raw/research/2025-10-10-agentic-property-based-testing-finding-bugs-across-the-python-ecosystem.md
  - raw/research/2026-01-14-finding-bugs-with-claude-and-property-based-testing.md
  - raw/research/2026-01-31-use-property-based-testing-to-bridge-llm-code-generation-and-validationthanks-1t.md
---

# Agentic Property-Based Testing and Solver Loops

## Core Mechanisms

### 1. Autonomous Property Discovery and Bug-Finding (`agentic-pbt`)
Example-based unit tests suffer from correlated blind spots: if a developer forgets an edge case in the implementation, they rarely write an example test for it (`raw/research/2026-01-14-finding-bugs-with-claude-and-property-based-testing.md`). Property-based testing (PBT) shifts the oracle to general invariants (e.g., round-trip serialization, ordering preservation, positive-only distribution samples) and lets a fuzzer-like framework such as Hypothesis search for counterexamples (`raw/research/2026-01-14-finding-bugs-with-claude-and-property-based-testing.md`).

The Anthropic/MATS `agentic-pbt` Claude Code command automates this loop over an existing module or function (`raw/research/2026-01-14-finding-bugs-with-claude-and-property-based-testing.md`):
1. **Context grounded reading**: Read source, type annotations, docstrings, comments, and callers.
2. **Property proposal & Hypothesis synthesis**: Propose function-specific and cross-function properties grounded in explicit documentation and usage (`raw/research/2025-10-10-agentic-property-based-testing-finding-bugs-across-the-python-ecosystem.md`).
3. **Self-reflection filter**: Execute tests and inspect both failures (is it a true bug or a flawed test?) and passes (is the test trivial, e.g., wrapping the body in a broad `try-except`?).
4. **Priority ranking**: Score candidate bug reports on a 15-point rubric (or run a secondary evaluation agent) before surfacing reports to maintainers (`raw/research/2026-01-14-finding-bugs-with-claude-and-property-based-testing.md`).

### 2. Dual-Agent Code Generation + PBT (`Property-Generated Solver`)
Using an LLM to generate both code and example-based input-output tests creates a **"cycle of self-deception"**: both share the same misunderstandings and predicting exact test oracles is often harder than generating the code (`raw/research/2026-01-31-use-property-based-testing-to-bridge-llm-code-generation-and-validationthanks-1t.md`). *Property-Generated Solver* (PGS) decouples generation from validation across two agents (`raw/research/2026-01-31-use-property-based-testing-to-bridge-llm-code-generation-and-validationthanks-1t.md`):
- **Tester**: Derives abstract properties $\mathcal{P}$ from the spec $Q$, compiles executable checks $C_{\mathcal{P}}$, and filters each check against public tests $\bm{T}_v$ for **soundness** (passes known good $(I_i, O_i)$) and **sensitivity** (rejects known erroneous outputs $O_i^{\text{err}}$).
- **Generator**: Instruments candidate code $C$ with assertions ($C'$), runs synthesized PBT inputs, and receives minimal failing counterexamples.
- **Delta-debugging feedback selection**: Rather than feeding complex, high-coverage failing inputs that cause "lost in the middle" reasoning failures, PGS selects **minimized error-inducing inputs** to pinpoint the fault unambiguously (`raw/research/2026-01-31-use-property-based-testing-to-bridge-llm-code-generation-and-validationthanks-1t.md`).

## Quantitative Benchmarks
- **PyPI bug-finding (`agentic-pbt` across 100 popular Python packages)**: Out of 984 generated reports, manual review of 50 found **56% valid bugs** and **32% reportable bugs**; after applying the 15-point ranking rubric with Opus 4.1, **86% of the top 21 reports were valid** and **81% were reportable** (`raw/research/2025-10-10-agentic-property-based-testing-finding-bugs-across-the-python-ecosystem.md`, `raw/research/2026-01-14-finding-bugs-with-claude-and-property-based-testing.md`).
- **Upstream merged patches**: Reported 5 bugs (4 with patches), with **3 merged** (`numpy.random.wald` catastrophic cancellation reduced relative error by nearly 10 orders of magnitude; `aws-lambda-powertools` `slice_dictionary()` iterator bug; `tokenizers` `calculate_label_colors()` missing parenthesis) (`raw/research/2026-01-14-finding-bugs-with-claude-and-property-based-testing.md`).
- **PGS code generation (`HumanEval`, `MBPP`, `LiveCodeBench`)**: Achieved **23.1%–37.3% relative `pass@1` gains** over established LLM TDD refinement methods on challenging problems (`raw/research/2026-01-31-use-property-based-testing-to-bridge-llm-code-generation-and-validationthanks-1t.md`).

## Tensions & Trade-offs
- **Implicit domain semantics vs. false positives (2026-01-14)**: Agents struggle when intended behavior relies on unstated domain conventions—for example, `python-dateutil`'s `easter()` returning a non-Sunday under the Julian calendar was intentional, leading to an invalid issue report (`raw/research/2026-01-14-finding-bugs-with-claude-and-property-based-testing.md`). High-precision maintainer triage required ~1 hour per bug across 3 human reviewers (`raw/research/2026-01-14-finding-bugs-with-claude-and-property-based-testing.md`).
- **High-coverage vs. minimal counterexamples (2026-01-31)**: Traditional testing prioritizes maximum coverage, but long execution traces overwhelm LLM refinement; minimized counterexamples give stronger repair signals (`raw/research/2026-01-31-use-property-based-testing-to-bridge-llm-code-generation-and-validationthanks-1t.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Agentic Software Factories and Anti-Slop Engineering](../playbooks/agentic-software-factories.md)
- [LLM-Scaled Formal Verification and Proof Synthesis](../concepts/llm-formal-verification-and-proof-synthesis.md)
