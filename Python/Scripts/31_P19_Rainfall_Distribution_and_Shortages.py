# P19 - Rainfall distribution and seasonal rainfall shortages
# First-season soybean - Buenos Aires Province
# Campaigns: 2010/11 to 2019/20
# Hypothesis H3a

from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# STEP 1 - Load the validated dataset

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

print("\nP19 - Dataset loaded successfully")

print("Observations:", len(df))
print("Variables:", len(df.columns))
print("Municipalities:", df["municipio_id"].nunique())
print("Campaigns:", df["campania"].nunique())

# STEP 2 - Analyse rainfall indicator distributions

rainfall_variables = [
    "C_anomaly_pct",
    "C_deficit_mm",
    "C_positive_anomaly_mm",
    "C_longest_dry_spell",
    "C_rainfall_concentration",
    "N_anomaly_pct",
    "N_longest_dry_spell",
    "N_rainfall_concentration",
    "D_anomaly_pct",
    "D_longest_dry_spell",
    "D_rainfall_concentration"
]

descriptive_statistics = (
    df[rainfall_variables]
    .describe(
        percentiles=[0.10, 0.25, 0.50, 0.75, 0.90]
    )
    .transpose()
)

print("\nRAINFALL INDICATOR DISTRIBUTIONS")

print(
    descriptive_statistics.round(4).to_string()
)

print("\nMISSING VALUES")

print(
    df[rainfall_variables].isna().sum().to_string())


# STEP 3 - Classify rainfall conditions

concentration_threshold = (
    df["C_rainfall_concentration"].median()
)

print("\nCLASSIFICATION THRESHOLDS")

print(
    "Rainfall anomaly threshold (%):", 0
)

print(
    "Rainfall concentration median:",
    round(concentration_threshold, 6)
)

valid = (
    df["C_anomaly_pct"].notna()
    & df["C_rainfall_concentration"].notna()
)

conditions = [

    valid
    & (df["C_anomaly_pct"] < 0)
    & (
        df["C_rainfall_concentration"]
        < concentration_threshold
    ),

    valid
    & (df["C_anomaly_pct"] < 0)
    & (
        df["C_rainfall_concentration"]
        >= concentration_threshold
    ),

    valid
    & (df["C_anomaly_pct"] >= 0)
    & (
        df["C_rainfall_concentration"]
        < concentration_threshold
    ),

    valid
    & (df["C_anomaly_pct"] >= 0)
    & (
        df["C_rainfall_concentration"]
        >= concentration_threshold
    )
]

group_names = [
    "A - Below average / Lower concentration",
    "B - Below average / Higher concentration",
    "C - At or above average / Lower concentration",
    "D - At or above average / Higher concentration"
]

df["rainfall_group"] = np.select(
    conditions,
    group_names,
    default="Unclassified"
)

print("\nRAINFALL GROUP COUNTS")

print(
    df["rainfall_group"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\nP19 - Initial classification completed!")

    
# STEP 4 - Compare rainfall groups

group_summary = (
    df.groupby("rainfall_group")
    .agg(
        observations=("municipio_id", "size"),

        municipalities=("municipio_id", "nunique"),

        mean_yield_anomaly=(
            "yield_anomaly_pct", "mean"
        ),

        median_yield_anomaly=(
            "yield_anomaly_pct", "median"
        ),

        std_yield_anomaly=(
            "yield_anomaly_pct", "std"
        ),

        mean_olympic_anomaly=(
            "olympic_yield_anomaly_pct", "mean"
        ),

        negative_yield_share_pct=(
            "yield_anomaly_pct",
            lambda x: 100 * (x.dropna() < 0).mean()
        ),

        mean_actual_yield=(
            "actual_yield_kg_ha", "mean"
        ),

        mean_seasonal_anomaly_pct=(
            "C_anomaly_pct", "mean"
        ),

        mean_seasonal_deficit_mm=(
            "C_deficit_mm", "mean"
        ),

        mean_seasonal_concentration=(
            "C_rainfall_concentration", "mean"
        ),

        mean_seasonal_dry_spell=(
            "C_longest_dry_spell", "mean"
        ),

        mean_D_anomaly_pct=(
            "D_anomaly_pct", "mean"
        ),

        mean_D_dry_spell=(
            "D_longest_dry_spell", "mean"
        ),

        mean_D_concentration=(
            "D_rainfall_concentration", "mean"
        ),

        mean_N_dry_spell=(
            "N_longest_dry_spell", "mean"
        ),

        mean_N_concentration=(
            "N_rainfall_concentration", "mean"
        ),

        mean_harvested_area_ratio=(
            "harvested_area_ratio_pct", "mean"
        ),

        mean_production_per_planted_ha=(
            "production_per_planted_ha", "mean"
        )
    )
)

# Use short group names for console display

group_summary.index = (
    group_summary.index.str.split(" - ").str[0]
)

print("\nRAINFALL GROUP COMPARISON")

print(
    group_summary.transpose()
    .round(4)
    .to_string()
)

# STEP 5 - Compare below-average rainfall groups

comparison_AB = pd.DataFrame({

    "Group_A": group_summary.loc["A"],

    "Group_B": group_summary.loc["B"]

})

comparison_AB["Difference_A_minus_B"] = (
    comparison_AB["Group_A"]
    - comparison_AB["Group_B"]
)

print("\nGROUP A VS GROUP B")

print(
    comparison_AB.round(4).to_string()
)


# Export descriptive results

group_summary.to_csv(
    results_folder / "P19_Rainfall_Group_Summary.csv"
)

comparison_AB.to_csv(
    results_folder / "P19_Group_A_vs_B.csv"
)

print("\nP19 - Descriptive comparison completed!")

# STEP 6 - Compare rainfall distribution
# within similar seasonal rainfall shortages

df_shortage = df.loc[
    df["C_anomaly_pct"] < 0
].copy()

df_shortage["deficit_category"] = pd.cut(
    df_shortage["C_anomaly_pct"],
    bins=[-np.inf, -40, -30, -20, -10, 0],
    labels=[
        "Very severe",
        "Severe",
        "Substantial",
        "Moderate",
        "Mild"
    ]
)

df_shortage["distribution_group"] = (
    df_shortage["rainfall_group"]
    .str.split(" - ")
    .str[0]
)

stratified_summary = (
    df_shortage.groupby(
        ["deficit_category", "distribution_group"],
        observed=True
    )
    .agg(
        observations=("municipio_id", "size"),

        mean_yield_anomaly=(
            "yield_anomaly_pct", "mean"
        ),

        median_yield_anomaly=(
            "yield_anomaly_pct", "median"
        ),

        mean_olympic_anomaly=(
            "olympic_yield_anomaly_pct", "mean"
        ),

        mean_seasonal_anomaly=(
            "C_anomaly_pct", "mean"
        ),

        mean_seasonal_deficit=(
            "C_deficit_mm", "mean"
        ),

        mean_concentration=(
            "C_rainfall_concentration", "mean"
        ),

        mean_dry_spell=(
            "C_longest_dry_spell", "mean"
        ),

        mean_D_anomaly=(
            "D_anomaly_pct", "mean"
        ),

        mean_D_dry_spell=(
            "D_longest_dry_spell", "mean"
        ),

        mean_N_dry_spell=(
            "N_longest_dry_spell", "mean"
        )
    )
)

print("\nSTRATIFIED RAINFALL COMPARISON")

for category in [
    "Mild",
    "Moderate",
    "Substantial",
    "Severe",
    "Very severe"
]:

    print(f"\n{category.upper()} SHORTAGE")

    if category in stratified_summary.index.get_level_values(0):

        category_results = stratified_summary.loc[
            category
        ].transpose()

        if {"A", "B"}.issubset(category_results.columns):

            category_results["A_minus_B"] = (
                category_results["A"]
                - category_results["B"]
            )

        print(
            category_results.round(4).to_string()
        )

# Export results

stratified_summary.to_csv(
    results_folder
    / "P19_Stratified_Rainfall_Comparison.csv"
)

print("\nP19 - Stratified comparison completed!")

# STEP 7 - Combined rainfall distribution profiles

concentration_threshold = (
    df["C_rainfall_concentration"].median()
)

dry_spell_threshold = (
    df["C_longest_dry_spell"].median()
)

low_concentration = (
    df["C_rainfall_concentration"]
    <= concentration_threshold
)

short_dry_spell = (
    df["C_longest_dry_spell"]
    <= dry_spell_threshold
)

conditions = [
    low_concentration & short_dry_spell,

    ~low_concentration & short_dry_spell,

    low_concentration & ~short_dry_spell,

    ~low_concentration & ~short_dry_spell
]

profiles = [
    "Consistent",
    "Concentration-dominated",
    "Dry-spell-dominated",
    "Inconsistent"
]

df["distribution_profile"] = np.select(
    conditions,
    profiles,
    default="Unclassified"
)

print("\nCOMBINED DISTRIBUTION THRESHOLDS")

print(
    "Concentration median:",
    round(concentration_threshold, 6)
)

print(
    "Longest dry spell median:",
    dry_spell_threshold
)

print("\nDISTRIBUTION PROFILE COUNTS")

print(
    df["distribution_profile"].value_counts()
)

# Restrict the comparison to rainfall shortages

df_shortage = df.loc[
    df["C_anomaly_pct"] < 0
].copy()

profile_summary = (
    df_shortage.groupby("distribution_profile")
    .agg(
        observations=("municipio_id", "size"),

        mean_yield_anomaly=(
            "yield_anomaly_pct", "mean"
        ),

        median_yield_anomaly=(
            "yield_anomaly_pct", "median"
        ),

        mean_olympic_anomaly=(
            "olympic_yield_anomaly_pct", "mean"
        ),

        mean_seasonal_anomaly=(
            "C_anomaly_pct", "mean"
        ),

        mean_seasonal_deficit=(
            "C_deficit_mm", "mean"
        ),

        mean_concentration=(
            "C_rainfall_concentration", "mean"
        ),

        mean_dry_spell=(
            "C_longest_dry_spell", "mean"
        ),

        mean_D_anomaly=(
            "D_anomaly_pct", "mean"
        ),

        mean_D_dry_spell=(
            "D_longest_dry_spell", "mean"
        ),

        mean_N_dry_spell=(
            "N_longest_dry_spell", "mean"
        ),

        mean_N_concentration=(
            "N_rainfall_concentration", "mean"
        )
    )
)

print("\nDISTRIBUTION PROFILES UNDER RAINFALL SHORTAGES")

print(
    profile_summary.transpose()
    .round(4)
    .to_string()
)

profile_summary.to_csv(
    results_folder
    / "P19_Combined_Distribution_Profiles.csv"
)

print("\nP19 - Combined distribution analysis completed!")

