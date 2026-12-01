# P04 - Simple Linear Regression
# Growing-season rainfall deficit vs. soybean yield anomaly
# Buenos Aires Province, 2010/11-2019/20

import sqlite3
from pathlib import Path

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


# STEP 2 - Load the regression dataset

with sqlite3.connect(
    database_path.as_uri() + "?mode=ro",
    uri=True
) as conn:

    df = pd.read_sql_query(
        """
        SELECT
            municipio_id,
            municipio_nombre,
            campania,
            growing_season_deficit_mm,
            yield_anomaly_pct
        FROM vw_regression_dataset
        """,
        conn
    )


# STEP 3 - Prepare the model variables

x_column = "growing_season_deficit_mm"
y_column = "yield_anomaly_pct"

model_data = df.dropna(
    subset=[x_column, y_column]
).copy()

X = model_data[[x_column]]
y = model_data[y_column]

# Add the intercept

X = sm.add_constant(X)


# STEP 4 - Fit the linear regression

model = sm.OLS(y, X).fit()

print("\nSIMPLE LINEAR REGRESSION")
print(model.summary())


# STEP 5 - Extract the regression results

intercept = model.params["const"]
slope = model.params[x_column]
r_squared = model.rsquared

print("\nMODEL INTERPRETATION")
print(f"Observations: {int(model.nobs)}")
print(f"Intercept: {intercept:.4f}")
print(f"Slope per mm: {slope:.4f}")
print(f"R-squared: {r_squared:.4f}")

for deficit in [10, 50, 100]:

    estimated_change = slope * deficit

    print(
        f"Additional {deficit} mm deficit: "
        f"{estimated_change:.2f} percentage points"
    )


# STEP 6 - Generate the regression line

x_line = np.linspace(
    model_data[x_column].min(),
    model_data[x_column].max(),
    200
)

y_line = intercept + slope * x_line


# STEP 7 - Create the regression figure

plt.figure(figsize=(10, 6))

plt.scatter(
    model_data[x_column],
    model_data[y_column],
    alpha=0.4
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
    "Déficit de precipitación y rendimiento - Ciclo completo\n"
    f"R² = {r_squared:.4f} | n = {int(model.nobs)}"
)

plt.xlabel("Déficit de precipitación (mm)")
plt.ylabel("Anomalía de rendimiento (%)")

plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    figures_folder / "P04_Linear_Regression_Deficit.png",
    dpi=300
)

plt.close()


# STEP 8 - Save the statistical results

with open(
    results_folder / "P04_Regression_Results.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write(model.summary().as_text())


print("\nP04 completed successfully!")

# RESULTS AND INTERPRETATION
#
# Observations: 878
# Intercept: 13.7813
# Rainfall deficit coefficient: -0.1133
# R-squared: 0.2032
# Adjusted R-squared: 0.202
# Model p-value: 3.60e-45
# 95% slope confidence interval: [-0.128, -0.098]
#
# Estimated change in yield anomaly:
# Additional 10 mm deficit: -1.13 percentage points
# Additional 50 mm deficit: -5.67 percentage points
# Additional 100 mm deficit: -11.33 percentage points
#
# The fitted regression crosses zero yield anomaly
# at approximately 121.6 mm of rainfall deficit.
# This is not a validated agronomic threshold.
#
# Results provide preliminary evidence consistent
# with hypothesis H1.
#
# Rainfall deficit alone accounts for approximately
# 20.32% of observed yield anomaly variation.
#
# Limitations:
# - Non-normal residuals.
# - Conventional nonrobust standard errors.
# - Potential municipality and campaign dependence.
# - Potential nonlinear relationships.
# - No causal interpretation.
#
# Retain this model as the baseline for subsequent
# regression specifications and robustness tests.
