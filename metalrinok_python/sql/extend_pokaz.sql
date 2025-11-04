-- Extend reference tables (MARKET, PROD, POKAZ) for external indicators
-- This script adds entries for external data sources (Eurostat, ECB, World Bank)

-- 1. Extend MARKET table for external markets
-- Markets: 9001=Germany (DE), 9002=EU27, 9003=External data market

INSERT IGNORE INTO MARKET (ID_MARKET, NAM_MARKET) VALUES
(9001, 'Німеччина (DE)'),
(9002, 'ЄС27'),
(9003, 'Зовнішні дані');

-- 2. Extend PROD table for external products
-- Products: 9101=Steel/C24, 9102=Rebar, 9103=HRC, 9104=EUR/USD

INSERT IGNORE INTO PROD (id_prod, nam_prod) VALUES
(9101, 'Сталь (C24)'),
(9102, 'Арматура (Rebar)'),
(9103, 'Гарячекатаний рулон (HRC)'),
(9104, 'EUR/USD');

-- 3. Extend POKAZ table for external indicators
-- Indicators: 100=PPI Index, 101=Rebar USD/t, 102=HRC USD/t, 103=EUR/USD rate

INSERT IGNORE INTO POKAZ (id_pokaz, nam_pokaz, ed_izm_p) VALUES
(100, 'Індекс цін виробників (PPI)', 'індекс (2015=100)'),
(101, 'Ціна арматури', 'USD/т'),
(102, 'Ціна HRC', 'USD/т'),
(103, 'Курс EUR/USD', 'USD/EUR');

