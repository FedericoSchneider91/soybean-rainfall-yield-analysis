# P20 - Rainfall deficit and distribution interactions
# First-season soybean - Buenos Aires Province
# Campaigns: 2010/11 to 2019/20

from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm

from statsmodels.stats.outliers_influence import (
    variance_inflation_factor
)


# STEP 1 - Load the validated analytical dataset

results_folder = (
    Path(__file__).resolve().parent.parent / "Results"
)

dataset_path = (
    results_folder / "P18_Validated_Regression_Dataset.csv"
)

df = pd.read_csv(
    dataset_path,
    dtype={"municipio_id": str}
)

print("\nP20 - Dataset loaded successfully")

print("Observations:", len(df))
print("Variables:", len(df.columns))
print("Municipalities:", df["municipio_id"].nunique())
print("Campaigns:", df["campania"].nunique())


# STEP 2 - Define explanatory and outcome variables

predictors = [
    "C_deficit_mm",
    "C_positive_anomaly_mm",
    "C_longest_dry_spell",
    "C_rainfall_concentration"
]

outcomes = [
    "yield_anomaly_pct",
    "olympic_yield_anomaly_pct"
]

required_columns = predictors + outcomes


# STEP 3 - Prepare the common regression sample

df_common = (
    df.replace([np.inf, -np.inf], np.nan)
    .dropna(subset=required_columns)
    .copy()
)

print("\nCOMMON REGRESSION SAMPLE")

print("Original observations:", len(df))
print("Common sample:", len(df_common))
print("Excluded observations:", len(df) - len(df_common))


# STEP 4 - Mean-center explanatory variables

centering_results = []

for variable in predictors:

    mean_value = df_common[variable].mean()

    centered_variable = f"{variable}_centered"

    df_common[centered_variable] = (
        df_common[variable] - mean_value
    )

    centering_results.append({
        "variable": variable,
        "original_mean": mean_value,
        "centered_mean": df_common[centered_variable].mean()
    })

centering_table = pd.DataFrame(centering_results)

print("\nMEAN CENTERING")

print(
    centering_table.round(6).to_string(index=False)
)


# STEP 5 - Create interaction terms

df_common["deficit_x_dry_spell"] = (
    df_common["C_deficit_mm_centered"]
    * df_common["C_longest_dry_spell_centered"]
)

df_common["deficit_x_concentration"] = (
    df_common["C_deficit_mm_centered"]
    * df_common["C_rainfall_concentration_centered"]
)

interaction_variables = [
    "deficit_x_dry_spell",
    "deficit_x_concentration"
]

print("\nINTERACTION VARIABLE DISTRIBUTIONS")

print(
    df_common[interaction_variables]
    .describe()
    .round(4)
    .to_string()
)


# STEP 6 - Define regression models

quantity_variables = [
    "C_deficit_mm_centered",
    "C_positive_anomaly_mm_centered"
]

distribution_variables = [
    "C_longest_dry_spell_centered",
    "C_rainfall_concentration_centered"
]

models = {

    "P20A": (
        quantity_variables
    ),

    "P20B": (
        quantity_variables
        + distribution_variables
    ),

    "P20C": (
        quantity_variables
        + distribution_variables
        + ["deficit_x_dry_spell"]
    ),

    "P20D": (
        quantity_variables
        + distribution_variables
        + ["deficit_x_concentration"]
    ),

    "P20E": (
        quantity_variables
        + distribution_variables
        + interaction_variables
    )
}

print("\nREGRESSION MODEL DEFINITIONS")

for model_name, variables in models.items():

    print(f"\n{model_name}: {len(variables)} predictors")

    for variable in variables:

        print(" -", variable)


print("\nP20 - Interaction preparation completed!")

# STEP 7 - Estimate regression models

print("\nFINAL SAMPLE VALIDATION")
print("Observations:", len(df_common))

centered_columns = [
    f"{variable}_centered"
    for variable in predictors
]

print(
    "Maximum absolute centered mean:",
    df_common[centered_columns].mean().abs().max()
)

model_results = []
coefficient_results = []
fitted_models = {}

for outcome in outcomes:

    for model_name, variables in models.items():

        X = sm.add_constant(df_common[variables])
        y = df_common[outcome]

        model = sm.OLS(y, X).fit(
            cov_type="cluster",
            cov_kwds={
                "groups": df_common["municipio_id"]
            },
            use_t=True
        )

        fitted_models[(outcome, model_name)] = model

        predictions = model.predict(X)

        rmse = np.sqrt(
            np.mean((y - predictions) ** 2)
        )

        model_results.append({
            "outcome": outcome,
            "model": model_name,
            "observations": int(model.nobs),
            "predictors": len(variables),
            "R2": model.rsquared,
            "adjusted_R2": model.rsquared_adj,
            "RMSE": rmse,
            "AIC": model.aic,
            "BIC": model.bic
        })

        confidence_intervals = model.conf_int()

        for variable in model.params.index:

            coefficient_results.append({
                "outcome": outcome,
                "model": model_name,
                "variable": variable,
                "coefficient": model.params[variable],
                "std_error": model.bse[variable],
                "p_value": model.pvalues[variable],
                "CI_lower": confidence_intervals.loc[
                    variable, 0
                ],
                "CI_upper": confidence_intervals.loc[
                    variable, 1
                ]
            })


model_comparison = pd.DataFrame(model_results)

coefficient_table = pd.DataFrame(coefficient_results)

model_comparison = model_comparison.sort_values(
    ["outcome", "adjusted_R2"],
    ascending=[True, False]
)

print("\nMODEL COMPARISON")

print(
    model_comparison.round(4).to_string(index=False)
)

print("\nTotal models estimated:", len(fitted_models))


# STEP 8 - Evaluate interaction coefficients

interaction_results = coefficient_table.loc[
    coefficient_table["variable"].isin(
        interaction_variables
    )
].copy()

print("\nINTERACTION COEFFICIENTS")

print(
    interaction_results.round(6).to_string(index=False)
)


# STEP 9 - Joint significance of interaction terms

joint_test_results = []

for outcome in outcomes:

    model = fitted_models[(outcome, "P20E")]

    joint_test = model.wald_test(
        "deficit_x_dry_spell = 0, "
        "deficit_x_concentration = 0",
        scalar=True,
        use_f=True
    )

    joint_test_results.append({
        "outcome": outcome,
        "model": "P20E",
        "F_statistic": float(joint_test.statistic),
        "p_value": float(joint_test.pvalue)
    })

joint_test_table = pd.DataFrame(joint_test_results)

print("\nJOINT INTERACTION SIGNIFICANCE")

print(
    joint_test_table.round(6).to_string(index=False)
)

print("\nP20 - Regression estimation completed!")

# STEP 10 - Multicollinearity diagnostics

vif_results = []

for model_name, variables in models.items():

    X = sm.add_constant(df_common[variables])

    for i, variable in enumerate(X.columns):

        if variable == "const":
            continue

        vif_results.append({
            "model": model_name,
            "variable": variable,
            "VIF": variance_inflation_factor(
                X.values, i
            )
        })

vif_table = pd.DataFrame(vif_results)

print("\nMAXIMUM VIF BY MODEL")

print(
    vif_table.groupby("model")["VIF"]
    .max()
    .round(4)
    .to_string()
)

print("\nP20E - VIF DIAGNOSTICS")

print(
    vif_table.loc[vif_table["model"] == "P20E"]
    .round(4)
    .to_string(index=False)
)


# STEP 11 - Export regression results

export_tables = {
    "P20_Model_Comparison.csv": model_comparison,
    "P20_Regression_Coefficients.csv": coefficient_table,
    "P20_Interaction_Coefficients.csv": interaction_results,
    "P20_Joint_Interaction_Tests.csv": joint_test_table,
    "P20_VIF_Diagnostics.csv": vif_table,
    "P20_Mean_Centering.csv": centering_table
}

for filename, table in export_tables.items():

    table.to_csv(
        results_folder / filename,
        index=False
    )

print("\nResults exported successfully!")

print("Files exported:", len(export_tables))
print("Results folder:", results_folder)

print("\nP20 completed successfully!")


