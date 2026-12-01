# P18 - Non-overlapping rainfall regression
# First-season soybean - Buenos Aires Province
# Campaigns: 2010/11 to 2019/20

import sqlite3
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm

from statsmodels.stats.outliers_influence import (
    variance_inflation_factor
)

# STEP 1 - Load the validated analytical dataset

results_folder = Path(__file__).resolve().parent.parent / "Results"

dataset_path = (
    results_folder / "P18_Validated_Regression_Dataset.csv"
)

df = pd.read_csv(
    dataset_path,
    dtype={"municipio_id": str}
)

print("\nP18 - Dataset loaded successfully")
print("Observations:", len(df))
print("Variables:", len(df.columns))
print("Municipalities:", df["municipio_id"].nunique())
print("Campaigns:", df["campania"].nunique())

# STEP 2 - Validate rainfall distribution indicators

print("\nRAINFALL DISTRIBUTION VALIDATION")

periods = ["C", "N", "D", "E"]

validation_results = []

for period in periods:

    rainfall = df[f"actual_{period}_rainfall_mm"]
    duration = df[f"{period}_duration_days"]
    dry_spell = df[f"{period}_longest_dry_spell"]
    rx5day = df[f"{period}_rx5day_mm"]
    concentration = df[f"{period}_rainfall_concentration"]

    invalid_dry_spell = (
        dry_spell.isna()
        | (dry_spell < 0)
        | (dry_spell > duration)
    )

    invalid_rx5day = (
        rx5day.isna()
        | (rx5day < 0)
        | (rx5day > rainfall + 0.000001)
    )

    invalid_concentration = (
        (rainfall > 0)
        & (
            concentration.isna()
            | (concentration < 1 / duration - 0.000001)
            | (concentration > 1.000001)
        )
    )

    validation_results.append({
        "Period": period,
        "Invalid dry spells": invalid_dry_spell.sum(),
        "Invalid Rx5day": invalid_rx5day.sum(),
        "Invalid concentration": invalid_concentration.sum(),
        "Zero rainfall": (rainfall == 0).sum(),
        "Missing concentration": concentration.isna().sum()
    })

validation_table = pd.DataFrame(validation_results)

print(validation_table.to_string(index=False))


# STEP 3 - Inspect zero-rainfall observations

print("\nZERO-RAINFALL OBSERVATIONS")

for period in periods:

    zero_rainfall = df.loc[
        df[f"actual_{period}_rainfall_mm"] == 0,
        [
            "municipio_id",
            "municipio_nombre",
            "campania",
            "ora_calendar_code",
            f"actual_{period}_rainfall_mm",
            f"expected_{period}_rainfall_mm",
            f"{period}_anomaly_pct",
            f"{period}_longest_dry_spell",
            f"{period}_duration_days",
            f"{period}_rainfall_concentration",
            "yield_anomaly_pct",
            "olympic_yield_anomaly_pct"
        ]
    ]

    if not zero_rainfall.empty:

        print(f"\nPeriod {period}")
        print(zero_rainfall.to_string(index=False))


print("\nP18 - Initial validation completed successfully!")


# STEP 4 - Define regression models

def quantity_variables(period):

    return [
        f"{period}_deficit_mm",
        f"{period}_positive_anomaly_mm"
    ]


def distribution_variables(period):

    return [
        f"{period}_longest_dry_spell",
        f"{period}_rainfall_concentration"
    ]


models = {

    "P18A": (
        quantity_variables("N")
        + distribution_variables("N")
    ),

    "P18B": (
        quantity_variables("D")
        + distribution_variables("D")
    ),

    "P18C": (
        quantity_variables("E")
        + distribution_variables("E")
    ),

    "P18D": (
        quantity_variables("N")
        + quantity_variables("D")
        + quantity_variables("E")
    ),

    "P18E": (
        quantity_variables("N")
        + quantity_variables("D")
        + quantity_variables("E")
        + distribution_variables("N")
        + distribution_variables("D")
        + distribution_variables("E")
    ),

    "P18F": (
        quantity_variables("C")
        + distribution_variables("C")
    )
}

outcomes = [
    "yield_anomaly_pct",
    "olympic_yield_anomaly_pct"
]

print("\nREGRESSION MODEL DEFINITIONS")

for model_name, predictors in models.items():

    print(f"\n{model_name}: {len(predictors)} predictors")

    for predictor in predictors:

        print(" -", predictor)

# STEP 5 - Prepare a common regression sample

all_predictors = sorted({
    predictor
    for predictors in models.values()
    for predictor in predictors
})

required_columns = outcomes + all_predictors

df_common = (
    df.replace([np.inf, -np.inf], np.nan)
    .dropna(subset=required_columns)
    .copy()
)

excluded_records = df.loc[
    ~df.index.isin(df_common.index),
    [
        "municipio_id",
        "municipio_nombre",
        "campania",
        "ora_calendar_code"
    ]
]

print("\nCOMMON REGRESSION SAMPLE")

print("Original observations:", len(df))
print("Common sample observations:", len(df_common))
print("Excluded observations:", len(excluded_records))

print(
    "Sample retained (%):",
    round(100 * len(df_common) / len(df), 2)
)

print("\nEXCLUDED OBSERVATIONS")

print(excluded_records.to_string(index=False))

print("\nP18 - Common sample preparation completed!")


# STEP 6 - Estimate multiple regression models

print("\nMULTIPLE REGRESSION ESTIMATION")

model_results = []
coefficient_results = []
fitted_models = {}

for outcome in outcomes:

    for model_name, predictors in models.items():

        # Define dependent and independent variables

        y = df_common[outcome].astype(float)

        X = df_common[predictors].astype(float)

        X = sm.add_constant(X, has_constant="add")

        # Estimate the OLS regression

        model = sm.OLS(y, X).fit(cov_type="HC3")

        fitted_models[(outcome, model_name)] = model

        # Calculate model performance

        rmse = np.sqrt(
            np.mean(model.resid ** 2)
        )

        model_results.append({
            "outcome": outcome,
            "model": model_name,
            "observations": int(model.nobs),
            "predictors": len(predictors),
            "R2": model.rsquared,
            "adjusted_R2": model.rsquared_adj,
            "RMSE": rmse,
            "AIC": model.aic,
            "BIC": model.bic
        })

        # Extract regression coefficients

        confidence_intervals = model.conf_int()

        for variable in model.params.index:

            coefficient_results.append({
                "outcome": outcome,
                "model": model_name,
                "variable": variable,
                "coefficient": model.params[variable],
                "standard_error": model.bse[variable],
                "p_value": model.pvalues[variable],
                "CI_lower": confidence_intervals.loc[variable, 0],
                "CI_upper": confidence_intervals.loc[variable, 1]
            })

        print(
            f"{outcome} | {model_name} | "
            f"R2: {model.rsquared:.4f} | "
            f"Adjusted R2: {model.rsquared_adj:.4f}"
        )


# Consolidate regression results

model_comparison = pd.DataFrame(model_results)

coefficients = pd.DataFrame(coefficient_results)

model_comparison = model_comparison.sort_values(
    ["outcome", "adjusted_R2"],
    ascending=[True, False]
)

print("\nMODEL COMPARISON")

print(
    model_comparison.round(4).to_string(index=False)
)

print("\nTotal models estimated:", len(fitted_models))

print("\nP18 - Regression estimation completed!")

# STEP 7 - Multicollinearity diagnostics

print("\nMULTICOLLINEARITY DIAGNOSTICS")

vif_results = []

for model_name, predictors in models.items():

    X = df_common[predictors].astype(float)

    X = sm.add_constant(X, has_constant="add")

    for i, variable in enumerate(X.columns):

        if variable == "const":
            continue

        vif_value = variance_inflation_factor(
            X.values,
            i
        )

        vif_results.append({
            "model": model_name,
            "variable": variable,
            "VIF": vif_value
        })

vif_table = pd.DataFrame(vif_results)

vif_table = vif_table.sort_values(
    ["model", "VIF"],
    ascending=[True, False]
)

print(vif_table.round(4).to_string(index=False))

print("\nMAXIMUM VIF BY MODEL")

print(
    vif_table.groupby("model")["VIF"]
    .max()
    .round(4)
    .to_string()
)

# STEP 8 - Scale regression coefficients

scaled_coefficients = coefficients.loc[
    coefficients["variable"] != "const"
].copy()


def predictor_increment(variable):

    if variable.endswith("_mm"):
        return 50.0

    if variable.endswith("_longest_dry_spell"):
        return 5.0

    if variable.endswith("_rainfall_concentration"):
        return 0.05

    return 1.0


scaled_coefficients["increment"] = (
    scaled_coefficients["variable"]
    .apply(predictor_increment)
)

scaled_coefficients["scaled_effect"] = (
    scaled_coefficients["coefficient"]
    * scaled_coefficients["increment"]
)

scaled_coefficients["scaled_CI_lower"] = (
    scaled_coefficients["CI_lower"]
    * scaled_coefficients["increment"]
)

scaled_coefficients["scaled_CI_upper"] = (
    scaled_coefficients["CI_upper"]
    * scaled_coefficients["increment"]
)

print("\nP18E - SCALED COEFFICIENTS")

display_columns = [
    "outcome",
    "variable",
    "increment",
    "scaled_effect",
    "scaled_CI_lower",
    "scaled_CI_upper",
    "p_value"
]

print(
    scaled_coefficients.loc[
        scaled_coefficients["model"] == "P18E",
        display_columns
    ].round(4).to_string(index=False)
)

# STEP 9 - Export regression results

results_folder.mkdir(
    parents=True,
    exist_ok=True
)

model_comparison.to_csv(
    results_folder / "P18_Model_Comparison.csv",
    index=False
)

coefficients.to_csv(
    results_folder / "P18_Regression_Coefficients.csv",
    index=False
)

vif_table.to_csv(
    results_folder / "P18_VIF_Diagnostics.csv",
    index=False
)

scaled_coefficients.to_csv(
    results_folder / "P18_Scaled_Coefficients.csv",
    index=False
)

print("\nResults exported successfully!")
print("Results folder:", results_folder)

print("\nP18 completed successfully!")
