-- ============================================================================
-- 02_load_staging_and_merge.sql
-- Idempotent MERGE load from STG_RETAIL_SALES into Star Schema Dimensions & Fact
-- ============================================================================

-- 1. Populate / Merge DIM_DATE
MERGE INTO dim_date tgt
USING (
    SELECT DISTINCT
        TO_NUMBER(TO_CHAR(order_date, 'YYYYMMDD'))                       AS date_key,
        TRUNC(order_date)                                                AS full_date,
        EXTRACT(YEAR FROM order_date)                                    AS year_num,
        TO_NUMBER(TO_CHAR(order_date, 'Q'))                              AS quarter_num,
        TO_CHAR(order_date, 'YYYY') || '-Q' || TO_CHAR(order_date, 'Q')  AS quarter_label,
        EXTRACT(MONTH FROM order_date)                                   AS month_num,
        TO_CHAR(order_date, 'Mon', 'NLS_DATE_LANGUAGE=ENGLISH')          AS month_name,
        TO_CHAR(order_date, 'YYYY-MM')                                   AS year_month,
        TO_NUMBER(TO_CHAR(order_date, 'D'))                              AS day_of_week,
        TO_CHAR(order_date, 'Dy', 'NLS_DATE_LANGUAGE=ENGLISH')           AS day_name,
        CASE
            WHEN TO_CHAR(order_date, 'DY', 'NLS_DATE_LANGUAGE=ENGLISH') IN ('SAT', 'SUN')
            THEN 1 ELSE 0
        END                                                              AS is_weekend
    FROM stg_retail_sales
) src
ON (tgt.date_key = src.date_key)
WHEN NOT MATCHED THEN
    INSERT (
        date_key, full_date, year_num, quarter_num, quarter_label,
        month_num, month_name, year_month, day_of_week, day_name, is_weekend
    )
    VALUES (
        src.date_key, src.full_date, src.year_num, src.quarter_num, src.quarter_label,
        src.month_num, src.month_name, src.year_month, src.day_of_week, src.day_name, src.is_weekend
    );

-- 2. Populate / Merge DIM_CUSTOMER
MERGE INTO dim_customer tgt
USING (
    SELECT
        customer_id,
        MAX(customer_name) AS customer_name,
        MAX(segment)       AS segment
    FROM stg_retail_sales
    GROUP BY customer_id
) src
ON (tgt.customer_id = src.customer_id)
WHEN MATCHED THEN
    UPDATE SET
        tgt.customer_name = src.customer_name,
        tgt.segment       = src.segment
WHEN NOT MATCHED THEN
    INSERT (customer_id, customer_name, segment)
    VALUES (src.customer_id, src.customer_name, src.segment);

-- 3. Populate / Merge DIM_PRODUCT
MERGE INTO dim_product tgt
USING (
    SELECT
        product_id,
        MAX(product_name) AS product_name,
        MAX(category)     AS category,
        MAX(sub_category) AS sub_category,
        ROUND(AVG(ABS(cost_amount / NULLIF(quantity, 0))), 2) AS standard_cost
    FROM stg_retail_sales
    GROUP BY product_id
) src
ON (tgt.product_id = src.product_id)
WHEN MATCHED THEN
    UPDATE SET
        tgt.product_name  = src.product_name,
        tgt.category      = src.category,
        tgt.sub_category  = src.sub_category,
        tgt.standard_cost = src.standard_cost
WHEN NOT MATCHED THEN
    INSERT (product_id, product_name, category, sub_category, standard_cost)
    VALUES (src.product_id, src.product_name, src.category, src.sub_category, src.standard_cost);

-- 4. Populate / Merge DIM_REGION
MERGE INTO dim_region tgt
USING (
    SELECT DISTINCT
        region || '|' || state_province || '|' || city AS region_code,
        region                                         AS region_name,
        country,
        state_province,
        city
    FROM stg_retail_sales
) src
ON (tgt.region_code = src.region_code)
WHEN NOT MATCHED THEN
    INSERT (region_code, region_name, country, state_province, city)
    VALUES (src.region_code, src.region_name, src.country, src.state_province, src.city);

-- 5. Populate / Merge FACT_SALES
MERGE INTO fact_sales tgt
USING (
    SELECT
        s.order_id,
        s.line_item_no,
        TO_NUMBER(TO_CHAR(s.order_date, 'YYYYMMDD')) AS date_key,
        c.customer_key,
        p.product_key,
        r.region_key,
        s.sales_channel,
        s.quantity,
        s.unit_price,
        s.discount_pct,
        s.gross_amount,
        s.net_sales_amount,
        s.cost_amount,
        s.profit_amount,
        s.is_return
    FROM stg_retail_sales s
    JOIN dim_customer c ON s.customer_id = c.customer_id
    JOIN dim_product  p ON s.product_id  = p.product_id
    JOIN dim_region   r ON (s.region || '|' || s.state_province || '|' || s.city) = r.region_code
) src
ON (
    tgt.order_id     = src.order_id AND
    tgt.line_item_no = src.line_item_no AND
    tgt.product_key  = src.product_key
)
WHEN MATCHED THEN
    UPDATE SET
        tgt.date_key         = src.date_key,
        tgt.customer_key     = src.customer_key,
        tgt.region_key       = src.region_key,
        tgt.sales_channel    = src.sales_channel,
        tgt.quantity         = src.quantity,
        tgt.unit_price       = src.unit_price,
        tgt.discount_pct     = src.discount_pct,
        tgt.gross_amount     = src.gross_amount,
        tgt.net_sales_amount = src.net_sales_amount,
        tgt.cost_amount      = src.cost_amount,
        tgt.profit_amount    = src.profit_amount,
        tgt.is_return        = src.is_return
WHEN NOT MATCHED THEN
    INSERT (
        order_id, line_item_no, date_key, customer_key, product_key, region_key,
        sales_channel, quantity, unit_price, discount_pct,
        gross_amount, net_sales_amount, cost_amount, profit_amount, is_return
    )
    VALUES (
        src.order_id, src.line_item_no, src.date_key, src.customer_key, src.product_key, src.region_key,
        src.sales_channel, src.quantity, src.unit_price, src.discount_pct,
        src.gross_amount, src.net_sales_amount, src.cost_amount, src.profit_amount, src.is_return
    );

COMMIT;
