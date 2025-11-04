# Исправление отображения связей в MySQL Workbench

## ✅ Проверка: Внешние ключи созданы в базе данных

В базе данных `diplom` присутствуют 6 внешних ключей:
- MARKET_PROD → MARKET, PROD, POKAZ, PERIOD (4 связи)
- external_mapping → PROD (2 связи)

## 🔧 Пошаговая инструкция для MySQL Workbench

### Шаг 1: Закройте текущую модель (если открыта)

Если у вас открыт файл `.mwb`, закройте его:
- File → Close Model

### Шаг 2: Подключитесь к базе данных

1. В MySQL Workbench нажмите на значок "+" рядом с "MySQL Connections"
2. Или используйте существующее подключение:
   - Укажите:
     - Connection Name: `diplom_local` (или любое имя)
     - Hostname: `localhost` (или ваш хост)
     - Port: `3306`
     - Username: `root` (или ваш пользователь)
     - Password: ваш пароль
   - Нажмите "Test Connection" → "OK"

### Шаг 3: Reverse Engineer (Создание модели из базы данных)

**Важно:** Это самый важный шаг! Нужно пересоздать модель из базы данных.

1. **Database → Reverse Engineer...** (или `Ctrl+R`)
   
2. **В мастере Reverse Engineer:**
   - Step 1: Выберите подключение к базе данных
   - Нажмите "Next"
   
3. **Step 2: Выбор схемы**
   - Выберите схему `diplom`
   - Нажмите "Next"
   
4. **Step 3: Выбор объектов**
   - ✅ Убедитесь, что выбраны все таблицы:
     - MARKET
     - PROD
     - POKAZ
     - PERIOD
     - MARKET_PROD
     - external_mapping
     - gen_itog, prod_itog, market_itog (если нужны)
   - Нажмите "Next"
   
5. **Step 4: Execute**
   - Нажмите "Execute"
   - Дождитесь завершения (должно появиться сообщение "Successfully reverse-engineered...")
   - Нажмите "Next" → "Finish"

### Шаг 4: Проверьте настройки отображения

1. **В открытой модели найдите панель инструментов:**
   - Нажмите на вкладку "Model" (если не активна)

2. **Проверьте настройки отображения:**
   - View → Options → Model
   - Убедитесь, что включены:
     - ✅ "Show Foreign Keys"
     - ✅ "Show Foreign Key Names" (опционально)

3. **Альтернативный способ:**
   - В правой панели "Properties" (если не видна: View → Panels → Properties)
   - Выберите таблицу → найдите секцию "Foreign Keys"
   - Должны быть видны все внешние ключи

### Шаг 5: Обновите диаграмму

1. **Если связи не видны на диаграмме:**
   - Database → Synchronize Model...
   - Или: Model → Synchronize Model...
   - Выберите "Synchronize with database"
   - Нажмите "Execute"

2. **Или пересоздайте диаграмму:**
   - Model → Add Diagram (или `Ctrl+Shift+N`)
   - Перетащите все таблицы на диаграмму
   - Связи должны появиться автоматически

### Шаг 6: Проверка связей

На диаграмме должны быть видны линии между таблицами:

- **MARKET_PROD** → линия → **MARKET** (через id_market)
- **MARKET_PROD** → линия → **PROD** (через id_prod)
- **MARKET_PROD** → линия → **POKAZ** (через id_pokaz)
- **MARKET_PROD** → линия → **PERIOD** (через id_per)
- **external_mapping** → линия → **PROD** (через ext_id_prod)
- **external_mapping** → линия → **PROD** (через int_id_prod)

## 🔍 Дополнительная проверка

Если связи все еще не видны, выполните SQL-запрос в MySQL Workbench:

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
ORDER BY TABLE_NAME;
```

**Должно быть 6 строк.**

## ⚠️ Возможные проблемы и решения

### Проблема 1: Связи не отображаются после Reverse Engineer

**Решение:**
1. Закройте модель
2. File → Open Recent → выберите файл модели
3. Или создайте новую диаграмму: Model → Add Diagram
4. Перетащите таблицы на диаграмму вручную

### Проблема 2: Видны только некоторые связи

**Решение:**
1. Проверьте, что все таблицы находятся на одной диаграмме
2. Попробуйте: Arrange → Auto-Arrange → All Objects
3. Проверьте фильтры: View → Show → убедитесь, что "Foreign Keys" включен

### Проблема 3: Модель не синхронизируется с базой

**Решение:**
1. Database → Synchronize Model...
2. Выберите "Synchronize with database"
3. Проверьте, что все изменения применены
4. Execute → Finish

### Проблема 4: Кэш MySQL Workbench

**Решение:**
1. Закройте MySQL Workbench
2. Удалите кэш (если нужно):
   - Windows: `%APPDATA%\MySQL\Workbench\`
   - macOS: `~/Library/Application Support/MySQL/Workbench/`
   - Linux: `~/.mysql/workbench/`
3. Откройте MySQL Workbench заново
4. Выполните Reverse Engineer снова

## 💡 Альтернативный способ: Использование экспортированной схемы

Если Reverse Engineer не работает, импортируйте SQL-файл:

1. File → Import → Reverse Engineer MySQL Create Script...
2. Выберите файл: `sql/full_schema_with_fk.sql`
3. Нажмите "Execute"
4. Создайте диаграмму: Model → Add Diagram

## 📋 Быстрая проверка через SQL

Выполните в MySQL Workbench SQL Editor:

```sql
-- Проверка всех внешних ключей
SELECT 
    CONCAT(
        kcu.TABLE_NAME, '.', kcu.COLUMN_NAME,
        ' → ', 
        kcu.REFERENCED_TABLE_NAME, '.', kcu.REFERENCED_COLUMN_NAME
    ) AS Relationship
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
WHERE kcu.TABLE_SCHEMA = 'diplom'
  AND kcu.REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY kcu.TABLE_NAME, kcu.CONSTRAINT_NAME;
```

**Ожидаемый результат:**
```
MARKET_PROD.id_market → MARKET.ID_MARKET
MARKET_PROD.id_per → PERIOD.id_per
MARKET_PROD.id_pokaz → POKAZ.id_pokaz
MARKET_PROD.id_prod → PROD.id_prod
external_mapping.ext_id_prod → PROD.id_prod
external_mapping.int_id_prod → PROD.id_prod
```

Если вы видите эти 6 строк, значит внешние ключи точно есть в базе, и проблема только в отображении в MySQL Workbench.

