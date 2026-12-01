# ============================================================
# P24 - Robustness and Sensitivity Analysis
# First-season soybean - Buenos Aires Province
# Campaigns: 2010/11 to 2019/20
# ============================================================

from pathlib import Path

import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

# ============================================================
# P24.1.1 - Load and prepare the analytical samples
# ============================================================

python_folder = Path(__file__).resolve().parent.parent

dataset_files = list(
    python_folder.rglob(
        "P18_Validated_Regression_Dataset.csv"
    )
)

assert len(dataset_files) == 1, (
    "Expected exactly one validated regression dataset"
)

dataset_path = dataset_files[0]

df = pd.read_csv(
    dataset_path,
    dtype={"municipio_id": str}
)

outcomes = [
    "yield_anomaly_pct",
    "olympic_yield_anomaly_pct"
]

full_cycle_predictors = [
    "C_deficit_mm",
    "C_positive_anomaly_mm",
    "C_longest_dry_spell",
    "C_rainfall_concentration"
]

critical_period_predictors = [
    "D_deficit_mm",
    "D_positive_anomaly_mm",
    "D_longest_dry_spell",
    "D_rainfall_concentration"
]

required_columns = (
    [
        "municipio_id",
        "campania",
        "ora_calendar_code",
        "C_anomaly_pct"
    ]
    + outcomes
    + full_cycle_predictors
    + critical_period_predictors
)

regression_df = (
    df[required_columns]
    .replace([np.inf, -np.inf], np.nan)
    .dropna()
    .copy()
)

assert not regression_df.duplicated(
    ["municipio_id", "campania"]
).any(), "Duplicate municipality-campaign observations"

# Calculate municipality coverage

panel_coverage = (
    regression_df.groupby("municipio_id")["campania"]
    .nunique()
)

# Exclude singleton municipalities

unbalanced_municipalities = panel_coverage[
    panel_coverage >= 2
].index

unbalanced_df = regression_df[
    regression_df["municipio_id"].isin(
        unbalanced_municipalities
    )
].copy()

# Retain municipalities with all ten campaigns

balanced_municipalities = panel_coverage[
    panel_coverage == 10
].index

balanced_df = regression_df[
    regression_df["municipio_id"].isin(
        balanced_municipalities
    )
].copy()

# Store analytical samples

samples = {
    "Unbalanced panel": unbalanced_df,
    "Balanced panel": balanced_df
}

# ============================================================
# Sample comparison
# ============================================================

sample_results = []

for sample_name, sample_df in samples.items():

    sample_results.append({
        "sample": sample_name,
        "observations": len(sample_df),
        "municipalities":
            sample_df["municipio_id"].nunique(),
        "campaigns":
            sample_df["campania"].nunique(),
        "regions":
            sample_df["ora_calendar_code"].nunique(),
        "retained_pct":
            100 * len(sample_df) / len(unbalanced_df)
    })

sample_comparison = pd.DataFrame(sample_results)

print("P24 - Dataset loaded successfully")

print("\nOriginal observations:", len(df))

print("\nANALYTICAL SAMPLE COMPARISON")

print(
    sample_comparison
    .round(2)
    .to_string(index=False)
)

print("\nP24.1.1 - Sample preparation completed!")


# ============================================================
# P24.1.2 - Balanced vs unbalanced panel regressions
# ============================================================

period_predictors = {
    "Full cycle": full_cycle_predictors,
    "Critical Period D": critical_period_predictors
}

# Coefficient scaling for practical interpretation

increments = {
    "C_deficit_mm": 50,
    "C_positive_anomaly_mm": 50,
    "C_longest_dry_spell": 5,
    "C_rainfall_concentration": 0.05,
    "D_deficit_mm": 50,
    "D_positive_anomaly_mm": 50,
    "D_longest_dry_spell": 5,
    "D_rainfall_concentration": 0.05
}

# ============================================================
# Reusable two-way fixed-effects regression function
# ============================================================

def estimate_fe_models(sample_df, sample_name):

    model_results = []
    coefficient_results = []

    for outcome in outcomes:

        for period, predictors in period_predictors.items():

            formula = (
                outcome
                + " ~ "
                + " + ".join(predictors)
                + " + C(municipio_id)"
                + " + C(campania)"
            )

            model = smf.ols(
                formula=formula,
                data=sample_df
            ).fit(
                cov_type="cluster",
                cov_kwds={
                    "groups": sample_df["municipio_id"]
                },
                use_t=True
            )

            confidence_intervals = model.conf_int()

            model_results.append({
                "sample": sample_name,
                "outcome": outcome,
                "period": period,
                "observations": int(model.nobs),
                "municipalities":
                    sample_df["municipio_id"].nunique(),
                "R2": model.rsquared,
                "adjusted_R2": model.rsquared_adj,
                "RMSE": np.sqrt(
                    np.mean(model.resid ** 2)
                ),
                "AIC": model.aic,
                "BIC": model.bic
            })

            for variable in predictors:

                increment = increments[variable]

                coefficient_results.append({
                    "sample": sample_name,
                    "outcome": outcome,
                    "period": period,
                    "variable": variable,
                    "increment": increment,
                    "coefficient":
                        model.params[variable],
                    "scaled_coefficient":
                        model.params[variable] * increment,
                    "p_value":
                        model.pvalues[variable],
                    "scaled_CI_lower":
                        confidence_intervals.loc[
                            variable, 0
                        ] * increment,
                    "scaled_CI_upper":
                        confidence_intervals.loc[
                            variable, 1
                        ] * increment
                })

    return (
        pd.DataFrame(model_results),
        pd.DataFrame(coefficient_results)
    )


# ============================================================
# Estimate models for both samples
# ============================================================

panel_model_results = []
panel_coefficient_results = []

for sample_name, sample_df in samples.items():

    model_table, coefficient_table = estimate_fe_models(
        sample_df,
        sample_name
    )

    panel_model_results.append(model_table)
    panel_coefficient_results.append(coefficient_table)

panel_model_comparison = pd.concat(
    panel_model_results,
    ignore_index=True
)

panel_coefficients = pd.concat(
    panel_coefficient_results,
    ignore_index=True
)

# ============================================================
# Compare coefficients across samples
# ============================================================

panel_sensitivity = panel_coefficients.pivot(
    index=["outcome", "period", "variable"],
    columns="sample",
    values=["scaled_coefficient", "p_value"]
)

panel_sensitivity.columns = [
    " | ".join(column)
    for column in panel_sensitivity.columns
]

panel_sensitivity = panel_sensitivity.reset_index()

panel_sensitivity["coefficient_change_pp"] = (
    panel_sensitivity[
        "scaled_coefficient | Balanced panel"
    ]
    - panel_sensitivity[
        "scaled_coefficient | Unbalanced panel"
    ]
)

# ============================================================
# Display results
# ============================================================

print("\nPANEL MODEL COMPARISON")

print(
    panel_model_comparison
    .round(4)
    .to_string(index=False)
)

print("\nBALANCED VS UNBALANCED PANEL SENSITIVITY")

print(
    panel_sensitivity
    .round(4)
    .to_string(index=False)
)

print(
    "\nTotal models estimated:",
    len(panel_model_comparison)
)

print("\nP24.1.2 - Panel sensitivity completed!")


# ============================================================
# P24.2.1 - Outlier identification and sample preparation
# ============================================================

outlier_df = unbalanced_df.copy()

z_threshold = 3.0

rainfall_variables = (
    full_cycle_predictors
    + critical_period_predictors
)

outlier_variables = (
    outcomes
    + rainfall_variables
)

# ============================================================
# Calculate z-scores
# ============================================================

for variable in outlier_variables:

    mean_value = outlier_df[variable].mean()

    std_value = outlier_df[variable].std(ddof=0)

    z_column = variable + "_z_score"

    if std_value > 0:

        outlier_df[z_column] = (
            outlier_df[variable] - mean_value
        ) / std_value

    else:

        outlier_df[z_column] = 0.0


# ============================================================
# Identify outliers
# ============================================================

yield_z_columns = [
    variable + "_z_score"
    for variable in outcomes
]

rainfall_z_columns = [
    variable + "_z_score"
    for variable in rainfall_variables
]

outlier_df["yield_outlier"] = (
    outlier_df[yield_z_columns]
    .abs()
    .gt(z_threshold)
    .any(axis=1)
)

outlier_df["rainfall_outlier"] = (
    outlier_df[rainfall_z_columns]
    .abs()
    .gt(z_threshold)
    .any(axis=1)
)

outlier_df["combined_outlier"] = (
    outlier_df["yield_outlier"]
    | outlier_df["rainfall_outlier"]
)

# ============================================================
# Outlier summary by variable
# ============================================================

outlier_summary = []

for variable in outlier_variables:

    z_column = variable + "_z_score"

    outlier_count = (
        outlier_df[z_column]
        .abs()
        .gt(z_threshold)
        .sum()
    )

    outlier_summary.append({
        "variable": variable,
        "outliers": int(outlier_count),
        "outlier_share_pct":
            100 * outlier_count / len(outlier_df)
    })

outlier_summary = pd.DataFrame(outlier_summary)

# ============================================================
# Prepare alternative samples
# ============================================================

outlier_samples = {
    "Reference sample": outlier_df.copy(),

    "Yield outliers excluded": outlier_df[
        ~outlier_df["yield_outlier"]
    ].copy(),

    "Rainfall outliers excluded": outlier_df[
        ~outlier_df["rainfall_outlier"]
    ].copy(),

    "Combined exclusion": outlier_df[
        ~outlier_df["combined_outlier"]
    ].copy()
}

# Remove any new singleton municipalities

for sample_name, sample_df in outlier_samples.items():

    coverage = (
        sample_df.groupby("municipio_id")["campania"]
        .transform("nunique")
    )

    outlier_samples[sample_name] = sample_df[
        coverage >= 2
    ].copy()

# ============================================================
# Compare alternative samples
# ============================================================

outlier_sample_results = []

for sample_name, sample_df in outlier_samples.items():

    outlier_sample_results.append({
        "sample": sample_name,
        "observations": len(sample_df),
        "excluded_observations":
            len(outlier_df) - len(sample_df),
        "municipalities":
            sample_df["municipio_id"].nunique(),
        "campaigns":
            sample_df["campania"].nunique(),
        "regions":
            sample_df["ora_calendar_code"].nunique(),
        "retained_pct":
            100 * len(sample_df) / len(outlier_df)
    })

outlier_sample_comparison = pd.DataFrame(
    outlier_sample_results
)

# ============================================================
# Display results
# ============================================================

print("\nOUTLIER SUMMARY BY VARIABLE")

print(
    outlier_summary
    .round(4)
    .to_string(index=False)
)

print("\nOUTLIER SENSITIVITY SAMPLE COMPARISON")

print(
    outlier_sample_comparison
    .round(2)
    .to_string(index=False)
)

print("\nP24.2.1 - Outlier preparation completed!")


# ============================================================
# P24.2.2 - Outlier sensitivity regression
# ============================================================

outlier_model_results = []
outlier_coefficient_results = []

for sample_name, sample_df in outlier_samples.items():

    models, coefficients = estimate_fe_models(
        sample_df,
        sample_name
    )

    outlier_model_results.append(models)

    outlier_coefficient_results.append(coefficients)

# ============================================================
# Combine regression results
# ============================================================

outlier_model_comparison = pd.concat(
    outlier_model_results,
    ignore_index=True
)

outlier_coefficient_table = pd.concat(
    outlier_coefficient_results,
    ignore_index=True
)

# ============================================================
# Compare scaled coefficients across samples
# ============================================================

outlier_coefficient_comparison = (
    outlier_coefficient_table.pivot(
        index=[
            "outcome",
            "period",
            "variable"
        ],
        columns="sample",
        values="scaled_coefficient"
    )
    .reset_index()
)

sample_order = [
    "Reference sample",
    "Yield outliers excluded",
    "Rainfall outliers excluded",
    "Combined exclusion"
]

outlier_coefficient_comparison = (
    outlier_coefficient_comparison[
        ["outcome", "period", "variable"]
        + sample_order
    ]
)

# ============================================================
# Compare statistical significance
# ============================================================

outlier_p_value_comparison = (
    outlier_coefficient_table.pivot(
        index=[
            "outcome",
            "period",
            "variable"
        ],
        columns="sample",
        values="p_value"
    )
    .reset_index()
)

outlier_p_value_comparison = (
    outlier_p_value_comparison[
        ["outcome", "period", "variable"]
        + sample_order
    ]
)

# ============================================================
# Calculate maximum coefficient changes
# ============================================================

outlier_coefficient_changes = (
    outlier_coefficient_comparison[
        ["outcome", "period", "variable"]
    ].copy()
)

for sample_name in sample_order[1:]:

    outlier_coefficient_changes[sample_name] = (
        outlier_coefficient_comparison[sample_name]
        - outlier_coefficient_comparison["Reference sample"]
    )

outlier_coefficient_changes["max_absolute_change_pp"] = (
    outlier_coefficient_changes[sample_order[1:]]
    .abs()
    .max(axis=1)
)

# ============================================================
# Display results
# ============================================================

print("\nOUTLIER SENSITIVITY - SCALED COEFFICIENTS")

print(
    outlier_coefficient_comparison
    .round(4)
    .to_string(index=False)
)

print("\nOUTLIER SENSITIVITY - P-VALUES")

print(
    outlier_p_value_comparison
    .round(4)
    .to_string(index=False)
)

print("\nOUTLIER SENSITIVITY - COEFFICIENT CHANGES")

print(
    outlier_coefficient_changes
    .round(4)
    .to_string(index=False)
)

print(
    "\nTotal models estimated:",
    len(outlier_model_comparison)
)

print("\nP24.2.2 - Outlier sensitivity completed!")

# ============================================================
# P24.3 - Rainfall distribution threshold sensitivity
# ============================================================

threshold_df = unbalanced_df.copy()

threshold_outcomes = [
    "yield_anomaly_pct",
    "olympic_yield_anomaly_pct"
]

threshold_percentiles = [0.25, 0.50, 0.75]

threshold_group_results = []
threshold_comparison_results = []

# Define seasonal rainfall deficit

threshold_df["seasonal_deficit"] = (
    threshold_df["C_anomaly_pct"] < 0
)

# Test alternative concentration thresholds

for percentile in threshold_percentiles:

    concentration_threshold = threshold_df[
        "C_rainfall_concentration"
    ].quantile(percentile)

    threshold_df["better_distribution"] = (
        threshold_df["C_rainfall_concentration"]
        < concentration_threshold
    )

    for outcome in threshold_outcomes:

        group_means = {}

        for deficit in [True, False]:

            for better in [True, False]:

                group = threshold_df[
                    (threshold_df["seasonal_deficit"] == deficit)
                    &
                    (threshold_df["better_distribution"] == better)
                ]

                mean_yield = group[outcome].mean()

                group_means[(deficit, better)] = mean_yield

                threshold_group_results.append({
                    "percentile": int(percentile * 100),
                    "concentration_threshold": concentration_threshold,
                    "outcome": outcome,
                    "seasonal_deficit": deficit,
                    "better_distribution": better,
                    "observations": len(group),
                    "mean_yield_anomaly_pct": mean_yield,
                    "median_yield_anomaly_pct": group[outcome].median(),
                    "mean_rainfall_anomaly_pct": group[
                        "C_anomaly_pct"
                    ].mean(),
                    "mean_longest_dry_spell": group[
                        "C_longest_dry_spell"
                    ].mean(),
                    "negative_yield_share_pct": (
                        100 * (group[outcome] < 0).mean()
                    )
                })

        # Distribution advantage under rainfall deficit

        deficit_advantage = (
            group_means[(True, True)]
            - group_means[(True, False)]
        )

        # Distribution advantage without rainfall deficit

        no_deficit_advantage = (
            group_means[(False, True)]
            - group_means[(False, False)]
        )

        # Difference between distribution advantages

        differential_advantage = (
            deficit_advantage
            - no_deficit_advantage
        )

        threshold_comparison_results.append({
            "percentile": int(percentile * 100),
            "concentration_threshold": concentration_threshold,
            "outcome": outcome,
            "deficit_advantage_pp": deficit_advantage,
            "no_deficit_advantage_pp": no_deficit_advantage,
            "differential_advantage_pp": differential_advantage
        })

# ============================================================
# Create results tables
# ============================================================

threshold_group_table = pd.DataFrame(
    threshold_group_results
)

threshold_comparison_table = pd.DataFrame(
    threshold_comparison_results
)

# ============================================================
# Display results
# ============================================================

print("\nRAINFALL DISTRIBUTION THRESHOLD GROUPS")

print(
    threshold_group_table
    .round(4)
    .to_string(index=False)
)

print("\nRAINFALL DISTRIBUTION THRESHOLD COMPARISON")

print(
    threshold_comparison_table
    .round(4)
    .to_string(index=False)
)

print(
    "\nTotal group results:",
    len(threshold_group_table)
)

print(
    "Total threshold comparisons:",
    len(threshold_comparison_table)
)

print(
    "\nP24.3 - Threshold sensitivity completed!"
)


# ============================================================
# P24.4 - Leave-one-campaign-out sensitivity
# ============================================================

import statsmodels.formula.api as smf

# Define outcomes and rainfall indicators

loco_outcomes = [
    "yield_anomaly_pct",
    "olympic_yield_anomaly_pct"
]

loco_periods = {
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

loco_df = samples["Unbalanced panel"].copy()

loco_campaigns = sorted(
    loco_df["campania"].unique()
)

loco_results = []
loco_model_results = []

# Estimate models excluding one campaign at a time

for excluded_campaign in loco_campaigns:

    subset = loco_df.loc[
        loco_df["campania"] != excluded_campaign
    ].copy()

    for outcome in loco_outcomes:

        for period, variables in loco_periods.items():

            formula = (
                outcome
                + " ~ "
                + " + ".join(variables)
                + " + C(municipio_id)"
                + " + C(campania)"
            )

            model = smf.ols(
                formula=formula,
                data=subset
            ).fit(
                cov_type="cluster",
                cov_kwds={
                    "groups": subset["municipio_id"]
                }
            )

            loco_model_results.append({
                "excluded_campaign": excluded_campaign,
                "outcome": outcome,
                "period": period,
                "observations": int(model.nobs),
                "R2": model.rsquared,
                "adjusted_R2": model.rsquared_adj
            })

            confidence_intervals = model.conf_int()

            for variable in variables:

                if variable.endswith("_mm"):
                    scale = 50

                elif variable.endswith("_dry_spell"):
                    scale = 5

                else:
                    scale = 0.05

                loco_results.append({
                    "excluded_campaign": excluded_campaign,
                    "outcome": outcome,
                    "period": period,
                    "variable": variable,
                    "scaled_coefficient":
                        model.params[variable] * scale,
                    "p_value":
                        model.pvalues[variable],
                    "scaled_CI_lower":
                        confidence_intervals.loc[
                            variable, 0
                        ] * scale,
                    "scaled_CI_upper":
                        confidence_intervals.loc[
                            variable, 1
                        ] * scale
                })

# Convert results into DataFrames

loco_coefficient_table = pd.DataFrame(
    loco_results
)

loco_model_comparison = pd.DataFrame(
    loco_model_results
)

# Summarize coefficient stability

loco_summary = (
    loco_coefficient_table
    .groupby([
        "outcome",
        "period",
        "variable"
    ])
    .agg(
        models=("scaled_coefficient", "size"),
        mean_coefficient=("scaled_coefficient", "mean"),
        minimum_coefficient=("scaled_coefficient", "min"),
        maximum_coefficient=("scaled_coefficient", "max"),
        coefficient_std=("scaled_coefficient", "std"),
        negative_models=(
            "scaled_coefficient",
            lambda x: (x < 0).sum()
        ),
        significant_models=(
            "p_value",
            lambda x: (x < 0.05).sum()
        )
    )
    .reset_index()
)

loco_summary["coefficient_range"] = (
    loco_summary["maximum_coefficient"]
    - loco_summary["minimum_coefficient"]
)

# Display results

print("\nLEAVE-ONE-CAMPAIGN-OUT SENSITIVITY")

print(
    loco_summary
    .round(4)
    .to_string(index=False)
)

print(
    "\nTotal excluded campaigns:",
    len(loco_campaigns)
)

print(
    "Total models estimated:",
    len(loco_model_comparison)
)

print(
    "Total coefficient estimates:",
    len(loco_coefficient_table)
)

print(
    "\nP24.4 - Campaign sensitivity completed!"
)
# ============================================================
# P24.5 - Export robustness and sensitivity results
# ============================================================

from pathlib import Path

results_folder = (
    Path(__file__).resolve().parent.parent / "Results"
)

results_folder.mkdir(
    parents=True,
    exist_ok=True
)

# Define result tables to export

p24_exports = {
    "P24_Panel_Sample_Comparison.csv":
        "sample_comparison",

    "P24_Outlier_Model_Comparison.csv":
        "outlier_model_comparison",

    "P24_Outlier_Coefficient_Comparison.csv":
        "outlier_coefficient_comparison",

    "P24_Outlier_P_Value_Comparison.csv":
        "outlier_p_value_comparison",

    "P24_Outlier_Coefficient_Changes.csv":
        "outlier_coefficient_change",

    "P24_Threshold_Group_Results.csv":
        "threshold_group_table",

    "P24_Threshold_Comparison.csv":
        "threshold_comparison_table",

    "P24_Campaign_Model_Comparison.csv":
        "loco_model_comparison",

    "P24_Campaign_Coefficients.csv":
        "loco_coefficient_table",

    "P24_Campaign_Sensitivity_Summary.csv":
        "loco_summary"
}

# Identify additional P24 result tables

for variable_name, variable_value in list(globals().items()):

    if isinstance(variable_value, pd.DataFrame):

        if variable_name.startswith(
            ("panel_", "outlier_")
        ):

            if variable_name not in p24_exports.values():

                filename = (
                    "P24_"
                    + variable_name.title()
                    + ".csv"
                )

                p24_exports[filename] = variable_name

# Export result tables

exported_files = []
missing_tables = []

print("\nEXPORTING P24 RESULTS")

for filename, table_name in p24_exports.items():

    table = globals().get(table_name)

    if not isinstance(table, pd.DataFrame):

        missing_tables.append(table_name)
        continue

    output_path = results_folder / filename

    table.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    exported_files.append(filename)

    print(
        "Exported:",
        filename,
        "| Rows:",
        len(table)
    )

# Export quality control

print("\nResults folder:", results_folder)

print(
    "Files exported:",
    len(exported_files)
)

print(
    "Missing tables:",
    missing_tables
)

if not missing_tables:

    print(
        "\nP24 completed successfully!"
    )

else:

    print(
        "\nP24 export requires review."
    )
    
