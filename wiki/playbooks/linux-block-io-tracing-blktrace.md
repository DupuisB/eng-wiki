---
topic: Linux Block IO Tail-Latency Tracing with blktrace
confidence: medium
last_verified: 2026-11-29
sources:
  - raw/articles/2013-07-14-beyond-iostat-storage-performance-analysis-with-blktrace.md
---

# Linux Block IO Tail-Latency Tracing with `blktrace`

`iostat -x` averages hide severe tail-latency storage faults (`raw/articles/2013-07-14-beyond-iostat-storage-performance-analysis-with-blktrace.md`). On a degraded 7200 RPM disk (`sdf`) under 16 kB `fio` random reads, `iostat -x` reported a mildly elevated `await = 10.90 ms` (`41 r/s, 51 w/s, %util 99.87%`) while masking multi-second stalls (`raw/articles/2013-07-14-beyond-iostat-storage-performance-analysis-with-blktrace.md`).

## `blktrace` + `blkparse` + `btt` Workflow
1. **Capture Kernel Block Events**: `blktrace` records per-IO lifecycle stages: `Q` (queued) $\to$ `G` (get request) $\to$ `P` (plug) $\to$ `I` (inserted/scheduled) $\to$ `U` (unplug) $\to$ `D` (dispatched to driver) $\to$ `C` (completed).
2. **Separate Queue vs. Device Latency (`btt`)**: `btt` splits `Q2C` (total) from `D2C` (device-only) latency. On `sdf`, mean `D2C` was `10.88 ms` (min `580 µs`), but **max `D2C` hit `1.15 s`** (vs. `160 ms` on healthy `sdb`).
3. **Export Histograms & Offset Plots**: Use `btt -l` to dump raw `D2C` samples for latency histograms and `btt -B` to plot block offsets over time and diagnose seek/access anomalies (`raw/articles/2013-07-14-beyond-iostat-storage-performance-analysis-with-blktrace.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Storage Hardware Scaling, SSD Parallelism, and IO Sweet Spots](../concepts/storage-hardware-scaling-and-io.md)
- [Tail Latency and Queuing Dynamics](../concepts/tail-latency-and-queuing-dynamics.md)
- [Observability Statistics, Algorithmic Alerting, and Semantic Translation](../concepts/observability-statistics-and-semantics.md)
