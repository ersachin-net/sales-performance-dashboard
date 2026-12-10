# Problem Statement & KPI Definitions — Sales Performance Dashboard

## 1. Executive Problem Statement

### Business Context
A multi-region **Retail & E-Commerce** business processes thousands of transactions monthly across Online, Mobile App, and In-Store channels covering multiple product categories (`Technology`, `Furniture`, `Office Supplies`, `Apparel & Accessories`). Currently, transaction exports arrive as raw CSV extracts (modeled after standard Kaggle retail datasets such as *Superstore Sales* and *Online Retail II*) containing inconsistent date formats, currency symbols, duplicate order lines, missing customer/product attributes, and unverified negative amounts (both valid customer returns and malformed negative pricing errors).

### Pain Points
1. **Fragmented Reporting**: Finance, Category Managers, and Regional Directors pull ad-hoc spreadsheets with conflicting revenue definitions, causing up to 3–5% variance in monthly close numbers.
2. **Data Quality Blind Spots**: Duplicate records, malformed dates, and unstandardized region strings (`" west "`, `"WEST"`, `"West"`) silently skew regional slicers and top-product rankings.
3. **Lack of Drill-Down & Trend Visibility**: Leadership lacks a single executive view combining Month-over-Month (MoM) growth trends, regional profitability, and product-level performance.

### Objective
Design and implement an end-to-end **Sales Performance Dashboard** pipeline combining:
- **Python (`pandas`)** for deterministic data cleansing, anomaly quarantine, and automated data-quality reporting.
- **Oracle SQL** for star-schema warehousing, `JOIN` / `GROUP BY` / window-function analytics, and cross-system reconciliation views.
- **Power BI** for interactive executive KPI cards, monthly trends, regional breakdowns, multi-level drill-down, and dynamic slicers.

---

## 2. Formal KPI Dictionary (6 Core KPIs)

All metrics are computed at the **Order Line Item** grain (`FACT_SALES`) after data-quality filtering (`IS_VALID_SALE = 1`), unless otherwise noted.

| # | KPI Name | Business Definition | Formula (Logical) | Target / Benchmark | Owner |
|---|---|---|---|---|---|
| 1 | **Total Net Sales** | Total realized gross revenue net of discounts (excluding invalid/quarantined rows and cancelled/duplicate lines; returns tracked separately or netted per flag) | $\sum (\text{Net\_Sales\_Amount})$ where `RECORD_STATUS = 'VALID'` | Reconcile within **±0.1%** of valid source total | VP of Finance |
| 2 | **Total Orders** | Count of unique valid customer orders | $\text{COUNT}(\text{DISTINCT } \text{Order\_ID})$ | > 2,000 orders / period | Head of Operations |
| 3 | **Gross Profit & Margin %** | Total profit earned and profit as a percentage of Net Sales | $\text{Profit} = \sum \text{Profit\_Amount}$; $\text{Margin \%} = \frac{\sum \text{Profit\_Amount}}{\sum \text{Net\_Sales\_Amount}}$ | Margin ≥ 15.0% | CFO / Merchandising |
| 4 | **Average Order Value (AOV)** | Average net revenue generated per unique order | $\frac{\text{Total Net Sales}}{\text{Total Orders}}$ | ≥ \$250 per order | E-Commerce Director |
| 5 | **MoM Sales Growth %** | Percentage change in Net Sales compared to the immediately preceding calendar month | $\frac{\text{Sales}_{t} - \text{Sales}_{t-1}}{\text{Sales}_{t-1}} \times 100$ | Positive YoY/MoM trajectory | Chief Revenue Officer |
| 6 | **Return Rate %** | Share of total order lines flagged as customer returns (`IS_RETURN = 1`) out of all processed valid/return lines | $\frac{\text{Returned Orders or Sales}}{\text{Gross Orders or Sales}} \times 100$ | < 5.0% | Customer Experience Lead |

> **Bonus Analytical KPIs** included in SQL & DAX: **Total Units Sold**, **Active Customers**, **Regional Revenue Share %**, and **Running YTD Sales**.

---

## 3. Slicers & Drill-Down Hierarchies

### Required Slicers (4 Implemented, ≥ 3 Required)
1. **Region Slicer**: `East`, `West`, `Central`, `South` (canonicalized from dirty raw inputs).
2. **Order Date Slicer**: Date range / `Year` & `Month` selector (`DIM_DATE`).
3. **Category Slicer**: `Technology`, `Furniture`, `Office Supplies`, `Apparel` (`DIM_PRODUCT`).
4. **Sales Channel / Segment Slicer**: `Online`, `In-Store`, `Mobile App` and/or `Consumer`, `Corporate`, `Home Office`.

### Drill-Down Hierarchies
- **Time Hierarchy**: `Year` → `Quarter` → `Month` → `Order Date`
- **Geography Hierarchy**: `Region` → `State / Province` → `City`
- **Product Hierarchy**: `Category` → `Sub-Category` → `Product Name`

---

## 4. Measurable Acceptance Criteria Matrix

| Criterion | Target | Verification Method |
|---|---|---|
| **Top 10 Products Accuracy** | Top 10 products by Net Sales match identically across Pandas, Oracle SQL (`RANK()`), and Power BI (`TOPN`) | Automated Python + SQL cross-check (`test_pipeline_and_reconciliation.py`) |
| **Monthly Trend Accuracy** | Monthly Net Sales & MoM % match across CSV clean output, Oracle `VW_MONTHLY_SALES_TREND`, and Power BI line chart | Automated reconciliation script + SQL `05_reconciliation_checks.sql` |
| **Source Reconciliation Tolerance** | Total Net Sales matches reconciled source within **0.1%** (target: **0.00%** variance) | Automated variance check in ETL & SQL audit table |
| **KPI & Slicer Coverage** | ≥ 5 KPI cards and ≥ 3 slicers + drill-down enabled | 6 KPI cards + 4 slicers + 3 drill-down hierarchies in Power BI model |
| **Edge-Case Test Coverage** | Nulls, duplicates, negative amounts, date/currency format errors, and region slicer normalization all handled & logged | Unit test suite (`unittest`) + Quarantine CSV + Data-Quality Report |
