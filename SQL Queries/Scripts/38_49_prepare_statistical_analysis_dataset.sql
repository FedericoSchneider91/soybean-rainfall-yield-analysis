-- ============================================================
-- 49_prepare_statistical_analysis_dataset.sql
--
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Prepare the primary dataset for statistical analysis
-- of first-season soybean yield and rainfall variability.
--
-- Study campaigns: 2010/11 - 2019/20
--
-- Expected observations: 878
--
-- Methodological decisions:
-- Retain observations with valid historical yield anomalies.
-- Preserve missing rainfall concentration values.
-- Do not impute missing historical yield benchmarks.
-- ============================================================


-- ============================================================
-- 49.1 - Create statistical analysis view
-- ============================================================

DROP VIEW IF EXISTS vw_statistical_analysis;

CREATE VIEW vw_statistical_analysis AS

SELECT *

FROM vw_agricultural_rainfall_indicators

WHERE yield_anomaly_pct IS NOT NULL;


-- ============================================================
-- 49.2 - Validate statistical analysis dataset
-- ============================================================

SELECT

    COUNT(*) AS total_observations,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT ora_calendar_code)
        AS unique_ora_calendars,

    COUNT(*) -
    COUNT(DISTINCT municipio_id || '/' || campania)
        AS duplicate_records,

    COUNT(actual_yield_kg_ha)
        AS valid_actual_yields,

    COUNT(expected_yield_kg_ha)
        AS valid_expected_yields,

    COUNT(yield_anomaly_pct)
        AS valid_yield_anomalies,

    COUNT(olympic_yield_anomaly_pct)
        AS valid_olympic_yield_anomalies,

    COUNT(E_rainfall_concentration)
        AS valid_E_rainfall_concentration

FROM vw_statistical_analysis;