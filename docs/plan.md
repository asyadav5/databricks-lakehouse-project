# 14-Day Plan — Python + PySpark + Databricks → Interview-ready

**Goal by Day 14:** solve medium Python/PySpark problems live, explain Spark internals, walk through this project end to end.
**Daily rule:** 45–60 min coding problems first, then the topic. Commit every day.

## Week 1 — Python + PySpark foundations

- [ ] **Day 1** — Python core: lists, dicts, sets, comprehensions, functions → `practice/python/day01_python_basics.py`
- [ ] **Day 2** — Python interview patterns: counting, dedupe, sorting by key, nested JSON, strings, try/except
- [ ] **Day 3** — Python for pipelines: `requests`, pagination, retries, logging, write raw JSON → first version of `01_bronze`
- [ ] **Day 4** — Spark architecture (driver/executors, lazy eval, transformations vs actions, narrow vs wide, shuffle, stages/tasks) + DataFrame basics
- [ ] **Day 5** — `groupBy/agg`, all join types, window functions → rewrite 10 known SQL queries in PySpark
- [ ] **Day 6** — nulls, dates, `explode`, structs/JSON, explicit schemas, avoid UDFs, Spark SQL vs DataFrame API
- [ ] **Day 7** — review + 10–15 PySpark problems (latest per key, top-N per group, dedupe, gaps & islands)

## Week 2 — Databricks project + interview prep

- [ ] **Day 8** — Delta Lake: transaction log, ACID, MERGE, time travel, schema evolution, OPTIMIZE/Z-order; Unity Catalog basics
- [ ] **Day 9** — Bronze layer complete (API → Delta, ingestion metadata, idempotent re-runs)
- [ ] **Day 10** — Silver layer (schema, dedupe, MERGE upsert, DQ checks, quarantine)
- [ ] **Day 11** — Gold layer (star schema) + Power BI / DBSQL dashboard + README diagram
- [ ] **Day 12** — performance (broadcast, skew, small files, AQE, `explain()`) + Workflows job with parameters
- [ ] **Day 13** — 3 STAR stories (ENBD ETL framework, report migration, API ingestion) + 2-min project pitch
- [ ] **Day 14** — mock interview, update CV/LinkedIn, apply to first 10 DE roles

## Stop list (for these 2 weeks)
Kafka · AWS · React · DP-700 · any long course before Day 8
