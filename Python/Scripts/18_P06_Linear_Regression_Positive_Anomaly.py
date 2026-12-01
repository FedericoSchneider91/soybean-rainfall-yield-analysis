# P06 - Simple Linear Regression
# Positive rainfall anomaly observations only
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


# STEP 2 - Load positive rainfall anomaly observations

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
            growing_season_positive_anomaly_mm,
            yield_anomaly_pct
        FROM vw_regression_dataset
        WHERE growing_season_positive_anomaly_mm > 0
        """,
        conn
    )


# STEP 3 - Validate the dataset

df = df.dropna(
    subset=[
        "growing_season_positive_anomaly_mm",
        "yield_anomaly_pct"
    ]
)

print("Observations:", len(df))

if len(df) != 379:
    raise ValueError("Unexpected observation count.")


# STEP 4 - Define regression variables

X = df["growing_season_positive_anomaly_mm"]
y = df["yield_anomaly_pct"]

X_model = sm.add_constant(X)


# STEP 5 - Fit the regression model

model = sm.OLS(y, X_model).fit()

print(model.summary())


# STEP 6 - Extract regression results

intercept = model.params["const"]
slope = model.params[
    "growing_season_positive_anomaly_mm"
]
r_squared = model.rsquared

print("\nMODEL INTERPRETATION")

print(f"Observations: {len(df)}")
print(f"Intercept: {intercept:.4f}")
print(f"Slope per mm: {slope:.4f}")
print(f"R-squared: {r_squared:.4f}")

for rainfall in [10, 50, 100]:

    print(
        f"Additional {rainfall} mm rainfall: "
        f"{slope * rainfall:.2f} percentage points"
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
    "Anomalía positiva de precipitación y rendimiento\n"
    "Solo observaciones con anomalía positiva\n"
    f"R² = {r_squared:.4f} | n = {len(df)}"
)

plt.xlabel("Anomalía positiva de precipitación (mm)")
plt.ylabel("Anomalía de rendimiento (%)")

plt.grid(alpha=0.2)
plt.legend()
plt.tight_layout()

plt.savefig(
    figures_folder
    / "P06_Linear_Regression_Positive_Anomaly.png",
    dpi=300
)

plt.close()


# STEP 9 - Save regression results

with open(
    results_folder / "P06_Regression_Results.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write(model.summary().as_text())


print("\nP06 completed successfully!")


# RESULTS AND INTERPRETATION
#
# Observations: 379
# Intercept: 9.2050
# Regression slope: 0.0471
# R-squared: 0.0303
# Adjusted R-squared: 0.028
#
# Estimated yield anomaly changes:
# Additional 10 mm rainfall: +0.47 percentage points
# Additional 50 mm rainfall: +2.36 percentage points
# Additional 100 mm rainfall: +4.71 percentage points
#
# Comparison with P05:
# Rainfall deficit slope: -0.1173
# Positive rainfall anomaly slope: +0.0471
# Ratio of absolute slope magnitudes: 2.49
#
# Preliminary evidence of an asymmetric relationship
# between rainfall anomalies and soybean yield.
#
# Positive rainfall anomalies explain substantially
# less yield variation within their conditional sample.
#
# These findings motivate further investigation of H5
# and the rainfall consistency hypothesis H3a.
#
# Limitations:
# - Different conditional samples.
# - Slope differences not formally tested yet.
# - Conventional OLS standard errors.
# - Evidence of non-normal residuals.
# - Municipality and campaign effects not controlled.
# - Rainfall distribution and timing not controlled.
# - Positive rainfall anomaly does not necessarily
#   indicate agronomic water excess.
# - Observational association, not causality.



