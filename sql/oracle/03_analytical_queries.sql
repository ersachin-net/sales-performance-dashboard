-- ============================================================================
-- 03_analytical_queries.sql
-- Core Oracle SQL Analytics: Joins, GROUP BY, ROLLUP, and Window Functions
-- ============================================================================

-- Query 1: Executive KPI Scorecard (6 Core KPIs)
SELECT
    COUNT(*)                                                                  AS total_line_items,
    COUNT(DISTINCT f.order_id)                                                AS total_orders,
    ROUND(SUM(f.net_sales_amount), 2)                                         AS total_net_sales,
    ROUND(SUM(f.profit_amount), 2)                                            AS total_profit,
    ROUND(SUM(f.profit_amount) * 100.0 / NULLIF(SUM(f.net_sales_amount), 0), 2) AS gross_margin_pct,
    ROUND(SUM(f.net_sales_amount) / NULLIF(COUNT(DISTINCT f.order_id), 0), 2) AS avg_order_value,
    ROUND(SUM(CASE WHEN f.is_return = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS return_rate_pct
FROM fact_sales f;

-- Query 2: Top 10 Products by Net Sales (JOIN + GROUP BY + RANK/DENSE_RANK + Share %)
WITH product_summary AS (
    SELECT
        p.product_id,
        p.product_name,
        p.category,
        p.sub_category,
        SUM(f.quantity)                   AS total_units,
        ROUND(SUM(f.net_sales_amount), 2) AS total_sales,
        ROUND(SUM(f.profit_amount), 2)    AS total_profit
    FROM fact_sales f
    JOIN dim_product p ON f.product_key = p.product_key
    GROUP BY p.product_id, p.product_name, p.category, p.sub_category
),
ranked_products AS (
    SELECT
        RANK()       OVER (ORDER BY total_sales DESC) AS sales_rank,
        DENSE_RANK() OVER (ORDER BY total_sales DESC) AS dense_sales_rank,
        product_id,
        product_name,
        category,
        sub_category,
        total_units,
        total_sales,
        total_profit,
        ROUND(total_profit * 100.0 / NULLIF(total_sales, 0), 2)          AS margin_pct,
        ROUND(total_sales * 100.0 / SUM(total_sales) OVER (), 2)         AS share_of_total_pct
    FROM product_summary
)
SELECT *
FROM ranked_products
WHERE sales_rank <= 10
ORDER BY sales_rank;

-- Query 3: Monthly Sales Trend with LAG() MoM Growth % and YTD Running Total
WITH monthly_agg AS (
    SELECT
        d.year_num,
        d.month_num,
        d.year_month,
        COUNT(DISTINCT f.order_id)        AS total_orders,
        ROUND(SUM(f.net_sales_amount), 2) AS monthly_sales,
        ROUND(SUM(f.profit_amount), 2)    AS monthly_profit
    FROM fact_sales f
    JOIN dim_date d ON f.date_key = d.date_key
    GROUP BY d.year_num, d.month_num, d.year_month
)
SELECT
    year_num,
    month_num,
    year_month,
    total_orders,
    monthly_sales,
    monthly_profit,
    LAG(monthly_sales) OVER (ORDER BY year_num, month_num) AS prev_month_sales,
    ROUND(
        (monthly_sales - LAG(monthly_sales) OVER (ORDER BY year_num, month_num))
        * 100.0 / NULLIF(LAG(monthly_sales) OVER (ORDER BY year_num, month_num), 0),
        2
    ) AS mom_growth_pct,
    ROUND(
        SUM(monthly_sales) OVER (
            PARTITION BY year_num
            ORDER BY month_num
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ),
        2
    ) AS ytd_running_sales
FROM monthly_agg
ORDER BY year_num, month_num;

-- Query 4: Regional & State Drill-Down with ROLLUP and Regional Share %
SELECT
    NVL(r.region_name, 'ALL REGIONS')    AS region_name,
    NVL(r.state_province, 'SUBTOTAL')    AS state_province,
    COUNT(DISTINCT f.order_id)           AS total_orders,
    ROUND(SUM(f.net_sales_amount), 2)    AS net_sales,
    ROUND(SUM(f.profit_amount), 2)       AS total_profit,
    ROUND(SUM(f.profit_amount) * 100.0 / NULLIF(SUM(f.net_sales_amount), 0), 2) AS margin_pct
FROM fact_sales f
JOIN dim_region r ON f.region_key = r.region_key
GROUP BY ROLLUP (r.region_name, r.state_province)
ORDER BY r.region_name NULLS LAST, net_sales DESC;

-- Query 5: Regional Summary with Window Revenue Share % (Region Slicer Baseline)
SELECT
    r.region_name,
    COUNT(DISTINCT f.order_id)                                         AS total_orders,
    ROUND(SUM(f.net_sales_amount), 2)                                  AS net_sales,
    ROUND(SUM(f.profit_amount), 2)                                     AS total_profit,
    ROUND(SUM(f.net_sales_amount) / NULLIF(COUNT(DISTINCT f.order_id), 0), 2) AS regional_aov,
    ROUND(SUM(f.net_sales_amount) * 100.0 / SUM(SUM(f.net_sales_amount)) OVER (), 2) AS revenue_share_pct
FROM fact_sales f
JOIN dim_region r ON f.region_key = r.region_key
GROUP BY r.region_name
ORDER BY net_sales DESC;

-- Query 6: Customer Value Quartiles via NTILE(4) Window Function
WITH customer_spend AS (
    SELECT
        c.customer_id,
        c.customer_name,
        c.segment,
        COUNT(DISTINCT f.order_id)        AS order_count,
        ROUND(SUM(f.net_sales_amount), 2) AS lifetime_sales,
        ROUND(SUM(f.profit_amount), 2)    AS lifetime_profit
    FROM fact_sales f
    JOIN dim_customer c ON f.customer_key = c.customer_key
    WHERE c.customer_id <> 'CUST-UNKNOWN'
    GROUP BY c.customer_id, c.customer_name, c.segment
)
SELECT
    customer_id,
    customer_name,
    segment,
    order_count,
    lifetime_sales,
    lifetime_profit,
    NTILE(4) OVER (ORDER BY lifetime_sales DESC) AS spend_quartile
FROM customer_spend
ORDER BY lifetime_sales DESC
FETCH FIRST 20 ROWS ONLY;
