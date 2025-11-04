# Быстрое решение: Обновление ER-диаграммы

## ✅ Внешние ключи созданы в базе данных

Проверено: все 6 внешних ключей присутствуют в базе данных `diplom`.

## 🔧 Как обновить ER-диаграмму

### Вариант 1: Перезагрузить схему в инструменте

**MySQL Workbench:**
1. Database → Reverse Engineer Database (или Ctrl+R)
2. Выберите схему `diplom`
3. Выберите все таблицы
4. Execute

**DBeaver / DataGrip:**
1. Правый клик на базе данных → Refresh (F5)
2. Правый клик на базе данных → View Diagram

### Вариант 2: Импортировать экспортированную схему

Используйте файл `sql/full_schema_with_fk.sql`:

1. Откройте инструмент построения ER-диаграммы
2. Импортируйте SQL-файл: File → Import → SQL Script
3. Выберите `sql/full_schema_with_fk.sql`

### Вариант 3: Проверка через SQL

Выполните этот запрос, чтобы убедиться, что внешние ключи видны:

```sql
SELECT 
    TABLE_NAME AS 'Таблица',
    CONSTRAINT_NAME AS 'Ограничение',
    COLUMN_NAME AS 'Колонка',
    REFERENCED_TABLE_NAME AS 'Ссылается на таблицу',
    REFERENCED_COLUMN_NAME AS 'Ссылается на колонку'
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'diplom'
  AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, CONSTRAINT_NAME;
```

Должны быть видны:
- MARKET_PROD → MARKET, PROD, POKAZ, PERIOD
- external_mapping → PROD (2 связи)

## 📋 Список созданных внешних ключей

1. `fk_market_prod_market`: MARKET_PROD.id_market → MARKET.ID_MARKET
2. `fk_market_prod_prod`: MARKET_PROD.id_prod → PROD.id_prod
3. `fk_market_prod_pokaz`: MARKET_PROD.id_pokaz → POKAZ.id_pokaz
4. `fk_market_prod_period`: MARKET_PROD.id_per → PERIOD.id_per
5. `fk_ext_mapping_ext_prod`: external_mapping.ext_id_prod → PROD.id_prod
6. `fk_ext_mapping_int_prod`: external_mapping.int_id_prod → PROD.id_prod

## ⚠️ Если связи все еще не видны

1. **Проверьте настройки отображения:**
   - Убедитесь, что опция "Show Foreign Keys" включена
   - Проверьте фильтры отображения

2. **Очистите кэш:**
   - Закройте и откройте инструмент заново
   - Перезагрузите подключение к базе данных

3. **Используйте экспортированную схему:**
   - Файл `sql/full_schema_with_fk.sql` содержит полную схему с внешними ключами
   - Импортируйте его в инструмент построения диаграммы

