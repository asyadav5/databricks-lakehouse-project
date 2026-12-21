# Databricks notebook source
# MAGIC %md
# MAGIC # SOLUTIONS — day03_python_for_pipelines
# MAGIC Open only after you've passed the tests or been stuck 20+ minutes.
# MAGIC Compare approaches; don't copy-paste.

# COMMAND ----------

# MAGIC %md
# MAGIC # Day 3 — Python for Data Pipelines
# MAGIC **Covers syllabus #7–9:** APIs with `requests` · retries & backoff · pagination · incremental loads · logging · idempotent writes · schema drift · PII masking
# MAGIC
# MAGIC After this notebook you fill in `notebooks/01_bronze/bronze_ingest` using these same functions.
# MAGIC Commit message when done: `day03 python for pipelines`

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part A — Refresher

# COMMAND ----------

# MAGIC %md
# MAGIC ### A1. Calling an API with `requests`
# MAGIC | Concept | Why it matters |
# MAGIC |---|---|
# MAGIC | `timeout=` | Without it, a hung API hangs your job forever |
# MAGIC | `raise_for_status()` | Turns 4xx/5xx into an exception instead of silently bad data |
# MAGIC | `params=` | Query string built safely (encoding handled) |
# MAGIC | `headers=` | Auth tokens go here — **never** hard-coded; read from secrets |
# MAGIC | Status codes | 200 OK · 401/403 auth · 404 not found · 429 rate-limited (retry later) · 5xx server error (retry) |

# COMMAND ----------

import requests

try:
    resp = requests.get("https://fakestoreapi.com/products", params={"limit": 2}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    print(resp.status_code, len(data), "records;", "first keys:", list(data[0].keys()))
except requests.exceptions.RequestException as e:
    print("API not reachable from this compute (note it for the Bronze design):", type(e).__name__, e)

# COMMAND ----------

# MAGIC %md
# MAGIC ### A2. Logging instead of `print`
# MAGIC Logs have levels (DEBUG < INFO < WARNING < ERROR), timestamps, and can be shipped to monitoring. `print` can't.

# COMMAND ----------

import logging

logger = logging.getLogger("bronze_ingest")
if not logger.handlers:
    h = logging.StreamHandler()
    h.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s"))
    logger.addHandler(h)
logger.setLevel(logging.INFO)

logger.info("Starting ingestion for endpoint=%s", "products")
logger.warning("Retrying after timeout (attempt %d)", 2)
logger.debug("This is hidden at INFO level")

# COMMAND ----------

# MAGIC %md
# MAGIC ### A3. Retries with exponential backoff
# MAGIC Wait 1s → 2s → 4s between attempts. Gives a struggling API time to recover; avoids hammering it.
# MAGIC Retry **transient** errors (timeouts, 429, 5xx). Do **not** retry 400/401/404 — they'll never succeed.

# COMMAND ----------

# MAGIC %md
# MAGIC ### A4. Testable design: inject dependencies
# MAGIC Functions below take `fetch_fn` / `sleep_fn` as arguments. In production you pass the real ones; in tests you pass fakes — so you can test retry logic **without network and without waiting**. Interviewers love this.

# COMMAND ----------

def fake_api_factory(pages):
    """Returns a fake fetch_page(page_number) for testing pagination."""
    def fetch_page(page):
        return pages[page - 1] if page <= len(pages) else []
    return fetch_page

fetch_page = fake_api_factory([[{"id": 1}, {"id": 2}], [{"id": 3}]])
print(fetch_page(1), fetch_page(2), fetch_page(3))

# COMMAND ----------

# MAGIC %md
# MAGIC ### A5. Watermarks = incremental loading
# MAGIC Store the max `updated_at` you've loaded. Next run, ask only for records **after** it. Same idea as an incremental refresh range in Power BI.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part B — Problems

# COMMAND ----------

# MAGIC %md
# MAGIC ### P1. Build a URL safely
# MAGIC `build_url("https://api.x.com/", "/orders", {"page": 2, "q": "a b"})` → `"https://api.x.com/orders?page=2&q=a+b"`
# MAGIC Handle extra slashes; no `?` when params is empty/None.
# MAGIC <details><summary>Hint</summary>urllib.parse.urlencode; base.rstrip("/") + "/" + endpoint.lstrip("/")</details>

# COMMAND ----------

from urllib.parse import urlencode

def build_url(base: str, endpoint: str, params: dict = None) -> str:
    url = base.rstrip("/") + "/" + endpoint.lstrip("/")
    return f"{url}?{urlencode(params)}" if params else url

assert build_url("https://api.x.com/", "/orders", {"page": 2, "q": "a b"}) == "https://api.x.com/orders?page=2&q=a+b"
assert build_url("https://api.x.com", "orders") == "https://api.x.com/orders"
print("✅ P1")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P2. Backoff schedule
# MAGIC `backoff_delays(4, base=1, cap=5)` → `[1, 2, 4, 5]` (doubles, never above cap)

# COMMAND ----------

def backoff_delays(retries: int, base: float = 1, cap: float = 60) -> list:
    return [min(base * 2 ** i, cap) for i in range(retries)]

assert backoff_delays(4, base=1, cap=5) == [1, 2, 4, 5]
assert backoff_delays(3, base=2) == [2, 4, 8]
assert backoff_delays(0) == []
print("✅ P2")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P3. Retry wrapper
# MAGIC `call_with_retry(fn, max_attempts, retry_on, sleep_fn)`:
# MAGIC - call `fn()`; if it raises an exception whose type is in `retry_on`, sleep (use `backoff_delays`) and try again
# MAGIC - any **other** exception → raise immediately (no retry)
# MAGIC - after `max_attempts` failures → raise the last exception
# MAGIC <details><summary>Hint</summary>for attempt in range(max_attempts): try: return fn() except retry_on as e: if last attempt raise; sleep_fn(delays[attempt])</details>

# COMMAND ----------

import time

def call_with_retry(fn, max_attempts=3, retry_on=(TimeoutError,), sleep_fn=None):
    sleep_fn = sleep_fn or time.sleep
    delays = backoff_delays(max_attempts - 1)
    for attempt in range(max_attempts):
        try:
            return fn()
        except retry_on as e:              # only transient errors are retried
            if attempt == max_attempts - 1:
                raise
            logger.warning("Attempt %d failed (%s); retrying in %ss", attempt + 1, e, delays[attempt])
            sleep_fn(delays[attempt])

# --- tests: fake function that fails twice then succeeds
calls, sleeps = {"n": 0}, []
def flaky():
    calls["n"] += 1
    if calls["n"] < 3:
        raise TimeoutError("slow")
    return "data"
assert call_with_retry(flaky, 3, (TimeoutError,), sleeps.append) == "data"
assert calls["n"] == 3 and sleeps == [1, 2]

def always_404():
    raise ValueError("404")            # not retryable
try:
    call_with_retry(always_404, 3, (TimeoutError,), lambda s: None); raise AssertionError("should raise")
except ValueError:
    pass

def always_timeout():
    raise TimeoutError("down")
try:
    call_with_retry(always_timeout, 2, (TimeoutError,), lambda s: None); raise AssertionError("should raise")
except TimeoutError:
    pass
print("✅ P3")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P4. Paginate until an empty page
# MAGIC `fetch_all(fetch_page, max_pages)` → all records from page 1, 2, 3… until a page is empty.
# MAGIC Raise `RuntimeError` if `max_pages` is reached without an empty page (protects against infinite loops).

# COMMAND ----------

def fetch_all(fetch_page, max_pages: int = 100) -> list:
    records = []
    for page in range(1, max_pages + 1):
        batch = fetch_page(page)
        if not batch:
            return records
        records.extend(batch)
    raise RuntimeError(f"Reached max_pages={max_pages} without an empty page")

assert fetch_all(fake_api_factory([[{"id": 1}, {"id": 2}], [{"id": 3}]])) == [{"id": 1}, {"id": 2}, {"id": 3}]
assert fetch_all(fake_api_factory([])) == []
try:
    fetch_all(lambda p: [{"id": p}], max_pages=5); raise AssertionError("should raise")
except RuntimeError:
    pass
print("✅ P4")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P5. Incremental load with a watermark
# MAGIC Return `(new_records, new_watermark)`: records with `updated_at` **strictly greater** than `watermark`.
# MAGIC If nothing new, the watermark stays the same. `watermark=None` means first (full) load.

# COMMAND ----------

def incremental(records: list, watermark):
    new = [r for r in records if watermark is None or r["updated_at"] > watermark]
    new_wm = max((r["updated_at"] for r in new), default=watermark)
    return new, new_wm

recs = [{"id": 1, "updated_at": "2026-01-01"}, {"id": 2, "updated_at": "2026-01-03"},
        {"id": 3, "updated_at": "2026-01-02"}]
assert incremental(recs, "2026-01-01") == ([{"id": 2, "updated_at": "2026-01-03"},
                                            {"id": 3, "updated_at": "2026-01-02"}], "2026-01-03")
assert incremental(recs, "2026-01-05") == ([], "2026-01-05")
assert incremental(recs, None)[1] == "2026-01-03"
print("✅ P5")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P6. Idempotent batch write
# MAGIC `write_batch(records, base_dir, endpoint, batch_id)` writes JSON Lines to `base_dir/endpoint/batch_id=<id>.jsonl` and returns `(path, written)`.
# MAGIC If the file already exists → **don't overwrite**, return `written=False`. Running twice must give the same result.

# COMMAND ----------

import json, tempfile
from pathlib import Path

def write_batch(records: list, base_dir, endpoint: str, batch_id: str):
    path = Path(base_dir) / endpoint / f"batch_id={batch_id}.jsonl"
    if path.exists():                      # idempotent: never overwrite a landed batch
        return path, False
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    return path, True

base = Path(tempfile.mkdtemp())
path1, w1 = write_batch([{"id": 1}], base, "orders", "b001")
path2, w2 = write_batch([{"id": 999}], base, "orders", "b001")
assert w1 is True and w2 is False and path1 == path2
assert path1 == base / "orders" / "batch_id=b001.jsonl"
assert path1.read_text().strip() == '{"id": 1}'
print("✅ P6")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P7. Detect schema drift
# MAGIC Compare `expected` columns with the keys found across **all** records. Return `{"added": [...], "missing": [...]}` sorted.

# COMMAND ----------

def schema_drift(records: list, expected: list) -> dict:
    found = set().union(*(r.keys() for r in records)) if records else set()
    exp = set(expected)
    return {"added": sorted(found - exp), "missing": sorted(exp - found)}

recs = [{"id": 1, "name": "a"}, {"id": 2, "name": "b", "loyalty_tier": "gold"}]
assert schema_drift(recs, ["id", "name", "email"]) == {"added": ["loyalty_tier"], "missing": ["email"]}
assert schema_drift(recs[:1], ["id", "name"]) == {"added": [], "missing": []}
print("✅ P7")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P8. Mask PII before it leaves Bronze
# MAGIC - email `ajeet.yadav@gmail.com` → `a***@gmail.com`
# MAGIC - phone `+971501234567` → `*********4567` (keep last 4, same length)
# MAGIC - return a **new** dict; don't change the input; leave missing/None fields as they are

# COMMAND ----------

def mask_pii(record: dict) -> dict:
    out = dict(record)                      # copy: never mutate input
    email = out.get("email")
    if email:
        local, _, domain = email.partition("@")
        out["email"] = f"{local[:1]}***@{domain}"
    phone = out.get("phone")
    if phone:
        out["phone"] = "*" * (len(phone) - 4) + phone[-4:]
    return out

src = {"id": 1, "email": "ajeet.yadav@gmail.com", "phone": "+971501234567"}
assert mask_pii(src) == {"id": 1, "email": "a***@gmail.com", "phone": "*********4567"}
assert src["email"] == "ajeet.yadav@gmail.com", "input must not change"
assert mask_pii({"id": 2, "email": None}) == {"id": 2, "email": None}
print("✅ P8")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P9. Ingestion summary for logging/monitoring
# MAGIC `summarise_run(endpoint, records, bad_count, start, end)` → dict with
# MAGIC `endpoint, records, bad_records, bad_pct (2 decimals), duration_sec (float), status`
# MAGIC Status: `"FAILED"` if no records, `"WARNING"` if bad_pct > 5, else `"SUCCESS"`. Also `logger.info` the summary.

# COMMAND ----------

from datetime import datetime

def summarise_run(endpoint, records, bad_count, start: datetime, end: datetime) -> dict:
    total = len(records) + bad_count
    bad_pct = round(bad_count / total * 100, 2) if total else 0.0
    if not records:
        status = "FAILED"
    elif bad_pct > 5:
        status = "WARNING"
    else:
        status = "SUCCESS"
    summary = {"endpoint": endpoint, "records": len(records), "bad_records": bad_count,
               "bad_pct": bad_pct, "duration_sec": (end - start).total_seconds(), "status": status}
    logger.info("Run summary: %s", summary)
    return summary

s = summarise_run("orders", [{}] * 95, 5, datetime(2026, 1, 1, 10, 0, 0), datetime(2026, 1, 1, 10, 0, 12))
assert s == {"endpoint": "orders", "records": 95, "bad_records": 5, "bad_pct": 5.0,
             "duration_sec": 12.0, "status": "SUCCESS"}
assert summarise_run("x", [{}] * 9, 1, datetime(2026, 1, 1), datetime(2026, 1, 1))["status"] == "WARNING"
assert summarise_run("x", [], 0, datetime(2026, 1, 1), datetime(2026, 1, 1))["status"] == "FAILED"
print("✅ P9")

# COMMAND ----------

# MAGIC %md
# MAGIC ### P10. Put it together — `ApiIngestor` class
# MAGIC Uses your P3, P4, P5, P6 functions.
# MAGIC - `__init__(self, fetch_page, base_dir, endpoint, sleep_fn)`
# MAGIC - `run(self, batch_id, watermark)` → fetch all pages (each page call wrapped in `call_with_retry`), apply `incremental`, `write_batch`, return `{"written": bool, "count": int, "watermark": str}`
# MAGIC <details><summary>Hint</summary>fetch_all(lambda p: call_with_retry(lambda: self.fetch_page(p), 3, (TimeoutError,), self.sleep_fn))</details>

# COMMAND ----------

class ApiIngestor:
    def __init__(self, fetch_page, base_dir, endpoint: str, sleep_fn=None):
        self.fetch_page = fetch_page
        self.base_dir = base_dir
        self.endpoint = endpoint
        self.sleep_fn = sleep_fn

    def _fetch_page_with_retry(self, page: int):
        return call_with_retry(lambda: self.fetch_page(page), 3, (TimeoutError,), self.sleep_fn)

    def run(self, batch_id: str, watermark):
        records = fetch_all(self._fetch_page_with_retry)
        new, new_wm = incremental(records, watermark)
        _, written = write_batch(new, self.base_dir, self.endpoint, batch_id)
        return {"written": written, "count": len(new), "watermark": new_wm}

attempts = {"n": 0}
pages = [[{"id": 1, "updated_at": "2026-01-01"}, {"id": 2, "updated_at": "2026-01-05"}]]
def unreliable_page(p):
    attempts["n"] += 1
    if attempts["n"] == 1:
        raise TimeoutError("first call times out")
    return pages[p - 1] if p <= len(pages) else []

ing = ApiIngestor(unreliable_page, Path(tempfile.mkdtemp()), "orders", sleep_fn=lambda s: None)
r1 = ing.run("b1", watermark="2026-01-02")
assert r1 == {"written": True, "count": 1, "watermark": "2026-01-05"}
r2 = ing.run("b1", watermark="2026-01-02")
assert r2["written"] is False, "same batch_id must not be written twice"
print("✅ P10")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Interview check (answer out loud)
# MAGIC 1. Which HTTP errors would you retry and which not? Why?
# MAGIC 2. What does "idempotent" mean for a pipeline, and how did P6 achieve it?
# MAGIC 3. What's a watermark? What goes wrong if two records share the watermark timestamp and one arrives late? (hint: `>` vs `>=` + dedupe downstream)
# MAGIC 4. Why mask PII as early as possible?
# MAGIC 5. Why did we inject `fetch_page` and `sleep_fn` instead of calling `requests` and `time.sleep` directly?
