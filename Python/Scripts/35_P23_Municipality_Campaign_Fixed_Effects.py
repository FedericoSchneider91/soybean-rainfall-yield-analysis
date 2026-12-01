# ============================================================
# P23 - Municipality and Campaign Fixed Effects
# ============================================================

from pathlib import Path

import pandas as pd
import numpy as np
import statsmodels.formula.api as smf


# ============================================================
# P23.1 - Load validated regression dataset
# ============================================================

python_folder = Path(__file__).resolve().parent.parent

results_folder = python_folder / "Results"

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


# ============================================================
# Define outcomes and rainfall predictors
# ============================================================

outcomes = [
    "yield_anomaly_pct",
    "olympic_yield_anomaly_pct"
]

period_predictors = {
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


# ============================================================
# Regional names
# ============================================================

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


# ============================================================
# Validate regression sample
# ============================================================

required_columns = [
    "municipio_id",
    "campania",
    "region_name"
] + outcomes

for predictors in period_predictors.values():

    required_columns.extend(predictors)

regression_df = df.dropna(
    subset=required_columns
).copy()

assert not regression_df.duplicated(
    subset=["municipio_id", "campania"]
).any(), "Duplicate municipality-campaign records"


# ============================================================
# Panel data coverage
# ============================================================

panel_coverage = regression_df.groupby(
    "municipio_id"
)["campania"].nunique()

print("\nP23 - Dataset loaded successfully")

print("Original observations:", len(df))

print("Regression observations:", len(regression_df))

print(
    "Municipalities:",
    regression_df["municipio_id"].nunique()
)

print(
    "Campaigns:",
    regression_df["campania"].nunique()
)

print(
    "Regions:",
    regression_df["region_name"].nunique()
)

print("\nPANEL DATA COVERAGE")

print("Minimum campaigns:", panel_coverage.min())

print("Maximum campaigns:", panel_coverage.max())

print("Mean campaigns:", round(panel_coverage.mean(), 2))

print(
    "Municipalities with all 10 campaigns:",
    (panel_coverage == 10).sum()
)

print(
    "Municipalities with fewer than 10 campaigns:",
    (panel_coverage < 10).sum()
)

print("\nREGIONAL SAMPLE COVERAGE")

print(
    regression_df.groupby("region_name").agg(
        observations=("municipio_id", "size"),
        municipalities=("municipio_id", "nunique"),
        campaigns=("campania", "nunique")
    ).to_string()
)

print("\nP23 - Dataset preparation completed!")


# ============================================================
# P23.2 - Fixed-effects regression estimation
# ============================================================

# Exclude singleton municipalities from all specifications

municipality_counts = regression_df.groupby(
    "municipio_id"
)["municipio_id"].transform("size")

panel_df = regression_df.loc[
    municipality_counts >= 2
].copy()

print("\nFIXED-EFFECTS REGRESSION SAMPLE")

print("Original observations:", len(regression_df))
print("Regression observations:", len(panel_df))

print(
    "Excluded singleton observations:",
    len(regression_df) - len(panel_df)
)

print(
    "Municipalities:",
    panel_df["municipio_id"].nunique()
)


# ============================================================
# Fixed-effects model definitions
# ============================================================

model_definitions = {
    "P23A": [],
    "P23B": ["C(municipio_id)"],
    "P23C": ["C(campania)"],
    "P23D": ["C(municipio_id)", "C(campania)"]
}

model_results = []
coefficient_results = []


# ============================================================
# Estimate regression models
# ============================================================

for outcome in outcomes:

    for period, predictors in period_predictors.items():

        for model_name, fixed_effects in (
            model_definitions.items()
        ):

            explanatory_terms = predictors + fixed_effects

            formula = (
                outcome
                + " ~ "
                + " + ".join(explanatory_terms)
            )

            model = smf.ols(
                formula=formula,
                data=panel_df
            ).fit(
                cov_type="cluster",
                cov_kwds={
                    "groups": panel_df["municipio_id"],
                    "use_correction": True
                },
                use_t=True
            )

            confidence_intervals = model.conf_int()

            model_results.append({
                "outcome": outcome,
                "period": period,
                "model": model_name,
                "observations": int(model.nobs),
                "municipalities": (
                    panel_df["municipio_id"].nunique()
                ),
                "municipality_FE": (
                    "C(municipio_id)" in fixed_effects
                ),
                "campaign_FE": (
                    "C(campania)" in fixed_effects
                ),
                "R2": model.rsquared,
                "adjusted_R2": model.rsquared_adj,
                "RMSE": np.sqrt(
                    np.mean(model.resid ** 2)
                ),
                "AIC": model.aic,
                "BIC": model.bic
            })

            for variable in predictors:

                coefficient_results.append({
                    "outcome": outcome,
                    "period": period,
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


# ============================================================
# Create results tables
# ============================================================

model_comparison = pd.DataFrame(model_results)

coefficient_table = pd.DataFrame(
    coefficient_results
)

print("\nFIXED-EFFECTS MODEL COMPARISON")

print(
    model_comparison.round(4).to_string(index=False)
)

print(
    "\nTotal models estimated:",
    len(model_comparison)
)


# ============================================================
# Calculate scaled rainfall coefficients
# ============================================================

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

coefficient_table["increment"] = (
    coefficient_table["variable"].map(increments)
)

for column in [
    "coefficient",
    "CI_lower",
    "CI_upper"
]:

    coefficient_table["scaled_" + column] = (
        coefficient_table[column]
        * coefficient_table["increment"]
    )


# ============================================================
# Compare pooled and two-way fixed-effects coefficients
# ============================================================

comparison = coefficient_table[
    coefficient_table["model"].isin(
        ["P23A", "P23D"]
    )
]

display_columns = [
    "outcome",
    "period",
    "model",
    "variable",
    "scaled_coefficient",
    "p_value",
    "scaled_CI_lower",
    "scaled_CI_upper"
]

print("\nPOOLED VS TWO-WAY FIXED EFFECTS")

print(
    comparison[display_columns]
    .round(4)
    .to_string(index=False)
)

print("\nP23 - Regression estimation completed!")



# ============================================================
# P23.4 - Rainfall deficit and distribution interactions
# Municipality and campaign fixed effects
# ============================================================

interaction_df = panel_df.copy()

base_predictors = [
    "C_deficit_mm",
    "C_positive_anomaly_mm",
    "C_longest_dry_spell",
    "C_rainfall_concentration"
]

# Center explanatory variables

for variable in base_predictors:

    interaction_df[variable + "_centered"] = (
        interaction_df[variable]
        - interaction_df[variable].mean()
    )


# ============================================================
# Create interaction terms
# ============================================================

interaction_df["deficit_x_dry_spell"] = (
    interaction_df["C_deficit_mm_centered"]
    * interaction_df["C_longest_dry_spell_centered"]
)

interaction_df["deficit_x_concentration"] = (
    interaction_df["C_deficit_mm_centered"]
    * interaction_df["C_rainfall_concentration_centered"]
)

centered_predictors = [
    variable + "_centered"
    for variable in base_predictors
]

interaction_definitions = {
    "P23E": [],
    "P23F": ["deficit_x_dry_spell"],
    "P23G": ["deficit_x_concentration"],
    "P23H": [
        "deficit_x_dry_spell",
        "deficit_x_concentration"
    ]
}

interaction_model_results = []
interaction_coefficient_results = []
interaction_joint_results = []


# ============================================================
# Estimate fixed-effects interaction models
# ============================================================

for outcome in outcomes:

    for model_name, interaction_terms in (
        interaction_definitions.items()
    ):

        predictors = (
            centered_predictors
            + interaction_terms
        )

        formula = (
            outcome
            + " ~ "
            + " + ".join(predictors)
            + " + C(municipio_id)"
            + " + C(campania)"
        )

        model = smf.ols(
            formula=formula,
            data=interaction_df
        ).fit(
            cov_type="cluster",
            cov_kwds={
                "groups": interaction_df["municipio_id"],
                "use_correction": True
            },
            use_t=True
        )

        confidence_intervals = model.conf_int()

        interaction_model_results.append({
            "outcome": outcome,
            "model": model_name,
            "observations": int(model.nobs),
            "R2": model.rsquared,
            "adjusted_R2": model.rsquared_adj,
            "RMSE": np.sqrt(
                np.mean(model.resid ** 2)
            ),
            "AIC": model.aic,
            "BIC": model.bic
        })

        for variable in predictors:

            interaction_coefficient_results.append({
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

        # Joint significance of both interaction terms

        if model_name == "P23H":

            joint_test = model.f_test(
                "deficit_x_dry_spell = 0, "
                "deficit_x_concentration = 0"
            )

            interaction_joint_results.append({
                "outcome": outcome,
                "model": model_name,
                "F_statistic": float(
                    np.asarray(joint_test.fvalue).item()
                ),
                "p_value": float(
                    np.asarray(joint_test.pvalue).item()
                )
            })


# ============================================================
# Create results tables
# ============================================================

interaction_model_comparison = pd.DataFrame(
    interaction_model_results
)

interaction_coefficient_table = pd.DataFrame(
    interaction_coefficient_results
)

interaction_joint_table = pd.DataFrame(
    interaction_joint_results
)

interaction_only = interaction_coefficient_table[
    interaction_coefficient_table["variable"].isin([
        "deficit_x_dry_spell",
        "deficit_x_concentration"
    ])
].copy()


# ============================================================
# Display results
# ============================================================

print("\nFIXED-EFFECTS INTERACTION MODEL COMPARISON")

print(
    interaction_model_comparison
    .round(4)
    .to_string(index=False)
)

print("\nINTERACTION COEFFICIENTS")

print(
    interaction_only
    .round(6)
    .to_string(index=False)
)

print("\nJOINT INTERACTION SIGNIFICANCE")

print(
    interaction_joint_table
    .round(6)
    .to_string(index=False)
)

print(
    "\nTotal interaction models estimated:",
    len(interaction_model_comparison)
)

print("\nP23 - Fixed-effects interaction analysis completed!")


# ============================================================
# P23.5 - Regional heterogeneity under fixed effects
# ============================================================

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

print("\nREGIONAL HETEROGENEITY UNDER FIXED EFFECTS")

# Define the rainfall indicators for each analytical period

regional_periods = {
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

regional_outcomes = [
    "yield_anomaly_pct",
    "olympic_yield_anomaly_pct"
]

regional_model_results = []
regional_test_results = []
regional_coefficient_results = []

# Use the same sample for all regional models

regional_df = regression_df.copy()

municipality_counts = regional_df.groupby(
    "municipio_id"
)["municipio_id"].transform("size")

regional_df = regional_df.loc[
    municipality_counts > 1
].copy()

regional_df["region_name"] = pd.Categorical(
    regional_df["region_name"],
    categories=[
        "Buenos Aires Norte",
        "Buenos Aires Oeste",
        "Buenos Aires Sudoeste",
        "Cuenca del Salado y Depresión de Laprida",
        "Mar y Sierras"
    ]
)

assert regional_df["region_name"].notna().all()

print("Observations:", len(regional_df))
print(
    "Municipalities:",
    regional_df["municipio_id"].nunique()
)

# ============================================================
# Estimate regional interaction models
# ============================================================

for outcome in regional_outcomes:

    for period, predictors in regional_periods.items():

        model_name = (
            "P23I" if period == "Full cycle"
            else "P23J"
        )

        region_term = (
            "C(region_name, "
            "Treatment(reference='Buenos Aires Norte'))"
        )

        rainfall_terms = " + ".join(predictors)

        interaction_terms = " + ".join(
            f"{variable}:{region_term}"
            for variable in predictors
        )

        formula = (
            f"{outcome} ~ "
            f"{rainfall_terms} + "
            f"{interaction_terms} + "
            "C(municipio_id) + C(campania)"
        )

        model = smf.ols(
            formula=formula,
            data=regional_df,
            missing="raise"
        ).fit(
            cov_type="cluster",
            cov_kwds={
                "groups": regional_df["municipio_id"]
            },
            use_t=True
        )

        # Store model performance

        regional_model_results.append({
            "outcome": outcome,
            "period": period,
            "model": model_name,
            "observations": int(model.nobs),
            "R2": model.rsquared,
            "adjusted_R2": model.rsquared_adj,
            "RMSE": np.sqrt(
                np.mean(model.resid ** 2)
            ),
            "AIC": model.aic,
            "BIC": model.bic
        })

        parameter_names = list(model.params.index)

        # Identify regional interaction coefficients

        interaction_names = [
            name for name in parameter_names
            if ":" in name
            and "region_name" in name
        ]

        assert len(interaction_names) == 16

        # Store individual rainfall coefficients

        confidence_intervals = model.conf_int()

        for variable in predictors + interaction_names:

            regional_coefficient_results.append({
                "outcome": outcome,
                "period": period,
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

        # Test all interactions jointly and each
        # rainfall indicator separately

        test_groups = {
            "All rainfall indicators": interaction_names
        }

        for variable in predictors:

            test_groups[variable] = [
                name for name in interaction_names
                if variable in name.split(":")
            ]

        for indicator, terms in test_groups.items():

            expected_terms = (
                16 if indicator == "All rainfall indicators"
                else 4
            )

            assert len(terms) == expected_terms

            restriction_matrix = np.zeros(
                (len(terms), len(parameter_names))
            )

            for row, term in enumerate(terms):

                column = parameter_names.index(term)

                restriction_matrix[row, column] = 1

            joint_test = model.f_test(
                restriction_matrix
            )

            regional_test_results.append({
                "outcome": outcome,
                "period": period,
                "model": model_name,
                "indicator": indicator,
                "terms_tested": len(terms),
                "F_statistic": float(
                    np.asarray(
                        joint_test.fvalue
                    ).item()
                ),
                "p_value": float(
                    np.asarray(
                        joint_test.pvalue
                    ).item()
                )
            })

# ============================================================
# Create results tables
# ============================================================

fe_regional_model_comparison = pd.DataFrame(
    regional_model_results
)

fe_regional_heterogeneity_tests = pd.DataFrame(
    regional_test_results
)

fe_regional_coefficients = pd.DataFrame(
    regional_coefficient_results
)

# ============================================================
# Display results
# ============================================================

print("\nFIXED-EFFECTS REGIONAL MODEL COMPARISON")

print(
    fe_regional_model_comparison
    .round(4)
    .to_string(index=False)
)

print("\nFIXED-EFFECTS REGIONAL HETEROGENEITY TESTS")

print(
    fe_regional_heterogeneity_tests
    .round(6)
    .to_string(index=False)
)

print(
    "\nTotal regional models estimated:",
    len(fe_regional_model_comparison)
)

print(
    "Total regional heterogeneity tests:",
    len(fe_regional_heterogeneity_tests)
)

print(
    "\nP23.5 - Regional heterogeneity "
    "under fixed effects completed!"
)


# ============================================================
# P23.6 - Export fixed-effects results
# ============================================================

from pathlib import Path

results_folder = (
    Path(__file__).resolve().parent.parent / "Results"
)

results_folder.mkdir(
    parents=True,
    exist_ok=True
)

export_tables = {
    "P23_Fixed_Effects_Model_Comparison.csv":
        model_comparison,

    "P23_Fixed_Effects_Coefficients.csv":
        coefficient_table,

    "P23_Interaction_Model_Comparison.csv":
        interaction_model_comparison,

    "P23_Interaction_Coefficients.csv":
        interaction_only,

    "P23_Joint_Interaction_Tests.csv":
        interaction_joint_table,

    "P23_Regional_Model_Comparison.csv":
        fe_regional_model_comparison,

    "P23_Regional_Heterogeneity_Tests.csv":
        fe_regional_heterogeneity_tests,

    "P23_Regional_Coefficients.csv":
        fe_regional_coefficients
}

print("\nEXPORTING P23 RESULTS")

for filename, table in export_tables.items():

    output_path = results_folder / filename

    table.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print("Exported:", filename)

print("\nResults folder:", results_folder)
print("Files exported:", len(export_tables))

print("\nP23 completed successfully!")


