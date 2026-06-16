"""
Shared helpers for the Online Retail II analysis.

The cleaning logic lives here so the notebooks and the headless pipeline
(`run_pipeline.py`) stay in sync, both import from this module.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

# Stock codes in this dataset that are *not* products, postage, manual
# adjustments, bank charges, samples, fees, etc. We drop these from sales so
# revenue reflects actual merchandise.
NON_PRODUCT_CODES = {
    "POST", "DOT", "D", "M", "S", "C2", "BANK CHARGES", "AMAZONFEE",
    "CRUK", "PADS", "B", "TEST001", "TEST002", "ADJUST", "ADJUST2", "GIFT",
}

RAW_COLUMNS = {
    "Invoice": "invoice",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "Price": "price",
    "Customer ID": "customer_id",
    "Country": "country",
}


def load_raw(xlsx_path: Path) -> pd.DataFrame:
    """Read both yearly sheets of the Online Retail II workbook into one frame."""
    sheets = pd.read_excel(xlsx_path, sheet_name=None)  # dict of all sheets
    df = pd.concat(sheets.values(), ignore_index=True)
    return df.rename(columns=RAW_COLUMNS)


def _is_cancellation(invoice: pd.Series) -> pd.Series:
    """Cancellation invoices start with 'C' (these are returns / refunds)."""
    return invoice.astype(str).str.upper().str.startswith("C")


def clean_sales(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return the cleaned *sales* table (valid merchandise sold).

    Steps: tidy types, drop cancellations/non-products, keep positive
    quantity & price, drop exact duplicates, and derive `revenue` plus a
    few date parts used downstream.
    """
    df = df.copy()
    df["invoice"] = df["invoice"].astype(str).str.strip()
    df["stock_code"] = df["stock_code"].astype(str).str.strip().str.upper()
    df["description"] = df["description"].astype(str).str.strip()
    df["country"] = df["country"].astype(str).str.strip()
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])

    df = df[~_is_cancellation(df["invoice"])]
    df = df[~df["stock_code"].isin(NON_PRODUCT_CODES)]
    # Real product codes are mostly 5-digit (optionally with a letter suffix).
    df = df[df["stock_code"].str.match(r"^\d{5}[A-Z]*$")]

    df = df[(df["quantity"] > 0) & (df["price"] > 0)]
    df = df.drop_duplicates()

    df["revenue"] = (df["quantity"] * df["price"]).round(2)
    df["invoice_date"] = df["invoice_date"].dt.floor("min")
    df["order_date"] = df["invoice_date"].dt.date
    df["year_month"] = df["invoice_date"].dt.to_period("M").astype(str)
    df["hour"] = df["invoice_date"].dt.hour
    df["weekday"] = df["invoice_date"].dt.day_name()

    keep = [
        "invoice", "stock_code", "description", "quantity", "price",
        "revenue", "invoice_date", "order_date", "year_month", "hour",
        "weekday", "customer_id", "country",
    ]
    return df[keep].reset_index(drop=True)


def clean_returns(df: pd.DataFrame) -> pd.DataFrame:
    """Return the cancellation lines (negative quantity), for returns analysis."""
    df = df.copy()
    df["invoice"] = df["invoice"].astype(str).str.strip()
    df["stock_code"] = df["stock_code"].astype(str).str.strip().str.upper()
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])
    df = df[_is_cancellation(df["invoice"])]
    df = df[df["quantity"] < 0]
    df["revenue"] = (df["quantity"] * df["price"]).round(2)  # negative
    df["year_month"] = df["invoice_date"].dt.to_period("M").astype(str)
    return df.reset_index(drop=True)


def build_rfm(sales: pd.DataFrame) -> pd.DataFrame:
    """
    Compute an RFM table (Recency, Frequency, Monetary) per customer and assign
    a simple, business-friendly segment.

    Recency  = days since the customer's last order (smaller is better)
    Frequency= number of distinct orders
    Monetary = total revenue
    """
    s = sales.dropna(subset=["customer_id"]).copy()
    s["customer_id"] = s["customer_id"].astype(int)
    snapshot = s["invoice_date"].max() + pd.Timedelta(days=1)

    rfm = s.groupby("customer_id").agg(
        recency=("invoice_date", lambda x: (snapshot - x.max()).days),
        frequency=("invoice", "nunique"),
        monetary=("revenue", "sum"),
    ).reset_index()
    rfm["monetary"] = rfm["monetary"].round(2)

    # Score 1 to 4 on each axis via quartiles (recency reversed: recent = high).
    rfm["r_score"] = pd.qcut(rfm["recency"], 4, labels=[4, 3, 2, 1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 4,
                             labels=[1, 2, 3, 4]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary"], 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["rfm_score"] = rfm[["r_score", "f_score", "m_score"]].sum(axis=1)

    def segment(row) -> str:
        r, f = row["r_score"], row["f_score"]
        if r >= 3 and f >= 3:
            return "Champions"
        if r >= 3 and f >= 2:
            return "Loyal"
        if r >= 3:
            return "New / Promising"
        if r == 2:
            return "At Risk"
        return "Lost / Hibernating"

    rfm["segment"] = rfm.apply(segment, axis=1)
    return rfm


def build_cohorts(sales: pd.DataFrame) -> pd.DataFrame:
    """
    Monthly cohort retention matrix.

    Rows = the month a customer first ordered (acquisition cohort).
    Cols = months since acquisition (0, 1, 2, ...).
    Values = % of the cohort still active that month.
    """
    s = sales.dropna(subset=["customer_id"]).copy()
    s["customer_id"] = s["customer_id"].astype(int)
    s["order_month"] = s["invoice_date"].dt.to_period("M")
    s["cohort"] = s.groupby("customer_id")["order_month"].transform("min")

    s["period"] = (s["order_month"] - s["cohort"]).apply(lambda x: x.n)
    sizes = s.groupby("cohort")["customer_id"].nunique()
    grid = (s.groupby(["cohort", "period"])["customer_id"].nunique()
              .reset_index())
    pivot = grid.pivot(index="cohort", columns="period", values="customer_id")
    retention = pivot.divide(sizes, axis=0).round(4) * 100
    retention.index = retention.index.astype(str)
    return retention
