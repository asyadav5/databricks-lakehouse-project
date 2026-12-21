# Databricks notebook source
# MAGIC %md
# MAGIC # SOLUTIONS — day02_python_patterns
# MAGIC Open only after you've passed the tests or been stuck 20+ minutes.
# MAGIC Compare approaches; don't copy-paste.

# COMMAND ----------

# MAGIC %md
# MAGIC # Day 2 — Python Patterns for Data Engineers
# MAGIC **Covers syllabus #3–6, #10–11:** interview patterns · error handling · files & JSON · dates · generators · classes (light)
# MAGIC
# MAGIC **How to use:** run Part A (~60 min) → solve Part B → run each test cell → check `solutions/day02_solutions.py` **only after** you pass or after 20 min stuck.
# MAGIC Commit message when done: `day02 python patterns`

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part A — Refresher

# COMMAND ----------

# MAGIC %md
# MAGIC ### A1. `collections` — the counting/grouping toolkit
# MAGIC `Counter` = GROUP BY + COUNT. `defaultdict(list)` = GROUP BY collecting rows. You'll use both constantly.

# COMMAND ----------

from collections import Counter, defaultdict

statuses = ["ok", "fail", "ok", "ok", "retry"]
print(Counter(statuses))                     # {'ok': 3, 'fail': 1, 'retry': 1}
print(Counter(statuses).most_common(1))      # [('ok', 3)]

rows = [("Dubai", 100), ("Sharjah", 50), ("Dubai", 70)]
by_city = defaultdict(list)
for city, amount in rows:
    by_city[city].append(amount)             # no KeyError — default list created automatically
print(dict(by_city))

# COMMAND ----------

# MAGIC %md
# MAGIC ### A2. Error handling — never fail silently
# MAGIC In pipelines: catch **specific** errors, log/quarantine bad data, re-raise what you can't handle.

# COMMAND ----------

class DataValidationError(Exception):
    """Custom error: makes failures self-explanatory in logs."""

def parse_amount(value):
    try:
        return float(value)
    except (ValueError, TypeError) as e:          # specific errors, never bare `except:`
        raise DataValidationError(f"Bad amount: {value!r}") from e
    finally:
        pass                                      # runs always — cleanup (close files/connections)

print(parse_amount("12.5"))
try:
    parse_amount("abc")
except DataValidationError as e:
    print("Caught:", e)

# COMMAND ----------

# MAGIC %md
# MAGIC ### A3. Files & JSON — `pathlib`, `json`, `csv`
# MAGIC Always use `with open(...)` — file closes even if an error happens.

# COMMAND ----------

import json, csv, tempfile
from pathlib import Path

work = Path(tempfile.mkdtemp())               # safe scratch folder

records = [{"id": 1, "name": "A"}, {"id": 2, "name": "B"}]

# JSON (whole document)
(work / "data.json").write_text(json.dumps(records, indent=2))
print(json.loads((work / "data.json").read_text()))

# JSON Lines (one record per line) — the most common raw/landing format
with open(work / "data.jsonl", "w") as f:
    for r in records:
        f.write(json.dumps(r) + "\n")

# CSV with DictWriter / DictReader
with open(work / "data.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "name"])
    w.writeheader()
    w.writerows(records)
with open(work / "data.csv") as f:
    print(list(csv.DictReader(f)))            # note: CSV gives back strings!

print(sorted(p.name for p in work.iterdir()))

# COMMAND ----------

# MAGIC %md
# MAGIC ### A4. Dates — always think in UTC
# MAGIC Store timestamps in UTC, convert to local (Dubai = UTC+4) only for display.

# COMMAND ----------

from datetime import datetime, date, timedelta, timezone

now_utc = datetime.now(timezone.utc)
print(now_utc.isoformat())

d = datetime.strptime("21/12/2026", "%d/%m/%Y").date()   # parse: string -> date
print(d, d.strftime("%Y-%m-%d"), d.isoformat())          # format: date -> string
print(date.fromisoformat("2026-12-21") + timedelta(days=10))
print((date(2026, 12, 31) - date(2026, 12, 21)).days)    # difference in days

# COMMAND ----------

# MAGIC %md
# MAGIC ### A5. Generators — process data without loading it all into memory
# MAGIC `yield` returns one item at a time. Same idea as reading a huge file in chunks.

# COMMAND ----------

def read_in_batches(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]

for batch in read_in_batches(list(range(7)), 3):
    print(batch)

squares = (x * x for x in range(5))   # generator expression: ( ) instead of [ ]
print(sum(squares))

# COMMAND ----------

# MAGIC %md
# MAGIC ### A6. Classes — just enough to read & write pipeline code
# MAGIC A class bundles **data (attributes)** + **behaviour (methods)**. Frameworks (like your ENBD ETL framework) are built from classes.

# COMMAND ----------

class TableLoader:
    def __init__(self, table_name: str, mode: str = "append"):
        self.table_name = table_name          # attribute
        self.mode = mode
        self.rows_loaded = 0

    def load(self, rows: list) -> int:        # method
        self.rows_loaded += len(rows)
        return self.rows_loaded

    def __repr__(self):
        return f"TableLoader({self.table_name!r}, mode={self.mode!r})"

loader = TableLoader("silver.orders")
loader.load([1, 2, 3]); loader.load([4])
print(loader, loader.rows_loaded)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part B — Problems
# MAGIC 1–3 easy · 4–7 medium · 8–10 interview-style. Each has a **Hint** — read it only when stuck.

# COMMAND ----------

# MAGIC %md
# MAGIC ### P1. First non-repeating character
# MAGIC `"aabbcdc"` → `"d"`. Return `None` if none.
# MAGIC <details><summary>Hint</summary>Count first (Counter), then loop over the string in order.</details>

# COMMAND ----------

def first_unique_char(s: str):
    counts = Counter(s)
    for ch in s:
        if counts[ch] == 1:
            return ch
    return None

assert first_unique_char("aabbcdc") == "d"
assert first_unique_char("aabb") is None
print("✅ P1")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P2. Group records by key
# MAGIC Return `{status: [ids...]}` keeping input order of ids.
# MAGIC <details><summary>Hint</summary>defaultdict(list)</details>

# COMMAND ----------

def group_ids_by_status(records: list) -> dict:
    groups = defaultdict(list)
    for r in records:
        groups[r["status"]].append(r["id"])
    return dict(groups)

recs = [{"id": 1, "status": "ok"}, {"id": 2, "status": "fail"}, {"id": 3, "status": "ok"}]
assert group_ids_by_status(recs) == {"ok": [1, 3], "fail": [2]}
print("✅ P2")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P3. Top N products by sales
# MAGIC Sort by amount **desc**, ties broken by name **asc**. Return list of names.
# MAGIC <details><summary>Hint</summary>sorted(..., key=lambda x: (-x["amount"], x["name"]))</details>

# COMMAND ----------

def top_n(sales: list, n: int) -> list:
    ranked = sorted(sales, key=lambda x: (-x["amount"], x["name"]))
    return [x["name"] for x in ranked[:n]]

sales = [{"name": "pen", "amount": 50}, {"name": "bag", "amount": 90},
         {"name": "cup", "amount": 50}, {"name": "hat", "amount": 10}]
assert top_n(sales, 3) == ["bag", "cup", "pen"]
print("✅ P3")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P4. Normalise dates from mixed formats
# MAGIC Accept `YYYY-MM-DD`, `DD/MM/YYYY`, `DD-Mon-YYYY` (e.g. `05-Jan-2026`). Return ISO string `YYYY-MM-DD`, or `None` if unparseable.
# MAGIC <details><summary>Hint</summary>Loop over a list of formats; try strptime; on ValueError try the next.</details>

# COMMAND ----------

def normalise_date(value: str):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return None

assert normalise_date("2026-01-05") == "2026-01-05"
assert normalise_date("05/01/2026") == "2026-01-05"
assert normalise_date("05-Jan-2026") == "2026-01-05"
assert normalise_date("31/02/2026") is None
assert normalise_date("hello") is None
print("✅ P4")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P5. Read a JSON Lines file, skip bad lines
# MAGIC Return `(records, bad_line_count)`. Blank lines are ignored (not counted as bad).
# MAGIC <details><summary>Hint</summary>json.loads per line inside try/except json.JSONDecodeError.</details>

# COMMAND ----------

def read_jsonl(path) -> tuple:
    records, bad = [], 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                bad += 1
    return records, bad

p = Path(tempfile.mkdtemp()) / "in.jsonl"
p.write_text('{"id": 1}\n{bad json}\n\n{"id": 2}\n')
assert read_jsonl(p) == ([{"id": 1}, {"id": 2}], 1)
print("✅ P5")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P6. Write records to CSV and read them back with correct types
# MAGIC `write_csv(records, path)` then `read_csv_typed(path)` must return `id` as int and `amount` as float.
# MAGIC <details><summary>Hint</summary>DictWriter / DictReader; convert in a comprehension after reading.</details>

# COMMAND ----------

def write_csv(records: list, path) -> None:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        w.writeheader()
        w.writerows(records)

def read_csv_typed(path) -> list:
    with open(path) as f:
        return [{"id": int(r["id"]), "amount": float(r["amount"])} for r in csv.DictReader(f)]

out = Path(tempfile.mkdtemp()) / "out.csv"
data = [{"id": 1, "amount": 9.5}, {"id": 2, "amount": 20.0}]
write_csv(data, out)
assert read_csv_typed(out) == data
print("✅ P6")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P7. Days between events per user
# MAGIC Input: list of `(user, "YYYY-MM-DD")`, unsorted. Return `{user: [gaps in days between consecutive events]}`.
# MAGIC This is `LAG()` in Python.
# MAGIC <details><summary>Hint</summary>Group by user, sort each user's dates, then compare neighbours with zip(dates, dates[1:]).</details>

# COMMAND ----------

def gaps_per_user(events: list) -> dict:
    by_user = defaultdict(list)
    for user, d in events:
        by_user[user].append(date.fromisoformat(d))
    result = {}
    for user, dates in by_user.items():
        dates.sort()
        result[user] = [(b - a).days for a, b in zip(dates, dates[1:])]
    return result

ev = [("a", "2026-01-10"), ("a", "2026-01-01"), ("b", "2026-02-01"), ("a", "2026-01-15")]
assert gaps_per_user(ev) == {"a": [9, 5], "b": []}
print("✅ P7")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P8. Batch generator
# MAGIC Write a **generator** that yields lists of size `n` from any iterable (even one with no `len()`, like a file).
# MAGIC <details><summary>Hint</summary>Build a list; when it reaches n, yield it and start a new one; yield the leftover at the end if not empty.</details>

# COMMAND ----------

def batched(iterable, n: int):
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) == n:
            yield batch
            batch = []
    if batch:
        yield batch

assert list(batched(range(7), 3)) == [[0, 1, 2], [3, 4, 5], [6]]
assert list(batched([], 3)) == []
import types; assert isinstance(batched([1], 1), types.GeneratorType), "must use yield"
print("✅ P8")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P9. Merge overlapping date ranges (classic interview)
# MAGIC Input: list of `(start, end)` integers (think day numbers), unsorted. Merge overlapping **or touching** ranges.
# MAGIC `[(1,3),(2,6),(8,10),(10,12),(15,18)]` → `[(1,6),(8,12),(15,18)]`
# MAGIC <details><summary>Hint</summary>Sort by start. Keep a result list; if the current start ≤ last end, extend the last end with max(); else append.</details>

# COMMAND ----------

def merge_ranges(ranges: list) -> list:
    merged = []
    for start, end in sorted(ranges):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged

assert merge_ranges([(1, 3), (2, 6), (8, 10), (10, 12), (15, 18)]) == [(1, 6), (8, 12), (15, 18)]
assert merge_ranges([(5, 7), (1, 2)]) == [(1, 2), (5, 7)]
assert merge_ranges([]) == []
print("✅ P9")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P10. Data-quality checker class (Silver-layer design)
# MAGIC Build `DQChecker` with:
# MAGIC - `__init__(self, rules)` — `rules` is a dict `{rule_name: function(record) -> bool}`
# MAGIC - `validate(self, records)` → returns `(good, bad)` where each bad record gets a `"_dq_errors"` list of failed rule names (sorted)
# MAGIC - attribute `self.stats` → `{"total": .., "good": .., "bad": ..}` updated by `validate`
# MAGIC - Rules must not crash the checker: if a rule raises an exception, count it as failed.
# MAGIC <details><summary>Hint</summary>For each record loop over rules.items(); wrap each rule call in try/except Exception. Copy the record ({**r}) before adding _dq_errors.</details>

# COMMAND ----------

class DQChecker:
    def __init__(self, rules: dict):
        self.rules = rules
        self.stats = {"total": 0, "good": 0, "bad": 0}

    def _failed_rules(self, record: dict) -> list:
        failed = []
        for name, rule in self.rules.items():
            try:
                ok = rule(record)
            except Exception:          # a crashing rule counts as a failure
                ok = False
            if not ok:
                failed.append(name)
        return sorted(failed)

    def validate(self, records: list):
        good, bad = [], []
        for r in records:
            errors = self._failed_rules(r)
            if errors:
                bad.append({**r, "_dq_errors": errors})   # copy, don't mutate input
            else:
                good.append(r)
        self.stats = {"total": len(records), "good": len(good), "bad": len(bad)}
        return good, bad

rules = {
    "id_not_null": lambda r: r.get("id") is not None,
    "amount_positive": lambda r: r["amount"] > 0,          # raises KeyError if amount missing
}
checker = DQChecker(rules)
good, bad = checker.validate([
    {"id": 1, "amount": 10},
    {"id": None, "amount": 5},
    {"id": 3},
    {"id": None, "amount": -1},
])
assert good == [{"id": 1, "amount": 10}]
assert bad == [
    {"id": None, "amount": 5, "_dq_errors": ["id_not_null"]},
    {"id": 3, "_dq_errors": ["amount_positive"]},
    {"id": None, "amount": -1, "_dq_errors": ["amount_positive", "id_not_null"]},
]
assert checker.stats == {"total": 4, "good": 1, "bad": 3}
print("✅ P10")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Interview check (answer out loud)
# MAGIC 1. Why catch specific exceptions instead of a bare `except:`?
# MAGIC 2. List comprehension `[...]` vs generator expression `(...)` — when does the difference matter?
# MAGIC 3. Why store timestamps in UTC?
# MAGIC 4. What is JSON Lines and why is it preferred over one big JSON array for raw data?
# MAGIC 5. In P10, why should a broken rule be counted as a failure rather than crash the pipeline? When *should* the pipeline stop?
