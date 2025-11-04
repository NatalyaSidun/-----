-- Export database schema with foreign keys
-- This script shows all tables and their foreign key relationships
-- Use this to verify foreign keys are present in the database

-- Show all foreign keys in the database
SELECT 
    CONCAT(
        'TABLE: ', tc.TABLE_NAME, 
        ' | CONSTRAINT: ', tc.CONSTRAINT_NAME,
        ' | COLUMN: ', kcu.COLUMN_NAME,
        ' | REFERENCES: ', kcu.REFERENCED_TABLE_NAME, '.', kcu.REFERENCED_COLUMN_NAME,
        ' | UPDATE: ', rc.UPDATE_RULE,
        ' | DELETE: ', rc.DELETE_RULE
    ) AS Foreign_Key_Info
FROM 
    INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
    JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu 
        ON tc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
        AND tc.TABLE_SCHEMA = kcu.TABLE_SCHEMA
    LEFT JOIN INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS rc 
        ON tc.CONSTRAINT_NAME = rc.CONSTRAINT_NAME
        AND tc.TABLE_SCHEMA = rc.CONSTRAINT_SCHEMA
WHERE 
    tc.CONSTRAINT_TYPE = 'FOREIGN KEY'
    AND tc.TABLE_SCHEMA = DATABASE()
ORDER BY 
    tc.TABLE_NAME, tc.CONSTRAINT_NAME;

-- Show CREATE TABLE statements for tables with foreign keys
-- MARKET_PROD
SHOW CREATE TABLE MARKET_PROD;

-- external_mapping
SHOW CREATE TABLE external_mapping;

