-- validate_historical_growing_season_rainfall.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Validate historical growing-season rainfall benchmarks.
--
-- Expected municipalities: 101
-- Expected historical seasons per municipality: 28
-- Expected total historical seasons: 2828

-- - Generate historical years

WITH RECURSIVE historical_years(year) AS (
    SELECT 1981

    UNION ALL

    SELECT year + 1
    FROM historical_years
    WHERE year < 2008
),

-- STEP 36.2 - Retrieve municipality crop calendars

calendar_reference AS (
    SELECT
        municipio_id,
        municipio_nombre,
        crop_start,
        crop_end
    FROM vw_municipality_campaign_calendars
    WHERE campania = '2010/11'
),

-- STEP 36.3 - Generate historical growing seasons

historical_calendars AS (
    SELECT
        c.municipio_id,
        c.municipio_nombre,
        h.year AS historical_start_year,

        printf(
            '%04d-%s',
            h.year,
            substr(c.crop_start, 6, 5)
        ) AS historical_crop_start,

        printf(
            '%04d-%s',
            h.year + 1,
            substr(c.crop_end, 6, 5)
        ) AS historical_crop_end

    FROM calendar_reference c
    CROSS JOIN historical_years h
),

-- STEP 36.4 - Calculate historical season rainfall

historical_season_rainfall AS (
    SELECT
        c.municipio_id,
        c.municipio_nombre,
        c.historical_start_year,

        COUNT(r.fecha) AS observed_days,

        CAST(
            julianday(c.historical_crop_end)
            - julianday(c.historical_crop_start)
            + 1
            AS INTEGER
        ) AS expected_days,

        SUM(r.precipitacion_mm)
            AS growing_season_rainfall_mm

    FROM historical_calendars c

    LEFT JOIN nasa_daily_rainfall r
        ON c.municipio_id = r.municipio_id
       AND r.fecha BETWEEN
           c.historical_crop_start
           AND c.historical_crop_end

    GROUP BY
        c.municipio_id,
        c.municipio_nombre,
        c.historical_start_year,
        c.historical_crop_start,
        c.historical_crop_end
),

-- STEP 36.5 - Calculate historical averages

historical_averages AS (
    SELECT
        municipio_id,
        municipio_nombre,

        COUNT(*) AS historical_seasons,

        SUM(
            CASE
                WHEN observed_days = expected_days
                THEN 1 ELSE 0
            END
        ) AS complete_seasons,

        ROUND(
            AVG(
                CASE
                    WHEN observed_days = expected_days
                    THEN growing_season_rainfall_mm
                    ELSE NULL
                END
            ),
            2
        ) AS expected_growing_season_rainfall_mm

    FROM historical_season_rainfall

    GROUP BY
        municipio_id,
        municipio_nombre
)

-- STEP 36.6 - Validate historical benchmarks

SELECT
    COUNT(*) AS total_municipalities,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    SUM(historical_seasons)
        AS total_historical_seasons,

    SUM(complete_seasons)
        AS total_complete_seasons,

    SUM(
        CASE
            WHEN historical_seasons = 28
             AND complete_seasons = 28
            THEN 1 ELSE 0
        END
    ) AS municipalities_with_complete_history,

    SUM(
        CASE
            WHEN expected_growing_season_rainfall_mm IS NULL
            THEN 1 ELSE 0
        END
    ) AS missing_benchmarks,

    SUM(
        CASE
            WHEN expected_growing_season_rainfall_mm <= 0
            THEN 1 ELSE 0
        END
    ) AS invalid_benchmarks,

    ROUND(
        MIN(expected_growing_season_rainfall_mm), 2
    ) AS minimum_rainfall_mm,

    ROUND(
        MAX(expected_growing_season_rainfall_mm), 2
    ) AS maximum_rainfall_mm,

    ROUND(
        AVG(expected_growing_season_rainfall_mm), 2
    ) AS mean_municipal_rainfall_mm

FROM historical_averages;