-- ============================================================
-- 46_prepare_agricultural_data.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
--
-- Objective:
-- Import, clean, filter and validate agricultural data
-- for first-season soybean.
--
-- Study campaigns: 2010/11-2019/20
-- Target municipalities: 101
-- ============================================================


-- STEP 46.1 - Create raw agricultural table

CREATE TABLE IF NOT EXISTS estimaciones_agricolas_raw (

    cultivo TEXT,

    campania TEXT,

    municipio_id TEXT,

    municipio_nombre TEXT,

    superficie_sembrada TEXT,

    superficie_cosechada TEXT,

    produccion TEXT,

    rendimiento TEXT

);

-- STEP 46.3 - Create cleaned agricultural view

DROP VIEW IF EXISTS vw_agricultural_data_clean;

CREATE VIEW vw_agricultural_data_clean AS

WITH standardized_data AS (

    SELECT

        TRIM(cultivo) AS cultivo,

        TRIM(campania) AS campania,

        SUBSTR(TRIM(municipio_id), 1, 2)
        || '0' ||
        SUBSTR(TRIM(municipio_id), 3)
            AS municipio_id,

        TRIM(municipio_nombre) AS municipio_nombre,

        CAST(NULLIF(TRIM(superficie_sembrada), '')
            AS REAL) AS planted_area_ha,

        CAST(NULLIF(TRIM(superficie_cosechada), '')
            AS REAL) AS harvested_area_ha,

        CAST(NULLIF(TRIM(produccion), '')
            AS REAL) AS production_tonnes,

        CAST(NULLIF(TRIM(rendimiento), '')
            AS REAL) AS reported_yield_kg_ha

    FROM estimaciones_agricolas_raw

    WHERE TRIM(cultivo) = 'Soja 1ra'

      AND campania BETWEEN '2010/11' AND '2019/20'

)

SELECT

    a.municipio_id,

    c.municipio_nombre,

    a.campania,

    a.cultivo,

    a.planted_area_ha,

    a.harvested_area_ha,

    a.production_tonnes,

    a.reported_yield_kg_ha

FROM standardized_data a

INNER JOIN vw_municipality_campaign_calendars c

    ON a.municipio_id = c.municipio_id

   AND a.campania = c.campania;
   
-- STEP 46.4 - Validate cleaned agricultural data

SELECT

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT municipio_id || '|' || campania)
        AS unique_municipality_campaigns,

    COUNT(*) -
    COUNT(DISTINCT municipio_id || '|' || campania)
        AS duplicate_records,

    SUM(CASE
        WHEN planted_area_ha IS NULL
          OR harvested_area_ha IS NULL
          OR production_tonnes IS NULL
          OR reported_yield_kg_ha IS NULL
        THEN 1 ELSE 0
    END) AS missing_values,

    SUM(CASE
        WHEN planted_area_ha < 0
          OR harvested_area_ha < 0
          OR production_tonnes < 0
          OR reported_yield_kg_ha < 0
        THEN 1 ELSE 0
    END) AS negative_values,

    SUM(CASE
        WHEN harvested_area_ha > planted_area_ha
        THEN 1 ELSE 0
    END) AS invalid_harvested_area,

    SUM(CASE
        WHEN harvested_area_ha = 0
        THEN 1 ELSE 0
    END) AS zero_harvested_area,

    SUM(CASE
        WHEN reported_yield_kg_ha = 0
        THEN 1 ELSE 0
    END) AS zero_yield_records

FROM vw_agricultural_data_clean;


-- STEP 46.5 - Validate agricultural coverage

SELECT
    c.municipio_id,
    c.municipio_nombre,

    COUNT(*) AS expected_campaigns,

    COUNT(a.campania) AS available_campaigns,

    COUNT(*) - COUNT(a.campania)
        AS missing_campaigns

FROM vw_municipality_campaign_calendars c

LEFT JOIN vw_agricultural_data_clean a

    ON c.municipio_id = a.municipio_id

   AND c.campania = a.campania

GROUP BY
    c.municipio_id,
    c.municipio_nombre

HAVING COUNT(a.campania) < COUNT(*)

ORDER BY
    missing_campaigns DESC,
    c.municipio_nombre;
    
-- STEP 46.6 - Verify missing agricultural observations
-- Compare raw and cleaned agricultural data

SELECT
    c.municipio_id,
    c.municipio_nombre,
    c.campania,

    r.cultivo,
    r.superficie_sembrada,
    r.superficie_cosechada,
    r.produccion,
    r.rendimiento

FROM vw_municipality_campaign_calendars c

LEFT JOIN vw_agricultural_data_clean a
    ON c.municipio_id = a.municipio_id
    AND c.campania = a.campania

LEFT JOIN estimaciones_agricolas_raw r
    ON CAST(c.municipio_id AS INTEGER) =
       CAST(r.municipio_id AS INTEGER)
    AND c.campania = TRIM(r.campania)
    AND LOWER(TRIM(r.cultivo)) = 'soja 1ra'

WHERE a.municipio_id IS NULL

ORDER BY
    c.municipio_nombre,
    c.campania;