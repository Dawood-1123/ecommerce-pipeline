# E-Commerce Analytics Pipeline

An end-to-end analytics project built with the Brazilian Olist e-commerce dataset. The project uploads raw CSV data to Amazon S3, loads it into a PostgreSQL warehouse, transforms it with dbt, orchestrates every step with Apache Airflow, and presents business metrics in Power BI.

## Architecture

```text
Olist CSV files (raw_data/)
    |
    v
Amazon S3 (olist/)
    |
    v
PostgreSQL warehouse: raw schema
    |
    v
dbt: analytics_staging views -> analytics_marts tables (+ data tests)
    |
    v
Power BI dashboard
```

Airflow runs the whole pipeline daily: `upload_raw_data_to_s3` >> `load_to_postgres` >> `dbt_build`.

## Tech stack

- **Orchestration:** Apache Airflow 3, Docker Compose
- **Storage:** Amazon S3
- **Warehouse:** PostgreSQL 16 (Docker)
- **Transformation:** dbt (Postgres)
- **Visualization:** Power BI
- **Languages:** Python, SQL

## Data model

dbt builds staging views from the `raw` schema and these marts in `analytics_marts`:

- `fct_orders` - order-level metrics, payments, freight, item counts, and delivery time
- `fct_revenue` - monthly delivered-order revenue and order metrics
- `dim_customers` - customer location and lifetime order metrics
- `dim_sellers` - seller location, sales volume, and revenue metrics

`models/marts/schema.yml` tests the key columns for uniqueness, nulls, and referential integrity (`fct_orders.customer_id` -> `dim_customers`).

## Repository structure

```text
airflow/                 Airflow DAG, Dockerfile, and Docker Compose (incl. the Postgres warehouse)
dbt_project/ecommerce/   dbt staging and mart models, tests, and profiles.yml
raw_data/                Source Olist CSV files
scripts/                 S3 upload and Postgres load scripts
ecommerce-dashboard.pbix Power BI dashboard
run_dbt.ps1              Runs dbt build inside the Airflow container
```

## Setup

### 1. Configure AWS credentials

Fill in the AWS variables in `airflow/.env` (see `.env.example`). Never commit `.env`.

### 2. Start Airflow and the warehouse

```powershell
cd airflow
docker compose build
docker compose up airflow-init
docker compose up -d
```

The Airflow UI is at `http://localhost:8080`. The warehouse is at `localhost:5433` (database, user, and password: `ecommerce`).

### 3. Run the pipeline

Trigger the `ecommerce_pipeline` DAG in the Airflow UI, or from the command line:

```powershell
docker compose exec airflow-scheduler airflow dags test ecommerce_pipeline
```

To rerun only the dbt models and tests: `./run_dbt.ps1` from the repo root.

### Running the scripts without Airflow (optional)

With the warehouse running, install `requirements.txt` and run `python scripts/upload_to_s3.py` and `python scripts/load_to_postgres.py`. Both read `.env` in the repo root. They default to `localhost:5433`.

## Dashboard

In Power BI Desktop, open `ecommerce-dashboard.pbix` and point it at the PostgreSQL database `localhost:5433` / `ecommerce`, tables in the `analytics_marts` schema.

## Dataset

This project uses the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). It is included for local exploration and learning purposes.
