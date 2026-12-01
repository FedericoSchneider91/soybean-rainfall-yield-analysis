-- 25_validate_critical_period_rainfall.sql
-- Check rainfall totals for critical periods D and E

WITH rainfall_totals AS (
    SELECT
        c.municipio_id,
        c.campania,

        SUM(r.precipitacion_mm) AS season_mm,

        SUM(
            CASE
                WHEN r.fecha BETWEEN c.D_start AND c.D_end
                THEN r.precipitacion_mm
                ELSE 0
            END
        ) AS D_mm,

        SUM(
            CASE
                WHEN r.fecha BETWEEN c.E_start AND c.E_end
                THEN r.precipitacion_mm
                ELSE 0
            END
        ) AS E_mm

    FROM vw_municipality_campaign_calendars c

    JOIN nasa_daily_rainfall r
        ON c.municipio_id = r.municipio_id
        AND r.fecha BETWEEN c.crop_start AND c.crop_end

    GROUP BY
        c.municipio_id,
        c.campania
)

SELECT
    COUNT(*) AS total_records,

    SUM(
        CASE
            WHEN D_mm > season_mm
            THEN 1 ELSE 0
        END
    ) AS invalid_D_totals,

    SUM(
        CASE
            WHEN E_mm > season_mm
            THEN 1 ELSE 0
        END
    ) AS invalid_E_totals,

    SUM(
        CASE
            WHEN season_mm IS NULL
              OR D_mm IS NULL
              OR E_mm IS NULL
            THEN 1 ELSE 0
        END
    ) AS missing_rainfall_totals

FROM rainfall_totals;