-- create_historical_rainfall_benchmark_view.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Consolidate historical rainfall benchmarks for
-- the growing season and critical periods D and E.
--
-- Historical campaigns: 1981/82-2008/09
-- Expected municipalities: 101
-- Expected seasons per municipality and period: 28
-- Expected output: 101 records

CREATE VIEW IF NOT EXISTS vw_historical_rainfall_benchmarks AS

-- - Generate historical years

WITH RECURSIVE historical_years(year) AS (
    SELECT 1981

    UNION ALL

    SELECT year + 1
    FROM historical_years
    WHERE year < 2008
),

-- STEP 39.2 - Retrieve municipality calendars

calendar_reference AS (
    SELECT
        municipio_id,
        municipio_nombre,
        crop_start,
        crop_end,
        D_start,
        D_end,
        E_start,
        E_end

    FROM vw_municipality_campaign_calendars

    WHERE campania = '2010/11'
),

-- STEP 39.3 - Separate the three agricultural periods

agricultural_periods AS (
    SELECT
        municipio_id,
        municipio_nombre,
        'growing_season' AS agricultural_period,
        crop_start AS period_start,
        crop_end AS period_end

    FROM calendar_reference

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        'D' AS agricultural_period,
        D_start AS period_start,
        D_end AS period_end

    FROM calendar_reference

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        'E' AS agricultural_period,
        E_start AS period_start,
        E_end AS period_end

    FROM calendar_reference
),

-- STEP 39.4 - Reconstruct historical calendars

historical_calendars AS (
    SELECT
        c.municipio_id,
        c.municipio_nombre,
        c.agricultural_period,
        h.year AS historical_start_year,

        printf(
            '%04d-%s',
            h.year
            + CAST(substr(c.period_start, 1, 4) AS INTEGER)
            - 2010,
            substr(c.period_start, 6, 5)
        ) AS historical_period_start,

        printf(
            '%04d-%s',
            h.year
            + CAST(substr(c.period_end, 1, 4) AS INTEGER)
            - 2010,
            substr(c.period_end, 6, 5)
        ) AS historical_period_end

    FROM agricultural_periods c

    CROSS JOIN historical_years h
),

-- STEP 39.5 - Calculate historical period rainfall

historical_period_rainfall AS (
    SELECT
        c.municipio_id,
        c.municipio_nombre,
        c.agricultural_period,
        c.historical_start_year,

        COUNT(r.fecha) AS observed_days,

        COUNT(
            DISTINCT CASE
                WHEN r.precipitacion_mm >= 0
                 AND typeof(r.precipitacion_mm)
                     IN ('integer', 'real')
                THEN r.fecha
            END
        ) AS valid_days,

        CAST(
            julianday(c.historical_period_end)
            - julianday(c.historical_period_start)
            + 1
            AS INTEGER
        ) AS expected_days,

        SUM(r.precipitacion_mm)
            AS period_rainfall_mm

    FROM historical_calendars c

    LEFT JOIN nasa_daily_rainfall r
        ON c.municipio_id = r.municipio_id

       AND r.fecha BETWEEN
           c.historical_period_start
           AND c.historical_period_end

    GROUP BY
        c.municipio_id,
        c.municipio_nombre,
        c.agricultural_period,
        c.historical_start_year,
        c.historical_period_start,
        c.historical_period_end
),

-- STEP 39.6 - Calculate historical averages

historical_averages AS (
    SELECT
        municipio_id,
        municipio_nombre,
        agricultural_period,

        COUNT(*) AS historical_seasons,

        SUM(
            CASE
                WHEN observed_days = expected_days
                 AND valid_days = expected_days
                 AND expected_days > 0
                THEN 1 ELSE 0
            END
        ) AS complete_seasons,

        ROUND(
            AVG(
                CASE
                    WHEN observed_days = expected_days
                     AND valid_days = expected_days
                     AND expected_days > 0
                    THEN period_rainfall_mm
                END
            ),
            2
        ) AS expected_rainfall_mm

    FROM historical_period_rainfall

    GROUP BY
        municipio_id,
        municipio_nombre,
        agricultural_period
)

-- STEP 39.7 - Consolidate historical benchmarks

SELECT
    municipio_id,
    municipio_nombre,

    MAX(
        CASE WHEN agricultural_period = 'growing_season'
        THEN complete_seasons END
    ) AS growing_season_complete_seasons,

    MAX(
        CASE WHEN agricultural_period = 'growing_season'
        THEN expected_rainfall_mm END
    ) AS expected_growing_season_rainfall_mm,

    MAX(
        CASE WHEN agricultural_period = 'D'
        THEN complete_seasons END
    ) AS D_complete_seasons,

    MAX(
        CASE WHEN agricultural_period = 'D'
        THEN expected_rainfall_mm END
    ) AS expected_D_rainfall_mm,

    MAX(
        CASE WHEN agricultural_period = 'E'
        THEN complete_seasons END
    ) AS E_complete_seasons,

    MAX(
        CASE WHEN agricultural_period = 'E'
        THEN expected_rainfall_mm END
    ) AS expected_E_rainfall_mm

FROM historical_averages

GROUP BY
    municipio_id,
    municipio_nombre;