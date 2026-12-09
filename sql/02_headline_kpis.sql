WITH d AS (SELECT o.customer_id, o.order_id, SUM(oi.qty*oi.unit_price*(1-oi.discount)) rev
           FROM orders o JOIN order_items oi USING(order_id) WHERE o.status='Delivered' GROUP BY 1,2)
SELECT ROUND(SUM(rev)) revenue, COUNT(*) orders, COUNT(DISTINCT customer_id) buyers, ROUND(SUM(rev)/COUNT(*)) aov,
  ROUND(100.0*(SELECT COUNT(*) FROM (SELECT customer_id FROM d GROUP BY 1 HAVING COUNT(*)>1))/COUNT(DISTINCT customer_id),1) repeat_rate
FROM d;
