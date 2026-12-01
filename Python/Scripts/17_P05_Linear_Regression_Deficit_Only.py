# P05 - Simple Linear Regression
# Rainfall deficit observations only
# Buenos Aires Province, 2010/11-2019/20

import sqlite3
from pathlib import Path
from contextlib import closing

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm


# STEP 1 - Define project paths

project_folder = Path(__file__).resolve().parents[2]

database_path = (
    project_folder
    / "SQL Queries"
    / "Rainfall & Soybean Yield in Buenos Aires 2010-2020.db"
)

figures_folder = project_folder / "Python" / "Figures"
results_folder = project_folder / "Python" / "Results"


# STEP 2 - Load deficit observations only

with closing(sqlite3.connect(
    database_path.as_uri() + "?mode=ro",
    uri=True
)) as conn:

    df = pd.read_sql_query(
        """
        SELECT
            municipio_id,
            municipio_nombre,
            campania,
            growing_season_deficit_mm,
            yield_anomaly_pct
        FROM vw_regression_dataset
        WHERE growing_season_deficit_mm > 0
        """,
        conn
    )


# STEP 3 - Validate the dataset

df = df.dropna(
    subset=[
        "growing_season_deficit_mm",
        "yield_anomaly_pct"
    ]
)

print("Observations:", len(df))

if len(df) != 499:
    raise ValueError("Unexpected observation count.")


# STEP 4 - Define regression variables

X = df["growing_season_deficit_mm"]
y = df["yield_anomaly_pct"]

X_model = sm.add_constant(X)


# STEP 5 - Fit the regression model

model = sm.OLS(y, X_model).fit()

print(model.summary())


# STEP 6 - Extract regression results

intercept = model.params["const"]
slope = model.params["growing_season_deficit_mm"]
r_squared = model.rsquared

print("\nMODEL INTERPRETATION")

print(f"Observations: {len(df)}")
print(f"Intercept: {intercept:.4f}")
print(f"Slope per mm: {slope:.4f}")
print(f"R-squared: {r_squared:.4f}")

for deficit in [10, 50, 100]:

    print(
        f"Additional {deficit} mm deficit: "
        f"{slope * deficit:.2f} percentage points"
    )


# STEP 7 - Generate regression line

x_line = np.linspace(X.min(), X.max(), 200)

y_line = intercept + slope * x_line


# STEP 8 - Create the regression figure

plt.figure(figsize=(10, 6))

plt.scatter(
    X,
    y,
    alpha=0.45
)

plt.plot(
    x_line,
    y_line,
    color="red",
    linewidth=2,
    label="Regresión lineal"
)

plt.axhline(
    y=0,
    color="gray",
    linestyle="--"
)

plt.title(
    "Déficit de precipitación y rendimiento\n"
    "Solo observaciones con déficit\n"
    f"R² = {r_squared:.4f} | n = {len(df)}"
)

plt.xlabel("Déficit de precipitación (mm)")
plt.ylabel("Anomalía de rendimiento (%)")

plt.grid(alpha=0.2)
plt.legend()
plt.tight_layout()

plt.savefig(
    figures_folder / "P05_Linear_Regression_Deficit_Only.png",
    dpi=300
)

plt.close()


# STEP 9 - Save regression results

with open(
    results_folder / "P05_Regression_Results.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write(model.summary().as_text())


print("\nP05 completed successfully!")

# RESULTS AND INTERPRETATION
#
# Observations: 499
# Intercept: 14.4471
# Regression slope: -0.1173
# R-squared: 0.2274
# Adjusted R-squared: 0.226
#
# Estimated yield anomaly changes:
# Additional 10 mm deficit: -1.17 percentage points
# Additional 50 mm deficit: -5.86 percentage points
# Additional 100 mm deficit: -11.73 percentage points
#
# The negative relationship persists when observations
# without rainfall deficit are excluded.
#
# The regression slope is similar to the P04 model,
# indicating stability across both sample definitions.
#
# These findings provide preliminary support for H1.
#
# Limitations:
# - Observational association, not causality.
# - Conventional OLS standard errors.
# - Evidence of non-normal residuals.
# - Municipality and campaign effects not controlled.
# - Rainfall distribution and timing not controlled.
