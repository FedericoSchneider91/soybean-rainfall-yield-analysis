# P21 - Nonlinear rainfall-yield relationships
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

print("\nP21 - Dataset loaded successfully")

print("Observations:", len(df))
print("Municipalities:", df["municipio_id"].nunique())
print("Campaigns:", df["campania"].nunique())


# STEP 2 - Select analytical variables

quantity_variables = [
    "C_deficit_mm",
    "C_positive_anomaly_mm"
]

distribution_variables = [
    "C_longest_dry_spell",
    "C_rainfall_concentration"
]

outcomes = [
    "yield_anomaly_pct",
    "olympic_yield_anomaly_pct"
]

predictors = (
    quantity_variables + distribution_variables
)

required_columns = predictors + outcomes

df_common = (
    df.replace([np.inf, -np.inf], np.nan)
    .dropna(subset=required_columns)
    .copy()
)

print("\nCOMMON ANALYTICAL SAMPLE")

print("Original observations:", len(df))
print("Valid observations:", len(df_common))
print("Excluded observations:", len(df) - len(df_common))


# STEP 3 - Center predictors and create quadratic terms

centering_results = []

for variable in predictors:

    mean_value = df_common[variable].mean()

    centered_variable = f"{variable}_centered"

    squared_variable = f"{variable}_squared"

    df_common[centered_variable] = (
        df_common[variable] - mean_value
    )

    df_common[squared_variable] = (
        df_common[centered_variable] ** 2
    )

    centering_results.append({
        "variable": variable,
        "mean": mean_value
    })

centering_table = pd.DataFrame(centering_results)

print("\nCENTERING VALUES")

print(
    centering_table.round(6)
    .to_string(index=False)
)


# STEP 4 - Define nonlinear regression models

linear_quantity = [
    f"{variable}_centered"
    for variable in quantity_variables
]

linear_distribution = [
    f"{variable}_centered"
    for variable in distribution_variables
]

quadratic_quantity = [
    f"{variable}_squared"
    for variable in quantity_variables
]

quadratic_distribution = [
    f"{variable}_squared"
    for variable in distribution_variables
]

models = {

    "P21A": (
        linear_quantity
    ),

    "P21B": (
        linear_quantity
        + linear_distribution
    ),

    "P21C": (
        linear_quantity
        + quadratic_quantity
    ),

    "P21D": (
        linear_quantity
        + quadratic_quantity
        + linear_distribution
    ),

    "P21E": (
        linear_quantity
        + quadratic_quantity
        + linear_distribution
        + quadratic_distribution
    )
}

print("\nREGRESSION MODEL DEFINITIONS")

for model_name, variables in models.items():

    print(f"\n{model_name}: {len(variables)} predictors")

    for variable in variables:

        print(" -", variable)

print("\nP21 - Nonlinear model preparation completed!")
# STEP 5 - Estimate and compare regression models

model_results = []
coefficient_results = []
fitted_models = {}

for outcome in outcomes:

    y = df_common[outcome]

    for model_name, variables in models.items():

        X = sm.add_constant(df_common[variables])

        model = sm.OLS(y, X).fit(cov_type="HC3")

        fitted_models[(outcome, model_name)] = model

        rmse = np.sqrt(np.mean(model.resid ** 2))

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
                "CI_lower": confidence_intervals.loc[variable, 0],
                "CI_upper": confidence_intervals.loc[variable, 1]
            })

model_comparison = pd.DataFrame(model_results)

coefficient_table = pd.DataFrame(coefficient_results)

model_comparison = model_comparison.sort_values(
    ["outcome", "adjusted_R2"],
    ascending=[True, False]
)

print("\nMODEL COMPARISON")

print(
    model_comparison.round(4)
    .to_string(index=False)
)

print("\nTotal models estimated:", len(fitted_models))


# STEP 6 - Evaluate quadratic coefficients

quadratic_results = coefficient_table.loc[
    coefficient_table["variable"].str.endswith("_squared")
].copy()

print("\nQUADRATIC COEFFICIENTS")

print(
    quadratic_results.round(8)
    .to_string(index=False)
)


# STEP 7 - Joint significance of nonlinear terms

joint_test_results = []

comparisons = [
    ("P21C", quadratic_quantity),
    ("P21D", quadratic_quantity),
    ("P21E", quadratic_distribution),
    ("P21E", quadratic_quantity + quadratic_distribution)
]

for outcome in outcomes:

    for model_name, variables in comparisons:

        model = fitted_models[(outcome, model_name)]

        restrictions = ", ".join(
            f"{variable} = 0"
            for variable in variables
        )

        test = model.f_test(restrictions)

        joint_test_results.append({
            "outcome": outcome,
            "model": model_name,
            "terms_tested": len(variables),
            "term_group": ", ".join(variables),
            "F_statistic": float(test.fvalue),
            "p_value": float(test.pvalue)
        })

joint_test_table = pd.DataFrame(joint_test_results)

print("\nJOINT SIGNIFICANCE OF NONLINEAR TERMS")

print(
    joint_test_table[
        [
            "outcome",
            "model",
            "terms_tested",
            "F_statistic",
            "p_value"
        ]
    ].round(6).to_string(index=False)
)

print("\nP21 - Regression estimation completed!")


# STEP 8 - Export nonlinear regression results

results_folder.mkdir(parents=True, exist_ok=True)

output_tables = {
    "P21_Model_Comparison.csv": model_comparison,
    "P21_Regression_Coefficients.csv": coefficient_table,
    "P21_Quadratic_Coefficients.csv": quadratic_results,
    "P21_Joint_Significance_Tests.csv": joint_test_table
}

for filename, table in output_tables.items():

    table.to_csv(
        results_folder / filename,
        index=False
    )

print("\nResults exported successfully!")
print("Files exported:", len(output_tables))
print("Results folder:", results_folder)

print("\nP21 completed successfully!")

