---
topic: Intel TSX Hardware Lock Elision and RTM
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2013-12-14-hardware-lock-elision-on-haswell.md
  - raw/articles/2013-12-16-restricted-transactional-memory-on-haswell.md
---

# Intel TSX Hardware Lock Elision and RTM

Intel Haswell Transactional Synchronization Extensions (TSX) speculatively execute critical sections in hardware without acquiring the lock unless a cache-line conflict occurs, trading single-thread overhead for multi-thread contention scaling (`raw/articles/2013-12-14-hardware-lock-elision-on-haswell.md`, `raw/articles/2013-12-16-restricted-transactional-memory-on-haswell.md`).

## HLE vs. RTM Benchmarks (Xeon E3-1240v3)
- **Hardware Lock Elision (HLE, `XACQUIRE`/`XRELEASE` prefixes)** on 100 MB count-sort into 10k striped spinlock buckets (`raw/articles/2013-12-14-hardware-lock-elision-on-haswell.md`):
  - **1 thread**: HLE is **~2× slower** than spinlock (~2× `LLC-stores`).
  - **3 threads, 10 locks**: HLE is **>2× faster** (**0.20 IPC** vs. **0.09 IPC**; `LLC-stores`: **27.8M** vs. **68.0M**).
  - **10 threads, 1 lock**: HLE is **>6× faster** (~6× fewer `LLC-stores`).
- **Restricted Transactional Memory (RTM, `xbegin`/`xend`/`xabort` + spinlock fallback)** on 1M inserts into a 100k-bucket hash table (`raw/articles/2013-12-16-restricted-transactional-memory-on-haswell.md`):
  - **1 thread**: RTM is only **~0.2% slower** than spinlock (vs. **18% slower** for HLE).
  - **2–4 threads**: RTM scales cleanly (63% of spinlock time at 2 threads), whereas plain spinlocks suffer parallel slowdown; HLE still wins from 2–8 threads under heavy contention (`raw/articles/2013-12-16-restricted-transactional-memory-on-haswell.md`).

## Related Pages
- [Guide: Runtimes, Hardware Performance, & Observability](../guides/systems-performance-and-observability.md)
- [x86 Memory Barriers, Atomics, and Lock Contention](../concepts/x86-memory-barriers-and-cache-coherency.md)
- [Rust Systems Engineering, Thread-per-Core, and Edge Workloads](../concepts/rust-systems-and-edge-workloads.md)
