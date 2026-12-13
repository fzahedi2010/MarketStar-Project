from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    'owner': 'marketstar',
    'depends_on_past': False,
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

with DAG(
    'marketstar_etl_pipeline',
    default_args=default_args,
    description='ETL Pipeline for MarketStar Project',
    schedule_interval=timedelta(days=1),
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=['marketstar', 'etl'],
) as dag:

    task1_ingest = BashOperator(
        task_id='load_raw_data',
        bash_command='echo "Step 1: Ingesting Raw Data..."',
    )

    task2_validate = BashOperator(
        task_id='validate_staging_data',
        bash_command='echo "Step 2: Validating Staging Data..."',
    )

    task3_transform = BashOperator(
        task_id='transform_star_schema',
        bash_command='echo "Step 3: Transforming Star Schema..."',
    )

    task4_reconcile = BashOperator(
        task_id='reconcile_financials',
        bash_command='echo "Step 4: Reconciling Financials..."',
    )

    task1_ingest >> task2_validate >> task3_transform >> task4_reconcile