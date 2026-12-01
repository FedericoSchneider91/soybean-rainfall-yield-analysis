# P09 - Linear Regression: Longest Dry Spell
# Rainfall Variability and First-Season Soybean Yield
# Buenos Aires Province, 2010/11-2019/20

import sqlite3
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm


# STEP 1 - Define project paths

project_folder = Path(__file__).resolve().parents[2]

database_path = (
    project_folder
    / "SQL Queries"
    / "Rainfall & Soybean Yield in Buenos Aires 2010-2020.db"
)

figures_folder = project_folder / "Python" / "Figures"
results_folder = project_folder / "Python" / "Results"

figures_folder.mkdir(parents=True, exist_ok=True)
results_folder.mkdir(parents=True, exist_ok=True)


# STEP 2 - Load the analytical dataset

with sqlite3.connect(
    database_path.as_uri() + "?mode=ro",
    uri=True
) as conn:

    df = pd.read_sql_query(
        """
        SELECT
            municipio_id,
            municipio_nombre,
            campania,
            yield_anomaly_pct,
            growing_season_longest_dry_spell,
            D_longest_dry_spell
        FROM statistical_analysis
        """,
        conn
    )


# STEP 3 - Define regression models

models = [
    {
        "model": "P09A",
        "variable": "growing_season_longest_dry_spell",
        "title": "Ciclo completo"
    },
    {
        "model": "P09B",
        "variable": "D_longest_dry_spell",
        "title": "Periodo D"
    }
]

results = []


# STEP 4 - Run each regression model

for specification in models:

    model_name = specification["model"]
    variable = specification["variable"]
    title = specification["title"]

    model_df = df[
        [
            "municipio_id",
            variable,
            "yield_anomaly_pct"
        ]
    ].dropna().copy()

    X = model_df[[variable]]
    X = sm.add_constant(X)

    y = model_df["yield_anomaly_pct"]

    model = sm.OLS(y, X).fit(
        cov_type="cluster",
        cov_kwds={
            "groups": model_df["municipio_id"]
        }
    )


    # STEP 5 - Extract regression statistics

    intercept = model.params["const"]
    slope = model.params[variable]

    r_squared = model.rsquared
    adjusted_r_squared = model.rsquared_adj

    p_value = model.pvalues[variable]

    confidence_interval = model.conf_int().loc[variable]

    ci_lower = confidence_interval.iloc[0]
    ci_upper = confidence_interval.iloc[1]

    observations = len(model_df)


    # STEP 6 - Display model results

    print("\n" + "=" * 60)
    print(model_name)
    print(title)
    print("=" * 60)

    print(model.summary())

    print("\nMODEL INTERPRETATION")

    print(f"Observations: {observations}")
    print(f"Intercept: {intercept:.4f}")
    print(f"Slope per dry day: {slope:.4f}")
    print(f"R-squared: {r_squared:.4f}")
    print(f"P-value: {p_value:.6g}")

    for days in [1, 3, 5, 7]:

        change = slope * days

        print(
            f"Additional {days} dry day(s): "
            f"{change:.2f} percentage points"
        )


    # STEP 7 - Generate regression line

    x_line = np.linspace(
        model_df[variable].min(),
        model_df[variable].max(),
        200
    )

    y_line = intercept + slope * x_line


    # STEP 8 - Create regression figure

    plt.figure(figsize=(10, 6))

    plt.scatter(
        model_df[variable],
        model_df["yield_anomaly_pct"],
        alpha=0.45
    )

    plt.plot(
        x_line,
        y_line,
        color="red",
        linewidth=2.5,
        label="Regresion lineal"
    )

    plt.axhline(
        y=0,
        color="gray",
        linestyle="--"
    )

    plt.title(
        f"Periodo seco maximo y rendimiento\n"
        f"{title}\n"
        f"R² = {r_squared:.4f} | n = {observations}"
    )

    plt.xlabel("Dias consecutivos secos")
    plt.ylabel("Anomalia de rendimiento (%)")

    plt.grid(alpha=0.2)
    plt.legend()
    plt.tight_layout()

    figure_path = (
        figures_folder
        / f"{model_name}_Longest_Dry_Spell.png"
    )

    plt.savefig(figure_path, dpi=300)
    plt.close()

    print(f"\nFigure saved: {figure_path.name}")


    # STEP 9 - Save detailed regression results

    with open(
        results_folder / f"{model_name}_Regression_Results.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(model.summary().as_text())


    # STEP 10 - Store model comparison statistics

    results.append({
        "model": model_name,
        "observations": observations,
        "intercept": intercept,
        "slope_per_day": slope,
        "r_squared": r_squared,
        "adjusted_r_squared": adjusted_r_squared,
        "p_value": p_value,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper,
        "change_per_1_day": slope,
        "change_per_3_days": slope * 3,
        "change_per_5_days": slope * 5,
        "change_per_7_days": slope * 7
    })


# STEP 11 - Compare regression models

results_df = pd.DataFrame(results)

print("\nMODEL COMPARISON")

print(
    results_df.round(4).to_string(index=False)
)

results_df.to_csv(
    results_folder / "P09_Dry_Spell_Model_Comparison.csv",
    index=False
)

print("\nP09 completed successfully!")

# RESULTS AND INTERPRETATION
#
# P09A - Full growing cycle:
# Observations: 878
# Slope per dry day: -1.1346 percentage points
# R-squared: 0.0446
# 95% confidence interval: [-1.4551, -0.8142]
#
# P09B - Critical period D:
# Observations: 878
# Slope per dry day: -0.9663 percentage points
# R-squared: 0.0337
# 95% confidence interval: [-1.2140, -0.7186]
#
# Both models show statistically significant
# negative associations between longest dry
# spell duration and soybean yield anomaly.
#
# The full-cycle model presents a steeper
# negative slope and greater explanatory power.
#
# These results motivate further investigation
# of rainfall consistency throughout the
# entire growing cycle.
#
# However, the difference between coefficients
# has not been formally tested.
#
# The models do not control for total rainfall,
# period duration or other explanatory variables.
#
# Multiple regression is required to evaluate
# the independent association of dry spell
# duration with soybean yield performance.
#
# Municipality-clustered standard errors
# were used in both models.


