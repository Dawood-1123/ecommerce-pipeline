from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'dawood',
    'retries': 1,
    'retry_delay': timedelta(minutes=5)
}

with DAG(
    dag_id='ecommerce_pipeline',
    default_args=default_args,
    description='E-Commerce ETL Pipeline',
    schedule=timedelta(days=1),
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1  # runs share the raw schema; overlapping loads collide
) as dag:

    upload_task = BashOperator(
        task_id='upload_raw_data_to_s3',
        bash_command='python /opt/airflow/scripts/upload_to_s3.py'
    )

    load_task = BashOperator(
        task_id='load_to_postgres',
        bash_command='python /opt/airflow/scripts/load_to_postgres.py'
    )

    # target/log paths kept in /tmp so the container doesn't overwrite local dbt artifacts
    dbt_task = BashOperator(
        task_id='dbt_build',
        bash_command='cd /opt/airflow/dbt && dbt build --target-path /tmp/dbt-target --log-path /tmp/dbt-logs'
    )

    upload_task >> load_task >> dbt_task
