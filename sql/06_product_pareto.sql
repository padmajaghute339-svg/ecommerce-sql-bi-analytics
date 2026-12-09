-- Pareto / ABC analysis with running total window
WITH p AS (SELECT pr.name, pr.category, SUM(oi.qty*oi.unit_price*(1-oi.discount)) rev FROM order_items oi JOIN orders o USING(order_id)
           JOIN products pr USING(product_id) WHERE o.status='Delivered' GROUP BY pr.product_id),
r AS (SELECT *, SUM(rev) OVER(ORDER BY rev DESC) cum, SUM(rev) OVER() tot, ROW_NUMBER() OVER(ORDER BY rev DESC) rk FROM p)
SELECT rk, name, category, ROUND(rev) revenue, ROUND(100.0*cum/tot,1) cum_pct,
       CASE WHEN cum*1.0/tot<=0.8 THEN 'A' WHEN cum*1.0/tot<=0.95 THEN 'B' ELSE 'C' END abc_class
FROM r ORDER BY rk;
