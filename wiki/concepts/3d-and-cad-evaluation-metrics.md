---
topic: 3D and CAD Evaluation Metrics
confidence: high
last_verified: 2026-11-29
sources:
  - raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md
  - raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md
  - raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md
  - raw/research/2025-02-25-text-to-cadquery-a-new-paradigm-for-cad-generation-with-scalable-large-model-cap.md
---

# 3D and CAD Evaluation Metrics

Evaluating 3D and CAD agents requires combining **executability** (`VSR`/`IR`), **canonicalized geometric distance** (`IOU_best`, Chamfer, Hausdorff), **multi-view perceptual metrics** (`PL`, `N-CLIP`), and **human/VLM alignment**—because every automated metric has severe topological or physical blind spots (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`, `raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md`).

## Core Metrics & Benchmarks

### 1. Executability & Geometric Distance
- **Valid Syntax Rate (`VSR`) / Invalid Rate (`IR`)**: Fraction of generated scripts that compile cleanly to a valid B-Rep solid or mesh (`CAD-Coder` **100% VSR**; `GPT-4.1 mini` **0% IR** vs. `Mistral-7B` LoRA **1.32% IR** and `Qwen2.5-3B` **6.5% IR**) (`raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md`, `raw/research/2025-02-25-text-to-cadquery-a-new-paradigm-for-cad-generation-with-scalable-large-model-cap.md`).
- **ICP-Aligned Unit-Cube Metrics (`CADPrompt`, 200 objects)**: Iterative Closest Point (ICP) alignment followed by **IoGT** (`0.944`), **Point Cloud distance** (`0.127`), and **Hausdorff distance** (`0.419`) (`raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md`).
- **Inertia-Normalized `IOU_best` (`CAD-Coder`)**: Normalizes solids by centroid $\bar{\mathbf{x}}$ and RMS radius of gyration $\sqrt{\text{tr}(\mathbf{I}) / (2 \cdot \text{Vol}(\Omega))}$ (optimal under orthogonal Procrustes), then tests all 4 valid $SO(3)$ principal-axis alignments and takes max volumetric IoU—eliminating arbitrary pose/scale ambiguity (`raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md`).

### 2. Multi-View Scene & Benchmark Suites
- **Render-space metrics (`BlenderGym`, 245 scenes)**: Photometric Loss (**PL**), Negative CLIP (**N-CLIP**), and 3D Chamfer Distance (**CD**) across all fixed camera views (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).
- **Core datasets**: `BlenderGym` (245 Blender editing pairs), `CADPrompt` (200 DeepCAD prompts + expert CadQuery), `GenCAD-Code` (163,671 image–CadQuery pairs), and `Text-to-CadQuery` (170K text–CadQuery annotations) (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`, `raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md`, `raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md`, `raw/research/2025-02-25-text-to-cadquery-a-new-paradigm-for-cad-generation-with-scalable-large-model-cap.md`).

## Failure Modes & Tensions
- **Topological & Physical Blind Spots (2025-01-04, 2026-01-31)**: Point Cloud and Hausdorff distances miss detached-part defects (e.g., desk legs floating beneath a tabletop still score low PC distance), while PL/N-CLIP/CD miss physical plausibility (e.g., objects clipping through containers) (`raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md`, `raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).
- **Task-Scale Distortion & VLM Position Bias (2025-01-04)**: `BlenderGym` exhibits task-dependent metric scale distortion ($10^{-3}$ for blend shapes/placement vs. $10^{-2}$ for geometry/material/lighting). Meanwhile, pairwise VLM evaluators exhibit strong position bias (e.g., `Qwen2-VL-7B` systematically favors the second candidate regardless of permutation), and 7,950 human judgments show humans still have significantly higher inter-rater alignment than frontier VLMs (`raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).

## Related Pages
- [Visual Program Search and Verifier Scaling in 3D Graphics](../concepts/visual-program-search-and-verifier-scaling.md)
- [Parametric CAD Code Generation](../concepts/parametric-cad-code-generation.md)
- [CAD and 3D Visual Verification Loops](../playbooks/cad-and-3d-visual-verification-loops.md)
- [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md)
- [Guide: Agentic UI, 3D/CAD, & Visual Verification](../guides/agentic-ui-3d-and-visual-verification.md)
