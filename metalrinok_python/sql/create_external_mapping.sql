-- Create table for external to internal product mapping
-- This table maps external products (id_prod >= 9100) to internal products (id_prod < 9100)

CREATE TABLE IF NOT EXISTS external_mapping (
  ext_id_prod INT NOT NULL,
  int_id_prod INT NOT NULL,
  note VARCHAR(255),
  PRIMARY KEY (ext_id_prod, int_id_prod)
);

-- Insert mappings:
-- HRC (9103) -> Лист тонкий (0)
-- Rebar (9102) -> Рулоны (2)
-- PPI (9101) -> Лист тонкий (0)
INSERT INTO external_mapping (ext_id_prod, int_id_prod, note) VALUES
(9103, 0, 'HRC ↔ Лист тонкий (000000)'),
(9102, 2, 'Rebar ↔ Рулоны (000002)'),
(9101, 0, 'PPI ↔ Лист тонкий (000000)')
ON DUPLICATE KEY UPDATE note = VALUES(note);


