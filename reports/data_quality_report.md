# Data Quality & Reconciliation Report

- **Run Timestamp (UTC)**: `2026-12-10 07:30:12 UTC`
- **Source CSV**: `data\raw\kaggle_retail_sales.csv`
- **Reconciliation Status**: **PASS** (Variance: `0.000000%`, Threshold: `<= 0.100000%`)

## 1. Row Count & Sales Reconciliation Bridge

| Stage | Row Count | Net Sales (USD) | Notes |
|---|---:|---:|---|
| Raw CSV Input | 5,049 | $2,802,801.45 | Parseable monetary rows before deduplication/validation |
| Quarantined / Excluded Rows | -38 | — | Null criticals, bad dates/amounts, invalid negatives, duplicates |
| Cleaned Pandas Output (`fact_sales.csv`) | 5,011 | $2,791,954.80 | Includes 174 legitimate return lines |
| SQL Warehouse Verification (`FACT_SALES`) | 5,011 | $2,791,954.80 | Exact parity with cleaned source (`0.000000%` diff) |

## 2. Key Test-Case Audit Results

| Test Case | Detected Count | Action Taken |
|---|---:|---|
| Null Critical Fields (`order_id`, `order_date`, `product_id`, `sales_amount`) | 9 | Quarantined (`NULL_CRITICAL_FIELD`) |
| Null Non-Critical Fields (`customer_id`, `customer_name`, etc.) | 6 | Imputed (`CUST-UNKNOWN` / `Walk-In Customer`) & retained |
| Exact Duplicate Rows | 15 | Deduplicated (`DUPLICATE_ROW`) keeping first occurrence |
| Invalid Negative Amounts (Completed orders / negative unit price) | 6 | Quarantined (`INVALID_NEGATIVE_AMOUNT`) |
| Valid Customer Returns (`order_status = Returned`) | 174 | Retained & flagged (`is_return = 1`) for Return Rate KPI |
| Invalid Date Formats (`2025-02-30`, etc.) | 5 | Quarantined (`INVALID_DATE_FORMAT`) |
| Standardized Multi-Format Dates (`MM/DD/YYYY`, `DD-Mon-YYYY`) | 356 | Converted to ISO `YYYY-MM-DD` |
| Currency String Cleanup (`$1,249.50`) | 119 | Stripped currency symbols/commas |
| Invalid Amount Format Strings (`N/A`, `ERROR`) | 3 | Quarantined (`INVALID_AMOUNT_FORMAT`) |
| Region Slicer Normalization (` west `, `WEST`, `w.`, `SOUTH-US`) | 106 | Canonicalized to `West`, `East`, `Central`, `South` |

## 3. Quarantine Breakdown by Reason Code

| Reason Code | Rows |
|---|---:|
| `DUPLICATE_ROW` | 15 |
| `NULL_CRITICAL_FIELD` | 9 |
| `INVALID_NEGATIVE_AMOUNT` | 6 |
| `INVALID_DATE_FORMAT` | 5 |
| `INVALID_AMOUNT_FORMAT` | 3 |
