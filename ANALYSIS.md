# Analysis, E-commerce Sales & Customer Analytics

This is a walk through the eight business questions the project answers, the evidence
behind each one, and what a commercial team should actually do about it. all the numbers
come from the cleaned dataset (1,003,214 sales rows, Dec 2009 to Dec 2011) and you can
reproduce everything with `python src/run_pipeline.py`.

The headline numbers:

| Metric | Value |
|--------|-------|
| Total revenue | 19.6M |
| Orders | 39,516 |
| Average order value | 497 |
| Identified customers | 5,852 |
| Distinct products | 4,707 |
| Countries shipped to | 43 |

## 1. How is revenue trending, and is it seasonal?

![Monthly revenue](visualizations/01_monthly_revenue.png)

Revenue is strongly seasonal. in both years it climbs through autumn and peaks in
November (1.45M in Nov 2011), which is the wholesale run up to christmas, then drops
sharply in december and january. (the first and last months are partial so the dips at
the start and end are just an artifact of the data window, not a real drop.)

So what: plan inventory, cash flow and marketing around an August to November build up,
not a flat monthly average.

## 2. Which products drive revenue?

![Top products](visualizations/02_top_products.png)

Revenue is concentrated in a handful of gift and homeware lines. the Regency Cakestand 3
Tier (331k), White Hanging Heart T-Light Holder (94,719 units sold), Red Retrospot Jumbo
Bag, and Party Bunting are all near the top.

So what: protect availability of the top products (a stockout here is expensive), and use
them as the anchor for bundles and cross sells.

## 3. Where in the world does revenue come from?

![Revenue by country](visualizations/03_revenue_by_country.png)

The business is UK first. the United Kingdom is 85.5% of revenue (16.8M). among the export
markets, EIRE, the Netherlands, Germany and France lead. (the UK is left off the chart so
the export markets are actually readable.)

So what: the UK funds the business, but a small set of nearby European markets is where
international growth is most realistic.

## 4. Who are our customers? (RFM segmentation)

![RFM segments](visualizations/04_rfm_segments.png)

Each customer gets scored 1 to 4 on Recency, Frequency and Monetary value and then grouped
into segments. the base splits into a big valuable Champions group and fairly large At Risk
and Lost groups that have drifted off.

| Segment | Customers | What it means |
|---------|-----------|---------------|
| Champions | 2,040 | Recent, frequent, high spend |
| At Risk | 1,469 | Were good customers, havent bought recently |
| Lost / Hibernating | 1,453 | Long gone |
| Loyal | 554 | Buy regularly, mid spend |
| New / Promising | 336 | Recent first purchase |

## 5. Where does the revenue actually sit? (value concentration)

![Revenue by segment](visualizations/05_revenue_by_segment.png)

This is the punchline of the segmentation. Champions are about 35% of customers but about
67% of revenue (13.1M). the At Risk group still represents 2.2M of historic value.

So what: two clear plays here. one, keep the Champions happy (loyalty perks, early access,
good service). two, win back the At Risk customers with targeted re engagement before they
become Lost. a blanket discount to everyone would just burn margin on people who would have
bought anyway.

## 6. Do new customers come back? (cohort retention)

![Cohort retention](visualizations/06_cohort_retention.png)

Here i group customers by the month of their first order and then track how many come back
each month after. the first month repeat rate averages around 21%, and retention flattens
out in the high teens for the strongest cohorts. so while 72% of customers eventually order
more than once, the month to month engagement is the weak point.

So what: the biggest growth lever isnt acquisition, its a proper post purchase / second
order programme to lift that early retention curve.

## 7. When do orders happen? (operational timing)

![Orders by time](visualizations/07_orders_by_time.png)

Orders cluster on weekday mornings to mid afternoon (roughly 10:00 to 15:00) and fall off
in evenings and at weekends. that fits a wholesale / B2B buyer base ordering during office
hours.

So what: staff customer service and dispatch for the weekday daytime peaks, and time
campaign sends to land just before the late morning ordering window.

## 8. How much is sold then returned? (returns)

![Return rate](visualizations/08_return_rate.png)

Returns and cancellations run at a low single digit percentage of sales value in most
months, with the odd spike that is worth looking into (a bad batch, a big cancelled
wholesale order, or a data entry correction).

So what: track return rate as a monthly KPI and actually dig into the spike months instead
of reacting to the average.

## Method and data quality notes

- Scope. "sales" leaves out cancellations (invoices starting with C) and non product line
  items (postage, bank charges, manual adjustments, samples). cancellations are analysed
  separately as returns.
- Customers. around 22% of line items have no Customer ID. those rows count toward revenue
  but are left out of the customer level analysis (RFM, cohorts), which is the standard
  approach for this dataset.
- Partial months. december 2009 and december 2011 are partial so dont read them as full
  month totals.
- Business type. the ordering pattern and high average order value point to a mostly
  wholesale retailer, not pure consumer e-commerce, so i try not to over generalise.

Reproduce everything with `python src/run_pipeline.py`, it regenerates the cleaned data,
the SQLite database and all eight charts.
