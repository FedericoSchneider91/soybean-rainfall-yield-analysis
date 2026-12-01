# P10 - Linear Regression
# Rainfall concentration vs. soybean yield anomaly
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


# STEP 2 - Load the analytical dataset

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
            growing_season_rainfall_concentration,
            D_rainfall_concentration,
            E_rainfall_concentration
        FROM statistical_analysis
        """,
        conn
    )


# STEP 3 - Define regression models

models = [
    (
        "P10A",
        "growing_season_rainfall_concentration",
        "Ciclo completo"
    ),
    (
        "P10B",
        "D_rainfall_concentration",
        "Período D"
    ),
    (
        "P10C",
        "E_rainfall_concentration",
        "Período E"
    )
]

results = []


# STEP 4 - Run each regression

for model_name, variable, period in models:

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

    intercept = model.params["const"]
    slope = model.params[variable]

    confidence_interval = model.conf_int().loc[variable]

    ci_lower = confidence_interval.iloc[0]
    ci_upper = confidence_interval.iloc[1]


    # STEP 5 - Display regression results

    print("\n" + "=" * 70)
    print(model_name, "-", period)
    print("=" * 70)

    print(model.summary())

    print("\nMODEL INTERPRETATION")

    print(f"Observations: {len(model_df)}")
    print(f"Intercept: {intercept:.4f}")
    print(f"Slope: {slope:.4f}")
    print(f"R-squared: {model.rsquared:.4f}")
    print(f"P-value: {model.pvalues[variable]:.6g}")

    for increase in [0.01, 0.05, 0.10]:

        change = slope * increase

        print(
            f"Concentration increase of {increase:.2f}: "
            f"{change:.2f} percentage points"
        )


    # STEP 6 - Generate regression line

    x_line = np.linspace(
        model_df[variable].min(),
        model_df[variable].max(),
        200
    )

    y_line = intercept + slope * x_line


    # STEP 7 - Create visualization

    plt.figure(figsize=(10, 6))

    plt.scatter(
        model_df[variable],
        model_df["yield_anomaly_pct"],
        alpha=0.4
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

    plt.xlabel("Índice de concentración de precipitación")
    plt.ylabel("Anomalía de rendimiento (%)")

    plt.title(
        f"Concentración de precipitación y rendimiento\n"
        f"{period}\n"
        f"R² = {model.rsquared:.4f} | "
        f"n = {len(model_df)}"
    )

    plt.grid(alpha=0.2)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        figures_folder
        / f"{model_name}_Rainfall_Concentration.png",
        dpi=300
    )

    plt.close()


    # STEP 8 - Save detailed regression results

    with open(
        results_folder
        / f"{model_name}_Regression_Results.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(model.summary().as_text())


    # STEP 9 - Collect comparison results

    results.append(
        {
            "model": model_name,
            "observations": len(model_df),
            "intercept": intercept,
            "slope": slope,
            "r_squared": model.rsquared,
            "adjusted_r_squared": model.rsquared_adj,
            "p_value": model.pvalues[variable],
            "ci_lower": ci_lower,
            "ci_upper": ci_upper,
            "change_per_0_01": slope * 0.01,
            "change_per_0_05": slope * 0.05,
            "change_per_0_10": slope * 0.10
        }
    )


# STEP 10 - Compare and export models

results_df = pd.DataFrame(results)

print("\nMODEL COMPARISON")

print(
    results_df.round(4).to_string(index=False)
)

results_df.to_csv(
    results_folder / "P10_Model_Comparison.csv",
    index=False
)

print("\nP10 completed successfully!")
