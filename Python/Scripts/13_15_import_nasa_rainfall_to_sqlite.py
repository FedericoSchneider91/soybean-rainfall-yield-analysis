# - Connect to the project SQLite database

import sqlite3
from pathlib import Path

# Main project folder
PROJECT_DIR = Path(__file__).resolve().parents[2]

# SQLite database location
DB_PATH = (
    PROJECT_DIR
    / "SQL Queries"
    / "Rainfall & Soybean Yield in Buenos Aires 2010-2020.db"
)

# Historical rainfall CSV folder
CSV_DIR = (
    PROJECT_DIR
    / "Python"
    / "Data"
    / "raw"
    / "baseline_1981_2009"
)

print("Database exists:", DB_PATH.is_file())
print("Rainfall folder exists:", CSV_DIR.is_dir())

# Connect only if the database already exists
if not DB_PATH.is_file():
    raise FileNotFoundError(DB_PATH)

connection = sqlite3.connect(DB_PATH)

# Check that the rainfall table exists
cursor = connection.execute(
    """
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
      AND name = 'nasa_daily_rainfall';
    """
)

table = cursor.fetchone()

print("NASA rainfall table found:", table is not None)

connection.close()

# - Inspect historical rainfall CSV files

csv_files = sorted(
    CSV_DIR.glob("*_rainfall_1981_2009.csv")
)

print("\nHistorical rainfall CSV inspection")
print("CSV files found:", len(csv_files))

if csv_files:
    print("First file:", csv_files[0].name)
    print("Last file:", csv_files[-1].name)

if len(csv_files) != 135:
    print("WARNING: Expected 135 municipality CSV files.")
else:
    print("File count validation: PASSED")

# - Inspect the first rainfall CSV file

import csv

expected_columns = [
    "municipio_id",
    "municipio_nombre",
    "fecha",
    "precipitacion_mm"
]

first_file = csv_files[0]

with open(first_file, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    print("\nCSV structure validation")
    print("File:", first_file.name)
    print("Columns:", reader.fieldnames)

    if reader.fieldnames == expected_columns:
        print("Column validation: PASSED")
    else:
        print("Column validation: FAILED")

    print("\nFirst 3 rainfall observations:")

    for index, row in enumerate(reader):
        if index == 3:
            break
        print(row)


# - Validate record counts for all municipalities

expected_records = 10592
valid_files = 0
invalid_files = []

for csv_file in csv_files:

    with open(csv_file, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        record_count = sum(1 for row in reader)

    if record_count == expected_records:
        valid_files += 1
    else:
        invalid_files.append((csv_file.name, record_count))

print("\nHistorical rainfall record count validation")
print("Files checked:", len(csv_files))
print("Files with correct record count:", valid_files)
print("Files with incorrect record count:", len(invalid_files))

if invalid_files:
    print("\nFiles requiring investigation:")
    for filename, count in invalid_files:
        print(filename, ":", count, "records")
else:
    print("Record count validation: PASSED")

# - Validate dates, municipality IDs and rainfall values

from datetime import date, timedelta
import math

start_date = date(1981, 1, 1)
end_date = date(2009, 12, 31)

expected_dates = set()

current_date = start_date

while current_date <= end_date:
    expected_dates.add(current_date.isoformat())
    current_date += timedelta(days=1)

files_passed = 0
validation_errors = []

for csv_file in csv_files:

    municipality_id = csv_file.name.split("_")[0]
    observed_dates = set()
    errors = 0

    with open(csv_file, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != expected_columns:
            errors += 1
        else:
            for row in reader:

                if row["municipio_id"] != municipality_id:
                    errors += 1

                observation_date = row["fecha"]

                if observation_date in observed_dates:
                    errors += 1

                observed_dates.add(observation_date)

                try:
                    rainfall = float(row["precipitacion_mm"])

                    if not math.isfinite(rainfall) or rainfall < 0:
                        errors += 1

                except (ValueError, TypeError):
                    errors += 1

    if observed_dates != expected_dates:
        errors += 1

    if errors == 0:
        files_passed += 1
    else:
        validation_errors.append((csv_file.name, errors))

print("\nComplete historical rainfall validation")
print("Files checked:", len(csv_files))
print("Files passed:", files_passed)
print("Files failed:", len(validation_errors))

if validation_errors:
    print("\nFiles requiring investigation:")

    for filename, errors in validation_errors:
        print(filename, ":", errors, "errors")
else:
    print("Complete rainfall validation: PASSED")


# - Test SQLite import with one municipality

if validation_errors:
    raise ValueError("CSV validation failed. Import cancelled.")

import sqlite3

test_file = csv_files[0]

connection = sqlite3.connect(DB_PATH)

try:
    with open(test_file, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        records = [
            (
                row["municipio_id"],
                row["fecha"],
                float(row["precipitacion_mm"])
            )
            for row in reader
        ]

    connection.executemany(
        """
        INSERT OR IGNORE INTO nasa_daily_rainfall
        (municipio_id, fecha, precipitacion_mm)
        VALUES (?, ?, ?)
        """,
        records
    )

    connection.commit()

    print("\nSQLite test import")
    print("Municipality:", records[0][0])
    print("Records processed:", len(records))

    result = connection.execute(
        """
        SELECT COUNT(*)
        FROM nasa_daily_rainfall
        WHERE municipio_id = ?
        """,
        (records[0][0],)
    ).fetchone()

    print("Records stored in SQLite:", result[0])

finally:
    connection.close()

# - Import all historical rainfall CSV files

if len(csv_files) != 135 or validation_errors:
    raise ValueError("Dataset validation failed. Import cancelled.")

connection = sqlite3.connect(DB_PATH)

try:
    for index, csv_file in enumerate(csv_files, start=1):

        with open(csv_file, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            records = [
                (
                    row["municipio_id"],
                    row["fecha"],
                    float(row["precipitacion_mm"])
                )
                for row in reader
            ]

        connection.executemany(
            """
            INSERT OR IGNORE INTO nasa_daily_rainfall
            (municipio_id, fecha, precipitacion_mm)
            VALUES (?, ?, ?)
            """,
            records
        )

        connection.commit()

        print(
            f"[{index}/{len(csv_files)}] "
            f"Imported {csv_file.name}"
        )

    result = connection.execute(
        """
        SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT municipio_id) AS municipalities
        FROM nasa_daily_rainfall
        """
    ).fetchone()

    print("\nHistorical rainfall SQLite import completed")
    print("Total records:", result[0])
    print("Municipalities:", result[1])

    if result == (1429920, 135):
        print("Database record count validation: PASSED")
    else:
        print("Database record count validation: FAILED")

finally:
    connection.close()

