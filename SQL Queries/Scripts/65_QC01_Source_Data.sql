-- QC01 - Source Data Quality
-- Soybean Rainfall and Yield Analysis
-- Buenos Aires Province

-- CHECK 1: Rainfall coverage and invalid values

SELECT
    CASE
        WHEN fecha BETWEEN '1981-01-01' AND '2009-12-31'
            THEN 'Historical baseline'
        WHEN fecha BETWEEN '2010-01-01' AND '2020-12-31'
            THEN 'Study period'
        ELSE 'Outside expected period'
    END AS rainfall_period,
    COUNT(*) AS total_records,
    COUNT(DISTINCT municipio_id) AS municipalities,
    MIN(fecha) AS first_date,
    MAX(fecha) AS last_date,
    SUM(
        CASE
            WHEN precipitacion_mm IS NULL
              OR precipitacion_mm < 0
            THEN 1 ELSE 0
        END
    ) AS invalid_rainfall_values
FROM nasa_daily_rainfall
GROUP BY rainfall_period
ORDER BY first_date;


-- CHECK 2: Historical daily rainfall completeness
-- CHECK 2: Complete daily rainfall coverage

WITH historical_rainfall AS (
    SELECT
        municipio_id,
        COUNT(*) AS observed_days,
        COUNT(DISTINCT fecha) AS distinct_days,
        SUM(
            CASE
                WHEN precipitacion_mm IS NULL
                  OR precipitacion_mm < 0
                THEN 1 ELSE 0
            END
        ) AS invalid_values
    FROM nasa_daily_rainfall
    WHERE fecha BETWEEN '1981-01-01' AND '2020-12-31'
    GROUP BY municipio_id
)
SELECT
    COUNT(*) AS municipalities,
    MIN(observed_days) AS minimum_days,
    MAX(observed_days) AS maximum_days,
    SUM(observed_days - distinct_days) AS duplicate_dates,
    SUM(invalid_values) AS invalid_rainfall_values
FROM historical_rainfall;