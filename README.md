# E-Commerce Analytics Pipeline

An end-to-end analytics project built with the Brazilian Olist e-commerce dataset. It uploads raw CSV data to Amazon S3, loads it into Snowflake, transforms it with dbt, orchestrates ingestion through Apache Airflow, and surfaces business metrics in Power BI.

## Architecture

```
Olist CSV files → Amazon S3 → Snowflake RAW → dbt staging/marts → Power BI
```

## Tech stack

- Apache Airflow and Docker Compose
- Amazon S3
- Snowflake
- dbt Core with dbt-snowflake
- Python
- Power BI

## Repository structure

```
airflow/                 Airflow DAG and Docker Compose configuration
dbt_project/ecommerce/   dbt staging and mart models
raw_data/                Source Olist CSV files
scripts/                 S3 upload and Snowflake loading scripts
ecommerce-dashboard.pbix Power BI dashboard
```

## Local setup

1. Copy `.env.example` to `.env` and configure AWS and Snowflake credentials.
2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Upload the source data:

   ```powershell
   python scripts/upload_to_s3.py
   ```

4. Load data into Snowflake:

   ```powershell
   python scripts/load_to_snowflake.py
   ```

5. Configure a dbt Snowflake profile named `ecommerce`, then run:

   ```powershell
   cd dbt_project/ecommerce
   dbt run
   dbt test
   ```

6. Optionally start Airflow:

   ```powershell
   cd airflow
   docker compose up airflow-init
   docker compose up
   ```

## Data model

- `fct_orders` — order-level payments, freight, item counts, and delivery metrics
- `fct_revenue` — monthly delivered-order revenue and order metrics
- `dim_customers` — customer locations and lifetime-order metrics
- `dim_sellers` — seller locations, sales volume, and revenue

## Security

Never commit `.env`, cloud credentials, or warehouse passwords. Review the Snowflake loader before running it because it recreates the RAW tables.
