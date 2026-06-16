# Analysis — E-commerce Sales & Customer Analytics

A walk through the eight business questions this project answers, the evidence
behind each, and what a commercial team should do about it. All figures come
from the cleaned dataset (**1,003,214** sales lines, Dec 2009 – Dec 2011) and
are reproducible via `python src/run_pipeline.py`.

**Headline numbers**

| Metric | Value |
|--------|-------|
| Total revenue | **£19.6M** |
| Orders | 39,516 |
| Average order value | **£497** |
| Identified customers | 5,852 |
| Distinct products | 4,707 |
| Countries shipped to | 43 |

---

## 1. How is revenue trending, and is it seasonal?

![Monthly revenue](visualizations/01_monthly_revenue.png)

Revenue is **strongly seasonal**. In both years it climbs through the autumn and
peaks in **November** (£1.45M in Nov 2011) — the wholesale run-up to Christmas —
then drops sharply in December and January. (The first and last months are
partial, so the start/end dips are an artifact of the data window.)

**So what:** plan inventory, cash flow and marketing spend around an
August–November build, not a flat monthly average.

## 2. Which products drive revenue?

![Top products](visualizations/02_top_products.png)

Revenue is concentrated in a handful of gift and homeware lines —
*Regency Cakestand 3 Tier* (**£331k**), *White Hanging Heart T-Light Holder*
(**94,719 units sold**), *Red Retrospot Jumbo Bag*, and *Party Bunting*.

**So what:** protect availability of the top SKUs (a stockout here is expensive),
and use them as the anchor for bundles and cross-sells.

## 3. Where in the world does revenue come from?

![Revenue by country](visualizations/03_revenue_by_country.png)

The business is **UK-first**: the United Kingdom is **85.5%** of revenue
(£16.8M). Among export markets, **EIRE, the Netherlands, Germany and France**
lead. (The UK is excluded from the chart so the export markets are legible.)

**So what:** the UK funds the business, but a small set of nearby European
markets is where international growth is most realistic.

## 4. Who are our customers? (RFM segmentation)

![RFM segments](visualizations/04_rfm_segments.png)

Each customer is scored 1–4 on **Recency**, **Frequency** and **Monetary** value
and grouped into segments. The base splits into a large, valuable **Champions**
group and sizeable **At Risk** / **Lost** groups that have drifted away.

| Segment | Customers | What it means |
|---------|-----------|---------------|
| Champions | 2,040 | Recent, frequent, high spend |
| At Risk | 1,469 | Were good customers; haven't bought recently |
| Lost / Hibernating | 1,453 | Long gone |
| Loyal | 554 | Buy regularly, mid spend |
| New / Promising | 336 | Recent first purchase |

## 5. Where does the revenue actually sit? (value concentration)

![Revenue by segment](visualizations/05_revenue_by_segment.png)

The punchline of the segmentation: **Champions are ~35% of customers but ~67% of
revenue (£13.1M)**. The "At Risk" group still represents **£2.2M** of historic
value.

**So what:** two clear plays — (1) **retain Champions** (loyalty perks, early
access, great service); (2) **win back At Risk** customers with targeted
re-engagement before they become Lost. A blanket discount to everyone would burn
margin on people who'd buy anyway.

## 6. Do new customers come back? (cohort retention)

![Cohort retention](visualizations/06_cohort_retention.png)

Grouping customers by the month of their **first** order and tracking how many
return each subsequent month: first-month repeat rate averages **~21%**, and
retention flattens out in the high-teens for the strongest cohorts. So while
**72%** of customers eventually order more than once, month-to-month engagement
is the weak point.

**So what:** the biggest growth lever isn't acquisition — it's a **post-purchase
/ second-order programme** to lift that early retention curve.

## 7. When do orders happen? (operational timing)

![Orders by time](visualizations/07_orders_by_time.png)

Orders cluster on **weekday mornings to mid-afternoon (roughly 10:00–15:00)** and
fall away in evenings and at weekends — consistent with a **wholesale / B2B**
buyer base ordering during office hours.

**So what:** staff customer service and dispatch for weekday daytime peaks; time
campaign sends to land just before the late-morning ordering window.

## 8. How much is sold then returned? (returns)

![Return rate](visualizations/08_return_rate.png)

Returns/cancellations run at a low single-digit percentage of sales value in most
months, with occasional spikes worth investigating (a bad batch, a large
cancelled wholesale order, or a data-entry correction).

**So what:** track return rate as a monthly KPI; dig into spike months rather
than reacting to the average.

---

## Method & data-quality notes

- **Scope.** "Sales" excludes cancellations (invoices starting with `C`) and
  non-product line items (postage, bank charges, manual adjustments, samples).
  Cancellations are analysed separately as returns.
- **Customers.** ~22% of line items have no `Customer ID`; those rows count
  toward revenue but are excluded from customer-level analysis (RFM, cohorts),
  which is standard for this dataset.
- **Partial months.** December 2009 and December 2011 are partial and should not
  be read as full-month totals.
- **Business type.** The ordering pattern and high average order value indicate a
  predominantly **wholesale** retailer, not pure consumer e-commerce — worth
  keeping in mind when generalising.

*Reproduce everything: `python src/run_pipeline.py` (regenerates the cleaned
data, the SQLite database and all eight charts).*
