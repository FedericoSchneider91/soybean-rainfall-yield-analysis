# PROJECT: Rainfall & Soybean Yield in Buenos Aires
# Historical monthly rainfall baseline validation
# Reference period: 1981-2009

import csv
from pathlib import Path

# Define project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent

BASELINE_FILE = (
    PROJECT_DIR / "Data" /
    "historical_monthly_rainfall_baseline.csv"
)

# Read the historical monthly baseline
with open(
    BASELINE_FILE,
    "r",
    newline="",
    encoding="utf-8"
) as file:

    reader = csv.DictReader(file)
    baseline_rows = list(reader)

print("HISTORICAL MONTHLY BASELINE VALIDATION")
print("CSV file:", BASELINE_FILE)
print("Records found:", len(baseline_rows))
print("Expected records:", 135 * 12)

# - Validate municipality and month coverage

from collections import Counter

# Inspect the CSV column names
print("\nCSV columns:")
print(list(baseline_rows[0].keys()))

# Display one example record
print("\nFirst baseline record:")
print(baseline_rows[0])

# Count unique municipalities
municipality_ids = set(
    row["municipio_id"] for row in baseline_rows
)

print("\nMunicipalities found:", len(municipality_ids))

# Count records for each municipality
records_per_municipality = Counter(
    row["municipio_id"] for row in baseline_rows
)

municipalities_with_wrong_count = [
    municipality_id
    for municipality_id, count
    in records_per_municipality.items()
    if count != 12
]

print(
    "Municipalities without exactly 12 records:",
    len(municipalities_with_wrong_count)
)

# - Validate months and rainfall values

import math

expected_months = set(range(1, 13))

months_by_municipality = {}
duplicate_months = 0
invalid_rainfall = 0
invalid_reference_periods = 0

for row in baseline_rows:

    municipality_id = row["municipio_id"]
    month = int(row["mes"])
    rainfall = float(row["precipitacion_media_mensual_mm"])

    # Create a set of months for each municipality
    if municipality_id not in months_by_municipality:
        months_by_municipality[municipality_id] = set()

    # Detect duplicate months
    if month in months_by_municipality[municipality_id]:
        duplicate_months += 1

    months_by_municipality[municipality_id].add(month)

    # Check rainfall values
    if not math.isfinite(rainfall) or rainfall < 0:
        invalid_rainfall += 1

    # Check historical reference period
    if (
        row["periodo_inicio"] != "1981"
        or row["periodo_fin"] != "2009"
        or row["anios_referencia"] != "29"
    ):
        invalid_reference_periods += 1

# Identify municipalities missing any calendar month
municipalities_with_missing_months = [
    municipality_id
    for municipality_id, months
    in months_by_municipality.items()
    if months != expected_months
]

print("\nMONTHLY BASELINE QUALITY CONTROL")
print("Duplicate municipality-month records:", duplicate_months)
print(
    "Municipalities with missing or unexpected months:",
    len(municipalities_with_missing_months)
)
print("Invalid rainfall values:", invalid_rainfall)
print("Invalid reference periods:", invalid_reference_periods)

if (
    len(baseline_rows) == 1620
    and len(municipality_ids) == 135
    and not municipalities_with_wrong_count
    and duplicate_months == 0
    and not municipalities_with_missing_months
    and invalid_rainfall == 0
    and invalid_reference_periods == 0
):
    print("\nMONTHLY BASELINE STRUCTURAL VALIDATION: PASSED")
else:
    print("\nMONTHLY BASELINE STRUCTURAL VALIDATION: FAILED")

# - Independently verify Guamini's January baseline

from collections import defaultdict

RAINFALL_DIR = (
    PROJECT_DIR / "Data" / "raw" / "baseline_1981_2009"
)

# Guamini municipality ID
municipality_id = "060399"

daily_file = RAINFALL_DIR / (
    f"{municipality_id}_rainfall_1981_2009.csv"
)

# Calculate January rainfall total for each year
january_totals = defaultdict(float)

with open(daily_file, "r", newline="", encoding="utf-8") as file:

    reader = csv.DictReader(file)

    for row in reader:

        observation_date = row["fecha"]
        year = int(observation_date[:4])
        month = int(observation_date[5:7])

        if month == 1:
            january_totals[year] += float(row["precipitacion_mm"])

# Calculate the 29-year average
calculated_average = sum(january_totals.values()) / 29

# Find the exported baseline value
exported_average = next(
    float(row["precipitacion_media_mensual_mm"])
    for row in baseline_rows
    if row["municipio_id"] == municipality_id
    and int(row["mes"]) == 1
)

difference = abs(calculated_average - exported_average)

print("\nINDEPENDENT MATHEMATICAL VERIFICATION")
print("Municipality: Guamini")
print("Calendar month: January")
print("Historical years:", len(january_totals))
print("Calculated average:", round(calculated_average, 4), "mm")
print("Exported average:", round(exported_average, 4), "mm")
print("Absolute difference:", round(difference, 8), "mm")

if len(january_totals) == 29 and difference < 0.0001:
    print("MATHEMATICAL VERIFICATION: PASSED")
else:
    print("MATHEMATICAL VERIFICATION: FAILED")



# - Verify all historical monthly averages

failed_calculations = []
verified_records = 0

for municipality_id in municipality_ids:

    daily_file = RAINFALL_DIR / (
        f"{municipality_id}_rainfall_1981_2009.csv"
    )

    # Calculate rainfall totals for each year and month
    monthly_totals = defaultdict(float)

    with open(
        daily_file,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            observation_date = row["fecha"]

            year = int(observation_date[:4])
            month = int(observation_date[5:7])

            monthly_totals[(year, month)] += float(
                row["precipitacion_mm"]
            )

    # Compare all 12 historical monthly averages
    for month in range(1, 13):

        annual_totals = [
            monthly_totals[(year, month)]
            for year in range(1981, 2010)
        ]

        calculated_average = sum(annual_totals) / 29

        exported_average = next(
            float(row["precipitacion_media_mensual_mm"])
            for row in baseline_rows
            if row["municipio_id"] == municipality_id
            and int(row["mes"]) == month
        )

        difference = abs(
            calculated_average - exported_average
        )

        if difference < 0.0001:
            verified_records += 1
        else:
            failed_calculations.append(
                (municipality_id, month, difference)
            )

print("\nFINAL MATHEMATICAL VERIFICATION")
print("Expected monthly averages:", 135 * 12)
print("Successfully verified:", verified_records)
print("Failed calculations:", len(failed_calculations))

if verified_records == 1620 and not failed_calculations:
    print("\nALL HISTORICAL MONTHLY AVERAGES VERIFIED")
else:
    print("\nMATHEMATICAL VERIFICATION REQUIRES REVIEW")
    print("First failures:", failed_calculations[:10])

