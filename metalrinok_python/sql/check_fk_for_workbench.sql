-- Проверка внешних ключей для MySQL Workbench
-- Выполните этот запрос в MySQL Workbench SQL Editor
-- Убедитесь, что выбрана база данных 'diplom'

USE diplom;

-- 1. Проверка всех внешних ключей
SELECT 
    kcu.TABLE_NAME AS 'Таблица',
    kcu.COLUMN_NAME AS 'Колонка',
    kcu.CONSTRAINT_NAME AS 'Имя ограничения',
    kcu.REFERENCED_TABLE_NAME AS 'Ссылается на таблицу',
    kcu.REFERENCED_COLUMN_NAME AS 'Ссылается на колонку',
    rc.UPDATE_RULE AS 'Правило UPDATE',
    rc.DELETE_RULE AS 'Правило DELETE'
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
LEFT JOIN INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS rc
    ON kcu.CONSTRAINT_NAME = rc.CONSTRAINT_NAME
    AND kcu.CONSTRAINT_SCHEMA = rc.CONSTRAINT_SCHEMA
WHERE kcu.TABLE_SCHEMA = 'diplom'
  AND kcu.REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY kcu.TABLE_NAME, kcu.CONSTRAINT_NAME, kcu.ORDINAL_POSITION;

-- 2. Проверка структуры таблиц с внешними ключами
-- MARKET_PROD
SHOW CREATE TABLE MARKET_PROD;

-- external_mapping
SHOW CREATE TABLE external_mapping;

-- 3. Краткая сводка связей
SELECT 
    CONCAT(
        kcu.TABLE_NAME, '.', kcu.COLUMN_NAME,
        ' → ', 
        kcu.REFERENCED_TABLE_NAME, '.', kcu.REFERENCED_COLUMN_NAME
    ) AS 'Связь'
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
WHERE kcu.TABLE_SCHEMA = 'diplom'
  AND kcu.REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY kcu.TABLE_NAME, kcu.CONSTRAINT_NAME;

