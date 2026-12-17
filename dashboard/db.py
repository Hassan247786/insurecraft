"""Database helpers shared across all dashboard pages."""

from pathlib import Path

import pandas as pd
import streamlit as st

from dotenv import dotenv_values
from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from psycopg.sql import Identifier


# Load database configuration from the project root
ROOT = Path(__file__).resolve().parent.parent
config = dotenv_values(ROOT / ".env", interpolate=False)


@st.cache_resource
def get_engine():
    """Create a reusable PostgreSQL connection engine."""

    url = URL.create(
        drivername="postgresql+psycopg",
        username=config["INSURECRAFT_DB_USER"],
        password=config["INSURECRAFT_DB_PASSWORD"],
        host=config["INSURECRAFT_DB_HOST"],
        port=int(config["INSURECRAFT_DB_PORT"]),
        database=config["INSURECRAFT_DB_NAME"]
    )

    return create_engine(
        url,
        pool_pre_ping=True,
        connect_args={
            "connect_timeout": 10,
            "options": "-c default_transaction_read_only=on"
        }
    )


def run_query(sql, params=None):
    """Execute a read-only SQL query and return a DataFrame."""

    try:
        with get_engine().begin() as conn:

            # Apply the shared database role
            role = Identifier(
                config["INSURECRAFT_DB_ROLE"]
            ).as_string()

            conn.exec_driver_sql(f"SET LOCAL ROLE {role}")

            return pd.read_sql(
                text(sql),
                conn,
                params=params
            )

    except SQLAlchemyError as error:
        st.error(f"Database query failed: {type(error).__name__}")
        st.stop()