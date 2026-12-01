-- ============================================================
-- 48_combine_agricultural_rainfall_indicators.sql
--
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Combine agricultural performance and rainfall indicators
-- at municipality-campaign level.
--
-- Crop: First-season soybean
-- Study campaigns: 2010/11-2019/20
-- ============================================================


-- 48.1 - Inspect agricultural indicators structure

PRAGMA table_info('vw_agricultural_yield_indicators');


-- 48.2 - Inspect rainfall indicators structure

PRAGMA table_info('vw_rainfall_indicators');

-- 48.3 - Validate rainfall record uniqueness

SELECT
    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT municipio_id || '|' || campania)
        AS unique_municipality_campaigns,

    COUNT(*) -
    COUNT(DISTINCT municipio_id || '|' || campania)
        AS duplicate_records

FROM vw_rainfall_indicators;

-- ============================================================
-- 48.4 - Combine agricultural and rainfall indicators
--
-- Project: Rainfall & Soybean Yield in Buenos Aires
-- Crop: Soja 1ra
-- Campaigns: 2010/11-2019/20
--
-- Objective:
-- Create a unified municipality-campaign analytical dataset.
--
-- Expected records: 932
-- Expected columns: 50
-- ============================================================

DROP VIEW IF EXISTS vw_agricultural_rainfall_indicators;

CREATE VIEW vw_agricultural_rainfall_indicators AS

SELECT

    -- Municipality and campaign identification

    a.municipio_id,
    a.municipio_nombre,
    a.campania,
    a.cultivo,
    r.ora_calendar_code,

    -- Agricultural production indicators

    a.planted_area_ha,
    a.harvested_area_ha,
    a.production_tonnes,
    a.reported_yield_kg_ha,
    a.actual_yield_kg_ha,
    a.production_per_planted_ha,
    a.harvested_area_ratio_pct,

    -- Historical yield benchmarks

    a.historical_campaigns_available,
    a.expected_yield_kg_ha,
    a.olympic_expected_yield_kg_ha,

    -- Yield anomalies

    a.yield_anomaly_kg_ha,
    a.yield_anomaly_pct,
    a.olympic_yield_anomaly_kg_ha,
    a.olympic_yield_anomaly_pct,

    -- Agricultural quality control

    a.calculated_reported_yield_difference,

    -- Growing season rainfall

    r.actual_growing_season_rainfall_mm,
    r.expected_growing_season_rainfall_mm,
    r.growing_season_anomaly_mm,
    r.growing_season_anomaly_pct,

    -- Critical period D rainfall

    r.actual_D_rainfall_mm,
    r.expected_D_rainfall_mm,
    r.D_anomaly_mm,
    r.D_anomaly_pct,

    -- Critical period E rainfall

    r.actual_E_rainfall_mm,
    r.expected_E_rainfall_mm,
    r.E_anomaly_mm,
    r.E_anomaly_pct,

    -- Rainfall deficits and positive anomalies

    r.growing_season_deficit_mm,
    r.growing_season_positive_anomaly_mm,

    r.D_deficit_mm,
    r.D_positive_anomaly_mm,

    r.E_deficit_mm,
    r.E_positive_anomaly_mm,

    -- Longest consecutive dry spells

    r.growing_season_longest_dry_spell,
    r.D_longest_dry_spell,
    r.E_longest_dry_spell,

    -- Maximum consecutive five-day rainfall

    r.growing_season_rx5day_mm,
    r.D_rx5day_mm,
    r.E_rx5day_mm,

    -- Rainfall concentration indicators

    r.growing_season_rainfall_concentration,
    r.D_rainfall_concentration,
    r.E_rainfall_concentration,

    -- Analytical period duration

    r.growing_season_duration_days,
    r.D_duration_days,
    r.E_duration_days

FROM vw_agricultural_yield_indicators a

LEFT JOIN vw_rainfall_indicators r

    ON a.municipio_id = r.municipio_id

    AND a.campania = r.campania;
    
-- ============================================================
-- 48.5 - Validate the combined analytical dataset
-- ============================================================

SELECT

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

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

    COUNT(ora_calendar_code)
        AS records_with_calendar_code,

    COUNT(*) - COUNT(ora_calendar_code)
        AS records_without_calendar_code,

    COUNT(actual_growing_season_rainfall_mm)
        AS valid_growing_season_rainfall,

    COUNT(actual_D_rainfall_mm)
        AS valid_D_rainfall,

    COUNT(actual_E_rainfall_mm)
        AS valid_E_rainfall

FROM vw_agricultural_rainfall_indicators;

-- ============================================================
-- 48.6 - Validate rainfall indicator completeness
-- ============================================================

SELECT

    'Growing season' AS analytical_period,

    COUNT(*) AS total_records,

    COUNT(actual_growing_season_rainfall_mm)
        AS actual_rainfall,

    COUNT(growing_season_anomaly_mm)
        AS signed_anomaly,

    COUNT(growing_season_deficit_mm)
        AS deficit,

    COUNT(growing_season_positive_anomaly_mm)
        AS positive_anomaly,

    COUNT(growing_season_longest_dry_spell)
        AS longest_dry_spell,

    COUNT(growing_season_rx5day_mm)
        AS maximum_five_day_rainfall,

    COUNT(growing_season_rainfall_concentration)
        AS rainfall_concentration

FROM vw_agricultural_rainfall_indicators

UNION ALL

SELECT

    'D',

    COUNT(*),
    COUNT(actual_D_rainfall_mm),
    COUNT(D_anomaly_mm),
    COUNT(D_deficit_mm),
    COUNT(D_positive_anomaly_mm),
    COUNT(D_longest_dry_spell),
    COUNT(D_rx5day_mm),
    COUNT(D_rainfall_concentration)

FROM vw_agricultural_rainfall_indicators

UNION ALL

SELECT

    'E',

    COUNT(*),
    COUNT(actual_E_rainfall_mm),
    COUNT(E_anomaly_mm),
    COUNT(E_deficit_mm),
    COUNT(E_positive_anomaly_mm),
    COUNT(E_longest_dry_spell),
    COUNT(E_rx5day_mm),
    COUNT(E_rainfall_concentration)

FROM vw_agricultural_rainfall_indicators;

-- ============================================================
-- 48.7 - Investigate missing rainfall concentration
-- ============================================================

SELECT

    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code,

    E_duration_days,

    actual_E_rainfall_mm,
    expected_E_rainfall_mm,

    E_anomaly_mm,
    E_deficit_mm,
    E_positive_anomaly_mm,

    E_longest_dry_spell,
    E_rx5day_mm,
    E_rainfall_concentration,

    actual_yield_kg_ha,
    expected_yield_kg_ha,
    yield_anomaly_pct

FROM vw_agricultural_rainfall_indicators

WHERE E_rainfall_concentration IS NULL;

-- Validation finding:
-- Patagones, campaign 2010/11, recorded zero rainfall
-- during the entire 10-day E period.
--
-- The rainfall concentration index is mathematically
-- undefined when total rainfall equals zero.
--
-- The NULL value is retained intentionally.
-- The observation remains available for analyses
-- involving other valid indicators.
-- ============================================================
-- 48.8 - Determine statistical sample availability
-- ============================================================

SELECT

    COUNT(*) AS total_observations,

    COUNT(actual_yield_kg_ha)
        AS valid_actual_yields,

    COUNT(yield_anomaly_pct)
        AS valid_yield_anomalies,

    COUNT(olympic_yield_anomaly_pct)
        AS valid_olympic_yield_anomalies,

    SUM(
        CASE
            WHEN yield_anomaly_pct IS NOT NULL
            AND growing_season_deficit_mm IS NOT NULL
            THEN 1 ELSE 0
        END
    ) AS valid_growing_season_deficit_sample,

    SUM(
        CASE
            WHEN yield_anomaly_pct IS NOT NULL
            AND D_deficit_mm IS NOT NULL
            THEN 1 ELSE 0
        END
    ) AS valid_D_deficit_sample,

    SUM(
        CASE
            WHEN yield_anomaly_pct IS NOT NULL
            AND E_deficit_mm IS NOT NULL
            THEN 1 ELSE 0
        END
    ) AS valid_E_deficit_sample,

    SUM(
        CASE
            WHEN yield_anomaly_pct IS NOT NULL
            AND E_rainfall_concentration IS NOT NULL
            THEN 1 ELSE 0
        END
    ) AS valid_E_concentration_sample

FROM vw_agricultural_rainfall_indicators;


-- ============================================================
-- 48.9 - Historical benchmark availability by campaign
-- ============================================================

SELECT

    campania,

    COUNT(*) AS total_observations,

    COUNT(expected_yield_kg_ha)
        AS valid_expected_yields,

    COUNT(*) - COUNT(expected_yield_kg_ha)
        AS missing_expected_yields,

    ROUND(
        100.0 * COUNT(expected_yield_kg_ha)
        / COUNT(*),
        2
    ) AS benchmark_coverage_pct,

    ROUND(
        AVG(actual_yield_kg_ha),
        2
    ) AS mean_actual_yield_kg_ha,

    ROUND(
        AVG(
            CASE
                WHEN expected_yield_kg_ha IS NOT NULL
                THEN actual_yield_kg_ha
            END
        ),
        2
    ) AS mean_included_yield_kg_ha,

    ROUND(
        AVG(
            CASE
                WHEN expected_yield_kg_ha IS NULL
                THEN actual_yield_kg_ha
            END
        ),
        2
    ) AS mean_excluded_yield_kg_ha

FROM vw_agricultural_rainfall_indicators

GROUP BY campania

ORDER BY campania;


-- ============================================================
-- 48.10 - Historical benchmark availability by municipality
-- ============================================================

SELECT

    municipio_id,
    municipio_nombre,
    ora_calendar_code,

    COUNT(*) AS total_observations,

    COUNT(expected_yield_kg_ha)
        AS valid_expected_yields,

    COUNT(*) - COUNT(expected_yield_kg_ha)
        AS missing_expected_yields,

    ROUND(
        100.0 * COUNT(expected_yield_kg_ha)
        / COUNT(*),
        2
    ) AS benchmark_coverage_pct,

    ROUND(
        AVG(actual_yield_kg_ha),
        2
    ) AS mean_actual_yield_kg_ha,

    ROUND(
        AVG(
            CASE
                WHEN expected_yield_kg_ha IS NOT NULL
                THEN actual_yield_kg_ha
            END
        ),
        2
    ) AS mean_included_yield_kg_ha,

    ROUND(
        AVG(
            CASE
                WHEN expected_yield_kg_ha IS NULL
                THEN actual_yield_kg_ha
            END
        ),
        2
    ) AS mean_excluded_yield_kg_ha

FROM vw_agricultural_rainfall_indicators

GROUP BY
    municipio_id,
    municipio_nombre,
    ora_calendar_code

HAVING COUNT(*) - COUNT(expected_yield_kg_ha) > 0

ORDER BY
    missing_expected_yields DESC,
    municipio_nombre;