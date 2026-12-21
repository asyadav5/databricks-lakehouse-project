# Databricks notebook source
# MAGIC %md
# MAGIC # 03 · Gold — star schema for BI  *(Day 11)*
# MAGIC
# MAGIC **Goal:** business-ready model for Power BI / Databricks SQL.
# MAGIC
# MAGIC **Your ENBD equivalent:** business + consumption layers. This is where your dimensional-modeling experience is your advantage.
# MAGIC
# MAGIC | Table | Grain |
# MAGIC |---|---|
# MAGIC | `gold.fact_order_lines` | one row per product per cart |
# MAGIC | `gold.dim_product` | one row per product |
# MAGIC | `gold.dim_customer` | one row per customer (decide: SCD1 or SCD2?) |
# MAGIC | `gold.dim_date` | one row per calendar date |

# COMMAND ----------

# MAGIC %run ../00_config/config

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1 — Dimensions
# MAGIC TODO: build `dim_product`, `dim_customer`, `dim_date` from Silver.

# COMMAND ----------

# TODO

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2 — Fact table
# MAGIC TODO: `fact_order_lines` with keys to each dimension + `quantity`, `unit_price`, `line_amount`.
# MAGIC Check: does the fact total reconcile with Silver? (Always reconcile.)

# COMMAND ----------

# TODO

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3 — Consumption
# MAGIC Connect Power BI (Partner Connect / SQL warehouse) or build a Databricks SQL dashboard.
# MAGIC Screenshot → `docs/` → link it in the README.
