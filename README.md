# Order reconciliation with Python and SQLite

Personal portfolio project · Data quality and delivery performance

In this simulation, a warehouse exported 2,400 orders. The receiving system reported the same number of orders and the same 122,592 delivered units. Comparing individual orders revealed **24 changed values across 24 orders**. Six orders lost their on-time, in-full (OTIF) status.

| Metric | Source | Received |
| --- | ---: | ---: |
| Orders | 2,400 | 2,400 |
| Units delivered | 122,592 | 122,592 |
| Orders on time and in full | 1,873 | 1,867 |
| OTIF rate | 78.04% | 77.79% |

The OTIF rate fell by **0.25 percentage points**. Both files use synthetic data. No employer data is included.

## Run locally

Use Python 3.10 or newer. No external packages are required. From the project root, run

```sh
python run.py info
python run.py python
python run.py sql
python -m unittest discover -v
```

The Python and SQL commands regenerate [python_results.csv](python_results.csv) and [sql_results.csv](sql_results.csv) respectively. The sample results are included for review.

## Repository guide

| Component | Location | Role |
| --- | --- | --- |
| Python comparison and shared validation | [work/compare.py](work/compare.py) | Checks required keys and order IDs, then reports changed cells |
| SQL OTIF impact | [work/impact.sql](work/impact.sql) | Computes both status flags and returns only orders whose status changed |
| Runner | [run.py](run.py) | Calls `validate_orders()` inside `impact()` before executing SQL |
| Acceptance tests | [checks/test_reconciliation.py](checks/test_reconciliation.py) | Verifies comparison rules and OTIF results |
| Regression tests | [checks/test_regressions.py](checks/test_regressions.py) | Checks region changes, blank IDs, padded IDs and missing fields |
| Audit notes | [work/decisions.md](work/decisions.md) | Explains the validation policy, two examples and the release decision |

## Rules

- Each row must contain all required fields. Each file must have unique, nonblank order IDs. Both sets of IDs must match. Both commands reject leading and trailing whitespace so that Python and SQLite match the same orders.
- Python compares the six non-key fields as strings and returns one `(OrderID, field, before, after)` tuple per change.
- SQLite counts an order as successful when `DeliveryDate <= PromisedDate` and `OrderedQty = DeliveredQty`. Dates are assumed to be valid ISO dates and quantities are assumed to be integers.
- Both commands validate the inputs through Python. Running the SQL file alone bypasses that validation.

## Data and test coverage

The project builds on two supplied synthetic exports, a command-line runner and eight acceptance tests. Six regression tests cover input validation and changes that leave delivery status unchanged.
