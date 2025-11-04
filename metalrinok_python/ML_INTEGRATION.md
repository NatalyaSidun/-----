# ML Integration Summary

## ✅ Completed Changes

### 1. Исправление маппинга показателей

**Файл: `core/constants.py`**

Исправлены ID показателей согласно таблице MySQL `pokaz`:

- `ID_POKAZ_PRICE = 0` - Оптовая цена, грн/т (было 3)
- `ID_POKAZ_UNIT_COST = 1` - Удельная себестоимость, грн/т (новый)
- `ID_POKAZ_VAR_COST = 2` - Удельные переменные затраты, грн/т
- `ID_POKAZ_PROFITAB_PROD = 3` - Рентабельность продукции, % (было для цены)
- `ID_POKAZ_PROFITAB_SALES = 4` - Рентабельность продаж, % (было ID_POKAZ_SALES)
- `ID_POKAZ_FIXED_TOTAL = 5` - Постоянные затраты, тыс. грн (новый)
- `ID_POKAZ_VOLUME = 6` - Объём, т (было 7)
- `ID_POKAZ_SHARE = 7` - Доля продукции на сегмент (новый)
- `ID_POKAZ_UNIT_FIXED = 8` - Удельные постоянные (новый)

**Важно:** Убрано смешение "sales=выручка". Выручка теперь вычисляется как `Revenue = PRICE(0) × VOLUME(6)`, а не отдельный показатель.

### 2. Обновление форм

Обновлены все формы, которые использовали старый `ID_POKAZ_SALES`:
- `ui/dyns_form.py` - заменено на `ID_POKAZ_VOLUME` (динамика продаж = объем)
- `ui/prods_form.py` - заменено на `ID_POKAZ_VOLUME`
- `ui/markets_form.py` - заменено на `ID_POKAZ_VOLUME`
- `utils/query_builder.py` - убраны импорты `ID_POKAZ_SALES`, обновлен `build_delete_query()`

### 3. Создана структура ML модуля

**Новые файлы:**

- `ml_module/__init__.py` - инициализация модуля
- `ml_module/ml_service.py` - основной сервис для расчета CM и прогнозирования
- `ml_module/exporters.py` - функции экспорта в CSV/XLSX

**Функции ML сервиса:**

- `build_cm_frame()` - построение DataFrame с расчетом маржинального дохода (CM)
  - Revenue = PRICE(0) × VOLUME(6)
  - VarCost = VAR_COST(2) × VOLUME(6)
  - CM = Revenue - VarCost
  - CM% = CM / Revenue

- `predict_margin(level)` - получение прогнозов CM по уровням агрегации:
  - `portfolio_q` - портфель по кварталам
  - `market_q` - рынки по кварталам
  - `prod_q` - продукты по кварталам

- `explain_margin(entity)` - объяснение компонентов маржи (v0 - фактические значения)

### 4. Интеграция в UI

**Файл: `ui/output_form.py`**

Добавлена группа "Аналіз маржинального доходу (CM)" с кнопками:
- "Прогноз CM (портфель)" - показывает прогноз CM по кварталам
- "Експорт CSV" - экспорт CM данных в CSV
- "Експорт XLSX" - экспорт CM данных в Excel

Обработчики:
- `on_forecast_clicked()` - вызов `predict_margin()` и отображение результатов
- `on_export_csv_clicked()` - экспорт через `to_csv()`
- `on_export_xlsx_clicked()` - экспорт через `to_xlsx()`

### 5. Обновлены зависимости

**Файл: `requirements.txt`**

Добавлено:
- `pandas>=2.0.0` - для работы с данными
- `openpyxl>=3.1.0` - для экспорта в Excel

## 📊 Использование

### Тестирование ML модуля

Запустите smoke test:
```bash
cd metalrinok_python
python scripts/smoke_cm.py
```

Это проверит:
- Подключение к БД
- Загрузку данных (price, var_cost, volume)
- Расчет CM
- Агрегацию по портфелю

### Использование в приложении

1. Откройте форму "Розрахунок рентабельності" (Output Form)
2. В группе "Аналіз маржинального доходу (CM)" нажмите:
   - "Прогноз CM (портфель)" - для просмотра прогноза
   - "Експорт CSV" или "Експорт XLSX" - для экспорта данных

## 🔮 Следующие шаги (Итерация B)

### Планируется добавить:

1. **models/baselines.py**
   - ETS (Exponential Smoothing)
   - ARIMA модели
   - Бенчмарки точности

2. **models/linear_gam.py**
   - GLM (Generalized Linear Models)
   - GAM (Generalized Additive Models) со сплайнами
   - Монотонные ограничения

3. **models/gbm_margin.py**
   - LightGBM с монотониками
   - CatBoost для временных рядов
   - Градиентный бустинг для прогнозирования CM

4. **explain/shap_report.py**
   - SHAP значения для объяснения
   - Permutation Importance
   - Экспорт отчетов в XLSX

5. **UI улучшения**
   - Кнопка "Пояснение (SHAP)" в output_form.py
   - Визуализация важности признаков
   - Интерактивные графики прогнозов

## 🐛 Известные ограничения

- v0 возвращает фактические значения (baseline для моделей)
- Модели ML еще не обучены (планируется в Итерации B)
- SHAP объяснения появятся после обучения моделей

## 📝 Примечания

- Все расчеты используют правильные ID показателей из MySQL
- Выручка рассчитывается как `цена × объем`, а не берется из БД
- ML модуль полностью интегрирован с существующей архитектурой БД

