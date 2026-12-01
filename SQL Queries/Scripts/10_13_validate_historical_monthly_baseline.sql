-- Validate municipality and month coverage
-- Expected result: 0 rows

SELECT
    municipio_id,
    COUNT(*) AS months_available,
    MIN(historical_years) AS minimum_years,
    MAX(historical_years) AS maximum_years
FROM historical_monthly_rainfall_baseline
GROUP BY municipio_id
HAVING
    COUNT(*) != 12
    OR MIN(historical_years) != 29
    OR MAX(historical_years) != 29
ORDER BY municipio_id;