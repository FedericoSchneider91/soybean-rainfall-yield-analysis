-- Q52.6 - Pearson correlation
-- Critical period E positive rainfall anomaly
-- Comparison of three agricultural outcomes

WITH outcome_data AS (
    SELECT
        'Yield anomaly (%)' AS outcome,
        E_positive_anomaly_mm AS x,
        yield_anomaly_pct AS y
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Harvested area ratio (%)' AS outcome,
        E_positive_anomaly_mm AS x,
        harvested_area_ratio_pct AS y
    FROM statistical_analysis

    UNION ALL

    SELECT
        'Production per planted ha' AS outcome,
        E_positive_anomaly_mm AS x,
        production_per_planted_ha AS y
    FROM statistical_analysis
),

valid_data AS (
    SELECT
        outcome,
        x,
        y
    FROM outcome_data
    WHERE x IS NOT NULL
      AND y IS NOT NULL
),

analysis_groups AS (
    SELECT
        outcome,
        'All observations' AS sample_group,
        x,
        y
    FROM valid_data

    UNION ALL

    SELECT
        outcome,
        'Positive anomaly only' AS sample_group,
        x,
        y
    FROM valid_data
    WHERE x > 0
),

means AS (
    SELECT
        outcome,
        sample_group,
        AVG(x) AS mean_x,
        AVG(y) AS mean_y
    FROM analysis_groups
    GROUP BY outcome, sample_group
),

deviations AS (
    SELECT
        a.outcome,
        a.sample_group,
        a.x,
        a.y,
        a.x - m.mean_x AS dx,
        a.y - m.mean_y AS dy
    FROM analysis_groups AS a
    JOIN means AS m
        ON a.outcome = m.outcome
       AND a.sample_group = m.sample_group
)

SELECT
    outcome,
    sample_group,
    COUNT(*) AS observations,

    ROUND(AVG(x), 2) AS mean_positive_anomaly_mm,

    ROUND(AVG(y), 2) AS mean_outcome,

    ROUND(
        SUM(dx * dy) /
        NULLIF(
            SQRT(
                SUM(dx * dx) *
                SUM(dy * dy)
            ),
            0
        ),
        4
    ) AS pearson_r

FROM deviations
GROUP BY outcome, sample_group
ORDER BY outcome, sample_group;

-- RESULTS
-- All observations (n = 878):
-- Harvested area ratio: r = -0.0613
-- Production per planted ha: r = -0.1519
-- Yield anomaly: r = -0.0307
--
-- Positive anomaly only (n = 252):
-- Harvested area ratio: r = -0.1916
-- Production per planted ha: r = -0.2357
-- Yield anomaly: r = -0.0389
--
-- INTERPRETATION
-- Positive rainfall anomalies during E show
-- weak or very weak negative associations
-- with agricultural outcomes.
--
-- Production per planted hectare shows
-- the strongest negative association.
--
-- Preliminary evidence consistent with H4.
-- Further analysis of rainfall intensity
-- and concentration is required.
--
-- These associations do not establish causality.