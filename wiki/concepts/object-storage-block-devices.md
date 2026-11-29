---
topic: Object-Storage Block Devices (SBD vs. JuiceFS)
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2026-01-14-the-design-implementation-of-sprites.md
  - raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md
---

# Object-Storage Block Devices (SBD vs. JuiceFS)

Backing durable VM root disks with object storage avoids host-anchored NVMe migration bottlenecks and enables ~1 s checkpoints, but splitting metadata and block storage across separate ledgers risks silent split-brain corruption (`raw/articles/2026-01-14-the-design-implementation-of-sprites.md`, `raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md`).

## JuiceFS Multi-Ledger Split-Brain Post-Mortem
Fly.io's v1 Sprites storage used modified JuiceFS (SQLite + Litestream metadata + `checkpoints.db` + S3 chunks, backing a 100 GB loop-mounted `ext4` image) in writeback mode (`raw/articles/2026-01-14-the-design-implementation-of-sprites.md`, `raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md`):
- **Failure Mode**: Recording metadata before chunk upload meant a machine kill left dangling metadata $\to$ HTTP 404 chunk reads $\to$ `ext4` flipped read-only. CoW-cloned checkpoints inherited the missing chunks, making restore impossible (`raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md`).
- **Chaos Reproduction**: 400 Sprites $\times$ 5,000 write/checkpoint/sleep/wake/restore cycles permanently broke checkpointing on a nonzero fraction of VMs (`raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md`).

## Sprites Block Device (SBD) Architecture
- **Single Source of Truth**: `sbd serve` exposes an object-storage bucket to Linux as an NBD block device formatted as standard `ext4`, storing block metadata *inside* the bucket alongside the blocks (`raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md`).
- **Checkpoints & Integrity**: Checkpoints are versioned volume block snapshots; restore unmounts, rewinds the volume version in place, and remounts. SBD checksum-verifies every block read back from object storage and fails-stop (restarts the Sprite) if `sbd` dies (`raw/articles/2026-10-22-sbd-we-have-a-filesystem-at-home.md`).
- **Trade-off**: Object-storage disks lack the IOPS/latency for hot production OLTP databases, making them suited to interactive/agentic VMs rather than high-throughput DBs (`raw/articles/2026-01-14-the-design-implementation-of-sprites.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Durable Agent Compute (Sprites)](../concepts/durable-agent-compute-sprites.md)
- [SQLite LTX Replication and Object-Storage VFS](../concepts/sqlite-ltx-replication-and-pitr.md)
- [Husky Columnar Event Store Architecture](../concepts/husky-columnar-event-store.md)
