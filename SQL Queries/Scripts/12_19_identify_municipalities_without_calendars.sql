-- 19_identify_municipalities_without_calendars.sql
-- Identify municipalities with rainfall data
-- but without an assigned soybean calendar

WITH rainfall_municipalities AS (
    SELECT DISTINCT
        municipio_id
    FROM nasa_daily_rainfall
),

calendar_municipalities AS (
    SELECT DISTINCT
        municipio_id
    FROM vw_municipality_campaign_calendars
)

SELECT
    r.municipio_id,
    CASE
        WHEN c.municipio_id IS NULL
        THEN 'Missing calendar assignment'
        ELSE 'Calendar available'
    END AS calendar_status

FROM rainfall_municipalities r

LEFT JOIN calendar_municipalities c
    ON r.municipio_id = c.municipio_id

WHERE c.municipio_id IS NULL

ORDER BY r.municipio_id;