import snowflake.connector
import boto3
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

conn = snowflake.connector.connect(
    user=os.getenv("SNOWFLAKE_USER"),
    password=os.getenv("SNOWFLAKE_PASSWORD"),
    account=os.getenv("SNOWFLAKE_ACCOUNT"),
    warehouse="COMPUTE_WH",
    database="ECOMMERCE",
    schema="RAW"
)

cur = conn.cursor()

# Create all raw tables
cur.execute("""
CREATE OR REPLACE TABLE ECOMMERCE.RAW.customers (
    customer_id VARCHAR,
    customer_unique_id VARCHAR,
    customer_zip_code_prefix VARCHAR,
    customer_city VARCHAR,
    customer_state VARCHAR
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ECOMMERCE.RAW.orders (
    order_id VARCHAR,
    customer_id VARCHAR,
    order_status VARCHAR,
    order_purchase_timestamp TIMESTAMP,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ECOMMERCE.RAW.order_items (
    order_id VARCHAR,
    order_item_id INTEGER,
    product_id VARCHAR,
    seller_id VARCHAR,
    shipping_limit_date TIMESTAMP,
    price FLOAT,
    freight_value FLOAT
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ECOMMERCE.RAW.order_payments (
    order_id VARCHAR,
    payment_sequential INTEGER,
    payment_type VARCHAR,
    payment_installments INTEGER,
    payment_value FLOAT
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ECOMMERCE.RAW.order_reviews (
    review_id VARCHAR,
    order_id VARCHAR,
    review_score INTEGER,
    review_comment_title VARCHAR,
    review_comment_message VARCHAR,
    review_creation_date TIMESTAMP,
    review_answer_timestamp TIMESTAMP
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ECOMMERCE.RAW.products (
    product_id VARCHAR,
    product_category_name VARCHAR,
    product_name_lenght FLOAT,
    product_description_lenght FLOAT,
    product_photos_qty FLOAT,
    product_weight_g FLOAT,
    product_length_cm FLOAT,
    product_height_cm FLOAT,
    product_width_cm FLOAT
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ECOMMERCE.RAW.sellers (
    seller_id VARCHAR,
    seller_zip_code_prefix VARCHAR,
    seller_city VARCHAR,
    seller_state VARCHAR
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ECOMMERCE.RAW.geolocation (
    geolocation_zip_code_prefix VARCHAR,
    geolocation_lat FLOAT,
    geolocation_lng FLOAT,
    geolocation_city VARCHAR,
    geolocation_state VARCHAR
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ECOMMERCE.RAW.category_translation (
    product_category_name VARCHAR,
    product_category_name_english VARCHAR
)
""")

print("All tables created successfully!")

# Load CSV files into tables
raw_data_path = os.path.join(os.path.dirname(__file__), '..', 'raw_data')

table_mapping = {
    'olist_customers_dataset.csv': 'ECOMMERCE.RAW.customers',
    'olist_orders_dataset.csv': 'ECOMMERCE.RAW.orders',
    'olist_order_items_dataset.csv': 'ECOMMERCE.RAW.order_items',
    'olist_order_payments_dataset.csv': 'ECOMMERCE.RAW.order_payments',
    'olist_order_reviews_dataset.csv': 'ECOMMERCE.RAW.order_reviews',
    'olist_products_dataset.csv': 'ECOMMERCE.RAW.products',
    'olist_sellers_dataset.csv': 'ECOMMERCE.RAW.sellers',
    'olist_geolocation_dataset.csv': 'ECOMMERCE.RAW.geolocation',
    'product_category_name_translation.csv': 'ECOMMERCE.RAW.category_translation'
}

for filename, table in table_mapping.items():
    filepath = os.path.join(raw_data_path, filename)
    if os.path.exists(filepath):
        df = pd.read_csv(filepath)
        # Upload using pandas + snowflake connector
        from snowflake.connector.pandas_tools import write_pandas
        schema = table.split('.')[1]
        tbl = table.split('.')[2]
        success, nchunks, nrows, _ = write_pandas(conn, df, tbl.upper(), database='ECOMMERCE', schema='RAW', auto_create_table=True, overwrite=True)
        print(f'Loaded {nrows} rows into {table}')
    else:
        print(f'File not found: {filename}')

cur.close()
conn.close()
print("Done!")