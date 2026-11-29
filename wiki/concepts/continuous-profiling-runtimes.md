---
topic: Continuous Profiling Across Python, PHP, JVM, and Go
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-10-07-how-we-wrote-a-python-profiler.md
  - raw/articles/2021-02-02-php-8-observability-baked-right-in.md
  - raw/articles/2021-09-30-how-we-optimized-our-akka-application-using-datadogs-continuous-profiler.md
  - raw/articles/2022-02-28-profiling-improvements-in-go-1-18.md
  - raw/articles/2026-07-22-unbiased-java-cpu-profiling-with-jfr-in-jdk-25.md
  - raw/articles/2026-08-11-how-we-improved-apm-java-startup-by-encoding-a-prefix-trie-as-a-jvm-constant.md
  - raw/articles/2026-09-30-how-we-built-an-async-aware-python-profiler.md
---

# Continuous Profiling Across Python, PHP, JVM, and Go

## Core Mechanisms

### 1. Python & Async-Aware Profiling (`ddprof` / `try_memcpy`)
- **Statistical 100 Hz sampling**: Cython + self-throttling collector exports `pprof` Protobufs every 60s (vs. `cProfile`'s 2–3× deterministic overhead) (`raw/articles/2020-10-07-how-we-wrote-a-python-profiler.md`).
- **Asyncio "Stacked Stacks" + `try_memcpy`**: Unwinds `asyncio` coroutine chains into a parent-child dependency tree so `await`-ed I/O attributes to callers. Replaced `O(n_tasks)` `process_vm_readv` syscalls with `memcpy` guarded by a `SIGSEGV`/`SIGBUS` recovery handler (`try_memcpy`), plus string interning and removing C++ exceptions (`raw/articles/2026-09-30-how-we-built-an-async-aware-python-profiler.md`).

### 2. PHP 8 `zend_observer` & JVM JFR / `ClassNameTrie`
- **PHP 8 `zend_observer`**: Uses `SPEC(OBSERVER)` compile-time opcode specialization (avoiding 8 new opcodes and `zend_execute_ex` C-stack overflows) for JIT-compatible, multi-extension-safe observation (`raw/articles/2021-02-02-php-8-observability-baked-right-in.md`).
- **JVM `ForkJoinPool` thrashing & JDK 25 JEP 509**: Moving a bursty Akka actor off the 32-thread default `ForkJoinPool` (where `scan()`/`Unsafe.park()` burned 20–30% CPU) to a steady `"work"` pool cut service CPU **30%** (`raw/articles/2021-09-30-how-we-optimized-our-akka-application-using-datadogs-continuous-profiler.md`). JDK 25 **JEP 509** fixes JFR `ExecutionSample` reactive bias via cooperative stack walking (async snapshot + safepoint unwind), replacing crash-prone `AsyncGetCallTrace` (`raw/articles/2026-07-22-unbiased-java-cpu-profiling-with-jfr-in-jdk-25.md`).
- **`ClassNameTrie` in `premain`**: Encodes class-filtering prefix tries into a single bit-packed JVM `String` constant (`ldc`), avoiding Java 8 cold-JIT and `LogManager` side effects (`raw/articles/2026-08-11-how-we-improved-apm-java-startup-by-encoding-a-prefix-trie-as-a-jvm-constant.md`).

### 3. Go 1.18 Linux Signal Drops & Bias
- Pre-1.18 `setitimer(2)` dropped simultaneous `SIGPROF` signals across cores quantized to 4 ms kernel jiffies (reporting **2.4 cores** on a **20-core** workload) and biased toward one thread. Go 1.18 uses per-thread `timer_create(2)` with `setitimer` fallback for cgo threads (`raw/articles/2022-02-28-profiling-improvements-in-go-1-18.md`).

## Quantitative Benchmarks
- **Async Python profiler**: `try_memcpy` cut sync overhead **~50%**, string interning **25%**, C++ exception removal **15%** (**>60%** combined CPU reduction) (`raw/articles/2026-09-30-how-we-built-an-async-aware-python-profiler.md`).
- **`ClassNameTrie`**: **~5× faster** cold matching on Java 8; cut Spring Boot instrumented startup **>24%** total (`raw/articles/2026-08-11-how-we-improved-apm-java-startup-by-encoding-a-prefix-trie-as-a-jvm-constant.md`).

## Tensions & Trade-offs
- **Signal safety vs. syscall cost (2026-09-30)**: `try_memcpy` halves overhead vs. `process_vm_readv` but risks `SIGSEGV` handler collisions with extensions like `faulthandler` (`raw/articles/2026-09-30-how-we-built-an-async-aware-python-profiler.md`).

## Related Pages
- [Guide: Runtimes, Hardware Performance, & Observability](../guides/systems-performance-and-observability.md)
- [.NET Continuous Profiler Architecture and CLR Pitfalls](../concepts/dotnet-continuous-profiler.md)
- [Go Runtime Memory, Hashing, CGO, and Binary Size Optimization](../concepts/go-runtime-and-binary-optimization.md)
- [x86 Memory Barriers, Atomics, and Lock Contention](../concepts/x86-memory-barriers-and-cache-coherency.md)
