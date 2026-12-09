-- CTE + LAG (MoM growth) + moving average window
WITH m AS (SELECT strftime('%Y-%m',o.order_date) month, COUNT(DISTINCT o.order_id) orders,
                  COUNT(DISTINCT o.customer_id) buyers, ROUND(SUM(oi.qty*oi.unit_price*(1-oi.discount))) revenue
           FROM orders o JOIN order_items oi USING(order_id) WHERE o.status='Delivered' GROUP BY 1)
SELECT month, orders, buyers, revenue, ROUND(revenue*1.0/orders) aov,
  ROUND(100.0*(revenue-LAG(revenue) OVER(ORDER BY month))/LAG(revenue) OVER(ORDER BY month),1) mom_growth_pct,
  ROUND(AVG(revenue) OVER(ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) rev_3m_avg
FROM m ORDER BY month;
