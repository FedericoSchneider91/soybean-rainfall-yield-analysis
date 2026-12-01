# Rainfall Variability and First-Season Soybean Yield Performance

**Buenos Aires Province, Argentina | 2010/11–2019/20**

An end-to-end data analytics portfolio project investigating how rainfall quantity, distribution and timing are associated with first-season soybean yield performance.

**Tools:** SQLite · SQL · Python · Power BI · Power Query · Excel

## Project at a glance

| Indicator | Scope |
|---|---:|
| Municipality–campaign observations | 878 |
| Municipalities | 96 |
| Agricultural regions | 5 |
| Campaigns | 10 |
| Historical rainfall benchmark | 28 seasons |

## Research questions

- How are rainfall deficits and above-average rainfall associated with soybean yield anomalies?
- Does rainfall distribution provide explanatory information beyond rainfall quantity?
- Do rainfall–yield associations differ across crop stages and agricultural regions?
- How sensitive are the findings to alternative yield benchmarks, model specifications and influential observations?

## Key findings

| Finding | Evidence |
|---|---|
| Full-cycle rainfall deficit | Pearson r = −0.451; the fixed-effects model estimates a 6.34 percentage-point lower yield anomaly per additional 100 mm of deficit (95% CI: −8.85 to −3.84 pp). |
| Rainfall distribution | A 0.05 increase in full-cycle rainfall concentration is associated with a 12.28 pp lower yield anomaly in the fixed-effects model; this result is sensitive to robustness checks. |
| Rainfall timing | Estimated yield anomaly changes per additional 50 mm of deficit are −3.96 pp in N, −5.34 pp in D and −9.63 pp in E. These estimates do not establish statistically distinct stage effects. |
| Regional heterogeneity | Joint tests support differences in rainfall–yield associations across regions. |
| Distribution as mitigation | Exploratory comparisons are mixed; independent mitigation of rainfall deficit is not established. |

The strongest and most robust finding is the negative association between full-cycle rainfall deficit and soybean yield performance. These are observational associations, not causal effects.

## Automated climate data acquisition

Developed a Python pipeline using the NASA POWER REST API and municipality centroid coordinates to retrieve daily corrected precipitation (PRECTOTCORR) for 135 municipalities across two download windows: 1981–2009 and 2010–2020.

The pipeline validates date coverage and rainfall values, checks existing CSV files before downloading again, handles failed requests with retry logic, and records download outcomes and request URLs in logs. Validated data are exported to CSV for subsequent consolidation and SQLite integration.

Key acquisition scripts:

- [Historical rainfall download](Python/Scripts/01_02_download_all_municipalities.py)
- [Study-period rainfall download](Python/Scripts/05_06_download_study_period_rainfall.py)

The acquisition coverage of 135 municipalities is distinct from the final analytical sample of 96 municipalities.

## Analytical workflow

```mermaid
flowchart TD
    A[Source data: SAGyP, NASA POWER, ORA] --> B[Python: acquisition and validation]
    B --> C[SQLite: integration, indicators and quality controls]
    C --> D[Python: statistical analysis and robustness]
    C --> E[Power BI: interactive reporting]
    D --> E
```

## Data and methodology

Agricultural production, harvested area and planted area come from [SAGyP Estimaciones Agrícolas](https://datosestimaciones.magyp.gob.ar/). Daily precipitation comes from [NASA POWER](https://power.larc.nasa.gov/) (PRECTOTCORR). Crop-stage calendars are based on ORA water-deficit and excess-risk reference periods, with a researcher-derived municipality-to-region mapping.

1. **Data acquisition and cleaning:** integrate agricultural records, municipality coordinates, daily precipitation and regional calendars.
2. **SQL transformation:** calculate rainfall benchmarks (1981/82–2008/09), signed anomalies, deficits, positive anomalies, longest dry spells, maximum five-day rainfall and rainfall concentration. Separate the full cycle into non-overlapping N, D and E periods.
3. **Yield benchmarking:** calculate actual yield and compare it with the preceding five-campaign mean and Olympic mean (excluding the highest and lowest values).
4. **Statistical analysis:** descriptive statistics, correlations, asymmetric and multiple regressions, nonlinear specifications, regional models and municipality/campaign fixed effects.
5. **Validation:** key uniqueness, completeness, calendar consistency, alternative benchmarks, outlier and campaign-exclusion sensitivity.
6. **Reporting:** communicate results and limitations through an interactive Power BI report and technical documentation.

## Power BI report

**Interactive report:** [Download the Power BI Desktop file (.pbix)](Power%20BI/Reports/Rainfall_and_Soybean_Yield_Buenos_Aires.pbix)

The report contains six analytical pages covering agricultural trends, regional differences, rainfall quantity, rainfall distribution and statistical robustness.

### 01 | Executive Summary

An overview of the research objective, analytical scope, principal findings and regional differences.

![Executive Summary](Power%20BI/Assets/01_Executive_Summary.png)

<details>
<summary><b>Explore the remaining five dashboard pages</b></summary>

### 02 | Agricultural and Rainfall Trends

Historical soybean production, actual and expected yields, planted and harvested areas, and rainfall anomalies across ten agricultural campaigns.

![Agricultural and Rainfall Trends](Power%20BI/Assets/02_Agricultural_and_Rainfall_Trends.png)

### 03 | Geographical and Regional Differences

Municipality-level spatial patterns and regional differences in rainfall–yield associations, including regression estimates and 95% confidence intervals.

![Geographical and Regional Differences](Power%20BI/Assets/03_Geographical_and_Regional_Differences.png)

### 04 | Rainfall Deficit and Yield

Relationships between full-cycle and critical-period rainfall deficits and soybean yield performance.

![Rainfall Deficit and Yield](Power%20BI/Assets/04_Rainfall_Deficit_and_Yield.png)

### 05 | Rainfall Distribution and Yield

Analysis of rainfall concentration and consecutive dry days, including fixed-effects regression estimates.

![Rainfall Distribution and Yield](Power%20BI/Assets/05_Rainfall_Distribution_and_Yield.png)

### 06 | Statistical Evidence and Robustness

Research hypothesis evaluation, statistical robustness classification, sensitivity analysis and study limitations.

![Statistical Evidence and Robustness](Power%20BI/Assets/06_Statistical_Evidence_and_Robustness.png)

</details>

Municipality, region and campaign filters support interactive exploration in Power BI Desktop. Saved regression estimates are not dynamically refitted by slicers.

The images above are static previews. To explore the interactive report, download the `.pbix` file and follow the Power BI setup instructions in the Reproduction section.

## Project structure

```text
soybean-rainfall-yield-analysis/
├── Coordenadas.zip     Municipality coordinates and map boundaries
├── Data/               Agricultural source data
├── docs/               Research and technical documentation
├── Power BI/
│   ├── Assets/         Dashboard previews and report assets
│   ├── Data/           Analytical CSV exports
│   └── Reports/        Final Power BI report
├── Python/             Data preparation, statistical models and outputs
├── SQL Queries/        SQLite transformations and quality controls
├── .gitattributes
├── .gitignore
├── DATA_LICENSES.md
├── LICENSE
├── README.md
└── requirements.txt
```

### Documentation

- [Final Project](docs/1.2_Final_Project.docx)
- [Final Methodology and Findings](docs/3.0_Final_Methodology_and_Findings.docx)
- [Source Register](docs/Source_Register.docx)
- [Data Dictionary](docs/Data_Dictionary.xlsx)

## Reproduction

### Python and SQLite

From the repository root, install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

Prepare the required agricultural, coordinate, climate and calendar inputs as described in the technical documentation.

Run the relevant Python acquisition and preparation scripts, execute the numbered SQLite transformations in dependency order, and run the final QC scripts. Then run the statistical analysis scripts and prepare the analytical CSV exports for Power BI.

Some scripts may require local path configuration. A clean-environment end-to-end rerun has not yet been verified.

### Power BI setup

1. Download or clone the repository, keeping the `Power BI/Data/` folder and its eight source CSV files together.
2. Open `Power BI/Reports/Rainfall_and_Soybean_Yield_Buenos_Aires.pbix` in Power BI Desktop.
3. Select **Home → Transform data**.
4. Select the `DataFolderPath` parameter in Power Query and replace its current value with the absolute path to your local `Power BI/Data` folder (without a trailing separator).
5. Select **Close & Apply**, then **Refresh** in Power BI Desktop.
6. Confirm that the refresh completes without errors and that the Executive Summary displays 878 observations, 96 municipalities, five regions and ten campaigns. Save the report locally.

The report was tested in a separate local folder by changing the parameter, refreshing, temporarily removing the source folder to confirm missing-source detection, and restoring it to confirm refresh recovery.

This validates local report portability, not a complete independent reproduction of the analytical pipeline.

## Limitations

Municipality-level aggregation, rounded agricultural yields, centroid-based precipitation, representative crop calendars, omitted temperature, evapotranspiration, soil moisture and management variables, and the short unbalanced panel constrain interpretation.

Rainfall deficit is not equivalent to soil-water deficit.

Source provenance, approved agricultural calendar references, manual regional validation and historical dataset version limitations are documented in the [Source Register](docs/Source_Register.docx).

## Skills demonstrated

- **Data acquisition and automation:** REST API integration, automated data acquisition, download validation, retry logic and logging.
- **SQL and databases:** relational data modeling, joins, window functions, data transformation and quality controls.
- **Python:** data cleaning, feature engineering, exploratory data analysis and statistical modeling.
- **Statistics:** correlation analysis, multiple regression, nonlinear specifications, fixed-effects models and robustness testing.
- **Business intelligence:** Power BI, Power Query, interactive dashboards, geographical visualization and data storytelling.
- **Documentation:** research design, methodology, source traceability, data dictionaries and reproduction instructions.

## Licensing and Data Attribution

### Original Project Contributions

- Original SQL queries, Python scripts and statistical implementations are released under the [MIT License](LICENSE).
- Original project documentation and Power BI report content are released under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/).

### Data Sources and Institutional Acknowledgements

| Provider | Contribution |
|---|---|
| SAGyP | Agricultural production and yield estimates |
| NASA POWER | Daily precipitation data |
| Georef | Municipality centroid coordinates |
| Instituto Geográfico Nacional (IGN) | Geographical boundaries |
| Oficina de Riesgo Agropecuario (ORA) | Regional soybean phenological calendars and critical periods |
| Ministerio de Agroindustria, INTA and SENASA | Productive regional classification |

The geographical correspondence between ORA phenological zones and the productive regions identified in *Caracterización de la Producción Bovina* (2015) was manually validated by the project author.

The resulting regional mapping represents a project-specific analytical classification.

Third-party datasets and institutional materials remain subject to their respective licensing conditions.

For detailed licensing information, source acknowledgements and data transformations, see:

- [Data Licensing and Attribution](DATA_LICENSES.md)
- [MIT License](LICENSE)
- [Source Register](docs/Source_Register.docx)

This project is an independent data analytics portfolio project and is not affiliated with or endorsed by the original data providers.

Copyright © 2026 Federico Schneider.