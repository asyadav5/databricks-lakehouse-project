# Databricks notebook source
# MAGIC %md
# MAGIC # 02 · Silver — clean, deduplicate, MERGE  *(Day 10)*
# MAGIC
# MAGIC **Goal:** typed, deduplicated, quality-checked tables, updated incrementally.
# MAGIC
# MAGIC **Your ENBD equivalent:** enhancement layer.
# MAGIC
# MAGIC **SQL → Delta mapping:** this is the same idea as SQL `MERGE` for upserts — now on Delta tables.

# COMMAND ----------

# MAGIC %run ../00_config/config

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1 — Read latest Bronze batch & apply an explicit schema
# MAGIC TODO: read `bronze.carts_raw` (start with carts — it has nested `products` → needs `explode`).
# MAGIC Cast types explicitly. Why not rely on schema inference in production?

# COMMAND ----------

# TODO

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2 — Deduplicate (latest record per key)
# MAGIC TODO: `row_number()` over `Window.partitionBy(<key>).orderBy(F.col("_ingested_at").desc())`, keep `rn == 1`.
# MAGIC (You solved this in Python on Day 1, P9.)

# COMMAND ----------

# TODO

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3 — Data quality checks + quarantine
# MAGIC TODO: at least 3 rules, e.g. key not null, quantity > 0, price ≥ 0.
# MAGIC Good rows → continue. Bad rows → `silver.quarantine` with a `_dq_reason` column.

# COMMAND ----------

# TODO

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4 — MERGE into Silver (incremental upsert)
# MAGIC TODO: `CREATE TABLE IF NOT EXISTS`, then
# MAGIC `MERGE INTO silver.<table> t USING updates s ON t.<key> = s.<key>`
# MAGIC `WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *`
# MAGIC
# MAGIC Test: run the notebook twice — row count must not double. That's idempotency.

# COMMAND ----------

# TODO
