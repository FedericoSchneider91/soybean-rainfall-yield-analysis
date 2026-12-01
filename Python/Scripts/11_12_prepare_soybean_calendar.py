import csv
from pathlib import Path

# STEP 31.1.1 - Prepare working ORA soybean calendar

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / "Data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "soybean_regional_calendar.csv"

calendar = [
    ["Buenos Aires Norte", "PERG", "10-20", "03-23",
     "02-05", "03-13", "03-13", "03-23"],
    ["Buenos Aires Oeste", "TLAU", "11-15", "04-11",
     "02-03", "03-21", "03-31", "04-11"],
    ["Cuenca del Salado", "25MY", "11-01", "03-31",
     "01-19", "03-05", "03-21", "03-31"],
    ["Buenos Aires Sudoeste", "BBLA", "11-12", "04-10",
     "02-11", "03-27", "04-01", "04-10"],
    ["Mar y Sierras", "BALC", "11-12", "04-10",
     "02-11", "03-27", "04-01", "04-10"]
]

columns = [
    "region",
    "ora_zone",
    "crop_start",
    "crop_end",
    "D_start",
    "D_end",
    "E_start",
    "E_end",
    "verification_status"
]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(columns)

    for row in calendar:
        writer.writerow(row + ["pending_source_verification"])

print("\nORA SOYBEAN CALENDAR PREPARATION")
print("Regions:", len(calendar))
print("Output file:", OUTPUT_FILE)
print("Status: Pending ORA Figure 47 verification")
print("STEP 31.1.1: COMPLETED")

# - Validate the regional calendar

from datetime import datetime

with open(OUTPUT_FILE, "r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    calendar_rows = list(reader)

expected_zones = {"PERG", "TLAU", "25MY", "BBLA", "BALC"}

actual_zones = {row["ora_zone"] for row in calendar_rows}

errors = []

if len(calendar_rows) != 5:
    errors.append("Expected exactly five calendar rows.")

if actual_zones != expected_zones:
    errors.append("ORA zone identifiers do not match.")

if len(actual_zones) != len(calendar_rows):
    errors.append("Duplicate ORA zones detected.")

for row in calendar_rows:
    zone = row["ora_zone"]

    try:
        # Use a reference season spanning two calendar years.
        def make_date(value):
            month, day = map(int, value.split("-"))
            year = 2010 if month >= 7 else 2011
            return datetime(year, month, day)

        crop_start = make_date(row["crop_start"])
        crop_end = make_date(row["crop_end"])
        d_start = make_date(row["D_start"])
        d_end = make_date(row["D_end"])
        e_start = make_date(row["E_start"])
        e_end = make_date(row["E_end"])

        if not (
            crop_start <= d_start <= d_end <= crop_end
            and crop_start <= e_start <= e_end <= crop_end
        ):
            errors.append(f"{zone}: Invalid period boundaries.")

        if row["verification_status"] != "pending_source_verification":
            errors.append(f"{zone}: Unexpected verification status.")

    except (ValueError, TypeError) as error:
        errors.append(f"{zone}: Invalid date - {error}")

print("\nREGIONAL CALENDAR VALIDATION")
print("Calendar rows:", len(calendar_rows))
print("Unique ORA zones:", len(actual_zones))
print("Errors:", errors)

if not errors:
    print("REGIONAL CALENDAR STRUCTURE: PASSED")
else:
    print("REGIONAL CALENDAR STRUCTURE: REVIEW REQUIRED")

#  - Test calendar conversion for one campaign

from datetime import datetime

def campaign_date(month_day, campaign_start_year):
    month, day = map(int, month_day.split("-"))

    if month >= 7:
        year = campaign_start_year
    else:
        year = campaign_start_year + 1

    return datetime(year, month, day).date()


# Select the PERG regional calendar
perg_calendar = next(
    row for row in calendar_rows
    if row["ora_zone"] == "PERG"
)

campaign_year = 2010

print("\nPERG CALENDAR - CAMPAIGN 2010/11")

for field in [
    "crop_start",
    "crop_end",
    "D_start",
    "D_end",
    "E_start",
    "E_end"
]:
    converted_date = campaign_date(
        perg_calendar[field],
        campaign_year
    )

    print(field, ":", converted_date)

print("STEP 31.2.1: COMPLETED")

#  - Generate calendars for all campaigns

campaign_calendars = []

date_fields = [
    "crop_start",
    "crop_end",
    "D_start",
    "D_end",
    "E_start",
    "E_end"
]

for year in range(2010, 2020):

    campaign = f"{year}/{str(year + 1)[-2:]}"

    for region in calendar_rows:

        record = {
            "campania": campaign,
            "ora_zone": region["ora_zone"]
        }

        for field in date_fields:
            record[field] = campaign_date(
                region[field],
                year
            ).isoformat()

        campaign_calendars.append(record)


print("\nALL REGIONAL CAMPAIGN CALENDARS")
print("Total combinations:", len(campaign_calendars))
print("Expected combinations:", 5 * 10)

print("\nFIRST COMBINATION")
print(campaign_calendars[0])

print("\nLAST COMBINATION")
print(campaign_calendars[-1])

if len(campaign_calendars) == 50:
    print("STEP 31.2.2: PASSED")
else:
    print("STEP 31.2.2: REVIEW REQUIRED")


#  - Validate chronological consistency

chronology_errors = []

for record in campaign_calendars:

    dates = [
        record["crop_start"],
        record["D_start"],
        record["D_end"],
        record["E_start"],
        record["E_end"],
        record["crop_end"]
    ]

    if dates != sorted(dates):
        chronology_errors.append({
            "campania": record["campania"],
            "ora_zone": record["ora_zone"],
            "dates": dates
        })

print("\nREGIONAL CALENDAR CHRONOLOGY VALIDATION")
print("Calendars checked:", len(campaign_calendars))
print("Chronology errors:", len(chronology_errors))

for error in chronology_errors:
    print(error)

if len(campaign_calendars) == 50 and not chronology_errors:
    print("STEP 31.2.3: PASSED")
else:
    print("STEP 31.2.3: REVIEW REQUIRED")

# # STEP 31.2.4 - Export regional campaign calendars

CALENDAR_OUTPUT_FILE = (
    OUTPUT_DIR / "soybean_campaign_calendars_2010_2020.csv"
)

export_columns = [
    "campania",
    "ora_zone",
    "crop_start",
    "crop_end",
    "D_start",
    "D_end",
    "E_start",
    "E_end"
]

if len(campaign_calendars) != 50 or chronology_errors:
    raise ValueError("Calendar validation failed. Export cancelled.")

with open(
    CALENDAR_OUTPUT_FILE,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=export_columns
    )

    writer.writeheader()
    writer.writerows(campaign_calendars)

print("\nREGIONAL CAMPAIGN CALENDAR EXPORT")
print("Records exported:", len(campaign_calendars))
print("Output file:", CALENDAR_OUTPUT_FILE)
print("Source verification: PENDING")
print("STEP 31.2.4: COMPLETED")


