-- ============================================================
-- 51 - Z-scores and outlier detection
-- Project: Rainfall & Soybean Yield in Buenos Aires
-- Study campaigns: 2010/11-2019/20
-- Crop: First-season soybean
-- Source: statistical_analysis
-- ============================================================


-- ============================================================
-- 51.1 - Agricultural yield z-scores
-- ============================================================

WITH indicators AS (

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Actual yield (kg/ha)' AS indicator,
        actual_yield_kg_ha AS value
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Expected yield (kg/ha)',
        expected_yield_kg_ha
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Yield anomaly (%)',
        yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Olympic yield anomaly (%)',
        olympic_yield_anomaly_pct
    FROM statistical_analysis

),

-- Calculate sample statistics

statistics AS (

    SELECT
        indicator,

        COUNT(value) AS observations,

        AVG(value) AS mean_value,

        SQRT(
            (
                SUM(1.0 * value * value)
                - 1.0 * SUM(value) * SUM(value)
                  / NULLIF(COUNT(value), 0)
            )
            / NULLIF(COUNT(value) - 1, 0)
        ) AS standard_deviation

    FROM indicators

    GROUP BY indicator

),

-- Calculate individual z-scores

z_scores AS (

    SELECT
        i.municipio_id,
        i.municipio_nombre,
        i.campania,
        i.ora_calendar_code,
        i.indicator,
        i.value,

        s.mean_value,
        s.standard_deviation,

        (i.value - s.mean_value)
        / NULLIF(s.standard_deviation, 0)
            AS z_score

    FROM indicators i

    INNER JOIN statistics s
        ON i.indicator = s.indicator

)

-- Classify observations

SELECT
    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code,
    indicator,

    ROUND(value, 4) AS value,

    ROUND(mean_value, 4) AS mean,

    ROUND(standard_deviation, 4)
        AS standard_deviation,

    ROUND(z_score, 4) AS z_score,

    ROUND(ABS(z_score), 4)
        AS absolute_z_score,

    CASE

        WHEN z_score IS NULL
            THEN 'Undefined'

        WHEN ABS(z_score) >= 3
            THEN 'Potential outlier'

        WHEN ABS(z_score) >= 2
            THEN 'Unusual observation'

        ELSE 'Within threshold'

    END AS outlier_classification

FROM z_scores

ORDER BY
    ABS(z_score) DESC,
    indicator,
    municipio_nombre,
    campania;
    
-- ============================================================
-- 51.2 - Growing season rainfall z-scores
-- ============================================================

WITH indicators AS (

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Actual rainfall (mm)' AS indicator,
        actual_growing_season_rainfall_mm AS value
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Expected rainfall (mm)',
        expected_growing_season_rainfall_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Signed rainfall anomaly (mm)',
        growing_season_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Signed rainfall anomaly (%)',
        growing_season_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Rainfall deficit (mm)',
        growing_season_deficit_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Positive rainfall anomaly (mm)',
        growing_season_positive_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Longest dry spell (days)',
        growing_season_longest_dry_spell
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Maximum five-day rainfall (mm)',
        growing_season_rx5day_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Rainfall concentration index',
        growing_season_rainfall_concentration
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Period duration (days)',
        growing_season_duration_days
    FROM statistical_analysis

),

-- Calculate sample statistics

statistics AS (

    SELECT
        indicator,

        COUNT(value) AS observations,

        AVG(value) AS mean_value,

        SQRT(
            (
                SUM(1.0 * value * value)
                - 1.0 * SUM(value) * SUM(value)
                  / NULLIF(COUNT(value), 0)
            )
            / NULLIF(COUNT(value) - 1, 0)
        ) AS standard_deviation

    FROM indicators

    GROUP BY indicator

),

-- Calculate individual z-scores

z_scores AS (

    SELECT
        i.municipio_id,
        i.municipio_nombre,
        i.campania,
        i.ora_calendar_code,
        i.indicator,
        i.value,

        s.mean_value,
        s.standard_deviation,

        (i.value - s.mean_value)
        / NULLIF(s.standard_deviation, 0)
            AS z_score

    FROM indicators i

    INNER JOIN statistics s
        ON i.indicator = s.indicator

)

-- Classify observations

SELECT
    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code,
    indicator,

    ROUND(value, 6) AS value,

    ROUND(mean_value, 6) AS mean,

    ROUND(standard_deviation, 6)
        AS standard_deviation,

    ROUND(z_score, 4) AS z_score,

    ROUND(ABS(z_score), 4)
        AS absolute_z_score,

    CASE

        WHEN z_score IS NULL
            THEN 'Undefined'

        WHEN ABS(z_score) >= 3
            THEN 'Potential outlier'

        WHEN ABS(z_score) >= 2
            THEN 'Unusual observation'

        ELSE 'Within threshold'

    END AS outlier_classification

FROM z_scores

ORDER BY
    ABS(z_score) DESC,
    indicator,
    municipio_nombre,
    campania;
    
-- ============================================================
-- 51.3 - Critical period D rainfall z-scores
-- ============================================================

WITH indicators AS (

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Actual rainfall (mm)' AS indicator,
        actual_D_rainfall_mm AS value
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Expected rainfall (mm)',
        expected_D_rainfall_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Signed rainfall anomaly (mm)',
        D_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Signed rainfall anomaly (%)',
        D_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Rainfall deficit (mm)',
        D_deficit_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Positive rainfall anomaly (mm)',
        D_positive_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Longest dry spell (days)',
        D_longest_dry_spell
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Maximum five-day rainfall (mm)',
        D_rx5day_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Rainfall concentration index',
        D_rainfall_concentration
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Period duration (days)',
        D_duration_days
    FROM statistical_analysis

),

-- Calculate sample statistics

statistics AS (

    SELECT
        indicator,

        COUNT(value) AS observations,

        AVG(value) AS mean_value,

        SQRT(
            (
                SUM(1.0 * value * value)
                - 1.0 * SUM(value) * SUM(value)
                  / NULLIF(COUNT(value), 0)
            )
            / NULLIF(COUNT(value) - 1, 0)
        ) AS standard_deviation

    FROM indicators

    GROUP BY indicator

),

-- Calculate individual z-scores

z_scores AS (

    SELECT
        i.municipio_id,
        i.municipio_nombre,
        i.campania,
        i.ora_calendar_code,
        i.indicator,
        i.value,

        s.mean_value,
        s.standard_deviation,

        (i.value - s.mean_value)
        / NULLIF(s.standard_deviation, 0)
            AS z_score

    FROM indicators i

    INNER JOIN statistics s
        ON i.indicator = s.indicator

)

-- Classify observations

SELECT
    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code,
    indicator,

    ROUND(value, 6) AS value,

    ROUND(mean_value, 6) AS mean,

    ROUND(standard_deviation, 6)
        AS standard_deviation,

    ROUND(z_score, 4) AS z_score,

    ROUND(ABS(z_score), 4)
        AS absolute_z_score,

    CASE

        WHEN z_score IS NULL
            THEN 'Undefined'

        WHEN ABS(z_score) >= 3
            THEN 'Potential outlier'

        WHEN ABS(z_score) >= 2
            THEN 'Unusual observation'

        ELSE 'Within threshold'

    END AS outlier_classification

FROM z_scores

ORDER BY
    ABS(z_score) DESC,
    indicator,
    municipio_nombre,
    campania;
    
-- ============================================================
-- 51.4 - Critical period E rainfall z-scores
-- ============================================================

WITH indicators AS (

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Actual rainfall (mm)' AS indicator,
        actual_E_rainfall_mm AS value
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Expected rainfall (mm)',
        expected_E_rainfall_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Signed rainfall anomaly (mm)',
        E_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Signed rainfall anomaly (%)',
        E_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Rainfall deficit (mm)',
        E_deficit_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Positive rainfall anomaly (mm)',
        E_positive_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Longest dry spell (days)',
        E_longest_dry_spell
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Maximum five-day rainfall (mm)',
        E_rx5day_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Rainfall concentration index',
        E_rainfall_concentration
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Period duration (days)',
        E_duration_days
    FROM statistical_analysis

),

-- Calculate sample statistics

statistics AS (

    SELECT
        indicator,

        COUNT(value) AS observations,

        AVG(value) AS mean_value,

        SQRT(
            (
                SUM(1.0 * value * value)
                - 1.0 * SUM(value) * SUM(value)
                  / NULLIF(COUNT(value), 0)
            )
            / NULLIF(COUNT(value) - 1, 0)
        ) AS standard_deviation

    FROM indicators

    GROUP BY indicator

),

-- Calculate individual z-scores

z_scores AS (

    SELECT
        i.municipio_id,
        i.municipio_nombre,
        i.campania,
        i.ora_calendar_code,
        i.indicator,
        i.value,

        s.mean_value,
        s.standard_deviation,

        (i.value - s.mean_value)
        / NULLIF(s.standard_deviation, 0)
            AS z_score

    FROM indicators i

    INNER JOIN statistics s
        ON i.indicator = s.indicator

)

-- Classify observations

SELECT
    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code,
    indicator,

    ROUND(value, 6) AS value,

    ROUND(mean_value, 6) AS mean,

    ROUND(standard_deviation, 6)
        AS standard_deviation,

    ROUND(z_score, 4) AS z_score,

    ROUND(ABS(z_score), 4)
        AS absolute_z_score,

    CASE

        WHEN z_score IS NULL
            THEN 'Undefined'

        WHEN ABS(z_score) >= 3
            THEN 'Potential outlier'

        WHEN ABS(z_score) >= 2
            THEN 'Unusual observation'

        ELSE 'Within threshold'

    END AS outlier_classification

FROM z_scores

ORDER BY
    ABS(z_score) DESC,
    indicator,
    municipio_nombre,
    campania;
    
-- ============================================================
-- 51.5 - Consolidated z-scores and outlier identification
-- ============================================================
-- Source: statistical_analysis
-- Expected observations: 878
-- Expected indicators: 34
-- Expected output: 29,852 records
--
-- Classification:
-- Absolute z-score >= 3: Potential outlier
-- Absolute z-score >= 2: Unusual observation
-- Absolute z-score < 2: Within threshold
-- NULL z-score: Undefined
--
-- No observations are removed.
-- ============================================================

DROP VIEW IF EXISTS vw_statistical_z_scores;

CREATE VIEW vw_statistical_z_scores AS

WITH indicators AS (

    -- ========================================================
    -- Agricultural yield indicators
    -- ========================================================

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Agricultural yield' AS analytical_period,
        'Actual yield (kg/ha)' AS indicator,
        actual_yield_kg_ha AS value
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Agricultural yield',
        'Expected yield (kg/ha)',
        expected_yield_kg_ha
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Agricultural yield',
        'Yield anomaly (%)',
        yield_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Agricultural yield',
        'Olympic yield anomaly (%)',
        olympic_yield_anomaly_pct
    FROM statistical_analysis

    -- ========================================================
    -- Growing season rainfall indicators
    -- ========================================================

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Growing season',
        'Actual rainfall (mm)',
        actual_growing_season_rainfall_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Growing season',
        'Expected rainfall (mm)',
        expected_growing_season_rainfall_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Growing season',
        'Signed rainfall anomaly (mm)',
        growing_season_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Growing season',
        'Signed rainfall anomaly (%)',
        growing_season_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Growing season',
        'Rainfall deficit (mm)',
        growing_season_deficit_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Growing season',
        'Positive rainfall anomaly (mm)',
        growing_season_positive_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Growing season',
        'Longest dry spell (days)',
        growing_season_longest_dry_spell
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Growing season',
        'Maximum five-day rainfall (mm)',
        growing_season_rx5day_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Growing season',
        'Rainfall concentration index',
        growing_season_rainfall_concentration
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'Growing season',
        'Period duration (days)',
        growing_season_duration_days
    FROM statistical_analysis

    -- ========================================================
    -- Critical period D rainfall indicators
    -- ========================================================

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'D',
        'Actual rainfall (mm)',
        actual_D_rainfall_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'D',
        'Expected rainfall (mm)',
        expected_D_rainfall_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'D',
        'Signed rainfall anomaly (mm)',
        D_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'D',
        'Signed rainfall anomaly (%)',
        D_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'D',
        'Rainfall deficit (mm)',
        D_deficit_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'D',
        'Positive rainfall anomaly (mm)',
        D_positive_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'D',
        'Longest dry spell (days)',
        D_longest_dry_spell
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'D',
        'Maximum five-day rainfall (mm)',
        D_rx5day_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'D',
        'Rainfall concentration index',
        D_rainfall_concentration
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'D',
        'Period duration (days)',
        D_duration_days
    FROM statistical_analysis

    -- ========================================================
    -- Critical period E rainfall indicators
    -- ========================================================

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'E',
        'Actual rainfall (mm)',
        actual_E_rainfall_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'E',
        'Expected rainfall (mm)',
        expected_E_rainfall_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'E',
        'Signed rainfall anomaly (mm)',
        E_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'E',
        'Signed rainfall anomaly (%)',
        E_anomaly_pct
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'E',
        'Rainfall deficit (mm)',
        E_deficit_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'E',
        'Positive rainfall anomaly (mm)',
        E_positive_anomaly_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'E',
        'Longest dry spell (days)',
        E_longest_dry_spell
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'E',
        'Maximum five-day rainfall (mm)',
        E_rx5day_mm
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'E',
        'Rainfall concentration index',
        E_rainfall_concentration
    FROM statistical_analysis

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        'E',
        'Period duration (days)',
        E_duration_days
    FROM statistical_analysis

),

-- ============================================================
-- Calculate statistics independently for each period
-- and indicator
-- ============================================================

statistics AS (

    SELECT
        analytical_period,
        indicator,

        COUNT(value) AS observations,

        AVG(value) AS mean_value,

        SQRT(
            MAX(
                0.0,
                (
                    SUM(1.0 * value * value)
                    - 1.0 * SUM(value) * SUM(value)
                      / NULLIF(COUNT(value), 0)
                )
                / NULLIF(COUNT(value) - 1, 0)
            )
        ) AS standard_deviation

    FROM indicators

    GROUP BY
        analytical_period,
        indicator

),

-- ============================================================
-- Calculate individual z-scores
-- ============================================================

z_scores AS (

    SELECT
        i.municipio_id,
        i.municipio_nombre,
        i.campania,
        i.ora_calendar_code,
        i.analytical_period,
        i.indicator,
        i.value,

        s.observations,
        s.mean_value,
        s.standard_deviation,

        (i.value - s.mean_value)
        / NULLIF(s.standard_deviation, 0)
            AS z_score

    FROM indicators i

    INNER JOIN statistics s

        ON i.analytical_period = s.analytical_period

        AND i.indicator = s.indicator

)

-- ============================================================
-- Classify observations
-- ============================================================

SELECT
    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code,
    analytical_period,
    indicator,
    value,
    observations,
    mean_value,
    standard_deviation,
    z_score,

    ABS(z_score) AS absolute_z_score,

    CASE

        WHEN z_score IS NULL
            THEN 'Undefined'

        WHEN ABS(z_score) >= 3
            THEN 'Potential outlier'

        WHEN ABS(z_score) >= 2
            THEN 'Unusual observation'

        ELSE 'Within threshold'

    END AS outlier_classification

FROM z_scores;

-- ============================================================
-- 51.5.1 - Validate consolidated z-score view
-- ============================================================

SELECT

    analytical_period,

    COUNT(*) AS total_records,

    COUNT(DISTINCT indicator)
        AS unique_indicators,

    COUNT(z_score)
        AS valid_z_scores,

    SUM(
        CASE
            WHEN z_score IS NULL THEN 1
            ELSE 0
        END
    ) AS undefined_z_scores

FROM vw_statistical_z_scores

GROUP BY analytical_period

ORDER BY analytical_period;


-- ============================================================
-- 51.6.1 - Identify all potential outliers
-- ============================================================
-- Objective:
-- Identify observations with an absolute z-score
-- greater than or equal to 3.
--
-- Potential outliers are flagged for investigation.
-- No observations are excluded from the analytical dataset.
-- ============================================================

SELECT
    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code,
    analytical_period,
    indicator,

    ROUND(value, 6)
        AS observed_value,

    ROUND(mean_value, 6)
        AS mean_value,

    ROUND(standard_deviation, 6)
        AS standard_deviation,

    ROUND(z_score, 4)
        AS z_score,

    ROUND(absolute_z_score, 4)
        AS absolute_z_score,

    outlier_classification

FROM vw_statistical_z_scores

WHERE absolute_z_score >= 3

ORDER BY
    absolute_z_score DESC,
    analytical_period,
    indicator,
    municipio_nombre,
    campania;
    

-- ============================================================
-- 51.6.2 - Investigate extreme rainfall concentration
-- ============================================================
-- Objective:
-- Examine rainfall and agricultural conditions associated
-- with extreme growing season rainfall concentration.
-- ============================================================

SELECT
    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code,

    ROUND(actual_growing_season_rainfall_mm, 2)
        AS actual_rainfall_mm,

    ROUND(expected_growing_season_rainfall_mm, 2)
        AS expected_rainfall_mm,

    ROUND(growing_season_anomaly_pct, 2)
        AS rainfall_anomaly_pct,

    growing_season_longest_dry_spell
        AS longest_dry_spell_days,

    ROUND(growing_season_rx5day_mm, 2)
        AS maximum_five_day_rainfall_mm,

    ROUND(growing_season_rainfall_concentration, 6)
        AS rainfall_concentration,

    growing_season_duration_days
        AS duration_days,

    ROUND(actual_yield_kg_ha, 2)
        AS actual_yield_kg_ha,

    ROUND(expected_yield_kg_ha, 2)
        AS expected_yield_kg_ha,

    ROUND(yield_anomaly_pct, 2)
        AS yield_anomaly_pct

FROM statistical_analysis

WHERE municipio_id IN (
    '060819',
    '060651',
    '060700'
)

AND campania BETWEEN '2016/17' AND '2019/20'

ORDER BY
    municipio_nombre,
    campania;
    
-- ============================================================
-- 51.6.3 - Investigate extreme rainfall deficits and dry spells
-- ============================================================
-- Objective:
-- Identify extreme rainfall shortages and dry spells
-- across the growing season and critical period D.
--
-- Include the associated soybean yield anomaly.
-- ============================================================

SELECT
    z.municipio_id,
    z.municipio_nombre,
    z.campania,
    z.ora_calendar_code,
    z.analytical_period,
    z.indicator,

    ROUND(z.value, 2)
        AS observed_value,

    ROUND(z.z_score, 4)
        AS z_score,

    ROUND(s.actual_yield_kg_ha, 2)
        AS actual_yield_kg_ha,

    ROUND(s.expected_yield_kg_ha, 2)
        AS expected_yield_kg_ha,

    ROUND(s.yield_anomaly_pct, 2)
        AS yield_anomaly_pct,

    ROUND(s.olympic_yield_anomaly_pct, 2)
        AS olympic_yield_anomaly_pct

FROM vw_statistical_z_scores AS z

INNER JOIN statistical_analysis AS s
    ON z.municipio_id = s.municipio_id
    AND z.campania = s.campania

WHERE z.analytical_period IN (
    'Growing season',
    'D'
)

AND z.indicator IN (
    'Rainfall deficit (mm)',
    'Longest dry spell (days)'
)

AND z.z_score >= 3

ORDER BY
    z.z_score DESC,
    z.municipio_nombre,
    z.campania;
    

-- ============================================================
-- 51.6.4 - Investigate extreme rainfall during period E
-- ============================================================
-- Objective:
-- Investigate extreme positive rainfall anomalies,
-- intense rainfall events and rainfall concentration
-- during analytical period E.
-- ============================================================

SELECT
    z.municipio_id,
    z.municipio_nombre,
    z.campania,
    z.ora_calendar_code,
    z.indicator,

    ROUND(z.value, 6)
        AS observed_value,

    ROUND(z.z_score, 4)
        AS z_score,

    ROUND(s.actual_E_rainfall_mm, 2)
        AS actual_rainfall_mm,

    ROUND(s.expected_E_rainfall_mm, 2)
        AS expected_rainfall_mm,

    ROUND(s.E_anomaly_pct, 2)
        AS rainfall_anomaly_pct,

    ROUND(s.harvested_area_ratio_pct, 2)
        AS harvested_area_ratio_pct,

    ROUND(s.actual_yield_kg_ha, 2)
        AS actual_yield_kg_ha,

    ROUND(s.yield_anomaly_pct, 2)
        AS yield_anomaly_pct,

    ROUND(s.olympic_yield_anomaly_pct, 2)
        AS olympic_yield_anomaly_pct

FROM vw_statistical_z_scores AS z

INNER JOIN statistical_analysis AS s
    ON z.municipio_id = s.municipio_id
    AND z.campania = s.campania

WHERE z.analytical_period = 'E'

AND z.indicator IN (
    'Positive rainfall anomaly (mm)',
    'Maximum five-day rainfall (mm)',
    'Rainfall concentration index'
)

AND z.z_score >= 3

ORDER BY
    z.z_score DESC,
    z.municipio_nombre,
    z.campania;
    
-- ============================================================
-- 51.6.5 - Summarize extreme rainfall events during period E
-- ============================================================
-- Objective:
-- Evaluate agricultural performance in municipality-campaign
-- observations experiencing extreme rainfall during period E.
--
-- Each municipality-campaign is counted only once.
-- ============================================================

WITH extreme_events AS (

    SELECT DISTINCT
        municipio_id,
        campania

    FROM vw_statistical_z_scores

    WHERE analytical_period = 'E'

      AND indicator IN (
          'Positive rainfall anomaly (mm)',
          'Maximum five-day rainfall (mm)',
          'Rainfall concentration index'
      )

      AND z_score >= 3

),

classified_observations AS (

    SELECT
        s.*,

        CASE
            WHEN e.municipio_id IS NOT NULL
                THEN 'Extreme rainfall'
            ELSE 'Other observations'
        END AS rainfall_group

    FROM statistical_analysis AS s

    LEFT JOIN extreme_events AS e
        ON s.municipio_id = e.municipio_id
        AND s.campania = e.campania

)

SELECT
    rainfall_group,

    COUNT(*) AS observations,

    SUM(
        CASE
            WHEN yield_anomaly_pct < 0 THEN 1
            ELSE 0
        END
    ) AS negative_yield_observations,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN yield_anomaly_pct < 0 THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(yield_anomaly_pct), 0),
        2
    ) AS negative_yield_share_pct,

    ROUND(AVG(E_anomaly_pct), 2)
        AS mean_rainfall_anomaly_pct,

    ROUND(AVG(yield_anomaly_pct), 2)
        AS mean_yield_anomaly_pct,

    ROUND(AVG(olympic_yield_anomaly_pct), 2)
        AS mean_olympic_yield_anomaly_pct,

    ROUND(AVG(harvested_area_ratio_pct), 2)
        AS mean_harvested_area_ratio_pct,

    ROUND(AVG(actual_yield_kg_ha), 2)
        AS mean_actual_yield_kg_ha,

    ROUND(AVG(production_per_planted_ha), 2)
        AS mean_production_per_planted_ha

FROM classified_observations

GROUP BY rainfall_group

ORDER BY rainfall_group;

