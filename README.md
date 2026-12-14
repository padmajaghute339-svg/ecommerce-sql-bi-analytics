# E-Commerce SQL & BI Analytics Platform

![Python](https://img.shields.io/badge/Python-3.10%2B-1B365D?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQL-SQLite3-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-DAX_Ready-F2C811?style=flat-square&logo=powerbi&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-0F766E?style=flat-square)

An end-to-end relational SQL, unit-economics, and business intelligence analytics pipeline analyzing **2 years of e-commerce operations** across **6,000 customers**, **11,773 delivered orders**, **280 products**, and **10 Indian cities**—turning order telemetry into quantified growth, retention, acquisition, and payment-risk decisions.

---

## Pipeline Architecture

```mermaid
flowchart LR
    A["CSV Datasets\n(customers, orders, order_items, products, channel_cac)"] --> B["Relational SQLite Schema\n(sql/01_schema.sql)"]
    B --> C["9 Analytical SQL Modules\n(CTEs, Window Functions, Self-Joins)"]
    C --> D["Result Exports\n(results/*.csv)"]
    D --> E["Interactive HTML Dashboard\n(dashboard.html via dashboard_template.html)"]
    D --> F["Executive Recommendations\n(recommendations.md)"]
```

---

## Headline KPIs & Quantified Insights

| Metric | Value | Source |
| :--- | ---: | :--- |
| **Net Revenue** | **₹3.25 Cr** (`32,540,346`) | [`results/02_headline_kpis.csv`](results/02_headline_kpis.csv) |
| **Delivered Orders** | **11,773** | [`results/02_headline_kpis.csv`](results/02_headline_kpis.csv) |
| **Unique Buyers** | **5,752** | [`results/02_headline_kpis.csv`](results/02_headline_kpis.csv) |
| **Average Order Value (AOV)** | **₹2,764** | [`results/02_headline_kpis.csv`](results/02_headline_kpis.csv) |
| **Repeat Purchase Rate** | **62.5%** | [`results/02_headline_kpis.csv`](results/02_headline_kpis.csv) |

### Key Strategic Findings ([`recommendations.md`](recommendations.md))
1. **Cohort Retention Gap:** Only **29.2%** of a cohort purchases again in Month 1—highlighting a high-ROI opportunity for a Day 20–30 win-back campaign.
2. **Channel Unit Economics:** Email achieves **5.8× LTV:CAC** compared to **1.5×** for Paid Search; shifting marginal paid budget toward Email and Organic improves acquisition payback.
3. **RFM High-Value Protection:** *Champions* drive **31%** of total revenue, while **1,304 *At Risk* customers** represent immediate reactivation upside.
4. **Pareto / ABC Concentration:** **79 of 280 products (28%)** generate **80% of revenue** (Class A).
5. **Market-Basket Cross-Sell:** Strongest affinity pairs **Accessories → Electronics** (**confidence 0.159**, **lift 2.16**).
6. **Payment Risk:** Cash-on-Delivery (COD) shows a **22.0%** cancel/return rate versus **7.9%** for UPI.

*(Note: Dataset is synthetic; LTV uses a 20% contribution-margin assumption and channel CAC values are modeled benchmarks.)*

---

## SQL Analytical Modules

| Query File | Analytical Technique | Output |
| :--- | :--- | :--- |
| [`sql/01_schema.sql`](sql/01_schema.sql) | 5-table relational DDL (`PK`/`FK`, `CHECK` constraints, indexes) | `ecommerce.db` |
| [`sql/02_headline_kpis.sql`](sql/02_headline_kpis.sql) | Nested subquery & CTEs for revenue, AOV, repeat rate | [`02_headline_kpis.csv`](results/02_headline_kpis.csv) |
| [`sql/03_monthly_growth.sql`](sql/03_monthly_growth.sql) | `LAG` & moving average (`AVG() OVER ROWS`) MoM growth | [`03_monthly_growth.csv`](results/03_monthly_growth.csv) |
| [`sql/04_cohort_retention.sql`](sql/04_cohort_retention.sql) | CTEs & date arithmetic cohort retention matrix | [`04_cohort_retention.csv`](results/04_cohort_retention.csv) |
| [`sql/05_rfm_segments.sql`](sql/05_rfm_segments.sql) | `NTILE` scoring & `CASE` RFM segmentation | [`05_rfm_segments.csv`](results/05_rfm_segments.csv) |
| [`sql/06_product_pareto.sql`](sql/06_product_pareto.sql) | Running-total window function for ABC/Pareto classification | [`06_product_pareto.csv`](results/06_product_pareto.csv) |
| [`sql/07_basket_affinity.sql`](sql/07_basket_affinity.sql) | Self-join market-basket support, confidence & lift | [`07_basket_affinity.csv`](results/07_basket_affinity.csv) |
| [`sql/08_channel_ltv_cac.sql`](sql/08_channel_ltv_cac.sql) | Unit economics (`LTV:CAC`) across acquisition channels | [`08_channel_ltv_cac.csv`](results/08_channel_ltv_cac.csv) |
| [`sql/09_payment_risk.sql`](sql/09_payment_risk.sql) | Cancellation & return rate breakdown by payment method | [`09_payment_risk.csv`](results/09_payment_risk.csv) |
| [`sql/10_city_revenue.sql`](sql/10_city_revenue.sql) | `SUM() OVER()` city-level revenue share | [`10_city_revenue.csv`](results/10_city_revenue.csv) |

---

## Power BI & DAX Integration

To build a live Power BI report on top of `data/`:
1. Import `customers.csv`, `orders.csv`, `order_items.csv`, `products.csv`, and `channel_cac.csv` via **Get Data → Text/CSV**.
2. Relate `customers (1-*) orders (1-*) order_items (*-1) products` alongside a calendar Date table.
3. Core DAX measures:

```dax
Net Revenue = SUMX(FILTER(order_items, RELATED(orders[status])="Delivered"), order_items[qty]*order_items[unit_price]*(1-order_items[discount]))
Orders = CALCULATE(DISTINCTCOUNT(orders[order_id]), orders[status]="Delivered")
AOV = DIVIDE([Net Revenue],[Orders])
MoM % = DIVIDE([Net Revenue]-CALCULATE([Net Revenue],DATEADD('Date'[Date],-1,MONTH)),CALCULATE([Net Revenue],DATEADD('Date'[Date],-1,MONTH)))
```

---

## Repository Structure

```text
ecommerce-sql-bi-analytics/
├── data/                       # Raw CSV tables (customers, orders, order_items, products, channel_cac)
├── sql/                        # Schema DDL + 9 analytical SQL queries
├── results/                    # Exported CSV query results
├── dashboard_template.html     # Chart.js dashboard template
├── ecommerce.db                # Generated SQLite database
├── recommendations.md          # Data-backed executive memo
├── run_pipeline.py             # End-to-end data generation, SQL execution & dashboard builder
└── LICENSE
```

---

## Getting Started

```bash
git clone https://github.com/padmajaghute339-svg/ecommerce-sql-bi-analytics.git
cd ecommerce-sql-bi-analytics

pip install pandas numpy
python run_pipeline.py
```

Running `run_pipeline.py` rebuilds `ecommerce.db`, executes all SQL modules into `results/`, updates `recommendations.md`, and generates `dashboard.html` (open it in any browser to explore the interactive dashboard).

---

## License

This project is licensed under the [MIT License](LICENSE).
