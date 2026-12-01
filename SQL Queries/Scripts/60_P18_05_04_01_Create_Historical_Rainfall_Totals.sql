-- P18.5.4.1 - Calculate historical rainfall totals
-- Historical campaigns: 1981/82 to 2008/09
-- Calculate mutually exclusive N, D and E rainfall
-- Validate completeness of each historical crop cycle

CREATE VIEW vw_non_overlapping_historical_rainfall AS

WITH historical_daily AS (

    SELECT
        c.municipio_id,
        c.municipio_nombre,
        c.ora_calendar_code,
        c.historical_start_year,
        c.historical_campaign,

        c.crop_start,
        c.crop_end,

        r.fecha,
        r.precipitacion_mm,

        CASE
            WHEN r.fecha IS NULL
            THEN NULL

            WHEN r.fecha BETWEEN c.D_start AND c.D_end
            THEN 'D'

            WHEN r.fecha BETWEEN c.E_start AND c.E_end
            THEN 'E'

            ELSE 'N'

        END AS rainfall_period

    FROM vw_non_overlapping_historical_calendars AS c

    LEFT JOIN nasa_daily_rainfall AS r
        ON c.municipio_id = r.municipio_id
        AND r.fecha BETWEEN c.crop_start AND c.crop_end

),

historical_totals AS (

    SELECT
        municipio_id,
        municipio_nombre,
        ora_calendar_code,
        historical_start_year,
        historical_campaign,

        CAST(
            JULIANDAY(crop_end)
            - JULIANDAY(crop_start) + 1
            AS INTEGER
        ) AS expected_days,

        COUNT(fecha) AS observed_days,

        COUNT(DISTINCT fecha) AS unique_days,

        COUNT(
            DISTINCT CASE
                WHEN precipitacion_mm >= 0
                 AND typeof(precipitacion_mm)
                     IN ('integer', 'real')
                THEN fecha
            END
        ) AS valid_days,

        SUM(precipitacion_mm)
            AS historical_C_rainfall_mm,

        SUM(
            CASE
                WHEN rainfall_period = 'N'
                THEN precipitacion_mm
            END
        ) AS historical_N_rainfall_mm,

        SUM(
            CASE
                WHEN rainfall_period = 'D'
                THEN precipitacion_mm
            END
        ) AS historical_D_rainfall_mm,

        SUM(
            CASE
                WHEN rainfall_period = 'E'
                THEN precipitacion_mm
            END
        ) AS historical_E_rainfall_mm

    FROM historical_daily

    GROUP BY
        municipio_id,
        municipio_nombre,
        ora_calendar_code,
        historical_start_year,
        historical_campaign,
        crop_start,
        crop_end

)

SELECT
    *,

    CASE
        WHEN observed_days = expected_days
         AND unique_days = expected_days
         AND valid_days = expected_days
         AND expected_days > 0
        THEN 1
        ELSE 0
    END AS complete_historical_season

FROM historical_totals;