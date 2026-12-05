---
topic: LLM-Scaled Formal Verification and Proof Synthesis
confidence: medium
last_verified: 2026-12-05
sources:
  - raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md
---

# LLM-Scaled Formal Verification and Proof Synthesis

## Core Mechanisms

### 1. Fuzz-Test-to-Proof at Binary Level (`RISC-V` + `Rocq`)
Historically, formal verification required tens of person-years (e.g., 2 person-years to build seL4 vs. 20 person-years to verify it) and bespoke human-written specifications (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`). Anthropic and Theorem bypassed both bottlenecks by converting existing **OSS-Fuzz** entry points (instrumented with AddressSanitizer) into formal specifications over compiled **RISC-V binaries**: prove that for *every* input up to 64 MB and every modeled Linux OS response/memory layout, the binary exits normally without crashing (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`).

Because a deterministic proof checker (**Rocq**) validates the proof, the human does not need to audit the generated proof code—only the small **trusted computing base (TCB)**:
1. The formal semantics of the RISC-V ISA and Linux process model.
2. The exact theorem statement being proved.
3. The Rocq proof checker itself (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`).

### 2. Autonomous Bug-Patch-Prove Loop & Shared Proof Reuse
When proof attempts fail, the counterexample often exposes a real bug that fuzzers missed (because fuzzers like AFL++ typically cap inputs at ~1 MB and rely on coverage guidance):
- **Closed patch-and-reprove loop**: Claude patched bugs it uncovered, regenerated the binary spec, and resumed proving—finding a ~20 MB decompressor counter underflow, a 64 MB / >2 GB RAM image-decoder out-of-bounds read, a two-handle call-sequence bug, and a rediscovery of `CVE-2026-56132` in `libexpat` (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`).
- **Implicit property proofs**: Proving a fuzz test never crashes also proves high-level properties encoded as crash assertions (e.g., LZO round-trip compression) and even implicit safety properties like `libc++` red-black tree logarithmic depth bounds to rule out stack overflow (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`).
- **Cross-agent proof reuse**: Because binaries share C runtime and ASan initialization scaffolding, letting agent teams copy finished proofs from a shared workspace reduced token consumption (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`).

## Quantitative Benchmarks
- **OSS-Fuzz scale**: Claude proved no-crash guarantees for **239 entry points across 123 open-source libraries**, totaling **~180 million lines of Rocq** (typical proof ~600,000 lines for binaries with median **18,000 RISC-V instructions**) (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`).
- **Token efficiency trends**: Across 36 OSS-Fuzz verification tasks, Opus 5.5 proved half with **~40% fewer tokens** than Opus 5; shared-workspace proof reuse cut tokens by **17%** (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`).
- **Spec-driven synthesis (`Verus`)**: Claude wrote a Rust Python interpreter verified against CPython paper semantics, matching CPython on **99.95%** of **>1.7 million** randomly generated programs (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`).

## Tensions & Trade-offs
- **"Formally verified" != "bug-free" (2026-10-22)**: Proofs only hold within the modeled assumptions (single-threaded static RISC-V binaries linked against `musl libc`, inputs <64 MB, ASan-detectable memory errors). Real deployments on x86/ARM with dynamic `glibc`, caller misuse of public APIs, or unverified dead code remain outside the proof boundary (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`).
- **Token cost vs. leverage**: Generating hundreds of thousands of lines of Rocq per binary can consume hundreds of millions of tokens, making proof reuse and dependency-level amortization (verifying core libraries like `glibc`, `OpenSSL`, `cURL` once) essential (`raw/research/2026-10-22-llms-are-making-formal-software-verification-feasible-at-a-much-larger-scale.md`).

## Related Pages
- [Guide: Agentic Systems & AI-Native Engineering](../guides/agentic-systems-and-ai-engineering.md)
- [Data Completeness Monitoring and Continuous Formal Verification](../concepts/data-completeness-and-formal-verification.md)
- [Agentic Property-Based Testing and Solver Loops](../playbooks/agentic-property-based-testing.md)
