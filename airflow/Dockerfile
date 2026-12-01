FROM apache/airflow:3.2.2
# dbt for the dbt_build task; pandas, SQLAlchemy and psycopg2 already ship with the image
RUN pip install --no-cache-dir dbt-postgres python-dotenv
