# P02 - Load and validate regression dataset
# Rainfall Variability and First-Season Soybean Yield
# Buenos Aires Province
# Campaigns: 2010/11 to 2019/20

# STEP 1 - Import libraries

import sqlite3
import pandas as pd
import numpy as np

from pathlib import Path
from contextlib import closing

# STEP 2 - Define project directory

project_folder = Path(__file__).resolve().parents[2]

database_path = (
    project_folder
    / "SQL Queries"
    / "Rainfall & Soybean Yield in Buenos Aires 2010-2020.db"
)

# STEP 3 - Verify database existence

if not database_path.is_file():
    raise FileNotFoundError(database_path)

# STEP 4 - Load regression dataset

database_uri = database_path.as_uri() + "?mode=ro"

with closing(
    sqlite3.connect(database_uri, uri=True)
) as connection:

    query = """
    SELECT *
    FROM vw_regression_dataset
    ORDER BY municipio_id, campania;
    """

    df = pd.read_sql_query(query, connection)

print("Regression dataset loaded successfully!")

# STEP 5 - Validate dataset dimensions

print("\nDATASET DIMENSIONS")
print(f"Rows: {df.shape[0]}")
print(f"Columns: {df.shape[1]}")

if df.shape != (878, 50):
    raise ValueError("Unexpected dataset dimensions.")

# STEP 6 - Validate identification variables

id_columns = [
    "municipio_id",
    "municipio_nombre",
    "campania",
    "cultivo",
    "ora_calendar_code"
]

for column in id_columns:

    if df[column].isna().any():
        raise ValueError(
            f"Missing identification values: {column}"
        )

    df[column] = df[column].astype("string")

# STEP 7 - Validate numerical variables

numeric_columns = [
    column for column in df.columns
    if column not in id_columns
]

for column in numeric_columns:

    df[column] = pd.to_numeric(
        df[column],
        errors="raise"
    )

    if np.isinf(df[column].dropna()).any():
        raise ValueError(
            f"Infinite values detected: {column}"
        )

# STEP 8 - Validate analytical scope

print("\nANALYTICAL SCOPE")

print(
    "Municipalities:",
    df["municipio_id"].nunique()
)

print(
    "Campaigns:",
    df["campania"].nunique()
)

print(
    "Crops:",
    df["cultivo"].unique()
)

print(
    "ORA calendars:",
    df["ora_calendar_code"].nunique()
)

print(
    "First campaign:",
    df["campania"].min()
)

print(
    "Last campaign:",
    df["campania"].max()
)

# STEP 9 - Validate duplicate observations

duplicate_keys = df.duplicated(
    subset=["municipio_id", "campania"]
).sum()

print("\nDUPLICATE OBSERVATIONS")
print(f"Duplicate keys: {duplicate_keys}")

if duplicate_keys != 0:
    raise ValueError("Duplicate observation keys found.")

# STEP 10 - Check missing values

missing_values = df.isna().sum()

print("\nMISSING VALUES")

print(
    missing_values[missing_values > 0]
)

print(
    "Total missing values:",
    missing_values.sum()
)

# STEP 11 - Inspect data types

print("\nDATA TYPES")
print(df.dtypes.to_string())

# STEP 12 - Preview selected variables

preview_columns = [
    "municipio_id",
    "municipio_nombre",
    "campania",
    "yield_anomaly_pct",
    "growing_season_deficit_mm"
]

print("\nDATASET PREVIEW")

print(
    df[preview_columns]
    .head(10)
    .to_string(index=False)
)

print("\nP02 completed successfully!")


# VALIDATION RESULTS
# Total observations: 878
# Total columns: 50
# Identification variables: 5
# Numerical variables: 45
# Duplicate observation keys: 0
# Total missing values: 1
# Missing variable: E_rainfall_concentration
# Infinite numerical values: 0
#
# Municipality ID leading zeros preserved.
# Numerical conversion completed successfully.
#
# No observations removed or imputed.
# Original SQLite database remains unchanged.
#
# CONCLUSION
# Dataset successfully loaded and validated
# for initial regression analysis.

