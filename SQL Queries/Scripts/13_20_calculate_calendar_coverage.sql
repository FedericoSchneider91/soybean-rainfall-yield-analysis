-- 20_calculate_calendar_coverage.sql
-- Calculate soybean calendar coverage across municipalities

WITH rainfall_municipalities AS (
    SELECT DISTINCT municipio_id
    FROM nasa_daily_rainfall
),

calendar_municipalities AS (
    SELECT DISTINCT municipio_id
    FROM vw_municipality_campaign_calendars
)

SELECT
    COUNT(*) AS total_municipalities,

    COUNT(c.municipio_id) AS municipalities_with_calendar,

    COUNT(*) - COUNT(c.municipio_id)
        AS municipalities_without_calendar,

    ROUND(
        100.0 * COUNT(c.municipio_id) / COUNT(*),
        2
    ) AS calendar_coverage_pct

FROM rainfall_municipalities r

LEFT JOIN calendar_municipalities c
    ON r.municipio_id = c.municipio_id;