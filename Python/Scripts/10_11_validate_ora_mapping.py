# - Independent ORA mapping validation

import csv
from collections import Counter
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

MAPPING_FILE = (
    PROJECT_DIR / "Data" / "processed"
    / "municipality_ora_mapping.csv"
)

expected_regions = {
    "Buenos Aires Norte": 37,
    "Buenos Aires Oeste": 9,
    "Cuenca del Salado y Depresion de Laprida": 36,
    "Buenos Aires Sudoeste": 11,
    "Mar y Sierras": 8
}

with open(MAPPING_FILE, "r", encoding="utf-8-sig",
          newline="") as file:
    rows = list(csv.DictReader(file))

region_counts = Counter()
invalid_rows = []
municipality_ids = []

for row in rows:
    municipality_id = row["municipio_id"]
    region = row["ora_zone"]
    status = row["assignment_status"]

    municipality_ids.append(municipality_id)

    if region in expected_regions:
        region_counts[region] += 1

        if status != "working_assignment":
            invalid_rows.append(municipality_id)

    elif region == "":
        region_counts["Unassigned"] += 1

        if status != "unassigned":
            invalid_rows.append(municipality_id)

    else:
        invalid_rows.append(municipality_id)

print("\nINDEPENDENT ORA MAPPING VALIDATION")
print("Total rows:", len(rows))
print("Unique municipality IDs:", len(set(municipality_ids)))

for region, expected in expected_regions.items():
    print(
        region,
        "- Actual:", region_counts[region],
        "- Expected:", expected
    )

print("Unassigned:", region_counts["Unassigned"])
print("Invalid rows:", len(invalid_rows))

passed = (
    len(rows) == 135
    and len(set(municipality_ids)) == 135
    and all(
        region_counts[region] == expected
        for region, expected in expected_regions.items()
    )
    and region_counts["Unassigned"] == 34
    and not invalid_rows
)

if passed:
    print("INDEPENDENT ORA MAPPING VALIDATION: PASSED")
else:
    print("INDEPENDENT ORA MAPPING VALIDATION: FAILED")
    print("Invalid municipality IDs:", invalid_rows)

    # - Inspect municipality assignments

print("\nMUNICIPALITY ASSIGNMENT INSPECTION")

for region in expected_regions:

    print("\nREGION:", region)

    region_municipalities = sorted(
        row["municipio_nombre"]
        for row in rows
        if row["ora_zone"] == region
    )

    for name in region_municipalities:
        print(" -", name)

print("\nUNASSIGNED MUNICIPALITIES")

unassigned_names = sorted(
    row["municipio_nombre"]
    for row in rows
    if row["assignment_status"] == "unassigned"
)

for name in unassigned_names:
    print(" -", name)

print("\nSTEP 30.1.10: INSPECTION COMPLETED")



