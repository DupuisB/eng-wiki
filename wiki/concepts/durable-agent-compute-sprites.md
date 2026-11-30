---
topic: Durable Agent Compute (Sprites)
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2026-01-09-code-and-let-live.md
  - raw/articles/2026-01-14-the-design-implementation-of-sprites.md
  - raw/articles/2026-01-28-make-computers-make-computers.md
  - raw/articles/2026-02-09-agent-swarms-on-sprites.md
---

# Durable Agent Compute (Sprites)

Ephemeral, read-only sandboxes force coding agents to repeatedly rebuild dev environments (`node_modules`), hit ~15-minute execution caps, and simulate persistence via prose plan files (`raw/articles/2026-01-09-code-and-let-live.md`). **Sprites** provide persistent Linux VMs (100 GB root disk, 1–2 s creation, ~1 s checkpoint/restore, scale-to-zero auto-sleep, Anycast HTTPS) (`raw/articles/2026-01-09-code-and-let-live.md`, `raw/articles/2026-01-14-the-design-implementation-of-sprites.md`).

## Three Core Architectural Decisions
From `raw/articles/2026-01-14-the-design-implementation-of-sprites.md`:
1. **Eliminate User OCI Images**: Pulling/unpacking OCI images pushed Fly Machine creation >1 min. Standardizing on one pre-warmed base image cuts `create` to **1–2 s**.
2. **Object-Storage Root Disks**: Decouples the 100 GB root disk from host NVMe so `checkpoint`/`restore` (~1 s) only shuffles metadata (migrated from JuiceFS to [[concepts/object-storage-block-devices]] `sbd` after split-brain bugs).
3. **Inside-Out Orchestration**: User code runs in an inner container while storage, service manager, logs, and socket forwarding run in the VM's root namespace—enabling inner-container bounces on restore without VM reboot and bounding orchestrator rollout blast radius.

## Orchestrator-Spawns-Worker & Speculative Execution
- **Self-Provisioning Patterns**: An API-authorized orchestrator Sprite spawns isolated worker Sprites for zero-shared-state CI (one VM per test file, registry-only network policy), per-PR webhook preview environments, and a dedicated Auth Proxy Sprite (`raw/articles/2026-01-28-make-computers-make-computers.md`).
- **"One Agent, One Sprite" Swarms**: Avoids shared-host runtime collisions (Node 23 vs. 20), file overwrites, and supply-chain taint; ~3 s full-environment checkpoints enable **speculative execution** (spawn 3 workers, checkpoint each, try 3 approaches, keep the winner, destroy the rest) (`raw/articles/2026-02-09-agent-swarms-on-sprites.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Firecracker MicroVM Isolation and Snapshot Cloning](../concepts/firecracker-microvm-isolation-and-cloning.md)
- [Object-Storage Block Devices (SBD vs. JuiceFS)](../concepts/object-storage-block-devices.md)
- [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](../concepts/agent-containment-and-sandboxing.md)
- [Long-Running Agent Harnesses and Multi-Agent Coordination](../concepts/long-running-agent-harnesses.md)
- [Always-On Autonomous Agents (`OpenClaw`, `Hermes`, `Dots`, `Muse`)](../concepts/always-on-autonomous-agents.md)
