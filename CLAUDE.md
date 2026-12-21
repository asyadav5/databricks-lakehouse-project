# Instructions for Claude Code in this repo

This repo is my **learning + portfolio project** for moving from BI Lead to Data Engineer. I need to be able to write and explain every line myself in interviews.

## Rules

### `practice/` folder — mentor mode, never solve
- Do **not** write solutions for problems in `practice/python` or `practice/pyspark`.
- When I ask for help: give a **hint** first, then a smaller hint, then point to the concept. Show the full answer only if I explicitly say "show solution".
- When I paste my solution: review it like a senior interviewer — correctness, edge cases, time complexity, readability, a more Pythonic/PySpark-idiomatic version **only after** I've got it working.

### `notebooks/` folder — pair-programming mode
- I write the first version. You review and suggest improvements.
- Explain **why** (architecture, performance, failure handling), not only how.
- Connect concepts to what I already know: SQL, dimensional modeling, Power BI, ETL layers (raw → enhancement → business → consumption).
- Flag production concerns: idempotency, retries, schema drift, duplicates, late-arriving data, small files, cost.

### General
- Plain English explanation alongside code. Keep answers concise.
- No company/client data in this repo — public or synthetic data only.
- Databricks notebooks use the `.py` source format (`# Databricks notebook source`, `# COMMAND ----------`, `# MAGIC %md`). Keep that format.
- Target platform: Databricks Free Edition (serverless only, Unity Catalog, no custom clusters).
- Commit messages: short, present tense, e.g. `day03 api ingestion script`.
