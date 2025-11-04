# Как добавить связи на ER-диаграмму в MySQL Workbench

## ✅ Подтверждение: Внешние ключи есть в базе данных

Выполненный SQL-запрос показал 6 внешних ключей:
- MARKET_PROD.id_market → MARKET.ID_MARKET
- MARKET_PROD.id_prod → PROD.id_prod
- MARKET_PROD.id_pokaz → POKAZ.id_pokaz
- MARKET_PROD.id_per → PERIOD.id_per
- external_mapping.ext_id_prod → PROD.id_prod
- external_mapping.int_id_prod → PROD.id_prod

## 📝 Пошаговая инструкция: Добавление связей вручную

### Шаг 1: Откройте диаграмму

1. Откройте модель в MySQL Workbench
2. Убедитесь, что открыта диаграмма (Model → Add Diagram, если нет)

### Шаг 2: Найдите все таблицы на диаграмме

Убедитесь, что на диаграмме присутствуют:
- MARKET_PROD
- market (или MARKET)
- prod (или PROD)
- pokaz (или POKAZ)
- period (или PERIOD)
- external_mapping

Если каких-то таблиц нет, перетащите их из панели слева на диаграмму.

### Шаг 3: Добавьте связи вручную

**На панели инструментов найдите кнопку "Place a Relationship"** (обычно выглядит как:
- Иконка со стрелкой или линией
- Или в меню: Model → Add → Relationship

**Создайте 6 связей:**

#### 1. MARKET_PROD → market
- Кликните на таблицу **MARKET_PROD**
- Кликните на колонку **id_market**
- Перетащите курсор к таблице **market**
- Кликните на колонку **ID_MARKET**
- В появившемся окне выберите:
  - Relationship Type: **Non-Identifying Relationship** (1:N)
  - Cardinality: **Many-to-One** (Many: MARKET_PROD, One: market)

#### 2. MARKET_PROD → prod
- MARKET_PROD.`id_prod` → prod.`id_prod`
- Тип: Non-Identifying Relationship (1:N)

#### 3. MARKET_PROD → pokaz
- MARKET_PROD.`id_pokaz` → pokaz.`id_pokaz`
- Тип: Non-Identifying Relationship (1:N)

#### 4. MARKET_PROD → period
- MARKET_PROD.`id_per` → period.`id_per`
- Тип: Non-Identifying Relationship (1:N)

#### 5. external_mapping → prod (первая связь)
- external_mapping.`ext_id_prod` → prod.`id_prod`
- Тип: Non-Identifying Relationship (1:N)

#### 6. external_mapping → prod (вторая связь)
- external_mapping.`int_id_prod` → prod.`id_prod`
- Тип: Non-Identifying Relationship (1:N)

### Шаг 4: Проверьте отображение

После добавления всех связей на диаграмме должны быть видны линии, соединяющие таблицы.

### Шаг 5: Сохраните модель

File → Save Model (или Ctrl+S)

## 🎨 Альтернативный способ: Автоматическое размещение

1. Убедитесь, что все таблицы на диаграмме
2. Выберите все таблицы (Ctrl+A или выделите мышью)
3. Arrange → Auto-Arrange → All Objects
4. Это может помочь MySQL Workbench автоматически распознать связи

## 🔍 Проверка: Видны ли связи в свойствах таблицы

1. Кликните на таблицу **MARKET_PROD**
2. В правой панели "Properties" найдите секцию **"Foreign Keys"**
3. Должны быть видны все 4 внешних ключа:
   - fk_market_prod_market
   - fk_market_prod_prod
   - fk_market_prod_pokaz
   - fk_market_prod_period

Если они видны в Properties, но не на диаграмме, значит нужно добавить их вручную (см. Шаг 3).

## 💡 Подсказки

- **Если кнопка "Place a Relationship" не найдена:**
  - Попробуйте: Edit → Relationships → Add Relationship
  - Или через контекстное меню: Правый клик на таблице → Add Relationship

- **Если связи не отображаются после добавления:**
  - View → Refresh (или F5)
  - Или: Arrange → Auto-Arrange → All Objects

- **Если нужно изменить стиль отображения:**
  - View → Options → Model → Relationships
  - Настройте отображение связей

## ✅ Итог

После выполнения этих шагов на ER-диаграмме должны быть видны все 6 связей между таблицами.

Если что-то не получается, свяжитесь со мной — помогу разобраться!

