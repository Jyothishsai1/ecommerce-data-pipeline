import logging
import os
from datetime import timedelta

import pendulum
from airflow import DAG
from airflow.operators.python import PythonOperator

from scripts.extract_products import extract_products
from scripts.load_products import load_products
from scripts.transform_products import transform_products


logger = logging.getLogger(__name__)


DATA_DIR = os.getenv("DATA_DIR", "/opt/airflow/data")
API_URL = os.getenv("API_URL", "https://fakestoreapi.com/products")


def extract_task_callable(output_path: str, api_url: str) -> str:
    try:
        logger.info("Running extract_task for output_path=%s", output_path)
        return extract_products(output_path=output_path, api_url=api_url)
    except Exception:
        logger.exception("extract_task failed: output_path=%s", output_path)
        raise


def transform_task_callable(input_path: str, output_path: str) -> str:
    try:
        logger.info("Running transform_task: %s -> %s", input_path, output_path)
        return transform_products(input_path=input_path, output_path=output_path)
    except Exception:
        logger.exception("transform_task failed: %s -> %s", input_path, output_path)
        raise


def load_task_callable(input_path: str) -> str:
    try:
        logger.info("Running load_task for input_path=%s", input_path)
        return load_products(input_path=input_path)
    except Exception:
        logger.exception("load_task failed: input_path=%s", input_path)
        raise


default_args = {
    "owner": "data-eng",
    "depends_on_past": False,
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,
    "execution_timeout": timedelta(minutes=15),
}


with DAG(
    dag_id="ecommerce_products_pipeline",
    default_args=default_args,
    description="Extract/Transform/Load FakeStore products into Postgres",
    schedule="0 2 * * *",  # daily at 02:00 UTC
    start_date=pendulum.datetime(2026, 3, 23, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    tags=["ecommerce", "airflow", "postgres"],
) as dag:
    # Use Airflow's `ds` (execution date) for deterministic file naming.
    raw_path = os.path.join(DATA_DIR, "raw", f"products_{{{{ ds }}}}.json")
    processed_path = os.path.join(DATA_DIR, "processed", f"products_{{{{ ds }}}}.json")

    extract_task = PythonOperator(
        task_id="extract_task",
        python_callable=extract_task_callable,
        op_kwargs={"output_path": raw_path, "api_url": API_URL},
    )

    transform_task = PythonOperator(
        task_id="transform_task",
        python_callable=transform_task_callable,
        op_kwargs={"input_path": raw_path, "output_path": processed_path},
    )

    load_task = PythonOperator(
        task_id="load_task",
        python_callable=load_task_callable,
        op_kwargs={"input_path": processed_path},
    )

    extract_task >> transform_task >> load_task

