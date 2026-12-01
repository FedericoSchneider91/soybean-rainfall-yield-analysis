-- 22_validate_calendar_rainfall_coverage.sql
-- Verify daily rainfall coverage for each soybean growing season

SELECT
    c.municipio_id,
    c.campania,
    c.crop_start,
    c.crop_end,

    CAST(
        julianday(c.crop_end)
        - julianday(c.crop_start)
        + 1
        AS INTEGER
    ) AS expected_days,

    COUNT(r.fecha) AS observed_days

FROM vw_municipality_campaign_calendars c

LEFT JOIN nasa_daily_rainfall r
    ON c.municipio_id = r.municipio_id
    AND r.fecha BETWEEN c.crop_start AND c.crop_end

GROUP BY
    c.municipio_id,
    c.campania,
    c.crop_start,
    c.crop_end

HAVING observed_days != expected_days

ORDER BY
    c.municipio_id,
    c.campania;