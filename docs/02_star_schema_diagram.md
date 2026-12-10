# Star Schema & Data Architecture — Sales Performance Dashboard

## 1. End-to-End Architecture Flow

```mermaid
flowchart LR
    A["Kaggle Retail CSV<br/>(data/raw/kaggle_retail_sales.csv)"] --> B["Python Pandas ETL<br/>(src/clean_retail_data.py)"]
    B -->|"Valid Records"| C["Cleaned Fact & Dim CSVs<br/>(data/processed/)"]
    B -->|"Anomalies & Bad Rows"| D["Quarantine & Audit Logs<br/>(data/quarantine/ & reports/)"]
    C --> E["Oracle SQL Staging & Star Schema<br/>(sql/oracle/01..02)"]
    E --> F["Oracle Analytical Views<br/>(sql/oracle/03..04)"]
    E --> G["Reconciliation Audit<br/>(sql/oracle/05_reconciliation_checks.sql)"]
    F --> H["Power BI Semantic Model<br/>(powerbi/Sales_Performance_Dashboard.pbip)"]
```

---

## 2. Star Schema ER Diagram

The warehouse follows a **Kimball Star Schema** centered on `FACT_SALES` at the **order line-item grain** (`ORDER_ID` + `LINE_ITEM_NO` / `PRODUCT_KEY`).

```mermaid
erDiagram
    FACT_SALES {
        NUMBER sales_fact_id PK
        VARCHAR2 order_id
        NUMBER line_item_no
        NUMBER date_key FK
        NUMBER customer_key FK
        NUMBER product_key FK
        NUMBER region_key FK
        VARCHAR2 sales_channel
        NUMBER quantity
        NUMBER unit_price
        NUMBER discount_pct
        NUMBER gross_amount
        NUMBER net_sales_amount
        NUMBER cost_amount
        NUMBER profit_amount
        NUMBER is_return
        TIMESTAMP etl_loaded_at
    }

    DIM_DATE {
        NUMBER date_key PK "YYYYMMDD"
        DATE full_date
        NUMBER year_num
        NUMBER quarter_num
        VARCHAR2 quarter_label "e.g. 2025-Q1"
        NUMBER month_num
        VARCHAR2 month_name
        VARCHAR2 year_month "YYYY-MM"
        NUMBER day_of_week
        VARCHAR2 day_name
        NUMBER is_weekend
    }

    DIM_CUSTOMER {
        NUMBER customer_key PK
        VARCHAR2 customer_id UK
        VARCHAR2 customer_name
        VARCHAR2 segment "Consumer, Corporate, Home Office"
        TIMESTAMP created_at
    }

    DIM_PRODUCT {
        NUMBER product_key PK
        VARCHAR2 product_id UK
        VARCHAR2 product_name
        VARCHAR2 category
        VARCHAR2 sub_category
        NUMBER standard_cost
        TIMESTAMP created_at
    }

    DIM_REGION {
        NUMBER region_key PK
        VARCHAR2 region_code UK "REGION|STATE|CITY"
        VARCHAR2 region_name "East, West, Central, South"
        VARCHAR2 country
        VARCHAR2 state_province
        VARCHAR2 city
    }

    ETL_AUDIT_LOG {
        NUMBER audit_id PK
        VARCHAR2 batch_id
        VARCHAR2 source_name
        NUMBER raw_row_count
        NUMBER valid_row_count
        NUMBER rejected_row_count
        NUMBER source_total_sales
        NUMBER target_total_sales
        NUMBER variance_pct
        VARCHAR2 status
        TIMESTAMP run_timestamp
    }

    DIM_DATE ||--o{ FACT_SALES : "date_key"
    DIM_CUSTOMER ||--o{ FACT_SALES : "customer_key"
    DIM_PRODUCT ||--o{ FACT_SALES : "product_key"
    DIM_REGION ||--o{ FACT_SALES : "region_key"
```

---

## 3. Data Quality & Business Rules Summary

| Issue Type | Raw Example | Resolution Strategy | Disposition |
|---|---|---|---|
| **Null Critical Fields** | Missing `order_id`, `order_date`, `product_id`, or `sales_amount` | Cannot be aggregated reliably; log reason code `NULL_CRITICAL_FIELD` | **Quarantined** to `quarantine_rows.csv` |
| **Null Non-Critical Fields** | Missing `customer_name` or `customer_id` | Impute `CUST-UNKNOWN` / `"Walk-In Customer"` and log warning | **Retained & Flagged** |
| **Duplicate Rows** | Identical `(order_id, product_id, order_date, net_sales_amount)` | Keep first occurrence; log duplicates with reason `DUPLICATE_ROW` | **Deduplicated** |
| **Negative Amounts** | `sales_amount < 0` or `quantity < 0` | If `order_status == 'Returned'` and `unit_price > 0`, track as valid return (`is_return = 1`, netted/audited); if `unit_price <= 0` or corrupted negative price without return flag, quarantine (`INVALID_NEGATIVE_AMOUNT`) | **Split: Valid Return vs Quarantined Error** |
| **Date Format Errors** | `12/31/2025`, `31-Dec-2025`, `2025/12/31`, or invalid `'2025-02-30'` | Multi-format parser (`YYYY-MM-DD`, `MM/DD/YYYY`, `DD-Mon-YYYY`, `DD/MM/YYYY`); unparseable dates quarantined (`INVALID_DATE_FORMAT`) | **Normalized to `YYYY-MM-DD` or Quarantined** |
| **Currency / Numeric Strings** | `"$1,245.50"`, `" 450.00 USD "` | Strip `$`, `,`, `USD`, whitespace before casting to float/decimal | **Normalized** |
| **Region Slicer Dirty Values** | `" west "`, `"WEST"`, `"W."`, `"east"` | Canonicalize via lookup map (`West`, `East`, `Central`, `South`) | **Normalized** |
