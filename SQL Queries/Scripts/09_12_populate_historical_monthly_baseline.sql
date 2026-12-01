-- ============================================================
-- 12 - Populate Historical Monthly Rainfall Baseline
-- ============================================================
-- Project: Rainfall & Soybean Yield in Buenos Aires (2010-2020)
-- Geographic scope: Buenos Aires Province, Argentina
-- Source: NASA POWER - PRECTOTCORR
-- Historical baseline: 1981-2009 (29 years)
-- Municipalities: 135
--
-- Objective:
-- Calculate the historical average monthly precipitation
-- for each municipality using daily rainfall observations.
--
-- Methodology:
-- 1. Aggregate daily rainfall into monthly totals.
-- 2. Calculate the average for each calendar month
--    across the 29 historical years.
-- 3. Store the results in the historical baseline table.
--
-- Expected result:
-- 135 municipalities x 12 months = 1,620 records
--
-- Units: millimeters (mm)
-- ============================================================


INSERT INTO historical_monthly_rainfall_baseline (
    municipio_id,
    month,
    historical_years,
    expected_monthly_rainfall_mm
)

SELECT
    municipio_id,

    CAST(month AS INTEGER) AS month,

    COUNT(DISTINCT year) AS historical_years,

    AVG(monthly_rainfall_mm) AS expected_monthly_rainfall_mm

FROM (
    SELECT
        municipio_id,

        strftime('%Y', fecha) AS year,

        strftime('%m', fecha) AS month,

        SUM(precipitacion_mm) AS monthly_rainfall_mm

    FROM nasa_daily_rainfall

    WHERE fecha BETWEEN '1981-01-01' AND '2009-12-31'

    GROUP BY
        municipio_id,
        strftime('%Y', fecha),
        strftime('%m', fecha)

) AS monthly_totals

GROUP BY
    municipio_id,
    month;