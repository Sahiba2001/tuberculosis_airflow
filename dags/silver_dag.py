from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

with DAG(
    dag_id="silver_tb_dag",
    start_date=datetime(2024, 1, 1),
    schedule_interval=None,
    catchup=False,
) as dag:

    silver_job = BashOperator(
        task_id="silver_excel_to_parquet",
        bash_command="/home/sahiba/anaconda3/envs/airflow/bin/spark-submit /home/sahiba/airflow-medical/spark_jobs/silver_transform.py"
    )

    silver_job
