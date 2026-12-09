SELECT payment_method, COUNT(*) orders, ROUND(100.0*AVG(status='Cancelled'),1) cancel_pct,
       ROUND(100.0*AVG(status='Returned'),1) return_pct FROM orders GROUP BY 1 ORDER BY cancel_pct DESC;
