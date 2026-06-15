"""
dashboard.py — interactive sales pipeline analytics (Streamlit + Plotly).

Reads a deals CSV (the sample file by default, or a Mini-CRM export you upload)
and renders KPI cards, a conversion funnel, value-by-stage, win-rate by segment,
and a stage-weighted revenue forecast.

    pip install -r requirements.txt
    python generate_data.py        # creates the sample CSV (first run only)
    streamlit run dashboard.py
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

import analytics

DEFAULT_CSV = Path(__file__).parent / "data" / "deals_sample.csv"

st.set_page_config(page_title="Sales Pipeline Analytics", layout="wide")


def money(x):
    return f"${x:,.0f}"


# ------------------------------ Data source -------------------------------

st.sidebar.title("Data source")
uploaded = st.sidebar.file_uploader("Upload a deals CSV (e.g. Mini-CRM export)", type="csv")

if uploaded is not None:
    df = analytics.load_deals(uploaded)
    st.sidebar.success("Loaded uploaded file")
elif DEFAULT_CSV.exists():
    df = analytics.load_deals(DEFAULT_CSV)
    st.sidebar.info("Using bundled sample data")
else:
    st.warning("No data found. Run `python generate_data.py` to create the sample CSV.")
    st.stop()

# Optional filters
owners = sorted(df["owner"].dropna().unique().tolist()) if "owner" in df else []
industries = sorted(df["industry"].dropna().unique().tolist()) if "industry" in df else []
pick_owner = st.sidebar.multiselect("Owner", owners, default=owners)
pick_industry = st.sidebar.multiselect("Industry", industries, default=industries)
if owners:
    df = df[df["owner"].isin(pick_owner)]
if industries:
    df = df[df["industry"].isin(pick_industry)]

if len(df) == 0:
    st.warning("No deals match the current filters.")
    st.stop()

s = analytics.summary(df)

# -------------------------------- Header ----------------------------------

st.title("Sales Pipeline Analytics")
st.caption("Win rate, sales-cycle length, conversion funnel, and a stage-weighted forecast.")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Open pipeline", money(s["open_pipeline"]))
c2.metric("Weighted forecast", money(s["weighted_forecast"]))
c3.metric("Win rate", f"{s['win_rate']*100:.0f}%")
c4.metric("Avg won deal", money(s["avg_deal_size"]))
c5.metric("Avg cycle (days)", f"{s['avg_cycle_days']:.0f}")

st.divider()

# ------------------------- Funnel + value by stage ------------------------

left, right = st.columns(2)
fn = analytics.funnel(df)

with left:
    st.subheader("Conversion funnel (deal count)")
    open_fn = fn[fn["stage"].isin(analytics.OPEN_STAGES)]
    fig = px.funnel(open_fn, x="count", y="stage")
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=340)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Pipeline value by stage")
    fig2 = px.bar(fn, x="stage", y="value", text_auto=".2s",
                  color="stage", color_discrete_sequence=px.colors.qualitative.Set2)
    fig2.update_layout(showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
                       height=340, yaxis_title="Value ($)", xaxis_title="")
    st.plotly_chart(fig2, use_container_width=True)

# --------------------------- Segment performance --------------------------

st.subheader("Performance by industry")
perf = analytics.performance_by(df, "industry")
if not perf.empty:
    pcol1, pcol2 = st.columns([3, 2])
    with pcol1:
        figw = px.bar(perf, x="industry", y="win_rate", text_auto=".0%",
                      color="industry", color_discrete_sequence=px.colors.qualitative.Set2)
        figw.update_layout(showlegend=False, yaxis_tickformat=".0%",
                           margin=dict(l=10, r=10, t=10, b=10), height=320,
                           yaxis_title="Win rate", xaxis_title="")
        st.plotly_chart(figw, use_container_width=True)
    with pcol2:
        show = perf.copy()
        show["win_rate"] = (show["win_rate"] * 100).round(0).astype(int).astype(str) + "%"
        show["won_value"] = show["won_value"].map(money)
        show["open_value"] = show["open_value"].map(money)
        st.dataframe(show, hide_index=True, use_container_width=True)

# ------------------------------ Forecast ----------------------------------

st.subheader("Weighted forecast by stage")
open_df = df[df["stage"].isin(analytics.OPEN_STAGES)].copy()
open_df["probability"] = open_df["stage"].map(analytics.STAGE_PROBABILITY)
fc = open_df.groupby("stage").agg(open_value=("value", "sum")).reset_index()
fc["probability"] = fc["stage"].map(analytics.STAGE_PROBABILITY)
fc["weighted"] = fc["open_value"] * fc["probability"]
fc = fc.sort_values("stage")
fc_display = fc.copy()
fc_display["open_value"] = fc_display["open_value"].map(money)
fc_display["probability"] = (fc_display["probability"] * 100).astype(int).astype(str) + "%"
fc_display["weighted"] = fc_display["weighted"].map(money)
st.dataframe(fc_display, hide_index=True, use_container_width=True)
st.caption(f"Total weighted forecast: **{money(s['weighted_forecast'])}** "
           f"from {money(s['open_pipeline'])} of open pipeline.")

with st.expander("View raw deals"):
    st.dataframe(df, hide_index=True, use_container_width=True)
