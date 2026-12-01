-- QC03 - Rainfall benchmarks and indicators

-- CHECK 1: Study-period daily rainfall coverage

WITH daily_validation AS (
    SELECT
        c.municipio_id,
        c.campania,
        c.ora_calendar_code,
        c.crop_duration_days,
        c.N_duration_days,
        c.D_duration_days,
        c.E_duration_days,

        COUNT(r.fecha) AS observed_days,
        COUNT(DISTINCT r.fecha) AS unique_days,

        SUM(CASE
            WHEN r.rainfall_period = 'N'
            THEN 1 ELSE 0
        END) AS observed_N_days,

        SUM(CASE
            WHEN r.rainfall_period = 'D'
            THEN 1 ELSE 0
        END) AS observed_D_days,

        SUM(CASE
            WHEN r.rainfall_period = 'E'
            THEN 1 ELSE 0
        END) AS observed_E_days,

        SUM(CASE
            WHEN r.fecha IS NOT NULL
             AND r.precipitacion_mm IS NULL
            THEN 1 ELSE 0
        END) AS null_rainfall_values,

        SUM(CASE
            WHEN r.precipitacion_mm < 0
            THEN 1 ELSE 0
        END) AS negative_rainfall_values

    FROM vw_non_overlapping_calendars AS c

    LEFT JOIN vw_non_overlapping_daily_rainfall AS r
        ON c.municipio_id = r.municipio_id
        AND c.campania = r.campania

    GROUP BY
        c.municipio_id,
        c.campania,
        c.ora_calendar_code
)

SELECT
    ora_calendar_code,
    COUNT(*) AS calendar_records,
    SUM(crop_duration_days) AS expected_days,
    SUM(observed_days) AS observed_days,

    SUM(crop_duration_days - unique_days)
        AS missing_days,

    SUM(observed_days - unique_days)
        AS duplicate_days,

    SUM(null_rainfall_values)
        AS null_rainfall_values,

    SUM(negative_rainfall_values)
        AS negative_rainfall_values,

    SUM(CASE
        WHEN observed_N_days <> N_duration_days
        THEN 1 ELSE 0
    END) AS N_duration_mismatches,

    SUM(CASE
        WHEN observed_D_days <> D_duration_days
        THEN 1 ELSE 0
    END) AS D_duration_mismatches,

    SUM(CASE
        WHEN observed_E_days <> E_duration_days
        THEN 1 ELSE 0
    END) AS E_duration_mismatches

FROM daily_validation
GROUP BY ora_calendar_code
ORDER BY ora_calendar_code;

-- CHECK 2: Historical rainfall coverage

SELECT
    ora_calendar_code,
    COUNT(*) AS historical_calendar_records,
    SUM(expected_days) AS expected_days,
    SUM(observed_days) AS observed_days,

    SUM(expected_days - unique_days)
        AS missing_days,

    SUM(observed_days - unique_days)
        AS duplicate_days,

    SUM(unique_days - valid_days)
        AS invalid_rainfall_days,

    SUM(complete_historical_season)
        AS complete_historical_seasons,

    COUNT(*) - SUM(complete_historical_season)
        AS incomplete_historical_seasons,

    ROUND(
        100.0 * SUM(complete_historical_season)
        / COUNT(*), 2
    ) AS complete_seasons_pct,

    SUM(CASE
        WHEN complete_historical_season = 1
         AND (
             historical_N_rainfall_mm IS NULL
             OR historical_D_rainfall_mm IS NULL
             OR historical_E_rainfall_mm IS NULL
             OR ABS(
                 historical_C_rainfall_mm
                 - historical_N_rainfall_mm
                 - historical_D_rainfall_mm
                 - historical_E_rainfall_mm
             ) > 0.000001
         )
        THEN 1 ELSE 0
    END) AS rainfall_sum_mismatches

FROM vw_non_overlapping_historical_rainfall
GROUP BY ora_calendar_code
ORDER BY ora_calendar_code;

-- CHECK 3: Historical rainfall benchmarks

SELECT
    ora_calendar_code,
    COUNT(*) AS benchmark_records,
    COUNT(DISTINCT municipio_id) AS municipalities,

    COUNT(*) - COUNT(DISTINCT municipio_id)
        AS duplicate_records,

    MIN(historical_complete_seasons)
        AS min_historical_seasons,

    MAX(historical_complete_seasons)
        AS max_historical_seasons,

    SUM(CASE
        WHEN expected_C_rainfall_mm IS NULL
          OR expected_N_rainfall_mm IS NULL
          OR expected_D_rainfall_mm IS NULL
          OR expected_E_rainfall_mm IS NULL
        THEN 1 ELSE 0
    END) AS missing_benchmarks,

    SUM(CASE
        WHEN expected_C_rainfall_mm <= 0
          OR expected_N_rainfall_mm <= 0
          OR expected_D_rainfall_mm <= 0
          OR expected_E_rainfall_mm <= 0
        THEN 1 ELSE 0
    END) AS non_positive_benchmarks,

    SUM(CASE
        WHEN ABS(
            expected_C_rainfall_mm
            - expected_N_rainfall_mm
            - expected_D_rainfall_mm
            - expected_E_rainfall_mm
        ) > 0.000001
        THEN 1 ELSE 0
    END) AS rainfall_sum_mismatches,

    ROUND(AVG(expected_C_rainfall_mm), 2)
        AS mean_expected_C_mm,

    ROUND(AVG(expected_N_rainfall_mm), 2)
        AS mean_expected_N_mm,

    ROUND(AVG(expected_D_rainfall_mm), 2)
        AS mean_expected_D_mm,

    ROUND(AVG(expected_E_rainfall_mm), 2)
        AS mean_expected_E_mm

FROM vw_non_overlapping_rainfall_benchmarks
GROUP BY ora_calendar_code
ORDER BY ora_calendar_code;