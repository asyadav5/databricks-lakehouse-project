# Databricks notebook source
# MAGIC %md
# MAGIC # 00 · Config
# MAGIC Shared settings for every layer. Other notebooks load this with `%run ../00_config/config`.
# MAGIC
# MAGIC **Why a config notebook?** One place to change names/paths → no hard-coded values scattered across notebooks.
# MAGIC In production this becomes job parameters + Databricks Asset Bundle variables per environment (dev/test/prod).

# COMMAND ----------

# Free Edition gives you a catalog called `workspace`. Change here if yours differs.
CATALOG = "workspace"
SCHEMAS = {"bronze": "bronze", "silver": "silver", "gold": "gold"}

# Unity Catalog Volume to land raw API files before loading Bronze
RAW_VOLUME = "raw_landing"
RAW_PATH = f"/Volumes/{CATALOG}/{SCHEMAS['bronze']}/{RAW_VOLUME}"

API_BASE_URL = "https://fakestoreapi.com"
API_ENDPOINTS = ["products", "users", "carts"]

# COMMAND ----------

# Create schemas + volume if they don't exist (safe to re-run = idempotent)
for s in SCHEMAS.values():
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{s}")

spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOG}.{SCHEMAS['bronze']}.{RAW_VOLUME}")

print(f"Catalog: {CATALOG} | Schemas: {list(SCHEMAS.values())} | Raw path: {RAW_PATH}")
