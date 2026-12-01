-- ============================================================
-- 44e_verify_zero_rainfall_observation.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Identify and verify the undefined rainfall concentration
-- index associated with zero accumulated rainfall.
--
-- Analytical period: E
-- Expected output: 1 record
-- ============================================================

SELECT

    i.municipio_id,

    i.municipio_nombre,

    i.campania,

    c.ora_calendar_code,

    c.E_start,

    c.E_end,

    i.E_duration_days,

    COUNT(r.fecha) AS observed_daily_records,

    COUNT(DISTINCT CASE
        WHEN r.precipitacion_mm >= 0
        THEN r.fecha
    END) AS valid_daily_records,

    ROUND(SUM(r.precipitacion_mm), 4)
        AS total_E_rainfall_mm,

    MIN(r.precipitacion_mm)
        AS minimum_daily_rainfall_mm,

    MAX(r.precipitacion_mm)
        AS maximum_daily_rainfall_mm,

    i.E_rainfall_concentration,

    CASE

        WHEN COUNT(r.fecha) = i.E_duration_days

         AND COUNT(DISTINCT CASE
             WHEN r.precipitacion_mm >= 0
             THEN r.fecha
         END) = i.E_duration_days

         AND MIN(r.precipitacion_mm) = 0

         AND MAX(r.precipitacion_mm) = 0

        THEN 'Confirmed zero rainfall'

        ELSE 'Requires investigation'

    END AS validation_status

FROM vw_rainfall_concentration_index i

JOIN vw_municipality_campaign_calendars c

    ON i.municipio_id = c.municipio_id

   AND i.campania = c.campania

LEFT JOIN nasa_daily_rainfall r

    ON i.municipio_id = r.municipio_id

   AND r.fecha BETWEEN c.E_start AND c.E_end

WHERE i.E_rainfall_concentration IS NULL

GROUP BY

    i.municipio_id,

    i.municipio_nombre,

    i.campania,

    c.ora_calendar_code,

    c.E_start,

    c.E_end,

    i.E_duration_days,

    i.E_rainfall_concentration;