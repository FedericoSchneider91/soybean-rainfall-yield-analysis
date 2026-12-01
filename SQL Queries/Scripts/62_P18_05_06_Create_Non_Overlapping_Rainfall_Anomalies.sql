-- P18.5.6 and P18.6
-- Calculate actual rainfall and rainfall anomalies
-- Non-overlapping agricultural periods
-- Study campaigns: 2010/11 to 2019/20

CREATE VIEW vw_non_overlapping_rainfall_anomalies AS

WITH actual_rainfall AS (

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,

        SUM(precipitacion_mm)
            AS actual_C_rainfall_mm,

        SUM(CASE
            WHEN rainfall_period = 'N'
            THEN precipitacion_mm
        END) AS actual_N_rainfall_mm,

        SUM(CASE
            WHEN rainfall_period = 'D'
            THEN precipitacion_mm
        END) AS actual_D_rainfall_mm,

        SUM(CASE
            WHEN rainfall_period = 'E'
            THEN precipitacion_mm
        END) AS actual_E_rainfall_mm

    FROM vw_non_overlapping_daily_rainfall

    GROUP BY
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code

),

rainfall_comparison AS (

    SELECT
        a.*,

        h.historical_complete_seasons,

        h.expected_C_rainfall_mm,
        h.expected_N_rainfall_mm,
        h.expected_D_rainfall_mm,
        h.expected_E_rainfall_mm

    FROM actual_rainfall AS a

    INNER JOIN vw_non_overlapping_rainfall_benchmarks AS h
        ON a.municipio_id = h.municipio_id

),

signed_anomalies AS (

    SELECT
        *,

        actual_C_rainfall_mm - expected_C_rainfall_mm
            AS C_anomaly_mm,

        actual_N_rainfall_mm - expected_N_rainfall_mm
            AS N_anomaly_mm,

        actual_D_rainfall_mm - expected_D_rainfall_mm
            AS D_anomaly_mm,

        actual_E_rainfall_mm - expected_E_rainfall_mm
            AS E_anomaly_mm

    FROM rainfall_comparison

)

SELECT
    *,

    -- Complete crop cycle

    100.0 * C_anomaly_mm
        / NULLIF(expected_C_rainfall_mm, 0)
        AS C_anomaly_pct,

    MAX(0, -C_anomaly_mm)
        AS C_deficit_mm,

    MAX(0, C_anomaly_mm)
        AS C_positive_anomaly_mm,

    -- Period N

    100.0 * N_anomaly_mm
        / NULLIF(expected_N_rainfall_mm, 0)
        AS N_anomaly_pct,

    MAX(0, -N_anomaly_mm)
        AS N_deficit_mm,

    MAX(0, N_anomaly_mm)
        AS N_positive_anomaly_mm,

    -- Period D

    100.0 * D_anomaly_mm
        / NULLIF(expected_D_rainfall_mm, 0)
        AS D_anomaly_pct,

    MAX(0, -D_anomaly_mm)
        AS D_deficit_mm,

    MAX(0, D_anomaly_mm)
        AS D_positive_anomaly_mm,

    -- Period E

    100.0 * E_anomaly_mm
        / NULLIF(expected_E_rainfall_mm, 0)
        AS E_anomaly_pct,

    MAX(0, -E_anomaly_mm)
        AS E_deficit_mm,

    MAX(0, E_anomaly_mm)
        AS E_positive_anomaly_mm

FROM signed_anomalies;