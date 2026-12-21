# Databricks notebook source
# MAGIC %md
# MAGIC # SOLUTIONS — day12_python_production
# MAGIC Open only after you've passed the tests or been stuck 20+ minutes.
# MAGIC Compare approaches; don't copy-paste.

# COMMAND ----------

# MAGIC %md
# MAGIC # Python for Production Pipelines  *(do on Day 12 — or any time after Day 3)*
# MAGIC **Covers syllabus #9, #12–14:** config per environment · secrets · unit testing · reusable modules · pandas vs PySpark
# MAGIC
# MAGIC This is what separates "can write a script" from "can run code in production". It also feeds the CI/CD step.
# MAGIC Commit message when done: `python production basics`

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part A — Refresher

# COMMAND ----------

# MAGIC %md
# MAGIC ### A1. Config: same code, different environments
# MAGIC Code must not change between dev/test/prod — only **config** does. Priority (highest wins):
# MAGIC `environment variables / job parameters` → `environment-specific config` → `defaults`.
# MAGIC In Databricks jobs you'd use job parameters / `dbutils.widgets`; with Asset Bundles you use bundle variables per target.

# COMMAND ----------

import os

DEFAULTS = {"catalog": "workspace", "batch_size": 1000, "log_level": "INFO"}
ENV_CONFIG = {"dev": {"catalog": "dev_cat"}, "prod": {"catalog": "prod_cat", "log_level": "WARNING"}}

cfg = {**DEFAULTS, **ENV_CONFIG["prod"]}          # later dicts override earlier ones
print(cfg)

# COMMAND ----------

# MAGIC %md
# MAGIC ### A2. Secrets: never in code, never in logs, never in Git
# MAGIC | Where | How |
# MAGIC |---|---|
# MAGIC | Databricks | `dbutils.secrets.get(scope="kv-scope", key="api-token")` — scope backed by **Azure Key Vault** |
# MAGIC | Local dev | environment variable / `.env` file listed in `.gitignore` |
# MAGIC | CI/CD | pipeline secret variables (GitHub Actions secrets / Azure DevOps variable groups) |
# MAGIC
# MAGIC Databricks redacts secret values in notebook output as `[REDACTED]`. Still never print them.

# COMMAND ----------

# MAGIC %md
# MAGIC ### A3. Unit tests with `pytest`
# MAGIC A test is a function named `test_...` that uses `assert`. Arrange → Act → Assert.
# MAGIC ```python
# MAGIC # tests/test_cleaning.py
# MAGIC from src.cleaning import clean_email
# MAGIC
# MAGIC def test_lowercases_and_trims():
# MAGIC     assert clean_email("  A@X.COM ") == "a@x.com"
# MAGIC ```
# MAGIC Run locally: `pytest -q`. In CI/CD the same command runs on every push — red build = bug caught before prod.
# MAGIC **Rule:** test pure functions (input → output). That's why we kept transformations as functions.

# COMMAND ----------

# MAGIC %md
# MAGIC ### A4. Modules: move reusable code out of notebooks
# MAGIC ```
# MAGIC src/lakehouse/
# MAGIC     __init__.py
# MAGIC     ingestion.py   ← call_with_retry, fetch_all, write_batch (from Day 3)
# MAGIC     quality.py     ← DQChecker (from Day 2)
# MAGIC ```
# MAGIC In a Databricks Git folder you can then do `from src.lakehouse.ingestion import call_with_retry` (the repo root is on the Python path).
# MAGIC Notebooks orchestrate; modules hold logic; tests import the same modules. Interviewers ask about this.

# COMMAND ----------

# MAGIC %md
# MAGIC ### A5. pandas vs PySpark
# MAGIC | | pandas | PySpark |
# MAGIC |---|---|---|
# MAGIC | Runs on | one machine, in memory | cluster, distributed |
# MAGIC | Evaluation | eager (runs immediately) | lazy (runs on action) |
# MAGIC | Good for | small data (< ~1–2 GB), quick analysis, tests | anything large, production pipelines |
# MAGIC | Trap | `df.toPandas()` on big Spark data → driver out-of-memory | Python UDFs → slow |

# COMMAND ----------

import pandas as pd

pdf = pd.DataFrame({"city": ["Dubai", "Sharjah", "Dubai"], "amount": [100, 50, 70]})
print(pdf.groupby("city", as_index=False)["amount"].sum())

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part B — Problems

# COMMAND ----------

# MAGIC %md
# MAGIC ### P1. Layered config loader
# MAGIC `load_config(env, environ)`:
# MAGIC 1. start from `DEFAULTS`, 2. apply `ENV_CONFIG[env]`, 3. apply any `environ` key starting with `APP_` (e.g. `APP_BATCH_SIZE=500` → `batch_size`), lower-cased, prefix removed.
# MAGIC - Values from `environ` are strings: convert to `int` if the default value for that key is an `int`.
# MAGIC - Unknown `env` → `ValueError`.
# MAGIC <details><summary>Hint</summary>cfg = {**DEFAULTS, **ENV_CONFIG[env]}; then loop environ.items(); key[4:].lower()</details>

# COMMAND ----------

def load_config(env: str, environ: dict) -> dict:
    if env not in ENV_CONFIG:
        raise ValueError(f"Unknown environment: {env}")
    cfg = {**DEFAULTS, **ENV_CONFIG[env]}
    for key, value in environ.items():
        if key.startswith("APP_"):
            name = key[4:].lower()
            cfg[name] = int(value) if isinstance(DEFAULTS.get(name), int) else value
    return cfg

assert load_config("prod", {}) == {"catalog": "prod_cat", "batch_size": 1000, "log_level": "WARNING"}
assert load_config("dev", {"APP_BATCH_SIZE": "500", "PATH": "/usr/bin"}) == {"catalog": "dev_cat", "batch_size": 500, "log_level": "INFO"}
try:
    load_config("uat", {}); raise AssertionError("should raise")
except ValueError:
    pass
print("✅ P1")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P2. Safe secret access
# MAGIC `get_secret(name, environ)` → value of `environ[name]`; raise `KeyError` with a helpful message **that does not include any secret value** if missing or empty.
# MAGIC `redact(text, secrets)` → replace every secret value found in `text` with `***` (for safe logging).

# COMMAND ----------

def get_secret(name: str, environ: dict) -> str:
    value = environ.get(name)
    if not value:
        raise KeyError(f"Secret {name} is missing or empty - check the secret scope / environment")
    return value

def redact(text: str, secrets: list) -> str:
    for s in secrets:
        if s:
            text = text.replace(s, "***")
    return text

env = {"API_TOKEN": "tok_123abc"}
assert get_secret("API_TOKEN", env) == "tok_123abc"
for bad_env in ({}, {"API_TOKEN": ""}):
    try:
        get_secret("API_TOKEN", bad_env); raise AssertionError("should raise")
    except KeyError as e:
        assert "API_TOKEN" in str(e)
assert redact("calling api with tok_123abc now", ["tok_123abc"]) == "calling api with *** now"
print("✅ P2")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P3. Write tests that catch bugs
# MAGIC Below is a correct `clean_email` and a **buggy** version. Write **at least 3** `test_...` functions that take the function as an argument (`f`).
# MAGIC Your tests must **all pass** on the correct version and **at least one must fail** on the buggy version.
# MAGIC Spec: trim spaces, lowercase, return `None` for `None`/empty/no `@`.

# COMMAND ----------

def clean_email(e):
    if e is None:
        return None
    e = e.strip().lower()
    return e if "@" in e else None

def buggy_clean_email(e):
    return e.lower()          # forgets strip, crashes on None, accepts no '@'

# --- write your tests here ---
def test_example(f):
    assert f("A@X.COM") == "a@x.com"

def test_trims_spaces(f):
    assert f("  a@x.com  ") == "a@x.com"

def test_none_returns_none(f):
    assert f(None) is None

def test_missing_at_returns_none(f):
    assert f("not-an-email") is None


# COMMAND ----------

tests = [fn for name, fn in dict(globals()).items() if name.startswith("test_") and callable(fn)]
assert len(tests) >= 4, "write at least 3 tests of your own (plus test_example)"

def passes(test, f):
    try:
        test(f); return True
    except Exception:
        return False

assert all(passes(t, clean_email) for t in tests), "all tests must pass on the correct function"
assert not all(passes(t, buggy_clean_email) for t in tests), "your tests didn't catch the bug"
print(f"✅ P3 — {len(tests)} tests, bug caught")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P4. Same logic in pure Python and pandas
# MAGIC Return total amount per city as a dict, **sorted by city**, in two ways. Results must match.

# COMMAND ----------

rows = [{"city": "Dubai", "amount": 100}, {"city": "Sharjah", "amount": 50},
        {"city": "Dubai", "amount": 70}, {"city": "Ajman", "amount": 20}]

def totals_python(rows: list) -> dict:
    totals = {}
    for r in rows:
        totals[r["city"]] = totals.get(r["city"], 0) + r["amount"]
    return dict(sorted(totals.items()))

def totals_pandas(rows: list) -> dict:
    s = pd.DataFrame(rows).groupby("city")["amount"].sum().sort_index()
    return {k: int(v) for k, v in s.items()}

expected = {"Ajman": 20, "Dubai": 170, "Sharjah": 50}
assert totals_python(rows) == expected
assert totals_pandas(rows) == expected
assert list(totals_python(rows)) == ["Ajman", "Dubai", "Sharjah"]
print("✅ P4 (Day 5: you'll write the PySpark version)")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P5. Refactor into a module (do in the repo, no test cell)
# MAGIC 1. Create `src/lakehouse/__init__.py` (empty) and `src/lakehouse/ingestion.py`.
# MAGIC 2. Move your Day 3 `call_with_retry`, `fetch_all`, `write_batch` into `ingestion.py` with type hints + one-line docstrings.
# MAGIC 3. Create `tests/test_ingestion.py` with 3 pytest tests (reuse the asserts from Day 3).
# MAGIC 4. In a new notebook cell: `from src.lakehouse.ingestion import call_with_retry` — it should import.
# MAGIC 5. Commit: `refactor ingestion into module + tests`. This is what the CI pipeline will run.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Interview check (answer out loud)
# MAGIC 1. How do you run the same pipeline code in dev, test and prod?
# MAGIC 2. Where do secrets live in an Azure Databricks setup, and how does a job read them?
# MAGIC 3. What do you unit-test in a data pipeline, and what can't unit tests catch? (hint: data quality checks at runtime)
# MAGIC 4. Why move logic from notebooks into modules?
# MAGIC 5. When would you use pandas inside a Databricks job, and what's the risk of `toPandas()`?
