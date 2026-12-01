-- Q53.5 - Spearman rank correlation
-- Critical period E positive rainfall anomaly
-- Complete sample and positive-anomaly-only sample
-- Evaluation of hypothesis H4
-- Average ranks for tied observations

WITH indicator_data AS (
    SELECT
        'Harvested area ratio (%)' AS outcome,
        E_positive_anomaly_mm AS x,
        harvested_area_ratio_pct AS y
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Production per planted ha',
        E_positive_anomaly_mm,
        production_per_planted_ha
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Yield anomaly (%)',
        E_positive_anomaly_mm,
        yield_anomaly_pct
    FROM statistical_analysis
),

sample_data AS (
    SELECT
        'All observations' AS sample_group,
        outcome,
        x,
        y
    FROM indicator_data
    WHERE x IS NOT NULL
      AND y IS NOT NULL

    UNION ALL

    SELECT
        'Positive anomaly only',
        outcome,
        x,
        y
    FROM indicator_data
    WHERE x > 0
      AND y IS NOT NULL
),

ranked_data AS (
    SELECT
        sample_group,
        outcome,
        x,
        y,

        RANK() OVER (
            PARTITION BY sample_group, outcome
            ORDER BY x
        )
        + (
            COUNT(*) OVER (
                PARTITION BY sample_group, outcome, x
            ) - 1
        ) / 2.0 AS rank_x,

        RANK() OVER (
            PARTITION BY sample_group, outcome
            ORDER BY y
        )
        + (
            COUNT(*) OVER (
                PARTITION BY sample_group, outcome, y
            ) - 1
        ) / 2.0 AS rank_y

    FROM sample_data
),

means AS (
    SELECT
        sample_group,
        outcome,
        AVG(x) AS mean_x,
        AVG(y) AS mean_y,
        AVG(rank_x) AS mean_rank_x,
        AVG(rank_y) AS mean_rank_y
    FROM ranked_data
    GROUP BY sample_group, outcome
),

deviations AS (
    SELECT
        r.sample_group,
        r.outcome,
        r.x,
        r.y,

        r.x - m.mean_x AS dx,
        r.y - m.mean_y AS dy,

        r.rank_x - m.mean_rank_x AS drx,
        r.rank_y - m.mean_rank_y AS dry

    FROM ranked_data AS r
    JOIN means AS m
        ON r.sample_group = m.sample_group
       AND r.outcome = m.outcome
)

SELECT
    sample_group,
    outcome,

    COUNT(*) AS observations,

    COUNT(DISTINCT x) AS unique_anomaly_values,

    COUNT(DISTINCT y) AS unique_outcome_values,

    ROUND(AVG(x), 2) AS mean_positive_anomaly_mm,

    ROUND(AVG(y), 2) AS mean_outcome,

    ROUND(
        SUM(dx * dy) /
        NULLIF(
            SQRT(SUM(dx * dx) * SUM(dy * dy)),
            0
        ),
        4
    ) AS pearson_r,

    ROUND(
        SUM(drx * dry) /
        NULLIF(
            SQRT(SUM(drx * drx) * SUM(dry * dry)),
            0
        ),
        4
    ) AS spearman_rho

FROM deviations
GROUP BY sample_group, outcome
ORDER BY sample_group, outcome;

-- RESULTS
-- Complete sample: 878 observations
--
-- Harvested area ratio:
-- Pearson:  -0.0613
-- Spearman: +0.0325
--
-- Production per planted hectare:
-- Pearson:  -0.1519
-- Spearman: -0.0861
--
-- Yield anomaly:
-- Pearson:  -0.0307
-- Spearman: -0.0129
--
-- Positive-anomaly-only sample:
-- Observations: 252
-- Mean positive anomaly: 38.05 mm
--
-- Harvested area ratio:
-- Pearson:  -0.1916
-- Spearman: -0.3111
--
-- Production per planted hectare:
-- Pearson:  -0.2357
-- Spearman: -0.1263
--
-- Yield anomaly:
-- Pearson:  -0.0389
-- Spearman: +0.1448
--
-- INTERPRETATION
-- Harvested area ratio shows a stronger
-- negative Spearman association within
-- positive rainfall anomaly conditions.
--
-- Production per planted hectare shows
-- negative associations under both methods.
--
-- Conventional yield anomaly does not show
-- a consistent correlation direction.
--
-- Preliminary evidence is partially
-- consistent with hypothesis H4.
--
-- Retain all three agricultural outcomes
-- for subsequent regression analysis.
--
-- Positive rainfall anomalies do not
-- necessarily indicate waterlogging.
--
-- Correlations do not establish causality.