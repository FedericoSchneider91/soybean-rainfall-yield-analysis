-- P18.7-P18.9 - Rainfall distribution indicators
-- Calculate longest dry spell, Rx5day and concentration
-- for periods C, N, D and E
-- Preserve calendar continuity within Period N

CREATE VIEW vw_non_overlapping_rainfall_distribution AS

WITH daily_periods AS (

    -- Independent periods N, D and E

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        fecha,
        precipitacion_mm,
        rainfall_period AS analytical_period

    FROM vw_non_overlapping_daily_rainfall

    UNION ALL

    -- Complete crop cycle

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        fecha,
        precipitacion_mm,
        'C' AS analytical_period

    FROM vw_non_overlapping_daily_rainfall

),

-- Calculate period rainfall statistics

period_statistics AS (

    SELECT
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        analytical_period,

        COUNT(*) AS duration_days,

        SUM(precipitacion_mm)
            AS total_rainfall_mm,

        SUM(
            1.0 * precipitacion_mm * precipitacion_mm
        ) AS sum_squared_rainfall

    FROM daily_periods

    GROUP BY
        municipio_id,
        municipio_nombre,
        campania,
        ora_calendar_code,
        analytical_period

),

-- Identify consecutive dry days

dry_days AS (

    SELECT
        municipio_id,
        campania,
        analytical_period,
        fecha,

        JULIANDAY(fecha) -

        ROW_NUMBER() OVER (
            PARTITION BY
                municipio_id,
                campania,
                analytical_period
            ORDER BY fecha
        ) AS dry_spell_group

    FROM daily_periods

    WHERE precipitacion_mm >= 0
      AND precipitacion_mm < 1

),

-- Calculate individual dry spell durations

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

-- Identify the longest dry spell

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

-- Calculate rolling five-day rainfall

rolling_rainfall AS (

    SELECT
        municipio_id,
        campania,
        analytical_period,
        fecha,

        SUM(precipitacion_mm) OVER (
            PARTITION BY
                municipio_id,
                campania,
                analytical_period
            ORDER BY fecha
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ) AS five_day_rainfall_mm,

        LAG(fecha, 4) OVER (
            PARTITION BY
                municipio_id,
                campania,
                analytical_period
            ORDER BY fecha
        ) AS window_start

    FROM daily_periods

),

-- Retain only consecutive five-day windows

maximum_five_day_rainfall AS (

    SELECT
        municipio_id,
        campania,
        analytical_period,

        MAX(five_day_rainfall_mm)
            AS rx5day_mm

    FROM rolling_rainfall

    WHERE JULIANDAY(fecha)
        - JULIANDAY(window_start) = 4

    GROUP BY
        municipio_id,
        campania,
        analytical_period

),

-- Combine the three distribution indicators

period_results AS (

    SELECT
        p.municipio_id,
        p.municipio_nombre,
        p.campania,
        p.ora_calendar_code,
        p.analytical_period,
        p.duration_days,

        COALESCE(d.longest_dry_spell, 0)
            AS longest_dry_spell,

        r.rx5day_mm,

        p.sum_squared_rainfall /
            NULLIF(
                1.0 * p.total_rainfall_mm
                    * p.total_rainfall_mm,
                0
            ) AS rainfall_concentration

    FROM period_statistics AS p

    LEFT JOIN longest_dry_spells AS d
        ON p.municipio_id = d.municipio_id
        AND p.campania = d.campania
        AND p.analytical_period = d.analytical_period

    LEFT JOIN maximum_five_day_rainfall AS r
        ON p.municipio_id = r.municipio_id
        AND p.campania = r.campania
        AND p.analytical_period = r.analytical_period

)

-- Consolidate into one municipality-campaign record

SELECT
    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code,

    -- Complete crop cycle

    MAX(CASE WHEN analytical_period = 'C'
        THEN longest_dry_spell END)
        AS C_longest_dry_spell,

    MAX(CASE WHEN analytical_period = 'C'
        THEN rx5day_mm END)
        AS C_rx5day_mm,

    MAX(CASE WHEN analytical_period = 'C'
        THEN rainfall_concentration END)
        AS C_rainfall_concentration,

    MAX(CASE WHEN analytical_period = 'C'
        THEN duration_days END)
        AS C_duration_days,

    -- Period N

    MAX(CASE WHEN analytical_period = 'N'
        THEN longest_dry_spell END)
        AS N_longest_dry_spell,

    MAX(CASE WHEN analytical_period = 'N'
        THEN rx5day_mm END)
        AS N_rx5day_mm,

    MAX(CASE WHEN analytical_period = 'N'
        THEN rainfall_concentration END)
        AS N_rainfall_concentration,

    MAX(CASE WHEN analytical_period = 'N'
        THEN duration_days END)
        AS N_duration_days,

    -- Period D

    MAX(CASE WHEN analytical_period = 'D'
        THEN longest_dry_spell END)
        AS D_longest_dry_spell,

    MAX(CASE WHEN analytical_period = 'D'
        THEN rx5day_mm END)
        AS D_rx5day_mm,

    MAX(CASE WHEN analytical_period = 'D'
        THEN rainfall_concentration END)
        AS D_rainfall_concentration,

    MAX(CASE WHEN analytical_period = 'D'
        THEN duration_days END)
        AS D_duration_days,

    -- Period E

    MAX(CASE WHEN analytical_period = 'E'
        THEN longest_dry_spell END)
        AS E_longest_dry_spell,

    MAX(CASE WHEN analytical_period = 'E'
        THEN rx5day_mm END)
        AS E_rx5day_mm,

    MAX(CASE WHEN analytical_period = 'E'
        THEN rainfall_concentration END)
        AS E_rainfall_concentration,

    MAX(CASE WHEN analytical_period = 'E'
        THEN duration_days END)
        AS E_duration_days

FROM period_results

GROUP BY
    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code;