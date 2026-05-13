-- 05_discount_impact.sql
-- Business Question: Are discounts helping or hurting profitability?
-- Quantifies the trade-off between discount levels and profit margin.

WITH discount_buckets AS (
    SELECT
        order_id,
        product_name,
        category,
        sales,
        profit,
        discount,
        CASE
            WHEN discount = 0          THEN '0% — No Discount'
            WHEN discount <= 0.10      THEN '1–10%'
            WHEN discount <= 0.20      THEN '11–20%'
            WHEN discount <= 0.30      THEN '21–30%'
            WHEN discount <= 0.50      THEN '31–50%'
            ELSE '50%+'
        END AS discount_tier
    FROM orders
)
SELECT
    discount_tier,
    COUNT(*)                                        AS num_orders,
    ROUND(AVG(sales), 2)                            AS avg_order_value,
    ROUND(AVG(profit), 2)                           AS avg_profit,
    ROUND(SUM(profit), 2)                           AS total_profit,
    ROUND(AVG(profit) * 100.0 / NULLIF(AVG(sales), 0), 1) AS avg_margin_pct,
    SUM(CASE WHEN profit < 0 THEN 1 ELSE 0 END)    AS unprofitable_orders,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1
    )                                               AS pct_unprofitable
FROM discount_buckets
GROUP BY discount_tier
ORDER BY discount_tier;
