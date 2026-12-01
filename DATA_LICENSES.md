Data Licensing and Attribution

1. Project Ownership

Copyright © 2026 Federico Schneider.

The original SQL queries, Python scripts and statistical implementation developed for this project are released under the MIT License.

Original project documentation and original Power BI report content are released under the Creative Commons Attribution 4.0 International License (CC BY 4.0).

Third-party materials remain subject to their respective licensing conditions.

2. Agricultural Data — SAGyP

Provider: Secretaría de Agricultura, Ganadería y Pesca, Argentina.

Dataset: Estimaciones Agrícolas.

License: Creative Commons Attribution 4.0 International (CC BY 4.0).

Source: https://datos.gob.ar/dataset/agroindustria-estimaciones-agricolas

The original data were filtered, cleaned, transformed and aggregated to construct agricultural performance indicators and historical yield benchmarks.

3. Rainfall Data — NASA POWER

Provider: NASA Langley Research Center, POWER Project.

Source: https://power.larc.nasa.gov/

API: Daily Point API.

Parameter: PRECTOTCORR.

Community: Agriculture (AG).

Rainfall data were processed to construct historical rainfall benchmarks, seasonal anomalies, rainfall distribution indicators and agricultural stage-specific rainfall indicators.

The project acknowledges NASA POWER as the original climate data provider. Use and redistribution remain subject to NASA POWER's applicable data usage and acknowledgement guidance.

Reference guide: https://power.larc.nasa.gov/docs/references/

4. Geographical Coordinates and Boundaries

Providers: Georef and Instituto Geográfico Nacional (IGN), Argentina.

Source: https://www.argentina.gob.ar/georef

License: Creative Commons Attribution 4.0 International (CC BY 4.0), under Georef's published licensing terms.

Municipality centroid coordinates were used to retrieve location-specific rainfall data.

Geographical boundaries were filtered to Buenos Aires Province and converted from GeoJSON to TopoJSON for Power BI visualization.

The original geographical providers are acknowledged, and the transformed files retain the applicable source licensing requirements.

5. Agricultural Calendars — ORA

Institution: Oficina de Riesgo Agropecuario (ORA), Argentina.

Publication: Mapas de riesgo de déficit y excesos hídricos para cultivos en Argentina.

Methodological reference: Figure 47, page 46.

The publication was used to establish regional first-season soybean phenological calendars and critical periods of water sensitivity.

The original publication remains subject to the rights of its respective copyright holders.

6. Regional Classification — INTA, SENASA and Ministerio de Agroindustria

Publication: Caracterización de la Producción Bovina.

Publication date: December 2015.

The publication was used as a reference for municipality-level productive regional classifications.

The project author manually validated the geographical correspondence between these productive regions and the ORA phenological zones.

The resulting municipality-to-calendar mapping is a project-specific analytical classification and does not represent an official ORA municipality-level classification.

7. Derived Data and Analytical Outputs

Project-derived assets include:

Cleaned and integrated agricultural and rainfall datasets.

Historical rainfall and yield benchmarks.

Agricultural calendars and municipality-to-region mappings.

SQLite database tables and analytical views.

Statistical and regression outputs.

Power BI visualizations and analytical reports.

The licensing of original project contributions does not supersede the applicable licensing conditions of underlying third-party data.

8. License References

MIT License: https://opensource.org/license/mit

Creative Commons Attribution 4.0: https://creativecommons.org/licenses/by/4.0/

9. Additional Documentation

See the project Source Register for detailed source provenance, data transformations, methodological references and verification records.

This project is an independent analytical portfolio project and is not affiliated with or endorsed by the institutions providing the original data.