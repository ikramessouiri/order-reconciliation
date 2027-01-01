# Review notes

## Shared validation

Both `compare()` and `impact()` call `validate_orders()`. Missing required keys, blank or padded IDs, duplicate IDs within a file and mismatched ID sets raise `ValueError`. The strict whitespace rule prevents a case where Python matched a trimmed identifier while SQLite silently omitted the order. In a regression check, padding `D0060` previously reduced the SQL output from six orders to five.

## Two examples

- **D0060** had 42 units delivered in the source and 41 in the received file. Its OTIF status changed from 1 to 0.
- **D0425** changed region from Fes to Casablanca. Python flagged the change. Delivery timing and quantities stayed the same, so the OTIF status did not change.

## Impact and release decision

Both exports contain 2,400 orders and 122,592 delivered units. Python found 24 changed values across 24 orders. SQL identified six changes from pass to fail. The count of successful orders fell from 1,873 (78.04%) to 1,867 (77.79%), a decrease of 0.25 percentage points.

Hold the report until the operations team reviews the 24 differences, confirms the six status changes and checks the upstream export process. The analysis identifies discrepancies without establishing their cause.

## Regression coverage

The six additional tests cover a region change that leaves OTIF unchanged, a blank received ID, padded IDs in both paths and missing fields in both paths.
