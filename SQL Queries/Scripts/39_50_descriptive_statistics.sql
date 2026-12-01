    ROUND(mean_value, 2)
        AS mean,
    ROUND(sample_variance, 4)
        AS variance,
    ROUND(SQRT(sample_variance), 4)
        AS standard_deviation
FROM statistics
ORDER BY indicator;
-- ============================================================
-- 50.5.2 - Growing season rainfall variance
--          and standard deviation
-- ============================================================
WITH dataset AS MATERIALIZED (
    SELECT
        actual_growing_season_rainfall_mm,
        expected_growing_season_rainfall_mm,
        growing_season_anomaly_mm,
        growing_season_anomaly_pct,
        growing_season_deficit_mm,
        growing_season_positive_anomaly_mm,
        growing_season_longest_dry_spell,
        growing_season_rx5day_mm,
        growing_season_rainfall_concentration,
        growing_season_duration_days
    FROM statistical_analysis
),
indicators AS (
    SELECT
        'Actual rainfall (mm)' AS indicator,
        actual_growing_season_rainfall_mm AS value
    FROM dataset
    UNION ALL
    SELECT
        'Expected rainfall (mm)',
        expected_growing_season_rainfall_mm
    FROM dataset
    UNION ALL
    SELECT
        'Signed rainfall anomaly (mm)',
        growing_season_anomaly_mm
    FROM dataset
    UNION ALL
    SELECT
        'Signed rainfall anomaly (%)',
        growing_season_anomaly_pct
    FROM dataset
    UNION ALL
    SELECT
        'Rainfall deficit (mm)',
        growing_season_deficit_mm
    FROM dataset
    UNION ALL
    SELECT
        'Positive rainfall anomaly (mm)',
        growing_season_positive_anomaly_mm
    FROM dataset
    UNION ALL
    SELECT
        'Longest dry spell (days)',
        growing_season_longest_dry_spell
    FROM dataset
    UNION ALL
    SELECT
        'Maximum five-day rainfall (mm)',
        growing_season_rx5day_mm
    FROM dataset
    UNION ALL
    SELECT
        'Rainfall concentration index',
        growing_season_rainfall_concentration
    FROM dataset
    UNION ALL
    SELECT
        'Period duration (days)',
        growing_season_duration_days
    FROM dataset
),
statistics AS (
    SELECT
        indicator,
        COUNT(value) AS observations,
        AVG(value) AS mean_value,
        (
            SUM(1.0 * value * value)
            - 1.0 * SUM(value) * SUM(value)
              / NULLIF(COUNT(value), 0)
        )
        / NULLIF(COUNT(value) - 1, 0)
            AS sample_variance
    FROM indicators
    GROUP BY indicator
)
SELECT
    indicator,
    observations,
    ROUND(mean_value, 6)
        AS mean,
    ROUND(sample_variance, 8)
        AS variance,
    ROUND(SQRT(sample_variance), 6)
        AS standard_deviation
FROM statistics
ORDER BY indicator;

-- ============================================================
-- 50.5.3 - Critical period D rainfall variance
--          and standard deviation
-- ============================================================

WITH indicators AS (

    SELECT
        'Actual rainfall (mm)' AS indicator,
        actual_D_rainfall_mm AS value
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Expected rainfall (mm)',
        expected_D_rainfall_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Signed rainfall anomaly (mm)',
        D_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Signed rainfall anomaly (%)',
        D_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Rainfall deficit (mm)',
        D_deficit_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Positive rainfall anomaly (mm)',
        D_positive_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Longest dry spell (days)',
        D_longest_dry_spell
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Maximum five-day rainfall (mm)',
        D_rx5day_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Rainfall concentration index',
        D_rainfall_concentration
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Period duration (days)',
        D_duration_days
    FROM statistical_analysis

),

statistics AS (

    SELECT
        indicator,

        COUNT(value) AS observations,

        AVG(value) AS mean_value,

        (
            SUM(1.0 * value * value)
            - 1.0 * SUM(value) * SUM(value)
              / NULLIF(COUNT(value), 0)
        )
        / NULLIF(COUNT(value) - 1, 0)
            AS sample_variance

    FROM indicators

    GROUP BY indicator

)

SELECT
    indicator,

    observations,

    ROUND(mean_value, 6)
        AS mean,

    ROUND(sample_variance, 8)
        AS variance,

    ROUND(SQRT(sample_variance), 6)
        AS standard_deviation

FROM statistics

ORDER BY indicator;