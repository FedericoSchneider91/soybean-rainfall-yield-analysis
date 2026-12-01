# P14 - Multiple Linear Regression
# First-season soybean - Buenos Aires Province
# Campaigns: 2010/11 to 2019/20
# Complete growing season - Period C

# STEP 1 - Import libraries

import sqlite3
from pathlib import Path

import pandas as pd
import statsmodels.api as sm

from statsmodels.stats.outliers_influence import (
    variance_inflation_factor
)


# STEP 2 - Define project folders

project_folder = Path(__file__).resolve().parents[2]

database_path = (
    project_folder
    / "SQL Queries"
    / "Rainfall & Soybean Yield in Buenos Aires 2010-2020.db"
)

results_folder = project_folder / "Python" / "Results"

results_folder.mkdir(parents=True, exist_ok=True)

if not database_path.is_file():
    raise FileNotFoundError(database_path)


# STEP 3 - Load the analytical dataset

with sqlite3.connect(database_path) as conn:

    df = pd.read_sql_query(
        "SELECT * FROM statistical_analysis",
        conn
    )

print("Dataset loaded successfully!")
print("Original observations:", len(df))


# STEP 4 - Define regression variables

dependent_variable = "yield_anomaly_pct"

deficit = "growing_season_deficit_mm"

positive = "growing_season_positive_anomaly_mm"

dry_spell = "growing_season_longest_dry_spell"

concentration = "growing_season_rainfall_concentration"

rx5day = "growing_season_rx5day_mm"


# STEP 5 - Define progressive regression models

models = {
    "P14A": [
        deficit,
        positive
    ],

    "P14B": [
        deficit,
        positive,
        dry_spell
    ],

    "P14C": [
        deficit,
        positive,
        dry_spell,
        concentration
    ],

    "P14D": [
        deficit,
        positive,
        dry_spell,
        concentration,
        rx5day
    ]
}


# STEP 6 - Prepare a common analytical sample

required_columns = [
    "municipio_id",
    "campania",
    dependent_variable
] + models["P14D"]

analysis_df = df[required_columns].dropna().copy()

print("\nANALYTICAL SAMPLE")
print("Valid observations:", len(analysis_df))
print("Excluded observations:", len(df) - len(analysis_df))
print("Municipalities:", analysis_df["municipio_id"].nunique())
print("Campaigns:", analysis_df["campania"].nunique())

if analysis_df.duplicated(
    ["municipio_id", "campania"]
).any():
    raise ValueError("Duplicate observation keys detected.")


# STEP 7 - Prepare results containers

model_results = []
coefficient_results = []
vif_results = []

previous_r_squared = None


# STEP 8 - Estimate multiple regression models

for model_name, variables in models.items():

    print("\n" + "=" * 70)
    print("MODEL:", model_name)
    print("=" * 70)

    X = analysis_df[variables]

    X = sm.add_constant(X)

    y = analysis_df[dependent_variable]

    model = sm.OLS(y, X).fit(
        cov_type="cluster",
        cov_kwds={
            "groups": analysis_df["municipio_id"]
        }
    )

    print(model.summary())


    # STEP 9 - Calculate confidence intervals

    confidence_intervals = model.conf_int()


    # STEP 10 - Save individual coefficients

    for variable in model.params.index:

        coefficient_results.append({
            "model": model_name,
            "variable": variable,
            "coefficient": model.params[variable],
            "standard_error": model.bse[variable],
            "p_value": model.pvalues[variable],
            "ci_lower": confidence_intervals.loc[variable, 0],
            "ci_upper": confidence_intervals.loc[variable, 1]
        })


    # STEP 11 - Calculate multicollinearity (VIF)

    print("\nVARIANCE INFLATION FACTORS")

    for i, variable in enumerate(X.columns):

        if variable == "const":
            continue

        vif = variance_inflation_factor(
            X.values,
            i
        )

        print(variable, ":", round(vif, 4))

        vif_results.append({
            "model": model_name,
            "variable": variable,
            "vif": vif
        })


    # STEP 12 - Calculate improvement in R-squared

    if previous_r_squared is None:

        delta_r_squared = None

    else:

        delta_r_squared = (
            model.rsquared - previous_r_squared
        )

    previous_r_squared = model.rsquared


    # STEP 13 - Register model performance

    model_results.append({
        "model": model_name,
        "observations": int(model.nobs),
        "predictors": len(variables),
        "r_squared": model.rsquared,
        "adjusted_r_squared": model.rsquared_adj,
        "delta_r_squared": delta_r_squared,
        "aic": model.aic,
        "bic": model.bic
    })


    # STEP 14 - Save complete regression summary

    summary_path = (
        results_folder
        / f"{model_name}_Regression_Summary.txt"
    )

    with open(
        summary_path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(model.summary().as_text())


# STEP 15 - Create comparison tables

models_df = pd.DataFrame(model_results)

coefficients_df = pd.DataFrame(coefficient_results)

vif_df = pd.DataFrame(vif_results)


# STEP 16 - Display final results

print("\n" + "=" * 70)
print("FINAL MODEL COMPARISON")
print("=" * 70)

print(
    models_df.round(4).to_string(index=False)
)

print("\n" + "=" * 70)
print("COEFFICIENT COMPARISON")
print("=" * 70)

print(
    coefficients_df.round(4).to_string(index=False)
)

print("\n" + "=" * 70)
print("MULTICOLLINEARITY COMPARISON")
print("=" * 70)

print(
    vif_df.round(4).to_string(index=False)
)


# STEP 17 - Export results

models_df.to_csv(
    results_folder / "P14_Model_Comparison.csv",
    index=False
)

coefficients_df.to_csv(
    results_folder / "P14_Coefficient_Comparison.csv",
    index=False
)

vif_df.to_csv(
    results_folder / "P14_VIF_Comparison.csv",
    index=False
)

print("\nP14 completed successfully!")

# FINAL RESULTS AND INTERPRETATION
#
# All four models were estimated using 878 observations.
#
# P14A R-squared: 0.2081
# P14B R-squared: 0.2256
# P14C R-squared: 0.2406
# P14D R-squared: 0.2410
#
# P14C is the preferred preliminary model because it
# achieves the highest adjusted R-squared and the
# lowest AIC and BIC.
#
# Rainfall distribution, measured through consecutive
# dry days and rainfall concentration, remains
# negatively associated with first-season soybean
# yield performance after accounting for rainfall
# deficits and positive rainfall anomalies.
#
# Adding rainfall distribution indicators increases
# R-squared by approximately 3.25 percentage points
# compared with the rainfall anomaly model.
#
# The rainfall deficit coefficient remains stable
# across all four model specifications.
#
# Maximum five-day rainfall does not provide meaningful
# additional explanatory power in P14D.
#
# No problematic linear multicollinearity was detected.
#
# Results represent observational associations,
# not causal effects.
#
# Further validation through nonlinear regression,
# municipality and campaign fixed effects, and
# sensitivity analysis is required.
