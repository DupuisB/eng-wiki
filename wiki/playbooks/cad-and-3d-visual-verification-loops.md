---
topic: CAD and 3D Visual Verification Loops
confidence: high
last_verified: 2026-11-29
sources:
  - raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md
  - raw/research/2024-03-31-query2cad-generating-cad-models-using-natural-language-queries.md
  - raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md
  - raw/research/2020-06-01-blenderalchemy-editing-3d-graphics-with-vision-language-models.md
---

# CAD and 3D Visual Verification Loops

Static code inspection cannot catch 3D geometric, dimensional, or topological defects—**48%** of programmatic CAD errors are structural configuration errors and **18%** are physically implausible configurations (`raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md`). Closing the loop requires separating **compiler error repair** from **multi-view structured visual verification**.

## 1. Two-Loop CAD Execution & Visual Verification (`CADCodeVerify` & `Query2CAD`)
1. **Compiler Error-Refinement Loop ($F_{\text{err}}$)**: Compile `CadQuery`/`FreeCAD` script to STL/STEP; on syntax or kernel traceback, feed the error + code back for up to $N=3$ repair turns (`temp=1` for bug-fixing vs. `temp=0` for generation/refinement). On GPT-3.5 Turbo in `Query2CAD`, **65.4%** of remaining failures were non-executable code even after 3 error iterations (`raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md`, `raw/research/2024-03-31-query2cad-generating-cad-models-using-natural-language-queries.md`).
2. **Multi-View Rendering**: Render **4 orthogonal views** ($0^\circ, 90^\circ, 180^\circ, 270^\circ$) for CAD (`CADCodeVerify`) or $\ge 3$ fixed views including at least one elevated **comprehensive view** covering the full scene (`BlenderGym`) (`raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md`, `raw/research/2025-01-04-blendergym-benchmarking-foundational-model-systems-for-graphics-editing.md`).
3. **Decomposed Yes/No/Unclear QA (`CADCodeVerify`)**: Instead of asking a VLM for free-form visual critique, generate **2–5 binary validation questions** from the prompt, answer each with CoT (`Yes` / `No` / `Unclear` to curb hallucination), filter out `Yes`, and synthesize targeted corrective feedback $F_{\text{ref}}$ for up to **$M=2$ iterations** (gains saturate after 2) (`raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md`).
4. **Stopping Criterion (`Query2CAD`)**: Compute `VQAScore` ($P(\text{"Yes"} \mid \text{isometric\_image}, \text{"Does this figure show \{query\}?"})$ via `Clip-FlanT5-XL`) and halt refinement once $\ge 0.9$ (`raw/research/2024-03-31-query2cad-generating-cad-models-using-natural-language-queries.md`).

## 2. Iterative Search Budget & Evaluator Calibration
- **Depth vs. Breadth Sweet Spot (`BlenderAlchemy`, budget 32)**: Search $8 \times 4$ (ViT-B/32 **84.1**, Photometric **0.050**) or $4 \times 8$ (**81.7**, **0.049**) outperforms extreme breadth ($1 \times 32$, shallow) or extreme depth ($32 \times 1$, over-exploiting bad paths) (`raw/research/2020-06-01-blenderalchemy-editing-3d-graphics-with-vision-language-models.md`).
- **Diminishing Returns on CAD Refinement**: In `Query2CAD`, GPT-4 Turbo improved **53.6% $\to$ 73.2% $\to$ 76.7% $\to$ 76.7%** across $y_0 \to y_3$, with zero gain at $y_3$ (`raw/research/2024-03-31-query2cad-generating-cad-models-using-natural-language-queries.md`).

## Failure Modes & Tensions
- **Unstructured Visual Critique Breaks Compilation (2026-01-31)**: Free-form image+prompt critique (`3D-Premise`) dropped GPT-4 compile rate **96.0% $\to$ 91.0%** (and **-20%** down to **62%** on Hard objects), whereas `CADCodeVerify`'s structured Yes/No/Unclear QA *raised* compile rate to **96.5%** (**+9%** on Hard objects at Refine-1) and improved Point Cloud distance **-7.30%** over `3D-Premise` (**0.127** vs. **0.137**) (`raw/research/2026-01-31-generating-cad-code-with-vision-language-models-for-3d-designs.md`).
- **Descriptive Captioning vs. Actionable Critique (2024-03-31)**: Even when `BLIP2` accurately captioned a rendered CAD view, LLMs struggled to translate descriptive captions into corrective code edits—human feedback specifying *what to fix* outperformed `BLIP2` (`raw/research/2024-03-31-query2cad-generating-cad-models-using-natural-language-queries.md`).

## Related Pages
- [Visual Program Search and Verifier Scaling in 3D Graphics](../concepts/visual-program-search-and-verifier-scaling.md)
- [Parametric CAD Code Generation](../concepts/parametric-cad-code-generation.md)
- [3D and CAD Evaluation Metrics](../concepts/3d-and-cad-evaluation-metrics.md)
- [LLM-as-a-Judge Failure Modes and Receipt Verification](../concepts/llm-as-a-judge-verification.md)
- [Agentic Software Factories and Anti-Slop Engineering](../playbooks/agentic-software-factories.md)
- [Guide: Agentic UI, 3D/CAD, & Visual Verification](../guides/agentic-ui-3d-and-visual-verification.md)
