-- P18.10 - Create integrated regression dataset
-- First-season soybean - Buenos Aires Province
-- Campaigns: 2010/11 to 2019/20
-- Non-overlapping rainfall periods C, N, D and E

CREATE VIEW vw_non_overlapping_regression_dataset AS

SELECT

    -- Identification

    a.municipio_id,
    a.municipio_nombre,
    a.campania,
    a.cultivo,
    a.ora_calendar_code,

    -- Agricultural performance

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
    a.calculated_reported_yield_difference,

    -- Historical rainfall coverage

    r.historical_complete_seasons,

    -- Complete crop cycle (C)

    r.actual_C_rainfall_mm,
    r.expected_C_rainfall_mm,
    r.C_anomaly_mm,
    r.C_anomaly_pct,
    r.C_deficit_mm,
    r.C_positive_anomaly_mm,

    d.C_longest_dry_spell,
    d.C_rx5day_mm,
    d.C_rainfall_concentration,
    d.C_duration_days,

    -- Period N

    r.actual_N_rainfall_mm,
    r.expected_N_rainfall_mm,
    r.N_anomaly_mm,
    r.N_anomaly_pct,
    r.N_deficit_mm,
    r.N_positive_anomaly_mm,

    d.N_longest_dry_spell,
    d.N_rx5day_mm,
    d.N_rainfall_concentration,
    d.N_duration_days,

    -- Period D

    r.actual_D_rainfall_mm,
    r.expected_D_rainfall_mm,
    r.D_anomaly_mm,
    r.D_anomaly_pct,
    r.D_deficit_mm,
    r.D_positive_anomaly_mm,

    d.D_longest_dry_spell,
    d.D_rx5day_mm,
    d.D_rainfall_concentration,
    d.D_duration_days,

    -- Period E

    r.actual_E_rainfall_mm,
    r.expected_E_rainfall_mm,
    r.E_anomaly_mm,
    r.E_anomaly_pct,
    r.E_deficit_mm,
    r.E_positive_anomaly_mm,

    d.E_longest_dry_spell,
    d.E_rx5day_mm,
    d.E_rainfall_concentration,
    d.E_duration_days

FROM vw_regression_dataset AS a

LEFT JOIN vw_non_overlapping_rainfall_anomalies AS r
    ON a.municipio_id = r.municipio_id
    AND a.campania = r.campania
    AND a.ora_calendar_code = r.ora_calendar_code

LEFT JOIN vw_non_overlapping_rainfall_distribution AS d
    ON a.municipio_id = d.municipio_id
    AND a.campania = d.campania
    AND a.ora_calendar_code = d.ora_calendar_code;