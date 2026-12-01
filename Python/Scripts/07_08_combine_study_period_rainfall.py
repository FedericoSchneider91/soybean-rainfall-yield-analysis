# - Prepare the consolidated rainfall dataset
# Project: Rainfall and First-Season Soybean Yield
# Buenos Aires Province, 2010-2020

import csv
from pathlib import Path

# Define project directories
SCRIPT_DIR = Path(__file__).resolve().parent
PYTHON_DIR = SCRIPT_DIR.parent

INPUT_DIR = (
    PYTHON_DIR / "Data" / "raw" / "study_period_2010_2020"
)

OUTPUT_DIR = PYTHON_DIR / "Data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = (
    OUTPUT_DIR / "study_period_daily_rainfall_2010_2020.csv"
)

# Locate the municipality CSV files
csv_files = sorted(
    INPUT_DIR.glob("*_rainfall_2010_2020.csv")
)

EXPECTED_MUNICIPALITIES = 135
EXPECTED_DAYS = 4018
EXPECTED_RECORDS = (
    EXPECTED_MUNICIPALITIES * EXPECTED_DAYS
)

print("\nSTUDY-PERIOD DATASET CONSOLIDATION")
print("Input directory:", INPUT_DIR)
print("Output directory:", OUTPUT_DIR)
print("Municipality CSV files:", len(csv_files))
print("Expected municipality files:", EXPECTED_MUNICIPALITIES)
print("Expected daily observations:", EXPECTED_RECORDS)

if len(csv_files) == EXPECTED_MUNICIPALITIES:
    print("INPUT FILE COUNT: PASSED")
else:
    print("INPUT FILE COUNT: FAILED")
    print("Do not consolidate until this is corrected.")

#  - Consolidate daily rainfall observations

EXPECTED_COLUMNS = [
    "municipio_id",
    "municipio_nombre",
    "fecha",
    "precipitacion_mm"
]

if len(csv_files) != EXPECTED_MUNICIPALITIES:
    raise RuntimeError("Incorrect number of municipality CSV files.")

total_records = 0
processed_files = 0

# Write to a temporary file until consolidation succeeds
temporary_file = OUTPUT_FILE.with_suffix(".tmp")

try:
    with open(
        temporary_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as output:

        writer = csv.writer(output)
        writer.writerow(EXPECTED_COLUMNS)

        for index, csv_file in enumerate(csv_files, start=1):

            file_records = 0

            with open(
                csv_file,
                "r",
                newline="",
                encoding="utf-8"
            ) as input_file:

                reader = csv.DictReader(input_file)

                if reader.fieldnames != EXPECTED_COLUMNS:
                    raise ValueError(
                        f"Unexpected columns in {csv_file.name}"
                    )

                for row in reader:
                    writer.writerow(
                        [row[column] for column in EXPECTED_COLUMNS]
                    )
                    file_records += 1

            if file_records != EXPECTED_DAYS:
                raise ValueError(
                    f"{csv_file.name}: {file_records} records"
                )

            total_records += file_records
            processed_files += 1

            print(
                f"[{index}/{EXPECTED_MUNICIPALITIES}] "
                f"{csv_file.name}: {file_records} records"
            )

    if total_records != EXPECTED_RECORDS:
        raise ValueError("Consolidated record count is incorrect.")

    # Publish the completed file only after all checks pass
    temporary_file.replace(OUTPUT_FILE)

    print("\nCONSOLIDATION SUMMARY")
    print("Files processed:", processed_files)
    print("Total records:", total_records)
    print("Expected records:", EXPECTED_RECORDS)
    print("Output file:", OUTPUT_FILE)
    print("CONSOLIDATION: COMPLETED")

except Exception:
    temporary_file.unlink(missing_ok=True)
    raise

