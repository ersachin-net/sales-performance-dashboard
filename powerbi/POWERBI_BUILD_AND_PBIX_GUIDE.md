# Power BI Dashboard Build & `.pbix` Export Guide

> **Note**: `.pbix` is a proprietary binary archive compiled by Microsoft Power BI Desktop. This repository ships the official plain-text **Power BI Project (`Sales_Performance_Dashboard.pbip`)**, full **DAX measure library**, **Power Query M script**, **Executive JSON Theme**, and **Star Schema CSVs** (`data/processed/*.csv`) / **Oracle Views** (`sql/oracle/04_reporting_views.sql`). Opening the project in Power BI Desktop and saving produces the compiled `.pbix` in under 2 minutes.

---

## 1. Quick Build Steps in Power BI Desktop

1. **Open Power BI Desktop** (Windows).
2. **Import Data**:
   - **CSV Mode (Fastest Local Verification)**: `Get Data -> Text/CSV` and load the 5 Star Schema tables from `data/processed/`:
     - `fact_sales.csv`
     - `dim_date.csv`
     - `dim_customer.csv`
     - `dim_product.csv`
     - `dim_region.csv`
   - **Oracle Mode**: `Get Data -> Oracle database`, connect to your Oracle instance, and load `FACT_SALES`, `DIM_DATE`, `DIM_CUSTOMER`, `DIM_PRODUCT`, `DIM_REGION` (or `VW_POWERBI_SALES_MODEL`).
3. **Verify Star Schema Relationships** (`Model` view):
   - `fact_sales[date_key]` → `dim_date[date_key]` (`Many-to-One`, Single filter)
   - `fact_sales[customer_key]` → `dim_customer[customer_key]` (`Many-to-One`, Single filter)
   - `fact_sales[product_key]` → `dim_product[product_key]` (`Many-to-One`, Single filter)
   - `fact_sales[region_key]` → `dim_region[region_key]` (`Many-to-One`, Single filter)
   - Mark `dim_date` as the **Date Table** using `dim_date[full_date]`.
4. **Create Drill-Down Hierarchies**:
   - **Time Hierarchy** (`dim_date`): `year_num` → `quarter_label` → `year_month` → `full_date`
   - **Geography Hierarchy** (`dim_region`): `region_name` → `state_province` → `city`
   - **Product Hierarchy** (`dim_product`): `category` → `sub_category` → `product_name`
5. **Apply Theme & Add DAX Measures**:
   - `View -> Themes -> Browse for themes` → select `powerbi/theme/retail_executive_theme.json`.
   - Create a dedicated `_Measures` table (`Enter Data`) and copy all measures from `powerbi/dax/measures.dax`.

---

## 2. Dashboard Page Layout & Visual Specification

### Page 1: Executive Sales Overview
- **Top Slicer Bar (4 Slicers — ≥ 3 required)**:
  1. **Region Slicer** (`dim_region[region_name]`) — Tile/Button slicer (`West`, `East`, `Central`, `South`)
  2. **Order Date Slicer** (`dim_date[year_num]` / `dim_date[full_date]` Between slider)
  3. **Category Slicer** (`dim_product[category]` Dropdown with `sub_category` child)
  4. **Sales Channel Slicer** (`fact_sales[sales_channel]` — `Online`, `In-Store`, `Mobile App`)
- **KPI Card Row (6 Cards — ≥ 5 required)**:
  1. `Total Net Sales` (`$#,##0`)
  2. `Total Orders` (`#,##0`)
  3. `Total Profit` (`$#,##0`)
  4. `Gross Profit Margin %` (`0.0%`)
  5. `Average Order Value (AOV)` (`$#,##0.00`)
  6. `MoM Sales Growth %` (`+0.0%;-0.0%;0.0%`) *(plus `Return Rate %` badge/card)*
- **Main Visuals**:
  1. **Monthly Sales & MoM Growth Trend** (Line & Clustered Column Chart): X-axis = `Time Hierarchy` (`year_month` with drill-down), Column Y-axis = `Total Net Sales`, Line Y-axis = `MoM Sales Growth %`.
  2. **Top 10 Products by Net Sales** (Clustered Bar Chart): Y-axis = `dim_product[product_name]`, X-axis = `Total Net Sales`, Visual Filter = `Product Sales Rank <= 10` (or Top N = 10 by `Total Net Sales`).
  3. **Regional Performance & Drill-Down** (Clustered Bar / Filled Map): Axis = `Geography Hierarchy` (`region_name` → `state_province` → `city`), Values = `Total Net Sales` & `Regional Revenue Share %`.
  4. **Category & Channel Breakdown** (Stacked Bar / Donut + Matrix): Axis = `Product Hierarchy` (`category` → `sub_category`), Legend = `sales_channel`.

### Page 2: Data Quality & Reconciliation Audit
- Matrix comparing `Total Net Sales` and `COUNTROWS(fact_sales)` against `reports/data_quality_report.md` and `CSV Source Reconciliation Check` measure (`PASS (0.0000%)`).

---

## 3. Save Compiled `.pbix`
Once visuals are placed and verified against the reconciliation numbers in `reports/insights_summary.md`, choose **File → Save as → `powerbi/Sales_Performance_Dashboard.pbix`**.
