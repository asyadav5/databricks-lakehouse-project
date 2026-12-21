# Retail Lakehouse on Databricks

End-to-end data engineering project on **Databricks** using the **Medallion Architecture** (Bronze → Silver → Gold), **PySpark**, **Delta Lake** and **Unity Catalog**, with a **Power BI** consumption layer.

> Status: 🚧 In progress — built as part of a structured move from BI Lead to Data Engineer.

---

## Architecture

```
 Public REST API (Fake Store API)
        │  Python requests · pagination · retries
        ▼
 ┌──────────────┐   raw JSON, append-only, ingestion metadata
 │   BRONZE     │   (_ingested_at, _source, _batch_id)
 └──────┬───────┘
        ▼
 ┌──────────────┐   typed, deduplicated, cleaned, quality-checked
 │   SILVER     │   incremental upsert with Delta MERGE
 └──────┬───────┘   bad records → quarantine table
        ▼
 ┌──────────────┐   star schema: fact_order_lines, dim_customer,
 │    GOLD      │   dim_product, dim_date
 └──────┬───────┘
        ▼
   Power BI / Databricks SQL dashboard
```

| Layer | Purpose | Key techniques |
|---|---|---|
| Bronze | Land raw data exactly as received | Append-only, ingestion metadata, schema-on-read |
| Silver | Clean, conform, deduplicate | Explicit schemas, `ROW_NUMBER` dedupe, Delta `MERGE`, data quality checks, quarantine |
| Gold | Business-ready analytical model | Star schema, surrogate keys, aggregates for BI |

## Tech stack

Databricks (Free Edition) · PySpark · Delta Lake · Unity Catalog · Databricks Workflows · Python · SQL · Power BI · GitHub

## Repository layout

```
notebooks/
  00_config/     shared settings (catalog, schema, paths)
  01_bronze/     ingestion from API → bronze Delta tables
  02_silver/     cleaning, dedupe, MERGE → silver tables
  03_gold/       star schema → gold tables
practice/
  python/        daily Python practice (interview prep)
  pyspark/       daily PySpark practice (interview prep)
docs/
  plan.md        14-day plan + checklist
  architecture.md  design decisions & trade-offs
  interview-notes.md  questions, answers, STAR stories
data/sample/     small sample files for offline testing (no real/company data)
tests/           unit tests for transformation logic
```

## Design decisions

See [`docs/architecture.md`](docs/architecture.md) — why medallion, why MERGE, how failures and late data are handled.

## How to run

1. Clone this repo into a Databricks **Git folder**.
2. Run `notebooks/00_config/config` once to create the catalog/schemas.
3. Run Bronze → Silver → Gold notebooks in order (or the Workflow job once added).

## Data & privacy

Uses only public/sample data. No company or client data is stored in this repository.
