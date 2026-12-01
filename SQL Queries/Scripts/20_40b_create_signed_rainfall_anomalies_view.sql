-- calculate_signed_rainfall_anomalies.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Calculate absolute and relative rainfall anomalies
-- for the growing season and critical periods D and E.
--
-- Study campaigns: 2010/11-2019/20
-- Historical seasons: 1981/82-2008/09
-- Expected output: 1010 municipality-campaign records
-- ============================================================

-- - Calculate actual accumulated rainfall
CREATE VIEW vw_signed_rainfall_anomalies AS

WITH actual_rainfall AS (

    SELECT
        c.municipio_id,
        c.municipio_nombre,
        c.ora_calendar_code,
        c.campania,

        SUM(r.precipitacion_mm)
            AS actual_growing_season_rainfall_mm,

        SUM(
            CASE
                WHEN r.fecha BETWEEN c.D_start AND c.D_end
                THEN r.precipitacion_mm
            END
        ) AS actual_D_rainfall_mm,

        SUM(
            CASE
                WHEN r.fecha BETWEEN c.E_start AND c.E_end
                THEN r.precipitacion_mm
            END
        ) AS actual_E_rainfall_mm

    FROM vw_municipality_campaign_calendars c

    INNER JOIN nasa_daily_rainfall r
        ON c.municipio_id = r.municipio_id
       AND r.fecha BETWEEN c.crop_start AND c.crop_end

    WHERE c.campania BETWEEN '2010/11' AND '2019/20'

    GROUP BY
        c.municipio_id,
        c.municipio_nombre,
        c.ora_calendar_code,
        c.campania

    HAVING
        COUNT(DISTINCT r.fecha) =
            julianday(c.crop_end)
            - julianday(c.crop_start) + 1

        AND COUNT(*) = COUNT(DISTINCT r.fecha)

        AND COUNT(r.precipitacion_mm) = COUNT(*)

        AND MIN(r.precipitacion_mm) >= 0

        AND COUNT(DISTINCT CASE
            WHEN r.fecha BETWEEN c.D_start AND c.D_end
            THEN r.fecha
        END) = julianday(c.D_end)
               - julianday(c.D_start) + 1

        AND COUNT(DISTINCT CASE
            WHEN r.fecha BETWEEN c.E_start AND c.E_end
            THEN r.fecha
        END) = julianday(c.E_end)
               - julianday(c.E_start) + 1

),

-- STEP 40.2 - Join historical rainfall benchmarks

rainfall_comparison AS (

    SELECT
        a.*,

        h.expected_growing_season_rainfall_mm,
        h.expected_D_rainfall_mm,
        h.expected_E_rainfall_mm

    FROM actual_rainfall a

    INNER JOIN vw_historical_rainfall_benchmarks h
        ON a.municipio_id = h.municipio_id

)

-- STEP 40.3 - Calculate signed rainfall anomalies

SELECT
    municipio_id,
    municipio_nombre,
    ora_calendar_code,
    campania,

    -- Complete growing season

    ROUND(actual_growing_season_rainfall_mm, 2)
        AS actual_growing_season_rainfall_mm,

    expected_growing_season_rainfall_mm,

    ROUND(
        actual_growing_season_rainfall_mm
        - expected_growing_season_rainfall_mm,
        2
    ) AS growing_season_anomaly_mm,

    ROUND(
        100.0 * (
            actual_growing_season_rainfall_mm
            - expected_growing_season_rainfall_mm
        ) / NULLIF(expected_growing_season_rainfall_mm, 0),
        2
    ) AS growing_season_anomaly_pct,

    -- Critical period D

    ROUND(actual_D_rainfall_mm, 2)
        AS actual_D_rainfall_mm,

    expected_D_rainfall_mm,

    ROUND(
        actual_D_rainfall_mm - expected_D_rainfall_mm,
        2
    ) AS D_anomaly_mm,

    ROUND(
        100.0 * (
            actual_D_rainfall_mm - expected_D_rainfall_mm
        ) / NULLIF(expected_D_rainfall_mm, 0),
        2
    ) AS D_anomaly_pct,

    -- Critical period E

    ROUND(actual_E_rainfall_mm, 2)
        AS actual_E_rainfall_mm,

    expected_E_rainfall_mm,

    ROUND(
        actual_E_rainfall_mm - expected_E_rainfall_mm,
        2
    ) AS E_anomaly_mm,

    ROUND(
        100.0 * (
            actual_E_rainfall_mm - expected_E_rainfall_mm
        ) / NULLIF(expected_E_rainfall_mm, 0),
        2
    ) AS E_anomaly_pct

FROM rainfall_comparison

ORDER BY municipio_nombre, campania;