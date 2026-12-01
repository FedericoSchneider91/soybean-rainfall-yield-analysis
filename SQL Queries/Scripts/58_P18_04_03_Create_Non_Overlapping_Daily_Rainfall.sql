-- P18.4.3 - Create non-overlapping daily rainfall view
-- Classify daily rainfall into periods N, D and E
-- Preserve original rainfall observations

CREATE VIEW vw_non_overlapping_daily_rainfall AS

SELECT
    c.municipio_id,
    c.municipio_nombre,
    c.campania,
    c.ora_calendar_code,

    r.fecha,
    r.precipitacion_mm,

    c.crop_start,
    c.crop_end,

    c.D_start,
    c.D_end,

    c.adjusted_E_start,
    c.E_end,

    c.crop_duration_days,
    c.N_duration_days,
    c.D_duration_days,
    c.E_duration_days,

    CASE
        WHEN r.fecha BETWEEN c.D_start AND c.D_end
        THEN 'D'

        WHEN r.fecha BETWEEN c.adjusted_E_start AND c.E_end
        THEN 'E'

        ELSE 'N'

    END AS rainfall_period

FROM vw_non_overlapping_calendars AS c

INNER JOIN nasa_daily_rainfall AS r
    ON c.municipio_id = r.municipio_id

    AND r.fecha BETWEEN c.crop_start AND c.crop_end;