# P07 - Asymmetric Linear Regression
# Rainfall deficit and positive rainfall anomaly
# First-season soybean - Buenos Aires Province
# Campaigns: 2010/11-2019/20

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

figures_folder.mkdir(parents=True, exist_ok=True)
results_folder.mkdir(parents=True, exist_ok=True)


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
            growing_season_anomaly_mm,
            growing_season_deficit_mm,
            growing_season_positive_anomaly_mm,
            yield_anomaly_pct
        FROM vw_regression_dataset
        """,
        conn
    )


# STEP 3 - Define the regression variables

predictors = [
    "growing_season_deficit_mm",
    "growing_season_positive_anomaly_mm"
]

target = "yield_anomaly_pct"

df = df.dropna(
    subset=predictors + [
        target,
        "growing_season_anomaly_mm",
        "municipio_id"
    ]
).copy()

X = df[predictors]
y = df[target]

X = sm.add_constant(X)


# STEP 4 - Fit the asymmetric regression model
# Cluster standard errors by municipality

model = sm.OLS(y, X).fit(
    cov_type="cluster",
    cov_kwds={"groups": df["municipio_id"]}
)

print(model.summary())


# STEP 5 - Extract regression coefficients

intercept = model.params["const"]

deficit_slope = model.params[
    "growing_season_deficit_mm"
]

positive_slope = model.params[
    "growing_season_positive_anomaly_mm"
]

print("\nMODEL INTERPRETATION")

print(f"Observations: {len(df)}")
print(f"Intercept: {intercept:.4f}")
print(f"Deficit slope: {deficit_slope:.4f}")
print(f"Positive anomaly slope: {positive_slope:.4f}")
print(f"R-squared: {model.rsquared:.4f}")
print(f"Adjusted R-squared: {model.rsquared_adj:.4f}")


# STEP 6 - Interpret rainfall changes

print("\nESTIMATED YIELD ANOMALY CHANGES")

for mm in [10, 50, 100]:

    deficit_change = deficit_slope * mm
    positive_change = positive_slope * mm

    print(
        f"Additional {mm} mm deficit: "
        f"{deficit_change:.2f} percentage points"
    )

    print(
        f"Additional {mm} mm positive anomaly: "
        f"{positive_change:.2f} percentage points"
    )


# STEP 7 - Compare slope magnitudes

if positive_slope != 0:

    slope_ratio = abs(deficit_slope) / abs(positive_slope)

    print(f"\nAbsolute slope ratio: {slope_ratio:.4f}")


# STEP 8 - Formal test of rainfall asymmetry
# Null hypothesis: equal signed-anomaly slopes
# H0: deficit coefficient + positive coefficient = 0

asymmetry_test = model.t_test(
    "growing_season_deficit_mm + "
    "growing_season_positive_anomaly_mm = 0"
)

print("\nFORMAL ASYMMETRY TEST")
print(asymmetry_test)

asymmetry_p_value = float(
    np.asarray(asymmetry_test.pvalue).item()
)

print(f"Asymmetry p-value: {asymmetry_p_value:.6g}")


# STEP 9 - Generate regression predictions

rainfall_range = np.linspace(
    df["growing_season_anomaly_mm"].min(),
    df["growing_season_anomaly_mm"].max(),
    500
)

# Include zero to display the breakpoint exactly

rainfall_range = np.sort(
    np.append(rainfall_range, 0)
)

predicted_deficit = np.maximum(
    -rainfall_range, 0
)

predicted_positive = np.maximum(
    rainfall_range, 0
)

prediction_data = pd.DataFrame({
    "const": 1.0,
    "growing_season_deficit_mm": predicted_deficit,
    "growing_season_positive_anomaly_mm": predicted_positive
})

predicted_yield = model.predict(prediction_data)


# STEP 10 - Create the regression figure

plt.figure(figsize=(10, 6))

plt.scatter(
    df["growing_season_anomaly_mm"],
    df["yield_anomaly_pct"],
    alpha=0.4
)

plt.plot(
    rainfall_range,
    predicted_yield,
    color="red",
    linewidth=2.5,
    label="Regresión asimétrica"
)

plt.axhline(
    0,
    color="gray",
    linestyle="--"
)

plt.axvline(
    0,
    color="gray",
    linestyle=":"
)

plt.title(
    "Anomalía de precipitación y rendimiento\n"
    "Regresión lineal asimétrica - Ciclo completo\n"
    f"R² = {model.rsquared:.4f} | n = {len(df)}"
)

plt.xlabel("Anomalía de precipitación (mm)")
plt.ylabel("Anomalía de rendimiento (%)")

plt.grid(alpha=0.2)
plt.legend()
plt.tight_layout()

plt.savefig(
    figures_folder / "P07_Asymmetric_Linear_Regression.png",
    dpi=160
)

plt.close()


# STEP 11 - Save regression results

with open(
    results_folder / "P07_Asymmetric_Regression_Results.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write(model.summary().as_text())

    file.write("\n\nFORMAL ASYMMETRY TEST\n")

    file.write(str(asymmetry_test))

    file.write(
        f"\nAsymmetry p-value: {asymmetry_p_value:.6g}"
    )


print("\nP07 completed successfully!")


# RESULTS AND INTERPRETATION
#
# Observations: 878
# Intercept: 12.3075
# Rainfall deficit coefficient: -0.1046
# Positive rainfall anomaly coefficient: 0.0250
# R-squared: 0.2081
# Adjusted R-squared: 0.2062
#
# An additional 100 mm of rainfall deficit is associated
# with a 10.46 percentage-point decrease in yield anomaly.
#
# An additional 100 mm of positive rainfall anomaly is
# associated with a 2.50 percentage-point increase.
#
# Absolute slope ratio: 4.1905
#
# Formal asymmetry test:
# H0: deficit coefficient + positive coefficient = 0
# P-value: 9.63824e-10
#
# The null hypothesis of equal signed-anomaly slopes
# is rejected under the model assumptions.
#
# Standard errors are clustered by municipality.
#
# Results support an asymmetric association between
# full-cycle rainfall anomalies and soybean yield.
#
# Limitations:
# The model does not establish causality.
# Municipality and campaign fixed effects are not included.
# Rainfall distribution and timing are not controlled.
# Rainfall deficit is relative to historical precipitation,
# not a direct measurement of crop water stress.
# The rainfall consistency hypothesis remains untested.


