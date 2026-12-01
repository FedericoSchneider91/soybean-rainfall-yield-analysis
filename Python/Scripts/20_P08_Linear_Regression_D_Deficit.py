# P08 - Linear Regression: Critical Period D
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
            D_deficit_mm,
            yield_anomaly_pct
        FROM vw_regression_dataset
        """,
        conn
    )

df = df.dropna(
    subset=[
        "municipio_id",
        "D_deficit_mm",
        "yield_anomaly_pct"
    ]
).copy()


# STEP 3 - Define the two analytical samples

samples = [
    (
        "P08A",
        "Todas las observaciones",
        df
    ),
    (
        "P08B",
        "Solo observaciones con déficit",
        df[df["D_deficit_mm"] > 0].copy()
    )
]

results = []


# STEP 4 - Estimate both regression models

for model_name, sample_label, data in samples:

    X = sm.add_constant(data[["D_deficit_mm"]])
    y = data["yield_anomaly_pct"]

    model = sm.OLS(y, X).fit(
        cov_type="cluster",
        cov_kwds={"groups": data["municipio_id"]}
    )

    intercept = model.params["const"]
    slope = model.params["D_deficit_mm"]

    print("\n" + "=" * 60)
    print(model_name)
    print("=" * 60)

    print(model.summary())

    print("\nMODEL INTERPRETATION")

    print(f"Observations: {len(data)}")
    print(f"Intercept: {intercept:.4f}")
    print(f"Slope per mm: {slope:.4f}")
    print(f"R-squared: {model.rsquared:.4f}")

    for mm in [10, 50, 100]:

        print(
            f"Additional {mm} mm deficit: "
            f"{slope * mm:.2f} percentage points"
        )


    # STEP 5 - Generate regression predictions

    rainfall_range = np.linspace(
        data["D_deficit_mm"].min(),
        data["D_deficit_mm"].max(),
        200
    )

    predicted_yield = intercept + slope * rainfall_range


    # STEP 6 - Create regression figures

    plt.figure(figsize=(10, 6))

    plt.scatter(
        data["D_deficit_mm"],
        data["yield_anomaly_pct"],
        alpha=0.4
    )

    plt.plot(
        rainfall_range,
        predicted_yield,
        color="red",
        linewidth=2.5,
        label="Regresión lineal"
    )

    plt.axhline(
        0,
        color="gray",
        linestyle="--"
    )

    plt.title(
        "Déficit de precipitación y rendimiento - Período D\n"
        f"{sample_label}\n"
        f"R² = {model.rsquared:.4f} | n = {len(data)}"
    )

    plt.xlabel("Déficit de precipitación (mm)")
    plt.ylabel("Anomalía de rendimiento (%)")

    plt.grid(alpha=0.2)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        figures_folder / f"{model_name}_D_Deficit.png",
        dpi=160
    )

    plt.close()


    # STEP 7 - Save individual regression results

    with open(
        results_folder / f"{model_name}_Results.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(model.summary().as_text())


    # STEP 8 - Store results for comparison

    results.append({
        "model": model_name,
        "observations": len(data),
        "intercept": intercept,
        "slope_per_mm": slope,
        "r_squared": model.rsquared,
        "adjusted_r_squared": model.rsquared_adj,
        "p_value": model.pvalues["D_deficit_mm"],
        "ci_lower": model.conf_int().loc["D_deficit_mm", 0],
        "ci_upper": model.conf_int().loc["D_deficit_mm", 1],
        "change_per_10_mm": slope * 10,
        "change_per_50_mm": slope * 50,
        "change_per_100_mm": slope * 100
    })


# STEP 9 - Compare regression models

results_df = pd.DataFrame(results)

print("\nMODEL COMPARISON")

print(
    results_df.round(4).to_string(index=False)
)

results_df.to_csv(
    results_folder / "P08_Model_Comparison.csv",
    index=False
)

print("\nP08 completed successfully!")


# RESULTS AND INTERPRETATION
#
# P08A - All observations:
# Observations: 878
# Slope: -0.1597 percentage points per mm
# R-squared: 0.0925
#
# P08B - Deficit observations only:
# Observations: 453
# Slope: -0.1893 percentage points per mm
# R-squared: 0.1026
#
# Rainfall deficits during critical period D show
# a steeper negative regression slope than deficits
# across the full growing cycle.
#
# However, full-cycle rainfall deficits explain
# a greater proportion of yield anomaly variability.
#
# These findings motivate further investigation
# of rainfall conditions throughout the entire
# growing cycle, including rainfall distribution
# and conditions outside critical period D.
#
# The models are bivariate and observational.
# Period D overlaps with the full growing cycle.
# Differences in coefficients do not establish
# independent or causal effects.
#
# Municipality-clustered standard errors were used.



