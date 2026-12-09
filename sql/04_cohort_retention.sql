-- Cohort retention: first-purchase month vs months since
WITH f AS (SELECT customer_id, MIN(strftime('%Y-%m',order_date)) cohort FROM orders WHERE status='Delivered' GROUP BY 1),
a AS (SELECT DISTINCT customer_id, strftime('%Y-%m',order_date) ym FROM orders WHERE status='Delivered'),
j AS (SELECT f.cohort, a.customer_id,
        (CAST(substr(a.ym,1,4) AS INT)*12+CAST(substr(a.ym,6,2) AS INT))-(CAST(substr(f.cohort,1,4) AS INT)*12+CAST(substr(f.cohort,6,2) AS INT)) m_idx
      FROM f JOIN a USING(customer_id)),
sz AS (SELECT cohort, COUNT(*) n FROM f GROUP BY 1)
SELECT j.cohort, sz.n cohort_size, j.m_idx, COUNT(DISTINCT j.customer_id) active,
       ROUND(100.0*COUNT(DISTINCT j.customer_id)/sz.n,1) retention_pct
FROM j JOIN sz USING(cohort) WHERE m_idx<=6 GROUP BY 1,3 ORDER BY 1,3;
