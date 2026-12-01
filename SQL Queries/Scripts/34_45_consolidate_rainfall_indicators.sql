-- ============================================================
-- 45_consolidate_rainfall_indicators.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Consolidate all five rainfall indicator families
-- into a single analytical view.
--
-- Study campaigns: 2010/11-2019/20
-- Municipalities: 101
-- Crop: First-season soybean
-- Expected output: 1010 records
--
-- Known exception:
-- Patagones, 2010/11, period E:
-- Zero accumulated rainfall produces an undefined RCI.
-- Preserve this value as NULL.
-- ============================================================

-- STEP 45.1 - Create consolidated rainfall view

CREATE VIEW IF NOT EXISTS vw_rainfall_indicators AS

SELECT

    -- Municipality, campaign and rainfall anomalies
    a.*,

    -- Rainfall deficit and positive anomalies
    b.growing_season_deficit_mm,
    b.growing_season_positive_anomaly_mm,
    b.D_deficit_mm,
    b.D_positive_anomaly_mm,
    b.E_deficit_mm,
    b.E_positive_anomaly_mm,

    -- Longest consecutive dry spells
    d.growing_season_longest_dry_spell,
    d.D_longest_dry_spell,
    d.E_longest_dry_spell,

    -- Maximum five-day rainfall (Rx5day)
    m.growing_season_rx5day_mm,
    m.D_rx5day_mm,
    m.E_rx5day_mm,

    -- Rainfall concentration index
    i.growing_season_rainfall_concentration,
    i.D_rainfall_concentration,
    i.E_rainfall_concentration,

    -- Analytical period durations
    i.growing_season_duration_days,
    i.D_duration_days,
    i.E_duration_days

FROM vw_signed_rainfall_anomalies a

LEFT JOIN vw_deficit_positive_rainfall_anomalies b
    ON a.municipio_id = b.municipio_id
   AND a.campania = b.campania

LEFT JOIN vw_longest_dry_spell d
    ON a.municipio_id = d.municipio_id
   AND a.campania = d.campania

LEFT JOIN vw_maximum_five_day_rainfall m
    ON a.municipio_id = m.municipio_id
   AND a.campania = m.campania

LEFT JOIN vw_rainfall_concentration_index i
    ON a.municipio_id = i.municipio_id
   AND a.campania = i.campania;


-- STEP 45.2 - Validate consolidated rainfall view

SELECT

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT municipio_id || '|' || campania)
        AS unique_municipality_campaigns,

    SUM(CASE
        WHEN growing_season_anomaly_mm IS NULL
          OR D_anomaly_mm IS NULL
          OR E_anomaly_mm IS NULL
        THEN 1 ELSE 0
    END) AS missing_signed_anomalies,

    SUM(CASE
        WHEN growing_season_deficit_mm IS NULL
          OR growing_season_positive_anomaly_mm IS NULL
          OR D_deficit_mm IS NULL
          OR D_positive_anomaly_mm IS NULL
          OR E_deficit_mm IS NULL
          OR E_positive_anomaly_mm IS NULL
        THEN 1 ELSE 0
    END) AS missing_separated_anomalies,

    SUM(CASE
        WHEN growing_season_longest_dry_spell IS NULL
          OR D_longest_dry_spell IS NULL
          OR E_longest_dry_spell IS NULL
        THEN 1 ELSE 0
    END) AS missing_dry_spells,

    SUM(CASE
        WHEN growing_season_rx5day_mm IS NULL
          OR D_rx5day_mm IS NULL
          OR E_rx5day_mm IS NULL
        THEN 1 ELSE 0
    END) AS missing_rx5day,

    SUM(CASE
        WHEN growing_season_rainfall_concentration IS NULL
          OR D_rainfall_concentration IS NULL
          OR E_rainfall_concentration IS NULL
        THEN 1 ELSE 0
    END) AS missing_concentration_records,

    SUM(CASE
        WHEN municipio_id = '060602'
         AND campania = '2010/11'
         AND E_rainfall_concentration IS NULL
         AND actual_E_rainfall_mm = 0
        THEN 1 ELSE 0
    END) AS expected_null_concentration,

    SUM(CASE
        WHEN growing_season_duration_days IS NULL
          OR D_duration_days IS NULL
          OR E_duration_days IS NULL
        THEN 1 ELSE 0
    END) AS missing_period_durations

FROM vw_rainfall_indicators;