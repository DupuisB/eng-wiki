# Engineering Knowledge Index

## Concepts
- [Agent Containment, Sandboxing, and Neurosymbolic Guardrails](concepts/agent-containment-and-sandboxing.md): Dual-boundary OS/VM sandboxes, two-stage transcript classifiers, external sandboxes, and ontology hook guardrails.
- [Agent Context Engineering, Memory, and Skills](concepts/agent-context-engineering-and-skills.md): Attention budgets, progressive `SKILL.md` loading, and offline dreaming to consolidate cross-session memory.
- [Agent Intermediation, Identity, Token Fraud, and Spend Caps](concepts/agent-intermediation-and-identity.md): Solving traffic commingling, WBA/MOLE identity tiers, free-trial token fraud, and async Quicksilver spend caps.
- [Agent Tool Use, MCP Design, and Code Mode](concepts/agent-tool-use-and-mcp.md): Deferred tool search, programmatic Code Mode, token-budget pagination, SQL tools, `.mcpb`, and Kitesurf/Search for Agents.
- [Bounded Decision Models vs. Generative LLMs](concepts/bounded-decision-models.md): Prompt-steered System 1 models (`Jev`, `Clef`, `Clairic`) for classification, routing, extraction, and SQL filtering.
- [Browser UI Rendering and Task Scheduling](concepts/browser-ui-rendering-and-scheduling.md): `scheduler.postTask` FIFO query/render scheduling and cross-browser `<select>` styling.
- [Cloud IAM Delegation and Security ChatOps](concepts/cloud-iam-and-security-chatops.md): Multi-account MFA `AssumeRole` delegation and Slack/Duo ChatOps verification.
- [Contextual Retrieval and Hybrid RAG](concepts/contextual-retrieval-and-rag.md): 200k-token prompt-cache threshold, chunk contextualization, BM25+embedding fusion, and reranking.
- [Continuous Profiling Across Python, PHP, JVM, and Go](concepts/continuous-profiling-runtimes.md): Asyncio `try_memcpy`, PHP 8 `zend_observer`, JDK 25 JEP 509, `ClassNameTrie`, and Go `timer_create(2)`.
- [Correlated Global Outages, Incident Response, and Graceful Degradation](concepts/correlated-global-outages-and-recovery.md): March 2023 `systemd-networkd`/Cilium outage anatomy, incident command scaling, and "failing better" resilience.
- [Data Completeness Monitoring and Continuous Formal Verification](concepts/data-completeness-and-formal-verification.md): Segment create/ack tracking, TLA+/SimPy/chaos verification, and `FETCh` production trace checking.
- [DNS Control Planes, Synthetic Probing, and Git Serving at Scale](concepts/dns-and-edge-control-planes.md): Targeted DNS zone builds, `Flamingo` SLO-gated probing, `gitretriever` mirrors, `Scion` VCS, and Quad9 blocking risks.
- [.NET Continuous Profiler Architecture and CLR Pitfalls](concepts/dotnet-continuous-profiler.md): In-process native `ICorProfilerCallback` multiplexing, `AllocationTick` patching, and PID-sampled contention.
- [Distributed Consensus, Query Execution, and Config Distribution](concepts/distributed-consensus-and-query-engines.md): QuePaxa leaderless WAN consensus, `datafusion-distributed` over Arrow Flight, and RocksDB/S3/Kafka config distribution.
- [eBPF Runtime Security Monitoring and Kernel Hardening](concepts/ebpf-runtime-security-monitoring.md): In-kernel approvers/discarders, `ebpf-manager` hardening, Dirty Pipe `runC` escapes, and NFS `statvfs` hangs.
- [Go Runtime Memory, Hashing, CGO, and Binary Size Optimization](concepts/go-runtime-and-binary-optimization.md): Go 1.24 Swiss Tables vs. `mallocgc` RSS regression, `BitsEvolve`/`Simba`, CGO GIL pinning, and linker DCE (-77%).
- [High-Scale Data Visualization (DDSketch Heatmaps and SwiftUI DogGraphs)](concepts/high-scale-data-visualization.md): DDSketch heatmaps (>470T datapoints) and SwiftUI `DogGraphs` `@resultBuilder` layout optimization.
- [Husky Columnar Event Store Architecture](concepts/husky-columnar-event-store.md): Unbundled S3+FoundationDB event store with OCC dedup, streaming k-way compaction, FSA pruning, and 0.6% scan funnel.
- [Kafka at Scale, Partition Placement, and Multi-Tenant Log Delivery](concepts/kafka-at-scale-and-log-delivery.md): `Kafka-Kit` placement, `libstreaming` multi-cluster control plane, and object-storage slice files breaking FIFO blocking.
- [LLM-as-a-Judge Failure Modes and Receipt Verification](concepts/llm-as-a-judge-verification.md): Mitigating narrative bias over tool receipts via decomposed binary checks and probability-gated cascades.
- [Local AI Inference, Model Economics, and Architectures](concepts/local-ai-and-frontier-model-economics.md): Prefill/decode hardware matching, KV compression, loop transformers, CVMs, and 2025–2026 capability inflections.
- [Long-Running Agent Harnesses and Multi-Agent Coordination](concepts/long-running-agent-harnesses.md): Decoupled brain/session/hands, GAN-style evaluators, 16-agent C compiler, and 1,000-agent Lean formalization.
- [Observability Statistics, Algorithmic Alerting, and Semantic Translation](concepts/observability-statistics-and-semantics.md): Greedy piecewise regression, KS vs. EMD distances, algorithmic alerting UX, and `Semantic Core` OTel resolution.
- [PostgreSQL Internals, High Availability, Replication, and CDC](concepts/postgresql-internals-ha-and-cdc.md): Patroni sync HA, PG 19 `WAIT FOR LSN`, no-op upsert WAL traps, Arm64 JIT bug, and Debezium+Temporal CDC.
- [Post-Quantum Anonymous Credentials (MOLE and VOLEitH)](concepts/post-quantum-anonymous-credentials.md): Anchor-hiding MOLE credentials using VOLE-in-the-Head (`VOLEitH`) and UOV/MAYO signatures.
- [Quantile Sketches and Relative-Error Percentiles](concepts/quantile-sketches.md): Exponential bucketing in DDSketch for lossless distributed merging and bounded relative error on fat-tailed latencies.
- [Rust Systems Engineering, Thread-per-Core, and Edge Workloads](concepts/rust-systems-and-edge-workloads.md): `Glommio` 3-ring `io_uring`, `Bottlecap` Lambda extension (-82% cold start), `dtln-rs` Wasm, and `dd-trace-rs`.
- [Software Supply Chain Security, Attestations, and AI PR Defense](concepts/software-supply-chain-security.md): `TUF`+`in-toto`, `Turnstile` Rego/VSA, `BewAIre` malicious PR/package scanning, and CI hardening against AI worms.
- [Steganographic Screenshot Watermarking](concepts/steganographic-screenshot-watermarking.md): Fuzzy-RGB 34-px border steganography (>1B widgets/day) with Web Worker BMP encoding and 3s gzipped flushes.
- [Timeseries Indexing, Storage, and Stream Aggregation](concepts/timeseries-and-stream-aggregation.md): Unconditional Rust inverted index, `Monocle` shard-per-core LSM, and Gen 3 storage-side partial-aggregate merging.

## Playbooks
- [Agentic Coding Workflows and Large-Scale Migrations](playbooks/agentic-coding-and-migrations.md): `Claude Code` hygiene, shadow-verified Python/FDB-to-Rust/PG migrations, and Bun AOT differential testing.
- [Agent-Native Organization Operations and Provenance](playbooks/agent-native-org-operations.md): Ramp `Inspect`, Amp 21-person operations, editorial voice homogenization, and photojournalistic provenance.
- [Agentic Software Factories and Anti-Slop Engineering](playbooks/agentic-software-factories.md): Forward/back-pressure loops, expected-pain planning, brownfield vs. demand factories, and "Trash Mountain" pruning.
- [AI Agent, Infra-Noise, and Safety Evaluations](playbooks/ai-agent-and-safety-evaluations.md): `pass@k`/`pass^k`, noisy SRE world-snapshots, container RAM noise, multi-turn safety rubrics, and AI-resistant hiring.
- [Datasette Streaming Exports, SQL-Aggregated Charts, and Agent Hooks](playbooks/datasette-and-streaming-analytics-tools.md): Arrow IPC streaming, SQL-aggregated D3 charts, `#chart=` URL fragment state, and `datasette-agent` integration.
- [Engineering Org Scaling, Self-Serve Analytics, IT Automation, and OSS Sustainability](playbooks/engineering-org-and-developer-experience.md): Hub-and-spoke analytics, DevEx CLI ROI, `Clarity`/`CLM` SaaS spend automation, and Vite Ecosystem Fund.
- [Fault-Tolerant Batch Data Pipelines](playbooks/fault-tolerant-batch-pipelines.md): Ephemeral per-pipeline clusters, vertical S3 checkpointing, horizontal Kafka sharding, and 3-layer observability.
- [Kubernetes Job Overhead, KSM Scaling, and Network Latency Debugging](playbooks/kubernetes-scaling-and-networking.md): K8s bin-packing, embedded Go KSM (-15× latency), Cilium RPF/VPC conntrack storms, and ENA queue debugging.
- [Production LLM Ops, Weak Supervision, and Serving Postmortems](playbooks/production-llm-and-ml-ops.md): Parallel secret-scrubbed postmortems, weak-supervision deploy detection, and XLA `approx_max_k`/TPU postmortems.
- [Splitting Shared Monolith Databases at Scale](playbooks/splitting-shared-databases.md): Three-phase logical/proxy/physical monolith DB split achieving <5 s write-cutover downtime.
- [Testing, CI Acceleration, Docs-as-Code, and Instrumentation Tooling](playbooks/testing-ci-and-docs-automation.md): Ruby VM C-ext test impact (-50% CI), Synthetics E2E migration, `Vale` docs linting, `DRUIDS`, and `DBM` caching.
- [WAF Compensating Controls, Edge Proxy Shielding, and AI Pentest Defense](playbooks/waf-and-edge-cve-mitigation.md): Zero Wire triage, AI pentest defense, and edge/WAF mitigations for Java4Shell, phpAfterShell, ruby2shell, and nginx2root.

## Watchlist
- [Watchlist: Open Signals & Contested Claims](watchlist/ai-eval-and-model-risks.md): Eval-awareness (`BrowseComp`), contested RH/GRH proof claims, eMudhra WebView CA lag, and early `Ladybird`/`Muru` runtimes.
