
-- ============================================================
-- 44c_create_rainfall_concentration_index_view.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Create a permanent view containing the daily rainfall
-- concentration index for each municipality and campaign.
--
-- Formula:
-- RCI = SUM(daily rainfall squared)
--       / SUM(daily rainfall) squared
--
-- Analytical periods: Growing season, D and E
-- Study campaigns: 2010/11-2019/20
-- Municipalities: 101
-- Expected output: 1010 records
--
-- Zero rainfall periods produce NULL index values.
-- ============================================================

DROP VIEW IF EXISTS vw_rainfall_concentration_index;

CREATE VIEW vw_rainfall_concentration_index AS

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

        COUNT(DISTINCT CASE
            WHEN r.precipitacion_mm >= 0
            THEN r.fecha
        END) AS valid_days,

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

        municipio_id,
        municipio_nombre,
        campania,
        analytical_period,
        expected_days,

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


-- Consolidate analytical periods

SELECT

    municipio_id,

    municipio_nombre,

    campania,

    ROUND(MAX(CASE

        WHEN analytical_period = 'Growing season'

        THEN rainfall_concentration_index

    END), 6) AS growing_season_rainfall_concentration,

    ROUND(MAX(CASE

        WHEN analytical_period = 'D'

        THEN rainfall_concentration_index

    END), 6) AS D_rainfall_concentration,

    ROUND(MAX(CASE

        WHEN analytical_period = 'E'

        THEN rainfall_concentration_index

    END), 6) AS E_rainfall_concentration,

    MAX(CASE

        WHEN analytical_period = 'Growing season'

        THEN expected_days

    END) AS growing_season_duration_days,

    MAX(CASE

        WHEN analytical_period = 'D'

        THEN expected_days

    END) AS D_duration_days,

    MAX(CASE

        WHEN analytical_period = 'E'

        THEN expected_days

    END) AS E_duration_days

FROM period_results

GROUP BY

    municipio_id,

    municipio_nombre,

    campania;