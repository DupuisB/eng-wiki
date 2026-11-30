---
topic: Humanizing Agent Prose and Writing Style Instructions
confidence: high
last_verified: 2026-11-30
sources:
  - raw/research/2025-07-10-wikipedia-signs-of-ai-writing.md
  - raw/research/2025-09-28-how-well-do-llms-imitate-human-writing-style-thanks-the-paper-is-accepted-for-pu.md
  - raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md
  - raw/research/2026-01-18-github-blader-humanizer-agent-skill-that-removes-signs-of-ai-generated-writing-f.md
  - raw/research/2026-10-08-github-dteirney-vale-agent-prose-ai-slop-linter-for-the-prose-a-coding-agent-wri.md
  - raw/research/2026-06-25-there-are-no-lossless-transformations-of-natural-language-text.md
  - raw/articles/2024-02-14-how-we-use-vale-to-improve-our-documentation-editing-process.md
---

# Humanizing Agent Prose & Writing Style Instructions

## 1. Anchor Style with Exemplars, Not Adjectives
Zero-shot style descriptions (even quantitative profiles of sentence length and punctuation) yield **< 7%** author-style fidelity across Llama, Qwen, and Mixtral; prompting strategy outweighs model size (`raw/research/2025-09-28-how-well-do-llms-imitate-human-writing-style-thanks-the-paper-is-accepted-for-pu.md`).
- **Supply 2–3 voice-anchor paragraphs**: Few-shot exemplars jump style-match accuracy to **91%–100%** (up to **23.5×** zero-shot). `humanizer` operationalizes this by accepting 2–3 paragraphs of the author's own writing so the model mirrors rhythm, punctuation, and deliberate quirks (including em dashes if the author uses them) (`raw/research/2026-01-18-github-blader-humanizer-agent-skill-that-removes-signs-of-ai-generated-writing-f.md`).
- **Use completion framing for co-writing**: Continuing a human-written prefix establishes a stylistic manifold and hits **99.9%** agreement across 4/5 tested models (`raw/research/2025-09-28-how-well-do-llms-imitate-human-writing-style-thanks-the-paper-is-accepted-for-pu.md`).
- **Strip meta-wrappers & decorative formatting**: Open prompts with `"Output only the requested content. No prefaces, disclaimers, or explanations."` and explicitly ban decorative bolding, title-case headers, emojis, and labeled bullet lists when narrative prose is required (`raw/research/2025-09-28-how-well-do-llms-imitate-human-writing-style-thanks-the-paper-is-accepted-for-pu.md`, `raw/research/2026-01-18-github-blader-humanizer-agent-skill-that-removes-signs-of-ai-generated-writing-f.md`).

## 2. Two-Pass Anti-Slop Editing (`humanizer` & LAMP)
Generic self-refinement prompts (`"make it better"`) fail on long-form prose because models lack a rubric for what to cut (`raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md`). Separate **detection** from **rewriting**:
1. **Flag strongest tells first (`humanizer` 26-pattern tiers)**:
   - *Edit on first sight (Tier 1)*: `Not X but Y` escalations, one-line dramatic closers, faux-deep aphorisms (`"At its core..."`), staged run-ups (`"Here's the thing."`), and arguing with unraised objections (`"A tempting approach would be..."`).
   - *Edit only when clustered (`weak alone`)*: Em dashes, stacked qualifiers, hyphenated pairs, passive voice, and curly quotes—preserve them if intentional or present in the voice sample (`raw/research/2026-01-18-github-blader-humanizer-agent-skill-that-removes-signs-of-ai-generated-writing-f.md`).
2. **Focus budget on the rewrite pass**: In LAMP evaluations across **600** expert rankings, automated detection + rewriting (`LLM-edited-full`, rank **1.99**) matched oracle human-span detection + LLM rewriting (`LLM-edited-oracle`, rank **1.99**) and beat raw generation (**2.55**), proving **rewriting quality—not span detection—is the bottleneck** (`raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md`).
3. **Preserve claims & replace vagueness with concrete facts**: Never invent facts, but swap `"serves as"`, `"features"`, `"boasts"` for `"is"` / `"has"`, cut `"seem to [verb]"`, and end sections on the last concrete fact rather than a synthetic summary (`raw/research/2026-01-18-github-blader-humanizer-agent-skill-that-removes-signs-of-ai-generated-writing-f.md`, `raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md`).

## 3. Deterministic Prose Linting in the Agent Loop (`vale-agent-prose`)
System-prompt rules are probabilistic; deterministic linters turn style guides into compiler-like back-pressure (`raw/research/2026-10-08-github-dteirney-vale-agent-prose-ai-slop-linter-for-the-prose-a-coding-agent-wri.md`, `raw/articles/2024-02-14-how-we-use-vale-to-improve-our-documentation-editing-process.md`):
- **Curated rule bundle**: `vale-agent-prose` merges `vale-ai-tells`, `vale-llm-slop`, `Std`, Google, `Harper`, `proselint`, and `write-good`, disables noisy/redundant rules (e.g., E-Prime flagging every `"is"`), delegates spelling to `cspell`, and adds targeted rules:
  - `InanimateVerb`: flags subjects that cannot act taking active verbs (`"The new cache unlocks..."`).
  - `AbstractTriad`: catches three abstract nouns joined by `and` or `or` (`"speed, clarity, or trust"`).
  - `NegDeduction`: flags `"no X, so there's no Y"` cadence.
  - `SourcePath`: warns on hardcoded source paths in comments that renames break.
- **Agent hook wiring**:
  - `PostToolUse` on `Write`/`Edit`: lints only paragraphs/comments touched by the diff and feeds alerts back into context (exits `0` silently if `vale`/`jq` missing so turns never stall).
  - Global `commit-msg` hook (`git >= 2.54.0` via `vale --path=COMMIT_EDITMSG`): blocks slop in commit messages from both humans and agents.
  - `review-alerts` feedback loop: tracks whether alerts persist on subsequent edits in session transcripts (`stderr` JSON lines) to surface false positives and tune `.vale.ini` (`raw/research/2026-10-08-github-dteirney-vale-agent-prose-ai-slop-linter-for-the-prose-a-coding-agent-wri.md`).

## 4. Editorial Ownership & Anti-Workslop Policy
- **No lossless rewrites**: Every AI rephrase alters meaning because the model lacks the author's mental model; **writing is thinking**, so outsourcing tech specs or retrospectives destroys the author's understanding (`raw/research/2026-06-25-there-are-no-lossless-transformations-of-natural-language-text.md`).
- **Author accountability & effort ratio**: Spend more time authoring a document than readers spend consuming it (prevent multiplicative reader tax), stand behind every sentence, and explicitly mark any verbatim AI-generated text (`raw/research/2026-06-25-there-are-no-lossless-transformations-of-natural-language-text.md`).

## Tensions & Trade-offs
- **Two-pass LLM rewriting vs. semantic fidelity (2024–2026)**: Structured `humanizer`/LAMP rewriting wins blind human preference (16/16 wins; rank 2.55 $\to$ 1.99) (`raw/research/2026-01-18-github-blader-humanizer-agent-skill-that-removes-signs-of-ai-generated-writing-f.md`, `raw/research/2015-09-14-can-ai-writing-be-salvaged-mitigating-idiosyncrasies-and-improving-human-ai-alig.md`), yet Alpert notes every LLM transformation is lossy and erodes authorial understanding (`raw/research/2026-06-25-there-are-no-lossless-transformations-of-natural-language-text.md`). Reserve automated de-slopping for low-stakes editorial cleanup and keep human authorship intact for architecture docs and post-mortems.
- **Deterministic linting strictness vs. authentic voice (2026-01, 2026-10)**: Aggressive `vale-agent-prose` rules provide compiler-like back-pressure against slop, but over-broad rules (e.g., E-Prime or unconditional em-dash bans) flatten deliberate human quirks; require `review-alerts` false-positive tuning and voice-sample overrides (`raw/research/2026-10-08-github-dteirney-vale-agent-prose-ai-slop-linter-for-the-prose-a-coding-agent-wri.md`, `raw/research/2026-01-18-github-blader-humanizer-agent-skill-that-removes-signs-of-ai-generated-writing-f.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [AI Prose Tells, Stylometry, and Style Transfer](../concepts/ai-prose-tells-and-style-transfer.md)
- [Docs-as-Code Linting and Code-First Design Systems](../playbooks/docs-as-code-and-design-systems.md)
- [Agent-Native Organization Operations and Provenance](../playbooks/agent-native-org-operations.md)
- [Agentic Software Factories and Anti-Slop Engineering](../playbooks/agentic-software-factories.md)
