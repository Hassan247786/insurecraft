"""Compare time spent at each claim stage using the Week 4 Databricks results."""

import streamlit as st

from db import run_query


st.title("Where claims get stuck")
st.caption(
    "Stage-level analysis using Week 4 Databricks data. "
    "Charts respond to selected filters. "
    "Written findings refer to the complete dataset."
)
st.divider()

params = st.session_state["filters"]

# Use the same sidebar filters for all four queries.
FILTERED_STAGES = """
    WITH filtered AS (
        SELECT
            COALESCE(region, 'Unknown') AS region,
            peril,
            year,
            stage,
            claims,
            avg_days,
            median_days,
            p90_days
        FROM w4_g1.stage_bottlenecks
        WHERE year = ANY(:years)
          AND COALESCE(region, 'Unknown') = ANY(:regions)
          AND peril = ANY(:perils)
    )
"""


# 1. By region
# Weight each average by the number of claims in that group.
by_region = run_query(
    FILTERED_STAGES + """
        SELECT
            region,
            stage,
            SUM(avg_days * claims) / NULLIF(SUM(claims), 0) AS avg_days
        FROM filtered
        WHERE avg_days IS NOT NULL
        GROUP BY region, stage
        ORDER BY region, stage
    """,
    params=params,
)

if by_region.empty:
    st.info("No claims found for the selected filters.")
    st.stop()

st.subheader("Average days waiting, by region")

left, right = st.columns(2)

with left:
    st.bar_chart(
        by_region, x="region", y="avg_days", color="stage", horizontal=True
    )
    st.write(
        "In the North West, claims at the `Notified` stage waited **17.9 days** "
        "on average for assessment. The average across other regions was 9.6 days, "
        "with individual regions ranging from 8.9 to 9.9 days."
    )
    st.write(
        "In Yorkshire and The Humber, claims at the `Approved` stage waited "
        "**8.6 days** for payment, compared with 7.0 days elsewhere. "
        "The yearly breakdown below shows the spike in 2025."
    )

with right:
    st.bar_chart(
        by_region, x="stage", y="avg_days", color="region",
        stack=False, horizontal=True, x_label="",
        y_label="Average days in stage", height=500,
    )

st.write(
    "Regional differences were largest at the `Notified` and `Reopened` stages. "
    "Waits at the `Approved`, `Assessed`, `Declined` and `Paid` stages "
    "were more similar across regions."
)
st.divider()


# 2. By peril
by_peril = run_query(
    FILTERED_STAGES + """
        SELECT
            peril,
            stage,
            SUM(avg_days * claims) / NULLIF(SUM(claims), 0) AS avg_days
        FROM filtered
        WHERE avg_days IS NOT NULL
        GROUP BY peril, stage
        ORDER BY peril, stage
    """,
    params=params,
)

st.subheader("Average days waiting, by peril")

left, right = st.columns(2)

with left:
    st.bar_chart(by_peril, x="peril", y="avg_days", color="stage")
    st.write(
        "Subsidence claims waited **45.9 days** on average for assessment, "
        "over six times the 7.1 days for other perils combined. "
        "Flood claims averaged 17.8 days and fire claims 10.2 days. "
        "Theft and accidental damage had the shortest waits at 4.3 and 4.4 days."
    )

with right:
    st.bar_chart(
        by_peril, x="stage", y="avg_days", color="peril",
        stack=False, horizontal=True, x_label="",
        y_label="Average days in stage", height=600,
    )
    st.write(
        "The biggest differences between perils appeared at the `Notified` stage. "
        "Waits varied by at most 0.3 days at `Approved`, `Assessed` and `Paid`, "
        "and by 0.4 days at `Declined`. At `Reopened`, waits ranged from 9.2 to 10.6 days."
    )

st.divider()


# 3. By year
by_year = run_query(
    FILTERED_STAGES + """
        SELECT
            year::text AS year,
            stage,
            SUM(avg_days * claims) / NULLIF(SUM(claims), 0) AS avg_days
        FROM filtered
        WHERE avg_days IS NOT NULL
        GROUP BY year, stage
        ORDER BY year, stage
    """,
    params=params,
)

st.subheader("Average days waiting, by year")

left, right = st.columns(2)

with left:
    st.bar_chart(by_year, x="year", y="avg_days", color="stage")
    st.write(
        "The stage averages added up to 36 to 38 days each year from 2019 to 2026. "
        "Individual claims follow different paths, so adding these averages "
        "cannot tell us how long a typical claim took."
    )

with right:
    st.bar_chart(
        by_year, x="stage", y="avg_days", color="year",
        stack=False, horizontal=True, x_label="",
        y_label="Average days in stage", height=600,
    )
    st.write(
        "In 2025, the average wait at `Approved` rose to **7.9 days**. "
        "In Yorkshire and The Humber it reached **20.3 days**, compared with "
        "6.3 to 7.0 days there in other years. Other regions averaged about 7.0 days."
    )
    st.write(
        "In 2026, the average wait at `Notified` was 9.0 days. "
        "Claims still awaiting assessment at the 31 October cut-off "
        "were excluded from that average."
    )

st.divider()


# 4. Compare typical waits with the longest waits in groups of at least 50 claims.
slowest = run_query(
    FILTERED_STAGES + """
        SELECT
            peril,
            region,
            year,
            stage,
            median_days,
            p90_days
        FROM filtered
        WHERE claims >= 50
          AND median_days IS NOT NULL
          AND p90_days IS NOT NULL
        ORDER BY p90_days DESC, year, region, peril, stage
        LIMIT 10
    """,
    params=params,
)

st.subheader("Longest waits by claim group")
st.caption(
    "Up to 10 groups with at least 50 claims, ranked by the 90th percentile. "
    "The median is the typical wait. Around 1 in 10 claims wait longer than the 90th percentile."
)

if slowest.empty:
    st.info(
        "No groups have at least 50 claims and both wait measures for these filters. "
        "Try a wider selection."
    )
    st.stop()

REGION = {
    "East Midlands": "EM",
    "East of England": "EE",
    "London": "LDN",
    "North East": "NE",
    "North West": "NW",
    "Northern Ireland": "NI",
    "Scotland": "SCO",
    "South East": "SE",
    "South West": "SW",
    "Wales": "WAL",
    "West Midlands": "WM",
    "Yorkshire and The Humber": "YH",
    "Unknown": "UNK",
}

# Include the stage so separate waits for the same year, peril and region stay distinct.
slowest["group"] = (
    slowest["year"].astype(str) + " "
    + slowest["peril"].str[:4] + " "
    + slowest["region"].map(REGION).fillna(slowest["region"]) + " "
    + slowest["stage"]
)

st.bar_chart(
    slowest,
    x="group",
    y=["median_days", "p90_days"],
    stack=False,
    horizontal=True,
    sort=False,
    x_label="",
    y_label="Days",
    height=400,
)

st.caption(
    "**Regions** " + ", ".join(
        f"{REGION.get(r, r)} = {r}" for r in slowest["region"].unique()
    )
    + "  \n**Perils** " + ", ".join(
        f"{p[:4]} = {p}" for p in slowest["peril"].unique()
    )
)

st.write(
    "Across the full dataset, nine of the ten longest waits involved subsidence "
    "claims awaiting assessment. In the East of England, half were assessed "
    "within about 36 days, while 1 in 10 waited around 80 to 100 days."
)