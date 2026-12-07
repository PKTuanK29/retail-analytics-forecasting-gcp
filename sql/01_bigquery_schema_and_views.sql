-- ============================================================================
-- Google BigQuery Data Warehouse Schema & Storytelling Analytical Views
-- Dataset: retail_dw
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS `retail_dw`;

-- 1. Dimension: Products
CREATE OR REPLACE TABLE `retail_dw.dim_products` (
    product_id STRING NOT NULL,
    product_name STRING,
    category STRING,
    sub_category STRING,
    unit_price FLOAT64,
    unit_cost FLOAT64
);

-- 2. Dimension: Customers
CREATE OR REPLACE TABLE `retail_dw.dim_customers` (
    customer_id STRING NOT NULL,
    region STRING,
    city STRING,
    acquisition_channel STRING,
    signup_date DATE
);

-- 3. Fact: Orders (Partitioned by order_date, Clustered by category & customer_id)
CREATE OR REPLACE TABLE `retail_dw.fact_orders` (
    order_id STRING NOT NULL,
    order_date DATE NOT NULL,
    customer_id STRING NOT NULL,
    product_id STRING NOT NULL,
    category STRING,
    quantity INT64,
    unit_price FLOAT64,
    unit_cost FLOAT64,
    discount_rate FLOAT64,
    gross_revenue FLOAT64,
    discount_amount FLOAT64,
    net_revenue FLOAT64,
    cogs FLOAT64,
    shipping_cost FLOAT64,
    net_profit FLOAT64
)
PARTITION BY order_date
CLUSTER BY category, customer_id;

-- 4. Analytical View: Category Revenue & Cost Breakdown
CREATE OR REPLACE VIEW `retail_dw.vw_category_profitability` AS
SELECT
    FORMAT_DATE('%Y-%m', order_date) AS year_month,
    EXTRACT(YEAR FROM order_date) AS order_year,
    category,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity) AS total_units,
    ROUND(SUM(gross_revenue), 2) AS gross_revenue,
    ROUND(SUM(discount_amount), 2) AS discount_amount,
    ROUND(SUM(net_revenue), 2) AS net_revenue,
    ROUND(SUM(cogs), 2) AS cogs,
    ROUND(SUM(shipping_cost), 2) AS shipping_cost,
    ROUND(SUM(cogs + shipping_cost), 2) AS total_cost,
    ROUND(SUM(net_profit), 2) AS net_profit,
    ROUND(SAFE_DIVIDE(SUM(net_profit), SUM(net_revenue)) * 100, 2) AS net_margin_pct
FROM `retail_dw.fact_orders`
GROUP BY 1, 2, 3;

-- 5. Analytical View: YoY Executive Growth Summary
CREATE OR REPLACE VIEW `retail_dw.vw_yoy_performance` AS
WITH yearly AS (
    SELECT
        EXTRACT(YEAR FROM order_date) AS order_year,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT customer_id) AS active_customers,
        ROUND(SUM(net_revenue), 2) AS net_revenue,
        ROUND(SUM(cogs + shipping_cost), 2) AS total_cost,
        ROUND(SUM(net_profit), 2) AS net_profit,
        ROUND(SAFE_DIVIDE(SUM(net_profit), SUM(net_revenue)) * 100, 2) AS net_margin_pct,
        ROUND(SAFE_DIVIDE(SUM(net_revenue), COUNT(DISTINCT order_id)), 2) AS aov
    FROM `retail_dw.fact_orders`
    GROUP BY 1
)
SELECT
    *,
    ROUND(
        SAFE_DIVIDE(
            net_revenue - LAG(net_revenue) OVER (ORDER BY order_year),
            LAG(net_revenue) OVER (ORDER BY order_year)
        ) * 100,
        2
    ) AS yoy_revenue_growth_pct
FROM yearly;

-- 6. Analytical View: Product Portfolio Quadrant (BCG-Style Revenue vs. Margin)
CREATE OR REPLACE VIEW `retail_dw.vw_product_portfolio_matrix` AS
WITH sku_perf AS (
    SELECT
        p.product_id,
        p.product_name,
        p.category,
        p.sub_category,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(o.quantity) AS units_sold,
        ROUND(SUM(o.net_revenue), 2) AS net_revenue,
        ROUND(SUM(o.net_profit), 2) AS net_profit,
        ROUND(SAFE_DIVIDE(SUM(o.net_profit), SUM(o.net_revenue)) * 100, 2) AS net_margin_pct
    FROM `retail_dw.fact_orders` o
    JOIN `retail_dw.dim_products` p
        ON o.product_id = p.product_id
    GROUP BY 1, 2, 3, 4
),
benchmarks AS (
    SELECT
        AVG(net_revenue) AS avg_sku_rev,
        AVG(net_margin_pct) AS avg_sku_margin
    FROM sku_perf
)
SELECT
    s.*,
    CASE
        WHEN s.net_revenue >= b.avg_sku_rev AND s.net_margin_pct >= b.avg_sku_margin THEN 'Star (High Rev & High Margin)'
        WHEN s.net_revenue < b.avg_sku_rev AND s.net_margin_pct >= b.avg_sku_margin THEN 'Cash Gem (Niche High Margin)'
        WHEN s.net_revenue >= b.avg_sku_rev AND s.net_margin_pct < b.avg_sku_margin THEN 'Margin Alert (High Vol Low Margin)'
        ELSE 'Review / Optimize'
    END AS portfolio_quadrant
FROM sku_perf s
CROSS JOIN benchmarks b;

-- 7. Analytical View: Regional & Channel Profitability
CREATE OR REPLACE VIEW `retail_dw.vw_regional_channel_performance` AS
SELECT
    c.region,
    c.city,
    c.acquisition_channel,
    o.category,
    COUNT(DISTINCT o.customer_id) AS active_customers,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(o.net_revenue), 2) AS net_revenue,
    ROUND(SUM(o.net_profit), 2) AS net_profit,
    ROUND(SAFE_DIVIDE(SUM(o.net_profit), SUM(o.net_revenue)) * 100, 2) AS net_margin_pct
FROM `retail_dw.fact_orders` o
JOIN `retail_dw.dim_customers` c
    ON o.customer_id = c.customer_id
GROUP BY 1, 2, 3, 4;

-- 8. Analytical View: Customer RFM Feature Engineering
CREATE OR REPLACE VIEW `retail_dw.vw_customer_rfm` AS
WITH max_dt AS (
    SELECT DATE_ADD(MAX(order_date), INTERVAL 1 DAY) AS snapshot_date
    FROM `retail_dw.fact_orders`
),
rfm_raw AS (
    SELECT
        o.customer_id,
        DATE_DIFF((SELECT snapshot_date FROM max_dt), MAX(o.order_date), DAY) AS recency_days,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(o.net_revenue), 2) AS monetary,
        ROUND(SUM(o.net_profit), 2) AS total_profit
    FROM `retail_dw.fact_orders` o
    GROUP BY o.customer_id
)
SELECT
    r.*,
    c.region,
    c.city,
    c.acquisition_channel,
    NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
    NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
    NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
FROM rfm_raw r
LEFT JOIN `retail_dw.dim_customers` c
    ON r.customer_id = c.customer_id;
