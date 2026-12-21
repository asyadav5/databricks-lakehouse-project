# Tests

Unit tests for transformation logic go here (added in week 2, used later by CI/CD).

Pattern: keep transformations as pure functions (DataFrame in → DataFrame out), then test them with small in-memory DataFrames:

```python
def test_dedupe_keeps_latest(spark):
    ...
```

Run locally: `pip install -r requirements.txt && pytest`
