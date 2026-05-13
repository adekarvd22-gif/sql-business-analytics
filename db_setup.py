# db_setup.py — load CSV into SQLite and create analytical views

import sqlite3
import pandas as pd
import logging
import os
from config import DATA_PATH, DB_PATH, OUTPUT_DIR

logger = logging.getLogger(__name__)


def build_database() -> sqlite3.Connection:
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    df = pd.read_csv(DATA_PATH, parse_dates=["order_date"])
    logger.info(f"Loaded {len(df):,} rows from {DATA_PATH}")

    conn = sqlite3.connect(DB_PATH)
    df.to_sql("orders", conn, if_exists="replace", index=False)
    logger.info(f"Database created at {DB_PATH} with {len(df):,} records")

    conn.execute("""
        CREATE VIEW IF NOT EXISTS monthly_revenue AS
        SELECT
            strftime('%Y-%m', order_date)   AS month,
            SUM(sales)                       AS total_sales,
            SUM(profit)                      AS total_profit,
            COUNT(DISTINCT order_id)         AS total_orders,
            COUNT(DISTINCT customer_id)      AS unique_customers
        FROM orders
        GROUP BY month
        ORDER BY month
    """)

    conn.execute("""
        CREATE VIEW IF NOT EXISTS customer_rfm AS
        WITH last_order AS (
            SELECT MAX(order_date) AS max_date FROM orders
        )
        SELECT
            customer_id,
            customer_name,
            segment,
            CAST(julianday((SELECT max_date FROM last_order)) -
                 julianday(MAX(order_date)) AS INTEGER)  AS recency_days,
            COUNT(DISTINCT order_id)                     AS frequency,
            ROUND(SUM(sales), 2)                         AS monetary
        FROM orders
        GROUP BY customer_id, customer_name, segment
    """)

    conn.commit()
    logger.info("Analytical views created")
    return conn


def get_connection() -> sqlite3.Connection:
    if not os.path.exists(DB_PATH):
        return build_database()
    return sqlite3.connect(DB_PATH)
