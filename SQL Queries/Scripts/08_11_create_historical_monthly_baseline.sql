-- Create historical monthly rainfall baseline
-- Source: NASA POWER PRECTOTCORR
-- Historical reference period: 1981-2009

CREATE TABLE IF NOT EXISTS historical_monthly_rainfall_baseline (
    municipio_id TEXT NOT NULL,
    month INTEGER NOT NULL,
    historical_years INTEGER NOT NULL,
    expected_monthly_rainfall_mm REAL NOT NULL,

    PRIMARY KEY (municipio_id, month),

    CHECK (month BETWEEN 1 AND 12),
    CHECK (historical_years = 29),
    CHECK (expected_monthly_rainfall_mm >= 0)
);

-- Verify table structure
PRAGMA table_info(historical_monthly_rainfall_baseline);