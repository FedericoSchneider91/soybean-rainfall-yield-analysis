
-- ============================================================
-- validate_longest_dry_spell.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Validate the longest consecutive dry spell calculated
-- for each municipality, campaign and analytical period.
--
-- Dry-day threshold: precipitation < 1 mm
-- Study campaigns: 2010/11-2019/20
-- Municipalities: 101
-- Expected records per analytical period: 1010
-- ============================================================


-- - Define analytical periods

WITH analytical_periods AS (

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        'Growing season' AS analytical_period,
        crop_start AS period_start,
        crop_end AS period_end

    FROM vw_municipality_campaign_calendars

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        'D',
        D_start,
        D_end

    FROM vw_municipality_campaign_calendars

    UNION ALL

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        'E',
        E_start,
        E_end

    FROM vw_municipality_campaign_calendars

),


-- - Retrieve daily rainfall

daily_rainfall AS (

    SELECT
        p.municipio_id,
        p.municipio_nombre,
        p.campania,
        p.analytical_period,
        r.fecha,
        r.precipitacion_mm

    FROM analytical_periods p

    JOIN nasa_daily_rainfall r
        ON p.municipio_id = r.municipio_id
       AND r.fecha BETWEEN
           p.period_start AND p.period_end

    WHERE p.campania BETWEEN '2010/11' AND '2019/20'

),


-- - Identify dry days

dry_days AS (

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        analytical_period,
        fecha,

        julianday(fecha) -
        ROW_NUMBER() OVER (
            PARTITION BY
                municipio_id,
                campania,
                analytical_period
            ORDER BY fecha
        ) AS dry_spell_group

    FROM daily_rainfall

    WHERE precipitacion_mm >= 0
      AND precipitacion_mm < 1

),


-- - Calculate individual dry spells

dry_spells AS (

    SELECT
        municipio_id,
        campania,
        analytical_period,
        dry_spell_group,

        COUNT(*) AS consecutive_dry_days

    FROM dry_days

    GROUP BY
        municipio_id,
        campania,
        analytical_period,
        dry_spell_group

),


-- - Identify the longest dry spell

longest_dry_spells AS (

    SELECT
        municipio_id,
        campania,
        analytical_period,

        MAX(consecutive_dry_days)
            AS longest_dry_spell

    FROM dry_spells

    GROUP BY
        municipio_id,
        campania,
        analytical_period

),


-- - Check daily rainfall coverage

period_coverage AS (

    SELECT
        p.municipio_id,
        p.campania,
        p.analytical_period,

        CAST(
            julianday(p.period_end)
            - julianday(p.period_start) + 1
            AS INTEGER
        ) AS expected_days,

        COUNT(DISTINCT CASE
            WHEN r.precipitacion_mm >= 0
            THEN r.fecha
        END) AS valid_days,

        COUNT(r.fecha) AS observed_rows

    FROM analytical_periods p

    LEFT JOIN nasa_daily_rainfall r
        ON p.municipio_id = r.municipio_id
       AND r.fecha BETWEEN
           p.period_start AND p.period_end

    WHERE p.campania BETWEEN '2010/11' AND '2019/20'

    GROUP BY
        p.municipio_id,
        p.campania,
        p.analytical_period,
        p.period_start,
        p.period_end

),


-- - Combine results

period_results AS (

    SELECT
        p.municipio_id,
        p.municipio_nombre,
        p.campania,
        p.analytical_period,

        CASE
            WHEN c.valid_days = c.expected_days
             AND c.observed_rows = c.expected_days
            THEN COALESCE(d.longest_dry_spell, 0)
            ELSE NULL
        END AS longest_dry_spell

    FROM analytical_periods p

    JOIN period_coverage c
        ON p.municipio_id = c.municipio_id
       AND p.campania = c.campania
       AND p.analytical_period = c.analytical_period

    LEFT JOIN longest_dry_spells d
        ON p.municipio_id = d.municipio_id
       AND p.campania = d.campania
       AND p.analytical_period = d.analytical_period

),


-- - Validate individual analytical periods

validation AS (

    SELECT
        r.municipio_id,
        r.campania,
        r.analytical_period,
        r.longest_dry_spell,

        CAST(
            julianday(p.period_end)
            - julianday(p.period_start) + 1
            AS INTEGER
        ) AS period_duration_days,

        g.longest_dry_spell
            AS growing_season_longest_dry_spell

    FROM period_results r

    JOIN analytical_periods p
        ON r.municipio_id = p.municipio_id
       AND r.campania = p.campania
       AND r.analytical_period = p.analytical_period

    LEFT JOIN period_results g
        ON r.municipio_id = g.municipio_id
       AND r.campania = g.campania
       AND g.analytical_period = 'Growing season'

)


-- - Quality-control summary

SELECT

    analytical_period,

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT municipio_id || '|' || campania)
        AS unique_municipality_campaigns,

    SUM(CASE
        WHEN longest_dry_spell IS NULL
        THEN 1 ELSE 0
    END) AS missing_values,

    SUM(CASE
        WHEN longest_dry_spell < 0
        THEN 1 ELSE 0
    END) AS negative_values,

    SUM(CASE
        WHEN longest_dry_spell > period_duration_days
        THEN 1 ELSE 0
    END) AS invalid_period_durations,

    SUM(CASE
        WHEN longest_dry_spell >
             growing_season_longest_dry_spell
        THEN 1 ELSE 0
    END) AS inconsistent_durations,

    MIN(longest_dry_spell)
        AS minimum_dry_spell_days,

    MAX(longest_dry_spell)
        AS maximum_dry_spell_days,

    ROUND(AVG(longest_dry_spell), 2)
        AS average_dry_spell_days

FROM validation

GROUP BY analytical_period

ORDER BY
    CASE analytical_period
        WHEN 'Growing season' THEN 1
        WHEN 'D' THEN 2
        WHEN 'E' THEN 3
    END;