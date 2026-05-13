-- 02_product_performance.sql
-- Business Question: Which products drive the most revenue, and which are unprofitable?
-- Guides inventory decisions and pricing strategy.

WITH product_stats AS (
    SELECT
        product_id,
        product_name,
        category,
        sub_category,
        ROUND(SUM(sales), 2)                          AS total_sales,
        ROUND(SUM(profit), 2)                         AS total_profit,
        COUNT(DISTINCT order_id)                      AS total_orders,
        ROUND(SUM(profit) * 100.0 / SUM(sales), 1)   AS profit_margin_pct,
        ROUND(AVG(discount), 3)                       AS avg_discount
    FROM orders
    GROUP BY product_id, product_name, category, sub_category
)
SELECT
    product_name,
    category,
    sub_category,
    total_sales,
    total_profit,
    total_orders,
    profit_margin_pct,
    avg_discount,
    RANK() OVER (ORDER BY total_sales DESC)   AS sales_rank,
    RANK() OVER (ORDER BY total_profit DESC)  AS profit_rank,
    CASE
        WHEN profit_margin_pct < 0  THEN 'Unprofitable'
        WHEN profit_margin_pct < 10 THEN 'Low Margin'
        WHEN profit_margin_pct < 25 THEN 'Healthy'
        ELSE 'High Margin'
    END AS margin_tier
FROM product_stats
ORDER BY total_sales DESC
LIMIT 20;
