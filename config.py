# config.py

import os

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_DIR   = os.path.join(BASE_DIR, "data")
QUERY_DIR  = os.path.join(BASE_DIR, "queries")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

DATA_PATH   = os.path.join(DATA_DIR,   "sales_data.csv")
DB_PATH     = os.path.join(OUTPUT_DIR, "sales.db")
REPORT_PATH = os.path.join(OUTPUT_DIR, "insights_report.txt")
