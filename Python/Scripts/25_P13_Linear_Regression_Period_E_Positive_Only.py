# P13 - Period E positive rainfall anomalies only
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


# STEP 3 - Filter positive rainfall anomalies

positive_df = df[
    df["E_positive_anomaly_mm"] > 0
].copy()

print("\nSAMPLE SELECTION")

print(f"Original observations: {len(df)}")
print(f"Positive anomalies: {len(positive_df)}")
print(f"Excluded observations: {len(df) - len(positive_df)}")

print(
    f"Mean positive anomaly: "
    f"{positive_df['E_positive_anomaly_mm'].mean():.2f} mm"
)


# STEP 4 - Define regression models

x_column = "E_positive_anomaly_mm"

models = [
    (
        "P13A",
        "harvested_area_ratio_pct",
        "Proporción de superficie cosechada (%)",
        "percentage points"
    ),
    (
        "P13B",
        "production_per_planted_ha",
        "Producción por hectárea sembrada (kg/ha)",
        "kg/ha"
    ),
    (
        "P13C",
        "yield_anomaly_pct",
        "Anomalía de rendimiento (%)",
        "percentage points"
    )
]

results = []


# STEP 5 - Run regression models

for model_name, y_column, y_label, unit in models:

    model_df = positive_df[
        ["municipio_id", x_column, y_column]
    ].dropna().copy()

    X = sm.add_constant(model_df[[x_column]])
    y = model_df[y_column]

    model = sm.OLS(y, X).fit(
        cov_type="cluster",
        cov_kwds={
            "groups": model_df["municipio_id"]
        }
    )

    intercept = model.params["const"]
    slope = model.params[x_column]
    p_value = model.pvalues[x_column]

    ci_lower, ci_upper = model.conf_int().loc[x_column]

    print("\n" + "=" * 70)
    print(f"MODEL: {model_name}")
    print(f"Dependent variable: {y_column}")
    print("=" * 70)

    print(model.summary())


    # STEP 6 - Interpret regression coefficients

    print("\nMODEL INTERPRETATION")

    print(f"Observations: {len(model_df)}")
    print(f"Intercept: {intercept:.4f}")
    print(f"Slope per mm: {slope:.4f}")
    print(f"R-squared: {model.rsquared:.4f}")
    print(f"P-value: {p_value:.6g}")

    for increment in [10, 25, 50, 100]:

        print(
            f"Additional {increment} mm rainfall: "
            f"{slope * increment:.2f} {unit}"
        )


    # STEP 7 - Generate regression line

    x_line = np.linspace(
        model_df[x_column].min(),
        model_df[x_column].max(),
        200
    )

    y_line = intercept + slope * x_line


    # STEP 8 - Create regression figure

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

    plt.xlabel(
        "Anomalía positiva de precipitación (mm)"
    )

    plt.ylabel(y_label)

    plt.title(
        f"{y_label} y precipitación - Período E\n"
        "Solo observaciones con anomalía positiva\n"
        f"R² = {model.rsquared:.4f} | "
        f"n = {len(model_df)}"
    )

    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()

    figure_path = (
        figures_folder
        / f"{model_name}_Period_E_Positive_Only.png"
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

        file.write("\n\nMODEL INTERPRETATION\n")

        for increment in [10, 25, 50, 100]:

            file.write(
                f"Additional {increment} mm rainfall: "
                f"{slope * increment:.4f} {unit}\n"
            )


    # STEP 10 - Store regression statistics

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
        "change_per_10_mm": slope * 10,
        "change_per_25_mm": slope * 25,
        "change_per_50_mm": slope * 50,
        "change_per_100_mm": slope * 100,
        "change_50_mm_ci_lower": ci_lower * 50,
        "change_50_mm_ci_upper": ci_upper * 50,
        "outcome_unit": unit
    })


# STEP 11 - Save model comparison

results_df = pd.DataFrame(results)

results_df.to_csv(
    results_folder / "P13_Model_Comparison.csv",
    index=False
)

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
            "change_per_50_mm"
        ]
    ].round(4).to_string(index=False)
)


# STEP 12 - Compare P12 and P13

p12_results = pd.read_csv(
    results_folder / "P12_Model_Comparison.csv"
)

p12_results = p12_results[
    p12_results["model"].isin(
        ["P12A", "P12B", "P12C"]
    )
].copy()

p12_results["sample"] = "All observations"

p13_results = results_df.copy()

p13_results["sample"] = "Positive anomalies only"

comparison_columns = [
    "model",
    "sample",
    "agricultural_outcome",
    "observations",
    "slope",
    "r_squared",
    "p_value"
]

comparison_df = pd.concat(
    [
        p12_results[comparison_columns],
        p13_results[comparison_columns]
    ],
    ignore_index=True
)

comparison_df["change_per_50_mm"] = (
    comparison_df["slope"] * 50
)

comparison_df = comparison_df.sort_values(
    ["agricultural_outcome", "model"]
)

print("\n" + "=" * 70)
print("P12 VS P13 COMPARISON")
print("=" * 70)

print(
    comparison_df.round(4).to_string(index=False)
)

comparison_df.to_csv(
    results_folder / "P13_All_vs_Positive_Comparison.csv",
    index=False
)

print("\nP13 completed successfully!")

# RESULTS AND INTERPRETATION
#
# All three conditional regression models completed
# successfully using 252 municipality-campaign
# observations with positive rainfall anomalies
# during ORA Period E.
#
# P13A - Harvested area ratio:
# Slope = -0.0270 percentage points per mm.
# R2 = 0.0367.
# P-value = 0.0104.
#
# An additional 50 mm of positive rainfall anomaly
# was associated with a 1.35 percentage-point
# reduction in the harvested area ratio.
#
# P13B - Production per planted hectare:
# Slope = -5.1592 kg/ha per mm.
# R2 = 0.0555.
#
# An additional 50 mm of positive rainfall anomaly
# was associated with 257.96 kg/ha less production
# per planted hectare.
#
# P13C - Yield anomaly:
# Slope = -0.0205 percentage points per mm.
# R2 = 0.0015.
# P-value = 0.4196.
#
# Conventional yield anomaly did not show a
# statistically significant linear association.
#
# COMPARISON WITH P12
#
# The harvested area ratio slope was approximately
# 2.2 times larger in absolute magnitude when
# restricting the sample to positive anomalies.
#
# The results provide additional preliminary
# support for hypothesis H4 and the inclusion
# of alternative agricultural outcomes.
#
# LIMITATIONS
#
# Different samples prevent direct interpretation
# of R2 differences as improvements in prediction.
#
# Differences between slopes have not been
# formally tested.
#
# P-values are not adjusted for multiple testing.
#
# Positive rainfall anomalies do not necessarily
# indicate excessive soil moisture or waterlogging.
#
# Municipality-clustered standard errors do not
# account for all spatial and campaign dependence.
#
# The results represent associations, not causality.
