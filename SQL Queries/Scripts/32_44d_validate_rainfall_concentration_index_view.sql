
-- ============================================================
-- 44d_validate_rainfall_concentration_index_view.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Validate the permanent rainfall concentration index view.
--
-- Study campaigns: 2010/11-2019/20
-- Municipalities: 101
-- Expected records: 1010
--
-- Expected NULL values:
-- One period E record due to zero accumulated rainfall.
-- ============================================================

SELECT

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT municipio_id || '|' || campania)
        AS unique_municipality_campaigns,

    COUNT(growing_season_rainfall_concentration)
        AS valid_growing_season_records,

    COUNT(D_rainfall_concentration)
        AS valid_D_records,

    COUNT(E_rainfall_concentration)
        AS valid_E_records,

    COUNT(*) - COUNT(growing_season_rainfall_concentration)
        AS null_growing_season_records,

    COUNT(*) - COUNT(D_rainfall_concentration)
        AS null_D_records,

    COUNT(*) - COUNT(E_rainfall_concentration)
        AS null_E_records

FROM vw_rainfall_concentration_index;