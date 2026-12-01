

-- STEP 1: Create the permanent calendar table.
-- Each campaign and ORA region must have one calendar.

CREATE TABLE IF NOT EXISTS soybean_campaign_calendars (
    campania TEXT NOT NULL,
    ora_zone TEXT NOT NULL,
    crop_start TEXT,
    crop_end TEXT,
    D_start TEXT,
    D_end TEXT,
    E_start TEXT,
    E_end TEXT,
    PRIMARY KEY (campania, ora_zone)
);


-- STEP 2: Transfer data from the imported CSV table.
-- INSERT OR IGNORE prevents duplicate primary keys
-- if this script is executed more than once.

INSERT OR IGNORE INTO soybean_campaign_calendars (
    campania,
    ora_zone,
    crop_start,
    crop_end,
    D_start,
    D_end,
    E_start,
    E_end
)
SELECT
    campania,
    ora_zone,
    crop_start,
    crop_end,
    D_start,
    D_end,
    E_start,
    E_end
FROM soybean_campaign_calendars_2010_2020;


-- STEP 3: Validate the permanent calendar table.
-- Expected: 50 records, 10 campaigns, 5 regions.

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT campania) AS campaigns,
    COUNT(DISTINCT ora_zone) AS regions
FROM soybean_campaign_calendars;