-- P18.4.1 - Create non-overlapping municipality calendars
-- Preserve original ORA calendar boundaries
-- Assign shared D/E boundary days to Period D

CREATE VIEW vw_non_overlapping_calendars AS

WITH adjusted_calendars AS (
    SELECT
        municipio_id,
        municipio_nombre,
        ora_calendar_code,
        campania,
        assignment_status,

        crop_start,
        crop_end,

        D_start,
        D_end,

        E_start AS original_E_start,
        E_end,

        CASE
            WHEN DATE(E_start) <= DATE(D_end)
             AND DATE(E_start) >= DATE(D_start)
            THEN DATE(D_end, '+1 day')
            ELSE E_start
        END AS adjusted_E_start

    FROM vw_municipality_campaign_calendars

    WHERE crop_start IS NOT NULL
      AND crop_end IS NOT NULL
      AND D_start IS NOT NULL
      AND D_end IS NOT NULL
      AND E_start IS NOT NULL
      AND E_end IS NOT NULL
),

period_durations AS (
    SELECT
        *,

        CAST(
            JULIANDAY(crop_end)
            - JULIANDAY(crop_start) + 1
            AS INTEGER
        ) AS crop_duration_days,

        CAST(
            JULIANDAY(D_end)
            - JULIANDAY(D_start) + 1
            AS INTEGER
        ) AS D_duration_days,

        CAST(
            JULIANDAY(E_end)
            - JULIANDAY(adjusted_E_start) + 1
            AS INTEGER
        ) AS E_duration_days

    FROM adjusted_calendars
)

SELECT
    *,

    crop_duration_days
        - D_duration_days
        - E_duration_days
        AS N_duration_days

FROM period_durations;