---
topic: .NET Continuous Profiler Architecture and CLR Pitfalls
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2024-01-09-net-continuous-profiler-under-the-hood.md
  - raw/articles/2024-02-13-net-continuous-profiler-cpu-and-wall-time-profiling.md
  - raw/articles/2024-04-04-net-continuous-profiler-exception-and-lock-contention.md
  - raw/articles/2024-05-20-net-continuous-profiler-memory-usage.md
---

# .NET Continuous Profiler Architecture and CLR Pitfalls

## Core Mechanisms

### 1. In-Process Native C++/Rust + `ICorProfilerCallback` Multiplexing
- Rejected managed `TraceEvent` (adds GC pressure) and out-of-process sidecars (IIS permissions, async EventPipe breaks sync allocation stacks). Because CLR allows only one `ICorProfilerCallback` per process, a native loader multiplexes CLR callbacks across tracer, security, and profiler modules, exporting `.pprof` via `libdatadog` (Rust) every 60s (`raw/articles/2024-01-09-net-continuous-profiler-under-the-hood.md`).

### 2. CPU, Wall Time, Exceptions, and Lock Contention
- **CPU & Wall Time (10 ms interval)**: CPU profiler reads `NtQueryInformationThread` / `/proc/self/task/<tid>/stat` (rewriting `std::ifstream` to C I/O eliminated **>8% (~500 MB) RAM** and **~2% CPU**). Wall time samples 5 threads + 10 span threads (**~30k samples/min**), auto-disabling below 1 core. Linux uses signal hijacking + `libunwind` + `LD_PRELOAD` `malloc` deadlock wrappers; Windows uses `RtlVirtualUnwind` + 1s watcher thread (`raw/articles/2024-02-13-net-continuous-profiler-cpu-and-wall-time-profiling.md`).
- **Exceptions & Locks**: Discrete PID controller caps sampling (`500` exceptions, `3,000` contentions) before stack walking. Contention upscales by **duration** (`total_duration / sampled_duration`) to preserve latency accuracy over count (`raw/articles/2024-04-04-net-continuous-profiler-exception-and-lock-contention.md`).

### 3. Allocations & Live-Heap Leak Detection
- Hooks synchronous `AllocationTick` (every 100 KB per SOH/LOH/POH) rather than `ObjectAllocated` (which disables CLR fast-path allocation). `LiveObjectsProvider` wraps sampled objects in `Weak` GC handles (`ICorProfilerInfo13::CreateHandle`, .NET 7) to track object age (sawtooth = cache, monotonic = leak) (`raw/articles/2024-05-20-net-continuous-profiler-memory-usage.md`).

## Failure Modes & Tensions
- **Uninitialized `AllocationTick` crash (2024-05-20)**: `AllocationTick` fires *before* the `MethodTable` pointer is written; calling `CreateHandle` crashes unless the profiler patches the target address with `ClassID` first (`raw/articles/2024-05-20-net-continuous-profiler-memory-usage.md`).
- **Fixed-100 KB upscaling distortion (2024-05-20)**: Upscaling fixed 100 KB ticks distorts type rankings by orders of magnitude (fixed via Poisson randomized thresholds in .NET 9); allocation/live-heap profiles are therefore **not upscaled** (`raw/articles/2024-05-20-net-continuous-profiler-memory-usage.md`).
- **Reverse P/Invoke thread leak (2024-02-13)**: Early C# `.pprof` export registered profiler worker threads as managed threads in CLR until moved to Rust (`raw/articles/2024-02-13-net-continuous-profiler-cpu-and-wall-time-profiling.md`).

## Related Pages
- [Guide: Runtimes, Hardware Performance, & Observability](../guides/systems-performance-and-observability.md)
- [Continuous Profiling Across Python, PHP, JVM, and Go](../concepts/continuous-profiling-runtimes.md)
- [x86 Memory Barriers, Atomics, and Lock Contention](../concepts/x86-memory-barriers-and-cache-coherency.md)
