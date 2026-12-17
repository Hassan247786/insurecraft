import streamlit as st

from db import run_query

# The three stages where a claim is waiting on us, and what it's waiting for
WAITING_STAGES = ["Notified", "Assessed", "Approved"]
WAITING_FOR = {"Notified": "assessment", "Assessed": "a decision", "Approved": "payment"}

# One row of totals for the four headline tiles
CLAIMS = """
SELECT COUNT(*)                                                            AS claims
     , SUM(total_paid)                                                     AS total_paid
     , AVG(days_open)                                                      AS avg_days_open
     , PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY days_open)              AS median_days_open
     , 100.0 * COUNT(*) FILTER (WHERE status = 'Settled') / COUNT(*)       AS pct_settled
     , 100.0 * COUNT(*) FILTER (WHERE status = 'Declined') / COUNT(*)      AS pct_declined
FROM w5_g5.claims_summary
"""

# Average days per stage from the Databricks output, slowest first
STAGES = """
SELECT stage
     , SUM(avg_days * claims) / SUM(claims) AS avg_days
     , SUM(still_in_stage)                  AS still_waiting
FROM w4_g1.stage_bottlenecks
WHERE stage = ANY(:stages)
GROUP BY stage
ORDER BY avg_days DESC
"""

# Queries
claims = run_query(CLAIMS).iloc[0]
stages = run_query(STAGES, {"stages": WAITING_STAGES})
slowest = stages.iloc[0]

st.title("InsureCraft Claims Dashboard")
st.caption("Key figures across all claims | Data as of 31 October 2026")

# First row, the claims book
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total claims", f"{int(claims['claims']):,}")
col2.metric("Total paid out", f"£{claims['total_paid']:,.2f}")
# Median, not average, because a few very slow claims pull the average up
col3.metric(
    "Median days open",
    f"{claims['median_days_open']:.0f} days",
    help=f"Median days a claim is open. The average is higher ({claims['avg_days_open']:.1f} days) "
         "because a minority of claims take very long, so the median is the fairer 'typical' figure.",
)
col4.metric(
    "Settled",
    f"{claims['pct_settled']:.0f}%",
    help=f"Share of claims that ended in a payout. {claims['pct_declined']:.0f}% were declined.",
)

# Row where claims get stuck
st.subheader("Where claims get stuck")
col5, col6, col7 = st.columns(3)
col5.metric(
    "Slowest stage",
    slowest["stage"],
    help=f"Claims wait longest at '{slowest['stage']}', i.e. waiting for {WAITING_FOR[slowest['stage']]}.",
)
col6.metric("Average wait at slowest stage", f"{slowest['avg_days']:.1f} days")
col7.metric(
    "Claims waiting right now",
    f"{int(stages['still_waiting'].sum()):,}",
    help="Claims currently sitting in Notified, Assessed or Approved at the date cut-off 31 October 2026.",
)

st.caption(
    f"Claims wait longest at **{slowest['stage']}** (waiting for {WAITING_FOR[slowest['stage']]}), "
    f"averaging {slowest['avg_days']:.1f} days."
)
# Give each stage its own column so each bar can have its own colour
order = stages["stage"].tolist()
chart_data = stages[["stage"]].copy()
for name in order:
    chart_data[name] = stages["avg_days"].where(stages["stage"] == name)
st.bar_chart(
    chart_data,
    x="stage",
    y=order,
    color=["#D93025", "#34A853", "#1A73E8"],
    x_label="Stage",
    y_label="Average days waiting",
    sort=False
)
