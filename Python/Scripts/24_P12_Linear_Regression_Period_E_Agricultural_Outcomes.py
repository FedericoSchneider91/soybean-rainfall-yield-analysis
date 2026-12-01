# P12 - Period E rainfall and agricultural outcomes
# First-season soybean - Buenos Aires Province
# Campaigns: 2010/11 to 2019/20

import sqlite3
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm


# STEP 1 - Define project folders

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

query = """
SELECT
    municipio_id,
    municipio_nombre,
    campania,
    E_positive_anomaly_mm,
    E_rx5day_mm,
    E_rainfall_concentration,
    harvested_area_ratio_pct,
    production_per_planted_ha,
    yield_anomaly_pct
FROM statistical_analysis;
"""

with sqlite3.connect(
    database_path.as_uri() + "?mode=ro",
    uri=True
) as connection:

    df = pd.read_sql_query(query, connection)

print("Dataset loaded successfully!")
print(f"Total observations: {len(df)}")


# STEP 3 - Define explanatory variables

rainfall_variables = [
    (
        "E_positive_anomaly_mm",
        "Anomalía positiva de precipitación (mm)",
        50
    ),
    (
        "E_rx5day_mm",
        "Precipitación máxima en cinco días (mm)",
        50
    ),
    (
        "E_rainfall_concentration",
        "Índice de concentración de precipitación",
        0.10
    )
]


# STEP 4 - Define dependent variables

outcome_variables = [
    (
        "harvested_area_ratio_pct",
        "Proporción de superficie cosechada (%)",
        "percentage points"
    ),
    (
        "production_per_planted_ha",
        "Producción por hectárea sembrada (kg/ha)",
        "kg/ha"
    ),
    (
        "yield_anomaly_pct",
        "Anomalía de rendimiento (%)",
        "percentage points"
    )
]


# STEP 5 - Prepare model identifiers

model_names = [
    "P12A", "P12B", "P12C",
    "P12D", "P12E", "P12F",
    "P12G", "P12H", "P12I"
]

results = []
model_index = 0


# STEP 6 - Run the nine regression models

for x_column, x_label, increment in rainfall_variables:

    for y_column, y_label, unit in outcome_variables:

        model_name = model_names[model_index]
        model_index += 1

        # Remove missing values for this model only

        model_df = df[
            ["municipio_id", x_column, y_column]
        ].dropna().copy()

        X = sm.add_constant(model_df[[x_column]])
        y = model_df[y_column]

        # OLS with municipality-clustered standard errors

        model = sm.OLS(y, X).fit(
            cov_type="cluster",
            cov_kwds={
                "groups": model_df["municipio_id"]
            }
        )

        # Extract regression statistics

        intercept = model.params["const"]
        slope = model.params[x_column]
        p_value = model.pvalues[x_column]

        ci_lower, ci_upper = model.conf_int().loc[x_column]

        estimated_change = slope * increment

        print("\n" + "=" * 70)
        print(f"MODEL: {model_name}")
        print(f"Explanatory variable: {x_column}")
        print(f"Dependent variable: {y_column}")
        print("=" * 70)

        print(model.summary())

        print("\nMODEL INTERPRETATION")
        print(f"Observations: {len(model_df)}")
        print(f"Intercept: {intercept:.4f}")
        print(f"Slope: {slope:.4f}")
        print(f"R-squared: {model.rsquared:.4f}")
        print(f"P-value: {p_value:.6g}")

        print(
            f"Estimated change per {increment} increase: "
            f"{estimated_change:.2f} {unit}"
        )


        # STEP 7 - Generate regression line

        x_line = np.linspace(
            model_df[x_column].min(),
            model_df[x_column].max(),
            200
        )

        y_line = intercept + slope * x_line


        # STEP 8 - Create scatter plot

        plt.figure(figsize=(12, 7))

        plt.scatter(
            model_df[x_column],
            model_df[y_column],
            alpha=0.45,
            color="steelblue"
        )

        plt.plot(
            x_line,
            y_line,
            color="red",
            linewidth=2.5,
            label="Regresión lineal"
        )

        if y_column == "yield_anomaly_pct":

            plt.axhline(
                0,
                color="gray",
                linestyle="--"
            )

        elif y_column == "harvested_area_ratio_pct":

            plt.axhline(
                100,
                color="gray",
                linestyle="--",
                label="100% de superficie cosechada"
            )

        plt.xlabel(x_label)
        plt.ylabel(y_label)

        plt.title(
            f"{y_label} y precipitación - Período E\n"
            f"R² = {model.rsquared:.4f} | "
            f"n = {len(model_df)}"
        )

        plt.legend()
        plt.grid(alpha=0.25)
        plt.tight_layout()

        figure_path = (
            figures_folder
            / f"{model_name}_Period_E_{y_column}.png"
        )

        plt.savefig(figure_path, dpi=300)
        plt.close()

        print(f"Figure saved: {figure_path.name}")


        # STEP 9 - Save individual regression results

        result_path = (
            results_folder
            / f"{model_name}_Regression_Results.txt"
        )

        with open(
            result_path,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(model.summary().as_text())

            file.write(
                f"\n\nEstimated change per {increment} increase: "
                f"{estimated_change:.4f} {unit}\n"
            )


        # STEP 10 - Store model comparison statistics

        results.append({
            "model": model_name,
            "rainfall_indicator": x_column,
            "agricultural_outcome": y_column,
            "observations": len(model_df),
            "municipality_clusters":
                model_df["municipio_id"].nunique(),
            "intercept": intercept,
            "slope": slope,
            "r_squared": model.rsquared,
            "adjusted_r_squared": model.rsquared_adj,
            "p_value": p_value,
            "ci_lower": ci_lower,
            "ci_upper": ci_upper,
            "indicator_increment": increment,
            "estimated_change": estimated_change,
            "change_ci_lower": ci_lower * increment,
            "change_ci_upper": ci_upper * increment,
            "outcome_unit": unit
        })


# STEP 11 - Create model comparison table

results_df = pd.DataFrame(results)

print("\n" + "=" * 70)
print("FINAL MODEL COMPARISON")
print("=" * 70)

print(
    results_df[
        [
            "model",
            "observations",
            "slope",
            "r_squared",
            "p_value",
            "estimated_change"
        ]
    ].round(4).to_string(index=False)
)

results_df.to_csv(
    results_folder / "P12_Model_Comparison.csv",
    index=False
)

print("\nP12 completed successfully!")

# RESULTS AND INTERPRETATION
#
# All nine regression models completed successfully.
#
# Positive rainfall anomalies during Period E were
# negatively associated with production per planted ha.
#
# An additional 50 mm of positive rainfall anomaly
# was associated with a reduction of 239.08 kg/ha
# in production per planted hectare.
#
# The corresponding associations with harvested area
# ratio and yield anomaly were not statistically
# significant at the nominal 5% level.
#
# Maximum five-day rainfall showed a statistically
# significant negative association with yield anomaly,
# but very limited explanatory power (R2 = 0.0026).
#
# Rainfall concentration showed positive associations
# with production per planted ha and yield anomaly,
# contrary to the initial research expectation.
#
# Hypothesis H4 receives partial preliminary support.
#
# Limitations:
# - Models are unadjusted simple linear regressions.
# - P-values are not adjusted for multiple testing.
# - Municipality clustering does not account for all
#   potential spatial and campaign-level dependence.
# - Positive rainfall anomalies do not necessarily
#   indicate waterlogging or excessive soil moisture.
# - Associations should not be interpreted causally.
#
# All rainfall indicators will be retained for
# subsequent multivariable and nonlinear analysis.



