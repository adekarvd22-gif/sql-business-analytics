-- 04_regional_analysis.sql
-- Business Question: Which regions and states are over/underperforming?
-- Supports territory planning and resource allocation decisions.

WITH regional_stats AS (
    SELECT
        region,
        state,
        COUNT(DISTINCT order_id)                      AS total_orders,
        COUNT(DISTINCT customer_id)                   AS unique_customers,
        ROUND(SUM(sales), 2)                          AS total_sales,
        ROUND(SUM(profit), 2)                         AS total_profit,
        ROUND(SUM(profit) * 100.0 / SUM(sales), 1)   AS profit_margin_pct,
        ROUND(AVG(sales), 2)                          AS avg_order_value
    FROM orders
    GROUP BY region, state
),
region_totals AS (
    SELECT
        region,
        SUM(total_sales) AS region_sales
    FROM regional_stats
    GROUP BY region
)
SELECT
    rs.region,
    rs.state,
    rs.total_orders,
    rs.unique_customers,
    rs.total_sales,
    rs.total_profit,
    rs.profit_margin_pct,
    rs.avg_order_value,
    ROUND(rs.total_sales * 100.0 / rt.region_sales, 1) AS pct_of_region_sales,
    RANK() OVER (PARTITION BY rs.region ORDER BY rs.total_sales DESC) AS rank_in_region
FROM regional_stats rs
JOIN region_totals rt ON rs.region = rt.region
ORDER BY rs.region, rs.total_sales DESC;
