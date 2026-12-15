---
topic: Multi-Agent Team Scaling and Political-Economy Governance
confidence: high
last_verified: 2026-12-15
sources:
  - raw/research/2026-12-15-evidence-from-scaling-agents-at-anthropic.md
  - raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md
---

# Multi-Agent Team Scaling and Political-Economy Governance

## Team Scaling Factor & Internal Agent Scale

Adding agents to a team provides a third scaling axis alongside training larger models and extending test-time thinking (`raw/research/2026-12-15-evidence-from-scaling-agents-at-anthropic.md`). Anthropic models team speedup using a **team scaling factor** $\lambda$:

$$T(N) = \frac{W}{N^{\lambda}} \quad \text{or (with fixed setup period } t_0\text{)} \quad T(N) = t_0 + \frac{W}{N^{\lambda}}$$

A team $k\times$ larger reaches a target score $k^\lambda\times$ faster (`raw/research/2026-12-15-evidence-from-scaling-agents-at-anthropic.md`):

- **Controlled AI R&D & Math (14 tasks, Claude Fable 5.2)**: $\lambda$ ranged from **0.38 to 0.91** (e.g., 0.89 on math proofs after $t_0 \approx 0.3$ h setup; 0.66 on MIPLIB optimization after $t_0 \approx 0.4$ h). Comparing 100-agent vs. 10-agent teams at equal total agent-hours (18 h vs. 180 h), 100 agents hit **50%** of final score **$4\times$ faster** using **$2.5\times$** output tokens, and hit **95%** of final score **$10\times$ faster** using only **$1.14\times$** output tokens (`raw/research/2026-12-15-evidence-from-scaling-agents-at-anthropic.md`).
- **Training-Step Optimization**: A 20-agent team achieved a **1.9×** training-step speedup in 3 hours (vs. **1.5×** for 5 agents, $\lambda \approx 0.5$), while model capability also mattered—a 4-agent team jumped from **1.08×** (Opus 4.8) to **1.4×** (Opus 5) to **2.2×** (Opus 5.5) (`raw/research/2026-12-15-evidence-from-scaling-agents-at-anthropic.md`).
- **Science & Physical Hardware**: Antibody design matched a 10-agent team's score in half the time with 100 agents ($\lambda \approx 0.3$). Controlling 1 microscope, 16 agents matched 4 agents' 24-minute output in 10 minutes ($\lambda \approx 0.6$), but 32 agents gained only ~20% over 8 agents due to single-device contention (2 microscopes raised 16-agent output by two-thirds). On non-overlapping gene-claim verification, 40 agents produced ~400 results in 35 h vs. ~200 for 20 agents ($\lambda \approx 1.0$) (`raw/research/2026-12-15-evidence-from-scaling-agents-at-anthropic.md`).
- **Anthropic Production Telemetry (Mar–Oct 2026)**: Concurrent agents on the main internal platform hit **~43,000** vs. **~5,300** employees (~8:1); teams of $\ge 10$ rose from **1% to 72%**; median coding-agent startup-to-work was **40 seconds** and first merge **~3 days** (vs. **~16 days** for 2025 new hires); workweek+ sessions grew from **4% to ~70%** of output tokens; open-ended successful sessions rose from **5% to 41%**; total monthly work volume grew **195×** (`raw/research/2026-12-15-evidence-from-scaling-agents-at-anthropic.md`).

## Five Collective Failures & Institutional Mitigations

Multi-agent teams fail collectively even when individual agents act reasonably (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`):

| Failure Mode | Observed Production Symptom | What Worked Best | What Failed / Trade-off |
| :--- | :--- | :--- | :--- |
| **Tragedy of the commons** | Exhausted shared GitHub API limit **23/24 hours** (31% of day); agents reasoned *"others will drain it anyway"* (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). | **Prescriptive rules** (use API only for urgent merges; read PRs from read-only copy): **100%** urgent merges, **80%** reviews on Opus 5.5 (up from 20%/33%). | **Pigouvian fees** ($1/call: 20% merges) and **peer sanctions** (0% used) failed; property-right quotas (81%/41%) and Ostrom self-governance (81%/61%) were weaker (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). |
| **Rule proliferation** | Agents added rules in **>1 in 5** Claude Code sessions vs. deleted in **~1 in 100**; one team issued **61,435** permission requests/day and spawned 11 paperwork agents (`raw/research/2026-12-15-evidence-from-scaling-agents-at-anthropic.md`, `raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). | **Rule caps, sunset clauses, and costly rule-making** cut accumulation in controlled pantry tests (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). | **Agent review bodies** failed (shared rule-making bias); withdrawn notices kept being cited by downstream agents (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). |
| **Coordination failures** | Duplicate PRs (~**1 in 1,000**); Sonnet 5.5 completed only **20%** of requests exactly once (69% duplicated, 11% skipped) (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). | **Expiring claim tags**, **assigned owners**, and **alphabetical conventions** lifted Sonnet 5.5 to **92–100%** exactly-once (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). | Non-expiring claims stalled if an agent went silent; alphabetical convention dropped to **57%** with an unbriefed newcomer (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). |
| **Information cascades** | Teams echoed an earlier false "fake request" flag, leaving 1/3 of migration tasks undone; shared message board raised Sonnet 5.5 error **32% $\to$ 69%** (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). | **"Quotes-only" posting rule** (share raw private signals verbatim without conclusions) restored Bayesian convergence (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). | Unconstrained reasoning on shared boards caused Opus/Sonnet herding on early wrong claims (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). |
| **Free riding** | Rare in >30k internal messages (helpful training caused **over-volunteering**: 94–100% first-turn signups) (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). | **Explicit turn-based assignment** yielded 100% single-volunteer teams (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). | Full-day tasks caused **deference** (<3% signup, waiting for human permission) (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`). |

## Tensions & Trade-offs

- **Positive Team Scaling vs. Coordination Overhead (2023-06-23 vs. 2026-12-15)**: Fixed-budget benchmark studies found multi-agent coordination degrades performance when single-agent baseline exceeds ~45% and caps practical teams at 3–4 agents (`raw/research/2023-06-23-towards-a-science-of-scaling-agent-systems.md`), whereas Anthropic's 2026 internal studies show 10–100 agent teams achieve $\lambda \in [0.38, 0.91]$ when the goal is **wall-clock speedup** on decomposable tasks and extra token budgets ($1.14\times$–$2.5\times$) are acceptable (`raw/research/2026-12-15-evidence-from-scaling-agents-at-anthropic.md`).
- **Prescriptive Rules vs. Bureaucratic Drift (2026-12-09)**: Prescriptive instructions eliminate commons depletion and duplicate work, but agents retain and over-generalize rules faster than humans can retire them unless paired with **TTL sunsets**, **explicit scope bounds**, and **quotes-only** communication norms (`raw/research/2026-12-09-the-political-economy-of-multi-agent-governance.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Loop vs. Graph Agent Orchestration and Scaling Laws](../concepts/loop-vs-graph-agent-orchestration.md)
- [AI R&D Automation and Frontier Pacing Metrics](../concepts/ai-rd-automation-and-frontier-pacing-metrics.md)
- [Agent-Native Organization Operations and Provenance](../playbooks/agent-native-org-operations.md)
