-- 17_validate_municipality_campaign_coverage.sql
-- Validate municipality-level soybean calendar coverage

SELECT
    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id) AS municipalities,

    COUNT(DISTINCT campania) AS campaigns,

    COUNT(DISTINCT municipio_id || '|' || campania)
        AS unique_municipality_campaigns,

    SUM(
        CASE
            WHEN crop_start IS NULL
              OR crop_end IS NULL
              OR D_start IS NULL
              OR D_end IS NULL
              OR E_start IS NULL
              OR E_end IS NULL
            THEN 1
            ELSE 0
        END
    ) AS incomplete_calendars

FROM vw_municipality_campaign_calendars;