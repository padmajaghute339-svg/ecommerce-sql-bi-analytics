-- RFM scoring with NTILE window functions + CASE segmentation
WITH c AS (SELECT o.customer_id, julianday('2025-12-31')-julianday(MAX(o.order_date)) recency,
                  COUNT(DISTINCT o.order_id) frequency, SUM(oi.qty*oi.unit_price*(1-oi.discount)) monetary
           FROM orders o JOIN order_items oi USING(order_id) WHERE o.status='Delivered' GROUP BY 1),
s AS (SELECT *, NTILE(5) OVER(ORDER BY recency DESC) r, NTILE(5) OVER(ORDER BY frequency) f, NTILE(5) OVER(ORDER BY monetary) m FROM c)
SELECT segment, COUNT(*) customers, ROUND(SUM(monetary)) revenue, ROUND(AVG(monetary)) avg_value, ROUND(AVG(recency)) avg_recency_days
FROM (SELECT *, CASE WHEN r>=4 AND f>=4 THEN 'Champions' WHEN r>=3 AND f>=3 THEN 'Loyal'
                     WHEN r>=4 AND f<=2 THEN 'New / Promising' WHEN r<=2 AND f>=3 THEN 'At Risk'
                     WHEN r<=2 AND f<=2 THEN 'Hibernating' ELSE 'Needs Attention' END segment FROM s)
GROUP BY 1 ORDER BY revenue DESC;
