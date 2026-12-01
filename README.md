# E-Commerce Analytics Pipeline

An end-to-end analytics project built with the Brazilian Olist e-commerce dataset. The project ingests raw CSV data, stores it in Amazon S3, loads it into Snowflake, transforms it with dbt, orchestrates ingestion with Apache Airflow, and presents business metrics in Power BI.

## Architecture

```text
Olist CSV files
    |
    v
Amazon S3 (raw/olist)
    |
    v
Snowflake RAW schema
    |
    v
dbt staging models -> dbt marts
    |
    v
Power BI dashboard
```

Airflow runs the whole pipeline daily: `upload_raw_data_to_s3` >> `load_to_snowflake` >> `dbt_build` (models + data tests). Each step can also be run by hand with the scripts below.

## Tech stack

- **Orchestration:** Apache Airflow, Docker Compose
- **Storage:** Amazon S3
- **Warehouse:** Snowflake
- **Transformation:** dbt (Snowflake)
- **Analysis and visualization:** Power BI
- **Languages:** Python, SQL

## Data model

The dbt project creates staging views from the `RAW` schema and the following analytical marts (key columns are tested for uniqueness, nulls, and referential integrity in `models/marts/schema.yml`):

- `fct_orders` - order-level metrics, payments, freight, item counts, and delivery time
- `fct_revenue` - monthly delivered-order revenue and order metrics
- `dim_customers` - customer location and lifetime order metrics
- `dim_sellers` - seller location, sales volume, and revenue metrics

## Repository structure

```text
airflow/                 Airflow DAG and Docker Compose configuration
dbt_project/ecommerce/   dbt staging and mart models
raw_data/                Source Olist CSV files
scripts/                 S3 upload and Snowflake load scripts
ecommerce-dashboard.pbix Power BI dashboard
run_dbt.ps1              Convenience script for dbt runs
```

## Local setup

### 1. Configure credentials

Copy `.env.example` to `.env` and fill in your AWS and Snowflake credentials. Never commit `.env`.

### 2. Install Python dependencies

```powershell
pip install -r requirements.txt
```

### 3. Upload source data to S3

```powershell
python scripts/upload_to_s3.py
```

### 4. Load data into Snowflake

Ensure the `ECOMMERCE` database and `RAW` schema exist. The loader drops and recreates every `RAW` table, then run:

```powershell
python scripts/load_to_snowflake.py
```

### 5. Configure and run dbt

Create a Snowflake profile in your local `~/.dbt/profiles.yml` using the `ecommerce` profile, then run:

```powershell
cd dbt_project/ecommerce
dbt build
```

Or from the repo root, `./run_dbt.ps1` loads `.env` and runs `dbt build`.

### 6. Run the full pipeline in Airflow (optional)

Add `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, and `SNOWFLAKE_PASSWORD` (optionally `SNOWFLAKE_ROLE`) to `airflow/.env` alongside the AWS variables. The custom image (`airflow/Dockerfile`) adds the Snowflake connector and dbt, and uses the env-var based profile in `airflow/dbt_profiles/`.

```powershell
cd airflow
docker compose build
docker compose up airflow-init
docker compose up
```

Then trigger the `ecommerce_pipeline` DAG.

The Airflow UI is available at `http://localhost:8080`.

## Dashboard

Open `ecommerce-dashboard.pbix` with Power BI Desktop after the dbt marts are built. The dashboard is designed to explore monthly revenue, order trends, customer activity, seller performance, and delivery time.

## Dataset

This project uses the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). It is included for local exploration and learning purposes.
