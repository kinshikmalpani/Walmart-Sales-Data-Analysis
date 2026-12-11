import altair as alt
import pandas as pd
import streamlit as st
from sales_data import DATA_PATH, SEGMENTS, WEEKDAYS, prepare_data, filter_data, kpis, temporal_sales

st.set_page_config(page_title="Walmart | Sales Explorer", page_icon="🛒", layout="wide")


@st.cache_data
def load_data(path, modified):
    return prepare_data(pd.read_csv(path))


def chart(spec):
    st.altair_chart(spec.interactive(), width="stretch")


st.title("Walmart Sales Explorer")
st.caption("Explore sales performance, shopping patterns, and customer segments.")
try:
    data, report = load_data(str(DATA_PATH), DATA_PATH.stat().st_mtime_ns)
except (OSError, ValueError, pd.errors.ParserError) as exc:
    st.error(f"Unable to load sales data: {exc}")
    st.stop()
if data.empty:
    st.error("No valid sales records are available.")
    st.stop()

with st.sidebar:
    st.header("Explore your data")
    dates = st.date_input("Date range", value=(data["Date"].min().date(), data["Date"].max().date()),
                         min_value=data["Date"].min().date(), max_value=data["Date"].max().date(),
                         key="date_range")
    selections = {}
    for column in SEGMENTS:
        options = sorted(data[column].unique().tolist())
        selections[column] = st.multiselect(column, options, default=options, key=column)
    st.caption("All filters apply to every KPI, chart, and download. Clear a selection to show no matching rows.")

if len(dates) != 2:
    st.info("Select an end date to complete the date range.")
    st.stop()
start, end = dates
filtered = filter_data(data, start, end, selections)
st.caption(f"{start:%d %b %Y} – {end:%d %b %Y} · {len(filtered):,} of {len(data):,} cleaned records")
if filtered.empty:
    st.info("No sales match these filters. Expand the date range or select more segments.")
    st.stop()

values = kpis(filtered)
for column, (label, value) in zip(st.columns(6), values.items()):
    if label in ("Invoices", "Units sold"):
        display = f"{value:,.0f}"
    elif label == "Average rating":
        display = f"{value:.2f} / 10"
    else:
        display = f"{value:,.2f}"
    column.metric(label, display)
st.caption("Sales include tax (Total). Monetary values use dataset units; no currency is assumed.")

overview, segments, records = st.tabs(["Sales patterns", "Segment trends", "Data & definitions"])
with overview:
    frequency_label = st.radio("Time resolution", ["Daily", "Weekly", "Monthly"], horizontal=True)
    frequency = {"Daily": "D", "Weekly": "W-SUN", "Monthly": "MS"}[frequency_label]
    trend = temporal_sales(filtered, frequency, start, end)
    st.subheader("Sales over time")
    chart(alt.Chart(trend).mark_line(point=True, color="#0071ce").encode(
        x=alt.X("Period:T", title="Period"), y=alt.Y("Sales:Q", title="Sales (dataset units)"),
        tooltip=[alt.Tooltip("Period:T"), alt.Tooltip("Sales:Q", format=",.2f")]))
    st.caption("Weekly bins end on Sunday; monthly bins are labeled by month start. Boundary bins may be partial. Missing days contribute zero recorded sales.")
    left, right = st.columns(2)
    with left:
        st.subheader("Sales by weekday")
        weekday = filtered.groupby("Weekday", as_index=False)["Total"].sum()
        chart(alt.Chart(weekday).mark_bar(color="#0071ce").encode(
            x=alt.X("Weekday:N", sort=WEEKDAYS), y=alt.Y("Total:Q", title="Sales"),
            tooltip=["Weekday", alt.Tooltip("Total:Q", format=",.2f")]))
    with right:
        st.subheader("Shopping hours")
        heat = filtered.groupby(["Weekday", "Hour"], as_index=False)["Total"].sum()
        chart(alt.Chart(heat).mark_rect().encode(
            x=alt.X("Hour:O", title="Hour (24-hour clock)"),
            y=alt.Y("Weekday:N", sort=WEEKDAYS),
            color=alt.Color("Total:Q", scale=alt.Scale(scheme="blues"), title="Sales"),
            tooltip=["Weekday", "Hour", alt.Tooltip("Total:Q", format=",.2f")]))
    st.caption("Weekday and hourly charts show totals, not averages per day; absent combinations have no recorded sales.")

with segments:
    dimension = st.selectbox("Compare segments by", SEGMENTS, index=2)
    metric = st.selectbox("Segment metric", ["Sales", "Units sold", "Reported gross income", "Average rating"])
    field, operation = {"Sales": ("Total", "sum"), "Units sold": ("Quantity", "sum"),
                        "Reported gross income": ("gross income", "sum"),
                        "Average rating": ("Rating", "mean")}[metric]
    summary = filtered.groupby(dimension)[field].agg(operation).reset_index(name=metric)
    chart(alt.Chart(summary).mark_bar(color="#0071ce").encode(
        x=alt.X(f"{metric}:Q"), y=alt.Y(f"{dimension}:N", sort="-x"),
        tooltip=[dimension, alt.Tooltip(f"{metric}:Q", format=",.2f")]))
    st.subheader("Monthly segment trends")
    monthly = filtered.assign(Month=filtered["Date"].dt.to_period("M").dt.to_timestamp())
    monthly = monthly.groupby(["Month", dimension])[field].agg(operation).reset_index(name=metric)
    chart(alt.Chart(monthly).mark_line(point=True).encode(
        x="Month:T", y=alt.Y(f"{metric}:Q"), color=alt.Color(f"{dimension}:N"),
        tooltip=["Month:T", dimension, alt.Tooltip(f"{metric}:Q", format=",.2f")]))
    st.caption("Monthly points use the selected dates only. Missing segment/month combinations are not imputed.")
    st.dataframe(summary.sort_values(metric, ascending=False), hide_index=True, width="stretch")

with records:
    st.subheader("Filtered transactions")
    st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"),
                       file_name="walmart_filtered_sales.csv", mime="text/csv")
    st.dataframe(filtered, hide_index=True, width="stretch")
    st.subheader("Data quality")
    st.json(report)
    st.markdown("""
- **Sales:** sum of the source Total column, including tax.
- **Invoices:** distinct Invoice ID values in the filtered records; not unique customers.
- **Average invoice:** sales divided by distinct invoices.
- **Units sold:** sum of Quantity.
- **Reported gross income:** sum of the source gross income column, not independently verified profit.
- **Average rating:** arithmetic mean across retained records.
- Exact duplicate records are removed before aggregation. Non-identical records sharing an invoice ID are retained.
- Invalid dates/times, missing required values, non-finite numeric values, negative sales, nonpositive/noninteger quantities, and ratings outside 0–10 are excluded.
- Dates are parsed explicitly as day-month-year. Data is historical and does not represent live Walmart reporting.
""")
