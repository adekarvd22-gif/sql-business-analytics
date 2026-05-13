-- 01_revenue_trends.sql
-- Business Question: How has revenue and profit trended month-over-month?
-- Identifies seasonality and growth patterns for executive reporting.

SELECT
    month,
    total_sales,
    total_profit,
    total_orders,
    unique_customers,
    ROUND(total_profit * 100.0 / NULLIF(total_sales, 0), 1)          AS profit_margin_pct,
    ROUND(total_sales - LAG(total_sales) OVER (ORDER BY month), 2)   AS mom_sales_change,
    ROUND(
        (total_sales - LAG(total_sales) OVER (ORDER BY month)) * 100.0
        / NULLIF(LAG(total_sales) OVER (ORDER BY month), 0), 1
    )                                                                  AS mom_growth_pct
FROM monthly_revenue
ORDER BY month;
