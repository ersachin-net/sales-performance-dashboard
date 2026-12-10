-- ============================================================================
-- 04_reporting_views.sql
-- Oracle Analytical Views consumed by Power BI and Executive Reporting
-- ============================================================================

-- 1. Executive KPI Summary View
CREATE OR REPLACE VIEW vw_exec_kpi_summary AS
SELECT
    COUNT(*)                                                                  AS total_line_items,
    COUNT(DISTINCT order_id)                                                  AS total_orders,
    ROUND(SUM(net_sales_amount), 2)                                           AS total_net_sales,
    ROUND(SUM(profit_amount), 2)                                              AS total_profit,
    ROUND(SUM(profit_amount) * 100.0 / NULLIF(SUM(net_sales_amount), 0), 2)   AS gross_margin_pct,
    ROUND(SUM(net_sales_amount) / NULLIF(COUNT(DISTINCT order_id), 0), 2)     AS avg_order_value,
    ROUND(SUM(CASE WHEN is_return = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS return_rate_pct
FROM fact_sales;

-- 2. Monthly Sales Trend View (with LAG MoM Growth % & YTD Running Total)
CREATE OR REPLACE VIEW vw_monthly_sales_trend AS
WITH monthly_agg AS (
    SELECT
        d.year_num,
        d.quarter_label,
        d.month_num,
        d.month_name,
        d.year_month,
        COUNT(DISTINCT f.order_id)        AS total_orders,
        SUM(f.quantity)                   AS total_units,
        ROUND(SUM(f.net_sales_amount), 2) AS monthly_sales,
        ROUND(SUM(f.profit_amount), 2)    AS monthly_profit
    FROM fact_sales f
    JOIN dim_date d ON f.date_key = d.date_key
    GROUP BY d.year_num, d.quarter_label, d.month_num, d.month_name, d.year_month
)
SELECT
    year_num,
    quarter_label,
    month_num,
    month_name,
    year_month,
    total_orders,
    total_units,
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
FROM monthly_agg;

-- 3. Top 10 Products View
CREATE OR REPLACE VIEW vw_top10_products AS
SELECT *
FROM (
    SELECT
        RANK() OVER (ORDER BY SUM(f.net_sales_amount) DESC) AS sales_rank,
        p.product_id,
        p.product_name,
        p.category,
        p.sub_category,
        SUM(f.quantity)                                     AS total_units,
        ROUND(SUM(f.net_sales_amount), 2)                   AS total_sales,
        ROUND(SUM(f.profit_amount), 2)                      AS total_profit,
        ROUND(SUM(f.profit_amount) * 100.0 / NULLIF(SUM(f.net_sales_amount), 0), 2) AS margin_pct
    FROM fact_sales f
    JOIN dim_product p ON f.product_key = p.product_key
    GROUP BY p.product_id, p.product_name, p.category, p.sub_category
)
WHERE sales_rank <= 10;

-- 4. Regional Performance View
CREATE OR REPLACE VIEW vw_regional_performance AS
SELECT
    r.region_name,
    r.state_province,
    r.city,
    COUNT(DISTINCT f.order_id)        AS total_orders,
    ROUND(SUM(f.net_sales_amount), 2) AS net_sales,
    ROUND(SUM(f.profit_amount), 2)    AS total_profit,
    ROUND(SUM(f.profit_amount) * 100.0 / NULLIF(SUM(f.net_sales_amount), 0), 2) AS margin_pct
FROM fact_sales f
JOIN dim_region r ON f.region_key = r.region_key
GROUP BY r.region_name, r.state_province, r.city;

-- 5. Denormalized Power BI Direct/Import Semantic View (optional alternative to star tables)
CREATE OR REPLACE VIEW vw_powerbi_sales_model AS
SELECT
    f.sales_fact_id,
    f.order_id,
    f.line_item_no,
    d.full_date         AS order_date,
    d.year_num,
    d.quarter_label,
    d.month_num,
    d.month_name,
    d.year_month,
    c.customer_id,
    c.customer_name,
    c.segment,
    f.sales_channel,
    r.region_name       AS region,
    r.country,
    r.state_province,
    r.city,
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    f.quantity,
    f.unit_price,
    f.discount_pct,
    f.gross_amount,
    f.net_sales_amount,
    f.cost_amount,
    f.profit_amount,
    f.is_return
FROM fact_sales f
JOIN dim_date     d ON f.date_key     = d.date_key
JOIN dim_customer c ON f.customer_key = c.customer_key
JOIN dim_product  p ON f.product_key  = p.product_key
JOIN dim_region   r ON f.region_key   = r.region_key;
