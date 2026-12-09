# E-commerce SQL + BI Analytics Project (Advanced)

**Goal:** Turn 2 years of order data (6,000 customers, ~12K delivered orders, 280 products, 10 Indian cities) into decisions on growth, retention, acquisition spend and risk.

## Run it
```
pip install pandas numpy
python run_pipeline.py
```
Outputs: `ecommerce.db` (SQLite), `sql/` (all queries), `results/` (query outputs), `data/` (CSVs for Power BI), `dashboard.html`, `recommendations.md`.

## Steps done
1. **Problem framing:** Where is growth coming from, who comes back, which channels pay back, where do we lose money?
2. **Data:** Synthetic but realistic data (Zipf product popularity, Oct-Nov festive discounts, channel-dependent repeat behaviour, higher COD cancellations, accessory attach to electronics). Swap in Olist/Kaggle data by changing the loader only; the SQL stays the same.
3. **Schema design:** 5 tables, PK/FK, CHECK constraint, indexes (`sql/01_schema.sql`).
4. **Advanced SQL** (`sql/`):
   - 02 headline KPIs (nested subquery, CTE)
   - 03 MoM growth and moving average (`LAG`, `AVG() OVER ROWS`)
   - 04 cohort retention (CTEs, date arithmetic, cohort matrix)
   - 05 RFM segmentation (`NTILE`, `CASE`)
   - 06 Pareto/ABC (running total window)
   - 07 market-basket support/confidence/lift (self-join)
   - 08 LTV:CAC by channel (unit economics)
   - 09 payment-method risk, 10 city revenue share (`SUM() OVER()`)
5. **Dashboard:** `dashboard.html` (KPI cards, trend, cohort heatmap, RFM, Pareto, channel economics, risk, city, affinity).
6. **Recommendations:** `recommendations.md`, numbers generated directly from query results.

## Power BI version (for your resume link)
1. Get Data > Text/CSV: import all files in `data/`.
2. Model: customers 1-* orders 1-* order_items *-1 products; add a Date table.
3. DAX:
```
Net Revenue = SUMX(FILTER(order_items, RELATED(orders[status])="Delivered"), order_items[qty]*order_items[unit_price]*(1-order_items[discount]))
Orders = CALCULATE(DISTINCTCOUNT(orders[order_id]), orders[status]="Delivered")
AOV = DIVIDE([Net Revenue],[Orders])
MoM % = DIVIDE([Net Revenue]-CALCULATE([Net Revenue],DATEADD('Date'[Date],-1,MONTH)),CALCULATE([Net Revenue],DATEADD('Date'[Date],-1,MONTH)))
```
4. Rebuild the visuals from `dashboard.html`, add slicers (city, channel, category), publish to Power BI Service.

## Resume bullets
- Designed a 5-table relational schema and wrote 9 analytical SQL queries (CTEs, window functions, cohort retention, RFM, basket analysis) on 12K+ orders.
- Built an interactive dashboard of revenue, retention, LTV:CAC and risk KPIs; identified a 22% COD cancel/return rate vs 8% for UPI and a 29% month-1 retention gap.
- Delivered a stakeholder memo with 6 prioritized, quantified recommendations.
