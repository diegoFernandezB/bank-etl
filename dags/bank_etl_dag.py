from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys

sys.path.insert(0, "/opt/airflow")

from etl.extract import extract_all
from etl.transform import transform_all
from etl.load import load_all


default_args = {
    "owner": "Diego",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": False,
    "email_on_retry": False,
    "start_date": datetime(2024, 1, 1),
}


def run_etl():
    """Ejecuta el pipeline ETL completo: extract, transform y load."""
    data = extract_all()
    transformed_data = transform_all(data)
    load_all(transformed_data)


with DAG(
    dag_id="bank_etl_dag",
    default_args=default_args,
    schedule_interval="@daily",
    catchup=False,
) as dag:

    task_run_etl = PythonOperator(
        task_id="run_etl",
        python_callable=run_etl,
    )