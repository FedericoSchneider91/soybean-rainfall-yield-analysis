-- Validate the municipality-to-ORA calendar mapping.
-- Expected: PERG 37, TLAU 9, 25MY 36,
-- BBLA 11, BALC 8, Unassigned 34.

WITH mapped_municipalities AS (
    SELECT
        municipio_id,
        CASE TRIM(ora_zone)
            WHEN 'Buenos Aires Norte' THEN 'PERG'
            WHEN 'Buenos Aires Oeste' THEN 'TLAU'
            WHEN 'Cuenca del Salado y Depresion de Laprida' THEN '25MY'
            WHEN 'Buenos Aires Sudoeste' THEN 'BBLA'
            WHEN 'Mar y Sierras' THEN 'BALC'
            ELSE NULL
        END AS ora_calendar_code
    FROM municipality_ora_mapping
)
SELECT
    COALESCE(ora_calendar_code, 'Unassigned')
        AS ora_calendar_code,
    COUNT(*) AS municipalities
FROM mapped_municipalities
GROUP BY ora_calendar_code
ORDER BY ora_calendar_code;