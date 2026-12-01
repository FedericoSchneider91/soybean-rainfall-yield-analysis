-- P18.3.3 - Validate non-overlapping calendar durations
-- Assign shared boundary days to Period D
-- Preserve original calendar definitions

WITH adjusted_calendars AS (
    SELECT
        campania,
        ora_zone,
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

    FROM soybean_campaign_calendars_2010_2020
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
    campania,
    ora_zone,
    crop_duration_days,
    D_duration_days,
    E_duration_days,

    crop_duration_days
        - D_duration_days
        - E_duration_days
        AS N_duration_days,

    original_E_start,
    adjusted_E_start,

    CASE
        WHEN DATE(D_start) <= DATE(E_end)
         AND DATE(adjusted_E_start) <= DATE(D_end)
        THEN 1
        ELSE 0
    END AS remaining_overlap

FROM period_durations

ORDER BY
    ora_zone,
    campania;