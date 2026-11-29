---
topic: ML Feature Stores and Point-in-Time Correctness
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/2020-07-05-my-notes-from-spark-ai-summit-2020-application-specific-talks.md
  - raw/articles/2021-02-21-feature-stores-a-hierarchy-of-needs.md
---

# ML Feature Stores and Point-in-Time Correctness

Feature stores eliminate duplicate feature engineering (historically ~60% of practitioner time at Airbnb, with up to 10 redundant implementations per feature) and prevent training-serving skew (`raw/articles/2021-02-21-feature-stores-a-hierarchy-of-needs.md`).

## 5-Tier Hierarchy of Needs
1. **Access**: Central registry and lineage (`Feast`, Uber `Palette`).
2. **Serving**: Dual offline/online stores—Monzo syncs BigQuery $\to$ GCS $\to$ Cassandra; DoorDash Gigascale serves **10M+ QPS** on **Redis** (selected over Cassandra, CockroachDB, ScyllaDB, YugabyteDB) (`raw/articles/2021-02-21-feature-stores-a-hierarchy-of-needs.md`).
3. **Integrity (Point-in-Time & Skew)**:
   - *Airbnb `Zipline`*: Uses Abelian-group subtraction ($O(1)$) for `sum`/`count` and binary segment trees ($O(N\log N)$ compute, 2× storage) for non-reversible `min`/`max`/`count_distinct` backfills (`raw/articles/2020-07-05-my-notes-from-spark-ai-summit-2020-application-specific-talks.md`).
   - *Netflix Distributed Time-Travel*: Stratified Spark sampling + `Prana` sidecar snapshots into S3 Parquet, sharing identical feature-encoder classes across offline Spark and online serving (`raw/articles/2021-02-21-feature-stores-a-hierarchy-of-needs.md`).
   - *GoJek `Feast`*: Unified Apache Beam pipelines + symmetric `get_historical_features()` / `get_online_features()` SDKs (`raw/articles/2020-07-05-my-notes-from-spark-ai-summit-2020-application-specific-talks.md`, `raw/articles/2021-02-21-feature-stores-a-hierarchy-of-needs.md`).
4. **Convenience & Autopilot**: Spark DSLs (`PaletteTransformer`), PCA-forecast anomaly alerts (Uber), and unused-table storage pruning (Netflix `Metacat`) (`raw/articles/2021-02-21-feature-stores-a-hierarchy-of-needs.md`).

## Related Pages
- [Guide: Applied ML, Search/RecSys, & Evaluation Rigor](../guides/applied-ml-recsys-and-evaluation.md)
- [Production ML Maintenance, Drift, and Rollback](../playbooks/ml-production-maintenance.md)
- [ML System Testing and Pipeline Verification](../playbooks/ml-system-testing.md)
- [Two-Stage Recommendation, Sequential Ranking, and Push Volume Control](../concepts/recommendation-and-personalization-architectures.md)
