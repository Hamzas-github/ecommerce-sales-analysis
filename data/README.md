# Data

This project uses the Online Retail II dataset, which is real transactions from a UK based
online gift retailer between 01 Dec 2009 and 09 Dec 2011.

- Source: [UCI Machine Learning Repository, Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
- Format: a single `.xlsx` workbook with two sheets (`Year 2009-2010`, `Year 2010-2011`),
  around 1.07M rows in total.
- Columns: `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`,
  `Customer ID`, `Country`.

## Get the raw data

```bash
# from the project root
curl -L -o data/online_retail_II.zip \
  "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
cd data && unzip online_retail_II.zip   # gives you online_retail_II.xlsx
```

The raw `.xlsx` is gitignored (44 MB, not redistributed here). the SQLite database
(`online_retail.db`, around 200 MB) is also gitignored because the pipeline regenerates it
completely. just run the pipeline once to rebuild everything:

```bash
python src/run_pipeline.py
```

## What is committed

| File | Description |
|------|-------------|
| `online_retail_cleaned.csv.gz` | Cleaned sales line items (around 1.0M rows, gzip), the analysis ready table. |
| `returns.csv` | The cancellation / return lines, kept separate for returns analysis. |

## Cleaning rules (see `src/utils.py`)

- Drop cancellations (invoices starting with `C`) from sales, they are kept separately for
  returns analysis.
- Drop non product stock codes (postage, bank charges, manual adjustments, samples, fees).
- Keep only positive quantity and price, and drop exact duplicate rows.
- Work out `revenue = quantity x price` and the calendar parts (`year_month`, `hour`,
  `weekday`).
