-- Add Foreign Keys to Database
-- This script adds foreign key constraints with minimal coupling (RESTRICT on delete/update)
-- Run this script to establish referential integrity in the database

-- Step 1: Remove duplicate records in MARKET_PROD
-- Keep only the record with the minimum id_mp for each (id_market, id_prod, id_pokaz, id_per) combination
DELETE mp1 FROM MARKET_PROD mp1
INNER JOIN MARKET_PROD mp2 
WHERE mp1.id_market = mp2.id_market
  AND mp1.id_prod = mp2.id_prod
  AND mp1.id_pokaz = mp2.id_pokaz
  AND mp1.id_per = mp2.id_per
  AND mp1.id_mp > mp2.id_mp;

-- Step 2: Add unique index on MARKET_PROD for (id_market, id_prod, id_pokaz, id_per)
-- This is needed for referential integrity and for ON DUPLICATE KEY UPDATE to work correctly
-- Check if it exists first to avoid errors
SET @index_exists = (
    SELECT COUNT(*) 
    FROM INFORMATION_SCHEMA.STATISTICS 
    WHERE TABLE_SCHEMA = DATABASE() 
      AND TABLE_NAME = 'MARKET_PROD' 
      AND INDEX_NAME = 'uk_market_prod_unique'
);

SET @sql = IF(@index_exists = 0,
    'CREATE UNIQUE INDEX uk_market_prod_unique ON MARKET_PROD (id_market, id_prod, id_pokaz, id_per)',
    'SELECT "Index uk_market_prod_unique already exists" AS message'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Step 3: Add foreign keys to MARKET_PROD table
-- MARKET_PROD.id_market -> MARKET.ID_MARKET
ALTER TABLE MARKET_PROD 
ADD CONSTRAINT fk_market_prod_market 
FOREIGN KEY (id_market) REFERENCES MARKET(ID_MARKET)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- MARKET_PROD.id_prod -> PROD.id_prod
ALTER TABLE MARKET_PROD 
ADD CONSTRAINT fk_market_prod_prod 
FOREIGN KEY (id_prod) REFERENCES PROD(id_prod)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- MARKET_PROD.id_pokaz -> POKAZ.id_pokaz
ALTER TABLE MARKET_PROD 
ADD CONSTRAINT fk_market_prod_pokaz 
FOREIGN KEY (id_pokaz) REFERENCES POKAZ(id_pokaz)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- MARKET_PROD.id_per -> PERIOD.id_per
ALTER TABLE MARKET_PROD 
ADD CONSTRAINT fk_market_prod_period 
FOREIGN KEY (id_per) REFERENCES PERIOD(id_per)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- Step 4: Fix data types in external_mapping to match PROD table
-- external_mapping uses INT(11), but PROD.id_prod is INT(6) UNSIGNED
-- We need to align types for foreign key constraints
ALTER TABLE external_mapping 
MODIFY COLUMN ext_id_prod INT(6) UNSIGNED NOT NULL;

ALTER TABLE external_mapping 
MODIFY COLUMN int_id_prod INT(6) UNSIGNED NOT NULL;

-- Step 5: Add foreign keys to external_mapping table
-- external_mapping.ext_id_prod -> PROD.id_prod
ALTER TABLE external_mapping 
ADD CONSTRAINT fk_ext_mapping_ext_prod 
FOREIGN KEY (ext_id_prod) REFERENCES PROD(id_prod)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- external_mapping.int_id_prod -> PROD.id_prod
ALTER TABLE external_mapping 
ADD CONSTRAINT fk_ext_mapping_int_prod 
FOREIGN KEY (int_id_prod) REFERENCES PROD(id_prod)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- Verify foreign keys were created
SELECT 
    TABLE_NAME,
    CONSTRAINT_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = DATABASE()
  AND REFERENCED_TABLE_NAME IS NOT NULL
  AND CONSTRAINT_NAME LIKE 'fk_%'
ORDER BY TABLE_NAME, CONSTRAINT_NAME;

