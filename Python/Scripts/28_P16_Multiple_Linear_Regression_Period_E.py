# ============================================================
# P16 - Multiple Linear Regression - Period E
# First-season soybean - Buenos Aires Province
# Campaigns: 2010/11 to 2019/20
# ============================================================

# STEP 1 - Import libraries

import sqlite3
from pathlib import Path
from tkinter import Tk, filedialog

import pandas as pd
import numpy as np
import statsmodels.api as sm

from statsmodels.stats.outliers_influence import (
    variance_inflation_factor
)

# STEP 2 - Configure display options

pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", None)
pd.set_option("display.width", 220)

# STEP 3 - Select SQLite database

database_path = (
    Path(__file__).resolve().parents[2]
    / "SQL Queries"
    / "Rainfall & Soybean Yield in Buenos Aires 2010-2020.db"
)
if not database_path.is_file():
    raise FileNotFoundError(database_path)

# STEP 4 - Create results folder

project_folder = Path(__file__).resolve().parent

results_folder = (
    project_folder
    / "P16_Regression_Results"
)

results_folder.mkdir(
    parents=True,
    exist_ok=True
)

# STEP 5 - Load analytical dataset

with sqlite3.connect(database_path) as connection:

    df = pd.read_sql_query(
        """
        SELECT *
        FROM statistical_analysis
        """,
        connection
    )

print("Dataset loaded successfully!")
print("Total observations:", len(df))

# STEP 6 - Define agricultural outcomes

outcomes = [
    "harvested_area_ratio_pct",
    "production_per_planted_ha",
    "yield_anomaly_pct"
]

# STEP 7 - Define rainfall indicators

predictors = [
    "E_deficit_mm",
    "E_positive_anomaly_mm",
    "E_longest_dry_spell",
    "E_rainfall_concentration",
    "E_rx5day_mm"
]

# STEP 8 - Define model specifications

model_specs = {
    "P16A": predictors[:2],
    "P16B": predictors[:3],
    "P16C": predictors[:4],
    "P16D": predictors[:5]
}

# STEP 9 - Define interpretation increments

increments = {
    "E_deficit_mm": 50,
    "E_positive_anomaly_mm": 50,
    "E_longest_dry_spell": 5,
    "E_rainfall_concentration": 0.05,
    "E_rx5day_mm": 50
}

# STEP 10 - Validate required columns

required_columns = [
    "municipio_id",
    "campania"
] + outcomes + predictors

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

if df.duplicated(
    subset=["municipio_id", "campania"]
).any():
    raise ValueError("Duplicate observation keys found.")

# Convert analytical variables to numeric

for column in outcomes + predictors:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

df[outcomes + predictors] = (
    df[outcomes + predictors]
    .replace([np.inf, -np.inf], np.nan)
)

print("\nMISSING VALUES")
print(df[required_columns].isna().sum())

# STEP 11 - Initialize result containers

model_results = []
coefficient_results = []
vif_results = []
interpretation_results = []

# STEP 12 - Estimate regression models

for outcome in outcomes:

    print("\n" + "=" * 75)
    print("AGRICULTURAL OUTCOME:", outcome)
    print("=" * 75)

    # Use the same observations in all four
    # specifications for this outcome.

    model_df = df[
        ["municipio_id", outcome] + predictors
    ].dropna().copy()

    print("Observations:", len(model_df))
    print(
        "Excluded observations:",
        len(df) - len(model_df)
    )

    previous_r_squared = None

    for model_name, variables in model_specs.items():

        print("\n" + "-" * 75)
        print("MODEL:", model_name)
        print("-" * 75)

        X = sm.add_constant(
            model_df[variables],
            has_constant="add"
        )

        y = model_df[outcome]

        # Cluster standard errors by municipality.

        model = sm.OLS(y, X).fit(
            cov_type="cluster",
            cov_kwds={
                "groups": model_df["municipio_id"]
            },
            use_t=True
        )

        print(model.summary())

        # STEP 13 - Store model performance

        if previous_r_squared is None:
            delta_r_squared = np.nan
        else:
            delta_r_squared = (
                model.rsquared
                - previous_r_squared
            )

        model_results.append({
            "outcome": outcome,
            "model": model_name,
            "observations": int(model.nobs),
            "municipalities": (
                model_df["municipio_id"].nunique()
            ),
            "predictors": len(variables),
            "r_squared": model.rsquared,
            "adjusted_r_squared": model.rsquared_adj,
            "delta_r_squared": delta_r_squared,
            "aic": model.aic,
            "bic": model.bic
        })

        previous_r_squared = model.rsquared

        # STEP 14 - Store regression coefficients

        confidence_intervals = model.conf_int()

        for variable in X.columns:

            coefficient_results.append({
                "outcome": outcome,
                "model": model_name,
                "variable": variable,
                "coefficient": model.params[variable],
                "standard_error": model.bse[variable],
                "p_value": model.pvalues[variable],
                "ci_lower": (
                    confidence_intervals.loc[variable, 0]
                ),
                "ci_upper": (
                    confidence_intervals.loc[variable, 1]
                )
            })

        # STEP 15 - Calculate VIF

        print("\nVARIANCE INFLATION FACTORS")

        for variable in variables:

            variable_index = X.columns.get_loc(
                variable
            )

            vif = variance_inflation_factor(
                X.to_numpy(),
                variable_index
            )

            print(
                f"{variable}: {vif:.4f}"
            )

            vif_results.append({
                "outcome": outcome,
                "model": model_name,
                "variable": variable,
                "vif": vif
            })

        # STEP 16 - Calculate agricultural interpretation

        if outcome == "production_per_planted_ha":
            unit = "kg/ha"
        else:
            unit = "percentage points"

        for variable in variables:

            increment = increments[variable]

            estimated_change = (
                model.params[variable] * increment
            )

            interpretation_results.append({
                "outcome": outcome,
                "model": model_name,
                "variable": variable,
                "increment": increment,
                "estimated_change": estimated_change,
                "ci_lower": (
                    confidence_intervals.loc[variable, 0]
                    * increment
                ),
                "ci_upper": (
                    confidence_intervals.loc[variable, 1]
                    * increment
                ),
                "p_value": model.pvalues[variable],
                "unit": unit
            })

# STEP 17 - Create results DataFrames

models_df = pd.DataFrame(model_results)

coefficients_df = pd.DataFrame(
    coefficient_results
)

vif_df = pd.DataFrame(vif_results)

interpretation_df = pd.DataFrame(
    interpretation_results
)

# STEP 18 - Print final model comparison

print("\n" + "=" * 75)
print("FINAL MODEL COMPARISON")
print("=" * 75)

print(
    models_df.round(4).to_string(index=False)
)

# STEP 19 - Print coefficient comparison

print("\n" + "=" * 75)
print("COEFFICIENT COMPARISON")
print("=" * 75)

print(
    coefficients_df.round(4).to_string(index=False)
)

# STEP 20 - Print multicollinearity comparison

print("\n" + "=" * 75)
print("MULTICOLLINEARITY COMPARISON")
print("=" * 75)

print(
    vif_df.round(4).to_string(index=False)
)

# STEP 21 - Print agricultural interpretation

print("\n" + "=" * 75)
print("AGRICULTURAL INTERPRETATION")
print("=" * 75)

print(
    interpretation_df.round(4).to_string(index=False)
)

# STEP 22 - Select preferred models

print("\n" + "=" * 75)
print("MODEL SELECTION")
print("=" * 75)

selection_results = []

for outcome in outcomes:

    subset = models_df[
        models_df["outcome"] == outcome
    ]

    best_adjusted_r2 = subset.loc[
        subset["adjusted_r_squared"].idxmax(),
        "model"
    ]

    best_aic = subset.loc[
        subset["aic"].idxmin(),
        "model"
    ]

    best_bic = subset.loc[
        subset["bic"].idxmin(),
        "model"
    ]

    print("\nOutcome:", outcome)

    print(
        "Highest adjusted R-squared:",
        best_adjusted_r2
    )

    print("Lowest AIC:", best_aic)
    print("Lowest BIC:", best_bic)

    selection_results.append({
        "outcome": outcome,
        "highest_adjusted_r_squared": best_adjusted_r2,
        "lowest_aic": best_aic,
        "lowest_bic": best_bic
    })

selection_df = pd.DataFrame(selection_results)

# STEP 23 - Export results

models_df.to_csv(
    results_folder / "P16_Model_Comparison.csv",
    index=False
)

coefficients_df.to_csv(
    results_folder / "P16_Coefficient_Comparison.csv",
    index=False
)

vif_df.to_csv(
    results_folder / "P16_VIF_Comparison.csv",
    index=False
)

interpretation_df.to_csv(
    results_folder / "P16_Agricultural_Interpretation.csv",
    index=False
)

selection_df.to_csv(
    results_folder / "P16_Model_Selection.csv",
    index=False
)

print("\nResults exported successfully!")
print("Results folder:", results_folder)

print("\nP16 completed successfully!")

# ============================================================
# P16 - PRELIMINARY FINDINGS
# ============================================================
#
# Observations: 877
# Municipalities: 96
#
# P16C - Positive rainfall anomaly:
#
# Additional 50 mm:
# Harvested area ratio: -1.0065 percentage points
# p-value: 0.0293
#
# Production per planted hectare: -138.7232 kg/ha
# p-value: 0.0080
#
# Yield anomaly: +0.3083 percentage points
# p-value: 0.7810
#
# P16D improves in-sample model fit but introduces
# elevated multicollinearity:
#
# Positive rainfall anomaly VIF: 6.0733
# Maximum five-day rainfall VIF: 8.4718
#
# Retain P16C as the primary interpretative candidate
# and P16D for further sensitivity analysis.
#
# Preliminary evidence supports hypothesis H4
# regarding harvested area and production losses.
#
# Associations should not be interpreted as causal.
# Final model selection remains pending.
# ============================================================
