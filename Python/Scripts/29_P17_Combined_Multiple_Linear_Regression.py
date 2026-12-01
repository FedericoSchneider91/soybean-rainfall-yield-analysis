# ============================================================
# P17 - Combined Multiple Linear Regression
# First-season soybean - Buenos Aires Province
# Campaigns: 2010/11 to 2019/20
# ============================================================

# STEP 1 - Import libraries

import sqlite3
from pathlib import Path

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


# STEP 3 - Define project folders

scripts_folder = Path(__file__).resolve().parent
python_folder = scripts_folder.parent
project_folder = python_folder.parent

database_path = (
    project_folder
    / "SQL Queries"
    / "Rainfall & Soybean Yield in Buenos Aires 2010-2020.db"
)

results_folder = python_folder / "Results"

results_folder.mkdir(
    parents=True,
    exist_ok=True
)

if not database_path.is_file():
    raise FileNotFoundError(
        f"Database not found: {database_path}"
    )

print("Database:", database_path)
print("Results folder:", results_folder)


# STEP 4 - Load analytical dataset

with sqlite3.connect(database_path) as connection:

    df = pd.read_sql_query(
        """
        SELECT *
        FROM statistical_analysis
        """,
        connection
    )

print("\nDataset loaded successfully!")
print("Total observations:", len(df))


# STEP 5 - Define agricultural outcomes

outcomes = [
    "yield_anomaly_pct",
    "harvested_area_ratio_pct",
    "production_per_planted_ha"
]


# STEP 6 - Define rainfall indicators

period_C = [
    "growing_season_deficit_mm",
    "growing_season_positive_anomaly_mm",
    "growing_season_longest_dry_spell",
    "growing_season_rainfall_concentration"
]

period_D_quantity = [
    "D_deficit_mm",
    "D_positive_anomaly_mm"
]

period_D_distribution = [
    "D_longest_dry_spell",
    "D_rainfall_concentration"
]

period_E = [
    "E_deficit_mm",
    "E_positive_anomaly_mm",
    "E_longest_dry_spell",
    "E_rainfall_concentration"
]


# STEP 7 - Define model specifications

model_specs = {

    "P17A": (
        period_C
    ),

    "P17B": (
        period_C
        + period_D_quantity
    ),

    "P17C": (
        period_C
        + period_D_quantity
        + period_D_distribution
    ),

    "P17D": (
        period_C
        + period_D_quantity
        + period_D_distribution
        + period_E
    )
}

all_predictors = model_specs["P17D"]


# STEP 8 - Define interpretation increments

increments = {}

for variable in all_predictors:

    if variable.endswith("_mm"):
        increments[variable] = 50

    elif variable.endswith("_dry_spell"):
        increments[variable] = 5

    elif variable.endswith("_concentration"):
        increments[variable] = 0.05


# STEP 9 - Validate analytical dataset

required_columns = [
    "municipio_id",
    "campania"
] + outcomes + all_predictors

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

if df[["municipio_id", "campania"]].isna().any().any():
    raise ValueError("Missing observation keys found.")

if df.duplicated(
    subset=["municipio_id", "campania"]
).any():

    raise ValueError(
        "Duplicate observation keys found."
    )

for column in outcomes + all_predictors:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

df[outcomes + all_predictors] = (
    df[outcomes + all_predictors]
    .replace([np.inf, -np.inf], np.nan)
)

print("\nMISSING VALUES")

print(
    df[required_columns].isna().sum()
)


# STEP 10 - Create common analytical sample

# All specifications and outcomes use the same sample.
# This allows consistent model comparisons.

model_df = df[
    required_columns
].dropna().copy()

print("\nCOMMON ANALYTICAL SAMPLE")

print("Observations:", len(model_df))

print(
    "Municipalities:",
    model_df["municipio_id"].nunique()
)

print(
    "Campaigns:",
    model_df["campania"].nunique()
)

print(
    "Excluded observations:",
    len(df) - len(model_df)
)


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

        # Check for exact linear dependence.

        if np.linalg.matrix_rank(
            X.to_numpy()
        ) < X.shape[1]:

            raise ValueError(
                f"Rank-deficient model: {model_name}"
            )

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

            "bic": model.bic,

            "rmse_in_sample": np.sqrt(
                np.mean(model.resid ** 2)
            )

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


        # STEP 15 - Evaluate multicollinearity

        print("\nVARIANCE INFLATION FACTORS")

        for variable in variables:

            variable_index = X.columns.get_loc(
                variable
            )

            vif = variance_inflation_factor(
                X.to_numpy(),
                variable_index
            )

            if vif >= 10:

                vif_status = "High"

            elif vif >= 5:

                vif_status = "Elevated"

            else:

                vif_status = "Below 5"

            print(
                f"{variable}: {vif:.4f} "
                f"({vif_status})"
            )

            vif_results.append({

                "outcome": outcome,

                "model": model_name,

                "variable": variable,

                "vif": vif,

                "vif_status": vif_status

            })


        # STEP 16 - Agricultural interpretation

        if outcome == "production_per_planted_ha":

            unit = "kg/ha"

        else:

            unit = "percentage points"

        for variable in variables:

            increment = increments[variable]

            interpretation_results.append({

                "outcome": outcome,

                "model": model_name,

                "variable": variable,

                "increment": increment,

                "estimated_change": (
                    model.params[variable]
                    * increment
                ),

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


        # STEP 17 - Save individual regression summaries

        summary_path = (
            results_folder
            / f"{model_name}_{outcome}_Summary.txt"
        )

        summary_path.write_text(
            model.summary().as_text(),
            encoding="utf-8"
        )


# STEP 18 - Create results DataFrames

models_df = pd.DataFrame(model_results)

coefficients_df = pd.DataFrame(
    coefficient_results
)

vif_df = pd.DataFrame(vif_results)

interpretation_df = pd.DataFrame(
    interpretation_results
)


# STEP 19 - Print model comparison

print("\n" + "=" * 75)
print("FINAL MODEL COMPARISON")
print("=" * 75)

print(
    models_df.round(4).to_string(index=False)
)


# STEP 20 - Print coefficient comparison

print("\n" + "=" * 75)
print("COEFFICIENT COMPARISON")
print("=" * 75)

print(
    coefficients_df.round(4).to_string(index=False)
)


# STEP 21 - Print multicollinearity comparison

print("\n" + "=" * 75)
print("MULTICOLLINEARITY COMPARISON")
print("=" * 75)

print(
    vif_df.round(4).to_string(index=False)
)


# STEP 22 - Print agricultural interpretation

print("\n" + "=" * 75)
print("AGRICULTURAL INTERPRETATION")
print("=" * 75)

print(
    interpretation_df.round(4).to_string(index=False)
)


# STEP 23 - Select preferred specifications

selection_results = []

print("\n" + "=" * 75)
print("MODEL SELECTION")
print("=" * 75)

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


# STEP 24 - Extract priority findings

priority_variables = [

    "growing_season_deficit_mm",

    "growing_season_longest_dry_spell",

    "growing_season_rainfall_concentration",

    "D_deficit_mm",

    "D_longest_dry_spell",

    "D_rainfall_concentration",

    "E_positive_anomaly_mm"

]

priority_df = interpretation_df[

    (interpretation_df["model"] == "P17D")

    &

    (
        interpretation_df["variable"]
        .isin(priority_variables)
    )

].copy()

print("\n" + "=" * 75)
print("PRIORITY RESEARCH FINDINGS - P17D")
print("=" * 75)

print(
    priority_df.round(4).to_string(index=False)
)


# STEP 25 - Export results

models_df.to_csv(

    results_folder / "P17_Model_Comparison.csv",

    index=False

)

coefficients_df.to_csv(

    results_folder / "P17_Coefficient_Comparison.csv",

    index=False

)

vif_df.to_csv(

    results_folder / "P17_VIF_Comparison.csv",

    index=False

)

interpretation_df.to_csv(

    results_folder / "P17_Agricultural_Interpretation.csv",

    index=False

)

selection_df.to_csv(

    results_folder / "P17_Model_Selection.csv",

    index=False

)

priority_df.to_csv(

    results_folder / "P17_Priority_Findings.csv",

    index=False

)

print("\nResults exported successfully!")

print("Results folder:", results_folder)

print("\nP17 completed successfully!")
