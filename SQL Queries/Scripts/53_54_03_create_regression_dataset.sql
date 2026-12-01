-- Q54.3 - Create final regression dataset
-- First-season soybean
-- Buenos Aires Province
-- Campaigns: 2010/11 to 2019/20
--
-- Dedicated SQLite view for Python regression.
-- Preserve all analytical observations.
-- No imputation or outlier removal.

CREATE VIEW IF NOT EXISTS vw_regression_dataset AS

SELECT

    -- IDENTIFICATION VARIABLES

    municipio_id,
    municipio_nombre,
    campania,
    cultivo,
    ora_calendar_code,

    -- AGRICULTURAL VARIABLES

    planted_area_ha,
    harvested_area_ha,
    production_tonnes,
    reported_yield_kg_ha,
    actual_yield_kg_ha,
    production_per_planted_ha,
    harvested_area_ratio_pct,

    -- EXPECTED YIELD BENCHMARKS

    historical_campaigns_available,
    expected_yield_kg_ha,
    olympic_expected_yield_kg_ha,

    -- YIELD ANOMALIES

    yield_anomaly_kg_ha,
    yield_anomaly_pct,
    olympic_yield_anomaly_kg_ha,
    olympic_yield_anomaly_pct,

    -- AGRICULTURAL DATA QUALITY

    calculated_reported_yield_difference,

    -- PERIOD C - WHOLE CROP CYCLE

    actual_growing_season_rainfall_mm,
    expected_growing_season_rainfall_mm,

    growing_season_anomaly_mm,
    growing_season_anomaly_pct,

    growing_season_deficit_mm,
    growing_season_positive_anomaly_mm,

    growing_season_longest_dry_spell,
    growing_season_rx5day_mm,
    growing_season_rainfall_concentration,

    growing_season_duration_days,

    -- PERIOD D - DEFICIT-SENSITIVE PERIOD

    actual_D_rainfall_mm,
    expected_D_rainfall_mm,

    D_anomaly_mm,
    D_anomaly_pct,

    D_deficit_mm,
    D_positive_anomaly_mm,

    D_longest_dry_spell,
    D_rx5day_mm,
    D_rainfall_concentration,

    D_duration_days,

    -- PERIOD E - EXCESS-SENSITIVE PERIOD

    actual_E_rainfall_mm,
    expected_E_rainfall_mm,

    E_anomaly_mm,
    E_anomaly_pct,

    E_deficit_mm,
    E_positive_anomaly_mm,

    E_longest_dry_spell,
    E_rx5day_mm,
    E_rainfall_concentration,

    E_duration_days

FROM statistical_analysis;

SELECT
    COUNT(*) AS total_observations,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(yield_anomaly_pct)
        AS valid_primary_outcome,

    COUNT(olympic_yield_anomaly_pct)
        AS valid_olympic_outcome,

    COUNT(E_rainfall_concentration)
        AS valid_E_concentration

FROM vw_regression_dataset;
PRAGMA table_info(vw_regression_dataset);
Add the following comments to 54_03_create_regression_dataset.sql.
-- VALIDATION RESULTS
-- View: vw_regression_dataset
-- Total observations: 878
-- Total columns: 50
-- Unique municipalities: 96
-- Unique campaigns: 10
-- Valid primary outcome: 878
-- Valid Olympic outcome: 878
-- Valid E rainfall concentration: 877
--
-- CONCLUSION
-- The regression view was successfully created.
-- All analytical observations were preserved.
-- No imputation or outlier removal was applied.
--
-- DATA TYPE CONSIDERATION
-- Several columns display BLOB affinity
-- in SQLite schema metadata.
--
-- Actual value types must be validated
-- when loading the dataset into Python.
--
-- Municipality identifiers must preserve
-- their original leading zeros.
--
-- The view will serve as the primary
-- data source for regression analysis.