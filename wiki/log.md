# Engineering Knowledge Log

## 2026-11-29 — Pilot INGEST (5 files)
- Ingested `raw/articles/2019-09-23-computing-accurate-percentiles-with-ddsketch.md` → created `wiki/concepts/quantile-sketches.md`.
- Ingested `raw/articles/2019-04-02-building-highly-reliable-data-pipelines-at-datadog.md` → created `wiki/playbooks/fault-tolerant-batch-pipelines.md`.
- Ingested `raw/talks/2026-11-23-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory.md` → created `wiki/playbooks/agentic-software-factories.md`.
- Ingested `raw/talks/2026-11-27-stop-paying-llm-prices-for-yes-or-no-answers-chinmay-goyal-glean.md` → created `wiki/concepts/bounded-decision-models.md`.
- Ingested `raw/talks/2026-11-28-your-llm-judge-is-hallucinating-too-brian-kennedy-zoominfo.md` → created `wiki/concepts/llm-as-a-judge-verification.md` and updated `wiki/concepts/bounded-decision-models.md`.
- Initialized `wiki/index.md` and `wiki/log.md`.

## 2026-11-29 — Full Map-Reduce INGEST (190 files)
- Processed remaining 190 unindexed `raw/articles/` and `raw/talks/` files via 13 map-phase extraction batches (`.tmp/batch-1.md`..`batch-13.md`) and reduced them into 34 new/updated pages across `wiki/concepts/`, `wiki/playbooks/`, and `wiki/watchlist/` (total: 27 concepts, 12 playbooks, 1 watchlist = 40 pages covering all 195 `raw/` sources).
- Updated `wiki/concepts/bounded-decision-models.md` and `wiki/playbooks/agentic-software-factories.md` with System 1 (`Clef`/`Clairic`/Workday) and software-factory findings.
- Updated `wiki/index.md` and ran LINT verification.
