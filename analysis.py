# analysis.py — run all SQL queries and generate the insights report

import sqlite3
import pandas as pd
import logging
import sys
import os
from datetime import datetime
from config import QUERY_DIR, OUTPUT_DIR, REPORT_PATH
from db_setup import build_database

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join(OUTPUT_DIR, "analysis.log")),
    ],
)
logger = logging.getLogger(__name__)


def run_query(conn: sqlite3.Connection, filename: str) -> pd.DataFrame:
    path = os.path.join(QUERY_DIR, filename)
    with open(path, "r") as f:
        sql = f.read()
    return pd.read_sql_query(sql, conn)


def format_section(title: str, df: pd.DataFrame, note: str = "") -> str:
    lines = [f"\n{'─' * 60}", f"  {title}", f"{'─' * 60}"]
    if note:
        lines.append(f"  {note}\n")
    lines.append(df.to_string(index=False))
    return "\n".join(lines)


def generate_report(conn: sqlite3.Connection) -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    sections = [
        "=" * 60,
        "  SQL BUSINESS ANALYTICS — INSIGHTS REPORT",
        f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 60,
    ]

    # 1 — Revenue trends
    logger.info("Running: Revenue Trends")
    df1 = run_query(conn, "01_revenue_trends.sql")
    df1.to_csv(os.path.join(OUTPUT_DIR, "revenue_trends.csv"), index=False)
    sections.append(format_section(
        "1. REVENUE & PROFIT TRENDS (Month-over-Month)",
        df1[["month", "total_sales", "total_profit", "profit_margin_pct", "mom_growth_pct"]].head(12),
        "Insight: Tracks seasonality and identifies high/low revenue periods."
    ))

    # 2 — Product performance
    logger.info("Running: Product Performance")
    df2 = run_query(conn, "02_product_performance.sql")
    df2.to_csv(os.path.join(OUTPUT_DIR, "product_performance.csv"), index=False)
    sections.append(format_section(
        "2. TOP PRODUCTS BY REVENUE (with margin tier)",
        df2[["product_name", "category", "total_sales", "total_profit", "profit_margin_pct", "margin_tier"]].head(10),
        "Insight: Flags high-revenue but low-margin products for pricing review."
    ))

    # 3 — Customer segmentation
    logger.info("Running: Customer RFM Segmentation")
    df3 = run_query(conn, "03_customer_segmentation.sql")
    df3.to_csv(os.path.join(OUTPUT_DIR, "customer_segments.csv"), index=False)
    sections.append(format_section(
        "3. CUSTOMER SEGMENTS (RFM Analysis)",
        df3,
        "Insight: Champions & Loyal Customers = retention focus. At Risk / Lost = win-back campaigns."
    ))

    # 4 — Regional analysis
    logger.info("Running: Regional Analysis")
    df4 = run_query(conn, "04_regional_analysis.sql")
    df4.to_csv(os.path.join(OUTPUT_DIR, "regional_analysis.csv"), index=False)
    top_states = df4.groupby("region").head(3)
    sections.append(format_section(
        "4. REGIONAL PERFORMANCE (Top 3 States per Region)",
        top_states[["region", "state", "total_sales", "total_profit", "profit_margin_pct", "rank_in_region"]],
        "Insight: Identifies underperforming regions for targeted sales investment."
    ))

    # 5 — Discount impact
    logger.info("Running: Discount Impact Analysis")
    df5 = run_query(conn, "05_discount_impact.sql")
    df5.to_csv(os.path.join(OUTPUT_DIR, "discount_impact.csv"), index=False)
    sections.append(format_section(
        "5. DISCOUNT IMPACT ON PROFITABILITY",
        df5,
        "Insight: Discounts above 20% typically generate unprofitable orders — recommend capping at 20%."
    ))

    sections += [f"\n{'=' * 60}", "  All CSVs saved to outputs/", "=" * 60]
    report = "\n".join(sections)

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)

    print("\n" + report)
    logger.info(f"Report saved to {REPORT_PATH}")


def main():
    logger.info("Building database from CSV...")
    conn = build_database()
    logger.info("Running all analyses...")
    generate_report(conn)
    conn.close()


if __name__ == "__main__":
    main()
