-- Q53.11 - Final consolidated correlation matrix
-- Pearson and Spearman correlation coefficients
-- 21 rainfall indicators x 4 agricultural outcomes
-- Expected output: 84 rows
-- Average ranks for tied observations
-- Pairwise exclusion of NULL values

WITH rainfall_indicators AS (

    SELECT
        municipio_id,
        campania,
        'C' AS period,
        'Signed anomaly (mm)' AS indicator,
        growing_season_anomaly_mm AS x
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'C',
        'Signed anomaly (%)',
        growing_season_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'C',
        'Rainfall deficit',
        growing_season_deficit_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'C',
        'Positive anomaly',
        growing_season_positive_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'C',
        'Longest dry spell',
        growing_season_longest_dry_spell
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'C',
        'Maximum five-day rainfall',
        growing_season_rx5day_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'C',
        'Rainfall concentration',
        growing_season_rainfall_concentration
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'D',
        'Signed anomaly (mm)',
        D_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'D',
        'Signed anomaly (%)',
        D_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'D',
        'Rainfall deficit',
        D_deficit_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'D',
        'Positive anomaly',
        D_positive_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'D',
        'Longest dry spell',
        D_longest_dry_spell
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'D',
        'Maximum five-day rainfall',
        D_rx5day_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'D',
        'Rainfall concentration',
        D_rainfall_concentration
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'E',
        'Signed anomaly (mm)',
        E_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'E',
        'Signed anomaly (%)',
        E_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'E',
        'Rainfall deficit',
        E_deficit_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'E',
        'Positive anomaly',
        E_positive_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'E',
        'Longest dry spell',
        E_longest_dry_spell
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'E',
        'Maximum five-day rainfall',
        E_rx5day_mm
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania, 'E',
        'Rainfall concentration',
        E_rainfall_concentration
    FROM statistical_analysis
),

agricultural_outcomes AS (

    SELECT
        municipio_id,
        campania,
        'Yield anomaly (%)' AS outcome,
        yield_anomaly_pct AS y
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania,
        'Olympic yield anomaly (%)',
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania,
        'Harvested area ratio (%)',
        harvested_area_ratio_pct
    FROM statistical_analysis

    UNION ALL

    SELECT municipio_id, campania,
        'Production per planted ha',
        production_per_planted_ha
    FROM statistical_analysis
),

valid_data AS (
    SELECT
        r.period,
        r.indicator,
        a.outcome,
        r.x,
        a.y

    FROM rainfall_indicators AS r

    JOIN agricultural_outcomes AS a
        ON r.municipio_id = a.municipio_id
       AND r.campania = a.campania

    WHERE r.x IS NOT NULL
      AND a.y IS NOT NULL
),

ranked_data AS (
    SELECT
        period,
        indicator,
        outcome,
        x,
        y,

        RANK() OVER (
            PARTITION BY period, indicator, outcome
            ORDER BY x
        )
        + (
            COUNT(*) OVER (
                PARTITION BY period, indicator,
                             outcome, x
            ) - 1
        ) / 2.0 AS rank_x,

        RANK() OVER (
            PARTITION BY period, indicator, outcome
            ORDER BY y
        )
        + (
            COUNT(*) OVER (
                PARTITION BY period, indicator,
                             outcome, y
            ) - 1
        ) / 2.0 AS rank_y

    FROM valid_data
),

means AS (
    SELECT
        period,
        indicator,
        outcome,

        AVG(x) AS mean_x,
        AVG(y) AS mean_y,

        AVG(rank_x) AS mean_rank_x,
        AVG(rank_y) AS mean_rank_y

    FROM ranked_data

    GROUP BY period, indicator, outcome
),

deviations AS (
    SELECT
        r.period,
        r.indicator,
        r.outcome,

        r.x,
        r.y,

        r.x - m.mean_x AS dx,
        r.y - m.mean_y AS dy,

        r.rank_x - m.mean_rank_x AS drx,
        r.rank_y - m.mean_rank_y AS dry

    FROM ranked_data AS r

    JOIN means AS m
        ON r.period = m.period
       AND r.indicator = m.indicator
       AND r.outcome = m.outcome
),

correlations AS (
    SELECT
        period,
        indicator,
        outcome,

        COUNT(*) AS observations,

        COUNT(DISTINCT x) AS unique_x_values,
        COUNT(DISTINCT y) AS unique_y_values,

        SUM(dx * dy) /
        NULLIF(
            SQRT(SUM(dx * dx) * SUM(dy * dy)),
            0
        ) AS pearson_r,

        SUM(drx * dry) /
        NULLIF(
            SQRT(SUM(drx * drx) * SUM(dry * dry)),
            0
        ) AS spearman_rho

    FROM deviations

    GROUP BY period, indicator, outcome
)

SELECT
    period,
    indicator,
    outcome,

    observations,

    unique_x_values,
    unique_y_values,

    ROUND(pearson_r, 4) AS pearson_r,

    ROUND(spearman_rho, 4) AS spearman_rho,

    ROUND(ABS(pearson_r), 4)
        AS absolute_pearson,

    ROUND(ABS(spearman_rho), 4)
        AS absolute_spearman,

    ROUND(spearman_rho - pearson_r, 4)
        AS correlation_difference,

    ROUND(ABS(spearman_rho - pearson_r), 4)
        AS absolute_difference,

    CASE
        WHEN pearson_r IS NULL
          OR spearman_rho IS NULL
            THEN 'Undefined'

        WHEN pearson_r = 0
          OR spearman_rho = 0
            THEN 'Zero correlation'

        WHEN pearson_r * spearman_rho > 0
            THEN 'Consistent direction'

        ELSE 'Different direction'

    END AS direction_consistency,

    CASE
        WHEN spearman_rho IS NULL THEN 'Undefined'
        WHEN ABS(spearman_rho) < 0.20 THEN 'Very weak'
        WHEN ABS(spearman_rho) < 0.40 THEN 'Weak'
        WHEN ABS(spearman_rho) < 0.60 THEN 'Moderate'
        WHEN ABS(spearman_rho) < 0.80 THEN 'Strong'
        ELSE 'Very strong'

    END AS spearman_strength

FROM correlations

ORDER BY
    period,
    indicator,
    outcome;
    
-- FINAL CORRELATION MATRIX RESULTS
--
-- Agricultural periods: 3
-- Rainfall indicators per period: 7
-- Total rainfall indicators: 21
-- Agricultural outcomes: 4
-- Total combinations: 84
-- Total correlation coefficients: 168
--
-- QUALITY CONTROL
-- Period C combinations: 28
-- Period D combinations: 28
-- Period E combinations: 28
-- Combinations with 878 observations: 80
-- Combinations with 877 observations: 4
-- Undefined correlations: 0
--
-- PEARSON VS SPEARMAN
-- Consistent directions: 76
-- Different directions: 8
-- Direction consistency: 90.48%
-- Mean absolute difference: 0.0430
-- Maximum absolute difference: 0.2222
--
-- SPEARMAN CORRELATION STRENGTH
-- Very weak: 50
-- Weak: 27
-- Moderate: 7
-- Strong: 0
-- Very strong: 0
--
-- STRONGEST SPEARMAN ASSOCIATIONS
--
-- Standard yield anomaly:
-- C signed anomaly (%): +0.4413
--
-- Olympic yield anomaly:
-- C signed anomaly (%): +0.4376
--
-- Production per planted hectare:
-- C maximum five-day rainfall: +0.4364
--
-- Harvested area ratio:
-- D maximum five-day rainfall: +0.1334
--
-- MAIN CONCLUSIONS
-- Whole-cycle rainfall deficits show
-- consistent negative yield associations.
--
-- D-period rainfall deficits also show
-- consistent negative yield associations.
--
-- Longest dry spell and rainfall concentration
-- provide preliminary evidence regarding
-- rainfall distribution and yield performance.
--
-- E-period positive rainfall anomalies show
-- clearer negative associations with harvested
-- area ratio within positive-anomaly samples.
--
-- Maximum five-day rainfall shows positive
-- yield associations during periods C and D.
--
-- H1: Preliminary supporting evidence.
-- H2: Preliminary supporting evidence.
-- H3: Partial supporting evidence.
-- H4: Mixed evidence.
-- H5: Further analysis required.
--
-- METHODOLOGICAL LIMITATIONS
-- Correlations do not establish causality.
-- Correlation strength categories are
-- descriptive and not significance tests.
--
-- Municipality-campaign observations may
-- exhibit spatial and temporal dependence.
--
-- Rainfall anomalies are not direct measures
-- of soil water deficit or waterlogging.
--
-- Multiple regression, nonlinear regression,
-- panel models and sensitivity analysis
-- are required for further evaluation.
--
-- Retain all five rainfall indicator families
-- for subsequent model development.

