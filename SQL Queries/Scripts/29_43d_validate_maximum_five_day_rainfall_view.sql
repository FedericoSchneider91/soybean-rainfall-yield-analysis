-- ============================================================
-- validate_maximum_five_day_rainfall_view.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Validate the permanent maximum five-day rainfall view.
--
-- Study campaigns: 2010/11-2019/20
-- Municipalities: 101
-- Expected records: 1010
-- ============================================================

SELECT

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT municipio_id || '|' || campania)
        AS unique_municipality_campaigns,

    COUNT(growing_season_rx5day_mm)
        AS valid_growing_season_records,

    COUNT(D_rx5day_mm)
        AS valid_D_records,

    COUNT(E_rx5day_mm)
        AS valid_E_records

FROM vw_maximum_five_day_rainfall;