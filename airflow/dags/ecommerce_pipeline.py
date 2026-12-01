from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.python import PythonOperator
from datetime import datetime, timedelta
import boto3
import os

default_args = {
    'owner': 'dawood',
    'retries': 1,
    'retry_delay': timedelta(minutes=5)
}

def upload_to_s3():
    s3 = boto3.client(
        's3',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
        region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
    )
    raw_data_path = '/opt/airflow/raw_data'
    for filename in os.listdir(raw_data_path):
        if filename.endswith('.csv'):
            s3.upload_file(
                f'{raw_data_path}/{filename}',
                os.environ['AWS_BUCKET_NAME'],
                f'olist/{filename}'
            )
            print(f'Uploaded: {filename}')

with DAG(
    dag_id='ecommerce_pipeline',
    default_args=default_args,
    description='E-Commerce ETL Pipeline',
    schedule=timedelta(days=1),
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1  # runs share the raw schema; overlapping loads collide
) as dag:

    upload_task = PythonOperator(
        task_id='upload_raw_data_to_s3',
        python_callable=upload_to_s3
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
