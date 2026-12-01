-- validate_longest_dry_spell_view.sql
-- Project: Rainfall & Soybean Yield in Buenos Aires
-- Objective: Validate the permanent longest dry spell view.

SELECT

    COUNT(*) AS total_records,

    COUNT(DISTINCT municipio_id)
        AS unique_municipalities,

    COUNT(DISTINCT campania)
        AS unique_campaigns,

    COUNT(DISTINCT municipio_id || '|' || campania)
        AS unique_municipality_campaigns,

    COUNT(growing_season_longest_dry_spell)
        AS valid_growing_season_records,

    COUNT(D_longest_dry_spell)
        AS valid_D_records,

    COUNT(E_longest_dry_spell)
        AS valid_E_records

FROM vw_longest_dry_spell;