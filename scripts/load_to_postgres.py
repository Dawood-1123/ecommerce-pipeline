import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

HOST = os.getenv("WAREHOUSE_HOST", "localhost")
PORT = os.getenv("WAREHOUSE_PORT", "5433")
engine = create_engine(f"postgresql+psycopg2://ecommerce:ecommerce@{HOST}:{PORT}/ecommerce")

RAW_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "raw_data")

TABLES = {
    "olist_customers_dataset.csv": "customers",
    "olist_orders_dataset.csv": "orders",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "order_payments",
    "olist_order_reviews_dataset.csv": "order_reviews",
    "olist_products_dataset.csv": "products",
    "olist_sellers_dataset.csv": "sellers",
    "olist_geolocation_dataset.csv": "geolocation",
    "product_category_name_translation.csv": "category_translation",
}

# CASCADE drops the dbt staging views built on raw; dbt recreates them
with engine.begin() as conn:
    conn.execute(text("DROP SCHEMA IF EXISTS raw CASCADE"))
    conn.execute(text("CREATE SCHEMA raw"))

for filename, table in TABLES.items():
    path = os.path.join(RAW_DATA_PATH, filename)
    cols = pd.read_csv(path, nrows=0).columns
    dates = [c for c in cols if "date" in c or "timestamp" in c or c.endswith("_at")]
    zips = {c: str for c in cols if "zip" in c}  # keep leading zeros
    sample = pd.read_csv(path, parse_dates=dates, dtype=zips)

    # pandas creates the typed empty table, COPY bulk-loads the file
    sample.head(0).to_sql(table, engine, schema="raw", index=False)
    raw = engine.raw_connection()
    try:
        with raw.cursor() as cur, open(path, encoding="utf-8") as f:
            cur.copy_expert(f"COPY raw.{table} FROM STDIN WITH CSV HEADER", f)
            cur.execute(f"SELECT count(*) FROM raw.{table}")
            print(f"Loaded {cur.fetchone()[0]} rows into raw.{table}")
        raw.commit()
    finally:
        raw.close()

print("Done!")
