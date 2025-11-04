# Инструкции по обновлению ER-диаграммы

Внешние ключи были успешно созданы в базе данных. Если вы не видите их в ER-диаграмме, выполните следующие шаги в зависимости от используемого инструмента:

## MySQL Workbench

1. **Откройте подключение к базе данных:**
   - Database → Connect to Database
   - Укажите параметры подключения (host, port, user, password)
   - Выберите базу данных `diplom`

2. **Обновите схему:**
   - Database → Reverse Engineer Database
   - Или нажмите `Ctrl+R`
   - Выберите схему `diplom`
   - Выберите все таблицы
   - Нажмите "Next" → "Execute"

3. **Проверьте настройки:**
   - Убедитесь, что опция "Show Foreign Keys" включена
   - View → Options → Model → Show Foreign Keys

## dbdiagram.io

1. **Экспортируйте схему:**
   ```bash
   mysql -u root -p diplom -e "SELECT TABLE_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA='diplom' AND REFERENCED_TABLE_NAME IS NOT NULL"
   ```

2. **Или используйте автоматический импорт:**
   - Создайте SQL-файл с CREATE TABLE (используйте `sql/export_schema_with_fk.sql`)
   - Импортируйте в dbdiagram.io

## DBeaver / DataGrip

1. **Обновите метаданные:**
   - Правый клик на базе данных → Refresh
   - Или `F5`

2. **Откройте ER-диаграмму:**
   - Правый клик на базе данных → View Diagram
   - Убедитесь, что опция "Show Foreign Keys" включена

## Проверка наличия внешних ключей

Выполните SQL-запрос для проверки:

```sql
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
```

Должны быть видны следующие связи:

- `MARKET_PROD.id_market` → `MARKET.ID_MARKET`
- `MARKET_PROD.id_prod` → `PROD.id_prod`
- `MARKET_PROD.id_pokaz` → `POKAZ.id_pokaz`
- `MARKET_PROD.id_per` → `PERIOD.id_per`
- `external_mapping.ext_id_prod` → `PROD.id_prod`
- `external_mapping.int_id_prod` → `PROD.id_prod`

## Если связи все еще не видны

1. **Проверьте подключение:**
   - Убедитесь, что подключение к правильной базе данных (`diplom`)
   - Проверьте права пользователя (должен быть доступ к INFORMATION_SCHEMA)

2. **Очистите кэш инструмента:**
   - Закройте и откройте инструмент заново
   - Перезагрузите схему

3. **Проверьте настройки отображения:**
   - Убедитесь, что опция отображения внешних ключей включена
   - Проверьте фильтры отображения (возможно, связи скрыты)

4. **Экспортируйте CREATE TABLE:**
   ```bash
   mysqldump -u root -p --no-data --routines diplom > schema.sql
   ```
   Затем импортируйте этот файл в инструмент для построения диаграммы

