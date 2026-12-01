-- Export the final validated regression dataset for Power BI
-- Revised P18 rainfall methodology

SELECT *
FROM vw_non_overlapping_regression_dataset
ORDER BY municipio_id, campania;