"""End-to-end SQL + BI project: synthetic Indian e-commerce -> SQLite -> advanced SQL -> dashboard -> recommendations.
Run: python run_pipeline.py   (needs pandas, numpy)"""
import sqlite3, json, os
from datetime import timedelta
import numpy as np, pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
for d in ("sql", "data", "results"):
    os.makedirs(f"{BASE}/{d}", exist_ok=True)
R = np.random.default_rng(7)
START, END, N = pd.Timestamp("2024-01-01"), pd.Timestamp("2025-12-31"), 6000

# ---------------------------------------------------------------- 1. DATA GENERATION
cities = ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Pune", "Chennai", "Kolkata", "Nanded", "Nagpur", "Jaipur"]
cp = np.array([.17, .16, .15, .10, .09, .08, .07, .03, .07, .08]); cp /= cp.sum()
channels = ["Organic", "Paid Search", "Social", "Referral", "Email"]
chp = [.30, .25, .22, .12, .11]
extra_orders = {"Organic": 1.6, "Paid Search": 1.0, "Social": 0.8, "Referral": 2.0, "Email": 1.4}
cac = {"Organic": 150, "Paid Search": 600, "Social": 500, "Referral": 250, "Email": 200}
cats = {"Electronics": (1500, 40000), "Fashion": (400, 4000), "Home & Kitchen": (300, 6000),
        "Beauty": (150, 1500), "Grocery": (50, 800), "Books": (150, 900), "Accessories": (199, 2500)}
cat_w = [.12, .25, .18, .13, .12, .08, .12]

span = (pd.Timestamp("2025-11-30") - START).days
cust = pd.DataFrame({
    "customer_id": range(1, N + 1),
    "signup_date": [(START + timedelta(days=int(span * R.beta(1.4, 1)))).date().isoformat() for _ in range(N)],
    "channel": R.choice(channels, N, p=chp), "city": R.choice(cities, N, p=cp)})

prods = []
for i in range(1, 281):
    c = R.choice(list(cats), p=cat_w); lo, hi = cats[c]
    prods.append((i, f"{c[:4].upper()}-{i:03d}", c, round(float(np.exp(R.uniform(np.log(lo), np.log(hi)))), 0)))
prod = pd.DataFrame(prods, columns=["product_id", "name", "category", "price"])
pw = 1 / (R.permutation(280) + 1) ** 0.9; pw /= pw.sum()          # Zipf popularity -> Pareto effect
acc_ids = prod[prod.category == "Accessories"].product_id.values

orders, items, iid = [], [], 0
oid = 0
pay, pp = ["UPI", "Credit/Debit Card", "COD", "Wallet"], [.55, .20, .18, .07]
for r in cust.itertuples():
    d = pd.Timestamp(r.signup_date) + timedelta(days=int(R.integers(0, 8)))
    for _ in range(1 + R.poisson(extra_orders[r.channel])):
        if d > END: break
        oid += 1; pm = R.choice(pay, p=pp); u = R.random()
        cn, rt = (.03, .05) if pm != "COD" else (.12, .11)
        st = "Cancelled" if u < cn else "Returned" if u < cn + rt else "Delivered"
        orders.append((oid, r.customer_id, d.date().isoformat(), pm, st))
        ids = list(R.choice(prod.product_id.values, min(1 + R.poisson(.7), 5), replace=False, p=pw))
        if prod.set_index("product_id").loc[ids, "category"].eq("Electronics").any() and R.random() < .45:
            ids.append(int(R.choice(acc_ids)))
        sale = d.month in (10, 11)
        for p in set(ids):
            iid += 1
            disc = float(R.choice([.1, .2, .25, .3] if sale else [0, .05, .1, .15]))
            items.append((iid, oid, int(p), int(R.integers(1, 3)), float(prod.price[p - 1]), disc))
        d += timedelta(days=int(R.exponential(40)) + 3)

# ---------------------------------------------------------------- 2. SCHEMA + LOAD
DDL = """
DROP TABLE IF EXISTS order_items; DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS channel_cac;
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, signup_date TEXT NOT NULL, channel TEXT, city TEXT);
CREATE TABLE products  (product_id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL);
CREATE TABLE orders    (order_id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(customer_id),
                        order_date TEXT NOT NULL, payment_method TEXT, status TEXT CHECK(status IN ('Delivered','Cancelled','Returned')));
CREATE TABLE order_items (item_id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders(order_id),
                        product_id INTEGER REFERENCES products(product_id), qty INTEGER, unit_price REAL, discount REAL);
CREATE TABLE channel_cac (channel TEXT PRIMARY KEY, cac REAL);
CREATE INDEX ix_o_cust ON orders(customer_id); CREATE INDEX ix_o_date ON orders(order_date);
CREATE INDEX ix_i_order ON order_items(order_id); CREATE INDEX ix_i_prod ON order_items(product_id);
"""
open(f"{BASE}/sql/01_schema.sql", "w").write(DDL)
dbp = f"{BASE}/ecommerce.db"
if os.path.exists(dbp): os.remove(dbp)
con = sqlite3.connect(dbp); con.executescript(DDL)
cust.to_sql("customers", con, if_exists="append", index=False)
prod.to_sql("products", con, if_exists="append", index=False)
pd.DataFrame(orders, columns=["order_id", "customer_id", "order_date", "payment_method", "status"]).to_sql("orders", con, if_exists="append", index=False)
pd.DataFrame(items, columns=["item_id", "order_id", "product_id", "qty", "unit_price", "discount"]).to_sql("order_items", con, if_exists="append", index=False)
pd.DataFrame(list(cac.items()), columns=["channel", "cac"]).to_sql("channel_cac", con, if_exists="append", index=False)
for t in ["customers", "products", "orders", "order_items", "channel_cac"]:
    pd.read_sql(f"SELECT * FROM {t}", con).to_csv(f"{BASE}/data/{t}.csv", index=False)   # Power BI import files

# ---------------------------------------------------------------- 3. ADVANCED SQL
REV = "oi.qty*oi.unit_price*(1-oi.discount)"
Q = {
"02_headline_kpis": f"""
WITH d AS (SELECT o.customer_id, o.order_id, SUM({REV}) rev
           FROM orders o JOIN order_items oi USING(order_id) WHERE o.status='Delivered' GROUP BY 1,2)
SELECT ROUND(SUM(rev)) revenue, COUNT(*) orders, COUNT(DISTINCT customer_id) buyers, ROUND(SUM(rev)/COUNT(*)) aov,
  ROUND(100.0*(SELECT COUNT(*) FROM (SELECT customer_id FROM d GROUP BY 1 HAVING COUNT(*)>1))/COUNT(DISTINCT customer_id),1) repeat_rate
FROM d;""",
"03_monthly_growth": f"""
-- CTE + LAG (MoM growth) + moving average window
WITH m AS (SELECT strftime('%Y-%m',o.order_date) month, COUNT(DISTINCT o.order_id) orders,
                  COUNT(DISTINCT o.customer_id) buyers, ROUND(SUM({REV})) revenue
           FROM orders o JOIN order_items oi USING(order_id) WHERE o.status='Delivered' GROUP BY 1)
SELECT month, orders, buyers, revenue, ROUND(revenue*1.0/orders) aov,
  ROUND(100.0*(revenue-LAG(revenue) OVER(ORDER BY month))/LAG(revenue) OVER(ORDER BY month),1) mom_growth_pct,
  ROUND(AVG(revenue) OVER(ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) rev_3m_avg
FROM m ORDER BY month;""",
"04_cohort_retention": """
-- Cohort retention: first-purchase month vs months since
WITH f AS (SELECT customer_id, MIN(strftime('%Y-%m',order_date)) cohort FROM orders WHERE status='Delivered' GROUP BY 1),
a AS (SELECT DISTINCT customer_id, strftime('%Y-%m',order_date) ym FROM orders WHERE status='Delivered'),
j AS (SELECT f.cohort, a.customer_id,
        (CAST(substr(a.ym,1,4) AS INT)*12+CAST(substr(a.ym,6,2) AS INT))-(CAST(substr(f.cohort,1,4) AS INT)*12+CAST(substr(f.cohort,6,2) AS INT)) m_idx
      FROM f JOIN a USING(customer_id)),
sz AS (SELECT cohort, COUNT(*) n FROM f GROUP BY 1)
SELECT j.cohort, sz.n cohort_size, j.m_idx, COUNT(DISTINCT j.customer_id) active,
       ROUND(100.0*COUNT(DISTINCT j.customer_id)/sz.n,1) retention_pct
FROM j JOIN sz USING(cohort) WHERE m_idx<=6 GROUP BY 1,3 ORDER BY 1,3;""",
"05_rfm_segments": f"""
-- RFM scoring with NTILE window functions + CASE segmentation
WITH c AS (SELECT o.customer_id, julianday('2025-12-31')-julianday(MAX(o.order_date)) recency,
                  COUNT(DISTINCT o.order_id) frequency, SUM({REV}) monetary
           FROM orders o JOIN order_items oi USING(order_id) WHERE o.status='Delivered' GROUP BY 1),
s AS (SELECT *, NTILE(5) OVER(ORDER BY recency DESC) r, NTILE(5) OVER(ORDER BY frequency) f, NTILE(5) OVER(ORDER BY monetary) m FROM c)
SELECT segment, COUNT(*) customers, ROUND(SUM(monetary)) revenue, ROUND(AVG(monetary)) avg_value, ROUND(AVG(recency)) avg_recency_days
FROM (SELECT *, CASE WHEN r>=4 AND f>=4 THEN 'Champions' WHEN r>=3 AND f>=3 THEN 'Loyal'
                     WHEN r>=4 AND f<=2 THEN 'New / Promising' WHEN r<=2 AND f>=3 THEN 'At Risk'
                     WHEN r<=2 AND f<=2 THEN 'Hibernating' ELSE 'Needs Attention' END segment FROM s)
GROUP BY 1 ORDER BY revenue DESC;""",
"06_product_pareto": f"""
-- Pareto / ABC analysis with running total window
WITH p AS (SELECT pr.name, pr.category, SUM({REV}) rev FROM order_items oi JOIN orders o USING(order_id)
           JOIN products pr USING(product_id) WHERE o.status='Delivered' GROUP BY pr.product_id),
r AS (SELECT *, SUM(rev) OVER(ORDER BY rev DESC) cum, SUM(rev) OVER() tot, ROW_NUMBER() OVER(ORDER BY rev DESC) rk FROM p)
SELECT rk, name, category, ROUND(rev) revenue, ROUND(100.0*cum/tot,1) cum_pct,
       CASE WHEN cum*1.0/tot<=0.8 THEN 'A' WHEN cum*1.0/tot<=0.95 THEN 'B' ELSE 'C' END abc_class
FROM r ORDER BY rk;""",
"07_basket_affinity": """
-- Market-basket: support, confidence, lift via self-join
WITH oc AS (SELECT DISTINCT oi.order_id, pr.category FROM order_items oi JOIN products pr USING(product_id)),
tot AS (SELECT COUNT(DISTINCT order_id) n FROM oc), cnt AS (SELECT category, COUNT(*) c FROM oc GROUP BY 1)
SELECT a.category antecedent, b.category consequent, COUNT(*) together,
  ROUND(100.0*COUNT(*)/(SELECT n FROM tot),2) support_pct, ROUND(1.0*COUNT(*)/ca.c,3) confidence,
  ROUND((1.0*COUNT(*)/ca.c)/(1.0*cb.c/(SELECT n FROM tot)),2) lift
FROM oc a JOIN oc b ON a.order_id=b.order_id AND a.category<>b.category
JOIN cnt ca ON ca.category=a.category JOIN cnt cb ON cb.category=b.category
GROUP BY 1,2 ORDER BY lift DESC;""",
"08_channel_ltv_cac": f"""
-- Unit economics: LTV (20% contribution margin) vs CAC by acquisition channel
WITH cr AS (SELECT c.customer_id, c.channel, COUNT(DISTINCT o.order_id) orders, COALESCE(SUM({REV}),0) rev
            FROM customers c LEFT JOIN orders o ON o.customer_id=c.customer_id AND o.status='Delivered'
            LEFT JOIN order_items oi ON oi.order_id=o.order_id GROUP BY 1,2)
SELECT cr.channel, COUNT(*) customers, ROUND(AVG(rev)*0.20) ltv, ch.cac, ROUND(AVG(rev)*0.20/ch.cac,1) ltv_cac,
       ROUND(100.0*AVG(orders>1),1) repeat_rate_pct
FROM cr JOIN channel_cac ch USING(channel) GROUP BY 1 ORDER BY ltv_cac DESC;""",
"09_payment_risk": """
SELECT payment_method, COUNT(*) orders, ROUND(100.0*AVG(status='Cancelled'),1) cancel_pct,
       ROUND(100.0*AVG(status='Returned'),1) return_pct FROM orders GROUP BY 1 ORDER BY cancel_pct DESC;""",
"10_city_revenue": f"""
SELECT c.city, COUNT(DISTINCT o.customer_id) buyers, ROUND(SUM({REV})) revenue,
       ROUND(100.0*SUM({REV})/SUM(SUM({REV})) OVER(),1) share_pct
FROM orders o JOIN order_items oi USING(order_id) JOIN customers c USING(customer_id)
WHERE o.status='Delivered' GROUP BY 1 ORDER BY revenue DESC;""",
}
res = {}
for name, sql in Q.items():
    open(f"{BASE}/sql/{name}.sql", "w").write(sql.strip() + "\n")
    res[name] = pd.read_sql(sql, con); res[name].to_csv(f"{BASE}/results/{name}.csv", index=False)

# ---------------------------------------------------------------- 4. DASHBOARD
js = lambda df: df.astype(object).where(df.notna(), None).to_dict("records")
DATA = json.dumps({"kpi": js(res["02_headline_kpis"])[0], "monthly": js(res["03_monthly_growth"]),
    "cohort": js(res["04_cohort_retention"]), "rfm": js(res["05_rfm_segments"]), "pareto": js(res["06_product_pareto"]),
    "basket": js(res["07_basket_affinity"].head(8)), "channel": js(res["08_channel_ltv_cac"]),
    "pay": js(res["09_payment_risk"]), "city": js(res["10_city_revenue"])})
HTML = open(f"{BASE}/dashboard_template.html", encoding="utf-8").read()
open(f"{BASE}/dashboard.html", "w", encoding="utf-8").write(HTML.replace("__DATA__", DATA))

# ---------------------------------------------------------------- 5. RECOMMENDATIONS (numbers computed from SQL output)
k = res["02_headline_kpis"].iloc[0]; ch = res["08_channel_ltv_cac"]; py = res["09_payment_risk"].set_index("payment_method")
rf = res["05_rfm_segments"].set_index("segment"); pa = res["06_product_pareto"]; bk = res["07_basket_affinity"].iloc[0]
co = res["04_cohort_retention"]; co = co[co.cohort < "2025-12"]
m1 = 100 * co[co.m_idx == 1].active.sum() / co[co.m_idx == 1].cohort_size.sum()
pc = ch[ch.channel != "Organic"]; tot = rf.revenue.sum(); a_n = (pa.abc_class == "A").sum()
top_seg = rf.revenue.idxmax()
rec = f"""# Executive Summary and Recommendations

**Headline:** Rs {k.revenue/1e7:.2f} Cr net revenue, {int(k.orders):,} delivered orders, AOV Rs {int(k.aov):,}, repeat rate {k.repeat_rate}%.

1. **Fix retention first.** Only {m1:.1f}% of a cohort buys again in month 1. Launch a day-20 to day-30 win-back flow (email/WhatsApp) with a small incentive.
2. **Shift paid budget to {pc.iloc[0].channel}.** LTV:CAC is {pc.iloc[0].ltv_cac}x there vs {ch.iloc[-1].ltv_cac}x for {ch.iloc[-1].channel}; cap spend on the weakest channel until LTV:CAC > 3. (Organic is the most efficient, so invest in SEO/content.)
3. **Protect high-value customers.** '{top_seg}' drives {100*rf.revenue.max()/tot:.0f}% of revenue; {int(rf.loc['At Risk','customers']) if 'At Risk' in rf.index else 0} 'At Risk' customers (formerly frequent buyers) need a reactivation campaign.
4. **Concentrate inventory on class-A products.** {a_n} of {len(pa)} products ({100*a_n/len(pa):.0f}%) generate 80% of revenue; review the long tail (class C) for delisting.
5. **Cross-sell.** Strongest affinity: {bk.antecedent} -> {bk.consequent} (confidence {bk.confidence}, lift {bk.lift}). Bundle at checkout.
6. **Reduce COD losses.** COD cancel+return = {py.loc['COD','cancel_pct']+py.loc['COD','return_pct']:.1f}% vs {py.loc['UPI','cancel_pct']+py.loc['UPI','return_pct']:.1f}% for UPI. Nudge UPI with a small prepaid discount and add COD verification for new buyers.

*Caveat: data is synthetic; LTV uses an assumed 20% contribution margin; CAC values are assumptions.*
"""
open(f"{BASE}/recommendations.md", "w").write(rec)
print(rec); print({n: len(d) for n, d in res.items()})
