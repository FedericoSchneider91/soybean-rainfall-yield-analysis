-- Q52.5 - Pearson correlation
-- Critical period D rainfall deficit vs. yield anomaly

WITH valid_data AS (
    SELECT
        D_deficit_mm AS x,
        yield_anomaly_pct AS y
    FROM statistical_analysis
    WHERE D_deficit_mm IS NOT NULL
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
        'Deficit observations only' AS sample_group,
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

    ROUND(AVG(x), 2) AS mean_deficit_mm,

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
-- Mean rainfall deficit: 28.76 mm
-- Mean yield anomaly: +7.21%
-- Pearson r: -0.3041
-- R-squared: 0.0925
--
-- Deficit observations only:
-- Observations: 453
-- Mean rainfall deficit: 55.73 mm
-- Mean yield anomaly: +3.61%
-- Pearson r: -0.3203
-- R-squared: 0.1026
--
-- INTERPRETATION
-- Weak negative linear association between
-- critical period D rainfall deficits
-- and soybean yield anomalies.
--
-- The association is weaker than the
-- whole-cycle rainfall deficit association.
--
-- Preliminary evidence consistent with H2.
-- Further analysis of rainfall distribution,
-- nonlinear relationships and geographic
-- differences is required.
--
-- This association does not establish causality.