-- Create a municipality-campaign soybean calendar view.
-- Geographic assignments are researcher-derived.
-- Source: Approved research design, Version 1.0.

CREATE VIEW IF NOT EXISTS vw_municipality_campaign_calendars AS

WITH municipality_calendar_mapping AS (
    SELECT
        municipio_id,
        municipio_nombre,
        assignment_status,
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
    m.municipio_id,
    m.municipio_nombre,
    m.ora_calendar_code,
    c.campania,
    c.crop_start,
    c.crop_end,
    c.D_start,
    c.D_end,
    c.E_start,
    c.E_end,
    m.assignment_status

FROM municipality_calendar_mapping AS m

INNER JOIN soybean_campaign_calendars AS c
    ON m.ora_calendar_code = c.ora_zone

WHERE m.assignment_status = 'working_assignment';