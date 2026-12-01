# PROJECT: Rainfall & Soybean Yield in Buenos Aires
# - Historical rainfall quality-control audit
# Source: NASA POWER
# Period: 1981-2009

import json
import csv
from pathlib import Path

# Define project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent

COORDINATES_FILE = (
    PROJECT_DIR / "Data" / "coordenadas_municipios.json"
)

RAINFALL_DIR = (
    PROJECT_DIR / "Data" / "raw" / "baseline_1981_2009"
)

# Load municipality coordinates
with open(COORDINATES_FILE, "r", encoding="utf-8") as file:
    coordinates_data = json.load(file)

municipalities = coordinates_data["municipios"]

# Define expected observations
EXPECTED_DAYS = 10592

print("HISTORICAL RAINFALL QUALITY-CONTROL AUDIT")
print("Expected municipalities:", len(municipalities))
print("Expected days per municipality:", EXPECTED_DAYS)
print(
    "Expected total observations:",
    len(municipalities) * EXPECTED_DAYS
)

# Count available municipality CSV files
csv_files = list(
    RAINFALL_DIR.glob("*_rainfall_1981_2009.csv")
)

print("\nCSV files found:", len(csv_files))



#- Validate all municipality CSV files

import math
from datetime import date, timedelta

START_DATE = date(1981, 1, 1)
END_DATE = date(2009, 12, 31)

# Generate the complete set of expected dates
expected_dates = set()

current_date = START_DATE

while current_date <= END_DATE:
    expected_dates.add(current_date.isoformat())
    current_date += timedelta(days=1)

valid_municipalities = 0
invalid_municipalities = []
total_observations = 0

for municipality in municipalities:

    municipality_id = municipality["id"]
    municipality_name = municipality["nombre"]

    csv_file = RAINFALL_DIR / (
        f"{municipality_id}_rainfall_1981_2009.csv"
    )

    if not csv_file.exists():
        invalid_municipalities.append(
            (municipality_name, "Missing CSV file")
        )
        continue

    try:
        with open(csv_file, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        dates = set()
        duplicate_dates = 0
        invalid_values = 0
        wrong_ids = 0

        for row in rows:

            observation_date = row["fecha"]

            if observation_date in dates:
                duplicate_dates += 1

            dates.add(observation_date)

            if row["municipio_id"] != municipality_id:
                wrong_ids += 1

            rainfall = float(row["precipitacion_mm"])

            if not math.isfinite(rainfall) or rainfall < 0:
                invalid_values += 1

        missing_dates = expected_dates - dates
        unexpected_dates = dates - expected_dates

        is_valid = (
            len(rows) == EXPECTED_DAYS
            and duplicate_dates == 0
            and invalid_values == 0
            and wrong_ids == 0
            and len(missing_dates) == 0
            and len(unexpected_dates) == 0
        )

        if is_valid:
            valid_municipalities += 1
            total_observations += len(rows)
        else:
            invalid_municipalities.append(
                (municipality_name, "Data validation failed")
            )

    except (OSError, ValueError, KeyError, TypeError) as error:
        invalid_municipalities.append(
            (municipality_name, str(error))
        )

print("\nFINAL QUALITY-CONTROL RESULTS")
print("Valid municipalities:", valid_municipalities)
print("Invalid municipalities:", len(invalid_municipalities))
print("Validated observations:", total_observations)

if invalid_municipalities:
    print("\nMunicipalities requiring review:")

    for name, reason in invalid_municipalities:
        print(name, "-", reason)

else:
    print("\nALL MUNICIPALITIES PASSED VALIDATION")
