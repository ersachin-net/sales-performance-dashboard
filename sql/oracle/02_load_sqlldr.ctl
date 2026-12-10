-- ============================================================================
-- 02_load_sqlldr.ctl
-- Oracle SQL*Loader Control File for data/processed/cleaned_retail_sales.csv
-- Usage:
--   sqlldr userid=USER/PASS@ORCLPDB1 control=sql/oracle/02_load_sqlldr.ctl \
--          data=data/processed/cleaned_retail_sales.csv log=logs/sqlldr.log
-- ============================================================================

OPTIONS (SKIP=1, DIRECT=TRUE, ERRORS=50)
LOAD DATA
INFILE 'data/processed/cleaned_retail_sales.csv'
TRUNCATE INTO TABLE stg_retail_sales
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    order_id          CHAR(30),
    line_item_no      INTEGER EXTERNAL,
    order_date        DATE "YYYY-MM-DD",
    customer_id       CHAR(30),
    customer_name     CHAR(120),
    segment           CHAR(30),
    sales_channel     CHAR(30),
    region            CHAR(30),
    country           CHAR(60),
    state_province    CHAR(60),
    city              CHAR(60),
    product_id        CHAR(30),
    product_name      CHAR(150),
    category          CHAR(50),
    sub_category      CHAR(50),
    quantity          INTEGER EXTERNAL,
    unit_price        DECIMAL EXTERNAL,
    discount_pct      DECIMAL EXTERNAL,
    sales_amount      FILLER CHAR(30),
    cost_amount       DECIMAL EXTERNAL,
    profit_amount     DECIMAL EXTERNAL,
    order_status      FILLER CHAR(30),
    is_return         INTEGER EXTERNAL,
    gross_amount      DECIMAL EXTERNAL,
    net_sales_amount  DECIMAL EXTERNAL
)
