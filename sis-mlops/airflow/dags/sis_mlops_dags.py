"""DAGs de sis-mlops: Airflow solo orquesta la CLI."""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT = "/opt/sis-mlops"
DEFAULT_ARGS = {"retries": 1, "retry_delay": timedelta(minutes=10),
                "execution_timeout": timedelta(hours=3)}


def _dag(dag_id: str, schedule: str, command: str) -> DAG:
    with DAG(dag_id, schedule=schedule, start_date=datetime(2026, 1, 1), catchup=False,
             default_args=DEFAULT_ARGS, tags=["sis-mlops"]) as dag:
        BashOperator(task_id=command.split()[0], bash_command=f"cd {PROJECT} && python main.py {command}")
    return dag


training = _dag("sis_mlops_training", "0 3 5 * *", "pipeline --optimize")
monitoring = _dag("sis_mlops_monitoring", "0 4 * * 1", "monitor --retrain")
batch_inference = _dag("sis_mlops_batch_inference", "0 6 6 * *", "predict --horizon 3")
