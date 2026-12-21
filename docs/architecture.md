# Architecture & Design Decisions

> Fill this in as you build. Interviewers care more about the **why** than the code.

## 1. Business problem
_What question does the Gold layer answer? Who uses it?_

## 2. Source
- API: Fake Store API (`https://fakestoreapi.com`) — products, users, carts
- Volume / frequency: _
- Known data issues: _

## 3. Why medallion (Bronze / Silver / Gold)?
_Your answer. Hint: replayability, separation of concerns, debugging, mapping to raw → enhancement → business → consumption._

## 4. Bronze decisions
- Append-only or overwrite? Why?
- Ingestion metadata columns: `_ingested_at`, `_source`, `_batch_id` — why each?
- What happens if the same batch is loaded twice? (idempotency)

## 5. Silver decisions
- How are duplicates handled?
- Why MERGE instead of overwrite?
- What counts as a bad record? Where does it go?
- Schema drift: what happens if the API adds a field?

## 6. Gold decisions
- Grain of the fact table:
- Dimensions:
- SCD type for dim_customer and why:

## 7. Failure scenarios
| Failure | Impact | How the pipeline handles it |
|---|---|---|
| API timeout / 5xx | | |
| Job fails halfway through Silver | | |
| Duplicate records from source | | |
| Late-arriving data | | |

## 8. Performance & cost
_Partitioning/clustering choice, file sizes, what you measured._

## 9. What I'd do differently in production
_ADLS + ADF/Workflows, CI/CD with Asset Bundles, service principals, Key Vault, monitoring/alerts._
