-- Добавление недостающих внешних ключей согласно изначальной структуре ER-диаграммы
-- Этот скрипт добавляет внешние ключи для prod_itog, market_itog и gen_itog

USE diplom;

-- ============================================
-- 1. Внешние ключи для prod_itog
-- ============================================

-- prod_itog.id_prod -> prod.id_prod
ALTER TABLE prod_itog 
ADD CONSTRAINT fk_prod_itog_prod 
FOREIGN KEY (id_prod) REFERENCES prod(id_prod)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- prod_itog.id_pokaz -> pokaz.id_pokaz
ALTER TABLE prod_itog 
ADD CONSTRAINT fk_prod_itog_pokaz 
FOREIGN KEY (id_pokaz) REFERENCES pokaz(id_pokaz)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- prod_itog.id_per -> period.id_per
ALTER TABLE prod_itog 
ADD CONSTRAINT fk_prod_itog_period 
FOREIGN KEY (id_per) REFERENCES period(id_per)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- ============================================
-- 2. Внешние ключи для market_itog
-- ============================================

-- market_itog.id_market -> market.ID_MARKET
ALTER TABLE market_itog 
ADD CONSTRAINT fk_market_itog_market 
FOREIGN KEY (id_market) REFERENCES market(ID_MARKET)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- market_itog.id_pokaz -> pokaz.id_pokaz
ALTER TABLE market_itog 
ADD CONSTRAINT fk_market_itog_pokaz 
FOREIGN KEY (id_pokaz) REFERENCES pokaz(id_pokaz)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- market_itog.id_per -> period.id_per
ALTER TABLE market_itog 
ADD CONSTRAINT fk_market_itog_period 
FOREIGN KEY (id_per) REFERENCES period(id_per)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- ============================================
-- 3. Внешние ключи для gen_itog
-- ============================================

-- gen_itog.id_pokaz -> pokaz.id_pokaz
ALTER TABLE gen_itog 
ADD CONSTRAINT fk_gen_itog_pokaz 
FOREIGN KEY (id_pokaz) REFERENCES pokaz(id_pokaz)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- gen_itog.id_per -> period.id_per
ALTER TABLE gen_itog 
ADD CONSTRAINT fk_gen_itog_period 
FOREIGN KEY (id_per) REFERENCES period(id_per)
ON DELETE RESTRICT ON UPDATE RESTRICT;

-- ============================================
-- Проверка созданных внешних ключей
-- ============================================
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

