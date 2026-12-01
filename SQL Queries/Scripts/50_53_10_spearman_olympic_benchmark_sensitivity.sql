-- Q53.10 - Spearman benchmark sensitivity
-- Standard vs. Olympic yield anomaly
-- Agricultural periods C, D and E
-- Matched observations across benchmarks
-- Average ranks for tied observations

WITH indicator_data AS (
    SELECT
        'C - Rainfall deficit' AS indicator,
        growing_season_deficit_mm AS x,
        yield_anomaly_pct AS y_standard,
        olympic_yield_anomaly_pct AS y_olympic
    FROM statistical_analysis

    UNION ALL

    SELECT
        'C - Positive anomaly',
        growing_season_positive_anomaly_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'C - Signed anomaly (%)',
        growing_season_anomaly_pct,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'C - Signed anomaly (mm)',
        growing_season_anomaly_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'C - Longest dry spell',
        growing_season_longest_dry_spell,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'D - Rainfall deficit',
        D_deficit_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'D - Signed anomaly (%)',
        D_anomaly_pct,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'D - Signed anomaly (mm)',
        D_anomaly_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'D - Longest dry spell',
        D_longest_dry_spell,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'D - Rainfall concentration',
        D_rainfall_concentration,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'E - Positive anomaly',
        E_positive_anomaly_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'E - Signed anomaly (%)',
        E_anomaly_pct,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'E - Signed anomaly (mm)',
        E_anomaly_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'E - Maximum five-day rainfall',
        E_rx5day_mm,
        yield_anomaly_pct,
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        'E - Rainfall concentration',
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

ranked_data AS (
    SELECT
        indicator,

        RANK() OVER (
            PARTITION BY indicator
            ORDER BY x
        )
        + (
            COUNT(*) OVER (
                PARTITION BY indicator, x
            ) - 1
        ) / 2.0 AS rank_x,

        RANK() OVER (
            PARTITION BY indicator
            ORDER BY y_standard
        )
        + (
            COUNT(*) OVER (
                PARTITION BY indicator, y_standard
            ) - 1
        ) / 2.0 AS rank_standard,

        RANK() OVER (
            PARTITION BY indicator
            ORDER BY y_olympic
        )
        + (
            COUNT(*) OVER (
                PARTITION BY indicator, y_olympic
            ) - 1
        ) / 2.0 AS rank_olympic

    FROM valid_data
),

means AS (
    SELECT
        indicator,
        AVG(rank_x) AS mean_rank_x,
        AVG(rank_standard) AS mean_rank_standard,
        AVG(rank_olympic) AS mean_rank_olympic
    FROM ranked_data
    GROUP BY indicator
),

deviations AS (
    SELECT
        r.indicator,

        r.rank_x - m.mean_rank_x AS dx,

        r.rank_standard
            - m.mean_rank_standard AS ds,

        r.rank_olympic
            - m.mean_rank_olympic AS do

    FROM ranked_data AS r
    JOIN means AS m
        ON r.indicator = m.indicator
),

correlations AS (
    SELECT
        indicator,

        COUNT(*) AS observations,

        SUM(dx * ds) /
        NULLIF(
            SQRT(SUM(dx * dx) * SUM(ds * ds)),
            0
        ) AS spearman_standard,

        SUM(dx * do) /
        NULLIF(
            SQRT(SUM(dx * dx) * SUM(do * do)),
            0
        ) AS spearman_olympic

    FROM deviations
    GROUP BY indicator
)

SELECT
    indicator,

    observations,

    ROUND(spearman_standard, 4)
        AS spearman_standard,

    ROUND(spearman_olympic, 4)
        AS spearman_olympic,

    ROUND(
        spearman_olympic - spearman_standard,
        4
    ) AS correlation_difference,

    ROUND(
        ABS(spearman_olympic - spearman_standard),
        4
    ) AS absolute_difference

FROM correlations

ORDER BY ABS(spearman_standard) DESC;

-- RESULTS
-- Rainfall indicators evaluated: 15
-- Consistent correlation directions: 15
-- Correlation direction reversals: 0
-- Mean absolute difference: approximately 0.0204
-- Maximum absolute difference: 0.0483
--
-- Main findings:
--
-- C signed anomaly (%):
-- Standard: +0.4413
-- Olympic:  +0.4376
--
-- C rainfall deficit:
-- Standard: -0.4067
-- Olympic:  -0.4168
--
-- D rainfall deficit:
-- Standard: -0.2569
-- Olympic:  -0.2186
--
-- D longest dry spell:
-- Standard: -0.2102
-- Olympic:  -0.2142
--
-- D rainfall concentration:
-- Standard: -0.1380
-- Olympic:  -0.0926
--
-- E maximum five-day rainfall:
-- Standard: -0.0356
-- Olympic:  -0.0840
--
-- INTERPRETATION
-- All rainfall indicators maintain their
-- correlation direction across benchmarks.
--
-- Whole-cycle rainfall associations remain
-- particularly consistent.
--
-- Several D-period indicators show greater
-- sensitivity to benchmark selection.
--
-- Both Pearson and Spearman sensitivity
-- analyses support the existing benchmark
-- methodology.
--
-- Retain the standard five-year expected
-- yield as the primary benchmark.
--
-- Retain the Olympic expected yield for
-- regression sensitivity analysis.
--
-- Benchmark robustness does not establish
-- causality or eliminate other sources
-- of statistical uncertainty.