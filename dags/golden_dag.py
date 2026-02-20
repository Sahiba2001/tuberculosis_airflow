from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

BASE = "/home/sahiba/airflow-medical"
SPARK_SUBMIT = "/home/sahiba/anaconda3/envs/airflow/bin/spark-submit"
JDBC_JAR = f"{BASE}/postgresql-42.7.3.jar"
PG_URL = "postgresql://airflow_user:airflow123@localhost:5432/medical_dw"

with DAG(
    dag_id="golden_tb_dag",
    start_date=datetime(2024, 1, 1),
    schedule_interval=None,
    catchup=False,
) as dag:

    stage_to_postgres = BashOperator(
        task_id="stage_to_postgres",
        bash_command=f"{SPARK_SUBMIT} --jars {JDBC_JAR} {BASE}/spark_jobs/golden_stage_to_pg.py"
    )

    merge_into_final_tables = BashOperator(
        task_id="merge_into_final_tables",
        bash_command=f"psql \"{PG_URL}\" -f {BASE}/sql/tb_merge.sql"
    )

    stage_to_postgres >> merge_into_final_tables
