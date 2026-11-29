---
topic: Visual Program Search and Verifier Scaling in 3D Graphics
confidence: high
last_verified: 2026-11-29
sources:
  - raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md
  - raw/research/2020-06-01-blenderalchemy-editing-3d-graphics-with-vision-language-models.md
  - raw/research/2026-01-31-3d-gpt-procedural-3d-modeling-with-large-language-models.md
---

# Visual Program Search and Verifier Scaling in 3D Graphics

Small parameter changes in 3D procedural programs (`bpy`, `Infinigen` shader/geometry nodes) cause large, non-linear visual jumps that text-only LLMs cannot predict (`raw/research/2020-06-01-blenderalchemy-editing-3d-graphics-with-vision-language-models.md`). Effective 3D agents frame scene synthesis and editing as **visually-guided tree search** over modular programs, scaling inference-time compute on the **visual verifier** rather than raw generation alone (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).

## Core Mechanisms

### 1. Modular Procedural Decomposition (`3D-GPT` & `BlenderAlchemy`)
- **Per-object node isolation**: `BlenderAlchemy` decomposes scenes into $S_{\text{init}} = F(\{p_0^{(1)}, \dots, p_0^{(k)}\}, S_{\text{base}})$ using an `Infinigen`-style transpiler so program search space stays bounded per material/geometry/lighting script (`raw/research/2020-06-01-blenderalchemy-editing-3d-graphics-with-vision-language-models.md`).
- **3-Agent Procedural Dispatch (`3D-GPT`)**: Separates open-loop procedural generation into (1) **Task Dispatch Agent (TDA)** selecting relevant functions $\hat{\mathcal{F}} \subseteq \mathcal{F}$ to prevent context overload on multi-turn edits, (2) **Conceptualization Agent (CA)** enriching sparse prompts against visual-property checklists $I_j$, and (3) **Modeling Agent (MA)** emitting typed Python calls (`raw/research/2026-01-31-3d-gpt-procedural-3d-modeling-with-large-language-models.md`).

### 2. Visually-Guided Tree Search & Hypothesis Reversion (`BlenderAlchemy`)
- **Visual Imagination**: For abstract prompts (e.g., *"celestial nebula"*), generate a 2D reference image (DALL-E 3) to ground low-level color/roughness comparisons (`raw/research/2020-06-01-blenderalchemy-editing-3d-graphics-with-vision-language-models.md`).
- **Tweak vs. Leap Edits**: A Visual Tree-of-Thoughts generator ($d \times b$, default $4 \times 8$) alternates **Tweak** edits (numerical parameter neighborhoods $\mathcal{N}(p)$) and **Leap** edits (structural node additions like `ColorRamp`/`NoiseTexture`) (`raw/research/2020-06-01-blenderalchemy-editing-3d-graphics-with-vision-language-models.md`).
- **Hypothesis Reversion**: Retain $S_{\text{best}}$ inside every iteration's pairwise tournament pool ($\mathcal{O}(\log b)$ queries) so bad leap batches revert rather than diverge (`raw/research/2020-06-01-blenderalchemy-editing-3d-graphics-with-vision-language-models.md`).

### 3. Inference-Time Verifier Scaling (`BlenderGym` & `VeriRatio`)
- **`ScaledSelect`**: Run a pairwise VLM tournament verifier $k \in \{1, 2, 4, 8, 16, 32, 64\}$ times with shuffled candidate orderings, then select a winner from the $k$ winners (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).
- **Compute allocation (`VeriRatio`)**: Ratio of verification queries to total queries ($k=1, 3, 5 \Rightarrow \text{VeriRatio} = 0.33, 0.62, 0.73$). Under tight budgets ($<30$ queries), exploration (`0.33`) wins; at $30\text{–}100$ queries, `0.62` wins; above $100$ queries, `0.73` ranks #1 (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).

## Quantitative Benchmarks
- **Verifier scaling beats model size (`BlenderGym`)**: Scaling `InternVL2-8B` verifier to $k=64$ outperformed unscaled/lightly scaled `GPT-4o` and `Claude 3.5 Sonnet` across all 3 blend-shape metrics (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).
- **Human vs. SOTA VLM (`BlenderGym`, 245 scenes)**: `GPT-4o` trails 10-user human baselines ($\le 8$ min) sharply on spatial/geometric tasks: Placement CD **11.22** vs. Human **1.532**; Procedural Geometry CD **1.192** vs. Human **0.334** (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).
- **`BlenderAlchemy` ablations ($d \times b = 32$)**: Sweet spots are $8 \times 4$ (ViT-B/32 **84.1**, LPIPS **0.50**) and $4 \times 8$ (**81.7**); removing vision (`27.4 -> 25.7`), reversion (`27.1 -> 25.8`), or tweak (`27.2 -> 26.6`) degrades across edits. Human users preferred BlenderAlchemy over `Paint3D` **73%** of the time (`raw/research/2020-06-01-blenderalchemy-editing-3d-graphics-with-vision-language-models.md`).
- **`3D-GPT` ablations (100 scenes)**: Removing Task Dispatch drops multi-turn CLIP **29.16 $\to$ 22.79**; removing Conceptualization drops CLIP **30.30 $\to$ 21.51** and raises parameter/type failures **4.5×** (**0.8% $\to$ 3.6%**) (`raw/research/2026-01-31-3d-gpt-procedural-3d-modeling-with-large-language-models.md`).

## Tensions & Trade-offs
- **Open-source executability vs. visual quality (2025-01-04)**: Most open-source VLMs failed to emit *any* executable scripts on $>75\%$ of procedural geometry tasks; pairing them with `Llama3.1-8b` as Code Editor lifted completion $>75\%$, though not always improving visual metrics (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).
- **Script-length breakdown (2025-01-04)**: Generators frequently hallucinate visual diffs or emit irrelevant edits on $>80$-line procedural scripts (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).

## Related Pages
- [CAD and 3D Visual Verification Loops](../playbooks/cad-and-3d-visual-verification-loops.md)
- [3D and CAD Evaluation Metrics](../concepts/3d-and-cad-evaluation-metrics.md)
- [Long-Running Agent Harnesses and Multi-Agent Coordination](../concepts/long-running-agent-harnesses.md)
- [LLM-as-a-Judge Failure Modes and Receipt Verification](../concepts/llm-as-a-judge-verification.md)
- [Guide: Agentic UI, 3D/CAD, & Visual Verification](../guides/agentic-ui-3d-and-visual-verification.md)
