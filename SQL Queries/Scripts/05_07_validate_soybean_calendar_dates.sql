-- 07_validate_soybean_calendar_dates.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires (2010-2020)
-- Purpose: Quality control of municipality-campaign calendars.

-- CHECK 1: Missing or empty calendar dates.

SELECT
    COUNT(*) AS total_records,
    SUM(
        CASE
            WHEN crop_start IS NULL OR TRIM(crop_start) = ''
              OR crop_end IS NULL OR TRIM(crop_end) = ''
              OR D_start IS NULL OR TRIM(D_start) = ''
              OR D_end IS NULL OR TRIM(D_end) = ''
              OR E_start IS NULL OR TRIM(E_start) = ''
              OR E_end IS NULL OR TRIM(E_end) = ''
            THEN 1 ELSE 0
        END
    ) AS missing_calendar_dates
FROM vw_municipality_campaign_calendars;


-- CHECK 2: Dates not recognized by SQLite.

SELECT
    COUNT(*) AS total_records,
    SUM(
        CASE
            WHEN date(crop_start) IS NULL
              OR date(crop_end) IS NULL
              OR date(D_start) IS NULL
              OR date(D_end) IS NULL
              OR date(E_start) IS NULL
              OR date(E_end) IS NULL
            THEN 1 ELSE 0
        END
    ) AS invalid_date_records
FROM vw_municipality_campaign_calendars;


-- CHECK 3: Chronological consistency.

SELECT
    COUNT(*) AS total_records,
    SUM(
        CASE
            WHEN date(crop_start) > date(crop_end)
              OR date(D_start) > date(D_end)
              OR date(E_start) > date(E_end)
              OR date(D_start) < date(crop_start)
              OR date(D_end) > date(crop_end)
              OR date(E_start) < date(crop_start)
              OR date(E_end) > date(crop_end)
            THEN 1 ELSE 0
        END
    ) AS chronological_errors
FROM vw_municipality_campaign_calendars;


-- CHECK 4: Exact YYYY-MM-DD date pattern.

SELECT
    COUNT(*) AS total_records,
    SUM(
        CASE
            WHEN crop_start NOT GLOB '????-??-??'
              OR crop_end NOT GLOB '????-??-??'
              OR D_start NOT GLOB '????-??-??'
              OR D_end NOT GLOB '????-??-??'
              OR E_start NOT GLOB '????-??-??'
              OR E_end NOT GLOB '????-??-??'
            THEN 1 ELSE 0
        END
    ) AS incorrect_date_formats
FROM vw_municipality_campaign_calendars;