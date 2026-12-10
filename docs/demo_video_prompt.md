# Demo Video Prompt for Antigravity — Sales Performance Dashboard

Use the prompt below directly in Antigravity (or a video/screencast storyboard generator) to produce a crisp **2-minute portfolio & stakeholder demo video** showcasing the **Sales Performance Dashboard**.

---

## Copy-Paste Antigravity Demo Video Prompt

> **Prompt:**
> Create a 120-second narrated product & engineering walkthrough video for the **Sales Performance Dashboard** (Retail & E-Commerce domain).
>
> **Style & Tone**: Clean, modern enterprise BI aesthetic (`#0F4C81` navy, `#00A896` teal accents, `#F6F8FA` light slate background), confident technical-executive voiceover, smooth transitions between terminal/code, Star Schema diagram, Oracle SQL queries, and Power BI visuals.
>
> **Scene-by-Scene Breakdown**:
> 1. **[0:00–0:15] Hook & Business Problem**:
>    - Visual: Title card *"Sales Performance Dashboard — Retail & E-Commerce Analytics Pipeline"* fading into chaotic raw spreadsheets with highlighted missing IDs, `"$1,249.50"` strings, `"2025-02-30"` dates, duplicate rows, and messy region names (`" west "`, `"SOUTH-US"`).
>    - Voiceover: *"Retail teams lose days reconciling conflicting revenue spreadsheets caused by duplicates, bad dates, and inconsistent region labels. Here is an automated, reconciled pipeline built with Python, Oracle SQL, and Power BI."*
> 2. **[0:15–0:35] Python (`pandas`) Cleaning & Quarantine Engine**:
>    - Visual: Terminal running `python src/clean_retail_data.py` and `python -m unittest discover -s tests -v`, highlighting `5,049 raw rows -> 5,011 valid rows`, `38 quarantined rows`, and `0.000000% variance (PASS)`. Show `reports/data_quality_report.md`.
>    - Voiceover: *"Our pandas ETL validates critical nulls, deduplicates exact order lines, separates legitimate customer returns from invalid negative prices, standardizes multi-format dates, and canonicalizes regions—logging every rejected record into a quarantine audit table."*
> 3. **[0:35–0:55] Oracle SQL Star Schema & Window Functions**:
>    - Visual: Animated Star Schema ER diagram (`FACT_SALES` surrounded by `DIM_DATE`, `DIM_CUSTOMER`, `DIM_PRODUCT`, `DIM_REGION`), followed by code highlights of `03_analytical_queries.sql` (`RANK()` Top 10 Products, `LAG()` MoM Growth %, `ROLLUP` Regional totals) and `05_reconciliation_checks.sql`.
>    - Voiceover: *"Cleaned data loads idempotently via MERGE into an Oracle Star Schema. Analytical views compute Top-10 product rankings with RANK, Month-over-Month trends with LAG, and automated row-and-dollar reconciliation gates."*
> 4. **[0:55–1:40] Power BI Executive Dashboard Walkthrough**:
>    - Visual: Power BI Dashboard canvas showing:
>      - **6 KPI Cards**: Total Net Sales (`$2,791,954.80`), Total Orders (`3,414`), Total Profit (`$946,334.80`), Gross Margin (`33.90%`), AOV (`$817.80`), and MoM Growth % / Return Rate (`3.47%`).
>      - **4 Interactive Slicers**: Click `Region = West` (`$944,705.75`, `33.84%` share), filter `Category = Technology`, adjust `Order Date` to `2025`, and toggle `Sales Channel = Online`.
>      - **Drill-Down Action**: Drill down `West -> California -> Los Angeles` on the Regional chart and `2025 -> 2025-Q4 -> 2025-12` on the Monthly Trend chart (`$198,823.00` peak month), plus hover over Top-10 leader `ProBook 15 Ultra Laptop` (`$451,483.45`).
>    - Voiceover: *"In Power BI, executives track six live KPIs across four interactive slicers with seamless drill-down across Geography, Time, and Product hierarchies—every number reconciled to the cent against our source CSV and Oracle views."*
> 5. **[1:40–2:00] Verification Proof & Call to Action**:
>    - Visual: Side-by-side Reconciliation Proof overlay (`Raw CSV -> Pandas -> Oracle SQL -> Power BI: 0.00% variance, <= 0.1% target met`), GitHub repo file tree, and closing banner.
>    - Voiceover: *"With automated unit tests, 0.00% reconciliation variance, and full Star Schema documentation, this pipeline turns raw Kaggle retail CSVs into boardroom-ready intelligence."*
