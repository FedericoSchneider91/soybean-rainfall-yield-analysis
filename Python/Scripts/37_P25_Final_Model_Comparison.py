# ============================================================
# P25 - Final Model Comparison
# Rainfall and First-Season Soybean Yield
# Buenos Aires Province - 2010/11 to 2019/20
# ============================================================

import pandas as pd
import numpy as np

from pathlib import Path

# ============================================================
# P25.1 - Inventory existing regression results
# ============================================================

python_folder = Path(__file__).resolve().parent.parent
results_folder = python_folder / "Results"

# Identify existing CSV files

csv_files = sorted(results_folder.glob("P*.csv"))

if not csv_files:
    raise FileNotFoundError(
        "No result files found in the Results folder."
    )

# Load existing results

loaded_results = {}
inventory_records = []

for file in csv_files:

    table = pd.read_csv(file)

    loaded_results[file.stem] = table

    inventory_records.append({
        "phase": file.stem.split("_")[0],
        "filename": file.name,
        "rows": len(table),
        "columns": len(table.columns)
    })

# Create results inventory

results_inventory = pd.DataFrame(inventory_records)

# Identify potential model comparison tables

model_comparison_inventory = results_inventory[
    results_inventory["filename"].str.contains(
        "Model_Comparison",
        case=False,
        regex=False
    )
].copy()

# Display results

print("\nRESULTS INVENTORY")

print(
    results_inventory.groupby("phase")
    .agg(
        files=("filename", "count"),
        total_rows=("rows", "sum")
    )
    .to_string()
)

print("\nAVAILABLE MODEL COMPARISON TABLES")

print(
    model_comparison_inventory.to_string(index=False)
)

print("\nTotal CSV files loaded:", len(loaded_results))

print(
    "Model comparison tables identified:",
    len(model_comparison_inventory)
)

print("\nP25.1 - Results inventory completed!")

# ============================================================
# P25.2 - Model comparability and quality control
# ============================================================

comparison_records = []

for filename in model_comparison_inventory["filename"]:

    table_name = Path(filename).stem
    table = loaded_results[table_name]

    comparison_records.append({
        "table": table_name,
        "model_rows": len(table),
        "missing_values": int(table.isna().sum().sum()),
        "duplicate_rows": int(table.duplicated().sum()),
        "available_columns": ", ".join(table.columns)
    })

comparison_structure = pd.DataFrame(comparison_records)

# Display table structures

print("\nMODEL COMPARISON STRUCTURES")

for record in comparison_records:

    print("\nTable:", record["table"])
    print("Model rows:", record["model_rows"])
    print("Missing values:", record["missing_values"])
    print("Duplicate rows:", record["duplicate_rows"])
    print("Columns:", record["available_columns"])

# Display total model comparison rows

print(
    "\nTotal comparison tables:",
    len(comparison_structure)
)

print(
    "Total model comparison rows:",
    comparison_structure["model_rows"].sum()
)

print(
    "Total duplicate rows:",
    comparison_structure["duplicate_rows"].sum()
)

print("\nP25.2 - Model structure inspection completed!")

# ============================================================
# P25.3 - Standardize model performance metrics
# ============================================================

import re

standardized_tables = []

column_aliases = {
    "r2": "R2",
    "rsquared": "R2",
    "adjustedr2": "adjusted_R2",
    "adjr2": "adjusted_R2",
    "adjustedrsquared": "adjusted_R2",
    "rsquaredadj": "adjusted_R2",
    "rmse": "RMSE",
    "aic": "AIC",
    "bic": "BIC",
    "observations": "observations",
    "nobs": "observations",
    "n": "observations",
    "outcome": "outcome",
    "dependentvariable": "outcome",
    "model": "model",
    "period": "period"
}

# Standardize each comparison table

for filename in model_comparison_inventory["filename"]:

    table_name = Path(filename).stem

    table = loaded_results[table_name].copy()

    rename_map = {}

    for column in table.columns:

        normalized = re.sub(
            r"[^a-z0-9]",
            "",
            str(column).lower()
        )

        if normalized in column_aliases:

            target = column_aliases[normalized]

            if target == column or target not in table.columns:
                rename_map[column] = target

    table = table.rename(columns=rename_map)

    table["source_table"] = table_name
    table["phase"] = table_name.split("_")[0]

    # Distinguish analytical purpose

    if table["phase"].iloc[0] == "P24":

        table["model_role"] = "Sensitivity analysis"

    elif table["phase"].iloc[0] == "P23":

        table["model_role"] = "Fixed-effects analysis"

    else:

        table["model_role"] = "Earlier analytical models"

    standardized_tables.append(table)

# Combine all model comparison tables

standardized_model_table = pd.concat(
    standardized_tables,
    ignore_index=True,
    sort=False
)

# Ensure standard columns exist

standard_columns = [
    "phase",
    "source_table",
    "model_role",
    "outcome",
    "period",
    "model",
    "observations",
    "R2",
    "adjusted_R2",
    "RMSE",
    "AIC",
    "BIC"
]

for column in standard_columns:

    if column not in standardized_model_table.columns:

        standardized_model_table[column] = pd.NA

# Convert statistical metrics to numeric values

metric_columns = [
    "observations",
    "R2",
    "adjusted_R2",
    "RMSE",
    "AIC",
    "BIC"
]

for column in metric_columns:

    standardized_model_table[column] = pd.to_numeric(
        standardized_model_table[column],
        errors="coerce"
    )

# Preserve additional original columns

remaining_columns = [
    column
    for column in standardized_model_table.columns
    if column not in standard_columns
]

standardized_model_table = standardized_model_table[
    standard_columns + remaining_columns
]

# ============================================================
# Metric availability
# ============================================================

metric_availability = (
    standardized_model_table
    .groupby("phase")[metric_columns]
    .count()
    .reset_index()
)

role_summary = (
    standardized_model_table
    .groupby("model_role")
    .size()
    .reset_index(name="model_rows")
)

# Display results

print("\nSTANDARDIZED MODEL INVENTORY")

print(
    role_summary.to_string(index=False)
)

print("\nMETRIC AVAILABILITY BY PHASE")

print(
    metric_availability.to_string(index=False)
)

print(
    "\nTotal standardized model rows:",
    len(standardized_model_table)
)

print(
    "Total source tables:",
    standardized_model_table["source_table"].nunique()
)

print(
    "Rows with identified outcome:",
    standardized_model_table["outcome"].notna().sum()
)

print(
    "Rows with identified model:",
    standardized_model_table["model"].notna().sum()
)

print("\nP25.3 - Model standardization completed!")


# ============================================================
# P25.4.1 - Fixed-effects reference model comparison
# ============================================================

fe_reference_table = standardized_model_table.loc[
    standardized_model_table["source_table"].eq(
        "P23_Fixed_Effects_Model_Comparison"
    )
].copy()

comparison_keys = [
    "outcome",
    "period",
    "observations"
]

# Calculate relative model performance within groups

fe_groups = fe_reference_table.groupby(
    comparison_keys,
    dropna=False
)

fe_reference_table["delta_AIC"] = (
    fe_reference_table["AIC"]
    - fe_groups["AIC"].transform("min")
)

fe_reference_table["delta_BIC"] = (
    fe_reference_table["BIC"]
    - fe_groups["BIC"].transform("min")
)

fe_reference_table["adjusted_R2_rank"] = (
    fe_groups["adjusted_R2"]
    .rank(ascending=False, method="min")
)

fe_reference_table["AIC_rank"] = (
    fe_groups["AIC"]
    .rank(ascending=True, method="min")
)

fe_reference_table["BIC_rank"] = (
    fe_groups["BIC"]
    .rank(ascending=True, method="min")
)

# Identify preferred specifications by metric

fe_reference_table["best_adjusted_R2"] = (
    fe_reference_table["adjusted_R2_rank"] == 1
)

fe_reference_table["best_AIC"] = (
    fe_reference_table["AIC_rank"] == 1
)

fe_reference_table["best_BIC"] = (
    fe_reference_table["BIC_rank"] == 1
)

# Identify the two-way fixed-effects reference

fe_reference_table["inferential_reference"] = (
    fe_reference_table["model"] == "P23D"
)

# Sort comparison results

fe_reference_table = fe_reference_table.sort_values(
    ["outcome", "period", "model"]
).reset_index(drop=True)

# ============================================================
# Summarize preferred models
# ============================================================

fe_selection_summary = []

for keys, group in fe_reference_table.groupby(
    comparison_keys
):

    outcome, period, observations = keys

    fe_selection_summary.append({
        "outcome": outcome,
        "period": period,
        "observations": observations,
        "models_compared": len(group),
        "best_adjusted_R2": ", ".join(
            group.loc[
                group["best_adjusted_R2"],
                "model"
            ].astype(str)
        ),
        "best_AIC": ", ".join(
            group.loc[
                group["best_AIC"],
                "model"
            ].astype(str)
        ),
        "best_BIC": ", ".join(
            group.loc[
                group["best_BIC"],
                "model"
            ].astype(str)
        ),
        "inferential_reference": "P23D"
    })

fe_selection_summary = pd.DataFrame(
    fe_selection_summary
)

# ============================================================
# Display results
# ============================================================

display_columns = [
    "outcome",
    "period",
    "model",
    "observations",
    "R2",
    "adjusted_R2",
    "RMSE",
    "delta_AIC",
    "delta_BIC"
]

print("\nFIXED-EFFECTS MODEL COMPARISON")

print(
    fe_reference_table[display_columns]
    .round(4)
    .to_string(index=False)
)

print("\nFIXED-EFFECTS MODEL SELECTION SUMMARY")

print(
    fe_selection_summary.to_string(index=False)
)

print(
    "\nTotal models compared:",
    len(fe_reference_table)
)

print(
    "Total comparison groups:",
    len(fe_selection_summary)
)

print(
    "\nP25.4.1 - Fixed-effects model comparison completed!"
)

# ============================================================
# P25.4.2 - Advanced model comparison
# ============================================================

advanced_sources = [
    "P20_Model_Comparison",
    "P21_Model_Comparison",
    "P22_Pooled_Model_Comparison",
    "P23_Interaction_Model_Comparison",
    "P23_Regional_Model_Comparison"
]

advanced_model_table = standardized_model_table.loc[
    standardized_model_table["source_table"].isin(
        advanced_sources
    )
].copy()

# P23 interaction models use full-cycle indicators

interaction_mask = advanced_model_table[
    "source_table"
].eq("P23_Interaction_Model_Comparison")

advanced_model_table.loc[
    interaction_mask,
    "period"
] = "Full cycle"

# Assign analytical families

family_mapping = {
    "P20_Model_Comparison": "Pooled interactions",
    "P21_Model_Comparison": "Nonlinear relationships",
    "P22_Pooled_Model_Comparison": "Pooled regional models",
    "P23_Interaction_Model_Comparison": "FE interactions",
    "P23_Regional_Model_Comparison": "FE regional models"
}

advanced_model_table["model_family"] = (
    advanced_model_table["source_table"]
    .map(family_mapping)
)

# ============================================================
# Provisional comparison groups
# ============================================================

advanced_group_keys = [
    "source_table",
    "outcome",
    "period",
    "observations"
]

advanced_groups = advanced_model_table.groupby(
    advanced_group_keys,
    dropna=False
)

advanced_model_table["group_size"] = (
    advanced_groups["model"].transform("size")
)

# Calculate relative performance within candidate groups

advanced_model_table["delta_AIC"] = (
    advanced_model_table["AIC"]
    - advanced_groups["AIC"].transform("min")
)

advanced_model_table["delta_BIC"] = (
    advanced_model_table["BIC"]
    - advanced_groups["BIC"].transform("min")
)

advanced_model_table["adjusted_R2_rank"] = (
    advanced_groups["adjusted_R2"]
    .rank(ascending=False, method="min")
)

# Do not rank isolated models

single_model_mask = (
    advanced_model_table["group_size"] < 2
)

advanced_model_table.loc[
    single_model_mask,
    ["delta_AIC", "delta_BIC", "adjusted_R2_rank"]
] = float("nan")

# ============================================================
# Display results by analytical family
# ============================================================

advanced_display_columns = [
    "outcome",
    "period",
    "model",
    "observations",
    "group_size",
    "R2",
    "adjusted_R2",
    "delta_AIC",
    "delta_BIC"
]

for family, group in advanced_model_table.groupby(
    "model_family"
):

    print("\nMODEL FAMILY:", family)

    print(
        group[advanced_display_columns]
        .round(4)
        .to_string(index=False)
    )

print("\nADVANCED MODEL INVENTORY")

print(
    advanced_model_table
    .groupby("model_family")
    .size()
    .reset_index(name="model_rows")
    .to_string(index=False)
)

print(
    "\nTotal advanced model rows:",
    len(advanced_model_table)
)

print(
    "\nP25.4.2 - Advanced model comparison completed!"
)

# ============================================================
# P25.4.3 - Final model selection
# ============================================================

final_model_roles = {
    "P23A": "Baseline model",
    "P23B": "Municipality fixed-effects comparison",
    "P23C": "Parsimonious reference model",
    "P23D": "Principal controlled inferential model"
}

# Select the four main regression specifications

final_model_selection = standardized_model_table.loc[
    (
        standardized_model_table["source_table"]
        == "P23_Fixed_Effects_Model_Comparison"
    )
    &
    (
        standardized_model_table["model"].isin(
            final_model_roles.keys()
        )
    )
].copy()

# Assign methodological roles

final_model_selection["final_model_role"] = (
    final_model_selection["model"]
    .map(final_model_roles)
)

# Calculate differences from the best model
# within each outcome and analytical period

comparison_keys = [
    "outcome",
    "period",
    "observations"
]

for metric in ["AIC", "BIC"]:

    final_model_selection[f"delta_{metric}"] = (
        final_model_selection[metric]
        -
        final_model_selection.groupby(
            comparison_keys
        )[metric].transform("min")
    )

# Identify principal and reference models

final_model_selection["principal_model"] = (
    final_model_selection["model"] == "P23D"
)

final_model_selection["parsimonious_reference"] = (
    final_model_selection["model"] == "P23C"
)

# Sort results

final_model_selection = (
    final_model_selection
    .sort_values(
        ["outcome", "period", "model"]
    )
    .reset_index(drop=True)
)

# ============================================================
# Display final model selection
# ============================================================

final_selection_columns = [
    "outcome",
    "period",
    "model",
    "observations",
    "R2",
    "adjusted_R2",
    "delta_AIC",
    "delta_BIC",
    "final_model_role"
]

print("\nFINAL MODEL SELECTION")

print(
    final_model_selection[
        final_selection_columns
    ]
    .round(4)
    .to_string(index=False)
)

print("\nFINAL MODEL ROLE SUMMARY")

print(
    final_model_selection
    .groupby(["model", "final_model_role"])
    .size()
    .reset_index(name="model_count")
    .to_string(index=False)
)

print(
    "\nTotal selected model rows:",
    len(final_model_selection)
)

print(
    "Principal inferential models:",
    final_model_selection["principal_model"].sum()
)

print(
    "Parsimonious reference models:",
    final_model_selection[
        "parsimonious_reference"
    ].sum()
)

print(
    "\nP25.4.3 - Final model selection completed!"
)

# ============================================================
# P25.5.1 - Consolidate robustness indicators
# ============================================================

from pathlib import Path

p24_results_folder = (
    Path(__file__).resolve().parent.parent / "Results"
)

# Load existing robustness results

robustness_files = {
    "panel": "P24_Panel_Sensitivity.csv",
    "outlier_coefficients":
        "P24_Outlier_Coefficient_Comparison.csv",
    "outlier_p_values":
        "P24_Outlier_P_Value_Comparison.csv",
    "campaign":
        "P24_Campaign_Sensitivity_Summary.csv",
    "threshold":
        "P24_Threshold_Comparison.csv"
}

robustness_tables = {
    name: pd.read_csv(
        p24_results_folder / filename
    )
    for name, filename in robustness_files.items()
}

# Common identification columns

robustness_keys = [
    "outcome",
    "period",
    "variable"
]

# ============================================================
# Panel sensitivity
# ============================================================

panel_evidence = robustness_tables["panel"].copy()

panel_evidence["panel_same_direction"] = (
    np.sign(
        panel_evidence[
            "scaled_coefficient | Balanced panel"
        ]
    )
    ==
    np.sign(
        panel_evidence[
            "scaled_coefficient | Unbalanced panel"
        ]
    )
)

panel_evidence["panel_significant_both"] = (
    (
        panel_evidence[
            "p_value | Balanced panel"
        ] < 0.05
    )
    &
    (
        panel_evidence[
            "p_value | Unbalanced panel"
        ] < 0.05
    )
)

panel_evidence["panel_absolute_change_pp"] = (
    panel_evidence["coefficient_change_pp"].abs()
)

panel_evidence = panel_evidence[
    robustness_keys + [
        "panel_same_direction",
        "panel_significant_both",
        "panel_absolute_change_pp"
    ]
]

# ============================================================
# Outlier sensitivity
# ============================================================

outlier_evidence = robustness_tables[
    "outlier_coefficients"
].copy()

outlier_p_values = robustness_tables[
    "outlier_p_values"
].copy()

sensitivity_samples = [
    "Yield outliers excluded",
    "Rainfall outliers excluded",
    "Combined exclusion"
]

# Count sensitivity samples with unchanged direction

outlier_evidence["outlier_same_direction_count"] = (
    outlier_evidence[sensitivity_samples]
    .apply(np.sign)
    .eq(
        np.sign(outlier_evidence["Reference sample"]),
        axis=0
    )
    .sum(axis=1)
)

# Maximum absolute coefficient change

outlier_evidence["outlier_max_change_pp"] = (
    outlier_evidence[sensitivity_samples]
    .sub(
        outlier_evidence["Reference sample"],
        axis=0
    )
    .abs()
    .max(axis=1)
)

# Count statistically significant sensitivity samples

outlier_p_values["outlier_significant_count"] = (
    outlier_p_values[sensitivity_samples]
    .lt(0.05)
    .sum(axis=1)
)

outlier_evidence = outlier_evidence[
    robustness_keys + [
        "Reference sample",
        "outlier_same_direction_count",
        "outlier_max_change_pp"
    ]
].rename(
    columns={
        "Reference sample": "reference_coefficient"
    }
)

outlier_p_values = outlier_p_values[
    robustness_keys + [
        "Reference sample",
        "outlier_significant_count"
    ]
].rename(
    columns={
        "Reference sample": "reference_p_value"
    }
)

# ============================================================
# Campaign sensitivity
# ============================================================

campaign_evidence = robustness_tables["campaign"][
    robustness_keys + [
        "negative_models",
        "significant_models",
        "coefficient_range"
    ]
].copy()

campaign_evidence = campaign_evidence.rename(
    columns={
        "negative_models": "campaign_negative_models",
        "significant_models": "campaign_significant_models",
        "coefficient_range": "campaign_coefficient_range"
    }
)

# ============================================================
# Consolidate robustness evidence
# ============================================================

robustness_evidence = (
    panel_evidence
    .merge(
        outlier_evidence,
        on=robustness_keys,
        validate="one_to_one"
    )
    .merge(
        outlier_p_values,
        on=robustness_keys,
        validate="one_to_one"
    )
    .merge(
        campaign_evidence,
        on=robustness_keys,
        validate="one_to_one"
    )
)

robustness_evidence = (
    robustness_evidence
    .sort_values(robustness_keys)
    .reset_index(drop=True)
)

# Keep descriptive threshold results separate

threshold_evidence = robustness_tables[
    "threshold"
].copy()

# ============================================================
# Display results and quality control
# ============================================================

print("\nCONSOLIDATED ROBUSTNESS EVIDENCE")

print(
    robustness_evidence
    .round(4)
    .to_string(index=False)
)

print("\nROBUSTNESS QUALITY CONTROL")

print(
    "Source tables loaded:",
    len(robustness_tables)
)

print(
    "Consolidated robustness rows:",
    len(robustness_evidence)
)

print(
    "Missing values:",
    robustness_evidence.isna().sum().sum()
)

print(
    "Duplicate identification keys:",
    robustness_evidence.duplicated(
        subset=robustness_keys
    ).sum()
)

print(
    "Threshold sensitivity rows:",
    len(threshold_evidence)
)

print(
    "\nP25.5.1 - Robustness consolidation completed!"
)

# ============================================================
# P25.5.2 - Final robustness classification
# ============================================================

robustness_classification = robustness_evidence.copy()

# Determine campaign direction consistency

robustness_classification[
    "campaign_same_direction_count"
] = np.where(
    robustness_classification[
        "reference_coefficient"
    ] < 0,
    robustness_classification[
        "campaign_negative_models"
    ],
    10 - robustness_classification[
        "campaign_negative_models"
    ]
)

# Define transparent classification rules

def classify_robustness(row):

    reference_significant = (
        row["reference_p_value"] < 0.05
    )

    if not reference_significant:
        return "Insufficient"

    consistent_direction = (
        row["panel_same_direction"]
        and row["outlier_same_direction_count"] == 3
        and row["campaign_same_direction_count"] == 10
    )

    # Strong evidence

    if (
        consistent_direction
        and row["panel_significant_both"]
        and row["outlier_significant_count"] == 3
        and row["campaign_significant_models"] == 10
    ):
        return "Strong"

    # Moderate evidence

    if (
        consistent_direction
        and row["panel_significant_both"]
        and row["outlier_significant_count"] >= 2
        and row["campaign_significant_models"] >= 8
    ):
        return "Moderate"

    # Significant reference result,
    # but sensitive to analytical conditions

    return "Sensitive"


robustness_classification["robustness_class"] = (
    robustness_classification.apply(
        classify_robustness,
        axis=1
    )
)

# Identify direction of association

robustness_classification["association_direction"] = (
    np.select(
        [
            robustness_classification[
                "reference_coefficient"
            ] < 0,

            robustness_classification[
                "reference_coefficient"
            ] > 0
        ],
        [
            "Negative",
            "Positive"
        ],
        default="Zero"
    )
)

# Display selected results

classification_columns = [
    "outcome",
    "period",
    "variable",
    "reference_coefficient",
    "reference_p_value",
    "association_direction",
    "outlier_significant_count",
    "campaign_significant_models",
    "robustness_class"
]

print("\nFINAL ROBUSTNESS CLASSIFICATION")

print(
    robustness_classification[
        classification_columns
    ]
    .round(4)
    .to_string(index=False)
)

# Summary by evidence category

robustness_class_summary = (
    robustness_classification
    .groupby("robustness_class")
    .size()
    .reset_index(name="relationships")
)

print("\nROBUSTNESS CLASSIFICATION SUMMARY")

print(
    robustness_class_summary
    .to_string(index=False)
)

print(
    "\nTotal classified relationships:",
    len(robustness_classification)
)

print(
    "\nP25.5.2 - Robustness classification completed!"
)

# ============================================================
# P25.6.3 - Final hypothesis evidence consolidation
# ============================================================

from pathlib import Path

evidence_folder = (
    Path(__file__).resolve().parent.parent / "Results"
)

hypothesis_evidence = {
    "H1": ("P17_", "P21_", "P23_", "P24_"),
    "H2": ("P17_", "P18_", "P23_", "P24_"),
    "H3": ("P14_", "P17_", "P23_", "P24_"),
    "H3a": ("P19_", "P20_", "P21_", "P23_", "P24_"),
    "H4": ("P12_", "P13_", "P15_"),
    "H5": ("P22_", "P23_")
}

evidence_records = []

for hypothesis, phases in hypothesis_evidence.items():

    for file in sorted(evidence_folder.glob("*.csv")):

        if not file.name.startswith(phases):
            continue

        if not any(
            keyword in file.name.lower()
            for keyword in (
                "coefficient",
                "comparison",
                "interaction",
                "heterogeneity",
                "sensitivity",
                "threshold",
                "group",
                "marginal"
            )
        ):
            continue

        table = pd.read_csv(file)

        evidence_records.append({
            "hypothesis": hypothesis,
            "source_phase": file.name.split("_")[0],
            "source_file": file.name,
            "evidence_rows": len(table)
        })

hypothesis_evidence_inventory = pd.DataFrame(
    evidence_records
)

hypothesis_evidence_summary = (
    hypothesis_evidence_inventory
    .groupby("hypothesis")
    .agg(
        evidence_files=("source_file", "nunique"),
        evidence_phases=("source_phase", "nunique"),
        evidence_rows=("evidence_rows", "sum")
    )
    .reset_index()
)

print("\nFINAL HYPOTHESIS EVIDENCE INVENTORY")

print(
    hypothesis_evidence_summary
    .to_string(index=False)
)

print("\nTotal hypotheses:",
      len(hypothesis_evidence_summary))

print("\nP25.6.3 - Hypothesis evidence consolidation completed!")

# ============================================================
# P25.6.4 - Final hypothesis statistical evidence
# ============================================================

final_evidence_files = []

for file in sorted(evidence_folder.glob("*.csv")):

    filename = file.name.lower()

    harvest_evidence = (
        file.name.startswith("P15_")
    )

    interaction_evidence = (
        file.name == "P23_Interaction_Coefficients.csv"
        or file.name == "P23_Joint_Interaction_Tests.csv"
    )

    nonlinear_evidence = (
        file.name == "P21_Model_Comparison.csv"
    )

    regional_evidence = (
        file.name == "P23_Regional_Heterogeneity_Tests.csv"
    )

    if any([
        harvest_evidence,
        interaction_evidence,
        nonlinear_evidence,
        regional_evidence
    ]):

        final_evidence_files.append(file)

final_evidence_tables = {}

print("\nFINAL HYPOTHESIS STATISTICAL EVIDENCE")

for file in final_evidence_files:

    table = pd.read_csv(file)

    final_evidence_tables[file.stem] = table

    print("\n" + "=" * 70)
    print(file.name)
    print(table.round(4).to_string(index=False))

print("\nEvidence tables loaded:",
      len(final_evidence_tables))

print("\nP25.6.4 - Statistical evidence loaded!")

# ============================================================
# P25.6.7 - Final hypothesis evaluation
# ============================================================

hypothesis_evaluation_records = [

    {
        "hypothesis": "H1",
        "research_focus": "Full-cycle rainfall deficit",
        "evidence_classification": "Strong support",
        "main_finding": (
            "Full-cycle rainfall deficits are negatively "
            "associated with soybean yield anomalies "
            "under both yield benchmarks."
        ),
        "robustness": "Strong",
        "main_limitation": (
            "Strong evidence applies to the negative "
            "association, not necessarily to nonlinearity."
        )
    },

    {
        "hypothesis": "H2",
        "research_focus": "Critical Period D rainfall deficit",
        "evidence_classification": "Supported but sensitive",
        "main_finding": (
            "Critical Period D rainfall deficits are "
            "negatively associated with yield performance."
        ),
        "robustness": "Sensitive",
        "main_limitation": (
            "Statistical significance is sensitive to "
            "outlier treatment and campaign exclusion."
        )
    },

    {
        "hypothesis": "H3",
        "research_focus": "Critical Period D rainfall distribution",
        "evidence_classification": "Insufficient evidence",
        "main_finding": (
            "Critical Period D dry spells and rainfall "
            "concentration do not show consistently "
            "significant negative associations."
        ),
        "robustness": "Insufficient",
        "main_limitation": (
            "Coefficient direction and statistical "
            "significance vary across specifications."
        )
    },

    {
        "hypothesis": "H3a",
        "research_focus": "Rainfall distribution and deficit mitigation",
        "evidence_classification": "Mixed exploratory evidence",
        "main_finding": (
            "Better full-cycle rainfall distribution is "
            "associated with higher mean yield anomalies "
            "in several descriptive comparisons."
        ),
        "robustness": "Mixed",
        "main_limitation": (
            "Results vary by deficit severity. "
            "Independent mitigation is not established. "
            "The hypothesis was introduced during analysis."
        )
    },

    {
        "hypothesis": "H4",
        "research_focus": "Excessive harvest-period rainfall",
        "evidence_classification": "Partially supported",
        "main_finding": (
            "Positive harvest-period rainfall anomalies "
            "are negatively associated with production "
            "per planted hectare and, within positive "
            "anomalies, harvested area ratio."
        ),
        "robustness": "Partial evidence",
        "main_limitation": (
            "Rainfall concentration and maximum five-day "
            "rainfall do not consistently support the "
            "expected negative relationships. "
            "Model explanatory power is low."
        )
    },

    {
        "hypothesis": "H5",
        "research_focus": "Regional rainfall-yield heterogeneity",
        "evidence_classification": "Supported",
        "main_finding": (
            "Joint regional heterogeneity tests indicate "
            "that rainfall-yield relationships vary "
            "across Buenos Aires Province."
        ),
        "robustness": "Supported by joint tests",
        "main_limitation": (
            "Regional differences do not establish "
            "causal mechanisms or imply that every "
            "individual rainfall indicator varies "
            "significantly across regions."
        )
    }

]

final_hypothesis_evaluation = pd.DataFrame(
    hypothesis_evaluation_records
)


# Add methodological interpretation

final_hypothesis_evaluation["interpretation_type"] = (
    "Observational association"
)

final_hypothesis_evaluation["causal_claim"] = False

final_hypothesis_evaluation["hypothesis_origin"] = (
    final_hypothesis_evaluation["hypothesis"]
    .map(
        lambda h: "Exploratory addition"
        if h == "H3a"
        else "Original research design"
    )
)


# Quality control

expected_hypotheses = {
    "H1", "H2", "H3", "H3a", "H4", "H5"
}

assert set(
    final_hypothesis_evaluation["hypothesis"]
) == expected_hypotheses

assert len(final_hypothesis_evaluation) == 6

assert not final_hypothesis_evaluation[
    "hypothesis"
].duplicated().any()

assert not final_hypothesis_evaluation.isna().any().any()

assert not final_hypothesis_evaluation[
    "causal_claim"
].any()


# Display final evaluation

print("\nFINAL HYPOTHESIS EVALUATION")

display_columns = [
    "hypothesis",
    "research_focus",
    "evidence_classification",
    "robustness"
]

print(
    final_hypothesis_evaluation[display_columns]
    .to_string(index=False)
)


# Display quality control results

print("\nHYPOTHESIS EVALUATION QUALITY CONTROL")

print(
    "Total hypotheses:",
    len(final_hypothesis_evaluation)
)

print(
    "Missing values:",
    final_hypothesis_evaluation.isna().sum().sum()
)

print(
    "Duplicate hypotheses:",
    final_hypothesis_evaluation["hypothesis"]
    .duplicated().sum()
)

print(
    "Exploratory hypotheses:",
    (
        final_hypothesis_evaluation["hypothesis_origin"]
        == "Exploratory addition"
    ).sum()
)

print(
    "Causal claims:",
    final_hypothesis_evaluation["causal_claim"].sum()
)

print(
    "\nP25.6.7 - Final hypothesis evaluation completed!"
)


# ============================================================
# P25.7 - Final results export
# ============================================================

# Identify consolidated tables

export_candidates = {
    "P25_Results_Inventory.csv":
        "results_inventory",

    "P25_Model_Structure.csv":
        "comparison_structure",

    "P25_Standardized_Model_Inventory.csv":
        "standardized_model_table",

    "P25_Fixed_Effects_Model_Comparison.csv":
        "fe_reference_table",

    "P25_Fixed_Effects_Selection_Summary.csv":
        "fe_selection_summary",

    "P25_Advanced_Model_Comparison.csv":
        "advanced_model_table",

    "P25_Final_Model_Selection.csv":
        "final_model_selection",

    "P25_Hypothesis_Evidence_Inventory.csv":
        "hypothesis_evidence_inventory",

    "P25_Hypothesis_Evidence_Summary.csv":
        "hypothesis_evidence_summary",

    "P25_Final_Hypothesis_Evaluation.csv":
        "final_hypothesis_evaluation"
}


# Identify robustness DataFrames

for variable_name, table in list(globals().items()):

    if (
        isinstance(table, pd.DataFrame)
        and "robustness" in variable_name.lower()
    ):

        filename = (
            "P25_" + variable_name + ".csv"
        )

        export_candidates[filename] = variable_name


# Validate tables before exporting

export_tables = {}
missing_tables = []

for filename, variable_name in export_candidates.items():

    table = globals().get(variable_name)

    if isinstance(table, pd.DataFrame) and not table.empty:

        export_tables[filename] = table

    else:

        missing_tables.append(variable_name)


# Export consolidated results

export_records = []

print("\nEXPORTING P25 FINAL RESULTS")

for filename, table in export_tables.items():

    output_path = results_folder / filename

    table.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    # Validate exported file

    exported_table = pd.read_csv(output_path)

    assert exported_table.shape == table.shape

    export_records.append({
        "filename": filename,
        "rows": len(table),
        "columns": len(table.columns),
        "verified": True
    })

    print(
        "Exported:", filename,
        "| Rows:", len(table)
    )


# Create export manifest

p25_export_manifest = pd.DataFrame(
    export_records
)

p25_export_manifest.to_csv(
    results_folder / "P25_Export_Manifest.csv",
    index=False,
    encoding="utf-8-sig"
)


# Final export quality control

print("\nFINAL EXPORT QUALITY CONTROL")

print(
    p25_export_manifest.to_string(index=False)
)

print("\nResults folder:", results_folder)

print(
    "Verified data files:",
    len(p25_export_manifest)
)

print("Missing tables:", missing_tables)

print("Export manifest created: True")

if not missing_tables:

    print("\nP25.7 - Final results export completed!")

    print("\nP25 completed successfully!")

else:

    print("\nP25 export requires review.")

    
