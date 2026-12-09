-- Unit economics: LTV (20% contribution margin) vs CAC by acquisition channel
WITH cr AS (SELECT c.customer_id, c.channel, COUNT(DISTINCT o.order_id) orders, COALESCE(SUM(oi.qty*oi.unit_price*(1-oi.discount)),0) rev
            FROM customers c LEFT JOIN orders o ON o.customer_id=c.customer_id AND o.status='Delivered'
            LEFT JOIN order_items oi ON oi.order_id=o.order_id GROUP BY 1,2)
SELECT cr.channel, COUNT(*) customers, ROUND(AVG(rev)*0.20) ltv, ch.cac, ROUND(AVG(rev)*0.20/ch.cac,1) ltv_cac,
       ROUND(100.0*AVG(orders>1),1) repeat_rate_pct
FROM cr JOIN channel_cac ch USING(channel) GROUP BY 1 ORDER BY ltv_cac DESC;
