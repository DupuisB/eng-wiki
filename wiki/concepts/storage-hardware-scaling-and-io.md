---
topic: Storage Hardware Scaling, SSD Parallelism, and IO Sweet Spots
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2012-02-11-latency-lags-bandwidth.md
  - raw/articles/2014-07-04-two-traps-in-iostat-util-and-svctm.md
  - raw/articles/2021-03-25-what-you-can-learn-from-old-hard-drive-adverts.md
  - raw/articles/2025-12-15-what-does-a-database-for-ssds-look-like.md
---

# Storage Hardware Scaling, SSD Parallelism, and IO Sweet Spots

Storage hardware scaling has diverged sharply across capacity, bandwidth, and latency, invalidating serial-HDD assumptions and POSIX/textbook database designs (`raw/articles/2012-02-11-latency-lags-bandwidth.md`, `raw/articles/2021-03-25-what-you-can-learn-from-old-hard-drive-adverts.md`).

## Patterson's Law & Hardware Ratios
- **Latency Lags Bandwidth**: Each 2× bandwidth gain yields only **1.2–1.4×** latency improvement (1,000× bandwidth $\to$ 6–30× latency) (`raw/articles/2021-03-25-what-you-can-learn-from-old-hard-drive-adverts.md`).
- **1980s 10 MB HDD $\to$ 18 TiB HDD $\to$ 2 TiB SSD**: Capacity grew **1.8M×** (HDD) / **200k×** (SSD) and throughput **250×** / **3,300×**, while latency improved only **14×** (HDD) / **1,400×** (SSD). Full-drive 4 kB QD1 random reads take ~3 min (10 MB HDD), ~8 hr (2 TiB SSD), and **~10 months** (18 TiB HDD) (`raw/articles/2021-03-25-what-you-can-learn-from-old-hard-drive-adverts.md`).
- **2025 Five-Minute Rule**: On EC2 `i8g.48xlarge` (1.8M read IOPS at 32 kB, ~$10^{-9}$/transfer, ~$3\times 10^{-11}$/page-s RAM), cost-optimal RAM cache retention dropped from 5 minutes to **~30 seconds** (`raw/articles/2025-12-15-what-does-a-database-for-ssds-look-like.md`).

## `iostat` Traps Under SSD Parallelism
Tested on a Samsung 840 EVO SSD with 4 kB random `fio` reads (`raw/articles/2014-07-04-two-traps-in-iostat-util-and-svctm.md`):
- **QD 0.78**: `13,823 r/s`, `await = 0.06 ms`, `svctm = 0.06`, `%util = 78.40%`.
- **QD 15.27**: `72,915 r/s`, `await = 0.21 ms`, `svctm = 0.01`, `%util = 100.00%`.
- **Two Traps**: `svctm` (`busy_time / IOs`) falsely drops **6×** as actual latency (`await`) rises **3.5×**, and `%util = 100%` measures *at least one* in-flight IO—ignoring internal flash-package parallelism that scales SSD IOPS by **up to 50×** at high queue depth (`raw/articles/2014-07-04-two-traps-in-iostat-util-and-svctm.md`, `raw/articles/2021-03-25-what-you-can-learn-from-old-hard-drive-adverts.md`).

## Cloud Database IO Sweet Spots (2025)
NVMe SSDs are IOPS-limited below **32 kB** and throughput-limited above 32 kB (larger pages also worsen false sharing), while network transfers peak around **~8 kB** (`raw/articles/2025-12-15-what-does-a-database-for-ssds-look-like.md`). Pay cross-AZ latency (1–2 ms) once at `COMMIT` to a distributed log rather than per-write to obsolete local disk WALs (`raw/articles/2025-12-15-what-does-a-database-for-ssds-look-like.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Linux Block IO Tail-Latency Tracing with blktrace](../playbooks/linux-block-io-tracing-blktrace.md)
- [Database Locality and Key Design](../concepts/database-locality-and-key-design.md)
- [Rust Systems Engineering, Thread-per-Core, and Edge Workloads](../concepts/rust-systems-and-edge-workloads.md)
