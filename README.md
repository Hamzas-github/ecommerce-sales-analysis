# E-commerce Sales & Customer Analytics

An end to end data analytics project. it goes from a raw Excel file all the way to
a cleaned SQLite database, then SQL analysis, then proper Python charts, and finally
a Power BI dashboard. i built it around the questions a real retail business would
actually ask.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-database-003B57?logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-dashboard-F2C811?logo=powerbi&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-green)

## Overview

This is a full analytics workflow over two years of real online retail transactions
(around 1 million sales rows). The idea was to answer the stuff a sales or commercial
team actually cares about. like where is the revenue coming from, which products and
markets matter, who are the best customers and do they actually come back.

The whole thing is reproducible. every output is generated from the raw data, either
by the notebooks or by one single script.

What i wanted to show with this project:

- Data cleaning and validation at scale (around 1M rows, Python and pandas)
- SQL on a SQLite database (aggregation, joins, summary tables)
- Customer analytics, RFM segmentation and cohort retention
- Time series and seasonality analysis
- Good looking charts (Matplotlib and Seaborn)
- Business intelligence dashboard in Power BI
- Turning data into actual recommendations a business can use

## Dataset

- Source: [Online Retail II, UCI ML Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
- Period: 01 Dec 2009 to 09 Dec 2011 (25 months)
- Scale: 1,003,214 clean sales rows, 39,516 orders, 5,852 customers, 4,707 products, 43 countries
- Each row is one product on one invoice (a line item)

The raw Excel file (44 MB) and the rebuilt SQLite db (around 200 MB) are not committed,
have a look at [`data/README.md`](data/README.md) for how to download or regenerate them.
The cleaned dataset (`online_retail_cleaned.csv.gz`) is committed so the analysis still
runs.

## Project structure

```
ecommerce-sales-analysis/
├── data/
│   ├── online_retail_II.xlsx          # raw (gitignored, download from UCI)
│   ├── online_retail_cleaned.csv.gz   # cleaned sales rows (committed)
│   └── online_retail.db               # SQLite db (gitignored, rebuilt by pipeline)
├── notebooks/
│   ├── 1_data_exploration.ipynb
│   ├── 2_data_cleaning.ipynb
│   ├── 3_sql_setup.ipynb
│   ├── 4_sql_analysis.ipynb           # 8 business questions answered in SQL
│   └── 5_visualizations.ipynb
├── src/
│   ├── utils.py                       # cleaning, RFM and cohort helpers
│   └── run_pipeline.py                # headless raw to clean to db to charts
├── visualizations/                    # 8 charts at 300 DPI
├── dashboard/                         # Power BI file (built using POWER_BI_SETUP.md)
├── ANALYSIS.md                        # findings and recommendations
├── POWER_BI_SETUP.md                  # step by step dashboard guide
├── requirements.txt
└── README.md
```

## Key findings

1. Revenue is very seasonal. sales build up through autumn and peak in November both
   years (1.45M in Nov 2011), which is the run up to christmas. so this matters a lot
   for inventory and marketing planning.
2. A small group of customers basically runs the business. the Champions segment is only
   35% of customers but they bring in 13.1M which is 67% of all the revenue. classic
   retail concentration but nice to actually see it in numbers.
3. Customers do come back. 72% of identified customers ordered more than once, but month
   to month cohort retention settles around 20%. so the real opportunity is turning one
   time buyers into repeat buyers.
4. The business is UK first but exports still matter. the UK is 85.5% of revenue, and the
   strongest export markets are EIRE, the Netherlands, Germany and France.
5. Revenue is concentrated in a few products. gift and homeware lines like the Regency
   Cakestand 3 Tier (331k), White Hanging Heart T-Light Holder, Jumbo Bags are right at
   the top.

Full writeup with every chart is in [ANALYSIS.md](ANALYSIS.md).

## Sample visualizations

| Monthly revenue | Customer segments (RFM) | Cohort retention |
|---|---|---|
| ![](visualizations/01_monthly_revenue.png) | ![](visualizations/04_rfm_segments.png) | ![](visualizations/06_cohort_retention.png) |

## How to run it

```bash
# 1. clone
git clone https://github.com/Hamzas-github/ecommerce-sales-analysis.git
cd ecommerce-sales-analysis

# 2. install dependencies
pip install -r requirements.txt

# 3. get the raw data (see data/README.md)
curl -L -o data/online_retail_II.zip \
  "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
cd data && unzip online_retail_II.zip && cd ..

# 4a. run everything in one go
python src/run_pipeline.py

# 4b. or go through the notebooks step by step
jupyter notebook notebooks/1_data_exploration.ipynb
```

## Tech stack

| Layer | Tools |
|-------|-------|
| Data processing | Python, pandas, NumPy |
| Database | SQLite |
| Visualization | Matplotlib, Seaborn |
| Business intelligence | Power BI |
| Analysis | SQL, RFM, cohort analysis, descriptive statistics |

## License

[MIT](LICENSE), free to use as reference.
