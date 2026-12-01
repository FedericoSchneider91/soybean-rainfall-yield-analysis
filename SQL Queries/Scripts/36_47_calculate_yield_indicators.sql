-- ============================================================
-- 47_calculate_yield_indicators.sql
--
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Calculate agricultural yield indicators and historical
-- yield benchmarks for first-season soybean.
--
-- Study campaigns: 2010/11-2019/20
-- Historical data: 2005/06-2019/20
-- Geographic scope: Buenos Aires Province
--
-- Historical benchmarks:
-- 1. Five-year rolling average
-- 2. Five-year Olympic average
-- ============================================================


-- ============================================================
-- 47.1 - Inspect historical agricultural data availability
-- ============================================================

SELECT
    TRIM(campania) AS campania,

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities

FROM estimaciones_agricolas_raw

WHERE LOWER(TRIM(cultivo)) = 'soja 1ra'

    AND TRIM(campania)
        BETWEEN '2005/06' AND '2019/20'

GROUP BY TRIM(campania)

ORDER BY TRIM(campania);


-- ============================================================
-- 47.2 - Inspect historical agricultural records
-- ============================================================

SELECT
    municipio_id,

    municipio_nombre,

    campania,

    superficie_sembrada,

    superficie_cosechada,

    produccion,

    rendimiento

FROM estimaciones_agricolas_raw

WHERE LOWER(TRIM(cultivo)) = 'soja 1ra'

    AND TRIM(campania)
        BETWEEN '2005/06' AND '2009/10'

ORDER BY
    municipio_nombre,
    campania

LIMIT 30;


-- ============================================================
-- 47.3 - Create agricultural yield indicators view
-- ============================================================

DROP VIEW IF EXISTS vw_agricultural_yield_indicators;

CREATE VIEW vw_agricultural_yield_indicators AS

WITH historical_data AS (

    SELECT

        -- Corrected municipality ID standardization
        -- Preserve the two-digit province code
        -- and standardize the municipality component

        SUBSTR(TRIM(municipio_id), 1, 2)
            || printf(
                '%04d',
                CAST(
                    SUBSTR(TRIM(municipio_id), 3)
                    AS INTEGER
                )
            ) AS municipio_id,

        TRIM(campania) AS campania,

        CAST(
            SUBSTR(TRIM(campania), 1, 4)
            AS INTEGER
        ) AS campaign_year,

        CAST(
            NULLIF(TRIM(superficie_cosechada), '')
            AS REAL
        ) AS harvested_area_ha,

        CAST(
            NULLIF(TRIM(produccion), '')
            AS REAL
        ) AS production_tonnes

    FROM estimaciones_agricolas_raw

    WHERE LOWER(TRIM(cultivo)) = 'soja 1ra'

        AND TRIM(campania)
            BETWEEN '2005/06' AND '2019/20'

        AND TRIM(superficie_cosechada) <> ''

        AND TRIM(produccion) <> ''

        AND TRIM(superficie_cosechada)
            NOT GLOB '*[^0-9.]*'

        AND TRIM(produccion)
            NOT GLOB '*[^0-9.]*'

),

-- Calculate valid historical yields

historical_yields AS (

    SELECT

        municipio_id,

        campania,

        campaign_year,

        1000.0 * production_tonnes
            / harvested_area_ha
            AS historical_yield_kg_ha

    FROM historical_data

    WHERE harvested_area_ha > 0

        AND production_tonnes >= 0

),

-- Calculate rolling historical benchmarks

historical_benchmarks AS (

    SELECT

        a.municipio_id,

        a.campania,

        COUNT(DISTINCT h.campania)
            AS historical_campaigns_available,

        -- Five-year rolling average

        CASE

            WHEN COUNT(h.campania) = 5

                AND COUNT(DISTINCT h.campania) = 5

            THEN AVG(h.historical_yield_kg_ha)

        END AS expected_yield_kg_ha,

        -- Five-year Olympic average
        -- Exclude the highest and lowest historical yields

        CASE

            WHEN COUNT(h.campania) = 5

                AND COUNT(DISTINCT h.campania) = 5

            THEN (

                SUM(h.historical_yield_kg_ha)

                - MAX(h.historical_yield_kg_ha)

                - MIN(h.historical_yield_kg_ha)

            ) / 3.0

        END AS olympic_expected_yield_kg_ha

    FROM vw_agricultural_data_clean a

    LEFT JOIN historical_yields h

        ON a.municipio_id = h.municipio_id

        AND h.campaign_year BETWEEN

            CAST(
                SUBSTR(a.campania, 1, 4)
                AS INTEGER
            ) - 5

            AND

            CAST(
                SUBSTR(a.campania, 1, 4)
                AS INTEGER
            ) - 1

    GROUP BY

        a.municipio_id,

        a.campania

),

-- Calculate current agricultural indicators

agricultural_indicators AS (

    SELECT

        a.*,

        -- Actual yield per harvested hectare

        1000.0 * a.production_tonnes

            / NULLIF(a.harvested_area_ha, 0)

            AS actual_yield_kg_ha,

        -- Production per planted hectare

        1000.0 * a.production_tonnes

            / NULLIF(a.planted_area_ha, 0)

            AS production_per_planted_ha,

        -- Percentage of planted area successfully harvested

        100.0 * a.harvested_area_ha

            / NULLIF(a.planted_area_ha, 0)

            AS harvested_area_ratio_pct,

        -- Historical benchmark availability

        h.historical_campaigns_available,

        h.expected_yield_kg_ha,

        h.olympic_expected_yield_kg_ha

    FROM vw_agricultural_data_clean a

    LEFT JOIN historical_benchmarks h

        ON a.municipio_id = h.municipio_id

        AND a.campania = h.campania

)

-- Calculate final yield indicators and anomalies

SELECT

    *,

    -- Absolute yield anomaly

    actual_yield_kg_ha

        - expected_yield_kg_ha

        AS yield_anomaly_kg_ha,

    -- Percentage yield anomaly

    100.0 * (

        actual_yield_kg_ha

        - expected_yield_kg_ha

    ) / NULLIF(expected_yield_kg_ha, 0)

        AS yield_anomaly_pct,

    -- Absolute Olympic yield anomaly

    actual_yield_kg_ha

        - olympic_expected_yield_kg_ha

        AS olympic_yield_anomaly_kg_ha,

    -- Percentage Olympic yield anomaly

    100.0 * (

        actual_yield_kg_ha

        - olympic_expected_yield_kg_ha

    ) / NULLIF(olympic_expected_yield_kg_ha, 0)

        AS olympic_yield_anomaly_pct,

    -- Difference between calculated and reported yield

    actual_yield_kg_ha

        - reported_yield_kg_ha

        AS calculated_reported_yield_difference

FROM agricultural_indicators;


-- ============================================================
-- 47.4 - Validate agricultural yield indicators
-- ============================================================

SELECT

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(*) - COUNT(
        DISTINCT municipio_id || '|' || campania
    ) AS duplicate_records,

    COUNT(actual_yield_kg_ha)
        AS valid_actual_yields,

    COUNT(expected_yield_kg_ha)
        AS valid_expected_yields,

    COUNT(olympic_expected_yield_kg_ha)
        AS valid_olympic_yields,

    SUM(
        CASE
            WHEN historical_campaigns_available < 5
            THEN 1 ELSE 0
        END
    ) AS incomplete_historical_records,

    COUNT(yield_anomaly_pct)
        AS valid_yield_anomalies,

    COUNT(olympic_yield_anomaly_pct)
        AS valid_olympic_yield_anomalies,

    ROUND(
        AVG(ABS(calculated_reported_yield_difference)),
        4
    ) AS mean_absolute_reported_yield_difference,

    ROUND(
        MAX(ABS(calculated_reported_yield_difference)),
        4
    ) AS maximum_reported_yield_difference

FROM vw_agricultural_yield_indicators;


-- ============================================================
-- 47.5 - Validate historical benchmark availability
-- ============================================================

SELECT

    historical_campaigns_available,

    COUNT(*) AS total_records,

    COUNT(expected_yield_kg_ha)
        AS valid_expected_yields,

    COUNT(olympic_expected_yield_kg_ha)
        AS valid_olympic_yields

FROM vw_agricultural_yield_indicators

GROUP BY historical_campaigns_available

ORDER BY historical_campaigns_available;


-- ============================================================
-- 47.6 - Identify observations without valid benchmarks
-- ============================================================

SELECT

    municipio_id,

    municipio_nombre,

    campania,

    historical_campaigns_available,

    ROUND(actual_yield_kg_ha, 2)
        AS actual_yield_kg_ha,

    expected_yield_kg_ha,

    olympic_expected_yield_kg_ha

FROM vw_agricultural_yield_indicators

WHERE expected_yield_kg_ha IS NULL

    OR olympic_expected_yield_kg_ha IS NULL

ORDER BY

    historical_campaigns_available,

    municipio_nombre,

    campania;


-- ============================================================
-- 47.7 - Inspect final agricultural yield indicators
-- ============================================================

SELECT

    municipio_id,

    municipio_nombre,

    campania,

    ROUND(actual_yield_kg_ha, 2)
        AS actual_yield_kg_ha,

    ROUND(production_per_planted_ha, 2)
        AS production_per_planted_ha,

    ROUND(harvested_area_ratio_pct, 2)
        AS harvested_area_ratio_pct,

    historical_campaigns_available,

    ROUND(expected_yield_kg_ha, 2)
        AS expected_yield_kg_ha,

    ROUND(olympic_expected_yield_kg_ha, 2)
        AS olympic_expected_yield_kg_ha,

    ROUND(yield_anomaly_kg_ha, 2)
        AS yield_anomaly_kg_ha,

    ROUND(yield_anomaly_pct, 2)
        AS yield_anomaly_pct,

    ROUND(olympic_yield_anomaly_kg_ha, 2)
        AS olympic_yield_anomaly_kg_ha,

    ROUND(olympic_yield_anomaly_pct, 2)
        AS olympic_yield_anomaly_pct

FROM vw_agricultural_yield_indicators

ORDER BY

    municipio_nombre,

    campania

LIMIT 30;


-- ============================================================
-- 47.8 - Validate benchmark calculations for Adolfo Alsina
-- ============================================================

SELECT

    municipio_id,

    municipio_nombre,

    campania,

    historical_campaigns_available,

    ROUND(actual_yield_kg_ha, 2)
        AS actual_yield_kg_ha,

    ROUND(expected_yield_kg_ha, 2)
        AS expected_yield_kg_ha,

    ROUND(olympic_expected_yield_kg_ha, 2)
        AS olympic_expected_yield_kg_ha,

    ROUND(yield_anomaly_pct, 2)
        AS yield_anomaly_pct,

    ROUND(olympic_yield_anomaly_pct, 2)
        AS olympic_yield_anomaly_pct

FROM vw_agricultural_yield_indicators

WHERE municipio_id = '060007'

ORDER BY campania;

-- ============================================================
-- 47.5 - Final agricultural yield indicators quality control
-- ============================================================

SELECT

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(*) - COUNT(
        DISTINCT municipio_id || '|' || campania
    ) AS duplicate_records,

    COUNT(actual_yield_kg_ha)
        AS valid_actual_yields,

    COUNT(expected_yield_kg_ha)
        AS valid_expected_yields,

    COUNT(olympic_expected_yield_kg_ha)
        AS valid_olympic_yields,

    SUM(
        CASE
            WHEN historical_campaigns_available < 5
            THEN 1 ELSE 0
        END
    ) AS incomplete_historical_records,

    COUNT(yield_anomaly_pct)
        AS valid_yield_anomalies,

    COUNT(olympic_yield_anomaly_pct)
        AS valid_olympic_yield_anomalies,

    ROUND(
        AVG(ABS(calculated_reported_yield_difference)),
        4
    ) AS mean_absolute_reported_yield_difference,

    ROUND(
        MAX(ABS(calculated_reported_yield_difference)),
        4
    ) AS maximum_reported_yield_difference

FROM vw_agricultural_yield_indicators;