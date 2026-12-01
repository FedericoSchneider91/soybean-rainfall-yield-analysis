-- Q52.3 - Pearson correlation
-- Whole-cycle rainfall deficit vs. yield anomaly
-- Only observations with rainfall deficits

WITH valid_data AS (
    SELECT
        growing_season_deficit_mm AS x,
        yield_anomaly_pct AS y
    FROM statistical_analysis
    WHERE growing_season_deficit_mm > 0
      AND yield_anomaly_pct IS NOT NULL
),

means AS (
    SELECT
        AVG(x) AS mean_x,
        AVG(y) AS mean_y
    FROM valid_data
),

deviations AS (
    SELECT
        x,
        y,
        x - mean_x AS dx,
        y - mean_y AS dy
    FROM valid_data
    CROSS JOIN means
)

SELECT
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

FROM deviations;
-- RESULTS
-- Observations: 499
-- Mean rainfall deficit: 101.97 mm
-- Mean yield anomaly: +2.49%
-- Pearson r: -0.4769
-- R-squared: 0.2274
--
-- INTERPRETATION
-- Moderate negative linear association between
-- rainfall deficit severity and yield anomaly.
--
-- The negative association persists when
-- observations without rainfall deficits
-- are excluded.
--
-- Preliminary evidence consistent with H1.
-- This association does not establish causality.