"""
End-to-end headless pipeline: raw .xlsx -> cleaned data -> SQLite DB -> 8 charts.

Run from the project root:

    python src/run_pipeline.py

It performs the same work as the cleaning, SQL-setup and visualization
notebooks in one shot — handy for re-running the whole project after the raw
data changes, or in CI.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

from utils import (
    load_raw, clean_sales, clean_returns, build_rfm, build_cohorts,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
VIZ = ROOT / "visualizations"
RAW = DATA / "online_retail_II.xlsx"
CLEAN = DATA / "online_retail_cleaned.csv.gz"
RETURNS_CSV = DATA / "returns.csv"
DB = DATA / "online_retail.db"

# Palette (kept consistent with the chart styling below).
NAVY, TEAL, RED, GREEN, PURPLE, AMBER = (
    "#1f3a5f", "#2a9d8f", "#c1432f", "#2e7d4f", "#6a4c93", "#e9a23b")
SEGMENT_ORDER = ["Champions", "Loyal", "New / Promising", "At Risk",
                 "Lost / Hibernating"]
SOURCE = "Source: UCI Online Retail II  ·  github.com/Hamzas-github"


# --------------------------------------------------------------------------- #
# 1. Clean
# --------------------------------------------------------------------------- #
def clean() -> tuple[pd.DataFrame, pd.DataFrame]:
    raw = load_raw(RAW)
    sales = clean_sales(raw)
    returns = clean_returns(raw)
    sales.to_csv(CLEAN, index=False, compression="gzip")
    returns.to_csv(RETURNS_CSV, index=False)
    print(f"[clean] {len(sales):,} sales lines -> {CLEAN.name}")
    print(f"[clean] {len(returns):,} return lines -> {RETURNS_CSV.name}")
    return sales, returns


# --------------------------------------------------------------------------- #
# 2. Database (fact table + analyst-ready summary tables)
# --------------------------------------------------------------------------- #
def build_db(sales: pd.DataFrame, returns: pd.DataFrame) -> None:
    conn = sqlite3.connect(DB)
    sales.to_sql("transactions", conn, if_exists="replace", index=False)
    returns[["invoice", "stock_code", "description", "quantity", "price",
             "revenue", "year_month", "customer_id", "country"]].to_sql(
        "returns", conn, if_exists="replace", index=False)
    build_rfm(sales).to_sql("customer_rfm", conn, if_exists="replace", index=False)

    cur = conn.cursor()
    for col in ("invoice", "stock_code", "customer_id", "country", "year_month"):
        cur.execute(f"CREATE INDEX IF NOT EXISTS idx_tx_{col} "
                    f"ON transactions({col})")

    cur.executescript(
        """
        DROP TABLE IF EXISTS monthly_revenue;
        CREATE TABLE monthly_revenue AS
            SELECT year_month,
                   ROUND(SUM(revenue), 2)      AS revenue,
                   COUNT(DISTINCT invoice)     AS orders,
                   COUNT(DISTINCT customer_id) AS active_customers
            FROM transactions
            GROUP BY year_month
            ORDER BY year_month;

        DROP TABLE IF EXISTS product_summary;
        CREATE TABLE product_summary AS
            SELECT stock_code,
                   MAX(description)        AS description,
                   SUM(quantity)           AS units_sold,
                   ROUND(SUM(revenue), 2)  AS revenue,
                   COUNT(DISTINCT invoice) AS orders
            FROM transactions
            GROUP BY stock_code;

        DROP TABLE IF EXISTS country_summary;
        CREATE TABLE country_summary AS
            SELECT country,
                   ROUND(SUM(revenue), 2)      AS revenue,
                   COUNT(DISTINCT invoice)     AS orders,
                   COUNT(DISTINCT customer_id) AS customers
            FROM transactions
            GROUP BY country;
        """
    )
    conn.commit()
    conn.close()
    print(f"[db] {DB.name} ready "
          "(transactions, returns, customer_rfm, monthly_revenue, "
          "product_summary, country_summary)")


# --------------------------------------------------------------------------- #
# 3. Charts
# --------------------------------------------------------------------------- #
def _setup():
    sns.set_style("whitegrid")
    plt.rcParams.update({
        "savefig.dpi": 300, "axes.titlesize": 15, "axes.titleweight": "bold",
        "axes.edgecolor": "#cccccc", "grid.color": "#e6e6e6",
    })


def _style(ax, title, xlabel="", ylabel=""):
    ax.set_title(title, pad=14, loc="left")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def _gbp(ax, axis="y"):
    def fmt(v, _):
        if abs(v) >= 1_000_000:
            return f"£{v/1e6:.1f}M"
        if abs(v) >= 1_000:
            return f"£{v/1e3:.0f}k"
        return f"£{v:,.0f}"
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(
        mticker.FuncFormatter(fmt))


def _save(fig, name):
    fig.text(0.01, -0.02, SOURCE, fontsize=8, color="#888888")
    fig.tight_layout()
    fig.savefig(VIZ / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[viz] {name}")


def charts(sales: pd.DataFrame, returns: pd.DataFrame) -> None:
    _setup()
    VIZ.mkdir(exist_ok=True)

    # 01 — Monthly revenue trend
    monthly = sales.groupby("year_month")["revenue"].sum()
    fig, ax = plt.subplots(figsize=(13, 6))
    ax.plot(monthly.index, monthly.values, color=NAVY, lw=2.2, marker="o", ms=4)
    ax.fill_between(range(len(monthly)), monthly.values, alpha=0.08, color=NAVY)
    _style(ax, "Monthly Revenue (Dec 2009 – Dec 2011)", "Month", "Revenue")
    _gbp(ax); plt.setp(ax.get_xticklabels(), rotation=60, ha="right", fontsize=8)
    _save(fig, "01_monthly_revenue.png")

    # 02 — Top 15 products by revenue
    prod = (sales.groupby("description")["revenue"].sum()
                 .nlargest(15).sort_values())
    fig, ax = plt.subplots(figsize=(11, 8))
    b = ax.barh(prod.index.str.title(), prod.values, color=TEAL, edgecolor="white")
    ax.bar_label(b, labels=[f"£{v/1e3:,.0f}k" for v in prod.values],
                 padding=4, fontsize=8)
    _style(ax, "Top 15 Products by Revenue", "Total revenue")
    _gbp(ax, "x"); _save(fig, "02_top_products.png")

    # 03 — Revenue by country (excluding the UK, which dwarfs the rest)
    intl = (sales[sales["country"] != "United Kingdom"]
            .groupby("country")["revenue"].sum().nlargest(12).sort_values())
    fig, ax = plt.subplots(figsize=(11, 7))
    b = ax.barh(intl.index, intl.values, color=PURPLE, edgecolor="white")
    ax.bar_label(b, labels=[f"£{v/1e3:,.0f}k" for v in intl.values],
                 padding=4, fontsize=8)
    _style(ax, "Top 12 Export Markets by Revenue (excl. United Kingdom)",
           "Total revenue")
    _gbp(ax, "x"); _save(fig, "03_revenue_by_country.png")

    # 04 — RFM customer segments
    rfm = build_rfm(sales)
    seg = rfm["segment"].value_counts().reindex(SEGMENT_ORDER)
    fig, ax = plt.subplots(figsize=(11, 6))
    b = ax.bar(seg.index, seg.values,
               color=[GREEN, TEAL, AMBER, "#d98c5f", RED], edgecolor="white")
    ax.bar_label(b, padding=3, fontsize=10)
    _style(ax, "Customer Segments (RFM)", "Segment", "Customers")
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    _save(fig, "04_rfm_segments.png")

    # 05 — Revenue contribution by segment
    seg_rev = (rfm.groupby("segment")["monetary"].sum()
                  .reindex(SEGMENT_ORDER))
    fig, ax = plt.subplots(figsize=(11, 6))
    b = ax.bar(seg_rev.index, seg_rev.values,
               color=[GREEN, TEAL, AMBER, "#d98c5f", RED], edgecolor="white")
    ax.bar_label(b, labels=[f"£{v/1e6:,.2f}M" for v in seg_rev.values],
                 padding=3, fontsize=9)
    _style(ax, "Revenue Contribution by Customer Segment", "Segment", "Revenue")
    _gbp(ax); plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    _save(fig, "05_revenue_by_segment.png")

    # 06 — Cohort retention heatmap
    cohorts = build_cohorts(sales)
    cohorts = cohorts.iloc[:, :13]  # first year of each cohort's life
    fig, ax = plt.subplots(figsize=(13, 8))
    sns.heatmap(cohorts, annot=True, fmt=".0f", cmap="YlGnBu",
                cbar_kws={"label": "% retained"}, ax=ax, annot_kws={"size": 7},
                linewidths=0.5, linecolor="white")
    _style(ax, "Monthly Cohort Retention (% of customers ordering again)",
           "Months since first order", "Acquisition cohort")
    _save(fig, "06_cohort_retention.png")

    # 07 — Orders by weekday and hour (operations heatmap)
    pivot = (sales.assign(orders=1)
             .pivot_table(index="weekday", columns="hour",
                          values="invoice", aggfunc="nunique", fill_value=0))
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
             "Saturday", "Sunday"]
    pivot = pivot.reindex([d for d in order if d in pivot.index])
    fig, ax = plt.subplots(figsize=(13, 6))
    sns.heatmap(pivot, cmap="rocket_r", ax=ax,
                cbar_kws={"label": "Orders"}, linewidths=0.3, linecolor="white")
    _style(ax, "When Do Orders Happen? (orders by weekday × hour)",
           "Hour of day", "")
    _save(fig, "07_orders_by_time.png")

    # 08 — Monthly return rate
    sales_m = sales.groupby("year_month")["revenue"].sum()
    ret_m = returns.groupby("year_month")["revenue"].sum().abs()
    rate = (ret_m / sales_m.reindex(ret_m.index)).dropna() * 100
    fig, ax = plt.subplots(figsize=(13, 6))
    b = ax.bar(rate.index, rate.values, color=RED, edgecolor="white")
    ax.axhline(rate.mean(), color=NAVY, ls="--", lw=1.5,
               label=f"Average {rate.mean():.1f}%")
    _style(ax, "Monthly Return Rate (returned £ as % of sales £)",
           "Month", "Return rate")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    plt.setp(ax.get_xticklabels(), rotation=60, ha="right", fontsize=8)
    ax.legend(frameon=False); _save(fig, "08_return_rate.png")


def main() -> None:
    if not RAW.exists():
        raise SystemExit(
            f"Raw data not found at {RAW}. Download Online Retail II from UCI "
            "first (see data/README.md).")
    sales, returns = clean()
    build_db(sales, returns)
    charts(sales, returns)
    print("\nPipeline complete.")


if __name__ == "__main__":
    main()
