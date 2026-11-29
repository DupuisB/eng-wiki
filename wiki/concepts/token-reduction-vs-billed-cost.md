---
topic: Token Reduction vs. Billed Cost in Coding Agents
confidence: medium
last_verified: 2026-11-29
sources:
  - raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md
---

# Token Reduction vs. Billed Cost in Coding Agents

Cutting raw tool-output tokens does **not** linearly reduce provider-billed API cost. In PointFive Labs' **5,493-run** empirical study (authoritative campaign: **2,908 runs**, 2,848 analyzed across 103 tasks, 7 repos, and 3 Claude 4.5–5 models), compressing tool outputs by **38.4%** *increased* end-to-end billed cost by **+6.8%** because prompt caching already discounts repeated context **10×** while missing information triggers extra diagnosis and re-retrieval turns (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).

## Core Mechanisms

### 1. Four-Component Billed Cost Model & $\mathrm{CPS}$
- **Billed cost equation**: $\widehat{C} = \frac{1}{10^6}(T_{\text{unc}} p_{\text{in}} + T_{\text{cw}} \mu_w p_{\text{in}} + T_{\text{cr}} \mu_r p_{\text{in}} + T_{\text{out}} p_{\text{out}})$, calibrated with 5-minute TTL prompt-cache multipliers **$\mu_w = 1.25$** (cache write) and **$\mu_r = 0.1$** (cache read), reproducing individual runs within **0.0–0.9%** median residual (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).
- **Marginal turn-position cost**: A tool-output token added at turn $t$ costs $C_{\text{tool-token},t} = (\mu_w + N_{\text{future reads},t} \cdot \mu_r) p_{\text{in}}$ ($1.60\,p_{\text{in}}$ at turn 1 vs. $1.25\,p_{\text{in}}$ on the final turn across a 4.46-turn mean), whereas generated output costs $p_{\text{out}} = 5\,p_{\text{in}}$ (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).
- **Cost per Successful Execution ($\mathrm{CPS}$)**: $\mathrm{CPS}_a = \sum_{r \in R_a} C_r / |S_a|$ keeps failed runs in the numerator so cheap failures do not masquerade as savings (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).

### 2. Empirical Cost Composition & Addressable Surface
- **Actual bill shares (2,848 runs)**: Cache write (**44.3%**) + cache read (**35.4%**) account for **~80% of billed spend** (~87% of reconstructed cost), followed by generated output (**10.4%**), unattributed thinking/residual (**8.7%**), and uncached input (**1.3%**). Mean run: ~117K cache-read tokens, ~12K cache-write tokens, ~715 output tokens (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).
- **Non-addressable harness floor**: In single-prompt runs, the harness base (**74.7%**) plus hidden thinking/residual (**19.4%**) leave **94.0% non-addressable**. All user-modifiable surfaces sum to **6.0%** (tool outputs **3.3%**, tool args **1.4%**, retrieved files **0.8%**, history **0.5%**), capping practical visible-token compression at **~5%** (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).
- **Multi-turn interactive caveat**: Across 41 interactive developer sessions (3,991 requests), framework base drops to ~8% of input tokens and accessible surface rises to ~30% of modeled cost, lifting the unmeasured upper bound to ~9% (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).

### 3. Trajectory & Phase-Shift Decoupling
- **Downstream phase penalty**: Across 13,620 turns, retrieval (~35%) and diagnosis (~24%) dominate generated tokens. Aggressive ML compression (`RTK-ML`) trimmed retrieval by **-1.96%** but incurred **4× larger downstream increases** in diagnosis (**+4.83%**), implementation (**+7.87%**), and testing/debug (**+10.94%**), delaying first edits by **+0.94 turns** and adding **+0.32** post-edit retrieval re-entries per run (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).
- **L1–L8 Evidence Taxonomy**: Valid economic efficiency claims require **L5–L8** metrics (task success, provider-billed cost, $\mathrm{CPS}$, trajectory analysis) rather than L1–L2 component compression ratios (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).

## Quantitative Benchmarks
- **Claude Code paired arms (712 tasks/arm)**:
  - **Baseline**: 96.2% success (685/712), 4.46 turns, $\mathrm{CPS} = 1.000$.
  - **RTK v0.44.1** (deterministic CLI proxy): 96.4% success, 4.32 turns, **-2.7%** cost ([-5.6, -0.1]; holdout -2.3% n.s.), $\mathrm{CPS} = \mathbf{0.968}$.
  - **RTK-ML** (9-stage retrieval/AST/embedding filter): 97.5% success, 4.69 turns, cut raw tool-output tokens **5.62M $\to$ 3.46M (-38.4%)**, yet **increased billed cost +6.8%** ([+2.8, +11.3]), $\mathrm{CPS} = \mathbf{1.051}$ (per-task correlation $r = 0.154$).
  - **Headroom v0.27.0** (API proxy): 97.8% success, **+48.4%** cost (Opus 4.8 $\mathrm{CPS} = \mathbf{1.673}$) from early-phase cache-read inflation (+180K/run).
- **Compression failure modes & fixes**:
  - *Shell-pipeline breakage*: Ranked summaries broke `grep | cut | sort | uniq -c` (4/4 failures); fixed by a `stdout-consumer` guard skipping ranking when stdout feeds a pipe/redirect.
  - *Edit-anchor corruption*: Stripping byte-exact spans on ContextBench-Go (40 rows) cut tokens **-73%** but collapsed `SEARCH/REPLACE` patch apply **27/40 $\to$ 15/40** and resolves **2/40 $\to$ 1/40**; byte-exact $\pm 30$-line grounding lifted apply **31% $\to$ 83%** (still trailing raw **90%** at **2.08×** cost per solve).
  - *Structural retrieval (`ast-grep` vs. `ripgrep`)*: `ast-grep` raised component precision **0.66 $\to$ 0.995** (**0.44 $\to$ 0.99** on point-defs), awaiting E2E validation (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).

## Tensions & Trade-offs
- **Cross-harness sign reversal (2026-06-01)**: On Codex CLI (40 tasks), the same Headroom proxy yielded **-12.49% reconstructed cost** (39/40 equal success) with zero compressor activity, but at **+238.52% wall time (3.4× slower)**—showing harness caching and latency interactions flip cost outcomes (`raw/research/2026-06-01-token-reduction-is-not-cost-reduction-an-empirical-study-of-end-to-end-efficienc.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Agent Tool Use, MCP Design, and Code Mode](../concepts/agent-tool-use-and-mcp.md)
- [Local AI Inference, Model Economics, and Architectures](../concepts/local-ai-and-frontier-model-economics.md)
- [Agent Context Engineering, Memory, and Skills](../concepts/agent-context-engineering-and-skills.md)
- [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md)
