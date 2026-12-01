-- alidate_historical_critical_period_rainfall.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Validate historical rainfall benchmarks for
-- critical phenological periods D and E.
--
-- Historical campaigns: 1981/82-2008/09
-- Expected municipalities: 101
-- Expected seasons per municipality: 28
-- Expected observations per period: 2828
-- Expected combined observations: 5656

-- - Generate historical years

WITH RECURSIVE historical_years(year) AS (
    SELECT 1981

    UNION ALL

    SELECT year + 1
    FROM historical_years
    WHERE year < 2008
),

-- STEP 38.2 - Retrieve critical-period calendars

calendar_reference AS (
    SELECT
        municipio_id,
        municipio_nombre,
        D_start,
        D_end,
        E_start,
        E_end

    FROM vw_municipality_campaign_calendars

    WHERE campania = '2010/11'
),

-- STEP 38.3 - Separate periods D and E

critical_periods AS (
    SELECT
        municipio_id,
        municipio_nombre,
        'D' AS critical_period,
        D_start AS period_start,
        D_end AS period_end

    FROM calendar_reference

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        'E' AS critical_period,
        E_start AS period_start,
        E_end AS period_end

    FROM calendar_reference
),

-- STEP 38.4 - Reconstruct historical periods

historical_calendars AS (
    SELECT
        c.municipio_id,
        c.municipio_nombre,
        c.critical_period,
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

    FROM critical_periods c

    CROSS JOIN historical_years h
),

-- STEP 38.5 - Calculate historical rainfall

historical_period_rainfall AS (
    SELECT
        c.municipio_id,
        c.municipio_nombre,
        c.critical_period,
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
        c.critical_period,
        c.historical_start_year,
        c.historical_period_start,
        c.historical_period_end
),

-- STEP 38.6 - Calculate historical averages

historical_averages AS (
    SELECT
        municipio_id,
        municipio_nombre,
        critical_period,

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
        critical_period
)

-- STEP 38.7 - Validate benchmarks by critical period

SELECT
    critical_period,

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
            WHEN expected_rainfall_mm IS NULL
            THEN 1 ELSE 0
        END
    ) AS missing_benchmarks,

    SUM(
        CASE
            WHEN expected_rainfall_mm <= 0
            THEN 1 ELSE 0
        END
    ) AS nonpositive_benchmarks,

    ROUND(
        MIN(expected_rainfall_mm), 2
    ) AS minimum_rainfall_mm,

    ROUND(
        MAX(expected_rainfall_mm), 2
    ) AS maximum_rainfall_mm,

    ROUND(
        AVG(expected_rainfall_mm), 2
    ) AS mean_municipal_rainfall_mm

FROM historical_averages

GROUP BY critical_period

ORDER BY critical_period;