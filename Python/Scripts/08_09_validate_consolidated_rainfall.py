#  - Inspect consolidated rainfall dataset

import csv
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = (
    PROJECT_DIR
    / "Data"
    / "processed"
    / "study_period_daily_rainfall_2010_2020.csv"
)

print("\nCONSOLIDATED DATASET INSPECTION")
print("File exists:", CSV_FILE.exists())

with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    print("Columns:", reader.fieldnames)

    first_five_rows = []

    for index, row in enumerate(reader):
        if index == 5:
            break
        first_five_rows.append(row)

print("\nFIRST FIVE OBSERVATIONS")

for row in first_five_rows:
    print(row)

print("\nSTEP 29.3.1: COMPLETED")

#  - Validate all consolidated observations

import json
import math
from datetime import date, timedelta

COORDINATES_FILE = (
    PROJECT_DIR / "Data" / "coordenadas_municipios.json"
)

with open(COORDINATES_FILE, "r", encoding="utf-8") as file:
    coordinates_data = json.load(file)

municipalities = coordinates_data["municipios"]

expected_names = {
    municipality["id"]: municipality["nombre"]
    for municipality in municipalities
}

start_date = date(2010, 1, 1)
end_date = date(2020, 12, 31)

expected_dates = set()
current_date = start_date

while current_date <= end_date:
    expected_dates.add(current_date.isoformat())
    current_date += timedelta(days=1)

observed_dates = {
    municipality_id: set()
    for municipality_id in expected_names
}

total_records = 0
invalid_values = 0
invalid_dates = 0
duplicate_records = 0
incorrect_municipalities = 0

with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        total_records += 1

        municipality_id = row["municipio_id"]
        municipality_name = row["municipio_nombre"]
        day = row["fecha"]

        if (
            municipality_id not in expected_names
            or municipality_name != expected_names[municipality_id]
        ):
            incorrect_municipalities += 1
            continue

        if day not in expected_dates:
            invalid_dates += 1
        elif day in observed_dates[municipality_id]:
            duplicate_records += 1
        else:
            observed_dates[municipality_id].add(day)

        try:
            rainfall = float(row["precipitacion_mm"])

            if not math.isfinite(rainfall) or rainfall < 0:
                invalid_values += 1

        except (ValueError, TypeError):
            invalid_values += 1

missing_dates = sum(
    len(expected_dates - dates)
    for dates in observed_dates.values()
)

expected_records = len(municipalities) * len(expected_dates)

print("\nCOMPLETE CONSOLIDATED DATASET VALIDATION")
print("Municipalities:", len(municipalities))
print("Expected records:", expected_records)
print("Actual records:", total_records)
print("Missing municipality-dates:", missing_dates)
print("Invalid dates:", invalid_dates)
print("Duplicate municipality-dates:", duplicate_records)
print("Invalid rainfall values:", invalid_values)
print("Incorrect municipality identities:", incorrect_municipalities)

passed = (
    len(municipalities) == 135
    and total_records == expected_records
    and missing_dates == 0
    and invalid_dates == 0
    and duplicate_records == 0
    and invalid_values == 0
    and incorrect_municipalities == 0
)

if passed:
    print("CONSOLIDATED DATASET VALIDATION: PASSED")
else:
    print("CONSOLIDATED DATASET VALIDATION: FAILED")


