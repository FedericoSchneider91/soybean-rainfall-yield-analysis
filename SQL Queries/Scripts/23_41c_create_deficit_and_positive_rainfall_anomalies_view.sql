-- ============================================================
-- - Create deficit and positive rainfall anomalies view
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Store signed rainfall anomalies and their separated
-- deficit and positive anomaly magnitudes.
--
-- Analytical periods:
-- 1. Growing season
-- 2. Critical period D
-- 3. Critical period E
--
-- Expected records: 1010
-- Unit of measurement: mm
-- ============================================================

DROP VIEW IF EXISTS vw_deficit_positive_rainfall_anomalies;

CREATE VIEW vw_deficit_positive_rainfall_anomalies AS

SELECT
    *,

    -- Growing season

    MAX(0, -growing_season_anomaly_mm)
        AS growing_season_deficit_mm,

    MAX(0, growing_season_anomaly_mm)
        AS growing_season_positive_anomaly_mm,

    -- Critical period D

    MAX(0, -D_anomaly_mm)
        AS D_deficit_mm,

    MAX(0, D_anomaly_mm)
        AS D_positive_anomaly_mm,

    -- Critical period E

    MAX(0, -E_anomaly_mm)
        AS E_deficit_mm,

    MAX(0, E_anomaly_mm)
        AS E_positive_anomaly_mm

FROM vw_signed_rainfall_anomalies;

SELECT COUNT(*) AS total_records
FROM vw_deficit_positive_rainfall_anomalies;