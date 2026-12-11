"""Data validation and aggregations shared by the dashboard and tests."""
from pathlib import Path
import numpy as np
import pandas as pd

DATA_PATH = Path(__file__).parent / "WalmartSalesData.csv"
SEGMENTS = ["Branch", "City", "Product line", "Customer type", "Gender", "Payment"]
NUMERIC = ["Total", "Quantity", "gross income", "Rating"]
REQUIRED = ["Invoice ID", "Date", "Time", *SEGMENTS, *NUMERIC]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def prepare_data(raw):
    missing = sorted(set(REQUIRED) - set(raw.columns))
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    data = raw.copy()
    for col in ["Invoice ID", *SEGMENTS]:
        data[col] = data[col].astype("string").str.strip()
        data[col] = data[col].replace("", pd.NA)
    for col in NUMERIC:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    data["Date"] = pd.to_datetime(data["Date"], format="%d-%m-%Y", errors="coerce")
    time = pd.to_datetime(data["Time"], format="%H:%M:%S", errors="coerce")
    data["Hour"] = time.dt.hour
    valid = data[REQUIRED].notna().all(axis=1) & time.notna()
    valid &= np.isfinite(data[NUMERIC]).all(axis=1)
    valid &= (data["Total"] >= 0) & (data["Quantity"] > 0)
    valid &= data["Quantity"].mod(1).eq(0) & data["Rating"].between(0, 10)
    invalid = int((~valid).sum())
    data = data.loc[valid].copy()
    duplicates = int(data.duplicated(subset=raw.columns).sum())
    data = data.drop_duplicates(subset=raw.columns).copy()
    data["Hour"] = data["Hour"].astype(int)
    data["Weekday"] = data["Date"].dt.day_name()
    report = {"source_rows": len(raw), "invalid_rows": invalid,
              "duplicate_rows": duplicates, "retained_rows": len(data)}
    return data, report


def filter_data(data, start, end, selections):
    mask = data["Date"].between(pd.Timestamp(start), pd.Timestamp(end))
    for column, values in selections.items():
        mask &= data[column].isin(values)
    return data.loc[mask].copy()


def kpis(data):
    invoices = data["Invoice ID"].nunique()
    return {"Sales": data["Total"].sum(), "Invoices": invoices,
            "Units sold": data["Quantity"].sum(),
            "Average invoice": data["Total"].sum() / invoices if invoices else 0,
            "Reported gross income": data["gross income"].sum(),
            "Average rating": data["Rating"].mean() if len(data) else 0}


def temporal_sales(data, frequency, start, end):
    # Calendar bins include zero-sales days inside the selected range.
    daily = data.groupby("Date")["Total"].sum().reindex(
        pd.date_range(start, end, freq="D"), fill_value=0)
    return daily.resample(frequency).sum().rename_axis("Period").reset_index(name="Sales")
