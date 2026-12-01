-- 27_validate_historical_monthly_baseline.sql
-- Validate historical rainfall baseline coverage

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT municipio_id) AS municipalities,
    MIN(historical_years) AS minimum_historical_years,
    MAX(historical_years) AS maximum_historical_years,

    SUM(
        CASE
            WHEN month NOT BETWEEN 1 AND 12
            THEN 1 ELSE 0
        END
    ) AS invalid_months,

    SUM(
        CASE
            WHEN expected_monthly_rainfall_mm IS NULL
              OR expected_monthly_rainfall_mm < 0
            THEN 1 ELSE 0
        END
    ) AS invalid_rainfall_values

FROM historical_monthly_rainfall_baseline;