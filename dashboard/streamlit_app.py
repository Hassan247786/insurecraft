"""InsureCraft claims dashboard — Week 5 ELT."""

import streamlit as st
from db import run_query


st.set_page_config(
    page_title="InsureCraft — Claims Dashboard",
    page_icon="📊",
    layout="wide"
)


# Dashboard navigation
page = st.navigation([
    st.Page(
        "app_pages/headline_numbers.py",
        title="Headline Numbers",
        icon="📊",
        default=True
    ),
    st.Page(
        "app_pages/claims_stuck.py",
        title="Where Claims Get Stuck",
        icon="🚦"
    ),
    st.Page(
        "app_pages/claims_over_time_and_map.py",
        title="Claims Over Time",
        icon="⏱️"
    ),
])


# Retrieve filter options from the dbt-built mart
TABLE_NAME = "w5_g5.claims_summary"

options = run_query(f"""
    SELECT DISTINCT
        EXTRACT(YEAR FROM loss_date)::int AS year,
        COALESCE(region, 'Unknown') AS region,
        peril
    FROM {TABLE_NAME}
    WHERE loss_date IS NOT NULL
""")


# Extract available filter values
first_year = int(options["year"].min())
last_year = int(options["year"].max())

regions = sorted(options["region"].unique().tolist())
perils = sorted(options["peril"].dropna().unique().tolist())


# Shared sidebar filters
with st.sidebar:
    st.header("Filters")

    picked_regions = st.multiselect(
        "Region",
        regions,
        placeholder="All regions"
    )

    picked_perils = st.multiselect(
        "Peril",
        perils,
        placeholder="All perils"
    )

    year_range = st.slider(
        "Year",
        first_year,
        last_year,
        (first_year, last_year)
    )


# Store filters for use across dashboard pages
st.session_state["filters"] = {
    "regions": picked_regions or regions,
    "perils": picked_perils or perils,
    "start_year": year_range[0],
    "end_year": year_range[1],
    "years": list(range(year_range[0], year_range[1] + 1))
}


page.run()