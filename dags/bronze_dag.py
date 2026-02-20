from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

TB_URL = "https://datasafe-h5afbhf4gwctabaa.z01.azurefd.net/api/Download/TOP/rep_tb/data"
OUT_FILE = "/home/sahiba/airflow-medical/data/bronze/rep_tb.xlsx"

with DAG(
    dag_id="bronze_tb_dag",
    start_date=datetime(2024, 1, 1),
    schedule_interval=None,
    catchup=False,
) as dag:

    download_tb = BashOperator(
        task_id="download_tb_csv",
        bash_command=f"curl -L -o {OUT_FILE} {TB_URL}"
    )

    download_tb

