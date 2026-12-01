-- ============================================================
-- validate_maximum_five_day_rainfall.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Validate maximum five-day rainfall (Rx5day).
--
-- Analytical periods: Growing season, D and E
-- Study campaigns: 2010/11-2019/20
-- Municipalities: 101
-- Expected output: 3 validation records
-- ============================================================


-- - Define analytical periods

WITH analytical_periods AS (

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        'Growing season' AS analytical_period,
        crop_start AS period_start,
        crop_end AS period_end

    FROM vw_municipality_campaign_calendars

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        'D',
        D_start,
        D_end

    FROM vw_municipality_campaign_calendars

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        'E',
        E_start,
        E_end

    FROM vw_municipality_campaign_calendars

),


-- - Retrieve daily rainfall

daily_rainfall AS (

    SELECT
        p.municipio_id,
        p.municipio_nombre,
        p.campania,
        p.analytical_period,
        r.fecha,
        r.precipitacion_mm

    FROM analytical_periods p

    JOIN nasa_daily_rainfall r
        ON p.municipio_id = r.municipio_id
       AND r.fecha BETWEEN
           p.period_start AND p.period_end

    WHERE p.campania BETWEEN '2010/11' AND '2019/20'

),


-- - Calculate rolling five-day rainfall

rolling_rainfall AS (

    SELECT
        municipio_id,
        campania,
        analytical_period,
        fecha,

        SUM(precipitacion_mm) OVER (
            PARTITION BY
                municipio_id,
                campania,
                analytical_period
            ORDER BY fecha
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ) AS five_day_rainfall_mm,

        COUNT(*) OVER (
            PARTITION BY
                municipio_id,
                campania,
                analytical_period
            ORDER BY fecha
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ) AS window_days,

        LAG(fecha, 4) OVER (
            PARTITION BY
                municipio_id,
                campania,
                analytical_period
            ORDER BY fecha
        ) AS window_start

    FROM daily_rainfall

),


-- - Identify maximum five-day rainfall

maximum_rainfall AS (

    SELECT
        municipio_id,
        campania,
        analytical_period,

        MAX(five_day_rainfall_mm)
            AS rx5day_mm

    FROM rolling_rainfall

    WHERE window_days = 5

      AND julianday(fecha)
          - julianday(window_start) = 4

    GROUP BY
        municipio_id,
        campania,
        analytical_period

),


-- - Check daily rainfall coverage

period_coverage AS (

    SELECT
        p.municipio_id,
        p.campania,
        p.analytical_period,

        CAST(
            julianday(p.period_end)
            - julianday(p.period_start) + 1
            AS INTEGER
        ) AS expected_days,

        COUNT(DISTINCT CASE
            WHEN r.precipitacion_mm >= 0
            THEN r.fecha
        END) AS valid_days,

        COUNT(r.fecha) AS observed_rows,

        SUM(r.precipitacion_mm)
            AS total_period_rainfall_mm

    FROM analytical_periods p

    LEFT JOIN nasa_daily_rainfall r
        ON p.municipio_id = r.municipio_id
       AND r.fecha BETWEEN
           p.period_start AND p.period_end

    WHERE p.campania BETWEEN '2010/11' AND '2019/20'

    GROUP BY
        p.municipio_id,
        p.campania,
        p.analytical_period,
        p.period_start,
        p.period_end

),


-- - Combine results and coverage checks

period_results AS (

    SELECT
        p.municipio_id,
        p.municipio_nombre,
        p.campania,
        p.analytical_period,

        CASE
            WHEN c.valid_days = c.expected_days
             AND c.observed_rows = c.expected_days
             AND c.expected_days >= 5
            THEN ROUND(m.rx5day_mm, 2)
            ELSE NULL
        END AS rx5day_mm,

        ROUND(c.total_period_rainfall_mm, 2)
            AS total_period_rainfall_mm

    FROM analytical_periods p

    JOIN period_coverage c
        ON p.municipio_id = c.municipio_id
       AND p.campania = c.campania
       AND p.analytical_period = c.analytical_period

    LEFT JOIN maximum_rainfall m
        ON p.municipio_id = m.municipio_id
       AND p.campania = m.campania
       AND p.analytical_period = m.analytical_period

),


-- - Compare analytical periods

validation AS (

    SELECT
        r.municipio_id,
        r.campania,
        r.analytical_period,
        r.rx5day_mm,
        r.total_period_rainfall_mm,

        g.rx5day_mm
            AS growing_season_rx5day_mm

    FROM period_results r

    LEFT JOIN period_results g
        ON r.municipio_id = g.municipio_id
       AND r.campania = g.campania
       AND g.analytical_period = 'Growing season'

)


-- - Quality-control summary

SELECT
    analytical_period,

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT municipio_id || '|' || campania)
        AS unique_municipality_campaigns,

    SUM(CASE
        WHEN rx5day_mm IS NULL
        THEN 1 ELSE 0
    END) AS missing_values,

    SUM(CASE
        WHEN rx5day_mm < 0
        THEN 1 ELSE 0
    END) AS negative_values,

    SUM(CASE
        WHEN rx5day_mm > total_period_rainfall_mm
        THEN 1 ELSE 0
    END) AS exceeds_total_rainfall,

    SUM(CASE
        WHEN rx5day_mm > growing_season_rx5day_mm
        THEN 1 ELSE 0
    END) AS inconsistent_period_values,

    MIN(rx5day_mm)
        AS minimum_rx5day_mm,

    MAX(rx5day_mm)
        AS maximum_rx5day_mm,

    ROUND(AVG(rx5day_mm), 2)
        AS average_rx5day_mm

FROM validation

GROUP BY analytical_period

ORDER BY
    CASE analytical_period
        WHEN 'Growing season' THEN 1
        WHEN 'D' THEN 2
        WHEN 'E' THEN 3
    END;