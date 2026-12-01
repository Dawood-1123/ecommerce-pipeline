# Runs dbt (models + tests) inside the Airflow worker, which has dbt-postgres installed
docker compose -f airflow/docker-compose.yaml exec airflow-worker bash -c "cd /opt/airflow/dbt && dbt build --target-path /tmp/dbt-target --log-path /tmp/dbt-logs"
