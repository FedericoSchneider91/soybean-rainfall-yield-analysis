-- Q52.4 - Pearson correlation
-- Whole-cycle positive rainfall anomaly vs. yield anomaly

WITH valid_data AS (
    SELECT
        growing_season_positive_anomaly_mm AS x,
        yield_anomaly_pct AS y
    FROM statistical_analysis
    WHERE growing_season_positive_anomaly_mm IS NOT NULL
      AND yield_anomaly_pct IS NOT NULL
),

analysis_groups AS (
    SELECT
        'All observations' AS sample_group,
        x,
        y
    FROM valid_data

    UNION ALL

    SELECT
        'Positive anomaly only' AS sample_group,
        x,
        y
    FROM valid_data
    WHERE x > 0
),

means AS (
    SELECT
        sample_group,
        AVG(x) AS mean_x,
        AVG(y) AS mean_y
    FROM analysis_groups
    GROUP BY sample_group
),

deviations AS (
    SELECT
        a.sample_group,
        a.x,
        a.y,
        a.x - m.mean_x AS dx,
        a.y - m.mean_y AS dy
    FROM analysis_groups AS a
    JOIN means AS m
        ON a.sample_group = m.sample_group
)

SELECT
    sample_group,
    COUNT(*) AS observations,

    ROUND(AVG(x), 2) AS mean_positive_anomaly_mm,

    ROUND(AVG(y), 2) AS mean_yield_anomaly_pct,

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
GROUP BY sample_group
ORDER BY sample_group;

-- RESULTS
-- All observations:
-- Observations: 878
-- Mean positive anomaly: 38.73 mm
-- Mean yield anomaly: +7.21%
-- Pearson r: +0.2641
-- R-squared: 0.0697
--
-- Positive anomaly observations only:
-- Observations: 379
-- Mean positive anomaly: 89.73 mm
-- Mean yield anomaly: +13.44%
-- Pearson r: +0.1741
-- R-squared: 0.0303
--
-- INTERPRETATION
-- Positive rainfall anomalies show a weaker
-- linear association with yield performance
-- than rainfall deficits.
--
-- Preliminary evidence consistent with
-- asymmetric rainfall-yield relationships.
--
-- Nonlinear regression is required to
-- investigate this relationship further.
-- These associations do not establish causality.