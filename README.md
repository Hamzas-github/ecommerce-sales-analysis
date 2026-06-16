# 🛒 E-commerce Sales & Customer Analytics

> An end-to-end data analytics portfolio project: raw Excel → cleaned SQLite
> database → SQL analysis → publication-quality Python visualizations → Power BI
> dashboard. Built around the questions a real retail/e-commerce business asks.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-database-003B57?logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-dashboard-F2C811?logo=powerbi&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📋 Overview

A full analytics workflow over **two years of real online-retail transactions**
(~1M sales line items). The project answers the questions a sales or commercial
team actually cares about — *Where is revenue going? Which products and markets
matter? Who are our best customers, and do they come back?* — and is built to be
**reproducible end-to-end**: every artifact is generated from the raw data by the
notebooks or a single headless script.

**Skills demonstrated**

- ✅ Data cleaning & validation at scale (~1M rows, Python / pandas)
- ✅ SQL against a SQLite database (aggregation, joins, window-style summaries)
- ✅ Customer analytics — **RFM segmentation** & **cohort retention**
- ✅ Time-series & seasonality analysis
- ✅ Publication-quality visualization (Matplotlib / Seaborn)
- ✅ Business-intelligence dashboarding (Power BI)
- ✅ Translating data into commercial recommendations

## 📊 Dataset

- **Source:** [Online Retail II — UCI ML Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
- **Period:** 01 Dec 2009 → 09 Dec 2011 (25 months)
- **Scale:** **1,003,214** clean sales lines · **39,516** orders · **5,852**
  identified customers · **4,707** products · **43** countries
- **Granularity:** one row per product per invoice (a line item)

> The raw `.xlsx` (44 MB) and the rebuilt SQLite DB (~200 MB) are **not**
> committed — see [`data/README.md`](data/README.md) to download/regenerate them.
> The cleaned dataset (`online_retail_cleaned.csv.gz`) is committed so the
> analysis is reproducible.

## 🗂️ Project structure

```
ecommerce-sales-analysis/
├── data/
│   ├── online_retail_II.xlsx          # raw (gitignored — download from UCI)
│   ├── online_retail_cleaned.csv.gz   # cleaned sales line items (committed)
│   └── online_retail.db               # SQLite DB (gitignored — rebuilt by pipeline)
├── notebooks/
│   ├── 1_data_exploration.ipynb
│   ├── 2_data_cleaning.ipynb
│   ├── 3_sql_setup.ipynb
│   ├── 4_sql_analysis.ipynb           # 8 documented business questions in SQL
│   └── 5_visualizations.ipynb
├── src/
│   ├── utils.py                       # cleaning, RFM & cohort helpers
│   └── run_pipeline.py                # headless raw → clean → DB → charts
├── visualizations/                    # 8 charts @ 300 DPI
├── dashboard/                         # Power BI .pbix (built per POWER_BI_SETUP.md)
├── ANALYSIS.md                        # key findings & recommendations
├── POWER_BI_SETUP.md                  # step-by-step dashboard guide
├── requirements.txt
└── README.md
```

## 🔑 Key findings

1. **Revenue is highly seasonal.** Sales build through autumn and peak in
   **November** both years (£1.45M in Nov 2011), the run-up to Christmas — a
   clear cue for inventory and marketing planning.
2. **A small core of customers drives the business.** **Champions** are just
   **35%** of customers but generate **£13.1M — 67% of all revenue**. The
   classic retail concentration, quantified.
3. **Customers do come back.** **72%** of identified customers placed more than
   one order, but month-on-month **cohort retention settles around ~20%** — the
   real opportunity is converting one-time buyers into repeat buyers.
4. **The business is UK-first but exports matter.** The UK is **85.5%** of
   revenue; the strongest export markets are **EIRE, the Netherlands, Germany
   and France**.
5. **Revenue is product-concentrated.** Gift and homeware lines —
   *Regency Cakestand 3 Tier* (£331k), *White Hanging Heart T-Light Holder*,
   *Jumbo Bags* — sit at the top, useful for range and stock decisions.

Full write-up with every chart: **[ANALYSIS.md](ANALYSIS.md)**.

## 🖼️ Sample visualizations

| Monthly revenue | Customer segments (RFM) | Cohort retention |
|---|---|---|
| ![](visualizations/01_monthly_revenue.png) | ![](visualizations/04_rfm_segments.png) | ![](visualizations/06_cohort_retention.png) |

## 🚀 Reproduce it

```bash
# 1. Clone
git clone https://github.com/Hamzas-github/ecommerce-sales-analysis.git
cd ecommerce-sales-analysis

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add the raw data (see data/README.md)
curl -L -o data/online_retail_II.zip \
  "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
cd data && unzip online_retail_II.zip && cd ..

# 4a. Run everything headless …
python src/run_pipeline.py

# 4b. … or step through the notebooks
jupyter notebook notebooks/1_data_exploration.ipynb
```

## 🛠️ Tech stack

| Layer | Tools |
|-------|-------|
| Data processing | Python, pandas, NumPy |
| Database | SQLite |
| Visualization | Matplotlib, Seaborn |
| Business intelligence | Power BI |
| Analysis | SQL, RFM, cohort analysis, descriptive statistics |

## 👤 Author

**Muhammad Hamza Farooq** — Data Analyst

Built as a portfolio piece demonstrating customer & sales analytics for an
e-commerce / retail business.

## 📄 License

[MIT](LICENSE) — free to use as reference material.
