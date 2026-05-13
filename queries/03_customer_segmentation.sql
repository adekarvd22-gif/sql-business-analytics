-- 03_customer_segmentation.sql
-- Business Question: Who are our most valuable customers? (RFM Analysis)
-- RFM = Recency, Frequency, Monetary — standard BA framework for customer value scoring.

WITH rfm_scores AS (
    SELECT
        customer_id,
        customer_name,
        segment,
        recency_days,
        frequency,
        monetary,
        NTILE(4) OVER (ORDER BY recency_days ASC)  AS r_score,   -- lower recency = better
        NTILE(4) OVER (ORDER BY frequency DESC)    AS f_score,
        NTILE(4) OVER (ORDER BY monetary DESC)     AS m_score
    FROM customer_rfm
),
rfm_labeled AS (
    SELECT *,
        (r_score + f_score + m_score) AS rfm_total,
        CASE
            WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 2                  THEN 'Loyal Customers'
            WHEN r_score >= 3 AND f_score = 1                   THEN 'Recent Customers'
            WHEN r_score = 2  AND f_score >= 2                  THEN 'At Risk'
            WHEN r_score = 1  AND f_score >= 3                  THEN 'Cannot Lose Them'
            WHEN r_score = 1  AND f_score = 1                   THEN 'Lost'
            ELSE 'Needs Attention'
        END AS rfm_segment
    FROM rfm_scores
)
SELECT
    rfm_segment,
    COUNT(*)                       AS customer_count,
    ROUND(AVG(recency_days), 0)    AS avg_recency_days,
    ROUND(AVG(frequency), 1)       AS avg_orders,
    ROUND(AVG(monetary), 2)        AS avg_revenue,
    ROUND(SUM(monetary), 2)        AS total_revenue
FROM rfm_labeled
GROUP BY rfm_segment
ORDER BY total_revenue DESC;
