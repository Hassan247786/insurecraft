"""The Python callables behind each Airflow task. Plain functions, so they can be tested and run
without Airflow (see run_local.py). Extract and load only: dbt does the transforming.

Configuration comes from environment variables (the Airflow sandbox sets these):
    INSURECRAFT_DB_HOST, INSURECRAFT_DB_PORT, INSURECRAFT_DB_USER, INSURECRAFT_DB_PASSWORD, INSURECRAFT_DB_NAME
    TARGET_SCHEMA            your group's schema for this slot, e.g. w5_g1
    POLICYHOLDERS_CSV        path to policyholders.csv inside the sandbox
    POSTCODES_OFFLINE_FILE   optional snapshot if postcodes.io is unavailable
    RECONCILE_SCHEMA         optional: a schema holding the week 3 Python claims_summary to compare against
"""
from __future__ import annotations

import os

import pandas as pd
from sqlalchemy import create_engine, text

from insurecraft_etl.extract import (extract_claim_payments, extract_claims, extract_policyholders,
                                     lookup_postcodes)
from insurecraft_etl.load import load_table
from insurecraft_etl.transform import normalise_postcode


def _engine():
    e = os.environ
    url = (f"postgresql+psycopg://{e['INSURECRAFT_DB_USER']}:{e['INSURECRAFT_DB_PASSWORD']}"
           f"@{e['INSURECRAFT_DB_HOST']}:{e.get('INSURECRAFT_DB_PORT', '5432')}/{e['INSURECRAFT_DB_NAME']}")
    return create_engine(url)


def _schema() -> str:
    return os.environ["TARGET_SCHEMA"]


def extract_load_claims() -> int:
    """claims_ops.claims -> raw_claims, untouched."""
    engine = _engine()
    return load_table(extract_claims(engine), "raw_claims", engine, schema=_schema())


def extract_load_payments() -> int:
    """claims_ops.claim_payments -> raw_claim_payments, untouched."""
    engine = _engine()
    return load_table(extract_claim_payments(engine), "raw_claim_payments", engine, schema=_schema())


def extract_load_policyholders() -> int:
    """policyholders.csv -> raw_policyholders, all text, with _source_row so dbt can keep the first duplicate."""
    df = extract_policyholders(os.environ["POLICYHOLDERS_CSV"])
    df.insert(0, "_source_row", range(len(df)))
    return load_table(df, "raw_policyholders", _engine(), schema=_schema())


def lookup_load_postcodes() -> int:
    """Look up every valid policyholder postcode on postcodes.io -> raw_postcodes.

    The API only accepts real postcodes, so this is the one place the EL step normalises anything.
    """
    engine = _engine()
    with engine.connect() as conn:
        raw = conn.execute(text(f"SELECT DISTINCT postcode FROM {_schema()}.raw_policyholders")).scalars().all()
    valid = sorted({p for p in (normalise_postcode(x) for x in raw) if p})
    lookup = lookup_postcodes(valid, offline_file=os.environ.get("POSTCODES_OFFLINE_FILE") or None)
    return load_table(lookup, "raw_postcodes", engine, schema=_schema())


RECONCILE_SQL = """
WITH dbt AS (SELECT claim_id, policy_ref, peril, status, days_to_report, days_open,
                    round(total_paid::numeric, 2) AS total_paid, payment_count FROM {new}.claims_summary),
     py  AS (SELECT claim_id, policy_ref, peril, status, days_to_report, days_open,
                    round(total_paid::numeric, 2) AS total_paid, payment_count FROM {old}.claims_summary)
SELECT
    (SELECT count(*) FROM dbt) AS dbt_rows,
    (SELECT count(*) FROM py)  AS python_rows,
    (SELECT sum(total_paid) FROM dbt) AS dbt_total_paid,
    (SELECT sum(total_paid) FROM py)  AS python_total_paid,
    (SELECT count(*) FROM (SELECT * FROM dbt EXCEPT SELECT * FROM py) a) AS only_in_dbt,
    (SELECT count(*) FROM (SELECT * FROM py EXCEPT SELECT * FROM dbt) b) AS only_in_python
"""


def reconcile() -> dict:
    """Same data, same rules, different architecture: the dbt output must match week 3's Python output."""
    old = os.environ.get("RECONCILE_SCHEMA")
    if not old:
        print("RECONCILE_SCHEMA not set: skipping reconciliation")
        return {}
    with _engine().connect() as conn:
        row = conn.execute(text(RECONCILE_SQL.format(new=_schema(), old=old))).mappings().one()
    result = {k: (float(v) if v is not None and k.endswith("paid") else v) for k, v in row.items()}
    print(result)
    if result["only_in_dbt"] or result["only_in_python"] or result["dbt_rows"] != result["python_rows"]:
        raise ValueError(f"dbt and Python outputs differ: {result}")
    return result
