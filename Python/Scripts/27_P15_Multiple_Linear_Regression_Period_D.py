# P15 - Multiple Linear Regression - Period D
# Soybean Agroclimatology - Buenos Aires Province
# Crop: First-season soybean
# Campaigns: 2010/11 to 2019/20

# ============================================================
# STEP 1 - Import libraries
# ============================================================

import sqlite3
from pathlib import Path

import pandas as pd
import numpy as np
import statsmodels.api as sm

from statsmodels.stats.outliers_influence import (
    variance_inflation_factor
)

print("Libraries imported successfully!")


# ============================================================
# STEP 2 - Define project paths
# ============================================================

project_folder = Path(__file__).resolve().parents[2]

database_path = (
    project_folder
    / "SQL Queries"
    / "Rainfall & Soybean Yield in Buenos Aires 2010-2020.db"
)

results_folder = (
    project_folder
    / "Python"
    / "Results"
)

results_folder.mkdir(parents=True, exist_ok=True)

print("\nProject folder:")
print(project_folder)

print("\nDatabase path:")
print(database_path)

if not database_path.is_file():
    raise FileNotFoundError(
        f"Database not found: {database_path}"
    )


# ============================================================
# STEP 3 - Load the analytical dataset
# ============================================================

query = """
SELECT
    municipio_id,
    municipio_nombre,
    campania,
    ora_calendar_code,
    yield_anomaly_pct,
    olympic_yield_anomaly_pct,
    D_deficit_mm,
    D_positive_anomaly_mm,
    D_longest_dry_spell,
    D_rainfall_concentration,
    D_rx5day_mm
FROM statistical_analysis
ORDER BY municipio_id, campania;
"""

with sqlite3.connect(database_path) as conn:
    df = pd.read_sql_query(query, conn)

print("\nDataset loaded successfully!")
print("Original observations:", len(df))


# ============================================================
# STEP 4 - Define dependent and independent variables
# ============================================================

dependent_variable = "yield_anomaly_pct"

independent_variables = [
    "D_deficit_mm",
    "D_positive_anomaly_mm",
    "D_longest_dry_spell",
    "D_rainfall_concentration",
    "D_rx5day_mm"
]

required_columns = [
    "municipio_id",
    "campania",
    dependent_variable
] + independent_variables


# ============================================================
# STEP 5 - Validate numerical variables
# ============================================================

numeric_columns = [
    dependent_variable
] + independent_variables

for column in numeric_columns:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

df[numeric_columns] = df[numeric_columns].replace(
    [np.inf, -np.inf],
    np.nan
)

print("\n" + "=" * 70)
print("MISSING VALUES")
print("=" * 70)

print(df[required_columns].isna().sum())


# ============================================================
# STEP 6 - Prepare a common regression sample
# ============================================================

# All four models use the same observations.
# This ensures that differences in model performance
# are not caused by changes in sample composition.

regression_df = df.dropna(
    subset=required_columns
).copy()

regression_df = regression_df.reset_index(drop=True)

duplicate_keys = regression_df.duplicated(
    subset=["municipio_id", "campania"]
).sum()

if duplicate_keys > 0:
    raise ValueError(
        "Duplicate municipality-campaign observations found."
    )

print("\n" + "=" * 70)
print("REGRESSION DATASET")
print("=" * 70)

print("Original observations:", len(df))

print(
    "Valid observations:",
    len(regression_df)
)

print(
    "Excluded observations:",
    len(df) - len(regression_df)
)

print(
    "Municipalities:",
    regression_df["municipio_id"].nunique()
)

print(
    "Campaigns:",
    regression_df["campania"].nunique()
)

print("Duplicate observation keys:", duplicate_keys)


# ============================================================
# STEP 7 - Descriptive statistics
# ============================================================

print("\n" + "=" * 70)
print("DESCRIPTIVE STATISTICS")
print("=" * 70)

print(
    regression_df[numeric_columns]
    .describe()
    .round(4)
    .to_string()
)


# ============================================================
# STEP 8 - Define progressive model specifications
# ============================================================

model_specifications = {

    "P15A": [
        "D_deficit_mm",
        "D_positive_anomaly_mm"
    ],

    "P15B": [
        "D_deficit_mm",
        "D_positive_anomaly_mm",
        "D_longest_dry_spell"
    ],

    "P15C": [
        "D_deficit_mm",
        "D_positive_anomaly_mm",
        "D_longest_dry_spell",
        "D_rainfall_concentration"
    ],

    "P15D": [
        "D_deficit_mm",
        "D_positive_anomaly_mm",
        "D_longest_dry_spell",
        "D_rainfall_concentration",
        "D_rx5day_mm"
    ]
}


# ============================================================
# STEP 9 - Create containers for regression results
# ============================================================

model_results = []

coefficient_results = []

vif_results = []

fitted_models = {}


# ============================================================
# STEP 10 - Define the multiple regression function
# ============================================================

def run_multiple_regression(model_name, predictors):

    print("\n" + "=" * 70)
    print(model_name)
    print("=" * 70)

    print("\nDependent variable:")
    print(dependent_variable)

    print("\nIndependent variables:")

    for predictor in predictors:
        print(predictor)

    # Define dependent variable

    y = regression_df[dependent_variable]

    # Define independent variables

    X = regression_df[predictors]

    # Add intercept

    X = sm.add_constant(
        X,
        has_constant="add"
    )

    # Estimate OLS regression using
    # municipality-clustered standard errors

    model = sm.OLS(y, X).fit(
        cov_type="cluster",
        cov_kwds={
            "groups": regression_df["municipio_id"]
        }
    )

    fitted_models[model_name] = model

    # Display regression summary

    print("\n")
    print(model.summary())

    # Save regression summary

    summary_path = (
        results_folder
        / f"{model_name}_Regression_Summary.txt"
    )

    summary_path.write_text(
        model.summary().as_text(),
        encoding="utf-8"
    )

    # Calculate confidence intervals

    confidence_intervals = model.conf_int(
        alpha=0.05
    )

    # Store model performance

    model_results.append({

        "model": model_name,

        "observations": int(model.nobs),

        "predictors": len(predictors),

        "r_squared": model.rsquared,

        "adjusted_r_squared": model.rsquared_adj,

        "aic": model.aic,

        "bic": model.bic

    })

    # Store regression coefficients

    for variable in model.params.index:

        coefficient_results.append({

            "model": model_name,

            "variable": variable,

            "coefficient": model.params[variable],

            "standard_error": model.bse[variable],

            "p_value": model.pvalues[variable],

            "ci_lower":
                confidence_intervals.loc[variable, 0],

            "ci_upper":
                confidence_intervals.loc[variable, 1]

        })

    # Calculate Variance Inflation Factors

    print("\nVARIANCE INFLATION FACTORS")

    for variable in predictors:

        variable_index = X.columns.get_loc(variable)

        vif_value = variance_inflation_factor(
            X.values,
            variable_index
        )

        vif_results.append({

            "model": model_name,

            "variable": variable,

            "vif": vif_value

        })

        print(
            f"{variable}: {vif_value:.4f}"
        )

    return model


# ============================================================
# STEP 11 - Estimate all four regression models
# ============================================================

for model_name, predictors in model_specifications.items():

    run_multiple_regression(
        model_name,
        predictors
    )


# ============================================================
# STEP 12 - Create model comparison DataFrame
# ============================================================

models_df = pd.DataFrame(model_results)

models_df["delta_r_squared"] = (
    models_df["r_squared"].diff()
)

models_df = models_df[
    [
        "model",
        "observations",
        "predictors",
        "r_squared",
        "adjusted_r_squared",
        "delta_r_squared",
        "aic",
        "bic"
    ]
]


# ============================================================
# STEP 13 - Create coefficient comparison DataFrame
# ============================================================

coefficients_df = pd.DataFrame(
    coefficient_results
)


# ============================================================
# STEP 14 - Create multicollinearity comparison DataFrame
# ============================================================

vif_df = pd.DataFrame(vif_results)


# ============================================================
# STEP 15 - Calculate agricultural interpretations
# ============================================================

# Express regression coefficients using meaningful
# agricultural changes in each independent variable.

interpretation_scales = {

    "D_deficit_mm": 50,

    "D_positive_anomaly_mm": 50,

    "D_longest_dry_spell": 5,

    "D_rainfall_concentration": 0.05,

    "D_rx5day_mm": 50

}

interpretation_results = []

for _, row in coefficients_df.iterrows():

    variable = row["variable"]

    if variable not in interpretation_scales:
        continue

    scale = interpretation_scales[variable]

    interpretation_results.append({

        "model": row["model"],

        "variable": variable,

        "predictor_increase": scale,

        "estimated_yield_change_pp":
            row["coefficient"] * scale,

        "ci_lower_pp":
            row["ci_lower"] * scale,

        "ci_upper_pp":
            row["ci_upper"] * scale,

        "p_value": row["p_value"]

    })

interpretation_df = pd.DataFrame(
    interpretation_results
)


# ============================================================
# STEP 16 - Display final model comparison
# ============================================================

print("\n" + "=" * 70)
print("FINAL MODEL COMPARISON")
print("=" * 70)

print(
    models_df.round(4).to_string(index=False)
)


# ============================================================
# STEP 17 - Display coefficient comparison
# ============================================================

print("\n" + "=" * 70)
print("COEFFICIENT COMPARISON")
print("=" * 70)

print(
    coefficients_df.round(4).to_string(index=False)
)


# ============================================================
# STEP 18 - Display multicollinearity comparison
# ============================================================

print("\n" + "=" * 70)
print("MULTICOLLINEARITY COMPARISON")
print("=" * 70)

print(
    vif_df.round(4).to_string(index=False)
)


# ============================================================
# STEP 19 - Display agricultural interpretations
# ============================================================

print("\n" + "=" * 70)
print("AGRICULTURAL INTERPRETATION")
print("=" * 70)

print(
    interpretation_df.round(4).to_string(index=False)
)


# ============================================================
# STEP 20 - Identify preferred models by selection criteria
# ============================================================

best_adjusted_r_squared = models_df.loc[
    models_df["adjusted_r_squared"].idxmax()
]

best_aic = models_df.loc[
    models_df["aic"].idxmin()
]

best_bic = models_df.loc[
    models_df["bic"].idxmin()
]

print("\n" + "=" * 70)
print("MODEL SELECTION")
print("=" * 70)

print(
    "Highest adjusted R-squared:",
    best_adjusted_r_squared["model"]
)

print(
    "Lowest AIC:",
    best_aic["model"]
)

print(
    "Lowest BIC:",
    best_bic["model"]
)


# ============================================================
# STEP 21 - Export results
# ============================================================

models_df.to_csv(

    results_folder
    / "P15_Model_Comparison.csv",

    index=False
)

coefficients_df.to_csv(

    results_folder
    / "P15_Coefficient_Comparison.csv",

    index=False
)

vif_df.to_csv(

    results_folder
    / "P15_VIF_Comparison.csv",

    index=False
)

interpretation_df.to_csv(

    results_folder
    / "P15_Agricultural_Interpretation.csv",

    index=False
)

print("\nResults exported successfully!")

print("\nP15 completed successfully!")

# ============================================================
# P15 - RESULTS AND CONCLUSIONS
# ============================================================
#
# All four models contain 878 observations.
#
# Model performance:
# P15A R-squared: 0.0926
# P15B R-squared: 0.1036
# P15C R-squared: 0.1062
# P15D R-squared: 0.1483
#
# P15D has the highest adjusted R-squared
# and the lowest AIC and BIC.
#
# P15D estimated conditional associations:
#
# Additional 50 mm rainfall deficit:
# -0.25 percentage points (p = 0.8413)
#
# Additional 50 mm positive rainfall anomaly:
# -5.43 percentage points
#
# Additional 5 consecutive dry days:
# -3.38 percentage points
#
# Additional 0.05 rainfall concentration:
# -2.74 percentage points
#
# Additional 50 mm maximum five-day rainfall:
# +14.21 percentage points
#
# Maximum VIF: 3.8736
#
# No evidence of severe multicollinearity
# under the conventional VIF threshold of 5.
#
# Rainfall deficit coefficients are sensitive
# to the inclusion of maximum five-day rainfall.
#
# Rainfall distribution indicators remain negatively
# associated with soybean yield performance.
#
# Results provide preliminary evidence supporting H3.
#
# H2 remains sensitive to model specification.
#
# These are observational associations,
# not causal estimates.
#
# Further nonlinear regression, panel fixed effects,
# residual diagnostics and sensitivity analysis
# are required.
# ============================================================


