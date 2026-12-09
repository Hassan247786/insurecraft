"""InsureCraft ELT: Airflow extracts and loads raw data, dbt transforms it, then we reconcile with week 3.

The task code is already written in insurecraft_etl/elt_tasks.py (your week 3 extractors, reused).
Your job: wire it into a DAG. One task is done for you as a pattern.
Works with Airflow 3 (airflow.sdk) and Airflow 2.x.
"""
from __future__ import annotations

import os
from datetime import timedelta

import pendulum

try:
    from airflow.sdk import dag, task                                  # Airflow 3
except ImportError:  # pragma: no cover
    from airflow.decorators import dag, task                           # Airflow 2
try:
    from airflow.providers.standard.operators.bash import BashOperator  # Airflow 3
except ImportError:  # pragma: no cover
    from airflow.operators.bash import BashOperator                    # Airflow 2

DBT_DIR = os.environ.get("INSURECRAFT_DBT_DIR", "/opt/airflow/dbt/insurecraft")


@dag(
    dag_id="insurecraft_elt",
    schedule="@daily",
    start_date=pendulum.datetime(2026, 11, 1, tz="Europe/London"),
    catchup=False,  # set explicitly: the default differs between Airflow 2 and 3
    default_args={"owner": "insurecraft-data", "retries": 2, "retry_delay": timedelta(minutes=2)},
    tags=["insurecraft", "through-line"],
)
def insurecraft_elt():

    @task
    def extract_load_claims() -> int:
        # Import inside the task so the scheduler can parse this file quickly.
        from insurecraft_etl import elt_tasks
        return elt_tasks.extract_load_claims()

    # TODO 1: tasks for extract_load_payments, extract_load_policyholders and lookup_load_postcodes,
    #         following the pattern above.

    # TODO 2 (Wednesday afternoon onwards): a BashOperator called dbt_build that runs
    #         f"cd {DBT_DIR} && dbt build --profiles-dir ."

    # TODO 3 (Thursday): a reconcile task calling elt_tasks.reconcile()

    claims = extract_load_claims()
    # TODO 4: dependencies. Postcodes can only be looked up after policyholders are loaded.
    #         dbt_build waits for every load; reconcile runs after dbt_build.


insurecraft_elt()
