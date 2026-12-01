-- P18.5.2 - Create historical non-overlapping calendars
-- Historical reference: 1981/82 to 2008/09
-- Preserve municipality-specific agricultural calendars
-- Use adjusted non-overlapping D and E boundaries

CREATE VIEW vw_non_overlapping_historical_calendars AS

WITH RECURSIVE historical_years(year) AS (

    SELECT 1981

    UNION ALL

    SELECT year + 1
    FROM historical_years
    WHERE year < 2008

),

calendar_reference AS (

    SELECT
        municipio_id,
        municipio_nombre,
        ora_calendar_code,

        crop_start,
        crop_end,

        D_start,
        D_end,

        adjusted_E_start,
        E_end

    FROM vw_non_overlapping_calendars

    WHERE campania = '2010/11'

)

SELECT
    c.municipio_id,
    c.municipio_nombre,
    c.ora_calendar_code,

    h.year AS historical_start_year,

    printf(
        '%04d/%02d',
        h.year,
        (h.year + 1) % 100
    ) AS historical_campaign,

    printf(
        '%04d-%s',
        h.year
        + CAST(substr(c.crop_start, 1, 4) AS INTEGER)
        - 2010,
        substr(c.crop_start, 6, 5)
    ) AS crop_start,

    printf(
        '%04d-%s',
        h.year
        + CAST(substr(c.crop_end, 1, 4) AS INTEGER)
        - 2010,
        substr(c.crop_end, 6, 5)
    ) AS crop_end,

    printf(
        '%04d-%s',
        h.year
        + CAST(substr(c.D_start, 1, 4) AS INTEGER)
        - 2010,
        substr(c.D_start, 6, 5)
    ) AS D_start,

    printf(
        '%04d-%s',
        h.year
        + CAST(substr(c.D_end, 1, 4) AS INTEGER)
        - 2010,
        substr(c.D_end, 6, 5)
    ) AS D_end,

    printf(
        '%04d-%s',
        h.year
        + CAST(
            substr(c.adjusted_E_start, 1, 4)
            AS INTEGER
        )
        - 2010,
        substr(c.adjusted_E_start, 6, 5)
    ) AS E_start,

    printf(
        '%04d-%s',
        h.year
        + CAST(substr(c.E_end, 1, 4) AS INTEGER)
        - 2010,
        substr(c.E_end, 6, 5)
    ) AS E_end

FROM calendar_reference AS c

CROSS JOIN historical_years AS h;