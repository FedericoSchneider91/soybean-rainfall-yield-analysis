#  - Validate the complete study-period dataset

import csv
import json
from pathlib import Path
from datetime import date

PROJECT_DIR = Path(__file__).resolve().parent.parent

COORDINATES_FILE = (
    PROJECT_DIR / "Data" / "coordenadas_municipios.json"
)

DATA_DIR = (
    PROJECT_DIR / "Data" / "raw" / "study_period_2010_2020"
)

START_DATE = date(2010, 1, 1)
END_DATE = date(2020, 12, 31)

EXPECTED_DAYS = (END_DATE - START_DATE).days + 1

# - Load the municipality list correctly

with open(COORDINATES_FILE, "r", encoding="utf-8") as file:
    coordinates_data = json.load(file)

municipalities = coordinates_data["municipios"]

print("\nCORRECTED MUNICIPALITY LOADING")
print("Municipalities loaded:", len(municipalities))
print("First municipality:", municipalities[0]["nombre"])
print("Last municipality:", municipalities[-1]["nombre"])

print("\nINDEPENDENT DATASET VALIDATION")
print("Municipalities:", len(municipalities))
print("Expected days per municipality:", EXPECTED_DAYS)
print(
    "Expected total observations:",
    len(municipalities) * EXPECTED_DAYS
)

existing_files = list(
    DATA_DIR.glob("*_rainfall_2010_2020.csv")
)

print("CSV files found:", len(existing_files))


# - Investigate municipality count

print("\nCOORDINATES FILE CHECK")
print("File:", COORDINATES_FILE)
print("Municipalities loaded:", len(municipalities))


# - Inspect the coordinates JSON structure

print("\nJSON STRUCTURE CHECK")
print("Data type:", type(municipalities).__name__)

if isinstance(municipalities, dict):
    print("Top-level keys:", list(municipalities.keys()))

elif isinstance(municipalities, list):
    print("Number of municipalities:", len(municipalities))
    print("First municipality:", municipalities[0])


# - Verify municipality CSV coverage

missing_files = []
expected_filenames = set()

for municipality in municipalities:

    filename = (
        f"{municipality['id']}_rainfall_2010_2020.csv"
    )

    expected_filenames.add(filename)

    csv_file = DATA_DIR / filename

    if not csv_file.exists():
        missing_files.append(municipality["nombre"])

actual_filenames = {
    file.name for file in existing_files
}

unexpected_files = actual_filenames - expected_filenames

print("\nMUNICIPALITY FILE COVERAGE")
print("Expected files:", len(municipalities))
print("Files found:", len(existing_files))
print("Missing municipality files:", len(missing_files))
print("Unexpected files:", len(unexpected_files))

if not missing_files and not unexpected_files:
    print("MUNICIPALITY FILE COVERAGE: PASSED")
else:
    print("MUNICIPALITY FILE COVERAGE: FAILED")
    print("Missing:", missing_files)
    print("Unexpected:", sorted(unexpected_files))

# - Prepare independent rainfall validation

import csv
from datetime import timedelta

# Generate the complete expected calendar
expected_dates = set()

current_date = START_DATE

while current_date <= END_DATE:
    expected_dates.add(current_date.isoformat())
    current_date += timedelta(days=1)

print("\nINDEPENDENT DAILY VALIDATION PREPARATION")
print("Expected dates:", len(expected_dates))
print("First date:", min(expected_dates))
print("Last date:", max(expected_dates))

# Prepare counters for the complete dataset
total_records = 0
missing_dates = 0
duplicate_dates = 0
invalid_values = 0
incorrect_municipality_ids = 0
invalid_files = 0

print("Validation counters initialized.")

#  - Independently validate Guamini CSV

municipality = municipalities[0]

csv_file = DATA_DIR / (
    f"{municipality['id']}_rainfall_2010_2020.csv"
)

observed_dates = set()
duplicate_count = 0
invalid_count = 0
incorrect_id_count = 0
record_count = 0

with open(csv_file, "r", newline="", encoding="utf-8") as file:

    reader = csv.DictReader(file)

    for row in reader:

        record_count += 1

        # Verify municipality identity
        if row["municipio_id"] != municipality["id"]:
            incorrect_id_count += 1

        # Verify unique dates
        day = row["fecha"]

        if day in observed_dates:
            duplicate_count += 1

        observed_dates.add(day)

        # Verify precipitation values
        try:
            rainfall = float(row["precipitacion_mm"])

            if not (0 <= rainfall < float("inf")):
                invalid_count += 1

        except (ValueError, TypeError):
            invalid_count += 1

missing = expected_dates - observed_dates
unexpected = observed_dates - expected_dates

print("\nINDEPENDENT VALIDATION - GUAMINI")
print("Records:", record_count)
print("Missing dates:", len(missing))
print("Unexpected dates:", len(unexpected))
print("Duplicate dates:", duplicate_count)
print("Invalid rainfall values:", invalid_count)
print("Incorrect municipality IDs:", incorrect_id_count)

passed = (
    record_count == EXPECTED_DAYS
    and len(missing) == 0
    and len(unexpected) == 0
    and duplicate_count == 0
    and invalid_count == 0
    and incorrect_id_count == 0
)

if passed:
    print("GUAMINI INDEPENDENT VALIDATION: PASSED")
else:
    print("GUAMINI INDEPENDENT VALIDATION: FAILED")


# - Validate all 135 municipalities

total_records = 0
total_missing = 0
total_unexpected = 0
total_duplicates = 0
total_invalid = 0
total_incorrect_ids = 0
total_incorrect_names = 0
failed_municipalities = []

expected_columns = [
    "municipio_id",
    "municipio_nombre",
    "fecha",
    "precipitacion_mm"
]

for municipality in municipalities:

    csv_file = DATA_DIR / (
        f"{municipality['id']}_rainfall_2010_2020.csv"
    )

    observed_dates = set()
    duplicates = 0
    invalid = 0
    incorrect_ids = 0
    incorrect_names = 0
    records = 0
    file_error = False

    try:
        with open(csv_file, "r", newline="", encoding="utf-8") as file:

            reader = csv.DictReader(file)

            if reader.fieldnames != expected_columns:
                file_error = True
            else:
                for row in reader:

                    records += 1

                    if row["municipio_id"] != municipality["id"]:
                        incorrect_ids += 1

                    if row["municipio_nombre"] != municipality["nombre"]:
                        incorrect_names += 1

                    day = row["fecha"]

                    if day in observed_dates:
                        duplicates += 1

                    observed_dates.add(day)

                    try:
                        rainfall = float(row["precipitacion_mm"])

                        if not (0 <= rainfall < float("inf")):
                            invalid += 1

                    except (ValueError, TypeError):
                        invalid += 1

    except (OSError, UnicodeError, csv.Error):
        file_error = True

    missing = expected_dates - observed_dates
    unexpected = observed_dates - expected_dates

    total_records += records
    total_missing += len(missing)
    total_unexpected += len(unexpected)
    total_duplicates += duplicates
    total_invalid += invalid
    total_incorrect_ids += incorrect_ids
    total_incorrect_names += incorrect_names

    if (
        file_error
        or records != EXPECTED_DAYS
        or missing
        or unexpected
        or duplicates
        or invalid
        or incorrect_ids
        or incorrect_names
    ):
        failed_municipalities.append(municipality["nombre"])

print("\nCOMPLETE DATASET VALIDATION")
print("Municipalities checked:", len(municipalities))
print("Total records:", total_records)
print("Expected records:", len(municipalities) * EXPECTED_DAYS)
print("Missing dates:", total_missing)
print("Unexpected dates:", total_unexpected)
print("Duplicate dates:", total_duplicates)
print("Invalid rainfall values:", total_invalid)
print("Incorrect municipality IDs:", total_incorrect_ids)
print("Incorrect municipality names:", total_incorrect_names)
print("Municipalities with errors:", len(failed_municipalities))

if (
    total_records == len(municipalities) * EXPECTED_DAYS
    and not failed_municipalities
):
    print("COMPLETE DATASET VALIDATION: PASSED")
else:
    print("COMPLETE DATASET VALIDATION: FAILED")
    print("Municipalities requiring review:", failed_municipalities)



