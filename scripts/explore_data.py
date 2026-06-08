import pandas as pd
import os

DATA_PATH = "raw_data/"

files = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv"
]

for file in files:
    path = os.path.join(DATA_PATH, file)
    df = pd.read_csv(path)
    print(f"\n{'='*50}")
    print(f"FILE: {file}")
    print(f"Rows: {len(df):,} | Columns: {len(df.columns)}")
    print(f"Columns: {list(df.columns)}")
    print(f"Nulls:\n{df.isnull().sum()[df.isnull().sum() > 0]}")
    print(f"Sample:\n{df.head(2)}")