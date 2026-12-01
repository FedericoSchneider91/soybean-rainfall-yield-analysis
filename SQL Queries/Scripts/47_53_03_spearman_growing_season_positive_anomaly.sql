-- Q53.3 - Spearman rank correlation
-- Whole-cycle positive rainfall anomaly
-- Complete sample and positive-anomaly-only sample
-- Average ranks for tied observations

WITH sample_data AS (
    SELECT
        'All observations' AS sample_group,
        growing_season_positive_anomaly_mm AS x,
        yield_anomaly_pct AS y
    FROM statistical_analysis
    WHERE growing_season_positive_anomaly_mm IS NOT NULL
      AND yield_anomaly_pct IS NOT NULL

    UNION ALL

    SELECT
        'Positive anomaly only',
        growing_season_positive_anomaly_mm,
        yield_anomaly_pct
    FROM statistical_analysis
    WHERE growing_season_positive_anomaly_mm > 0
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

    COUNT(DISTINCT x) AS unique_anomaly_values,

    COUNT(DISTINCT y) AS unique_yield_anomalies,

    ROUND(AVG(x), 2) AS mean_positive_anomaly_mm,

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
-- Mean positive anomaly: 38.73 mm
-- Mean yield anomaly: +7.21%
-- Pearson r: +0.2641
-- Spearman rho: +0.3409
--
-- Positive anomaly only:
-- Observations: 379
-- Mean positive anomaly: 89.73 mm
-- Mean yield anomaly: +13.44%
-- Pearson r: +0.1741
-- Spearman rho: +0.2519
--
-- INTERPRETATION
-- Spearman identifies stronger positive
-- associations than Pearson in both samples.
--
-- Rainfall deficit correlations remain stronger
-- than positive rainfall anomaly correlations
-- under both statistical methods.
--
-- Preliminary descriptive evidence is consistent
-- with an asymmetric rainfall-yield relationship.
--
-- A potential diminishing-returns relationship
-- should be investigated through nonlinear regression.
--
-- Differences between correlation coefficients
-- do not establish differences in response slopes,
-- nonlinearity or causality.