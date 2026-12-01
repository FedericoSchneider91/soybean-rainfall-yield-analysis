-- Q53.4 - Spearman rank correlation
-- Critical period D rainfall deficit
-- Complete sample and deficit-only sample
-- Evaluation of hypothesis H2
-- Average ranks for tied observations

WITH sample_data AS (
    SELECT
        'All observations' AS sample_group,
        D_deficit_mm AS x,
        yield_anomaly_pct AS y
    FROM statistical_analysis
    WHERE D_deficit_mm IS NOT NULL
      AND yield_anomaly_pct IS NOT NULL

    UNION ALL

    SELECT
        'Deficit only',
        D_deficit_mm,
        yield_anomaly_pct
    FROM statistical_analysis
    WHERE D_deficit_mm > 0
      AND yield_anomaly_pct IS NOT NULL
),

ranked_data AS (
    SELECT
        sample_group,
        x,
        y,

        RANK() OVER (
            PARTITION BY sample_group
            ORDER BY x
        )
        + (
            COUNT(*) OVER (
                PARTITION BY sample_group, x
            ) - 1
        ) / 2.0 AS rank_x,

        RANK() OVER (
            PARTITION BY sample_group
            ORDER BY y
        )
        + (
            COUNT(*) OVER (
                PARTITION BY sample_group, y
            ) - 1
        ) / 2.0 AS rank_y

    FROM sample_data
),

means AS (
    SELECT
        sample_group,
        AVG(x) AS mean_x,
        AVG(y) AS mean_y,
        AVG(rank_x) AS mean_rank_x,
        AVG(rank_y) AS mean_rank_y
    FROM ranked_data
    GROUP BY sample_group
),

deviations AS (
    SELECT
        r.sample_group,
        r.x,
        r.y,

        r.x - m.mean_x AS dx,
        r.y - m.mean_y AS dy,

        r.rank_x - m.mean_rank_x AS drx,
        r.rank_y - m.mean_rank_y AS dry

    FROM ranked_data AS r
    JOIN means AS m
        ON r.sample_group = m.sample_group
)

SELECT
    sample_group,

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

FROM deviations
GROUP BY sample_group
ORDER BY sample_group;

-- RESULTS
-- Complete sample:
-- Observations: 878
-- Mean deficit: 28.76 mm
-- Mean yield anomaly: +7.21%
-- Pearson r: -0.3041
-- Spearman rho: -0.2569
--
-- Deficit-only sample:
-- Observations: 453
-- Mean deficit: 55.73 mm
-- Mean yield anomaly: +3.61%
-- Pearson r: -0.3203
-- Spearman rho: -0.3047
--
-- INTERPRETATION
-- Both methods identify negative associations
-- between D rainfall deficit and yield anomaly.
--
-- Both associations become stronger when
-- restricting the sample to deficit conditions.
--
-- Pearson and Spearman produce similar results
-- within the D deficit-only sample.
--
-- Whole-cycle rainfall deficits show stronger
-- associations under both correlation methods.
--
-- Preliminary evidence is consistent with H2.
--
-- Regression must evaluate the additional
-- explanatory contribution of period D.
--
-- Overlapping C and D rainfall indicators
-- may introduce multicollinearity.
--
-- These associations do not establish causality.