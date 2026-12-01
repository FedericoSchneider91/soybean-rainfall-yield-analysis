# - Independently validate exported calendars

import csv
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

CALENDAR_FILE = (
    PROJECT_DIR
    / "Data"
    / "processed"
    / "soybean_campaign_calendars_2010_2020.csv"
)

with open(CALENDAR_FILE, "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

expected_campaigns = {
    f"{year}/{str(year + 1)[-2:]}"
    for year in range(2010, 2020)
}

combinations = {
    (row["campania"], row["ora_zone"])
    for row in rows
}

regions = {row["ora_zone"] for row in rows}
campaigns = {row["campania"] for row in rows}

print("\nINDEPENDENT CAMPAIGN CALENDAR VALIDATION")
print("Total records:", len(rows))
print("Unique combinations:", len(combinations))
print("Unique regions:", len(regions))
print("Unique campaigns:", len(campaigns))

valid = (
    len(rows) == 50
    and len(combinations) == 50
    and len(regions) == 5
    and campaigns == expected_campaigns
)

if valid:
    print("STEP 31.2.5: PASSED")
else:
    print("STEP 31.2.5: REVIEW REQUIRED")
