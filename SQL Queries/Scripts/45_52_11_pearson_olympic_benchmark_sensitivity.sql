-- Q52.11 - Pearson correlation
-- Conventional vs. Olympic yield benchmark
-- Sensitivity analysis using matched observations

WITH indicator_data AS (
    SELECT
        'C - Rainfall deficit' AS indicator,
        growing_season_deficit_mm AS x,
        yield_anomaly_pct AS y_standard,
        olympic_yield_anomaly_pct AS y_olympic
    FROM statistical_analysis

    UNION ALL

    SELECT 'C - Positive anomaly',
        growing_season_positive_anomaly_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'C - Signed anomaly (mm)',
        growing_season_anomaly_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'C - Signed anomaly (%)',
        growing_season_anomaly_pct,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'C - Longest dry spell',
        growing_season_longest_dry_spell,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'D - Rainfall deficit',
        D_deficit_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'D - Signed anomaly (mm)',
        D_anomaly_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'D - Signed anomaly (%)',
        D_anomaly_pct,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'D - Longest dry spell',
        D_longest_dry_spell,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'D - Rainfall concentration',
        D_rainfall_concentration,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'E - Positive anomaly',
        E_positive_anomaly_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'E - Signed anomaly (mm)',
        E_anomaly_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'E - Signed anomaly (%)',
        E_anomaly_pct,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'E - Maximum five-day rainfall',
        E_rx5day_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT 'E - Rainfall concentration',
        E_rainfall_concentration,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis
),

valid_data AS (
    SELECT *
    FROM indicator_data
    WHERE x IS NOT NULL
      AND y_standard IS NOT NULL
      AND y_olympic IS NOT NULL
),

means AS (
    SELECT
        indicator,
        AVG(x) AS mean_x,
        AVG(y_standard) AS mean_standard,
        AVG(y_olympic) AS mean_olympic
    FROM valid_data
    GROUP BY indicator
),

deviations AS (
    SELECT
        v.indicator,
        v.x - m.mean_x AS dx,
        v.y_standard - m.mean_standard AS dy_standard,
        v.y_olympic - m.mean_olympic AS dy_olympic
    FROM valid_data AS v
    JOIN means AS m
        ON v.indicator = m.indicator
),

correlations AS (
    SELECT
        indicator,
        COUNT(*) AS observations,

        SUM(dx * dy_standard) /
        NULLIF(
            SQRT(
                SUM(dx * dx) *
                SUM(dy_standard * dy_standard)
            ),
            0
        ) AS r_standard,

        SUM(dx * dy_olympic) /
        NULLIF(
            SQRT(
                SUM(dx * dx) *
                SUM(dy_olympic * dy_olympic)
            ),
            0
        ) AS r_olympic

    FROM deviations
    GROUP BY indicator
)

SELECT
    indicator,
    observations,

    ROUND(r_standard, 4) AS pearson_standard,

    ROUND(r_olympic, 4) AS pearson_olympic,

    ROUND(r_olympic - r_standard, 4)
        AS correlation_difference,

    ROUND(ABS(r_olympic - r_standard), 4)
        AS absolute_difference

FROM correlations
ORDER BY ABS(r_standard) DESC;

-- RESULTS
-- Rainfall indicators evaluated: 15
-- Indicators retaining correlation direction: 15
-- Directional consistency: 100%
--
-- Mean absolute correlation difference: 0.0267
-- Maximum absolute difference: 0.0626
-- Minimum absolute difference: 0.0013
--
-- Mean absolute difference by period:
-- C: 0.0210
-- D: 0.0497
-- E: 0.0094
--
-- Strongest indicator under both benchmarks:
-- Whole-cycle rainfall deficit
-- Standard Pearson r: -0.4508
-- Olympic Pearson r: -0.4355
--
-- INTERPRETATION
-- All rainfall indicators retain their
-- correlation direction under both benchmarks.
--
-- Whole-cycle rainfall deficit remains the
-- strongest individual linear association.
--
-- Period D indicators show greater sensitivity
-- to the expected-yield benchmark.
--
-- The conventional five-year benchmark remains
-- the primary analytical benchmark.
--
-- The Olympic benchmark is retained for
-- sensitivity analysis.
--
-- Robustness to benchmark selection does not
-- establish causality or predictive validity.


