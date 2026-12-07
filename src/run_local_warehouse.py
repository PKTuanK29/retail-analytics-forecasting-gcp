import os
import shutil
import duckdb


def run_local_warehouse() -> None:
    """Validate Star Schema tables and analytical views locally using DuckDB and export Tableau extracts."""
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("tableau/data", exist_ok=True)
    con = duckdb.connect(database=":memory:")

    con.execute("CREATE TABLE dim_customers AS SELECT * FROM read_parquet('data/processed/dim_customers.parquet')")
    con.execute("CREATE TABLE dim_products AS SELECT * FROM read_parquet('data/processed/dim_products.parquet')")
    con.execute("CREATE TABLE fact_orders AS SELECT * FROM read_parquet('data/processed/fact_orders.parquet')")

    con.execute(
        """
        CREATE VIEW vw_category_profitability AS
        SELECT
            strftime(order_date, '%Y-%m') AS year_month,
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
            ROUND(SUM(net_profit) / NULLIF(SUM(net_revenue), 0) * 100, 2) AS net_margin_pct
        FROM fact_orders
        GROUP BY 1, 2, 3
        """
    )

    con.execute(
        """
        CREATE VIEW vw_yoy_performance AS
        WITH yearly AS (
            SELECT
                EXTRACT(YEAR FROM order_date) AS order_year,
                COUNT(DISTINCT order_id) AS total_orders,
                COUNT(DISTINCT customer_id) AS active_customers,
                ROUND(SUM(net_revenue), 2) AS net_revenue,
                ROUND(SUM(cogs + shipping_cost), 2) AS total_cost,
                ROUND(SUM(net_profit), 2) AS net_profit,
                ROUND(SUM(net_profit) / NULLIF(SUM(net_revenue), 0) * 100, 2) AS net_margin_pct,
                ROUND(SUM(net_revenue) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS aov
            FROM fact_orders
            GROUP BY 1
        )
        SELECT
            *,
            ROUND(
                (net_revenue - LAG(net_revenue) OVER (ORDER BY order_year))
                / NULLIF(LAG(net_revenue) OVER (ORDER BY order_year), 0) * 100,
                2
            ) AS yoy_revenue_growth_pct
        FROM yearly
        """
    )

    con.execute(
        """
        CREATE VIEW vw_product_portfolio_matrix AS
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
                ROUND(SUM(o.net_profit) / NULLIF(SUM(o.net_revenue), 0) * 100, 2) AS net_margin_pct
            FROM fact_orders o
            JOIN dim_products p
                ON o.product_id = p.product_id
            GROUP BY 1, 2, 3, 4
        ),
        benchmarks AS (
            SELECT AVG(net_revenue) AS avg_sku_rev, AVG(net_margin_pct) AS avg_sku_margin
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
        CROSS JOIN benchmarks b
        """
    )

    con.execute(
        """
        CREATE VIEW vw_regional_channel_performance AS
        SELECT
            c.region,
            c.city,
            c.acquisition_channel,
            o.category,
            COUNT(DISTINCT o.customer_id) AS active_customers,
            COUNT(DISTINCT o.order_id) AS total_orders,
            ROUND(SUM(o.net_revenue), 2) AS net_revenue,
            ROUND(SUM(o.net_profit), 2) AS net_profit,
            ROUND(SUM(o.net_profit) / NULLIF(SUM(o.net_revenue), 0) * 100, 2) AS net_margin_pct
        FROM fact_orders o
        JOIN dim_customers c
            ON o.customer_id = c.customer_id
        GROUP BY 1, 2, 3, 4
        """
    )

    con.execute(
        """
        CREATE VIEW vw_customer_rfm AS
        WITH max_dt AS (
            SELECT MAX(order_date) + INTERVAL 1 DAY AS snapshot_date
            FROM fact_orders
        ),
        rfm_raw AS (
            SELECT
                o.customer_id,
                DATE_DIFF('day', MAX(o.order_date), (SELECT snapshot_date FROM max_dt)) AS recency_days,
                COUNT(DISTINCT o.order_id) AS frequency,
                ROUND(SUM(o.net_revenue), 2) AS monetary,
                ROUND(SUM(o.net_profit), 2) AS total_profit
            FROM fact_orders o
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
        LEFT JOIN dim_customers c
            ON r.customer_id = c.customer_id
        """
    )

    print("=== DuckDB Local Warehouse: Category Profitability ===")
    print(
        con.execute(
            """
            SELECT
                category,
                SUM(total_orders) AS orders,
                ROUND(SUM(net_revenue), 2) AS net_revenue,
                ROUND(SUM(total_cost), 2) AS total_cost,
                ROUND(SUM(net_profit), 2) AS net_profit,
                ROUND(SUM(net_profit) / NULLIF(SUM(net_revenue), 0) * 100, 2) AS net_margin_pct,
                ROUND(SUM(net_revenue) * 100.0 / SUM(SUM(net_revenue)) OVER (), 2) AS revenue_share_pct
            FROM vw_category_profitability
            GROUP BY category
            ORDER BY net_revenue DESC
            """
        )
        .df()
        .to_string(index=False)
    )

    print("\n=== DuckDB Local Warehouse: YoY Executive Growth ===")
    print(con.execute("SELECT * FROM vw_yoy_performance ORDER BY order_year").df().to_string(index=False))

    exports = {
        "tableau_category_profitability.csv": "SELECT * FROM vw_category_profitability ORDER BY year_month, category",
        "tableau_yoy_performance.csv": "SELECT * FROM vw_yoy_performance ORDER BY order_year",
        "tableau_product_portfolio.csv": "SELECT * FROM vw_product_portfolio_matrix ORDER BY net_revenue DESC",
        "tableau_regional_channel.csv": "SELECT * FROM vw_regional_channel_performance ORDER BY net_revenue DESC",
        "tableau_customer_rfm.csv": "SELECT * FROM vw_customer_rfm ORDER BY monetary DESC",
    }

    for fname, query in exports.items():
        dst_proc = os.path.join("data/processed", fname)
        dst_tab = os.path.join("tableau/data", fname)
        con.execute(f"COPY ({query}) TO '{dst_proc}' (HEADER, DELIMITER ',')")
        shutil.copy2(dst_proc, dst_tab)

    # Also copy ML-generated extracts if present
    for ml_csv in ("tableau_rfm_segments.csv", "tableau_monthly_forecast.csv"):
        src_ml = os.path.join("data/processed", ml_csv)
        if os.path.exists(src_ml):
            shutil.copy2(src_ml, os.path.join("tableau/data", ml_csv))

    print("\nExported Tableau-ready SQL extracts to data/processed/ and tableau/data/.")


if __name__ == "__main__":
    run_local_warehouse()
