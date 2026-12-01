# PROJECT: Rainfall & Soybean Yield in Buenos Aires
# Study-period rainfall collection
# Source: NASA POWER
# Campaigns: 2010/11 to 2019/20
# Download window: 2010-01-01 to 2020-12-31
import math
from datetime import timedelta
import requests
import csv
import json
from pathlib import Path
from datetime import date

# Define project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent

COORDINATES_FILE = (
    PROJECT_DIR / "Data" / "coordenadas_municipios.json"
)

OUTPUT_DIR = (
    PROJECT_DIR / "Data" / "raw" / "study_period_2010_2020"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load municipality coordinates
with open(COORDINATES_FILE, "r", encoding="utf-8") as file:
    coordinates_data = json.load(file)

municipalities = coordinates_data["municipios"]

# Define download period
START_DATE = "20100101"
END_DATE = "20201231"

# Calculate expected observations
expected_days = (
    date(2020, 12, 31) - date(2010, 1, 1)
).days + 1

print("STUDY-PERIOD RAINFALL COLLECTION")
print("Municipalities:", len(municipalities))
print("Start date:", START_DATE)
print("End date:", END_DATE)
print("Expected days per municipality:", expected_days)
print(
    "Expected total observations:",
    len(municipalities) * expected_days
)


# - Download daily rainfall from NASA POWER

NASA_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"


def download_rainfall(municipality):

    # Define the NASA POWER API parameters
    params = {
        "parameters": "PRECTOTCORR",
        "community": "AG",
        "longitude": municipality["centroide_lon"],
        "latitude": municipality["centroide_lat"],
        "start": START_DATE,
        "end": END_DATE,
        "format": "JSON",
        "time-standard": "LST"
    }

    # Request daily rainfall observations
    response = requests.get(
        NASA_URL,
        params=params,
        timeout=120
    )

    # Raise an error if the request fails
    response.raise_for_status()

    # Convert the response to Python data
    data = response.json()

    # Extract daily precipitation observations
    rainfall = data["properties"]["parameter"]["PRECTOTCORR"]

    return rainfall, response.url


# - Test the download for one municipality

test_municipality = municipalities[0]

print("\nSTUDY-PERIOD DOWNLOAD TEST")
print("Municipality:", test_municipality["nombre"])

rainfall, request_url = download_rainfall(test_municipality)

print("Daily records received:", len(rainfall))
print("Expected daily records:", expected_days)

print("\nFirst five observations:")

for day, value in sorted(rainfall.items())[:5]:
    print(day, ":", value, "mm")

    
#  - Validate study-period rainfall

def validate_rainfall(rainfall):

    start = date(2010, 1, 1)
    end = date(2020, 12, 31)

    expected_dates = set()
    current_date = start

    while current_date <= end:
        expected_dates.add(current_date.strftime("%Y%m%d"))
        current_date += timedelta(days=1)

    actual_dates = set(rainfall.keys())

    missing_dates = expected_dates - actual_dates
    unexpected_dates = actual_dates - expected_dates

    invalid_values = sum(
        1
        for value in rainfall.values()
        if (
            not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
        )
    )

    print("\nSTUDY-PERIOD RAINFALL VALIDATION")
    print("Expected dates:", len(expected_dates))
    print("Actual dates:", len(actual_dates))
    print("Missing dates:", len(missing_dates))
    print("Unexpected dates:", len(unexpected_dates))
    print("Invalid rainfall values:", invalid_values)

    is_valid = (
        len(missing_dates) == 0
        and len(unexpected_dates) == 0
        and invalid_values == 0
    )

    if is_valid:
        print("RAINFALL VALIDATION: PASSED")
    else:
        print("RAINFALL VALIDATION: FAILED")

    return is_valid


# Validate the Guamini test data already downloaded
validate_rainfall(rainfall)

#  - Save validated rainfall observations

def save_rainfall(municipality, rainfall, output_file):

    temporary_file = output_file.with_suffix(".tmp")

    with open(
        temporary_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "municipio_id",
            "municipio_nombre",
            "fecha",
            "precipitacion_mm"
        ])

        for day, value in sorted(rainfall.items()):

            writer.writerow([
                municipality["id"],
                municipality["nombre"],
                f"{day[:4]}-{day[4:6]}-{day[6:8]}",
                value
            ])

    temporary_file.replace(output_file)


# Export the validated Guamini test data

if validate_rainfall(rainfall):

    output_file = OUTPUT_DIR / (
        f"{test_municipality['id']}_rainfall_2010_2020.csv"
    )

    save_rainfall(test_municipality, rainfall, output_file)

    print("\nSTUDY-PERIOD CSV EXPORT")
    print("Municipality:", test_municipality["nombre"])
    print("Records saved:", len(rainfall))
    print("Output file:", output_file)
    print("CSV EXPORT: COMPLETED")

    # - Validate an existing rainfall CSV

def validate_existing_csv(output_file, municipality):

    if not output_file.exists():
        return False

    try:
        with open(
            output_file,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:
            reader = csv.DictReader(file)
            rows = list(reader)

            expected_columns = [
                "municipio_id",
                "municipio_nombre",
                "fecha",
                "precipitacion_mm"
            ]

            if reader.fieldnames != expected_columns:
                return False

        if len(rows) != expected_days:
            return False

        rainfall_from_csv = {}

        for row in rows:

            if row["municipio_id"] != municipality["id"]:
                return False

            if row["municipio_nombre"] != municipality["nombre"]:
                return False

            day = row["fecha"].replace("-", "")

            if day in rainfall_from_csv:
                return False

            rainfall_from_csv[day] = float(
                row["precipitacion_mm"]
            )

        return validate_rainfall(rainfall_from_csv)

    except (OSError, ValueError, KeyError, TypeError):
        return False


# Test the saved Guamini CSV

print("\nSAVED CSV VALIDATION TEST")

csv_valid = validate_existing_csv(
    output_file,
    test_municipality
)

if csv_valid:
    print("SAVED CSV VALIDATION: PASSED")
else:
    print("SAVED CSV VALIDATION: FAILED")



#  - Prepare the download log

import time

LOG_FILE = OUTPUT_DIR / "study_period_download_log.csv"

LOG_COLUMNS = [
    "municipio_id",
    "municipio_nombre",
    "status",
    "records",
    "request_url",
    "error"
]

# Create the log only if it does not already exist
if not LOG_FILE.exists():

    with open(
        LOG_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)
        writer.writerow(LOG_COLUMNS)

print("\nDOWNLOAD LOG PREPARATION")
print("Log file:", LOG_FILE)
print("Log ready:", LOG_FILE.exists())

# - Check existing municipality files

existing_valid = 0
missing_files = 0
invalid_files = 0

for municipality in municipalities:

    output_file = OUTPUT_DIR / (
        f"{municipality['id']}_rainfall_2010_2020.csv"
    )

    if not output_file.exists():
        missing_files += 1
        continue

    try:
        if validate_existing_csv(output_file, municipality):
            existing_valid += 1
        else:
            invalid_files += 1

    except (OSError, ValueError, KeyError, TypeError):
        invalid_files += 1

print("\nEXISTING CSV FILE CHECK")
print("Valid existing files:", existing_valid)
print("Missing files:", missing_files)
print("Invalid existing files:", invalid_files)


# - Download and validate one municipality

def process_municipality(municipality):

    municipality_id = municipality["id"]
    municipality_name = municipality["nombre"]

    output_file = OUTPUT_DIR / (
        f"{municipality_id}_rainfall_2010_2020.csv"
    )

    # Skip previously downloaded and validated files
    if output_file.exists():

        if validate_existing_csv(output_file, municipality):
            print(f"SKIPPED: {municipality_name}")
            return "skipped"

    # Try downloading up to three times
    for attempt in range(1, 4):

        try:
            print(
                f"Downloading {municipality_name} "
                f"(attempt {attempt}/3)"
            )

            rainfall, request_url = download_rainfall(
                municipality
            )

            if not validate_rainfall(rainfall):
                raise ValueError("Rainfall validation failed")

            # Save to a temporary file first
            temporary_file = output_file.with_suffix(".tmp")

            save_rainfall(
                municipality,
                rainfall,
                temporary_file
            )

            # Verify the saved temporary CSV
            if not validate_existing_csv(
                temporary_file, municipality
            ):
                raise ValueError("Saved CSV validation failed")

            # Replace the final file only after validation
            temporary_file.replace(output_file)

            # Record successful download
            with open(
                LOG_FILE, "a", newline="", encoding="utf-8"
            ) as file:

                writer = csv.writer(file)
                writer.writerow([
                    municipality_id,
                    municipality_name,
                    "success",
                    len(rainfall),
                    request_url,
                    ""
                ])

            print(f"SUCCESS: {municipality_name}")
            return "success"

        except (requests.RequestException,
                OSError, ValueError, KeyError,
                TypeError) as error:

            print(f"Attempt {attempt} failed: {error}")

            if attempt < 3:
                time.sleep(10 * attempt)

    # Record final failure
    with open(
        LOG_FILE, "a", newline="", encoding="utf-8"
    ) as file:

        writer = csv.writer(file)
        writer.writerow([
            municipality_id,
            municipality_name,
            "failed",
            0,
            "",
            "All three attempts failed"
        ])

    print(f"FAILED: {municipality_name}")
    return "failed"

#  - Test automatic skipping

print("\nAUTOMATIC SKIP TEST")

test_municipality = municipalities[0]

result = process_municipality(test_municipality)

print("Municipality:", test_municipality["nombre"])
print("Processing result:", result)

# - Test a new municipality download

print("\nNEW MUNICIPALITY DOWNLOAD TEST")

second_municipality = municipalities[1]

result = process_municipality(second_municipality)

print("Municipality:", second_municipality["nombre"])
print("Processing result:", result)

# - Complete study-period rainfall collection

print("\nCOMPLETE STUDY-PERIOD RAINFALL COLLECTION")

results = {
    "success": 0,
    "skipped": 0,
    "failed": 0
}

total_municipalities = len(municipalities)

for index, municipality in enumerate(municipalities, start=1):

    print(
        f"\n[{index}/{total_municipalities}] "
        f"{municipality['nombre']}"
    )

    result = process_municipality(municipality)

    results[result] += 1

    print("Progress:", index, "/", total_municipalities)

    # Pause between requests to avoid excessive API traffic
    if result != "skipped":
        time.sleep(2)

print("\nFINAL DOWNLOAD SUMMARY")

for status, count in results.items():
    print(f"{status}: {count}")

print("Total municipalities:", total_municipalities)
print("Expected daily observations:", total_municipalities * expected_days)
