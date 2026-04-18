from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from etl.pipeline import run_deduplication, run_enrichment, run_geolocation, run_ingestion

default_args = {
    "owner": "etl-team",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="distributed_etl_engine",
    description="Distributed ETL with scraping, enrichment, geolocation and deduplication",
    default_args=default_args,
    schedule_interval="*/30 * * * *",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["etl", "distributed", "fault-tolerant"],
) as dag:
    ingest = PythonOperator(
        task_id="ingest_sources",
        python_callable=run_ingestion,
        execution_timeout=timedelta(minutes=10),
    )

    enrich = PythonOperator(
        task_id="enrich_records",
        python_callable=run_enrichment,
        execution_timeout=timedelta(minutes=10),
    )

    geolocate = PythonOperator(
        task_id="geolocate_records",
        python_callable=run_geolocation,
        execution_timeout=timedelta(minutes=10),
    )

    deduplicate = PythonOperator(
        task_id="deduplicate_records",
        python_callable=run_deduplication,
        execution_timeout=timedelta(minutes=10),
    )

    ingest >> [enrich, geolocate] >> deduplicate
