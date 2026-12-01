# - Connect to the existing SQLite database
# Project: Rainfall & Soybean Yield in Buenos Aires
# Study period: 2010-2020

import sqlite3
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]

DB_PATH = (
    PROJECT_DIR
    / "SQL Queries"
    / "Rainfall & Soybean Yield in Buenos Aires 2010-2020.db"
)

CSV_PATH = (
    PROJECT_DIR
    / "Python"
    / "Data"
    / "processed"
    / "study_period_daily_rainfall_2010_2020.csv"
)

print("Database exists:", DB_PATH.is_file())
print("Study-period CSV exists:", CSV_PATH.is_file())

if not DB_PATH.is_file():
    raise FileNotFoundError(DB_PATH)

if not CSV_PATH.is_file():
    raise FileNotFoundError(CSV_PATH)

connection = sqlite3.connect(DB_PATH)

result = connection.execute(
    """
    SELECT
        COUNT(*),
        COUNT(DISTINCT municipio_id),
        MIN(fecha),
        MAX(fecha)
    FROM nasa_daily_rainfall
    """
).fetchone()

print("\nExisting SQLite rainfall data")
print("Total records:", result[0])
print("Municipalities:", result[1])
print("First date:", result[2])
print("Last date:", result[3])

connection.close()

# - Validate study-period CSV structure

import csv

expected_columns = [
    "municipio_id",
    "municipio_nombre",
    "fecha",
    "precipitacion_mm"
]

with open(CSV_PATH, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    print("\nStudy-period CSV validation")
    print("Columns:", reader.fieldnames)

    if reader.fieldnames != expected_columns:
        raise ValueError("Unexpected CSV columns")

    total_records = 0
    municipality_ids = set()
    first_date = None
    last_date = None

    for row in reader:
        total_records += 1
        municipality_ids.add(row["municipio_id"])

        observation_date = row["fecha"]

        if first_date is None or observation_date < first_date:
            first_date = observation_date

        if last_date is None or observation_date > last_date:
            last_date = observation_date

print("Total records:", total_records)
print("Municipalities:", len(municipality_ids))
print("First date:", first_date)
print("Last date:", last_date)



if len(municipality_ids) != 135:
    raise ValueError("Unexpected municipality count")

if first_date != "2010-01-01" or last_date != "2020-12-31":
    raise ValueError("Unexpected date range")

print("Study-period CSV preliminary validation: PASSED")


# - Identify missing study-period dates

from datetime import date, timedelta

start_date = date(2010, 1, 1)
end_date = date(2020, 12, 31)

expected_dates = set()

current_date = start_date

while current_date <= end_date:
    expected_dates.add(current_date.isoformat())
    current_date += timedelta(days=1)

municipality_dates = {}

with open(CSV_PATH, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for row in reader:
        municipality_id = row["municipio_id"]
        observation_date = row["fecha"]

        municipality_dates.setdefault(
            municipality_id, set()
        ).add(observation_date)

print("\nStudy-period date coverage")
print("Expected dates per municipality:", len(expected_dates))

municipalities_with_missing_dates = 0

for municipality_id, observed_dates in sorted(
    municipality_dates.items()
):
    missing_dates = sorted(expected_dates - observed_dates)

    if missing_dates:
        municipalities_with_missing_dates += 1

        if municipalities_with_missing_dates <= 5:
            print(
                municipality_id,
                "Missing dates:",
                missing_dates[:10]
            )

print(
    "Municipalities with missing dates:",
    municipalities_with_missing_dates
)


# - Validate rainfall values and duplicate records

import math

invalid_values = 0
duplicate_records = 0
seen_records = set()

with open(CSV_PATH, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for row in reader:
        record_key = (
            row["municipio_id"],
            row["fecha"]
        )

        if record_key in seen_records:
            duplicate_records += 1

        seen_records.add(record_key)

        try:
            rainfall = float(row["precipitacion_mm"])

            if not math.isfinite(rainfall) or rainfall < 0:
                invalid_values += 1

        except (ValueError, TypeError):
            invalid_values += 1

print("\nStudy-period rainfall quality control")
print("Invalid rainfall values:", invalid_values)
print("Duplicate municipality-date records:", duplicate_records)

if invalid_values == 0 and duplicate_records == 0:
    print("Rainfall quality control: PASSED")
else:
    raise ValueError("Rainfall quality control failed")


# - Import study-period rainfall into SQLite
# Preserve historical rainfall records from 1981-2009

if (
    total_records != 542430
    or len(municipality_ids) != 135
    or municipalities_with_missing_dates != 0
    or invalid_values != 0
    or duplicate_records != 0
):
    raise ValueError("Dataset validation failed. Import cancelled.")

connection = sqlite3.connect(DB_PATH)

try:
    records_to_import = []

    with open(CSV_PATH, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            records_to_import.append(
                (
                    row["municipio_id"],
                    row["fecha"],
                    float(row["precipitacion_mm"])
                )
            )

    print("\nStarting study-period rainfall import")
    print("Records prepared:", len(records_to_import))

    connection.executemany(
        """
        INSERT OR IGNORE INTO nasa_daily_rainfall
        (municipio_id, fecha, precipitacion_mm)
        VALUES (?, ?, ?)
        """,
        records_to_import
    )

    connection.commit()

    result = connection.execute(
        """
        SELECT
            COUNT(*),
            COUNT(DISTINCT municipio_id),
            MIN(fecha),
            MAX(fecha)
        FROM nasa_daily_rainfall
        """
    ).fetchone()

    print("\nCombined rainfall database")
    print("Total records:", result[0])
    print("Municipalities:", result[1])
    print("First date:", result[2])
    print("Last date:", result[3])

    if result == (
        1972350,
        135,
        "1981-01-01",
        "2020-12-31"
    ):
        print("Combined rainfall record count validation: PASSED")
    else:
        print("Combined rainfall record count validation: FAILED")

finally:
    connection.close()



