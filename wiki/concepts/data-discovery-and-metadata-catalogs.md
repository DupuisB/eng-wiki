---
topic: Data Discovery Platforms and Metadata Catalogs
confidence: medium
last_verified: 2026-11-29
sources:
  - raw/articles/2020-10-25-data-discovery-platforms-and-their-open-source-solutions.md
---

# Data Discovery Platforms and Metadata Catalogs

Data discovery is a major bottleneck: Lyft measured **25%** of data science time spent on discovery, **80%** of Shopify's data team reported it hindered delivery, and Spotify's homepage table recommendations reached **20% MAU** (`raw/articles/2020-10-25-data-discovery-platforms-and-their-open-source-solutions.md`).

## Core Architecture
- **Search & Usage Ranking**: Metadata indexed in Elasticsearch/Solr; Lyft (`Amundsen`) and Spotify (`Lexikon`) parse SQL query logs to rank tables by usage popularity. Facebook's `Nemo` parses NL queries with `spaCy`, retrieves via `Unicorn`, and ranks with social signals + kNN (`raw/articles/2020-10-25-data-discovery-platforms-and-their-open-source-solutions.md`).
- **Tribal Knowledge Capture**: 100-row previews, precomputed column stats (null %, min/max/IQR/distinct), query-log column usage, common join keys, recent filter clauses, and Airflow DAG partition freshness (`raw/articles/2020-10-25-data-discovery-platforms-and-their-open-source-solutions.md`).

## OSS Platform Trade-offs (Oct 2020)
- **LinkedIn `DataHub`**: Push-based, modular UI + generalized metadata backend (datasets, Hive, Kafka, RDBMS).
- **Lyft `Amundsen`**: Pull-based, 15+ data connectors, query-log ranking, lacked native lineage in 2020.
- **Netflix `Metacat`**: Physical storage/cost metrics and push schema/partition notifications for infra cleanup.
- **WeWork `Marquez`**: Dataset+job lineage and Great Expectations data quality.
- **Apache `Atlas`**: Push-based governance, downstream PII tag propagation, and metadata access security. ING paired **Atlas** (lineage/governance) with **Amundsen** (usage-ranked search) (`raw/articles/2020-10-25-data-discovery-platforms-and-their-open-source-solutions.md`).

## Related Pages
- [Guide: Databases, Storage Engines, & Data Pipelines](../guides/databases-storage-and-data-pipelines.md)
- [Engineering Org Scaling, Self-Serve Analytics, IT Automation, and OSS Sustainability](../playbooks/engineering-org-and-developer-experience.md)
- [Fault-Tolerant Batch Data Pipelines](../playbooks/fault-tolerant-batch-pipelines.md)
- [ML Feature Stores and Point-in-Time Correctness](../concepts/ml-feature-stores.md)
