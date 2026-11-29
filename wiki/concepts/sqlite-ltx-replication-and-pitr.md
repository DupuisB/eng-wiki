---
topic: SQLite LTX Replication and Object-Storage VFS
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2025-05-20-litestream-revamped-sqlite-replication.md
  - raw/articles/2025-10-02-litestream-v0-5-0-is-here.md
  - raw/articles/2025-12-11-litestream-vfs.md
  - raw/articles/2026-01-29-litestream-writable-vfs.md
---

# SQLite LTX Replication and Object-Storage VFS

Litestream v0.5+ replaces raw shadow-WAL streaming with sorted, compacted **LTX** page files, S3 conditional-write leases, and an object-storage SQLite Virtual Filesystem (`LiteVFS`) (`raw/articles/2025-05-20-litestream-revamped-sqlite-replication.md`, `raw/articles/2025-10-02-litestream-v0-5-0-is-here.md`).

## LTX Format & Hierarchical Compaction
- **LTX Files**: Store ordered, per-page-compressed transaction changesets with a trailer page index (~1% of file size), eliminating write-amplification on hot B-tree leaf pages during restore (`raw/articles/2025-10-02-litestream-v0-5-0-is-here.md`, `raw/articles/2025-12-11-litestream-vfs.md`).
- **LSM-Style Compaction**: Replays LTX files newest-to-oldest, retaining only the latest version of each page per time window: Level 1 (30 s), Level 2 (5 m), Level 3 (1 h)—enabling point-in-time recovery (PITR) from ~12 files on average (`raw/articles/2025-10-02-litestream-v0-5-0-is-here.md`).
- **Monotonic TXIDs & Single-Replica**: Replaces split-brain-prone "generations" with monotonic TXIDs and enforces 1 replica destination per DB (`raw/articles/2025-10-02-litestream-v0-5-0-is-here.md`).

## Leases & VFS Read/Write Paths
- **CASAAS**: Uses S3/Tigris conditional writes for time-based single-writer leases without external Consul/Raft infrastructure (`raw/articles/2025-05-20-litestream-revamped-sqlite-replication.md`).
- **Read VFS (`litestream.so`)**: Fetches only LTX trailer indexes, maps page offsets, and issues S3 `Range` requests with an in-memory LRU cache (`PRAGMA litestream_time = '...'` for instant PITR queries) (`raw/articles/2025-12-11-litestream-vfs.md`).
- **Writable VFS & Background Hydration**: `LITESTREAM_WRITE_ENABLED=true` disables polling (single-writer assumption) and flushes buffered writes every ~1 s ("eventual durability"); `LITESTREAM_HYDRATION_PATH` serves reads immediately from object storage while pulling compacted LTX pages into a local file in the background (`dm-clone` pattern) (`raw/articles/2026-01-29-litestream-writable-vfs.md`).
- **Trade-off**: Object-store VFS reintroduces network RTTs per uncached page, breaking SQLite's zero-cost N+1 query assumption (`raw/articles/2025-05-20-litestream-revamped-sqlite-replication.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Object-Storage Block Devices (SBD vs. JuiceFS)](../concepts/object-storage-block-devices.md)
- [Journal Composition and Leader Fencing](../concepts/journal-composition-and-fencing.md)
- [Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks](../playbooks/datasette-and-streaming-analytics-tools.md)
