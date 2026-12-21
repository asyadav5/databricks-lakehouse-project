# Databricks notebook source
# MAGIC %md
# MAGIC # SOLUTIONS — day01_python_basics
# MAGIC Open only after you've passed the tests or been stuck 20+ minutes.
# MAGIC Compare approaches; don't copy-paste.

# COMMAND ----------

# MAGIC %md
# MAGIC # Day 1 — Python Basics for Data Engineers
# MAGIC **Goal:** lists, dicts, sets, comprehensions, functions — the building blocks of every PySpark job and every Python interview round.
# MAGIC
# MAGIC **How to use this notebook**
# MAGIC 1. Read the refresher cells (Part A) and run them — ~45 min.
# MAGIC 2. Solve the 10 problems (Part B). Replace `pass` with your code.
# MAGIC 3. Run the test cell under each problem. `✅` = correct.
# MAGIC 4. No AI writing code for you. Google syntax is fine.
# MAGIC 5. Commit & push when done: message `day01 python basics`.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part A — Refresher (SQL → Python)
# MAGIC
# MAGIC | You know (SQL) | Python equivalent |
# MAGIC |---|---|
# MAGIC | A table's rows | `list` of `dict`s |
# MAGIC | One row | `dict` (column → value) |
# MAGIC | `SELECT DISTINCT` | `set` |
# MAGIC | `WHERE` | `if` inside a comprehension |
# MAGIC | `SELECT col * 2` | list comprehension |
# MAGIC | `GROUP BY ... COUNT(*)` | dict counting |
# MAGIC | Stored procedure / UDF | function (`def`) |

# COMMAND ----------

# --- Lists: ordered, allow duplicates (like rows in a table)
amounts = [120, 45, 300, 45, 80]
print(amounts[0], amounts[-1])      # first, last
print(amounts[1:3])                 # slice -> [45, 300]
amounts.append(500)
print(len(amounts), sum(amounts), max(amounts))
print(sorted(amounts, reverse=True))

# COMMAND ----------

# --- Dicts: key -> value (like one row, or a lookup table)
customer = {"id": 101, "name": "Ajeet", "city": "Dubai"}
print(customer["name"])
print(customer.get("email", "N/A"))     # safe lookup with default (like COALESCE)
customer["email"] = "a@x.com"           # add/update
for key, value in customer.items():
    print(key, "->", value)

# COMMAND ----------

# --- Sets: unique values, fast membership (like SELECT DISTINCT)
cities = ["Dubai", "Abu Dhabi", "Dubai", "Sharjah"]
unique_cities = set(cities)
print(unique_cities)
print("Dubai" in unique_cities)                  # fast lookup
a, b = {1, 2, 3}, {2, 3, 4}
print(a & b, a | b, a - b)                       # intersect, union, minus (like INTERSECT/UNION/EXCEPT)

# COMMAND ----------

# --- Comprehensions: SELECT + WHERE in one line
txns = [120, 45, 300, 45, 80]
doubled   = [t * 2 for t in txns]                 # SELECT t*2
big       = [t for t in txns if t > 100]          # WHERE t > 100
labels    = ["HIGH" if t > 100 else "LOW" for t in txns]   # CASE WHEN
squares   = {t: t * t for t in set(txns)}         # dict comprehension
print(doubled, big, labels, squares, sep="\n")

# COMMAND ----------

# --- List of dicts = a table. This is how API JSON usually looks.
rows = [
    {"id": 1, "city": "Dubai",   "amount": 100},
    {"id": 2, "city": "Sharjah", "amount": 50},
    {"id": 3, "city": "Dubai",   "amount": 70},
]
dubai_total = sum(r["amount"] for r in rows if r["city"] == "Dubai")
print(dubai_total)   # SELECT SUM(amount) WHERE city='Dubai'

# COMMAND ----------

# --- Functions: reusable logic. Type hints are optional but look professional.
def apply_vat(amount: float, rate: float = 0.05) -> float:
    """Return amount including VAT (default UAE 5%)."""
    return round(amount * (1 + rate), 2)

print(apply_vat(100))
print(apply_vat(100, rate=0.15))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part B — Problems (solve all 10)
# MAGIC Difficulty: 1–4 easy · 5–8 medium · 9–10 interview-style

# COMMAND ----------

# MAGIC %md
# MAGIC ### P1. Remove duplicates, keep original order
# MAGIC `[3, 1, 3, 2, 1]` → `[3, 1, 2]`  *(hint: a set tracks what you've seen)*

# COMMAND ----------

def dedupe_keep_order(items: list) -> list:
    seen, out = set(), []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

assert dedupe_keep_order([3, 1, 3, 2, 1]) == [3, 1, 2]
assert dedupe_keep_order([]) == []
print("✅ P1")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P2. Count occurrences (GROUP BY + COUNT)
# MAGIC `["a","b","a","c","a"]` → `{"a": 3, "b": 1, "c": 1}` — do it **without** `collections.Counter` first.

# COMMAND ----------

def count_values(items: list) -> dict:
    counts = {}
    for x in items:
        counts[x] = counts.get(x, 0) + 1
    return counts

assert count_values(["a", "b", "a", "c", "a"]) == {"a": 3, "b": 1, "c": 1}
assert count_values([]) == {}
print("✅ P2")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P3. Filter + transform with a comprehension
# MAGIC Return the amounts > 100, each with 5% VAT added, rounded to 2 decimals.

# COMMAND ----------

def big_with_vat(amounts: list) -> list:
    return [round(a * 1.05, 2) for a in amounts if a > 100]

assert big_with_vat([50, 120, 300, 100]) == [126.0, 315.0]
print("✅ P3")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P4. Reverse the words in a sentence
# MAGIC `"data engineering is fun"` → `"fun is engineering data"`

# COMMAND ----------

def reverse_words(s: str) -> str:
    return " ".join(s.split()[::-1])   # split() with no args drops extra spaces

assert reverse_words("data engineering is fun") == "fun is engineering data"
assert reverse_words("  extra   spaces here ") == "here spaces extra"
print("✅ P4")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P5. Sum by key (GROUP BY city, SUM(amount))
# MAGIC Input: list of dicts. Output: `{"Dubai": 170, "Sharjah": 50}`

# COMMAND ----------

def sum_by_city(rows: list) -> dict:
    totals = {}
    for r in rows:
        totals[r["city"]] = totals.get(r["city"], 0) + r["amount"]
    return totals

rows = [
    {"id": 1, "city": "Dubai", "amount": 100},
    {"id": 2, "city": "Sharjah", "amount": 50},
    {"id": 3, "city": "Dubai", "amount": 70},
]
assert sum_by_city(rows) == {"Dubai": 170, "Sharjah": 50}
print("✅ P5")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P6. Records in source but missing in target (like a LEFT ANTI JOIN)
# MAGIC Return the ids present in `source` but not in `target`, sorted ascending.

# COMMAND ----------

def missing_ids(source: list, target: list) -> list:
    return sorted(set(source) - set(target))

assert missing_ids([1, 2, 3, 4, 5], [2, 4, 6]) == [1, 3, 5]
print("✅ P6")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P7. Sort records by multiple keys
# MAGIC Sort by `city` ascending, then `amount` **descending**.

# COMMAND ----------

def sort_rows(rows: list) -> list:
    # negate the number for descending; strings sort ascending
    return sorted(rows, key=lambda r: (r["city"], -r["amount"]))

data = [
    {"city": "Dubai", "amount": 70},
    {"city": "Abu Dhabi", "amount": 10},
    {"city": "Dubai", "amount": 100},
]
assert sort_rows(data) == [
    {"city": "Abu Dhabi", "amount": 10},
    {"city": "Dubai", "amount": 100},
    {"city": "Dubai", "amount": 70},
]
print("✅ P7")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P8. Clean messy records (a real Silver-layer task)
# MAGIC For each record: trim + title-case `name`, lowercase `email`, convert `amount` to float.
# MAGIC **Drop** records where `email` is missing/empty or `amount` can't be converted. *(hint: try/except)*

# COMMAND ----------

def clean_records(records: list) -> list:
    cleaned = []
    for r in records:
        email = (r.get("email") or "").strip().lower()
        if not email:
            continue
        try:
            amount = float(r.get("amount"))
        except (TypeError, ValueError):
            continue
        cleaned.append({
            "name": (r.get("name") or "").strip().title(),
            "email": email,
            "amount": amount,
        })
    return cleaned

raw = [
    {"name": "  ajeet yadav ", "email": "AJEET@X.COM", "amount": "100.5"},
    {"name": "sara", "email": "", "amount": "20"},
    {"name": "omar", "email": "omar@x.com", "amount": "abc"},
    {"name": "LINA", "email": "Lina@X.com", "amount": 30},
]
assert clean_records(raw) == [
    {"name": "Ajeet Yadav", "email": "ajeet@x.com", "amount": 100.5},
    {"name": "Lina", "email": "lina@x.com", "amount": 30.0},
]
print("✅ P8")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P9. Latest record per key (classic interview — `ROW_NUMBER() ... = 1` in Python)
# MAGIC For each `customer_id`, keep only the record with the latest `updated_at`. Return sorted by `customer_id`.
# MAGIC Dates are ISO strings, so string comparison works.

# COMMAND ----------

def latest_per_customer(records: list) -> list:
    # one pass, O(n): keep the latest record seen per key (like ROW_NUMBER() ... = 1)
    latest = {}
    for r in records:
        key = r["customer_id"]
        if key not in latest or r["updated_at"] > latest[key]["updated_at"]:
            latest[key] = r
    return [latest[k] for k in sorted(latest)]

recs = [
    {"customer_id": 2, "status": "active",   "updated_at": "2026-01-05"},
    {"customer_id": 1, "status": "new",      "updated_at": "2026-01-01"},
    {"customer_id": 1, "status": "active",   "updated_at": "2026-02-10"},
    {"customer_id": 2, "status": "inactive", "updated_at": "2026-03-01"},
]
assert latest_per_customer(recs) == [
    {"customer_id": 1, "status": "active",   "updated_at": "2026-02-10"},
    {"customer_id": 2, "status": "inactive", "updated_at": "2026-03-01"},
]
print("✅ P9")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P10. Flatten nested JSON (every API ingestion does this)
# MAGIC Turn nested dicts into flat keys joined by `_`.
# MAGIC `{"id": 1, "address": {"city": "Dubai", "geo": {"lat": 25.2}}}` → `{"id": 1, "address_city": "Dubai", "address_geo_lat": 25.2}`
# MAGIC *(hint: recursion — a function that calls itself when the value is a dict)*

# COMMAND ----------

def flatten(d: dict, parent_key: str = "") -> dict:
    flat = {}
    for k, v in d.items():
        new_key = f"{parent_key}_{k}" if parent_key else k
        if isinstance(v, dict):
            flat.update(flatten(v, new_key))   # recursion for nested dicts
        else:
            flat[new_key] = v
    return flat

nested = {"id": 1, "address": {"city": "Dubai", "geo": {"lat": 25.2, "lng": 55.3}}, "active": True}
assert flatten(nested) == {
    "id": 1,
    "address_city": "Dubai",
    "address_geo_lat": 25.2,
    "address_geo_lng": 55.3,
    "active": True,
}
print("✅ P10")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Interview check (answer out loud, 1–2 sentences each)
# MAGIC 1. List vs tuple vs set vs dict — when would you use each?
# MAGIC 2. Why is `x in my_set` faster than `x in my_list`?
# MAGIC 3. What does `dict.get()` do that `dict[key]` doesn't?
# MAGIC 4. In P9, what's the time complexity of your solution? Could you do it in one pass?
# MAGIC 5. In P8, why drop bad records silently vs. send them to a quarantine table? *(this is a real Silver-layer design question)*
