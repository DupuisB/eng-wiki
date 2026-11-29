---
topic: Parametric CAD Code Generation
confidence: high
last_verified: 2026-11-29
sources:
  - raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md
  - raw/research/2025-02-25-text-to-cadquery-a-new-paradigm-for-cad-generation-with-scalable-large-model-cap.md
  - raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md
  - raw/research/2024-03-31-query2cad-generating-cad-models-using-natural-language-queries.md
---

# Parametric CAD Code Generation

Generating parametric **Boundary Representation (B-Rep)** CAD directly in Python (`CadQuery` over OpenCASCADE) outperforms quantized 6-command / 256-bin intermediate CAD token sequences (`DeepCAD`, `Text2CAD`) because pretrained LLMs and VLMs already possess strong Python syntax and spatial priors (`raw/research/2025-02-25-text-to-cadquery-a-new-paradigm-for-cad-generation-with-scalable-large-model-cap.md`, `raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md`).

## Core Mechanisms

### 1. Target DSL Selection (`CadQuery` vs. `FreeCAD` vs. `OpenSCAD`)
- **`CadQuery` (OpenCASCADE B-Rep)**: Pure Python, headless, zero GUI dependency, and expresses design intent concisely—making it preferred over verbose `PythonOCC`, GUI-bound `FreeCAD` macros (automated via `PyAutoGUI` in `Query2CAD`), and custom-DSL `OpenSCAD` (`raw/research/2025-02-25-text-to-cadquery-a-new-paradigm-for-cad-generation-with-scalable-large-model-cap.md`, `raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md`, `raw/research/2024-03-31-query2cad-generating-cad-models-using-natural-language-queries.md`).
- **Compiler-Feedback Bootstrapping**: In `Text-to-CadQuery`'s 170K-sample annotation pipeline (annotated via `Gemini 2.0 Flash` in 9 hours for **$170**), feeding subprocess kernel errors back to the generator lifted execution validity from **53% $\to$ 85%** (`raw/research/2025-02-25-text-to-cadquery-a-new-paradigm-for-cad-generation-with-scalable-large-model-cap.md`).

### 2. Image-to-CAD (`CAD-Coder`) & Text-to-CAD Scaling
- **`CAD-Coder` (`Vicuna-13B` + `CLIP-ViT-L-336px`)**: Fine-tuned in two stages (4.5 h projector alignment on 595K CC3M + 5.7 h SFT on 147K `GenCAD-Code` image–CadQuery pairs, avg 611 tokens) to map 2D isometric renders directly to executable `CadQuery` scripts (`raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md`).
- **Pretraining Exposure Matters**: Code-pretrained models (`CodeGPT-small` 124M, `Qwen2.5-3B`, `Gemma-3-1B`, `Mistral-7B`) transfer cleanly to `CadQuery`, whereas `Llama 3` and generic VQA-finetuned `LLaVA-v1.5-13B` (0% VSR) hallucinated or failed basic syntax (`raw/research/2025-02-25-text-to-cadquery-a-new-paradigm-for-cad-generation-with-scalable-large-model-cap.md`, `raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md`).

## Quantitative Benchmarks
- **`Text-to-CadQuery` vs. `Text2CAD Transformer` (363M, 2-day train)**:
  - `CodeGPT-small` (124M, 58 min train): Median CD ($\times 10^3$) **0.234** vs. Text2CAD **0.370**; Gemini Eval **60.28%** vs. **58.80%**.
  - `Qwen2.5-3B` (best overall): Median CD **0.191** (**-48.4%** vs. Text2CAD), Invalid Rate **6.5%**, Gemini Eval **69.30%** (**+10.5 pp**), Volumetric IoU median **0.9868**.
  - `Mistral-7B` (4-bit QLoRA): Lowest open Invalid Rate (**1.32%**), Median CD **0.219**, Gemini Eval **65.38%**.
  - `GPT-4.1 mini` (10K subset): **0%** Invalid Rate (`raw/research/2025-02-25-text-to-cadquery-a-new-paradigm-for-cad-generation-with-scalable-large-model-cap.md`).
- **`CAD-Coder` (`GenCAD-Code` 100-sample test)**: Achieves **100% Valid Syntax Rate (VSR)** and **0.675** $\text{IOU}_{\text{best}}$, outperforming `GPT-4.5` (84% VSR, **0.524**), `GPT-o1` (88%, **0.494**), `Gemini-2.0-Pro` (82%, **0.445**), and `Qwen2.5-VL-72B` (94%, **0.352**) (`raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md`).

## Failure Modes & Tensions
- **SFT Forgetting vs. Pretraining Retention (2014-05-02 [arXiv:2505.14646])**: On `Qwen2.5-Coder-14B`, standard SFT (`LR=2e-5`) achieved 95% VSR / **0.641** $\text{IOU}_{\text{best}}$ but *forgot* `.fillet()` syntax it knew pre-finetuning; halving LR (`1e-5`) preserved `.fillet()` at a **-0.049** $\text{IOU}_{\text{best}}$ cost (`raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md`).
- **OpenCascade Numerical Instability (2025-02-25)**: `threePointArc()` with nearly colinear points at small scales ($\sim 10^{-2}$) throws `GC_MakeArcOfCircle::Value() - no result`; mitigate by scaling sketches up, using `radiusArc()`, or approximating with splines (`raw/research/2025-02-25-text-to-cadquery-a-new-paradigm-for-cad-generation-with-scalable-large-model-cap.md`).
- **Sim-to-Real & Non-Idiomatic Code (2014-05-02 [arXiv:2505.14646])**: Models trained on gray isometric renders underestimate dimensions on real 3D-printed object photos, and command-transpiled datasets emit 4 `.line()` calls instead of idiomatic `.rect()` (`raw/research/2014-05-02-cad-coder-an-open-source-vision-language-model-for-computer-aided-design-code-ge.md`).

## Related Pages
- [CAD and 3D Visual Verification Loops](../playbooks/cad-and-3d-visual-verification-loops.md)
- [3D and CAD Evaluation Metrics](../concepts/3d-and-cad-evaluation-metrics.md)
- [Visual Program Search and Verifier Scaling in 3D Graphics](../concepts/visual-program-search-and-verifier-scaling.md)
- [Synthetic Data Generation for LLM Training and Evaluation](../concepts/synthetic-data-for-llm-training.md)
- [Guide: Agentic UI, 3D/CAD, & Visual Verification](../guides/agentic-ui-3d-and-visual-verification.md)
