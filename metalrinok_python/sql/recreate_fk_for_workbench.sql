-- Пересоздание внешних ключей для MySQL Workbench
-- Этот скрипт удаляет и заново создает внешние ключи
-- Выполните в MySQL Workbench SQL Editor

USE diplom;

-- Шаг 1: Удаляем существующие внешние ключи
ALTER TABLE MARKET_PROD DROP FOREIGN KEY IF EXISTS fk_market_prod_market;
ALTER TABLE MARKET_PROD DROP FOREIGN KEY IF EXISTS fk_market_prod_prod;
ALTER TABLE MARKET_PROD DROP FOREIGN KEY IF EXISTS fk_market_prod_pokaz;
ALTER TABLE MARKET_PROD DROP FOREIGN KEY IF EXISTS fk_market_prod_period;

ALTER TABLE external_mapping DROP FOREIGN KEY IF EXISTS fk_ext_mapping_ext_prod;
ALTER TABLE external_mapping DROP FOREIGN KEY IF EXISTS fk_ext_mapping_int_prod;

-- Шаг 2: Проверяем, что таблицы существуют
SELECT 'Проверка таблиц...' AS Status;
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'diplom' 
  AND TABLE_NAME IN ('MARKET_PROD', 'market', 'prod', 'pokaz', 'period', 'external_mapping')
ORDER BY TABLE_NAME;

-- Шаг 3: Создаем внешние ключи заново с явным указанием ON DELETE и ON UPDATE
-- MARKET_PROD -> MARKET
ALTER TABLE MARKET_PROD 
ADD CONSTRAINT fk_market_prod_market 
FOREIGN KEY (id_market) 
REFERENCES `market` (ID_MARKET)
ON DELETE RESTRICT 
ON UPDATE RESTRICT;

-- MARKET_PROD -> PROD
ALTER TABLE MARKET_PROD 
ADD CONSTRAINT fk_market_prod_prod 
FOREIGN KEY (id_prod) 
REFERENCES `prod` (id_prod)
ON DELETE RESTRICT 
ON UPDATE RESTRICT;

-- MARKET_PROD -> POKAZ
ALTER TABLE MARKET_PROD 
ADD CONSTRAINT fk_market_prod_pokaz 
FOREIGN KEY (id_pokaz) 
REFERENCES `pokaz` (id_pokaz)
ON DELETE RESTRICT 
ON UPDATE RESTRICT;

-- MARKET_PROD -> PERIOD
ALTER TABLE MARKET_PROD 
ADD CONSTRAINT fk_market_prod_period 
FOREIGN KEY (id_per) 
REFERENCES `period` (id_per)
ON DELETE RESTRICT 
ON UPDATE RESTRICT;

-- external_mapping -> PROD (ext_id_prod)
ALTER TABLE external_mapping 
ADD CONSTRAINT fk_ext_mapping_ext_prod 
FOREIGN KEY (ext_id_prod) 
REFERENCES `prod` (id_prod)
ON DELETE RESTRICT 
ON UPDATE RESTRICT;

-- external_mapping -> PROD (int_id_prod)
ALTER TABLE external_mapping 
ADD CONSTRAINT fk_ext_mapping_int_prod 
FOREIGN KEY (int_id_prod) 
REFERENCES `prod` (id_prod)
ON DELETE RESTRICT 
ON UPDATE RESTRICT;

-- Шаг 4: Проверка созданных внешних ключей
SELECT 'Проверка внешних ключей...' AS Status;
SELECT 
    TABLE_NAME,
    CONSTRAINT_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'diplom'
  AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, CONSTRAINT_NAME;

-- Шаг 5: Показываем CREATE TABLE для проверки
SELECT 'Структура MARKET_PROD...' AS Status;
SHOW CREATE TABLE MARKET_PROD;

SELECT 'Структура external_mapping...' AS Status;
SHOW CREATE TABLE external_mapping;

