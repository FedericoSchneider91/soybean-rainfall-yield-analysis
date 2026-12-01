-- Validate municipality-level rainfall coverage
-- Historical baseline: 1981-2009

SELECT
    municipio_id,
    COUNT(*) AS daily_records,
    MIN(fecha) AS first_date,
    MAX(fecha) AS last_date

FROM nasa_daily_rainfall

GROUP BY municipio_id

HAVING COUNT(*) != 10592
    OR MIN(fecha) != '1981-01-01'
    OR MAX(fecha) != '2009-12-31'

ORDER BY municipio_id;