# PROJECT: Rainfall & Soybean Yield in Buenos Aires
# - Historical monthly rainfall baseline
# Source: NASA POWER
# Reference period: 1981-2009

import json
import csv
from pathlib import Path
from collections import defaultdict

# Define project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent

COORDINATES_FILE = (
    PROJECT_DIR / "Data" / "coordenadas_municipios.json"
)

RAINFALL_DIR = (
    PROJECT_DIR / "Data" / "raw" / "baseline_1981_2009"
)

# Load municipality information
with open(COORDINATES_FILE, "r", encoding="utf-8") as file:
    coordinates_data = json.load(file)

municipalities = coordinates_data["municipios"]

print("HISTORICAL MONTHLY RAINFALL BASELINE")
print("Reference period: 1981-2009")
print("Municipalities:", len(municipalities))
print("Expected monthly baseline records:", len(municipalities) * 12)


# - Calculate monthly rainfall totals

def calculate_monthly_totals(csv_file):

    # Store rainfall totals by year and month
    monthly_totals = defaultdict(float)

    # Read daily rainfall observations
    with open(csv_file, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row in reader:

            # Extract year and month from the date
            observation_date = row["fecha"]

            year = int(observation_date[:4])
            month = int(observation_date[5:7])

            # Convert rainfall to a numeric value
            rainfall_mm = float(row["precipitacion_mm"])

            # Add daily rainfall to its corresponding month
            monthly_totals[(year, month)] += rainfall_mm

    return monthly_totals


# Test the calculation with the first municipality
test_municipality = municipalities[0]

test_file = RAINFALL_DIR / (
    f"{test_municipality['id']}_rainfall_1981_2009.csv"
)

monthly_totals = calculate_monthly_totals(test_file)

print("\nMONTHLY RAINFALL TEST")
print("Municipality:", test_municipality["nombre"])
print("Monthly totals calculated:", len(monthly_totals))

print("\nFirst five monthly totals:")

for year_month, rainfall_total in sorted(monthly_totals.items())[:5]:
    print(year_month, ":", round(rainfall_total, 2), "mm")


#- Calculate historical monthly averages

def calculate_monthly_baseline(monthly_totals):

    # Group monthly totals by calendar month
    rainfall_by_month = defaultdict(list)

    for (year, month), rainfall_total in monthly_totals.items():
        rainfall_by_month[month].append(rainfall_total)

    # Calculate the 29-year average for each month
    monthly_baseline = {}

    for month in range(1, 13):

        historical_totals = rainfall_by_month[month]

        if len(historical_totals) != 29:
            raise ValueError(
                f"Month {month}: expected 29 years, "
                f"found {len(historical_totals)}"
            )

        monthly_baseline[month] = (
            sum(historical_totals) / len(historical_totals)
        )

    return monthly_baseline


# Test the historical baseline for Guamini
monthly_baseline = calculate_monthly_baseline(monthly_totals)

print("\nHISTORICAL MONTHLY BASELINE TEST")
print("Municipality:", test_municipality["nombre"])
print("Calendar months calculated:", len(monthly_baseline))

for month, average_rainfall in sorted(monthly_baseline.items()):
    print(
        f"Month {month:02d}: "
        f"{average_rainfall:.2f} mm"
    )

# - Calculate and export all monthly baselines

OUTPUT_FILE = (
    PROJECT_DIR / "Data" / "historical_monthly_rainfall_baseline.csv"
)

baseline_records = []

for municipality in municipalities:

    municipality_id = municipality["id"]
    municipality_name = municipality["nombre"]

    csv_file = RAINFALL_DIR / (
        f"{municipality_id}_rainfall_1981_2009.csv"
    )

    # Calculate monthly totals for 1981-2009
    monthly_totals = calculate_monthly_totals(csv_file)

    if len(monthly_totals) != 348:
        raise ValueError(
            f"{municipality_name}: expected 348 monthly totals"
        )

    # Calculate the 29-year historical monthly averages
    monthly_baseline = calculate_monthly_baseline(monthly_totals)

    for month, average_rainfall in sorted(monthly_baseline.items()):

        baseline_records.append([
            municipality_id,
            municipality_name,
            month,
            1981,
            2009,
            29,
            round(average_rainfall, 4)
        ])

# Verify the expected number of records
expected_records = len(municipalities) * 12

if len(baseline_records) != expected_records:
    raise ValueError("Incorrect number of baseline records")

# Export results
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "municipio_id",
        "municipio_nombre",
        "mes",
        "periodo_inicio",
        "periodo_fin",
        "anios_referencia",
        "precipitacion_media_mensual_mm"
    ])

    writer.writerows(baseline_records)

print("\nHISTORICAL BASELINE EXPORT")
print("Municipalities processed:", len(municipalities))
print("Baseline records created:", len(baseline_records))
print("Output file:", OUTPUT_FILE)
print("Export: COMPLETED")
