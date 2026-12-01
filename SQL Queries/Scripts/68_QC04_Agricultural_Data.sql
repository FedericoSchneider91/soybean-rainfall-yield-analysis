-- QC04 - Agricultural data and yield benchmarks

-- CHECK 1: Agricultural data quality

SELECT
    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(*) - COUNT(
        DISTINCT municipio_id || '|' || campania
    ) AS duplicate_records,

    SUM(CASE
        WHEN planted_area_ha IS NULL
          OR harvested_area_ha IS NULL
          OR production_tonnes IS NULL
          OR reported_yield_kg_ha IS NULL
        THEN 1 ELSE 0
    END) AS missing_values,

    SUM(CASE
        WHEN planted_area_ha < 0
          OR harvested_area_ha < 0
          OR production_tonnes < 0
          OR reported_yield_kg_ha < 0
        THEN 1 ELSE 0
    END) AS negative_values,

    SUM(CASE
        WHEN harvested_area_ha > planted_area_ha
        THEN 1 ELSE 0
    END) AS invalid_harvested_area,

    SUM(CASE
        WHEN harvested_area_ha = 0
        THEN 1 ELSE 0
    END) AS zero_harvested_area,

    SUM(CASE
        WHEN reported_yield_kg_ha = 0
        THEN 1 ELSE 0
    END) AS zero_yield_records

FROM vw_agricultural_data_clean;

-- CHECK 2: Agricultural coverage

SELECT
    c.municipio_id,
    c.municipio_nombre,

    COUNT(*) AS expected_campaigns,

    COUNT(a.campania) AS available_campaigns,

    COUNT(*) - COUNT(a.campania)
        AS missing_campaigns

FROM vw_municipality_campaign_calendars c

LEFT JOIN vw_agricultural_data_clean a
    ON c.municipio_id = a.municipio_id
    AND c.campania = a.campania

GROUP BY
    c.municipio_id,
    c.municipio_nombre

HAVING COUNT(a.campania) < COUNT(*)

ORDER BY
    missing_campaigns DESC,
    c.municipio_nombre;
    
-- CHECK 3: Yield indicators and historical benchmarks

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

    SUM(CASE
        WHEN historical_campaigns_available < 5
        THEN 1 ELSE 0
    END) AS incomplete_historical_records,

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