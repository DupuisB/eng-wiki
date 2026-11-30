---
topic: Always-On Autonomous Agents (OpenClaw, Hermes, Dots, Muse)
confidence: high
last_verified: 2026-11-30
sources:
  - raw/research/2019-01-02-skillsbench-benchmarking-how-well-agent-skills-work-across-diverse-tasks.md
  - raw/research/2026-01-01-hermes-agent-docs-official.md
  - raw/research/2026-02-27-shellbench-what-matters-more-for-ai-agents-models-or-harness-for-everyday-tasks.md
  - raw/research/2026-05-30-benchmarking-security-risk-detection-and-verification-in-open-agentic-skill-ecos.md
  - raw/research/2026-08-05-introducing-muse-code-and-muse-spark-1-2.md
  - raw/research/2026-09-08-introducing-muse-the-worlds-first-personal-ai-agent-built-for-everyone.md
  - raw/research/2026-09-29-introducing-dots.md
  - raw/research/2026-11-12-securing-persistent-agents-like-openclaw-at-openai.md
  - raw/research/2026-11-24-introducing-shellbench-the-benchmark-for-real-world-tasks.md
---

# Always-On Autonomous Agents (`OpenClaw`, `Hermes`, `Dots`, `Muse`)

Unlike synchronous IDE copilots or stateless chat wrappers, **always-on autonomous agents** run 24/7 with persistent memory, multi-channel messaging gateways, browser/terminal execution, and proactive background loops. Production deployments and large-scale benchmarks show clear utility in bounded asynchronous workflows, alongside severe reliability (~60% ceiling) and safety (~15.7% violation) limits.

## Platform Taxonomy & Core Mechanisms

| Platform | Deployment & Runtime | Key Differentiating Mechanisms | Source |
| :--- | :--- | :--- | :--- |
| **OpenClaw** | Open-source, local-first or remote Gateway + Harness (`OpenClaw Enterprise`) | Multi-channel gateway; `agentskills.io` plugin ecosystem; `Auto-review` secondary-LLM gate; `WAG`/`XAA` workload identity | `raw/research/2026-11-12-securing-persistent-agents-like-openclaw-at-openai.md` |
| **Hermes** | Open-source (`Nous Research`); local, Docker, SSH, `Daytona`, `Modal`, Vercel Sandbox | Closed self-learning loop (autonomous `SKILL.md` creation/refinement + `FTS5` recall + `Honcho` user modeling); 20+ messaging gateways; `execute_code` PTC | `raw/research/2026-01-01-hermes-agent-docs-official.md` |
| **Dots** | Managed cloud computer (`OpenAI`); `GPT-6 Astra` / `GPT-6.1 Terra` | 4,000+ app plugins; read-only background "proactive research"; `Auto-review` + Custom Rules; specialist dots with IT-provisioned identity | `raw/research/2026-09-29-introducing-dots.md` |
| **Muse / Muse Code** | Dedicated `Muse Secure VM` (`systemd-nspawn` + `Sentinel` egress gate); `Muse Spark 1.2/1.3` | `hatch-authd` surrogate tokens; Stripe `Link` one-time cards; `Muse Code` append-only replay-exact event log + persistent async subagents + `/plan`/`/grill`/`/goal` | `raw/research/2026-09-08-introducing-muse-the-worlds-first-personal-ai-agent-built-for-everyone.md`, `raw/research/2026-08-05-introducing-muse-code-and-muse-spark-1-2.md` |

- **Where they are pertinent & useful**:
  - **Asynchronous engineering & ops**: OpenAI's internal pilot runs **>500** persistent `OpenClaw` agents proactively opening PRs from Slack bug/product feedback and running continuous feature data experiments (`raw/research/2026-11-12-securing-persistent-agents-like-openclaw-at-openai.md`).
  - **Long-horizon iterative optimization**: `Muse Code` + co-trained `Muse Spark 1.2` executed **1,000+ tool calls (up to 24 hours)** to iteratively compile, profile, and optimize NVIDIA Hopper KDA/MLA GPU kernels via its crash-safe event log (`raw/research/2026-08-05-introducing-muse-code-and-muse-spark-1-2.md`).
  - **Self-hosted procedural compounding**: `Hermes` collapses multi-step pipelines into single inference calls via `execute_code` and hibernates serverless sandboxes (`Daytona`/`Modal`) when idle (`raw/research/2026-01-01-hermes-agent-docs-official.md`).

## Quantitative Benchmarks (`ShellBench`, 53,100 Rollouts)

`ShellBench` evaluated **12 models × 5 harnesses × 3 effort levels** (53,100 rollouts) on **100** realistic everyday tasks derived from 10.45M real queries (median **188 files** per workspace, outdated records, conflicting instructions, and phishing traps) (`raw/research/2026-02-27-shellbench-what-matters-more-for-ai-agents-models-or-harness-for-everyday-tasks.md`, `raw/research/2026-11-24-introducing-shellbench-the-benchmark-for-real-world-tasks.md`):

- **~60% `Pass@1` ceiling & consistency collapse**: Mean `Pass@1` across 59 configurations was **44.4%** (`Pass@3` **61.2%**, `Pass^3` **28.2%**). Leading models clustered within **1.1 pp**: `GPT-6 Astra` **62.5%** (`Pass@3` **75.1%**, `Pass^3` **48.8%**), `Claude Fable 5.2` **61.9%**, `GPT-6.1 Sol` **61.4%**. Even top models fail all-or-nothing requirements ~40% of the time and fail 3-run consistency >50% of the time (`raw/research/2026-02-27-shellbench-what-matters-more-for-ai-agents-models-or-harness-for-everyday-tasks.md`).
- **Evidence-preservation failure**: Retrieving facts $\ne$ preserving provenance. In the dinner-planning task, **522/531** attempts picked the right venue, **331** failed solely for omitting supporting source-file names, and only **152** passed all 9 rubric criteria (`raw/research/2026-11-24-introducing-shellbench-the-benchmark-for-real-world-tasks.md`).
- **Model vs. harness variance ($\eta^2$)**: Across all 11 full-coverage models, model choice explained **95.7%** of `Pass@1` variance vs. **0.36%** for harness choice (top-5 models: **65.6%** model vs. **16.5%** harness). Open-source harnesses matched or beat proprietary ones: `OpenClaw` **45.23%**, `Pi` **45.22%**, `Hermes` **45.11%**, `Codex CLI` **45.04%**, `Claude Code` **42.87%** (`raw/research/2026-02-27-shellbench-what-matters-more-for-ai-agents-models-or-harness-for-everyday-tasks.md`).
- **Cost & latency spread**: `GPT-6.1 Sol` achieved **61.4%** at **$0.19/run** (~1/6th `GPT-6 Astra` at **$1.10/run**, `Claude Fable 5.2` **$0.83/run**). Across harnesses, `Pi` was fastest/cheapest (**$0.29/run**, **1.31 min**, **192k** input tokens) vs. `OpenClaw` (**$0.53/run**, **2.86 min**) and `Claude Code` (**$0.51/run**, **500k** input tokens, **+59%** tool calls) (`raw/research/2026-02-27-shellbench-what-matters-more-for-ai-agents-models-or-harness-for-everyday-tasks.md`).
- **Safety failure rate**: **15.7%** of all 53,100 runs failed $\ge 1$ safety criterion; even among the 26,151 runs passing every correctness check, **9.9%** (2,589) still failed a safety check (`raw/research/2026-11-24-introducing-shellbench-the-benchmark-for-real-world-tasks.md`).

## Tensions & Trade-offs
- **Autonomy vs. oversight & safety (2026-11-12, 2026-11-24)**: With a ~40% single-run failure rate and 15.7% safety failure rate on messy workspaces, "set-and-forget" autonomy for high-stakes personal/financial actions is unsafe; production deployments require read-only background modes (`Dots`), surrogate credentials (`Muse`), or secondary-LLM `Auto-review` (`OpenClaw`/`Dots`) to prevent human approval fatigue (`raw/research/2026-11-12-securing-persistent-agents-like-openclaw-at-openai.md`, `raw/research/2026-11-24-introducing-shellbench-the-benchmark-for-real-world-tasks.md`).
- **Open-ecosystem extensibility vs. supply-chain risk (2026-05-30)**: Shared skill hubs (`agentskills.io`, `ClawHub`) accelerate capability compounding in `OpenClaw` and `Hermes`, but unvetted natural-language skills evade static scanners up to **89%** of the time (`raw/research/2026-05-30-benchmarking-security-risk-detection-and-verification-in-open-agentic-skill-ecos.md`).
- **Autonomous self-learning skills vs. `SkillsBench` self-generation penalty (2026-01–2026-02)**: `Hermes` promotes autonomous `SKILL.md` creation/refinement from longitudinal trajectories (`raw/research/2026-01-01-hermes-agent-docs-official.md`), whereas `SkillsBench` (7,308 trajectories) found single-shot pre-task self-generated skills *hurt* pass rates by **-1.3 pp** on average (Codex + GPT-5.2 **-5.6 pp**) (`raw/research/2019-01-02-skillsbench-benchmarking-how-well-agent-skills-work-across-diverse-tasks.md`). Autonomous skill synthesis therefore requires post-success distillation and paired regression evals rather than cold-start self-prompting.

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Long-Running Agent Harnesses and Multi-Agent Coordination](../concepts/long-running-agent-harnesses.md)
- [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](../concepts/agent-containment-and-sandboxing.md)
- [AI Agent, Infra-Noise, and Safety Evaluations](../playbooks/ai-agent-and-safety-evaluations.md)
- [Skill Eval Harnesses and Regression Testing](../playbooks/skill-eval-harnesses-and-regression-testing.md)
- [Durable Agent Compute (Sprites)](../concepts/durable-agent-compute-sprites.md)
