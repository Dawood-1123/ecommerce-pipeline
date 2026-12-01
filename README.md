# E-Commerce Analytics Pipeline

An end-to-end data pipeline on 100K real orders from Olist, a Brazilian e-commerce marketplace. Raw CSVs go to Amazon S3, are loaded into a PostgreSQL warehouse, modelled and tested with dbt, orchestrated daily by Apache Airflow, and reported in a Power BI dashboard.

![Power BI dashboard: overview](docs/dashboard_overview.png)

**At a glance**

- **One command runs everything:** a three-step Airflow pipeline (upload to S3, load to Postgres, dbt build) processes about 1.55 million rows across 9 tables in about a minute.
- **Tested data:** each run builds 12 dbt models and runs 10 data tests (unique and not-null keys, plus referential integrity between orders and customers). The pipeline fails if any test fails.
- **Fully reproducible:** the whole stack runs locally in Docker. Credentials stay in an untracked `.env` file, and the dashboard is a text-based Power BI Project that can be reviewed in git.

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

![Power BI dashboard: delivery, reviews and customers](docs/dashboard_delivery.png)

## Architecture

```mermaid
flowchart LR
    A[Olist CSVs<br/>raw_data/] -->|upload_raw_data_to_s3| B[(Amazon S3)]
    B -->|load_to_postgres| C[(PostgreSQL<br/>raw schema)]
    C -->|dbt_build| D[analytics_staging<br/>views]
    D --> E[analytics_marts<br/>tables + tests]
    E --> F[Power BI]
```

Airflow runs the whole pipeline daily: `upload_raw_data_to_s3` >> `load_to_postgres` >> `dbt_build`. The load step reads the files back from S3, so the bucket is the pipeline's source of truth.

![Successful Airflow run](docs/airflow_dag.png)

## Tech stack

- **Orchestration:** Apache Airflow 3, Docker Compose
- **Storage:** Amazon S3
- **Warehouse:** PostgreSQL 16 (Docker); originally Snowflake (see [Why Postgres instead of Snowflake](#why-postgres-instead-of-snowflake))
- **Transformation and testing:** dbt (Postgres)
- **Visualization:** Power BI (Power BI Project format)
- **Languages:** Python, SQL, DAX

## Data model

dbt builds staging views from the `raw` schema and these marts in `analytics_marts`:

- `fct_orders` - order-level metrics, payments, freight, item counts, and delivery time
- `fct_revenue` - monthly delivered-order revenue and order metrics
- `dim_customers` - customer location and lifetime order metrics (one row per `customer_id`; lifetime metrics are per real person via `customer_unique_id`, since Olist issues a new `customer_id` for every order)
- `dim_sellers` - seller location, sales volume, and revenue metrics

`models/marts/schema.yml` tests the key columns for uniqueness, nulls, and referential integrity (`fct_orders.customer_id` -> `dim_customers`).

## Design decisions

- **S3 is the source of truth.** The load step reads the files back from S3 rather than from local disk, so the warehouse always matches what was ingested.
- **Postgres in Docker instead of a cloud warehouse.** The project started on Snowflake; see below for why it moved.
- **Customer metrics use the real customer ID.** Olist creates a new `customer_id` for every order, so counting orders per `customer_id` would show every customer as a one-time buyer. Lifetime metrics are grouped by `customer_unique_id` instead.
- **Fast, typed loads.** pandas infers column types and creates each table; PostgreSQL `COPY` then bulk-loads the rows. Zip codes are kept as text so leading zeros survive.
- **One definition per number.** The Power BI measures use the same definitions as the key findings above, so the dashboard and this README report the same figures.
- **Local services stay local.** The warehouse and Airflow UI only listen on `127.0.0.1`. No cloud credentials are committed; the only passwords in the repo are the local Docker defaults.

### Why Postgres instead of Snowflake

The pipeline was first built on Snowflake, using a free trial account. When the trial expired, Snowflake suspended all of the account's virtual warehouses, so every load and `dbt build` failed with *"Your free trial has ended and all of your virtual warehouses have been suspended."* Rather than pay to keep a portfolio project running, I moved the warehouse to PostgreSQL 16 running in Docker next to Airflow. The whole stack now runs locally, at no cost, for anyone who clones the repo.

The switch was small because dbt keeps the models mostly warehouse-agnostic:

- **Loader:** `load_to_snowflake.py` was replaced by `load_to_postgres.py`, which reads the files from S3 and bulk-loads them with PostgreSQL `COPY`.
- **dbt profile:** the Snowflake profile was replaced by a Postgres one (`dbt_project/ecommerce/profiles.yml`), and the source schema changed from `ECOMMERCE.RAW` to `raw`.
- **SQL:** Snowflake's `datediff('day', ...)` became dbt's cross-database `dbt.datediff` macro, and `round()` calls gained a `::numeric` cast, which Postgres needs to round floating-point values. No model logic changed.
- **Infrastructure:** a `warehouse` Postgres service was added to the Docker Compose file.

## Repository structure

```text
airflow/                 Airflow DAG, Dockerfile, and Docker Compose (incl. the Postgres warehouse)
dbt_project/ecommerce/   dbt staging and mart models, tests, and profiles.yml
dashboard/               Power BI dashboard (Power BI Project, .pbip)
scripts/                 S3 upload and Postgres load scripts
raw_data/                Source Olist CSV files
docs/                    README images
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

To open it with data:

1. Start the Docker stack and run the pipeline once.
2. Open the `.pbip` file in Power BI Desktop.
3. Go to **Transform data > Data source settings**, select `localhost:5433;ecommerce`, and click **Edit Permissions**. Under **Credentials**, click **Edit**, choose **Database**, and enter `ecommerce` / `ecommerce`. Untick **Encrypt connections** (the local Docker database has no SSL).
4. Click **Refresh**.

The server and database are the `PgServer` and `PgDatabase` parameters (**Transform data > Edit parameters**).

## Dataset

This project uses the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). It is included for local exploration and learning purposes.
