# Power BI Dashboard Setup

This is a guide to build a 4 page interactive sales and customer dashboard from the
cleaned dataset. it only uses the free Power BI Desktop.

Data source: `data/online_retail_cleaned.csv.gz` (its gzip so unzip it to
`online_retail_cleaned.csv` first, or just point Power BI at the CSV you export from the
pipeline). one row per line item, columns are: `invoice`, `stock_code`, `description`,
`quantity`, `price`, `revenue`, `invoice_date`, `order_date`, `year_month`, `hour`,
`weekday`, `customer_id`, `country`.

## 1. Load the data

1. Open Power BI Desktop.
2. Home, then Get Data, then Text/CSV, and select `online_retail_cleaned.csv`.
3. Check that `quantity`, `price`, `revenue` are numeric and `invoice_date` is a date/time,
   then click Load.
4. (optional) in Transform Data, mark `invoice_date` as a date and let Power BI auto create
   a date hierarchy for time intelligence.

## 2. Create measures (Modeling, then New measure)

```DAX
Total Revenue   = SUM(transactions[revenue])
Total Orders    = DISTINCTCOUNT(transactions[invoice])
Total Customers = DISTINCTCOUNT(transactions[customer_id])
Avg Order Value = DIVIDE([Total Revenue], [Total Orders])
Units Sold      = SUM(transactions[quantity])
```

## 3. Build the pages

### Page 1, Executive Overview
- Cards (top row): `Total Revenue`, `Total Orders`, `Avg Order Value`, `Total Customers`.
- Line chart: `Total Revenue` by `invoice_date` (month), this shows the seasonal peak.
- Bar: Top 10 products by `Total Revenue` (`description` on axis, Top N filter set to 10).

### Page 2, Geography
- Map (filled): `Total Revenue` by `country`.
- Bar: Top 10 countries without the UK (filter out `United Kingdom`).
- Table: `country`, `Total Revenue`, `Total Orders`, `Total Customers`.

### Page 3, Customers (RFM)
- Load `customer_rfm` from the SQLite db (Get Data, then ODBC, or just export it to CSV from
  the pipeline), or recreate the segments with calculated columns.
- Bar: customer count by `segment`.
- Bar: `monetary` (sum) by `segment`, this is the revenue concentration story.
- Scatter: `frequency` (X) vs `monetary` (Y), legend is `segment`.

### Page 4, Operations
- Matrix / heatmap: `Total Orders` by `weekday` (rows) and `hour` (columns).
- Column: `Total Orders` by `weekday`.
- Card and line: return rate over time (load the `returns` table and compute returned over
  sales by month).

## 4. Global filters (add to every page)
- `year_month` (or the date hierarchy), range slider
- `country`, multi select
- `weekday`, multi select

## 5. Polish and export
- Apply a consistent theme (View, then Themes) so it matches the Python charts (navy and
  teal accents on a light background).
- Add a title text box and a footnote citing the UCI source.
- File, then Save As, then `dashboard/ecommerce_sales_dashboard.pbix`.
- Screenshot each page into `visualizations/` (e.g. `dashboard_page1.png`) so the README can
  show the dashboard.
