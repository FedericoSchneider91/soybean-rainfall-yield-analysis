-- P18.3.2 - Inspect overlapping agricultural periods
-- Calculate the duration of D and E
-- Identify the exact number of shared calendar days

SELECT
    campania,
    ora_zone,
    crop_start,
    crop_end,
    D_start,
    D_end,
    E_start,
    E_end,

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
        - JULIANDAY(E_start) + 1
        AS INTEGER
    ) AS E_duration_days,

    MAX(D_start, E_start) AS overlap_start,

    MIN(D_end, E_end) AS overlap_end,

    CAST(
        JULIANDAY(MIN(D_end, E_end))
        - JULIANDAY(MAX(D_start, E_start)) + 1
        AS INTEGER
    ) AS overlap_days

FROM soybean_campaign_calendars_2010_2020

WHERE DATE(D_start) <= DATE(E_end)
  AND DATE(E_start) <= DATE(D_end)

ORDER BY
    ora_zone,
    campania;