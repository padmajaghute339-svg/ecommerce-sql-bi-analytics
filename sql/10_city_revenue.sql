SELECT c.city, COUNT(DISTINCT o.customer_id) buyers, ROUND(SUM(oi.qty*oi.unit_price*(1-oi.discount))) revenue,
       ROUND(100.0*SUM(oi.qty*oi.unit_price*(1-oi.discount))/SUM(SUM(oi.qty*oi.unit_price*(1-oi.discount))) OVER(),1) share_pct
FROM orders o JOIN order_items oi USING(order_id) JOIN customers c USING(customer_id)
WHERE o.status='Delivered' GROUP BY 1 ORDER BY revenue DESC;
