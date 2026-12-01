# PROJECT: Rainfall & Soybean Yield in Buenos Aires
# Historical rainfall collection
# Source: NASA POWER
# Period: 1981-2009
# Geographic coverage: 135 municipality centroids

import json
import csv
import time
import math

from pathlib import Path
from datetime import date, datetime, timedelta

import requests

# Define project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent

COORDINATES_FILE = (
    PROJECT_DIR / "Data" / "coordenadas_municipios.json"
)

OUTPUT_DIR = PROJECT_DIR / "Data" / "raw" / "baseline_1981_2009"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Read municipality coordinates
with open(COORDINATES_FILE, "r", encoding="utf-8") as file:
    coordinates_data = json.load(file)

municipalities = coordinates_data["municipios"]

# Define the historical reference period
START_DATE = "19810101"
END_DATE = "20091231"

# Calculate expected observations
expected_days = (
    date(2009, 12, 31) - date(1981, 1, 1)
).days + 1

print("HISTORICAL RAINFALL COLLECTION")
print("Municipalities:", len(municipalities))
print("Start date:", START_DATE)
print("End date:", END_DATE)
print("Expected days per municipality:", expected_days)
print("Expected total records:",
      len(municipalities) * expected_days)


# Download daily rainfall from NASA POWER

NASA_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"


def download_rainfall(municipality):

    # Define the NASA API parameters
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

    # Request rainfall observations
    response = requests.get(
        NASA_URL,
        params=params,
        timeout=120
    )

    # Raise an error if NASA rejects the request
    response.raise_for_status()

    # Convert NASA's response into Python data
    data = response.json()

    # Extract daily precipitation
    rainfall = data["properties"]["parameter"]["PRECTOTCORR"]

    return rainfall, response.url



# Validate daily rainfall observations


def validate_rainfall(rainfall, verbose=True):

    # Generate all expected dates
    start = datetime.strptime(START_DATE, "%Y%m%d")
    end = datetime.strptime(END_DATE, "%Y%m%d")

    expected_dates = set()

    current_date = start

    while current_date <= end:
        expected_dates.add(current_date.strftime("%Y%m%d"))
        current_date += timedelta(days=1)

    # Extract dates returned by NASA
    actual_dates = set(rainfall.keys())

    # Compare expected and actual dates
    missing_dates = expected_dates - actual_dates
    unexpected_dates = actual_dates - expected_dates

    # Count invalid precipitation values
    invalid_values = sum(
        1
        for value in rainfall.values()
        if (
            not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
        )
    )

    # Display validation results
    if verbose:
        print("\nDETAILED DATA VALIDATION")
        print("Expected dates:", len(expected_dates))
        print("Actual dates:", len(actual_dates))
        print("Missing dates:", len(missing_dates))
        print("Unexpected dates:", len(unexpected_dates))
        print("Invalid rainfall values:", invalid_values)

    # Return validation status
    return (
        len(missing_dates) == 0
        and len(unexpected_dates) == 0
        and invalid_values == 0
    )

# Save validated rainfall observations to CSV

def save_rainfall(municipality, rainfall, output_file):

    # Create a temporary file
    temporary_file = output_file.with_suffix(".tmp")

    with open(
        temporary_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        # Write column headers
        writer.writerow([
            "municipio_id",
            "municipio_nombre",
            "fecha",
            "precipitacion_mm"
        ])

        # Write observations in chronological order
        for day, value in sorted(rainfall.items()):

            writer.writerow([
                municipality["id"],
                municipality["nombre"],
                f"{day[:4]}-{day[4:6]}-{day[6:8]}",
                value
            ])

    # Rename the completed temporary file
    temporary_file.replace(output_file)


# Check whether an existing CSV is complete and valid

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

        # Verify the CSV structure
        expected_columns = [
            "municipio_id",
            "municipio_nombre",
            "fecha",
            "precipitacion_mm"
        ]

        if reader.fieldnames != expected_columns:
            return False

        # Check the expected number of observations
        if len(rows) != expected_days:
            return False

        # Check municipality identifiers
        if any(
            row["municipio_id"] != municipality["id"]
            for row in rows
        ):
            return False

        # Reconstruct rainfall observations
        rainfall = {}

        for row in rows:

            day = row["fecha"].replace("-", "")

            # Reject duplicate dates
            if day in rainfall:
                return False

            rainfall[day] = float(row["precipitacion_mm"])

        # Reuse our detailed validation function
        return validate_rainfall(rainfall, verbose=False)

    except (OSError, ValueError, KeyError, TypeError):
        return False


# STEP 20 - Prepare the download log

LOG_FILE = OUTPUT_DIR / "download_log.csv"

log_columns = [
    "timestamp",
    "municipio_id",
    "municipio_nombre",
    "status",
    "records",
    "request_url",
    "error"
]

# Create the log only if it does not already exist
if not LOG_FILE.exists() or LOG_FILE.stat().st_size == 0:

    with open(
        LOG_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)
        writer.writerow(log_columns)

print("\nDownload log ready:", LOG_FILE)

# Download historical rainfall for all municipalities

TOTAL_MUNICIPALITIES = len(municipalities)

for index, municipality in enumerate(
    municipalities, start=1
):

    municipality_id = municipality["id"]
    municipality_name = municipality["nombre"]

    output_file = OUTPUT_DIR / (
        f"{municipality_id}_rainfall_1981_2009.csv"
    )

    print(f"\n[{index}/{TOTAL_MUNICIPALITIES}] {municipality_name}")

    # Skip only previously validated files
    if validate_existing_csv(output_file, municipality):
        print("Existing CSV validated. Skipping download.")
        continue

    # Retry unsuccessful downloads up to three times
    for attempt in range(1, 4):

        request_url = ""

        try:
            print(f"Download attempt {attempt}/3")

            rainfall, request_url = download_rainfall(municipality)

            if not validate_rainfall(rainfall, verbose=False):
                raise ValueError("Rainfall validation failed")

            save_rainfall(municipality, rainfall, output_file)

            if not validate_existing_csv(output_file, municipality):
                raise ValueError("Saved CSV validation failed")

            # Record successful download
            with open(LOG_FILE, "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([
                    datetime.now().isoformat(timespec="seconds"),
                    municipality_id,
                    municipality_name,
                    "success",
                    len(rainfall),
                    request_url,
                    ""
                ])

            print("Download and CSV validation: PASSED")
            break

        except (requests.RequestException, ValueError, KeyError,
                TypeError, OSError) as error:

            print(f"Attempt failed: {error}")

            if attempt == 3:

                with open(LOG_FILE, "a", newline="", encoding="utf-8") as file:
                    writer = csv.writer(file)
                    writer.writerow([
                        datetime.now().isoformat(timespec="seconds"),
                        municipality_id,
                        municipality_name,
                        "failed",
                        0,
                        request_url,
                        str(error)
                    ])

                print("All three attempts failed.")

            else:
                time.sleep(10 * attempt)

    # Pause between municipality requests
    time.sleep(2)

print("\nHistorical rainfall download process finished.")


