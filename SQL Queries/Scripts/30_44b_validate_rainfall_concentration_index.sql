
-- ============================================================
-- 44b_validate_rainfall_concentration_index.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Validate the daily rainfall concentration index.
--
-- Analytical periods: Growing season, D and E
-- Study campaigns: 2010/11-2019/20
-- Municipalities: 101
-- Expected output: 3 validation records
-- ============================================================


-- Define analytical periods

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


-- Calculate rainfall statistics and daily coverage

period_statistics AS (

    SELECT

        p.municipio_id,
        p.municipio_nombre,
        p.campania,
        p.analytical_period,

        CAST(
            julianday(p.period_end)
            - julianday(p.period_start) + 1
            AS INTEGER
        ) AS expected_days,

        COUNT(r.fecha) AS observed_rows,

        COUNT(DISTINCT r.fecha)
            AS observed_days,

        COUNT(DISTINCT CASE
            WHEN r.precipitacion_mm >= 0
            THEN r.fecha
        END) AS valid_days,

        SUM(CASE
            WHEN r.precipitacion_mm < 0
            THEN 1
            ELSE 0
        END) AS negative_rainfall_values,

        SUM(CASE
            WHEN r.precipitacion_mm >= 0
            THEN r.precipitacion_mm
        END) AS total_rainfall_mm,

        SUM(CASE
            WHEN r.precipitacion_mm >= 0
            THEN 1.0 * r.precipitacion_mm
                     * r.precipitacion_mm
        END) AS sum_squared_rainfall

    FROM analytical_periods p

    LEFT JOIN nasa_daily_rainfall r

        ON p.municipio_id = r.municipio_id

       AND r.fecha BETWEEN
           p.period_start AND p.period_end

    WHERE p.campania BETWEEN '2010/11' AND '2019/20'

    GROUP BY

        p.municipio_id,
        p.municipio_nombre,
        p.campania,
        p.analytical_period,
        p.period_start,
        p.period_end

),


-- Calculate rainfall concentration index

period_results AS (

    SELECT

        *,

        CASE

            WHEN valid_days = expected_days

             AND observed_rows = expected_days

             AND total_rainfall_mm > 0

            THEN sum_squared_rainfall /

                (1.0 * total_rainfall_mm
                     * total_rainfall_mm)

            ELSE NULL

        END AS rainfall_concentration_index

    FROM period_statistics

)


-- Validate results by analytical period

SELECT

    analytical_period,

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT municipio_id || '_' || campania)
        AS unique_municipality_campaigns,


    -- Validate daily rainfall coverage

    SUM(CASE

        WHEN valid_days <> expected_days

        THEN 1 ELSE 0

    END) AS incomplete_coverage_records,


    -- Identify duplicated daily observations

    SUM(CASE

        WHEN observed_rows > observed_days

        THEN 1 ELSE 0

    END) AS duplicate_daily_records,


    -- Identify negative rainfall observations

    SUM(negative_rainfall_values)
        AS negative_rainfall_values,


    -- Validate period duration

    SUM(CASE

        WHEN expected_days IS NULL
          OR expected_days <= 0

        THEN 1 ELSE 0

    END) AS invalid_period_duration,


    -- Identify legitimate undefined indices

    SUM(CASE

        WHEN total_rainfall_mm = 0

         AND valid_days = expected_days

         AND observed_rows = expected_days

        THEN 1 ELSE 0

    END) AS zero_rainfall_periods,


    -- Count undefined indices

    SUM(CASE

        WHEN rainfall_concentration_index IS NULL

        THEN 1 ELSE 0

    END) AS null_index_values,


    -- Validate mathematical limits

    SUM(CASE

        WHEN rainfall_concentration_index
             < (1.0 / expected_days) - 0.000001

          OR rainfall_concentration_index
             > 1.000001

        THEN 1 ELSE 0

    END) AS invalid_index_values,


    -- Descriptive statistics

    ROUND(MIN(rainfall_concentration_index), 6)
        AS minimum_rci,

    ROUND(MAX(rainfall_concentration_index), 6)
        AS maximum_rci,

    ROUND(AVG(rainfall_concentration_index), 6)
        AS average_rci,


    -- Period duration statistics

    MIN(expected_days)
        AS minimum_duration_days,

    MAX(expected_days)
        AS maximum_duration_days,

    ROUND(AVG(expected_days), 2)
        AS average_duration_days


FROM period_results

GROUP BY analytical_period

ORDER BY

    CASE analytical_period

        WHEN 'Growing season' THEN 1

        WHEN 'D' THEN 2

        WHEN 'E' THEN 3

    END;