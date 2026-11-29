---
topic: eBPF Runtime Security Monitoring and Kernel Hardening
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2017-01-23-the-trouble-with-mounting.md
  - raw/articles/2022-03-25-using-the-dirty-pipe-vulnerability-to-break-out-from-containers.md
  - raw/articles/2025-11-18-scaling-real-time-file-monitoring-with-ebpf-how-we-filtered-billions-of-kernel-e.md
  - raw/articles/2026-01-07-hardening-ebpf-for-runtime-security-lessons-from-datadog-workload-protection.md
---

# eBPF Runtime Security Monitoring and Kernel Hardening

## Core Mechanisms

### 1. Two-Stage In-Kernel Filtering (Approvers & Discarders)
- **Scale problem**: Monitoring **>10 billion file events/min** (~5 KB/event) cannot stream raw events upstream. Datadog evaluates rules on-host using static compile-time **Approvers** (allow exact matches) and dynamic runtime LRU **Discarders** (drop provably non-matching paths like `/tmp` in-kernel)—filtering **94%–95%** of events before user space (`raw/articles/2025-11-18-scaling-real-time-file-monitoring-with-ebpf-how-we-filtered-billions-of-kernel-e.md`, `raw/articles/2026-01-07-hardening-ebpf-for-runtime-security-lessons-from-datadog-workload-protection.md`).

### 2. Production eBPF Hardening (`ebpf-manager`, Kernel 4.14–6.18)
- **Hook coverage & offsets**: Prefer `raw_tracepoints/sys_enter|exit` + `thread_info` flags (catches 32-bit compat syscalls); monitor `io_uring`, `binfmt_misc`, `call_usermodehelper`, and eBPF loads (`bpf` event) for rootkits. Resolve struct offsets via CO-RE BTF $\rightarrow$ runtime guessing $\rightarrow$ hardcoded fallbacks (`raw/articles/2026-01-07-hardening-ebpf-for-runtime-security-lessons-from-datadog-workload-protection.md`).
- **Safe memory & coexistence**: Walk kernel mount trees instead of reading paged-out user pointers; use `bpf_skb_pull_data` for non-linear `skb`s; use **preallocated maps** (avoid `BPF_F_NO_PREALLOC` OOM spikes in K8s sidecars); use TC priority 10 (avoiding Cilium handle `0:1` filter deletion); restrict `kretprobe`s to enrichment (risk silent `maxactive` drops) (`raw/articles/2026-01-07-hardening-ebpf-for-runtime-security-lessons-from-datadog-workload-protection.md`).

### 3. Container Escape & Syscall Hang Pitfalls
- **Dirty Pipe (`runC` page-cache aliasing)**: Bind-mounting `runC` read-only into containers to save RAM re-exposed `/proc/<runc_pid>/exe` to Dirty Pipe page-cache overwrites (offset $\ge 1$) during `kubectl exec`; mitigate with `runAsNonRoot`, `readonlyRootFilesystem`, AppArmor/SELinux, and eBPF detection (`raw/articles/2022-03-25-using-the-dirty-pipe-vulnerability-to-break-out-from-containers.md`).
- **NFS `hard` mount `statvfs` hangs**: `os.statvfs` stats every entry in `/proc/mounts`; a dropped `hard` NFS share puts the process in unkillable `D` state unless isolated on a worker thread (`raw/articles/2017-01-23-the-trouble-with-mounting.md`).

## Tensions & Trade-offs
- **Preallocated eBPF maps vs. dynamic allocation (2026-01-07)**: Preallocation reserves fixed RAM upfront to prevent K8s sidecar OOM kills during syscall bursts (`raw/articles/2026-01-07-hardening-ebpf-for-runtime-security-lessons-from-datadog-workload-protection.md`).
- **Page-cache sharing vs. binary cloning (2022-03-25)**: Cloning `runC` costs memory per container but prevents host-binary page-cache exploits (`raw/articles/2022-03-25-using-the-dirty-pipe-vulnerability-to-break-out-from-containers.md`).

## Related Pages
- [Guide: Security, Edge Defense, & Engineering Leverage](../guides/security-edge-and-engineering-ops.md)
- [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](../concepts/agent-containment-and-sandboxing.md)
- [Kubernetes Job Overhead, KSM Scaling, and Network Latency Debugging](../playbooks/kubernetes-scaling-and-networking.md)
- [Firecracker MicroVM Isolation and Snapshot Cloning](../concepts/firecracker-microvm-isolation-and-cloning.md)
