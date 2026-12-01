-- Q53.2 - Spearman rank correlation
-- Whole-cycle rainfall deficit vs. yield anomaly
-- Positive-deficit observations only
-- Average ranks for tied observations

WITH valid_data AS (
    SELECT
        municipio_id,
        campania,
        growing_season_deficit_mm AS x,
        yield_anomaly_pct AS y
    FROM statistical_analysis
    WHERE growing_season_deficit_mm > 0
      AND yield_anomaly_pct IS NOT NULL
),

ranked_data AS (
    SELECT
        municipio_id,
        campania,
        x,
        y,

        RANK() OVER (ORDER BY x)
        + (COUNT(*) OVER (PARTITION BY x) - 1)
          / 2.0 AS rank_x,

        RANK() OVER (ORDER BY y)
        + (COUNT(*) OVER (PARTITION BY y) - 1)
          / 2.0 AS rank_y

    FROM valid_data
),

means AS (
    SELECT
        AVG(x) AS mean_x,
        AVG(y) AS mean_y,
        AVG(rank_x) AS mean_rank_x,
        AVG(rank_y) AS mean_rank_y
    FROM ranked_data
),

deviations AS (
    SELECT
        r.x,
        r.y,

        r.x - m.mean_x AS dx,
        r.y - m.mean_y AS dy,

        r.rank_x - m.mean_rank_x AS drx,
        r.rank_y - m.mean_rank_y AS dry

    FROM ranked_data AS r
    CROSS JOIN means AS m
)

SELECT
    COUNT(*) AS observations,

    COUNT(DISTINCT x) AS unique_deficit_values,

    COUNT(DISTINCT y) AS unique_yield_anomalies,

    ROUND(AVG(x), 2) AS mean_deficit_mm,

    ROUND(AVG(y), 2) AS mean_yield_anomaly_pct,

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

FROM deviations;

-- RESULTS
-- Observations: 499
-- Unique deficit values: 354
-- Unique yield anomaly values: 489
--
-- Mean rainfall deficit: 101.97 mm
-- Mean yield anomaly: +2.49%
--
-- Pearson r: -0.4769
-- Spearman rho: -0.4190
-- Absolute difference: 0.0579
--
-- COMPARISON WITH COMPLETE SAMPLE
-- Pearson:
-- Complete sample: -0.4508
-- Deficit only:    -0.4769
--
-- Spearman:
-- Complete sample: -0.4067
-- Deficit only:    -0.4190
--
-- INTERPRETATION
-- Both methods identify a stronger negative
-- association within the deficit-only sample.
--
-- Increasing rainfall shortage severity is
-- associated with poorer yield performance.
--
-- The relationship persists after converting
-- observations to average ranks.
--
-- These findings provide preliminary evidence
-- consistent with hypothesis H1.
--
-- Causality and the functional form of the
-- relationship remain undetermined.

