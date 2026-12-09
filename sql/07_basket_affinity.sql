-- Market-basket: support, confidence, lift via self-join
WITH oc AS (SELECT DISTINCT oi.order_id, pr.category FROM order_items oi JOIN products pr USING(product_id)),
tot AS (SELECT COUNT(DISTINCT order_id) n FROM oc), cnt AS (SELECT category, COUNT(*) c FROM oc GROUP BY 1)
SELECT a.category antecedent, b.category consequent, COUNT(*) together,
  ROUND(100.0*COUNT(*)/(SELECT n FROM tot),2) support_pct, ROUND(1.0*COUNT(*)/ca.c,3) confidence,
  ROUND((1.0*COUNT(*)/ca.c)/(1.0*cb.c/(SELECT n FROM tot)),2) lift
FROM oc a JOIN oc b ON a.order_id=b.order_id AND a.category<>b.category
JOIN cnt ca ON ca.category=a.category JOIN cnt cb ON cb.category=b.category
GROUP BY 1,2 ORDER BY lift DESC;
