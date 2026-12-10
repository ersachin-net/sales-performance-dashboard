-- ============================================================================
-- 05_reconciliation_checks.sql
-- Cross-System Reconciliation (Staging CSV vs Star Schema) & Quality Gates
-- Verifies: Row counts, Total Sales within 0.1%, Nulls, Duplicates, Region Slicer
-- ============================================================================

-- 1. Row Count & Total Sales Reconciliation (Staging vs Fact)
SELECT
    stg.stg_row_count,
    fct.fact_row_count,
    (stg.stg_row_count - fct.fact_row_count)                 AS row_count_diff,
    stg.stg_total_sales,
    fct.fact_total_sales,
    ROUND(
        ABS(stg.stg_total_sales - fct.fact_total_sales)
        / NULLIF(ABS(stg.stg_total_sales), 0) * 100.0,
        6
    )                                                        AS sales_variance_pct,
    CASE
        WHEN stg.stg_row_count = fct.fact_row_count
         AND ABS(stg.stg_total_sales - fct.fact_total_sales)
             / NULLIF(ABS(stg.stg_total_sales), 0) * 100.0 <= 0.1
        THEN 'PASS'
        ELSE 'FAIL'
    END                                                      AS reconciliation_status
FROM (
    SELECT COUNT(*) AS stg_row_count, ROUND(SUM(net_sales_amount), 2) AS stg_total_sales
    FROM stg_retail_sales
) stg
CROSS JOIN (
    SELECT COUNT(*) AS fact_row_count, ROUND(SUM(net_sales_amount), 2) AS fact_total_sales
    FROM fact_sales
) fct;

-- 2. Data Quality Assertions (All counts MUST be 0)
SELECT 'NULL_CRITICAL_KEYS' AS check_name, COUNT(*) AS violation_count
FROM fact_sales
WHERE order_id IS NULL OR date_key IS NULL OR product_key IS NULL OR region_key IS NULL
UNION ALL
SELECT 'DUPLICATE_ORDER_LINES' AS check_name, COUNT(*) AS violation_count
FROM (
    SELECT order_id, line_item_no, product_key
    FROM fact_sales
    GROUP BY order_id, line_item_no, product_key
    HAVING COUNT(*) > 1
)
UNION ALL
SELECT 'INVALID_NEGATIVE_NON_RETURN' AS check_name, COUNT(*) AS violation_count
FROM fact_sales
WHERE (is_return = 0 AND net_sales_amount < 0) OR unit_price <= 0
UNION ALL
SELECT 'NON_CANONICAL_REGIONS' AS check_name, COUNT(*) AS violation_count
FROM dim_region
WHERE region_name NOT IN ('West', 'East', 'Central', 'South');

-- 3. Record Reconciliation Audit Entry
INSERT INTO etl_audit_log (
    batch_id, source_name, raw_row_count, valid_row_count, rejected_row_count,
    source_total_sales, target_total_sales, variance_pct, status
)
SELECT
    'BATCH-' || TO_CHAR(SYSTIMESTAMP, 'YYYYMMDD-HH24MISS'),
    'stg_retail_sales -> fact_sales',
    stg.stg_row_count,
    fct.fact_row_count,
    0,
    stg.stg_total_sales,
    fct.fact_total_sales,
    ROUND(ABS(stg.stg_total_sales - fct.fact_total_sales) / NULLIF(ABS(stg.stg_total_sales), 0) * 100.0, 6),
    CASE
        WHEN stg.stg_row_count = fct.fact_row_count
         AND ABS(stg.stg_total_sales - fct.fact_total_sales) / NULLIF(ABS(stg.stg_total_sales), 0) * 100.0 <= 0.1
        THEN 'PASS' ELSE 'FAIL'
    END
FROM (SELECT COUNT(*) AS stg_row_count, ROUND(SUM(net_sales_amount), 2) AS stg_total_sales FROM stg_retail_sales) stg
CROSS JOIN (SELECT COUNT(*) AS fact_row_count, ROUND(SUM(net_sales_amount), 2) AS fact_total_sales FROM fact_sales) fct;

COMMIT;
