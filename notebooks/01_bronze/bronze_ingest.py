# Databricks notebook source
# MAGIC %md
# MAGIC # 01 · Bronze — API ingestion  *(build on Day 3, finish on Day 9)*
# MAGIC
# MAGIC **Goal:** land raw API data exactly as received, append-only, with ingestion metadata.
# MAGIC
# MAGIC **Your ENBD equivalent:** source-oriented (raw) layer.
# MAGIC
# MAGIC **Design questions to answer in `docs/architecture.md`:**
# MAGIC - What if the API times out? (retries + backoff)
# MAGIC - What if this notebook runs twice for the same batch? (idempotency)
# MAGIC - Why keep the raw JSON at all?

# COMMAND ----------

# MAGIC %run ../00_config/config

# COMMAND ----------

import json
import time
import uuid
from datetime import datetime, timezone

import requests

BATCH_ID = str(uuid.uuid4())
INGESTED_AT = datetime.now(timezone.utc).isoformat()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1 — Fetch with retries
# MAGIC TODO (Day 3): write `fetch_json(url, max_retries=3)`
# MAGIC - `requests.get(url, timeout=30)`
# MAGIC - retry on timeout / 5xx with exponential backoff (1s, 2s, 4s)
# MAGIC - raise after the last failure — **don't** silently return empty data (why?)

# COMMAND ----------

def fetch_json(url: str, max_retries: int = 3):
    # TODO
    pass

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2 — Save raw JSON to the landing Volume
# MAGIC TODO: for each endpoint, write the response to
# MAGIC `{RAW_PATH}/{endpoint}/batch_id={BATCH_ID}.json`
# MAGIC
# MAGIC ⚠️ **Check first:** can serverless in your Free Edition workspace reach the internet?
# MAGIC Run `fetch_json(f"{API_BASE_URL}/products")`. If it's blocked, call the API from your laptop,
# MAGIC save the JSON into `data/sample/`, and upload it to the Volume instead. Note the decision in `docs/architecture.md`.

# COMMAND ----------

# TODO

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3 — Load raw files into Bronze Delta tables
# MAGIC TODO: read each endpoint's JSON with `spark.read.json(...)`, add
# MAGIC `_ingested_at`, `_source`, `_batch_id` columns, and **append** to
# MAGIC `{CATALOG}.bronze.<endpoint>_raw`.
# MAGIC
# MAGIC Stretch (Day 9): make re-runs safe — skip a `_batch_id` already loaded.

# COMMAND ----------

# TODO

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4 — Verify
# MAGIC Row counts per table + per `_batch_id`. A pipeline you can't verify is a pipeline you can't trust.

# COMMAND ----------

# TODO
