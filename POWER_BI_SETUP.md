# Power BI Dashboard Setup

This guide builds a 4-page interactive sales & customer dashboard from the
cleaned dataset. It uses only the **free** Power BI Desktop.

> **Data source:** `data/online_retail_cleaned.csv.gz` (gzip — unzip to
> `online_retail_cleaned.csv` first, or point Power BI at the CSV you export
> from the pipeline). One row per line item, with columns: `invoice`,
> `stock_code`, `description`, `quantity`, `price`, `revenue`, `invoice_date`,
> `order_date`, `year_month`, `hour`, `weekday`, `customer_id`, `country`.

---

## 1. Load the data

1. Open **Power BI Desktop**.
2. **Home → Get Data → Text/CSV** → select `online_retail_cleaned.csv`.
3. Confirm `quantity`, `price`, `revenue` are numeric and `invoice_date` is a
   date/time, then click **Load**.
4. *(Optional)* In **Transform Data**, mark `invoice_date` as a date and let
   Power BI auto-create a date hierarchy for time intelligence.

## 2. Create measures (Modeling → New measure)

```DAX
Total Revenue   = SUM(transactions[revenue])
Total Orders    = DISTINCTCOUNT(transactions[invoice])
Total Customers = DISTINCTCOUNT(transactions[customer_id])
Avg Order Value = DIVIDE([Total Revenue], [Total Orders])
Units Sold      = SUM(transactions[quantity])
```

## 3. Build the pages

### Page 1 — Executive Overview
- **Cards** (top row): `Total Revenue`, `Total Orders`, `Avg Order Value`, `Total Customers`.
- **Line chart:** `Total Revenue` by `invoice_date` (month) — shows the seasonal peak.
- **Bar:** Top 10 products by `Total Revenue` (`description` on axis, Top-N filter = 10).

### Page 2 — Geography
- **Map (filled):** `Total Revenue` by `country`.
- **Bar:** Top 10 countries excluding the UK (filter out `United Kingdom`).
- **Table:** `country`, `Total Revenue`, `Total Orders`, `Total Customers`.

### Page 3 — Customers (RFM)
- Load `customer_rfm` from the SQLite DB (**Get Data → ODBC / or export it to CSV
  from the pipeline**), or recreate segments with calculated columns.
- **Bar:** customer count by `segment`.
- **Bar:** `monetary` (sum) by `segment` — the revenue-concentration story.
- **Scatter:** `frequency` (X) vs `monetary` (Y), legend = `segment`.

### Page 4 — Operations
- **Matrix/heatmap:** `Total Orders` by `weekday` (rows) × `hour` (columns).
- **Column:** `Total Orders` by `weekday`.
- **Card + line:** return rate over time (load the `returns` table and compute
  returned ÷ sales by month).

## 4. Global filters (add to all pages)
- `year_month` (or the date hierarchy) — range slider
- `country` (multi-select)
- `weekday` (multi-select)

## 5. Polish & export
- Apply a consistent theme (**View → Themes**) so it matches the Python charts
  (navy / teal accents on a light background).
- Add a title text box and a footnote citing the UCI source.
- **File → Save As** → `dashboard/ecommerce_sales_dashboard.pbix`.
- Screenshot each page into `visualizations/` (e.g. `dashboard_page1.png`) so the
  README can preview the dashboard.
