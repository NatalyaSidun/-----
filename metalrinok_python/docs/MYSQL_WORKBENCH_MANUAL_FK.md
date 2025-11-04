# Ручное добавление связей в MySQL Workbench

Если автоматическое отображение связей не работает, можно добавить их вручную.

## Способ 1: Ручное создание связей на диаграмме

1. **Откройте диаграмму** в MySQL Workbench

2. **На панели инструментов найдите иконку "Place a Relationship"** (обычно выглядит как стрелка или линия с точками)

3. **Создайте связи вручную:**
   
   **MARKET_PROD → MARKET:**
   - Кликните на таблицу MARKET_PROD
   - Кликните на колонку `id_market`
   - Перетащите к таблице MARKET
   - Кликните на колонку `ID_MARKET`
   - Выберите тип связи: "Non-Identifying Relationship" (1:N)

   **MARKET_PROD → PROD:**
   - MARKET_PROD.`id_prod` → PROD.`id_prod`
   
   **MARKET_PROD → POKAZ:**
   - MARKET_PROD.`id_pokaz` → POKAZ.`id_pokaz`
   
   **MARKET_PROD → PERIOD:**
   - MARKET_PROD.`id_per` → PERIOD.`id_per`
   
   **external_mapping → PROD (2 связи):**
   - external_mapping.`ext_id_prod` → PROD.`id_prod`
   - external_mapping.`int_id_prod` → PROD.`id_prod`

## Способ 2: Проверка через SQL Editor

Выполните в SQL Editor, чтобы убедиться, что связи видны через SQL:

```sql
SELECT 
    CONCAT(
        kcu.TABLE_NAME, '.', kcu.COLUMN_NAME,
        ' → ', 
        kcu.REFERENCED_TABLE_NAME, '.', kcu.REFERENCED_COLUMN_NAME
    ) AS 'Связь',
    kcu.CONSTRAINT_NAME AS 'Имя ограничения'
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
WHERE kcu.TABLE_SCHEMA = 'diplom'
  AND kcu.REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY kcu.TABLE_NAME, kcu.CONSTRAINT_NAME;
```

## Способ 3: Импорт через SQL-скрипт

Если Reverse Engineer не работает, попробуйте импортировать схему:

1. **File → Import → Reverse Engineer MySQL Create Script...**
2. Выберите файл: `sql/full_schema_with_fk.sql`
3. Нажмите "Execute"
4. Создайте новую диаграмму: **Model → Add Diagram**
5. Перетащите все таблицы на диаграмму

## Способ 4: Проверка настроек модели

1. **Откройте модель** (файл .mwb)

2. **Проверьте настройки:**
   - **Edit → Preferences → Model → Relationships**
   - Убедитесь, что включены:
     - ✅ "Show Foreign Keys"
     - ✅ "Show Foreign Key Names"

3. **В окне модели:**
   - Выберите таблицу MARKET_PROD
   - В правой панели "Properties" найдите секцию "Foreign Keys"
   - Должны быть видны все 4 внешних ключа

4. **Если внешние ключи видны в Properties, но не на диаграмме:**
   - Создайте новую диаграмму: **Model → Add Diagram**
   - Перетащите таблицы на диаграмму
   - Связи должны появиться автоматически

## Способ 5: Синхронизация модели с базой

1. **Database → Synchronize Model...**
2. Выберите "Synchronize with database"
3. В списке изменений должны быть видны внешние ключи
4. Нажмите "Execute" для применения изменений
5. Создайте новую диаграмму и перетащите таблицы

## Проблема: MySQL Workbench не видит внешние ключи

Если MySQL Workbench вообще не видит внешние ключи, возможно проблема в:

1. **Версии MySQL Workbench** - обновите до последней версии
2. **Настройках подключения** - проверьте, что подключение к правильной базе данных
3. **Правах пользователя** - убедитесь, что пользователь имеет доступ к INFORMATION_SCHEMA

## Альтернатива: Использование других инструментов

Если MySQL Workbench продолжает не показывать связи, можно использовать:

1. **dbdiagram.io** - онлайн-инструмент, импортируйте `sql/full_schema_with_fk.sql`
2. **DBeaver** - бесплатный инструмент с хорошей поддержкой внешних ключей
3. **DataGrip** - платный инструмент от JetBrains

## Проверка: Внешние ключи точно есть в базе

Выполните этот запрос, чтобы убедиться:

```sql
SELECT COUNT(*) AS 'Количество внешних ключей'
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'diplom'
  AND REFERENCED_TABLE_NAME IS NOT NULL;
```

**Должно быть: 6**

