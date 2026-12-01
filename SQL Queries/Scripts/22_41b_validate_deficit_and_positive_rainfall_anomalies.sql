-- 41b_validate_deficit_and_positive_rainfall_anomalies.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Validate the separation of signed rainfall anomalies
-- into deficit and positive anomaly magnitudes.
--
-- Expected records: 1010 per analytical period
-- Expected validation errors: 0
-- ============================================================

-- STEP 41b.1 - Calculate separated anomalies

WITH separated_anomalies AS (

    SELECT
        municipio_id,
        campania,
        'Growing season' AS analytical_period,
        growing_season_anomaly_mm AS signed_anomaly_mm,
        MAX(0, -growing_season_anomaly_mm) AS deficit_mm,
        MAX(0, growing_season_anomaly_mm) AS positive_anomaly_mm

    FROM vw_signed_rainfall_anomalies

    UNION ALL

    SELECT
        municipio_id,
        campania,
        'D',
        D_anomaly_mm,
        MAX(0, -D_anomaly_mm),
        MAX(0, D_anomaly_mm)

    FROM vw_signed_rainfall_anomalies

    UNION ALL

    SELECT
        municipio_id,
        campania,
        'E',
        E_anomaly_mm,
        MAX(0, -E_anomaly_mm),
        MAX(0, E_anomaly_mm)

    FROM vw_signed_rainfall_anomalies

)

-- STEP 41b.2 - Validate separated anomalies

SELECT
    analytical_period,

    COUNT(*) AS total_records,

    SUM(
        CASE
            WHEN signed_anomaly_mm IS NULL
              OR deficit_mm IS NULL
              OR positive_anomaly_mm IS NULL
            THEN 1 ELSE 0
        END
    ) AS missing_values,

    SUM(
        CASE
            WHEN deficit_mm < 0
              OR positive_anomaly_mm < 0
            THEN 1 ELSE 0
        END
    ) AS negative_values,

    SUM(
        CASE
            WHEN deficit_mm > 0
             AND positive_anomaly_mm > 0
            THEN 1 ELSE 0
        END
    ) AS simultaneous_anomalies,

    SUM(
        CASE
            WHEN ABS(
                signed_anomaly_mm
                - (positive_anomaly_mm - deficit_mm)
            ) > 0.000001
            THEN 1 ELSE 0
        END
    ) AS reconstruction_errors,

    SUM(
        CASE
            WHEN deficit_mm > 0
            THEN 1 ELSE 0
        END
    ) AS deficit_records,

    SUM(
        CASE
            WHEN positive_anomaly_mm > 0
            THEN 1 ELSE 0
        END
    ) AS positive_anomaly_records,

    SUM(
        CASE
            WHEN signed_anomaly_mm = 0
            THEN 1 ELSE 0
        END
    ) AS zero_anomaly_records

FROM separated_anomalies

GROUP BY analytical_period

ORDER BY
    CASE analytical_period
        WHEN 'Growing season' THEN 1
        WHEN 'D' THEN 2
        WHEN 'E' THEN 3
    END;