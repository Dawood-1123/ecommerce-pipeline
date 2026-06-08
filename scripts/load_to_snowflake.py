import snowflake.connector
import boto3
import os
from dotenv import load_dotenv

load_dotenv()

conn = snowflake.connector.connect(
    user=os.getenv("SNOWFLAKE_USER"),
    password=os.getenv("SNOWFLAKE_PASSWORD"),
    account=os.getenv("SNOWFLAKE_ACCOUNT"),
    warehouse="dev_wh",
    database="ecommerce_db",
    schema="raw"
)

cur = conn.cursor()

# Create database, schema, warehouse
cur.execute("CREATE DATABASE IF NOT EXISTS ecommerce_db")
cur.execute("CREATE SCHEMA IF NOT EXISTS ecommerce_db.raw")
cur.execute("""
    CREATE WAREHOUSE IF NOT EXISTS dev_wh
    WAREHOUSE_SIZE = 'X-SMALL'
    AUTO_SUSPEND = 120
    AUTO_RESUME = TRUE
""")

# Create all raw tables
cur.execute("""
CREATE OR REPLACE TABLE ecommerce_db.raw.customers (
    customer_id VARCHAR,
    customer_unique_id VARCHAR,
    customer_zip_code_prefix VARCHAR,
    customer_city VARCHAR,
    customer_state VARCHAR
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ecommerce_db.raw.orders (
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
CREATE OR REPLACE TABLE ecommerce_db.raw.order_items (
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
CREATE OR REPLACE TABLE ecommerce_db.raw.order_payments (
    order_id VARCHAR,
    payment_sequential INTEGER,
    payment_type VARCHAR,
    payment_installments INTEGER,
    payment_value FLOAT
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ecommerce_db.raw.order_reviews (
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
CREATE OR REPLACE TABLE ecommerce_db.raw.products (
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
CREATE OR REPLACE TABLE ecommerce_db.raw.sellers (
    seller_id VARCHAR,
    seller_zip_code_prefix VARCHAR,
    seller_city VARCHAR,
    seller_state VARCHAR
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ecommerce_db.raw.geolocation (
    geolocation_zip_code_prefix VARCHAR,
    geolocation_lat FLOAT,
    geolocation_lng FLOAT,
    geolocation_city VARCHAR,
    geolocation_state VARCHAR
)
""")

cur.execute("""
CREATE OR REPLACE TABLE ecommerce_db.raw.category_translation (
    product_category_name VARCHAR,
    product_category_name_english VARCHAR
)
""")

print("All tables created successfully!")

cur.close()
conn.close()