-- QC02 - Calendar assignments and coverage

-- CHECK 1: Calendar assignment coverage

SELECT
    assignment_status,
    COUNT(DISTINCT municipio_id) AS municipalities,
    COUNT(*) AS municipality_campaign_records
FROM vw_municipality_campaign_calendars
GROUP BY assignment_status
ORDER BY municipalities DESC;

-- CHECK 2: Study-period calendar validation

SELECT
    ora_calendar_code,
    COUNT(*) AS calendar_records,
    COUNT(DISTINCT municipio_id) AS municipalities,
    COUNT(DISTINCT campania) AS campaigns,

    COUNT(*) - COUNT(
        DISTINCT municipio_id || '|' || campania
    ) AS duplicate_calendar_records,

    MIN(N_duration_days) AS min_N_days,
    MAX(N_duration_days) AS max_N_days,

    MIN(D_duration_days) AS min_D_days,
    MAX(D_duration_days) AS max_D_days,

    MIN(E_duration_days) AS min_E_days,
    MAX(E_duration_days) AS max_E_days,

    SUM(
        CASE
            WHEN DATE(D_start) <= DATE(E_end)
             AND DATE(adjusted_E_start) <= DATE(D_end)
            THEN 1 ELSE 0
        END
    ) AS remaining_overlaps

FROM vw_non_overlapping_calendars
GROUP BY ora_calendar_code
ORDER BY ora_calendar_code;

-- CHECK 3: Historical calendar validation

SELECT
    ora_calendar_code,
    COUNT(*) AS historical_calendar_records,
    COUNT(DISTINCT municipio_id) AS municipalities,
    COUNT(DISTINCT historical_start_year)
        AS historical_campaigns,

    MIN(historical_campaign) AS first_campaign,
    MAX(historical_campaign) AS last_campaign,

    COUNT(*) - COUNT(
        DISTINCT municipio_id || '|' || historical_campaign
    ) AS duplicate_records,

    SUM(
        CASE
            WHEN DATE(crop_start) IS NULL
              OR DATE(crop_end) IS NULL
              OR DATE(D_start) IS NULL
              OR DATE(D_end) IS NULL
              OR DATE(E_start) IS NULL
              OR DATE(E_end) IS NULL
            THEN 1 ELSE 0
        END
    ) AS invalid_dates,

    SUM(
        CASE
            WHEN crop_start > crop_end
              OR D_start > D_end
              OR E_start > E_end
              OR D_start < crop_start
              OR D_end > crop_end
              OR E_start < crop_start
              OR E_end > crop_end
            THEN 1 ELSE 0
        END
    ) AS invalid_boundaries,

    SUM(
        CASE
            WHEN D_start <= E_end
             AND E_start <= D_end
            THEN 1 ELSE 0
        END
    ) AS overlapping_periods

FROM vw_non_overlapping_historical_calendars
GROUP BY ora_calendar_code
ORDER BY ora_calendar_code;