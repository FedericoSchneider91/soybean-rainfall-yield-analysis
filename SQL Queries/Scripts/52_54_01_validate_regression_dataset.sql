-- Q54.1 - Validate regression dataset
-- First-season soybean
-- Buenos Aires Province
-- Campaigns: 2010/11 to 2019/20
--
-- Validate observation count, analytical scope
-- and municipality-campaign uniqueness.

WITH observation_keys AS (
    SELECT
        municipio_id,
        campania,
        COUNT(*) AS records
    FROM statistical_analysis
    GROUP BY
        municipio_id,
        campania
)

SELECT
    COUNT(*) AS total_observations,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT cultivo)
        AS unique_crops,

    COUNT(DISTINCT ora_calendar_code)
        AS unique_ora_calendars,

    MIN(campania) AS first_campaign,

    MAX(campania) AS last_campaign,

    (
        SELECT COUNT(*)
        FROM observation_keys
    ) AS unique_observation_keys,

    (
        SELECT COUNT(*)
        FROM observation_keys
        WHERE records > 1
    ) AS duplicate_keys,

    SUM(
        CASE
            WHEN municipio_id IS NULL
              OR campania IS NULL
            THEN 1
            ELSE 0
        END
    ) AS missing_observation_keys

FROM statistical_analysis;

-- RESULTS
-- Total observations: 878
-- Unique municipalities: 96
-- Unique campaigns: 10
-- Unique crops: 1
-- Unique ORA calendars: 5
-- First campaign: 2010/11
-- Last campaign: 2019/20
-- Unique observation keys: 878
-- Duplicate keys: 0
-- Missing observation keys: 0
--
-- PANEL STRUCTURE
-- Potential observations: 960 (96 x 10)
-- Available observations: 878
-- Absent combinations: 82
-- Panel coverage: 91.46%
-- Average campaigns per municipality: 9.15
--
-- CONCLUSION
-- The analytical dataset constitutes an
-- unbalanced municipality-campaign panel.
--
-- All structural quality-control checks passed.
-- No observations were removed or modified.
--
-- Panel coverage refers exclusively to the
-- 96 municipalities represented in the dataset.