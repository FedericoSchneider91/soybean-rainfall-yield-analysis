# P22 - Regional heterogeneity analysis
# First-season soybean - Buenos Aires Province
# Campaigns: 2010/11 to 2019/20

from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm
import statsmodels.formula.api as smf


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

print("\nP22 - Dataset loaded successfully")

print("Observations:", len(df))
print("Municipalities:", df["municipio_id"].nunique())
print("Campaigns:", df["campania"].nunique())
print("ORA zones:", df["ora_calendar_code"].nunique())


# STEP 2 - Regional descriptive statistics

# Assign descriptive regional names

region_mapping = {
    "PERG": "Buenos Aires Norte",
    "TLAU": "Buenos Aires Oeste",
    "25MY": "Cuenca del Salado y Depresión de Laprida",
    "BALC": "Mar y Sierras",
    "BBLA": "Buenos Aires Sudoeste"
}

df["region_name"] = df["ora_calendar_code"].map(
    region_mapping
)

assert df["region_name"].notna().all(), (
    "Unmapped regional codes detected"
)

print("\nREGIONAL MAPPING VALIDATION")
print(df["region_name"].value_counts())

regional_summary = df.groupby(
    "region_name"
).agg(

    observations=("municipio_id", "size"),

    municipalities=("municipio_id", "nunique"),

    campaigns=("campania", "nunique"),

    mean_actual_yield=("actual_yield_kg_ha", "mean"),

    mean_yield_anomaly=("yield_anomaly_pct", "mean"),

    median_yield_anomaly=("yield_anomaly_pct", "median"),

    std_yield_anomaly=("yield_anomaly_pct", "std"),

    mean_olympic_anomaly=("olympic_yield_anomaly_pct", "mean"),

    negative_yield_share_pct=(
        "yield_anomaly_pct",
        lambda x: 100 * (x.dropna() < 0).mean()
    ),

    mean_actual_rainfall=("actual_C_rainfall_mm", "mean"),

    mean_expected_rainfall=("expected_C_rainfall_mm", "mean"),

    mean_rainfall_anomaly=("C_anomaly_pct", "mean"),

    mean_rainfall_deficit=("C_deficit_mm", "mean"),

    mean_positive_anomaly=("C_positive_anomaly_mm", "mean"),

    mean_dry_spell=("C_longest_dry_spell", "mean"),

    mean_concentration=("C_rainfall_concentration", "mean"),

    mean_D_anomaly=("D_anomaly_pct", "mean"),

    mean_D_deficit=("D_deficit_mm", "mean"),

    mean_D_dry_spell=("D_longest_dry_spell", "mean"),

    mean_D_concentration=("D_rainfall_concentration", "mean"),

    mean_E_anomaly=("E_anomaly_pct", "mean"),

    mean_harvested_area_ratio=("harvested_area_ratio_pct", "mean"),

    mean_production_per_planted_ha=(
        "production_per_planted_ha", "mean"
    )

).reset_index()


# STEP 3 - Display regional results

print("\nREGIONAL SAMPLE COVERAGE")

print(
    regional_summary[
        [
            "region_name",
            "observations",
            "municipalities",
            "campaigns"
        ]
    ].to_string(index=False)
)


print("\nREGIONAL DESCRIPTIVE STATISTICS")

print(
    regional_summary.set_index(
        "region_name"
    ).T.round(4).to_string()
)


# STEP 4 - Export descriptive results

regional_summary.to_csv(
    results_folder / "P22_Regional_Descriptive_Statistics.csv",
    index=False
)

print("\nP22 - Regional descriptive analysis completed!")


# Assign descriptive regional names

region_mapping = {
    "PERG": "Buenos Aires Norte",
    "TLAU": "Buenos Aires Oeste",
    "25MY": "Cuenca del Salado y Depresión de Laprida",
    "BALC": "Mar y Sierras",
    "BBLA": "Buenos Aires Sudoeste"
}

df["region_name"] = df["ora_calendar_code"].map(
    region_mapping
)

assert df["region_name"].notna().all(), (
    "Unmapped regional codes detected"
)


# STEP 4 - Regional regression estimation

import statsmodels.api as sm

# Define dependent variables

regional_outcomes = [
    "yield_anomaly_pct",
    "olympic_yield_anomaly_pct"
]

# Define regional regression models

regional_models = {
    "P22A": [
        "C_deficit_mm",
        "C_positive_anomaly_mm"
    ],
    "P22B": [
        "C_deficit_mm",
        "C_positive_anomaly_mm",
        "C_longest_dry_spell",
        "C_rainfall_concentration"
    ],
    "P22C": [
        "D_deficit_mm",
        "D_positive_anomaly_mm"
    ],
    "P22D": [
        "D_deficit_mm",
        "D_positive_anomaly_mm",
        "D_longest_dry_spell",
        "D_rainfall_concentration"
    ]
}

# Prepare containers for regression results

regional_model_results = []
regional_coefficient_results = []

# Define a common sample for model comparison

required_columns = sorted(
    set(
        regional_outcomes
        + [
            variable
            for predictors in regional_models.values()
            for variable in predictors
        ]
    )
)

regional_sample = df.dropna(
    subset=required_columns
).copy()

print("\nREGIONAL REGRESSION SAMPLE")
print("Original observations:", len(df))
print("Regression observations:", len(regional_sample))

# Estimate regional regression models

for region, region_data in regional_sample.groupby(
    "region_name"
):

    for outcome in regional_outcomes:

        for model_name, predictors in regional_models.items():

            X = sm.add_constant(
                region_data[predictors],
                has_constant="add"
            )

            y = region_data[outcome]

            model = sm.OLS(y, X).fit(
                cov_type="HC3"
            )

            # Store model performance

            regional_model_results.append({
                "region_name": region,
                "outcome": outcome,
                "model": model_name,
                "observations": int(model.nobs),
                "predictors": len(predictors),
                "R2": model.rsquared,
                "adjusted_R2": model.rsquared_adj,
                "RMSE": (model.resid ** 2).mean() ** 0.5,
                "AIC": model.aic,
                "BIC": model.bic
            })

            # Store regression coefficients

            confidence_intervals = model.conf_int()

            for variable in predictors:

                regional_coefficient_results.append({
                    "region_name": region,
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

# Convert results into DataFrames

regional_model_comparison = pd.DataFrame(
    regional_model_results
)

regional_coefficient_table = pd.DataFrame(
    regional_coefficient_results
)

# Display model comparison

print("\nREGIONAL MODEL COMPARISON")

print(
    regional_model_comparison.round(4).to_string(
        index=False
    )
)

print(
    "\nTotal models estimated:",
    len(regional_model_comparison)
)

print("\nP22 - Regional regression estimation completed!")

# STEP 5 - Regional rainfall sensitivity

# Define practical increments

sensitivity_scales = {
    "C_deficit_mm": 50,
    "C_positive_anomaly_mm": 50,
    "C_longest_dry_spell": 5,
    "C_rainfall_concentration": 0.01,
    "D_deficit_mm": 50,
    "D_positive_anomaly_mm": 50,
    "D_longest_dry_spell": 5,
    "D_rainfall_concentration": 0.01
}

# Select models including rainfall distribution

regional_sensitivity = regional_coefficient_table[
    regional_coefficient_table["model"].isin(
        ["P22B", "P22D"]
    )
].copy()

# Assign practical increments

regional_sensitivity["increment"] = (
    regional_sensitivity["variable"].map(
        sensitivity_scales
    )
)

# Calculate scaled coefficients

regional_sensitivity["effect_pp"] = (
    regional_sensitivity["coefficient"]
    * regional_sensitivity["increment"]
)

# Scale confidence intervals

regional_sensitivity["effect_CI_lower"] = (
    regional_sensitivity["CI_lower"]
    * regional_sensitivity["increment"]
)

regional_sensitivity["effect_CI_upper"] = (
    regional_sensitivity["CI_upper"]
    * regional_sensitivity["increment"]
)

# Display compact regional comparison tables

for outcome in regional_outcomes:

    for model_name in ["P22B", "P22D"]:

        selected = regional_sensitivity[
            (regional_sensitivity["outcome"] == outcome)
            & (regional_sensitivity["model"] == model_name)
        ]

        print("\nREGIONAL RAINFALL SENSITIVITY")
        print("Outcome:", outcome)
        print("Model:", model_name)

        comparison = selected.pivot(
            index="region_name",
            columns="variable",
            values="effect_pp"
        )

        print(comparison.round(3).to_string())

        print("\nP-VALUES")

        significance = selected.pivot(
            index="region_name",
            columns="variable",
            values="p_value"
        )

        print(significance.round(4).to_string())

print("\nP22 - Regional sensitivity completed!")


# ============================================================
# P22.8 - Pooled regional interaction models
# ============================================================

import statsmodels.formula.api as smf

print("\nPOOLED REGIONAL INTERACTION MODELS")

# Define reference region

reference_region = "Buenos Aires Norte"

region_term = (
    'C(region_name, Treatment(reference="Buenos Aires Norte"))'
)

# Define rainfall predictors

pooled_predictors = {
    "Full cycle": [
        "C_deficit_mm",
        "C_positive_anomaly_mm",
        "C_longest_dry_spell",
        "C_rainfall_concentration"
    ],
    "Critical Period D": [
        "D_deficit_mm",
        "D_positive_anomaly_mm",
        "D_longest_dry_spell",
        "D_rainfall_concentration"
    ]
}

pooled_outcomes = [
    "yield_anomaly_pct",
    "olympic_yield_anomaly_pct"
]

pooled_model_results = []
regional_interaction_tests = []
pooled_coefficient_results = []

# Estimate pooled models

for outcome in pooled_outcomes:

    for period, predictors in pooled_predictors.items():

        required_columns = [
            outcome,
            "region_name",
            "municipio_id"
        ] + predictors

        model_data = df[required_columns].dropna().copy()

        predictor_formula = " + ".join(predictors)

        # Common rainfall coefficients across regions

        restricted_formula = (
            f"{outcome} ~ {region_term} + "
            f"{predictor_formula}"
        )

        # Region-specific rainfall coefficients

        unrestricted_formula = (
            f"{outcome} ~ {region_term} * "
            f"({predictor_formula})"
        )

        if period == "Full cycle":
            restricted_name = "P22E"
            unrestricted_name = "P22F"
        else:
            restricted_name = "P22G"
            unrestricted_name = "P22H"

        # Cluster standard errors by municipality

        restricted_model = smf.ols(
            restricted_formula,
            data=model_data
        ).fit(
            cov_type="cluster",
            cov_kwds={
                "groups": model_data["municipio_id"]
            },
            use_t=True
        )

        unrestricted_model = smf.ols(
            unrestricted_formula,
            data=model_data
        ).fit(
            cov_type="cluster",
            cov_kwds={
                "groups": model_data["municipio_id"]
            },
            use_t=True
        )

        # Store model comparison results

        for model_name, model in [
            (restricted_name, restricted_model),
            (unrestricted_name, unrestricted_model)
        ]:

            pooled_model_results.append({
                "outcome": outcome,
                "period": period,
                "model": model_name,
                "observations": int(model.nobs),
                "municipalities":
                    model_data["municipio_id"].nunique(),
                "predictors": int(model.df_model),
                "R2": model.rsquared,
                "adjusted_R2": model.rsquared_adj,
                "RMSE": (model.resid ** 2).mean() ** 0.5,
                "AIC": model.aic,
                "BIC": model.bic
            })

        # Identify regional interaction coefficients

        interaction_terms = [
            term
            for term in unrestricted_model.params.index
            if ":" in term
        ]

        # Joint test of all regional interactions

        test_formula = ", ".join(
            f"{term} = 0"
            for term in interaction_terms
        )

        joint_test = unrestricted_model.f_test(
            test_formula
        )

        regional_interaction_tests.append({
            "outcome": outcome,
            "period": period,
            "model": unrestricted_name,
            "indicator": "All rainfall indicators",
            "terms_tested": len(interaction_terms),
            "F_statistic": float(joint_test.fvalue),
            "p_value": float(joint_test.pvalue)
        })

        # Joint tests for each rainfall indicator

        for predictor in predictors:

            predictor_terms = [
                term
                for term in interaction_terms
                if predictor in term.split(":")
            ]

            test_formula = ", ".join(
                f"{term} = 0"
                for term in predictor_terms
            )

            predictor_test = unrestricted_model.f_test(
                test_formula
            )

            regional_interaction_tests.append({
                "outcome": outcome,
                "period": period,
                "model": unrestricted_name,
                "indicator": predictor,
                "terms_tested": len(predictor_terms),
                "F_statistic": float(
                    predictor_test.fvalue
                ),
                "p_value": float(
                    predictor_test.pvalue
                )
            })

        # Store unrestricted model coefficients

        confidence_intervals = (
            unrestricted_model.conf_int()
        )

        for variable in unrestricted_model.params.index:

            pooled_coefficient_results.append({
                "outcome": outcome,
                "period": period,
                "model": unrestricted_name,
                "variable": variable,
                "coefficient":
                    unrestricted_model.params[variable],
                "std_error":
                    unrestricted_model.bse[variable],
                "p_value":
                    unrestricted_model.pvalues[variable],
                "CI_lower":
                    confidence_intervals.loc[variable, 0],
                "CI_upper":
                    confidence_intervals.loc[variable, 1]
            })

# Convert results into DataFrames

pooled_model_comparison = pd.DataFrame(
    pooled_model_results
)

regional_interaction_table = pd.DataFrame(
    regional_interaction_tests
)

pooled_coefficient_table = pd.DataFrame(
    pooled_coefficient_results
)

# Display results

print("\nPOOLED MODEL COMPARISON")

print(
    pooled_model_comparison.round(4).to_string(
        index=False
    )
)

print("\nREGIONAL HETEROGENEITY TESTS")

print(
    regional_interaction_table.round(6).to_string(
        index=False
    )
)

print(
    "\nTotal pooled models estimated:",
    len(pooled_model_comparison)
)

print(
    "Total regional heterogeneity tests:",
    len(regional_interaction_table)
)

print("\nP22 - Pooled regional interaction models completed!")


# ============================================================
# P22.10 - Export pooled regional interaction results
# ============================================================

from pathlib import Path

results_folder = Path(__file__).resolve().parent.parent / "Results"

results_folder.mkdir(parents=True, exist_ok=True)

regional_interaction_exports = {
    "P22_Pooled_Model_Comparison.csv":
        pooled_model_comparison,

    "P22_Regional_Heterogeneity_Tests.csv":
        regional_interaction_table,

    "P22_Pooled_Regression_Coefficients.csv":
        pooled_coefficient_table
}

for filename, table in regional_interaction_exports.items():

    table.to_csv(
        results_folder / filename,
        index=False,
        encoding="utf-8-sig"
    )

    print("Exported:", filename)

print("\nResults folder:", results_folder)

print(
    "Files exported:",
    len(regional_interaction_exports)
)

print("\nP22 completed successfully!")


# ============================================================
# P22.11 - Export independent regional regression results
# ============================================================

regional_exports = {
    "P22_Regional_Model_Comparison.csv":
        regional_model_comparison,

    "P22_Regional_Regression_Coefficients.csv":
        regional_coefficient_table,

    "P22_Regional_Rainfall_Sensitivity.csv":
        regional_sensitivity
}

for filename, table in regional_exports.items():

    table.to_csv(
        results_folder / filename,
        index=False,
        encoding="utf-8-sig"
    )

    print("Exported:", filename)
    print("Rows:", len(table))

print("\nP22 - Independent regional results exported successfully!")

