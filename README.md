# E-Commerce Analytics Pipeline

An end-to-end analytics project built with the Brazilian Olist e-commerce dataset. The project uploads raw CSV data to Amazon S3, loads it into a PostgreSQL warehouse, transforms it with dbt, orchestrates every step with Apache Airflow, and presents the results in a Power BI dashboard.

## Architecture

```mermaid
flowchart LR
    A[Olist CSVs<br/>raw_data/] -->|upload_raw_data_to_s3| B[(Amazon S3)]
    B -->|load_to_postgres| C[(PostgreSQL<br/>raw schema)]
    C -->|dbt_build| D[analytics_staging<br/>views]
    D --> E[analytics_marts<br/>tables + tests]
    E --> F[Power BI]
```

Airflow runs the whole pipeline daily: `upload_raw_data_to_s3` >> `load_to_postgres` >> `dbt_build`. The load step reads the files back from S3, so the bucket is the pipeline's source of truth. A full run takes about a minute.

![Successful Airflow run](docs/airflow_dag.png)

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
- `dim_customers` - customer location and lifetime order metrics (one row per `customer_id`; lifetime metrics are per real person via `customer_unique_id`, since Olist issues a new `customer_id` for every order)
- `dim_sellers` - seller location, sales volume, and revenue metrics

`models/marts/schema.yml` tests the key columns for uniqueness, nulls, and referential integrity (`fct_orders.customer_id` -> `dim_customers`).

## Key findings

From the marts built on the full dataset (99,441 orders, Sep 2016 - Oct 2018):

- **R$15.4M revenue** from 96,478 delivered orders, with an average order value of **R$159.86**.
- **Late deliveries hurt reviews:** orders delivered after the estimated date average **2.57 / 5**, against **4.29 / 5** for on-time orders. 8.1% of delivered orders were late, and the average delivery took 12.5 days.
- **Very few repeat customers:** only **3.1%** of 96,096 unique customers ordered more than once, so growth came from new customers.
- **Peak month was November 2017** (Black Friday): 7,289 orders and R$1.15M revenue.
- **Top categories by revenue:** health & beauty, watches & gifts, bed/bath/table.
- **Customers are concentrated in the southeast:** São Paulo alone accounts for 42% of customers.

```mermaid
xychart-beta
    title "Monthly revenue, delivered orders (R$ thousands)"
    x-axis ["Jan 17", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan 18", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"]
    y-axis "R$ thousands" 0 --> 1200
    bar [128, 271, 414, 391, 567, 490, 566, 646, 701, 751, 1154, 843, 1079, 967, 1121, 1133, 1129, 1012, 1028, 985]
```

## Repository structure

```text
docs/                    README images
airflow/                 Airflow DAG, Dockerfile, and Docker Compose (incl. the Postgres warehouse)
dbt_project/ecommerce/   dbt staging and mart models, tests, and profiles.yml
raw_data/                Source Olist CSV files
scripts/                 S3 upload and Postgres load scripts
dashboard/               Power BI dashboard (Power BI Project, .pbip)
run_dbt.ps1              Runs dbt build inside the Airflow container
```

## Setup

### 1. Configure AWS

Requires Docker Desktop and an AWS account.

1. Create an S3 bucket, and an IAM user with access to it.
2. Create `airflow/.env` with that user's access key (see `.env.example`). Never commit `.env`.

```text
AIRFLOW_UID=50000
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_BUCKET_NAME=your-bucket-name
AWS_DEFAULT_REGION=us-east-1
```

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

With the warehouse running, copy `airflow/.env` to `.env` in the repo root, install `requirements.txt`, and run `python scripts/upload_to_s3.py` and `python scripts/load_to_postgres.py`. Both read the root `.env`; the load script connects to the warehouse at `localhost:5433`.

## Dashboard

`dashboard/EcommerceDashboard.pbip` is a Power BI Project: the model and report are plain text files, so changes show up in git diffs. It imports the dbt marts (plus three staging views) from the Postgres warehouse and has two pages:

- **Overview** - revenue, delivered orders, average order value, average delivery days and repeat-customer rate; monthly revenue; revenue by product category
- **Delivery & Customers** - late-delivery rate, average review score for late vs on-time orders, unique customers, customers by state

The measures use the same definitions as the key findings above, so the dashboard and this README report the same numbers.

To open it, start the Docker stack and run the pipeline once, then open the `.pbip` file in Power BI Desktop and click **Refresh now**. When asked, choose **Database** credentials `ecommerce` / `ecommerce`, and accept the unencrypted connection (the local Docker database has no SSL). The server and database are the `PgServer` and `PgDatabase` parameters (**Transform data > Edit parameters**).

## Dataset

This project uses the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). It is included for local exploration and learning purposes.
