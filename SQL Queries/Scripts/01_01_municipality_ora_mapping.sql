CREATE TABLE IF NOT EXISTS municipality_ora_mapping (
    municipio_id TEXT PRIMARY KEY,
    municipio_nombre TEXT NOT NULL,
    ora_zone TEXT,
    assignment_status TEXT
);