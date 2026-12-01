# P11 - Simple Linear Regression
# Maximum five-day rainfall vs. soybean yield anomaly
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
            yield_anomaly_pct,
            growing_season_rx5day_mm,
            D_rx5day_mm,
            E_rx5day_mm
        FROM statistical_analysis
        """,
        conn
    )

print("Dataset loaded successfully!")
print(f"Total observations: {len(df)}")


# STEP 3 - Define regression models

models = [
    {
        "name": "P11A",
        "variable": "growing_season_rx5day_mm",
        "period": "Ciclo completo"
    },
    {
        "name": "P11B",
        "variable": "D_rx5day_mm",
        "period": "Período D"
    },
    {
        "name": "P11C",
        "variable": "E_rx5day_mm",
        "period": "Período E"
    }
]

results = []


# STEP 4 - Run each regression

for specification in models:

    model_name = specification["name"]
    variable = specification["variable"]
    period = specification["period"]

    model_df = df[
        [
            "municipio_id",
            variable,
            "yield_anomaly_pct"
        ]
    ].dropna().copy()

    X = sm.add_constant(model_df[[variable]])
    y = model_df["yield_anomaly_pct"]

    model = sm.OLS(y, X).fit(
        cov_type="cluster",
        cov_kwds={
            "groups": model_df["municipio_id"]
        }
    )

    print("\n" + "=" * 70)
    print(f"{model_name} - {period}")
    print("=" * 70)

    print(model.summary())


    # STEP 5 - Extract regression statistics

    intercept = model.params["const"]
    slope = model.params[variable]
    r_squared = model.rsquared
    adjusted_r_squared = model.rsquared_adj
    p_value = model.pvalues[variable]

    ci_lower = model.conf_int().loc[variable, 0]
    ci_upper = model.conf_int().loc[variable, 1]


    # STEP 6 - Interpret estimated changes

    print("\nMODEL INTERPRETATION")

    print(f"Observations: {len(model_df)}")
    print(f"Intercept: {intercept:.4f}")
    print(f"Slope per mm: {slope:.4f}")
    print(f"R-squared: {r_squared:.4f}")
    print(f"P-value: {p_value:.6g}")

    for rainfall in [10, 25, 50, 100]:

        change = slope * rainfall

        print(
            f"Additional {rainfall} mm in Rx5day: "
            f"{change:.2f} percentage points"
        )


    # STEP 7 - Calculate regression line

    x_line = np.linspace(
        model_df[variable].min(),
        model_df[variable].max(),
        200
    )

    y_line = intercept + slope * x_line


    # STEP 8 - Create scatter plot

    plt.figure(figsize=(12, 7))

    plt.scatter(
        model_df[variable],
        model_df["yield_anomaly_pct"],
        alpha=0.4,
        color="tab:blue"
    )

    plt.plot(
        x_line,
        y_line,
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
        f"Precipitación máxima en cinco días y rendimiento\n"
        f"{period}\n"
        f"R² = {r_squared:.4f} | n = {len(model_df)}"
    )

    plt.xlabel(
        "Precipitación máxima en cinco días (mm)"
    )

    plt.ylabel("Anomalía de rendimiento (%)")

    plt.grid(alpha=0.2)
    plt.legend()
    plt.tight_layout()

    figure_path = (
        figures_folder
        / f"{model_name}_Maximum_Five_Day_Rainfall.png"
    )

    plt.savefig(
        figure_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"\nFigure saved: {figure_path.name}")


    # STEP 9 - Save detailed regression results

    with open(
        results_folder / f"{model_name}_Regression_Results.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(model.summary().as_text())


    # STEP 10 - Store model comparison results

    results.append(
        {
            "model": model_name,
            "observations": len(model_df),
            "intercept": intercept,
            "slope_per_mm": slope,
            "r_squared": r_squared,
            "adjusted_r_squared": adjusted_r_squared,
            "p_value": p_value,
            "ci_lower": ci_lower,
            "ci_upper": ci_upper,
            "change_per_10_mm": slope * 10,
            "change_per_25_mm": slope * 25,
            "change_per_50_mm": slope * 50,
            "change_per_100_mm": slope * 100
        }
    )


# STEP 11 - Compare and export all models

results_df = pd.DataFrame(results)

print("\nMODEL COMPARISON")

print(
    results_df.round(4).to_string(index=False)
)

results_df.to_csv(
    results_folder / "P11_Model_Comparison.csv",
    index=False
)

print("\nP11 completed successfully!")

# RESULTS AND INTERPRETATION
#
# P11A - Full-cycle maximum five-day rainfall:
# Observations: 878
# Slope: +0.1470 percentage points per mm
# R-squared: 0.0559
#
# P11B - Period D maximum five-day rainfall:
# Observations: 878
# Slope: +0.1902 percentage points per mm
# R-squared: 0.0732
#
# P11C - Period E maximum five-day rainfall:
# Observations: 878
# Slope: -0.0356 percentage points per mm
# R-squared: 0.0026
#
# Maximum five-day rainfall shows positive associations
# with soybean yield anomalies during the full growing
# cycle and the deficit-sensitive period.
#
# The relationship becomes negative during Period E,
# although its explanatory power is very limited.
#
# These findings suggest that rainfall timing may
# influence the relationship between intense rainfall
# events and soybean yield performance.
#
# However, Rx5day may also act as a proxy for total
# rainfall availability.
#
# Multiple regression is required to distinguish
# rainfall quantity, distribution and intensity.
#
# Results are observational and do not establish
# causal relationships.
