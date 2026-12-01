-- P18.11 - Consolidated regression quality control
-- Simplified version without repeated CTE references

SELECT
    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id) AS municipalities,

    COUNT(DISTINCT campania) AS campaigns,

    COUNT(DISTINCT cultivo) AS crop_categories,

    COUNT(DISTINCT ora_calendar_code) AS ora_zones,

    COUNT(*) - COUNT(
        DISTINCT municipio_id || '|' || campania
    ) AS duplicate_records,

    -- Yield anomalies

    SUM(CASE
        WHEN yield_anomaly_pct IS NULL
        THEN 1 ELSE 0
    END) AS missing_yield_anomalies,

    SUM(CASE
        WHEN olympic_yield_anomaly_pct IS NULL
        THEN 1 ELSE 0
    END) AS missing_olympic_anomalies,

    -- Historical coverage

    SUM(CASE
        WHEN historical_complete_seasons IS NULL
          OR historical_complete_seasons <> 28
        THEN 1 ELSE 0
    END) AS invalid_historical_coverage,

    -- Rainfall completeness

    SUM(CASE
        WHEN actual_C_rainfall_mm IS NULL
          OR actual_N_rainfall_mm IS NULL
          OR actual_D_rainfall_mm IS NULL
          OR actual_E_rainfall_mm IS NULL
          OR expected_C_rainfall_mm IS NULL
          OR expected_N_rainfall_mm IS NULL
          OR expected_D_rainfall_mm IS NULL
          OR expected_E_rainfall_mm IS NULL
        THEN 1 ELSE 0
    END) AS missing_rainfall_records,

    -- Actual rainfall additivity

    SUM(CASE
        WHEN ABS(
            actual_C_rainfall_mm
            - actual_N_rainfall_mm
            - actual_D_rainfall_mm
            - actual_E_rainfall_mm
        ) > 0.000001
        THEN 1 ELSE 0
    END) AS actual_rainfall_mismatches,

    -- Expected rainfall additivity

    SUM(CASE
        WHEN ABS(
            expected_C_rainfall_mm
            - expected_N_rainfall_mm
            - expected_D_rainfall_mm
            - expected_E_rainfall_mm
        ) > 0.000001
        THEN 1 ELSE 0
    END) AS expected_rainfall_mismatches,

    -- Signed anomaly additivity

    SUM(CASE
        WHEN ABS(
            C_anomaly_mm
            - N_anomaly_mm
            - D_anomaly_mm
            - E_anomaly_mm
        ) > 0.000001
        THEN 1 ELSE 0
    END) AS anomaly_mismatches,

    -- Period durations

    SUM(CASE
        WHEN C_duration_days IS NULL
          OR N_duration_days IS NULL
          OR D_duration_days IS NULL
          OR E_duration_days IS NULL
          OR C_duration_days <>
             N_duration_days
             + D_duration_days
             + E_duration_days
        THEN 1 ELSE 0
    END) AS duration_mismatches,

    -- Longest dry spells

    SUM(CASE
        WHEN C_longest_dry_spell IS NULL
          OR N_longest_dry_spell IS NULL
          OR D_longest_dry_spell IS NULL
          OR E_longest_dry_spell IS NULL
          OR C_longest_dry_spell < MAX(
              N_longest_dry_spell,
              D_longest_dry_spell,
              E_longest_dry_spell
          )
        THEN 1 ELSE 0
    END) AS dry_spell_mismatches,

    -- Maximum five-day rainfall

    SUM(CASE
        WHEN C_rx5day_mm IS NULL
          OR N_rx5day_mm IS NULL
          OR D_rx5day_mm IS NULL
          OR E_rx5day_mm IS NULL
          OR C_rx5day_mm + 0.000001 < MAX(
              N_rx5day_mm,
              D_rx5day_mm,
              E_rx5day_mm
          )
        THEN 1 ELSE 0
    END) AS rx5day_mismatches,

    -- Rainfall concentration completeness

    SUM(CASE
        WHEN (actual_C_rainfall_mm > 0
              AND C_rainfall_concentration IS NULL)
          OR (actual_N_rainfall_mm > 0
              AND N_rainfall_concentration IS NULL)
          OR (actual_D_rainfall_mm > 0
              AND D_rainfall_concentration IS NULL)
          OR (actual_E_rainfall_mm > 0
              AND E_rainfall_concentration IS NULL)
        THEN 1 ELSE 0
    END) AS missing_concentration_values,

    -- Zero-rainfall periods

    SUM(CASE
        WHEN actual_C_rainfall_mm = 0
          OR actual_N_rainfall_mm = 0
          OR actual_D_rainfall_mm = 0
          OR actual_E_rainfall_mm = 0
        THEN 1 ELSE 0
    END) AS records_with_zero_rainfall

FROM vw_non_overlapping_regression_dataset;