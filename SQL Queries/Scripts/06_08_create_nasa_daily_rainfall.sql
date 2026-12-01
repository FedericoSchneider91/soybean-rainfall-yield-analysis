-- Create the daily NASA POWER rainfall table.
-- Source: NASA POWER PRECTOTCORR
-- Units: millimeters per day
-- Spatial reference: municipality centroid

CREATE TABLE IF NOT EXISTS nasa_daily_rainfall (
    municipio_id TEXT NOT NULL,
    fecha TEXT NOT NULL,
    precipitacion_mm REAL,

    PRIMARY KEY (municipio_id, fecha)
);
-- Verify the structure of the NASA daily rainfall table.

PRAGMA table_info(nasa_daily_rainfall);