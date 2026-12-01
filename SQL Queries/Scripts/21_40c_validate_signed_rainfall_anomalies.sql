-- Validate signed rainfall anomaly coverage

SELECT
    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT municipio_id || '_' || campania)
        AS unique_municipality_campaigns,

    COUNT(growing_season_anomaly_mm)
        AS valid_growing_season_anomalies,

    COUNT(D_anomaly_mm)
        AS valid_D_anomalies,

    COUNT(E_anomaly_mm)
        AS valid_E_anomalies

FROM vw_signed_rainfall_anomalies;