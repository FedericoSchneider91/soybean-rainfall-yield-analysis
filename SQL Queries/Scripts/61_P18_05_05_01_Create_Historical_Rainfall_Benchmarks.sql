-- P18.5.5.1 - Create historical rainfall benchmarks
-- Historical campaigns: 1981/82 to 2008/09
-- Use the same complete historical seasons
-- for all four analytical periods
-- Preserve full numerical precision

CREATE VIEW vw_non_overlapping_rainfall_benchmarks AS

SELECT
    municipio_id,
    municipio_nombre,
    ora_calendar_code,

    COUNT(*) AS historical_complete_seasons,

    MIN(historical_campaign)
        AS first_historical_campaign,

    MAX(historical_campaign)
        AS last_historical_campaign,

    AVG(historical_C_rainfall_mm)
        AS expected_C_rainfall_mm,

    AVG(historical_N_rainfall_mm)
        AS expected_N_rainfall_mm,

    AVG(historical_D_rainfall_mm)
        AS expected_D_rainfall_mm,

    AVG(historical_E_rainfall_mm)
        AS expected_E_rainfall_mm

FROM vw_non_overlapping_historical_rainfall

WHERE complete_historical_season = 1

GROUP BY
    municipio_id,
    municipio_nombre,
    ora_calendar_code;