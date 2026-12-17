"""Claims over time, and where they happened."""
import streamlit as st
from db import run_query

f = st.session_state["filters"]
st.title("Claims over time")
st.caption("2026 covers January to October only (as-of date is 31 Oct 2026).")

over_time = run_query("""
    SELECT
        EXTRACT(YEAR FROM loss_date)::int AS year
        , COUNT(*) AS claims
    FROM w5_g5.claims_summary
    COALESCE(region, 'Unknown') = ANY(:regions)
      AND peril = ANY(:perils)
      AND EXTRACT(YEAR FROM loss_date) BETWEEN :start_year AND :end_year
    GROUP BY 1
    ORDER BY 1
""", f)
st.line_chart(over_time, x="year", y="claims")
st.divider()
st.title("Where claims happened")

points = run_query("""
    SELECT
        latitude
        , longitude
    FROM w5_g5.claims_summary
    WHERE latitude IS NOT NULL
      AND longitude IS NOT NULL
      AND region = ANY(:regions)
      AND peril = ANY(:perils)
      AND EXTRACT(YEAR FROM loss_date) BETWEEN :start_year AND :end_year
""", f)

st.caption(f"{len(points):,} claims with a known location")
if not points.empty:
    st.map(points)
else:
    st.info("No geographical data available for the selected filters.")