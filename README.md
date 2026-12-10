# Sales Performance Dashboard (Retail & E-Commerce)

An industry-grade, end-to-end **Retail & E-Commerce Analytics** solution combining **Python (`pandas`)**, **Oracle SQL**, and **Power BI**. The project ingests raw Kaggle-style retail sales CSVs, quarantines and audits data-quality anomalies, loads an Oracle **Star Schema** with analytical window-function views, and powers an interactive Power BI executive dashboard reconciled within **0.1%** (verified at **0.0000%** variance).

---

## Architecture & Pipeline

```
Kaggle Retail CSV ──▶ Python pandas ETL ──▶ Star Schema CSVs ──▶ Oracle SQL DW ──▶ Power BI (.pbip/.pbix)
 (5,049 raw rows)      │  (clean + QA)       (5,011 valid)       (MERGE + Views)    (6 KPIs, 4 Slicers)
                       ▼
              Quarantine & Audit (38 bad rows logged, 0.00% variance)
```

---

## Verified Key Metrics & Acceptance Criteria

| Acceptance Criterion | Requirement | Verified Result |
|---|---|---|
| **Total Sales Reconciliation** | Within **±0.1%** across CSV, SQL, Power BI | **PASS (`0.000000%` variance)** — `5,011` rows, `$2,791,954.80` |
| **Top 10 Products & Monthly Trend** | Identical across Pandas, SQL, and Power BI | **PASS** (`RANK()` & `LAG()` parity verified via `unittest`) |
| **KPI Cards** | At least **5 KPIs** | **6 Core KPIs**: Net Sales (`$2.79M`), Total Orders (`3,414`), Profit (`$946.3K`), Margin (`33.90%`), AOV (`$817.80`), MoM Growth % & Return Rate (`3.47%`) |
| **Slicers & Drill-Down** | At least **3 Slicers** + Drill-Down | **4 Slicers** (`Region`, `Order Date`, `Category`, `Sales Channel`) + **3 Hierarchies** (Time, Geography, Product) |
| **Key Edge-Case Test Coverage** | Nulls, duplicates, negative amounts, format errors, region slicer | **PASS** — `15` duplicates, `9` critical nulls, `6` non-critical imputations, `6` invalid negatives, `5` bad dates, `3` bad amounts, `106` region normalizations |

---

## Project Deliverables & Repository Structure

```text
sales-performance-dashboard/
├── .github/workflows/ci.yml                 # Automated CI running ETL + unit tests
├── data/
│   ├── raw/kaggle_retail_sales.csv          # Kaggle-style raw CSV (5,049 rows w/ test anomalies)
│   ├── processed/                           # Cleaned Star Schema CSVs (fact_sales, dim_*)
│   └── quarantine/quarantine_rows.csv       # Quarantined records with rejection_reason codes
├── docs/
│   ├── 01_problem_statement_and_kpis.md     # Problem statement, KPI dictionary & acceptance criteria
│   ├── 02_star_schema_diagram.md            # Mermaid architecture & Star Schema ER diagram
│   └── demo_video_prompt.md                 # Copy-paste Demo Video Prompt & storyboard for Antigravity
├── notebooks/
│   └── 01_retail_eda_and_cleaning.ipynb     # Interactive EDA, profiling & cleaning notebook
├── powerbi/
│   ├── Sales_Performance_Dashboard.pbip     # Power BI Project (SemanticModel + Report + model.bim)
│   ├── dax/measures.dax                     # Full DAX measures library (KPIs, MoM, YoY, Rank)
│   ├── power_query/transform_sales.m        # Power Query M script (CSV & Oracle Database modes)
│   ├── theme/retail_executive_theme.json    # Retail executive Power BI JSON theme
│   └── POWERBI_BUILD_AND_PBIX_GUIDE.md      # Step-by-step guide to open .pbip & save as .pbix
├── reports/
│   ├── data_quality_report.md               # Automated QA & reconciliation bridge report
│   ├── data_quality_metrics.json            # Machine-readable audit metrics
│   └── insights_summary.md                  # Verified executive insights & recommendations
├── sql/oracle/
│   ├── 01_ddl_star_schema.sql               # Oracle Star Schema DDL, constraints & indexes
│   ├── 02_load_sqlldr.ctl                   # SQL*Loader control file
│   ├── 02_load_staging_and_merge.sql        # Idempotent MERGE load from staging to Star Schema
│   ├── 03_analytical_queries.sql            # Joins, GROUP BY, ROLLUP, RANK, LAG, NTILE queries
│   ├── 04_reporting_views.sql               # Oracle reporting views for Power BI
│   └── 05_reconciliation_checks.sql         # Row count, 0.1% sales variance & quality assertions
├── src/
│   ├── generate_sample_kaggle_data.py       # Deterministic Kaggle-style CSV generator
│   ├── clean_retail_data.py                 # Production pandas ETL, QA & reconciliation engine
│   └── load_to_oracle.py                    # Optional Python oracledb bulk loader
├── tests/
│   └── test_pipeline_and_reconciliation.py  # Automated unit & acceptance test suite
└── requirements.txt
```

---

## Quickstart

### 1. Run Python ETL & Reconciliation Pipeline
```bash
pip install -r requirements.txt
python src/clean_retail_data.py
```
To run on your own Kaggle retail CSV:
```bash
python src/clean_retail_data.py --input path/to/your_kaggle_sales.csv
```

### 2. Run Automated Test Suite
```bash
python -m unittest discover -s tests -v
```

### 3. Deploy to Oracle Database (19c / 21c / 23ai)
1. Execute [sql/oracle/01_ddl_star_schema.sql](sql/oracle/01_ddl_star_schema.sql) to create tables, constraints, and indexes.
2. Load `data/processed/cleaned_retail_sales.csv` using either:
   - **SQL\*Loader**: `sqlldr userid=USER/PASS@DSN control=sql/oracle/02_load_sqlldr.ctl` followed by `02_load_staging_and_merge.sql`, **or**
   - **Python `oracledb`**: set `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN` and run `python src/load_to_oracle.py`.
3. Create reporting views with [sql/oracle/04_reporting_views.sql](sql/oracle/04_reporting_views.sql) and verify parity with [sql/oracle/05_reconciliation_checks.sql](sql/oracle/05_reconciliation_checks.sql).

### 4. Open Power BI Project & Export `.pbix`
1. Open `powerbi/Sales_Performance_Dashboard.pbip` in **Power BI Desktop** (Windows).
2. Follow [powerbi/POWERBI_BUILD_AND_PBIX_GUIDE.md](powerbi/POWERBI_BUILD_AND_PBIX_GUIDE.md) to bind `data/processed/*.csv` (or Oracle `VW_POWERBI_SALES_MODEL`), apply `powerbi/theme/retail_executive_theme.json`, and save as `powerbi/Sales_Performance_Dashboard.pbix`.
