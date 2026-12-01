FROM apache/airflow:3.2.2
# Deps for the Snowflake load and dbt tasks in dags/ecommerce_pipeline.py
RUN pip install --no-cache-dir "snowflake-connector-python[pandas]" python-dotenv dbt-snowflake
COPY dbt_profiles/profiles.yml /opt/airflow/dbt_profiles/profiles.yml
ENV DBT_PROFILES_DIR=/opt/airflow/dbt_profiles
