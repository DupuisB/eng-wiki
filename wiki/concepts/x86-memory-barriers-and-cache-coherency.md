---
topic: x86 Memory Barriers, Atomics, and Lock Contention
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2012-09-10-are-volatile-reads-really-free.md
  - raw/articles/2012-09-10-highly-contended-and-fair-locking-in-java.md
  - raw/articles/2012-11-13-java-s-atomic-and-volatile-under-the-hood-on-x86.md
  - raw/articles/2013-01-06-c-11-s-atomic-and-volatile-under-the-hood-on-x86.md
  - raw/articles/2014-12-06-make-your-program-slower-with-threads.md
---

# x86 Memory Barriers, Atomics, and Lock Contention

Even on x86 TSO where LoadLoad/LoadStore barriers are no-ops, cross-core cache-coherency invalidations and futex lock contention cause orders-of-magnitude slowdowns under write contention (`raw/articles/2012-09-10-are-volatile-reads-really-free.md`, `raw/articles/2014-12-06-make-your-program-slower-with-threads.md`).

## Java vs. C++11 `volatile` and Atomics on x86
Benchmarked on Intel Core2 Q6600 (`raw/articles/2012-09-10-are-volatile-reads-really-free.md`, `raw/articles/2012-11-13-java-s-atomic-and-volatile-under-the-hood-on-x86.md`, `raw/articles/2013-01-06-c-11-s-atomic-and-volatile-under-the-hood-on-x86.md`):
- **Java `volatile` Reads Are Not Free**: JIT emits identical `mov` instructions for `volatile` and non-volatile reads, and `lock addl $0x0,(%rsp)` for `volatile` writes. With a concurrent writer, `volatile` writes run **~100× slower** and `volatile` reads run **~25× slower** due to MESI invalidations and inhibited loop unrolling (`raw/articles/2012-09-10-are-volatile-reads-really-free.md`).
- **Visibility $\ne$ Atomicity**: 3 threads $\times$ 5M increments (15M expected): `volatile int` lost updates (`5,191,650` in **2,286 ms**); `AtomicInteger` (`lock cmpxchg`) hit `15,000,000` in **3,041 ms** (**0.08 IPC**, **92% cycles stalled**, **57.32% LLC-load-misses**). Running sequentially dropped `AtomicInteger` to **0.15 ms** (**~20,000× faster**) (`raw/articles/2012-11-13-java-s-atomic-and-volatile-under-the-hood-on-x86.md`).
- **C++11 `volatile` Trap**: C++ `volatile` only blocks compiler register caching (1.9 s vs. 8.5 s for `std::atomic_long` `lock addq`); it emits **no memory barriers** and gives no cross-thread visibility or ordering (`raw/articles/2013-01-06-c-11-s-atomic-and-volatile-under-the-hood-on-x86.md`).

## Fair vs. Unfair Locking & Hidden `glibc` Locks
- **Java `ReentrantLock`**: Unfair locks starve threads (~1 in 5 runs execute completely serially) at **~545 ns/op**. Fair AQS/CLH locks eliminate starvation but jump **~60×** to **32 µs/op** (**~200×** slower than `volatile`)—reserve fair locks for long critical sections (`raw/articles/2012-09-10-highly-contended-and-fair-locking-in-java.md`).
- **`glibc` `random()` Parallel Slowdown**: POSIX.1c wraps `random()` in `__libc_lock_lock` (`futex`). On 4 cores, `random()` triggered **16M context switches** and **46.8M futex syscalls** (`< 7 s` on 1 thread $\to$ massive slowdown on 4); switching to per-thread `random_r()` cut context switches to **572** (`raw/articles/2014-12-06-make-your-program-slower-with-threads.md`).

## Related Pages
- [Guide: Runtimes, Hardware Performance, & Observability](../guides/systems-performance-and-observability.md)
- [Intel TSX Hardware Lock Elision and RTM](../concepts/intel-tsx-lock-elision-and-rtm.md)
- [Continuous Profiling Across Python, PHP, JVM, and Go](../concepts/continuous-profiling-runtimes.md)
- [Rust Systems Engineering, Thread-per-Core, and Edge Workloads](../concepts/rust-systems-and-edge-workloads.md)
